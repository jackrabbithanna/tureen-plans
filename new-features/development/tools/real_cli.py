"""One real request for each command of `tureen` that a loaded model can serve (WP-92), against an LM Studio server:
`cli.main(argv)` in this process, in temporary folders, against a daemon it starts (`real_cli_daemon.py`, which
guards every request to a host). Not in git.

    D=$PWD/docs/new-features/development/tools
    flatpak build --share=network --filesystem=$D _flatpak sh -c 'meson compile -C _build >/dev/null &&
      PYTHONDONTWRITEBYTECODE=1 timeout 600 dbus-run-session -- python3 '"$D"'/real_cli.py "$PWD"' </dev/null
"""
import gettext
import json
import os
import sys
import tempfile
import time

root = sys.argv[1]
sys.path[:0] = [root, os.path.join(root, 'tests')]
base = tempfile.mkdtemp(prefix='tureen-real-cli-')
for name in ('XDG_RUNTIME_DIR', 'XDG_DATA_HOME', 'XDG_CONFIG_HOME', 'XDG_CACHE_HOME', 'XDG_STATE_HOME', 'HOME'):
    folder = os.path.join(base, name.lower())
    os.makedirs(folder, 0o700)
    os.environ[name] = folder
os.environ['GSETTINGS_BACKEND'] = 'memory'
os.environ.pop('FLATPAK_ID', None)
gettext.install('tureen')

import test_cli_commands as kit  # noqa: E402

MODEL = 'google/gemma-4-e2b'
RUNTIME, DATA = os.path.join(base, 'r'), os.path.join(base, 'd')
os.makedirs(DATA, 0o700)
os.environ['XDG_DATA_HOME'] = DATA  # the daemon's log of requests is written here
OPTIONS = {'runtime': RUNTIME, 'data': DATA,
           'command': [sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'real_cli_daemon.py'),
                       root, '--grace', '20']}
seen: list = []


def tureen(*argv, expect=0, cut=900):
    started = time.monotonic()
    status, out, err = kit.run_main(list(argv), None, **OPTIONS)
    took = time.monotonic() - started
    print(f'\n$ tureen {" ".join(argv)}\n  status {status} in {took:.1f} s', flush=True)
    for label, text in (('out', out), ('err', err)):
        if text:
            text = text if len(text) <= cut else text[:cut] + ' …'
            print('  ' + label + ': ' + text.rstrip('\n').replace('\n', '\n       '), flush=True)
    seen.append((' '.join(argv)[:70], status, expect))
    return status, out, err


schema = os.path.join(base, 'shape.json')
with open(schema, 'w', encoding='utf-8') as file:
    json.dump({'type': 'object', 'properties': {'colour': {'type': 'string'}}, 'required': ['colour']}, file)
note = os.path.join(base, 'note.txt')
with open(note, 'w', encoding='utf-8') as file:
    file.write('The secret word in this note is marmalade.\n')

tureen('hosts', 'list')
tureen('hosts', 'test')
tureen('models')
tureen('models', '--kind', 'embedding')
tureen('tools', 'list', cut=300)
tureen('tools', 'call', 'list_models', '--args', '{"kind": "chat"}', cut=500)
tureen('chat', '--host', 'Local', '--model', MODEL, 'Reply with the one word: hello.')
tureen('chat', '--model', MODEL, '--no-stream', '--file', note, 'What is the secret word in the note? One word.')
tureen('chat', '--host', 'Local', '--model', MODEL, '--schema', schema, 'Name one colour, as JSON.')
status, out, _err = tureen('chat', '--host', 'Local', '--model', MODEL, '--json', '--save',
                           'Reply with the one word: saved.', cut=400)
tureen('chat', '--host', 'Local', '--model', 'not-a-model', 'Hello.', expect=3)
tureen('chat', 'Hello.', expect=2)
status, out, _err = tureen('history', 'list', '--activity', '--json', cut=300)
sessions = [s for s in json.loads(out).get('sessions', []) if s.get('kind') == 'chat'] if status == 0 else []
if sessions:
    first = sessions[-1]['contextId']
    tureen('chat', '--continue', first, 'Now reply with the one word: again.')
    tureen('history', 'show', first)
    tureen('history', 'export', first, cut=500)
tureen('history', 'list')
tureen('history', 'list', '--activity')
tureen('chat', '--host', 'Local', '--model', MODEL, '--tool', 'list_models', '--trace',
       'Call the list_models tool with kind chat, then say how many models it listed.')
tureen('collections', 'list')
tureen('settings', 'get', 'activity.keep_days')
tureen('rules', 'list')

print('\n=== summary')
for words, status, expect in seen:
    print(f'{"as expected" if status == expect else "NOT EXPECTED":12} {status} (expected {expect})  {words}')
log = os.path.join(DATA, 'requests.log')
sent = [json.loads(line) for line in open(log, encoding='utf-8')] if os.path.exists(log) else []
print(f'requests to the server: {len(sent)}, naming a model: {sum(1 for s in sent if s[2])} '
      f'({sorted({s[2] for s in sent if s[2]})}); paths {sorted({(s[0], s[1]) for s in sent})}')
end = time.monotonic() + 40
while kit.ours(base) and time.monotonic() < end:
    time.sleep(0.5)
for pid in kit.ours(base):
    kit.signal_exactly(pid, base)
print('processes left:', kit.ours(base))
