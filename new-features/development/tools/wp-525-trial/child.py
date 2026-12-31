"""Started and killed by endings.py: one session, and the processes it is made of. See README.md."""
from lib import *
d=Desk('A',WP+'/p1'); d.stage('ready'); time.sleep(.3); print(json.dumps({str(p):i for p,i in d.known.items()}),flush=True); time.sleep(60)
