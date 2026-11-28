#!/usr/bin/env python3
"""D7: what Ubuntu's Inference Manager does at http://localhost:8400, with small requests.

Standard library only. Run on the host:

    python3 d7.py run OUT.jsonl [LOG]     every part
    python3 d7.py idle OUT.jsonl [LOG]    watch the two servers' memory until they sleep (about 11 minutes)

Safety:
- Requests go only to localhost:8400 and only to the two models named in MODELS. No other model
  is asked for, so no other model is loaded. Nothing is installed, switched or configured.
- Before a model's first request the script reads MemAvailable and stops if it is under FLOOR_GB.
- Every request has a timeout. The commands it runs (`ps`, `free`, `snap list`, `inference status`,
  `flatpak run --command=python3`) only read, and each has a timeout that ends that one child.
  No signal is sent to any other process.
- Tureen is never started and its data is never opened. The Flatpak part runs python3 in the
  app's sandbox with the app's published permissions and no override.
- Prompts hold nothing personal.
"""

from __future__ import annotations

import json
import os
import platform
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request

BASE = 'http://localhost:8400'
SMALL = 'smollm2/smollm2-135m'
QWEN = 'qwen3-5/qwen-3-5-0.8b-q4-k-m'
MODELS = (SMALL, QWEN)
APP = 'io.github.jackrabbithanna.Tureen'
FLOOR_GB = 6.0
TIMEOUT = 300
NO_THINK = {'chat_template_kwargs': {'enable_thinking': False}}

TOOL = {'type': 'function', 'function': {
    'name': 'get_weather',
    'description': 'Get the current weather for a city.',
    'parameters': {'type': 'object', 'properties': {'city': {'type': 'string', 'description': 'The city name'}},
                   'required': ['city']}}}
TOOL_PROMPT = 'What is the weather in Paris right now? Use the get_weather tool.'
TOOL_RESULT = '{"city": "Paris", "temperature_c": 18, "conditions": "light rain"}'
SCHEMA = {'type': 'object', 'properties': {'animal': {'type': 'string'}, 'legs': {'type': 'integer'}},
          'required': ['animal', 'legs'], 'additionalProperties': False}

OUT = None
LOG = None
T0 = time.time()


def record(part, case, **fields):
    row = dict(part=part, case=case, at=round(time.time() - T0, 2), **fields)
    line = json.dumps(row, ensure_ascii=False)
    OUT.write(line + '\n')
    OUT.flush()
    short = line if len(line) < 1500 else line[:1500] + ' …'
    text = f'[{row["at"]:8.2f}] {part} {case} {short}'
    print(text, flush=True)
    if LOG:
        LOG.write(text + '\n')
        LOG.flush()
    return row


def command(args, timeout=30):
    try:
        done = subprocess.run(args, capture_output=True, text=True, timeout=timeout)
        return {'exit': done.returncode, 'out': done.stdout.strip(), 'err': done.stderr.strip()}
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {'error': repr(exc)}


def meminfo():
    wanted = ('MemTotal', 'MemFree', 'MemAvailable', 'Buffers', 'Cached', 'SwapTotal', 'SwapFree')
    with open('/proc/meminfo') as handle:
        rows = dict(line.split(':', 1) for line in handle)
    return {key: round(int(rows[key].split()[0]) / 1048576, 2) for key in wanted}  # GiB


def servers():
    """The llama-server processes of the providers: pid, resident MiB and the alias each serves. Read only."""
    found = []
    listing = command(['ps', '-eo', 'pid,rss,args']).get('out', '')
    for line in listing.splitlines():
        parts = line.split(None, 2)
        if len(parts) == 3 and parts[2].startswith('llama-server ') and '/snap/' in parts[2]:
            words = parts[2].split()
            alias = words[words.index('--alias') + 1] if '--alias' in words else '?'
            found.append({'pid': int(parts[0]), 'rss_mib': round(int(parts[1]) / 1024), 'alias': alias})
    return found


def memory(part, case):
    return record(part, case, meminfo_gib=meminfo(), servers=servers(), free_h=command(['free', '-h']).get('out'))


def guard(model):
    """Stop before a model's first request if memory is short."""
    available = meminfo()['MemAvailable']
    record('guard', model, available_gib=available, floor_gib=FLOOR_GB, ok=available >= FLOOR_GB)
    if available < FLOOR_GB:
        record('guard', 'stopped', reason=f'MemAvailable {available} GiB is under {FLOOR_GB} GiB; {model} not asked')
        sys.exit(3)


