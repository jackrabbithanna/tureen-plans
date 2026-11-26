# Gnollama architecture updates

## Summary

This plan follows an architectural comparison of Gnollama with Alpaca (`98191a03`, version 9.2.5). Gnollama is ahead in layering, concurrency, persistence, credential handling, and testing. The comparison found one functional gap (providers other than Ollama) and several places where the earlier [stabilization plan](stabilization-improvement-plan.md) was only partly carried through.

There are six phases, one per recommendation, in priority order. Each phase is an independently reviewable change that leaves the suite passing.

Constraints for every phase:

- Preserve existing conversations, drafts, attachments, tool rounds, embedding indexes, and historical citations.
- No change in visible behaviour unless the phase says so.
- Keep the ordered writer, immutable request settings, stop/quit draining, and save-error retry.
- Every schema change is an ordered migration after the current schema version, with the existing backup and upgrade-error workflow.

Dependencies between phases:

- Phases 2 and 3 were done together with the Ollama half of Phase 1, in the order 3, 1, 2, so the call sites in `tab.py` moved once. What remains of Phase 1 has no dependency on any other phase.
- Phase 5 built on Phase 2: `ChatController.send` was the one place that built chat settings.
- Phase 6's lint and type checks can be brought forward at any time. Enabling them first makes the other phases safer.

## Implementation phases

### 1. Add a provider seam - PARTLY DONE

**Done.** The seam exists and both Ollama providers use it; see the implementation record. `src/ollama.py` is gone, nothing calls `is_cloud`, and every host resolves to a provider-bound connection through `AppContext.connection`.

**Problem that remains.** Only Ollama's native API is implemented, so a server that speaks only the OpenAI-compatible API cannot be added as a host.

The remaining work is planned in [multiple-providers.md](multiple-providers.md), which supersedes the changes and validation below. It replaces "no per-vendor subclasses" with named host types over one base class.

**Changes.**

- Implement `OpenAICompatibleProvider` in `src/providers/` as a subclass of `Provider` (`src/providers/base.py`) for `/v1/models`, `/v1/chat/completions` (server-sent events), and `/v1/embeddings`. Translate streamed deltas, tool calls, and usage into the chunk shape `RequestState.consume` reads. One class with an optional API key and base URL; no per-vendor subclasses.
- Use `Transport` (`src/providers/transport.py`) for requests. `Transport.stream_lines` takes a `decode` hook, which is where `data:` lines and the `[DONE]` sentinel are handled, and `prepare`/`explain` hooks for the bearer header and status messages, as `OllamaCloudProvider` does.
- Declare its `Capabilities`: no model management, running models, raw generate, or version; embeddings, tools, and structured output as the API allows. The model manager, options panel, knowledge host filter, and target validation already follow the record.
- Register the class in `PROVIDERS` (`src/providers/registry.py`). `ChatStorage.save_host` already validates through `provider_class`, `requires_key`, and `check_url`; the new class needs an optional key, which `requires_key` does not express yet.
- Extend the host editor to the new type: it currently offers two providers and compares `provider == 'ollama_cloud'` to decide which fields to show. Drive the URL and key fields from `fixed_url` and the key requirement of the selected class.
- `show_model` has no equivalent, so decide what the composer assumes about thinking, vision, and tool support for these hosts, and say so in the UI.

**Validation.**

- Loopback fixtures for an OpenAI-compatible server: streaming, tool-call deltas, mid-stream error, cancellation that closes the socket, 401/429 mapping, key redaction.
- Capability-driven UI for the new provider: options it lacks are disabled with an explanation, never silently dropped.
- Comparison and model-to-model runs across mixed provider types.

### 2. Extract a chat controller from `GenerationTab` - DONE

**Problem.** Comparison and model-conversation have controllers; plain chat does not. `GenerationTab.on_send_clicked` reads widgets, validates, builds settings, and then drives retrieval, history paging, persistence, generation, and tool rounds. The tab also reaches into private members of other objects (`message_list._user_scrolling`, `message_list._insert_index`, `storage._submit`, `options_panel._tools_dialog`).

**Changes.**

