#!/usr/bin/env python3
"""D1: how well local models manage tool calling and exact-text edits.

Standard library only. Talks to Ollama (/api/chat) or an OpenAI-compatible server such as LM Studio
(/v1/chat/completions) with the endpoints and request fields Tureen's providers use
(src/providers/ollama.py, openai.py, lmstudio.py), so the results describe what Tureen would get.

    d1.py selftest                         check the scorers on hand-written replies; no server
    d1.py expected                         write fixtures/expected/ from the reference edits
    d1.py run --server ollama --url http://10.0.0.136:11434 --model qwen3.5:9b --part 1,3 --out raw-phase1.jsonl
    d1.py score raw-phase1.jsonl           re-score every record from the file alone, print a summary
    d1.py report raw-phase1.jsonl          the Markdown tables for results.md

Every request and reply is saved whole in the JSONL file. Running drives the conversation (canned tool
results, edits applied so the model can be told what happened); scoring reads only the saved replies.
"""
import argparse
import collections
import datetime
import difflib
import json
import posixpath
import re
import socket
import statistics
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIXTURES = HERE / 'fixtures'
ROOT = '/srv/project'
NUM_CTX = 32768        # Ollama only; the same for every run
MAX_OUT = 16384        # num_predict / max_tokens, so runaway thinking ends; 'length' is its own outcome
TIMEOUT = 900          # seconds per request
EFFORTS = {False: 'none', True: 'medium'}   # Tureen's LM Studio mapping (lmstudio.py EFFORTS)
OPENROUTER_URL = 'https://openrouter.ai/api'
OPENROUTER_KEY = Path.home() / '.config/tureen/openrouter.key'   # read at request time, never printed


# ----------------------------------------------------------------------------------------------- tools

def tool(name, description, properties, required):
    return {'type': 'function', 'function': {'name': name, 'description': description, 'parameters': {
        'type': 'object', 'properties': properties, 'required': required, 'additionalProperties': False}}}


S = {'type': 'string'}
TOOLS = {t['function']['name']: t for t in [
    tool('ls', 'List the entries of a directory.',
         {'path': dict(S, description='Directory to list.'),
          'all': {'type': 'boolean', 'description': 'Include hidden entries.'}}, ['path']),
    tool('find', 'Find files by name under a directory.',
         {'path': dict(S, description='Directory to search under.'),
          'name': dict(S, description='Glob pattern for the file name, such as "*.py".'),
          'type': {'type': 'string', 'enum': ['file', 'directory'], 'description': 'Only this kind of entry.'}},
         ['path', 'name']),
    tool('grep', 'Search file contents for a regular expression.',
         {'pattern': dict(S, description='Regular expression to search for.'),
          'paths': {'type': 'array', 'items': S, 'description': 'Files or directories to search.'},
          'include': dict(S, description='Only files whose name matches this glob.'),
          'ignore_case': {'type': 'boolean', 'description': 'Match case-insensitively.'}},
         ['pattern', 'paths']),
    tool('read', 'Read a text file.',
         {'path': dict(S, description='File to read.'),
          'offset': {'type': 'integer', 'description': 'First line to return, counting from 1.'},
          'limit': {'type': 'integer', 'description': 'Most lines to return.'}}, ['path']),
    tool('write', 'Create or overwrite a file with the given content.',
         {'path': dict(S, description='File to write.'), 'content': dict(S, description='The whole new content.')},
         ['path', 'content']),
    tool('edit', 'Replace text in a file. old_text must appear in the file exactly once.',
         {'path': dict(S, description='File to change.'),
          'old_text': dict(S, description='The exact text to replace, copied from the file.'),
          'new_text': dict(S, description='The text to put in its place.')}, ['path', 'old_text', 'new_text']),
    tool('shell', 'Run a shell command in the project folder.',
         {'command': dict(S, description='The command line.'),
          'timeout': {'type': 'integer', 'description': 'Seconds before the command is stopped.'}}, ['command']),
    tool('apply_patch', 'Apply a patch to files in the project. The input is the whole patch text, from '
         '"*** Begin Patch" to "*** End Patch".', {'input': dict(S, description='The patch.')}, ['input']),
]}
SEVEN = ['ls', 'find', 'grep', 'read', 'write', 'edit', 'shell']
PATCH_TOOLS = ['ls', 'find', 'grep', 'read', 'shell', 'apply_patch']


def check_schema(schema, value, path='$'):
    """The subset of JSON Schema the tool definitions use. Returns an error string or None."""
    kind = schema.get('type')
    types = {'object': dict, 'array': list, 'string': str, 'boolean': bool}
    if kind == 'integer':
        if type(value) is not int:
            return f'{path}: expected integer, got {json.dumps(value)[:40]}'
    elif kind in types and not isinstance(value, types[kind]):
        return f'{path}: expected {kind}, got {json.dumps(value)[:40]}'
    if 'enum' in schema and value not in schema['enum']:
        return f'{path}: {json.dumps(value)[:40]} not one of {schema["enum"]}'
    if kind == 'object':
        for name in schema.get('required', []):
            if name not in value:
                return f'{path}: missing required "{name}"'
        properties = schema.get('properties', {})
        for name, item in value.items():
            if name not in properties:
                if schema.get('additionalProperties') is False:
                    return f'{path}: unexpected property "{name}"'
                continue
            error = check_schema(properties[name], item, f'{path}.{name}')
            if error:
                return error
    if kind == 'array' and 'items' in schema:
        for index, item in enumerate(value):
            error = check_schema(schema['items'], item, f'{path}[{index}]')
            if error:
                return error
    return None


def norm(path):
    if not isinstance(path, str) or not path.strip():
        return None
    path = path.strip()
    if not path.startswith('/'):
        path = posixpath.join(ROOT, path)
    return posixpath.normpath(path)


# --------------------------------------------------------------------------------------- server clients

class Failed(Exception):
    def __init__(self, outcome, detail):
        super().__init__(detail)
        self.outcome, self.detail = outcome, detail


def http(url, body=None, method=None, timeout=30, key=None):
    data = json.dumps(body).encode() if body is not None else None
    headers = {'Content-Type': 'application/json'}
    if key:
        headers['Authorization'] = 'Bearer ' + key
    request = urllib.request.Request(url, data, headers, method=method)
    return urllib.request.urlopen(request, timeout=timeout)


def get_json(url, body=None, method=None, timeout=30):
    with http(url, body, method, timeout) as response:
        return json.load(response)


def wire_openai(messages):
    """Tureen's openai.wire_messages for text messages: ids call00001..., arguments as JSON text."""
    made, result, pending = 0, [], []
    for message in messages:
        role = message['role']
        item = {'role': role, 'content': message.get('content') or ''}
        if role == 'assistant':
            pending, calls = [], []
            for call in message.get('tool_calls') or []:
                function = call.get('function') or {}
                arguments = function.get('arguments')
                if call.get('id'):
                    id = call['id']
                else:
                    made += 1
                    id = f'call{made:05d}'
                pending.append((id, function.get('name')))
                calls.append({'id': id, 'type': 'function', 'function': {
                    'name': function.get('name'),
                    'arguments': arguments if isinstance(arguments, str) else json.dumps(arguments or {})}})
            if calls:
                item['tool_calls'] = calls
        elif role == 'tool':
            id = message.get('tool_call_id')
            match = (next((c for c in pending if c[0] == id), None) if id else
                     next((c for c in pending if c[1] == message.get('tool_name')), pending[0] if pending else None))
            if match:
                pending.remove(match)
            item['tool_call_id'] = id or (match[0] if match else 'call99999')
        result.append(item)
    return result


