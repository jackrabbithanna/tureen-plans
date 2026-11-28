# Facts looked up: Pi, Warty, A2A, kernels and Landlock (E5, E7, E8, E10)

Looked up on 2026-11-27. Some web timestamps below already read 28 November, because they are in UTC.

This page answers four rows of [Open questions](../../open-questions-before-development.md): E5, E7, E8 and E10. Nothing was installed, built or run, apart from one read-only system call on this machine. Source archives were downloaded to a scratch folder and read there.

How each item is marked:

| Mark | Meaning |
| --- | --- |
| **verified** | Read today in the named source. |
| **from this machine** | Read on the development machine today. |
| **inferred** | My conclusion from verified items. Not stated by any source. |
| **remembered** | From my own memory, not checked today. Treat as a lead only. |

## The answers in short

| Row | Answer |
| --- | --- |
| E5 | Pi is MIT, in TypeScript on Node.js. Its designs and code may be taken into a GPL-3.0-or-later app if the MIT notice is kept. It can be driven as an outside agent over its own JSON-lines protocol on stdin and stdout. It does not speak ACP itself. Tau still has no licence text. |
| E7 | Nothing new about Warty's architecture has been published. One small new fact: the 24 November post ends by saying the project is now "working code, not the prototype anymore". |
| E8 | A2A 1.1 is still unreleased. The newest release is 1.0.1. The development branch is at the same commit the plans read. One correction: a local program does speak A2A, Gemini CLI. |
| E10 | The plans' claim is right: Landlock ABI 9, with the right for pathname Unix sockets, arrived in Linux 7.1. Every listed system except Ubuntu 26.04 and Debian 13 has it today. Ubuntu 26.04 desktops on the generic kernel should get it around February 2027. The Raspberry Pi kernel of 26.04 probably never will. |

## E5. Pi's own code and licence

**Answer.** Pi's code is under the MIT licence, with a licence file at the top of its repository. Its designs may be borrowed freely, and its code may be taken or ported into Tureen if the MIT copyright and permission notice is kept. It can also be driven as an outside agent: `pi --mode rpc` speaks JSON lines over stdin and stdout. It does not speak ACP; a third-party adapter exists.

### Which project the plans mean

[Reference projects](../../references.md) names Tau (`tau-by-clarity`) as a Python port of Pi, with the package folders `pi_agent` and `pi_coding_agent`. Tau's GitHub page describes itself as "Python port of pi-mono". So "Pi" is the coding agent started by Mario Zechner in the `pi-mono` repository. **verified** (Tau's repository description, read 2026-11-27).

### The repository

| | | Mark |
| --- | --- | --- |
| Where | <https://github.com/earendil-works/pi>. The old address `github.com/badlogic/pi-mono` redirects to it. | verified |
| Owner | A company, Earendil Inc. The repository was created on 2025-08-09 by Mario Zechner. | verified |
| Read at | Commit `2126569d` of 2026-11-27; release `v1.7.0` of 2026-11-27. | verified |
| Language | TypeScript. | verified |
| Runtime | Node.js 22.19 or newer. A Bun entry point also exists (`packages/coding-agent/src/bun/`). | verified |
| Install | An install script from `pi.dev`, or `npm install -g @earendil-works/pi-coding-agent`. The command is `pi`. | verified |
| Size | The coding agent's `src` is about 79,000 lines. The agent loop package's `src` is about 2,500 lines. | verified (line counts of the archive) |

### The licence

| | | Mark |
| --- | --- | --- |
| Licence file | `LICENSE` at the top of the repository: the standard MIT text. | verified |
| SPDX id | `MIT`. GitHub's licence detection reports the same. | verified |
| Copyright line today | `Copyright (c) 2026 Earendil Inc.` | verified |
| Copyright line before 2026-11-26 | `Copyright (c) 2025 Mario Zechner`, from the first commit (`a74c5da1`, 2025-08-09). Changed to `2025 Earendil Inc.` in commit `0de2a508` and to `2026 Earendil Inc.` in commit `8d315022`, both on 2026-11-26. | verified |
| Per package | Every published package declares `"license": "MIT"` in its `package.json`: `pi-agent-core`, `pi-ai`, `pi-coding-agent`, `pi-tui`, `pi-mcp`, `pi-codemode`, `pi-durable`, `pi-env`, `pi-schema`, `pi-telemetry`, `chord`. No package has its own licence file. | verified |
| Not declared | `packages/evals` and the apps under `apps/` (`p2`, `p3`) are marked private and declare no licence. The top-level `LICENSE` is the only text that covers them. | verified |
| Code from others inside it | A few files carry their own MIT notices: `packages/tui/src/stdin-buffer.ts` (opentui), `packages/tui/src/oklab.ts` (Björn Ottosson), `packages/schema/src/formats/typebox/*` (Haydn Paterson). The terminal apps bundle Ghostty with its licence file. | verified |

