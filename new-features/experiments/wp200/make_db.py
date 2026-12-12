"""WP-200: the measured database, made through the real stores (`DatabaseManager`, `RunDatabase.start_run`,
`append_event`, `set_content`), so that `messages`, `title_search` and `message_search` are filled as the engine fills
them. Run inside the sandbox (it needs `sqlite_vec`), from the repository root:

    flatpak build _flatpak python3 -B docs/new-features/experiments/wp200/make_db.py

2,000 sessions, 100,000 rows of `messages` (user and assistant text; in agent sessions some turns are a tool call,
its result and a second reply, a fifth of those results given as content parts, which the store indexes). Kinds are
the listed ones; origin mostly `window`. Runs are written round-robin across sessions in random order, so a session's
rows are spread through the file as after months of use. The two proposed switches are written on. The database is
`_build/wp200/data/tureen.db`; facts go to `raw/make_db.json`."""
import json
import os
import random
import sys
import time
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
sys.path.insert(0, ROOT)

from src.database import DatabaseManager  # noqa: E402
from src.run_store import RunChange  # noqa: E402

DATA = os.path.join(ROOT, '_build', 'wp200', 'smoke' if os.environ.get('WP200_SMOKE') else 'data')
SESSIONS, MESSAGES = (20, 1000) if os.environ.get('WP200_SMOKE') else (2000, 100_000)
KINDS = (('chat', 60), ('comparison', 5), ('conversation', 5), ('decision', 10), ('image', 10), ('agent', 10))
ORIGINS = (('window', 90), ('cli', 7), ('mcp', 3))
SUBMITTED, WORKING, COMPLETED = 'TASK_STATE_SUBMITTED', 'TASK_STATE_WORKING', 'TASK_STATE_COMPLETED'
rng = random.Random(200)
WORDS = open(os.path.join(HERE, 'words.txt')).read().split()
# Zipf-like weights: the first words are common, the tail rare.
WEIGHTS = [1 / (rank + 1) ** 1.07 for rank in range(len(WORDS))]
CUM = []
total = 0.0
for weight in WEIGHTS:
    total += weight
    CUM.append(total)


def status(state):
    return {'statusUpdate': {'status': {'state': state}}}


def words(low, high):
    count = rng.randint(low, high)
    picked = rng.choices(WORDS, cum_weights=CUM, k=count)
    text, line = [], 0
    for index, word in enumerate(picked):
        line += 1
        text.append(word.capitalize() if index == 0 or text[-1].endswith('.') else word)
        if line > rng.randint(8, 18):
            text[-1] += '.'
            line = 0
    return ' '.join(text) + '.'


def pick(table):
    return rng.choices([k for k, _ in table], weights=[w for _, w in table])[0]


class Clock:
    def __init__(self):
        self.at = time.time() - 200 * 86400

    def tick(self):
        self.at += rng.uniform(0.5, 60)
        return self.at


def turn(runs, clock, session, plan, tool):
    """One run: the user's message, then a reply; with `tool`, a tool call, its result and a second reply."""
    run_id, stretch = str(uuid.uuid4()), str(uuid.uuid4())
    request = {'kind': plan['kind'] if plan['kind'] != 'conversation' else 'conversation'}
    runs.start_run(session, run_id, request['kind'], request, status(SUBMITTED), at=clock.tick(),
                   session=None if plan['made'] else {'kind': plan['kind'], 'title': plan['title'],
                                                     'origin': plan['origin']})
    plan['made'] = True
    user = {'id': str(uuid.uuid4()), 'role': 'user', 'content': words(5, 60)}
    runs.append_event(run_id, stretch, {'type': 'RUN_STARTED', 'threadId': session, 'runId': stretch,
                                        'protocolVersion': '1.0', 'input': {'threadId': session, 'runId': stretch,
                                                                            'messages': [user]}},
                      at=clock.tick(), change=RunChange(status(WORKING), WORKING))
    made = 1
    if tool:
        call = str(uuid.uuid4())
        sequence, _ = runs.append_event(run_id, stretch, {'type': 'TOOL_CALL_START', 'toolCallId': call,
                                                          'toolCallName': 'read_file'}, at=clock.tick())
        runs.set_content(run_id, sequence, json.dumps({'path': 'notes/' + rng.choice(WORDS) + '.md'}))
        runs.append_event(run_id, stretch, {'type': 'TOOL_CALL_END', 'toolCallId': call}, at=clock.tick())
        result = words(40, 300)
        content = [{'type': 'text', 'text': result}] if rng.random() < 0.2 else result
        runs.append_event(run_id, stretch, {'type': 'TOOL_CALL_RESULT', 'messageId': str(uuid.uuid4()),
                                            'toolCallId': call, 'content': content, 'role': 'tool'}, at=clock.tick())
        made += 2
    reply = str(uuid.uuid4())
    sequence, _ = runs.append_event(run_id, stretch, {'type': 'TEXT_MESSAGE_START', 'messageId': reply,
                                                      'role': 'assistant'}, at=clock.tick())
    runs.set_content(run_id, sequence, words(30, 400))
    runs.append_event(run_id, stretch, {'type': 'TEXT_MESSAGE_END', 'messageId': reply}, at=clock.tick())
    runs.append_event(run_id, stretch, {'type': 'RUN_FINISHED', 'threadId': session, 'runId': stretch,
                                        'outcome': {'type': 'success'}}, at=clock.tick(),
                      change=RunChange(status(COMPLETED), COMPLETED))
    return made + 1


