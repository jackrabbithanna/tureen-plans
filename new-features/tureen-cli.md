# Command line

Design written on 2026-11-25, when nothing was built. **Built in [step 3](development/step-3.md) (2026-12-01 to 2026-12-02), but `run`, `recipe` and `mcp`; `run` and `recipe` built in [step 4](development/step-4.md) (2026-12-04, [as built](#as-built-in-step-4-2026-12-04)).** The [Commands](#commands) table, the [Conventions](#conventions) and the [exit statuses](#exit-statuses) were corrected to the build on 2026-12-02; [As built](#as-built-step-3-2026-12-02) lists each place the build differs from the design, and keeps the design's table. The user's page is [documentation/command-line.md](../../documentation/command-line.md). The shared parts (tools, policy, runs, the runtime) are described in [New features: shared architecture](architecture.md). **Step 9 (2026-12-12 and 2026-12-13)** added `settings export` and `import`, `recipe run --folder` and `--allow-folder`, and the endings of a recipe's check: see [As built in step 9](#as-built-in-step-9-2026-12-13).

**One project.** This plan is one of seven that share an engine. A decision made here can change the other six, and a decision made in them can change this one. Read and revise it together with [the shared architecture](architecture.md), which lists [which decision touches which plan](architecture.md#how-the-decisions-connect).

## Summary

Everything Tureen does in a tab can be done from a terminal or a script, with the hosts, keys, models and collections already set up in the app:

```
tureen chat "Summarise this" < notes.txt
tureen decide --state "$(cat review.txt)" --question "tone=choice:positive,neutral,negative"
tureen image "A tureen of soup, watercolour" -o soup.png
tureen search "Project docs" "how are migrations ordered"
tureen run "Write a fairy tale, check it suits a six-year-old, illustrate it"
```

The command line is the thinnest frontend on the shared engine. A direct command is **one tool call** from the shared registry: `tureen chat` is `generate_text`, `tureen decide` is `decide`. `tureen run` starts the agent loop. Nothing is implemented twice, and every tool added later (an MCP server's tools, the OS tools) is reachable at once through `tureen tools call`. (The design's words. As built, `chat` is a run of kind `chat`, and `decide`, `image`, `search` and `models` are `tool` runs of one tool each: see [As built](#as-built-step-3-2026-12-02).)

It is built early for that reason: it tests the tool layer with no interface and no orchestrator in the way.

## Commands

**Cut on 2026-12-02:** `tureen run` is [WP-111](development/step-4.md#wp-111-tureen-run) and `tureen recipe` is [WP-116](development/step-4.md#wp-116-tureen-recipe); their options are **proposed** there. With no model named, `run` uses the role `orchestrator`. **As built in step 4 (2026-12-04):** both are built and in the table below; how they differ is under [As built in step 4](#as-built-in-step-4-2026-12-04).

**Corrected on 2026-12-02 to the commands as built** (`src/cli/`, one module a command, `names.COMMANDS` the one list). The design's table of 2026-11-25 is kept under [As built](#the-designs-table-2026-11-25). Every command is a client of the daemon: a run it starts, or plain calls.

| Command | Does | Underneath |
| --- | --- | --- |
| `tureen` | Opens the window, as before. `tureen --help` and `tureen --version` are the command line's. | — |
| `tureen chat [PROMPT]` | One turn of a chat, streamed. `--system TEXT`, `--image FILE`…, `--file FILE`…, `--schema FILE`, `--tool NAME`…, `--continue ID`; the model options and the run options. | A run of kind `chat` (`models/resolve` first for a host as typed or a role) |
| `tureen decide --state TEXT --question NAME=TYPE[:CHOICES]… [--criteria NAME=TEXT]… [--image FILE]…` | Prints one answer a line, `name: answer`. The model options and the run options. | A `tool` run of `decide` |
| `tureen image PROMPT [-o PATH] [--count N]` | Writes each image to a file and prints its path. The model options and the run options. | A `tool` run of `generate_image`, then `artifacts/read` |
| `tureen search COLLECTION QUERY [--count N] [--budget N]` | Prints the passages, each under a line naming its source. The run options. | A `tool` run of `search_collection` |
| `tureen models [--kind chat\|decision\|image\|embedding]` | Lists the models a command may use, by host. `chat` without `--kind`. The run options, refused with `--kind embedding`. | A `tool` run of `list_models`; for `embedding`, `hosts/list` and `models/list` |
| `tureen hosts list`, `hosts test [NAME]` | Lists the hosts; asks one, or each, whether it answers. `--json`. | `hosts/list`; `hosts/test` |
| `tureen tools list`, `tools call NAME [--args JSON\|@FILE\|-] [-o PATH]` | Lists Tureen's tools; calls one and prints its result's text. `--json` on `list`; the run options on `call`. | `tools/list`; a `tool` run |
| `tureen history list [--activity] [--kind KIND] [--limit N]`, `history show ID`, `history export ID [--format markdown\|json] [-o PATH]` | Lists the window's sessions, or the activity; prints one turn by turn; writes one out. `--json` on `list` and `show`. | `sessions/list`; `sessions/get`, `sessions/read`, `artifacts/read`; `sessions/export`, `artifacts/read` **Step 9 (noted on 2026-12-13):** `history export` follows the window's export: Markdown has current turns only, JSON every message, one of a replaced turn marked `"replacedBy"` ([WP-225](development/step-9.md#wp-225-replaced-turns-in-the-chat-and-the-export)). `history show` prints a replaced turn as any other, unmarked ([left open](development/step-9.md#left-open), row 15). |
| `tureen collections list`, `create NAME --host NAME --model NAME`, `add COLLECTION FILE…`, `build COLLECTION`, `delete COLLECTION [--yes-delete]` | Manages the library's collections. `--json` on `list` and `create`. | `collections/list`; `collections/create`; `artifacts/write`, `documents/extract`, `documents/import`; `collections/build` and each document's embedding job; `collections/delete`. Jobs followed with `jobs/get` and `jobs/list`, stopped with `jobs/cancel` |
| `tureen settings list [--profile P]`, `settings get KEY [--profile P]` | Prints settings' values and where each comes from, for the `cli` profile unless `--profile` names `tab`, `mcp` or `agent`. `--json`. | `settings/get` **Step 9 (noted on 2026-12-13):** also `settings export [-o FILE]` (`settings/export`, `artifacts/read`) and `settings import FILE [--json]` (`artifacts/write`, `settings/import`), [WP-229](development/step-9.md#wp-229-export-and-import-in-the-window-and-the-command). |
| `tureen rules list` | Prints the remembered answers to approvals, in Preferences' words. `--json`. | `rules/list`, with `tools/list` and `hosts/list` for the words |
| `tureen run [PROMPT] [--tools NAMES\|all\|none] [--system TEXT] [--max-turns N]` | An agent's run: the orchestrator works on the task with Tureen's tools; the answer printed whole once it completed, each turn and call on standard error. The model options and the run options (`--ask-window` among them), not `--no-log`. Added in step 4. | A run of kind `agent` (`models/resolve` or `roles/list` first) |
| `tureen recipe list`, `show NAME`, `run NAME\|FILE [--file\|--name] [--var NAME=VALUE]… [--explain]`, `import FILE [--dry-run]`, `export NAME [-o PATH]` | Lists, shows, runs, imports and exports recipes. `run` takes the run options, not `--no-log`, and no model options; `--json` on `list`, `show`, `import` and `run`. Added in step 4. | `recipes/list`, `recipes/get`, `recipes/check`, `recipes/import`; a run of kind `recipe` **Step 9 (noted on 2026-12-13):** `run` also takes `--folder PATH` and `--allow-folder PATH` (repeatable, with `--folder`), for a recipe for the New Agent alone, by `tureen run`'s own code ([WP-230](development/step-9.md#wp-230-a-recipe-for-the-new-agent)). |
| `tureen complete WHAT [PREFIX]` | Hidden, in no help: the names a shell's completion offers, for `hosts`, `collections`, `tools`, `sessions`, `settings`, and since step 4 `chat-roles`, `decision-roles`, `image-roles`, `recipes` and `variables RECIPE`. | Read calls to a daemon already running; never starts one |

**Not built:** `tureen mcp` (step 5; cut on 2026-12-04 as [WP-130](development/step-5.md#wp-130-the-bridge-and-the-start-time), a relay that does not go through the command line's parser or its client). `tureen run` and `tureen recipe` were built in step 4 (corrected on 2026-12-04). Nothing changes a host, a setting or a rule from a command: those are the window's. **Step 9 (noted on 2026-12-13):** one command now changes settings: `tureen settings import` sets at once the three `notify.*` switches a file names and leaves every other change (other settings, rules, allowed models, roles, hosts, servers, folders) waiting for confirmation in the window ([WP-228](development/step-9.md#wp-228-import-what-is-applied-and-what-waits), [WP-229](development/step-9.md#wp-229-export-and-import-in-the-window-and-the-command)). There is still no `settings set`.

The named commands are not conveniences over `tureen tools call` with the tool's schema as their options: each has options of its own, and `chat` is not a tool call at all.

## Conventions

**Corrected on 2026-12-02 to the build.** What the design said and the build changed is listed under [As built](#as-built-step-3-2026-12-02).

- **Choosing a model** (`chat`, `decide`, `image`; `src/cli/model_options.py`). `--host NAME --model NAME`, or `--role NAME` for a bound role. Host names can contain spaces and model names contain `:` and `/`, so they are two options, not one joined string. A host is named by its id, its name (case aside) or its short name; the command resolves nothing the daemon can: the tools find the host, and a chat's target is found by `models/resolve`. `--model` alone is that model on the default host. `--host` without `--model`, and `--role` with either, are bad arguments. With neither, `chat` uses the setting `default_model` of the `cli` profile on the default host, and with none it says how to name a model and sends nothing (status 2); `decide` and `image` use their tool's own role, `judge` and `illustrator`. `collections create` takes a `--host` and `--model` of its own, both required: the host's embedding model.
- **Input.** `chat`'s prompt is the argument, standard input, or both; standard input is read whenever it is not a terminal. With both, the piped text comes first, then a blank line, then the argument, as in `llm`, so that `cat notes.txt | tureen chat "Summarise this"` reads naturally to the model. `--image FILE` sends an image (in `chat` a PNG, JPEG, GIF or WebP by its bytes; in `decide` up to eight); `--file FILE` in `chat` puts a UTF-8 text file in the prompt under a line naming it. A command reads every file itself and sends bytes: a regular file, at most 64 MiB (50 MiB for `collections add`), refused in words before anything is sent.
- **Output.** The answer goes to standard output as it arrives; `--no-stream` prints it whole at the end. Everything else goes to standard error after `tureen: `, so a pipe gets only the answer: `--trace` adds the reasoning, each tool call and its result; tokens and cost are printed there when it is a terminal, or with `--trace`. A table is fitted to a terminal's width, or a row a line with tab-parted cells in a pipe. Text from a model, a tool, a host or the daemon is cleaned of control and direction marks on a terminal and always on standard error, later lines indented; a pipe gets the answer as written.
- **`--json`** is the one stable form; plain output is for people.
  - **A command that starts a run** prints the run's [events](architecture.md#runs-and-events), one JSON object a line, as they came: AG-UI's, bare, without the envelope and the number the socket adds ([specification](engine-protocol.md#the-envelope); decided on 2026-11-27), the passing pieces among them. A run that stopped to ask and was answered is more than one stretch, so more than one `RUN_STARTED` … `RUN_FINISHED`; the output ends with the last stretch's `RUN_FINISHED` or `RUN_ERROR`. A run rejected before it started prints none. The run's id is on standard error as `tureen: run ID`, with `--json` or `--trace`.
  - **A command that makes plain calls** prints the call's result as one JSON object: `hosts test` gives `{"results": [...]}`, `history show` `{session, runs}`, `models --kind embedding` `{hosts, unavailable}`. `collections add`, `build` and `delete` and `history export` take no `--json`.
- **The run options**, on every command that starts a run (`chat`, `decide`, `image`, `search`, `models`, `tools call`; `src/cli/options.py`): `--json`, `--trace`, `--no-stream`, `--yes CLASS` (`paid`, `read`, `write` or `network`, as often as wanted; `execute` and anything else are refused), `--save` (keep the session in the history) and `--no-log` (keep nothing). `--save` and `--no-log` are not given together, and `--no-log` is refused with `--continue`. **As built in step 4 (2026-12-04):** `run` and `recipe run` take them too, with `--no-log` refused (status 2); every run option gained `--ask-window` (the request's `askWindow`), with which a run with no terminal waits for the window's answer for `approval.wait_seconds`.
- **Files out.** `-o` (`image`, `tools call`, `history export`) names a file, or a folder: one that exists, or a path ending in `/`. Without it `image` writes to the current folder when standard output is a terminal, and otherwise asks for `-o` before anything is sent; `tools call` prints the file's handle; `history export` prints to standard output. A file is named by `-o` or by the command (`tureen-image-<date>-<time>.<ext>`), never by a tool or a model; it is never written through an existing file or link, and a taken name is numbered (`name-2.png`). Paths are printed on standard output, or on standard error with `--json`. A file being written when the command is stopped is removed. **Step 9 (noted on 2026-12-13):** `settings export -o` too: a folder gets `tureen-settings.json`, a name taken is numbered.
- **Structured replies.** `tureen chat --schema FILE` asks for JSON matching a schema. The daemon checks the schema before any host is asked (status 2 for one that is not a schema) and checks the reply; the command prints the reply as it came, and when it does not fit, or the chat ended with no reply to check, says so on standard error and ends with status 1.
- **Exit statuses.** [Below](#exit-statuses).
- **Stop.** The first Ctrl+C, terminate or hangup sends `CancelTask` and waits for the run to end (35 s at most), then ends with 128 and the signal (130, 143, 129). A second ends the command at once. `collections` stops its jobs with `jobs/cancel` the same way. A signal its starter ignored (`nohup`) stays ignored.
- **Words.** Every string a person reads is translated, `--help` included; the messages `argparse` composes itself (an unknown option, a missing argument) stay English, as do most of the engine's refusals and a tool's own words. A first word that is no command is status 2: a lower-case word is an unknown command, anything else a question, and the message names `tureen chat`.

### Exit statuses

Proposed on 2026-12-01 for [WP-83](development/step-3.md#wp-83-running-a-run-from-a-command), and **built as below** (`src/cli/statuses.py`, `runner.status_of`); corrected on 2026-12-02.

| Status | When | A `tool` run's ending |
| --- | --- | --- |
| 0 | Done. A run that completed as a signal came is 0. | |
| 1 | The request failed: the host, the model, a tool that raised, a reply that does not fit its schema or a chat with no reply to check, a host that did not answer (`hosts test`), a file not added or a document not ready (`collections`), a run whose session was deleted, a closed standard output. | `error` |
| 2 | Bad arguments, found by the command or by the daemon before the run starts; a run rejected with no code. | `invalid` (not reachable from `tools call`: the daemon rejects an unknown tool or unfit arguments before the run starts) |
| 3 | Refused: by the policy, by an answer, by nobody being there to ask, by a model not allowed (a rejection with the code `refused`), or because the command was started by Tureen's agent. | `refused`, `nobody`, `rejected`, `unanswered` |
| 4 | A limit was reached: the run's tool calls or budget, a chat's tool rounds. Since step 4: `run`'s turns, and a `run` or `recipe run` that was stuck (`stuck`) or whose model's context was full (`contextFull`). | `limit` |
| 5 | The background service could not be reached, started or taken over, or was lost during the run: no runtime folder, another version in use or later, a start that failed. | |
| 130 | Stopped with Ctrl+C, or the run was stopped from elsewhere (the window's Stop). | |
| 128 + N | Stopped by signal N: 143 for a terminate, 129 for a hangup. | |

**As built in step 4 (2026-12-04):** for `run`, a question nobody answered is 3. For `recipe run`, a step that could not be filled or did not fit its tool (`invalid`) and an answer that does not fit the recipe's `result` (`result`) are 1, not 2: the answer is still printed; a refused or unanswered step is 3; a limit is 4, with "Its result was not checked". `--explain` is 0 when the recipe could run and 2 when not. **Step 9 (noted on 2026-12-13):** no new status. `settings import`: 0 when applied or waiting, 2 for a file refused or over 1 MiB or with no room for another waiting import, 3 for a command the agent started. `settings export`: 0, 2 for a bad `-o`, 1 where the file could not be written. `recipe run`: 2 for a recipe for the New Agent with no `--folder` and for a Conductor's recipe given one; 3 for a folder not granted with no terminal or answered no; 1 for a failed check (the code `check`), also where the check did not run because nobody was there ([left open](development/step-9.md#left-open), row 31).

`tureen daemon` has statuses of its own with some of the same numbers; they are another program's and are not changed.

### What others do

- **Output forms.** goose offers `text`, `json` (one object at the end, with messages, token counts and cost) and `stream-json` (one event per line). Codex's headless command emits one event per line with names such as `thread.started`, `item.started`, `item.completed` and `turn.completed`. Both shapes support `--json` here being the event stream, which in Tureen's case is AG-UI's; a final-summary form is worth adding for scripts that want one object.
- **Looking before running.** goose has `--explain` (what a recipe does and needs) and `--render-recipe` (the recipe with variables filled in, not run). Both are cheap and useful for `tureen recipe`.
- **One engine.** In both projects the command line runs the same engine as the desktop app, embedded in the command's own process. Tureen's commands run the same engine too, but as clients of the [daemon](#how-it-starts), not by embedding it. See [What other projects did](architecture.md#what-other-projects-did).

## Approval

**Decided on 2026-12-02,** for [step 4](development/step-4.md#wp-108-who-answers-and-waiting-alone): the table's middle row happens only when the command asks for it, with an option **proposed** as `--ask-window`. **As built in step 4 (2026-12-04):** the option is `--ask-window`, on every run option set; the request field is `askWindow`, taken from a `command` client only. The command says what it asks and until when it waits; with no window open and no notification that can be sent, the question is closed at once (status 3). A terminal and `--ask-window` together: either may answer, the first by generation. A run whose command has gone carries on. Without it a command with no terminal is refused at once, as built. With it the run waits for the window, or a notification, for `approval.wait_seconds`. An answer is taken from a window or from the command that started the run, and from no other client.

The command line uses the `cli` profile of the shared [policy](architecture.md#policy).

| Where it runs | What happens when a call needs approval |
| --- | --- |
| On a terminal | A prompt on stderr: the tool, the host and model, whether it is paid; **y**, **n**, or **a** to remember for this run. Underneath, the stretch has ended with an interrupt, and the command's answer starts the next one. |
| Not on a terminal, a window attached | The window shows the approval card and a notification. Nothing special is needed for this: the daemon asks every attached client, and the window is one. |
| Not on a terminal, nobody to ask | Refused, exit code 3, with a message naming the option that would allow it. |

This is how the others behave. Codex's headless command rejects anything that needs a person and suggests a policy that doesn't; goose stops with "require an interactive terminal". Neither approves silently.

`--yes paid`, `--yes write` and so on allow a risk class for one invocation. Decided on 2026-11-27: the classes are `paid`, `read`, `write` and `network`. There is no option that allows everything, and none that allows `execute`: in aider, the switch that answers yes to every question answers no to running commands. `--trace` prints each tool call and result to stderr.

**As built in step 3 (WP-82, WP-84; 2026-12-02).** The first row is built, with the question written to the terminal device (`/dev/tty`) and its answer read from there, not from standard error and standard input; a terminal is standard error a terminal, `/dev/tty` opening, and the command in the foreground there. The keys are fixed letters: **y** once, **a** for the rest of this run, **n** no (Enter alone and Ctrl+D are no), and **c** and **f** for the limit's question; a call asked every time offers **y** and **n** alone. Keys typed before the question are dropped. The middle row is step 4's. The third row is built: no `canAnswer` is sent, the daemon refuses at once, and the command adds a line naming the `--yes` class, or the **Always Allow** rule, that would have let the call run, or saying that the call needs a terminal; exit 3. The call the user typed runs unasked only when its class is `paid`, `network` or `read`, and only the first call of a `tool` run equal to the request is typed; a typed `write` or `execute` call is decided as any call. `--yes` is in `src/cli/options.py`: `execute` is refused there and by the daemon.

**Decided on 2026-12-01:** the call the user typed is not asked about, paid or network; refusals, `deny` rules, allowed models and limits hold, and a private address still asks. A call a model chooses (a chat's tool, later `tureen run`) goes to the terminal's prompt. With no terminal it is refused at once, exit 3; the table's middle row, asking in the window, is step 4's. A terminal's answers are yes, no and for this run, and write no rule (my reading, not asked). The sentence that follows is the earlier wording. A direct command names its model on the command line, and that is the user's own choice, so the default for `cli` is to ask about nothing for the Tureen tools. Approval matters for `tureen run`, where a model chooses.

## How it starts

`src/tureen.in` loads the resource bundle and calls `main.main`, which builds the `Adw.Application`. `TureenApplication` takes no command-line options today.

With a subcommand, the launcher instead calls a `cli.main` that never imports Gtk or Adw. Not importing GTK keeps startup short and lets commands run with no display.

A command is a **client of the daemon**. The [process model](architecture.md#process-model) was decided on 2026-11-27: one engine, in a background daemon, for the window and every command alike. The decision is recorded in [Decisions: Process model](decisions/process-model.md). For a command that means:

1. It connects to the daemon's socket in the runtime folder.
2. If nothing answers, it starts `tureen daemon` as a detached child, waits for the socket, and connects.
3. It sends its request, reads the run's events, and exits when the run ends. The daemon exits a few seconds after its last client has gone, so commands run one after another share one.

`tureen daemon` is itself a subcommand of the same launcher. It starts the [runtime](architecture.md#runtime) and a `GLib.MainLoop`, and never imports Gtk or Adw either.

What the command line needed from the decision, and how it is met:

- **To work with the app closed and with no display**, for SSH, cron and CI. The daemon needs a socket and nothing else: no session bus and no display. Where there is no runtime folder at all, as may be the case from cron, the command runs the engine in its own process for its own lifetime, holding the daemon's lock so that it is still the only engine. What a session-less shell really has is still to be measured (D11).
- **To be safe beside the open app.** There is one writer, the daemon. A command never opens the database for writing and never migrates it.
- **To start quickly.** A command attaching to a running daemon opens no database and loads no providers. One that has to start the daemon first pays for that once. Both times are to be measured (D5). Part of the second was measured in D4 on the slowest machine: importing the runtime (`tureen.app_context`) takes 0.3 s natively and 0.5 s in the Flatpak, without loading Gtk or Adw. Importing GLib and Gio alone takes 0.16 s and 0.2 s. A daemon that also parses MCP with `mcp-types` would take about 0.44 s and 0.6 s longer to start ([D4 results](experiments/d4/results.md)).
- **To carry its own surroundings.** The daemon's working folder and environment are not the command's, so a request carries the working folder and the variables that matter.

A command and the daemon may be different versions just after an upgrade. They check on connecting; the rule proposed is in [Process model](decisions/process-model.md#pm7-the-daemons-life).

### Keys without a keyring

**Decided on 2026-12-01:** step 3 offers none of the ways below. A locked or absent keyring is an error that says which it is. A key by variable or file is a later package, after D6 is measured on a real headless login.

API keys are in libsecret. Over SSH or from cron there may be no unlocked keyring, and the lookup fails. Options:

| Option | Notes |
| --- | --- |
| An environment variable per host, such as `TUREEN_KEY_OPENROUTER` | The usual answer for scripts and CI. The name comes from the host's name. |
| `--key VALUE` | For one invocation. Visible in the process list. |
| `--key-file FILE` | Keeps the key out of the environment and the process list. |
| Fail with a clear message | The least to build; always the fallback. |

Whichever are offered, the order is fixed and documented, as `llm` does: the option, then the keyring, then the environment. A key is only ever sent to the host it was stored for.

Hosts that need no key (Ollama, LM Studio) are unaffected.

### Sessions

**As built in step 4 (2026-12-04):** as decided below. A command's `run` and `recipe run` make an `agent` session in the activity (origin `cli`), which `history list --activity --kind agent` lists and the window's Activity window shows; `--save` keeps it in the history, where the Agents section lists it; `--no-log` is refused (status 2). `history show` names a recipe's run and its steps.

**Decided on 2026-12-02:** `tureen run` and `tureen recipe run` are recorded in the activity record like every command; `--save` puts the run in the Agents history, and `--no-log` is refused for both, so a run can always be looked at. This replaces "`tureen run` always saves its run" below. The window shows the record in an [Activity window](development/step-4.md#wp-112-the-activity-window).

**Decided on 2026-12-01,** for step 3: a command's session is marked `cli`, kept out of the window's sidebar, listed by `tureen history list --activity`, and removed after 30 days (a setting) along with old tool runs. `--save` moves it to the history; `--no-log` removes it when the command ends. The window's own activity list is step 4. Built in [WP-88](development/step-3.md#wp-88-the-activity-record), with two differences: `--no-log` and `--save` are the request's `keep` (`none`, `history`), carried out by the daemon, and an unkept session is deleted once its run has ended **and** the command's connection has closed (or at the daemon's next start); and the sweep spares a session saved to the history and one with a run working or waiting. The settings are `activity.record_commands` and `activity.keep_days`, under "Command Line" in Preferences.

`llm` takes the opposite default to the one below: it logs every call to SQLite unless told not to, and `-c` continues the most recent conversation. That is worth weighing, since a log is what makes `-c` and later search possible; it is an [open question](#open-questions).

Decided on 2026-11-27 (C22): every command is recorded in the activity list, apart from the history, unless `--no-log` or the setting says otherwise; `--save` puts it in the history. The earlier plan follows. By default a direct command saves nothing: it is a question and an answer. `--save` records it as a session that appears in the window's history, and `--continue ID` adds to a saved chat. `tureen run` always saves its run, since a run without a record can't be inspected or reverted.

### A command started by an agent

Decided on 2026-11-27 ([C38](decisions/process-model.md#c38-telling-a-frontend-from-a-command-the-agent-started)): a `tureen` command that a run's own shell started is read-only. It can list and show, and it cannot start a run, answer an approval or change a setting; it exits with code 3 and a message saying why. The daemon tells by which process connected, not by anything the command says.

**As built ([WP-89](development/step-3.md#wp-89-history-settings-and-rules), 2026-12-02).** The server refuses every call that is not of the Read class to a marked connection, with `ClientNotPermittedError` and `data.reason` `marked`, and every command says so in one sentence and ends with status 3. `tools list`, `hosts list`, `hosts test`, `history list` and `show`, `settings`, `rules list`, `collections list` and `models --kind embedding` work; `chat`, `decide`, `image`, `search`, `models` of the other kinds, `tools call`, `history export` and the other `collections` commands are refused (`search` and `models` because they are runs, though they only read). `hosts test` and `models --kind embedding` let such a command have the daemon ask the hosts. `collections delete` on a terminal asks for the name again before the call is refused. **Step 9 (noted on 2026-12-13):** `settings export` works for a command the agent started (`settings/export` is a Read call); `settings import` is refused with status 3.

### Flatpak

Decided on 2026-11-27: the published Flatpak's manifest is unchanged ([A8](decisions/containment-and-flatpak.md#the-decision)), so nothing here changes.

The command is `flatpak run io.github.jackrabbithanna.Tureen chat …`. The documentation would suggest a shell alias. The Flatpak's database is under `~/.var/app/`, so a Flatpak and a native install do not share hosts or sessions.

**As built (WP-91, 2026-12-02).** The user's documentation gives the alias. The man page and the completion scripts are installed by a native build only; the Flatpak's manifest still removes `/share/man`. The Flatpak has no access to the user's files, so a path a command is given resolves inside its sandbox. Whether the approval question works inside the Flatpak (its `/dev/tty`) is not known: nothing was tested there, and the user's page makes no claim.

## Phases

1. **Direct commands:** the launcher split, `cli.py` as a client of the daemon, `chat`, `decide`, `image`, `search`, `models`, `hosts`, `tools`, `--json`, exit codes, the terminal approver. Tests run commands against the fake hosts in `tests/provider_fixture.py`.
2. **Runs:** `run`, `recipe`, `history`; `--save` and `--continue`.
3. **Collections:** `collections` subcommands, with progress for building.
4. **Polish:** shell completion for bash, zsh and fish (hosts, models and collections completed from the database), a man page, `documentation/command-line.md`.

`tureen mcp` belongs to the [MCP server](mcp-server.md) plan. Phase 1 is step 3 of the [build order](architecture.md#build-order). **Changed on 2026-12-01:** step 3 is all four phases without `run` and `recipe`, cut into [packages](development/step-3.md). Phase 4's completion asks the daemon for names and never reads the database.

**Decided on 2026-12-04, for step 6:** `tureen tools list` and `tureen tools call server__tool` reach an outside server's accepted tools, and a call typed this way is not asked about, as for Tureen's own tools ([decision 6](development/step-6.md#decided-on-2026-12-04)). Servers are added in the window only; no command changes the list.

**Decided on 2026-12-05, for step 7:** `tureen run --folder PATH` gives a run a working folder and the OS tools; it is never implied by the current directory. A folder not yet granted is asked about on the terminal for that run and refused with no terminal. A typed `tureen tools call` of an OS tool, `shell` included, is not asked about; the blocked list still refuses, and a typed `shell` needs `--folder` (**proposed**) ([WP-184](development/step-7.md#wp-184-the-command-line)).

**Built on 2026-12-01 and 2026-12-02** (WP-80 to WP-91): phases 1, 3 and 4 whole, and phase 2's `history`, `--save` and `--continue`. Commands are tested against `tests/daemon_child.py --app`, not `tests/provider_fixture.py` alone. Completion offers hosts, collections, tools, sessions and settings from a daemon already running, and never starts one; it leaves out models (listing them may make the daemon ask a host) and user-defined roles (no Read call lists roles).

## Open questions

**After step 3 (2026-12-02).** Each question below, as the build left it:

- **C20, interactive chat:** settled as built. There is no `-i`; `chat --continue ID` gives a follow-up (WP-87).
- **C21, a bare question:** settled as built. A first word that is no command is status 2, and a question's message names `tureen chat` (WP-80).

  **Proposed on 2026-12-06, for step 8:** one word is not a command and goes to the window, as a link does: `tureen quick-ask`, which opens quick ask and takes no arguments ([WP-210](development/step-8.md#wp-210-the-quick-ask-command)). **Built on 2026-12-11** as proposed; with anything after it, the command line refuses it.
- **C22, saving by default:** settled as built. A command's session is kept in the activity record unless `--no-log` or `activity.record_commands` says otherwise, and `--save` keeps it in the history (WP-88).
- **C23, calls from outside the window in the history:** settled as built for commands. The sidebar, its suggestions and the window's search show origin `window` only; `history list --activity` lists the rest; the sweep removes them after `activity.keep_days`. The window's own activity list is step 4.
- **C24, short host names:** settled as built. `--host` takes a host's id, name (case aside) or short name, in that order, and `hosts list` shows the short name (WP-85).
- **C25, the stable form:** settled as built. `--json` is the one stable form: a run's events one a line, a plain call's result as one object (WP-83, WP-85).
- **C26, managing hosts:** settled as built. `hosts list` and `hosts test` only; `settings list` and `get` and `rules list` read; nothing writes a host, a setting or a rule. **Step 9 (noted on 2026-12-13):** `settings import` is the one command that writes a setting, the three `notify.*` switches; whatever else a file holds waits for the window.
- **C38, a command the agent started:** settled as built: marked by descent and refused every call but the Read class, with `data.reason` `marked` and status 3 (WP-89). Two things the build left are listed in [step 3's left open](development/step-3.md#left-open): a marked command can still have the daemon ask the hosts, and `clientInfo.kind` is still the client's own claim.
- **B5, scheduling:** still open: `tureen run` is step 4's. **On 2026-12-02:** B5 itself was decided on 2026-11-27 (no scheduler); what was open is the documentation of cron and systemd timers, which is [WP-116](development/step-4.md#wp-116-tureen-recipe).
- **Inside the process model:** D5's start-up times for a command are now measured on one machine ([WP-92](experiments/wp92/results.md)); D11's real SSH, cron and lingering cases are still open.
- **Translated output:** settled as built. Everything on standard error and `--help` is translated; `--json`'s names and values are not; `argparse`'s own messages, most of the engine's refusals of a request or a call, and a tool's words stay English.

**Decided on 2026-12-01:** with no runtime folder a command looks for `/run/user/<uid>` and otherwise stops with a message; it never runs the engine itself, which sets aside the "No display" point under [How it starts](#how-it-starts). A newer command takes over only an idle older daemon. `tureen settings import` and `export` are not in step 3: their calls are not built. **Step 9 (noted on 2026-12-13):** `tureen settings export` and `import` were built in step 9 ([WP-229](development/step-9.md#wp-229-export-and-import-in-the-window-and-the-command)), over `settings/export` ([WP-227](development/step-9.md#wp-227-the-settings-file-and-its-export)) and `settings/import` ([WP-228](development/step-9.md#wp-228-import-what-is-applied-and-what-waits)).

Decided on 2026-11-28: `tureen settings import` applies plain values and leaves policy values waiting for confirmation in the window; the exported file holds no secrets. See [Settings storage](decisions/settings-storage.md#still-open). **Decided on 2026-12-11:** only plain settings are applied by the command; rules, allowed models, limits, role bindings, hosts, MCP servers and folder grants wait for the window ([step 9](development/step-9.md#wp-229-export-and-import-in-the-window-and-the-command)). `tureen recipe run` gains `--folder` for a recipe for the New Agent ([WP-230](development/step-9.md#wp-230-a-recipe-for-the-new-agent)). **As built in step 9 (2026-12-12):** stricter than decided, by the user's decision of that day: only `notify.approval`, `notify.reply_finished` and `notify.run_finished` are applied by the command; every other setting waits with the rest. The command prints "Applied" and each setting, then how many changes wait for confirmation in Tureen's window and each of them, or that the file changes nothing here. A waiting import is kept in the background service's memory alone: made with no window open, it is gone when the service ends by itself some thirty seconds later ([left open](development/step-9.md#left-open), row 23).

Decided on 2026-11-27, when every open question was gone through:

- **Interactive chat (C20):** none. The window is the place for conversations; `--continue` gives a follow-up.
- **A bare question (C21):** an error that suggests `tureen ask`. A subcommand is always required. Noted on 2026-12-01: the command is `tureen chat`, so that is what the error names.
- **Saving (C22, C23):** every command is recorded in an activity list of its own, apart from the history. `--save` moves one into the history; `--no-log` and a setting switch recording off. This replaces "saves nothing unless asked" under [Sessions](#sessions).
- **Hosts (C26):** `tureen hosts list` and `test`. Adding, changing and removing are done in the window. `--host` takes a host's short unique name (C24), shown by `tureen hosts list` and editable in the window. `tureen settings list` and `get` exist too, read-only.
- **Output (C25):** only `--json` is a stable format. Plain output is for people.
- **Scheduling (B5):** a systemd timer or a cron line running `tureen run`, documented here when the command exists.

The questions as they stood:

- **Inside the process model,** which is decided: what a shell with no session has (D11), and the start-up times (D5). See [Decisions: Process model](decisions/process-model.md#still-open).
- **Interactive chat** (`-i`): worth having, or is the window the place for conversations?
- **A default command.** In `llm`, a bare prompt is a chat (`llm "question"`). For Tureen, `tureen` alone opens the window; should `tureen "question"` be `tureen chat "question"`, or is that too easy to trigger by mistake?
- **Save by default?** Nothing saved unless asked (this draft), or everything logged unless switched off (`llm`)? Whether what is saved appears in the window's history is a separate question; see [Decisions: Sections, names and where tools run](decisions/sections-names-and-tools.md#ui5-calls-from-outside-the-window-c23).
- **One-letter host names.** Should hosts get an optional short id for typing, beside their display name?
- **Translated output.** Messages on stderr are translated; `--json` field names and values never are; they are AG-UI's. Is plain stdout text for `decide` and `models` a stable format, or only `--json`?
- **Managing hosts** (`hosts add`, setting keys) from the command line, or only in the window?

## As built in step 9 (2026-12-13)

What step 9 added to the command line, each in the words of [its page](development/step-9.md); `documentation/command-line.md` is what a person reads.

- **`tureen settings export [-o FILE]`** prints Tureen's settings file, or writes a new file; "Written: …" and that no key or other secret is in the file go to standard error. **`tureen settings import FILE [--json]`** applies the three `notify.*` switches and lists what waits for confirmation in the window ([WP-229](development/step-9.md#wp-229-export-and-import-in-the-window-and-the-command), `5856e92`).
- **`tureen recipe run --folder PATH [--allow-folder PATH]…`** for a recipe for the New Agent ([WP-230](development/step-9.md#wp-230-a-recipe-for-the-new-agent), `43a0392`). `--explain`, `recipe show` and `recipe import` say that the recipe works in a folder and, with a check, which command runs when the run ends; `--explain` with a folder no grant holds says it would be asked about on a terminal. `--yes` never answers a check's command ([WP-231](development/step-9.md#wp-231-a-recipes-check), `0373972`).
- **In the Flatpak** a run or a recipe's run that names the workspace with `--folder` or `--allow-folder` makes it where it is not there yet, and the terminal asks whether to grant it for that run alone ([WP-237](development/step-9.md#wp-237-what-the-flatpak-showed), `311975d`).
- **`history export`** leaves replaced turns out of Markdown and marks them in JSON ([WP-225](development/step-9.md#wp-225-replaced-turns-in-the-chat-and-the-export), `52a1bc6`).
- **`--trace`** no longer drops a command's last output line that has no newline, and a diff's header has no double slash ([WP-221](development/step-9.md#wp-221-small-faults), `e893d9a`).
- **A run the background service closes because it is told to end** (SIGTERM or SIGINT, as at a logout) is failed with the code `interrupted`, where it was cancelled ([WP-237](development/step-9.md#wp-237-what-the-flatpak-showed)).
- **Not built:** Run Again and Edit of a chat's turn from the command line (step 9's decision 5); `history show` marking a replaced turn; a revert from the terminal.

## As built in step 4 (2026-12-04)

`tureen run` ([WP-111](development/step-4.md#wp-111-tureen-run)) and `tureen recipe` ([WP-116](development/step-4.md#wp-116-tureen-recipe)), read against `src/cli/run.py` and `src/cli/recipe.py` at `f6e7132`. Where the build differs from the proposals:

- **`run`'s answer is printed whole** once the run completed (the task's `text#1`), never streamed; `--no-stream` changes nothing. Each turn, each call that ended and a summary of earlier work are said on standard error.
- **`--tools`** takes names, `all` (every tool `tools/list` gives) or `none`; empty is refused. Without it, the preset's own (all of Tureen's tools).
- **`--system` is text only,** in place of `agent.system_prompt`, as `chat`'s.
- **`--max-turns`** may only lower `limits.max_turns` of the `cli` profile: above it is refused, status 2, by the command and by the daemon; equal is allowed.
- **With no model named** the command asks whether the role `orchestrator` is bound first; unbound is status 2 in words. A model that cannot call tools is refused before sending unless `--tools none`. A role with no model asked for during the run is never asked from a command: the call ends with the tool's words.
- **`recipe run` has no `--host` or `--model`:** the player takes no target; a prompt recipe needs `orchestrator` bound, from the recipe or the window.
- **`recipe run`'s argument** is a file when it is one, ends in `.json` or holds a path separator; `--file` and `--name` force it. A kept recipe is sent by id; a file's document is carried and not kept. `--var NAME=VALUE` once each, a file as `@PATH` (at most 64 MiB, sent with the run).
- **Before sending** (status 2): `--no-log`, the checks' findings for the `cli` profile, a tool the recipe needs that is switched off, a prompt recipe's unbound orchestrator, a missing or mistyped variable named.
- **`--explain`** prints the steps with the variables filled, or the prompt; the tools; every limit and approval setting a command has, marking those the recipe sets ("set by the recipe; was …"); the roles; and whether it could run. It starts nothing. `recipe export` and `--explain` are Read calls, so a marked command may use them; `import --dry-run` is a Write call and is refused it.
- **Statuses:** see [Exit statuses](#exit-statuses).
- **A recipe's step calls are not typed:** each is asked about as a model's call is; `--yes` is read before a recipe's tightened approval, by design.
- **Completion** offers roles, recipes and a recipe's variables, from a daemon already running. The zsh and fish scripts were not run (neither shell is in the sandbox).
- **Scheduling** with cron and a systemd user timer is documented in `documentation/command-line.md`; cron's environment, a timer while logged out and lingering are unmeasured (D6, D11).
- **Not built:** `--continue` for `run`, a summary form of `--json`, `--host`/`--model` for `recipe run`, running a recipe in an existing session, editing a recipe from a command.

## As built (step 3, 2026-12-02)

Step 3 built this page's design as [WP-80 to WP-91](development/step-3.md#the-packages), read against `src/cli/` at `b7a3850`. Each place the build differs from what the design said, in a sentence:

- **`chat` is a run of kind `chat`,** not a call of `generate_text`, and has no `-i`. `decide`, `image`, `search` and `models` are `tool` runs of one tool each, started as `tools call` starts one.
- **The named commands have options of their own,** not the tool's schema properties: `decide --question NAME=TYPE[:CHOICES]` and `--criteria NAME=TEXT` (what is asked of a question; added on 2026-12-02, [WP-117](development/step-4.md#wp-117-decides-criteria)), `image --count`, `search --count` and `--budget`, `chat --system`, `--tool` and `--continue`.
- **Commands the design did not have:** `settings list` and `get`, `rules list`, the hidden `complete`, `models --kind embedding` (plain calls, no run), `tools call -o`, and `collections delete --yes-delete`.
- **The call the user typed runs unasked only when its class is `paid`, `network` or `read`,** and only the first call of a `tool` run equal to the request is typed; a typed `write` or `execute` call is decided as any call, and an address on this computer or the local network is still asked about.
- **A terminal's answer writes no rule:** the daemon offers a run of the `cli` profile once, for this run, and no (`policy.TERMINAL_OPTIONS`), so "a" means the rest of this run and no more.
- **The question is written to the terminal device and read from it,** not standard error and standard input; a command in the background sends no `canAnswer`.
- **With no terminal, the middle row of the approval table is not built:** the daemon refuses at once and the window is not asked (step 4).
- **`--no-log` is the daemon's** (`keep: none`): the session is deleted once its run has ended and the command's connection has closed, or at the daemon's next start; it is refused with `--continue`. `--save` is `keep: history` and does not use `sessions/update`.
- **With no model option, `chat` uses the setting `default_model`,** which has no row in Preferences and which no command can set, so the command says how to name a model, not how to set a default; `decide` and `image` use their tool's role instead.
- **A host as typed is found by the daemon,** not the command: an unknown host or a role with no binding is the run's failure (status 1, in the tool's English words) for `decide` and `image`, and bad arguments (status 2) for `chat`, whose target `models/resolve` finds before the run.
- **`--file` in `chat` is UTF-8 text put in the prompt** under a line naming it; only images are sent as attachments, and an image is told by its bytes. `decide --image` does not check the bytes.
- **`--schema` prints the reply as it came,** not "the validated JSON": the daemon checks the schema before any host is asked and checks the reply, and a mismatch is status 1.
- **`--json` of a plain call is the call's result as one object;** only a run prints events.
- **The exit statuses gained 5** (no service, or lost during the run) **and 128 + N** for a stop by another signal; 130 is also a run stopped from elsewhere; a model not allowed is 3 through a rejection's code (WP-87).
- **Ctrl+C is `CancelTask`,** waited for at most 35 s, and a second signal ends the command at once; there is no `Gio.Cancellable` in a command.
- **`collections create` needs `--host` and `--model`:** the daemon has no default embedding host or model, and the embedding format is chosen from the model's name by the window's rule.
- **`collections build` is `collections/build`,** not `indexes/build`: its job only begins an embedding job for each document, so the command follows those too, by polling, and is 0 only when every document is ready.
- **`collections add` is two jobs a file** (extraction, then import), at most 50 MiB, and a file that fails does not stop the next; a web page cannot be added (`documents/fetch` is of the Window class).
- **`collections delete` asks for the name or id again on a terminal** and needs `--yes-delete` without one.
- **`history list` is one page** (`--limit` 1 to 100, 20 without it), the cursor given only in `--json`; `history export` cannot export a `tool` session (status 2); `history show --json` gives it whole.
- **There is no `settings set`,** nor `settings import` or `export`: settings are changed in the window, and the import's and export's calls are not built. **Step 9 (noted on 2026-12-13):** `settings export` and `import` are built ([WP-229](development/step-9.md#wp-229-export-and-import-in-the-window-and-the-command)); there is still no `settings set`.
- **Completion asks a daemon already running,** never the database, and never starts one; it leaves out models and user-defined roles.
- **With no runtime folder** the command looks for `/run/user/<uid>`, the user's own and mode 700, and otherwise stops with status 5; it never runs the engine in its own process, so PM5's fallback under [How it starts](#how-it-starts) is not built.
- **A newer command takes over only an idle older daemon** (no other client, no run working or waiting, no job); otherwise status 5 with what is in the way. A later daemon is never asked.
- **No key by variable, option or file:** a locked or absent keyring is said by `hosts list` and `hosts test`, and hosts with no key still work.
- **`--help` is the command line's,** translated; GApplication's help stays at `--help-all`. A bare question names `tureen chat`, not `tureen ask`.
- **The man page and completion are a native build's;** the Flatpak installs neither.

### The design's table (2026-11-25)

Kept as the record. Changed on 2026-12-01 in the questions for [step 3](development/step-3.md#decided-on-2026-12-01), and superseded by the table under [Commands](#commands) on 2026-12-02.

| Command | Does | Tool or layer |
| --- | --- | --- |
| `tureen` | Opens the window, as now. | — |
| `tureen chat [PROMPT]` | One reply. The prompt is the argument, stdin, or both. `-i` keeps a conversation going in the terminal. | `generate_text` |
| `tureen decide` | Asks a decision model. `--state`, one or more `--question`, `--image`. | `decide` |
| `tureen image PROMPT` | Generates images. `-o` names the file or folder. | `generate_image` |
| `tureen search COLLECTION QUERY` | Searches a collection and prints the passages. | `search_collection` |
| `tureen collections list\|create\|add\|build\|delete` | Manages collections and their documents. | `KnowledgeService` |
| `tureen models [--kind chat\|decision\|image]` | Lists models, per host. | `list_models` |
| `tureen hosts list\|test` | Lists configured hosts; checks that one answers. | `ChatStorage`, `Provider.probe` |
| `tureen run PROMPT` | An agent run. `--tools` chooses the tool set. | agent loop |
| `tureen recipe list\|run NAME --var k=v` | Lists and replays recipes. | recipe player |
| `tureen tools list\|call NAME --args JSON` | Any tool in the registry, by name. | registry |
| `tureen mcp` | The stdio [MCP server](mcp-server.md). A bridge only: it relays lines between stdio and the daemon, which speaks the protocol (decided on 2026-11-27). | MCP server |
| `tureen history list\|show\|export` | Reads saved sessions. | `ChatStorage` |

The design said: the named commands are conveniences over `tureen tools call`; their options are the tool's schema properties. The design's conventions said, where the corrected ones differ: with no default model the command "says how to set one"; `--schema` "prints the validated JSON"; the exit codes were 0 to 4 and 130; Ctrl+C "cancels through the same `Gio.Cancellable` path as the Stop button".
