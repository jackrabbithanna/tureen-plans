"""Step 5's second stop and look, the walk: an outside call asked about, by the client or on Tureen's card, answered,
and seen in the window's record, in both forms, through the real launcher (built from `src/tureen.in`, as
`tests/test_cli.py`'s `Launcher` builds it, over the source tree), with scripted clients on the bridge's pipes.

    flatpak build _flatpak python3 -B docs/new-features/experiments/stop5b/walk.py > …/walk.out

The first bridge starts `tests/daemon_child.py --app --kit` through the launcher's `@bindir@/tureen` (no `--bus`: the
daemon has no bus and so no notification service). "The window" is an engine connection of kind `window` over the
daemon's socket, as the tests attach one, not a GTK window: it sets the `mcp` profile's settings (`settings/set`),
finds a waiting run as the Activity window does (`ListTasks` by the waiting states, `sessions/get`, `getRun`,
`events/read`), answers with `SendMessage`, reads the record back and deletes a session. Every line a server writes is
checked against its revision's `schema.json` (`tests/mcp_schema.py`). Folders: `_build/stop5b/w`, removed at the end;
every process whose command line names it is waited for, and ended by its own PID if still there at the deadline.
Times printed are illustrations on one machine, not measurements."""
import json
import os
import queue
import shutil
import signal
import subprocess
import sys
import threading
import time
import uuid

ROOT = os.getcwd()
sys.path[:0] = [ROOT, os.path.join(ROOT, 'tests')]
import mcp_schema  # noqa: E402
from src import run_words  # noqa: E402
from src.engine import attach as attaching  # noqa: E402
from src.engine import events as ev  # noqa: E402
from src.engine import records as rec  # noqa: E402
from src.engine.client import EngineClient  # noqa: E402
from src.engine.connection import Connection, hello  # noqa: E402
from src.engine.errors import EngineError  # noqa: E402

BASE = os.path.join(ROOT, '_build', 'stop5b', 'w')
VERSION = '0.138-walk'
WAIT = 20.0
NETWORK = {'url': 'https://example.org'}
WRITE = {'key': 'k', 'lines': ['x']}
FAILED: list = []
T0 = time.monotonic()


def say(*items):
    print(*items, flush=True)


def stamp() -> str:
    return f'{(time.monotonic() - T0):7.3f}s'


def step(name, ok, detail=''):
    say(f'## {"PASS" if ok else "FAIL"}: {name}{" — " + detail if detail else ""}')
    if not ok:
        FAILED.append((name, detail))


def words(result):
    return ' | '.join(part.get('text', f'<{part.get("type")}>') for part in (result or {}).get('content', []))


def folders():
    shutil.rmtree(BASE, ignore_errors=True)
    os.makedirs(BASE)
    env = {key: value for key, value in os.environ.items()
           if key not in ('PYTHONPYCACHEPREFIX', 'TUREEN_DEBUG', 'PYTHONPATH', 'DBUS_SESSION_BUS_ADDRESS')}
    env['PYTHONDONTWRITEBYTECODE'] = '1'
    for key, short in (('HOME', 'h'), ('XDG_DATA_HOME', 'd'), ('XDG_CONFIG_HOME', 'c'), ('XDG_CACHE_HOME', 'k'),
                       ('XDG_STATE_HOME', 's'), ('XDG_RUNTIME_DIR', 'r'), ('TMPDIR', 't')):
        env[key] = os.path.join(BASE, short)
        os.makedirs(env[key], 0o700)
    if env.get('FLATPAK_ID'):
        os.makedirs(os.path.join(env['XDG_RUNTIME_DIR'], 'app', env['FLATPAK_ID']), 0o700)
    package = os.path.join(BASE, 'pkg')
    os.makedirs(package)
    os.symlink(os.path.join(ROOT, 'src'), os.path.join(package, 'tureen'))
    bindir = os.path.join(BASE, 'bin')
    os.makedirs(bindir)
    text = open(os.path.join(ROOT, 'src', 'tureen.in')).read()
    for key, value in (('@PYTHON@', sys.executable), ('@VERSION@', VERSION), ('@pkgdatadir@', package),
                       ('@localedir@', os.path.join(package, 'locale')), ('@bindir@', bindir)):
        text = text.replace(key, value)
    launcher = os.path.join(bindir, 'launch')
    with open(launcher, 'w') as file:
        file.write(text)
    child = os.path.join(ROOT, 'tests', 'daemon_child.py')
    with open(os.path.join(bindir, 'tureen'), 'w') as file:
        file.write('import os, sys\n'
                   f'os.chdir({ROOT!r})\n'
                   f'os.execv(sys.executable, [sys.executable, {child!r}, "--app", "--kit", "--version", '
                   f'{VERSION!r}, "--life", "300", "--grace", "3", *sys.argv[2:]])\n')
    return env, launcher


