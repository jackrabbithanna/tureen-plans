# New features: shared architecture

Design written on 2026-11-25. Nothing is built yet. This page is the overview for the seven feature plans in this folder. It describes the parts they share, the decisions that cut across them, and the order to build them in. Each feature page describes only what it adds.

| Plan | One line |
| --- | --- |
| [Conductor](conductor.md) | One prompt chains chat, decisions, images and collection search, driven by an orchestrator model or a saved recipe. |
| [OS agent](os-agent-computer-tools-use.md) | A model reads and edits files and runs commands on this computer, with approval. |
| [MCP client](mcp-client.md) | Tureen connects to outside MCP servers and offers their tools to its models. |
| [MCP server](mcp-server.md) | Outside programs call Tureen's hosts, models, decisions, images and collections over MCP. |
| [Command line](tureen-cli.md) | `tureen chat`, `tureen decide`, `tureen image` and the rest, without the window. |
| [GNOME integration](gnome-desktop-integration.md) | Notifications, desktop actions, search, a D-Bus interface, background running. |
| [Inference Manager as a host type](../ubuntu-inference-manager-provider-type.md) | Built 2026-11-26: the Ubuntu Inference Manager host type, for a server on this machine, with decisions. It needed none of the shared layers. A server on another computer (phase 3) is still to do. |
| [Ubuntu: Inference Manager and Warty](ubuntu-inference-and-warty.md) | Ubuntu's local model service as a host type; readiness for Ubuntu's announced launcher. |

[Reference projects](references.md) lists the other projects that were read for these plans and what was taken from each.

Everything still to be decided, across all the plans, is gathered in [Open questions before development](open-questions-before-development.md).

The decisions that cut across the plans each have a working page under [Decisions](decisions/README.md), where the analysis and the route to an answer are taken further than this overview has room for.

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

