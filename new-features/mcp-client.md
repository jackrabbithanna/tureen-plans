# MCP client

Design written on 2026-11-25. Nothing is built yet. The shared parts (tools, policy, runs, the runtime) are described in [New features: shared architecture](architecture.md).

**One project.** This plan is one of six that share an engine. A decision made here can change the other five, and a decision made in them can change this one. Read and revise it together with [the shared architecture](architecture.md), which lists [which decision touches which plan](architecture.md#how-the-decisions-connect).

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
| Trust level | Default **Ask every call**. |
| Tools | Per tool: on or off, and a trust level that overrides the server's. |

Servers are added in a Preferences page, or imported from the `mcpServers` JSON that other programs use. The list is kept in the [settings store](architecture.md#settings-storage).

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

- **stdio.** The server is started with `Gio.Subprocess`. A reader thread turns its stdout lines into messages; stderr goes to a log the user can open. The process ends when its connection closes, and all of them end at `AppContext.shutdown()`.
- **HTTP.** Streamable HTTP through the existing `Transport`, which already streams lines and cancels with a `Gio.Cancellable`.
- **Lifetime.** A connection is opened the first time a run needs one of its tools and closed after a time idle. Connections belong to one process: a command and the window each open their own.
- **Tool list.** `tools/list` is read once per connection and cached. `notifications/tools/list_changed` refreshes it.
- **Names.** Providers limit function names to letters, digits, `_` and `-`, up to 64 characters. `server__tool` is cut and made unique to fit, and the registry keeps the real name for the call.
- **Results.** An MCP result maps onto `ToolResult`: `content` as it is, `structuredContent` to `structured`, `isError` to `error`. Text becomes a `text#n` artifact and images `image#n`, so later steps can refer to them by handle.

Whether this is written by hand or with the official SDK is weighed in [the shared architecture](architecture.md#mcp-sdk-or-own-json-rpc). The client is the stronger case for the SDK: it meets every server's behaviour, and remote servers increasingly expect OAuth.

## Trust

An outside server is someone else's program, and its output is someone else's text.

- **Tool descriptions and results are untrusted input.** A result can contain instructions aimed at the model. The timeline marks outside results as such, and a result is never able to change a run's allowed models, tool set or approval rules.
- **Risk class.** MCP tools can carry hints (`readOnlyHint`, `destructiveHint`). They are hints from the server itself, so they can only make Tureen ask more, never less. Every outside call is at least `network`; a server with **Ask for writes** is asked about any tool not marked read-only.
- **New and changed tools.** A tool that appears after the user reviewed the server, or whose description changed, is off until the user turns it on.
- **Secrets.** A stdio server gets only the environment the user gave it, not Tureen's own, so it never sees provider keys.

## What servers may ask of Tureen

MCP lets a server send requests back to the client. None are answered in version 1; the client declares no such capabilities.

| Feature | What it is | Plan |
| --- | --- | --- |
| Sampling | the server asks Tureen to run a model | Later, as a `generate_text` call under policy, off by default |
| Elicitation | the server asks the user a question | Later, as a card in the timeline |
| Roots | the server asks which folders it may use | Later, from the [OS agent](os-agent-computer-tools-use.md)'s folders |
| Resources, prompts | things to read, and prompt templates | Later: attach a resource to a chat; offer prompts in the composer |

## Where the tools appear

- **Conductor and Agent runs:** the tab's tool-set panel lists each connected server, with switches per server and per tool. A server with eighty tools costs context on every turn, so a run starts with none selected.
- **The command line:** `tureen tools list` and `tureen tools call server__tool`.
- **Chat tabs:** open. Today the tools panel in a chat is a manual playground (`widgets/tool_view.py`): the user writes definitions and types results. A second mode could run chosen tools for real. See [the shared open questions](architecture.md#open-questions).

## Flatpak

Most stdio servers are started with `npx`, `uvx` or `docker`, none of which exist in the sandbox. HTTP servers work unchanged. The options for stdio are those in [OS agent: Flatpak options](os-agent-computer-tools-use.md#flatpak-options); in short, the server would be started on the host with `flatpak-spawn --host`, which needs a permission the manifest doesn't have.

## Phases

1. **Core:** `src/mcp/client.py`, both transports, `tools/mcp.py`, name mapping, result mapping. Tested against a scripted stdio server and the HTTP fixture in `tests/test_transport.py`.
2. **Settings and Preferences:** the server list, secrets, import from JSON, connection status, the tool list with switches and trust levels.
3. **In runs:** the tool-set panel, outside results in the timeline, approval cards showing the server and tool.
4. **Later:** resources, prompts, sampling, elicitation, roots, OAuth.

Phase 1 needs steps 1 and 2 of the [build order](architecture.md#build-order).

## Open questions

- **SDK or own code** for the client in particular.
- **OAuth.** Version 1 covers servers that take a token in a header. Is that enough to be useful with remote servers?
- **Tool selection.** With many servers, should a run choose tools by search (one `find_tools` tool) instead of sending every definition?
- **Shared connections.** Should a stdio server be started once and shared between the window and commands? Only possible under process model B or C.
- **Real tool execution in chat tabs.**