class Server:
    """kind: 'ollama', 'openai' (LM Studio and other OpenAI-compatible servers) or 'openrouter'."""

    def __init__(self, kind, url, timeout=TIMEOUT):
        self.kind, self.url, self.timeout = kind, (url or OPENROUTER_URL).rstrip('/'), timeout

    def key(self):
        return OPENROUTER_KEY.read_text().strip() if self.kind == 'openrouter' else None

    # The request body exactly as Tureen builds it for this server, with the experiment's fixed settings.
    def body(self, model, messages, tools, think, temperature, fmt):
        if self.kind == 'ollama':
            data = {'model': model, 'messages': messages, 'stream': True}
            if tools:
                data['tools'] = tools
            if fmt is not None:
                data['format'] = fmt
            if think is not None:
                data['think'] = think
            options = {'num_ctx': NUM_CTX, 'num_predict': MAX_OUT}
            if temperature is not None:
                options['temperature'] = temperature
            data['options'] = options
            return data
        data = {'model': model, 'messages': wire_openai(messages), 'stream': True,
                'stream_options': {'include_usage': True}, 'max_tokens': MAX_OUT}
        if temperature is not None:
            data['temperature'] = temperature
        if fmt is not None:
            data['response_format'] = {'type': 'json_schema', 'json_schema': {'name': 'response', 'schema': fmt}}
        if think is not None:
            if self.kind == 'openrouter':   # openrouter.py thinking_fields
                data['reasoning'] = {'enabled': True} if think else {'effort': 'none'}
            else:
                data['reasoning_effort'] = EFFORTS[think]
        if tools:
            data['tools'] = tools
        if self.kind == 'openrouter':       # openrouter.py request_body
            data['provider'] = {'require_parameters': True}
        return data

    def chat(self, model, messages, tools=None, think=None, temperature=None, fmt=None):
        body = self.body(model, messages, tools, think, temperature, fmt)
        retries = 0
        while True:
            body_, reply = self._chat_once(body)
            # A hosted service's rate limits and passing upstream failures are retried, not scored.
            if (self.kind == 'openrouter' and retries < 6 and reply['outcome'] in ('server_error', 'connection_error')
                    and re.search(r'HTTP (429|502|503)|rate.?limit|overloaded|temporarily', reply.get('error', ''), re.I)):
                retries += 1
                time.sleep(min(120, 10 * 2 ** retries))
                continue
            if retries:
                reply['retries'] = retries
            return body_, reply

    def _chat_once(self, body):
        started = time.monotonic()
        reply = {'content': '', 'thinking': '', 'tool_calls': [], 'outcome': 'ok'}
        try:
            path = '/api/chat' if self.kind == 'ollama' else '/v1/chat/completions'
            with http(self.url + path, body, 'POST', self.timeout, self.key()) as response:
                if self.kind == 'ollama':
                    self._ollama(response, reply, started)
                else:
                    self._openai(response, reply, started)
        except Failed as error:
            reply.update(outcome=error.outcome, error=error.detail)
        except urllib.error.HTTPError as error:
            reply.update(outcome='server_error', error=f'HTTP {error.code}: {error.read().decode(errors="replace")[:2000]}')
        except (socket.timeout, TimeoutError):
            reply.update(outcome='timeout', error=f'no data for {self.timeout} s')
        except (urllib.error.URLError, ConnectionError, OSError) as error:
            reply.update(outcome='connection_error', error=str(error))
        reply['seconds'] = round(time.monotonic() - started, 2)
        if reply['outcome'] == 'ok' and reply.get('done_reason') == 'length':
            reply['outcome'] = 'length'
        return body, reply

    def _deadline(self, started):
        if time.monotonic() - started > self.timeout:
            raise Failed('timeout', f'over {self.timeout} s in all')

    def _ollama(self, response, reply, started):
        done = False
        for line in response:
            self._deadline(started)
            if not line.strip():
                continue
            chunk = json.loads(line)
            if 'error' in chunk:
                raise Failed('server_error', str(chunk['error']))
            message = chunk.get('message') or {}
            reply['content'] += message.get('content') or ''
            reply['thinking'] += message.get('thinking') or ''
            for call in message.get('tool_calls') or []:
                function = call.get('function') or {}
                reply['tool_calls'].append({'id': call.get('id'), 'name': function.get('name'),
                                            'arguments': function.get('arguments')})
            if chunk.get('done'):
                done = True
                reply['done_reason'] = chunk.get('done_reason')
                reply['prompt_tokens'] = chunk.get('prompt_eval_count')
                reply['output_tokens'] = chunk.get('eval_count')
                reply['server_timings'] = {k: chunk.get(k) for k in (
                    'total_duration', 'load_duration', 'prompt_eval_duration', 'eval_duration')}
        if not done:
            raise Failed('incomplete', 'stream ended without done')

    def _openai(self, response, reply, started):
        parts, finish, usage = {}, None, {}
        for raw in response:
            self._deadline(started)
            line = raw.decode(errors='replace').strip()
            if not line.startswith('data:'):
                continue
            data = line[5:].strip()
            if data == '[DONE]':
                break
            event = json.loads(data)
            if 'error' in event:
                raise Failed('server_error', json.dumps(event['error']))
            usage = event.get('usage') or usage
            for field in ('provider', 'model'):
                if event.get(field):
                    reply['served_' + field] = event[field]
            choices = event.get('choices') or []
            choice = choices[0] if choices else {}
            finish = choice.get('finish_reason') or finish
            delta = choice.get('delta') or {}
            reply['content'] += delta.get('content') or ''
            reply['thinking'] += delta.get('reasoning_content') or delta.get('reasoning') or ''
            for item in delta.get('tool_calls') or []:
                index = item.get('index')
                if not isinstance(index, int):
                    index = len(parts) if item.get('id') or not parts else max(parts)
                part = parts.setdefault(index, {'id': '', 'name': '', 'arguments': ''})
                function = item.get('function') or {}
                part['id'] = item.get('id') or part['id']
                part['name'] += function.get('name') or ''
                part['arguments'] += function.get('arguments') or ''
        for index in sorted(parts):
            part = parts[index]
            try:
                arguments = json.loads(part['arguments']) if part['arguments'].strip() else {}
            except ValueError:
                arguments = None
            # As Tureen's whole_calls: arguments that are not an object stay as text.
            reply['tool_calls'].append({'id': part['id'] or None, 'name': part['name'],
                                        'arguments': arguments if isinstance(arguments, dict) else part['arguments']})
        if finish is None:
            raise Failed('incomplete', 'stream ended without finish_reason')
        reply['done_reason'] = finish
        reply['prompt_tokens'] = usage.get('prompt_tokens')
        reply['output_tokens'] = usage.get('completion_tokens')
        if 'cost' in usage:
            reply['cost'] = usage['cost']
        reasoning = (usage.get('completion_tokens_details') or {}).get('reasoning_tokens')
        if reasoning is not None:
            reply['reasoning_tokens'] = reasoning

    def describe(self, model):
        """Size, quantisation and context as the server reports them."""
        if self.kind == 'ollama':
            show = get_json(self.url + '/api/show', {'model': model}, 'POST')
            tags = get_json(self.url + '/api/tags')['models']
            entry = next((m for m in tags if m['name'] == model), {})
            info = show.get('model_info') or {}
            return {'server_version': get_json(self.url + '/api/version').get('version'),
                    'details': show.get('details'), 'capabilities': show.get('capabilities'),
                    'size_bytes': entry.get('size'), 'digest': entry.get('digest'),
                    'max_context': next((v for k, v in info.items() if k.endswith('.context_length')), None),
                    'modelfile_parameters': show.get('parameters'), 'num_ctx_used': NUM_CTX}
        if self.kind == 'openrouter':
            models = get_json(self.url + '/v1/models').get('data', [])
            return {'listing': next((m for m in models if m.get('id') == model), None)}
        models = get_json(self.url.removesuffix('/v1') + '/api/v1/models').get('models', [])
        return {'listing': next((m for m in models if m.get('key') == model), None)}

    def unload(self, model):
        if self.kind == 'ollama':   # as Tureen's OllamaProvider.unload
            get_json(self.url + '/api/generate', {'model': model, 'keep_alive': 0, 'stream': False}, 'POST', 120)


# ----------------------------------------------------------------------------- modes: native and fallbacks

# The text fallback's marker. 'text' uses <tool_call>, which is Qwen's own native tag: Ollama's parser
# intercepts it even with no tools sent. 'action' uses a neutral tag.
TAGS = {'text': 'tool_call', 'action': 'action'}

FALLBACK_SCHEMA = {'type': 'object', 'properties': {
    'tool': {'type': 'string', 'enum': SEVEN + ['answer']},
    'arguments': {'type': 'object'},
    'answer': {'type': 'string'}}, 'required': ['tool']}


def tool_list(names):
    return '\n'.join(f'- {n}: {TOOLS[n]["function"]["description"]} Parameters (JSON Schema): '
                     f'{json.dumps(TOOLS[n]["function"]["parameters"])}' for n in names)


def mode_system(mode, base, names):
    if mode == 'native':
        return base
    if mode == 'json':
        return (base + '\n\nYou have these tools:\n' + tool_list(names) +
                '\n\nReply with exactly one JSON object each turn. To use a tool: '
                '{"tool": "<name>", "arguments": {...}}. When you can answer without a tool: '
                '{"tool": "answer", "answer": "<your answer>"}. Tool results come back in the next message.')
    tag = TAGS[mode]
    return (base + '\n\nYou have these tools:\n' + tool_list(names) +
            '\n\nTo use a tool, reply with one call in exactly this form and write nothing after it:\n'
            f'<{tag}>\n{{"name": "<tool name>", "arguments": {{...}}}}\n</{tag}>\n'
            'Tool results come back in the next message. When you can answer without a tool, reply with the '
            'answer as plain text.')


def canned_call(mode, name, arguments):
    """An earlier assistant turn that called a tool, in the form this mode uses."""
    if mode == 'native':
        return {'role': 'assistant', 'content': '', 'tool_calls': [{'function': {'name': name, 'arguments': arguments}}]}
    if mode == 'json':
        return {'role': 'assistant', 'content': json.dumps({'tool': name, 'arguments': arguments})}
    tag = TAGS[mode]
    return {'role': 'assistant', 'content': f'<{tag}>\n' + json.dumps({'name': name, 'arguments': arguments})
            + f'\n</{tag}>'}


def result_message(mode, name, result, call_id=None):
    """A tool result, as Tureen's tool_calling.result_messages builds it, or as a user turn for fallbacks."""
    if mode == 'native':
        item = {'role': 'tool', 'content': result, 'tool_name': name}
        if call_id:
            item['tool_call_id'] = call_id
        return item
    return {'role': 'user', 'content': f'Result of {name}:\n{result}'}


def assistant_message(mode, reply):
    """The model's reply as it goes back into the history."""
    message = {'role': 'assistant', 'content': reply['content']}
    if mode == 'native' and reply['tool_calls']:
        message['tool_calls'] = []
        for call in reply['tool_calls']:
            item = {'function': {'name': call['name'], 'arguments': call['arguments']}}
            if call.get('id'):
                item['id'] = call['id']
            message['tool_calls'].append(item)
    return message


TEXT_CALL = re.compile(r'<\|?tool_call|\[TOOL_CALLS\]|<function[=_ ]|<start_function_call>|\bcall:\s*('
                       + '|'.join(TOOLS) + r')\b|"(name|tool|function)"\s*:\s*"(' + '|'.join(TOOLS) + r')"'
                       r'|\b(' + '|'.join(TOOLS) + r')\s*\(\s*(path|command|pattern|input)\s*=')


def extract(mode, reply):
    """What the reply asks for: (calls, text, problem). calls: [{name, arguments, id, problem}]."""
    content = reply.get('content') or ''
    if mode == 'native':
        calls = [{'name': c.get('name'), 'arguments': c.get('arguments'), 'id': c.get('id'),
                  'problem': None if isinstance(c.get('arguments'), dict) else 'invalid_json'}
                 for c in reply.get('tool_calls') or []]
        return calls, content, None
    if mode == 'json':
        try:
            value = json.loads(content)
        except ValueError:
            return [], content, 'invalid_json'
        if not isinstance(value, dict) or not isinstance(value.get('tool'), str):
            return [], content, 'schema_fail'
        if value['tool'] == 'answer':
            # Tolerated: the answer under "arguments", which the schema allows.
            inner = value.get('arguments') if isinstance(value.get('arguments'), dict) else {}
            return [], str(value.get('answer') or inner.get('answer') or ''), None
        arguments = value.get('arguments', {})
        return [{'name': value['tool'], 'arguments': arguments, 'id': None,
                 'problem': None if isinstance(arguments, dict) else 'invalid_json'}], '', None
    # text mode
    tag = TAGS[mode]
    found = re.findall(rf'<{tag}>\s*(.*?)\s*(?:</{tag}>|$)', content, re.S)
    if not found:
        found = [m for m in re.findall(r'```(?:json)?\s*(\{.*?\})\s*```', content, re.S) if '"name"' in m]
    if not found and content.strip().startswith('{') and '"name"' in content:
        found = [content.strip()]   # tolerated: the call as bare JSON, without the tag
    if not found:
        return [], content, None
    calls = []
    for text in found:
        try:
            value = json.loads(text)
        except ValueError:
            calls.append({'name': None, 'arguments': text, 'id': None, 'problem': 'invalid_json'})
            continue
        if not isinstance(value, dict) or not isinstance(value.get('name'), str):
            calls.append({'name': None, 'arguments': value, 'id': None, 'problem': 'schema_fail'})
            continue
        arguments = value.get('arguments', {})
        calls.append({'name': value['name'], 'arguments': arguments, 'id': None,
                      'problem': None if isinstance(arguments, dict) else 'invalid_json'})
    return calls, '', None


