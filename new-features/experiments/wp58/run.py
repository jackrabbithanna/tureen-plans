"""WP-58: the driver. One phase per call, run inside the Flatpak build folder's sandbox from the repository root:

    flatpak build _flatpak python3 docs/new-features/experiments/wp58/run.py PHASE [REPS]

Phases: setup, cold, warm, window, calls, memory, grace, takeover, probe, session, clean. Each appends JSON lines to
`raw/<phase>.jsonl` beside this file. One measurement at a time; no two processes of the experiment work at once
except a client and the daemon it is measuring.

Safety: the driver is a subreaper, so every daemon a client starts becomes its child when the client exits, and is
waited for by its exact process id; signals go through a pidfd (`common.Watched`). Every daemon has an alarm
(`--life`) and a grace. The driver has an alarm of its own. Folders are made under `_build/wp58_out` by
`common.make_base`, with their own HOME and XDG folders; the user's real data and runtime folders are never named.
"""
import json
import os
import platform
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as c  # noqa: E402

PY = sys.executable
LIFE = 300
ALARM = 1800
LARGE = c.OUT / 'large'


def raw(phase):
    return c.RAW / f'{phase}.jsonl'


def daemon_options(grace=0.5, life=LIFE, version=None):
    options = ['--app', '--life', str(life), '--grace', str(grace)]
    if version:
        options += ['--version', version]
    return options


def large_folders(tag):
    """A base whose data folder is the large one (`setup` builds it): its own runtime and home folders."""
    folders = c.make_base(tag)
    os.rmdir(folders['data'])
    folders['data'] = str(LARGE / 'd')
    return folders


def run_client(folders, options, version='0.0-test', script='wclient.py', extra_args=(), timeout=90):
    """One client process, from spawn to exit; the marks of it and of a daemon it started, from the trace."""
    trace = os.path.join(folders['base'], f'trace-{time.monotonic_ns()}.jsonl')
    env = c.child_env(folders, trace, {'WP58_VERSION': version})
    began = c.now()
    process = subprocess.Popen([PY, str(HERE / script), folders['runtime'], folders['data'], *extra_args, *options],
                               env=env, cwd=str(c.ROOT), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE)
    watched = c.Watched(process.pid, process)
    try:
        out, err = process.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        watched.signal(signal.SIGKILL)
        out, err = process.communicate()
    watched.wait(5)
    ended = watched.exited
    watched.close()
    marks = c.read_trace(trace)
    return {'began': began, 'ended': ended, 'code': process.returncode, 'out': out.decode()[-2000:],
            'err': err.decode()[-4000:], 'marks': marks}


def relative(result):
    """Each mark as seconds after the client was spawned, keyed `who.what` (the first of each)."""
    found = {}
    for line in result['marks']:
        key = f"{line['who']}.{line['what']}"
        found.setdefault(key, line['t'] - result['began'])
    found['client.exit'] = result['ended'] - result['began'] if result['ended'] else None
    return found


def daemon_of(result):
    line = c.first(result['marks'], 'exec', 'daemon')
    return line['pid'] if line else None


def stop_daemon(pid, how='grace', wait=40.0):
    """Wait for the daemon `pid` (this driver's child by now) to end by itself, or end it through its pidfd. When it
    ended, and how."""
    if pid is None:
        return None
    try:
        watched = c.Watched(pid)
    except ProcessLookupError:
        return {'how': 'gone'}
    began = c.now()
    if how == 'term':
        watched.signal(signal.SIGTERM)
    took = watched.end(wait)
    code = watched.reap()
    result = {'how': took, 'after_s': (watched.exited or c.now()) - began, 'exited': watched.exited, 'code': code}
    watched.close()
    return result


# Phases.


