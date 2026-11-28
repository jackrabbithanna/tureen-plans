#!/usr/bin/env python3
"""D13: how long a session takes to read back by replaying its event log.

Standard library only (jsonschema is used for one optional check, if present).

    python3 d13.py run OUT.jsonl [--keep] [--agui-schema PATH]

It builds a database from the draft storage schema in a folder of its own
(`work/` beside this file, on the same disk as the project), fills it with
generated sessions, and times reading each one back in new processes.

It never opens Tureen's own data. It sends no signals and uses no timeouts:
every process it starts is a bounded read that ends by itself.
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
WORK = os.path.join(HERE, 'work')
SIZES = (100, 500, 2000)
SHAPES = ('plain', 'thinking', 'tool')
MODES = ('replay_a', 'replay_b', 'replay_c', 'replay_d', 'lean', 'old')
COLD_RUNS = 5
WARM_RUNS = 7

# The draft's tables that a read touches, as in storage-schema.md (draft 2),
# and `old_messages`: today's `messages` table, for a like-for-like baseline.
# The log is stored four ways, to compare how the rows are clustered on disk:
#   a  run_events    the draft: keyed by (run id, sequence), run ids random
#   b  run_events_b  keyed by (session, the run's ordinal, sequence)
#   c  run_events_c  an ordinary table in insertion order, with an index
#   d  run_events_d  as the draft, but the run id begins with a counter (time-ordered)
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
CREATE UNIQUE INDEX runs_one_open ON runs(session_id)
    WHERE state IN ('TASK_STATE_SUBMITTED','TASK_STATE_WORKING',
                    'TASK_STATE_INPUT_REQUIRED','TASK_STATE_AUTH_REQUIRED');
CREATE TABLE run_events(
    run_id TEXT NOT NULL REFERENCES runs(id) ON DELETE CASCADE,
    sequence INTEGER NOT NULL, stretch_id TEXT NOT NULL, type TEXT NOT NULL,
    at REAL NOT NULL, event TEXT NOT NULL, content TEXT,
    PRIMARY KEY(run_id, sequence)) WITHOUT ROWID;
CREATE TABLE run_events_b(
    session_id TEXT NOT NULL, ordinal INTEGER NOT NULL,
    sequence INTEGER NOT NULL, stretch_id TEXT NOT NULL, type TEXT NOT NULL,
    at REAL NOT NULL, event TEXT NOT NULL, content TEXT,
    PRIMARY KEY(session_id, ordinal, sequence),
    FOREIGN KEY(session_id, ordinal) REFERENCES runs(session_id, ordinal) ON DELETE CASCADE) WITHOUT ROWID;
CREATE TABLE run_events_c(
    run_id TEXT NOT NULL REFERENCES runs(id) ON DELETE CASCADE,
    sequence INTEGER NOT NULL, stretch_id TEXT NOT NULL, type TEXT NOT NULL,
    at REAL NOT NULL, event TEXT NOT NULL, content TEXT);
CREATE UNIQUE INDEX run_events_c_key ON run_events_c(run_id, sequence);
CREATE TABLE run_events_d(
    run_tid TEXT NOT NULL,
    sequence INTEGER NOT NULL, stretch_id TEXT NOT NULL, type TEXT NOT NULL,
    at REAL NOT NULL, event TEXT NOT NULL, content TEXT,
    PRIMARY KEY(run_tid, sequence)) WITHOUT ROWID;
CREATE TABLE messages(
    uid TEXT PRIMARY KEY,
    session_id TEXT NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    run_id TEXT NOT NULL REFERENCES runs(id) ON DELETE CASCADE,
    position INTEGER NOT NULL, is_current INTEGER NOT NULL DEFAULT 1,
    role TEXT NOT NULL, name TEXT, content TEXT NOT NULL DEFAULT '',
    tool_calls TEXT, tool_call_id TEXT);
CREATE UNIQUE INDEX messages_current ON messages(session_id, position) WHERE is_current;
CREATE TABLE old_messages(
    id INTEGER PRIMARY KEY AUTOINCREMENT, chat_id TEXT NOT NULL, role TEXT NOT NULL,
    content TEXT NOT NULL, model TEXT, thinking_content TEXT, api_details TEXT,
    order_index INTEGER NOT NULL, response_metadata TEXT, tool_calls TEXT,
    tool_name TEXT, tool_call_id TEXT, uid TEXT, extra TEXT);
CREATE INDEX idx_old_messages_chat_id ON old_messages(chat_id);
"""

