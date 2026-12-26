"""WP-317: a reply that searches and then calls a function, and what may go back with the function's result while the
turn is still open: every item; the search's items left out; the search's items and the reasoning left out.
usage: s5.py [MODEL] [EFFORT]"""
import json
import sys

from kit import SEARCH, WEATHER, respond, user

TASK = ('Do these in order. First search the web for the latest stable release of the Python programming language. '
        'Then, in the same reply, call get_weather for the city of Oslo. After the tool answers, say in one sentence '
        'the version you found and the weather.')
if __name__ == '__main__':
    model = sys.argv[1] if len(sys.argv) > 1 else 'gpt-5.4-nano'
    effort = sys.argv[2] if len(sys.argv) > 2 else 'low'
    first = [user(TASK)]
    tools = (SEARCH, WEATHER)
    record, out, usage, last = respond('search-then-call-1-%s-%s' % (model, effort), model, first, effort=effort, tools=tools)
    kinds = [item['type'] for item in out]
    print('    ORDER: %s' % kinds)
    calls = [item for item in out if item['type'] == 'function_call']
    if 'web_search_call' not in kinds or not calls:
        print('    the reply did not hold both: nothing more is sent')
        sys.exit(0)
    json.dump(out, open('out/state-then-call-%s-%s.json' % (model, effort), 'w'), indent=1)
    results = [{'type': 'function_call_output', 'call_id': call['call_id'], 'output': '4 degrees, snow'} for call in calls]
    ways = {'whole': out,
            'no-search': [item for item in out if item['type'] != 'web_search_call'],
            'call-alone': calls}
    for name, items in ways.items():
        respond('search-then-call-2-%s-%s-%s' % (name, model, effort), model, first + items + results, effort=effort,
                tools=tools)
