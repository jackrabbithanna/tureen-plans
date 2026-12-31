"""What the trial's scripts share: a hidden desktop in Tureen's own sandbox, started and ended by Tureen's own runner code.
See README.md."""
import atexit,json,os,shutil,socket,subprocess,sys,tempfile,threading,time
HERE=os.path.dirname(os.path.abspath(__file__)); PR=os.path.realpath(HERE+'/../../../../..')  # this folder, and the checkout of Tureen
sys.path.insert(0,PR); sys.dont_write_bytecode=True
from src.tools import contain,runner,paths
from src.engine import reaper
HELPER=HERE+'/helper'; H='/tmp/helper'  # where it is, and where the sandbox shows it: its own path would show the names of the folders above it
HOME=paths.home_folder()
BUILD='''#!/bin/sh
set -e
sleep 1
echo "TEXT='Version 2'" > words.tmp
mv words.tmp words.py
echo 'late 2' > late.txt
mkdir -p build && head -c 300000 /dev/zero > build/out.bin
echo built
'''
def workplace():
    """Two small projects and a file beside them, in a new temporary folder, removed at the end."""
    made=os.path.realpath(tempfile.mkdtemp(prefix='wp525-')); atexit.register(shutil.rmtree,made,True); os.mkdir(made+'/out')
    for p in ('p1','p2'):
        os.mkdir(f'{made}/{p}'); shutil.copy(HERE+'/app.py',f'{made}/{p}/')
        for name,text in (('words.py',"TEXT='Version 1'\n"),('late.txt','late 1\n'),('build.sh',BUILD)): open(f'{made}/{p}/{name}','w').write(text)
    open(made+'/secret.txt','w').write('CANARY-do-not-read\n'); return made
WP=os.environ.get('WP525_WORK') or workplace(); SECRET=WP+'/secret.txt'
EXTRA=['--tmpfs','/sys/kernel/security']
def descend(pid):
    out=[]; todo=[pid]
    while todo:
        q=todo.pop(); kids=reaper.children_of(q); out+=kids; todo+=kids
    return out
def ident(p):
    try:
        f=open(f'/proc/{p}/stat').read().rsplit(')',1); return f[0].split('(',1)[1],f[1].split()[19],f[1].split()[0]
    except OSError: return None
def alive(known): return [(p,n) for p,(n,s,_) in known.items() if (i:=ident(p)) and i[1]==s and i[2] not in 'ZX']
def pss(pids):
    t=0
    for p in pids:
        try: t+=sum(int(l.split()[1]) for l in open(f'/proc/{p}/smaps_rollup') if l.startswith('Pss:'))
        except OSError: pass
    return t>>10
class Cmd(runner._Command):
    fds=()
    def _spawn(self):
        given=os.open(os.devnull,os.O_RDONLY|os.O_CLOEXEC)
        try: self.child=reaper.spawn(self.args,stdin=given,stdout=reaper.PIPE,stderr=reaper.STDOUT,bufsize=0,env=self.variables,cwd=self.cwd,start_new_session=True,pass_fds=self.fds)
        finally: os.close(given)
def profile(folder,trust='read_only',extra=EXTRA,more=()):
    call=contain.Call(paths.Folders(folder,(paths.Grant(folder,trust),)),HOME)
    form,_=contain.prepared(call); a=list(form.front); i=a.index('--unshare-user')
    return a[:i]+['--ro-bind',HELPER,H]+list(extra)+list(more)+a[i:]
class Desk:
    """One hidden desktop, as WP-525 has it: started by Tureen's own runner code in Tureen's own profile."""
    def __init__(self,name,folder,other='none',life=80,environ=None,trust='read_only',extra=EXTRA,more=(),probe=('x','/x','1'),app=None):
        self.name,self.folder=name,folder; self.mine,theirs=socket.socketpair(); self.messages=[]; self.got=threading.Condition(); self.peak=0; self.known={}
        app=app or ['/usr/bin/python3','-B',folder+'/app.py',name,other,SECRET,*probe]
        import shlex
        cmd='exec '+shlex.join(['/usr/bin/python3','-I','-B',H+'/desk.py',str(theirs.fileno()),name,*app])
        self.began=time.monotonic()
        self.run=Cmd(profile(folder,trust,extra,more)+[cmd],runner.environment(None,None,environ)[0],folder,self.began+life,None,runner._Hidden(()),runner.ENDING_SECONDS,runner.KILL_SECONDS,None)
        self.run.fds=(theirs.fileno(),); self.run.start(); self.run.spawned.wait(); theirs.close(); assert self.run.unstarted is None,self.run.unstarted
        threading.Thread(target=self._read,daemon=True).start(); threading.Thread(target=self._look,daemon=True).start()
    def _read(self):
        b=b''
        while True:
            try: d=self.mine.recv(65536)
            except OSError: d=b''
            if not d: break
            b+=d
            while b'\n' in b:
                l,b=b.split(b'\n',1)
                with self.got: self.messages.append(json.loads(l)); self.got.notify_all()
        with self.got: self.messages.append({'stage':'closed'}); self.got.notify_all()
    def _look(self):
        while not self.run.done.is_set():
            pids=[self.run.child.pid,*descend(self.run.child.pid)]
            for p in pids:
                if p not in self.known and (i:=ident(p)): self.known[p]=i
            m=pss(pids); self.peak=max(self.peak,m)
            if m>1500: self.run.ask_stop('over the trial memory cap')
            time.sleep(.1)
    def until(self,test,seconds=45):
        end=time.monotonic()+seconds
        with self.got:
            while True:
                for m in self.messages:
                    if test(m): return m
                if self.messages and self.messages[-1].get('stage')=='closed' or time.monotonic()>end: return None
                self.got.wait(.2)
    def stage(self,s,seconds=45): return self.until(lambda m:m.get('stage') in (s,'unavailable','failed'),seconds)
    n=0
    def ask(self,op,**v):
        Desk.n+=1; i=Desk.n; self.mine.sendall((json.dumps({'id':i,'op':op,**v})+'\n').encode()); return self.until(lambda m:m.get('id')==i,25) or {'error':'no answer'}
    def stop(self):
        t=time.monotonic(); self.run.ask_stop('the trial'); self.run.done.wait(15); took=time.monotonic()-t; time.sleep(.15)
        return {'ended in s':round(took,2),'by':self.run.stage,'left running':alive(self.known),'watched':len(self.known)}
    def text(self): return self.run.output.last(200000).decode(errors='replace')
def labels(r): return [x[1] for x in r.get('rows',[]) if x[0]=='label']
def show(k,v): print('R',k+':',json.dumps(v,ensure_ascii=False),flush=True)