def setup(_reps):
    """Compile the build's resources, record the machine, fill the bytecode cache, build the large data folder."""
    c.RAW.mkdir(exist_ok=True)
    record = {'phase': 'setup', 'python': platform.python_version(), 'machine': platform.machine(),
              'platform': platform.platform(), 'flatpak_id': os.environ.get('FLATPAK_ID'),
              'in_sandbox': os.path.exists('/.flatpak-info'), 'cpus': os.cpu_count()}
    try:
        import sqlite3
        record['sqlite'] = sqlite3.sqlite_version
        import gi
        gi.require_version('Gtk', '4.0')
        gi.require_version('Adw', '1')
        from gi.repository import Adw, Gtk
        record['gtk'] = '%d.%d.%d' % (Gtk.get_major_version(), Gtk.get_minor_version(), Gtk.get_micro_version())
        record['adw'] = '%d.%d.%d' % (Adw.get_major_version(), Adw.get_minor_version(), Adw.get_micro_version())
        record['pygobject'] = gi.__version__
    except Exception as error:
        record['versions_error'] = repr(error)
    with open('/proc/meminfo') as file:
        record['meminfo'] = file.read().splitlines()[:3]
    compiled = subprocess.run(['meson', 'compile', '-C', '_build'], cwd=str(c.ROOT), capture_output=True, text=True,
                              timeout=600)
    record['meson'] = compiled.returncode
    # The bytecode cache: the first run of each kind of process compiles into `PYCACHE`; its figures are kept apart.
    folders = c.make_base('setup')
    first = run_client(folders, daemon_options())
    record['first_run_uncached'] = relative(first)
    record['first_run_code'] = first['code']
    record['first_run_daemon'] = stop_daemon(daemon_of(first))
    record['real_folders_seen'] = c.check_real_untouched()
    c.remove_base(folders)
    if LARGE.exists():
        shutil.rmtree(LARGE)
    large = c.make_base('build')
    os.rename(large['base'], str(LARGE))
    large = {key: value.replace(large['base'], str(LARGE)) for key, value in large.items()}
    built = subprocess.run([PY, str(HERE / 'build_db.py'), large['data'], str(c.RAW / 'build_db.json')],
                           env=c.child_env(large), cwd=str(c.ROOT), capture_output=True, text=True, timeout=1500)
    record['build_code'] = built.returncode
    record['build_err'] = built.stderr[-3000:]
    c.append(raw('setup'), record)
    print(json.dumps(record, indent=1))


def cold(reps):
    """(a): no daemon; a client process starts one. Three data folders: new (each rep a new folder: the database is
    created and every migration run), existing (the same folder, made by an earlier start, no sessions), large."""
    existing = c.make_base('existing')
    warmup = run_client(existing, daemon_options())
    stop_daemon(daemon_of(warmup))
    for rep in range(reps):
        for case in ('new', 'existing', 'large'):
            folders = (c.make_base('new') if case == 'new' else large_folders('large') if case == 'large'
                       else dict(existing, runtime=c.make_base('rt')['runtime']))
            result = run_client(folders, daemon_options())
            stopped = stop_daemon(daemon_of(result))
            c.append(raw('cold'), {'phase': 'cold', 'case': case, 'rep': rep, 'code': result['code'],
                                   'out': result['out'], 'err': result['err'][-500:], 'marks': relative(result),
                                   'daemon_pid': daemon_of(result), 'daemon_end': stopped,
                                   'daemon_exit_after_client_exit_s':
                                       (stopped or {}).get('exited', 0) - result['ended'] if stopped and
                                       stopped.get('exited') and result['ended'] else None})
            print(case, rep, result['code'], round(relative(result).get('client.answered') or -1, 3), flush=True)


def warm(reps):
    """(b): the daemon running; the same client, process start to answer. Empty and large data folders."""
    for case in ('existing', 'large'):
        folders = large_folders('warm') if case == 'large' else c.make_base('warm')
        starter = run_client(folders, daemon_options(grace=600))
        pid = daemon_of(starter)
        time.sleep(1.0)
        for rep in range(reps):
            result = run_client(folders, daemon_options(grace=600))
            c.append(raw('warm'), {'phase': 'warm', 'case': case, 'rep': rep, 'code': result['code'],
                                   'marks': relative(result), 'started_daemon': daemon_of(result) is not None,
                                   'err': result['err'][-500:]})
            print(case, rep, result['code'], round(relative(result).get('client.answered') or -1, 3), flush=True)
        c.append(raw('warm'), {'phase': 'warm', 'case': case, 'stopped': stop_daemon(pid, 'term')})