- Add `src/chat_controller.py` with a `ChatController` that owns the strategy, the active `RequestState`, the tool-round state, and the close/drain sequence. It imports no GTK widgets and reports through callbacks or signals: request started, chunk, sources resolved, finished, tool round changed, title changed, error.
- Move into it, from `tab.py`: request validation and settings assembly from a plain input record, `_retrieve_sources`, `_prepare_generation`, `_begin_generation`, `process_request`, `_finish_request`, the tool-result save/continue/cancel paths, and `close_session`/`_finish_close`.
- The tab becomes a view: it gathers a `ComposerInput` (prompt, images, panel snapshot, host, model, knowledge options), hands it to the controller, and renders what comes back.
- Replace private reach-ins with public methods: `MessageList.prepend_page(...)` and `scroll_to_message(uid)`, `OptionsPanel.close_dialogs()`, `ChatStorage.after_pending_writes(callback)`.

**Validation.**

- New headless controller tests with a fake storage and loopback HTTP: send, stop, retrieval failure with each recovery choice, paged-history load before send, tool continuation and cancellation, delete during an active request, close during a pending save.
- Existing UI tests pass with the tab reduced to a view.
- A check in the suite that `chat_controller.py` imports no `Gtk` or `Adw` symbols.

### 3. Replace `ChatStorage` as the application context - DONE

**Problem.** `ChatStorage` owns the `Services`, `KnowledgeService`, `CredentialStore`, and writer, so every widget reaches unrelated services through `storage.*`. About 35 call sites outside `storage.py` and `database.py` also call `.db.` directly, most of them in `knowledge.py`.

**Changes.**

- Add an `AppContext` created by `StartupWindow` holding `storage`, `services`, `knowledge`, `credentials`, and (after Phase 1) the provider registry as peers. It owns ordered shutdown, replacing `StartupWindow.dispose_storage` and the shutdown sequence in `window.py`.
- Pass the context, or the specific service a class needs, into windows, tabs, dialogs, and controllers. `ChatStorage` goes back to persistence only.
- Route the remaining direct `.db.` calls through storage or repository methods. `KnowledgeService` takes a repository, not the whole storage object.
- Remove the compatibility paths: the `ChatStorage()` fallback in `GenerationTab.__init__`, `WorkerMonitor`/`worker_monitor`, and the `NetworkWorker` alias in `session.py`. Tests construct a context explicitly.
- Move the module-level cancel registry in `ollama.py` (`_active`, `_stopping`) into the transport object owned by the context, so cancellation is scoped to the application instance.

**Validation.**

- No `.db.` access outside the persistence modules, enforced by a test that scans the source tree.
- Shutdown tests: quit with active inference, pending writes, a running knowledge job, and a failed write awaiting retry.
- Two contexts in one test process do not share workers or cancellation state.

### 4. Make streaming render incremental - DONE

**Problem.** Each flush passes the full response text to `MarkdownView.update`, which re-parses every block. Delivery is also coalesced twice, once in `StreamDelivery` and again in `AiBubble.append_text`, each on a 50 ms timer.

**Changes.**

- Measure first. Extend `tools/review_layout.py` or add a benchmark that streams a long mixed response (prose, code, tables, equations) and records parse time per flush and GTK heartbeat delay at 5, 20, and 50 KB. Record the baseline in `docs/validation/`.
- Proceed only if the baseline shows per-flush cost growing with response length. If widget diffing already keeps it flat, record that result and close the phase.
- Split parsing into settled blocks and an open tail. A block is settled once a later block has started and it can no longer change (a closed fence, a table followed by a non-table line, a paragraph followed by a blank line). Settled blocks keep their widgets and are not re-parsed; only the tail is.
- Keep the full text as the single source for copy, export, theme changes, and the final render. The final flush does one full parse so the completed message is identical to a message loaded from history.
- Remove one of the two coalescing timers so content is delayed at most 50 ms.

**Validation.**

- Property-style test: for the Markdown fixtures, streaming a document in arbitrary chunk splits yields the same widget tree and the same copied text as rendering it whole.
- Cases that must not settle early: unclosed fences, tables still gaining rows, display equations split across chunks, lists continuing after a blank line.
- Benchmark shows per-flush cost independent of response length.

### 5. Type the request and view settings - DONE

**Problem.** `RequestSettings` is a `TypedDict` over plain dicts that are extended freely. The persisted chat `options` blob mixes Ollama options with view state (`thinking_val`, `show_stats`, `output_mode`, `schema_text`, `tools_text`, `knowledge`), and `RequestState.api_details` removes local keys with a deny-list, so a newly added local key is included by default.

