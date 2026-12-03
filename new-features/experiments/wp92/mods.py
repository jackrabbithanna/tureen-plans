"""WP-92: what a command has loaded when it ends, from sys.modules (importtime misses importlib.import_module), and the
interpreter's own start. Inside `flatpak build`, with the folders run.py made. Scratch; removed afterwards."""
import json
import os
import select
import signal
import statistics
import subprocess
import sys
import time

ROOT = os.getcwd()
WP = os.path.join(ROOT, '_build', 'wp92')
BASE = os.path.join(WP, 'b')
CHILD = os.path.join(ROOT, 'tests', 'daemon_child.py')
VERSION = '0.92-test'
WRAP = r'''
import json, runpy, sys
launcher, out = sys.argv[1], sys.argv[2]
sys.argv = [launcher, *sys.argv[3:]]
status = None
try:
    runpy.run_path(launcher, run_name='__main__')
except SystemExit as stop:
    status = stop.code
names = sorted(sys.modules)
json.dump({'status': status, 'count': len(names), 'tureen': [n for n in names if n.startswith('tureen')],
           'gi': 'gi' in names, 'GLib': 'gi.repository.GLib' in names, 'Gio': 'gi.repository.Gio' in names,
           'Gtk': 'gi.repository.Gtk' in names, 'jsonschema': 'jsonschema' in names, 'asyncio': 'asyncio' in names,
           'providers': [n for n in names if n.startswith('tureen.providers')],
           'knowledge': 'tureen.knowledge' in names}, open(out, 'w'))
'''


def env_of():
    env = dict(os.environ)
    for name, short in (('HOME', 'h'), ('XDG_DATA_HOME', 'd'), ('XDG_CONFIG_HOME', 'c'), ('XDG_CACHE_HOME', 'k'),
                        ('XDG_STATE_HOME', 's'), ('XDG_RUNTIME_DIR', 'r')):
        env[name] = os.path.join(BASE, short)
    env['TMPDIR'] = os.path.join(BASE, 'tmp')
    env['PYTHONPYCACHEPREFIX'] = os.path.join(WP, 'pyc')
    env.pop('PYTHONDONTWRITEBYTECODE', None)
    return env


def mine():
    found = []
    for entry in os.listdir('/proc'):
        if entry.isdigit() and int(entry) != os.getpid():
            try:
                cmd = open(f'/proc/{entry}/cmdline', 'rb').read().replace(b'\0', b' ').decode(errors='replace')
            except OSError:
                continue
            if BASE in cmd:
                found.append(int(entry))
    return found


def gone(limit=15.0):
    end = time.monotonic() + limit
    while mine() and time.monotonic() < end:
        time.sleep(0.05)
    assert not mine(), mine()


def end_exactly(pid):
    try:
        os.kill(pid, signal.SIGTERM)
    except ProcessLookupError:
        return


def wrapped(env, argv):
    out = os.path.join(WP, 'out', 'mods.json')
    process = subprocess.run([sys.executable, '-c', WRAP, os.path.join(BASE, 'pkg', 'launch'), out, *argv],
                             stdin=subprocess.DEVNULL, capture_output=True, env=env, cwd=BASE, timeout=60)
    return json.load(open(out))


def timed(env, argv, n=15):
    times = []
    for i in range(n + 1):
        began = time.monotonic()
        process = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                   stderr=subprocess.DEVNULL, env=env, cwd=BASE)
        fd = os.pidfd_open(process.pid)
        ready, _, _ = select.select([fd], [], [], 60)
        os.close(fd)
        took = time.monotonic() - began
        assert ready
        process.wait()
        if i:
            times.append(took * 1000)
    return {'n': n, 'median': round(statistics.median(times), 1), 'min': round(min(times), 1),
            'max': round(max(times), 1)}


def main():
    env = env_of()
    results = {'python_pass': timed(env, [sys.executable, '-c', 'pass']),
               'python_import_gi_glib': timed(env, [sys.executable, '-c', 'from gi.repository import GLib'])}
    gone()
    results['version'] = wrapped(env, ['--version'])
    results['complete_none'] = wrapped(env, ['complete', 'tools'])
    results['cold_tools_list'] = wrapped(env, ['tools', 'list'])
    gone()
    sys.path.insert(0, ROOT)
    from src.engine import attach
    runtime, data = attach.runtime_folder(env), attach.data_folder(env)
    log = open(os.path.join(WP, 'out', 'daemon2.out'), 'wb')
    daemon = subprocess.Popen([sys.executable, CHILD, '--app', '--kit', '--version', VERSION, '--life', '300',
                               '--runtime', runtime, '--data', data, '--grace', '300'], stdin=subprocess.DEVNULL,
                              stdout=log, stderr=log, env=env, cwd=ROOT)
    try:
        end = time.monotonic() + 30
        while not os.path.exists(os.path.join(runtime, 'tureen.sock')):
            assert time.monotonic() < end
            time.sleep(0.05)
        time.sleep(1)
        results['warm_tools_list'] = wrapped(env, ['tools', 'list'])
        results['complete_running'] = wrapped(env, ['complete', 'tools'])
        results['warm_tools_call'] = wrapped(env, ['tools', 'call', 'kit_read', '--args', '{"key": "a"}'])
        results['only_one_daemon'] = mine() == [daemon.pid]
    finally:
        end_exactly(daemon.pid)
        results['daemon_exit'] = daemon.wait(10)
        log.close()
    gone(10)
    results['left'] = mine()
    json.dump(results, open(os.path.join(WP, 'out', 'mods_results.json'), 'w'), indent=1)
    for key, value in results.items():
        print(key, json.dumps(value))


if __name__ == '__main__':
    main()
