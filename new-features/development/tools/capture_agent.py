"""The Agents tab captured to PNG (the "Stop and look" after WP-104): the real window over a real engine in a temporary
folder, the host's chat scripted and the test kit's tools registered, as tests/test_agent_view.py makes it. A New
Conductor tab runs a task whose first turn calls a text-like tool, a decision-shaped and an image-shaped one, and whose
second calls a network tool that asks; five captures are written, each checked not to be blank. Needs a display
(Broadway); calls no model. Not in git.

Run from the repository root (the sandbox cannot see /tmp; it can write to _build):

    D=$PWD/docs/new-features/development/tools
    flatpak build --share=network --filesystem=$D _flatpak sh -c 'meson compile -C _build >/dev/null
      gtk4-broadwayd :89 >/dev/null 2>&1 & B=$!; sleep 2
      GDK_BACKEND=broadway BROADWAY_DISPLAY=:89 TUREEN_REQUIRE_DISPLAY=1 PYTHONDONTWRITEBYTECODE=1 timeout 300 \\
        dbus-run-session -- python3 -W ignore::DeprecationWarning '"$D"'/capture_agent.py "$PWD" "$PWD/_build/src/tureen.gresource"
      R=$?; kill $B; exit $R'
"""
import gettext
import os
from pathlib import Path
import sys
import tempfile
import time
import unittest

root = Path(sys.argv[1])
resource_path = Path(sys.argv[2]).resolve()
sys.path.insert(0, str(root))
sys.path.insert(0, str(root / 'tests'))
_home = tempfile.TemporaryDirectory(prefix='tureen-capture-')
for name in ('HOME', 'XDG_DATA_HOME', 'XDG_CONFIG_HOME', 'XDG_CACHE_HOME', 'XDG_STATE_HOME'):
    os.environ[name] = _home.name
os.environ['GSETTINGS_BACKEND'] = 'memory'
os.environ['GSETTINGS_SCHEMA_DIR'] = str(resource_path.parents[1] / 'data')
OUTPUT = root / '_build' / 'stop-and-look'
OUTPUT.mkdir(parents=True, exist_ok=True)
gettext.install('tureen')

import gi  # noqa: E402
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
from gi.repository import Adw, Gdk, Gio, Gtk  # noqa: E402

Gio.Resource.load(str(resource_path))._register()
Gtk.init()
Adw.init()
if Gdk.Display.get_default() is None:
    raise SystemExit('No display: run it on Broadway')

from gettext import gettext as _  # noqa: E402

import test_agent_view as tav  # noqa: E402
from src.engine import records as rec  # noqa: E402
from src.engine import reader as rd  # noqa: E402
from src.widgets import timeline as tl  # noqa: E402
from test_chat_view import TureenWindow, answer, calls  # noqa: E402
from test_ui import pump_until  # noqa: E402

WAIT = tav.WAIT
made = tav.made
REPORT = []


def settle_paint(window, seconds=0.4):
    start = time.monotonic()
    pump_until(lambda: window.get_mapped() and time.monotonic() - start > seconds, timeout=WAIT)


def capture(window, name):
    """The window drawn to a texture and saved as PNG, as tools/review_layout.py does; then how many distinct pixel
    values it holds."""
    settle_paint(window)
    window.allocate(window.get_width(), window.get_height(), -1, None)
    snapshot = Gtk.Snapshot()
    snapshot.render_background(window.get_style_context(), 0, 0, window.get_width(), window.get_height())
    window.snapshot_child(window.get_child(), snapshot)
    node = snapshot.to_node()
    path = OUTPUT / f'{name}.png'
    if node is None:
        REPORT.append((path, 0, 'BLANK (no render node)'))
        return
    texture = window.get_renderer().render_texture(node, None)
    texture.save_to_png(str(path))
    # The PNG is read back from the file (GdkPixbuf's loaders do not run in the sandbox, so Gdk's own).
    saved = Gdk.Texture.new_from_filename(str(path))
    downloader = Gdk.TextureDownloader.new(saved)
    downloader.set_format(Gdk.MemoryFormat.R8G8B8A8)
    data, _stride = downloader.download_bytes()
    data = data.get_data()
    distinct = len({data[i:i + 4] for i in range(0, len(data), 4 * 7)})
    size = f'{saved.get_width()}x{saved.get_height()}'
    verdict = 'BLANK' if distinct <= 8 else 'not blank'
    REPORT.append((path, distinct, f'{size}, {verdict}'))
    print(f'{path}: {size}, {distinct} distinct pixel values, {verdict}', flush=True)


