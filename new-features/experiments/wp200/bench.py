"""WP-200 part A's driver: the provider's first answer, from the moment `GetInitialResultSet` is sent to a name nobody
owns (so the call itself makes the bus start the provider) to the answer, in both forms, cold and alive, with and
without bytecode. From the repository root:

    flatpak build _flatpak python3 -B docs/new-features/experiments/wp200/bench.py sandbox small,app
    python3 -B docs/new-features/experiments/wp200/bench.py native small        (on the host, its own Python)
    python3 -B docs/new-features/experiments/wp200/bench.py report

The database is `_build/wp200/data/tureen.db` (`make_db.py`). For each series (form x bytecode x case) the driver
makes a fresh base under `_build/wp200/s/` (HOME, every XDG folder, TMPDIR, the runtime folder), a fresh tree (the
provider's files; for the application a copy of `src/` and the resource; `with`: compiled by `compileall` first,
`without`: no `__pycache__` and PYTHONDONTWRITEBYTECODE=1), and a private `dbus-daemon` of its own whose config
listens on a socket in the base, allows owning any name, and has ONE service folder, the base's, holding one
`.service` file this driver wrote for the provider's name. Nothing else can be activated on it; it is not the
desktop's bus: the driver refuses to go on if its address equals the environment's `DBUS_SESSION_BUS_ADDRESS`, and
every process it starts is given the private address. For the application, the driver also starts its own
`gtk4-broadwayd` with the base's runtime folder, and the bus hands the provider GDK_BACKEND=broadway, no portals,
GSettings in memory, local VFS.

cold: 1 + N runs, each a new provider process the bus starts; the first is kept apart. After each answer the driver
asks for `Report` (the process's own marks, modules) and `Quit`, and waits on a pidfd for that exact process to end
and for the name to be free. alive: one start, then 1 + N calls to the same process, the first kept apart.
The bus and broadwayd are ended by their own PIDs; every provider also ends by itself after WP200_LIFE seconds."""
import glob
import hashlib
import json
import os
import select
import shutil
import statistics
import subprocess
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
WORK = os.path.join(ROOT, '_build', 'wp200')
DB = os.environ.get('WP200_DATABASE') or os.path.join(WORK, 'data', 'tureen.db')
RAW = os.path.join(HERE, 'raw')
APP_ID = 'io.github.jackrabbithanna.Tureen'
SMALL_NAME = APP_ID + '.SearchProvider'
PATH = '/io/github/jackrabbithanna/Tureen/SearchProvider'
CONTROL_PATH = '/io/github/jackrabbithanna/Tureen/WP200'
IFACE = 'org.gnome.Shell.SearchProvider2'
CONTROL = APP_ID + '.WP200'
N = int(os.environ.get('WP200_N', '10'))
TERM = os.environ.get('WP200_TERM', 'harvest')
DEADLINE = time.monotonic() + 3600
ORIGINAL_BUS = os.environ.get('DBUS_SESSION_BUS_ADDRESS', '')
BROADWAY = 57
CONFIG = """<!DOCTYPE busconfig PUBLIC "-//freedesktop//DTD D-Bus Bus Configuration 1.0//EN"
 "http://www.freedesktop.org/standards/dbus/1.0/busconfig.dtd">
<busconfig>
  <type>session</type>
  <listen>unix:path={socket}</listen>
  <auth>EXTERNAL</auth>
  <servicedir>{services}</servicedir>
  <limit name="service_start_timeout">30000</limit>
  <policy context="default">
    <allow send_destination="*" eavesdrop="true"/>
    <allow eavesdrop="true"/>
    <allow own="*"/>
  </policy>
</busconfig>
"""
SMALL_FILES = ('small_entry.py', 'small_provider.py', 'provider_common.py', 'reader.py')
APP_FILES = ('app_entry.py', 'provider_common.py', 'reader.py')

sys.path.insert(0, HERE)
from gi.repository import Gio, GLib  # noqa: E402


def log(*items):
    print(*items, flush=True)


def real_folders():
    """Names and times of the real data folders' top level, stat only (nothing opened), to show none was touched."""
    found = {}
    for path in (os.path.expanduser('~/.local/share/tureen'), os.path.expanduser('~/.var/app/' + APP_ID)):
        try:
            found[path] = sorted((name, os.stat(os.path.join(path, name)).st_mtime_ns) for name in os.listdir(path))
        except OSError as error:
            found[path] = str(error)
    return found


