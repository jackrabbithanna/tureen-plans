"""WP-346: the harness. WP-242's `probe.call` (Tureen's own `Transport`; the key is read as a request is sent and never
printed or kept; request ids, organisation and account are taken out of what is kept), writing into this folder's
`out/`. Run on the host from this folder. Nothing sent names a person or a project: the prompts are in the scripts."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'wp242'))
import probe  # noqa: E402

probe.OUT = os.path.join(HERE, 'out')
NAMES = ('user_id', 'creator_user_id', 'label', 'workspace_id', 'organization_id')


def _clean(value):
    if isinstance(value, dict):
        return {key: _clean(item) for key, item in value.items() if key not in NAMES}
    if isinstance(value, list):
        return [_clean(item) for item in value]
    return value


def call(service, name, *args, **kwargs):
    """`probe.call`, with what names the account's user (`NAMES`) taken out of the kept file and of the record."""
    record = _clean(probe.call(service, name, *args, **kwargs))
    with open(os.path.join(probe.OUT, '%s-%s.json' % (service, name)), 'w') as handle:
        handle.write(json.dumps(record, indent=1, ensure_ascii=False) + '\n')
    return record


# About 700 tokens of plain text with no fact in it, to make a prefix long enough to be cached.
PAD = ' '.join('Line %d of the handbook says that every shelf is dusted on the first working day of the month.' % n
               for n in range(1, 61))


def words(record):
    """Why a request was refused, as the service said it; 'taken' for a 200."""
    if record.get('status') == 200:
        return 'taken'
    error = record.get('error') or {}
    body = error.get('body')
    return '%s %s' % (record.get('status'), json.dumps(body if body is not None else error.get('words'))[:600])


def stream_events(record):
    """The JSON of each `data:` line of a kept stream."""
    found = []
    for line in record.get('lines') or []:
        if line.startswith('data:'):
            try:
                found.append(json.loads(line[5:]))
            except ValueError:
                pass
    return found
