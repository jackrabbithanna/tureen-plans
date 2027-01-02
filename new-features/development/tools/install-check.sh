#!/bin/sh
# Install Tureen into an empty folder and start each of its processes from there, as step 29 asks before each commit.
# usage: install-check.sh [TREE]     TREE: the source to install, this repository where it is left out, or a copy under /var/tmp
# An install over an older one proves nothing: Meson leaves files that are gone, and a forgotten import finds them.
# It runs in the Flatpak build folder, as run-tests.sh does: with no network, a session bus of its own and made-up folders, so that
# neither the person's Tureen nor its data is reached. Each start has a deadline. TUREEN_INSTALL_LIST: a file that gets the list of what was installed.
# It ends in INSTALL CHECK passed, or names what failed and keeps its logs. It proves that the processes start, and not what they do.
HERE=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$HERE/../../../.." && pwd); WORK=${TUREEN_WORK:-/var/tmp/tureen-work}
TREE=$(cd "${1:-$ROOT}" 2>/dev/null && pwd) || { echo "No folder $1"; exit 2; }
[ -f "$TREE/src/tureen.in" ] || { echo "$TREE is no source of Tureen's"; exit 2; }
W=$WORK/install-$$; mkdir -p "$W" && cd "$ROOT" || exit 2
timeout "${TUREEN_RUN_TIMEOUT:-420}" flatpak build --unshare=network --env=PYTHONPATH="$ROOT/_build/step19/deps" --filesystem="$WORK" --filesystem="$TREE" _flatpak sh -s -- "$TREE" "$W" <<'INNER'
TREE=$1; W=$2; P=$W/prefix
meson setup "$W/build" "$TREE" --prefix="$P" >"$W/setup.log" 2>&1 && meson install -C "$W/build" >"$W/install.log" 2>&1 || { echo "FAILED  the install"; tail -20 "$W/setup.log" "$W/install.log"; exit 1; }
mkdir -p "$W/home"
export HOME=$W/home XDG_DATA_HOME=$W/home/data XDG_CONFIG_HOME=$W/home/config XDG_CACHE_HOME=$W/home/cache XDG_STATE_HOME=$W/home/state PYTHONDONTWRITEBYTECODE=1
export XDG_RUNTIME_DIR=$(mktemp -d /tmp/run-XXXXXX) XDG_DATA_DIRS="$P/share:${XDG_DATA_DIRS:-/usr/local/share:/usr/share}" GSETTINGS_SCHEMA_DIR="$P/share/glib-2.0/schemas" GSETTINGS_BACKEND=memory
mkdir -p "$XDG_DATA_HOME" "$XDG_CONFIG_HOME" "$XDG_CACHE_HOME" "$XDG_STATE_HOME" "$XDG_RUNTIME_DIR/app/$FLATPAK_ID"
chmod 700 "$XDG_RUNTIME_DIR/app/$FLATPAK_ID"  # as a real Flatpak has it: the daemon takes no other
gtk4-broadwayd :91 >/dev/null 2>&1 & B=$!
sleep 1
export GDK_BACKEND=broadway BROADWAY_DISPLAY=:91
dbus-run-session -- python3 - "$P" "$W" <<'PY'
import json, os, select, signal, subprocess, sys, time

prefix, work = sys.argv[1:]
program, name = os.path.join(prefix, 'bin', 'tureen'), 'io.github.jackrabbithanna.Tureen'
path, failed = '/' + name.replace('.', '/'), []


def said(what, ok, text=''):
    print(('ok      ' if ok else 'FAILED  ') + what, flush=True)
    if not ok:
        failed.append(what)
        print('\n'.join('        ' + line for line in text.strip().split('\n')[-15:]), flush=True)


def run(what, *argv, given=None, holds=''):
    try:
        ran = subprocess.run(argv, input=given, capture_output=True, text=True, timeout=60)
    except subprocess.TimeoutExpired as late:
        return said(what, False, f'no end after 60 s\n{late.stderr or ""}')
    said(what, ran.returncode == 0 and holds in ran.stdout and 'Traceback' not in ran.stderr, f'exit {ran.returncode}\n{ran.stdout[-800:]}\n{ran.stderr[-2000:]}')


