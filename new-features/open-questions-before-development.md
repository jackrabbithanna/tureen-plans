# Open questions before development

Collected on 2026-11-25 from the plans in this folder and from [Reference projects](references.md). Nothing here is settled. Each entry links to where the question is argued; this page only gathers them, so the argument stays in one place.

The "Open questions" sections of the plans are not the whole list. Three other kinds of thing were also unsettled and are gathered here: decisions that carry a provisional answer in the body of a plan, things that can only be settled by measuring, and facts nobody has looked up yet.

How to read the lists: questions are numbered so they can be referred to (A3, C2). "Leaning" is the provisional answer in the plans, where there is one. A decision in one plan can change the others, so the first two groups should be settled before the rest.

## A. Decisions the architecture rests on

Settle these first. Each changes several plans.

| | Question | Leaning | What it changes | Where |
| --- | --- | --- | --- | --- |
| A1 | **Process model.** Does a command or the MCP server run its own engine, go through the running app, or use a background daemon? | A daemon as the destination, reached in steps through one engine interface: attach to a daemon if one is running, embed the engine if not. | Everything headless: command line, MCP server, scheduled recipes, shared MCP connections, GNOME background running. | [Process model](architecture.md#process-model) |
| A2 | **Engine protocol.** If the engine interface is a protocol, which one? | Tureen's own, shaped after Codex's and using ACP's names. ACP as a translating frontend. | The event format every frontend reads; how hard later ACP support is. | [Engine protocol](architecture.md#engine-protocol) |
| A3 | **Build the engine or reuse one.** | Build, learning from Tau, Codex, goose and OpenHands; borrow code only where a piece is worth it. | The size of the work. | [Agent engine](architecture.md#agent-engine-build-or-reuse), [Build or reuse](os-agent-computer-tools-use.md#build-or-reuse) |
| A4 | **How far the re-architecture goes first.** Every existing interaction type becomes a run before any new feature, or decisions and images first with Conductor built alongside? | None. | How long before anything new is visible; how much of the app is touched at once. | [Re-architecting the existing app](architecture.md#re-architecting-the-existing-app) |
| A5 | **Settings storage.** A table in the database, GSettings, or a file? | The table. | Preferences, the command line (must read settings with no session), import and export. | [Settings storage](architecture.md#settings-storage) |
| A6 | **MCP: the official SDK or our own code.** | Open, leaning to our own transports, perhaps on the SDK's type package. | Brings asyncio and pydantic into the app or keeps them out. Applies to client and server. | [MCP SDK or own JSON-RPC](architecture.md#mcp-sdk-or-own-json-rpc) |
| A7 | **Containment or rules for commands.** Run commands in a sandbox and ask only to leave it, or run them with full rights and ask by rule? | Contain where a sandbox works; rules at its edge and where it doesn't. D2 supports this for a native install on Ubuntu 26.04, with a stricter profile than first planned (`/run` and the home folder hidden). | The approval settings, the number of prompts, the Flatpak story, and how safe a daemon is. | [Containment and approval](os-agent-computer-tools-use.md#containment-and-approval) |
| A8 | **Flatpak.** Which of the six options for the published Flatpak? | Portals plus host access the user turns on; containment as a setting in every build. | What the Flatpak build can do, and what the store listing says. | [Flatpak options](os-agent-computer-tools-use.md#flatpak-options) |
| A9 | **New dependencies.** pydantic comes with the MCP type package and with the ACP library. Python 3.11 stays the minimum? | Not discussed in the plans. | The Flatpak manifest and distribution packaging. Follows from A2 and A6. | [MCP SDK or own JSON-RPC](architecture.md#mcp-sdk-or-own-json-rpc) |

How they connect: A1 decides whether A2 matters now or later. A6 and A9 go together. A7 and A8 go together, and A7 bears on A1, because a daemon's approval channel has to be out of reach of the commands the agent runs.

## B. What Tureen should be

Questions of scope and product, not of engineering. Only you can answer these.

| | Question | Leaning | Where |
| --- | --- | --- | --- |
| B1 | **One section or two.** Is the OS agent a Conductor tab with more tools, or its own section with its own history? | None. The engine is the same either way. | [Where agent runs live](architecture.md#where-agent-runs-live) |
| B2 | **Is "Conductor" still the right name** once its loop also drives the OS agent? | None. | [Open questions](architecture.md#open-questions) |
| B3 | **Tools in chat tabs.** Can an ordinary chat run tools for real, or only Conductor and Agent tabs? | None. | [Where the tools appear](mcp-client.md#where-the-tools-appear) |
| B4 | **One kind of recipe or two.** Replayed steps, prepared prompts, or one format holding both? | Both are useful; not decided. | [Two kinds of recipe](conductor.md#two-kinds-of-recipe) |
| B5 | **Scheduled recipes.** Wanted? | None. If yes, a daemon is needed (A1). | [Two kinds of recipe](conductor.md#two-kinds-of-recipe) |
| B6 | **Outside agents.** Should Tureen be able to drive Claude Code, Codex, goose or Pi over ACP, and be driven from an editor? | Later, if at all. | [Engine protocol](architecture.md#engine-protocol), [Build or reuse](os-agent-computer-tools-use.md#build-or-reuse) |
| B7 | **The agent as an MCP tool.** Should other programs be able to start a whole Conductor run through the MCP server? | Later. | [What is offered](mcp-server.md#what-is-offered) |
| B8 | **Settings profiles.** Named sets of settings, as Newelle has? | Later, if wanted. | [Settings](architecture.md#settings) |
| B9 | **Seeing and controlling the screen.** Still wanted after files and commands, and how soon? | Later. | [Seeing and controlling the screen](os-agent-computer-tools-use.md#seeing-and-controlling-the-screen-later) |
| B10 | **Start at login and background running.** Wanted at all? | None. | [Background running](gnome-desktop-integration.md#5-background-running) |
| B11 | **Other desktops.** Is anything beyond GNOME worth a later look? | None. | [Open questions](gnome-desktop-integration.md#open-questions) |
| B13 | **How much to lean on Ubuntu.** A host type for Ubuntu's Inference Manager, installing its models from Tureen, a snap of Tureen. | The host type, yes; the rest open. | [Ubuntu](ubuntu-inference-and-warty.md#open-questions) |
| B15 | **Tureen's models for other programs over an OpenAI-form endpoint,** beside the MCP server, and through it perhaps as a provider inside Inference Manager. | A candidate; paid models never behind an endpoint with no token. | [Local or remote](ubuntu-inference-and-warty.md#local-or-remote) |
| B14 | **Quick ask, with Ubuntu's launcher coming:** build it, shrink it, or leave it out? | None. | [Rival or neighbour](ubuntu-inference-and-warty.md#rival-or-neighbour) |
| B12 | **Which opportunities to aim at.** A model evaluation bench, a local model router for other agents, desktop automation, private document work. The choice orders the build. | Not in the plans; raised in conversation. | [Build order](architecture.md#build-order) |

## C. Design questions within one feature

These can be settled one plan at a time, after groups A and B.

### Conductor and the loop

| | Question | Leaning | Where |
| --- | --- | --- | --- |
| C1 | Orchestrator system prompt: fixed, or editable per tab? | None. | [Open questions](conductor.md#open-questions) |
| C2 | Cost budget: is the summed host cost good enough when local hosts report none? | Offered, off by default. | [Guardrails](conductor.md#guardrails) |
| C3 | Stream a tool's text into its card while the orchestrator waits, or show it when done? | None. | [UI](conductor.md#ui) |
| C4 | The same model as orchestrator and writer: release it between turns, or allow reuse within a run? | None. | [Open questions](conductor.md#open-questions) |
| C5 | Show generated images to a vision-capable orchestrator? | Off by default. | [Open questions](conductor.md#open-questions) |
| C6 | Long runs: when the conversation outgrows the model's context, cut, summarise, or stop? | Summarise, recorded as an event, after Tau's and OpenHands' designs. | [Runs and events](architecture.md#runs-and-events), [Lessons](os-agent-computer-tools-use.md#lessons-from-other-projects) |
| C7 | The timeline widget: a list view over the run's events, or one widget per row? | Try the list view first. | [UI](conductor.md#ui) |

### OS agent

| | Question | Leaning | Where |
| --- | --- | --- | --- |
| C8 | Edit format: exact-text tool call, search-and-replace block, whole file, a patch, or by model? | After D1: exact text as the default; search-and-replace as a setting per model and for models without tool calling; whole file only as `write`; no patch format. Still open: who chooses the format for a model (the user, a shipped list, or Tureen after watching failures). | [Edit format](os-agent-computer-tools-use.md#edit-format) |
| C9 | Secrets in files: should `~/.ssh`, `.env` and the like always ask before being read, even inside the working folder? | None. | [Open questions](os-agent-computer-tools-use.md#open-questions) |
| C10 | Refuse to edit a folder with uncommitted changes unless told to? | None. | [Undo](os-agent-computer-tools-use.md#undo) |
| C31 | Git inside the sandbox: all of `.git` read-only, so every commit and add asks to run outside, or only its hooks and configuration? | None. Raised by D2. | [Open questions](os-agent-computer-tools-use.md#open-questions) |
| C32 | The home folder is hidden in the sandbox by default. Who decides which folders under it a project's tools need? | None. Raised by D2. | [Open questions](os-agent-computer-tools-use.md#open-questions) |
| C33 | Files in the working folder with hard links to outside it: bind each read-only, or warn? | None. Raised by D2; the remedy is not yet tried. | [What was measured](os-agent-computer-tools-use.md#what-was-measured-about-the-sandbox) |
| C11 | Long commands: kill at a time limit, or hand control back with the command still running? | The second, after the first version. | [Lessons](os-agent-computer-tools-use.md#lessons-from-other-projects) |

### MCP server

| | Question | Leaning | Where |
| --- | --- | --- | --- |
| C12 | Who approves a call from an outside client: Tureen's user at Tureen's card, or the client's user through the client? | Both exist as approvers; the default is not chosen. | [Policy for outside clients](mcp-server.md#policy-for-outside-clients) |
| C13 | A token for stdio? Any program running as the user can start `tureen mcp`. | The empty allowed-models list and approval are the protection. Is that enough? | [stdio](mcp-server.md#stdio-tureen-mcp) |
| C14 | Image results: inline, a file path, or a resource link? | None. | [Open questions](mcp-server.md#open-questions) |
| C15 | Send partial text as progress, or only a count? | None. | [Open questions](mcp-server.md#open-questions) |

### MCP client

| | Question | Leaning | Where |
| --- | --- | --- | --- |
| C16 | OAuth in the first version, or only servers that take a token in a header? | Header tokens first. | [Open questions](mcp-client.md#open-questions) |
| C17 | With many tools, send every definition or let the model search for them? | Search, as Newelle and goose do; not decided. | [Open questions](mcp-client.md#open-questions) |
| C18 | Share one running server between the window and commands? Only possible with a daemon (A1). | Follows A1. | [Open questions](mcp-client.md#open-questions) |
| C19 | Which of the practices in "What others do" to take: env deny-list, package malware check, required servers, name repair. | Each is a candidate. | [What others do](mcp-client.md#what-others-do) |

### Command line

| | Question | Leaning | Where |
| --- | --- | --- | --- |
| C20 | Interactive chat (`-i`), or is the window the place for conversations? | None. | [Open questions](tureen-cli.md#open-questions) |
| C21 | Is `tureen "question"` a chat, or too easy to trigger by mistake? | None. | [Open questions](tureen-cli.md#open-questions) |
| C22 | Save nothing unless asked, or log everything unless switched off? | Nothing unless asked. `llm` does the opposite, for good reasons. | [Sessions](tureen-cli.md#sessions) |
| C23 | Do command-line and MCP calls appear in the window's history? | None. | [Open questions](architecture.md#open-questions) |
| C24 | Short ids for hosts, for typing? | None. | [Open questions](tureen-cli.md#open-questions) |
| C25 | Is plain text output a stable format, or only `--json`? | None. | [Conventions](tureen-cli.md#conventions) |
| C26 | Manage hosts and keys from the command line, or only in the window? | None. | [Open questions](tureen-cli.md#open-questions) |

### GNOME

| | Question | Leaning | Where |
| --- | --- | --- | --- |
| C27 | Search provider: on by default? Titles only, or message text too? | None. | [Search provider](gnome-desktop-integration.md#6-search-provider) |
| C28 | Approve a paid call from a notification, or always open the window first? | None. | [Notifications](gnome-desktop-integration.md#1-notifications) |
| C29 | Quick ask: one default model, or a picker in the small window? Its own view, or the main window's chat borrowed? | None. | [Quick ask](gnome-desktop-integration.md#8-quick-ask) |
| C30 | A custom D-Bus interface, or application actions only until something needs more? | Actions first. | [D-Bus interface](gnome-desktop-integration.md#7-d-bus-interface) |

## D. Things to measure

These can't be settled by thinking. Each needs a small experiment, and several of them need nothing built first beyond a script.

| | What to measure | Decides | Where |
| --- | --- | --- | --- |
| D1 | **Measured, 2026-11-25 and 26.** How well the local models people actually run manage tool calling, and exact-text edits. Five models from 3.7B to 27B on Ollama, LM Studio and OpenRouter. Native tool calling works (87% of calls right, none malformed); the exact-text edit tool is the best default; no fallback is needed now; about 9B is the smallest size to recommend for the loop; thinking off by default. Not covered: the same model on two servers, files over 400 lines, long conversations, Conductor's own tools. | C8, the fallback for models without tool calling, and how much of the design small models can use at all. | [D1 results](experiments/d1/results.md), [What was measured](os-agent-computer-tools-use.md#what-was-measured), [Small local models](architecture.md#small-local-models) |
| D2 | **Measured, 2026-11-27, on one machine** (Ubuntu 26.04.1, aarch64). Whether a bubblewrap sandbox starts on the target systems. It starts with no step by the user, but only as the distribution's `/usr/bin/bwrap`: a copied or bundled bwrap, and bwrap inside the Flatpak, are refused. The profile first planned was not a boundary (the session bus was reachable and a command left through it; the home folder was readable); with `/run` and the home folder hidden it is, except for hard links that already exist. Not covered: other distributions, x86, a snap, the profile with the network allowed. | A7. | [D2 results](experiments/d2/results.md), [What was measured](os-agent-computer-tools-use.md#what-was-measured-about-the-sandbox) |
| D3 | Whether `flatpak-spawn --sandbox` gives a usable inner sandbox from inside the Flatpak. D2 confirmed bubblewrap itself can't start there, so this is the only route to containment in the Flatpak short of host access. If it fails, Landlock is the one mechanism left to try. | A7, A8. | [Flatpak options](os-agent-computer-tools-use.md#flatpak-options) |
| D4 | The weight of the MCP type package and of pydantic: import time, size in the Flatpak. | A6, A9. | [MCP SDK or own JSON-RPC](architecture.md#mcp-sdk-or-own-json-rpc) |
| D5 | Start-up time of a command with the engine embedded, against attaching to a running one. | A1. | [How it starts](tureen-cli.md#how-it-starts) |
| D7 | Inference Manager with one small provider installed: chat, streaming, a tool call, an embedding, and on a larger machine a decision. Whether the Flatpak reaches it. | The host type's design; whether decisions work through it. | [Phases](ubuntu-inference-and-warty.md#phases) |
| D6 | Whether the keyring can be read with no desktop session (SSH, cron). | How keys reach a headless command. | [Keys without a keyring](tureen-cli.md#keys-without-a-keyring) |

## E. Facts to look up

Nobody has checked these yet. None needs a decision, only reading.

| | Fact | Bears on | Where |
| --- | --- | --- | --- |
| E1 | Does anything Tureen uses today need more than GNOME 50 provides? | The compatibility target. | [Compatibility target](gnome-desktop-integration.md#compatibility-target) |
| E2 | Which portals, at which versions, GNOME 50 implements, and which portal release Ubuntu 26.04 ships. | Background running, global shortcuts, screen control. | [Still unknown](references.md#still-unknown) |
| E3 | Which MCP protocol form the clients people use send today. | Which form is built and tested first (A6). | [Protocol](mcp-server.md#protocol) |
| E4 | Whether the ACP Python library can be used without asyncio, and the unread ACP proposals. | A2, B6. | [Still unknown](references.md#still-unknown) |
| E5 | Pi's own code and licence. Only its documentation and Tau's port were read. | A3, B6. | [Still unknown](references.md#still-unknown) |
| E7 | What Canonical publishes about Warty's architecture in January 2027: how it is built, where its models come from, whether applications can plug in. | B14, and which of the GNOME, MCP and command-line entry points matter most on Ubuntu. | [Warty](ubuntu-inference-and-warty.md#warty) |
| E6 | Two claims about Codex come from memory of older versions, not its current source. | Nothing rests on them; marked where they appear. | [Still unknown](references.md#still-unknown) |

## A suggested order

1. Read [the overview](architecture.md), then group B. What Tureen should be decides how much of group A is needed: scheduled recipes (B5) and background running (B10) are what make a daemon necessary.
2. Run D1 and D2. Both are cheap, need nothing built, and change the answers to A3, A7 and C8. D1 is done. It supports A3's leaning (the edit and tool-calling behaviour a framework would bring is small, and now measured) and gives C8 its answer. D2 is done on one machine. It supports A7's leaning for a native install and tightens the profile. It leaves the Flatpak (A8) resting on D3, which is next.
3. Settle A1 and A2 together, then A7 with A8, then A6 with A9.
4. Settle A4, which sets the first piece of work.
5. Group C, one plan at a time, as each comes up in the [build order](architecture.md#build-order).
