"""WP-92's timing driver, run inside `flatpak build _flatpak` from the repository root. Scratch; removed afterwards.

Every process gets HOME, XDG_* and XDG_RUNTIME_DIR in folders under _build/wp92/b. Daemons: `tests/daemon_child.py
--app --kit`, either started here (warm) or started by the launcher through its @bindir@/tureen (cold), each with an
alarm (--life). Every process whose command line names this folder is ended by its exact PID at the end."""
import json
import os
import platform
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
OUT = os.path.join(WP, 'out')
os.makedirs(OUT, exist_ok=True)
DEADLINE = time.monotonic() + 1200


def log(*items):
    print(*items, flush=True)


def setup():
    os.makedirs(BASE, exist_ok=False)
    env = dict(os.environ)
    for name, short in (('HOME', 'h'), ('XDG_DATA_HOME', 'd'), ('XDG_CONFIG_HOME', 'c'), ('XDG_CACHE_HOME', 'k'),
                        ('XDG_STATE_HOME', 's'), ('XDG_RUNTIME_DIR', 'r')):
        env[name] = os.path.join(BASE, short)
        os.makedirs(env[name], 0o700)
    env['TMPDIR'] = os.path.join(BASE, 'tmp')
    os.makedirs(env['TMPDIR'], 0o700)
    # As flatpak makes it for an app: the app's own folder under the runtime folder.
    if env.get('FLATPAK_ID'):
        os.makedirs(os.path.join(env['XDG_RUNTIME_DIR'], 'app', env['FLATPAK_ID']), 0o700)
    env['PYTHONPYCACHEPREFIX'] = os.path.join(WP, 'pyc')
    env.pop('PYTHONDONTWRITEBYTECODE', None)
    env.pop('TUREEN_DEBUG', None)
    package = os.path.join(BASE, 'pkg')
    os.makedirs(package)
    os.symlink(os.path.join(ROOT, 'src'), os.path.join(package, 'tureen'))
    bindir = os.path.join(BASE, 'bin')
    os.makedirs(bindir)
    text = open(os.path.join(ROOT, 'src', 'tureen.in')).read()
    for key, value in (('@PYTHON@', sys.executable), ('@VERSION@', VERSION), ('@pkgdatadir@', package),
                       ('@localedir@', os.path.join(package, 'locale')), ('@bindir@', bindir)):
        text = text.replace(key, value)
    launcher = os.path.join(package, 'launch')
    open(launcher, 'w').write(text)
    # The daemon the launcher starts: daemon_child, the application's kinds and the test tools, grace 0.5 s, alarm.
    open(os.path.join(bindir, 'tureen'), 'w').write(
        'import os, sys\n'
        f'os.chdir({ROOT!r})\n'
        f'os.execv(sys.executable, [sys.executable, {CHILD!r}, "--app", "--kit", "--version", {VERSION!r}, '
        '"--life", "120", "--grace", "0.5", *sys.argv[2:]])\n')
    return env, launcher


def mine():
    """Processes other than this one whose command line names BASE."""
    found = []
    for entry in os.listdir('/proc'):
        if not entry.isdigit() or int(entry) == os.getpid():
            continue
        try:
            cmd = open(f'/proc/{entry}/cmdline', 'rb').read().replace(b'\0', b' ').decode(errors='replace')
        except OSError:
            continue
        if BASE in cmd:
            found.append((int(entry), cmd))
    return found


def wait_none(limit=15.0):
    end = time.monotonic() + limit
    while time.monotonic() < end:
        left = mine()
        if not left:
            return []
        time.sleep(0.05)
    return mine()


def end_exactly(pid):
    try:
        os.kill(pid, signal.SIGTERM)
    except ProcessLookupError:
        return
    end = time.monotonic() + 5
    while time.monotonic() < end:
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return
        time.sleep(0.05)
    try:
        os.kill(pid, signal.SIGKILL)
    except ProcessLookupError:
        pass


