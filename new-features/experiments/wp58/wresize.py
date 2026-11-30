"""WP-58: why the layout tests' `resize` waits in vain on this display. A plain `Adw.ApplicationWindow`, no Tureen:
the monitor's size, then `set_default_size(W, 900)` and `present()` as `ResponseLayoutTests.resize` does, for
1050, 1100 and 1250, the window's width read for 3 s after each. Ends itself (alarm, 20 s). Prints one JSON line.
"""
import json
import signal
import time

signal.alarm(20)
import gi  # noqa: E402
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
from gi.repository import Adw, Gdk, GLib, Gtk  # noqa: E402

Adw.init()
display = Gdk.Display.get_default()
monitors = display.get_monitors()
found = {'display': type(display).__name__,
         'monitors': [{'geometry': [m.get_geometry().x, m.get_geometry().y, m.get_geometry().width,
                                    m.get_geometry().height], 'scale': m.get_scale(), 'model': m.get_model()}
                      for m in (monitors.get_item(i) for i in range(monitors.get_n_items()))]}


def pump(seconds):
    context = GLib.MainContext.default()
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        while context.pending():
            context.iteration(False)
        time.sleep(0.005)


window = Adw.ApplicationWindow(default_width=1000, default_height=800)
window.present()
pump(1.5)
found['first'] = [window.get_width(), window.get_height(), window.is_maximized()]
for width in (1050, 1100, 1250):
    window.set_default_size(width, 900)
    window.present()
    pump(3.0)
    found[str(width)] = [window.get_width(), window.get_height(), window.is_maximized()]
window.destroy()
pump(0.3)
print(json.dumps(found), flush=True)
