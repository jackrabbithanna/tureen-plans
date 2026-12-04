"""A command's agent run, waiting, noticed and answered in the window (step 4's "Stop and look again", after WP-112).

Three runs of `tureen run --ask-window` from the real launcher (`src/tureen.in` filled in as the build fills it, over
this tree's `src`), started as a script would start them: standard input from /dev/null, standard output and error to
files. The daemon the command starts is `tests/daemon_child.py --app --kit` (the application's kinds, the host's chat
scripted from `chat.json`, the kit's tools), reached through the launcher path the command names (`BIN/tureen`, a
small Python file that hands over to it): the only stand-in, since a real daemon would call a real model. Its
notices go to fake services on a private bus (`tests/notify_service.py`), never a desktop's. The window is the real
`TureenApplication` on that bus, started cold by the notice's Open as a portal sends it (`ActivateAction
open-session` over the bus), on a Broadway display; it attaches to the daemon over the socket as the shipped window
does.

1. Run 1: the command waits; the daemon's notice; Open starts the window, which opens the Activity window on the
   session; the list's row, the page's facts, the card; Allow Once; the command prints its answer, status 0.
2. Run 2: the command waits with the window attached; the window's own notice; `tureen tureen://session/ID` (the
   real launcher, a second instance handing the link to the first); the card answered by its refusing option.
3. Run 3: `approval.wait_seconds` 5; nobody answers; the command ends 3.
4. `tureen history list --activity` and `tureen history show` for each session.

Captures go to `_build/stop-and-look-2/` (drawn as `capture_agent.py` draws). Needs a display (Broadway); calls no
model; HOME and the XDG folders are temporary, set before anything is imported. Not in git.

Run from the repository root (the sandbox cannot see /tmp; it can write to _build and to this folder):

    D=$PWD/docs/new-features/development/tools
    flatpak build --filesystem=$D _flatpak sh -c 'meson compile -C _build >/dev/null
      export XDG_RUNTIME_DIR=$(mktemp -d /tmp/walk-run-XXXXXX)
      gtk4-broadwayd :95 >/dev/null 2>&1 & B=$!; sleep 2
      GDK_BACKEND=broadway BROADWAY_DISPLAY=:95 TUREEN_REQUIRE_DISPLAY=1 PYTHONDONTWRITEBYTECODE=1 timeout 300 \\
        dbus-run-session -- python3 -W ignore::DeprecationWarning '"$D"'/walk_command.py "$PWD" \\
        "$PWD/_build/src/tureen.gresource" > '"$D"'/walk_command.out
      R=$?; kill $B; rm -rf "$XDG_RUNTIME_DIR"; exit $R'
"""
import gettext
import json
import os
import subprocess
import sys
import tempfile
import time
import traceback
from pathlib import Path

root = Path(sys.argv[1])
resource_path = Path(sys.argv[2]).resolve()
sys.path[:0] = [str(root), str(root / 'tests')]
RUN = os.environ.get('XDG_RUNTIME_DIR', '')
if not RUN.startswith('/tmp/walk-run-'):
    raise SystemExit('Give XDG_RUNTIME_DIR a temporary folder of its own (see the docstring)')
base = tempfile.mkdtemp(prefix='tureen-walk-command-')
for name in ('HOME', 'XDG_DATA_HOME', 'XDG_CONFIG_HOME', 'XDG_CACHE_HOME', 'XDG_STATE_HOME'):
    folder = os.path.join(base, name.lower())
    os.makedirs(folder, 0o700)
    os.environ[name] = folder
os.environ.pop('FLATPAK_ID', None)
os.environ['GSETTINGS_BACKEND'] = 'memory'
os.environ['GSETTINGS_SCHEMA_DIR'] = str(resource_path.parents[1] / 'data')
os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
RUNTIME = os.path.join(RUN, 'tureen')
DATA = os.path.join(os.environ['XDG_DATA_HOME'], 'tureen')
os.makedirs(RUNTIME, 0o700)
os.makedirs(DATA, 0o700)
OUTPUT = root / '_build' / 'stop-and-look-2'
OUTPUT.mkdir(parents=True, exist_ok=True)
VERSION = '0.0-test'
gettext.install('tureen')

