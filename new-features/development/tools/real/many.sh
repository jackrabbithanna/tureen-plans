#!/bin/sh
# Many runs of check_notes.py, or of the script TUREEN_CHECK, TUREEN_AT_ONCE (3) at a time: many.sh TAG < LIST, where a line of LIST is "CASE WAY HOST MODEL [options…]".
# Each has its log, $TUREEN_WORK/real/logs/TAG-<line number>-CASE-WAY-MODEL.log; one that is there already is not run again. table.py reads them.
HERE=$(cd "$(dirname "$0")" && pwd)
LOGS=${TUREEN_WORK:-/var/tmp/tureen-work}/real/logs
if [ "$1" = --one ]; then  # --one TAG "NUMBER CASE WAY HOST MODEL options"
  TAG=$2
  # shellcheck disable=SC2086
  set -- $3
  N=$1; CASE=$2; WAY=$3; HOST=$4; MODEL=$5; shift 5
  OUT=$LOGS/$TAG-$N-$CASE-$WAY-$(printf '%s' "$MODEL" | tr '/:' '__').log
  [ -s "$OUT" ] && exit 0
  HOSTS=$HOST; case " $* " in *" --then "*) HOSTS="$HOST $(printf '%s' "$*" | sed 's/.*--then \([a-z]*\).*/\1/')";; esac
  TUREEN_REAL_HOSTS="$HOSTS" TUREEN_RUN_TIMEOUT=420 "$HERE/run.sh" "${TUREEN_CHECK:-check_notes.py}" "$TAG-$N" "$CASE" "$WAY" "$HOST" "$MODEL" "$@" < /dev/null > "$OUT" 2>&1
  echo "$N $CASE $WAY $MODEL $*: $(grep -o '"right": [a-z]*' "$OUT" || tail -1 "$OUT" | cut -c1-120)"
  exit 0
fi
TAG=${1:?tag}; mkdir -p "$LOGS"
grep -n . | sed 's/^\([0-9]*\):/\1 /' | xargs -d '\n' -P "${TUREEN_AT_ONCE:-3}" -I{} "$HERE/many.sh" --one "$TAG" '{}'
