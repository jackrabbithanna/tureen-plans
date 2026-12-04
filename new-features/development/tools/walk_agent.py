"""One agent run as a story (the "Stop and look" walk after WP-104): a daemon in a temporary folder, the scripted
host of the agent tests, the kit's tools switched on, a window's client over the socket. It prints each step; every
step is also asserted. It calls no model and needs no display. Not in git.

Run from the repository root (the sandbox cannot see /tmp):

    D=$PWD/docs/new-features/development/tools
    flatpak build --filesystem=$D _flatpak sh -c 'meson compile -C _build >/dev/null &&
      PYTHONDONTWRITEBYTECODE=1 timeout 300 dbus-run-session -- python3 '"$D"'/walk_agent.py "$PWD"'
"""
import gettext
import json
import os
import sys
import tempfile
import threading
import unittest

root = sys.argv[1]
sys.path.insert(0, root)
sys.path.insert(0, os.path.join(root, 'tests'))
_home = tempfile.TemporaryDirectory(prefix='tureen-walk-')
for name in ('HOME', 'XDG_DATA_HOME', 'XDG_CONFIG_HOME', 'XDG_CACHE_HOME', 'XDG_STATE_HOME'):
    os.environ[name] = _home.name
os.environ['GSETTINGS_BACKEND'] = 'memory'
gettext.install('tureen')

import engine_modes  # noqa: E402
from engine_kind import WAIT  # noqa: E402
from src.agent import presets, stuck  # noqa: E402
from src.agent.loop import send_params  # noqa: E402
from src.engine import events as ev  # noqa: E402
from src.engine import records as rec  # noqa: E402
from test_agent_loop import TARGET, TURNS  # noqa: E402
from test_agent_stuck import StuckCase, calling, gated  # noqa: E402
from test_chat_run import answering, bare, call, done, piece  # noqa: E402

TWO = ['kit_read', 'kit_network']
MORE = ['kit_read', 'kit_network', 'kit_wait', 'kit_raise']


# The story goes to the real standard output; the application's own prints (the database's migrations) are dropped,
# and its log (the executor logs kit_raise's traceback) stays on standard error.
OUT = sys.stdout
sys.stdout = open(os.devnull, 'w')


def say(title):
    print(f'\n=== {title}', file=OUT, flush=True)


def show(label, value):
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, sort_keys=True)
    print(f'    {label}: {text}', file=OUT, flush=True)