class Bridge:
    """`tureen mcp` with pipes on its three streams, its standard output read as it comes. `name` is the client's;
    `meta` the second form's `_meta` each request carries (None in the first form)."""

    def __init__(self, env, launcher, revision, name, capabilities=None):
        self.revision, self.name = revision, name
        self.capabilities = capabilities or {}
        self.began = time.monotonic()
        self.process = subprocess.Popen([sys.executable, launcher, 'mcp'], stdin=subprocess.PIPE,
                                        stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, cwd=BASE)
        say(f'# [{name}] bridge started, pid {self.process.pid}')
        self.lines: queue.Queue = queue.Queue()
        self.methods: dict = {}
        self.ids = 0
        self.notices: list = []
        self.asked: list = []
        threading.Thread(target=self._read, daemon=True).start()

    @property
    def modern(self):
        return self.revision == mcp_schema.MODERN

    def meta(self):
        return {'io.modelcontextprotocol/protocolVersion': mcp_schema.MODERN,
                'io.modelcontextprotocol/clientCapabilities': self.capabilities,
                'io.modelcontextprotocol/clientInfo': {'name': self.name, 'version': '1.0'}}

    def _read(self):
        for line in self.process.stdout:
            self.lines.put((time.monotonic(), line))
        self.lines.put((time.monotonic(), None))

    def write(self, message):
        line = json.dumps(message, ensure_ascii=False)
        say(f'>>> [{self.name}] {line}  [{stamp()}]')
        self.process.stdin.write(line.encode() + b'\n')
        self.process.stdin.flush()

    def request(self, method, params=None):
        self.ids += 1
        if self.modern:
            params = dict(params or {})
            params['_meta'] = {**self.meta(), **params.get('_meta', {})}
        message = {'jsonrpc': '2.0', 'id': self.ids, 'method': method}
        if params is not None:
            message['params'] = params
        self.methods[self.ids] = method
        self.write(message)
        return self.ids

    def notify(self, method, params=None):
        self.write({'jsonrpc': '2.0', 'method': method, **({'params': params} if params is not None else {})})

    def respond(self, request_id, result):
        self.write({'jsonrpc': '2.0', 'id': request_id, 'result': result})

    def next(self, wait):
        """The next message, printed and checked; None when none comes in `wait`."""
        try:
            at, line = self.lines.get(timeout=max(0.0, wait))
        except queue.Empty:
            return None
        if line is None:
            raise AssertionError(f'[{self.name}] standard output ended')
        message = json.loads(line)
        say(f'<<< [{self.name}] {line.decode().rstrip()}  [{stamp()}]')
        is_request = 'method' in message and 'id' in message
        try:
            mcp_schema.check_answer(message, None if is_request else self.methods.get(message.get('id')),
                                    self.revision)
            say(f'    valid against {self.revision}')
        except Exception as error:  # noqa: BLE001 — said and counted, the walk goes on
            say(f'    INVALID against {self.revision}: {error}')
            FAILED.append((self.name, str(error)))
        message['_at'] = at
        return message

    def answer(self, request_id, wait=WAIT):
        end = time.monotonic() + wait
        while True:
            message = self.next(end - time.monotonic())
            if message is None:
                raise AssertionError(f'[{self.name}] no answer to {request_id} in {wait} s')
            if 'method' in message and 'id' in message:
                self.asked.append(message)
            elif 'method' in message:
                self.notices.append(message)
            elif message.get('id') == request_id:
                return message

    def question(self, wait=WAIT):
        end = time.monotonic() + wait
        while not self.asked:
            message = self.next(end - time.monotonic())
            if message is None:
                raise AssertionError(f'[{self.name}] no question in {wait} s')
            if 'method' in message and 'id' in message:
                self.asked.append(message)
            elif 'method' in message:
                self.notices.append(message)
        return self.asked.pop(0)

    def drain(self, wait):
        """Read what comes for `wait` seconds (progress, mostly)."""
        end = time.monotonic() + wait
        while (message := self.next(end - time.monotonic())) is not None:
            (self.asked if 'id' in message else self.notices).append(message)

    def progress(self, token):
        return [n['params'].get('message') for n in self.notices
                if n.get('method') == 'notifications/progress' and n['params'].get('progressToken') == token]

    def close(self):
        self.process.stdin.close()
        say(f'# [{self.name}] standard input closed')
        try:
            status = self.process.wait(WAIT)
        except subprocess.TimeoutExpired:
            self.process.kill()  # our own child, by its own PID
            status = self.process.wait(WAIT)
        rest = []
        while (item := self.lines.get(timeout=WAIT))[1] is not None:
            rest.append(item[1])
        err = self.process.stderr.read()
        self.process.stdout.close()
        self.process.stderr.close()
        say(f'# [{self.name}] bridge exited {status}; more on standard output: {rest!r}; standard error: {err!r}')
        return status


