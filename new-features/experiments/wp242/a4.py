"""Last points on both: a reply cut as it thought, sent back; the least that caches; the list's pages."""
import json
import sys
from probe import call
from a2 import ask as a_ask, THINK, H
from g1 import ask as g_ask, user

PUZZLE = ('Twelve people sit at a round table. In how many ways can they be seated so that no two of three named '
          'rivals are adjacent? Work it out with care.')
TOLD = ('Your last reply was cut off at its length limit while you were still reasoning, so it gave no answer and no '
        'tool call. Reason briefly, then answer or call a tool.')


def cut_back():
    r = call('anthropic', 'cutback-1', 'POST', '/v1/messages', {'model': H, 'max_tokens': 40, 'thinking': THINK, 'output_config': {'effort': 'max'},
                                                                'messages': [{'role': 'user', 'content': PUZZLE}]}, quiet=True)['body']
    print('anthropic cut:', r['stop_reason'], [b['type'] for b in r['content']])
    u = {'role': 'user', 'content': PUZZLE}
    note = {'role': 'user', 'content': TOLD}
    a_ask('cutback-2-block-kept', [u, {'role': 'assistant', 'content': r['content']}, note], cap=600)
    a_ask('cutback-2-block-left-out', [u, note], cap=600)
    a_ask('cutback-2-empty-assistant', [u, {'role': 'assistant', 'content': []}, note], cap=600)
    g = g_ask('cutback-1', {'input': [user(PUZZLE)], 'generation_config': {'thinking_level': 'high', 'thinking_summaries': 'auto', 'max_output_tokens': 40}})
    print('google cut:', g['status'], [(s['type'], len(s.get('signature', '')), bool(s.get('summary'))) for s in g['steps']])
    g_ask('cutback-2-step-kept', {'input': [user(PUZZLE), *g['steps'], user(TOLD)], 'generation_config': {'max_output_tokens': 600}})
    g_ask('cutback-2-step-left-out', {'input': [user(PUZZLE), user(TOLD)], 'generation_config': {'max_output_tokens': 600}})


def least():
    for words in (10, 20, 30, 40):
        system = [{'type': 'text', 'text': 'Reply in one word. ' + 'The %d herons stand in the reeds. ' % words * words, 'cache_control': {'type': 'ephemeral'}}]
        for n in (1, 2):
            r = call('anthropic', 'cache-least-%d-%d' % (words, n), 'POST', '/v1/messages', {'model': H, 'max_tokens': 16, 'system': system, 'messages': [{'role': 'user', 'content': 'Say OK.'}]}, quiet=True)
            u = r['body']['usage']
            print('  least', words, n, 'in', u['input_tokens'], 'written', u['cache_creation_input_tokens'], 'read', u['cache_read_input_tokens'])


def pages():
    r = call('anthropic', 'models-page-1', 'GET', '/v1/models?limit=2', quiet=True)['body']
    print({k: v for k, v in r.items() if k != 'data'}, [m['id'] for m in r['data']])
    r = call('anthropic', 'models-page-2', 'GET', '/v1/models?limit=2&after_id=' + r['last_id'], quiet=True)['body']
    print({k: v for k, v in r.items() if k != 'data'}, [m['id'] for m in r['data']])
    r = call('anthropic', 'no-max-tokens', 'POST', '/v1/messages', {'model': H, 'messages': [{'role': 'user', 'content': 'Say OK.'}]}, quiet=True)
    print(r.get('status'), (r.get('error') or {}).get('words'))
    r = call('anthropic', 'one-model', 'GET', '/v1/models/' + H, quiet=True)['body']
    print(sorted(r))
    r = call('google', 'one-model', 'GET', '/v1beta/models/gemini-3.5-flash-lite', quiet=True)['body']
    print(r)


if __name__ == '__main__':
    for step in sys.argv[1:]:
        globals()[step]()