**Changes.**

- Introduce frozen dataclasses in `records.py`: `ModelTarget` (host id, URL, model), `WireOptions` (what is sent to the provider), and `ViewState` (panel and knowledge state that is only stored and displayed). `RequestSettings` composes them.
- Build these in one place, `ChatController.send` (which today assembles a plain dict from a `ComposerInput`), and pass them to strategies, the comparison and model-conversation controllers, and the context estimate.
- Replace the deny-list in `api_details` with an explicit projection of `WireOptions`.
- Keep the stored JSON format. Add `from_stored`/`to_stored` adapters that preserve unknown keys so older and newer databases round-trip. No migration is needed unless the adapters prove insufficient.

**Validation.**

- Round-trip tests against `tests/legacy_schema.py` fixtures and a database written by the current release: load, save, reload, compare.
- Unknown stored keys survive a round trip.
- A test that the request body for each provider contains only `WireOptions` fields.

### 6. Tooling and cleanups - DONE

**Changes.**

- Add `ruff` and `mypy` configuration and run both in the `core` CI job. Start with a permissive mypy baseline and tighten per module, beginning with the GTK-free modules.
- Import `_` explicitly in every module that uses it (`session.py` and `request_runner.py` currently rely on `gettext.install`), so modules import cleanly without the application entry point.
- Reuse SQLite connections: one long-lived connection on the writer thread and thread-local read connections for the pools, each loading `sqlite-vec` and setting pragmas once. Close them in `AppContext.shutdown`.
- Replace `DatabaseManager`'s inheritance from `KnowledgeDatabase`, `WorkspaceDatabase`, and `ModelConversationDatabase` with composed repositories sharing one connection provider.
- Resolve GSettings: `window.py` creates a `Gio.Settings` object and the schema's only key is `ollama-host`, and neither appears to be read. Either persist window size, sidebar state, and new-chat defaults there, or remove the object and the key.
- Move the runtime reparenting in `GenerationTab._compact_options` and the imperatively built controls (`older_button`, `context_expander`, `discard_button`) into `tab.ui`.

**Validation.**

- CI fails on lint or type errors.
- Each GTK-free module imports in a bare interpreter with no builtins installed.
- `tools/benchmark_workspace.py` shows no regression, and read latency improves with connection reuse.
- Layout review screenshots are unchanged after the template move.

## Out of scope

- Voice, the activities panel, and a managed Ollama process. Each brings heavy dependencies and none addresses an architectural weakness.
- Automatic tool execution. The existing tool-round state machine could accept an optional executor with per-call confirmation, but that is a product decision to take separately; manual results stay the default.
- A move to Blueprint. The existing `.ui` templates are sufficient.

## Delivery

Deliver each phase as its own branch and pull request. Update translations, README, screenshots, and release metadata with the phases that change visible behaviour (1, and 6 if GSettings is adopted). Record benchmark and validation evidence under `docs/validation/`, as the stabilization work did.

## Implementation record

### Phases 3, 1 (Ollama providers), and 2

Implemented together on one branch, in that order. Phase 3's context-owned cancel registry needs every request to carry a transport, which is the provider-bound connection of Phase 1, so the Ollama half of Phase 1 was brought forward. `OpenAICompatibleProvider` and the host-editor work it needs were left out. No schema change and no intended change in visible behaviour.

**Application context (Phase 3).**

- `AppContext` is in `src/app_context.py`; `src/context.py` already held the context-window estimate. It creates `credentials`, `storage`, `services`, `transport`, `providers`, and `knowledge` as peers and offers `connection(host)`, `capabilities(host)`, `idle`, `cancel_requests()`, `resume_requests()`, and `shutdown(wait=False)`. Shutdown order is knowledge, writer, knowledge workers, services; the writer still refuses to close with unsaved changes.
- `ChatStorage` holds the database, the ordered writer, the library repository, and the credential store it needs to keep host and keyring changes together. `submit` and `after_pending_writes` are public. Host changes call a `hosts_changed` hook that the context points at the model catalog.
- `KnowledgeService(library, services, providers)` takes the `LibraryRepository`. No module outside `storage.py`, `database.py`, `library_repository.py`, `history.py`, and the `*_store.py` modules uses `.db.`.
- Windows, tabs, dialogs, and controllers take the context as their first argument. Removed: the `ChatStorage()` fallbacks, `WorkerMonitor`, `worker_monitor`, `Services.instances`, `NetworkWorker`, the module-level `worker`, and the no-services branches in `ChatInput`.

