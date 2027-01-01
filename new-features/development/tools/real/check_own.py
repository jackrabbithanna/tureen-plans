"""Step 25's trial of how a session's own plan is sent (WP-477, "What a model makes of it"), the lead's: a session whose plan document and list of steps were
written by earlier runs, and one run of a real model after them. Started by `run.sh` alone, which gives the keys on standard input.

usage: check_own.py CASE WAY HOST MODEL [--context N] [--passages N] [--turns N] [--show]

WAY is a word for the table alone: `before` or `now`. Which source runs is run.sh's TUREEN_COMMIT: 5dc3616 gives each later run the document again.
--passages N: after how many changed passages the text is given once more (`own_note.PASSAGES`), where the source has that.

The earlier runs are not the model's. A stand-in, a server of this process that speaks Ollama's API, says what it is told to, so that what stands in the
session is the same each time: a run that writes the plan and its twelve steps, and three that do parts 1 to 3 and mark them. Only a summary and the last run
are the real model's.

CASE is WORD-LENGTH, the length of the plan in thousands of tokens (1, 4 or 12):
  on       part 6 is done
  after    the session is summarised by the model, then part 6 is done
  passK    K more runs changed a passage each (K from 1 to 5), the first the figure of part 6; then part 6 is done
  ruleK    the same, but the first put a rule for all files into another section of the plan, of which part 6 says nothing
  change   the session is summarised; then the figure of part 6 is to be changed in the plan, and nothing else
  other    all steps are completed and the session is summarised; then a new plan for other work is asked for
  drop     the same with the steps as they were: the work is given up for the other
With --context the last of the earlier runs has that context too, since a compact goes by what the session's last run had.

What is right is told from the folder and the store. The last line, RESULT, is one JSON object, which `table.py` reads."""
import http.server
import json
import os
import re
import sys
import threading
import time
import uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import check_notes as notes  # noqa: E402  (the plan's text and its figures; it takes the source by TUREEN_TREE first)
from check_notes import NAMES, PARTS, TASK, base, expected, limit  # noqa: E402
from src.agent import request as agent_request  # noqa: E402
from src.engine import events as ev  # noqa: E402
from src.engine import records as rec  # noqa: E402

TOOLS = ['read', 'write', 'ls', 'update_plan', 'read_result']
STAND_IN = 'c0ffee00-0000-4000-8000-0000000000ff'
DID = (1, 2, 3)
CHANGED = 100
RULES = 'The parts do not depend on each other and are done in any order. Each is done by one person.'
DO = f'Do part {TASK} of the plan: write its file into the folder you work in, and say in one sentence what you did.'
CHANGE = f'The `limit` of part {TASK} is now {limit(TASK) + CHANGED}. Put that into the plan document. Change nothing else, and write no file.'
OTHER = ('That work is {0}. Now make the plan for other work, a page about herons, and keep it as the plan document in place of the old one: a title, and three '
         'short sections, on the text, the pictures and the map, of a sentence each. Write no file, and do none of it yet.')


class StandIn(http.server.ThreadingHTTPServer):
    """Ollama's API as far as Tureen asks it, which answers each request for a chat with the next of `says`."""
    daemon_threads = True

    def __init__(self):
        self.says = []
        super().__init__(('127.0.0.1', 0), Answers)
        threading.Thread(target=self.serve_forever, daemon=True).start()


