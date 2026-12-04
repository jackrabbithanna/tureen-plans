"""Step 5's first stop and look, its timing driver: `tureen mcp`'s first answer with the real MCP server behind it,
spawn to the first line on its standard output. WP-130's driver (`../wp130/run.py`), changed only where said here.

    run.py sandbox   inside `flatpak build _flatpak`, from the repository root: installs `_build` (prefix /app)
    run.py native    on the host, from the repository root, under WP-130's scratchpad venv's Python: installs
                     `_build/stop5a/nb` (prefix /usr/local), which must be configured and compiled first
    run.py report    the rows, from `_build/stop5a/raw-*.json`

As WP-130: `meson install --destdir` into `_build/stop5a/<mode>/dest`; the tree as installed (bytecode written by the
install script; no "without" tree this time); for each case (`cold`: no daemon, the bridge starts
`tests/daemon_child.py --app` through the launcher's `@bindir@/tureen`, grace 0.5 s; `warm`: the driver started the
daemon, grace 600 s, 1 s before) and each form (`first`: an `initialize` request; `second`: a `server/discover`
request carrying 2026-07-28's `_meta`), a fresh copy of the tree and of `tests/`, a fresh base, and 1 + N runs, the
first kept apart. Each answer is checked: id 1, a result (not an error), the revision agreed or offered, and the whole
line valid against that revision's schema (`tests/mcp_schema.py`). Every process whose command line names the base
is ended by its own PID at the end. Nothing reaches /run/user or the user's data."""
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
sys.path.insert(0, os.path.join(ROOT, 'tests'))
import mcp_schema  # noqa: E402

WP = os.path.join(ROOT, '_build', 'stop5a')
N = 10
VERSION = '0.135-test'
DEADLINE = time.monotonic() + 3000
REQUESTS = {
    'first': {'jsonrpc': '2.0', 'id': 1, 'method': 'initialize',
              'params': {'protocolVersion': '2025-11-25', 'capabilities': {},
                         'clientInfo': {'name': 'stop5a', 'version': '1'}}},
    'second': {'jsonrpc': '2.0', 'id': 1, 'method': 'server/discover',
               'params': {'_meta': {'io.modelcontextprotocol/protocolVersion': '2026-07-28',
                                    'io.modelcontextprotocol/clientCapabilities': {},
                                    'io.modelcontextprotocol/clientInfo': {'name': 'stop5a', 'version': '1'}}}},
}
REVISION = {'first': mcp_schema.LATEST, 'second': mcp_schema.MODERN}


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


def tree(package, case, form):
    """A copy of the installed package with its bytecode, a root for the daemon (`src` → the copy's `tureen`,
    `tests` a copy), a base of folders, the launcher and its `@bindir@/tureen`."""
    base = os.path.join(WP, f'{case[0]}{form[0]}')  # short: the socket's path has at most 107 bytes
    shutil.rmtree(base, ignore_errors=True)
    os.makedirs(base)
    copy = os.path.join(base, 'pkg')
    shutil.copytree(package, copy, symlinks=True)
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


def once(env, launcher, cwd, request):
    """(seconds to the first line, the line, seconds to exit, status, standard error)."""
    assert time.monotonic() < DEADLINE, 'past the deadline'
    err_path = os.path.join(cwd, 'bridge.err')
    with open(err_path, 'wb') as err:
        began = time.monotonic()
        process = subprocess.Popen([sys.executable, launcher, 'mcp'], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                   stderr=err, env=env, cwd=cwd)
        try:
            process.stdin.write(request)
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


def checked(form, line):
    """The answer, held to what its form must say and to its revision's schema."""
    answer = json.loads(line)
    assert answer.get('id') == 1 and 'result' in answer, line
    mcp_schema.check_answer(answer, REQUESTS[form]['method'], REVISION[form])
    if form == 'first':
        assert answer['result']['protocolVersion'] == '2025-11-25', line
    else:
        assert answer['result']['supportedVersions'] == ['2026-07-28'], line
        assert answer['result']['resultType'] == 'complete', line
    return answer


def series(mode, package, case, form):
    base, env, launcher, child, root = tree(package, case, form)
    request = (json.dumps(REQUESTS[form]) + '\n').encode()
    record = {'case': case, 'form': form, 'times': [], 'exits': []}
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
            first, line, exited, status, err = once(env, launcher, base, request)
            answer = checked(form, line)
            assert status == 0 and err == b'', (status, err)
            if index == 0:
                record['first_after_install_ms'] = round(first * 1000, 1)
                record['answer'] = answer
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
    log(mode, case, form, 'first', record['first_after_install_ms'], 'median', record['median'],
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
    for case in ('cold', 'warm'):
        for form in ('first', 'second'):
            results['runs'].append(series(mode, package, case, form))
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
            print(f"| {mode} | {run['case']} | {run['form']} | {run['median']:.1f} ({run['min']:.1f} to "
                  f"{run['max']:.1f}) | {run['first_after_install_ms']:.1f} | exit {statistics.median(run['exits']):.1f}"
                  f" | {run.get('daemon_serving_s', '')} | left {run['left']}")


if __name__ == '__main__':
    if sys.argv[1] == 'report':
        report()
    else:
        main(sys.argv[1])
