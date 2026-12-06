"""WP-185's trial, inner half: runs inside the installed Flatpak (python3 of the runtime). Starts commands in the
inner sandbox two ways and ends each by ONE exact PID; says what is left. Every sleep ends by itself in under a minute."""
import json, os, signal, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, 'work')
out = {}

def procs():
    found = {}
    for pid in os.listdir('/proc'):
        if pid.isdigit():
            try:
                st = open(f'/proc/{pid}/stat').read()
                cmd = open(f'/proc/{pid}/cmdline', 'rb').read().replace(b'\0', b' ').decode('utf-8', 'replace').strip()
            except OSError:
                continue
            comm = st[st.index('(') + 1:st.rindex(')')]
            ppid = int(st[st.rindex(')') + 2:].split()[1])
            found[int(pid)] = (ppid, comm, cmd[:90])
    return found

def below(root, table):
    kids = [pid for pid, (ppid, _c, _l) in table.items() if ppid == root]
    return kids + [d for kid in kids for d in below(kid, table)]

def command(token):
    return f'sleep {token} & (sleep {token} &); setsid sleep {token} & echo started; sleep {token}'

def spawn(token):
    return subprocess.Popen(['flatpak-spawn', '--sandbox', '--no-network', '--expose-pids', '--watch-bus',
                             f'--sandbox-expose-path={WORK}', f'--directory={WORK}', 'env', '-i', 'PATH=/app/bin:/usr/bin',
                             'sh', '-c', command(token)], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, start_new_session=True)

def init_of(token, deadline=10):
    """The sandbox's first process for the command holding `token`: the bwrap, child of PID 1 here, above it."""
    end = time.monotonic() + deadline
    while time.monotonic() < end:
        table = procs()
        for pid, (ppid, comm, _line) in table.items():
            if comm == 'bwrap' and ppid == 1 and any(f'sleep {token}' in table[d][2] for d in below(pid, table)):
                return pid, len(below(pid, table))
        time.sleep(0.1)
    return None, 0

def holding(token):
    return sorted(pid for pid, (_p, _c, line) in procs().items() if f'sleep {token}' in line)

out['fact'] = {'pid1': procs().get(1), 'self': os.getpid(), 'work_seen': os.path.isdir(WORK),
               'flatpak_id': os.environ.get('FLATPAK_ID')}
