"""WP-200's prototype of the read-only reader: standard library only (`sqlite3`, `re`, `urllib.parse`), nothing of
Tureen's. Not product code: WP-201 builds the real one in `src/`.

`open_ro` opens the database read-only by URI (`mode=ro`), never sets a pragma that writes, and runs no write.
`search` reads, in one read transaction: `PRAGMA user_version`, the two proposed switches (`search.enabled`,
`search.message_text`), then the sessions the sidebar lists (origin `window`, the listed kinds) whose title matches
every word of the query as a prefix (as `history._expression` makes it), newest entry first; then, with the second
switch and while fewer than `LIMIT` sessions are found, those with a matching message of role `user` or
`assistant` (a join to `messages`), newest first, each session once, with a snippet."""
import re
import sqlite3
import time
from urllib.parse import quote

VERSION = 30
LISTED = ('chat', 'comparison', 'conversation', 'decision', 'image', 'agent')
HISTORY = 'window'
LIMIT = 10
SNIPPET = 120
MARKS = '(' + ','.join('?' * len(LISTED)) + ')'

TITLES = f'''SELECT s.id,s.title,s.kind FROM title_search JOIN sessions s ON s.id=title_search.session_id
    WHERE title_search MATCH ? AND s.kind IN {MARKS} AND s.origin=? ORDER BY title_search.rowid DESC LIMIT ?'''
MESSAGES = f'''SELECT s.id,s.title,s.kind,snippet(message_search,2,'','','…',20) FROM message_search
    JOIN sessions s ON s.id=message_search.session_id JOIN messages m ON m.uid=message_search.message_uid
    WHERE message_search MATCH ? AND s.kind IN {MARKS} AND s.origin=? AND m.role IN ('user','assistant')
    ORDER BY message_search.rowid DESC'''


def expression(query):
    """As `history._expression`: each word a literal prefix, all required; empty for no words."""
    terms = re.findall(r'\w+', query, re.UNICODE)
    return ' AND '.join('"' + term.replace('"', '""') + '"*' for term in terms)


def open_ro(path, timeout_ms=250):
    """A read-only connection by URI; autocommit (no implicit transaction), so `search` opens its own."""
    return sqlite3.connect('file:' + quote(path) + '?mode=ro', uri=True, timeout=timeout_ms / 1000,
                           isolation_level=None, check_same_thread=False)


def search(conn, query, marks=None, message_text=None):
    """[(id, title, kind, snippet or None)]; [] for a version not ours, a switch off, or a query of under 2
    characters. `marks`, given a dict, gets monotonic times of each step. `message_text` True or False overrides the
    second switch (for timing the query alone)."""
    mark = (lambda key: marks.__setitem__(key, time.monotonic())) if marks is not None else (lambda key: None)
    found: list = []
    text = expression(query)
    if len(query.strip()) < 2 or not text:
        return found
    conn.execute('BEGIN')
    try:
        if conn.execute('PRAGMA user_version').fetchone()[0] != VERSION:
            return found
        switches = dict(conn.execute("SELECT key,value FROM settings WHERE profile='' AND key IN "
                                     "('search.enabled','search.message_text')").fetchall())
        mark('settings')
        if switches.get('search.enabled') != 'true':
            return found
        seen = set()
        for row in conn.execute(TITLES, (text, *LISTED, HISTORY, LIMIT)):
            seen.add(row[0])
            found.append((row[0], row[1], row[2], None))
        mark('titles')
        with_text = switches.get('search.message_text') == 'true' if message_text is None else message_text
        if len(found) < LIMIT and with_text:
            cursor = conn.execute(MESSAGES, (text, *LISTED, HISTORY))
            for row in cursor:
                if row[0] in seen:
                    continue
                seen.add(row[0])
                found.append((row[0], row[1], row[2], row[3][:SNIPPET]))
                if len(found) >= LIMIT:
                    break
            cursor.close()
        mark('messages')
        return found
    finally:
        conn.execute('COMMIT')
