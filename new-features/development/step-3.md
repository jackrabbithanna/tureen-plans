# Step 3: the command line

The packages of step 3 of the [build order](../architecture.md#build-order), in the detail a [lead session](lead-prompt.md) needs to build each one.

**Written on 2026-12-01.** The eight decisions below are the user's, from two rounds of questions that day. The cutting into packages, their order, their sizes and every line marked **proposed** are mine and have not been gone through one by one.

## What step 3 is

When it is done:

- `tureen` followed by a subcommand does from a terminal or a script what the window does, as a client of the daemon.
- A command prints its answer on standard output and everything else on standard error, or prints the run's events as JSON.
- A call a model chooses is asked about on the terminal. The call the user typed is not.
- What commands did is recorded apart from the history and removed after a time.

It does not hold `tureen run` or `tureen recipe` (step 4), or `tureen mcp` (step 5).

## What the source has today

Read on 2026-12-01 by a subagent and spot-checked by me; a builder checks again.

- **There is no command.** `src/tureen.in` sends `daemon` to `daemon.main` and everything else to the window. There is no `--version`, and `--help` is GApplication's.
- **The client is ready.** `engine.client.attached(version, kind='command')` finds the daemon, starts it if there is none, and gives the `cli` profile. Importing the client takes about 130 ms since WP-73, and a test (`ClientImportTests`) keeps the heavy modules out of it.
- **`cli` has nobody to ask.** `APPROVERS['cli']` is false in `tools/executor.py`. A call the policy would ask about is refused with the code `nobody`. A request cannot carry `--yes`: the store takes a `yes` list (`resolve_all`), and the engine never passes one.
- **A command may make every Read and Write call and no Window call.** It cannot change a host, a setting or a rule, and it cannot ask a daemon to exit.
- **A command the agent started is marked** and may only read (`engine/peer.py`, `engine/server.py`).
- **A session a command makes is stored with origin `cli`,** and the sidebar does not look at origin, so a command's chat would show in the window today. `tool` sessions are in no list and nothing deletes them.
- **The tabs' request builders are heavy.** `chat_run.send_params` and the others import the providers and `jsonschema`. The light builders are in `engine/records.py` (`message`, `text_part`, `raw_part`, `request_record`, `send_params`, `resume_message`).
- **The words for a failure to attach are in a GTK module** (`startup.explain`), already translated.
- **Only `engine/attach.py` and `engine/reaper.py` may start a process** (`SPAWNERS` in `tests/test_architecture.py`). A command can start the daemon through `attach` and nothing else: no pager, no editor.
- **No man page or completion file is installed,** and the Flatpak's manifest removes `/share/man`.

## Decided on 2026-12-01

| | Question | Decided |
| --- | --- | --- |
| 1 | How much step 3 holds. The build order names six commands; the [command line's phase 1](../tureen-cli.md#phases) adds more; the calls for sessions, collections, settings and rules are built. | **Everything with a call behind it.** Phase 1, and `history`, `collections`, `settings list` and `get`, `rules list`, `--save`, `--continue`, completion, a man page and the user's documentation. `run` and `recipe` wait for step 4. |
| 2 | What `tureen chat` is underneath. The plan said one call of `generate_text`. | **A real run of kind `chat`,** as a chat tab makes. It streams; `--continue` is a follow-up in the same session; `--save` keeps it; `--tool` switches Tureen's tools on. `decide`, `image`, `search` and `models` are single tool calls. |
| 3 | What a command's own call needs, the `cli` profile having nobody to ask. | **The call the user typed is not asked about,** paid or network. Refusals, `deny` rules, allowed models and limits still hold, and a private address still asks. A call a model chooses goes to the terminal's prompt. |
| 4 | What step 3 builds of the activity list (C22). | **Record and sweep.** A command's session is marked `cli`, kept out of the sidebar, listed by `tureen history list --activity`, and removed after 30 days (a setting) along with old tool runs. `--save` moves one to the history; `--no-log` removes it when the command ends. The window's own list is step 4. |
| 5 | A command with no runtime folder. | **Look harder, then fail clearly.** With `XDG_RUNTIME_DIR` unset, use `/run/user/<uid>` when it exists, is the user's own and is mode 700. Otherwise stop with a message that says how to get one. The command never runs the engine itself. |
| 6 | Keys when the keyring is locked or absent. | **Nothing in step 3.** An error that says which it is, and that hosts without keys still work. A key by variable or file is a later package, after D6 is measured on a real headless login. |
| 7 | A newer command meeting an older daemon. | **Take over only an idle daemon:** no other client, no run working or waiting. Otherwise the command stops and says to close the window or wait. A command never interrupts anything. |
| 8 | A call that needs approval when the command is not on a terminal. | **Refused at once, exit 3,** with a message naming the `--yes` class or the rule that would allow it. Asking in the window for a command's run is step 4. |

What follows from these, my reading:

- **Answer 2 changes the plan's first sentence about commands.** "A direct command is one tool call" holds for `decide`, `image`, `search`, `models` and `tools call`. `chat` is a run of its own kind, and no policy stands between the user and the model they named.
- **Answer 3 replaces the plan's "ask about nothing for the Tureen tools".** The rule is now about who chose the call, not which tool it is. The daemon decides that a call was typed: it is the one call of a `tool` run that an unmarked `command` client started. A client cannot claim it.
- **Answer 5 sets PM5's fallback aside.** [PM5](../decisions/process-model.md#pm5-with-no-session) had the command become the engine. That is not built; the text is kept as the record.
- **Answer 8 leaves the middle row of the [approval table](../tureen-cli.md#approval) for step 4.**
- **A terminal's answers write no rule.** The plan offers yes, no, and "for this run" on a terminal. "Always" and "never" stay the window's, which keeps a rule something the user made where rules are shown. Not asked.

## How the pieces fit

```text
tureen.in ─► cli.main ─► parse ─► attach (find, start, or take over an idle older daemon)
                                    │
             ┌──────────────────────┼─────────────────────────┐
             ▼                      ▼                         ▼
       a plain call           a tool run                 a chat run
   (hosts, history,      (decide, image, search,          (chat)
    settings, rules,      models, tools call)
    collections)                    └────────────┬────────────┘
             │                                   ▼
             ▼                        follow the run's events
        print the answer              ├─ text ─► stdout   (or events ─► stdout with --json)
                                      ├─ the rest ─► stderr
                                      ├─ an approval ─► the terminal's prompt ─► answer
                                      └─ the end ─► exit status
```

- **Every command is a client.** It makes calls and follows events. It opens no database, builds no provider and reads no keyring.
- **One runner serves both kinds of run.** Starting, following, printing, answering, stopping and the exit status are written once (WP-83, WP-84), and `tools call` and `chat` differ only in the request they build.
- **A command reads and writes files itself.** No call takes a path. A file goes to the daemon as bytes and comes back as bytes.

## The packages

One at a time, in this order. Sizes are S, M and L, and are guesses.

| Package | What | Size |
| --- | --- | --- |
| [WP-80](#wp-80-the-launcher-and-the-skeleton) | The launcher and the skeleton | M |
| [WP-81](#wp-81-an-older-daemon) | An older daemon | M |
| [WP-82](#wp-82-the-cli-profile-in-the-engine) | The `cli` profile in the engine | M |
| [WP-83](#wp-83-running-a-run-from-a-command) | Running a run from a command | L |
| [WP-84](#wp-84-the-terminals-approver) | The terminal's approver | M |
| | **Stop and look** | |
| [WP-85](#wp-85-search-models-and-hosts) | `search`, `models` and `hosts` | M |
| [WP-86](#wp-86-decide-and-image) | `decide` and `image` | M |
| [WP-87](#wp-87-chat) | `chat` | L |
| [WP-88](#wp-88-the-activity-record) | The activity record | M |
| [WP-89](#wp-89-history-settings-and-rules) | `history`, `settings` and `rules` | M |
| [WP-90](#wp-90-collections) | `collections` | L |
| [WP-91](#wp-91-completion-man-page-and-documentation) | Completion, man page and documentation | M |
| [WP-92](#wp-92-closing-step-3) | Closing step 3 | S |

**What depends on what.** WP-81 and WP-82 need only WP-80 and not each other. WP-83 needs WP-80 and WP-82. WP-85, WP-86 and WP-87 need WP-84 and not each other. WP-89 needs WP-88. WP-90 needs only WP-83.

**After WP-84, stop and look.** `tureen tools call` then runs end to end from the real launcher: started, followed, asked about on a terminal, answered, printed, with its exit status. The lead writes what that showed into this page before the named commands are written.

Every package also meets the [agent brief](agent-brief.md)'s "done": the suite passes apart from the baseline's failures, `ruff` and `mypy` are clean, and nothing is left running.

**How a command is tested.** Mostly by calling `cli.main(argv)` in the test's own process, with the output caught, against a daemon the test started (`tests/daemon_child.py --app`). A few tests in each package go through the real launcher, built as `test_daemon.py` already builds it. No test starts a daemon on the user's data: every one sets the runtime and data folders to temporary ones.

---

### WP-80. The launcher and the skeleton

**Builds.**

- **The split.** `src/tureen.in` sends any first argument that is a known subcommand to `cli.main`, before `gi` is imported. `daemon` and the window keep their branches. `attach.LAUNCHER` is set in the command's branch as it is in the window's.
- **A new headless package, `src/cli/`:** the parser (argparse, subcommands), `--help`, `--version`, and the table of exit statuses ([proposed](../tureen-cli.md#exit-statuses)).
- **A bare question** (`tureen "why is the sky blue"`) is an error that names `tureen chat` (C21 said `tureen ask`; there is no such command).
- **Finding the runtime folder** in two steps (decision 5), in `attach.runtime_folder`, so the window gains it too.
- **The words for a failure to attach** move from `startup.explain` to a headless module both the window and the command use. A command prints them on standard error and exits with the status for "no service".
- **`tureen tools list`,** the first command: one Read call, printed as a table, or as JSON with `--json`.

**Reads.** [How it starts](../tureen-cli.md#how-it-starts), [Commands](../tureen-cli.md#commands), [Conventions](../tureen-cli.md#conventions), [Opening a connection](../engine-protocol.md#opening-a-connection), [PM4](../decisions/process-model.md#pm4-attach-if-present-embed-if-not-present-how), [PM5](../decisions/process-model.md#pm5-with-no-session), [what D11 means](../experiments/d11/results.md#what-d11-means).

**Touches.** `src/tureen.in`. New `src/cli/__init__.py`, `main.py`, `output.py`, `statuses.py` (names are the builder's). `src/startup.py` and a new headless home for its words. `src/engine/attach.py`. `src/meson.build` (a source list and install block for `cli/`). `HEADLESS` in `tests/test_architecture.py`. `pyproject.toml` (the strict `mypy` list). `po/POTFILES.in` and the catalogues. `tests/run_core.py`. New `tests/test_cli.py`.

**Reuses.** `engine.client.attached`, `engine.connection.hello`, `engine.attach` (`NoRuntimeFolder`, `WrongDataFolder`, `DaemonFailed`, `read_failure`). `test_daemon.py`'s real-launcher test and `DaemonCase`.

**Out of scope.** Any run. An older daemon (WP-81). The engine in the command's own process.

**Done when.** A test builds the real launcher and runs `tureen tools list` against a test daemon, in words and in JSON. `tureen`, `tureen daemon` and the window start as before. A test holds what `import src.cli.main` loads to a list with no `gi.repository.Gio`, `Gtk`, `jsonschema` or provider in it. Tests cover `--version`, an unknown subcommand (status 2), a bare question, no runtime folder with and without `/run/user/<uid>` (given as a parameter, not the real one), and a daemon that fails to start.

**To settle in the package.** Whether `--help` output is translated (the plan's old question; **proposed:** yes, as every string the user reads is).

**Done on 2026-12-01** (`48cf0e0`). Built as written. Settled:

- **`--help` is translated,** and is the command line's; GApplication's stays at `--help-all`. The errors argparse composes itself stay in English.
- **The launcher's rule:** no argument, or a first argument that is an option other than `-h`, `--help` and `--version`, is the window's; `daemon` the daemon's; everything else the command line's. The window took no positional argument, so nothing is lost.
- **A first word that is no command:** in lower-case letters, digits and hyphens it is an unknown command; anything else is a question and names `tureen chat`. Both status 2.
- **`attach.LAUNCHER` is set as the command attaches,** not in the launcher: importing `attach` there cost `--version` about 60 ms.
- **The daemon uses the two-step runtime folder too,** with the same words.
- **A daemon's progress while it opens** is printed only when standard error is a terminal.
- **Measured** (sandbox, warm, median of 15, whole processes): `tureen --version` 105 ms; `tureen tools list` against a running daemon 236 ms. The command's path still loads `gi` and GLib, through `engine.feed`.
- **For WP-83:** the launcher sets SIGINT to its default for every branch, so the runner must set its own handler.

### WP-81. An older daemon

**Builds.**

- **The idle take-over** (decision 7). `daemon/exit` is Window class today. **Proposed:** a `command` client that is not marked may also ask, and the daemon grants it only when the asker's version is later, no other client counts, and no run is working or waiting. A refusal says which of those held.
- **The command's side.** On meeting an older daemon: ask; if granted, wait for it to go and start its own, as the window does (`attach.take_over`). If refused, print what is in the way and exit with the status for "no service".
- **A later daemon** than the command is never taken over: the command says a newer Tureen is running and stops.
- **`attach`'s polling.** It sleeps 50 ms between tries (WP-58's note c). Measure what that costs a command that starts a daemon, and change it only if the figure says so.

**Reads.** [As built (WP-57)](../decisions/process-model.md#as-built-wp-57-2026-11-30-a-later-version-takes-over), [PM7](../decisions/process-model.md#pm7-the-daemons-life), [the take-over as built](../engine-protocol.md#as-built-on-2026-11-30-wp-57-the-take-over), [the calls proposed for step 3](../engine-protocol.md#proposed-on-2026-12-01-for-step-3), WP-57 and WP-58's notes in [what the first type showed](README.md#what-the-first-type-showed).

**Touches.** `src/daemon.py` (`exit_asked`, `Counted`). `src/engine/attach.py`. `src/cli/`. `tests/test_daemon.py`, `tests/test_cli.py`.

**Reuses.** `attach.take_over`, `compare_versions`, `window_context.engine_of` as the pattern. `daemon_child.py --version`.

**Out of scope.** Any change to what a window may do.

**Done when.** Tests: an idle older daemon is taken over and the command's call then succeeds; with a window attached, with a run working, and with a run waiting for an answer, the command is refused and each run is as it was; a marked command is refused; a later daemon is left alone. The polling's cost is written into this page.

**Done on 2026-12-01** (`7c23f47`). Built as written. Settled:

- **A job that runs is in the way too** (an import, an embedding), beside other clients, a run working and a run waiting.
- **"Another client"** is every client counted except a command of a later version, which is the asker or another asking too. Two later commands racing for one idle daemon both succeed, and one daemon starts.
- **`daemon/exit` is of the Write class now,** with its own check of kind; the server still refuses a marked client first. The protocol page's table is corrected.
- **Atomic:** the look and the decision are one step under `Life`'s lock, through which every client attaches.
- **The polling stays at 50 ms.** Measured (sandbox, warm, n=20 each): a command that starts a daemon is attached 556 ms after the spawn at 50 ms, 564 ms at 10 ms, 562 ms at 5 ms; the wait after the socket is bound falls from 19 ms to 7 ms, inside the noise of the whole.
- **A daemon from before this package** refuses a command as it refuses a marked one, so the words are then the marked command's. It matters for one update only.
- **A waiting run stored in an older daemon** keeps a command out until it is answered or that daemon's grace ends.

### WP-82. The `cli` profile in the engine

**Builds.** Three things the engine takes from a command, and from nobody else.

| What | How it arrives | Effect |
| --- | --- | --- |
| A terminal can answer | A field of the request, **proposed** `canAnswer` | The executor's `can_ask` is true for this run. Without it, `cli` is refused where the policy would ask, as now. |
| `--yes` classes | A field of the request, **proposed** `yes`, a list | Passed to `resolve_all(yes=)`. Only `paid`, `read`, `write`, `network`; anything else rejects the request. |
| The call was typed | Not sent. The engine marks the one call of a `tool` run that an unmarked `command` client started. | The policy check skips "whether to ask" for it. Fixed refusals, allowed models, `deny` rules and limits are checked as ever. A call marked always-ask (a private address) still asks. |

Both fields are refused from any client kind but `command`, and a marked client cannot start a run at all. The `mcp` profile is untouched: its `tool` runs are an outside program's, not the user's typing.

**Reads.** Decisions 3 and 8 above, [the order of the check](../decisions/settings-storage.md#the-order-of-the-check), [what a layer may do](../decisions/settings-storage.md#what-a-layer-may-do) (the `--yes` exception), [Approval](../tureen-cli.md#approval), [WP-62](step-2.md#wp-62-the-policy-check) to [WP-65](step-2.md#wp-65-the-tool-run-kind-and-toolslist) as built, [C38](../decisions/process-model.md#c38-telling-a-frontend-from-a-command-the-agent-started), [the fields proposed for step 3](../engine-protocol.md#proposed-on-2026-12-01-for-step-3).

**Touches.** `src/engine/records.py` (`COMMON`, the check of who may send what). `src/engine/engine.py` (`_start`). `src/tools/policy.py`, `executor.py` (`APPROVERS` becomes a fact of the run). `src/tool_run.py`. `tests/test_tool_policy.py`, `test_tool_executor.py`, `test_tool_run.py` (the test of today's refusal changes; the lead reads the new one against the old).

**Reuses.** `SettingsDatabase.resolve_all(yes=)`, `SKIPPABLE`, `SkipRefused`. `policy.Call.can_ask`. `ToolCase.client_of`.

**Out of scope.** The prompt itself (WP-84). Own defaults for `cli` in the store: none are wanted.

**Done when.** Tests, in process and over the socket: a typed call on a paid host runs unasked; a typed `fetch_url` runs unasked and a private address asks (with `canAnswer`) or is refused (without); a typed call a `deny` rule covers, or to a model not allowed, is refused; a chat's tool call from a command asks with `canAnswer` and is refused `nobody` without; `yes` works for each of the four classes and is rejected for `execute`; either field from a window, an `mcp` client or a marked client is rejected; the `mcp` profile behaves as before.

**Done on 2026-12-01** (`15ba0e8`). Built as written, except where a review narrowed it:

- **The typed call runs unasked only when its class is `paid`, `network` or `read`** (`policy.TYPED_CLASSES`): decision 3's words. A typed `write` or `execute` call is checked as any call. No tool has those classes yet; step 4 widens it if the user says so. **Changed on 2026-12-05 by step 7's decision 6 (WP-172):** a typed call of any class runs unasked; `TYPED_CLASSES` is gone.
- **A run of the `cli` profile is offered once, for this run, and no** (`policy.TERMINAL_OPTIONS`), so "a terminal's answers write no rule" holds in the daemon and not only in the prompt. An answer naming an option not offered is refused by the interrupt's schema.
- **Who can answer** is `APPROVERS[profile]`, or for `cli` the run's `canAnswer` (the plan's "and" could never be true).
- **The fields are refused by their presence** from any profile but `cli`, before anything is stored; a marked client is refused every write call by the server.
- **`typed` is the daemon's field** beside `settings` and `profile`, refused from every client; only the first call of the run equal to the request's name and arguments is typed.
- **The order:** fixed refusals, allowed models, `deny` rules, limits, always-ask, typed, `yes`, the setting, `allow` rules and answers, ask. The same order runs again after `confirm`.
- **`allowedBy`** gains `typed` and `yes`; a call a person answered says `answer`.
- **In a `tool` run typed comes before `yes`,** so `yes` is seen deciding in a chat run, or for a typed `write`.
- **Left for the user, older than this package:** any unmarked client may answer any waiting run, an `mcp` client included; and a client's kind is its own claim, behind which stand the socket's owner, the user id and the mark. To settle before the MCP bridge of step 5.
- **For WP-83:** build with `records.request_record('tool', name=, arguments=, can_answer=, yes=)`. Without `canAnswer` an always-ask call and a limit end `nobody` and `limit`.
- **For WP-84:** an interrupt of a command's run offers `allow_once`, `allow_run`, `reject_once`; always-ask only the first and last; the limit `limit_raise` and `limit_finish`. A refused result's metadata has `risk`, and `site` where there is one, for decision 8's message.

### WP-83. Running a run from a command

**Builds.** The runner, in `src/cli/`:

- **Start** a run from a request, **follow** it, and **print**:
  - the answer's text to standard output as it arrives, or whole at the end with `--no-stream`;
  - reasoning, tool calls and results (`--trace`), token counts and warnings to standard error;
  - with `--json`, the run's events to standard output, one a line, bare, ending with `RUN_FINISHED` or `RUN_ERROR`; the run's id on standard error (Q17).
- **Stop.** Ctrl+C sends `CancelTask`, waits for the run to end, and exits 130. A second Ctrl+C exits at once.
- **The exit status,** from how the run ended ([the table](../tureen-cli.md#exit-statuses)).
- **A lost daemon** mid-run is an error with its own words; the command does not attach again.
- **`tureen tools call NAME --args JSON`,** its first user: `--args` as text, or `@FILE`, or `-` for standard input (**proposed**). The result's text is printed; with `--json`, the events.

**Reads.** [Conventions](../tureen-cli.md#conventions), [Following a run](../engine-protocol.md#following-a-run), [The envelope](../engine-protocol.md#the-envelope), [Rules for a client, as reader](../engine-protocol.md#rules-for-a-client-as-reader), [Starting a run](../engine-protocol.md#starting-a-run), [WP-65 as built](step-2.md#wp-65-the-tool-run-kind-and-toolslist) (the seven codes and the result record), [the client as built](../engine-protocol.md#as-built-on-2026-11-30-wp-52-the-client).

**Touches.** `src/cli/` (a runner module and `tools.py`). Perhaps `src/engine/reader.py`, if `Follower` cannot hand over bare events in order; say what. `tests/test_cli.py`, new `tests/test_cli_run.py`.

**Reuses.** `reader.Follower` with no main loop. `records.request_record('tool', …)`, `message`, `send_params`: **not** `tool_run.send_params`, which imports the executor. `EngineClient.cancel_task`. `tool_run.CODES`. `tests/tool_kit.py`'s test tools.

**Out of scope.** Answering an approval: until WP-84 the runner sends no `canAnswer`, so a call that would ask is refused.

**Done when.** `tools call` of a test tool passes for each of the seven endings with its exit status. `--json` output is checked line by line against AG-UI's schema and against the stored events. Text reaches standard output and nothing else does. Ctrl+C (a signal sent to the test's own child by its PID) gives 130 and a cancelled run. The daemon ending mid-run gives the error and a status that is not 0.

**To settle in the package.** Whether a `tool` run's result with an image prints the image's path or writes the file (**proposed:** `tools call` takes `-o` as `image` does, in WP-86; here it prints the handle).

**Done on 2026-12-01** (`e406091`). Built as written, and hardened over two reviews. Settled:

- **`--json` lines are the events as they came,** no envelope and no `sequence`, the passing pieces included, each stored event once, ending with the last stretch's `RUN_FINISHED` or `RUN_ERROR`. A run rejected before it started prints none. The run's id is on standard error as `tureen: run <id>`, with `--json` or `--trace`.
- **Statuses:** completed 0; cancelled 130, also when another client stopped it; rejected before it started 2; `refused`, `nobody`, `rejected`, `unanswered` 3; `limit` 4; `invalid` 2; any other failure 1; the service lost 5; a stop by signal 128 plus the signal (130, 143, 129). A run that completed as the signal came gives 0. A closed standard output stops the run and gives 1, quietly.
- **A rejection has no code,** so a model that is not allowed gives 2 where the table wants 3. WP-87 needs the engine to say why.
- **`invalid` cannot be reached from `tools call`:** the daemon rejects an unknown tool or unfit arguments before the run starts.
- **What came from outside is cleaned** on a terminal and always on standard error: control characters, C1 and direction marks become U+FFFD, and later lines are indented, so no such line can look like the program's own. A pipe gets the answer as written. JSON lines escape the same characters always.
- **Signals:** the first stops the run at once and waits up to 35 s for its end; a second ends the command after giving the stop up to a second to be sent. Once the run has ended or been given up, a signal ends the process. A signal the starter ignored is left ignored.
- **A send given up on is not stopped:** interrupted while the request is in flight, the command says the run may have started and names the message's id. Closing that needs the daemon to stop a departed command's run, which is not decided.
- **Tokens and cost** are printed when standard error is a terminal, or with `--trace`.
- **`--args`** is JSON, `@FILE` or `-`; at most the wire's line limit; NaN, a lone surrogate, nesting past 32 and a second `--args` are usage errors.
- **For WP-84:** implement `Approver.answer(asked)`; it must poll (`asked.poll`, or select on `asked.wake`) and return None when `asked.over` is set, since a blocking read is not interrupted by the handler. `Runner.refusal` has the facts for decision 8's message. Send `can_answer=True` where the record is built.
- **Not tested:** a signal while the request is in flight; the last write of a large answer to a reader that does not drain.

### WP-84. The terminal's approver

**Builds.**

- **Is there a terminal?** **Proposed:** standard error is a terminal and `/dev/tty` opens. Standard input may be a pipe carrying the prompt, so the answer is read from `/dev/tty`, not standard input. When there is one, the runner sends `canAnswer`.
- **The prompt,** on standard error: the tool, the host and model, the class in words, whether it is paid, and the address for a fetch. Then **y**, **n**, or **a** for the rest of this run. For a call marked always-ask, only **y** and **n**.
- **The answer** is sent as the window sends it: a resume entry for each open interrupt, with the generation.
- **The limit question:** carry on with N more, or finish here.
- **Walking away.** Ctrl+C at a prompt cancels the run. An approval that expires is printed as refused.
- **No terminal** (decision 8): no `canAnswer`, so the daemon refuses at once; the command prints which `--yes` class or which kind of rule would have allowed it, and exits 3.

**Reads.** [Approval](../tureen-cli.md#approval), [Approvals and questions](../engine-protocol.md#approvals-and-questions) whole, [Answering a waiting run](../engine-protocol.md#answering-a-waiting-run), [WP-64 as built](step-2.md#wp-64-asking), [PM8](../decisions/process-model.md#pm8-the-approval-channel).

**Touches.** `src/cli/` (an approver module, the runner). `po/`. New `tests/test_cli_approval.py`.

**Reuses.** `records.resume_message`, `send_params(if_generation_match=)`, `events.resume_entry`, the option ids of `tools/policy.py`. `chat_view.py`'s answer as the pattern. Python's `pty` module for the tests.

**Out of scope.** "Always" and "never" from a terminal. A card in the window for a command's run.

**Done when.** Tests on a pseudo-terminal the test opens: yes, no, for this run (a second call is not asked), the limit raised and refused, Ctrl+C at the prompt, expiry. With a pipe in place of the terminal: refused, exit 3, and the message names the class. The prompt's words are in all 14 catalogues.

**Done on 2026-12-02** (`05310a3`). Built as written, with these settled:

- **A terminal** is: standard error a terminal, `/dev/tty` opening for reading and writing, and the command in the foreground there. A command started in the background sends no `canAnswer`; one put in the background while asking waits without touching the terminal.
- **The question is written to the terminal device,** not standard error, so that question and answer are on one device.
- **Its layout:** the daemon's message on one line, then `Tool`, `Class`, `Address`, `Model`, `Host` (the host's id: the facts hold no name), the always-ask line, `Arguments` as JSON, the keys, and the prompt `Your answer [y/a/n, Enter = n]: `. A fact is cut at 200 characters, the message and the arguments at 400, a string of the arguments at 80, each keeping its head and its tail. Every line is broken to the terminal's width by the program, later lines indented four spaces, so nothing from outside starts a line as the program's lines do.
- **The keys are fixed letters,** not translated: y, a, n, and c, f for the limit. Only keys of options offered are shown or taken. Enter and Ctrl+D are no. An answer needs its line break; three answers not understood are no. Input typed before the prompt is flushed.
- **Several questions of one stretch** are asked in turn and sent in one message; a for the first does not answer the second.
- **With no terminal** the command adds a line after the run's refusal: which `--yes` class would have allowed it, or that an always-ask call or an execute call needs a terminal or a rule.
- **A fix to WP-83:** the follower's start could wait for ever on an output nobody reads after a signal. It is now given up after 2 s, the stop's outcome waited for and said; a run that had completed gives 0.
- **Not tested with a real background process group** (the check is tested with the call patched), nor a second signal at the prompt beyond the call to `restore`.
- **"For this run" and the limit** cannot be reached from `tools call`; their tests run a chat through `approver.run` over an in-process engine.

### Stop and look

**Written on 2026-12-02,** after WP-80 to WP-84 (`48cf0e0`, `7c23f47`, `15ba0e8`, `e406091`, `05310a3`). The suite stands at 2943 tests, 12 skips and the three layout failures.

**What the five packages showed.**

- **The shape holds.** A command is a small client: `cli.main` parses, `cli.service` attaches, `approver.run` starts and follows a run and gives the exit status. A new command that is a run is a parser, a record and one call.
- **Most of the work was in the edges, not the path.** WP-83 took three build rounds and WP-84 two. What the reviews found was of four kinds: text from outside reaching a terminal, a command that could not be ended, a run left behind unsaid, and an answer nobody gave. Each later command that prints or reads has the same four.
- **Text from outside is never printed as it came.** `Output.clean` for standard error and a terminal; `approver.fitted` where a line must not be forged. A new command uses these and writes nothing to a terminal by itself.
- **The main thread never blocks.** The signal handlers do not raise; they write to a wake-up pipe. Anything that waits (a read, a call, a job) waits in turns, or on a worker with a bound.
- **The engine rejects before it starts with no code.** A model that is not allowed, an unknown tool and unfit arguments all give status 2, where the table wants 3 for the first.
- **Typed is narrower than decision 3 reads.** Only the first matching call of a `tool` run, and only when its class is paid, network or read. A typed write or execute call is asked about, and so is an address on this computer or the local network.
- **A terminal's answer writes no rule.** The daemon offers a `cli` run once, for this run, and no.
- **The sandbox's Python is 3.14 and the core job's is 3.11.** Nothing newer than 3.11 was used, and only a push proves it. `tests/run_core.py` gained `test_cli`, `test_cli_run` and `test_cli_approval`.

**Corrections to the packages below.**

- **Every command that starts a run** (WP-85, 86, 87) calls `approver.run(service, record, parts, options, answer=…)`, not `runner.run`, and adds its options with `options.add(parser)`. It gets the terminal, `canAnswer`, the statuses, Ctrl+C and the no-terminal words with that call.
- **WP-85.** `search` and `models` are `tool` runs of the read class: typed, so not asked. What `--json` prints for a run is settled (the events as they came, the run's id on standard error); only the plain call's form is left to settle. `hosts test` reaches the network from the daemon and is a plain call, not a run: it is not asked about, as in the window.
- **WP-86.** "A paid host is not asked about" holds only for the typed call itself. `tools call -o` must clean a file name a tool gave before using it, and never write outside the folder named.
- **WP-87.** Four things:
  - A chat's tool calls are never typed: each is asked about, or refused with no terminal. After such a refusal the chat goes on and may complete with status 0, and `approver.explain` then speaks after a success. The package settles whether that line stays.
  - `explain` speaks for the last refused call only.
  - A model not allowed gives 2 until the engine gives a rejection a code. **Proposed:** WP-87 adds the code to the rejection and the runner maps it to 3.
  - A chat passes `answer=None`; a reply that ends with calls waiting (`pendingToolCallIds`) is `INPUT_REQUIRED`, which the runner already follows.
- **WP-88.** `--no-log` "however it ends" has two holes as built: a second signal ends the process at once, and a send given up on may have started a run the command does not know. **Proposed:** the daemon deletes, not the command: the request says the session is not to be kept, and the daemon removes it when its run ends. That also closes "a send given up on is not stopped" if the daemon stops a departed command's run; that part is a decision for the user.
- **WP-90.** Three things:
  - The job follower needs what the runner has (the wake-up pipe, the handlers, the bounded waits, the words for a stop). **Proposed:** the package first moves those out of `Runner` into a part both use, with the runner's tests unchanged. **Corrected on 2026-12-02, before WP-90:** not moved. A job is followed with plain calls, so the follower uses `files.interruptible`, as the file commands do: a signal raises on the main thread, the job is cancelled, its end is waited for with a bound and said. The runner stays as reviewed.
  - `delete`'s question is asked through `approver.terminal` and its line reader, with the same rules: flushed input, a whole line, cleaned text, no blocking read.
  - Jobs block a command's take-over of an older daemon (WP-81), so a build is safe from a later command.
- **WP-89 and WP-91.** No change. The marked-client walk should include `tools call` with `--yes`.
- **For the user, before WP-85:** any unmarked client may still answer any waiting run, and a client's kind is what it says it is. A terminal's question can be answered from elsewhere today. This is to settle before step 5's bridge; nothing in WP-85 to WP-92 depends on it.

### WP-85. `search`, `models` and `hosts`

**Builds.**

- **Choosing a model,** shared by every later command: `--host NAME --model NAME`, or `--role NAME`; a host by its name or its short name; with neither, the default model, and with no default an error that says how to set one.
- `tureen search COLLECTION QUERY`: the `search_collection` tool; passages printed with their sources.
- `tureen models [--kind chat|decision|image]`: the `list_models` tool, so only allowed models are listed, grouped by host.
- `tureen hosts list` and `tureen hosts test [NAME]`: the calls `hosts/list` and `hosts/test`. A locked or absent keyring is said in words (decision 6).

Each prints a table for people, and with `--json` the events (the two tool commands) or the call's result (hosts).

**Reads.** [Commands](../tureen-cli.md#commands), [Conventions](../tureen-cli.md#conventions), C24 to C26 in [the open questions](../tureen-cli.md#open-questions), [WP-67](step-2.md#wp-67-the-lookup-tools) and [WP-68](step-2.md#wp-68-the-model-tools) as built (how a model is named), [Hosts](../engine-protocol.md#hosts), [what D6 means](../experiments/d11/results.md#what-d6-means-for-how-do-keys-reach-a-headless-command).

**Touches.** `src/cli/` (a module for each, and the model options). `po/`. `tests/test_cli_commands.py`.

**Reuses.** `approver.run`. `hosts/list`'s `keyring` field. The tool's own resolution of `model.host` (id, name, short name).

**Out of scope.** Adding or changing a host (the window's, C26). A key by option.

**Done when.** Each passes against the test fixtures in words and in JSON. Tests cover a host by short name, an unknown host, a role with no binding, no default model, and a locked keyring reported.

**To settle in the package.** What `--json` prints for a command that is a plain call and not a run. **Proposed:** the call's result as one JSON object; only a run prints events. C25 makes `--json` the one stable form, so this is written into the command line's page when built.

**Done on 2026-12-02** (`c535408`). Built as written, with these settled:

- **The command resolves nothing the tools can.** `--host` and `--model` go on as typed (`model: {host, name}`), `--role` as `role`. So an unknown host and a role with no binding are the run's failure: status 1, in the tool's words, which are English.
- **`--model` alone** is that model on the default host. `--host` without `--model`, and `--role` with either, are status 2.
- **With neither,** the setting `default_model` of the `cli` profile on the default host. With none, status 2 and nothing started. The words say how to name a model, not how to set a default: the setting has no row in Preferences and a command cannot write one. Left open.
- **`--json` for a plain call** is the call's result as one object; `hosts test` gives `{results: [{id, name, ok, message or error}]}`.
- **`hosts test`:** 0 when every host answered, 1 when one did not, 2 for a name that is no host's or is the name of two. It has its own lookup (`hosts.find`), since `hosts/test` takes an id only.
- **Not tested:** `--kind decision` with entries (the fixture's hosts make no decisions).
- **For WP-87:** a chat's `target` wants a host's id, and no call resolves a typed host or a role for a client.

### WP-86. `decide` and `image`

**Builds.**

- `tureen decide --state TEXT --question NAME=TYPE[:CHOICES] … [--image FILE]`: the `decide` tool. The answers are printed one a line; with `--json`, the events.
- `tureen image PROMPT [-o PATH]`: the `generate_image` tool. Each image is written and its path printed.
- **Files in.** `--image FILE` and `--file FILE` are read by the command and sent as bytes.
- **Files out.** `-o` names a file or a folder. Without `-o` on a terminal, the current folder. Without `-o` and without a terminal, **proposed:** an error asking for `-o`, since a script should say where its files go.
- `tools call` gains `-o` for a tool whose result is a file.

**Reads.** [`decide`](../conductor.md#decide), [`generate_image`](../conductor.md#generate_image), [Artifacts and handles](../conductor.md#artifacts-and-handles), [Bytes](../engine-protocol.md#bytes), [Artifacts](../engine-protocol.md#artifacts), [WP-66](step-2.md#wp-66-artifacts-and-handles) and [WP-68](step-2.md#wp-68-the-model-tools) as built.

**Touches.** `src/cli/`. `po/`. `tests/test_cli_commands.py`.

**Reuses.** `artifacts/write` and `artifacts/read`. `records.raw_part`. The model options of WP-85.

**Out of scope.** Editing an image. A decision's form saved for reuse.

**Done when.** Each passes against the fake hosts. An image is written where `-o` says, and a second one does not overwrite the first. A paid host is not asked about (decision 3). A file too large is refused in words before anything is sent.

**To settle in the package.** How a file the command uploads becomes an argument of a `tool` run. A handle is an artifact's name within a session, and the run's session does not exist before the run. The builder reads how `artifacts/write` and WP-66's refs work and proposes; the lead decides before code. An artifact is read back in pieces if one read is bounded (8 MiB as built).

**Done on 2026-12-02** (`f73b661`). Built after one question to the lead, which the plan asked for. Settled:

- **Files in: `attachment#k`.** No built path let a command hand a file to a tool: a tool takes an image by handle only, and only a run's stored result has one. Now, in a `tool` run alone, `{"ref": "attachment#k"}` and `{{attachment#k}}` name the k-th `tureen:artifact/` part of the run's own message. In any other kind, where a call is a model's, it is an unknown handle: whether a model may pass on what a person attached is not decided.
- **Files out: `artifactUrls`.** A result named only the first artifact its tool stored. It now lists each, in order.
- **A file sent** is at most 64 MiB, the upload limit; up to 256 KiB it rides in the request, above that it is stored first in 4 MiB pieces. An upload no run takes is swept a day later.
- **A file written** is named by `-o`, or `tureen-image-<date>-<time>.<ext>` with the extension from a fixed table. It is created with `O_EXCL` and `O_NOFOLLOW`; a taken name becomes `name-2.ext`. With `--json` the paths go to standard error.
- **A stop while files are written** removes the one being written and ends with 128 and the signal. A hard kill can leave a part of one: it is written under its own name.
- **With no model option** the tool's own role is used (`judge`, `illustrator`); with no binding the tool says so, status 1.
- **Added, not in the plan:** `--count` on `image`. **Missing:** `decide` cannot give a question's criteria; the form has no place for it.
- **Not tested:** a real signal while files are read back (the stop is raised by a fake service).

### WP-87. `chat`

**Builds.** `tureen chat [PROMPT]`, a run of kind `chat`:

- **The prompt:** the argument, standard input, or both, the piped text first.
- **The model** by the options of WP-85. `--system TEXT` (**proposed**), `--image`, `--file`.
- `--schema FILE`: the reply is asked for as JSON that fits, and printed validated.
- `--tool NAME` (repeatable): Tureen's tools the model may call. Its calls are asked about on the terminal, or refused with none.
- `--continue ID`: a new turn in that session. A session that is busy is an error.
- The request is built with the light builders of `engine/records.py`, and a test holds the command's imports as in WP-80.

**Reads.** Decision 2, [Conventions](../tureen-cli.md#conventions), [Sessions](../tureen-cli.md#sessions), [Starting a run](../engine-protocol.md#starting-a-run), [The request, echoed](../engine-protocol.md#the-request-echoed), [walk-through 1](../engine-protocol.md#1-a-chat-turn-with-thinking) and [10](../engine-protocol.md#10-a-chat-turn-whose-tool-call-tureen-runs), [WP-70 as built](step-2.md#wp-70-the-chats-loop-headless).

**Touches.** `src/cli/chat.py`. Perhaps `src/engine/records.py`, if a chat's record cannot be built without `chat_run`; the shared part then moves to where both can import it. `po/`. New `tests/test_cli_chat.py`.

**Reuses.** `approver.run`. `chat_run.request_record` as the shape to match, not to import. `daemon_child.py --app`, whose model `test` answers from a file.

**Out of scope.** An interactive chat (C20: none). The playground's hand-answered tools: a command offers Tureen's tools only. Knowledge attached to a chat (`--collection`): **proposed** for a later package, not asked.

**Done when.** Tests: streamed and `--no-stream`; piped input with an argument; an image attached; `--schema` with a reply that fits and one that does not (status 1); `--continue` on a session a command made and on one the window made; a tool the model calls, answered on the pseudo-terminal; the round limit's note on standard error; a model that cannot call tools given `--tool` (an error before sending).

**Done on 2026-12-02** (`a741e08`). Built as written, with the lead's five decisions (a resolve call, a code on the rejection, the refusal explained after a completed chat, no `attachment#k` in a chat, no typed call). Settled:

- **`models/resolve`** (Read): `{model: {host, name}, kind?}` or `{role, kind?}` gives `{hostId, model}`. It is the tools' resolver, moved to `tools/target.py`. It does not check whether the model may be used; the run does, and is rejected with the code `refused`, so the command ends 3 by either way of naming the model. A role is resolved from the settings table alone, not a session's bindings.
- **A rejection's code** is in its status message's metadata; only a model not allowed sets one. Read back later it gives the same status.
- **`--schema`** is checked as a schema by the daemon before any host is asked (status 2). The daemon validates the reply; the command prints it as it came, and says a mismatch on standard error with status 1. A chat that completed with no reply to check (the round limit, an unanswered question) is status 1 too.
- **`--file`** takes UTF-8 text and puts it in the prompt under its name: a chat sends only images as attachments. **`--image`** must be a PNG, JPEG, GIF or WebP by its bytes.
- **`--continue`** carries over the last turn's model and system prompt only. A busy session is status 1, a missing one 2, the same at the check and at the send.
- **The round limit** ends with status 4 and its note on standard error.
- **Standard input** is read whenever it is not a terminal; a wrapper that leaves a pipe open must give `< /dev/null`. The help says so.
- **Left as they are:** `decide --image` does not check the bytes; the daemon checks a schema for the `chat` kind only, not `generate`; no check before sending that a model can see images.

### WP-88. The activity record

**Builds.**

- **Every session a command makes has origin `cli`,** `tool` sessions included (as built for the profile; checked here for each kind).
- **The sidebar and the window's search show origin `window` only.**
- **`sessions/list` with origin `cli`** also lists `tool` sessions, so that the activity can be listed at all.
- **`--save`:** the session's origin becomes `window`. **Proposed:** `sessions/update` takes `origin`, and allows only `cli` to `window`.
- **`--no-log`:** the session is deleted when the command ends, however it ends.
- **Two settings** (**proposed** names): `activity.keep_days`, 30, where 0 keeps for ever; `activity.record_commands`, on. With the second off, every command behaves as with `--no-log` unless it has `--save`. Each gets a row in Preferences.
- **The sweep.** At its start and once a day the daemon deletes sessions of origin `cli` or `mcp`, and `tool` sessions of any origin, older than the setting. It never touches a session with a run working or waiting.

**Reads.** Decision 4, [Sessions](../tureen-cli.md#sessions), C22 and C23 in [the open questions](../tureen-cli.md#open-questions), [UI5](../decisions/sections-names-and-tools.md#ui5-calls-from-outside-the-window-c23), [`sessions`](../storage-schema.md#sessions), [Sessions' calls](../engine-protocol.md#sessions), row 10 of [step 2's left open](step-2.md#left-open).

**Touches.** `src/history.py` (`sidebar_snapshot`, `session_page`, search). `src/engine/sessions.py`, `own.py`. `src/run_store.py` if a sweep needs a query. `src/runtime.py` or `daemon.py` (the sweep's timer). A settings module for the two keys. `src/preferences.py`. `src/cli/` (the two options, on every command that makes a session). `po/`. `tests/test_history.py`, `test_own_calls.py`, `test_cli.py`.

**Reuses.** `PROFILE_ORIGIN`. `runtime.delete_single_responses` as the pattern of a clean-up at start. `sessions/delete`.

**Out of scope.** The window's activity list (step 4). An index for the two lists unless the sweep or the list is measurably slow.

**Done when.** Tests: a command's chat is not in the sidebar or the window's search and is in `sessions/list` by origin; `--save` puts it in the sidebar; `--no-log` leaves nothing after success, failure and Ctrl+C; the sweep removes an old `cli` session and an old `tool` session and leaves a window's session of the same age and a waiting run; the two settings change what happens. A session made before this package by a window is untouched.

**Done on 2026-12-02** (`b0657a3`). Built as written, with these settled:

- **`--no-log` is the daemon's:** the request says `keep: none`, and the daemon deletes the session once its run has ended **and the command's connection has closed**, since a command reads its result and its files after the end. What a stop or a crash left is deleted at the next start. Only a session the request makes; `--no-log` with `--continue` is refused by the command and by the daemon.
- **An unkept session is kept from the moment anything else is done in it:** a second turn from any client, or a move to the history.
- **`--save` is the request's too** (`keep: history`), so it holds when the command is interrupted. A turn that is rejected moves nothing. A saved session is never swept, a tool run's included.
- **`sessions/update` takes `origin`,** `cli` to `window` only. Built and tested; `--save` does not use it.
- **With no `keep`,** `activity.record_commands` decides for a new session; a continued session is never touched by the setting.
- **The sweep** runs 2 s after the daemon serves, then daily, 100 sessions a pass, each checked again just before its delete. It is skipped when the store holds a time later than the clock, and sweeps nothing when `activity.keep_days` does not read as a number in range.
- **Clear History** deletes the window's sessions only. Before, it also deleted a command's chats, which the window no longer shows.
- **The two settings** are under "Command Line" on the General page of Preferences.
- **No change to the database's schema.**
- **Not built:** the daemon stopping a run whose command has gone.

### WP-89. `history`, `settings` and `rules`

**Builds.**

- `tureen history list [--activity] [--kind K] [--limit N]`, `tureen history show ID`, `tureen history export ID [--format markdown|json] [-o FILE]`.
- `tureen settings list` and `tureen settings get KEY [--profile P]`: read-only (SS6).
- `tureen rules list`: read-only. Removing a rule is the window's.
- **A command the agent started** (C38): the tests of this package walk every command of step 3 as a marked client. Those that only read work; the rest exit 3 with one message saying why.

**Reads.** C26 and C38 in the command line's page ([a command started by an agent](../tureen-cli.md#a-command-started-by-an-agent)), [SS6](../decisions/settings-storage.md#ss6-reading-and-editing-without-the-window), [Sessions' calls](../engine-protocol.md#sessions), [Settings' calls](../engine-protocol.md#settings), [the rule calls as built](step-2.md#wp-61-rule-store-and-its-calls), [who may call what](../engine-protocol.md#who-may-call-what).

**Touches.** `src/cli/`. `po/`. `tests/test_cli_commands.py`.

**Reuses.** `sessions/list`, `sessions/get`, `sessions/read`, `sessions/export` with `artifacts/read`, `settings/get`, `rules/list`. The words Preferences already has for a rule.

**Out of scope.** `settings set`, `import` and `export` ([left open](#left-open)). Deleting a session from a command: **proposed** to leave out until asked for.

**Done when.** Each passes in words and in JSON. `history show` prints a chat, a decision, an image session and a tool run readably. `history export` is refused to a marked command (the call is Write) and says so. The marked-client walk covers every subcommand.

**Done on 2026-12-02** (`4aa5765`). Built as written, with these settled:

- **`history list`** asks one page: `--limit` 1 to 100, 20 without it. Older sessions are said to exist; the cursor is in `--json` only. `--activity` is origin `cli`.
- **`history show --json`** is `{session, runs}`.
- **`history export`** of a `tool` session is refused in words, status 2: the daemon does not export that kind.
- **`settings`** defaults to the `cli` profile and shows where a value comes from. No setting holds a secret.
- **The marked walk:** `tools list`, `hosts list`, `hosts test`, `history list` and `show`, `settings` and `rules` work. `tools call`, `search`, `models`, `decide`, `image`, `chat` and `history export` end with status 3 and one sentence. `search` and `models` are runs, so they are refused though they only read.
- **`hosts test` works for a marked command,** so such a command can have the daemon ask a host whether it answers. That is the call's class as built; noted, not changed.
- **The pot's location comments** for the rule's words still name `src/preferences.py`.

### WP-90. `collections`

**Builds.** `tureen collections list`, `create NAME`, `add NAME FILE…`, `build NAME`, `delete NAME`.

- A file is read by the command and sent as bytes, as the window's import does.
- `build` and `add` are jobs: progress on standard error, the job's end as the exit status, Ctrl+C cancels the job.
- `delete` asks for the name again on a terminal, and needs `--yes-delete` (**proposed**) without one.

**Reads.** [Commands](../tureen-cli.md#commands), [Collections, documents and indexes](../engine-protocol.md#collections-documents-and-indexes), [Jobs](../engine-protocol.md#jobs), [knowledge as built](../engine-protocol.md#as-built-on-2026-11-30-wp-55-knowledge).

**Touches.** `src/cli/collections.py` and a job follower. `po/`. New `tests/test_cli_collections.py`.

**Reuses.** `collections/*`, `documents/import`, `indexes/build`, `jobs/get`, `jobs/cancel`, `notifications/jobs/progress`. The window's import dialogs as the pattern of sending a file in pieces.

**Out of scope.** Adding a web page: `documents/fetch` is Window class, so a command cannot. Extraction settings beyond the defaults. Anything that would load an embedding model in a test.

**Done when.** Each passes against the test library with the embedding patched as the knowledge tests patch it. A build shows progress and stops on Ctrl+C with the job cancelled. A marked command is refused each writing subcommand.

**Done on 2026-12-02** (`1178c42`). Built with these settled, where the plan did not fit the source:

- **`create` needs `--host` and `--model`:** the daemon has no default embedding host or model. The embedding's format is guessed from the model's name by the window's rule, copied.
- **`build` is `collections/build`,** not `indexes/build`. Its job only starts an embedding job for each document and ends before they do, so the command follows it, then the members and their embedding jobs, by polling. Status 0 when every document is ready, else 1 with each one's reason.
- **`add` is two jobs a file,** extraction then import, and at most 50 MiB, the library's limit. A file that fails does not stop the next; any failure is status 1. A type the library does not take is refused by the daemon, in its words: the library decides by a file's bytes.
- **`delete`** takes the name, case aside, or the id, typed with Enter. Not confirmed is status 1; no terminal and no `--yes-delete` is 2. A collection's documents stay in the library.
- **A stop** cancels the jobs followed and every job about the collection's indexes, also one another client started; an index shared with another collection is interrupted for both. The status is 128 and the signal unless everything was in fact done. A job stopped from elsewhere is status 1.
- **The runner was not refactored:** jobs are followed with plain calls inside `files.interruptible`.
- **Left as they are:** a marked command's `delete` on a terminal is asked first and refused after; `add` shows no progress within a file beyond a line when its reading starts.

### WP-91. Completion, man page and documentation

**Builds.**

- **Completion** for bash, zsh and fish. Subcommands and options are fixed text. Hosts, models, roles, collections and tools are completed by a hidden helper, **proposed** `tureen complete WHAT`, which makes Read calls. **It never starts a daemon:** with none running it completes nothing. It never reads the database (the plan's "from the database" is older than the rule that only the daemon does).
- **A man page,** `tureen(1)`, written by hand in the repository and installed in a native build. The Flatpak's manifest removes man pages and stays as it is.
- **`documentation/command-line.md`:** every command with an example, the exit statuses, `--json`, approval and `--yes`, the activity list, the alias for the Flatpak (`flatpak run io.github.jackrabbithanna.Tureen`), and what does not work without a session.

**Reads.** [Phases](../tureen-cli.md#phases), [Flatpak](../tureen-cli.md#flatpak), the whole of this page as built.

**Touches.** New `data/completions/` (three files) and `data/tureen.1`. `data/meson.build`. `src/cli/complete.py`. New `documentation/command-line.md`. `tests/test_cli.py`.

**Out of scope.** A wrapper script for the Flatpak. Translated man pages.

**Done when.** The helper is tested for each kind of name, with a daemon and with none (no daemon is started; a test proves it). The three scripts are checked for syntax by their own shells where those are installed, and the builder says which were not. `meson install` to a temporary prefix puts each file where its shell looks.

**Done on 2026-12-02** (`b7a3850`). Built as written, with these settled:

- **The helper never starts a daemon,** and `tureen.socket` would start one on any connection, so it connects only while a daemon holds the lock beside the socket. A small race is left: a daemon that exits between the look and the connect. Bounds: 0.3 s to connect, 1.5 s for every answer. Cold, 149 ms against 140 ms for `--version`.
- **What it completes:** hosts, collections, tools, sessions, settings. **Not models:** `models/list` may ask the host. **Not user-defined roles:** no Read call lists roles; the scripts offer each command's built-in role.
- **A name a shell could not insert safely is dropped,** never changed.
- **The scripts are held in step with the parsers by a test.** Bash is checked by its shell; zsh and fish are not installed here, so those two are not.
- **`meson install` to a temporary destination** puts each file under `share/bash-completion/completions`, `share/zsh/site-functions`, `share/fish/vendor_completions.d` and `share/man/man1`. The man page renders with `groff -ww` without a warning.
- **`tureen models --kind embedding`** was added: `collections create`'s help and refusal named it and it was not there. It makes plain calls (`hosts/list`, `models/list`), starts no run, and refuses the run options. A marked command may run it.
- **The documentation follows the source** where the notes differ: what runs unasked is the typed call of the paid, network and read classes only; the Flatpak has no access to the user's files, so paths resolve in its sandbox.
- **Not known:** whether the approval question works inside the Flatpak. The page makes no claim.

### WP-92. Closing step 3

**Builds.**

- **Times, measured:** `tureen tools list` against a running daemon and with none, by the method of [WP-58](../experiments/wp58/results.md), with what the command imports.
- **The pages say what was built:** as-built notes in the protocol and the command line's page; `tureen-cli.md`'s Commands table and conventions brought into line with the commands as they are; the source map.
- **One real request for each command,** on a model already loaded. **Only with the user's go-ahead, asked at the time.** No model is loaded or installed for it, and nothing is sent to a paid host.

**Done when.** The times are written down. The suite, `ruff` and `mypy` are clean. Every item in "Left open" below is closed or still listed.

**Times, measured on 2026-12-02** ([results](../experiments/wp92/results.md); the Pi 5, inside `flatpak build`, bytecode cached, the real launcher, the daemon `daemon_child.py --app --kit`; whole processes, spawn to exit; not CI numbers). `tureen tools list` takes **257 ms** against a running daemon (median of 15, 254 to 276) and **867 ms** when it starts the daemon (median of 10, 862 to 883). A run, `tools call kit_read`, takes 410 ms and 1,023 ms; `--version` 135 ms; `complete tools` 146 ms with no daemon and 150 ms with one. With nothing compiled and a new data folder the first `tools list` took 2.9 s. **What a command imports:** `--version` 143 modules and nothing of the engine; `complete` 154, no `gi`; `tools list` 254, with `gi`, GLib and `asyncio` through `engine.feed` (imported by `engine.client`), and no Gio, Gtk, provider, `knowledge` or `jsonschema`; a run 323, `jsonschema` among them. GLib alone costs about 140 ms in a fresh interpreter, the largest thing a command imports and does not use. WP-80's figures (105 and 236 ms) are 30 and 21 ms below these; the difference was not looked into.

**Done on 2026-12-02** (`b7a3850`). No source or test changed, so there is no commit of its own: the hash is WP-91's, and its whole-suite run stands.

- **Times** are above and in the results page. A warm `tools list` is about 257 ms, of which GLib, loaded through `engine.feed` and not used, is about 140 ms; starting the daemon adds about 0.6 s.
- **The pages:** `tureen-cli.md` (Commands, Conventions, exit statuses, an "As built" section of 27 differences, C20 to C26 and C38 settled as built), `engine-protocol.md` (an as-built section for the command line; 12 table rows corrected), the source map, and "Left open" below.
- **Real requests, with the user's go-ahead of 2026-12-02,** against LM Studio at 10.0.0.136 with `google/gemma-4-e2b`, the one model loaded; nothing was loaded and the server was left as found. `development/tools/real_cli.py` runs `cli.main` against a daemon in temporary folders whose every request to a host passes a guard (that address, that model, at most 12 requests naming a model). 10 requests were made, 6 naming the model. Output: `development/tools/real_cli.out`.
  - **Answered as they should:** `hosts list` and `test`, `models`, `models --kind embedding` (two names, by listing alone), `tools list`, `tools call list_models`, `chat` plain, with `--schema` (a reply that fits), with `--json --save` (in the history, not the activity), with `--continue`, and with `--tool list_models --trace` (the model called the tool and answered from its result); `history list`, `show` and `export`; `collections list`, `settings get`, `rules list`. A model not allowed ended with status 3, and no default model or host with status 2 and its words.
  - **Not run:** `decide` (the decision model is not loaded), `image` (no image model), `search` and `collections create`, `add`, `build` (an embedding model would be loaded), a question asked on a terminal with a real model, and `chat --file` (the script named no host; the refusal was the right one).
  - **Seen:** `list_models` gives `vision: null` for a model until something has asked the host about it, and `true` after.

- **Real requests against OpenRouter, with the user's go-ahead of 2026-12-02** ("a few paid calls is ok"), for the commands LM Studio could not serve. `development/tools/real_cli_paid.py` and `real_cli_decide.py`, the same guarded daemon with a host of the OpenRouter type, its key read from the user's key file at the time and never printed. Models: `perplexity/pplx-decider-flash-v1.3:free`, `nvidia/nemotron-3.5-embed-1b:free`, and the paid `recraft/recraft-v4.1-flash-v2` for one image (about $0.007, the only paid request). Output: `real_cli_paid.out`, `real_cli_decide.out`.
  - **Answered as they should:** `models --kind decision`, `image` and `embedding`; `image -o` (one WebP of 121 KB under the command's own name); `collections create`, `add`, `build` (1 of 1 ready), `list`, `delete --yes-delete`; `search` (the passage, under its source); `decide` with a `choice` question (`tone: angry`) and a `score` question with `--json`.
  - **A fault found:** `decide --question NAME=noul` was refused by the host with status 400, "Noul question must have criteria or instructions", and the command ended with status 1 and those words. The `decide` tool takes `criteria`; the command has no place to give it (row 13 below, WP-117), so a yes or no question could not be asked of this model from the command line. **Mended the same day** (`1e7b2fa`, WP-117): with `--criteria` the same question was answered. `~typesafe/jev-latest` refused the same question in the same words (`real_cli_jev.out`; a fraction of a cent), so it is the host's rule for a `noul` question and not one model's.

---

## Left open

**Gone through on 2026-12-13, for [WP-239](step-9.md#wp-239-closing-step-9).** The last column says where each row stands as step 9 closes: closed, kept (it stands as written, to be taken up when wanted or when the user says) or later.

**Gone through on 2026-12-02, for WP-92.** Rows 1 to 9 were written with the plan; each now says whether step 3 closed it. Rows 10 on are what step 3 itself left, gathered from the "Done on" notes and "Stop and look" and checked against the source.

| | What | Where it goes | After step 3 | At step 9's close |
| --- | --- | --- | --- | --- |
| 1 | `tureen run` and `tureen recipe`. | Step 4. | Still open. **Cut on 2026-12-02:** [WP-111](step-4.md#wp-111-tureen-run) and [WP-116](step-4.md#wp-116-tureen-recipe). | **Closed.** |
| 2 | `tureen settings export` and `import`. Their calls are not built, and confirming an import's policy values is the window's. | With the window's export and import, not yet placed in a step. | Still open. **Placed on 2026-12-11:** [WP-227](step-9.md#wp-227-the-settings-file-and-its-export) to [WP-229](step-9.md#wp-229-export-and-import-in-the-window-and-the-command). **Built on 2026-12-12** (`7bc4564`, `dad7d5d`, `5856e92`): `tureen settings export` and `import`, the import's policy values confirmed in a window. **Closed.** | **Closed.** |
| 3 | A key by environment variable or `--key-file`; real SSH, cron and lingering (D6, D11). | Measured first; then a package of its own. | Still open. | **Kept.** |
| 4 | Approval in the window, and a notification, for a command's run with no terminal. | Step 4. | Still open. **Decided on 2026-12-02:** only when the command asks for it (`--ask-window`); [WP-108](step-4.md#wp-108-who-answers-and-waiting-alone), [WP-109](step-4.md#wp-109-notifications), [WP-112](step-4.md#wp-112-the-activity-window). | **Closed.** |
| 5 | The window's activity list. | Step 4. | Still open. **Decided on 2026-12-02:** its own window; [WP-112](step-4.md#wp-112-the-activity-window). | **Closed.** |
| 6 | A summary form of `--json` (one object at the end), which the plan calls worth adding. Not asked. | When a script wants it. | Still open. | **Kept.** |
| 7 | Compiled files in the Flatpak for a fast `tureen mcp` start (WP-58's note b). | Step 5. | Still open. WP-92 measured a first `tools list` with nothing compiled at 2.9 s. **Cut on 2026-12-04:** [WP-130](step-5.md#wp-130-the-bridge-and-the-start-time). | **Closed.** |
| 8 | `--collection` on `tureen chat`; deleting a session from a command; adding a web page to a collection from a command. | Not asked; each when wanted. | Still open: none was built. | **Kept.** |
| 9 | The names and shapes marked **proposed** on this page and on the pages it links to. | Settled by the lead at the start of the package that needs each. | Closed by WP-80 to WP-91: each package's "Done on" note says how its proposals were settled. Proposals on the linked pages that step 3 did not need stay where they are. | **Closed.** |
| 10 | Any unmarked client may answer any waiting run, an `mcp` client included, so a terminal's question can be answered from elsewhere; and a client's kind is its own claim (WP-82, Stop and look). | Before step 5's MCP bridge; the user's. | Still open. **Decided on 2026-12-02:** a window or the starter may answer ([WP-108](step-4.md#wp-108-who-answers-and-waiting-alone)); proving a client is the window stays step 5's. **Decided on 2026-12-04:** a window is not proved; an outside client comes through a door that gives it the `mcp` profile and no engine call ([WP-131](step-5.md#wp-131-the-door)). | **Closed.** |
| 11 | A send given up on is not stopped: a command interrupted while its request is in flight says the run may have started and names its message. The daemon does not stop a run whose command has gone (WP-83, WP-88). | A decision for the user. | Still open. **Proposed on 2026-12-02** in [WP-108](step-4.md#wp-108-who-answers-and-waiting-alone): the run carries on, as built. Not asked. | **Kept**, as built. |
| 12 | `default_model` has no row in Preferences and no command can set it, so a command with no model option cannot say how to set a default (WP-85). | With Preferences, when wanted. | Still open. **Noted on 2026-12-11:** the row was built in step 8 (WP-209, the Models group); still no command sets it. | **Kept**: the row is built, no command sets it. |
| 13 | `decide` could not give a question's criteria (WP-86); a real host refuses a `noul` question without one (WP-92). | [WP-117](step-4.md#wp-117-decides-criteria). | **Closed on 2026-12-02** (`1e7b2fa`): `tureen decide --criteria NAME=TEXT`. | **Closed.** |
| 14 | `decide --image` does not check that the bytes are an image (WP-87). | When wanted. | Still open. | **Kept.** |
| 15 | The daemon checks a schema (`format`) as a schema for the `chat` kind only, not `generate` (WP-87). | When wanted. | Still open. | **Kept.** |
| 16 | Nothing checks before sending that a model can see images: `chat --image` to one that cannot is sent all the same (WP-87). | When wanted. | Still open. | **Kept.** |
| 17 | Whether a model may pass on what a person attached: `attachment#k` names nothing in a chat or any kind but `tool` (WP-86, WP-87). | Not decided; the user's. | Still open. | **Kept.** |
| 18 | No Read call lists roles, so completion offers each command's built-in role and not the user's (WP-91). | When a Read call lists roles. | Still open. **Cut on 2026-12-02:** [WP-105](step-4.md#wp-105-roles-allowed-models-and-guardrails). | **Closed.** |
| 19 | Model names are not completed: `models/list` may make the daemon ask the host (WP-91). | When wanted. | Still open. | **Kept.** |
| 20 | The completion helper's small race: a daemon that exits between the look at its lock and the connect lets `tureen.socket` start one (WP-91). | When it is seen. | Still open. | **Kept.** |
| 21 | `history list` asks one page; there is no option for the next beyond `--json`'s `nextCursor` (WP-89). | When wanted. | Still open. | **Kept.** |
| 22 | A `tool` session cannot be exported: `sessions/export` does not take that kind, and `history export` says so with status 2 (WP-89). | When wanted. | Still open. | **Kept.** |
| 23 | `hosts test` and `models --kind embedding` let a command Tureen's agent started have the daemon ask the hosts: `hosts/test` and `models/list` are of the Read class (WP-89, WP-91). | Noted, not changed; the user's. | Still open. | **Kept.** |
| 24 | A marked command's `collections delete` on a terminal asks for the name again before the call is refused (WP-90). | When wanted. | Still open. | **Kept.** |
| 25 | Whether the approval question works inside the Flatpak (its `/dev/tty`) is not known; the documentation makes no claim (WP-91). | A check on an installed Flatpak. | Still open. **Placed on 2026-12-11:** [WP-236](step-9.md#wp-236-the-flatpak-on-a-real-desktop-with-d12), row 5. **Tried by the user on 2026-12-13:** the question comes on the terminal in the Flatpak, with the diff and the three keys, and `y` is taken. **Closed.** | **Closed.** |
| 26 | The zsh and fish completion scripts are not checked by their own shells, which are not installed here; bash's is (WP-91). | CI, or a machine with both. | Still open. | **Kept.** |
| 27 | A hard kill while a file is written (`image`, `tools call -o`, `history export -o`) can leave part of it under its own name (WP-86). | When wanted. | Still open. | **Kept.** |
| 28 | The messages `argparse` composes itself (an unknown option, a missing argument) stay English (WP-80). | When wanted. | Still open. | **Kept.** |
| 29 | Most of the engine's refusals of a request or a call, and a tool's own words, are English, and a command prints them as they came (WP-85). | With the engine's words. | Still open. | **Kept.** |
| 30 | The activity sweep runs on the engine's timer thread (WP-88). | Noted. | Still open. | **Kept.** |
| 31 | The pot's location comments for the rule's words still name `src/preferences.py`; they moved to `src/rule_words.py` (WP-89). | The next regeneration of the pot. | Still open. **Placed on 2026-12-11:** [WP-233](step-9.md#wp-233-words). **Done on 2026-12-13** (`a648d30`): the pot is made again by xgettext. | **Closed.** |
| 32 | A command's path loads `gi`, GLib and `asyncio` through `engine.feed`, imported by `engine.client`; GLib alone costs about 140 ms (WP-80, measured in WP-92). | When start-up time matters (step 5's `tureen mcp`). | Still open. **On 2026-12-04:** the bridge does not take this path ([WP-130](step-5.md#wp-130-the-bridge-and-the-start-time)); a command's stays as it is. | **Kept.** |
| 33 | `collections add` shows no progress within a file beyond a line when its reading starts (WP-90). | When wanted. | Still open. | **Kept.** |
| 34 | Not tested: a signal while the request is in flight, and the last write of a large answer to a reader that does not drain (WP-83); a real background process group, and a second signal at the prompt (WP-84); `models --kind decision` with entries (WP-85); a real signal while files are read back (WP-86). | When a test can be written. | Still open. | **Kept.** |
| 35 | The suite takes about 34 minutes in the sandbox (3,179 tests, 14 skips, 2,054 s at WP-91), and the three Broadway layout tests of the [baseline](baseline.md) fail there. | — | Still so. | **Kept**: 6,167 tests, 60 to 76 minutes on the build machines ([WP-238](step-9.md#wp-238-the-release-entry)). |
| 36 | CI's core job (Python 3.11, `tests/run_core.py`) has not run this branch: the sandbox's Python is 3.14, and only a push proves the ten new test files there. | The push. | Still open. | **Closed.** |

## Related

- [Development plan](README.md), [step 2](step-2.md), [agent brief](agent-brief.md), [lead prompt](lead-prompt.md), [source map](source-map.md).
- [Command line](../tureen-cli.md), [engine protocol](../engine-protocol.md), [process model](../decisions/process-model.md).
- [Settings storage](../decisions/settings-storage.md), [storage schema](../storage-schema.md), [sections, names and where tools run](../decisions/sections-names-and-tools.md).
