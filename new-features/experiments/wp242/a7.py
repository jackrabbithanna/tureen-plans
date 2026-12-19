"""Anthropic, for WP-244's builder's questions: `max_tokens` at the model's own most; a block whose signature was
changed, with and without `drop_block`; a block of another shape; Haiku 4.5's `enabled` block sent back with the
binding."""
import copy
import json
import sys
from probe import call, events
from a2 import WEATHER, result

BETA = {'anthropic-beta': 'thinking-binding-controls-2026-08-01'}
BIND = {'block_binding': {'prefix_mismatch_behavior': 'drop_block'}}
U = {'role': 'user', 'content': 'Think step by step about which of Oslo and Bergen is likelier to be colder in December and why, then call the tool for the colder one only.'}
SYSTEM = 'You are terse. Today is Sunday.'


def said(r):
    if r.get('status') == 200:
        body = r.get('body') or {}
        return 'taken; transformations %s' % json.dumps(body.get('input_transformations')) if isinstance(body, dict) else 'taken'
    words = r['error']['words']
    return '%s %s' % (r.get('status'), (words if isinstance(words, str) else json.dumps(words))[:260])


def most():
    r = call('anthropic', 'most-128000', 'POST', '/v1/messages', {'model': 'claude-haiku-5-5', 'max_tokens': 128000, 'stream': True,
             'thinking': {'type': 'adaptive', 'display': 'summarized'}, 'messages': [{'role': 'user', 'content': 'Say OK.'}]}, stream=True, quiet=True)
    print('max_tokens 128000 streamed:', r.get('status'), [e.get('delta', {}).get('stop_reason') for e in events(r) if e.get('type') == 'message_delta'] if r.get('status') == 200 else said(r))


def tampered():
    first = json.load(open('out/anthropic-bound-1.json'))['body']
    for name, change in (('same', None), ('signature-one-char', 'char'), ('signature-empty', 'empty'), ('signature-gone', 'gone'), ('text-changed', 'text'), ('not-a-signature', 'junk')):
        content = copy.deepcopy(first['content'])
        block = content[0]
        assert block['type'] == 'thinking'
        if change == 'char':
            s = block['signature']
            block['signature'] = s[:20] + ('A' if s[20] != 'A' else 'B') + s[21:]
        elif change == 'empty':
            block['signature'] = ''
        elif change == 'gone':
            del block['signature']
        elif change == 'text':
            block['thinking'] = block['thinking'] + ' Also.'
        elif change == 'junk':
            block['signature'] = 'bm90IGEgc2lnbmF0dXJl'
        history = [U, {'role': 'assistant', 'content': content}, result(first, '4 degrees, snow')]
        for label, thinking, headers in (('drop_block', {'type': 'adaptive', 'display': 'summarized', **BIND}, BETA), ('no binding', {'type': 'adaptive', 'display': 'summarized'}, None)):
            body = {'model': 'claude-haiku-5-5', 'max_tokens': 200, 'system': SYSTEM, 'tools': [WEATHER], 'thinking': thinking, 'messages': history}
            r = call('anthropic', 'tamper-%s-%s' % (name, label.replace(' ', '-')), 'POST', '/v1/messages', body, headers=headers, quiet=True)
            print(name, '|', label, '|', said(r))


def haiku45():
    m = 'claude-haiku-4-5-20251001'
    think = {'type': 'enabled', 'budget_tokens': 1024}
    body = {'model': m, 'max_tokens': 2048, 'system': SYSTEM, 'tools': [WEATHER], 'thinking': think, 'messages': [U]}
    r = call('anthropic', 'h45-first', 'POST', '/v1/messages', body, quiet=True)
    print('first', r.get('status'), [b['type'] for b in r['body']['content']] if r.get('status') == 200 else said(r))
    if r.get('status') != 200 or not any(b['type'] == 'tool_use' for b in r['body']['content']):
        return
    first = r['body']
    history = [U, {'role': 'assistant', 'content': first['content']}, result(first, '4 degrees, snow')]
    for label, thinking, headers, system in (('same, binding', dict(think, **BIND), BETA, SYSTEM), ('same, no binding', think, None, SYSTEM),
                                             ('system changed, binding', dict(think, **BIND), BETA, 'You are terse. Today is Monday.'),
                                             ('system changed, no binding', think, None, 'You are terse. Today is Monday.'),
                                             ('thinking disabled, blocks kept', {'type': 'disabled'}, None, SYSTEM)):
        body = {'model': m, 'max_tokens': 2048, 'system': system, 'tools': [WEATHER], 'thinking': thinking, 'messages': history}
        r = call('anthropic', 'h45-%s' % label.replace(', ', '-').replace(' ', '-'), 'POST', '/v1/messages', body, headers=headers, quiet=True)
        print(label, '|', said(r))


def off_with_blocks():
    """Blocks kept in the history beside thinking that is off, on Haiku 5.5 (disabled) and Sonnet 5.5 (between_tools)."""
    first = json.load(open('out/anthropic-bound-1.json'))['body']
    history = [U, {'role': 'assistant', 'content': first['content']}, result(first, '4 degrees, snow')]
    for model, thinking in (('claude-haiku-5-5', {'type': 'disabled'}),):
        body = {'model': model, 'max_tokens': 200, 'system': SYSTEM, 'tools': [WEATHER], 'thinking': thinking, 'messages': history}
        r = call('anthropic', 'off-blocks-%s' % model, 'POST', '/v1/messages', body, quiet=True)
        print(model, thinking['type'], 'blocks kept |', said(r))


if __name__ == '__main__':
    for step in sys.argv[1:]:
        globals()[step]()