- **It is one project.** The plans share an engine, so a choice in one is a choice for all: how the command line starts decides what `tureen mcp` is; how approvals work for Conductor decides what the OS agent can safely do. No plan is finished, or changed, on its own. [How the decisions connect](#how-the-decisions-connect) lists which decision touches which plan.
- **The existing app may be re-architected.** The aim is the most robust and forward-looking design, not the smallest change to what exists. Where today's structure is in the way (controllers tied to views, one engine per window process, settings saved only per chat), the plan is to change it, and the cost in time is accepted. See [Re-architecting the existing app](#re-architecting-the-existing-app).
- **Tureen builds its own agent engine** (decided on 2026-11-27). The loop, tools, approval, events and storage are Tureen's code; no agent framework is depended on, forked or embedded. See [Agent engine](#agent-engine-build-or-reuse).
- **MCP is spoken with Tureen's own code** (decided on 2026-11-27). No SDK, no asyncio and no pydantic in the app; the SDK's type package and the protocol's conformance suite judge the code in tests. See [MCP SDK or own JSON-RPC](#mcp-sdk-or-own-json-rpc).
- **What is best for Tureen decides.** Other projects are studied and learned from, and their code or libraries are used where that serves the application. Nothing is adopted because it exists, and nothing is written from scratch because it is ours. Where Tureen's needs differ enough, it writes its own. See [Agent engine: build or reuse](#agent-engine-build-or-reuse).
- **Nothing is settled and there is no deadline.** These plans will be revised several times before any development starts. Every recommendation here is provisional unless its section says it is decided, and none was chosen for being quicker to build.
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
- **A busy timeout.** `connections.py` opens SQLite in WAL mode but sets no `busy_timeout`. (Corrected on 2026-11-28: Python's `sqlite3.connect` already gave each connection a 5-second timeout. WP-02 made it a named constant, `BUSY_TIMEOUT_MS`, and added the two-process test.) With [one engine](#process-model) there is one writer, but the search provider reads beside it, and a reader should wait rather than fail.
- **Image conversion.** Decision and image hosts that need PNG or JPEG get a `convert` callback, and the only implementation is in `widgets/decision_images.py`, which uses Gdk. A GdkPixbuf version with no display is needed.
- **Keys without a keyring.** `CredentialStore` reads libsecret. A command run over SSH or from cron may have no unlocked keyring. See [Command line](tureen-cli.md).

The runtime offers one small interface to every frontend: start a run, read its events, answer an approval, stop it. Every frontend keeps to that interface, which is what lets the engine move out of the window's process and into the [daemon](#process-model).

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

Where they are kept was decided on 2026-11-27: [in the database, as tables](#settings-storage). Secrets stay in libsecret under the existing `CredentialStore`.

Newelle, the app most like Tureen, has a large settings system. A second reading of it gave these, for the store and the Preferences dialog ([Reference projects](references.md)):

| Practice | In Newelle | For Tureen |
| --- | --- | --- |
| Settings described as data | Each provider or extension returns a list of descriptors (text, password, switch, choice, number, slider, nested group, download, button). One builder turns them into libadwaita rows, built when a row is first expanded. | Adopt. One description serves providers, MCP servers, tools and the command line's `--help`, and no feature writes its own settings page. |
| A run keeps the settings it started with | Each request takes a copy of the settings; a sub-agent gets a copy it can change without touching the user's. | Adopt. A run records the settings it used, and changing Preferences mid-run doesn't change the run. |
| Reload only what changed | Old and new settings are compared and only the affected parts are restarted. | Adopt, and apply at once. Newelle applies changes only when the window closes. |
| One list of long tasks | A registry with no GTK in it holds downloads, installs and connection tests, with progress and cancel; one window shows them, and closing the app with tasks running asks first. | Adopt as part of the runtime. Runs, model downloads and MCP server start-up are the same kind of thing. |
| Profiles | Named sets of settings by group (model, voice, tools…), each inheriting from a parent, with a banner saying where a value comes from. | Later, if wanted. Recipes and roles cover much of the need. |
| Search in settings | Own search across pages, including rows not yet built. | `Adw.PreferencesDialog` has search built in; use it. |

And these to avoid: a write to the store on every keystroke; whole lists rewritten as one JSON string by code that reads, changes and writes without a lock; no version or migration for stored settings; keys in plain text, and an "export passwords" switch that does the opposite of its label; a settings window of 4,600 lines in one class; no minimum library versions declared in the build.

**Extensions.** Newelle's are Python files loaded into the app, each able to add tools, providers, widgets and settings, with packages installed by `pip` while the app runs. A disabled extension's code still runs at start-up, and there is no manifest, signature or permission prompt. Tureen's extension mechanism is the [MCP client](mcp-client.md): a separate process, a declared list of tools, and approval per tool. Nothing in these plans loads third-party code into the app.

### Tools

The `Tool` class and `ToolResult` shape are those in [Conductor](conductor.md#tool-registry-srctoolsregistrypy), moved out of the Conductor package so that nothing else depends on Conductor. A **tool source** is a module that gives the registry a list of tools:

| Source | Tools | Plan |
| --- | --- | --- |
| `tools/tureen.py` | `generate_text`, `decide`, `generate_image`, `search_collection`, `list_models`; later `compare`, `converse`, and collection management | [Conductor](conductor.md) |
| `tools/os.py` | `read`, `write`, `edit`, `find`, `grep`, `ls`, `shell`; later `screenshot`, `pointer`, `keyboard` | [OS agent](os-agent-computer-tools-use.md) |
| `tools/mcp.py` | one tool per tool of each connected server, named `server__tool` | [MCP client](mcp-client.md) |
| `tools/desktop.py` | `notify`, `open`, `clipboard`; later | [GNOME integration](gnome-desktop-integration.md) |

**Decided on 2026-11-30:** step 2 adds `view_image` to `tools/tureen.py` and a source `tools/web.py` with one tool, `fetch_url`. Each tool gives one risk class for each call; see [Conductor](conductor.md#the-class-of-each-tool).

A consumer never gets the whole registry. It gets a **tool set**: the sources and tools chosen for that tab, command or MCP session. `tool_calling.py` keeps its present job of checking definitions and calls and building `role: tool` messages.

#### Small local models

Tool calling and file edits were measured on five models from 3.7B to 27B, on Ollama, LM Studio and OpenRouter ([D1 results](experiments/d1/results.md)). Native tool calling works at these sizes: 87% of calls were right overall, and no reply was malformed JSON. The failures were of judgement, or belonged to the server. What the tool layer and the loop take from it, for every consumer:

| Finding | For Tureen |
| --- | --- |
| One model sent a lone string where the schema wants an array, in 13 of its 14 invalid calls. | The tool layer wraps a lone value into a one-item list where the schema says `array`, before validating (corrected on 2026-11-30: built in `src/tools/registry.py`, not `tool_calling.py`, so the playground checks as before). Other repairs are added only when measured. |
| With thinking on, one model left its final answer in the reasoning and the content empty. | A reply with reasoning, no content and no call is not an answer. The loop asks again once, then reports it. |
| Thinking never helped tool calling much, cost one model 9 of 54, and on Ollama led to replies that ran to the output cap. | Thinking is off by default for the loop, and a switch per run. |
| Ollama's parsers act on the model's text: an edit call dropped with no error (an empty reply after tokens were spent), and a request ended with an error because plain text contained the model's own `<tool_call>` tag. | An empty reply with output tokens counted is an error event that names the server, not an empty message. Nothing Tureen writes in a prompt uses a model's own tool markers. |
| With `think: false`, one model reasoned anyway to the 16,384-token cap; Ollama discarded the text, so six minutes passed and nothing came back. | A run has an output cap per reply and shows tokens arriving even when none are displayed, so a long silence can be seen and stopped. |
| LM Studio chose the context length itself: 67,584 tokens for one model, 8,192 for another. | Tureen sends no context length to LM Studio today. The loop must know the context a model was loaded with, and say so when a run won't fit, or set it at load time. |
| A model LM Studio lists as not trained for tool use returned native calls; one listed as trained was the weakest tried. | A server's capability flag says whether calls can be sent, not whether the model manages them. |
| The two models of 4 to 5B got 72 to 87% of calls right, used `shell` where a file tool was meant, or gave up after an error. Fuller instructions didn't change that. | About 9B at Q4 is the smallest size recommended for the loop. Smaller models stay usable with approval on every call. |
| A fallback for models without tool calling helped one model, hurt one, and made little difference to a third. | Not built now. If it is later: one JSON action per turn through the server's structured output, and for text a neutral tag. |

What this does not cover: the same model on two servers, llama.cpp and vLLM, files over 400 lines, conversations over six replies, and real tools (results were canned).

**Step 10 (noted on 2026-12-13, planned and not built).** A real run found a case the table does not have: with thinking on, a model wrote its calls as its own `<tool_call>` text inside its reasoning and ran to the output cap of 4096; the reply was reasoning alone, cut for length, and the loop ended the run as a success with an empty answer. [WP-241](development/step-10.md#wp-241-a-reply-cut-off-as-it-reasoned) makes it a reply the model is told of once and then a failure in words, in an agent's run, and a failure in words at once in a chat, a single response, a comparison and a model-to-model conversation; calls are never parsed from text. [WP-240](development/step-10.md#wp-240-the-output-cap-worked-out-for-each-model) replaces the one flat cap by one worked out for each model: the least of its own most, a quarter of the context it is loaded with and 32,768. **WP-240 built on 2026-12-13 (`1353a57`),** as planned but for one figure: the summary's own request is capped at the smaller of the run's cap and an eighth of the context, not a quarter, since with a quarter for both no run on a context of 131,072 or less would have summarised (the user's, the same day). **WP-241 built on 2026-12-13 (`e3024ca`):** an agent's run marks such a reply `again: cutReasoning`, tells the model once (`CUT_REASONING`) and fails with the code `length` on a second in a row, in words that name the cap sent; a chat's turn, a single response and a comparison's column fail at once with that code, and a model-to-model turn fails as it did, in the new words (it has no failure code).

### Policy

**Decided on 2026-12-04,** for [step 5](development/step-5.md#decided-on-2026-12-04): an outside client's call that would ask is put to the client's own user by elicitation where the client supports it, and otherwise to Tureen's card. An outside client is told by the door it came through (`tureen mcp` or HTTP), not by what it says. "Every attached frontend is asked" below is older than step 4's rule that a window or the starter answers.

Conductor's guardrails become the policy for every consumer. Two things are added to what [Conductor](conductor.md#guardrails) describes:

- **Risk class.** Conductor sorts calls into `local` and `paid`. Tools that touch the computer or an outside server need more: `read`, `write`, `execute`, `network`. Each tool states its class for a given call, and approval settings are per class.
- **Approver.** Asking the user is an interface with three implementations. The engine is in the daemon, so each is a client answering a request the daemon sent it:

| Approver | Used when | Behaviour |
| --- | --- | --- |
| Card | a window is attached | the approval card in the timeline, and a notification. This is also what a command with no terminal gets while the window is open, since the daemon asks every attached client. |
| Terminal | a command on a terminal | a prompt on stderr; `--yes` rules for scripts |
| Rules only | nobody to ask | runs what remembered rules allow and refuses the rest with an error saying so |

How asking works, following the two best designs read ([Reference projects](references.md)):

- **Checks first, in order.** For the calls of one turn, validation and approval happen one call at a time before any tool starts. Approved calls may then run together, and results go back in the order the calls were made. A refusal is a result the model reads, with the reason.
- **A question with its permitted answers.** A tool that needs an answer returns at once. The stretch then ends with an AG-UI interrupt: a record with an id, a reason, a message for the person, the tool call it concerns, an expiry, and a schema for the answer. The approver in use shows it, as buttons, a prompt, a notification, or a question passed to an MCP client's user. The tool does not know which.
- **Never wait forever.** An approval with nobody able to answer is refused, not left pending, and every pending approval can be cancelled with its run. The interrupt's expiry is the time limit, and AG-UI keeps abandoning a question apart from answering no. A run that carries on in the daemon after its window closed is the hard case: a notification that opens the window, and a time limit, are proposed in [Process model](decisions/process-model.md#pm7-the-daemons-life).
- **One executor.** Every tool call from every frontend goes through one function below the interface. Nothing else starts a tool.

Further rules, from Codex and goose:

- **Two separate questions.** *Who decides* (ask, don't ask, per kind of action) and *what can be reached* (which folders are writable, whether the network is open) are set independently. Mixing them is what makes approval settings hard to reason about. See [Containment and approval](os-agent-computer-tools-use.md#containment-and-approval).
- **Refusals hold in every mode.** In goose's automatic mode a tool the user marked "never allow" still runs, because the mode is checked first. Here block rules and "never" are checked before anything else.
- **The request carries its answers.** The interrupt's schema lists the answers this call may be given. The kinds are ACP's: allow once, allow always, reject once, reject always. Tureen's finer ones (for this run, always for this command prefix, no with a message to the model, stop the run) are to be fitted to those four in the specification. A frontend shows what the schema offers and nothing else.
- **Every attached frontend is asked.** The first answer wins, and that is decided by number, not by timing: an answer names the run's `generation` as its sender last saw it (A2A 1.1's `ifGenerationMatch`), and one that arrives after the run has moved on is refused. The other frontends see the answer as an event and withdraw the question.
- **Risk has several judges.** OpenHands combines them: the model's own estimate, given as an extra argument on each call that isn't read-only; fixed patterns over the command; and structural checks on the parsed command. The highest answer wins, a judge that fails counts as high, and "unknown" asks. The model's estimate alone is a hint, not a control.

A fourth approver follows from the second point: **the client's user**, for calls arriving through the [MCP server](mcp-server.md#policy-for-outside-clients), where the protocol lets a server ask a question through the client.

A **profile** is a named set of policy defaults: `tab`, `cli`, `mcp`, `agent`. The MCP profile allows no models until the user adds some.

### Runs and events

A **run** is one piece of work: an agent loop, a recipe, or a single tool call from a command or an MCP client. Every run produces the same stream of events:

The events are **AG-UI's, exactly** ([engine protocol](#engine-protocol), decided on 2026-11-27). An earlier draft had nine names of its own; what became of each:

| Earlier draft | Now |
| --- | --- |
| `run_started` | `RUN_STARTED`, which also echoes the request |
| `text_delta` | `TEXT_MESSAGE_START`, `TEXT_MESSAGE_CONTENT`, `TEXT_MESSAGE_END` |
| `tool_call`, `tool_result` | `TOOL_CALL_START`, `TOOL_CALL_ARGS`, `TOOL_CALL_END`, then `TOOL_CALL_RESULT` |
| `approval_wanted` | `RUN_FINISHED` with the outcome `interrupt`, carrying the approval as a record |
| `approval_given` | a resume entry in the request that continues the run, echoed on the next `RUN_STARTED` |
| `artifact` | a result's parts; the artifact itself is A2A's, seen from outside the run |
| `limit_reached` | `RUN_FINISHED` with the outcome `interrupt`: the user may raise the limit and carry on, or finish (decided on 2026-11-27) |
| `run_finished` | `RUN_FINISHED` with the outcome success or `cancelled`; `RUN_ERROR` |

AG-UI adds what the earlier list lacked: reasoning, steps, events that say which of several models an item belongs to, and token usage.

**A run and its stretches.** A Tureen run is an A2A task: it lasts from the request to a terminal state. An AG-UI run is shorter: it ends whenever the agent needs an answer from outside. So one Tureen run is one or more AG-UI runs, here called **stretches** (a working name). A run with three approvals is four stretches.

Each frontend is a reader of that stream:

| Frontend | Reads the stream as |
| --- | --- |
| Conductor tab | the timeline |
| `tureen ... --json` | one AG-UI event per line on stdout |
| MCP server | `notifications/progress`, then the `tools/call` result |
| GNOME | notifications for a stretch that ends in an interrupt, and for a run that reaches a terminal state |
| Storage | the run's row and its numbered events, in tables shared by every interaction type ([Storage schema](storage-schema.md)) |

How a frontend follows a run, including one it joined late or lost touch with. The design follows OpenHands and Codex; the numbering rule is A2A's, from its version 1.1. The exact form is in the [specification](engine-protocol.md#the-inside-view-ag-ui-events):

- **A stored log and a live feed.** Each finished event is written to the run's log, given the run's next `sequence`, and only then sent. The number rises by exactly one each time, so a gap is proof of a missed event. Text as it is being typed and progress ticks are sent too, without a number, and are not stored piece by piece. There are two counters: `sequence` numbers a run's stored events and is Tureen's; `generation` is A2A's and counts changes to the run as seen from outside (its state, a message sent to it, a result).
- **Catching up by number.** A frontend says "everything after 41" and gets the log from there, then the live feed. A frontend with no position gets the log from its first event. Not by time: OpenHands moved away from timestamps after they went wrong, and AG-UI and A2A both forbid ordering by them.
- **Typing and the finished item.** Text arrives as increments to append, between a start and an end event that share the message's id. A frontend that joins in the middle is given the text so far as one piece, and then the increments as they come.
- **State is in the stream and on the run.** Inside a stretch, AG-UI's events say what is happening, and the closing event carries the token counts. Seen from outside, the run has one of A2A's states: submitted, working, waiting for an approval (`TASK_STATE_AUTH_REQUIRED`), waiting for an answer (`TASK_STATE_INPUT_REQUIRED`), or a terminal one (completed, failed, canceled, rejected). A notification or a list of runs needs only the state; a timeline needs the log.
- **Linked ids.** A tool result names the call it answers; calls made in one model reply share an id. A refusal is an event the model sees.
- **Nothing is deleted.** When a long run is summarised for the model, an event records which earlier events the model no longer sees. The log, the timeline and exports stay whole.
- **Pending work is read from the log, not held in memory.** A call waiting for approval is a call in the log with no result yet, and the stretch that asked has closed with an `interrupt` naming it. The waiting is therefore a stored fact. Answering starts the next stretch, and the engine runs whatever has no result; refusing appends a refusal as the result. After a crash or restart the same rule applies, and a call that was interrupted gets an error result so the conversation stays well formed. This is OpenHands' design and the reason its approvals survive a restart; it is also why AG-UI's way of asking, ending the stream, was chosen over a request sent in the middle of one.
- **The interface only draws.** In Newelle the message widget finds tool calls by reading the model's text, runs them, and a second loop elsewhere does the same for scheduled tasks. Here the engine is the only thing that runs tools, calls arrive as typed events, and text is never searched for something that looks like a call.
- **A slow reader is dropped, never waited for.** A frontend that can't keep up is disconnected and rejoins by number. The engine never blocks on a reader.
- **A versioned format with plain names.** Stored events are AG-UI events, whose type names are not class names, and each stretch records the protocol version of both sides on its first event. OpenHands tags each stored event with its Python class name and has no versions: a renamed class breaks old conversations, and a stored event loads only if the module defining it has been imported.

#### Threads, not asyncio

Tureen has no asyncio and its providers are blocking generators. OpenHands' engine, the one Python engine of this kind that was read, shows this works and where it goes wrong ([Reference projects](references.md)):

- **What to copy.** A run is a plain blocking loop on a worker thread. Listeners are plain functions called on that thread, the one that stores the event always first. Tools run on threads. A cancel flag is checked between steps and before each tool.
- **What not to copy.** It holds one lock around the whole step, model call and tools included, so "pause" or "send a message" from another thread waits until the step ends. In a GTK app that would freeze the window. Control goes to a run through a queue or flags that never wait.
- **Where Tureen is ahead.** OpenHands' blocking loop can't stop a model call or a tool in flight; only its asyncio twin can. Tureen's providers already stop mid-stream through `Gio.Cancellable`, so Stop can take effect at once on the one loop there is.
- **One loop, not two.** OpenHands keeps a blocking and an asyncio version of nearly every method, and its comments record deadlocks between them. Tureen writes the loop once.

For the two libraries that are asyncio-only (the MCP SDK, and ACP's), OpenHands uses one private event loop on a background thread per connection and calls into it from the blocking side with a time limit. If either library is used, that is the bridge.

The vocabulary is AG-UI's. An earlier draft followed Tau's, which is the clearest read and has the same shape: paired start and end events around each message and each tool call, deltas between them, and an error as an event like any other, not an exception. The one difference is that Tau's deltas each carry the whole message so far and AG-UI's are increments.

### MCP wire

The client and the server share `src/mcp/jsonrpc.py` (framing, ids, errors, cancellation) and the transports. It is Tureen's own code, not the official SDK ([decided on 2026-11-27](#mcp-sdk-or-own-json-rpc)); the SDK's type package is used in the tests only.

## What each feature needs

| | Runtime | Settings | Tools | Policy | Runs | MCP wire |
| --- | --- | --- | --- | --- | --- | --- |
| Conductor | uses | roles, limits | Tureen tools | all | loop, recipes | — |
| OS agent | uses | folders, rules | OS tools | risk classes | loop | — |
| MCP client | subprocesses | server list | MCP tools | per server | — | client |
| MCP server | a bridge to the daemon; HTTP in the daemon | port, token | Tureen tools | `mcp` profile | direct calls | server |
| Command line | a client of the daemon | defaults | any | terminal approver | direct calls, loop | — |
| GNOME | application actions, notifications | — | desktop tools | card, from a notification | events | — |

## Decisions that cut across features

Each has options and a provisional recommendation. Two are settled, both on 2026-11-27: the [process model](#process-model) and the [engine protocol](#engine-protocol). This page keeps the summary of each; the working is on its page under [Decisions](decisions/README.md), linked at the end of each section below. When a provisional answer changes, both are changed in the same pass.

### How the decisions connect

| Decision | Conductor | OS agent | MCP client | MCP server | Command line | GNOME |
| --- | --- | --- | --- | --- | --- | --- |
| [Process model](#process-model) (decided: a daemon) | a run in progress finishes after the window closes | the same; commands are children of the daemon | server connections are shared | `tureen mcp` is a bridge; HTTP listens in the daemon | a client; works without a display | D-Bus is application actions only; the search provider reads the database itself |
| [Engine interface](#re-architecting-the-existing-app) | the tab is a reader of events | the same | — | `tools/call` is a run | `--json` is the event stream | notifications are made from the event stream |
| [Agent engine: build or reuse](#agent-engine-build-or-reuse) (decided: build) | whose loop runs a recipe or a prompt | whose file and command tools | whose registry outside tools join | whose tools are served | what `tureen run` starts | whose events become notifications |
| [Engine protocol](#engine-protocol) (decided: existing protocols, composed) | the timeline reads AG-UI events; a run is an A2A task | the same | A2A agents as a further tool source; an AG-UI agent as a kind of provider; both later | a translating frontend; A2A beside it on the HTTP listener, later | `--json` prints AG-UI events | notifications are made from the events |
| [Settings storage](#settings-storage) | roles, allowed models, limits | folders, command rules | the server list | port, token, allowed models | default host and model | — |
| [MCP SDK or own code](#mcp-sdk-or-own-json-rpc) (decided: own code) | — | — | all of it | all of it | dependencies of `tureen mcp` | — |
| [Flatpak](#flatpak) | — | what `shell` and files can reach | stdio servers | how a client starts `tureen mcp` | the command's name | which integrations work |
| Policy and risk classes | approval card | what may run unasked | trust levels | the `mcp` profile | terminal prompts, `--yes` | approve from a notification |
| [One section or two](#where-agent-runs-live) | tab and history | tab and history | tool-set panel | how sessions are shown | `tureen run` options | desktop actions |
| GNOME 50 target | — | portals for screen control | — | — | — | every item |

When a decision is made or changed, each plan in its row is revised in the same pass.

### Process model

The command line, the stdio MCP server, the search provider and a D-Bus interface all need the engine without the window. Today `TureenApplication` is a single-instance `Adw.Application` with `DEFAULT_FLAGS` and no command-line options, each process has one storage writer thread (`OrderedWriter`), and `ModelUseRegistry` knows only about its own process.

**Decided on 2026-11-27: option C, a background daemon.** The four options that were weighed are kept below as the record.

| Option | How it works | For | Against |
| --- | --- | --- | --- |
| **A. Standalone core** | Every process that needs the engine starts its own runtime: the window, each `tureen` command, `tureen mcp`. | Works with the app closed, over SSH, in scripts and cron. No change to the app. An MCP client can start `tureen mcp` itself, as it expects to. A crash stays in one process. | Several processes write one database: needs the busy timeout, and a rule for who may migrate. "Model busy" and the model list cache are per process. No approval card unless a terminal is there. The window doesn't see a session made elsewhere until it reloads. |
| **B. Through the running app** | The window process is the only engine. Commands and `tureen mcp` are thin clients that call it over D-Bus, starting it hidden if needed. | One writer, one busy registry. Approvals always have a card. New sessions appear at once. | Needs a graphical session, so no SSH, cron or CI. Needs a full D-Bus API with streaming before the first command works. A hung window stops everything. |
| **C. Background daemon** | **Chosen.** A daemon with no GTK owns the engine. The window, the commands, MCP and the search provider are all its clients. | The cleanest split. One writer. Runs carry on when the window closes. The HTTP MCP server and the search provider have a natural home. | The largest change by far: every controller calls `AppContext` in process today, with Python generators and callbacks, and all of that becomes IPC. Images over D-Bus need file descriptors. The daemon and window can be different versions after an upgrade. **Noted on 2026-12-06:** the search provider is not a client of the daemon. It reads the database itself, read-only, as decided on 2026-11-27 ([step 8](development/step-8.md#where-the-pages-disagreed)). |
| **D. Standalone with hand-off** | A, plus a small D-Bus interface on the running app: ask for an approval, say that a session changed. | A's independence with B's approval card. The interface is three or four methods. It is a step towards C if C is ever wanted. | Two paths to test, with and without the app. Still several writers. |

With re-architecture accepted, the argument against C (the size of the change) no longer decided it, and C is the only option where there is one writer, one view of which models are busy, runs that can finish after the window closes, and an obvious home for the HTTP MCP server and shared MCP connections. What was decided with it:

| | |
| --- | --- |
| **The engine** | `tureen daemon`, a subcommand of the one launcher, with no GTK in its process. |
| **One engine, always** | The window, every command and `tureen mcp` are clients. One engine for each data folder, enforced by a lock file beside the socket. Nothing embeds a second engine beside a running one. Where no daemon can be started (no runtime folder), a command becomes the engine for its own lifetime, under the same lock. |
| **Its life** | Never started at login. When the last client has gone it finishes the runs in progress, notifies, and exits; with none in progress it exits after a few seconds. |
| **Starting** | The first client starts it as a detached child, on every kind of install. Native installs also ship optional systemd user units with socket activation. |
| **Where it is found** | A socket and a lock file in `$XDG_RUNTIME_DIR/tureen/`, or `$XDG_RUNTIME_DIR/app/<app id>/` in the Flatpak, which every instance shares ([D10 results](experiments/d10/results.md)). No bus is needed. |

The route is in two steps, and that order is decided too:

1. Define the **engine interface**: start a run, read its events, answer an approval, stop it, plus queries for hosts, models, sessions and settings. Move every existing tab onto it, in process. This is the re-architecture, and it is worth doing under any option.
2. Move the engine behind that interface into the daemon. The window becomes a client like the others. The frontends don't change, because the in-process form of step 1 is the same protocol without a socket.

Commands still work with no graphical session, because the daemon needs only a socket in the runtime folder and never the session bus. Where there is not even a runtime folder, the command is the engine itself, which is step 1's in-process form again.

Option D's hand-off interface is not built. With one engine, an approval asked by a command reaches the window as an ordinary request from the daemon.

The decision, what follows from it and what is still open inside it are in [Decisions: Process model](decisions/process-model.md).

#### What other projects did

Three projects with a desktop app and a command line on one engine were read ([Reference projects](references.md)). All three ended at the same shape, by different roads.

| Project | Arrangement | What it shows |
| --- | --- | --- |
| goose | The command line embeds the engine. The desktop app starts a local server process and talks to it over a protocol. Both share one SQLite database. | It began with two integration paths (in-process for the command line, a REST server for the desktop) and its own account is that "every new feature … had to be wired up in both places". The cure was one engine and one protocol for every client. |
| Codex | Every frontend is a client of one API layer. The terminal interface and the headless command embed that layer in process, through typed channels "with the same semantics as the wire protocol". A daemon is optional: the terminal interface attaches to one if it is running and otherwise falls back to its embedded copy. | Embedded and daemon can be one code path. Several clients can attach to one conversation; an approval request goes to all of them, the first answer wins, and the others are told to dismiss it. |
| OpenHands | One long-lived server per machine. The interface, scheduled automations and remote clients are all its clients. | Reconnect and replay, several frontends, and runs that outlive the window all come from this. So do its recurring troubles: the interface and the engine drifting apart in version, and lock files left by a crash hiding conversations. |

What this added, and what the decision made of each:

- **One protocol, two hostings.** The engine interface is not only an in-process API that could later be exposed; it is designed as the protocol from the start, and the in-process form is that protocol without a socket. Then "embedded" and "daemon" cannot drift.
- **Attach if present, embed if not.** This is Codex's rule. Tureen's is stricter: attach if present, start the daemon if not, and never run a second engine beside one that is running. The embedded form is kept for one case only, a command with no runtime folder, and it holds the same lock.
- **The approval channel must be out of the agent's reach.** Decided on 2026-11-27 for the case where it is not, an uncontained command ([C38](decisions/process-model.md#c38-telling-a-frontend-from-a-command-the-agent-started)): the daemon marks a connection that descends from a tool call and makes it read-only, and nothing on the session bus approves. That stops the obvious and the accidental; containment is the boundary. In OpenHands the server's access key is in a file the agent's own shell can read, so a command the agent runs could call the server and, it appears, answer its own approval prompt. A daemon's socket and secret must be unreachable from inside wherever the agent's commands run. This ties the process model to [containment](os-agent-computer-tools-use.md#containment-and-approval). It was then measured ([D2 results](experiments/d2/results.md)): a bubblewrap sandbox with the network off still reaches every socket in the runtime folder, the session bus among them, unless `/run` is hidden from it. With `/run` hidden, a socket there is out of reach. Where commands run with no sandbox ("ask by rule", or a Flatpak with host access), nothing hides the socket, and the secret is the only guard.
- **What a daemon costs in practice.** Clients inherit the environment the daemon started with, not their own (Codex documents this). Restarting it interrupts running work. Anything scheduled must run in exactly one process: goose starts a scheduler in each desktop server it spawns and nothing was found that stops duplicates. The window and the daemon must check each other's version.
- **Local hardening, where a socket is used.** A Unix socket in a directory only the user can enter, in preference to a TCP port; a secret passed by environment, never on the command line; a readiness check; terminate, then kill.

### Engine protocol

A decision the reading uncovered. If the engine interface is a protocol, which protocol?

**Decided on 2026-11-27.** The principle: Tureen is free to build its own protocol, but uses existing protocols as much as possible, and diverges only where necessary. So the protocol is a composition, each layer taken from the protocol made for it:

| Layer | Source |
| --- | --- |
| Framing, ids, errors, cancellation | JSON-RPC 2.0, one message per line; one module shared with the [MCP wire](#mcp-wire) |
| Events inside a run | AG-UI 1.0, exactly: its names, fields and rules, valid against its schema |
| A run seen from outside: states, listing, numbering, artifacts, parts; and everything a client sends | A2A 1.0, with the additions of the unreleased 1.1 |
| The answers permitted to an approval | ACP version 1's option kinds |
| Tool definitions; listing and paging in Tureen's own calls | MCP |
| Private additions | each source's own extension point |

Where two sources name the same thing, the layer decides, and each keeps its own spelling. Approvals follow AG-UI and A2A together: the stream of events ends in order to ask, and the run stays open, waiting. Where Tureen must depart from a source (a request that does not resend the whole history; several readers on one run; a number on every stored event; calls for sessions, hosts, models, collections and settings) the departure is listed with its reason in a register, begun on [the decision page](decisions/engine-interface-and-protocol.md#the-decision) and now kept in the specification.

**The specification** was written on 2026-11-27 and its open questions gone through the same day: [Engine protocol: specification](engine-protocol.md). In short: everything a client sends is A2A (`SendMessage` starts, steers or answers a run); the inside of a run comes back as AG-UI events on one method of Tureen's own; an approval leaves the run in A2A's `TASK_STATE_AUTH_REQUIRED`; and there are two counters, A2A's `generation` for the run and Tureen's `sequence` for its events. Pausing a run and fetching an image's bytes are calls of Tureen's own, since no source has them. Each interaction type was walked through it by hand.

The options as they were weighed, and the readings behind the decision, follow as the record.

| Option | For | Against |
| --- | --- | --- |
| **Tureen's own**, modelled on what works elsewhere | Fits exactly: decisions, images and collections are first-class, not squeezed into a coding agent's vocabulary. Codex's shape is a proven model: thread, turn, item; `item started`, deltas, `item completed`; approvals as requests from the engine with the list of answers allowed. | One more protocol in the world. Nothing outside Tureen speaks it. |
| **ACP, the Agent Client Protocol** | A standard that editors (Zed, JetBrains) and other agents speak. goose and OpenHands both use it. Tureen's engine could be driven from an editor, and Tureen could drive outside agents (see [Build or reuse](os-agent-computer-tools-use.md#build-or-reuse)). A Python library exists whose only dependency is pydantic. | Made for coding agents: a session has a working folder, and the agent may ask the client to read files and run terminals. One prompt is one whole turn. Nothing was seen for rejoining a run by position or for several clients on one session. Its own description is a protocol between code editors and coding agents. goose needed some sixty private extension methods beyond the standard. The specification has been read; what it does and does not cover is set out below. |
| **D-Bus** | Native to the desktop; activation and lifetime for free. | Poor at streaming and at large payloads such as images. Not reachable without a session bus. |
| **A2A, the Agent2Agent protocol** | A Linux Foundation standard at version 1.0, for one agent handing work to another. A task carries on with no client attached, several clients may watch one task, and nothing in it is about code: any media type, with results as named artifacts. | Made for agents that can't see inside each other, on principle: no tool-call events, no typed approvals, no cost. Rejoining by position only from the unreleased 1.1, and only if the server keeps the history. Every standard binding is HTTP. Read on 2026-11-27; see below. |
| **AG-UI, the Agent–User Interaction protocol** | Made for this very edge: an application and the agent its user talks to. The fullest events inside a run of any read (messages, tool calls with arguments and results, reasoning, steps, subagents, token usage), approvals as records with a schema for the answer, nothing about code, custom transports invited, and a specification with a schema and a test corpus. Its Python package needs only pydantic and no asyncio. | The application keeps the conversation and sends it whole with each request; the agent may keep nothing. One reader per run, no numbers on events, no rejoining, nothing sent to a running agent, and a run ends in order to ask for an approval. MIT, and carried largely by one company. Read on 2026-11-27; see below. |

ACP as OpenHands uses it, as the client driving an outside agent:

| | |
| --- | --- |
| Transport | JSON-RPC 2.0 over the standard input and output of a process the client starts. |
| Client to agent | `initialize`; `session/new` with a working folder and a list of MCP servers for the agent to use; `session/load` to resume; `session/prompt`, which returns when the turn ends; `session/cancel`. |
| Agent to client | `session/update` notices: pieces of the reply, pieces of reasoning, a tool call starting, its progress, token use. `session/request_permission` with the tool call and a list of answers to choose from. Requests to read and write files and to run terminals on the client's side. |

That is close in spirit to the engine interface here (start, events, answer an approval, stop), which is encouraging.

The [specification](https://agentclientprotocol.com/get-started/introduction) was then read (version 1, which is stable, and version 2, which is a preview and not frozen). ACP is governed jointly by Zed and JetBrains and licensed Apache-2.0. Measured against what Tureen's engine needs:

| Need | In ACP | Detail |
| --- | --- | --- |
| Approval with a list of permitted answers | Yes | `session/request_permission` carries options, each of kind `allow_once`, `allow_always`, `reject_once` or `reject_always`. The answer is the chosen option or `cancelled`. The same shape as the rule in [Policy](#policy). |
| A run that outlives its frontend | Partly | Sessions survive a disconnect and are rejoined with `session/resume`. Whether a turn in flight carries on with no client attached is left to the agent. |
| Several frontends on one run | Not defined | Version 2 says it "is up to the Agent" whether a session is active on more than one connection. |
| Rejoining by position | No | Version 1 replays the whole history (`session/load`) or none (`session/resume`). Version 2 allows replay from the start only. Positions within a history are a draft proposal. |
| A socket, for a daemon | Not yet | The only stable transport is the standard input and output of a process the client starts. HTTP and WebSocket are an active proposal. |
| Work that isn't coding | Partly | Content is general: text, images, audio, resources. Tool kinds are a coding agent's (`read`, `edit`, `delete`, `move`, `search`, `execute`, `think`, `fetch`, `other`). Model choice fits its configuration options. Nothing for comparing models or for collections. |
| No asyncio | Unclear | The wire format, one JSON message per line, is easy to speak from threads. The Python library describes "async base classes"; OpenHands bridges it through a background event loop. |

Two more things the reading showed. Version 2 changes a great deal (a prompt returns at once and the turn's end arrives as a state update; client-side file and terminal methods are removed; tool-call statuses gain `cancelled` and `paused`), so anything built on version 1 now will need reworking. And its extension rule is tidy and worth copying whatever is decided: private methods and values begin with an underscore, and extra data goes in a `_meta` field, never at the top level of a standard message.

The conclusion holds and is firmer. The three things ACP lacks (several frontends, rejoining by position, a socket) are the three the daemon route depends on, so ACP can't be the engine's own protocol today. It fits well as a way in and out: a translating frontend so editors can drive Tureen, and a client so Tureen can drive outside agents. Where Tureen's own protocol has the same concept as ACP, use ACP's names and shapes (permission options and their kinds, tool-call statuses, stop reasons such as `end_turn`, `max_tokens`, `refusal`, `cancelled`), so the translation is thin and a later move toward ACP is cheap. (As decided since: ACP's names are used for the permission options only. Tool-call statuses and the ways a run ends are AG-UI's and A2A's, by the precedence rule at the head of this section.)

A2A's specification was read on 2026-11-27, after the above was written. It and ACP are not rivals for one place. ACP joins a frontend to an agent it is operating, and shows it every step; A2A joins two agents that keep their workings to themselves. Measured against the same needs, A2A defines the two things ACP leaves to the agent (a run that outlives its frontend, several frontends on one run) and lacks the two a timeline can't do without (approvals with permitted answers, and sight of the tool calls). Neither has a stable local socket. So it can't be the engine's own protocol either. Its unreleased version 1.1, read from the development branch, adds a counter raised by one on every change to a task, a way to ask for a stream to continue after a given number (which the server may answer with a snapshot instead), a guard against acting on a stale view, and two-way messages to a running task. That is much of what [Runs and events](#runs-and-events) proposes, arrived at independently, and its design record defers a full ordered event log to a version 2. It adds no typed approvals and no sight of tool calls. It is a better fit than MCP for one thing these plans left for later: another program handing Tureen a whole piece of work and watching it as a task. And its task model (working, interrupted and terminal states; the whole state first on subscribing; a finished task never reopened; and from 1.1 its numbering of changes) is worth taking where ACP leaves the matter to the agent. The full reading is in [Decisions: Engine interface and protocol](decisions/engine-interface-and-protocol.md#ep10-a2a-the-agent2agent-protocol).

AG-UI was read the same day, third. It describes itself as the leg beside MCP (agent to tools) and A2A (agent to agents): agent to user. That is the edge the engine's own protocol serves, and AG-UI has the most complete account of what a run emits, with ordering rules, a JSON Schema and recorded streams as tests. Version 1.0 dates from 2026-09-17. It still can't be the engine's protocol, because it puts the conversation in the application: each request carries the whole history and state, one stream answers it, and the agent may remember nothing. So it has no numbered log, no second reader and no run without a reader, the same three things ACP leaves out. It also ends a run in order to ask for an approval and continues in a new one, where the design here keeps the run open; that difference was decided on purpose, for AG-UI's way. What it offers Tureen is a better source than ACP for the events inside a run, a form for the specification this plan still has to write, rules worth copying (every ending named from version 1; cancelled, failed and cut off kept apart; one accounting of tokens across providers), and one new way out: an agent someone built on a framework, used from a Tureen tab much as a provider is. The full reading is in [Decisions: Engine interface and protocol](decisions/engine-interface-and-protocol.md#ep11-ag-ui-the-agentuser-interaction-protocol).

The provisional answer that these readings led to was "Tureen's own protocol, shaped after Codex's and borrowing from each of the three what it was made for". The decision at the head of this section goes further: it does not borrow names, it uses each protocol as written at its own layer. ACP as a frontend that translates, A2A as a second such frontend and as a tool source for delegating to outside agents, and an AG-UI agent as something a tab can talk to, remain candidates for later, and each is now a thin translation. Look again when A2A 1.1 is released, since the decision depends on it, and when ACP version 2 and its socket transport are final.

Three questions that any choice had to answer, and the daemon's answers:

- Which process may run migrations? Only the engine, on starting. A client never does.
- How does the window learn that a command added a session? From the daemon's events, like any other client.
- Is "model busy" shared between processes? There is one registry, in the daemon.

The decision and what is still open inside it are in [Decisions: Engine interface and protocol](decisions/engine-interface-and-protocol.md). The three answers above are in [Process model](decisions/process-model.md#pm3-rules-for-engines-side-by-side).

### Agent engine: build or reuse

**Decided on 2026-11-27: Tureen builds its own.** What follows is the question as it was weighed.

Existing agent projects (Pi in TypeScript, Tau by Clarity as a Python port of it) already have a loop, file and command tools, sessions and events. Using one would not be an addition to this design but a replacement for its middle: the Tools, Policy and Runs layers, and a second model-provider layer beside `src/providers/`. That is why it is decided here and not in one plan.

The comparison, a layer-by-layer fit table and six options (native, native with borrowed code, depend, fork, Pi as an optional outside engine, embed) are in [OS agent: Build or reuse](os-agent-computer-tools-use.md#build-or-reuse).

OpenHands' engine has also been read. It is the nearest thing to a Python engine Tureen could build on: MIT, with a blocking run loop. It is also about 160,000 lines, needs Python 3.12 where Tureen supports 3.11, is built on litellm as its provider layer and on pydantic throughout, and reaches MCP through an asyncio library. It is the best model to learn from and, for the same reasons as Tau, not something to sit on top of.

Tau's source has since been read. Its core loop is small and its design sound; the code around it carries the vendor's own features, has no step limit, and has no usable licence text.

The decision: native layers, informed by those projects' designs. The layers a framework would replace (providers, tools, approval, events, storage) are the ones Tureen must own to keep one engine; the parts where a framework is ahead (edit semantics, output handling, context compaction, prompts) are small in code and can be learned from. Borrowing a single piece of code where the licence allows and the piece is worth it was part of the provisional answer; it is left to be judged piece by piece. Driving an outside agent as a second, optional kind of run is wanted as well (B6, answered yes on 2026-11-27); it sits beside Tureen's engine and does not replace any of it.

Worked through further in [Decisions: Agent engine, build or reuse](decisions/agent-engine-build-or-reuse.md).

### Settings storage

| Option | For | Against |
| --- | --- | --- |
| **A table in `tureen.db`** (key and JSON value) | One file, covered by the existing backup and migration. Works in any process. Holds lists and nested values. | No change signal between processes. Not visible to `gsettings` or dconf-editor. |
| **GSettings schema** | Native to GNOME. Change signals across processes. Binds to widgets. | Poor fit for lists of structures (allowed models, MCP servers). Needs a schema installed and compiled. dconf may be missing in a session-less shell. |
| **A file in `~/.config/tureen/`** | Editable by hand. The MCP server list could be the `mcpServers` JSON other programs use. Can live in dotfiles. | Two programs writing one file. A second source of truth beside the database. |

The two similar apps read are a caution about the alternatives: Newelle keeps every structured list as a JSON string in a GSettings key, 128 keys in all, with API keys among them in plain text; Alpaca keeps structured items as SQLite rows with a JSON column, which is closer to this table. Newelle's settings code also shows the cost of the JSON-string approach: every change rewrites a whole list, and two writers can lose each other's change.

**Decided on 2026-11-27: the database, as tables.** A key and value table for single values is in the [storage schema](storage-schema.md#settings). Decided the same day: GSettings is used for window state (size, maximized) and nothing else, since only the window reads it. Also decided that day, from the [settings inventory](settings-inventory.md): a table of its own for each list and each kind of rule; a profile is a layer of the store; only limits, allowed models, role bindings, system prompts and approval may be overridden by a session. [The layering rule](decisions/settings-storage.md#the-layering-rule) is decided too: seven layers, of which a recipe and a request may only tighten policy; rules and lists are read live by a running run; and one [order of the check](decisions/settings-storage.md#the-order-of-the-check) for every tool call. Still proposed: import and export of the MCP server list as JSON.

The decision, and what is still open inside it, is in [Decisions: Settings storage](decisions/settings-storage.md).

### MCP SDK or own JSON-RPC

**Decided on 2026-11-27: Tureen's own code at run time, for the client and the server, with `mcp-types` in the tests only.** What follows is the question as it was weighed; the decision is at the end.

The reading of the SDK (version 2.3; see [Reference projects](references.md)) changed what this decision is about. The protocol now has two forms. Revisions up to 2025-11-25 begin with an `initialize` handshake and keep a session. Revision 2026-07-28 has no handshake, no session and no `ping`; each request states its own version and capabilities, and servers no longer send requests to clients. A server must answer both forms, and a client must try the new one and fall back. That is roughly twice the protocol to write and to keep current.

| Option | For | Against |
| --- | --- | --- |
| **Own code for both** | No new dependencies. Matches how providers talk to hosts through `transport.py`: threads, libsoup, `Gio.Cancellable`. One HTTP stack. | Both protocol forms to write and follow by hand, an estimated 1,500 to 3,000 lines for tools only, without OAuth. The specification has just changed shape once and may again. |
| **Official `mcp` SDK for both** | Both forms, version probing, transports and OAuth, kept current by the protocol's own maintainers. | Asynchronous only (anyio), so it needs its own event-loop thread and a bridge to GLib. Its own HTTP client (httpx2) and server (Starlette, uvicorn) beside libsoup. With no client-only install, its 13 requirements on Linux resolve to 28 packages, 22 of them new to Tureen and three compiled (pydantic-core, cryptography, cffi). Among them are pydantic, anyio, starlette, uvicorn, sse-starlette, pyjwt with cryptography, and opentelemetry. Each needs a lock entry, and the compiled ones need Flatpak wheels for two architectures. Measured (D4): +37 MB installed in the Flatpak (+53%), 1.1 to 1.35 s to import on the slowest machine. |
| **Own transports on the SDK's types** | The SDK's message types are a separate package, `mcp-types`, needing only pydantic (five new packages in all). Tureen would take the definitions of both protocol forms from the source and write the transports and dispatch its own way. Measured (D4): +10 MB in the Flatpak, and Ubuntu 26.04's pydantic works with it. | pydantic, a compiled dependency, for types alone. Its import costs about 0.44 s natively and 0.6 s in the Flatpak on the slowest machine (D4). The behaviour (probing, fallback, sessions, resuming) is still Tureen's to write. |
| **Own server, SDK client** | The client is where the variety and the OAuth are. | Two implementations of one protocol in one program, and all the SDK's dependencies anyway. |

Newelle shows the SDK can be used from a GTK app: it runs each call in a new thread with a new event loop, a new session and, for stdio, a new server process. That is simple and safe, and too slow and stateless to copy; a real integration keeps one loop thread and long-lived sessions.

The provisional answer was "open, leaning to own transports, with `mcp-types` to be judged once its weight is known". Its weight was measured on 2026-11-27 ([D4 results](experiments/d4/results.md)): small in size, memory, work per message and upkeep, with import time the one real cost, about 0.44 s natively and 0.6 s in the Flatpak on the slowest machine.

**The decision** is a fifth option, not in the table: **own code for both, with the SDK's types as a judge in the tests.** At run time there is no SDK, no asyncio, no pydantic and one HTTP stack; Python 3.11 stays the minimum (A9). In the tests, every message Tureen writes is parsed with `mcp-types`, and the protocol's own conformance suite runs against the HTTP side of the client and the server in CI (C56, decided the same day; [MC5](decisions/mcp-sdk-or-own-code.md#mc5-knowing-our-own-code-is-right)). The reasons: the engine protocol and the agent engine are already Tureen's own on the same JSON-RPC module; the daemon does not linger, so the import would have been paid at the start of most MCP sessions; and a client that meets any server should read tolerantly and write strictly, which is what tests of its output check. The cost is the 1,500 to 3,000 lines and keeping them current. OAuth is not in the first version; the client is kept behind a narrow interface so that it could be written later or the client moved to the SDK. The stdio bridge, `tureen mcp`, relays lines and the daemon parses them, since the daemon owns the tools (C54, decided the same day).

Worked through further in [Decisions: MCP, the official SDK or our own code](decisions/mcp-sdk-or-own-code.md).

### Flatpak

**Decided on 2026-11-27** ([Containment and the Flatpak](decisions/containment-and-flatpak.md#the-decision)): the published manifest stays as described here. A user who grants nothing gets file tools on chosen folders and contained commands in a workspace; a folder grant gives contained commands in that folder; host access gives the host's tools, always inside the host's bubblewrap. A host command with no sandbox is never run from the Flatpak, and for the same reason it offers HTTP MCP servers only, for now.

The normal build is a Meson install that runs as an ordinary program. The Flatpak has `--share=network`, `--share=ipc`, Wayland, X11 fallback and `--device=dri`, and nothing else: no filesystem access and no way to start programs on the host. That affects three features:

| Feature | In the Flatpak as it is |
| --- | --- |
| OS agent | file tools work on folders picked in the file chooser; without host access, commands can be contained only in a folder the app has been granted or its own data folder, with the runtime's commands (no git, no compiler); with host access, in any folder with the host's tools |
| MCP client | cannot start stdio servers that need `npx`, `uvx` or `docker` |
| Command line | `flatpak run io.github.jackrabbithanna.Tureen chat ...` works, but is long; an alias or wrapper is needed |

The options are set out in [OS agent](os-agent-computer-tools-use.md#flatpak-options), since the agent is where they matter most.

Measured ([D3 results](experiments/d3/results.md)): `flatpak-spawn --sandbox` gives a real boundary inside the Flatpak with no change to the manifest, and Tureen's own data is out of its reach. It can't be given a folder picked in the file chooser. So the Flatpak has three levels, each a step the user takes: nothing granted, a folder granted, host access granted. A command is never run in the app's own sandbox, where it could read Tureen's database.

Measured ([D8 results](experiments/d8/results.md)): with host access, the host's bubblewrap can be started through `flatpak-spawn --host`, and D2's profile holds exactly as natively. It has the host's tools, costs 19 ms a command, and reaches folders picked in the file chooser through their real paths. So the third level is contained too. What differs between the second and third is who is trusted: with a folder grant Flatpak confines Tureen as well; with host access only Tureen's own code keeps commands inside the sandbox.

Measured ([D9 results](experiments/d9/results.md)): Landlock is no fourth level. In the app's own sandbox it restricts a command to a file-chooser folder, but the command still reaches the session bus, and the Flatpak portal starts processes for it outside the restriction. So with nothing granted, commands can't be contained in a file-chooser folder on this kernel (Landlock ABI 8).

Measured ([D10 results](experiments/d10/results.md)): every instance of the Flatpak shares `$XDG_RUNTIME_DIR/app/<app id>/`, so the daemon's socket and lock have a home there, and a daemon started by the first client outlives it. The host sees the same folder, so an uncontained host command can reach the Flatpak's daemon.

Worked through further in [Decisions: Containment and the Flatpak](decisions/containment-and-flatpak.md).

### Where agent runs live

An OS agent run and a Conductor run are the same thing with different tool sets. Should there be one section whose tab has tool-set switches, or a separate **Agent** section with its own defaults and its own history? Open; see [OS agent](os-agent-computer-tools-use.md#open-questions).

Worked through further in [Decisions: Sections, names and where tools run](decisions/sections-names-and-tools.md).

## Re-architecting the existing app

The new features are not added beside the existing app; the existing app moves onto the same engine. Otherwise there would be two ways of doing everything: a chat in a tab driven by `ChatController` and a view, and a chat from a command or an MCP client driven by a tool.

**Existing interaction types become runs.** A chat turn, a comparison, a model-to-model conversation, a decision and an image generation each become a run that produces the shared event stream. The tabs become readers of events, as the Conductor timeline is.

| Today | After |
| --- | --- |
| `ChatController`, `ComparisonController`, `ModelConversationController`, `DecisionController` and `ImageController` each call back into their view through `GLib.idle_add`, each with its own callback shape | one engine interface; each interaction type is a run kind with the same events |
| A view builds the request from its widgets (`ComposerInput`, draft controllers) | a view fills a plain request record; the engine validates and runs it |
| Part of the orchestration is in widgets (`widgets/comparison_view.py`, `model_manager.py`, `host_manager.py`, `TureenWindow.is_model_busy`) | all of it in the engine; widgets only display and collect input |
| Each tab type persists its own way through its store, all of them writing `messages` | runs are stored one way: a run's event log is the record, and `messages` is built from it (decided on 2026-11-27); the per-type run tables go entirely, replaced by one runs table, the event log and artifacts; drafts and session settings stay |
| Tool calling is a manual playground | the playground remains as a mode; real execution uses the shared registry and policy |
| Settings exist only per chat | a global settings store, with per-session overrides |

What this buys: every interaction type works from the command line, over MCP and as a Conductor tool with no adapter code, because the tab and the tool are the same run. The engine can be moved into another process without touching a view. And the test suite can drive every feature through one interface without widgets.

It is a large change to working code, so it is done one interaction type at a time, each behind the existing tests, in the order decision, image, comparison, model-to-model conversation, chat (decided on 2026-11-27). Decisions and images come first because their `prepare` and controller split is already closest to this shape, and chat last because it is the hardest and the most used. The result is released as a major version upgrade, with a warning that earlier sessions are not carried over. **Decided on 2026-11-27: all of it goes first.** Every existing interaction type moves onto the engine in the initial re-architecture, before any new feature is built. The storage is decided with it: the event log is the record, and old sessions are not migrated: the new store starts fresh. What is still open inside that is in [Decisions: Re-architecture scope](decisions/re-architecture-scope.md).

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

Each plan has its own phases. This is the order across plans. How steps 1 and 1b are cut into packages for building is in the [development plan](development/README.md), proposed on 2026-11-28.

| Step | What | From |
| --- | --- | --- |
| 1 | The engine interface and event stream; every existing tab moved onto it, one type at a time, before anything new is built (decided on 2026-11-27); runtime, settings store and Preferences, busy timeout, headless image conversion | this page |
| 1b | The engine moves into `tureen daemon`: the socket and its lock, starting on demand, stopping when the last client has gone, the window as a client. Placed here because every command in step 3 is a client; the placement is proposed, not yet discussed. | [Process model](decisions/process-model.md) |
| 2 | Tool types, registry, policy, the Tureen tools; and (decided on 2026-11-30) the chat's own tool loop, its card, and the policy's page in Preferences. The agent loop is step 4. | Conductor phase 1, without the agent loop; [the packages](development/step-2.md) |
| 3 | Direct commands: `chat`, `decide`, `image`, `search`, `models`, `tools call`; and (decided on 2026-12-01) `hosts`, `history`, `collections`, `settings`, `rules`, the activity record and completion | Command line, all phases but `run` and `recipe`; [the packages](development/step-3.md) |
| 4 | Agent loop, Conductor tab, run storage, approval and finished notifications **Decided on 2026-12-02:** the tab is in the Agents section; recipes, `tureen run`, `tureen recipe` and the Activity window are in this step. | Conductor phases 2 and 3; GNOME phase 1; [the packages](development/step-4.md) |
| 5 | MCP server: stdio through `tureen mcp`, then HTTP in the daemon | MCP server **Cut on 2026-12-04:** [the packages](development/step-5.md). |
| 6 | MCP client **Decided on 2026-12-04:** phases 1 to 3, and answering a server's questions. | MCP client **Cut on 2026-12-04:** [the packages](development/step-6.md). |
| 7 | OS tools: files and shell **Decided on 2026-12-05:** with the New Agent, containment natively and in the Flatpak, and a git tool. | OS agent ~~phase 1~~ phases 1 to 3 **Cut on 2026-12-05:** [the packages](development/step-7.md). |
| 8 | Search provider, application actions over D-Bus, quick ask **Decided on 2026-12-06:** with Open with for files; most of the actions were built in step 4. | GNOME phases 2 and 3 **Cut on 2026-12-06:** [the packages](development/step-8.md). |
| 9 | **Added on 2026-12-11,** after a review of steps 1 to 8: the loose ends the steps left; Run Again and Edit in a chat; settings export and import; a recipe for the New Agent with a check by a command; MCP roots; the Flatpak on a real desktop with D12; the release entry. | The steps' "Left open" tables; [Settings storage](decisions/settings-storage.md#still-open); **Cut on 2026-12-11:** [the packages](development/step-9.md). |
| 10 | **Begun on 2026-12-13,** when step 9 was closed without the release's version: what is built before the release, a package at a time as the user describes each. The first two: the agent's output cap is worked out for each model, and a reply cut off at its length while it reasoned is a failure in words and not an empty success, in every kind that asks a chat model. | The user's pages, the first [max-completion-tokens-prompt.md](max-completion-tokens-prompt.md); **being cut:** [the packages](development/step-10.md). **Also defined on 2026-12-13, planned and not built:** two host types, [Anthropic and Google Gemini](development/step-10.md#the-anthropic-and-gemini-host-types), each a provider module over Tureen's own transport; a model's reasoning carried between turns; and prompt caching, exact token counts, a PDF as input and web search by the host. **And, the same day:** [sub-agents](development/step-10.md#sub-agents-and-what-else-an-agent-has-elsewhere), which an agent starts and speaks to as its tools, each inside its parent's run with its events marked as its own; a time limit for a run; a project's instructions file; a plan the agent keeps; and commands that keep running. |
| Later | Recipe branches and loops, screen and input tools, MCP resources and prompts, Pi as an optional outside engine | **Noted on 2026-12-06:** also the GNOME page's phase 4 (desktop tools, the Files extension, a Shell extension), and in desktop search: collections, recipes and an "Ask Tureen" result. |

The order follows what depends on what, not what is quickest. Step 1 is the largest and is not a preliminary to hurry through: it is the re-architecture. Steps 5, 6 and 7 don't depend on each other and can be reordered. Step 3 comes before the agent loop on purpose: commands exercise every tool with no orchestrator and no interface, which is the cheapest way to find what is wrong with the tool layer.

## Glossary

| Term | Meaning |
| --- | --- |
| Tool | One capability: a name, a description, a JSON Schema for its input, one result shape. |
| Tool source | A module that supplies tools to the registry: Tureen, OS, MCP, desktop. |
| Tool set | The tools one consumer is given for one run. |
| Run | One piece of work and its record: steps, artifacts, cost, outcome. An A2A task. |
| Stretch | One AG-UI run inside a Tureen run: from its start, or from an answer, to its end or to the next question. A working name. |
| Generation | A2A's counter on a run. It rises by one for each change seen from outside: a state, a message sent to the run, a result. An answer to an approval names it, so a late answer is refused. |
| Sequence | Tureen's counter on a run's stored events. A frontend that lost touch asks for everything after a number. |
| Event | One item in a run's stream; what every frontend reads. An AG-UI event. |
| Artifact | A result kept in the run under a handle such as `text#1`. |
| Risk class | What a call does: `read`, `write`, `execute`, `network`, `paid`. |
| Approver | The way a run asks its user: card, terminal, or rules only. |
| Profile | Named policy defaults: `tab`, `cli`, `mcp`, `agent`. |
| Runtime | The engine started without a window. |
| Daemon | The one process that runs the engine, started as `tureen daemon`. Everything else is its client. |

## Open questions

Decided on 2026-11-27, when every open question was gone through:

- **Sections, names, tools in chat, outside calls (B1, B2, B3, C23):** see [Sections, names and where tools run](decisions/sections-names-and-tools.md#the-decision).
- **What the build order favours (B12):** agent work. Conductor, then the OS agent, as the order stands.
- **The daemon in the order (C45):** straight after step 1.
- **Upgrades (C41):** a newer client's version always takes over from an older daemon.
- **Later:** an editor driving Tureen over ACP, A2A, AG-UI agents in a tab, settings profiles, screen control, an OpenAI-form endpoint.

The questions as they stood:

- None of the six decisions above: all are decided. Containment and the Flatpak were decided on 2026-11-27 (contain where a sandbox works; the published Flatpak unchanged, with a workspace, a folder grant or host access, and host commands always in the host's bubblewrap); what is left is listed on [its page](decisions/containment-and-flatpak.md#still-open). Settings storage is decided (the database, as tables), the agent engine is decided (build), and so is MCP (own code). The process model and the engine protocol are decided; what is still open inside each is listed on its page ([process model](decisions/process-model.md#still-open), [engine protocol](decisions/engine-interface-and-protocol.md#still-open)). Each has a working page under [Decisions](decisions/README.md).
- ACP as a client for outside agents is wanted (B6, answered yes on 2026-11-27); when is not set. ACP as a translating frontend, so that an editor drives Tureen: yes or no? And when: it is still moving (version 2 is a preview). With the engine protocol composed from these three, each is now a thin translation. The same two questions for A2A, and for AG-UI, where the way out (an agent built on a framework, shown in a tab) has the better case. See [Engine interface and protocol](decisions/engine-interface-and-protocol.md#ep8-acps-two-roles).
- Inside the re-architecture, whose scope is decided (every interaction type first) and whose storage is decided (the event log is the record, `messages` is derived from it; C58): and the new schema, which has a first draft in [Storage schema](storage-schema.md). Decided on 2026-11-27: the old session rows are deleted at the upgrade; the schema is whatever is best for the re-architected app, with the per-type run tables gone, shared tables named `runs`, `run_events` and `artifacts`, a lean derived `messages`, and tabs replaying the log; the re-architected version is released as a major version upgrade, with a warning to users; the order is decision, image, comparison, model-to-model conversation, chat; old sessions are not migrated, while hosts, collections and keys are kept; deleting a session removes its log; the derived table marks which messages are current, so a retry, and later a regeneration or an edit, is a new run that supersedes. See [Re-architecture scope](decisions/re-architecture-scope.md#still-open).
- Does anything in use today need a version newer than GNOME 50 provides?
- One section for all runs, or Conductor and Agent apart? This and the three questions below are worked through in [Sections, names and where tools run](decisions/sections-names-and-tools.md).
- Should chat tabs be able to run tools for real (Tureen, MCP and OS tools) beside the manual playground, or do tools only run in Conductor and Agent tabs?
- Does a command-line or MCP call leave a session in the window's history by default?
- Naming: is "Conductor" still the right name once its loop also drives the OS agent?
