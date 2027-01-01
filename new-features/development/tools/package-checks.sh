#!/bin/sh
# The fixed checks of a package: for its builder at the end, with the triggers, and for the lead before the commit, with none.
#   package-checks.sh TAG [module] [string] [page] [call] [setting] [table] [tool]
#   package-checks.sh --again TAG      after a test of the triggers failed and was mended: lint and hints, and the files that failed
# First ruff, mypy and the type hints, side by side, in about a minute. Where one of them fails it stops there, before the tests
# of the triggers, which take minutes. The triggers are those of "How the tests are run" in ../README.md, which says when each is
# given. It takes no test file: a test the package wrote or changed is run by name with run-tests.sh; touching_tests.py names the
# old ones it may have broken; every other file is left to CI.
# TUREEN_CHECK_DISPLAY is the Broadway display (75); TUREEN_WORK the scratch folder (/var/tmp/tureen-work); TUREEN_LINT the folder
# with ruff and a Python that has mypy (README.md here says how it is made).
HERE=$(cd "$(dirname "$0")" && pwd); cd "$HERE/../../../.." || exit 2
W=${TUREEN_WORK:-/var/tmp/tureen-work}; N=${TUREEN_CHECK_DISPLAY:-75}; LINT=${TUREEN_LINT:-$HOME/.cache/tureen-dev/lint/bin}
mkdir -p "$W"
[ -x "$LINT/ruff" ] || { echo "No ruff in $LINT: tools/README.md says how the folder is made."; exit 2; }
AGAIN=; [ "$1" = --again ] && { AGAIN=1; shift; }
[ $# -ge 1 ] || { echo "usage: package-checks.sh [--again] TAG [module string page call setting table tool]"; exit 2; }
TAG=$1; shift
case "$TAG" in module|string|page|call|setting|table|tool|test_*) echo "The first argument is a name for the logs, as wp340."; exit 2;; esac
FILES=; NAMED=; NAMES=
for each in "$@"; do
  case "$each" in
    module) FILES="$FILES test_architecture test_window_imports test_cli test_mcp_bridge";;
    string) FILES="$FILES test_i18n";;
    page) for f in tests/test_*documentation.py; do FILES="$FILES $(basename "$f" .py)"; done;;
    call) FILES="$FILES test_client test_socket test_own_calls";;
    setting) FILES="$FILES test_settings_store test_settings_import test_settings_file test_sent_figures test_checklist"
             NAMED="$NAMED test_preferences.py test_model_tools.py"
             NAMES="$NAMES test_the_action_opens_one_dialog test_no_address_key_or_secret";;
    table) FILES="$FILES test_upgrade test_upgrade_warning test_run_schema test_checklist";;
    tool) FILES="$FILES test_new_agent test_os_read"
          NAMED="$NAMED test_mcp_server.py"
          NAMES="$NAMES test_every_tool_is_listed test_an_agent_loop_s_own_tools";;
    *) echo "\"$each\" is not a trigger (module string page call setting table tool). Test files are not taken here:"
       echo "run what the package wrote or changed by name, and leave the rest to CI."; exit 2;;
  esac
done
LEFT=$W/checks-$TAG-left  # what is still to pass: "whole test_x", "named test_x.py module.Class.test", or ALL where that is not known
if [ -n "$AGAIN" ]; then
  [ -s "$LEFT" ] || { echo "No test of a trigger is noted as failed for $TAG: give the triggers."; exit 2; }
  ! grep -qx ALL "$LEFT" || { echo "The triggers' tests of $TAG did not run to their end: run them again with the triggers."; exit 2; }
  FILES="$FILES $(sed -n 's/^whole //p' "$LEFT" | tr '\n' ' ')"; FILES=${FILES% }; [ -n "$(echo $FILES)" ] || FILES=
  for each in $(sed -n 's/^named \([^ ]*\) .*/\1/p' "$LEFT" | sort -u); do NAMED="$NAMED $each"; done
  NAMES="$NAMES $(sed -n 's/^named [^ ]* //p' "$LEFT" | tr '\n' ' ')"
