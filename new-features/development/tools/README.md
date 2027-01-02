# Tools for building packages

Kept in this repository and not in Tureen's. None is in CI.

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
proves nothing. **With N of 0 it proves nothing either:** the tests that ran handed nothing over from an untracked
thread (seen on 2026-12-24 with `test_timeline`, which plays a log and has no engine).

**When it is used** ([How the tests are run](../README.md#how-the-tests-are-run-since-2026-12-24)): for a package, on
the window tests it added or changed, by name, once; and at the end of a set that changed how the window is told of
things, on each window test file the set changed, whole, once. Never for an engine, store or command test.

**Seen and left on 2026-12-24:** under the aid `test_chat_view` prints `RuntimeError: cannot schedule new futures
after shutdown` three times from `directory._notice`, in tests that pass: a notice delivered late, after a test
shut its lane. It is the aid's delay meeting a test's end, not a fault a person would meet. It covers only results handed over with `GLib.idle_add`, at one delay. It is not in git and not in
CI; it could become a `tools/` script and an optional job.

## The scripts of a package

Brought here on 2026-12-31 from `/var/tmp/tureen-step14`, which the machine empties of what nobody used for thirty days. They find the repository by where they stand. Their scratch (a run's `HOME`, the logs of the checks, mypy's cache) goes to `TUREEN_WORK`, by default `/var/tmp/tureen-work`, which is the one folder the test sandbox sees. The old copies are still in the old folder, for the briefs that name them.

| Script | What | How long |
| --- | --- | --- |
| `run-tests.sh N 'files' 'names'` | Tests in the Flatpak build folder on Broadway display N, by name or whole files | 8 s and the tests' own time |
| `run-delayed.sh N 'files' 'names'` | The same under `run_delayed.py`, above | |
| `run-x11.sh 'files' 'names'` | The same on a hidden X11 display of its own (Xvfb), as CI's `flatpak` jobs run it: other fonts, and a window's sizes are real. For a window test that is new or changed in what it says of places and sizes, and for one that CI alone finds red. `nice`, or another run beside it, slows it and finds what looks too early | 10 s and the tests' own time |
| `install-check.sh [TREE]` | Installs Tureen into an empty folder and starts each process from there: the daemon by way of a command, the bridge for MCP clients, the desktop's search by the bus, and the window. In the Flatpak build folder with no network, a session bus of its own and made-up folders, so that the person's Tureen is not reached. TREE is a copy under `/var/tmp`; left out, this repository. About 30 seconds. `TUREEN_INSTALL_LIST=FILE` gets the list of the files installed. Tried on 2027-01-01 with a file left out of Meson's list, which it finds |
| `touching_tests.py` | The old tests a change may have broken, below | 20 s |
| `package-checks.sh wpNNN [trigger…]` | The fixed checks, below | 30 s, and with triggers 1 to 9 minutes |
| `core-loads.sh [test_x]` | Whether the core job's test files load without GTK | |
| `annotations.sh` | Every type hint read at once, as Python 3.11 does; part of `package-checks.sh` | |
| `map-notes.sh WORD…` | The source map's notes that name something | |
| `session_report.py [--part 467a4]` | What each package of a lead's session took, from Claude Code's logs: minutes of building, review, mends and checks, models, tokens, summaries | 1 s |
| `spread.py` | How widely a change spreads in the source: the figures of [Room to grow](../package-proposals.md#room-to-grow), to be taken again after | 2 s |
| `po/show.py 'Words'`, `po/potool.py` | What the 14 catalogues say; their entries taken apart | |

### `package-checks.sh`: the fixed checks of a package

Written on 2026-12-25. The last thing a builder runs, with the triggers that apply, and the one thing the lead runs before a commit, with none. The triggers are in [How the tests are run](../README.md#how-the-tests-are-run-since-2026-12-24). It takes no test file, on purpose. Its last line is `PACKAGE CHECKS passed` or `PACKAGE CHECKS FAILED`; each run's log is named.

**Since 2026-12-31** `ruff`, `mypy` and the type hints run first and side by side, and where one fails it stops before the tests: a builder had waited eight minutes for 466 tests to learn of an import it did not use. **`--again`** runs those and the files in which a test failed the last time (in `test_preferences` and its like the tests alone), and ends in the same last line. Where the last run broke off, it says so and asks for the triggers.

```sh
docs/new-features/development/tools/package-checks.sh wp340 module string page setting   # a builder
docs/new-features/development/tools/package-checks.sh wp340                              # the lead
docs/new-features/development/tools/package-checks.sh --again wp340                      # a builder, after a mend
```

`ruff` and `mypy` are in `~/.cache/tureen-dev/lint` (`TUREEN_LINT` for another place), a virtual environment made with `--system-site-packages`, with the versions `.github/workflows/validation.yml` pins. To make it again, which the user does or allows, since it downloads: `python3 -m venv --system-site-packages ~/.cache/tureen-dev/lint && ~/.cache/tureen-dev/lint/bin/pip install ruff==0.17.6 mypy==2.4.1`.

### `touching_tests.py`: the old tests a change may have broken

Written on 2026-12-31. It reads the change and the tests, runs nothing, and prints one line to run.

```sh
T=docs/new-features/development/tools/touching_tests.py
python3 $T                  # the tree against the last commit: a builder, before package-checks.sh
python3 $T --keep wp467a3   # the lead, before it sends mends (or edits the source itself)
python3 $T --since wp467a3  # after the mends: only what they touched
python3 $T A..B             # a commit or a range, to try it on the past
```

It names a test for one of six reasons: it holds words the source no longer says; it calls a function whose arguments changed; its stand-in lacks what the source now reads; it names a constant with another value; and, weaker, it names a function whose body changed or a widget's attribute in a changed line. Of tests in one file that lean on the same thing it takes two, since they break together.

**Tried on step 25's red runs:**

| Commit | What had broken | Named? |
| --- | --- | --- |
| `86fb2c4` | Four tests whose stand-in lacked `last_asked` | Yes, two of the four |
| `5103e39` | A test of a helper a mend had changed | Yes, with `--since`, among 7 |
| `5103e39` | The list of tools no outside client's run has | Yes |
| `96a550a` | A scripted model steered by words that were reworded | Yes, among 3 |
| `bcbcbb8`, and `15125fe` after it | A window test that counts a tab's tools | **No:** too many tests name what it reads |
| `312e293` | None: a real fault in the git tool | No, and it is not made for that |

So it finds most and not all. **A green run of what it names is no proof;** CI is. What it names it may name for nothing: those pass. On WP-467a3, before its commit, its list of 40 ran in 20 seconds, all OK.

**Since 2027-01-02 it follows files that move** (step 29, WP-561). By `tools/sides-map.txt` a moved file is compared with itself, a function a split took along with what it was, and an import by the file it means. A pure move names no test, and a function changed on the way names the tests it would have named in place. `TUREEN_ROOT=FOLDER` reads another tree, such as a copy. The map has to be right first: `tools/sides.py check`.

### The subagents and the guard

Made on 2026-12-31 in `.claude/` of Tureen's folder, which only a session started there reads. It belongs to Tureen's own repository, which is public: nothing private goes into it, no path of this machine and no name of a key file.

| File | What |
| --- | --- |
| `agents/tureen-builder.md` | Opus; reads, writes and runs |
| `agents/tureen-reviewer.md` | Opus; reads and runs, and has no tool that edits |
| `agents/tureen-reviewer-sensitive.md` | The same on the model the lead runs on, for what [Who reviews](../README.md#who-reviews) names |
| `agents/tureen-mapper.md` | Opus; reads, and writes its one file |
| `settings.json` | Has `hooks/guard.py` look at each call |
| `hooks/guard.py` | Refuses **subagents** what changes git, `pkill`, `killall` and signals to a group or to PID 0 or -1, `sudo`, `gsettings` and their like, the key files, and builders and reviewers an edit under `docs/`. The lead's calls pass |

**The lead may run on any model.** Three definitions say `opus`, the newest Opus; the reviewer of sensitive packages says `inherit`, the lead's own. So Mythos runs only where the user started the lead on it.

**The guard is no wall.** It reads command lines and not the scripts an agent writes, and what it cannot read it lets through. It was tried on the 48,944 commands that 589 earlier subagents had run, and refuses none of them: they kept the rules, and it does not get in the way. `python3 .claude/hooks/guard.py --try 'git stash'` says what it makes of a command. A definition cannot raise the window at which a subagent's context is summarised, only lower it: that is the saved setting for its model (`/autocompact`), and `session_report.py` says which was reached.

## `real/`: what real models make of it

Brought here on 2026-12-31 from `/var/tmp`, with paths they work out from where they stand. **The lead's alone, and they cost money:** what a run may spend is the start prompt's to say. A scratch store and a scratch folder each time; the keys go in on standard input and are never printed; the source is that of a commit, so a builder can work meanwhile.

| File | What |
| --- | --- |
| `run.sh SCRIPT N arguments…` | One check in the Flatpak build folder. `TUREEN_REAL_HOSTS` names the services whose keys are given, `TUREEN_COMMIT` the source (HEAD, or `tree` for `src/` as it stands). It needs `_build/step19/deps` |
| `check_named.py` | The base: hosts, a run waited for, its questions answered. Of step 12 |
| `check_plans.py CASE HOST MODEL [--context N]` | The plan tools (WP-466): which tool, which form, a long document; `diagrams` and `redraw`, a project's diagrams (WP-468) |
| `check_notes.py CASE WAY HOST MODEL [--context N]` | The note of a project's plan (WP-467): a task done by what it was sent, judged from the file it wrote |
| `check_own.py CASE WAY HOST MODEL [--context N] [--passages N]` | How a session's own plan is sent (WP-477). The earlier runs are a stand-in's, a server in the same process, so only a summary and the last run cost anything. `TUREEN_CHECK=check_own.py many.sh` runs many |
| `table.py LOG…` | The results of many `check_notes.py` or `check_own.py` as one table |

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

## `walk_agent.py`: one agent run as a story

Written on 2026-12-03 for step 4's "Stop and look", after WP-104. It starts a daemon in a temporary folder with the
agent tests' case (`test_agent_stuck.StuckCase`, which is `test_agent_loop.AgentCase`: the application's `agent`
kind, the chat's scripted host, the kit's tools on in Conductor), connects a window's client over the socket
(`engine_modes.OverSocket`), and walks, printing each step and asserting it:

1. `tools/list` by preset `conductor`; then by a session whose settings switch two tools on.
2. A run from the window: its record keeps the profile `agent`; one reply calls `kit_read` (runs unasked) and
   `kit_network` (asks); the question, its options and the facts kept are printed.
3. The daemon is restarted while it waits; the question is still there; `allow_run`; the step `turn 1` is reopened in
   the new stretch, and the next `kit_network` call runs unasked. The request after the answer is printed.
4. A message sent while `kit_wait` holds its call: it is the last message of the next request.
5. `runs/pause` during a request: the `tureen:paused` interrupt, then Continue.
6. `limits.max_turns` 2 for the `agent` profile: the limit's question, `limit_raise`, the question again (the limit
   as it now stands, 4, and the 2 a raise adds), `limit_finish`, the closing's metadata, and the answer: the first
   reply's words, the replies after it having only called.
7. Four `kit_raise` calls running: the warning in the fourth request, the `repeated_error` ending and its note.
8. `kit_write`, which the session's set leaves off, called anyway: `switched_off`, in the words the model reads.
9. A run from a `command` client (profile `cli`): `kit_network` refused as `nobody`, and the run's ending.
10. `sessions/list`: by kind `agent` (every origin), by kind and origin `window`, and by origin `cli`.

```sh
D=$PWD/docs/new-features/development/tools
flatpak build --filesystem=$D _flatpak sh -c 'meson compile -C _build >/dev/null &&
  PYTHONDONTWRITEBYTECODE=1 timeout 300 dbus-run-session -- python3 '"$D"'/walk_agent.py "$PWD"'
```

It takes about a second after the build and ends with `OK`, or with the failing step's traceback. The story goes to
standard output; the application's own prints (the database's migrations) are dropped, and standard error carries the
executor's log of the four `kit_raise` tracebacks, which are expected. It needs no display and no network, calls no
model, and sets `HOME` and the XDG folders to a temporary folder before it imports anything. Its output of 2026-12-03
is `walk_agent.out`.

**What it is for.** Reading the real words of an agent's questions, the steps a run writes, the endings and codes of
its tool results and what the model is sent after an answer, a steer and a refusal, as one sequence; each is asserted
one by one in `tests/test_agent_loop.py`, `test_agent_stuck.py` and `test_agent_session.py`. It builds on those cases
and on `engine_modes.OverSocket`: if they change, so must it. It is not in git and not in CI.

## `capture_agent.py`: the Agents tab captured to PNG

Written on 2026-12-03 for the same stop. On a Broadway display, it opens the real window over a real engine in a
temporary folder as `tests/test_agent_view.py` does (its `AgentCase`: the host's chat scripted, the kit's tools and
the test's shapes registered), at 1100×800, opens a New Conductor tab, switches on `kit_read`, `kit_decide`,
`kit_image` and `kit_network`, and runs a task whose first turn calls the three first and whose second calls the
network tool, which asks. It writes five captures to `_build/stop-and-look/`:

- `a-new-tab-tools-open.png`: the new tab, its task typed, the Tools expander open;
- `b-timeline-turns-and-results.png`: the timeline from its top, the turn headings and result cards;
- `c-approval-card.png`: the approval card in view;
- `d-finished-run.png`: after Allow Once, the finished run and its answer;
- `e-agents-sidebar.png`: the Agents section's sidebar listing the session.

Each is drawn as `tools/review_layout.py` draws its captures (the window's snapshot rendered to a texture and saved as
PNG), read back with Gdk (GdkPixbuf's loaders do not run in the sandbox), and said `BLANK` when a sample of its pixels
holds 8 values or fewer. At the end it prints the timeline's rows.

```sh
D=$PWD/docs/new-features/development/tools
flatpak build --share=network --filesystem=$D _flatpak sh -c 'meson compile -C _build >/dev/null
  gtk4-broadwayd :89 >/dev/null 2>&1 & B=$!; sleep 2
  GDK_BACKEND=broadway BROADWAY_DISPLAY=:89 TUREEN_REQUIRE_DISPLAY=1 PYTHONDONTWRITEBYTECODE=1 timeout 300 \
    dbus-run-session -- python3 -W ignore::DeprecationWarning '"$D"'/capture_agent.py "$PWD" "$PWD/_build/src/tureen.gresource"
  R=$?; kill $B; exit $R'
```

It takes about six seconds after the build. The image tool's picture is the test's fake GIF, so the image card shows
no picture: that is the fixture, not the card. It calls no model and touches no real data.

**What it is for.** Looking at the Agents tab without a desktop session: the layout of the editor, the cards, the
approval card and the section's sidebar, at one size, in English and the light style. Change the size in
`Capture.window` and the script in `test_capture` to look at other states. It is not in git and not in CI.

## `capture_subagents.py`: a run's sub-agents captured to PNG

Written on 2026-12-18 for the stop after step 10's WP-262. Like `capture_agent.py`: Broadway inside `flatpak build`,
a temporary HOME and XDG folders, the window's snapshot rendered to a texture and saved as PNG, read back with Gdk
and said `BLANK` when a sample of its pixels holds 8 values or fewer; 1100×800, the light style, English. It calls no
model and touches no real data. It writes five captures to `_build/stop-and-look/`:

- `sub-a-timeline.png`: the run of three agents written by hand (`tests/subagent_log.py`, with b running a recipe
  and a waiting for an answer) on the timeline the Agents tab and the Activity window share
  (`agent_view.AgentRows`), drawn over the tests' memory engine as `tests/test_subagent_drawn.py` draws it, in a
  window of its own, from its top;
- `sub-b-approval.png`: the same timeline at a's approval card, which names the agent that asks;
- `sub-c-tools.png`: the real window over a real engine (`test_agent_view.AgentCase`), a new New Agent tab, the
  Tools expander open at the Sub-agents group, two saved recipes listed, one that cannot run (it needs
  `kit_network`, switched off for the capture) saying why;
- `sub-d-activity.png`: the Activity window's page of a command's run whose model, scripted, starts two
  sub-agents and waits for them: the facts line with the count, the run's list of sub-agents, the timeline (a real
  run, not the scene written by hand: the Activity window reads the store);
- `sub-e-preferences.png`: Preferences' Tools page at "Agents at once".

```sh
D=$PWD/docs/new-features/development/tools
flatpak build --share=network --filesystem=$D _flatpak sh -c 'meson compile -C _build >/dev/null
  gtk4-broadwayd :89 >/dev/null 2>&1 & B=$!; sleep 2
  GDK_BACKEND=broadway BROADWAY_DISPLAY=:89 TUREEN_REQUIRE_DISPLAY=1 PYTHONDONTWRITEBYTECODE=1 timeout 300 \
    dbus-run-session -- python3 -W ignore::DeprecationWarning '"$D"'/capture_subagents.py "$PWD" \
    "$PWD/_build/src/tureen.gresource"
  R=$?; kill $B; exit $R'
```

It builds on `subagent_log`, `test_timeline.MemoryEngine`, `AgentCase` and the tab's attributes (`tools_expander`,
`agents_list`, `agent_switches`), the Activity window's `page` and Preferences' `setting_rows`: if they change, so
must it. It is not in git and not in CI.

## `walk_command.py`: a command's run, waiting, noticed and answered in the window

Written on 2026-12-03 for step 4's "Stop and look again", after WP-112. Three runs of `tureen run --ask-window`
from the real launcher (`src/tureen.in` filled in as Meson fills it, over this tree's `src`), each started as a
script would start it: standard input from `/dev/null`, standard output and error to files. The command starts the
daemon through the launcher's own path (`BIN/tureen daemon`), which here hands over to `tests/daemon_child.py --app
--kit` (the application's kinds, the host's chat scripted from `chat.json`, the kit's tools): the one stand-in, since a
real daemon would call a real model. Notices go to fake services on a private bus (`tests/notify_service.py`), and the
walk's own session bus is that bus. The window is the real `TureenApplication` on that bus, started cold by the
notice's Open as a portal sends it (`ActivateAction open-session` over the bus), attached to the daemon over the
socket.

1. Run 1: the command waits; the daemon's notice; Open starts the window, which opens the Activity window on the
   session; the row, the page's facts, the card; Allow Once; the command prints its answer, status 0.
2. Run 2, the window attached: the window's own notice; `tureen tureen://session/ID` (a second instance of the real
   launcher handing the link to the first); the card answered No; status 0.
3. Run 3: `approval.wait_seconds` 5, nobody answers; status 3.
4. `tureen history list`, `list --activity` and `show` for each session; the windows closed.

It prints each step and asserts it, and writes six captures to `_build/stop-and-look-2/` (drawn as `capture_agent.py`
draws). The runtime folder is one the shell makes in the sandbox's own `/tmp` (Broadway's socket is there too), so
nothing reaches `/run/user`; HOME and the XDG folders are temporary, set before anything is imported.

```sh
D=$PWD/docs/new-features/development/tools
flatpak build --filesystem=$D _flatpak sh -c 'meson compile -C _build >/dev/null
  export XDG_RUNTIME_DIR=$(mktemp -d /tmp/walk-run-XXXXXX)
  gtk4-broadwayd :95 >/dev/null 2>&1 & B=$!; sleep 2
  GDK_BACKEND=broadway BROADWAY_DISPLAY=:95 TUREEN_REQUIRE_DISPLAY=1 PYTHONDONTWRITEBYTECODE=1 timeout 300 \
    dbus-run-session -- python3 -W ignore::DeprecationWarning '"$D"'/walk_command.py "$PWD" \
    "$PWD/_build/src/tureen.gresource" > '"$D"'/walk_command.out
  R=$?; kill $B; rm -rf "$XDG_RUNTIME_DIR"; exit $R'
```

It takes well under a minute after the build (run 3 waits its 5 seconds) and ends with `OK`, or `FAILED` and the traceback; it ends every process it
started by its own PID and prints `processes left`. It calls no model and needs no network. Its output of 2026-12-03
is `walk_command.out`. It builds on `daemon_child.py`'s `--app --kit --bus` and `chat.json`, and on the Activity
window's attributes (`page`, `shown`, `row`, the card's `buttons` and `_ids`): if they change, so must it. It is not
in git and not in CI.
