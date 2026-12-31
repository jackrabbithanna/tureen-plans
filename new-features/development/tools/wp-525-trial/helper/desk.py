"""The trial's helper, run inside the sandbox: it starts two private buses, a hidden gnome-shell and one application, and
answers lines of JSON over the socket whose descriptor it is given. See README.md. A trial, not the helper to be built."""
import json,os,socket,subprocess,sys,time,signal,ctypes,hashlib,threading,shutil
FD,NAME,APP=int(sys.argv[1]),sys.argv[2],sys.argv[3:]
HERE=os.path.dirname(os.path.abspath(__file__)); D='/tmp/desk'
ctl=socket.socket(fileno=FD); ctl.set_inheritable(False)
libc=ctypes.CDLL(None,use_errno=True); libc.prctl(4,0,0,0,0)  # nothing of the same user may look into this process
T0=time.monotonic()
def say(**v): ctl.sendall((json.dumps({**v,'t':round(time.monotonic()-T0,2)})+'\n').encode())
def dies(): libc.prctl(1,signal.SIGKILL,0,0,0)
for f in ('run','home','services','home/.config','home/.cache','home/.local/share','home/.local/state'): os.makedirs(f'{D}/{f}',mode=0o700,exist_ok=True)
E={'PATH':'/usr/bin','HOME':f'{D}/home','XDG_RUNTIME_DIR':f'{D}/run','XDG_CONFIG_HOME':f'{D}/home/.config','XDG_CACHE_HOME':f'{D}/home/.cache','XDG_DATA_HOME':f'{D}/home/.local/share','XDG_STATE_HOME':f'{D}/home/.local/state',
 'GSETTINGS_BACKEND':'memory','GDK_DEBUG':'no-portals','ADW_DISABLE_PORTAL':'1','GIO_USE_VFS':'local','LC_ALL':'C.UTF-8','LIBGL_ALWAYS_SOFTWARE':'1','XDG_DATA_DIRS':'/usr/share','XDG_SESSION_TYPE':'wayland','XDG_CURRENT_DESKTOP':'GNOME',
 'DBUS_SESSION_BUS_ADDRESS':f'unix:path={D}/run/bus','DBUS_SYSTEM_BUS_ADDRESS':f'unix:path={D}/run/sys'}
def start(argv,log,env=E,cwd='/'):
    out=open(f'{D}/{log}.log','wb') if log else None
    return subprocess.Popen(argv,env=env,cwd=cwd,stdin=subprocess.DEVNULL,stdout=out,stderr=out,preexec_fn=dies)
def wait(test,seconds,what):
    until=time.monotonic()+seconds
    while time.monotonic()<until:
        if test(): return True
        time.sleep(.05)
    raise RuntimeError(what)
def log(name,n=600):
    try: return open(f'{D}/{name}.log',errors='replace').read()[-n:]
    except OSError: return ''