def tool_call(bridge, name, arguments, token=None, extra=None):
    params = {'name': name, 'arguments': arguments, **(extra or {})}
    if token is not None:
        params['_meta'] = {'progressToken': token}
    return bridge.request('tools/call', params)


class Window:
    """An engine connection of kind `window` over the daemon's socket, as the tests attach one."""

    def __init__(self, runtime):
        self.client = EngineClient(Connection.open(attaching.socket_path(runtime),
                                                   hello('stop5b-window', VERSION, 'window'), WAIT), profile='tab')
        say(f'# window attached  [{stamp()}]')

    def waiting(self):
        """Task ids waiting for an answer now."""
        found = []
        for state in rec.WAITING:
            found += [task['id'] for task in self.client.list_tasks({'status': state, 'pageSize': 100})['tasks']]
        return found

    def outside_listed(self):
        """What the Activity window lists above: the mcp sessions whose run waits for Tureen's card
        (`activity_window.waiting_outside`, read the same way, without GTK)."""
        found = {}
        for state in rec.WAITING:
            for task in self.client.list_tasks({'status': state, 'pageSize': 100})['tasks']:
                session = self.client.get_session({'contextId': task['contextId']})
                if session is None or session.get('origin') != 'mcp':
                    continue
                row = self.client.get_run({'taskId': task['id']})
                if row is None or not rec.asks_client(row.get('request')):
                    found[task['contextId']] = session.get('title')
        return found

    def wait_for_question(self, before, wait=WAIT):
        end = time.monotonic() + wait
        while time.monotonic() < end:
            new = [task_id for task_id in self.waiting() if task_id not in before]
            if new:
                return new[0], time.monotonic()
            time.sleep(0.02)
        raise AssertionError('no run came to wait')

    def interrupts(self, task_id):
        row = self.client.get_run({'taskId': task_id})
        rows = self.client.read_events({'taskId': task_id, 'after': row['last_sequence'] - 1, 'limit': 1})
        outcome = rows[0]['event'].get('outcome') or {}
        return row, outcome.get('interrupts') or []

    def answer(self, task_id, option):
        _row, (item, ) = self.interrupts(task_id)
        entry = ev.resume_entry(item['id'], payload={'optionId': option})
        say(f'# window answers {task_id} with {option}  [{stamp()}]')
        return self.client.send(rec.send_params(rec.resume_message(str(uuid.uuid4()), task_id, [entry])))

    def sessions(self):
        return self.client.list_sessions({'origin': ['cli', 'mcp']})['sessions']

    def runs(self, session_id):
        """Each run of the session: (task id, tool, state, error code, error message, answeredBy, action)."""
        made = []
        tasks = self.client.list_tasks({'contextId': session_id, 'pageSize': 100})['tasks']
        for task in reversed(tasks):
            row = self.client.get_run({'taskId': task['id']})
            events = self.client.read_events({'taskId': task['id'], 'after': 0, 'limit': 500})
            error = next((r['event'] for r in reversed(events) if r['event']['type'] == ev.RUN_ERROR), None)
            by = action = None
            for r in events:
                event = r['event']
                if event['type'] == ev.RUN_STARTED:
                    for entry in (event.get('input') or {}).get('resume') or ():
                        ours = (entry.get('metadata') or {}).get(ev.TUREEN) or {}
                        by, action = ours.get('answeredBy'), ours.get('action')
            request = row.get('request') if isinstance(row.get('request'), dict) else {}
            made.append((task['id'], request.get('name'), row['state'], error and error.get('code'),
                         error and error.get('message'), by, action))
        return made