Source for all rows: the repository archive and the GitHub API for `earendil-works/pi`, read 2026-11-27.

### How the code is laid out

All paths are inside <https://github.com/earendil-works/pi>. **verified** by reading the archive, unless marked.

| Part | Files | What is there |
| --- | --- | --- |
| Agent loop | `packages/agent/src/agent-loop.ts` (952 lines), `agent.ts` (623), `types.ts` (551) | A loop with no knowledge of files or commands. Events: `agent_start`, `agent_end`, `turn_start`, `turn_end`, `message_start`, `message_update`, `message_end`, `tool_execution_start`, `tool_execution_update`, `tool_execution_end`. Hooks: `beforeToolCall`, `afterToolCall`, `transformContext`, `convertToLlm`, `getSteeringMessages`, `getFollowUpMessages`. Tool calls are checked one after another, then run together; `"sequential"` is the other mode. This is the design Tau copied. |
| Model providers | `packages/ai/` (about 30,000 lines) | One API over many providers. |
| Tools | `packages/coding-agent/src/core/tools/`: `read.ts`, `write.ts`, `edit.ts`, `edit-diff.ts`, `bash.ts`, `grep.ts`, `find.ts`, `ls.ts`, `powershell.ts`, `truncate.ts`, `output-accumulator.ts`, `file-mutation-queue.ts` | Eight tools: `read`, `bash`, `powershell`, `edit`, `write`, `grep`, `find`, `ls`. `file-mutation-queue.ts` makes edits to one file wait for each other. |
| Session | `packages/coding-agent/src/core/agent-session.ts` (4,579 lines), `session-manager.ts` (2,040) | The session object that every mode shares. |
| Session storage | `session-manager.ts`; documented in `packages/coding-agent/docs/session-format.md` | One JSON-lines file per session under `~/.pi/agent/sessions/--<path>--/`. Entries form a tree through `id` and `parentId`, so a branch needs no new file. Format version 3. |
| Summarising | `packages/coding-agent/src/core/compaction/compaction.ts` (1,106 lines), `branch-summarization.ts` | |
| Extensions | `packages/coding-agent/src/core/extensions/`: `types.ts` (2,366 lines), `runner.ts`, `loader.ts`; documented in `docs/extensions.md` | TypeScript modules loaded at run time. An extension registers tools, commands, providers and MCP servers, and listens to events. The `tool_call` event "can block" a call or change its arguments. |
| MCP | `packages/mcp/`, `packages/coding-agent/src/extensions/mcp/` | Pi is an MCP client. |
| Modes | `packages/coding-agent/src/modes/`: `interactive/`, `print-mode.ts`, `json-event.ts`, `rpc/rpc-mode.ts`, `rpc/rpc-types.ts`, `rpc/rpc-client.ts`, `rpc/jsonl.ts` | Interactive, print, JSON events, RPC. |
| SDK | `packages/coding-agent/src/core/sdk.ts`; documented in `docs/sdk.md` | `createAgentSession()` embeds Pi in a Node.js or Bun process. TypeScript only. |

### Can another program drive it

Yes, through RPC mode. **verified** in `packages/coding-agent/docs/rpc.md`, `rpc-commands.md` and `rpc-extension-ui.md`.

- Started with `pi --mode rpc`. The documentation names it for "language-independent integrations, process isolation, IDEs, and custom user interfaces", and gives a Python client of twenty lines using `subprocess` and no asyncio.
- One JSON object per line. Commands go in on stdin, responses and session events come out on stdout, diagnostics go to stderr.
- It is Pi's own protocol. It is not JSON-RPC 2.0: a command is `{"id": ..., "type": "prompt", ...}` and the answer is `{"type": "response", "success": ...}`.
- Commands include `prompt`, `steer`, `follow_up`, `abort`, `get_state`, `get_messages`, `set_model`, `compact`, `bash`, `switch_session`, `fork`, `get_tree`.
- Closing stdin asks for an orderly shutdown.

**ACP.** Pi's packages and their documentation do not mention the Agent Client Protocol. **verified** by searching the archive: the only match is a review note under `apps/p2/docs/`. A third-party adapter, `svkozak/pi-acp` ("ACP adapter for pi coding agent", MIT, last pushed 2026-11-21), exists on GitHub. **verified** that it exists (GitHub repository search, 2026-11-27); its code was not read.

