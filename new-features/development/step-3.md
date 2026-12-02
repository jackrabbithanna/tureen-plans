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
- **A new headless package, `src/cli/`:** the parser (argparse, subcommands), `--help`, `--version`, and the table of exit statuses ([proposed](../tureen-cli.md#exit-statuses-proposed-on-2026-12-01)).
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

### WP-83. Running a run from a command

**Builds.** The runner, in `src/cli/`:

- **Start** a run from a request, **follow** it, and **print**:
  - the answer's text to standard output as it arrives, or whole at the end with `--no-stream`;
  - reasoning, tool calls and results (`--trace`), token counts and warnings to standard error;
  - with `--json`, the run's events to standard output, one a line, bare, ending with `RUN_FINISHED` or `RUN_ERROR`; the run's id on standard error (Q17).
- **Stop.** Ctrl+C sends `CancelTask`, waits for the run to end, and exits 130. A second Ctrl+C exits at once.
- **The exit status,** from how the run ended ([the table](../tureen-cli.md#exit-statuses-proposed-on-2026-12-01)).
- **A lost daemon** mid-run is an error with its own words; the command does not attach again.
- **`tureen tools call NAME --args JSON`,** its first user: `--args` as text, or `@FILE`, or `-` for standard input (**proposed**). The result's text is printed; with `--json`, the events.

**Reads.** [Conventions](../tureen-cli.md#conventions), [Following a run](../engine-protocol.md#following-a-run), [The envelope](../engine-protocol.md#the-envelope), [Rules for a client, as reader](../engine-protocol.md#rules-for-a-client-as-reader), [Starting a run](../engine-protocol.md#starting-a-run), [WP-65 as built](step-2.md#wp-65-the-tool-run-kind-and-toolslist) (the seven codes and the result record), [the client as built](../engine-protocol.md#as-built-on-2026-11-30-wp-52-the-client).

**Touches.** `src/cli/` (a runner module and `tools.py`). Perhaps `src/engine/reader.py`, if `Follower` cannot hand over bare events in order; say what. `tests/test_cli.py`, new `tests/test_cli_run.py`.

**Reuses.** `reader.Follower` with no main loop. `records.request_record('tool', …)`, `message`, `send_params`: **not** `tool_run.send_params`, which imports the executor. `EngineClient.cancel_task`. `tool_run.CODES`. `tests/tool_kit.py`'s test tools.

**Out of scope.** Answering an approval: until WP-84 the runner sends no `canAnswer`, so a call that would ask is refused.

**Done when.** `tools call` of a test tool passes for each of the seven endings with its exit status. `--json` output is checked line by line against AG-UI's schema and against the stored events. Text reaches standard output and nothing else does. Ctrl+C (a signal sent to the test's own child by its PID) gives 130 and a cancelled run. The daemon ending mid-run gives the error and a status that is not 0.

**To settle in the package.** Whether a `tool` run's result with an image prints the image's path or writes the file (**proposed:** `tools call` takes `-o` as `image` does, in WP-86; here it prints the handle).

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

### Stop and look

The lead writes here what WP-80 to WP-84 showed, and corrects the packages below before going on.

### WP-85. `search`, `models` and `hosts`

**Builds.**

- **Choosing a model,** shared by every later command: `--host NAME --model NAME`, or `--role NAME`; a host by its name or its short name; with neither, the default model, and with no default an error that says how to set one.
- `tureen search COLLECTION QUERY`: the `search_collection` tool; passages printed with their sources.
- `tureen models [--kind chat|decision|image]`: the `list_models` tool, so only allowed models are listed, grouped by host.
- `tureen hosts list` and `tureen hosts test [NAME]`: the calls `hosts/list` and `hosts/test`. A locked or absent keyring is said in words (decision 6).

Each prints a table for people, and with `--json` the events (the two tool commands) or the call's result (hosts).

**Reads.** [Commands](../tureen-cli.md#commands), [Conventions](../tureen-cli.md#conventions), C24 to C26 in [the open questions](../tureen-cli.md#open-questions), [WP-67](step-2.md#wp-67-the-lookup-tools) and [WP-68](step-2.md#wp-68-the-model-tools) as built (how a model is named), [Hosts](../engine-protocol.md#hosts), [what D6 means](../experiments/d11/results.md#what-d6-means-for-how-do-keys-reach-a-headless-command).

**Touches.** `src/cli/` (a module for each, and the model options). `po/`. `tests/test_cli_commands.py`.

**Reuses.** The runner. `hosts/list`'s `keyring` field. The tool's own resolution of `model.host` (id, name, short name).

**Out of scope.** Adding or changing a host (the window's, C26). A key by option.

**Done when.** Each passes against the test fixtures in words and in JSON. Tests cover a host by short name, an unknown host, a role with no binding, no default model, and a locked keyring reported.

**To settle in the package.** What `--json` prints for a command that is a plain call and not a run. **Proposed:** the call's result as one JSON object; only a run prints events. C25 makes `--json` the one stable form, so this is written into the command line's page when built.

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

**Reuses.** The runner and the approver. `chat_run.request_record` as the shape to match, not to import. `daemon_child.py --app`, whose model `test` answers from a file.

**Out of scope.** An interactive chat (C20: none). The playground's hand-answered tools: a command offers Tureen's tools only. Knowledge attached to a chat (`--collection`): **proposed** for a later package, not asked.

**Done when.** Tests: streamed and `--no-stream`; piped input with an argument; an image attached; `--schema` with a reply that fits and one that does not (status 1); `--continue` on a session a command made and on one the window made; a tool the model calls, answered on the pseudo-terminal; the round limit's note on standard error; a model that cannot call tools given `--tool` (an error before sending).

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

### WP-91. Completion, man page and documentation

**Builds.**

- **Completion** for bash, zsh and fish. Subcommands and options are fixed text. Hosts, models, roles, collections and tools are completed by a hidden helper, **proposed** `tureen complete WHAT`, which makes Read calls. **It never starts a daemon:** with none running it completes nothing. It never reads the database (the plan's "from the database" is older than the rule that only the daemon does).
- **A man page,** `tureen(1)`, written by hand in the repository and installed in a native build. The Flatpak's manifest removes man pages and stays as it is.
- **`documentation/command-line.md`:** every command with an example, the exit statuses, `--json`, approval and `--yes`, the activity list, the alias for the Flatpak (`flatpak run io.github.jackrabbithanna.Tureen`), and what does not work without a session.

**Reads.** [Phases](../tureen-cli.md#phases), [Flatpak](../tureen-cli.md#flatpak), the whole of this page as built.

**Touches.** New `data/completions/` (three files) and `data/tureen.1`. `data/meson.build`. `src/cli/complete.py`. New `documentation/command-line.md`. `tests/test_cli.py`.

**Out of scope.** A wrapper script for the Flatpak. Translated man pages.

**Done when.** The helper is tested for each kind of name, with a daemon and with none (no daemon is started; a test proves it). The three scripts are checked for syntax by their own shells where those are installed, and the builder says which were not. `meson install` to a temporary prefix puts each file where its shell looks.

### WP-92. Closing step 3

**Builds.**

- **Times, measured:** `tureen tools list` against a running daemon and with none, by the method of [WP-58](../experiments/wp58/results.md), with what the command imports.
- **The pages say what was built:** as-built notes in the protocol and the command line's page; `tureen-cli.md`'s Commands table and conventions brought into line with the commands as they are; the source map.
- **One real request for each command,** on a model already loaded. **Only with the user's go-ahead, asked at the time.** No model is loaded or installed for it, and nothing is sent to a paid host.

**Done when.** The times are written down. The suite, `ruff` and `mypy` are clean. Every item in "Left open" below is closed or still listed.

---

## Left open

| | What | Where it goes |
| --- | --- | --- |
| 1 | `tureen run` and `tureen recipe`. | Step 4. |
| 2 | `tureen settings export` and `import`. Their calls are not built, and confirming an import's policy values is the window's. | With the window's export and import, not yet placed in a step. |
| 3 | A key by environment variable or `--key-file`; real SSH, cron and lingering (D6, D11). | Measured first; then a package of its own. |
| 4 | Approval in the window, and a notification, for a command's run with no terminal. | Step 4. |
| 5 | The window's activity list. | Step 4. |
| 6 | A summary form of `--json` (one object at the end), which the plan calls worth adding. Not asked. | When a script wants it. |
| 7 | Compiled files in the Flatpak for a fast `tureen mcp` start (WP-58's note b). | Step 5. |
| 8 | `--collection` on `tureen chat`; deleting a session from a command; adding a web page to a collection from a command. | Not asked; each when wanted. |
| 9 | The names and shapes marked **proposed** on this page and on the pages it links to. | Settled by the lead at the start of the package that needs each. |

## Related

- [Development plan](README.md), [step 2](step-2.md), [agent brief](agent-brief.md), [lead prompt](lead-prompt.md), [source map](source-map.md).
- [Command line](../tureen-cli.md), [engine protocol](../engine-protocol.md), [process model](../decisions/process-model.md).
- [Settings storage](../decisions/settings-storage.md), [storage schema](../storage-schema.md), [sections, names and where tools run](../decisions/sections-names-and-tools.md).