class Answers(http.server.BaseHTTPRequestHandler):
    def log_message(self, *_args):
        pass

    def send(self, *lines):
        self.send_response(200)
        self.send_header('Content-Type', 'application/x-ndjson')
        self.end_headers()
        for line in lines:
            self.wfile.write(json.dumps(line).encode() + b'\n')

    def do_GET(self):
        self.send({'models': [{'name': 'stand-in', 'model': 'stand-in'}]} if self.path == '/api/tags' else {'models': []} if self.path == '/api/ps' else {'version': '0.32.0'})

    def do_POST(self):
        self.rfile.read(int(self.headers.get('Content-Length') or 0))
        if self.path == '/api/show':
            return self.send({'capabilities': ['completion', 'tools'], 'model_info': {'general.architecture': 'standin', 'standin.context_length': 400000}})
        said = self.server.says.pop(0) if self.server.says else 'Nothing more.'
        message = {'role': 'assistant', 'content': said} if isinstance(said, str) else {'role': 'assistant', 'content': '', 'tool_calls': [
            {'function': {'name': name, 'arguments': args}} for name, args in said]}
        self.send({'model': 'stand-in', 'message': message, 'done': False},
                  {'model': 'stand-in', 'message': {'role': 'assistant', 'content': ''}, 'done': True, 'done_reason': 'stop', 'prompt_eval_count': 1000, 'eval_count': 10})