def http(method, path, body=None, headers=None, timeout=TIMEOUT):
    """One request. Returns status, headers, text, parsed JSON where it parses, and seconds."""
    data = json.dumps(body).encode() if body is not None else None
    request = urllib.request.Request(BASE + path, data=data, method=method)
    if data is not None:
        request.add_header('Content-Type', 'application/json')
    for key, value in (headers or {}).items():
        request.add_header(key, value)
    start = time.monotonic()
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            status, heads, raw = response.status, dict(response.headers), response.read()
    except urllib.error.HTTPError as exc:
        status, heads, raw = exc.code, dict(exc.headers), exc.read()
    except Exception as exc:  # refused, timed out
        return {'error': repr(exc), 'seconds': round(time.monotonic() - start, 3)}
    text = raw.decode('utf-8', 'replace')
    result = {'status': status, 'headers': heads, 'seconds': round(time.monotonic() - start, 3)}
    try:
        result['json'] = json.loads(text)
    except ValueError:
        result['text'] = text[:2000]
    return result


def chat(model, messages, max_tokens=64, **extra):
    return dict(model=model, messages=messages, max_tokens=max_tokens, **extra)


def stream(body, timeout=TIMEOUT):
    """A streamed chat. Returns the timings as seen by the client, the text put together and the last chunks."""
    body = dict(body, stream=True, stream_options={'include_usage': True})
    request = urllib.request.Request(BASE + '/v1/chat/completions', data=json.dumps(body).encode(), method='POST')
    request.add_header('Content-Type', 'application/json')
    start = time.monotonic()
    out = {'chunks': 0, 'content': '', 'reasoning': '', 'tool_calls': {}, 'done_marker': False}
    chunks = []
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            out['status'] = response.status
            out['content_type'] = response.headers.get('Content-Type')
            out['headers_seconds'] = round(time.monotonic() - start, 3)
            for raw in response:
                line = raw.decode('utf-8', 'replace').rstrip('\r\n')
                if not line:
                    continue
                if not line.startswith('data:'):
                    out.setdefault('other_lines', []).append(line[:200])
                    continue
                payload = line[5:].strip()
                if payload == '[DONE]':
                    out['done_marker'] = True
                    continue
                chunk = json.loads(payload)
                now = round(time.monotonic() - start, 3)
                out['chunks'] += 1
                chunks.append(chunk)
                for choice in chunk.get('choices') or []:
                    delta = choice.get('delta') or {}
                    if delta.get('content'):
                        out.setdefault('first_content_seconds', now)
                        out['content'] += delta['content']
                    if delta.get('reasoning_content'):
                        out.setdefault('first_reasoning_seconds', now)
                        out['reasoning'] += delta['reasoning_content']
                    for call in delta.get('tool_calls') or []:
                        out.setdefault('first_tool_call_seconds', now)
                        slot = out['tool_calls'].setdefault(str(call.get('index', 0)),
                                                            {'id': None, 'name': '', 'arguments': '', 'pieces': 0})
                        slot['id'] = call.get('id') or slot['id']
                        function = call.get('function') or {}
                        slot['name'] += function.get('name') or ''
                        slot['arguments'] += function.get('arguments') or ''
                        slot['pieces'] += 1
                    if choice.get('finish_reason'):
                        out['finish_reason'] = choice['finish_reason']
                if chunk.get('usage'):
                    out['usage'] = chunk['usage']
                if chunk.get('timings'):
                    out['timings'] = chunk['timings']
    except urllib.error.HTTPError as exc:
        out['status'] = exc.code
        out['error_body'] = exc.read().decode('utf-8', 'replace')[:2000]
    except Exception as exc:
        out['error'] = repr(exc)
    out['total_seconds'] = round(time.monotonic() - start, 3)
    out['first_chunk'] = chunks[0] if chunks else None
    out['last_chunks'] = chunks[-2:]
    firsts = [out[key] for key in ('first_content_seconds', 'first_reasoning_seconds', 'first_tool_call_seconds')
              if key in out]
    if firsts:
        out['first_token_seconds'] = min(firsts)
        tokens = (out.get('usage') or {}).get('completion_tokens')
        span = out['total_seconds'] - out['first_token_seconds']
        if tokens and tokens > 1 and span > 0:
            out['client_tokens_per_second'] = round((tokens - 1) / span, 1)
    return out


