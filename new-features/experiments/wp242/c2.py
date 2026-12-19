"""Anthropic, for WP-251's brief: a cache marker that moves from one request to the next beside bound thinking
blocks; the automatic form; and what a change to an earlier message costs a cache (Left open 37)."""
import copy
import json
import sys
from probe import call
from a2 import H, BETA, WEATHER, TASK

BIND = {'type': 'adaptive', 'display': 'summarized', 'block_binding': {'prefix_mismatch_behavior': 'drop_block'}}
RULES = ' '.join('Rule %d: say only what a tool result supports; number %d is %d.' % (n, n, n * 7919) for n in range(1, 90))
MARK = {'cache_control': {'type': 'ephemeral'}}
WEATHERS = {'Oslo': '4 degrees, snow', 'Lima': '19 degrees, cloud'}


def system(word, marked=True):
    return [dict({'type': 'text', 'text': word + ' You are terse. ' + RULES}, **(MARK if marked else {}))]


def marked(messages):
    """The messages with a marker on the last block of the last one, a text made a block for it."""
    sent = copy.deepcopy(messages)
    last = sent[-1]
    if isinstance(last['content'], str):
        last['content'] = [{'type': 'text', 'text': last['content']}]
    last['content'][-1].update(MARK)
    return sent


def ask(name, word, messages, how, think=True, cap=1500):
    body = {'model': H, 'max_tokens': cap, 'tools': [WEATHER], 'system': system(word, how != 'none'),
            'messages': marked(messages) if how == 'parts' else messages, 'output_config': {'effort': 'high'}}
    if think:
        body['thinking'] = BIND
    if how == 'top':
        body['cache_control'] = {'type': 'ephemeral'}
    r = call('anthropic', name, 'POST', '/v1/messages', body, headers=BETA if think else None, quiet=True)
    if r.get('status') != 200:
        print(name, '->', r.get('status'), json.dumps(r['error']['words'])[:300])
        return None
    b = r['body']
    u = b['usage']
    print(name, '|', b['stop_reason'], [x['type'] for x in b['content']], '| in', u.get('input_tokens'), 'written', u.get('cache_creation_input_tokens'),
          'read', u.get('cache_read_input_tokens'), 'out', u.get('output_tokens'), '| transformations', json.dumps(b.get('input_transformations')))
    return b


def results(reply):
    return {'role': 'user', 'content': [{'type': 'tool_result', 'tool_use_id': block['id'], 'content': WEATHERS.get(block['input'].get('city'), 'unknown')}
                                        for block in reply['content'] if block['type'] == 'tool_use']}


def loop(how):
    """A tool loop with thinking bound: each request sends what the last carried, the marker at the new end."""
    word = 'loop-%s.' % how
    history = [{'role': 'user', 'content': 'Think step by step about which of Oslo and Lima is likelier to be colder today. ' + TASK}]
    for turn in range(1, 5):
        reply = ask('cache-%s-%d' % (how, turn), word, history, how)
        if reply is None:
            return
        history.append({'role': 'assistant', 'content': reply['content']})
        if reply['stop_reason'] != 'tool_use':
            break
        history.append(results(reply))
    return history


def changed():
    """Left open 37, in a chat of three turns with no tools' results: each turn's user message has passages in its own
    run and none after, against the same chat where it keeps them."""
    passages = '\n\nPassages:\n' + ' '.join('Passage %d says the store opens at %d.' % (n, n) for n in range(1, 120))
    for name, keeps in (('kept', True), ('gone', False)):
        history = []
        for turn in range(1, 4):
            asked = 'Question %d (%s): at what hour does passage %d say the store opens? One word.' % (turn, name, turn * 7)
            sent = [dict(m, content=m['content'] if keeps or m['role'] == 'assistant' else m['content'].split('\n\nPassages:')[0]) for m in history]
            sent.append({'role': 'user', 'content': asked + passages})
            reply = ask('change-%s-%d' % (name, turn), 'change-%s.' % name, sent, 'parts', think=False, cap=200)
            if reply is None:
                return
            history.append({'role': 'user', 'content': asked + passages})
            history.append({'role': 'assistant', 'content': ''.join(b.get('text', '') for b in reply['content'])})


if __name__ == '__main__':
    globals()[sys.argv[1]](*sys.argv[2:])
