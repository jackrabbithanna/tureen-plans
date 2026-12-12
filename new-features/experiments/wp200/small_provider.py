"""WP-200's small process: the search provider with no GTK. `small_entry.py` starts it (as a launcher's branch
would); it loads `gi` with Gio and GLib, the reader (`sqlite3`), takes the session bus that `DBUS_SESSION_BUS_ADDRESS`
names (always the measurement's private bus), exports `provider_common`'s objects, owns
`io.github.jackrabbithanna.Tureen.SearchProvider` and serves until `Quit`, its life (`WP200_LIFE`) or the bus ends."""
import os
import time

NAME = 'io.github.jackrabbithanna.Tureen.SearchProvider'


def main(started):
    marks = {'start': started}
    import gi
    marks['import_gi'] = time.monotonic()
    from gi.repository import Gio, GLib
    marks['import_gio'] = time.monotonic()
    import provider_common
    marks['import_rest'] = time.monotonic()
    loop = GLib.MainLoop()
    connection = Gio.bus_get_sync(Gio.BusType.SESSION, None)
    marks['bus'] = time.monotonic()
    provider = provider_common.Provider(marks, loop.quit)
    provider.register(connection)
    owned = connection.call_sync('org.freedesktop.DBus', '/org/freedesktop/DBus', 'org.freedesktop.DBus',
                                 'RequestName', GLib.Variant('(su)', (NAME, 4)), GLib.VariantType.new('(u)'),
                                 Gio.DBusCallFlags.NONE, 5000, None).unpack()[0]
    marks['name'] = time.monotonic()
    if owned != 1:
        raise SystemExit(f'{NAME} is not ours: {owned}')
    GLib.timeout_add_seconds(int(os.environ.get('WP200_LIFE', '90')), lambda: loop.quit() or False)
    loop.run()
    provider.unregister(connection)
    if provider.conn is not None:
        provider.conn.close()
