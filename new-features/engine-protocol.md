# Engine protocol: specification

**Draft 2, 2026-11-27.** This is the written form of the protocol decided in [Decisions: Engine interface and protocol](decisions/engine-interface-and-protocol.md). It says what the daemon and its clients send each other. Nothing here is built. The first draft's open questions were gone through the same day; the answers are in [Open questions](#open-questions) and worked into the text. Two amendments followed from the [storage schema](storage-schema.md), also that day: nothing in the event log is bytes, and a message sent to a working run is logged as a `user` text message. Lines still marked **proposed** have not been discussed.

Jump to: [Sources](#sources) · [The picture](#the-picture) · [Transport](#transport) · [The outside view](#the-outside-view-a-run-as-an-a2a-task) · [Sending](#sending-start-steer-answer) · [The inside view](#the-inside-view-ag-ui-events) · [Approvals and questions](#approvals-and-questions) · [Tureen's own calls](#tureens-own-calls) · [Walk-throughs](#walk-throughs) · [Divergence register](#divergence-register) · [Checking](#checking) · [Open questions](#open-questions)

## How to read this page

The principle is to use existing protocols as written and to add only where none of them reaches. So most of this page is not new design. It says which part of which protocol is used where, and gives the few things Tureen adds.

Every rule is marked with where it comes from:

| Mark | Meaning |
| --- | --- |
| **AG-UI** | From AG-UI 1.0, unchanged. Its specification is the authority, not this page. |
| **A2A** | From A2A 1.0, unchanged. **A2A 1.1** where it is from the unreleased 1.1. |
| **ACP**, **MCP**, **JSON-RPC** | From that protocol, or following its convention. |
| **Tureen** | Tureen's own. Each is also in the [divergence register](#divergence-register) if it departs from a source. |
| **Proposed** | A choice made while writing this draft, to be accepted or corrected. Most of what is marked Tureen is also proposed; the mark is repeated where the choice was a close one. |

Where this page and a source disagree about the source's own material, the source is right and this page has a fault.

## Sources

| Source | Read at | What is taken |
| --- | --- | --- |
| AG-UI | `~/repos/ag-ui`, commit `ed94ca4a` (2026-11-23). `spec/1.0/schema.json` for structure, `docs/spec/1.0/` for behaviour. | Every event inside a run; interrupts and resume entries; messages, content parts and tools as they appear in events; token usage; the rules for writing and reading a stream. |
| A2A 1.0 | `~/repos/a2a`, tag `v1.0.1`. `specification/a2a.proto` is normative. | The task, its states, messages, parts and artifacts; the operations; the error codes. |
| A2A 1.1 | The same checkout, branch `dev-1.1`, commit `9e2d7554` (2026-11-27). **Unreleased.** | `generation`; continuing a subscription after one; waiting on one; the guard against a stale answer; the timeline. |
| ACP | Version 1, read on the web for the overview. The option's fields were checked for this draft against a program that speaks it (goose's desktop client, `~/repos/goose`), not against ACP's own schema. | The four kinds of permission option, and an option's three fields. |
| MCP | The SDK reading for [MCP: SDK or own code](decisions/mcp-sdk-or-own-code.md). | Conventions only: `initialize`, method names, paging, change notices, cancelling a request. |
| JSON-RPC 2.0 | | Requests, responses, notifications, errors. |
| Tureen | `src/` at 0.21.0. | What each interaction type takes and gives today. |

AG-UI's concept pages lag its specification, and A2A's topic pages lag its proto. Where they disagree, the specification and the proto are followed.

## The picture

A **run** is one piece of work. It is seen in two ways, and each way is a whole existing protocol.

| | The outside view | The inside view |
| --- | --- | --- |
| What it is | An A2A **task** | A stream of AG-UI **events** |
| What it shows | That the run exists, its state, what was said to it, its results | Everything as it happens: text as it is written, each tool call, reasoning, each model in a comparison, token counts |
| Who needs it | A list of runs, a notification, the MCP bridge, another program later | The timeline, `--json`, storage |
| Numbered by | `generation` (A2A 1.1) | `sequence` (Tureen) |

Everything a client **sends** is A2A. Everything about the **inside** of a run comes back as AG-UI.

The units:

| Tureen | A2A | AG-UI | Lives |
| --- | --- | --- | --- |
| Session | context, `contextId` | thread, `threadId` | As long as the user keeps it. The two ids are the same string. |
| Run | task, `id` | — | From the request to a terminal state. |
| Stretch | — | run, `runId` | From `RUN_STARTED` to `RUN_FINISHED` or `RUN_ERROR`. A run is one or more stretches: a new one begins each time the run is answered after waiting. |

All ids are opaque strings (**AG-UI**, **A2A**). Tureen's are UUIDs today (`uuid4` throughout `src/`), and a reader must not rely on that.

## Transport

### Socket and framing