**Provider seam (Phase 1, Ollama only).**

- `src/providers/`: `transport.py` (`Transport`, `ProviderError`, `RequestCancelled`, `validate_url`), `base.py` (`Capabilities`, `Provider`), `ollama.py` (`OllamaProvider`, `OllamaCloudProvider`), `registry.py` (`ProviderRegistry`, `PROVIDERS`, `provider_class`).
- Renames: `OllamaError` to `ProviderError`, `validate_host` to `validate_url`, `fetch_models`/`fetch_model_details` to `list_models`, `get_version` to `version`, `delete_model` to `delete`, `fetch_running_models` to `running`, `unload_model` to `unload`. `probe()` is new and is what the host manager's connection check calls.
- A provider instance is the bound connection: URL, host id, credential id, credential store, and transport. It never holds a key; the cloud provider looks the key up as the request is prepared.
- The cancel registry is per `Transport`. The cloud provider owns its fixed URL, endpoint allow-list, no-redirect flag, stripped `format` and `keep_alive`, and its 401/403/429 messages.
- `OptionsPanel.set_capabilities` replaces `set_cloud`. The model manager, target validation, knowledge host filter, and empty-model notice read `Capabilities`.
- Tests patch provider operations with `tests/provider_fixture.py` (`provider_patch`), which passes the provider where the URL string used to be.

**Chat controller (Phase 2).**

- `src/chat_controller.py` has `ComposerInput` and `ChatController`. The controller owns the strategy, the active request, tool-round state, history paging, the context estimate for a paged conversation, and the close sequence. Its docstring lists the methods a view provides.
- `GenerationTab` is that view: it reads the composer into a `ComposerInput`, shows dialogs, and renders what the controller reports. `tab.request`, `tab.strategy`, and `tab.closing` are read-only properties. `RequestState.presentation` holds the response bubble for the view.
- `prepare_shutdown()` exists on all three tab types, and `GnollamaWindow.request_shutdown` calls only that.
- Public methods that replaced private access: `MessageList.prepend_page`, `scroll_to_message`, `tag_last`, `hold_position`, and `following`; `OptionsPanel.close_dialogs`; `KnowledgeControl.refresh_notice`; `ChatInput.reset_thinking_options`.
- The check "Wait for image support to be checked before sending" could not be reached in the tab, because an earlier guard returned while capabilities were loading. It is now in `ChatController.send`, where a caller without that guard reaches it.

**Tests added.** `tests/test_chat_controller.py` (a recording view, no widgets), `tests/test_app_context.py` (two contexts, shutdown with active inference, pending writes, and a failed write awaiting retry), and `tests/test_architecture.py` (source scans for the boundaries above, and that importing the controller does not load GTK). The controller tests fake provider operations rather than using loopback HTTP; the context tests use the loopback server. Shutdown with a running knowledge job is covered by the existing collection test, not by a new one.

### Phase 4

Implemented. The baseline showed the cost was not the block parser but the single text label that holds all prose between code blocks, tables, and equations: each flush converted and laid out that whole label again.

- `segment_ends` in `src/markdown_view.py` cuts a response into segments of about 2,000 characters at paragraph breaks. Cuts depend only on the text before them, so they are the same while streaming and when a saved message is loaded. No cut is made inside a code fence, before a line that may continue a list, quote, or indented block, or while a display equation is still open.
- `MarkdownView.update(text, streaming=True)` renders only new and unfinished segments. Finished segments keep their widgets and are not parsed again. Without `streaming`, the whole text is rendered, which `AiBubble` does once when a response completes.
- `AiBubble` no longer has its own 50 ms timer. `StreamDelivery` is the only coalescing step.
- Responses under about 2,000 characters render exactly as before. Longer responses now use several text labels, so a text selection cannot span two segments and the gap between segments is the block spacing, not a blank line.

Median milliseconds per flush on aarch64 (Raspberry Pi), 24 characters added per flush, from `tools/benchmark_rendering.py`:

