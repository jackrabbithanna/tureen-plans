# Stabilization validation

The implementation plan is recorded in [stabilization-improvement-plan.md](stabilization-improvement-plan.md). Database schema 11 adds message identities, drafts and their attachment bytes, search indexes, and comparison targets after the existing migrations. Existing conversations, unknown message metadata, attachment associations, collections, vectors, tool rounds, and retrieval snapshots remain supported.

## Automated checks

The complete GNOME 50 regression suite passed **200 tests**, with required GTK coverage enabled and no skips, on aarch64 using Python 3.13.14. Tests use temporary databases and loopback HTTP fixtures. Coverage includes migration rollback and backups, ordered write retry, tool continuations, stop/quit, collection-only cleanup, preservation of pinned and renamed chats, deletion confirmation, literal code, scrolling, draft revisions and attachment recovery, sidebar icons and draft-menu actions, pending imports during send/close/discard, search/export, bounded message pages, model catalog cancellation, inference saturation, comparison failures and reopening, responsive response layouts, recent-history grouping, and all 14 translation catalogs and installed launchers.

A clean local aarch64 Flatpak build also completed successfully, including AppStream metadata composition. CI contains a Python 3.11 core compatibility job and native GNOME 50 Flatpak jobs on x86_64 and aarch64. The remote CI matrix has not been run from this workspace. The current machine does not have a Python 3.11 interpreter; the minimum-version check and compatibility job are included rather than presenting the local Python 3.13 run as Python 3.11 evidence.

## Model-selection follow-up

Model names are published after the list request, before selected-model capability checks. Discovery has its own two-worker pool; shared subscribers use futures without occupying additional workers. Empty results are not cached, cancelled requests cannot accept new subscribers, and capability expiry applies to open selectors as well as the catalog. Host edits preserve selections by saved host identity, and comparison editors show discovery errors without issuing hidden editor lookups.

The regression fixtures verify that 100 names appear while the first capability response is held, four comparison targets share one list request, forced refreshes coalesce, and another host and control reads remain responsive. They also cover empty-list retries, independent cancellation, digest/time expiry, and host edits. Actual X11 mouse and keyboard events against an empty GTK dropdown both triggered a new request and populated the selector. These checks use isolated fixtures and mocked responses.

## Reproducible performance fixture

Run `python3 tools/benchmark_workspace.py --output workspace-benchmark.json` in the configured Python or SDK environment. It creates and removes its own database. It inserts 10,000 conversations, 10,000 documents, a 1,000-message conversation with attachment BLOBs, and 50,000 vectors. A trigger rejects updates to older messages while measuring the one-message append.

Observed aarch64 results, in milliseconds:

| Operation | Time |
| --- | ---: |
| History page, 100 rows | 3.869 |
| Message page, 50 rows | 5.236 |
| Conversation search | 3.369 |
| Document page, 100 rows | 9.325 |
| Append after 1,000 messages | 2.306 |
| Search 50,000 vectors | 501.435 |

Peak resident memory was 68,228 KiB. These timings are machine-dependent comparison artifacts, not portable performance guarantees. The fixture includes explicit bounded-read and unchanged-message-write assertions.

## Retrieval reference

Run `python3 tools/evaluate_retrieval.py`. The versioned corpus includes answerable, unanswerable, follow-up, misleading-source, and untrusted-document examples. Hand-authored recorded embeddings make ranking regressions deterministic. The current recorded run achieved recall@6 **1.0** and mean reciprocal rank **1.0** on answerable cases. Unanswerable cases have no expected answer passage and are excluded from those averages.

These numbers validate the stored-vector retrieval path, not the quality of a live embedding or language model. `--live-host`, `--embedding-model`, and optional `--answer-model` explicitly opt into live evaluation. Its JSON report records model identities/digests, passages, expected answers, and generated answers. Citation support and answer correctness are marked for human review rather than assigned an invented automated score.

## Layout review

`tools/review_layout.py` renders actual GTK widgets from isolated fixtures. It verifies that a 1,000-message conversation initially creates 50 message rows, checks composer allocation and equal comparison response widths, records GTK heartbeat intervals, and captures wide/light, narrow/dark, comparison, expanded API details, and RTL layouts. `--language ar` builds and uses the Arabic catalog. `ADW_DEBUG_HIGH_CONTRAST=1` enables the high-contrast probe.

The recent-history and response-layout follow-up separates Recent chats from Recent comparisons, with translations in all 14 catalogs. Four GTK regression tests cover section ordering and pin/unpin, equal comparison columns, chat and comparison resizing, long user messages, Thinking expansion, and wrapped API details. They verify that long code lines retain their text and lose their horizontal scrollbar once the window is wide enough. Updated screenshots were reviewed at wide and narrow sizes, including Arabic RTL.

The review found and fixed a composer allocation bug and a code-toolbar width issue. GTK heartbeat measurements in the layout report include synchronous screenshot rendering and resizing; interpret them separately from ordinary streaming delivery, which is coalesced at 50 ms. Screenshots are fixture output, with mocked model responses and no user data.
