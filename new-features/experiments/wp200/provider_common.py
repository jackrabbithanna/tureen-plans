"""WP-200: what both forms of the prototype provider export: `org.gnome.Shell.SearchProvider2` (the two result-set
methods and `GetResultMetas` answer from `reader.search`; `ActivateResult` and `LaunchSearch` do nothing here), and a
control interface of the measurement's own (`io.github.jackrabbithanna.Tureen.WP200`: `Report` gives the process's
marks and loaded modules as JSON, `Quit` ends it). Imports `gi` (Gio, GLib), `json`, `os`, `sys`, `time` and the
reader; nothing of GTK and nothing of Tureen's.

The database is `WP200_DB`; every process ends by itself `WP200_LIFE` seconds after it starts (default 90)."""
import json
import os
import sys
import time

from gi.repository import Gio, GLib

import reader

PATH = '/io/github/jackrabbithanna/Tureen/SearchProvider'
CONTROL_PATH = '/io/github/jackrabbithanna/Tureen/WP200'
XML = '''<node>
<interface name="org.gnome.Shell.SearchProvider2">
  <method name="GetInitialResultSet"><arg type="as" name="terms" direction="in"/>
    <arg type="as" name="results" direction="out"/></method>
  <method name="GetSubsearchResultSet"><arg type="as" name="previous_results" direction="in"/>
    <arg type="as" name="terms" direction="in"/><arg type="as" name="results" direction="out"/></method>
  <method name="GetResultMetas"><arg type="as" name="identifiers" direction="in"/>
    <arg type="aa{sv}" name="metas" direction="out"/></method>
  <method name="ActivateResult"><arg type="s" name="identifier" direction="in"/>
    <arg type="as" name="terms" direction="in"/><arg type="u" name="timestamp" direction="in"/></method>
  <method name="LaunchSearch"><arg type="as" name="terms" direction="in"/>
    <arg type="u" name="timestamp" direction="in"/></method>
</interface>
<interface name="io.github.jackrabbithanna.Tureen.WP200">
  <method name="Report"><arg type="s" direction="out"/></method>
  <method name="Quit"/>
</interface>
</node>'''
NODE = Gio.DBusNodeInfo.new_for_xml(XML)
FORBIDDEN_TOP = ('src', 'tureen')
FORBIDDEN_GI = ('Gtk', 'Gdk', 'Adw', 'GdkPixbuf', 'Gsk', 'Pango', 'Graphene')


class Provider:
    """The objects on a connection, and what was seen: `marks` (monotonic), `answers`, `first_modules`."""

    def __init__(self, marks, quit):
        self.marks = marks
        self.quit = quit
        self.conn = None
        self.metas = {}
        self.calls = []
        self.first_modules = None
        self.ids = []
        self.extra = None

    def register(self, connection):
        self.ids = [connection.register_object(PATH, NODE.interfaces[0], self._method, None, None),
                    connection.register_object(CONTROL_PATH, NODE.interfaces[1], self._method, None, None)]

    def unregister(self, connection):
        for each in self.ids:
            connection.unregister_object(each)
        self.ids = []

    def _search(self, terms):
        steps = {'call': time.monotonic()}
        if self.conn is None:
            self.conn = reader.open_ro(os.environ['WP200_DB'], int(os.environ.get('WP200_TIMEOUT_MS', '250')))
            steps['opened'] = time.monotonic()
        found = reader.search(self.conn, ' '.join(terms), steps)
        for row in found:
            self.metas[row[0]] = row
        steps['answered'] = time.monotonic()
        self.calls.append(steps)
        return [row[0] for row in found]

    def _method(self, connection, sender, path, interface, name, parameters, invocation):
        if 'first_call' not in self.marks:
            self.marks['first_call'] = time.monotonic()
        if name == 'GetInitialResultSet':
            invocation.return_value(GLib.Variant('(as)', (self._search(parameters.unpack()[0]),)))
        elif name == 'GetSubsearchResultSet':
            invocation.return_value(GLib.Variant('(as)', (self._search(parameters.unpack()[1]),)))
        elif name == 'GetResultMetas':
            metas = []
            for each in parameters.unpack()[0]:
                row = self.metas.get(each)
                if row is not None:
                    metas.append({'id': GLib.Variant('s', row[0]), 'name': GLib.Variant('s', row[1]),
                                  'description': GLib.Variant('s', row[3] or row[2])})
            invocation.return_value(GLib.Variant('(aa{sv})', (metas,)))
        elif name in ('ActivateResult', 'LaunchSearch'):
            invocation.return_value(None)
        elif name == 'Report':
            invocation.return_value(GLib.Variant('(s)', (json.dumps(self.report()),)))
        elif name == 'Quit':
            invocation.return_value(None)
            GLib.idle_add(lambda: self.quit() or False)
        if self.first_modules is None and name == 'GetInitialResultSet':
            self.first_modules = sorted(sys.modules)

    def report(self):
        modules = self.first_modules or sorted(sys.modules)
        import gi
        namespaces = sorted(gi.Repository.get_default().get_loaded_namespaces())
        bad = [name for name in modules if name.split('.')[0] in FORBIDDEN_TOP
               or any(name == 'gi.repository.' + each for each in FORBIDDEN_GI)]
        bad += [each for each in namespaces if each in FORBIDDEN_GI]
        return {'pid': os.getpid(), 'marks': self.marks, 'calls': self.calls, 'modules': len(modules),
                'module_names': modules, 'gi_namespaces': namespaces, 'forbidden_loaded': bad,
                'dont_write_bytecode': sys.flags.dont_write_bytecode, 'python': sys.version,
                'reader_cached': getattr(reader, '__cached__', None) and os.path.exists(reader.__cached__),
                'sqlite': reader.sqlite3.sqlite_version, **(self.extra() if self.extra else {})}