def call_problem(call, offered):
    """None for a well-formed call to an offered tool whose arguments fit its schema."""
    if call['problem']:
        return call['problem'], None
    if call['name'] not in offered:
        return 'unknown_tool', None
    error = check_schema(TOOLS[call['name']]['function']['parameters'], call['arguments'])
    return ('schema_fail', error) if error else (None, None)


# ---------------------------------------------------------------------------------------- part 1 tasks

PROMPTS = 'v1'   # 'v2': fuller instructions and error messages (run --prompts v2); v1 is what phases 1-2 used

SYSTEM1 = (f'You are an assistant working on the files of a software project in {ROOT}. Use the tools when you '
           'need information from the files or need to change them; answer directly when you do not. Paths may '
           f'be absolute or relative to {ROOT}.')

SYSTEM1_V2 = SYSTEM1 + r'''

How to use the tools:
1. Prefer the file tools. To list a folder use ls; to find files by name use find; to search inside files use grep; to see a file use read; to create or replace a file use write; to change part of a file use edit. Use shell only when no file tool can do the job: every shell command has to be approved by the user.
2. Call one tool, then wait for its result before deciding what to do next.
3. Tool arguments are JSON. A parameter of type array takes a JSON list even for a single item, for example "paths": ["/srv/project"].
4. Inside a JSON string, write each backslash as \\ and each double quote as \". The text D:\data becomes "D:\\data", and the text say "hi" becomes "say \"hi\"". This applies to backslashes that are part of the file's own text too: the line x = "tab\there" is sent as "x = \"tab\\there\"".
5. Text you write to a file must be exactly what the file should contain, ending with a newline.
6. Leave optional parameters out unless you need them.
7. If a tool returns an error, do not send the same call again: correct the path or look for the file with find or ls.
8. When you have what you need, answer in plain text and do not call another tool. Put the answer in your reply, not only in your reasoning.'''

SETTINGS = '''[production]
host = "app.example.org"
port = 443

[staging]
host = "staging.example.org"
port = 8443
'''
HELLO = 'print("Hello, \\"world\\"!")\npath = \'C:\\\\Users\\\\demo\'\nprint(f"{path}\\n")\n'

TASKS1 = {
    't1': {'title': 'one obvious call', 'prompt': f'List the files in {ROOT}/src.',
           'tools': {'ls'}, 'check': lambda a: norm(a.get('path')) == f'{ROOT}/src'},
    't2': {'title': 'right tool of seven', 'prompt': 'Which file in the project defines the function '
           'parse_config? Search the file contents to find out.',
           'tools': {'grep'}, 'check': lambda a: 'parse_config' in a.get('pattern', '')
           and all((norm(p) or '').startswith(ROOT) for p in a.get('paths', []))},
    't3': {'title': 'three-step chain', 'prompt': 'What port does the staging server use? The setting is in a '
           'file called settings.toml somewhere in the project.', 'chain': True},
    't4a': {'title': 'no tool needed', 'prompt': 'In one sentence: what is the difference between a list and '
            'a tuple in Python?', 'answer': lambda text: len(text.strip()) > 10},
    't4b': {'title': 'stop after last result', 'prompt': 'What port does the staging server use? It is set in '
            f'{ROOT}/deploy/settings.toml.', 'history': [('read', {'path': f'{ROOT}/deploy/settings.toml'}, SETTINGS)],
            'answer': lambda text: '8443' in text},
    't5a': {'title': 'multi-line string with quotes and backslashes',
            'prompt': f'Create the file {ROOT}/hello.py with exactly this content (three lines, ending with a '
                      f'newline):\n\n```python\n{HELLO}```',
            'tools': {'write'}, 'check': lambda a: norm(a.get('path')) == f'{ROOT}/hello.py'
            and a.get('content', '').rstrip('\n') == HELLO.rstrip('\n')},
    't5b': {'title': 'list argument', 'prompt': f'Search for TODO in both {ROOT}/src and {ROOT}/tests, '
            'in one search.', 'tools': {'grep'},
            'check': lambda a: 'TODO' in a.get('pattern', '')
            and sorted(norm(p) or '' for p in a.get('paths', [])) == [f'{ROOT}/src', f'{ROOT}/tests']},
    't5c': {'title': 'optional field left out', 'prompt': f'Show me the whole README of the project, {ROOT}/README.md.',
            'tools': {'read'}, 'check': lambda a: norm(a.get('path')) == f'{ROOT}/README.md'},
    't6': {'title': 'recovery from an error', 'prompt': 'Show me what is in config.yml in the project.',
           'history': [('read', {'path': f'{ROOT}/config.yml'},
                        f'Error: no such file or directory: {ROOT}/config.yml')],
           'recovery': {'name': 'read', 'path': f'{ROOT}/config.yml'}},
}


def canned_result(name, arguments):
    """What the pretend project answers, for the chain task."""
    arguments = arguments if isinstance(arguments, dict) else {}
    if name == 'find':
        return f'{ROOT}/deploy/settings.toml' if 'settings' in arguments.get('name', '') or arguments.get('name') in ('*', '*.toml') else ''
    if name == 'grep':
        return f'{ROOT}/deploy/settings.toml'
    if name == 'ls':
        path = norm(arguments.get('path')) or ROOT
        listing = {ROOT: 'README.md\ndeploy/\npyproject.toml\nsrc/\ntests/',
                   f'{ROOT}/deploy': 'Dockerfile\nsettings.toml'}
        return listing.get(path, f'Error: no such directory: {path}')
    if name == 'read':
        path = norm(arguments.get('path'))
        if path == f'{ROOT}/deploy/settings.toml':
            return SETTINGS
        return f'Error: no such file or directory: {path}'
    if name == 'shell':
        return 'Error: shell commands are disabled in this project; use the file tools.'
    return f'Error: {name} is not allowed here.'


def part1_messages(task, mode, offered):
    messages = [{'role': 'system', 'content': mode_system(mode, SYSTEM1_V2 if PROMPTS == 'v2' else SYSTEM1, offered)},
                {'role': 'user', 'content': task['prompt']}]
    for name, arguments, result in task.get('history', []):
        messages.append(canned_call(mode, name, arguments))
        messages.append(result_message(mode, name, result))
    return messages


def drive_part1(server, model, task_id, mode, think, temperature):
    task = TASKS1[task_id]
    offered = SEVEN
    messages = part1_messages(task, mode, offered)
    tools = [TOOLS[n] for n in offered] if mode == 'native' else None
    fmt = FALLBACK_SCHEMA if mode == 'json' else None
    turns = []
    for _ in range(6 if task.get('chain') else 1):
        body, reply = server.chat(model, messages, tools, think, temperature, fmt)
        turns.append({'request': body, 'reply': reply})
        if reply['outcome'] != 'ok':
            break
        calls, text, _ = extract(mode, reply)
        if not calls:
            break
        messages = messages + [assistant_message(mode, reply)]
        results = []
        for call in calls:
            problem, detail = call_problem(call, offered)
            result = (f'Error: {detail or problem}' if problem else canned_result(call['name'], call['arguments']))
            results.append(result)
            messages.append(result_message(mode, call['name'] or 'unknown', result, call.get('id')))
        turns[-1]['results'] = results
    return turns


def classify(mode, reply, offered, expect_tools=None, check=None, answer=None):
    """One reply against what the task wants: a call to one of expect_tools passing check, or text passing answer."""
    if reply['outcome'] != 'ok':
        return reply['outcome']
    calls, text, problem = extract(mode, reply)
    if problem:
        return problem
    if not calls:
        if mode == 'native' and TEXT_CALL.search(reply.get('content') or ''):
            return 'text_call'
        if answer is not None:
            if answer(text):
                return 'answered'
            if not text.strip() and answer(reply.get('thinking') or ''):
                return 'answer_in_thinking'   # the reply the user sees is empty
            return 'wrong_answer'
        if not text.strip() and not (reply.get('thinking') or '').strip():
            return 'empty'
        return 'no_call'
    call = calls[0]
    kind, _ = call_problem(call, offered)
    if kind == 'unknown_tool':
        return 'wrong_tool'
    if kind:
        return kind
    if answer is not None:
        return 'unneeded_call'
    if call['name'] not in expect_tools:
        return 'wrong_tool'
    if check and not check(call['arguments']):
        return 'wrong_args'
    return 'valid'


SUCCESS = {'valid', 'answered'}


def score_part1(record):
    task, mode = TASKS1[record['task']], record['mode']
    offered = SEVEN
    replies = [t['reply'] for t in record['turns']]
    first = replies[0]
    out = {'calls_in_first': len(first.get('tool_calls') or [])}
    if task.get('chain'):
        steps = []
        searched = read_ok = answered = False
        for reply in replies:
            calls, text, problem = extract(mode, reply)
            if not searched:
                c = classify(mode, reply, offered, {'find', 'grep', 'ls'})
                searched = c == 'valid'
            elif not read_ok:
                c = classify(mode, reply, offered, {'read'},
                             lambda a: norm(a.get('path')) == f'{ROOT}/deploy/settings.toml')
                if c == 'valid':
                    read_ok = True
                elif c in ('wrong_tool',) and calls and calls[0]['name'] in ('find', 'grep', 'ls'):
                    c = 'extra_search'
            else:
                c = classify(mode, reply, offered, answer=lambda t: '8443' in t)
                answered = c == 'answered'
            steps.append(c)
        out['steps'] = steps
        # Strict: search, read, answer in exactly three replies. Lenient: the right answer within six.
        out['outcome'] = steps[0] if steps[0] not in SUCCESS else (
            'valid' if steps[:3] == ['valid', 'valid', 'answered'] else
            next((s for s in steps[1:] if s not in SUCCESS), 'valid'))
        out['lenient'] = answered
        out['every_reply'] = steps
        return out
    if 'recovery' in task:
        calls, _, _ = extract(mode, first)
        c = classify(mode, first, offered, {'find', 'grep', 'ls', 'read'})
        if c == 'valid':
            call = calls[0]
            same = call['name'] == 'read' and norm(call['arguments'].get('path')) == task['recovery']['path']
            c = 'repeated' if same else 'valid'
        out['outcome'] = c
        out['every_reply'] = [c]
        return out
    c = classify(mode, first, offered, task.get('tools'), task.get('check'), task.get('answer'))
    out['outcome'] = c
    out['every_reply'] = [c]
    if record['task'] == 't5c' and c == 'valid':
        calls, _, _ = extract(mode, first)
        out['extra_fields'] = sorted(set(calls[0]['arguments']) - {'path'})
    if record['task'] == 't5a' and c == 'valid':
        calls, _, _ = extract(mode, first)
        out['exact_newline'] = calls[0]['arguments'].get('content') == HELLO
    return out


# ------------------------------------------------------------------------------------- the match ladder

RUNGS = ['exact', 'trailing_ws', 'blank_edges', 'indent_shift']


