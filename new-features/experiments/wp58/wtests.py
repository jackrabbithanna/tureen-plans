"""WP-58: named tests of the suite, set up as `tests/run.py` sets up the whole suite (settings in memory, the build's
schema and resource, GTK and Adw initialised), for a display other than Broadway.

    python3 wtests.py ROOT RESOURCE TEST-ID...
"""
import gettext
import os
import sys
import unittest
from pathlib import Path

root = Path(sys.argv[1])
sys.dont_write_bytecode = True
sys.path.insert(0, str(root))
sys.path.insert(0, str(root / 'tests'))
os.environ['GSETTINGS_BACKEND'] = 'memory'
os.environ['GSETTINGS_SCHEMA_DIR'] = str(Path(sys.argv[2]).resolve().parents[1] / 'data')
gettext.install('tureen')
import gi  # noqa: E402
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
from gi.repository import Adw, Gdk, Gio, Gtk  # noqa: E402
os.environ['TUREEN_TEST_RESOURCE'] = str(Path(sys.argv[2]).resolve())
Gio.Resource.load(sys.argv[2])._register()
Gtk.init()
Adw.init()
display = Gdk.Display.get_default()
print('display', type(display).__name__ if display else None, flush=True)
if display is None:
    raise SystemExit('no display')
from src.window_state import window_settings  # noqa: E402
window_state = window_settings()


class Result(unittest.TextTestResult):
    def stopTest(self, test):
        super().stopTest(test)
        if window_state is not None:
            for key in window_state.props.settings_schema.list_keys():
                window_state.reset(key)


suite = unittest.defaultTestLoader.loadTestsFromNames(sys.argv[3:])
result = unittest.TextTestRunner(verbosity=2, resultclass=Result).run(suite)
sys.exit(not result.wasSuccessful())
