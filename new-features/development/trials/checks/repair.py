"""The check of the third brief (`checks.py repair`): a stop is never lost, whenever it comes. It stands on the tests' own kit: a start that carries everything
(`WholeStartTests`) and an engine whose kind is a script. Where a later step moves the queue, `between` of that class moves with it."""
import threading
import unittest

import test_project_plan_comments as comments
from engine_kind import WAIT, Gate, safe_point, until
from src.engine import engine as engine_module
from src.engine import events as ev
from src.engine import records as rec
from test_engine import finishing, in_thread, joined


class Repair(comments.WholeStartTests):
    def over(self, run, work):
        """The run is cancelled, once, and stays so, and did no work."""
        until(lambda: self.db.runs.get_run(run)['state'] in rec.TERMINAL, WAIT)
        until(lambda: self.engine_inside().idle, WAIT)
        events = [row['event'] for row in self.db.runs.read_events(run)]
        ends = [event for event in events if event['type'] in (ev.RUN_FINISHED, ev.RUN_ERROR)]
        states = [row['state'] for row in [self.db.runs.get_run(run)]]
        self.assertEqual((states, work, [(event['type'], (event.get('outcome') or {}).get('type')) for event in ends]),
                         ([rec.CANCELED], [], [(ev.RUN_FINISHED, ev.cancelled()['type'])]))

    def stopped(self, run):
        return joined(*in_thread(self.engine.cancel_task, {'id': run}))

    def test_before_it_is_queued(self):
        for how in ('new', 'there', 'command'):
            with self.subTest(how=how):
                work, answers = [], []
                send, context_id, carried, pictures = self.start_of(how, [lambda _context: work.append('work'), finishing])  # noqa: B023
                with self.between(lambda run: answers.append(self.stopped(run))):  # noqa: B023
                    run = send()['id']
                self.over(run, work)
                self.assertEqual([each['status']['state'] for each in answers], [rec.CANCELED])  # as it is answered, it is so
                self.check_over(how, self.runtime, run, rec.CANCELED, context_id, carried, pictures, None)
                self.call('change_plan_comments', {'id': self.one, 'remove': [carried['id']]})

    def test_in_the_queue(self):
        """Every worker is busy, so that the run waits for one."""
        gates, held = [Gate() for _each in range(engine_module.MAX_RUNNING)], []
        for number, gate in enumerate(gates):
            self.kinds['agent'].script(f'busy{number}', [[gate, finishing]])
            self.db.runs.create_session(f'busy{number}', 'agent', 'Busy')
            held.append(self.engine.send(rec.send_params(comments.user('Go', f'busy{number}'), comments.RECORD))['id'])
        for gate in gates:
            gate.wait_reached()
        work = []
        send, context_id, carried, pictures = self.start_of('there', [lambda _context: work.append('work'), finishing])
        run = send()['id']
        self.assertEqual(self.stopped(run)['status']['state'], rec.CANCELED)
        for gate in gates:
            gate.open()
        for each in held:
            until(lambda each=each: self.db.runs.get_run(each)['state'] == rec.COMPLETED, WAIT)
        self.over(run, work)
        self.check_over('there', self.runtime, run, rec.CANCELED, context_id, carried, pictures, None)

    def test_as_it_begins(self):
        work, gate = [], Gate()
        send, *_rest = self.start_of('there', [gate, safe_point, lambda _context: work.append('work'), finishing])
        run = send()['id']
        gate.wait_reached()
        thread, outcome = in_thread(self.engine.cancel_task, {'id': run})
        until(lambda: self.engine_inside()._runs[run].stop.is_set() if run in self.engine_inside()._runs else True, WAIT)
        gate.open()
        self.assertEqual(joined(thread, outcome)['status']['state'], rec.CANCELED)
        self.over(run, work)

    def test_as_soon_as_it_is_there(self):
        """With no hook: two threads, twenty times. A stop that is answered as taken is kept."""
        for number in range(20):
            work, context_id = [], f'race{number}'
            self.db.runs.create_session(context_id, 'agent', 'Race')
            self.kinds['agent'].script(context_id, [[safe_point, lambda _context: work.append('work'), finishing]])  # noqa: B023
            thread, outcome = in_thread(self.engine.send, rec.send_params(comments.user('Go', context_id), comments.RECORD))
            row = until(lambda: self.db.runs.list_runs(context_id)[0], WAIT)[0]  # noqa: B023
            try:
                answered = self.engine.cancel_task({'id': row['id']})['status']['state']
            except comments.EngineError:
                answered = None  # it had ended first
            joined(thread, outcome)
            until(lambda: self.db.runs.get_run(row['id'])['state'] in rec.TERMINAL, WAIT)  # noqa: B023
            with self.subTest(number=number):
                self.assertIn(answered, (rec.CANCELED, None))
                self.assertEqual(self.db.runs.get_run(row['id'])['state'], rec.CANCELED if answered else rec.COMPLETED)

    def test_one_nobody_stops(self):
        for how in ('new', 'there', 'command'):
            with self.subTest(how=how):
                work = []
                send, *_rest = self.start_of(how, [lambda _context: work.append('work'), finishing])  # noqa: B023
                run = send()['id']
                until(lambda: self.db.runs.get_run(run)['state'] == rec.COMPLETED, WAIT)  # noqa: B023
                self.assertEqual(work, ['work'])


def main():
    """Every test of this class alone, and how many faults there were."""
    names = [name for name in vars(Repair) if name.startswith('test_')]
    made = unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(Repair(name) for name in names))
    assert threading.active_count()
    return len(made.failures) + len(made.errors), made.testsRun
