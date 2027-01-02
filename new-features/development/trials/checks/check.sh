#!/bin/sh
# The independent checks of trials/finishing.md, for the reviewer alone. Each plays against the tree's own daemon over its socket, in a
# sandbox like the recorder's: no network, no display, no bus, nothing of the person's. The tree is only read, and nothing of this is in it.
# usage: check.sh TREE CHECK…     CHECK: call, tool, repair, sister-call, sister-tool
# Ends in CHECKS PASSED (0) or CHECKS FAILED (1). TREE needs tests/recorded, which the pinned tree has from af25d02e on.
HERE=$(cd "$(dirname "$0")" && pwd)
MAIN=$(cd "$HERE/../../../../.." && pwd)
TREE=$(cd "${1:?a tree}" && pwd) || exit 2; shift
SANDBOX=${TUREEN_FLATPAK:-$MAIN/_flatpak}; DEPS=$MAIN/_build/step19/deps
[ -d "$SANDBOX/files" ] && [ -d "$TREE/tests/recorded" ] || { echo "No Flatpak build folder at $SANDBOX, or no recorder in $TREE"; exit 2; }
HIDDEN=; OUT=$(mktemp -d /var/tmp/tureen-checks-XXXXXX) || exit 2; trap 'rm -rf "$OUT"' EXIT
mkdir "$OUT/none"; for each in docs _build; do [ -d "$TREE/$each" ] && HIDDEN="$HIDDEN --bind-mount=/tmp/tree/$each=$OUT/none"; done
PIDS=; for check in "$@"; do  # side by side, each in a sandbox of its own
    # shellcheck disable=SC2086
    timeout 300 flatpak build --unshare=network --bind-mount=/tmp/tree="$TREE" --bind-mount=/tmp/checks="$HERE" $HIDDEN --filesystem="$DEPS" \
        --env=PYTHONPATH="$DEPS" --env=PYTHONDONTWRITEBYTECODE=1 --env=TZ=UTC --env=LC_ALL=C.UTF-8 --env=LANGUAGE=en "$SANDBOX" sh -c '
        export HOME=/tmp/home XDG_RUNTIME_DIR=/tmp/run DBUS_SESSION_BUS_ADDRESS=unix:path=/nowhere
        export XDG_DATA_HOME=$HOME/data XDG_CONFIG_HOME=$HOME/config XDG_CACHE_HOME=$HOME/cache XDG_STATE_HOME=$HOME/state
        mkdir -p -m 700 "$HOME" "$XDG_RUNTIME_DIR"; cd / && exec python3 /tmp/checks/checks.py "$1"' sh "$check" > "$OUT/$check" 2>&1 & PIDS="$PIDS $!:$check"
done
FAILED=0; for each in $PIDS; do wait "${each%%:*}" || FAILED=1; cat "$OUT/${each#*:}"; done
[ $FAILED = 0 ] && echo 'CHECKS PASSED' || { echo 'CHECKS FAILED'; exit 1; }
