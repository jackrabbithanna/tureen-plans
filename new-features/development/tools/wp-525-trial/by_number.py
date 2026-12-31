"""A picture of one window by its number in the hidden shell, whichever window is active, and of an open menu by itself.
GNOME Text Editor with two empty drafts, the second maximized. See README.md."""
import json
import tempfile
import time

from lib import Desk, show

ACTORS = 'global.get_window_actors()'
WINDOWS = ACTORS + """.map(a => ({id: a.meta_window.get_stable_sequence(), active: a.meta_window.has_focus(),
    parent: a.meta_window.get_transient_for()?.get_stable_sequence() ?? null, width: a.meta_window.get_frame_rect().width}))"""
ACTIVATE = 'Main.activateWindow(' + ACTORS + '.map(a => a.meta_window).find(w => w.get_stable_sequence() === %d)); 1'
# Keys held together. The helper's own `key` presses one after another.
CHORD = """(() => {
    const {Clutter} = imports.gi, keys = %s;
    const device = global._trialKeys ??= Clutter.get_default_backend().get_default_seat()
        .create_virtual_device(Clutter.InputDeviceType.KEYBOARD_DEVICE);
    const now = () => global.get_current_time() * 1000;
    for (const key of keys) device.notify_key(now(), key, 1);
    for (const key of [...keys].reverse()) device.notify_key(now(), key, 0);
    return 1;
})()"""
# %(first)s runs in the same call, before the picture is taken.
PICTURE = """(() => {
    const {Gio, Shell} = imports.gi;
    const actor = global.get_window_actors().find(a => a.meta_window.get_stable_sequence() === %(id)d);
    if (!actor) return {error: 'no such window'};
    %(first)s;
    const texture = actor.paint_to_content(null).get_texture();
    const stream = Gio.File.new_for_path('%(path)s').replace(null, false, 0, null);
    Shell.Screenshot.composite_to_stream(texture, 0, 0, -1, -1, 1, null, 0, 0, 1, stream).then(() => stream.close(null));
    return {active: global.display.focus_window?.get_stable_sequence() ?? null};
})()"""
DESKTOP = """(() => {
    const {Gio, Shell} = imports.gi;
    const stream = Gio.File.new_for_path('%s').replace(null, false, 0, null);
    new Shell.Screenshot().screenshot_area(0, 0, 1280, 900, stream).then(() => stream.close(null));
    return 1;
})()"""
SIZE = "import sys; b = open(sys.argv[1], 'rb').read(24); print(*(int.from_bytes(b[i:i + 4], 'big') for i in (16, 20)))"
# The bytes that differ below the top 140 rows, so without the shell's own bar and the editor's header.
DIFFER = """import gi, sys
gi.require_version('GdkPixbuf', '2.0')
from gi.repository import GdkPixbuf
a, b = (GdkPixbuf.Pixbuf.new_from_file(p) for p in sys.argv[1:])
start = 140 * a.get_rowstride()
print(sum(x != y for x, y in zip(a.get_pixels()[start:], b.get_pixels()[start:])))"""


def trial(desk):
    def ev(js):
        answer = desk.ask('eval', js=js)
        return answer.get('value', answer)

    def python(code, *paths):
        out = desk.ask('tool', argv=['/usr/bin/python3', '-I', '-c', code, *paths]).get('out', '')
        return out.partition('\n')[0]

    def press(*keys):
        ev(CHORD % json.dumps(keys))
        time.sleep(.8)

    def picture(window, switch_to=None):
        path = f'/tmp/desk/window-{window}.png'
        first = '' if switch_to is None else ACTIVATE % switch_to
        answer = ev(PICTURE % dict(id=window, path=path, first=first))
        time.sleep(.35)
        return dict(asked=window, **answer, size=python(SIZE, path))

    def desktop(name):
        path = f'/tmp/desk/{name}.png'
        ev(DESKTOP % path)
        time.sleep(.8)
        return path

    press(29, 49)  # Ctrl+N
    press(125, 103)  # Super+Up, to tell the two windows by their size
    show('windows', ev(WINDOWS))
    for window in (1, 2):
        show('picture', picture(window))
    for attempt in range(12):
        asked, other = (2, 1) if attempt % 2 == 0 else (1, 2)
        ev(ACTIVATE % asked)
        time.sleep(.25)
        show('the other one made active first', picture(asked, other))
    ev(ACTIVATE % 2)
    time.sleep(.5)
    press(68)  # F10
    windows = ev(WINDOWS)
    show('with the menu open', windows)
    for window in windows:
        if window['parent'] is not None:
            show('the menu by itself', picture(window['id']))
    opened = desktop('opened')
    press(1)  # Escape
    show('bytes the menu changes in a picture of the whole desktop', python(DIFFER, opened, desktop('closed')))


def main():
    with tempfile.TemporaryDirectory(prefix='by-number-') as folder:
        desk = Desk('Pictures', folder, app=['/usr/bin/gnome-text-editor', '--standalone'], life=75)
        try:
            ready = desk.stage('ready')
            if not ready or ready['stage'] != 'ready':
                raise RuntimeError(f'Not ready: {ready}')
            trial(desk)
        finally:
            show('end', desk.stop())


if __name__ == '__main__':
    main()
