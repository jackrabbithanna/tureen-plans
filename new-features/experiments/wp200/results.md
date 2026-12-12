# WP-200: the search provider's start in both forms, a read beside the writer, `gapplication` in the runtime

Run on 2026-12-10, on one machine, by a subagent (the builder of WP-200), against the working tree of branch `agentic-architecture-step-8-gnome` at `69c7275` (clean). **Every figure rests on this one machine, a warm page cache and generated data. These are not CI numbers.** No model, provider or outside service was called, no keyring was read, Tureen's real data folder and database were never opened, and every bus measured on was a private `dbus-daemon` of the measurement's own. One slip is recorded under [What went wrong](#what-went-wrong).

The method is [WP-130's](../wp130/results.md#the-machine-and-how-it-ran): whole processes, the first run of each series kept apart, medians with the range, with and without bytecode, temporary HOME and XDG folders under `_build/`.

## Short answer

**A read-only read never failed beside a writer that kept its connection open, and no read was ever torn or stale. It did fail, with `SQLITE_BUSY` ("database is locked"), while the writer was opening and closing its connection around every write — even with a busy timeout of 1,000 ms (1 to 7 failures in about 2,500 to 5,000 reads). The reader can hide it: catch `sqlite3.OperationalError` and answer nothing.** No failure was found that the reader cannot hide.

Time from sending `GetInitialResultSet` to a name nobody owned (so the call made the private bus start the provider) to the answer, query `regale` (3 title hits, then message text: 10 results), both switches on, database of 2,000 sessions and 97,952 messages. Milliseconds, median (min to max), n=10 after one run kept apart.

| Where | Form | Bytecode | Cold: a new process | Alive: the same process again | First run of the cold series |
| --- | --- | --- | --- | --- | --- |
| Sandbox (`flatpak build`, Python 3.14.9) | **small process** | with | **182.4** (178.8 to 191.8) | **2.51** (2.40 to 2.60) | 177.9 |
| Sandbox | small process | without | 188.1 (185.9 to 193.3) | 2.50 (2.41 to 2.63) | 187.3 |
| Sandbox | **application, `--gapplication-service`** | with | **573.5** (561.9 to 591.0) | 2.70 (2.62 to 2.91) | 569.7 |
| Sandbox | application | without | 1,058.8 (1,044.5 to 1,094.8) | 2.64 (2.56 to 2.85) | 1,104.3 |
| Native (host Python 3.14.4) | small process | with | **137.7** (136.4 to 146.8) | 2.47 (2.35 to 2.60) | 144.0 |
| Native | small process | without | 140.0 (137.0 to 143.7) | 2.34 (2.25 to 2.40) | 141.0 |
| Native | application | with | 506.2 (499.5 to 511.8) | 2.42 (2.28 to 2.55) | 518.5 |
| Native | application | without | 850.6 (840.1 to 882.8) | 2.43 (2.32 to 2.54) | 892.6 |

- **The form: the small process.** Decision 5's proposed "clearly faster" (a third less time) is not near: the application's form is **3.1 times slower** cold in the sandbox (573 against 182 ms) and 3.7 times natively. Alive, the two are the same (2.4 to 2.7 ms). Nothing measured here argues for the application's form.
- **Bytecode hardly matters to the small process** (182 against 188 ms): its own modules are three small files; the rest is the runtime's, compiled either way. To the application's form it is nearly half (573 against 1,059 ms).
- **Half the small process's start is `import gi`** (about 100 ms of 182 in the sandbox), and most of that is PyGObject importing `asyncio` (83 ms in `-X importtime`). The query itself is 4 to 5 ms of it.
- **`gapplication` is in the Platform runtime** (`org.gnome.Platform//51`, `files/bin/gapplication`), in the SDK the build folder runs on, and on the host.

## The machine and how it ran

- **Raspberry Pi 5**, 4 cores, 16 GB, SD card, Ubuntu 26.04.1, kernel 7.0.0-1024-raspi, aarch64, as WP-58 and WP-130. **The root file system was 99% full** (about 0.6 GB free when this package began); see [What went wrong](#what-went-wrong).
- **Sandbox:** `flatpak build _flatpak` (GNOME 51 SDK, Python 3.14.9, SQLite 3.53.4, PyGObject from the SDK). **Native:** the host's own Python 3.14.4 with its `gi` and SQLite 3.46.1 (FTS5 checked). No venv was needed: the small process imports nothing the host lacks, and `src.main` imports with no `sqlite_vec` (it is loaded lazily).
- **The schema is at version 30**, not 29 as the step page's "What the source has today" says (version 30 is `migrate_folder_seen`). The prototype checks 30.

### The database

`make_db.py`, inside the sandbox, through the real stores: `DatabaseManager` (every migration, version 30), then `RunDatabase.start_run`, `append_event` and `set_content` for every run, as the engine writes them, so `messages`, `title_search` and `message_search` were filled by the store's own `_derive`. Runs were written round-robin across sessions in random order.

| | |
| --- | --- |
| Sessions | 2,000: chat 1,228, image 202, agent 195, decision 163, comparison 119, conversation 93; origin `window` 1,790, `cli` 142, `mcp` 68 |
| Messages | 97,952 (user 47,877, assistant 48,976, tool 1,099), 70.9 M characters; 47,877 runs, 194,805 rows of `run_events` |
| Search rows | `title_search` 2,000; `message_search` 95,968, of which 214 are tool results given as content parts (indexed by the store, so the reader's join to `messages` is needed to leave them out) |
| Words | Zipf-weighted draws from 8,000 dictionary words (`words.txt`): common, middling and rare words all occur |
| Settings | `search.enabled` and `search.message_text`, both `true`, written as rows of `settings` by hand (the keys are WP-203's, not yet in the registry) |
| Time to make | **3,170 s (53 min)**: about 300,000 small transactions, 7 to 13 ms each. The commits' cost is FTS5's segment merging at commit, not fsync (a plain WAL commit here is 0.025 ms) |
| Size | **547 MB** (`tureen.db` after close; no `-wal`, no `-shm`) |

The large database was **removed** after part A, on the lead's instruction (the disk was full). To make it again: `flatpak build _flatpak python3 -B docs/new-features/experiments/wp200/make_db.py` (about 55 minutes and 0.55 GB). `WP200_SMOKE=1` makes the small one part B used: 20 sessions, 980 messages, 5.6 MB, in about 25 s, at `_build/wp200/smoke/`.

### Part A: how the start was timed

- **The bus.** For each series (form × bytecode × case) `bench.py` started a fresh private `dbus-daemon` with a config of its own: `listen` on a socket in the series' folder, `allow own="*"`, and **one** `<servicedir>`: the series' folder, holding one `.service` file the driver wrote for the provider's name. No standard service folders, so nothing else can be activated. The driver refused to go on if the address equalled the environment's `DBUS_SESSION_BUS_ADDRESS`, and gave every process the private address. The daemon was ended by its own PID after each series.
- **The provider's environment** (the bus hands it its own): `HOME` and every `XDG_*` folder, `TMPDIR` and the runtime folder under `_build/wp200/s/<series>`, `WP200_DB` the database, `WP200_LIFE=90` (every provider ends by itself 90 s after it starts), `PYTHONNOUSERSITE=1`; for the application also `GDK_BACKEND=broadway` on the driver's own `gtk4-broadwayd --address 127.0.0.1 :57` (its socket in the series' runtime folder, ended by its PID), `GDK_DEBUG=no-portals`, `ADW_DISABLE_PORTAL=1`, `GIO_USE_VFS=local`, `GSETTINGS_BACKEND=memory`, `GSETTINGS_SCHEMA_DIR=_build/data`. No `DISPLAY`, no `WAYLAND_DISPLAY`, no keyring variable.
- **The names.** Small process: `io.github.jackrabbithanna.Tureen.SearchProvider` at `/io/github/jackrabbithanna/Tureen/SearchProvider`, interface `org.gnome.Shell.SearchProvider2` (all five methods; the two result sets and `GetResultMetas` answer, `ActivateResult` and `LaunchSearch` do nothing). Application: the same object on the application's own connection, under the name `io.github.jackrabbithanna.Tureen`, exported from `do_dbus_register` of a subclass in `app_entry.py`; `src/main.py` was not edited. A second interface of the measurement's own (`…Tureen.WP200`: `Report`, `Quit`) let the driver read the process's marks and end it.
- **Cold:** 1 + 10 runs, each a new process the call itself started; after each answer the driver called `Report` and `Quit` and waited on a pidfd for that exact process to end (it sent no signal to it) and for the name to be free. **Alive:** one start, then 1 + 10 calls to the same process. Times are `time.monotonic()` around a blocking `call_sync` in the driver; the providers wrote their own monotonic marks (one clock for every process of the machine).
- **Bytecode:** each series ran from a fresh copy of the provider's files (for the application also a copy of `src/` and `tureen.gresource`): `with` compiled by `compileall` first (3 `.pyc` for the small process, 250 for the application), `without` no `__pycache__` and `PYTHONDONTWRITEBYTECODE=1`.
- **The database's files** were the same before and after every series (checksums in `raw/bench-*.json`): the main file never changed. `-wal` (empty) and `-shm` were present for every cold run, left by an earlier read-only open (see part B).

### What the application's form did and did not do

`TureenApplication` defines no `do_startup`; its `startup` handler only sets the text direction. The daemon is attached in `do_activate` (through the start-up window and `open_context`). Under `--gapplication-service` nothing calls `activate`, and the subclass made `do_activate` and `open_context` raise (and replaced `attach.attached` and `attach.start` with functions that raise), so an attempt would have shown in the bus's log. **None did:** after its first answer each application process reported no windows, no child processes and one Python thread (`raw/bench-*-app*.json`, `windows`, `child_processes`, `threads`); the bus logs hold only activation lines; no process naming a series' folder was left after any series; the real data folders' listings (stat only) were the same before and after.

## A. What the start is made of

The small process in the sandbox, with bytecode, cold; medians of the 10 runs' own marks (`bench.py report`):

| Step | ms |
| --- | --- |
| The call sent → the provider's first line (the bus forks and execs, the interpreter and `site` start) | 23.6 |
| `import gi` | 102.2 |
| `from gi.repository import Gio, GLib` | 33.2 |
| `provider_common`, `reader`, `sqlite3`, `json` | 9.6 |
| The session bus connection | 2.8 |
| `RequestName` | 2.1 |
| Name owned → the waiting call delivered | 3.6 |
| `sqlite3` read-only open | 0.3 |
| `PRAGMA user_version` and the two switches | 1.3 |
| The titles query | 0.3 |
| The messages query (to 10 sessions) | 2.6 |
| The answer → the caller has it | 0.7 |
| **Sum** | about 182 |

Natively the same steps are 18.4, 72.6, 27.0, 7.0, 3.1, 1.7, 2.5, 0.2, 1.3, 0.3, 2.6, 0.6 ms (137.7 in all).

The application's form, sandbox, with bytecode: first line 25.8, `import gi` with GTK 4 and Adw 182.4, `src.main` (with the resource) 274.8, the rest of the imports 3.2, to `do_dbus_register` 6.7, to `startup` 74.0 (GTK and Adw's own start on the display), then the same query as above. Without bytecode `src.main` is 757.7 ms. It loads 425 modules and 21 GObject namespaces (Gtk, Gdk, Adw, GtkSource, Soup, …) against the small process's **203 modules and six namespaces (GLib, GLibUnix, GModule, GObject, Gio, GioUnix)**. The small process's check after its first answer found **nothing of Gtk, Gdk, Adw, GdkPixbuf, Gsk, Pango or Graphene, and nothing of `src` or `tureen`** loaded (201 modules natively).

**Whole processes, spawn to exit** (`startup.py`; n=10 after one kept apart; exit seen on a pidfd):

| | Sandbox | Native |
| --- | --- | --- |
| `python3 -c pass` | 27.6 (26.6 to 28.1) | 18.5 (17.6 to 21.8) |
| `import sqlite3` | 36.0 (35.2 to 37.9) | 24.7 (23.7 to 25.4) |
| `import gi` | 156.3 (154.1 to 157.1) | 116.5 (114.2 to 120.7) |
| `gi` + Gio, GLib | 195.9 (191.8 to 201.8) | 147.2 (144.5 to 164.4) |
| `gi` + Gio, GLib + `sqlite3` + `json` | 201.5 (199.9 to 210.6) | 152.2 (149.3 to 154.9) |
| `gi` + Gtk 4 + Adw (for scale) | 246.0 (241.8 to 256.5) | not run (see below) |

`-X importtime` (`raw/importtime-*.txt`): `gi` 102 ms in the sandbox (71 natively), of which `asyncio` 83 ms (56): PyGObject imports it at `import gi`. `gi.repository.Gio` 29 ms. That `asyncio` import is the largest single piece of the small process's start, and a provider written on Gio cannot avoid it.

**The query alone** (`query_times.py`; in process, the file in the page cache; each row: a new read-only connection, its open and first search kept apart, then 20 more searches on it; ms):

| Input | Titles only: results, median (range) | With message text: results (from messages), first, median (range) |
| --- | --- | --- |
| `ha`, a 2-character prefix with many title hits | 10, 0.14 (0.13 to 0.24) | 10 (0), 1.2, 0.13 |
| `ev`, a 2-character prefix with 5 title hits | 5, 0.11 (0.11 to 0.14) | 10 (5), 3.3, **1.28** (1.26 to 1.39) |
| `the`, the commonest word | 10, 0.21 (0.20 to 0.24) | 10 (0), 1.3, 0.21 |
| `regale`, as measured above (3 titles, 3,154 messages) | 3, 0.10 (0.10 to 0.14) | 10 (7), 3.3, **1.40** (1.38 to 1.58) |
| `lorgnette`, rare (0 titles, 133 messages) | 0, 0.08 | 10 (10), 2.0, 0.50 (0.49 to 0.62) |
| `qzxv`, no such word | 0, 0.08 | 0, 1.3, 0.13 |
| `write the code`, three words | 0, 0.23 (0.23 to 0.26) | 10 (10), 46.2, **44.0** (43.5 to 45.2) |

Sandbox figures; native ones are within a few hundredths of a millisecond, except three words with text: 50.3 ms. A new connection opens in 0.1 to 0.25 ms. **The slow case is several common words with message text** (44 to 50 ms: FTS5 intersects the long lists of `the`, `write` and `code`, then the join). Every query that reaches 10 titles stops there. The first search on a new connection costs about 1 to 2 ms more (schema read).

## B. A read beside a writer

`beside_writer.py`, standard library only. **Run on the small database** (20 sessions, 980 messages, 5.6 MB) after the first attempt on the large one filled the disk; each case on a fresh copy under `_build/wp200/b/`, removed after it. Each case 20 s. The writer is a process of its own, as the daemon writes: WAL, `synchronous=NORMAL`, busy timeout 5,000 ms, foreign keys on, `wal_autocheckpoint` at its default; `BEGIN IMMEDIATE` transactions of a session, its run, its messages, their `title_search` and `message_search` rows and a counter row, of 1 to 20 messages mostly, 100 to 300 in 8%, 500 to 1,000 in 2%; every 25th transaction a checkpoint, `PASSIVE`, `RESTART` and `TRUNCATE` in turn. Hard caps: 20,000 messages, 50 s, a `-wal` of 100 MB, 250 MB free (none but the row cap was reached). Each read is one read transaction: the counter, the newest batch's title and messages counted by a token only that batch has (**torn** if they disagree with the counter), then the reader's two queries. **Stale**: a read that began after a later batch's commit had returned, yet saw an older batch.

| Case | Busy timeout | Reads (sandbox / native) | Errors | Torn, stale | Read ms: median, p99, max (sandbox) |
| --- | --- | --- | --- | --- | --- |
| One connection kept | 0 | 41,226 / 42,230 | **0 / 0** | 0, 0 | 0.42, 1.31, 7.2 |
| | 250 | 39,841 / 44,791 | 0 / 0 | 0, 0 | 0.41, 1.32, 3.6 |
| | 1,000 | 35,198 / 48,954 | 0 / 0 | 0, 0 | 0.46, 1.80, 4.6 |
| A new connection for each search | 0 | 6,713 / 9,239 | **0 / 0** | 0, 0 | 1.94, 8.67, 26.4 |
| | 250 | 8,598 / 8,493 | 0 / 0 | 0, 0 | 1.64, 4.52, 62.2 |
| | 1,000 | 8,437 / 9,250 | 0 / 0 | 0, 0 | 1.90, 4.00, 9.3 |
| A new connection each time, **and the writer opens and closes its connection around every transaction** | 0 | 5,258 / 6,657 | **50,651 / 58,065** `SQLITE_BUSY`, `SQLITE_BUSY_RECOVERY` | 0, 0 | 1.89, 4.85, 13.8 |
| | 250 | 2,680 / 4,397 | **30 / 13** `SQLITE_BUSY` | 0, 0 | 1.81, 106, 254 |
| | 1,000 | 2,560 / 5,020 | **7 / 1** `SQLITE_BUSY` | 0, 0 | 1.92, 80, 1,004 |

(Errors are failed attempts beside the successful reads; at timeout 0 the loop retried at once, so they outnumber the reads.)

- **While the writer holds its connection, a read-only read never failed, was never torn or stale,** with any timeout, one connection or a new one each time. Reads did not wait: the longest was 26 ms (62 ms once, timeout 250).
- **When the writer's connection opens and closes** (its last close deletes `-wal` and `-shm`; its next open recovers the WAL index), a new read-only connection meets `database is locked` (`SQLITE_BUSY`, and `SQLITE_BUSY_RECOVERY` at timeout 0). The busy timeout shortens the window but does not close it: at 1,000 ms some reads waited the whole second and still failed. **This is what a provider will meet at the daemon's start and stop,** and whenever the daemon's last connection closes; the daemon keeps its connections for its life (`ConnectionProvider`, one per thread), so not between. The reader can always hide it: it is raised as `sqlite3.OperationalError`, and an empty answer is what WP-202 already gives on any error.
- **The reader never made a write wait:** `BEGIN IMMEDIATE` waited at most 1.7 ms. **It did make a checkpoint wait:** a `RESTART` or `TRUNCATE` checkpoint waits for readers on its busy handler, and in four cases (sandbox once, native three times) one waited the writer's whole 5 s and came back with `busy=1` (not done). `PASSIVE` never waited for the reader. The daemon's code runs `TRUNCATE` only after `VACUUM` at an upgrade (`database.py` `_vacuum`), and the auto-checkpoint is passive, so as the daemon is written this costs it nothing; a future `TRUNCATE` or `RESTART` beside a provider kept alive could wait up to the busy timeout.
- **Some commits took seconds** (up to 10.5 s, 3 messages, sandbox) with no wait in `BEGIN IMMEDIATE`: those are commits that ran the automatic checkpoint, whose cost is writing to the SD card, which was nearly full. Whether the reader played any part in that was not separated (no writer-alone run was made).

**Partial, on the large database (stopped, see below):** the first case only (one connection kept, timeout 0, 20 s, sandbox) ran in place on the 547 MB file before the lead stopped the run: 94,188 reads, **0 errors, 0 torn, 0 stale**, median 0.20 ms, max 25 ms; the writer wrote 10,720 messages in 238 transactions with no error, `BEGIN IMMEDIATE` waiting at most 0.03 ms, one commit 3.7 s, `RESTART` checkpoints up to 3.6 s (`raw/beside-large-partial-sandbox.log`). Nothing else on the large file was measured.

### Opening in odd states (same results in the sandbox and natively)

A read-only open (`mode=ro`) and one search on a fresh copy of the small database in each state, then again with `&immutable=1` (`raw/beside-*.json`, `files`):

| State | `mode=ro` | Files a read changed or made | `immutable=1` |
| --- | --- | --- | --- |
| Cleanly closed: no `-wal`, no `-shm` | works | **creates `-wal` (empty) and `-shm`**, and leaves them | works, right here (nothing in a WAL to miss), creates nothing |
| `-wal` with frames, no `-shm` | works, sees the WAL's rows | creates `-shm` | **wrong answer**: 20 sessions instead of 70 (the WAL is ignored) |
| `-wal` and `-shm` present, writer gone | works | `-shm` | wrong answer |
| Folder `chmod 555`, `-wal` and `-shm` present, files writable | works | `-shm` | wrong answer |
| Folder 555, `-wal` and `-shm` present, files 0444 | works | nothing | wrong answer |
| Folder 555, no `-wal`, no `-shm` | **fails: `SQLITE_READONLY_DIRECTORY`, "attempt to write a readonly database"** | nothing | works, right here |
| Folder 555, `-wal` with frames, no `-shm` | **fails: `SQLITE_CANTOPEN`, "unable to open database file"** | nothing | wrong answer |
| Folder 555, writer live (opened before the chmod) | works, sees the writer's newest rows | `-shm` | not tried |
| No file at all (`mode=ro`) | fails: `SQLITE_CANTOPEN` | nothing (no file made) | |

- **Which files a read changes:** the **main database file never** (checked in every case, part A included). The **`-wal` never** when it exists (a reader writes no frame); when absent, a read creates it empty. The **`-shm` is changed by the first read after each change of the WAL** (the reader takes its read mark there, or rebuilds the index), and created when absent; a second and third read with nothing written between left it byte for byte the same. With the files read-only (0444) nothing changed. So **WP-201's "the database's files are byte for byte unchanged after a search" can hold for the main file always, and for `-wal` when it existed before; not for `-shm`, and not for the set of files** (a read of a cleanly closed database adds two).
- **A read-only connection does create files:** `-wal` and `-shm`, when they are absent and the folder is writable. It cannot remove them (they stay after it closes); the daemon's next last close removes them (seen: after the writer closed, only `tureen.db` was left).
- **A folder the reader may not write to** works only while `-wal` and `-shm` exist (made by the daemon). After a clean close it fails, with one of two errors. In both Tureen's native install and the Flatpak, the provider runs as the user and its data folder is the user's own, so this is not the expected case; if it happens it is an error to catch.
- **`immutable=1` must not be used beside a live writer:** it tells SQLite the file cannot change, so it takes no lock and ignores the WAL. It answered from the main file alone: every state with frames in the WAL gave the wrong count, with no error. Beside a writer that checkpoints it could read pages mid-write.

## C. `gapplication` in the runtime

`raw/gapplication.txt` (read-only looks; nothing installed):

- **Inside `flatpak build _flatpak`:** `/usr/bin/gapplication` exists. That is the **SDK** (`org.gnome.Sdk//51`), which the build folder runs on, not the Platform.
- **In the Platform itself:** `org.gnome.Platform//51` is installed (user installation, commit `983d5ef8…`, 2026-11-23); `files/bin/gapplication` is there (69,280 bytes, the same size as the SDK's), beside `gdbus`. So an installed Flatpak of Tureen, which runs on the Platform, has `gapplication`.
- **The host:** `/usr/bin/gapplication`, from `libglib2.0-bin`.

## D. The form

**The small process.** It answers its first query in 182 ms cold in the sandbox and 138 ms natively; the application's form takes 573 ms and 506 ms (more than three times as long), and over a second without bytecode in the sandbox. Alive, the two are the same. By decision 5 and the proposed "a third less", the application's form would have had to answer in about 120 ms; it is nowhere near.

## What WP-201 and WP-202 should know

- **Open:** `sqlite3.connect('file:' + quote(path) + '?mode=ro', uri=True, timeout=…, isolation_level=None)`, never a pragma that writes, one `BEGIN` … `COMMIT` around the version check, the switches and the queries (so all see one snapshot). A missing file raises `SQLITE_CANTOPEN` and makes no file: "nothing".
- **Timeout:** 250 ms is enough. Beside a writer that holds its connection, no read waited at all; around the writer's open and close, a longer timeout only turns a quick failure into a slow one (1,000 ms still failed). Prefer a short timeout and an empty answer.
- **Errors to catch:** `sqlite3.OperationalError` with `SQLITE_BUSY` and `SQLITE_BUSY_RECOVERY` ("database is locked"), `SQLITE_CANTOPEN` ("unable to open database file"), `SQLITE_READONLY_DIRECTORY` ("attempt to write a readonly database"); simplest is all of `sqlite3.Error`, each an empty answer and a log line.
- **Files:** the reader creates `-wal` and `-shm` when they are absent and changes `-shm`. WP-201's "byte for byte unchanged" test should check the main file (and `-wal` if it existed before), not `-shm` or the folder's listing.
- **The query** (the prototype, `reader.py`): titles, `SELECT s.id,s.title,s.kind FROM title_search JOIN sessions s ON s.id=title_search.session_id WHERE title_search MATCH ? AND s.kind IN (listed) AND s.origin='window' ORDER BY title_search.rowid DESC LIMIT 10`; then, with the second switch and while fewer than 10, `… FROM message_search JOIN sessions s ON s.id=message_search.session_id JOIN messages m ON m.uid=message_search.message_uid WHERE message_search MATCH ? AND s.kind IN (…) AND s.origin='window' AND m.role IN ('user','assistant') ORDER BY message_search.rowid DESC`, read row by row until 10 distinct sessions, with `snippet(message_search,2,'','','…',20)` cut to 120 characters. The expression is `history._expression`'s. 0.1 to 1.4 ms for one word, 44 to 50 ms for three common words with message text.
- **The provider's start** is mostly `import gi` (with `asyncio`) and Gio; its own code and the query are about 15 ms of 182. The bus waits for the name to be owned, so registering the object before `RequestName` is enough for the first call to be answered.
- **`ActivateResult` was not measured** (it does nothing here); nor `org.freedesktop.Application.Open` to the window.

## What was not measured, and why

- **GNOME Shell.** Nothing of the Shell was asked; its own timeout and how it calls (the step page leaves it to the user's list).
- **A cold page cache.** Dropping it needs `sudo`. Every figure is with the files read already.
- **An installed Flatpak (`flatpak run`) and D-Bus activation through the Flatpak's exported service file.** `flatpak build` was used; WP-58 put the sandbox's entry at about 115 ms, which would add to both forms alike.
- **Part B on the large database**, beyond the one partial case above: stopped because the disk was full. Read times on the small database are not those of a large one (part A's query table gives those, without a writer).
- **A writer-alone baseline** for the writer's slow commits, to separate the SD card from the reader.
- **The real daemon as the writer.** The writer is a script that writes the same tables in transactions of the same kind; the daemon's `run_events` rows and its own checkpoint pattern are not in it.
- **The cold series with no `-wal` and `-shm`:** every cold run of part A found them present (left by an earlier read). Creating them costs well under a millisecond (the open column above).

## What went wrong

- **The disk.** The root file system had about 0.6 GB free when this package started. The 547 MB database fit; the first part B run then **copied it, which filled the disk** (`OSError: No space left on device` in the writer; the copy was removed at once). A second run **in place on the large file** grew it from 547 to about 630 MB in one 20 s case, and **the lead stopped that run** (python PID 3048422 and its writer 3048493, by exact PID) for the same reason. On the lead's instruction the large database was then deleted, and part B was run again on the 5.6 MB database with caps on rows, seconds, WAL size and free space. Free space: 450 MB before the deletion, 1,102 MB after; 5,259 MB at the end of part B (others freed space meanwhile); `_build/wp200` removed at the end.
- **A host step that should not have run as it did.** The first version of `startup.py`, run natively, timed `import gi; … from gi.repository import Gtk, Adw` eleven times with the host's own environment minus `DBUS_SESSION_BUS_ADDRESS`: `WAYLAND_DISPLAY` and the real `XDG_RUNTIME_DIR` were still set. Importing Gtk 4 initialises GDK, which would have connected to the desktop's Wayland display and may have asked the Settings portal for its values over the desktop's session bus (GLib's fallback, `$XDG_RUNTIME_DIR/bus`). No window was made and nothing was written, but **that breaks the rule against the desktop's bus and portals**, and it is reported here. The script now gives every step an environment with no display, a runtime folder of its own and a bus address that does not exist, and does not run the Gtk step on the host. The same first version also measured spawn-to-exit through `subprocess.run(timeout=…)`, whose wait polls in steps of up to 50 ms; its figures were thrown away and the step re-run with a pidfd.

## Files in this folder

Run from the repository root.

- `make_db.py`: the database, through the real stores, in the sandbox: `flatpak build _flatpak python3 -B docs/new-features/experiments/wp200/make_db.py` (about 55 min, 0.55 GB; mind the free space), or with `--env=WP200_SMOKE=1` the 5.6 MB one. `words.txt`: its words.
- `reader.py`: the prototype reader (standard library only). `provider_common.py`: the exported objects. `small_entry.py` and `small_provider.py`: the small process. `app_entry.py`: the application's form (a subclass of `TureenApplication`, `src/` unedited).
- `bench.py`: part A's driver: `flatpak build --env=WP200_TERM=regale _flatpak python3 -B docs/new-features/experiments/wp200/bench.py sandbox small,app`; on the host `WP200_TERM=regale python3 -B docs/new-features/experiments/wp200/bench.py native small` (and `native app`); `bench.py report` prints the tables and breakdowns.
- `startup.py`: whole-process steps and `-X importtime`: `… startup.py sandbox` in the sandbox, `… startup.py native` on the host.
- `query_times.py`: the query alone: `WP200_INPUTS="$(cat docs/new-features/experiments/wp200/raw/query-inputs.json)"`, then `… query_times.py sandbox|native` (in the sandbox pass it with `--env=WP200_INPUTS=…`); `query_times.py --pick` lists candidate words.
- `beside_writer.py`: part B on the small database: `flatpak build _flatpak python3 -B docs/new-features/experiments/wp200/beside_writer.py sandbox`, and `python3 -B … beside_writer.py native`. It refuses to start under 300 MB free.
- `gapplication.sh`: part C: `sh docs/new-features/experiments/wp200/gapplication.sh`.
- `raw/`: `make_db.json`, `make_db.log`, `make_db_smoke.json`; `bench-sandbox-small-app.json`, `bench-native-small.json`, `bench-native-app.json` (every run, every process's marks and modules, the bus logs, the database's checksums before and after, the real folders' listings before and after); `startup-*.json`, `importtime-*.txt`; `query-*.json`, `query-inputs.json`; `beside-sandbox.json`, `beside-native.json` and their logs; `beside-large-partial-sandbox.log` (the stopped run); `gapplication.txt`.
