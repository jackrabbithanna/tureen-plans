# Gnollama stabilization, architecture, and UX improvement plan

## Summary and agreed defaults

Address every review recommendation in six ordered phases, numbered 0–5. Preserve existing conversations, attachments, tool rounds, embedding indexes, and historical citations throughout the changes.

Agreed product choices:

- Confirm before permanently deleting conversations; no Trash or timed Undo.
- Enter sends; Shift+Enter inserts a newline.
- Recover text, images, and settings for Chat, Response, and Comparison drafts across restarts. Completed Response output remains temporary.
- Compare fresh prompts across 2–4 host/model targets, using shared settings, images, knowledge sources, and compatible structured output.
- Keep manual tool continuations in ordinary chats.
- Context estimates are advisory; they do not automatically truncate conversations or change request settings.

## Implementation phases

### 0. Save the implementation plan

- Create `./docs/` if it does not exist.
- Write this complete plan, including Phase 0, to `./docs/stabilization-improvement-plan.md`.
- Save it as ordinary Markdown without the surrounding `<proposed_plan>` tags.
- Complete this documentation step before beginning Phase 1.

### 1. Fix correctness issues and establish release checks

- Introduce one shared `has_saved_work` predicate for tab closure and startup/shutdown cleanup. Recognize messages, drafts, attachments, both legacy and collection-based knowledge selections, and explicitly applied configuration. Truly unused tabs remain eligible for cleanup.
- Add a deletion confirmation naming the conversation, with Cancel as the default. Cancel active generation and delete only after confirmation. Preserve protection against late saves recreating deleted conversations.
- Repair streaming scroll behavior by tracking whether the viewport was following the bottom before content changed. Maintain that position during generation; preserve the reader’s position when browsing earlier content. Show “Jump to latest” when appropriate.
- Preserve fenced code literally. Obtain language information only from the opening fence. Display fenced Markdown as source by default, with an explicit rendered-preview toggle. Copy always uses the original text.
- Require Python 3.11+ and validate `blobopen`, SQLite capabilities, and required dependencies during configuration. Add a locked Python dependency file, check agreement with Flatpak dependency pins, and correct installation instructions and schema-version documentation.
- Add GitHub Actions for the existing suite using GNOME 50, temporary databases, local HTTP fixtures, and Xvfb. CI must fail if required GTK coverage is skipped. Capture the four correctness regressions before fixing them.

### 2. Strengthen request ownership and persistence

- Introduce application-owned request scheduling, model-use coordination, and model-catalog services. Replace the global worker and UI-owned model reservations with injected services.
- Use four inference workers, a separate two-worker control/read pool, a two-worker discovery pool, and a two-worker model-transfer pool. List discovery must not wait behind capability checks; shared subscribers must not occupy extra workers. Retain the bounded knowledge-processing queues. Centralize cancellation and shutdown so every queue participates in draining and error recovery.
- Cache model capabilities across tabs by host identity and model digest, with a 60-second freshness interval. Deduplicate concurrent lookups. Invalidate on host edits, model pull/delete, and explicit refresh; retain existing handling of unknown capabilities.
- Display model names as soon as discovery finishes, then check only the selected model's capabilities. Do not cache empty lists. Retry discovery on mouse or keyboard interaction with an empty selector, preserve saved selections, and reject cancelled or stale results.
- Replace whole-conversation rewrites with incremental persistence. Assign stable message identifiers before enqueueing writes; append new messages and update only changed content or metadata. Store attachments once and retain their associations. Retries must be idempotent.
- Separate request preparation and completion from GTK widgets. Load complete outgoing history on a worker independently of how much history is rendered.
- Move SQL access behind storage/service interfaces. Split knowledge-library, collection, source-picker, and import controllers by responsibility. Knowledge processing must no longer import model-manager widgets.
- Preserve immutable request settings, exact retrieval snapshots, ordered transactions, save-error retry, and stop/quit behavior.

### 3. Improve composition, draft recovery, and responsiveness

- Replace the single-line prompt entry with a growing multiline editor, capped at eight visible lines before scrolling. Preserve pasted whitespace and code. Respect input-method composition so Enter does not accidentally submit partially composed text.
- Add a composer interface for reading, restoring, and clearing drafts rather than exposing widget-specific `get_text` calls throughout the application. Use a multiline editor for system instructions as well.
- Persist drafts after 500 milliseconds of inactivity and flush them on tab closure or application shutdown. Store attachment bytes in managed storage so recovery does not depend on temporary file paths.
- Restore chat drafts when their conversations reopen. Provide a Drafts sidebar group for unsent Chat, Response, and Comparison editors. Include an explicit discard action.
- Commit a submitted prompt and clear its corresponding draft atomically. Preserve drafts after validation or retrieval failures, and keep a newly typed draft separate from an in-flight request.
- Keep server/model selection visible. Group thinking, tools, output format, and diagnostics into expandable controls with compact summaries of active settings. Keep attachments and active knowledge sources accessible beside the composer.
- Preserve the established `system-search-symbolic` Send icon and the existing stop icon during generation. Add whole-answer and per-code-block Copy actions with confirmation toasts.
- Coalesce content, thinking, and diagnostic rendering to at most 20 updates per second. Flush final content before showing completion, and cancel pending UI deliveries when views close.
- Move history/library reads off the GTK thread. Load history and library summaries in pages of 100 and conversation messages in pages of 50. Apply keyed row updates; preserve selection, focus, and scroll position when loading older messages.

