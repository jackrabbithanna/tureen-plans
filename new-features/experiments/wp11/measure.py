#!/usr/bin/env python3
"""WP-11: D13's replay measured again, through the real run store (`src/run_store.py`).

    python3 measure.py run OUT.jsonl [--keep] [--agui-schema PATH]

Run from the repository root inside `flatpak build`, where sqlite_vec is present: the store opens its
connections through `ConnectionProvider`, which loads it. It builds a database with `DatabaseManager`
in `work/` beside this file (on the SD card, as D13 did), writes D13's nine sessions through
`RunDatabase` a few turns at a time in turn with each other, and times reading each one back in new
processes: the whole session (`read_session` and `replay`), and the newest page of 30 runs.

It never opens Tureen's own data and sends no signals. Each child process has a timeout and ends by itself.
"""
import json
import os
import platform
import random
import shutil
import sqlite3
import statistics
import subprocess
import sys
import time
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
WORK = os.path.join(HERE, 'work')
sys.path[:0] = [ROOT, os.path.join(HERE, '..', 'd13')]

from d13 import SHAPES, SIZES, build_turn, cached_pages, drop_cache  # noqa: E402
from src.connections import ConnectionProvider  # noqa: E402
from src.run_store import RunChange, RunDatabase, replay  # noqa: E402

MODES = ('session', 'page30')
COLD_RUNS = 5
WARM_RUNS = 7
CHILD_TIMEOUT = 120


def status(state):
    return {'statusUpdate': {'status': {'state': state}}}


def fill(path):
    """D13's sessions, written through the store: every event, change and content as the engine would."""
    from src.database import DatabaseManager
    rng = random.Random(13)
    db = DatabaseManager(path)
    runs = db.runs
    sessions, now = [], time.time()
    for size in SIZES:
        for shape in SHAPES:
            entry = {'session': runs.create_session(str(uuid.uuid4()), 'chat', f'{shape} {size}', at=now)['id'],
                     'shape': shape, 'turns': size, 'events': 0, 'log_bytes': 0, 'done': 0}
            sessions.append(entry)
    unfinished = list(sessions)
    while unfinished:
        entry = rng.choices(unfinished, weights=[e['turns'] - e['done'] for e in unfinished])[0]
        for _ in range(min(rng.randint(1, 8), entry['turns'] - entry['done'])):
            entry['done'] += 1
            run, stretch, record, usage, events, _messages = build_turn(rng, entry['session'], entry['shape'], 'qwen3.5:0.8b')
            runs.start_run(entry['session'], run, 'chat', record, status('TASK_STATE_SUBMITTED'))
            runs.record_change(run, RunChange({'messageUpdate': {'taskId': run}}))
            for kind, event, content in events:
                change = None
                if kind == 'RUN_STARTED':
                    change = RunChange(status('TASK_STATE_WORKING'), 'TASK_STATE_WORKING')
                elif kind == 'RUN_FINISHED':
                    change = RunChange(status('TASK_STATE_COMPLETED'), 'TASK_STATE_COMPLETED', usage=usage)
                sequence, _generation = runs.append_event(run, stretch, event, change=change)
                if content is not None:
                    runs.set_content(run, sequence, content)
                entry['events'] += 1
                entry['log_bytes'] += len(json.dumps(event, separators=(',', ':'))) + len(content or '')
        if entry['done'] == entry['turns']:
            unfinished.remove(entry)
    for entry in sessions:
        del entry['done']
    with db.connections.connection() as conn:
        try:
            sizes = dict(conn.execute('SELECT name, sum(pgsize) FROM dbstat GROUP BY name').fetchall())
        except sqlite3.Error:
            sizes = None
        conn.execute('PRAGMA wal_checkpoint(TRUNCATE)')
    db.close()
    return sessions, sizes


def read_once(runs, session, mode):
    """Read a session back through the store. Returns seconds to read, seconds to replay, runs, items sent."""
    start = time.perf_counter()
    read, _before = runs.read_session(session, limit=30 if mode == 'page30' else None)
    fetched = time.perf_counter()
    sent = [item for run in read for item in replay(run['events'])]
    done = time.perf_counter()
    return fetched - start, done - fetched, len(read), len(sent)


def child(path, session, mode):
    """One new process: open the store's connection, read once, then twice more on the same connection."""
    start = time.perf_counter()
    provider = ConnectionProvider(path)
    runs = RunDatabase(provider)
    with provider.connection():
        opened = time.perf_counter() - start
        first = read_once(runs, session, mode)
        again = [read_once(runs, session, mode) for _ in range(2)]
    provider.close()
    print(json.dumps({'open': opened, 'read': first[0], 'replay': first[1], 'runs': first[2], 'items': first[3],
                      'again': min(a[0] + a[1] for a in again)}))