def once(env, launcher, argv, python=()):
    """Spawn to exit of one launcher process; (seconds, status, out, err)."""
    assert time.monotonic() < DEADLINE, 'past the deadline'
    out_path, err_path = os.path.join(OUT, 'o'), os.path.join(OUT, 'e')
    with open(out_path, 'wb') as out, open(err_path, 'wb') as err:
        began = time.monotonic()
        process = subprocess.Popen([sys.executable, *python, launcher, *argv], stdin=subprocess.DEVNULL, stdout=out,
                                   stderr=err, env=env, cwd=BASE)
        # Popen.wait(timeout) polls in steps up to 50 ms; a pidfd is readable the moment the child exits.
        fd = os.pidfd_open(process.pid)
        try:
            ready, _, _ = select.select([fd], [], [], 60)
        finally:
            os.close(fd)
        took = time.monotonic() - began
        if not ready:
            process.kill()  # our own child, by its own PID
            process.wait(10)
            raise SystemExit(f'{argv} did not end within 60 s')
        status = process.wait()
    return took, status, open(out_path, 'rb').read(), open(err_path, 'rb').read()


def series(env, launcher, argv, n, between=None, ok=(0,)):
    times = []
    for i in range(n + 1):  # the first is a warm-up, discarded
        if between:
            between()
        took, status, out, err = once(env, launcher, argv)
        if status not in ok:
            raise SystemExit(f'{argv} ended {status}: {err[-600:]!r}')
        if i:
            times.append(took * 1000)
    return {'argv': argv, 'n': n, 'median': statistics.median(times), 'min': min(times), 'max': max(times),
            'times': [round(t, 1) for t in times], 'out_head': out[:200].decode(errors='replace')}


def imports(env, launcher, argv):
    took, status, out, err = once(env, launcher, argv, python=('-X', 'importtime'))
    lines = [line for line in err.decode(errors='replace').splitlines() if line.startswith('import time:')][1:]
    modules, top = [], []
    for line in lines:
        cumulative_us = int(line.split('|')[1].strip())
        raw = line.rsplit('|', 1)[1]
        name = raw.strip()
        modules.append(name)
        depth = (len(raw) - len(raw.lstrip(' ')) - 1) // 2
        if depth == 0:
            top.append((cumulative_us, name))
    total = sum(us for us, _ in top)
    heavy = sorted(top, reverse=True)[:8]
    tureen = sorted(m for m in modules if m.startswith('tureen'))
    return {'argv': argv, 'status': status, 'modules': len(modules), 'tureen_modules': len(tureen),
            'tureen': tureen, 'gi': 'gi' in modules, 'GLib': 'gi.repository.GLib' in modules or 'gi._gi' in modules,
            'gi_repository_GLib': 'gi.repository.GLib' in modules, 'Gio': 'gi.repository.Gio' in modules,
            'Gtk': 'gi.repository.Gtk' in modules, 'jsonschema': 'jsonschema' in modules,
            'asyncio': 'asyncio' in modules, 'providers': any(m.startswith('tureen.providers') for m in modules),
            'import_ms': round(total / 1000, 1), 'heavy_ms': [(round(us / 1000, 1), name) for us, name in heavy],
            'who_imports_gi': who_imports(lines, 'gi')}


def who_imports(lines, target):
    """The chain of parents of the first import of `target`, from importtime's nesting."""
    stack = []
    for line in lines:
        raw = line.rsplit('|', 1)[1]
        depth = (len(raw) - len(raw.lstrip(' ')) - 1) // 2
        name = raw.strip()
        # importtime prints children before parents: collect then resolve
        stack.append((depth, name))
    for index, (depth, name) in enumerate(stack):
        if name == target:
            chain = [name]
            want = depth - 1
            for later_depth, later_name in stack[index + 1:]:
                if later_depth == want:
                    chain.append(later_name)
                    want -= 1
                    if want < 0:
                        break
            return chain
    return None


