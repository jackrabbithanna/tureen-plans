# MCP client

Design written on 2026-11-25. Nothing is built yet. The shared parts (tools, policy, runs, the runtime) are described in [New features: shared architecture](architecture.md).

**One project.** This plan is one of seven that share an engine. A decision made here can change the other six, and a decision made in them can change this one. Read and revise it together with [the shared architecture](architecture.md), which lists [which decision touches which plan](architecture.md#how-the-decisions-connect).

## Summary

Tureen connects to outside MCP servers (a filesystem server, a web search server, an issue tracker) and offers their tools to its models. A model in a Conductor or Agent run can then call them like any built-in tool, with the same approval cards, limits and timeline.

The client is a **tool source**. Each tool of each connected server becomes one entry in the shared registry. Nothing else in the engine knows that a tool came from outside.

Today Tureen starts no other programs and has no tool execution at all; `documentation/tool-calling.md` says that it "never executes functions or connects to MCP servers". This plan and the [OS agent](os-agent-computer-tools-use.md) change that together.

## Concepts

| Term | Meaning |
| --- | --- |
| Server | One configured MCP server: a command to start, or a URL. |
| Connection | A running session with a server, after `initialize`. |
| Outside tool | A server's tool as it appears in the registry, named `server__tool`. |
| Trust level | How much a server's tools may do without asking: **Ask every call**, **Ask for writes**, **Never ask**. |

## Server configuration

| Field | Notes |
| --- | --- |
| Name | Short, unique; becomes the prefix of its tools. |
| Transport | **stdio** (command, arguments, working folder, environment) or **HTTP** (URL, headers). |
| Secrets | Environment values and headers marked secret are kept in libsecret through `CredentialStore`, not in the settings store. |
| Enabled | Off keeps the entry without connecting. |
| Trust level | Default **Ask every call**. Decided on 2026-11-27: for an outside tool the trust level decides whether to ask, in place of the approval setting for its risk class ([the order of the check](decisions/settings-storage.md#the-order-of-the-check)). Limits, allowed models and remembered rules apply as to any tool. |
| Tools | Per tool: on or off, and a trust level that overrides the server's. |
| Network | **Added in step 9** ([WP-224](development/step-9.md#wp-224-a-contained-servers-network-switch), `14564c9`): for a stdio server run in a sandbox, whether that sandbox has the network; on to begin with, shown only while the server is contained and never in the Flatpak. `mcp_servers.contained_network`, `containedNetwork`. |
| Tell This Server the Agent's Folders | **Added in step 9** ([WP-232](development/step-9.md#wp-232-mcp-roots), `375aa4c`): roots, off to begin with, for any transport; a change takes effect at the server's next connection. `mcp_servers.roots`, `roots`. |

Servers are added in a Preferences page, or imported from the `mcpServers` JSON that other programs use. The list is kept in the [settings store](architecture.md#settings-storage). **Step 9 (noted on 2026-12-13):** the `mcpServers` form carries nothing of a server's sandbox, its network switch or roots, and stays so by the user's decision of 2026-12-12: a server imported that way has the network on and roots off. Tureen's own settings file ([WP-227](development/step-9.md#wp-227-the-settings-file-and-its-export)) carries every field of a server, `containedNetwork` and `roots` included; a server it brings waits for confirmation in the window, a new one arrives off, and a changed one is switched off by the change ([WP-228](development/step-9.md#wp-228-import-what-is-applied-and-what-waits)).

## Architecture

```
 Tool registry ◄── tools/mcp.py (one Tool per outside tool)
                        │ call
                 src/mcp/client.py     connections, tools/list cache, calls, cancel
                        │
                 src/mcp/jsonrpc.py    shared with the MCP server
                 ┌──────┴───────┐
            stdio transport   HTTP transport
            Gio.Subprocess    providers/transport.py (libsoup)
```

- **stdio.** The server is started with `Gio.Subprocess`. Messages are one JSON object per line in UTF-8. A reader thread turns its stdout lines into messages; stderr goes to a log the user can open. The process ends when its connection closes (close its stdin, wait, terminate, then kill, as the SDK does), and all of them end at `AppContext.shutdown()`.

  **Changed on 2026-12-04:** the server is started through `reaper.spawn`, the one place the daemon starts a process, not `Gio.Subprocess`. The ending was decided that day: close its input, wait, then SIGTERM and SIGKILL to the one PID the daemon started and still holds, never a group ([WP-151](development/step-6.md#wp-151-a-connection-over-stdio)). Its `PATH` is the daemon's own, and a command not found names the `PATH` searched.
- **Two protocol forms.** The client first tries the 2026-07-28 form (`server/discover`) and falls back to the `initialize` handshake of earlier revisions, as the official SDK's client does. Claude Code and goose do the same. Over stdio, an old server may ignore the probe rather than refuse it. The client then waits out the probe's timeout before it falls back, so the probe's timeout is kept short, and the form a server answered is remembered for as long as its process runs, as the specification suggests (Claude Code keeps it for 7 days). **Decided on 2026-11-27** (C57): it is remembered longer than that, with the server's entry and across daemon starts, and the client probes again after a set time or when the server's command, address or reported version changes. The length of the set time is not chosen. Most servers today would otherwise cost a probe at every start. How many servers answer only `initialize` is not known. Clients have been slow to move ([E3](mcp-server.md#which-form-clients-send-e3)), and servers built on the 1.x SDKs know nothing else. See [MCP server: Protocol](mcp-server.md#protocol) for the differences. **Step 9 (noted on 2026-12-13):** a `server/discover` answered with no list of `supportedVersions` (a probe answered `{}`) no longer fails the start: `initialize` is sent and the first form remembered ([WP-221](development/step-9.md#wp-221-small-faults), `e893d9a`).
- **HTTP.** Streamable HTTP through the existing `Transport`, which already streams lines and cancels with a `Gio.Cancellable`.

  **Changed on 2026-12-04 ([WP-153](development/step-6.md#wp-153-http)):** the standard library's `http.client` in `src/mcp/client_http.py`, not libsoup, so the client stays headless and without GLib; no proxy for now. A call is cancelled by the client's own stop event. The remembered form is kept 30 days ([WP-152](development/step-6.md#wp-152-both-forms-and-the-tool-list)).
- **Lifetime.** A connection is opened the first time a run needs one of its tools and closed after a time idle. It is kept between calls: Newelle opens a new session, and for stdio a new server process, for every call, which is slow and breaks servers that keep state. Connections belong to one process: a command and the window each open their own.

  **Corrected on 2026-12-04:** connections belong to the daemon (C18), not to each command and window, and all end when the daemon stops. The idle time is **proposed** at 10 minutes ([WP-154](development/step-6.md#wp-154-outside-tools-in-the-registry)).
- **Tool list.** `tools/list` is read once per connection, page by page, and cached; the cache is also kept on disk so the tool-set panel can show a server's tools before it is started. A list-change notice from the server refreshes it.
- **Names.** MCP allows tool names of up to 128 characters including `.`; providers limit function names to letters, digits, `_` and `-`, up to 64. `server__tool` is rewritten, cut and made unique to fit, and the registry keeps the real name for the call. The server prefix is not optional: Newelle keys tools by bare name, and two servers with a `search` tool collide.
- **Results.** An MCP result maps onto `ToolResult`: `content` as it is, `structuredContent` to `structured`, `isError` to `error`. Text becomes a `text#n` artifact and images `image#n`, so later steps can refer to them by handle.

**Decided on 2026-11-27: this is written by hand, and the official SDK is not used.** The options are in [the shared architecture](architecture.md#mcp-sdk-or-own-json-rpc) and the decision in [Decisions: MCP, the official SDK or our own code](decisions/mcp-sdk-or-own-code.md). The client was the stronger case for the SDK: it meets every server's behaviour, and remote servers increasingly expect OAuth. D4 measured what the SDK costs ([D4 results](experiments/d4/results.md)): 28 packages, 22 of them new to Tureen and three compiled, 37 MB in the Flatpak, 1.1 to 1.35 s to import on the slowest machine, 70 MB of memory, and a second HTTP stack and an asyncio bridge besides. What own code asks of this plan: the client reads tolerantly, since it meets any server, and writes strictly; what it writes is parsed with the SDK's type package, `mcp-types`, in the tests; and it sits behind an interface narrow enough that OAuth could later be written, or the client moved to the SDK, without touching the tools above it.

**Noted on 2026-12-04:** the judge in the tests is the specification's own JSON Schemas with `jsonschema`, as [step 5 decided](development/step-5.md#decided-on-2026-12-04), not `mcp-types`. The HTTP library is settled in [WP-153](development/step-6.md#wp-153-http).

## Trust

**Decided on 2026-12-04** ([step 6](development/step-6.md#decided-on-2026-12-04)): a tool the server marks read-only is of class `network`; every other is `write`, so a chat refuses it. A tool the user has not seen, or whose description, schema or hints changed, is off until looked at; a fingerprint of what was accepted is kept. A call typed by hand with `tureen tools call` is not asked about, whatever the trust level.

An outside server is someone else's program, and its output is someone else's text.

- **Tool descriptions and results are untrusted input.** A result can contain instructions aimed at the model. The timeline marks outside results as such, and a result is never able to change a run's allowed models, tool set or approval rules.
- **Risk class.** MCP tools can carry hints (`readOnlyHint`, `destructiveHint`). A tool with no hints is read as the protocol says: not read-only, and destructive. They are hints from the server itself, so they can only make Tureen ask more, never less. Every outside call is at least `network`; a server with **Ask for writes** is asked about any tool not marked read-only.
- **New and changed tools.** A tool that appears after the user reviewed the server, or whose description changed, is off until the user turns it on.
- **Secrets.** A stdio server gets a short fixed list of variables (`HOME`, `PATH`, `SHELL`, `TERM`, `USER`, `LOGNAME`, the SDK's list) and those the user gave it, not Tureen's whole environment, so it never sees provider keys.
- **Every outside call is under policy.** Newelle gates its command and file tools and lets MCP tools run unasked. Here an outside tool is asked about like any other, by its trust level.

### What others do

From Codex and goose ([Reference projects](references.md)); each is a candidate for this plan.

| Practice | From | Note |
| --- | --- | --- |
| Approval per tool as one of: decide from the tool's hints, always ask, ask for writes, never ask. A tool with no hints is asked about. | Codex | The trust levels here, with one more step. |
| Lists of tools to enable or disable per server, and a server marked *required*, whose failure to start fails the run. | Codex, goose | *Required* matters for recipes and scripts. |
| Separate time limits for starting a server and for one call (goose: 300 seconds a call). | both | Decided on 2026-11-27: 60 seconds to start, a server's own value winning; shown as a long task with cancel; a timeout says so and offers to try again with longer. |
| A deny-list of environment variables a server may not be given: `PATH`, `LD_PRELOAD`, `PYTHONPATH`, `NODE_OPTIONS` and others. | goose | Stops a server entry from changing what program runs. |
| Before starting an `npx` or `uvx` package, look it up in a public database of malicious packages and refuse a match. | goose | Sends the package name to an outside service; a setting. |
| Repairing tool names a model gets slightly wrong (`server.tool` for `server__tool`). | goose | Cheap, and helps weak models. |
| A "test" button that connects and lists the tools before the server is saved. | OpenHands | |
| Using an asyncio MCP library from blocking code: one private event loop on a background thread per connection, called into with a time limit (30 seconds to list tools, 300 for a call). | OpenHands | Not needed: the SDK is not used ([decided on 2026-11-27](architecture.md#mcp-sdk-or-own-json-rpc)). The bridge to copy if the client is ever moved to it. |
| "Always allow" for an outside tool is saved against that server and tool in settings. | Codex | |

## What servers may ask of Tureen

**Decided on 2026-12-04:** elicitation is answered in step 6 ([WP-159](development/step-6.md#wp-159-a-servers-questions)): by the user on a card or the terminal, or, in an agent run with nobody there, by the agent's model. The switch for the model's answer, one for each server and off to begin with, is **proposed**. Form questions only. The table's other rows stay later. **Step 9 (noted on 2026-12-13):** the Roots row was built in step 9; sampling, resources and prompts stay later.

In the older protocol form a server can send requests back to the client; in the 2026-07-28 form it instead answers a call with "input required" and the client calls again. None are answered in version 1: the client declares no such capabilities, and refuses such a request with the standard error. **Step 9 (noted on 2026-12-13):** the client declares `{'elicitation': {'form': {}}}` since step 6 and, for a server whose roots switch is on, `{'roots': {'listChanged': False}}` as well (`client.ROOTS_CAPABILITY`, in `initialize` and in the second form's client capabilities). `roots/list` asked during a New Agent's call is answered with that run's folders, each `{uri: file://…, name}` by its real path, a folder inside one already told left out; tied to no call, to several, or to a run with no folder, the answer is an empty list. With the switch off the request is refused as before. `notifications/roots/list_changed` is never sent ([WP-232](development/step-9.md#wp-232-mcp-roots)).

| Feature | What it is | Plan |
| --- | --- | --- |
| Sampling | the server asks Tureen to run a model | Later, as a `generate_text` call under policy, off by default |
| Elicitation | the server asks the user a question | Later, as a card in the timeline |
| Roots | the server asks which folders it may use | Later, from the [OS agent](os-agent-computer-tools-use.md)'s folders **Decided on 2026-12-11:** a switch for each server, off to begin with; a request during a New Agent's call is answered with that run's folders, any other with an empty list ([WP-232](development/step-9.md#wp-232-mcp-roots)). **Built on 2026-12-12 (WP-232, `375aa4c`):** see [step 9](development/step-9.md#wp-232-mcp-roots). |
| Resources, prompts | things to read, and prompt templates | Later: attach a resource to a chat; offer prompts in the composer |

## Where the tools appear

- **Conductor and Agent runs:** the tab's tool-set panel lists each connected server, with switches per server and per tool. A server with eighty tools costs context on every turn, so a run starts with none selected.
- **The command line:** `tureen tools list` and `tureen tools call server__tool`.
- **Chat tabs:** open. Today the tools panel in a chat is a manual playground (`widgets/tool_view.py`): the user writes definitions and types results. A second mode could run chosen tools for real. See [the shared open questions](architecture.md#open-questions).

  **Decided on 2026-12-04:** a chat may use an outside tool the server marks read-only; the rest are listed and cannot be turned on ([WP-158](development/step-6.md#wp-158-outside-tools-in-runs)).

## Flatpak

Decided on 2026-11-27 ([CF4](decisions/containment-and-flatpak.md#the-details)): **the Flatpak offers HTTP MCP servers only, for now.** A stdio server could only be started on the host, and the Flatpak never runs a host program outside the host's bubblewrap, because the daemon can't tell such a process from a window ([C38](decisions/process-model.md#what-d14-found)). Stdio servers come to the Flatpak when a sandbox profile for them exists. A native install has both kinds, with stdio servers not contained at first. Preferences in the Flatpak says why the stdio choice is missing; an imported list keeps its stdio entries, switched off. What follows was written before the decision.

Most stdio servers are started with `npx`, `uvx` or `docker`, none of which exist in the sandbox. HTTP servers work unchanged. The options for stdio are those in [OS agent: Flatpak options](os-agent-computer-tools-use.md#flatpak-options); in short, the server would be started on the host with `flatpak-spawn --host`, which needs a permission the manifest doesn't have. The Flatpak's inner sandbox ([D3](experiments/d3/results.md)) is no help here: it has none of those programs either. Newelle does exactly this, passing each variable across with `--env=` because the host process does not inherit the sandbox's environment. With host access, a stdio server could also be started in the host's bubblewrap ([D8](experiments/d8/results.md)), but it would need a profile of its own, with the network on and its package manager's folders; see [CF4](decisions/containment-and-flatpak.md#cf4-outside-mcp-servers).

**Decided on 2026-12-05:** natively, each stdio server gains a switch, "run contained", off to begin with ([WP-188](development/step-7.md#wp-188-a-stdio-mcp-server-contained)). stdio servers in the Flatpak stay later. **Step 9 (noted on 2026-12-13):** a contained server has a **Network** switch, on to begin with ([WP-224](development/step-9.md#wp-224-a-contained-servers-network-switch), schema version 32). Off, its sandbox has no network (`--unshare-net`). A change ends the server's open connection, so the next call starts it as the switch then says.

## Phases

1. **Core:** `src/mcp/client.py`, both transports, `tools/mcp.py`, name mapping, result mapping. Tested against a scripted stdio server and the HTTP fixture in `tests/test_transport.py`. The HTTP transport is also tested in CI with the protocol's [conformance suite](decisions/mcp-sdk-or-own-code.md#mc5-knowing-our-own-code-is-right), which runs the client against its own test server at both revisions (C56, decided on 2026-11-27).
2. **Settings and Preferences:** the server list, secrets, import from JSON, connection status, the tool list with switches and trust levels.
3. **In runs:** the tool-set panel, outside results in the timeline, approval cards showing the server and tool.
4. **Later:** resources, prompts, sampling, elicitation, roots, OAuth. **Step 9 (noted on 2026-12-13):** elicitation was built in step 6 and roots in step 9. Still later: resources, prompts, sampling, OAuth; roots announced as they change, and roots for a contained server from its own folders ([left open](development/step-9.md#left-open), row 6).

Phase 1 needs steps 1 and 2 of the [build order](architecture.md#build-order).

**Cut on 2026-12-04:** phases 1 to 3 are [step 6's packages](development/step-6.md), WP-150 to WP-163, with elicitation from phase 4.

**Step 9 (2026-12-12)** added to the client: the network switch of a contained server ([WP-224](development/step-9.md#wp-224-a-contained-servers-network-switch)), roots by a switch for each server ([WP-232](development/step-9.md#wp-232-mcp-roots)), the probe answered `{}` ([WP-221](development/step-9.md#wp-221-small-faults)), and a server's entry in Tureen's settings file ([WP-227](development/step-9.md#wp-227-the-settings-file-and-its-export), [WP-228](development/step-9.md#wp-228-import-what-is-applied-and-what-waits)).

## Open questions

Decided on 2026-11-27, when every open question was gone through:

- **OAuth (C16):** header tokens first; OAuth in a later phase. With the Flatpak limited to HTTP servers, hosted servers that need sign-in wait for that phase.
- **Many tools (C17):** every chosen definition is sent up to a limit; beyond it the model gets a search tool. The limit is not set.

  **Decided on 2026-12-04:** the limit is a setting, **proposed** at 40 outside definitions a run ([WP-158](development/step-6.md#wp-158-outside-tools-in-runs)); the search tool is a late package of step 6 ([WP-160](development/step-6.md#wp-160-the-search-tool)).
- **Practices taken (C19):** the environment deny-list, tool name repair, required servers. Not taken: the package malware check.
- **Tools in chat (B3):** a chat may run `read` and `network` class tools for real.

The questions as they stood:

- **SDK or own code.** Decided on 2026-11-27: own code, for the client as for the server ([Decisions: MCP](decisions/mcp-sdk-or-own-code.md#the-decision)). Wanting OAuth soon is what would reopen it for the client alone.
- **How long the answered form is remembered.** Answered on 2026-11-27 (C57): with the server's entry, across daemon starts. Left: the length of time before probing again.

  **Proposed on 2026-12-04:** 30 days, and at once when the entry changes or the remembered form fails ([WP-152](development/step-6.md#wp-152-both-forms-and-the-tool-list)).
- **OAuth.** Version 1 covers servers that take a token in a header. Is that enough to be useful with remote servers? The full flow is some eight steps (discovering the resource and its authorization server, registering a client, PKCE, token exchange, refresh) and 1,500 to 1,900 lines in the SDK; Newelle has it, with a local callback port and tokens in a file.
- **Tool selection.** With many servers, should a run choose tools by search instead of sending every definition? Newelle does: outside tools are listed by name and one line, and the model calls `tool_search` for a schema before it may call the tool.
- **Shared connections.** Answered by the [process model](decisions/process-model.md): the daemon owns every connection to an MCP server, so a stdio server is started once and used by the window and by commands alike. Still open inside that: when an idle server is stopped, and that all of them stop when the daemon exits.
- **Real tool execution in chat tabs.** See [Decisions: Sections, names and where tools run](decisions/sections-names-and-tools.md#ui4-tools-in-chat-tabs-b3).