def well_formed(calls):
    """Whether a list of tool calls in the OpenAI form is usable: a name we defined and arguments that parse."""
    notes = []
    if not calls:
        return False, ['no tool_calls']
    for call in calls:
        function = call.get('function') or call
        name, arguments = function.get('name'), function.get('arguments')
        if name != 'get_weather':
            notes.append(f'name {name!r}')
        try:
            parsed = json.loads(arguments) if isinstance(arguments, str) else None
        except ValueError:
            parsed = None
        if not isinstance(parsed, dict):
            notes.append(f'arguments do not parse as an object: {arguments!r}')
        elif not isinstance(parsed.get('city'), str):
            notes.append(f'no city string: {parsed!r}')
        if not call.get('id'):
            notes.append('no id')
    return not notes, notes


# ---------------------------------------------------------------- parts

def part0():
    record('0', 'machine', kernel=platform.release(), machine=platform.machine(), python=platform.python_version(),
           snap=command(['snap', 'list', 'inference']).get('out'),
           status=command(['inference', 'status', '--format', 'json']).get('out'),
           models_cli=command(['inference', 'models']).get('out'),
           disk=command(['df', '-h', '/']).get('out'))
    memory('0', 'memory-at-start')


def part1():
    for path in ('/', '/v1', '/v1/', '/v1/models', '/health', '/v1/health', '/props', '/v1/props', '/slots',
                 '/metrics', '/status', '/v1/status', '/v1/providers', '/v1/engines', '/api/tags', '/version',
                 '/v1/version', '/v1/embeddings', '/v1/chat/completions', '/v1/completions', '/v1/responses',
                 '/v1/systemone'):
        answer = http('GET', path, timeout=15)
        record('1', 'GET ' + path, status=answer.get('status'), body=answer.get('json', answer.get('text')),
               headers=answer.get('headers') if path in ('/v1/', '/v1/models') else None, error=answer.get('error'))
    for model in MODELS:
        for path in ('/v1/health', '/v1/props', '/v1/slots', '/v1/models'):
            answer = http('GET', f'{path}?model={model}', timeout=15)
            record('1', f'GET {path}?model={model}', status=answer.get('status'),
                   body=answer.get('json', answer.get('text')), error=answer.get('error'))
    answer = http('OPTIONS', '/v1/chat/completions', headers={'Origin': 'http://example.invalid',
                                                               'Access-Control-Request-Method': 'POST'}, timeout=15)
    record('1', 'OPTIONS /v1/chat/completions', status=answer.get('status'), headers=answer.get('headers'),
           error=answer.get('error'))
    message = [{'role': 'user', 'content': 'Hi'}]
    for case, body in (('unknown-model', chat('nothing/such-model', message, 4)),
                       ('no-model', {'messages': message, 'max_tokens': 4}),
                       ('bare-id-without-provider', chat('smollm2-135m', message, 4))):
        answer = http('POST', '/v1/chat/completions', body, timeout=30)
        record('1', 'POST chat ' + case, status=answer.get('status'), body=answer.get('json', answer.get('text')),
               error=answer.get('error'))
    memory('1', 'memory-after-routes')


def part2_6(model, think_extra):
    """Cold load, then chat plain and streamed, for one model."""
    guard(model)
    before = memory('6', f'before-first-request {model}')
    message = [{'role': 'user', 'content': 'Say hello in five words.'}]
    answer = http('POST', '/v1/chat/completions', chat(model, message, 32, **think_extra))
    record('6', f'first-request {model}', status=answer.get('status'), seconds=answer.get('seconds'),
           body=answer.get('json', answer.get('text')), error=answer.get('error'),
           asleep_before=[s for s in before['servers']])
    memory('6', f'after-first-request {model}')

    message = [{'role': 'user', 'content': 'Name three colours of the rainbow.'}]
    answer = http('POST', '/v1/chat/completions', chat(model, message, 64, **think_extra))
    record('2', f'chat-plain {model}', status=answer.get('status'), seconds=answer.get('seconds'),
           body=answer.get('json', answer.get('text')), headers=answer.get('headers'), error=answer.get('error'))
    record('2', f'chat-stream {model}', **stream(chat(model, message, 64, **think_extra)))
    message = [{'role': 'user', 'content': 'Count from one to thirty in words.'}]
    record('2', f'chat-stream-longer {model}', **stream(chat(model, message, 128, **think_extra)))
    if think_extra:
        message = [{'role': 'user', 'content': 'What is 7 plus 5?'}]
        record('2', f'chat-stream-thinking-default {model}', **stream(chat(model, message, 128)))
        answer = http('POST', '/v1/chat/completions', chat(model, message, 128))
        record('2', f'chat-plain-thinking-default {model}', status=answer.get('status'),
               seconds=answer.get('seconds'), body=answer.get('json', answer.get('text')), error=answer.get('error'))


