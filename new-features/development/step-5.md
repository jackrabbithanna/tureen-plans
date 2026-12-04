# Step 5: the MCP server

The packages of step 5 of the [build order](../architecture.md#build-order), in the detail a [lead session](lead-prompt.md) needs to build each one.

**Written on 2026-12-04.** The eight decisions below are the user's, from two rounds of questions that day. The cutting into packages, their order, their sizes and every line marked **proposed** are mine and have not been gone through one by one.

## What step 5 is

When it is done:

- A program that speaks the Model Context Protocol (an editor, another agent) can list Tureen's tools and call them.
- It reaches Tureen by starting `tureen mcp`, or over HTTP on the loopback address with a token.
- What it may do is what the user set up for outside clients in Preferences: which tools, which models, which limits.
- A call that needs a yes is put to the client's own user where the client can ask, and otherwise to Tureen's own card.
- Everything an outside client did is in the Activity window.

It does not hold resources, prompts or the agent as a tool (later), or Tureen as a client of other servers (step 6).

## What the source has today

Read on 2026-12-04 by a subagent and spot-checked by me; a builder checks again.

- **No MCP is spoken anywhere.** `tureen mcp` is an unknown command (`cli/names.py`). Nothing in `src/` serves HTTP or opens a TCP port. No MCP package is in `requirements.lock`, CI or the Flatpak's modules.
- **What an outside call needs underneath is built.** The `tool` run kind with its seven endings (`tool_run.py`); `tools/list` in MCP's shape (`registry.mcp_tools`, `engine/tools.py`); the `mcp` profile: 50 tool calls, no model allowed until the user adds one, covered only by rules made for it, never by `--yes`; sessions of origin `mcp`; the sweep.
- **`mcp` is a claim.** A client says `kind: 'mcp'` in the engine's own handshake and is given that profile (`engine/names.py`, `engine/calls.py`). It could as well say `window`. A client that says `mcp` can make every Write call of the engine: nothing refuses it an agent or recipe run by kind.
- **An `mcp` run is never asked about.** `APPROVERS['mcp']` is false (`tools/executor.py`), so a call the policy would ask about ends with the code `nobody`. A test holds this (`test_the_mcp_profile_is_as_before`).
- **The framing fits.** `engine/wire.py` is JSON-RPC, one message a line, and its docstring names MCP. `parse` refuses a top-level key it does not know. The server half (`engine/server.py`) is tied to Unix sockets; the client half (`engine/connection.py`) answers any request from the other side with "method not found".
- **The engine cancels streams only.** A plain request in progress cannot be cancelled; MCP's `notifications/cancelled` cancels any request.
- **A command's path imports GLib** (`engine/client.py` through `engine/feed.py`). `cli/complete.py` uses a bare `Connection` instead.
- **Nothing is compiled at install.** `src/meson.build` installs sources with `install_data`; the Flatpak's module has no step for bytecode.
- **No tool has an `outputSchema` or annotations.** A tool's `title` is translated; its risk is worked out for each call, not for the tool.
- **No setting switches a tool off for a profile.** A tool set is a session's or a run's.
- **The Activity window, `tureen history --activity` and completion list origin `cli` only.** `activity.keep_days` is read for the `cli` profile only. `sessions/update` moves `cli` to `window` and nothing else.
- **`artifacts/read` takes an id and nothing more:** whoever knows an artifact's id may read it.
- **Any unmarked command may change any session's settings** by its id.
- **An `mcp` client keeps the daemon alive** like any client, and may not take over an older daemon.

## Decided on 2026-12-04

| | Question | Decided |
| --- | --- | --- |
| 1 | How much of the [server's three phases](../mcp-server.md#phases) is step 5. | **All three:** the protocol over stdio, the window's part, and HTTP in the daemon. Resources, prompts and the agent as a tool stay later. |
| 2 | A call that needs approval. The pages gave five readings. | **Elicitation first, then Tureen's card,** as C12 was answered. Where the client supports elicitation, its own user is asked through the client. A client that does not gets Tureen's card and the five-minute wait. |
| 3 | What the client's user may answer. | **Anything that would ask,** a paid call included. A client's yes covers one call and makes no rule. |
| 4 | The first answer inside a client's 3 seconds. | **The relay stays** ([MC8](../decisions/mcp-sdk-or-own-code.md#mc8-where-messages-are-parsed)): the daemon speaks the protocol and the bridge passes lines. Compiled files are shipped. The cold start is measured in the first package; if it misses, the lead stops and the user decides again. |
| 5 | Proving a client is the window, left by step 4. | **Not proved; the door decides.** An outside client arrives only through `tureen mcp` or HTTP. The daemon gives those connections the `mcp` profile itself, and they can speak MCP only. Other programs under the user's login are trusted, as they are with the user's files, and the pages say so. |
| 6 | Which tools an outside client sees. | **All seven, with a switch for each in Preferences, all on.** |
| 7 | HTTP when the keyring is locked or absent. | **HTTP stays off and says why.** No token in a file. Stdio works regardless. |
| 8 | Who may change a session's own settings (step 4's row 17). | **A window, any session's. A command, those of a session a command made. An MCP client, none.** |

**Decided on 2026-12-04, before WP-132 (the user's):** `mcp-types` is installed nowhere (host, SDK, CI), so a check "where it is installed" would always be skipped. **The specification's own JSON Schema files are copied into the tests** (`tests/fixtures/`, for 2025-11-25 and later 2026-07-28), with their licence and an entry in `THIRD-PARTY-NOTICES`, and every message the server writes is checked with `jsonschema`, which Tureen already needs. They run everywhere: here, CI's core job and both Flatpak jobs. `mcp-types` is not added.

**Decided on 2026-12-04, at WP-134 (the user's):** revision 2026-07-28 says a server "MUST NOT rely on prior requests over the same connection to establish context" and that "an open connection, such as a STDIO process, is not a conversation or session", so WP-134's proposal (the session is the connection) is ruled out for the second form. **A second-form client's calls are grouped by its name:** one Tureen session for each client name (from each request's own `_meta` client info, or unnamed), for as long as the daemon runs, as WP-139 already proposed for HTTP. Limits and the budget count there. A link to an artifact is Tureen's artifact URL, usable from any second-form request, for artifacts of MCP sessions only. The first form keeps WP-133's connection.

Decided earlier and kept:

- **Two protocol forms:** 2025-11-25 with `initialize` first, 2026-07-28 second ([E3](../mcp-server.md#which-form-clients-send-e3)).
- **Own code;** `mcp-types` in the tests only, where it is installed ([MC1](../decisions/mcp-sdk-or-own-code.md#mc1-the-client-and-the-server-need-not-have-one-answer)).
- **HTTP** on 127.0.0.1, port 7750 unless changed, a bearer token with no way to run without one, `Host` and `Origin` checked, up only while Tureen is in use ([HTTP](../mcp-server.md#http), C43).
- **No model is allowed to an outside client until the user adds one.** A request cannot allow more than the user did.
- **No token for stdio** (C13). **Progress** is a count and a short status (C15). **Images** are inline up to a size, a link above it, never a path (C14).
- **A notification offers Open and no Approve.**

What follows from these, my reading:

- **Answer 5 turns `mcp` from something a client says into something the daemon knows.** The engine's handshake stops taking `kind: 'mcp'`. An MCP connection has no engine calls at all: no agent run, no recipe, no settings, no answering. This closes what step 3 and step 4 left "before the bridge" without proving anything about windows.
- **Answer 5 is a statement of what is not defended.** A program under the user's login that connects to the socket and says it is a window is trusted. That goes into the user's documentation in plain words. Not asked beyond the decision itself.
- **Answers 2 and 3 make the client's word enough, inside what the user set up.** The allowed models, the tool switches, the limits and the cost budget are then the safeguards, and they are changed only in Tureen's window. A client that answers its own questions can spend on a paid model the user allowed, up to the limits. The user chose this knowing it; Preferences says it where a paid model is allowed to outside clients (**proposed**).
- **A client's no is a no.** A client that can ask and declines, or cancels, gets the call refused; it does not fall to Tureen's card. Only a client that cannot ask does. Not asked.
- **Answer 6 adds `view_image` and `fetch_url`** to the five the plan lists. `fetch_url` asks for each site as it does everywhere, and a private address always asks.
- **Answer 8 leaves commands their own sessions.** `tureen` options that set a role or narrow a command's session keep working.

## How the pieces fit

```text
an MCP client ──stdio──► tureen mcp ──lines──┐
                         (relays, parses     │
                          nothing)           ▼
an MCP client ──HTTP, token, loopback──► daemon: the MCP door ─► src/mcp/server
                                                │   profile `mcp`, MCP only
                                                ▼
                               one `tool` run for each tools/call
                                                │
                                                ▼
                                     executor ─► policy ─► tools
                                                │
                    a call that asks ───────────┤
                         the client can ask ────┴─► elicitation ─► yes, once
                         it cannot ───────────────► Tureen's card, Activity window, notification
```

The server adds no tool and no policy of its own. It is a fourth user of the executor, through the `tool` run kind.

## The packages

One at a time, in this order. Sizes are S, M and L, and are guesses.

| Package | What | Size |
| --- | --- | --- |
| [WP-130](#wp-130-the-bridge-and-the-start-time) | The bridge, and the start time | M |
| [WP-131](#wp-131-the-door) | The door | M |
| [WP-132](#wp-132-the-protocol-first-form) | The protocol, first form | L |
| [WP-133](#wp-133-an-mcp-session-in-tureen) | An MCP session in Tureen | M |
| [WP-134](#wp-134-the-second-form) | The second form | M |
| | **Stop and look** | |
| [WP-135](#wp-135-preferences-for-mcp-clients) | Preferences for MCP clients | M |
| [WP-136](#wp-136-tureens-card-for-an-outside-call) | Tureen's card for an outside call | M |
| [WP-137](#wp-137-elicitation) | Elicitation | L |
| [WP-138](#wp-138-outside-clients-in-the-record) | Outside clients in the record | M |
| | **Stop and look again** | |
| [WP-139](#wp-139-http-in-the-daemon) | HTTP in the daemon | L |
| [WP-140](#wp-140-the-token-and-its-page) | The token and its page | M |
| [WP-141](#wp-141-the-conformance-suite-in-ci) | The conformance suite in CI | M |
| [WP-142](#wp-142-documentation) | Documentation | S |
| [WP-143](#wp-143-closing-step-5) | Closing step 5 | S |

**What depends on what.** WP-131 needs only WP-130. WP-132 needs WP-131. WP-133 and WP-134 need WP-132 and not each other. WP-135, WP-136 and WP-138 need WP-133 and not each other. WP-137 needs WP-136 and WP-134. WP-139 needs WP-134. WP-140 and WP-141 need WP-139.

Every package also meets the [agent brief](agent-brief.md)'s "done": the suite passes apart from the baseline's failures, `ruff` and `mypy` are clean, and nothing is left running.

**How the server is tested.** By a scripted client the tests write: it sends lines and checks the lines that come back, against a daemon the test started with the kit's tools (`tests/daemon_child.py --kit`). Where `mcp-types` is installed, each message is also checked against its types; where it is not, those tests are skipped. **No package installs anything on the host,** starts a real MCP client, or calls a paid model. A real client is tried once, in WP-143, with the user's go-ahead.

**The specification is read, not remembered.** Each package that writes protocol reads the revision's own text and schema for the messages it builds. What this page and [the server's page](../mcp-server.md#protocol) say about a message's fields is a guide and may be out of date; where they differ from the specification, the specification wins and the page is corrected.

---

### WP-130. The bridge and the start time

**Builds.**

- **`tureen mcp`:** a program that connects to the daemon's socket, starting the daemon if none runs, and then passes each line from standard input to the socket and each line from the socket to standard output. It parses nothing. Standard output carries protocol lines only; its own words go to standard error.
- **Light.** It does not go through `engine.client`, so it imports no GLib. **Proposed:** `tureen.in` sends `mcp` to its own small module before the command line's parser is loaded, as it does `complete`.
- **How the daemon knows. Proposed:** the bridge writes one line of its own before it relays, saying that what follows is MCP; the daemon reads that line and nothing of the engine's handshake. The other way, telling by the first message's shape, is harder: both protocols open with a method called `initialize`.
- **In this package the daemon only refuses:** it answers a first MCP request with a fixed JSON-RPC error, enough to time the path from a client's first byte to its first answer.
- **Compiled files.** The native install and the Flatpak ship bytecode for `src/`.
- **Endings.** Standard input closed: the bridge closes the socket and exits 0. The daemon gone: it exits with a status and a line on standard error. No daemon can be started: the words `attach_failure` has, on standard error, and no line on standard output.

**Reads.** [stdio: `tureen mcp`](../mcp-server.md#stdio-tureen-mcp), [MC8](../decisions/mcp-sdk-or-own-code.md#mc8-where-messages-are-parsed), [The 3 s probe](../experiments/wp58/results.md#the-3-s-probe-e11), [what E11 means for Tureen](../experiments/e11/results.md#what-it-means-for-tureen), [the stand-in](../experiments/d4/results.md#the-stand-in-tureen-mcp), [what WP-92 shows](../experiments/wp92/results.md#what-it-shows), [WP-80 as built](step-3.md#wp-80-the-launcher-and-the-skeleton), [Flatpak](../tureen-cli.md#flatpak).

**Touches.** `src/tureen.in`, a new headless module for the bridge, `src/cli/names.py`, `src/engine/server.py` (the first line), `src/meson.build` and the top `meson.build` (bytecode), the Flatpak manifest, `tests/test_architecture.py`, `tests/test_cli.py` (the import lists). New `tests/test_mcp_bridge.py`. A results page under `experiments/`.

**Reuses.** `engine/attach.py` (`attach`, `runtime_folder`, `launcher`) if it can be imported without GLib, otherwise its parts; `cli/complete.py`'s bare connection as the pattern; `attach_failure`'s words; the `Launcher` of `tests/test_cli.py`; WP-58's and WP-92's ways of timing.

**Out of scope.** Any MCP message. The profile (WP-131).

**Done when.** Through the real launcher: lines go both ways unchanged, a long line and a non-ASCII one among them; each ending behaves as written. A test holds the bridge's imports to a list with no `gi`. The first answer is timed with no daemon and with one running, natively and in the build sandbox, with and without bytecode, ten runs each, and the figures are on a results page.

**Stop if** the slowest case with bytecode is over 2.5 s: decision 4 says the user decides again. A cold page cache cannot be produced without `sudo`; say so and do not try.

**To settle before code.** Whether `attach` can be used without `engine.feed`. Where bytecode is written in a native install whose folder the user cannot write.

**As built (2026-12-04, `d27298a`).** The opening is `{"tureen": "mcp", "bridge": 1, "version": …}`, answered by one line `{"tureen": "accepted", …, "dataFolder"}` or `{"tureen": "refused", "reason", "message"}`; a stopping daemon is tried again through `attach.reach`, a daemon that does not know the opening is said and left alone (`NO_SERVICE`). The bridged connection is counted in the daemon's `Life` as kind `mcp` from the opening (not from its first request: WP-131 may move it), has no engine call and no notice, and gets `-32601` for every request. The top `meson.build` and the Flatpak manifest needed no change: the install script is in `src/meson.build` and the Flatpak's Meson module runs it. Timed in [WP-130's results](../experiments/wp130/results.md): with bytecode 0.59 s cold and 83 ms warm natively, 0.73 s and 119 ms in the sandbox, slowest 0.98 s (the first run after install). The native figures used a scratchpad venv: the host's Python has no `sqlite_vec`. **For WP-142:** standard input closed ends the bridge at once, as written, so an answer still on its way is lost; a page example piped into `tureen mcp` must keep its input open until it has read the answer.

---

### WP-131. The door

**Builds.**

- **An MCP connection is the daemon's to name** (decision 5). A connection that opens with the bridge's line is given the `mcp` profile and handed to the MCP server. It has no engine calls: a line that is one is answered as an unknown method.
- **The engine's handshake no longer takes `kind: 'mcp'`.** It is refused in words. `CLIENT_KINDS` loses the entry; the in-process form the tests use keeps a way to make an `mcp` caller.
- **A marked connection** (a bridge that Tureen's agent, or something it started, launched) may `initialize` and list tools, and is refused every call, in words that say why. This is what stops Tureen's agent from calling Tureen through its own door. In the Flatpak a host process is not seen as marked ([D14](../decisions/process-model.md#what-d14-found)); the page says so.
- **The daemon's life:** an MCP connection counts as a client from its first request, as today.
- **A session's settings** (decision 8): `sessions/update`'s settings, `sessionSettings` and the session's own role and allowed-model calls are taken from a window for any session, and from a command for a session of origin `cli`. Otherwise refused, with a code a command says in words.
- **The boundary written down:** [Who may connect](../engine-protocol.md#who-may-connect) says what stands behind each kind of client, and what does not.

**Reads.** [Opening a connection](../engine-protocol.md#opening-a-connection), [Who may connect](../engine-protocol.md#who-may-connect), [Who may call what](../engine-protocol.md#who-may-call-what), [PM8](../decisions/process-model.md#pm8-the-approval-channel) with [C38](../decisions/process-model.md#c38-telling-a-frontend-from-a-command-the-agent-started), [A session's settings](../decisions/settings-storage.md#a-sessions-settings), [WP-108 as built](step-4.md#wp-108-who-answers-and-waiting-alone), step 4's [left open](step-4.md#left-open) rows 5 and 17.

**Touches.** `src/engine/server.py`, `src/engine/names.py`, `src/engine/calls.py`, `src/engine/sessions.py`, `src/engine/engine.py`, `src/daemon.py`, `src/attach_failure.py`, `src/cli/service.py`. `po/`. Tests: `test_tool_run.py`'s `client_of`, `test_who_answers.py`, `test_daemon.py`, a new `tests/test_mcp_door.py`.

**Reuses.** `peer.descends` and the mark; `ClientNotPermittedError` and its reasons.

**Out of scope.** Checking that a window is Tureen's own program: decided against. HTTP's door (WP-139), which gives the same profile by the same code.

**Done when.** An MCP connection is refused each engine call; a client that says `mcp` in the engine's handshake is refused; a marked MCP connection is refused a call. A command changes a command's session's settings and is refused a window's; a window changes both. The tests that ran a tool "as an `mcp` client" still pass, by the in-process form or through the door.

**To settle.** How the tests that open an `mcp` client over the socket are kept (`engine_modes.over_socket`): through the door, once WP-132 can carry a call, or in process until then. **Settled by the lead:** in process until WP-132.

**As built (2026-12-04, `e541990`).** The bridged connection's lines go to `Service.mcp(caller, send)`, which WP-132 fills; until then `server.refusing` answers every request -32601 and a marked caller's `tools/call` -32050 in words (-31050 since WP-134). A bridge counts in the daemon's life from its opening line, not from its first request. The settings rule covers `sessions/update`'s `settings` and `settingsChange`, `roles/set`, `roles/clear` and `allowedModels/set` with `contextId`; a starting message's `sessionSettings` is not narrowed (it makes a session its sender owns), and neither is a rename, a pin or the move of a `cli` session to the history: a command may still rename or pin a window's session. `RunContext.change_session` (a role answer remembered) is the engine's own change, governed by who may answer (WP-108). Kinds `notification` and `search` change no session's settings; nothing in `src/` connects as either. The `mcp` profile's socket twins run in process until WP-132.

---

### WP-132. The protocol, first form

**Builds.**

- **A new package, `src/mcp/`,** headless. `jsonrpc.py` holds what the server and step 6's client both need: reading and writing lines, ids, requests in both directions, errors, cancelling a request. `server.py` is the server.
- **`initialize`** at 2025-11-25 and the earlier revisions the plan names: the version agreed, the server's name and version, the capabilities (tools, and nothing else yet), the client's name and capabilities kept for later packages. **`ping`.** The `initialized` notification.
- **`tools/list`:** each tool's name, title, description and input schema, from the registry.
- **`tools/call`:** one `tool` run with the `mcp` profile. Its result becomes `content` (text, and an image inline), `structuredContent` where the tool gave one, and `isError`.
- **Failures.** A tool's failure, a refusal and a limit are results with `isError` and words the client's model can read. Only an unknown tool and arguments that do not fit are protocol errors. Each of the `tool` run's seven endings has its answer, written in a table in this package.
- **Cancel:** `notifications/cancelled` stops the run. **Progress,** when the request carried a progress token: a count and a short status from the run's events.
- **Several calls at once** on one connection are answered each when it ends.

**Reads.** [Protocol](../mcp-server.md#protocol), [What is offered](../mcp-server.md#what-is-offered), [MCP wire](../architecture.md#mcp-wire), [EP6](../decisions/engine-interface-and-protocol.md#ep6-framing), [MC5](../decisions/mcp-sdk-or-own-code.md#mc5-knowing-our-own-code-is-right), [Tool registry](../conductor.md#tool-registry-srctoolsregistrypy), [WP-65 as built](step-2.md#wp-65-the-tool-run-kind-and-toolslist). The specification's revision 2025-11-25.

**Touches.** New `src/mcp/` (its own source list and install block). `src/daemon.py` or `src/runtime.py` (the server is given the engine). `src/tools/registry.py`. `tests/test_architecture.py`. `po/` for words a person may read. New `tests/test_mcp_server.py` and a scripted client in `tests/`.

**Reuses.** `engine/wire.py`'s `encode`, `parse` and `LineReader` (moved or shared, not copied; `parse`'s refusal of unknown keys is looked at against the specification); `tool_run.send_params`, `result_of`, `code_of`; `registry.mcp_tools`; `MCP_TOOL` and `MCP_LIST` in `tests/test_tool_run.py`.

**Out of scope.** Sessions, limits across calls and large images (WP-133). The second form (WP-134). Approval: a call that would ask is refused with `nobody`, as built. Resources, prompts, logging, completions.

**Done when.** A scripted client: `initialize`, list, a call of each kit tool; each of the seven endings; an unknown tool; bad arguments; a call cancelled; progress; two calls at once; a request before `initialize`. Every message the server writes validates against `mcp-types` where it is installed.

**To settle before code.** Whether `annotations` are sent (**proposed:** `readOnlyHint` for the tools that only look things up, and none for a tool whose risk depends on the call). Titles are in the daemon's language (**proposed:** kept; descriptions stay English). Whether `mcp-types` is added to CI's installs, which a job of its own needs (the plan decided the tests are skipped where it is absent).

**As built (2026-12-04, `b8fdc42`).** `src/mcp/jsonrpc.py` shares `engine/wire.py`'s framing (`encode`, `LineReader`, `parse` with `strict=False`: other top-level members ignored, an error response without an id taken) and adds what MCP needs beside it: an error to an unreadable line has no id (MCP's ids are never null), `Incoming` (the client's requests in progress, cancelled once), `Requests` (this side's own, for WP-137 and step 6). `src/mcp/server.py`'s `Connection` is the MCP side `EngineService.mcp` gives each bridged connection; the seam now hands it whole lines and closes it as the connection ends, and `server.refusing` is gone. Revisions served: 2025-11-25, 2025-06-18, 2025-03-26, 2024-11-05; any other is answered with 2025-11-25. Capabilities: `tools` (`listChanged: false`). Annotations: `readOnlyHint: true` for `search_collection`, `list_models` and `view_image` (risk `read` for every call, `Tool.read_only`); none for `generate_text`, `decide`, `generate_image` (read or paid by host) and `fetch_url` (network). **A call's `task` is ignored** (the 2025-11-25 tasks page). **Bad arguments are a result with `isError`,** not a protocol error: the 2025-11-25 text (server/tools, "Error Handling") lists input validation errors among tool execution errors, so the specification won over this page. A marked connection's `tools/call` is still -32050 in words (**since WP-134 -31050**, `MarkedConnectionError`, in both forms: revision 2026-07-28 keeps -32020 to -32099 for itself and asks new codes to be outside JSON-RPC's reserved range). The connection's end cancels its calls' runs. Progress: a count and `Started`, `Calling <tool>`, `<tool> answered`, from the run's events, never after the answer.

| How the `tool` run ended | The client is answered |
| --- | --- |
| Not started: unknown tool, or `tools/call` malformed (no name, `arguments` not an object, a bad progress token) | JSON-RPC error -32602; no run. A `task` in the call is ignored and the call runs as any: the server does not declare the tasks capability, and the 2025-11-25 tasks page ("Task Support and Handling", rule 1) says such a receiver processes the request normally |
| Not started: arguments that do not fit the tool's schema | result, `isError`, "The arguments do not fit …"; no run |
| Not started: a marked connection | JSON-RPC error -31050 (-32050 before WP-134), `MARKED_WORDS`, `data: {reason: marked}`; no run. The same in both forms |
| Rejected at start (`ToolKind.refuse`, a race with the check above) | result, `isError`, the task's status words. These alone are translated, in the daemon's language (`ToolKind.refuse`'s `_()`); every other result is English (kept so by the lead in WP-133) |
| Not started: the engine refused `SendMessage` (stopping, say; since WP-133 also the connection's session deleted meanwhile, or busy with a run another client started in it) | the engine's own JSON-RPC error, its code, message and data kept. **Second form (WP-134):** an engine code in JSON-RPC's server range (-32000 to -32099, which 2026-07-28 keeps or retires) is sent as -32603 with the engine's message, and the engine's error whole in `data.engineError` |
| Not started: 32 calls of the connection waiting already behind the one running (WP-133; before, 32 running) | result, `isError`, "Too many calls of this connection are waiting (32) …"; no run. **Second form:** 32 of the client name's session, from any connection, "Too many calls of this client are waiting (32) …" |
| Canceled by the client while it waited behind another call (WP-133) | never started; nothing is answered |
| Canceled by the client after its turn came, before its run existed | the run is cancelled as soon as it is started; nothing is answered |
| Every result, second form (WP-134) | the same result with `resultType: "complete"` and `_meta["io.modelcontextprotocol/serverInfo"]` added |
| Completed | result: the text a model reads, the tool's own text parts, each stored image inline up to 1 MiB while the answer's line stays within the answer limit, a `resource_link` to it otherwise (WP-133); `structuredContent` when an object; `isError: false` |
| Failed `refused` (a rule, a model not allowed, a class switched off) | result, `isError`, the run's words |
| Failed `nobody` (would ask, and nobody can be asked: since WP-136 only when no window is attached and no notification can be sent as the call would ask) | the same |
| Failed `rejected` (a person said no) | the same (since WP-136 reached through the door: No or Never on Tureen's card) |
| Failed `unanswered` (expired, or walked away) | the same (since WP-136 reached through the door: the card's question expired at `approval.wait_seconds`, or was closed at once when nobody could be told of it any more) |
| Failed `limit` (since WP-133 counted across the connection's session) | the same |
| Failed `invalid` (an unknown handle, a tool gone) | the same |
| Failed `error` (the tool raised or gave an error) | the same |
| Canceled by the client (`notifications/cancelled`) | nothing, ever |
| Canceled otherwise (a window's `CancelTask`) | result, `isError`, "The call was stopped before it ended." |
| Its stream ended before the run did: `slow` (the connection fell behind), `error`, `stopped` (the engine stopping), `deleted`, `unclosed`, `unsubscribed`; or the stream could not be opened | the run is cancelled first (harmless when it has ended or is gone), then JSON-RPC error -32603 "The call could not be followed to its end (reason)", or the engine's own error when the stream could not be opened (in the second form mapped as in the row of `SendMessage` refused). Since WP-133 the cancel is waited for before the answer and before the next call starts |

---

### WP-133. An MCP session in Tureen

**Builds.**

- **One Tureen session for each MCP connection,** made at its first call, of origin `mcp`, titled "MCP: " and the client's name as it gave it (cleaned and cut). Each call is a run in it.
- **Limits belong to it:** `limits.max_tool_calls` (50) and the cost budget count across the connection's calls.
- **Handles belong to it:** a result's `text#1` can be given to a later call of the same connection (`{"ref": "text#1"}`), and to no other connection.
- **Images** (C14): inline up to a size; above it a link the client can read back. **Proposed:** the link is a resource link, and the server answers `resources/read` for artifacts of the connection's own session and for nothing else, with no `resources/list`.
- **The connection's end** leaves the session in the record.

**Reads.** [Sessions, artifacts and runs](../mcp-server.md#sessions-artifacts-and-runs), [Policy for outside clients](../mcp-server.md#policy-for-outside-clients), [`sessions`](../storage-schema.md#sessions), [Bytes](../engine-protocol.md#bytes), [WP-66 as built](step-2.md#wp-66-artifacts-and-handles), [WP-88 as built](step-3.md#wp-88-the-activity-record).

**Touches.** `src/mcp/server.py`, `src/engine/engine.py`, `src/tool_run.py`. `po/`. `tests/test_mcp_server.py`. **Corrected on 2026-12-04:** also `src/tools/executor.py` (the limits are counted there) and `src/engine/artifacts.py`; `tool_run.py` needed no change.

**Reuses.** `tool_run.send_params(context_id=)`; `tools/handles.py`; `engine/artifacts.py`.

**Out of scope.** The window's view of these sessions (WP-138). Sessions over HTTP (WP-139).

**Done when.** Fifty-one calls: the last is refused as a limit. A handle from one call resolves in the next and not from another connection. An image under the size is inline; one over it is a link that reads back whole and matches its hash. A client name with control characters is stored cleaned.

**Carried from WP-132's review (2026-12-04).** The cap of 32 calls running on a connection counts open requests, so a client that cancels calls whose tools ignore a stop, and calls again, can pile runs up; one run at a time for each connection's session closes it. Every stored image is inline today, and a result over the connection's line limit becomes an internal error: the size cap here must make it a link before that. The words of a call rejected at its start (`ToolKind.refuse`) are in the daemon's language, unlike the rest.

**To settle before code, and the user's if the lead cannot.** A Tureen session holds one unfinished run, and an MCP client may send several calls at once. **Proposed:** calls of one connection run one after another, in the order they came; the answers still go out as each ends. The other way is a Tureen session for each call, grouped by a key for limits and handles, which changes what "a session" is in the record. **Settled by the lead on 2026-12-04:** one after another, as proposed (the user was told and may still reopen it). **Settled by the lead on 2026-12-04:** one after another, as proposed (the user was told and may still reopen it).

**As built (2026-12-04, not yet committed).** The lead settled the open question as proposed: **a connection's calls run one after another,** in the order they came, on one thread of the connection's own, each answered as it ends; `MOST_CALLS` (32) now bounds the calls waiting behind the one running, and one more is a result with `isError` ("… are waiting (32) …"). A call cancelled while it waits is never started and never answered. The next call starts only once the run before it has ended: a cancelled run's stream must end `finished` (the run closed) first, and a stream that ended any other way has its run cancelled, and the cancel waited for, before the call is answered and the next begins. This closes WP-132's cap bypass for runs; a tool that takes no notice of its stop still leaves its thread to end by itself (`executor._give_up`, after `STOP_WAIT_SECONDS`), as for every kind, and one such thread can be left for each cancelled call.

- **The session.** The server picks the session's id (a UUID) at the connection's first call and sends every call with it (`tool_run.send_params(context_id=)`): the first run makes the session, as any run with an unknown `contextId` does, and the later ones join it. Its title comes from `Engine.send`'s new keyword `title`, which only the daemon's own server passes in process (no client can send it) and which the engine uses only for a session the request makes, cut to `TITLE_LENGTH` (80). The title is `_("MCP: {0}")` with the client's `clientInfo.name` cleaned by `cli.output.clean` (controls and the embedding, override and isolate marks shown as U+FFFD; U+200E and U+200F, which only mark, are left as that cleaning leaves them) and its whitespace run together; translated in the 14 catalogues (French "MCP : {0}", Chinese "MCP：{0}", the rest unchanged). Origin `mcp` (`PROFILE_ORIGIN`), kind `tool`; `sessions/list` by origin `mcp` lists it, the window's history (origin `window`) does not, and the activity sweep already deletes origin `mcp` and kind `tool`. The connection's end lets its holder go and deletes nothing. `tool_run.py` needed no change.
- **Limits across calls.** The executor counts, for a run of a profile in `executor.SESSION_LIMITS` (`mcp` only), what the session's other runs made and spent and what was raised in them (`_read`, the session read once with `RunStore.read_session`; each run's log folded by `_fold`): `limits.max_tool_calls` and `limits.cost_budget` are the session's, `limits.max_turns` stays each run's. This is in `tools/executor.py`, which the plan did not list: a `tool` run's count comes from the executor's reading of the log, and counting there keeps a later raise of a limit (WP-136/137) working the same way. A refused call, one whose arguments do not fit, and one never started do not count. The words of the 51st call are the executor's own: "The run has reached its limit of tool calls, so kit_read was not run."
- **Handles** needed nothing: they are numbered in the session (WP-66), so one connection's `text#1` resolves in its later calls and is "There is no artifact text#1 in this session." in another's.
- **Images (C14).** No plan page gives a size; **1 MiB** of image bytes (`INLINE_MOST`) is inline, a larger one is a `resource_link` (`uri`, `name` its handle, `description`, `mimeType`, `size`). An image that would take the answer's line past `LINE_MOST` (the engine's answer limit, `wire.ANSWER_LIMIT`, 256 MiB; the server does not see a test server's smaller `answer_limit`) is linked too, so a result's images never make it an internal error; text alone over the limit still would.
- **Resources.** The URI is Tureen's own artifact URL, `tureen:artifact/<id>` (`artifact_ids.artifact_url`), a valid RFC 3986 URI with a custom scheme, which the specification allows. `initialize` declares `resources: {}` (no `subscribe`, no `listChanged`). `resources/read` gives an artifact of the connection's own session whole: text for `text/*` and `application/json` that is UTF-8, else a base64 `blob`. Any other (another session's, unknown, not an artifact URL, or before the connection's first call) is -32002 "Resource not found" with `data: {uri}`, as server/resources gives it; a missing `uri` is -32602; a missing or damaged file -32603. **`resources/list` and `resources/templates/list` are answered with empty lists:** the specification's text does not say a server declaring `resources` must answer them, but a client asks them of one that does (the SDK's clients check that capability before sending them), and the tools page says resource links "are not guaranteed to appear" in `resources/list`. `resources/subscribe` stays -32601. The engine gained `artifact_held(artifact_id)`, an in-process call (not a protocol method) giving an artifact's session, handle, type, size and hash.
- **Tests** (`tests/test_mcp_server.py`, every message schema-checked; `mcp_schema` knows the three resource results): each connection one session, origin `mcp`, the cleaned title, cut to 80, kept after the end and not in the window's list; two connections, two sessions; calls in order, answered as each ends, progress only once started; a waiting call cancelled; the next call held while a cancelled run is slow to stop (its cancel held back); 32 waiting; fifty calls and the 51st refused, at the real 50, and another connection unaffected; a lowered limit where refused and unfit calls do not count; the cost budget across calls with `kit_priced` (0.5 each, budget 0.9: the third refused as "its cost budget"), another connection unaffected; a handle in a later call and refused from another connection; an image of exactly 1 MiB inline and of 1 MiB + 1 a link that reads back whole with the stored sha256; an image linked because the line would pass `LINE_MOST`; `resources/read` of text, another connection's, unknown and foreign URIs, bad params, before `initialize`; the two empty lists.

---

### WP-134. The second form

**Builds.**

- **The 2026-07-28 form:** the probe a client sends first, requests that carry the version with no `initialize`, and the result fields that form requires. [D4's stand-in](../experiments/d4/results.md#the-stand-in-tureen-mcp) and Claude Code both found servers that left some out; the package lists them from the specification and tests each.
- **Which form a connection is in** is told from its first message and does not change. **Replaced on 2026-12-04 by the lead (form rule, below):** each request is served in the form its own shape says, and both may come on one connection.
- **What a session is here. Proposed:** over stdio, the connection, as in the first form. **Ruled out on 2026-12-04 by the user** (the decision at WP-134, above): one session for each client name.

**Reads.** [Protocol](../mcp-server.md#protocol)'s table of the two forms, [E3](../mcp-server.md#which-form-clients-send-e3), [E11's results](../experiments/e11/results.md#what-it-means-for-tureen). The specification's revision 2026-07-28.

**Touches.** `src/mcp/`. `tests/test_mcp_server.py`.

**Out of scope.** HTTP. Elicitation's counterpart in this form (WP-137).

**Done when.** The scripted exchanges of WP-132 and WP-133 pass in this form. The probe is answered at once. A client that sends the probe and then `initialize` on the same connection is served in the first form.

**As built (2026-12-04, not yet committed).** Read from the specification's 2026-07-28 pages (basic/index, versioning, transports/stdio, patterns cancellation and progress, server discover, tools, resources, utilities caching and pagination, changelog) and its `schema.json`, which the tests now hold (`tests/fixtures/mcp/2026-07-28/`, the same repository commit as 2025-11-25's, in `SOURCE` and `THIRD-PARTY-NOTICES`).

- **The form rule.** Each request is served in the form its own shape says, as the specification's dual-era text has it ("A request carrying modern per-request `_meta` is served statelessly according to this revision. An `initialize` request selects legacy semantics … A dual-era server MAY serve both eras concurrently on the same endpoint or process"). A request is in the second form when it is `server/discover`, or when its `params._meta` holds `io.modelcontextprotocol/protocolVersion`, `…/clientCapabilities` or `…/clientInfo` (`initialize` excepted, which is always the first form's); every other request is the first form's and needs `initialize` on its connection, as before. **There is no "other form" refusal:** the plan's "told from its first message and does not change" is dropped. The probe then `initialize` is served in the first form (the done test), and a connection may send requests of both forms, each answered in its own (tested). Notifications are the same in both: `notifications/cancelled` names a request of its own connection, `notifications/initialized` matters only to the first form.
- **What a second-form request must carry.** `_meta` an object with `protocolVersion` a non-empty string and `clientCapabilities` an object; `clientInfo`, when present, an object with a string `name` and `version`. Missing or of the wrong shape: -32602. The revision is read before the rest (a later revision may change the rest's shape): one not served is -32022 "Unsupported protocol version" with `data: {supported: ["2026-07-28"], requested}`. `supported` and `supportedVersions` name 2026-07-28 alone: the first form's revisions are not served by `_meta`, only through `initialize`. Nothing is kept of one request for the next.
- **`server/discover`** is answered at once from constants (a test gives the server an engine that answers nothing): `supportedVersions: ["2026-07-28"]`, `capabilities: {tools: {listChanged: false}, resources: {}}` (the first form's: no `subscribe`, no `listChanged`, no tasks, sampling, logging or prompts declared), no `instructions`.
- **The result fields, from the schema.** Every result: `resultType: "complete"` (`Result.required`) and `_meta: {"io.modelcontextprotocol/serverInfo": {name: "tureen", title: "Tureen", version}}` (a SHOULD on every result). `DiscoverResult` requires `supportedVersions`, `capabilities`, `resultType`, `ttlMs`, `cacheScope`; `ListToolsResult` `tools`, `resultType`, `ttlMs`, `cacheScope`; `ReadResourceResult`, `ListResourcesResult`, `ListResourceTemplatesResult` likewise with `contents`, `resources`, `resourceTemplates`; `CallToolResult` `content` and `resultType` (it is not cacheable). **The caching hints chosen (`server.CACHE`):** `server/discover` 3,600,000 ms `public` (the specification's own example; nothing in it changes while the daemon runs); `tools/list` 60,000 ms `public` (the same for every client and connection, as the tools page requires, but WP-135's switches will change it, and `listChanged` is not offered); `resources/list` and `resources/templates/list` 3,600,000 ms `public` (always empty); `resources/read` 86,400,000 ms `private` (an artifact's bytes never change, but they are the user's own).
- **Codes.** Resource not found: -32002 in the first form, -32602 "Resource not found" with `data: {uri}` in the second (2026-07-28 must not send -32002). A marked connection's `tools/call`: **-31050** `MarkedConnectionError` in both forms, outside JSON-RPC's reserved range: 2026-07-28 keeps -32020 to -32099 for itself and says new implementations should not use -32000 to -32019 at all, which ruled out the -32010 the lead offered as an example. In the second form any engine code in -32000 to -32099 (the engine's own: -32004 stopping, -32051 a session gone, …) is sent as -32603 with the engine's message and its error whole in `data.engineError` (`server.modern_error`); the first form keeps the engine's code as WP-132 built. `ping` and every other method 2026-07-28 does not have are -32601 when sent in the second form. The scripted client holds every second-form error to these rules.
- **The session by name.** A second-form `tools/call` runs in the session of its client's name: `clientInfo.name` cleaned as WP-133 cleans a title (`server.client_name`: controls and direction marks shown as U+FFFD, whitespace run together). With no `clientInfo`, or a name that cleans to nothing, the key is `UNNAMED` (the empty string, which no named client can have), titled `_("MCP: an unnamed client")`, translated in the 14 catalogues; a client named "unnamed" has a session "MCP: unnamed" of its own. A named session is titled `session_title(name)` as WP-133's are, origin `mcp`, kind `tool`. **How they are held (for WP-139):** `server.Sessions`, a dict of name to `Lane`, is made once by `EngineService` (`mcp_sessions`) and given to every `Connection` it makes; nothing of it is stored, so a restart of the daemon starts new sessions (the old stay in the record). A `Lane` is one session and its queue: `context_id` (a UUID picked at its first call, which makes the session, as WP-133), `title`, the calls waiting, and the thread serving them. HTTP's second form can take the same `Sessions` from the same service and need build nothing else; its first form can give each protocol session a `Lane` of its own, as a stdio connection's `initialize` does (`Connection.own`).
- **The queue (lead's point 1).** WP-133's queue moved from the connection to the `Lane`: the first form's lane is its connection's own (its behaviour and tests unchanged), the second form's is the name's, shared by every connection of that name, so a name's calls run one after another across connections in the order they came; `MOST_CALLS` (32) bounds the calls waiting in the session, whichever connection sent them. Each call is answered on its own connection, progress likewise. A cancel stops only a call of its own connection (a cancel of the same id on another connection is not this call's); a connection's end stops its own calls, waiting or running, and the name's other calls go on.
- **Limits and the budget** count in the name's session, through `executor.SESSION_LIMITS`, with nothing new: two connections of one name reach one limit, another name has its own.
- **Handles** resolve in the name's session, so a `text#1` from one connection is taken on another of the same name and refused on another name's. **The artifact URL as a ref is not accepted:** `tools/handles.py` cannot take it cleanly. Its `Lookup` finds a handle by its name within the run's session, and `is_ref` (a `{"ref": "<kind>#<n>"}`) is read by the agent's player, recipes and saving as well as the executor, so taking a URL there would change what a ref is for every kind. A `{"ref": "tureen:artifact/…"}` reaches the tool as written, which refuses it as it would any value its schema does not take. A resource link carries the handle as its `name`, which a model can pass instead.
- **Resources.** A link to an artifact is `tureen:artifact/<id>`, as WP-133. In the second form `resources/read` gives back an artifact of any session of origin `mcp` (WP-133's connections' and the names'), read from any connection; another (a window's session, one with no session, unknown, not an artifact URL) is -32602. `artifact_held` gives the holding session's `origin` as well (one more read of `sessions`); no public member or parameter of `Engine` changed, so `engine/client.py`'s lists and `test_socket`'s `NOT_CALLS` needed nothing.
- **Tests run twice, not copied.** `tests/mcp_client.py` speaks either form (`revision`): in the second each request gets `_meta` (its `name`, none when `None`), and each result's second-form fields are checked (`resultType`, the server in `_meta`, the caching hints of its method) and set aside in `envelopes`, so the same assertions read the same result in both forms; `barrier()` is `ping` or `server/discover`. `tests/test_mcp_server.py`: `ListTests`, `CallTests`, `EndingTests`, `CancelTests`, `ProgressTests`, `TogetherTests`, `SessionTests`, `LimitTests`, `ImageTests` and `ResourceTests` run again as `SecondForm…` twins; where the forms differ the case says it (`other()`: another connection, or another name; `not_found`; `as_sent`; `too_many`). First-form only: `LifecycleTests`, `FirstFormResourceTests` (another connection's artifact, a read before `initialize`), `LineLimitTests`. Second form only: `ModernTests` (discover at once and with no engine work; every required field with its value; missing or misshapen `_meta` → -32602; revisions not served → -32022 with its data; methods it does not have; the engine's codes mapped; probe then `initialize` in the first form; both forms on one connection) and `NamedSessionTests` (two connections of a name share its session and its limits; a handle across them; their calls queued across connections and another name's not held; a cancel and a connection's end stop only their own; no name and a blank name → the unnamed session; a link read back from other connections and names; a session outliving its connection). `mcp_schema` knows `2026-07-28` (`MODERN`) and `server/discover`, and holds a second-form error to the codes that revision lets a server send.

---

### Stop and look

After WP-134 a scripted client can start `tureen mcp` from the real launcher and list and call tools, in both forms. The lead runs that once, times the first answer again with the real server behind it, writes what it showed into this page, and checks what WP-135 to WP-141 assume against what was built.

**Run on 2026-12-04, at `3dce98d`** ([results](../experiments/stop5a/results.md)). Through the real launcher, a daemon of the application's kinds and the kit's tools: both forms walked whole, every line valid against its revision's schema. The first answer with the real server behind it, with bytecode: natively 0.59 s with no daemon and 84 ms with one, in the sandbox 0.73 s and 0.12 s; the slowest, the first run after install in the sandbox, 0.82 s. The server adds under 4 ms to WP-130's fixed refusal. A call that would ask is refused with "The call to kit_network needs approval, and nobody is there to approve it." (`isError`), as built before WP-136. Found, for later packages: a second-form client is not named in the daemon's log (the first form's is, at `initialize`), which WP-138 may want; the kit's tools carry no `readOnlyHint`; the first check of a schema definition in a test process costs about 0.35 s here, so a test with a tight deadline should not be the first to check one.

**What WP-135 to WP-141 assume, checked against WP-130 to WP-134 as built (the lead, 2026-12-04).**

- **WP-135.** "Parallel calls" as a limit no longer fits: a session runs one call at a time (WP-133), and `MOST_CALLS` (32) bounds the calls waiting, per connection in the first form and per client name in the second. The row becomes the queue's bound, or goes. A tool switched off is left out of `tools/list` and refused as an unknown tool (-32602) in both forms; a second-form client may keep the list for its `ttlMs` (60 s), so a switch reaches it within a minute, and the page says so.
- **WP-136.** A call that waits for Tureen's card holds its session's queue: in the first form the connection's later calls, in the second every call of that client name, wait behind it for up to `approval.wait_seconds`. The card names the client by the session's title. A second MCP connection cannot answer: a bridged connection has no engine calls (WP-131).
- **WP-137.** The two forms ask differently, as the plan has it, and the second is now fixed by the revision: the server sends no request on stdio and answers with an `InputRequiredResult`, and the client's next `tools/call` carries the answer (the revision's "multi-round-trip" pattern). That second call cannot be tied to the first by its connection: it must carry what the first result gave it, and the waiting run is found by that. Whether a client supports elicitation is read from `initialize`'s capabilities in the first form and from each request's `_meta` capabilities in the second.
- **WP-138.** Sessions of origin `mcp` are kind `tool`, titled "MCP: " and the client's name (or "MCP: an unnamed client"); a second-form session lasts while the daemon runs, so a client name used again after a restart makes a new one.
- **WP-139.** HTTP's second form shares `Sessions` (by client name) with stdio's: `EngineService.mcp_sessions`. Its first form's session is the protocol's session id, as planned. The engine's own codes reach a second-form client as -32603 with the engine's error in `data`.
- **WP-141.** The conformance suite runs at both revisions; the copied schemas are those of commit `e1effa0` of the specification's repository.
- **Codes.** A marked connection's call is refused with -31050 in both forms (the 2026-07-28 revision reserves -32020 to -32099 and asks new implementations not to use -32000 to -32019).


---

### WP-135. Preferences for MCP clients

**Builds.**

- **A page, "MCP clients",** in Preferences.
- **A switch for each tool** offered to outside clients (decision 6). **Proposed:** the setting `mcp_server.tools`, a list of the names switched off, empty to start with. A tool switched off is not listed and a call to it is refused as an unknown tool is.
- **The models an outside client may use,** empty to start with, with words that say nothing is allowed until one is added. Where a paid model is added, a line says that an outside client's own user may approve its use.
- **Asking, by class,** and **the limits** (tool calls, parallel calls, the cost budget), for the `mcp` profile.
- **The rules made for MCP clients,** listed and removable, as the rules page lists the others.

**Reads.** [Policy for outside clients](../mcp-server.md#policy-for-outside-clients) with the note of 2026-12-04, [Tureen as an MCP server](../settings-inventory.md#tureen-as-an-mcp-server), [`allowed_models`](../storage-schema.md#allowed_models), [`approval_rules`](../storage-schema.md#approval_rules), [WP-72 as built](step-2.md#wp-72-the-preferences-page), [WP-105 as built](step-4.md#wp-105-roles-allowed-models-and-guardrails).

**Touches.** `src/preferences.py`, `src/settings_registry.py` or `settings_policy.py`, `src/mcp/server.py`, `src/tools/executor.py` (the switch). `po/`. Tests.

**Reuses.** `setting_rows.py`; the allowed-models panel of WP-105; `rule_words.py`; `policy.Call.switched_off`.

**Out of scope.** HTTP's rows (WP-140). A switch per client: every outside client gets the same.

**Done when.** Each row changes its setting for the `mcp` profile and no other. A tool switched off disappears from the next `tools/list` and is refused. With no model allowed, `generate_text` is refused in words that say where to allow one.

**As built (2026-12-04, not yet committed).**

- **The page.** "MCP Clients" (`preferences.MCP`, icon `network-server-symbolic`), after General and Tools, with five groups: Tools, Models, When to Ask, Limits, Rules. Every client gets the same; no HTTP rows (WP-140).
- **No "parallel calls" row** (the lead's settling): a session's calls run one at a time since WP-133, and `server.MOST_CALLS` (32), the calls that may wait behind the one running, stays an internal safety limit, not a setting. The Limits group's description says the calls run one at a time.
- **The setting `mcp_server.tools`** (`settings_registry.MCP_TOOLS`): the names switched off, `[]` to start with; for every profile (not per profile: the `mcp` profile is the only reader), not overridable by a session, recipe or request (`session=False`), and not a descriptor-built row. It needed a sixth kind of setting, **`names`** (`settings_descriptors.KINDS`: a list of non-empty texts, none twice), which the plan did not list; `SettingRow` refuses that kind as it does `model`. `tureen settings list` shows it as JSON.
- **The switches** (`widgets/mcp_clients.McpTools`, reusing `ToolSwitches`): one for each tool `tools/list` gives (the registry's, which is what the server offers), on unless named; a switch writes the whole list (`settings/set`), names no tool has kept. **The server** reads the setting at each request (`Connection._switched_off`, through `settings/get`), so a switch reaches the next `tools/list` and `tools/call` of a connection already open, with no restart: a tool switched off is left out of both forms' lists, and its call is -32602 "Unknown tool: <name>" before any run starts, exactly as a tool not registered. The second form's `tools/list` keeps `ttlMs` 60 s, which the Tools group's description says ("A client may keep the list it was given for up to a minute"). The engine's own `tools/list`, which every other profile reads, is unchanged. **The executor** refuses it too (`executor.outside_off`: a run of profile `mcp` whose resolved settings, read as the run starts, name the tool; `policy.Call.switched_off`, code `switched_off`, "The tool <name> is switched off."), so no path around the server runs it.
- **The models** (`McpModels`): the `mcp` profile's allowed models (`allowedModels/list` and `/set` with `profile: mcp`), drawn as the session panel draws its own: a check for each host's every model, a row with a remove button for each model added (and for an "every host" entry, should one be stored), and the chat-kind picker with Add Model, as `GuardPanel`'s (a decision or image model is allowed through its host's check). Empty, a line says "Nothing is allowed yet: an outside client may use no model until one is added here." **The paid line** ("A paid model is allowed: the user of an outside client may approve its use, which may cost money.") shows when an entry is on a host the directory marks `paid` (`hosts/list`'s `paid`, the host's own answer or its type's, as `settings_store.is_paid`), an "every host" entry when any host is.
- **Asking and limits** are the five `approval.*` rows and `limits.max_tool_calls`, `limits.cost_budget`, as `SettingRow`s with the new `profile` parameter: each reads, writes and clears the `mcp` profile's own value (`settings/get`, `/set`, `/clear` with `profile`), and shows its reset button while that layer holds one. The two limits have their own help there ("…one outside client…"). `limits.max_turns` and the chat's rounds are not shown: a `tool` run takes no turns.
- **`settings/get` with `profile`** now counts that profile's own value (layers 1 to 4, `store.resolve` with no session); without `profile` it is as before (the tab's, layers 1 to 3). The plan did not list this; nothing could show a profile's own value otherwise. It also makes `tureen settings --profile` show "Set for this profile" (the words were there, unused), the agent panel's Asking rows show the agent profile's own value (step 4's left note, "The Asking rows show the value for every profile", is so closed), and a recipe's "below" values and a command's turn limit count the profile's own.
- **The rules** (`preferences.McpRulesList`, `RulesList` with `profile = 'mcp'`: `rules/list` of that profile), listed and removable as the Tools page lists them all; empty, "No rules for MCP clients".
- **No model allowed, in words** (`policy.OUTSIDE_MODELS`, English, as every word a client's model reads): "The user allows the models outside clients may use in Tureen’s Preferences, on the MCP Clients page." follows, for the `mcp` profile alone, the policy's refusal of a model not allowed (a call that names one), the role's "not bound to a model this run may use" (a call that names none: `generate_text`'s `writer`), and `list_models`' "No models are allowed for this run."
- **Who may change them** (the lead's point 3, as found): `settings/set` and `settings/clear` are Window calls, and `allowedModels/set` for a profile (no `contextId`) is the window's alone (`RoleCalls._window_only`), as is `rules/delete`; `tureen settings` only reads. So a command cannot widen the `mcp` profile's models, switch a tool on or remove its rules, and an MCP connection has no engine calls at all (WP-131). Nothing new was added.
- **Strings:** 17 new, in the 14 catalogues; the column rows read and write on a `drafts.Lane` named `TureenSettings`, like the dialog's, and a read asked before a later write is not shown.
- **Tests:** `test_preferences.McpClientsPageTests` (and its no-database twin; the old Tools-page setup is now `PageCase`), `test_mcp_server` (a tool switched off and on again, both forms; `generate_text` and `list_models` with no model allowed, both forms), `test_tool_executor` (switched off for `mcp` alone; the words for `mcp`), `test_tool_policy`, `test_host_calls` (`settings/get` with a profile), `test_settings_store` (the `names` kind, `mcp_server.tools` in `KEYS`), `test_tureen_tools` (`list_models`' words for `mcp`); `test_window_modes` counts 43 for `test_preferences`.

---

### WP-136. Tureen's card for an outside call

**Builds.**

- **A call that would ask, from a client that cannot ask its user, waits** (decision 2). The `mcp` profile has somebody to ask when a window is attached or a notification can be sent; otherwise the call is refused at once with `nobody`, as today.
- **The card** is the large card, in the Activity window, and the session's row says it waits. It names the client.
- **A notification** opens the Activity window on the card.
- **The answers:** once, for this session, always, no, never. "Always" and "never" write a rule for MCP clients only. A window answers; nobody else may.
- **Expiry** at `approval.wait_seconds`: refused as unanswered.
- **While it waits** the client is sent progress, where it asked for progress.

**Reads.** [Nobody to ask](../engine-protocol.md#nobody-to-ask), [Approvals and questions](../engine-protocol.md#approvals-and-questions), [Policy for outside clients](../mcp-server.md#policy-for-outside-clients), [PM7](../decisions/process-model.md#pm7-the-daemons-life), [Notifications](../gnome-desktop-integration.md#1-notifications), [WP-108](step-4.md#wp-108-who-answers-and-waiting-alone), [WP-109](step-4.md#wp-109-notifications) and [WP-112](step-4.md#wp-112-the-activity-window) as built.

**Touches.** `src/tools/executor.py` (`APPROVERS`, `answerable`), `src/engine/engine.py` (`reachable`), `src/notifications.py`, `src/activity_window.py`, `src/mcp/server.py`. `po/`. Tests in `test_tool_executor.py`, `test_who_answers.py`, `test_activity_window.py`, `test_mcp_server.py`.

**Reuses.** `widgets/answering.py`; the rule written with profile `mcp` (`executor.py`); `notify_service.py` in the tests.

**Out of scope.** Elicitation (WP-137). Listing `mcp` sessions that do not wait (WP-138): this package shows the waiting ones.

**Done when.** Each answer does what it says, and "always" lets the next such call through with no question and covers no tab. Expiry refuses. With no window and no notification service the call is refused at once. A second MCP connection cannot answer.

**To settle.** Many clients give up on a call well before five minutes. **Proposed:** nothing is shortened; the documentation says so, and a client that gives up cancels the call, which closes the question.

**As built (2026-12-04, not yet committed).** The lead settled, before code: nothing is shortened; "for this session" is the Tureen session of the call (the connection's in the first form, the client name's in the second); a waiting call holds its session's queue; who has somebody is decided when the call would ask; "always" and "never" are rules of profile `mcp` alone.

- **Who has somebody** (`tools/executor.py`). `ANSWERED_BY_WINDOW = ('mcp',)`: such a profile has somebody to ask while a person at a window can be asked now. `answerable(profile, request, here, window=False)` takes it as `window`; `can_ask(context)` asks the engine (`RunContext.window_reachable` → `Engine.window_reachable`) only for that profile, at each `_settle` and `request_limit`, so it is decided as the call would ask, not at connection time. `Engine.window_reachable()`: a holder of kind `window` attached, or else the daemon's `teller` (`Daemon.can_notify` → `Notices.can_tell` → `Sender.has_service`: the portal's or the classic service's name owned on the bus, or activatable, and `notify.approval` on; nothing is sent). An engine with no daemon (in process) has only an attached window. With neither the policy refuses at once with `nobody`, in the words it had. `asks_roles` leaves `mcp` out: a role with no model is still the tool's error, as WP-135 built (the models an outside client may use are set in Preferences). `agent/player.nobody_raises` uses `can_ask`. A limit reached with somebody to ask asks, as for any profile (the card's "raise"), since `can_ask` is the executor's one fact; with nobody (WP-133's tests) it refuses as before. **For the lead:** say if a limit of the `mcp` profile should never ask.
- **The question and its answers.** The `mcp` profile was already offered the full options (`policy._ask`); `ALLOW_RUN` is named "Allow for This Session" for it (`SESSION_ANSWERS = ('mcp',)`, `_option_name(option, profile)`, translated), and `_read` takes the `allow_run` answers of the session's other runs (before the run's own), so the answer covers the session's later calls of the same tool, class, host, model and site (`policy._covers`), and nothing in another session. "Once" covers this call alone. "Always" and "never" write the rule with profile `mcp` as WP-104 already did; `rules/list` of profile `mcp` (what `McpRulesList` shows) lists it, and a tab's call is still asked.
- **Who may answer** (`engine/engine.py`). `may_answer` refuses kind `mcp`, the run's own starter included; `_asked` counts an `mcp` run's starter as one that does not answer (as a command's with `askWindow`), so `reachable` asks the notifier, not the MCP connection. A bridged connection has no engine calls (WP-131): another MCP connection's `SendMessage` is -32601, a command's answer `notYours`.
- **A window that detaches while it waits:** the same as a command's `--ask-window` run (WP-108/109): `let_go` → `_close_unreachable` → `reachable` → the daemon's notice, or the question closed at once, unanswered and `unattended`. In process (no notifier) it waits to its expiry.
- **The card and the notice.** The window's notices (`window_notices`, `notifications.told_of`) already tell of any profile but a command's without `askWindow`, so an `mcp` question is told when not in view, by the window or by the daemon; Open (`open-session`) opens the Activity window on the session, as `history.is_activity` takes origin `mcp` and kind `tool`. The Activity window lists, above a command's sessions and with the first page, each `mcp` session whose newest run waits (`activity_window.waiting_outside`: `ListTasks` by each waiting state, `sessions/get`, origin `mcp`), newest made first; its row's title is the session's ("MCP: Editor"), its words "From an MCP client" (new, translated); its page shows the large card, answered through `Answering` as a command's is, and offers no Keep in History. A session that no longer waits leaves the list (WP-138 lists them all). The `.ui` needed no change.
- **Progress while it waits** (`mcp/server.py`). As the run's stretch ends asking, a call with a progress token is told `Waiting for approval in Tureen` (or `Waiting for an answer in Tureen` for another question), and again every `WAITING_SECONDS` (15 s) while it waits, so a client that counts its timeout from the last progress keeps waiting; each is sent under the call's lock with the count one more, never after the answer. After the answer: `Started`, `<tool> answered`. **Not asked:** the repeat.
- **Clients that give up:** nothing is shortened. `notifications/cancelled` cancels the run (`CancelTask` on a waiting run), which ends the question: the card and the notice go as the run moves, and the session's queue moves on. **For WP-142:** the user's pages must say that a call may wait for Tureen's card up to `approval.wait_seconds` (five minutes), that a client with a shorter timeout gives up and cancels, and that a client which resets its timeout on progress keeps waiting.
- **The queue** is held, as built: later calls of the session wait behind the waiting call, other sessions' do not (tested in both forms, the second with another client name).
- **Engine and client lists:** `Engine.window_reachable` and `Engine.teller` are in `engine/client.py`'s `NOT_MIRRORED`; `window_reachable` in `test_socket.NOT_CALLS`. `Daemon.can_notify`, `Notices.can_tell`, `Sender.has_service` are new.
- **Tests.** `test_tool_executor` (`OutsideClientTests`: somebody by a window or the teller; the options and "Allow for This Session"; for this session across the session's runs and not another's or a tab's; never; no role question; `answerable`'s `window`), `test_who_answers` (a window alone answers an `mcp` run, its own connection and a command refused; the MCP connection is nobody to tell; `window_reachable`), `test_mcp_server` (`CardTests` and `SecondFormCardTests`: nobody, then a window; the teller; once, for this session, always, never, expiry, another MCP connection and a command cannot answer, progress while it waits, the queue held and another session's not, a client that gives up; WP-132's `rejected`/`unanswered` cases now attach a window instead of patching `APPROVERS`), `test_activity_window` (the waiting call listed by its name and answered from its card; a notice's Open on its session), `test_daemon` (`NotificationTests`: no window and no service, refused at once; a portal notice, a window answers, the notice withdrawn). The socket twins of `test_tool_run`, `test_fetch_tool` and `test_model_tools` have a window client attached, so their "nobody" checks for `mcp` now say there is no window (`test_tool_run.no_window`); `test_the_mcp_profile_is_as_before` is `test_the_mcp_profile_with_no_window_to_ask_is_as_before`.

---

### WP-137. Elicitation

**Builds.**

- **A client that said it supports elicitation is asked through the protocol** (decisions 2 and 3), for any call that would ask. The question says the tool, the model and host, whether it is paid, and the address for a fetch, in plain text the client shows its user.
- **In the first form** the server sends a request to the client while the call is in progress, and reads its answer. **In the second form** the call's result says input is needed and the client sends the call again with the answer. The package writes each from the specification.
- **Yes** lets that one call run: no rule, nothing remembered for the session. **No,** a cancel, an answer that does not fit, and no answer within `approval.wait_seconds` refuse the call. None of these falls to Tureen's card.
- **A client without it** gets WP-136's card.
- **What it cannot do:** allow a model the user did not, pass a limit, or switch a tool on. Those are refused before any question.
- **The record** says a call was approved by the client's user.

**Reads.** [Open questions](../mcp-server.md#open-questions) (C12), [Policy for outside clients](../mcp-server.md#policy-for-outside-clients), [What a layer may do](../decisions/settings-storage.md#what-a-layer-may-do), [Other reasons to wait](../engine-protocol.md#other-reasons-to-wait). The specification's elicitation in both revisions.

**Touches.** `src/mcp/server.py`, `src/mcp/jsonrpc.py` (a request from the server and its answer), `src/tools/executor.py`, `src/engine/engine.py`. `po/`. `tests/test_mcp_server.py`.

**Reuses.** The executor's interrupt and `resume`; `events.resume_entry`; the terminal approver's wording of a question as the pattern.

**Out of scope.** Elicitation that opens a web page. Sampling. Asking the client anything but an approval.

**Done when.** Scripted clients, in both forms: yes runs the call once and a second like it is asked again; no, cancel, a misfit and silence each refuse; a client without the capability reaches the card; a model not allowed is refused with no question. The stored run says who approved.

**To settle before code.** How the engine holds a run that waits for the client and not for a window: the open question is the run's, and its answer comes from the connection that started it, which step 4 already lets answer. Whether the second form's "send it again" is one run or two.

---

### WP-138. Outside clients in the record

**Builds.**

- **The Activity window lists origin `mcp`** beside `cli`: the client's name, when, how many calls, how each ended, the cost. A row opens the session read-only.
- **Keep in history. Proposed:** allowed for an `mcp` session as for a command's (`sessions/update`, `mcp` to `window`), and Delete.
- **`tureen history list --activity`,** `show` and `export` know these sessions; completion offers them.
- **Retention:** `activity.keep_days` is read for both origins. **Proposed:** one value, not one for each.
- **Clear History** leaves them, as built.

**Reads.** [UI5](../decisions/sections-names-and-tools.md#ui5-calls-from-outside-the-window-c23), [the activity record as built](../engine-protocol.md#as-built-on-2026-12-02-wp-88-the-activity-record), [WP-112 as built](step-4.md#wp-112-the-activity-window).

**Touches.** `src/activity_window.py`, `src/history.py`, `src/engine/sessions.py`, `src/cli/history.py`, `src/cli/complete.py`. `po/`. Tests beside each.

**Out of scope.** MCP sessions in a section's sidebar or in the Agents timeline: they are in the Activity window only, until one is kept.

**Done when.** Over a store with `cli` and `mcp` sessions: both are listed with their own words; a kept `mcp` session appears in the history and is no longer swept; the command lists and shows one; an old one is swept.

---

### Stop and look again

After WP-138 an outside call can be asked about, by the client or on Tureen's card, answered, and seen in the window. The lead runs both ways once through the real launcher with a scripted client, and writes what it showed into this page before HTTP is begun.

---

### WP-139. HTTP in the daemon

**Builds.**

- **A listener on 127.0.0.1,** on the port of `mcp_server.http_port` (7750), when `mcp_server.http` is on. Both settings exist in the plan and not yet in the source.
- **Streamable HTTP,** both forms, served by the same `src/mcp/server.py`. The form is read from the `MCP-Protocol-Version` header.
- **The checks,** each a refusal with its own status: no token or a wrong one; a `Host` that is not a loopback name; an `Origin`, when sent, that is not a loopback origin; a body over the limit (4 MiB). No cross-origin headers are sent.
- **The same door:** a request is given the `mcp` profile by the daemon.
- **Up only while Tureen is in use** (C43): the listener is opened while a client is attached and closed when the last has gone. An HTTP request does not keep the daemon alive by itself (**proposed**).
- **A session** in the first form is the protocol's own session id. **Proposed** for the second form, which has none: one Tureen session for each client name, for as long as the daemon runs.
- **The port in use:** HTTP is off, with words in Preferences.

**Reads.** [HTTP](../mcp-server.md#http), [Protocol](../mcp-server.md#protocol), [MC3](../decisions/mcp-sdk-or-own-code.md#mc3-two-http-stacks), [PM7](../decisions/process-model.md#pm7-the-daemons-life). The specification's transport in both revisions.

**Touches.** `src/mcp/` (an HTTP module), `src/daemon.py`, `src/settings_registry.py`. `po/`. New `tests/test_mcp_http.py`.

**Reuses.** The loopback servers of `tests/test_fetch_tool.py` as the pattern for a test's client; `daemon.Life`.

**Out of scope.** The token's making and its page (WP-140): this package takes a token it is given. TLS. Any address but loopback. A2A and AG-UI on the listener.

**Done when.** On a port the test chose: each check refuses with its status; the scripted exchanges pass over HTTP in both forms; a call that streams progress; a call cancelled by closing the request; the listener closes when the last client goes. No request leaves the machine.

**To settle before code.** The plan says a `Gio.SocketService` thread; the daemon is headless and has used no Gio so far except where step 4 settled notifications. The lead reads how that was settled and decides between Gio and the standard library's sockets.

---

### WP-140. The token and its page

**Builds.**

- **The token:** made from the system's random source when HTTP is first switched on, kept in the keyring, compared in constant time, never on a command line or in a log.
- **Preferences,** on the MCP clients page: HTTP on and off, the port, the token shown on request, Copy, Make a new one (which ends the old at once), and the lines a client's configuration needs.
- **No keyring** (decision 7): the listener is not opened. Preferences and the daemon's log say whether the keyring is locked or absent.

**Reads.** [HTTP](../mcp-server.md#http), [Tureen as an MCP server](../settings-inventory.md#tureen-as-an-mcp-server), [Keys without a keyring](../tureen-cli.md#keys-without-a-keyring).

**Touches.** `src/credentials.py`, `src/mcp/`, `src/daemon.py`, `src/preferences.py`. `po/`. Tests with a fake keyring.

**Out of scope.** A token by file or variable. More than one token.

**Done when.** No token, no listener. A wrong token and a token one character short are refused alike. A new token refuses the old on the next request. A locked keyring leaves HTTP off with its words. The token is in no log line the tests can find.

---

### WP-141. The conformance suite in CI

**Builds.** A CI job that runs the protocol's conformance suite, at a pinned version, against Tureen's HTTP listener at both revisions, its `Host` and `Origin` checks among them. A file lists the failures expected, each with its reason.

**Reads.** [MC5](../decisions/mcp-sdk-or-own-code.md#mc5-knowing-our-own-code-is-right) and "Missing" there, [Phases](../mcp-server.md#phases).

**Touches.** `.github/workflows/`, a script under `tests/` or `tools/` that starts a daemon on temporary folders with a test token, the expected-failures file.

**Out of scope.** Running the suite on the user's machine: it needs Node, and nothing is installed on the host. If Node is already there the builder may run it from the scratchpad; otherwise the job is proved by its first run in CI, after the user pushes.

**Done when.** The job is written and each expected failure is explained. What could not be run locally is said plainly.

---

### WP-142. Documentation

**Builds.** `documentation/mcp-server.md`: what an outside client can do and cannot; setting one up over stdio, natively and from the Flatpak, and over HTTP; allowing models and switching tools; how approval works and what a client's yes means; the Activity window; that programs under the user's login are trusted. The man page and completion gain `mcp`.

**Reads.** [stdio](../mcp-server.md#stdio-tureen-mcp), [WP-91 as built](step-3.md#wp-91-completion-man-page-and-documentation).

**Touches.** `documentation/`, `data/tureen.1`, `data/completions/`. The tests that hold the man page and completion in step with the commands.

**Done when.** A test runs the stdio configuration the page shows, through the real launcher, and reads the page's example exchange back.

---

### WP-143. Closing step 5

**Builds.**

- **A real client, with the user's go-ahead and the user's choice of client:** Tureen set up in it over stdio; the tools listed; a lookup tool called; a call that asks, answered. What is written down: which form it opened with, how long the first answer took, what it showed of the question.
- **The pages say what was built:** each package's "Done on" note here; [the server's page](../mcp-server.md), the engine protocol, the process model and the schema brought into line; every row of "Left open" closed or kept.

**Done when.** The trial is on this page, or the page says the user chose not to run one. The link check is clean. The suite, `ruff` and `mypy` are clean.

---

## Left open

| | What | Where it goes |
| --- | --- | --- |
| 1 | Resources for collections and their documents; prompts for recipes. | Later, as [the server's phases](../mcp-server.md#phases) have it. |
| 2 | The agent as a tool; `compare` and `converse`; collection management as tools. | Later. |
| 3 | A2A and AG-UI on the HTTP listener (EP10, EP11); an OpenAI-form endpoint (B15); MCP over ACP (EP8). | Later; none asked. |
| 4 | A token by file or variable, for HTTP with no keyring. | With host keys, after D6 is measured. |
| 5 | A program under the user's login that says it is a window. | Trusted, by decision 5. Reopened only if Tureen is to defend against the user's own programs. |
| 6 | A switch or a list of models for each outside client, not one for all. | When wanted. |
| 7 | An `outputSchema` for each tool. `generate_text`'s depends on the schema the caller gives. | When a client needs one. |
| 8 | Which form clients other than Claude Code and goose send; whether a late first answer pins a client's choice (E11). | When one is tried. |
| 9 | A cold page cache at start: not measurable without `sudo`. | Noted. |
| 10 | A marked bridge in the Flatpak: a host process is not seen as started by Tureen's agent. | With step 7's containment. |
| 11 | `artifacts/read` takes any id from any engine client. An MCP connection reads only its own session's (WP-133); the engine's own call is not narrowed. | The user's. |
| 12 | The names and shapes marked **proposed** on this page and on the pages it links to. | Settled by the lead at the start of the package that needs each. |
| 13 | CI's Flatpak jobs install the GNOME SDK with `--no-static-deltas`, and try once more after a minute (`.github/workflows/validation.yml`, `91614cc`, 2026-12-04). It works around Flathub's CDN, which from `b8fdc42` to `3dce98d` answered the static deltas' superblocks with HTTP 503 (one run, a redirect loop on the `.flatpakrepo`); core passed throughout. Fetching objects one by one may make the install slower; that was not measured. | Review once Flathub's deltas are served again: put the deltas back (drop the flag, perhaps keep the retry) and see that the jobs pass. |

## Related

- [Development plan](README.md), [step 2](step-2.md), [step 3](step-3.md), [step 4](step-4.md), [agent brief](agent-brief.md), [lead prompt](lead-prompt.md), [source map](source-map.md).
- [MCP server](../mcp-server.md), [MCP client](../mcp-client.md), [engine protocol](../engine-protocol.md), [command line](../tureen-cli.md).
- [MCP: SDK or own code](../decisions/mcp-sdk-or-own-code.md), [process model](../decisions/process-model.md), [settings storage](../decisions/settings-storage.md), [storage schema](../storage-schema.md), [settings inventory](../settings-inventory.md).