- A Unix socket, found as the [process model](decisions/process-model.md#pm4-attach-if-present-embed-if-not-present-how) says. **Tureen.**
- JSON-RPC 2.0. Each message is one JSON object on one line, in UTF-8, ended by a newline. No line holds more than one message or part of one. **JSON-RPC**, framed as **MCP** and ACP do over standard input and output.
- Both sides send requests and notifications. In this draft the daemon sends only notifications; nothing it sends needs an answer, because an approval is asked by ending a stretch, not by a request ([Approvals](#approvals-and-questions)).
- The in-process form is the same messages passed as plain data, with no socket. It must behave identically, and a test mode writes each message to JSON and reads it back to prove it.

### Opening a connection

The first request on a connection is `initialize`. **MCP**'s convention; the content is what A2A and AG-UI require a binding to carry.

```json a2a
{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
  "protocolVersion": "1",
  "clientInfo": {"name": "tureen-window", "version": "0.22.0", "kind": "window"},
  "serviceParameters": {"A2A-Version": "1.1", "A2A-Extensions": "https://github.com/jackrabbithanna/tureen/protocol/engine/v1"},
  "agUiProtocolVersion": "1.0"
}}
```

| Field | From | Meaning |
| --- | --- | --- |
| `protocolVersion` | **Tureen** | The version of this binding. Whole numbers; a client and a daemon that differ follow the [upgrade rule](decisions/process-model.md#pm7-the-daemons-life). |
| `clientInfo` | **MCP** for the name and version; **Tureen** for `kind` | Who is connecting. `kind` is one of `window`, `command`, `mcp`, `notification`, `search`. It is **stated, never trusted** (decided on 2026-11-27): it is used for logs, for showing who is attached, and to choose the policy profile a request starts from. It grants nothing, since anything that can reach the socket could say `window`. **Corrected on 2026-12-02:** as built it grants two things, as a guard against a script's accident and not as a boundary: `window` may make the [Window class](#who-may-call-what)'s calls, and `command` (the `cli` profile) may send the request fields `canAnswer`, `yes` and `keep`, and its `tool` runs' first call is typed ([as built in step 3](#as-built-in-step-3-2026-12-02-the-command-line)). **Corrected on 2026-12-04 (WP-131):** `mcp` is refused here; the daemon gives it to a connection through the door ([Who may connect](#as-built-on-2026-12-04-wp-131)). |
| `serviceParameters` | **A2A** | A2A's service parameters, which its HTTP binding sends as headers on every request. Here they are stated once for the connection. `A2A-Version` is `Major.Minor`. |
| `agUiProtocolVersion` | **AG-UI** | The client's AG-UI version, mirrored here as AG-UI allows a transport to do. The declaration inside the stream, `protocolVersion` on `RUN_STARTED`, stays the authority. |

The result carries the daemon's versions and its **Agent Card** (**A2A**), which A2A requires every server to make available and which has no well-known address on a socket. The card is the smallest A2A allows: `name`, `description`, `version`, `supportedInterfaces` (this binding, by its URI), `capabilities` (`streaming` true, since `SubscribeToTask` is built; this extension, marked required), `defaultInputModes`, `defaultOutputModes`, and one skill for each kind of run.

A different major version of AG-UI or A2A is refused here, before anything else (**AG-UI**, **A2A**: `VersionNotSupportedError`). A newer minor version is served.

Two URIs are needed, and are under the GitHub repository (decided on 2026-11-27). They are identifiers, compared as strings, and lead to no page today.

| Written below as | Value | Names |
| --- | --- | --- |
| `EXT` | `https://github.com/jackrabbithanna/tureen/protocol/engine/v1` | Tureen's extension: the key under which Tureen's own data sits in A2A `metadata`. |
| `BINDING` | `https://github.com/jackrabbithanna/tureen/protocol/binding/unix-jsonrpc/v1` | This binding, which A2A requires a custom binding to name. The exact path is **proposed**. |
| `TUREEN` | `io.github.jackrabbithanna.Tureen` | Tureen's key in AG-UI `metadata` and `forwardedProps`: the app id. |

### Streams

Two calls return a stream: A2A's `SubscribeToTask` and Tureen's `events/subscribe`. JSON-RPC has one response for one request, so on this binding (**Tureen**, after **MCP**'s progress notices):

- The request stays unanswered while the stream is open.
- Each item arrives as a notification that names the request by its id.
- The response arrives when the stream ends. A stream that ended has a response; a connection that dies has none. That is the difference AG-UI requires a transport to make between a closed run and a truncated one.
- A client ends a stream by cancelling the request: `notifications/cancelled` with `requestId` (**MCP**).

A reader that falls behind is disconnected and joins again by number. The daemon never waits for a reader.

### Errors

JSON-RPC's own codes, and A2A's, unchanged (**A2A**):

| Code | Name |
| --- | --- |
| -32001 | `TaskNotFoundError` |
| -32002 | `TaskNotCancelableError` |
| -32003 | `PushNotificationNotSupportedError` |
| -32004 | `UnsupportedOperationError` |
| -32005 | `ContentTypeNotSupportedError` |
| -32006 | `InvalidAgentResponseError` |
| -32007 | `ExtendedAgentCardNotConfiguredError` |
| -32008 | `ExtensionSupportRequiredError` |
| -32009 | `VersionNotSupportedError` |
| -32010 | `TaskGenerationMismatchError` (**A2A 1.1**) |

Codes for Tureen's own calls are outside the range JSON-RPC and A2A reserve, and are listed when those calls are specified. One is proposed already: `-32050`, `ClientNotPermittedError`, for a call refused to a marked connection ([Who may connect](#who-may-connect)).

### Who may connect

**Decided on 2026-12-04,** for [step 5](development/step-5.md#wp-131-the-door): the handshake stops taking `kind: 'mcp'`. A connection is MCP because of the door it came through, and then speaks MCP only. What stands behind `window` and `command` is unchanged: the socket's mode, the user id and the mark; a program under the user's login that says it is a window is trusted.

The socket is in a folder only the user can enter, and is mode 600. The protocol defines no credential: AG-UI leaves authentication to the binding and names "ambient process identity" as one answer, and that is this binding's answer. It is not enough to tell a frontend from a command the agent started, and `clientInfo.kind` does not do it either, being only a claim.

Decided on 2026-11-27 ([C38](decisions/process-model.md#c38-telling-a-frontend-from-a-command-the-agent-started)), and measured the same day ([D14](experiments/d14/results.md)): **the daemon marks a connection itself.** When a client connects, the daemon asks the kernel which process it is, and checks whether that process descends from the daemon: from a tool call, or from an outside MCP server it started. The daemon adopts its orphans, so a double fork does not shed descent. A connection so marked is **read-only** for its whole life, whatever its `initialize` said:

| A marked client may | It may not |
| --- | --- |
| Call `initialize`, `GetTask`, `ListTasks`, `events/subscribe`, `SubscribeToTask`, `artifacts/read`, and the reading calls of Tureen's own. | Call `SendMessage` in any of its three uses (start, steer, answer), `CancelTask`, `runs/pause`, `runs/stopSubagent`, `artifacts/write`, or any call that writes a setting, a rule, the allowed models or a session. |

A refused call gets a JSON-RPC error of Tureen's own, **proposed** as `-32050`, `ClientNotPermittedError`, saying that the connection comes from something the daemon started. It can't say which run: adoption hides that. It is told to nobody else and changes nothing. As built, the refusal's `data` is `{"reason": "marked"}` (`names.MARKED`, WP-89), so a client can tell it from the Window class's refusal, and it covers every call not of the Read class, `daemon/exit` included.

This is a guard against the obvious and the accidental, not a boundary. A command that runs uncontained has the user's rights and has other ways to the same ends; where commands are contained they cannot reach the socket at all. D14 also found the mark does nothing in the Flatpak for a host command, which the daemon sees exactly as it sees a window. So from the Flatpak host commands are always contained (decided on 2026-11-27).

#### As built on 2026-12-04 (WP-131)

What stands behind each kind of client, and what does not:

| Client | How it arrives | What stands behind it | What does not |
| --- | --- | --- | --- |
| A window (`window`; `notification` and `search` start from the same profile) | The engine's handshake, saying `window` | The socket's owner-only folder and mode, the peer's user id, and the mark. | That it is Tureen's own program: a program under the user's login that says `window` is trusted, as it is with the user's files (decision 5; not checked, decided against). |
| A command (`command`) | The engine's handshake, saying `command` | The same. A command Tureen's agent started is marked and may only read. | The same: any program may say `command`. |
| An MCP client (`mcp`) | Only through `tureen mcp`'s opening line (the bridge, WP-130), or later HTTP (WP-139) | The daemon gives the connection kind and profile `mcp` itself (`EngineService.bridge`, `names.MCP`). | Nothing it says: it cannot choose its kind, and it has no engine call. |

- **The handshake refuses `kind: 'mcp'`** with -32602 and words that say an MCP client comes through `tureen mcp` (`calls._client`). `names.CLIENT_KINDS` has no `mcp`. In process, the profile `mcp` is still a way to an `mcp` caller (`engine.send(params, 'mcp')`, `names.IN_PROCESS_KINDS`): what the tests use, and what WP-132's server will use.
- **A bridged connection has no engine call.** Its lines go to the service's MCP side, made for the connection's caller (`Service.mcp(caller, send)`, forwarded by `daemon.Counted`): until WP-132 that is `server.refusing`, which answers every request, every engine method among them (`sessions/list`, `settings/set`, `SendMessage` starting or answering, `daemon/exit`), with -32601 `MCP_UNAVAILABLE`. It is told no notice and is no holder, so it cannot answer a run.
- **A marked bridge** (one whose `tureen mcp` Tureen's agent, or something it ran, launched) is refused `tools/call` with -32050 (`ClientNotPermittedError`, in JSON-RPC's range for a server's own errors), `data.reason` `marked` and the words `MCP_MARKED`: the connection comes from a process Tureen started, and may list Tureen's tools but not call them. Not translated: the client's model reads it. Listing and `initialize` are WP-132's. In the Flatpak a host process is not seen as marked (D14): a bridge started on the host by the Flatpak's agent is not marked; host commands are contained there, which is what keeps them off the socket.
- **The daemon's life:** a bridged connection counts as a client from its opening line, not from its first request, until it closes (`daemon.Counted.bridge`, WP-130), unless marked.
- **A session's own settings** (decision 8): `sessions/update`'s `settings` and `settingsChange`, and `roles/set`, `roles/clear` and `allowedModels/set` with a `contextId`, are taken from a `window` for any session and from a `command` only for a session of origin `cli`; any other kind is refused. The refusal is -32050 with `data.reason` `notCommands` (`names.NOT_COMMANDS`, `sessions.settings_refusal`), looked at in the write's own turn on the writer, and nothing of the request is made; a command says it in its words (`cli.service.not_commands_words`). In process there is no caller and the engine is the window's. A starting message's `sessionSettings` is not narrowed: it makes a session its sender owns. Not narrowed either: a run's own change of its session's roles, when a person answering its role question chose "for this session" (`RunContext.change_session`), which is governed by who may answer (WP-108); a rename, a pin and the move to the history.

### As built on 2026-11-30 (WP-50)

The transport is `src/engine/`: `wire.py` (framing), `peer.py` (who is at the other end), `server.py` (the listener and the table of methods), `calls.py` (the engine's calls, `initialize`, the Agent Card), `connection.py` (the client half). What the building settled, where the text above was silent:

| Matter | As built |
| --- | --- |
| Lines | The daemon reads lines of up to 16 MiB and writes up to 256 MiB, which is what a client reads. U+0085, U+2028 and U+2029 are escaped as well as the newline. A line that is not JSON gets -32700, a batch or a non-object -32600, both with a null id, and the connection goes on; a line over the limit is answered and the connection closed. An id is a string or a whole number. |
| Before `initialize` | Any request gets -32600 and the connection goes on; a second `initialize` gets -32600. A connection that has not sent it in 10 s is closed. |
| Versions | Checked before anything else in `initialize`. Another `protocolVersion`, another major or an unreadable `A2A-Version` or `agUiProtocolVersion`: -32009, with the daemon's versions in `data`. A missing `A2A-Version` is 0.3, as A2A says, and refused. A client that does not list `EXT` in `A2A-Extensions` gets -32008. |
| `clientInfo.kind` | Chooses the profile: `window`, `notification` and `search` start from `tab`, `command` from `cli`, `mcp` from `mcp`. Another kind is -32602. **Noted on 2026-12-06:** nothing connects as `search`. The search provider reads the database itself and never calls the daemon; the kind stays accepted and unused. |
| `SendMessage` | Its result is A2A's `SendMessageResponse`, `{"task": …}`; the in-process call returns the task itself. That is the one difference between the two forms. |
| A stream's end | The response is `{"reason": …}`. `finished`, `unsubscribed` (after a cancel, which is answered) and `deleted` are a clean end. `stopped`, `error` and `unclosed` are an interruption, which the client half reports apart from both an end and a truncation. |
| Falling behind | Each connection has 8 MiB of outgoing lines. A reader for whom room does not come in 10 s, or whose socket takes nothing for 10 s, is closed with no response; so is one the engine drops at 2000 waiting items, and one for whom an item cannot be written. It joins again by number. |
| Limits | 128 connections, 32 calls in flight and 256 open streams on each. |
| Marking | Unreadable means marked: a `/proc` entry that cannot be read, a pidfd that cannot be had or no longer names the peer, or two walks that disagree. A peer of another user is closed. The subreaper is set by the daemon (WP-51), not by the server. |
| The table | Each method states `read`, `write` or `window` (refused to a marked connection and to a kind other than `window`; none uses it yet), or it cannot be made. Later calls are added to the table and touch no transport code. |
| Not built | `artifacts/read`, `artifacts/write`, `GetTask` with `currentGeneration`: the engine has none of them. `events/read` has no page size, and a run in `sessions/read` comes whole: an answer over 256 MiB is an internal error. A2A 1.1's shape for an error's `data` (the engine's is `{path}`). `SubscribeToTask` on a finished task sends the task and ends, where A2A says `UnsupportedOperationError`. |

### As built on 2026-11-30 (WP-52): the client

`src/engine/client.py`: `EngineClient` has the engine's fifteen calls with the same arguments, results and refusals, over a connection; `client.attached()` gets one through `attach()`. What it added to the binding:

| Matter | As built |
| --- | --- |
| A stream is open | Once a stream's request is taken the daemon sends `notifications/stream/opened` with `{"requestId": …, "replayed": n}`: `n` items come first from the log, ahead of any live item. A refusal comes as the response instead. So a client's `subscribe` refuses as the engine's does, from the call. |
| A reader's bound | A client holds at most 2000 live items for a subscription and then closes it `slow` and cancels its stream; the replay is not counted, as in the engine. |
| `lost` | A reason only a client gives: the connection went. Every subscription and listener closes `lost`, a waiting call raises `ConnectionClosed`, and a follower shows the run as truncated. There is no reconnection: `on_lost` is the seam (WP-56, WP-57). |
| Deadlines | `CancelTask` 60 s, `sessions/delete` 35 s, every other call and the opening of a stream 30 s. Past it the call raises `CallTimedOut`; the daemon may still have done it, and the late answer is dropped. |
| What a client lacks | Starting and stopping the engine, `idle`, the kinds, the stores, `round_trip`: listed in `client.NOT_MIRRORED`, and a test fails when `Engine` gains a member that is neither mirrored nor listed. |
| The proof | The engine's tests, the reader's and the six kinds' run tests each run twice, in process and through the client over a socket (`tests/engine_modes.py`). Seven engine tests do not apply over the socket and are listed in `test_engine.EXCLUDED` with why. |

## The outside view: a run as an A2A task

### Operations

The method names are A2A's, as its JSON-RPC binding spells them. Parameters and results are A2A's messages in ProtoJSON: field names in lowerCamelCase, enum values as their proto names, and 64-bit numbers as strings. **A2A** throughout.

| Method | Use | Notes |
| --- | --- | --- |
| `SendMessage` | Start a run; send to a working run; answer a waiting one. | [Sending](#sending-start-steer-answer). |
| `GetTask` | Fetch a run. | With `currentGeneration` (**A2A 1.1**), the call waits until the run has moved past that number. |
| `ListTasks` | List runs, by `contextId` and `status`, in pages. | Newest first by `createdAt` (**A2A 1.1**). |
| `CancelTask` | Stop a run. | Stop takes effect at once: the provider call is cancelled through `Gio.Cancellable`. |
| `SubscribeToTask` | Follow a run from outside. | A stream of A2A's own updates, [below](#a2as-own-stream). Built in the first version (decided on 2026-11-27). |
| `SendStreamingMessage` | — | Answers `UnsupportedOperationError`. Send, then subscribe. **Proposed.** |
| The four push-notification calls | — | Answer `PushNotificationNotSupportedError`. |
| `GetExtendedAgentCard` | — | Answers `ExtendedAgentCardNotConfiguredError`. The card comes with `initialize`. |

### A2A's own stream

`SubscribeToTask` is built from the first version, though no frontend of Tureen's reads it: the outside view is then whole, and the A2A side is exercised by tests while changing it is cheap. **A2A**, except the framing.

- Each item is A2A's `StreamResponse`, unchanged: exactly one of `task`, `statusUpdate`, `artifactUpdate`, `message`, `messageUpdate`. It arrives as `notifications/task/update` with `requestId` and `update` (the framing is **Tureen**, **proposed**; see [Streams](#streams)).
- With no `lastSeenGeneration`, the first item is the whole `task`. With one (**A2A 1.1**), the stream continues after that number or opens with the whole task, and the reader tells which from the first item. The daemon keeps what it needs to continue.
- Each update carries the `generation` after it.
- A waiting state does not end the stream (**A2A 1.1**). A terminal state does.
- A2A's stream error (`error`) is never an item here: a refusal goes to its caller alone, as a JSON-RPC error.

What is in this stream is deliberately little: states, the messages sent to the run, and results. Text as it is written, tool calls and reasoning are on the inside view.

### States

A run's state is `status.state`, one of A2A's, spelled as on the wire. **A2A.**

| State | When |
| --- | --- |
| `TASK_STATE_SUBMITTED` | Accepted, not yet started: waiting for a model that is busy, or for a worker. |
| `TASK_STATE_WORKING` | A stretch is open. |
| `TASK_STATE_AUTH_REQUIRED` | Waiting for an **approval**. A2A gives "human approval before a destructive action" as a use of this state. |
| `TASK_STATE_INPUT_REQUIRED` | Waiting for an **answer**: a question to the user, a limit the user may raise, a tool call the user answers by hand, a paused conversation. |
| `TASK_STATE_COMPLETED` | Finished. |
| `TASK_STATE_FAILED` | A request failed and the run could not go on. |
| `TASK_STATE_CANCELED` | Stopped by the user. |
| `TASK_STATE_REJECTED` | Refused before it began: a model that is not allowed, a policy that forbids the request. |

The last four are terminal. A terminal run takes no further message (`UnsupportedOperationError`) and is never restarted; a follow-up is a new run in the same session, which may name the old one in `referenceTaskIds`. The two waiting states are not terminal, and the daemon may leave one without a message, for example when an approval expires. **A2A; the last sentence A2A 1.1.**

`status.message` says, for a person, why the run is waiting (**A2A** requires this for `TASK_STATE_AUTH_REQUIRED`). The record a frontend acts on is the AG-UI interrupt, on the inside view.

### Numbering: `generation`

**A2A 1.1**, as written.

- Every task has a `generation`. It starts at 1 and rises by exactly 1 on every change A2A can see: a change of state, a message from a client, an artifact added or updated. Each such change is one A2A event carrying the new number.
- It is a 64-bit number and so a string in JSON: `"generation": "7"`.
- A reader that sees a gap has missed something and fetches the task.
- It does **not** count AG-UI events. Those have their own number, [`sequence`](#numbering-sequence).

### Messages, parts and artifacts

**A2A**, unchanged.

- A `Message` has `messageId`, `role` (`ROLE_USER` or `ROLE_AGENT`), at least one part, and optionally `taskId`, `contextId`, `referenceTaskIds`, `metadata`.
- A `Part` is exactly one of `text`, `raw` (bytes, as base64), `url`, or `data` (any JSON), with `mediaType` and `filename` beside it.
- An `Artifact` is a result of the run: `artifactId`, `name`, `parts`. Tureen's handles (`text#1`, `image#3`) are the `name`; the `artifactId` is opaque.
- A2A 1.1 also lets a client send artifacts of its own with a message (`artifactUpdates`), if the agent's card allows it. Not used: the bytes would still ride in the request.

### Bytes

Decided on 2026-11-27: **an artifact's id and a call to fetch it.** Image and file bytes do not ride in the event stream, and none are kept in the event log: the daemon keeps them as files in its data folder ([Storage schema](storage-schema.md#artifacts)).

- Wherever an event or a part refers to stored bytes, it is a `url` of the form `tureen:artifact/<artifactId>`. **Tureen.**
- `artifacts/read` returns an artifact's bytes over the socket, as base64, in pieces for a large one (`offset`, `length`). **Tureen**; the parameters are **proposed**.
- A large attachment goes the same way in the other direction: `artifacts/write` stores it and returns an id, and the request that uses it names it by `url`. A small one may be sent `raw` in the request, to save a call; the daemon stores it as an artifact on arrival, and from then on it is a `url` like any other (amended on 2026-11-27: before, a small one stayed inline in the echoed request). Where "large" begins is **proposed** as 256 KiB.
- No file path is given to a client. A path means something different to a native command attached to the Flatpak's daemon, nothing to a contained command, and nothing across machines.
- On the outside view, `GetTask` returns an image artifact's part as the same `url`, not as `raw`. A plain A2A client must then know one call of Tureen's to get the bytes; that is the cost.

What a run puts in its artifacts: the final text of a chat turn or an agent run; a decision's answers as a `data` part; each generated image as a part with its media type. So a client of the outside view gets the results without reading a single event.

## Sending: start, steer, answer

All three are `SendMessage`. **A2A.**

### Starting a run

A message with no `taskId` starts a run. With a `contextId` it joins that session; without one a session is made. The daemon creates the task and returns it at once: `configuration.returnImmediately` is true in every request a Tureen client sends, since a client follows the run on the inside view.

What kind of run it is, and with which model, is Tureen's **request record**, in the request's `metadata` under `EXT`. That is where A2A's rules put an extension's data.

```json a2a
{"jsonrpc": "2.0", "id": 7, "method": "SendMessage", "params": {
  "message": {
    "messageId": "0c1f",
    "role": "ROLE_USER",
    "contextId": "5b2e",
    "parts": [
      {"text": "What is in this picture?"},
      {"raw": "iVBORw0KGgo=", "mediaType": "image/png", "filename": "photo.png"}
    ]
  },
  "configuration": {"returnImmediately": true},
  "metadata": {"https://github.com/jackrabbithanna/tureen/protocol/engine/v1": {
    "kind": "chat",
    "target": {"hostId": "a41d", "model": "qwen3.5:0.8b"},
    "thinking": true,
    "options": {"temperature": 0.2}
  }}
}}
```

The request record, **Tureen**. The fields are today's, from `ComposerInput`, `RequestSettings` and `WireOptions` in `src/records.py` and `src/chat_controller.py`, `DecisionSettings` and `ImageSettings`. The exact list for each kind is fixed when that kind is moved onto the engine.

| `kind` | Record | What the message's parts are |
| --- | --- | --- |
| `chat` | `target`; `system`; `thinking`; `options` (sampling); `format` (a JSON Schema, or `"json"`); `tools` (the user's own, for the tool playground); `knowledge` (collections to search) | The prompt, and images. |
| `comparison` | As `chat`, with `targets`: two to four | The prompt, and images. |
| `conversation` | `participants`: two, each as `chat`; `rounds` | The opening prompt. |
| `decision` | `target`; `questions`; `stateMode` | The text to decide on, and images. |
| `image` | `target`; `options` (aspect ratio, resolution, quality and so on) | The prompt, and reference images. |
| `agent` | Roles, allowed models, limits, tool set, working folder, environment. **As built in step 4:** `target`, `system`, `thinking`, `tools`, `preset`, `folder`, `environment` (the last two taken and not read); roles, allowed models and limits are the common fields | The task. |
| `recipe` | The recipe and its variables. **As built in step 4:** `recipeId`, `recipeName` or `document`, and `values` ([WP-114](#as-built-on-2026-12-04-wp-114-a-recipes-run)) | Nothing, or input the recipe asks for. **As built:** the files its file variables name; the text is the daemon's. **Step 9 (noted on 2026-12-13):** also `folder`, `allowedFolders` and, from a command, `runGrants`, for a recipe for the New Agent alone; `preset` is the daemon's to fill and refused from a client ([below](#as-built-in-step-9-2026-12-13)). |
| `tool` | One tool's name and arguments | Nothing. |

Rules:

- Tools in a record are AG-UI's `Tool`: `name`, `description`, `parameters` (a JSON Schema). **AG-UI.** Today's pasted definitions are in the OpenAI form and are converted on the way in.
- A file or image is a part. A small one may be sent `raw`; a large one is stored first and named by `url`. Either way the daemon echoes it as a `url` ([Bytes](#bytes)).
- A record the daemon can't accept is refused with `InvalidParamsError` and no task is made. A request that is well formed but not allowed makes a task in `TASK_STATE_REJECTED`, so that the refusal is on record.
- A run whose messages replace earlier ones names them in its record, so that which messages are current can be rebuilt from the log ([decided on 2026-11-27](decisions/re-architecture-scope.md#ra3-what-happens-to-stored-messages)). A retried turn of a conversation is the first use; regenerating and editing would be later ones. The field is **proposed** as `supersedes`, a list of message ids. **Step 9 (noted on 2026-12-13):** built for chats: Run Again sends `regenerate_params` and Edit `edit_params`, both with `supersedes`, which the chat kind checks ([WP-226](development/step-9.md#wp-226-run-again-and-edit)).
- The settings a run used are kept with it: the daemon echoes the record on the first event ([below](#the-request-echoed)).
- **As built (`records.COMMON`, 2026-12-02).** Besides its kind's own fields, every record may carry `supersedes`, `overrides`, `allowedModels` and `roles`. `settings`, `profile` and `typed` are the daemon's, written into the record it keeps and refused from any client. `canAnswer`, `yes` and `keep` are a command's: refused by their presence from a run of any profile but `cli` ([as built in step 3](#as-built-in-step-3-2026-12-02-the-command-line), [WP-88](#as-built-on-2026-12-02-wp-88-the-activity-record)).
- **As built in step 4 (2026-12-04).** `askWindow` joined the command's fields; a starting message that makes its session may carry `sessionSettings`. See [As built in step 4](#as-built-in-step-4-2026-12-04-the-agents-run).

### Sending to a working run

A message with the `taskId` of a run in `TASK_STATE_WORKING` is steering: more for the agent to take into account. The daemon accepts it or refuses it on its own; a refusal is the JSON-RPC error of that one call, changes nothing in the run and is told to nobody else. **A2A**; the refusal rule is **A2A 1.1**'s for a stream error.

When the engine takes the message into account, it writes it into the stretch as a text message with the role `user`: `TEXT_MESSAGE_START`, the text, `TEXT_MESSAGE_END` (decided on 2026-11-27). So the log shows what the user said and where in the work it took effect, and any AG-UI reader draws it. When it arrived is on the outside view, where it raises `generation`. **AG-UI**: a streamed text message may have the role `user`. A message the engine never takes up, because the run ended first, is not in the event log; it stays on the outside view only.

A2A 1.1 also has `SendLiveMessage` for this. On the branch read it has a JSON-RPC name, but no entry in the JSON-RPC binding, so it is not used ([register](#divergence-register), 7). Its rule for duplex transports may fit the socket; to look again on release.

### Pausing a run

Neither A2A nor AG-UI has a pause. It is a call of Tureen's own, added as `events/subscribe` is (decided on 2026-11-27). **Tureen.**

- `runs/pause` takes `taskId`. The run finishes what it is in the middle of (a conversation its current turn, an agent its current step), ends the stretch with an interrupt whose reason is `tureen:paused`, and waits in `TASK_STATE_INPUT_REQUIRED`.
- The call returns when the request is taken, not when the run has paused. A run that is not working answers `UnsupportedOperationError`.
- Carrying on is the ordinary answer to an interrupt, by `SendMessage`.
- A message stays what A2A means by one: content for the agent. A command to the engine is never sent as a message.

### Answering a waiting run

A message with the `taskId` of a waiting run answers it. A2A says only that the client "continues the interaction by sending a new message"; what the message holds is AG-UI's. The answer is a `data` part whose `mediaType` says what it is. **Tureen** for the media types; **AG-UI** for the content.

| `mediaType` | The `data` is | Answers |
| --- | --- | --- |
| `application/vnd.tureen.resume+json` | An array of AG-UI `ResumeEntry` | An approval, a question, a limit, a pause. |
| `application/vnd.tureen.tool-results+json` | An array of AG-UI `ToolMessage` | Tool calls the user answers by hand. |

```json a2a
{"jsonrpc": "2.0", "id": 12, "method": "SendMessage", "params": {
  "message": {
    "messageId": "77aa",
    "role": "ROLE_USER",
    "taskId": "e93c",
    "parts": [{
      "mediaType": "application/vnd.tureen.resume+json",
      "data": [{"interruptId": "int-1", "status": "resolved", "payload": {"optionId": "allow_once"}}]
    }]
  },
  "configuration": {"returnImmediately": true, "ifGenerationMatch": "9"}
}}
```

- **Every open interrupt is answered at once.** The list must cover each interrupt of the stretch that asked. AG-UI makes this the consumer's rule to enforce; here the daemon checks it as well and refuses an incomplete list with `InvalidParamsError`. **AG-UI**, tightened.
- **`ifGenerationMatch`** (**A2A 1.1**) is the `generation` the sender last saw. If the run has moved on, the daemon refuses with `TaskGenerationMismatchError` (-32010) and changes nothing. A Tureen client always sends it with an answer. This is what "the first answer wins" means when the window and a notification both answer.
- `resolved` carries a payload that fits the interrupt's `responseSchema`. `cancelled` means the question was abandoned, which is not the same as answering no. **AG-UI.**

## The inside view: AG-UI events

### Following a run

`events/subscribe` is the one method Tureen's extension adds for runs. A2A lets an extension add a method; it does not let one add to A2A's own stream. **Tureen.**

| Parameter | Meaning |
| --- | --- |
| `taskId` | The run to follow. |
| `lastSeenSequence` | Optional. Continue after this number. Absent: from the run's first event. |

The stream stays open across stretches, and across a wait. It ends when the run reaches a terminal state and its last event has been sent.

**A run at a time, plus a notice** (decided on 2026-11-27). A session is not followed with one call. When a run is added to a session, or a run's state changes, the daemon sends `notifications/tasks/list_changed` with the `contextId` and `taskId` to every connection. A frontend showing that session lists its runs with `ListTasks` and subscribes to the new one. This is how a chat tab shows a run that a command started. One numbering rule serves, and no order across overlapping runs has to be defined. **Tureen**, after **MCP**.

### The envelope

Each event arrives as a notification. The event itself is an AG-UI event with nothing added and nothing taken away.

```json a2a
{"jsonrpc": "2.0", "method": "notifications/event", "params": {
  "requestId": 8,
  "taskId": "e93c",
  "sequence": 14,
  "event": {"type": "TEXT_MESSAGE_START", "messageId": "m-2", "role": "assistant"}
}}
```

| Field | Meaning |
| --- | --- |
| `requestId` | The `events/subscribe` request this belongs to. |
| `taskId` | The run. Needed because `RUN_ERROR` carries no ids of its own (**AG-UI**). |
| `sequence` | The event's number in the run. Absent on a passing event. A plain JSON number: it is Tureen's and not a ProtoJSON field. |
| `event` | The AG-UI event. |

AG-UI's events are closed objects, so a number can't go inside one, and it must not go in an event's `metadata`, which for most events is merged into the message or tool call it belongs to. AG-UI asks a transport that carries JSON to send one bare event in each frame "rather than inventing a new envelope". That is a SHOULD, and this envelope goes against it, for the sake of the number ([register](#divergence-register), 4). `tureen … --json` prints the bare events and so follows the rule as written.

### Numbering: `sequence`

**Tureen.** AG-UI's events have no numbers; it allows an agent to declare them "for a transport of its own". The rules are the ones A2A 1.1 gives `generation`, applied to events.

- A run's stored events are numbered from 1, rising by exactly 1. A gap means a missed event; the reader subscribes again from the last number it has.
- **Stored events** have a `sequence`. They are written to the run's log before they are sent.
- **Passing events** have none. They are the pieces of something being written: `TEXT_MESSAGE_CONTENT`, `TOOL_CALL_ARGS`, `REASONING_MESSAGE_CONTENT`. They are sent and not stored one by one.
- **Replay gives the same content in fewer pieces.** A reader that joins late gets the stored events in order, and between a stored start and its end, the content so far as a single passing event. Joined in the middle of a message, it gets the text written so far and then the live pieces. So every reader, whenever it joined, appends the same text between the same two numbered events.
- The daemon keeps the whole log, so it always continues from a number. If a log is ever trimmed, a subscription may open with AG-UI's `MESSAGES_SNAPSHOT` in place of the trimmed part, and a reader must accept that.

### Events Tureen emits

All from **AG-UI**, with its fields. Tureen uses the start, content and end forms, never the `_CHUNK` forms.

| Event | When |
| --- | --- |
| `RUN_STARTED` | A stretch opens. Always with `protocolVersion` and `input`. |
| `RUN_FINISHED` | A stretch closes without failing. `outcome` is always present, never left to its default. `usage` is present when a provider reported any. |
| `RUN_ERROR` | A stretch fails. Everything still open is ended by it. |
| `STEP_STARTED`, `STEP_FINISHED` | One per step of an agent loop or a recipe, and one per turn of a model-to-model conversation. |
| `TEXT_MESSAGE_START`, `_CONTENT`, `_END` | A model's reply. `_CONTENT` carries an increment to append. With the role `user`: a message sent to the working run, at the point the engine took it into account. |
| `REASONING_START`, `REASONING_MESSAGE_START`, `_CONTENT`, `_END`, `REASONING_END` | A model's thinking, where the host gives it. |
| `REASONING_ENCRYPTED_VALUE` | Provider material Tureen keeps and returns unread. **WP-388 (2026-12-27)** adds an optional `registration` to Tureen’s event metadata for ChatGPT. This random local tag ties a phase or encrypted reasoning item to the sign-in that produced it. It grants no access and is stripped before sending the item. **WP-243 built on 2026-12-13 (`85cedfa`):** one event for each part a reply carried, written as the reply ends whole, `subtype: message`, `entityId` the reply's text message; under Tureen's metadata `provider` (the host type), `hostId`, `model`, `encryptedValueType` where the provider names one (the field AG-UI's next draft gives the event itself) and `call`, the model's own id of the call a part goes with. A chat's turn, an agent's turn, a comparison's column and a model-to-model turn write it; a single response does not. A subscriber is sent it as any event, and no view draws it. No real host type carries anything until WP-244. **As planned, before:** no kind writes it today and nothing is returned; [WP-243](development/step-10.md#wp-243-reasoning-carried-between-turns) has each kind that asks a chat model write what a provider's reply carried, and `context_of` return it to the host type and model that made it, for Anthropic's signed thinking, Gemini's thought steps and OpenAI's encrypted reasoning. |
| `TOOL_CALL_START`, `_ARGS`, `_END` | A tool call. Today's providers give a call whole, at the end of the reply, so `_ARGS` comes once with all the arguments. |
| `TOOL_CALL_RESULT` | A tool's result: text, or a list of content parts. |
| `SUBAGENT_STARTED`, `_FINISHED`, `_ERROR` | Each model of a comparison; each sub-recipe. **Step 10 (noted on 2026-12-13, planned and not built):** nothing writes a sub-recipe today. [WP-257](development/step-10.md#wp-257-a-sub-agent-in-a-run) has an agent start another inside its own run, announced with the call that started it, and [WP-261](development/step-10.md#wp-261-a-recipe-as-a-sub-agent) a recipe run as one. A question from a sub-agent is the run's interrupt, with its `subagentRunId`; how it stops the run's other agents is written here before [WP-259](development/step-10.md#wp-259-approvals-questions-and-limits-over-a-runs-agents) is built. |
| `ACTIVITY_SNAPSHOT`, `ACTIVITY_DELTA` | Structured progress: an agent's plan, a collection being searched. |
| `CUSTOM` | Only where nothing else fits. Names begin with `TUREEN`. None is defined in this draft. **Since 2026-12-04** (WP-107): `TUREEN:summary`, that is `io.github.jackrabbithanna.Tureen:summary` (`events.SUMMARY`), a run's summary of its older part ([as built](#as-built-in-step-4-2026-12-04-the-agents-run)). |

**A search the engine makes.** A chat turn that uses a knowledge collection searches it before the model is asked. That search is written as a tool call, `search_collection`, with the passages found as its result, exactly as when an agent searches (decided on 2026-11-27). So a search is drawn one way everywhere and the passages are in the log. The model did not ask for this call, and the event says so: `metadata` under `TUREEN` on `TOOL_CALL_START` has `"origin": "engine"`. The field's name is **proposed**.

Not emitted: `STATE_SNAPSHOT` and `STATE_DELTA` (Tureen has no shared state between application and agent), `RAW`, and the `_CHUNK` forms.

### Rules for the daemon, as writer

**AG-UI**, except where marked.

- A stream begins with `RUN_STARTED`, or with `RUN_ERROR` if the stretch could not start.
- Everything a stretch opened is closed before `RUN_FINISHED`: messages, tool calls, reasoning, steps, subagents. A stretch that ends in an interrupt closes them too.
- A model's reply and its tool calls may interleave. Nothing acts on a tool call's arguments before `TOOL_CALL_END`. Closing a call means it is complete, not that it is valid: arguments that don't parse are a result given back to the model, not a broken stream.
- Events of one model in a comparison carry its `subagentRunId`. One model failing is `SUBAGENT_ERROR`, not the end of the run. If every model fails, the stretch ends with `RUN_ERROR` and the run is `TASK_STATE_FAILED` (decided on 2026-11-27).
- A `runId` is never used twice in a session. An absent field is left out, never sent as `null`.
- A stopped stretch ends with `RUN_FINISHED` and the outcome `cancelled`, not with an error.
- Every event is checked against AG-UI's schema before it is stored. An event that fails is a fault in the daemon. **Tureen.**

### Rules for a client, as reader

**AG-UI.**

- An event type it doesn't know is dropped, a field it doesn't know is ignored, each with a warning, and the stream goes on. A known field with a bad value is fatal.
- It never invents an ending. A stream that stops with no `RUN_FINISHED` or `RUN_ERROR` is truncated: the daemon has gone, and the run's state is whatever `GetTask` says when the daemon is back.
- Arrival order is the order. `timestamp` is information only.
- A stored log read back passes through the same checks as a live stream.

**Settled on 2026-11-28, when the first type moved (WP-30).**

- **A send names the draft it was written in,** in the message's own metadata: `message.metadata[EXT] = {"draft": {"id", "revision"}}`. The draft is consumed in the transaction that makes the run: the artifacts the run takes leave the draft, and the draft is deleted unless it has been saved again since. The log never holds it.
- **A message may name an artifact already stored** (`tureen:artifact/<id>` in a `url` part): one of its own draft, or one no run has taken. One that another session or another draft holds is refused.
- **A run kind titles the session it starts** (`RunKind.title`); the first line of the message is the fallback.
- **Run kinds are made from the application's context** when the runtime starts, and read a run's bytes through `RunContext.read_artifact`.
- **`delete_session`** refuses new runs in the session, stops its unfinished runs within one deadline, then removes the session's log, derived rows, artifacts, search entries and drafts together. Streams still open end with the reason `deleted`.
- **A view never opens the store:** `read_session`, `read_events`, `get_session` and `get_run` are calls on the engine, and become socket calls with the daemon.
- **The reader is told the task's state** (`know_task`), from the run's row when a session is read back and from `GetTask` when a run is followed. A run with no events is then drawn as what it is: rejected, failed or cancelled, with the status message as its error.
- **A decision claims its model for the whole run,** from before its images are converted.
- **Open:** a rejected run's message is in `run_changes` and nowhere a view reads, so a reopened session cannot show what a refused run asked.

**Settled on 2026-11-28, when the image type moved (WP-31).**

- **A hold.** `with context.keeping():` lets a kind keep what it already has though a stop is asked meanwhile: its writes are not refused, the cancel waits, and the stretch ends as the kind says. Taking it after the stop flag is set raises `Stopped`. An exception inside ends it. A stop with a deadline (the engine stopping, a session deleted) waits no longer than its deadline; `CancelTask` waits `HOLD_SECONDS` (30). Past the bound the hold is ended and later writes are dropped. A kind ends its stretch from inside the block.
- **`RUN_ERROR` may carry `usage` and `metadata[TUREEN]`** (the cost), as `RUN_FINISHED` does; the reader reads both.
- **A kind learns the handle of an artifact it stored** (`RunContext.handle`), to name the task's artifact by it.
- **A tool result's text is searched when its content is a list of parts;** one given as a string (JSON, an error, "Stopped") is not.
- **The reader joins a result's metadata to its call's,** the Tureen block by its own keys.

**Settled on 2026-11-29, when the comparison type moved (WP-32).**

<a id="stopping-one-subagent"></a>
- **`runs/stopSubagent`** `{taskId, subagentRunId}` → `{}`. A call of Tureen's own, with `CancelTask` and `runs/pause` among the calls that write. It stops the named subagent and every working descendant; the kind ends each (`SUBAGENT_ERROR`, code `cancelled`) and the run goes on, the task still working. The answer comes once the stop is asked; asking again before the subagent has ended answers `{}` and calls nothing twice. Refused with `UnsupportedOperationError` when the task is not working, the subagent is not active in the open stretch (unknown, not yet announced, ended), the run is being stopped, or the kind gave no way to stop that subagent alone (`RunContext.on_cancel(hook, subagent=)`).
- **What was spent so far.** `RunContext.spent(usage, metadata)` tells the engine the stretch's figures to date, from any thread; it replaces what was told before. Every end the kind does not write itself (a stop, a fault, an exception) carries them; an outcome that brings its own figures wins.
- **A short hold.** `with context.holding():` is `keeping` for a part of a stretch: counted, taken by any number of threads, over when its block is left. A column uses it to write a last chunk whole though a stop lands with it.
- **A kind may end its run cancelled** (`context.cancelled(usage=)`), written as a stop is.
- **The request record** gained `keepAlive`, `logprobs` and `topLogprobs` for the chat kinds.

**Settled on 2026-11-29, when the conversation type moved (WP-33).**

- **Usage is a stretch's own.** What a kind tells with `spent`, and what a closing event carries, is what that stretch used. The run's total is the sum over its stretches: the reader adds them up, and the run's row holds the total after every kind of end, a waiting one included. A cancel of a waiting run adds nothing and wipes nothing.
- **A kind reads the run so far** with `RunContext.tree()` (the stored rows folded, text included), once a stretch, to rebuild what it needs: it keeps nothing between stretches.
- **A kind reads a run its message refers to** with `RunContext.references()` and `referenced(task_id)`: another run of the same session, by its record, state, first message and tree. A run of another session is refused.
- **`continues`** in a request record names the run a new one carries on from; the message names it too, in `referenceTaskIds`.
- **A waiting end keeps what was spent** (a pause, a question, calls left to the user), as every other end does.
- **`RunContext.text(..., metadata=)`** puts a kind's own fields on a message's start.
- **The timeline** takes a `labels` hook (a row's heading, footer and an expander from the type that owns the session), tells its owner of structural changes once a batch (`run-changed`), scrolls to a row (`show_row`) and redraws its labels (`relabel`).

**Settled on 2026-11-29, when the chat run kind was built (WP-34).**

- **A content piece may carry Tureen's metadata.** `TEXT_MESSAGE_CONTENT.metadata[TUREEN].logprobs` holds the token probabilities of the text in that piece; the piece is a passing event and is not stored. The message's end carries the whole list (a stopped message's end, what there was), and a reader replaces what it gathered from pieces with the end's list, so a live reader, a late joiner and a replay end the same. Stored size with twenty alternatives is about 1 to 2 kB a token; whether the full list should be an artifact named on the end is open (WP-35).
- **Pieces are gathered.** A kind may ask for `text(batch=seconds)`: the first piece goes at once, later ones at most that often, and what is gathered goes by that deadline though nothing more is written (the engine's timer), before the end, and before the engine's own close on a stop or a pause. Taking and sending is one step under the run's lock. Chat uses 50 ms, as walk-through 1 says; the other types do not gather yet.
- **A message the engine closes ends as its kind said.** A kind may give a stream the metadata (or a function giving it) that its end carries if the engine closes it on a stop or a pause: a stopped reply keeps its figures, its validation state, its probabilities so far and any tool calls that had arrived (`toolRound: incomplete`, never sent to a model again).
- **A kind may refuse a steer or a pause** (`steerable`, `pausable`): the call is refused with the unsupported-operation error. Chat takes no steer; chat, decision, image and comparison take no pause.
- **Results the engine writes say so** (`metadata[TUREEN].origin: engine` on the tool results of a stop or a restart); a client cannot write that mark.
- **A chat's context is read in one read** (`context_details`): the session's current rows, the states and closing events of the runs that hold them, the stored thinking, and each tool call's host form. Nothing is folded. A turn whose host was never asked (its closing event says `asked: false`: a failed check, a stop during the search, Keep Draft) is left out of every later turn; a host failure after the request was sent keeps its user message, as before the move. A run's rows are kept together at the run's first position.
- **A failed knowledge search is a question** (`tureen:question`, options `retry`, `without_knowledge`, `keep_draft`, a response schema that allows only those, no expiry). The search is written as the engine-origin call `search_collection`, started before the search and ended with its result or its error.
- **A tool round may be cancelled in part:** the tool-results answer carries what the user gave and, for each other call, a result with `error: cancelled`; the run ends cancelled and the model is asked nothing, as before the move.
- **A run may read an artifact of an earlier run of its own session** (earlier turns' images), and of no other session.
- **A chat's record** has `editor` (the panel's state, bounded as the others), and the pasted tool definition is kept whole under the tool's Tureen metadata when AG-UI's `Tool` cannot say it. `supersedes` is honoured by the kind. **Since WP-226 (2026-12-12)** the chat tab offers Run Again and Edit, and the chat kind refuses (`-32602`, path `metadata.tureen.supersedes`, nothing stored) a `supersedes` whose ids of current messages are not every current message of the session's runs from the first it touches to the last; an id of no current message is skipped as before.
- **Starting a chat from a tool's arguments** follows `generate_text` in [conductor.md](conductor.md). The Conductor's package still has to return `structured` for a `schema` and to replace `{{handle}}` in a prompt.
- **Walk-throughs 1 and 2 as built:** the reply's end carries the figures, status, metrics, context estimate and probabilities; the first stretch of a tool turn ends with its own usage; a reply that is only tool calls has an empty text message as their parent; a call's id is the engine's and the host's own id is kept in the call's metadata and sent back with the result.

**Settled on 2026-11-29, when the chat view moved to the timeline (WP-35).**

- **The single-response tab is a run kind, `generate`** (`generate_run.py`): one stretch, no history, tools or knowledge; its record has `editor`. Its session lives while its tab is open: the tab deletes it on close and when a quit is certain, and start-up deletes one a crash left (`Runtime.delete_single_responses`, never one with a working run). Such sessions are listed, searched, pinned and exported nowhere; their drafts are in the run store's `drafts` with no session.
- **A record's target may carry the host's name and address as sent** (`hostName`, `hostUrl`, optional). The chat and single-response views show them, so a reply keeps them through a rename or a removal. Comparison and the conversation do not record them yet.
- **A stretch's closing figures may be given as a function** (`spend(metadata=callable)`), had as the stretch closes; one that raises is logged and dropped. Chat and `generate` give `asked`, `elapsedSeconds` (since the host was asked) and `historyImagesOmitted`, so a reply stopped or failed before any text is drawn from its stretch's end.
- **A chat's `editor` keeps the panel as written:** sources switched off with their query, and the tools and schema texts exactly, dropped only when the editor is over its bound (this corrects the WP-34 note that their spacing is lost).
- **A turn its host never saw is given back once.** The view puts the prompt and images before what is typed, marks the run in the session's draft (`given_back`), and does the same when the chat is next opened after a close, a quit or a crash during the search. A run the engine refused consumed no draft and gives nothing back.
- **Continue after a tool round sends with the run's own record,** whatever the panel holds; the round's view names the model. Saved results are kept in the draft under their task and dropped when the round is no longer waiting.
- **An answer names the generation the view read** (`ifGenerationMatch`); a mismatch leaves the round or the question answerable.
- **The reader tells whether a run holds a message open** (`RunReader.holds_open`), and a follower may start on a run already under way (`Follower.start`). **A closed timeline follows nothing** until it is opened again; `show_row(focus=True)` focuses a search hit.
- **Walk-throughs 1 and 2 as shown:** thinking is a row of its own; the failed-search question is a card; a cancelled round shows only its status; pages of an old chat arrive by themselves.

**Settled on 2026-11-29, when history moved to the run store (WP-36).**

- **The sidebar's questions are one function each** over the run store, taking plain arguments and giving plain data, ready to sit behind `sessions/overview`, `sessions/list`, `sessions/search` and `drafts/list`. **Title completions have no call yet:** either the overview returns them or a call is added.
- **Deleting every session takes its list in the writer's order:** the sessions there were when it was asked, not one written after. `sessions/deleteAll` must keep that.
- **A single response's session is never listed, found, pinned, cleared or exported.**
- **Since 2026-12-11 (WP-208), nor is a quick ask's** (origin `quick`), until Continue moves it to the history.

**Settled on 2026-11-28, when the reader was built (WP-23).**

- **The reader is AG-UI's tolerant reader.** It enforces AG-UI's order rules and field values; the tighter rules Tureen's writer keeps (a `RUN_STARTED` always with `input`, an outcome always present) are the writer's, and a reader does not refuse a stream for them. An absent outcome reads as success.
- **An unknown field is ignored at the top level of an event only.** Inside a nested value, such as `input` or an outcome, it fails the schema and is fatal.
- **Warnings are bounded:** one per unknown type or field, 32 different ones per run at most.
- **A number already taken is ignored, with the pieces that follow it. A gap stops the reader** until it subscribes again from its last number. A piece of something not open, in a numbered stream, is a gap too: its start was missed.
- **`MESSAGES_SNAPSHOT` is dropped** like any event Tureen does not emit. Tureen never trims a log, so nothing sends it.
- **`RUN_ERROR` after `RUN_FINISHED` is taken,** as AG-UI allows, and marks that stretch failed; a second in a row is fatal. **A `TOOL_CALL_RESULT` for a call never started is fatal.** A resume entry naming an unknown interrupt is ignored.
- **AG-UI's 68 conformance streams: 63 agree.** The other five test `_CHUNK` events, which Tureen never emits and so drops with a warning where AG-UI expects a refusal.
- **A client that reads the log and then subscribes from its last number is never refused for it:** the engine waits the moment it takes for an event just stored to reach its readers.

### The request, echoed

`RUN_STARTED.input` is AG-UI's `RunAgentInput`. In AG-UI the application sends it; here no client does. The daemon builds it and puts it on the first event of every stretch, so the log begins with what was asked. **AG-UI** for the shape; **Tureen** for who writes it.

| Field | Holds |
| --- | --- |
| `threadId`, `runId` | The session and the stretch. |
| `messages` | What this stretch was **given**: the client's message, converted. Not the whole conversation, which the daemon holds. |
| `tools` | The tools offered to the model. |
| `resume` | On a stretch that continues a waiting run: the resume entries it was answered with. |
| `forwardedProps` | Under `TUREEN`: the request record, and the run's id. |

`parentRunId` is **not** used to join a stretch to the one before it. In AG-UI it means a run that another run spawned, and it changes how token counts are added up. Stretches of one run are joined by the run's id.

### Parts: A2A in, AG-UI out

A request's parts are A2A's and an event's are AG-UI's. The conversion is fixed:

| A2A part | AG-UI content part |
| --- | --- |
| `text` | `{"type": "text", "text": …}` |
| `raw` with an image, audio, video or other `mediaType` | `image`, `audio`, `video` or `document`, with `source` `{"type": "url", "value": "tureen:artifact/<id>"}`: the daemon stores the bytes on arrival and no event carries them ([Bytes](#bytes)). AG-UI's `data` source is not used. |
| `url` | The same four, with `source` `{"type": "url", "value": …}` |
| `data` | No equivalent. Carried as text holding the JSON, or kept out of `messages` when it is an answer and not content. |

### Tureen's own figures

AG-UI's `TokenUsage` has token counts and nothing else, and it is a closed object. What Tureen has beyond that goes in `metadata` on `RUN_FINISHED`, under `TUREEN`. **AG-UI** for the place; **Tureen** for the content.

```json agui
{"type": "RUN_FINISHED", "threadId": "5b2e", "runId": "s-1",
 "outcome": {"type": "success"},
 "usage": [{"provider": "ollama", "model": "qwen3.5:0.8b", "inputTokens": 412, "outputTokens": 96, "totalTokens": 508}],
 "metadata": {"io.github.jackrabbithanna.Tureen": {"firstTokenSeconds": 0.41, "elapsedSeconds": 3.2, "doneReason": "stop"}}}
```

- `usage` follows AG-UI's accounting: input and output are totals, cached and reasoning counts are parts of them, and an absent count means the provider did not report it. A zero is never written for a count that was not reported. One entry for each provider and model, so a comparison has several.
- Cost in money, where a host reports it (decisions and images today), is `cost` under `TUREEN`, with its currency.
- A message's log probabilities and a host's own timings go in that message's `metadata`, under `TUREEN`.
- **As built in step 4 (2026-12-04):** an agent's replies carry `cost` too, the host's or reckoned from the model's listed prices, and their size against the context; a run's closing names why it stopped (`limit`, `stuck`, `contextFull`, `resultChecked`). See [As built in step 4](#as-built-in-step-4-2026-12-04-the-agents-run).

## Approvals and questions

A run that needs something from a person **ends its stretch to ask, and waits**. Nothing is held in memory: the waiting is a closed stretch in the log and a state on the task, so it survives the daemon restarting.

### The sequence

1. The model calls a tool. The call is written in full: `TOOL_CALL_START`, `TOOL_CALL_ARGS`, `TOOL_CALL_END`.
2. Policy is applied to each call of the reply, in order. Calls that need no approval may run, and their `TOOL_CALL_RESULT`s are written.
3. If any call needs approval, the stretch ends: `RUN_FINISHED` with `outcome.type` `interrupt` and one `Interrupt` for each such call. **AG-UI.**
4. The task goes to `TASK_STATE_AUTH_REQUIRED`, with a `status.message` for a person, and its `generation` rises. **A2A.**
5. A frontend shows each interrupt and sends the answers with `SendMessage` and `ifGenerationMatch`.
6. The task goes back to `TASK_STATE_WORKING`. A new stretch opens; its `RUN_STARTED.input.resume` holds the answers.
7. For each call: if allowed, the tool runs and its `TOOL_CALL_RESULT` is written against the **original** `toolCallId`; the call is not written again. If refused, the result is a refusal the model reads, with the person's message if there was one. AG-UI's specification does not say how a resumed run answers such a call; this is the way its concept page describes. **Tureen**, after AG-UI.

### The interrupt

AG-UI's `Interrupt`, with these uses. **AG-UI** for the fields.

| Field | Use |
| --- | --- |
| `id` | Unique in the stretch. |
| `reason` | An open string in AG-UI. Tureen's values: `tureen:approval`, `tureen:question`, `tureen:limit`, `tureen:paused`, and since step 6 `tureen:elicitation` ([A server's question](#a-servers-question)). |
| `message` | What to show the person. Translated. |
| `toolCallId` | The call an approval concerns. |
| `responseSchema` | A JSON Schema for the answer's `payload`. A frontend offers what it describes and nothing else. |
| `expiresAt` | When the daemon will stop waiting. After it, the interrupt can only be abandoned. |
| `metadata` | Under `TUREEN`: the options, and the risk class of the call. |

```json agui
{"type": "RUN_FINISHED", "threadId": "5b2e", "runId": "s-1",
 "outcome": {"type": "interrupt", "interrupts": [{
   "id": "int-1",
   "reason": "tureen:approval",
   "message": "Run `git push origin main` in ~/Projects/site?",
   "toolCallId": "call-4",
   "expiresAt": "2026-11-27T18:30:00Z",
   "responseSchema": {
     "type": "object",
     "required": ["optionId"],
     "properties": {
       "optionId": {"enum": ["allow_once", "allow_run", "allow_prefix", "reject_once"]},
       "message": {"type": "string"}
     }
   },
   "metadata": {"io.github.jackrabbithanna.Tureen": {
     "risk": "network",
     "options": [
       {"optionId": "allow_once", "name": "Allow once", "kind": "allow_once"},
       {"optionId": "allow_run", "name": "Allow for this run", "kind": "allow_always"},
       {"optionId": "allow_prefix", "name": "Always allow `git push`", "kind": "allow_always"},
       {"optionId": "reject_once", "name": "No", "kind": "reject_once"}
     ]}}
 }]}}
```

### The answers permitted

Each option has an id, a name to show, and a **kind**, and the kinds are ACP's four: `allow_once`, `allow_always`, `reject_once`, `reject_always`. **ACP.** A frontend that knows only the kinds can still draw the right buttons; the ids tell the daemon exactly which rule to remember. How Tureen's answers fit:

| Tureen's answer | Kind | Notes |
| --- | --- | --- |
| Once | `allow_once` | |
| For this run | `allow_always` | The rule lasts for the run. |
| Always, for this command prefix | `allow_always` | The rule is remembered. Never offered for an interpreter or a shell. |
| No, and carry on | `reject_once` | The model reads a refusal. |
| No, with a message to the model | `reject_once` | With `message` in the payload. |
| Never | `reject_always` | A block rule is remembered. |
| Stop the run | — | Not an answer. It is `CancelTask`. |
| Walk away | — | Not an answer either: the resume entry's `status` is `cancelled`. |

"Approve with edits", where the answer carries replacement arguments, is **not in the first version** (decided on 2026-11-27). AG-UI describes it only on a concept page. "No, with a message to the model" gets the same result in one more model turn, and leaves the log showing exactly what the model asked for and what ran. Room is left: it would be one more option, with the edited arguments in the payload, and policy applied again to the edited call.

**As built in step 3:** a run of the `cli` profile is offered `allow_once`, `allow_run` and `reject_once` only (`policy.TERMINAL_OPTIONS`), so a terminal's answer writes no rule; a call marked always-ask is offered `allow_once` and `reject_once` from every profile.

**Boxes (WP-312, 2026-12-22):** an approval may ask something beside its options. Under Tureen's key it then has `boxes: [{id, label, detail}]`, the words translated, and its `responseSchema` a third property, `ticked: {"type": "array", "items": {"enum": [the ids]}, "uniqueItems": true}`; the answer's payload is `{optionId, message?, ticked?}`. No box is ticked for the person, and a payload with no `ticked` ticked none. They count with a yes alone, and the tool is handed the ids. An approval without boxes has neither member, and an answer that gives it `ticked` is refused as invalid parameters. `create_skill` has one, `scripts`, where the skill has any.

**A skill an agent wrote (WP-312)** is asked about with `createSkill` under Tureen's key: `{hash, hasScripts, findings, moreFindings, addresses, moreAddresses, hides, replaces}`, 50 findings and 50 addresses at most, `findings` as `skills/preview` has them, the warnings first, without their list of addresses, and `replaces` null or `skills/preview`'s with that skill's `hash`, `session` and `title`. The texts are the call's own arguments, which are not repeated. It is always asked about, whatever the settings, the rules, `yes` and earlier answers say, and offered `allow_once` and `reject_once` alone.

An ACP option's fields (`optionId`, `name`, `kind`) were checked against goose's ACP client, which also shows ACP's own answer as `{"outcome": "selected", "optionId": …}` or cancelled. Tureen's payload carries the same `optionId`.

### Other reasons to wait

The same mechanism, with `TASK_STATE_INPUT_REQUIRED`:

| Reason | Asked when | Answer |
| --- | --- | --- |
| `tureen:question` | A tool or a recipe needs a value from the person. **As built in step 4:** a role with no model (`metadata.question: "role"`), and the chat's search question. | A payload that fits the schema. For a role, `{hostId, model, remember}`, `remember` `run` or `session`. |
| `tureen:limit` | A step, time or cost limit is reached. **As built in step 4:** tool calls, turns or the budget; there is no time limit. | Raise it and carry on, or finish here (decided on 2026-11-27). The run stays one run when extended. With nobody to ask, or after expiry, it finishes: `TASK_STATE_COMPLETED`, with the limit named in `metadata`. |
| `tureen:paused` | A client called [`runs/pause`](#pausing-a-run). | Carry on. |
| (no interrupt) | A chat's tool call is the user's to answer by hand. The stretch ends as success with `pendingToolCallIds`, which is AG-UI's pattern for tools the application runs. | Tool results. |
| `tureen:elicitation` | An outside MCP server asks a question in the middle of a call of one of its tools (step 6, [WP-159](development/step-6.md#wp-159-a-servers-questions)). | `{action, content}`: below. |

#### A server's question

**Settled by the lead on 2026-12-05, before WP-159's code.** A form question an outside MCP server asks while Tureen's call of its tool runs (the first form's `elicitation/create`, the second form's `input_required` result) is carried as an interrupt of its own reason, `tureen:elicitation`, beside the approval, with the task in `TASK_STATE_INPUT_REQUIRED`. It is never drawn as Tureen's own question, and it has no ACP options: its answer is the server's three actions.

| Field | Use |
| --- | --- |
| `reason` | `tureen:elicitation`. |
| `message` | Tureen's words, translated: which server asks, during the call of which of its tools. The server's own words are not here. |
| `toolCallId` | The call that was running when the server asked. A question with no call of Tureen's waiting on that server is declined at once and never becomes an interrupt. |
| `responseSchema` | `{"type": "object", "required": ["action"], "additionalProperties": false, "properties": {"action": {"enum": ["accept", "decline", "cancel"]}, "content": <the server's requestedSchema>}}`. `content` is given with `accept` and only then. |
| `expiresAt` | `approval.wait_seconds` from when it was asked, as for an approval. |
| `metadata` | Under `TUREEN`: `asker: "server"` and `elicitation: {serverId, server, tool, words, requestedSchema}`: the server's id and name, the tool's real name, the server's message cleaned (control characters and bidirectional marks removed, at most 4000 characters) for a frontend to show as outside text, and the requested schema as Tureen accepted it. |

- **The requested schema** is accepted only as the specification's restricted form: an object of top-level properties, each a string (with `format` email, uri, date or date-time, `minLength`, `maxLength`), a number or integer (`minimum`, `maximum`), a boolean, or an enum of strings (with `enumNames` or `oneOf` titles), with `title`, `description` and `default`; `required` naming some of them. Anything else (nesting, arrays but the specification's multi-select enum, `$ref`, unknown keywords that change what fits) is declined at once with no interrupt, the run's record saying why.
- **The answer** is a resume entry `resolved` with the payload. `accept` with `content` that fits the requested schema is sent as accept with that content; `content` that does not fit is refused as an answer (`InvalidParams`), and the question stays open. `decline` and `cancel` are sent as they are, with no content.
- **Walking away** (the resume entry `cancelled`) is sent as `cancel`. **Expiry**, and a question closed unattended (WP-108), are sent as `decline`.
- **Who is asked.** A window, on a card of its own in the run's timeline (a chat's too). A command, on its terminal where it has one (`canAnswer`); a command with no terminal and the `mcp` profile are declined at once, with no interrupt. In an agent run with nobody to ask (WP-108's rule) and the server's `modelAnswers` on, the agent's model answers in a side request: no interrupt; the run records it as a subagent of the run named for the server, marked `elicitation` (the fields above), finishing with `{action, content}` and `answeredBy: "model"`, or failing with why the model's answer was declined. With the switch off, declined at once. A chat is never answered by a model.
- **In the record.** The interrupt and its resume entry, as any question's, so the timeline, the Activity window and `tureen history` show who asked, what, and the answer. What the server does with the answer is the call's result, as any.

### Nobody to ask

**Decided on 2026-12-04:** the `mcp` profile gets somebody to ask. A client that supports elicitation is asked through the protocol ([WP-137](development/step-5.md#wp-137-elicitation)); one that does not is asked on Tureen's card when a window is attached or a notification can be sent ([WP-136](development/step-5.md#wp-136-tureens-card-for-an-outside-call)); otherwise the call is refused at once, as built.

An approval with nobody able to answer is not left open for ever. When `expiresAt` passes, the daemon treats each open interrupt as abandoned, writes a refusal as the result of each call, and carries on or ends the run as the policy says. What happens when no frontend is attached at all is in [Process model](decisions/process-model.md#pm7-the-daemons-life).

As built, whether a run has anybody to ask is fixed by its profile when it starts (`executor.APPROVERS`): the `tab` and `agent` profiles have, `mcp` has not, and `cli` has only when its request says `canAnswer`. Where nobody can be asked the call is not left waiting: the policy refuses it at once with the code `nobody`.

**As built in step 4 (2026-12-04)** (WP-108, WP-109). A `cli` run also has somebody to ask with `askWindow`. A question with an expiry that nobody could be told of (no window attached, the starter gone, and no notification sent: no service, or `notify.approval` off) is closed at once, unanswered, its resume entry marked `unattended`; a recipe's `whenUnattended` reads that mark. An open question that has not expired keeps the daemon up; at the expiry it is closed as unanswered and the daemon may go. A question with no expiry (a pause, the chat's search question) keeps the daemon up for `approval.wait_seconds` from when nobody is attached, then the run waits, stored.

## Tureen's own calls

No protocol read has calls for sessions, hosts, models, collections or settings. They are Tureen's, and this draft fixes only the rules they share and their names. Their parameters and results were to be written when each store is moved onto the engine ([Re-architecture scope](decisions/re-architecture-scope.md)); **decided on 2026-11-28: all written now, in one pass, [below](#the-calls-written-out).** Decided on 2026-11-27 ([C44](decisions/engine-interface-and-protocol.md#ep2-the-calls)): the window and the command read nothing from the database themselves, so these calls carry every list, search and session read. A long session is read newest part first, with a cursor; the call is `sessions/read`, built in WP-22.

Conventions, after **MCP**:

- Method names are `noun/verb`: `sessions/list`.
- A list takes `cursor` and returns `nextCursor`; absent means the end.
- When a list changes, the daemon sends `notifications/<noun>/list_changed`, and a client that cares fetches again. This is how the window learns that a command made a session.
- Field names are lowerCamelCase, as in everything else on the socket.
- A list of runs is not here. It is A2A's `ListTasks`.

| Group | Calls |
| --- | --- |
| Sessions | `sessions/list`, `sessions/get`, `sessions/update` (rename, pin), `sessions/delete`, `sessions/export`, `sessions/search` |
| Hosts | `hosts/list`, `hosts/add`, `hosts/update`, `hosts/delete`, `hosts/test` |
| Models | `models/list`, `models/get`, `models/pull`, `models/delete`, `models/unload`, `models/running` |
| Collections | `collections/list`, `collections/create`, `collections/add`, `collections/build`, `collections/delete`, `collections/search` |
| Tools | `tools/list`, in MCP's shape. Calling one is a run of kind `tool`. |
| Settings | `settings/get`, `settings/set`; a change is `notifications/settings/changed` **Step 9 (noted on 2026-12-13):** and `settings/export`, `settings/import`, `settings/imports`, `settings/confirmImport`, with the notice `notifications/settings/import_waiting` ([WP-227](development/step-9.md#wp-227-the-settings-file-and-its-export), [WP-228](development/step-9.md#wp-228-import-what-is-applied-and-what-waits)). |
| Long tasks | `jobs/list`, `jobs/cancel`; progress as `notifications/jobs/progress`. A model pull and a collection build are jobs today; either may turn out to be better as a run. |
| Runs | `events/subscribe`, `runs/pause`, `runs/stopSubagent` (added 2026-11-29); a change is `notifications/tasks/list_changed`. All above. |
| Artifacts | `artifacts/read`, `artifacts/write` ([Bytes](#bytes)) |

### The calls, written out

**Written on 2026-11-28, in one pass, as decided that day. A draft to be reviewed: everything here is Tureen's and proposed.** It was made by listing every method of the core that a view module calls today (about 85, found by a search of the source, in `storage`, `storage.library`, `knowledge`, `services` and `providers`) and giving each a call. Five calls already exist in `src/engine/engine.py` and are marked **built**; their parameters are as built.

#### As built on 2026-11-30 (WP-53): sessions, drafts, artifacts

The tables below for Sessions, Drafts and Artifacts are the draft of 2026-11-28; this is what was built, in `src/engine/sessions.py`, `drafts.py`, `artifacts.py`, with a JSON Schema for each call's parameters and result in `src/engine/own.py` (`DEFS`). The window's sidebar and every tab use these and nothing of the stores (`tests/window_modes.py`: the `…NoDatabase` twins).

| Call | Class | Parameters → result |
| --- | --- | --- |
| `sessions/get` | Read | `contextId` → the session in lowerCamelCase (`contextId`, `isPinned`, `createdAt`…), or null |
| `sessions/overview` | Read | `query?`, `kinds?`, `modes?`, `expanded?` → `sections` (each `name`, `items`, `more`) and `suggestions` |
| `sessions/list` | Read | `kinds?`, `pinned?`, `origin?`, `cursor?`, `limit` (100 at most) → `sessions`, `nextCursor?` |
| `sessions/search` | Read | `query`, `contextId?`, `cursor?`, `limit` → `hits`, `nextCursor?` |
| `sessions/context` | Read | `contextId` → `messages`: what a chat would send, for the context estimate. **New.** |
| `sessions/plan` | Read | `contextId` → `plan` (the session's plan as it stands: its first agent's newest, in whichever run it was written; `{steps: [{step, status}], explanation?}`, or null where none was written or it was cleared), `taskId` (the run it was written in), `current` (whether that is the session's newest run), `done` and `count`, `agents` (the newest run's sub-agents that have a plan: `{id, name, state, plan, done, count}`), and `text` (an approved plan's text, null until WP-285). **New in step 12 (WP-282, 2026-12-20).** The plan a later run is given as it begins is kept in the run's log as a `CUSTOM` event named `tureen:planGiven`, its value `{plan, taskId, done, count, content}`, `content` being the note's words as every request of the run sends them. |
| `sessions/planDocument` | Read | `contextId`, `version?` → `document` (the session's plan document: the newest version whose run is current, or the one numbered `version`, superseded or not; `{version, at, taskId, size, superseded, text}`, or null for none) and `versions` (every version kept, newest first, without text: `{version, at, taskId, size, superseded}`). An unknown session gives null and an empty list. `superseded` is true where the turn of the run that wrote it was replaced since. **New in step 14 (WP-330).** The activity a version leaves is of the type `planDocument`, with that as its id too: `{version, size, title, callId}`, never the text. |
| `sessions/clearPlanDocument` | Write | `contextId` → `cleared` (step 14, WP-322b). The person's own clearing of the session's plan document: a version of `size` 0 written by the run that wrote the newest version that is not superseded, so that it is superseded with the same turn; the versions, the approval's mark and the checklist stay. `cleared: false`, with nothing written and no notice, where the session has no document or it is cleared already. Refused: `SessionNotFoundError` (-32051) for an unknown session; `UnsupportedOperationError` (-32004) with `data.reason` `busy` while a run of the session is not finished (at work, or waiting for an answer or an approval). It writes no event to any run, since the run has ended, so there is no `planDocument` activity for it: `notifications/sessions/list_changed` with the session tells of it. |
| `sessions/restorePlanDocument` | Write | `contextId`, `version` → `version` (step 21, WP-418, 2026-12-28). The person's restoring of a version kept of the session's plan document: its text written again as the newest version, by the run that wrote the newest version that stands (a clearing among them), with no event; the session's change notice tells of it. Returns the number of the version that holds the text now: the newest's, with nothing written, where that has the same text. A version of a replaced turn is restored as any other. Refused in words while a run of the session is not finished (`reason` `busy`), for a version not kept or of `size` 0, and where every version kept is of a replaced turn. |
| `sessions/compact` | Write | `{contextId, keepWords?, target?, dryRun?}` → `{state, taskId?, figures?}` (step 15, WP-337). The person's Compact of an agent's session: `started` (a run of kind `compact`, `taskId`), `waits` (the run at work makes it before its next request), `nothing` (too little to win; `figures` = `{tokens, older, least, limit?}`), and for `dryRun`, which writes, starts and asks nothing, `ready`. Refused in words for a session not an agent's, a run that waits for an answer, a compact under way, fixed steps, a run just ending. **A chat's session too (WP-338):** between turns only, refused while a reply is on its way; the answer then holds `attached` where the older part has pictures or PDFs. A comparison, a model conversation and a quick ask are refused. **`turn` (WP-339):** for a chat's Autocompact, the turn about to be sent: its `target`, `tokens`, `fixed`, `output`, `limit`, and optionally `contextSize` and `keepAlive`, every number bounded; refused for an agent's session and beside `keepWords` or `target`; allowed with `dryRun`. The event `tureen:compact` gains the state `fixed`. |
| `sessions/export` | **Write** | `contextId`, `format` → `artifactId`, `mediaType`, `size`. Write, not Read as drafted: it stores a text. The text keeps its images inline, so a file is byte for byte what it was. It is removed when read to its end, after 5 minutes, at stop, or with its session. |
| `sessions/update` | Write | `contextId` and at least one of `title`, `isPinned`, `settings` and (since WP-88) `origin`, from `cli` to `window` only (and, since WP-208, from `quick` to `window`, by a window) → the session |
| `sessions/deleteAll` | Window | `kinds?`, `until?` (a time) → `deleted`. Sessions made at or before `until`: the window sends the moment the user confirmed. Each session's working runs get their own time to stop. The client waits 120 s; a history too large for that would need a job (not built). |
| `drafts/list` | Read | `modes?`, `query?`, `cursor?`, `limit` → `drafts`, `nextCursor?` |
| `drafts/get` | Read | `id` → the draft, its attachments as `artifactId` and `mediaType`, or null |
| `drafts/save` | Write | `draft` (with its `revision` inside, and attachments by `artifactId`) → `id`, `revision`. An older revision than the stored one is refused. An untaken artifact held by another draft is refused. |
| `drafts/delete` | Write | `id`, `expectedRevision?` → `deleted` |
| `artifacts/read` | Read | `artifactId`, `offset?`, `length?` (8 MiB at most; a client reads 4 MiB pieces) → `mediaType`, `size`, `sha256`, `offset`, `data` |
| `artifacts/write` | Write | First `mediaType`, `data`, `contextId?` or `draftId?`, `more?`; then `uploadId`, `data`, `more?` → `uploadId` and `size`, or at the end `artifactId`, `url`, `mediaType`, `size`, `sha256`. 64 MiB at most, 16 uploads at once; an abandoned one is swept by a timer and when its connection closes. The same bytes already held by that draft or session are not stored twice. |
| `events/read` | Read | gains `limit`; a short page is the last, and the next is asked with `after` |

- **Notices.** `notifications/sessions/list_changed` carries `{contextIds: […]}` after an update, a delete or a deleteAll (one notice for all it deleted). `notifications/tasks/list_changed` carries `{contextId, taskId}`. A `SendMessage` that makes a session sends both. Drafts and artifacts announce nothing. The window does not listen to the sessions notice yet (WP-56).
- **Errors:** `SessionNotFoundError` -32051, `DraftConflictError` -32052 (with `data.revision`), `ArtifactNotFoundError` -32053, `ArtifactMissingError` -32054, `ArtifactDamagedError` -32055, `UploadNotFoundError` -32056.
- **Drafts in the window** are saved by a thread of each tab's own, in order. A save that fails keeps the draft unsaved, shows "Changes could not be saved" and holds the quit, as the writer did.


#### As built on 2026-11-30 (WP-54): hosts, models, jobs, settings

- **Hosts:** `hosts/list` (Read) → `{hosts, keyring, types}`; `hosts/get` (Read); `hosts/test` (Read; a saved `{id}` or an unsaved `{url, provider, apiKey?}`, which stores nothing) → `{ok, message?, error?}`; `hosts/add`, `hosts/update`, `hosts/delete`, `hosts/address` (Window). A Host is `{id, name, shortName, provider, url, urlHasCredentials, isDefault, paid, hasKey, keyForSessionOnly}`. `url` leaves out a user and password; `hosts/address {id}` gives the address whole. `hosts/update` adds `keyRemoved` (a key does not follow a host to another origin: step 9, WP-223). Notice `notifications/hosts/list_changed {hostIds}`.
- **Keys:** `apiKey` goes in with `hosts/add`, `hosts/update` or `hosts/test` and comes out in nothing: no answer, error, notice, job or log. A key for the session only is kept in the engine's memory. A keyring that refuses leaves the host as it was.
- **Models:** `models/list {hostId, kind, refresh?}`, `models/get`, `models/running` (Read); `models/unload`, `models/pull` (Write); `models/delete` (Window). `models/get` gives `busy`, `unloading`, `usedBy`. Unload and delete reserve the model by server (type and address) inside the call and are refused with `ModelBusy` when it is in use. Notice `notifications/models/list_changed {hostId}`, sent after a pull's job has ended.
- **Jobs:** `models/pull` answers `{jobId}` at once. `jobs/list`, `jobs/get` (Read), `jobs/cancel` (Write); `notifications/jobs/progress` (at most ten a second, always on a new status) and `notifications/jobs/list_changed`. States `queued`, `working`, `completed`, `failed`, `canceled`. Two pulls at a time; a second pull of the same model on the same host is the same job; the last 100 ended jobs are kept; a job at work keeps the daemon.
- **Settings:** `settings/get {keys?, profile?}` (Read) → `{values: {key: {value, layer}}}`; `settings/set`, `settings/clear` (Window); `notifications/settings/changed {keys}`.
- **Time:** a call to a host waits at most 20 s for its server's lane and then has 20 s of its own (`HostTimedOut`); unload and delete 60 s; an embedding list 120 s over all, each request within 20 s. The client's limits are above these (50, 90, 130 s; 120 s where the keyring may ask to be unlocked).
- **Errors:** -32057 HostNotFound, -32058 HostError, -32059 HostTimedOut, -32060 CredentialRefused, -32061 ModelBusy, -32062 JobNotFound, -32063 SettingRefused.
- **What a Read-class client can cause to be sent:** a saved key to its own host's saved address (`hosts/test {id}`, the model reads), and a request with no key to an address it names (`hosts/test {url, provider}`).

#### As built on 2026-11-30 (WP-55): knowledge

- **Collections:** `collections/list`, `get`, `check`, `search`, `cancelSearch` (Read); `create`, `update`, `build` (adds documents and prepares), `remove`, `delete` (Write). `create` and `build` answer `{jobId}`. `collections/list {documentId | indexId}` answers "the sources of".
- **Documents:** `documents/list` (paged by cursor on created time and id), `get` (text in pieces of a million characters), `media`, `preview` (Read); `update`, `delete`, `extract`, `discard`, `import`, `saveWeb` (Write); `documents/fetch` (**Window**: it makes a request to an address the caller names).
- **Indexes:** `indexes/list`, `chunks` (paged), `chunkIds`, `vector`, `check` (Read); `create`, `build`, `delete` (Write).
- **Jobs:** index and collection builds, extraction, fetches and imports are jobs (`jobs/*`), limited to one embedding, one collection and two imports at a time. A job says what it is `about` (`collectionId`, `indexId`).
- **Files and text:** a file crosses as an artifact upload (50 MiB at most) and `documents/extract` names it; a text over a million characters crosses the same way (`textArtifactId`). The artifact is removed once read.
- **Previews:** what was fetched or extracted waits in the engine until it is added or skipped. A preview is its connection's alone: another gets NotFound. 64 at most, 16 for a connection that is not the window, with room for 16 kept for the window; 400 MiB held in all, text counted; let go after 6 hours, when its job is cancelled, and when its connection closes.
- **Search:** `collections/search` and `indexes/check` take a `searchId` and are ended by `collections/cancelSearch` or when their connection closes; they wait in a lane of their own for the host, 120 s at most.
- **Web import:** `web_import`'s rules hold inside the call (http and https, no user or password, each redirect checked, 50 MiB counted while it downloads, 60 s). There is no check against private addresses, as before.
- **Notice:** `notifications/collections/list_changed`, after every write to the library and when a model is deleted.
- **Errors:** -32064 KnowledgeNotFound, -32065 KnowledgeBusy, -32066 KnowledgeRefused (the library's own message).

#### As built on 2026-11-30 (WP-56): the window's upkeep

- `notices/get` (Window) → what a window must be told: `removedSessions` until settled, `upgraded {backupPath}` until a window has shown it, `storageFailed {message}` while the store holds writes it could not make. `notices/settle {notice}` (Window).
- `storage/retry` (Window) tries the held writes again, waits up to 10 s and answers `{retried, written, message?}`. `notifications/storage/failed {message}` goes to connections that may write, not to marked ones.
- A client chooses the `contextId` of a new session and each `messageId`; the engine refuses a `messageId` used before, so a send whose answer was lost cannot become two turns.
- A window is counted by the daemon only once `initialize` is accepted and its version is the daemon's.

#### As built on 2026-11-30 (WP-57): the take-over

- `daemon/exit {version, reason}` (Write since WP-81, 2026-12-01, with its own check: a window or an unmarked command; a command is refused with -32004 `{reason: inUse, version, held, clients}` unless the daemon is idle) → `{exiting, version, working}`; refused with -32004 `{reason: notLater, version}` to a version that is not later. `notifications/daemon/exiting {reason, version}` goes to every connection before they are closed. Both are fixed for every later release; fields a daemon does not know are passed over.
- **Step 19 (WP-383, 2026-12-27): a build's stamp.** `initialize`'s result holds `build`, the daemon's stamp, beside `dataFolder`, where the daemon has one. `daemon/exit` takes an optional `build` (a string of 1 to 128 characters), the asker's stamp: at the daemon's own version the call is granted where both stamps are there and differ, and otherwise refused as `notLater`, as before. The notice keeps its fields: where another build took the daemon over, its `version` is the daemon's own, which is how a client tells. Nothing is added to `initialize`'s parameters. Stamps have no order and are compared only for being the same ([process model](decisions/process-model.md#pm7-the-daemons-life)).
- What a take-over writes for a run in progress: `RUN_ERROR` with code `interrupted` and the task failed, the reason in the message. A run waiting for an answer is not touched. **Step 9 (noted on 2026-12-13):** a daemon told to end by SIGTERM or SIGINT, as at a logout or a shutdown, now writes the same for its working runs, with a sentence of its own (`daemon.ended_words`, passed to `Engine.stop(interrupted=…)`), where it had cancelled them; runs that wait are left, and no notice of a failed run is posted for them ([WP-237](development/step-9.md#wp-237-what-the-flatpak-showed), `311975d`).

#### Who may call what

The [mark](#who-may-connect) gives two classes. A third is added here.

**Corrected on 2026-12-02** to every call the daemon serves, by its class in `src/engine/calls.py` (`OWN_ACCESS`, `engine_methods`) and `src/daemon.py` (`daemon/exit`). The table had a sentence for each class; it now names the calls.

| Class | Who | Calls |
| --- | --- | --- |
| **Read** | Anyone, a marked client included | A2A's `GetTask`, `ListTasks`, `SubscribeToTask`; `events/subscribe`, `events/read`, `runs/get`; `sessions/get`, `overview`, `list`, `search`, `context`, `read`; `drafts/list`, `get`; `artifacts/read`; `hosts/list`, `get`, `test` (which reaches a host); `models/list`, `get`, `resolve`, `running`; `jobs/list`, `get`; `settings/get`; `roles/list`, `allowedModels/list`; `recipes/list`, `get`, `check` (since step 4); `rules/list`; `servers/list`, `get` (since step 6); `tools/list`; `collections/list`, `get`, `search`, `check`, `cancelSearch`; `documents/list`, `get`, `media`, `preview`; `indexes/list`, `chunks`, `chunkIds`, `vector`, `check`. **Step 9 (noted on 2026-12-13):** `settings/export`. |
| **Write** | Any client that is not marked | `SendMessage` (start, steer, answer), `CancelTask`, `runs/pause`, `runs/stopSubagent`; `sessions/update` (its `origin` from `cli` to `window` only, or from `quick` by a window since WP-208; its settings, since WP-131, a window's for any session and a command's for a session of origin `cli`), `sessions/delete`, `sessions/export`; `roles/set`, `roles/clear` and `allowedModels/set` with a `contextId` (a session's own, narrowed as `sessions/update`'s settings are); `recipes/put`, `delete`, `import` (since step 4); `drafts/save`, `delete`; `artifacts/write`; `models/unload`, `pull`; `jobs/cancel`; `collections/create`, `update`, `build`, `remove`, `delete`; `documents/update`, `delete`, `extract`, `import`, `saveWeb`, `discard`; `indexes/create`, `build`, `delete`; and `daemon/exit`, which also checks the kind itself: a `window`, or a `command` while the daemon is idle. **Step 9 (noted on 2026-12-13):** `settings/import`. |
| **Window** | A client whose `clientInfo.kind` is `window` and that is not marked | `sessions/deleteAll`; `hosts/add`, `update`, `delete`, `address`; `models/delete`; `settings/set`, `clear`; `roles/set`, `roles/clear` and `allowedModels/set` without a `contextId` (a profile's); `rules/delete`; `servers/add`, `update`, `remove`, `test`, `accept`, `setTool`, `log` (since step 6); `documents/fetch` (a request to an address the caller names); `notices/get`, `settle`; `storage/retry`. **Step 9 (noted on 2026-12-13):** `settings/imports`, `settings/confirmImport`. **Step 21 (2026-12-28):** `hosts/planUse`, `plans/ending`. |

**The plans of a project (step 25, WP-473, 2027-01-01).** `projectPlans/list`, `get` and `version` are Read, and refuse inside: a marked client reads the plans of the project its run began in, where the agent that started it is given them itself, and is else refused with `ClientNotPermittedError` and `data.reason` `plansUntold`, `plansNotGiven` or `plansElsewhere`. A plan it is given has no `workers`, `workersMore`, `noteShare`, `unsaved` or `comments`. All other calls on plans and a project's diagrams are Window. In the log of a run whose project's plans it may not read, by whatever call or stream gives that, each call of the four plan tools has the arguments `{"notShown": "…"}` and a sentence in the place of its result, its question and the answer.

A call named elsewhere on this page and in none of these rows is not built: `settings/describe`, `stored`, `model`, `setModel`, `export`, `import` and `confirmImport`, `allowedModels/add` and `remove`, `roles/add`, `remove`, `rename`, `bind` and `unbind`, `collections/add`, `indexes/configs`. A2A's calls for push notifications, `SendStreamingMessage` and `GetExtendedAgentCard` are in the table, each answering with the error A2A gives it. **Step 9 (noted on 2026-12-13):** `settings/export`, `settings/import` and `settings/confirmImport` are built, and `settings/imports` with them; the others named here are still not.

The third class is how two decisions are kept: hosts are added and changed in the window only ([C24, C26](open-questions-before-development.md)), and an import's policy values are confirmed in the window only. `kind` is a claim, so this is a guard against a script's accident, not a boundary; a command the agent started is marked and can call none of them. A refused call gets `ClientNotPermittedError`: to a marked client with `data.reason` `marked`, checked first; to another kind than `window` with no `data`.

**Added on 2026-12-04 ([WP-150](development/step-6.md#wp-150-the-server-list)):** the `servers/*` calls. A secret environment value or header goes in once, as `{"secret": "<value>"}`, and is answered only as `{"secret": true}`; `{"secret": true}` in a change keeps the value kept. `servers/update` answers `{server, reset}`, `reset` true when S21 removed what the server had earned. A server not found is `ServerNotFoundError` (-32069). Each change is told as `notifications/servers/list_changed` with `serverIds`. **Added on 2026-12-05 (WP-158):** when what `tools/list` gives for a server changes (accepted, switched, removed, its list read again), `notifications/tools/list_changed` with `serverIds`; `tools/list` entries of an outside tool carry `outside: {serverId, server, tool, readOnly}`.

#### Rules they share, beyond the conventions above

- **Every call answers within a time limit.** Anything that may take longer than about 10 seconds is a job, below.
- **No call takes or returns a file path** ([Bytes](#bytes)). A file goes in through `artifacts/write` and is named by its id.
- **No call returns a key.** A host says only whether it has one.
- **A client never runs its own code in the daemon.** Today the window hands functions to `services.control.submit` and `storage.submit`, and waits with `storage.after_pending_writes`. Each such function becomes one named call. The daemon answers a call after its write is stored, so there is nothing to wait for.
- **Times** are ISO 8601 in UTC, as in A2A. **Ids** are the stored ids, as text.
- **A write names what it expected** where two clients could collide: `expectedRevision` on a draft, as today.

#### Sessions

**Added on 2026-12-03** (WP-105, decided by the user): a `SendMessage` that starts a run may carry `sessionSettings` in the message's metadata, `message.metadata[EXT].sessionSettings`, beside `draft`: a session's settings, checked as `sessions/update` checks `settings`. It is taken only when the send makes its session (no `contextId`, or one no session has); it is that run's session layer from its start and is stored as the new session's settings in the run start's transaction. For a session there already, on a steer or an answer, or malformed, it is `InvalidParams`. It is kept neither in the stored message nor in the run's record. Why: no session exists before its first run, and a run fixes its settings as it starts, so a new tab's choices could not otherwise reach its first run.

| Call | Class | Parameters | Result | Then |
| --- | --- | --- | --- | --- |
| `sessions/overview` | Read | `query?`, `expanded?` (section names), `kinds?` | `sections`: each a name, a count and its first sessions. One read snapshot, so the sidebar's parts agree. | |
| `sessions/list` | Read | `kinds?`, `pinned?`, `origin?`, `cursor?`, `limit?` | `sessions`, `nextCursor` | |
| `sessions/get` **built** | Read | `contextId` | The session: `kind`, `title`, `isPinned`, `origin`, `settings`, times. Null for none. | |
| `sessions/read` **built** | Read | `contextId`, `limit?`, `before?` | `runs`: a page from the end, oldest first, each with its `ordinal` and `events`. `before`: the cursor of the page before. | |
| `sessions/search` | Read | `query`, `contextId?`, `cursor?` | `hits`: session, run, message, a snippet. With `contextId` it is find-in-session. | |
| `sessions/update` | Write | `contextId`, any of `title`, `isPinned`, `settings`, `settingsChange`, `origin` (from `cli` to `window` only, since WP-88; from `quick` too, by a window, since WP-208). `settingsChange` (**added on 2026-12-03**, WP-105): an object of parts (`request`, `overrides`, `allowedModels`, `roles`), each value replacing that part and null removing it, in one transaction, the parts not named kept; given with `settings` it is refused. | The session | `notifications/sessions/list_changed` |
| `sessions/delete` **built** | Write | `contextId` | | The same; its streams end `deleted` |
| `sessions/deleteAll` | Window | `kinds?` | The count | The same |
| `sessions/export` | Write (Read as drafted; corrected on 2026-12-02 to the build, WP-53: it stores a text) | `contextId`, `format` (`markdown`, `json`) | `artifactId` of the exported text. Its images are named in it by artifact id. | **Step 9 (noted on 2026-12-13):** `markdown` has current turns only; `json` has every message, one of a replaced turn carrying `"replacedBy"` ([WP-225](development/step-9.md#wp-225-replaced-turns-in-the-chat-and-the-export)). |
| `runs/get` **built** | Read | `taskId` | The run's row | |
| `events/read` **built** | Read | `taskId`, `after?` | The stored events after a sequence | |

- **There is no `sessions/create`.** A `SendMessage` with an unknown `contextId` makes the session, as built. A tab with nothing sent yet is a draft.
- **Removing empty sessions** is the daemon's own tidying, not a call.
- `sessions/overview` is new; the names fixed before had only `sessions/list`.

#### Drafts

| Call | Class | Parameters | Result |
| --- | --- | --- | --- |
| `drafts/list` | Read | `cursor?`, `limit?` | `drafts`, `nextCursor` |
| `drafts/get` | Read | `id` | The draft: `mode`, `contextId?`, its text and settings, `attachments` as artifact ids, `revision`. Null for none. |
| `drafts/save` | Write | The draft, `expectedRevision?` | `id`, `revision` |
| `drafts/delete` | Write | `id`, `expectedRevision?` | |

A draft's images are stored first with `artifacts/write`. Nothing is announced: a draft belongs to one tab.

#### Artifacts

As in [Bytes](#bytes). `artifacts/read` (Read): `artifactId`, `offset?`, `length?`; returns `mediaType`, `size`, `sha256` and `data` as base64. `artifacts/write` (Write): `mediaType`, `data`, `kind?`, and `contextId` or `draftId`; returns `artifactId` and its `url`. A missing or damaged file is an error of its own, since the store tells the two apart.

#### Hosts

| Call | Class | Parameters | Result | Then |
| --- | --- | --- | --- | --- |
| `hosts/list` | Read | | `hosts`: each `id`, `name`, `shortName`, `provider`, `url`, `isDefault`, `paid`, `hasKey`, `keyForSessionOnly`. And `keyring`: `available`, `locked` or `absent`. | |
| `hosts/get` | Read | `id` | The host, with `capabilities`: what its type can be sent. | |
| `hosts/test` | Read | `id`, or `provider`, `url` and `apiKey?` for one not yet saved | `ok`, `version?`, `error?` | |
| `hosts/add` | Window | `name`, `url`, `provider`, `apiKey?`, `sessionOnly?`, `isDefault?`, `shortName?`, `paid?` | The host | `notifications/hosts/list_changed` |
| `hosts/update` | Window | `id` and any of the same, or `clearKey` | The host, with `keyRemoved`: true where the address was changed to another origin (scheme, host name or port; case aside, a default port equal to none) and the key it had was removed for that, no new one being given (WP-223, 2026-12-12). A change of path alone keeps the key. | The same |
| `hosts/delete` | Window | `id` | | The same |

- **A key crosses the socket once, inwards,** in `hosts/add` or `hosts/update`. The socket is the user's alone and the daemon is not dumpable.
- `hosts/test` with a key not yet saved is the one Read call that carries a secret. It stores nothing.
- **ChatGPT (WP-387, 2026-12-27).** A host record may include `sessionGeneration`, a counter local to the daemon. It distinguishes model lists and details before and after a session changes. It grants no permission. For this provider `hosts/test` reads the visible models without submitting a prompt. A failed test or an unfinished reply may carry `providerError` with `status`, `shape`, `code`, `param`, `type`, `requestId`, the recovery action and any token counts supplied. Unknown fields can be null. A usage limit points to [Manage usage](https://chatgpt.com/settings/usage). No token, server prose or authorization URL travels in these diagnostics.
- **ChatGPT plan operations (WP-389, 2026-12-27).** A window explicitly choosing a registration sends `plans/prepare` with `hostId` and `action` (`list` with an optional `refresh`, `get` with a `model`, or `test`). The reply gives `operationId`, `hostId`, session `generation`, `action` and the model if supplied. For inference a private `notifications/plans/ask` goes to the initiating connection, with the same fields, `taskId` and the resolved `model`. The action is `chat`, `agent`, `recipe`, `compact`, `tool`, `summary` or `subagent`. The question can arrive before the task reply. It is never broadcast or saved.
- That connection has two minutes to send `plans/answer` once with that `operationId` and a `decision` of `allow` or `decline`. Only a task can have `afterClose` (default false). An allowed discovery returns the corresponding `models/list`, `models/get` or `hosts/test` result. Other answers return `{}`. The daemon binds a grant to the registration and action and checks again before sending. Another registration needs its own decision. An ordinary tool approval carries no authority to add a registration. A pause or daemon restart requires fresh permission. Peer credentials identify a local user. They cannot attest that another program of that user displayed the question.
- **Connecting a ChatGPT host (WP-390, 2026-12-27).** Six window calls use secret-parameter handling. `hosts/status` takes `id` and returns a local registration `label`, session `generation`, `status`, `plan` and `limited`. Only an explicit `check: true` reads the keyring. A saved marker after a restart says `signedIn` with `plan` where plan use was granted when last looked at (since 2026-12-28), else `unchecked`. Other states include `out`, `pending`, `waiting`, `signedIn`, `cleanup`, `reconnect` and `invalidClient`. A signed-in identity may still have plan use off. The label distinguishes named registrations locally. It is separate from `hasKey`.
- `hosts/signIn` takes `id`, `generation` and `consent` and gives the initiating connection an `attemptId` and a single-use browser address in `opens`. Only that connection may use `id` and `attemptId` to call `hosts/finishSignIn` (the same fields as status, plus `welcome` for first plan use) or `hosts/giveUpSignIn` (empty result). Disconnect cancels a pending attempt. `hosts/signOut` takes `id` and `generation` and gives `revoked` for confirmation of remote revocation. Local cleanup is separate. `hosts/reviewUsage` takes the same two fields and clears a local pause with no automatic retry. A host change notice identifies the host only. An agent can identify a separate planner with `action: planner`. A task may ask privately about an unchecked registration after restart. Declining it entails no token lookup.
- **Plan use allowed once (WP-409, 2026-12-28).** A registration signed in with plan use has two values, kept with the sign-in in its marker file and in no setting, export or import: `ask` (whether a question goes before each use; true for a marker of an older build, false after a new sign-in) and `afterClose` (whether a run that was not asked about goes on after its window closes; false at first). `hosts/status` and the other results that give a registration's state carry both. `hosts/planUse` (Window, secret-parameter handling) takes `id`, `generation` and at least one of `ask` and `afterClose`, and returns that state; any connection that is not a present window is refused before anything is read, and so is a registration signed out, without plan use or with another `generation`. `notifications/hosts/list_changed` follows, and the model lists are kept. Where `ask` is false and the task's connection is a window, the daemon sends no `notifications/plans/ask`: it makes the permission as an answer would, with `afterClose` from the registration (never for Quick Ask), after the same checks, and sends that connection the private `notifications/plans/use` with `taskId`, `hostId`, `generation`, `model` and `action` (the values of the question's). The two values are read when a task begins or is run on, and a change reaches no task under way. A command's connection is asked whatever `ask` says, and every caller refused before is refused. `plans/ending` (Window, no parameters) returns `taskIds`: the caller's tasks at work that use a plan and are cancelled when its connection closes.
- **Interactive commands (WP-391, 2026-12-27).** A command can use `plans/prepare` for a named `list` or `test` with the host’s current `generation`. The daemon filters the catalogue by the command profile. A main window registers to answer commands by sending `plans/prepare` with `action: listen`, receiving `{}`. Chat, agent and prompt recipe tasks ask on the initiating command connection with `canAnswer` or on one listening window with `askWindow`. The private question adds `command: true` and `hostName`. The selected responder alone may answer, without `afterClose`. The command remains the owner and disconnect ends plan use. The two calls are writes. Marked clients and outside clients have no access to a plan.
- **Search on a ChatGPT plan (WP-392, 2026-12-27).** Eligible models report `web_search`. The run’s ordinary Network permission is separate from `plans/answer`. The reply’s end can carry `webSources` and `citations` under Tureen’s metadata key. A web citation has `start`, `end`, `web: true`, `title`, `url` and empty `text`. Each reported search, including a failure, is recorded as one hosted tool call with a result. An opened page is a result, with no additional call. A reply can exceed the run’s remaining count. No per-request limit goes to this host.
- **Quick Ask on a ChatGPT plan (WP-393, 2026-12-27).** The chat request carries `quick: true`, `quickProvider` and, for ChatGPT, the displayed `quickGeneration`. The daemon checks the resolved setting, target and registration. A bare `quick` flag grants nothing. Only the initiating window can answer the private `notifications/plans/ask` with `action: quick` and the matching task ID. An answer with `afterClose` is refused. Each text question or retry has its own operation. Moving the session to the history carries no permission into the next turn.

#### Models

| Call | Class | Parameters | Result | Then |
| --- | --- | --- | --- | --- |
| `models/list` | Read | `hostId`, `kind` (`chat`, `decision`, `image`, `embedding`), `refresh?` | `models`: the server's entries | |
| `models/get` | Read | `hostId`, `model` | Its details, its `capabilities`, whether it is `busy`, and `usedBy`: the collections it has embedded | |
| `models/resolve` | Read | `model` (`{host, name}`, the host by id, name or short name) or `role`; `kind?` | `hostId`, `model`. Added in WP-87 ([as built](#as-built-on-2026-12-02-wp-87-modelsresolve-and-a-rejections-code)). | |
| `models/running` | Read | `hostId` | The loaded models, each with `busy` | |
| `models/unload` | Write | `hostId`, `model` | | `notifications/models/list_changed` |
| `models/pull` | Write | `hostId`, `model`, `insecure?` | `jobId` | The job's notices, then the same |
| `models/delete` | Window | `hostId`, `model`, `withEmbeddings?` | | The same |

- **Reserving a model** before deleting or unloading it, which the window does today, is done inside the call. A busy model is refused with an error that says what is using it.
- **The window keeps a copy** of what `models/get` returned, as `ModelCatalog` does today, and drops it on the notice.

#### Collections, documents and indexes

The names fixed before had `collections/` only. Two nouns are added, since documents and their indexes are read on their own.

| Call | Class | Parameters | Result |
| --- | --- | --- | --- |
| `collections/list` | Read | | `collections`, each with its embedding model, host and counts |
| `collections/get` | Read | `id` | The collection and its documents |
| `collections/create` | Write | `name`, `hostId`, `model`, `config`, `chunkSize?`, `overlap?`, `documentIds?` | `id`, and `jobId` when there is something to build |
| `collections/update` | Write | `id`, `name?`, `hostId?` | The collection |
| `collections/add` | Write | `id`, `documentIds` | `jobId` |
| `collections/remove` | Write | `id`, `documentId` | |
| `collections/build` | Write | `id`, `documentIds?` | `jobId` |
| `collections/delete` | Write | `id` | |
| `collections/search` | Read | `options` (the collections, how many, the threshold), `query` | A retrieval snapshot: the hits, each with its text or its image's `mediaId` |
| `documents/list` | Read | `collectionId?`, `ungrouped?`, `cursor?` | `documents`, `nextCursor` |
| `documents/get` | Read | `id`, `page?` | The document, a page of its text, and the collections that hold it |
| `documents/import` | Write | `artifactId`, `filename`, `collectionId?`, `caption?` | `jobId`. The file is read and split in the daemon. |
| `documents/fetch` | Window (Write as drafted; corrected on 2026-12-02 to the build, WP-55: it makes a request to an address the caller names) | `url`, the selector options | `jobId`; the job's result is a preview: title, text, and what was there before |
| `documents/saveWeb` | Write | The preview's id, `collectionId`, `expected?` | `id`, and `jobId` to index it |
| `documents/update` | Write | `id`, `title?`, `caption?` | The document |
| `documents/delete` | Write | `id` | |
| `documents/media` | Read | `mediaId`, `offset?`, `length?` | Bytes, as `artifacts/read` |
| `indexes/list` | Read | `documentId?`, `collectionId?` | `indexes`, each with its configuration and state |
| `indexes/configs` | Read | | The embedding configurations in use |
| `indexes/create` | Write | `documentId`, `hostId`, `model`, `config`, `chunkSize?`, `overlap?`, `replacing?` | `jobId` |
| `indexes/delete` | Write | `id` | |
| `indexes/chunks` | Read | `indexId`, `cursor?`, `limit?` | A page of chunks, and the count |
| `indexes/vector` | Read | `chunkId` | The vector |

Each write is followed by `notifications/collections/list_changed`, which stands for today's `knowledge.listeners`.

**A document's image is not an artifact.** It is kept in the knowledge tables today and stays there, so it has a call of its own. Whether it should become an artifact is a question for after the move.

#### Jobs

A model pull, a build, an index, an import and a web fetch are jobs, as they are in `KnowledgeService.jobs` today. **Proposed: they stay jobs and do not become runs.** None talks to a model in turns, asks an approval or makes an artifact.

| Call | Class | Parameters | Result |
| --- | --- | --- | --- |
| `jobs/list` | Read | | `jobs`: each `id`, `kind`, `title`, `state`, `done`, `total`, `hostId?`, `model?`, what it works on, `error?`, `errorData?`, `result?`, `createdAt` |
| `jobs/get` | Read | `id` | The job |
| `jobs/cancel` | Write | `id` | |

`notifications/jobs/progress` carries `id`, `done`, `total` and `state`, no oftener than every 100 ms. `notifications/jobs/list_changed` says one began or ended. A finished job is kept until the daemon stops. A job is not stored: a daemon that restarts has none, and a build begun is found unfinished by its index's state, as today.

#### Settings

The store is built (`src/settings_store.py`); these are its methods as calls.

| Call | Class | Parameters | Result | Then |
| --- | --- | --- | --- | --- |
| `settings/describe` | Read | | The descriptors: every key, its type, default, layers and help | |
| `settings/get` | Read | `key?`, `profile`, `contextId?` | For each key its `value` and the `layer` that supplied it | |
| `settings/stored` | Read | `key?` | The stored rows, each with how and when it was last set | |
| `settings/set` | Window | `key`, `value`, `profile?` | Whether it changed | `notifications/settings/changed` |
| `settings/clear` | Window | `key`, `profile?` | | The same |
| `settings/model` | Read | `hostId`, `model`, `key?` | A model's own values | |
| `settings/setModel` | Window | `hostId`, `model`, `key`, `value` (null clears) | | The same |
| `allowedModels/list` **built** (WP-105) | Read | `profile?`, `contextId?` | `allowed` (the profile's), `applies` (narrowed by the session's), `own?` (the session's, or null). An entry is `{hostId: null, model: null}`, or `{hostId, model}` with `model` null for the whole host. | |
| `allowedModels/set` **built** (WP-105) | Window for a profile; Write with `contextId` | `models` (entries; null removes a session's narrowing and is refused for a profile), `profile?`, `contextId?` | `changed` | The settings' change, or the sessions' |
| `allowedModels/add`, `allowedModels/remove` (not built) | Window | `profile`, `hostId?`, `model?` | | The same |
| `roles/list` **built** (WP-105) | Read | `profile?`, `contextId?` | `roles`: each `name`, `kind`, `builtin`, `binding` (`{hostId, model}` or null), `applies` (with its `layer`: `global`, `session`, `recipe`, `request`; or null), and `own` with a `contextId` | |
| `roles/set`, `roles/clear` **built** (WP-105) | Window for a profile; Write with `contextId` | `name`, `hostId` and `model` (set), `contextId?`, `profile?` | `changed`. With a `contextId` the binding is checked against the profile the session's runs get, by its kind, and a `profile` given is ignored. A role there is not, a host there is not, a model not allowed, or of the wrong kind where the host's list is held, is refused in words. | The same |
| `roles/add`, `roles/remove`, `roles/rename`, `roles/bind`, `roles/unbind` | Window | As the store's methods | | The same |
| `settings/export` | Read | None | `artifactId`, `mediaType` (`application/json`) and `size` of the settings file ([decided on 2026-11-28](decisions/settings-storage.md#still-open); **built in WP-227**, `src/settings_file.py`, its schema `src/engine/schema/settings-file.schema.json`). The artifact is let go once read, as `sessions/export`'s | |
| `settings/import` | Write | `artifactId`, `filename` | `applied`: the plain values set. `waiting`: the policy values not yet applied, each with what it would change. `importId`. | The same |
| `settings/confirmImport` | Window | `importId`, `accept` (which of those waiting) | What was applied | The same |
| `settings/imports` | Window | None | **Added in WP-228 (2026-12-12).** `imports`: each waiting import as `{importId, filename, at, applied, waiting}`, its changes worked out against the stores now | |
| | | | **As built in WP-228 (2026-12-12):** `settings/import` answers `applied`, `waiting` (each an `ImportChange`: `id`, `kind`, `action`, `named`, `now`, `becomes`, `importable`, and `reason`, `notes`, `needs` where they apply) and `importId` (null when nothing waits); `settings/confirmImport` answers `applied`, `refused` (`id`, `reason`) and `unchanged`. Errors `-32072` (a file refused, `data.field`; or no room, `data.reason: waiting`) and `-32073` (no such waiting import). `notifications/settings/import_waiting` (`importId`, `filename`, `waiting`: a count) goes to window connections. See [step 9](development/step-9.md#wp-228-import-what-is-applied-and-what-waits). | |

- **A session's own settings** are set with `sessions/update`, and checked by the store as it does today.
- **A host's short name and whether it is paid** are set with `hosts/update`.
- **Remembered approval rules** have no calls here. They are written with the tool policy, in step 2. Written on 2026-11-30, [below](#proposed-on-2026-11-30-for-step-2).
- **A waiting import is kept until the daemon stops.** The window shows it when it next has focus. **Step 9 (noted on 2026-12-13):** in memory, eight at most (a ninth is refused before anything is applied), until confirmed, dismissed with `accept: []` or the daemon stops; it does not keep the daemon alive ([left open](development/step-9.md#left-open), row 23). The window opens the dialog at once for its own import; for another client's it shows a toast with **Review…** and a row in Preferences.

#### Proposed on 2026-11-30, for step 2

The calls [step 2's packages](development/step-2.md) add. **Tureen. Proposed,** mine; the user decided that rules are shown and removable in Preferences, and that a site can be remembered.

| Call | Class | Parameters | Result | Then |
| --- | --- | --- | --- | --- |
| `rules/list` | Read | `kind?`, `profile?` | Each rule: `id`, `kind`, `effect`, `profile`, what it names (`tool` with `hostId` and `model`, or `serverId`, or `prefix`, or `site`), how it arrived, when it was added and last used | |
| `rules/delete` | Window | `id` | | `notifications/settings/changed`, naming the rules |
| `tools/list` | Read | `contextId?` | Tureen's tools in MCP's shape: `name`, `title`, `description`, `inputSchema` | |

**As built (WP-61, 2026-11-30).** `rules/list` takes `kind?` and `profile?` (the stored `''` or `mcp`) and gives `rules`; a rule has `id` (text), `kind`, `effect`, `profile`, what its kind names (`tool` with `hostId` and `model`, either both or null; `tool` with `serverId`; `prefix`, a list of words; `tool` with `site`), `addedBy`, `addedRef`, `addedProfile`, `addedAt`, `lastUsedAt`. `rules/delete` gives `deleted`, false for an id not there. A change sends `notifications/settings/changed` with `rules` (ids) in place of `keys`; a notice has one or the other. Marking a rule used sends nothing.

- **No call adds a rule.** A rule is made by an answer to an approval, by an import that the window confirms, or later by Preferences.
- **A tool's class is not in `tools/list`,** since it is given for each call.
- **Calling a tool** is a run of kind `tool`, started with `SendMessage` like any other; its request is `name` and `arguments`.

Two option ids are added to those [permitted](#the-answers-permitted):

| Tureen's answer | Id | Kind | Notes |
| --- | --- | --- | --- |
| Always, for this tool and model | `allow_always` | `allow_always` | Writes a `tool` rule. |
| Always, for this site | `allow_site` | `allow_always` | Writes a `site` rule. Offered by `fetch_url` only, and never for a private, local or link-local address, which is offered once or no. |

In a chat tab "for this run" covers the turn, since a chat's run is one turn.

**As built (WP-64, 2026-11-30): what the executor asks.**

- **An approval** is an interrupt with the reason `tureen:approval` and the call's `toolCallId`. Under Tureen's key its metadata has `risk`, `options`, and the facts of the call asked about: `asker: "executor"`, `tool`, `alwaysAsk`, and `site`, `hostId`, `model` where the call has them. A later stretch takes the answer up from these, and a call whose risk, worked out again, no longer has them is asked again and not run.
- **Every interrupt the executor asks with, in a run that has a calling model,** keeps `resultBytes` under Tureen's key (WP-278, 2026-12-20): the bytes the round's results are measured by, worked out from the model's context and the run's `agent.result_share` and `agent.max_result_tokens`. The stretch that takes the calls up measures by it, with no host asked; an interrupt written before has none, and its calls are measured at the fixed 16 KiB. A `tool` run and an outside client's call have none. Beside it, `contextKnown: true` where the figure follows a context the model is known to be loaded with (WP-279): the file tools then follow the figure, and keep their own caps where it is absent.
- **Option ids:** `allow_once`, `allow_run`, `allow_always` or (for a call that reaches a site) `allow_site`, `reject_once`, `reject_always`; an always-ask call is offered `allow_once` and `reject_once`. An answer outside the interrupt's schema is refused by the engine.
- **A limit** is one interrupt with the reason `tureen:limit` and no `toolCallId`. Its metadata has `asker`, `options`, `limit` (`key`, `value`, `raised`, `over`, `raise`) and `calls`, the ids of the calls that wait on it. Its options are `limit_raise` (kind `allow_once`: the limit's value again in calls; for the budget, what is over plus the budget again) and `limit_finish` (kind `reject_once`). With nobody to ask, or a limit of no calls, nothing is asked and the calls are refused at once.
- **A stretch may end with both:** an approval for each asked call, in call order, then the limit's. The run then waits in `TASK_STATE_AUTH_REQUIRED`.
- **A result's metadata** says how its call ended: `ending` (`ok`, `error`, `refused`, `invalid`, `cancelled`), `code` (`deny`, `model`, `chat`, `nobody`, `switched_off`, `rejected`, `unanswered`, `limit`, `unknown`, `malformed`, `arguments`, `raised`, `not_a_result`, `risk`), `allowedBy` (`setting`, `rule`, `answer`), `answer` (the option chosen), `risk`, `site`, and what the tool gave (`structured` and `content` parts when small, `host`, `model`, `cost`, `elapsedSeconds`, `artifact`). The engine's own closing results say `cancelled` or `error` too.
- **A call's start** has, under Tureen's key, `call` (the model's own call, as a chat keeps it) and `round` (a mark shared by the calls of one reply).
- **The engine ends a stretch one way,** to ask or to leave calls to the user, never both. A chat that mixes Tureen's tools and the user's writes the user's calls only once the executor's round is complete (WP-70).

#### Proposed on 2026-12-01, for step 3

What [step 3's packages](development/step-3.md) add. **Tureen. Proposed,** mine; the behaviour each serves was decided by the user that day.

| What | Where | Rule |
| --- | --- | --- |
| `canAnswer` | A field of any request record | True says a person at a terminal will answer this run's approvals. Taken only from a client of kind `command`; refused from any other. Without it the `cli` profile has nobody to ask, as built. |
| `yes` | A field of any request record | A list of risk classes not to ask about in this run: `paid`, `read`, `write`, `network`. Taken only from a client of kind `command`. Any other class rejects the request. |
| The typed call | Nothing is sent | The daemon marks the one call of a `tool` run that an unmarked `command` client started. The policy does not ask about it. Fixed refusals, allowed models, `deny` rules and limits hold; an always-ask call still asks. Not so for the `mcp` profile. **As built:** only the first call equal to the request's name and arguments, and only when its class is `paid`, `network` or `read`. |
| `daemon/exit` from a command | The call as built, Window class | Also granted to an unmarked `command` client of a later version when no other client counts and no run is working or waiting. A refusal says which held. **As built:** the call is of the Write class with its own check of kind, and a job at work is in the way too. |
| `origin` in `sessions/update` | Write | Only from `cli` to `window`. This is `--save`. |
| `sessions/list` with `origin: "cli"` | Read | Lists `tool` sessions too, which no other listing shows. |
| The sweep | No call | At its start and once a day the daemon deletes sessions of origin `cli` or `mcp`, and `tool` sessions, older than `activity.keep_days`. Never one with a run working or waiting. Clients are told as for any deletion. **As built:** 2 s after the daemon serves, then daily, 100 a pass, and never a session saved to the history. |

A terminal's answers use the option ids as built: `allow_once`, `allow_run`, `reject_once`. It sends no `allow_always` and no `reject_always`, and the daemon offers neither to a run of the `cli` profile.

**Built in step 3** as the rows say, with the differences marked; a field the table does not have, `keep`, came with WP-88. What was built is gathered in [As built in step 3](#as-built-in-step-3-2026-12-02-the-command-line) and the two sections before it.

#### Proposed on 2026-12-02, for step 4

What [step 4's packages](development/step-4.md) add. **Tureen. Proposed,** mine; the behaviour each serves was decided by the user that day, except where a row says "not asked".

| What | Proposed | Package |
| --- | --- | --- |
| A run's profile | A run of kind `agent` or `recipe` from a `window` client has the profile `agent`; from a `command` client, `cli`. The daemon sets it; a client cannot. Not asked. | WP-100 |
| Turns | `limits.max_turns` counts requests to the orchestrator. Reaching it is a `tureen:limit` interrupt with the built options. | WP-100 |
| A stuck run | Ends completed, with `stuck` and the rule named in its metadata, as a limit that is not raised does. | WP-101 |
| `tools/list` with `contextId` | Lists that session's tool set. | WP-102 |
| A role with no binding | A `tureen:question` interrupt; the answer is a host, a model and whether to remember it for the run or the session. | WP-105 |
| `roles/list`, `roles/set`, `roles/clear`, `allowedModels/list`, `allowedModels/set` | Listing is Read. Setting a profile's value is Window; a session's own is Write. | WP-105 |
| A summary | A `CUSTOM` event named `io.github.jackrabbithanna.Tureen:summary` (**corrected on 2026-12-04**: a custom event's name begins with the app's id), with the summary's `text`, its `reason`, the earlier `runs` and the range of this run's `sequence` numbers the model no longer sees (`from`, `through`), what it covered itself, and its figures. Built: [step 4's WP-107](development/step-4.md#wp-107-summarising). | WP-107 |
| Who may answer | An answer to a waiting run is taken from a `window` client or from the connection that started the run. Decided. | WP-108 |
| `askWindow` | A request field taken from a `command` client only: a run with no terminal waits for a window's answer until the question's expiry. | WP-108 |
| `askClient` | A request field taken for a run of the `mcp` profile only (the daemon's own MCP server, in process): the outside client asks its own user the run's approval. **Added on 2026-12-04 (step 5, WP-137).** | WP-137 |
| The daemon's life | An open question that has not expired keeps the daemon up. Decided. | WP-108 |
| `recipes/list`, `recipes/get`, `recipes/check` | Read. | WP-113 |
| `recipes/put`, `recipes/delete`, `recipes/import` | Write. | WP-113 |
| A `recipe` request | Names a stored recipe or carries a checked document, with the variables' values; a file variable is sent as bytes. | WP-114 |

**As built in step 4 (2026-12-04),** row by row ([as built](#as-built-in-step-4-2026-12-04-the-agents-run)): the profile, built, but given to any sender of profile `tab` (a window, and the `notification` and `search` kinds), not a window alone; turns, built, a retry and a nudge each a turn; a stuck run, built, `stuck` naming one of four rules; `tools/list` with `contextId`, built, with `preset` too; a role with no binding, built (`remember` `run` or `session`), not for `orchestrator` itself; the role and allowed-model calls, built with those classes, a profile's set Window and a session's Write; the summary, built as corrected; who may answer, built, refusal `notYours`; `askWindow`, built; the daemon's life, built, with a question closed at once when nobody can be told; the recipe calls and the `recipe` request, built ([WP-113](#as-built-on-2026-12-04-wp-113-recipes), [WP-114](#as-built-on-2026-12-04-wp-114-a-recipes-run)), a file variable sent as a part of the message (`attachment#k`).

#### Proposed on 2026-12-04, for step 5

What [step 5's packages](development/step-5.md) add to the engine's side. **Tureen. Proposed,** mine; the behaviour each serves was decided by the user that day.

| What | Proposed | Package |
| --- | --- | --- |
| The bridge's first line | One line that says the connection is MCP; the engine's handshake is then not read. | WP-130 |
| `kind: 'mcp'` in `initialize` | Refused. | WP-131 |
| A marked MCP connection | May `initialize` and list tools; every call is refused. | WP-131 |
| A session's settings | Taken from a window for any session, from a command for a session of origin `cli`. Decided. | WP-131 |
| An MCP session | One Tureen session of origin `mcp` for each connection; calls run one after another. | WP-133 |
| `sessions/update`, origin | `mcp` to `window`, as `cli` to `window`. | WP-138 |
| `activity.keep_days` | Read for both origins. | WP-138 |

#### Proposed on 2026-12-04, for step 6

What [step 6's packages](development/step-6.md) add to the engine's side. **Tureen. Proposed,** mine; the behaviour each serves was decided by the user that day.

| What | Proposed | Package |
| --- | --- | --- |
| `servers/list`, `servers/get` | Any client. A secret's value is never in an answer. | WP-150 |
| `servers/add`, `servers/update`, `servers/remove` | An unmarked window only. | WP-150 |
| `servers/test`, and accepting a server's tools | An unmarked window only; the test is a task that can be cancelled. | WP-156 |
| The tool list changed | An event to every window, so panels read `tools/list` again. | WP-158 |
| A server's question | A run waits on an interrupt of a kind of its own, beside the approval, with its own answer shape; written here before WP-159's code. | WP-159 |

#### Proposed on 2026-12-05, for step 7

What [step 7's packages](development/step-7.md) add to the engine's side. **Tureen. Proposed,** mine; the behaviour each serves was decided by the user that day.

| What | Proposed | Package |
| --- | --- | --- |
| `folders/list` | Any client. | WP-171 |
| `folders/add`, `folders/update`, `folders/remove` | An unmarked window only. | WP-171 |
| The `agent` request's `folder` | Read; it is the run's working folder. `environment` stays unread. | WP-171 |
| A session's working and allowed folders | Session settings, changed as decided for step 5: by a window, or by a command for a command's session. | WP-171 |
| A question's facts | A path with its diff, or a command with where it runs and the prefix a rule would cover. | WP-172, WP-174, WP-177 |
| A command's output while it runs | An activity that replaces the last, at most twice a second. | WP-175 |
| `changes/list`, `changes/revert` | A run's kept file changes; revert from a window, or from a command for a command's session. | WP-174 |
| `modelSettings/get`, `modelSettings/set` | A model's own settings (`edit_format`); set from a window. **Added on 2026-12-05,** not in this page before. | WP-181 |

#### What is not a plain call

| Today | Becomes |
| --- | --- |
| A function handed to `services.control.submit` or `storage.submit` | A named call. Each one in `model_manager.py`, `host_manager.py` and `widgets/knowledge_view.py` has to be found and named when its package is built; this pass named the ones that reach the stores. |
| `storage.after_pending_writes` | Nothing. A call answers after its write. |
| `knowledge.listeners`, `storage.hosts_changed` | Notices. |
| `services.models.reserve` and `reserved` | Inside `models/delete` and `models/unload`. |
| `catalog.cached_details`, read while drawing | The window's own copy of `models/get`. |
| `credentials.has_session` | `keyForSessionOnly` on a host. |
| `storage.create_chat`, `cleanup_empty_chats` | No call: a session is made by its first message. |
| `storage.moved_session`, `moved_session_ids` | Gone with stage 4. |
| The export dialog reading a snapshot and formatting it | `sessions/export`; the window saves the artifact where the user chose. |

#### Not settled by this pass

1. **Whether the Window class is wanted,** or whether Write is enough and the command simply offers no such subcommand.
2. **Error codes.** Each group needs a few of its own (a busy model, a host that does not answer, a document too long for its model). They are numbered when the calls are built.
3. **The exact fields of each record.** The tables name what a record holds, not its schema. A JSON Schema for each is written with its package and checked in tests, as the events are.
4. **`sessions/overview` against `sessions/list`:** whether one call with grouping would do.
5. **Whether retrieval (`collections/search`) is fast enough to be a call.** It embeds the query, which on a cold local model can take longer than 10 seconds.

## Walk-throughs

Each is written out by hand to see whether the protocol holds. `→` is client to daemon, `←` daemon to client. Events are shown bare, with their `sequence` in front; a dot marks a passing event. `gen` is the task's `generation`.

### 1. A chat turn, with thinking

```
→ SendMessage {message: "Why is the sky blue?", contextId: C, metadata[EXT]: {kind: chat, target, thinking: true}}
← result: task {id: T, contextId: C, status: SUBMITTED, generation: "2"}
→ events/subscribe {taskId: T}
                                              task → WORKING            gen 3
← 1  RUN_STARTED {threadId: C, runId: S1, protocolVersion: "1.0", input: {…}}
← 2  REASONING_START {messageId: r1}
← 3  REASONING_MESSAGE_START {messageId: r1, role: reasoning}
← .  REASONING_MESSAGE_CONTENT {messageId: r1, delta: "The user asks…"}   (many)
← 4  REASONING_MESSAGE_END {messageId: r1}
← 5  REASONING_END {messageId: r1}
← 6  TEXT_MESSAGE_START {messageId: m1, role: assistant}
← .  TEXT_MESSAGE_CONTENT {messageId: m1, delta: "Sunlight is…"}          (many)
← 7  TEXT_MESSAGE_END {messageId: m1}
← 8  RUN_FINISHED {threadId: C, runId: S1, outcome: {type: success}, usage: […]}
                                              artifact text#1 added     gen 4
                                              task → COMPLETED          gen 5
← response to events/subscribe
```

Holds. The task was created (generation 1) and took the client's message (2) before it was returned. What today's `StreamDelivery` batches every 50 ms is one `_CONTENT` event.

### 2. A chat turn whose tool call the user answers

Today's tool playground: the model calls a tool the user defined, and the user types the result.

```
← 1  RUN_STARTED {…, input: {tools: [{name: get_weather, …}]}}
← 2  TEXT_MESSAGE_START … 3 TEXT_MESSAGE_END
← 4  TOOL_CALL_START {toolCallId: c1, toolCallName: get_weather, parentMessageId: m1}
← .  TOOL_CALL_ARGS {toolCallId: c1, delta: "{\"city\":\"Leeds\"}"}
← 5  TOOL_CALL_END {toolCallId: c1}
← 6  RUN_FINISHED {outcome: {type: success, pendingToolCallIds: [c1]}}
                                              task → INPUT_REQUIRED
→ SendMessage {taskId: T, parts: [{mediaType: …tool-results+json, data: [{id, role: tool, toolCallId: c1, content: "14°C, rain"}]}], ifGenerationMatch}
                                              task → WORKING
← 7  RUN_STARTED {runId: S2, input: {messages: [the tool message]}}
← 8  TOOL_CALL_RESULT {messageId: t1, toolCallId: c1, content: "14°C, rain"}
← 9  TEXT_MESSAGE_START … 10 TEXT_MESSAGE_END
← 11 RUN_FINISHED {outcome: {type: success}}
                                              task → COMPLETED
```

Holds, and better than today: the two requests of a tool round are one run. AG-UI has the application's tool result travel in the next request's messages, and does not say the agent then restates it as `TOOL_CALL_RESULT`. Event 8 is Tureen's addition (decided on 2026-11-27; register, 10): every tool call in the log has a result event after it, whoever supplied it.

### 3. A decision

No streaming today: one call, one whole answer.

```
→ SendMessage {message: {parts: [text to judge, then each image as a url part naming its artifact]},
               metadata[EXT]: {kind: decision, target: {hostId, model},
                               questions: {polite: {type: noul, instructions: "…"}}, stateMode: text}}
                                              task SUBMITTED; the message; task → WORKING
← 1  RUN_STARTED {input: {messages: [the user's message], forwardedProps: …}}
← 2  TOOL_CALL_START {toolCallId: c1, toolCallName: decide}
← .  TOOL_CALL_ARGS {toolCallId: c1, delta: "{\"questions\":{…}}"}
← 3  TOOL_CALL_END {toolCallId: c1}
← 4  TOOL_CALL_RESULT {messageId: t1, toolCallId: c1,
                       content: "{\"model\":…,\"answers\":{\"polite\":{\"type\":\"noul\",\"noul\":0.96}},\"usage\":{…}}"}
← 5  RUN_FINISHED {outcome: {type: success}, usage: [{provider, model, inputTokens, outputTokens, totalTokens}],
                   metadata[TUREEN]: {cost: {amount, currency}}}
                                              artifact decision#1 (a data part) added
                                              task → COMPLETED
```

**Corrected on 2026-11-28, when the decision type moved (WP-30).** The first version of this walk invented a shape for the questions and the answers. It now shows what a decision sends and what a host answers, checked that day against a real answer from `typesafe/jev-1.14` on OpenRouter:

- **Questions are an object keyed by name,** as the decision form builds them and System One takes them, with `stateMode` beside them. The text to judge is the message, not part of the record; images are parts of the message naming artifacts.
- **The result is the host's whole answer,** as it came: `model`, `answers` keyed by question name, `usage`, and whatever else the host adds (OpenRouter adds `id`, `provider` and cost details). The artifact's data part is the same object. Nothing is trimmed, so a host's new field is not lost.
- **`usage` names the model the host says answered** (`typesafe/jev-1.14-20261014`), which may be more exact than the one asked for. **The cost is there only when the host reports one.**
- **The ids are the run's own.** `c1` and `t1` stand for them here.
- **When it does not succeed.** Refused before the host is asked (a question that does not parse, a model with no decision capability): `RUN_STARTED`, `RUN_ERROR`. The host fails: the call's start and end, a `TOOL_CALL_RESULT` holding the error text, `RUN_ERROR`. Stopped: a `TOOL_CALL_RESULT` saying so, then `RUN_FINISHED` with the outcome `cancelled`. Rejected (the model is not allowed): no events; the task is made in `TASK_STATE_REJECTED` with the refusal as its status message.
- **The handle `decision#1` is the artifact's name in the task,** the same for every decision run; it has no row in `artifacts`. Conductor's `decision#n` across a run's steps is that package's to settle.

Holds, with a wrinkle. A decision is a tool call in Conductor, so it is drawn as one here too, even when it is the whole run. The answers are structured, and AG-UI's tool result is text or content parts with no part for JSON, so on the inside view they are a JSON string. The outside view has them properly, as a `data` part. A reader that wants the structure reads the artifact.

### 4. An image generation

```
← 1  RUN_STARTED
← 2  TOOL_CALL_START {toolCallId: c1, toolCallName: generate_image} … 3 TOOL_CALL_END
← 4  TOOL_CALL_RESULT {messageId: t1, toolCallId: c1, content: [
        {type: text, text: "Here is the lighthouse."},
        {type: image, source: {type: url, value: "tureen:artifact/A1", mimeType: image/png}}]}
← 5  RUN_FINISHED {outcome: {type: success}, metadata[TUREEN]: {cost: …}}
                                              artifact image#1 (id A1) added
→ artifacts/read {artifactId: A1}
← result: the bytes
```

Holds. The bytes are stored before event 4 is written, and the event names them ([Bytes](#bytes)).

**Corrected on 2026-11-28, when the image type moved (WP-31),** and checked that day against a real image from `recraft/recraft-v4.1-flash-v2` on OpenRouter:

- **The request's `options`** use the names the form and the hosts use (`aspect_ratio`, `n`, `output_format`). The prompt is the message's text and each reference a `url` part naming an artifact.
- **The call's arguments** are `{"prompt", "options"}`: the options as sent to the host, the model's defaults applied (PNG where the model lets the format be chosen), left out when there are none. They are what Tureen asked of the host, not conductor.md's `generate_image` input; a Conductor call becomes the request first.
- **Event 4** also carries `metadata[TUREEN].extra`: what the host answered beside its images (its own usage block, for one). The text part is there only when the host wrote text. Each image is stored as the type its bytes show, which may not be the type the host named.
- **Usage and cost** are on the closing event when the host reports them, and that event may be `RUN_ERROR`: a model that answers with text and no image has still been paid.
- **The task's artifact** has its own id; its part's URL names the stored artifact, and its name is the stored artifact's handle (`image#1`, numbered in the session).
- **A Stop after the host answered keeps the images, and the run ends completed,** as before the move. The kind takes a hold (`RunContext.keeping`) the moment the answer is in its hands; a cancel asked during the hold waits for it and finds the run finished. A Stop that set its flag before the hold was taken drops the answer: the request is cancelled then, and an answer that slips in between is not kept.
- **When it does not succeed.** Refused before the host is asked: `RUN_STARTED`, `RUN_ERROR`. The model list cannot be had, or the model is not in it: the same, with that reason. The host fails: the call, a result holding the error text, `RUN_ERROR`. No image: the call, a result holding what the model wrote, `RUN_ERROR` with the cost. An image that cannot be decoded: nothing stored, `RUN_ERROR` with the cost.

### 5. A comparison

Two to four models, each with its own stream, at once.

```
← 1  RUN_STARTED
← 2  SUBAGENT_STARTED {subagentRunId: a, name: "Local / qwen3.5"}
← 3  SUBAGENT_STARTED {subagentRunId: b, name: "OpenRouter / gemma"}
← 4  TEXT_MESSAGE_START {messageId: ma, subagentRunId: a}
← 5  TEXT_MESSAGE_START {messageId: mb, subagentRunId: b}
← .  TEXT_MESSAGE_CONTENT {messageId: mb, subagentRunId: b, delta: …}     (interleaved)
← .  TEXT_MESSAGE_CONTENT {messageId: ma, subagentRunId: a, delta: …}
← 6  TEXT_MESSAGE_END {messageId: mb, subagentRunId: b}
← 7  SUBAGENT_FINISHED {subagentRunId: b, outcome: {type: success}}
← 8  SUBAGENT_ERROR {subagentRunId: a, message: "Connection refused"}
← 9  RUN_FINISHED {outcome: {type: success}, usage: [one entry for b]}
```

Holds well; this is what AG-UI's subagent events are for. `SUBAGENT_ERROR` ended message `ma`, which was still open. One model failing is not the run failing. If every model fails, the run fails: `RUN_ERROR` in place of event 9.

**Corrected on 2026-11-29, when the comparison type moved (WP-32),** and checked that day with one real run across two hosts (LM Studio and OpenRouter):

- **The request** has `targets` (two to four `{hostId, model}`), what every one is sent (`system`, `thinking`, `options`, `format`, `knowledge`, `keepAlive`, `logprobs`, `topLogprobs`), and `editor`: the form's state, kept so that Run Again can restore it. `editor` is the client's own; any other reader ignores it; it may hold at most 64 KiB. A tool cannot set it.
- **Subagent ids are the run's own;** a name is the host's name and the whole model name.
- **A message starts with its first piece,** so the starts are not together as events 4 and 5 show; a model that reasons first has `REASONING_*` events before its text.
- **A finished answer's `TEXT_MESSAGE_END`** carries `metadata[TUREEN]`: `metrics`, `doneReason`, `firstTokenSeconds`, `elapsedSeconds`, and token probabilities where asked for. **`SUBAGENT_FINISHED` carries the column's usage,** and the closing event the list of them.
- **A column that fails after streaming** has its message ended first, then `SUBAGENT_ERROR`: AG-UI's event ends the invocation, not the message. One refused at once writes no message.
- **The task has one artifact for each column that answered** (`text#n`).
- **How the run ends.** Any column answered: success. None answered and at least one failed: `RUN_ERROR` "Every model failed." None answered and every one was stopped: cancelled. Usage told so far is on the closing event however it ends.
- **Stopping one column** is [`runs/stopSubagent`](#stopping-one-subagent). Stop All is `CancelTask`; text already streamed is kept.
- **Token probabilities are shown when a column ends,** not while it streams as before the move: content events carry only the text. Left open for the chat type (WP-34), which meets the same.

### 6. A model-to-model conversation

Up to a hundred rounds, two participants taking turns; it can be paused, resumed and stopped, and a failed turn retried.

```
← 1  RUN_STARTED
← 2  STEP_STARTED {stepName: turn-1}
← 3  TEXT_MESSAGE_START {messageId: m1, name: "A"} … 4 TEXT_MESSAGE_END
← 5  STEP_FINISHED {stepName: turn-1}
← 6  STEP_STARTED {stepName: turn-2}
← 7  TEXT_MESSAGE_START {messageId: m2, name: "B"} …
→ runs/pause {taskId: T}
← 8  TEXT_MESSAGE_END {messageId: m2}
← 9  STEP_FINISHED {stepName: turn-2}
← 10 RUN_FINISHED {outcome: {type: interrupt, interrupts: [{id: i1, reason: tureen:paused}]}}
                                              task → INPUT_REQUIRED
→ SendMessage {taskId: T, parts: [resume: [{interruptId: i1, status: resolved}]]}
← 11 RUN_STARTED {runId: S2, input: {resume: […]}}
← 12 STEP_STARTED {stepName: turn-3} …
```

Holds. Neither protocol has a pause, so it is a call of Tureen's own, [`runs/pause`](#pausing-a-run); the turn in progress finishes first. Resuming is the ordinary mechanism. A retried turn is a new step with a new message; the failed one stays in the log.

**Corrected on 2026-11-29, when the conversation type moved (WP-33),** and checked that day with two real conversations across two hosts (one paused, steered and resumed; one stopped mid-turn, the app restarted, and continued):

- **The request** is kind `conversation`: two `participants` (each a `target` and what it is sent: `system`, `thinking`, `options`, `keepAlive`, `logprobs`, `topLogprobs`, a `name`), `rounds`, and the client's own `editor` (at most 64 KiB). **A round is one answer from each model,** as the application has always said, so `rounds: 2` is four turns; the first version of this walk counted a round as a turn.
- **A turn is a step,** `turn-N`. Its message starts with its first piece (reasoning events first where the model reasons), is named for its speaker, and carries `metadata[TUREEN]`: `participant`, `turn`, `attempt` at the start; at the end also `status`, timings, `metrics`, `usage`, `doneReason`, the context estimate and token probabilities.
- **A pause** asked during a turn ends the stretch after it: `RUN_FINISHED` with one interrupt, reason `tureen:paused`, no `expiresAt` (a pause never expires). Asked before the first turn it ends the stretch with no step; asked during the last turn the run just completes. The client's answer carries `ifGenerationMatch`. An answer with the status `cancelled` ends the run cancelled.
- **A failed turn** ends its message with the status `failed`, then its step, then the stretch with an interrupt of the same reason whose `message` is the error and whose one option is `retry`. A check that fails on a later stretch (the host still down) is the same interrupt again, never the end of the run. **The retry is a new stretch, a new step of the same name and a new message with `attempt` one higher. The failed attempt is not superseded:** it stays in the log and stays current, so search and export show it as they did before the move; it is never sent to a model. This is the choice the WP-14 note below left to this package. A reader tells the attempts apart by the message's `status`, which the derived `messages` rows do not yet carry (open, for WP-34 or WP-36).
- **Steering.** A text message sent to the working task is taken at the next turn boundary, written as a user message between the steps, and given to both models as the user's. It is new with the move; the old view had no such control. One the engine took is drained before every end the kind writes, so it is in the log even when no turn follows.
- **Continuing.** A conversation whose run ended before its rounds were done (stopped, failed, cut off by a quit or a crash) is continued by a **new run in the same session** whose record has `continues: <the old task>` and whose message names it in `referenceTaskIds`. The kind reads the referenced run (and what that one continued), leaves out a cut or failed turn, and carries on from the next unfinished turn; turn numbers and step names go on. The engine's rules are untouched: a terminal run is final.
- **Closing its tab, or quitting, stops a working conversation at once** (`CancelTask`); the text so far is kept and it can be continued.
- **Usage** on each `RUN_FINISHED` is that stretch's; the run's total is their sum.

### 7. An agent run with an approval

As in [the sequence](#the-sequence) above. With two frontends attached:

```
← 6  TOOL_CALL_END {toolCallId: c4}
← 7  RUN_FINISHED {outcome: {type: interrupt, interrupts: [{id: i1, toolCallId: c4, …}]}}
                                              task → AUTH_REQUIRED      gen 9
   (window shows a card; a notification is sent)
→ window:        SendMessage {taskId: T, resume: [i1 resolved allow_once], ifGenerationMatch: "9"}
                                              message taken             gen 10
                                              task → WORKING            gen 11
→ notification:  SendMessage {taskId: T, resume: [i1 resolved reject_once], ifGenerationMatch: "9"}
← error -32010 TaskGenerationMismatchError
← 8  RUN_STARTED {runId: S2, input: {resume: [{interruptId: i1, status: resolved, payload: {optionId: allow_once}}]}}
← 9  TOOL_CALL_RESULT {messageId: t4, toolCallId: c4, content: "Everything up-to-date"}
```

Holds. The second answer is refused by number, whichever arrived first on the wire. Every frontend following the run sees event 8 and withdraws its card.

**As built in step 4 (2026-12-04):** a notification does not answer (C38): its one action, Open, shows the window on the card, so the second answer here comes from another window or the run's starter. An answer from any other client is refused before the generation is checked (`ClientNotPermittedError`, `data.reason` `notYours`).

### 8. A frontend that joins late

A window opens while a run is half way through a reply.

```
→ ListTasks {status: TASK_STATE_WORKING}
← result: tasks [{id: T, …}]
→ events/subscribe {taskId: T}
← 1  RUN_STARTED … (the stored events, in order)
← 6  TEXT_MESSAGE_START {messageId: m1}
← .  TEXT_MESSAGE_CONTENT {messageId: m1, delta: "Sunlight is scattered by"}    (all so far, once)
← .  TEXT_MESSAGE_CONTENT {messageId: m1, delta: " the air"}                    (live)
← 7  TEXT_MESSAGE_END {messageId: m1}
```

Holds. A reader that lost its connection at 6 asks for `lastSeenSequence: 6` and gets the same two lines after it. Listing by one state at a time means two or three calls to find everything in progress; A2A's filter takes one state.

### 9. The daemon restarts while a run waits

```
← 7  RUN_FINISHED {outcome: {type: interrupt, …}}           task → AUTH_REQUIRED
   (the daemon exits, or is upgraded, and is started again)
→ GetTask {id: T}
← result: {status: {state: TASK_STATE_AUTH_REQUIRED}, generation: "9"}
→ events/subscribe {taskId: T, lastSeenSequence: 7}
   (nothing yet; the stream is open)
→ SendMessage {taskId: T, resume: […], ifGenerationMatch: "9"}
← 8  RUN_STARTED {runId: S2, …}
```

Holds, and it is the reason the stretch ends to ask. A daemon that died **during** a stretch is different: the log ends with no `RUN_FINISHED`. On starting, the daemon closes each such stretch with a `RUN_ERROR`, gives each call that has no result an error result, and puts the task in `TASK_STATE_FAILED`. **Proposed.** It does not pretend the stretch ended well. **Added on 2026-11-28, with WP-11:** a run still in `TASK_STATE_SUBMITTED` when the daemon starts is closed as failed too, with `RUN_ERROR` as its only event, since nothing will start it and it would block its session. Runs waiting in the two waiting states are left as they are.

### 10. A chat turn whose tool call Tureen runs

**Added on 2026-12-01 (WP-70);** it is `engine_tool_call()` in `tests/walkthroughs.py`. The chat's record names the tool in `toolNames`, and the stretch's `input.tools` lists it. The call is `network`, so the policy asks; a `read` call would run inside the first stretch with no question.

```
← 1  RUN_STARTED {runId: S1, input: {tools: [kit_network], …}}
← 2… TEXT_MESSAGE_START / CONTENT / END {messageId: m1}      "Let me fetch it."
← 5  TOOL_CALL_START {toolCallId: c1, toolCallName: kit_network, parentMessageId: m1}
← 6  TOOL_CALL_ARGS  {toolCallId: c1, delta: "{\"url\":\"https://example.org\"}"}
← 7  TOOL_CALL_END   {toolCallId: c1}
← 8  RUN_FINISHED {outcome: {type: interrupt, interrupts: [{id: i1, reason: tureen:approval,
        toolCallId: c1, message: "Allow Fetch to run?", …five options…}]}}    task → AUTH_REQUIRED
→ SendMessage {taskId: T, resume: [{interruptId: i1, status: resolved, payload: {optionId: allow_once}}]}
← 9  RUN_STARTED {runId: S2, resume: […]}
← 10 TOOL_CALL_RESULT {toolCallId: c1, content: "kit_network ran …"}
← 11… TEXT_MESSAGE_START / CONTENT / END {messageId: m2}     "It says hello, in a page."
← 14 RUN_FINISHED {outcome: {type: success}}                 artifact text#1, task → COMPLETED
```

Unlike walk-through 2, the result is the executor's, written in the stretch the answer starts, and the model is asked again in that same stretch. A turn may go round like this up to `limits.chat_tool_rounds` times.

**As built (WP-70, 2026-12-01): what a chat with tools writes.**

- **`toolNames`** in the chat's request record: the names of Tureen's tools switched on. The playground's definitions stay in `tools`. An unregistered name, or one a manual tool also has, rejects the run.
- **A round** is a reply that called at least one of Tureen's tools; rounds are counted from the distinct `round` marks on the run's call starts. A reply over the limit has each of its calls written with a refused result, code `rounds`.
- **A mixed round** runs Tureen's tools first. The playground's calls are kept on the reply's `TEXT_MESSAGE_END` as `manualCalls` (the kind's own store; no view draws from it) and are written, each start carrying `check`, in the stretch where the executor's round completes, which then ends leaving them to the user.
- **How a turn may end early,** each `TASK_STATE_COMPLETED` with the last reply as `text#1` and, under Tureen's key on the closing event: at the round limit `limit` and `note`; at a limit of the executor nobody raised `limit` and `note`; when an approval went unanswered `unanswered: true` and `note`. Playground calls a mixed round still kept are then written with a refused result, code `rounds` or `ended`.
- **What the model is sent again** is built from the log: each call that has a result as the assistant's call with its tool message, whatever its ending, except one that ended `invalid` with code `malformed`, for which the model reads fixed words instead. A call with no result is answered "This call has no result." `view_image`'s image follows the reply's tool messages as a user-role image, read again from its artifact. These notes are sent only; they are not messages of the log.
- **A restart** closes every call of the run that has no result, not only those of the open stretch.
- **Small local models:** a reply of reasoning alone is asked again once, unless it was cut for length; a reply of nothing at all that counted output tokens fails the run. **Step 10 (noted on 2026-12-13, planned and not built):** the one cut for length ends as a success with an empty answer today; [WP-241](development/step-10.md#wp-241-a-reply-cut-off-as-it-reasoned) gives it a mark of its own on the reply's end (`again: cutReasoning`), a note to the model, and a failure with the code `length` the second time; a chat's turn, a single response and a comparison's column fail with that code at once. **WP-241 built on 2026-12-13 (`e3024ca`):** an agent's run marks such a reply `again: cutReasoning`, tells the model once (`CUT_REASONING`) and fails with the code `length` on a second in a row, in words that name the cap sent; a chat's turn, a single response and a comparison's column fail at once with that code, and a model-to-model turn fails as it did, in the new words (it has no failure code).

**Corrected on 2026-11-28 (WP-14):** walk-through 6's "a retried turn is a new step with a new message" cannot supersede the first attempt inside the same run, since a run names what it replaces in its request record, fixed when it starts. Inside one run both attempts are current messages; replacing a message takes a new run. WP-33 decides which a retried turn is. **Decided on 2026-11-29: both attempts stay current; see walk-through 6.**

**Corrected on 2026-11-28, when the records were built (WP-20).** The walk-throughs are now code, `tests/walkthroughs.py`, each event checked against AG-UI's schema and its ordering rules; where this page and that file differ, the file is right.

- **Walk-through 5 broke an AG-UI rule.** `SUBAGENT_ERROR` ends the subagent's invocation, not its open message, and `RUN_FINISHED` with a message open is refused by AG-UI's verifier. The daemon writes `TEXT_MESSAGE_END` for `ma` before `SUBAGENT_ERROR`; the later events are numbered one higher.
- **Walk-through 7's generations** (9, 10, 11) cannot arise from the run shown: the wait is at 4, then 5 and 6.
- **Fields the walk-throughs leave out but AG-UI requires:** `threadId` and `runId` on `RUN_FINISHED`; `input.messages` on every `RUN_STARTED`, empty if need be; `id` on walk-through 9's `GetTask` result.
- **`forwardedProps`** is `{"io.github.jackrabbithanna.Tureen": {"taskId": <run id>, "request": <request record>}}`.
- **The request record.** Every kind may carry `supersedes`; the request's own settings layer as `overrides`, `allowedModels` and `roles`; and `settings`, the values the run started with and the layer each came from, which only the daemon writes. Per kind: chat `target`, `system`, `thinking`, `options`, `format`, `tools`, `knowledge`; comparison the same with `targets` (2 to 4) for `target`; conversation `participants` (2) and `rounds`; decision `target`, `questions`, `stateMode`; image `target`, `options`; agent `tools`, `folder`, `environment`; recipe `recipeId`, `recipeName` or `document`, and `values` (as built by WP-114, below); tool `name`, `arguments`. An unknown field is refused. Today's `keep_alive`, `logprobs` and `top_logprobs` have no place yet: the package that moves chat (WP-34) gives them one.
- **`generation` in a stored change** is written by the store, which assigns the number, as an int64 string; a status or message update also gets its `timestamp` there.
- **`cost`** is `{"amount": number, "currency": "USD"}`. **A `CUSTOM` event's name** begins with the app id.
- **The envelope:** `sequence` is required on a stored event and refused on a passing one.
- **A restated tool result** (walk-through 2, register entry 10) takes the `messageId` of the tool message given in the input: the one reuse of a message id.
- **Tightened beyond AG-UI by the writer's checker** (`src/engine/ordering.py`): `pendingToolCallIds` equals the unanswered calls; one result for each call, after its end; an approval names a closed call with no result; a message id and a stretch id are used once.
- **Parts:** a `url` part with no media type, or `raw` bytes that are not image, audio or video, become `document`; `filename` goes to the AG-UI part's `metadata.filename`.

**Settled on 2026-11-28, when the engine was built (WP-22).**

- **A reader that subscribes again drops what it holds of anything still open, then appends as always.** On joining after a number, a reader is first sent the whole text so far of each message, reasoning or call open at that number, as one piece. A reader that had already appended pieces of it would otherwise hold the text twice, and cannot tell the daemon how much it holds, since pieces have no numbers.
- **Walk-through 8 left out the replayed reasoning text.** A late joiner gets every stored start followed by its text, the reasoning's included.
- **A busy session** refuses a new run with `UnsupportedOperationError`, and no task is made. **An unknown kind** is `InvalidParamsError`. **An unknown `contextId`** makes a session with that id.
- **Cancelling a run that is waiting or not yet started** writes a short stretch: `RUN_STARTED`, whose resume entries mark the open interrupts cancelled, then `RUN_FINISHED` with the outcome `cancelled`. Open subagents get `SUBAGENT_ERROR` with the code `cancelled`; calls with no result get a result saying the run was stopped.
- **The earliest `expiresAt` abandons every open interrupt of the stretch at once.**
- **Stopping the engine cancels working runs** (`TASK_STATE_CANCELED`). The restart rule's failed state is for a process that died. WP-57 decides what a takeover by a new version writes. **Step 9 (noted on 2026-12-13):** still so in process and where the daemon ends by itself; a daemon told to end by a signal fails them with the code `interrupted` ([WP-237](development/step-9.md#wp-237-what-the-flatpak-showed)).
- **An answered run waiting for a free worker shows `TASK_STATE_WORKING`,** with its `RUN_STARTED` stored; only a run not yet started waits in `TASK_STATE_SUBMITTED`. At most four runs work at once.
- **An event and every change it implies are one transaction,** the closing event of a finished run with its artifact updates and `TASK_STATE_COMPLETED` included; so is accepting a request (session, run, first changes, attachment rows) and rejecting one. An answer is stored with the `RUN_STARTED` it opens, so a refused answer changes nothing.
- **A cancel that arrives after the run finished** gets `TaskNotCancelableError`. **An answer that arrives after the expiry** gets `TaskGenerationMismatchError` or `UnsupportedOperationError`, by whether it read the task before or after the expiry was stored.
- **An expiry that cannot be written is tried again** three times, two seconds apart; after that a restart expires it. **A kind that cannot list its tools** fails the run.
- **A stream ends with a reason:** `finished`, `slow`, `unsubscribed`, `stopped`, `error`, or `unclosed` when the run could not be closed in storage and a restart will close it.
- **Not built:** `GetTask` with `currentGeneration` (the long wait). `SubscribeToTask` serves.
- **Nothing yet stops two processes opening one data folder;** the second would close the first's runs. The daemon's lock (WP-51) is what prevents it.

### What the walks found

- The composition holds for all nine. Nothing needed an event AG-UI lacks or a state A2A lacks.
- Three places needed a choice of Tureen's own, since made: pausing (6) is `runs/pause`; image bytes (4) are fetched by artifact id; a hand-typed tool result (2) is restated as an event.
- Structured results are awkward on the inside view (3), and fine on the outside. That is a reason to keep both views and not a fault in either.
- A chat turn is five stored events and a few changes of `generation`. The two counters did not get in each other's way.

## Divergence register

Every place this protocol departs from a source, and why. A source used as written is not listed.

| | Divergence | From | Why it is necessary |
| --- | --- | --- | --- |
| 1 | No client sends `RunAgentInput`. The daemon builds it, and its `messages` hold what the stretch was given, not the whole conversation. | AG-UI: the application sends it, and the agent "MUST treat it as the complete history it is being shown". | The daemon holds the session; a frontend is thin, may join late, and may be one of several. AG-UI allows an agent that keeps history and a stream that restates it, so this is narrower than it looks. |
| 2 | Several readers of one run, and a run with no reader. | AG-UI says nothing either way. | The window and a command are both attached; a run finishes after its window closes. |
| 3 | AG-UI events travel on a method of Tureen's, `events/subscribe`, beside A2A's stream and not in it. | A2A: its stream holds its own updates only, and an extension may not add to it. | A timeline can't be drawn from status and artifact updates. The extension rules allow a new method. |
| 4 | Events travel in an envelope with a `sequence`. | AG-UI: a transport "SHOULD frame events exactly as the SSE binding does … rather than inventing a new envelope". | Rejoining by number. AG-UI allows sequence numbers for a transport of its own and has nowhere inside an event to put one. `--json` output has no envelope. |
| 5 | Calls for sessions, hosts, models, collections, settings and jobs; and three for runs that no source has: `runs/pause`, `artifacts/read`, `artifacts/write`. | All: none has them. | Tureen's own subject matter. Neither A2A nor AG-UI has a pause, and neither says how bytes are fetched apart from the stream. |
| 6 | A2A's service parameters are sent once, in `initialize`, and the Agent Card is returned there. | A2A: parameters on every request as HTTP headers; the card at a well-known address. | There are no headers and no addresses on a socket. A2A requires a custom binding to say how it does this. |
| 7 | Steering is `SendMessage` to a working run. | A2A 1.1's `SendLiveMessage`. | On the branch read, it is named in the method table but not written out in the JSON-RPC binding. Its rule for duplex transports (both directions on one connection) may suit the socket. To look again on release. |
| 8 | A stream's items are notifications, and the response to the request marks its end. This holds for A2A's own stream too. | A2A's JSON-RPC binding: several responses with one id, over Server-Sent Events. | One socket carries many streams, so the connection closing can't mark the end of one. |
| 9 | The daemon checks that an answer covers every open interrupt. | AG-UI: this is the consumer's rule, and "the producer is not asked to check". | With several frontends, no one consumer holds them all. |
| 10 | A tool result the user supplied is restated as `TOOL_CALL_RESULT`. | AG-UI: it travels in the next request's messages only. | So that the stored log is whole: every call has a result event, whoever supplied it. |

Corrected since the decision was recorded: entry 3 was "the stream a subscriber reads carries AG-UI events", which A2A's rules do not allow; entry 4 put A2A's `generation` on events, where it would have broken A2A's own rule that each change is one A2A event.

## Checking

- **The schema.** AG-UI's `spec/1.0/schema.json` is kept in Tureen's source with its MIT notice. The daemon checks every event it writes against it, with the `jsonschema` package Tureen already requires (`src/structured.py` uses it for structured output). It is **not** put on a client's receive path, where AG-UI's tolerant-reader rules apply and a strict check would be wrong. AG-UI's Python package, and pydantic with it, are not needed.
- **The corpus.** AG-UI's 68 recorded streams (`spec/1.0/conformance/streams/`) are plain JSON, each with the result a reader must reach. They can test Tureen's reader. They were written for AG-UI's own clients: the checks on warnings, the fixtures for retired shapes, and the one that makes an unknown role fatal are to be left out.
- **Tureen's own corpus.** The walk-throughs above, recorded as files, become the tests for the timeline, `--json`, a late joiner and storage.
- **The round trip.** A test mode in which the in-process form writes every message to JSON and reads it back.
- **This page.** Its JSON examples were checked when it was written: the AG-UI events against the schema, and the field names of the A2A examples against the proto.

## Open questions

The first draft had fourteen. They were gone through on 2026-11-27. Those marked C are also in [Open questions before development](open-questions-before-development.md).

### Answered

| | Question | Decided on 2026-11-27 | Where |
| --- | --- | --- | --- |
| Q1 (C51) | Pausing a model-to-model conversation. | **A call of Tureen's own,** `runs/pause`. A message is never a command. | [Pausing a run](#pausing-a-run) |
| Q2 (C52) | How image and file bytes travel. | **An artifact's id and a call to fetch it.** No file paths. | [Bytes](#bytes) |
| Q3 | The two URIs and Tureen's metadata key. | **Under the GitHub repository;** the key is the app id. | [Opening a connection](#opening-a-connection) |
| Q4 (C53) | Is A2A's own stream built in the first version? | **Yes, built now.** This went against the draft's leaning. | [A2A's own stream](#a2as-own-stream) |
| Q5 | Following a session with one call. | **A run at a time, plus a change notice.** | [Following a run](#following-a-run) |
| Q6 (C47) | A reached limit. | **An interrupt the user answers.** | [Other reasons to wait](#other-reasons-to-wait) |
| Q7 | "Approve with edits". | **Later.** | [The answers permitted](#the-answers-permitted) |
| Q8 | A hand-typed tool result restated as an event. | **Yes.** | [Walk-through 2](#2-a-chat-turn-whose-tool-call-the-user-answers) |
| Q9 | A comparison in which every model fails. | **The run fails.** | [Rules for the daemon](#rules-for-the-daemon-as-writer) |
| Q10 | Should `initialize` say what kind of client this is? | **Stated, never trusted.** Telling a real frontend from a command the agent started stays C38. | [Opening a connection](#opening-a-connection) |
| Q11 (C50) | Should `--json` be able to print the envelope? | **Bare events only, for now.** An option can be added later without breaking anything. The run's id is printed apart from the events. | [The envelope](#the-envelope) |
| Q12 | Knowledge retrieval before a chat turn. | **A tool call,** marked as the engine's. | [Events Tureen emits](#events-tureen-emits) |
| Q14 | ACP's option fields. | Checked against goose's ACP client: `optionId`, `name`, `kind`. Not against ACP's own schema. | [The answers permitted](#the-answers-permitted) |

Two more came from the [storage schema](storage-schema.md#open-questions) and amended this page:

| | Question | Decided on 2026-11-27 | Where |
| --- | --- | --- | --- |
| S5 | May a small attachment stay inline in the echoed request? | **No.** Nothing in the log is bytes; every attachment is an artifact. | [Bytes](#bytes) |
| S7 | How a message sent to a working run appears among the events. | **A text message with the role `user`.** | [Sending to a working run](#sending-to-a-working-run) |

### Still open

| | Question | Leaning |
| --- | --- | --- |
| Q13 (E8) | To look again when A2A 1.1 is released: `generation` and its rules, `SendLiveMessage`'s JSON-RPC form, and the points where the branch's proto and its design record disagree. Looked at on 2026-11-27: not released, and the branch unchanged. The design record is narrower than the branch, not contrary to it, and its one extra, elicitations, went to an extension. `SendLiveMessage` has a JSON-RPC name but no binding entry. See [EP10](decisions/engine-interface-and-protocol.md#ep10-a2a-the-agent2agent-protocol). | Wait for the release. Nothing found changes the specification. |
| Q15 (C38) | How a frontend is told from a command the agent started. `clientInfo.kind` is only a claim. **Decided on 2026-11-27,** and measured in D14: the daemon marks a connection by the peer's descent from the daemon, and a marked connection is read-only ([Who may connect](#who-may-connect)). From the Flatpak, where the mark can't reach a host command, host commands are always contained. | Something a client cannot simply state. Not for this page alone. |
| Q16 | **Decided on 2026-11-27: as written.** The names and parameters marked **proposed** above: `artifacts/read` and `artifacts/write` and where "large" begins; the binding's URI; `notifications/task/update`; the `origin` mark on an engine's tool call; what the daemon does with a stretch it died in. | As written. |
| Q17 | **Decided on 2026-11-27: a line on standard error.** Where `--json` prints the run's id, since the bare events of a failed stretch carry none. | A line on stderr. |
| Q18 | The full shapes of [Tureen's own calls](#tureens-own-calls). | When each store is moved onto the engine. |

## Related

- [Decisions: Engine interface and protocol](decisions/engine-interface-and-protocol.md): the decision, and the readings of A2A and AG-UI.
- [Decisions: Process model](decisions/process-model.md): the daemon and its socket.
- [Runs and events](architecture.md#runs-and-events) and [Policy](architecture.md#policy) in the overview.
- [Command line](tureen-cli.md#conventions): `--json`.
- [Re-architecture scope](decisions/re-architecture-scope.md): moving each interaction type onto this.

### As built: a line's depth (2026-11-30, after CI)

The socket refuses a line nested too deep with `-32700`, by a bound of its own (`wire.DEPTH_LIMIT` 128): a line
is always read to 64 levels of arrays and objects and never past 128; between the two it may be refused. Before,
the depth read was whatever the reading thread's stack held, which differed between machines (a line 100000 deep
was read on GitHub's runner and refused here). A client reads its own daemon's answers without the bound.

## As built on 2026-12-02 (WP-87): `models/resolve` and a rejection's code

**`models/resolve`** (Read). Params: either `{model: {host, name}, kind?}` or `{role, kind?}`. `kind` is `chat` (the default), `decision` or `image`. The result is `{hostId, model}`. A host is found by its id, then its name (case aside), then its short name. A role is found by its binding in the settings table, whether or not the caller may use that model: whether the model may be used is the policy's to say when a run names it, and a run that names a model not allowed is rejected with the code `refused`. The lookup is the same one Tureen's tools use when a call names a model (`tools/target.py`), and it is the same for every caller. The call is refused with `InvalidParamsError` and translated words when no host has that name, two hosts share the name (the words list their ids), there is no such role, the role is of another kind, or the role is bound to no model.

**A rejection's code.** A task rejected before it began (`TASK_STATE_REJECTED`) has a status message whose `metadata[EXT]` may carry `code`, from the fixed `names.CODES`. Today only a model that is not allowed sets it, to `refused`; any other rejection has no code. The reader keeps that code as the task's `statusCode`, next to `statusMessage`, whether it learns the state from `GetTask` while following a run or from a run's row when a session is read back. A command maps a rejection with a refusal's code to status 3, and any other rejection to status 2. Separately, when `SendMessage` refuses a new turn in a session, the UnsupportedOperationError's `data.reason` is `busy` if the session has a run that is not finished, or `deleted` if the session was deleted (`names.SESSION_BUSY`, `names.SESSION_DELETED`).

**A chat's schema** (`format`) is checked as a JSON Schema when the run starts; one that is not is rejected, with no code, before any host is asked.

## As built on 2026-12-02 (WP-88): the activity record

**SendMessage, `metadata.<ext>.keep`** is a command's own field: any profile other than `cli` sending it is refused, as with `canAnswer` and `yes`. Its values are `"none" | "activity" | "history"`.

- `activity`: the session is kept in the activity (origin `cli`).
- `history`: a new session is made with origin `window`. An existing session of origin `cli` is moved to `window`, but only when the run starts: a rejected turn moves nothing. A session any of whose runs says `history` is never swept.
- `none`: valid only for a session the request makes. For an existing session, including one made between the lookup and the write, it is invalid params, and nothing is changed or deleted. The session is deleted once its run has reached a terminal state (completed, failed, cancelled or rejected) and the command's connection has closed. A run waiting for an answer keeps it. If anything else is done to the session first (a second turn from any client, or a move to the history), it is kept from then on. A session left by a stop or a crash is deleted at the daemon's next start, if it is still the activity's, has no second run, and its run has ended.
- When a command sends no `keep` for a new session, the daemon uses `activity.record_commands`: on means `activity`, off means `none`. The value used is stored in the run's request.

**`sessions/update`** takes `origin`. Only a session of origin `cli` may be moved, and only to `window`. Any other change of origin is invalid params, and nothing is changed. Any unmarked client may call it. **Since WP-138:** still so for origin `mcp`: an outside client's session is of kind `tool`, which no section of the history lists and the sweep takes whatever its origin, so it is not moved (see step 5's WP-138 as built). Once an `mcp` session is no longer of origin `mcp` or is deleted, the client's next call starts a new session, titled the same.

**`sessions/list`:** `origin: cli` or `mcp` also lists `tool` sessions, and `kinds` may name `tool`. With no origin it keeps its earlier meaning: every origin, of the listed kinds (not `tool`). **Since WP-138** `origin` may also be a list of origins (at least one, none twice), listed together newest made first in one keyset of pages; without `kinds` it lists `tool` sessions too when every origin named is the activity's. The Activity window and `tureen history list --activity` list `["cli", "mcp"]`.

**The window's views:** the overview (sidebar), its title suggestions, and `sessions/search` without `contextId` show only origin `window`. `sessions/deleteAll` (Clear History) deletes only listed sessions of origin `window`: a command's or an outside client's sessions, and their working runs, are left alone.

**The activity sweep** runs on the engine's timer 2 s after the daemon starts serving, then daily, or 60 s later when a pass reached its bound of 100. It deletes sessions of origin `cli` or `mcp`, and `tool` sessions of any origin, whose last write (the session's own or its runs') is older than `activity.keep_days` (default 30, 0 to 3650; 0 keeps everything for ever; a stored value that does not read as a whole number in range means nothing is swept). The setting is not a profile's: one value for a command's sessions and an outside client's alike (WP-138). It never deletes a session with a run that is working or waiting, a session any of whose runs asked to be kept in the history, or a window session that is not a tool session. Each candidate is checked again, after it is marked, just before its delete. A pass is skipped, with one log line, when the store has seen a time later than the clock's.

## As built in step 3 (2026-12-02): the command line

What step 3 added to the protocol besides `models/resolve`, a rejection's code and the activity record (the two sections above). Taken from [step 3's notes](development/step-3.md) and checked against the source at `b7a3850`. The tables in the body that these make wrong were corrected the same day: [who may call what](#who-may-call-what) (it now lists every call by class), the [step 3 proposals](#proposed-on-2026-12-01-for-step-3), `sessions/export`, `sessions/update`, `models/resolve` and `documents/fetch` in the tables of calls, `clientInfo.kind`, the [mark's refusal](#who-may-connect), [the answers permitted](#the-answers-permitted), [nobody to ask](#nobody-to-ask) and [the request record](#starting-a-run).

**A command's own fields (WP-82).** A request record may carry `canAnswer` (true: a person at a terminal answers this run's approvals) and `yes` (a list of `paid`, `read`, `write` and `network`, each at most once; `execute` or anything else makes the record invalid), and since WP-88 `keep`. They are `records.COMMAND_FIELDS`, refused by their presence, before anything is stored, from a run of any profile but `cli`, which only a client of kind `command` starts; a marked client cannot start a run at all. A run of the `cli` profile has somebody to ask only with `canAnswer` (`executor.answerable`). `yes` goes to the settings store as the run's settings are resolved (`resolve_all(yes=)`) and to the policy.

**The typed call (WP-82).** `typed` is the daemon's field, beside `settings` and `profile` (`records.DAEMON_FIELDS`), refused from every client. The engine writes it into the kept record of a `tool` run of the `cli` profile; the first call of that run equal to the request's name and arguments is then the call the user typed, and the policy does not ask about it when its class is `paid`, `network` or `read` (`policy.TYPED_CLASSES`). A typed `write` or `execute` call is checked as any call; the `mcp` profile has no typed call. **Changed on 2026-12-05 (step 7, decision 6, WP-172):** a typed call of any class is not asked about, `write` and `execute` included; `policy.TYPED_CLASSES` is gone. The refusals stand for it: the blocked list, a protected path, a `read_only` folder, a deny rule, a limit, and a call marked always-ask.

**The order of the policy check (WP-82).** Fixed refusals (a tool or source switched off; a `write` or `execute` call in a chat), allowed models, `deny` rules, the limits; then a call marked always-ask is asked, or refused `nobody` with nobody to ask; then typed, `yes`, the setting `approval.<class>`, `allow` rules and this run's answers; then ask, or refuse `nobody`. Neither typed nor `yes` lifts a refusal, a limit or an always-ask call. The same order runs again after a tool's `confirm`. A result's `allowedBy` gains `typed` and `yes`; a call a person allowed says `answer`.

**What a `cli` run is offered at an interrupt (WP-82).** An approval offers `allow_once`, `allow_run` and `reject_once` (`policy.TERMINAL_OPTIONS`), so no answer from a terminal writes a rule; a call marked always-ask, `allow_once` and `reject_once`; the limit, `limit_raise` and `limit_finish`, as from every profile. An answer naming an option not offered is refused by the interrupt's `responseSchema`.

**A refused result's metadata (WP-82, WP-84).** Under Tureen's key a refused call's result has `risk`, and `site` where the call has one; since WP-84, `alwaysAsk: true` when the call is marked always-ask, so that a client can say that no `--yes` class and no rule would have let it run.

**`daemon/exit` from a command (WP-81).** The call is of the Write class, so the server refuses a marked client first (`data.reason` `marked`), and it checks the kind itself: a client that is neither `window` nor `command` gets `ClientNotPermittedError`. A version that is not later gets -32004 `{reason: notLater, version}`, as before. A `command` is granted it only while nothing is in use, the look and the decision one step under the lock through which every client attaches (`Life.end_if`): no other client counts (every client counted but a command of a later version, which is the asker or another asking too), no run is working or submitted, no run waits for an answer, no job is queued or working. Otherwise -32004 `UnsupportedOperationError` with `{reason: inUse, version, held, clients}`: `held` names each of `clients`, `working`, `waiting` and `jobs` that holds, and `clients` counts the others attached by kind. Granted, the answer is `{exiting, version, working}`, as a window's. A window's take-over is unchanged. A daemon from before WP-81 refuses a command as it refuses a marked client.

**`attachment#k` and `artifactUrls` (WP-86).** In a `tool` run, and in no other kind, the call may name what was attached to the run's starting message: `attachment#k` is the k-th `tureen:artifact/` part of that message, counted from 1 in its order, as a value (`{"ref": "attachment#k"}`) or in text (`{{attachment#k}}`); in any other kind, where a call is a model's, it is an unknown handle. A command sends a file of up to 256 KiB as a `raw` part and stores a larger one first with `artifacts/write`, in 4 MiB pieces, naming it with a `url` part; an upload no run takes is swept a day later. A result's metadata lists the URL of every artifact its tool stored, in order, as `artifactUrls`, beside `artifactUrl`. The tool's side is in [the Conductor's note](conductor.md#artifacts-and-handles).

**The marked refusal (WP-89).** A call that is not of the Read class, a run's start among them, refused to a marked connection, is `ClientNotPermittedError` with `data: {reason: "marked"}` (`names.MARKED`); the Window class's refusal of another kind has no `data`. A command maps the first to one sentence and status 3.

**Calls a command makes that reach a host.** `hosts/test` and `models/list` are of the Read class, so a marked command may make them, and the daemon then asks the host (`tureen hosts test`, `tureen models --kind embedding`). Noted in WP-89 and WP-91; not changed.

## As built in step 4 (2026-12-04): the agent's run

What [step 4's WP-100 to WP-112](development/step-4.md#the-packages) added to the protocol, taken from the packages' "Done on" notes and checked against the source at `f6e7132`. Recipes are the two sections after this one. The tables in the body these make wrong carry a dated note: [the request record](#starting-a-run), [events](#events-tureen-emits), [figures](#tureens-own-figures), [other reasons to wait](#other-reasons-to-wait), [nobody to ask](#nobody-to-ask), [who may call what](#who-may-call-what), [the step 4 proposals](#proposed-on-2026-12-02-for-step-4) and [walk-through 7](#7-an-agent-run-with-an-approval).

**The kinds and the profile (WP-100, WP-114).** `runtime.APP_KINDS` has `agent` (`agent/loop.py`, `AgentKind`) and `recipe` (`agent/player.py`, `RecipeKind`); both run in a session of kind `agent`. A run of either kind sent by a client of profile `tab` (a window, and the `notification` and `search` client kinds) has the profile `agent` (`names.run_profile`); from a command it stays `cli`. A client cannot choose it.

**The `agent` request record.** `target` (the orchestrator's host and model; without it the role `orchestrator`, a fifth built-in role of kind chat, schema version 21), `system` (the editable part of the system prompt, in place of the setting `agent.system_prompt`), `thinking`, `tools` (the names switched on), `preset` (`conductor`, the one there is), and `folder` and `environment`, taken and not read until step 7; the common fields beside them. What the request leaves out of `tools`, `preset`, `system` and `thinking` is filled as the run starts from its session's settings' `request`, else the preset's (`AgentKind.fill`), and kept in the run's record, so a session changed while a run waits changes nothing of it. The message is the task.

**`sessionSettings` (WP-105).** A starting message that makes its session may carry, in its metadata under `EXT`, `sessionSettings`: the new session's settings, as `sessions/update` takes `settings`, so that a new tab's choices reach its first run. Anywhere else it is invalid params.

**Turns and steps.** A turn is one request to the orchestrator with the round of calls its reply made: a step named `turn N`. A retry after a failed request, the re-ask after a reply of reasoning alone, and the nudge after an empty reply are each a turn. Turns are counted from the log; `limits.max_turns` is checked before each request with the budget (`Executor.request_limit`), and reaching it is a `tureen:limit` interrupt (`limit_raise`, `limit_finish`) whose metadata `limit` is `{key, value, raised, over, raise}`. A summary is a step named `summary`, not a turn; a recipe's step is `step N: <the tool's title>`. Two failed requests in a row fail the run; a reply cut off at `agent.max_output_tokens` while it wrote a call has none run, and cut again fails the run with the code `length`. **Step 10 (noted on 2026-12-13, planned and not built):** the turn after a reply cut off as it reasoned will be one more kind of turn ([WP-241](development/step-10.md#wp-241-a-reply-cut-off-as-it-reasoned)), and `output` in a reply's `context` will be the cap worked out for the model, not the setting's number ([WP-240](development/step-10.md#wp-240-the-output-cap-worked-out-for-each-model)). **WP-240 built on 2026-12-13 (`1353a57`),** as planned but for one figure: the summary's own request is capped at the smaller of the run's cap and an eighth of the context, not a quarter (the user's, the same day). **WP-241 built on 2026-12-13 (`e3024ca`):** a reply's end may carry `again: cutReasoning` and `callsAsText`; the note after such a reply is a turn, as the re-ask and the nudge are.

**The closing.** A completed run's answer is its artifact `text#1`, the last reply that said something. Under Tureen's key on `RUN_FINISHED`, beside the run's figures (`cost`, `usage`, `doneReason`): `limit` (`{key, value}`: the setting and its value, not the turns reached after a raise, for a limit nobody raised) and `note`; `stuck`, the rule a stuck loop broke (`repeated_call`, `repeated_error`, `monologue`, `alternating`) with `note`; `contextFull`, the figures of a request that would not fit; and for a recipe `resultChecked`. Each of these completes the run, not fails it. A command reads `limit`, `stuck` and `contextFull` as status 4.

**Steering and pause (WP-101).** The `agent` kind is `steerable` and `pausable`. A message sent to a working run is written as the user's and read at the next safe point, after a round's results and before the next request; one that comes while the answer is said gets another turn. `runs/pause` ends the stretch at the next safe point with `tureen:paused`; the ordinary answer carries the run on. A recipe's steps take a pause between steps and refuse a message (`UnsupportedOperationError`). Left: a steer in the instant between the kind's last look and the engine's closing of the stretch is dropped from the log; a pause asked during a round that ends in a question is dropped.

**The tools (WP-102).** `tools/list` takes `contextId`: an agent session's tools switched on (its settings' `request.tools`, else its preset's default), each still registered; a session of another kind has every tool, and one there is not is `SessionNotFoundError`. It takes `preset` too: the tools that preset has on by default. A call to a registered tool not switched on is refused in words the model reads, code `switched_off` (`policy.SWITCHED_OFF`). `sessions/list` and `sessions/search` took `preset`, matching a session one of whose runs named it: **removed by [WP-270](development/step-11.md#wp-270-one-kind-in-the-engine) (2026-12-20),** since no run writes a preset now; sending it is invalid params.

**Roles and allowed models (WP-105).** Schemas in `engine/own.py`, handlers in `engine/roles.py`.

| Call | Class | Params | Result |
| --- | --- | --- | --- |
| `roles/list` | Read | `{profile?, contextId?}` | `{roles: [{name, kind, builtin, binding, applies, own?}]}`: `binding` the table's, `applies` the binding that applies with its `layer` (`global`, `session`, `recipe`, `request`), `own` a session's. With `contextId` the profile is the one the session's runs get. |
| `roles/set` | Write with `contextId`; Window without | `{name, hostId, model, contextId?, profile?}` | `{changed}` |
| `roles/clear` | Write with `contextId`; Window without | `{name, contextId?}` | `{changed}` |
| `allowedModels/list` | Read | `{profile?, contextId?}` | `{allowed, applies, own?}`, each a list of `{hostId, model}` (null for any). |
| `allowedModels/set` | Write with `contextId`; Window without | `{models, profile?, contextId?}`, `models` a list or null (a session's: none of its own) | `{changed}` |

A session's own narrowing cannot widen the profile's list; a session's binding is checked against the profile its runs get. `notifications/settings/changed` gains `roles` (the roles whose binding for every session changed) and `allowedModels` (the profiles whose list changed). **`sessions/update`** takes `settingsChange`, an object of the parts it changes (`request`, `overrides`, `allowedModels`, `roles`), each replaced in one transaction, so that two writers of different parts do not erase each other.

**A role's question (WP-105).** A call whose role has no model the run may use, where somebody can be asked, is a `tureen:question` interrupt whose metadata has `question: "role"`, `role`, `roleKind`, `tool` and `calls` (every call of the round waiting on it), with the `responseSchema` `{hostId, model, remember}` (`remember` `run` or `session`; `executor.ROLE_SCHEMA`). A choice for the session is written into its settings' `roles`. A model not allowed, or of another kind, is refused in words the model reads. With nobody to ask the call ends with the tool's words, as in step 2. The order of the check: switched off, fixed refusals and deny rules, the limit, the role's question, then approval. The orchestrator role itself is not asked about.

**Cost and context (WP-106).** Each reply of the orchestrator keeps on its end `cost` (the host's, else its tokens at the prices its model's details list; not known where neither) and `context`, `{estimate, tokens, output, limit?, most?}`: the request's estimated size (characters, or the host's own count of an earlier request where it is higher), what is kept for the reply, and the model's context. `nearFull` marks the first request past 80% of it. The context is the loaded size where the host says (Ollama's `num_ctx` or running list, LM Studio's loaded instance), else the declared maximum (OpenRouter, Vercel, OpenAI), else not known (Inference Manager and a plain OpenAI-compatible host), which refuses and warns of nothing. `limits.cost_budget` counts the replies and the tools.

**The summary (WP-107).** A `CUSTOM` event named `io.github.jackrabbithanna.Tureen:summary` (`events.SUMMARY`), whose value is `text`, `reason` (`full`, or `refused` after a host refused a request as too long), `truncated?`, `runs` (earlier runs it covers whole), `taskId`, `from` and `through` (the `sequence` range of this run no longer shown to the model), `covered`, `tokens` (`summarised`, `summary`, `before`, `after`), `fitted?`, `usage`, `cost` and `doneReason`. The loop builds its messages from the latest such event on; the log, the timeline and exports keep everything. A request that still does not fit ends the run with `contextFull`. `tooLong` marks a failed reply the host refused as too long.

**Who may answer (WP-108).** An answer to a waiting run (`SendMessage` with a resume or tool results) is taken from a client of kind `window`, or from the connection that started the run (its `Holder`, kept while the engine lives). Anyone else gets `ClientNotPermittedError` with `data.reason` `notYours` (`names.NOT_YOURS`), nothing is written and the generation stands. After a restart the starter is gone and only a window may answer. In process, `tab` counts as a window. Stopping, steering and pausing are not narrowed. **Still open:** any unmarked client may change a session's settings (`sessions/update`, `sessionSettings`, a session's `roles/set`).

**`askWindow` (WP-108).** A command's field, beside `canAnswer`, `yes` and `keep` (`records.COMMAND_FIELDS`): a `cli` run with no terminal then has somebody to ask, and its question waits for a window's answer until its expiry (`approval.wait_seconds`). With `canAnswer` too, either may answer, the first by generation. A run whose command has gone carries on.

**The daemon's life and the notifier (WP-108, WP-109).** An open question with an expiry keeps the daemon up until the expiry; then it is closed as unanswered and the daemon may go. Whether somebody can be told is `Engine.reachable(task_id)`: a window attached, or the starter attached and answering (not a command whose only answerer is a window), else the daemon's `notifier` (`Daemon.notify_waiting`, which sends the notification and says whether it could). It is asked when a question with an expiry is asked and, for each open one, whenever a connection closes; nobody reachable closes the question at once, its resume entry's metadata `unattended: true` (`engine._expire`). Asking may hold the run up to 8 seconds where the bus does not answer. An engine with no notifier (in process) closes nothing at once.

**`askClient` (step 5, WP-137, 2026-12-04).** A request field (`records.MCP_FIELDS`, `records.asks_client`) the engine takes for a run of profile `mcp` alone, and refuses from any other (invalid params naming `askClient`); only the daemon's own MCP server starts such a run, for a client that may be asked by a form. The run has somebody to ask whatever the window; its approval offers `allow_once` and `reject_once` only, and a limit it reaches is refused at once. Its question is `reachable` while it is open (`_Asking.client`): the `notifier` is never called for it, no notice or Activity-window card tells of it, and a connection closing does not close it; it expires at `approval.wait_seconds` as any. Any answer sent to such a run, a window's included, is refused `ClientNotPermittedError` with `data.reason` `notYours`; it is answered only in process through `Engine.answer_as_client(task_id, entries)` (no call reaches it), whose resume entries carry, under Tureen's key in their metadata, `answeredBy: "client"` and the server's `action` (`accept`, `decline`, `cancel`, `misfit`), kept in the next stretch's `RUN_STARTED.input.resume` as `unattended` is. An expiry's entry has neither.

**The activity (WP-112).** The Activity window lists `sessions/list {origin: "cli"}` and moves a session with `sessions/update {origin: "window"}`, as built in step 3; it answers a command's waiting run as a window client.

## As built on 2026-12-04 (WP-113): recipes

The calls on recipes, as [step 4's WP-113](development/step-4.md) built them; the document itself is in [the Conductor's note](conductor.md#recipes). Each call's schema is in `engine/own.py` (`recipes/...#params`, `#result`), the calls in `engine/recipes.py`, the checks in `agent/recipe.py` and the table in `recipe_store.py` (version 22).

| Call | Class | Params | Result |
| --- | --- | --- | --- |
| `recipes/list` | Read | `{}` | `{recipes: [{id, name, description, kind, variables, createdAt, updatedAt}]}`, by name with case set aside; `kind` is `steps` or `prompt`, `variables` how many it declares, `description` `""` when it has none. |
| `recipes/get` | Read | `{id}` or `{name}`, not both | `{id, name, document, format, createdAt, updatedAt}`, or null where there is none. |
| `recipes/check` | Read | `{document}` | `{findings, tightens}`. Nothing is stored. |
| `recipes/put` | Write | `{document, id?}` | `{recipe, created}`, `recipe` as a list shows it. With `id`, that recipe is replaced (renamed when the name is another), else a new one is made. |
| `recipes/delete` | Write | `{id}` | `{deleted}`: whether there was one. |
| `recipes/import` | Write | `{document, dryRun?}` | `{findings, tightens}`, and `recipe` and `created` when it was stored. |

**Findings.** Each is `{field, message}`: `field` names the place (`name`, `variables.topic.default`, `steps[2].args`, `settings.limits.max_turns`, `allowedModels[1]`; a list's items are counted from 1, a variable is named by its name once it has a valid one), and the translated `message` begins with the field and a colon. They come in the document's order, at most 50, and then one more, `{field: "recipe"}`, saying there are more. A document over 256 KiB, one nested more than 32 levels, one holding what JSON cannot (NaN, Infinity, a lone surrogate), or one of a newer format gets that one finding alone. A name the document gave that a finding repeats (an unknown field, a setting's key, a role's or a tool's name, a handle) is cleaned (each control and hidden character shown as U+FFFD) and cut to 60 characters; `field` is never empty and at most 200 characters. **`tightens`** is null when there are findings, else what a run of the recipe would change: `settings` (each `{key, value, was, tightens}`: `was` what the layers below give for the profile; `tightens` true when the setting has a direction and the value is stricter than `was`, false for a value that is the same or a setting with no direction, such as `limits.parallel_tool_calls`, which the recipe only replaces), `allowedModels` (the recipe's entries, or null when it narrows none) and `tools` (the recipe's list, or null).

**Names.** A recipe's name is one line of at most 100 characters, with no space at either end, in Unicode's composed form (NFC). Two names that are the same case set aside are one name: the store refuses the second (an index on `casefold(name)`), and `recipes/get {name}` finds a recipe whatever the case asked.

**The profile.** A document is checked against the settings store for the profile a recipe run would have from the caller (`names.run_profile(profile, 'recipe')`): from a window, and in process, `agent`; from a command, `cli`. A looser setting, a wider allowed model and a role bound outside what is allowed are findings for that profile. The tools are the engine's context's; an engine with none checks against no tools.

**Filling.** At load, a placeholder may not stand in a `{"ref": …}` object, inside a handle's braces (`{{text#{{n}}}}`) or in an object's key; each is a finding. At run time (WP-114) a step's variables and its text handles are filled in one pass (`agent.recipe.fill` with a resolver), so that nothing put in is read again.

**Refusals.** `recipes/put` refuses a document with findings as -32068 `RecipeRefusedError`: the message is the first finding's, `data.findings` every one. A name another recipe has is the same error, with the one finding `{field: "name", message: "name: another recipe is named …"}`. An `id` no recipe has is -32067 `RecipeNotFoundError` (`data: {id}`). `recipes/import` never raises for its findings: a name another recipe has is one of them, and nothing is stored with findings or with `dryRun`. A `recipes/get` of both `id` and `name`, a document that is not an object and an unknown param are invalid params.

**Who may call.** As the [table](#who-may-call-what) had it: a marked client may list, get and check, and is refused put, delete and import with `data: {reason: "marked"}`. A command may make every call.

**The notice.** `notifications/recipes/list_changed` `{recipeIds: [id]}` after each put, import that stored and delete that deleted, to every connection, as the other lists' notices (`names.CHANGES`). The window's directory tells its views as the signal `recipes`.

## As built on 2026-12-04 (WP-114): a recipe's run

A recipe runs as a run of kind `recipe` ([step 4's WP-114](development/step-4.md)), in `agent/player.py`; a client builds its request with `agent.request.recipe_params`. Its session is an agent's (`kind: "agent"`), titled by the recipe's name, so a recipe's run and an agent's may follow each other in one session, and the agent's views draw both.

**The request.** The record is `{kind: "recipe"}` with exactly one of `recipeId` (a stored recipe's id), `recipeName` (its name, case set aside) and `document` (a document carried whole), and `values`, the variables' values by name. It takes the common fields, and from a command `canAnswer`, `askWindow`, `yes` and `keep`. A record with none or two of the three, with a field the daemon fills, with `values` over 64 KiB as JSON or with a `document` over a recipe's 256 KiB is invalid params (`values: more than 64 KiB as JSON`), refused before anything is stored: the record is written again with every stretch. A file variable's value is `attachment#k`: the k-th file of the message, counted from 1 in its order among the parts that are bytes (`raw`, stored on arrival) or a stored artifact (`tureen:artifact/…`). The message's text is not read: the daemon writes it.

**What the daemon fills, and keeps.** As the run starts, before anything runs, the record is made the run's own and kept with it, so that a recipe edited or deleted while the run waits changes nothing of it:

| Field | What |
| --- | --- |
| `document` | A stored recipe's document, read as the run starts. |
| `values` | Every variable's value: the one given, else its default. |
| `recipe` | What ran: `{id, name, format, updatedAt}` for a stored recipe (`updatedAt` is its version), `{name, format}` for one carried. |
| `tools` | The tools the session gives an agent's run of the recipe's preset (its `request.tools`, else that preset's default), narrowed to the recipe's `tools` when it lists them. |
| `thinking` | `false`. |
| `system` | A prompt recipe's `system`, filled. |
| `recipeLayer` | The recipe's settings layer (`agent.recipe.layer`), which the executor resolves each call's roles and allowed models with, without knowing the kind. |
| `namesAttachments` | `true` for fixed steps: `attachment#k` in a call names the message's files (`tools.executor.attachments_named`). |
| `preset` | **WP-230 (2026-12-12).** `"agent"` for a recipe for the New Agent (its document's `preset`), written as the run starts; absent for a Conductor's. A client that sends it is refused. |

**A recipe for the New Agent (WP-230, 2026-12-12).** A document may say `preset: "agent"` (`"conductor"` is the default and need not be written; any other value, or `"agent"` with `steps`, is a finding). Its run has the New Agent's preset: the `tools` filled are the New Agent's (a New Agent session's own, else the preset's default for this install), the OS tools among them, narrowed by the recipe's; the system prompt is Tureen's rules, the roles, the folder's rules, then the recipe's `system`. **Its folders are the request's alone:** the record takes `folder`, `allowedFolders` and, from a command, `runGrants`, each as an agent's run takes them, and the run is refused as a New Agent's is without a working folder a grant holds (`loop.AgentKind.refuse`). No field of a document names a folder. A Conductor's recipe whose request names any of the three is refused. `recipes/check` and `recipes/import` answer `tightens.worksInFolder: true` for such a document, which every place that shows what a file would do says as "Works in a folder you choose, with the agent's file and command tools". See [step 9](development/step-9.md#wp-230-a-recipe-for-the-new-agent).

**One kind (WP-270, 2026-12-20).** No client, run record, session, draft or recipe writes `preset` now; it is read where old data holds it. A run works in folders where its record names a `folder`, and has the file tools (the OS tools) only there; a request that names one with no folder is refused in `_unfoldered`'s words. Nothing named, a run has the one default (the New Agent's of before, the file tools left out with no folder); a stored `preset: conductor` keeps the Conductor's default. A recipe works in a folder where it names a file tool or its `preset` is `agent`; the daemon no longer writes `preset` into a recipe's record. `tools/list` still takes `preset`, naming whose default to give. `tureen recipe run --explain --json` says `worksInFolder` where it said `preset`. Schema 37 marks with `preset: conductor` the stored agent sessions and drafts that named neither a preset nor tools. See [step 11](development/step-11.md#wp-270-one-kind-in-the-engine).

**A recipe's check (WP-231, 2026-12-12).** A recipe for the New Agent may hold `check: {command, tries}` (one line of at most 500 characters; `tries` 1 to 3). `recipes/check` and `recipes/import` answer it as `tightens.check` and refuse, at `check.command`, a command the blocked list would refuse and a git line that would change a repository. In a run its call is a `shell` call whose `TOOL_CALL_START` carries `tureen.check: true` and no model's call, in a step named `check N`; an ending the run would have completed with is kept on it as `tureen.closing`. A run that fails on its check ends with `RUN_ERROR` code `check`. A run with a check ends completed only when its last check's call ended `ok`. See [step 9](development/step-9.md#wp-231-a-recipes-check).

The stored message is the recipe's name for fixed steps, or its prompt filled for a prompt, with the files that were sent. In the prompt and the system prompt a file variable reads as its file's name (or `attachment#k`, when it has none).

**Refused at start.** Each of these rejects the run (`TASK_STATE_REJECTED`, its words in the status message) before any call, as a model not allowed does: a recipe not found (`There is no recipe Weekly.`); a document whose check (`agent.recipe.check`, for the run's profile, a stored recipe checked again) finds something (`This recipe cannot run: ` and the first finding); a value that does not fit, a variable the recipe has not, one with no value (the finding's words); a file variable that names no file sent (`variables.photo: name one of the files sent with the run, as attachment#1 for the first.`); and a setting looser than the layers below it, the session's among them, as the settings are resolved with the recipe as their recipe layer (`This recipe cannot run here: limits.max_tool_calls can only be made stricter here.`).

**The recipe layer.** The run's settings are resolved with `agent.recipe.layer(document)` as the recipe layer, between the session's and the request's (`settings_store`), and kept in the record's `settings` as any run's are. Its allowed models and its bound roles are that layer too, for every call the run makes, after an approval and a restart alike (`tools.executor.recipe_layer` reads `recipeLayer`).

**Fixed steps.** No model is asked. Each step is a step of the run, `STEP_STARTED`/`STEP_FINISHED` named `step N: <the tool's title>` (`step 2: Generate Text`), holding the step's one call; a step whose call waited is opened again under the same name in the stretch that takes up its answer. A step's arguments are filled in one pass (`agent.recipe.fill`): its variables, and its handles in text; a value that is one placeholder and nothing else keeps its type. A recipe's handles count what its own steps stored (`text#1` is the first text a step of this run stored, whatever the session held before, as a fresh session's handles would). The load check (`recipes/check`) is only an upper bound: it counts one result for each earlier step whose tool makes that kind, and a tool may store nothing; the run decides, and a handle to nothing a step stored fails the step (`Step 2 (Look) failed: steps[2].args: text#1 names no result of a step before this one.`, code `invalid`). `{"ref": …}` is put in as the session's handle of that result, and a file variable as `{"ref": "attachment#k"}`. The arguments are checked against the tool's schema, and the call goes to the executor as a model's would: the same policy, approvals, limits, roles and risk; it is not a typed call. Its `TOOL_CALL_START` says `filled: true` (Tureen's metadata): its text is not read for `{{handle}}` again, so a value that holds `{{text#1}}` reaches the tool as that text; a `{"ref": …}` is still replaced. A pause is taken between steps; a stop ends the run between steps or during one; a message to the run is refused (`UnsupportedOperationError`).

**A prompt.** The filled prompt is the task of the agent's loop (`agent.loop`), run as an agent's run is, with the record's tools and filled system prompt, under the recipe's layer (its turn limit among its settings); it takes a message while it works, as an agent's run does.

**How it ends.**

- **Completed**, with the answer as the run's artifact `text#1`: a prompt's is the loop's; fixed steps' is the last step's text result (the text its artifact holds as `{{handle}}` gives it, else what a model reads of the result). A limit nobody raised completes the run at it, as an agent's does (`limit`, `note`), its answer the last step's that ran; "allow more" carries on at the step that reached it.
- **Failed at a step** (`RUN_ERROR`, Tureen's metadata `step: N`): `Step 2 (Raise) failed: ` and why, with the call's code (`error`, `rejected`, `refused`, `nobody`, `unanswered`, `invalid` for a step that cannot be filled or does not fit its tool); `Step 2 (kit_priced) cannot run: its tool is not among the tools this run may use.` (code `refused`) before any step runs.
- **Failed on its result** (code `result`): with `result`, an answer that is not JSON fitting the schema (`structured.validate_response`): `The answer does not fit the recipe’s result: ` and what was found; Tureen's metadata keeps `answer` and `validation`.
- **Failed on its check** (code `check`), **since step 9** ([WP-231](development/step-9.md#wp-231-a-recipes-check)): the check's command ended with a status other than 0 after the last try, or was refused, declined, not answered or not started.
- **`resultChecked`.** Only a plain ending has a final answer, and only it is checked: a recipe with a `result` completes with `resultChecked: true` in Tureen's metadata when its answer fits, and with `resultChecked: false` when it completed at a limit, stuck, with its context full or with an approval unanswered, whose answer was not checked.

**With nobody to ask** (`whenUnattended`). A call is unattended when the policy refused it for want of somebody to ask (`nobody`: a command that answers nothing), or when its question was closed at once with nobody there to be told (`unanswered`, its resume entry `unattended`). With `refuse` (the default) the call is refused and the run carries on: a prompt's model reads the refusal and goes on (where an agent's run would end on an unanswered approval), and fixed steps end failed at that step, a refused step being a failed one. With `fail` the run fails at once: `A call to Fetch needed an answer and nobody could give one, and the recipe says to fail then.` (a prompt) or `Step 1 (Fetch) needed …` (a step), code `nobody`. A limit (calls, turns, the budget) nobody can raise, because nobody can be asked or its question was closed at once, completes the run at it with `refuse`, and with `fail` fails it, code `limit`: `The run reached the limit limits.max_turns, nobody could raise it, and the recipe says to fail then.`, or `Step 2 (Look) reached the limit limits.max_tool_calls, …`. A person who chose to finish at a limit is somebody: the run completes. Who may answer is as for any run. **Step 9 (noted on 2026-12-13):** a check not run because nobody was there fails the run with the code `check`, under either value.

**As events.** Fixed steps, `kit_read` then `kit_store`, with no question:

```
RUN_STARTED
STEP_STARTED "step 1: Look"   TOOL_CALL_START/ARGS/END (filled)  TOOL_CALL_RESULT   STEP_FINISHED
STEP_STARTED "step 2: Keep"   TOOL_CALL_START/ARGS/END (filled)  TOOL_CALL_RESULT (artifactUrls)   STEP_FINISHED
RUN_FINISHED (result), the artifact text#1: the text step 2 stored
```

A prompt runs as an agent's run: `STEP_STARTED "turn 1"`, the model's text and calls, their results, `STEP_FINISHED`, and so on to `RUN_FINISHED`.

**As built on 2026-12-05 (step 7, to WP-181).** `changes/revert` is a window's call alone; "from a command for a command's session" is not built. `folders/list` also answers `containment` (`mode`, `cause`, `sentence`, `landlock`), and a folder's record carries `repositories` and `gitHeld`; `folders/update` takes `repositories: "rescan"`; a folder's secret environment values come in as `{"secret": "<value>"}` and are answered as `{"secret": true}`. A request of kind `tool` may carry `folder` and `allowedFolders`. `tools/list` takes `preset`, or a session's `contextId`, and lists by that preset's sources. A progress activity of an `os` tool may carry `output`. A question's facts gained `change` (a write's diff), `where` and `stoppable` (a command), `git` (a git operation); a result's metadata gained `facts`. A `TOOL_CALL_START` made from a search/replace block carries `block`. The `CUSTOM` event `io.github.jackrabbithanna.Tureen:editFormat` suggests the other edit format.

**As built on 2026-12-05 (WP-182).** A question's facts gained `notes` (`[{kind, text}]`) and, for a command, `seconds`. `changes/revert` takes `forced`, a list of change ids. The `CUSTOM` event `io.github.jackrabbithanna.Tureen:uncommitted` (`{folder, text}`) says a run started in a repository with uncommitted changes.

**As built on 2026-12-05 (WP-183).** `folders/add` takes `shown`; a refusal's data may carry `path`, and `moved` is a reason. A folder's record gained `suggestedBinds`, `holdsOwn` and `networkSentence`; `containment.sentence` is filled in the contained mode too. The notice `notifications/folders/list_changed` (`{}`) is sent when the granted folders change.

**As built on 2026-12-06 (WP-184).** An agent request from a command may carry `runGrants` (`[{path, homeConfirmed?}]`): folders granted for that run alone, checked as `folders/add` checks one, kept in the run's record and never in the store. A write's and an edit's result metadata carry `facts` (`path, created, added, removed`).

**As built on 2026-12-06 (WP-179).** A folder's record gained `remotes` (`[{repository, remotes: [{name, address}], unread, now?}]`). A git question's facts gained `remote`, `address`, `branch`, `commits`, `head`, `transport`, `host`, and a pull's answer `reaches`.

**As built on 2026-12-12 ([WP-221](development/step-9.md#wp-221-small-faults)).** `folders/list` and a folder's own record bound the git they start for repositories whose configuration changed: eight starts for one listing and five seconds (`tools.git.LOOK_MOST`, `LOOK_SECONDS`). A repository past the bound, one that did not answer or whose git failed has `notLooked: true` in its entry of `remotes`, a new and optional field.

**As built on 2026-12-06 (WP-191).** A folder's record gained `showSecrets`, which `folders/add` and `folders/update` take. A command's result facts gained `covered`.

**As built on 2026-12-06 (WP-192).** `folders/list`'s `containment` gained `network` (`{scoped, ports, why}`): the Landlock rules a contained command with the network on runs under.

**As built on 2026-12-06 (WP-188).** A server's record gained `contained`, `containedFolders` (`[{path, write}]`) and `suggestedFolders`; `servers/add`, `servers/update` and the test of a server take the first two for a server over stdio. `servers/list` gained `sandbox` (`{available, why}`).

**As built on 2026-12-12 (WP-224).** A server's record gained `containedNetwork` (on to begin with): whether a contained stdio server's sandbox has the network. `servers/add`, `servers/update` and the test of a server take it; a change of it ends the server's connection.

**As built on 2026-12-12 (WP-232).** A server's record gained `roots` (a boolean, off to begin with): whether the server is told the folders of a New Agent's run that asks while one of its calls waits. `servers/add`, `servers/update` and the test of a server take it, a value that is no boolean refused; a change of it ends the server's connection and resets nothing. No call and no notification is new.

**As built on 2026-12-28 ([WP-406](development/step-21.md#wp-406-a-run-on-one-connection)).** No call and no notice changed. The daemon keeps a WebSocket to the ChatGPT plan host for each run that uses a plan and for each of its sub-agents (`chatgpt_lines`), closed with the run; a client sees nothing of it but the figures of a reply's cached tokens.

**As built on 2026-12-28 ([WP-410](development/step-21.md#wp-410-fewer-questions-and-no-counted-limits-by-default)).** `folders/list` gained `newTrust`, `ask` or `trusted`: the level a folder is granted at now, `trusted` where `approval.write` resolves to `never` for the profile `agent`. `folders/add` takes an optional `contextId`, the session the folder is granted for, and is not believed about `trust: trusted`: the daemon resolves the setting again, with that session's own settings, and grants at `ask` where it does not allow without asking or where `homeConfirmed` was needed. A call that names no level grants at `ask`; `folders/update` takes any level, as before. The setting `approval.host_search` is read for the profiles `tab` and `agent` alone; for `cli` and `mcp` the host's search goes by `approval.network`. An approval's question for a command asked under `once_per_run` carries a note that its yes covers the run's later commands, and the answer is kept with `covers`.

**As built on 2026-12-06 (WP-185).** In the Flatpak `folders/list` gained `workspace` and `containment.kind`. Two calls of a window: `workspace/files` and `workspace/export`.

**As built on 2026-12-06 (WP-186).** In the Flatpak a folder's record gained `seen`, `place` (`workspace`, `dialog`, `permission`) and `placeSentence`; `path` is always the real one.

**As built on 2026-12-06 (WP-187).** `containment.kind` gained `host`: commands in this computer's bubblewrap, started through the Flatpak's host-command service.

**As built on 2026-12-11 (WP-208): the quick ask's session.** A fourth origin, `quick`: a chat no list, search, count, export, pin or Clear History shows (`sessions/list` with no origin lists every origin but it, and no listing may name it; a find in a session does not search it), and no notice tells of (`notifications.window_run`, `told_of`). A chat request's record may carry `quick: true` (a field every kind's record parses; any kind but `chat` is refused): sent by a window on the request that makes its session; a later turn in it needs no field, and the daemon writes `quick: true` into the record of every run of the session (`records.is_quick`). A connection of any kind but `window` (in process: the `tab` profile) that sends one, or a turn in such a session, gets `ClientNotPermittedError` (-32050, no reason). A request that names `tools`, `toolNames`, `knowledge`, `preset`, `recipeId`, `recipeName` or `document` with a value, a kind other than `chat`, or a message part that is not text, is invalid params naming the field (`metadata/<EXT>/<field>`, `message/parts/<n>`); `quick` on a session there already that is not a quick ask's names `quick`. `drafts/save` naming such a session is invalid params (`draft/contextId`). `sessions/delete` deletes it as any session; the daemon deletes every one left, as it starts, beside the single responses' (`Runtime.delete_quick_sessions`), but one whose run works. **Continue:** `sessions/update {origin: "window"}` moves it to the history, once, from a window alone (anyone else: -32050); it keeps the title its first message gave it, as a chat's. `quick` to anything else, and anything to `quick`, are invalid params.

## As built in step 9 (2026-12-13)

What [step 9](development/step-9.md) added or changed in the protocol. The notes of 2026-12-12 above have each in full; the rows and paragraphs that step 9 made incomplete carry a note of 2026-12-13.

| What | Where on this page |
| --- | --- |
| `settings/export` (Read), `settings/import` (Write), `settings/imports` and `settings/confirmImport` (Window); `notifications/settings/import_waiting`; the errors `-32072` and `-32073` ([WP-227](development/step-9.md#wp-227-the-settings-file-and-its-export), [WP-228](development/step-9.md#wp-228-import-what-is-applied-and-what-waits)) | [Settings](#settings) |
| `hosts/update` answers `keyRemoved` where the address moved to another origin ([WP-223](development/step-9.md#wp-223-a-changed-address-asks-for-the-key)) | The hosts' calls |
| A chat's `supersedes` is checked by the chat kind; `sessions/export` and replaced turns ([WP-225](development/step-9.md#wp-225-replaced-turns-in-the-chat-and-the-export), [WP-226](development/step-9.md#wp-226-run-again-and-edit)) | The request's record; the sessions' calls |
| A recipe's `preset` and `check`; the request of kind `recipe` with `folder`, `allowedFolders`, `runGrants`; the ending `check` ([WP-230](development/step-9.md#wp-230-a-recipe-for-the-new-agent), [WP-231](development/step-9.md#wp-231-a-recipes-check)) | [A recipe's run](#as-built-on-2026-12-04-wp-114-a-recipes-run) |
| A server's `containedNetwork` and `roots` ([WP-224](development/step-9.md#wp-224-a-contained-servers-network-switch), [WP-232](development/step-9.md#wp-232-mcp-roots)); no call and no notification is new for roots | The servers' notes at the end of the step 7 section |
| `notLooked` in a folder's `remotes` ([WP-221](development/step-9.md#wp-221-small-faults)) | The folders' notes |
| A daemon told to end fails its working runs as `interrupted` ([WP-237](development/step-9.md#wp-237-what-the-flatpak-showed)) | The take-over; the engine's stop |

No event and no reason to wait was added in step 9.

**As built on 2026-12-17 (WP-253): a PDF's pages.** `artifacts/write` takes an optional `pages` (an integer of 1 or more, refused for any type but a PDF's) and the daemon keeps its own count, never the client's: it counts a PDF's pages as it stores the file, null for one it cannot read. A draft's attachment in `drafts/get` and a context message's document carry `pages` where the store has one. A run's end may say `historyDocumentsOmitted`, as `historyImagesOmitted` is said, where earlier PDFs were left out for a model that reads none.

**As built on 2026-12-18 (WP-256, WP-257): the agents of one run.** No event and no call is new. An agent's run may hold sub-agents the model started with `spawn_agent` ([step 10](development/step-10.md#wp-257-a-sub-agent-in-a-run)):

- **Each event of a sub-agent carries its id as `subagentRunId`;** the run's first agent's carry none. A reader of the log for a model takes one owner's events alone.
- **`SUBAGENT_STARTED`** names the call that started it in `parentToolCallId`, and holds the sub-agent's record under Tureen's key as `agent`: `name`, `number`, `target` and `tools`. The reader puts the sub-agent under that call.
- **A sub-agent's end:** `SUBAGENT_FINISHED` with `result` `{handle, artifactUrl}`, its answer kept as a text of the run, and the loop's closing figures in its metadata; `SUBAGENT_ERROR` with the loop's code for a failure, or `cancelled` for one stopped (`runs/stopSubagent`, or the run's end); `SUBAGENT_FINISHED` with the outcome `suspended` where the stretch ended to wait.
- **A sub-agent that was suspended is announced again,** under the same id and the same `parentToolCallId`, first in the next stretch, and goes on from the log. The ordering rules hold what is announced for each stretch, so this needs no change to them.
- **A run that ends** (its first agent's answer, a failure, a stop) ends each working sub-agent first: none is left suspended in a run that will not go on. A waiting run that is cancelled is the exception: its sub-agents stay suspended in the log.
- **A sub-agent asks nothing:** no interrupt carries a sub-agent's id yet ([WP-259](development/step-10.md#wp-259-approvals-questions-and-limits-over-a-runs-agents) changes this).
- **Inside the engine,** a kind may look at a pause without taking it (`RunContext.pause_asked`) and close what one sub-agent left open as a stop closes everything (`RunContext.close_owned`). Neither is on the wire.
- **The setting** `limits.agents_at_once` (3, from 1 to 8) is a run's, by profile and session.

**Settled on 2026-12-18, before [WP-259](development/step-10.md#wp-259-approvals-questions-and-limits-over-a-runs-agents) is built: how one agent's question stops the rest.** Written by the lead first, as the package asks; what is built is added under it.

- **A question from any agent is the run's question.** The stretch ends with `RUN_FINISHED` and the outcome `interrupt`, as for any question, holding every interrupt that is open then, whoever asked.
- **Every other agent comes to its next safe point first,** as for a pause: an agent in the middle of a request or a round of calls finishes it, and no agent begins a new request once one has asked. So the person is asked as soon as the turns in flight have ended, and no agent works on while the run waits. The other way, where the rest go on until none can, would ask late and was not taken.
- **Each agent that waits is written suspended** before the stretch's closing event: the one that asked with its interrupts' ids (`SUBAGENT_FINISHED`, outcome `{type: suspended, interruptIds}`), the others with none. The run's first agent has no such event; it waits as it does today.
- **An interrupt names who asks:** a sub-agent's carries its id as `subagentRunId`, and under Tureen's key `agent`: `{id, name}`. The first agent's carries neither, as today.
- **Questions that come together are asked together.** If two agents ask at their safe points, the stretch ends with both sets of interrupts. A limit of the run (Maximum tool calls, the cost budget) that more than one agent reaches is one interrupt for all of them.
- **The answer opens the next stretch,** as today (`resume`, by interrupt id). Each agent takes up its own calls with the answers given for them, and each that was suspended is announced again and goes on. An answer "for this run" or "for good" is the run's, and covers every agent's later calls. A "no" is the result of that agent's call.
- **With nobody to ask,** a sub-agent's call that would be asked about is refused as the run's own would be, and the stretch does not end.
- **After a restart of the daemon** with a question open, the answer is taken the same way: nothing of an agent is kept that the log does not hold.

**As built on 2026-12-18 (WP-258): a sub-agent announced again, and what its parent is told.** No event and no call is new.

- **A sub-agent that has ended may be announced again in the same stretch,** under the same id, the same `parentToolCallId` and the same parent, to go on (its parent sent it more to do). One still active is refused, as before, and so is one that names another parent. A reader makes a further item for it under the same call.
- **A sub-agent announced again can be stopped alone again** (`runs/stopSubagent`): the run forgets that it was stopped before.
- **A sub-agent closed by its parent** ends with `SUBAGENT_ERROR`, code `closed`.
- **A reply an interrupt cut** ends with `interrupted: true` under Tureen's key. It is kept in the log and never sent back to a model.
- **What a parent is told of an ending** is a `user` text message of the run's first agent whose start carries `agentEnded` under Tureen's key, the sub-agent's id: the run's words, not the person's. A client that draws the person's messages should not draw it as one.
- **A run does not complete while a sub-agent works:** its first agent's reply with no call is kept as a reply, and the stretch stays open until every sub-agent has ended and its ending was told.

**As built on 2026-12-18 (WP-259): how one agent's question stops the rest.** Built as settled above, with these points added or made exact.

- **The outcome:** one `RUN_FINISHED` whose interrupt outcome holds every open question of the run's agents. Each waiting sub-agent ends the stretch with `SUBAGENT_FINISHED` and the outcome `suspended`; the one that asked names its `interruptIds`. The run's first agent writes no such event.
- **Who asks:** a sub-agent's interrupt carries `subagentRunId` and, under Tureen's key, `agent: {id, name}`; its message begins with the sub-agent's name. The first agent's interrupt is as it was, byte for byte.
- **A limit of the run** (tool calls, cost) is one interrupt that names no agent. Where several agents reached it, its `calls` hold every agent's waiting calls; each call's own start says whose it is.
- **A question and a pause never go out together.** Where a question is open as the stretch ends, the pause is dropped.
- **A sub-agent stopped or closed after it asked** asks nothing: its question is left out, its waiting calls get their stopped result. Where nothing is then left to ask, the stretch does not end.
- **`expiresAt`** of each question counts from the stretch's end.
- **The next stretch:** the first agent's calls are taken up first; each suspended sub-agent is then announced again and takes up its own. Where taking up the first agent's calls ends the run, each sub-agent's waiting call gets a result with the code `run_ended` and each sub-agent an end.
- **A server's question inside a sub-agent's call** that is put to nobody is recorded as a sub-agent whose `parentSubagentRunId` is that sub-agent.
- **`close_owned`** also closes the calls an owner started in an earlier stretch and took up in this one.

**As built on 2026-12-18 (WP-260, WP-261): agents in one folder, and a recipe as a sub-agent.**

- **A call that did not run:** where the stretch ends to wait while a call still waits its turn behind another agent's call on the same files, the call ends `cancelled` with the code `not_run`. It is not counted toward Maximum tool calls.
- **An agent's request record gains `agentRecipes`:** a list of saved prompt recipe ids, the recipes the run's agents may start as sub-agents, in the order they are named to the model. It is filled as `tools` is: from the request, else from the session's settings. An id the request names that is no saved prompt recipe is refused as the run starts.
- **A recipe's sub-agent** is announced as any sub-agent; under Tureen's key its record holds `recipe: {id, name, updatedAt}`, the recipe's `document` as it was at the spawn and the `values`.

**As built on 2026-12-18 (WP-262): what the views read, and the default.**

- **The five tools of sub-agents are part of the New Agent's default tools** where a run's kind offers them: a run or a session that names no tools has them. `tools/list` for a New Agent's preset or session lists them in its default. Never a Conductor's, a recipe's or a sub-agent's.
- **A sub-agent announced again** is a further item of the reader's, named by its stretch; a view takes the items of one `subagentRunId` for one agent, and its state from the last.
- **An agent's state for a person:** working; waiting for an answer (its suspended end names interrupts); waiting (suspended with none); ended; failed; stopped (`cancelled`, and `closed`). Under a run that has ended, one left suspended or working is stopped.

**As built on 2026-12-18 (WP-263, WP-264): a time limit, and a project's instructions file.**

- **A limit's question** (`tureen:limit`) may name the key `limits.max_minutes`: `value` the setting's minutes, `raised` what was granted (a fraction is possible), `over` how far past, `raise` what Allow More adds (the setting and how far over). A run that meets it with nobody to ask ends with `RUN_ERROR`, code `limit`.
- **A folder's record** has `instructions`: `ask`, `yes` or `no`. `folders/update` takes it; `folders/add` does not.
- **`CUSTOM` `tureen:instructions`**, the run's own, written at most once, before the run's first request: `{folder, file, bytes, cut, content, text}`. `content` is the file's text as every request of the run sends it; `text` is the note a view shows. A view never shows `content`.
- **The question whether to read the file** is a `tureen:question` with the options `read_instructions` and `skip_instructions` (kinds `allow_always` and `reject_always` where the answer is kept on a grant, `allow_once` and `reject_once` for a folder granted for the run alone), and Tureen's member `instructions: {folder, file}`.

**As built on 2026-12-18 (WP-265): an agent's plan.** An `ACTIVITY_SNAPSHOT` of the type `plan`: `messageId` `plan` for the run's first agent, `plan-{subagentRunId}` for a sub-agent (with its `subagentRunId`); each stands in place of the one before. Its content is `{steps: [{step, status}], explanation?, callId}`, a status one of `pending`, `in_progress`, `completed`. A summary's value may carry `plan: {plan: [...], explanation?}`. A result of `update_plan` keeps the fact `plan: true` and is allowed `by` `own`.

**As built on 2026-12-19 (WP-266): commands that keep running.** A result of `shell` may keep the facts `running: true` and `handle` (`c1`…): the command was handed back. The tool `command` (source `os`) takes `{handle, action, seconds?, input?, close?}`; its `wait`, `read` and `stop` are allowed `by` `running`; a wait that only waited carries the waiting mark and is not counted. A question about `send` has `askEvery` and offers once or no alone.


**As built on 2026-12-20 and 2026-12-21 (step 12, WP-282 to WP-285): the plan is the session's, a sub-agent's plan, a plan approved first.** The `CUSTOM` names of this section are written short: `tureen:planGiven` is `io.github.jackrabbithanna.Tureen:planGiven` (`events.PLAN_GIVEN`), and so `planAnswered`, `planningBegun` and `stretchModel`: a custom event's name begins with the app's id. An interrupt's reason, `tureen:question`, is as written.

- **`sessions/plan`** (WP-282; its row is among the calls above) gains `approval` and its `text` is set (WP-285): `approval` is null or `{at, taskId}`, and `text` the approved plan's text, both from the session's mark.
- **A session's record gains `planApproval`:** null, or `{at, taskId}`: when the person approved a plan and in which run. The text is not in it. Only the engine writes it, when the person approves. **`sessions/update` takes `planAgain: true`,** which clears it and takes no other value; no `settings`, `settingsChange`, `sessionSettings`, recipe or agent can set it. Kept in the column `plan_approval` of `sessions` (schema 39).
- **The setting `approval.plan_first`** is a switch, off by default, of a session and of a profile. A layer under a person's own (a recipe's, a request's, an imported agent's) may turn it on and not off: a switch's direction `on`.
- **`CUSTOM` `tureen:planGiven`** (WP-282): the run's first agent's, written at most once before its first request, `{plan, taskId, done, count, content}`; `content` is the note every request sends after the run's first message from the user. **A sub-agent has one of its own** (WP-284), with its `subagentRunId`, `{plan, done, count, content}`, where `spawn_agent` gave it a plan: its plan's `ACTIVITY_SNAPSHOT` (`plan-{subagentRunId}`) is written with it, before the child's first request. Where an approved text is too long for one result, the value holds `planTextHeld` `{digest, words}`: the words that name the stored text's handle, used again by a summary.
- **`CUSTOM` `tureen:planningBegun`** (WP-285): `{again}`, written once by the run's first agent before its first request where the run begins by planning (`again`: the request itself asked, as `tureen run --plan-first` does). A run is planning while its log holds this event and no approval: decided once, as the run begins, so a mark set or cleared later changes the next run and not this one.
- **While a run plans, the policy refuses** a call of the class `write` or `paid`, and one whose risk says it changes something though its class is neither (`git` with `fetch` or `push`), with the code `planning`; no rule, `--yes`, trust or earlier answer lets it through. A command not on the unasked list runs in the sandbox with the run's folders read-only, or where none can be started is asked about every time (`allow_once` or `reject_once`); `stdin` is refused and no command is kept past its call.
- **The plan's question** is a `tureen:question` with Tureen's member `planApproval`: `{plan: {steps, explanation?}, answer, messageId}`, the plan as it stands and the answer that ended planning. Options: `plan_approve`, `plan_revise`, `plan_stop`. Its answer: `{optionId, message?}`, `message` being the person's words with `plan_revise`. It expires as any question does.
- **`CUSTOM` `tureen:planAnswered`:** `{messageId, choice, content}`, `choice` `approved` or `sentBack`; `content` is the note the model reads after the answer it follows, in every later request. Words sent back are a message of the user's, as one sent to a working run is.
- **A closing's figure `planNotApproved`:** `nobody` (nobody could be asked), `late` (no answer within `approval.wait_seconds`) or `unanswered` (the asker gave up); the run then completes with the plan as its answer. `tureen run` ends with status 3.
- **`spawn_agent` takes `plan`** (WP-284), a list of steps' texts; `wait_agent` and `list_agents` give `plan: {done, steps, inProgress?}` for a child that has one, and `wait_agent` also `list` (the steps as written) for a child that ended with steps not completed, with `leftOut` where it was cut to fit.
- **A cleared plan** (WP-282) is an `ACTIVITY_SNAPSHOT` of the type `plan` whose content has `steps: []`; a view draws no row for it (WP-283).
- **A model for planning (WP-289, 2026-12-21):** a built-in role `planner`, of the kind chat (schema 40). **`CUSTOM` `tureen:stretchModel`:** `{hostId, hostName?, model, why}`, the run's first agent's, written before a stretch's first request where its model is not the one the run's record or the log last said: `why` is `planning` (the planner's, while the run plans first), `approved` (the orchestrator's, taking over at the approval) or `changed` (any later change). A reader takes a reply's model from the newest before it, else from the record. The plan's question's `planApproval` may hold `models: {planner: {hostId, model}, orchestrator: {hostId, model}}` where the two differ.
- **A run's end and its plan (WP-286), the plan on the command line (WP-287):** nothing new in the protocol; `tureen history plan` is `sessions/plan`.
- **The plan's question and a version (step 14, WP-331):** the question's `planApproval` gains `version`, the plan document's it asks about; its `answer` is the answer's first 2,000 characters, and its `plan.steps` may be empty. An answer's payload may carry `version`; one that names another than the question's is refused as a generation mismatch whose `data.reason` is `planVersion`, and the question stands. `PlanApproval` gains `version` (not there for steps approved with no document).
- **A plan document cleared (step 14, WP-334):** a version whose `size` is 0 is one the agent cleared the document with; while it is the newest of the turns that stand, `sessions/planDocument` gives `document: null`, and `versions` still lists it. Its activity has `size: 0`.
- **Cleared by the person (step 14, WP-322b, 2026-12-25):** `sessions/clearPlanDocument` writes the same version of `size` 0, and nothing tells the two apart in the store. A person's clearing has no activity in any run's log; a reader of the log alone does not see it, and reads `sessions/planDocument`.
- **Who cleared it, and a version restored (step 21, WP-418, 2026-12-28):** `sessions/planDocument` has `clearedBy`, `agent` or `person`, only while the document is cleared. Nothing new is stored for it: the agent's clearing is a `planDocument` activity with that version in its run's log, and the person's is in none and is written only while no run is open. Should Tureen end between the agent's write and its event, the answer would be `person`. `sessions/restorePlanDocument` writes a kept version's text as the newest; the approval's mark is not touched, so it stands again by `plan_first.stands`, and the page says the approved version's number, which is not the new one's.
- **Questions with options (WP-290, 2026-12-21):** a call's own question. A `tureen:question` with `toolCallId` and, under Tureen's key, `asker: executor`, `question: call`, `tool` (the tool's name) and the tool's facts; for `ask_user`, `askUser: {questions: [{question, options: [{label, description}], recommended?: index}]}`. Its `responseSchema`: `{answers: [...]}`, one item for each question, `{label}` (one of that question's labels) or `{words}` (1 to 2,000 characters). The next stretch runs the call again with the answer and writes its result then; expired or cancelled, the call's result says so and the run goes on. The result's facts hold `asked: true`: not counted toward Maximum tool calls.
- **`skills/remove`** (WP-306, 2026-12-22), the Write class, not a marked connection's: `{place, name, folder, path?, delete?}` gives `{removed: true, link?: true}`. It removes a skill of Tureen's library and drops its row; `folder` is the row's own as `skills/list` gave it, compared and never opened. To the trash, or for good with `delete: true`; a link is unlinked either way (`link: true`) and what it leads to stays. `SkillRefusedError` with `reason`: `place` (any other place, or a library whose real folder is, holds or lies in another place's), `inside` (not directly in the library), `noTrash` (the folder is as it was; the caller may ask again with `delete`), `tooMuch`, `notDeleted` (nothing went; or, as the message says, a part is left, and the row is dropped). `SkillNotFoundError` where the library holds no such skill at that folder and none of its name went by hand. Each removal sends `notifications/skills/list_changed`.
- **Skills from an archive** (WP-307, 2026-12-22): four calls, the Write class, not a marked connection's nor an outside client's. The archive is always a zip written with `artifacts/write`; the engine opens no path a client names, and a chosen folder is packed by the client (`skills.packing`). A preview is its connection's, as an imported document's is: gone as it closes, after an hour, when it is discarded or its last skill is installed; 8 are held in all, 4 of one connection.
  - **`skills/unpack`** `{artifact, name, kind?}` (`kind`: `zip`, or `folder` for one the client packed; 120 seconds) gives `{id, name, skills, refused, more, left, moreLeft}` (`left`: 1,000 paths at most, `moreLeft` the rest). The artifact is let go once read. `skills`: rows as `skills/list` has them, `folder` being the path in the archive and `on` what it will be, with `findings: {warnings, notes}`, `fileCount`, `size`, `hides` (the places whose skill of the name is on) and `replaces` (null, or `{folder, on, compared, changedSinceInstall, added, removed, changed, more}`, `on` whether the one in the library is on now, 50 names of each kind). `refused`: `{folder, reason: {code, facts}}`, whose words are `skills.words.fault_words`. An archive that is not taken is `SkillRefusedError` with `reason: "archive"`, `code` and `facts`; else `notUnpacked`, `noRoom` (less than 256 MiB free), `late`, `stopped` or `tooMany`. One archive unpacks to 64 MiB at most and all that is held to 128 MiB: the skill past either and those after it are in `refused` (`unpacks_too_large`, `held_too_large`). Each name of an archive in `facts`, `folder`, `left` and a finding is a line with every hidden character shown, 200 characters at most.
  - **`skills/fetch`** `{address}` (WP-308, 2026-12-22) begins a job and gives `{jobId}`: the skills an address on GitHub names, fetched by the daemon at one commit from `api.github.com`, `raw.githubusercontent.com` and `codeload.github.com` alone, with no key, and held as `skills/unpack` holds an archive's. `address`: `owner/repo`, `owner/repo@REF`, a repository's page (with or without its `https://`), a folder's (`/tree/…`), or a `SKILL.md`'s (`/blob/…`, or on `raw.githubusercontent.com`); another is `SkillRefusedError` at once (`reason: "archive"`, `code`, `facts`). The job (`kind: "skillFetch"`, two at a time) names no repository but in an error; its `result` is `{id}`, the preview's, which belongs to the connection that made the call; `jobs/cancel` ends it, and so does that connection's closing. A failed one has `errorData`, what `SkillRefusedError`'s `data` would be, with `refused` where skills were found and none could be taken, and `github` as below. The codes of GitHub's own (`github_hour`, `github_repository`, …) are in `skills.words.FAULTS`.
  - `skills/fetch` also takes `via` (WP-309): `{kind: "skillsmp", page?}`, that the address is a result of SkillsMP's. It is kept in the `source` of each skill installed, `page` only where it is an address on `https://skillsmp.com/` of 300 characters at most.
  - **`skills/check`** `{names?}` (WP-310, 2026-12-22), the Write class, not a marked connection's nor an outside client's: a job (`kind: "skillCheck"`) that asks GitHub whether the library's skills from a branch there have something newer, one question each, or those named. Its `status` says how far it is; its `result` counts what it found, with `message` where some were not asked about, the hour of questions being used up. Each skill's own is its row's `update`. A skill at a tag or a commit is marked `pinned` with no question. `SkillRefusedError` with `reason`: `notGitHub` (a named one from a zip, a folder or by hand), `checking` (one is on its way). Nothing else asks this question: not the daemon's start, not `skills/list`, not an install.
  - `skills/fetch` takes `{update: NAME}` in place of `address` (WP-310): the library's skill of that name fetched again from its branch and folder, and that one alone. `reason`: `notGitHub`, `pinned`, or in the job's error `renamed` (the folder now holds a skill of another name). `skills/install` takes it as any replacement, with `replace: true`; the switch is kept, and `scripts` is no unless said.
  - `skills/preview` `{id, name}` of an update has `updates`: `{from, lines, more, findingsBefore, changedHere, scriptsAllowed}`: the commit it was installed at; the lines of `SKILL.md` that differ (`{kind: "same"|"added"|"removed", text, skipped?}`, three the same around each, 400 lines of 500 characters at most, `more` past those, null where the two are too long to compare within 2,000 lines and two seconds); what the check found as the one there was installed; whether it was changed on this computer since; whether its scripts may run now.
  - **`skills/preview`** `{id}` gives a preview again as `skills/unpack` does, and for one from GitHub `github: {remaining, reset}` where it is known: the questions GitHub still answers this hour, and when the hour ends, in seconds since 1970. `{id, name}` gives one of them in `skills/get`'s shape, with `findings` whole (`{code, level, file, line?, facts}`, 200 at most and `moreFindings`), `checkVersion`, `addresses` (`{address, file}`), `hides` and `replaces`.
  - **`skills/install`** `{id, skills: [{name, scripts?, replace?}]}` (120 seconds) gives `{installed: [{skill, replaced, old, message?}], failed: [{name, reason, message}], held}`. Each stands or falls alone: `exists` without `replace`, `several`, `inside`, `taken`, `changed`, `noScripts`, `notInstalled`, `notHeld`. New, a skill is on; one that replaces another keeps its switch, and one that replaces a folder never switched on (put there by hand) is off, as that one was. `old`: `trash`, `deleted`, `unlinked`, `left` or null. `left`: neither the trash nor a deletion took the one replaced; it stays in the library as `NAME (replaced)`, and `message` says where. A folder of such a name in Tureen's library is no skill: `skills/list` has it in `unread` with the reason `replaced`, and `skills/remove` does not find it. The whole call is refused with `place` for a library in another program's folder, or on another file system than the scratch folder. One `notifications/skills/list_changed`.
  - **`skills/discard`** `{id}` gives `{discarded}`.
  - A row of `skills/list` gains `source` (`{kind, name}`, or of one an agent wrote (WP-312) `{kind: "session", session, title, at}`, or from GitHub `{kind: "github", owner, repo, ref, refKind, commit, path, at}`, `refKind` being `branch`, `tag` or `commit`, and `pathCommit` where it is known), `update` (WP-310: null, or `{state, checked, commit?}`, `state` being `current`, `update`, `gone` or `pinned`), `findings` (`{warnings, notes}`) and `changedSinceInstall`, each null for a skill Tureen did not install; `skills/get` has `findings` whole, `checkVersion`, and `installedAt` (seconds since 1970, null for a skill Tureen did not install).
- **SkillsMP** (WP-309, 2026-12-22): three calls. None is an outside client's.
  - **`skillsmp/status`** `{}`, Read: `{hasToken, keyring: "available"|"locked"|"absent", left?: {remaining, limit?}}`. `left` is what SkillsMP last said is left of the day, held in memory. The token itself is in no answer.
  - **`skillsmp/setToken`** `{token}` or `{clear: true}`, the window's alone (120 seconds, the keyring's): `skillsmp/status`'s answer. `CredentialRefusedError`, in words, for what is no token or where the keyring would not; no refusal quotes what was sent.
  - **`skillsmp/search`** `{q, sort?: "stars"|"recent", page?}`, the Write class, not a marked connection's (45 seconds): one GET to `skillsmp.com`, no redirect followed, with the token where one is kept. `{results: [{name, author?, description?, stars?, updated?, page?, address?}], page, more, dropped, left?, without?: "locked"}`: 50 results at most; `updated` a date (`YYYY-MM-DD`); `page` SkillsMP's own; `address` GitHub's, only where `skills/fetch` takes it; `dropped` how many had no name; `without`, that the token was not sent, the keyring being locked. A failure is `SkillRefusedError` with `reason: "search"`, `code` and `facts` (`skills.words.fault_words`; `facts.said` is what SkillsMP said, one line), or `reason: "stopped"`.

**As built on 2026-12-27 ([WP-395](development/step-20.md#wp-395-the-renderer)).** `diagrams/draw`, the Read class: `{source, scheme: 'light' | 'dark', check?: true}`. A Mermaid source that draws gives `{type, width, height, svg, title?, description?, text?}`; with `check`, the same without `svg` and `text`. One that does not gives `{error: {reason, message, line?, column?, hint?}}`, `reason` one of `syntax`, `unsupported`, `limit`, `timeout`, `failed`, `unavailable`: a faulty diagram is a result, never a JSON-RPC error. `message` and `hint` are English. The call writes nothing and asks nothing outside the computer; it waits on its own thread, at most 60 s for the diagrams before it and 10 s for its own, and the client's deadline is 100 s.

**As built on 2026-12-28 (step 20, WP-400 to WP-402).** Three more calls of the Read class, and one flag:

- `tools/list` takes `clients: true` and then also lists the tools for outside MCP clients alone (`render_diagram`). Tureen's MCP server and the Preferences page pass it.
- `sessions/diagrams` `{contextId}` gives `{diagrams}`: each named diagram that is not removed, with its newest `title` and `version` and every version kept.
- `sessions/diagram` `{contextId, name, version?}` gives `{diagram, versions}`: one version with its `source`, the newest where no number is given; `diagram` is null for none.
- `runs/outline` `{taskId}` gives `{ended, ending, tools, agents, name?}`: which tools each agent of a run used, how often and how many calls failed, and how each ended. Names and numbers only.
- A plan's approval may carry `diagrams: {name: version}`, the versions of the named diagrams the approved text shows.
