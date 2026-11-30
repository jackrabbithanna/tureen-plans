"""WP-58: one chat turn measured at the client, over the socket or in process: the same calls (`send`,
`events/subscribe`, `tasks/get`, a tool result sent back) on an `EngineClient` or on the `Engine` itself.

A turn's script is in its prompt (`scripted.py`). What is kept for a turn: the time of the send, of the first
reasoning or text piece delivered, of the last text piece, of the subscription's close; tokens delivered (one
space a token) and events; the provider's first and last piece (marks of the process the provider runs in);
CPU time of the daemon and of this process over the turn.
"""
import os
import threading
import time

import common as c

WEATHER = {'type': 'function', 'function': {
    'name': 'get_weather', 'description': 'The weather in a city.',
    'parameters': {'type': 'object', 'properties': {'city': {'type': 'string'}}, 'required': ['city']}}}
WAIT = 240.0


def settings(engine, tools=False):
    from src.records import ModelTarget, RequestSettings, WireOptions
    host = engine.list_hosts()['hosts'][0]
    return RequestSettings(ModelTarget(host['id'], None, 'test'), wire=WireOptions(tools=[WEATHER] if tools else None))


class Follow:
    """A subscription's deliveries, each `(time, type, tokens)`, and when it closed."""

    def __init__(self, engine, task_id, after=0):
        self.items, self.closed_at, self.reason = [], None, None
        self.done = threading.Event()
        self.paused = threading.Event()
        self.pending = None
        self.subscribed_at = c.now()
        self.subscription = engine.subscribe_events({'taskId': task_id, 'lastSeenSequence': after},
                                                    self.deliver, self.closed)

    def deliver(self, item):
        event = item.get('event', {}) if isinstance(item, dict) else {}
        kind = event.get('type')
        delta = event.get('delta') if isinstance(event.get('delta'), str) else ''
        self.items.append((c.now(), kind, delta.count(' ')))
        outcome = event.get('outcome')
        if kind == 'RUN_FINISHED' and isinstance(outcome, dict) and outcome.get('pendingToolCallIds'):
            self.pending = list(outcome['pendingToolCallIds'])
            self.paused.set()

    def closed(self, record):
        self.closed_at = c.now()
        self.reason = record.get('reason') if isinstance(record, dict) else record
        self.done.set()

    def times(self, *kinds):
        return [t for t, kind, _n in self.items if kind in kinds]

    def tokens(self, kind):
        return sum(n for _t, k, n in self.items if k == kind)


TEXT, REASONING = 'TEXT_MESSAGE_CONTENT', 'REASONING_MESSAGE_CONTENT'


def turn(engine, settings_, spec, session=None, daemon_pid=None, marks=None, join_at=None, joiner=None):
    """Run one turn; its figures. `marks()` gives the provider's marks so far. `join_at` seconds after the send,
    `joiner()` makes a second engine (a new connection) that subscribes to the run from its start."""
    from src import chat_run
    from src.engine import records as rec
    prompt = 'Measure this.\nWP58 ' + ' '.join(f'{key}={value}' for key, value in spec.items())
    cpu_daemon = c.cpu(daemon_pid) if daemon_pid else None
    cpu_self = c.cpu(os.getpid())
    began = c.now()
    task = engine.send(chat_run.send_params(settings_, prompt, (), session))
    sent = c.now()
    follow = Follow(engine, task['id'])
    joined = None
    answered = None
    if spec.get('tools'):
        if not follow.paused.wait(WAIT):
            raise AssertionError('the tool call never came')
        state = engine.get_task({'id': task['id'], 'historyLength': 0})
        answered = c.now()
        engine.send(chat_run.tool_results_params(task['id'], [(follow.pending[0], 'Sunny, 21 degrees')],
                                                 state['generation']))
    if join_at is not None:
        wait = began + join_at - c.now()
        if wait > 0:
            time.sleep(wait)
        other = joiner()
        joined_at = c.now()
        joined = (other, Follow(other, task['id']), joined_at)
    if not follow.done.wait(WAIT):
        raise AssertionError('the turn did not end')
    ended = c.now()
    state = engine.get_task({'id': task['id'], 'historyLength': 0})['status']['state']
    result = {'spec': spec, 'state': state, 'task': task['id'], 'session': task['contextId'],
              'send_s': sent - began, 'reason': follow.reason, 'events': len(follow.items),
              'text_tokens': follow.tokens(TEXT), 'reasoning_tokens': follow.tokens(REASONING),
              'closed_s': (follow.closed_at or ended) - began,
              'cpu_self_s': c.cpu(os.getpid()) - cpu_self,
              'cpu_daemon_s': c.cpu(daemon_pid) - cpu_daemon if daemon_pid else None}
    firsts = follow.times(TEXT, REASONING)
    texts = follow.times(TEXT)
    if firsts:
        result['first_piece_s'] = firsts[0] - began
    if texts:
        result['first_text_s'], result['last_text_s'] = texts[0] - began, texts[-1] - began
        if len(texts) > 1 and texts[-1] > texts[0]:
            result['delivered_tok_s'] = (follow.tokens(TEXT) - _first_tokens(follow)) / (texts[-1] - texts[0])
    if answered is not None:
        result['answered_s'] = answered - began
        after = [t for t in texts if t > answered]
        result['text_after_answer_s'] = after[0] - answered if after else None
    if marks is not None:
        found = [line for line in marks() if began <= line['t'] <= ended + 1]
        first = [line['t'] for line in found if line['what'] == 'produce_first']
        last = [line for line in found if line['what'] == 'produce_last']
        if first:
            result['produce_first_s'] = first[0] - began
        if last:
            result['produce_last_s'] = last[-1]['t'] - began
            stretch = [line['t'] for line in found if line['what'] == 'produce_first'][-1]
            if last[-1]['t'] > stretch:
                result['produced_tok_s'] = last[-1]['n'] / (last[-1]['t'] - stretch)
    if joined is not None:
        other, second, joined_at = joined
        if not second.done.wait(WAIT):
            raise AssertionError('the joiner did not end')
        result['join'] = {'at_s': joined_at - began, 'subscribed_s': second.subscribed_at - began,
                          'first_item_after_join_s': second.items[0][0] - joined_at if second.items else None,
                          'first_text_after_join_s': next((t - joined_at for t, k, _n in second.items
                                                           if k == TEXT), None),
                          'text_tokens': second.tokens(TEXT), 'events': len(second.items),
                          'last_text_s': second.times(TEXT)[-1] - began if second.times(TEXT) else None,
                          'reason': second.reason}
        close = getattr(other, 'close', None)
        if close is not None and other is not engine:
            close()
    assert state in rec.TERMINAL, state
    return result


def _first_tokens(follow):
    for _t, kind, n in follow.items:
        if kind == TEXT:
            return n
    return 0


def replay(engine, task_id):
    """Subscribe to a finished run from its start and read it to its close: (seconds, items, text tokens)."""
    began = c.now()
    follow = Follow(engine, task_id)
    if not follow.done.wait(WAIT):
        raise AssertionError('the replay did not end')
    return {'replay_s': follow.closed_at - began, 'events': len(follow.items), 'text_tokens': follow.tokens(TEXT),
            'reason': follow.reason}