def part3(model, think_extra):
    user = {'role': 'user', 'content': TOOL_PROMPT}
    body = chat(model, [user], 128, tools=[TOOL], **think_extra)
    answer = http('POST', '/v1/chat/completions', body)
    reply = (((answer.get('json') or {}).get('choices') or [{}])[0].get('message')) or {}
    calls = reply.get('tool_calls') or []
    good, notes = well_formed(calls)
    record('3', f'tool-plain {model}', status=answer.get('status'), seconds=answer.get('seconds'),
           body=answer.get('json', answer.get('text')), well_formed=good, notes=notes, error=answer.get('error'))

    streamed = stream(body)
    stream_calls = [{'id': c['id'], 'function': {'name': c['name'], 'arguments': c['arguments']}}
                    for c in streamed['tool_calls'].values()]
    stream_good, stream_notes = well_formed(stream_calls)
    record('3', f'tool-stream {model}', well_formed=stream_good, notes=stream_notes, **streamed)

    # tool_choice required: does the server force a call from a model that would not make one?
    forced = http('POST', '/v1/chat/completions', dict(body, tool_choice='required'))
    forced_reply = (((forced.get('json') or {}).get('choices') or [{}])[0].get('message')) or {}
    forced_good, forced_notes = well_formed(forced_reply.get('tool_calls') or [])
    record('3', f'tool-plain-required {model}', status=forced.get('status'), seconds=forced.get('seconds'),
           body=forced.get('json', forced.get('text')), well_formed=forced_good, notes=forced_notes,
           error=forced.get('error'))

    # The tool result goes back. If the model made no usable call, a correct one is written for it,
    # so that what it does with a result is still seen; `call_from` says which.
    if good:
        assistant, call_from = dict(reply), 'the model'
        assistant.setdefault('content', None)
    else:
        call_from = 'written by the script'
        assistant = {'role': 'assistant', 'content': None, 'tool_calls': [
            {'id': 'call_d7', 'type': 'function',
             'function': {'name': 'get_weather', 'arguments': '{"city": "Paris"}'}}]}
    assistant = {key: value for key, value in assistant.items() if key in ('role', 'content', 'tool_calls')}
    result = {'role': 'tool', 'tool_call_id': assistant['tool_calls'][0]['id'], 'content': TOOL_RESULT}
    follow = chat(model, [user, assistant, result], 96, tools=[TOOL], **think_extra)
    answer = http('POST', '/v1/chat/completions', follow)
    final = (((answer.get('json') or {}).get('choices') or [{}])[0].get('message')) or {}
    text = final.get('content') or ''
    record('3', f'tool-result-back {model}', call_from=call_from, status=answer.get('status'),
           seconds=answer.get('seconds'), body=answer.get('json', answer.get('text')),
           mentions_18='18' in text, mentions_rain='rain' in text.lower(),
           called_again=bool(final.get('tool_calls')), error=answer.get('error'))


def part4(model):
    for case, body in (('string', {'model': model, 'input': 'A short sentence to embed.'}),):
        answer = http('POST', '/v1/embeddings', body, timeout=60)
        payload = answer.get('json')
        vector = None
        if isinstance(payload, dict) and payload.get('data'):
            vector = payload['data'][0].get('embedding')
            payload = dict(payload, data=f'{len(payload["data"])} item(s), left out')
        record('4', f'embeddings-{case} {model}', status=answer.get('status'), seconds=answer.get('seconds'),
               dimension=len(vector) if isinstance(vector, list) else None,
               body=payload if payload is not None else answer.get('text'), error=answer.get('error'))


