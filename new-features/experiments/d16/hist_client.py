"""D16, part B: read one session's history, over the socket or straight from SQLite.

    python3 hist_client.py socket SOCKET SESSION all|page|paged [py|sql]
    python3 hist_client.py direct DB SESSION all|page

`all` is the whole session in one request. `page` is the newest 30 turns.
`paged` is the whole session as pages of 30 turns, newest first, one request
each. Every line is parsed with json.loads, and the passing content event is
rebuilt from a start event's joined text, as D13's reader did. `direct` is
D13's read of the same table (its layout B), for comparison in the same run.

Prints one JSON object. Times are from just after the imports. One new process
is one reading; the same read is then made twice more on the same connection.
"""
import json
import socket
import sys
import time

START = time.perf_counter()
PAGE_TURNS = 30
CONTENT_STARTS = {'TEXT_MESSAGE_START': 'TEXT_MESSAGE_CONTENT',
                  'REASONING_MESSAGE_START': 'REASONING_MESSAGE_CONTENT',
                  'TOOL_CALL_START': 'TOOL_CALL_ARGS'}


def rebuild(kind, event, content):
    key = 'toolCallId' if kind == 'TOOL_CALL_START' else 'messageId'
    return {'type': CONTENT_STARTS[kind], key: event[key], 'delta': content}


def over_socket(lines, client, session, what, quote):
    """One read. Returns seconds to the first event, seconds in all, events, items, bytes, requests."""
    begun, first, events, items, size, requests, before = time.perf_counter(), None, 0, 0, 0, 0, None
    while True:
        request = {'jsonrpc': '2.0', 'id': requests + 1, 'method': 'session.history',
                   'params': {'session': session, 'turns': None if what == 'all' else PAGE_TURNS, 'before': before, 'quote': quote}}
        client.sendall((json.dumps(request) + '\n').encode())
        requests += 1
        for line in lines:
            size += len(line)
            message = json.loads(line)
            if 'id' in message:
                break
            params = message['params']
            if first is None:
                first = time.perf_counter()
            events += 1
            items += 1
            if params['content'] is not None and params['type'] in CONTENT_STARTS:
                rebuild(params['type'], params['event'], params['content'])
                items += 1
        result = message['result']
        if what != 'paged' or not result['more']:
            break
        before = result['first_ordinal']
    done = time.perf_counter()
    return (first or done) - begun, done - begun, events, items, size, requests


def direct(conn, session, what):
    begun = time.perf_counter()
    after = 0
    if what == 'page':
        after = conn.execute('SELECT max(ordinal) FROM run_events_b WHERE session_id = ?', (session,)).fetchone()[0] - PAGE_TURNS
    rows = conn.execute('SELECT type, event, content FROM run_events_b WHERE session_id = ? AND ordinal > ?'
                        ' ORDER BY ordinal, sequence', (session, after)).fetchall()
    fetched, items, size = time.perf_counter(), 0, 0
    for kind, encoded, content in rows:
        event = json.loads(encoded)
        size += len(encoded) + len(content or '')
        items += 1
        if content is not None and kind in CONTENT_STARTS:
            rebuild(kind, event, content)
            items += 1
    done = time.perf_counter()
    return fetched - begun, done - begun, len(rows), items, size, 1


def main():
    mode, where, session, what = sys.argv[1:5]
    if mode == 'direct':
        import sqlite3
        imported = time.perf_counter()
        conn = sqlite3.connect('file:' + where + '?mode=ro', uri=True)
        opened = time.perf_counter()
        read = lambda: direct(conn, session, what)
    else:
        quote = sys.argv[5] if len(sys.argv) > 5 else 'py'
        imported = time.perf_counter()
        client = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        client.connect(where)
        lines = client.makefile('rb')
        opened = time.perf_counter()
        read = lambda: over_socket(lines, client, session, what, quote)
    first = read()
    again = [read() for _ in range(2)]
    print(json.dumps({'import_ms': (imported - START) * 1000, 'open_ms': (opened - imported) * 1000,
                      'first_event_ms': first[0] * 1000, 'read_ms': first[1] * 1000,
                      'total_ms': (opened - imported + first[1]) * 1000,
                      'events': first[2], 'items': first[3], 'bytes': first[4], 'requests': first[5],
                      'again_ms': min(a[1] for a in again) * 1000}))


if __name__ == '__main__':
    main()