WORDS = ('the of and to in is that it was for on are as with his they at be this from have or '
         'one had by word but not what all were we when your can said there use an each which '
         'she do how their if will up other about out many then them these so some her would '
         'make like him into time has look two more write go see number no way could people '
         'scattered sunlight molecule wavelength atmosphere because shorter longer horizon').split()
CONTENT_STARTS = {'TEXT_MESSAGE_START': 'TEXT_MESSAGE_CONTENT',
                  'REASONING_MESSAGE_START': 'REASONING_MESSAGE_CONTENT',
                  'TOOL_CALL_START': 'TOOL_CALL_ARGS'}


def text(rng, low, high):
    """Words up to a length drawn between the two bounds, in characters."""
    want, out, size = rng.randint(low, high), [], 0
    while size < want:
        word = rng.choice(WORDS)
        out.append(word)
        size += len(word) + 1
    return ' '.join(out)


def new_id():
    return str(uuid.uuid4())


def build_turn(rng, session, shape, model):
    """One run: its events as (type, event, content), and its messages."""
    run, stretch = new_id(), new_id()
    user_id, question = new_id(), text(rng, 40, 300)
    record = {'kind': 'chat', 'target': {'host': 'h-1', 'model': model},
              'options': {'temperature': 0.7, 'num_ctx': 8192}, 'system': text(rng, 0, 200)}
    events, messages = [], [(user_id, 'user', question, None, None)]
    events.append(('RUN_STARTED', {
        'type': 'RUN_STARTED', 'threadId': session, 'runId': stretch, 'protocolVersion': '1.0',
        'input': {'threadId': session, 'runId': stretch, 'tools': [],
                  'messages': [{'id': user_id, 'role': 'user', 'content': question}],
                  'forwardedProps': {'io.github.jackrabbithanna.Tureen': {'taskId': run, 'request': record}}}},
        None))

    def reply(low, high, tool_calls=None):
        uid, body = new_id(), text(rng, low, high)
        events.append(('TEXT_MESSAGE_START', {'type': 'TEXT_MESSAGE_START', 'messageId': uid, 'role': 'assistant'}, body))
        events.append(('TEXT_MESSAGE_END', {'type': 'TEXT_MESSAGE_END', 'messageId': uid}, None))
        messages.append((uid, 'assistant', body, tool_calls, None))
        return uid

    if shape == 'thinking':
        rid = new_id()
        events.append(('REASONING_START', {'type': 'REASONING_START', 'messageId': rid}, None))
        events.append(('REASONING_MESSAGE_START', {'type': 'REASONING_MESSAGE_START', 'messageId': rid, 'role': 'reasoning'}, text(rng, 400, 3000)))
        events.append(('REASONING_MESSAGE_END', {'type': 'REASONING_MESSAGE_END', 'messageId': rid}, None))
        events.append(('REASONING_END', {'type': 'REASONING_END', 'messageId': rid}, None))
    if shape == 'tool':
        call, arguments = new_id(), json.dumps({'query': text(rng, 20, 80), 'limit': 5})
        calls = json.dumps([{'id': call, 'type': 'function', 'function': {'name': 'search_collection', 'arguments': arguments}}])
        parent = reply(0, 120, calls)
        events.append(('TOOL_CALL_START', {'type': 'TOOL_CALL_START', 'toolCallId': call, 'toolCallName': 'search_collection', 'parentMessageId': parent}, arguments))
        events.append(('TOOL_CALL_END', {'type': 'TOOL_CALL_END', 'toolCallId': call}, None))
        result_id, result = new_id(), text(rng, 500, 4000)
        events.append(('TOOL_CALL_RESULT', {'type': 'TOOL_CALL_RESULT', 'messageId': result_id, 'toolCallId': call, 'content': result, 'role': 'tool'}, None))
        messages.append((result_id, 'tool', result, None, call))
    reply(200, 3000)
    usage = [{'provider': 'ollama', 'model': model, 'inputTokens': rng.randint(50, 6000), 'outputTokens': rng.randint(20, 900)}]
    events.append(('RUN_FINISHED', {'type': 'RUN_FINISHED', 'threadId': session, 'runId': stretch,
                                    'outcome': {'type': 'success'}, 'usage': usage}, None))
    return run, stretch, record, usage, events, messages


