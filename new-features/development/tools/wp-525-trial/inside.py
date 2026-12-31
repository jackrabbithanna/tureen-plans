"""Two sessions at once, decoys on this computer, a build beside an open window, and a window with leave to write. See README.md."""
from lib import *
# decoys on this computer, outside the sandbox: whoever reaches one is recorded
hits=[]; P=WP+'/out/decoy.sock'
if os.path.exists(P): os.unlink(P)
def serve(s,name):
    s.listen()
    def go():
        while True:
            c,_=s.accept(); hits.append(name); c.close()
    threading.Thread(target=go,daemon=True).start()
a=socket.socket(socket.AF_UNIX); a.bind(P); serve(a,'path'); b=socket.socket(socket.AF_UNIX); b.bind('\0tureen-decoy'); serve(b,'abstract'); c=socket.socket(); c.bind(('127.0.0.1',0)); serve(c,'tcp')
port=str(c.getsockname()[1])
for n,ad in ((P,socket.AF_UNIX),('\0tureen-decoy',socket.AF_UNIX),(('127.0.0.1',int(port)),socket.AF_INET)):
    s=socket.socket(ad); s.connect(n); s.close()
time.sleep(.2); show('decoys answer from outside',sorted(hits)); hits.clear()
env={**os.environ,'DBUS_SESSION_BUS_ADDRESS':'unix:path='+P,'DBUS_SYSTEM_BUS_ADDRESS':'unix:path='+P,'AT_SPI_BUS_ADDRESS':'unix:path='+P,'WAYLAND_DISPLAY':P,'DISPLAY':':77','SSH_AUTH_SOCK':P}
A=Desk('A',WP+'/p1',other='B',environ=env,probe=('tureen-decoy',P,port)); B=Desk('B',WP+'/p2',other='A',environ=env,probe=('tureen-decoy',P,port))
ra,rb=A.stage('ready'),B.stage('ready'); show('two at once',[ra,rb])
time.sleep(.5)
def probe(d): return json.loads(next(l for l in d.text().split('\n') if l.startswith('PROBE '))[6:])
for d in (A,B): p=probe(d); show(d.name+' probes',{k:p[k] for k in ('host socket by path','host abstract socket','host tcp port','the other session','read secret file','take control channel','processes seen','addresses')})
show('names seen on A bus',[r[1] for r in A.ask('tree').get('rows',[]) if r[0]=='application']); show('names seen on B bus',[r[1] for r in B.ask('tree').get('rows',[]) if r[0]=='application'])
# the shell's own Eval in the hands of the application
A.ask('key',codes=[15,15,28]); time.sleep(1); show('Eval by the application',next((json.loads(l[5:]) for l in A.text().split('\n') if l.startswith('EVAL ')),None))
show('decoys reached',hits); show('peaks MiB',[A.peak,B.peak]); show('B end',B.stop()); show('A still answers',len(A.ask('tree').get('rows',[]))>0)
show('A end',A.stop())
# a build beside an open window
def look(root):
    out={}
    for w,ds,fs in os.walk(root):
        if '.git' in ds: ds.remove('.git')
        for f in fs:
            try: s=os.lstat(os.path.join(w,f)); out[os.path.join(w,f)]=(s.st_mtime_ns,s.st_size,s.st_ino)
            except OSError: pass
    return out
F=WP+'/p1'; before=look(F); d=Desk('A',F); d.stage('ready'); show('window shows',labels(d.ask('tree'))[0])
form=contain.form(contain.Call(paths.Folders(F,(paths.Grant(F,'trusted'),)),HOME))
r=runner.run('sh ./build.sh',F,form=form,seconds=20) if 'seconds' in runner.run.__code__.co_varnames else None
show('build beside it',{'code':r.code,'waited':round(r.waited,3),'took':round(r.seconds,2),'said':r.tail.strip()})
after=look(F); show('changed since it opened',sorted(os.path.relpath(p,F) for p in after if after[p]!=before.get(p)))
show('window still shows',labels(d.ask('tree'))[0]); d.ask('key',codes=[15,28]); time.sleep(.4); show('after it reads a file late',labels(d.ask('tree'))[0]); show('old window end',d.stop())
d=Desk('A',F); d.stage('ready'); show('fresh window shows',labels(d.ask('tree'))[0]); d.stop()
t=time.monotonic(); n=len(look(PR)); show('looking at a large project',{'files':n,'ms':round((time.monotonic()-t)*1000)})
# a project that asked for writing: its window holds the folder's turn
gate=threading.Event(); held=threading.Event()
def writer():
    with runner.turns([F],time.monotonic()+5):
        w=Desk('A',F,trust='trusted'); w.stage('ready'); show('writable: wrote',os.path.exists(F+'/made-by-app')); held.set(); gate.wait(40); w.stop()
th=threading.Thread(target=writer); th.start(); held.wait(40)
try: runner.run('true',F,form=form,seconds=2); show('command beside a writable window','ran')
except runner.NotRun as e: show('command beside a writable window',[e.reason,str(e)[:140].replace(F,'FOLDER')])
gate.set(); th.join(); r=runner.run('rm -rf made-by-app build && echo free',F,form=form,seconds=10); show('after it closed',r.tail.strip())
