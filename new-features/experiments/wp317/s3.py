"""WP-317: the table of who takes the search tool, by OpenAI's count call alone (no reply is generated, nothing is
charged): every chat model the list gives that is not a dated snapshot, at no effort and at each effort, with the
tool and without it. Kept as `out/search-table.json`; each call's record is not kept apart.
usage: s3.py"""
import json
import os
import re
import time

import kit
from kit import SEARCH, call, user

LEFT_OUT = re.compile(r'(^|-)(tts|whisper|transcribe|audio|realtime|live|moderation|search|embedding|image|codex)(-|$)'
                      r'|^(tts|dall-e|sora|babbage|davinci|omni|computer|gpt-3|gpt-4-|gpt-4$|text-|chatgpt)')
SNAPSHOT = re.compile(r'-\d{4}-\d{2}-\d{2}$|-\d{4}$')
EFFORTS = (None, 'none', 'minimal', 'low', 'medium', 'high', 'xhigh', 'max')
OK = [user('Say only the word OK.')]


def count(model, effort, tool):
    body = {'model': model, 'input': OK}
    if tool:
        body['tools'] = [SEARCH]
    if effort is not None:
        body['reasoning'] = {'effort': effort}
    record = call('openai', 'count-scratch', 'POST', '/v1/responses/input_tokens', body, quiet=True)
    if record.get('status') == 200:
        return record['body'].get('input_tokens')
    error = (record.get('error') or {})
    return ((error.get('body') or {}).get('error') or {}).get('message') or error.get('words') or str(record.get('status'))


listed = call('openai', 'models', 'GET', '/v1/models', quiet=True)
names = sorted(m['id'] for m in listed['body']['data'] if not LEFT_OUT.search(m['id']) and not SNAPSHOT.search(m['id']))
print(len(names), 'models:', ' '.join(names))
table = {}
for name in names:
    row = {}
    for effort in EFFORTS:
        row[str(effort)] = {'plain': count(name, effort, False), 'search': count(name, effort, True)}
        time.sleep(0.15)
    table[name] = row
    shown = []
    for effort, found in row.items():
        plain, search = found['plain'], found['search']
        mark = ('-' if not isinstance(plain, int) else 'yes(+%d)' % (search - plain) if isinstance(search, int) else 'NO')
        shown.append('%s:%s' % (effort, mark))
    print('%-22s %s' % (name, '  '.join(shown)))
os.remove(os.path.join(kit.probe.OUT, 'openai-count-scratch.json'))
with open(os.path.join(kit.probe.OUT, 'search-table.json'), 'w') as handle:
    json.dump({'measured': '2026-12-25', 'by': 'POST /v1/responses/input_tokens', 'table': table}, handle, indent=1)
words = sorted({found['search'] for row in table.values() for found in row.values() if isinstance(found['search'], str)
                and isinstance(found['plain'], int)})
print('WHAT A REFUSAL OF THE TOOL SAYS:')
for each in words:
    print('   ', each)