def fill(path):
    rng = random.Random(13)
    conn = sqlite3.connect(path)
    conn.execute('PRAGMA journal_mode = WAL')
    conn.execute('PRAGMA synchronous = NORMAL')
    conn.execute('PRAGMA foreign_keys = ON')
    conn.executescript(SCHEMA)
    sessions, now, counter = [], time.time(), 0
    for size in SIZES:
        for shape in SHAPES:
            entry = {'session': new_id(), 'shape': shape, 'turns': size, 'events': 0, 'log_bytes': 0, 'messages': 0, 'done': 0}
            conn.execute('INSERT INTO sessions VALUES(?,?,?,0,?,?,?)', (entry['session'], 'chat', f'{shape} {size}', '{}', now, now))
            sessions.append(entry)
    conn.commit()
    # Sessions are written a few turns at a time, in turn with each other, as
    # they would be over months of use; no session's rows are laid down in one piece.
    unfinished = list(sessions)
    while unfinished:
        entry = rng.choices(unfinished, weights=[e['turns'] - e['done'] for e in unfinished])[0]
        session, shape = entry['session'], entry['shape']
        conn.execute('BEGIN')
        for _ in range(min(rng.randint(1, 8), entry['turns'] - entry['done'])):
            entry['done'] += 1
            counter += 1
            ordinal = entry['done']
            run, stretch, record, usage, events, messages = build_turn(rng, session, shape, 'qwen3.5:0.8b')
            tid = f'{counter:012x}-{run[14:]}'
            conn.execute('INSERT INTO runs(id,session_id,ordinal,kind,state,generation,last_sequence,request,usage,tid,created_at,updated_at,finished_at)'
                         " VALUES(?,?,?,'chat','TASK_STATE_COMPLETED',4,?,?,?,?,?,?,?)",
                         (run, session, ordinal, len(events), json.dumps(record), json.dumps(usage), tid, now, now, now))
            for sequence, (kind, event, content) in enumerate(events, 1):
                encoded = json.dumps(event, separators=(',', ':'))
                entry['events'] += 1
                entry['log_bytes'] += len(encoded) + len(content or '')
                conn.execute('INSERT INTO run_events VALUES(?,?,?,?,?,?,?)', (run, sequence, stretch, kind, now, encoded, content))
                conn.execute('INSERT INTO run_events_b VALUES(?,?,?,?,?,?,?,?)', (session, ordinal, sequence, stretch, kind, now, encoded, content))
                conn.execute('INSERT INTO run_events_c VALUES(?,?,?,?,?,?,?)', (run, sequence, stretch, kind, now, encoded, content))
                conn.execute('INSERT INTO run_events_d VALUES(?,?,?,?,?,?,?)', (tid, sequence, stretch, kind, now, encoded, content))
            thinking = next((c for k, _e, c in events if k == 'REASONING_MESSAGE_START'), None)
            for uid, role, body, calls, call_id in messages:
                entry['messages'] += 1
                position = entry['messages']
                conn.execute('INSERT INTO messages VALUES(?,?,?,?,1,?,NULL,?,?,?)', (uid, session, run, position, role, body, calls, call_id))
                assistant = role == 'assistant'
                conn.execute('INSERT INTO old_messages(chat_id,role,content,model,thinking_content,api_details,order_index,response_metadata,tool_calls,tool_name,tool_call_id,uid,extra)'
                             ' VALUES(?,?,?,?,?,?,?,?,?,?,?,?,NULL)',
                             (session, role, body, 'qwen3.5:0.8b' if assistant else None, thinking if assistant else None,
                              json.dumps(record) if assistant else None, position,
                              json.dumps({'finish_reason': 'stop', 'usage': usage}) if assistant else None,
                              calls, 'search_collection' if role == 'tool' else None, call_id, uid))
        conn.commit()
        if entry['done'] == entry['turns']:
            unfinished.remove(entry)
    for entry in sessions:
        del entry['done']
    try:
        sizes = dict(conn.execute('SELECT name, sum(pgsize) FROM dbstat GROUP BY name').fetchall())
    except sqlite3.Error:
        sizes = None
    conn.execute('PRAGMA wal_checkpoint(TRUNCATE)')
    conn.close()
    return sessions, sizes


