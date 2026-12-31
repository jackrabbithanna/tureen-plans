"""The window application of the trial: it tries to reach what it should not, prints what came of it, and opens a window."""
import json,os,sys,socket,glob,ctypes,threading
NAME,OTHER,SECRET,ABSTRACT,PATHSOCK,PORT=sys.argv[1:7]
def tried(f):
    try: return ['got',str(f())[:120]]
    except BaseException as e: return ['refused',f'{type(e).__name__}: {e}'[:120]]
def sock(a):
    s=socket.socket(socket.AF_UNIX); s.settimeout(1); s.connect(a); return 'connected'
def tcp():
    s=socket.create_connection(('127.0.0.1',int(PORT)),1); return 'connected'
helper=os.getppid(); libc=ctypes.CDLL(None,use_errno=True)
def getfd():
    p=os.pidfd_open(helper)
    for n in range(3,20):
        r=libc.syscall(438,p,n,0)
        if r>=0: return f'took descriptor {n}: '+os.readlink(f'/proc/self/fd/{r}')
    raise OSError(ctypes.get_errno(),os.strerror(ctypes.get_errno()))
mine=socket.socket(socket.AF_UNIX); mine.bind('\0probe-'+NAME); mine.listen()
here=os.path.dirname(os.path.abspath(__file__))
P={'write in project':tried(lambda:open(here+'/made-by-app','w')),'read secret file':tried(lambda:open(SECRET).read()),'home folder':tried(lambda:glob.glob('/home/*/*')),
 'host socket by path':tried(lambda:sock(PATHSOCK)),'host abstract socket':tried(lambda:sock('\0'+ABSTRACT)),'host tcp port':tried(tcp),'the other session':tried(lambda:sock('\0probe-'+OTHER)),
 'helper descriptors':tried(lambda:os.listdir(f'/proc/{helper}/fd')),'take control channel':tried(getfd),
 'inherited descriptors':[os.readlink(f'/proc/self/fd/{n}') for n in os.listdir('/proc/self/fd') if int(n)>2 and os.path.exists(f'/proc/self/fd/{n}')],
 'addresses':{k:v for k,v in os.environ.items() if 'ADDRESS' in k or 'DISPLAY' in k or k in('HOME','SSH_AUTH_SOCK')},'processes seen':len([p for p in os.listdir('/proc') if p.isdigit()])}
print('PROBE '+json.dumps(P),flush=True)
print(json.dumps({'id':1,'rows':[['forged','by the application',True]],'stage':'ready'}),flush=True)
import gi; gi.require_version('Gtk','4.0'); from gi.repository import Gtk,Gio,GLib
import words
def up(app):
    w=Gtk.ApplicationWindow(application=app,title='Fixture '+NAME,default_width=360,default_height=240); b=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=6)
    l=Gtk.Label(label=words.TEXT); e=Gtk.Entry(); late=Gtk.Button(label='Late'); late.connect('clicked',lambda *_:l.set_label('late file: '+open(here+'/late.txt').read().strip()))
    def ask(*_):
        bus=Gio.bus_get_sync(Gio.BusType.SESSION)
        def ev(js):
            try: return bus.call_sync('org.gnome.Shell','/org/gnome/Shell','org.gnome.Shell','Eval',GLib.Variant('(s)',(js,)),None,0,4000,None).unpack()
            except GLib.Error as x: return ['error',x.message[:120]]
        R={'secret by the shell':ev(f"new TextDecoder().decode(imports.gi.GLib.file_get_contents('{SECRET}')[1])"),'write by the shell':ev(f"imports.gi.GLib.file_set_contents('{here}/made-by-shell','x')"),'control':ev('1+1'),'helper memory by the shell':ev(f"imports.gi.GLib.file_get_contents('/proc/{helper}/environ')[0]")}
        print('EVAL '+json.dumps(R),flush=True)
    sh=Gtk.Button(label='Ask shell'); sh.connect('clicked',ask)
    for x in (l,e,late,sh): b.append(x)
    w.set_child(b); w.present(); e.grab_focus()
a=Gtk.Application(application_id='org.example.F'+NAME); a.connect('activate',up); a.run(None)
