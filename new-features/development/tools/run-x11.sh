#!/bin/sh
# Run part of Tureen's suite as CI's Flatpak jobs do: on a hidden X11 display of its own (Xvfb), where the fonts and sizes are others than on Broadway and a window's sizes are real.
# usage: run-x11.sh 'test_file*.py' ['name words']     (as run-tests.sh, without a display's number)
# For a window test that is new or was changed, and for one that CI alone finds red. TUREEN_RUN_TIMEOUT: seconds (900). Slowed by another run beside it, or by `nice`, it finds what looks too early.
# The desktop's own Wayland and X11 sockets are not given to it, so that no window can open there.
PAT=${1:?pattern}; NAMES=${2:-}
HERE=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$HERE/../../../.." && pwd); WORK=${TUREEN_WORK:-/var/tmp/tureen-work}
PAT=$(echo " $PAT" | sed 's# tests/# #g; s#^ ##')
cd "$ROOT" || exit 2
(cd tests && for each in $PAT; do [ -f "$each" ] || { echo "No file tests/$each: no test was run."; exit 1; }; done) || exit 2
W=$WORK/home-x$$; mkdir -p "$W"
timeout "${TUREEN_RUN_TIMEOUT:-900}" env -u WAYLAND_DISPLAY xvfb-run -a flatpak build --nosocket=wayland --nosocket=fallback-x11 --socket=x11 --share=network \
  --env=GDK_BACKEND=x11 --env=GSK_RENDERER=cairo --env=TUREEN_REQUIRE_DISPLAY=1 --env=PYTHONPATH="$ROOT/_build/step19/deps" --filesystem="$WORK" _flatpak sh -s -- "$PAT" "$W" "$NAMES" <<'INNER'
PAT=$1; W=$2; NAMES=$3
meson compile -C _build >/dev/null || { echo "BUILD FAILED"; exit 2; }
export HOME=$W XDG_DATA_HOME=$W/data XDG_CONFIG_HOME=$W/config XDG_CACHE_HOME=$W/cache XDG_STATE_HOME=$W/state PYTHONDONTWRITEBYTECODE=1
export XDG_RUNTIME_DIR=$(mktemp -d /tmp/run-XXXXXX)
mkdir -p "$XDG_DATA_HOME" "$XDG_CONFIG_HOME" "$XDG_CACHE_HOME" "$XDG_STATE_HOME"
[ -n "$NAMES" ] && export TUREEN_TEST_NAMES="$NAMES"
export TUREEN_TEST_PATTERN="$PAT"
dbus-run-session -- python3 tests/run.py "$PWD" "$PWD/_build/src/tureen.gresource"
R=$?
rm -rf "$XDG_RUNTIME_DIR"
echo "HOME-USED $HOME EXIT $R"
exit $R
INNER
R=$?
rm -rf "$W"
exit $R