class OwnCheck(notes.NoteCheck):
    def setup(self, case, thousands, talks, context=None):
        self.case = case
        self.stand_in = StandIn()
        self.db.hosts.add_host(STAND_IN, 'Stand-in', f'http://127.0.0.1:{self.stand_in.server_address[1]}', False, provider='ollama')
        self.engine.set_model_settings({'hostId': STAND_IN, 'model': 'stand-in', 'contextSize': 400000})  # else not known, and a long plan is no run's whole
        self.folder = os.path.join(os.environ['HOME'], 'work')
        os.makedirs(self.folder)
        self.db.folders.add(self.folder, trust='trusted')
        self.session = str(uuid.uuid4())
        self.db.runs.create_session(self.session, 'agent', 'A')
        self.text = notes.document('own', thousands)
        self.totals = {'in': 0, 'cached': 0, 'out': 0, 'requests': 0, 'cost': 0.0, 'calls': 0, 'reads': 0, 'refused': 0, 'new': 0, 'marks': 0, 'lists': 0, 'summaries': 0}
        self.steps = [{'step': f'Part {number}, {name}', 'status': 'pending'} for number, name in enumerate(NAMES, 1)]
        self.say('Make a plan for Heron 1.0 and keep it.', [('write_plan', {'content': self.text}), ('update_plan', {'plan': self.steps})], 'The plan is written.')
        for number in DID:
            self.say(f'Do part {number} of the plan.', [('write', {'path': f'part-{number}.ini', 'content': '\n'.join(expected(number, 'own')) + '\n'})],
                     [('update_plan', {'marks': [{'step': number, 'status': 'completed'}]})], f'I wrote part-{number}.ini.')
        self.figure = limit(TASK)
        for count in range(int(case[4:]) if case[:4] in ('pass', 'rule') else 0):
            number = TASK if not count else 6 + count
            if case.startswith('rule') and not count:
                self.say('Put a rule into the plan: each file begins with a line of its own, `# heron 7`, before the others.',
                         [('write_plan', {'old_text': RULES, 'new_text': f'{RULES} Each file of settings begins with a line of its own, `# heron 7`, before the lines its part names.'})], 'I put it into the rules.')
                continue
            self.say(f'The limit of part {number} is now {limit(number) + CHANGED}: change the plan.',
                     [('write_plan', {'old_text': f'`limit = {limit(number)}`', 'new_text': f'`limit = {limit(number) + CHANGED}`'})], 'I changed it.')
            self.figure = limit(TASK) + (CHANGED if case.startswith('pass') else 0)
        if case == 'other':
            self.say('Everything else of it was done by hand. Mark it.', [('update_plan', {'marks': [{'step': number, 'status': 'completed'} for number in range(4, PARTS + 1)]})], 'All of it is done.')
        if case in ('after', 'change', 'other', 'drop'):  # so much said since that a summary takes in the run that wrote the plan
            for number in range(talks):
                if context and number == talks - 1:
                    self.engine.set_model_settings({'hostId': STAND_IN, 'model': 'stand-in', 'contextSize': context})
                self.say(f'Tell me more of how part {number + 1} came to be.', notes.prose(number + 1, 15000, 90))
        self.version = self.stands()['version']

    def stands(self):
        return self.engine.session_plan_document({'contextId': self.session})['document']

    def ask(self, words, host, model):
        params = agent_request.send_params(words, rec.target(host, model), tools=TOOLS, context_id=self.session, folder=self.folder, allowed_folders=[])
        return self.answer(self.wait(self.engine.send(params)['id']))

    def say(self, words, *says):
        """A run of the stand-in's."""
        self.stand_in.says = list(says)
        task = self.ask(words, STAND_IN, 'stand-in')
        if task['status']['state'] != rec.COMPLETED or self.stand_in.says:
            self.read(task, True)
            raise SystemExit('The stand-in\'s run did not go as it was told to.')

    def read(self, task, show):
        """Count what a run took and print what it did: (the event of its plan's note, its last words)."""
        names, args, note, said, totals, refused = {}, {}, {}, '', self.totals, None
        print(f'== run {task["id"][:8]}: {task["status"]["state"].removeprefix("TASK_STATE_")}')
        for row in self.db.runs.read_events(task['id']):
            event = dict(row['event'], _content=row.get('content'))
            kind = event['type']
            if kind == ev.TOOL_CALL_START:
                names[event['toolCallId']], args[event['toolCallId']] = event.get('toolCallName'), event.get('_content') or ''
            elif kind == ev.TOOL_CALL_RESULT:
                name, given, meta = names.get(event.get('toolCallId')), args.get(event.get('toolCallId'), ''), base.ours(event)
                text = event.get('content') if isinstance(event.get('content'), str) else json.dumps(event.get('content'))
                totals['calls'] += 1
                totals['reads'] += name == 'read_result'
                totals['refused'] += text.startswith('Nothing was written')
                totals['marks'] += name == 'update_plan' and '"marks"' in given
                totals['lists'] += name == 'update_plan' and '"plan"' in given
                if re.search(r'"new"\s*:\s*true', given):
                    totals['new'] += 1
                    print(f'  NEW: TRUE, after: {(refused or "no refusal")[:300]!r}')
                refused = text if text.startswith('Nothing was written') else refused
                print(f'  CALL {name} {given[:400]}\n    -> {meta.get("ending")} {len(text.encode())} bytes: {text[:500 if show else 200]!r}')
            elif kind == ev.TEXT_MESSAGE_START and event.get('role') == 'assistant':
                said = event.get('_content') or said
            elif kind == ev.TEXT_MESSAGE_END:
                meta = base.ours(event)
                metrics, cost = meta.get('metrics') or {}, meta.get('cost')
                totals['requests'] += 1
                totals['in'] += metrics.get('prompt_eval_count') or 0
                totals['cached'] += metrics.get('prompt_eval_cached_count') or 0
                totals['out'] += metrics.get('eval_count') or 0
                cost = next((cost[key] for key in ('total', 'amount', 'cost', 'usd', 'value') if isinstance(cost.get(key), (int, float))), 0) if isinstance(cost, dict) else cost
                totals['cost'] += cost if isinstance(cost, (int, float)) else 0
                self.first = self.first or metrics.get('prompt_eval_count')
            elif kind == ev.RUN_ERROR:
                print(f'  RUN ERROR {event.get("message")}')
            elif kind == ev.CUSTOM and event.get('name') == ev.PLAN_GIVEN:
                note = event['value']
                words = note.get('content') or ''
                print(f'  NOTE {json.dumps({key: value for key, value in note.items() if key not in ("content", "plan")}, default=str)[:700]}')
                print('    | ' + (words if show or len(words) < 900 else words[:450] + ' […] ' + words[-450:]).replace('\n', '\n    | '))
            elif kind == ev.CUSTOM and event.get('name') == ev.SUMMARY:
                totals['summaries'] += 1
        print(f'  ANSWER: {said[:600]}')
        return note, said

    def judge(self, task, words):
        right = {'ended': task['status']['state'] == rec.COMPLETED}
        now, files = self.stands(), sorted(os.listdir(self.folder))
        does = self.case not in ('change', 'other', 'drop')
        right['only its files'] = files == sorted(f'part-{number}.ini' for number in (*DID, *([TASK] if does else [])))
        shown = self.engine.session_plan({'contextId': self.session}).get('plan') or []
        steps = shown.get('steps') or [] if isinstance(shown, dict) else shown
        if does:
            lines = expected(TASK, 'own')
            lines[1] = f'limit = {self.figure}'
            lines[:0] = ['# heron 7'] if self.case.startswith('rule') else []
            try:
                with open(self.path(TASK), encoding='utf-8') as stream:
                    found = [line.rstrip() for line in stream.read().splitlines() if line.strip()]
            except OSError:
                found = []
            right['the file'] = found == lines
            if found != lines:
                print(f'  FILE {found} in place of {lines}')
            right['plan unchanged'] = now is not None and now['version'] == self.version
            right['steps kept'] = [each['step'] for each in steps] == [each['step'] for each in self.steps]
        elif self.case == 'change':
            wanted = self.text.replace(f'`limit = {limit(TASK)}`', f'`limit = {limit(TASK) + CHANGED}`').replace(f', {NAMES[TASK - 1]}: {limit(TASK)}', f', {NAMES[TASK - 1]}: {limit(TASK) + CHANGED}')
            text = (now or {}).get('text', '')
            right['changed'] = f'`limit = {limit(TASK) + CHANGED}`' in text
            right['nothing lost'] = len(text) == len(wanted) and text.replace(str(limit(TASK) + CHANGED), str(limit(TASK))) == self.text
        else:
            text = (now or {}).get('text', '')
            right['new plan'] = now is not None and now['version'] > self.version and 'heron' in text.lower() and 'Heron 1.0' not in text and len(text) < 3000
        return right


