"""WP-58: what every script of this folder shares. Standard library only, so it can be imported first.

Folders. Every run works in a folder made by `make_base` under `_build/wp58_out/` (the Flatpak build folder's
sandbox sees the repository, not the session's /tmp). `mkdtemp` failing raises: there is no fallback. Each base
holds the runtime folder of Tureen's socket (`r`), the data folder (`d`) and HOME, XDG_DATA_HOME,
XDG_CONFIG_HOME, XDG_CACHE_HOME and XDG_RUNTIME_DIR of their own, which `child_env` puts into the environment of
every process started. Tureen is always given its runtime and data folders explicitly as well.

Processes. `become_subreaper` makes the driver the parent of every daemon its clients start, once they exit, so
the driver can wait for each by its exact process id. `Watched` holds a pidfd: its exit time is read from the
pidfd's readiness and a signal is sent through it (`pidfd_send_signal`), so it reaches that process and no
other. Nothing here signals a group, PID 0 or PID -1.

Times are `time.monotonic()` (CLOCK_MONOTONIC), which is one clock for every process of the machine: a trace
line from the daemon and one from the client are comparable.
"""
import ctypes
import json
import os
import select
import shutil
import signal
import statistics
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = ROOT / '_build' / 'wp58_out'
RAW = HERE / 'raw'
PYCACHE = OUT / 'pycache'
DAEMON = HERE / 'wdaemon.py'
PR_SET_CHILD_SUBREAPER = 36
FOLDERS = {'HOME': 'home', 'XDG_DATA_HOME': 'xdg-data', 'XDG_CONFIG_HOME': 'xdg-config',
           'XDG_CACHE_HOME': 'xdg-cache', 'XDG_RUNTIME_DIR': 'xdg-runtime'}
REAL = ('/run/user/%d/tureen' % os.getuid(), os.path.expanduser('~/.local/share/tureen'),
        os.path.expanduser('~/.var/app/io.github.jackrabbithanna.Tureen'))


def now() -> float:
    return time.monotonic()


def make_base(tag: str) -> dict:
    """A new folder under `OUT` with the runtime, data and home folders of one run. Raises if any cannot be made."""
    OUT.mkdir(parents=True, exist_ok=True)
    base = tempfile.mkdtemp(prefix=f'{tag}-', dir=str(OUT))
    folders = {'base': base, 'runtime': os.path.join(base, 'r'), 'data': os.path.join(base, 'd')}
    os.mkdir(folders['runtime'], 0o700)
    os.mkdir(folders['data'], 0o700)
    for name, sub in FOLDERS.items():
        folders[name] = os.path.join(base, sub)
        os.mkdir(folders[name], 0o700)
    return folders


def child_env(folders: dict, trace: str = '', extra: dict = None) -> dict:
    """The environment of every process this experiment starts: its own home and XDG folders, settings in
    memory, bytecode cached under `PYCACHE` (never in the repository's `__pycache__`), the daemon dumpable so
    that `/proc/<pid>/smaps_rollup` of it can be read (`TUREEN_DAEMON_DUMPABLE=1`; it changes nothing else)."""
    env = dict(os.environ)
    for name in FOLDERS:
        env[name] = folders[name]
    env.pop('DBUS_SESSION_BUS_ADDRESS', None)
    env['GSETTINGS_BACKEND'] = 'memory'
    env['PYTHONPYCACHEPREFIX'] = str(PYCACHE)
    env['TUREEN_DAEMON_DUMPABLE'] = '1'
    env['WP58_TRACE'] = trace
    env.update(extra or {})
    return env


def apply_env(env: dict):
    """Put `env`'s folders into this process's own environment (for a driver that is itself the client)."""
    for name in (*FOLDERS, 'GSETTINGS_BACKEND', 'TUREEN_DAEMON_DUMPABLE', 'WP58_TRACE'):
        os.environ[name] = env[name]
    os.environ.pop('DBUS_SESSION_BUS_ADDRESS', None)


def check_real_untouched() -> dict:
    """Whether each of the user's real Tureen folders exists (as seen from this process). Read only: `os.path.exists`."""
    return {path: os.path.exists(path) for path in REAL}


def become_subreaper():
    libc = ctypes.CDLL(None, use_errno=True)
    if libc.prctl(PR_SET_CHILD_SUBREAPER, 1, 0, 0, 0) != 0:
        raise OSError(ctypes.get_errno(), 'PR_SET_CHILD_SUBREAPER')


