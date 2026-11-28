# Engine protocol: specification

**Draft 1, 2026-11-27. Not yet discussed.** This is the first written form of the protocol decided in [Decisions: Engine interface and protocol](decisions/engine-interface-and-protocol.md). It says what the daemon and its clients send each other. Nothing here is built.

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
| ACP | Version 1, read on the web for the overview. **Not checked again for this draft.** | The four kinds of permission option. |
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
  "clientInfo": {"name": "tureen-window", "version": "0.22.0"},
  "serviceParameters": {"A2A-Version": "1.1", "A2A-Extensions": "https://github.com/jackrabbithanna/tureen/protocol/engine/v1"},
  "agUiProtocolVersion": "1.0"
}}
```

| Field | From | Meaning |
| --- | --- | --- |
| `protocolVersion` | **Tureen** | The version of this binding. Whole numbers; a client and a daemon that differ follow the [upgrade rule](decisions/process-model.md#pm7-the-daemons-life). |
| `serviceParameters` | **A2A** | A2A's service parameters, which its HTTP binding sends as headers on every request. Here they are stated once for the connection. `A2A-Version` is `Major.Minor`. |
| `agUiProtocolVersion` | **AG-UI** | The client's AG-UI version, mirrored here as AG-UI allows a transport to do. The declaration inside the stream, `protocolVersion` on `RUN_STARTED`, stays the authority. |

The result carries the daemon's versions and its **Agent Card** (**A2A**), which A2A requires every server to make available and which has no well-known address on a socket. The card is the smallest A2A allows: `name`, `description`, `version`, `supportedInterfaces` (this binding, by its URI), `capabilities` (`streaming` true; this extension, marked required), `defaultInputModes`, `defaultOutputModes`, and one skill for each kind of run.

A different major version of AG-UI or A2A is refused here, before anything else (**AG-UI**, **A2A**: `VersionNotSupportedError`). A newer minor version is served.

Two URIs are needed and are **proposed**: one names this binding (A2A requires a custom binding to have one), one names Tureen's extension (the key under which Tureen's own data sits in A2A `metadata`). Below they are written `BINDING` and `EXT`. Tureen's key in AG-UI `metadata` is written `TUREEN` and is proposed as `io.github.jackrabbithanna.Tureen`.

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

Codes for Tureen's own calls are outside the range JSON-RPC and A2A reserve, and are listed when those calls are specified.

### Who may connect

The socket is in a folder only the user can enter, and is mode 600. The protocol defines no credential: AG-UI leaves authentication to the binding and names "ambient process identity" as one answer, and that is this binding's answer. It is not enough to tell a frontend from a command the agent started; that is open as [C38](open-questions-before-development.md).

## The outside view: a run as an A2A task

### Operations

The method names are A2A's, as its JSON-RPC binding spells them. Parameters and results are A2A's messages in ProtoJSON: field names in lowerCamelCase, enum values as their proto names, and 64-bit numbers as strings. **A2A** throughout.

| Method | Use | Notes |
| --- | --- | --- |
| `SendMessage` | Start a run; send to a working run; answer a waiting one. | [Sending](#sending-start-steer-answer). |
| `GetTask` | Fetch a run. | With `currentGeneration` (**A2A 1.1**), the call waits until the run has moved past that number. |
| `ListTasks` | List runs, by `contextId` and `status`, in pages. | Newest first by `createdAt` (**A2A 1.1**). |
| `CancelTask` | Stop a run. | Stop takes effect at once: the provider call is cancelled through `Gio.Cancellable`. |
| `SubscribeToTask` | Follow a run from outside. | A stream of A2A's own updates. With `lastSeenGeneration` (**A2A 1.1**) it continues after that number, or opens with the whole task; the reader tells which from the first item. |
| `SendStreamingMessage` | — | Answers `UnsupportedOperationError`. Send, then subscribe. **Proposed.** |
| The four push-notification calls | — | Answer `PushNotificationNotSupportedError`. |
| `GetExtendedAgentCard` | — | Answers `ExtendedAgentCardNotConfiguredError`. The card comes with `initialize`. |

Whether `SubscribeToTask` is built in the first version, or answers `UnsupportedOperationError` until something needs it, is open ([Q4](#open-questions)). A client that wants only the outside view can use `GetTask` with `currentGeneration` meanwhile.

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
- A2A 1.1 also lets a client send artifacts of its own with a message (`artifactUpdates`), if the agent's card allows it. Not used in this draft; it may be the better home for a large attachment ([Q2](#open-questions)).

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
| `agent` | Roles, allowed models, limits, tool set, working folder, environment | The task. |
| `recipe` | The recipe and its variables | Nothing, or input the recipe asks for. |
| `tool` | One tool's name and arguments | Nothing. |

Rules:

- Tools in a record are AG-UI's `Tool`: `name`, `description`, `parameters` (a JSON Schema). **AG-UI.** Today's pasted definitions are in the OpenAI form and are converted on the way in.
- A file or image is a part. Small ones are `raw`; anything large is a `url` naming a file the daemon can read, or something already stored ([Q2](#open-questions)).
- A record the daemon can't accept is refused with `InvalidParamsError` and no task is made. A request that is well formed but not allowed makes a task in `TASK_STATE_REJECTED`, so that the refusal is on record.
- The settings a run used are kept with it: the daemon echoes the record on the first event ([below](#the-request-echoed)).

### Sending to a working run

A message with the `taskId` of a run in `TASK_STATE_WORKING` is steering: more for the agent to take into account. The daemon accepts it or refuses it on its own; a refusal is the JSON-RPC error of that one call, changes nothing in the run and is told to nobody else. **A2A**; the refusal rule is **A2A 1.1**'s for a stream error.

A2A 1.1 also has `SendLiveMessage` for this. It has no JSON-RPC form on the branch read, so it is not used ([register](#divergence-register), 7).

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

The stream stays open across stretches, and across a wait. It ends when the run reaches a terminal state and its last event has been sent. Whether a whole session can be followed with one call is open ([Q5](#open-questions)).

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
| `TEXT_MESSAGE_START`, `_CONTENT`, `_END` | A model's reply. `_CONTENT` carries an increment to append. |
| `REASONING_START`, `REASONING_MESSAGE_START`, `_CONTENT`, `_END`, `REASONING_END` | A model's thinking, where the host gives it. |
| `REASONING_ENCRYPTED_VALUE` | Provider material Tureen keeps and returns unread. |
| `TOOL_CALL_START`, `_ARGS`, `_END` | A tool call. Today's providers give a call whole, at the end of the reply, so `_ARGS` comes once with all the arguments. |
| `TOOL_CALL_RESULT` | A tool's result: text, or a list of content parts. |
| `SUBAGENT_STARTED`, `_FINISHED`, `_ERROR` | Each model of a comparison; each sub-recipe. |
| `ACTIVITY_SNAPSHOT`, `ACTIVITY_DELTA` | Structured progress: an agent's plan, a collection being searched. |
| `CUSTOM` | Only where nothing else fits. Names begin with `TUREEN`. None is defined in this draft. |

Not emitted: `STATE_SNAPSHOT` and `STATE_DELTA` (Tureen has no shared state between application and agent), `RAW`, and the `_CHUNK` forms.

### Rules for the daemon, as writer

**AG-UI**, except where marked.

- A stream begins with `RUN_STARTED`, or with `RUN_ERROR` if the stretch could not start.
- Everything a stretch opened is closed before `RUN_FINISHED`: messages, tool calls, reasoning, steps, subagents. A stretch that ends in an interrupt closes them too.
- A model's reply and its tool calls may interleave. Nothing acts on a tool call's arguments before `TOOL_CALL_END`. Closing a call means it is complete, not that it is valid: arguments that don't parse are a result given back to the model, not a broken stream.
- Events of one model in a comparison carry its `subagentRunId`. One model failing is `SUBAGENT_ERROR`, not the end of the run.
- A `runId` is never used twice in a session. An absent field is left out, never sent as `null`.
- A stopped stretch ends with `RUN_FINISHED` and the outcome `cancelled`, not with an error.
- Every event is checked against AG-UI's schema before it is stored. An event that fails is a fault in the daemon. **Tureen.**

### Rules for a client, as reader

**AG-UI.**

- An event type it doesn't know is dropped, a field it doesn't know is ignored, each with a warning, and the stream goes on. A known field with a bad value is fatal.
- It never invents an ending. A stream that stops with no `RUN_FINISHED` or `RUN_ERROR` is truncated: the daemon has gone, and the run's state is whatever `GetTask` says when the daemon is back.
- Arrival order is the order. `timestamp` is information only.
- A stored log read back passes through the same checks as a live stream.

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
| `raw` with an image, audio, video or other `mediaType` | `image`, `audio`, `video` or `document`, with `source` `{"type": "data", "value": …, "mimeType": …}` |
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
| `reason` | An open string in AG-UI. Tureen's values (**proposed**): `tureen:approval`, `tureen:question`, `tureen:limit`, `tureen:paused`. |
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

"Approve with edits", where the answer carries replacement arguments, is a pattern AG-UI describes only on a concept page. It is not in this draft ([Q7](#open-questions)).

The field names of an ACP option (`optionId`, `name`, `kind`) are from the earlier reading and were not checked again for this draft.

### Other reasons to wait

The same mechanism, with `TASK_STATE_INPUT_REQUIRED`:

| Reason | Asked when | Answer |
| --- | --- | --- |
| `tureen:question` | A tool or a recipe needs a value from the person. | A payload that fits the schema. |
| `tureen:limit` | A step, time or cost limit is reached. | Raise it and carry on, or finish here. **Proposed** ([Q6](#open-questions)). |
| `tureen:paused` | A model-to-model conversation is paused. | Carry on. |
| (no interrupt) | A chat's tool call is the user's to answer by hand. The stretch ends as success with `pendingToolCallIds`, which is AG-UI's pattern for tools the application runs. | Tool results. |

### Nobody to ask

An approval with nobody able to answer is not left open for ever. When `expiresAt` passes, the daemon treats each open interrupt as abandoned, writes a refusal as the result of each call, and carries on or ends the run as the policy says. What happens when no frontend is attached at all is in [Process model](decisions/process-model.md#pm7-the-daemons-life).

## Tureen's own calls

No protocol read has calls for sessions, hosts, models, collections or settings. They are Tureen's, and this draft fixes only the rules they share and their names. Their parameters and results are written when each store is moved onto the engine ([Re-architecture scope](decisions/re-architecture-scope.md)), and depend on whether the window may read the database itself ([C44](open-questions-before-development.md)).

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
| Settings | `settings/get`, `settings/set`; a change is `notifications/settings/changed` |
| Long tasks | `jobs/list`, `jobs/cancel`; progress as `notifications/jobs/progress`. A model pull and a collection build are jobs today; either may turn out to be better as a run. |
| Events | `events/subscribe`, above |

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

Holds, and better than today: the two requests of a tool round are one run. One thing to settle: AG-UI has the application's tool result travel in the next request's messages, and does not say the agent then restates it as `TOOL_CALL_RESULT`. Event 8 is Tureen's addition, so that the log is complete without reading `input` ([Q8](#open-questions)).

### 3. A decision

No streaming today: one call, one whole answer.

```
→ SendMessage {message: "…text to judge…", metadata[EXT]: {kind: decision, target, questions: […]}}
← 1  RUN_STARTED
← 2  TOOL_CALL_START {toolCallId: c1, toolCallName: decide}
← .  TOOL_CALL_ARGS {toolCallId: c1, delta: "{\"questions\":[…]}"}
← 3  TOOL_CALL_END {toolCallId: c1}
← 4  TOOL_CALL_RESULT {messageId: t1, toolCallId: c1, content: "{\"answers\":[…]}"}
← 5  RUN_FINISHED {outcome: {type: success}, usage: […], metadata[TUREEN]: {cost: …}}
                                              artifact decision#1 (a data part) added
                                              task → COMPLETED