def sha(path):
    if not os.path.exists(path):
        return None
    digest = hashlib.sha256()
    with open(path, 'rb') as file:
        for block in iter(lambda: file.read(1 << 20), b''):
            digest.update(block)
    return digest.hexdigest()


def db_files():
    return {name: sha(DB + name) for name in ('', '-wal', '-shm')}


def make_tree(form, keep):
    tree = os.path.join(WORK, 'trees', f'{form}-{"with" if keep else "without"}')
    shutil.rmtree(tree, ignore_errors=True)
    os.makedirs(tree)
    for name in SMALL_FILES if form == 'small' else APP_FILES:
        shutil.copy(os.path.join(HERE, name), tree)
    if form == 'app':
        shutil.copytree(os.path.join(ROOT, 'src'), os.path.join(tree, 'src'),
                        ignore=shutil.ignore_patterns('__pycache__', '*.in', 'meson.build'))
        shutil.copy(os.path.join(ROOT, '_build', 'src', 'tureen.gresource'), tree)
    if keep:
        made = subprocess.run([sys.executable, '-m', 'compileall', '-q', '-x', '_entry\\.py$', tree],
                              capture_output=True, text=True, timeout=600)
        if made.returncode:
            raise SystemExit(made.stdout + made.stderr)
    pyc = sum(1 for _f, _d, files in os.walk(tree) for name in files if name.endswith('.pyc'))
    return tree, pyc


def make_base(tag):
    base = os.path.join(WORK, 's', tag)
    shutil.rmtree(base, ignore_errors=True)
    os.makedirs(base)
    env = {'PATH': os.environ.get('PATH', '/usr/bin:/bin'), 'LANG': os.environ.get('LANG', 'C.UTF-8')}
    for key, short in (('HOME', 'h'), ('XDG_DATA_HOME', 'd'), ('XDG_CONFIG_HOME', 'c'), ('XDG_CACHE_HOME', 'k'),
                       ('XDG_STATE_HOME', 's'), ('XDG_RUNTIME_DIR', 'r'), ('TMPDIR', 't')):
        env[key] = os.path.join(base, short)
        os.makedirs(env[key], 0o700)
    os.makedirs(os.path.join(base, 'b', 'services'))
    return base, env


class Bus:
    """A private dbus-daemon whose only service folder is `base/b/services`."""

    def __init__(self, base, env):
        self.socket = os.path.join(base, 'b', 'bus')
        self.address = 'unix:path=' + self.socket
        if self.address == ORIGINAL_BUS:
            raise SystemExit('refused: the private address equals the environment\'s bus')
        config = os.path.join(base, 'b', 'bus.conf')
        with open(config, 'w') as file:
            file.write(CONFIG.format(socket=self.socket, services=os.path.join(base, 'b', 'services')))
        self.env = dict(env, DBUS_SESSION_BUS_ADDRESS=self.address)
        self.log_path = os.path.join(base, 'bus.log')
        self.log = open(self.log_path, 'wb')
        self.process = subprocess.Popen(['dbus-daemon', '--config-file', config, '--nofork', '--print-address=1'],
                                        stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=self.log,
                                        text=True, env=self.env)
        found = []
        reader = threading.Thread(target=lambda: found.append(self.process.stdout.readline().strip()), daemon=True)
        reader.start()
        reader.join(10)
        if not found or not found[0].startswith(self.address) or found[0] == ORIGINAL_BUS:
            self.stop()
            raise SystemExit(f'the private bus did not start: {found}')
        flags = Gio.DBusConnectionFlags.AUTHENTICATION_CLIENT | Gio.DBusConnectionFlags.MESSAGE_BUS_CONNECTION
        self.conn = Gio.DBusConnection.new_for_address_sync(self.address, flags, None, None)

    def call(self, name, path, iface, method, args, reply, timeout=30000):
        return self.conn.call_sync(name, path, iface, method, args, GLib.VariantType.new(reply) if reply else None,
                                   Gio.DBusCallFlags.NONE, timeout, None)

    def bus(self, method, args, reply):
        return self.call('org.freedesktop.DBus', '/org/freedesktop/DBus', 'org.freedesktop.DBus', method, args,
                         reply, 5000).unpack()[0]

    def owned(self, name):
        return self.bus('NameHasOwner', GLib.Variant('(s)', (name,)), '(b)')

    def stop(self):
        if getattr(self, 'conn', None) is not None:
            self.conn.close_sync(None)
            self.conn = None
        if self.process.poll() is None:
            self.process.terminate()  # our own child, by its own PID
            try:
                self.process.wait(10)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait(10)
        self.process.stdout.close()
        self.log.close()


