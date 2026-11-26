# New features: shared architecture

Design written on 2026-11-25. Nothing is built yet. This page is the overview for the six feature plans in this folder. It describes the parts they share, the decisions that cut across them, and the order to build them in. Each feature page describes only what it adds.

| Plan | One line |
| --- | --- |
| [Conductor](conductor.md) | One prompt chains chat, decisions, images and collection search, driven by an orchestrator model or a saved recipe. |
| [OS agent](os-agent-computer-tools-use.md) | A model reads and edits files and runs commands on this computer, with approval. |
| [MCP client](mcp-client.md) | Tureen connects to outside MCP servers and offers their tools to its models. |
| [MCP server](mcp-server.md) | Outside programs call Tureen's hosts, models, decisions, images and collections over MCP. |
| [Command line](tureen-cli.md) | `tureen chat`, `tureen decide`, `tureen image` and the rest, without the window. |
| [GNOME integration](gnome-desktop-integration.md) | Notifications, desktop actions, search, a D-Bus interface, background running. |

## Summary

Taken one at a time, these six features would each need a way to describe a capability, a way to ask the user before doing something costly or dangerous, a way to start Tureen without its window, and somewhere to keep settings. Built separately that is six tool models and six approval flows.

They are instead designed as parts of one engine. Every feature is one of three things:

- a **source of tools**: the things a model, a script or an outside program can ask Tureen to do
- a **consumer of tools**: something that decides which tool to call next
- a **frontend**: a way for a person or a program to start work and watch it

| Feature | Source of tools | Consumer | Frontend |
| --- | --- | --- | --- |
| Conductor | the Tureen tools (`generate_text`, `decide`, `generate_image`, `search_collection`, `list_models`) | the agent loop and the recipe player | the Conductor tab |
| OS agent | the OS tools (`read`, `write`, `edit`, `find`, `grep`, `ls`, `shell`) | uses Conductor's agent loop | uses the Conductor tab, or its own section (open) |
| MCP client | every tool of every connected server | — | a servers page in Preferences |
| MCP server | — | the outside client decides | stdio and HTTP |
| Command line | — | the person or script decides | the terminal |
| GNOME integration | desktop tools (notify, open, clipboard), later | — | notifications, search, D-Bus |

Three things follow from this:

- **The OS agent is not a second engine.** It is a set of tools run by the same loop, the same approvals and the same timeline as a Conductor run.
- **The MCP client and the MCP server are opposite ends.** The client brings tools in. The server lets programs out. They share only the JSON-RPC code.
- **The command line is the thinnest frontend**, so it is built early and becomes the test bench for everything after it.

## Ground rules

These hold for every plan in this folder.