OUT = sys.stdout
sys.stdout = open(os.devnull, 'w')  # the application's own prints dropped; the story goes to OUT


def say(title):
    print(f'\n=== {title}', file=OUT, flush=True)


def show(label, value):
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, sort_keys=True)
    text = text.replace('\n', '\n        ')
    print(f'    {label}: {text}', file=OUT, flush=True)


import gi  # noqa: E402
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
from gi.repository import Gio, GLib  # noqa: E402

import notify_service  # noqa: E402

# The private bus first, and this process's session bus made it before GTK or GApplication reach any bus.
bus = notify_service.PrivateBus().start()
os.environ['DBUS_SESSION_BUS_ADDRESS'] = bus.address
fake = notify_service.FakeServices(bus.address, portal=True, classic=True).start()

from gi.repository import Adw, Gdk, Gtk  # noqa: E402
Gio.Resource.load(str(resource_path))._register()
Gtk.init()
Adw.init()
if Gdk.Display.get_default() is None:
    raise SystemExit('No display: run it on Broadway')

from gettext import gettext as _  # noqa: E402

from src.engine import reader as rd  # noqa: E402
from src.main import TureenApplication  # noqa: E402
from src.window import TureenWindow  # noqa: E402
from src.widgets import timeline as tl  # noqa: E402

DAEMON_CHILD = root / 'tests' / 'daemon_child.py'
APP_ID = notify_service.APP_ID
WAIT = 30.0

# The launcher, as meson fills `src/tureen.in`, over this tree's `src` (as test_daemon.py's launcher test makes it).
package = os.path.join(base, 'pkg')
os.makedirs(package)
os.symlink(root / 'src', os.path.join(package, 'tureen'))
os.symlink(resource_path, os.path.join(package, 'tureen.gresource'))
BINDIR = os.path.join(base, 'bin')
os.makedirs(BINDIR)
text = (root / 'src' / 'tureen.in').read_text()
for key, value in (('@PYTHON@', sys.executable), ('@VERSION@', VERSION), ('@pkgdatadir@', package),
                   ('@localedir@', os.path.join(package, 'locale')), ('@bindir@', BINDIR)):
    text = text.replace(key, value)
LAUNCH = os.path.join(package, 'launch')
Path(LAUNCH).write_text(text)
# What the launcher's path for `tureen daemon` runs: the scripted daemon, on the private bus, ending itself in time.
Path(BINDIR, 'tureen').write_text(
    'import os, sys\n'
    f'assert sys.argv[1:2] == ["daemon"], sys.argv\n'
    f'os.execv(sys.executable, [sys.executable, {str(DAEMON_CHILD)!r}, "--app", "--kit", "--bus", {bus.address!r},\n'
    f'         "--life", "300", "--version", {VERSION!r}, "--grace", "4", *sys.argv[2:]])\n')
DAEMON_COMMAND = [sys.executable, os.path.join(BINDIR, 'tureen'), 'daemon']
CHILD_ENV = dict(os.environ)

started: list = []  # every process this walk started (Popen), ended by its own PID at the end
REPORT: list = []


def pump_until(predicate, timeout=WAIT, what='a condition'):
    deadline = time.monotonic() + timeout
    context = GLib.MainContext.default()
    while time.monotonic() < deadline:
        while context.pending():
            context.iteration(False)
        if predicate() and not context.pending():
            return
        time.sleep(0.005)
    raise AssertionError(f'Timed out waiting for {what}')


def pump(seconds):
    end = time.monotonic() + seconds
    pump_until(lambda: time.monotonic() >= end, seconds + 5, 'time to pass')


def tureen(*argv, files=None):
    """The real launcher as a child: standard input /dev/null, its output to files. Returns the Popen."""
    stamp = len(started)
    out = open(os.path.join(base, f'out-{stamp}.txt'), 'w')
    err = open(os.path.join(base, f'err-{stamp}.txt'), 'w')
    process = subprocess.Popen([sys.executable, LAUNCH, *argv], stdin=subprocess.DEVNULL, stdout=out, stderr=err,
                               cwd=base, env=CHILD_ENV)
    process.files = (out.name, err.name)
    out.close()
    err.close()
    started.append(process)
    return process


