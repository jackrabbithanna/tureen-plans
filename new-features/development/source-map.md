# Source map

Where today's code sits, and which part of the [development plan](README.md) changes it.

Made on 2026-11-28 from the source at version 0.21.0, by a script that read each module's imports. Line counts are a rough guide to size. Check a module again before relying on a line here: the source moves as packages land.

## Size

| | Files | Lines |
| --- | --- | --- |
| `src/` | 87 Python modules | about 21,600 |
| `tests/` | 53 files | about 18,100 |

## The layers today

The app already has a core with no widgets. `tests/test_architecture.py` keeps the list (`HEADLESS`) and fails if one of those modules imports Gtk, Adw or Gdk.

| Layer | Modules | Imports GTK widgets | Fate |
| --- | --- | --- | --- |
| Entry | `main.py`, `startup.py`, `window.py` | yes | Kept. The window becomes a client. |
| Context | `app_context.py`, `services.py`, `context.py` | no | Kept. It becomes the inside of the runtime. |
| Providers | `providers/` (12 modules) | no (`Soup`, `Gio`, `GLib` only) | Unchanged. |
| Request | `request_runner.py`, `session.py`, `records.py`, `structured.py`, `tool_calling.py` | no (`session.py` opens one dialog lazily) | `request_runner.py` kept. `session.py` and `records.py` are reshaped as request records. |
| Controllers | `chat_controller.py`, `comparison.py`, `model_conversation.py`, `decision_run.py`, `image_run.py`, `decision.py`, `image_generation.py` | no | Each becomes a run kind. The callbacks into views go. |
| Stores | `storage.py`, `database.py`, `connections.py`, `writer.py`, `store_common.py`, `history.py`, `library_repository.py` | no | Kept and extended. |
| Per-type stores | `chat_store.py`, `decision_store.py`, `image_store.py`, `model_conversation_store.py`, `workspace_store.py` | no | Replaced by the run store. |
| Knowledge | `knowledge.py`, `knowledge_store.py`, `collections_store.py`, `web_store.py`, `web_import.py`, `vectors.py` | no | Unchanged in step 1. Reached through calls in step 1b. |
| Other core | `credentials.py`, `drafts.py`, `export.py`, `model_summary.py` | no (`export.py` opens one dialog lazily) | Kept. `export.py` reads the new store. |
| Views | `tab.py`, `bubbles.py`, `markdown_view.py`, `math_render.py`, `host_manager.py`, `model_manager.py`, `image_files.py`, `widgets/` (27 modules) | yes | Each tab's view becomes a reader of events. |

## What the core depends on that a daemon must supply

| Need | Where it shows | Lines |
| --- | --- | --- |
| A GLib main loop | `request_runner.py` hands chunks back with `GLib.timeout_add` and finishes with `GLib.idle_add`. Fifteen core modules use `GLib.idle_add`. | |
| `Gio.Cancellable` | `session.py` (`RequestState`), every provider call | |
| libsoup | `providers/transport.py`, `providers/ollama.py`, `providers/openai.py`, `web_import.py` | |
| libsecret | `credentials.py` | 80 |
| One writer thread | `writer.py` (`OrderedWriter`), used by `storage.py` | 78 |
| Worker pools | `services.py` (`WorkerPool`, `ModelUseRegistry`, the model catalogue) | 274 |

