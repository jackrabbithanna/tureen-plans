#!/bin/sh
# The source map's notes that name something, so that nobody reads its 340 KB whole:
#   map-notes.sh executor.py plan_looks 'folders_of_run'
# The newest notes come last. Each is cut to CUT characters round the first place that names it (700; CUT=9999 for whole notes),
# and the newest MOST are given (15). The first line says how many there are.
[ $# -ge 1 ] || { echo "usage: map-notes.sh WORD... (a module, a class, a function, a table)"; exit 2; }
MAP=$(cd "$(dirname "$0")/.." && pwd)/source-map.md
for word in "$@"; do
  awk -v word="$word" -v cut="${CUT:-700}" -v most="${MOST:-15}" '
    index($0, word) { n++; at = index($0, word); from = at > cut / 3 ? at - int(cut / 3) : 1
      text = substr($0, from, cut); head = from > 1 ? substr($0, 1, 90) " [...] " : ""
      note[n] = NR ": " head text (length($0) > from + cut ? " [...]" : "") }
    END { print "== " word ": " n + 0 " notes" (n > most ? ", the newest " most " of them" : "")
      for (i = (n > most ? n - most + 1 : 1); i <= n; i++) print note[i] "\n" }' "$MAP"
done
