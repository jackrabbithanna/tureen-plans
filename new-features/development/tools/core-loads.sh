#!/bin/sh
# Import every test module the core job runs with GTK, libadwaita and GDK made unimportable, each in a process of
# its own, and name the ones that fail to load. Nothing is run; HOME is a scratch folder.
HERE=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$HERE/../../../.." && pwd); WORK=${TUREEN_WORK:-/var/tmp/tureen-work}
mkdir -p "$WORK"; cd "$ROOT" || exit 2
W=$WORK/home-core; rm -rf "$W"; mkdir -p "$W"
timeout 600 flatpak build --env=PYTHONPATH="$ROOT/_build/step19/deps" --filesystem="$WORK" _flatpak sh -s -- "$W" "$@" <<'INNER'
W=$1; shift
export HOME=$W XDG_DATA_HOME=$W/data XDG_CONFIG_HOME=$W/config XDG_CACHE_HOME=$W/cache XDG_STATE_HOME=$W/state PYTHONDONTWRITEBYTECODE=1
NAMES=${*:-$(python3 - <<'PY'
import re
print(' '.join(re.findall(r"'(test_\w+)'", open('tests/run_core.py').read())))
PY
)}
bad=0; n=0
for name in $NAMES; do
  n=$((n+1))
  out=$(python3 -c "
import sys
for m in ('Gtk', 'Adw', 'Gdk', 'GtkSource', 'Pango'):
    sys.modules['gi.repository.' + m] = None
sys.path[:0] = ['.', 'tests']
__import__('$name')" 2>&1) || { bad=$((bad+1)); echo "FAILS TO LOAD: $name"; echo "$out" | tail -4; }
done
echo "checked $n, failing $bad"
INNER
R=$?; rm -rf "$W"; exit $R
