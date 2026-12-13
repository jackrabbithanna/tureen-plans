"""Google, first round: the Interactions API with nothing stored. Streams, a history sent whole, thought steps."""
import json
import sys
from probe import call, events

G = 'gemini-3.5-flash-lite'
I = '/v1beta/interactions'
WEATHER = {'type': 'function', 'name': 'get_weather', 'description': 'Get the current weather for one city.',
           'parameters': {'type': 'object', 'properties': {'city': {'type': 'string'}}, 'required': ['city']}}
TASK = ('Find the weather in Oslo with the tool. When you have it, find the weather in Lima with a second call. '
        'One city for each call, never two calls in one reply. Then say which is warmer.')
NOTE = 'You have made the same call several times with the same result. Try something else, or answer.'


def user(text):
    return {'type': 'user_input', 'content': [{'type': 'text', 'text': text}]}


def ask(name, body, headers=None, quiet=False):
    body = {'model': G, 'store': False, **body}
    r = call('google', name, 'POST', I, body, headers=headers, quiet=True)
    if r.get('status') != 200:
        print(name, '->', r.get('status'), json.dumps(r['error'].get('body') or r['error']['words'])[:500])
        return None
    b = r['body']
    if not quiet:
        print(name, '->', 200, b.get('status'), [s['type'] for s in b.get('steps', [])], b.get('usage'))
    return b


def kinds(record):
    out = []
    for event in events(record):
        kind = event.get('event_type')
        if kind == 'step.start':
            kind += ':' + event['step']['type']
        if kind == 'step.delta':
            kind += ':' + event['delta']['type']
        if not out or out[-1][0] != kind:
            out.append([kind, 1])
        else:
            out[-1][1] += 1
    return ' '.join('%s×%d' % (k, n) if n > 1 else k for k, n in out)


def streams():
    for name, body in (
        ('stream-text', {'input': 'Name three primary colours, one per line.'}),
        ('stream-thought', {'input': 'A farmer has 17 sheep, sells 5, buys twice what is left, then loses a third of '
                            'the flock. How many sheep? Think it through, then answer in one line.',
                            'generation_config': {'thinking_level': 'high', 'thinking_summaries': 'auto'}}),
        ('stream-call', {'input': 'What is the weather in Oslo and in Lima? Use the tool.', 'tools': [WEATHER],
                         'generation_config': {'thinking_level': 'low', 'thinking_summaries': 'auto'}})):
        r = call('google', name, 'POST', I, {'model': G, 'store': False, 'stream': True, **body}, stream=True)
        if r.get('status') != 200:
            print(r['error'])
            continue
        print(' ', kinds(r))
        last = [e for e in events(r) if e.get('event_type') == 'interaction.completed']
        print(' ', json.dumps(last[-1]['interaction'])[:700] if last else 'no completed event')
        print('  lines that are not data:', sorted({l.split(':')[0] for l in r['lines'] if not l.startswith('data:')}))


def plain():
    b = ask('plain', {'input': 'Say OK.'})
    print(json.dumps(b)[:1200])
    ask('plain-no-store-field', {'input': 'Say OK.', 'store': None})
    b = ask('plain-store-true', {'input': 'Say OK.', 'store': True})
    print('  stored id:', bool(b and b.get('id')), 'keys:', sorted(b or {}))
    b = ask('plain-revision', {'input': 'Say OK.'}, headers={'Api-Revision': '2026-05-20'})
    b = ask('system', {'input': 'What are you?', 'system_instruction': 'You are a kettle. Answer in five words.'})
    print('  ', [s for s in b['steps'] if s['type'] == 'model_output'])


