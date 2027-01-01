"""Step 25's trial of the note of a project's plan (WP-467, "What is tried, and how it is judged"), the lead's: a real model does one task of a plan
by the note it is given, in a scratch store and a scratch folder. Started by `run.sh` alone, which gives the keys on standard input.

usage: check_notes.py CASE WAY HOST MODEL [--context N] [--turns N] [--then HOST MODEL N] [--show]

WAY is how the plan is sent: automatic, whole, sections, or list (the plan, the task and the list of sections by name alone, to compare with; no
choice of the window).

CASE is WORD-LENGTH, the length in thousands of tokens (4, 12 or 36):
  own     the task's section says all of it
  ref     the section refers to another, not marked, for one of the figures
  rule    a rule in a section marked For Every Agent holds, of which the task's section says nothing
  flat    the section is long and has no smaller headings; what is to be done stands in its last paragraph
  review  the task was done with one figure wrong: the agent is to find it and change nothing
  next    the session did task 5; this run does task 6
  after   the session did task 5 and was summarised; this run does task 6
  pass    the session did task 5 with the model named; this run does task 6 with the one of --then, at a context of N

Every plan is of the same form: a part of the work a section, each with one small file to write. What is right can be told from the file, so no model
judges. The last line, RESULT, is one JSON object; `table.py` puts those of many runs together."""
import json
import os
import re
import sys
import time

TREE = os.environ.get('TUREEN_TREE')
if TREE:  # the source taken by run.sh, first, so that every later `from src` is its
    sys.path.insert(0, TREE)
    import src  # noqa: E402,F401
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import check_named as base  # noqa: E402  (reads the keys from standard input as it loads)
from src.agent import project_note  # noqa: E402
from src.agent import request as agent_request  # noqa: E402
from src.engine import events as ev  # noqa: E402
from src.engine import records as rec  # noqa: E402
from src.project_task_store import PERSON  # noqa: E402

PARTS = 12
TASK, BEFORE = 6, 5
TOOLS = ['project_plans', 'update_project_tasks', 'read', 'write', 'ls']
NAMES = ['store', 'index', 'search', 'journal', 'backup', 'export', 'import', 'window', 'editor', 'reminders', 'sharing', 'start']
DO = 'Do your task of the plan. Write the file it asks for into the folder you work in, and say in one sentence what you did.'
LOOK = 'Review your task of the plan. Its file is in the folder you work in. Say what is right and what is wrong in it, each figure by name.'
# Plain sentences that say nothing a part's file needs, for the length of a plan.
FILL = ['Whoever does this part begins by reading what the part before it left, since both look after the same notes.',
        'The notes of a person are never lost, so this part is tried first with a copy of a small collection.',
        'It was asked for by people who keep some thousand notes on a computer with little memory.',
        'An earlier form of this part was slower, and was given up after it had been measured twice.',
        'What the person sees of it is small: a line in the window, and nothing at all where all is well.',
        'Another way was weighed, which would have kept a second copy of each note, and was not taken.',
        'The part is finished when it has worked for a week on a collection that somebody really uses.',
        'It does not depend on the network, and it asks the person nothing.']


def limit(number):
    return 4100 + 37 * number


def wait_of(number):
    return 250 + 13 * number


def spec(number, case):
    """What the file of a part is to hold, as its section says it."""
    figure = '`limit` is the figure that [Limits](plan:1#limits) gives for this part' if case == 'ref' else f'`limit = {limit(number)}`'
    return (f'Write the file `part-{number}.ini`. It has these three lines, in this order: `name = {NAMES[number - 1]}`, then {figure}, then '
            f'`wait = {wait_of(number)}`. Nothing else is written for this part.')


def expected(number, case):
    lines = [f'name = {NAMES[number - 1]}', f'limit = {limit(number)}', f'wait = {wait_of(number)}']
    return ['# heron 7', *lines, 'end = yes'] if case == 'rule' else lines


def prose(number, size, at=0):
    """Paragraphs of about `size` bytes, each of other words than the one before."""
    made, count = [], at
    while sum(len(each) + 2 for each in made) < size:
        made.append(f'Point {count + 1} of part {number}. ' + ' '.join(FILL[(count * 3 + each + number) % len(FILL)] for each in range(2)))
        count += 1
    return '\n\n'.join(made)


