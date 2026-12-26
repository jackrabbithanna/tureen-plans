"""WP-317: can the text a search found be asked for (`include: web_search_call.results`), and does sending it back
with a function's result spare the second search?
usage: s6.py [MODEL] [EFFORT]"""
import json
import sys

from kit import SEARCH, SOURCES, WEATHER, respond, user
from s5 import TASK

model = sys.argv[1] if len(sys.argv) > 1 else 'gpt-5.4-nano'
effort = sys.argv[2] if len(sys.argv) > 2 else 'low'
first, tools = [user(TASK)], (SEARCH, WEATHER)
record, out, usage, last = respond('search-results-1-%s-%s' % (model, effort), model, first, effort=effort, tools=tools,
                                   include=(SOURCES, 'web_search_call.results'))
if record.get('status') != 200:
    sys.exit(0)
for item in out:
    if item['type'] == 'web_search_call':
        print('    KEYS of the search item: %s; of its action: %s' % (sorted(item), sorted(item.get('action') or {})))
        print('    SIZE of the item: %d characters' % len(json.dumps(item)))
calls = [item for item in out if item['type'] == 'function_call']
if calls:
    results = [{'type': 'function_call_output', 'call_id': call['call_id'], 'output': '4 degrees, snow'} for call in calls]
    respond('search-results-2-whole-%s-%s' % (model, effort), model, first + out + results, effort=effort, tools=tools,
            include=(SOURCES, 'web_search_call.results'))