### 4. Add search, export, and context visibility

- Add debounced, paginated conversation search across titles and visible user/assistant text using SQLite FTS5. Treat input as literal token-prefix searches, show matching snippets, and preserve pinned/recent ordering. Selecting a result opens the matching message.
- Add Markdown and versioned JSON exports through the file chooser. Markdown contains readable messages, literal code, and source references. JSON additionally preserves settings, outcomes, thinking, tool rounds, retrieval snapshots, and embedded attachments.
- Export from a consistent saved snapshot after pending writes complete. Surface save failures through the existing retry flow. Exclude credentials and credential references.
- Add an expandable context summary covering history, system instructions, prompt, tools/schema, current retrieval passages, and positive output-token limits.
- Use a clearly labelled text estimate based on UTF-8 byte length divided by four. Identify image and template overhead as unknown. Distinguish explicitly configured context from model capacity and server defaults.
- Show an advisory when the estimated request plus configured output allowance reaches 80% of an explicitly configured context size. Update the estimate after retrieval and show it separately for each comparison target.

### 5. Add fresh-prompt model comparisons

- Add “New Comparison” beside New Chat and New Response. Allow 2–4 distinct host/model pairs and one shared prompt, system instruction, generation configuration, image set, and source selection.
- Use `/api/chat` for every target with the same fresh conversation input. Resolve retrieval once per run and reuse the exact snapshot for all targets.
- Validate shared options against all selected targets before starting. Explain incompatibilities and retain the draft for correction; never silently remove images or change output format for individual targets.
- Persist the run, target identities, and request snapshots before dispatch. Start targets through the shared inference scheduler; one target’s failure must not cancel successful targets.
- Provide per-target Stop and Stop All. Save successful, failed, and stopped outcomes with their statistics and citations. Reopening results must not repeat requests.
- Display two columns on wide windows and a target switcher on narrow windows. Show response text, effective settings, elapsed time, available token statistics, and source references together.
- Save completed comparisons as grouped history entries supporting search, pinning, rename, confirmed deletion, and export. “Run again” creates a new run and preserves previous results.

## Interfaces and data compatibility

- Add typed records for messages, request settings, drafts, model identities, and comparison runs, with adapters for existing stored JSON.
- Provide storage operations for incremental message append/update, draft save/consume, paginated reads, search, and comparison lifecycle. Keep local identifiers and metadata outside Ollama request payloads.
- Add ordered migrations after schema version 10 for stable message identifiers, draft/attachment storage, full-text indexes, and comparison groups/targets.
- Backfill existing records transactionally while retaining message order and attachment relationships. Preserve unknown saved metadata and historical retrieval contents.
- Continue using the existing database-backup and upgrade-error workflow. Mark unfinished persisted requests as interrupted after restart; require an explicit user action to retry.
- Keep vector-layout access isolated behind the existing vector-storage adapter, retaining version checks and the public-query fallback.

## Validation and delivery

- **Correctness:** test both collection-only cleanup paths; deletion cancellation and active-request deletion; literal code preservation; streaming follow, manual scroll, and jump-to-latest.
- **Persistence:** test incremental writes without rewriting older messages/images, retry idempotency, migration rollback, draft attachment recovery, atomic draft consumption, and shutdown during pending writes.
- **Concurrency:** occupy all inference workers and verify model discovery and library reads still progress. Test shared catalog cancellation, stale-result suppression, model-use reservations, and mixed comparison success/failure.
- **UX:** test multiline paste, Enter/Shift+Enter, input methods, keyboard navigation, copy/export fidelity, search navigation, and draft reopening. Review 360-pixel layouts, wide layouts, light/dark themes, high contrast, and Arabic directionality.
- **Performance:** add reproducible fixtures for 10,000 saved conversations, a 1,000-message conversation with images, 10,000 library documents, and 50,000 vectors. Record read/save/search latency, memory, GTK heartbeat delays, and render counts. Require bounded page loads and writes proportional to changed messages; keep hardware-dependent timing results as comparison artifacts.
- **Retrieval quality:** add a reference corpus with answerable, unanswerable, follow-up, and misleading-source cases. CI uses recorded embeddings and expected passages. An explicit live-evaluation command accepts host/model identifiers, records digests, and reports recall@6, ranking quality, citation support, and answer correctness for human review.
- **Builds:** run core/data compatibility tests on Python 3.11 and full GTK tests in GNOME 50. Validate clean Flatpak builds on x86_64 and aarch64 using the corresponding [GitHub-hosted runners](https://docs.github.com/en/actions/reference/runners/github-hosted-runners). Retain logs and failure screenshots.
- Update translations, shortcuts, README examples, screenshots, and release metadata alongside each phase. Deliver phases as ordered, reviewable changes: save the plan first, then correctness, foundations, everyday workflows, and comparisons.


## Implementation record

The implementation, regression fixtures, CI jobs, translations, screenshots, and release metadata are in the project. See [stabilization-validation.md](stabilization-validation.md) for local test/build evidence, performance and retrieval reports, and the Python 3.11/x86_64 checks that remain for CI.
