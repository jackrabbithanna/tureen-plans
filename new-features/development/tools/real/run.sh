#!/bin/sh
# A real check of the lead's, inside the Flatpak build folder: run.sh SCRIPT N arguments…
#   run.sh check_plans.py 1 list | run.sh check_notes.py 1 CASE HOST MODEL [--context N] …
# It calls providers and costs money: the lead's alone, within what the start prompt allows.
# - HOME and every XDG folder are under $TUREEN_WORK/real/home-N, removed after. No display is started.
# - The source is that of the commit TUREEN_COMMIT (default HEAD), taken once into $TUREEN_WORK/real/tree-<commit>, so that a builder may edit the
#   tree meanwhile. TUREEN_COMMIT=tree takes src/ as it stands now, and TUREEN_SRC=FOLDER the src/ of a folder (words to be tried).
# - The keys go into the sandbox on standard input alone, as one JSON object made from the key files here, never on a command line and never
#   printed. TUREEN_REAL_HOSTS names the services whose keys are given.
SCRIPT=${1:?script}; N=${2:?number}; shift 2
HERE=$(cd "$(dirname "$0")" && pwd)
ROOT=$(cd "$HERE/../../../../.." && pwd)
WORK=${TUREEN_WORK:-/var/tmp/tureen-work}/real
W=$WORK/home-$N
cd "$ROOT" || exit 2
[ -f "$HERE/$SCRIPT" ] || { echo "no $SCRIPT in $HERE"; exit 2; }
rm -rf "$W"; mkdir -p "$W"
COMMIT=${TUREEN_COMMIT:-HEAD}
if [ -n "$TUREEN_SRC" ]; then
  TREE=$TUREEN_SRC
elif [ "$COMMIT" = tree ]; then
  TREE=$W.tree; rm -rf "$TREE"; mkdir -p "$TREE"; cp -r src "$TREE/"  # a copy for each run, since several go at once
else
  COMMIT=$(git rev-parse --short "$COMMIT") || exit 2
  TREE=$WORK/tree-$COMMIT
  [ -d "$TREE/src" ] || { mkdir -p "$TREE" && git archive "$COMMIT" src | tar -x -C "$TREE"; }
fi
INNER='W=$1; SCRIPT=$2; shift 2
export HOME=$W XDG_DATA_HOME=$W/data XDG_CONFIG_HOME=$W/config XDG_CACHE_HOME=$W/cache XDG_STATE_HOME=$W/state
export XDG_RUNTIME_DIR=$(mktemp -d /tmp/run-XXXXXX)
mkdir -p "$XDG_DATA_HOME" "$XDG_CONFIG_HOME" "$XDG_CACHE_HOME" "$XDG_STATE_HOME"
export PYTHONDONTWRITEBYTECODE=1 GSETTINGS_BACKEND=memory TUREEN_LIST="$TUREEN_LIST_INNER"
ulimit -v 4000000
python3 "$SCRIPT" "$@"
R=$?
rm -rf "$XDG_RUNTIME_DIR"
echo "EXIT $R"
exit $R'
python3 -I -c '
import json, pathlib, sys
keys = {}
for name in sys.argv[1].split():
    path = pathlib.Path.home() / ".config" / "tureen" / (name + ".key")
    if path.is_file():
        keys[name] = path.read_text().strip()
sys.stdout.write(json.dumps(keys))' "${TUREEN_REAL_HOSTS:?name the services whose keys are given}" \
  | timeout "${TUREEN_RUN_TIMEOUT:-600}" flatpak build --env=TUREEN_TREE="$TREE" --env=TUREEN_LIST_INNER="${TUREEN_LIST:-}" \
    --env=PYTHONPATH="$ROOT/_build/step19/deps" --share=network --filesystem="$WORK" --filesystem="$HERE" _flatpak \
    sh -c "$INNER" sh "$W" "$HERE/$SCRIPT" "$@"
R=$?
rm -rf "$W" "$W.tree"
exit $R