def history():
    """Three turns, the second with a note that the third no longer sends; thought steps kept, left out, changed."""
    config = {'thinking_level': 'high', 'thinking_summaries': 'auto'}
    u1 = user(TASK)
    r1 = ask('h-1', {'input': [u1], 'tools': [WEATHER], 'generation_config': config})
    print('  steps 1:', json.dumps(r1['steps'])[:900])
    call1 = [s for s in r1['steps'] if s['type'] == 'function_call']
    t1 = [{'type': 'function_result', 'name': c['name'], 'call_id': c['id'], 'result': [{'type': 'text', 'text': '4 degrees, snow'}]} for c in call1]
    note = user(NOTE)
    r2 = ask('h-2-with-note', {'input': [u1, *r1['steps'], *t1, note], 'tools': [WEATHER], 'generation_config': config})
    call2 = [s for s in r2['steps'] if s['type'] == 'function_call']
    t2 = [{'type': 'function_result', 'name': c['name'], 'call_id': c['id'], 'result': [{'type': 'text', 'text': '19 degrees, cloud'}]} for c in call2] or [user('Thanks. And which is colder?')]
    json.dump({'u1': u1, 's1': r1['steps'], 't1': t1, 'note': note, 's2': r2['steps'], 't2': t2}, open('out/google-h-state.json', 'w'))


def replay():
    s = json.load(open('out/google-h-state.json'))
    u1, s1, t1, note, s2, t2 = (s[k] for k in ('u1', 's1', 't1', 'note', 's2', 't2'))
    config = {'thinking_level': 'high', 'thinking_summaries': 'auto'}
    rest = {'tools': [WEATHER], 'generation_config': config}

    def bare(steps):
        return [x for x in steps if x['type'] != 'thought']

    def changed(steps):
        out = json.loads(json.dumps(steps))
        for x in out:
            if x['type'] == 'thought' and x.get('signature'):
                x['signature'] = x['signature'][:-8] + 'AAAAAAA='
        return out
    summary = user('Summary of the work so far: the weather in Oslo was asked for and is 4 degrees with snow. Lima is still to be looked up.')
    ask('h-3-note-kept', {'input': [u1, *s1, *t1, note, *s2, *t2], **rest})
    ask('h-3-note-gone', {'input': [u1, *s1, *t1, *s2, *t2], **rest})
    ask('h-3-no-thoughts', {'input': [u1, *bare(s1), *t1, *bare(s2), *t2], **rest})
    ask('h-3-first-thought-gone', {'input': [u1, *bare(s1), *t1, note, *s2, *t2], **rest})
    ask('h-3-signature-changed', {'input': [u1, *changed(s1), *t1, note, *changed(s2), *t2], **rest})
    ask('h-3-after-summary', {'input': [summary, *s2, *t2], **rest})
    ask('h-3-after-summary-no-thoughts', {'input': [summary, *bare(s2), *t2], **rest})
    ask('h-3-other-model', {'model': 'gemini-3.1-flash-lite', 'input': [u1, *s1, *t1, note, *s2, *t2], **rest})
    ask('h-3-result-missing', {'input': [u1, *s1, user('Never mind. Say hello.')], **rest})
    ask('h-3-two-users', {'input': [user('Remember the word heron.'), user('What word did I ask you to remember?')]})
    # Model output written by Tureen from its own store: text alone, no thought, as a history made on another host.
    ask('h-3-foreign', {'input': [user('Remember the word heron.'), {'type': 'model_output', 'content': [{'type': 'text', 'text': 'I will remember heron.'}]},
                                  user('What word?')]})
    ask('h-3-foreign-call', {'input': [user('Weather in Oslo? Use the tool.'),
                                       {'type': 'function_call', 'id': 'call_1', 'name': 'get_weather', 'arguments': {'city': 'Oslo'}},
                                       {'type': 'function_result', 'name': 'get_weather', 'call_id': 'call_1', 'result': [{'type': 'text', 'text': '4 degrees, snow'}]}], **rest})
    ask('h-3-result-string', {'input': [user('Weather in Oslo? Use the tool.'),
                                        {'type': 'function_call', 'id': 'call_1', 'name': 'get_weather', 'arguments': {'city': 'Oslo'}},
                                        {'type': 'function_result', 'name': 'get_weather', 'call_id': 'call_1', 'result': '4 degrees, snow'}], **rest})
    ask('h-3-result-error', {'input': [user('Weather in Oslo? Use the tool.'),
                                       {'type': 'function_call', 'id': 'call_1', 'name': 'get_weather', 'arguments': {'city': 'Oslo'}},
                                       {'type': 'function_result', 'name': 'get_weather', 'call_id': 'call_1', 'is_error': True, 'result': [{'type': 'text', 'text': 'The tool failed: no such city.'}]}], **rest})


if __name__ == '__main__':
    for step in sys.argv[1:]:
        globals()[step]()