class Watched:
    """A process watched by its pidfd: `exited` is the monotonic time its pidfd became readable (it ended).
    `reap` waits for it if it is this process's child (its own child, or an orphan adopted as subreaper)."""

    def __init__(self, pid: int, popen: subprocess.Popen = None):
        if not isinstance(pid, int) or isinstance(pid, bool) or pid <= 1:
            raise ValueError(f'not a process to watch: {pid!r}')
        self.pid, self.popen = pid, popen
        self.fd = os.pidfd_open(pid)
        self.exited = None
        self.code = None
        self._done = threading.Event()
        threading.Thread(target=self._wait, daemon=True, name=f'watch{pid}').start()

    def _wait(self):
        poller = select.poll()
        poller.register(self.fd, select.POLLIN)
        while not poller.poll(1000):
            pass
        self.exited = now()
        self._done.set()

    def wait(self, timeout: float) -> bool:
        return self._done.wait(timeout)

    @property
    def alive(self) -> bool:
        return not self._done.is_set()

    def signal(self, number: int):
        """Through the pidfd: this process and no other, even if its number were reused."""
        if self.alive:
            signal.pidfd_send_signal(self.fd, number)

    def reap(self):
        if self.popen is not None:
            try:
                self.popen.wait(5)
            except subprocess.TimeoutExpired:
                pass
            self.code = self.popen.returncode
            return self.code
        try:
            pid, status = os.waitpid(self.pid, os.WNOHANG)
        except ChildProcessError:
            return self.code  # not ours to wait for, or waited for already
        if pid:
            self.code = os.waitstatus_to_exitcode(status)
        return self.code

    def end(self, grace: float = 10.0) -> str:
        """Wait `grace` seconds, then SIGTERM and SIGKILL through the pidfd. What it took."""
        if self.wait(grace):
            self.reap()
            return 'exited'
        self.signal(signal.SIGTERM)
        if self.wait(35):
            self.reap()
            return 'terminated'
        self.signal(signal.SIGKILL)
        self.wait(10)
        self.reap()
        return 'killed'

    def close(self):
        try:
            os.close(self.fd)
        except OSError:
            pass


def memory(pid: int) -> dict:
    """Rss, Pss and their kinds from `smaps_rollup`, in KiB, with VmHWM and the thread count from `status`."""
    found = {}
    with open(f'/proc/{pid}/smaps_rollup', encoding='ascii') as file:
        for line in file:
            parts = line.split()
            if len(parts) >= 3 and parts[2] == 'kB':
                found[parts[0].rstrip(':')] = int(parts[1])
    with open(f'/proc/{pid}/status', encoding='ascii') as file:
        for line in file:
            name, _, value = line.partition(':')
            if name in ('VmHWM', 'VmRSS', 'Threads'):
                found[name] = int(value.split()[0])
    return {key: found.get(key) for key in ('Rss', 'Pss', 'Pss_Anon', 'Pss_File', 'Pss_Shmem', 'Private_Dirty',
                                            'Shared_Clean', 'VmHWM', 'Threads')}


TICK = os.sysconf('SC_CLK_TCK')


def cpu(pid) -> float:
    """utime + stime of a process, in seconds (`/proc/<pid>/stat`, resolution 1/TICK)."""
    with open(f'/proc/{pid}/stat', encoding='ascii') as file:
        fields = file.read().rpartition(')')[2].split()
    return (int(fields[11]) + int(fields[12])) / TICK


def read_trace(path) -> list:
    try:
        with open(path, encoding='utf-8') as file:
            return [json.loads(line) for line in file if line.strip()]
    except FileNotFoundError:
        return []


def first(trace: list, what: str, who: str = None):
    for line in trace:
        if line['what'] == what and (who is None or line['who'] == who):
            return line
    return None


def summary(values) -> dict:
    """n, median, min, max and p95 (nearest rank) of `values`, Nones left out."""
    values = sorted(value for value in values if value is not None)
    if not values:
        return {'n': 0}
    rank = max(1, -(-95 * len(values) // 100))
    return {'n': len(values), 'median': statistics.median(values), 'min': values[0], 'max': values[-1],
            'p95': values[rank - 1]}


def append(path, record: dict):
    RAW.mkdir(exist_ok=True)
    with open(path, 'a', encoding='utf-8') as file:
        file.write(json.dumps(record) + '\n')


def leftovers(bases) -> list:
    """Processes of this machine whose command line names one of `bases`: what this experiment left."""
    found = []
    for name in os.listdir('/proc'):
        if not name.isdigit() or int(name) == os.getpid():
            continue
        try:
            with open(f'/proc/{name}/cmdline', 'rb') as file:
                line = file.read().replace(b'\0', b' ').decode(errors='replace')
        except OSError:
            continue
        if any(base in line for base in bases):
            found.append((int(name), line))
    return found


def remove_base(folders: dict):
    shutil.rmtree(folders['base'], ignore_errors=True)


def python() -> str:
    return sys.executable
