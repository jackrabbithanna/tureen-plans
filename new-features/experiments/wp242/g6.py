"""Google, for WP-246's builder's questions: empty text and content; an empty result; call ids of other shapes; a
thought sent back in the shape a stream gives it; `thinking_summaries` on a model that does not think; a tool with
no parameters; levels for two names the table matches by prefix; a blank user input; a history ending with the
model's output."""
import json
import sys
from probe import call, events
from g1 import ask, user, WEATHER

M = 'gemini-3.1-flash-lite'
OUT = {'type': 'model_output', 'content': [{'type': 'text', 'text': 'OK.'}]}


def said(r):
    if r.get('status') == 200:
        return 'taken'
    words = r['error']['words']
    return '%s %s' % (r.get('status'), (words if isinstance(words, str) else json.dumps(words))[:260])


def go(name, body):
    body = dict({'model': M, 'store': False, 'generation_config': {'max_output_tokens': 60}}, **body)
    r = call('google', 'q-' + name, 'POST', '/v1beta/interactions', body, quiet=True)
    print(name, '|', said(r))
    return r


def empties():
    u, end = user('Say OK.'), user('Again.')
    go('user-text-empty', {'input': [u, OUT, {'type': 'user_input', 'content': [{'type': 'text', 'text': ''}]}]})
    go('user-text-spaces', {'input': [u, OUT, {'type': 'user_input', 'content': [{'type': 'text', 'text': '   '}]}]})
    go('user-content-empty-list', {'input': [u, OUT, {'type': 'user_input', 'content': []}]})
    go('model-text-empty', {'input': [u, {'type': 'model_output', 'content': [{'type': 'text', 'text': ''}]}, end]})
    go('model-text-spaces', {'input': [u, {'type': 'model_output', 'content': [{'type': 'text', 'text': '  '}]}, end]})
    go('model-content-empty-list', {'input': [u, {'type': 'model_output', 'content': []}, end]})
    go('ends-with-model-output', {'input': [u, OUT]})
    go('begins-with-model-output', {'input': [OUT, u]})
    go('input-empty-list', {'input': []})


def ids():
    u, end = user('Weather in Oslo, then Lima.'), user('Thanks. Say OK.')

    def turn(call_id, city, result='4 degrees', name='get_weather'):
        return [{'type': 'function_call', 'id': call_id, 'name': name, 'arguments': {'city': city}},
                {'type': 'function_result', 'name': name, 'call_id': call_id, 'result': result}]
    for name, call_id in (('anthropic-id', 'toolu_01AbCdEfGhIjKlMnOpQrStUv'), ('openai-id', 'call_abc123DEF456'), ('dots-colon', 'functions.get_weather:0'),
                          ('spaces', 'call 1'), ('unicode', 'appel-é'), ('long-200', 'x' * 200), ('empty', '')):
        go('id-' + name, {'input': [u] + turn(call_id, 'Oslo') + [end], 'tools': [WEATHER]})
    go('id-repeated-across-turns', {'input': [u] + turn('c1', 'Oslo') + [user('And Lima?')] + turn('c1', 'Lima') + [end], 'tools': [WEATHER]})
    go('id-repeated-in-one-reply', {'input': [u, {'type': 'function_call', 'id': 'c1', 'name': 'get_weather', 'arguments': {'city': 'Oslo'}},
                                              {'type': 'function_call', 'id': 'c1', 'name': 'get_weather', 'arguments': {'city': 'Lima'}},
                                              {'type': 'function_result', 'name': 'get_weather', 'call_id': 'c1', 'result': '4'},
                                              {'type': 'function_result', 'name': 'get_weather', 'call_id': 'c1', 'result': '20'}, end], 'tools': [WEATHER]})
    go('result-empty-string', {'input': [u] + turn('c1', 'Oslo', result='') + [end], 'tools': [WEATHER]})
    go('result-no-call-before-it', {'input': [u, {'type': 'function_result', 'name': 'get_weather', 'call_id': 'zz', 'result': '4'}, end], 'tools': [WEATHER]})
    go('name-not-in-tools', {'input': [u] + turn('c1', 'Oslo', name='ask_weather_service') + [end], 'tools': [WEATHER]})
    go('name-with-dot-slash', {'input': [u] + turn('c1', 'Oslo', name='mcp.server/tool') + [end], 'tools': [WEATHER]})
    go('arguments-empty-object', {'input': [u, {'type': 'function_call', 'id': 'c1', 'name': 'get_weather', 'arguments': {}},
                                            {'type': 'function_result', 'name': 'get_weather', 'call_id': 'c1', 'result': '4'}, end], 'tools': [WEATHER]})


def tools():
    bare = {'type': 'function', 'name': 'now', 'description': 'The time now.'}
    empty = {'type': 'function', 'name': 'now', 'description': 'The time now.', 'parameters': {'type': 'object', 'properties': {}}}
    go('tool-no-parameters', {'input': [user('What time is it? Use the tool.')], 'tools': [bare]})
    go('tool-empty-parameters', {'input': [user('What time is it? Use the tool.')], 'tools': [empty]})