- **It is one project.** The six plans share an engine, so a choice in one is a choice for all: how the command line starts decides what `tureen mcp` is; how approvals work for Conductor decides what the OS agent can safely do. No plan is finished, or changed, on its own. [How the decisions connect](#how-the-decisions-connect) lists which decision touches which plan.
- **The existing app may be re-architected.** The aim is the most robust and forward-looking design, not the smallest change to what exists. Where today's structure is in the way (controllers tied to views, one engine per window process, settings saved only per chat), the plan is to change it, and the cost in time is accepted. See [Re-architecting the existing app](#re-architecting-the-existing-app).
- **Nothing is settled and there is no deadline.** These plans will be revised several times before any development starts. Every recommendation here is provisional, and none was chosen for being quicker to build.
- **The baseline is a native install.** Tureen is designed as a program installed with Meson, running with the user's permissions. What the Flatpak sandbox allows is handled as [options](#flatpak), not as a limit on the design.
- **GNOME 50 is the compatibility target.** The Flatpak manifest uses the GNOME 51 runtime, but the code must run on GNOME 50 so that it works on Ubuntu 26.04. No plan may rely on a library version, portal or Shell interface newer than GNOME 50 provides. The Meson minimums today are GTK 4.18 and libadwaita 1.9; check each against Ubuntu 26.04's packages before raising one, and test on a GNOME 50 system as well as in the Flatpak.

## Layers

```
 Frontends   GUI tabs │ tureen CLI │ MCP server (stdio, HTTP) │ GNOME (notifications, search, D-Bus)
                 └────────────┬──────────────┬────────────────┘
 Runs            agent loop │ recipe player │ one direct tool call
                 one stream of events per run:
                 text, tool call, approval wanted, result, artifact, finished
 Policy          allowed models · risk and cost · approvals · limits
 Tools           registry ◄── sources: Tureen tools │ MCP client tools │ OS tools │ desktop tools
 Runtime         AppContext + a main loop + the settings store, with no window
 Existing core   providers · storage · services · knowledge            (unchanged)
```

| Layer | Proposed home | What it is |
| --- | --- | --- |
| Runtime | `src/runtime.py` | Starts and stops the engine in any process: the window, a command, an MCP server. |
| Settings | `src/settings_store.py` and a Preferences dialog | Global settings. Tureen has none today. |
| Tools | `src/tools/` | The `Tool` and `ToolResult` types, the registry, and one module per source. |
| Policy | `src/tools/policy.py` | What may run, with which model, and who must agree first. |
| Runs | `src/agent/` | The agent loop, the recipe player, artifacts, and the event stream. |
| MCP wire | `src/mcp/` | JSON-RPC 2.0 framing and the stdio and HTTP transports, used by both the client and the server. |

The module names are proposals. `src/meson.build` lists every Python file by hand, so each new package also needs its own source list and `install_data` block there, and its GTK-free modules belong in the `HEADLESS` list of `tests/test_architecture.py`.

### Runtime

`AppContext` (`src/app_context.py`) already builds the credentials, storage, services, transport, providers and knowledge service without importing GTK. What a process without a window still lacks:

- **A main loop.** `RequestRunner`, `StreamDelivery` and every controller hand results back with `GLib.idle_add` or `GLib.timeout_add`. A command or a server must run a `GLib.MainLoop`, as the tests do by pumping the main context.
- **A busy timeout.** `connections.py` opens SQLite in WAL mode but sets no `busy_timeout`. A second process writing to the same database would fail at once instead of waiting.
- **Image conversion.** Decision and image hosts that need PNG or JPEG get a `convert` callback, and the only implementation is in `widgets/decision_images.py`, which uses Gdk. A GdkPixbuf version with no display is needed.
- **Keys without a keyring.** `CredentialStore` reads libsecret. A command run over SSH or from cron may have no unlocked keyring. See [Command line](tureen-cli.md).

The runtime offers one small interface to every frontend: start a run, read its events, answer an approval, stop it. Keeping frontends to that interface is what keeps the [process model](#process-model) open.

### Settings

There is no Preferences dialog, no GSettings schema and no settings table. Everything is saved per chat. These features need global settings for the first time:

| Setting | Used by |
| --- | --- |
| Allowed models, role bindings, guardrail defaults | Conductor, OS agent, MCP server, command line |
| Approval rules that were remembered | all consumers |
| MCP servers to connect to | MCP client |
| MCP server on or off, port, token | MCP server |
| Agent folders, shell rules | OS agent |
| Default host and model for commands | command line, quick ask |

Where they are kept is an [open decision](#settings-storage). Secrets stay in libsecret under the existing `CredentialStore`, whichever is chosen.

### Tools

The `Tool` class and `ToolResult` shape are those in [Conductor](conductor.md#tool-registry-srctoolsregistrypy), moved out of the Conductor package so that nothing else depends on Conductor. A **tool source** is a module that gives the registry a list of tools:

| Source | Tools | Plan |
| --- | --- | --- |
| `tools/tureen.py` | `generate_text`, `decide`, `generate_image`, `search_collection`, `list_models`; later `compare`, `converse`, and collection management | [Conductor](conductor.md) |
| `tools/os.py` | `read`, `write`, `edit`, `find`, `grep`, `ls`, `shell`; later `screenshot`, `pointer`, `keyboard` | [OS agent](os-agent-computer-tools-use.md) |
| `tools/mcp.py` | one tool per tool of each connected server, named `server__tool` | [MCP client](mcp-client.md) |
| `tools/desktop.py` | `notify`, `open`, `clipboard`; later | [GNOME integration](gnome-desktop-integration.md) |

A consumer never gets the whole registry. It gets a **tool set**: the sources and tools chosen for that tab, command or MCP session. `tool_calling.py` keeps its present job of checking definitions and calls and building `role: tool` messages.

### Policy

Conductor's guardrails become the policy for every consumer. Two things are added to what [Conductor](conductor.md#guardrails) describes:

- **Risk class.** Conductor sorts calls into `local` and `paid`. Tools that touch the computer or an outside server need more: `read`, `write`, `execute`, `network`. Each tool states its class for a given call, and approval settings are per class.
- **Approver.** Asking the user is an interface with four implementations:

| Approver | Used when | Behaviour |
| --- | --- | --- |
| Card | a run in a tab | the approval card in the timeline |
| Terminal | a command on a terminal | a prompt on stderr; `--yes` rules for scripts |
| Hand-off | a process without a terminal, while the app is open | asks the running app over D-Bus, which shows the card and a notification |
| Rules only | nobody to ask | runs what remembered rules allow and refuses the rest with an error saying so |

A **profile** is a named set of policy defaults: `tab`, `cli`, `mcp`, `agent`. The MCP profile allows no models until the user adds some.

### Runs and events

A **run** is one piece of work: an agent loop, a recipe, or a single tool call from a command or an MCP client. Every run produces the same stream of events:

`run_started`, `text_delta`, `tool_call`, `approval_wanted`, `approval_given`, `tool_result`, `artifact`, `limit_reached`, `run_finished`

Each frontend is a reader of that stream:

| Frontend | Reads the stream as |
| --- | --- |
| Conductor tab | the timeline |
| `tureen ... --json` | one JSON object per line on stdout |
| MCP server | `notifications/progress`, then the `tools/call` result |
| GNOME | notifications for `approval_wanted` and `run_finished`; D-Bus signals |
| Storage | rows in `conductor_runs` and `conductor_steps` |

### MCP wire

The client and the server share `src/mcp/jsonrpc.py` (framing, ids, errors, cancellation) and the transports. Whether to write this or use the official SDK is an [open decision](#mcp-sdk-or-own-json-rpc).

## What each feature needs

| | Runtime | Settings | Tools | Policy | Runs | MCP wire |
| --- | --- | --- | --- | --- | --- | --- |
| Conductor | uses | roles, limits | Tureen tools | all | loop, recipes | — |
| OS agent | uses | folders, rules | OS tools | risk classes | loop | — |
| MCP client | subprocesses | server list | MCP tools | per server | — | client |
| MCP server | own process or in app | port, token | Tureen tools | `mcp` profile | direct calls | server |
| Command line | own process | defaults | any | terminal approver | direct calls, loop | — |
| GNOME | D-Bus, background | — | desktop tools | hand-off approver | events | — |

## Decisions that cut across features

Each has options, a provisional recommendation, and nothing settled.

### How the decisions connect

| Decision | Conductor | OS agent | MCP client | MCP server | Command line | GNOME |
| --- | --- | --- | --- | --- | --- | --- |
| [Process model](#process-model) | whether runs survive closing the window | the same; where commands run | whether server connections are shared | what `tureen mcp` is; where HTTP listens | own engine or thin client; works without a display or not | size of the D-Bus interface; search provider's home; background running |
| [Engine interface](#re-architecting-the-existing-app) | the tab is a reader of events | the same | — | `tools/call` is a run | `--json` is the event stream | notifications and D-Bus signals are the event stream |
| [Settings storage](#settings-storage) | roles, allowed models, limits | folders, command rules | the server list | port, token, allowed models | default host and model | — |
| [MCP SDK or own code](#mcp-sdk-or-own-json-rpc) | — | — | all of it | all of it | dependencies of `tureen mcp` | — |
| [Flatpak](#flatpak) | — | what `shell` and files can reach | stdio servers | how a client starts `tureen mcp` | the command's name | which integrations work |
| Policy and risk classes | approval card | what may run unasked | trust levels | the `mcp` profile | terminal prompts, `--yes` | approve from a notification |
| [One section or two](#where-agent-runs-live) | tab and history | tab and history | tool-set panel | how sessions are shown | `tureen run` options | desktop actions |
| GNOME 50 target | — | portals for screen control | — | — | — | every item |

When a decision is made or changed, each plan in its row is revised in the same pass.

### Process model

The command line, the stdio MCP server, the search provider and a D-Bus interface all need the engine without the window. Today `TureenApplication` is a single-instance `Adw.Application` with `DEFAULT_FLAGS` and no command-line options, each process has one storage writer thread (`OrderedWriter`), and `ModelUseRegistry` knows only about its own process.

| Option | How it works | For | Against |
| --- | --- | --- | --- |
| **A. Standalone core** | Every process that needs the engine starts its own runtime: the window, each `tureen` command, `tureen mcp`. | Works with the app closed, over SSH, in scripts and cron. No change to the app. An MCP client can start `tureen mcp` itself, as it expects to. A crash stays in one process. | Several processes write one database: needs the busy timeout, and a rule for who may migrate. "Model busy" and the model list cache are per process. No approval card unless a terminal is there. The window doesn't see a session made elsewhere until it reloads. |
| **B. Through the running app** | The window process is the only engine. Commands and `tureen mcp` are thin clients that call it over D-Bus, starting it hidden if needed. | One writer, one busy registry. Approvals always have a card. New sessions appear at once. | Needs a graphical session, so no SSH, cron or CI. Needs a full D-Bus API with streaming before the first command works. A hung window stops everything. |
| **C. Background daemon** | A `tureen-daemon` with no GTK owns the engine. The window, the commands, MCP and the search provider are all its clients. | The cleanest split. One writer. Runs carry on when the window closes. The HTTP MCP server and the search provider have a natural home. | The largest change by far: every controller calls `AppContext` in process today, with Python generators and callbacks, and all of that becomes IPC. Images over D-Bus need file descriptors. The daemon and window can be different versions after an upgrade. |
| **D. Standalone with hand-off** | A, plus a small D-Bus interface on the running app: ask for an approval, say that a session changed. | A's independence with B's approval card. The interface is three or four methods. It is a step towards C if C is ever wanted. | Two paths to test, with and without the app. Still several writers. |

Provisional: **C as the destination, reached through the engine interface.** With re-architecture accepted, the argument against C (the size of the change) no longer decides it, and C is the only option where there is one writer, one view of which models are busy, runs that outlive the window, and an obvious home for the HTTP MCP server, the search provider and scheduled recipes. The route:

1. Define the **engine interface**: start a run, read its events, answer an approval, stop it, plus queries for hosts, models, sessions and settings. Move every existing tab onto it, in process. This is the re-architecture, and it is worth doing under any option.
2. Decide then, with the interface in hand, where the engine is hosted. In process is option A. Behind the interface in a separate process is option C. The frontends don't change.

Two things C must not lose, to be designed in from the start: commands must still work with no graphical session (the daemon is started on demand and reached over a socket in the user's runtime folder, not only over the session bus), and a single command must still be usable when no daemon can be started (the engine in process, as in A).

If C is not chosen, **D** is the fallback: A with a small hand-off interface on the running app.

Questions any choice must answer:

- Which process may run migrations? A command from a newer version must not upgrade the database under an older window.
- How does the window learn that another process added a session: a D-Bus signal, or watching `PRAGMA data_version`?
- Is "model busy" worth sharing between processes, or is it enough that the host queues requests?

### Settings storage

| Option | For | Against |
| --- | --- | --- |
| **A table in `tureen.db`** (key and JSON value) | One file, covered by the existing backup and migration. Works in any process. Holds lists and nested values. | No change signal between processes. Not visible to `gsettings` or dconf-editor. |
| **GSettings schema** | Native to GNOME. Change signals across processes. Binds to widgets. | Poor fit for lists of structures (allowed models, MCP servers). Needs a schema installed and compiled. dconf may be missing in a session-less shell. |
| **A file in `~/.config/tureen/`** | Editable by hand. The MCP server list could be the `mcpServers` JSON other programs use. Can live in dotfiles. | Two programs writing one file. A second source of truth beside the database. |

Provisional: the table, with import and export of the MCP server list as JSON.

### MCP SDK or own JSON-RPC

| Option | For | Against |
| --- | --- | --- |
| **Own JSON-RPC for both** | No new dependencies. Matches how providers talk to hosts through `transport.py`. Fits the thread and GLib model; there is no asyncio in Tureen. | The specification moves and must be followed by hand. The client side is the larger half: it meets every server's quirks, list-change notifications, pagination, and requests that servers send back. |
| **Official `mcp` SDK for both** | Tracks the specification. Handles OAuth for remote servers. | Per the survey in the first Conductor design it brings pydantic, anyio, starlette, uvicorn, httpx and sse-starlette, each needing a `requirements.lock` entry and Flatpak wheels for both architectures. It is asyncio code, so it needs its own event-loop thread beside GLib. Re-check the dependency list when deciding. |
| **Own server, SDK client** | Puts the dependency where the work is. | Two implementations of one protocol in one program. |

Provisional: own JSON-RPC for both, tools only at first. Look again if OAuth for remote servers becomes a need.

### Flatpak

The normal build is a Meson install that runs as an ordinary program. The Flatpak has `--share=network`, `--share=ipc`, Wayland, X11 fallback and `--device=dri`, and nothing else: no filesystem access and no way to start programs on the host. That affects three features:

| Feature | In the Flatpak as it is |
| --- | --- |
| OS agent | sees only the sandbox; its shell has only the runtime's commands |
| MCP client | cannot start stdio servers that need `npx`, `uvx` or `docker` |
| Command line | `flatpak run io.github.jackrabbithanna.Tureen chat ...` works, but is long; an alias or wrapper is needed |

The options are set out in [OS agent](os-agent-computer-tools-use.md#flatpak-options), since the agent is where they matter most.

### Where agent runs live

An OS agent run and a Conductor run are the same thing with different tool sets. Should there be one section whose tab has tool-set switches, or a separate **Agent** section with its own defaults and its own history? Open; see [OS agent](os-agent-computer-tools-use.md#open-questions).

## Re-architecting the existing app

The new features are not added beside the existing app; the existing app moves onto the same engine. Otherwise there would be two ways of doing everything: a chat in a tab driven by `ChatController` and a view, and a chat from a command or an MCP client driven by a tool.

**Existing interaction types become runs.** A chat turn, a comparison, a model-to-model conversation, a decision and an image generation each become a run that produces the shared event stream. The tabs become readers of events, as the Conductor timeline is.

| Today | After |
| --- | --- |
| `ChatController`, `ComparisonController`, `ModelConversationController`, `DecisionController` and `ImageController` each call back into their view through `GLib.idle_add`, each with its own callback shape | one engine interface; each interaction type is a run kind with the same events |
| A view builds the request from its widgets (`ComposerInput`, draft controllers) | a view fills a plain request record; the engine validates and runs it |
| Part of the orchestration is in widgets (`widgets/comparison_view.py`, `model_manager.py`, `host_manager.py`, `TureenWindow.is_model_busy`) | all of it in the engine; widgets only display and collect input |
| Each tab type persists its own way through its store | runs and steps are stored one way; the per-type stores hold only what is particular to the type |
| Tool calling is a manual playground | the playground remains as a mode; real execution uses the shared registry and policy |
| Settings exist only per chat | a global settings store, with per-session overrides |

What this buys: every interaction type works from the command line, over MCP and as a Conductor tool with no adapter code, because the tab and the tool are the same run. The engine can be moved into another process without touching a view. And the test suite can drive every feature through one interface without widgets.

It is a large change to working code, so it is done one interaction type at a time, each behind the existing tests, starting with decisions and images, whose `prepare` and controller split is already closest to this shape.

Smaller items that several features need:

| Today | Needed |
| --- | --- |
| No `busy_timeout` in `connections.py` | set one; test two processes writing |
| Image conversion only in `widgets/decision_images.py` (Gdk) | a GdkPixbuf converter with no display |
| `ChatController.send` needs a `ComposerInput` and a draft controller from a view | `generate_text` calls `Provider.chat` through `RequestRunner` with its own small strategy instead |
| Comparison is split between `comparison.py` and `widgets/comparison_view.py` | move the rest into `comparison.py` before a `compare` tool |
| `TureenWindow.is_model_busy` walks the open tabs | one answer from `services.models` |
| Window actions are `win.` actions | `app.` actions for anything a desktop action, notification or D-Bus call starts |
| `tool_calling.py` and `widgets/tool_view.py` are a manual playground | unchanged; real execution is a second mode beside it |
| No global settings | the settings store and a Preferences dialog |

## Build order

Each plan has its own phases. This is the order across plans.

| Step | What | From |
| --- | --- | --- |
| 1 | The engine interface and event stream; existing tabs moved onto it one type at a time; runtime, settings store and Preferences, busy timeout, headless image conversion | this page |
| 2 | Tool types, registry, policy, the Tureen tools | Conductor phase 1 |
| 3 | Direct commands: `chat`, `decide`, `image`, `search`, `models`, `tools call` | Command line phase 1 |
| 4 | Agent loop, Conductor tab, run storage, approval and finished notifications | Conductor phases 2 and 3; GNOME phase 1 |
| 5 | MCP server: stdio through `tureen mcp`, then HTTP in the app | MCP server |
| 6 | MCP client | MCP client |
| 7 | OS tools: files and shell | OS agent phase 1 |
| 8 | Search provider, D-Bus interface and hand-off, quick ask, background running | GNOME phases 2 and 3 |
| Later | Recipe branches and loops, screen and input tools, MCP resources and prompts, Pi as an outside engine | |

The order follows what depends on what, not what is quickest. Step 1 is the largest and is not a preliminary to hurry through: it is the re-architecture. Steps 5, 6 and 7 don't depend on each other and can be reordered. Step 3 comes before the agent loop on purpose: commands exercise every tool with no orchestrator and no interface, which is the cheapest way to find what is wrong with the tool layer.

## Glossary

| Term | Meaning |
| --- | --- |
| Tool | One capability: a name, a description, a JSON Schema for its input, one result shape. |
| Tool source | A module that supplies tools to the registry: Tureen, OS, MCP, desktop. |
| Tool set | The tools one consumer is given for one run. |
| Run | One piece of work and its record: steps, artifacts, cost, outcome. |
| Event | One item in a run's stream; what every frontend reads. |
| Artifact | A result kept in the run under a handle such as `text#1`. |
| Risk class | What a call does: `read`, `write`, `execute`, `network`, `paid`. |
| Approver | The way a run asks its user: card, terminal, hand-off, or rules only. |
| Profile | Named policy defaults: `tab`, `cli`, `mcp`, `agent`. |
| Runtime | The engine started without a window. |

## Open questions

- The four decisions above: process model, settings storage, MCP SDK, Flatpak.
- How far the re-architecture goes in its first pass: every interaction type before any new feature, or decisions and images first with Conductor built alongside?
- Does anything in use today need a version newer than GNOME 50 provides?
- One section for all runs, or Conductor and Agent apart?
- Should chat tabs be able to run tools for real (Tureen, MCP and OS tools) beside the manual playground, or do tools only run in Conductor and Agent tabs?
- Does a command-line or MCP call leave a session in the window's history by default?
- Naming: is "Conductor" still the right name once its loop also drives the OS agent?
