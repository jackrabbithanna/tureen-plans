"""Step 5's first stop and look, the walk: a scripted MCP client that starts `tureen mcp` through the real launcher
(built from `src/tureen.in`, as `tests/test_cli.py`'s `Launcher` builds it, over the source tree), writes to its
standard input and reads its standard output, once in each form. No daemon runs at the start: the bridge starts
`tests/daemon_child.py --app --kit` through the launcher's `@bindir@/tureen`, as a client's start would cause it.

    flatpak build _flatpak python3 -B docs/new-features/experiments/stop5a/walk.py > …/walk.out

Every line the server writes is checked against its revision's `schema.json` (`tests/mcp_schema.py`). Then the
sessions of origin `mcp` are read back over the engine's socket (a window's connection) and `tureen history list
--activity` is run through the same launcher. Folders: `_build/stop5a/w`, removed at the end; every process whose
command line names it is waited for, and ended by its own PID if still there at the deadline."""
import json
import os
import queue
import shutil
import signal
import subprocess
import sys
import threading
import time

ROOT = os.getcwd()
sys.path[:0] = [ROOT, os.path.join(ROOT, 'tests')]
import mcp_schema  # noqa: E402
from src.engine import attach as attaching  # noqa: E402
from src.engine.connection import Connection, hello  # noqa: E402

BASE = os.path.join(ROOT, '_build', 'stop5a', 'w')
VERSION = '0.135-walk'
WAIT = 20.0
FAILED: list = []
MODERN_META = {'io.modelcontextprotocol/protocolVersion': mcp_schema.MODERN,
               'io.modelcontextprotocol/clientCapabilities': {},
               'io.modelcontextprotocol/clientInfo': {'name': 'Walk client (second form)', 'version': '1.0'}}


def say(*items):
    print(*items, flush=True)


def folders():
    shutil.rmtree(BASE, ignore_errors=True)
    os.makedirs(BASE)
    env = {key: value for key, value in os.environ.items()
           if key not in ('PYTHONPYCACHEPREFIX', 'TUREEN_DEBUG', 'PYTHONPATH')}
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
                   f'{VERSION!r}, "--life", "180", "--grace", "3", *sys.argv[2:]])\n')
    return env, launcher


class Bridge:
    """`tureen mcp` with pipes on its three streams, its standard output read as it comes; the times printed are from
    its start to each line's arrival (the checks are made before the next line is taken, and are warmed first)."""

    def __init__(self, env, launcher, revision):
        self.revision = revision
        self.began = time.monotonic()
        self.process = subprocess.Popen([sys.executable, launcher, 'mcp'], stdin=subprocess.PIPE,
                                        stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, cwd=BASE)
        say(f'# bridge started, pid {self.process.pid}')
        self.lines: queue.Queue = queue.Queue()
        self.methods: dict = {}
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self):
        for line in self.process.stdout:
            self.lines.put(line)
        self.lines.put(None)

    def send(self, message):
        line = json.dumps(message, ensure_ascii=False)
        if 'id' in message:
            self.methods[message['id']] = message['method']
        say(f'>>> {line}')
        self.process.stdin.write(line.encode() + b'\n')
        self.process.stdin.flush()

    def answer(self, request_id):
        """Every line until the response to `request_id`, each printed and checked; the response, and the
        notifications met on the way."""
        notices = []
        end = time.monotonic() + WAIT
        while True:
            try:
                line = self.lines.get(timeout=max(0.0, end - time.monotonic()))
            except queue.Empty:
                raise AssertionError(f'no answer to {request_id} in {WAIT} s') from None
            if line is None:
                raise AssertionError(f'standard output ended before the answer to {request_id}')
            message = json.loads(line)
            say(f'<<< {line.decode().rstrip()}  [{(time.monotonic() - self.began) * 1000:.0f} ms]')
            try:
                mcp_schema.check_answer(message, self.methods.get(message.get('id')), self.revision)
                say(f'    valid against {self.revision}')
            except Exception as error:  # noqa: BLE001 — said and counted, the walk goes on
                say(f'    INVALID against {self.revision}: {error}')
                FAILED.append((request_id, str(error)))
            if message.get('id') == request_id and 'method' not in message:
                return message, notices
            notices.append(message)

    def close(self):
        self.process.stdin.close()
        say('# standard input closed')
        try:
            status = self.process.wait(WAIT)
        except subprocess.TimeoutExpired:
            self.process.kill()  # our own child, by its own PID
            status = self.process.wait(WAIT)
        rest = []
        while (line := self.lines.get(timeout=WAIT)) is not None:
            rest.append(line)
        err = self.process.stderr.read()
        self.process.stdout.close()
        self.process.stderr.close()
        say(f'# bridge exited {status}; more on standard output: {rest!r}; standard error: {err!r}')
        return status


