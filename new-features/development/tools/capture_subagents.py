"""A run's sub-agents captured to PNG (the stop after step 10's WP-262), as capture_agent.py captures the Agents tab: on
a Broadway display, at 1100x800, light style, English, in a temporary folder; calls no model. Five captures are
written to _build/stop-and-look/, each checked not to be blank:

- sub-a-timeline.png: the run of three agents written by hand (tests/subagent_log.py: b runs a recipe, a waits for
  an answer, c ended), drawn on the timeline the Agents tab and the Activity window share (`agent_view.AgentRows`,
  over the tests' memory engine, as tests/test_subagent_drawn.py draws it), from its top;
- sub-b-approval.png: the same timeline at a's approval card, which names the agent that asks;
- sub-c-tools.png: the real window over a real engine (`test_agent_view.AgentCase`), a new New Agent tab, the Tools
  expander open at the Sub-agents group, two saved recipes listed, one that cannot run (it needs a tool switched
  off) saying why;
- sub-d-activity.png: the Activity window's page of a command's run whose model (scripted) started two sub-agents
  that ended: the facts line with the count, the list of the run's sub-agents and the timeline;
- sub-e-preferences.png: Preferences' Tools page at "Agents at once".

Not in git. Run from the repository root (the sandbox cannot see /tmp; it can write to _build):

    D=$PWD/docs/new-features/development/tools
    flatpak build --share=network --filesystem=$D _flatpak sh -c 'meson compile -C _build >/dev/null
      gtk4-broadwayd :89 >/dev/null 2>&1 & B=$!; sleep 2
      GDK_BACKEND=broadway BROADWAY_DISPLAY=:89 TUREEN_REQUIRE_DISPLAY=1 PYTHONDONTWRITEBYTECODE=1 timeout 300 \\
        dbus-run-session -- python3 -W ignore::DeprecationWarning '"$D"'/capture_subagents.py "$PWD" \\
        "$PWD/_build/src/tureen.gresource"
      R=$?; kill $B; exit $R'
"""
import gettext
import json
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
os.environ['LANGUAGE'] = 'en'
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
Adw.StyleManager.get_default().set_color_scheme(Adw.ColorScheme.FORCE_LIGHT)

from gettext import gettext as _  # noqa: E402

import subagent_log  # noqa: E402
import test_agent_view as tav  # noqa: E402
from src.agent import presets  # noqa: E402
from src.agent.request import send_params as agent_params  # noqa: E402
from src.engine import records as rec  # noqa: E402
from src.widgets import agent_view, timeline as tl  # noqa: E402
from test_agent_subagents import spawn, wait  # noqa: E402
from test_chat_view import TureenWindow, answer, calls  # noqa: E402
from test_timeline import MemoryEngine, MemoryStore  # noqa: E402
from test_ui import pump_until  # noqa: E402

WAIT = tav.WAIT
REPORT = []
T, S = 't', 's'


def settle_paint(window, seconds=0.4):
    start = time.monotonic()
    pump_until(lambda: window.get_mapped() and time.monotonic() - start > seconds, timeout=WAIT)


def capture(window, name):
    """The window drawn to a texture and saved as PNG, as capture_agent.py does; then how many distinct pixel values
    a sample of it holds (8 or fewer: BLANK)."""
    settle_paint(window)
    window.allocate(window.get_width(), window.get_height(), -1, None)
    snapshot = Gtk.Snapshot()
    snapshot.render_background(window.get_style_context(), 0, 0, window.get_width(), window.get_height())
    window.snapshot_child(window.get_child(), snapshot)
    node = snapshot.to_node()
    path = OUTPUT / f'{name}.png'
    if node is None:
        REPORT.append((path, 0, 'BLANK (no render node)'))
        print(f'{path}: BLANK (no render node)', flush=True)
        return
    texture = window.get_renderer().render_texture(node, None)
    texture.save_to_png(str(path))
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


