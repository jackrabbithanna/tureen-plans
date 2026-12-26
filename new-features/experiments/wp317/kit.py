"""WP-317: the harness. WP-242's `probe.call` (Tureen's own `Transport`, the key read as a request is sent and never
printed or kept; request ids, organisation and account taken out of what is kept), writing into this folder's `out/`.

Run on the host from this folder. Nothing sent names a person or a project: the prompts are below and in the scripts,
and the PDF is the tests' own two pages (`tests/pdf_kit.py`)."""
import base64
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'wp242'))
import probe  # noqa: E402

probe.OUT = os.path.join(HERE, 'out')
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
call, events = probe.call, probe.events
R = '/v1/responses'
SEARCH = {'type': 'web_search'}
SOURCES = 'web_search_call.action.sources'
ENCRYPTED = 'reasoning.encrypted_content'
WEATHER = {'type': 'function', 'name': 'get_weather', 'description': 'Get the current weather for one city.',
           'strict': False,
           'parameters': {'type': 'object', 'properties': {'city': {'type': 'string'}}, 'required': ['city']}}


def pdf_kit():
    spec = importlib.util.spec_from_file_location('pdf_kit', os.path.join(ROOT, 'tests', 'pdf_kit.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def two_pages():
    """The tests' PDF of two pages, as base64."""
    return base64.b64encode(pdf_kit().TWO_PAGES).decode('ascii')


def user(text):
    return {'role': 'user', 'content': [{'type': 'input_text', 'text': text}]}


def said(record):
    if record.get('status') == 200:
        return 'taken'
    error = record.get('error') or {}
    return '%s %s' % (record.get('status'), json.dumps((error.get('body') or {}).get('error') or error.get('words'))[:400])


def brief(item):
    """One output item in a line: its type, and of a search its action; of a message its annotations."""
    kind = item.get('type')
    if kind == 'web_search_call':
        action = item.get('action') or {}
        shown = {k: (v if not isinstance(v, list) else '%d entries' % len(v)) for k, v in action.items()}
        return 'web_search_call %s %s' % (item.get('status'), json.dumps(shown)[:260])
    if kind == 'message':
        parts = item.get('content') or []
        notes = sum(len(part.get('annotations') or []) for part in parts)
        text = ''.join(part.get('text', '') for part in parts)
        return 'message %d characters, %d annotations: %s' % (len(text), notes, json.dumps(text[:160]))
    if kind == 'reasoning':
        return 'reasoning (encrypted %s)' % (len(item.get('encrypted_content') or '') or 'none')
    if kind == 'function_call':
        return 'function_call %s %s' % (item.get('name'), item.get('arguments'))
    return str(kind)


def respond(name, model, items, effort=None, tools=(SEARCH,), include=(SOURCES,), most=2000, extra=None, quiet=False):
    """One streamed Responses request with nothing stored. Returns (record, output items, usage, the response's
    last state)."""
    body = {'model': model, 'input': items, 'store': False, 'stream': True, 'max_output_tokens': most}
    kept = list(include or ())
    if effort is not None:
        body['reasoning'] = {'summary': 'auto', 'effort': effort}
        kept.append(ENCRYPTED)
    if kept:
        body['include'] = kept
    if tools:
        body['tools'] = list(tools)
    body.update(extra or {})
    record = call('openai', name, 'POST', R, body, stream=True, quiet=True, timeout=240)
    out, usage, last, kinds = [], None, None, []
    if record.get('status') == 200:
        for event in events(record):
            kinds.append(event.get('type'))
            if event.get('type') == 'response.output_item.done':
                out.append(event['item'])
            if event.get('type') in ('response.completed', 'response.incomplete', 'response.failed'):
                last = event['response']
                usage = last.get('usage')
    if not quiet:
        print('%s | %s effort=%s | %s | %ss' % (name, model, effort, said(record), record.get('seconds')))
        for item in out:
            print('    ' + brief(item))
        if last:
            print('    status=%s incomplete=%s usage=%s' % (last.get('status'), json.dumps(last.get('incomplete_details')),
                                                           json.dumps(usage)))
            print('    events: ' + ', '.join(sorted(set(kinds))))
    return record, out, usage, last