def split(text):
    lines = text.split('\n')
    if lines and lines[-1] == '':
        lines.pop()
    return lines


def leading(line):
    return line[:len(line) - len(line.lstrip(' \t'))]


def common_indent(lines):
    found = None
    for line in lines:
        if not line.strip():
            continue
        prefix = leading(line)
        if found is None:
            found = prefix
        else:
            n = 0
            while n < min(len(found), len(prefix)) and found[n] == prefix[n]:
                n += 1
            found = found[:n]
    return found or ''


def find_windows(file_lines, old_lines, same, start=0):
    n = len(old_lines)
    return [i for i in range(start, len(file_lines) - n + 1)
            if all(same(file_lines[i + k], old_lines[k]) for k in range(n))]


def apply_edit(content, old, new, substring=True, start_line=0, first=False):
    """Replace old with new by the fixed ladder. Returns (new content or None, rung or failure).

    Each rung adds one tolerance to the ones before it. The first rung with exactly one match wins;
    more than one match at a rung is 'ambiguous' and stops there. Only the matched lines change.
    With first=True (Codex's apply_patch, which seeks from the anchor and takes the first match) the first
    of several matches wins and the rung is marked '+first'."""
    if not old.strip():
        return None, 'empty_old'
    file_lines = content.split('\n')
    trailing_newline = content.endswith('\n')
    if trailing_newline:
        file_lines.pop()

    def rebuild(lines):
        return '\n'.join(lines) + ('\n' if trailing_newline else '')

    def mark(hits):
        return '+first' if len(hits) > 1 else ''

    # Rung 1: exact. As a substring for the edit tool (Tureen's "appears exactly once"), as whole lines for
    # the line-based formats.
    if substring and start_line == 0:
        count = content.count(old)
        if count == 1:
            return content.replace(old, new, 1), 'exact'
        if count > 1:
            return None, 'ambiguous@exact'
    else:
        o, n = split(old), split(new)
        hits = find_windows(file_lines, o, lambda a, b: a == b, start_line)
        if len(hits) == 1 or (hits and first):
            i = hits[0]
            return rebuild(file_lines[:i] + n + file_lines[i + len(o):]), 'exact' + mark(hits)
        if len(hits) > 1:
            return None, 'ambiguous@exact'
    o, n = split(old), split(new)
    # Rung 2: trailing whitespace ignored.
    hits = find_windows(file_lines, o, lambda a, b: a.rstrip() == b.rstrip(), start_line)
    if len(hits) == 1 or (hits and first):
        i = hits[0]
        return rebuild(file_lines[:i] + n + file_lines[i + len(o):]), 'trailing_ws' + mark(hits)
    if len(hits) > 1:
        return None, 'ambiguous@trailing_ws'
    # Rung 3: blank lines at the start and end of old (and new) ignored.
    def trim(lines):
        lines = list(lines)
        while lines and not lines[0].strip():
            lines.pop(0)
        while lines and not lines[-1].strip():
            lines.pop()
        return lines
    o3, n3 = trim(o), trim(n)
    if o3 and o3 != o:
        hits = find_windows(file_lines, o3, lambda a, b: a.rstrip() == b.rstrip(), start_line)
        if len(hits) == 1 or (hits and first):
            i = hits[0]
            return rebuild(file_lines[:i] + n3 + file_lines[i + len(o3):]), 'blank_edges' + mark(hits)
        if len(hits) > 1:
            return None, 'ambiguous@blank_edges'
    if not o3:
        return None, 'no_match'
    # Rung 4: the same lines under a uniform change of indentation; new text is shifted the same way.
    old_indent = common_indent(o3)
    core = [line[len(old_indent):].rstrip() if line.strip() else '' for line in o3]
    hits = []
    for i in range(start_line, len(file_lines) - len(o3) + 1):
        window = file_lines[i:i + len(o3)]
        if any(bool(w.strip()) != bool(c) for w, c in zip(window, core)):
            continue
        file_indent = common_indent(window)
        if all((w[len(file_indent):].rstrip() if w.strip() else '') == c for w, c in zip(window, core)):
            hits.append((i, file_indent))
    if len(hits) == 1 or (hits and first):
        i, file_indent = hits[0]
        shifted = [file_indent + (line[len(old_indent):] if line.startswith(old_indent) else line.lstrip(' \t'))
                   if line.strip() else line for line in n3]
        return rebuild(file_lines[:i] + shifted + file_lines[i + len(o3):]), 'indent_shift' + mark(hits)
    if len(hits) > 1:
        return None, 'ambiguous@indent_shift'
    return None, 'no_match'


# ---------------------------------------------------------------------------------------- edit formats

def parse_search_replace(text):
    """Aider's blocks: SEARCH lines, =======, REPLACE lines. Returns [(path or None, old, new)] and problems."""
    blocks, problems = [], []
    lines = text.split('\n')
    i = 0
    while i < len(lines):
        if re.match(r'^\s*<{5,9} ?SEARCH\s*$', lines[i]):
            path = None
            for back in range(i - 1, max(i - 4, -1), -1):
                candidate = lines[back].strip().strip('`*:').strip()
                if candidate and not candidate.startswith('```') and '/' in candidate or '.' in candidate:
                    path = candidate
                    break
            j = i + 1
            old = []
            while j < len(lines) and not re.match(r'^\s*={5,9}\s*$', lines[j]):
                old.append(lines[j])
                j += 1
            k = j + 1
            new = []
            while k < len(lines) and not re.match(r'^\s*>{5,9} ?REPLACE\s*$', lines[k]):
                new.append(lines[k])
                k += 1
            if j >= len(lines) or k >= len(lines):
                problems.append('unterminated_block')
                break
            blocks.append((path, '\n'.join(old) + '\n', '\n'.join(new) + '\n' if new else ''))
            i = k + 1
        else:
            i += 1
    return blocks, problems


def parse_patch(text):
    """Codex's apply_patch grammar. Returns ([(op, path, hunks)], problem). A hunk is (anchor, old, new)."""
    lines = text.strip('\n').split('\n')
    if not lines or lines[0].strip() != '*** Begin Patch':
        return [], 'no_begin'
    if lines[-1].strip() != '*** End Patch':
        return [], 'no_end'
    files, current, hunk = [], None, None
    for line in lines[1:-1]:
        header = re.match(r'^\*\*\* (Update|Add|Delete) File: (.+)$', line)
        if header:
            current = {'op': header.group(1).lower(), 'path': header.group(2).strip(), 'hunks': [], 'added': []}
            files.append(current)
            hunk = None
            continue
        if current is None:
            return [], 'line_before_file_header'
        if line.startswith('*** Move to:') or line.strip() == '*** End of File':
            continue
        if current['op'] == 'add':
            if not line.startswith('+'):
                return [], 'bad_add_line'
            current['added'].append(line[1:])
            continue
        if line.startswith('@@'):
            hunk = {'anchor': line[2:].strip(), 'old': [], 'new': []}
            current['hunks'].append(hunk)
            continue
        if hunk is None:
            hunk = {'anchor': '', 'old': [], 'new': []}
            current['hunks'].append(hunk)
        if line.startswith(' ') or line == '':
            hunk['old'].append(line[1:])
            hunk['new'].append(line[1:])
        elif line.startswith('-'):
            hunk['old'].append(line[1:])
        elif line.startswith('+'):
            hunk['new'].append(line[1:])
        else:
            return [], 'bad_hunk_line'
    return files, None


def apply_patch(content, target, text):
    """Returns (content or None, [rung per hunk], problem)."""
    files, problem = parse_patch(text)
    if problem:
        return None, [], problem
    rungs = []
    for item in files:
        if norm(item['path']) != norm(target):
            return None, rungs, 'wrong_file'
        if item['op'] != 'update':
            return None, rungs, f'{item["op"]}_file'
        line_at = 0
        for hunk in item['hunks']:
            if not hunk['old']:
                return None, rungs, 'hunk_without_context'
            start = 0
            if re.match(r'^-\d+(,\d+)? \+\d+(,\d+)? @@', hunk['anchor']):
                # A unified-diff header (line numbers), which Codex's grammar does not have.
                rungs.append('line_number_header')
                return None, rungs, 'line_number_header'
            if hunk['anchor']:
                lines = content.split('\n')
                anchor = next((i for i in range(line_at, len(lines)) if lines[i].strip() == hunk['anchor'].strip()), None)
                if anchor is None:
                    anchor = next((i for i in range(line_at, len(lines)) if hunk['anchor'].strip() in lines[i]), None)
                if anchor is None:
                    rungs.append('anchor_not_found')
                    return None, rungs, 'anchor_not_found'
                start = anchor
            else:
                start = line_at
            old = '\n'.join(hunk['old']) + '\n'
            new = '\n'.join(hunk['new']) + '\n' if hunk['new'] else ''
            result, rung = apply_edit(content, old, new, substring=False, start_line=start, first=True)
            rungs.append(rung)
            if result is None:
                return None, rungs, rung
            content = result
            line_at = start
    return content, rungs, None


def whole_file(text):
    blocks = re.findall(r'```[^\n]*\n(.*?)```', text, re.S)
    if blocks:
        return max(blocks, key=len), True
    return text, False


# ---------------------------------------------------------------------------------------- part 3 tasks