def wait_exit(pid, limit=20.0):
    """Wait on a pidfd for that exact process to end; True once it has. Sends nothing."""
    try:
        fd = os.pidfd_open(pid)
    except ProcessLookupError:
        return True
    try:
        ready, _, _ = select.select([fd], [], [], limit)
        return bool(ready)
    finally:
        os.close(fd)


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


def start_broadway(env):
    process = subprocess.Popen(['gtk4-broadwayd', '--address', '127.0.0.1', f':{BROADWAY}'], stdin=subprocess.DEVNULL,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env)
    end = time.monotonic() + 10
    while not glob.glob(os.path.join(env['XDG_RUNTIME_DIR'], 'broadway*.socket')):
        if time.monotonic() > end or process.poll() is not None:
            raise SystemExit('broadwayd did not start')
        time.sleep(0.02)
    return process


def series(form, keep, case, where):
    tag = f'{form[0]}{"w" if keep else "o"}{case[0]}'
    base, env = make_base(tag)
    tree, pyc = make_tree(form, keep)
    name = SMALL_NAME if form == 'small' else APP_ID
    extra = {'WP200_DB': DB, 'WP200_LIFE': '90', 'WP200_TIMEOUT_MS': '250', 'PYTHONNOUSERSITE': '1'}
    if not keep:
        extra['PYTHONDONTWRITEBYTECODE'] = '1'
    broadway = None
    if form == 'app':
        broadway = start_broadway(env)
        extra.update(GDK_BACKEND='broadway', BROADWAY_DISPLAY=f':{BROADWAY}', GDK_DEBUG='no-portals',
                     ADW_DISABLE_PORTAL='1', GIO_USE_VFS='local', GSETTINGS_BACKEND='memory',
                     GSETTINGS_SCHEMA_DIR=os.path.join(ROOT, '_build', 'data'))
    entry = os.path.join(tree, 'small_entry.py' if form == 'small' else 'app_entry.py')
    exec_line = ['/usr/bin/env', *(f'{k}={v}' for k, v in extra.items()), sys.executable, entry]
    if form == 'app':
        exec_line.append('--gapplication-service')
    with open(os.path.join(base, 'b', 'services', name + '.service'), 'w') as file:
        file.write(f'[D-BUS Service]\nName={name}\nExec={" ".join(exec_line)}\n')
    bus = Bus(base, env)
    record = {'form': form, 'bytecode': 'with' if keep else 'without', 'case': case, 'where': where, 'pyc': pyc,
              'term': TERM, 'times': [], 'reports': [], 'db_files_before': {}, 'answers': set()}
    try:
        def ask():
            assert time.monotonic() < DEADLINE, 'past the deadline'
            began = time.monotonic()
            answer = bus.call(name, PATH, IFACE, 'GetInitialResultSet', GLib.Variant('(as)', ([TERM],)), '(as)')
            ended = time.monotonic()
            return began, ended, answer.unpack()[0]

        def finish():
            pid = bus.bus('GetConnectionUnixProcessID', GLib.Variant('(s)', (name,)), '(u)')
            bus.call(name, CONTROL_PATH, CONTROL, 'Quit', None, None, 10000)
            if not wait_exit(pid):
                raise SystemExit(f'provider {pid} did not end within 20 s of Quit')
            end = time.monotonic() + 10
            while bus.owned(name):
                assert time.monotonic() < end, 'the name stayed owned'
                time.sleep(0.01)

        def report():
            return json.loads(bus.call(name, CONTROL_PATH, CONTROL, 'Report', None, '(s)', 10000).unpack()[0])

        if case == 'cold':
            for index in range(N + 1):
                assert not bus.owned(name)
                present = str(sorted(each or 'db' for each in ('', '-wal', '-shm') if os.path.exists(DB + each)))
                record['db_files_before'][present] = record['db_files_before'].get(present, 0) + 1
                began, ended, answer = ask()
                rep = report()
                rep['sent'], rep['received'] = began, ended
                record['answers'].add(tuple(answer))
                finish()
                ms = round((ended - began) * 1000, 1)
                if index == 0:
                    record['first_ms'] = ms
                    record['first_report'] = rep
                else:
                    record['times'].append(ms)
                    record['reports'].append(rep)
        else:
            began, ended, answer = ask()
            record['start_ms'] = round((ended - began) * 1000, 1)
            record['answers'].add(tuple(answer))
            for index in range(N + 1):
                began, ended, answer = ask()
                record['answers'].add(tuple(answer))
                ms = round((ended - began) * 1000, 2)
                if index == 0:
                    record['first_ms'] = ms
                else:
                    record['times'].append(ms)
            rep = report()
            record['reports'].append(rep)
            finish()
    finally:
        bus.stop()
        if broadway is not None:
            broadway.terminate()  # our own child, by its own PID
            broadway.wait(10)
        end = time.monotonic() + 15
        while mine(base) and time.monotonic() < end:
            time.sleep(0.1)
        record['left'] = mine(base)
        record['bus_log'] = open(bus.log_path, 'rb').read().decode(errors='replace')[-6000:]
    record['answers'] = [list(each) for each in record['answers']]
    times = record['times']
    record.update(median=statistics.median(times), min=min(times), max=max(times))
    log(where, form, record['bytecode'], case, 'first', record['first_ms'], 'median', record['median'],
        f'({record["min"]} to {record["max"]})', 'answers', len(record['answers']), 'left', record['left'])
    shutil.rmtree(base, ignore_errors=True)
    return record