| Fixture | Size | Update before | Layout before | Update after | Layout after |
| --- | ---: | ---: | ---: | ---: | ---: |
| mixed | 5 kB | 3.3 | 1.0 | 2.7 | 1.1 |
| mixed | 20 kB | 5.6 | 0.9 | 2.6 | 1.0 |
| mixed | 50 kB | 8.0 | 0.0 | 0.7 | 0.0 |
| prose | 5 kB | 10.5 | 54.3 | 6.2 | 24.7 |
| prose | 20 kB | 33.8 | 274.3 | 6.0 | 21.2 |
| prose | 50 kB | 79.2 | 900.8 | 3.6 | 9.3 |

Full results are in [rendering-benchmark-baseline.json](validation/rendering-benchmark-baseline.json) and [rendering-benchmark.json](validation/rendering-benchmark.json). These timings are machine-dependent comparison artifacts. The complete suite passed 286 tests in the Flatpak build environment, with the two ziamath drawing tests skipped because that local build predates the ziamath dependency.

### Phase 5

Implemented. No schema change and no migration; the adapters were sufficient.

- `src/records.py` has the frozen dataclasses `ModelTarget` (host id, URL, model), `WireOptions` (sampling options, system prompt, thinking, format, keep-alive, tools, logprobs), and `ViewState` (statistics, output mode, schema and tools text, knowledge, query override, draft settings). `RequestSettings` composes them with the endpoint and the `history_images_omitted` flag. `RequestState.settings` is always a `RequestSettings`; nothing reads it by key, which `tests/test_architecture.py` checks.
- `ComposerInput.settings()` is the one place composer values are sorted into wire and view. `ChatController.send` calls it, and so do the comparison editor and the model-conversation target picker, which now read their widgets into a `ComposerInput` as the chat tab does. A participant's URL is `None` until `validate_participants` resolves its host.
- `RequestSettings.api_details()` lists the destination and the `WireOptions` fields explicitly. The deny-list is gone, so a new view field cannot reach saved details or a request. Strategies pass `WireOptions.provider_args()` to the provider, and `estimate_context` takes a `WireOptions`.
- Stored JSON is unchanged. `to_stored`/`from_stored` handle the flat form used by comparison targets and model-conversation participants; `to_chat_options`/`from_chat_options` handle a chat's options, where sampling options sit at the top level beside panel state. Keys neither adapter knows are kept in `ViewState.extra` and written back. For a chat, the tab hands them to `ChatController.extra` when it loads the conversation.
- `OptionsPanel.load_options(wire, view)` takes the typed records. `ModelConversationController.participants` holds the typed participants; `settings` remains the stored form.

Visible differences:

- A comparison result's API details now show the same projection as every other response. They used to show the whole stored settings record, including the knowledge options, tools and schema text, and the editor draft.
- A chat whose stored options hold a key this version does not know keeps that key on the next save. It used to be dropped. An unknown key is never sent to a provider, including a sampling option that an older release stored and the panel no longer edits.
- Run Again on a saved comparison that has no stored editor draft restores the tools, statistics, and logprobs checkboxes from the stored target, where it restored only the output mode, schema, keep-alive, and tools text.

**Tests added.** `tests/test_settings.py`: round trips of the three stored forms against records written as the previous code wrote them; unknown keys surviving a round trip and a real request through `ChatController`; a version 3 database's chat options loaded, saved, and reloaded (`tests/legacy_schema.py` gained `downgrade_to_version_three`, which `test_storage` now shares); and the request body of every class in `PROVIDERS`, for chat and generate, holding only wire options. The body test records what each provider hands to its transport; it does not use loopback HTTP.

The suite ran 315 tests in the Flatpak build environment on a headless Broadway display. Three layout tests time out on that display and did so before this phase; they need a real or Xvfb display. The two ziamath drawing tests were skipped as before.

### Phase 6

Implemented. No schema change and no intended change in visible behaviour.

**Lint and types.**

- `pyproject.toml` configures both tools; it holds no package definition. The `core` CI job runs `ruff check .` and `mypy` before the core tests, with ruff 0.17.6 and mypy 2.4.1 pinned in the workflow.
- Ruff checks `src`, `tests`, and `tools` for syntax errors, undefined and unused names, and the pycodestyle `E4`/`E7`/`E9` groups. `E402` is ignored only where `gi.require_version` or test set-up has to run before an import. The three star imports of `widgets/knowledge_common.py` are explicit, and callers import each helper from the module that defines it; `widgets/knowledge_view.py` no longer re-exports the others.
- Mypy checks all of `src`. The baseline checks annotated code everywhere; `check_untyped_defs` is on for the 35 modules that import without GTK, listed in `pyproject.toml`. Third-party packages are skipped by name, so the result does not depend on what is installed. Tightening a GTK module means adding it to that list.

