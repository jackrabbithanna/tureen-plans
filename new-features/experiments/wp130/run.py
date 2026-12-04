"""WP-130's timing driver: `tureen mcp`'s first answer, spawn to the first line on its standard output.

    run.py sandbox   inside `flatpak build _flatpak`, from the repository root: installs `_build` (prefix /app)
    run.py native    on the host, from the repository root, under the scratchpad venv's Python (3.14, sqlite_vec and
                     the lock's pure-Python packages added): installs `_build/wp130/nb` (prefix /usr/local)
    run.py report    the tables, from `_build/wp130/raw-*.json`

Each mode runs `meson install --destdir` into `_build/wp130/<mode>/dest`, then for each tree (`with`: as installed,
its `__pycache__` written by the install script; `without`: a copy with every `__pycache__` removed, run with
PYTHONDONTWRITEBYTECODE=1) and each case (`cold`: no daemon, the bridge starts `tests/daemon_child.py --app` through
the launcher's `@bindir@/tureen`, grace 0.5 s; `warm`: the driver started the daemon, grace 600 s, 1 s before) makes
a fresh copy of the tree and of `tests/`, a fresh base (HOME, XDG_*, the runtime folder, TMPDIR), and runs the bridge
1 + N times. The first run is that copy's first ever ("after install") and is kept apart; the next N are the series.

A run: `time.monotonic()` just before `Popen([python, launcher, 'mcp'])`, an `initialize` request written to its
standard input at once, the time the first whole line is read on its standard output (the daemon's fixed refusal,
checked), then standard input closed and the exit waited for on its pidfd (status 0 checked). Every process whose
command line names the base is ended by its own PID at the end. Nothing reaches /run/user or the user's data."""
import json
import os
import platform
import select
import shutil
import signal
import statistics
import subprocess
import sys
import time

ROOT = os.getcwd()
WP = os.path.join(ROOT, '_build', 'wp130')
N = 10
VERSION = '0.130-test'
DEADLINE = time.monotonic() + 3000
INIT = (json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': 'initialize',
                    'params': {'protocolVersion': '2025-11-25', 'capabilities': {},
                               'clientInfo': {'name': 'wp130', 'version': '1'}}}) + '\n').encode()


def log(*items):
    print(*items, flush=True)


def install(mode):
    """`meson install` into the mode's destination; the package folder (`…/share/tureen`)."""
    build = os.path.join(ROOT, '_build') if mode == 'sandbox' else os.path.join(WP, 'nb')
    dest = os.path.join(WP, mode, 'dest')
    shutil.rmtree(dest, ignore_errors=True)
    began = time.monotonic()
    made = subprocess.run(['meson', 'install', '-C', build, '--destdir', dest, '--quiet'], capture_output=True,
                          text=True, timeout=900, stdin=subprocess.DEVNULL)
    took = time.monotonic() - began
    if made.returncode:
        raise SystemExit(f'meson install failed: {made.stdout}{made.stderr}')
    prefix = json.loads(subprocess.run(['meson', 'introspect', build, '--buildoptions'], capture_output=True,
                                       text=True, check=True, timeout=120).stdout)
    value = {option['name']: option['value'] for option in prefix}
    package = os.path.join(dest + value['prefix'], value['datadir'], 'tureen')
    return package, round(took, 2)


def pyc_facts(package):
    """How many .pyc the install wrote under the package, and their invalidation flags (3: checked hash)."""
    flags, count = set(), 0
    for folder, _dirs, files in os.walk(package):
        for name in files:
            if name.endswith('.pyc'):
                count += 1
                with open(os.path.join(folder, name), 'rb') as file:
                    flags.add(int.from_bytes(file.read(8)[4:8], 'little'))
    sources = sum(1 for folder, _d, files in os.walk(os.path.join(package, 'tureen')) for name in files
                  if name.endswith('.py'))
    return {'pyc': count, 'py': sources, 'flags': sorted(flags)}


def source_pyc():
    """The .pyc files in the repository's src/ and their newest time: an install must add none."""
    found = [os.path.join(folder, name) for folder, _d, files in os.walk(os.path.join(ROOT, 'src'))
             for name in files if name.endswith('.pyc')]
    return {'count': len(found), 'newest': max((os.stat(path).st_mtime for path in found), default=0)}