def window(reps):
    """(c): the window's start path to its context being ready (`wwindow.py`), with no daemon and with one."""
    existing = c.make_base('wexisting')
    warmup = run_client(existing, daemon_options(), script='wwindow.py')
    stop_daemon(daemon_of(warmup))
    c.append(raw('window'), {'phase': 'window', 'case': 'warmup', 'marks': relative(warmup), 'out': warmup['out'],
                             'err': warmup['err'][-1500:]})
    for rep in range(reps):
        for case in ('existing', 'large'):
            folders = (large_folders('wlarge') if case == 'large'
                       else dict(existing, runtime=c.make_base('wrt')['runtime']))
            result = run_client(folders, daemon_options(), script='wwindow.py')
            stopped = stop_daemon(daemon_of(result))
            c.append(raw('window'), {'phase': 'window', 'case': 'cold-' + case, 'rep': rep, 'code': result['code'],
                                     'marks': relative(result), 'out': result['out'], 'err': result['err'][-800:],
                                     'daemon_end': stopped})
            print('cold', case, rep, result['code'], round(relative(result).get('window.ready') or -1, 3), flush=True)
    for case in ('existing', 'large'):
        folders = large_folders('wwarm') if case == 'large' else dict(existing, runtime=c.make_base('wrt')['runtime'])
        starter = run_client(folders, daemon_options(grace=600))
        pid = daemon_of(starter)
        time.sleep(1.0)
        for rep in range(reps):
            result = run_client(folders, daemon_options(grace=600), script='wwindow.py')
            c.append(raw('window'), {'phase': 'window', 'case': 'warm-' + case, 'rep': rep, 'code': result['code'],
                                     'marks': relative(result), 'out': result['out'], 'err': result['err'][-800:]})
            print('warm', case, rep, result['code'], round(relative(result).get('window.ready') or -1, 3), flush=True)
        c.append(raw('window'), {'phase': 'window', 'case': 'warm-' + case, 'stopped': stop_daemon(pid, 'term')})


class Attached:
    """This driver as a client of a daemon it starts through the real `attach` (the daemon is its own child)."""

    def __init__(self, folders, grace=600, kind='window', version='0.0-test', life=LIFE):
        self.folders = folders
        self.trace = os.path.join(folders['base'], f'trace-{time.monotonic_ns()}.jsonl')
        c.apply_env(c.child_env(folders, self.trace))
        sys.path[:0] = [str(c.ROOT), str(c.ROOT / 'tests')]
        from src.engine import attach as attaching
        from src.engine.client import attached
        started, self.popen = attaching.start, None

        def start(*args, **kwargs):
            self.popen = started(*args, **kwargs)
            return self.popen
        attaching.start = start
        try:
            self.engine = attached(version, folders['runtime'], folders['data'],
                                   [PY, str(HERE / 'wdaemon.py'), *daemon_options(grace=grace, life=life)],
                                   kind=kind, name='wp58-driver')
        finally:
            attaching.start = started
        assert self.popen is not None, 'a daemon was already serving'
        self.pid = self.popen.pid
        self.watched = c.Watched(self.pid, self.popen)

    def connection(self, kind='window'):
        from src.engine import attach as attaching
        from src.engine.client import EngineClient
        from src.engine.connection import Connection, hello
        return EngineClient(Connection.open(attaching.socket_path(self.folders['runtime']),
                                            hello('wp58-other', '0.0-test', kind)))

    def marks(self):
        return c.read_trace(self.trace)

    def stop(self, how='term', wait=40.0):
        self.engine.close()
        if how == 'term':
            self.watched.signal(signal.SIGTERM)
        took = self.watched.end(wait)
        result = {'how': took, 'code': self.watched.code, 'exited': self.watched.exited}
        self.watched.close()
        return result


