# Open questions before development

Collected on 2026-11-25 from the plans in this folder and from [Reference projects](references.md). Little here is settled; what is, says so in its row with the date. Each entry links to where the question is argued; this page only gathers them, so the argument stays in one place. The decisions in group A, and B1 to B3, also have a working page each under [Decisions](decisions/README.md), linked as "working page" in the last column.

The "Open questions" sections of the plans are not the whole list. Three other kinds of thing were also unsettled and are gathered here: decisions that carry a provisional answer in the body of a plan, things that can only be settled by measuring, and facts nobody has looked up yet.

How to read the lists: questions are numbered so they can be referred to (A3, C2). "Leaning" is the provisional answer in the plans, where there is one. A decision in one plan can change the others, so the first two groups should be settled before the rest.

## A. Decisions the architecture rests on

Settle these first. Each changes several plans.

| | Question | Leaning | What it changes | Where |
| --- | --- | --- | --- | --- |
| A1 | **Decided on 2026-11-27: a background daemon.** Process model. `tureen daemon` owns the engine, and the window, every command and `tureen mcp` are its clients. One engine for each data folder, always, enforced by a lock. The first client starts it; systemd units are optional on native installs. It is never started at login, and when its last client has gone it finishes the runs in progress and exits. Built after every tab is on the engine interface in process. | Settled. What is open inside it is C38 to C45, D5, D6, D11 and D12. | Everything headless: command line, MCP server, shared MCP connections, what happens to a run when the window closes, the size of the D-Bus interface. | [Process model](architecture.md#process-model); [working page](decisions/process-model.md) |
| A2 | **Decided on 2026-11-27: existing protocols, composed.** Engine protocol. The principle: use existing protocols as much as possible and diverge only where necessary. Events inside a run are AG-UI 1.0's, exactly. A run seen from outside is an A2A task, with the numbering of the unreleased 1.1. The answers permitted to an approval are ACP's option kinds. Framing is JSON-RPC 2.0. An approval ends the stream of events and leaves the run waiting. Each departure from a source is listed with its reason. | Settled. The specification has a first draft, written on 2026-11-27 and not yet discussed ([Engine protocol: specification](engine-protocol.md)); its open questions were gone through the same day (C47, C48 and C50 to C53 are answered; C46 and C49 are proposals not yet discussed), and the decision depends on A2A 1.1 being released much as read (E8). | The event format every frontend reads and `--json` prints; how thin later ACP, A2A and AG-UI support is. | [Engine protocol](architecture.md#engine-protocol); [working page](decisions/engine-interface-and-protocol.md) |
| A3 | **Build the engine or reuse one.** | Build, learning from Tau, Codex, goose and OpenHands; borrow code only where a piece is worth it. | The size of the work. | [Agent engine](architecture.md#agent-engine-build-or-reuse), [Build or reuse](os-agent-computer-tools-use.md#build-or-reuse); [working page](decisions/agent-engine-build-or-reuse.md) |
| A4 | **How far the re-architecture goes first.** Every existing interaction type becomes a run before any new feature, or decisions and images first with Conductor built alongside? | None. | How long before anything new is visible; how much of the app is touched at once. | [Re-architecting the existing app](architecture.md#re-architecting-the-existing-app); [working page](decisions/re-architecture-scope.md) |
| A5 | **Settings storage.** A table in the database, GSettings, or a file? | The table. | Preferences, the command line (must read settings with no session), import and export. | [Settings storage](architecture.md#settings-storage); [working page](decisions/settings-storage.md) |
| A6 | **MCP: the official SDK or our own code.** | Open, leaning to our own transports, perhaps on the SDK's type package. | Brings asyncio and pydantic into the app or keeps them out. Applies to client and server. | [MCP SDK or own JSON-RPC](architecture.md#mcp-sdk-or-own-json-rpc); [working page](decisions/mcp-sdk-or-own-code.md) |
| A7 | **Containment or rules for commands.** Run commands in a sandbox and ask only to leave it, or run them with full rights and ask by rule? | Contain where a sandbox works; rules at its edge and where it doesn't. D2 supports this for a native install on Ubuntu 26.04, with a stricter profile than first planned (`/run` and the home folder hidden). D8 closes the hard-link gap (bind each such file read-only) and adds that Tureen's data folder is hidden always, not only with the home folder. D9: Landlock is not a fallback where bubblewrap can't start (a command still reaches the bus and leaves); at most a seat belt beneath "ask by rule" (C37). | The approval settings, the number of prompts, the Flatpak story, and how safe a daemon is. | [Containment and approval](os-agent-computer-tools-use.md#containment-and-approval); [working page](decisions/containment-and-flatpak.md) |
| A8 | **Flatpak.** Which of the six options for the published Flatpak? | Portals plus host access the user turns on; containment as a setting in every build. After D3: the Flatpak can contain commands without host access, but only in folders granted with `--filesystem=` or inside its own data folder, and with the runtime's few tools. Commands never run in the app's own sandbox. After D8: with host access, commands can be contained in the host's bubblewrap as on a native install, with the host's tools and in file-chooser folders; but then only the commands are confined, not Tureen. The choice is whom the user trusts (CF8). After D9: without host access, nothing contains commands in a file-chooser folder; Landlock restricts them there but doesn't contain them. | What the Flatpak build can do, and what the store listing says. | [Flatpak options](os-agent-computer-tools-use.md#flatpak-options); [working page](decisions/containment-and-flatpak.md) |
| A9 | **New dependencies.** pydantic comes with the MCP type package and with the ACP library. Python 3.11 stays the minimum? | Not discussed in the plans. The engine protocol (A2) does not need pydantic: AG-UI's schema can be checked with `jsonschema`, which Tureen already requires (proposed, C49). So A9 now follows from A6 alone, and from ACP's library if that is ever used. | The Flatpak manifest and distribution packaging. Follows from A6. | [MCP SDK or own JSON-RPC](architecture.md#mcp-sdk-or-own-json-rpc); [working page](decisions/mcp-sdk-or-own-code.md#mc2-what-a-new-compiled-dependency-costs-here) |

How they connect: A1 and A2 are decided, and are two halves of one design: a daemon, and what it speaks. A6 and A9 go together. A7 and A8 go together, and A7 bears on A1, because the daemon's approval channel has to be out of reach of the commands the agent runs.

## B. What Tureen should be

Questions of scope and product, not of engineering. Only you can answer these.

| | Question | Leaning | Where |
| --- | --- | --- | --- |
| B1 | **One section or two.** Is the OS agent a Conductor tab with more tools, or its own section with its own history? | None. The engine is the same either way. | [Where agent runs live](architecture.md#where-agent-runs-live); [working page](decisions/sections-names-and-tools.md) |
| B2 | **Is "Conductor" still the right name** once its loop also drives the OS agent? | None. | [Open questions](architecture.md#open-questions); [working page](decisions/sections-names-and-tools.md#ui3-the-name-b2) |
| B3 | **Tools in chat tabs.** Can an ordinary chat run tools for real, or only Conductor and Agent tabs? | None. | [Where the tools appear](mcp-client.md#where-the-tools-appear); [working page](decisions/sections-names-and-tools.md#ui4-tools-in-chat-tabs-b3) |
| B4 | **One kind of recipe or two.** Replayed steps, prepared prompts, or one format holding both? | Both are useful; not decided. | [Two kinds of recipe](conductor.md#two-kinds-of-recipe) |
| B5 | **Scheduled recipes.** Wanted? | None. The daemon gives them one scheduler, but they would fire only while Tureen is in use, since it is not started at login (B10). | [Two kinds of recipe](conductor.md#two-kinds-of-recipe) |
| B6 | **Outside agents.** Should Tureen be able to drive Claude Code, Codex, goose or Pi over ACP, and be driven from an editor? | Later, if at all. Cheaper since A2: the option kinds are already ACP's. | [Engine protocol](architecture.md#engine-protocol), [Build or reuse](os-agent-computer-tools-use.md#build-or-reuse) |
| B7 | **The agent as an MCP tool.** Should other programs be able to start a whole Conductor run through the MCP server? | Later. A2A is the better carrier, and a run is already an A2A task (A2); see B16. | [What is offered](mcp-server.md#what-is-offered) |
| B16 | **A2A.** Should Tureen be an A2A agent, so that other agents can hand it a piece of work as a task, and should it be able to delegate to outside A2A agents as a further tool source? | Later, if at all. Neither blocks anything. Cheaper since A2: the run calls are already A2A's operations. | [A2A](decisions/engine-interface-and-protocol.md#ep10-a2a-the-agent2agent-protocol) |
| B17 | **AG-UI.** Should a Tureen tab be able to talk to an agent that speaks AG-UI, such as one built on LangGraph or Pydantic AI, in the way it talks to a provider? And should Tureen be such an agent for other applications? | Later, if at all. The first has the better case; the second has the weakest of all the ways in. Neither blocks anything. Cheaper since A2: the events are already AG-UI's. | [AG-UI](decisions/engine-interface-and-protocol.md#ep11-ag-ui-the-agentuser-interaction-protocol) |
| B8 | **Settings profiles.** Named sets of settings, as Newelle has? | Later, if wanted. | [Settings](architecture.md#settings) |
| B9 | **Seeing and controlling the screen.** Still wanted after files and commands, and how soon? | Later. | [Seeing and controlling the screen](os-agent-computer-tools-use.md#seeing-and-controlling-the-screen-later) |
| B10 | **Answered on 2026-11-27: no,** and refined the same day with A1. Start at login and background running. Tureen does not start at login, and nothing lingers once work is done. A run already in progress does finish after the window closes, in the daemon, which then exits. | Settled. | [Background running](gnome-desktop-integration.md#5-background-running) |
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
| C33 | Files in the working folder with hard links to outside it: bind each read-only, or warn? | After D8: binding each read-only works, and a command then can't edit, delete or replace such a file. Left: its cost on a real pnpm project, and what the agent is told. | [What was measured](os-agent-computer-tools-use.md#what-was-measured-about-the-sandbox) |
| C34 | In the Flatpak, where do contained commands work: a workspace inside Tureen's data folder, folders the user grants with `flatpak override --filesystem=`, or both? And is git shipped in the Flatpak, since the runtime has none? | None. Raised by D3. | [CF7](decisions/containment-and-flatpak.md#cf7-what-the-flatpak-offers-for-commands) |
| C35 | The environment a command starts with: the user's less Tureen's secrets, or a short fixed list plus what the user adds? D3 found the Flatpak passes on everything the app was started with, tokens included; D8 found a host command gets the session's environment instead. | None. Raised by D3. | [CF2](decisions/containment-and-flatpak.md#cf2-what-is-left-of-a7) |
| C36 | Uncontained commands ("ask by rule", natively or with host access): nothing tried stops one and everything it started. Run each in a scope from `systemd-run --user --scope` and stop the scope? | D9 tried both on one machine: a scope, or Tureen's runner as a child subreaper killing each orphan, left nothing. The scope needs the session bus; the subreaper works in the Flatpak too. Neither covers Tureen's own exit. | [CF2](decisions/containment-and-flatpak.md#cf2-what-is-left-of-a7) |
| C37 | Landlock beneath "ask by rule": apply a ruleset to every uncontained command as a seat belt (files kept to the folder, no TCP, `~/.ssh` and Tureen's data unreadable, 4 ms), described as limiting, never as containing, and asking as much as before? Or not at all, to keep the modes simple? | None. Raised by D9. | [CF2](decisions/containment-and-flatpak.md#cf2-what-is-left-of-a7) |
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
| C18 | **Answered on 2026-11-27, by A1: yes.** The daemon owns every connection to an MCP server, so one running server is shared by the window and commands. | Settled. | [Open questions](mcp-client.md#open-questions) |
| C19 | Which of the practices in "What others do" to take: env deny-list, package malware check, required servers, name repair. | Each is a candidate. | [What others do](mcp-client.md#what-others-do) |

### Command line

| | Question | Leaning | Where |
| --- | --- | --- | --- |
| C20 | Interactive chat (`-i`), or is the window the place for conversations? | None. | [Open questions](tureen-cli.md#open-questions) |
| C21 | Is `tureen "question"` a chat, or too easy to trigger by mistake? | None. | [Open questions](tureen-cli.md#open-questions) |
| C22 | Save nothing unless asked, or log everything unless switched off? | Nothing unless asked. `llm` does the opposite, for good reasons. | [Sessions](tureen-cli.md#sessions) |
| C23 | Do command-line and MCP calls appear in the window's history? | None. | [Open questions](architecture.md#open-questions); [working page](decisions/sections-names-and-tools.md#ui5-calls-from-outside-the-window-c23) |
| C24 | Short ids for hosts, for typing? | None. | [Open questions](tureen-cli.md#open-questions) |
| C25 | Is plain text output a stable format, or only `--json`? `--json` is AG-UI's events since A2. | None. | [Conventions](tureen-cli.md#conventions) |
| C26 | Manage hosts and keys from the command line, or only in the window? | None. | [Open questions](tureen-cli.md#open-questions) |

### GNOME

| | Question | Leaning | Where |
| --- | --- | --- | --- |
| C27 | Search provider: on by default? Titles only, or message text too? | None. | [Search provider](gnome-desktop-integration.md#6-search-provider) |
| C28 | Approve a paid call from a notification, or always open the window first? | None. | [Notifications](gnome-desktop-integration.md#1-notifications) |
| C29 | Quick ask: one default model, or a picker in the small window? Its own view, or the main window's chat borrowed? | None. | [Quick ask](gnome-desktop-integration.md#8-quick-ask) |
| C30 | **Answered on 2026-11-27, by A1: application actions only.** The engine is driven over the daemon's socket, so no D-Bus interface mirrors it, and the hand-off approver is not built. | Settled. | [D-Bus interface](gnome-desktop-integration.md#7-d-bus-interface) |

### The engine protocol

Opened by the decision on A2, and by the first draft of the [specification](engine-protocol.md), which has a longer table of its own with the smaller points. Each has a proposed answer there or on the [working page](decisions/engine-interface-and-protocol.md), not yet discussed.

| | Question | Leaning | Where |
| --- | --- | --- | --- |
| C46 | What to call one AG-UI run inside a Tureen run, now that "run" means the whole A2A task. | "Stretch". | [The decision](decisions/engine-interface-and-protocol.md#the-decision) |
| C47 | **Answered on 2026-11-27 for the limit: an interrupt the user answers.** Where Tureen's own kinds and figures travel (cost in money, an artifact's handle, which host answered), and what reaching a limit is on the wire. | A reached limit ends the stretch with an interrupt; the answer raises it or finishes. Still proposed, for the figures: tool calls where they already are tools; figures in `metadata` under Tureen's key on the closing event; no `CUSTOM` event needed so far. | [Other reasons to wait](engine-protocol.md#other-reasons-to-wait), [Tureen's own figures](engine-protocol.md#tureens-own-figures) |
| C48 | **Answered on 2026-11-27: A2A in, AG-UI out.** How a start request is shaped. | A2A's `SendMessage` is the request, with Tureen's request record in its `metadata`. No client sends AG-UI's request object; the daemon builds it and echoes it on the first event. | [Sending](engine-protocol.md#sending-start-steer-answer) |
| C49 | Check events against AG-UI's schema, vendored, with `jsonschema`, and leave its Python package and pydantic out? | Yes. | [EP4](decisions/engine-interface-and-protocol.md#ep4-stored-and-sent) |
| C50 | **Answered on 2026-11-27: bare events only, for now.** Does `--json` print bare AG-UI events or Tureen's envelope with the event's number? | Bare events, one `RUN_STARTED` … `RUN_FINISHED` sequence for each stretch, as AG-UI asks. An option to print the envelope can be added later. Where the run's id is printed is a small open point. | [Conventions](tureen-cli.md#conventions), [The envelope](engine-protocol.md#the-envelope) |
| C51 | **Answered on 2026-11-27: a call of Tureen's own.** Pausing a model-to-model conversation, which neither A2A nor AG-UI has. | `runs/pause`. The run finishes its turn, ends the stretch with an interrupt and waits. Resuming is the ordinary answer to an interrupt. A message is never a command. | [Pausing a run](engine-protocol.md#pausing-a-run) |
| C52 | **Answered on 2026-11-27: an artifact's id and a call to fetch it.** How image and file bytes reach a client, and a large attachment the daemon, without riding in the event stream. | Events name stored bytes as `tureen:artifact/<id>`; `artifacts/read` and `artifacts/write` move them over the socket. No file paths. The calls' parameters are proposed. | [Bytes](engine-protocol.md#bytes) |
| C53 | **Answered on 2026-11-27: built now.** Is A2A's own stream of a run (`SubscribeToTask`) built in the first version? | Yes, though every Tureen frontend reads the AG-UI events instead: the outside view is whole, and the A2A side is tested early. | [A2A's own stream](engine-protocol.md#a2as-own-stream) |

### The daemon

Opened by the decision on A1. Each has a proposed answer on the [working page](decisions/process-model.md), not yet discussed.

| | Question | Leaning | Where |
| --- | --- | --- | --- |
| C38 | How is a frontend told from a command the agent started, when that command is not contained and can reach the daemon's socket? | None. The socket's mode and the peer's user id show only that it is the same user. | [PM8](decisions/process-model.md#pm8-the-approval-channel) |
| C39 | Where is the lock when there is no runtime folder, so that a command running as the engine and a daemon still exclude each other? | A second lock in the data folder. Waits on D11. | [PM5](decisions/process-model.md#pm5-with-no-session) |
| C40 | A run carries on after the window closes and then needs an approval. What happens? | A notification that opens the window on the card; interrupted after a time limit. | [PM7](decisions/process-model.md#pm7-the-daemons-life) |
| C41 | After an upgrade a client and the daemon are different versions. Which gives way? | An idle older daemon exits and is restarted; one with a run in progress makes the client wait or stop the run. | [PM7](decisions/process-model.md#pm7-the-daemons-life) |
| C42 | The grace period before an idle daemon exits; where it logs; whether the systemd units are enabled by a distribution package. | Seconds; the journal or a file; none. | [PM7](decisions/process-model.md#pm7-the-daemons-life) |
| C43 | The HTTP MCP listener is down whenever the daemon is. Acceptable, or is a listener that is switched on a reason for the daemon to stay? | Acceptable; staying would be background running (B10). | [HTTP](mcp-server.md#http) |
| C44 | May the window read the database directly, read-only, as the search provider does, or is every list and search a call to the daemon? | None. | [EP2](decisions/engine-interface-and-protocol.md#ep2-the-calls) |
| C45 | Where the daemon falls in the build order, and what a command built before it (the thin slice's `tureen decide`) does while the window is open. | Straight after step 1, before the first commands. | [Build order](architecture.md#build-order); [Re-architecture scope](decisions/re-architecture-scope.md) |

## D. Things to measure

These can't be settled by thinking. Each needs a small experiment, and several of them need nothing built first beyond a script.

| | What to measure | Decides | Where |
| --- | --- | --- | --- |
| D1 | **Measured, 2026-11-25 and 26.** How well the local models people actually run manage tool calling, and exact-text edits. Five models from 3.7B to 27B on Ollama, LM Studio and OpenRouter. Native tool calling works (87% of calls right, none malformed); the exact-text edit tool is the best default; no fallback is needed now; about 9B is the smallest size to recommend for the loop; thinking off by default. Not covered: the same model on two servers, files over 400 lines, long conversations, Conductor's own tools. | C8, the fallback for models without tool calling, and how much of the design small models can use at all. | [D1 results](experiments/d1/results.md), [What was measured](os-agent-computer-tools-use.md#what-was-measured), [Small local models](architecture.md#small-local-models) |
| D2 | **Measured, 2026-11-27, on one machine** (Ubuntu 26.04.1, aarch64). Whether a bubblewrap sandbox starts on the target systems. It starts with no step by the user, but only as the distribution's `/usr/bin/bwrap`: a copied or bundled bwrap, and bwrap inside the Flatpak, are refused. The profile first planned was not a boundary (the session bus was reachable and a command left through it; the home folder was readable); with `/run` and the home folder hidden it is, except for hard links that already exist. Not covered: other distributions, x86, a snap, the profile with the network allowed. | A7. | [D2 results](experiments/d2/results.md), [What was measured](os-agent-computer-tools-use.md#what-was-measured-about-the-sandbox) |
| D3 | **Measured, 2026-11-27, on one machine and one Flatpak version** (1.16.6, GNOME 51 runtime). Whether `flatpak-spawn --sandbox` gives a usable inner sandbox from inside the Flatpak. It starts with the published permissions and is as good a boundary as D2's bubblewrap profile, with Tureen's own data out of reach. But a folder picked in the file chooser can't be passed into it; only a folder granted with `--filesystem=` or one inside the app's data folder. It has no git, compiler or pip, costs about 163 ms a command, and stopping it takes care. Commands run directly in the app's own sandbox could read Tureen's database and call the portals. Not covered: other Flatpak versions, a lasting override. Bubblewrap on the host with host access is D8. | A7, A8. | [D3 results](experiments/d3/results.md), [working page](decisions/containment-and-flatpak.md) |
| D8 | **Measured, 2026-11-27, on one machine** (Flatpak 1.16.6, bubblewrap 0.11.1). Whether the host's bubblewrap can be started from the Flatpak through `flatpak-spawn --host`, once the user has granted host access, and whether D2's profile holds there. It starts, and the profile holds exactly as natively, with the host's tools, at 19 ms a command. It reaches file-chooser folders through their real paths (`GetHostPaths`), stops cleanly through `HostCommand` with the watch-bus flag, and the read-only bind closes the hard-link gap. But the grant gives Tureen itself the whole host, and uncontained host commands can't be stopped completely. Not covered: other machines, Documents portals older than version 5, a cgroup for uncontained commands, the network on. | What the host-access branch of A8 is worth: contained with the host's tools. | [D8 results](experiments/d8/results.md), [CF8](decisions/containment-and-flatpak.md#cf8-whom-the-user-trusts) |
| D9 | **Measured, 2026-11-27, on one machine** (kernel 7.0, Landlock ABI 8). Whether Landlock, in the app's own sandbox, can confine a command to one file-chooser folder and keep it off Tureen's data and the bus socket, and whether it is a fallback where bubblewrap can't start. **No, in both places**: a Landlocked command connected to the session bus, and through it `flatpak-spawn` in the Flatpak, or `systemd-run --user` on the host, ran a process outside the domain that wrote outside the folder. ABI 8 has no right for Unix sockets by path. It does keep files to the folder, stop TCP and signals, and hide Tureen's data, at 4 ms; UDP, other sockets, an existing hard link and a read-only `.git` are not covered. Not covered: ABI 9 (reported for Linux 7.1), other kernels. | C34, C37; the fallback in A7. | [D9 results](experiments/d9/results.md), [CF7](decisions/containment-and-flatpak.md#cf7-what-the-flatpak-offers-for-commands) |
| D10 | **Measured, 2026-11-27, on one machine and one Flatpak version** (1.16.6). Whether two instances of the Flatpak share a place for a daemon's socket. They do: `$XDG_RUNTIME_DIR/app/<app id>/` is one folder in every instance and on the host. A socket there was reached from a second instance and from the host, a lock file beside it tells a stale socket from a live one, and a server started detached by a first client outlives that client. Not the abstract socket, and not `/tmp`. | A1: where a daemon's socket lives in the Flatpak, and that it can be started on demand there. | [D10 results](experiments/d10/results.md) |
| D4 | The weight of the MCP type package and of pydantic: import time, size in the Flatpak. | A6, A9. | [MCP SDK or own JSON-RPC](architecture.md#mcp-sdk-or-own-json-rpc) |
| D5 | Start-up time of a command attaching to a running daemon, and of one that has to start the daemon first. With it, how long importing and opening the engine takes with no GTK. | The grace period (C42); whether the first command of a session feels slow. No longer decides A1. | [How it starts](tureen-cli.md#how-it-starts) |
| D7 | Inference Manager with one small provider installed: chat, streaming, a tool call, an embedding, and on a larger machine a decision. Whether the Flatpak reaches it. | The host type's design; whether decisions work through it. | [Phases](ubuntu-inference-and-warty.md#phases) |
| D6 | Whether the keyring can be read with no desktop session (SSH, cron), by the daemon, which is now the process that reads it. | How keys reach a headless command. | [Keys without a keyring](tureen-cli.md#keys-without-a-keyring) |
| D11 | What a shell with no session has: `$XDG_RUNTIME_DIR`, a user systemd instance. Over SSH, from cron, and with lingering on. | C39; whether the engine-in-the-command case is common or rare. | [PM5](decisions/process-model.md#pm5-with-no-session) |
| D12 | What `flatpak kill`, an update of the app and logout do to a running daemon, and whether GNOME lists an instance kept alive only by the daemon under Background Apps. Needs a daemon to try it on. | Whether the Background portal must be asked; how runs are interrupted. | [PM7](decisions/process-model.md#pm7-the-daemons-life) |

## E. Facts to look up

Nobody has checked these yet. None needs a decision, only reading.

| | Fact | Bears on | Where |
| --- | --- | --- | --- |
| E1 | Does anything Tureen uses today need more than GNOME 50 provides? | The compatibility target. | [Compatibility target](gnome-desktop-integration.md#compatibility-target) |
| E2 | Which portals, at which versions, GNOME 50 implements, and which portal release Ubuntu 26.04 ships. | Background running, global shortcuts, screen control. | [Still unknown](references.md#still-unknown) |
| E3 | Which MCP protocol form the clients people use send today. | Which form is built and tested first (A6). | [Protocol](mcp-server.md#protocol) |
| E4 | Whether the ACP Python library can be used without asyncio, and the unread ACP proposals. | A2, B6. | [Still unknown](references.md#still-unknown) |
| E5 | Pi's own code and licence. Only its documentation and Tau's port were read. | A3, B6. | [Still unknown](references.md#still-unknown) |
| E8 | A2A: whether its Python SDK needs asyncio and what it depends on; when version 1.1 is released and whether it differs from the development branch read on 2026-11-27 (above all `generation` and its rules, a JSON-RPC form for `SendLiveMessage`, and the points where the branch's proto and its design record disagree); what became of the proposal for structured questions; which programs speak it today. | A2, which now depends on it: the numbering, resuming and the guard against stale answers are taken from 1.1 as read. Look again on its release. B16. | [A2A](decisions/engine-interface-and-protocol.md#ep10-a2a-the-agent2agent-protocol) |
| E9 | AG-UI: how attaching to a running agent is done, since the protocol leaves it out; who governs it; which programs a Tureen user might run speak it. Answered on 2026-11-27: 1.0 was released on 2026-09-17, and the drafted 1.1 adds two optional fields and nothing that bears on A2. | A2, B17. | [AG-UI](decisions/engine-interface-and-protocol.md#ep11-ag-ui-the-agentuser-interaction-protocol) |
| E7 | What Canonical publishes about Warty's architecture in January 2027: how it is built, where its models come from, whether applications can plug in. | B14, and which of the GNOME, MCP and command-line entry points matter most on Ubuntu. | [Warty](ubuntu-inference-and-warty.md#warty) |
| E10 | Which kernels Tureen's target systems ship, and from which Landlock ABI. ABI 9 (connecting to a Unix socket by path; reported for Linux 7.1) is what would let D9 be asked again. | C34, C37. | [D9 results](experiments/d9/results.md#what-could-not-be-tested-and-why) |
| E6 | Two claims about Codex come from memory of older versions, not its current source. | Nothing rests on them; marked where they appear. | [Still unknown](references.md#still-unknown) |

## A suggested order

1. Read [the overview](architecture.md), then group B. What Tureen should be decides how much of group A is needed: it was scheduled recipes (B5) and background running (B10) that seemed to make a daemon necessary. In the event A1 was decided for a daemon on other grounds (one writer, shared connections, a run that survives its window), with B10 answered no and B5 still open.
2. Run D1 and D2. Both are cheap, need nothing built, and change the answers to A3, A7 and C8. D1 is done. It supports A3's leaning (the edit and tool-calling behaviour a framework would bring is small, and now measured) and gives C8 its answer. D2 is done on one machine. It supports A7's leaning for a native install and tightens the profile. D3 is done as well, on the same machine: the Flatpak's inner sandbox is a boundary but can't be given a file-chooser folder, so A8 is now a choice about what the Flatpak offers, not a thing to measure. D8, on the same machine, shows that with host access commands can be contained in the host's bubblewrap as natively, file-chooser folders included, at the price of trusting Tureen with the host. D9 shows Landlock is no substitute on this kernel: it restricts commands, but a command reaches the bus and leaves.
3. A1 and A2 are settled, and the engine protocol's [specification](engine-protocol.md) is written and its open questions gone through. Next, the proposals the two decisions left that are not yet discussed (C38 to C46, C49), above all C38 and C44. Then A7 with A8, then A6 with A9. [Decisions](decisions/README.md#how-they-depend-on-each-other) has a working page for each and a fuller order.
4. Settle A4, which sets the first piece of work.
5. Group C, one plan at a time, as each comes up in the [build order](architecture.md#build-order).
