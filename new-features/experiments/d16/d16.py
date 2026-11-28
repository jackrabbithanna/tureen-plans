#!/usr/bin/env python3
"""D16: drawing a replayed session in GTK 4, and the floor for attaching to a daemon.

    python3 d16.py run OUT.jsonl --work DIR [--parts a,b] [--display N]
    python3 d16.py report OUT.jsonl

Standard library only; part A's child (`gtk_bench.py`) needs PyGObject and GTK 4.

Part A starts its own `gtk4-broadwayd` on an unused display number (never :97),
bound to 127.0.0.1, and runs each case of `gtk_bench.py` against it as a new
process. No window reaches the user's screen.

Part B builds a SQLite file in DIR in D13's final layout (its layout B, with
D13's own generator), starts `toy_server.py` on a Unix socket in DIR, and times
clients. The socket is named by a relative path, with DIR as the working
directory, because a Unix socket's path must be under 108 bytes.

Safety. Everything started here ends by itself: the GTK child at its own
deadline, the toy server at its own deadline or when asked over the socket,
and broadwayd when this script ends (the kernel sends it SIGTERM if its parent
dies: PR_SET_PDEATHSIG). The only signals this script sends are to the PID of
the broadwayd it started, and, through `subprocess`'s timeout, to the PID of a
GTK child that overran. It never signals a group. It never opens Tureen's data.
DIR is emptied of what the script made at the end.
"""
import ctypes
import importlib.util
import json
import os
import platform
import random
import signal
import socket
import sqlite3
import statistics
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
D13 = os.path.join(HERE, '..', 'd13', 'd13.py')
PYTHON = sys.executable
SIZES = (100, 500, 2000)
SHAPES = ('plain', 'thinking', 'tool')
PING_RUNS = 30
READ_RUNS = 7
GTK_RUNS = 3
GTK_TIMEOUT = 460
MIN_FREE_MB = 2500

# Only what a replay reads, from D13's final layout (B): keyed by session, the run's ordinal, sequence.
SCHEMA = """
CREATE TABLE sessions(
    id TEXT PRIMARY KEY, kind TEXT NOT NULL, title TEXT NOT NULL,
    is_pinned INTEGER NOT NULL DEFAULT 0, settings TEXT NOT NULL DEFAULT '{}',
    created_at REAL NOT NULL, updated_at REAL NOT NULL);
CREATE TABLE runs(
    id TEXT PRIMARY KEY,
    session_id TEXT NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    ordinal INTEGER NOT NULL, kind TEXT NOT NULL, state TEXT NOT NULL,
    status_message TEXT, generation INTEGER NOT NULL DEFAULT 1,
    last_sequence INTEGER NOT NULL DEFAULT 0, request TEXT NOT NULL, usage TEXT, tid TEXT,
    created_at REAL NOT NULL, updated_at REAL NOT NULL, finished_at REAL,
    UNIQUE(session_id, ordinal));
CREATE TABLE run_events_b(
    session_id TEXT NOT NULL, ordinal INTEGER NOT NULL,
    sequence INTEGER NOT NULL, stretch_id TEXT NOT NULL, type TEXT NOT NULL,
    at REAL NOT NULL, event TEXT NOT NULL, content TEXT,
    PRIMARY KEY(session_id, ordinal, sequence),
    FOREIGN KEY(session_id, ordinal) REFERENCES runs(session_id, ordinal) ON DELETE CASCADE) WITHOUT ROWID;
"""