```

Holds, with a wrinkle. A decision is a tool call in Conductor, so it is drawn as one here too, even when it is the whole run. The answers are structured, and AG-UI's tool result is text or content parts with no part for JSON, so on the inside view they are a JSON string. The outside view has them properly, as a `data` part. A reader that wants the structure reads the artifact.

### 4. An image generation

```
← 1  RUN_STARTED
← 2  TOOL_CALL_START {toolCallId: c1, toolCallName: generate_image} … 3 TOOL_CALL_END
← 4  TOOL_CALL_RESULT {messageId: t1, toolCallId: c1, content: [
        {type: text, text: "Here is the lighthouse."},
        {type: image, source: {type: url, value: …, mimeType: image/png}}]}
← 5  RUN_FINISHED {outcome: {type: success}, metadata[TUREEN]: {cost: …}}
                                              artifact image#1 added
```

Holds, except for one open point: what the `url` is. Image bytes should not ride in the event stream as base64. It must name something the client can fetch from the daemon, or a file ([Q2](#open-questions)). A Stop after the images arrived keeps them, as today: the stretch ends `cancelled` with the result already written.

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

Holds well; this is what AG-UI's subagent events are for. `SUBAGENT_ERROR` ended message `ma`, which was still open. One model failing is not the run failing. If every model fails, the run fails ([Q9](#open-questions)).

### 6. A model-to-model conversation

Up to a hundred rounds, two participants taking turns; it can be paused, resumed and stopped, and a failed turn retried.

```
← 1  RUN_STARTED
← 2  STEP_STARTED {stepName: turn-1}
← 3  TEXT_MESSAGE_START {messageId: m1, name: "A"} … 4 TEXT_MESSAGE_END
← 5  STEP_FINISHED {stepName: turn-1}
← 6  STEP_STARTED {stepName: turn-2}
← 7  TEXT_MESSAGE_START {messageId: m2, name: "B"} …
→ SendMessage {taskId: T, parts: [a pause]}                      (see below)
← 8  TEXT_MESSAGE_END {messageId: m2}
← 9  STEP_FINISHED {stepName: turn-2}
← 10 RUN_FINISHED {outcome: {type: interrupt, interrupts: [{id: i1, reason: tureen:paused}]}}
                                              task → INPUT_REQUIRED