None of these needs a display. The daemon runs a `GLib.MainLoop`, as the [overview](../architecture.md#runtime) says.

## The five interaction types

In the decided order of the move.

| Type | Controller | Store | View | Tests |
| --- | --- | --- | --- | --- |
| Decision | `decision.py` (305), `decision_run.py` (185) | `decision_store.py` (106) | `widgets/decision_view.py` (490), `decision_form.py` (400), `decision_answers.py` (318), `decision_images.py` (140) | `test_decision*.py` (5 files) |
| Image | `image_generation.py` (257), `image_run.py` (186) | `image_store.py` (154) | `widgets/image_view.py` (452), `image_results.py` (195), `image_settings.py` (113) | `test_image_*.py` (5 files) |
| Comparison | `comparison.py` (126) and part of the widget | `workspace_store.py` (199) | `widgets/comparison_view.py` (360) | `test_workspace.py` |
| Model-to-model conversation | `model_conversation.py` (314) | `model_conversation_store.py` (108) | `widgets/model_conversation_view.py` (439) | `test_model_conversation.py` |
| Chat | `chat_controller.py` (463), `session.py` (259) | `chat_store.py` (275) | `tab.py` (481), `bubbles.py` (250), `widgets/message_list.py` (167), `chat_input.py` (601), `options_panel.py` (524) | `test_chat_controller.py`, `test_session.py`, `test_ui.py`, `test_tools.py` |

Shared by all five: `request_runner.py`, `records.py`, `drafts.py`, `widgets/model_target.py`, `widgets/chat_input.py`.

## Who touches the database

Only the store modules run SQL. `tests/test_architecture.py` enforces it.

| Module | SQL statements | Tables it owns |
| --- | --- | --- |
| `knowledge_store.py` | 54 | Collections' documents and chunks |
| `workspace_store.py` | 41 | Comparison targets, workspace sessions |
| `model_conversation_store.py` | 36 | Conversation runs and attempts |
| `chat_store.py` | 31 | Sessions and `messages` |
| `collections_store.py` | 28 | Collections |
| `image_store.py`, `web_store.py` | 16 each | Image runs; web sources |
| `vectors.py` | 15 | Vector tables |
| `decision_store.py` | 13 | Decision runs |
| `store_common.py` | 11 | Shared helpers |
| `database.py` | 8 | Schema and migrations |
| `history.py` | 5 | The sidebar's queries |
| `connections.py` | 3 | Opening connections; `BUSY_TIMEOUT_MS` is 5000 since WP-02 (2026-11-28) |

Views reach the database through `ChatStorage` (`storage.py`), which they hold through `AppContext`. In step 1b every one of those reads becomes a call ([C44](../decisions/engine-interface-and-protocol.md)).

## Where orchestration sits in widgets

These are the places the [overview](../architecture.md#re-architecting-the-existing-app) names. Each is moved by a groundwork package.

| Place | What is there |
| --- | --- |
| `widgets/comparison_view.py` | Was part of running a comparison. Since WP-05 (2026-11-28) `ComparisonController` in `comparison.py` runs it whole (`start`, `stop`, `request`, and callbacks `changed`, `started`, `chunk`, `target_finished`, `finished`, `failed`); the widget only draws. |
| `window.py` (`is_model_busy`) | Gone since WP-04 (2026-11-28). `services.models` (`ModelUseRegistry`) answers: a run claims its model from start to end (`claim`, the `ClaimedRequest` descriptor on the chat, decision and image controllers), and the knowledge service is a registered source.  |
| `widgets/decision_images.py` | Was the only image converter. Since WP-03 (2026-11-28) the converter is `image_convert.py`, headless. `image_files.py` (`reduced_png`, used by `knowledge.py`) still imports `reduced` from this widget module and must move before the daemon shrinks images. |
| `window.py` | Actions registered as `win.` actions. Since WP-06 (2026-11-28) `main.py` also has `app.` actions for each new tab and `app.open_session(s)`, which present the window and forward; with no window yet they wait in a queue until `_context_ready`. `TureenWindow.open_session(id)` opens a session of any kind. |

## Things a builder trips on

- **The runtime (WP-21, 2026-11-28) is `src/runtime.py`:** `Runtime(storage_dir, progress, credentials).start()` builds the `AppContext` (the only place that does; a test enforces it), then runs `runs.close_interrupted()` and `artifacts.sweep()` on the writer; `context`; `stop()` (cancel, wait for idle, shut down; idempotent; **waits with no deadline**, which the daemon package must bound); `run()`/`quit()` for a process with no window. Two comments mark where the engine is started and stopped. `StartupWindow` starts a `Runtime` on its thread; `TureenWindow(context=, runtime=)`; window tests build a `Runtime(temp).start()` and patch `src.runtime.AppContext`.

- **The engine's records (WP-20, 2026-11-28) are `src/engine/`:** `schema` (`validate_event`, AG-UI's vendored schema; 0.13 to 0.26 ms an event), `events` (a constructor for each AG-UI event Tureen emits, each checked when built; `envelope`/`parse_envelope`; `interrupt`, `resume_entry`; `run_input`, `forwarded_props`, `read_forwarded`; `token_usage`), `ordering` (`StreamOrder(thread_id, run_ids, message_ids).check(event)`, the writer's guard, one for each run), `records` (A2A states and records as plain dicts with `check`/`to_json`/`from_json`; `request_record`, `check_request`, `with_settings`; `read_send` telling start, steer and answer apart; part conversion). The store imports the engine's records; nothing in `engine/events.py`, `records.py`, `ordering.py` or `schema` imports a store. The store stamps `generation` into each change it keeps. **The nine walk-throughs are `tests/walkthroughs.py`**: build on them rather than writing event lists by hand.

- **Derived rows (WP-14, 2026-11-28).** `src/run_derived.py` `derive_run` is the one function from a run's log to its `messages`; `RunDatabase._append` calls `_derive` after `RUN_STARTED`, `TEXT_MESSAGE_END`, `TOOL_CALL_END`, `TOOL_CALL_RESULT`, `RUN_ERROR` and `SUBAGENT_ERROR`. A user's message comes from `RUN_STARTED.input.messages` (role `user`, with an `id`); a reply from its end event and the start row's `content`; a tool call goes on its `parentMessageId`; `name` is the event's `name` or its `SUBAGENT_STARTED`'s. **A run supersedes messages by naming their ids in `supersedes` in its request record** (read from `runs.request`); a retry is therefore a new run. A repeated `messageId` anywhere in the database is refused by the primary key, and the event with it: the engine must refuse it first. Also `rename_session`, `rebuild_session`, `rebuild_all`, `context_messages(session_id)`. `append_event` adds its artifacts' rows before the event. Each `_derive` reads its whole run's events again: fine for tens of calls, to be looked at if a run holds thousands of events.

- **Since WP-13 (2026-11-28) the database is at version 18** (`migrate_settings` in `src/settings_store.py`; `tests/legacy_schema.py` `remove_settings` undoes it). The settings store is `storage.db.settings`, a `SettingsDatabase`: `set`/`clear`/`rows`, `resolve(key, profile, session, recipe, request, yes)` giving `Resolved(value, layer)`, `resolve_all` (for a run's request record), `check_session`/`check_recipe`, `allowed_models`/`add_allowed_model`/`remove_allowed_model`/`is_allowed`, the role methods and `resolve_role`, `is_paid`/`set_paid`, `short_name`/`set_short_name`/`host_by_short_name`, `model_setting`, and `subscribe(callback)` for change notices (called on the writing thread). Descriptors: `src/settings_descriptors.py` (`Descriptor`, `Registry`, `validate`, the refusal exceptions, `PROFILES`, `LAYERS`); the limits and approval keys are declared in `src/settings_policy.py`, `default_model` in the store. **A feature declares its own keys when it is built** and adds them to the registry. `approval_rules`, `agent_folders`, `mcp_servers` are tables with no store yet. `sessions.settings` must have the decided shape (`request`, `overrides`, `allowedModels`, `roles`): `create_session` and `set_session_settings` refuse anything else. Provider classes have `is_paid`.

- **The artifact store (WP-12, 2026-11-28) is `storage.db.artifacts`, an `ArtifactDatabase` in `src/artifact_store.py`,** over `<data folder>/artifacts`. `write`/`writer` make an `ArtifactFile` (file written and synced); `add(file, session_id, run_id, conn=)` makes the row, in the caller's transaction when given `conn`; `RunDatabase.append_event(..., artifacts=[ArtifactFile])` puts rows in the event's transaction. `store`, `take`, `get`, `find(session, handle)`, `read(id, offset, length)`, `verify`, `remove`, `sweep()` (nothing calls it yet; WP-22 does). `artifact_url`/`parse_artifact_url`. `RunDatabase(connections, artifacts)` owns `delete_session` and `delete_draft`, which delete rows and then files. A handle needs a session when the row is made.

- **The run store (WP-11, 2026-11-28) is `storage.db.runs`, a `RunDatabase` in `src/run_store.py`.** Synchronous; callers put writes on the writer thread. `start_run`, `append_event(run_id, stretch_id, event, at, change=RunChange(...))`, `record_change(..., expected_generation=)`, `set_content`, `read_events(run_id, after)`, `read_session(session_id, limit, before)` (pages of whole runs from the end), `read_changes`, `runs_in_state`, `close_interrupted()` (the restart rule; nothing calls it yet, WP-22 does), and the function `replay(rows)`. Refusals: `SessionBusy`, `RunFinished`, `StaleGeneration`, `NotAStartEvent`. `_append` is where WP-14 adds the derived rows. The store keeps a caller's A2A change record as given and does not put `generation` in it; WP-20 decides who does. The restart rule writes `RUN_ERROR` with `code: "interrupted"` and an A2A `statusUpdate`; WP-20 aligns the shapes.

- **Since WP-10 (2026-11-28) the database is at version 17.** `messages`, `drafts`, `title_search` and `message_search` are the run store's new tables (`src/run_store.py`, `SCHEMA`). Today's four of those names are `legacy_messages`, `legacy_drafts`, `legacy_title_search`, `legacy_message_search`; every old store's SQL uses the `legacy_` names. Migrations for versions 2 to 16 run first and keep the old names.
- **`_init_db` only acts on a new database** (version 0).
- **A test cannot seed an old database by cutting `MIGRATIONS` short and then writing through today's stores:** the stores write `legacy_messages`, which does not exist before version 17. Build a current database, write, then downgrade with `tests/legacy_schema.py` (`remove_runs` undoes version 17).
- **A build from this branch upgrades whatever database it opens to version 17,** after which 0.21.0 refuses it. Agents never open the real one; a person trying the branch should use a copy or another data folder.

- **`src/meson.build` lists every Python file by hand.** A new module that is not listed is not installed. A new package needs its own source list and `install_data` block.
- **The engine (WP-22, 2026-11-28) is `src/engine/engine.py`,** reached as `runtime.engine`; `Runtime(..., kinds=(...))` gives it its run kinds before it re-arms waiting runs.
  - **Calls, plain records in and out:** `send(params, profile='tab')` (start, steer or answer), `get_task`, `list_tasks`, `cancel_task`, `pause`, `subscribe_events(params, deliver, closed, request_id)`, `subscribe_task`, `listen(deliver)` for list changes, `unsubscribe`. Errors are the classes in `engine/errors.py`, each with its code; a storage failure is `EngineFault` (-32603).
  - **A run kind** subclasses `RunKind` in `engine/run.py`: `name`, `tools(request)`, `run(context)`. It writes through `RunContext` (`emit`, the `Streamed` and `Subagent` helpers, `write_artifact`, `add_cancel_hook`, `take_steering`, `take_pause`, `stopped`) and returns `Finish`, `Ask`, `Pending` or `Fail`, or raises `Paused`. A kind keeps nothing between stretches: it is called again with the log. `Stopped` is raised by any write after a stop.
  - **Every stored event goes through one path:** order check, one job on the storage writer (event, its changes, its artifacts, the derived rows), then the feed. `RunDatabase.append_event(..., changes=, expected_generation=)` and `start_run(..., session=, changes=, artifacts=)` are each one transaction. A write waits while the writer works; it is refused only when the writer is in error or closed, or the engine is stopping.
  - **Readers** (`engine/feed.py`): each has its own queue and thread; one that falls 2,000 items behind is closed `slow` and joins again by number. `MainLoopReader` hands items to a GLib main loop. Close reasons: `finished`, `slow`, `unsubscribed`, `stopped`, `error`, `unclosed`. **On subscribing again a reader drops what it holds of anything still open.**
  - **Tests:** `tests/engine_kind.py` is the scripted kind; `EngineCase` and the `Hold`/gate helpers in `tests/test_engine.py` force interleavings. A test that asserts on what follows an event must wait on a gate the kind sets, not on "the start is stored": that flaked under load.
  - **Left for later:** `GetTask` with `currentGeneration`; nothing stops two processes on one data folder (WP-51); at most four runs work at once (`MAX_RUNNING`).
- **The reader (WP-23, 2026-11-28) is `src/engine/reader.py`,** headless.
  - **`RunReader(task_id, observer=)`**: `feed(sequence, event)`, `feed_item(envelope)`, `feed_rows(rows)` are one path; each returns the changes. `rejoin()` drops open text and returns the last number; `truncate(task_state)`, `fail(reason)`, `tree()`, `item(id)`; `gap` and `fault` say why it stopped taking.
  - **Items** have `id`, `kind`, `fields`, `children`: the run (`run:<task>`), stretches, messages, reasoning, tool calls, steps, subagents (their events nest under them), interrupts, activities. Ids come from the events' own ids, prefixed with the run's, so they are equal live and replayed and unique in a session.
  - **Changes** are `Added(parent, place, item)`, `Changed(id, fields)`, `Removed(parent, place, id)`; `apply_changes(tree, changes)` is what a view does. A piece of text is one `Changed` carrying the whole new text. Nothing produces `Removed` yet.
  - **`SessionReader(session_id)`**: `add_page(runs, before)` puts a page from `read_session` before the runs held; `add_run(task_id)` adds one at the end to follow live.
  - **`Follower(engine, task_id, reader=, observer=, ended=, main_loop=)`**: stored rows, then the subscription; rejoins by itself when dropped as `slow` or on a gap; ends `finished`, `truncated`, `failed` or `closed`. **`start()` folds the stored log on the caller's thread** (20,000 events: 0.36 s); after it, with `main_loop`, the reader is fed only there.
  - **Cost:** a session of 2,000 short runs takes about 3 s to read whole, nearly all of it the schema check of each `RUN_STARTED` and `RUN_FINISHED`; a page of 30 takes 0.05 s. Fill a page at a time.
- **The timeline (WP-24, 2026-11-28) is `src/widgets/timeline.py`:** the shared view of chat, model-to-model conversation and, later, agent runs. It replaces no view yet.
  - **Surface:** `Timeline()`, `open(engine, session_id)`, `follow(task_id)`, `go_to_end()`, `close()`; signals `answer(task_id, interrupt_id, payload)`, `stop(task_id)`, `loaded`; `renderers` maps a tool's name to a function drawing its result (default: a capped text preview). The timeline never calls the engine to act: its owner answers and stops.
  - **A row** is one item of a stretch (user message, reply, reasoning, tool call, step, subagent, interrupt, note, ending, fault): a `Row` object in a `Gio.ListStore`. A change to an item emits the row's own `changed`, never `items-changed`; a row draws at most once a frame.
  - **Loading:** the newest 30 runs, then pieces of 500, read and folded on a worker thread (`SessionReader.fold`), put in on the main loop (`add_folded`), one piece a frame. `close()` and a second `open()` never wait for the worker.
  - **The place:** the `Gtk.ListView` keeps it by itself, measured to the pixel at the top of the view, in the middle and at the end, through every piece of a 2,000-turn session. Use `go_to_end()`, not `list_view.scroll_to`: it tries `scroll_to`, then the adjustment, for at most 30 frames, and gives way to any input from the person.
  - **Figures on the Pi, Broadway:** first rows about 2.1 s after `open` (Broadway's frame rate; the work is about 0.5 s); the first 500-run piece costs about 0.7 s of one frame, later ones about 35 ms; about 206 row widgets alive whatever the length. `width-chars` on every wrapping label cuts measuring a width 6×. A 1 MB tool result laid out whole took 112 s, so results are capped behind "Show more".
  - **Known:** `MarkdownView` and `code_view` connect to `Adw.StyleManager` and are never released (an older fault; recycling bounds it). Runs appended live are ordered as they were followed.
- **Moving a type (WP-30, 2026-11-28; decision is the model to copy):**
  - **The kind** is a headless `RunKind` in the type's own run module (`decision_run.DecisionKind`), added to `runtime.APP_KINDS`; it is built with the `AppContext`. It claims its model for the whole run, cancels through `context.on_cancel`, reads bytes with `context.read_artifact`, titles its session with `title`, and keeps nothing between stretches.
  - **The request** is built by pure functions in the same module: `request_record(settings)`, `request_message(text, attachments, context_id, draft=)`, `send_params(...)`, and one that builds the request from the Conductor tool's arguments.
  - **The view** takes the engine (`DecisionTab(context, engine, saved=, draft=)`), sends on a worker (catch every exception, post the result from `finally`), stops with `cancel_task`, follows with `Follower` into a `SessionReader`, reads a stored session with `engine.read_session` and `SessionReader.fold` on a worker, and turns an item tree into what it draws with one function (`run_from_tree`, using `reader.find`). The editor is insensitive while a session loads.
  - **Drafts:** `RunDatabase.save_draft/get_draft/attach/delete_draft`; the send names its draft (`rec.draft_metadata`) and the engine consumes it.
  - **History (WP-36, 2026-11-29):** a new type adds its kind to `history.CATEGORIES` (so `LISTED`), an icon in `history_sidebar.ICONS`, its section in `workspace_section.KINDS`, and its `snapshot(session, runs, read_artifact, host_name)` to the table in `storage.export_snapshot`. Deleting goes through `engine.delete_session`. `tests/test_export_files.py` pins each type's exported Markdown and JSON against `tests/fixtures/exports.json` (run the file as a script to regenerate it).
  - **The database is at version 19 (WP-40, 2026-11-29).** `DatabaseManager` has `hosts` (`host_store.py`), `knowledge`, `artifacts`, `settings`, `runs`; no `chats` or `workspace`. Mentions on this page of `chat_store`, `workspace_store`, `decision_store`, `image_store` and `model_conversation_store` are of modules that no longer exist. A migration test starts from `tests/legacy_schema.database_at(N)` with raw old rows; `tests/test_upgrade.py` upgrades a 0.21.0 database (`tests/fixtures/schema_0_21_0.json`) and a development one; `tests/engine_kind.stored_result` makes a finished session for a test that needs one as a prop.
  - **Window state (WP-43, 2026-11-29)** is in GSettings through `window_state.py`; `TureenWindow._restore_state` binds it. `tests/run.py` sets the memory backend and the schema folder itself and resets the keys after each test, so a test's window always opens at the defaults.
  - **Preferences (WP-42, 2026-11-29):** `preferences.py` (`PreferencesDialog`, `DefaultHostRow`, `COLUMN_ROWS`), `widgets/setting_rows.py` (`SettingRow`), opened by `win.preferences` (Ctrl+comma). `tests/test_preferences.py` proves the builder with a registry of its own.
  - **The checklist (WP-44, 2026-11-29):** `tests/test_checklist.py` walks every registered kind through RA2's points; a new kind must be added to its `WALKS`. The `image_files` → widget import is also reached from `comparison.py` and `chat_run.py`, through `knowledge`.
  - **Removed with the type:** its controller, its per-type run table's writers (`library_repository`, `workspace_store` branches), its start-up interrupt. The table and its migration stay until WP-40.
  - **What the image type added (WP-31, 2026-11-29):** a kind that has been paid takes a hold before it stores (`with context.keeping():`, ending its stretch inside it) so a stop cannot drop the answer; cost and usage go on the closing event, `fail` included (`context.fail(..., usage=, metadata=)`); bytes go through `context.write_artifact` before the event that names them, typed by what the bytes show (`image_generation.told`), and `context.handle(id)` gives the `image#n` to name the task's artifact; the kind fails with the real reason when the model list cannot be had. The view holds no bytes: `decision_images.load(name, done, submit, read=)` makes a reduced texture on a worker from an artifact id, and save, copy and use-as-reference read the artifact again on a worker. `storage._moved_snapshot` maps each moved kind to its export.
  - **What the comparison type added (WP-32, 2026-11-29; the model for a kind that streams or has subagents):** `comparison.ComparisonKind` runs a thread a column through one `RunContext` (every write takes the run's lock); each column is a subagent with its own cancel hook (`context.on_cancel(hook, subagent=id)`), which is what lets `engine.stop_subagent` stop it alone; usage is told as it is known (`context.spent`, called under the kind's own lock so an older count never replaces a newer); a last chunk is written inside `context.holding()` and the final artifacts and `finish` inside `context.keeping()`; all columns stopped ends the run with `context.cancelled()`. The view (`widgets/comparison_view.py`) appends only new text, at most ten draws a second, and redraws a bubble whole when the reader's text no longer begins with what is shown (a follower that rejoined). Checks that need no host run in the tab before the send (`check_targets`, `Knowledge.check_sources`), so a refusal is a notice and nothing is stored. The record's `editor` field is the client's own state, at most 64 KiB.
  - **What the conversation type added (WP-33, 2026-11-29; the model for a kind with steps, pauses and more than one stretch, and for a view on the timeline):** `model_conversation.ConversationKind` writes a turn as a step, rebuilds what was said from `context.tree()` at the start of each stretch (`said_of`), pauses at `context.safe_point()` between turns, asks for a retry with `context.ask` when a turn or a later check fails, drains `context.steering()` before every end it writes, tells `spent` this stretch's usage before taking `holding()` for a last chunk, and continues an ended run from `context.referenced(task_id)` when its record says `continues`. The view (`widgets/model_conversation_view.py`) is a set-up form, a `Timeline` and controls; it gives the timeline `labels` (heading, footer, expander for a row), hears `run-changed`, works out its controls with `status_of(chain)` which copies no turn, has one in-flight flag for an answer sent from its own button or the timeline's card, sends `ifGenerationMatch` with an answer, and on shutdown or close stops its run (`cancel_task`) and no longer reports it as its request.
  - **What the chat kind added (WP-34, 2026-11-29; the view is still on the old path until WP-35):** `chat_run.py` holds the record (`request_record`, `settings_from_record`, `send_params`, `tool_results_params` with `cancel_rest`, `search_answer_params`, `request_from_arguments` after `generate_text`), the checks in the tab's words (`check_target`), the context (`context_of` over `RunContext.context_details()`, `said_of`, `retrieval_of`, `_not_asked_runs`) and `ChatKind` (`steerable = False`, `pausable = False`). In the stack: `Streamed` with `batch=`, `closing`, a deadline on the engine's `_Timers` (`Engine.later`), `_Run.send_stream`; `RunStore.context_details`; `RunKind.steerable`/`pausable`; a session's earlier artifacts readable by a run. `tests/test_chat_run.py` `ParityTests` drives `ChatController` and `ChatKind` through the same turns.
  - **What the chat view added (WP-35, 2026-11-29):** `widgets/chat_view.py` is the tab (`ChatTab` in mode `chat` or `generate`, `GenerateTab`, `ChatReplyRow`, `ChatEndingRow`, `SearchQuestionRow`), drawn from the timeline; `tab.py` is now only the panel (`ChatEditor(context, mode)`, which comparison uses with `generate`); `sending.py` holds `ComposerInput`, `ModelLimits`, `check_target`; `generate_run.py` the single-response kind. A tab that quits has `prepare_shutdown`, `cancel_shutdown` (Keep Open) and, for single responses, `quit_for_certain`; the window calls them. `tests/fixtures/chat_parity.json` is what the old controller sent, frozen before it was deleted and regenerated from 0.21.0's code to check; `ParityTests` compares the kind against it.
  - **Order on the writer matters:** work that was queued on the storage writer from the main thread must stay queued from there, or a later job overtakes it (clearing the history deleted the chat made just after).
- **A new headless module belongs in `HEADLESS`** in `tests/test_architecture.py`.
- **A new string needs a translation in all 14 catalogues,** and a new file that calls `_` must be in `po/POTFILES.in`, or `tests/test_i18n.py` fails.
- **`tests/run_core.py` names its tests by hand.** It is the Python 3.11 job.
- **`tests/legacy_schema.py`** holds old schemas for migration tests.
- **GdkPixbuf decoding fails inside `flatpak build`** on the development machine; `Gdk.Texture.new_from_bytes` works there.