class Walk(engine_modes.OverSocket, StuckCase):
    def listed(self, **params):
        return [tool['name'] for tool in self.engine.list_tools(params)['tools']]

    def question(self, task_id):
        task = self.task(task_id)
        item = self.asked(task_id)
        show('state', task['status']['state'])
        says = ''.join(p.get('text', '') for p in task['status']['message']['parts'])
        show('reason', item['reason'])
        show('question', item.get('message') if item.get('message') == says else
             f"{item.get('message')!r}; the task's status says {says!r}")
        show('options', [f"{o['optionId']} = {o['name']}" for o in self.ours(item).get('options') or ()])
        show('facts kept', {k: v for k, v in self.ours(item).items() if k != 'options'})
        return item

    def results(self, task_id):
        starts = self.starts(task_id)
        for event in self.stored_of(task_id, ev.TOOL_CALL_RESULT):
            figures = self.ours(event)
            show(f"result {starts[event['toolCallId']]['toolCallName']}",
                 {k: figures[k] for k in ('ending', 'code', 'allowedBy') if figures.get(k) is not None}
                 | {'reads': event['content'][:70]})

    def ending(self, task_id):
        task = self.task(task_id)
        closing = self.closing(task_id)
        show('state', task['status']['state'])
        show('steps', ' '.join(f"{'+' if k == ev.STEP_STARTED else '-'}{n}" for k, n in self.steps(task_id)))
        self.results(task_id)
        figures = {k: v for k, v in self.ours(closing).items()
                   if k in ('limit', 'stuck', 'note', 'unanswered', 'asked')}
        show('closing', {'type': closing['type'], **figures, **({'message': closing['message']}
                                                                if closing['type'] == ev.RUN_ERROR else {})})
        if closing['type'] == ev.RUN_FINISHED and task['status']['state'] == rec.COMPLETED:
            show('answer', ''.join(p.get('text', '') for p in self.answer_text(task_id)))
        return figures

    def request(self, index=-1, label='request', last=None):
        messages = self.calls[index]['messages']
        number = index % len(self.calls) + 1
        show(f'{label} (request {number} of the daemon)', f'{len(messages)} messages'
             + (f', the last {last}:' if last else ':'))
        for message in messages[-last if last else 0:]:
            content = message.get('content') or ''
            extra = f" calls={[c['function']['name'] for c in message['tool_calls']]}" if message.get('tool_calls') else ''
            print(f"      {message['role']:9} {content[:80]!r}{extra}", file=OUT, flush=True)

    def test_walk(self):
        say('1. tools/list by preset conductor, then by a session with two tools switched on')
        by_preset = self.listed(preset=presets.CONDUCTOR)
        show('preset conductor', f'{len(by_preset)} tools: {", ".join(by_preset)}')
        self.assertIn('fetch_url', by_preset)
        self.assertIn('kit_network', by_preset)
        first = self.run_agent([piece('Hello.'), done()], prompt='Say hello.')
        session = first['contextId']
        self.engine.update_session({'contextId': session, 'settings': {'request': {
            'kind': 'agent', 'preset': presets.CONDUCTOR, 'tools': TWO}}})
        show('session', self.listed(contextId=session))
        self.assertEqual(self.listed(contextId=session), TWO)

        say('2. a run from the window: a read call and a network call in one reply')
        task = self.run_agent([piece('Reading and fetching.', calls=[call('kit_read', key='a'),
                                                                      call('kit_network', url='https://example.org/a')]),
                               done()], prompt='Read a and fetch a page.', context_id=session)
        run = task['id']
        kept = self.db.runs.get_run(run)['request']
        show('kept in the record', {k: kept.get(k) for k in ('profile', 'preset', 'tools')})
        self.assertEqual((kept['profile'], kept['tools']), ('agent', TWO))
        self.assertEqual(self.offered_names(), TWO)
        show('kit_read ran', self.kit['kit_read'].calls)
        item = self.question(run)
        self.assertEqual(task['status']['state'], rec.AUTH_REQUIRED)
        self.assertEqual(self.kit['kit_read'].calls, [{'key': 'a'}])
        self.assertEqual(self.kit['kit_network'].calls, [])

        say('3. the daemon restarts while it waits; answer allow_run; the same tool again is not asked')
        self.restart()
        again = self.question(run)
        self.assertEqual(again['id'], item['id'])
        self.script += [answering(piece(calls=[call('kit_network', url='https://example.org/b')]), done()),
                        answering(piece('Read one, fetched two.'), done())]
        show('answered', 'allow_run')
        task = self.respond(run, 'allow_run')
        self.assertEqual(task['status']['state'], rec.COMPLETED)
        self.ending(run)
        self.request(-2, 'the request after the answer')
        self.assertEqual([c['url'] for c in self.kit['kit_network'].calls],
                         ['https://example.org/a', 'https://example.org/b'])
        self.assertEqual(len(self.stored_of(run, ev.RUN_STARTED)), 2)
        names = [n for k, n in self.steps(run) if k == ev.STEP_STARTED]
        self.assertEqual(names, ['turn 1', 'turn 1', 'turn 2', 'turn 3'])  # turn 1 reopened in the second stretch
        # One question in the whole run: the second network call ran unasked, completing the run in that stretch.
        asked = [e for e in self.stored_of(run, ev.RUN_FINISHED) if (e.get('outcome') or {}).get('interrupts')]
        self.assertEqual(len(asked), 1)

        say('4. a steering message while a tool is held: it is in the next request')
        self.engine.update_session({'contextId': session, 'settings': {'request': {
            'kind': 'agent', 'preset': presets.CONDUCTOR, 'tools': MORE}}})
        held = self.kit['kit_wait']
        self.script += [answering(*calling(bare('kit_wait'), text='Waiting.')),
                        answering(piece('Waited, and read b too.'), done())]
        steered = self.sent(send_params('Wait, then answer.', TARGET, context_id=session))['id']
        self.assertTrue(held.reached.wait(WAIT))
        show('tool held', 'kit_wait; sending "Read b as well."')
        self.steer(steered, 'Read b as well.')
        held.release()
        self.reach(steered, *rec.TERMINAL)
        self.ending(steered)
        self.request(-1, 'the request after the steer', last=4)
        self.assertEqual(self.calls[-1]['messages'][-1], {'role': 'user', 'content': 'Read b as well.'})

        say('5. pause during a request, the paused interrupt, Continue')
        entered, go = threading.Event(), threading.Event()
        self.script += [gated(entered, go, *calling(call('kit_read', key='p'))),
                        answering(piece('Carried on.'), done())]
        paused = self.sent(send_params('Read p.', TARGET, context_id=session))['id']
        self.assertTrue(entered.wait(WAIT))
        show('runs/pause', self.engine.pause({'taskId': paused}))
        go.set()
        self.reach(paused, rec.INPUT_REQUIRED)
        item = self.question(paused)
        self.assertEqual(item['reason'], ev.PAUSED)
        show('answered', 'resolved (Continue)')
        task = self.carry_on(paused)
        self.assertEqual(task['status']['state'], rec.COMPLETED)
        self.ending(paused)

        say('6. limits.max_turns 2 for the agent profile: raise once, finish at the second')
        self.db.settings.set(TURNS, 2, profile='agent')
        # The first reply says something and the rest only call: the run's answer is the last that said something.
        self.script += [answering(*calling(call('kit_read', key=k), text='Reading c first.' if k == 'c' else ''))
                        for k in 'cdef']
        limited = self.sent(send_params('Read c to f.', TARGET, context_id=session))['id']
        self.reach(limited, rec.INPUT_REQUIRED)
        self.question(limited)
        show('answered', 'limit_raise')
        task = self.respond(limited, 'limit_raise')
        self.assertEqual(task['status']['state'], rec.INPUT_REQUIRED)
        item = self.question(limited)
        self.assertEqual(self.ours(item)['limit']['raised'], 2)  # counted in turns
        self.assertEqual(item['message'], 'This run has reached its limit of turns: 4. Allow 2 more?')
        show('answered', 'limit_finish')
        self.respond(limited, 'limit_finish')
        figures = self.ending(limited)
        self.assertEqual(figures['limit'], {'key': TURNS, 'value': 2})
        self.assertEqual(self.answer_text(limited), [rec.text_part('Reading c first.')])
        self.db.settings.clear(TURNS, profile='agent')

        say('7. a run that repeats one failing call: the warning at the third, stuck at the fourth')
        self.script += [answering(*calling(bare('kit_raise'), text=f'Trying {n}.')) for n in range(1, 5)]
        before = len(self.calls)
        looping = self.sent(send_params('Raise it.', TARGET, context_id=session))['id']
        self.reach(looping, *rec.TERMINAL)
        warned = [stuck.WARNING in json.dumps(c['messages']) for c in self.calls[before:]]
        show('warned in requests 1-4', warned)
        show('request 4 ends with', self.calls[-1]['messages'][-1])
        figures = self.ending(looping)
        self.assertEqual(warned, [False, False, False, True])
        self.assertEqual(figures['stuck'], 'repeated_error')

        say('8. a switched-off tool called anyway (kit_write is not in the session set)')
        self.script += [answering(*calling(call('kit_write', key='a', lines=['x']))),
                        answering(piece('It is switched off.'), done())]
        off = self.sent(send_params('Write a.', TARGET, context_id=session))['id']
        self.reach(off, *rec.TERMINAL)
        self.ending(off)
        self.request(-1, 'the request after the refusal', last=2)
        sent = self.calls[-1]['messages']
        show("step 7's run, carried in it", {'the warning': sum(m.get('content') == stuck.WARNING for m in sent),
                                       'kit_raise results': sum('kit_raise failed' in (m.get('content') or '')
                                                                for m in sent)})
        self.assertEqual(self.ended(off), [('kit_write', 'refused', 'switched_off')])
        self.assertEqual(self.kit['kit_write'].calls, [])

        say('9. a run from a command client (profile cli): the network call has nobody to ask')
        self.script += [answering(*calling(call('kit_network', url='https://example.org/c'))),
                        answering(piece('Could not fetch it.'), done())]
        cli = self.sent(send_params('Fetch c.', TARGET), 'cli')
        cli_id = cli['id']
        self.reach(cli_id, *rec.TERMINAL, *rec.WAITING)
        kept = self.db.runs.get_run(cli_id)['request']
        show('kept in the record', {'profile': kept['profile'], 'keys': sorted(kept)})
        self.ending(cli_id)
        self.assertEqual(kept['profile'], 'cli')
        self.assertEqual(self.ended(cli_id)[0][1:], ('refused', 'nobody'))

        say('10. sessions/list')
        listed = {}
        for label, params in (('kinds=[agent]', {'kinds': ['agent']}),
                              ('kinds=[agent] origin=window', {'kinds': ['agent'], 'origin': 'window'}),
                              ('origin=cli', {'origin': 'cli'})):
            rows = self.engine.list_sessions(params)['sessions']
            listed[label] = [r['contextId'] for r in rows]
            show(label, [f"{r['title']!r} kind={r['kind']} origin={r['origin']}" for r in rows])
        # With no origin, sessions/list keeps its earlier meaning: every origin (engine-protocol.md, WP-88).
        self.assertEqual(listed['kinds=[agent]'], [cli['contextId'], session])
        self.assertEqual(listed['kinds=[agent] origin=window'], [session])
        self.assertEqual(listed['origin=cli'], [cli['contextId']])
        show('the window overview (agent)', [s['name'] + ':' + str(len(s['items'])) for s in self.engine.sessions_overview(
            {'kinds': ['agent'], 'modes': ['agent']})['sections']])

    def offered_names(self):
        return [tool['function']['name'] for tool in self.calls[-1].get('tools') or []]


if __name__ == '__main__':
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(Walk)
    result = unittest.TextTestRunner(stream=OUT, verbosity=0).run(suite)
    _home.cleanup()
    sys.exit(not result.wasSuccessful())
