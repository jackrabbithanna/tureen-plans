"""For WP-254's review: a changed `max_uses` beside bound thinking (Anthropic, from the kept reply, no search);
the search beside structured output on each host; a Gemini reply that searched and called a function, sent back in
its open turn with and without the search steps."""
import copy
import json
import sys
from probe import call
from a2 import H, WEATHER, BETA
from g1 import G, I
from s1 import ASK, NEXT, said_g

BIND = {'type': 'adaptive', 'display': 'summarized', 'block_binding': {'prefix_mismatch_behavior': 'drop_block'}}
SCHEMA = {'type': 'object', 'properties': {'mountain': {'type': 'string'}, 'metres': {'type': 'integer'}}, 'required': ['mountain', 'metres'], 'additionalProperties': False}


def uses():
    first = json.load(open('out/anthropic-search-web_search_20250305-1.json'))['body']
    for n in (2, 1, 5):
        tool = {'type': 'web_search_20250305', 'name': 'web_search', 'max_uses': n}
        body = {'model': H, 'max_tokens': 200, 'tools': [tool, WEATHER], 'thinking': BIND,
                'messages': [{'role': 'user', 'content': ASK}, {'role': 'assistant', 'content': copy.deepcopy(first['content'])}, {'role': 'user', 'content': NEXT}]}
        r = call('anthropic', 'search-uses-%d' % n, 'POST', '/v1/messages', body, headers=BETA, quiet=True, timeout=180)
        b = r.get('body') or {}
        print('max_uses', n, '|', r.get('status'), json.dumps(b.get('input_transformations'))[:200] if r.get('status') == 200 else json.dumps(r['error']['words'])[:300])


def structured_a():
    tool = {'type': 'web_search_20250305', 'name': 'web_search', 'max_uses': 1}
    body = {'model': H, 'max_tokens': 1200, 'tools': [tool], 'messages': [{'role': 'user', 'content': 'Search the web once for the tallest mountain in Norway and give it with its height.'}],
            'output_config': {'format': {'type': 'json_schema', 'schema': SCHEMA}}}
    r = call('anthropic', 'search-structured', 'POST', '/v1/messages', body, quiet=True, timeout=180)
    if r.get('status') != 200:
        print('anthropic structured |', r.get('status'), json.dumps(r['error']['words'])[:300])
        return
    b = r['body']
    print('anthropic structured | 200', b['stop_reason'], [x['type'] for x in b['content']], [x.get('text', '')[:80] for x in b['content'] if x['type'] == 'text'], (b['usage'].get('server_tool_use') or {}))


def structured_g():
    body = {'model': G, 'store': False, 'tools': [{'type': 'google_search'}],
            'response_format': {'type': 'text', 'mime_type': 'application/json', 'schema': SCHEMA},
            'input': [{'type': 'user_input', 'content': [{'type': 'text', 'text': 'Search the web once for the tallest mountain in Norway and give it with its height.'}]}]}
    r = call('google', 'search-structured', 'POST', I, body, quiet=True, timeout=180)
    print('google structured |', said_g(r))
    if r.get('status') == 200:
        print('   ', [c.get('text', '')[:100] for s in r['body']['steps'] if s['type'] == 'model_output' for c in s.get('content') or []])


def open_turn():
    fn = {'type': 'function', 'name': 'get_weather', 'description': 'Get the current weather for one city.',
          'parameters': {'type': 'object', 'properties': {'city': {'type': 'string'}}, 'required': ['city']}}
    tools = [{'type': 'google_search'}, fn]
    user = {'type': 'user_input', 'content': [{'type': 'text', 'text': 'First search the web once for the capital of Norway. Then call get_weather for that city. Then say the weather in one line.'}]}
    r = call('google', 'search-open-1', 'POST', I, {'model': G, 'store': False, 'tools': tools, 'input': [user]}, quiet=True, timeout=180)
    print('first |', said_g(r))
    if r.get('status') != 200:
        return
    steps = r['body']['steps']
    calls = [s for s in steps if s['type'] == 'function_call']
    if not calls or not any(s['type'] == 'google_search_call' for s in steps):
        print('   the reply did not both search and call:', [s['type'] for s in steps])
        return
    result = {'type': 'function_result', 'call_id': calls[0]['id'], 'name': calls[0]['name'], 'result': '4 degrees, snow'}
    plain = [s for s in steps if s['type'] not in ('google_search_call', 'google_search_result')]
    for name, kept in (('whole', steps), ('search-steps-left-out', plain)):
        r2 = call('google', 'search-open-2-%s' % name, 'POST', I, {'model': G, 'store': False, 'tools': tools, 'input': [user] + copy.deepcopy(kept) + [result]}, quiet=True, timeout=180)
        print('next, %s |' % name, said_g(r2))


if __name__ == '__main__':
    globals()[sys.argv[1]]()