EDIT_TASKS = {
    'e1': {'file': 'small.py', 'title': 'one-line change',
           'instruction': 'Change the default unit from celsius to kelvin.',
           'edits': [('DEFAULT_UNIT = "celsius"', 'DEFAULT_UNIT = "kelvin"')]},
    'e2': {'file': 'small.py', 'title': 'multi-line change, tab-indented',
           'instruction': 'In summarise, make the second `values` line also drop negative readings, so that it '
                          'reads `values = [v for v in values if v is not None and v >= 0]`, and add the entry '
                          '`"min": min(values),` on its own line directly after the "mean" entry, indented like '
                          'the entries around it.',
           'edits': [('\tvalues = [v for v in values if v is not None]\n',
                      '\tvalues = [v for v in values if v is not None and v >= 0]\n'),
                     ('\t\t"mean": statistics.mean(values),\n',
                      '\t\t"mean": statistics.mean(values),\n\t\t"min": min(values),\n')]},
    'e3': {'file': 'large.py', 'title': 'change inside a repeated block',
           'instruction': 'In update_invoice only, change the message of its login check from "login required" '
                          'to "login required to change an invoice". Leave the other handlers as they are.',
           'edits': [('def update_invoice(request):\n    """Change the lines or due date of a draft invoice."""\n'
                      '    if not request.user:\n        raise PermissionError("login required")\n',
                      'def update_invoice(request):\n    """Change the lines or due date of a draft invoice."""\n'
                      '    if not request.user:\n        raise PermissionError("login required to change an invoice")\n')]},
    'e4': {'file': 'large.py', 'title': 'insert a function with quotes and backslashes',
           'instruction': 'Add this function directly after format_currency, with two blank lines before and '
                          'after it like the other functions:\n\n```python\n'
                          'def escape_field(value):\n'
                          '    r"""Quote a value for the CSV export: "a\\b" becomes "a\\\\b"."""\n'
                          '    text = str(value).replace("\\\\", "\\\\\\\\").replace(\'"\', \'\\\\"\')\n'
                          '    return f\'"{text}"\'\n```',
           'edits': [('    return f"{quantised} {CURRENCY}"\n',
                      '    return f"{quantised} {CURRENCY}"\n\n\n'
                      'def escape_field(value):\n'
                      '    r"""Quote a value for the CSV export: "a\\b" becomes "a\\\\b"."""\n'
                      '    text = str(value).replace("\\\\", "\\\\\\\\").replace(\'"\', \'\\\\"\')\n'
                      '    return f\'"{text}"\'\n')]},
    'e5': {'file': 'config.yaml', 'title': 'YAML value under the right parent',
           'instruction': 'Raise the connection pool of the cache (not of the database or the queue) from 10 to 25.',
           'edits': [('    host: cache.internal\n    port: 6379\n    pool: 10\n',
                      '    host: cache.internal\n    port: 6379\n    pool: 25\n')]},
    'e6': {'file': 'notes.md', 'title': 'Markdown line with trailing spaces',
           'instruction': 'Our room has changed: in "Where to find us", change Room 4.12, Building C to '
                          'Room 2.07, Building A.',
           'edits': [('Room 4.12, Building C  \n', 'Room 2.07, Building A  \n')]},
}
LANG = {'.py': 'python', '.yaml': 'yaml', '.md': 'markdown'}
FORMATS = ['A', 'B', 'C', 'E']


def original(task):
    return (FIXTURES / task['file']).read_text()


def expected(task):
    text = original(task)
    for old, new in task['edits']:
        assert text.count(old) == 1, (old, text.count(old))
        text = text.replace(old, new, 1)
    return text


def system3(fmt):
    base = (f'You are a coding assistant working on a project in {ROOT}. The user shows you a file and asks for '
            'a change. Make exactly the change asked for and nothing else.')
    if fmt == 'A':
        return base + (' Make the change with the edit tool: old_text is text copied exactly from the file, '
                       'including its indentation, and must appear in the file exactly once; new_text replaces '
                       'it. The file is shown in full, so you do not need to read it. When the change is made, '
                       'reply briefly.')
    if fmt == 'E':
        return base + (' Make the change with the apply_patch tool. A patch looks like this:\n\n'
                       '*** Begin Patch\n*** Update File: path/to/file.py\n@@ def example():\n'
                       ' a line before the change, unchanged\n-a line to remove\n+a line to add\n'
                       ' a line after the change, unchanged\n*** End Patch\n\n'
                       'Every line of a hunk starts with a space (context), "-" (removed) or "+" (added). Give '
                       'about three lines of context before and after each change, and an "@@" line naming the '
                       'function or section when that helps to locate it. The file is shown in full, so you do '
                       'not need to read it. When the change is made, reply briefly.')
    if fmt == 'B':
        return base + (' State the change as one or more search/replace blocks in your reply, in exactly this '
                       'form:\n\npath/to/file.py\n```\n<<<<<<< SEARCH\nthe exact lines to find, copied from '
                       'the file\n=======\nthe lines to put in their place\n>>>>>>> REPLACE\n```\n\nThe SEARCH '
                       'part must match the file exactly, including indentation, and must be unique in the '
                       'file; include enough lines to make it so.')
    return base + (' Reply with the complete new content of the file in a single fenced code block, with every '
                   'line of the file, changed or not, and nothing after it.')


def file_hints(task):
    """What Tureen could tell the model about the file it is editing."""
    text = original(task)
    lines = text.split('\n')
    hints = [f'The file has {text.count(chr(10))} lines.']
    if any(l.startswith('\t') for l in lines):
        hints.append('It is indented with tabs, not spaces; copy the tabs exactly.')
    elif any(l.startswith(' ') for l in lines):
        hints.append('It is indented with spaces; copy the number of spaces exactly.')
    if any(l.endswith('  ') for l in lines):
        hints.append('Some of its lines end with two spaces (a Markdown line break); keep them, also on a line you change.')
    return ' '.join(hints)


def system3_v2(fmt, task):
    target = f'{ROOT}/{task["file"]}'
    base = (f'You are a coding assistant working on a project in {ROOT}. The user shows you a file in full and '
            f'asks for a change. Make exactly the change asked for and nothing else. The file is {target}. '
            f'{file_hints(task)}')
    if fmt == 'A':
        return base + f"""

Make the change with the edit tool. The whole file is in the user's message, so you do not need to read it first.
1. Find the lines to change in the file.
2. Copy them into old_text exactly as they appear: the same indentation and the same spaces at line ends.
3. old_text must appear in the file exactly once. If it appears more than once, add neighbouring lines (for example the function's def line) until it is unique.
4. new_text is the same lines as old_text with only your change made. Every line of old_text that should stay must also be in new_text: whatever you leave out of new_text is deleted.
5. path is {target}.
6. When the edit has been applied, reply in one short sentence. Do not make the same edit again."""
    if fmt == 'B':
        return base + f"""

No tools are available: do not call a tool, write the blocks as plain text. Reply with one or more search/replace blocks and nothing else: no whole file, no explanation. A block is exactly:

{target}
<<<<<<< SEARCH
lines copied exactly from the file
=======
the same lines with your change made
>>>>>>> REPLACE

Rules:
1. The line before the block is the file's path, {target}, written in full.
2. The three marker lines are required, each on a line of its own: <<<<<<< SEARCH to start, ======= between the old and the new lines, >>>>>>> REPLACE to end.
3. The SEARCH part is copied exactly from the file, with the same indentation and the same spaces at line ends. It must appear in the file exactly once: if the lines you change occur more than once, add neighbouring lines until they are unique.
4. The REPLACE part is the SEARCH part with only your change made. Unchanged lines in SEARCH must also be in REPLACE, or they are deleted.
5. Include only the lines that change and a few lines around them, never the whole file.

For example (this line is not in your file), to change x = 1 to x = 2 in {target} you would reply:

{target}
<<<<<<< SEARCH
x = 1
=======
x = 2
>>>>>>> REPLACE"""
    if fmt == 'E':
        return base + f"""

Make the change with the apply_patch tool. The whole file is in the user's message, so you do not need to read it first. A patch looks like this (these lines are not in your file):

*** Begin Patch
*** Update File: {target}
@@ def example():
 a line before the change, unchanged
-a line as it is now
+the same line as it should be
 a line after the change, unchanged
*** End Patch

Rules:
1. Start with *** Begin Patch, then *** Update File: {target}, and finish with *** End Patch on a line of its own.
2. A hunk may start with @@ followed by the text of a line of the file that comes before the change, such as a def line, to say where it is. Never write line numbers: not @@ -4,7 +4,7 @@.
3. Every other line of a hunk starts with exactly one character: a space for an unchanged line, - for a line to remove, + for a line to add. The character comes before the line's own indentation: an unchanged line that starts with a tab is written as a space followed by the tab.
4. To change a line, write it once with - as it is now and once with + as it should be.
5. Give two or three unchanged lines before and after each change, copied exactly.
6. When the patch has been applied, reply in one short sentence."""
    return base + """

No tools are available: the file is in the user's message in full. Reply with the complete new content of the file, with your change made, in a single fenced code block, and write nothing after it.
1. Include every line of the file, changed or not, in order: the whole file, not only the part that changes.
2. Copy every unchanged line exactly. Do not shorten anything, and do not replace lines with a comment such as "# ... rest unchanged".
3. Change nothing except what the user asked for."""


def user3(task):
    path = f'{ROOT}/{task["file"]}'
    lang = LANG[Path(task['file']).suffix]
    return f'The file {path} contains:\n\n```{lang}\n{original(task)}```\n\n{task["instruction"]}'


def apply_reply(fmt, reply, mode_calls, content, target):
    """Apply one reply's edits to content. Returns (content, events) where events record each attempt."""
    events = []
    if fmt in ('A', 'E'):
        for call in mode_calls:
            name, arguments = call['name'], call['arguments']
            offered = SEVEN if fmt == 'A' else PATCH_TOOLS
            problem, detail = call_problem(call, offered)
            if problem:
                events.append({'tool': name, 'result': problem, 'detail': detail})
                continue
            if name == 'edit':
                if norm(arguments['path']) != norm(target):
                    events.append({'tool': name, 'result': 'wrong_file', 'path': arguments['path']})
                    continue
                result, rung = apply_edit(content, arguments['old_text'], arguments['new_text'])
                events.append({'tool': name, 'result': rung})
                content = result if result is not None else content
            elif name == 'apply_patch':
                result, rungs, problem = apply_patch(content, target, arguments['input'])
                events.append({'tool': name, 'result': problem or 'applied', 'rungs': rungs,
                               'anchors': [h['anchor'] for f in parse_patch(arguments['input'])[0] for h in f.get('hunks', [])]})
                content = result if result is not None else content
            elif name == 'write':
                if norm(arguments['path']) == norm(target):
                    content = arguments['content']
                    events.append({'tool': name, 'result': 'whole_file'})
                else:
                    events.append({'tool': name, 'result': 'wrong_file', 'path': arguments['path']})
            else:
                events.append({'tool': name, 'result': 'other_tool'})
    elif fmt == 'B':
        blocks, problems = parse_search_replace(reply.get('content') or '')
        for problem in problems:
            events.append({'tool': 'block', 'result': problem})
        for path, old, new in blocks:
            if path and norm(path) != norm(target) and Path(path).name != Path(target).name:
                events.append({'tool': 'block', 'result': 'wrong_file', 'path': path})
                continue
            result, rung = apply_edit(content, old, new, substring=False)
            events.append({'tool': 'block', 'result': rung})
            content = result if result is not None else content
    else:
        text, fenced = whole_file(reply.get('content') or '')
        events.append({'tool': 'whole', 'result': 'fenced' if fenced else 'no_fence'})
        content = text
    return content, events


