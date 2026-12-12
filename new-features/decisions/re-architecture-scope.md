# Decision: how far the re-architecture goes first

Opened on 2026-11-27. **Decided on 2026-11-27: every existing interaction type moves onto the engine in the initial re-architecture, before any new feature.** Listed as A4 in [Open questions](../open-questions-before-development.md). What the re-architecture is, and why, is in [the overview](../architecture.md#re-architecting-the-existing-app). This page holds the decision, how it was reached, and what is still open inside it. The other pages are listed in [Decisions](README.md).

**One project.** The re-architecture is step 1 of the [build order](../architecture.md#build-order) and the largest single piece of work in these plans. Its scope sets how long before anything new is visible.

## The question

The existing app moves onto the same engine as the new features: a chat turn, a comparison, a model-to-model conversation, a decision and an image generation each become a run. Does all of that happen before any new feature is built, or do some interaction types move first, with new features built beside the rest?

That the re-architecture happens is not in question. It is a [ground rule](../architecture.md#ground-rules), and its cost in time is accepted.

## What rests on it

- When the first new thing can be used: a command, a Conductor tab.
- How much working code is changed at once, and how much of the app is half one way and half the other at any moment.
- Whether a release can be made partway.
- The order of everything in the [build order](../architecture.md#build-order) after step 1.

## The decision

**Decided on 2026-11-27: every interaction type in the initial re-architecture.** A chat turn, a comparison, a model-to-model conversation, a decision and an image generation all become runs on the engine before any new feature is built. It is the first of the orders in [RA4](#ra4-the-orders-on-offer), "everything first".

What follows from it:

| Matter | After the decision |
| --- | --- |
| The build order | Step 1 as the [overview](../architecture.md#build-order) already has it: the interface, then every tab moved onto it. Nothing new is built beside a tab that has not moved. |
| The process model | Fits as decided: the protocol in process first, every tab on it, then the daemon. |
| The interface | Is proved against all five existing types before anything is built on it. The risk RA4 named, an interface designed against old features only, is met in part by the [specification](../engine-protocol.md#walk-throughs), which was also walked through an agent run with an approval, a late joiner and a restart. |
| The thin slice's command (C45) | Does not arise. No command is built until every tab has moved, so none has to run beside a window whose in-process engine holds the lock. Where the daemon falls is still proposed: straight after step 1. |
| The cost | The longest wait before anything new is visible. Accepted: there is no deadline. |

Not decided with it, and still open:

- **The order among the five** (since decided). The overview says one type at a time, each behind the existing tests, starting with decisions and images. Whether chat, the hardest, goes last is tied to RA3. **Decided on 2026-11-27:** decision, image, comparison, model-to-model conversation, chat.
- **What happens to stored messages** ([RA3](#ra3-what-happens-to-stored-messages), C58). **Decided later on 2026-11-27: the event log is the record, and `messages` is derived from it.**
- **Releases partway** ([RA5](#ra5-releases-partway)): whether a release may go out with some types moved and some not.

## The decision in parts

A first analysis, written before the decision and not yet discussed. See [what is new and what is not](README.md#what-a-page-holds).

### RA1. What there is to move

From the source today. Line counts are of the controller modules only and are a rough guide to size; they leave out the views and the stores.

| Interaction type | Controller code | Lines | Note from the overview |
| --- | --- | --- | --- |
| Decision | `decision.py`, `decision_run.py` | 305, 185 | Closest to the run shape already. |
| Image | `image_generation.py`, `image_run.py` | 257, 186 | The same. |
| Chat | `chat_controller.py` | 463 | `send` needs a `ComposerInput` and a draft controller from a view. |
| Comparison | `comparison.py`, and `widgets/comparison_view.py` | 126, plus the widget | Orchestration is split between the module and the widget. |
| Model-to-model conversation | `model_conversation.py` | 314 | |

Around them: `request_runner.py` (80 lines) and `app_context.py` (49) are already free of GTK. The test suite has 56 files, and `tests/test_architecture.py` keeps a list of modules that must stay headless.

### RA2. What "moved onto the engine" means

Without a definition, "decisions are done" can mean anything. A checklist for one interaction type, to be corrected:

1. A plain request record exists for it, which the view fills in and which can be written as JSON.
2. The engine validates the record and runs it as a run kind.
3. The run produces only the shared events, and the view draws only from events.
4. The run and its steps are stored through the one run store. The type's own store holds only what is particular to it.
5. The old controller's callback path into the view is gone, not kept beside the new one.
6. The existing tests for the type pass, and new tests drive it through the engine interface with no widgets.
7. The module is in the headless list.
8. The same run can be started from a tool (`decide`, `generate_image`, `generate_text`) with no adapter.

Point 8 is the test that the work did what it was for. Point 4 depends on RA3.

This checklist can't be finished before the [engine interface](engine-interface-and-protocol.md) is written down, which is why this decision comes after that one.

### RA3. What happens to stored messages

The overview says "runs and steps are stored one way; the per-type stores hold only what is particular to the type". For new kinds of run that is clear. For chats it leaves a large question open.

Today a chat's content is rows in `messages`, with full-text indexes over titles and messages that the history search uses and the search provider is planned to use. Exports read them. If a chat turn becomes a run with a numbered event log:

| Option | What it means | For | Against |
| --- | --- | --- | --- |
| **The event log is the record; messages are derived from it** | A chat is its runs. The `messages` table becomes a view or a cache built from events, and existing chats are migrated into events. | One source of truth, as the overview intends. Rejoin, replay and export work the same for every type. | A migration of every stored conversation. Search, export and collections code all change. The riskiest single step in the plans. |
| **Messages stay the record; the log is kept beside them for runs** | A chat turn writes its message as now and also a run record. Old chats are untouched. | No migration. Search and export unchanged. | Two records of one conversation that must agree. "Stored one way" is not true for chat. |
| **Messages stay for chat; only new run kinds use the log** | Chat's storage is not re-architected; its controller is. | The least change to data. | Chat is the exception for ever, and anything built on the log (rejoining a run, a daemon serving the window) needs a special case for the most used type. |

**Decided on 2026-11-27 (C58): the first option. The event log is the record; `messages` is derived from it.** **Old sessions are not migrated: the new store starts fresh** (decided the same day). Tureen has always been in development, with few users.

What the decision means, and what it leaves:

| Matter | Standing |
| --- | --- |
| The record | A session is its runs, and a run is its numbered log of AG-UI events, as the [specification](../engine-protocol.md#numbering-sequence) stores them. Nothing else is the truth about what was said. |
| `messages` | Kept, as a table built from the log and rebuildable from it. Search, export and history may go on reading it. The engine is its only writer. |
| It is not only chat | Read from the source on 2026-11-27: `decision_runs`, `image_runs` and `model_conversation_runs` all join to `messages` by `uid`, and the search index (`message_search`), export and history read it. So this is the stored content of every interaction type. |
| Existing sessions | **Not migrated; start fresh** (decided on 2026-11-27). Sessions stored before the re-architecture are not carried into the new store, so no events are invented for old turns and no session has a history that begins with a snapshot. Every session in the new store has a complete log. |
| What starting fresh covers | **Decided on 2026-11-27: sessions only.** Hosts, knowledge collections and their indexes, and keys in the keyring are kept. None of them is a session, and re-indexing a collection is slow. The old session rows are deleted at the upgrade (decided the same day). Still open: whether the app says so once when it is first started after the change. The rebrand to Tureen is the precedent for dropping data: no migration, old data deleted. |
| Deleting a session | **Decided on 2026-11-27: it removes the session's log.** Append-only is a rule within a session. Deleting a session deletes its log, its derived rows, its artifacts and its search entries together. No tombstone is kept. |
| Which messages are current | **Decided on 2026-11-27: the "current" rule, from the start.** The log keeps everything that was sent and received. The derived table marks which messages are current. A run whose messages replace earlier ones makes its own current and the earlier ones not. The request record names what it replaces, so the choice is in the log and the table can be rebuilt from it. Used first by retries in a model-to-model conversation, where several attempts at a turn exist and one is shown. Only current messages are sent to a model, and search and export read current messages only. **Noted on 2026-12-11:** as built, export included replaced turns. Decided that day: the Markdown export has current turns only and the JSON export keeps everything, and a chat hides a replaced turn with a way to see it ([WP-225](../development/step-9.md#wp-225-replaced-turns-in-the-chat-and-the-export)). |
| Regenerating, editing, branching | **Decided on 2026-11-27: later features, needing no storage change.** Tureen has none of them today. Regenerating a reply and editing a past message would each be a new run that supersedes, under the rule above. Branching, where both versions stay live, is larger and is not designed now; the rule does not block it. |
| What is not in the log | Renaming or pinning a session and changing its settings are not events of a run. They stay ordinary updates on the session. |
| What rewrites `messages` today | Read from the source on 2026-11-27, correcting an earlier line here that said editing and regenerating rewrite rows: Tureen has neither. What exists: a reply growing as it streams (`update_message`); the whole list saved and its tail deleted (`save_messages`, a way of saving and not a feature); a mock tool result changed before it is sent; numbered attempts at a conversation's turn (`model_conversation_attempts`); an unsent attempt's empty message deleted; runs left running by a crash marked interrupted. Each maps onto the log without a new idea: nothing is logged before it is sent, and a draft is not history. |
| The schema as a whole | **Decided on 2026-11-27: whatever schema is best for the re-architected app.** It is designed for the new store, not adapted from today's tables; starting fresh makes that possible. |
| The per-type run tables | **Decided on 2026-11-27: they go entirely.** `decision_runs`, `image_runs`, `model_conversation_runs`, `model_conversation_attempts`, `comparison_targets` and `message_images` are replaced by one runs table, the event log, an artifacts table and the derived `messages`. Read from their schemas, every column is one of four things with a home there: what was asked (the request record, echoed on the run's first event); where the run stands (its state, error and timestamps); what came back (result events and artifacts); and the order of runs. A conversation's `next_turn` and its attempts are read from the log's steps, with the current mark saying which attempt is shown. If a list later proves slow, a derived table is added for it then, rebuildable from the log like `messages`. |
| The derived `messages` | **Decided on 2026-11-27: lean.** It holds what search, export and a model's context need: role, text, tool calls, which run, and the current mark. A tab opening a session replays the log through the same reader it uses live, so there is one way to draw a turn. |
| Run order | **Decided on 2026-11-27:** an ordinal on the runs table, for each session. It replaces `position`, which the decision and image tabs depend on. |
| What stays | Drafts (`drafts`, `draft_images`): unsent input is not history and is never logged. (Decided later the same day: a draft's images become artifacts with no run, and `draft_images` goes; old drafts are dropped at the upgrade.) Session settings on the session (`model`, `system_prompt`, `host_id`, `options`): the defaults for the next request, not a record of a past one; with [Settings storage](settings-storage.md). The title and message search indexes, built from the derived table. |
| What the old tables guaranteed | Their unique indexes ensured one running attempt in a conversation, one completed attempt for a turn, and one run at a position. **Decided on 2026-11-27:** these become the engine's to keep, as the only writer, and a partial index on the runs table backs the important ones. |
| Names | The shared tables are not called `conductor_runs` and the like, since they hold every type's runs. **Decided on 2026-11-27:** `runs`, `run_events`, `artifacts`. |

**New on 2026-11-27, before the decision.** The [engine protocol](engine-interface-and-protocol.md) is decided, and the events of the log are AG-UI's. That gives the first option a known target: a stored chat turn is a `RUN_STARTED`, the messages, and a `RUN_FINISHED`, and AG-UI allows a stored stream to be compacted into snapshots, so an old chat need not be invented event by event. AG-UI also has a discipline for reading old shapes (translate, never invent, warn on loss) that is an alternative to migrating at all. Neither settles the choice.

It has an id of its own in [Open questions](../open-questions-before-development.md) since the decision: C58. It bears on the work more than the choice of order does: under the first option, moving chat is a data migration as well as a code change, and is a reason to move chat last.

It also bears on naming: tables for every type's runs should not be called `conductor_runs` (the names are decided in the table above). See [Sections, names and where tools run](sections-names-and-tools.md#ui1-what-can-wait-and-what-must-not-be-assumed).

### RA4. The orders on offer

| Order | What it proves early | When something new is usable | Risk |
| --- | --- | --- | --- |
| **Everything first.** All five types, then new features. **Chosen on 2026-11-27.** | That the interface fits every existing type before anything is built on it. | Last. | A long stretch with nothing new to show, and the interface designed against old features only. |
| **Decisions and images first, Conductor alongside.** Chat, comparison and conversation move later. | The interface against two existing types and one new consumer at once. | Sooner. | The interface is fixed before chat, the hardest type, has been through it. The app has two ways of doing things for longer. |
| **One thin slice first.** One type (decision) all the way: request record, run, events, storage, view as reader, and `tureen decide` on the command line. Then the rest in either order. | The whole stack end to end, including a second frontend, on the smallest case. | A command works early; the rest follows. | The slice may be too easy to show the hard problems (streaming text, attachments, long conversations). |
| **The hardest first.** Chat first. | That the interface survives streaming, steering, attachments and stored history. | Later than the slice. | The largest change to the most used code comes first, before the pattern is practised. |

**A constraint new on 2026-11-27,** which the decision removes, since no command is built before every tab has moved. The [process model](process-model.md) is decided: one engine, always, and a command is a client of the daemon. The daemon comes after every tab is on the interface. So a command built before that, such as the thin slice's `tureen decide`, can't run beside an open window, whose in-process engine holds the lock. Either the slice's command runs only with the window closed until the daemon exists, or the daemon is brought forward to follow the slice. Not yet discussed (C45).

A blend that the overview's own build order suggests: the thin slice with decisions, then images, then the tools layer and direct commands (steps 2 and 3), then chat with what was learned, with comparison and conversation after it. The build order puts commands before the agent loop "on purpose", as the cheapest way to find what is wrong with the tool layer; the same argument puts one slice before five.

### RA5. Releases partway

Moving one type at a time means the app spends a while with some types on the engine and some not. Questions:

- Can a release go out in that state? The overview's "each behind the existing tests" implies yes: no behaviour changes, so the user sees nothing.
- Is there a point where the old and new paths for the same type exist together, behind a switch? RA2's point 5 says no: a type moves and the old path goes. That keeps the code honest and makes each move larger.
- Database migrations are one way only. If RA3's first option is chosen, a release that migrates chats can't be followed by a return to the older version. Since the decision not to migrate sessions (2026-11-27), the point is simpler: the release that starts the new store is the one after which old sessions are gone.

**Decided on 2026-11-27: the re-architected version is released as a major version upgrade, with a warning to anyone who may be using Tureen.** The warning says what the upgrade does: sessions from earlier versions are not carried over, while hosts, collections and keys are.

What that settles here, and what it leaves:

| Matter | Standing |
| --- | --- |
| The release that starts the new store | A major version. Decided on 2026-11-27: nothing of the re-architecture is released before it; the work is on a branch and the old line gets fixes only. Its number is decided at release; today's is 0.21.0. |
| Telling the user | Decided: they are warned. Decided on 2026-11-27: in the release notes, in the metainfo's release description, and once in the app on first start, naming the backup file; and the last release of the old line says the next one is coming and offers to export sessions. Before that, where was **proposed, not yet discussed**: in the release notes and the metainfo's release description, which GNOME Software shows before an update, and once in the app on its first start after the upgrade. |
| Releases partway | **My reading, not yet discussed:** the move is still made one type at a time in development, in the decided order, but nothing of it is released until all five have moved, so the first release users see is the major one. A fix to the current version can still be released from the old code meanwhile. |
| The old session rows | **Decided on 2026-11-27: deleted at the upgrade.** The upgrade's own backup file still holds them. Decided the same day: the backup is kept, and the warning names it and where it is ([Storage schema](../storage-schema.md#the-upgrade)). Old drafts are deleted too. |

### RA6. Work that waits on nothing

The overview's list of smaller items is needed under every answer here and under every option on every other page: the busy timeout and a two-process write test, a GdkPixbuf image converter with no display, `app.` actions, one answer for "is this model busy" from `services.models`, and moving the rest of comparison out of its widget. They are listed here because they are separable, not because anything should start: the plans are still being revised, and there is no deadline.

## Evidence

| Have | From |
| --- | --- |
| The inventory of what today's structure puts in the way. | [Re-architecting the existing app](../architecture.md#re-architecting-the-existing-app) |
| goose's account of two integration paths and why it removed one. | [What other projects did](../architecture.md#what-other-projects-did) |
| Newelle's three paths that run tools. | [Reference projects](../references.md) |

| Missing | Id |
| --- | --- |
| The full shapes of Tureen's own calls (sessions, hosts, models, collections, settings), written as each store is moved. The run side is written: the [specification](../engine-protocol.md). | [Tureen's own calls](../engine-protocol.md#tureens-own-calls) |
| A reading of each view for how much orchestration it holds. The overview names `comparison_view.py`, `model_manager.py`, `host_manager.py` and `TureenWindow.is_model_busy`. | None yet |
| A full list of what reads and writes `messages` today. A first look found the three run stores, `store_common.py`, the search index, history and export. | RA3; C58 |

## Still open

Nothing here reopens the decision. Answered on 2026-11-27 and no longer here: the event log is the record and `messages` is derived (C58); old sessions are not migrated; deleting a session removes its log; the derived table marks which messages are current; regenerating, editing and branching are later features; starting fresh covers sessions only, and hosts, collections and keys are kept; the order is decision, image, comparison, conversation, chat; the per-type run tables go, `messages` is lean, and runs are ordered by an ordinal in their session; the shared tables are `runs`, `run_events` and `artifacts`; the re-architected version is a major version upgrade, with a warning; the old session rows are deleted at the upgrade.

Answered on 2026-11-27, and no longer open: one release, when every type has moved; where the warning is shown; the daemon straight after step 1 (C45); the artifact folder's layout (S11).

1. Drawing a replayed session in GTK. **Measured on 2026-11-28 by a subagent, as [D16](../experiments/d16/results.md),** with plain labels and no real display: a whole 2,000-turn session takes 3.1 s in a list view, and the newest 30 turns about 0.6 s. Still to do: the same with real rows on a real display.
2. RA2's checklist of what "moved onto the engine" means, to be corrected against the specification.
3. The version's number: at release.
4. ~~An export of old sessions in the last release of the old line: what form it takes.~~ **Decided on 2026-11-28:** one button exports every session as a Markdown file and a JSON file, images beside them, into a folder the user chooses, through the existing `src/export.py`. Nothing reads them back; the upgrade's backup file remains as well. It is built on the old line, not on the branch.

## Next steps

1. List everything that reads and writes `messages`, and design the derived table (C58 is decided: the log is the record; old sessions are not migrated).
2. Correct RA2's checklist, and walk a decision and a chat turn through it on paper, beside the specification's walk-throughs.
3. Go through what is still marked proposed in the [storage schema](../storage-schema.md).

## Related

- [Engine interface and protocol](engine-interface-and-protocol.md): what the tabs move onto.
- [Process model](process-model.md): decided, a daemon. The re-architecture is step 1 of its route, and the daemon is the step after.
- [Sections, names and where tools run](sections-names-and-tools.md): names in storage.
- [Conductor: Storage](../conductor.md#storage): the run tables as first designed.