def read(path):
    with open(path, encoding='utf-8', errors='replace') as file:
        return file.read()


def ended(process, timeout=WAIT):
    """(status, out, err) once it has ended; the main loop is pumped meanwhile."""
    pump_until(lambda: process.poll() is not None, timeout, f'{process.args[2:]} to end')
    return process.returncode, read(process.files[0]), read(process.files[1])


def show_output(label, status, out, err):
    show(f'{label} status', str(status))
    show(f'{label} stdout', repr(out))
    show(f'{label} stderr', repr(err))
    for line in err.splitlines():
        print(f'        | {line}', file=OUT, flush=True)


def script(*replies):
    """The host's next replies, a list of Ollama chunks each (`daemon_child.gated_chat` takes one a request)."""
    with open(os.path.join(DATA, 'chat.json'), 'w', encoding='utf-8') as file:
        json.dump(list(replies), file)


def calling(url):
    return [{'message': {'content': '', 'tool_calls': [{'function': {'name': 'kit_network',
                                                                     'arguments': {'url': url}}}]}, 'done': False},
            {'message': {'content': ''}, 'done': True, 'done_reason': 'stop', 'prompt_eval_count': 20,
             'eval_count': 5}]


def answering(words):
    return [{'message': {'content': words}, 'done': False},
            {'message': {'content': ''}, 'done': True, 'done_reason': 'stop', 'prompt_eval_count': 30,
             'eval_count': 8}]


def notices_since(mark):
    return fake.calls[mark:]


def show_notices(mark, label='notices on the bus'):
    calls = notices_since(mark)
    if not calls:
        show(label, 'none')
    for service, method, arguments in calls:
        show(f'{label}: {service}.{method}', [repr(each) if not isinstance(each, (str, int, dict, list)) else each
                                             for each in arguments])
    return calls


def waits_said(process):
    """Standard error says that it waits for the window."""
    return 'Waiting for an answer in Tureen' in read(process.files[1])


def capture(window, name):
    """As capture_agent.py: the window drawn to a texture, saved as PNG, read back, and counted for being blank."""
    start = time.monotonic()
    pump_until(lambda: window.get_mapped() and time.monotonic() - start > 0.5, what='the window to paint')
    window.allocate(window.get_width(), window.get_height(), -1, None)
    snapshot = Gtk.Snapshot()
    snapshot.render_background(window.get_style_context(), 0, 0, window.get_width(), window.get_height())
    window.snapshot_child(window.get_child(), snapshot)
    node = snapshot.to_node()
    path = OUTPUT / f'{name}.png'
    if node is None:
        REPORT.append(f'{path}: BLANK (no render node)')
        return
    texture = window.get_renderer().render_texture(node, None)
    texture.save_to_png(str(path))
    saved = Gdk.Texture.new_from_filename(str(path))
    downloader = Gdk.TextureDownloader.new(saved)
    downloader.set_format(Gdk.MemoryFormat.R8G8B8A8)
    data, _stride = downloader.download_bytes()
    data = data.get_data()
    distinct = len({data[i:i + 4] for i in range(0, len(data), 4 * 7)})
    verdict = 'BLANK' if distinct <= 8 else 'not blank'
    REPORT.append(f'{path}: {saved.get_width()}x{saved.get_height()}, {distinct} distinct sampled values, {verdict}')
    show('captured', REPORT[-1])
    assert verdict != 'BLANK', REPORT[-1]


def labels_of(widget):
    found = []

    def walk(node):
        if isinstance(node, Gtk.Label) and node.get_visible() and node.get_text().strip():
            found.append(node.get_text())
        child = node.get_first_child()
        while child:
            walk(child)
            child = child.get_next_sibling()
    walk(widget)
    return found


def open_question(page):
    def find():
        return next((row for row in page.timeline.store if row.kind == tl.INTERRUPT
                     and row.fields.get('state') == rd.OPEN), None)
    pump_until(lambda: find() is not None, what='the open question on the page')
    row = find()
    page.timeline.show_row(row.id)
    pump_until(lambda: page.timeline.row_widget(row.id) is not None
               and page.timeline.row_widget(row.id).large.get_mapped(), what='the card drawn')
    return row, page.timeline.row_widget(row.id).large