**Translation function.** Every module that calls `_` imports it from `gettext`; 30 modules had relied on `gettext.install`. `tests/run_core.py` no longer installs it. This exposed one fault: the file import in `widgets/knowledge_import.py` assigned to `_` in the function that also called it, so the "no larger than 50 MiB" error would have raised `UnboundLocalError`.

**Connections.** `ConnectionProvider` (`src/connections.py`) keeps one connection per thread, so the writer thread and each pool thread load `sqlite-vec` and set pragmas once. A use that ends without committing is rolled back, as closing the connection did before. `AppContext.shutdown` calls `ChatStorage.close()`, which closes idle connections at once and busy ones as their work ends; anything still running after that opens and closes its own. A thread's connection also closes when the thread ends.

A second use on the same thread now gets the same connection and transaction, where it used to get a separate one. The two places that relied on that (`get_chat` reading messages, `cleanup_empty_chats` reading a draft) read through the open connection.

**Repositories.** `DatabaseManager` has no base classes. It opens and upgrades the file and holds `chats` (`ChatDatabase`, new in `src/chat_store.py`), `knowledge`, `workspace`, and `model_conversations`, each constructed with the connection provider. Rows that several repositories read or write (`read_messages`, `append_messages`, `save_messages`, `read_draft`, `consume_draft`) are functions in `src/store_common.py` that take an open connection. `ChatStorage`, `LibraryRepository`, and the tests name the repository they call. `KnowledgeDatabase` still inherits `WebSourceDatabase` and `CollectionDatabase`; the phase asked only for `DatabaseManager`. `WorkspaceDatabase.comparison` had no callers and was removed.

**GSettings.** Removed: the `Gio.Settings` object in `window.py`, the `ollama-host` key, the schema file, its install and validation in the build, and its two strings in the catalogs. Nothing read any of it. Persisting window size, sidebar state, or new-chat defaults remains open as a feature of its own.

**Tab template.** `tab.ui` now declares the older-messages button, the options expander with the options panel inside it, the context estimate, and the discard button. One move remains at run time: the thinking control is declared in `chat_input.ui`, which the comparison and model-conversation views also use, so the tab asks for it through `ChatInput.detach_thinking()` and puts it in the options box. `KnowledgeControl` is still inserted in code because it takes constructor arguments.

**Validation.**

- `tests/test_architecture.py`: the headless modules import in one bare interpreter with no `_` builtin and without loading GTK; every module that calls `_` imports it; `DatabaseManager` has no base classes and no repository opens its own connection. `tests/test_storage.py`: one connection per thread, rollback when a use ends, and closing. The concurrent-membership test in `tests/test_collections.py` now makes its change from another thread, as the writer does.
- Median of three runs of `tools/benchmark_workspace.py` on aarch64 (Raspberry Pi), in milliseconds:

| Measurement | Before | After |
| --- | ---: | ---: |
| history_page_100 | 2.83 | 1.51 |
| messages_page_50 | 3.57 | 2.22 |
| search_10000_conversations | 2.83 | 1.86 |
| documents_page_100 | 7.43 | 5.99 |
| append_one_after_1000 | 1.86 | 0.54 |
| seed_1000_messages_with_images | 198.04 | 145.87 |
| search_50000_vectors | 480.95 | 474.22 |

  One run of each is in [workspace-benchmark-phase6-before.json](validation/workspace-benchmark-phase6-before.json) and [workspace-benchmark-phase6-after.json](validation/workspace-benchmark-phase6-after.json). These are machine-dependent comparison artifacts.
- Layout screenshots were not captured: `tools/review_layout.py` needs a real or Xvfb display and fails on the Broadway display available locally. In their place, the widget tree of a chat tab and a generate tab (types, order, visibility, labels, margins, alignment, CSS classes), with both expanders open, was dumped before and after the template move and is identical. CI still captures the screenshots.
- The suite ran 321 tests in the Flatpak build environment on a headless Broadway display, with the same three layout time-outs and two ziamath skips as before. `ruff check .` and `mypy` pass, with and without the locked dependencies installed.