def load_d13():
    spec = importlib.util.spec_from_file_location('d13', D13)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def fill(path):
    """Nine sessions written a few turns at a time, in turn with each other, as D13 wrote them."""
    d13 = load_d13()
    rng = random.Random(13)
    conn = sqlite3.connect(path)
    conn.execute('PRAGMA journal_mode = WAL')
    conn.execute('PRAGMA synchronous = NORMAL')
    conn.executescript(SCHEMA)
    sessions, now = [], time.time()
    for size in SIZES:
        for shape in SHAPES:
            entry = {'session': d13.new_id(), 'shape': shape, 'turns': size, 'events': 0, 'log_bytes': 0, 'done': 0}
            conn.execute('INSERT INTO sessions VALUES(?,?,?,0,?,?,?)', (entry['session'], 'chat', f'{shape} {size}', '{}', now, now))
            sessions.append(entry)
    conn.commit()
    unfinished = list(sessions)
    while unfinished:
        entry = rng.choices(unfinished, weights=[e['turns'] - e['done'] for e in unfinished])[0]
        session = entry['session']
        conn.execute('BEGIN')
        for _ in range(min(rng.randint(1, 8), entry['turns'] - entry['done'])):
            entry['done'] += 1
            ordinal = entry['done']
            run, stretch, record, usage, events, _messages = d13.build_turn(rng, session, entry['shape'], 'qwen3.5:0.8b')
            conn.execute('INSERT INTO runs(id,session_id,ordinal,kind,state,generation,last_sequence,request,usage,tid,created_at,updated_at,finished_at)'
                         " VALUES(?,?,?,'chat','TASK_STATE_COMPLETED',4,?,?,?,NULL,?,?,?)",
                         (run, session, ordinal, len(events), json.dumps(record), json.dumps(usage), now, now, now))
            for sequence, (kind, event, content) in enumerate(events, 1):
                encoded = json.dumps(event, separators=(',', ':'))
                entry['events'] += 1
                entry['log_bytes'] += len(encoded) + len(content or '')
                conn.execute('INSERT INTO run_events_b VALUES(?,?,?,?,?,?,?,?)', (session, ordinal, sequence, stretch, kind, now, encoded, content))
        conn.commit()
        if entry['done'] == entry['turns']:
            unfinished.remove(entry)
    for entry in sessions:
        del entry['done']
    conn.execute('PRAGMA wal_checkpoint(TRUNCATE)')
    conn.execute('PRAGMA journal_mode = DELETE')
    conn.close()
    return sessions