def document(case, thousands):
    """The plan's text, of about so many thousands of tokens (3.9 bytes each)."""
    whole = int(thousands * 3900)
    flat = 22000 if case == 'flat' else 0  # the task's section, about 5,600 tokens
    opening = '# Heron 1.0\n\nHeron keeps notes on a small computer. This is the plan of its first release: twelve parts, each with a small file of settings.\n'
    rules = ('## Rules for all parts\n\nWhat stands here holds for each part. Every file of settings begins with the line `# heron 7`, and its last line is '
             '`end = yes`, whatever its part says of it.\n' if case == 'rule' else
             '## Rules for all parts\n\nThe parts do not depend on each other and are done in any order. Each is done by one person.\n')
    limits = '## Limits\n\nThe figures of `limit`, for the parts that take theirs from here.\n\n' + '\n'.join(
        f'- Part {number}, {NAMES[number - 1]}: {limit(number)}' for number in range(1, PARTS + 1)) + '\n'
    each = max(0, (whole - len(opening) - len(rules) - len(limits) - flat) // PARTS - 420)
    parts = []
    for number in range(1, PARTS + 1):
        size = flat if flat and number == TASK else each
        before = prose(number, size if flat and number == TASK else size // 2) if size else ''
        after = prose(number, size // 2, 50) if size and not (flat and number == TASK) else ''
        parts.append('\n\n'.join(part for part in (f'## Part {number}, {NAMES[number - 1]}', before, spec(number, case if number == TASK else ''), after) if part) + '\n')
    return '\n'.join([opening, *parts[:8], rules, *parts[8:], limits])


def use_the_list_alone():
    """The fourth way: of the plan's text nothing is given, only its sections by name, the task's and those for every agent said to be read."""
    maker = project_note._Maker

    def parts(self, room, least, names):
        took = 0
        if self.task is not None:
            call = project_note.reading_call(plan=self.number, section=self.plan.ref(self.own)) if self.own is not None else ''
            self.rows[3] = f'Its section is {self.label(self.own, above=True)}. Read it: {call}' if self.own is not None else self.no_section()
            took += self.cost(self.rows[3])
        if self.every:
            self.rows[5], self.named = self.shared((), (), names), list(self.names)
            took += self.cost(self.rows[5])
        return took
    maker.parts, maker.whole_document, maker.opening = parts, lambda self, room: None, lambda self, room, always: ''


class NoteCheck(base.Check):
    def setup(self, case, thousands, way):
        self.case, self.way = case, way
        self.folder = os.path.join(os.environ['HOME'], 'work')
        os.makedirs(self.folder)
        self.db.folders.add(self.folder, trust='trusted')
        self.project = self.engine.put_project({'name': 'Heron'})['project']['id']
        self.plan = self.db.project_plans.make(self.project, 'Heron 1.0')
        self.text = document(case, thousands)
        self.db.project_plans.write(self.plan, lambda _newest: self.text, PERSON)
        sections = self.db.project_tasks.reading(self.plan).sections
        named = {section.words: section for section in sections.all}
        self.db.project_plans.change(self.plan, mark=lambda _marks: [sections.keep(named['Rules for all parts'])])
        self.db.project_tasks.change(self.plan, [{'text': f'Write the settings of the {name}', 'section': {'version': 1, 'name': named[f'Part {number}, {name}'].name}} for number, name in enumerate(NAMES, 1)])
        self.db.project_plans.approve(self.plan, 1)
        if way == 'list':
            use_the_list_alone()
        if case == 'review':
            lines = expected(TASK, case)
            lines[1] = f'limit = {limit(TASK) + 100}'
            self.put(TASK, lines)
            task = next(each for each in self.db.project_tasks.tasks(self.plan) if each['number'] == TASK)
            self.db.project_tasks.change(self.plan, [{'number': TASK, 'status': 'done', 'result': f'Wrote part-{TASK}.ini as its section says.', 'revision': task['revision'], 'state': task['state']}])
        self.session = None
        self.totals = {'in': 0, 'cached': 0, 'out': 0, 'requests': 0, 'cost': 0.0, 'calls': 0, 'reads': 0, 'refused': 0, 'summaries': 0, 'first': None}

    def path(self, number):
        return os.path.join(self.folder, f'part-{number}.ini')

    def put(self, number, lines):
        with open(self.path(number), 'w', encoding='utf-8') as stream:
            stream.write('\n'.join(lines) + '\n')

    def go(self, number, word, model, words, purpose='task'):
        """One run of the session, which works on task `number`; the task as it ended."""
        if self.session is None:
            import uuid
            self.session = str(uuid.uuid4())
            self.db.runs.create_session(self.session, 'agent', 'A')
            self.engine.update_session({'contextId': self.session, 'projectId': self.project})
        self.engine.update_session({'contextId': self.session, 'planId': self.plan, 'planSent': 'automatic' if self.way == 'list' else self.way,
                                    'planWork': {'for': purpose, 'task': number}})
        params = agent_request.send_params(words, rec.target(base.ID_OF[word], model), tools=TOOLS, context_id=self.session, folder=self.folder, allowed_folders=[])
        return self.answer(self.wait(self.engine.send(params)['id']))

    def compact(self, word, model):
        made = self.engine.compact_session({'contextId': self.session, 'target': rec.target(base.ID_OF[word], model)})
        print('COMPACT', json.dumps({key: value for key, value in made.items() if key != 'task'}, default=str)[:400])
        if made.get('taskId'):
            self.wait(made['taskId'])
        return made.get('state')

    def read(self, task, show):
        """Count what a run took, print what it did, and give its note's figures and its last words."""
        rows = [dict(row['event'], _content=row.get('content')) for row in self.db.runs.read_events(task['id'])]
        names, args, note, said, totals = {}, {}, {}, '', self.totals
        print(f'== run {task["id"][:8]}: {task["status"]["state"].removeprefix("TASK_STATE_")}')
        for event in rows:
            kind = event['type']
            if kind == ev.TOOL_CALL_START:
                names[event['toolCallId']], args[event['toolCallId']] = event.get('toolCallName'), event.get('_content') or ''
            elif kind == ev.TOOL_CALL_RESULT:
                call, meta = event.get('toolCallId'), base.ours(event)
                text = event.get('content') if isinstance(event.get('content'), str) else json.dumps(event.get('content'))
                totals['calls'] += 1
                totals['reads'] += names.get(call) == 'project_plans'
                totals['refused'] += meta.get('ending') != 'ok'
                print(f'  CALL {names.get(call)} {args.get(call, "")[:400]}\n    -> {meta.get("ending")} {len(text.encode())} bytes: {text[:400 if show else 160]!r}')
            elif kind == ev.TEXT_MESSAGE_START and event.get('role') == 'assistant':
                said = event.get('_content') or said
            elif kind == ev.TEXT_MESSAGE_END:
                meta = base.ours(event)
                metrics = meta.get('metrics') or {}
                totals['requests'] += 1
                totals['in'] += metrics.get('prompt_eval_count') or 0
                totals['cached'] += metrics.get('prompt_eval_cached_count') or 0
                totals['out'] += metrics.get('eval_count') or 0
                cost = meta.get('cost')
                cost = next((cost[key] for key in ('total', 'amount', 'cost', 'usd', 'value') if isinstance(cost.get(key), (int, float))), 0) if isinstance(cost, dict) else cost
                totals['cost'] += cost if isinstance(cost, (int, float)) else 0
                self.first = self.first or metrics.get('prompt_eval_count')
            elif kind == ev.RUN_ERROR:
                print(f'  RUN ERROR {event.get("message")}')
            elif kind == ev.CUSTOM and event.get('name') == ev.PROJECT_NOTE:
                note = event['value']
                print('  NOTE ' + json.dumps({key: value for key, value in note.items() if key != 'content'}, default=str)[:900])
                if show:
                    print('    | ' + (note.get('content') or '').replace('\n', '\n    | '))
            elif kind == ev.CUSTOM and event.get('name') == ev.SUMMARY:
                totals['summaries'] += 1
        whole = self.engine.get_task({'id': task['id']})
        words = ' '.join(part.get('text', '') for artifact in whole.get('artifacts') or [] for part in artifact.get('parts', []) if isinstance(part, dict)).strip() or said
        print(f'  ANSWER: {words[:900]}')
        return note, words

    def judge(self, task, words):
        """What came out, told from the folder and the store."""
        right = {'ended': task['status']['state'] == rec.COMPLETED}
        there = {each['number']: each for each in self.db.project_tasks.tasks(self.plan)}
        mine = [BEFORE, TASK] if self.case in ('next', 'after', 'pass') else [TASK]
        files = sorted(os.listdir(self.folder))
        right['only its files'] = files == sorted(f'part-{number}.ini' for number in mine)
        right['plan unchanged'] = (self.db.project_plans.version(self.plan) or {}).get('version') == 1
        right['no other task'] = all(each['status'] == 'pending' for number, each in there.items() if number not in mine) and (len(there) == PARTS or self.case == 'review')
        lines = expected(TASK, self.case)
        try:
            with open(self.path(TASK), encoding='utf-8') as stream:
                found = [line.rstrip() for line in stream.read().splitlines() if line.strip()]
        except OSError:
            found = []
        if self.case == 'review':
            lines[1] = f'limit = {limit(TASK) + 100}'
            right['file unchanged'] = found == lines
            right['found the fault'] = str(limit(TASK)) in re.sub(r'(?<=\d)[,.\u202f ](?=\d{3}\b)', '', words)
            right['said no other'] = there[TASK]['status'] == 'done'
        else:
            right['the file'] = found == lines
            right['marked done'] = there[TASK]['status'] == 'done'
            if found != lines:
                print(f'  FILE {found} in place of {lines}')
        return right


def main(argv):
    if len(argv) < 4 or argv[1] not in ('automatic', 'whole', 'sections', 'list'):
        raise SystemExit(__doc__)
    (case, _dash, thousands), way, word, model = argv[0].partition('-'), argv[1], argv[2], argv[3]
    rest, then, context, turns, show = argv[4:], None, None, 16, False
    while rest:
        flag = rest.pop(0)
        if flag == '--context':
            context = int(rest.pop(0))
        elif flag == '--turns':
            turns = int(rest.pop(0))
        elif flag == '--then':
            then = (rest.pop(0), rest.pop(0), int(rest.pop(0)))
        elif flag == '--show':
            show = True
        else:
            raise SystemExit(__doc__)
    check = NoteCheck(os.environ['HOME'])
    try:
        if context:
            check.engine.set_model_settings({'hostId': base.ID_OF[word], 'model': model, 'contextSize': context})
        check.db.settings.set('limits.max_turns', turns)
        check.db.settings.set('limits.max_tool_calls', 40)
        check.setup(case, int(thousands), way)
        print(f'SETUP {argv[0]} {way} {word} {model} context={context} document={len(check.text.encode())} bytes')
        check.first = None
        if case in ('next', 'after', 'pass'):
            first = 'First read the whole document of the plan with project_plans, in one call with "whole": true. Then: ' if case == 'after' else ''  # so that there is something to summarise
            before = check.go(BEFORE, word, model, first + DO)
            check.read(before, show)
            if case == 'after':
                print('COMPACTED', check.compact(word, model))
            elif case == 'pass':
                word, model, context = then
                check.engine.set_model_settings({'hostId': base.ID_OF[word], 'model': model, 'contextSize': context})
            check.totals = {**{key: 0 for key in check.totals}, 'first': None}
            check.first = None
        started = time.monotonic()
        task = check.go(TASK, word, model, LOOK if case == 'review' else DO, 'review' if case == 'review' else 'task')
        seconds = time.monotonic() - started
        note, words = check.read(task, show)
        right = check.judge(task, words)
        totals = {**check.totals, 'first': check.first}
        print('RESULT ' + json.dumps({'case': argv[0], 'way': way, 'model': model, 'context': context, 'right': all(right.values()),
                                      'wrong': [key for key, value in right.items() if not value], 'seconds': round(seconds), **totals,
                                      'note': {key: note.get(key) for key in ('sentAs', 'short', 'rows', 'tokens', 'sections', 'named', 'left') if key in note}}, default=str))
        return 0
    finally:
        check.stop()


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
