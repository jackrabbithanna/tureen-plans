# Development plan

How the [architecture](../architecture.md) is built, in pieces small enough for one agent to finish and prove.

**Proposed on 2026-11-28. The way of working was decided the same day** ([below](#decided-on-2026-11-28)). The cutting into packages and their order are still my proposal, not yet discussed package by package. Steps 1 and 1b of the [build order](../architecture.md#build-order) are in detail. Steps 2 to 8 are outlines, to be detailed when step 1 has landed and shown what it changes.

| Page | What it holds |
| --- | --- |
| This page | The stages, the packages, what each needs and how it is proved |
| [Source map](source-map.md) | Where today's code sits and what changes it |
| [Agent brief](agent-brief.md) | The rules every building or reviewing agent is given |
| [Lead prompt](lead-prompt.md) | The prompt for the session that runs a package with subagents |

## What a package is

- **One piece of work that leaves the app working.** After it, the whole test suite passes and the app starts.
- **It names its plan sections.** The plans say what and why. The package says which sections apply.
- **It has a "done" test** that an agent can run.
- **It ends with one commit, made by the lead session** once its checks pass (decided on 2026-11-28). No subagent commits, and nothing is pushed.

## How a package is built

| Step | Who | What |
| --- | --- | --- |
| 1 | Lead session (Mythos 5.2) | Reads the package and its plan sections. Writes the builder's brief. |
| 2 | Builder subagent (Opus 5.5) | Writes the code and its tests. Runs the tests. Reports what it did, what it could not do and what it found that the plan did not expect. |
| 3 | Lead session | Reviews the diff against the plan sections: faults, departures from the plan, an old path left beside the new one. Sends faults back to the builder. |
| 4 | Test subagent (Opus 5.5) | Runs the whole suite, `ruff` and `mypy`, and returns the output. The lead reads the output, not a summary of it. |
| 5 | Lead session | Commits the package on `agentic-architecture`. Does not push. Writes findings into the plans where a plan was wrong. Tells the user what landed. |

**One package at a time, in the main tree** (decided on 2026-11-28). `docs/` is excluded from git, so an agent in a separate worktree would not see the plans, and a full test run takes about 250 seconds on the development machine (corrected on 2026-11-28 from "about 100"; see the [baseline](baseline.md)), which parallel work would not shorten.

**The review is the lead's own** is my reading of "Mythos 5.2 orchestrates, reviews". For a package marked L the lead may also start a fresh reviewer that sees the diff and the plan and not the builder's report.

**When the plan is wrong.** A builder that finds the plan does not fit the code stops and says so. It does not quietly build something else. The lead brings the question to the user if it changes a decision, and corrects the plan page if it is only a detail.

## Before starting

| Matter | Standing |
| --- | --- |
| The branch | The work is on a branch and nothing is released until every type has moved (decided on 2026-11-27). The branch is `agentic-architecture`, checked out and ready (2026-11-28). |
| Flathub's Generative AI policy | To be read at source by the user before agents write the app. It asks that AI-generated code be disclosed. **Decided on 2026-11-28: disclosed in the README; commits carry no attribution line.** The README's statement is not yet written; its wording is the user's. See [Containment and Flatpak](../decisions/containment-and-flatpak.md#still-open). |
| The baseline | **Recorded on 2026-11-28** in the [baseline](baseline.md): 852 tests, 3 failing, 4 skipped; `ruff` and `mypy` clean. The three failures are the layout tests that time out on a Broadway display. |

## Step 1: the engine, and every tab onto it

Five stages. Sizes are S (under a day of agent work), M and L; they are guesses.

### Stage 0. Groundwork

Work that [waits on nothing](../decisions/re-architecture-scope.md#ra6-work-that-waits-on-nothing). Each package is independent of the others.

| Package | What | Touches | Done when | Size |
| --- | --- | --- | --- | --- |
| WP-01 | **Done on 2026-11-28:** [baseline](baseline.md). The baseline: run the suite, `ruff` and `mypy`; record the result in `development/baseline.md`. | Nothing in `src/` | The page exists and names every failing test. | S |
| WP-02 | **Done on 2026-11-28.** A busy timeout on every connection. | `connections.py` | A new test has two processes writing and neither fails. | S |
| WP-03 | **Done on 2026-11-28.** An image converter with no display, using GdkPixbuf, falling back to `Gdk.Texture`. | New `image_convert.py`; `widgets/decision_images.py` calls it | The decision and image tests pass; a new test converts with no display. | S |
| WP-04 | **Done on 2026-11-28.** One answer to "is this model busy", from `services.models`. | `services.py`, `window.py`, `model_manager.py` | `TureenWindow.is_model_busy` is gone; the model manager's tests pass. | S |
| WP-05 | **Done on 2026-11-28.** The rest of comparison's orchestration out of its widget. | `comparison.py`, `widgets/comparison_view.py` | A test runs a comparison with no widget. | M |
| WP-06 | **Done on 2026-11-28.** `app.` actions for what a notification or D-Bus call will start. | `main.py`, `window.py` | The shortcuts and menu still work; `test_ui.py` passes. | S |

### Stage 1. The new store

The new tables are added beside the old ones. The old tables stay until stage 4, because a type that has not moved still uses them.

| Package | What | Plan sections | Touches | Done when | Size |
| --- | --- | --- | --- | --- | --- |
| WP-10 | **Done on 2026-11-28.** The tables: `sessions`, `runs`, `run_events`, `run_changes`, `artifacts`, the derived `messages` and `message_artifacts`, the search tables, and the new `drafts` and `draft_artifacts`. One migration, which first renames today's `messages`, `drafts`, `title_search` and `message_search` to `legacy_…` ([decided on 2026-11-28](#decided-on-2026-11-28), row 9); the old stores' SQL follows the new names. | [Storage schema: Tables](../storage-schema.md#tables) | `database.py`, the five per-type stores, `store_common.py`, `history.py`, `tests/legacy_schema.py` | The schema's SQL loads; a migration test goes from today's schema to the new one, with the old sessions still readable. | L (was M) |
| WP-11 | **Done on 2026-11-28.** The run store: append an event, read a session's log from a sequence, read pages from the end, close unfinished runs. | [How it is written](../storage-schema.md#how-it-is-written), [How it is read](../storage-schema.md#how-it-is-read) | New `run_store.py` | Tests for order, `sequence`, `generation`, paging and the restart rule. D13's figures hold on the same machine. | M |
| WP-12 | **Done on 2026-11-28.** The artifact store: the folder, the digest, the handle, keeping an untaken artifact a day. | [`artifacts`](../storage-schema.md#artifacts) | New `artifact_store.py` | Tests for write, read, removal with a session, and the one-day rule. | M |
| WP-13 | **Done on 2026-11-28.** The settings tables, the descriptors and the layering rule. No dialog yet. | [Settings storage](../decisions/settings-storage.md#the-layering-rule), [Settings inventory](../settings-inventory.md), [Storage schema: Settings](../storage-schema.md#settings) | New `settings_store.py` | Tests for each layer, each way of combining, validation by descriptor, and a change notice. | L |
| WP-14 | **Done on 2026-11-28.** The derived rows: `messages`, the "current" mark and the search entries built from the log, in the same transaction as the event. | [`messages` and `message_artifacts`](../storage-schema.md#messages-and-message_artifacts), [Search](../storage-schema.md#search) | `run_store.py` | Rebuilding the derived rows from the log gives the same rows. | M |

WP-12 and WP-13 are independent of WP-11 and of each other.

### Stage 2. The engine interface, in process

The interface has the shape of the [protocol's](../engine-protocol.md) calls from the first day, so that step 1b adds a socket and changes no view.

| Package | What | Plan sections | Touches | Done when | Size |
| --- | --- | --- | --- | --- | --- |
| WP-20 | **Done on 2026-11-28.** The records: AG-UI events, the envelope, A2A tasks, states and parts, as plain records. The vendored AG-UI schema, checked with `jsonschema`. | [The inside view](../engine-protocol.md#the-inside-view-ag-ui-events), [The outside view](../engine-protocol.md#the-outside-view-a-run-as-an-a2a-task), [Divergence register](../engine-protocol.md#divergence-register) | New `engine/events.py`, `engine/records.py`, `engine/schema/` | Every event in the nine walk-throughs is built and passes the schema. | M |
| WP-21 | **Done on 2026-11-28.** The runtime: starts and stops `AppContext`, the stores and the engine with no window. | [Runtime](../architecture.md#runtime) | New `runtime.py`; `main.py` uses it | The window starts through the runtime. A test starts and stops it with no display. | S |
| WP-22 | The engine: start a run, write its events, follow a run live, join late, send to a run, stop it, answer an interrupt, close runs left open by a restart. One run kind for tests only. | [Sending](../engine-protocol.md#sending-start-steer-answer), [Following a run](../engine-protocol.md#following-a-run), [Rules for the daemon, as writer](../engine-protocol.md#rules-for-the-daemon-as-writer), [Approvals and questions](../engine-protocol.md#approvals-and-questions) | New `engine/engine.py`, `engine/run.py` | Walk-throughs 8 and 9 pass as tests with the test run kind. **Done on 2026-11-28.** | L |
| WP-23 | The reader: turns a stream of events into what a view draws, with no widgets. One for live and for replay. | [Rules for a client, as reader](../engine-protocol.md#rules-for-a-client-as-reader) | New `engine/reader.py` | A test replays a stored run and a live run to the same result. **Done on 2026-11-28.** | M |
| WP-24 | The timeline widget: a list view over a reader, newest part first, filled backwards, keeping its place. | [Conductor: UI](../conductor.md#ui), [D16](../experiments/d16/results.md) | New `widgets/timeline.py` | A test fills 2,000 turns and the place does not move. D16's four findings are each handled or noted. **Done on 2026-11-28.** | L |

### Stage 3. The types move

In the decided order. Each package meets the [checklist](../decisions/re-architecture-scope.md#ra2-what-moved-onto-the-engine-means) for its type: a request record, a run kind, a view that draws only from events, the run store only, the old callback path gone, the old tests passing, new tests with no widgets.

| Package | Type | Walk-through | Touches | Size |
| --- | --- | --- | --- | --- |
| WP-30 | Decision | [3](../engine-protocol.md#3-a-decision) | `decision_run.py`, `decision_store.py`, `widgets/decision_*.py`. **Done on 2026-11-28.** | L |
| WP-31 | Image | [4](../engine-protocol.md#4-an-image-generation) | `image_run.py`, `image_store.py`, `widgets/image_*.py` | L |
| WP-32 | Comparison | [5](../engine-protocol.md#5-a-comparison) | `comparison.py`, `workspace_store.py`, `widgets/comparison_view.py` | L |
| WP-33 | Model-to-model conversation | [6](../engine-protocol.md#6-a-model-to-model-conversation) | `model_conversation.py`, `model_conversation_store.py`, `widgets/model_conversation_view.py` | L |
| WP-34 | Chat: the run kind. Streaming, thinking, knowledge sources, the tool playground. | [1](../engine-protocol.md#1-a-chat-turn-with-thinking), [2](../engine-protocol.md#2-a-chat-turn-whose-tool-call-the-user-answers) | `chat_controller.py`, `session.py`, `records.py` | L |
| WP-35 | Chat: the view as a reader, on the timeline widget. | | `tab.py`, `bubbles.py`, `widgets/message_list.py` | L |
| WP-36 | History, search and export on the new store. | [How it is read](../storage-schema.md#how-it-is-read) | `history.py`, `export.py`, `widgets/history_sidebar.py` | M |

**After WP-30, stop and look.** It is the first type through the whole stack. What it shows is written back into stages 1 and 2 before WP-31 starts.

Drafts are moved with each type: a draft's images become artifacts with no run.

#### What the first type showed

Written on 2026-11-28, after WP-30 and before WP-31, as the stop above asks. The decision type went through the whole stack, was reviewed independently, and one real decision was run against a host (`typesafe/jev-1.14` on OpenRouter). Each gap below was closed in the stack in WP-30, not worked around in the view, so the next four types start from it. The details are in the [specification](../engine-protocol.md#what-the-walks-found) ("Settled on 2026-11-28, when the first type moved") and the [source map](source-map.md#things-a-builder-trips-on).

| Layer | What fitted | What was missing, and what was done |
| --- | --- | --- |
| Stage 1: run store | The log, the derived rows, search entries, paging newest first. | **No way to write a draft.** `save_draft`, `get_draft`, `attach`, `delete_draft` were added. **A draft was consumed after the send, not with it:** `start_run(draft=, taken=)` now does it in the run's transaction. |
| Stage 1: artifacts | Bytes as files, artifacts with no run, removal with a session. | **A message could not name an artifact already stored.** It can now; one another session or draft holds is refused before any byte is written. |
| Stage 1: settings | The layering rule and allowed models applied to a request unchanged. | Nothing. |
| Stage 2: records | The request record and `check_request` held a decision with no change. | The send gained the draft it consumes, in the message's metadata. Walk-through 3 had an invented shape and was corrected to the real one. |
| Stage 2: engine | Start, cancel, the restart rule, the cancel hook reaching the HTTP request. | **Deleting a session under a working run** left a run writing into nothing: `delete_session` stops the runs first. **The engine titled every session its own way:** `RunKind.title`. **Views read the store directly:** `read_session`, `read_events`, `get_session`, `get_run` are engine calls. |
| Stage 2: run kind | `tool_call`, `tool_result`, `finish`, `fail`, `on_cancel` mapped one to one. | **A kind needs the application's services.** Kinds are made from the context when the runtime starts (`runtime.APP_KINDS`), and read bytes through `RunContext.read_artifact`. |
| Stage 2: reader | `fold`, `add_run`, `Follower` as written. | **A run with no events drew as running for ever** (a rejected run, a submitted run closed by a restart): the reader is told the task's state. `find`/`find_all` replace digging through trees by hand. |
| The view | The layout stayed; one drawing path for live and reopened. | Faults a view repeats unless told: catch every exception around a send; keep the editor insensitive while a session loads; look hosts up on a worker; claim the model for the whole run. |
| History, search, export | — | These move in WP-36. Until then `history.MOVED` names the moved kinds and the sidebar, search, rename, pin, delete, clear-all and export route by kind. A later type adds its name there. |

Three things the tests did not catch and other checks did:

- **A fault the builder's own suite run missed.** Clearing the history deleted the empty chat the window had just made, because the clear had moved to a worker and lost its place in the writer's queue. The independent test run found it. Anything that was queued on the writer in order must stay queued in order.
- **Tests that pass alone and fail under load.** Five so far, all the same shape: the test waits for an early event and asserts on a later one. Each type's tests are run beside busy loops before the package is done.
- **The walk-through proved the code against itself** once it had been rewritten to match. A real host's answer settled it. Each remaining type gets one real request after it moves.

Left open, for the packages named:

- **A rejected run's message** is in `run_changes` and nowhere a view reads, so a reopened session cannot show what a refused run asked. WP-36.
- **Old sessions of a moved kind** are hidden, not deleted, until WP-40.
- **The `decide` tool's `criteria`** is mapped to the form's instructions by a function in `decision_run.py`; conductor.md's schema and the form's question shape differ. The Conductor package.
- **The whole suite takes about six minutes** on this machine, a sixth of it the timeline waiting on Broadway's frames.

### Stage 4. Closing step 1

| Package | What | Plan sections | Done when | Size |
| --- | --- | --- | --- | --- |
| WP-40 | The upgrade: the backup file, the old session rows and per-type tables deleted, hosts, collections and keys kept. The old stores removed. | [The upgrade](../storage-schema.md#the-upgrade) | A test upgrades a 0.21.0 database. No module imports a removed store. | M |
| WP-41 | The warning on first start, naming the backup; the release notes and metainfo text. | [Releases partway](../decisions/re-architecture-scope.md#ra5-releases-partway) | The strings are translated in all 14 catalogues. | S |
| WP-42 | The Preferences dialog, built from the descriptors. | [Settings](../architecture.md#settings) | Each setting in the inventory that has a use so far is shown and saved. | L |
| WP-43 | Window state: size, maximized, sidebar width and whether it is shown. | [Settings storage](../decisions/settings-storage.md) | Restored on start. | S |
| WP-44 | The checklist walked for all five types, on paper and in tests. | [RA2](../decisions/re-architecture-scope.md#ra2-what-moved-onto-the-engine-means) | Each point is met or its exception written down. | S |

WP-42 depends only on WP-13 and can be built any time after it.

## Step 1b: the daemon

| Package | What | Plan sections | Done when | Size |
| --- | --- | --- | --- | --- |
| WP-50 | The socket: framing, opening a connection, streams, errors, who may connect. Server and client halves. | [Transport](../engine-protocol.md#transport) | Two processes talk in a test. The messages pass the A2A and AG-UI schemas. | L |
| WP-51 | `tureen daemon`: the lock, starting on demand, the listener only while in use, about 30 seconds' grace, not dumpable, the journal or a file. | [The daemon's life](../decisions/process-model.md#pm7-the-daemons-life), [Present how](../decisions/process-model.md#pm4-attach-if-present-embed-if-not-present-how) | A test starts it, connects, disconnects and sees it exit. A second daemon refuses to start. | L |
| WP-52 | The client: the same interface as the in-process engine, over the socket. | [The hand-off interface](../decisions/process-model.md#pm6-the-hand-off-interface) | Stage 2's engine tests pass against the client. | M |
| WP-53 | Tureen's own calls for sessions, history, drafts and artifacts. | [Tureen's own calls](../engine-protocol.md#tureens-own-calls) | The window's history and tabs work with no database connection. | L |
| WP-54 | Calls for hosts, models and credentials. | The same | The host and model managers work with no database connection. | L |
| WP-55 | Calls for knowledge: collections, imports, sources. | The same | The knowledge section works with no database connection. | L |
| WP-56 | The window as a client. `AppContext` is no longer built in the window's process. A test fails if a view module imports a store. | [Process model](../decisions/process-model.md#the-decision) | The app runs with the daemon as a separate process. | M |
| WP-57 | A new version takes over: the old daemon exits and a run in progress is closed as interrupted. | [PM7](../decisions/process-model.md#pm7-the-daemons-life) | A test starts an old daemon, then a new client, and reads the interrupted run. | M |
| WP-58 | The measurements: D5 in full, the 3 s probe, a session over the real socket, drawing on a real display. | [Open questions: D5](../open-questions-before-development.md) | The results are in `experiments/` and on the D5 row. | S |

The calls of WP-53 to WP-55 were written on 2026-11-28, as a draft to be reviewed: [the calls, written out](../engine-protocol.md#the-calls-written-out). Each package builds to them, writes a JSON Schema for each record, and names the functions the window still hands to the core's worker pools, which that pass could not list in full.

## Steps 2 to 8, in outline

Not yet cut into packages.

| Step | What | Plan | Needs deciding first |
| --- | --- | --- | --- |
| 2 | Tool types, the registry, policy, the Tureen tools | [Conductor phase 1](../conductor.md#phases) | Nothing |
| 3 | Direct commands | [Command line](../tureen-cli.md#phases) | D11's cases with no session, if commands are to work there |
| 4 | The agent loop, the Agents section, approvals, notifications | [Conductor](../conductor.md#phases), [GNOME phase 1](../gnome-desktop-integration.md#phases) | Nothing |
| 5 | The MCP server | [MCP server](../mcp-server.md#phases) | Nothing |
| 6 | The MCP client | [MCP client](../mcp-client.md#phases) | Nothing |
| 7 | OS tools: files and shell | [OS agent](../os-agent-computer-tools-use.md#phases) | ~~C31, C33, and Landlock with the network on.~~ [Decided on 2026-11-28](../decisions/containment-and-flatpak.md#decided-on-2026-11-28-after-d15). Before it is built: a measurement of what hiding `/var/snap` breaks, of a real pnpm tree under merged binds, and of the git tool's second profile through `flatpak-spawn --host`. |
| 8 | The search provider, D-Bus actions, quick ask | [GNOME phases 2 and 3](../gnome-desktop-integration.md#phases) | Nothing |

## Gates before a release

- The x86 Ubuntu and Fedora repeats of the sandbox measurements.
- D12.
- The checks each plan lists under "Checking".
- The last release of the old line, which announces the upgrade and offers an export.

## Decided on 2026-11-28

| | Question | Decided |
| --- | --- | --- |
| 1 | One package at a time, or independent packages in parallel? | **One at a time.** |
| 2 | Who commits? | **The lead session,** on `agentic-architecture`, one commit for each package, after its own checks pass. This replaces the earlier rule that the user commits. |
| 3 | Is the branch pushed? | **No.** Commits stay local; the user pushes. |
| 4 | An attribution line on commits? | **No.** How the code was written is disclosed in the README. |
| 5 | Where does the engine's code live? | **`src/engine/`** for the interface, events, runs and reader. `src/agent/` later, for the loop. |
| 6 | Are the old tables kept beside the new until stage 4? | **Yes.** |
| 7 | One timeline widget for all five types? | **No. The reader is shared by all five.** The widget is shared by chat, model-to-model conversation and, later, agent runs. Decision, image and comparison keep their layouts. |
| 8 | Which model does what? | **Mythos 5.2 orchestrates and reviews. Opus 5.5 subagents build and run the test suites.** |
| 9 | Four new tables have the names of tables the app uses today (`messages`, `drafts`, `title_search`, `message_search`), so they cannot sit beside them. Found while reading for WP-10. | **The old four are renamed out of the way now,** to `legacy_messages`, `legacy_drafts`, `legacy_title_search` and `legacy_message_search`, in WP-10's migration. They are kept, as the old tables are, until stage 4 drops them. The new tables have their final names and shape from the first day. `chats` keeps its name: `sessions` is new and does not collide. The prefix `legacy_` is the lead's choice. |

## Still open in this plan

1. The packages themselves, their order and their "done" tests have not been gone through one by one. Steps 2 to 8 are not yet cut into packages; that follows the review of [Tureen's own calls](../engine-protocol.md#tureens-own-calls), written on 2026-11-28.
2. The wording of the README's statement on how the code was written. Decided on 2026-11-28: the lead drafts it after the user has read Flathub's policy, the user edits it, and it is committed as a small package of its own.
3. The stop after WP-30, and the calls of WP-53 to WP-55 being written at the start of each package, are my choices and were not asked.