# B. The portal called directly on one connection (Gio): SpawnStarted's pids, SpawnSignal, SpawnExited.
try:
    import gi
    from gi.repository import Gio, GLib
    bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
    seen = {'started': [], 'exited': []}
    loop = GLib.MainLoop()
    bus.signal_subscribe('org.freedesktop.portal.Flatpak', 'org.freedesktop.portal.Flatpak', None,
                         '/org/freedesktop/portal/Flatpak', None, Gio.DBusSignalFlags.NONE,
                         lambda _c, _s, _p, _i, name, params: seen['started' if name == 'SpawnStarted' else 'exited'
                                                                   if name == 'SpawnExited' else 'other'].append(params.unpack())
                         if name in ('SpawnStarted', 'SpawnExited') else None)
    def pump(seconds, until=lambda: False):
        end = time.monotonic() + seconds
        context = GLib.MainContext.default()
        while time.monotonic() < end and not until():
            context.iteration(False); time.sleep(0.01)
    def portal_spawn(token, flags):
        return portal_spawn_cmd(command(token), flags)
    def portal_spawn_cmd(line, flags):
        read, write = os.pipe()
        fds = Gio.UnixFDList.new()
        h_in = fds.append(os.open('/dev/null', os.O_RDONLY)); h_out = fds.append(write); h_err = fds.append(write)
        argv = [s.encode() + b'\0' for s in ('sh', '-c', line)]
        h_work = fds.append(os.open(WORK, os.O_PATH))
        params = GLib.Variant('(ayaaya{uh}a{ss}ua{sv})', (WORK.encode() + b'\0', argv, {0: h_in, 1: h_out, 2: h_err},
                                                          {}, flags, {'sandbox-expose-fd': GLib.Variant('ah', [h_work])}))
        result, _fds = bus.call_with_unix_fd_list_sync('org.freedesktop.portal.Flatpak', '/org/freedesktop/portal/Flatpak',
                                                       'org.freedesktop.portal.Flatpak', 'Spawn', params, GLib.VariantType('(u)'),
                                                       Gio.DBusCallFlags.NONE, 15000, fds, None)
        os.close(write)
        return result.unpack()[0], read
    SANDBOX, NO_NETWORK, EXPOSE_PIDS, NOTIFY_START = 4, 8, 32, 64  # flatpak-portal's SpawnFlags; checked against the result
    version = bus.call_sync('org.freedesktop.portal.Flatpak', '/org/freedesktop/portal/Flatpak', 'org.freedesktop.DBus.Properties',
                            'Get', GLib.Variant('(ss)', ('org.freedesktop.portal.Flatpak', 'version')), None, 0, 5000, None).unpack()[0]
    out['B.version'] = version
    def host_bwraps(token):
        return None
    # B4: a command that ends by itself and leaves a background process; then SpawnSignal, then the relpid.
    pid4, read4 = portal_spawn_cmd('sleep 47.77 & echo done', SANDBOX | NO_NETWORK | EXPOSE_PIDS | NOTIFY_START)
    pump(8, lambda: any(e[0] == pid4 for e in seen['exited']))
    started4 = next((s for s in seen['started'] if s[0] == pid4), None)
    out['B4.exited'] = {'SpawnStarted': started4, 'SpawnExited': next((e for e in seen['exited'] if e[0] == pid4), None),
                        'left': holding('47.77'), 'relpid_alive': bool(started4) and started4[1] in procs()}
    try:
        bus.call_sync('org.freedesktop.portal.Flatpak', '/org/freedesktop/portal/Flatpak', 'org.freedesktop.portal.Flatpak',
                      'SpawnSignal', GLib.Variant('(uub)', (pid4, 9, True)), None, 0, 5000, None)
        answered = 'ok'
    except GLib.Error as error:
        answered = error.message
    time.sleep(1)
    out['B4.signal_after_exit'] = {'answered': answered, 'left': holding('47.77')}
    if started4 and started4[1] in procs():
        os.kill(started4[1], signal.SIGKILL)
        end = time.monotonic() + 5
        while holding('47.77') and time.monotonic() < end:
            time.sleep(0.02)
        out['B4.kill_relpid'] = {'left': holding('47.77'), 'eof': os.read(read4, 100).decode(), 'eof2': os.read(read4, 100).decode()}
    # B5: running, ended by SpawnSignal to the group; how long, and is the relpid gone.
    pid5, read5 = portal_spawn('48.88', SANDBOX | NO_NETWORK | EXPOSE_PIDS | NOTIFY_START)
    pump(8, lambda: any(s[0] == pid5 for s in seen['started']))
    started5 = next((s for s in seen['started'] if s[0] == pid5), None)
    init_of('48.88')
    before = len(holding('48.88')); began = time.monotonic()
    bus.call_sync('org.freedesktop.portal.Flatpak', '/org/freedesktop/portal/Flatpak', 'org.freedesktop.portal.Flatpak',
                  'SpawnSignal', GLib.Variant('(uub)', (pid5, 9, True)), None, 0, 5000, None)
    while holding('48.88') and time.monotonic() < began + 5:
        time.sleep(0.01)
    took = round(time.monotonic() - began, 3)
    pump(3, lambda: any(e[0] == pid5 for e in seen['exited']))
    out['B5.signal_group'] = {'before': before, 'left': holding('48.88'), 'gone_in_s': took, 'host_pid': pid5,
                              'SpawnExited': next((e for e in seen['exited'] if e[0] == pid5), None),
                              'relpid_gone': bool(started5) and started5[1] not in procs()}
except Exception as error:
    import traceback
    out['B.error'] = traceback.format_exc()[-1500:]
time.sleep(0.5)
out['end.left_here'] = {pid: v for pid, v in procs().items() if 'sleep 4' in v[2]}
out['end.bwraps'] = [(p, v[0]) for p, v in procs().items() if v[1] == 'bwrap']
json.dump(out, open(os.path.join(HERE, 'result.json'), 'w'), indent=1)
print(json.dumps(out, indent=1))