class Directory:
    """No host and no tool known: the rows say what the run's record holds."""

    def host(self, host_id):
        return None

    def tool(self, name):
        return None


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

    def test_1_the_scene_written_by_hand(self):
        run = subagent_log.run(T, S, recipe='Summarise')
        engine = MemoryEngine(MemoryStore({S: [run]}))
        engine.stop_subagent = lambda params: None
        engine.get_task = lambda params: {'id': params['id'], 'status': {'state': run['state']}}
        rows = agent_view.AgentRows(engine, Directory(), lambda work: work() or True)
        timeline = rows.make_timeline(vexpand=True)
        self.addCleanup(timeline.close)

        def changed(*_args):
            rows.runs_changed()
            timeline.relabel()
        timeline.connect('run-changed', changed)
        timeline.connect('loaded', changed)
        window = Adw.Window(title=_('Agents'), default_width=1100, default_height=800)
        view = Adw.ToolbarView(content=timeline)
        view.add_top_bar(Adw.HeaderBar())
        window.set_content(view)
        window.present()
        self.addCleanup(window.destroy)
        timeline.open(engine, S)
        pump_until(lambda: timeline.complete and timeline.rows(), timeout=WAIT)
        changed()
        first = timeline.rows()[0][0]
        timeline.show_row(first)
        settle_paint(window, 0.8)
        capture(window, 'sub-a-timeline')
        card = next(row_id for row_id, kind in timeline.rows() if kind == tl.INTERRUPT)
        timeline.show_row(card)
        pump_until(lambda: timeline.row_widget(card) is not None and timeline.row_widget(card).get_mapped(),
                   timeout=WAIT)
        settle_paint(window, 0.8)
        capture(window, 'sub-b-approval')

    def test_2_the_tools_of_a_new_agent_tab(self):
        engine = self.runtime.engine
        # The role orchestrator bound, which a recipe's sub-agent runs on: one of the two can run.
        engine.set_role({'name': 'orchestrator', 'hostId': self.storage.get_all_hosts()[0]['id'], 'model': 'test'})
        engine.put_recipe({'document': {'format': 1, 'name': 'Summarise', 'description': 'Sums up a text it is given.',
                                        'prompt': 'Sum up the text you are given.'}})
        engine.put_recipe({'document': {'format': 1, 'name': 'Fetch the page', 'description': 'Reads a web page.',
                                        'prompt': 'Fetch the page and say what it holds.',
                                        'tools': ['kit_network']}})
        window, _first = self.window()
        tab = self.opened(window.new_agent_tab())
        pump_until(lambda: not tab.tools_unread() and tab.switches.switches, timeout=WAIT)
        if 'kit_network' in tab.switches.switches:
            tab.switches.switches['kit_network'].set_active(False)
        tab.tools_expander.set_expanded(True)
        tab.agent_switches.group.set_expanded(True)
        pump_until(lambda: len(tab.agent_switches.recipe_switches) == 2, timeout=WAIT)
        scrolled = tab.tools_expander.get_child()
        # The list as tall as its most (the window is short beside the folders' words), scrolled to the group.
        scrolled.set_min_content_height(260)
        settle_paint(window, 0.6)
        adjustment = scrolled.get_vadjustment()
        # Laid out with the group open: the adjustment holds both lists.
        pump_until(lambda: tab.tools_list.get_height() and tab.agents_list.get_height() > 400
                   and adjustment.get_upper() >= tab.tools_list.get_height() + tab.agents_list.get_height(),
                   timeout=WAIT)
        # The group's list follows Tureen's tools' in their box, 12 pixels apart.
        adjustment.set_value(min(tab.tools_list.get_height() + 12,
                                 adjustment.get_upper() - adjustment.get_page_size()))
        print('tools scrolled to', adjustment.get_value(), 'of', adjustment.get_upper(), flush=True)
        settle_paint(window, 0.4)
        print('recipes listed:', {switch.get_title(): (switch.get_sensitive(), switch.get_subtitle())
                                  for switch in tab.agent_switches.recipe_switches.values()}, flush=True)
        capture(window, 'sub-c-tools')

    def test_3_the_activity_window(self):
        parent = iter([calls(spawn('Read the notes and list what is missing.', name='reader'),
                             spawn('Check the dates in the notes.', name='checker')),
                       calls(wait(seconds=30))])

        def chat(**kwargs):
            if 'spawn_agent' not in json.dumps(kwargs.get('tools') or [], default=str):
                return answer('The notes miss the June figures.')(**kwargs)  # a sub-agent: offered none of its tools
            return next(parent, answer('Both sub-agents are done: the June figures are missing.'))(**kwargs)
        self.chat.side_effect = chat
        host = self.storage.get_all_hosts()[0]
        task = self.runtime.engine.send(agent_params('Look over the notes.', rec.target(host['id'], 'test'),
                                                     tools=list(presets.AGENT_TOOLS)), 'cli')
        pump_until(lambda: self.runtime.engine.get_task({'id': task['id']})['status']['state'] in rec.TERMINAL,
                   timeout=WAIT)
        window, _first = self.window()
        activity = window.show_activity(task['contextId'])
        activity.set_default_size(1100, 800)
        self.addCleanup(lambda: (activity.page.close() if activity.page is not None else None, activity.close()))
        words = '2 sub-agents, 0 working'
        pump_until(lambda: activity.page is not None and words in activity.page.facts.get_text()
                   and activity.page.agents.get_visible(), timeout=WAIT)
        settle_paint(activity, 0.8)
        print('facts:', activity.page.facts.get_text(), flush=True)
        capture(activity, 'sub-d-activity')

    def test_4_preferences_agents_at_once(self):
        window, _first = self.window()
        dialog = window.show_preferences()
        pump_until(lambda: dialog.get_mapped() and dialog.loaded, timeout=WAIT)
        dialog.set_visible_page_name('tools')
        row = dialog.setting_rows['limits.agents_at_once'].row
        pump_until(lambda: row.get_mapped(), timeout=WAIT)
        row.grab_focus()
        settle_paint(window, 0.8)
        capture(window, 'sub-e-preferences')
        dialog.force_close()


if __name__ == '__main__':
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(Capture)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    print('\nCaptures:')
    for path, distinct, said in REPORT:
        print(f'  {path} ({distinct} distinct sampled values): {said}')
    _home.cleanup()
    sys.exit(not result.wasSuccessful())
