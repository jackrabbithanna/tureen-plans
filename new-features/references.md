# Reference projects

Written on 2026-11-25. Other projects that were read for these plans, what was learned from each, and where to look in them. They are cloned under `~/repos/`. Nothing here is a dependency, and none of their code is in Tureen.

**One project.** This page serves all six plans. See [New features: shared architecture](architecture.md).

The readings were of source files only; no project's code was run. Statements about behaviour ("likely bug", "would hang") are readings of the code, not test results. Line numbers and versions are those of the checkouts named below and will drift.

## What was read

| Project | Checkout | Licence | Language | Informs |
| --- | --- | --- | --- | --- |
| `tau-by-clarity` | `7de14a1`, release 0.60.18 | MIT declared in `pyproject.toml`; **no licence file or copyright headers anywhere, in any commit** | Python, asyncio | [OS agent](os-agent-computer-tools-use.md), [Conductor](conductor.md), [architecture](architecture.md) |
| `aider` | `5dc9490bb` (2026-05-22) | Apache-2.0 | Python | [OS agent](os-agent-computer-tools-use.md) |
| `llm` | `46f0461`, version 0.38 | Apache-2.0 | Python, synchronous first | [Command line](tureen-cli.md) |
| `Newelle` | `e96b73f`, version 1.6.1 | GPL-3.0-or-later | Python, GTK 4, libadwaita | all six |
| `Alpaca` | `98191a03`, version 9.2.5 | GPL-3.0-or-later | Python, GTK 4, libadwaita | [GNOME](gnome-desktop-integration.md), [OS agent](os-agent-computer-tools-use.md) |
| `mcp-python-sdk` | v2.3.0 plus 20 commits | MIT | Python, anyio | [MCP client](mcp-client.md), [MCP server](mcp-server.md) |
| `conformance` | `96a6f94` (2026-11-10), version 0.2.0-alpha.12 | MIT in `package.json`; the MCP project is moving to Apache-2.0 | TypeScript, Node; built on the TypeScript MCP SDK | [MCP client](mcp-client.md), [MCP server](mcp-server.md), [MC5](decisions/mcp-sdk-or-own-code.md#mc5-knowing-our-own-code-is-right) |
| `xdg-desktop-portal` | unreleased, after 1.22.1 | LGPL | C, D-Bus XML | [GNOME](gnome-desktop-integration.md), [OS agent](os-agent-computer-tools-use.md) |
| `claude-quickstarts` | 2026-11-06 | MIT | Python | [OS agent](os-agent-computer-tools-use.md) (screen control) |
| `codex` | `9e51c74` (2026-11-26), shallow | Apache-2.0, with a NOTICE file; bundles bubblewrap (LGPL) | Rust | [architecture](architecture.md), [OS agent](os-agent-computer-tools-use.md), [MCP client](mcp-client.md), [Command line](tureen-cli.md) |
| `goose` | `51f875e`, version 1.61.0 | Apache-2.0 | Rust; Electron desktop | [architecture](architecture.md), [Conductor](conductor.md), [MCP client](mcp-client.md), [Command line](tureen-cli.md) |
| `OpenHands` | version 1.46.0, one commit | MIT | TypeScript. The interface only ("Agent Canvas"); the engine is the next row | [architecture](architecture.md) |
| `software-agent-sdk` | `d726333` (2026-11-25) | MIT | Python 3.12+, blocking and asyncio side by side; litellm, pydantic, fastmcp. About 160,000 lines | [architecture](architecture.md), [Conductor](conductor.md), [OS agent](os-agent-computer-tools-use.md), [MCP client](mcp-client.md) |

Tureen is GPL-3.0-or-later. Code under MIT or Apache-2.0 can be taken into it if the notices are kept; for Tau those notices don't exist in the repository and would have to be rebuilt for three authors (Pi, the first Python port, Tau). Ideas need no licence.

Added on 2026-11-26: `inference` (Canonical's Inference Manager, `f110762`, GPL-3.0-only, Go, about 11,000 lines), read as source and tried as the installed snap; its findings are in [Ubuntu: Inference Manager and Warty](ubuntu-inference-and-warty.md). Where to look in it: the proxy in `internal/openaiproxy/`, the catalogue in `internal/snapcatalog/catalog.go`, the snapd client in `internal/snapd/client.go`, install and connect in `cmd/inference/common/actions.go`, and the snap's plugs in `snap/snapcraft.yaml`. Warty was read from the [Ubuntu Discourse post](https://discourse.ubuntu.com/t/beyond-a-launcher-a-new-way-to-interact-with-ubuntu/92365) and its [prototype's store page](https://snapcraft.io/warty-prototype); Inference Manager's documentation is at <https://documentation.ubuntu.com/inference-snaps>.

Read on the web, not cloned: the [ACP specification](https://agentclientprotocol.com/get-started/introduction) (Agent Client Protocol; Zed and JetBrains; Apache-2.0), version 1 and the version 2 preview, on 2026-11-25. Its findings are in [Engine protocol](architecture.md#engine-protocol).

Added on 2026-11-27: `a2a` (the Agent2Agent protocol's specification repository, `a506d01d` of 2026-11-25, 103 commits after release 1.0.1; Apache-2.0; a Linux Foundation project). Read as documents: `docs/specification.md`, `specification/a2a.proto`, and the topic pages on tasks, streaming, extensions and MCP. The unreleased version 1.1 was read from the `dev-1.1` branch (`9e2d7554` of 2026-11-27), with its design record `adrs/adr-002-coherent-task-history.md`. No SDK was cloned or read. Its findings are in [Decisions: Engine interface and protocol](decisions/engine-interface-and-protocol.md#ep10-a2a-the-agent2agent-protocol). Where to look in it: the proto for every type and method; sections 3.1 (operations), 3.4 (contexts and tasks), 3.5.2 (several streams on one task), 7.6 (authorization inside a task), 9 (the JSON-RPC binding) and 12 (custom bindings) of the specification; `docs/topics/life-of-a-task.md`; `docs/roadmap.md`.

Also added on 2026-11-27: `ag-ui` (the Agent–User Interaction protocol's repository, `ed94ca4a` of 2026-11-23; MIT; grown out of CopilotKit, with no foundation found). Read as documents: the whole 1.0 specification under `docs/spec/1.0` except the generated schema reference, the drafted 1.1 under `docs/spec/draft` by its differences, the head of `spec/1.0/schema.json`, `spec/README.md`, `DEPRECATIONS.md`, the concept pages on events, interrupts, serialization, capabilities and agents, and the Python SDK's `pyproject.toml` and file list. Not read: the code of the framework bridges and of the SDKs. Nothing was run. Its findings are in [Decisions: Engine interface and protocol](decisions/engine-interface-and-protocol.md#ep11-ag-ui-the-agentuser-interaction-protocol). Where to look in it: `docs/spec/1.0/basic/transports/index.mdx` for the contract a custom transport must meet; `docs/spec/1.0/events/lifecycle.mdx` for how runs end and how tokens are counted; `docs/spec/1.0/basic/patterns/interrupt-resume.mdx`; `docs/spec/1.0/basic/processing.mdx` and `versioning.mdx` for how a reader treats what it doesn't know and how old shapes are retired; `spec/1.0/conformance/` for the recorded streams; `docs/spec/draft/changelog.mdx` for what 1.1 adds. Where a concept page and the specification disagree, the specification wins by its own rule.

Also added on 2026-11-27: `conformance` (the MCP conformance suite, from the protocol's maintainers). Read as source, briefly: the README, `package.json`, the scenario list and the transports it uses. Nothing was run. The Python SDK's use of it was read in `mcp-python-sdk/.github/workflows/conformance.yml` and `.github/actions/conformance/`. Its findings are in [MC5](decisions/mcp-sdk-or-own-code.md#mc5-knowing-our-own-code-is-right). Where to look in it: `src/scenarios/server/` and `src/scenarios/client/` for what is tested, `src/connection/` for the two protocol forms (`stateful.ts`, `stateless.ts`), and `src/scenarios/server/caching.ts` and `dns-rebinding.ts` for two checks Tureen's plans depend on.

Worth a look later: the original Pi repository (to see what Tau changed), `dogtail`, and the GNOME portal backend `xdg-desktop-portal-gnome`, which is the only place that says what GNOME 50 implements.

## Where to look

| For | Open |
| --- | --- |
| An agent loop and its events | `tau-by-clarity/packages/agent/src/pi_agent/agent_loop.py`, `types.py` |
| Approving a tool call before it runs | Tau `agent_loop.py` (`before_tool_call`); `packages/coding-agent/examples/extensions/permission_gate.py` |
| File and command tools, output limits | Tau `packages/coding-agent/src/pi_coding_agent/core/tools/` (`edit.py`, `bash.py`, `read.py`, `truncate.py`) |
| Summarising a long conversation | Tau `core/compaction/compaction.py` |
| Edit formats for weak models | `aider/aider/coders/editblock_coder.py`, `search_replace.py`, `aider/website/docs/more/edit-formats.md`, `website/docs/troubleshooting/edit-errors.md` |
| Per-model edit settings | `aider/aider/models.py`, `aider/resources/model-settings.yml` |
| Command-line design | `llm/llm/cli.py`, `llm/docs/usage.md`, `docs/logging.md`, `docs/tools.md` |
| A pending tool result with choices any frontend can show | `Newelle/src/tools.py` (`ToolResult`, `InteractionOption`) |
| Command risk rules | `Newelle/src/utility/command_permissions.py` |
| Running and cutting off commands | `Newelle/src/utility/command_runner.py` |
| Diff approval for file writes | `Newelle/src/integrations/file_editing.py` |
| MCP client inside a GTK app | `Newelle/src/integrations/mcp.py`, `utility/mcp_config.py` |
| MCP server that asks through the client | `Newelle/src/handlers/interfaces/mcp_interface.py` |
| Settings described as data and drawn generically | `Newelle/src/handlers/extra_settings.py`, `src/ui/extra_settings.py`, `src/handlers/handler.py` (`SettingsSnapshot`, `IsolatedSettings`) |
| A registry of long tasks with no GTK in it | `Newelle/src/utility/download_manager.py`, `src/ui/downloads.py` |
| Streaming text into GTK smoothly | `Newelle/src/ui/widgets/chat_tab.py` (`update_message`), `src/ui/widgets/message.py` |
| Tool calls grouped in a chat | `Newelle/src/ui/widgets/tool.py` |
| A lazily loaded message list | `Newelle/src/ui/widgets/chat_history.py` |
| Settings window with a sidebar and search | `Newelle/src/ui/settings.py`, `src/ui/settings_search.py` |
| Portals called from Python | `Newelle/src/utility/screenshot.py`, `src/ui/screenrecorder.py` |
| A headless mode on a GLib main loop | `Newelle/src/main.py` |
| LaTeX without a TeX install | `Newelle/src/ui/widgets/latex.py` |
| Forwarding to a running instance quickly | `Newelle/src/newelle.in`, `src/main.py` |
| Host access from a Flatpak | `Newelle/src/utility/system.py`, both manifests |
| A GNOME Shell search provider | `Alpaca/src/alpaca_search_provider.py.in`, `Alpaca/data/meson.build` |
| A quick-ask window | `Alpaca/src/quick_ask.py` |
| MCP protocol revisions | `mcp-python-sdk/src/mcp-types/mcp_types/version.py`, `docs/protocol-versions.md`, `docs/whats-new.md`, `docs/deprecated.md` |
| MCP conformance, and running it in CI with a pinned version and expected failures | `conformance/src/scenarios/`, `mcp-python-sdk/.github/workflows/conformance.yml`, `.github/actions/conformance/expected-failures*.yml` |
| MCP transports | `mcp-python-sdk/src/mcp/client/stdio.py`, `client/streamable_http.py`, `server/streamable_http.py`, `server/transport_security.py` |
| Approval and sandbox working together | `codex/codex-rs/core/src/tools/orchestrator.rs`, `core/src/exec_policy.rs`, `core/src/safety.rs` |
| Command rules as a file | `codex/codex-rs/execpolicy/README.md`, `execpolicy/examples/example.codexpolicy` |
| Reading a shell command line safely | `codex/codex-rs/shell-command/src/bash.rs`, `command_safety/is_dangerous_command.rs` |
| A bubblewrap sandbox | `codex/codex-rs/linux-sandbox/README.md`, `linux-sandbox/src/bwrap.rs`, `seccomp.rs`, `sandboxing/src/denial.rs` |
| A patch format for edits | `codex/codex-rs/core/assets/tools/apply_patch.lark`, `apply-patch/src/seek_sequence.rs` |
| An engine with many frontends and an optional daemon | `codex/codex-rs/app-server/README.md`, `app-server-protocol/src/protocol/common.rs`, `app-server-daemon/README.md`, `app-server-client/README.md` |
| Why one engine and one protocol | `goose/documentation/blog/2026-04-08-goose-acp-and-new-tui/index.md` |
| A local engine server, hardened | `goose/crates/goose/src/acp/transport/`, `goose/ui/desktop/src/gooseServe.ts` |
| A recipe format | `goose/crates/goose/src/recipe/mod.rs`, `goose/documentation/docs/guides/recipes/recipe-reference.md` |
| A chain of permission checks | `goose/crates/goose/src/permission/permission_inspector.rs`, `permission_judge.rs` |
| Delegating to sub-agents | `goose/crates/goose/src/agents/platform_extensions/summon.rs`, `agents/subagent_handler.rs`, `prompts/subagent_system.md`; `codex/codex-rs/core/src/tools/handlers/multi_agents_spec.rs`, `core/src/agent/child_config.rs`, `core/src/agent/role.rs`, `agent-roles/`, `agent-graph-store/`; `software-agent-sdk/openhands-tools/openhands/tools/task/` (`definition.py`, `manager.py`), `openhands-sdk/openhands/sdk/subagent/`. Read on 2026-12-13 for [step 10](development/step-10.md#what-three-other-agents-do). |
| A blocking agent loop in Python | `software-agent-sdk/openhands-sdk/openhands/sdk/conversation/impl/local_conversation.py` (`run`), `sdk/agent/agent.py` (`step`), `sdk/agent/response_dispatch.py` |
| An event log on disk and crash recovery | `software-agent-sdk/openhands-sdk/openhands/sdk/conversation/event_store.py`, `conversation/state.py` |
| Streaming text that becomes a stored event | `software-agent-sdk/.../sdk/agent/stream_context.py`, `openhands-agent-server/openhands/agent_server/session_protocol.py` |
| The model's view and summarising | `software-agent-sdk/.../sdk/context/view/`, `sdk/context/condenser/llm_summarizing_condenser.py` |
| Noticing a stuck loop | `software-agent-sdk/.../sdk/conversation/stuck_detector.py` |
| Risk judges and confirmation | `software-agent-sdk/.../sdk/security/` (`confirmation_policy.py`, `defense_in_depth/`, `ensemble.py`) |
| Parallel tool calls with locks | `software-agent-sdk/.../sdk/agent/parallel_executor.py`, `sdk/conversation/resource_lock_manager.py` |
| A terminal tool with soft time limits | `software-agent-sdk/openhands-tools/openhands/tools/terminal/` |
| Keeping secrets out of the model's view | `software-agent-sdk/.../sdk/conversation/secret_registry.py` |
| Calling asyncio libraries from blocking code | `software-agent-sdk/.../sdk/utils/async_executor.py` |
| An ACP client | `software-agent-sdk/.../sdk/agent/acp_agent.py` |
| An event log clients can rejoin | `OpenHands/src/types/agent-server/session-frames.ts`, `src/utils/session-seq-cursor.ts`, `src/contexts/conversation-websocket-context.tsx` |
| Event types for an agent run | `OpenHands/src/types/agent-server/` |
| Portal interfaces | `xdg-desktop-portal/data/org.freedesktop.portal.*.xml`, `NEWS.md` |
| A screen-control loop | `claude-quickstarts/computer-use-demo/computer_use_demo/loop.py`, `tools/computer.py`, `tools/edit.py` |

## What was learned

Each point is carried into the plan named, where it is weighed. This is the index.

### Tools, loop and approval

| Finding | From | Carried into |
| --- | --- | --- |
| A host can approve, refuse or rewrite a tool call in Tau through a `before_tool_call` hook. Checks and approvals for all calls of a turn run one after another before any tool starts; then the tools run together and results are put back in call order. | Tau | [Policy](architecture.md#policy) |
| A tool returns a *pending* result carrying labelled choices; whichever frontend is there shows them (GTK buttons, a chat bot's keyboard, an MCP elicitation form). | Newelle | [Policy](architecture.md#policy), [MCP server](mcp-server.md#policy-for-outside-clients) |
| An approval with nobody to answer it must time out or be refused. Newelle's scheduled tasks appear able to wait forever. | Newelle | [Policy](architecture.md#policy) |
| One executor below the interface. Newelle has three paths that run tools, one of them building shell strings by hand. | Newelle | [Re-architecting](architecture.md#re-architecting-the-existing-app) |
| One message model and one event vocabulary (`start`, `*_delta`, `*_end`, `done`, `error`), each event carrying the whole message so far, and errors as events, not exceptions. Tureen takes the shape but AG-UI's names and its incremental deltas. | Tau | [Runs and events](architecture.md#runs-and-events) |
| Every loop needs a step limit. Tau has none; Alpaca's Ollama loop has none; `llm` defaults to 5 rounds; Newelle caps and then asks for a final answer. | all | [Conductor](conductor.md#guardrails) |
| Tool errors go back to the model as results it can read, never as failures of the run. | Tau, `llm`, MCP SDK | [OS agent](os-agent-computer-tools-use.md#lessons-from-other-projects) |
| With many tools, list them by name and one line, and let the model fetch a schema through a `tool_search` tool. | Newelle | [MCP client](mcp-client.md#open-questions) |

### Engine, process model and events

| Finding | From | Carried into |
| --- | --- | --- |
| A desktop app and a command line on one engine: goose embeds the engine in the command line and gives the desktop app a local server; it had two integration paths before and regretted it. | goose | [What other projects did](architecture.md#what-other-projects-did) |
| Every frontend is a client of one API layer, embedded in process or reached over a socket with the same semantics; a daemon is optional and attached to if running. Tureen decided on the daemon, and is stricter: nothing embeds an engine beside a running one. | Codex | [What other projects did](architecture.md#what-other-projects-did) |
| Several clients on one conversation; approval requests go to all, first answer wins, the rest are told. Pending requests are replayed to a client that reconnects. | Codex | [Policy](architecture.md#policy) |
| Each event is stored and numbered before it is sent; live typing is sent but not stored; a client rejoins by number. | OpenHands | [Runs and events](architecture.md#runs-and-events) |
| Summarising for the model is recorded as an event; nothing is deleted. | OpenHands | [Runs and events](architecture.md#runs-and-events) |
| A server whose key the agent's shell can read can be called by the agent. | OpenHands | [What other projects did](architecture.md#what-other-projects-did) |
| A daemon's clients share its environment; restarting it interrupts work; a scheduler must live in one process. | Codex, goose | [What other projects did](architecture.md#what-other-projects-did) |
| ACP, the Agent Client Protocol, connects engines to frontends and to outside agents. | goose, OpenHands | [Engine protocol](architecture.md#engine-protocol) |
| ACP's Python library (`agent-client-protocol` 1.1.0, Apache-2.0, Python 3.10+) is asyncio for every connection, with pydantic models generated from the schema. The schema is published as JSON (`schema/v1/schema.json`, draft 2020-12) with a `meta.json` of method names. Read from the wheel and the protocol repository on 2026-11-27. | ACP library, ACP repository | [EP8](decisions/engine-interface-and-protocol.md#ep8-acps-two-roles) |
| ACP has approval options that match ours, but no stable socket transport, no defined sharing of a session between clients, and no rejoining by position. Version 2 is a preview that changes much. | ACP specification | [Engine protocol](architecture.md#engine-protocol) |
| A2A is for agents that can't see inside each other. A task outlives its streams and may have several; there are no tool-call events and no typed approvals, no rejoining by position at 1.0, and only HTTP bindings. | A2A specification | [Engine protocol](architecture.md#engine-protocol), [EP10](decisions/engine-interface-and-protocol.md#ep10-a2a-the-agent2agent-protocol) |
| Task states in three classes (working, interrupted, terminal); the whole current state as a subscriber's first event; a finished task is never reopened, and a follow-up is a new task in the same context. | A2A specification | [EP10](decisions/engine-interface-and-protocol.md#ep10-a2a-the-agent2agent-protocol) |
| Every change to a task raises a counter by exactly one and is one event carrying it, so a gap proves a missed event; a subscriber may ask to continue after a number and may get a snapshot instead; an input can be refused if the task has moved on. Ordering is never by timestamp. | A2A 1.1, unreleased | [Runs and events](architecture.md#runs-and-events), [EP10](decisions/engine-interface-and-protocol.md#ep10-a2a-the-agent2agent-protocol) |
| Streamed chunks are kept out of the ordered record and placed in it by a start and an end number. A full ordered event log was considered and deferred to a version 2. | A2A 1.1, unreleased | [EP10](decisions/engine-interface-and-protocol.md#ep10-a2a-the-agent2agent-protocol) |
| Results as artifacts with an id, a name and chunks, apart from messages; a part is text, bytes, a URL or data, with a media type. | A2A specification | [EP10](decisions/engine-interface-and-protocol.md#ep10-a2a-the-agent2agent-protocol) |
| AG-UI joins an application to the agent its user talks to: one request carrying the whole history, one stream of typed events back. The application keeps the conversation. One reader, no numbers on events, no rejoining, nothing sent mid-run. | AG-UI specification | [Engine protocol](architecture.md#engine-protocol), [EP11](decisions/engine-interface-and-protocol.md#ep11-ag-ui-the-agentuser-interaction-protocol) |
| A protocol specified as a schema for structure plus prose for behaviour, each rule naming the role it binds, tested by recorded streams with required outcomes. Unknown material is stripped with a warning; a bad value in a known field is fatal. | AG-UI specification | [EP11](decisions/engine-interface-and-protocol.md#ep11-ag-ui-the-agentuser-interaction-protocol) |
| Every way a run can end must be named in version 1, because an ending added later reaches an older reader as success. Cancelled, failed and cut off are three different things, and a reader never invents an ending. | AG-UI specification | [Runs and events](architecture.md#runs-and-events), [EP11](decisions/engine-interface-and-protocol.md#ep11-ag-ui-the-agentuser-interaction-protocol) |
| An approval as a record with an id, a reason, the tool call it concerns, an expiry and a schema for the answer; refusing and abandoning are different; the answer may carry edited arguments. The run ends to ask and a new run continues. | AG-UI specification | [Policy](architecture.md#policy), [EP11](decisions/engine-interface-and-protocol.md#ep11-ag-ui-the-agentuser-interaction-protocol) |
| A reader in fixed stages (translate retired shapes, middleware, enforce, check order, deliver), the same on live and replayed paths. Translating for an older peer reshapes and never invents; a lossy translation warns; retired shapes sit in a register with an expiry date. Order is arrival order, never timestamps. | AG-UI specification | [EP11](decisions/engine-interface-and-protocol.md#ep11-ag-ui-the-agentuser-interaction-protocol) |
| Tool arguments are carried as unchecked text and must not be acted on before the call closes; a subagent's failure is not the run's. | AG-UI specification | [EP11](decisions/engine-interface-and-protocol.md#ep11-ag-ui-the-agentuser-interaction-protocol) |
| Token usage in one accounting across providers: totals and named parts of them, absent is not zero, one entry per provider and model, the run as the boundary. | AG-UI specification | [EP11](decisions/engine-interface-and-protocol.md#ep11-ag-ui-the-agentuser-interaction-protocol) |
| A blocking run loop on a worker thread works in Python. Holding one lock across the whole step makes pause and send wait for it; the blocking path cannot stop a call in flight. | OpenHands engine | [Threads, not asyncio](architecture.md#threads-not-asyncio) |
| A call awaiting approval is just a call in the log with no result; approving is "carry on". Survives a restart. | OpenHands engine | [Runs and events](architecture.md#runs-and-events), [Conductor](conductor.md#agent-loop-srcagentlooppy) |
| Stored events tagged with class names and no format version break when code is renamed. | OpenHands engine | [Runs and events](architecture.md#runs-and-events) |
| Stuck-loop detection by four patterns over the last twenty events. | OpenHands engine | [Conductor](conductor.md#agent-loop-srcagentlooppy) |
| Several risk judges, highest wins, failure counts as high. | OpenHands engine | [Policy](architecture.md#policy) |
| Outside agents driven over ACP in permission-bypassing modes, every permission request answered with the first option. | OpenHands engine | [Build or reuse](os-agent-computer-tools-use.md#build-or-reuse) |
| Sessions moved from JSON files to SQLite. | goose | supports the existing storage |

### Containment

| Finding | From | Carried into |
| --- | --- | --- |
| Two settings, not one: who decides, and what can be reached. | Codex | [Policy](architecture.md#policy) |
| Inside a sandbox, run without asking; ask to leave it. The list of "safe" commands was removed in favour of this. | Codex | [Containment and approval](os-agent-computer-tools-use.md#containment-and-approval) |
| The sandbox is bubblewrap plus a system-call filter; Landlock was tried and dropped for filesystem rules. (D9 found Landlock ABI 8 can't keep a command off the session bus.) | Codex | [Containment and approval](os-agent-computer-tools-use.md#containment-and-approval) |
| `.git` and the app's own settings folder stay read-only inside a writable folder. | Codex | [Containment and approval](os-agent-computer-tools-use.md#containment-and-approval) |
| Only plain command sequences are checked against rules; anything cleverer asks. "Always allow" is never offered for interpreters. | Codex | [Containment and approval](os-agent-computer-tools-use.md#containment-and-approval) |
| A "never allow" rule must hold in every mode; in goose's automatic mode it doesn't. | goose | [Policy](architecture.md#policy) |
| Telling read-only tools from others by the tool's own hint, then by asking a model, is best effort and not a boundary. | goose | [MCP client](mcp-client.md#trust) |

### Recipes

| Finding | From | Carried into |
| --- | --- | --- |
| A recipe as a prepared prompt with typed variables, a required result, success checks with retry, and sub-recipes. | goose | [Two kinds of recipe](conductor.md#two-kinds-of-recipe) |
| Recipes checked on load: no undeclared or unused variables, no default for a file variable, no includes outside the folder. | goose | [Two kinds of recipe](conductor.md#two-kinds-of-recipe) |
| Unattended runs fail when approval is needed; they never approve silently. | goose, Codex | [Two kinds of recipe](conductor.md#two-kinds-of-recipe), [Command line](tureen-cli.md#approval) |

### Files and commands

| Finding | From | Carried into |
| --- | --- | --- |
| Aider measured worse code when edits were wrapped in JSON function calls, and disabled that path. It uses plain-text search-and-replace blocks, and whole-file output for unknown and local models. | aider | [Edit format](os-agent-computer-tools-use.md#edit-format) |
| Matching is a fixed ladder of exact steps (exact; blank lines trimmed; a uniform indentation shift), never "closest match". Aider wrote similarity matching and switched it off. | aider | [Edit format](os-agent-computer-tools-use.md#edit-format) |
| A failed edit should show the model the nearest real lines, say which edits did apply, and be retried a limited number of times (aider: 3). | aider | [Edit format](os-agent-computer-tools-use.md#edit-format) |
| Tau's tolerant match rewrites the whole file in normalised form, changing lines the model never touched. Two edits to one file in the same turn can lose one. | Tau | [OS agent](os-agent-computer-tools-use.md#lessons-from-other-projects) |
| Output limits in use: 2000 lines or 50 KB, head for files and tail for commands, with the full output in a file (Tau); 2500 characters of head plus 1500 of tail (Newelle); 16,000 characters (quickstart). All tell the model how to get the rest. | Tau, Newelle, quickstart | [OS agent](os-agent-computer-tools-use.md#lessons-from-other-projects) |
| Commands: own process group, terminate then kill, no stdin, `GIT_EDITOR=true`, a time limit (Newelle: 120 s default, an hour at most; Tau: none unless the model gives one). | Tau, Newelle | [OS agent](os-agent-computer-tools-use.md#lessons-from-other-projects) |
| Command rules: block rules nothing overrides; run unasked only a single command with no shell operators whose program is on a read-only list; trust levels per folder, the strictest folder named in the command winning. | Newelle | [Approval](os-agent-computer-tools-use.md#approval) |
| "Yes to everything" must not cover commands. In aider, `--yes-always` answers *no* to them. | aider | [Command line](tureen-cli.md#approval) |
| Ollama's default context is small and input beyond it is dropped without an error. Aider sets the size on every request. | aider | [OS agent](os-agent-computer-tools-use.md#lessons-from-other-projects) |
| Summarising: never cut at a tool result; keep the most recent part word for word; a fixed outline (goal, progress, decisions, next steps); on overflow summarise once and retry once. | Tau, aider | [OS agent](os-agent-computer-tools-use.md#open-questions) |

### MCP

| Finding | From | Carried into |
| --- | --- | --- |
| The protocol now has **two forms**. Revisions up to 2025-11-25 open with an `initialize` handshake and keep a session. Revision 2026-07-28 has no handshake, no session and no `ping`; every request carries its own version and capabilities, and servers no longer send requests to clients. A server has to speak both; a client probes the new form and falls back. | MCP SDK | [MCP server](mcp-server.md#protocol), [MCP client](mcp-client.md#architecture), [SDK decision](architecture.md#mcp-sdk-or-own-json-rpc) |
| The SDK is asynchronous only, with its own HTTP client and server stack. All of its dependencies are required; there is no client-only install. | MCP SDK | [SDK decision](architecture.md#mcp-sdk-or-own-json-rpc) |
| Its message types are a separate package, `mcp-types`, needing only pydantic. It is on PyPI (2.3.0 on 2026-10-02, `>=3.10`). The clone, 20 commits later, has dropped Python 3.10. With pydantic's own dependencies it is five packages new to Tureen, one of them compiled. Measured in D4. | MCP SDK, [D4](experiments/d4/results.md) | [SDK decision](architecture.md#mcp-sdk-or-own-json-rpc) |
| `mcp_types.methods` is the supported way to parse and serialise per protocol form. It imports both forms, and the `_v*` modules it draws on are internal, so neither form can be imported on its own. pydantic builds the models at import time: about 0.44 s natively and 0.6 s in the Flatpak on a Raspberry Pi 5. | MCP SDK, [D4](experiments/d4/results.md) | [MC2](decisions/mcp-sdk-or-own-code.md#mc2-what-a-new-compiled-dependency-costs-here) |
| Newelle uses the SDK from a GTK app by starting a new event loop, session and server process for every call. It works and is slow, and is wrong for servers that keep state. | Newelle | [MCP client](mcp-client.md#architecture) |
| A local HTTP server must check `Host` and `Origin` and require a token. Newelle's has no token by default and accepts any origin, so a web page can reach its command tool. | Newelle, MCP SDK | [MCP server](mcp-server.md#http) |
| Tool names: 1 to 128 characters of letters, digits, `.`, `_`, `-`. Tool hints default to the cautious reading (not read-only, destructive). | MCP SDK | [MCP client](mcp-client.md#trust) |
| A stdio server gets a short list of environment variables, not the whole environment. Shutdown is: close stdin, wait, terminate, kill. | MCP SDK | [MCP client](mcp-client.md#architecture) |
| OAuth for remote servers is about eight steps and 1,500 to 1,900 lines in the SDK. | MCP SDK | [MCP client](mcp-client.md#open-questions) |
| Which protocol form clients send (E3), looked up on 2026-11-27. Most open with `initialize` at 2025-11-25 or earlier. Only Claude Code (by default for stdio since 2.1.292) and goose try 2026-07-28 first. Codex has it behind an off-by-default flag (`mcp_2026_07_28`) and sends 2025-06-18. The TypeScript SDK's client defaults to `'legacy'` in its 2.x line and lacks 2026-07-28 in 1.x. Read in source for Codex, goose, VS Code, Zed and the TypeScript SDK; read in changelogs, forums and `package.json` files for the rest. | codex, goose, the web | [MCP server](mcp-server.md#which-form-clients-send-e3) |
| The protocol's maintainers publish a conformance suite for servers and clients, at 2025-11-25 and 2026-07-28. It is open to any implementation, and a Standards Track change cannot become Final without a scenario in it (SEP-2484). It tests over HTTP only: a server at a URL, and a client given the URL of its test server. The Python SDK runs it on every change with a pinned version and expected-failures files, and expects no failures at either revision. Only 8 OAuth checks fail, for DPoP and the `jwt-bearer` grant. | conformance, MCP SDK | [MC5](decisions/mcp-sdk-or-own-code.md#mc5-knowing-our-own-code-is-right), C56 |

### Command line

| Finding | From | Carried into |
| --- | --- | --- |
| A default command, so that a bare prompt works. Piped input comes first, then the argument. | `llm` | [Conventions](tureen-cli.md#conventions) |
| Key lookup in a fixed, documented order: the option, a stored key, then the environment. | `llm` | [Keys](tureen-cli.md#keys-without-a-keyring) |
| Every call is logged unless switched off, and `-c` continues the last conversation. | `llm` | [Sessions](tureen-cli.md#sessions) |
| The answer on stdout; reasoning, usage, tool traces and approval prompts on stderr. | `llm` | [Conventions](tureen-cli.md#conventions) |
| A second process reaches the running app by calling the standard `ActivateAction` over D-Bus before importing anything heavy. | Newelle | [GNOME](gnome-desktop-integration.md#lessons-from-other-projects) |

### GNOME and Flatpak

| Finding | From | Carried into |
| --- | --- | --- |
| Both apps build on the GNOME 50 runtime with libadwaita 1.7 or newer. | Newelle, Alpaca | [Compatibility target](gnome-desktop-integration.md#compatibility-target) |
| A search provider as a small separate process, with an "ask" result that opens quick ask. Alpaca's returns nothing until the query is refined and starts the whole app to list chats. | Alpaca | [Search provider](gnome-desktop-integration.md#6-search-provider) |
| A quick-ask window whose chat is not stored unless the user saves it. | Alpaca | [Quick ask](gnome-desktop-integration.md#8-quick-ask) |
| Closing during work offers Cancel, Hide or Close. | Alpaca | [Background running](gnome-desktop-integration.md#5-background-running) |
| Neither app uses the Global Shortcuts portal; both expect the user to bind a command to a key. An overlay built on layer-shell does not work on GNOME. | both | [Quick ask](gnome-desktop-integration.md#8-quick-ask) |
| What an unsandboxed app gets from portals differs: real file paths, background permission without asking, but no app id unless it registers one, and Global Shortcuts refuses a caller with no app id. | portals | [Portals and a native install](gnome-desktop-integration.md#portals-and-a-native-install) |
| Notification buttons named `app.*` are delivered as application actions. | portals | [Notifications](gnome-desktop-integration.md#1-notifications) |
| Host access both ways: Newelle's manifest grants it and the home folder; Alpaca grants neither and shows the `flatpak override` command to copy. Alpaca also offers SSH to a machine as the place to run commands. | Newelle, Alpaca | [Flatpak options](os-agent-computer-tools-use.md#flatpak-options) |
| Settings as descriptors drawn by one builder; a copy of settings per run; reload only what changed; one registry of long tasks. | Newelle | [Settings](architecture.md#settings) |
| Extensions as Python loaded into the app, run even when disabled, with `pip` at run time and no permission model. | Newelle | [Settings](architecture.md#settings) |
| An unauthenticated local HTTP control interface open to any web origin. | Newelle | [GNOME](gnome-desktop-integration.md#lessons-from-other-projects) |
| Tool calls found by reading the model's text, and tools run by the message widget. | Newelle | [Runs and events](architecture.md#runs-and-events) |
| Streaming drawn by one pending redraw and a timed reveal; a generation counter for Stop. | Newelle | [Conductor UI](conductor.md#ui) |
| Both keep API keys in plain text. Newelle keeps structured settings as JSON strings in GSettings and chats in a pickle file. | both | [Settings storage](architecture.md#settings-storage) |
| Screen control on Wayland is the RemoteDesktop portal (version 2 adds a libei connection and restore tokens) with ScreenCast for the picture. The quickstart's input and capture are X11-only; its loop, scaling and limits carry over. | portals, quickstart | [Screen control](os-agent-computer-tools-use.md#seeing-and-controlling-the-screen-later) |

## Still unknown

- ACP: looked up on 2026-11-27 (E4). The Python library needs asyncio for every connection, and pydantic. The schema is read as JSON, and the three proposals that were missing are read. See [EP8](decisions/engine-interface-and-protocol.md#ep8-acps-two-roles). Still not read: the other Draft proposals, and the 16 for version 2.
- A2A: when 1.1 is released and whether it changes from the branch read, and whether real servers keep the history that resuming by number needs. Looked at on 2026-11-27 (E8, [EP10](decisions/engine-interface-and-protocol.md#ep10-a2a-the-agent2agent-protocol)). Not released, and the branch unchanged. The Python SDK (`a2a-sdk` 1.3.1) is asyncio throughout and speaks 1.0. Structured questions went to an extension. Only cloud and enterprise platforms were found speaking it.
- AG-UI: how attaching to a running agent works in CopilotKit (the protocol leaves it out and the client's own method is unimplemented), who governs it, which programs speak it, and how faithful its framework bridges are.
- Two things about Codex are from the reader's memory of older versions, not the current source: the old list of commands safe to run unasked, and Codex offered as an MCP server.

- Which portals, at which versions, GNOME 50's backend implements, and which `xdg-desktop-portal` release Ubuntu 26.04 ships. Neither can be told from the frontend repository.
- Pi's own code and licence. Only its documentation and Tau's port were read.
- Which MCP form Claude Desktop, Cline, Windsurf, JetBrains and LM Studio send. The others were looked up on 2026-11-27 (E3, [MCP server](mcp-server.md#which-form-clients-send-e3)): most still send `initialize`.