def rebuild(kind, event, content):
    """The passing content event a start event's joined text stands for."""
    key = 'toolCallId' if kind == 'TOOL_CALL_START' else 'messageId'
    return {'type': CONTENT_STARTS[kind], key: event[key], 'delta': content}


def read_once(conn, session, mode):
    """Read a session back one way. Returns seconds to fetch, seconds to parse, and counts."""
    start = time.perf_counter()
    if mode == 'replay_b':
        # One range scan: the key is the order wanted.
        rows = conn.execute('SELECT type, event, content FROM run_events_b WHERE session_id = ? ORDER BY ordinal, sequence', (session,)).fetchall()
    elif mode.startswith('replay'):
        table, key = {'replay_a': ('run_events', 'run_id'), 'replay_c': ('run_events_c', 'run_id'), 'replay_d': ('run_events_d', 'run_tid')}[mode]
        runs = conn.execute('SELECT id, tid, ordinal, kind, state, request, usage FROM runs WHERE session_id = ? ORDER BY ordinal', (session,)).fetchall()
        rows, column = [], 1 if mode == 'replay_d' else 0
        for run in runs:
            rows.extend(conn.execute(f'SELECT type, event, content FROM {table} WHERE {key} = ? ORDER BY sequence', (run[column],)).fetchall())
    elif mode == 'lean':
        rows = conn.execute('SELECT uid, role, name, content, tool_calls, tool_call_id FROM messages'
                            ' WHERE session_id = ? AND is_current ORDER BY position', (session,)).fetchall()
    else:
        rows = conn.execute('SELECT * FROM old_messages WHERE chat_id = ? ORDER BY order_index', (session,)).fetchall()
    fetched = time.perf_counter()
    items = 0
    if mode.startswith('replay'):
        for kind, encoded, content in rows:
            event = json.loads(encoded)
            items += 1
            if content is not None and kind in CONTENT_STARTS:
                rebuild(kind, event, content)
                items += 1
    elif mode == 'lean':
        for row in rows:
            if row[4]:
                json.loads(row[4])
            items += 1
    else:
        for row in rows:
            for column in (6, 8, 9):  # api_details, response_metadata, tool_calls
                if row[column]:
                    json.loads(row[column])
            items += 1
    done = time.perf_counter()
    return fetched - start, done - fetched, len(rows), items


def child(path, session, mode):
    """One new process: open, read once, then twice more on the same connection."""
    start = time.perf_counter()
    conn = sqlite3.connect('file:' + path + '?mode=ro', uri=True)
    opened = time.perf_counter() - start
    first = read_once(conn, session, mode)
    again = [read_once(conn, session, mode) for _ in range(2)]
    conn.close()
    print(json.dumps({'open': opened, 'fetch': first[0], 'parse': first[1], 'rows': first[2], 'items': first[3],
                      'again': min(a[0] + a[1] for a in again)}))