def part5(model, think_extra):
    message = [{'role': 'user', 'content': 'Give one animal and how many legs it has, as JSON.'}]
    formats = (('json_schema', {'type': 'json_schema',
                                'json_schema': {'name': 'animal', 'strict': True, 'schema': SCHEMA}}),
               ('json_object', {'type': 'json_object'}))
    for case, response_format in formats:
        answer = http('POST', '/v1/chat/completions',
                      chat(model, message, 64, response_format=response_format, **think_extra))
        text = ((((answer.get('json') or {}).get('choices') or [{}])[0].get('message')) or {}).get('content') or ''
        try:
            parsed = json.loads(text)
        except ValueError:
            parsed = None
        fits = (isinstance(parsed, dict) and set(parsed) == {'animal', 'legs'}
                and isinstance(parsed['animal'], str) and isinstance(parsed['legs'], int)
                and not isinstance(parsed['legs'], bool))
        record('5', f'{case} {model}', status=answer.get('status'), seconds=answer.get('seconds'), content=text,
               parses=parsed is not None, fits_schema=fits,
               body=None if answer.get('status') == 200 else answer.get('json', answer.get('text')),
               finish_reason=(((answer.get('json') or {}).get('choices') or [{}])[0]).get('finish_reason'),
               error=answer.get('error'))
    # A schema the prompt does not ask for: is it the server that enforces it?
    answer = http('POST', '/v1/chat/completions',
                  chat(model, [{'role': 'user', 'content': 'Say hello.'}], 64,
                       response_format=formats[0][1], **think_extra))
    text = ((((answer.get('json') or {}).get('choices') or [{}])[0].get('message')) or {}).get('content') or ''
    try:
        parsed = json.loads(text)
    except ValueError:
        parsed = None
    record('5', f'json_schema-unprompted {model}', status=answer.get('status'), content=text,
           parses=isinstance(parsed, dict), keys=sorted(parsed) if isinstance(parsed, dict) else None,
           error=answer.get('error'))


def part6_after():
    """Both models have been asked. Is the first still loaded, and is it still quick?"""
    memory('6', 'both-asked')
    message = [{'role': 'user', 'content': 'Say hello in five words.'}]
    for model, extra in ((SMALL, {}), (QWEN, NO_THINK), (SMALL, {})):
        answer = http('POST', '/v1/chat/completions', chat(model, message, 32, **extra))
        body = answer.get('json') or {}
        record('6', f'warm-request {model}', status=answer.get('status'), seconds=answer.get('seconds'),
               timings=body.get('timings'), usage=body.get('usage'), error=answer.get('error'))
    memory('6', 'after-turns')


def part7():
    code = ("import json,os,urllib.request\n"
            "out={}\n"
            "for p in ('/v1/','/v1/models'):\n"
            "    try:\n"
            "        with urllib.request.urlopen('http://localhost:8400'+p,timeout=10) as r:\n"
            "            out[p]={'status':r.status,'body':json.loads(r.read())}\n"
            "    except Exception as e:\n"
            "        out[p]={'error':repr(e)}\n"
            "try:\n"
            "    with urllib.request.urlopen('http://127.0.0.1:8400/v1/',timeout=10) as r:\n"
            "        out['127.0.0.1']={'status':r.status}\n"
            "except Exception as e:\n"
            "    out['127.0.0.1']={'error':repr(e)}\n"
            "out['sees']={p:os.path.exists(p) for p in ('/snap','/snap/smollm2','/var/snap/inference/common/onboarded-snaps.json','/run/snapd.socket')}\n"
            "out['flatpak_info']=os.path.exists('/.flatpak-info')\n"
            "print(json.dumps(out))\n")
    listed = command(['flatpak', 'list', '--app', '--columns=application,version,branch,installation'])
    record('7', 'flatpak-list', installed=APP in listed.get('out', ''),
           line=[row for row in listed.get('out', '').splitlines() if APP in row])
    record('7', 'permissions', shown=command(['flatpak', 'info', '--show-permissions', APP]).get('out'))
    if APP not in listed.get('out', ''):
        record('7', 'not-run', reason='the app is not installed; the build folder route was not scripted')
        return
    done = command(['flatpak', 'run', '--command=python3', APP, '-c', code], timeout=90)
    try:
        inside = json.loads(done.get('out', ''))
    except ValueError:
        inside = None
    record('7', 'from-the-sandbox', how='flatpak run --command=python3 ' + APP + ' -c …, no override',
           inside=inside, raw=None if inside else done)


def one_stream(model, extra, label, results, start_gate, prompt, max_tokens):
    start_gate.wait()
    began = time.time()
    out = stream(chat(model, [{'role': 'user', 'content': prompt}], max_tokens, **extra))
    results[label] = {'began': round(began - T0, 3), 'ended': round(time.time() - T0, 3),
                      'status': out.get('status'), 'first_token_seconds': out.get('first_token_seconds'),
                      'total_seconds': out.get('total_seconds'), 'usage': out.get('usage'),
                      'timings': out.get('timings'), 'finish_reason': out.get('finish_reason'),
                      'error': out.get('error'), 'error_body': out.get('error_body'), 'content': out.get('content')}