def measure(path, session, mode, cold):
    if cold:
        drop_cache(path)
    left = cached_pages(path) if cold else None
    out = subprocess.run([sys.executable, os.path.abspath(__file__), 'read', path, session, mode],
                         capture_output=True, text=True, check=True, timeout=CHILD_TIMEOUT)
    result = json.loads(out.stdout)
    result['pages_cached_before'] = left
    return result


def validate(path, sessions, schema_path):
    """Check what replay yields for the first 20 runs of each session against AG-UI's schema."""
    try:
        import jsonschema
    except ImportError:
        return {'checked': 0, 'why': 'jsonschema not installed'}
    if not schema_path or not os.path.exists(schema_path):
        return {'checked': 0, 'why': 'no schema file given'}
    with open(schema_path) as stream:
        validator = jsonschema.Draft202012Validator(json.load(stream))
    provider = ConnectionProvider(path)
    runs, checked, bad = RunDatabase(provider), 0, []
    for entry in sessions:
        read, _before = runs.read_session(entry['session'])
        for run in read[:20]:
            for _sequence, event in replay(run['events']):
                checked += 1
                errors = [e.message for e in validator.iter_errors(event)]
                if errors:
                    bad.append({'type': event['type'], 'errors': errors[:2]})
    provider.close()
    return {'checked': checked, 'bad': len(bad), 'examples': bad[:3]}


def main():
    if len(sys.argv) >= 5 and sys.argv[1] == 'read':
        child(sys.argv[2], sys.argv[3], sys.argv[4])
        return
    if len(sys.argv) < 3 or sys.argv[1] != 'run':
        sys.exit(__doc__)
    out_path, keep = sys.argv[2], '--keep' in sys.argv
    schema_path = sys.argv[sys.argv.index('--agui-schema') + 1] if '--agui-schema' in sys.argv else None
    if os.path.exists(WORK):
        sys.exit(f'{WORK} exists; remove it first')
    stat = os.statvfs(HERE)
    if stat.f_bavail * stat.f_frsize < 3 * 1024 ** 3:
        sys.exit('less than 3 GB free on this disk')
    os.makedirs(WORK)
    path = os.path.join(WORK, 'tureen.db')
    try:
        with open(out_path, 'w') as out:
            def record(**entry):
                out.write(json.dumps(entry) + '\n')
                out.flush()

            started = time.perf_counter()
            sessions, sizes = fill(path)
            stat = os.statvfs(WORK)
            record(what='environment', python=platform.python_version(), sqlite=sqlite3.sqlite_version,
                   machine=platform.machine(), kernel=platform.release(), fincore=bool(shutil.which('fincore')),
                   fill_seconds=round(time.perf_counter() - started, 1), db_bytes=os.path.getsize(path),
                   free_bytes=stat.f_bavail * stat.f_frsize, cold_runs=COLD_RUNS, warm_runs=WARM_RUNS)
            record(what='table_bytes', sizes=sizes)
            record(what='validation', **validate(path, sessions, schema_path))
            for entry in sessions:
                record(what='session', **entry)
                for mode in MODES:
                    for cold in (True, False):
                        runs = [measure(path, entry['session'], mode, cold) for _ in range(COLD_RUNS if cold else WARM_RUNS)]
                        total = [r['open'] + r['read'] + r['replay'] for r in runs]
                        record(what='read', shape=entry['shape'], turns=entry['turns'], mode=mode,
                               cache='dropped' if cold else 'warm', runs=runs[0]['runs'], items=runs[0]['items'],
                               total_ms=round(statistics.median(total) * 1000, 1),
                               min_ms=round(min(total) * 1000, 1), max_ms=round(max(total) * 1000, 1),
                               open_ms=round(statistics.median(r['open'] for r in runs) * 1000, 1),
                               read_ms=round(statistics.median(r['read'] for r in runs) * 1000, 1),
                               replay_ms=round(statistics.median(r['replay'] for r in runs) * 1000, 1),
                               same_connection_ms=round(statistics.median(r['again'] for r in runs) * 1000, 1),
                               pages_cached_before=[r['pages_cached_before'] for r in runs] if cold else None)
                        print(entry['shape'], entry['turns'], mode, 'dropped' if cold else 'warm', flush=True)
    finally:
        if not keep:
            shutil.rmtree(WORK)


if __name__ == '__main__':
    main()
