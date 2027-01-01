#!/bin/sh
# Every type hint under src read at once, as Python 3.11 reads them (see annotations.py). HOME is a scratch folder.
HERE=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$HERE/../../../.." && pwd); WORK=${TUREEN_WORK:-/var/tmp/tureen-work}
mkdir -p "$WORK"; cd "$ROOT" || exit 2
W=$WORK/home-hints; rm -rf "$W"; mkdir -p "$W"
timeout 300 flatpak build --filesystem="$WORK" --filesystem="$HERE" _flatpak sh -c "export HOME=$W XDG_DATA_HOME=$W/data XDG_CONFIG_HOME=$W/config XDG_CACHE_HOME=$W/cache XDG_STATE_HOME=$W/state PYTHONDONTWRITEBYTECODE=1; ulimit -v 4000000; python3 $HERE/annotations.py"
R=$?; rm -rf "$W"; exit $R