def show_card(card):
    show('card heading', card.kind.get_text())
    show('card title', card.title.get_text())
    show('card state', card.state.get_text())
    show('card message', card.message.get_text() if card.message.get_visible() else '(hidden)')
    show('card facts', card.facts.get_text() if card.facts.get_visible() else '(hidden)')
    show('card arguments', labels_of(card.arguments) if card.arguments.get_visible() else '(hidden)')
    show('card expires', card.expires.get_text() if card.expires.get_visible() else '(hidden)')
    show('card buttons', [f'{b.get_label()}{"" if b.get_sensitive() else " (insensitive)"}' for b in card.buttons])
    show('card option ids', card._ids)
    show('card answered', card.answered.get_text() if card.answered.get_visible() else '(hidden)')


def show_row(activity, session):
    row = activity.row(session)
    if row is None:
        show('activity row', 'NONE')
        return None
    show('activity row title', row.get_title())
    show('activity row subtitle', row.get_subtitle())
    show('activity row state', f'{row.state.get_text()!r} (css {row.state.get_css_classes()}, waits {row.waits})')
    return row


def show_list(activity):
    show('activity list', [f'{r.get_title()!r} | {r.get_subtitle()} | {r.state.get_text()}' for r in activity.shown])
    show('activity foot', activity.retention.get_text() if activity.retention.get_visible() else '(hidden)')
    show('activity stack', activity.stack.get_visible_child_name())


def show_timeline(page):
    print('    the timeline\'s rows (kind, words, state):', file=OUT, flush=True)
    for row_id, kind in page.timeline.rows():
        row = next(each for each in page.timeline.store if each.id == row_id)
        words = row.fields.get('text') or row.fields.get('name') or row.fields.get('stepName') \
            or row.fields.get('message') or ''
        print(f'      {kind:10} {str(words)[:70]!r} {row.fields.get("state") or ""}', file=OUT, flush=True)
    show('the page\'s labels', labels_of(page.timeline)[:40])


def press(card, label=None, option=None):
    if option is not None:
        label = card.buttons[card._ids.index(option)].get_label()
    button = next(b for b in card.buttons if b.get_label() == label)
    pump_until(lambda: button.get_mapped() and button.get_sensitive(), what=f'{label} to be pressable')
    show('pressed', label)
    button.emit('clicked')


def page_on(activity, session):
    pump_until(lambda: activity.page is not None and activity.page.session_id == session
               and activity.navigation.get_visible_page() is activity.page and activity.page.timeline.complete
               and activity.page.session is not None, what='the session page')
    return activity.page


def listed(activity):
    pump_until(lambda: not activity._reading and not activity._again, what='the list read')


SAID: list = []
_say = TureenWindow.say


def _said(window, words):
    SAID.append(words)  # every toast the main window says, recorded and still shown
    return _say(window, words)


TureenWindow.say = _said