def main():
    env, launcher = setup()
    results = {'machine': {
        'uname': platform.uname()._asdict(), 'python': sys.version,
        'model': open('/proc/device-tree/model', 'rb').read().rstrip(b'\0').decode() if os.path.exists(
            '/proc/device-tree/model') else None,
        'cpus': os.cpu_count(), 'FLATPAK_ID': os.environ.get('FLATPAK_ID')}}
    log(json.dumps(results['machine']))
    # Uncached bytecode: the very first start, compiling into PYTHONPYCACHEPREFIX (n=1), cold.
    took, status, out, err = once(env, launcher, ['tools', 'list'])
    results['uncached_cold_tools_list'] = {'ms': round(took * 1000, 1), 'status': status}
    log('uncached cold tools list', took, status, err[-300:])
    left = wait_none()
    assert not left, left
    results['version'] = series(env, launcher, ['--version'], 15)
    log('version', results['version']['median'])
    # Cold: no daemon; the command's attach starts daemon_child through @bindir@/tureen; between runs, wait until it
    # has gone (grace 0.5 s).
    def gone():
        left = wait_none()
        assert not left, left
    results['cold_tools_list'] = series(env, launcher, ['tools', 'list'], 10, between=gone)
    log('cold tools list', results['cold_tools_list']['median'])
    results['cold_tools_call'] = series(env, launcher, ['tools', 'call', 'kit_read', '--args', '{"key": "a"}'],
                                        10, between=gone)
    log('cold tools call', results['cold_tools_call']['median'], results['cold_tools_call']['out_head'])
    gone()
    results['complete_none'] = series(env, launcher, ['complete', 'tools'], 15)
    log('complete none', results['complete_none']['median'], repr(results['complete_none']['out_head']))
    assert not mine(), 'complete started something'
    results['imports_version'] = imports(env, launcher, ['--version'])
    results['imports_complete_none'] = imports(env, launcher, ['complete', 'tools'])
    gone()
    results['imports_cold_tools_list'] = imports(env, launcher, ['tools', 'list'])
    gone()
    # Warm: a daemon started here, grace 600 s, alarm 900 s.
    daemon_out = open(os.path.join(OUT, 'daemon.out'), 'wb')
    sys.path.insert(0, ROOT)
    from src.engine import attach
    runtime, data = attach.runtime_folder(env), attach.data_folder(env)
    results['folders'] = [runtime, data]
    daemon = subprocess.Popen([sys.executable, CHILD, '--app', '--kit', '--version', VERSION, '--life', '900',
                               '--runtime', runtime, '--data', data, '--grace', '600'], stdin=subprocess.DEVNULL,
                              stdout=daemon_out, stderr=daemon_out, env=env, cwd=ROOT)
    results['warm_daemon_pid'] = daemon.pid
    try:
        end = time.monotonic() + 30
        while not os.path.exists(os.path.join(runtime, 'tureen.sock')):
            assert time.monotonic() < end, 'the daemon did not serve'
            time.sleep(0.05)
        time.sleep(1.0)
        assert [pid for pid, _ in mine()] == [daemon.pid], mine()
        results['warm_tools_list'] = series(env, launcher, ['tools', 'list'], 15)
        log('warm tools list', results['warm_tools_list']['median'])
        results['warm_tools_list_json'] = series(env, launcher, ['tools', 'list', '--json'], 15)
        log('warm tools list json', results['warm_tools_list_json']['median'])
        results['complete_running'] = series(env, launcher, ['complete', 'tools'], 15)
        log('complete running', results['complete_running']['median'], repr(results['complete_running']['out_head']))
        results['warm_tools_call'] = series(env, launcher, ['tools', 'call', 'kit_read', '--args', '{"key": "a"}'], 15)
        log('warm tools call', results['warm_tools_call']['median'])
        results['warm_only_one_daemon'] = [pid for pid, _ in mine()] == [daemon.pid]
        results['imports_warm_tools_list'] = imports(env, launcher, ['tools', 'list'])
        results['imports_complete_running'] = imports(env, launcher, ['complete', 'tools'])
        results['imports_warm_tools_call'] = imports(env, launcher, ['tools', 'call', 'kit_read', '--args',
                                                                    '{"key": "a"}'])
    finally:
        end_exactly(daemon.pid)
        results['warm_daemon_exit'] = daemon.wait(10)
        daemon_out.close()
    left = wait_none(10)
    for pid, cmd in left:
        log('ending leftover', pid, cmd)
        end_exactly(pid)
    results['left_at_end'] = [pid for pid, _ in mine()]
    json.dump(results, open(os.path.join(OUT, 'results.json'), 'w'), indent=1)
    log('LEFT', results['left_at_end'])


if __name__ == '__main__':
    main()
