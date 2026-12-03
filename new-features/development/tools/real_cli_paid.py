"""One real request for `decide`, `image`, `search` and `collections` (WP-92), against OpenRouter with a key file:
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

DECIDER, PAINTER, EMBEDDER = os.environ['REAL_MODELS'].split(',')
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



note = os.path.join(base, 'guide.md')
with open(note, 'w', encoding='utf-8') as file:
    file.write('# Operations guide\n\nThe maintenance window is Sunday from 02:00 to 04:00 UTC.\n\n'
               'Backups are written every night at 23:30 and kept for fourteen days.\n')
pictures = os.path.join(base, 'pictures')
os.makedirs(pictures)

tureen('hosts', 'list')
tureen('hosts', 'test')
tureen('models', '--kind', 'decision')
tureen('models', '--kind', 'image')
tureen('models', '--kind', 'embedding', cut=300)
tureen('decide', '--host', 'Local', '--model', DECIDER, '--state', 'The parcel arrived torn and wet.',
       '--question', 'damaged=noul', '--question', 'tone=choice:calm,annoyed,angry')
status, out, _err = tureen('image', '--host', 'Local', '--model', PAINTER, '-o', pictures + '/',
                           'A plain red circle on a white background')
for name in sorted(os.listdir(pictures)):
    with open(os.path.join(pictures, name), 'rb') as file:
        data = file.read()
    print(f'  written: {name}, {len(data)} bytes, begins {data[:12]!r}')
tureen('collections', 'create', 'handbook', '--host', 'Local', '--model', EMBEDDER)
tureen('collections', 'add', 'handbook', note)
tureen('collections', 'build', 'handbook')
tureen('collections', 'list')
tureen('search', 'handbook', 'When is the maintenance window?')
tureen('history', 'list', '--activity')
tureen('collections', 'delete', 'handbook', '--yes-delete')
tureen('collections', 'list')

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
