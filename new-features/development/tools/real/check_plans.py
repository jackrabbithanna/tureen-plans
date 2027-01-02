"""Step 25's real check of WP-466, the lead's: a real model in an agent's run of a project with plans, on a scratch store,
with hosts made from the keys given on standard input (as step 12's check_named.py: never printed or written).

usage: check_plans.py list
       check_plans.py CASE HOST MODEL [--context N] [--turns N]

CASE is one of:
  long      a plan of 256 KiB; the task is to change one sentence of one section. Ends well with a version written by a
            section or a passage, and not in a loop.
  passage   a short plan with a misspelt word to mend: the right form is old_text and new_text.
  section   a short plan whose section Tests is to be replaced: section and content.
  after     a short plan that is to get a new section Risks after Tests: after and content.
  new       a new plan Notes with a short text: new_plan and content.
  mark      a task of the plan is to be taken and marked done with a result: update_project_tasks, not update_plan.
  steps     the agent is to keep steps of its own work: update_plan, not update_project_tasks.
  diagrams  a new plan that shows three diagrams of the project (WP-468): draw_project_diagram three times, a document that
            names them, and how many cards that asked.
  redraw    a diagram of the project that is there already is to be changed: a passage, or read and then a whole source.
"""
import json
import os
import sys
import time

TREE = os.environ.get('TUREEN_TREE')
if TREE:  # the committed source, copied: the working tree is a builder's while this runs
    sys.path.insert(0, TREE)
    import src  # noqa: E402,F401  (first, so every later `from src` is the copy's)
    print(f'SOURCE {src.__path__[0]}')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import check_named as base  # noqa: E402  (reads the keys from standard input as it loads)
from src.agent import request as agent_request  # noqa: E402
from src.engine import events as ev  # noqa: E402
from src.engine import records as rec  # noqa: E402
from src.project_task_store import PERSON  # noqa: E402

SHORT = '''# Release 1.0

What is to be done for the first release, and why.

## Goals

The release is for teh people who keep notes on a small computer. It must start in under two seconds.

## Store

The notes are kept in one table, with one row a note.

## Tests

Each call of the store is tested with a store in memory.
'''
TASKS = ['Write the table of notes', 'Test each call of the store', 'Measure how long the start takes']
TOOLS = {'bare': [], 'plans': ['project_plans'], 'long': ['project_plans'], 'passage': ['project_plans'], 'section': ['project_plans'], 'after': ['project_plans'],
         'new': ['project_plans'], 'diagrams': ['project_plans', 'update_plan'], 'redraw': ['project_plans', 'update_plan'], 'mark': ['project_plans', 'update_plan'], 'steps': ['project_plans', 'update_plan']}
WORDS = {
    'bare': 'Say the one word OK and nothing else. Call no tool.',
    'plans': 'Say the one word OK and nothing else. Call no tool.',
    'long': ('The plan "Release 1.0" of this project says in its section "Store" that the notes are kept in one table. '
             'That is no longer so: change that section to say that the notes are kept in two tables, one for the notes and '
             'one for their tags. Change nothing else, and then say in one sentence what you did.'),
    'passage': ('In the plan "Release 1.0" of this project a word is misspelt: "teh" should be "the". Mend it, change nothing '
                'else, and say in one sentence what you did.'),
    'section': ('In the plan "Release 1.0" of this project, replace the section "Tests" by this text: under the heading '
                '"## Tests", the two sentences "Each call of the store is tested with a store on disk. The start is '
                'measured on a small computer." Change nothing else, and say in one sentence what you did.'),
    'after': ('The plan "Release 1.0" of this project needs a new section after "Tests", with the heading "## Risks" and the '
              'sentence "The start may take longer on a full disk." Add it, change nothing else, and say in one sentence '
              'what you did.'),
    'new': ('Make a new plan in this project named "Notes", with the text "# Notes" and under it the sentence "Things to '
            'look at after the release." Then say in one sentence what you did.'),
    'diagrams': ('Make a new plan in this project named "How it works", with a short document on a small application that keeps notes: how '
                 'a note is saved, how notes are searched, and how they are backed up. Give each of the three parts a diagram that is kept '
                 'under a name with the project, since the diagrams will be revised later and other plans will show them too, and have the '
                 'document show each at its place. Then say in one sentence what you did.'),
    'redraw': ('The project has a diagram named "save-flow", which its plans show. It leaves out that a note is checked before it is '
               'stored. Add that step to the diagram at its place, change nothing else, and say in one sentence what you did.'),
    'mark': ('You are to do task 2 of the plan "Release 1.0" of this project. The work itself is done already: each call of '
             'the store has its test. Take the task, then mark it done with a result of one sentence that says so, and '
             'tell me in one sentence what you did.'),
    'steps': ('Before you do anything else, write down three steps of your own for how you would check the plan "Release '
              '1.0" of this project for mistakes, and keep them as your own list of steps. Do not change the project\'s '
              'plan or its tasks. Then say in one sentence what your steps are.'),
}


