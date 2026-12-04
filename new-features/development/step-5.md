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

**To settle.** How the tests that open an `mcp` client over the socket are kept (`engine_modes.over_socket`): through the door, once WP-132 can carry a call, or in process until then.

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

---

### WP-133. An MCP session in Tureen

**Builds.**

- **One Tureen session for each MCP connection,** made at its first call, of origin `mcp`, titled "MCP: " and the client's name as it gave it (cleaned and cut). Each call is a run in it.
- **Limits belong to it:** `limits.max_tool_calls` (50) and the cost budget count across the connection's calls.
- **Handles belong to it:** a result's `text#1` can be given to a later call of the same connection (`{"ref": "text#1"}`), and to no other connection.
- **Images** (C14): inline up to a size; above it a link the client can read back. **Proposed:** the link is a resource link, and the server answers `resources/read` for artifacts of the connection's own session and for nothing else, with no `resources/list`.
- **The connection's end** leaves the session in the record.

**Reads.** [Sessions, artifacts and runs](../mcp-server.md#sessions-artifacts-and-runs), [Policy for outside clients](../mcp-server.md#policy-for-outside-clients), [`sessions`](../storage-schema.md#sessions), [Bytes](../engine-protocol.md#bytes), [WP-66 as built](step-2.md#wp-66-artifacts-and-handles), [WP-88 as built](step-3.md#wp-88-the-activity-record).

**Touches.** `src/mcp/server.py`, `src/engine/engine.py`, `src/tool_run.py`. `po/`. `tests/test_mcp_server.py`.

**Reuses.** `tool_run.send_params(context_id=)`; `tools/handles.py`; `engine/artifacts.py`.

**Out of scope.** The window's view of these sessions (WP-138). Sessions over HTTP (WP-139).

**Done when.** Fifty-one calls: the last is refused as a limit. A handle from one call resolves in the next and not from another connection. An image under the size is inline; one over it is a link that reads back whole and matches its hash. A client name with control characters is stored cleaned.

**To settle before code, and the user's if the lead cannot.** A Tureen session holds one unfinished run, and an MCP client may send several calls at once. **Proposed:** calls of one connection run one after another, in the order they came; the answers still go out as each ends. The other way is a Tureen session for each call, grouped by a key for limits and handles, which changes what "a session" is in the record.

---

### WP-134. The second form

**Builds.**

- **The 2026-07-28 form:** the probe a client sends first, requests that carry the version with no `initialize`, and the result fields that form requires. [D4's stand-in](../experiments/d4/results.md#the-stand-in-tureen-mcp) and Claude Code both found servers that left some out; the package lists them from the specification and tests each.
- **Which form a connection is in** is told from its first message and does not change.
- **What a session is here. Proposed:** over stdio, the connection, as in the first form.

**Reads.** [Protocol](../mcp-server.md#protocol)'s table of the two forms, [E3](../mcp-server.md#which-form-clients-send-e3), [E11's results](../experiments/e11/results.md#what-it-means-for-tureen). The specification's revision 2026-07-28.

**Touches.** `src/mcp/`. `tests/test_mcp_server.py`.

**Out of scope.** HTTP. Elicitation's counterpart in this form (WP-137).

**Done when.** The scripted exchanges of WP-132 and WP-133 pass in this form. The probe is answered at once. A client that sends the probe and then `initialize` on the same connection is served in the first form.

---

### Stop and look

After WP-134 a scripted client can start `tureen mcp` from the real launcher and list and call tools, in both forms. The lead runs that once, times the first answer again with the real server behind it, writes what it showed into this page, and checks what WP-135 to WP-141 assume against what was built.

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

## Related

- [Development plan](README.md), [step 2](step-2.md), [step 3](step-3.md), [step 4](step-4.md), [agent brief](agent-brief.md), [lead prompt](lead-prompt.md), [source map](source-map.md).
- [MCP server](../mcp-server.md), [MCP client](../mcp-client.md), [engine protocol](../engine-protocol.md), [command line](../tureen-cli.md).
- [MCP: SDK or own code](../decisions/mcp-sdk-or-own-code.md), [process model](../decisions/process-model.md), [settings storage](../decisions/settings-storage.md), [storage schema](../storage-schema.md), [settings inventory](../settings-inventory.md).