def wait_settled(window, task_id, wait=WAIT):
    end = time.monotonic() + wait
    while time.monotonic() < end:
        row = window.client.get_run({'taskId': task_id})
        if row and row['state'] not in rec.WAITING and row['state'] not in ('TASK_STATE_WORKING',
                                                                           'TASK_STATE_SUBMITTED'):
            return row['state']
        time.sleep(0.05)
    return None


# The walk's parts.

def open_first(env, launcher, name, capabilities=None):
    bridge = Bridge(env, launcher, mcp_schema.LATEST, name)
    sent = bridge.request('initialize', {'protocolVersion': '2025-11-25', 'capabilities': capabilities or {},
                                         'clientInfo': {'name': name, 'version': '1.0'}})
    got = bridge.answer(sent)
    step(f'[{name}] initialize', got.get('result', {}).get('protocolVersion') == '2025-11-25')
    bridge.notify('notifications/initialized')
    return bridge


def open_second(env, launcher, name, capabilities=None):
    bridge = Bridge(env, launcher, mcp_schema.MODERN, name, capabilities)
    got = bridge.answer(bridge.request('server/discover', {}))
    step(f'[{name}] server/discover', got.get('result', {}).get('supportedVersions') == [mcp_schema.MODERN])
    return bridge


def nobody(bridge):
    began = time.monotonic()
    got = bridge.answer(tool_call(bridge, 'kit_network', NETWORK))
    result = got.get('result', {})
    step(f'[{bridge.name}] no window, no notification service: kit_network refused at once',
         result.get('isError') is True and 'nobody is there' in words(result),
         f'{words(result)!r} in {(got["_at"] - began) * 1000:.0f} ms')


def settings(window):
    say('\n# ===== the mcp profile\'s settings, set as Preferences\' MCP Clients page does =====')
    for key, value in (('approval.network', 'always'), ('approval.write', 'always')):
        changed = window.client.set_setting({'key': key, 'value': value, 'profile': 'mcp'})
        say(f'# settings/set {key}={value!r} profile mcp -> {changed}')
    values = window.client.get_settings({'profile': 'mcp'})['values']
    shown = {key: values.get(key) for key in ('approval.network', 'approval.write', 'approval.wait_seconds')}
    say(f'# settings/get profile mcp (approval rows): {json.dumps(shown, ensure_ascii=False)}')


