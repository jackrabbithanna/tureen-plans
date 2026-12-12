"""WP-200: the reader's query alone, in process, against `_build/wp200/data/tureen.db`, for several inputs, titles
only and with message text. For each (input, mode): a new read-only connection, its open and first search timed
(kept apart), then 20 more searches on it: median and range. Standard library only; run in either place:

    flatpak build _flatpak python3 -B docs/new-features/experiments/wp200/query_times.py sandbox
    python3 -B docs/new-features/experiments/wp200/query_times.py native

The inputs are chosen from the database itself (`--pick` prints the candidates): see `INPUTS`."""
import json
import os
import statistics
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
DB = os.environ.get('WP200_DATABASE') or os.path.join(ROOT, '_build', 'wp200', 'data', 'tureen.db')
sys.path.insert(0, HERE)
import reader  # noqa: E402

INPUTS = json.loads(os.environ['WP200_INPUTS']) if os.environ.get('WP200_INPUTS') else {}
REPEAT = 20


def pick():
    """Candidate words: how many listed window sessions' titles and how many user/assistant messages hold each."""
    conn = reader.open_ro(DB)
    words = open(os.path.join(HERE, 'words.txt')).read().split()
    out = []
    for word in words[:40] + words[100:3000:60] + words[-20:]:
        titles = conn.execute(reader.TITLES.replace('LIMIT ?', ''), (f'"{word}"', *reader.LISTED, 'window'))
        messages = conn.execute('SELECT count(*) FROM message_search WHERE message_search MATCH ?', (f'"{word}"',))
        out.append((word, len(titles.fetchall()), messages.fetchone()[0]))
    for row in out:
        print(row)
    conn.close()


def main(where):
    results = {'where': where, 'python': sys.version, 'sqlite': reader.sqlite3.sqlite_version, 'rows': []}
    for label, query in INPUTS.items():
        for mode in (False, True):
            began = time.monotonic()
            conn = reader.open_ro(DB)
            opened = time.monotonic()
            found = reader.search(conn, query, message_text=mode)
            first = time.monotonic()
            times = []
            for _ in range(REPEAT):
                t = time.monotonic()
                again = reader.search(conn, query, message_text=mode)
                times.append((time.monotonic() - t) * 1000)
                assert again == found
            conn.close()
            row = {'input': label, 'query': query, 'message_text': mode, 'results': len(found),
                   'from_messages': sum(1 for each in found if each[3] is not None),
                   'open_ms': round((opened - began) * 1000, 2), 'first_ms': round((first - opened) * 1000, 2),
                   'median_ms': round(statistics.median(times), 2), 'min_ms': round(min(times), 2),
                   'max_ms': round(max(times), 2)}
            results['rows'].append(row)
            print(json.dumps(row), flush=True)
    with open(os.path.join(HERE, 'raw', f'query-{where}.json'), 'w') as file:
        json.dump(results, file, indent=1)


if __name__ == '__main__':
    if sys.argv[1] == '--pick':
        pick()
    else:
        main(sys.argv[1])
