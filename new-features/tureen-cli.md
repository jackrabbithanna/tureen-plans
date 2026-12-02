# Command line

Design written on 2026-11-25. Nothing is built yet. The shared parts (tools, policy, runs, the runtime) are described in [New features: shared architecture](architecture.md).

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

The command line is the thinnest frontend on the shared engine. A direct command is **one tool call** from the shared registry: `tureen chat` is `generate_text`, `tureen decide` is `decide`. `tureen run` starts the agent loop. Nothing is implemented twice, and every tool added later (an MCP server's tools, the OS tools) is reachable at once through `tureen tools call`.

It is built early for that reason: it tests the tool layer with no interface and no orchestrator in the way.

## Commands

**Changed on 2026-12-01,** in the questions for [step 3](development/step-3.md#decided-on-2026-12-01). The table below is kept as the record; where it differs:

- **`tureen chat` is a run of kind `chat`,** not a call of `generate_text`. `decide`, `image`, `search` and `models` are single tool calls.
- **Step 3 builds every command here but `run`, `recipe` and `mcp`,** and adds `tureen settings list|get` and `tureen rules list`.
- **The third column is older than the daemon.** Every command is a client: `hosts`, `history` and `collections` use the daemon's calls, not `ChatStorage` or `KnowledgeService`.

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

The named commands are conveniences over `tureen tools call`; their options are the tool's schema properties.

## Conventions

- **Choosing a model.** `--host NAME --model NAME`, or `--role NAME` for a bound role. Host names can contain spaces and model names contain `:` and `/`, so they are two options, not one joined string. With neither, the default host and model from settings are used; with no default, the command fails and says how to set one.
- **Input.** A prompt argument, stdin, or both. With both, the piped text comes first and the argument after it, as in `llm`, so that `cat notes.txt | tureen chat "Summarise this"` reads naturally to the model. `--image FILE` and `--file FILE` attach.
- **Output.** Text streams to stdout as it arrives; `--no-stream` waits for the whole reply. Everything else (the model's reasoning, token counts, tool traces, approvals, warnings) goes to stderr, so a pipe gets only the answer.
- **`--json`.** stdout becomes one JSON object per line: the run's [event stream](architecture.md#runs-and-events). The events are AG-UI's, exactly as its specification gives them ([engine protocol](architecture.md#engine-protocol), decided on 2026-11-27), so the format is a published one and tools written for AG-UI can read it. The output ends with `RUN_FINISHED` or `RUN_ERROR`. A run that stopped to ask for an approval and was answered is more than one stretch, so its output is more than one `RUN_STARTED` … `RUN_FINISHED` sequence; the lines are bare events, without the envelope and the number the socket adds ([specification](engine-protocol.md#the-envelope)); bare events only for now, decided on 2026-11-27; an option to print those can be added later. This is the stable interface for scripts.
- **Files out.** Images are written to `-o` and their paths printed. Without `-o` on a terminal they go to the current folder.
- **Structured replies.** `tureen chat --schema FILE` asks for JSON matching a schema and prints the validated JSON.
- **Exit codes.** 0 done; 1 the request failed; 2 bad arguments; 3 refused by policy or approval; 4 a limit was reached; 130 stopped with Ctrl+C.
- **Stop.** Ctrl+C cancels through the same `Gio.Cancellable` path as the Stop button. As the command is a client, that is `CancelTask` (noted on 2026-12-01).

### Exit statuses, proposed on 2026-12-01

Mine, for [WP-83](development/step-3.md#wp-83-running-a-run-from-a-command); the six above are kept and one is added.

| Status | When | A `tool` run's ending |
| --- | --- | --- |
| 0 | Done. | |
| 1 | The request failed: the host, the model, a tool that raised, a reply that does not fit its schema. | `error` |
| 2 | Bad arguments, found by the command or by the daemon before the run starts. | `invalid` |
| 3 | Refused: by the policy, by an answer, by nobody being there to ask, or because the command was started by an agent. | `refused`, `nobody`, `rejected`, `unanswered` |
| 4 | A limit was reached. | `limit` |
| 5 | **New.** The background service could not be reached, started or taken over: no runtime folder, another version busy, a start that failed. | |
| 130 | Stopped with Ctrl+C. | |

`tureen daemon` has statuses of its own with some of the same numbers; they are another program's and are not changed.

### What others do

- **Output forms.** goose offers `text`, `json` (one object at the end, with messages, token counts and cost) and `stream-json` (one event per line). Codex's headless command emits one event per line with names such as `thread.started`, `item.started`, `item.completed` and `turn.completed`. Both shapes support `--json` here being the event stream, which in Tureen's case is AG-UI's; a final-summary form is worth adding for scripts that want one object.
- **Looking before running.** goose has `--explain` (what a recipe does and needs) and `--render-recipe` (the recipe with variables filled in, not run). Both are cheap and useful for `tureen recipe`.
- **One engine.** In both projects the command line runs the same engine as the desktop app, embedded in the command's own process. Tureen's commands run the same engine too, but as clients of the [daemon](#how-it-starts), not by embedding it. See [What other projects did](architecture.md#what-other-projects-did).

## Approval

The command line uses the `cli` profile of the shared [policy](architecture.md#policy).

| Where it runs | What happens when a call needs approval |
| --- | --- |
| On a terminal | A prompt on stderr: the tool, the host and model, whether it is paid; **y**, **n**, or **a** to remember for this run. Underneath, the stretch has ended with an interrupt, and the command's answer starts the next one. |
| Not on a terminal, a window attached | The window shows the approval card and a notification. Nothing special is needed for this: the daemon asks every attached client, and the window is one. |
| Not on a terminal, nobody to ask | Refused, exit code 3, with a message naming the option that would allow it. |

This is how the others behave. Codex's headless command rejects anything that needs a person and suggests a policy that doesn't; goose stops with "require an interactive terminal". Neither approves silently.

`--yes paid`, `--yes write` and so on allow a risk class for one invocation. Decided on 2026-11-27: the classes are `paid`, `read`, `write` and `network`. There is no option that allows everything, and none that allows `execute`: in aider, the switch that answers yes to every question answers no to running commands. `--trace` prints each tool call and result to stderr.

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

**Decided on 2026-12-01,** for step 3: a command's session is marked `cli`, kept out of the window's sidebar, listed by `tureen history list --activity`, and removed after 30 days (a setting) along with old tool runs. `--save` moves it to the history; `--no-log` removes it when the command ends. The window's own activity list is step 4. Built in [WP-88](development/step-3.md#wp-88-the-activity-record).

`llm` takes the opposite default to the one below: it logs every call to SQLite unless told not to, and `-c` continues the most recent conversation. That is worth weighing, since a log is what makes `-c` and later search possible; it is an [open question](#open-questions).

Decided on 2026-11-27 (C22): every command is recorded in the activity list, apart from the history, unless `--no-log` or the setting says otherwise; `--save` puts it in the history. The earlier plan follows. By default a direct command saves nothing: it is a question and an answer. `--save` records it as a session that appears in the window's history, and `--continue ID` adds to a saved chat. `tureen run` always saves its run, since a run without a record can't be inspected or reverted.

### A command started by an agent

Decided on 2026-11-27 ([C38](decisions/process-model.md#c38-telling-a-frontend-from-a-command-the-agent-started)): a `tureen` command that a run's own shell started is read-only. It can list and show, and it cannot start a run, answer an approval or change a setting; it exits with code 3 and a message saying why. The daemon tells by which process connected, not by anything the command says.

### Flatpak

Decided on 2026-11-27: the published Flatpak's manifest is unchanged ([A8](decisions/containment-and-flatpak.md#the-decision)), so nothing here changes.

The command is `flatpak run io.github.jackrabbithanna.Tureen chat …`. The documentation would suggest a shell alias. The Flatpak's database is under `~/.var/app/`, so a Flatpak and a native install do not share hosts or sessions.

## Phases

1. **Direct commands:** the launcher split, `cli.py` as a client of the daemon, `chat`, `decide`, `image`, `search`, `models`, `hosts`, `tools`, `--json`, exit codes, the terminal approver. Tests run commands against the fake hosts in `tests/provider_fixture.py`.
2. **Runs:** `run`, `recipe`, `history`; `--save` and `--continue`.
3. **Collections:** `collections` subcommands, with progress for building.
4. **Polish:** shell completion for bash, zsh and fish (hosts, models and collections completed from the database), a man page, `documentation/command-line.md`.

`tureen mcp` belongs to the [MCP server](mcp-server.md) plan. Phase 1 is step 3 of the [build order](architecture.md#build-order). **Changed on 2026-12-01:** step 3 is all four phases without `run` and `recipe`, cut into [packages](development/step-3.md). Phase 4's completion asks the daemon for names and never reads the database.

## Open questions

**Decided on 2026-12-01:** with no runtime folder a command looks for `/run/user/<uid>` and otherwise stops with a message; it never runs the engine itself, which sets aside the "No display" point under [How it starts](#how-it-starts). A newer command takes over only an idle older daemon. `tureen settings import` and `export` are not in step 3: their calls are not built.

Decided on 2026-11-28: `tureen settings import` applies plain values and leaves policy values waiting for confirmation in the window; the exported file holds no secrets. See [Settings storage](decisions/settings-storage.md#still-open).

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
