"""Anthropic, for WP-254's brief: the search's blocks sent back as Tureen would rebuild them, beside bound thinking."""
import copy
import json
from probe import call
from a2 import H, WEATHER, BETA
from s1 import ASK, NEXT

BIND = {'type': 'adaptive', 'display': 'summarized', 'block_binding': {'prefix_mismatch_behavior': 'drop_block'}}
first = json.load(open('out/anthropic-search-web_search_20250305-1.json'))['body']
tool = {'type': 'web_search_20250305', 'name': 'web_search', 'max_uses': 2}
whole = first['content']
joined = ''.join(b['text'] for b in whole if b['type'] == 'text')
head = [b for b in whole if b['type'] != 'text']
cases = (('whole', whole, [tool, WEATHER]),
         ('carried-then-one-text', head + [{'type': 'text', 'text': joined}], [tool, WEATHER]),
         ('thinking-kept-search-left-out', [b for b in head if b['type'] == 'thinking'] + [{'type': 'text', 'text': joined}], [tool, WEATHER]),
         ('result-without-encrypted', [({**b, 'content': [{k: v for k, v in item.items() if k != 'encrypted_content'} for item in b['content']]} if b['type'] == 'web_search_tool_result' else b) for b in head] + [{'type': 'text', 'text': joined}], [tool, WEATHER]),
         ('carried-then-one-text-tool-gone', head + [{'type': 'text', 'text': joined}], [WEATHER]),
         ('search-blocks-no-thinking-tool-gone', [b for b in head if b['type'] != 'thinking'] + [{'type': 'text', 'text': joined}], [WEATHER]))
for name, content, tools in cases:
    body = {'model': H, 'max_tokens': 300, 'tools': tools, 'thinking': BIND,
            'messages': [{'role': 'user', 'content': ASK}, {'role': 'assistant', 'content': copy.deepcopy(content)}, {'role': 'user', 'content': NEXT}]}
    r = call('anthropic', 'search-back-%s' % name, 'POST', '/v1/messages', body, headers=BETA, quiet=True, timeout=180)
    if r.get('status') != 200:
        print(name, '|', r.get('status'), json.dumps(r['error']['words'])[:330])
        continue
    b = r['body']
    print(name, '| 200', b['stop_reason'], [x['type'] for x in b['content']], 'in', b['usage'].get('input_tokens'), 'searches', (b['usage'].get('server_tool_use') or {}).get('web_search_requests'), '| transformations', json.dumps(b.get('input_transformations'))[:200])