elif [ -n "$FILES$NAMED" ]; then echo ALL > "$LEFT"
fi
BAD=0
"$LINT/ruff" check --no-cache . > "$W/checks-$TAG-ruff.log" 2>&1 & RUFF=$!
"$LINT/python3" -m mypy --cache-dir "$W/mypy-cache" > "$W/checks-$TAG-mypy.log" 2>&1 & MYPY=$!
"$HERE/annotations.sh" > "$W/checks-$TAG-hints.log" 2>&1 & HINTS=$!
wait $RUFF || BAD=1; echo "ruff: $(tail -1 "$W/checks-$TAG-ruff.log")"
wait $MYPY || BAD=1; echo "mypy: $(tail -1 "$W/checks-$TAG-mypy.log")"
wait $HINTS; said=$(tail -1 "$W/checks-$TAG-hints.log"); case "$said" in *"failing 0") ;; *) BAD=1;; esac; echo "type hints: $said"
if [ $BAD = 1 ]; then
  grep -hE '^(src|tests|tools).*(error|:[0-9]+:)|^ *-->|^HINT FAILS' "$W/checks-$TAG-ruff.log" "$W/checks-$TAG-mypy.log" "$W/checks-$TAG-hints.log" | head -20
  [ -n "$FILES$NAMED" ] && echo "The tests of the triggers were not run: mend these first, then run this again."
  echo "PACKAGE CHECKS FAILED"; exit 1
fi
failed() {  # what failed in a log, for --again; ALL where the run broke off or names nothing
  grep -q '^FAILED (' "$W/checks-$TAG-$1.log" || { echo ALL; return; }
  sed -nE 's/^(FAIL|ERROR): [^ ]+ \(([^)]*)\).*/\2/p' "$W/checks-$TAG-$1.log" | sed 's/^unittest\.loader\._FailedTest\.//' | sort -u > "$LEFT.ids"
  [ -s "$LEFT.ids" ] || echo ALL
  if [ "$1" = whole ]; then sed 's/\..*//; s/^/whole /' "$LEFT.ids" | sort -u; else sed -E 's/^([^.]*)(.*)$/named \1.py \1\2/' "$LEFT.ids"; fi
  rm -f "$LEFT.ids"
}
ran() {  # the log's name, the globs, the names
  TUREEN_RUN_TIMEOUT=${TUREEN_RUN_TIMEOUT:-1200} "$HERE/run-tests.sh" "$N" "$2" "$3" > "$W/checks-$TAG-$1.log" 2>&1 || { BAD=1; failed "$1" >> "$LEFT.new"; }
  echo "$1: $(grep -E '^(Ran |OK|FAILED|FAIL:|ERROR:|BUILD FAILED|Named tests)' "$W/checks-$TAG-$1.log" | tr '\n' ' ') $W/checks-$TAG-$1.log"
}
[ -n "$FILES$NAMED" ] && : > "$LEFT.new"
if [ -n "$FILES" ]; then
  GLOBS=$(for f in $FILES; do echo "$f.py"; done | sort -u | tr '\n' ' ')
  echo "whole: $GLOBS"; ran whole "$GLOBS" ''
fi
[ -n "$NAMED" ] && ran named "$NAMED" "$NAMES"
[ -n "$FILES$NAMED" ] && mv "$LEFT.new" "$LEFT"
if [ $BAD = 0 ]; then echo "PACKAGE CHECKS passed"; else
  grep -qx ALL "$LEFT" || echo "Mend it, then: package-checks.sh --again $TAG  (only what failed: $(sed 's/^whole //; s/^named //' "$LEFT" | tr '\n' ' '))"
  echo "PACKAGE CHECKS FAILED"
fi
exit $BAD
