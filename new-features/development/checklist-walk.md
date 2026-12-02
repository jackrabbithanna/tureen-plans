# The checklist walked (WP-44)

[RA2](../decisions/re-architecture-scope.md#ra2-what-moved-onto-the-engine-means)'s eight points, walked on 2026-11-29 for every kind of run the runtime registers, at commit b4a49d2 plus WP-44's tests. Line numbers are of that tree.

**Which types.** RA1 names five: decision, image, comparison, model-to-model conversation, chat. The runtime registers six kinds (`src/runtime.py:23`, `APP_KINDS`). The sixth, `generate`, is the single-response tab. In 0.21.0 that tab was a mode of the chat (`ChatController(..., mode='generate')`). Since WP-35 it is a kind of its own (README, "After the chat view"). So it is walked as part of chat, with a table of its own, because it passes or fails the points apart from chat.

**The tests.** `tests/test_checklist.py` walks every registered kind. Its first test fails when a kind is registered and not walked (`KindsTests.test_every_registered_kind_is_walked_and_every_exception_is_a_kind_s`). `EXCEPTIONS` (`tests/test_checklist.py:34`) lists each point that is not fully met, with its reason. A test fails when an unlisted point fails, and also when a listed exception now passes. So closing an exception means changing the table.

Shorthand: **M** met, **MX** met with an exception, **N** not met. `checklist` means `tests/test_checklist.py`.

## Decision: 8 M

| # | Result | Evidence |
| --- | --- | --- |
| 1 | M | The record is `request_record` (`src/decision_run.py:112`), its fields are `records.KINDS['decision']` (`src/engine/records.py:568`), and the view fills it in with `send_params` (`src/widgets/decision_view.py:316`). It crosses JSON: `test_decision_run.PrepareTests.test_the_record_round_trips_as_json_and_is_refused_when_malformed` (`tests/test_decision_run.py:156`); `checklist.DecisionWalk.test_point_1_2_8_…` sends it through the engine in `round_trip` mode. |
| 2 | M | The engine reads and checks it (`rec.read_send` → `check_request`, `src/engine/records.py:589`), then the kind checks it (`src/engine/engine.py:1354`, `DecisionKind.check`, `src/decision_run.py:192`). `checklist.DecisionWalk.test_point_2_a_malformed_record_is_refused_by_the_engine`: an unknown field, a client's `settings`, an unknown kind and each required field missing are each refused with -32602, naming the field, and no run is stored. |
| 3 | M | Every event goes through `StreamOrder.check`, which refuses any type outside `ev.EMITTED` (`src/engine/ordering.py:63-66`). `checklist.DecisionWalk.test_point_3_the_run_stores_only_the_shared_events` checks the stored log against the specification's table: no CUSTOM, no stored piece. The view draws a run with `run_from_tree` (`src/decision_run.py:276`; `src/widgets/decision_view.py:422`), from a `Follower` (`:370`) or `engine.read_session` (`:469`). `checklist.KindsTests.test_point_3_a_view_reads_no_run_from_the_store` passes for it. |
| 4 | M | `checklist.DecisionWalk.test_point_4_rows_go_only_to_the_run_store`: after one run, only run-store tables have grown, and the database holds exactly the documented tables. `decision_store` is gone (`test_architecture.test_no_module_imports_a_removed_store`). |
| 5 | M | `DecisionController` (0.21.0, with `changed`/`started`/`finished` callbacks) is gone. The kind is made from the context alone (`src/decision_run.py:189`) and does not use the main loop. `checklist.KindsTests.test_point_5_no_old_controller_and_no_callback_into_a_view`. |
| 6 | M | `tests/test_decision.py` and `tests/test_decision_run.py` are in the core list and passed here (core run: 635 tests OK). Engine-driven tests with no widgets: `DecisionRunTests` (`tests/test_decision_run.py:231`). I did not run the view's own tests (`test_decision_view.py`); the independent full run covers them. |
| 7 | M | In `HEADLESS` (`tests/test_architecture.py:14`), and so is every module it imports, lazily or not: `checklist.KindsTests.test_point_7_every_kind_and_all_it_imports_is_headless`. |
| 8 | M | `request_from_decide` (`src/decision_run.py:150`) builds the same record the form does: `test_decision_run.PrepareTests.test_a_decide_call_makes_the_request_the_form_would` (`tests/test_decision_run.py:177`); `checklist.DecisionWalk.test_point_1_2_8_…`. A note, not an exception: the call's `criteria` becomes the form's `instructions` through `questions_from_decide` (`:134`). That step sits inside the request builder; README "Left open" already gives it to the Conductor package. |

## Image: 8 M

| # | Result | Evidence |
| --- | --- | --- |
| 1 | M | `request_record` (`src/image_run.py:92`); `records.KINDS['image']` (`src/engine/records.py:570`); the view sends it (`src/widgets/image_view.py:279`). `test_image_run.RequestTests.test_the_record_round_trips_as_json_and_is_refused_when_malformed` (`tests/test_image_run.py:183`); `checklist.ImageWalk.test_point_1_2_8_…`. |
| 2 | M | `ImageKind.check` (`src/image_run.py:185`) after `check_request`; `checklist.ImageWalk.test_point_2_…`. |
| 3 | M | `checklist.ImageWalk.test_point_3_…`. Drawn by `run_from_tree` (`src/image_run.py:300`; `src/widgets/image_view.py:389`) from a `Follower` (`:333`) or `read_session` (`:442`). The view holds no bytes: it reads each artifact the events name (`:396`). `KindsTests.test_point_3_…` passes. |
| 4 | M | `checklist.ImageWalk.test_point_4_…`; `image_store` is gone. |
| 5 | M | `ImageController` and `ImageRequest` are gone; the kind is made from the context alone (`src/image_run.py:182`). `KindsTests.test_point_5_…`. |
| 6 | M | `test_image_generation.py`, `test_image_providers.py` and `test_image_run.py` are in the core list and passed. Engine-driven: `ImageRunTests` (`tests/test_image_run.py:258`). `test_image_view.py` was not run here. |
| 7 | M | `KindsTests.test_point_7_…`. |
| 8 | M | `request_from_generate_image` (`src/image_run.py:114`); `test_image_run.RequestTests.test_a_generate_image_call_makes_the_request_the_tab_would` (`tests/test_image_run.py:206`); `checklist.ImageWalk.test_point_1_2_8_…`. |

## Comparison: 6 M, 2 MX

| # | Result | Evidence |
| --- | --- | --- |
| 1 | M | `request_record` (`src/comparison.py:111`); `records.KINDS['comparison']` (`src/engine/records.py:555`); the view sends it (`src/widgets/comparison_view.py:352`). `tests/test_comparison_run.py:156`; `checklist.ComparisonWalk.test_point_1_2_8_…`. |
| 2 | M | `ComparisonKind.check` (`src/comparison.py:248`); `checklist.ComparisonWalk.test_point_2_…`. |
| 3 | M | `checklist.ComparisonWalk.test_point_3_…`: subagent events only. Drawn by `run_from_tree` (`src/comparison.py:483`; `src/widgets/comparison_view.py:471`) from a `Follower` (`:415`) or `read_session` (`:530`). `KindsTests.test_point_3_…` passes. |
| 4 | M | `checklist.ComparisonWalk.test_point_4_…`; `workspace_store` is gone. |
| 5 | M | `ComparisonController` (WP-05's, with `changed`/`started`/`chunk`/`target_finished`/`finished`/`failed`) is gone; the kind is made from the context alone (`src/comparison.py:237`). `KindsTests.test_point_5_…`. |
| 6 | M | `test_comparison_run.py` is in the core list and passed. Engine-driven: `ComparisonRunTests` (`tests/test_comparison_run.py:279`). `test_workspace.py` and `test_comparison_view.py` were not run here. |
| 7 | **MX** | `comparison.py` is in `HEADLESS`, and everything it imports at module level is too. But a lazy import reaches a widget: `comparison.py:22` → `knowledge.py:85` (`extract_image` imports `image_files`) → `image_files.py:4` → `widgets/decision_images.py` (Gtk, Gdk). No run calls `extract_image`. It is the knowledge import's path, and source-map.md already names it ("`image_files.py` … must move before the daemon shrinks images"). `KindsTests.test_point_7_…` records it. |
| 8 | **MX** | `request_from_arguments` (`src/comparison.py:163`, schema `COMPARE` `:35`) starts a run with no adapter: `tests/test_comparison_run.py:196`; `checklist.ComparisonWalk.test_point_1_2_8_…`. **Exception:** no `compare` tool is defined anywhere. conductor.md lists it as "Later" (phase 4), so the function takes the record's own shape and no tool schema has been checked against it. README "Left open" already gives this to the Conductor package. |

## Model-to-model conversation: 7 M, 1 MX

| # | Result | Evidence |
| --- | --- | --- |
| 1 | M | `request_record` (`src/model_conversation.py:131`); `records.KINDS['conversation']` (`src/engine/records.py:559`); the view sends it (`src/widgets/model_conversation_view.py:265`). `tests/test_model_conversation_run.py:118`; `checklist.ConversationWalk.test_point_1_2_8_…`. |
| 2 | M | `ConversationKind.check` (`src/model_conversation.py:371`); `checklist.ConversationWalk.test_point_2_…`. |
| 3 | M | `checklist.ConversationWalk.test_point_3_…`, with steps. The view is a `Timeline` (`src/widgets/model_conversation_view.py:99`), and its controls come from `status_of` over the readers' trees (`:431`). `KindsTests.test_point_3_…` passes. |
| 4 | M | `checklist.ConversationWalk.test_point_4_…`; `model_conversation_store` is gone. |
| 5 | M | `ModelConversationController` (with `changed`/`started`/`chunk`/`finished`) is gone, and so are the view's `_started`/`_chunk`/`_finished`. The kind is made from the context alone (`src/model_conversation.py:360`). `KindsTests.test_point_5_…`. |
| 6 | M | `test_model_conversation_run.py` is in the core list and passed. Engine-driven: `ConversationRunTests`, `CarryingOnTests` (`tests/test_model_conversation_run.py:191`, `:696`). `test_model_conversation.py` (the view's) was not run here. |
| 7 | M | `KindsTests.test_point_7_…`. It does not import `knowledge`. |
| 8 | **MX** | `request_from_arguments` (`src/model_conversation.py:175`, schema `CONVERSE` `:42`): `tests/test_model_conversation_run.py:147`; `checklist.ConversationWalk.test_point_1_2_8_…`. **Exception:** the `converse` tool is "Later" in conductor.md and has no schema there; the function takes the record's own shape. This belongs to the Conductor package, as for comparison. |

## Chat: 6 M, 2 MX

| # | Result | Evidence |
| --- | --- | --- |
| 1 | M | `request_record` (`src/chat_run.py:164`); `records.KINDS['chat']` (`src/engine/records.py:551`); the view sends it (`src/widgets/chat_view.py:549`). `test_chat_run.RequestTests.test_the_record_round_trips_and_tools_go_back_as_they_were_pasted` (`tests/test_chat_run.py:189`); `checklist.ChatWalk.test_point_1_2_8_…`. Since WP-70 (2026-12-01) the record also names Tureen's tools switched on, as `toolNames` beside the playground's `tools`; `ChatKind.refuse` turns away a name not registered and one a manual tool also has: `test_chat_run.LoopRecordTests`. Since WP-71 (2026-12-01) the view sends them from the options panel's switches (`OptionsPanel.tool_names`, `src/widgets/chat_view.py` `ChatTab.send`): `test_chat_view.ToolSwitchTests`. |
| 2 | M | `ChatKind.check` → `check_record` (`src/chat_run.py:703-707`); `checklist.ChatWalk.test_point_2_…`. |
| 3 | **MX** | The run part is met: `checklist.ChatWalk.test_point_3_…`. The view draws turns from the timeline (`src/widgets/chat_view.py:366`). **Exception:** the context estimate before a send reads the session's derived rows from the store: `self.storage.chat_context(session)` (`src/widgets/chat_view.py:1149`) → `ChatStorage.chat_context` → `db.runs.context_details` (`src/storage.py:248-252`). It is not drawing a turn, but it is a view reading the run store and not the engine. It is closed by a call for it once views cannot reach a store (WP-53 or WP-56). `KindsTests.test_point_3_a_view_reads_no_run_from_the_store` records it. |
| 4 | M | `checklist.ChatWalk.test_point_4_…`; `chat_store` is gone. |
| 5 | M | `chat_controller.py`, `request_runner.py` and `session.py` are gone, with `ChatController`, `RequestRunner`, `StreamDelivery`, `ChatStrategy`, `GenerationStrategy` and `RequestState`. So is every method the old controller called on its view (`generation_started`, `request_finished`, `retrieval_*`, `context_estimated` and others; the list is `OLD_CALLBACKS`, `tests/test_checklist.py:76`). The kind is made from the context alone (`src/chat_run.py:699`). `KindsTests.test_point_5_…`. |
| 6 | M | `test_chat_run.py` is in the core list and passed. Engine-driven: `TurnTests`, `ParityTests` (against the old controller's frozen calls), `SessionTests` and others (`tests/test_chat_run.py:281`, `:658`). Since WP-70 the loop over Tureen's tools, in both modes: `LoopTests`, `LoopAskTests`, `LoopRecordTests` (walk-through 10, `walkthroughs.engine_tool_call`), `SmallModelTests`, and from its fix round `ReplayTests`, `EndingTests`, `HostTests`, `LoopCountTests`, `LoopStopTests` and `LoopRestartTests` (a process that dies while a call of an answered stretch runs). `test_chat_view.py`, `test_ui.py` and `test_tools.py` were not run here. **Closed on 2026-12-01 by WP-71:** the view of that loop, in a window with no database behind it: `test_chat_view.ToolSwitchTests` (each switch: sent, kept in the draft, back on reopen, greyed, a name not registered dropped) and `ToolCardTests` (each button: allow once, for this run, always, no and stop; two approvals in one reply; an always-ask question; the limit's two buttons; a mixed round; every ending with a call open), `test_timeline.CompactCardTests` and `test_tools.ToolResultTests`; `test_chat_view.py`, `test_ui.py` and `test_tools.py` were run. |
| 7 | **MX** | The same lazy chain as comparison: `chat_run.py:33` → `knowledge.py:85` → `image_files.py:4` → `widgets/decision_images.py`. `KindsTests.test_point_7_…`. |
| 8 | M (was MX; closed on 2026-12-01 by WP-68) | `request_from_arguments` after `generate_text` (`src/chat_run.py:287`, schema `GENERATE_TEXT` `:61`, since WP-68 in `src/tools/tureen.py`): `test_chat_run.RequestTests.test_a_generate_text_call_makes_the_request_the_tab_would` (`tests/test_chat_run.py:222`); `checklist.ChatWalk.test_point_1_2_8_…`. **Exception:** the tool's result is not yet what conductor.md says. It does not return `structured` for a `schema` (engine-protocol.md, WP-34 settled block); WP-68 owes it. Not in `EXCEPTIONS`, since starting the run works with no adapter; the gap is in the tool's result. **Closed on 2026-12-01 (WP-66):** `{{handle}}` in a prompt. The executor replaces handles in every call's arguments before the tool runs (`src/tools/handles.py`, `Executor._check`): `{{text#1}}` and a path such as `{{decision#3.answers.age_fit.answer}}` in text, `{"ref": "image#2"}` as a value; `tests/test_tool_handles.py`. `generate_text`, when WP-68 builds it, gets its prompt with handles replaced; its `images` reach it as the artifact a tool takes (`{ref, artifactId, url, mediaType, size}`), which `request_from_arguments`'s schema (`additionalProperties: false` on a ref) refuses as it stands, so WP-68 hands it `{"ref"}` alone or changes the schema. **Closed on 2026-12-01 (WP-68):** `structured`. The `generate_text` tool (`src/tools/tureen.py`, `GenerateText`) asks the model itself, not through `request_from_arguments`; with a `schema` it checks the reply with `structured.validate_response` and returns its JSON as `structured` (a reply that is not an object as `{"value": …}`), stores the reply as `text#n`, and a reply that does not match is an error naming that handle: `tests/test_model_tools.py` `GenerateTextTests.test_with_a_schema_the_reply_is_checked_and_returned_as_structured_and_a_path_reaches_into_it`. The ref in its schema is checked as written (`{"ref"}`) before the executor replaces it, so the `additionalProperties: false` point does not arise. |

## Single response (`generate`, counted with chat): 5 M, 2 MX, 1 N

| # | Result | Evidence |
| --- | --- | --- |
| 1 | M | `request_record` (`src/generate_run.py:31`); `records.KINDS['generate']` (`src/engine/records.py:566`); the view sends it (`src/widgets/chat_view.py:551`). It crosses JSON: `checklist.GenerateWalk.test_point_1_2_8_…`, which sends the tab's record, since no tool makes one. |
| 2 | M | The record's table only (it has no `check`; `RunKind.check` is a no-op, `src/engine/run.py:90`). `checklist.GenerateWalk.test_point_2_…` is the only engine-level malformed-record test this kind has. |
| 3 | **MX** | The run part is met: `checklist.GenerateWalk.test_point_3_…`. **Exception:** the tab is `ChatTab` in mode `generate`, in the same module as chat (`src/widgets/chat_view.py`). That module holds chat's `chat_context` read, which runs only when the mode is `chat` (`:1139`). It closes with chat's. |
| 4 | M | `checklist.GenerateWalk.test_point_4_…`. |
| 5 | M | It was `ChatController(mode='generate')` with `GenerationStrategy`; both are gone. `src/generate_run.py:75`; `KindsTests.test_point_5_…`. |
| 6 | M | `test_generate_run.py` is in the core list and passed; engine-driven: `RunTests` (`tests/test_generate_run.py:98`). |
| 7 | **MX** | The same lazy chain, through `generate_run.py:20` → `chat_run.py` → `knowledge.py:85`. |
| 8 | **N** | No tool starts a single response. `generate_text` makes a chat turn (`chat_run.request_from_arguments`), and conductor.md maps it to `Provider.chat` (`conductor.md:111`), while this kind calls the raw generate. Nothing builds its record from tool arguments. Either this is so by design (a single response is a tab, not a tool), or `generate_text` should start this kind: it has no history, no tools and no knowledge, as a one-shot call would. That is for the user or the Conductor package to say. `checklist.GenerateWalk.test_point_1_2_8_…` records it. |

## Every exception

| Type | Point | What | Evidence | Closed by |
| --- | --- | --- | --- | --- |
| Comparison | 8 | No `compare` tool; the builder takes the record's shape | `src/comparison.py:163`; conductor.md phase 4 | Conductor package (step 2, later phase) |
| Conversation | 8 | No `converse` tool; the same | `src/model_conversation.py:175` | Conductor package |
| Chat | 8 | ~~`generate_text` returns no `structured`~~ **Closed on 2026-12-01 by WP-68**; `{{handle}}` closed by WP-66 | `src/tools/tureen.py`, `tests/test_model_tools.py` | WP-68 (done) |
| Single response | 8 | **Not met.** No tool starts it | `src/generate_run.py` has no builder; `conductor.md:111` | A decision: by design, or `generate_text` → `generate` |
| Chat | 3 | The view's context estimate reads the run store's derived rows, not the engine | `src/widgets/chat_view.py:1149`, `src/storage.py:248-252` | WP-53 (a call) or WP-56 (views lose the store) |
| Single response | 3 | The same module as chat | `src/widgets/chat_view.py:1139` | With chat's |
| Comparison, chat, single response | 7 | A lazy import from `knowledge.extract_image` reaches `widgets/decision_images.py` (Gtk) | `knowledge.py:85`, `image_files.py:4`, `widgets/decision_images.py:6` | No package names it. Moving `reduced` out of the widget module into a headless one (beside `image_convert.py`) closes it; it must be done by WP-55 at the latest, when imports run in the daemon |

## Not exceptions, noted

- **Views still reach the run store through `ChatStorage`** for drafts (`get_draft`, `delete_draft`), attachments (`attach`) and artifact bytes (`read_artifact`), and every type's view does so. They read no run, so point 3 holds. The specification's rule that "a view never opens the store" covers these only once Tureen's own calls exist (WP-53), and WP-56's test enforces it.
- **A rejected run's message** is only in `run_changes`. A reopened view cannot draw what a refused run asked, for any type (README "Left open"). The view still draws only from events; the gap is that the content is not in an event.
- **Malformed records** are already tested per type (`test_*_run.py` … `refused_when_malformed`, and chat's at `tests/test_chat_run.py:189`). The checklist's test overlaps those for five kinds. It is kept because it is generic, so a new kind gets it automatically, and because `generate` has no other.

**Decided on 2026-11-29 (the user):** point 8 does not apply to single response. It is Ollama's own endpoint, which no other provider has, so it stays a tab's kind and `generate_text` makes a chat turn. The entry stays in `EXCEPTIONS`, worded so.

**Closed on 2026-11-30 (WP-53):** chat's and single response's point 3. The context estimate is the call `sessions/context`, and no view reads the store for sessions, drafts or artifacts.