def machine_state():
    with open('/proc/meminfo') as handle:
        memory = {line.split(':')[0]: int(line.split()[1]) // 1024 for line in handle}
    return {'load': os.getloadavg()[0], 'mem_available_mb': memory['MemAvailable'], 'swap_free_mb': memory['SwapFree']}


def timed(command, cwd):
    """Start a process; seconds until its first line of output, and until it has ended."""
    begun = time.perf_counter()
    process = subprocess.Popen(command, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    line = process.stdout.readline()
    answered = time.perf_counter()
    rest, errors = process.communicate()
    ended = time.perf_counter()
    return {'first_ms': (answered - begun) * 1000, 'exit_ms': (ended - begun) * 1000, 'code': process.returncode,
            'line': line.decode().strip(), 'rest': rest.decode(), 'stderr': errors.decode()[-300:]}


def summary(values):
    return {'median_ms': round(statistics.median(values), 1), 'min_ms': round(min(values), 1), 'max_ms': round(max(values), 1),
            'all_ms': [round(v, 1) for v in values]}


def rpc(cwd, method):
    """One request to the toy server from this process. Returns the result, or None if nothing listens."""
    here = os.getcwd()
    os.chdir(cwd)
    try:
        client = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        client.settimeout(5)
        try:
            client.connect('s.sock')
        except (FileNotFoundError, ConnectionRefusedError):
            return None
        client.sendall((json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': method}) + '\n').encode())
        reply = client.makefile('rb').readline()
        client.close()
        return json.loads(reply)['result'] if reply else None
    finally:
        os.chdir(here)


def wait_for(condition, seconds):
    limit = time.monotonic() + seconds
    while time.monotonic() < limit:
        if condition():
            return True
        time.sleep(0.005)
    return False


def stop_server(work):
    """Ask the toy server to exit, and wait until its socket is gone."""
    rpc(work, 'shutdown')
    return wait_for(lambda: not os.path.exists(os.path.join(work, 's.sock')), 10)


def part_b(work, record):
    script = lambda name: os.path.join(HERE, name)
    sock, db = os.path.join(work, 's.sock'), os.path.join(work, 'd16.db')
    started = time.perf_counter()
    sessions = fill(db)
    record(part='B', what='database', fill_seconds=round(time.perf_counter() - started, 1), db_bytes=os.path.getsize(db),
           where=os.popen(f"df --output=fstype '{work}' | tail -1").read().strip(), sessions=sessions)
    print('database built', flush=True)

    # ---- B1: the floor for a command attaching to a running daemon -------------------------
    server = subprocess.Popen([PYTHON, script('toy_server.py'), 's.sock', '--db', 'd16.db', '--deadline', '1500'], cwd=work)
    if not wait_for(lambda: rpc(work, 'ping') == 'pong', 10):
        raise SystemExit('the toy server did not come up')
    for flags in (['-I', '-S'], []):
        for name in (None, 'ping_min.py', 'ping_json.py', 'ping_cli.py'):
            command = [PYTHON] + flags + (['-c', 'pass'] if name is None else [script(name), 's.sock'])
            runs = [timed(command, work) for _ in range(PING_RUNS)]
            bad = [r for r in runs if r['code'] != 0 or (name and 'pong' not in r['line'])]
            record(part='B1', flags=' '.join(flags) or '(none)', client=name or '-c pass', runs=len(runs), failed=len(bad),
                   first_answer=summary([r['first_ms'] for r in runs]), to_exit=summary([r['exit_ms'] for r in runs]),
                   example_failure=bad[0] if bad else None, **machine_state())
            print('B1', flags, name, flush=True)

    # ---- B3: a session's history over the socket, against reading the file directly --------
    cases = (('direct', 'all', None), ('socket', 'all', 'py'), ('socket', 'all', 'sql'), ('socket', 'paged', 'py'),
             ('direct', 'page', None), ('socket', 'page', 'py'))
    for entry in sessions:
        for mode, what, quote in cases:
            command = [PYTHON, script('hist_client.py'), mode, 'd16.db' if mode == 'direct' else 's.sock', entry['session'], what] + ([quote] if quote else [])
            runs, walls, failed = [], [], 0
            for _ in range(READ_RUNS):
                out = timed(command, work)
                if out['code'] != 0:
                    failed += 1
                    record(part='B3', failure=out, shape=entry['shape'], turns=entry['turns'], mode=mode, read=what)
                    continue
                runs.append(json.loads(out['line']))
                walls.append(out['exit_ms'])
            if not runs:
                continue
            record(part='B3', shape=entry['shape'], turns=entry['turns'], mode=mode, read=what, quote=quote, runs=len(runs), failed=failed,
                   events=runs[0]['events'], items=runs[0]['items'], bytes=runs[0]['bytes'], requests=runs[0]['requests'],
                   total=summary([r['total_ms'] for r in runs]), first_event=summary([r['open_ms'] + r['first_event_ms'] for r in runs]),
                   same_connection=summary([r['again_ms'] for r in runs]), imports=summary([r['import_ms'] for r in runs]),
                   whole_process_with_two_repeat_reads=summary(walls), **machine_state())
            print('B3', entry['shape'], entry['turns'], mode, what, quote, flush=True)
    stopped = stop_server(work)
    server.wait(10)
    record(part='B', what='server stopped by request', socket_gone=stopped, exit_code=server.returncode)

    # ---- B2: the client finds no server and starts one -------------------------------------
    for flags in (['-I', '-S'], []):
        for label, options in (('no database', []), ('opens the database', ['--db', 'd16.db'])):
            runs, left = [], 0
            for _ in range(PING_RUNS):
                if os.path.exists(sock):
                    raise SystemExit('a socket was left behind')
                out = timed([PYTHON] + flags + [script('attach_client.py'), 's.sock', script('toy_server.py'), 's.sock', '--deadline', '30'] + options, work)
                runs.append(out)
                if not stop_server(work):
                    left += 1
                    wait_for(lambda: not os.path.exists(sock), 40)  # its own deadline will take it
            bad = [r for r in runs if r['code'] != 0 or '"started_server": true' not in r['line']]
            record(part='B2', flags=' '.join(flags) or '(none)', server=label, runs=len(runs), failed=len(bad), not_stopped_by_request=left,
                   first_answer=summary([r['first_ms'] for r in runs]), example_failure=bad[0] if bad else None, **machine_state())
            print('B2', flags, label, flush=True)
    record(part='B', what='end', socket_left=os.path.exists(sock))
    for name in ('d16.db', 'd16.db-wal', 'd16.db-shm', 's.sock'):
        if os.path.exists(os.path.join(work, name)):
            os.unlink(os.path.join(work, name))


def free_display(wanted):
    runtime = os.environ.get('XDG_RUNTIME_DIR', f'/run/user/{os.getuid()}')
    for number in ([wanted] if wanted else []) + list(range(83, 96)):
        if number == 97 or os.path.exists(os.path.join(runtime, f'broadway{number + 1}.socket')):
            continue
        probe = socket.socket()
        try:
            probe.bind(('127.0.0.1', 8080 + number))
        except OSError:
            continue
        finally:
            probe.close()
        return number, os.path.join(runtime, f'broadway{number + 1}.socket')
    raise SystemExit('no free display number')


def die_with_parent():
    ctypes.CDLL(None).prctl(1, signal.SIGTERM)  # PR_SET_PDEATHSIG


def part_a(record, wanted):
    number, display_socket = free_display(wanted)
    broadway = subprocess.Popen(['gtk4-broadwayd', '--address', '127.0.0.1', f':{number}'], preexec_fn=die_with_parent,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        if not wait_for(lambda: os.path.exists(display_socket), 10):
            raise SystemExit('broadwayd did not come up')
        env = {k: v for k, v in os.environ.items() if k not in ('DISPLAY', 'WAYLAND_DISPLAY')}
        env.update(GDK_BACKEND='broadway', BROADWAY_DISPLAY=f':{number}', PYTHONDONTWRITEBYTECODE='1')
        record(part='A', what='display', display=f':{number}', broadwayd_pid=broadway.pid)
        plan = []
        for labels in ('default', 'width_chars'):
            for turns in SIZES:
                for approach in ('listview', 'box', 'box_chunked', 'listview_paged'):
                    plan += [(approach, turns, 'end', labels)] * GTK_RUNS
                for approach in ('box_chunked', 'listview_paged'):
                    plan.append((approach, turns, 'up', labels))
        for approach, turns, anchor, labels in plan:
            before = machine_state()
            if before['mem_available_mb'] < MIN_FREE_MB:
                record(part='A', approach=approach, turns=turns, anchor=anchor, labels=labels, skipped='little memory available', **before)
                continue
            command = [PYTHON, os.path.join(HERE, 'gtk_bench.py'), approach, str(turns), '--anchor', anchor, '--labels', labels]
            try:
                out = subprocess.run(command, env=env, capture_output=True, text=True, timeout=GTK_TIMEOUT)
                lines = [line for line in out.stdout.splitlines() if line.startswith('{')]
                entry = json.loads(lines[-1]) if lines else {'part': 'A', 'approach': approach, 'turns': turns, 'anchor': anchor, 'labels': labels,
                                                             'finished': False, 'code': out.returncode, 'stderr': out.stderr[-400:]}
            except subprocess.TimeoutExpired:
                entry = {'part': 'A', 'approach': approach, 'turns': turns, 'anchor': anchor, 'labels': labels, 'finished': False, 'timed_out': True}
            entry.update(load_before=before['load'], mem_available_before_mb=before['mem_available_mb'])
            record(**entry)
            print('A', approach, turns, anchor, labels, entry.get('finished'), entry.get('first_frame_ms'), flush=True)
    finally:
        broadway.terminate()  # by its own PID
        try:
            broadway.wait(10)
        except subprocess.TimeoutExpired:
            broadway.kill()
            broadway.wait(10)
        left = os.path.exists(display_socket)
        if left:
            os.unlink(display_socket)  # broadwayd leaves its socket file when stopped; it is ours
        record(part='A', what='broadwayd stopped', exit_code=broadway.returncode, socket_left_and_removed=left)


def run(out_path, work, parts, wanted):
    signal.alarm(3 * 3600)  # this script's own deadline
    os.makedirs(work, exist_ok=True)
    with open(out_path, 'w') as out:
        def record(**entry):
            out.write(json.dumps(entry) + '\n')
            out.flush()

        versions = {}
        try:
            probe = subprocess.run([PYTHON, '-c', 'import gi\ngi.require_version("Gtk","4.0")\nfrom gi.repository import Gtk, Pango\n'
                                    'print(Gtk.get_major_version(), Gtk.get_minor_version(), Gtk.get_micro_version(), Pango.version_string(), gi.__version__)'],
                                   capture_output=True, text=True, env=dict(os.environ, GDK_BACKEND='broadway'))
            bits = probe.stdout.split()
            versions = {'gtk': '.'.join(bits[:3]), 'pango': bits[3], 'pygobject': bits[4]}
        except (OSError, IndexError):
            pass
        stat = os.statvfs(work)
        record(what='environment', python=platform.python_version(), executable=PYTHON, sqlite=sqlite3.sqlite_version,
               machine=platform.machine(), kernel=platform.release(), cpus=os.cpu_count(), work_free_mb=stat.f_bavail * stat.f_frsize // 2**20,
               ping_runs=PING_RUNS, read_runs=READ_RUNS, gtk_runs=GTK_RUNS, **versions, **machine_state())
        if 'b' in parts:
            part_b(work, record)
        if 'a' in parts:
            part_a(record, wanted)
        record(what='end', **machine_state())


def report(path):
    entries = [json.loads(line) for line in open(path)]
    median = lambda values: round(statistics.median(values), 1) if values else None
    print('Part A: medians (ms; MB)')
    groups = {}
    for e in entries:
        if e.get('part') == 'A' and 'approach' in e and e.get('finished'):
            groups.setdefault((e['labels'], e['turns'], e['approach'], e['anchor']), []).append(e)
    for key, runs in groups.items():
        pick = lambda field: median([r[field] for r in runs if r.get(field) is not None])
        print(*key, f"n={len(runs)} rows={runs[0]['rows']} build={pick('build_ms')} present={pick('present_call_ms')} first_frame={pick('first_frame_ms')}"
              f" range={min(r['first_frame_ms'] for r in runs)}-{max(r['first_frame_ms'] for r in runs)}"
              f" at_end={pick('at_end_ms')} frame={pick('at_end_on_frame')} by_adj={pick('end_set_by_adjustment_times')} peak_rss={pick('rss_peak_mb')} rss_before={pick('rss_before_mb')}"
              f" set_up={pick('rows_set_up')} pages={pick('pages_loaded')} load_work={pick('load_work_ms')} frame_median={pick('load_frame_ms_median')}"
              f" frame_max={pick('load_frame_ms_max')} first={pick('load_frame_ms_first')} last={pick('load_frame_ms_last')}"
              f" drift={max((r.get('anchor_drift_max_px') or 0) for r in runs)} lost={max((r.get('anchor_out_of_view_frames') or 0) for r in runs)}")
    for e in entries:
        if e.get('part') == 'A' and ('approach' in e and not e.get('finished') or 'what' in e):
            print('A note:', {k: v for k, v in e.items() if k != 'load_frame_ms'})
    print('\nPart B1: first answer, ms (median, min-max); to exit')
    for e in entries:
        if e.get('part') == 'B1':
            f, x = e['first_answer'], e['to_exit']
            print(f"{e['flags']:8} {e['client']:14} {f['median_ms']:6} ({f['min_ms']}-{f['max_ms']})  exit {x['median_ms']}  failed {e['failed']}")
    print('\nPart B2: no server; start one, wait, round trip (ms)')
    for e in entries:
        if e.get('part') == 'B2':
            f = e['first_answer']
            print(f"{e['flags']:8} {e['server']:20} {f['median_ms']:6} ({f['min_ms']}-{f['max_ms']})  failed {e['failed']} not stopped by request {e['not_stopped_by_request']}")
    print('\nPart B3: ms, median (min-max): total | to the first event (direct: the fetch) | same connection')
    for e in entries:
        if e.get('part') == 'B3' and 'total' in e:
            cell = lambda s: f"{s['median_ms']} ({s['min_ms']}-{s['max_ms']})"
            print(f"{e['shape']:8} {e['turns']:5} {e['mode']:6} {e['read']:5} {str(e['quote']):4} events={e['events']:6} bytes={e['bytes']:9} req={e['requests']:3}"
                  f" | {cell(e['total'])} | {cell(e['first_event'])} | {cell(e['same_connection'])}")
    for e in entries:
        if e.get('part') in ('B', 'B3') and ('what' in e or 'failure' in e):
            print('B note:', {k: v for k, v in e.items() if k != 'sessions'})


def main():
    if len(sys.argv) >= 3 and sys.argv[1] == 'report':
        return report(sys.argv[2])
    if len(sys.argv) < 5 or sys.argv[1] != 'run' or '--work' not in sys.argv:
        sys.exit(__doc__)
    option = lambda name, default: sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default
    run(sys.argv[2], os.path.abspath(option('--work', None)), option('--parts', 'a,b').split(','), int(option('--display', '0')) or None)


if __name__ == '__main__':
    main()
