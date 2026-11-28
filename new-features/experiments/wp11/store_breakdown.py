"""The store's whole-session read against leaner reads of the same rows, warm, in one process. Run from the repository root."""
import os
import json, sys, time
sys.path.insert(0, os.getcwd())
from src.connections import ConnectionProvider
from src import run_store
from src.run_store import RunDatabase, replay
work = 'docs/new-features/experiments/wp11/work'
sessions = [line.split() for line in open(work + '/sessions.txt')]
runs = RunDatabase(ConnectionProvider(work + '/tureen.db'))

def best(fn, s):
    out = []
    for _ in range(5):
        t = time.perf_counter(); fn(s); out.append(time.perf_counter() - t)
    return sorted(out)[2] * 1000

def tuples(s):
    with runs.connections.connection() as conn:
        cur = conn.cursor(); cur.row_factory = None
        rows = cur.execute('SELECT ordinal, sequence, stretch_id, type, at, event, content FROM run_events WHERE session_id=? ORDER BY ordinal, sequence', (s,))
        ev = [dict(sequence=r[1], stretch_id=r[2], type=r[3], at=r[4], event=json.loads(r[5]), content=r[6]) for r in rows]
        rr = conn.execute(f'SELECT {run_store.RUN_COLUMNS} FROM runs WHERE session_id=? ORDER BY ordinal', (s,)).fetchall()
        rr = [run_store._run(r) for r in rr]
    return ev, rr

def runs_only(s):
    with runs.connections.connection() as conn:
        rr = [run_store._run(r) for r in conn.execute(f'SELECT {run_store.RUN_COLUMNS} FROM runs WHERE session_id=? ORDER BY ordinal', (s,))]

def runs_raw(s):
    with runs.connections.connection() as conn:
        rr = conn.execute(f'SELECT {run_store.RUN_COLUMNS} FROM runs WHERE session_id=? ORDER BY ordinal', (s,)).fetchall()

with runs.connections.connection():
    for shape, turns, s in sessions:
        print(f'{shape:8} {turns:5} store {best(lambda x: runs.read_session(x), s):6.1f}  tuples {best(tuples, s):6.1f}  runs+json {best(runs_only, s):6.1f} runs raw {best(runs_raw, s):6.1f}')
