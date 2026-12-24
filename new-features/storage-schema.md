# Storage schema for the re-architected app

**Draft 3, 2026-11-27.** This is the design of the database that the [re-architecture](decisions/re-architecture-scope.md) starts from. Nothing here is built. The first draft's ten open questions were gone through the same day; the answers are in [Open questions](#open-questions) and worked into the text. Lines still marked **proposed** have not been discussed. Draft 3 adds the columns of the [settings tables](#settings), all proposed.

Jump to: [What is decided](#what-is-decided) · [The picture](#the-picture) · [Tables](#tables) · [How it is written](#how-it-is-written) · [How it is read](#how-it-is-read) · [The upgrade](#the-upgrade) · [Checking](#checking) · [Open questions](#open-questions)

## What is decided

All on 2026-11-27, in [Re-architecture scope](decisions/re-architecture-scope.md#ra3-what-happens-to-stored-messages) (C58). This page designs within them.

| Decided | |
| --- | --- |
| The record | A run's numbered event log. `messages` is derived from it. |
| The schema | Whatever is best for the re-architected app; not adapted from today's tables. |
| Shared tables | `runs`, `run_events`, `artifacts`. |
| The per-type run tables | Gone: `decision_runs`, `image_runs`, `model_conversation_runs`, `model_conversation_attempts`, `comparison_targets`, `message_images`. |
| `messages` | Lean: what search, export and a model's context need. A tab replays the log. |
| Run order | An ordinal for each run in its session. |
| Guarantees | The engine's to keep, as the only writer, with partial indexes behind the important ones. |
| Current messages | The derived table marks which messages are current; a run may supersede earlier ones. |
| Deleting a session | Removes its log, derived rows, artifacts and search entries. |
| Old sessions | Not migrated. Their rows, and old drafts, are deleted at the upgrade. Hosts, collections and keys are kept. The upgrade's backup file is kept, and the warning says so. |
| Bytes | Stored as artifacts and fetched by id ([specification](engine-protocol.md#bytes)). **Kept as files in the data folder,** not in the database. Nothing in the event log is bytes. |
| One run at a time | A session has at most one unfinished run, and the database enforces it. |
| The table's name | `sessions`, replacing `chats`. |
| Settings | In the database, as tables ([Settings storage](decisions/settings-storage.md), A5). |

## The picture

One database, `tureen.db`, as today: SQLite in WAL mode, versioned by `PRAGMA user_version`, upgraded by the list of migrations in `src/database.py`. Beside it, new, a folder of artifact files. The daemon is the only writer of both ([process model](decisions/process-model.md)). The search provider reads the database read-only.

```
sessions ──< runs ──< run_events      the record of what happened inside a run
              │  └──< run_changes     the record of what changed, seen from outside
              ├──< artifacts ·· a file each, in the data folder
              └──< messages ──< message_artifacts      derived
sessions ──< drafts ──< draft_artifacts                not history
title_search, message_search                           derived
settings                                               not history
```

| Kind of table | Tables | Rule |
| --- | --- | --- |
| **Record** | `sessions`, `runs`, `run_events`, `run_changes`, `artifacts` and their files | The truth. Appended to; a row is not rewritten once its run has moved on. |
| **Derived** | `messages`, `message_artifacts`, `title_search`, `message_search`, and the summary columns of `runs` | Can be dropped and rebuilt from the record. Never read to decide what happened. |
| **Not history** | `drafts`, `draft_artifacts`, `settings` | Unsent input, and settings. Never logged. |
| **Unchanged** | `hosts`, the knowledge and collection tables, the vector tables | Outside this design. |

Conventions, kept from today: ids are text (UUIDs); times are seconds as `REAL`; structured values are JSON in `TEXT`; foreign keys are on, and deleting a parent deletes its children.

## Tables

The SQL below was loaded into SQLite 3.46 and exercised when each draft was written ([Checking](#checking)).

### `sessions`

**Decided on 2026-12-02:** agent sessions have the kind `agent` ([step 4](development/step-4.md#wp-102-the-session-and-its-tool-set)); a recipe's run lives in an `agent` session too (my reading, not asked). The preset, the tool set and the system prompt are among the session's settings.

**As built in step 4 (2026-12-04):** `sessions.kind` has no `CHECK`, so no migration was needed (WP-102). An agent session's settings hold its next run's `request` (`preset`, `tools`, `system`, `thinking`), its `overrides`, its `allowedModels` and its `roles`; each run fixes what it uses in its own record as it starts. A run of kind `recipe` lives in an `agent` session, titled by the recipe's name.

Replaces `chats`. The id is the protocol's `contextId` and `threadId`.

```sql
CREATE TABLE sessions(
    id TEXT PRIMARY KEY,
    kind TEXT NOT NULL,
    title TEXT NOT NULL,
    is_pinned INTEGER NOT NULL DEFAULT 0,
    origin TEXT NOT NULL DEFAULT 'window' CHECK(origin IN ('window', 'cli', 'mcp')),
    settings TEXT NOT NULL DEFAULT '{}',
    created_at REAL NOT NULL,
    updated_at REAL NOT NULL);
CREATE INDEX sessions_recent ON sessions(is_pinned DESC, updated_at DESC, id);
```

Decided on 2026-11-27: the table is `sessions`. "Session" is the word in the plans, the protocol and the interface, and the table holds more than chats.

- `kind` is which section of the sidebar the session belongs to, as `chats.kind` is today. A run has a kind of its own; whether the two can differ is with [Sections, names and where tools run](decisions/sections-names-and-tools.md).
- `settings` is the defaults for the session's next request: target, system prompt, options. It replaces `model`, `system_prompt`, `host_id` and `options`. It is not a record of any past request; each run keeps its own. It is the session's layer of [settings](#settings); its shape is decided in [the layering rule](decisions/settings-storage.md#a-sessions-settings).
- `origin` is where the session was started (decided on 2026-11-27). The history shows `window`; the activity list shows `cli` and `mcp`, which are removed after 30 days by default. `--save` on a command sets `window`. Whether the two lists need an index of their own is not looked at.
- Renaming, pinning and changing settings are ordinary updates. They are not events.

### `runs`

One row for each run: the A2A task.

```sql
CREATE TABLE runs(
    id TEXT PRIMARY KEY,
    session_id TEXT NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    ordinal INTEGER NOT NULL,
    kind TEXT NOT NULL,
    state TEXT NOT NULL,
    status_message TEXT,
    generation INTEGER NOT NULL DEFAULT 1,
    last_sequence INTEGER NOT NULL DEFAULT 0,
    request TEXT NOT NULL,
    usage TEXT,
    created_at REAL NOT NULL,
    updated_at REAL NOT NULL,
    finished_at REAL,
    UNIQUE(session_id, ordinal));
CREATE UNIQUE INDEX runs_one_open ON runs(session_id)
    WHERE state IN ('TASK_STATE_SUBMITTED','TASK_STATE_WORKING',
                    'TASK_STATE_INPUT_REQUIRED','TASK_STATE_AUTH_REQUIRED');
CREATE INDEX runs_by_state ON runs(state, created_at DESC);
```

| Column | Holds | Record or derived |
| --- | --- | --- |
| `ordinal` | The run's place in its session, from 1. Replaces `position`. | Record |
| `kind` | `chat`, `comparison`, `conversation`, `decision`, `image`; later `agent`, `recipe`, `tool`. **As built:** `tool` since step 3, `agent` and `recipe` since step 4. | Record |
| `state` | A2A's state, spelled as on the wire. No mapping to maintain. | Record |
| `status_message` | Why the run is waiting, for a person: A2A's `status.message`, as JSON. | Record |
| `generation` | A2A's counter. | Record |
| `last_sequence` | The number of the run's last stored event. | Derived |
| `request` | The request record the run started from, as JSON. A copy of what the first event echoes, kept here so that a list of runs can show what was asked without reading the log. | Derived |
| `usage` | Token counts and cost, added up from the run's closing events, as JSON. For lists. | Derived |

Two guarantees are in the indexes:

- **A run's place is unique in its session** (`UNIQUE(session_id, ordinal)`).
- **A session has at most one run that is not finished** (`runs_one_open`). Decided on 2026-11-27. This replaces the old rule of one running attempt in a conversation, and widens it to every type. A second request to a session with a run in progress is steering for that run, or is refused. A comparison is one run with several models in it, so it is not affected. A session's history is a straight line.

`runs_by_state` serves A2A's `ListTasks` by state, and the daemon's check at start for runs it died in.

### `run_events`

The log. One row for each stored AG-UI event.

```sql
CREATE TABLE run_events(
    session_id TEXT NOT NULL,
    ordinal INTEGER NOT NULL,
    sequence INTEGER NOT NULL,
    stretch_id TEXT NOT NULL,
    type TEXT NOT NULL,
    at REAL NOT NULL,
    event TEXT NOT NULL,
    content TEXT,
    PRIMARY KEY(session_id, ordinal, sequence),
    FOREIGN KEY(session_id, ordinal) REFERENCES runs(session_id, ordinal) ON DELETE CASCADE
) WITHOUT ROWID;
```

**The key was changed after [D13](experiments/d13/results.md); decided on 2026-11-27.** The first draft keyed the log by run id and sequence. Run ids are random, so a session's runs lay scattered across the table, and reading a session from a cold SD card took six to seven times what today's `messages` takes. Keyed by the session and the run's place in it, a session's log lies together and reads three to five times faster. A run is still found by its id: `runs` gives its session and ordinal.

| Column | Holds |
| --- | --- |
| `session_id`, `ordinal` | Which run: its session and its place there, as on `runs`. |
| `sequence` | The event's number in the run, from 1, rising by exactly 1. |
| `stretch_id` | AG-UI's `runId`. Needed because `RUN_ERROR` carries no ids. |
| `type` | The event's type, copied out of it so that rows can be found without parsing JSON. |
| `event` | The AG-UI event, exactly as it was checked against the schema and sent. |
| `content` | Only on a start event (`TEXT_MESSAGE_START`, `REASONING_MESSAGE_START`, `TOOL_CALL_START`): the pieces that followed it, joined. |

**Where the text itself is kept.** AG-UI's content events are passing: they have no number and are not stored one by one ([specification](engine-protocol.md#numbering-sequence)). But a message's end event carries no text, so the text has to be kept somewhere. It is kept in `content`, on the row of the start event it follows. While a message is being written, the daemon adds to that one value about once a second, and at the end event (decided on 2026-11-27), so that a crash loses at most the last second of text. Once the end event is stored, the value is not touched again. This is the one place a row of the log changes after it is written.

On replay, a start event that has `content` is followed by one passing content event built from it. That is exactly what the specification promises a late joiner.

**A message sent to a working run** is in the log as what it is: a text message with the role `user`, written when the engine takes it into account (decided on 2026-11-27; [specification](engine-protocol.md#sending-to-a-working-run)). Its text is in `content` like any other message's. When it arrived is in `run_changes`.

The primary key serves every read of the log. A run after a number is `WHERE session_id = ? AND ordinal = ? AND sequence > ?`, and a whole session in order is `WHERE session_id = ?`; each is a single range scan.

### `run_changes`

The outside view's own history: one row each time `generation` rises.

```sql
CREATE TABLE run_changes(
    run_id TEXT NOT NULL REFERENCES runs(id) ON DELETE CASCADE,
    generation INTEGER NOT NULL,
    at REAL NOT NULL,
    change TEXT NOT NULL,
    PRIMARY KEY(run_id, generation)) WITHOUT ROWID;
```

`change` is the A2A update as it was sent on `SubscribeToTask`: a status update, an artifact update, or a message a client sent. It exists because that stream is built from the first version ([C53](open-questions-before-development.md)) and must continue after a `generation`, and because a message sent to a run is an A2A fact that an AG-UI event does not always record. It is small: a chat turn adds four or five rows.

### `artifacts`

Everything that is bytes: generated images, attached images and files, a draft's images, a decision's answers, a final text kept under a handle.

```sql
CREATE TABLE artifacts(
    id TEXT PRIMARY KEY,
    session_id TEXT REFERENCES sessions(id) ON DELETE CASCADE,
    run_id TEXT REFERENCES runs(id) ON DELETE CASCADE,
    name TEXT,
    media_type TEXT NOT NULL,
    size INTEGER NOT NULL,
    sha256 TEXT NOT NULL,
    created_at REAL NOT NULL);
CREATE INDEX artifacts_by_run ON artifacts(run_id);
CREATE INDEX artifacts_by_session ON artifacts(session_id);
```

- `id` is what `tureen:artifact/<id>` names. `name` is the handle a person and a model see (`image#1`, `text#2`); an attachment has none.
- `run_id` is empty for something not yet used by a run: a draft's image, or what a client stored with `artifacts/write` ahead of its request. It is filled in when a run takes it.
- `sha256` is the digest of the file's bytes, so that a damaged or swapped file can be told. **Proposed.**

**The bytes are files** (decided on 2026-11-27, against this page's first leaning). The row is in the database; the bytes are one file for each artifact in the data folder, **proposed** as `artifacts/<first two characters of the id>/<id>`, readable by the user only. The database stays small and a large image is not a large write to its log.

A file and its row are written apart, so a crash can come between them. Decided on 2026-11-27: **the file first, then the row, and strays are swept.**

| Step | Rule |
| --- | --- |
| Storing | The file is written under its id and synced. Then the row is inserted, in the transaction with the event that names it. |
| After a crash | At worst there is a file with no row. A row never names a missing file. |
| The sweep | When the daemon starts, it removes files that have no row. It also removes rows, with their files, that no run and no draft has taken within a time (**proposed:** a day). |
| Deleting a session or a draft | The engine notes the artifact ids, deletes the rows, then removes the files. A crash in between leaves strays for the sweep. |

What follows from files:

- **A copy of the database is no longer a copy of everything.** The upgrade's backup, and anyone's own backup of `tureen.db`, hold no images. The folder has to be copied too.
- **An image is no longer written in one transaction with its event.** The order above is what stands in for that.
- No client is given a path. Bytes still travel only by `artifacts/read` and `artifacts/write`, so a contained command, the Flatpak and a native command attached to the Flatpak's daemon are unaffected. The data folder is already hidden from contained commands ([D8](experiments/d8/results.md)).
- **Nothing in the log holds bytes** (decided on 2026-11-27). An image a client sends small, inside its request, is stored as an artifact on arrival, and the echoed request names it by `url`. The [specification](engine-protocol.md#bytes) is amended to match.

**Found on 2026-11-28 (WP-12):** deleting an artifact row scans `draft_artifacts` and `message_artifacts`, which have no index on `artifact_id`; `drafts` has none on `session_id`; and nothing in the database stops two artifacts of a session sharing a handle. The next schema version (WP-13's) adds the three indexes and a unique index on `artifacts(session_id, name)` where a name is set.

### `messages` and `message_artifacts`

Derived, and lean.

```sql
CREATE TABLE messages(
    uid TEXT PRIMARY KEY,
    session_id TEXT NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    run_id TEXT NOT NULL REFERENCES runs(id) ON DELETE CASCADE,
    position INTEGER NOT NULL,
    is_current INTEGER NOT NULL DEFAULT 1,
    role TEXT NOT NULL,
    name TEXT,
    content TEXT NOT NULL DEFAULT '',
    tool_calls TEXT,
    tool_call_id TEXT);
CREATE UNIQUE INDEX messages_current ON messages(session_id, position) WHERE is_current;
CREATE INDEX messages_by_run ON messages(run_id);
CREATE TABLE message_artifacts(
    message_uid TEXT NOT NULL REFERENCES messages(uid) ON DELETE CASCADE,
    position INTEGER NOT NULL,
    artifact_id TEXT NOT NULL REFERENCES artifacts(id) ON DELETE CASCADE,
    PRIMARY KEY(message_uid, position)) WITHOUT ROWID;
```

- `uid` is AG-UI's `messageId`.
- `position` is the message's place in the conversation. **One current message at each place** (`messages_current`) replaces the old rule of one completed attempt for a turn. A run that supersedes a message clears `is_current` on the old one and puts its own at the same place. The log keeps both. **Step 9 (noted on 2026-12-13):** no column changed for replaced turns. The reader works out which runs were replaced from the log by the store's own rule (`reader.replaced_runs`; a run that never began replaces nothing), a chat now sends `supersedes` (Run Again and Edit), and the chat kind refuses one that names current messages which are not a whole tail of the session's current turns ([WP-225](development/step-9.md#wp-225-replaced-turns-in-the-chat-and-the-export), [WP-226](development/step-9.md#wp-226-run-again-and-edit)).
- What is left out, on purpose: thinking, token counts, timings, log probabilities, the request as sent. A tab gets those from the log.
- `message_artifacts` is the images and files of a message, in order, so that a model's context can be built without the log.

Used by: building what is sent to a model (current messages of the session, in order); search; export; the sidebar's preview. **Step 9 (noted on 2026-12-13):** a chat's Markdown export has current turns only; its JSON export has every message, one of a replaced turn carrying `"replacedBy": <the id of the run that replaced it>` ([WP-225](development/step-9.md#wp-225-replaced-turns-in-the-chat-and-the-export), `52a1bc6`).

### Search

```sql
CREATE VIRTUAL TABLE title_search USING fts5(session_id UNINDEXED, title, tokenize='unicode61');
CREATE VIRTUAL TABLE message_search USING fts5(session_id UNINDEXED, message_uid UNINDEXED, content, tokenize='unicode61');
```

As today, with `chat_id` renamed. Only current messages are indexed. The search provider reads titles only unless `search.message_text` is on, and then only what the user and the model wrote: it joins to `messages` and leaves out tool results (decided on 2026-11-27). The engine keeps them in step in the same transaction that changes `messages` or a title.

**Proposed on 2026-12-06, for [step 8](development/step-8.md#wp-208-the-quick-ask-session):** a fourth session origin, `quick`, for quick ask's exchange. No list or search shows it; it is deleted when quick ask closes and swept when the daemon starts; Continue changes it to `window`. The search provider's reader holds the schema's version as one number and returns nothing at any other.

**As built on 2026-12-11 (WP-208): version 31.** `sessions.origin` takes `quick`. No listing, search, completion, count, export, pin or Clear History takes a session of it (`history.QUICK`, `is_listed`; `sessions/list` with no origin means every origin but it); `search_reader.SCHEMA_VERSION` is 31.

**Found on 2026-11-28 (WP-14).** Search entries are removed by `message_uid` or `session_id`, not by rowid: `messages` and `sessions` have text keys, so VACUUM may renumber their rowids. Those FTS columns are unindexed, so each removal reads the table; it happens on replace, rename, delete and rebuild, not on an ordinary turn. `messages` has no index on `session_id`, so the cascade from deleting a session scans it. Both are left for the upgrade's schema version (WP-40) to settle: an integer key on `messages` used as the FTS rowid, and the index. Tool results are kept out of `message_search` itself, which is stricter than the page's "joins to `messages`".

### Drafts

```sql
CREATE TABLE drafts(
    id TEXT PRIMARY KEY,
    mode TEXT NOT NULL,
    session_id TEXT REFERENCES sessions(id) ON DELETE CASCADE,
    text TEXT NOT NULL,
    settings TEXT NOT NULL,
    targets TEXT NOT NULL,
    revision INTEGER NOT NULL,
    updated_at REAL NOT NULL);
CREATE TABLE draft_artifacts(
    draft_id TEXT NOT NULL REFERENCES drafts(id) ON DELETE CASCADE,
    position INTEGER NOT NULL,
    artifact_id TEXT NOT NULL REFERENCES artifacts(id) ON DELETE CASCADE,
    PRIMARY KEY(draft_id, position)) WITHOUT ROWID;
```

`drafts` keeps today's shape, with `chat_id` renamed. Decided on 2026-11-27: **a draft's images are artifacts with no run,** stored when they are added, and `draft_images` goes. Sending the draft hands the same artifacts to the run, with nothing copied, in the transaction that creates the run and consumes the draft. Discarding a draft removes its artifacts.

### Settings

Decided on 2026-11-27 ([A5](decisions/settings-storage.md)): **settings are kept in the database, as tables.** Which tables was decided the same day from the [settings inventory](settings-inventory.md#the-tables-this-gives). **Their columns, below, were accepted the same day** as designed, with the answers in [Open questions](#open-questions).  The SQL was loaded and exercised like the rest ([Checking](#checking)).

Secrets stay in the keyring. Window state (size, maximized) is not in the database: it is in GSettings, since only the window reads it ([SS8](decisions/settings-storage.md#ss8-is-anything-left-for-gsettings)).

Three things are the same in every table here:

- **A profile** is one of `tab`, `cli`, `mcp`, `agent` ([Policy](architecture.md#policy)).
- **How a row arrived** is two columns. The first says by what: `preferences`, `approval` (an answer on an approval card or prompt), `command` (`tureen settings`), `import`, or `default` (written when the database was made). The second names it: for an approval, the run's id. This is the record [SS7](decisions/settings-storage.md#ss7-settings-the-agent-must-not-change) asks for. **Step 9 (noted on 2026-12-13):** a settings import writes `import` with the file's name, from the window and from `tureen settings import` alike; nothing writes `command`. Hosts and roles record no origin ([WP-228](development/step-9.md#wp-228-import-what-is-applied-and-what-waits)).
- **Only the daemon writes them.** A client changes a setting by asking it.

#### `settings`: single values

```sql
CREATE TABLE settings(
    key TEXT NOT NULL,
    profile TEXT NOT NULL DEFAULT '' CHECK(profile IN ('', 'tab', 'cli', 'mcp', 'agent')),
    value TEXT NOT NULL,
    set_by TEXT NOT NULL CHECK(set_by IN ('preferences', 'approval', 'command', 'import', 'default')),
    set_ref TEXT,
    updated_at REAL NOT NULL,
    PRIMARY KEY(key, profile)) WITHOUT ROWID;
```

- `value` is JSON.
- `profile` empty means every profile. A row for one profile wins over it.
- **A row exists only for what somebody set** (decided). Defaults are in the code, with each setting's description, so that changing a default in a later version reaches everyone who never touched it.

A value is found in this order, first hit wins: the session's own override, where that setting allows one; the row for the profile; the row for every profile; the built-in default for the profile; the built-in default.

The keys, from the inventory. Names and defaults are proposed; a default the plans give is marked.

| Key | Value | Default | For each profile | A session may override |
| --- | --- | --- | --- | --- |
| `default_model` | A model's name, on the default host | none | | |
| `limits.max_tool_calls` | Number | 20; 50 for `mcp` (plans) | Yes | Yes |
| `limits.max_turns` | Number | 12 (plans) | Yes | Yes |
| `limits.parallel_tool_calls` | 1 to 4 | 2 (plans) | Yes | Yes |
| `limits.chat_tool_rounds` (proposed on 2026-11-30 in place of `chat.toolRounds`, to match the keys as built) | 1 to 50 (my range) | 8 (decided), for `tab` | Yes | Yes |
| `activity.keep_days` (proposed on 2026-12-01) | 0 to 3650 (my range); 0 keeps for ever | 30 (decided) | No | No |
| `activity.record_commands` (proposed on 2026-12-01) | on or off | on (decided, C22) | No | No |
| `limits.cost_budget` | Amount, or null | null (plans) | Yes | Yes |
| `approval.paid`, `approval.read`, `approval.write`, `approval.execute`, `approval.network` | `never`, `once_per_run`, `always` | `paid`: always (plans). `read`: never inside the run's folders. `write`: once per run (plans). `execute`: always (plans). `network`: always. | Yes | Yes |
| `approval.remember` | `call`, `run`, `always` | `call` (plans) | Yes | |
| `approval.wait_seconds` | Number | 300: five minutes (decided on 2026-11-27) | | |
| `agent.contain` | Switch | on | | |
| `agent.hide_home` | Switch | on (plans) | | |
| `agent.command_seconds`, `agent.command_seconds_max` | Number | 120 (plans); 3600 | | |
| `agent.system_prompt`, `conductor.system_prompt` | Text | built in | | Yes |
| `mcp_client.start_seconds`, `mcp_client.call_seconds` | Number | 60 (decided on 2026-11-27); 300 | | |
| `mcp_client.check_packages` | Switch | off | | **Not built** (C19 did not take the check; noted on 2026-12-04). |
| `mcp_server.http` | Switch | off (plans) | | |
| `mcp_server.http_port` | Number | 7750 (decided on 2026-11-27) | | |
| `notify.reply_finished` | Switch | off (plans) | | |
| `search.message_text` | Switch | off: titles only (decided on 2026-11-27) | | **Proposed on 2026-12-06:** beside it `search.enabled`, a switch, off ([step 8](development/step-8.md#wp-203-the-search-switches)). |
| `quick_ask.model` | Host and model, or null for the default | null | | **Decided on 2026-12-06:** kept as written; there is no "quick" role. |

**Proposed on 2026-12-02,** for step 4: `notify.approval` and `notify.run_finished` (switches, on) beside `notify.reply_finished`; `agent.system_prompt` is the editable part of the loop's prompt and `conductor.system_prompt` is not built, the preset's prompt being recorded with the session; `approval.remember` is removed. `limits.max_turns` gets its reader in WP-100 and its row in WP-105.

**Proposed on 2026-12-04,** for [step 5](development/step-5.md#wp-135-preferences-for-mcp-clients): `mcp_server.tools`, the names of the tools switched off for outside clients, empty to start with (all seven on: decided). `mcp_server.http` and `mcp_server.http_port` get their readers in WP-139. `activity.keep_days` is read for origin `mcp` too.
**As built in step 5 (2026-12-04):** `mcp_server.tools` is a setting of kind `names` (WP-135), one value for every profile and none for a session. `mcp_server.http` (off) and `mcp_server.http_port` (7750, 1024 to 65535) are global (WP-139). The listener's token is not a setting: it is kept in the keyring under a schema of its own, `io.github.jackrabbithanna.Tureen.HttpToken` (WP-140). A run's request may carry `askClient` (profile `mcp` alone, WP-137), and an answer given by an outside client is stored with `answeredBy: "client"` in the resume entry's metadata ([engine protocol](engine-protocol.md)). `activity.keep_days` is one value for both origins (WP-138).

**As built in step 4 (2026-12-04):** as proposed, and more. `notify.approval` and `notify.run_finished` (on) and `notify.reply_finished` (off) are switches on the General page under Notifications (WP-109). `agent.system_prompt` holds a shipped default in English, is read by the loop after the rules Tureen writes, and is not shown in Preferences; `conductor.system_prompt` was not built. `agent.max_output_tokens` is new (WP-106): a number, default 4096, 0 or empty leaving it to the host, for each profile, and a session may override it; it has no direction, so a recipe replaces it and does not tighten it. `approval.remember` was removed (WP-105); a stored row is ignored and `settings/clear` still removes it. `limits.max_turns` (12) and `limits.cost_budget` have rows on the Tools page. The registry as built is `settings_policy.py` and `settings_registry.py`.

The default host stays where it is, `hosts.is_default`. `default_model` is cleared when the default host changes.

#### `hosts`: whether a host is paid

```sql
ALTER TABLE hosts ADD COLUMN is_paid INTEGER;
ALTER TABLE hosts ADD COLUMN short_name TEXT;
CREATE UNIQUE INDEX hosts_short_name ON hosts(short_name);
```

Empty means "as the host's type says", which is the plans' default. 1 or 0 is the user's own answer.

#### `allowed_models`

```sql
CREATE TABLE allowed_models(
    id INTEGER PRIMARY KEY,
    profile TEXT NOT NULL CHECK(profile IN ('tab', 'cli', 'mcp', 'agent')),
    host_id TEXT REFERENCES hosts(id) ON DELETE CASCADE,
    model TEXT,
    added_by TEXT NOT NULL CHECK(added_by IN ('preferences', 'approval', 'command', 'import', 'default')),
    added_ref TEXT,
    added_at REAL NOT NULL,
    CHECK(host_id IS NOT NULL OR model IS NULL));
CREATE UNIQUE INDEX allowed_models_key ON allowed_models(profile, ifnull(host_id, ''), ifnull(model, ''));
```

| `host_id` | `model` | Means |
| --- | --- | --- |
| a host | a model | That model on that host. |
| a host | empty | Any model on that host. |
| empty | empty | Any configured host. |

- **No rows for a profile means nothing is allowed** (decided). There is no row for "every profile" here: a model allowed in a tab must not become allowed to an outside MCP client by default.
- When the database is made, an "any configured host" row is written for `tab`, `cli` and `agent`, marked `default`, and none for `mcp`. The plans give this for `tab` and `mcp`; `cli` and `agent` were decided on 2026-11-27.
- A session's own list, where it has one, is in the session's settings. It can only narrow the profile's list, never widen it; a recipe's list likewise.
- Deleting a host removes its rows.

#### `roles`

**Decided on 2026-12-02:** a fifth built-in role, `orchestrator`, of the chat kind: the model that runs an agent's loop when none is named.

```sql
CREATE TABLE roles(
    name TEXT PRIMARY KEY,
    kind TEXT NOT NULL CHECK(kind IN ('chat', 'decision', 'image', 'embedding')),
    host_id TEXT REFERENCES hosts(id) ON DELETE SET NULL,
    model TEXT,
    is_builtin INTEGER NOT NULL DEFAULT 0,
    updated_at REAL NOT NULL) WITHOUT ROWID;
```

- The four built-in roles (`writer`, `judge`, `illustrator`, `researcher`) are rows written when the database is made, unbound. A built-in role can be bound but not removed or renamed.
- A role with no `host_id` is unbound, and a run that needs it asks. Deleting a host unbinds its roles; the model's name is left behind and means nothing without a host.
- A tab's own bindings are in the session's settings and win over these.
- Roles are not policy: a binding only chooses among allowed models. So no record of how one arrived.

**As built in step 4 (2026-12-04), version 21 (WP-100):** built-in roles are rows, so `orchestrator` is added by a migration (`settings_store.migrate_roles`): a row of kind `chat`, built in, unbound. A role of that name a person had made becomes it, kind `chat`, its binding kept only when it was a chat role's. A session's own bindings are its settings' `roles`, written with `roles/set` and `roles/clear` with `contextId`.

#### `approval_rules`

One table for the three kinds of remembered answer (decided), since one check reads them all.

```sql
CREATE TABLE approval_rules(
    id INTEGER PRIMARY KEY,
    kind TEXT NOT NULL CHECK(kind IN ('tool', 'mcp_tool', 'command')),
    effect TEXT NOT NULL DEFAULT 'allow' CHECK(effect IN ('allow', 'deny')),
    profile TEXT NOT NULL DEFAULT '' CHECK(profile IN ('', 'mcp')),
    tool TEXT,
    host_id TEXT REFERENCES hosts(id) ON DELETE CASCADE,
    model TEXT,
    server_id TEXT REFERENCES mcp_servers(id) ON DELETE CASCADE,
    prefix TEXT,
    added_by TEXT NOT NULL CHECK(added_by IN ('preferences', 'approval', 'command', 'import', 'default')),
    added_ref TEXT,
    added_profile TEXT,
    added_at REAL NOT NULL,
    last_used_at REAL,
    CHECK((kind = 'tool' AND tool IS NOT NULL AND host_id IS NOT NULL AND model IS NOT NULL
           AND server_id IS NULL AND prefix IS NULL)
       OR (kind = 'mcp_tool' AND tool IS NOT NULL AND server_id IS NOT NULL
           AND host_id IS NULL AND model IS NULL AND prefix IS NULL)
       OR (kind = 'command' AND prefix IS NOT NULL
           AND tool IS NULL AND host_id IS NULL AND model IS NULL AND server_id IS NULL)));
CREATE UNIQUE INDEX approval_rules_key ON approval_rules(
    profile, kind, ifnull(tool, ''), ifnull(host_id, ''), ifnull(model, ''), ifnull(server_id, ''), ifnull(prefix, ''));
```

**Rebuilt in version 20 (WP-61, 2026-11-30).** The SQL above is version 18's. Version 20 makes the table again, every row kept with its id, with: a fourth kind, `site`, and a column `site` (a host name in lower case, matched whole; the rule names its `tool` too, so it covers that tool's calls to that site and no other tool's); a `tool` rule whose `host_id` and `model` are both empty, for a tool that uses no model (both or neither, never one); `site` in the unique index. The SQL as built is `TABLE` and `INDEX` in `src/rule_store.py`. Matching (`RuleDatabase.matching`): a `tool` rule matches the same tool with exactly the same host and model, and never an outside server's tool of the same name. Adding a rule that is there with the other effect changes that row's effect; removing a host removes its rules by the cascade, with no notice of the rules.

| `kind` | Filled in | The plans' words |
| --- | --- | --- |
| `tool` | `tool`, `host_id`, `model` | "This tool and model, always." |
| `site` | `tool`, `site` | "This site, always" (version 20). |
| `mcp_tool` | `tool`, `server_id` | "Always allow" for an outside tool. |
| `command` | `prefix` | "Always allow commands starting with." |

- `prefix` is a JSON list of words (`["meson", "test"]`), compared word by word with the command as parsed. Not text compared from the left, which `meson testx` would pass.
- `effect` is there because the protocol's answers include [`reject_always`](engine-protocol.md#the-answers-permitted) as well as `allow_always`. A `deny` wins over an `allow`.
- `added_ref` is the run whose approval made the rule, and `added_profile` the profile it was answered in. `last_used_at` lets Preferences show a rule nobody has needed for a year.
- Deleting a host or a server removes its rules.
- **Version 20, for step 2** (2026-11-30). Decided: a fourth kind, `site`, for "always allow fetching from this site", holding the site's host name. Proposed, mine: the column is `site`, lower case, matched whole; and the `tool` kind may have `host_id` and `model` both empty, for a tool that uses no model (`search_collection`, `list_models`, `view_image`), which the table above cannot store. The table is rebuilt in the migration, since SQLite cannot change a `CHECK`. Built in [WP-61](development/step-2.md#wp-61-rule-store-and-its-calls).
- **An outside MCP client is covered only by rules made for it** (decided on 2026-11-27). `profile` empty is a rule for the user's own work: tabs, commands and agent runs share those. `mcp` is a rule for MCP sessions. A rule answered in a tab never lets an outside client through.

#### `agent_folders`

```sql
CREATE TABLE agent_folders(
    id INTEGER PRIMARY KEY,
    path TEXT NOT NULL UNIQUE,
    trust TEXT NOT NULL DEFAULT 'ask' CHECK(trust IN ('read_only', 'ask', 'trusted')),
    network INTEGER NOT NULL DEFAULT 0,
    environment TEXT NOT NULL DEFAULT '{}',
    added_by TEXT NOT NULL CHECK(added_by IN ('preferences', 'approval', 'command', 'import', 'default')),
    added_ref TEXT,
    added_at REAL NOT NULL);
CREATE TABLE agent_folder_binds(
    folder_id INTEGER NOT NULL REFERENCES agent_folders(id) ON DELETE CASCADE,
    path TEXT NOT NULL,
    PRIMARY KEY(folder_id, path)) WITHOUT ROWID;
```

- The plans say "a trust level per folder; the strictest folder named in the command applies" and do not name the levels. The three here were proposed on this page and accepted on 2026-11-27: `read_only` (nothing is written there), `ask` (writes ask once per run, as the plans' default), `trusted` (writes run unasked). No level lets a command run unasked; that is what `approval_rules` is for.

**Changed on 2026-12-05, for [step 7](development/step-7.md#decided-on-2026-12-05).** "No level lets a command run unasked" holds only for a command that is not contained: inside the sandbox nothing is asked. A trust level governs the file tools' writes. **Proposed** there: a table `file_changes` for the content kept before each write ([WP-174](development/step-7.md#wp-174-writing-tools)); a column on `mcp_servers` for "run contained" ([WP-188](development/step-7.md#wp-188-a-stdio-mcp-server-contained)); a rule's "for this run" and `once_per_run` compared by source, path and command ([WP-172](development/step-7.md#wp-172-policy-for-paths-and-commands)).

**As built on 2026-12-05 (step 7).** Version 26 ([WP-174](development/step-7.md#wp-174-writing-tools)): the table `file_changes(id, run_id, tool_call_id, path, before_artifact, before_mode, after_sha256, changed_at, reverted_at)`, a run store's table, for the content kept before each `write` and `edit`. Version 27 ([WP-178](development/step-7.md#wp-178-the-git-tool-local-work)): two columns on `agent_folders`, `repositories TEXT` (a JSON list of every `.git` entry and bare repository the folder held when it was granted or last looked at from a window; NULL when none was recorded) and `git_held TEXT NOT NULL DEFAULT '[]'` (what the check after a command found, which holds the git tool until a window looks again). A folder's secret environment values are in the keyring, the row holding `{"secret": true}` ([WP-175](development/step-7.md#wp-175-the-command-runner)).
- `agent_folder_binds` is the folders bound back into the sandbox read-only when this is the working folder: `~/.cargo`, `~/.nvm`. Tureen suggests them and the user confirms once (decided on 2026-11-27, C32).
- `network` is whether contained commands in this folder have the network: off unless the user turns it on (decided the same day; the switch waits on a measurement). `environment` is a JSON object of the variables the user lets through to commands here, beyond the short fixed list: name and value, typed in the folder's settings, with a secret value held in the keyring and marked `{"secret": true}` as an MCP server's are (decided on 2026-11-27, C35). `network` is still a **proposed** column. `hosts.short_name` (decided the same day, C24) is the name typed after `--host`: made from the host's name, unique, editable in the window; the upgrade fills it in.
- `path` is as the daemon sees it. In the Flatpak that is a document-portal path, which is not the path a native install would store. The two keep separate databases, so they never meet.

#### `mcp_servers` and `mcp_server_tools`

```sql
CREATE TABLE mcp_servers(
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    transport TEXT NOT NULL CHECK(transport IN ('stdio', 'http')),
    command TEXT,
    arguments TEXT NOT NULL DEFAULT '[]',
    working_folder TEXT,
    environment TEXT NOT NULL DEFAULT '{}',
    url TEXT,
    headers TEXT NOT NULL DEFAULT '{}',
    is_enabled INTEGER NOT NULL DEFAULT 1,
    trust TEXT NOT NULL DEFAULT 'ask' CHECK(trust IN ('ask', 'ask_writes', 'never_ask')),
    start_seconds REAL,
    call_seconds REAL,
    protocol_form TEXT,
    protocol_probed_at REAL,
    added_by TEXT NOT NULL CHECK(added_by IN ('preferences', 'approval', 'command', 'import', 'default')),
    added_ref TEXT,
    added_at REAL NOT NULL,
    updated_at REAL NOT NULL,
    CHECK((transport = 'stdio' AND command IS NOT NULL AND url IS NULL)
       OR (transport = 'http' AND url IS NOT NULL AND command IS NULL)));
CREATE TABLE mcp_server_tools(
    server_id TEXT NOT NULL REFERENCES mcp_servers(id) ON DELETE CASCADE,
    tool TEXT NOT NULL,
    is_enabled INTEGER NOT NULL DEFAULT 1,
    trust TEXT CHECK(trust IN ('ask', 'ask_writes', 'never_ask')),
    PRIMARY KEY(server_id, tool)) WITHOUT ROWID;
```

- `arguments` is a JSON list. `environment` and `headers` are JSON objects from name to value. A secret one has no value there: `{"secret": true}`, and the value is in the keyring under the server's id and the name.
- `trust` is the plans' three levels, default "ask every call". A tool's own `trust`, when filled in, wins over its server's.
- `start_seconds` and `call_seconds`, when empty, are the global values. Starting runs from launching the server to the end of its handshake, and is 60 seconds unless changed (decided on 2026-11-27): a first run through `npx` or `uvx` downloads a package first. It is shown as a long task that can be cancelled, and a server that runs out of time says so and offers to try again with longer.
- `protocol_form` and `protocol_probed_at` are what [C57](open-questions-before-development.md) decided to keep: the form the server answered with, and when. Tureen writes them; the user does not.
- A row in `mcp_server_tools` exists only for a tool the user changed. A tool the server offers with no row is on, at the server's trust level.
- **Changing a server's `command`, `arguments` or `url` removes its rules and its tools' rows.** The rule "always allow this server's tool" was given to a particular program; a different program under the same name has not earned it. Decided on 2026-11-27.
- Import and export as `mcpServers` JSON read and write these rows. A server that arrives by import is marked so, and arrives with `is_enabled` off. Decided on 2026-11-27. **Step 9 (noted on 2026-12-13):** that form carries neither `contained`, `contained_folders`, `contained_network` nor `roots`; Tureen's settings file carries all four. A server added by a confirmed settings import is marked `import` with the file's name and arrives off; one changed by it is switched off in the same update ([WP-228](development/step-9.md#wp-228-import-what-is-applied-and-what-waits)).

**Changed on 2026-12-04, for [step 6](development/step-6.md#decided-on-2026-12-04).** A tool the server offers that the user has not accepted is **off**, not on: the line above that says otherwise is replaced. Accepting keeps a fingerprint of the tool's name, description, input schema and hints, and a tool whose fingerprint changes goes off until looked at. **Proposed**, for [WP-150](development/step-6.md#wp-150-the-server-list)'s migration: `mcp_servers.is_required`, `mcp_servers.model_answers`, a table for each server's tool list as last read with the accepted fingerprints, and the settings `mcp_client.idle_seconds` (600) and `mcp_client.max_tools` (40). The re-probe time is proposed at 30 days.

**As built on 2026-12-04 ([WP-150](development/step-6.md#wp-150-the-server-list), `e70d00f`, database version 23).** `mcp_servers` gains `is_required INTEGER NOT NULL DEFAULT 0` and `model_answers INTEGER NOT NULL DEFAULT 0`. A new table `mcp_server_tool_list(server_id → mcp_servers ON DELETE CASCADE, tool, definition TEXT NOT NULL, fingerprint TEXT NOT NULL, accepted TEXT, left_out TEXT, read_at REAL NOT NULL, accepted_at REAL)`, primary key `(server_id, tool)`, `WITHOUT ROWID`, keeps each tool as last read. A tool is *new* while `accepted` is null and *changed* while it differs from `fingerprint`; the mark is derived, not stored. The user's switch and trust level stay in `mcp_server_tools`. A server's name is `[A-Za-z0-9]+([-_][A-Za-z0-9]+)*`, at most 32 characters, unique case aside, never `tureen`. Its secret values are in the keyring under `io.github.jackrabbithanna.Tureen.McpServerSecret`, by `server`, `part` (`environment` or `headers`) and `name`. **Version 24 ([WP-154](development/step-6.md#wp-154-outside-tools-in-the-registry), `f884bd7`):** `mcp_server_tool_list.registered`, the tool's part of `server__part`, unique for each server (`mcp_server_tool_list_registered`), given first come first served and never moved to another tool while its row lives. `left_out` holds a code, `definition`, `unfit` or `taken`, not words.

#### `model_settings`

```sql
CREATE TABLE model_settings(
    host_id TEXT NOT NULL REFERENCES hosts(id) ON DELETE CASCADE,
    model TEXT NOT NULL,
    key TEXT NOT NULL,
    value TEXT NOT NULL,
    updated_at REAL NOT NULL,
    PRIMARY KEY(host_id, model, key)) WITHOUT ROWID;
```

First key: `edit_format`, `"tool"` or `"block"`. A row exists only for a model set apart from the default.

#### What the tables leave to the session

The session layer is `sessions.settings`, a JSON object. It may hold only what the inventory lets a session override (decided): limits, allowed models (narrowing), role bindings, system prompts, approval; and the settings that are a session's alone, such as its working folder and tool set. Its shape is in [the layering rule](decisions/settings-storage.md#a-sessions-settings), decided on 2026-11-27: the next request's defaults, overrides by key, the session's narrowing of allowed models, and its role bindings.

### `recipes`

**Decided on 2026-12-02:** recipes are in the database. **Proposed,** for [WP-113](development/step-4.md#wp-113-recipes-the-format-and-the-store), where the schema moves to version 21:

```sql
CREATE TABLE recipes(
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    document TEXT NOT NULL,          -- JSON, checked when stored
    format INTEGER NOT NULL,         -- the document's format version, 1
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
```

**As built on 2026-12-04 (WP-113):** at version 22 (21 was taken by the orchestrator role), in `recipe_store.py`. `created_at` and `updated_at` are `REAL NOT NULL`, seconds since the epoch, as every other table of the house keeps time; the calls give them as ISO text. Listed by `casefold(name)`, and one name case set aside: `CREATE UNIQUE INDEX recipes_folded_name ON recipes(casefold(name))`, on the connections' deterministic `casefold`. A connection without that function (the `sqlite3` shell) can read the table but not write it.

## How it is written

One rule: **an event and everything it implies are one transaction.** The daemon checks the event against AG-UI's schema, then in one transaction:

1. inserts the row in `run_events` with the next `sequence`, and sets `runs.last_sequence`;
2. if the event changes what A2A can see, raises `runs.generation`, updates `state`, and inserts the row in `run_changes`;
3. updates what is derived: `messages`, search, `runs.usage`;

and only after it commits, sends the event to subscribers. So a reader never sees an event that is not stored, and the derived tables never lag the log.

| When | What is written |
| --- | --- |
| A request is accepted | `runs` (state submitted, the next `ordinal`), `run_changes`, the draft consumed and its artifacts given to the run, other attachments stored as artifacts. |
| A stretch opens | `RUN_STARTED` in `run_events`; state working; the user's message in `messages`. |
| A reply is written | Its start event; then `content` on that row, about once a second; its end event, with the row in `messages` and in search. |
| A tool call and its result | Their events; `tool_calls` on the assistant's row in `messages`, and a row for the result. |
| An image or a decision's answer | The file; then its `artifacts` row with the result event that names it. |
| A message arrives for a working run | `run_changes` at once. When the engine takes it into account: a `user` text message in `run_events`, and its row in `messages`. |
| A stretch closes | The closing event; `state`, `generation`, `usage`, `finished_at` if terminal. |
| A run supersedes messages | `is_current` cleared on the old rows and their search entries removed, in the transaction that adds the new ones. |
| A session is deleted | The `sessions` row; the other rows follow by cascade. The engine removes the search entries, and then the artifact files. |

The busy timeout and the two-process write test in the overview's [list](architecture.md#re-architecting-the-existing-app) still stand, for the search provider reading while the daemon writes.

## How it is read

| Reader | Reads |
| --- | --- |
| A tab opening a session | `runs` of the session by `ordinal`, and the session's `run_events`, through the same reader as a live stream. The daemon does the reading: a tab asks through a call and never opens the database (decided on 2026-11-27, [C44](decisions/engine-interface-and-protocol.md#ep2-the-calls)). The newest part first, older parts as the user scrolls up; whole runs from the end are proposed as the pages. |
| A frontend that lost touch | `run_events` after its last `sequence`, then the live feed. |
| The sidebar | `sessions` by the recent index; search through the two FTS tables. Through calls, as above. |
| The search provider | Session titles and the two FTS tables, directly and read-only, after checking `PRAGMA user_version`. The one reader outside the daemon. |
| A model's context | Current `messages` of the session by `position`, with `message_artifacts`. |
| A list of runs (the decision and image tabs, `ListTasks`) | `runs`: `request`, `state`, `usage`, times. Results from `artifacts`. |
| `SubscribeToTask` | `run_changes` after a `generation`. |
| Export | `messages`, or the log for a full export. **Step 9 (noted on 2026-12-13):** Markdown from the current turns; JSON from every run's messages, the replaced ones marked ([WP-225](development/step-9.md#wp-225-replaced-turns-in-the-chat-and-the-export)). |
| The daemon on starting | `runs` not finished and in the working state: each is closed with `RUN_ERROR`, as the [specification](engine-protocol.md#9-the-daemon-restarts-while-a-run-waits) says. |
| The daemon told to end (SIGTERM, SIGINT), **since step 9** ([WP-237](development/step-9.md#wp-237-what-the-flatpak-showed), `311975d`) | `runs` in the working state: each is closed by the daemon itself with `RUN_ERROR` and the code `interrupted`, where it had closed them as cancelled; runs that wait for an answer are left waiting. |

How long a long session takes to open by replay was not known when this was designed. Text is stored joined, so a reply is three rows however long it is; a session of a few hundred turns is a few thousand rows. Measured on 2026-11-27, on a Raspberry Pi with the database on an SD card ([D13](experiments/d13/results.md)), with the key as it is now:

| Session | From the card, nothing cached | File in memory | Today's `messages` shape, from the card |
| --- | --- | --- | --- |
| 100 turns | 0.06 to 0.11 s | 3 to 6 ms | 0.04 to 0.09 s |
| 500 turns | 0.28 to 0.49 s | 14 to 28 ms | 0.18 to 0.40 s |
| 2,000 turns | 1.0 to 1.9 s | 55 to 112 ms | 0.6 to 1.5 s |

So replay costs 1.2 to 1.9 times a read of today's table, for a log that holds more. On that evidence no derived table for tabs is added. Drawing the session was not measured, and nor was the cost of sending it over the socket, which every tab now pays (C44).

**Both were measured on 2026-11-28, by a subagent, as [D16](experiments/d16/results.md).** Same machine, a toy server and plain wrapping labels, GTK on Broadway with no viewer. The figures are its own and I have not repeated them.

| Session | Over the socket, file in memory | Read directly, same run | Newest 30 turns only |
| --- | --- | --- | --- |
| 100 turns | 4 to 8 ms | | 2 to 3 ms |
| 500 turns | 17 to 33 ms | | 2 to 3 ms |
| 2,000 turns | 64 to 126 ms in one request; 112 to 172 ms in pages of 30 | 58 to 112 ms | 2 to 3 ms |

- **The socket adds 9 to 13%.** The 200 ms target is met for the data, with room.
- **Drawing is the cost.** The newest 30 turns took about 0.6 s to the first frame, at any session length; 0.21 to 0.26 s when each label was given a width hint (`width-chars`). A whole 2,000-turn session took 3.1 s in a list view and 38.7 s as one widget per row.
- **So the decided design holds:** open the newest part first, in a list view, and fill backwards. The older pages then cost a list view about 1.6 ms each, and its place did not move.
- Real rows (markdown, cards, libadwaita) will cost more than a plain label, and no real display was measured.
- **Decided on 2026-11-28:** the 200 ms target is for the data. The first frame has its own, 300 ms on this machine, to be measured with real rows on a real display.

## The upgrade

**While the types move (decided on 2026-11-28).** `messages`, `drafts`, `title_search` and `message_search` exist today under the same names with other columns. The first development migration renames those four to `legacy_…` and creates the tables above beside them; `chats` and the per-type run tables stay as they are. A type that has not moved reads and writes the legacy tables. Step 2 below then drops the `legacy_` tables in place of the four old names.

One migration, the next schema version after today's 16. It is the one the major version carries.

1. The existing upgrade step copies the database to a backup file first, as it does before every upgrade (`_prepare_upgrade` in `src/database.py`).
2. In one transaction: drop `messages`, `message_images`, `chats`, `drafts`, `draft_images`, `comparison_targets`, `decision_runs`, `image_runs`, `model_conversation_runs`, `model_conversation_attempts`, `title_search` and `message_search`; create the tables above; set the version.
3. Outside the transaction, `VACUUM`, to give back the space the old images took, and create the artifacts folder.

`hosts`, the knowledge and collection tables and the vector tables are not touched. Keys stay in the keyring.

**As built on 2026-11-29 (WP-40), version 19.** Versions 17 and 18 had already made the new tables, so version 19 only drops: `message_images`, `decision_runs`, `image_runs`, `model_conversation_attempts`, `model_conversation_runs`, `comparison_targets`, `draft_images`, `legacy_drafts`, `legacy_messages`, `legacy_title_search`, `legacy_message_search` and `chats`, with their indexes and triggers, in the migration's one transaction with the version. The backup is `<database>.pre-v19-<time>.bak`. Afterwards `VACUUM` and a WAL checkpoint (without it the file does not shrink), then the artifacts folder; a failure of either is logged and the upgrade stands. No old store kept image files outside the database. The same migration renames drafts of mode `model_conversation`, written by development builds, to `conversation`. It also creates `removed_sessions_notice(backup_path TEXT)` and, for a database that existed before, inserts the backup's path there in the same transaction; the row is deleted when the user closes the first-start warning (WP-41).

Decided on 2026-11-27:

- **The backup is kept, and the warning says so.** It is the upgrade's safety net, and it holds the old sessions. The warning names the file and where it is, so that someone who wants an old conversation back by hand can find it, and someone who wants the old data gone can remove it.
- **Old drafts go too.** They are unsent input to sessions that no longer exist.

A later upgrade's backup copies the database only, as now. It would hold no artifact files. That matters only for a migration that changes the files, and none is planned.

**As built in step 4 (2026-12-04).** Two versions: **21**, the `orchestrator` role ([`roles`](#roles)); **22**, the `recipes` table and its index on the folded name ([`recipes`](#recipes)). Each is one migration in `src/database.py`'s list, with the backup every upgrade makes. A database at version 21 upgrades and keeps its data (tested in WP-113).

**As built in step 9 (2026-12-12).** Two versions, each with the usual backup: **32**, `mcp_servers.contained_network` ([WP-224](development/step-9.md#wp-224-a-contained-servers-network-switch)); **33**, `mcp_servers.roots` ([WP-232](development/step-9.md#wp-232-mcp-roots)). A database at version 33 is not opened by an earlier build. The notes at [the end of the page](#related) have each column.

A database from a newer version is refused, as now. An older version of Tureen opening the new database is refused by the same check, which is what the warning is for.

**Measured through the real store on 2026-11-28 (WP-11, [results](experiments/wp11/results.md)), same machine.** From the card with nothing cached the figures hold: 0.10–0.14 s, 0.42–0.64 s and 1.3–2.0 s for 100, 500 and 2,000 turns, 1.1 to 1.5 times D13. With the file in memory they do not: 17–23 ms, 49–83 ms and 181–304 ms, 2.7 to 5.6 times D13. About a third of that is the sandbox's Python; the rest is work D13's read did not do (each run's row and its `request` decoded, a dictionary for each event). The newest page of 30 runs, which is how a tab opens, takes 30–51 ms cold and 5–6 ms warm at any session length. Left as it is; if a whole-session read matters later, pass an event's stored JSON through without decoding it.

## Checking

- **Rebuild equals the record.** A routine rebuilds every derived table and column from `run_events`, `run_changes` and `artifacts`. A test runs each interaction type, rebuilds, and compares with what was written as it went. This is what makes "derived" true and not a hope.
- **The guarantees.** Tests that a second open run in a session, a second current message at a place, and a repeated `sequence` are refused by the database itself.
- **Deletion.** A test that deleting a session leaves no row anywhere that names it, the search tables included, and no file.
- **Files in step.** A test that stops the daemon between writing a file and its row, and between deleting rows and files, and checks that the sweep leaves no stray and no row without a file.
- **This page.** The SQL above was loaded into an in-memory SQLite 3.46 database, for both drafts. Checked there: the two partial unique indexes refuse what they should and allow the next run and a superseding message; reading the log after a number, and a whole session's log, use the primary key; deleting a session empties every table below it, through the two-column foreign key of `run_events` too, `draft_artifacts` included. For the settings tables: a value set for a profile wins over the one for every profile; each `CHECK` refuses what it should (an unknown profile, a model with no host, a stdio server with a URL, a rule of one kind carrying another's fields, a repeated rule); deleting a host, a server or a folder removes what hangs from it and unbinds a role. The FTS tables were loaded but not exercised. The upgrade steps and the file rules have not been run at all.
- **Replay speed.** [D13](experiments/d13/results.md), and [D16](experiments/d16/results.md) for the socket and drawing.

## Open questions

The first draft had ten. They were gone through on 2026-11-27, with two more that followed from S1, and those of the settings tables after them.

### Answered

| | Question | Decided on 2026-11-27 | Where |
| --- | --- | --- | --- |
| S1 | Bytes in the database, or as files? | **Files in the data folder.** This went against the draft's leaning. | [`artifacts`](#artifacts) |
| S1a | How a file and its row are kept in step. | **File first, then row; strays are swept.** | [`artifacts`](#artifacts) |
| S1b | Draft images. | **Artifacts with no run.** `draft_images` goes. | [Drafts](#drafts) |
| S2 | At most one unfinished run in a session, enforced by the database. | **Yes.** | [`runs`](#runs) |
| S3 | The upgrade's backup file, which holds the old sessions. | **Kept, and the warning says so.** | [The upgrade](#the-upgrade) |
| S4 | Old drafts dropped with old sessions. | **Yes.** | [The upgrade](#the-upgrade) |
| S5 | No bytes in the log; every attachment an artifact. | **Yes.** The specification is amended. | [`artifacts`](#artifacts) |
| S6 | Is opening a long session by replay fast enough? | **Measured now,** as D13. With the first draft's key, no; with the log keyed by session, near enough. Over the socket it costs 9 to 13% more ([D16](experiments/d16/results.md)); drawing is the larger cost. | [How it is read](#how-it-is-read) |
| S7 | How a message sent to a working run appears in the log. | **A text message with the role `user`.** | [`run_events`](#run_events) |
| S8 | How often `content` is written while a reply streams. | **About once a second, and at the end.** | [`run_events`](#run_events) |
| S9 | `sessions`, not `chats`. | **Yes.** | [`sessions`](#sessions) |
| S15 | The log keyed by session, ordinal and sequence, as D13 suggests. | **Yes.** | [`run_events`](#run_events) |
| S12 | The columns of the settings tables, and the keys in `settings`. | **As designed.** | [Settings](#settings) |
| S18 | Defaults in the code, or written as rows. | **In the code.** A row exists only for what somebody set. | [Settings](#settings-single-values) |
| S19 | Does a remembered approval cover every profile? | **Not `mcp`.** Tabs, commands and agent runs share rules; an outside MCP client is covered only by rules made for it. | [`approval_rules`](#approval_rules) |
| S20 | The folder trust levels. | **`read_only`, `ask`, `trusted`.** | [`agent_folders`](#agent_folders) |
| S21 | Changing an MCP server's command or URL removes its rules; an imported server arrives off. | **Yes to both.** | [`mcp_servers`](#mcp_servers-and-mcp_server_tools) |
| S22 | "Any configured host" written for `cli` and `agent` as well as `tab`. | **Yes.** | [`allowed_models`](#allowed_models) |
| S23 | Four defaults in `settings`. | **An approval waits five minutes. The MCP server's port is 7750. An outside server has 60 seconds to start. The search provider reads titles only, with a switch for message text.** | [Settings](#settings-single-values) |
| S10 | Where settings live. | **In the database, as tables.** This closes A5. | [Settings](#settings) |

### Still open

| | Question | Leaning |
| --- | --- | --- |
| S11 | **Decided on 2026-11-27: as the leaning. Two characters of the id as a sub-folder, a digest, and a day before an artifact nothing took is removed.** The artifact folder's layout, the `sha256` column, and how long an artifact nobody took is kept before the sweep removes it. | As written: two characters of the id as a sub-folder; a digest; a day. |

## Related

- [Re-architecture scope](decisions/re-architecture-scope.md): the decisions this page designs within.
- [Engine protocol: specification](engine-protocol.md): what an event, a run and an artifact are.
- [Process model](decisions/process-model.md): one writer.
- [Settings storage](decisions/settings-storage.md): what the settings tables are for.
- [D13](experiments/d13/results.md): replay measured.
- [D16](experiments/d16/results.md): the socket and drawing measured.
- [Conductor: Storage](conductor.md#storage): the tables as first designed, now superseded in part.

**As built on 2026-12-06 (WP-179).** `agent_folders.repositories` holds `{"paths": [...], "remotes": {"<.git path>": {keys, shown, config}}}`, the keys as hashes; the older list is still read, as having no record of remotes. The version is still 27.

**As built on 2026-12-06 (WP-191): version 28.** `agent_folders.show_secrets INTEGER NOT NULL DEFAULT 0`: whether contained commands in the folder may read files that match the patterns of files that hold secrets.

**As built on 2026-12-06 (WP-188): version 29.** `mcp_servers.contained INTEGER NOT NULL DEFAULT 0` and `mcp_servers.contained_folders` (JSON, `[{path, write}]`): whether a stdio server runs in a sandbox, and the further folders it is shown there.

**As built on 2026-12-06 (WP-186): version 30.** `agent_folders.seen TEXT`: the path Tureen opens a folder at where it differs from its real one (the Flatpak's document portal); NULL natively.

**As built on 2026-12-11 (WP-208): version 31.** `sessions` made again with `CHECK(origin IN ('window', 'cli', 'mcp', 'quick'))`, every row kept with its rowid, and `sessions_recent` made again (`run_store.migrate_quick_origin`). SQLite cannot change a CHECK, and `runs`, `artifacts`, `messages` and `drafts` name the table: the runner turns foreign keys off for such a migration (`database.REBUILDS`, outside its transaction), the new table is made as `sessions_v31`, filled, the old one dropped and the new one renamed, so the children's keys still name `sessions`; `PRAGMA foreign_key_check` of the four is empty before it commits, and foreign keys are on again after, whether it committed or not. Version 20 rebuilt `approval_rules` the other way (rename first), which only a table nothing names can take.

**As built on 2026-12-12 (WP-224): version 32.** `mcp_servers.contained_network INTEGER NOT NULL DEFAULT 1` (`mcp_servers.migrate_server_network`): whether a contained stdio server's sandbox has the network; every server kept before has it on. A server over HTTP keeps the column and nothing reads it. `search_reader.SCHEMA_VERSION` is 32.

**As built on 2026-12-12 (WP-232): version 33.** `mcp_servers.roots INTEGER NOT NULL DEFAULT 0` (`mcp_servers.migrate_server_roots`): whether the server is told the folders of a New Agent's run that asks while one of its calls waits; off for every server kept before. `search_reader.SCHEMA_VERSION` is 33.

**Step 10 (noted on 2026-12-13, planned and not built): version 34.** One column of `hosts`, the name to be settled, for whether another model may answer a request an Anthropic host declines, on for a host of that type ([WP-245](development/step-10.md#wp-245-anthropics-refusals)). What a provider wants back from a reply is stored in `run_events` as `REASONING_ENCRYPTED_VALUE`, with no change of schema ([WP-243](development/step-10.md#wp-243-reasoning-carried-between-turns)); what it adds to the table's size is measured by that package. **Version 35, also planned:** one column of `agent_folders`, the name to be settled, for whether a project's instructions file is read in a granted folder: not asked, yes or no ([WP-264](development/step-10.md#wp-264-a-projects-instructions-file)). Sub-agents add no table and no column: a child's events are rows of `run_events` with its `subagentRunId`, as a comparison's columns are ([WP-257](development/step-10.md#wp-257-a-sub-agent-in-a-run)).

**As built on 2026-12-13 (WP-245): version 34.** `hosts.refusal_fallback INTEGER NOT NULL DEFAULT 1` (`settings_store.migrate_refusal_fallback`): whether a host of a type that can ([`Capabilities.refusal_fallback`](development/step-10.md#wp-245-anthropics-refusals), Anthropic's alone today) asks for another of its models to answer a request the model declines. On for a new host and for every host the upgrade finds; the usual backup, `pre-v34`. A host's own values are now five columns: `provider`, `credential_id`, `is_paid`, `short_name`, `refusal_fallback`.

**As built on 2026-12-17 (WP-253): version 35.** `artifacts.pages INTEGER`, with no default (`run_store.migrate_artifact_pages`): how many pages a PDF has, counted by the daemon with pypdf as the file is stored (`artifact_store.ArtifactWriter.finish`) and kept with its row; null for every other file, for a PDF that could not be read, and for every file kept before. A chat's context is measured and a host's page limits are checked from it, so no PDF is parsed again to be measured. The column is written apart from the row's insert and a row is read whole, as a host's is, for the upgrade tests that run today's code on an older store. The usual backup, `pre-v35`. `search_reader.SCHEMA_VERSION` is 35. The column pencilled for [WP-264](development/step-10.md) (`agent_folders`) becomes version 36.

**As built on 2026-12-18 (WP-264): version 36.** `agent_folders.instructions TEXT NOT NULL DEFAULT 'ask' CHECK(instructions IN ('ask', 'yes', 'no'))` (`agent_folders.migrate_folder_instructions`): whether a New Agent's run whose working folder the grant holds reads `AGENTS.md` at the top of that folder. `ask` for every folder kept before and for one a settings file brings; a run's answer is kept here (`keep_instructions`), and Preferences changes it through `folders/update`.

**As built on 2026-12-22 (WP-307): version 44.** `skills.installed_hash TEXT NOT NULL DEFAULT '' CHECK(length(installed_hash) IN (0, 64))` and `skills.installed_at REAL` (`skill_store.migrate_skills_installed`, two `ALTER`s after version 41's table, whose text is unchanged): the hash of a skill's files as Tureen installed them in its library, and when. `hash` moves on with each yes the person says, and these stay. `source` (`{"kind": "zip" | "folder", "name"}`), `findings` and `check_version`, there since version 41 and empty until now, are written with them by `SkillDatabase.installed`, in one transaction with the switch and the scripts' allowance; the whole row goes with `forget`. Nothing for every row kept before. The usual backup, `pre-v44`. `search_reader.SCHEMA_VERSION` is 44.

**As built on 2026-12-22 (WP-310): version 45.** `skills.update_state TEXT CHECK(update_state IS NULL OR json_valid(update_state))` (`skill_store.migrate_skills_updates`): what the last check for an update of a skill from GitHub found, `{state, checked, commit?}`, `state` being `current`, `update`, `gone` or `pinned`, `checked` in seconds since 1970 and `commit` the newer one. Null for a skill never checked since it was installed, and for every row kept before. `SkillDatabase.checked` writes it, only where the row's `source` is still the one asked about; an install, a replacement and a removal clear it. `source` of a skill from a branch gains `pathCommit`, the commit that last changed its folder, asked at the install of a single skill, else at the first check. The usual backup, `pre-v45`. `search_reader.SCHEMA_VERSION` is 45.