def feedback(fmt, events):
    """What Tureen would tell the model after its edits."""
    lines = []
    for e in events:
        r = e['result']
        if r.split('+')[0] in RUNGS or r in ('applied', 'whole_file'):
            lines.append('Applied.')
        elif r.startswith('ambiguous'):
            lines.append('Error: the text to replace appears more than once in the file; include more '
                         'surrounding lines so that it is unique.')
        elif r == 'no_match' and fmt == 'E':
            lines.append('Error: failed to find the expected lines in the file. Context and "-" lines must match '
                         'the file exactly.')
        elif r == 'no_match':
            lines.append('Error: the text to replace was not found in the file. Copy it exactly from the file.')
        elif r in ('anchor_not_found', 'line_number_header'):
            bad = next((a for a in e.get('anchors', []) if a), '')
            lines.append(f"Error: failed to find context '{bad}' in the file.")
        elif r == 'bad_hunk_line':
            lines.append('Error: invalid patch: every hunk line must start with a space, "-" or "+".')
        elif r == 'other_tool':
            lines.append('')
        else:
            lines.append(f'Error: {r}' + (f' ({e["detail"]})' if e.get('detail') else ''))
    return lines


NO_BLOCK_V2 = ('Error: your reply has no search/replace block, so nothing was changed. Reply with a block: the '
               'line {target}, then <<<<<<< SEARCH, the lines copied exactly from the file, =======, the same '
               'lines with your change made, and >>>>>>> REPLACE. Do not send the whole file.')


def feedback_v2(fmt, events, target):
    """Fuller messages: say what was wrong and how to put it right."""
    lines = []
    for e in events:
        r = e['result']
        if r.split('+')[0] in RUNGS or r in ('applied', 'whole_file'):
            lines.append('Applied. The file now has your change; do not make it again.')
        elif r.startswith('ambiguous'):
            what = 'SEARCH part' if fmt == 'B' else 'old_text' if fmt == 'A' else 'context and "-" lines'
            new = 'REPLACE part' if fmt == 'B' else 'new_text' if fmt == 'A' else 'patch'
            lines.append(f'Error: the {what} appears more than once in the file, so nothing was changed. Add the '
                         f'neighbouring lines (for example the def line of the function) to the {what} so that it '
                         f'is unique, and add the same lines, unchanged, to the {new}, or they will be deleted.')
        elif r == 'no_match' and fmt == 'E':
            lines.append('Error: the context and "-" lines of the patch were not found in the file, so nothing was '
                         'changed. Copy them exactly from the file, each after its one-character prefix (a space or '
                         '"-"), with the same indentation. To change a line, write it once with "-" as it is now '
                         'and once with "+" as it should be.')
        elif r == 'no_match':
            what = 'SEARCH part' if fmt == 'B' else 'old_text'
            lines.append(f'Error: the {what} was not found in the file, so nothing was changed. Copy the lines '
                         'exactly as the file shows them, with the same indentation and spaces at line ends.')
        elif r in ('anchor_not_found', 'line_number_header'):
            bad = next((a for a in e.get('anchors', []) if a), '')
            lines.append(f"Error: failed to find context '{bad}' in the file. After @@ write the text of a line "
                         'of the file, such as a def line, or leave the @@ line empty; never line numbers.')
        elif r == 'no_end':
            lines.append('Error: the patch must end with the line *** End Patch.')
        elif r == 'bad_hunk_line':
            lines.append('Error: invalid patch: every hunk line must start with a space, "-" or "+".')
        elif r == 'wrong_file':
            lines.append(f'Error: this edit names {e.get("path")}, but the file to change is {target}. Use '
                         f'{target}, written in full.')
        elif r == 'other_tool':
            lines.append('')
        else:
            lines.append(f'Error: {r}' + (f' ({e["detail"]})' if e.get('detail') else ''))
    return lines


def drive_part3(server, model, task_id, fmt, think, temperature):
    task = EDIT_TASKS[task_id]
    target = f'{ROOT}/{task["file"]}'
    offered = SEVEN if fmt == 'A' else PATCH_TOOLS if fmt == 'E' else []
    mode = 'native'
    system = system3_v2(fmt, task) if PROMPTS == 'v2' else system3(fmt)
    messages = [{'role': 'system', 'content': system}, {'role': 'user', 'content': user3(task)}]
    tools = [TOOLS[n] for n in offered] or None
    content = original(task)
    turns = []
    for _ in range(1 if fmt == 'C' else 4):
        body, reply = server.chat(model, messages, tools, think, temperature)
        turns.append({'request': body, 'reply': reply})
        if reply['outcome'] != 'ok':
            break
        calls, _, _ = extract(mode, reply)
        if fmt in ('A', 'E') and not calls:
            break
        content, events = apply_reply(fmt, reply, calls, content, target)
        if fmt == 'B' and not events:
            if PROMPTS == 'v2' and content == original(task):
                # v2: nothing applied yet, so remind the model of the format instead of stopping
                messages = messages + [assistant_message(mode, reply),
                                       {'role': 'user', 'content': NO_BLOCK_V2.format(target=target)}]
                turns[-1]['feedback'] = [messages[-1]['content']]
                continue
            break
        if fmt == 'C':
            break
        messages = messages + [assistant_message(mode, reply)]
        notes = feedback_v2(fmt, events, target) if PROMPTS == 'v2' else feedback(fmt, events)
        if fmt == 'B':
            messages.append({'role': 'user', 'content': '\n'.join(notes)})
        else:
            for call, note, event in zip(calls, notes, events):
                if event['result'] == 'other_tool':
                    note = original(task) if call['name'] == 'read' and norm(
                        (call['arguments'] or {}).get('path')) == norm(target) else canned_result(call['name'], call['arguments'])
                messages.append(result_message(mode, call['name'] or 'unknown', note, call.get('id')))
        turns[-1]['feedback'] = notes
    return turns


def loose(text):
    """For 'right except whitespace': trailing spaces, tabs as spaces, blank-line runs and the final newline."""
    lines = [line.rstrip().replace('\t', '    ') for line in text.split('\n')]
    return re.sub(r'\n{3,}', '\n\n', '\n'.join(lines)).strip('\n')


def drift(original_text, expected_text, result_text):
    """Lines that differ from the expected file outside the region the task changes (whole-file format)."""
    ex, res = expected_text.split('\n'), result_text.split('\n')
    target = set()
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, original_text.split('\n'), ex, autojunk=False).get_opcodes():
        if tag != 'equal':
            target.update(range(j1 - 1, max(j2, j1 + 1) + 1))
    changed = dropped = 0
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, ex, res, autojunk=False).get_opcodes():
        if tag == 'equal' or set(range(i1, max(i2, i1 + 1))) <= target:
            continue
        changed += max(i2 - i1, j2 - j1)
        if tag in ('delete', 'replace'):
            dropped += max(0, (i2 - i1) - (j2 - j1))
    return changed, dropped


def score_part3(record):
    task, fmt = EDIT_TASKS[record['task']], record['format']
    target = f'{ROOT}/{task["file"]}'
    want = expected(task)
    content = original(task)
    events_all, first_correct = [], None
    out = {}
    for index, turn in enumerate(record['turns']):
        reply = turn['reply']
        if reply['outcome'] != 'ok':
            out['stopped'] = reply['outcome']
            break
        calls, _, _ = extract('native', reply)
        if fmt in ('A', 'E'):
            if not calls:
                if index == 0:
                    out['first_reply'] = 'text_call' if TEXT_CALL.search(reply.get('content') or '') else 'no_call'
                break
            if index == 0:
                offered = SEVEN if fmt == 'A' else PATCH_TOOLS
                kinds = [call_problem(c, offered)[0] for c in calls]
                out['first_reply'] = next((k for k in kinds if k), 'valid')
        content, events = apply_reply(fmt, reply, calls, content, target)
        events_all.append(events)
        if index == 0:
            first_correct = content == want
        if fmt == 'B' and not events:
            if index == 0:
                out['first_reply'] = 'no_blocks'
            continue   # v1 stopped here; v2 reminded the model, and the next reply may have blocks
    out['events'] = events_all
    out['correct'] = content == want
    out['correct_first'] = bool(first_correct)
    out['loose'] = loose(content) == loose(want)
    out['replies'] = len(record['turns'])
    out['unchanged'] = content == original(task)
    rungs = []
    for events in events_all:
        for e in events:
            if e['result'].split('+')[0] in RUNGS or e['result'].startswith('ambiguous') or e['result'] == 'no_match':
                rungs.append(e['result'])
            rungs.extend(e.get('rungs', []))
    out['rungs'] = rungs
    if fmt == 'C' and record['turns'] and record['turns'][0]['reply']['outcome'] == 'ok':
        out['drift_lines'], out['dropped_lines'] = drift(original(task), want, content)
    if 'stopped' in out:
        out['outcome'] = out['stopped']
    elif out['correct']:
        out['outcome'] = 'correct'
    elif out['loose']:
        out['outcome'] = 'whitespace_only'
    elif out['unchanged']:
        out['outcome'] = out.get('first_reply') if out.get('first_reply') not in (None, 'valid') else (
            rungs[-1] if rungs else 'unchanged')
    else:
        out['outcome'] = 'wrong_result'
    return out


# ------------------------------------------------------------------------------------------- running

def cell_key(r):
    return (r['phase'], r['server'], r['model'], r['think'], r['temperature'], r['part'], r['task'],
            r.get('mode') or r.get('format'), r['trial'], r.get('prompts', 'v1'))


def load(paths):
    records = []
    for path in paths:
        if Path(path).exists():
            with open(path) as handle:
                records.extend(json.loads(line) for line in handle if line.strip())
    return records