def timed(function, count):
    times, last = [], None
    for _ in range(count):
        began = time.perf_counter()
        last = function()
        times.append(time.perf_counter() - began)
    return times, last


def calls(reps):
    """(d): per-call latency over the socket against the same call in process, on the large data folder."""
    built = json.loads((c.RAW / 'build_db.json').read_text())
    session_id = built['session']
    folders = large_folders('calls')
    client = Attached(folders)
    engine = client.engine
    plan = [('sessions/list limit 1', lambda e: e.list_sessions({'limit': 1}), 20 * reps),
            ('sessions/get', lambda e: e.get_session({'contextId': session_id}), 10 * reps),
            ('sessions/read last 30 runs', lambda e: e.read_session({'contextId': session_id, 'limit': 30}), 5 * reps),
            ('sessions/read all 500 runs', lambda e: e.read_session({'contextId': session_id}), 2 * reps)]

    def measure(mode, target):
        for name, call, count in plan:
            call(target)  # the first, apart
            times, last = timed(lambda: call(target), count)
            size = len(json.dumps(last))
            c.append(raw('calls'), {'phase': 'calls', 'mode': mode, 'call': name, 'times_s': times, 'bytes': size,
                                    **{k: v for k, v in c.summary(times).items()}})
            print(mode, name, c.summary(times), size, flush=True)
    measure('socket', engine)
    # A new connection each time, then the whole session: what a window attaching to read it pays.
    times = []
    for _ in range(2 * reps):
        began = time.perf_counter()
        other = client.connection()
        opened = time.perf_counter()
        other.read_session({'contextId': session_id})
        times.append((opened - began, time.perf_counter() - began))
        other.close()
    c.append(raw('calls'), {'phase': 'calls', 'mode': 'socket', 'call': 'connect+initialize, then sessions/read all',
                            'connect_s': [t[0] for t in times], 'times_s': [t[1] for t in times],
                            **c.summary([t[1] for t in times])})
    c.append(raw('calls'), {'phase': 'calls', 'mode': 'socket', 'daemon_memory_after': c.memory(client.pid),
                            'stopped': client.stop()})
    from host_kit import MemoryKeys
    from src.runtime import Runtime
    runtime = Runtime(folders['data'], credentials=MemoryKeys()).start()
    try:
        measure('in process', runtime.engine)
    finally:
        runtime.stop()


def memory_phase(reps):
    """(e): the daemon's memory: started with one client, with five, after a session, with none (in its grace)."""
    import session as sessions
    for rep in range(reps):
        for case in ('existing', 'large'):
            folders = large_folders('mlarge') if case == 'large' else c.make_base('mexisting')
            client = Attached(folders)
            record = {'phase': 'memory', 'case': case, 'rep': rep, 'pid': client.pid}
            time.sleep(2.0)
            record['started_1_client'] = c.memory(client.pid)
            others = [client.connection() for _ in range(4)]
            time.sleep(1.0)
            record['5_clients'] = c.memory(client.pid)
            for other in others:
                other.close()
            time.sleep(1.0)
            record['back_to_1_client'] = c.memory(client.pid)
            engine = client.engine
            plain, tools = sessions.settings(engine), sessions.settings(engine, tools=True)
            sessions.turn(engine, plain, {'n': 3000, 'rate': 0})
            for _ in range(5):
                sessions.turn(engine, plain, {'n': 50, 'rate': 0})
            sessions.turn(engine, tools, {'n': 300, 'rate': 0, 'think': 200, 'tools': 1})
            time.sleep(1.0)
            record['after_a_session'] = c.memory(client.pid)
            if case == 'large':
                built = json.loads((c.RAW / 'build_db.json').read_text())
                engine.read_session({'contextId': built['session']})
                time.sleep(1.0)
                record['after_reading_500_turns'] = c.memory(client.pid)
            engine.close()
            time.sleep(2.0)
            record['no_client_in_grace'] = c.memory(client.pid)
            record['stopped'] = client.stop()
            c.append(raw('memory'), record)
            print(case, rep, {k: (v or {}).get('Pss') for k, v in record.items() if isinstance(v, dict)}, flush=True)


