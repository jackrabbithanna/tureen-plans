# Decision: MCP, the official SDK or our own code

Opened on 2026-11-27. **Decided on 2026-11-27: Tureen's own code at run time, for the client and the server; `mcp-types` in the tests only.** Listed as A6 and A9 in [Open questions](../open-questions-before-development.md), with C16, C54 to C56, D4 and E3. D4 was measured on 2026-11-27 ([D4 results](../experiments/d4/results.md)). The options as they were weighed are in [the overview](../architecture.md#mcp-sdk-or-own-json-rpc); this page holds the decision, how it was reached, and what is still open inside it. The other pages are listed in [Decisions](README.md).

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

## The decision

**Decided on 2026-11-27: own code at run time, `mcp-types` in tests only.** This is the fifth option, the one [MC5](#mc5-knowing-our-own-code-is-right) raised and the overview did not list.

| | Decided on 2026-11-27 |
| --- | --- |
| **At run time** | Tureen's own code for all of MCP: framing, both transports, both protocol forms, probing and fallback, for the client and the server alike. It is built on the JSON-RPC module the [engine protocol](engine-interface-and-protocol.md#ep6-framing) already needs, with libsoup for HTTP, threads and `Gio.Cancellable`. |
| **The official SDK** | Not used. No asyncio comes into the app, and no second HTTP stack. |
| **`mcp-types`** | Not shipped and not imported by the app. It is used in the tests, as a judge: every message Tureen's code writes, in both protocol forms, is parsed with the reference types. |
| **Dependencies (A9)** | MCP brings no new runtime dependency. pydantic stays out of the app, and Python 3.11 stays the minimum. |

What follows from it, and how each open part now stands:

| Part | After the decision |
| --- | --- |
| MC1, one answer or two | **One.** The client and the server share the code and the answer. |
| MC2, the weight of pydantic | No user pays it. D4's figures are now the cost that was avoided: five packages, 10 MB, 30 MB of memory, and 0.44 to 0.6 s of import. |
| MC3, MC4 | Do not arise: one HTTP stack, no asyncio bridge. |
| MC5, knowing the code is right | The heart of the decision. Three judges: a scripted peer in the unit tests; `mcp-types` in the unit tests; the protocol's conformance suite in CI, over HTTP (C56, decided on 2026-11-27). |
| MC7, OAuth | Not in the first version. The client sits behind an interface narrow enough that OAuth could later be written, or the client moved to the SDK. |
| MC8, where messages are parsed | **Decided on 2026-11-27 (C54): the bridge relays and the daemon parses.** `tureen mcp` passes lines between stdio and the daemon's socket and knows nothing of the protocol; even `initialize` is answered by the daemon. The reason from D4, an import to pay once, is gone. The reason that stands is from the process model: the daemon owns the tool registry and the connections. |
| C55, how a native install gets `mcp-types` | Does not arise. It is a developer's and CI's package, not the app's. |

**Where the judge runs.** **Proposed**, not yet discussed: the tests that use `mcp_types` are skipped when it can't be imported, so the Flatpak build needs none of pydantic's wheels. They run on a developer's machine and in the native CI job (`ubuntu-26.04` in `.github/workflows/validation.yml`), where it is installed with pip. The same job would run the conformance suite. A release is not made from a commit on which that job has not passed.

**Why.** The reasons as they stood when the decision was made:

- **The earlier decisions point this way.** The engine protocol is JSON-RPC on a module of Tureen's own, checked against a published schema with no pydantic. The agent engine is Tureen's own. Threads, not asyncio, is a ground rule. MCP on the same module is the same kind of work.
- **The daemon does not linger.** D4's hope was that a long-lived daemon would pay `mcp-types`' import once. But the daemon exits when idle, so a typical `tureen mcp` start is also a daemon start, and a client would have waited for the import at the start of most sessions.
- **Strict writer, tolerant reader.** The client meets any server anyone has written. Strict models on the receive path would refuse servers that are slightly off and that other clients accept. Strictness belongs on what Tureen writes, and that is what the tests judge.
- **The hand-written route has real judges.** D4's stand-in left out a required field and `mcp_types` refused it at once. The conformance suite would have caught it too, and judges against the specification itself.

**What it costs.** An estimated 1,500 to 3,000 lines for tools only, in two protocol forms, kept current as the protocol moves. OAuth, if ever wanted, is 1,500 to 1,900 lines more, or a move to the SDK for the client.

**What would reopen it.** Accepted as written on 2026-11-27.

- OAuth for remote servers is wanted soon. Then the client alone leans to the SDK.
- The message handling proves much larger or more changeable than estimated. Then `mcp-types` is taken at run time. The transports are Tureen's either way, and D4 showed the cost is tolerable.

## The decision in parts

A first analysis, written before the decision and kept as the record of how it was reached. Each part's standing now is in the table above. See [what is new and what is not](README.md#what-a-page-holds).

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

**After D4.** For a dependency, "Start-up matters" was the row where the two differ most. If the server's messages are parsed in the daemon (MC8), both sides pay `mcp-types`' import once, in the same process, and that row no longer separates them. The split can still be decided on the other rows, but weight doesn't decide it.

### MC2. What a new compiled dependency costs here

The overview counts against `mcp-types` that it brings "pydantic, a compiled dependency, for types alone". D4 measured this on 2026-11-27 ([D4 results](../experiments/d4/results.md)). It used one machine: a Raspberry Pi 5 with an SD card, running Ubuntu 26.04.1, with the Flatpak on GNOME 51. The versions were `mcp-types` 2.3.0, pydantic 2.14.4 and pydantic-core 2.50.5.

- **Five packages, not one.** `mcp-types` needs pydantic and typing-extensions, and pydantic brings pydantic-core (compiled, Rust), annotated-types and typing-inspection. Tureen already ships typing-extensions at the same version (4.16.0), so five packages are new. None conflicts with `requirements.lock`.
- **The Flatpak's compiled wheels.** The Flatpak already carries five compiled packages pinned for two architectures: `rpds_py` (needed by `jsonschema`), `lxml`, `regex`, `charset_normalizer` and `sqlite_vec`. Four of them are built for the runtime's Python (`cp314` in the file names). `sqlite_vec` is not: it is a `py3-none` wheel, a library that SQLite loads. So a runtime update that changes Python means four new wheels today, and pydantic-core would make five. (This page first said all five.)
- **Wheels arrive with each release.** pydantic-core releases about every 8 days (48 releases in two years). In its last 12 releases, the cp314 wheels for aarch64 and x86_64 were up within minutes of the first file. The one exception was 2.50.3, which had no x86_64 wheel; 2.50.4 followed 11.5 hours later. Its first cp313 and cp314 wheels came out more than a year before the GNOME runtime moved to each Python: 3.13 with Freedesktop 25.08 (GNOME 50 has 3.13), and 3.14 with 26.08 and GNOME 51. The runtime has never had to wait for these wheels.

So pydantic is not a new kind of burden for the Flatpak. Its weight is elsewhere:

| Where | What D4 found |
| --- | --- |
| Size in the Flatpak | +10.2 MB installed (288 files), +14% on today's 71.2 MB `/app`. About 2.4 to 3.7 MB of download, estimated from compression rather than from a build. |
| A native install on Ubuntu 26.04 | Ubuntu packages pydantic 2.12.5, pydantic-core 2.41.5, annotated-types 0.7.0 and typing-inspection 0.4.2 (in universe), and typing-extensions 4.15.0. These exact versions, installed from PyPI, work with `mcp-types` 2.3.0 and with the SDK's development version: every adapter built, both protocol forms parsed and serialised, no warnings. Neither `mcp` nor `mcp-types` is packaged, so a Meson install would vendor `mcp-types` (pure Python, MIT, 0.36 MB) or need pip (C55). Two cautions. The deb also brings `python3-email-validator`. And the newest pydantic (2.14) needs typing-extensions 4.16, so a native install takes Ubuntu's whole set or none of it. |
| Python 3.11 as the minimum (A9) | Survives. `mcp-types` 2.3.0 and the pydantic packages need 3.10. The SDK's development version has dropped 3.10, so the next `mcp-types` will likely need 3.11. The SDK's own dependencies need 3.11 at most. ACP's library was not looked at. |
| Import time | **The real cost.** D4 compared two stand-in stdio servers: one with `json` and hand-written checks, one that parses and builds every message with `mcp_types`. The `mcp_types` one gives its first answer 0.44 s later natively (463 ms against 25 ms) and 0.6 s later in the Flatpak (738 ms against 145 ms). With the new files out of the page cache, it is about 0.9 s later in the Flatpak. Most of it is pydantic building the models at import time: the version-free models alone take 150 ms, and each protocol form takes 90 to 130 ms. Where this is paid is MC8. |
| Memory and work per message | +30 MB at peak (12 MB → 43 MB). A `tools/list` with 50 tools takes 0.7 to 1.0 ms instead of 0.5 ms, which doesn't matter beside a model's turn. |
| The full SDK | 28 packages, 22 of them new to Tureen and three compiled (pydantic-core, cryptography, cffi). +37 MB installed (+53%), 1.1 to 1.35 s to import, 70 MB of memory. As expected, a different order of cost from `mcp-types`, and it comes with its own HTTP client and server beside libsoup (MC3). |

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
| The protocol's conformance suite, `modelcontextprotocol/conformance` | It exists, from the protocol's maintainers, and tests servers and clients against the specification itself, at 2025-11-25 and at 2026-07-28. Any implementation may run it, not only the official SDKs (SEP-2484). It keeps up: a Standards Track change cannot become Final without a test scenario here (SEP-2484). The Python SDK runs it on every change and passes every scenario at both revisions. | It runs only over HTTP: a server is tested at a URL, and a client is given the URL of the suite's test server. It does not test `tureen mcp` over stdio. It needs Node and npm packages, so it runs on a developer's machine or in CI, not inside the Flatpak build. Still an alpha (0.2.0-alpha.12). |

The third row is a fifth option of a kind: own code at run time, the SDK as the judge. It was not in the overview. **It is the option chosen,** with `mcp-types` alone as the judge in the unit tests and the conformance suite beside it.

D4 produced a small instance of the risk. The experiment's hand-written stand-in server left `ttlMs` out of its 2026-07-28 `tools/list` result, although that form requires it. The hand-written checks passed the result, and `mcp_types` refused it at once. The fifth option also costs nothing at run time: with `mcp_types` only in the tests, no user pays its import. The caveat is the one in the third row: pydantic and `mcp-types` must be available where the tests run. Proposed with the decision: those tests are skipped where it is absent, so the Flatpak build does not need it.

**The conformance suite**, looked for and found on 2026-11-27 (cloned at `~/repos/conformance`; [Reference projects](../references.md#mcp)). It would have caught the `ttlMs` slip as well: its `caching` scenario checks that cacheable results carry `ttlMs` and `cacheScope`. Its `dns-rebinding` scenario checks that a local server validates `Host` or `Origin`, which the server plan requires. Of the four ways, it is the only one that judges against the specification itself and not against one implementation of it. Its limits decide how it fits:

- **The HTTP transport** of both plans can be tested by it directly: the daemon's HTTP listener as a server, and the client's HTTP transport against the suite's test server.
- **stdio** cannot. The protocol logic is the same behind either transport if the bridge only relays (MC8), so testing the daemon over HTTP covers most of what `tureen mcp` says. What is left for stdio is the bridge's framing, which the scripted peer covers.
- **Where it runs.** It needs Node and its npm packages, so it belongs in CI and on a developer's machine, not in `flatpak build`. That is also true of the inspector. Tureen's CI (`.github/workflows/validation.yml`) already has a native job on `ubuntu-26.04` beside the Flatpak job, and it could run the suite there. The unit tests stay the scripted peer, and optionally `mcp_types` as a judge.
- **Pinning.** The SDK pins one version of the suite and keeps a file of expected failures, and CI fails both on a new failure and on an expected one that has started passing. Tureen could do the same. Then a new protocol revision shows up as new failing scenarios when the pin is raised.

So the hand-written route has a real judge, at the cost of a Node step outside the Flatpak build. **Proposed: run the conformance suite against Tureen's server and client in CI, pinned, with an expected-failures file** (C56). **Decided on 2026-11-27: yes.**

### MC6. How much the protocol moves

The estimate of the hand-written route depends on how often it must be redone. What the plans record is that the protocol "has just changed shape once and may again". Worth finding out before choosing: how many revisions there have been, how long clients kept sending an older one, and whether the 2026-07-28 form is expected to settle. E3 (which form the clients people use send today) is the first part of that.

### MC7. OAuth

C16 leans to header tokens first. If OAuth is wanted later, for remote servers, it is the largest single reason to use the SDK for the client: about eight steps and 1,500 to 1,900 lines there. The decision could be staged: own client now, and when OAuth is wanted, either write it or move the client to the SDK then. That is only honest if moving is cheap, which means keeping the client behind an interface narrow enough to swap.

### MC8. Where messages are parsed

**Kept on 2026-12-04,** for [step 5](../development/step-5.md#decided-on-2026-12-04): the bridge relays and the daemon parses. The three seconds are met by shipping compiled files and a bridge that imports no GLib, measured in WP-130. **Proposed:** the bridge writes one line of its own first, so the daemon knows the connection is MCP; it still parses nothing.

Raised by D4. `tureen mcp` is a bridge from stdio to the daemon ([process model](process-model.md)), so the server's messages can be parsed and built in one of two places:

| | The bridge parses | The bridge relays, the daemon parses |
| --- | --- | --- |
| What a client waits for at each start | The bridge's import of `mcp_types` (0.44 s natively, 0.6 s in the Flatpak, D4), plus starting the daemon if it isn't running | A bridge with only `json` and a socket (25 ms natively, 145 ms in the Flatpak, from D4's stand-in), plus the daemon's start the first time (D5) |
| Who pays the import | Every `tureen mcp` start | The daemon, once per start |
| What the bridge must know | The protocol | Only lines and a socket. Even `initialize` is answered by the daemon. |
| Fits the process model | | Yes: the daemon already owns the tool registry and the client connections |

The client side is in the engine, which runs in the daemon, either way, so its import is paid once there. **Proposed: the bridge relays and the daemon parses** (C54), whether own code or `mcp-types` is chosen. With that design, D4's figure becomes part of the daemon's start (D5). It sits beside the 0.3 s (native) and 0.5 s (Flatpak) that importing Tureen's runtime already takes (`tureen.app_context`, also measured in D4), instead of being paid on every client connection. Not measured, since neither a bridge nor a daemon exists yet.

**Accepted on 2026-11-27,** after the decision for own code. No import is left to place, so the paragraph above no longer gives the reason; the bridge relays because the daemon owns the tools.

## Evidence

| Have | From |
| --- | --- |
| The SDK read at version 2.3: two forms, asyncio only, its dependencies, the separate `mcp-types` package. | [Reference projects](../references.md#mcp) |
| Newelle uses the SDK from a GTK app with a new loop, session and process per call. OpenHands uses one loop thread per connection. | [MCP client](../mcp-client.md#what-others-do) |
| The Flatpak already ships five compiled Python packages for two architectures, four of them tied to the runtime's Python. | `io.github.jackrabbithanna.Tureen.json`; [D4](../experiments/d4/results.md) |
| The weight of `mcp-types`, pydantic and the full SDK, on one machine (a Raspberry Pi 5 with an SD card): start-up, size, memory, work per message, and how pydantic-core's wheels keep up. | [D4 results](../experiments/d4/results.md) |
| Ubuntu 26.04 packages pydantic 2.12.5, and it works with `mcp-types`. It packages neither `mcp` nor `mcp-types`. | [D4 results](../experiments/d4/results.md#the-facts) |
| The minimum Python of `mcp-types` (3.10; 3.11 in the development version), of pydantic (3.10), and of the SDK's dependencies (3.11 at most). | [D4 results](../experiments/d4/results.md#maintenance-part-5) |
| The protocol's maintainers publish a conformance suite for servers and clients, at both revisions, over HTTP only. The Python SDK passes it. | [Reference projects](../references.md#mcp); MC5 |
| Which protocol form clients send today. Most send `initialize` at 2025-11-25 or earlier, and only Claude Code and goose try 2026-07-28 first. The shortest wait for a stdio server is 30 s. Looked up on 2026-11-27. | E3; [MCP server](../mcp-server.md#which-form-clients-send-e3) |

| Missing | Id |
| --- | --- |
| How long the daemon takes to start. No longer bears on this decision, since nothing of MCP's is imported that Tureen did not write. | D5 |
| Setting up the conformance suite in the native CI job: Node, the pinned version, the expected-failures file. Decided (C56); not yet done. | C56 |

## Still open

Nothing here reopens the decision. Answered on 2026-11-27 and no longer here: the bridge relays and the daemon parses (C54); the conformance suite runs in CI (C56); the outside-agent run (B6) speaks ACP with Tureen's own code on the same framing, not ACP's library, which needs asyncio and pydantic ([EP8](engine-interface-and-protocol.md#ep8-acps-two-roles)). Looked up the same day: most clients still send `initialize`, so that form is built and tested first (E3, [MCP server](../mcp-server.md#which-form-clients-send-e3)).

Answered on 2026-11-27, and no longer open: the `mcp_types` tests run where the package is installed and are skipped elsewhere; header tokens first, with OAuth in a later phase (C16); the conditions that would reopen the decision stand; the MCP client keeps the form a server answered for 7 days, and probes again at once when the server's entry changes.

**Noted on 2026-12-04:** this paragraph's 7 days for the remembered form is superseded. C57 keeps it across daemon starts, and [step 6](../development/step-6.md#wp-152-both-forms-and-the-tool-list) proposes 30 days. `mcp-types` is not used in the tests; the specification's schemas are. Step 6 keeps MC1 and leaves OAuth later, so item 1 below stays open.

1. When the OAuth phase falls in the order.

## Next steps

1. Go through the two proposals above.
2. Revise the estimates in the [MCP client](../mcp-client.md) and [MCP server](../mcp-server.md) plans when the work is laid out in detail.

## Related

- [D4 results](../experiments/d4/results.md): the measurements behind MC2 and MC8, with the script and the stand-in servers.

- [Engine interface and protocol](engine-interface-and-protocol.md): decided. One JSON-RPC module; AG-UI's events are checked against its schema with `jsonschema`, which Tureen already has, so the engine protocol does not bring pydantic. Neither does MCP, now. ACP's library would, if it is ever used.
- [Containment and the Flatpak](containment-and-flatpak.md): stdio servers can't be started from the Flatpak as shipped.
- [Settings storage](settings-storage.md): the server list.
