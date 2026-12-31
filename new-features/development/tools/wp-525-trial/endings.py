"""Every way a session can end: nothing may be left running. See README.md."""
from lib import *
F=WP+'/p1'; every=[]
# stopped at many moments of starting
for at in (.02,.15,.3,.5,.8,1.4,2.0,2.5,3.2,4.0):
    d=Desk('A',F); time.sleep(at); last=[m.get('stage') for m in d.messages if 'stage' in m][-1:]; e=d.stop(); every.append([at,(last or ['none'])[0],e['ended in s'],e['watched'],e['left running']])
show('stopped after s, stage reached, ended in s, processes seen, left',every)
# stopped in the middle of an operation
d=Desk('A',F); d.stage('ready'); threading.Thread(target=lambda:d.mine.sendall(b'{"id":999,"op":"key","codes":[30,30,30,30,30,30,30,30,30,30]}\n')).start(); time.sleep(.4); show('stopped while keys are pressed',d.stop())
# its longest life
d=Desk('A',F,life=6); d.stage('ready'); d.run.done.wait(20); time.sleep(.2); show('at its limit',{'timed out':d.run.timed_out,'by':d.run.stage,'seconds':round(time.monotonic()-d.began,1),'left':alive(d.known)})
# the window application kills the helper
d=Desk('A',F); d.stage('ready'); r=d.ask('eval',js="imports.gi.GLib.spawn_command_line_sync('/usr/bin/kill -9 2')[0]"); d.run.done.wait(10); time.sleep(.2); show('the helper killed from inside',{'answer':r,'code':d.run.code,'closed':d.messages[-1],'left':alive(d.known)})
# no gnome-shell
d=Desk('A',F,more=['--ro-bind','/dev/null','/usr/bin/gnome-shell']); show('without gnome-shell',d.stage('ready')); d.run.done.wait(10); show('its end',{'code':d.run.code,'left':alive(d.known)})
# Tureen itself killed hard: this starts a second program and kills exactly that one
p=subprocess.Popen([sys.executable,'-B',HERE+'/child.py'],stdout=subprocess.PIPE,text=True,env={**os.environ,'WP525_WORK':WP}); known={int(k):tuple(v) for k,v in json.loads(p.stdout.readline()).items()}
show('before the kill, running',len(alive(known))); p.kill(); p.wait(); time.sleep(.6); show('after the kill, left',alive(known))