def walk():
    app = TureenApplication(VERSION, runtime=RUNTIME, data=DATA, command=DAEMON_COMMAND)
    assert app.register(None), 'the application did not register on the private bus'
    assert app.get_dbus_connection() is not None and not app.get_is_remote()
    show('application', f'{app.get_application_id()} registered on the private bus, primary')

    say('1. tureen run --ask-window, from a script; no daemon and no window yet')
    script(calling('https://example.org/first'), answering('Fetched the first page: it says hello.'))
    mark = len(fake.calls)
    first = tureen('run', '--model', 'test', '--tools', 'kit_network', '--ask-window',
                   'Fetch https://example.org/first and say what it says.')
    began = time.monotonic()
    pump_until(lambda: waits_said(first) or first.poll() is not None, what='the command to wait')
    show('waited after', f'{time.monotonic() - began:.1f} s')
    assert first.poll() is None, read(first.files[1])
    show('stderr so far', repr(read(first.files[1])))
    calls = fake.wait_for(lambda calls: len(calls) > mark)
    pump(0.5)
    calls = show_notices(mark, 'the daemon\'s notice')
    added = [args for service, method, args in calls if method in ('AddNotification', 'Notify')]
    assert added, 'no notice'
    session = added[0][1]['default-action-target'] if calls[0][0] == 'portal' else None
    show('session (from the notice\'s target)', session)
    assert session

    say('1b. the notice\'s Open, as a portal sends it: ActivateAction open-session on the application over the bus')
    other = Gio.DBusConnection.new_for_address_sync(
        bus.address, Gio.DBusConnectionFlags.AUTHENTICATION_CLIENT | Gio.DBusConnectionFlags.MESSAGE_BUS_CONNECTION,
        None, None)
    replied: list = []
    other.call(APP_ID, '/' + APP_ID.replace('.', '/'), 'org.freedesktop.Application', 'ActivateAction',
               GLib.Variant('(sava{sv})', ('open-session', [GLib.Variant('s', session)], {})), None,
               Gio.DBusCallFlags.NONE, 5000, None, lambda source, result: replied.append(source.call_finish(result)))
    mark = len(fake.calls)
    began = time.monotonic()
    pump_until(lambda: app.main_window() is not None, what='the main window (cold start)')
    window = app.main_window()
    show('main window after', f'{time.monotonic() - began:.1f} s')
    pump_until(lambda: window.activity is not None, what='the Activity window')
    activity = window.activity
    page = page_on(activity, session)
    show('opened after', f'{time.monotonic() - began:.1f} s')
    activity.set_default_size(1000, 760)
    show('windows', [type(w).__name__ + (' (active)' if w.is_active() else '') for w in app.get_windows()])
    show('main window tabs', [getattr(t, 'mode', '?') for t in window.tabs()])
    show('toasts said by the main window', SAID or 'none')
    listed(activity)
    show('page title', page.get_title())
    show('page facts', page.facts.get_text())
    row, card = open_question(page)
    show_card(card)
    assert card.title.get_text() == 'Fetch'
    assert _('waiting for an answer') in page.facts.get_text(), page.facts.get_text()
    show('in view (notices)', window.notices.in_view(session))
    pump(1.0)
    show_notices(mark, 'notices since the window opened')
    capture(activity, 'b-run1-session-page-card')
    # The list, then the page again.
    activity.navigation.pop()
    pump_until(lambda: activity.page is None, what='the list')
    listed(activity)
    show_list(activity)
    arow = show_row(activity, session)
    assert arow is not None and arow.waits
    capture(activity, 'a-run1-list-waiting-row')
    activity.rows.emit('row-activated', arow)
    page = page_on(activity, session)
    row, card = open_question(page)

    say('1c. Allow Once on the card')
    mark = len(fake.calls)
    press(card, _('Allow Once'))
    status, out, err = ended(first)
    show_output('command', status, out, err)
    assert status == 0, (status, err)
    assert 'Fetched the first page' in out
    pump_until(lambda: _('completed') in page.facts.get_text(), what='the facts to say completed')
    pump_until(lambda: activity.row(session) is not None and not activity.row(session).waits, what='the row')
    pump(0.5)
    show('page facts after', page.facts.get_text())
    show_card(card)
    show_timeline(page)
    show_notices(mark, 'notices after the answer')
    capture(activity, 'c-run1-after-allow')
    show_row(activity, session)

    say('2. a second run, the window attached; its notice; the real launcher opens the link')
    script(calling('https://example.org/second'), answering('I could not fetch the second page: it was refused.'))
    mark = len(fake.calls)
    second = tureen('run', '--model', 'test', '--tools', 'kit_network', '--ask-window',
                    'Fetch https://example.org/second.')
    pump_until(lambda: waits_said(second) or second.poll() is not None, what='the second command to wait')
    assert second.poll() is None, read(second.files[1])
    pump(2.0)
    show('in the list while it waits', 'the list:')
    listed(activity)
    show_list(activity)
    calls = show_notices(mark, 'notices while it waits')
    session2 = next((s.session_id for s in activity.shown if s.session_id != session), None)
    show('second session', session2)
    assert session2
    link = f'tureen://session/{session2}'
    opener = tureen(link)
    status, out, err = ended(opener)
    show_output(f'tureen {link}', status, out, err)
    assert status == 0
    page = page_on(activity, session2)
    show('page title', page.get_title())
    show('page facts', page.facts.get_text())
    row, card = open_question(page)
    show_card(card)
    capture(activity, 'd-run2-session-page-card')
    refuse = next(option['optionId'] for option in row.fields.get('options') or []
                  if str(option.get('kind') or '').startswith('reject'))
    show('the refusing option', refuse)
    mark = len(fake.calls)
    press(card, option=refuse)
    status, out, err = ended(second)
    show_output('command', status, out, err)
    assert status == 0, (status, err)
    pump_until(lambda: _('completed') in page.facts.get_text(), what='the facts to say completed')
    pump(0.5)
    show('page facts after', page.facts.get_text())
    show_card(card)
    show_timeline(page)
    show_notices(mark, 'notices after the answer')
    show('toasts said by the main window', SAID or 'none')
    capture(activity, 'e-run2-after-no')

    say('3. approval.wait_seconds 5; a third run nobody answers')
    window.context.engine.connection.call('test/setting', {'key': 'approval.wait_seconds', 'value': 5}, 10)
    script(calling('https://example.org/third'), answering('The third page was not fetched.'))
    mark = len(fake.calls)
    third = tureen('run', '--model', 'test', '--tools', 'kit_network', '--ask-window',
                   'Fetch https://example.org/third.')
    pump_until(lambda: waits_said(third) or third.poll() is not None, what='the third command to wait')
    began = time.monotonic()
    pump(1.0)
    listed(activity)
    show_list(activity)
    session3 = next((s.session_id for s in activity.shown if s.session_id not in (session, session2)), None)
    show('third session', session3)
    status, out, err = ended(third, 40)
    show('ended after waiting', f'{time.monotonic() - began:.1f} s')
    show_output('command', status, out, err)
    assert status == 3, (status, err)
    pump(1.0)
    show_notices(mark, 'notices of the third run')
    listed(activity)
    show_list(activity)
    if session3:
        activity.open_session(session3)
        page = page_on(activity, session3)
        pump(0.5)
        show('page facts', page.facts.get_text())
        show_timeline(page)
        capture(activity, 'f-run3-unanswered')

    say('4. tureen history')
    for argv in (('history', 'list'), ('history', 'list', '--activity'),
                 *[('history', 'show', each) for each in (session, session2, session3) if each]):
        status, out, err = ended(tureen(*argv))
        print(f'\n    $ tureen {" ".join(argv)}', file=OUT, flush=True)
        show_output('', status, out, err)
        for line in out.splitlines():
            print(f'        > {line}', file=OUT, flush=True)
        assert status == 0, (argv, status, err)

    say('5. closing the windows')
    activity.close()
    window.request_shutdown()
    pump_until(lambda: not [w for w in app.get_windows() if w.get_visible()], 15, 'the windows to close')
    show('windows left', [type(w).__name__ for w in app.get_windows()])
    for each in app.get_windows():
        each.destroy()
    pump(0.5)
    other.close_sync(None)


