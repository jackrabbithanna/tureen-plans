"""Google, for WP-246's review: orders of steps in the open turn that were not measured."""
import json
from probe import call
from g1 import user, WEATHER

M = 'gemini-3.5-flash'
WORD = {'type': 'thought', 'signature': 'skip_thought_signature_validator'}


def said(r):
    if r.get('status') == 200:
        return 'taken, %s, %s' % (r['body'].get('status'), [s['type'] for s in r['body'].get('steps', [])])
    words = r['error']['words']
    return '%s %s' % (r.get('status'), (words if isinstance(words, str) else json.dumps(words))[:260])


def go(name, steps, level='low'):
    body = {'model': M, 'store': False, 'input': steps, 'tools': [WEATHER], 'generation_config': {'thinking_level': level, 'max_output_tokens': 400}}
    r = call('google', 'o-' + name, 'POST', '/v1beta/interactions', body, quiet=True)
    print(name, '|', said(r))
    return r


def fc(i, city):
    return {'type': 'function_call', 'id': i, 'name': 'get_weather', 'arguments': {'city': city}}


def fr(i, text):
    return {'type': 'function_result', 'name': 'get_weather', 'call_id': i, 'result': text}


u = user('Find the weather in Oslo with the tool. When you have it, find the weather in Lima with a second call. One city for each call, never two calls in one reply. Then say which is warmer.')
first = go('first', [u])
steps = first['body']['steps'] if first.get('status') == 200 else []
real = next((s for s in steps if s['type'] == 'thought'), None)
call1 = next((s for s in steps if s['type'] == 'function_call'), None)
print('first reply:', [(s['type'], bool(s.get('signature'))) for s in steps])
if real and call1:
    r1 = fr(call1['id'], '4 degrees, snow')
    second = go('second', [u, real, call1, r1])
    steps2 = second['body']['steps'] if second.get('status') == 200 else []
    real2 = next((s for s in steps2 if s['type'] == 'thought'), None)
    call2 = next((s for s in steps2 if s['type'] == 'function_call'), None)
    if real2 and call2:
        r2 = fr(call2['id'], '21 degrees, clear')
        go('d-word-then-real', [u, WORD, call1, r1, real2, call2, r2])
        go('d-real-then-word', [u, real, call1, r1, WORD, call2, r2])
        go('d-word-then-word', [u, WORD, call1, r1, WORD, call2, r2])
        go('second-call-with-no-thought', [u, real, call1, r1, call2, r2])
    text = {'type': 'model_output', 'content': [{'type': 'text', 'text': 'I will look up Oslo first.'}]}
    go('text-then-word-then-call', [u, text, WORD, call1, r1])
    go('word-then-text-then-call', [u, WORD, text, call1, r1])
    go('real-then-text-then-call', [u, real, text, call1, r1])
    go('text-then-real-then-call', [u, text, real, call1, r1])
    go('text-then-call-no-thought', [u, text, call1, r1])
    go('two-calls-word-before-first', [u, WORD, fc('a', 'Oslo'), fc('b', 'Lima'), fr('a', '4'), fr('b', '21')])
    go('two-calls-results-other-order', [u, WORD, fc('a', 'Oslo'), fc('b', 'Lima'), fr('b', '21'), fr('a', '4')])
    go('word-with-thinking-minimal', [u, WORD, call1, r1], level='minimal')
    go('real-thought-with-empty-signature', [u, {'type': 'thought', 'signature': ''}, call1, r1])