**Approval.** Pi does not ask before a tool call. Its security page says so: it "does not ask for approval before every tool call", and it has no built-in sandbox. **verified** (`packages/coding-agent/docs/security.md`). An extension can block a call, and in RPC mode an extension's dialogs (`select`, `confirm`, `input`) reach the client as `extension_ui_request` records that the client answers. So a host that wants approvals when driving Pi has to supply an extension that asks for them. **inferred** from the two documents.

### The two plain answers

**May its designs or code be borrowed into a GPL-3.0-or-later Python app?**

- Designs: yes, with no notice. Ideas need no licence. **inferred** (the plans' own rule in [Reference projects](../../references.md)).
- Code, or a close port of code from TypeScript to Python: yes. MIT is compatible with the GPL, and its one condition is that "the above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software". **verified** (the licence text); the compatibility of MIT with GPL-3.0 is **remembered** from the FSF's licence list, not re-read today.
- The notice to keep: Pi's `LICENSE` text with its copyright line, in `THIRD-PARTY-NOTICES`, and a header in the borrowed file saying where it came from and what was changed, as [AE2](../../decisions/agent-engine-build-or-reuse.md#ae2-what-might-be-borrowed-and-from-whom) already requires.
- Which copyright line: the file as it stood at the commit the code is taken from. Because the holder's name changed on 2026-11-26, the careful form names both: `Copyright (c) 2025 Mario Zechner` and `Copyright (c) 2026 Earendil Inc.` **inferred**; this is caution, not legal advice.
- A file that carries someone else's notice (the three listed above) keeps that notice too.

**Could it be driven as an outside agent?** Yes: as a child process in RPC mode, from plain blocking Python. Not over ACP unless the third-party adapter is used. The user would need Node.js 22.19 or Pi's installer.

### What this means for the plans

- [AE2](../../decisions/agent-engine-build-or-reuse.md#ae2-what-might-be-borrowed-and-from-whom)'s table can change Pi's row from "Not found / Unknown" to "MIT; TypeScript; designs, or a port keeping the notice". **inferred**
- AE2 says "Nothing from Tau or Pi". For Pi the licence reason no longer holds. Whether to change that sentence is a decision for the plans. **inferred**
- [AE4](../../decisions/agent-engine-build-or-reuse.md#ae4-what-would-reopen-it)'s second condition asks whether Pi allows more than its documentation suggested. The licence does. But Pi is TypeScript on Node.js, so it can't be embedded in a Python process, and its coding agent is about 79,000 lines. I see nothing here that argues for reopening the build-or-reuse decision. **inferred**
- Tau's licence problem gets smaller in one way: the first of its three authors (Pi) has a clear licence. The other two still have none.

### Tau

No change. **verified** on 2026-11-27 (GitHub API and an archive of the default branch of `Nuosis/tau-by-clarity`):

- The head is still `7de14a1`, the commit the plans read. Last pushed 2026-11-22.
- No `LICENSE`, `COPYING`, `NOTICE` or `AUTHORS` file. No copyright line in any file. GitHub reports no licence.
- `pyproject.toml` still says `license = { text = "MIT" }` and lists a file named `LICENSE` that isn't there.
- It is a fork of `openxjarvis/pi-mono-python`, which also has no licence file (its top folder holds `README.md`, `ALIGNMENT.md`, `pyproject.toml` and code).

### Not found / uncertain

- Whether Earendil Inc. holds the copyright of every earlier contributor. The licence file's history is all that was read.
- The code of `svkozak/pi-acp`, and which ACP version it speaks.
- Only the default branch of Tau was fetched; its other branches were not checked for a licence file.
- Pi's source was read for structure. The loop, the edit tool and compaction were not read line by line or compared with Tau's port.

## E7. Ubuntu's assistant "Warty"

**Answer.** Nothing about Warty's architecture has been published yet. Everything found is already in [Ubuntu: Inference Manager and Warty](../../ubuntu-inference-and-warty.md), with one addition: the post of 24 November ends with a screenshot captioned "This is working code, not the prototype anymore!". How it is built, where its models come from and whether applications can plug in are still not said.

### What was verified

| Fact | Source, read 2026-11-27 | Mark |
| --- | --- | --- |
| The post "Beyond a launcher: a new way to interact with Ubuntu" is by `didrocks` (Didier Roche-Tolomelli), dated 2026-11-24. | <https://discourse.ubuntu.com/t/beyond-a-launcher-a-new-way-to-interact-with-ubuntu/92365> | verified |
| "In January, we will share a deeper look at the architecture and publish our first version with all the fundamentals there". | the post | verified |
| "Local-first: Our priority is on-device inference running against local models on your own hardware". Nothing names Inference Manager or inference snaps. | the post | verified |
| "Leveraging Ubuntu's confinement and sandboxing architecture, the components powering these features are designed to run with strict isolation so that experimental or agentic capabilities cannot compromise your host system." | the post | verified |
| **New to the plans:** the post closes with "this is a real world working scenario on what the project currently looks like" and "This is working code, not the prototype anymore!" | the post | verified |
| The post has six replies. None is from Canonical. The questions about extensibility (25 November) and about GNOME's own search (25 November) are unanswered. | the post's thread | verified |
| The post links two Ubuntu Summit sessions on YouTube. | the post | verified that the links exist; the videos were **not watched** |
| The snap `warty-prototype`: version 0.1.0, `edge` channel only, amd64 only, released 2026-10-22, strict confinement, base `core24`, licence "unset", no source or website link, publisher `didrocks`. | Snap Store API and <https://snapcraft.io/warty-prototype> | verified |
| No snap named `warty` or `warty-launcher` exists. | Snap Store API | verified |
| No public repository was found. | GitHub repository search for "warty" in the `canonical` and `ubuntu` organisations and by name; the recent public repositories of `didrocks`; `launchpad.net/warty-launcher` and `launchpad.net/warty-prototype` (both 404) | verified as not found |
| No other Discourse topic since September 2026 is about it. | Ubuntu Discourse search for "warty" | verified |
| The Ubuntu Desktop 26.10 roadmap (2026-06-05) speaks of a "context-aware desktop" and of on-device speech-to-text. It names no launcher, no MCP, no plug-in form. | <https://discourse.ubuntu.com/t/ubuntu-desktop-26-10-stonking-stingray-roadmap-building-toward-ubuntu-28-04-lts/83751> | verified |
| "The future of AI in Ubuntu", post 41 (2026-04-28): every AI capability ships as a snap; local inference is the default; cloud inference needs explicit configuration. Nothing about a launcher. | <https://discourse.ubuntu.com/t/the-future-of-ai-in-ubuntu/81130/41> | verified |
| Press coverage adds no technical fact. It restates the post. | It's FOSS (<https://itsfoss.com/news/ubuntu-ai-launcher-plans/>), XDA (2026-11-25), OMG! Ubuntu (updated 2026-10-25) | verified |

### The three questions

| Question | Answer today | Mark |
| --- | --- | --- |
| How is it built? | Not published. | verified as not found |
| Where do its models come from? | Not published beyond "local models". Canonical ships its other AI features as snaps and has Inference Manager; that Warty uses them is a guess. | inferred, and only a guess |
| Can applications plug in (D-Bus, MCP, a plug-in API)? | Not published. | verified as not found |

### Not found / uncertain

- The two Ubuntu Summit videos may say more. They could not be read as text.
- It's FOSS calls the project "warty-launcher". No package or repository of that name was found, so the name may be the article's own.
- Whether the January post will come with source code. The post says "publish our first version" and "build it with us", which suggests it will. **inferred**
- Inference Manager's documentation at <https://documentation.ubuntu.com/inference-snaps> was not searched again for Warty today.

## E8. A2A, the Agent2Agent protocol

**Answer.** Version 1.1 is not released. The newest release is 1.0.1 (2026-05-28), the newest tag is `v1.1.0-rc`, and the development branch stands at the commit the plans read this morning. The Python SDK is 1.3.1, asyncio throughout, and speaks protocol 1.0 and 0.3. One finding differs from the plans: Gemini CLI, a local program, speaks A2A.

### (a) The specification

| | | Mark |
| --- | --- | --- |
| Newest release | `v1.0.1`, published 2026-05-28. Before it `v1.0.0`, 2026-03-12. | verified (GitHub releases of `a2aproject/a2a`) |
| Newest tag | `v1.1.0-rc`, at commit `78e1d6a1` of 2026-10-29. It is a tag, not a published release. | verified (`git ls-remote`, and the local checkout) |
| Milestone "v1.1" | Open. Due 2026-10-22. Three issues closed, one open: #2010, "Add excludeArtifacts bool to GetTask request". | verified (GitHub milestones) |
| `main` | `a506d01d`, the commit the plans read. | verified (`git ls-remote`) |
| `dev-1.1` | `9e2d7554` of 2026-11-27, the commit the plans read. **Unchanged.** | verified (`git ls-remote`) |
| Another branch | `conformance-spec-1.1` exists (`3252da72`). Not read. | verified that it exists |

Since 1.1 is unreleased, the comparison asked for can't be made. What can be said is what the branch holds, read from the local checkout at `9e2d7554`:

| Point | On the branch today | Mark |
| --- | --- | --- |
| `generation` on tasks | `Task.generation` (`int64`, field 7). Also on timeline entries, on status and artifact update events, and as `start_generation` and `end_generation` on artifacts. The proto says a gap between values means a missed event, and that order is by `generation`, never by timestamp. | verified (`specification/a2a.proto`) |
| `if_generation_match` | Optional `int64` on the send request: the message is refused if the task's generation is not this value. | verified |
| `current_generation` | Optional on the get-task request: the server should not return until the task has passed this generation. | verified |
| `last_seen_generation` | Optional on the subscribe request: the server must continue from that generation or open with a snapshot. | verified |
| `SendLiveMessage` | In the proto as a two-way streaming method. In the specification's table of method names it has a JSON-RPC name (`SendLiveMessage`) and an HTTP path (`POST /message:live`). Section 9, the JSON-RPC binding, has no entry for it: 9.4 lists eight methods and it is not among them. | verified (`docs/specification.md`) |
| Changes after the release candidate | Three commits: `24bbb098` "refine live streaming and user artifact semantics" (2026-11-17), `3d92e711` "add timestamps across the task model" (2026-11-24), `9e2d7554` an agent-card documentation change (2026-11-27). So the branch has moved since `v1.1.0-rc`, in the proto too (89 lines). | verified (`git log v1.1.0-rc..dev-1.1`) |
| The design record | `adrs/adr-002-coherent-task-history.md` is still marked "Proposed". It still describes an optional `elicitations` collection. | verified |
| Structured questions (elicitation) | Not in the branch: the word does not appear in the proto or the specification. Pull request #2149, "add elicitations for additive input-required (ADR-002)", was closed without merging on 2026-09-22. The closing comment: "agreed in TSC meeting this should rather be handled by an extension for now". The roadmap lists it as something to explore. | verified (GitHub pull request #2149; `docs/roadmap.md`) |
| Changelog | No 1.1 entry. | verified |

This matches what the plans recorded in [EP10](../../decisions/engine-interface-and-protocol.md#ep10-a2a-the-agent2agent-protocol) and Q13. The one place where the design record and the proto disagree is the one the plans already name: the record has elicitations, the proto does not.

One thing to carry forward: the release candidate tag is three commits behind the branch, and two of the three touch the proto. So the release candidate is not a safe stand-in for the final text. **inferred**

### (b) The Python SDK

| | | Mark |
| --- | --- | --- |
| Package and version | `a2a-sdk` 1.3.1, uploaded 2026-11-17. Before it 1.3.0 (2026-10-27). | verified (<https://pypi.org/project/a2a-sdk/>) |
| Licence, Python | Apache-2.0; Python 3.10 or newer. | verified |
| asyncio | Required. Every method of the client is `async def` (`src/a2a/client/client.py`); 65 of its 134 source files define coroutines; the README says "Built on modern async Python". There is no blocking client. | verified (the 1.3.1 source archive) |
| Always installed | `httpx`, `pydantic` (2.11.3 or newer), `protobuf` (5.29.5 or newer), `google-api-core`, `googleapis-common-protos`, `json-rpc`, `packaging`, and `culsans` on Python below 3.13. | verified (PyPI metadata and `pyproject.toml`) |
| Optional | `grpcio` and its tools only with the `grpc` extra. `starlette`, `sse-starlette` and `fastapi` for servers. `sqlalchemy` for stored tasks. `opentelemetry`, `pyjwt`, `cryptography`. | verified |
| Protocol versions | `PROTOCOL_VERSION_CURRENT = '1.0'`, with a compatibility layer for 0.3 (`src/a2a/compat/v0_3`). Nothing for 1.1. | verified (`src/a2a/utils/constants.py`) |

So: pydantic yes, httpx yes, protobuf yes, grpc optional.

### (c) Which programs speak A2A today

The project's own list of frameworks with built-in A2A, from `docs/community.md` in the specification repository: Agent Development Kit (Google), Agno, AG2, BeeAI Framework, CrewAI, CUGA, Hector, LangGraph, LiteLLM, Microsoft Agent Framework, Noorle, Pydantic AI, Quilzo, Slide, Strands Agents. Official SDKs: Python, Go, Java, JavaScript, .NET, Rust. **verified** that the list says so; each framework's claim was not checked.

These are libraries and platforms for building agents. Among programs a person runs on a desktop:

| Program | A2A? | Mark |
| --- | --- | --- |
| Gemini CLI | **Yes, both ways.** As a client: its "remote agents" are A2A agents, configured by an agent card URL or inline card (`docs/core/remote-agents.md`). As a server: the package `packages/a2a-server`, marked experimental, listens on loopback, requires a bearer token and checks `Host` and `Origin`. It is built on `@a2a-js/sdk` 0.3.11. | verified (the `google-gemini/gemini-cli` repository, 2026-11-27) |
| goose, Codex, aider, `llm`, Newelle, Alpaca, OpenHands' engine | No mention of A2A in their source. | verified (a search of the local checkouts listed in [Reference projects](../../references.md)) |
| Pi | No mention of A2A. | verified (the archive read for E5) |

This corrects the plans' line "Only cloud and enterprise platforms were found speaking A2A, no local programs". Gemini CLI is a local program. Its server is experimental, and the JavaScript SDK version it pins suggests it speaks protocol 0.3, not 1.0. **inferred** from the version number; the SDK was not read.

### Not found / uncertain

- A release date for 1.1. The milestone is five weeks overdue and nothing found gives a new date.
- Whether the final 1.1 will keep `generation` and its rules as they are on the branch. The design record is still "Proposed".
- Whether the Python SDK has 1.1 work on an unmerged branch. Its branch list shows none by name.
- Which A2A version each listed framework speaks.
- Whether real servers keep the history that resuming by number needs. No server was run.

## E10. Kernels and Landlock

**Answer.** The plans' claim is correct: Landlock ABI 9 adds `LANDLOCK_ACCESS_FS_RESOLVE_UNIX`, the right for pathname Unix sockets, and it arrived in Linux 7.1. A rule against pathname Unix sockets is available today on Ubuntu 26.10, Fedora 44 and 45, Debian testing, Arch and openSUSE Tumbleweed. It is not available on Ubuntu 26.04 (kernel 7.0, ABI 8) or Debian 13 (kernel 6.12, ABI 6).

### This machine

| | | Mark |
| --- | --- | --- |
| `uname -r` | `7.0.0-1024-raspi`, aarch64, Ubuntu 26.04.1 LTS | from this machine |
| Landlock ABI | **8**, from `landlock_create_ruleset(NULL, 0, LANDLOCK_CREATE_RULESET_VERSION)`, system call 444 with flag 1, called through python3 `ctypes` | from this machine |
| Errata | The same call with flag 2 (`LANDLOCK_CREATE_RULESET_ERRATA`) returned 15, a bit mask: errata 1 to 4 are fixed in this kernel. | from this machine |
| Landlock enabled | Yes: `/sys/kernel/security/lsm` lists `landlock`. | from this machine |

### Kernels by system

| System | Kernel as released | Kernel today | Landlock ABI today | Source | Mark |
| --- | --- | --- | --- | --- | --- |
| Ubuntu 26.04 LTS, generic | 7.0.0-14 | 7.0.0-44 | 8 | Ubuntu archive index | verified |
| Ubuntu 26.04 LTS, raspi | 7.0.0-1009 | 7.0.0-1024 | 8 | Ubuntu archive index; this machine | verified |
| Ubuntu 26.10, generic | 7.3.0-9 | 7.3.0-11 | 11 | Ubuntu archive index | verified |
| Ubuntu 26.10, raspi | 7.3.0-1003 | 7.3.0-1004 | 11 | Ubuntu archive index | verified |
| Fedora 44 | 6.19.10 | 7.3.6 | 11 | Fedora release tree; Bodhi updates | verified |
| Fedora 45 (current) | 7.2.11 | 7.3.6 | 11 | Fedora release tree; Bodhi updates | verified |
| Debian 13 "trixie" | 6.12 series | 6.12.117 | 6 | Debian archive index | verified (the first 6.12 version in the index is 6.12.107; the version at release was not looked up) |
| Debian 13 with backports | — | 7.3.4 (optional, the user installs it) | 11 | Debian archive index | verified |
| Debian testing | — | 7.3.5 | 11 | Debian archive index | verified |
| Arch | — | 7.3.6 (`linux`); 6.18.65 (`linux-lts`) | 11; 7 | Arch package database | verified |
| openSUSE Tumbleweed | — | 7.3.5 (snapshot 20261126) | 11 | Tumbleweed repository listing | verified |
| Flatpak runtimes (freedesktop, GNOME) | none | none | the host's | | A runtime ships no kernel. An app in a Flatpak sees the Landlock ABI of the host's kernel. **remembered** as a general fact about containers; D3 on this machine agrees. |

The ABI column is the kernel version looked up in the table below. It assumes the distribution builds Landlock in and does not backport ABI changes. **inferred** for every system except this machine. A stable kernel series never gains an ABI version.

Sources, all read 2026-11-27:

- Ubuntu: <https://people.canonical.com/~ubuntu-archive/madison.cgi> for `linux-image-generic` and `linux-image-raspi`. The series names are `resolute` (26.04) and `stonking` (26.10); `tenacious` is the series in development.
- Fedora: <https://bodhi.fedoraproject.org/updates/?packages=kernel> per release, and the package folders under `dl.fedoraproject.org/pub/fedora/linux/releases/44/` and `/45/`. Fedora 46 (Rawhide) is on 7.4-rc4.
- Debian: <https://api.ftp-master.debian.org/madison?package=linux>.
- Arch: <https://archlinux.org/packages/core/x86_64/linux/>.
- openSUSE: <https://download.opensuse.org/tumbleweed/repo/oss/x86_64/>.
- Upstream: <https://www.kernel.org/releases.json>. Stable is 7.3.6, mainline is 7.4-rc4, the newest long-term series is 6.18.

### The Landlock ABI table

| ABI | Linux | Released | What it added |
| --- | --- | --- | --- |
| 1 | 5.13 | 2021 | Landlock itself: the file-system rights (execute, read, write, read a directory, remove, make each kind of file). |
| 2 | 5.19 | 2022 | `LANDLOCK_ACCESS_FS_REFER`: linking and renaming across directories. |
| 3 | 6.2 | 2023 | `LANDLOCK_ACCESS_FS_TRUNCATE`. |
| 4 | 6.7 | 2024 | `LANDLOCK_ACCESS_NET_BIND_TCP`, `LANDLOCK_ACCESS_NET_CONNECT_TCP`: the first network rights. |
| 5 | 6.10 | 2024 | `LANDLOCK_ACCESS_FS_IOCTL_DEV`: ioctl on devices. |
| 6 | 6.12 | 2024 | `LANDLOCK_SCOPE_ABSTRACT_UNIX_SOCKET`, `LANDLOCK_SCOPE_SIGNAL`: no connecting to abstract Unix sockets, and no signals, outside the domain. |
| 7 | 6.15 | 2025-05-25 | Logging flags for `landlock_restrict_self()`: `LANDLOCK_RESTRICT_SELF_LOG_SAME_EXEC_OFF`, `_LOG_NEW_EXEC_ON`, `_LOG_SUBDOMAINS_OFF`. |
| 8 | 7.0 | 2026-04-12 | `LANDLOCK_RESTRICT_SELF_TSYNC`: apply a ruleset to every thread of the process. |
| **9** | **7.1** | **2026-06-14** | **`LANDLOCK_ACCESS_FS_RESOLVE_UNIX`: restrict connecting to pathname Unix sockets.** |
| 10 | 7.2 | 2026-08-16 | `LANDLOCK_ACCESS_NET_BIND_UDP`, `LANDLOCK_ACCESS_NET_CONNECT_SEND_UDP`; and quiet rules (`LANDLOCK_ADD_RULE_QUIET`, with `quiet_access_fs`, `quiet_access_net`, `quiet_scoped`). |
| 11 | 7.3 | 2026-10-18 | `LANDLOCK_RESTRICT_SELF_NO_NEW_PRIVS`: set no-new-privileges only if the restriction succeeds. |
| 12 | 7.4 (not yet released; in 7.4-rc4) | — | `LANDLOCK_PERMISSION_CAPABILITY_USE` with `LANDLOCK_RULE_CAPABILITY`, and `LANDLOCK_PERMISSION_NAMESPACE_USE` with `LANDLOCK_RULE_NAMESPACE`: restrict capabilities and namespaces. |

**verified.** The ABI number of each kernel was read from the kernel tree itself at each release tag: `LANDLOCK_ABI_VERSION` in `security/landlock/syscalls.c` or `limits.h` up to 6.12, `landlock_abi_version` in `syscalls.c` from 6.15, and the selftest `tools/testing/selftests/landlock/base_test.c` for 6.13 to 6.17 (6.14 is 6; 6.15 is 7). What each version added is from the kernel documentation. Release dates for 6.15 to 7.3 are the dates of the release tags; the years in the first six rows are **remembered**.

Sources:

- Kernel documentation, current: <https://docs.kernel.org/userspace-api/landlock.html> (dated November 2026, kernel 7.4-rc4). The section "Pathname UNIX sockets (ABI < 9)" reads: "Starting with the Landlock ABI version 9, it is possible to restrict connections to pathname UNIX domain sockets (unix(7)) using the new `LANDLOCK_ACCESS_FS_RESOLVE_UNIX` right."
- Kernel documentation as of 7.1: <https://docs.kernel.org/7.1/userspace-api/landlock.html>.
- The commit: `ae97330d1bd6a97646c2842d117577236cb40913`, "landlock: Control pathname UNIX domain socket resolution by path", by Günther Noack, <https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/commit/?id=ae97330d1bd6>. Its message says "Increment the Landlock ABI version". It was merged by `b8f82cb0d84d`, "Merge tag 'landlock-7.1-rc1'", on 2026-04-13.
- The patch series on the mailing list: "[PATCH v8 00/12] landlock: UNIX connect() control by pathname and scope", <https://kernsec.org/pipermail/linux-security-module-archive/2026-April/056617.html> (one message of the series).
- No LWN article was found by search. The commit is the better reference.

### What the new right does, exactly

From the 7.1 header `include/uapi/linux/landlock.h` and the commit message. **verified.**

- It "restricts both calls to `connect(2)` as well as calls to `sendmsg(2)` with an explicit recipient address". So datagram sockets are covered too.
- Access is allowed if the socket's path is under a path rule that grants the right, **or** if the socket was created inside the same Landlock domain. The header: "Newly created UNIX servers within the same Landlock domain continue to be accessible."
- A refused attempt returns `EACCES`.
- It is a file-system right, handled like the others: listed in `handled_access_fs`, then granted per directory with a path-beneath rule.
- A selftest named "Check that coredump sockets stay unrestricted" came with it, so the kernel's own core-dump socket is exempt.
- It does not cover abstract sockets. Those are ABI 6's scope flag.

For D9's question this is the shape wanted: refuse every pathname socket outside the sandbox (the session bus, Wayland, the keyring, PipeWire), except under the directories the launcher allows.

One correction to [D9's note](../d9/results.md#what-could-not-be-tested-and-why): the UDP rights it says were unmerged are merged. They are ABI 10, in Linux 7.2. **verified** (`landlock_abi_version = 10` at tag `v7.2`, and the documentation section "UDP bind, connect and send* (ABI < 10)").

### Conclusion: where a rule against pathname Unix sockets is available

| System | Today (2026-11-27) | Mark |
| --- | --- | --- |
| Ubuntu 26.10 | Yes (7.3, ABI 11) | verified kernel, inferred ABI |
| Fedora 44, Fedora 45 | Yes (7.3.6, ABI 11). Fedora 44 was released with 6.19 and moved up through updates. | verified kernel, inferred ABI |
| Debian testing | Yes (7.3.5) | verified kernel, inferred ABI |
| Arch | Yes on `linux` (7.3.6). No on `linux-lts` (6.18, ABI 7). | verified kernel, inferred ABI |
| openSUSE Tumbleweed | Yes (7.3.5) | verified kernel, inferred ABI |
| Debian 13 | No (6.12, ABI 6). Yes only if the user installs the backports kernel (7.3.4). | verified kernel, inferred ABI |
| Ubuntu 26.04 LTS, generic | **No** (7.0, ABI 8) | verified kernel, inferred ABI |
| Ubuntu 26.04 LTS, raspi | **No** (7.0, ABI 8) | from this machine |
| In a Flatpak | Whatever the host has | remembered |

**When on Ubuntu 26.04.**

- The HWE kernel for 26.04 is already built from 26.10's kernel: source package `linux-hwe-7.3`, version `7.3.0-10.10~26.04.1`, is in `resolute-proposed`, and `linux-image-generic-hwe-26.04-edge` points at it there. In `resolute-updates` the HWE package `linux-image-generic-hwe-26.04` still points at 7.0.0-44. **verified** (Ubuntu archive index, 2026-11-27).
- Ubuntu's habit is to move the HWE packages to the next release's kernel with the second point release, in February. **remembered**, not re-read today. So: **26.04.2, about February 2027, with kernel 7.3 and ABI 11.** A little earlier for anyone on the `-edge` package. **inferred**
- Desktop installs of an LTS follow the HWE kernel by default. Servers and anyone who chose the original kernel stay on 7.0 for the life of the release. **remembered**
- **Raspberry Pi:** no HWE kernel for raspi was found in the 26.04 archive (the names `linux-raspi-hwe-26.04` and `linux-image-raspi-hwe-26.04` return nothing; `linux-raspi-7.3` exists only in 26.10). Earlier LTS releases never gave the raspi kernel an HWE version. **verified** that the packages are absent; that none is coming is **inferred**. So the development machine stays at ABI 8 unless it is moved to 26.10.

**What this means for the plans.** **inferred**

- A launcher can't assume ABI 9. It has to ask for the ABI at start and fall back, which is the documented way to use Landlock anyway. For some years the fallback (ABI 6 to 8: abstract sockets and signals scoped, pathname sockets not) is what Ubuntu 26.04 on the original kernel, Ubuntu 26.04 on a Raspberry Pi, and Debian 13 will have.
- D9's question can be asked again on any machine with kernel 7.1 or newer. This one is not such a machine.

### Not found / uncertain

- Whether each distribution builds and enables Landlock was checked only on this machine. All the listed ones did when last I knew. **remembered**
- The official date of Ubuntu 26.04.2, and a statement from Ubuntu's kernel team that 7.3 is its HWE kernel. The package in `-proposed` is the evidence.
- The kernel Debian 13 had on its release day.
- Ubuntu kernels carry their own patches; that none of them changes the Landlock ABI was confirmed only for this machine's kernel (7.0 gives 8, as upstream).
- No LWN article on the pathname-socket right was found.
