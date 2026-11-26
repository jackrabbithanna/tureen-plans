# Model to Model Conversation

Implemented for Gnollama 0.16.0 with database schema 12.

## User workflow

Choose **New Model to Model Conversation**. Model A and Model B each have a host,
model, visible multiline system prompt, thinking controls, and independent
advanced generation settings. The same host/model pair can occupy both slots.
Setup cards appear side by side on wide windows and stack on narrow windows.

Enter an opening prompt and choose **Rounds**, defaulting to 5 with a range of
1–100. One round contains A's response followed by B's response. The first
release accepts text only; images, knowledge retrieval, tool calling, and
structured-output modes are excluded.

Each participant receives its own system instructions. A receives the opening
prompt, while B begins with A's first answer. Subsequent requests retain each
participant's history, mapping its own replies to assistant messages and the
other participant's answers to user messages. For example:

| Request | Messages after the participant's system instructions |
| --- | --- |
| A, round 1 | user: opening prompt |
| B, round 1 | user: A1 |
| A, round 2 | user: opening prompt; assistant: A1; user: B1 |
| B, round 2 | user: A1; assistant: B1; user: A2 |

Only answer text is included in these histories. Thinking, API details, local
metadata, and unsuccessful attempts never become prompts. Text and code retain
their original whitespace. A nonempty response completed because of its output
token limit can be handed off. An empty or tool-only answer requires retry.

The transcript identifies participant, model, host, round, and attempt, with
copy actions, thinking, context estimates, and response diagnostics. Saved
transcripts initially load 50 messages and support earlier-message loading and
search anchors. Active transcripts retain a bounded latest page while following
new responses; manually loaded history stays available while reading it.

## Run lifecycle and recovery

- **Pause** lets the active response finish and saves it before waiting. A pause
  before dispatch starts no model request and does not retain a placeholder.
- **Resume** explicitly continues the next turn, including after reopening.
- **Stop** cancels immediately, saves available partial output, and ends the run.
- **Retry turn** repeats an unsuccessful turn using the original input and
  settings. Previous attempts remain visible; only a successful attempt advances
  the conversation.
- **Run Again** creates an editable draft with the original configuration and
  opening prompt. Existing results remain unchanged.

Configuration and round limits remain fixed during a run, including while
paused. Closing during generation saves available partial text as interrupted.
Startup marks unfinished persisted requests interrupted. An abrupt crash can
lose unsaved streaming text, but completed turns survive. Nothing restarts
automatically; interruption between turns offers Resume, while an interrupted
attempt offers Retry turn.

History is sent in full without client-side trimming or summarization. The
existing approximate context warning appears at 80% of an explicitly configured
context window. It is advisory; server behavior still determines truncation or
context-limit failures. Unset generation fields retain server/model defaults.

## Implementation and compatibility

The controller uses the shared inference scheduler and request runner. It
persists an attempt before dispatch, then commits the response and progress
together before scheduling another request. A failed storage write blocks
handoff until the existing save-retry flow succeeds. Retrying persistence does
not repeat a network request. Cancellation, pause, and deletion are checked
across asynchronous boundaries.

Schema 12 adds `model_conversation_runs` and `model_conversation_attempts`.
The parent chat uses kind `model_conversation`; immutable participants, rounds,
and editable-copy settings live in its options. Attempt records identify the
turn, attempt number, input message, response message, and outcome. Unique
indexes prevent multiple active attempts or successful attempts for one turn.
Ordinary message rows preserve search, paging, export, and cascading deletion.
Request histories are reconstructed from successful turns rather than stored
repeatedly as growing copies.

Drafts use the same revisioned storage and atomic consumption as other modes.
Model conversations have a separate Recent section and share Drafts and Pinned.
They support search, rename, deletion, and Markdown/JSON export. JSON retains
the existing version-1 envelope with additive run and attempt metadata. Both
export formats exclude credentials and credential references.

Saved host/model selections are revalidated before resuming or retrying. A
missing model or changed server address blocks continuation instead of silently
substituting a destination. Credentials are resolved through the existing
credential service, separately from saved configuration.

The schema upgrade uses the existing transactional migration and backup flow.
Older conversations, comparisons, vector indexes, sources, and settings remain
supported. No additional dependency or external service is required.

## Validation

The dedicated regression suite covers exact histories and round counts,
independent settings, identical model pairs, pause before dispatch and during a
response, final-turn completion, stop, failure and retry, empty answers, partial
recovery, save-error retry, draft consumption, deletion, migration from schema
11, export/search, paginated transcripts, and responsive layouts.

`tools/review_layout.py` captures real GTK setup and paused transcripts with
fixture data, including 360-pixel layouts, light/dark themes, Arabic direction,
and expanded API details. These checks mock inference; they establish client
behavior and layout, not the quality of a live model conversation.

Verified on 2026-09-11:

- Full GNOME 50 aarch64 regression suite: **224 tests passed in 60.987 seconds**,
  with a required GTK display and no skipped tests. This includes 24 dedicated
  model-conversation tests and all existing regression and translation checks.
- Clean aarch64 Flatpak build: passed, including AppStream metadata composition
  and installation of the new modules and all 14 translation catalogs.
- Python 3.11 syntax parsing and GTK UI XML parsing: passed. An actual Python
  3.11 runtime and x86_64 build were not run locally; those remain CI coverage.
- Thirteen real GTK captures per language: passed in English and Arabic.
  Reports: [English](validation/model-conversation-layout.json) and
  [Arabic](validation/model-conversation-layout-ar.json). Heartbeat measurements
  include synchronous screenshots and window resizing, so they are not a
  streaming-performance benchmark.

The final review also checks that a completed bubble recovers the authoritative
response text and thinking if early streaming updates were missed while the UI
was busy. Normal chats, comparisons, model discovery, and their existing layout
regressions pass alongside the new mode.
