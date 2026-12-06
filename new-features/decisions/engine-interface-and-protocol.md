# Decision: engine interface and protocol

Opened on 2026-11-27. **Decided on 2026-11-27: existing protocols, composed, with Tureen's own additions only where none of them reaches.** Listed as A2 in [Open questions](../open-questions-before-development.md), with B6, B7, B16, B17, E4, E8 and E9. This page holds the decision, the readings it rests on ([EP10](#ep10-a2a-the-agent2agent-protocol) for A2A, [EP11](#ep11-ag-ui-the-agentuser-interaction-protocol) for AG-UI, [the overview](../architecture.md#engine-protocol) for ACP), and what is still open inside it. The specification is [Engine protocol: specification](../engine-protocol.md), written the same day, with its open questions gone through. Writing it corrected the decision as first recorded in three places; they are listed under [Settled with the specification](#settled-with-the-specification). The other pages are listed in [Decisions](README.md).

**One project.** Every frontend reads what is decided here. Revise it together with [Process model](process-model.md).

## The question

Two questions, one inside the other. What does the engine offer every frontend: which calls, which events, which records? And since that interface is a protocol, spoken over the daemon's socket, is it Tureen's own, ACP, or something else?

## What rests on it

| Plan | What the decision means there |
| --- | --- |
| [Conductor](../conductor.md#ui) | The timeline is a reader of AG-UI events. |
| [Command line](../tureen-cli.md#conventions) | `--json` prints AG-UI events, one per line. The format is public from the first release of the command line, and is someone else's published format, not one Tureen has to document from nothing. |
| [MCP server](../mcp-server.md#sessions-artifacts-and-runs) | Progress notices and results are made from these events. |
| [GNOME](../gnome-desktop-integration.md#1-notifications) | Notifications are made from these events. |
| Storage | The run log is these events, numbered. |
| [Re-architecture](re-architecture-scope.md) | Each existing interaction type must be expressible as a start request and a stream of AG-UI events. |

## The decision

**The principle.** Tureen is free to build its own protocol, but uses existing protocols as much as possible and diverges only where necessary. Every divergence is written down with its reason.

The earlier provisional answer was "Tureen's own protocol, with names taken from AG-UI, ACP and A2A". The principle goes further than borrowing names. Four answers were given with it:

| | Decided on 2026-11-27 |
| --- | --- |
| **Events inside a run** | **AG-UI 1.0 events, exactly.** Its type names (`TEXT_MESSAGE_CONTENT`, `TOOL_CALL_START`), its camelCase fields and its ordering rules, valid against its published JSON Schema. What Tureen adds goes in an envelope around the event, or in AG-UI's own extension points (`CUSTOM` events and metadata), never inside a standard event. |
| **Approvals** | **The stream ends, the run waits.** A stretch of events closes with AG-UI's `interrupt` outcome, which carries the approval as a record. The Tureen run stays open, in one of A2A's two waiting states. An answer resumes it as the next stretch of the same run. The answers permitted are ACP's option kinds, carried in the interrupt's schema for the answer. |
| **Moving sources** | **A2A 1.1 is adopted now,** from its development branch: `generation`, `last_seen_generation`, `if_generation_match`. It is unreleased, and that risk is accepted (see below). ACP is used at version 1. |
| **Order of work** | The decision is recorded and the plans revised first. The specification is written next, against the sources. |

### Settled with the specification

Four more answers were given on 2026-11-27, when the sources were read again for the [specification](../engine-protocol.md). The first three correct what this page said before.

| | Decided on 2026-11-27 |
| --- | --- |
| **The way in** | **A2A in, AG-UI out.** Everything a client sends is A2A: `SendMessage` starts a run, sends to a working one, or answers a waiting one. Tureen's request record travels in the request's `metadata`, under an extension URI. The inside of a run comes back as AG-UI events on one method of Tureen's own, `events/subscribe`. No client sends AG-UI's `RunAgentInput`; the daemon builds it and echoes it on `RUN_STARTED`. This answers C48. The reason: A2A's stream holds its own updates only, and an extension may add a method but not a member of that stream. |
| **Numbering** | **Two counters.** `generation` is A2A's and is used as written: it rises once for each change A2A can see (a state, a client's message, an artifact), and it guards an answer. Stored AG-UI events have a number of Tureen's own, `sequence`, in the envelope, with the same rules. Before, this page put `generation` on events; a reader of the plain A2A view would then have seen gaps, which A2A says mean missed events. |
| **Waiting** | **As A2A has it.** `TASK_STATE_AUTH_REQUIRED` for an approval, `TASK_STATE_INPUT_REQUIRED` for a question, a reached limit, a tool call answered by hand. Before, this page said `input-required` for both. |
| **Tureen's own calls** | Their shared conventions and their names are in the first draft. Their full shapes are written when each store is moved onto the engine. |

Names on the wire are the sources' own: A2A's states are `TASK_STATE_WORKING`, `TASK_STATE_CANCELED` and so on, its fields are lowerCamelCase in JSON (`ifGenerationMatch`), and its 64-bit numbers, `generation` among them, are strings. Where this page writes `input-required` or `if_generation_match` in a reading, it is quoting A2A's prose or its proto.

**The composition.** Each layer of the interface is taken from the protocol that was made for it:

| Layer | Source | Why not the others |
| --- | --- | --- |
| Framing, ids, errors, cancellation | JSON-RPC 2.0, one message per line | It is what MCP, ACP and A2A's first binding all use. One module serves the engine and the MCP wire ([EP6](#ep6-framing)). |
| Events inside a run | AG-UI 1.0 | The fullest account of what a run emits, with a schema, written rules and a test corpus. ACP has update notices only; A2A shows nothing inside a run, on principle. |
| A run seen from outside: its states, listing, subscribing, numbering, artifacts, parts | A2A 1.0, with 1.1's additions | It defines the two things AG-UI and ACP leave out: a run that outlives its reader, and several readers on one run. |
| The answers permitted to an approval | ACP version 1: `allow_once`, `allow_always`, `reject_once`, `reject_always` | AG-UI leaves the answer to a schema; A2A leaves it to prose. |
| Tool definitions; listing and paging in the queries | MCP | Tureen's tools are already described the MCP way: a name, a description, a JSON Schema. |
| Private additions | Each source's own extension point: AG-UI's `CUSTOM` and metadata, ACP's leading underscore and `_meta`, A2A's extensions | A named, fenced place, so that Tureen's own kinds don't become a second protocol. |

**Precedence.** Where two sources have a word for the same thing, the layer decides, by the table above. Each layer keeps its source's names and spelling untouched: a stretch that was stopped has AG-UI's outcome `cancelled`; a run that was stopped is in A2A's state `canceled`. Nothing is renamed to make them agree.

**Two units, two sources.** This is what lets both protocols be used as written:

| Tureen | Is | Lives |
| --- | --- | --- |
| A session | an AG-UI thread; an A2A context | for as long as the user keeps it |
| A **run** | an A2A task | from the start request to a terminal state, through any number of approvals |
| A **stretch** | an AG-UI run | from `RUN_STARTED` to `RUN_FINISHED` or `RUN_ERROR`. A run with three approvals is four stretches. |

"Stretch" is the name (decided on 2026-11-27, C46).

**The divergence register.** Where Tureen departs from a source, and why it must. These were the first entries. They have since been checked against the sources, and the register is now kept in [the specification](../engine-protocol.md#divergence-register), which has ten. Entries 3 and 4 below are as corrected.

| | Divergence | From | Why it is necessary |
| --- | --- | --- | --- |
| 1 | A start request carries only the new input, not the whole conversation, and no client sends AG-UI's request object. | AG-UI, where the application holds the history and sends all of it each time. | The daemon holds the stored session; a frontend is thin, may arrive late, and may be one of several. Narrower than it looked: AG-UI allows an agent that keeps the history. |
| 2 | Several readers on one run, and a run with no reader at all. | AG-UI, which has one reader for each request. | The window and a command are both attached whenever both are running, and a run finishes after its window closes ([Process model](process-model.md)). Taken from A2A, so it is a divergence from one source in favour of another. |
| 3 | AG-UI events travel on a method of Tureen's own, beside A2A's stream and not in it. | A2A, whose stream carries status and artifact updates only and can't be added to. | A timeline can't be drawn without the tool calls. A2A is opaque by principle, and its extension rules allow a new method. |
| 4 | A number on every stored event, `sequence`, in an envelope. | AG-UI, whose events have no numbers, and which asks a transport not to invent an envelope (a SHOULD). | Rejoining by position. AG-UI allows sequence numbers for a transport of its own. The rules are those A2A 1.1 gives `generation`, but it is a second counter. |
| 5 | Calls for sessions, hosts, models, collections, settings and long tasks. | All of them: no protocol read covers these. | They are Tureen's own subject matter. Named and paged by MCP's conventions. |

**Risks accepted with the decision.**

- **A2A 1.1 is not released.** It was read from a development branch on 2026-11-27. Its changelog has no 1.1 entry and the design record behind most of it is marked "Proposed". If it changes before release, the envelope and the run calls change with it. To look again when 1.1 is released (E8). Looked at again on 2026-11-27: still unreleased, its milestone a month overdue, and the branch unchanged since it was read (see [EP10](#ep10-a2a-the-agent2agent-protocol)).
- **AG-UI is young and has one main carrier.** Version 1.0 is ten weeks old, no foundation or governance document was found, and most recent commits are from one company. In its favour: the specification is frozen, 1.1 as drafted adds two optional fields, and retired shapes are kept in a register with dates.
- **A public format in someone else's style.** `--json` output will be upper-case type names and camelCase fields. That is the price of scripts and tools written for AG-UI working on Tureen's output.
- **The readings were of specifications, not of running code.** No SDK was run. The specification pass is the first real test of whether the composition holds.

## The decision in parts

What the decision makes of each matter. A line marked **proposed** is a consequence drawn while writing this page, not something discussed; see [what is new and what is not](README.md#what-a-page-holds).

### EP1. One vocabulary

Settled by the precedence rule. The overview used to draw on three vocabularies (its own nine event names, Tau's, and Codex's with ACP's names); there is now one for each layer.

| Concept | Name and shape from | Was, in the overview |
| --- | --- | --- |
| A session | AG-UI `threadId`; A2A context | a row in `chats` |
| A run | A2A task | — |
| A stretch | AG-UI run | — |
| A message, as it is written | AG-UI `TEXT_MESSAGE_START`, `_CONTENT`, `_END` | `text_delta` |
| A tool call and its result | AG-UI `TOOL_CALL_START`, `_ARGS`, `_END`, then `TOOL_CALL_RESULT` | `tool_call`, `tool_result` |
| Reasoning; steps; side-by-side models | AG-UI's reasoning events, `STEP_STARTED` and `STEP_FINISHED`, the subagent events | — |
| An approval asked | AG-UI `RUN_FINISHED` with the `interrupt` outcome, carrying an `Interrupt` | `approval_wanted` |
| An approval answered | An AG-UI resume entry in the next stretch's request, echoed on its `RUN_STARTED` | `approval_given` |
| The answers permitted | ACP's four option kinds, inside the interrupt's schema for the answer | "the request carries its answers" |
| A run's state | A2A: `submitted`, `working`; interrupted; terminal: `completed`, `failed`, `canceled`, `rejected` | "running, waiting for approval, finished" |
| How a stretch ended | AG-UI: outcome success, interrupt or `cancelled`; `RUN_ERROR` | `run_finished` |
| A result kept under a handle | A2A artifact, made of parts | `artifact` |
| Token counts | AG-UI's usage accounting on the closing event | "cost and token counts are events" |

Not settled by the rule, and for the specification:

- **`limit_reached`.** Answered on 2026-11-27 (C47): an interrupt the user answers, by raising the limit or finishing. With nobody to ask it finishes.
- **Which interrupted state.** Answered on 2026-11-27: as A2A has it. An approval is `TASK_STATE_AUTH_REQUIRED`, where A2A puts "human approval before a destructive action"; a question is `TASK_STATE_INPUT_REQUIRED`.
- **Tureen's own kinds.** A decision, a comparison, an image and a search are tool calls in Conductor already, so they are `TOOL_CALL_*` events with parts in the result. What is left over (cost in money, an artifact's handle, which host answered) goes in metadata or a fenced `CUSTOM` event. **Proposed.** (C47)
- **Deltas.** AG-UI's are increments to append. The overview followed Tau, where each delta carries the whole message so far. AG-UI's rule wins; the overview is revised.

### EP2. The calls

Run calls follow A2A's operations wherever one exists. The names below are A2A's, and they are the JSON-RPC method names too ([specification](../engine-protocol.md#the-outside-view-a-run-as-an-a2a-task)).

| Group | Calls | Source |
| --- | --- | --- |
| Runs | start one, send to one or answer one (`SendMessage`); fetch, or wait for a change (`GetTask` with `currentGeneration`); list by session and state, paged (`ListTasks`); stop (`CancelTask`); follow from outside (`SubscribeToTask` with `lastSeenGeneration`) | A2A 1.0 and 1.1 |
| Following the inside of a run | `events/subscribe`, continuing after a `sequence` | Tureen's own, as an A2A extension may add a method |
| Answering an approval | AG-UI resume entries, `resolved` with a payload or `cancelled`, as a data part of a message to the waiting run, guarded by `ifGenerationMatch` | AG-UI for the entry; A2A 1.1 for the guard |
| Steering | a message to a working run, accepted or refused on its own | A2A's `SendMessage`. A2A 1.1's `SendLiveMessage` is meant for this. Its JSON-RPC binding is not written out on the branch read (E8, EP10). |
| Sessions | list, open, rename, pin, delete, export, search | Tureen's own (divergence 5) |
| Hosts and models | list, add, edit, test, pull, delete, details | Tureen's own |
| Collections | list, create, add, build, delete, search | Tureen's own |
| Settings | get, set, watch | Tureen's own; see [Settings storage](settings-storage.md) |
| Long tasks | list, progress, cancel | Tureen's own; a long task may turn out to be a run |

Tureen's own calls take MCP's conventions: `noun/verb` method names, a cursor for paging, a `list_changed` notice when a list changes. **Proposed.**

Answered on 2026-11-27 (C48): A2A's `SendMessage` is the request. Tureen's request record rides in its `metadata`. AG-UI's `RunAgentInput` is not sent by a client; the daemon builds it from the message and the record and echoes it on `RUN_STARTED`. See [Sending](../engine-protocol.md#sending-start-steer-answer).

A question that changes the size of the work: **may a frontend read the database directly?** The search provider does; that much is settled. For the window it was open (C44). The daemon is the only writer either way.

**Decided on 2026-11-27 (C44): calls only.**

| | Decided |
| --- | --- |
| The window and the `tureen` command | Never open the database. Every list, search and session read is a call to the daemon. The schema is private to the daemon. |
| The search provider | Stays the one process that reads the database without the daemon. It reads `PRAGMA user_version` first, never upgrades anything, and returns nothing while the version is not the one it was built for. **Cut on 2026-12-06:** [WP-201](../development/step-8.md#wp-201-the-read-only-reader) and [WP-202](../development/step-8.md#wp-202-the-search-provider). "Not the one it was built for" is read as: equal, or nothing. |
| Opening a long session | The newest part first, with a cursor; older parts as the user scrolls up. |
| The socket's cost | Measured with the daemon skeleton (build order step 1): the session list, a search and a session's replay, beside [D13](../experiments/d13/results.md)'s direct figures. |

Why: a daemon outlives windows across an update, so a window that read the tables would have to match the daemon's schema as well as its protocol; the rules for layered settings and for which messages are current stay in one place; and the calls are needed anyway for the command. Artifact bytes already come only through `artifacts/read`.

What follows, my reading and not yet discussed:

- **The search provider's queries are the only shape promised outside the daemon:** session titles, and the two search tables. A migration that changes them changes the provider in the same release.
- **Pages are whole runs,** counted back from the end: `run_events` is keyed by session and run, so that is one range read. **Proposed.** Which call carries it (`sessions/get` with a cursor, or `events/subscribe` given a range of runs) is not chosen.
- **Find in a session becomes a call,** since the window no longer holds all of a long session. `sessions/search` limited to one session would do. **Proposed.**
- **The window's timeline must grow upwards** without losing its place. Not designed then; built on 2026-11-28 as the timeline widget (WP-24). [D16](../experiments/d16/results.md) tried it on 2026-11-28: a list view kept its place by itself as older pages were added; a box of widgets needed code to move the adjustment before each layout.
- **A limit to measure against** is proposed as: a session opens within 200 ms with the file in memory. If the socket can't meet it, the fallback is the option not taken: the window reads `run_events` directly, and nothing else.
- **Measured on 2026-11-28, by a subagent ([D16](../experiments/d16/results.md)), with a toy server: the socket meets it.** The newest 30 turns arrive in 2 to 3 ms at any session length. A whole 2,000-turn session takes 64 to 126 ms in one request and 112 to 172 ms in pages, 9 to 13% more than reading directly. The fallback is not needed on this evidence. Drawing does not meet 200 ms on that machine: about 0.6 s to the first frame for the newest 30 turns, 0.21 to 0.26 s with a width hint on each label. Whether the target covers drawing was never said. **Decided on 2026-11-28: 200 ms is for the data only. The first frame has its own target,** 300 ms on the development machine, measured with real rows on a real display (WP-58). The figure 300 is mine, offered with the question.

### EP3. Request records

Each kind of run starts from a plain record a frontend fills in: a chat turn, a comparison, a model-to-model conversation, a decision, an image generation, an agent run, a recipe, one direct tool call. It is the start request of EP2, and by AG-UI's rule it is echoed on the first event of the run, so the stored log begins with what was asked.

- Attachments are A2A parts: text, bytes, a URL, or structured data, each with a media type. A file or image is the URL form, a handle or a path, not bytes inside the record.
- The settings a run used are recorded with it ([a run keeps the settings it started with](../architecture.md#settings)). As part of the echoed request, they are in the first event.

### EP4. Stored and sent

The stored event is the sent event: an AG-UI event in Tureen's envelope. AG-UI's rules for reading are adopted as written:

- **Tolerant reader, strict writer.** Something unrecognised is dropped with a warning and the stream goes on. A known field with a bad value is fatal and is never repaired. Nothing the protocol already has a place for may travel only in an addition, since an older reader will drop it.
- **The version is inside the exchange,** from both sides, so that a stored run says which version wrote it.
- **Arrival order is the order.** Timestamps are information only. Ids are opaque strings. An absent field is absent, never `null`.
- **The same checks on every path,** a live stream and a stored log read back alike.

The envelope holds the run's id, the request the stream belongs to, and the event's `sequence`. A stored event has a `sequence`; a passing one (a piece of text as it is typed) has none and is not stored. A late reader gets the text so far as one piece, between the stored start and end. See [The inside view](../engine-protocol.md#the-inside-view-ag-ui-events).

Checking is done against AG-UI's published schema, vendored, with the `jsonschema` package Tureen already requires. AG-UI's Python package would bring pydantic and is not needed. **Proposed;** it bears on A9. (C49)

### EP5. The in-process form

The in-process form is a transport, in AG-UI's sense: its specification names "in-process pipes" among the custom transports it allows, under a contract of four points (ordered and complete delivery, the request delivered first, an ending that can be told from a broken connection, a way to refuse a bad request). The in-process form and the socket form are two bindings of one protocol if both meet that contract.

So what crosses the in-process boundary is the same plain data as on the wire, not a Python object with methods. The guard stands: a test mode in which the in-process boundary writes every message to JSON and reads it back, so that the whole suite proves the wire form. The window is developed against this form first and must work unchanged over the socket.

### EP6. Framing

Answered: JSON-RPC 2.0, one JSON message per line, as MCP and ACP do over standard input and output. One framing module serves the engine protocol, the MCP client and the MCP server. AG-UI asks a custom transport to frame events as its own binding does, one bare event per frame, "rather than inventing a new envelope". That is a SHOULD, and the socket goes against it for the sake of the number; `--json` follows it. It is entry 4 of the register.

### EP7. Several frontends on one run

A2A's rules, with 1.1's additions:

- Each subscriber gets the same events in the same order, and closing one stream does not affect the others or the run.
- A subscriber to a run's events with no position gets them from the first. One with a position asks to continue after a `sequence`; the daemon keeps its log and so always can. On A2A's own stream the position is a `generation`, and A2A lets a server answer with a snapshot instead; a reader must cope with either.
- Both counters rise by exactly one, so a gap is proof of something missed: `sequence` for each stored event, `generation` for each change to the task.
- An approval is answered against the `generation` the answerer last saw (`ifGenerationMatch`). An answer from a notification to a card that another frontend has already answered is refused by number, not by timing. This is what "the first answer wins" means.
- A message that can't be taken just now is refused to its sender alone and is not an event of the run.

Left to specify: how a frontend learns which runs exist (A2A's `ListTasks`), and whether following a session and following a run are different calls.

### EP8. ACP's two roles

Unchanged in substance, and nearer than before. With the events AG-UI's and the run A2A's, each way in or out is a thin translation and not a second design.

| Way in or out | What it gives | What it now costs |
| --- | --- | --- |
| ACP, in: an editor drives Tureen | Tureen's models and tools inside Zed or a JetBrains editor. | A translating frontend. The option kinds are already ACP's. |
| ACP, out: Tureen drives an outside agent | Claude Code, Codex, goose or Pi as an optional engine ([option 5](../os-agent-computer-tools-use.md#options)). **Wanted: B6 was answered yes for this on 2026-11-27.** | Nothing in the engine protocol: one more `kind` of run. The cost is elsewhere, below. |
| A2A, in: another program hands Tureen a piece of work | A run as a task, on the HTTP listener ([EP10](#ep10-a2a-the-agent2agent-protocol)). | The run calls are already A2A's operations; the stream is cut down to status and artifacts. |
| A2A, out: Tureen delegates to an agent | A fourth tool source. | As before. |
| AG-UI, out: an agent built on a framework, in a tab | Much like a provider ([EP11](#ep11-ag-ui-the-agentuser-interaction-protocol)). | Its events are already what the timeline reads. |
| AG-UI, in: another application shows Tureen's runs | The weakest case. | The events are already AG-UI's; the application would have to accept that Tureen holds the history. |

All are B6, B7, B16 and B17. **One is now wanted:** Tureen driving an outside agent (B6, answered yes on 2026-11-27). The rest are later, if at all, the editor half of B6 among them. None blocks the engine's own protocol. E4 asked whether ACP's Python library works without asyncio, which matters for the one that is wanted. It was looked up on 2026-11-27; the answer is below.

**ACP's Python library (E4).** Read from the wheel of `agent-client-protocol` 1.1.0 (PyPI, 2026-11-26; Apache-2.0; from `agentclientprotocol/python-sdk`). It is about 20,000 lines, 12,800 of them generated pydantic models: `acp/schema.py` for protocol version 1 (from schema 1.35.0) and `acp/experimental/v2/schema.py` for the preview. It needs pydantic 2.7 or later and Python 3.10 to 3.15. HTTP and WebSocket transports are an extra that brings `httpx2`, `websockets` and `starlette`.

- **Its connections need asyncio.** Every piece that talks: the JSON-RPC connection, the stdio transport, the client and agent sides, and the HTTP and WebSocket transports. There is no blocking API. Its stdio reader is a thread that hands lines to an event loop. Using it would mean an asyncio loop on its own thread, the bridge to GLib that A6 declined for MCP.
- **Its models don't**, but they are pydantic, which A6 kept out of the app.
- **The schema is published as JSON** in the protocol's repository: `schema/v1/schema.json` (draft 2020-12, 203 definitions, 1.35.0 of 2026-11-23), with a `meta.json` listing every method's name, and an unstable schema beside it. Tureen's `jsonschema` 4.19 accepts it as a valid draft 2020-12 schema.

So the library would bring both things A6 kept out, and nothing Tureen can't do on its own framing. **Decided on 2026-11-27: the outside-agent adapter is Tureen's own ACP client on the JSON-RPC module, with messages checked against ACP's published JSON Schema in the tests, as AG-UI's events are (C49).** ACP's Python library is not used. It is the same shape as A6: own code at run time, the protocol's own definitions as the judge. That leaves A9 as it was: no new runtime dependency.

**The three proposals not read before**, all at the "Draft" stage of ACP's process (the stages are Draft, Preview and Completed; only Completed is a stability commitment):

| Proposal | What it is | For Tureen |
| --- | --- | --- |
| Proxy chains (`proxy/initialize`, `proxy/successor`) | Components between a client and an agent that can change messages either way, run by a "conductor" through which every message passes. One protocol version for the whole chain. Implemented in the Rust SDK, behind `unstable_proxy_chains`. | Nothing for now. A chain would look like one agent to Tureen's adapter. |
| MCP over ACP (`mcp/message`) | A client offers MCP tools to the agent over the ACP connection it already has, declared as an MCP server of `"type": "acp"`, with no second process or port. **MCP 2026-07-28 only**, with no `initialize`. | Worth watching. Tureen could offer its own tools to an outside agent this way, under its own policy. It would need the 2026-07-28 form, which Tureen's MCP server builds second ([E3](../mcp-server.md#which-form-clients-send-e3)). |
| Session status (`session/status`) | A read-only question: is a session `open` (in memory), `saved` (can be resumed) or unknown (error `-32002`)? It never loads or changes a session. In v2 an open session also reports `running`, `idle` or `requires_action`. | Useful for resuming. After a daemon restart Tureen can ask whether the agent still knows a session before it offers to resume (the History row below). |

The version 1 schema that was only partly readable before is now read as JSON, as above. Version 2 is still a preview: 16 proposals in "Preview" stage.

**What driving an outside agent asks of the design.** A first analysis, not yet discussed. It is a second kind of run with different rules, never a replacement for Tureen's engine ([Agent engine](agent-engine-build-or-reuse.md#ae3-the-outside-agent-is-a-separate-question)).

| Matter | What follows |
| --- | --- |
| The adapter | An ACP client: start the agent as a child process, prompt it, read its updates, answer its permission requests. Its updates are translated into AG-UI events, so every frontend works unchanged. Small, and it reuses the framing module. Own code, not ACP's Python library, which needs asyncio and pydantic (E4; decided on 2026-11-27, above). Built against ACP version 1; version 2 is a preview. |
| A rule to hold from now on | **No native layer may assume that every tool call in a log was run by Tureen.** An outside agent's calls are reported, not made. The specification already marks a call's origin for the engine's own searches; an outside agent's calls take a third value. **Proposed.** |
| Policy | Allowed models, step and cost limits, command rules and the sandbox profile do not reach inside. Tureen can contain only the whole agent process. The UI must say so plainly. |
| Models, keys, cost | The agent's own. Token counts and cost are whatever it reports. |
| Approvals | ACP asks in the middle of a stream and waits in memory. It is shown as an ordinary card, never answered automatically (OpenHands' practice of choosing the first option is the caution). But a waiting outside run does not survive a daemon restart, since the agent process dies with it. |
| History | Tureen stores the events it saw. Resuming depends on whether that agent can load a session. |
| The Flatpak | A host-installed agent is not visible in the sandbox; this needs host access there. With [Containment and the Flatpak](containment-and-flatpak.md). |
| Moving targets | ACP version 2 is a preview, and each agent implements ACP a little differently. A test burden for each agent, not for the protocol. |

### EP9. What is left for D-Bus

**Answered on 2026-11-27, by the process model.** An earlier draft of [GNOME item 7](../gnome-desktop-integration.md#7-d-bus-interface) had a D-Bus interface that mirrored the engine: `StartRun`, a `RunEvent` signal, `AnswerApproval`, `StopRun`. With the engine protocol on the daemon's socket, that would be a second way to do the same thing, over a transport the overview calls poor at streaming. It is not built. Nor are the hand-off approver and the "something changed" signal, which existed for commands with an engine of their own.

What is left for D-Bus: application actions and activation, which GApplication provides, and the search provider's own interface. The GNOME plan is revised to match.

### EP10. A2A, the Agent2Agent protocol

Read on 2026-11-27 from a checkout of the specification repository (`~/repos/a2a`, commit `a506d01d` of 2026-11-25, 103 commits after release 1.0.1). The specification document and `specification/a2a.proto`, which the project names as the one normative definition, were read, with the topic pages on the life of a task, streaming, extensions and MCP. No SDK was read and nothing was run. That is version 1.0; the unreleased 1.1 was then read from its development branch and has its own part below. What follows in the first three tables is from those files; the rest is analysis.

**What it is.** A protocol for one agent to hand work to another, as peers that can't see inside each other. Its stated principle is "opaque execution": agents work together "without needing to share their internal thoughts, plans, or tool implementations". It is Apache-2.0, a Linux Foundation project (the proto package is `lf.a2a.v1`), governed by a steering committee of nine companies: Google, Microsoft, Cisco, Amazon Web Services, Salesforce, ServiceNow, SAP, IBM and Bloomberg. Version 1.0.0 is dated 2026-03-12 and broke a good deal from 0.3; a 1.1 release candidate is tagged. SDKs are listed for Python, Go, Java, JavaScript, .NET and Rust, and the roadmap names a compatibility kit and an inspector.

| | |
| --- | --- |
| Shape | Three layers: a data model (protobuf), abstract operations, and bindings. Standard bindings: JSON-RPC 2.0 over HTTP with Server-Sent Events for streams; gRPC; HTTP and JSON. All three are HTTP. Custom bindings are allowed and named by a URI. |
| Discovery | An **Agent Card**: a JSON document at `/.well-known/agent-card.json`, or configured directly. It lists the agent's skills (id, name, description, tags, examples, input and output media types), its interfaces, capabilities and security schemes, and may be signed. |
| Client to agent | `SendMessage`, `SendStreamingMessage`, `GetTask`, `ListTasks` (filter by context and state, paged), `CancelTask`, `SubscribeToTask`, four operations for webhooks, `GetExtendedAgentCard`. |
| Agent to client | Nothing is called on the client. The agent answers with a `Message` or a `Task`, streams `TaskStatusUpdateEvent` and `TaskArtifactUpdateEvent`, or posts the same to a webhook the client registered. |
| Units | A **context** groups tasks and messages (a conversation). A **task** is one unit of work with a state. A **message** is a turn, made of **parts** (text, bytes, a URL, or structured data, each with a media type and file name). An **artifact** is an output of a task, with an id and a name, sent whole or in chunks (`append`, `last_chunk`). |
| Task states | `submitted`, `working`; interrupted: `input-required`, `auth-required`; terminal: `completed`, `failed`, `canceled`, `rejected`. A finished task can't be restarted: a follow-up is a new task in the same context, pointing back with `referenceTaskIds`. |
| Versions | The client states `A2A-Version` (major and minor) on every request; an unsupported version is an error. Renamed fields stay, deprecated, until the next major version. |
| Extensions | Declared in the Agent Card by URI, opted into per request, with their data in `metadata` under that URI. They may add methods and sub-states but may not add fields or enum values to the core types. |

Measured against the same needs as ACP in [the overview](../architecture.md#engine-protocol):

| Need | In A2A | Detail |
| --- | --- | --- |
| Approval with a list of permitted answers | No | A task can stop in `input-required` or `auth-required` with a message in prose. "Human approval before a destructive action" is given as a use of `auth-required`, and the specification then says it defines no scope, representation or validity for the answer: that is left to the agent or an extension. Structured questions are on the roadmap as something to explore, and are not in 1.1 as it stands. |
| A run that outlives its frontend | Yes | "The task lifecycle is independent of any individual stream's lifecycle." A client may ask for a task to be returned at once and poll, subscribe, or be called back. |
| Several frontends on one run | Yes | An agent may serve several streams for one task; each gets the same events in the same order, and closing one doesn't affect the others. Whether to do so is the agent's choice ("MAY"). |
| Rejoining by position | No at 1.0; partly at 1.1, below | At 1.0 `SubscribeToTask` takes only the task's id. Its first event is the whole current task, then live events, so nothing is lost between asking and subscribing; but there is no "everything after 41". The specification says messages "MUST NOT be considered a reliable delivery mechanism", and what goes into a task's history is the agent's decision. A finished task can't be subscribed to, only fetched. |
| A socket, for a daemon | Not as standard | Every standard binding is HTTP, and the card's URL "must be a valid absolute HTTPS URL in production". No stdio and no Unix socket. A local binding would be a custom one, which the rules allow. |
| Work that isn't coding | Yes | Nothing in it is about code. Parts carry any media type; artifacts are first-class outputs; skills declare what they take and give. |
| Seeing inside a run | No, by design | No tool-call events, no reasoning, no token counts or cost. Opaque execution is a principle, not a gap. |
| Steering a running task | Partly at 1.0; yes at 1.1, below | At 1.0 an agent "MAY" accept messages for a task that hasn't finished, and no more is said. |
| No asyncio | Unclear | The wire is plain HTTP and Server-Sent Events, which Tureen's libsoup transport already speaks. The Python SDK was not read. |

**Version 1.1, as it stands on its development branch.** Read on 2026-11-27 from the `dev-1.1` branch of the same checkout (commit `9e2d7554` of that day, three commits after the `v1.1.0-rc` tag of 2026-10-29). It is not released: the changelog has no 1.1 entry, and the design record behind most of it (`adrs/adr-002-coherent-task-history.md`) is marked "Proposed". Everything in it is additive to 1.0. It changes several rows of the table above, and it is aimed at the same problems as Tureen's [Runs and events](../architecture.md#runs-and-events).

| Addition | What it is |
| --- | --- |
| `generation` | A counter on every task, starting at 1 and raised by exactly 1 on every change: a status update, a client message, an artifact addition or update. Each change is one event, and each event carries the generation after it. A client that sees N then N+2 knows it missed something and fetches the task. Ordering is by generation and never by timestamp; the record says timestamps "are unreliable across distributed producers". |
| Resuming a subscription | `SubscribeToTask` takes `last_seen_generation`. It is a hint: the server "MUST either continue the stream from that generation or open with a Task snapshot". A server that keeps no per-generation history just sends the snapshot, and the client tells which happened from the first event. |
| Long-polling | `GetTask` with `current_generation` is held open until the task moves past that number. |
| A guard against lost updates | `if_generation_match` on a sent message: the server refuses it if the task has moved on since the client last looked. Meant for several clients acting on one task. |
| `timeline` | One ordered record of the interaction: client messages and agent status entries, each with its generation. It replaces `history` and the message on the status, both deprecated until 2.0. Artifacts are kept apart and carry `start_generation` and `end_generation`, so that chunks of a streamed artifact do not flood the ordered record. The record is explicit that this is "not a full trajectory or trace of the agent's internal execution", only the interaction on the wire. |
| `SendLiveMessage` | A two-way exchange bound to one task: send input while the agent works, or attach only to watch. Over HTTP the first call's response is the open stream and further input goes in short separate calls, each answered with the task's state. A single input can be refused with a `StreamError` that leaves the stream open, changes nothing and is told only to its sender. |
| Client messages as events | `TaskMessageUpdateEvent`, so every subscriber sees what another client sent. Sent only to clients that asked for version 1.1. |
| Client-written artifacts | A client may send artifacts as well as messages, each marked with who wrote it. |
| Unknown kinds | A client "MUST" skip a timeline entry or stream payload of a kind it doesn't know, and carry on. |
| States clarified | Interrupted states are not terminal. The agent keeps control and may leave them without a message from the client; a stream closes only at a terminal state. This settles the disagreement between pages noted under "Not known" below. |
| Discovery | A catalogue document at `/.well-known/ai-catalog.json` listing several agents' cards is now preferred to one card per host. |

What the design record proposed and the branch does not have: an `elicitations` collection for structured questions. Nothing by that name is in the proto or the specification on this branch, so approvals with permitted answers are still not in A2A at 1.1.

**Looked at again on 2026-11-27 (E8).** Read through GitHub's API, the protocol's PyPI entry and the checkout, the same day as the reading above.

- **1.1 is not released.** The newest release is still 1.0.1 (2026-05-28), and the newest tag is `v1.1.0-rc` (2026-10-29). The `v1.1` milestone was due on 2026-10-22, with one issue still open: `excludeArtifacts` on `GetTask`, which is additive. `dev-1.1` has no commits after `9e2d7554`, the commit read. An open pull request adds conformance tests for 1.1 (#2468). So nothing differs yet from what was read. The release date is not known.
- **Structured questions went to an extension.** The pull request that added `elicitations` (#2149, the design record's proposal) was closed unmerged on 2026-09-22: "agreed in TSC meeting this should rather be handled by an extension for now." No such extension was found in the protocol's repository. So approvals with permitted answers stay ACP's option kinds, as decided, and an A2A extension for them may come later. An "Agent Steering" extension proposal is open (#2125).
- **The design record and the branch.** ADR-002 is still marked "Proposed", although the timeline and the artifact ranges it proposed were merged (#2129). Where they differ, the record is narrower, not contrary. It covers the timeline, `start_generation` and `end_generation`, and elicitations. `SendLiveMessage`, `TaskMessageUpdateEvent`, client-written artifacts, `last_seen_generation`, `if_generation_match` and `current_generation` came from other pull requests and are not in it. The one real difference is elicitations, settled above. The proto and the specification follow the same rules for `generation`: it starts at 1 and rises by exactly 1 on each change, and each event carries the new value. So the record is not needed to read `generation`.
- **`SendLiveMessage` over JSON-RPC, corrected.** The specification's method table (5.3) does give it a JSON-RPC name, `SendLiveMessage`. What is missing is its entry in the JSON-RPC binding (section 9.4 lists every other method). The operation's own section (3.1.12) gives the rule for every transport. On HTTP, the first call's response is the stream back to the client, and more input goes in short calls to the same operation, each answered with the task's state. On "transports with native duplex", both directions share one connection. Tureen's socket is a duplex connection, so the second rule may fit it better than HTTP's does. Not decided; entry 7 of the [register](../engine-protocol.md#divergence-register) stays as it is until 1.1 is released.
- **The Python SDK** is `a2a-sdk` 1.3.1 (2026-11-17, Apache-2.0, Python 3.10+). It is asyncio throughout: every client call is `async def`, and its servers are Starlette, FastAPI or gRPC. It needs pydantic, protobuf, `google-api-core`, httpx and `json-rpc`. Its types are generated from the proto, and it speaks protocol 1.0, with an adapter for 0.3. It has no `generation` and nothing of 1.1. So it is not usable by Tureen at run time, for the same reasons as ACP's library (E4). The proto in the checkout is the definition to check against.
- **Who speaks it.** The Linux Foundation counts more than 150 supporting organisations. The products named are cloud and enterprise platforms, among them Google's, Microsoft's Azure AI Foundry and Copilot Studio, AWS, Salesforce, SAP and ServiceNow. No desktop application or local agent of the kind Tureen talks to was found speaking it. That bears on B7 (Tureen as an A2A agent), not on the engine protocol, which uses A2A's shapes on its own socket.

The same record chose this additive design over an alternative it defers to a version 2: "model the task as an ordered event log" with messages and artifacts as one type. That deferred design is what Tureen's overview already proposes for its own engine.

The needs table, corrected for 1.1:

| Need | At 1.0 | At 1.1, unreleased |
| --- | --- | --- |
| Rejoining by position | No | Partly. A client may ask to continue after a generation, and the server may answer with a snapshot instead. Gaps can always be detected. A server that does keep the history gives what Tureen wants; the protocol doesn't require it to. |
| Several frontends on one run | Yes | Yes, and now with each other's input visible and a guard against acting on a stale view. |
| Steering a running task | Partly | Yes, where the agent accepts it: live messages to a working task, each one accepted or refused on its own. |
| Approval with permitted answers | No | No. Proposed, not present. |
| Seeing inside a run | No, by design | No, and restated. |
| A socket, for a daemon | Not as standard | The same. |

So 1.1 closes about half of the distance between A2A and what the engine needs, and the half it leaves is the half that A2A's principle rules out. The conclusion is unchanged; the borrowing is richer.

**ACP and A2A are not rivals for one place.** ACP joins a frontend to an agent it is operating: the frontend sees each tool call and is asked for each permission. A2A joins two agents that keep their workings to themselves. Tureen has both kinds of edge:

| Edge | What crosses it | Nearer fit |
| --- | --- | --- |
| The window, a command, a notification ↔ Tureen's engine | Every event of a run: text as it is typed, each tool call, each approval with its answers, cost. | Neither as it stands. This is the engine's own protocol. |
| An editor ↔ Tureen's engine | A session the editor's user watches and approves. | ACP |
| Tureen ↔ a coding agent on this computer | A process Tureen starts and supervises, with its permission requests shown as cards. | ACP |
| Another program or agent ↔ Tureen, for a whole piece of work | "Do this, tell me when it is done, give me the results." | A2A, or the agent as an MCP tool (B7) |
| Tureen ↔ an agent somewhere else | The same, outwards. | A2A |

So the provisional answer of the time stood, and A2A sharpened the reason for it. (The answer has since been decided, and A2A's part in it is the run seen from outside; see [The decision](#the-decision).) ACP leaves to the agent whether a run carries on with nobody attached and whether several frontends may share it; A2A defines both, and lacks the two things a timeline can't do without: typed approvals and sight of the tool calls. Neither has a stable local socket, and neither promises rejoining by position: ACP not at all, A2A from 1.1 only if the server chooses to keep the history. A protocol that satisfied the whole list would be A2A's task model and numbering with ACP's permission requests and sight of the tool calls, which is close to a description of what the overview proposes to write.

**What is worth taking for the engine's own protocol.** A2A has thought hardest about the parts ACP leaves to the agent, so it is the better model for those:

| From A2A | For Tureen |
| --- | --- |
| Three classes of state: working, interrupted, terminal. | The overview has "running, waiting for approval, finished". "Interrupted" is the same idea and generalises it: waiting for approval and waiting for an answer are both interruptions, and a blocking call returns at either. |
| The first thing a subscriber gets is the whole current state. | Worth having beside rejoining by number: a frontend with no position (a notification, a new window) asks for the state; one with a position asks for the log after it. |
| A finished task is immutable; a follow-up is a new task in the same context that refers back. | This is Tureen's session and run exactly, and supports storing runs as closed records. |
| Messages are for talking; artifacts are for results, with an id, a name and chunks. | Conductor's artifacts and handles are the same split. A2A's `append` and `last_chunk` are a second way to stream, beside ACP-style updates. |
| A part is text, bytes, a URL or structured data, always with a media type. | A good shape for attachments in request records ([EP3](#ep3-request-records)): the URL form is the "by handle or path" case. |
| The version travels on every request. | The same choice MCP made in its 2026-07-28 form. Suits a window and a daemon of different versions. |
| Listing tasks by context and state, with paging. | A model for the session and run queries in [EP2](#ep2-the-calls). |
| From 1.1: a counter raised by exactly one per change, carried on every event. | The overview's "next number in the run", with one more property spelled out: exactly one, so a gap is proof of a missed event. Worth stating the same way. |
| From 1.1: resume after a number, or get a snapshot; the reader tells which from the first event. | A clean contract for [catching up by number](../architecture.md#runs-and-events) when the log has been trimmed or the reader is too far behind. Tureen's engine keeps its log, so it would always continue; the fallback still makes the rule total. |
| From 1.1: refuse an input if the task has moved on since the sender last looked. | The overview's "every attached frontend is asked; the first answer wins" needs exactly this: an approval answered from a notification against a card that another frontend has already answered is refused by number, not by timing. |
| From 1.1: streamed chunks kept out of the ordered record, placed by a start and an end number. | The overview already sends typing without storing it. This is the same split with a way to say where a streamed result sits in the order. |
| From 1.1: a reader skips kinds it doesn't know. | Already suggested in [EP4](#ep4-stored-and-sent); A2A makes it a requirement on both sides. |
| From 1.1: one input refused without ending the stream, told only to its sender, recorded nowhere. | A model for [steering](#ep2-the-calls): a message the engine can't take just now is not an event of the run. |
| From 1.1: two-way exchange over HTTP as one open stream down and short calls up. | How any frontend on Tureen's libsoup transport would talk to a daemon over HTTP, if it ever did. |

One conflict, since settled by the precedence rule in [The decision](#the-decision): the overview said to use ACP's names where the concepts match. A2A names some of the same concepts differently, down to spelling (`canceled` against ACP's `cancelled`). Where both have a word, which wins? A suggestion: ACP's for what happens inside a run (permission options, tool-call statuses, stop reasons), A2A's for the run seen from outside (its states, artifacts and parts), since those are the halves each protocol was made for.

**A2A as a way in: Tureen as an A2A agent.** Another agent hands Tureen a piece of work and gets a task back. This is what B7 asks for (the agent as an MCP tool), and A2A fits it better than MCP does: a `tools/call` result isn't streamed and has no life of its own, while a task can run for minutes, be cancelled, be listed and be watched. A Conductor run maps onto it with little strain:

| Tureen | A2A |
| --- | --- |
| Session | context |
| Run | task |
| Waiting for approval | `input-required` or `auth-required`, with the card shown in Tureen, or the question put to the caller |
| Artifact `image#3` | an artifact with an image part |
| Recipes; the interaction types | skills in the Agent Card |
| Refused by policy | `rejected` |

It would sit beside the HTTP [MCP server](../mcp-server.md#http), on the same listener and under the same rules: loopback only, a bearer token always, `Host` and `Origin` checked, the `mcp` profile's empty list of allowed models. A2A's security model (OAuth, mutual TLS, signed cards) is built for agents across organisations; on one machine a bearer token is one of its declared schemes and is enough. What Tureen offers that few other A2A agents would is in [Tureen differentiation](../../tureen-differentiation.md): ask three models and have a fourth judge, as a skill another agent can call.

**A2A as a way out: Tureen delegating to an A2A agent.** A fourth tool source, beside Tureen's, the OS tools and MCP: each skill of a configured agent becomes a tool, and calling it sends a message and waits for the task. The [MCP client](../mcp-client.md#trust)'s rules carry over almost unchanged: the agent's card and its output are untrusted text, every call is at least `network` and may cost money on someone else's account, and a new or changed skill is off until reviewed. What is different from an MCP tool: the call can take a long time, can come back asking a question (`input-required`), and can't be inspected while it runs. It is also different from driving a coding agent over ACP, where Tureen sees and approves each step; here Tureen approves the delegation and nothing after it.

**Cost of either.** The JSON-RPC binding is small: eleven methods, of which four are for webhooks that a desktop app can decline (`pushNotifications: false`), and Server-Sent Events over the HTTP stack Tureen already has. It shares its framing with the MCP wire layer ([EP6](#ep6-framing)). A compatibility kit exists, which is the kind of outside judge [MCP: SDK or own code](mcp-sdk-or-own-code.md#mc5-knowing-our-own-code-is-right) wishes for. Against: the protocol broke compatibility between 0.3 and 1.0 this year, though 1.1 is additive and deprecates without removing until 2.0; a version 2 with a different history model is already being talked of; and how many agents a Tureen user would actually meet over A2A is not known.

**A name to keep straight.** A link in A2A's partner list is titled "ACP joins forces with A2A". That ACP is IBM's Agent Communication Protocol, not the Agent Client Protocol of these plans. The linked page was not read.

**Not known.** When 1.1 will be released and whether it will change before then. Whether the SDKs' servers will keep per-generation history once they have `generation`, which decides whether resuming by number works in practice: the Python SDK at 1.3.1 has no `generation` yet. Which local programs a Tureen user might run speak A2A. None was found. Answered on 2026-11-27 (E8, above): the Python SDK needs asyncio, and structured questions went to an extension. One inconsistency in the 1.0 documents (the specification says a stream closes at a terminal state, its streaming topic page and its HTTP binding section say a terminal or an interrupted one) is settled on the 1.1 branch in favour of terminal only.

### EP11. AG-UI, the Agent–User Interaction protocol

Read on 2026-11-27 from a checkout of its repository (`~/repos/ag-ui`, commit `ed94ca4a` of 2026-11-23, on its main branch). Read, in two passes that day: the whole 1.0 specification under `docs/spec/1.0` except the generated schema reference; the draft of the next version under `docs/spec/draft`, by its differences from 1.0; the head of `spec/1.0/schema.json` and `spec/README.md`; the concept pages on events, interrupts, serialization, capabilities and agents, and parts of those on middleware and subagents; `DEPRECATIONS.md`; the Python SDK's file list and `pyproject.toml`; the conformance corpus's README; the README of the A2A bridge; and the `connect` method in the TypeScript client. Not read: the code of the framework bridges, the SDKs beyond that, and the generated schema reference. Nothing was run. The first two tables are from those files; the rest is analysis.

**What it is.** A protocol between an agent and the application a person uses to talk to it: in its own words, "one request in, one ordered stream of typed events out, carrying everything the user sees of the agent". It places itself as the third of a set: MCP joins an agent to tools, A2A joins an agent to agents, AG-UI joins an agent to its user. It is MIT. No foundation and no governance document were found in the repository; its introduction says it "was born from CopilotKit's initial partnership with LangChain and CrewAI", and 168 of the last 300 commits are from CopilotKit addresses. Version 1.0 was released on 2026-09-17, by the date in its deprecation register, with a frozen specification; the README claims adoption by Google, Microsoft, Amazon and Oracle; the repository holds bridges for some twenty agent frameworks (LangGraph, CrewAI, Pydantic AI, Mastra, Google ADK, Microsoft Agent Framework, AWS Strands, the OpenAI and Claude agent SDKs and others). First-party SDKs are TypeScript, Python and .NET, all generated from the schema; eight more languages are community work.

| | |
| --- | --- |
| Shape | One message goes from application to agent: `RunAgentInput`. Everything else is events going the other way, 31 types in eight families. The direction is a rule, not an omission: "A producer MUST NOT require any mid-run message from the consumer — a run that needs outside input ends, and the answer arrives on the next run." |
| The request | `threadId`, `runId`, the whole conversation so far as `messages` ("the complete history it is being shown"), the application's own `tools`, `context` for the model, shared `state`, `resume` entries answering a previous run's interrupts, and the protocol version. |
| The events | Run: `RUN_STARTED`, `RUN_FINISHED`, `RUN_ERROR`, and optional `STEP_STARTED` and `STEP_FINISHED`. Text: `TEXT_MESSAGE_START`, `_CONTENT`, `_END`. Tool calls: `TOOL_CALL_START`, `_ARGS`, `_END`, then `TOOL_CALL_RESULT`. Reasoning: the same three-part pattern, and an encrypted value the application stores and sends back unread. Shared state: `STATE_SNAPSHOT`, `STATE_DELTA` (a JSON Patch), `MESSAGES_SNAPSHOT`. Activity: structured progress such as a plan, as a snapshot and patches. Subagents: started, finished, error, and a `subagentRunId` on other events to say whose output they are. Two passthroughs, `RAW` and `CUSTOM`. |
| How a run ends | `RUN_FINISHED` with an outcome: success, interrupt (waiting for outside input), or cancelled (stopped on purpose). `RUN_ERROR` for failure. A connection that dies with neither is a "truncated run", which has no outcome, and the reader "MUST NOT synthesize" one. |
| Units | A **thread** is a conversation. A **run** is one request and its events. `parentRunId` names a run that spawned this one. The application keeps the messages and the state and sends them back with every request; an agent "that carries nothing across the gap is conformant". |
| Tools | Two kinds. The agent's own run on its side and answer in the stream. *Frontend tools* are offered by the application in the request and executed by it: the run ends with the call unanswered, and the result travels in the next request's messages. |
| Transports | Two standard bindings, both an HTTP POST: answered as Server-Sent Events carrying one JSON event each, or as length-prefixed protobuf frames. The SSE binding states "No resumption". Custom transports are allowed by name, "WebSockets, message buses, in-process pipes", under a four-point contract: ordered and complete delivery, delivery of the request first, an ending that can be told from a broken connection, and a way to refuse a bad request. Authentication is left to the binding: "HTTP authentication, ambient process identity, or nothing". |
| Specification | Since 1.0, a JSON Schema that is "authoritative for structure" and prose in MUST and SHOULD that is "authoritative for behaviour", with obligations named per role (producer, consumer). A corpus of recorded streams, each with the outcome a client must reach, is run against the TypeScript and .NET clients. |
| Versions | The version travels inside the exchange: the application states its own in the request and the agent answers with its own on `RUN_STARTED`, "so a recorded exchange stays self-describing". Old and new peers are both served: 0.x shapes are translated on the way in for a stated twelve months. |
| Unknown and malformed | "Tolerant reader, strict writer." Something unrecognised is dropped or stripped with a warning and the stream goes on; a known field with a bad value is fatal, and is never repaired or coerced. The reader works as a fixed pipeline: translation of retired shapes, then middleware, then enforcement, then checking of order, then the application. The schema closes every object, so the tolerance is behaviour and not shape. |
| Order and ids | Order is arrival order; a timestamp "MUST NOT" be used to order events. Every id is an opaque string. An optional field with no value is left out and never sent as `null`. |
| Escape hatches | `CUSTOM` for an application's own events, with prefixed names, and `RAW` for a provider's event passed through. Both are fenced: a producer "SHOULD emit `RAW` alongside the standard events, never instead of them", and may not use `CUSTOM` for anything a standard event means. |

Measured against the same needs as ACP and A2A:

| Need | In AG-UI | Detail |
| --- | --- | --- |
| Approval with a list of permitted answers | Yes, in a different form | An `Interrupt` has an id, a reason, a message for the person, the `toolCallId` it concerns, an expiry, and a `responseSchema`: a JSON Schema for the answer. The answer is a resume entry, `resolved` with a payload or `cancelled`. A schema can carry a fixed set of choices, and a documented pattern adds `editedArgs` for "approve with edits". There is no built-in list of the ACP kind (allow once, allow always, reject once, reject always); an agent would put it in the schema. **But the run ends to ask.** The interrupt is an outcome of `RUN_FINISHED`, and the answer starts a new run. |
| A run that outlives its frontend | No | One request, one stream. If the connection drops, "the producer may have kept going, but this consumer will never see the rest". |
| Several frontends on one run | No | One consumer per exchange. Covering every open interrupt is "the *consumer's* rule to enforce", which supposes one consumer holding them. The one hint the other way is that `RUN_STARTED` may echo the request "so a consumer that did not make the request can still see what the agent was asked". |
| Rejoining by position | No | Events carry no numbers. The SSE binding does not use `Last-Event-ID`, "and a broken stream cannot be re-entered". A capability flag, `transport.resumable`, speaks of "resuming an interrupted stream by sequence number", and the specification says of it that this version defines no such mechanism. What exists instead is restating: a stream may open with a thread's earlier runs replayed as snapshots, which reconcile by message id. The TypeScript client has a `connect()` for attaching to a running agent; the protocol does not define it and the client's page leaves it to "a framework like CopilotKit". |
| A socket, for a daemon | Not as standard, and invited | The nearest of the three. A custom transport is expected, has a written contract, and "SHOULD frame events exactly as the SSE binding does", one JSON object per frame. An in-process pipe is named as a transport, which is [EP5](#ep5-the-in-process-form). |
| Work that isn't coding | Yes | Nothing in it is about code. Messages and tool results carry text, images, audio, video and documents; state and activity are arbitrary JSON. |
| Seeing inside a run | Yes, the most of the three | Tool calls with their arguments as they are written and their results; reasoning; steps; which subagent said what; token counts per provider and model on the closing event. No cost in money. |
| Steering a running task | No | Nothing travels to the agent mid-run. No stop call was found either: the TypeScript client's `abortRun()` cancels the HTTP request, and the `cancelled` outcome is "a producer's report", not a request. |
| No asyncio | Yes | The Python package is types and an encoder: about 3,800 lines, most of it generated pydantic models, with pydantic 2.11 or later as its one dependency and no asyncio in it. It has no HTTP client or server; Tureen's own transport would carry it. It also has no enforcement stage: the specification says the Python and .NET models "parse leniently with no stage that strips before application code", so the reader's rules above are met today only by the TypeScript client. |

**The draft of the next version.** `docs/spec/draft` is version 1.1, and it is the 1.0 text with two additions, both optional fields. `encryptedValueType` names what kind of opaque reasoning value a provider issued, so that it can be sent back as the right kind of block ("an Anthropic thinking signature or a `redacted_thinking` block, say"). And `error` on `TOOL_CALL_RESULT` lets a tool's result say that it failed while the run is still streaming. Its list of major changes reads "None yet". Nothing in it touches the rows marked No above: no numbers on events, no resumption, no second reader, nothing sent to a running agent. A minor version "only adds", and the one-way direction is stated as a rule, so those would need a new pattern or a new major version. They are AG-UI's design as opaque execution is A2A's, and waiting for a later version is not a plan.

**Attaching to a running agent** is not in the protocol or in this repository. The TypeScript client's `connect()` throws a not-implemented error by default; a framework supplies it.

**Where it sits beside the other two.** AG-UI is aimed at the very edge the engine's own protocol serves, an application and the agent its user is talking to, and neither ACP nor A2A is. It still can't be that protocol, and for one reason with several faces: **it puts the conversation in the application and makes the agent a function of it.** The application holds the messages and the state, sends all of them each time, and reads one stream. Tureen's engine is the other way about: it owns the stored run, and a frontend is thin, may arrive late, and may be one of several. So AG-UI has no numbered log, no second reader and no run without a reader, which are the three things the daemon route depends on, and the same three ACP leaves out.

Its shape is, however, already in Tureen. A request carrying the whole history, answered by a stream of Server-Sent Events, is what every model provider in `src/` is. An AG-UI agent looks to its application much as a chat-completions endpoint does, with tool calls, state and interruptions added.

The edge table of [EP10](#ep10-a2a-the-agent2agent-protocol), with the third protocol:

| Edge | Nearer fit |
| --- | --- |
| The window, a command, a notification ↔ Tureen's engine | Still the engine's own protocol. AG-UI is the nearest in what crosses the edge and the furthest in who keeps the record. |
| An editor ↔ Tureen's engine | ACP |
| Tureen ↔ a coding agent on this computer | ACP |
| Another program ↔ Tureen, for a whole piece of work it doesn't watch | A2A, or the agent as an MCP tool |
| Another application ↔ Tureen, to show Tureen's runs to its own user | AG-UI |
| Tureen ↔ an agent somewhere else, as a delegate | A2A |
| Tureen ↔ an agent someone built on a framework, shown in a Tureen tab | AG-UI |

**What is worth taking for the engine's own protocol.** AG-UI has thought hardest about the part the other two say least on: the events inside a run and the rules for reading them.

| From AG-UI | For Tureen |
| --- | --- |
| A schema for structure and prose for behaviour, with each rule naming the role it binds. | A form for the specification that [EP1](#ep1-one-vocabulary) calls the first piece of work. "Which fields exist" and "what order they may come in" are different documents. |
| A corpus of recorded streams, each with the outcome required of a reader. | The outside judge [MCP: SDK or own code](mcp-sdk-or-own-code.md#mc5-knowing-our-own-code-is-right) wishes for, made at home: the same files test the timeline, `--json` and a late joiner. Their README is frank that such a corpus tests both the rules and the client's own choices, and says which is which. |
| Start, content and end around each message and each tool call, with a tool's result as an event of its own. | The same pairing as Tau's and Codex's in [EP1](#ep1-one-vocabulary). One difference to settle there: these deltas are increments to append, where the overview says each delta carries the whole message so far. |
| Unknown is stripped with a warning; a known field with a bad value is fatal. | Sharper than "skip what you don't know" in [EP4](#ep4-stored-and-sent): it separates a newer peer from a broken one. With it comes a rule for writers: nothing the protocol already has a place for may travel only in an addition, since an older reader will drop it. |
| A reader in fixed stages, the same on every path "including reconnection and replay". | A late joiner reading the stored log and a window reading live must pass through the same checks. Worth stating for Tureen's own readers. |
| Translating for an older peer "reshapes, it does not invent"; a translation that loses content must warn; shapes no longer in the protocol are kept in a register with what replaces them and the date the translation expires. | Stored runs outlive versions of the app. This is a discipline for reading old logs, and an alternative to migrating them ([RA3](re-architecture-scope.md#ra3-what-happens-to-stored-messages)). |
| Arrival order is the order; timestamps are information only. Ids are opaque. An absent field is absent, never `null`. | Three small rules that are cheap on day one and costly to add later. A2A 1.1 reaches the first of them by its own route. |
| Tool arguments travel as text and are not checked on the way; a reader "MUST NOT act on the arguments before `TOOL_CALL_END`"; closing a call establishes "completeness, not validity". | Models do write broken arguments. The policy check and the approval card belong after the call closes, and a call whose arguments don't parse is a result to give the model, not a broken stream. |
| A tool's result may say it failed (1.1), and is text or a list of parts: text, image, audio, video, document. | Tureen's tools return images and documents. The same part shapes in a request and in a result mean one stored form. |
| Metadata: an open object on nearly everything, merged key by key as an item streams, last write wins, no recursion; a tool call keeps its own. | A place for what differs by provider (finish reason, latency, model name) without a field for each. |
| A subagent that fails does not fail the run; one that is waiting is closed as "suspended" and may continue under the same id in a later run. Several may stream at once, and each item must stay with the owner that opened it. | Rules for Conductor's side-by-side models: one model erroring is a result for the judge, not the end of the run. |
| Escape hatches with fences: prefixed names, and never a substitute for a standard event. | goose needed some sixty private methods over ACP. A named, fenced place for Tureen's own kinds (a decision, a comparison) keeps them from becoming a second protocol. |
| Every way a run can end is named in version 1. An ending added later reaches an older reader as success, because a stripped outcome reads as none. | Name Tureen's endings before `--json` is public: finished, failed, stopped, limit reached, refused by policy, waiting. The overview's `limit_reached` is an event today and not an ending. |
| Cancelled is neither success nor failure; truncated is neither of those nor cancelled; a reader never invents an ending it did not receive. | The rule for a window whose daemon has died, and for a log whose last run has no closing event after a crash ([PM7](process-model.md)). |
| A run closes everything it opened before it finishes; an error ends whatever was open. | A rule the timeline can lean on: no card is left spinning by a finished run. |
| An approval as a record: id, reason, message, the tool call it concerns, a schema for the answer, an expiry. Answered or abandoned; a refusal is inside the answer, and abandoning is a different thing from refusing. | Richer than the overview's approval in three ways worth weighing: the expiry (a card nobody answers), the difference between "no" and walking away, and the answer's shape declared by the asker, so that one mechanism serves approvals and questions. |
| Approve with edits: the answer may carry replacement arguments, whole and never merged, and offering the field is what tells the frontend it may show an editor. | Not in the plans. Useful for a command the user wants to correct before it runs. |
| One tool-call id across the proposal, the decision and the result, so the three read as one record. | The audit trail [Policy](../architecture.md#policy) wants, for nothing. |
| State needed to resume is sent before the interruption, so that restoring a suspended run and replaying it from its record "produce identical observable behavior". | A test for the engine: a run waiting for approval must survive a restart of the daemon. |
| Token usage in one accounting: input and output are totals, cached and reasoning tokens are parts of them, cache reads and writes are separate, "an absent count means the provider did not report it; a zero means it reported zero", one entry per provider and model. | Tureen has more providers than most, and each counts differently. This is a ready rule for the cost figures in a run's closing event, and for sub-runs: a subagent's calls count in its run, a separately started run reports its own. |
| `subagentRunId` on events, with started, finished and error around them. | Conductor's "ask three models and have a fourth judge" is three streams at once. This says how one log carries them. |
| Activity: structured progress as a snapshot and JSON Patches, kept in the order of the conversation and never sent back to the model. | A shape for Conductor's plan and its step list as they change. |
| Encrypted reasoning the application stores and returns without reading; a file source for bytes already uploaded to a provider, which nobody else may fetch. | Both bear on [what happens to stored messages](re-architecture-scope.md#ra3-what-happens-to-stored-messages): the stored form needs a place for provider material that is opaque to Tureen. |
| The version inside the exchange, from both sides, so a recording explains itself. | Better for a stored log than A2A's header on each request: the first event of a stored run says which version wrote it. |
| The request echoed on the run's first event. | The [request record](#ep3-request-records) as the first entry of the run log. |
| A stored stream is append-only and may be compacted into snapshots; `parentRunId` makes branches. | A model for regenerating and branching a session, and for trimming old logs. |
| A transport contract of four points, and an in-process pipe counted as a transport. | The test for [EP5](#ep5-the-in-process-form) and [EP6](#ep6-framing): the in-process form and the socket form are two bindings of one protocol if both meet the same short contract. |
| Tools the frontend offers and executes. | A possibility the plans don't have: a window offering "show this file" or "ask the user to pick a folder" as tools only it can run. Noted, not proposed. |

**What this did to the provisional answer.** (Written before the decision, and the source of it.) It said to use ACP's names inside a run and A2A's for a run seen from outside. For the events inside a run, AG-UI is the more complete source: ACP has update notices, AG-UI has the full set with ordering rules, a schema and a test corpus. A suggestion, for [EP1](#ep1-one-vocabulary): AG-UI's vocabulary for what a run emits (messages, tool calls, reasoning, steps, subagents, usage, endings); ACP's for the permitted answers to a permission request, which AG-UI leaves to a schema; A2A's for a run seen from outside and for numbering. What Tureen adds is what none of the three has together: a stored, numbered log that several frontends read and rejoin, and an approval answered while the run waits.

That last point is a real difference of design and was decided on purpose: the stream ends to ask, as AG-UI has it, and the run stays open, as A2A has it. AG-UI ends the run to ask; ACP, Codex and the overview keep the run open and send a request. Ending the run makes the waiting state a stored fact and survives a restart without effort. Keeping it open is simpler for a tool call in the middle of several, and is what the overview's blocking worker thread does. The two can meet: the engine may keep the worker waiting while the log records an interruption that a restart can resume from.

**AG-UI as a way out: an agent as a provider.** A person who has built an agent on LangGraph, Pydantic AI or another bridged framework could give Tureen its address, and Tureen would be its application: send the history, draw the stream, show interrupts as approval cards. This is nearer to adding a provider type than to adding a tool source, since the request and the stream are the shape Tureen's providers already have and its libsoup transport already speaks. It differs from an A2A delegate, where Tureen sees nothing until the end, and from an ACP agent, which Tureen starts as a process. Trust is as for an [MCP server](../mcp-client.md#trust): everything in the stream is untrusted text, and the specification says as much ("model output is untrusted input"). The agent's own tools run on its side, outside Tureen's policy; only frontend tools and interrupts pass through Tureen. How Tureen would learn what such an agent can do is left open by the protocol: capabilities have a shape, and "retrieval is deliberately left to the implementation".

**AG-UI as a way in: Tureen as an AG-UI agent.** A web or mobile application would show Tureen's runs to its user, on the HTTP listener beside the [MCP server](../mcp-server.md#http) and under its rules. It fits less well than it looks. The caller is supposed to hold the conversation and send it whole, and the agent "MUST treat it as the complete history"; Tureen keeps sessions itself. And who the caller would be on a GNOME desktop is not obvious: the frontends in view are web ones. Of the six ways in and out now on the table, this is the one with the weakest case.

**Cost of either.** Small on the wire: one POST and a stream of JSON events over transports Tureen has. The Python package would bring pydantic, as ACP's library and the MCP types would ([MC2](mcp-sdk-or-own-code.md)); the schema can also be read without it. Against: one company appears to carry it; the specification is ten weeks old; and the concept pages lag the specification in places. In its favour as something to build against: 1.1 so far is two optional fields, 0.x and 1.0 peers work together in both directions, and what was retired is listed with expiry dates a year out. Two examples met while reading: the events page still calls the interrupt fields a draft and promises to remove the thinking events "in version 1.0.0", and the interrupts page makes the agent reject a request that leaves an interrupt unanswered, where the specification makes that the application's duty and lets the agent ask again. The specification says which wins.

**A bridge between two of the three.** The repository has an experimental TypeScript package that puts an A2A agent behind an AG-UI stream, turning task updates and artifact chunks into AG-UI events. It was not read beyond its README. It supports the reading that the two are layers and not rivals, and it is the conversion Tureen's engine would do if it delegated to an A2A agent and showed the result in a tab.

**Not known.** What `connect()` does in CopilotKit, which is where attaching to a running agent actually lives. Whether a mechanism behind `transport.resumable` is planned. How the listed adopters use it. Whether anything a Tureen user is likely to run speaks it. How faithful the framework bridges are, none of which was read.

## Evidence

| Have | From |
| --- | --- |
| ACP versions 1 and 2 read against the engine's needs. | [Engine protocol](../architecture.md#engine-protocol) |
| ACP's Python library needs asyncio for every connection and pydantic for its models; ACP's schema is published as JSON that `jsonschema` accepts; the proxy-chain, MCP-over-ACP and session-status proposals read. | E4, [EP8](#ep8-acps-two-roles) |
| A2A's specification and proto, at 1.0 and on the 1.1 development branch, read against the same needs. | [EP10](#ep10-a2a-the-agent2agent-protocol) |
| AG-UI's 1.0 specification, schema and Python package read against the same needs. | [EP11](#ep11-ag-ui-the-agentuser-interaction-protocol) |
| Codex's app-server protocol, goose's ACP server and OpenHands' session frames read. | [Reference projects](../references.md#where-to-look) |
| Rules for following a run: stored then sent, rejoin by number. | [Runs and events](../architecture.md#runs-and-events) |

| Missing | Id |
| --- | --- |
| The points of the specification still marked proposed. | [Engine protocol: specification](../engine-protocol.md#still-open) |
| The full shapes of Tureen's own calls. | With [Re-architecture scope](re-architecture-scope.md) |
| A check of the walk-throughs against the code of each interaction type, when it is moved. | Shared with [Re-architecture scope](re-architecture-scope.md#ra2-what-moved-onto-the-engine-means) |
| The release of A2A 1.1, and whether it differs from the branch read. Looked at on 2026-11-27: not released, the branch unchanged. To look again on release. | E8 |
| How attaching to a running AG-UI agent is done outside the protocol, and who speaks it. | E9 |

## Still open

Nothing here reopens the decision.

Answered on 2026-11-27, and no longer open: how a frontend is told from a command the agent started (C38, by descent); Tureen's own figures travel in `metadata` under Tureen's key on the closing event, with no `CUSTOM` event (C47); the names and parameters marked proposed in the specification stand as written; `--json` prints the run's id as one line on standard error; the window reads nothing from the database itself (C44); "stretch" (C46); the vendored schema (C49).

1. The call that pages a session from the end. The socket's cost was measured with a toy server ([D16](../experiments/d16/results.md)) and is small; it is confirmed with the daemon skeleton.
1. ~~Whether the 200 ms target is for the data or for the first frame drawn.~~ Decided on 2026-11-28: the data; the first frame has its own.
2. The full shapes of Tureen's own calls. **Written on 2026-11-28 as a draft,** in [the specification](../engine-protocol.md#the-calls-written-out), with five questions it did not settle. To be reviewed.
3. A2A 1.1, when it is released (E8).

Answered on 2026-11-27, with the specification's other questions: pausing is a call of Tureen's own (C51); bytes are fetched by artifact id (C52); A2A's own stream is built from the first version (C53); a reached limit is an interrupt (C47); `--json` prints bare events only (C50). All are in [its table](../engine-protocol.md#open-questions).

## Next steps

1. Done on 2026-11-27: the specification's first draft, [Engine protocol: specification](../engine-protocol.md), written against the checkouts of AG-UI and A2A, with its examples checked against AG-UI's schema and A2A's proto.
2. Done in it: nine walks by hand (each interaction type, an approval, a late joiner, a restart, two frontends answering). All held; three need a choice of Tureen's own, now open questions.
3. Done on 2026-11-27: the specification's fourteen open questions gone through. Left: the lines marked **proposed** on this page and in it.
4. Look again when A2A 1.1 is released, and when ACP version 2 is final.
5. B6 is answered yes for driving outside agents; when it is built is not set. Decide the rest of B6, and B7, B16 and B17, whenever wanted.

## Related

- [Process model](process-model.md): where the two ends of the protocol run.
- [Re-architecture scope](re-architecture-scope.md): the work of moving tabs onto the interface.
- [MCP: SDK or own code](mcp-sdk-or-own-code.md): EP6, and pydantic arriving with ACP's library as it does with the MCP types.
- [Agent engine: build or reuse](agent-engine-build-or-reuse.md): outside agents over ACP.
- [MCP server](../mcp-server.md#what-is-offered): the agent as an MCP tool, which A2A may do better.
- [MCP client](../mcp-client.md#trust): the trust rules an AG-UI agent or an A2A agent would come under.
- Plans to revise in the same pass: [Conductor](../conductor.md), [Command line](../tureen-cli.md), [MCP server](../mcp-server.md), [GNOME](../gnome-desktop-integration.md).
