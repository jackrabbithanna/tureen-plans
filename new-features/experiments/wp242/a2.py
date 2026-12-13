"""Anthropic, second round: a reply cut as it thought; histories as Tureen keeps them; thinking blocks sent back,
left out, after a note that is gone from the next request, after a summary; each again with `drop_block`."""
import base64
import json
import struct
import sys
import zlib
from probe import call

H = 'claude-haiku-5-5'
BETA = {'anthropic-beta': 'thinking-binding-controls-2026-08-01'}
WEATHER = {'name': 'get_weather', 'description': 'Get the current weather for one city.',
           'input_schema': {'type': 'object', 'properties': {'city': {'type': 'string'}}, 'required': ['city']}}
THINK = {'type': 'adaptive', 'display': 'summarized'}
NOTE = 'You have made the same call several times with the same result. Try something else, or answer.'
TASK = ('Find the weather in Oslo with the tool. When you have it, find the weather in Lima with a second call. '
        'One city for each call, never two calls in one reply. Then say which is warmer.')


def png(colour=(220, 30, 30), size=16):
    row = b'\x00' + bytes(colour) * size
    raw = zlib.compress(row * size)

    def chunk(kind, data):
        return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data) & 0xffffffff)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', size, size, 8, 2, 0, 0, 0))
            + chunk(b'IDAT', raw) + chunk(b'IEND', b''))


def ask(name, messages, model=H, headers=None, thinking=THINK, extra=None, cap=2000):
    body = {'model': model, 'max_tokens': cap, 'tools': [WEATHER], 'messages': messages,
            'output_config': {'effort': 'high'}}
    if thinking is not None:
        body['thinking'] = thinking
    body.update(extra or {})
    r = call('anthropic', name, 'POST', '/v1/messages', body, headers=headers, quiet=True)
    if r.get('status') != 200:
        print(name, '->', r.get('status'), r['error']['words'][:400])
        return None
    b = r['body']
    print(name, '->', 200, b['stop_reason'], [x['type'] for x in b['content']],
          'transformations=%s' % json.dumps(b.get('input_transformations')) if 'input_transformations' in b else '',
          {k: v for k, v in b['usage'].items() if k in ('input_tokens', 'output_tokens')})
    return b


def result(reply, text):
    return {'role': 'user', 'content': [{'type': 'tool_result', 'tool_use_id': block['id'], 'content': text}
                                        for block in reply['content'] if block['type'] == 'tool_use']}


def strip(message):
    return {'role': message['role'], 'content': [b for b in message['content']
                                                 if b['type'] not in ('thinking', 'redacted_thinking')]}


def cut():
    r = call('anthropic', 'cut-thinking', 'POST', '/v1/messages', {
        'model': H, 'max_tokens': 40, 'thinking': THINK, 'output_config': {'effort': 'max'},
        'messages': [{'role': 'user', 'content': 'Twelve people sit at a round table. In how many ways can they be '
                      'seated so that no two of three named rivals are adjacent? Work it out with care.'}]})
    b = r['body']
    print(b['stop_reason'], [(x['type'], len(x.get('thinking', x.get('text', ''))), bool(x.get('signature')))
                             for x in b['content']], b['usage'])


def blocks(model=H, tag=''):
    """Three turns, the second with a note that the third no longer sends."""
    u1 = {'role': 'user', 'content': TASK}
    r1 = ask('tb%s-1' % tag, [u1], model)
    a1 = {'role': 'assistant', 'content': r1['content']}
    t1 = result(r1, '4 degrees, snow')
    note = {'role': 'user', 'content': NOTE}
    r2 = ask('tb%s-2-with-note' % tag, [u1, a1, t1, note], model)
    a2 = {'role': 'assistant', 'content': r2['content']}
    t2 = result(r2, '19 degrees, cloud') if r2['stop_reason'] == 'tool_use' else {'role': 'user', 'content': 'Thanks. And which is colder?'}
    json.dump({'u1': u1, 'a1': a1, 't1': t1, 'note': note, 'a2': a2, 't2': t2}, open('out/tb%s-state.json' % tag, 'w'))
    print('  blocks of reply 1:', [(b['type'], len(b.get('signature', ''))) for b in r1['content']])
    print('  blocks of reply 2:', [(b['type'], len(b.get('signature', ''))) for b in r2['content']])