def card(bridge, window, slow_progress=False):
    """Tureen's card for a client with no elicitation: once, for this session, no."""
    say(f'\n# ===== the card way, {bridge.name} =====')
    # Once, with progress.
    token = f'{bridge.name[-12:]}-once'
    before = window.waiting()
    sent_at = time.monotonic()
    sent = tool_call(bridge, 'kit_network', NETWORK, token=token)
    task_id, seen_at = window.wait_for_question(before)
    row, asked = window.interrupts(task_id)
    options = [(o['optionId'], o['name']) for o in asked[0]['metadata'][ev.TUREEN]['options']]
    say(f'# the run {task_id} waits ({row["state"]}), seen by the window {(seen_at - sent_at) * 1000:.0f} ms after '
        f'the call was sent; the question: {asked[0].get("message")!r}; options {options}; expiresAt '
        f'{asked[0].get("expiresAt")}')
    listed = window.sessions()
    say('# sessions/list origin ["cli","mcp"] while it waits: ' +
        json.dumps([(s.get('title'), s.get('origin'), s.get('kind'), s.get('contextId')) for s in listed],
                   ensure_ascii=False))
    above = window.outside_listed()
    say(f'# what the Activity window lists above, waiting for its card: {json.dumps(above, ensure_ascii=False)}')
    step(f'[{bridge.name}] the waiting call\'s session is listed above, by its title',
         f'MCP: {bridge.name}' in above.values(), repr(above))
    step(f'[{bridge.name}] the card offers once, for this session, always, no, never',
         [o for o, _n in options] == ['allow_once', 'allow_run', 'allow_always', 'reject_once', 'reject_always'],
         repr(options))
    bridge.drain(16.5 if slow_progress else 0.5)
    answered_at = time.monotonic()
    window.answer(task_id, 'allow_once')
    got = bridge.answer(sent)
    said = bridge.progress(token)
    step(f'[{bridge.name}] once: the call runs',
         got.get('result', {}).get('isError') is False,
         f'answered {(got["_at"] - answered_at) * 1000:.0f} ms after the window\'s answer was sent; '
         f'{(got["_at"] - sent_at):.2f} s after the call; progress {said!r}')
    if slow_progress:
        step(f'[{bridge.name}] progress said it waits, and again while it waited',
             said.count('Waiting for approval in Tureen') >= 2, repr(said))
    # Once covers that call only; for this session covers the next.
    before = window.waiting()
    sent = tool_call(bridge, 'kit_network', NETWORK)
    task_id, _seen = window.wait_for_question(before)
    step(f'[{bridge.name}] once covered one call: the next is asked again', True, task_id)
    window.answer(task_id, 'allow_run')
    got = bridge.answer(sent)
    step(f'[{bridge.name}] for this session: the call runs', got.get('result', {}).get('isError') is False)
    before = window.waiting()
    began = time.monotonic()
    got = bridge.answer(tool_call(bridge, 'kit_network', NETWORK))
    step(f'[{bridge.name}] the session\'s next kit_network runs with no question',
         got.get('result', {}).get('isError') is False and not [t for t in window.waiting() if t not in before],
         f'answered in {(got["_at"] - began) * 1000:.0f} ms')
    # No.
    before = window.waiting()
    sent = tool_call(bridge, 'kit_write', WRITE)
    task_id, _seen = window.wait_for_question(before)
    window.answer(task_id, 'reject_once')
    got = bridge.answer(sent)
    result = got.get('result', {})
    step(f'[{bridge.name}] no: kit_write refused', result.get('isError') is True and 'did not allow' in words(result),
         repr(words(result)))


