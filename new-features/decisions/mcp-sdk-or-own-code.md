# Decision: MCP, the official SDK or our own code

Opened on 2026-11-27. **Open.** Listed as A6 and A9 in [Open questions](../open-questions-before-development.md), with C16, D4 and E3. The four options and the provisional answer are in [the overview](../architecture.md#mcp-sdk-or-own-json-rpc); this page is where the decision is worked through. The other pages are listed in [Decisions](README.md).

**One project.** The answer applies to the [MCP client](../mcp-client.md) and the [MCP server](../mcp-server.md), sets the dependencies of `tureen mcp`, and decides whether asyncio and pydantic come into the app.

## The question

Does Tureen speak MCP through the official Python SDK, through its own code, or through its own transports built on the SDK's message types? And, following from it: does Tureen take on pydantic, and does Python 3.11 stay the minimum?

## What rests on it

| Plan | What changes |
| --- | --- |
| [MCP client](../mcp-client.md#architecture) | All of it: transports, probing, sessions, and whether OAuth is within reach. |
| [MCP server](../mcp-server.md#protocol) | All of it: both protocol forms, stdio and HTTP. |
| [Command line](../tureen-cli.md) | What `tureen mcp` must import before it can answer. |
| Packaging | New Python packages in the Flatpak manifest and in native packages. |
| [Engine protocol](engine-interface-and-protocol.md#ep6-framing) | Answered from the engine's side on 2026-11-27: the engine protocol is JSON-RPC 2.0, one message per line, so one JSON-RPC module serves MCP and the engine. If the SDK's transports were used for MCP, the engine would still need its own. |

## Where it stands

The reading of the SDK (version 2.3) changed the decision. MCP now has two forms: revisions up to 2025-11-25 with an `initialize` handshake and a session, and revision 2026-07-28 with neither. A server must answer both and a client must try the new one and fall back. Four options: own code for both; the SDK for both; own transports on the SDK's `mcp-types` package; own server with the SDK's client. The provisional answer is **open, leaning to own transports, with `mcp-types` to be judged once its weight is known.** OAuth for remote servers, if wanted, would tip the client towards the SDK.

## The decision in parts

A first analysis, not yet discussed. See [what is new and what is not](README.md#what-a-page-holds).

### MC1. The client and the server need not have one answer

The overview lists "own server, SDK client" as one option of four. It may be better to treat the two as separate decisions that happen to share a wire layer, because they differ in nearly everything that matters here.

| | Server | Client |
| --- | --- | --- |
| Who is on the other end | A few well-known clients. | Any server anyone has written. |
| How much protocol | Tools only; five tools; both forms. | Tools; both forms with probing and fallback; list changes; later, the requests servers make of clients. |
| Authentication | A bearer token Tureen issues. | Header tokens first (C16); OAuth later, 1,500 to 1,900 lines in the SDK. |
| Start-up matters | Yes: a client starts `tureen mcp` and waits. | Less: connections open when first needed. |
| Process | Its own, for stdio. | Inside the engine. |
| Getting it wrong | A client can't use Tureen. | A server misbehaves and Tureen must cope. |

On this reading the server is the stronger case for own code and the client the stronger case for the SDK, which is what the [MCP client plan](../mcp-client.md#architecture) says. The cost of splitting is two implementations of one protocol. The overview counts that against the option; is it decisive?

### MC2. What a new compiled dependency costs here

The overview counts against `mcp-types` that it brings "pydantic, a compiled dependency, for types alone". Two facts from Tureen's own Flatpak manifest bear on that:

- The Flatpak already carries compiled wheels pinned for two architectures: `rpds_py` (needed by `jsonschema`), `lxml`, `regex`, `charset_normalizer` and `sqlite_vec`. A compiled package with a wheel per architecture is something the manifest already does five times.
- Those wheels are built for the runtime's Python (`cp314` in the file names), so each runtime update that changes Python means new wheels for all of them. pydantic's compiled core would be a sixth.

So pydantic is not a new kind of burden for the Flatpak. The open cost is elsewhere:

| Where | Question |
| --- | --- |
| A native install on Ubuntu 26.04 | Which pydantic does the distribution package, and is it the major version `mcp-types` needs? Is `mcp` or `mcp-types` packaged at all? If not, how does a Meson install get it? To look up. |
| Python 3.11 as the minimum (A9) | What do `mcp-types`, pydantic and ACP's library need? OpenHands' engine needs 3.12; the SDK's minimum was not recorded. To look up. |
| Import time | pydantic builds its models at import. How much does that add to `tureen mcp` starting, on the slowest machine Tureen supports? This is D4. |
| The full SDK | About 17 required packages, with its own HTTP client and server beside libsoup. That is a different order of cost from `mcp-types`, whatever D4 says. |

How Tureen's other Python dependencies reach a native install is worth knowing before adding one: `src/meson.build` checks for some and warns when they are missing.

### MC3. Two HTTP stacks

Under the full SDK, MCP's HTTP goes through the SDK's client and, for the server, Starlette and uvicorn, while everything else in Tureen goes through libsoup in `providers/transport.py`. Beyond size, two stacks means two answers to proxies, TLS certificates and timeouts, and two ways to cancel. For a user behind a proxy, model hosts would work and MCP servers would not, or the reverse. Own transports keep one.

### MC4. The bridge to asyncio

If any asyncio library is used (the SDK, or ACP's), the overview has chosen the bridge: one private event loop on a background thread per connection, called from the blocking side with a time limit, as OpenHands does. What it leaves to work out:

- Cancelling: a `Gio.Cancellable` on Tureen's side must become a task cancellation on the loop's side, and promptly.
- Shutdown: loops and their child processes end at `AppContext.shutdown()`.
- One thread per connection, or one loop for all connections?

None of this is needed for own transports, or for `mcp-types` alone, which is only data.

### MC5. Knowing our own code is right

The cost of own code is not only the 1,500 to 3,000 lines the overview estimates. It is knowing that they agree with the protocol, in two forms, as it changes. Ways to know:

| Way | For | Against |
| --- | --- | --- |
| A scripted peer in the unit tests | In both plans already. No dependency. | Proves agreement with Tureen's reading of the protocol, not with the protocol. |
| The MCP inspector, by hand | In the server plan already. | Not automatic. |
| The official SDK as a test-only peer | Tureen's client is tested against the SDK's server and its server against the SDK's client. Agreement with the reference, with nothing shipped. | The tests run inside the Flatpak build, so the SDK and its packages must be available there for testing even though the app does not ship them. |
| A conformance suite, if the protocol's maintainers publish one | The best, if it exists. | Not looked for. |

The third row is a fifth option of a kind: own code at run time, the SDK as the judge. It is not in the overview.

### MC6. How much the protocol moves

The estimate of the hand-written route depends on how often it must be redone. What the plans record is that the protocol "has just changed shape once and may again". Worth finding out before choosing: how many revisions there have been, how long clients kept sending an older one, and whether the 2026-07-28 form is expected to settle. E3 (which form the clients people use send today) is the first part of that.

### MC7. OAuth

C16 leans to header tokens first. If OAuth is wanted later, for remote servers, it is the largest single reason to use the SDK for the client: about eight steps and 1,500 to 1,900 lines there. The decision could be staged: own client now, and when OAuth is wanted, either write it or move the client to the SDK then. That is only honest if moving is cheap, which means keeping the client behind an interface narrow enough to swap.

## Evidence

| Have | From |
| --- | --- |
| The SDK read at version 2.3: two forms, asyncio only, its dependencies, the separate `mcp-types` package. | [Reference projects](../references.md#mcp) |
| Newelle uses the SDK from a GTK app with a new loop, session and process per call. OpenHands uses one loop thread per connection. | [MCP client](../mcp-client.md#what-others-do) |
| The Flatpak already ships five compiled Python packages for two architectures. | `io.github.jackrabbithanna.Tureen.json` |

| Missing | Id |
| --- | --- |
| The weight of `mcp-types` and pydantic: import time, size in the Flatpak. | D4 |
| Which protocol form the clients people use send today. | E3 |
| What Ubuntu 26.04 packages of pydantic and of the MCP packages. | None yet; part of A9 |
| The minimum Python of `mcp-types`, pydantic and ACP's library. | None yet; part of A9 |
| Whether a conformance suite exists. | None yet |

## What would settle it

1. D4, with the acceptable figure agreed before measuring: how much start-up time for `tureen mcp` is too much.
2. The packaging facts in MC2 for a native install. If pydantic at the needed version is in Ubuntu 26.04 and `mcp-types` is not, that alone shapes the answer.
3. Whether OAuth is wanted within the first year of the client. If yes, the client leans to the SDK from the start.
4. Whether MC1 is accepted: two decisions, not one.

## Steps to a decision

1. Decide MC1.
2. Look up the packaging and Python-version facts (MC2) and E3.
3. Run D4.
4. Decide how own code would be tested (MC5); if the SDK as a test-only peer is practical in the Flatpak build, the hand-written route is much safer.
5. Close A6 and A9 together, and revise both MCP plans.

## Related

- [Engine interface and protocol](engine-interface-and-protocol.md): decided. One JSON-RPC module; AG-UI's events are checked against its schema with `jsonschema`, which Tureen already has, so the engine protocol does not bring pydantic. ACP's library would, if it is ever used.
- [Containment and the Flatpak](containment-and-flatpak.md): stdio servers can't be started from the Flatpak as shipped.
- [Settings storage](settings-storage.md): the server list.
