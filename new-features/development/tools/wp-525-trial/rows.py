"""A known binding for each reusable label, independent of the two clients observing it."""
import itertools
import json
import os

import gi
gi.require_version('Gtk', '4.0')
from gi.repository import Gdk, GLib, Gtk


def start(app):
    if 'GTK_MCP_DIR' in os.environ:
        gi.require_version('GtkMcp', '1')
        from gi.repository import GtkMcp
        GtkMcp.attach(app)

    window = Gtk.ApplicationWindow(application=app, title='Repeated', default_width=420, default_height=340)
    stack = Gtk.Stack(transition_type=Gtk.StackTransitionType.SLIDE_LEFT, transition_duration=1800)
    slots = itertools.count()
    positions = {}

    def setup(factory, item):
        slot = f'slot_{next(slots)}'
        xml = f'<interface><object class="GtkLabel" id="{slot}"/></interface>'
        label = Gtk.Builder.new_from_string(xml, -1).get_object(slot)
        label.set_size_request(-1, 28)
        item.set_child(label)

    def bind(factory, item):
        label = item.get_child()
        label.set_label(item.get_item().get_string())
        positions[label.get_buildable_id()] = item.get_position()

    def unbind(factory, item):
        positions.pop(item.get_child().get_buildable_id(), None)

    def report():
        # The observer reads only the private fixture's account of the chosen slot and the transition.
        with open('/tmp/desk/bound.tmp', 'w') as output:
            json.dump(dict(position=positions.get('slot_3'), moving=stack.get_transition_running()), output)
        os.replace('/tmp/desk/bound.tmp', '/tmp/desk/bound.json')
        return True

    def key(controller, keyval, *args):
        if keyval == Gdk.KEY_F5:
            dest = 512
        elif keyval == Gdk.KEY_F7 and 'slot_3' in positions:
            dest = positions['slot_3']
        elif keyval == Gdk.KEY_F6:
            stack.set_visible_child_name('done')
            return True
        elif keyval == Gdk.KEY_F8:
            pair = Gtk.Box(spacing=12)
            for text in ('Left', 'Right'):
                pair.append(Gtk.Label(label=text, width_request=180))
            other = Gtk.ApplicationWindow(application=app, title=window.get_title(), child=pair)
            other.present()
            print('Minimum width of the pair:', pair.measure(Gtk.Orientation.HORIZONTAL, -1)[0], flush=True)
            return True
        else:
            return False
        view.scroll_to(dest, Gtk.ListScrollFlags.FOCUS | Gtk.ListScrollFlags.SELECT, None)
        return True

    factory = Gtk.SignalListItemFactory()
    for signal, callback in [('setup', setup), ('bind', bind), ('unbind', unbind)]:
        factory.connect(signal, callback)
    model = Gtk.StringList.new(['Repeated'] * 1024)
    view = Gtk.ListView(model=Gtk.SingleSelection(model=model), factory=factory)
    stack.add_named(Gtk.ScrolledWindow(child=view), 'rows')
    stack.add_named(Gtk.Label(label='Finished'), 'done')
    window.set_child(stack)
    keys = Gtk.EventControllerKey.new()
    keys.connect('key-pressed', key)
    window.add_controller(keys)
    window.present()
    GLib.timeout_add(40, report)


app = Gtk.Application(application_id='org.example.Repeated')
app.connect('activate', start)
app.run(None)