def expiry(bridge, window):
    before = window.waiting()
    began = time.monotonic()
    sent = tool_call(bridge, 'kit_write', WRITE)
    window.wait_for_question(before)
    got = bridge.answer(sent, WAIT)
    result = got.get('result', {})
    step(f'[{bridge.name}] left unanswered past approval.wait_seconds: refused as unanswered',
         result.get('isError') is True and 'Nobody answered' in words(result),
         f'{words(result)!r} after {(got["_at"] - began):.2f} s')


def elicit_first(bridge, window):
    say(f'\n# ===== the client way, {bridge.name} =====')
    token = 'ask-1'
    sent_at = time.monotonic()
    sent = tool_call(bridge, 'kit_network', NETWORK, token=token)
    asked = bridge.question()
    step(f'[{bridge.name}] elicitation/create arrives while the call waits',
         asked.get('method') == 'elicitation/create',
         f'{(asked["_at"] - sent_at) * 1000:.0f} ms after the call; message:\n' + asked['params']['message'])
    task_id = window.waiting()[0] if window.waiting() else None
    if task_id:
        row = window.client.get_run({'taskId': task_id})
        say(f'# the run {task_id} waits ({row["state"]}); its request says askClient: '
            f'{rec.asks_client(row.get("request"))}')
    above = window.outside_listed()
    step(f'[{bridge.name}] the run asked of its client is not offered to the window\'s card',
         f'MCP: {bridge.name}' not in above.values(), f'run {task_id}; listed above: {above!r}')
    if task_id:
        try:
            window.answer(task_id, 'allow_once')
            step(f'[{bridge.name}] a window cannot answer it', False, 'the answer was taken')
        except EngineError as error:
            step(f'[{bridge.name}] a window cannot answer it', True, f'{type(error).__name__}: {error}')
    answered_at = time.monotonic()
    bridge.respond(asked['id'], {'action': 'accept', 'content': {}})
    got = bridge.answer(sent)
    step(f'[{bridge.name}] accept: the call runs', got.get('result', {}).get('isError') is False,
         f'answered {(got["_at"] - answered_at) * 1000:.0f} ms after the accept was sent; progress '
         f'{bridge.progress(token)!r}')
    sent = tool_call(bridge, 'kit_network', NETWORK)
    asked = bridge.question()
    step(f'[{bridge.name}] a second like it is asked again', asked.get('method') == 'elicitation/create')
    bridge.respond(asked['id'], {'action': 'decline'})
    got = bridge.answer(sent)
    result = got.get('result', {})
    step(f'[{bridge.name}] decline: refused', result.get('isError') is True and 'did not allow' in words(result),
         repr(words(result)))
    # A call whose policy keeps a site: the question names the address.
    sent = tool_call(bridge, 'kit_site', {'url': 'http://10.0.0.5/'})
    asked = bridge.question()
    step(f'[{bridge.name}] kit_site: the question names the address', 'Address:' in asked['params']['message'],
         'message:\n' + asked['params']['message'])
    bridge.respond(asked['id'], {'action': 'decline'})
    got = bridge.answer(sent)
    step(f'[{bridge.name}] kit_site declined: refused', got.get('result', {}).get('isError') is True)


def elicit_second(bridge, window):
    say(f'\n# ===== the client way, {bridge.name} =====')
    params = {'name': 'kit_network', 'arguments': NETWORK}
    sent_at = time.monotonic()
    got = bridge.answer(bridge.request('tools/call', params))
    result = got.get('result', {})
    (key, request), = result.get('inputRequests', {}).items()
    state = result.get('requestState')
    step(f'[{bridge.name}] the call answers input_required with a requestState',
         result.get('resultType') == 'input_required' and bool(state),
         f'{(got["_at"] - sent_at) * 1000:.0f} ms after the call; key {key}; message:\n' + request['params']['message'])
    retry = {**params, 'inputResponses': {key: {'action': 'accept', 'content': {}}}, 'requestState': state}
    answered_at = time.monotonic()
    got = bridge.answer(bridge.request('tools/call', retry))
    result = got.get('result', {})
    step(f'[{bridge.name}] the retry with inputResponses: the call runs',
         result.get('resultType') == 'complete' and result.get('isError') is False,
         f'answered {(got["_at"] - answered_at) * 1000:.0f} ms after the retry was sent')
    got = bridge.answer(bridge.request('tools/call', retry))
    step(f'[{bridge.name}] the requestState used again: -32602', got.get('error', {}).get('code') == -32602,
         repr(got.get('error')))
    got = bridge.answer(bridge.request('tools/call', params))
    result = got.get('result', {})
    (key, _request), = result.get('inputRequests', {}).items()
    got = bridge.answer(bridge.request('tools/call', {**params, 'inputResponses': {key: {'action': 'decline'}},
                                                      'requestState': result.get('requestState')}))
    result = got.get('result', {})
    step(f'[{bridge.name}] asked again, decline: refused',
         result.get('isError') is True and 'did not allow' in words(result), repr(words(result)))


