"""WP-200 part B: a read-only reader beside a writer, with plain `sqlite3` (standard library only), on fresh copies
of the SMALL database `_build/wp200/smoke/tureen.db` under `_build/wp200/b/`, one per case, removed after it. It
refuses to start under 300 MB free; each writer stops under 250 MB free, at 20,000 messages, or with a -wal over
100 MB, and in any case SECONDS + 30 s after it starts. Run in either place, from the repository root:

    flatpak build _flatpak python3 -B docs/new-features/experiments/wp200/beside_writer.py sandbox
    python3 -B docs/new-features/experiments/wp200/beside_writer.py native

Parts (raw output: `raw/beside-<where>.json`):

  live    The reader (this process) searches in a loop while a writer PROCESS (`… writer`) writes as the daemon
          does: WAL, synchronous=NORMAL, busy timeout 5000, foreign keys on, wal_autocheckpoint left at its default;
          transactions (BEGIN IMMEDIATE) of 1 to 20 messages mostly, some of 100 to 300, a few of 500 to 1,000,
          each a session, its run, its messages, their `title_search` and `message_search` rows, and a counter row;
          every 25th transaction a checkpoint, PASSIVE, RESTART and TRUNCATE in turn. Reader cases: one connection
          kept (`keep`), a new connection for each search (`new`), and a new connection each time while the writer
          also opens and closes ITS connection around every transaction (`close`: the last close removes -wal and
          -shm). Busy timeouts 0, 250 and 1000 ms. Each read is one read transaction: the counter, the newest batch's
          title and its messages counted by a token only that batch has (torn if they disagree with the counter),
          then the reader's two queries (titles, then user/assistant messages, limit 10) for a word of the batches
          or a common word. Stale: a read that began after a later batch's commit had returned yet saw an older one.
  files   Read-only opens of: a cleanly closed database (no -wal, no -shm); -wal present, -shm absent; and in a
          folder the reader may not write to (chmod 555, restored after): with -wal and -shm present (writable
          files, then read-only files), with them absent, with -wal only, and beside a live writer. `immutable=1`
          is tried in each only to record what it does. Each says what worked or the error, which files exist after,
          and their checksums before and after (which files a read changes)."""
import hashlib
import json
import os
import random
import shutil
import sqlite3
import stat
import statistics
import subprocess
import sys
import time
from urllib.parse import quote

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
# Everything here uses the small database `make_db.py` makes with WP200_SMOKE=1 (same schema, 20 sessions, 980
# messages, 5.6 MB): never the large one (see results.md).
SMALL = os.path.join(ROOT, '_build', 'wp200', 'smoke', 'tureen.db')
WORK = os.path.join(ROOT, '_build', 'wp200', 'b')
sys.path.insert(0, HERE)
import reader  # noqa: E402

SECONDS = float(os.environ.get('WP200_SECONDS', '20'))
# Hard caps of each writer: messages in all, and seconds (SECONDS + 30 at most).
MAX_ROWS = 20000
WORDS = open(os.path.join(HERE, 'words.txt')).read().split()[:3000]
COMMON = os.environ.get('WP200_COMMON', 'model')


def checksum(path):
    if not os.path.exists(path):
        return None
    with open(path, 'rb') as file:
        return hashlib.sha256(file.read()).hexdigest()[:16]


def files_of(db):
    return {suffix or 'db': checksum(db + suffix) for suffix in ('', '-wal', '-shm', '-journal')}


def listing(folder):
    return sorted(os.listdir(folder))


# The writer, a process of its own.

