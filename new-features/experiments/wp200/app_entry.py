"""WP-200: the application's form. Run as `app_entry.py --gapplication-service` by the private bus's activation, from
a tree that holds a copy of `src/` (as `src`), `tureen.gresource`, `reader.py` and `provider_common.py`.

It does what the launcher (`src/tureen.in`) does for the window's branch (locale, gettext, the resource), imports
`src.main` and runs a subclass of `TureenApplication` whose `do_dbus_register` also exports `provider_common`'s
objects on the application's own connection, under the application's id. `src/main.py` is not edited. Startup holds
the application (a service is otherwise let go after its inactivity) and sets the process's life (`WP200_LIFE`);
nothing calls `activate`, so no window and no daemon: `do_activate` is where `TureenApplication` builds the start-up
window, which attaches to or starts the daemon. `WP200_WATCH` makes `do_activate` and the daemon's attach raise."""
import time
STARTED = time.monotonic()
import gettext  # noqa: E402
import locale  # noqa: E402
import os  # noqa: E402
import sys  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
locale.setlocale(locale.LC_ALL, '')
gettext.install('tureen')
marks = {'start': STARTED}
import gi  # noqa: E402
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
from gi.repository import Adw, Gio, GLib  # noqa: E402
marks['import_gi'] = time.monotonic()
Gio.Resource.load(os.path.join(HERE, 'tureen.gresource'))._register()
from src.main import TureenApplication  # noqa: E402
from src.engine import attach  # noqa: E402
marks['import_main'] = time.monotonic()
import provider_common  # noqa: E402
marks['import_rest'] = time.monotonic()


def refuse(*args, **kwargs):
    raise RuntimeError('WP-200: the application form must not attach to a daemon')


attach.attached = refuse
attach.start = refuse


def children():
    """The processes whose parent is this one (a daemon it started would be one)."""
    found = []
    for entry in os.listdir('/proc'):
        try:
            if entry.isdigit() and open(f'/proc/{entry}/stat').read().rsplit(')', 1)[1].split()[1] == str(os.getpid()):
                found.append(int(entry))
        except OSError:
            pass
    return found


class Provider(TureenApplication):
    def __init__(self):
        super().__init__('0.200-test', open_context=refuse)
        self.provider = provider_common.Provider(marks, self._end)
        self.provider.extra = lambda: {'windows': [type(each).__name__ for each in self.get_windows()],
                                       'threads': [each.name for each in __import__('threading').enumerate()],
                                       'os_threads': len(os.listdir(f'/proc/{os.getpid()}/task')),
                                       'child_processes': children()}
        self.connect('startup', self._started)

    def _started(self, application):
        marks['startup'] = time.monotonic()
        self.hold()
        GLib.timeout_add_seconds(int(os.environ.get('WP200_LIFE', '90')), lambda: self._end() or False)

    def _end(self):
        self.release()
        self.quit()

    def do_dbus_register(self, connection, path):
        marks['dbus_register'] = time.monotonic()
        self.provider.register(connection)
        return Adw.Application.do_dbus_register(self, connection, path)

    def do_dbus_unregister(self, connection, path):
        self.provider.unregister(connection)
        Adw.Application.do_dbus_unregister(self, connection, path)

    def do_activate(self):
        raise RuntimeError('WP-200: activate was called')


status = Provider().run(sys.argv)
sys.exit(status)