→ SendMessage {taskId: T, parts: [resume: [{interruptId: i1, status: resolved}]]}
← 11 RUN_STARTED {runId: S2, input: {resume: […]}}
← 12 STEP_STARTED {stepName: turn-3} …
```

Holds for the turns, and resuming is the ordinary mechanism. **Pausing does not fit cleanly.** Neither protocol has a pause. It is drawn here as a message to a working run that asks it to stop at the next turn, which needs a third kind of `data` part that is a command and not content. The alternative is a call of Tureen's own. A retried turn is a new step with a new message; the failed one stays in the log. Open ([Q1](#open-questions)).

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

Holds, and it is the reason the stretch ends to ask. A daemon that died **during** a stretch is different: the log ends with no `RUN_FINISHED`. On starting, the daemon closes each such stretch with a `RUN_ERROR`, gives each call that has no result an error result, and puts the task in `TASK_STATE_FAILED`. **Proposed.** It does not pretend the stretch ended well.

### What the walks found

- The composition holds for all ten. Nothing needed an event AG-UI lacks or a state A2A lacks.
- Three places need a choice of Tureen's own, and are open below: pausing (6), where image bytes live (4), and whether a hand-typed tool result is restated as an event (2).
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
| 5 | Calls for sessions, hosts, models, collections, settings and jobs. | All: none has them. | Tureen's own subject matter. |
| 6 | A2A's service parameters are sent once, in `initialize`, and the Agent Card is returned there. | A2A: parameters on every request as HTTP headers; the card at a well-known address. | There are no headers and no addresses on a socket. A2A requires a custom binding to say how it does this. |
| 7 | Steering is `SendMessage` to a working run. | A2A 1.1's `SendLiveMessage`. | It has no JSON-RPC form on the branch read. To look again on release. |
| 8 | A stream's items are notifications, and the response to the request marks its end. | A2A's JSON-RPC binding: several responses with one id, over Server-Sent Events. | One socket carries many streams, so the connection closing can't mark the end of one. |
| 9 | The daemon checks that an answer covers every open interrupt. | AG-UI: this is the consumer's rule, and "the producer is not asked to check". | With several frontends, no one consumer holds them all. |
| 10 | A tool result the user supplied is restated as `TOOL_CALL_RESULT`. | AG-UI: it travels in the next request's messages only. | So that the stored log is whole. Open (Q8). |

Corrected since the decision was recorded: entry 3 was "the stream a subscriber reads carries AG-UI events", which A2A's rules do not allow; entry 4 put A2A's `generation` on events, where it would have broken A2A's own rule that each change is one A2A event.

## Checking

- **The schema.** AG-UI's `spec/1.0/schema.json` is kept in Tureen's source with its MIT notice. The daemon checks every event it writes against it, with the `jsonschema` package Tureen already requires (`src/structured.py` uses it for structured output). It is **not** put on a client's receive path, where AG-UI's tolerant-reader rules apply and a strict check would be wrong. AG-UI's Python package, and pydantic with it, are not needed.
- **The corpus.** AG-UI's 68 recorded streams (`spec/1.0/conformance/streams/`) are plain JSON, each with the result a reader must reach. They can test Tureen's reader. They were written for AG-UI's own clients: the checks on warnings, the fixtures for retired shapes, and the one that makes an unknown role fatal are to be left out.
- **Tureen's own corpus.** The walk-throughs above, recorded as files, become the tests for the timeline, `--json`, a late joiner and storage.
- **The round trip.** A test mode in which the in-process form writes every message to JSON and reads it back.
- **This page.** Its JSON examples were checked when it was written: the AG-UI events against the schema, and the field names of the A2A examples against the proto.

## Open questions

Those marked C are also in [Open questions before development](open-questions-before-development.md).

| | Question | Leaning |
| --- | --- | --- |
| Q1 (C51) | Pausing a model-to-model conversation. Neither protocol has a pause. A message to the working run that is a command, or a call of Tureen's own? | None. |
| Q2 (C52) | What a `url` to an image or a file is, so that bytes stay out of the event stream: an address the daemon serves over the socket, a file path, or an artifact's id with a call to fetch it. | An artifact's id and a call. A path is wrong for a sandboxed client. |
| Q3 | The two URIs and Tureen's metadata key. | As written in [Opening a connection](#opening-a-connection). |
| Q4 (C53) | Is A2A's own stream, `SubscribeToTask`, built in the first version? | No; `GetTask` with `currentGeneration` serves until something needs it. |
| Q5 | Can a session be followed with one call, or only a run? | A run. A frontend following a session lists its runs and follows each. |
| Q6 (C47) | A reached limit as an interrupt the user may answer by raising it. | Yes. |
| Q7 | "Approve with edits". AG-UI has a capability flag for it and describes the payload only on a concept page. | Later. |
| Q8 | A hand-typed tool result restated as `TOOL_CALL_RESULT` (register, 10). | Yes. |
| Q9 | A comparison in which every model fails: `RUN_ERROR`, or success with nothing but errors in it? | `RUN_ERROR`. |
| Q10 (C38) | Should `initialize` say what kind of client this is, and should the daemon believe it? | Bears on telling a frontend from a command the agent started. |
| Q11 (C50) | `--json` prints bare events. Does a script ever need `sequence`? | An option to print the envelope. |
| Q12 | Knowledge retrieval before a chat turn: a tool call (`search_collection`), or an activity? | A tool call, as in Conductor. |
| Q13 (E8) | To look again when A2A 1.1 is released: `generation` and its rules, `SendLiveMessage`'s JSON-RPC form, and the points where the branch's proto and its design record disagree. | |
| Q14 | ACP's option fields, to check against its specification. | |

## Related

- [Decisions: Engine interface and protocol](decisions/engine-interface-and-protocol.md): the decision, and the readings of A2A and AG-UI.
- [Decisions: Process model](decisions/process-model.md): the daemon and its socket.
- [Runs and events](architecture.md#runs-and-events) and [Policy](architecture.md#policy) in the overview.
- [Command line](tureen-cli.md#conventions): `--json`.
- [Re-architecture scope](decisions/re-architecture-scope.md): moving each interaction type onto this.
