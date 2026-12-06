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
# A. flatpak-spawn, two commands at once; each found by its token and ended by its init's exact PID.
a, b = spawn('41.11'), spawn('42.22')
ia, na = init_of('41.11'); ib, nb = init_of('42.22')
out['A.found'] = {'a_init': ia, 'a_below': na, 'b_init': ib, 'b_below': nb, 'distinct': ia != ib,
                  'bwraps_under_1': sorted(p for p, (pp, c, _l) in procs().items() if c == 'bwrap' and pp == 1)}
if ia and ib and ia != ib:
    began = time.monotonic()
    os.kill(ia, signal.SIGKILL)
    end = time.monotonic() + 5
    while holding('41.11') and time.monotonic() < end:
        time.sleep(0.02)
    gone_in = round(time.monotonic() - began, 3)
    try:
        code = a.wait(5); spawn_ended = True
    except subprocess.TimeoutExpired:
        code, spawn_ended = None, False
    out['A.kill_a'] = {'a_left': holding('41.11'), 'gone_in_s': gone_in, 'b_still': len(holding('42.22')),
                       'spawn_ended_by_itself': spawn_ended, 'spawn_code': code,
                       'stdout': a.stdout.read().decode() if spawn_ended else None}
    if not spawn_ended:
        a.kill(); out['A.kill_a']['spawn_killed_code'] = a.wait(5)
    os.kill(ib, signal.SIGKILL)
    end = time.monotonic() + 5
    while holding('42.22') and time.monotonic() < end:
        time.sleep(0.02)
    try:
        code = b.wait(5); ended = True
    except subprocess.TimeoutExpired:
        b.kill(); code, ended = b.wait(5), False
    out['A.kill_b'] = {'b_left': holding('42.22'), 'spawn_ended_by_itself': ended, 'spawn_code': code}
else:
    for child in (a, b):
        child.kill(); child.wait(5)
# A2. A command that ends by itself and leaves a background process: is the init still there to end, and does the pipe close?
c = spawn_c = subprocess.Popen(['flatpak-spawn', '--sandbox', '--no-network', '--expose-pids', f'--sandbox-expose-path={WORK}',
                                f'--directory={WORK}', 'env', '-i', 'PATH=/app/bin:/usr/bin', 'sh', '-c',
                                'sleep 43.33 & echo done'], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, start_new_session=True)
ic, nc = init_of('43.33')
try:
    code = c.wait(8); returned = True
except subprocess.TimeoutExpired:
    code, returned = None, False
