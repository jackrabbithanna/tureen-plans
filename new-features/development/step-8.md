# Step 8: GNOME: search, Open with, quick ask

Written on 2026-12-06. This page cuts step 8 of the [development plan](README.md) into packages, WP-200 to WP-213. The cutting, the order and the sizes are my proposal. What the user decided is in [one table](#decided-on-2026-12-06); everything else that is new is marked **proposed**.

It is the last step in the build order. What comes after it is [release work](README.md#gates-before-a-release), which is not cut here. **Noted on 2026-12-11:** a [step 9](step-9.md) was added that day, and it holds the Flatpak pass, D12 and the release entry.

---

## What step 8 is

Tureen meets the GNOME desktop in three more places. Typing in the Activities overview finds a chat by its title. A file in Files can be opened with Tureen. A key opens a small window to ask one thing and read the answer.

It holds phases 2 and 3 of [the GNOME page](../gnome-desktop-integration.md#phases): Open with, the search provider, what is left of the window's part in background running, and quick ask with the actions it needs.

It does not hold the Files extension, a Shell extension or the desktop tools (`notify`, `open`, `clipboard`); those are the GNOME page's phase 4. It does not hold D12 or any other release gate.

## What the source has today

Two subagents read the plan pages and the source on 2026-12-06 (branch `agentic-architecture-step-7-os-tools` at `1527ffc`). These are their readings; I checked the ones marked ✓ myself. Each package checks again what it builds on.

- **Three processes.** The window owns the application's name on the session bus. The daemon owns no name and is reached over its socket. The command line is a third client. The launcher (`src/tureen.in`, `cli/names.branch`) sends no arguments, a `tureen:` link and GApplication's own options to the window; everything else to the command line. ✓
- **Most "D-Bus actions" are built** (WP-06, WP-109, WP-110): an `app.` action for each new tab, `open-session`, and four desktop actions, `new-chat`, `new-decision`, `new-image`, `new-conductor`. ✓ There is no `quick-ask`, and the New Agent has only a window action.
- **No search provider, no quick ask, no global shortcut.** Nothing under `data/` for `share/gnome-shell/search-providers/`. The words "quick ask" are in one setting's help text.
- **Files are not opened.** The application has `HANDLES_OPEN`, but `do_open` takes `tureen://session/ID` only. The desktop file's `MimeType` is `x-scheme-handler/tureen;` alone. ✓
- **The quit dialog is built** (WP-56): "Quit While Runs Are Working?", with Cancel, Stop and Quit, Quit. The window attaches to runs still going when it opens; WP-56 noted no test of that in the decision, image and comparison tabs.
- **The search tables exist:** `title_search` and `message_search`. `history.search_hits` searches sessions of the listed kinds with origin `window`. ✓ `message_search` also holds a tool message whose content was written as parts, so "what the user and the model wrote" is a filter the reader must make itself.
- **A session's origin is one of `window`, `cli`, `mcp`,** held by a check in the table. ✓ The sidebar lists `window`; the Activity window lists the other two.
- **No read-only connection exists.** `ConnectionProvider` opens read-write and sets WAL. Architecture tests forbid `sqlite3.connect(` outside a list of files.
- **The schema is at version 29.** (Corrected on 2026-12-10: it is at **30** since WP-186, `migrate_folder_seen`. The reader's number starts there.)
- **The engine accepts client kinds `search` and `notification`; nothing connects as either.**
- **Only a command may send `keep`.** A window cannot ask for a chat that is not kept. The `generate` kind is one reply with no history; its session is deleted when its tab closes, and the daemon deletes any left behind when it starts (`Runtime.delete_single_responses`). ✓
- **Settings:** none for the search provider or quick ask. `default_model` exists, is not shown in Preferences, and is read only by the command line.
- **Tests** that touch the bus use a private `dbus-daemon` that activates nothing (`tests/notify_service.py`). Many tests list things by hand: the application's actions, the desktop file's keys, the engine's calls, the settings, the Preferences rows, the schema version, the headless modules, the command line's words.
- **Not measured:** the provider's start time in either form; a read while the daemon writes ([D13](../experiments/d13/results.md) lists both); whether the GNOME runtime has `gapplication`; the Global Shortcuts portal, read on 2026-11-27 and never called; step 4's notices, actions and links on a real desktop; D12.

## Decided on 2026-12-06

Two rounds of questions, eight in all. The user chose the recommended answer each time.

| | Matter | Decided |
| --- | --- | --- |
| 1 | How much step 8 holds | **Phases 2 and 3, quick ask last,** with a stop before it so that Warty's design can be read if it is out by then (B14). Release gates stay outside the step. |
| 2 | What the search provider returns | **The sessions the sidebar lists, only.** Titles; message text with the second switch. No collections, no recipes, no "Ask Tureen" result. |
| 3 | How quick ask holds its exchange | **A hidden session, deleted on close.** The daemon deletes any left behind when it starts. Continue in Tureen makes it an ordinary chat. Follow-up questions work. |
| 4 | Quick ask's model | **A setting, falling back to the default model.** The small picker writes it. There is no "quick" role. |
| 5 | Which process the provider is | **Measured first, both forms; a small process of its own unless clearly slower.** |
| 6 | Quick ask's key | **A documented command now; the portal only if a trial works,** on the user's desktop, with their go-ahead. |
| 7 | Open with | **Images, PDF, plain text and Markdown.** An image attaches to a new chat. A document asks: attach it, or import it into a collection. Tureen is never the default handler. |
| 8 | Checks on the real desktop | **A written list for the user at each stop,** step 4's unrecorded checks included. The lead records what the user reports. |

### What follows from these

- **Decision 3 changes "nothing is stored".** For as long as quick ask is open its exchange is in the database, as every run's is. It is shown nowhere, found by no search, and gone when the window closes. The page's older sentence stays as the record.
- **Decision 4 changes C29.** The "quick" role is not made. I9's undecided "model picker in quick ask" is decided: there is one, and it writes the setting.
- **Decision 2 keeps the reader small.** It reads `sessions`, `title_search`, `message_search`, `messages` and `settings`, and nothing else.
- **Decision 8 means a build session never proves the Shell's side.** Tests prove the interface on a private bus. That GNOME Shell shows a result is the user's to see.

### Kept

C27 (off until switched on in Tureen; titles only unless the second switch is on). C28 and C38 (nothing on the bus approves or changes policy). C30 (application actions only; they open things). B10 (nothing starts at login). B11 (GNOME only). EP2 and PM3 (the provider reads the database itself, read-only, never migrates, and never starts the daemon).

### Where the pages disagreed

A subagent found fourteen places. Each is settled here, by a decision or by my reading, and the older page gets a dated note.

| | Matter | One page | Another | Settled |
| --- | --- | --- | --- | --- |
| 1 | Who switches the provider on | Tureen's Preferences (C27). | [Settings inventory](../settings-inventory.md#the-desktop): "Not Tureen's: GNOME's own Settings". | Both exist. Tureen's switch is the one C27 decided; GNOME's own is always there too. **Proposed:** `search.enabled`. |
| 2 | The version check | "not the one it was built for" (EP2, PM3). | "if the schema is newer than it knows" (GNOME page). | **My reading:** equal. Anything else returns nothing. A package that raises the schema version changes the reader's number in the same commit. |
| 3 | Does the provider talk to the daemon | No (GNOME page, EP2, PM3). | The engine has a client kind `search`; the architecture page calls the provider a client. | No. The kind stays accepted and unused, and the pages say so. |
| 4 | What it returns | Chats. | Warty page: chats, collections, recipes. | Decision 2. |
| 5 | Quick ask's model | The default model; a setting of its own. | C29: a "quick" role. | Decision 4. |
| 6 | "Nothing is stored" | GNOME page. | The engine stores every run. | Decision 3. |
| 7 | How quick ask is invoked | `gapplication action … quick-ask`. | "A key bound to `tureen quick-ask`" (Lessons); no such word exists, and C21 requires a command. | Both, by decision 6: **proposed**, `tureen quick-ask` is a word the launcher sends to the window, as it sends a link. |
| 8 | Quick ask's view | A small undecorated window. | Borrow the main window's chat. | C29: a slim view of its own. No change. |
| 9 | Which desktop actions exist | New Chat, New Decision, New Image, New Conductor (built). | "New Conductor, New Agent"; "new chat, quick ask, a recipe". | **Proposed:** New Agent is added (WP-204) and Quick Ask (WP-210). A recipe is not an action. |
| 10 | What "D-Bus actions" leaves | The build order names them as work. | Nearly all are built. | WP-204 and WP-210 hold what is left. |
| 11 | Phase 2's background running | "Not built" (GNOME page). | The dialog is built (WP-56). | WP-207 tests the rejoining and fixes what fails. The dialog's built words stand. |
| 12 | The Approve button | Candidates table. | Decided against. | Already marked as older wording. |
| 13 | GNOME 50's portals | "Unknown" in the body. | Looked up on 2026-11-27 (E2). | A dated note. |
| 14 | The GNOME page's phase 4 | Not in the build order's "Later" row. | Deferred on the GNOME page and by step 7. | A dated note adds it. |

## How the pieces fit

```
GNOME Shell ──D-Bus──> the search provider ──read-only──> tureen.db
                            │ a result chosen
                            └──> tureen://session/ID ──> the window (open-session)

Files, "Open With" ──> the window (open) ──> a new chat tab, or the import dialog

a key ──> `tureen quick-ask` or `gapplication action … quick-ask`
              └──> the window's process (app.quick-ask) ──> the quick ask window
                        └── the daemon's socket: a chat run in a hidden session
```

- **The search provider** is the one program beside the daemon that opens the database. It opens it read-only, checks the version, reads two switches, runs one query and answers. It never connects to the daemon and never builds a window. Opening a result is handing a session link to the application, which is built.
- **Open with** is the application's `open`, which exists for links, taught files.
- **Quick ask** is a second window of the window's process. Its run is an ordinary chat run in the daemon. Only its session is new: one that no list shows.

## The packages

One at a time, in this order. Sizes are S, M and L, and are guesses.

| Package | What | Size |
| --- | --- | --- |
| [WP-200](#wp-200-measurements) | Measurements. **Done on 2026-12-10:** the small process. | M |
| [WP-201](#wp-201-the-read-only-reader) | The read-only reader. **Done on 2026-12-10** (`b40328b`). | M |
| [WP-202](#wp-202-the-search-provider) | The search provider. **Done on 2026-12-10** (`a943f1e`). | L |
| [WP-203](#wp-203-the-search-switches) | The search switches. **Done on 2026-12-10** (`bb36a9b`). | S |
| [WP-204](#wp-204-the-missing-actions) | The missing actions. **Done on 2026-12-10** (`aed8802`). | S |
| | **Stop and look** | |
| [WP-205](#wp-205-open-with-images) | Open with: images. **Done on 2026-12-11** (`d06b105`). | M |
| [WP-206](#wp-206-open-with-documents) | Open with: documents. **Done on 2026-12-11** (`186378f`), after WP-207. | M |
| [WP-207](#wp-207-rejoining-a-run-on-opening) | Rejoining a run on opening. **Done on 2026-12-11** (`28ca427`), before WP-206. | M |
| | **Stop and look again** | |
| [WP-208](#wp-208-the-quick-ask-session) | The quick ask session | M |
| [WP-209](#wp-209-the-quick-ask-view) | The quick ask view | L |
| [WP-210](#wp-210-the-quick-ask-command) | The quick ask command | S |
| [WP-211](#wp-211-the-global-shortcuts-portal-a-trial) | The Global Shortcuts portal: a trial | M |
| [WP-212](#wp-212-documentation) | Documentation | S |
| [WP-213](#wp-213-closing-step-8) | Closing step 8 | S |

**What depends on what.** WP-202 needs WP-200 and WP-201. WP-203 needs WP-201. WP-204 to WP-207 need nothing of this step. WP-206 needs WP-205. WP-209 needs WP-208. WP-210 and WP-211 need WP-209.

Every package also meets the [agent brief](agent-brief.md)'s "done": the tests it touched pass, `ruff` and `mypy` are clean, and nothing is left running.

**Safety, for every package of this step.** This step touches the desktop's session bus, the Shell and the user's keys, which a build session must leave alone.

- **The bus.** Tests use a private bus only, the one `tests/notify_service.py` starts. Never the desktop's session bus. Never `dbus-run-session` on the host: it once unmounted the desktop's document portal and went looking for the keyring.
- **The user's home.** Nothing is written under it. No search-provider file, D-Bus service file or desktop file is installed there. No `gsettings` or `dconf` write. No key binding is added or changed. The Shell is not restarted or asked to reload.
- **Portals.** None is called outside WP-211, and there only with the user's go-ahead for that one trial.
- **Data.** Never Tureen's real data folder or database, never the keyring. The reader's tests open only databases they made under a temporary folder.
- **Signals.** None but the reaper's one. Never a process group, PID 0 or -1, `killall`, `pkill` or `os.killpg`. Every process a test starts ends by itself at a deadline.
- **The host.** Nothing is installed, no `sudo`, no `flatpak override`, without the user's go-ahead for that one thing.
- **Models.** A scripted model throughout. A real one only where the user says so, and none is installed or loaded.
- **Files in tests** are ones the test made under a temporary folder.

**How the bus is tested (proposed).** The provider's five methods are called by a test over the private bus, against a database the test made. Activation by name is tested with a service file the test wrote into the private bus's own folder. What GNOME Shell does with the answers is on the user's list.

---

### WP-200. Measurements

**Builds.** Measurements, written into this page and into `experiments/wp200/`. No product code.

- **The provider's start, in both forms.** On a private bus, from activation to the first answer of `GetInitialResultSet`, with a database of a realistic size the measurement made (**proposed:** 2,000 sessions, 100,000 messages):
  - a process with no GTK: Python, Gio's D-Bus, `sqlite3`, and nothing of the window's;
  - the application under `--gapplication-service`, exporting the same interface. It is run with a temporary home and data folder and builds no window.
  Each is run cold (first start after the files were read once) and again while it is still alive.
- **A read beside a writer.** A read-only connection querying while a second process writes in WAL mode, as the daemon does: does a read ever fail or wait, and for how long. Also: a read-only open of a database whose `-wal` and `-shm` files are absent, and of one in a folder the reader may not write to.
- **`gapplication` in the runtime.** Whether the GNOME Platform runtime the manifest names has `gapplication`, read from inside `flatpak build` (which the suite already uses). This settles what the desktop actions' `Exec` lines and quick ask's command can rely on.
- **The form is chosen here** (decision 5): the small process, unless the application's form is clearly faster. **Proposed** as "clearly": at least a third less time to the first answer.

**Reads.** [Search provider](../gnome-desktop-integration.md#6-search-provider), [EP2](../decisions/engine-interface-and-protocol.md#ep2-the-calls), [D13](../experiments/d13/results.md), [WP-58's results](../experiments/wp58/results.md).

**Done when.** Each measurement has its numbers and what it could not show; the form is named on this page. **If a read-only read can fail beside the writer in a way the reader cannot hide, the lead stops and comes back to the user before WP-201.**

#### As measured on 2026-12-10

[The results](../experiments/wp200/results.md), on the Raspberry Pi 5 with a warm page cache and a made database of 2,000 sessions and 97,952 messages (547 MB). The lead checked the headline figures against the raw files.

- **The form is the small process.** From the call that makes the bus start it to its answer: **182 ms** in the sandbox and **138 ms** natively, against 573 ms and 506 ms for the application under `--gapplication-service` (1,059 ms in the sandbox without bytecode). The application's form would have needed about 120 ms to be "a third less". Still alive, both answer in about 2.5 ms.
- **Where the 182 ms goes:** the bus's start of the process and the interpreter 24 ms, `import gi` 102 ms (83 of them PyGObject's own import of `asyncio`), Gio and GLib 33 ms, the provider's own modules 10 ms, the bus connection and name 5 ms, the open, the version, the switches and the query under 5 ms. It loads 203 modules and nothing of GTK or of Tureen's own source.
- **The query alone:** 0.1 to 1.4 ms for one word; 44 to 50 ms for three common words with message text.
- **A read beside a writer that keeps its connection never failed,** was never torn and never stale: about 40,000 reads a case on one connection and 8,500 with a new connection each time, at busy timeouts of 0, 250 and 1,000 ms; the longest read 62 ms. Run on a 5.6 MB database, after the large one filled the disk; one partial case on the large one agrees (94,188 reads, no error).
- **A read does fail while the writer's connection opens and closes** (what the daemon's start and stop are): `database is locked`, even with a timeout of 1,000 ms (1 to 7 reads in 2,500 to 5,000). **The reader can hide it:** it is an `sqlite3.OperationalError`, and the answer is then nothing. So no stop: WP-201 catches every `sqlite3.Error`, with a timeout of 250 ms (a longer one only made a quick failure slow).
- **The reader never made a write wait.** It made a `RESTART` or `TRUNCATE` checkpoint wait its whole 5 s four times; the daemon runs one only after an upgrade's `VACUUM`, and its automatic checkpoint is passive.
- **Which files a read changes:** the main file never; `-wal` never when it exists, made empty when absent; `-shm` changed by the first read after each write and made when absent. So a read-only connection does make two files beside a cleanly closed database, and leaves them; the daemon's last close removes them. **WP-201's "byte for byte unchanged" is corrected below** to the main file.
- **A folder the reader may not write to** works while `-wal` and `-shm` exist and fails after a clean close (`SQLITE_READONLY_DIRECTORY`, or `SQLITE_CANTOPEN` with a `-wal` and no `-shm`). Not the expected case (the data folder is the user's own in both installs); an error to catch. `immutable=1` gave wrong counts with no error and is never used.
- **`gapplication` is in `org.gnome.Platform//51`** (`files/bin/gapplication`), in the SDK and on the host. The desktop actions' `Exec` lines can rely on it.
- **Not measured:** a cold page cache; an installed Flatpak and its exported service file; anything of GNOME Shell; the read beside a writer on the large database beyond the one case; the real daemon as the writer.
- **Two things went wrong, both the builder's.** It filled the disk (about 0.6 GB was free; the first run copied the 547 MB database, the second grew it in place until the lead ended its two processes by their PIDs). And the first version of its start-up timing imported GTK on the host eleven times with the desktop's `WAYLAND_DISPLAY` and runtime folder still set, so GDK may have opened the desktop's display and asked the Settings portal over the desktop's own bus. It made no window and wrote nothing; it is a breach of this step's rule on the bus and portals, and was told to the user. Later briefs cap what a builder may write and say that a host process gets no display, a runtime folder of its own and a bus address that does not exist.

---

### WP-201. The read-only reader

**Builds.** One module with no GTK and nothing of the engine's (**proposed:** `src/search_reader.py`).

- **A read-only connection** to the database in the data folder the daemon would use: SQLite's read-only mode, a short busy timeout, never `journal_mode` set, never a write. A missing database is "nothing", not an error.
- **The version check.** `PRAGMA user_version` is read first. If it is not the reader's own number, the reader returns nothing. The number is one constant, and a test holds it equal to the schema's version, so a package that adds a migration must look at the reader.
- **The switches,** read from the `settings` table itself: `search.enabled` and `search.message_text`. Off, absent or unreadable means off.
- **The query.** Sessions of the kinds the sidebar lists, with origin `window`. Titles first, then, with the second switch, messages of role `user` and `assistant` only, by a join to `messages`: never a tool result, never thinking. The words are matched as `history.search_hits` matches them (each a prefix, all required). The reader shares that expression and the list of kinds with `history.py` rather than repeating them.
- **What a result carries:** the session's id, its title, its kind (for an icon), and for a message hit a short snippet.
- **Limits (proposed):** at most 10 results; a query under 2 characters returns nothing; the snippet at most 120 characters.

**Reads.** [Search provider](../gnome-desktop-integration.md#6-search-provider), [EP2](../decisions/engine-interface-and-protocol.md#ep2-the-calls), [process model, PM3](../decisions/process-model.md#pm3-rules-for-engines-side-by-side), [storage schema](../storage-schema.md).

**Touches.** The new module, `src/history.py` (what is shared), `src/meson.build`. Tests: `tests/test_search_reader.py`; `tests/test_architecture.py` (the reader joins the headless modules and the files that may open the database, and may import nothing of the engine's or the window's); `tests/run_core.py`.

**Done when.** Tests against databases made in a temporary folder: off returns nothing; on returns titles; message text only with the second switch; a tool result's text and thinking never; a session of origin `cli` or `mcp` never; a single-response session never; a version one more and one less returns nothing; a missing file returns nothing; the database's files are byte for byte unchanged after a search; a search while another connection holds a write returns.

**Corrected on 2026-12-10, from WP-200.** "Byte for byte unchanged" holds for the main database file, and for `-wal` when it existed before the search. It cannot hold for `-shm`, which a reader marks, or for the folder's listing: a read-only open of a cleanly closed WAL database makes an empty `-wal` and a `-shm`. The test checks the main file, and `-wal` where one existed. The open is `mode=ro` with a timeout of 250 ms, one read transaction around the version, the switches and the queries, and every `sqlite3.Error` is "nothing" and a log line.

**To settle.** Whether the reader may read the WAL file's shared memory in a folder it cannot write to (WP-200 measured it). In the Flatpak the provider runs in the app's sandbox and sees the same data folder.

**As built on 2026-12-10 (`b40328b`).** `src/search_reader.py`: `search(query, path=None)` and `sessions(ids, path=None)`, each a list of `Result(session_id, title, kind, snippet)`; `database_path(environ)`; the constants `SCHEMA_VERSION` (30), `ENABLED`, `MESSAGE_TEXT`, `MOST` (10), `SHORTEST` (2), `SNIPPET` (120), `MOST_IDS` (50), `MOST_ROWS` (2,000), `TIMEOUT` (0.25 s). The proposed limits were built as written. Settled or added:

- **The data folder's rule is repeated in the reader** (six lines), and a test holds it equal to `engine.attach.data_folder`'s over four environments and to the file name in `storage.py`. The reader imports the standard library and `history` only; a test holds that it loads no `gi`.
- **`sessions(ids)` is the lead's addition,** for the provider's `GetResultMetas` and so that `ActivateResult` can ignore an id that is no session's. It reads under the same version check and switch.
- **A search reads at most the newest 2,000 matching messages** (the lead's addition, after the review): a word said thousands of times in fewer than ten sessions would otherwise be read to its end, each row with its snippet.
- **A switch is on only when the global row's value is the text `true`.** A value in another layer does not count.
- **A failure's log line names the error's kind alone** (`SQLITE_BUSY`), never its text, which could hold the query or the path. A missing `settings` table is off and one such line.
- **`history._expression` is now `history.match_expression`,** shared. No list of modules that may open a database existed: `test_architecture.CONNECTORS` is new (`connections.py`, `database.py`, `search_reader.py`).
- The tests write the two switches as rows, since the settings store refuses a key it does not know; WP-203 replaces that with a write through the store.

---

### WP-202. The search provider

**Builds.** `org.gnome.Shell.SearchProvider2`, in the form WP-200 chose. Written here for the small process; if the application's form won, the same object is exported by the application and the launcher's branch is not needed.

- **A process of its own,** started by the launcher's new branch (**proposed:** `tureen search-provider`, not a command the help lists). It loads Gio and the reader, and nothing of GTK, the engine or the providers.
- **Its name and path (proposed):** `io.github.jackrabbithanna.Tureen.SearchProvider` at `/io/github/jackrabbithanna/Tureen/SearchProvider`. The name begins with the application's id, so the Flatpak may own it with no change to its permissions.
- **The five methods.**
  - `GetInitialResultSet` and `GetSubsearchResultSet` run the reader's query and return session ids. The first query is answered; the subsearch runs the query again and does not narrow a remembered list.
  - `GetResultMetas` returns each id's title as the name, the snippet or the kind's name as the description, and an icon of Tureen's.
  - `ActivateResult` opens `tureen://session/ID` by calling the application's `org.freedesktop.Application.Open`, which starts the window if it is closed. It calls nothing else.
  - `LaunchSearch` activates the application and does no more (**proposed**; the window's own search is not filled in).
- **Idle exit (proposed):** after 30 seconds with no call the process ends by itself.
- **Installed files:** a D-Bus service file for the name, and `io.github.jackrabbithanna.Tureen.search-provider.ini` in `share/gnome-shell/search-providers/` with the desktop id, the name, the path and version 2.
- **Off means silent.** With `search.enabled` off the provider answers every query with nothing. The file is installed either way; GNOME's own Settings also lists the provider and may switch it off.
- **Errors.** Anything that goes wrong is an empty answer and a line in the provider's own log, never an error to the Shell.

**Reads.** [Search provider](../gnome-desktop-integration.md#6-search-provider), [session links, as built](../gnome-desktop-integration.md#as-built-in-step-4-2026-12-04), [EP9](../decisions/engine-interface-and-protocol.md#ep9-what-is-left-for-d-bus), [C38](../decisions/process-model.md#c38-telling-a-frontend-from-a-command-the-agent-started).

**Touches.** A new `src/search_provider.py`, `src/tureen.in`, `src/cli/names.py`, `data/` (the two files and `meson.build`), `src/meson.build`. Tests: `tests/test_search_provider.py` on the private bus; `tests/test_architecture.py` (`SPAWNERS` is unchanged: the provider starts nothing); `tests/test_cli.py` and `tests/test_cli_complete.py` (the new word is not a listed command).

**Done when.** On the private bus, with a made database: each method answers; the first query is answered; `ActivateResult` reaches a fake `org.freedesktop.Application` with the session's link and nothing else; an id that is no session's is ignored; activation by name starts the provider from a service file the test wrote; the process is gone after its idle time; with the switch off, every answer is empty. The installed `.ini` and service file are checked as text.

**Out of scope.** Anything GNOME Shell does. It is on the [stop's list](#stop-and-look).

**As built on 2026-12-10 (`a943f1e`).** `src/search_provider.py`, started by the launcher's branch `tureen search-provider` (`cli.names.SEARCH_PROVIDER`, branch `PROVIDER`; in no help, completion or man page). The proposed name, path, idle time and the meaning of `LaunchSearch` were built as written. One build round, a fresh reviewer, one fix round of nine points.

- **The metas** are `id`, `name`, `description` and `gicon`. The icon is the application's own by name (`io.github.jackrabbithanna.Tureen`): the kinds' icons are in the resource file, not in the icon theme, so every result has the same one. The description is the snippet of the last search that found the session by its text (the provider remembers 100), else the kind in words. Two strings were new for that: "Comparison" and "Model to Model Conversation".
- **A query is at most 16 terms and 256 characters** (added in review: anyone on the session bus may call).
- **The idle end releases the name first,** answers what was already sent, then stops serving, so a call in that moment is not an error (found in review). The process also ends when its bus goes, and at once when the name is another's.
- **A hidden `--idle SECONDS`** (above 0, at most a day) is for tests, as the daemon has `--grace`.
- **`ActivateResult` passes no timestamp or token on:** `Open` gets the link and empty platform data. Whether the window comes to the front on Wayland is on the stop's list.
- **The installed files:** `share/dbus-1/services/io.github.jackrabbithanna.Tureen.SearchProvider.service` and `share/gnome-shell/search-providers/io.github.jackrabbithanna.Tureen.search-provider.ini`, seen in a `meson install --destdir`. No change to the manifest.
- **The test file is in `tests/run_core.py`** (the lead's choice, not on this page's list): the provider needs no GTK, and an older PyGObject is where bus code has failed before.
- **`tests/notify_service.PrivateBus(services=, environment=)`** starts services from a folder under the temporary folder only, and only with `HOME` and `XDG_DATA_HOME` given; its default still activates nothing.
- **Not proved here:** anything of GNOME Shell; that a Flatpak's exported service file starts the provider (Flatpak rewrites its `Exec`); the lead's recollection, to be checked at the stop, that Flatpak marks an exported search provider as off by default in GNOME's own Settings.

---

### WP-203. The search switches

**Builds.**

- **Two settings (proposed names):** `search.enabled` and `search.message_text`, both switches, both off. `search.message_text` is already in the [storage schema](../storage-schema.md); `search.enabled` is new.
- **Their rows in Preferences,** in a group of their own (**proposed:** "Desktop Search", on the General page). The second row is unavailable while the first is off. The group's words say what is shown where: titles appear in the Activities overview as you type; with the second switch, lines of what you and the model wrote do too; GNOME's Settings → Search can also switch Tureen off.
- **Translations** in all fourteen catalogs.

**Touches.** `src/settings_registry.py`, `src/settings_descriptors.py`, the Preferences page. Tests: `tests/test_settings_store.py` (`KEYS`, the shown list), `tests/test_preferences.py` (the row order), `tests/test_search_reader.py` (the reader reads what Preferences wrote).

**Done when.** A switch turned on in Preferences is what the reader then reads from the database; both are off in a new data folder.

**As built on 2026-12-10 (`bb36a9b`).** The proposed names and the group were built as written. One build round, read by the lead.

- **The keys are the reader's:** `settings_registry.SEARCH_ENABLED` and `SEARCH_MESSAGE_TEXT` are `search_reader.ENABLED` and `MESSAGE_TEXT`, so the registry loads the reader (the standard library and `history`) and the reader loads nothing of the settings.
- **The group** `DESKTOP_SEARCH` stands after Notifications and before Command Line. Rows: "Show chats in desktop search" and "Include message text".
- **A row that follows another** was new: `preferences.FOLLOWS` (`search.message_text` follows `search.enabled`) and `SettingRow.set_available`. The second row keeps and shows its value while it cannot be changed; turning the first off writes nothing to the second.
- **The tests' switch helpers** write through `SettingsDatabase.set`; a raw row is written only for the test that a stored value other than `true` is off.
- **In a test, a switch clicked on Broadway** turned only at its animation's end, which sometimes never came: the test turns `gtk-enable-animations` off, as `test_response_layout` does.
- `test_preferences` ran under the delay aid: `SWEEP delayed handoffs: 310`. 6 strings.

---

### WP-204. The missing actions

**Builds.**

- **`new-agent`,** an application action and a desktop action, "New Agent", beside the four built. It opens a New Agent tab and starts nothing.
- Nothing else. `quick-ask` comes with [WP-210](#wp-210-the-quick-ask-command).

**Reads.** [Desktop actions](../gnome-desktop-integration.md#2-desktop-actions-and-app-actions), [WP-110](step-4.md#wp-110-desktop-actions-and-session-links).

**Touches.** `src/main.py`, the desktop file, the catalogs. Tests: `tests/test_app_actions.py` and `tests/test_session_links.py`, which pin the lists of actions.

**Done when.** The pinned lists hold five; the action opens the tab in a window that was closed.

**As built on 2026-12-10 (`aed8802`).** `main.DESKTOP_ACTIONS['new-agent']` is the window's `new_agent`, which opens the agent tab with the agent's preset; the desktop file has the fifth action. "New Agent" was already in every catalogue, so only its reference to the desktop file was added. The test of every action now holds New Conductor and New Agent each to its own preset (`AgentTab.preset`). `test_app_actions` ran under the delay aid: `SWEEP delayed handoffs: 19`. The desktop file validates.

---

### Stop and look

Nothing here is run by the lead on the desktop. The lead builds, runs the private-bus tests, and gives the user this list, for an installed build. What the user reports is written into this page before WP-205.

**For the user to try, native install and Flatpak.**

| | What | Expected |
| --- | --- | --- |
| 1 | With the switch off, type a chat's title in the Activities overview. | Nothing from Tureen. |
| 2 | Turn "Desktop Search" on. Type the title again. | The chat, under Tureen's name and icon, from the first letters. |
| 3 | Press Enter on it, with Tureen closed; again with Tureen open. | That chat opens, in its section. |
| 4 | Type words from inside a chat, with the second switch off, then on. | Nothing; then the chat, with a line of the text. |
| 5 | GNOME Settings → Search. | Tureen is listed and can be switched off there. |
| 6 | Right-click the launcher. | Five actions, New Agent among them; each opens its tab. |
| 7 | **Step 4's, never recorded:** let a run wait for an answer with the window unfocused; with the window closed. | A notice; Open goes to the question. |
| 8 | **Step 4's:** let a run finish with the window closed. | "A Run Finished in the Background"; Open where the desktop offers it. |
| 9 | **Step 4's:** `xdg-open tureen://session/ID` with Tureen closed, then running. | The session opens. |

Which notification service the desktop gave, and anything that differed between the native install and the Flatpak, is written down with it.

**The user's report, native install, 2026-12-11 (being gathered).**

- **Before anything worked, two things of the machine, not of the code:**
  - `meson compile -C build` without the checkout's `.venv` active found `/usr/bin/python3` at the reconfigure and failed on jsonschema.
  - The new window attached to a daemon started on 2026-12-04 (the version number had not changed, so nothing took it over; a `tureen mcp` bridge was attached too). It refused `search.enabled` ("There is no setting named search.enabled"). The user ended it and logged in again; the switches then showed.
- **Row 3, Tureen open:** the chat opened.
- **Row 3, Tureen closed: nothing opened.** The journal has the cause. The bus activated `io.github.jackrabbithanna.Tureen` from the service file of a **Flatpak of 0.20.0 installed on 2026-11-25** (`~/.local/share/flatpak/exports/share` stands before `/usr/local/share` in `XDG_DATA_DIRS`), not from the native install. That build does not take `Open`: the provider logged `could not reach Tureen: org.freedesktop.DBus.Error.NotSupported`, and the Flatpak's process ended after its ten seconds. The same shadowing holds for the desktop file, so the launcher and its actions were the old Flatpak's too. With two installs under one id the first in `XDG_DATA_DIRS` wins; to be tried again with the old Flatpak removed.
- The provider itself was started by the Shell from the native service file and answered (activated in 0.36 s).
- **After the old Flatpak was removed** (`flatpak uninstall --user`, 08:55): row 3 with Tureen closed worked (the journal has the bus activating `io.github.jackrabbithanna.Tureen` for the provider at 08:55:34), and the user reports rows 1 to 6 and row 7 with the window unfocused as working.
- **Row 8, first try: no notice seen.** The user started a chat, quit with "Quit" at the question about working runs, and saw no notice; on opening Tureen again the reply was there. Not yet explained. The session journal has nothing from the portal, the Shell or Tureen about it; the daemon's own log is in the data folder, which the lead does not read. By the code (`notifications.Notices._finished`) a chat that ends with nobody attached is told as "A Run Finished in the Background" when `notify.run_finished` is on; a reply that ended while the window was still attached (the quit question was up) is not told, which is as built. To be tried again with a run that clearly outlasts the quit.
- **Row 8, second try (10:43 to 10:49): no notice again.** A long reply ("Write a long essay about Pluto"), quit at once with "Quit", over five minutes waited, no notice; the chat was then found by the desktop search and opened finished. So the background service's finished notice does not reach the desktop on this native install (GNOME Shell 50.1, xdg-desktop-portal 1.21.1, GLib 2.88). Nothing in the journal from the portal or the Shell. The cause is not yet known: the daemon's log has not been read.
- **The cause, from the daemon's log (pasted by the user):** `The notification portal did not take a notice: GDBus.Error:org.freedesktop.DBus.Error.AccessDenied: Portal operation not allowed: Unable to open /proc/<the daemon's pid>/root`, at 10:41:21 and at 10:48:31, the two tries. **The daemon is not dumpable** (decided on 2026-11-27, `daemon.not_dumpable`), so no other process of the user can open its `/proc/<pid>/root`, and xdg-desktop-portal (1.21.1), which finds out who calls by opening it, refuses the call. Two decisions meet here that were never tried together on a desktop: the daemon is not dumpable, and the daemon tells of a question or a finished run through the portal. D14 had noted that what else `PR_SET_DUMPABLE` changes for the daemon was not measured.
  - No line followed about the classic service (`org.freedesktop.Notifications`), so its `Notify` answered with a number: Tureen took the notice as sent. The user saw none. Why is not known. (The lead's recollection, unchecked: GNOME Shell removes an application's classic notices when their sender leaves the bus, and the daemon leaves 30 seconds after its last work.)
  - Not tried: row 7 with the window closed, which goes the same way. In a Flatpak the portal reads `/proc/<pid>/root` too, so the same refusal is to be expected there, where the classic service cannot be reached at all; to be seen at the Flatpak half.
  - **Decided by the user on 2026-12-11:** the daemon stays not dumpable; outside a Flatpak it sends through GNOME Shell's own interface, `org.gtk.Notifications`, first; the Flatpak is decided after its own half of this list. Built as an added package, WP-204a (`50fc08f`, 2026-12-11): `notifications.Sender` asks `org.gtk.Notifications` first outside a Flatpak, when its name is owned (`_desktop_owned`, never started), and withdraws by it; a notice stands one way at a time. Proved on the private bus with a fake of the Shell's service (`FakeServices(gtk=, gtk_refuses=)`), a real daemon child that is not dumpable among the tests. Whether the Shell shows it is for the user at the next stop.
  - **Read from this machine's GNOME Shell 50.1 (`notificationDaemon.js`) before building:** `org.gtk.Notifications.AddNotification(app_id, id, a{sv})` looks nobody up, wants a desktop file for the id, keeps a notice after its sender has gone, and activates an `app.` action on the application over D-Bus. A native window already sends this way through GLib. The same file explains the notice that was never seen: the Shell destroys an application's classic notices when their sender leaves the bus (`FdoNotificationDaemonSource._onNameVanished`), and the daemon leaves 30 seconds after its last work.
- **Rows 2 and 4, the second line of a result:** as built. A title hit shows the kind, a message hit a line of the text.
- **Row 3 with Tureen already open, focus:** the chat opened, but **the window did not come to the front**; the desktop showed a notice instead, and clicking it brought the window forward. As feared at WP-202: the Shell gives a search provider a timestamp only (`remoteSearch.js`: `ActivateResultAsync(id, terms, global.get_current_time())`), no activation token, and the provider passes nothing on. Open; what GNOME allows here is to be looked up before anything is proposed.
  - **Looked up on 2026-12-11.** GNOME's own account of focus stealing prevention (the Shell developers' blog, 2024-09-20, "Understanding GNOME Shell's focus stealing prevention") says an existing window that asks for focus without a valid activation token gets the "is ready" notice, and that a token comes from the launcher by `XDG_ACTIVATION_TOKEN`, by the platform data of a D-Bus activation, or by a portal. The Shell hands a search provider a timestamp and no token (read in this machine's `remoteSearch.js`), and a provider has no window and no input of its own to ask the compositor for one. A mutter developer, asked about activation across processes (GNOME Discourse, 2024-04), said a timestamp alone is not enough on Wayland and a way was still being discussed. Nothing found says the Shell or mutter makes an allowance for a result just chosen. **So what the user saw is what GNOME does today with any search provider that is given no token; no supported fix was found.** A new window (Tureen closed) is focused as usual. To be said in the documentation (WP-212) unless the user wants more looked into.
- **The user on 2026-12-11: go on with WP-205 to WP-207.** Left for "Stop and look again": rows 7 (window closed) and 8 after WP-204a, the focus of row 3, and the whole Flatpak half of this list.
- **Row 9 worked:** `xdg-open tureen://session/ID` opened the session with Tureen closed and with it running (the id from `tureen history list`).

---

### WP-205. Open with: images

**Builds.**

- **File types in the desktop file (proposed):** `image/png`, `image/jpeg`, `image/webp`, `image/gif`, added to `MimeType`. Tureen is offered under "Open With" and never claims to be the default: nothing writes `mimeapps.list`, and the metainfo says nothing of it.
- **`do_open` for files.** A `tureen:` link goes where it went. A file is read through Gio, so a portal's path in the Flatpak works as any other. The type is decided from the content, not the name.
- **An image opens a new chat tab with it attached,** as if the user had attached it there. Nothing is sent. Several images at once attach to one new chat, up to the limit a chat already has.
- **What is refused, in a toast:** a file that is not what its type says, one over the chat's own size limit, one that cannot be read, a folder. Nothing else opens.
- **The application action is not on the bus as a way to send.** Opening attaches; only the user sends.

**Reads.** [Open and share](../gnome-desktop-integration.md#3-open-and-share), [session links, as built](../gnome-desktop-integration.md#as-built-in-step-4-2026-12-04).

**Touches.** `src/main.py`, `src/window.py`, the chat tab's attaching, the desktop file. Tests: `tests/test_session_links.py` (its pinned `MimeType`), a new `tests/test_open_files.py`.

**Done when.** With files a test made: one image, three images, an image whose name lies, one too large, a link and a file together. `desktop-file-validate` passes.

**As built on 2026-12-11 (`d06b105`).** The four types as proposed. One build round, read by the lead, who added one rule.

- **`src/open_files.py`** (headless) reads each file through `Gio.File` and decides from its first 4 KiB with no name given; `kind_of` is the one place that says what a file is. `TureenWindow.open_files` attaches the images to one new chat by the composer's own `attach_pasted`; `main.do_open` hands links where they went and the other files together, through `_in_window`. No application action was added.
- **The content decides both ways:** text in a `.png` is refused; a PNG named `.txt` attaches. (Corrected on 2026-12-11: since WP-206 text is a type Tureen opens, so text in a `.png` is asked about as text; only bytes that are no image, PDF or text are refused.)
- **`Exec=tureen %U`** (was `%u`), so several files reach one start; a `file:` URI given to the launcher goes to the window (`cli.names.FILE`). A bare path stays the command line's.
- **An address of the web** (`http`, `https`, `ftp`) handed to `Open` is refused and never fetched (the lead's addition: Gio would have fetched it). Other schemes Gio can read, such as a mount opened in Files, are read.
- **A chat has no limit on the number of images,** so neither has this; the 50 MiB a file is one constant now (`sent_files.IMAGE_BYTES`).
- **A model that takes no images:** when the files arrive the new chat's model is not yet known, so the image attaches as a paste does then, and the chat says so and refuses to send once the model is known.
- **GIF and WebP could not be decoded in the build sandbox** (the runtime's loaders start a sandboxed process, which `flatpak build` cannot): the test lets a texture stand in for those bytes there; the type decision is tested for all four. On a desktop they are for the user's list.
- `test_open_files` ran under the delay aid: `SWEEP delayed handoffs: 2`. 4 strings.

---

### WP-206. Open with: documents

**Builds.**

- **File types (proposed):** `application/pdf`, `text/plain`, `text/markdown`.
- **A document asks,** in a dialog over the window: **Attach to a New Chat**, **Import into a Collection** (with the collection chosen, or a new one named), or Cancel. Attach does what the chat's own attaching does with such a file. Import is the knowledge library's own import, by its engine call, and shows its progress where an import does.
- **Several documents** get one dialog for all of them. Images and documents together: the images attach, the dialog asks about the documents (**proposed**).
- **A type the chosen model cannot take** is the chat's own matter when the user sends, as it is for a file attached by hand.

**Reads.** [Open and share](../gnome-desktop-integration.md#3-open-and-share); the knowledge library's import as built.

**Touches.** `src/main.py`, a small new dialog, the desktop file, the catalogs. Tests: `tests/test_open_files.py`.

**Done when.** A PDF, a text file and a Markdown file a test made: each choice does its one thing; Cancel does nothing; a text file that is binary inside is refused.

**To settle.** Whether a file opened from a portal's path can still be read by the daemon for an import, or must be read by the window and handed over. The package finds out and says.

**Corrected on 2026-12-11, before it was built.** "Attach does what the chat's own attaching does with such a file" did not fit the code: the window's chat attaches images only. The nearest thing built is the command line's `--file`, which puts a UTF-8 text file into the prompt under a line with its name. **Decided by the user on 2026-12-11:** Attach puts a text or Markdown file's text into the new chat's composer as `--file` does, and sends nothing; **a PDF is offered Import only.**

**As built on 2026-12-11 (`186378f`).** The three types as proposed. One build round, read and run by the lead.

- **What a file is** is decided in `open_files.kind_of` from its bytes: a PDF by `%PDF-`, one of the four images, text when all of it is UTF-8 with no NUL byte. Plain text and Markdown are not told apart, and any other UTF-8 text (source code, an SVG, an empty file) is text too. UTF-16 text is refused, as `--file` refuses it.
- **One question for all the documents of one `Open`** (`TureenWindow._ask_documents`): Attach to a New Chat (only where one is text), Import into a Collection…, Cancel (the default). Attach uses `sent_files.named_text`, which `cli.chat.read_text` now uses too; several files in order, a blank line between, after what the composer holds, in the chat the same `Open`'s images went to. A PDF left out by Attach is named in a toast.
- **Import** opens `FileImportDialog(context, files=…)`: the files are named in it and its header button is Import, which starts them once a collection is chosen or made there. Opened from the library it is as it was.
- **Limits:** a text file what `--file` takes (`wire.LINE_LIMIT`, 16 MiB), a PDF what the import takes (`knowledge.MAX_FILE`, 50 MiB); a PDF's bytes are counted and not kept. **16 MiB of text in the composer was not tried** and may be slow; left as decided ("as `--file` does").
- **To settle, settled:** the window reads an import's file (`file.load_contents`) and the daemon gets bytes (an artifact, then `extract_document`); the daemon opens no path. So a document portal's file in the Flatpak needs nothing more. Not tried in a Flatpak.
- **In tests** a Markdown file is imported all the way (extracted, added, the collection holds it, the embedding scripted), a PDF as far as its extracted text shown.
- `test_open_files` ran under the delay aid: `SWEEP delayed handoffs: 39`. 8 strings.

---

### WP-207. Rejoining a run on opening

**Builds.** Tests first, fixes where they fail.

- **Each kind of tab** (chat, comparison, model conversation, decision, image, Conductor, New Agent): a run is started, the window is closed with "Quit", the daemon keeps it, a new window opens. The tab shows the run still going, caught up from its events, and its end when it ends.
- **A run that finished while no window was open** is shown finished, once.
- **A question that waits** is shown as a question.
- **The dialog's words are left as built.** The GNOME page's "Cancel, Close, Close and stop" is the older wording.

**Reads.** [Background running](../gnome-desktop-integration.md#5-background-running), [PM7](../decisions/process-model.md#pm7-the-daemons-life), the process model's "As built (WP-56)".

**Touches.** `tests/test_window_daemon.py` and the tabs' own tests; whatever a failure names.

**Done when.** Each kind has its test, with a scripted model. What could not be made to work is listed, not hidden.

**As built on 2026-12-11 (`28ca427`).** Built before WP-206, which waited for a decision. Tests only: **no fault was found and nothing of `src/` changed.** One build round, read and run by the lead.

- **`tests/test_rejoin.py`** (10 tests, not in `run_core.py`): the seven kinds, each against a real daemon child with a scripted model held at a gate; a chat's and a New Agent's run finished while no window was open; a Conductor's question that waits, answered in the window opened after.
- **A new window does not reopen a tab by itself:** it opens one new chat. Each story opens the session with `open_session`, as a row of the sidebar or a link does. This page's "a new window opens; the tab shows the run" is to be read so.
- **The tests catch a missing rejoin:** with the taking up of a working run cut out of `comparison_view.py` and of `decision_view.py`, their tests failed (the builder's check; the files were put back).
- **A question that waits outlives the window only where somebody can be told** (PM7): its test gives the daemon a fake notification service on a private bus.
- **The test daemon** (`tests/daemon_child.py`) can hold a decision and an image at the gate (`models-gate`) and let a chat say more halfway (`halfway`, `go-on`). `test_window_daemon`'s helpers are the base class `DaemonCase`.
- Both files ran under the delay aid: `SWEEP delayed handoffs: 85` and `105`.
- **Seen once, in a run where the builder's own test was wrong:** an agent tab told `chat-updated` after the test had closed the window's context, and `history_sidebar.reload` raised `cannot schedule new futures after shutdown`. Not seen in a passing run; left as found.

---

### Stop and look again

As the first stop: a list for the user, and their report written here before WP-208.

| | What | Expected |
| --- | --- | --- |
| 1 | In Files, right-click an image → Open With. | Tureen is offered, and is not the default. A new chat opens with the image attached; nothing is sent. |
| 2 | The same with a PDF, with Tureen closed. | Tureen opens and asks: attach, or import. Each does its thing. |
| 3 | In the Flatpak, a file from a folder Tureen has no access to. | The same. |
| 4 | Start a long run in each section, quit with "Quit", open Tureen again. | Each run is there, still going or finished. |

**Warty.** If Canonical has published Warty's design by this stop, the lead reads it with the user before quick ask is built, as B14 asked: build it as cut, shrink it, or leave it. If it is not out, quick ask is built as cut and B14's second look stays open.

**Looked up on 2026-12-11:** Warty's design is not out. What is published is the prototype snap, a mockup, and the announcement; the reports of it say the architecture and a first version are to be described in January 2027. So quick ask is built as cut, and B14's second look stays open.

**The list as given to the user on 2026-12-11** adds what the first stop left: rows 7 (window closed) and 8 again after WP-204a; the focus of a search result with Tureen open (a decision: leave it and say so in the documentation); a GIF and a WebP under Open With; a text file (Attach and Import) beside the PDF (Import only, as decided); that the run of row 4 is opened from the sidebar, since a new window does not reopen the tab by itself; and the whole Flatpak half of both lists.

**The user's report, native install, 2026-12-11.** Rebuilt with `.venv`, installed, the old daemon ended.

- **Carried over, both pass.** A run that finished with the window closed gave its notice, which stayed (row 7 of the first list with WP-204a). An agent's question with the window closed gave "A Run Waits for an Answer", and opening it showed the question (row 8). The question was made with a New Agent in a folder at "Ask Before Writing", told to summarise the folder's files at length first and only then to create a file.
- **Open With, all pass:** a PNG or JPEG; a GIF and a WebP (their first real decoding, which the build sandbox could not do); a PDF with Tureen closed (Import only, into a collection); a text or Markdown file (Attach, Import, Cancel); an image and a text file together into one chat.
- **Rejoining:** tried with a model comparison, which works. The user called that enough for now; the other six kinds stand on `test_rejoin`.
- **Not tried, still open:** the whole Flatpak half of both lists (search switched on or off by default, the provider started from the exported service file, the daemon's notices through the portal there, a file from a folder the Flatpak cannot see).
- **The focus of a search result with Tureen open:** no answer was given; the lead's recommendation stands, to leave the code and say so in the documentation (WP-212).
- **The user said to go on with WP-208 to WP-213.**

---

### WP-208. The quick ask session

**Builds.** The engine's side of [decision 3](#decided-on-2026-12-06).

- **A session no list shows (proposed):** a fourth origin, `quick`. The sidebar and its search list origin `window`; the Activity window lists `cli` and `mcp`; the search reader lists `window`. So a `quick` session appears nowhere without one of them changing. It needs a migration (the origin's check), and with it the reader's version number.
- **Who may make one:** a window's connection only, by a field of the chat request (**proposed:** `"quick": true`). A command or an MCP client that sends it is refused.
- **What it may hold:** a chat, with no tools, no knowledge and no attachments (**proposed**). A request that names any is refused.
- **Deleted on close** by the window, with the call that deletes a session. **Swept at the daemon's start,** beside the single responses: every session of origin `quick` goes.
- **Continue (proposed call: `sessions/update` with the origin, or a small call of its own):** the session's origin becomes `window`, once, and it is then an ordinary chat in the history, titled as a chat is. The table already has such a change for a command's session.
- **No notice** is sent for a quick session, and no draft is kept for it.

**Reads.** [Quick ask](../gnome-desktop-integration.md#8-quick-ask), [storage schema](../storage-schema.md), the engine protocol's note on the single-response run.

**Touches.** `src/database.py` (a migration), `src/run_store.py`, `src/runtime.py`, `src/engine/records.py`, the engine's calls, `src/search_reader.py` (its number). Tests: `tests/test_storage.py` and `tests/test_upgrade.py` (the version), `tests/test_own_calls.py` and `tests/test_socket.py` if a call is added, a new `tests/test_quick_session.py`.

**Done when.** A quick session is in no list, no search and not the reader's results; a command's connection cannot make one; closing deletes it and everything of it; a daemon started over one left behind deletes it; Continue makes it a chat the sidebar lists and the search finds.

**To settle.** If a mark in the session's settings does the same with no migration, the package may choose it and say why. The behaviour above is what is fixed.

**As built on 2026-12-11 (`b6b49db`).** The origin, not a mark: every list already filters by origin, and only `sessions/list` with no origin took every one. One build round, read and run by the lead, who added the migration's guard.

- **Schema version 31** (`run_store.migrate_quick_origin`): `sessions` is made again under another name, the rows copied with their rowids, the old table dropped and the new one renamed, its index made again, and the keys of the four tables that name it checked before the commit. **It is the first migration to make again a table others' keys name:** the runner turns foreign keys off for the migrations in `database.REBUILDS`, before the transaction, and on again after; the migration refuses to run with them on, since the drop would then take every run. `search_reader.SCHEMA_VERSION` is 31. **A database upgraded to 31 is not opened by an earlier build.**
- **The field** is `quick: true` in the chat request's record (`chat_run.send_params(..., quick=True)`), on the request that makes the session; the engine writes it into every later run of that session. A window alone (in process, the `tab` profile); anyone else is refused as not permitted.
- **A plain chat:** `tools`, `toolNames`, `knowledge`, `preset`, `recipeId`, `recipeName`, `document`, another kind, or a part of the message that is not text is refused as invalid, naming it.
- **In no list:** `history.LISTABLE` is the three other origins; `is_listed` is false for one, so it is not exported, pinned or opened in a tab. Read by its id it still is (`sessions/get`, `sessions/read`, `ListTasks`), which the quick ask's window needs. **Clear History leaves it** (it deletes origin `window`): its window's close or the next start deletes it.
- **The sweep:** `Runtime.delete_quick_sessions`, called by the daemon beside `delete_single_responses`; one whose run works is left.
- **Continue:** `sessions/update` with `origin: 'window'`, from a window, once. The title is the one every chat gets as it is made, from its first message, so nothing more is needed for the sidebar, the search and the reader to find it.
- **No notice** (`notifications.told_of`, `window_run`) and **no draft** (a draft naming one is refused as invalid).
- **An MCP client has no call that lists sessions,** so there was nothing of its to test but that it cannot make one.
- `tests/test_quick_session.py` (15) **is in `tests/run_core.py`**.

---

### WP-209. The quick ask view

**Builds.**

- **`app.quick-ask`,** an application action. It presents the quick ask window and builds the main window only if asked to Continue. With one already open, it presents that one.
- **The window:** small, with no header bar, a prompt, and the answer streamed beneath it as Markdown. Enter sends; Escape closes; a second question follows the first in the same session. A Stop while it answers.
- **The model.** The setting `quick_ask.model`; empty means `default_model`; with neither, the window says which Preferences row to fill and offers to open it. A small picker in the window lists the allowed models and writes the setting.
- **Continue in Tureen:** the session becomes a chat ([WP-208](#wp-208-the-quick-ask-session)), the main window opens on it, and quick ask closes without deleting.
- **Closing** deletes the session. A run still answering is stopped first.
- **No tools, no attachments, no approvals.** A question the engine asks (a host that fails) is shown as words with Retry.
- **Accessible names** on the prompt, the answer and each button, with a test.

**Reads.** [Quick ask](../gnome-desktop-integration.md#8-quick-ask), [open questions on the GNOME page](../gnome-desktop-integration.md#open-questions), [rival or neighbour](../ubuntu-inference-and-warty.md#rival-or-neighbour).

**Touches.** A new `src/quick_ask.py` and its UI file, `src/main.py`, `src/settings_registry.py` (the setting; **proposed:** `default_model` gains a row in Preferences beside it), the catalogs. Tests: `tests/test_quick_ask.py`, `tests/test_app_actions.py`, `tests/test_settings_store.py`, `tests/test_preferences.py`.

**Done when.** With a scripted model: the action opens the window with no main window; an answer streams; a follow-up has the first exchange as its context; Escape leaves no session; Continue leaves one chat in the sidebar and the main window on it; with no model set, the words and the button.

**As built on 2026-12-11 (`327ea05`).** Two build rounds; a fresh reviewer read the first against this page and found eight things, six of them fixed in the second, with their tests.

- **`src/quick_ask.py`, `quick_ask.ui`:** `QuickAskWindow`. The session's id is made by the window and remembered as the question is handed over (`_made`), so that closing deletes it whatever became of the send. It follows each run with `reader.Follower`, off the main loop.
- **The setting** `quick_ask.model` is `{hostId, model}` or null, as a role's binding; `default_model` stays a bare name on the default host. **Both have a row** in a new group **Models** on Preferences' General page (`preferences.ModelRow`). The window's picker lists what `allowedModels/list` gives for a tab, and its first entry, "Default model (name)", clears the setting.
- **The context:** with a main window, quick ask uses its context; alone, it makes one as the start-up window does, and a main window built later (Continue, or activating Tureen) takes that same one **unless it is lost**, when the main window makes its own and quick ask attaches its own again by itself.
- **Closing** waits up to `CLOSE_SECONDS` (15) for a send or a Continue in flight, then asks the delete of every session it made and waits as long again. Quitting the main window closes quick ask first and waits for it.
- **Retry** asks again in place of the failed turn (`supersedes`): quick ask is the first view to send it. **A continued chat shows both turns,** the failed one with its failure and the retried one with its answer, since the main window's timeline draws every run; the model was asked once. Left so: it is how a chat tab shows a failure and the question sent again. The test holds the two runs and that the second supersedes the first, not what of the failed turn is on screen (corrected on 2026-12-11: that depended on the window's size, and failed on both build machines).
- **A run that ends waiting** (none can with no tools) is said in words with no Retry.
- **Left as found by the reviewer:** Escape while "Opening Tureen" keeps the greyed window until the attach returns, at most `attach.START_SECONDS` (30) in the ordinary case and far longer only while a daemon upgrades its stores. And a loss in the moment between the main window taking quick ask's context and its link listening would go unheard by the main window.
- **What opening quick ask loads** is pinned in `test_window_imports`: `chat_run` and what it brings, no tab and no view.
- `tests/test_quick_ask.py` (27 tests, 26 of them twice; three against a daemon child), not in `run_core.py`. Under the delay aid: `SWEEP delayed handoffs: 245`, and `test_preferences` `320`. 12 strings.

---

### WP-210. The quick ask command

**Builds.** The documented way to bind a key ([decision 6](#decided-on-2026-12-06)).

- **`tureen quick-ask` (proposed):** a word the launcher sends to the window's process before anything heavy is loaded, as it sends a link. There it activates `app.quick-ask` on the running application, or starts it. It takes no arguments and prints nothing. It is the one such word; C21's rule for the command line is otherwise unchanged.
- **A desktop action, "Quick Ask",** so the launcher's menu has it too.
- **The words,** in the documentation and in Preferences beside the model's row: GNOME Settings → Keyboard → Custom Shortcuts, with the command to paste. Where WP-200 found `gapplication` in the runtime, the Flatpak's line uses `flatpak run … quick-ask` all the same, since that is what a user can type.

**Touches.** `src/tureen.in`, `src/cli/names.py`, `src/main.py`, the desktop file, `data/tureen.1`, the completions. Tests: `tests/test_cli.py`, `tests/test_cli_complete.py`, `tests/test_app_actions.py`, `tests/test_session_links.py`.

**Done when.** The word reaches the action on a private bus with an application running and with none; `tureen quick-ask something` is refused in words; the pinned lists hold the new action.

**As built on 2026-12-11 (`b8deb88`).** The word as proposed. One build round, read and run by the lead.

- **How it gets there:** `cli.names.branch` gives the word alone to the window's process; `main.main` then runs the application with `handle-local-options` joined to `quick_ask_from_command`, which registers and activates `app.quick-ask`. With Tureen running that is sent over D-Bus and the second process ends, having built nothing and printed nothing. With none, this process is Tureen with quick ask alone: `activate` never comes, so no main window is built, and it ends when quick ask closes. No `gapplication` is called.
- **With anything after it** (an option too, `--help` among them) the command line says "tureen quick-ask takes no arguments." and ends with the usage status, as `tureen mcp` does.
- **The desktop action** `quick-ask` ("Quick Ask", `Exec=tureen quick-ask`); the file is `DBusActivatable`, so a launcher reaches the action directly.
- **Preferences:** a row under the quick ask model's, in Models: the sentence, and the command to paste as its subtitle, selectable; `flatpak run <id> quick-ask` where Tureen runs as a Flatpak. No copy button: no row had one to reuse.
- **An older Tureen that is running** and has no such action takes the word and does nothing; the user sees nothing. Left so (a restart cures it).
- `tests/test_quick_ask_command.py` (4, on a private bus, with `tests/quick_ask_app.py`, the real application in a child process whose attach is refused): Tureen running with no window, with a main window, none running, and the action activated over the bus from a service file of the test's. **On that bus the child owns Tureen's real id,** as `test_search_provider`'s fake services do; the bus is the test's own. Not in `run_core.py`. The delay aid has nothing to delay there (the windows are in child processes); `test_preferences` under it: `SWEEP delayed handoffs: 320`. 3 strings.

---

### WP-211. The Global Shortcuts portal: a trial

**Builds.** A trial first, and code only if it works.

- **The lead asks the user** before anything is run. The trial is a small script, kept in `experiments/wp211/` and not in the tree, that calls `org.freedesktop.portal.GlobalShortcuts` once on the user's own session to ask for one shortcut, and records what the desktop showed. The user runs it or watches it run. It is tried from an installed Flatpak and from a native install started from its desktop file.
- **If the dialog appears and the key arrives:** a "Set Shortcut…" button in Preferences beside the documented command, and the application listening for the portal's signal to activate `app.quick-ask`. The method is tested for, not the version number ([E2](../experiments/e-facts/gnome-portals-flathub.md)). Where the portal refuses, the button is not shown.
- **If it does not:** what happened is written down, nothing is built, and the portal goes to [Left open](#left-open).

**Reads.** [Quick ask](../gnome-desktop-integration.md#8-quick-ask), the GNOME page on what an unsandboxed app gets, [E2's facts](../experiments/e-facts/gnome-portals-flathub.md).

**Done when.** The trial's result is on this page, and either the button works against a fake portal on the private bus or the package says why there is none.

**The trial, native, 2026-12-11.** The user gave the go-ahead and ran `experiments/wp211/trial.py` themselves ([results](../experiments/wp211/results.md)). **It worked:** the host registry accepted Tureen's id from a process started in a terminal, the session was made, the desktop's dialog was confirmed, the shortcut was bound as Ctrl+Alt+Q, and the key arrived with another window focused. Each `Activated` carries an activation token. Two things follow for what is built: the key reaches Tureen only while Tureen runs, since the session is the connection's, so the documented command stays the way that always works; and the token lets the window presented take the focus. **A second run the same day** (`--again`): a new session has no shortcut before it asks, and the key does not arrive; asking for the same shortcut again was answered at once with no dialog, and the key arrived. So Tureen binds as it starts, once the user has set the shortcut, and a bind that is cancelled turns that off. The Flatpak is not tried yet.

**As built on 2026-12-11 (`1155f47`).** One build round and one fix round, read and run by the lead. The real portal was called by the user's two trial runs only; the code is proved against a fake on the tests' private bus.

- **`src/global_shortcut.py`** (headless, Gio only): `GlobalShortcut(address, app_id, activated)` on a connection of its own. The portal's name must be owned (nothing is started); natively `Register` is that connection's first portal call, in the Flatpak nothing is registered; a refusal is logged and the rest tried. `available` reads the object's introspection, never the version. `bind` makes a session and asks for the one shortcut, `quick-ask`, proposing Ctrl+Alt+Q, with no parent window: bound (the desktop's words), cancelled, failed (the words), no answer (300 s for the dialog, 10 s for any other call). **A session is kept only while bound:** one whose bind ended any other way is closed, so the next asks in a new one and a dialog answered late binds nothing Tureen listens to (the lead's finding). `unbind` closes the session; `close` ends it all. Nothing blocks.
- **The setting** `quick_ask.shortcut` (false). **The application** makes one client a process, only as the primary instance and only under Tureen's own id; as the first context is made (the main window's or quick ask's) it reads the setting and binds. Cancelled there: written false. Anything else: logged, tried again at the next start. The key calls quick ask's own function with the activation token, set as the window's startup id before it is presented, a window already open too.
- **Preferences:** a row after the command's, in Models, hidden until the portal is known to offer the interface. Set Shortcut…, the key as the desktop words it (`Press <Control><Alt>q`, shown as plain text: the row read it as markup at first, the lead's finding), Turn Off, which writes false and closes the session. The desktop keeps the key: the row says it is changed or removed in the desktop's settings, that it works while Tureen runs, and that the command also starts Tureen. Opening Preferences makes the client's connection, the setting off too: that is how the row learns whether to show.
- **Tests:** `tests/notify_service.py`'s fake has the host registry and Global Shortcuts; `tests/test_global_shortcut.py` (16, headless, **in `run_core.py`**); `test_quick_ask` 4 more (68 runs), `test_preferences` 7 more (118 runs; under the delay aid `SWEEP delayed handoffs: 329`). 10 strings.
- **Only the user's desktop can show:** the row there and Set Shortcut… from Preferences; the key after a restart with no dialog; the window taking the focus; the shortcut removed in GNOME Settings, then a start, then cancel; Turn Off; all of it in the Flatpak. On the last list (WP-213).

---

### WP-212. Documentation

**Builds.** `documentation/desktop.md` (the name is the package's): desktop search, its two switches and what each shows in the overview; Open With and its two questions; quick ask, its model, what Continue does and that closing forgets; binding a key. The pages that say these are "not built" are brought up to date.

**Done when.** The page's settings names and its command are held to the source by a test.

**As built on 2026-12-11 (`e39c21a`).** One build round, read and run by the lead. No source changed, no string added.

- **`documentation/desktop.md`:** Desktop search (what is found, never found, the two switches, GNOME's own switch, nothing sent, the two limits the first stop found: no focus for a window already open, and one of two installs answering); Open With (types, the one question for documents, limits, refusals); Quick ask (plain chat, three ways to open, its model, Continue, closing forgets, Retry and what a continued chat then shows); Binding a key (the command, and Set Shortcut… where the portal is offered, with what was tried and that the Flatpak was not); a table of the five settings and the two commands.
- **Brought up to date:** `documentation/README.md` (the index), `command-line.md` (`tureen quick-ask`; New Agent and Quick Ask among the actions), `agents.md` (the same list), `data-and-upgrades.md` (schema version 31, `pre-v31`, row 31: out of date since WP-208).
- **`tests/test_desktop_documentation.py`** (10, no `gi`, **in `run_core.py`**): the settings table against the registry, the commands against `cli.names` and `flatpak.APP_ID` and the man page, the types against the desktop file's `MimeType`, 26 quoted labels against `po/tureen.pot`, the links.
- **Found while writing, left as they are:** the first switch's label says "chats" where the reader lists all six kinds of session (the page says which); the steps in GNOME Settings after "Custom Shortcuts" are GNOME's own and not held by a test.

---

### WP-213. Closing step 8

**Builds.** The last list for the user: quick ask from a bound key, native and Flatpak; its answer with the user's own small model, if they wish; Continue. The pages are brought up to what was built. [Left open](#left-open) is closed or listed, and what remains before a release is gathered in one place for the [release gates](README.md#gates-before-a-release).

**Done when.** The user's report is on this page; every **proposed** on this page is settled or listed.

**The last list, as given to the user on 2026-12-11.** First: with `.venv` active, build and install; then end the old daemon (close Tureen and everything attached to it, wait 30 seconds; `ps` shows `tureen daemon` with its start time), since a daemon of the same version keeps the old code.

*Native install.*

| | What | Expected |
| --- | --- | --- |
| 1 | Right-click Tureen's icon → **Quick Ask**, with Tureen closed. | The small window alone, no main window. With no model set, it says so and offers Preferences. |
| 2 | Choose a model in its picker (the user's own small model, if they wish), ask, then ask a second question. | The answer streams; the second question follows in the same exchange. Stop stops. |
| 3 | Escape. Then look in the history, the sidebar's search and the Activity window. | The exchange is nowhere. |
| 4 | Ask again, then **Continue in Tureen**. | The main window opens with the exchange as an ordinary chat; quick ask closes; the chat stays after a restart. |
| 5 | In a terminal, `tureen quick-ask` with Tureen open, and with it closed. `tureen quick-ask x`. | Quick ask opens both times and the command prints nothing; the third is refused in words. |
| 6 | Preferences → General → Models: the row with the command. Bind a key to `tureen quick-ask` in GNOME Settings as the row says; press it with Tureen closed and with another application focused. | Quick ask opens, and has the focus. |
| 7 | The same page: is there a row **Quick ask shortcut**? **Set Shortcut…**. | GNOME's dialog (or none, since the trial's key is remembered); the row then shows `Press <Control><Alt>q` in plain words and **Turn Off**. |
| 8 | Press that key with another application focused, quick ask closed, then with it open behind another window. | Quick ask opens, or comes forward, with the focus. |
| 9 | Quit Tureen wholly, press the key; start Tureen, press it. | Nothing with Tureen closed. After the start it works again and no dialog was shown. |
| 10 | **Turn Off**, press the key. | Nothing. |
| 11 | If wished: Set Shortcut… again, remove the shortcut for Tureen in GNOME Settings (wherever GNOME 50 lists an application's global shortcuts), restart Tureen, cancel the dialog. | The row is off again and the next start asks nothing. Where GNOME lists it is worth writing down: the documentation names no place. |

*The Flatpak,* with the native install's files out of the desktop's way or on another user, since two installs of one id shadow each other (the first stop): the Flatpak half of the two earlier lists (desktop search off to begin with and found once switched on, the provider started from the exported service file; the daemon's notices, which there go through the portal; Open With for a file from a folder the Flatpak cannot see), and rows 1 to 10 above, with the Flatpak's command in row 6 and the portal's row in row 7, which was never tried there.

**The user's report, 2026-12-11.** Asked about row 1 (whether anything but the install is needed for the launcher's **Quick Ask**: no, but the old daemon is ended first), then: "Generally testing is good, let's close out step 8". No row was reported one by one, and none was reported failing; the lead does not know which of rows 6 to 11 (the key on the command, the portal's row and key) were tried. The Flatpak half was not tried: it is a gate before a release ([Left open](#left-open), row 10).

**Step 8 was closed on 2026-12-11,** at the user's word. WP-200 to WP-213 are built, with WP-204a added; the last code commit is `7904e63`. What CI said of the last commits is in [the baseline](baseline.md).

**Every "proposed" of this page, settled (2026-12-11).** Each was built as proposed unless said.

| Proposed | Settled |
| --- | --- |
| How the bus is tested (WP-200) | As proposed: a private bus from `tests/notify_service.py`; never the desktop's. |
| The reader's limits (WP-201) | 10 results, 2 characters, a snippet of 120. |
| The provider's name and path, `LaunchSearch`, the idle exit of 30 s (WP-202) | As proposed. |
| `search.enabled`, `search.message_text` (WP-203) | Both, switches, off. The first's label says "chats" though all six kinds are found: left, said in the documentation. **Corrected on 2026-12-13** (step 9, WP-233, `a648d30`): "Show sessions in desktop search". |
| The image types in the desktop file (WP-205); the document types (WP-206) | As proposed. |
| Images and documents together (WP-206) | The images attach; one question for the documents; text attached goes into the same chat. **Changed by the user's decision of 2026-12-11:** a PDF is imported only; text is attached as `--file` does. |
| A fourth origin, `quick` (WP-208) | Built, schema version 31. |
| What a quick ask may hold (WP-208) | A plain chat; anything else refused at any turn. |
| Continue's call (WP-208) | `sessions/update` with `origin: 'window'`, once. |
| `tureen quick-ask` (WP-210) | Built: the word alone goes to the window's process; with anything after it, refused. |
| Row 7 of "Where the pages disagreed": how quick ask is invoked | Both: the application's action and the command. A third since: the portal's key (WP-211). |

---

## Left open

**Gone through on 2026-12-13, for [WP-239](step-9.md#wp-239-closing-step-9).** The last column says where each row stands as step 9 closes: closed, kept (it stands as written, to be taken up when wanted or when the user says) or later.

| | What | Where it goes | At step 9's close |
| --- | --- | --- | --- |
| 1 | Collections, recipes and an "Ask Tureen" result in desktop search. | Later, if wanted (decision 2). | **Later.** |
| 2 | The portal's key binding. | **Built** (WP-211), natively. In the Flatpak it is untried: the last list. **Tried by the user in the Flatpak on 2026-12-13** ([WP-236](step-9.md#wp-236-the-flatpak-on-a-real-desktop-with-d12), row 4): the shortcut set in Preferences opens quick ask. **Closed.** | **Closed.** |
| 3 | B14's second look at quick ask, if Warty's design is not out by the second stop. | **Open.** Not out on 2026-12-11; expected in January 2027. When it is published. | **Later.** |
| 4 | The Files extension; a Shell extension; the desktop tools `notify`, `open`, `clipboard`. | Later (the GNOME page's phase 4). | **Later.** |
| 5 | D12: `flatpak kill`, an update and logout against a running daemon; Background Apps; the Background portal. | A gate before a release. **Placed on 2026-12-11:** [WP-236](step-9.md#wp-236-the-flatpak-on-a-real-desktop-with-d12), in step 9 by the user's decision. **Done on 2026-12-13,** the user's report on step 9's page and the answers in [PM7](../decisions/process-model.md#pm7-the-daemons-life): `flatpak kill` ends the daemon and the run is closed as interrupted at the next start; an install of the same version over it leaves the run going; a logout ends the daemon by a signal, its runs closed as interrupted since `311975d`; Background Apps does not list it. The Background portal is not asked. **Closed.** | **Closed.** |
| 6 | The x86 Ubuntu and Fedora re-runs; the old line's last release; the version, its date and its metainfo entry; the README's statement on AI. | Release work, not a step. **Placed on 2026-12-11:** the version, the metainfo entry and the README's statement are [WP-238](step-9.md#wp-238-the-release-entry); the re-runs and the old line's release stay gates. **2026-12-13:** WP-238 waits for the user's number, date and statement. | **Later**: gates, and WP-238 with the user. |
| 7 | More file types under Open With. | Later, if wanted (decision 7). | **Later.** |
| 8 | Step 4's rows 19 and 20 (what a question's notice names; Open from a cold start on a command's run). | When wanted. The first stop did not show them to matter. | **Kept.** |
| 9 | The names, numbers and shapes marked **proposed** on this page. | **Settled** on 2026-12-11: the table under [WP-213](#wp-213-closing-step-8). | **Closed.** |
| 10 | The Flatpak half of the three lists for the user (both stops and the last). | **Open.** Nothing of step 8 has been seen in the Flatpak on a real desktop. A gate before a release, with D12, which needs the same install. **Placed on 2026-12-11:** [WP-236](step-9.md#wp-236-the-flatpak-on-a-real-desktop-with-d12) and [WP-237](step-9.md#wp-237-what-the-flatpak-showed). **Done on 2026-12-13:** rows 1 to 7 of [WP-236](step-9.md#wp-236-the-flatpak-on-a-real-desktop-with-d12) pass in the Flatpak on GNOME Shell 50.1; what it showed was built in [WP-237](step-9.md#wp-237-what-the-flatpak-showed) (`311975d`). **Closed.** | **Closed.** |
| 11 | A search result's opening does not bring an open window forward. | **Left** (no activation token for a search provider); said in `documentation/desktop.md`. | **Kept.** |
| 12 | Two tests that failed once each on the build machines and passed on the next run: `test_socket`'s same-behaviour test (a stream item with no `sequence` when one side subscribes mid-message) and `test_daemon`'s stop under SIGTERM with a run in progress ("The stream did not close"). | **Open.** The second may be a rare real race in the daemon's stop. The lead's recommendation: a small package after step 8. **Placed on 2026-12-11:** [WP-220](step-9.md#wp-220-the-two-tests-that-failed-once). **Done on 2026-12-12** (`b79a821`): both explained, the daemon's stop fixed. **Closed.** | **Closed.** |
| 13 | A chat continued from quick ask after a Retry shows the failed turn beside the retried one (the timeline does not leave a superseded turn out). | **Left,** said in the documentation; to be hidden if the user wants. **Decided on 2026-12-11:** hidden, with a way to see it; [WP-225](step-9.md#wp-225-replaced-turns-in-the-chat-and-the-export). **Built on 2026-12-12** (`52a1bc6`): the turn asked again is shown, with "1 earlier version" under it. | **Closed.** |
| 14 | The tests' time limit is 90 minutes (the suite takes 41 to 57 on the build machines). | **Left** until the suite is cut or split. | **Kept**: 76 minutes on one runner on 2026-12-13, the user's at [WP-238](step-9.md#wp-238-the-release-entry). |
| 15 | An older Tureen that is running takes `tureen quick-ask` and does nothing. | **Left:** a restart cures it. | **Kept.** |

## Related

- [Development plan](README.md), [step 2](step-2.md), [step 3](step-3.md), [step 4](step-4.md), [step 5](step-5.md), [step 6](step-6.md), [step 7](step-7.md), [agent brief](agent-brief.md), [lead prompt](lead-prompt.md), [source map](source-map.md).
- [GNOME desktop integration](../gnome-desktop-integration.md), [Ubuntu's inference and Warty](../ubuntu-inference-and-warty.md), [process model](../decisions/process-model.md), [engine interface and protocol](../decisions/engine-interface-and-protocol.md).
- [Storage schema](../storage-schema.md), [settings inventory](../settings-inventory.md), [engine protocol](../engine-protocol.md), [command line](../tureen-cli.md), [architecture](../architecture.md).
- Experiments: [D13](../experiments/d13/results.md), [WP-58](../experiments/wp58/results.md), [E2's facts](../experiments/e-facts/gnome-portals-flathub.md).
