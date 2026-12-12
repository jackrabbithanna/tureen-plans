#!/bin/sh
# WP-200 part C: is `gapplication` there? Read-only looks; installs nothing. From the repository root:
#   sh docs/new-features/experiments/wp200/gapplication.sh > docs/new-features/experiments/wp200/raw/gapplication.txt 2>&1
echo "== manifest"
grep -n '"runtime"\|"runtime-version"\|"sdk"' io.github.jackrabbithanna.Tureen.json
echo "== (a) inside flatpak build _flatpak (the build folder runs on the SDK)"
timeout 60 flatpak build _flatpak sh -c 'command -v gapplication; gapplication help 2>&1 | head -3; cat /usr/lib/os-release 2>/dev/null | head -3; ls -l /usr/bin/gapplication'
echo "== (b) the Platform runtime's own files"
for ref in org.gnome.Platform//51 org.gnome.Sdk//51; do
  loc=$(flatpak info --show-location "$ref" 2>&1) || { echo "$ref: not installed ($loc)"; continue; }
  echo "$ref at $loc"
  flatpak info "$ref" | grep -E 'Version|Commit|Date' | head -4
  ls -l "$loc/files/bin/gapplication" "$loc/files/bin/gdbus" 2>&1
done
echo "== (c) the host"
command -v gapplication; dpkg -S "$(command -v gapplication)" 2>&1