def step(name, ok, detail=''):
    say(f'## {"PASS" if ok else "FAIL"}: {name}{" — " + detail if detail else ""}')
    if not ok:
        FAILED.append((name, detail))


def words(result):
    return ' | '.join(part.get('text', f'<{part.get("type")}>') for part in result.get('content', []))


def calls(bridge, meta, first_id):
    """The three calls in the walk, the same in both forms; `meta` the `_meta` each request carries."""
    i = first_id
    bridge.send({'jsonrpc': '2.0', 'id': i, 'method': 'tools/call',
                 'params': {'name': 'kit_read', 'arguments': {'key': 'stop5a'}, **({'_meta': meta} if meta else {})}})
    got, _ = bridge.answer(i)
    result = got.get('result', {})
    step('kit_read answered, not an error', 'result' in got and result.get('isError') is False,
         f'words: {words(result)!r}; structuredContent: {result.get("structuredContent")!r}')
    i += 1
    bridge.send({'jsonrpc': '2.0', 'id': i, 'method': 'tools/call',
                 'params': {'name': 'kit_read', 'arguments': {'key': 'with progress'},
                            '_meta': {**(meta or {}), 'progressToken': 'walk-progress'}}})
    got, notices = bridge.answer(i)
    progress = [(n['params'].get('progress'), n['params'].get('message')) for n in notices
                if n.get('method') == 'notifications/progress']
    step('kit_read with a progress token answered, progress before it',
         'result' in got and got['result'].get('isError') is False and bool(progress),
         f'progress: {progress!r}; words: {words(got.get("result", {}))!r}')
    i += 1
    bridge.send({'jsonrpc': '2.0', 'id': i, 'method': 'tools/call',
                 'params': {'name': 'kit_network', 'arguments': {'url': 'https://example.org'},
                            **({'_meta': meta} if meta else {})}})
    got, _ = bridge.answer(i)
    step('kit_network (would ask) refused as a result with isError',
         'result' in got and got['result'].get('isError') is True, f'words: {words(got.get("result", {}))!r}')
    i += 1
    bridge.send({'jsonrpc': '2.0', 'id': i, 'method': 'tools/call',
                 'params': {'name': 'kit_write', 'arguments': {'key': 'k', 'lines': ['x']},
                            **({'_meta': meta} if meta else {})}})
    got, _ = bridge.answer(i)
    step('kit_write (a write) refused as a result with isError',
         'result' in got and got['result'].get('isError') is True, f'words: {words(got.get("result", {}))!r}')


