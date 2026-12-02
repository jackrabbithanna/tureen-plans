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

## `walk_tool.py`: one test tool end to end

Written on 2026-12-01 at step 2's "Stop and look", after WP-65. It starts a daemon in a temporary folder, registers
the test kit's tools (`tests/tool_kit.py`), connects a client over the socket, and walks one story with the kit's
`kit_site` tool, printing each step and asserting it:

1. `tools/list` shows the tool in MCP's shape, with no risk class.
2. A `tool` run from a tab waits and asks; the question, its options and the facts it keeps are printed.
3. The daemon is restarted while the question waits; the question is still there.
4. "Always Allow This Site": the tool runs once, and a `site` rule names the run that made it.
5. The same call again runs unasked, allowed by the rule.
6. Another site is asked about; "Never Allow" fails the run (`rejected`) and writes a `deny` rule.
7. From the `cli` profile: the denied site is refused, a third site has nobody to ask, the allowed site runs.
8. `rules/delete` on the allow rule; the first call asks again, and walking away fails the run (`unanswered`).
9. `sessions/list` shows none of the tool sessions.

Run it from the repository root. The sandbox cannot see `/tmp`, so the folder is given to it:

```sh
D=$PWD/docs/new-features/development/tools
flatpak build --filesystem=$D _flatpak sh -c 'meson compile -C _build >/dev/null &&
  PYTHONDONTWRITEBYTECODE=1 timeout 300 dbus-run-session -- python3 '"$D"'/walk_tool.py "$PWD"'
```

It takes about half a second after the build and ends with `OK`, or with the failing step's traceback. It needs no
display and no network, calls no model, and sets `HOME` and the XDG folders to a temporary folder before it imports
anything, so it never opens the real database or touches a running Tureen.

**What it is for.** Reading the real wording of a question, the events of a run and the rules an answer writes, as
one sequence; the same steps are asserted one by one in `tests/test_tool_run.py` and `tests/test_tool_executor.py`.
To walk another tool, change the three addresses at the top or copy `test_walk` and call another kit tool. It
builds on `test_tool_run.ToolCase` and `engine_modes.OverSocket`: if those change, so must it. It is not in git
and not in CI. Once WP-67 and WP-71 are built, the same story can be walked by hand in the chat tab.

## `real_tools.py`: one real request for each tool

Written on 2026-12-01 for WP-73, with the user's go-ahead for this server alone. It starts a daemon in a temporary
folder (`test_tool_run.ToolCase` with the application's kinds only, keys in memory, and the kit's `kit_store`),
connects a client over the socket (`engine_modes.OverSocket`), adds one host of the LM Studio type at
`http://10.0.0.136:1234` with no key, allows only `google/gemma-4-e2b` for the `tab` profile, sets
`limits.chat_tool_rounds` to 2, and walks: `list_models`; `generate_text` naming the host and model, plain and with a
JSON schema; `decide`; `view_image` in a chat turn on a red PNG put into the session with `kit_store`; `fetch_url` on
a page the script serves on 127.0.0.1 from a thread (asked, as a local address is, and allowed once); and a chat turn
with `fetch_url` and `list_models` switched on. Each step ends PASS, SKIPPED (why) or FAILED (what was seen).
`search_collection` (it needs an embedding model, which the server would load) and `generate_image` (no image model)
are not run.

**What it needs.** A model already loaded on the server, the one named in `MODEL`: LM Studio loads a model that a
request names, so look first (`curl http://10.0.0.136:1234/api/v0/models`, `state: loaded`) and change nothing
there. Every request a provider makes passes a guard (`Transport.response` wrapped): another address, a body naming
another model, or more than `budget` requests naming a model are refused before they are sent, and each request is
printed. Prompts are neutral and the host is called "Local".

```sh
D=$PWD/docs/new-features/development/tools
flatpak build --share=network --filesystem=$D _flatpak sh -c 'meson compile -C _build >/dev/null &&
  PYTHONDONTWRITEBYTECODE=1 timeout 600 dbus-run-session -- python3 '"$D"'/real_tools.py "$PWD"'
```

Options after the root: `budget=N` (15 by default), `skip=decide,view_image,...` (by step function name), and
`phrasings=3,1` (which of step 6's prompts, in order). A full run makes about 8 to 12 model requests and takes about
15 seconds. `--share=network` is all the sandbox needs; nothing is installed or overridden. Its output of
2026-12-01 is `real_tools.out`. It is not in git and not in CI.