def replay(model=H, tag=''):
    s = json.load(open('out/tb%s-state.json' % tag))
    u1, a1, t1, note, a2, t2 = (s[k] for k in ('u1', 'a1', 't1', 'note', 'a2', 't2'))
    kept = [u1, a1, t1, note, a2, t2]
    gone = [u1, a1, t1, a2, t2]
    summary = {'role': 'user', 'content': 'Summary of the work so far: the weather in Oslo was asked for and is '
               '4 degrees with snow. Lima is still to be looked up.'}
    after = [summary, a2, t2]
    drop = dict(THINK, block_binding={'prefix_mismatch_behavior': 'drop_block'})
    error = dict(THINK, block_binding={'prefix_mismatch_behavior': 'error'})
    n = 'tb%s-3-' % tag
    ask(n + 'note-kept', kept, model)
    ask(n + 'note-kept-header', kept, model, BETA)
    ask(n + 'note-gone', gone, model)
    ask(n + 'note-gone-header-unset', gone, model, BETA)
    ask(n + 'note-gone-error', gone, model, BETA, error)
    ask(n + 'note-gone-drop', gone, model, BETA, drop)
    ask(n + 'no-blocks', [u1, strip(a1), t1, strip(a2), t2], model)
    ask(n + 'first-block-gone', [u1, strip(a1), t1, note, a2, t2], model, BETA, drop)
    ask(n + 'last-block-gone', [u1, a1, t1, note, strip(a2), t2], model, BETA, drop)
    ask(n + 'after-summary', after, model)
    ask(n + 'after-summary-drop', after, model, BETA, drop)
    ask(n + 'after-summary-no-blocks', [summary, strip(a2), t2], model)
    ask(n + 'drop-without-header', gone, model, None, drop)
    ask(n + 'other-model', kept, 'claude-sonnet-5' if model == H else H, BETA, drop)


def shapes():
    """Histories as Tureen keeps them."""
    image = base64.b64encode(png()).decode()
    ask('shape-two-users', [{'role': 'user', 'content': 'Remember the word heron.'},
                            {'role': 'user', 'content': 'What word did I ask you to remember?'}], thinking=None, cap=100)
    r = ask('shape-call-1', [{'role': 'user', 'content': 'Weather in Oslo? Use the tool.'}], thinking=None, cap=300)
    a = {'role': 'assistant', 'content': r['content']}
    print('  assistant blocks:', [b['type'] for b in r['content']])
    only = {'role': 'assistant', 'content': [b for b in r['content'] if b['type'] == 'tool_use']}
    ask('shape-calls-no-text', [{'role': 'user', 'content': 'Weather in Oslo? Use the tool.'}, only,
                                result(r, '4 degrees, snow')], thinking=None, cap=200)
    # A result as its own message, then a user message apart (two users in a row after results).
    ask('shape-result-then-user', [{'role': 'user', 'content': 'Weather in Oslo? Use the tool.'}, only,
                                   result(r, '4 degrees, snow'), {'role': 'user', 'content': NOTE}], thinking=None, cap=200)
    # A result given as a string content with is_error.
    bad = result(r, 'The tool failed: no such city.')
    bad['content'][0]['is_error'] = True
    ask('shape-error-result', [{'role': 'user', 'content': 'Weather in Oslo? Use the tool.'}, only, bad], thinking=None, cap=200)
    # A result that is missing: the call unanswered, a user message after it.
    ask('shape-result-missing', [{'role': 'user', 'content': 'Weather in Oslo? Use the tool.'}, only,
                                 {'role': 'user', 'content': 'Never mind. Say hello.'}], thinking=None, cap=100)
    ask('shape-image', [{'role': 'user', 'content': [
        {'type': 'image', 'source': {'type': 'base64', 'media_type': 'image/png', 'data': image}},
        {'type': 'text', 'text': 'What colour is this square? One word.'}]}], thinking=None, cap=50)
    # An image inside a tool result, as view_image gives one.
    ask('shape-image-in-result', [{'role': 'user', 'content': 'Weather in Oslo? Use the tool.'}, only,
        {'role': 'user', 'content': [{'type': 'tool_result', 'tool_use_id': only['content'][0]['id'], 'content': [
            {'type': 'text', 'text': 'A picture of the sky there:'},
            {'type': 'image', 'source': {'type': 'base64', 'media_type': 'image/png', 'data': image}}]}]}], thinking=None, cap=100)
    ask('shape-assistant-first', [{'role': 'assistant', 'content': 'Hello.'}, {'role': 'user', 'content': 'Say OK.'}], thinking=None, cap=20)
    ask('shape-empty-assistant', [{'role': 'user', 'content': 'Say OK.'}, {'role': 'assistant', 'content': ''},
                                  {'role': 'user', 'content': 'Say OK.'}], thinking=None, cap=20)
    ask('shape-system-and-stop', [{'role': 'user', 'content': 'Count from 1 to 10 with commas.'}], thinking=None, cap=50,
        extra={'system': 'You are terse.', 'stop_sequences': ['5']})
    ask('shape-temperature', [{'role': 'user', 'content': 'Say OK.'}], thinking=None, cap=20, extra={'temperature': 0.5})
    ask('shape-top-p', [{'role': 'user', 'content': 'Say OK.'}], thinking=None, cap=20, extra={'top_p': 0.9})
    ask('shape-top-k', [{'role': 'user', 'content': 'Say OK.'}], thinking=None, cap=20, extra={'top_k': 40})
    ask('shape-no-max-tokens', [{'role': 'user', 'content': 'Say OK.'}], thinking=None, cap=None)
    ask('shape-max-tokens-over', [{'role': 'user', 'content': 'Say OK.'}], thinking=None, cap=200000)
    ask('shape-forced-tool', [{'role': 'user', 'content': 'Weather in Oslo?'}], thinking=None, cap=200,
        extra={'tool_choice': {'type': 'any'}})


if __name__ == '__main__':
    step, rest = sys.argv[1], sys.argv[2:]
    globals()[step](*rest)