try:
    say(stage='helper')
    if not (shutil.which('gnome-shell') and os.access('/usr/bin/gnome-shell',os.X_OK) and os.path.isfile('/usr/bin/gnome-shell')): say(stage='unavailable',why='gnome-shell is not installed'); sys.exit(3)
    shutil.copy('/usr/share/dbus-1/services/org.a11y.Bus.service',f'{D}/services/')
    for c,s in (('bus','bus'),('sys','sys')):
        start(['dbus-daemon',f'--config-file={HERE}/{c}.conf','--nofork','--nopidfile'],f'dbus-{c}')
        wait(lambda:os.path.exists(f'{D}/run/{s}'),5,f'no {c}')
    import gi; from gi.repository import Gio,GLib
    os.environ.clear(); os.environ.update(E)
    try: bus=Gio.DBusConnection.new_for_address_sync(E['DBUS_SESSION_BUS_ADDRESS'],Gio.DBusConnectionFlags.AUTHENTICATION_CLIENT|Gio.DBusConnectionFlags.MESSAGE_BUS_CONNECTION,None,None)
    except GLib.Error as e: say(stage='unavailable',why='the private bus refused: '+e.message,log=log('dbus-bus')); sys.exit(3)
    say(stage='buses')
    shell=start(['gnome-shell','--headless','--wayland','--no-x11','--unsafe-mode','--virtual-monitor','1280x900','--wayland-display','wl-test'],'shell')
    wait(lambda:os.path.exists(f'{D}/run/wl-test') or shell.poll() is not None,20,'no compositor')
    if shell.poll() is not None: say(stage='unavailable',why='gnome-shell ended',log=log('shell')); sys.exit(3)
    say(stage='compositor')
    def call(n,p,i,m,a=None,s=8000): return bus.call_sync(n,p,i,m,a,None,0,s,None).unpack()
    def ev(js):
        ok,v=call('org.gnome.Shell','/org/gnome/Shell','org.gnome.Shell','Eval',GLib.Variant('(s)',(js,)))
        return json.loads(v) if ok and v else (None if ok else {'error':v[:200]})
    def up():
        try: return ev('1')==1
        except GLib.Error: return False
    wait(up,20,'the shell does not answer')
    wait(lambda:ev('Main.layoutManager._startingUp')==False,20,'the shell is still starting')
    say(stage='shell',version=call('org.gnome.Shell','/org/gnome/Shell','org.freedesktop.DBus.Properties','Get',GLib.Variant('(ss)',('org.gnome.Shell','ShellVersion')))[0])
    G={**E,'WAYLAND_DISPLAY':'wl-test','GDK_BACKEND':'wayland','GSK_RENDERER':'cairo','GTK_A11Y':'atspi'}
    app=start(APP,None,G,os.getcwd())
    say(stage='fixture',pid=app.pid)
    TITLE='global.display.focus_window ? global.display.focus_window.get_title() : null'
    wait(lambda:ev('global.get_window_actors().length')>0 or app.poll() is not None,20,'no window')
    ev('Main.overview.hide(); 1'); wait(lambda:ev('Main.overview.visible')==False,5,'overview')
    R='org.gnome.Mutter.RemoteDesktop'; rp=call(R,'/org/gnome/Mutter/RemoteDesktop',R,'CreateSession')[0]; call(R,rp,R+'.Session','Start')
    def key(c):
        for d in (True,False): call(R,rp,R+'.Session','NotifyKeyboardKeycode',GLib.Variant('(ub)',(c,d)))
        time.sleep(.15)
    time.sleep(.2); key(42); wait(lambda:ev(TITLE) is not None,5,'no window is active')
    gi.require_version('Atspi','2.0'); from gi.repository import Atspi; Atspi.init()
    def tree():
        rows=[]
        def walk(n,k=0):
            if n is None or k>30 or len(rows)>500: return
            s=n.get_state_set(); rows.append([n.get_role_name(),(Atspi.Text.get_text(n,0,-1) if n.get_role_name()=='text' and n.get_text_iface() else n.get_name()) or '',s.contains(Atspi.StateType.FOCUSED)])
            for i in range(n.get_child_count()): walk(n.get_child_at_index(i),k+1)
        d=Atspi.get_desktop(0)
        for i in range(d.get_child_count()):
            a=d.get_child_at_index(i)
            if a is not None and 'shell' not in (a.get_name() or ''): walk(a)
        return rows
    say(stage='ready',title=ev(TITLE))
    if NAME in ('Editor', 'Rows'):
        import runpy
        observe = runpy.run_path(HERE + '/observe.py')['observe']
        observe(NAME, app.pid, G, bus, ev, call, rp, say)
        say(stage='complete')
        sys.exit(0)
    buf=b''
    while True:
        data=ctl.recv(65536)
        if not data: break
        buf+=data
        while b'\n' in buf:
            line,buf=buf.split(b'\n',1); q=json.loads(line); r={'id':q.get('id')}
            try:
                op=q['op']
                if op=='tree': r['rows']=tree()
                elif op=='key':
                    if ev(TITLE) is None: raise RuntimeError('no window is active')
                    for c in q['codes']: key(c)
                elif op=='shot':
                    ok,_n=call('org.gnome.Shell.Screenshot','/org/gnome/Shell/Screenshot','org.gnome.Shell.Screenshot','ScreenshotWindow',GLib.Variant('(bbbs)',(True,False,False,f'{D}/shot.png')))
                    b=open(f'{D}/shot.png','rb').read(); r.update(ok=ok,bytes=len(b),sha=hashlib.sha256(b).hexdigest()[:12],size=[int.from_bytes(b[16:20],'big'),int.from_bytes(b[20:24],'big')])
                elif op=='eval': r['value']=ev(q['js'])
                elif op=='tool':
                    p=subprocess.run(q['argv'],env=G,cwd='/tmp',capture_output=True,text=True,timeout=15,preexec_fn=dies); r.update(code=p.returncode,out=(p.stdout+p.stderr)[-300:])
                elif op=='alive': r['fixture']=app.poll()
                elif op=='end': say(**r); sys.exit(0)
            except Exception as e: r['error']=f'{type(e).__name__}: {e}'[:300]
            say(**r)
except SystemExit: raise
except BaseException as e:
    say(stage='failed',why=f'{type(e).__name__}: {e}'[:300],shell=log('shell'),bus=log('dbus-bus')); sys.exit(4)
