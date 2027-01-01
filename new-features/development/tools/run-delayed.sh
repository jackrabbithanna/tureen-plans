#!/bin/sh
# Run part of Tureen's suite headless, inside the Flatpak build folder.
# under the delay aid (run_delayed.py). usage: run-delayed.sh DISPLAY_NUMBER 'test_pattern*.py' ['name words']
# One glob of files, or several with spaces between. The third, optional: run only the tests whose names hold one of these words (spaces or commas
# between them; a word with * is a pattern for module.Class.method), as TUREEN_TEST_NAMES in tests/run.py.
# Sets HOME and every XDG folder under $TUREEN_WORK (/var/tmp/tureen-work)/home-<n>, so no real data is touched.
N=${1:?display number}; PAT=${2:?pattern}; NAMES=${3:-}
HERE=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$HERE/../../../.." && pwd); WORK=${TUREEN_WORK:-/var/tmp/tureen-work}
mkdir -p "$WORK"; cd "$ROOT" || exit 2
PAT=$(echo " $PAT" | sed 's# tests/# #g; s#^ ##')  # as the files are named: with tests/ before it a run found nothing and said OK
(cd tests && for each in $PAT; do [ -f "$each" ] || { echo "No file tests/$each: no test was run."; exit 1; }; done) || exit 2
W=$WORK/home-d$N
rm -rf "$W"; mkdir -p "$W"
timeout ${TUREEN_RUN_TIMEOUT:-900} flatpak build --env=PYTHONPATH="$ROOT/_build/step19/deps" --share=network --filesystem="$WORK" --filesystem="$HERE" _flatpak sh -s -- "$N" "$PAT" "$W" "$NAMES" "$HERE" <<'INNER'
N=$1; PAT=$2; W=$3; NAMES=$4; HERE=$5
meson compile -C _build >/dev/null || { echo "BUILD FAILED"; exit 2; }
export HOME=$W XDG_DATA_HOME=$W/data XDG_CONFIG_HOME=$W/config XDG_CACHE_HOME=$W/cache XDG_STATE_HOME=$W/state
export XDG_RUNTIME_DIR=$(mktemp -d /tmp/run-XXXXXX)
mkdir -p "$XDG_DATA_HOME" "$XDG_CONFIG_HOME" "$XDG_CACHE_HOME" "$XDG_STATE_HOME"
gtk4-broadwayd :$N >/dev/null 2>&1 & B=$!
sleep 2
export GDK_BACKEND=broadway BROADWAY_DISPLAY=:$N TUREEN_REQUIRE_DISPLAY=1 PYTHONDONTWRITEBYTECODE=1
[ -n "$NAMES" ] && export TUREEN_TEST_NAMES="$NAMES"
export TUREEN_TEST_PATTERN="$PAT" TUREEN_SWEEP_DELAY_MS=120
dbus-run-session -- python3 "$HERE/run_delayed.py" tests/run.py "$PWD" "$PWD/_build/src/tureen.gresource"
R=$?
kill $B
rm -rf "$XDG_RUNTIME_DIR"
echo "HOME-USED $HOME EXIT $R"
exit $R
INNER
R=$?
rm -rf "$W"
exit $R