def record(window, env, launcher):
    say('\n# ===== the record, read back by the window =====')
    listed = window.sessions()
    ids = {}
    for session in listed:
        say(f'# {session.get("title")!r} {session.get("origin")} {session.get("kind")} {session.get("contextId")} '
            f'made {session.get("createdAt")}')
        ids[session.get('title')] = session.get('contextId')
        for run in window.runs(session['contextId']):
            say(f'#    {run}')
    step('four mcp sessions, titled by the client names', sorted(ids) == sorted(
        f'MCP: {name}' for name in NAMES), repr(sorted(ids)))
    by = [run for title in (f'MCP: {NAMES[2]}', f'MCP: {NAMES[3]}') for run in window.runs(ids.get(title))]
    step('the elicitation runs say answeredBy client, with the action',
         [(r[5], r[6]) for r in by] == [('client', 'accept'), ('client', 'decline'), ('client', 'decline'),
                                         ('client', 'accept'), ('client', 'decline')],
         repr([(r[1], r[2], r[3], r[5], r[6]) for r in by]))
    for args in (['history', 'list', '--activity'], ['history', 'show', ids.get(f'MCP: {NAMES[0]}', '')],
                 ['history', 'show', ids.get(f'MCP: {NAMES[3]}', '')]):
        done = subprocess.run([sys.executable, launcher, *args], stdin=subprocess.DEVNULL, capture_output=True,
                              text=True, cwd=BASE, env=env, timeout=WAIT)
        say(f'# tureen {" ".join(args)}: exit {done.returncode}\n{done.stdout.rstrip()}\n# stderr: {done.stderr!r}')
        step(f'tureen {" ".join(args[:3])} exits 0', done.returncode == 0)
    return ids


def delete_and_call_again(window, bridge, ids):
    say('\n# ===== a session deleted from the window, then the client calls again =====')
    old = ids[f'MCP: {bridge.name}']
    say(f'# sessions/delete {old} -> {window.client.delete_session({"contextId": old})}')
    got = bridge.answer(tool_call(bridge, 'kit_read', {'key': 'after delete'}))
    same = [s for s in window.sessions() if s.get('title') == f'MCP: {bridge.name}']
    step('the next call starts a new session with the same title',
         got.get('result', {}).get('isError') is False and len(same) == 1 and same[0]['contextId'] != old,
         f'old {old}; now {[(s["title"], s["contextId"]) for s in same]}; runs {window.runs(same[0]["contextId"])}')


def mine():
    found = []
    for entry in os.listdir('/proc'):
        if not entry.isdigit() or int(entry) == os.getpid():
            continue
        try:
            cmd = open(f'/proc/{entry}/cmdline', 'rb').read().replace(b'\0', b' ').decode(errors='replace')
        except OSError:
            continue
        if BASE in cmd:
            found.append((int(entry), cmd))
    return found