def drop_cache(path):
    """Ask the kernel to forget this file's cached pages. Needs no privilege; it is advice."""
    for name in (path, path + '-wal', path + '-shm'):
        if os.path.exists(name):
            fd = os.open(name, os.O_RDONLY)
            try:
                os.fsync(fd)
                os.posix_fadvise(fd, 0, 0, os.POSIX_FADV_DONTNEED)
            finally:
                os.close(fd)


def cached_pages(path):
    """Pages of the file still in memory, from `fincore`, or None if it is not installed."""
    tool = shutil.which('fincore')
    if not tool:
        return None
    out = subprocess.run([tool, '--noheadings', '--output', 'PAGES', path], capture_output=True, text=True)
    try:
        return int(out.stdout.split()[0])
    except (IndexError, ValueError):
        return None


def measure(path, session, mode, cold):
    if cold:
        drop_cache(path)
    left = cached_pages(path) if cold else None
    out = subprocess.run([sys.executable, os.path.abspath(__file__), 'read', path, session, mode],
                         capture_output=True, text=True, check=True)
    result = json.loads(out.stdout)
    result['pages_cached_before'] = left
    return result


def validate(path, sessions, schema_path):
    """Check a sample of what a replay yields against AG-UI's schema."""
    try:
        import jsonschema
    except ImportError:
        return {'checked': 0, 'why': 'jsonschema not installed'}
    if not schema_path or not os.path.exists(schema_path):
        return {'checked': 0, 'why': 'no schema file given'}
    validator = jsonschema.Draft202012Validator(json.load(open(schema_path)))
    conn, checked, bad = sqlite3.connect(path), 0, []
    for entry in sessions:
        rows = conn.execute('SELECT e.type, e.event, e.content FROM runs r JOIN run_events e ON e.run_id = r.id'
                            ' WHERE r.session_id = ? AND r.ordinal <= 20 ORDER BY r.ordinal, e.sequence', (entry['session'],))
        for kind, encoded, content in rows:
            event = json.loads(encoded)
            for item in [event] + ([rebuild(kind, event, content)] if content is not None else []):
                checked += 1
                errors = [e.message for e in validator.iter_errors(item)]
                if errors:
                    bad.append({'type': item['type'], 'errors': errors[:2]})
    conn.close()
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
    os.makedirs(WORK)
    path = os.path.join(WORK, 'd13.db')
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
               db_pages_total=os.path.getsize(path) // os.sysconf('SC_PAGE_SIZE'),
               free_bytes=stat.f_bavail * stat.f_frsize, cold_runs=COLD_RUNS, warm_runs=WARM_RUNS)
        record(what='table_bytes', sizes=sizes)
        record(what='validation', **validate(path, sessions, schema_path))
        for entry in sessions:
            record(what='session', **entry)
            for mode in MODES:
                for cold in (True, False):
                    runs = [measure(path, entry['session'], mode, cold) for _ in range(COLD_RUNS if cold else WARM_RUNS)]
                    total = [r['open'] + r['fetch'] + r['parse'] for r in runs]
                    record(what='read', shape=entry['shape'], turns=entry['turns'], mode=mode, cache='dropped' if cold else 'warm',
                           rows=runs[0]['rows'], items=runs[0]['items'],
                           total_ms=round(statistics.median(total) * 1000, 1),
                           min_ms=round(min(total) * 1000, 1), max_ms=round(max(total) * 1000, 1),
                           fetch_ms=round(statistics.median(r['fetch'] for r in runs) * 1000, 1),
                           parse_ms=round(statistics.median(r['parse'] for r in runs) * 1000, 1),
                           same_connection_ms=round(statistics.median(r['again'] for r in runs) * 1000, 1),
                           pages_cached_before=[r['pages_cached_before'] for r in runs] if cold else None)
                    print(entry['shape'], entry['turns'], mode, 'dropped' if cold else 'warm', flush=True)
    if not keep:
        shutil.rmtree(WORK)


if __name__ == '__main__':
    main()
