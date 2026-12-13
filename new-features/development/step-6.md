# Step 6: the MCP client

Written on 2026-12-04. This page cuts step 6 of the [development plan](README.md) into packages, WP-150 to WP-163. The cutting, the order and the sizes are my proposal. What the user decided is in [one table](#decided-on-2026-12-04); everything else that is new is marked **proposed**.

---

## What step 6 is

Tureen connects to MCP servers that other people wrote, and offers their tools to its own runs beside Tureen's own. A server is a program the daemon starts and talks to over its standard input and output, or an address it reaches over HTTP. Each tool of each server becomes one entry in the tool registry, under the name `server__tool`. From there on a run, the policy check and the record treat it as a tool, with rules of its own for trust.

It holds the first three phases of [the client's page](../mcp-client.md#phases): the core, the settings and Preferences, and the tools in runs. It also holds one thing that page had left for later: answering a server's question to the user (elicitation).

It does not hold OAuth, resources, prompts, sampling or roots (later), stdio servers in the Flatpak (with step 7's containment), or tools that touch files and run commands (step 7).

## What the source has today

Two subagents read the source and the plan pages on 2026-12-04, on the branch `agentic-architecture-step-5-mcp-server`. This is their reading; each package checks what it relies on before it builds.

- **Storage and hooks exist and nothing uses them.** The tables `mcp_servers` and `mcp_server_tools` are in the schema. `approval_rules` has the kind `mcp_tool` with a `server_id`, and `RuleDatabase.matching` takes one. `policy.Call.trust` is there, marked "step 6; not read yet". `rule_words.py` has the words for an outside server's tool. No repository reads the server tables, no engine call names them, and `Executor._facts` passes neither `trust` nor `server_id`.
- **`src/mcp/jsonrpc.py` fits a client.** It has framing, parsing, `Requests` (this side's requests, matched by id), `Incoming` (the other side's requests), and the cancel and progress messages. It lacks a read loop, time limits, a way to fail every waiting request when a connection drops, and the routing of progress by its token.
- **The protocol revisions are listed only in `src/mcp/server.py`** (`SERVED`, `MODERN`, `SUPPORTED`).
- **The registry cannot remove or replace a source.** `ToolRegistry.register(source, tools)` is all or nothing: one tool whose schema fails refuses the whole source. A name is `[A-Za-z0-9_-]{1,64}`. A schema with a `$ref` it cannot resolve locally is refused.
- **The tool list is treated as fixed.** Windows read `tools/list` once and are not told of a change. Conductor's sources are `('tureen',)`. A run that waits is re-armed when the daemon starts and expects its tool to be registered already.
- **Tureen's MCP server would pass outside tools on.** `server.Connection._tools()` gives its clients every registered tool that is not switched off.
- **Only `engine/reaper.py` may start a process,** and a test (`test_architecture.py`, `SPAWNERS`) fails for any other. The reaper sends no signal. Nothing handles a child's environment or its standard error, and nothing ends children when the daemon stops. The daemon adopts orphans (`peer.adopt_orphans`), so a server's own children are reaped when they end.
- **A process the daemon started is marked** if it connects back to the socket (`peer.descends`): it may list Tureen's tools and call none.
- **The HTTP client code is libsoup** (`providers/transport.py`). It gives no access to a response's headers except through a hook, has no parser for event streams, and raises on any status that is not 2xx. The MCP server's HTTP is the standard library's. The tests' `HttpMcpClient` (`tests/mcp_client.py`) is the nearest thing to an HTTP MCP client.
- **The tests have a scripted MCP client and no scripted MCP server.** The specification's JSON Schemas for 2025-11-25 and 2026-07-28 are in `tests/fixtures/mcp/`, checked by `tests/mcp_schema.py`. The CI job `conformance` runs the suite's server scenarios only.
- **A chat refuses `write` and `execute` outright.** No tool of those classes exists yet.
- **`tureen mcp` takes no arguments:** any first word `mcp` goes to the bridge.
- **The Flatpak's manifest** shares the network and has no permission to start host commands.

## Decided on 2026-12-04

The user answered eight questions, in two rounds.

| | Question | Decided |
| --- | --- | --- |
| 1 | How much step 6 holds | **Phases 1 to 3, and a server's questions.** The core, Preferences, the tools in runs, and elicitation answered. OAuth, resources, prompts, sampling and roots stay later. |
| 2 | An outside tool's risk class | **A tool the server marks read-only is `network`; every other is `write`.** |
| 3 | A tool the user has not seen, or one that changed | **Off until looked at.** |
| 4 | Ending a stdio server that will not go | **Close its input, wait, then signal that one PID.** SIGTERM, then SIGKILL, to the one process the daemon started and still holds. Never a group. |
| 5 | Many tools | **A limit now; the search tool as a late package of this step.** |
| 6 | A call typed by hand, `tureen tools call server__tool` | **Typing it is the approval, as for Tureen's own tools.** |
| 7 | Where a stdio server's `PATH` comes from | **The daemon's own, and the error says what it was.** |
| 8 | Who answers a server's question | **The user; or, in an agent run with nobody there, the agent's model.** |

I recommended otherwise on three: 1 (no elicitation yet), 6 (the server's trust level applies to a typed call) and 8 (the user only, declined when nobody is there).

**What follows from them (my reading).**

- **From 2:** a chat may use an outside tool only where the server says it is read-only. The hint is the server's own claim. A false one gets a tool into a chat; it does not get it past the question, since a server's trust level is "ask every call" until the user changes it. Decision 3 covers a hint that changes later. With step 6 the first `write` tools exist, as [step 2](step-2.md) and [step 4](step-4.md) expected.
- **From 3:** Tureen must keep what the user accepted. A fingerprint of each accepted tool (its name, description, input schema and hints) is stored; the storage page's line "a tool the server offers with no row is on" is replaced.
- **From 4:** the reaper's rule "sends no signal, ever" gains one exception, written in one place and proved by a test. A server's own child (the `node` that `npx` starts) is not signalled. If it stays after its parent is gone, the daemon adopts it and reaps it when it ends, and the server's log says it was left.
- **From 6:** a script may run any outside tool that is switched on, with no question, whatever the server's trust level. What stands in its way is the switches, decision 3, and the limits. This closes [step 4's left-open row 8](step-4.md#left-open) for outside tools.
- **From 8:** a server could word a question to draw something out of a model. **Proposed**, to keep that narrow: only an agent run does this, never a chat or a command; the question reaches the model as untrusted text, like a tool's result; the record says the model answered; and each server has a switch for it, off until the user turns it on. The switch's default is mine and was in the plan the user approved; it was not asked on its own.

**Decided earlier, and kept.**

| Id | What |
| --- | --- |
| MC1 | Tureen's own code speaks the protocol; no SDK at run time. |
| C16 | Header tokens first; OAuth later. |
| C17 | Every definition up to a limit; a search tool beyond it. |
| C18 | The daemon owns every connection, so one running server is shared by the window and commands. |
| C19 | The environment deny-list, tool name repair and required servers are taken. The package check is not. |
| C56 | The conformance suite runs against the client in CI. |
| C57 | The form a server answered is remembered with its entry, across daemon starts. |
| CF4 | The Flatpak has HTTP servers only, for now. A native install has both, with stdio not contained at first. |
| L5 | For an outside tool, the trust level stands in for `approval.*` in the order of the check. |
| S21 | Changing a server's command, arguments or address removes its rules and its tools' rows. An imported server arrives off. |
| S23 | A server has 60 seconds to start; its own value wins. |
| | Tureen's MCP server does not pass other servers' tools on. |

**Where the pages disagreed, and what stands.**

| Matter | One page | Another | Stands |
| --- | --- | --- | --- |
| Who owns a connection | [Architecture](../mcp-client.md#architecture): a command and the window each open their own. | C18: the daemon. | The daemon. |
| How a server is started | The client's page: `Gio.Subprocess`. | [PM3](../decisions/process-model.md#pm3-rules-for-engines-side-by-side) as built: `reaper.spawn` only. | `reaper.spawn`. |
| The judge in the tests | `mcp-types`. | [Step 5](step-5.md#decided-on-2026-12-04): the specification's schemas with `jsonschema`. | The schemas. |
| How long the form is kept | [MCP: SDK or own code](../decisions/mcp-sdk-or-own-code.md#still-open): 7 days. | C57: across daemon starts, time not chosen. | **Proposed:** 30 days, and at once when the entry changes. |
| A tool with no row | [Storage](../storage-schema.md#mcp_servers-and-mcp_server_tools): on. | [Trust](../mcp-client.md#trust): off until turned on. | Decision 3. |
| The package check | C19: not taken. | The setting `mcp_client.check_packages` is still listed. | Not built; the key is struck out. |
| Shared transports | [Architecture](../architecture.md#mcp-wire): client and server share them. | As built, the server's HTTP is its own. | They share `jsonrpc.py` only. |
| Conformance | C56: server and client. | WP-141 built the server's job. | [WP-161](#wp-161-conformance-for-the-client-in-ci) adds the client's. |
| Outside tools in a chat | [Where the tools appear](../mcp-client.md#where-the-tools-appear): open. | B3: a chat runs `read` and `network` tools. | Decision 2. |
| What a server may ask | [The client's page](../mcp-client.md#what-servers-may-ask-of-tureen): nothing answered in the first version. | | Decision 1: elicitation is answered. |

## How the pieces fit

```
  Preferences: servers page ──┐              a run, a chat, `tureen tools call`
                              │ servers/*                   │ a tool call
                              ▼                             ▼
                    ┌──────────────────────── daemon ───────────────────────┐
                    │  server list (mcp_servers)      tool registry          │
                    │        │                         source per server     │
                    │        ▼                         `server__tool`        │
                    │  mcp/client.py  ◄── tools/mcp.py ◄── executor, policy  │
                    │   connections        one Tool        (trust, rules)    │
                    │   │          │       per outside tool                  │
                    └───┼──────────┼─────────────────────────────────────────┘
              stdio     │          │   HTTP
        (reaper.spawn)  ▼          ▼
              a server process   a server at an address
```

- **The server list** is rows in the database and secrets in the keyring. Only a window may change it.
- **A connection** belongs to the daemon. It opens when a run first needs one of the server's tools, or when the user presses Test. It closes when idle, and all close when the daemon stops.
- **The tool list** of a server is kept on disk, so the registry and the window have it before the server has started.
- **An outside tool** is a `Tool` like any other. Its `risk()` answers from what is kept, without reaching the server.

## The packages

One at a time, in this order. Sizes are S, M and L, and are guesses.

| Package | What | Size |
| --- | --- | --- |
| [WP-150](#wp-150-the-server-list) | The server list | M |
| [WP-151](#wp-151-a-connection-over-stdio) | A connection over stdio | L |
| [WP-152](#wp-152-both-forms-and-the-tool-list) | Both forms, and the tool list | M |
| [WP-153](#wp-153-http) | HTTP | L |
| [WP-154](#wp-154-outside-tools-in-the-registry) | Outside tools in the registry | L |
| | **Stop and look** | |
| [WP-155](#wp-155-policy-for-outside-tools) | Policy for outside tools | M |
| [WP-156](#wp-156-the-servers-page) | The servers page | L |
| [WP-157](#wp-157-import-and-export) | Import and export | S |
| [WP-158](#wp-158-outside-tools-in-runs) | Outside tools in runs | L |
| | **Stop and look again** | |
| [WP-159](#wp-159-a-servers-questions) | A server's questions | L |
| [WP-160](#wp-160-the-search-tool) | The search tool | M |
| [WP-161](#wp-161-conformance-for-the-client-in-ci) | Conformance for the client in CI | M |
| [WP-162](#wp-162-documentation) | Documentation | S |
| [WP-163](#wp-163-closing-step-6) | Closing step 6 | S |

**What depends on what.** WP-152 and WP-153 need WP-151 and not each other. WP-154 needs WP-150 and WP-152. WP-155, WP-156 and WP-158 need WP-154 and not each other. WP-157 needs WP-156. WP-159 and WP-160 need WP-158. WP-161 needs WP-153.

Every package also meets the [agent brief](agent-brief.md)'s "done": the tests it touched pass, `ruff` and `mypy` are clean, and nothing is left running.

**How the client is tested.** By a scripted server the tests write (WP-151): a small Python program that reads lines and answers from a script the test gives it, and ends by itself at a deadline. Over HTTP, the same script behind a loopback listener. Every message Tureen writes is checked against the specification's schema for its revision (`tests/mcp_schema.py`). **No package installs anything on the host,** runs `npx`, `uvx` or `docker`, starts a real MCP server, or reaches a server on the network. A real server is tried once, in WP-163, with the user's go-ahead.

**Signals.** One function in the source may send a signal, and only to the PID of a server process the daemon started and still holds (decision 4). Tests and build agents send none of their own beyond that: no process group, no PID 0 or -1, no `killall`, `pkill` or `os.killpg`. Every process a test starts ends by itself at a deadline.

**The specification is read, not remembered.** Each package that writes protocol reads the revision's own text and schema for the messages it builds. What this page and [the client's page](../mcp-client.md#architecture) say about a message's fields is a guide; where they differ from the specification, the specification wins and the page is corrected.

---

### WP-150. The server list

**Builds.**

- **A repository** for `mcp_servers` and `mcp_server_tools`: add, change, remove, list, one by id or name. A name is unique and fits the tool prefix (see [WP-154](#wp-154-outside-tools-in-the-registry)); `tureen` is refused as a name.
- **A migration** for what the tables lack. **Proposed:** `mcp_servers.is_required` (C19), `mcp_servers.model_answers` (decision 8's switch, off), and a table `mcp_server_tool_list` holding, for each server and tool, the definition last read and the fingerprint the user accepted. Its exact shape is the package's to settle.
- **Secrets.** A secret environment value or header is `{"secret": true}` in the row and its value in the keyring, under a schema of its own, named by the server's id and the value's name. Removing a server removes its secrets. With the keyring locked or absent, a server that has secrets does not connect and says why (**proposed**, as step 5 did for HTTP).
- **S21:** changing `command`, `arguments` or `url` removes the server's rules, its tools' rows and its accepted fingerprints, and forgets its protocol form.
- **Engine calls** for the list (**proposed** names: `servers/list`, `servers/get`, `servers/add`, `servers/update`, `servers/remove`). Any client may list; only an unmarked window may write. A secret's value is never in an answer: an answer says only that one is set.
- **The settings** `mcp_client.start_seconds` (60), `mcp_client.call_seconds` (300), and, **proposed**, `mcp_client.idle_seconds` (600) and `mcp_client.max_tools` (40). `mcp_client.check_packages` is not built.

**Reads.** [`mcp_servers` and `mcp_server_tools`](../storage-schema.md#mcp_servers-and-mcp_server_tools), [Server configuration](../mcp-client.md#server-configuration), [Outside MCP servers](../settings-inventory.md#outside-mcp-servers), [Who may call what](../engine-protocol.md#who-may-call-what), [WP-140 as built](step-5.md#wp-140-the-token-and-its-page) for a keyring schema of its own.

**Touches.** A new `src/mcp_servers.py` (or beside `settings_store.py`), `src/database.py`, `src/credentials.py`, `src/settings_registry.py`, `src/engine/` (names, calls, the service), `own.py`. Tests: a new `tests/test_mcp_servers.py`.

**Reuses.** `RuleDatabase` (the cascade from `mcp_servers`), `CredentialStore` and the `HttpToken` pattern, `tests/host_kit.MemoryKeys`, `DaemonCase`.

**Out of scope.** Connecting to anything. The page in Preferences (WP-156). Import (WP-157).

**Done when.** Tests add, change and remove a server of each transport; a row that breaks the table's check is refused in words; a secret is in the memory keyring and in no row, answer or log line; a command and a marked connection are refused a write; S21 removes what it should; the migration runs on a version-22 store.

**To settle.** The shape of the kept tool list. Whether the upgrade needs anything for a store that already has rows (none should: nothing writes them today).

---

### WP-151. A connection over stdio

**Builds.**

- **`src/mcp/client.py`,** headless and without GLib: a connection that sends requests and notifications, matches answers, takes the server's own requests and notices, and has a time limit on each request. When the connection drops, every waiting request fails with one error that says so. `jsonrpc.Requests` gains what that needs.
- **Starting.** Through `reaper.spawn`, with the command, arguments and working folder of the server's row. Never through a shell.
- **The environment** (decision 7, C19): `HOME`, `PATH`, `SHELL`, `TERM`, `USER` and `LOGNAME` from the daemon's own, then the row's values. Nothing else of the daemon's. Names on the deny-list (`LD_PRELOAD`, `PYTHONPATH`, `NODE_OPTIONS` and their like; the list is the package's to write, from [What others do](../mcp-client.md#what-others-do)) are refused when a row is saved, `PATH` excepted: a row may set it. A command that is not found gives an error naming the `PATH` that was searched.
- **Standard error** goes to a log file for that server, of bounded size, in Tureen's state folder. It is never parsed and never shown to a model.
- **A reader thread** for each connection. Lines over the limit, and lines that are not JSON, are counted and logged; a server that sends only such lines fails its start.
- **The start's time limit** (S23), from launch to the end of the handshake. WP-152 fills the handshake; here a fixed first exchange is enough to prove the limit.
- **The ending** (decision 4), in one function: close the server's input; wait (**proposed:** 5 seconds); SIGTERM to that PID; wait (5 seconds); SIGKILL to that PID. The PID is signalled only while the daemon still holds the child unreaped, so the number cannot have passed to another process. All servers are ended when the daemon stops, side by side, inside the daemon's own stop time.
- **A crashed server** fails its waiting calls. It is started again at the next call, not by itself.
- **A scripted stdio server** for the tests, `tests/mcp_server_script.py`: it answers from a script, can be told to hang, to ignore a closed input, to ignore SIGTERM, to write to standard error, and to start a child of its own. It ends by itself at a deadline whatever happens.

**Reads.** [Architecture](../mcp-client.md#architecture), [Trust](../mcp-client.md#trust), [PM3](../decisions/process-model.md#pm3-rules-for-engines-side-by-side), [PM7](../decisions/process-model.md#pm7-the-daemons-life), [WP-132 as built](step-5.md#wp-132-the-protocol-first-form) for `jsonrpc.py`.

**Touches.** `src/mcp/client.py` (new), `src/mcp/jsonrpc.py`, `src/engine/reaper.py`, `src/daemon.py` or `src/runtime.py` (the stop), `tests/test_architecture.py` (the one signal, the one spawner). Tests: a new `tests/test_mcp_client_stdio.py`.

**Reuses.** `reaper.spawn`, `reaper.wait`, `own` and `disown`; `engine/wire.py`'s `encode` and `LineReader`; `jsonrpc.Requests` and `Incoming`.

**Out of scope.** The real handshake and the tool list (WP-152). HTTP (WP-153). Containment of the server: none, natively, by CF4.

**Done when.** With the scripted server: a start, a start that runs out of time, a command not found (the error names the `PATH`), a crash with calls waiting, and each stage of the ending, each proved by a test. A test shows the child's environment holds the six names and the row's and nothing else. A test in `test_architecture.py` fails for any `kill` or `send_signal` in `src/` outside the one function. A test shows a server's own child is not signalled and is reaped when it ends. Nothing is left running after the tests.

**To settle.** Whether the daemon's life ([PM7](../decisions/process-model.md#pm7-the-daemons-life)) counts a connected server. **Proposed:** no; a server alone does not keep the daemon up, and the daemon's stop ends it.

**As built (2026-12-04, `1eb8c20`).** Settled as proposed: a server does not keep the daemon up. There is no state folder, so a server's standard error is in `mcp-logs/<server id>.log` in the data folder, beside `daemon.log`, at most 1 MiB and one older file. The waits are 5 s and 5 s, and 5 s more after SIGKILL. The environment deny-list is goose's `DISALLOWED_KEYS` without `PATH`, and ten names more (`BASH_ENV`, `ENV`, `PYTHONUSERBASE`, `NODE_PATH`, `PERL5LIB`, `PERL5OPT`, `PERLLIB`, `JAVA_TOOL_OPTIONS`, `_JAVA_OPTIONS`, `GCONV_PATH`). A command is looked for only in the full paths of the `PATH` the server is given. The server starts in a session of its own (`start_new_session`); nothing signals its group.

---

### WP-152. Both forms and the tool list

**Builds.**

- **The handshake in both forms.** `server/discover` is tried first, with a short time limit of its own (**proposed:** 5 seconds); a server that does not answer it, or answers that it does not know the method, is sent `initialize` (2025-11-25, and the older revisions it may answer with). The list of revisions moves from `server.py` to a place both sides read.
- **The form remembered** (C57): written to `protocol_form` and `protocol_probed_at`. Used without a probe for, **proposed**, 30 days; probed again after that, when the entry changes (S21), and when the remembered form fails.
- **What the client declares:** nothing that it does not answer. Until WP-159, no capability; a server's request is refused with the standard error. `ping` is answered.
- **The tool list:** `tools/list` read page by page, with a bound on pages and on the whole size. Each definition is kept on disk (WP-150's table) with a fingerprint of its name, description, input schema and hints.
- **A change:** the server's list-changed notice, or the second form's time-to-live, makes the list be read again. A tool whose fingerprint differs from the accepted one is marked changed; one with no accepted fingerprint is marked new (decision 3). What "accepting" does is WP-156's; here the marks are kept and can be read by `servers/get`.

**Reads.** [Architecture](../mcp-client.md#architecture) ("Two protocol forms", "Tool list"), [WP-134 as built](step-5.md#wp-134-the-second-form), [C57](../open-questions-before-development.md), the specification for both revisions.

**Touches.** `src/mcp/client.py`, `src/mcp/server.py` and a shared place for the revisions, the repository of WP-150. Tests: `tests/test_mcp_client_forms.py`; the scripted server learns both forms.

**Reuses.** `jsonrpc`'s `META_*` names; `tests/mcp_schema.py`.

**Out of scope.** Calling a tool (WP-154). Resources and prompts: a server's capabilities for them are read and not used.

**Done when.** The scripted server in the second form, in the first, in an older revision, and as an old server that never answers the probe: each connects, and the form is remembered and reused. Every message Tureen wrote validates. A list of several pages is read whole; a list over the bound fails in words. A changed description and a new tool are each marked.

**To settle.** What a server's 2026-07-28 list answer says about how long it may be kept, read from the specification.

**As built (2026-12-04, `c8a82b3`).** *The time-to-live:* 2026-07-28's `server/utilities/caching` gives each `tools/list` page a `ttlMs` (an integer, 0 or more) and a `cacheScope`; the list is fresh that long after each page arrived, absent or negative counts as 0, and the time is not a polling interval, so the list is read again when next needed, with no timer. *Corrected from the plan:* the specification's stdio page says an older server is recognised by any error that 2026-07-28 does not define, not by one code; and on `-32022` the client takes a revision from the server's `supported` list rather than falling back. *In the second form* `notifications/tools/list_changed` comes only on a `subscriptions/listen` stream, which the client does not open, so there only the time-to-live makes the list be read again (left open). A remembered second form has no opening exchange, so its failure is found at the first request, which probes once and is sent again. The trigger "the reported version changes" on the client's page is not built.

---

### WP-153. HTTP

**Builds.**

- **Streamable HTTP as a client,** in both forms: a POST for each request; an answer as JSON or as an event stream; the first form's session id kept and sent, and a session the server has forgotten started again once; the second form's headers written to match the body.
- **Headers** from the server's row, secret ones from the keyring. A header's value is in no log line or error.
- **Cancel:** a call's `Gio.Cancellable` closes its stream and sends the cancel notice where the form has one.
- **Failures in words:** an address that does not answer, 401 and 403 (a token is missing or wrong), 404 at the address, a stream that drops in the middle of a call.
- **The address:** `http` and `https`. An address is the user's own entry, so loopback and private addresses are allowed, unlike `fetch_url`.

**Reads.** [Architecture](../mcp-client.md#architecture), [MC3](../decisions/mcp-sdk-or-own-code.md#mc3-two-http-stacks), [WP-139 as built](step-5.md#wp-139-http-in-the-daemon), the specification's transport pages for both revisions.

**Touches.** `src/mcp/client.py` or a new `src/mcp/client_http.py`; perhaps `src/providers/transport.py`. Tests: `tests/test_mcp_client_http.py`, with the scripted server behind a loopback listener.

**Reuses.** `tests/web_fixture.py`; the tests' `HttpMcpClient` as a guide to the exchange; Tureen's own MCP listener as a second server to test against, in a test daemon.

**Out of scope.** OAuth: a server that answers 401 with a sign-in challenge is told apart and said to need sign-in, which Tureen does not do yet. A GET stream opened by the client for the server's own messages, unless WP-159 needs it.

**Done when.** The exchanges of WP-152 pass over HTTP in both forms. A wrong token, a dropped stream, a forgotten session and a cancelled call each have a test. Tureen's client lists the tools of Tureen's own server in a test daemon.

**To settle, before code.** Which library. `providers/transport.py` (libsoup) brings the proxy and certificate handling the providers have, and needs a way to read headers and statuses and a parser for event streams. The standard library's `http.client` is what the tests and the server use, and brings neither. **Proposed:** libsoup, extended; the lead may choose otherwise and says why.

**As built (2026-12-04, `f26fe10`).** *Chosen by the lead:* the standard library's `http.client`, with `ssl.create_default_context()`, not libsoup. `src/mcp/client.py` was built headless and without GLib (WP-151), Tureen's own server and the tests already speak MCP over HTTP with the standard library, and an event-stream reader and access to statuses and headers were needed either way. No proxy (left open). A call is cancelled by the client's own `stop` event, not a `Gio.Cancellable`. A sign-in is told apart only when the 401's challenge names `resource_metadata`. 2025-11-25's resume of a dropped stream by `GET` and `Last-Event-ID` is built, up to 5 empty resumes in a row. 2026-07-28's `Mcp-Param-*` headers are written from the tool list, read first when the connection has none. Redirects are not followed. In the first form a list-changed notice that comes outside a request's stream is not seen, since the client opens no `GET` stream (left open). No https success test: making a certificate needs a tool not installed.

---

### WP-154. Outside tools in the registry

**Builds.**

- **`src/tools/mcp.py`:** one `Tool` for each outside tool. Its title and description are the server's, cleaned as outside text. Its `risk()` answers from the kept definition and never reaches the server.
- **Names:** `server__tool`. The server's part is the row's name; the tool's part is the server's name for it, with characters outside `[A-Za-z0-9_-]` rewritten, cut to fit 64 in all, and made unique within the server. The registry keeps the real name for the call. This closes [step 2's left-open row 11](step-2.md#left-open). Name repair (C19): a model's `server.tool` is read as `server__tool`.
- **The registry learns to replace and remove a source.** A source for each server, registered from the kept list when the daemon starts, before waiting runs are re-armed, and replaced when the list changes. A tool whose schema does not pass is left out by itself and marked in the kept list with the reason; the rest of its server's tools register.
- **Which tools register:** those of a server that is on, that the user accepted (decision 3) and has not switched off. Until WP-156 gives a way to accept, a test accepts through the repository.
- **Connecting:** at the first call that needs the server, under the start's time limit. Kept between calls. Closed after `mcp_client.idle_seconds` with no call. A server that is switched off or removed is ended, and its waiting calls fail in words.
- **A call:** `tools/call`, with the run's cancel sent as the protocol's, progress passed to the run, and the call's time limit (`call_seconds`).
- **Results:** text becomes a `text` artifact and images become `image` artifacts, so both have handles. `structuredContent` becomes `structured`. `isError` becomes the tool's error, with the server's words. Audio, resource links and embedded resources are kept as what they are in the log and described to the model in a line; they are not fetched. A result over the size limit is cut, with the handle to the whole.
- **Kept out of Tureen's MCP server:** an outside client of Tureen never sees or calls another server's tool.

**Reads.** [Architecture](../mcp-client.md#architecture) ("Names", "Results", "Lifetime"), [WP-60](step-2.md#wp-60-tool-types-and-registry), [WP-66](step-2.md#wp-66-artifacts-and-handles), [What is offered](../mcp-server.md#what-is-offered).

**Touches.** `src/tools/mcp.py` (new), `src/tools/registry.py`, `src/runtime.py`, `src/mcp/server.py` (the exclusion), `src/engine/tools.py`. Tests: `tests/test_mcp_tools.py`, `test_mcp_server.py`.

**Reuses.** `ToolResult`, `ctx.store_artifact`, `Output.clean`, the executor's size limits, `tests/tool_kit.py`.

**Out of scope.** The class and the trust level (WP-155): here every outside call is refused unless a test says otherwise, so nothing runs unasked between the two packages. Sessions' own sets (WP-158).

**Done when.** With the scripted server in a test daemon: `tureen tools list` shows its accepted tools under their prefixed names; a call through the engine reaches it and its text, image and error results come back as Tureen's; a long name and a name with a dot are mapped and called by the real name; one bad schema leaves one tool out; a cancelled call sends the cancel; an idle connection closes and the next call opens it; an MCP client of Tureen's lists and can call none of them.

**To settle.** A run that waits for an approval of an outside tool across a daemon restart: the tool is registered from the kept list, so it is found; whether its server must then be started is the lead's to write down.

**Written down by the lead on 2026-12-04, before code:** no. The waiting run finds its tool in the registry, from the kept list, and nothing is started when it is re-armed. The server is started when the call is answered and runs, as at any first call, under the start's time limit; a start that fails fails that call in words.

---

### Stop and look

The lead runs, through the real launcher and a test daemon with its own data folder: the scripted server added through the repository, `tureen tools list`, and a typed `tureen tools call` in each form and over HTTP. It reads the server's log and the daemon's log, and checks that nothing is left running. What it finds is written into this page before WP-155.

**Run on 2026-12-04 at `f884bd7`** with `development/tools/stop_look_6.py` (not in git): temporary folders only, the built launcher `_build/src/tureen` with its `pkgdatadir` pointed at the source tree, a test daemon with outside calls allowed (`daemon_child --app --outside-calls`), and the scripted server in the first form over stdio, the second form over stdio and the second form over HTTP, each with `echo`, `picture`, `files.read` and `fail` accepted through the repository and `change` not accepted. What it showed:

- `tureen tools list` gives Tureen's seven tools and then each server's four as `first__echo`, `first__fail`, `first__files_read`, `first__picture`, and the same for `second` and `web`; the title column is the server's own name for the tool (`files.read`). `web__change`, not accepted, is not there, and calling it says `There is no tool named web__change.` (exit 2). The words do not say it is waiting to be looked at; that is the servers page's to show (WP-156).
- A typed `tureen tools call` reached each server: `echo` printed its text, `(stored as text#1)` and its structured value in each form and over HTTP; `first__files_read` was called by its real name `files.read`; `second__picture` printed its text and `Image image#1 (image/png, 32 bytes).`; `web__fail` ended with status 1 and `The tool fail of the server web failed: Nothing is there.`
- The daemon's log names each connection and, at its stop after the grace, each server's ending: both stdio servers `ended at input`, the HTTP connection closed. Each server's log, `mcp-logs/<id>.log`, holds its start and its ending with how many calls were waiting (none). Nothing was left running.

Nothing found needs a change before WP-155.

---

### WP-155. Policy for outside tools

**Builds.**

- **The class** (decision 2): `network` where the kept definition has `readOnlyHint` true; `write` otherwise, and where there are no hints. Read from the accepted definition, so a server cannot change it without the tool going off (decision 3).
- **The trust level** (L5): `Executor._facts` passes `trust` to `policy.Call`, the tool's own where set, else its server's. `ask`: every call asks. `ask_writes`: a call of a tool not marked read-only asks. `never_ask`: none asks. It takes the place of `approval.<class>` in the order of the check; a deny rule, the allowed models and the limits come before it as for any tool.
- **Rules:** "always" on the card writes an `mcp_tool` rule for that server and tool; `matching` is given the `server_id`. The rules page shows them with the words step 2 wrote.
- **The card** names the server and the tool, in the server's own words cleaned, and says the tool comes from outside Tureen.
- **A typed call** (decision 6) is not asked about, as for Tureen's own tools. `--yes` and the `cli` profile behave as they do today for the tool's class.
- **A chat** refuses a `write` outside tool, with words that say it works in an agent run.
- **The profile `mcp`** never reaches an outside tool (WP-154); a test holds that here too.

**Reads.** [Trust](../mcp-client.md#trust), [The order of the check](../decisions/settings-storage.md#the-order-of-the-check), [Rules and lists are read live](../decisions/settings-storage.md#rules-and-lists-are-read-live), [WP-62](step-2.md#wp-62-the-policy-check), [WP-61](step-2.md#wp-61-rule-store-and-its-calls), [WP-82](step-3.md#wp-82-the-cli-profile-in-the-engine), [UI4](../decisions/sections-names-and-tools.md#ui4-tools-in-chat-tabs-b3).

**Touches.** `src/tools/executor.py`, `src/tools/policy.py`, `src/tools/mcp.py`, `src/rule_words.py`, `po/`. Tests: `tests/test_mcp_policy.py`, `test_policy.py`.

**Reuses.** `policy.check`'s order; `RuleDatabase.add` and `matching`; the approval card's parts.

**Out of scope.** Codex's "decide from the hints" as a fourth level: not taken. A paid outside server: no column says one costs money ([left open](#left-open)).

**Done when.** A table of tests: each trust level against a read-only and an unmarked tool, in a chat, an agent run and a command, typed and not. "Always" makes a rule that the next call matches and that S21 removes. The card's words name the server. A tool's own trust level wins over its server's.

**To settle.** Whether "allow for this run" on the card is offered for an outside tool. **Proposed:** yes, as for any tool.

**As built (2026-12-04, `32e7e72`).** Settled as proposed: "allow for this run" is offered. An `mcp_tool` rule names the tool by its server's own name with the `server_id`, not by the registered `server__part`, which a rename of the server would change and which a later tool could take: a deny rule must not stop matching. `TYPED_CLASSES` was `(paid, network, read)` and is unchanged; decision 6 is a separate condition, so a typed outside tool of any class runs unasked while Tureen's own typed `write` and `execute` stay checked. `approval.*`, `once_per_run` included, is not read for an outside tool. The rules page and `tureen rules` say "an outside server" without its name: the rule record has the `serverId` alone (left for WP-156). No engine call sets a tool's own trust level yet (WP-156).

---

### WP-156. The servers page

**Builds.**

- **A page in Preferences, "MCP Servers",** beside "MCP Clients". The list of servers, each with its state in words: off, not started, starting, connected, failed (why).
- **Add and edit:** name, transport, command and arguments and folder and environment, or address and headers; a value marked secret is hidden once saved; the trust level; required; the time limits; the switch for a model's answers (decision 8).
- **Test:** connects with what is in the form, without saving, shows the tools it found or the failure, and ends the server. Shown as a task that can be cancelled.
- **Accepting** (decision 3): saving a server after its tools were shown accepts them. Later, a new or changed tool is listed with a mark, off, with what changed shown side by side for a description; turning it on accepts it. "Accept all" is one button, with a count.
- **Each tool:** a switch and a trust level of its own. A tool left out for its schema is listed with the reason.
- **The log:** a row opens the server's standard-error log.
- **In the Flatpak** (CF4): stdio cannot be chosen, and the page says why. A stdio entry that arrived by import is listed, off, and cannot be turned on.
- **A changed command or address** warns before saving that the server's rules and accepted tools will be removed (S21).

**Reads.** [Server configuration](../mcp-client.md#server-configuration), [Flatpak](../mcp-client.md#flatpak), [CF4](../decisions/containment-and-flatpak.md#cf4-outside-mcp-servers), [WP-135 as built](step-5.md#wp-135-preferences-for-mcp-clients), [WP-72](step-2.md#wp-72-the-preferences-page).

**Touches.** `src/preferences.py`, a new `src/widgets/mcp_servers.py`, the engine calls of WP-150 (a `servers/test`, and accepting), `po/` for all fourteen catalogues. Tests: Broadway tests in `tests/test_mcp_servers_page.py`.

**Reuses.** `ToolSwitches`, `SettingRow`, the rules list, the long-task row that model downloads use.

**Out of scope.** Import and export (WP-157). The panel in a run (WP-158).

**Done when.** Broadway tests, over the scripted server: add, Test, save, the tools listed and accepted; a changed description shown and accepted; a failed start shown in words; a secret hidden after saving; the S21 warning. The Flatpak's wording is tested by faking the sandbox check.

**To settle.** Whether Test is required before a first save. **Proposed:** no; a server saved untested has no accepted tools, and the page says so.

**As built (2026-12-04, `4d04eac`).** Settled as proposed. *Decided by the lead in review:* accepting does not switch a tool on; only the tool's own switch both accepts and turns it on, so Accept All and a save after Test leave a tool the user switched off as it was. The side-by-side description needed the accepted definition, which was not kept: database version 25 adds it. CF4 is enforced in the engine as well as on the page (`src/flatpak.py`): in the Flatpak no stdio server starts, and a stdio row cannot be added on or switched on; the tests point the check at a missing file. Accepting by a test's `jobId` is tied to the server and to everything tested (secret values by name only, others by a hash). A kept secret is sent by Test only to the saved command or address. The log is read through `servers/log` as text, never a path. A trial writes its own log, removed after. The rules page and `tureen rules` name an outside rule's server (left by WP-155).

---

### WP-157. Import and export

**Builds.**

- **Import** of the `mcpServers` JSON other programs use: `command`, `args`, `env`, `cwd`, and `url` or `type` with `headers`. Each entry arrives marked `import` and off (S21), with no accepted tools. A name already taken is offered a new one. A value that looks like a secret (a header named `Authorization`, an environment name ending in `KEY`, `TOKEN` or `SECRET`) is offered as secret, and the user confirms.
- **Export** of the list in the same form. Secrets are left out, each with a placeholder that says so.
- **In the Flatpak,** stdio entries are kept, off.
- Both are in the window only ([SS6](../decisions/settings-storage.md#ss6-reading-and-editing-without-the-window)).

**Reads.** [Server configuration](../mcp-client.md#server-configuration), [SS6](../decisions/settings-storage.md#ss6-reading-and-editing-without-the-window).

**Touches.** `src/widgets/mcp_servers.py`, the repository. Tests: `tests/test_mcp_servers_import.py`, with files in the shapes Claude Desktop, Claude Code, VS Code and goose write, made up for the test.

**Out of scope.** Settings export as a whole ([left open](#left-open)). Reading another program's configuration file from its own place.

**Done when.** Each shape imports; what cannot be read is said entry by entry and the rest still arrive; an export read back in gives the same servers without their secrets.

**As built (2026-12-04, `fdea2bf`).** goose writes YAML: the part of YAML its file uses is read by a small reader of Tureen's own, with no new dependency; anchors, aliases, tags and the like are refused with the line. `sse` entries arrive as HTTP with a note (Tureen speaks Streamable HTTP only). Variables another program fills (`${input:...}`, `${VAR}`) are not filled: in a value they are left out, elsewhere kept as written, each with a note. Export carries what the `mcpServers` form holds; trust, required, time limits and the model-answers switch are not exported. The secret placeholder is a fixed English marker so that it reads back in any language.

---

### WP-158. Outside tools in runs

**Builds.**

- **A session's servers and tools:** none to begin with, in every kind of session. The session's tool set gains outside tools by name; the panel groups them by server, with a switch for a server and one for each tool.
- **The agent's panel and the chat's:** the same widget. In a chat, a `write` outside tool is listed and cannot be turned on, with the reason (decision 2).
- **Windows are told** when the tool list changes (a server added, accepted, switched, a list re-read), by an event; the panels refresh. Tureen's MCP server's own list does not change, since it never held them.
- **Starting a server for a run** is shown in the run as a step that can be cancelled, with the time it may take. A start that runs out of time says so and offers to try again with longer.
- **A required server** (C19) that does not start fails the run before its first turn, in words. One that is not required leaves its tools out and the run says so.
- **The limit** (decision 5): at most `mcp_client.max_tools` outside definitions in one run. Over it, the run is not started and the panel says how many are chosen and how many may be; [WP-160](#wp-160-the-search-tool) later changes this to the search tool.
- **In the record:** an outside tool's step in the timeline, the Activity window and `tureen history` names its server and is marked as from outside.
- **A recipe** that names an outside tool that is off, not accepted or gone says which, as [WP-115](step-4.md#wp-115-recipes-in-the-window) does for a tool that is off.
- **A sub-agent** gets outside tools only where its orchestrator's run has them; a run never gains a tool its session did not choose.

**Reads.** [Where the tools appear](../mcp-client.md#where-the-tools-appear), [WP-102](step-4.md#wp-102-the-session-and-its-tool-set), [WP-103](step-4.md#wp-103-the-agents-section-and-its-tab), [WP-71](step-2.md#wp-71-the-chat-tab), [A session's settings](../decisions/settings-storage.md#a-sessions-settings).

**Touches.** `src/agent/presets.py` and `loop.py`, `src/chat_run.py`, `src/engine/tools.py` and the events, `src/directory.py`, `src/widgets/tool_switches.py`, `options_panel.py`, `agent_view.py`, the timeline's step, `activity_window.py`, `src/cli/` history words, `po/`.

**Reuses.** The session's tool set and the executor's switch (WP-102); the long-task step.

**Out of scope.** The search tool. A server's questions.

**Done when.** Engine tests: an agent run and a chat each use an outside tool of the scripted server; a session with none chosen offers none to the model; over the limit; a required server down; a server down that is not required. Broadway tests: the panel's groups and switches, the refresh on a change, the `write` tool that cannot be turned on in a chat.

**As built (2026-12-05, `eaa97f2`).** The lead settled the panel: a collapsible group per server inside the existing tool panel, sorted by name, each with a switch and a count of the tools chosen. "Longer" is a one-off start limit of twice the seconds, at most 3600, for that start alone. A start runs on its own thread; a cancel abandons this run's wait and ends the connection only when nothing else holds or waits on it (C18). Servers start after the run's other checks. No sub-agent in the source takes tools, so the sub-agent rule holds by construction (tested). A chat whose required server fails is hidden as any turn that failed before its host was asked; the run's status carries the words. Before the timeout question the start step says only that it ran out of time.

**To settle.** Where the panel sits when there are many servers ([step 4's left open](step-4.md#left-open), the row on the panel's placement).

---

### Stop and look again

The lead runs an agent run in a test daemon, with a scripted model and the scripted server: a server added on the page, its tools accepted, one chosen in the run, the call asked about and answered, the result in the timeline and in the record. Then the same tool with "never ask", and a tool that changed between two runs. What it finds is written into this page before WP-159.

**Found on 2026-12-05 (`eaa97f2`, `development/tools/stop_look_6b.py`).** Against `daemon_child.py --app --models --kit` in temporary folders, with the model `test` scripted and the scripted server over stdio, through the calls the page makes: `servers/test` found the nine tools as a job; `servers/add` (on, trust `ask`) and `servers/accept` by the test's job accepted nine, one left out as `unfit`; `tools/list` gave eight with `outside` (server, real name, `readOnly`); the server's state was `notStarted`.

- **Asked and answered.** An agent run with `scripted__echo` chosen started the server as a step of its own (`SUBAGENT_STARTED` with `serverStart`, 60 seconds, not required, then finished), called the tool, and waited with "Allow echo of the outside server scripted to run? This tool comes from outside Tureen." and the five options; answered Allow Once, it completed. `tureen history show` gives "Starting the MCP server scripted", the call, "From outside Tureen: the server scripted, its tool echo", the result with its handle, the question and its answer, and the reply.
- **Never ask.** The same tool with the server's trust `never_ask`: no question, no start step (the connection was held), the call and the line naming the server.
- **A tool that changed between two runs.** With the tools file edited (a new description) and the second form with `ttl` 0, the next run's call was refused: "The tool scripted__echo of the MCP server scripted is no longer the one the user accepted…"; the server's tool is marked `changed`, with `changes` `["description"]` and the accepted description beside it, and it is gone from `tools/list`. In the first form, a server that changes its list without saying so (no `notifications/tools/list_changed`) is read again only when the connection starts again: the change is not seen while it is held, as the protocol has it.
- **Noted, not changed.** The model is offered a changed tool in the run in which the change is first seen, since the list is read at the call, not before the request; the call is refused, so nothing runs that was not accepted. Nothing was left running.

---

### WP-159. A server's questions

**Builds.**

- **The client declares elicitation** (form questions) and answers it, in both forms: the first form's `elicitation/create` request, and the second form's "input required" result, answered by sending the call again with the answer. The package reads the specification for each.
- **A question belongs to the call that was running.** A question with no call of Tureen's waiting is declined.
- **The card:** in the run's timeline, marked as a question from the named server and never as Tureen's own. Its fields are those of the server's schema, of the simple kinds the specification allows; anything else is declined. The server's words are cleaned and shown as outside text.
- **The answers:** accept with the values, decline, cancel. The run waits as it does for an approval, for `approval.wait_seconds`; then the daemon declines.
- **A command:** asked on the terminal where there is one; declined where there is none.
- **Nobody there, in an agent run** (decision 8): where the server's switch is on, the question is given to the agent's model as untrusted text, with the schema, and the model's answer is checked against the schema and sent, or declined if it does not fit. The model may decline. The record says the model answered, and what. Where the switch is off, declined. **Proposed:** "nobody there" means no window attached that may answer, by the rule of [WP-108](step-4.md#wp-108-who-answers-and-waiting-alone); with someone there, the card is shown and the model is not asked.
- **A request to open a web address** (the 2025-11-25 URL kind) is refused; the client does not declare it.
- **Never in a chat's hands or the `mcp` profile's:** a chat shows the card; it has no model answer.

**Reads.** [What servers may ask of Tureen](../mcp-client.md#what-servers-may-ask-of-tureen), [WP-137 as built](step-5.md#wp-137-elicitation) (the same messages from the other side), [The interrupt](../engine-protocol.md#the-interrupt), [Other reasons to wait](../engine-protocol.md#other-reasons-to-wait), [Nobody to ask](../engine-protocol.md#nobody-to-ask).

**Touches.** `src/mcp/client.py`, `src/tools/mcp.py`, `src/tools/executor.py` or the run's waiting, `src/agent/loop.py`, a card in `src/widgets/`, `src/cli/` (the terminal's question), `po/`. Tests: `tests/test_mcp_client_questions.py`.

**Reuses.** The waiting run and its answer (`answering.py`); `server.py`'s reading of the same schema; `structured.schema_validator`.

**Out of scope.** Sampling and roots: refused with the standard error. URL questions.

**Done when.** With the scripted server asking in the middle of a call, in both forms: accept, decline, cancel and expiry from a window; the terminal; a command with no terminal; an agent run alone with the switch on (a scripted model answers, the answer is checked, the record says so) and off; a question with a field of a kind not allowed. The card is told apart from an approval in a Broadway test.

**To settle, before code.** How a waiting question is carried on the engine's protocol: as an interrupt of a new kind beside the approval, with its own answer shape. The lead writes it into [the engine's page](../engine-protocol.md#other-reasons-to-wait) first. **Settled on 2026-12-05:** [A server's question](../engine-protocol.md#a-servers-question): reason `tureen:elicitation`, answer `{action, content}`, walking away sent as cancel and expiry as decline, the model's answer a subagent of the run with `answeredBy: "model"`; "nobody there" as proposed (WP-108's rule).

**As built (2026-12-05, `e69f75e`).** As settled in [A server's question](../engine-protocol.md#a-servers-question), with these: the interrupt's metadata also carries `allowedBy`, `answer` and the call's `risk`, so the call keeps its place against `max_tool_calls`; `responseSchema` requires `content` with `accept` (it may be `{}`) and forbids it otherwise, and the taken schema has `additionalProperties: false`; a number is sent as the specification's TypeScript has it (`string | number | boolean | string[]`; the generated JSON schema says integer), a whole value as an integer. The first form's open request is held in this process: the call runs on its own thread, the question waits open-ended under a one-day guard, and the run's end (`RunKind.released`, called by the engine for every terminal run) answers it `cancel`; a daemon restart ends the server's process, and the call ends `lost` on the next stretch. The second form is held the same way, not re-sent from a stored state. The time a question waits is not counted against the call's limit (stdio: the deadline moves on; HTTP: the stream's timer pauses, also across a resumed stream). A first-form question on a stdio connection with no call or more than one call taking questions is declined and logged. In the second form a request for sampling, roots or anything but a form ends the call in words; a URL question is declined. Only the `agent` profile's loop gives the model an answerer: a recipe's questions with nobody there are declined. The card leaves out an optional field the person did not set ("Leave empty"). **Fixed on 2026-12-05 (`1eb63db`), found by CI:** pausing for a question set the timeout of the stream's socket from the asking thread while the reader read it, which could end that read as if the stream had closed (about 1 run in 12 under load) or hold it to the call's limit; the reader now takes the timeout off itself once the answer's head is read, and a pause only stops the request's timer.

---

### WP-160. The search tool

**Builds.**

- **Over the limit, a run is started** with no outside definitions and one tool of Tureen's, **proposed** name `find_tools`: the model gives words and gets back the names, descriptions and schemas of the best matches among the session's chosen outside tools. It then calls one by name, under the same policy as any outside call.
- **Only chosen tools are found:** one that is off, not accepted or not in the session's set is never returned, and a call to it is refused as today.
- **Matching** is by words over names and descriptions, without a model and without the network. **Proposed:** the knowledge search's own text ranking if it can be used on a small list; else a plain one.
- **At or under the limit** nothing changes: every chosen definition is sent.

**Reads.** [Open questions](../mcp-client.md#open-questions) (C17), the Claude API's and other clients' tool-search designs as background, not as a wire format.

**Touches.** `src/tools/` (a new tool, the tool set's wire list), `src/agent/loop.py`, `src/chat_run.py`, the panel's words. Tests: `tests/test_find_tools.py`.

**Out of scope.** A provider's own tool-search feature. Searching Tureen's own tools.

**Done when.** A run with more chosen tools than the limit starts; the scripted model finds a tool and calls it; a tool not chosen is not found; the definitions returned count toward the context estimate; under the limit the tool is not offered.

**To settle.** How a model is told to call a tool whose definition it was not sent, for each provider's tool-calling form: whether found definitions must be added to the next request's tool list. The package tries it against the scripted model and one free model the user allows. **Settled by the lead on 2026-12-05:** a found tool's definition is added to the run's offered list for every later request of that run, read back from the run's log; no provider-specific form. The trial with a real model is left to WP-163, with the user's go-ahead.

**As built (2026-12-05, `b5510ab`).** Over the limit the outside tools stay in the run's set, switched on but held back (`ToolSet`'s `held`): their definitions are not sent until found, and a chosen tool called by name before it is found runs under policy as any (a tool not chosen is refused as before). The knowledge search ranks by vectors and the only text search is FTS5 in the store, so the ranking is a plain BM25 in Python over the names (counted twice), title and description; a tool sharing no word with the query is never returned. At most 5 tools and 12 KiB of definitions a call, so the result is kept whole in the log, from which later stretches read the found names; a single definition over 12 KiB can never be returned. Found tools last for the run: a chat's next turn starts again with `find_tools`. The stretch's recorded `input.tools` names `find_tools`, not what was found since. In a chat the pool is the read-only tools alone.

---

### WP-161. Conformance for the client in CI

**Builds.** The pinned conformance suite's client scenarios, at both revisions, run in CI against Tureen's client: a small headless program in `tools/` that connects with `src/mcp/client.py` to the address the suite gives it and does what the scenario asks. A file of expected failures, each with its reason: features not built (OAuth, sampling, roots) and the suite's own assumptions.

**Reads.** [MC5](../decisions/mcp-sdk-or-own-code.md#mc5-knowing-our-own-code-is-right), [WP-141 as built](step-5.md#wp-141-the-conformance-suite-in-ci).

**Touches.** `tools/conformance/`, `tools/mcp_conformance.py`, `.github/workflows/validation.yml`.

**Done when.** The job is written, and each expected failure is listed with its reason. If Node is not on the build machine, the job is proved by its first run on GitHub after the lead pushes, as WP-141 was.

**To settle.** What the pinned version's client scenarios need of a client, read from the suite itself. If they need OAuth to start at all, the job runs what it can and the page says what it could not.

**As built (2026-12-05, `6a18222`).** The pin of WP-141 (0.2.0-alpha.12) has the client scenarios; they are HTTP only, so the program uses `client_http`. The suite runs `<command> <URL>` with the scenario and revision in the environment. At 2025-11-25 the program gives the connection the revision as its remembered form, since the suite's hand-made first-form servers answer an unknown method, `server/discover` included, with `{}`; at 2026-07-28 it probes as a first connection does. Every OAuth scenario is an expected failure (Tureen stops at the 401), and so is `elicitation-sep1034-client-defaults` at 2025-11-25: the suite's server sends its question on the GET stream, which Tureen does not open. **Its first runs on GitHub** (`4b0c3a1`, 2026-12-05): 2025-11-25, 19 scenarios, 4 passed, 15 failed; 2026-07-28, 33 scenarios, 8 passed, 25 failed; "As expected." Found for WP-163: Tureen's probe fails a start when `server/discover` answers `{}` with no `supportedVersions`, where it might fall back to `initialize`; and the first form's GET stream is not opened.

---

### WP-162. Documentation

**Builds.** `documentation/mcp-client.md`: adding a server of each kind; what the trust levels mean; what "off until looked at" means; what a typed call skips; what a server's question is and when a model may answer it; that a stdio server runs as the user with no containment; the Flatpak's limit; the log. The pages that say outside servers are "not built yet" (`tool-calling.md`, `agents.md`, `recipes.md`) are corrected. The man page and completions gain nothing unless a command changed.

**Done when.** A test adds the page's example server (the scripted one) through the engine and reads the page's example call back.

**As built (2026-12-05, `4b0c3a1`).** The page's example is a fictional `example-server`, its tool `echo`; the test runs the scripted server in its place, and the page's call and output are read back exactly. The man page and the help of `tools list` and `tools call` changed after all: a typed call of an outside tool is not asked about, and `tools list` lists accepted outside tools that are on. Found: `mcp_client.max_tools` is not on any page, so the user cannot change it (the documentation says so); the model answers a server's question only in an `agent`-profile run with nobody there, never in `tureen run`; a removed server's log is not removed.

---

### WP-163. Closing step 6

**Builds.** One real server, tried once, with the user's go-ahead for which server and how it is started: nothing is installed without it. The trial is written down: the form it answered, its tools, a call, what its log held. The pages are brought up to what was built, and [Left open](#left-open) is closed or listed.

**Done when.** The trial is on this page; every **proposed** on this page is settled or listed.

**The trial (2026-12-05, with the user's go-ahead: a public HTTP server, and one run of one free OpenRouter model; `development/tools/trial_6.py`).** In a test daemon with temporary folders and keys in memory, through the calls the servers page makes, Microsoft Learn's public MCP server (`https://learn.microsoft.com/api/mcp`, no sign-in, nothing installed):

- **The form it answered:** `2025-06-18`, remembered after the probe (`protocolForm`, `protocolProbedAt`).
- **Its tools:** `servers/test` found three, all marked read-only: `microsoft_code_sample_search`, `microsoft_docs_fetch`, `microsoft_docs_search`. `servers/accept` by the test's job accepted the three; `tureen tools list` listed them as `learn__…` beside Tureen's own, with their titles.
- **A call:** `tureen tools call learn__microsoft_code_sample_search --args '{"query": "Python venv module"}'` ended 0 with the server's structured result (code samples with their links).
- **Its log** held one line, "connecting to …": a server over HTTP writes nothing of its own there, and the connection's events after the start are not logged.
- **`find_tools` with a real model** (`nvidia/nemotron-3.5-lightning:free`, cost 0): with `mcp_client.max_tools` at 1 and the three tools chosen, the run started and completed, but the model answered in text naming `find_tools` ("The best match is find_tools with query …") instead of calling it, so no tool was found or called. The tool was offered; whether a weak model takes up the search is the model's. Not tried again: one run was allowed.
- Nothing was left running.

**Settled at the close (2026-12-05).** Each **proposed** on this page, as built: decision 8's narrowing (only an agent run with nobody there; untrusted text; checked) as proposed (WP-159); the form kept 30 days and probed again when the entry changes (WP-152); the migration's columns and table (WP-150, with versions 24 and 25 after); the `servers/*` names (WP-150, with `test`, `accept`, `setTool`, `log`, WP-156); `mcp_client.idle_seconds` 600 and `mcp_client.max_tools` 40 (WP-150; `max_tools` is on no page, row 12); the ending's waits 5 and 5 seconds (WP-151); a server does not keep the daemon up (WP-151); the probe's 5 seconds (WP-152); "allow for this run" offered for an outside tool (WP-155); Test not required before a save (WP-156); "nobody there" by WP-108's rule (WP-159); the name `find_tools` (WP-160); the ranking a plain BM25, not the knowledge search's, which ranks by vectors (WP-160). Row 10 of Left open is closed by this list; the switch's default (row 9) stays the user's.

---

## Left open

**Gone through on 2026-12-13, for [WP-239](step-9.md#wp-239-closing-step-9).** The last column says where each row stands as step 9 closes: closed, kept (it stands as written, to be taken up when wanted or when the user says) or later.

| | What | Where it goes | At step 9's close |
| --- | --- | --- | --- |
| 1 | OAuth for hosted servers. Until then the Flatpak, which has HTTP only, reaches only servers that take a token in a header. | Later ([MC7](../decisions/mcp-sdk-or-own-code.md#mc7-oauth)); it is what would reopen the SDK for the client. | **Later.** |
| 2 | Resources and prompts from a server; sampling; roots; a server's request to open a web address. | Later, as [the client's page](../mcp-client.md#what-servers-may-ask-of-tureen) has them. **Decided on 2026-12-11:** roots, by a switch for each server, off to begin with ([WP-232](step-9.md#wp-232-mcp-roots)); the rest stays later. **Roots built on 2026-12-12** (`375aa4c`, schema 33). | **Closed**, roots; later, the rest. |
| 3 | stdio servers in the Flatpak, and containing a stdio server natively. | Step 7's containment (CF4). **Decided on 2026-12-05:** natively, a switch for each server, off to begin with ([WP-188](step-7.md#wp-188-a-stdio-mcp-server-contained)). In the Flatpak: still later. | **Closed natively**; later in the Flatpak. |
| 4 | A server that costs money: no column says so, so no outside call is `paid`. | When one is wanted. | **Kept.** |
| 5 | Settings export and import as a whole; only the server list is done here. | Not placed in a step. **Placed on 2026-12-11:** [WP-227](step-9.md#wp-227-the-settings-file-and-its-export) to [WP-229](step-9.md#wp-229-export-and-import-in-the-window-and-the-command). **Built on 2026-12-12** (`7bc4564`, `dad7d5d`, `5856e92`). **Closed.** | **Closed.** |
| 6 | A2A and ACP agents as further tool sources under the same trust rules. | Later. | **Later.** |
| 7 | A server's own child that outlives it is left to end by itself (decision 4). | With step 7's containment, which can end a whole sandbox. **Noted on 2026-12-05:** closed for a server run contained ([WP-188](step-7.md#wp-188-a-stdio-mcp-server-contained)); it stands for the rest. | **Kept.** |
| 8 | Whether a typed call should ask for an outside `write` tool after all (decision 6). | The user's, if scripts prove it too open. | **Kept.** |
| 9 | The default of the switch for a model's answers (off), which was not asked on its own. | The user's. | **Kept.** |
| 10 | The names, times and shapes marked **proposed** on this page. | **Closed on 2026-12-05:** settled at WP-163. | **Closed.** |
| 11 | The first form's GET stream (a server's request not tied to a call is never received), and a probe answered `{}` with no `supportedVersions` failing the start instead of falling back to `initialize` (WP-161). | Later. **Placed on 2026-12-11:** the probe is [WP-221](step-9.md#wp-221-small-faults); the GET stream stays later. **The probe built on 2026-12-12** (`e893d9a`). | **Closed**, the probe; later, the GET stream. |
| 12 | `mcp_client.max_tools` on no page; a removed server's log left behind (WP-162); an HTTP server's log holds only the connecting line (WP-163); a weak model may not take up `find_tools` (WP-163). | Later. | **Later.** |

## Related

- [Development plan](README.md), [step 2](step-2.md), [step 3](step-3.md), [step 4](step-4.md), [step 5](step-5.md), [agent brief](agent-brief.md), [lead prompt](lead-prompt.md), [source map](source-map.md).

- [Step 7](step-7.md), the OS tools, cut on 2026-12-05.
- [MCP client](../mcp-client.md), [MCP server](../mcp-server.md), [engine protocol](../engine-protocol.md), [command line](../tureen-cli.md).
- [MCP: SDK or own code](../decisions/mcp-sdk-or-own-code.md), [process model](../decisions/process-model.md), [containment and the Flatpak](../decisions/containment-and-flatpak.md), [settings storage](../decisions/settings-storage.md), [storage schema](../storage-schema.md), [settings inventory](../settings-inventory.md).
