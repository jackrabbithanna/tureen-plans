"""Step 6's first Stop and look (after WP-154): the scripted MCP server in each form over stdio and over HTTP, kept and
accepted through the repository, a test daemon with outside calls allowed, and the built launcher's `tureen tools list`
and typed `tureen tools call`. Then the daemon's log and the servers' logs are printed, and nothing may be left.

Run from the repository root inside the build folder, with this folder given to the sandbox:

    D=$PWD/docs/new-features/development/tools
    flatpak build --filesystem=$D _flatpak sh -c 'meson compile -C _build >/dev/null &&
      PYTHONDONTWRITEBYTECODE=1 timeout 400 dbus-run-session -- python3 '"$D"'/stop_look_6.py "$PWD"'

Every folder is a temporary one, set before anything is imported: no real data, no keyring, no model, no network.
The launcher is `_build/src/tureen` with only its `pkgdatadir` pointed at the source tree.
"""
import json
import os
import subprocess
import sys
import tempfile
import time

ROOT = os.path.abspath(sys.argv[1])
BASE = tempfile.mkdtemp(prefix='sl6')
for name, sub in (('HOME', 'h'), ('XDG_RUNTIME_DIR', 'r'), ('XDG_DATA_HOME', 'd'), ('XDG_CONFIG_HOME', 'c'),
                  ('XDG_CACHE_HOME', 'k'), ('XDG_STATE_HOME', 's')):
    os.environ[name] = os.path.join(BASE, sub)
    os.makedirs(os.environ[name], mode=0o700, exist_ok=True)
os.environ.pop('FLATPAK_ID', None)
sys.path[:0] = [ROOT, os.path.join(ROOT, 'tests')]
os.chdir(ROOT)

from src.database import DatabaseManager  # noqa: E402
from src.engine import attach  # noqa: E402
from src.engine.connection import hello  # noqa: E402
from src.mcp import client  # noqa: E402
from test_mcp_client_http import Harness  # noqa: E402
from test_mcp_tools import SCRIPT, TOOLS, script_of  # noqa: E402

VERSION = '0.21.0'
LIFE = 240.0
DATA = os.path.join(os.environ['XDG_DATA_HOME'], 'tureen')


def launcher() -> str:
    """The built launcher, its `pkgdatadir` a folder holding `tureen` as the source tree."""
    staged = os.path.join(BASE, 'app')
    os.makedirs(staged)
    os.symlink(os.path.join(ROOT, 'src'), os.path.join(staged, 'tureen'))
    text = open(os.path.join(ROOT, '_build', 'src', 'tureen'), encoding='utf-8').read()
    assert f"VERSION = '{VERSION}'" in text
    text = text.replace("pkgdatadir = '/app/share/tureen'", f'pkgdatadir = {staged!r}')
    path = os.path.join(BASE, 'tureen')
    with open(path, 'w', encoding='utf-8') as file:
        file.write(text)
    os.chmod(path, 0o755)
    return path


def tureen(path, *argv):
    done = subprocess.run([sys.executable, path, *argv], capture_output=True, text=True, timeout=120)
    print(f'\n$ tureen {" ".join(argv)}\n[status {done.returncode}]\n{done.stdout}{done.stderr}', flush=True)
    return done


def main() -> int:
    path = launcher()
    harness = Harness(script_of(os.path.join(BASE, 'web-record'), form='second'), life=LIFE)
    os.makedirs(DATA, exist_ok=True)
    db = DatabaseManager(os.path.join(DATA, 'tureen.db'))
    try:
        store = db.servers
        for name, fields in (('first', {'transport': 'stdio', 'command': sys.executable, 'arguments': [
                                str(SCRIPT), json.dumps(script_of(os.path.join(BASE, 'first-record'), form='first'))]}),
                             ('second', {'transport': 'stdio', 'command': sys.executable, 'arguments': [
                                 str(SCRIPT), json.dumps(script_of(os.path.join(BASE, 'second-record'),
                                                                   form='second'))]}),
                             ('web', {'transport': 'http', 'url': harness.url})):
            server_id = store.add(dict(fields, name=name))['id']
            store.keep_tool_list(server_id, {item['name']: (item, client.fingerprint(item)) for item in TOOLS})
            store.accept(server_id, ['echo', 'picture', 'files.read', 'fail'])
    finally:
        db.close()
    holder = attach.attach(hello('stop-and-look', VERSION, 'command'), None, None,
                           [sys.executable, os.path.join(ROOT, 'tests', 'daemon_child.py'), '--app',
                            '--life', str(LIFE), '--version', VERSION, '--grace', '2'], deadline=60)
    daemon_pid = holder.call('test/state', {}, 30)['pid']
    print(f'daemon {daemon_pid} at {BASE}', flush=True)
    try:
        tureen(path, 'tools', 'list')
        for server in ('first', 'second', 'web'):
            tureen(path, 'tools', 'call', f'{server}__echo', '--args', '{"q": "hi"}')
        tureen(path, 'tools', 'call', 'first__files_read', '--args', '{"q": "x"}')
        tureen(path, 'tools', 'call', 'second__picture', '--args', '{"q": "x"}')
        tureen(path, 'tools', 'call', 'web__fail', '--args', '{"q": "x"}')
        tureen(path, 'tools', 'call', 'web__change', '--args', '{"q": "x"}')
    finally:
        holder.close()
    end = time.monotonic() + 60
    while os.path.exists(f'/proc/{daemon_pid}') and time.monotonic() < end:
        try:
            if open(f'/proc/{daemon_pid}/stat').read().split(')')[-1].split()[0] == 'Z':
                break
        except OSError:
            break
        time.sleep(0.2)
    harness.stop()
    print('\n== daemon.log', flush=True)
    print(open(os.path.join(DATA, 'daemon.log'), encoding='utf-8', errors='replace').read()[-6000:])
    logs = os.path.join(DATA, 'mcp-logs')
    for name in sorted(os.listdir(logs)) if os.path.isdir(logs) else []:
        print(f'\n== mcp-logs/{name}')
        print(open(os.path.join(logs, name), encoding='utf-8', errors='replace').read()[-3000:])
    left = []
    for pid in os.listdir('/proc'):
        if pid.isdigit() and int(pid) != os.getpid():
            try:
                line = open(f'/proc/{pid}/cmdline', 'rb').read().replace(b'\0', b' ').decode(errors='replace')
            except OSError:
                continue
            if BASE in line:
                left.append((pid, line[:160]))
    print('\nLEFT RUNNING:', left or 'nothing')
    return 1 if left else 0


if __name__ == '__main__':
    sys.exit(main())