class Capture(tav.AgentCase):
    def window(self):
        window = TureenWindow(context=self.runtime.window_context())
        self.windows.append(window)
        window.set_default_size(1100, 800)
        window.present()
        tab = window.tab_view.get_nth_page(0).get_child()
        self.tabs.append(tab)
        tav.test_ui.wait_for_model(tab)
        return window, tab

    def test_capture(self):
        window, _first = self.window()
        tab = self.conductor(window)
        renderers = tab.timeline.renderers
        renderers.update(kit_decide=renderers['decide'], kit_image=renderers['generate_image'],
                         kit_passages=renderers['search_collection'])
        self.use(tab, 'kit_read', 'kit_decide', 'kit_image', 'kit_network')
        tab.tools_expander.set_expanded(True)
        tab.chat_input.entry.restore_draft('Look into the lantern: read its notes, decide if it is ready, draw it, '
                                           'then fetch its page.')
        tab.draft.changed()
        print('section shown at (a):', window.section_stack.get_visible_child_name(), flush=True)
        capture(window, 'a-new-tab-tools-open')
        tab.tools_expander.set_expanded(False)

        questions = {'ready': {'type': 'noul', 'criteria': 'Is the lantern ready?'}}
        self.chat.side_effect = tav.script(
            calls(made('kit_read', key='lantern'), made('kit_decide', state='A brass lantern, cleaned.',
                                                       questions=questions),
                  made('kit_image', prompt='A brass lantern.')),
            calls(made('kit_network', url='https://example.org/lantern')),
            answer('The lantern is ready: its notes are read, it was judged ready and drawn, and its page fetched.'))
        self.click(tab.run_button)
        self.reach(tab, *rec.WAITING)
        self.status(tab, 'waiting')
        row = next(r for r in self.rows(tab, tl.INTERRUPT) if r.fields.get('state') == rd.OPEN)
        image = self.card(tab, 'kit_image')
        pump_until(lambda: any(p.get_paintable() is not None for p in tav.find(image.result, Gtk.Picture)),
                   timeout=WAIT)
        scrolled = tab.timeline.scrolled
        tab.timeline.show_row(self.rows(tab)[0].id)
        settle_paint(window, 0.8)
        capture(window, 'b-timeline-turns-and-results')

        tab.timeline.show_row(row.id)
        pump_until(lambda: tab.timeline.row_widget(row.id) is not None
                   and tab.timeline.row_widget(row.id).large.get_mapped(), timeout=WAIT)
        card = tab.timeline.row_widget(row.id).large
        allow = next(b for b in card.buttons if b.get_label() == _('Allow Once'))
        pump_until(lambda: allow.get_mapped() and allow.get_sensitive(), timeout=WAIT)
        capture(window, 'c-approval-card')

        self.press(card, _('Allow Once'))
        self.reach(tab, rec.COMPLETED)
        self.settled(tab)
        adjustment = scrolled.get_vadjustment()
        settle_paint(window)
        adjustment.set_value(adjustment.get_upper() - adjustment.get_page_size())
        capture(window, 'd-finished-run')

        session = tab.strategy.chat_id
        history = window.sections['agents'].history
        pump_until(lambda: session in history.chat_rows and not history.pending, timeout=WAIT)
        print('sidebar shown:', window.sections['agents'].split_view.get_show_sidebar(),
              'collapsed:', window.sections['agents'].split_view.get_collapsed(), flush=True)
        capture(window, 'e-agents-sidebar')
        print('The timeline\'s rows at the end (kind, text or name, state):', flush=True)
        for row_id, kind in tab.timeline.rows():
            row = next(each for each in tab.timeline.store if each.id == row_id)
            words = row.fields.get('text') or row.fields.get('name') or row.fields.get('stepName') or ''
            print(f'  {kind:10} {str(words)[:60]!r} {row.fields.get("state") or ""}', flush=True)


if __name__ == '__main__':
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(Capture)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    print('\nCaptures:')
    for path, distinct, said in REPORT:
        print(f'  {path} ({distinct} distinct sampled values): {said}')
    _home.cleanup()
    sys.exit(not result.wasSuccessful())
