# Decisions: working pages

Opened on 2026-11-27. Nothing is built yet, and nothing here is settled.

[New features: shared architecture](../architecture.md) names the decisions that cut across the plans and gives each a summary, an options table and a provisional answer. Several of them are deep enough to need room of their own. Each has a page here, where the analysis, the options and the route to an answer can grow without swelling the overview.

**One project.** These pages serve all the plans in this folder. A decision made on one page can change the others and every feature plan. [How the decisions connect](../architecture.md#how-the-decisions-connect) lists which decision touches which plan.

## The pages

| Decision | Ids | Leaning today | Waits on |
| --- | --- | --- | --- |
| [Process model](process-model.md) | A1, C18, C38 to C45, D5, D6, D10 to D12 | **Decided on 2026-11-27: a daemon.** One engine, always; clients start it on demand; it finishes runs in progress and exits when the last client has gone. | Nothing. Open inside it: C38 to C45, D5, D6, D11, D12 |
| [Engine interface and protocol](engine-interface-and-protocol.md) | A2, B6, B7, B16, B17, C46 to C53, E4, E8, E9 | **Decided on 2026-11-27: existing protocols, composed.** AG-UI's events exactly; a run is an A2A task, with 1.1's numbering; everything a client sends is A2A; ACP's option kinds; JSON-RPC framing. Tureen's own only where none reaches, each departure listed. Holds the readings of A2A and AG-UI. | Nothing. The [specification](../engine-protocol.md) is written and its open questions gone through. Open inside it: C38, C46, C49, and the release of A2A 1.1 (E8) |
| [Agent engine: build or reuse](agent-engine-build-or-reuse.md) | A3, E5 | **Decided on 2026-11-27: build our own.** Learning from the projects read; no framework depended on, forked or embedded. | Nothing. Left inside it: borrowing single pieces, judged as each is built |
| [Re-architecture scope](re-architecture-scope.md) | A4, C45, C58 | **Decided on 2026-11-27: every existing interaction type moves onto the engine in the initial re-architecture, before any new feature.** | Nothing. C58 is answered: the event log is the record, `messages` is derived. Old sessions are not migrated; the derived table marks which messages are current. Hosts, collections and keys are kept. The order: decision, image, comparison, conversation, chat. The per-type run tables go; `messages` is lean. Released as a major version, with a warning; old session rows deleted. The schema has a first draft: [Storage schema](../storage-schema.md) |
| [Settings storage](settings-storage.md) | A5, B8 | **Decided on 2026-11-27: in the database, as tables.** GSettings for window state only. | The [settings inventory](../settings-inventory.md) is decided too: which tables exist, profiles as a layer. The tables' columns have a first design in the [storage schema](../storage-schema.md#settings). The [layering rule](settings-storage.md#the-layering-rule) is decided. Left inside it: descriptors and versions; `tureen settings` |
| [MCP: SDK or own code](mcp-sdk-or-own-code.md) | A6, A9, C16, C54 to C56, D4, E3 | **Decided on 2026-11-27: own code at run time, for client and server; `mcp-types` in tests only.** No SDK, asyncio or pydantic in the app; Python 3.11 stays. Judged by the SDK's types in the unit tests and the protocol's conformance suite in CI. | Nothing. C54 (the bridge relays) and C56 (the conformance suite in CI) are answered. E3 is looked up: most clients still send `initialize`, so that form is built first. Left inside it: when OAuth is wanted |
| [Containment and the Flatpak](containment-and-flatpak.md) | A7, A8, C31 to C37, D2, D3, D8, D9 | **Decided on 2026-11-27: contain where a sandbox works; the published Flatpak unchanged.** A workspace when nothing is granted, a folder grant for work on files, host access for a coding agent and then always in the host's bubblewrap. Git is not shipped; Landlock waits. | Left inside it: the exact git paths, the network-on profile and the hard-link cost, all to measure; x86 and Fedora before release; a sandbox profile for stdio MCP servers, without which the Flatpak has HTTP servers only |
| [Sections, names and where tools run](sections-names-and-tools.md) | B1, B2, B3, C23 | **Decided on 2026-11-27: one section with presets; Conductor and Agent are features; read-only tools in chat; outside calls in an activity list.** | (Since settled: the name is Agents, 2026-11-27; the chat's card, 2026-11-30; the activity record, 2026-12-01; the session kind and the Activity window, 2026-12-02.) Left inside it: the section's own name, what a chat shows of a tool call, the activity list's storage |

The ids are those of [Open questions before development](../open-questions-before-development.md), which stays the one list of everything unsettled.

Not given a page: the GNOME 50 check (E1) is a fact to look up, and which opportunities to aim at (B12) is argued in [Tureen differentiation](../../tureen-differentiation.md) and in conversation.

## How they depend on each other

```
 Sections and names (B1 to B3) ── product; can wait, if storage stays neutral
          │
 Process model (A1) ── DECIDED: a daemon, one engine always
          │        ▲
          │        └──── Containment (A7): the daemon's socket is the approval channel and must be out of the agent's reach
          ▼
 Engine interface and protocol (A2, DECIDED) ──► Re-architecture scope (A4, DECIDED): every type first; what "moved onto the engine" means
          │
          ├──► Settings storage (A5): who tells whom that a setting changed
          └──► MCP: SDK or own code (A6, A9, DECIDED): own code on the shared JSON-RPC framing; no pydantic

 Agent engine: build or reuse (A3, DECIDED) ── stands alone; it decides whose layers all of the above are

 Containment (A7) ◄──► Flatpak (A8) ── one page; D3, D8 and D9 are measured, the Flatpak half is now a choice
```

A suggested order for working through them, which refines step 3 of [A suggested order](../open-questions-before-development.md#a-suggested-order):

1. **Agent engine.** Decided on 2026-11-27: build. Every other page assumed this answer.
2. **The specification of the engine protocol.** Both halves are decided: a daemon, speaking existing protocols composed. A [first draft](../engine-protocol.md) is written against the sources, with the interaction types walked through it. Its open questions were gone through on 2026-11-27. What is left is to go through the lines marked "proposed" on the [process model](process-model.md) and [engine protocol](engine-interface-and-protocol.md) pages.
3. **Containment and the Flatpak.** Decided on 2026-11-27: contain where a sandbox works, and the published Flatpak unchanged. With it, all six decisions are made.
4. **Settings storage.** Decided on 2026-11-27: in the database, as tables. The [settings inventory](../settings-inventory.md) is collected and decided; the tables' columns have a first design to go through. **MCP: SDK or own code** is decided (own code, 2026-11-27).
5. **Re-architecture scope.** Decided on 2026-11-27: every interaction type first. Stored messages are decided too (C58): the event log is the record. Old sessions are not migrated, and the derived table marks which messages are current. Hosts, collections and keys are kept, and the order is decision, image, comparison, conversation, chat. The per-type run tables go and `messages` is lean. The [storage schema](../storage-schema.md) is at its second draft, its open questions gone through: bytes are files in the data folder, and a session has one unfinished run at a time.
6. **Sections, names and where tools run**, whenever you like. Nothing waits on it as long as the storage design doesn't assume an answer.

## What a page holds

Every page has the same parts, so they can be read side by side:

| Part | Holds |
| --- | --- |
| The question | One or two sentences. What is being chosen. |
| What rests on it | Which plans change, and how. |
| Where it stands | The options and the provisional answer, in brief, with a link to the full argument. |
| The decision in parts | The smaller questions inside the large one, each numbered for reference (PM1, EP3). |
| Evidence | What has been read or measured, and what is still missing. |
| What would settle it | The facts, measurements or answers that would let the decision be made. |
| Steps to a decision | An order of work. None of it is development. |
| Related | The other pages and plans to revise in the same pass. |

**What is new and what is not.** The options tables and provisional answers were written on 2026-11-25 to 27 in the plans, and are only summarised here. The sections called "The decision in parts" are a first analysis, written when these pages were opened, from the plans and from Tureen's source. They have not been discussed. Where a statement there is a reading of the code or the plans, it says so; where it is a guess, it is put as a question.

## Keeping the pages in step

- The overview keeps the summary: the options table, the provisional answer, and the link here. The working goes on the page here.
- When a provisional answer changes, change it in three places in the same pass: the page here, the section in [the overview](../architecture.md), and the row in [Open questions](../open-questions-before-development.md). Then revise each plan in that decision's row of [How the decisions connect](../architecture.md#how-the-decisions-connect).
- When a decision is made, the page stays, with the answer and the date at the top and the argument below as the record of why.
- A new question found on a page gets an id in [Open questions](../open-questions-before-development.md) once it is more than a note.