def bus(to, where, method, *arguments):
    return subprocess.run(['gdbus', 'call', '--session', '--timeout', '20', '--dest', to, '--object-path', where, '--method', method, *arguments],
                          capture_output=True, text=True, timeout=30)


def daemons():
    """The daemons of this install, by their exact command line: no other can have this folder in it."""
    for each in filter(str.isdigit, os.listdir('/proc')):
        try:
            with open(f'/proc/{each}/cmdline', 'rb') as file:
                words = file.read().decode(errors='replace').split('\0')
        except OSError:
            continue
        if program in words and 'daemon' in words:
            yield int(each)


run('the program says its version', program, '--version')
run('a command, and the daemon it starts', program, 'hosts', 'list', '--json')
said('the daemon is the one of this install', bool(list(daemons())), 'no process runs it')
hello = {'jsonrpc': '2.0', 'id': 1, 'method': 'initialize', 'params': {'protocolVersion': '2025-06-18', 'capabilities': {}, 'clientInfo': {'name': 'install-check', 'version': '1'}}}
bridge = subprocess.Popen([program, 'mcp'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
bridge.stdin.write(json.dumps(hello) + '\n')
bridge.stdin.flush()  # left open: it ends with its input, and answers nothing more
answer = bridge.stdout.readline() if select.select([bridge.stdout], [], [], 30)[0] else 'no answer in 30 s'
bridge.stdin.close()
try:
    bridge.wait(20)
except subprocess.TimeoutExpired:
    bridge.kill()
errors = bridge.stderr.read()
said('the bridge for MCP clients answers, and ends with its input', 'serverInfo' in answer and bridge.returncode == 0 and 'Traceback' not in errors, f'{answer[:800]}\n{errors}')
found = bus(name + '.SearchProvider', path + '/SearchProvider', 'org.gnome.Shell.SearchProvider2.GetInitialResultSet', "['something']")
said("the desktop's search, started by the bus", found.returncode == 0, found.stderr)
with open(os.path.join(work, 'window.log'), 'w+') as log:
    window = subprocess.Popen([program], stdout=log, stderr=log)
    until, shown = time.monotonic() + 40, False
    while time.monotonic() < until and window.poll() is None and not shown:
        time.sleep(1)
        shown = "'quit'" in bus(name, path, 'org.gtk.Actions.List').stdout
    time.sleep(6)  # what is made, drawn and read once the application is up: a fault there is a Traceback in the log
    there = window.poll() is None
    bus(name, path, 'org.gtk.Actions.Activate', 'quit', '[]', '{}')
    try:
        ended = window.wait(30) == 0
    except subprocess.TimeoutExpired:
        window.kill()
        ended = False
    log.seek(0)
    text = log.read()
said('the window starts, and its log has no fault', shown and there and 'Traceback' not in text, text or 'not on the bus in 40 s')
said('the window ends when asked', ended, text or 'still there after 30 s')
for each in list(daemons()):
    os.kill(each, signal.SIGTERM)
until = time.monotonic() + 20
while time.monotonic() < until and list(daemons()):
    time.sleep(0.5)
said('the daemon ends when asked', not list(daemons()), 'still there after 20 s')
sys.exit(1 if failed else 0)
PY
R=$?
kill $B
rm -rf "$XDG_RUNTIME_DIR"
(cd "$P" && find . -type f | sort) > "$W/installed.txt"
echo "$(wc -l < "$W/installed.txt") files installed"
exit $R
INNER
R=$?
[ -n "$TUREEN_INSTALL_LIST" ] && cp "$W/installed.txt" "$TUREEN_INSTALL_LIST" 2>/dev/null
if [ $R = 0 ]; then rm -rf "$W"; echo "INSTALL CHECK passed"; else rm -rf "$W/build" "$W/prefix"; echo "INSTALL CHECK FAILED ($R). Logs: $W"; fi
exit $R
