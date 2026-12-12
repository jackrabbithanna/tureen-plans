#!/usr/bin/env python3
"""WP-211's trial of the Global Shortcuts portal (step 8). Not part of Tureen; run by the user, once, by hand.

It asks the desktop's portal for ONE global shortcut, prints what the desktop answered, and, if the shortcut was
given, waits for it to be pressed once. It talks to the desktop's own session bus and to nothing else: no file is
written, no setting is changed by this script, no network is used. If you confirm the desktop's dialog, the desktop
itself remembers the shortcut for the application id used (see README.md for how to remove it).

    python3 trial.py                 # native: registers as Tureen's id with the portal's host registry first
    python3 trial.py --no-register   # native: as whatever the portal takes this process for
    python3 trial.py --again         # a second run: what did the desktop remember from the first?
    (inside the Flatpak the sandbox's own id is used and nothing is registered)

Every wait has a deadline (`--wait-dialog`, `--wait-key`); Ctrl+C ends it at any time. Copy everything it prints back
to the lead: the last line, `RESULT: ...`, is the trial's outcome.
"""
import argparse
import os
import sys
import time

import gi

from gi.repository import Gio, GLib

PORTAL = 'org.freedesktop.portal.Desktop'
PATH = '/org/freedesktop/portal/desktop'
SHORTCUTS = 'org.freedesktop.portal.GlobalShortcuts'
REQUEST = 'org.freedesktop.portal.Request'
SESSION = 'org.freedesktop.portal.Session'
REGISTRY = 'org.freedesktop.host.portal.Registry'
APP_ID = 'io.github.jackrabbithanna.Tureen'
SHORTCUT = 'quick-ask'
CALL_MS = 10_000
START = time.monotonic()


def say(words=''):
    print(f'[{time.monotonic() - START:6.1f}s] {words}', flush=True)


def call(bus, path, interface, method, params=None, reply=None):
    """One method call on the portal, for at most `CALL_MS`; (value, None) or (None, the error's words)."""
    try:
        found = bus.call_sync(PORTAL, path, interface, method, params,
                              GLib.VariantType.new(reply) if reply else None,
                              Gio.DBusCallFlags.NONE, CALL_MS, None)
        return (found.unpack() if found is not None else ()), None
    except GLib.Error as error:
        return None, f'{Gio.DBusError.get_remote_error(error) or "error"}: {error.message}'


def asked(bus, token, make, seconds):
    """A portal request: `make()` calls the method, whose answer comes as the request's `Response` signal. Returns
    (code, results), or the words of why there is none. Waits `seconds` at most."""
    sender = bus.get_unique_name()[1:].replace('.', '_')
    expected = f'{PATH}/request/{sender}/{token}'
    loop, got = GLib.MainLoop(), {}

    def response(_bus, _sender, _path, _interface, _signal, params):
        got['code'], got['results'] = params.unpack()
        loop.quit()

    def watch(path):
        return bus.signal_subscribe(PORTAL, REQUEST, 'Response', path, None, Gio.DBusSignalFlags.NONE, response)
    watching = [watch(expected)]
    handle, error = make()
    if error is not None:
        for each in watching:
            bus.signal_unsubscribe(each)
        return error
    if handle[0] != expected:
        watching.append(watch(handle[0]))
    timed_out = []
    timer = GLib.timeout_add_seconds(seconds, lambda: timed_out.append(True) or loop.quit() or False)
    interrupted = False
    try:
        loop.run()
    except KeyboardInterrupt:
        interrupted = True
    for each in watching:
        bus.signal_unsubscribe(each)
    if not timed_out:
        GLib.source_remove(timer)
    if 'code' in got:
        return got['code'], got['results']
    return 'interrupted with Ctrl+C' if interrupted else f'no answer within {seconds} seconds'