def main():
    if os.path.exists(DATA):
        raise SystemExit(f'{DATA} exists; remove it first')
    os.makedirs(DATA)
    path = os.path.join(DATA, 'tureen.db')
    began = time.monotonic()
    db = DatabaseManager(path)
    schema_s = time.monotonic() - began
    plans = []
    for index in range(SESSIONS):
        plans.append({'id': str(uuid.uuid4()), 'kind': pick(KINDS), 'origin': pick(ORIGINS),
                      'title': words(2, 7).rstrip('.'), 'made': False})
    # Messages a session gets: about 50, spread from 2 to 200, summing to MESSAGES.
    shares = [rng.paretovariate(2.0) for _ in plans]
    scale = MESSAGES / sum(shares)
    for plan, share in zip(plans, shares):
        plan['left'] = max(2, int(share * scale))
    excess = sum(plan['left'] for plan in plans) - MESSAGES
    for plan in sorted(plans, key=lambda p: -p['left']):
        if excess <= 0:
            break
        take = min(excess, plan['left'] - 2)
        plan['left'] -= take
        excess -= take
    clock = Clock()
    written = 0
    active = list(plans)
    while active:
        plan = rng.choice(active)
        tool = plan['kind'] == 'agent' and plan['left'] >= 4 and rng.random() < 0.4
        written += turn(db.runs, clock, plan['id'], plan, tool)
        plan['left'] -= 4 if tool else 2
        if plan['left'] < 2:
            active.remove(plan)
        if written % 10000 < 4:
            print('messages', written, round(time.monotonic() - began, 1), flush=True)
    with db.connections.connection() as conn:
        for key in ('search.enabled', 'search.message_text'):
            conn.execute("INSERT INTO settings(key,profile,value,set_by,set_ref,updated_at) VALUES (?,'','true',"
                         "'preferences',NULL,?)", (key, time.time()))
        conn.commit()
        facts = {
            'user_version': conn.execute('PRAGMA user_version').fetchone()[0],
            'journal_mode': conn.execute('PRAGMA journal_mode').fetchone()[0],
            'page_size': conn.execute('PRAGMA page_size').fetchone()[0],
            'sessions': conn.execute('SELECT count(*) FROM sessions').fetchone()[0],
            'by_kind': dict(conn.execute('SELECT kind,count(*) FROM sessions GROUP BY kind').fetchall()),
            'by_origin': dict(conn.execute('SELECT origin,count(*) FROM sessions GROUP BY origin').fetchall()),
            'messages': conn.execute('SELECT count(*) FROM messages').fetchone()[0],
            'by_role': dict(conn.execute('SELECT role,count(*) FROM messages GROUP BY role').fetchall()),
            'runs': conn.execute('SELECT count(*) FROM runs').fetchone()[0],
            'run_events': conn.execute('SELECT count(*) FROM run_events').fetchone()[0],
            'title_search': conn.execute('SELECT count(*) FROM title_search').fetchone()[0],
            'message_search': conn.execute('SELECT count(*) FROM message_search').fetchone()[0],
            'message_search_tool': conn.execute("SELECT count(*) FROM message_search f JOIN messages m "
                                                "ON m.uid=f.message_uid WHERE m.role='tool'").fetchone()[0],
            'text_chars': conn.execute('SELECT sum(length(content)) FROM messages').fetchone()[0],
        }
    write_s = time.monotonic() - began - schema_s
    sizes_open = {name: os.path.getsize(os.path.join(DATA, name)) for name in sorted(os.listdir(DATA))}
    db.close()
    sizes_closed = {name: os.path.getsize(os.path.join(DATA, name)) for name in sorted(os.listdir(DATA))}
    facts.update(schema_s=round(schema_s, 2), write_s=round(write_s, 1), total_s=round(time.monotonic() - began, 1),
                 written_messages=written, sizes_while_open=sizes_open, sizes_after_close=sizes_closed,
                 python=sys.version, flatpak_id=os.environ.get('FLATPAK_ID'))
    import sqlite3
    facts['sqlite'] = sqlite3.sqlite_version
    os.makedirs(os.path.join(HERE, 'raw'), exist_ok=True)
    with open(os.path.join(HERE, 'raw', 'make_db_smoke.json' if os.environ.get('WP200_SMOKE') else 'make_db.json'), 'w') as file:
        json.dump(facts, file, indent=1)
    print(json.dumps(facts, indent=1))


if __name__ == '__main__':
    main()
