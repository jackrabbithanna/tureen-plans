# Agent brief

The rules every agent that builds or reviews a [package](README.md) works by. **This is the one page of rules.** A brief names it and does not repeat it.

**Made one page on 2026-12-31,** from this page, step 14's `builder-common.md` and step 25's, which each changed the one before. Each rule comes from something that went wrong or was decided. Where an older brief or a file under `/var/tmp` says otherwise, this page wins; on tests, [How the tests are run](README.md#how-the-tests-are-run-since-2026-12-24) wins over this page too.

## What you read, and what you do not

In this order, before you write anything:

1. This page.
2. Your brief.
3. The lines of the step's page your brief names: your package's section, the step's "Rules for every package", and the decisions it points to. Not the page whole.
4. [How the tests are run](README.md#how-the-tests-are-run-since-2026-12-24), that section alone.
5. `tools/map-notes.sh WORD…` for each module you will change. **Never `source-map.md`, `baseline.md` or `README.md` whole:** they are 340, 460 and 250 KB.

Then the source, by what you need of it:

- **A large file is read by function.** `grep -n 'def \|^class ' FILE` first, then the functions you need by line range. The largest are `widgets/agent_view.py`, `tools/executor.py`, `agent/loop.py`, `engine/engine.py` and `chat_run.py`, each 50,000 to 100,000 tokens whole.
- **Begin to write early.** In step 25 builders read 140,000 to 520,000 tokens before their first line, and four of eleven had their context summarised before it, so they read much of it again. Read what the first piece needs, write it, and read on for the next.
- **Keep notes** in your scratch folder of what you settled and where things are: after a summary you go on from those, not from the files again.

## The project

- **Tureen** is a GTK4 and libadwaita app in Python, built with Meson and shipped as a Flatpak (`io.github.jackrabbithanna.Tureen`), with an engine in a daemon.
- **The repository** is `/home/jackrabbithanna/Projects/tureen`: `src/`, `tests/`, `po/`, `documentation/` (the user's pages).
- **The plans** are in `docs/new-features/`. `docs/` is a git repository of its own that the user commits; Tureen's `git status` does not show it.
- **Python 3.11** is the minimum, for syntax and for the standard library. This machine has 3.14. No asyncio, no pydantic, no MCP or agent SDK in the app.
- **The native Meson build is the baseline.** Do not design around a limit of the Flatpak.

## Safety

The user's words. They bind you, and stand above everything else you read:

- Never start Tureen or a daemon against my real data, never open my real tureen.db, never read the keyring. Only the lead may use the key files, for the real calls allowed above. Tests use temp HOME and XDG folders only.
- Never signal a process group, PID 0 or -1; no kill -1, killall or pkill; end only an exact PID a test started. Every process a test starts ends at a deadline.
- No sudo, no host installs, no flatpak override, systemctl, gsettings or dconf. Do not install or load a model on this machine.
- Subagents call no model provider.
- Send nothing that names me, my email or this project to an outside service.

What follows from them:

- **The user's own daemon runs on this machine.** It is never asked to exit, attached to or signalled. Never run an installed `tureen`, nor `_build/src/tureen` or a launcher except from a test that has set `HOME`, `XDG_DATA_HOME`, `XDG_RUNTIME_DIR` and the other XDG folders to its own. Never use a tool named `mcp__tureen__…`.
- **No network.** A scripted model and a scripted server throughout; no request to an address that is not on this computer; nothing is downloaded. Never read `~/.config/tureen/*.key`.
- **No `meson install`** but with `--destdir` into a scratch folder, or by `tools/install-check.sh`, which installs Tureen into an empty folder inside the sandbox and starts each of its processes there. **Never start an installed Tureen on the desktop's own session bus:** it has the same name there as the user's, and would reach that one. **Never `dbus-run-session` on the host,** only inside `flatpak build`, as the scripts do.
- **No git that changes anything:** no commit, push, branch, stash, reset, checkout or restore. The lead commits. Do not change the version number.
- **Edit nothing under `docs/`,** and under `documentation/` only a sentence your package makes false (below).
- Do not log out or end a session, change lingering, edit the crontab or SSH keys.
- **A wait is for an exact PID, with a deadline.** `until ! pgrep -f …` matches itself and never ends.

### Memory and disk

The machine is a Raspberry Pi with 16 GB shared with the desktop. On 2026-12-21 a builder's trial wrote a file of 1.6 GB and ended the user's terminal and browser.

- No file over 16 MB, and no more than 100 MB of scratch in all. A bound of 256 KiB is shown with 1 MB, or with a sparse file from `os.truncate`.
- Nothing over 64 MB built in memory. Every loop that writes or grows something has a bound in its own condition.
- Every trial outside the test runner runs under `ulimit -v 2000000` and `timeout 120`. A worst case starts small and is doubled while it stays under a second.
- `df --output=avail -m /` before the first run and before the report: under 1,500 MB free, stop and say so.
- **One test run at a time.**
- **Scratch** is `/var/tmp/tureen-work/wpNNN/`, the only folder the test sandbox sees (it cannot see `/tmp`). Remove what you made before you report, but for your notes, which stay until the part is committed: a builder after you may need them.

## How the code is kept

- **Follow the style of the file you are in.** Short modules, few comments, a docstring that says what the thing is for.
- **Remove what you replace.** No switch between old and new.
- **`src/meson.build` lists every Python file by hand.** Add each new module.
- **Headless modules stay headless.** Outside `src/widgets/` nothing imports Gtk, Adw or Gdk but what is in `WITH_GTK` of `tests/test_architecture.py`. Only store modules run SQL. A module the window loads imports no store and nothing of the engine's inside; `tools/executor.py` takes no new top-level import of an agent module.
- **Type hints are read at once on 3.11** and only when asked on 3.14. Never give a field or an argument the name of a module or class its own hint uses.
- **Strings a person reads** are wrapped in `_()` and put in all 14 catalogues, `po/tureen.pot` and, for a new file, `po/POTFILES.in`, by hand beside related ones. Never regenerate the pot. A string that is gone comes out of all of them. `tools/po/show.py 'Allow Once'` shows how the catalogues say something; `tools/po/potool.py` parses them.
- **Words a model reads** (a tool's description, errors, results, instructions, notes) are English and not wrapped. Say what was done before what was not: a small model read "It is not approved by the user" as a refusal and wrote again eight times (WP-466). Tureen's own words stand **before** a quoted name or text on a line, never after it, where the text could pass for them. One person has one name in all a model reads.
- **What an agent or another party wrote** is shown as plain text, cleaned as outside text (`agent.plan.cleaned`, `hidden_text`), never as markup. A test with a name that holds `<b>` and `&` proves it wherever it is shown anew.
- **"This is not here" comes first.** A check put at the head of a tool's method comes after the one that says the tool cannot be used in this place at all: tests call such a method with no run and no context, and CI was red for it (WP-467a2).
- **The daemon says what is held, bound or refused,** in the transaction of the change. A window only shows it.
- **The user's pages:** a sentence of `documentation/` that your package makes false is put right in your package, in the page's plain style, and no more.
- **Third-party code** is a design to learn from. Copy none without asking.

### Lists kept by hand

The usual miss. Look here for what you add, and give `package-checks.sh` the trigger.

| You add or change | Look at | Trigger |
| --- | --- | --- |
| A module or an import | `test_architecture`, `test_window_imports`; `test_cli` (`COMMAND_MODULES`, `RUN_MODULES`, `COMPLETE_MODULES`), `test_mcp_bridge` (`BRIDGE_MODULES`); for `src/cli/`, the engine or a kind of run also `test_checklist`'s `test_point_7_every_kind_and_all_it_imports_is_headless` | `module` |
| A string a person reads | the 14 catalogues, the pot | `string` |
| A page, or a figure, default, label or command one states | `test_*documentation`: grep `tests/` for the figure | `page` |
| An engine call or notice | `engine/client.py` (`MIRRORED`, `NOT_MIRRORED`, `NOT_TAKEN`, `TIMEOUTS`), `engine/own.py` schemas, `calls.OWN_ACCESS`; `test_client` (the count, the stores a view never opens), `test_socket`, `test_own_calls` (`WRITES`, `WINDOW_CALLS`, `SOME`) | `call` |
| A setting or its row | `test_settings_store` (`KEYS`, four places), `test_a_session_is_made_and_changed_only_with_good_settings` in it, `test_model_tools` leak tests, `test_sent_figures`, `documentation/settings-file.md`; `test_preferences` lists every row by title, in order. A row that changes its kind: grep `tests/` for the key | `setting` |
| A table, a column, a migration | `test_checklist` (`RUN_STORE`, `OTHER_TABLES`), `search_reader.SCHEMA_VERSION`, "Schema history" in `documentation/data-and-upgrades.md` (also trigger `page`), `test_run_store` (`test_sessions_keep_their_fields`, `test_reads_use_the_keys_and_indexes`), `legacy_schema`; grep `tests/` for `pre-v` and the old number; the tests that name the schema's number (`test_run_costs`, the count in `test_upgrade`) | `table` |
| A tool, or what a run is offered | `test_new_agent`, `test_os_read`, `test_mcp_server`, `test_result_fits`, `test_small_model`, `test_agent_session`, `test_recipe_agent`, `test_result_limit`; window tests that compare a request's tools or its prompt whole (`offered(`, `self.request(`, `asked[`) | `tool` |
| A provider's request body | `test_settings`' `test_request_bodies_hold_only_wire_options` | |
| A command's option | `test_cli_complete` | |
| A `CUSTOM` event a request is built from | `run_store.context_details` | |
| A member in an event's `value` or in a result's facts | The tests that compare it **whole:** grep `tests/` for the event's name and for a member it had before. `touching_tests.py` names none of them (CI red after WP-477a1) | |
| A longer definition of a tool, or longer instructions | The tests that fill a context with texts of a set size: `test_agent_view.CostViewTests` (`…refusal_as_too_long…`, `…fills_its_context_twice…`), by name. Mended so that there is room on both sides, not by a word | |
| What a move of a session changes | `sessions/moveEffects` and `widgets/session_moves.sentences()` | |
| An action of the application (`app.…`), which any program may call over the bus | `test_app_actions`, and `test_session_links` (that none of them answers, runs or changes anything; CI red after WP-469a) | |
| A test file that needs no GTK | `tests/run_core.py`; prove it with `core-loads.sh`, and name it in your report: the user is told | |

**Something new read from a run, a call or a context** (`context.settings`, `run.last_asked`) breaks the tests' stand-ins that lack it. `touching_tests.py` finds most of them.

## Tests

**What you run is [How the tests are run](README.md#how-the-tests-are-run-since-2026-12-24), and nothing else.** How a run is made; all of it is in `docs/new-features/development/tools/`:

| | |
| --- | --- |
| `run-tests.sh N 'test_x.py' 'Case.test_one Case.test_two'` | Tests by name. N is your display: **72 or 73 for a builder,** 75 for the lead. Without the third argument the file whole. Ends after 15 minutes (`TUREEN_RUN_TIMEOUT=seconds`). **Exact words:** a name that finds nothing ends the run in words. |
| `touching_tests.py` | The old tests your change is likely to have broken, with the line that runs them (about 20 seconds) |
| `run-delayed.sh N 'test_x.py' 'names'` | A window test under the delay aid. It must say `SWEEP delayed handoffs: N` with N over 0 |
| `run-x11.sh 'test_x.py' 'names'` | A window test as CI's `flatpak` jobs run it, on a hidden X11 display. **Once for each window test you added or changed** (B2b) |
| `install-check.sh [TREE]` | Installs the source, or a copy under `/var/tmp`, into an empty folder and starts the daemon, a command, the bridge, the desktop's search and the window from there, in half a minute. Ends in `INSTALL CHECK passed`. Where files are moved or the build is changed; not a test of what they do |
| `core-loads.sh test_x` | Whether a file of `tests/run_core.py` loads without GTK: `failing 0` |
| `package-checks.sh wpNNN trigger…` | The fixed checks: lint and type hints first, then the triggers' tests. Its last line goes into your report. After a mend `--again wpNNN` runs what failed, alone |

- **Read the `Ran N tests` line.** A run without one proves nothing. Broadway's server now and then aborts in the middle of a window file, with and without your change: run those again in groups by name, and say so.
- **Writing a window test:** read part 5 of How the tests are run. Besides:
  - An `Adw.AlertDialog` is answered with `set_close_response(X); force_close()`, never `emit('response')` and then a close.
  - A condition given to `pump_until` that presses a button presses once.
  - Notices over a socket are read with `notices()` of `tests/test_skill_calls.py`, never as an exact list.
  - CI's screen is xvfb (X11) at 1280 px; Broadway here is 1024 by 768 and gives no sizes (`run-x11.sh` does). A test that needs a size uses its file's `sized()` helper, and scrolls to a row before it presses it.
  - **No widget is removed, and no test ends, with the keyboard's focus on a row that goes:** hand the focus on first (`widgets/plan_comment_list` `emptied`). GTK 4.22 crashes on CI otherwise. No widget is made, changed or freed off the main thread.
  - A test that opens an expander switches animations off (`tests/test_session_words.py`).
  - A test that starts a child with a window passes on `DISPLAY`, `XAUTHORITY` and `GSK_RENDERER`.
- **A new test never names the real data folder:** a module whose default path is the real database (`search_reader`) is always given a path.

## When the plan and the source disagree

**Stop and say so. Do not build something else in its place.** The same where your brief cannot be met as written, or an old test shows that something changes that your section says does not.

## Done

1. The package's own "done" test passes.
2. What How the tests are run gives a builder has passed, and the files left to CI are named.
3. `package-checks.sh` with the triggers that apply ends in `PACKAGE CHECKS passed`. Where a test failed in it, that line comes from `package-checks.sh --again wpNNN` after the mend: the triggers are not run twice.
4. No process of yours is running, and your scratch but for your notes is removed.

## The builder's report

Plainly, in this order, and short: the lead reads the diff.

1. What you built, by file, a line each.
2. The tests: each run's command and result line, the minutes in all, the output of what fails. The last line of `package-checks.sh`. The files **left to CI.**
3. What you could not do, and why.
4. Where the plan did not fit the code, and what you settled where it is silent.
5. Anything not asked for. Every string added, changed or removed, in English; every list kept by hand you changed; every sentence of the user's pages; every file added to `tests/run_core.py`.

## For a round of mends

- Mend what the lead lists, and no more.
- Then `touching_tests.py --since wpNNN` (the lead kept the tree under that name before the round), and run what it names with the tests you added or changed, by name.
- Then `package-checks.sh wpNNN` with no trigger, or with one the mends are the first to call for.

## For a reviewer

- You run no tests and change nothing. `git diff`, `git show`, `git log` and `git grep` are fine.
- You are given the diff, the brief and the plan's section. You are not given the builder's report: if you come across it, leave it.
- **Look for:** faults, with the input or the order of events that shows each; a departure from the plan; an old path left beside the new; a test that proves nothing, and the case that has none; a missing translation, build entry or line of a list kept by hand; a headless module that now needs GTK; on hostile input, a pattern or a loop that grows faster than its input.
- **Read the diff first,** then the source round each hunk that matters. Not the map, not the plan whole.
- **Report by weight, heaviest first.** Each finding: where, what is wrong, how it fails, how sure you are, the smallest mend. Say at the head whether anything is of weight. Leave out what is only taste. Then what you checked and what you did not.