def grace(reps):
    """(f): how long after its last client leaves the daemon exits, at the grace of 30 s; and how long it takes to
    stop with work in flight (SIGTERM, through its pidfd), with a client attached and idle, and when the last client
    leaves while a run works."""
    import session as sessions
    existing = c.make_base('gexisting')
    for rep in range(reps):
        folders = dict(existing, runtime=c.make_base('grt')['runtime'])
        result = run_client(folders, daemon_options(grace=30))
        pid = daemon_of(result)
        watched = c.Watched(pid)
        watched.wait(60)
        c.append(raw('grace'), {'phase': 'grace', 'case': 'grace 30 s, idle', 'rep': rep,
                                'exit_after_client_exit_s': watched.exited - result['ended'],
                                'exit_after_answer_s': watched.exited - result['began']
                                - relative(result)['client.answered'], 'code': watched.reap()})
        watched.close()
        print('grace30', rep, round(watched.exited - result['ended'], 3), flush=True)
    for rep in range(reps):
        for case in ('idle, one client', 'a run working'):
            client = Attached(dict(existing, runtime=c.make_base('grt')['runtime']))
            task = None
            if case == 'a run working':
                engine = client.engine
                from src import chat_run
                task = engine.send(chat_run.send_params(sessions.settings(engine), 'Work.\nWP58 n=3000 rate=50', ()))
                time.sleep(3.0)
            began = c.now()
            client.watched.signal(signal.SIGTERM)
            client.watched.wait(40)
            took = client.watched.exited - began
            stopped = client.stop(how='none')
            c.append(raw('grace'), {'phase': 'grace', 'case': 'SIGTERM, ' + case, 'rep': rep, 'exit_s': took,
                                    'stopped': stopped})
            print('term', case, rep, round(took, 3), flush=True)
    for rep in range(min(reps, 3)):
        client = Attached(dict(existing, runtime=c.make_base('grt')['runtime']), grace=30)
        engine = client.engine
        from src import chat_run
        engine.send(chat_run.send_params(sessions.settings(engine), 'Work.\nWP58 n=250 rate=50', ()))
        time.sleep(1.0)
        engine.close()
        left = c.now()
        client.watched.wait(60)
        produced = [line['t'] for line in client.marks() if line['what'] == 'produce_last']
        c.append(raw('grace'), {'phase': 'grace', 'case': 'last client left while a run worked', 'rep': rep,
                                'exit_after_leaving_s': client.watched.exited - left,
                                'exit_after_last_piece_s': client.watched.exited - produced[-1] if produced else None,
                                'stopped': client.stop(how='none')})
        print('alone', rep, flush=True)


def takeover(reps):
    """(g): an earlier version's daemon, idle; a window of a later version: from its start to its context ready."""
    for rep in range(reps):
        folders = c.make_base('takeover')
        old = run_client(folders, daemon_options(grace=600, version='0.0-test'))
        old_pid = daemon_of(old)
        watched = c.Watched(old_pid)
        time.sleep(1.0)
        result = run_client(folders, daemon_options(version='0.1-test'), version='0.1-test', script='wwindow.py')
        new_pid = daemon_of(result)
        watched.wait(45)
        marks = relative(result)
        old_exit = watched.exited - result['began'] if watched.exited else None
        c.append(raw('takeover'), {'phase': 'takeover', 'rep': rep, 'code': result['code'], 'marks': marks,
                                   'old_exit_s': old_exit, 'old_code': watched.reap(), 'out': result['out'],
                                   'err': result['err'][-800:], 'new_daemon': new_pid != old_pid,
                                   'new_end': stop_daemon(new_pid)})
        watched.close()
        print(rep, result['code'], round(marks.get('window.ready') or -1, 3), old_exit, flush=True)