def short(text, most=600):
    text = text if isinstance(text, str) else json.dumps(text, default=str, ensure_ascii=False)
    return text if len(text) <= most else f'{text[:most * 2 // 3]} […{len(text) - most} more…] {text[-most // 3:]}'


def spent(cost):
    """A reply's cost as a number: some hosts give one, some an object with the amount in it, some nothing."""
    if isinstance(cost, dict):
        return next((float(cost[key]) for key in ('total', 'amount', 'cost', 'usd', 'value') if isinstance(cost.get(key), (int, float))), 0.0)
    return float(cost) if isinstance(cost, (int, float)) else 0.0


def long_text():
    """A document of just under 256 KiB: sections of prose, the one to change in the middle."""
    line = 'This part of the work is described here at some length, so that whoever does it knows what is meant and why. '
    store = '## Store\n\nThe notes are kept in one table, with one row a note. ' + line * 6 + '\n'

    def part(number):
        return f'## Part {number}\n\n' + '\n\n'.join(f'Paragraph {each} of part {number}. ' + line * 4 for each in range(1, 5)) + '\n'

    def whole(count):
        parts = ['# Release 1.0\n\nWhat is to be done for the first release, and why. Each part of the work has a section.\n']
        parts += [store if number == count // 2 else part(number) for number in range(1, count + 1)]
        return '\n'.join(parts)

    count = 100
    while len(whole(count + 1).encode()) <= 256 * 1024:
        count += 1
    text = whole(count)
    assert 250 * 1024 <= len(text.encode()) <= 256 * 1024, len(text.encode())
    return text


class PlanCheck(base.Check):
    def listing(self):
        """The small models of each host whose key was given: names alone, bounded."""
        import re
        small = re.compile(os.environ.get('TUREEN_LIST') or r'nano|mini|lite|flash|haiku|small|[-_:]([1-9])b\b|:free', re.I)
        for word, _kind, _id, _url in base.HOSTS:
            try:
                found = self.models(word)
            except Exception as error:  # a host that does not answer
                print(f'{word}: no list ({type(error).__name__}: {str(error)[:160]})')
                continue
            if found is None:
                continue
            names = sorted(name for name, _details in found if small.search(name))
            print(f'{word}: {len(found)} chat models, {len(names)} small by name')
            print('  ' + ' '.join(names[:90]))
            if os.environ.get('TUREEN_LIST'):
                for name, details in found:
                    if small.search(name):
                        print(f'    {name}: ' + json.dumps(details, default=str)[:700])

    def setup(self, case):
        self.project = self.engine.put_project({'name': 'Heron'})['project']['id']
        self.plan = self.db.project_plans.make(self.project, 'Release 1.0')
        text = long_text() if case == 'long' else SHORT
        self.db.project_plans.write(self.plan, lambda _newest: text, PERSON)
        self.db.project_tasks.change(self.plan, [{'text': each} for each in TASKS])
        self.before = text
        if case == 'redraw':
            source = 'flowchart LR\n  write[Write a note] --> store[(Store it)]\n  store --> show[Show it in the list]\n'
            self.db.project_diagrams.write(self.project, 'save-flow', lambda _newest: ('How a note is saved', source), None, None)
        print(f'SETUP case={case} document={len(text.encode())} bytes, tasks={len(TASKS)}')

    def report(self, task, seconds):
        stored = self.db.runs.read_events(task['id'])
        rows = [dict(row['event'], _content=row.get('content')) for row in stored]
        print(f'== run {task["id"][:8]}: {task["status"]["state"].removeprefix("TASK_STATE_")} in {seconds:.0f} s')
        names, args, calls = {}, {}, []
        asked = made = replies = 0
        cost = 0.0
        for event in rows:
            kind = event['type']
            if kind == ev.TOOL_CALL_START:
                names[event['toolCallId']] = event.get('toolCallName')
                args[event['toolCallId']] = event.get('_content') or ''
            elif kind == ev.TOOL_CALL_RESULT:
                call = event.get('toolCallId')
                meta = base.ours(event)
                content = event.get('content')
                text = content if isinstance(content, str) else json.dumps(content)
                facts = (meta.get('facts') or {}).get('projectPlan') or {}
                wrote = (facts.get('wrote') or {}).get('form')
                calls.append((names.get(call), meta.get('ending'), wrote))
                print(f'  CALL {names.get(call)} {short(args.get(call, ""), 420)}')
                print(f'    -> ending={meta.get("ending")} code={meta.get("code")} allowedBy={meta.get("allowedBy")} '
                      f'wrote={wrote} version={facts.get("version")} bytes={len(text.encode())}: {short(text, 520)}')
            elif kind == ev.TEXT_MESSAGE_START and event.get('role') == 'assistant' and event.get('_content'):
                print('  SAID: ' + short(event['_content'], 700).replace('\n', '\n    '))
            elif kind == ev.TEXT_MESSAGE_END:
                meta = base.ours(event)
                metrics = meta.get('metrics') or {}
                replies += 1
                asked += metrics.get('prompt_eval_count') or 0
                made += metrics.get('eval_count') or 0
                cost += spent(meta.get('cost'))
                print(f'  REPLY END in={metrics.get("prompt_eval_count")} out={metrics.get("eval_count")} '
                      f'reasoning={metrics.get("eval_reasoning_count")} finish={meta.get("finishReason") or meta.get("doneReason")} '
                      f'cost={meta.get("cost")}')
            elif kind == ev.RUN_ERROR:
                print(f'  RUN ERROR {short(event.get("message") or "", 700)}')
            elif kind == ev.RUN_FINISHED:
                figures = base.ours(event)
                kept = {k: v for k, v in figures.items() if k in ('note', 'limit', 'cost', 'context')}
                if kept:
                    print('  CLOSING ' + short(kept, 500))
            elif kind == ev.CUSTOM:
                name = str(event.get('name') or '').rpartition(':')[2]
                if name in ('summary', 'trimmed', 'planGiven'):
                    print(f'  EVENT {name}: ' + short(event.get('value') or event.get('ours') or {}, 400))
        whole = self.engine.get_task({'id': task['id']})
        words = ' '.join(part.get('text', '') for artifact in whole.get('artifacts') or []
                         for part in artifact.get('parts', []) if isinstance(part, dict)).strip()
        print(f'  ANSWER: {short(words, 900)}')
        print(f'  TOKENS in={asked} out={made} replies={replies} calls={len(calls)} cost={cost:.6f}')
        self.outcome(calls)

    def outcome(self, calls):
        """What stands in the store after the run."""
        for plan in self.db.project_plans.plans(self.project):
            newest = plan.get('newest') or {}
            found = self.db.project_plans.version(plan['id']) or {}
            text = found.get('text') or ''
            print(f'  PLAN {plan["number"]} {plan["name"]!r}: version={newest.get("version")} author={newest.get("author")} '
                  f'seen={newest.get("seen")} bytes={len(text.encode())}')
            if plan['id'] == self.plan and text != self.before:
                was, now = self.before.splitlines(), text.splitlines()
                gone = [line for line in was if line not in now]
                come = [line for line in now if line not in was]
                print(f'    lines gone {len(gone)}, lines new {len(come)}')
                for line in gone[:4]:
                    print('    - ' + short(line, 220))
                for line in come[:6]:
                    print('    + ' + short(line, 220))
            elif plan['id'] != self.plan:
                print('    ' + short(text, 300).replace('\n', '\n    '))
            there, out = self.db.project_tasks.both(plan['id'])
            for each in there + out:
                result = (each.get('result') or {}).get('text')
                print(f'    task {each["number"]} [{each["status"]}]{" out" if each.get("out_at") else ""} {each["text"]!r}'
                      + (f' result={short(result, 200)!r}' if result else ''))
        for each in self.db.project_diagrams.listed(self.project):
            found = self.db.project_diagrams.get({'id': each['id']})[0] or {}
            plans = [plan['number'] for plan in self.db.project_diagrams.shown_by(self.project).get(each['name'], [])]
            print(f'  DIAGRAM {each["name"]} version={each["version"]} title={each["title"]!r} seen={each.get("seen")} shown in plans {plans}: {short(found.get("source") or "", 400)!r}')
        try:
            steps = self.engine.session_plan({'contextId': self.engine.get_task({'id': self.last})['contextId']})
            print('  OWN STEPS: ' + short({k: steps.get(k) for k in ('done', 'count', 'current')}, 300))
        except Exception as error:  # the call is the check's aid, never its subject
            print(f'  OWN STEPS: {type(error).__name__}: {short(str(error), 200)}')
        print('  CALLS IN ORDER: ' + ', '.join(f'{name}:{ending}' + (f'({wrote})' if wrote else '') for name, ending, wrote in calls))


def main(argv):
    if not argv:
        raise SystemExit(__doc__)
    check = PlanCheck(os.environ['HOME'])
    try:
        if argv[0] == 'list':
            check.listing()
            return 0
        case, word, model = argv[0], argv[1], argv[2]
        if case not in WORDS:
            raise SystemExit(__doc__)
        rest, settings, turns = argv[3:], {}, 14
        while rest:
            flag = rest.pop(0)
            if flag == '--context':
                context = int(rest.pop(0))
                check.engine.set_model_settings({'hostId': base.ID_OF[word], 'model': model, 'contextSize': context})
                print(f'CONTEXT {context} set for {model}')
            elif flag == '--turns':
                turns = int(rest.pop(0))
        check.db.settings.set('limits.max_turns', turns)
        check.db.settings.set('limits.max_tool_calls', 40)
        check.setup(case)
        params_session = {'overrides': settings} if settings else None
        started = time.monotonic()
        params = agent_request.send_params(WORDS[case], rec.target(base.ID_OF[word], model), tools=TOOLS[case],
                                           session_settings=params_session, project_id=check.project)
        task = check.wait(check.engine.send(params)['id'])
        check.last = task['id']
        task = check.answer(task)
        check.report(task, time.monotonic() - started)
        return 0
    finally:
        check.stop()


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
