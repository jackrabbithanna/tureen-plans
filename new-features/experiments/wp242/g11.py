"""Google, for WP-254's brief: the search tool beside a function tool in one request."""
import json
import sys
from probe import call
from g1 import I

FUNCTION = {'type': 'function', 'name': 'get_weather', 'description': 'Get the current weather for one city.',
            'parameters': {'type': 'object', 'properties': {'city': {'type': 'string'}}, 'required': ['city']}}


def one(model):
    body = {'model': model, 'store': False, 'tools': [{'type': 'google_search'}, FUNCTION],
            'input': [{'type': 'user_input', 'content': [{'type': 'text', 'text': 'Without searching, call get_weather for Oslo.'}]}]}
    r = call('google', 'search-and-function-%s' % model, 'POST', I, body, quiet=True, timeout=180)
    if r.get('status') != 200:
        print(model, '|', r.get('status'), json.dumps(r['error'].get('body') or r['error']['words'])[:260])
        return
    b = r['body']
    u = b.get('usage') or {}
    print(model, '|', 200, b.get('status'), [s['type'] for s in b.get('steps', [])], 'searches', json.dumps(u.get('grounding_tool_count')))


if __name__ == '__main__':
    for name in sys.argv[1:]:
        one(name)