def warm():
    """Build every validator the walk uses first: each takes about 0.35 s here (stop5a)."""
    for revision in (mcp_schema.LATEST, mcp_schema.MODERN):
        for definition in ('JSONRPCResultResponse', 'JSONRPCErrorResponse', 'JSONRPCNotification',
                           'ServerNotification', 'ProgressNotification', 'CallToolResult', 'ListToolsResult',
                           'CancelledNotification'):
            mcp_schema.validator(definition, revision)
    mcp_schema.validator('InitializeResult', mcp_schema.LATEST)
    for definition in ('JSONRPCRequest', 'ServerRequest', 'ElicitRequest'):
        mcp_schema.validator(definition, mcp_schema.LATEST)
    for definition in ('DiscoverResult', 'CallToolResultResponse', 'InputRequiredResult', 'InputRequest',
                       'ElicitRequest'):
        mcp_schema.validator(definition, mcp_schema.MODERN)


NAMES = ('Card client (first form)', 'Card client (second form)', 'Asking client (first form)',
         'Asking client (second form)')


def main():
    warm()
    env, launcher = folders()
    runtime = attaching.runtime_folder(env)
    bridges, window = [], None
    try:
        say('\n# ===== no window =====')
        a1 = open_first(env, launcher, NAMES[0])
        bridges.append(a1)
        a2 = open_second(env, launcher, NAMES[1])
        bridges.append(a2)
        nobody(a1)
        nobody(a2)
        window = Window(runtime)
        settings(window)
        card(a1, window, slow_progress=True)
        card(a2, window)
        say('\n# ===== expiry: approval.wait_seconds set to 3 =====')
        try:
            say(f'# settings/set approval.wait_seconds=3 profile mcp -> '
                f'{window.client.set_setting({"key": "approval.wait_seconds", "value": 3, "profile": "mcp"})}')
            cleared = {'key': 'approval.wait_seconds', 'profile': 'mcp'}
        except EngineError as error:
            say(f'# settings/set approval.wait_seconds profile mcp refused: {error}; set for every profile')
            say(f'# settings/set approval.wait_seconds=3 -> '
                f'{window.client.set_setting({"key": "approval.wait_seconds", "value": 3})}')
            cleared = {'key': 'approval.wait_seconds'}
        expiry(a1, window)
        expiry(a2, window)
        say(f'# settings/clear {cleared} -> {window.client.clear_setting(cleared)}')
        b1 = open_first(env, launcher, NAMES[2], {'elicitation': {}})
        bridges.append(b1)
        elicit_first(b1, window)
        b2 = open_second(env, launcher, NAMES[3], {'elicitation': {}})
        bridges.append(b2)
        elicit_second(b2, window)
        ids = record(window, env, launcher)
        delete_and_call_again(window, a1, ids)
    except Exception as error:  # noqa: BLE001 — said, then the walk's processes are ended
        import traceback
        say('# THE WALK STOPPED:\n' + traceback.format_exc())
        FAILED.append(('stopped', repr(error)))
    finally:
        for bridge in bridges:
            try:
                step(f'[{bridge.name}] bridge exits 0', bridge.close() == 0)
            except Exception as error:  # noqa: BLE001
                say(f'# [{bridge.name}] close: {error!r}')
        if window is not None:
            window.client.close()
            say('# window detached')
        end = time.monotonic() + 15  # the daemon's grace is 3 s once nobody is attached
        while mine() and time.monotonic() < end:
            time.sleep(0.1)
        for pid, cmd in mine():
            say(f'# ending leftover {pid}: {cmd}')
            try:
                os.kill(pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
        log = os.path.join(attaching.data_folder(env), 'daemon.log')
        if os.path.exists(log):
            say('\n# ===== daemon.log =====')
            say(open(log, encoding='utf-8').read().rstrip())
        say(f'\n# left: {mine()}')
        shutil.rmtree(os.path.dirname(BASE), ignore_errors=True)
    say(f'# FAILED: {FAILED}' if FAILED else '# every step passed')


if __name__ == '__main__':
    main()
