"""Observations of the two synthetic drafts and of the list. Only loaded by desk.py inside the trial."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time

import gi
gi.require_version('GdkPixbuf', '2.0')
from gi.repository import Atspi, GdkPixbuf, GLib

ROOT = Path('/tmp/desk')
REMOTE = 'org.gnome.Mutter.RemoteDesktop'
SHOT = 'org.gnome.Shell.Screenshot'


def pump(seconds):
    context = GLib.MainContext.default()
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        context.iteration(False)
        time.sleep(.003)


def children(node):
    for i in range(node.get_child_count()):
        child = node.get_child_at_index(i)
        if child is not None:
            yield child


def walk(node, depth=0):
    yield node
    if depth < 32:
        for child in children(node):
            yield from walk(child, depth + 1)


def observe(name, pid, env, bus, ev, call, remote_path, say):
    broker = Path.cwd() / 'gtk-mcp'

    def press(*keys):
        held = []
        try:
            for key in keys:
                held.append(key)
                call(REMOTE, remote_path, REMOTE + '.Session', 'NotifyKeyboardKeycode',
                     GLib.Variant('(ub)', (key, True)))
        finally:
            for key in reversed(held):
                call(REMOTE, remote_path, REMOTE + '.Session', 'NotifyKeyboardKeycode',
                     GLib.Variant('(ub)', (key, False)))

    def mcp(tool, output=None, **params):
        argv = [str(broker), 'call', tool, json.dumps(params)]
        if output:
            argv.extend(['--output', str(output)])
        return json.loads(subprocess.check_output(argv, timeout=6, cwd=ROOT,
                          env={**env, 'GTK_MCP_DIR': '/tmp/desk/run/mcp'}))

    def nodes():
        for peer in children(Atspi.get_desktop(0)):
            if peer.get_process_id() == pid:
                yield from walk(peer)

    def inspect(label):
        pump(.55)
        windows = ev("""global.get_window_actors().map(a => {
            const w = a.meta_window, rect = w.get_frame_rect();
            return {id:w.get_stable_sequence(), active:w.has_focus(), pid:w.get_pid(),
                    path:w.get_gtk_window_object_path(), parent:w.get_transient_for()?.get_stable_sequence(),
                    title:w.get_title(), size:[rect.width,rect.height]};
        })""")
        accessible = []
        active_frame = None
        for n in nodes():
            role = n.get_role_name()
            state = n.get_state_set()
            flags = [f for f in ('ACTIVE', 'FOCUSED', 'MODAL') if state.contains(getattr(Atspi.StateType, f))]
            if role in ('frame', 'dialog', 'menu') or flags:
                accessible.append([role, n.get_name(), n.get_accessible_id(), n.path, flags])
            if role == 'frame' and 'ACTIVE' in flags:
                active_frame = n
        extra = {}
        if broker.exists():
            extra['gtk_mcp'] = [{k: w[k] for k in ('ref', 'app_window_id', 'active', 'title')}
                                for w in mcp('list_windows')['windows']]
        say(case=label, windows=windows, atspi=accessible, **extra)
        return windows, active_frame

    def capture(label, switch_to=None):
        # Deliberately change focus between issuing the asynchronous call and consuming its reply.
        def focus():
            return ev('global.display.focus_window?.get_stable_sequence()')

        reply = []

        def finished(conn, result):
            try:
                reply.append(conn.call_finish(result).unpack()[0])
            except GLib.Error as error:
                reply.append(str(error))

        before = focus()
        path = ROOT / (label + '.png')
        bus.call(SHOT, '/org/gnome/Shell/Screenshot', SHOT, 'ScreenshotWindow',
                 GLib.Variant('(bbbs)', (True, False, False, str(path))), None, 0, 4000, None, finished)
        if switch_to is not None:
            ev('Main.activateWindow(global.get_window_actors().map(a=>a.meta_window)'
               f'.find(w=>w.get_stable_sequence()==={int(switch_to)})); 1')
        deadline = time.monotonic() + 5
        while not reply and time.monotonic() < deadline:
            pump(.005)
        after = focus()
        if reply != [True]:
            raise RuntimeError(f'No picture for {label}: {reply}')
        pix = GdkPixbuf.Pixbuf.new_from_file(str(path))
        say(shot=label, focus=[before, after], size=[pix.get_width(), pix.get_height()],
            pixels=hashlib.sha256(pix.get_pixels()).hexdigest()[:12])
        return pix

    def reopen(old, new):
        if old is None or new is None:
            raise RuntimeError('Missing active frame')
        try:
            old.clear_cache()
            state = old.get_state_set().contains(Atspi.StateType.DEFUNCT)
        except GLib.Error:
            state = 'unavailable'
        say(case='old frame after reopening', defunct=state, same_path=old.path == new.path)

    if name == 'Editor':
        inspect('first')
        press(29, 49)  # Ctrl+N
        windows, old = inspect('second')
        first, = [w['id'] for w in windows if not w['active']]
        second, = [w['id'] for w in windows if w['active']]
        press(125, 103)  # Super+Up, distinguish the windows by size for this experiment
        inspect('maximized')
        capture('large')
        for attempt in range(3):
            capture(f'large-to-small-{attempt}', first)
            if attempt == 0:
                inspect('first active')
                capture('small')
            else:
                pump(.4)
            capture(f'small-to-large-{attempt}', second)
            pump(.4)
        inspect('second active')
        plain = capture('closed-menu')
        press(68)  # F10
        inspect('menu')
        menu = capture('open-menu')
        if plain.get_height() == menu.get_height() and plain.get_rowstride() == menu.get_rowstride():
            offset = 100 * plain.get_rowstride()
            say(case='menu', changed_bytes_below_header=sum(a != b for a, b in
                zip(plain.get_pixels()[offset:], menu.get_pixels()[offset:])))
        press(1)
        pump(.4)
        press(29, 42, 31)  # Ctrl+Shift+S
        inspect('save as')
        capture('dialog')
        press(15)  # Tab while the modal is active
        inspect('tab in dialog')
        press(1)
        inspect('cancelled')
        press(56, 62)  # Alt+F4
        inspect('closed')
        press(29, 49)
        _, new = inspect('reopened')
        reopen(old, new)
        return

    inspect('list')
    if broker.exists():
        def widgets(node):
            yield node
            for child in node.get('children', []):
                yield from widgets(child)
        root = mcp('snapshot', format='json')['roots'][0]
        ref = next(w['ref'] for w in widgets(root) if w.get('identity', {}).get('buildable_id') == 'slot_3')

    def truth():
        return json.loads((ROOT / 'bound.json').read_text())

    def row(label):
        observed = [n.path for n in nodes() if n.get_accessible_id() == 'slot_3']
        info = {}
        if broker.exists():
            widget = mcp('inspect', target=ref)
            info = dict(ref=widget['ref'], text=widget['text'], slot=widget['identity']['buildable_id'],
                        state=widget['state'], mapped=widget['flags']['mapped'])
        say(case=label, position=truth()['position'], atspi=observed, gtk_mcp=info)

    row('before')
    press(63)  # F5
    pump(1)
    row('jump')
    press(65)  # F7
    pump(1)
    row('return to slot')

    def picture(label):
        capture(label)
        if broker.exists():
            path = ROOT / ('widget-' + label + '.png')
            moving = truth()['moving']
            result = mcp('capture', output=path, target=root['ref'])
            pixels = GdkPixbuf.Pixbuf.new_from_file(str(path)).get_pixels()
            say(widget=label, moving=[moving, truth()['moving']], stale=result.get('stale'),
                pixels=hashlib.sha256(pixels).hexdigest()[:12])

    picture('before')
    press(64)  # F6
    pump(.2)
    picture('early')
    pump(.25)
    picture('later')
    pump(1.9)
    picture('settled')
    press(66)  # F8
    _, old = inspect('another window')
    press(56, 62)
    inspect('closed')
    press(66)
    _, new = inspect('reopened')
    reopen(old, new)
