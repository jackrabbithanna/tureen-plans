#!/usr/bin/env python3
"""D16, part B: a toy daemon. Standard library only. Not Tureen's daemon.

    python3 toy_server.py SOCKET [--db PATH] [--deadline SECONDS]

It listens on a Unix socket and speaks JSON-RPC, one JSON object per line:

    ping             -> "pong"
    shutdown         -> true, and the server then exits by itself
    session.history  {"session": ID, "turns": N or null, "before": ORDINAL or null, "quote": "py" or "sql"}
                     -> one `session.event` notification per stored event, oldest first within
                        the page, then a result: {"events", "first_ordinal", "last_ordinal", "more"}

A page is whole turns: the newest N turns older than `before`. The stored event
text is pasted into the line as it is; the server never parses it. Only the
joined content, which is stored as plain text, is quoted as a JSON string:
by Python's json, or by SQLite's json_quote when "quote" is "sql".

It ends by itself at the deadline (default 60 s) whatever happens, and removes
its socket. It sends no signals.
"""
import json
import os
import socket
import sys
import threading


def main():
    path = sys.argv[1]
    option = lambda name, default: sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default
    db_path, deadline = option('--db', None), float(option('--deadline', '60'))

    def leave():
        try:
            os.unlink(path)
        except OSError:
            pass
        os._exit(0)

    timer = threading.Timer(deadline, leave)
    timer.daemon = True
    timer.start()

    conn, lock = None, threading.Lock()
    if db_path:
        import sqlite3
        conn = sqlite3.connect('file:' + db_path + '?mode=ro', uri=True, check_same_thread=False)
        conn.execute('SELECT count(*) FROM sessions').fetchone()

    def history(out, request_id, params):
        session, turns, before = params['session'], params.get('turns'), params.get('before')
        content = 'json_quote(content)' if params.get('quote') == 'sql' else 'content'
        with lock:
            if before is None:
                before = (conn.execute('SELECT max(ordinal) FROM run_events_b WHERE session_id = ?', (session,)).fetchone()[0] or 0) + 1
            after = 0 if turns is None else max(0, before - 1 - turns)
            rows = conn.execute(f'SELECT ordinal, sequence, type, event, {content} FROM run_events_b'
                                ' WHERE session_id = ? AND ordinal > ? AND ordinal < ? ORDER BY ordinal, sequence',
                                (session, after, before))
            count, quote_py = 0, params.get('quote') != 'sql'
            for ordinal, sequence, kind, event, text in rows:
                if text is None:
                    text = 'null'
                elif quote_py:
                    text = json.dumps(text)
                out.write(('{"jsonrpc":"2.0","method":"session.event","params":{"ordinal":%d,"sequence":%d,"type":"%s","event":%s,"content":%s}}\n'
                           % (ordinal, sequence, kind, event, text)).encode())
                count += 1
        result = {'events': count, 'first_ordinal': after + 1, 'last_ordinal': before - 1, 'more': after > 0}
        out.write((json.dumps({'jsonrpc': '2.0', 'id': request_id, 'result': result}) + '\n').encode())

    def serve(client):
        with client, client.makefile('rb') as lines, client.makefile('wb', buffering=65536) as out:
            for line in lines:
                request = json.loads(line)
                method, request_id = request.get('method'), request.get('id')
                if method == 'session.history' and conn is not None:
                    history(out, request_id, request.get('params') or {})
                elif method == 'ping':
                    out.write(b'{"jsonrpc":"2.0","id":%d,"result":"pong"}\n' % request_id)
                elif method == 'shutdown':
                    out.write(b'{"jsonrpc":"2.0","id":%d,"result":true}\n' % request_id)
                    out.flush()
                    leave()
                else:
                    out.write((json.dumps({'jsonrpc': '2.0', 'id': request_id, 'error': {'code': -32601, 'message': 'no such method'}}) + '\n').encode())
                out.flush()

    listener = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    listener.bind(path)
    listener.listen(16)
    while True:
        client, _address = listener.accept()
        threading.Thread(target=serve, args=(client,), daemon=True).start()


if __name__ == '__main__':
    main()