def tree(package, mode, name, case, keep):
    """A copy of the installed package (`keep`: its bytecode, else none), a root for the daemon (`src` → the copy's
    `tureen`, `tests` a copy), a base of folders, the launcher and its `@bindir@/tureen`."""
    base = os.path.join(WP, f'{name[0]}{case[0]}')  # short: the socket's path has at most 107 bytes
    shutil.rmtree(base, ignore_errors=True)
    os.makedirs(base)
    copy = os.path.join(base, 'pkg')
    shutil.copytree(package, copy, symlinks=True,
                    ignore=None if keep else shutil.ignore_patterns('__pycache__'))
    root = os.path.join(base, 'root')
    os.makedirs(root)
    os.symlink(os.path.join(copy, 'tureen'), os.path.join(root, 'src'))
    shutil.copytree(os.path.join(ROOT, 'tests'), os.path.join(root, 'tests'),
                    ignore=shutil.ignore_patterns('__pycache__'))
    env = {key: value for key, value in os.environ.items()
           if key not in ('PYTHONPYCACHEPREFIX', 'PYTHONDONTWRITEBYTECODE', 'TUREEN_DEBUG', 'PYTHONPATH')}
    for key, short in (('HOME', 'h'), ('XDG_DATA_HOME', 'd'), ('XDG_CONFIG_HOME', 'c'), ('XDG_CACHE_HOME', 'k'),
                       ('XDG_STATE_HOME', 's'), ('XDG_RUNTIME_DIR', 'r'), ('TMPDIR', 't')):
        env[key] = os.path.join(base, short)
        os.makedirs(env[key], 0o700)
    if env.get('FLATPAK_ID'):
        os.makedirs(os.path.join(env['XDG_RUNTIME_DIR'], 'app', env['FLATPAK_ID']), 0o700)
    if not keep:
        env['PYTHONDONTWRITEBYTECODE'] = '1'
    bindir = os.path.join(base, 'bin')
    os.makedirs(bindir)
    child = os.path.join(root, 'tests', 'daemon_child.py')
    text = open(os.path.join(ROOT, 'src', 'tureen.in')).read()
    for key, value in (('@PYTHON@', sys.executable), ('@VERSION@', VERSION), ('@pkgdatadir@', copy),
                       ('@localedir@', os.path.join(copy, 'locale')), ('@bindir@', bindir)):
        text = text.replace(key, value)
    launcher = os.path.join(bindir, 'launch')
    with open(launcher, 'w') as file:
        file.write(text)
    with open(os.path.join(bindir, 'tureen'), 'w') as file:
        file.write('import os, sys\n'
                   f'os.chdir({root!r})\n'
                   f'os.execv(sys.executable, [sys.executable, {child!r}, "--app", "--version", {VERSION!r}, '
                   '"--life", "120", "--grace", "0.5", *sys.argv[2:]])\n')
    return base, env, launcher, child, root


def mine(base):
    found = []
    for entry in os.listdir('/proc'):
        if not entry.isdigit() or int(entry) == os.getpid():
            continue
        try:
            cmd = open(f'/proc/{entry}/cmdline', 'rb').read().replace(b'\0', b' ').decode(errors='replace')
        except OSError:
            continue
        if base in cmd:
            found.append((int(entry), cmd))
    return found


def wait_none(base, limit=15.0):
    end = time.monotonic() + limit
    while time.monotonic() < end:
        if not mine(base):
            return []
        time.sleep(0.02)
    return mine(base)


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


def once(env, launcher, cwd):
    """(seconds to the first line, the line, seconds to exit, status, standard error)."""
    assert time.monotonic() < DEADLINE, 'past the deadline'
    err_path = os.path.join(cwd, 'bridge.err')
    with open(err_path, 'wb') as err:
        began = time.monotonic()
        process = subprocess.Popen([sys.executable, launcher, 'mcp'], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                   stderr=err, env=env, cwd=cwd)
        try:
            process.stdin.write(INIT)
            process.stdin.flush()
            fd = process.stdout.fileno()
            held = b''
            end = began + 60
            while b'\n' not in held:
                ready, _, _ = select.select([fd], [], [], max(0.0, end - time.monotonic()))
                if not ready:
                    raise SystemExit('no answer within 60 s')
                data = os.read(fd, 65536)
                if not data:
                    break
                held += data
            first = time.monotonic() - began
            process.stdin.close()
            pidfd = os.pidfd_open(process.pid)
            try:
                ready, _, _ = select.select([pidfd], [], [], 30)
            finally:
                os.close(pidfd)
            exited = time.monotonic() - began
            if not ready:
                raise SystemExit('the bridge did not exit within 30 s of its input closing')
            status = process.wait()
        finally:
            if process.poll() is None:
                process.kill()  # our own child, by its own PID
                process.wait(10)
            process.stdout.close()
    return first, held.split(b'\n', 1)[0], exited, status, open(err_path, 'rb').read()