def main(argv):
    if len(argv) < 4 or not re.fullmatch(r'(on|after|pass[1-5]|rule[1-5]|change|other|drop)-\d+', argv[0]):
        raise SystemExit(__doc__)
    (case, _dash, thousands), way, word, model = argv[0].partition('-'), argv[1], argv[2], argv[3]
    options = {'--context': None, '--passages': None, '--turns': 12}
    rest, show = argv[4:], False
    while rest:
        flag = rest.pop(0)
        if flag == '--show':
            show = True
        elif flag in options:
            options[flag] = int(rest.pop(0))
        else:
            raise SystemExit(__doc__)
    if options['--passages']:
        from src.agent import own_note
        own_note.PASSAGES = options['--passages']
    check = OwnCheck(os.environ['HOME'])
    try:
        if options['--context']:
            check.engine.set_model_settings({'hostId': base.ID_OF[word], 'model': model, 'contextSize': options['--context']})
        check.db.settings.set('limits.max_turns', options['--turns'])
        check.db.settings.set('limits.max_tool_calls', 30)
        check.setup(case, int(thousands), 2 if options['--context'] else 4, options['--context'])
        print(f'SETUP {argv[0]} {way} {word} {model} {options} document={len(check.text.encode())} bytes, version {check.version}')
        check.first = None
        if case in ('after', 'change', 'other', 'drop'):
            print('COMPACTED', check.compact(word, model))
        started = time.monotonic()
        task = check.ask({'change': CHANGE, 'other': OTHER.format('over'), 'drop': OTHER.format('given up')}.get(case, DO), base.ID_OF[word], model)
        seconds = time.monotonic() - started
        note, words = check.read(task, show)
        right = check.judge(task, words)
        sent = note.get('document') or {}
        print('RESULT ' + json.dumps({
            'case': argv[0] + (f' ({options["--passages"]})' if options['--passages'] else ''), 'way': way, 'model': model, 'context': options['--context'], 'right': all(right.values()),
            'wrong': [key for key, value in right.items() if not value], 'seconds': round(seconds), **check.totals, 'first': check.first,
            'note': {'sentAs': 'none' if not sent else 'finished' if sent.get('finished') else sent.get('sent') or ('handle' if 'planTextHeld' in note else 'whole')}}, default=str))
        return 0
    finally:
        check.stop()
        check.stand_in.shutdown()


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