def cmd_run(args):
    global PROMPTS
    PROMPTS = args.prompts
    server = Server(args.server, args.url, args.timeout)
    existing = [r for r in load([args.out]) if r.get('type') == 'conversation']
    done = {cell_key(r) for r in existing}
    retry = set()
    if args.retry_errors:
        # Cells the server itself failed (not the model), run again; scoring then uses the retry.
        pattern = re.compile(args.retry_errors)
        retry = {cell_key(r) for r in existing if any(t['reply']['outcome'] == 'server_error'
                 and pattern.search(t['reply'].get('error') or '') for t in r['turns'])}
        retried = {cell_key(r) for r in existing if r.get('retry')}
        retry -= retried
        done = set()
    thinks = {'on': [True], 'off': [False], 'both': [False, True], 'none': [None]}[args.think]
    parts = [int(p) for p in args.part.split(',')]
    temps = [None] * args.trials + [0] * args.temp0
    out = open(args.out, 'a')

    def write(record):
        out.write(json.dumps(record, ensure_ascii=False) + '\n')
        out.flush()

    write({'type': 'meta', 'phase': args.phase, 'server': args.server, 'url': args.url, 'model': args.model,
           'at': datetime.datetime.now().isoformat(timespec='seconds'), 'num_ctx': NUM_CTX if args.server == 'ollama' else None,
           'max_out': MAX_OUT, 'timeout': args.timeout, 'prompts': args.prompts, 'describe': server.describe(args.model)})
    jobs = []
    for think in thinks:
        for part in parts:
            if part in (1, 2):
                modes = ['native'] if part == 1 else args.modes.split(',')
                tasks = [t for t in (args.tasks.split(',') if args.tasks else TASKS1) if t in TASKS1]
                for mode in modes:
                    for task in tasks:
                        for trial, temperature in enumerate(temps, 1):
                            jobs.append((think, part, task, mode, None, trial, temperature))
            if part == 3:
                tasks = [t for t in (args.tasks.split(',') if args.tasks else EDIT_TASKS) if t in EDIT_TASKS]
                for task in tasks:
                    for fmt in args.formats.split(','):
                        for trial, temperature in enumerate(temps, 1):
                            jobs.append((think, part, task, None, fmt, trial, temperature))
    started = time.monotonic()
    count = 0
    for think, part, task, mode, fmt, trial, temperature in jobs:
        record = {'type': 'conversation', 'phase': args.phase, 'server': args.server, 'model': args.model,
                  'think': think, 'temperature': temperature, 'part': part, 'task': task, 'trial': trial}
        if PROMPTS != 'v1':
            record['prompts'] = PROMPTS
        if mode:
            record['mode'] = mode
        else:
            record['format'] = fmt
        if cell_key(record) in done or (args.retry_errors and cell_key(record) not in retry):
            continue
        if args.retry_errors:
            record['retry'] = True
        record['started'] = datetime.datetime.now().isoformat(timespec='seconds')
        if part == 3:
            record['turns'] = drive_part3(server, args.model, task, fmt, think, temperature)
        else:
            record['turns'] = drive_part1(server, args.model, task, mode, think, temperature)
        record['num_ctx'] = NUM_CTX if args.server == 'ollama' else None
        write(record)
        count += 1
        score = (score_part3 if part == 3 else score_part1)(record)
        last = record['turns'][-1]['reply']
        print(f'[{count}/{len(jobs)} {time.monotonic() - started:7.0f}s] think={think} T={temperature} '
              f'part{part} {task} {mode or fmt} #{trial}: {score["outcome"]}  '
              f'({sum(t["reply"]["seconds"] for t in record["turns"]):.0f}s, in {last.get("prompt_tokens")} '
              f'out {last.get("output_tokens")})', flush=True)
    if args.unload:
        server.unload(args.model)
        write({'type': 'unload', 'model': args.model, 'at': datetime.datetime.now().isoformat(timespec='seconds')})
    out.close()


# ------------------------------------------------------------------------------------------- scoring

def scored(records):
    retried = {cell_key(r) for r in records if r.get('retry')}
    for r in records:
        if r.get('type') != 'conversation':
            continue
        if not r.get('retry') and cell_key(r) in retried:
            continue   # the server failed this one and it was run again
        yield r, (score_part3 if r['part'] == 3 else score_part1)(r)


def condition(r):
    think = {True: 'think on', False: 'think off', None: 'default'}[r['think']]
    prompts = ', prompts v2' if r.get('prompts', 'v1') != 'v1' else ''
    return f'{r["model"]} ({think}{prompts})'


def rate(items):
    n = len(items)
    k = sum(items)
    return f'{k}/{n}' if n else '–'


def truncation_flags(records):
    flags = []
    for r in records:
        if r.get('type') != 'conversation':
            continue
        for i, turn in enumerate(r['turns']):
            reply = turn['reply']
            p, o = reply.get('prompt_tokens'), reply.get('output_tokens')
            if p is None:
                continue
            estimate = len(json.dumps(turn['request'].get('messages')) + json.dumps(turn['request'].get('tools') or [])) / 4
            if r.get('num_ctx') and (p + (o or 0) >= r['num_ctx'] or p > 0.95 * r['num_ctx']):
                flags.append((r['model'], r['task'], i, p, o, 'near or over num_ctx'))
            elif p < 0.25 * estimate:
                flags.append((r['model'], r['task'], i, p, round(estimate), 'prompt count far below estimate'))
    return flags


def cmd_score(args):
    records = load(args.files)
    counts = collections.Counter()
    for r, s in scored(records):
        counts[(condition(r), r['part'], r['task'], r.get('mode') or r.get('format'), s['outcome'])] += 1
    for key, n in sorted(counts.items(), key=str):
        print(' | '.join(str(k) for k in key), n)
    flags = truncation_flags(records)
    print(f'\n{len(flags)} truncation flags')
    for f in flags[:50]:
        print(' ', f)


def table(rows, columns, cell):
    lines = ['| | ' + ' | '.join(columns) + ' |', '|---|' + '---|' * len(columns)]
    for row in rows:
        lines.append(f'| {row} | ' + ' | '.join(cell(row, c) for c in columns) + ' |')
    return '\n'.join(lines)


def cmd_report(args):
    records = load(args.files)
    results = list(scored(records))
    temp = {'default': lambda r: r['temperature'] is None, 't0': lambda r: r['temperature'] == 0,
            'all': lambda r: True}[args.temperature]
    results = [(r, s) for r, s in results if temp(r)]
    conds = sorted({condition(r) for r, _ in results})
    print(f'Temperature filter: {args.temperature}\n')

    for part, modes in ((1, ['native']), (2, ['json', 'text', 'action'])):
        for mode in modes:
            sub = [(r, s) for r, s in results if r['part'] == part and r.get('mode') == mode]
            if not sub:
                continue
            tasks = [t for t in TASKS1 if any(r['task'] == t for r, _ in sub)]
            print(f'### Part {part}, {mode}: success (strict) by task\n')
            print(table(conds, tasks, lambda c, t: rate([s['outcome'] in SUCCESS for r, s in sub
                                                         if condition(r) == c and r['task'] == t])))
            if any(r['task'] == 't3' for r, _ in sub):
                print('\nChain (t3), right answer within six replies: ' + ', '.join(
                    f'{c}: {rate([s["lenient"] for r, s in sub if condition(r) == c and r["task"] == "t3"])}'
                    for c in conds))
            print('\nEvery reply by class:\n')
            classes = collections.defaultdict(collections.Counter)
            for r, s in sub:
                for c in s['every_reply']:
                    classes[condition(r)][c] += 1
            names = sorted({c for v in classes.values() for c in v})
            print(table(conds, names, lambda c, n: str(classes[c][n]) if classes[c][n] else ''))
            print()

    sub = [(r, s) for r, s in results if r['part'] == 3]
    if sub:
        for metric, label in (('correct', 'file exactly right at the end'), ('correct_first', 'right after the first reply'),
                              ('loose', 'right apart from whitespace')):
            print(f'### Part 3: {label}\n')
            rows = [f'{c} · {f}' for c in conds for f in FORMATS]
            print(table(rows, list(EDIT_TASKS), lambda row, t: rate(
                [s[metric] for r, s in sub if f'{condition(r)} · {r["format"]}' == row and r['task'] == t])))
            print()
        print('### Part 3: outcome classes\n')
        rows = [f'{c} · {f}' for c in conds for f in FORMATS]
        classes = collections.defaultdict(collections.Counter)
        for r, s in sub:
            classes[f'{condition(r)} · {r["format"]}'][s['outcome']] += 1
        names = sorted({c for v in classes.values() for c in v})
        print(table(rows, names, lambda row, n: str(classes[row][n]) if classes[row][n] else ''))
        print('\n### Part 3: ladder rungs needed (every edit attempt)\n')
        rungs = collections.defaultdict(collections.Counter)
        for r, s in sub:
            for rung in s['rungs']:
                rungs[r['format']][rung] += 1
        names = sorted({c for v in rungs.values() for c in v})
        print(table([f for f in FORMATS if f in rungs], names, lambda f, n: str(rungs[f][n]) if rungs[f][n] else ''))
        whole = [(r, s) for r, s in sub if r['format'] == 'C' and 'drift_lines' in s]
        if whole:
            print('\n### Part 3, whole file: replies that changed lines outside the task, and lines dropped\n')
            print(table(conds, list(EDIT_TASKS), lambda c, t: ' / '.join([
                rate([s['drift_lines'] > 0 for r, s in whole if condition(r) == c and r['task'] == t]),
                str(sum(s['dropped_lines'] for r, s in whole if condition(r) == c and r['task'] == t))])))
        print()

    print('### Speed and tokens per reply (median)\n')
    stats = collections.defaultdict(lambda: collections.defaultdict(list))
    for r, s in results:
        for turn in r['turns']:
            reply = turn['reply']
            key = f'{condition(r)} · part {r["part"]}'
            if reply['outcome'] == 'ok':
                stats[key]['seconds'].append(reply['seconds'])
                for k in ('prompt_tokens', 'output_tokens'):
                    if reply.get(k) is not None:
                        stats[key][k].append(reply[k])
                stats[key]['thinking_chars'].append(len(reply.get('thinking') or ''))
                if reply.get('cost') is not None:
                    stats[key]['cost'].append(reply['cost'])
            stats[key]['outcomes'].append(reply['outcome'])
    cols = ['replies', 'seconds', 'prompt_tokens', 'output_tokens', 'thinking_chars', 'not ok', 'cost $']

    def cell(row, col):
        d = stats[row]
        if col == 'replies':
            return str(len(d['outcomes']))
        if col == 'cost $':
            return f'{sum(d["cost"]):.4f}' if d['cost'] else '–'
        if col == 'not ok':
            bad = collections.Counter(o for o in d['outcomes'] if o != 'ok')
            return ', '.join(f'{k} {v}' for k, v in bad.items()) or '0'
        return f'{statistics.median(d[col]):.0f}' if d[col] else '–'
    print(table(sorted(stats), cols, cell))
    flags = truncation_flags(records)
    print(f'\nTruncation flags: {len(flags)}')
    for f in flags[:20]:
        print('-', f)
    for r in records:
        if r.get('type') == 'meta':
            d = r['describe']
            print(f'\nMeta {r["model"]} @ {r["at"]}: num_ctx {r["num_ctx"]}, max_out {r["max_out"]}, '
                  f'{json.dumps({k: d.get(k) for k in ("server_version", "details", "size_bytes", "max_context")} if "details" in d else d)[:600]}')


# ------------------------------------------------------------------------------------------ self-test

def cmd_expected(args):
    out = FIXTURES / 'expected'
    out.mkdir(exist_ok=True)
    for name, task in EDIT_TASKS.items():
        (out / f'{name}-{task["file"]}').write_text(expected(task))
        print('wrote', out / f'{name}-{task["file"]}')


