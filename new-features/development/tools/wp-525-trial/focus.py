"""Whether a window keeps the keyboard focus after gtk4-builder-tool has rendered beside it, and Calculator. See README.md."""
from lib import *
R=['gtk4-builder-tool','render','--id=ok',H+'/ui.ui','/tmp/desk/r.png']
S="JSON.stringify({focus:global.display.focus_window?global.display.focus_window.get_title():null,overview:Main.overview.visible})"
entry=lambda d:[r[1] for r in d.ask('tree').get('rows',[]) if r[0]=='text']
st=lambda d,k:show(k,json.loads(d.ask('eval',js=S).get('value')))
d=Desk('A',WP+'/p1'); d.stage('ready'); d.ask('tool',argv=R); show('overview closed: key after render',d.ask('key',codes=[30,48]).get('error')); show('entry has',entry(d)); d.stop()
for n in (1,2):
    d=Desk('A',WP+'/p1'); d.stage('ready'); d.ask('eval',js='Main.overview.show(); 1'); time.sleep(1); st(d,'overview open'); show('render',d.ask('tool',argv=R).get('code')); time.sleep(.5); d.ask('eval',js='Main.overview.hide(); 1'); time.sleep(1.2); st(d,'overview closed after render')
    show('key',d.ask('key',codes=[30]).get('error')); show('entry has',entry(d))
    d.ask('eval',js="Main.activateWindow(global.get_window_actors()[0].meta_window); 1"); time.sleep(.5); st(d,'activated again'); show('key',d.ask('key',codes=[48]).get('error')); show('entry has',entry(d)); d.stop()
d=Desk('C',WP+'/p2',app=['gnome-calculator']); show('Calculator',d.stage('ready')); d.ask('key',codes=[2,3,28]); r=d.ask('tree').get('rows',[]); show('nodes',len(r)); show('texts',[x[1] for x in r if x[0]=='text'][:3]); show('peak MiB',d.peak); show('end',d.stop())
