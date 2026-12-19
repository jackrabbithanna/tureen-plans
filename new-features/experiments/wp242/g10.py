"""Google, for WP-254's brief: which chat models take the search tool, asked something that needs no search."""
import json
import sys
from probe import call
from g1 import I


def one(model):
    body = {'model': model, 'store': False, 'tools': [{'type': 'google_search'}],
            'input': [{'type': 'user_input', 'content': [{'type': 'text', 'text': 'Without searching, reply with the one word OK.'}]}]}
    r = call('google', 'search-tool-%s' % model, 'POST', I, body, quiet=True, timeout=180)
    if r.get('status') != 200:
        print(model, '|', r.get('status'), json.dumps(r['error'].get('body') or r['error']['words'])[:200])
        return
    b = r['body']
    u = b.get('usage') or {}
    print(model, '|', 200, [s['type'] for s in b.get('steps', [])], '| in', u.get('total_input_tokens'), 'searches', json.dumps(u.get('grounding_tool_count')))


if __name__ == '__main__':
    for name in sys.argv[1:]:
        one(name)