def waited_for_key(bus, seconds, words):
    """Say `words`, then wait `seconds` at most for the portal's `Activated`; the shortcuts' ids that arrived."""
    loop, pressed = GLib.MainLoop(), []

    def activated(_bus, _sender, _path, _interface, signal, params):
        values = params.unpack()
        say(f'   {signal}: shortcut {values[1]!r}, timestamp {values[2]}, options {values[3]}')
        if signal == 'Activated':
            pressed.append(values[1])
            GLib.timeout_add(700, lambda: loop.quit() or False)  # a moment more, for Deactivated
    watching = [bus.signal_subscribe(PORTAL, SHORTCUTS, name, PATH, None, Gio.DBusSignalFlags.NONE, activated)
                for name in ('Activated', 'Deactivated', 'ShortcutsChanged')]
    say(words)
    timer = GLib.timeout_add_seconds(seconds, lambda: loop.quit() or True)
    try:
        loop.run()
    except KeyboardInterrupt:
        say('   interrupted with Ctrl+C')
    GLib.source_remove(timer)
    for each in watching:
        bus.signal_unsubscribe(each)
    return pressed


def main():
    parser = argparse.ArgumentParser(description='WP-211: try the Global Shortcuts portal once.')
    parser.add_argument('--app-id', default=APP_ID, help='the id to register with the host registry (native only)')
    parser.add_argument('--no-register', action='store_true', help='do not register an id first')
    parser.add_argument('--trigger', default='CTRL+ALT+q', help='the key to propose (the desktop may let you change it)')
    parser.add_argument('--wait-dialog', type=int, default=180, help='seconds to wait for the desktop\'s dialog')
    parser.add_argument('--wait-key', type=int, default=60, help='seconds to wait for the key to be pressed')
    parser.add_argument('--again', action='store_true',
                        help='a second run: before asking again, list what a new session already has and wait for '
                             'the key, to see what the desktop remembered from the first run')
    options = parser.parse_args()

    in_flatpak = os.path.exists('/.flatpak-info')
    say(f'WP-211 trial. Python {sys.version.split()[0]}, PyGObject {gi.__version__}, '
        f'{"inside a Flatpak" if in_flatpak else "native"}; desktop: {os.environ.get("XDG_CURRENT_DESKTOP", "?")}; '
        f'session type: {os.environ.get("XDG_SESSION_TYPE", "?")}')
    try:
        with open(f'/proc/{os.getpid()}/cgroup', encoding='utf-8') as stream:
            say(f'This process\'s group: {stream.read().strip().splitlines()[-1][-110:]}')
    except OSError as error:
        say(f'This process\'s group could not be read: {error}')
    bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)

    # 1. The host registry, before any other portal call: it must be the first thing this connection asks.
    registered = None
    if in_flatpak:
        say('1. In the Flatpak: the sandbox\'s own id is used; nothing is registered.')
    elif options.no_register:
        say('1. Not registering an id (--no-register).')
    else:
        _done, error = call(bus, PATH, REGISTRY, 'Register',
                            GLib.Variant('(sa{sv})', (options.app_id, {})))
        registered = error is None
        say(f'1. Host registry, Register({options.app_id!r}): {"accepted" if registered else "REFUSED: " + error}')

    # 2. What the portal says it has.
    version, error = call(bus, PATH, 'org.freedesktop.DBus.Properties', 'Get',
                          GLib.Variant('(ss)', (SHORTCUTS, 'version')), '(v)')
    say(f'2. GlobalShortcuts version: {version[0] if error is None else "NOT READ: " + error}')
    xml, error = call(bus, PATH, 'org.freedesktop.DBus.Introspectable', 'Introspect', None, '(s)')
    if error is None:
        say(f'   The portal object lists GlobalShortcuts: {SHORTCUTS in xml[0]}; '
            f'ConfigureShortcuts: {"ConfigureShortcuts" in xml[0]}; host registry: {REGISTRY in xml[0]}')
    else:
        say(f'   The portal object could not be introspected: {error}')

    # 3. A session.
    token = f'tureen_wp211_{os.getpid()}'
    answer = asked(bus, token + '_s', lambda: call(
        bus, PATH, SHORTCUTS, 'CreateSession',
        GLib.Variant('(a{sv})', ({'handle_token': GLib.Variant('s', token + '_s'),
                                  'session_handle_token': GLib.Variant('s', token)},)), '(o)'), 30)
    if isinstance(answer, str) or answer[0] != 0:
        say(f'3. CreateSession: REFUSED or failed: {answer}')
        say('RESULT: no session; the portal did not take this caller. Nothing was bound.')
        return 2
    session = answer[1].get('session_handle')
    say(f'3. CreateSession: accepted; session {session}')

    result, code = 'nothing', 1
    try:
        if options.again:
            # What a new session has before anything is asked: did the desktop remember the first run's shortcut?
            listed = asked(bus, token + '_p', lambda: call(
                bus, PATH, SHORTCUTS, 'ListShortcuts',
                GLib.Variant('(oa{sv})', (session, {'handle_token': GLib.Variant('s', token + '_p')})), '(o)'), 15)
            say(f'3a. ListShortcuts in the new session, before BindShortcuts: {listed}')
            early = waited_for_key(bus, 20, '3b. PRESS THE KEY YOU SET IN THE FIRST RUN NOW (before anything is asked '
                                            'again), with another window focused. Waiting up to 20 s.')
            say(f'3b. Before BindShortcuts the key {"ARRIVED" if early else "did NOT arrive"}.')
            say('    Next, BindShortcuts is asked again: NOTE WHETHER THE DIALOG APPEARS AGAIN or the answer comes '
                'at once.')
        # 4. One shortcut. The desktop shows its dialog now; this waits for your answer to it.
        say(f'4. BindShortcuts: asking for one shortcut, {SHORTCUT!r}, proposing {options.trigger}. '
            f'LOOK FOR A DIALOG from the desktop now (up to {options.wait_dialog} s). Note what it shows.')
        shortcuts = [(SHORTCUT, {'description': GLib.Variant('s', 'Open quick ask (WP-211 trial)'),
                                 'preferred_trigger': GLib.Variant('s', options.trigger)})]
        answer = asked(bus, token + '_b', lambda: call(
            bus, PATH, SHORTCUTS, 'BindShortcuts',
            GLib.Variant('(oa(sa{sv})sa{sv})', (session, shortcuts, '',
                                                 {'handle_token': GLib.Variant('s', token + '_b')})), '(o)'),
            options.wait_dialog)
        if isinstance(answer, str):
            say(f'   BindShortcuts: {answer}')
            result = f'BindShortcuts gave no result ({answer}). Nothing was bound.'
            return 2
        outcome = {0: 'accepted', 1: 'cancelled by you (or dismissed)', 2: 'ended another way'}.get(answer[0], '?')
        say(f'   BindShortcuts answered {answer[0]} ({outcome}); results: {answer[1]}')
        bound = [(name, facts.get('trigger_description', '')) for name, facts in answer[1].get('shortcuts', [])]
        if answer[0] != 0 or not bound:
            result = f'BindShortcuts {outcome}; shortcuts bound: {bound}. No key to wait for.'
            return 1

        listed = asked(bus, token + '_l', lambda: call(
            bus, PATH, SHORTCUTS, 'ListShortcuts',
            GLib.Variant('(oa{sv})', (session, {'handle_token': GLib.Variant('s', token + '_l')})), '(o)'), 15)
        say(f'5. ListShortcuts: {listed}')

        # 6. The key.
        pressed = waited_for_key(bus, options.wait_key,
                                 f'6. PRESS THE SHORTCUT NOW ({bound[0][1] or options.trigger}), with another window '
                                 f'focused. Waiting up to {options.wait_key} s.')
        if pressed:
            result, code = f'BOUND AND THE KEY ARRIVED ({bound[0][1]}). The portal works for this caller.', 0
        else:
            result = f'bound as {bound[0][1]!r}, but NO KEY ARRIVED within {options.wait_key} s.'
    finally:
        _done, error = call(bus, session, SESSION, 'Close')
        say(f'7. Session closed: {"yes" if error is None else "no: " + error}')
        say(f'RESULT: {result} (registered: {registered}, flatpak: {in_flatpak})')
    return code


if __name__ == '__main__':
    sys.exit(main())
