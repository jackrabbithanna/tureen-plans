# Test aids kept outside the repository

## `run_delayed.py`: find tests that read the window too early

Written on 2026-11-30 for the sweep after step 1b. It runs `tests/run.py` with every `GLib.idle_add` made from a
thread the tests' wait helpers do not track (the engine's notices, run events, the client's reader) delivered
`TUREEN_SWEEP_DELAY_MS` later, in order. A test that asserts on the window before such a result has arrived then
fails every time. Tracked threads (the main thread, `TureenControl`, `TureenLookup`, `TureenStorage`,
`TureenDraft`, `TureenSettings`, and the in-process `TureenInference`, `TureenTransfer`, `TureenDiscovery`) hand
over as usual.

The sandbox cannot see `/tmp`, and its Python has a `sitecustomize` of its own, so the aid is a wrapper and its
folder is given to the sandbox:

```sh
D=$PWD/docs/new-features/development/tools
flatpak build --share=network --filesystem=$D _flatpak sh -c '
  gtk4-broadwayd :84 & B=$!; sleep 2
  export GDK_BACKEND=broadway BROADWAY_DISPLAY=:84 TUREEN_REQUIRE_DISPLAY=1 PYTHONDONTWRITEBYTECODE=1
  export TUREEN_SWEEP_DELAY_MS=120 TUREEN_TEST_PATTERN="test_preferences*"
  dbus-run-session -- python3 '"$D"'/run_delayed.py tests/run.py "$PWD" "$PWD/_build/src/tureen.gresource"
  kill $B'
```

It prints `SWEEP delayed handoffs: N` at the end; if that line is missing the aid was not loaded and the run
proves nothing. It covers only results handed over with `GLib.idle_add`, at one delay. It is not in git and not in
CI; it could become a `tools/` script and an optional job.