out['A2.left_behind'] = {'spawn_returned': returned, 'code': code, 'init': ic, 'left_before': holding('43.33')}
if ic:
    os.kill(ic, signal.SIGKILL)
    end = time.monotonic() + 5
    while holding('43.33') and time.monotonic() < end:
        time.sleep(0.02)
    began = time.monotonic()
    try:
        text = c.communicate(timeout=5)[0].decode(); eof = True
    except subprocess.TimeoutExpired:
        c.kill(); text, eof = None, False
    out['A2.after_kill'] = {'left': holding('43.33'), 'eof_reached': eof, 'eof_s': round(time.monotonic() - began, 3), 'stdout': text}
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
        read, write = os.pipe()
        fds = Gio.UnixFDList.new()
        h_in = fds.append(os.open('/dev/null', os.O_RDONLY)); h_out = fds.append(write); h_err = fds.append(write)
        argv = [s.encode() + b'\0' for s in ('sh', '-c', command(token))]
        params = GLib.Variant('(ayaaya{uh}a{ss}ua{sv})', (WORK.encode() + b'\0', argv, {0: h_in, 1: h_out, 2: h_err},
                                                          {}, flags, {'sandbox-expose-fd': GLib.Variant('ah', [])} if False else {}))
        result, _fds = bus.call_with_unix_fd_list_sync('org.freedesktop.portal.Flatpak', '/org/freedesktop/portal/Flatpak',
                                                       'org.freedesktop.portal.Flatpak', 'Spawn', params, GLib.VariantType('(u)'),
                                                       Gio.DBusCallFlags.NONE, 15000, fds, None)
        os.close(write)
        return result.unpack()[0], read
    SANDBOX, NO_NETWORK, EXPOSE_PIDS, NOTIFY_START = 4, 16, 32, 64  # flatpak-portal's SpawnFlags; checked against the result
    version = bus.call_sync('org.freedesktop.portal.Flatpak', '/org/freedesktop/portal/Flatpak', 'org.freedesktop.DBus.Properties',
                            'Get', GLib.Variant('(ss)', ('org.freedesktop.portal.Flatpak', 'version')), None, 0, 5000, None).unpack()[0]
    out['B.version'] = version
    # B1: ended by SIGKILL to the relpid SpawnStarted names.
    pid1, read1 = portal_spawn('44.44', SANDBOX | NO_NETWORK | EXPOSE_PIDS | NOTIFY_START)
    pump(8, lambda: any(s[0] == pid1 for s in seen['started']))
    started = next((s for s in seen['started'] if s[0] == pid1), None)
    found, n = init_of('44.44')
    table = procs()
    out['B1.started'] = {'spawn_pid': pid1, 'SpawnStarted': started, 'init_by_walk': found, 'below': n,
                         'relpid_is': table.get(started[1]) if started else None,
                         'relpid_equals_walk': bool(started) and started[1] == found, 'no_network': None}
    if started and started[1] in table:
        os.kill(started[1], signal.SIGKILL)
        end = time.monotonic() + 5
        while holding('44.44') and time.monotonic() < end:
            time.sleep(0.02)
        pump(5, lambda: any(e[0] == pid1 for e in seen['exited']))
        out['B1.kill_relpid'] = {'left': holding('44.44'), 'SpawnExited': next((e for e in seen['exited'] if e[0] == pid1), None),
                                 'output': os.read(read1, 200).decode()}
    elif found:
        os.kill(found, signal.SIGKILL)
    # B2: ended by the portal's own SpawnSignal(SIGKILL) on this same connection, to the process alone, then to its group.
    for label, group, token in (('B2.signal_process', False, '45.55'), ('B3.signal_group', True, '46.66')):
        pid2, read2 = portal_spawn(token, SANDBOX | NO_NETWORK | EXPOSE_PIDS | NOTIFY_START)
        pump(8, lambda: any(s[0] == pid2 for s in seen['started']))
        found2, n2 = init_of(token)
        try:
            bus.call_sync('org.freedesktop.portal.Flatpak', '/org/freedesktop/portal/Flatpak', 'org.freedesktop.portal.Flatpak',
                          'SpawnSignal', GLib.Variant('(uub)', (pid2, 9, group)), None, 0, 5000, None)
            answered = 'ok'
        except GLib.Error as error:
            answered = error.message
        end = time.monotonic() + 4
        while holding(token) and time.monotonic() < end:
            time.sleep(0.02)
        pump(3, lambda: any(e[0] == pid2 for e in seen['exited']))
        left = holding(token)
        out[label] = {'answered': answered, 'left': left, 'left_what': [procs().get(p, ('', '', ''))[2] for p in left][:6],
                      'SpawnExited': next((e for e in seen['exited'] if e[0] == pid2), None), 'init_alive': found2 in procs()}
        if left and found2 and found2 in procs():
            os.kill(found2, signal.SIGKILL)  # the trial's own sandbox, its exact first process
            end = time.monotonic() + 5
            while holding(token) and time.monotonic() < end:
                time.sleep(0.02)
            out[label]['after_init_kill'] = holding(token)
        os.close(read2)
except Exception as error:
    import traceback
    out['B.error'] = traceback.format_exc()[-1500:]
time.sleep(0.5)
out['end.left_here'] = {pid: v for pid, v in procs().items() if 'sleep 4' in v[2]}
out['end.bwraps'] = [(p, v[0]) for p, v in procs().items() if v[1] == 'bwrap']
json.dump(out, open(os.path.join(HERE, 'result.json'), 'w'), indent=1)
print(json.dumps(out, indent=1))