def main(where, forms):
    if not os.path.exists(DB):
        raise SystemExit('make the database first (make_db.py)')
    results = {'where': where, 'python': sys.version, 'executable': sys.executable, 'term': TERM, 'n': N,
               'uname': os.uname()._asdict() if hasattr(os.uname(), '_asdict') else list(os.uname()),
               'flatpak_id': os.environ.get('FLATPAK_ID'), 'real_before': real_folders(),
               'db_before': db_files(), 'runs': []}
    for form in forms:
        for keep in (True, False):
            for case in ('cold', 'alive'):
                results['runs'].append(series(form, keep, case, where))
    results['db_after'] = db_files()
    results['real_after'] = real_folders()
    shutil.rmtree(os.path.join(WORK, 'trees'), ignore_errors=True)
    os.makedirs(RAW, exist_ok=True)
    with open(os.path.join(RAW, f'bench-{where}-{"-".join(forms)}.json'), 'w') as file:
        json.dump(results, file, indent=1)
    log('db before', results['db_before'])
    log('db after ', results['db_after'])
    log('real folders unchanged', results['real_before'] == results['real_after'])


def med(values):
    return round(statistics.median(values), 1) if values else None


def report():
    for path in sorted(glob.glob(os.path.join(RAW, 'bench-*.json'))):
        found = json.load(open(path))
        log(f"## {os.path.basename(path)}: Python {found['python'].split()[0]}, term {found['term']!r}")
        for run in found['runs']:
            log(f"| {run['where']} | {run['form']} | {run['bytecode']} | {run['case']} | {run['median']} "
                f"({run['min']} to {run['max']}) | first {run['first_ms']} | pyc {run['pyc']} | "
                f"answers {len(run['answers'])} | left {run['left']} | files {run.get('db_files_before')}")
            if run['case'] == 'cold' and run['reports']:
                rows = run['reports']
                keys = ['start'] + [k for k in rows[0]['marks'] if k not in ('start', 'first_call')] + ['first_call']
                parts, last = [], 'sent'
                for key in keys:
                    parts.append((f'{last}->{key}', med([r['marks'][key] * 1000 - (r[last] if last in ('sent',) else r['marks'][last]) * 1000 for r in rows])))
                    last = key
                calls = [r['calls'][0] for r in rows]
                prev = 'call'
                for key in [k for k in calls[0] if k != 'call']:
                    parts.append((f'{prev}->{key}', med([(c[key] - c[prev]) * 1000 for c in calls])))
                    prev = key
                parts.append(('answered->received', med([(r['received'] - r['calls'][0]['answered']) * 1000
                                                         for r in rows])))
                log('   breakdown (median ms):', ', '.join(f'{k} {v}' for k, v in parts))
                first = rows[0]
                log('   modules', first['modules'], 'gi', first['gi_namespaces'], 'forbidden', len(first['forbidden_loaded']), first['forbidden_loaded'][:8],
                    'dont_write_bytecode', first['dont_write_bytecode'], 'reader_cached', first['reader_cached'])
            elif run['reports']:
                rep = run['reports'][0]
                log('   alive process: start', run.get('start_ms'), 'calls (median ms in process):',
                    med([(c['answered'] - c['call']) * 1000 for c in rep['calls'][1:]]),
                    'modules', rep['modules'], 'forbidden', len(rep['forbidden_loaded']))


if __name__ == '__main__':
    if sys.argv[1] == 'report':
        report()
    else:
        main(sys.argv[1], sys.argv[2].split(','))