def streamed_thought():
    """A thought as a stream gives it, sent back in the open turn before its call: the summary as one text item made
    of the deltas joined, the signature as it came."""
    u = user('Think about which of Oslo and Bergen is likelier colder in December, then call the tool for the colder one only.')
    body = {'model': 'gemini-3.5-flash', 'store': False, 'stream': True, 'input': [u], 'tools': [WEATHER],
            'generation_config': {'thinking_level': 'low', 'thinking_summaries': 'auto', 'max_output_tokens': 600}}
    r = call('google', 'q-stream-thought-1', 'POST', '/v1beta/interactions', body, stream=True, quiet=True)
    if r.get('status') != 200:
        print('first', said(r))
        return
    steps, current = [], None
    for e in events(r):
        kind = e.get('event_type')
        if kind == 'step.start':
            current = dict(e.get('step') or {})
            current['_summary'], current['_args'] = '', ''
        elif kind == 'step.delta' and current is not None:
            d = e.get('delta') or {}
            if d.get('type') == 'thought_summary':
                c = d.get('content') or {}
                current['_summary'] += c.get('text', '') if isinstance(c, dict) else ''
            elif d.get('type') == 'thought_signature':
                current['signature'] = d.get('signature')
            elif d.get('type') == 'arguments_delta':
                current['_args'] += d.get('arguments', '') or d.get('partial_arguments', '') or ''
        elif kind == 'step.stop' and current is not None:
            steps.append(current)
            current = None
    print('steps:', [(s.get('type'), bool(s.get('signature')), len(s['_summary'])) for s in steps])
    first = [e for e in events(r) if e.get('event_type') in ('step.start', 'step.delta')][:6]
    print('shapes:', json.dumps([{k: (v if k != 'signature' else '…') for k, v in (e.get('step') or e.get('delta') or {}).items()} for e in first])[:900])
    thought = next((s for s in steps if s.get('type') == 'thought'), None)
    fc = next((s for s in steps if s.get('type') == 'function_call'), None)
    if not thought or not fc:
        print('no thought or no call in the reply')
        return
    args = json.loads(fc['_args']) if fc['_args'] else fc.get('arguments') or {}
    sent_call = {'type': 'function_call', 'id': fc.get('id'), 'name': fc.get('name'), 'arguments': args}
    result = {'type': 'function_result', 'name': fc.get('name'), 'call_id': fc.get('id'), 'result': '2 degrees, snow'}
    for name, step in (('summary-joined', {'type': 'thought', 'signature': thought['signature'], 'summary': [{'type': 'text', 'text': thought['_summary']}]}),
                       ('summary-left-out', {'type': 'thought', 'signature': thought['signature']}),
                       ('summary-empty-list', {'type': 'thought', 'signature': thought['signature'], 'summary': []}),
                       ('summary-changed', {'type': 'thought', 'signature': thought['signature'], 'summary': [{'type': 'text', 'text': 'Other words.'}]})):
        body2 = {'model': 'gemini-3.5-flash', 'store': False, 'input': [u, step, sent_call, result], 'tools': [WEATHER],
                 'generation_config': {'thinking_level': 'low', 'max_output_tokens': 200}}
        r2 = call('google', 'q-stream-thought-back-' + name, 'POST', '/v1beta/interactions', body2, quiet=True)
        print(name, '|', said(r2))


def summaries():
    for model in ('gemma-4-31b-it', 'gemini-3.1-flash-lite', 'gemini-2.5-flash'):
        body = {'model': model, 'store': False, 'input': [user('Say OK.')], 'generation_config': {'thinking_summaries': 'auto', 'max_output_tokens': 300}}
        r = call('google', 'q-summaries-' + model, 'POST', '/v1beta/interactions', body, quiet=True)
        print(model, 'thinking_summaries auto |', said(r))
    listed = json.load(open('out/google-models.json'))['body']['models']
    print('models whose list entry says thinking false:', [m['name'].split('/')[-1] for m in listed if m.get('thinking') is False and 'generateContent' in m.get('supportedGenerationMethods', [])][:20])
    print('…with no thinking field:', [m['name'].split('/')[-1] for m in listed if 'thinking' not in m and 'generateContent' in m.get('supportedGenerationMethods', [])][:20])


def prefixed():
    listed = [m['name'].split('/')[-1] for m in json.load(open('out/google-models.json'))['body']['models']]
    print('listed with customtools or 3.8:', [n for n in listed if 'customtools' in n or '3.8' in n])
    for model in [n for n in listed if 'customtools' in n][:1]:
        for level in ('low', 'high', 'minimal', 'xhigh'):
            body = {'model': model, 'store': False, 'input': [user('Say OK.')], 'generation_config': {'thinking_level': level, 'max_output_tokens': 300}}
            r = call('google', 'q-level-%s-%s' % (model, level), 'POST', '/v1beta/interactions', body, quiet=True)
            print(model, level, '|', said(r))


if __name__ == '__main__':
    for step in sys.argv[1:]:
        globals()[step]()
