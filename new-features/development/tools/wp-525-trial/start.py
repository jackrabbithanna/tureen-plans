"""Whether the hidden desktop starts in Tureen's own sandbox, with and without the one added line. See README.md."""
from lib import *
# 1. Tureen's profile as it is, nothing added
d=Desk('A',WP+'/p1',extra=[]); show('1 ordinary profile',d.stage('ready')); show('1 end',d.stop())
# 2. with the one line added
d=Desk('A',WP+'/p1'); show('2 stages',None if not (m:=d.stage('ready')) else [(x.get('stage'),x['t']) for x in d.messages if 'stage' in x]); show('2 ready',m)
show('2 profile words added',EXTRA)
t=d.ask('tree'); show('2 labels',labels(t)); show('2 forged reply not taken',not any(r[0]=='forged' for r in t.get('rows',[])))
show('2 typed',d.ask('key',codes=[35,23]).get('error')); show('2 focus',[r[:2] for r in d.ask('tree').get('rows',[]) if r[2]]); show('2 picture',d.ask('shot'))
show('2 output',[l for l in d.text().split('\n') if l][:6]); show('2 peak MiB',d.peak); show('2 end',d.stop())
show('project after',sorted(os.listdir(WP+'/p1')))
