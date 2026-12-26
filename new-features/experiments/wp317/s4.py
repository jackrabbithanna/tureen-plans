"""WP-317: real searches on OpenAI, each a streamed Responses request with nothing stored. Each search is charged
(1 cent a call, and what it reads as input), so each case is run once and by name.
usage: s4.py CASE [MODEL] [EFFORT]
  alone      one search, the stream kept (`search-alone-…`), and the items it gave kept for `next`
  next       the turn after `alone`, four ways: every item sent back; the search's items left out; the reasoning left
             out; the message alone
  beside     a search and a function tool in one request, then the function's result sent back, the search's items
             with it and without
  capped     a task that invites several searches, with max_tool_calls 1
  open       the same task with no cap: which actions come, and how many
"""
import json
import os
import sys

import kit
from kit import SEARCH, WEATHER, respond, user

ASK = ('Search the web: what is the latest stable release of the Python programming language, and when was it '
       'released? Answer in two sentences.')
AFTER = 'In one word: which programming language was that about?'
BOTH = ('Do both: search the web for the latest stable release of the Python programming language, and get the '
        'weather in Oslo with the get_weather tool. Then answer in two sentences.')
MANY = ('Search the web and compare the latest stable releases of Python, Ruby and PHP: each version number and its '
        'date, each taken from the language\'s own official site. Answer in a list of three lines.')


def state(name):
    return os.path.join(kit.probe.OUT, 'state-%s.json' % name)


def alone(model, effort):
    record, out, usage, last = respond('search-alone-%s-%s' % (model, effort), model, [user(ASK)], effort=effort)
    json.dump(out, open(state('alone-%s-%s' % (model, effort)), 'w'), indent=1)
    for item in out:
        if item.get('type') == 'message':
            for part in item.get('content') or []:
                print('    TEXT: ' + json.dumps(part.get('text')))
                for note in part.get('annotations') or []:
                    print('    NOTE: ' + json.dumps(note)[:300])
        if item.get('type') == 'web_search_call':
            print('    CALL: ' + json.dumps(item)[:900])
    print('    tool_usage / other fields of the response: ' + json.dumps({k: v for k, v in (last or {}).items()
          if k in ('tool_usage', 'max_tool_calls', 'tools', 'tool_choice', 'status')})[:600])


def after(model, effort):
    out = json.load(open(state('alone-%s-%s' % (model, effort))))
    first = [user(ASK)]
    kinds = {'whole': out,
             'no-search': [item for item in out if item['type'] != 'web_search_call'],
             'no-reasoning': [item for item in out if item['type'] != 'reasoning'],
             'message-alone': [item for item in out if item['type'] == 'message']}
    for name, items in kinds.items():
        respond('search-next-%s-%s-%s' % (name, model, effort), model, first + items + [user(AFTER)], effort=effort)


def beside(model, effort):
    first = [user(BOTH)]
    record, out, usage, last = respond('search-beside-1-%s-%s' % (model, effort), model, first, effort=effort,
                                       tools=(SEARCH, WEATHER))
    calls = [item for item in out if item['type'] == 'function_call']
    if not calls:
        print('    no function call in the reply: nothing to send back')
        return
    results = [{'type': 'function_call_output', 'call_id': call['call_id'], 'output': '4 degrees, snow'}
               for call in calls]
    respond('search-beside-2-whole-%s-%s' % (model, effort), model, first + out + results, effort=effort,
            tools=(SEARCH, WEATHER))
    respond('search-beside-2-no-search-%s-%s' % (model, effort), model,
            first + [item for item in out if item['type'] != 'web_search_call'] + results, effort=effort,
            tools=(SEARCH, WEATHER))


def several(model, effort, cap):
    extra = {'max_tool_calls': cap} if cap else None
    record, out, usage, last = respond('search-%s-%s-%s' % ('capped' if cap else 'open', model, effort), model,
                                       [user(MANY)], effort=effort, extra=extra, most=4000)
    actions = [(item.get('action') or {}).get('type') for item in out if item['type'] == 'web_search_call']
    print('    ACTIONS: %s' % actions)


if __name__ == '__main__':
    case = sys.argv[1]
    model = sys.argv[2] if len(sys.argv) > 2 else 'gpt-5.4-nano'
    effort = sys.argv[3] if len(sys.argv) > 3 else 'low'
    effort = None if effort == 'None' else effort
    {'alone': alone, 'next': after, 'beside': beside, 'capped': lambda m, e: several(m, e, 1),
     'open': lambda m, e: several(m, e, 0)}[case](model, effort)