def daemons():
    """The processes this walk's folders name (the daemon it started through the launcher's path)."""
    found = []
    for name in os.listdir('/proc'):
        if name.isdigit() and int(name) != os.getpid():
            try:
                line = Path(f'/proc/{name}/cmdline').read_bytes().replace(b'\0', b' ').decode(errors='replace')
            except OSError:
                continue
            if base in line:
                found.append((int(name), line))
    return found


if __name__ == '__main__':
    failed = False
    try:
        walk()
    except BaseException:
        failed = True
        print('\nFAILED\n' + traceback.format_exc(), file=OUT, flush=True)
    finally:
        for process in started:
            if process.poll() is None:
                process.kill()  # this walk's own child, by its process id
                process.wait(10)
        end = time.monotonic() + 20
        while daemons() and time.monotonic() < end:
            time.sleep(0.2)
        for pid, line in daemons():
            if 'daemon_child.py' in line and base in line:
                os.kill(pid, 9)  # the daemon this walk started, by its own process id
                print(f'killed the daemon {pid}, which had not ended', file=OUT, flush=True)
        time.sleep(0.3)
        fake.stop()
        bus.stop()
        print('\nCaptures:\n  ' + '\n  '.join(REPORT), file=OUT, flush=True)
        print('processes left:', daemons(), file=OUT, flush=True)
        print('FAILED' if failed else 'OK', file=OUT, flush=True)
    sys.exit(1 if failed else 0)
