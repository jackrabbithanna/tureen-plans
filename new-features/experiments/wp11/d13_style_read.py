"""D13's own read of layout B (fetch, then parse and rebuild), on the WP-11 database, warm. Run from the repository root."""
import json, sqlite3, sys, time
sys.path[:0] = ['docs/new-features/experiments/d13']
import d13
work = 'docs/new-features/experiments/wp11/work'
sessions = [line.split() for line in open(work + '/sessions.txt')]
conn = sqlite3.connect('file:' + work + '/tureen.db?mode=ro', uri=True)
print(sys.version.split()[0], sqlite3.sqlite_version)
for shape, turns, s in sessions:
    best = []
    for _ in range(5):
        t = time.perf_counter()
        rows = conn.execute('SELECT type, event, content FROM run_events WHERE session_id = ? ORDER BY ordinal, sequence', (s,)).fetchall()
        f = time.perf_counter()
        for kind, encoded, content in rows:
            event = json.loads(encoded)
            if content is not None and kind in d13.CONTENT_STARTS:
                d13.rebuild(kind, event, content)
        best.append((f - t, time.perf_counter() - f))
    best.sort(key=sum)
    print(f'{shape:8} {turns:5} d13-style fetch {best[2][0]*1000:6.1f} parse {best[2][1]*1000:6.1f} total {sum(best[2])*1000:6.1f} ms')
