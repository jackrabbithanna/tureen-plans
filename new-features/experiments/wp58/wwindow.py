"""WP-58: the window's start path up to its context being ready, without showing a window.

    python3 wwindow.py RUNTIME DATA [DAEMON-OPTIONS...]

As the launcher and `main.py` do: GTK and libadwaita imported, the build's resource registered, `src.main`
imported (the window, the start-up window, every view module it loads); then what the start-up window's thread
does: `window_context.attached` (the real attach, the daemon started when none answers, an earlier version's
daemon taken over) and `directory.ensure_loaded()`. No window is made and GTK is not initialised. WP58_VERSION is
the window's version.

Marks to WP58_TRACE, `{who: window, ...}`: exec, toolkit (gi, Gtk, Adw, the resource), imported (`src.main`),
spawn (the daemon started), connected, initialized (each attach), attached (`attached` returned, a take-over
included), ready (the directory loaded), closed. It prints a JSON line: the take-over's answer and this process's
memory at `ready`.
"""
import time
T0 = time.monotonic()
import json  # noqa: E402
import os  # noqa: E402
import sys  # noqa: E402

TRACE = os.environ.get('WP58_TRACE', '')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))


def mark(what, **fields):
    if not TRACE:
        return
    line = json.dumps({'who': 'window', 'pid': os.getpid(), 'what': what,
                       't': fields.pop('t', time.monotonic()), **fields}) + '\n'
    descriptor = os.open(TRACE, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
    try:
        os.write(descriptor, line.encode())
    finally:
        os.close(descriptor)


mark('exec', t=T0)
sys.path.insert(0, ROOT)
sys.path.insert(1, HERE)
import gettext  # noqa: E402
gettext.install('tureen')
import gi  # noqa: E402
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
from gi.repository import Adw, Gio, Gtk  # noqa: E402,F401
Gio.Resource.load(os.path.join(ROOT, '_build', 'src', 'tureen.gresource'))._register()
mark('toolkit')
from src.main import TureenApplication  # noqa: E402,F401
mark('imported')
from src.engine import attach as attaching  # noqa: E402
from src.engine import connection as connections  # noqa: E402
from src.window_context import attached  # noqa: E402
import common  # noqa: E402

started, connected, opened, taken = (attaching.start, connections.Connection.connect, attaching._connect,
                                     attaching.take_over)


def start(*args, **kwargs):
    mark('spawn')
    return started(*args, **kwargs)


def connect(self, *args, **kwargs):
    result = connected(self, *args, **kwargs)
    mark('connected')
    return result


def initialize(*args, **kwargs):
    result = opened(*args, **kwargs)
    mark('initialized')
    return result


def take_over(*args, **kwargs):
    mark('take_over_start')
    try:
        return taken(*args, **kwargs)
    finally:
        mark('take_over_end')


attaching.start, connections.Connection.connect, attaching._connect = start, connect, initialize
import src.window_context as window_contexts  # noqa: E402
window_contexts.take_over = take_over


def main(argv):
    runtime, data, options = argv[0], argv[1], argv[2:]
    command = [sys.executable, os.path.join(HERE, 'wdaemon.py'), *options]
    said = []
    context = attached(os.environ.get('WP58_VERSION', '0.0-test'), runtime=runtime, data=data, command=command,
                       progress=said.append)
    mark('attached')
    context.directory.ensure_loaded()
    mark('ready', hosts=len(context.directory.hosts))
    memory = common.memory(os.getpid())
    context.close()
    mark('closed')
    print(json.dumps({'took_over': context.took_over, 'progress': said, 'memory': memory}), flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