def series(mode, package, name, keep, case):
    base, env, launcher, child, root = tree(package, mode, name, case, keep)
    record = {'tree': name, 'case': case, 'times': [], 'exits': []}
    daemon = None
    try:
        if case == 'warm':
            # The folders `attach.runtime_folder` and `data_folder` name for this environment.
            app = env.get('FLATPAK_ID')
            runtime = os.path.join(env['XDG_RUNTIME_DIR'], *(('app', app) if app else ('tureen',)))
            data = os.path.join(env['XDG_DATA_HOME'], 'tureen')
            out = open(os.path.join(base, 'daemon.out'), 'wb')
            began = time.monotonic()
            daemon = subprocess.Popen([sys.executable, child, '--app', '--version', VERSION, '--life', '900',
                                       '--runtime', runtime, '--data', data, '--grace', '600'],
                                      stdin=subprocess.DEVNULL, stdout=out, stderr=out, env=env, cwd=root)
            end = time.monotonic() + 60
            while not os.path.exists(os.path.join(runtime, 'tureen.sock')):
                assert time.monotonic() < end and daemon.poll() is None, 'the daemon did not serve'
                time.sleep(0.02)
            record['daemon_serving_s'] = round(time.monotonic() - began, 3)
            time.sleep(1.0)
        for index in range(N + 1):
            if case == 'cold':
                left = wait_none(base)
                assert not left, left
            first, line, exited, status, err = once(env, launcher, base)
            answer = json.loads(line)
            assert answer.get('id') == 1 and answer['error']['code'] == -32601, line
            assert status == 0 and err == b'', (status, err)
            if index == 0:
                record['first_after_install_ms'] = round(first * 1000, 1)
            else:
                record['times'].append(round(first * 1000, 1))
                record['exits'].append(round(exited * 1000, 1))
        if case == 'warm':
            record['one_daemon'] = [pid for pid, _ in mine(base)] == [daemon.pid]
    finally:
        if daemon is not None:
            end_exactly(daemon.pid)
            record['daemon_exit'] = daemon.wait(10)
        left = wait_none(base, 10)
        for pid, cmd in left:
            log('ending leftover', pid, cmd)
            end_exactly(pid)
        record['left'] = [pid for pid, _ in mine(base)]
    times = record['times']
    record.update(median=statistics.median(times), min=min(times), max=max(times))
    log(mode, name, case, 'first', record['first_after_install_ms'], 'median', record['median'],
        f"({record['min']} to {record['max']})")
    shutil.rmtree(base, ignore_errors=True)
    return record


def main(mode):
    before = source_pyc()
    package, took = install(mode)
    results = {'mode': mode, 'python': sys.version, 'executable': sys.executable, 'machine': platform.uname()._asdict(),
               'cpus': os.cpu_count(), 'FLATPAK_ID': os.environ.get('FLATPAK_ID'), 'install_s': took,
               'installed': pyc_facts(package), 'source_pyc_before': before, 'source_pyc_after': source_pyc(),
               'runs': []}
    log(json.dumps({key: results[key] for key in ('mode', 'python', 'install_s', 'installed')}))
    for name, keep in (('with', True), ('without', False)):
        for case in ('cold', 'warm'):
            results['runs'].append(series(mode, package, name, keep, case))
    with open(os.path.join(WP, f'raw-{mode}.json'), 'w') as file:
        json.dump(results, file, indent=1)
    log('LEFT', [run['left'] for run in results['runs']])


def report():
    for mode in ('native', 'sandbox'):
        path = os.path.join(WP, f'raw-{mode}.json')
        if not os.path.exists(path):
            continue
        found = json.load(open(path))
        print(f"{mode}: Python {found['python'].split()[0]}, installed {found['installed']}, "
              f"src .pyc before/after {found['source_pyc_before']} {found['source_pyc_after']}")
        for run in found['runs']:
            print(f"| {mode} | {run['tree']} | {run['case']} | {run['median']:.1f} ({run['min']:.1f} to "
                  f"{run['max']:.1f}) | {run['first_after_install_ms']:.1f} | exit {statistics.median(run['exits']):.1f}"
                  f" | {run.get('daemon_serving_s', '')} | left {run['left']}")


if __name__ == '__main__':
    if sys.argv[1] == 'report':
        report()
    else:
        main(sys.argv[1])
