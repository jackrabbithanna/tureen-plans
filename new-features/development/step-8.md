# Step 8: GNOME: search, Open with, quick ask

Written on 2026-12-06. This page cuts step 8 of the [development plan](README.md) into packages, WP-200 to WP-213. The cutting, the order and the sizes are my proposal. What the user decided is in [one table](#decided-on-2026-12-06); everything else that is new is marked **proposed**.

It is the last step in the build order. What comes after it is [release work](README.md#gates-before-a-release), which is not cut here.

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
- **The schema is at version 29.**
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
| [WP-200](#wp-200-measurements) | Measurements | M |
| [WP-201](#wp-201-the-read-only-reader) | The read-only reader | M |
| [WP-202](#wp-202-the-search-provider) | The search provider | L |
| [WP-203](#wp-203-the-search-switches) | The search switches | S |
| [WP-204](#wp-204-the-missing-actions) | The missing actions | S |
| | **Stop and look** | |
| [WP-205](#wp-205-open-with-images) | Open with: images | M |
| [WP-206](#wp-206-open-with-documents) | Open with: documents | M |
| [WP-207](#wp-207-rejoining-a-run-on-opening) | Rejoining a run on opening | M |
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

**To settle.** Whether the reader may read the WAL file's shared memory in a folder it cannot write to (WP-200 measured it). In the Flatpak the provider runs in the app's sandbox and sees the same data folder.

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

---

### WP-203. The search switches

**Builds.**

- **Two settings (proposed names):** `search.enabled` and `search.message_text`, both switches, both off. `search.message_text` is already in the [storage schema](../storage-schema.md); `search.enabled` is new.
- **Their rows in Preferences,** in a group of their own (**proposed:** "Desktop Search", on the General page). The second row is unavailable while the first is off. The group's words say what is shown where: titles appear in the Activities overview as you type; with the second switch, lines of what you and the model wrote do too; GNOME's Settings → Search can also switch Tureen off.
- **Translations** in all fourteen catalogs.

**Touches.** `src/settings_registry.py`, `src/settings_descriptors.py`, the Preferences page. Tests: `tests/test_settings_store.py` (`KEYS`, the shown list), `tests/test_preferences.py` (the row order), `tests/test_search_reader.py` (the reader reads what Preferences wrote).

**Done when.** A switch turned on in Preferences is what the reader then reads from the database; both are off in a new data folder.

---

### WP-204. The missing actions

**Builds.**

- **`new-agent`,** an application action and a desktop action, "New Agent", beside the four built. It opens a New Agent tab and starts nothing.
- Nothing else. `quick-ask` comes with [WP-210](#wp-210-the-quick-ask-command).

**Reads.** [Desktop actions](../gnome-desktop-integration.md#2-desktop-actions-and-app-actions), [WP-110](step-4.md#wp-110-desktop-actions-and-session-links).

**Touches.** `src/main.py`, the desktop file, the catalogs. Tests: `tests/test_app_actions.py` and `tests/test_session_links.py`, which pin the lists of actions.

**Done when.** The pinned lists hold five; the action opens the tab in a window that was closed.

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

---

### WP-210. The quick ask command

**Builds.** The documented way to bind a key ([decision 6](#decided-on-2026-12-06)).

- **`tureen quick-ask` (proposed):** a word the launcher sends to the window's process before anything heavy is loaded, as it sends a link. There it activates `app.quick-ask` on the running application, or starts it. It takes no arguments and prints nothing. It is the one such word; C21's rule for the command line is otherwise unchanged.
- **A desktop action, "Quick Ask",** so the launcher's menu has it too.
- **The words,** in the documentation and in Preferences beside the model's row: GNOME Settings → Keyboard → Custom Shortcuts, with the command to paste. Where WP-200 found `gapplication` in the runtime, the Flatpak's line uses `flatpak run … quick-ask` all the same, since that is what a user can type.

**Touches.** `src/tureen.in`, `src/cli/names.py`, `src/main.py`, the desktop file, `data/tureen.1`, the completions. Tests: `tests/test_cli.py`, `tests/test_cli_complete.py`, `tests/test_app_actions.py`, `tests/test_session_links.py`.

**Done when.** The word reaches the action on a private bus with an application running and with none; `tureen quick-ask something` is refused in words; the pinned lists hold the new action.

---

### WP-211. The Global Shortcuts portal: a trial

**Builds.** A trial first, and code only if it works.

- **The lead asks the user** before anything is run. The trial is a small script, kept in `experiments/wp211/` and not in the tree, that calls `org.freedesktop.portal.GlobalShortcuts` once on the user's own session to ask for one shortcut, and records what the desktop showed. The user runs it or watches it run. It is tried from an installed Flatpak and from a native install started from its desktop file.
- **If the dialog appears and the key arrives:** a "Set Shortcut…" button in Preferences beside the documented command, and the application listening for the portal's signal to activate `app.quick-ask`. The method is tested for, not the version number ([E2](../experiments/e-facts/gnome-portals-flathub.md)). Where the portal refuses, the button is not shown.
- **If it does not:** what happened is written down, nothing is built, and the portal goes to [Left open](#left-open).

**Reads.** [Quick ask](../gnome-desktop-integration.md#8-quick-ask), the GNOME page on what an unsandboxed app gets, [E2's facts](../experiments/e-facts/gnome-portals-flathub.md).

**Done when.** The trial's result is on this page, and either the button works against a fake portal on the private bus or the package says why there is none.

---

### WP-212. Documentation

**Builds.** `documentation/desktop.md` (the name is the package's): desktop search, its two switches and what each shows in the overview; Open With and its two questions; quick ask, its model, what Continue does and that closing forgets; binding a key. The pages that say these are "not built" are brought up to date.

**Done when.** The page's settings names and its command are held to the source by a test.

---

### WP-213. Closing step 8

**Builds.** The last list for the user: quick ask from a bound key, native and Flatpak; its answer with the user's own small model, if they wish; Continue. The pages are brought up to what was built. [Left open](#left-open) is closed or listed, and what remains before a release is gathered in one place for the [release gates](README.md#gates-before-a-release).

**Done when.** The user's report is on this page; every **proposed** on this page is settled or listed.

---

## Left open

| | What | Where it goes |
| --- | --- | --- |
| 1 | Collections, recipes and an "Ask Tureen" result in desktop search. | Later, if wanted (decision 2). |
| 2 | The portal's key binding, unless WP-211's trial works. | Later. |
| 3 | B14's second look at quick ask, if Warty's design is not out by the second stop. | When it is published. |
| 4 | The Files extension; a Shell extension; the desktop tools `notify`, `open`, `clipboard`. | Later (the GNOME page's phase 4). |
| 5 | D12: `flatpak kill`, an update and logout against a running daemon; Background Apps; the Background portal. | A gate before a release. |
| 6 | The x86 Ubuntu and Fedora re-runs; the old line's last release; the version, its date and its metainfo entry; the README's statement on AI. | Release work, not a step. |
| 7 | More file types under Open With. | Later, if wanted (decision 7). |
| 8 | Step 4's rows 19 and 20 (what a question's notice names; Open from a cold start on a command's run). | When wanted; the first stop may show whether they matter. |
| 9 | The names, numbers and shapes marked **proposed** on this page. | Each at its package. |

## Related

- [Development plan](README.md), [step 2](step-2.md), [step 3](step-3.md), [step 4](step-4.md), [step 5](step-5.md), [step 6](step-6.md), [step 7](step-7.md), [agent brief](agent-brief.md), [lead prompt](lead-prompt.md), [source map](source-map.md).
- [GNOME desktop integration](../gnome-desktop-integration.md), [Ubuntu's inference and Warty](../ubuntu-inference-and-warty.md), [process model](../decisions/process-model.md), [engine interface and protocol](../decisions/engine-interface-and-protocol.md).
- [Storage schema](../storage-schema.md), [settings inventory](../settings-inventory.md), [engine protocol](../engine-protocol.md), [command line](../tureen-cli.md), [architecture](../architecture.md).
- Experiments: [D13](../experiments/d13/results.md), [WP-58](../experiments/wp58/results.md), [E2's facts](../experiments/e-facts/gnome-portals-flathub.md).