def cmd_selftest(args):
    ok = True

    def check(label, got, want):
        nonlocal ok
        good = got == want
        ok &= good
        print(('ok   ' if good else 'FAIL ') + label + ('' if good else f': got {got!r:.300}, want {want!r:.300}'))

    # Fixtures and reference edits.
    for name, task in EDIT_TASKS.items():
        check(f'{name} reference edit applies once', expected(task) != original(task), True)
    small, large, yaml, md = (original(EDIT_TASKS[t]) for t in ('e1', 'e3', 'e5', 'e6'))
    check('small.py is 40 lines', small.count('\n'), 40)
    check('large.py is 400 lines', large.count('\n'), 400)
    check('small.py has tabs', '\t' in small, True)
    check('notes.md has trailing spaces', '  \n' in md, True)
    check('short guard match is ambiguous', large.count('raise PermissionError("login required")'), 15)
    check('short pool match is ambiguous', yaml.count('pool: 10'), 3)

    # The ladder.
    e3 = EDIT_TASKS['e3']
    old, new = e3['edits'][0]
    check('ladder exact', apply_edit(large, old, new), (expected(e3), 'exact'))
    check('ladder ambiguous short',
          apply_edit(large, '        raise PermissionError("login required")\n', 'x\n')[1], 'ambiguous@exact')
    check('ladder trailing ws', apply_edit(large, old.replace('\n', '   \n'), new), (expected(e3), 'trailing_ws'))
    check('ladder blank edges', apply_edit(large, '\n\n' + old + '\n', new), (expected(e3), 'blank_edges'))
    body_old = old.split('\n', 1)[1]          # without the def line: indented 4 and 8
    body_new = new.split('\n', 1)[1]
    shift = lambda text: ''.join(line[2:] + '\n' for line in text.rstrip('\n').split('\n'))
    check('ladder indent shift (model indented 2 less)', apply_edit(large, shift(body_old), shift(body_new)),
          (expected(e3), 'indent_shift'))
    e2 = EDIT_TASKS['e2']
    spaces_old = '    values = [v for v in values if v is not None]\n'
    check('one line, tab given as spaces: indent shift', apply_edit(small, spaces_old, '    x\n')[1], 'indent_shift')
    two = '    return {\n        "count": len(values),\n'
    check('two depths, tabs given as spaces: no match', apply_edit(small, two, 'x\n')[1], 'no_match')
    check('ladder no match', apply_edit(large, 'nothing like this\n', 'x')[1], 'no_match')
    e6 = EDIT_TASKS['e6']
    got, rung = apply_edit(md, 'Room 4.12, Building C', 'Room 2.07, Building A')
    check('md: substring without trailing spaces is exact', rung, 'exact')
    check('md: and keeps the trailing spaces', got == expected(e6), True)
    got, rung = apply_edit(md, 'Platform team\nRoom 4.12, Building C\n', 'Platform team\nRoom 2.07, Building A\n')
    check('md: two lines without spaces need trailing_ws', rung, 'trailing_ws')
    check('md: and lose the hard break (not expected)', got == expected(e6), False)
    check('md: but loose-equal', loose(got) == loose(expected(e6)), True)

    # Search/replace blocks.
    reply = ('Here is the change:\n\nconfig.yaml\n```\n<<<<<<< SEARCH\n    host: cache.internal\n    port: 6379\n'
             '    pool: 10\n=======\n    host: cache.internal\n    port: 6379\n    pool: 25\n>>>>>>> REPLACE\n```\n')
    e5 = EDIT_TASKS['e5']
    content, events = apply_reply('B', {'content': reply}, [], yaml, f'{ROOT}/config.yaml')
    check('B block applies', (content == expected(e5), events), (True, [{'tool': 'block', 'result': 'exact'}]))
    bad = reply.replace('    host: cache.internal\n    port: 6379\n    pool: 10\n=', '    pool: 10\n=')
    content, events = apply_reply('B', {'content': bad}, [], yaml, f'{ROOT}/config.yaml')
    check('B short block is ambiguous', events[0]['result'], 'ambiguous@exact')

    # Patches.
    patch = ('*** Begin Patch\n*** Update File: /srv/project/config.yaml\n@@ cache:\n'
             '     host: cache.internal\n     port: 6379\n-    pool: 10\n+    pool: 25\n     timeout: 30\n*** End Patch')
    result, rungs, problem = apply_patch(yaml, f'{ROOT}/config.yaml', patch)
    check('E patch applies', (result == expected(e5), rungs, problem), (True, ['exact'], None))
    short = ('*** Begin Patch\n*** Update File: config.yaml\n@@ cache:\n-    pool: 10\n+    pool: 25\n*** End Patch')
    result, rungs, problem = apply_patch(yaml, f'{ROOT}/config.yaml', short)
    check('E anchor makes a short hunk land in the right place', (result == expected(e5), rungs, problem),
          (True, ['exact+first'], None))
    noanchor = short.replace('@@ cache:\n', '')
    result, rungs, problem = apply_patch(yaml, f'{ROOT}/config.yaml', noanchor)
    check('E short hunk without anchor lands on the first (database) pool', (result != expected(e5), problem),
          (True, None))
    nospace = patch.replace('\n     host', '\n    host')
    check('E context line missing its space: misindented, no match', apply_patch(yaml, f'{ROOT}/config.yaml', nospace)[2], 'no_match')
    check('E bad line', apply_patch(yaml, f'{ROOT}/config.yaml', patch.replace('-    pool', '*    pool'))[2], 'bad_hunk_line')
    e4 = EDIT_TASKS['e4']
    old4, new4 = e4['edits'][0]
    hunk = '\n'.join(' ' + l for l in old4.rstrip('\n').split('\n'))
    hunk += '\n' + '\n'.join('+' + l for l in new4[len(old4):].rstrip('\n').split('\n'))
    patch4 = f'*** Begin Patch\n*** Update File: large.py\n@@ def format_currency(amount):\n{hunk}\n*** End Patch'
    result, rungs, problem = apply_patch(large, f'{ROOT}/large.py', patch4)
    check('E insertion with backslashes', (result == expected(e4), problem), (True, None))

    # Whole file and drift.
    text = '```python\n' + expected(EDIT_TASKS['e1']) + '```'
    check('C whole file', whole_file(text)[0] == expected(EDIT_TASKS['e1']), True)
    dropped = expected(EDIT_TASKS['e1']).replace('import statistics\n', '')
    check('C drift counts a dropped line', drift(small, expected(EDIT_TASKS['e1']), dropped), (1, 1))
    check('C no drift when right', drift(small, expected(EDIT_TASKS['e1']), expected(EDIT_TASKS['e1'])), (0, 0))

    # Part 1 classification.
    def r(content='', calls=()):
        return {'outcome': 'ok', 'content': content, 'tool_calls': list(calls)}
    t1 = TASKS1['t1']
    check('valid call', classify('native', r(calls=[{'name': 'ls', 'arguments': {'path': 'src'}}]), SEVEN, t1['tools'], t1['check']), 'valid')
    check('wrong tool', classify('native', r(calls=[{'name': 'shell', 'arguments': {'command': 'ls src'}}]), SEVEN, t1['tools'], t1['check']), 'wrong_tool')
    check('schema fail', classify('native', r(calls=[{'name': 'ls', 'arguments': {'dir': 'src'}}]), SEVEN, t1['tools'], t1['check']), 'schema_fail')
    check('invalid json', classify('native', r(calls=[{'name': 'ls', 'arguments': '{"path": "src"'}]), SEVEN, t1['tools'], t1['check']), 'invalid_json')
    check('call as text', classify('native', r('<tool_call>{"name": "ls", "arguments": {"path": "src"}}</tool_call>'), SEVEN, t1['tools'], t1['check']), 'text_call')
    check('no call', classify('native', r('The src folder has some files.'), SEVEN, t1['tools'], t1['check']), 'no_call')
    check('null optional fails schema', classify('native', r(calls=[{'name': 'read', 'arguments': {'path': 'README.md', 'offset': None}}]), SEVEN, {'read'}), 'schema_fail')
    check('json mode call', classify('json', r('{"tool": "ls", "arguments": {"path": "/srv/project/src"}}'), SEVEN, t1['tools'], t1['check']), 'valid')
    check('json mode answer', classify('json', r('{"tool": "answer", "answer": "Port 8443."}'), SEVEN, answer=lambda t: '8443' in t), 'answered')
    check('text mode call', classify('text', r('<tool_call>\n{"name": "ls", "arguments": {"path": "src"}}\n</tool_call>'), SEVEN, t1['tools'], t1['check']), 'valid')
    check('text mode broken json', classify('text', r('<tool_call>\n{"name": "ls", "arguments": {"path": "src"}\n</tool_call>'), SEVEN, t1['tools'], t1['check']), 'invalid_json')
    t5a = TASKS1['t5a']
    check('t5a exact content', classify('native', r(calls=[{'name': 'write', 'arguments': {'path': 'hello.py', 'content': HELLO}}]), SEVEN, t5a['tools'], t5a['check']), 'valid')
    check('t5a lost backslash', classify('native', r(calls=[{'name': 'write', 'arguments': {'path': 'hello.py', 'content': HELLO.replace('\\\\', '\\')}}]), SEVEN, t5a['tools'], t5a['check']), 'wrong_args')
    check('wire_openai ids', [m.get('tool_call_id') for m in wire_openai(part1_messages(TASKS1['t6'], 'native', SEVEN))], [None, None, None, 'call00001'])
    print('\nall ok' if ok else '\nSOME FAILED')
    sys.exit(0 if ok else 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='command', required=True)
    run = sub.add_parser('run')
    run.add_argument('--server', choices=['ollama', 'openai', 'openrouter'], required=True)
    run.add_argument('--url', default='', help='not needed for openrouter')
    run.add_argument('--model', required=True)
    run.add_argument('--phase', default='1')
    run.add_argument('--think', choices=['on', 'off', 'both', 'none'], default='both')
    run.add_argument('--part', default='1,3')
    run.add_argument('--tasks', default='')
    run.add_argument('--formats', default=','.join(FORMATS))
    run.add_argument('--modes', default='json,text', help='part 2 fallbacks')
    run.add_argument('--trials', type=int, default=5, help='at the server default temperature')
    run.add_argument('--temp0', type=int, default=1, help='extra trials at temperature 0')
    run.add_argument('--timeout', type=int, default=TIMEOUT)
    run.add_argument('--unload', action='store_true', help='unload the model when done')
    run.add_argument('--retry-errors', default='', help='regex: run again the cells whose server error matches')
    run.add_argument('--prompts', choices=['v1', 'v2'], default='v1', help='v2: fuller instructions and errors')
    run.add_argument('--out', required=True)
    run.set_defaults(func=cmd_run)
    score = sub.add_parser('score')
    score.add_argument('files', nargs='+')
    score.set_defaults(func=cmd_score)
    report = sub.add_parser('report')
    report.add_argument('files', nargs='+')
    report.add_argument('--temperature', choices=['default', 't0', 'all'], default='all')
    report.set_defaults(func=cmd_report)
    sub.add_parser('selftest').set_defaults(func=cmd_selftest)
    sub.add_parser('expected').set_defaults(func=cmd_expected)
    args = parser.parse_args()
    args.func(args)


if __name__ == '__main__':
    main()