def together(case, jobs, prompt, max_tokens):
    results, gate = {}, threading.Event()
    threads = [threading.Thread(target=one_stream, args=(model, extra, label, results, gate, prompt, max_tokens))
               for label, model, extra in jobs]
    for thread in threads:
        thread.start()
    gate.set()
    for thread in threads:
        thread.join(TIMEOUT * 2 + 30)
    spans = sorted((r['began'] + (r['first_token_seconds'] or 0), r['ended']) for r in results.values())
    overlap = len(spans) == 2 and spans[1][0] < spans[0][1]
    record('8', case, results=results, generation_overlapped=overlap)


def part8():
    prompt = 'Is 17 a prime number? Answer with one word, yes or no.'
    for case, extra in (('default-sampling', {}), ('temperature-0', {'temperature': 0}),
                        ('seed-7', {'seed': 7})):
        answers = []
        for turn in range(3):
            answer = http('POST', '/v1/chat/completions',
                          chat(SMALL, [{'role': 'user', 'content': prompt}], 12, **extra))
            body = answer.get('json') or {}
            answers.append({'status': answer.get('status'), 'seconds': answer.get('seconds'),
                            'content': (((body.get('choices') or [{}])[0].get('message')) or {}).get('content'),
                            'usage': body.get('usage'),
                            'cached': ((body.get('usage') or {}).get('prompt_tokens_details')),
                            'timings': body.get('timings'), 'error': answer.get('error')})
        record('8', f'same-prompt-3-times {case} {SMALL}', answers=answers,
               all_equal=len({a['content'] for a in answers}) == 1)
    # One alone, for comparison with two at once.
    alone = {}
    gate = threading.Event()
    gate.set()
    long_prompt = 'Count from one to forty in words.'
    one_stream(SMALL, {}, 'alone', alone, gate, long_prompt, 96)
    record('8', f'one-alone {SMALL}', results=alone)
    together(f'two-at-once same model {SMALL}', (('a', SMALL, {}), ('b', SMALL, {})), long_prompt, 96)
    together('two-at-once two models', (('small', SMALL, {}), ('qwen', QWEN, NO_THINK)), long_prompt, 96)
    # n=2 in one request: several answers to one prompt in one call.
    answer = http('POST', '/v1/chat/completions', chat(SMALL, [{'role': 'user', 'content': prompt}], 12, n=2))
    body = answer.get('json') or {}
    record('8', f'n-2 {SMALL}', status=answer.get('status'),
           choices=len(body.get('choices') or []) if answer.get('status') == 200 else None,
           body=body if answer.get('status') != 200 else [c.get('message', {}).get('content')
                                                           for c in body.get('choices') or []],
           text=answer.get('text'), error=answer.get('error'))
    # The decision API of the plans (System One) asked of a chat model: what does the endpoint say?
    for model in MODELS:
        answer = http('POST', '/v1/systemone',
                      {'model': model, 'state': {'number': 17},
                       'questions': {'is_prime': {'type': 'boolean', 'question': 'Is the number prime?'}}},
                      timeout=60)
        record('8', f'systemone {model}', status=answer.get('status'), seconds=answer.get('seconds'),
               body=answer.get('json', answer.get('text')), error=answer.get('error'))
    memory('8', 'memory-at-end')


def run():
    part0()
    part1()
    part2_6(SMALL, {})
    part3(SMALL, {})
    part4(SMALL)
    part5(SMALL, {})
    part2_6(QWEN, NO_THINK)
    part3(QWEN, NO_THINK)
    part4(QWEN)
    part5(QWEN, NO_THINK)
    part6_after()
    part7()
    part8()
    record('end', 'done', seconds=round(time.time() - T0, 1))


def idle():
    """After the last request: when does each server give its memory back? Asks the server nothing."""
    deadline = time.time() + 690
    while time.time() < deadline:
        memory('6', 'idle-watch')
        time.sleep(30)
    record('end', 'idle-watch-done')


def main():
    global OUT, LOG
    if len(sys.argv) < 3 or sys.argv[1] not in ('run', 'idle'):
        sys.exit(__doc__)
    OUT = open(sys.argv[2], 'a')
    LOG = open(sys.argv[3], 'a') if len(sys.argv) > 3 else None
    {'run': run, 'idle': idle}[sys.argv[1]]()


if __name__ == '__main__':
    main()