def first_form(env, launcher):
    say('\n# ===== first form (2025-11-25) =====')
    bridge = Bridge(env, launcher, mcp_schema.LATEST)
    bridge.send({'jsonrpc': '2.0', 'id': 1, 'method': 'initialize',
                 'params': {'protocolVersion': '2025-11-25', 'capabilities': {},
                            'clientInfo': {'name': 'Walk client (first form)', 'version': '1.0'}}})
    got, _ = bridge.answer(1)
    result = got.get('result', {})
    step('initialize', result.get('protocolVersion') == '2025-11-25',
         f'serverInfo {result.get("serverInfo")!r}, capabilities {result.get("capabilities")!r}')
    bridge.send({'jsonrpc': '2.0', 'method': 'notifications/initialized'})
    bridge.send({'jsonrpc': '2.0', 'id': 2, 'method': 'tools/list'})
    got, _ = bridge.answer(2)
    tools = [tool['name'] for tool in got.get('result', {}).get('tools', [])]
    step('tools/list', 'kit_read' in tools and 'kit_network' in tools, f'{len(tools)} tools: {tools}')
    calls(bridge, None, 3)
    step('first-form bridge exits 0', bridge.close() == 0)


def second_form(env, launcher, runtime):
    say('\n# ===== second form (2026-07-28) =====')
    bridge = Bridge(env, launcher, mcp_schema.MODERN)
    bridge.send({'jsonrpc': '2.0', 'id': 1, 'method': 'server/discover', 'params': {'_meta': MODERN_META}})
    got, _ = bridge.answer(1)
    result = got.get('result', {})
    step('server/discover', result.get('supportedVersions') == [mcp_schema.MODERN],
         f'capabilities {result.get("capabilities")!r}, ttlMs {result.get("ttlMs")}, '
         f'cacheScope {result.get("cacheScope")!r}')
    bridge.send({'jsonrpc': '2.0', 'id': 2, 'method': 'tools/list', 'params': {'_meta': MODERN_META}})
    got, _ = bridge.answer(2)
    tools = [tool['name'] for tool in got.get('result', {}).get('tools', [])]
    step('tools/list', 'kit_read' in tools, f'{len(tools)} tools; ttlMs {got.get("result", {}).get("ttlMs")}')
    calls(bridge, MODERN_META, 3)
    # While this bridge still holds the daemon: the sessions of origin mcp, read as a window reads them.
    say('\n# ===== the sessions, read back =====')
    probe = Connection.open(attaching.socket_path(runtime), hello('stop5a-probe', VERSION, 'window'), WAIT)
    try:
        listed = probe.call('sessions/list', {'origin': 'mcp'}, WAIT)
        say(json.dumps(listed, ensure_ascii=False, indent=1))
        titles = sorted(row.get('title') for row in listed.get('sessions', []))
        step('two mcp sessions, one for each form, titled by the client name', len(titles) == 2, repr(titles))
    finally:
        probe.close()
    history = subprocess.run([sys.executable, launcher, 'history', 'list', '--activity'], stdin=subprocess.DEVNULL,
                             capture_output=True, text=True, cwd=BASE, env=env, timeout=WAIT)
    say(f'# tureen history list --activity: exit {history.returncode}\n'
        f'# stdout: {history.stdout!r}\n# stderr: {history.stderr!r}')
    step('second-form bridge exits 0', bridge.close() == 0)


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
    """Build every validator the walk uses before it starts: each takes about 0.35 s here (`check_schema` of the
    whole file), which would otherwise show in the times as the server's."""
    for revision in (mcp_schema.LATEST, mcp_schema.MODERN):
        for definition in ('JSONRPCResultResponse', 'JSONRPCErrorResponse', 'JSONRPCNotification',
                           'ServerNotification', 'ProgressNotification', 'CallToolResult', 'ListToolsResult',
                           'InitializeResult' if revision == mcp_schema.LATEST else 'DiscoverResult'):
            mcp_schema.validator(definition, revision)


def main():
    warm()
    env, launcher = folders()
    runtime = attaching.runtime_folder(env)
    try:
        first_form(env, launcher)
        second_form(env, launcher, runtime)
    finally:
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
        shutil.rmtree(BASE, ignore_errors=True)
    say(f'# FAILED: {FAILED}' if FAILED else '# every step passed')


if __name__ == '__main__':
    main()
