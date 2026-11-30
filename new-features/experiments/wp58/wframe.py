"""WP-58: the application as it starts, on a real display, to its main window's first frame; then it quits.

    python3 wframe.py RUNTIME DATA [DAEMON-OPTIONS...]

`TureenApplication` with the build's resource, its runtime and data folders given, its daemon `wdaemon.py` (started
by its own start, as the launcher's would be). Non-unique, with an application id of its own, so it never reaches
an instance of the user's. Marks to WP58_TRACE, `{who: frame, ...}`: exec, imported (GTK, Adw, the resource,
`src.main`), startup_mapped and startup_frame (the start-up window), main_mapped and main_frame (the main window's
`map` and the first `after-paint` of its frame clock), then quit asked. It ends itself at DEADLINE seconds whatever
happens (an alarm), and asks to quit at QUIT seconds if the main window never drew.
"""
import time
T0 = time.monotonic()
import json  # noqa: E402
import os  # noqa: E402
import signal  # noqa: E402
import sys  # noqa: E402
import uuid  # noqa: E402

DEADLINE = 40
QUIT = 25
signal.alarm(DEADLINE)
TRACE = os.environ.get('WP58_TRACE', '')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))


def mark(what, **fields):
    if TRACE:
        line = json.dumps({'who': 'frame', 'pid': os.getpid(), 'what': what, 't': fields.pop('t', time.monotonic()),
                           **fields}) + '\n'
        descriptor = os.open(TRACE, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
        os.write(descriptor, line.encode())
        os.close(descriptor)


mark('exec', t=T0)
sys.path.insert(0, ROOT)
import gettext  # noqa: E402
gettext.install('tureen')
import gi  # noqa: E402
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
from gi.repository import Gdk, Gio, GLib, Gtk  # noqa: E402
Gio.Resource.load(os.path.join(ROOT, '_build', 'src', 'tureen.gresource'))._register()
from src.main import TureenApplication  # noqa: E402
from src.startup import StartupWindow  # noqa: E402
from src.window import TureenWindow  # noqa: E402
mark('imported')


def main(argv):
    runtime, data, options = argv[0], argv[1], argv[2:]
    command = [sys.executable, os.path.join(HERE, 'wdaemon.py'), *options]
    app = TureenApplication('0.0-test', runtime=runtime, data=data, command=command)
    app.set_application_id('io.github.jackrabbithanna.Tureen.WP58x' + uuid.uuid4().hex)
    app.set_flags(Gio.ApplicationFlags.NON_UNIQUE)
    seen = {}

    def once(name, **fields):
        if name not in seen:
            seen[name] = time.monotonic()
            mark(name, **fields)

    def watch(window, prefix):
        window.connect('map', lambda *_: once(prefix + '_mapped'))

        def realized(*_):
            clock = window.get_frame_clock()
            if clock is not None:
                clock.connect('after-paint', lambda *_: drawn(window, prefix))
        window.connect('realize', realized)

    def drawn(window, prefix):
        if prefix + '_frame' in seen:
            return
        once(prefix + '_frame', backend=type(window.get_display()).__name__,
             renderer=type(window.get_renderer()).__name__ if window.get_renderer() else None,
             width=window.get_width(), height=window.get_height())
        if prefix == 'main':
            GLib.timeout_add(300, lambda: shutdown(window) and False)

    def shutdown(window):
        mark('quit_asked')
        window.request_shutdown()

    def added(_app, window):
        if isinstance(window, StartupWindow):
            watch(window, 'startup')
        elif isinstance(window, TureenWindow):
            watch(window, 'main')

    def late():
        if 'main_frame' not in seen:
            mark('late')
            app.quit()
        return False
    app.connect('window-added', added)
    GLib.timeout_add_seconds(QUIT, late)
    code = app.run([sys.argv[0]])
    mark('ended', code=code, display=type(Gdk.Display.get_default()).__name__ if Gdk.Display.get_default() else None,
         gtk=Gtk.get_minor_version())
    return code


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
