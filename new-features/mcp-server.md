# MCP server

Design written on 2026-11-25, moved out of [Conductor](conductor.md), where it was first written on 2026-11-24. Nothing is built yet. The shared parts (tools, policy, runs, the runtime) are described in [New features: shared architecture](architecture.md).

**One project.** This plan is one of seven that share an engine. A decision made here can change the other six, and a decision made in them can change this one. Read and revise it together with [the shared architecture](architecture.md), which lists [which decision touches which plan](architecture.md#how-the-decisions-connect).

## Summary

Tureen offers its tools to outside programs over the Model Context Protocol. Claude Desktop, an editor or another agent can then write text with any configured host, ask a decision model, generate an image or search a collection, through Tureen's hosts and keys.

The server is a frontend on the shared tool layer. It adds no tools of its own. A `tools/call` request becomes one direct tool call, under the `mcp` policy profile, recorded as a run.

Two transports:

- **stdio:** the client starts `tureen mcp`. This is a subcommand of the [command line](tureen-cli.md).
- **HTTP:** the running app listens on localhost. Off by default.

## What is offered

**Decided on 2026-12-04:** all seven of Tureen's tools are offered, `view_image` and `fetch_url` with the five in the table, each with a switch in Preferences, all on to start with ([WP-135](development/step-5.md#wp-135-preferences-for-mcp-clients)).

| MCP feature | Version 1 | Later |
| --- | --- | --- |
| Tools | the Tureen tools: `generate_text`, `decide`, `generate_image`, `search_collection`, `list_models` | `compare`, `converse`, collection management |
| Resources | — | collections and their documents, so a client can read them |
| Prompts | — | recipes, each with its variables as prompt arguments |

A further candidate for later is the agent itself as a tool: one call that starts a Conductor run and returns its result, with a second to continue it. Older versions of Codex offered this, as recalled by the reader of its code; it is not in the current source, where a separate client protocol has taken its place. goose does not offer its agent over MCP either, and uses ACP for that. A2A, read on 2026-11-27, is made for exactly this: a run would be a task that can be watched, cancelled and listed, served beside this plan's HTTP listener under the same token and origin rules. See [Engine protocol](architecture.md#engine-protocol) and [Decisions: A2A](decisions/engine-interface-and-protocol.md#ep10-a2a-the-agent2agent-protocol).

Not offered, and not planned:

- **OS tools.** A client that can start `tureen mcp` can already run commands itself; passing them through Tureen adds risk and nothing else.

  **Noted on 2026-12-05:** kept. The OS tools are a source of their own, left out of the server's list as outside tools are ([WP-173](development/step-7.md#wp-173-reading-tools), [WP-180](development/step-7.md#wp-180-the-new-agent)).
- **Tools from the [MCP client](mcp-client.md).** Tureen does not pass on other servers' tools. A client that wants them can connect to those servers directly.

  **Noted on 2026-12-04:** as built, the server lists every registered tool that is not switched off, so [WP-154](development/step-6.md#wp-154-outside-tools-in-the-registry) keeps outside tools out of it by source.

## Protocol

MCP is JSON-RPC 2.0, and it now comes in two forms that a server has to answer side by side (from a reading of the official SDK, version 2.3; see [Reference projects](references.md)). **Corrected on 2026-12-04** from the 2026-07-28 specification itself and its schema, for [WP-134](development/step-5.md#wp-134-the-second-form); the earlier table said cancelling was by closing the request, progress was server to client only, and had no codes or caching hints:

| | Revisions 2024-11-05 to 2025-11-25 | Revision 2026-07-28 |
| --- | --- | --- |
| Opening | `initialize`, then `notifications/initialized` | none. `server/discover` is a method every server must have; a client may call it first (a dual-era client on stdio does, as its probe) |
| Version and capabilities | agreed once, in the handshake | in every request's `_meta`: `io.modelcontextprotocol/protocolVersion` and `…/clientCapabilities` required (else -32602), `…/clientInfo` optional; a version not served is -32022 with `data: {supported, requested}`; over HTTP also in headers |
| Session | the stdio process, or `Mcp-Session-Id` over HTTP | none: a server must not rely on earlier requests on the connection, and a stdio process is not a session |
| Methods for tools | `tools/list`, `tools/call`, `ping` | `server/discover`, `tools/list`, `tools/call`; no `ping`, no `logging/setLevel`. `tools/list` must not vary by connection |
| Results | `content`, `structuredContent`, `isError` | the same, and every result has `resultType` (`"complete"`), and should name the server in `_meta["io.modelcontextprotocol/serverInfo"]`. `server/discover`, `tools/list`, `resources/read`, `resources/list` and `resources/templates/list` must carry `ttlMs` and `cacheScope` |
| Errors | resource not found -32002 | resource not found -32602; -32002 must not be sent. -32020 to -32099 are the specification's (-32020 header mismatch, -32021 a client capability missing, -32022 a version not served); new codes outside -32768 to -32000 |
| Cancelling | `notifications/cancelled` | over stdio the same; over HTTP, the client closes the request's stream |
| Progress | `notifications/progress`, for a request's `_meta.progressToken` | the same |
| Asking the client's user | the server sends `elicitation/create` | the server must send no request over stdio: it returns `resultType: "input_required"` and the client calls again with the answer |

The server tells the form of each request by its shape (over HTTP, also from the `MCP-Protocol-Version` header): a request whose `_meta` carries the second form's fields, and `server/discover`, is the second form's; `initialize` and a request without them is the first form's. Both may come on one connection, as the specification lets a dual-era server do. **Corrected on 2026-12-04:** this said "from its first message". The code lives in `src/mcp/`: `jsonrpc.py` is shared with the client, `server.py` maps the methods of both forms onto the registry. In the second form a client's calls are kept in one session for each client name ([WP-134](development/step-5.md#wp-134-the-second-form)).

Details that apply to both: a tool's failure is a result with `isError`, so the calling model can read it, and only an unknown tool or bad arguments are protocol errors; when a tool declares an `outputSchema` its `structuredContent` must match it; tool names are 1 to 128 characters of letters, digits, `.`, `_` and `-`.

The registry gives each tool as `{name, title, description, inputSchema, outputSchema}` (`mcp_tools()`). A `ToolResult` maps onto a `tools/call` result:

| `ToolResult` | MCP |
| --- | --- |
| `content` | `content` (text and image parts) |
| `structured` | `structuredContent` |
| `error` | `isError: true`, with the words as text content |

**Decided on 2026-11-27: this is Tureen's own code, and the official `mcp` Python SDK is not used.** The options are in [the shared architecture](architecture.md#mcp-sdk-or-own-json-rpc) and the decision in [Decisions: MCP, the official SDK or our own code](decisions/mcp-sdk-or-own-code.md). The SDK's type package, `mcp-types`, is used in the tests only: every message the server writes, in both forms, is parsed with it. The first design chose own code because the SDK's dependencies are many and the part of the protocol needed is small. Two forms made that dearer, and what settled it is that the code can be judged: by those types, and by the protocol's conformance suite.

### Which form clients send (E3)

Looked up on 2026-11-27, four months after 2026-07-28 was released. **Most clients still open with `initialize`, at 2025-11-25 or earlier. Only Claude Code and goose try 2026-07-28 first.**

| Client | What it sends to a stdio server by default | 2026-07-28 | How long it waits | How it was found |
| --- | --- | --- | --- | --- |
| Claude Code (2.1.332) | `server/discover` at 2026-07-28, falling back to `initialize`. Default for stdio since 2.1.292. `MCP_PROTOCOL_NEGOTIATION=legacy` opts out. | Yes, by default | 30 s (`MCP_TIMEOUT`); 3 s for the probe ([E11](experiments/e11/results.md)) | Its changelog, read; the probe measured |
| goose (`51f875e`) | `server/discover` at 2026-07-28, falling back to `initialize` at 2025-11-25 | Yes, by default | A setting per extension; 10 s for the probe, from `rmcp` 3.11.0 ([E11](experiments/e11/results.md)) | Source: `crates/oi-kit-agent/src/mcp/client.rs` |
| Codex (`9e51c74`) | `initialize` at 2025-06-18 | Behind the flag `mcp_2026_07_28`, "under development" and off by default | 30 s | Source: `codex-rs/rmcp-client/src/protocol_mode.rs`, `codex-rs/features/src/lib.rs` |
| VS Code, Copilot | `initialize` at 2025-11-25 | No | No hard limit: it logs every 5 s while waiting | Source (`main`): `src/vs/platform/mcp/common/modelContextProtocol.ts` |
| Zed | `initialize` at 2025-11-25 | No | 60 s, a setting per server | Source: `crates/context_server/` |
| Cursor (3.21) | `initialize`, 2025-11-25 or earlier | No: "no timeline", from its forum | Not found | Forum, 2026-09 to 2026-11 |
| Gemini CLI | `initialize` at 2025-11-25, through the TypeScript SDK 1.32 | No | 10 minutes, a setting per server | Source; the SDK version is inferred from its `package.json` |
| Continue | `initialize`, through the TypeScript SDK 1.x | No (inferred) | Not found | Its `package.json` |
| Newelle | `initialize`, through the Python SDK 1.25 | No | | Its Flatpak manifest |
| Claude Desktop, Cline, Windsurf, JetBrains, LM Studio | Not found. Anthropic says 2026-07-28 is "being rolled out across Claude products". | Unknown | | |

Behind the table:

- **The TypeScript SDK**, on which most clients are built, supports 2026-07-28 in its stable 2.x releases (2.4.0, 2026-10-23). Its client still defaults to `'legacy'`: "the plain 2025 connect sequence". Probing `server/discover` must be turned on (`versionNegotiation: 'auto'`). Its 1.x line has no 2026-07-28 at all. `LATEST_PROTOCOL_VERSION` is `'2025-11-25'` in both lines.
- **The specification** lets a 2026-07-28 server answer `initialize` as well, but doesn't require it. It says plainly that a server that doesn't answer `initialize` fails with every older client: "Legacy clients have no fall-forward mechanism." A dual-era client on stdio probes with `server/discover` and falls back on any error that isn't a modern one, or on a timeout.

What this means for Tureen's server:

- **`initialize` (2025-11-25) is built and tested first.** Every client in the table can reach a server that has it. A server with only 2026-07-28 would reach Claude Code and goose and no others.
- **2026-07-28 is second, and still needed.** The two clients that probe fall back cleanly, but more will follow. The SDKs already have the code, and need only to change a default.
- **The bridge must answer the probe at once.** A stdio server that ignores `server/discover`, or dies on it, costs a client its probe timeout before it falls back. Claude Code then pins that server to the old handshake for 7 days. Tureen answers both forms, so this only matters if the daemon is slow to start. The probe's wait was measured on 2026-11-27 ([E11](experiments/e11/results.md)). Claude Code waits 3.0 s from starting the server, then sends `initialize` on the same pipe and keeps to it for 7 days. goose waits 10 s and remembers nothing. A server that refuses the probe with an error loses nothing. **So a cold start of `tureen mcp`, the daemon included, should answer within 3 s** on the slowest machine (D5). Later than that, it still works, through `initialize`.
- **The waits are long beside D4's figures.** The shortest limit found for a whole connection is 30 s, from Claude Code and Codex. Even with a daemon to start, `tureen mcp` answers well inside it. The tighter limit is Claude Code's 3 s for the probe, above.
- **Claude Code 2.1.302 fixed** "MCP servers showing no tools … when the server negotiates protocol version 2026-07-28 but omits `resultType`, `ttlMs` or `cacheScope`". That is the slip D4's stand-in made, now seen in real servers. The conformance suite's `caching` scenario (C56) and the `mcp_types` tests check for it. **Since 2026-12-04 (WP-134)** Tureen's tests check it against the specification's own 2026-07-28 schema, not `mcp_types`, and the scripted client checks each of those fields on every second-form result.

### Sessions, artifacts and runs

**Proposed on 2026-12-04,** for [WP-133](development/step-5.md#wp-133-an-mcp-session-in-tureen): one Tureen session for each MCP connection, titled "MCP: client name", and each call a run in it; the limits and the handles belong to that session. "Each session is stored as a run" below is the older wording. Progress is made by the daemon, which speaks the protocol; the bridge reads no events (MC8). These sessions are shown in the Activity window, not the timeline of a section.

Each MCP session gets its own artifact store, so a client can pass `{"ref": "text#1"}` from one call to the next. Each session is stored as a run titled "MCP: client name", so the timeline shows what outside clients did. A long call sends `notifications/progress` from the run's event stream, which is AG-UI's ([engine protocol](architecture.md#engine-protocol)): the bridge reads the same events as the timeline and cuts them down to what MCP can carry. `notifications/cancelled` cancels the request through the usual `Gio.Cancellable`.

## Transports

### stdio: `tureen mcp`

**Decided on 2026-12-04:** the relay stays (MC8): the bridge passes lines and "translates" nothing; the sentence below that says it does is the older wording. Compiled files are shipped, and the first answer is timed in [WP-130](development/step-5.md#wp-130-the-bridge-and-the-start-time); if it misses three seconds the question comes back to the user.

The client's configuration is the usual one:

```json
{"mcpServers": {"tureen": {"command": "tureen", "args": ["mcp"]}}}
```

From the Flatpak the command is `flatpak` with the arguments `run`, `io.github.jackrabbithanna.Tureen`, `mcp`.

`tureen mcp` is a **bridge from stdio to the daemon** ([process model](architecture.md#process-model), decided on 2026-11-27). The MCP client starts it, as it expects to. The bridge connects to the daemon, starting it if none is running, and translates: a `tools/call` becomes a run, and the run's events become progress and the result.

The server therefore works with the window closed. The bridge never opens the database, so there is no second writer. The daemon stays up for as long as the bridge is connected, which is as long as the MCP client keeps it running. stdout carries only protocol messages; everything else goes to stderr.

**Start-up.** A client starts `tureen mcp` and waits for its answer to the first message. On the slowest machine Tureen supports, D4 measured a stand-in stdio server ([D4 results](experiments/d4/results.md#the-stand-in-tureen-mcp)). With `json` and hand-written checks it gave its first answer at 25 ms natively and at 145 ms in the Flatpak, almost all of which is `flatpak run`. Parsing every message with `mcp_types` moved that to 463 ms and 738 ms. If the daemon is not running, its start comes on top of either figure (D5). Since the decision for own code, the second pair of figures is a cost avoided: `mcp_types` is not imported by the app. **Decided on 2026-11-27** (C54, [MC8](decisions/mcp-sdk-or-own-code.md#mc8-where-messages-are-parsed)): the bridge relays lines between stdio and the daemon's socket without parsing them, and the daemon parses and translates, because it owns the tool registry. The bridge needs only `json` and a socket, and knows nothing of the protocol: even the first message is answered by the daemon.

### HTTP

**Decided on 2026-12-04:** with the keyring locked or absent HTTP stays off and says why; there is no token in a file ([WP-140](development/step-5.md#wp-140-the-token-and-its-page)).

Streamable HTTP on `127.0.0.1`, on a port set in Preferences (7750 unless changed; decided on 2026-11-27). It is served by the daemon with the standard library's `http.server` (a thread for each connection; WP-139 chose it over Gio, since the daemon is headless), so no web framework is needed. The endpoint is `/mcp`; both forms are served there, told apart by the `MCP-Protocol-Version` header. The daemon is not started at login and exits when its last client has gone, so the listener is there only while something else is attached: the window, a command, or a `tureen mcp` bridge. A client that must reach Tureen at any time should use stdio, which starts the daemon itself.

A server on localhost can be reached by any web page the user visits unless it refuses them, and Newelle's MCP server is the warning: no token by default, any origin accepted, and its command tool behind it. The rules here, which are also the SDK's defaults for a local server:

- Every request needs a bearer token, shown in Preferences with a copy button and kept in libsecret. There is no setting to run without one. **As built (WP-140):** one token, made from `secrets` (43 characters) when HTTP is switched on and the keyring keeps none, under a schema of its own; switching off keeps it. The daemon holds it in memory and only a window (never a command, an MCP client or a program Tureen's agent started) may see it or have a new one made, which refuses the old from the next request. With the keyring locked or absent the listener stays closed and Preferences and the daemon's log say which; the keyring is read again at the next client attaching or leaving, setting changed or look from Preferences, since nothing watches it. Preferences shows the address as `http://127.0.0.1:<port>/mcp` (the listener is IPv4 alone) and the header `Authorization: Bearer <token>`.
- The `Host` header must be a loopback name with the listener's port (else 421), and an `Origin` header, when present, must be a loopback origin (else 403). A missing or wrong token is 401.
- No cross-origin headers are sent.
- The token is compared in constant time, and is never passed on a command line, where other programs can read it.
- Request bodies are limited in size (the SDK uses 4 MiB): 413 above it.
- One message to a POST: a batch is refused.
- A request's line and headers must come whole within 10 s and 16 KiB, before anything else is looked at; at most 64 connections and 64 first-form sessions are served, and a session with work in progress is never ended to make room (503 instead).
- An HTTP request is never marked as a command the agent started: the process behind a TCP connection is not looked at, so the token is what keeps such a command out.

## Policy for outside clients

**Decided on 2026-12-04,** for [step 5](development/step-5.md#decided-on-2026-12-04). This settles the readings this page had gathered. A call that would ask is put to the client's own user by elicitation where the client supports it, for any class of call, a paid one included; the yes covers one call and makes no rule. A client that cannot ask gets Tureen's card in the Activity window, with a notification and the five-minute wait; "always" there makes a rule for MCP clients only. A client that can ask and says no is refused (my reading, not asked). In the table below, "Approval: Paid calls" is the per-class `approval.*` values of the `mcp` profile, and "Remember approval" is not built (the setting was removed in step 4).

The server uses the `mcp` profile of the shared [policy](architecture.md#policy).

- **Allowed models** for MCP are a separate list that is **empty by default, meaning nothing is allowed**. The user opts models in.
- **Approvals.** With a window attached to the daemon, a call that needs approval raises the same approval card as an agent run, with a notification, and the call waits. Where the client supports it, the question can instead be put to the client's own user through the protocol (elicitation in the older form, an "input required" result in the newer), as Newelle's server does; a client that supports neither gets the refusal. With nobody to ask, the call is refused with an error that says so; only calls covered by remembered rules run.
- **Limits** apply per MCP session.

| Setting | Default for MCP |
| --- | --- |
| Maximum tool calls | 50 per session |
| Approval | Paid calls |
| Paid hosts | from the host type, as in [Conductor](conductor.md#guardrails) |
| Remember approval | this call |
| Cost budget | none |
| Parallel tool calls | 2 |

## Phases

**Cut on 2026-12-04:** phases 1 to 3 are [step 5's packages](development/step-5.md), WP-130 to WP-143. The MCP inspector of phase 1 is not used: it needs installing; a scripted client and `mcp-types` stand in, and a real client is tried once at the end.

1. **Core and stdio:** `src/mcp/jsonrpc.py`, `server.py`, the `tureen mcp` command, the `mcp` profile with its empty allowed-models list. The `initialize` form (2025-11-25) first, since most clients send only that ([E3](#which-form-clients-send-e3)), then 2026-07-28. Tested with a scripted client in the unit tests and with the MCP inspector.
2. **HTTP:** the listener in the daemon, token and origin check, and the Preferences page (on or off, port, token, allowed models). From here the server is tested with the protocol's [conformance suite](decisions/mcp-sdk-or-own-code.md#mc5-knowing-our-own-code-is-right) in CI, at both revisions, including its `Host` and `Origin` check (C56, decided on 2026-11-27). The suite does not test over stdio.
3. **In the window:** MCP sessions in the timeline, approval cards for outside calls, notifications.
4. **Later:** resources for collections, prompts for recipes.

Phase 1 needs steps 1 to 3 of the [build order](architecture.md#build-order). Phase 3 needs the Conductor tab.

## Open questions

Decided on 2026-11-27, when every open question was gone through:

- **Who approves (C12):** the client's user, through the client, by elicitation. Only within what Tureen's user set up for outside clients: the `mcp` profile's allowed models, empty until set, and its limits, both changed only in Tureen's window. A client without elicitation falls back to Tureen's card and the five-minute wait.
- **A token for stdio (C13):** none.
- **Images (C14):** inline up to a size limit, a resource link backed by the artifact above it. Never a path.
- **Progress (C15):** a count and a short status; the text arrives once, as the result.
- **The HTTP listener (C43):** up only while Tureen is in use. A client that wants Tureen at any time uses stdio.
- **Calls in the history (C23):** recorded in an activity list of their own.
- **The agent as a tool (B7), A2A (B16), an OpenAI-form endpoint (B15):** later.

What follows from C12 and C13 together, my reading and not yet discussed:

- A client driven by a model can answer its own question. So for an outside client the safeguards are the allowed-models list and the limits, not the approval. Anything on this page that names Tureen's card as the safeguard for stdio is superseded by this.
- A client's "yes" covers one call. It makes no lasting rule and can't widen the list.
- Whether paid calls should still come to Tureen's card was offered and not chosen.

The questions as they stood:

- **HTTP with nothing attached.** The listener is down when the daemon is. Is that acceptable for HTTP clients, or should an HTTP listener that is switched on count as a reason for the daemon to stay? That would be background running, which B10 said no to.
- **Does the bridge parse, or only relay?** Answered on 2026-11-27: it only relays, and the protocol is in the daemon, which owns the tools (C54).
- **Who approves:** Tureen's user at Tureen's card, or the client's user through the client? They may be the same person at the same desk, or not.
- **A token for stdio?** Any program running as the user can start `tureen mcp` and spend money on paid hosts. The empty allowed-models list and the approval default are the protection. Is that enough?
- **Image results:** inline base64 in `content`, which some clients limit in size, or a file path or resource link?
- **Streaming text:** MCP tool results are not streamed. Is progress with partial text worth sending, or only a count?
- **Should `tureen mcp` sessions appear in the window's history** when no window was attached while they ran? See [Decisions: Sections, names and where tools run](decisions/sections-names-and-tools.md#ui5-calls-from-outside-the-window-c23).
