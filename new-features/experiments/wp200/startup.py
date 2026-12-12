"""WP-200: what the small process's start is made of, as whole processes: spawn to exit of `python3` running each
step in turn, n=10 after one kept apart, and `-X importtime` of the provider's imports. Run in either place:

    flatpak build _flatpak python3 -B docs/new-features/experiments/wp200/startup.py sandbox
    python3 -B docs/new-features/experiments/wp200/startup.py native

Writes `raw/startup-<where>.json` and `raw/importtime-<where>.txt`. No bus is touched: the steps import Gio but
connect to nothing: their environment names no display, a runtime folder of their own and a bus address
that does not exist (see `main`)."""
import json
import os
import select
import statistics
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
STEPS = {
    'pass': 'pass',
    'import sqlite3': 'import sqlite3',
    'import gi': 'import gi',
    'gi + Gio, GLib': 'import gi; from gi.repository import Gio, GLib',
    'gi + Gio, GLib + sqlite3 + json': 'import gi; from gi.repository import Gio, GLib; import sqlite3, json',
    'gi + Gtk 4 + Adw (for scale)': "import gi; gi.require_version('Gtk','4.0'); gi.require_version('Adw','1'); "
                                    'from gi.repository import Gtk, Adw',
}
N = 10


def main(where):
    # No bus, no display, no portal: the steps start with an environment that names none, a runtime folder of
    # their own (so GLib's fallback `$XDG_RUNTIME_DIR/bus` finds nothing) and an address that cannot connect.
    scratch = os.path.join(ROOT, '_build', 'wp200', 'startup-env')
    os.makedirs(scratch, 0o700, exist_ok=True)
    env = {'PATH': os.environ.get('PATH', '/usr/bin:/bin'), 'LANG': os.environ.get('LANG', 'C.UTF-8'),
           'HOME': scratch, 'XDG_RUNTIME_DIR': scratch, 'XDG_CACHE_HOME': scratch, 'XDG_CONFIG_HOME': scratch,
           'XDG_DATA_HOME': scratch, 'DBUS_SESSION_BUS_ADDRESS': 'unix:path=' + os.path.join(scratch, 'none'),
           'GSETTINGS_BACKEND': 'memory', 'GDK_BACKEND': 'broadway', 'BROADWAY_DISPLAY': ':99',
           'GDK_DEBUG': 'no-portals', 'ADW_DISABLE_PORTAL': '1', 'PYTHONNOUSERSITE': '1'}
    results = {'where': where, 'python': sys.version, 'steps': {}}
    for name, code in STEPS.items():
        if 'Gtk' in name and where == 'native':
            continue  # on the host only the small process's steps: GTK is the sandbox's matter here
        times = []
        for index in range(N + 1):
            # Spawn to exit seen on the process's pidfd (subprocess's own wait with a timeout polls in steps of
            # up to 50 ms, which a first version of this script measured instead).
            began = time.monotonic()
            process = subprocess.Popen([sys.executable, '-c', code], env=env, stdin=subprocess.DEVNULL,
                                       stdout=subprocess.DEVNULL)
            fd = os.pidfd_open(process.pid)
            try:
                ready, _, _ = select.select([fd], [], [], 60)
            finally:
                os.close(fd)
            ended = time.monotonic()
            if not ready:
                process.kill()  # our own child, by its own PID
            assert process.wait(10) == 0, name
            times.append(round((ended - began) * 1000, 1))
        rest = times[1:]
        results['steps'][name] = {'first': times[0], 'median': statistics.median(rest), 'min': min(rest),
                                  'max': max(rest)}
        print(where, name, results['steps'][name], flush=True)
    made = subprocess.run([sys.executable, '-X', 'importtime', '-c', STEPS['gi + Gio, GLib + sqlite3 + json']],
                          env=env, timeout=60, capture_output=True, text=True, check=True)
    with open(os.path.join(HERE, 'raw', f'importtime-{where}.txt'), 'w') as file:
        file.write(made.stderr)
    with open(os.path.join(HERE, 'raw', f'startup-{where}.json'), 'w') as file:
        json.dump(results, file, indent=1)
    import shutil
    shutil.rmtree(scratch, ignore_errors=True)


if __name__ == '__main__':
    main(sys.argv[1])