def writer(db, stop, out, mode):
    """Write until `stop` exists or the deadline; `mode` 'keep' holds one connection, 'close' opens and closes one
    around each transaction. Writes its log to `out` as JSON."""
    rng = random.Random(7)
    deadline = time.monotonic() + SECONDS + 30

    def connect():
        conn = sqlite3.connect(db, timeout=5.0, isolation_level=None)
        conn.execute('PRAGMA foreign_keys = ON')
        conn.execute('PRAGMA journal_mode = WAL')
        conn.execute('PRAGMA synchronous = NORMAL')
        return conn

    conn = connect()
    n = conn.execute('SELECT n FROM wp_counter WHERE id=1').fetchone()[0]
    log = {'commits': [], 'errors': [], 'checkpoints': [], 'tx_ms': [], 'begin_ms': [], 'commit_ms': [], 'sizes': [],
           'opens': 0, 'open_ms': []}
    ready = out + '.ready'
    open(ready, 'w').close()
    while not os.path.exists(stop) and time.monotonic() < deadline:
        if free_mb(os.path.dirname(db)) < 250:
            log['errors'].append((time.monotonic(), 'stopped', 'disk', 'under 250 MB free'))
            break
        if sum(log['sizes']) >= MAX_ROWS:
            log['stopped'] = 'row cap'
            break
        if os.path.exists(db + '-wal') and os.path.getsize(db + '-wal') > 100 * 1024 * 1024:
            log['errors'].append((time.monotonic(), 'stopped', 'wal', 'over 100 MB'))
            break
        draw = rng.random()
        size = rng.randint(500, 1000) if draw < 0.02 else rng.randint(100, 300) if draw < 0.10 else rng.randint(1, 20)
        if mode == 'close' and conn is None:
            opening = time.monotonic()
            try:
                conn = connect()
            except sqlite3.Error as error:
                log['errors'].append((time.monotonic(), 'open', type(error).__name__, str(error)))
                time.sleep(0.01)
                continue
            log['open_ms'].append(round((time.monotonic() - opening) * 1000, 2))
            log['opens'] += 1
        began = time.monotonic()
        try:
            conn.execute('BEGIN IMMEDIATE')
            begun = time.monotonic()
            n += 1
            session, run, at = f'wp-{n}', f'wp-run-{n}', time.time()
            token = f'wpb{n}'
            conn.execute("INSERT INTO sessions(id,kind,title,origin,settings,created_at,updated_at) "
                         "VALUES (?,'chat',?,'window','{}',?,?)", (session, f'wpmark batch {token}', at, at))
            conn.execute('INSERT INTO title_search(session_id,title) VALUES (?,?)', (session, f'wpmark batch {token}'))
            conn.execute("INSERT INTO runs(id,session_id,ordinal,kind,state,request,created_at,updated_at) "
                         "VALUES (?,?,1,'chat','TASK_STATE_COMPLETED','{}',?,?)", (run, session, at, at))
            for index in range(size):
                uid = f'{run}-{index}'
                text = 'wpmark ' + token + ' ' + ' '.join(rng.choices(WORDS, k=rng.randint(20, 150)))
                conn.execute("INSERT INTO messages(uid,session_id,run_id,position,role,content) VALUES (?,?,?,?,?,?)",
                             (uid, session, run, index + 1, 'user' if index % 2 == 0 else 'assistant', text))
                conn.execute('INSERT INTO message_search(session_id,message_uid,content) VALUES (?,?,?)',
                             (session, uid, text))
            conn.execute('UPDATE wp_counter SET n=?, size=? WHERE id=1', (n, size))
            committing = time.monotonic()
            conn.execute('COMMIT')
            done = time.monotonic()
            log['commits'].append((n, done))
            log['tx_ms'].append(round((done - began) * 1000, 2))
            log['begin_ms'].append(round((begun - began) * 1000, 2))
            log['commit_ms'].append(round((done - committing) * 1000, 2))
            log['sizes'].append(size)
        except sqlite3.Error as error:
            log['errors'].append((time.monotonic(), 'write', type(error).__name__, str(error)))
            if conn.in_transaction:
                conn.execute('ROLLBACK')
            n -= 1
        if n % 25 == 0:
            kind = ('PASSIVE', 'RESTART', 'TRUNCATE')[(n // 25) % 3]
            began = time.monotonic()
            try:
                result = conn.execute(f'PRAGMA wal_checkpoint({kind})').fetchone()
                log['checkpoints'].append((kind, round((time.monotonic() - began) * 1000, 2), list(result)))
            except sqlite3.Error as error:
                log['errors'].append((time.monotonic(), 'checkpoint ' + kind, type(error).__name__, str(error)))
        if mode == 'close':
            conn.close()
            conn = None
            time.sleep(rng.uniform(0, 0.005))
    if conn is not None:
        conn.close()
    with open(out, 'w') as file:
        json.dump(log, file)


# The reader.

def read_once(conn, query):
    """One read transaction: (n seen, torn, results, ms). Raises what sqlite3 raises."""
    began = time.monotonic()
    conn.execute('BEGIN')
    try:
        n, size = conn.execute('SELECT n, size FROM wp_counter WHERE id=1').fetchone()
        torn = None
        if n:
            token = f'"wpb{n}"'
            titles = conn.execute('SELECT count(*) FROM title_search WHERE title_search MATCH ?', (token,)).fetchone()[0]
            messages = conn.execute('SELECT count(*) FROM message_search WHERE message_search MATCH ?',
                                    (token,)).fetchone()[0]
            beyond = conn.execute('SELECT count(*) FROM sessions WHERE id=?', (f'wp-{n + 1}',)).fetchone()[0]
            if (titles, messages, beyond) != (1, size, 0):
                torn = (n, size, titles, messages, beyond)
        text = reader.expression(query)
        found = [row[0] for row in conn.execute(reader.TITLES, (text, *reader.LISTED, 'window', reader.LIMIT))]
        if len(found) < reader.LIMIT:
            cursor = conn.execute(reader.MESSAGES, (text, *reader.LISTED, 'window'))
            for row in cursor:
                if row[0] not in found:
                    found.append(row[0])
                    if len(found) >= reader.LIMIT:
                        break
            cursor.close()
    finally:
        conn.execute('COMMIT')
    return began, n, torn, len(found), (time.monotonic() - began) * 1000


def free_mb(path):
    disk = os.statvfs(path)
    return disk.f_bavail * disk.f_frsize // (1024 * 1024)


def live_copy(case, timeout_ms):
    """A fresh copy of the SMALL database for one live case, with the counter table added. (The first version ran
    on the large database: a copy of it filled the disk, and an in-place run was stopped by the lead for the same
    reason; see results.md.)"""
    folder = os.path.join(WORK, f'live-{case}-{timeout_ms}')
    os.makedirs(folder)
    db = os.path.join(folder, 'tureen.db')
    shutil.copy(SMALL, db)
    setup = sqlite3.connect(db)
    setup.execute('PRAGMA journal_mode=WAL')
    setup.execute('CREATE TABLE wp_counter(id INTEGER PRIMARY KEY, n INTEGER, size INTEGER)')
    setup.execute('INSERT INTO wp_counter VALUES (1, 0, 0)')
    setup.commit()
    setup.close()
    return db


def live(db, case, timeout_ms, where):
    folder = os.path.dirname(db)
    stop, out = os.path.join(folder, f'stop-{case}-{timeout_ms}'), os.path.join(folder, f'writer-{case}-{timeout_ms}.json')
    process = subprocess.Popen([sys.executable, '-B', os.path.abspath(__file__), 'writer', db, stop, out,
                                'close' if case == 'close' else 'keep'], stdin=subprocess.DEVNULL)
    end = time.monotonic() + 30
    while not os.path.exists(out + '.ready'):
        assert process.poll() is None and time.monotonic() < end, 'the writer did not start'
        time.sleep(0.01)
    reads, errors, torn, opens, wal_seen = [], [], [], [], {'with_wal': 0, 'without_wal': 0}
    conn = reader.open_ro(db, timeout_ms) if case == 'keep' else None
    finish = time.monotonic() + SECONDS
    count = 0
    while time.monotonic() < finish and (count % 500 or free_mb(folder) >= 250):
        query = 'wpmark' if count % 2 == 0 else COMMON
        count += 1
        try:
            if case != 'keep':
                wal_seen['with_wal' if os.path.exists(db + '-wal') else 'without_wal'] += 1
                began = time.monotonic()
                conn = reader.open_ro(db, timeout_ms)
                opens.append((time.monotonic() - began) * 1000)
            started, n, bad, results, ms = read_once(conn, query)
            reads.append((started, n, round(ms, 3), results))
            if bad:
                torn.append(bad)
        except sqlite3.Error as error:
            errors.append((time.monotonic(), type(error).__name__, getattr(error, 'sqlite_errorname', ''), str(error)))
        finally:
            if case != 'keep' and conn is not None:
                conn.close()
                conn = None
    if conn is not None:
        conn.close()
    open(stop, 'w').close()
    try:
        status = process.wait(60)
    except subprocess.TimeoutExpired:
        process.kill()  # our own child, by its own PID
        status = process.wait(10)
    log = json.load(open(out))
    commits = log['commits']
    # Stale: a read that began after batch m's commit had returned, yet saw n < m.
    stale, index = [], 0
    for started, n, _ms, _r in sorted(reads):
        while index < len(commits) and commits[index][1] < started:
            index += 1
        latest = commits[index - 1][0] if index else 0
        if n < latest:
            stale.append((n, latest))
    times = [ms for _s, _n, ms, _r in reads]
    quantiles = statistics.quantiles(times, n=100) if len(times) > 2 else []
    checkpoints = {}
    for kind, ms, result in log['checkpoints']:
        entry = checkpoints.setdefault(kind, {'count': 0, 'busy': 0, 'ms': []})
        entry['count'] += 1
        entry['busy'] += result[0]
        entry['ms'].append(ms)
    for entry in checkpoints.values():
        entry['median_ms'] = statistics.median(entry['ms'])
        entry['max_ms'] = max(entry['ms'])
        del entry['ms']
    record = {
        'case': case, 'timeout_ms': timeout_ms, 'where': where, 'seconds': SECONDS, 'reads': len(reads),
        'errors': len(errors), 'error_kinds': sorted({(e[1], e[2], e[3]) for e in errors}),
        'torn': len(torn), 'torn_examples': torn[:5], 'stale': len(stale), 'stale_examples': stale[:5],
        'read_ms': {'median': round(statistics.median(times), 2), 'p90': round(quantiles[89], 2) if quantiles else None,
                    'p99': round(quantiles[98], 2) if quantiles else None, 'max': round(max(times), 2)},
        'reads_over_50ms': sum(1 for t in times if t > 50), 'reads_over_250ms': sum(1 for t in times if t > 250),
        'open_ms': {'median': round(statistics.median(opens), 3), 'max': round(max(opens), 2)} if opens else None,
        'wal_at_open': wal_seen if case != 'keep' else None,
        'writer': {'status': status, 'stopped': log.get('stopped'), 'commits': len(commits), 'opens': log['opens'], 'errors': log['errors'][:10],
                   'error_count': len(log['errors']),
                   'tx_ms_median': statistics.median(log['tx_ms']), 'tx_ms_max': max(log['tx_ms']),
                   'begin_wait_ms_max': max(log['begin_ms']), 'begin_waits_over_10ms': sum(
                       1 for t in log['begin_ms'] if t > 10),
                   'commit_ms_max': max(log['commit_ms']),
                   'slow_tx': sorted(((t, size, b, c) for t, size, b, c in zip(log['tx_ms'], log['sizes'],
                                      log['begin_ms'], log['commit_ms']) if t > 250), reverse=True)[:8],
                   'open_ms_max': max(log['open_ms']) if log['open_ms'] else None,
                   'messages': sum(log['sizes']), 'largest': max(log['sizes']), 'checkpoints': checkpoints},
        'files_after': listing(os.path.dirname(db)),
    }
    print(json.dumps({k: record[k] for k in ('case', 'timeout_ms', 'reads', 'errors', 'error_kinds', 'torn', 'stale',
                                             'read_ms', 'reads_over_250ms', 'open_ms')}), flush=True)
    print('   writer', json.dumps(record['writer']), flush=True)
    return record


# Opening in odd states.

def try_read(db, uri_extra=''):
    """A read-only open and one search; what happened and the files' checksums before and after."""
    folder = os.path.dirname(db)
    before, names_before = files_of(db), listing(folder)
    outcome = {}
    try:
        conn = sqlite3.connect('file:' + quote(db) + '?mode=ro' + uri_extra, uri=True, timeout=0.25,
                               isolation_level=None)
        try:
            outcome['version'] = conn.execute('PRAGMA user_version').fetchone()[0]
            outcome['journal_mode'] = conn.execute('PRAGMA journal_mode').fetchone()[0]
            outcome['sessions'] = conn.execute('SELECT count(*) FROM sessions').fetchone()[0]
            outcome['found'] = len(reader.search(conn, COMMON))
            outcome['ok'] = True
        finally:
            conn.close()
    except sqlite3.Error as error:
        outcome.update(ok=False, error=f'{type(error).__name__}: {getattr(error, "sqlite_errorname", "")}: {error}')
    outcome['files_before'], outcome['files_after'] = before, files_of(db)
    outcome['names_before'], outcome['names_after'] = names_before, listing(folder)
    outcome['changed'] = sorted(key for key in before if before[key] != outcome['files_after'][key])
    return outcome


def prepared(name, wal_rows=0, keep_shm=True, keep_wal=True):
    """A folder with a copy of the database. With `wal_rows`, a writer adds that many sessions with autocheckpoint
    off, and the files are copied while it still holds them open (so -wal has frames); then -shm or -wal is dropped
    as asked. Returns (db, the number of sessions a correct read sees)."""
    folder = os.path.join(WORK, name)
    shutil.rmtree(folder, ignore_errors=True)
    os.makedirs(folder)
    db = os.path.join(folder, 'tureen.db')
    shutil.copy(SMALL, db)
    base = sqlite3.connect(db)
    sessions = base.execute('SELECT count(*) FROM sessions').fetchone()[0]
    base.close()
    for suffix in ('-wal', '-shm'):
        if os.path.exists(db + suffix):
            os.remove(db + suffix)
    if wal_rows:
        stage = os.path.join(WORK, name + '-stage')
        shutil.rmtree(stage, ignore_errors=True)
        os.makedirs(stage)
        staged = os.path.join(stage, 'tureen.db')
        shutil.copy(db, staged)
        conn = sqlite3.connect(staged, isolation_level=None)
        conn.execute('PRAGMA journal_mode=WAL')
        conn.execute('PRAGMA wal_autocheckpoint=0')
        conn.execute('BEGIN IMMEDIATE')
        for index in range(wal_rows):
            conn.execute("INSERT INTO sessions(id,kind,title,origin,settings,created_at,updated_at) "
                         "VALUES (?,'chat','wal row','window','{}',0,0)", (f'wal-{index}',))
        conn.execute('COMMIT')
        for suffix in ('', '-wal', '-shm'):
            shutil.copy(staged + suffix, db + suffix)
        conn.close()
        shutil.rmtree(stage)
        sessions += wal_rows
        if not keep_shm:
            os.remove(db + '-shm')
        if not keep_wal:
            os.remove(db + '-wal')
    return db, sessions


def files(where):
    results = {}

    def run(label, db, expected, folder_mode=None, file_mode=None):
        folder = os.path.dirname(db)
        for extra in ('', '&immutable=1'):
            if file_mode is not None:
                for suffix in ('', '-wal', '-shm'):
                    if os.path.exists(db + suffix):
                        os.chmod(db + suffix, file_mode)
            if folder_mode is not None:
                os.chmod(folder, folder_mode)
            try:
                outcome = try_read(db, extra)
            finally:
                os.chmod(folder, 0o755)
                for suffix in ('', '-wal', '-shm'):
                    if os.path.exists(db + suffix):
                        os.chmod(db + suffix, 0o644)
            outcome['expected_sessions'] = expected
            outcome['correct'] = outcome.get('sessions') == expected if outcome.get('ok') else None
            results[label + (' immutable' if extra else '')] = outcome
            print(label + (' immutable' if extra else ''), json.dumps(
                {k: outcome.get(k) for k in ('ok', 'error', 'correct', 'sessions', 'changed', 'names_after')}),
                flush=True)
            # Each try starts from the same state.
            db, expected = remake(label)

    makers = {
        'clean close (no -wal, no -shm)': lambda: prepared('f1'),
        '-wal with frames, no -shm': lambda: prepared('f2', wal_rows=50, keep_shm=False),
        '-wal and -shm present, writer gone': lambda: prepared('f3', wal_rows=50),
        '555 folder, -wal and -shm present (files writable)': lambda: prepared('f4', wal_rows=50),
        '555 folder, -wal and -shm present (files read-only)': lambda: prepared('f5', wal_rows=50),
        '555 folder, no -wal, no -shm': lambda: prepared('f6'),
        '555 folder, -wal with frames, no -shm': lambda: prepared('f7', wal_rows=50, keep_shm=False),
    }

    def remake(label):
        return makers[label]()

    for label, make in makers.items():
        db, expected = make()
        folder_mode = 0o555 if label.startswith('555') else None
        file_mode = 0o444 if 'read-only' in label else None
        run(label, db, expected, folder_mode, file_mode)

    # Which files a search changes, beside a writer that holds the database open and idle; and the reader's own
    # files in a 555 folder beside a live writer (opened before the chmod).
    db, expected = prepared('f9')
    conn = sqlite3.connect(db, isolation_level=None)
    conn.execute('PRAGMA journal_mode=WAL')
    conn.execute('PRAGMA synchronous=NORMAL')
    conn.execute("INSERT INTO sessions(id,kind,title,origin,settings,created_at,updated_at) "
                 "VALUES ('held','chat','held','window','{}',0,0)")
    first = try_read(db)
    second = try_read(db)
    results['writer open and idle: first search'] = first
    results['writer open and idle: second search'] = second
    print('writer idle', json.dumps({k: first.get(k) for k in ('ok', 'changed')}),
          json.dumps({k: second.get(k) for k in ('ok', 'changed')}), flush=True)
    folder = os.path.dirname(db)
    os.chmod(folder, 0o555)
    try:
        conn.execute("INSERT INTO sessions(id,kind,title,origin,settings,created_at,updated_at) "
                     "VALUES ('held2','chat','held','window','{}',0,0)")
        third = try_read(db)
        conn.execute("INSERT INTO sessions(id,kind,title,origin,settings,created_at,updated_at) "
                     "VALUES ('held3','chat','held','window','{}',0,0)")
        fourth = try_read(db)
        third['sees_writer_rows'] = third.get('sessions') == expected + 2
        fourth['sees_writer_rows'] = fourth.get('sessions') == expected + 3
    finally:
        os.chmod(folder, 0o755)
    results['555 folder, writer live: search'] = third
    results['555 folder, writer live: search after another write'] = fourth
    print('555 live writer', json.dumps({k: third.get(k) for k in ('ok', 'error', 'sees_writer_rows', 'changed')}),
          json.dumps({k: fourth.get(k) for k in ('ok', 'error', 'sees_writer_rows', 'changed')}), flush=True)
    conn.close()
    results['writer closed: files left'] = listing(folder)
    # Without a writer: a clean database, searched twice (first creates, second finds the files it left).
    db, expected = prepared('f10')
    results['no writer: first search on a clean close'] = try_read(db)
    results['no writer: second search'] = try_read(db)
    results['no writer: third search'] = try_read(db)
    for key in ('no writer: first search on a clean close', 'no writer: second search', 'no writer: third search'):
        print(key, json.dumps({k: results[key].get(k) for k in ('ok', 'changed', 'names_after')}), flush=True)
    return results


def main(where):
    shutil.rmtree(WORK, ignore_errors=True)
    os.makedirs(WORK)
    if free_mb(WORK) < 300:
        raise SystemExit(f'refused: {free_mb(WORK)} MB free')
    results = {'where': where, 'python': sys.version, 'sqlite': sqlite3.sqlite_version, 'seconds': SECONDS,
               'files': files(where), 'live': []}
    for case in ('keep', 'new', 'close'):
        for timeout_ms in (0, 250, 1000):
            if free_mb(WORK) < 300:
                raise SystemExit(f'refused: {free_mb(WORK)} MB free')
            db = live_copy(case, timeout_ms)
            results['live'].append(live(db, case, timeout_ms, where))
            shutil.rmtree(os.path.dirname(db))
    with open(os.path.join(HERE, 'raw', f'beside-{where}.json'), 'w') as file:
        json.dump(results, file, indent=1, default=str)
    shutil.rmtree(WORK, ignore_errors=True)


if __name__ == '__main__':
    if sys.argv[1] == 'writer':
        writer(*sys.argv[2:6])
    else:
        main(sys.argv[1])