def probe(reps):
    """E11: a stand-in `tureen mcp` started with pipes, the probe written at once; spawn to the first byte of its
    answer. Two designs (`wprobe.py`), with no daemon and with one running."""
    import select
    line = (json.dumps({'jsonrpc': '2.0', 'id': 0, 'method': 'server/discover', 'params': {}}) + '\n').encode()
    existing = c.make_base('pexisting')
    warmup = run_client(existing, daemon_options())
    stop_daemon(daemon_of(warmup))

    def once(folders, design, case, rep):
        trace = os.path.join(folders['base'], f'trace-{time.monotonic_ns()}.jsonl')
        env = c.child_env(folders, trace)
        began = c.now()
        process = subprocess.Popen([PY, str(HERE / 'wprobe.py'), design, folders['runtime'], folders['data'],
                                    *daemon_options()], env=env, cwd=str(c.ROOT), stdin=subprocess.PIPE,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        watched = c.Watched(process.pid, process)
        process.stdin.write(line)
        process.stdin.flush()
        poller = select.poll()
        poller.register(process.stdout, select.POLLIN)
        first = None
        if poller.poll(30000):
            first = c.now() - began
        answer = process.stdout.readline()
        process.stdin.close()
        try:
            process.wait(60)
        except subprocess.TimeoutExpired:
            watched.signal(signal.SIGKILL)
            process.wait()
        err = process.stderr.read().decode()[-800:]
        process.stdout.close()
        process.stderr.close()
        watched.wait(5)
        marks = c.read_trace(trace)
        daemon = c.first(marks, 'exec', 'daemon')
        record = {'phase': 'probe', 'design': design, 'case': case, 'rep': rep, 'first_byte_s': first,
                  'answer': answer.decode()[:200], 'code': process.returncode, 'err': err,
                  'marks': {f"{m['who']}.{m['what']}": m['t'] - began for m in marks},
                  'exit_s': watched.exited - began if watched.exited else None}
        watched.close()
        if daemon is not None:
            record['daemon_end'] = stop_daemon(daemon['pid'])
        c.append(raw('probe'), record)
        print(design, case, rep, first, flush=True)

    for rep in range(reps):
        for design in ('first', 'after'):
            once(dict(existing, runtime=c.make_base('prt')['runtime']), design, 'no daemon, existing', rep)
            once(large_folders('plarge'), design, 'no daemon, large', rep)
    folders = dict(existing, runtime=c.make_base('prt')['runtime'])
    starter = run_client(folders, daemon_options(grace=600))
    pid = daemon_of(starter)
    time.sleep(1.0)
    for rep in range(reps):
        for design in ('first', 'after'):
            once(folders, design, 'daemon running', rep)
    c.append(raw('probe'), {'phase': 'probe', 'stopped': stop_daemon(pid, 'term')})


CASES = [('short, as fast as possible', {'n': 50, 'rate': 0}, 1.0),
         ('short, 50 tokens/s', {'n': 50, 'rate': 50}, 1.0),
         ('long, as fast as possible', {'n': 3000, 'rate': 0}, 1.0),
         ('long, 50 tokens/s', {'n': 3000, 'rate': 50}, 0.6),
         ('thinking then text, 50 tokens/s', {'n': 300, 'rate': 50, 'think': 200}, 0.6),
         ('tool call, as fast as possible', {'n': 300, 'rate': 0, 'think': 200, 'tools': 1}, 1.0),
         ('tool call, 50 tokens/s', {'n': 300, 'rate': 50, 'think': 200, 'tools': 1}, 0.6)]


def session_phase(reps):
    """Part 3: a session over the real socket against the same in process. `reps` turns of each case (fewer for
    the slow ones), the long turn at 50 tokens/s joined by a second reader at 30 s; then replays."""
    import session as sessions
    import scripted

    def play(mode, engine, daemon_pid, marks, joiner):
        plain, tools = sessions.settings(engine), sessions.settings(engine, tools=True)
        long_tasks = []
        for name, spec, share in CASES:
            for rep in range(max(1, round(reps * share))):
                join = 30.0 if spec['n'] == 3000 and spec['rate'] == 50 else None
                result = sessions.turn(engine, tools if spec.get('tools') else plain, dict(spec),
                                       daemon_pid=daemon_pid, marks=marks, join_at=join, joiner=joiner)
                if spec['n'] == 3000:
                    long_tasks.append(result['task'])
                c.append(raw('session'), {'phase': 'session', 'mode': mode, 'case': name, 'rep': rep, **result})
                print(mode, name, rep, round(result.get('first_piece_s', -1), 4), round(result['closed_s'], 3),
                      flush=True)
        return long_tasks

    folders = c.make_base('session')
    client = Attached(folders)
    from src.engine.client import EngineClient  # noqa: F401
    long_tasks = play('socket', client.engine, client.pid, client.marks, client.connection)
    for task_id in long_tasks:
        began = c.now()
        other = client.connection()
        opened = c.now() - began
        result = sessions.replay(other, task_id)
        other.close()
        c.append(raw('session'), {'phase': 'session', 'mode': 'socket', 'case': 'replay of a finished long turn, '
                                  'on a new connection', 'connect_s': opened, **result})
    c.append(raw('session'), {'phase': 'session', 'mode': 'socket', 'stopped': client.stop()})
    from host_kit import MemoryKeys
    from provider_fixture import provider_patch
    from scripted import scripted_chat
    from src.runtime import Runtime
    found = []
    scripted.MARK[0] = lambda what, **fields: found.append({'what': what, 't': c.now(), **fields})
    patches = [provider_patch('list_models', return_value=['test']),
               provider_patch('show_model', return_value={'capabilities': ['completion']}),
               provider_patch('chat', side_effect=scripted_chat)]
    for patch_ in patches:
        patch_.start()
    inner = c.make_base('inproc')
    runtime = Runtime(inner['data'], credentials=MemoryKeys()).start()
    try:
        engine = runtime.engine
        long_tasks = play('in process', engine, None, lambda: list(found), lambda: engine)
        for task_id in long_tasks:
            c.append(raw('session'), {'phase': 'session', 'mode': 'in process',
                                      'case': 'replay of a finished long turn', **sessions.replay(engine, task_id)})
    finally:
        runtime.stop()
        for patch_ in patches:
            patch_.stop()


def clean(_reps):
    """Remove `_build/wp58_out` (the large folder, the bytecode cache and every base), after checking no process
    of the experiment is left."""
    left = c.leftovers([str(c.OUT)])
    c.append(raw('clean'), {'phase': 'clean', 'left': left, 'real_folders_seen': c.check_real_untouched()})
    if left:
        print('LEFT', left)
        return
    shutil.rmtree(c.OUT, ignore_errors=True)
    print('removed', c.OUT)


PHASES = {'setup': setup, 'cold': cold, 'warm': warm, 'window': window, 'calls': calls, 'memory': memory_phase,
          'grace': grace, 'takeover': takeover, 'probe': probe, 'session': session_phase, 'clean': clean}


def main(argv):
    signal.alarm(ALARM)
    c.become_subreaper()
    phase = argv[0]
    reps = int(argv[1]) if len(argv) > 1 else 10
    if not os.path.exists('/.flatpak-info'):
        print('Run inside `flatpak build _flatpak`.', file=sys.stderr)
        return 2
    os.chdir(str(c.ROOT))
    began = time.time()
    PHASES[phase](reps)
    left = c.leftovers([str(c.OUT)])
    c.append(raw('runs'), {'phase': phase, 'reps': reps, 'began': began, 'ended': time.time(), 'left': left})
    if left:
        print('PROCESSES LEFT:', left, file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
