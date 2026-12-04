"""WP-118's measurement: `tureen run` (the agent's loop) against Tureen's real tools on one real model, through
`cli.main(argv)` in this process, in temporary folders, against a daemon it starts (`real_agent_daemon.py`, which
guards every request to a host: the server alone, the named model alone, a budget of requests). Not in git.

    D=$PWD/docs/new-features/development/tools
    flatpak build --share=network --filesystem=$D _flatpak sh -c 'meson compile -C _build >/dev/null &&
      PYTHONDONTWRITEBYTECODE=1 REAL_MODELS=google/gemma-4-e2b timeout 900 dbus-run-session -- \
      python3 '"$D"'/real_agent.py "$PWD"' </dev/null

REAL_SERVER, REAL_PROVIDER, REAL_MODELS (one model) and REAL_KEY_FILE choose the host, as the daemon reads them.
"""
import gettext
import json
import os
import sys
import tempfile
import time

root = sys.argv[1]
sys.path[:0] = [root, os.path.join(root, 'tests')]
base = tempfile.mkdtemp(prefix='tureen-real-agent-')
for name in ('XDG_RUNTIME_DIR', 'XDG_DATA_HOME', 'XDG_CONFIG_HOME', 'XDG_CACHE_HOME', 'XDG_STATE_HOME', 'HOME'):
    folder = os.path.join(base, name.lower())
    os.makedirs(folder, 0o700)
    os.environ[name] = folder
os.environ['GSETTINGS_BACKEND'] = 'memory'
os.environ.pop('FLATPAK_ID', None)
gettext.install('tureen')

import test_cli_commands as kit  # noqa: E402

MODEL = os.environ.get('REAL_MODELS', 'google/gemma-4-e2b').split(',')[0]
RUNTIME, DATA = os.path.join(base, 'r'), os.path.join(base, 'd')
os.makedirs(DATA, 0o700)
os.environ['XDG_DATA_HOME'] = DATA
OPTIONS = {'runtime': RUNTIME, 'data': DATA,
           'command': [sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                    'real_agent_daemon.py'), root, '--grace', '20']}
seen: list = []


def tureen(*argv, cut=2500):
    started = time.monotonic()
    status, out, err = kit.run_main(list(argv), None, **OPTIONS)
    took = time.monotonic() - started
    print(f'\n$ tureen {" ".join(argv)}\n  status {status} in {took:.1f} s', flush=True)
    for label, text in (('out', out), ('err', err)):
        if text:
            text = text if len(text) <= cut else text[:cut] + ' …'
            print('  ' + label + ': ' + text.rstrip('\n').replace('\n', '\n       '), flush=True)
    seen.append((' '.join(argv)[:90], status, round(took, 1)))
    return status, out, err


def run(task, *more):
    return tureen('run', '--host', 'Local', '--model', MODEL, '--max-turns', '6', '--yes', 'paid', '--trace',
                  *more, task)


print(f'model: {MODEL}  server: {os.environ.get("REAL_SERVER", "http://10.0.0.136:1234")}')
tureen('hosts', 'test')
# 1. One tool, one call.
run('Call the list_models tool with kind "chat", then tell me how many models it listed.', '--tools', 'list_models')
# 2. No tool needed, all tools offered.
run('What is 17 + 25? Answer with the number only. You do not need any tool for this.')
# 3. A tool that asks a model: the orchestrator must name the host and model, or a role.
run('Use the generate_text tool to write a two-line poem about tea, then show me the poem.',
    '--tools', 'generate_text,list_models')
# 4. Two tools in order, the second using the first's result.
run('First call list_models with kind "chat". Then use generate_text, with one of the models it listed, to write '
    'one sentence about rain. Then give me that sentence.', '--tools', 'generate_text,list_models')

status, out, _err = tureen('history', 'list', '--activity', '--json', cut=200)
sessions = [s for s in json.loads(out).get('sessions', []) if s.get('kind') == 'agent'] if status == 0 else []
for session in sessions:
    tureen('history', 'show', session['contextId'], cut=6000)

print('\n=== summary')
for words, status, took in seen:
    print(f'{status}  {took:6.1f} s  {words}')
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
