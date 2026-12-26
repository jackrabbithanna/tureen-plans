"""WP-317: the count call again for the models of Tureen's table that the list of 2026-12-25 no longer gives.
Kept as `out/search-table-unlisted.json`. usage: s3b.py"""
import json
import os
import time

import kit
from kit import SEARCH, call, user

NAMES = ('gpt-5', 'gpt-5-mini', 'gpt-5-nano', 'gpt-5-pro', 'o3', 'gpt-4.1-nano', 'gpt-5.3-codex')
EFFORTS = (None, 'none', 'minimal', 'low', 'medium', 'high', 'xhigh', 'max')
OK = [user('Say only the word OK.')]
table = {}
for name in NAMES:
    row = {}
    for effort in EFFORTS:
        found = {}
        for label, tool in (('plain', False), ('search', True)):
            body = {'model': name, 'input': OK}
            if tool:
                body['tools'] = [SEARCH]
            if effort is not None:
                body['reasoning'] = {'effort': effort}
            record = call('openai', 'count-scratch', 'POST', '/v1/responses/input_tokens', body, quiet=True)
            error = record.get('error') or {}
            found[label] = record['body'].get('input_tokens') if record.get('status') == 200 else (
                ((error.get('body') or {}).get('error') or {}).get('message') or error.get('words'))
            time.sleep(0.15)
        row[str(effort)] = found
    table[name] = row
    print(name)
    for effort, found in row.items():
        print('   %-8s plain=%s | search=%s' % (effort, str(found['plain'])[:90], str(found['search'])[:110]))
os.remove(os.path.join(kit.probe.OUT, 'openai-count-scratch.json'))
json.dump({'measured': '2026-12-25', 'table': table}, open(os.path.join(kit.probe.OUT, 'search-table-unlisted.json'), 'w'), indent=1)
