# WP-58: D5 in full, the 3 s probe, a session over the real socket, drawing on a real display

Run on 2026-11-30, on one machine, by a subagent (the builder of WP-58), against the tree at `7c2421e` (branch `agentic-architecture`, clean). **Every figure below rests on this one machine, on generated data and on a scripted provider.** No model, provider or outside service was called, no keyring was read, and the user's Tureen data was not opened.

## The machine and how it ran

- **Raspberry Pi 5 Model B Rev 1.1**, 4 cores, 16 GB of memory (9.3 GB available at the start, `raw/setup.jsonl`; the 1 GB swap was full when read on the host at the end), storage a 59.5 GiB SD card (`mmcblk0`, ext4 root). Ubuntu 26.04.1, kernel 7.0.0-1024-raspi, aarch64. Flatpak 1.16.6.
- **Everything of Tureen ran inside `flatpak build _flatpak`**, which is how the app runs here: the GNOME 51 SDK's Python 3.14.9, SQLite 3.53.4, GTK 4.24.1, libadwaita 1.10.0, PyGObject 3.58.1, from the repository's source (`src/`, not an installed copy). Note: the build folder's metadata is still the old app id, so `FLATPAK_ID` inside is `io.github.jackrabbithanna.Gnollama`; every run named its runtime folder explicitly, so it did not matter here.
- **Warm page cache throughout.** Caches were not dropped (no sudo). Every repeated figure is with the source, the interpreter and the database already read. "Cold" on this page means **no daemon running**, never a cold disk.
- **Bytecode cached.** Every process had `PYTHONPYCACHEPREFIX` set to a folder under `_build/wp58_out`, so `.pyc` files were written there and the repository's `__pycache__` was not touched. The first run of the cold path compiled into that folder and is kept apart below ("uncached").
- **The daemon is `tests/daemon_child.py --app`**, wrapped by `wdaemon.py`: the application's kinds (`runtime.APP_KINDS`), `OllamaProvider` patched inside the daemon, keys in memory (`host_kit.MemoryKeys`), an alarm (`--life`), the grace given on its command line. Its imports were split: what `tureen daemon` itself imports (`src.daemon`, `src.runtime`) is timed apart from the tests' scaffolding (`daemon_child`, `unittest.mock`, `host_kit`), and the scaffolding's 11 to 12 ms are subtracted where said. `TUREEN_DAEMON_DUMPABLE=1` was set so that `/proc/<pid>/smaps_rollup` of the daemon could be read; it changes one `prctl` and nothing else.
- **Times** are `time.monotonic()` (CLOCK_MONOTONIC, one clock for every process), written as marks by each process into a trace file (`wclient.py`, `wwindow.py`, `wprobe.py`, `wframe.py`, `wdaemon.py`). A figure "spawn to X" starts just before the driver's `Popen`.
- **Folders.** Every run made a folder under `_build/wp58_out/` (`common.make_base`, `mkdtemp`, no fallback) with its own runtime folder, data folder, `HOME`, `XDG_DATA_HOME`, `XDG_CONFIG_HOME`, `XDG_CACHE_HOME` and `XDG_RUNTIME_DIR`; Tureen was always given its runtime and data folders explicitly as well. Data folders were on the SD card. `_build/wp58_out` was removed at the end.

## Short answer

| | Median (min to max), n | What dominates |
| --- | --- | --- |
| **A command, no daemon** (spawn to the answer of `sessions/list`) | **0.756 s** (0.749 to 0.810), n=10, existing empty folder; **0.755 s** (0.750 to 0.770), n=10, large folder; **0.809 s** (0.799 to 0.856), n=10, a new folder (database created, every migration run) | Python imports: 0.27 s in the client, 0.36 s in the daemon. Opening the store: 16 ms (96 ms new). |
| **A command, daemon running** | **0.299 s** (0.291 to 0.305), n=10; 0.303 s (0.296 to 0.318) large | The client's imports, 0.27 s. Connect, `initialize` and the call: 4 to 7 ms. |
| **The window's start path to its context ready**, no daemon | **0.872 s** (0.862 to 0.888), n=10; 0.870 s large | GTK 0.18 s, `src.main` 0.20 s, then the daemon's start as above |
| The same, daemon running | **0.415 s** (0.407 to 0.424), n=10; 0.417 s large | GTK and `src.main`: 0.38 s |
| **Take-over** (an earlier version's idle daemon; a later window to context ready) | **0.952 s** (0.925 to 1.034), n=5 | as a cold start; the take-over call itself 3.9 ms |
| **The 3 s probe**, `tureen mcp` stand-in, no daemon | **answer first: 0.035 s** (0.033 to 0.036); **attach first: 0.756 s** (0.749 to 0.768), n=10 each | the client's and the daemon's imports |
| The same, daemon running | answer first 0.036 s; attach first **0.300 s** (0.297 to 0.308), n=10 | the client's imports |
| **Uncached bytecode** (the very first cold start, n=1) | **2.694 s** to the answer | client imports 1.45 s, daemon imports 0.81 s |
| **Idle daemon's memory** | **PSS 59.6 MB** (RSS 70.0 MB), n=3; 60.3 MB with 5 clients; 72.8 MB after reading a 500-turn session | |
| **Exit after the last client leaves** (grace 30 s) | **30.074 s** (30.073 to 30.095), n=5 | the grace, plus a stop of about 74 ms |
| **Stop on SIGTERM** | idle 0.116 s; a run working 0.151 s, n=5 each | |
| **Per call over the socket against in process** | `sessions/get` 1.8 ms against 0.07 ms; a whole 500-turn session (3.3 MB) 207 ms against 86 ms | encoding and the line over the socket |
| **A turn streamed at 50 tokens/s** | first piece 16 ms after the send (12 ms in process); 50.0 tokens/s delivered; last piece delivered 2.0 ms after the provider gave it (1.8 ms in process); CPU for a 60 s, 3,000-token turn 2.09 s (daemon 1.82 + client 0.27) against 1.11 s in process | |
| **Main window's first frame on the real display** (client path, daemon started by the window) | **1.306 s** (1.297 to 1.326), n=5 after one discarded first run of 7.5 s; the start-up window's first frame 0.630 s | |
| **The three layout tests on the real display** | **All three fail**, as on Broadway | On this compositor a window already shown does not change size on `set_default_size`; a plain `Adw.ApplicationWindow` shows the same. |

## Files in this folder

- `run.py`: the driver, one phase per call, run inside the sandbox: `flatpak build _flatpak python3 docs/new-features/experiments/wp58/run.py PHASE [REPS]`. Phases: `setup`, `cold`, `warm`, `window`, `calls`, `memory`, `grace`, `takeover`, `probe`, `session`, `clean`.
- `common.py`: folders, environment, the subreaper, `Watched` (a process held by its pidfd), memory and CPU readings.
- `wdaemon.py`: the daemon (see above). `scripted.py`: the scripted chat provider (a script in the prompt: `WP58 n=TOKENS rate=PER_SECOND think=TOKENS tools=0|1 per=N`).
- `wclient.py`: the smallest real client. `wwindow.py`: the window's start path, no window shown. `wprobe.py`: the `tureen mcp` stand-in, two designs. `wframe.py`: the application started on a real display to its main window's first frame. `wtests.py`: named tests, set up as `tests/run.py` sets them up. `wresize.py`: the resize probe. `wdisplay.py`: part 4's runner. `session.py`: one turn, over the socket or in process. `build_db.py`: the large data folder. `sandbox_entry.py`: what `flatpak build` adds, from the host. `report.py`: the tables below, from `raw/`.
- `raw/`: one JSON line per run (`cold.jsonl`, `warm.jsonl`, `window.jsonl`, `calls.jsonl`, `memory.jsonl`, `grace.jsonl`, `takeover.jsonl`, `probe.jsonl`, `session.jsonl`, `display.jsonl`, `sandbox_entry.jsonl`, `setup.jsonl` with the uncached run and the machine, `build_db.json`, `runs.jsonl` with each phase's leftover check, `clean.jsonl`), `importtime_*.txt` (`python3 -X importtime`), and `summary.md`, which `report.py` printed and from which the tables here are copied.

**Discarded or kept apart:** the uncached first run (`setup.jsonl`); each phase's first run on a new folder (warm-up, not in the tables); the first of six first-frame runs (7.5 s, below); one smoke run before the measurements and the first `setup` run, which built the database but failed to write its record (the folder for `raw/` did not exist yet) and was thrown away with `_build/wp58_out` before everything was run again from empty. No measured run failed: every client exited 0, every daemon exited by itself or on the SIGTERM the measurement sent (code 0, or 7 after a take-over), and no process was left after any phase (`raw/runs.jsonl`).

## The data

- **Empty**: a data folder an earlier start had made (the database at version 20, one default host, no sessions). **New**: a new folder for each run, so the first start creates the database and runs every migration.
- **Large** (`build_db.py`, after `tools/benchmark_workspace.py`'s fixture): 10,000 listed sessions (rows and title search only), 10,000 documents, 1,000 drafts, 50,000 vectors of 8 dimensions, and one chat session of 500 turns run through the engine with the scripted provider (prompts of 40 to 300 characters, replies of 40 to 500 tokens, every fourth turn thinking 100 tokens first; 145,560 tokens). **The database file is 29.3 MB.** The 500-turn session is **2,500 rows of `run_events`, 2.1 MB**: the log keeps one start event per message with its text joined, not one row per streamed piece, so streaming more finely does not make the log longer.

## (a) Cold: no daemon, a client starts one

`wclient.py`: imports `src.engine.client`, calls `attached(..., kind='command')`, which finds no socket, starts `wdaemon.py` through the real `attach.start`, polls, says `initialize`, then `sessions/list` with a limit of 1. Milliseconds: median (min to max; p95; n).

| Segment | new folder | existing, empty | large |
| --- | --- | --- | --- |
| client interpreter start | 22.9 (21.4 to 23.9; n=10) | 22.5 (21.8 to 23.7; n=10) | 22.5 (22.0 to 23.1; n=10) |
| client imports | 273.0 (266.9 to 289.5) | 271.9 (266.6 to 282.5) | 269.5 (265.9 to 285.1) |
| first connect fails, daemon spawned | 0.3 (0.3 to 0.3) | 0.3 (0.3 to 0.3) | 0.3 (0.3 to 0.3) |
| daemon interpreter start | 22.3 (21.4 to 22.9) | 22.2 (21.7 to 22.6) | 22.4 (22.1 to 23.4) |
| daemon imports (`src.daemon`, `src.runtime`) | 359.9 (349.1 to 377.8) | 358.6 (350.3 to 423.2) | 360.6 (350.3 to 377.3) |
| test scaffolding (not the product) | 11.8 (11.1 to 12.2) | 11.7 (11.0 to 12.4) | 11.9 (11.1 to 12.1) |
| locks, log, start records | 7.0 (6.7 to 7.3) | 6.8 (6.6 to 7.4) | 6.9 (6.7 to 7.5) |
| store open (`Runtime.start`) | **95.7** (85.5 to 101.7) | **15.8** (15.3 to 61.9) | **16.1** (15.7 to 16.5) |
| to listening | 2.0 (1.8 to 2.1) | 1.5 (1.3 to 1.5) | 2.8 (2.6 to 3.2) |
| listening to connected (the client polls every 50 ms) | 9.6 (1.2 to 45.3) | 36.8 (19.5 to 46.2) | 33.1 (14.5 to 44.1) |
| `initialize` | 2.2 (1.6 to 3.3) | 2.3 (1.7 to 2.5) | 2.3 (1.6 to 2.3) |
| first call (`sessions/list`, limit 1) | 3.0 (2.7 to 3.8) | 3.3 (2.6 to 3.7) | 6.9 (5.6 to 7.4) |
| **spawn to answer** | **808.6** (798.7 to 856.0; p95 856.0) | **756.3** (749.2 to 809.6; p95 809.6) | **755.1** (750.4 to 769.5; p95 769.5) |
| the same less the scaffolding, run by run | 796.9 (786.7 to 843.8) | 744.9 (737.5 to 797.2) | 743.2 (738.3 to 758.4) |
| spawn to the client's exit | 891.4 (880.6 to 944.6) | 839.8 (832.6 to 892.1) | 838.4 (832.7 to 861.4) |

- **Measured.** The uncached first run (n=1, existing folder made by it): 2.694 s to the answer; client imports 1,455 ms, daemon imports 808 ms, daemon scaffolding 134 ms, store open 141 ms.
- **Measured** (`raw/importtime_client_3.txt`, one run). Of the client's 270 ms of imports, `src.engine.calls` is 218 ms: `src.engine.own` → `src.knowledge` 100 ms (which brings `src.providers` and `gi.repository.Gio`), `src.engine.events` → `src.engine.schema` → `jsonschema` 91 ms (which brings `asyncio` and `attrs`). The daemon's `src.daemon` is 274 ms and `src.runtime` 85 ms more (`raw/importtime_daemon.txt`).
- **Measured.** "Listening to connected" is the client's polling: `attach.RETRY_SECONDS` is 50 ms, so it waits up to one period after the socket is ready (1.2 to 46.2 ms here).

## (b) Warm: the daemon running

The same client, the daemon started by an earlier run with a grace of 600 s, 1 s before the first of ten.

| Segment | existing, empty | large |
| --- | --- | --- |
| client interpreter start | 22.7 (21.9 to 24.1; n=10) | 22.9 (22.5 to 24.7; n=10) |
| client imports | 272.2 (265.5 to 278.4) | 272.5 (265.9 to 287.9) |
| connect | 1.0 (0.9 to 1.0) | 0.9 (0.9 to 1.0) |
| `initialize` | 1.0 (0.9 to 1.2) | 0.9 (0.9 to 1.0) |
| first call | 1.8 (1.8 to 2.0) | 5.3 (5.0 to 5.5) |
| **spawn to answer** | **298.8** (291.2 to 304.7; p95 304.7) | **302.7** (295.8 to 318.4; p95 318.4) |
| spawn to exit | 382.3 (373.1 to 387.9) | 385.7 (380.1 to 401.8) |

## (c) The window's start path

`wwindow.py`: as the launcher and `main.py` do, without making a window or initialising GTK: `gi`, `Gtk`, `Adw`, the build's resource registered, `src.main` imported; then what the start-up window's thread does: `window_context.attached` and `directory.ensure_loaded()`.

| Segment | no daemon, empty | no daemon, large | daemon running, empty | daemon running, large |
| --- | --- | --- | --- | --- |
| interpreter start | 22.9 (21.8 to 23.9; n=10) | 23.1 (22.1 to 23.5) | 23.0 (22.6 to 24.1) | 23.4 (22.7 to 24.5) |
| `gi`, `Gtk`, `Adw`, the resource | 178.6 (174.8 to 185.3) | 177.6 (174.8 to 183.6) | 176.5 (174.1 to 183.1) | 178.6 (174.3 to 182.5) |
| `import src.main` | 197.2 (192.3 to 205.1) | 195.9 (192.3 to 206.4) | 196.7 (192.6 to 201.5) | 198.2 (192.2 to 200.6) |
| to the daemon spawned | 10.3 (9.7 to 11.2) | 10.2 (9.7 to 11.6) | | |
| daemon: interpreter, imports, scaffolding | 22.2 + 352.5 + 11.5 | 22.2 + 357.6 + 11.5 | | |
| daemon: store open | 16.0 (15.1 to 16.4) | 16.0 (15.3 to 17.1) | | |
| listening to connected | 43.6 (35.8 to 46.5) | 36.0 (24.4 to 43.9) | | |
| imported to connected | 464.1 (463.5 to 464.8) | 463.9 (463.4 to 465.4) | 10.7 (10.4 to 12.2) | 10.9 (10.7 to 11.7) |
| connected to attached (`initialize`) | 3.7 (2.9 to 3.9) | 3.7 (2.8 to 4.2) | 1.7 (1.6 to 1.9) | 1.7 (1.6 to 1.8) |
| directory loaded (`hosts/list`, `collections/list`) | 5.5 (4.6 to 5.8) | 5.5 (4.7 to 6.2) | 4.6 (4.2 to 4.9) | 4.7 (4.4 to 5.1) |
| **spawn to context ready** | **872.2** (862.4 to 888.2) | **869.9** (862.3 to 888.6) | **415.2** (407.3 to 423.8) | **417.2** (406.6 to 423.5) |

- **Measured.** With a daemon running, 10.7 ms pass between `src.main` imported and connected: importing `window_context`'s own imports and the `Directory`, not the socket (connect is 1 ms in (b)).
- **Measured.** The window's process at context ready (GTK imported, no window): PSS 66.7 MB median (64.4 to 68.6, n=40), RSS 78.7 MB. The command client at its answer: PSS 38.1 MB (36.4 to 38.6, n=30).

## (d) Per call: over the socket against in process

The driver attached (kind `window`) to a daemon on the large folder; the same calls, then the same on an engine opened in the driver's own process (`Runtime(...).start()`, the daemon stopped first). The first call of each kind is left out. Milliseconds.

| Call | Answer bytes | Over the socket | In process |
| --- | --- | --- | --- |
| `sessions/list`, limit 1 | 366 | 5.0 (4.7 to 5.7; p95 5.5; n=200) | 2.6 (2.5 to 3.2; p95 2.7; n=200) |
| `sessions/get` of the 500-turn session | 252 | 1.8 (1.6 to 2.2; p95 1.9; n=100) | 0.07 (0.07 to 0.10; p95 0.08; n=100) |
| `sessions/read`, its last 30 runs | 192,650 | 14.5 (13.0 to 15.8; p95 15.3; n=50) | 4.4 (3.8 to 6.0; p95 4.9; n=50) |
| `sessions/read`, all 500 runs | 3,263,972 | **207.5** (202.0 to 242.9; p95 231.3; n=20) | **85.7** (77.0 to 129.3; p95 128.1; n=20) |
| a new connection (`connect` + `initialize`), then all 500 runs | | 213.0 (206.7 to 251.2; p95 249.8; n=20) | |

**Reading.** The round trip of a small call costs about 1.7 ms here, against D16's toy below 1 ms; a whole session costs about 2.4 times the in-process read, 1.7 ms per 30 runs at the small end and about 120 ms more for 3.3 MB at the large.

## (e) The daemon's memory

The driver attached; `smaps_rollup` and `status` of the daemon at each state, three runs per folder. KiB, median of n=3 (min to max).

| State | existing, empty: PSS (RSS) | large: PSS (RSS) | threads |
| --- | --- | --- | --- |
| started, 1 client | 59,648 (69,980); 59,272 to 59,688 | 59,860 (70,188); 59,720 to 60,110 | 16 |
| 5 clients | 60,076 (70,408) | 60,296 (70,624) | 36 |
| back to 1 client | 59,896 (70,324) | 60,116 (70,540) | 16 |
| after a session (a 3,000-token turn, five short, one with a tool call) | 60,488 (70,916) | 60,808 (71,232) | 16 |
| after reading the 500-turn session whole | | 72,816 (83,240); 72,652 to 73,038 | 16 |
| no client, in its grace | 60,412 (70,840) | 69,720 (80,144) | 11 |

- **Measured.** Each connection adds 4 threads and about 0.1 MB. A 3.3 MB read raises the daemon by 12 MB, and 9.6 MB of it is still held with no client attached (CPython keeps freed memory). The figures include the test scaffolding (`unittest.mock` and the patched providers) and `MemoryKeys` in place of the keyring's client.

## (f) Exit: the grace, and a stop

| Case | Median (min to max), n | Exit codes |
| --- | --- | --- |
| Grace 30 s (`daemon.GRACE_SECONDS`), the client exits | **30.074 s** (30.073 to 30.095), n=5 | 0 ×5 |
| Grace 0.5 s (every cold run of (a)), the client exits | 0.542 s (0.533 to 0.597), n=30 | 0 |
| SIGTERM (through its pidfd), idle, one client attached | 0.116 s (0.115 to 0.129), n=5 | 0 ×5 |
| SIGTERM, a 3,000-token turn working at 50 tokens/s (3 s in) | 0.151 s (0.148 to 0.154), n=5 | 0 ×5 |
| The last client leaves 1 s into a 250-token turn at 50 tokens/s (grace 30 s) | exits 4.153 s after it left (4.147 to 4.156), **0.168 s after the run's last piece** (0.162 to 0.170), n=3 | 0 ×3 |

## (g) Take-over

An idle daemon at version `0.0-test` (started by a client with a grace of 600 s, 1 s before); then `wwindow.py` at `0.1-test`, its daemon command saying `--version 0.1-test`. `engine_of` attaches, finds the earlier version, calls `daemon/exit`, waits for the close, attaches again (a new daemon starts) and loads the directory. n=5, ms.

| Segment | Median (min to max) |
| --- | --- |
| spawn to `src.main` imported | 401.8 (392.6 to 421.8) |
| connect and `initialize` to the old daemon | 11.0 (10.3 to 11.8) |
| `take_over` (`daemon/exit` until the connection closed) | **3.9** (3.6 to 4.1) |
| from then to the new daemon spawned | 50.8 (50.8 to 101.2) |
| the new daemon, exec to listening | 413.9 (400.1 to 427.9) |
| **spawn to context ready** | **951.9** (924.5 to 1,033.9) |

The old daemon exited 601 ms after the window was spawned (583.6 to 632.1), code 7 every time; the window was told `{exiting: true, version: 0.0-test, working: 0}` and said "Tureen was updated: closing the background service of version 0.0-test…". **Not measured:** a take-over with a run working (WP-57's tests cover its behaviour, not its time).

## The 3 s probe (E11)

`wprobe.py`, started by the driver as an MCP host starts a stdio server (pipes on stdin and stdout), the `server/discover` line written at once; the clock runs from spawn to the first byte readable on its stdout. Two designs:

- **answer first**: the stand-in reads the line with `json` and `sys` alone imported and answers it with a fixed answer, then imports the client and attaches (starting the daemon), as a bridge would go on to do.
- **attach first**: the stand-in imports the client and attaches (the real `attach`, starting `wdaemon.py` when none answers), then reads the line and answers with what the daemon answered to a round trip (`sessions/list`, limit 1), standing in for the daemon answering the probe, as MC8 decided ("even the first message is answered by the daemon").

| Case | answer first, ms | attach first, ms |
| --- | --- | --- |
| no daemon, existing empty folder | 34.6 (33.4 to 35.7; n=10) | **755.9** (749.4 to 768.2; p95 768.2; n=10) |
| no daemon, large folder | 34.8 (33.7 to 35.7; n=10) | **760.6** (752.6 to 772.0; p95 772.0; n=10) |
| daemon running | 36.1 (35.1 to 37.0; n=10) | 300.1 (296.8 to 308.1; n=10) |

**What the sandbox adds, from the host** (`sandbox_entry.py`, n=10 each): `flatpak build _flatpak true` took 114.5 ms (114.4 to 114.7), `… python3 -c pass` the same 114.5 ms, `… python3 -c "import json, sys"` 164.6 ms (114.4 to 164.6), against `python3 -c pass` inside the sandbox 27.1 ms (26.3 to 28.7) and on the host 32.1 ms. The figures come in steps of 50 ms, so the exit is seen in 50 ms steps and the entry costs at most about 115 ms. `flatpak build` is not `flatpak run`; D4 measured `flatpak run` at 115 to 145 ms on this machine.

**Margins on this machine, bytecode cached, page cache warm**, adding the 115 ms of entry (two measured figures added, not measured together):

| | Spawn to first byte | Margin to 3.0 s (Claude Code) | Margin to 10 s (goose) |
| --- | --- | --- | --- |
| attach first, no daemon | about 0.87 s (0.756 + 0.115) | about 2.1 s | about 9.1 s |
| attach first, daemon running | about 0.42 s | about 2.6 s | about 9.6 s |
| answer first, either | about 0.15 s | about 2.85 s | about 9.85 s |
| **attach first, no daemon, bytecode not cached** | 2.69 s + 0.115 s = **about 2.8 s** (n=1) | **about 0.2 s** | about 7.2 s |

**What dominates** the attach-first design is Python's imports: the bridge's 0.27 s (`src.engine.client`) and the daemon's 0.36 s; opening the store, the socket and the answer together are under 60 ms. Not measured: a cold page cache (D4 found about 0.9 s more for a cold read of the files on this card); with that and uncached bytecode together the first start after an install or an update would very likely miss 3 s, but that is an inference from two measurements, not a measurement.

## A session over the real socket

`session.py`: the driver attached to a daemon (a new data folder, grace 600 s) and ran chat turns through the real `chat` kind, the provider scripted inside the daemon; then the same turns on an engine in its own process with the same provider patched there. A turn is `send`, then `events/subscribe` from its start until the subscription closes; with a tool call, the driver answers the call (`tool_results_params`) when the stretch ends asking for it. Each turn in a session of its own. "First piece": the first reasoning or text piece delivered after the send. "Last piece to delivery": the provider's last piece (its mark, in its own process) to the client's receipt of the last text piece. CPU: utime + stime from `/proc/<pid>/stat`, daemon and driver; in process, the one process. The chat gathers pieces for 50 ms (`chat_run.BATCH_SECONDS`), so a turn at 50 tokens/s is one event every 50 ms (1,203 events for 3,000 tokens).

| Case | Mode, n | First piece after send, ms | Delivered tok/s | Produced tok/s | Last piece to delivery, ms | Closed, s | CPU daemon, s | CPU client, s |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| short (50 tokens), as fast as possible | socket, 5 | 18.1 (15.9 to 22.3) | | | 1.4 (1.4 to 2.1) | 0.022 (0.020 to 0.027) | 0.03 | 0.00 |
| | in process, 5 | 12.3 (11.6 to 18.8) | | | 1.1 (1.0 to 1.4) | 0.016 (0.015 to 0.024) | | 0.02 |
| short, 50 tokens/s | socket, 5 | 14.6 (14.1 to 15.4) | 50.0 | 51.0 | 2.0 (2.0 to 2.1) | 0.999 | 0.05 | 0.00 |
| | in process, 5 | 10.9 (10.5 to 11.3) | 50.0 | 51.0 | 1.6 (1.5 to 1.7) | 0.995 | | 0.03 |
| long (3,000 tokens), as fast as possible | socket, 5 | 20.3 (14.6 to 122.5) | | | 1.7 (1.7 to 1.8) | 0.043 (0.043 to 0.146) | 0.06 | 0.00 |
| | in process, 5 | 11.3 (10.8 to 104.0) | | | 1.2 (1.2 to 1.3) | 0.040 (0.038 to 0.132) | | 0.04 |
| long, 50 tokens/s | socket, 3 | 16.0 (14.9 to 16.4) | 50.0 | 50.0 | 2.0 (1.8 to 2.0) | 60.002 | **1.82** | **0.27** |
| | in process, 3 | 12.1 (11.2 to 13.8) | 50.0 | 50.0 | 1.8 (1.7 to 1.8) | 59.997 | | **1.11** (1.03 to 1.58) |
| 200 thinking then 300 text, 50 tokens/s | socket, 3 | 16.2 (15.2 to 16.4) | 50.0 | 50.1 | 1.8 (1.6 to 2.0) | 9.999 | 0.30 | 0.04 |
| | in process, 3 | 11.7 (11.6 to 12.5) | 50.0 | 50.1 | 1.5 (1.4 to 1.6) | 9.995 | | 0.19 |
| tool call (200 thinking, a call, answered, 300 text), as fast as possible | socket, 5 | 19.3 (17.9 to 20.0) | | | 1.4 (1.3 to 1.5) | 0.054 (0.053 to 0.056) | 0.06 | 0.00 |
| | in process, 5 | 13.8 (12.8 to 17.1) | | | 1.1 (1.0 to 1.2) | 0.042 (0.041 to 0.044) | | 0.04 |
| tool call, 50 tokens/s | socket, 3 | 18.4 (17.5 to 18.5) | 50.0 | 50.2 | 1.8 (1.8 to 1.9) | 10.008 (10.007 to 10.127) | 0.32 | 0.03 |
| | in process, 3 | 14.1 (13.2 to 14.5) | 50.0 | 50.2 | 1.4 (1.3 to 1.4) | 10.000 (9.999 to 10.131) | | 0.21 |

- Delivered and produced rates are left empty for "as fast as possible": the provider's whole turn falls in one or two of the chat's 50 ms gatherings, so a rate between the first and last piece means nothing. "Produced" at 50 tokens/s reads 51.0 for 50 tokens because it divides 50 tokens by 49 intervals. The CPU of a socket client is at the 10 ms resolution of `/proc/<pid>/stat`; 0.00 means below it. The two 100+ ms first pieces (one rep in each mode of the long fast turn) are in the raw data; not explained.
- **Measured.** After the tool's result was sent, the first text piece came 14 ms later over the socket (13.6 to 14.3 ms, n=3) and 11.5 ms in process (11.3 to 14.6 ms, n=3); the call was asked 4.0 s into the turn (the 200 thinking tokens).
- **Joining a run in progress** (a second connection subscribing from the start, 30 s into the 60 s turn at 50 tokens/s, n=3): its first item came 4.0 ms after it joined (3.6 to 4.1; in process 1.2 ms, 1.1 to 1.4) and held the text so far; it received all 3,000 tokens, and its last piece came 0.1 ms after the first reader's.
- **Replay of a finished 3,000-token turn** on a new connection (n=8): 3.5 ms (3.3 to 4.4) for the subscription to close, after 1.4 ms (1.3 to 1.8) to connect and `initialize`; in process 0.9 ms (0.8 to 1.0). Five events: the log holds the text joined.
- **Reading.** The socket and the log add 4 to 6 ms to the first piece, a fraction of a millisecond to each piece after, nothing to throughput, and about double the CPU of a streamed turn (2.09 s against 1.11 s for 60 s: 3.5% of one core against 1.9%).

## Drawing on the real display (part 4)

**The real display was reachable and was used.** The desktop session is GNOME on Wayland (`WAYLAND_DISPLAY=wayland-0`, socket present at `/run/user/1000/wayland-0`); `flatpak build` gives its sandbox that socket and `/dev/dri` (from the build folder's metadata: `sockets=wayland`, `devices=dri`). Every process of this part (`wdisplay.py`) ran under `dbus-run-session` (a private bus), with `WAYLAND_DISPLAY=/run/user/1000/wayland-0` (an absolute path), `GDK_BACKEND=wayland`, `DISPLAY` unset, and `HOME`, the four XDG folders, `XDG_RUNTIME_DIR` and `TMPDIR` all in a folder of `_build/wp58_out`. Settings in memory. GTK chose `GdkWaylandDisplay` and the `VulkanRenderer` (after RADV refused the Pi's GPU and the V3D driver took it).

**How the real `$XDG_RUNTIME_DIR/tureen` was kept out:** `XDG_RUNTIME_DIR` was a temporary folder in every process, so `attach.runtime_folder()` could not name the real one (and inside `flatpak build` it would have been `…/app/io.github.jackrabbithanna.Gnollama` in the sandbox's own `/run/user/1000`, a tmpfs of the sandbox); `wframe.py` gave `TureenApplication` its runtime folder explicitly as well; the layout tests and the two tools open the engine in process and make no daemon. Afterwards, on the host: `/run/user/1000/tureen` does not exist, and `ls -la --full-time /run/user/1000/ /run/user/1000/app/` was the same before and after but for `.flatpak` (Flatpak's own instance folders); `find` found no file newer than the start of this work in `~/.var/app/io.github.jackrabbithanna.Tureen`, `~/.config/tureen` or `~/.config/tureen-test`, and `~/.local/share/tureen` does not exist.

Windows appeared on the desktop: three for the tests (16 s), one for the rendering benchmark (44 s), the layout review's (58 s), six starts of the application (1.7 to 8 s each), and the resize probe (11 s). Every one closed by itself within its deadline; nothing was ended from outside.

### The three layout tests

| Test | On Wayland |
| --- | --- |
| `test_model_conversation…test_layout_resizes_and_long_settings_stay_scrollable` | **fails**, at `resize(1050)`: the window's width never reaches 1,030 to 1,050 |
| `test_response_layout…test_chat_code_and_api_details_use_available_width_and_resize` | **fails**, at `resize(1100)`, the same way |
| `test_response_layout…test_comparison_responses_fill_equal_columns_and_resize` | **fails** earlier, at line 118: the comparison never reaches its wide layout with both bubbles above 300 px |

Ran 3 tests in 16.0 s, 3 failures (`raw/display.jsonl`, with the tracebacks). **Why**, measured with `wresize.py`, a plain `Adw.ApplicationWindow` and no Tureen: shown at 1000 by 800, then `set_default_size(W, 900)` and `present()` as the tests' `resize` does, for 1050, 1100 and 1250, read after 3 s each: **1000 by 800 every time**, not maximized. On this compositor a window already shown does not take a new default size, so `resize` waits for a width that never comes. The tests depend on an X server with no window manager (CI's xvfb), where it does. The third test's wait is for a width the 1000 px window may not have; that it is the same cause is my reading, not shown. **None of the three is shown to be a fault in Tureen; none is proven on a real compositor either.** (The probe saw no monitors in `Gdk.Display.get_monitors()` at that point; not looked into.)

### `tools/benchmark_rendering.py` (once, exit 0)

ms per flush, median (max), 30 flushes of 24 characters:

| Fixture | blocks | update | layout |
| --- | --- | --- | --- |
| mixed 5 kB | 18 | 3.05 (10.11) | 1.01 (4.13) |
| mixed 20 kB | 75 | 2.87 (8.01) | 0.90 (4.06) |
| mixed 50 kB | 185 | 0.69 (8.49) | 0.21 (1.73) |
| prose 5 kB | 3 | 6.95 (9.63) | 19.64 (22.89) |
| prose 20 kB | 9 | 6.66 (7.87) | 16.97 (20.03) |
| prose 50 kB | 23 | 4.07 (5.91) | 7.77 (11.16) |

One run each; no Broadway figures of the same tree were taken here to compare against.

### `tools/review_layout.py` (once, **exit 1**)

It failed after 58 s with `AssertionError: Layout did not settle` at `tools/review_layout.py:200`, waiting for the 500-turn chat it had just opened on the timeline to be loaded (`not tab.loading and tab.timeline.complete and context.services.idle`, 30 s). It wrote no capture and no report. It also said "The settings schema io.github.jackrabbithanna.Tureen is not installed; the window opens at its defaults" (the tool does not set `GSETTINGS_SCHEMA_DIR`; CI's run is the same). **Not diagnosed.** Whether the timeline does not complete on Wayland (a fault), or completes later than 30 s here, is not known; it is the one result of this package that may be a product fault, and it is reported, not looked into.

### The main window's first frame, client path

`wframe.py`: `TureenApplication` with its runtime and data folders and `wdaemon.py` as its daemon command, non-unique, an application id of its own; no daemon running, so its start starts one. From spawn to the first `after-paint` of the main window's frame clock; then it asks to quit (the window closes, the daemon goes after its 0.5 s grace). A data folder made by the first run and used by the rest.

| | Median (min to max), n=5 (runs 1 to 5) |
| --- | --- |
| `src.main` imported (GTK, Adw, resource included) | 0.382 s (0.375 to 0.397) |
| start-up window mapped | 0.573 s (0.568 to 0.590) |
| **start-up window's first frame** | **0.630 s** (0.628 to 0.657) |
| daemon listening | 0.926 s (0.916 to 0.949) |
| main window mapped | 1.233 s (1.224 to 1.250) |
| **main window's first frame** (1000 by 800, Vulkan) | **1.306 s** (1.297 to 1.326) |

**Discarded, and said:** run 0 (a new data folder, and the first Vulkan use of the run) took 7.517 s to the main window's first frame; its start-up window's first frame came at 2.292 s, and its daemon took 5.888 s to open the store (the database created and migrated; the same step took 96 ms in (a)). Why it took that long was not found; the machine was otherwise doing what this run was doing.

## What it means

All of this section is reading.

- **D5, answered on this machine.** A command finds its answer in **0.30 s with a daemon running and 0.76 s without**; a window's context is ready in **0.42 s and 0.87 s**; the main window draws its first frame **1.3 s** after it starts. The size of the database does not matter at these sizes (29 MB, 10,000 sessions): opening the store is 16 ms. **The time is Python's imports**, in the client (0.27 s) and in the daemon (0.36 s); the socket, `initialize` and a call are a few milliseconds. D16's floor of 25 ms for a client that imports little stands: the real client imports 270 ms it does not need for a call.
- **The plan's assumption that a command "opens no database and loads no providers"** holds for what it does, but not for what it imports: `src.engine.client` brings `src.knowledge`, `src.providers`, `gi.repository.Gio` and `jsonschema` (with `asyncio`). Trimming the client's imports is the one large saving on every path (worth up to about 0.25 s of 0.30 s warm).
- **C42's grace of about 30 seconds.** As built it holds: the daemon exits 30.07 s after its last client. The measurement supports it rather than another value: a new daemon costs about 0.46 s of the next command's time (0.76 s against 0.30 s) and the next window's (0.87 s against 0.42 s), while an idle daemon holds about 60 MB of PSS (70 MB if it has just read a long session). Nothing here argues for a longer grace; a shorter one would save 60 MB for less than 30 s at the price of half a second at the next start. The development side effect is WP-57's: a rebuilt Tureen of the same version attaches to the last build's daemon for those 30 s.
- **E11's 3 s.** With the decided design (MC8: the bridge relays, so the daemon answers the first line), the first answer comes about 0.87 s after spawn with no daemon (sandbox entry included), a margin of about 2.1 s to Claude Code's 3.0 s and 9.1 s to goose's 10 s. **The margin is thin only when the bytecode is not cached**: the first cold start compiled every module and answered at 2.69 s (n=1), about 2.8 s with the sandbox's entry, 0.2 s inside the limit, before any cold read of the disk. If the Flatpak does not ship compiled bytecode the first `tureen mcp` after an install or update is likely to miss 3 s (with no harm but a week of the older form, E11). Answering the probe before attaching (35 ms) would remove the question, but it is not what MC8 decided.
- **The socket's cost for a session is small:** 4 to 6 ms on the first piece, under 1 ms per piece, the provider's rate delivered in full, a join or a replay in a few milliseconds. Its CPU is about double the in-process engine's for a streamed turn (3.5% of a core at 50 tokens/s). Reading a whole long session over the socket costs about 2.4 times reading it in process (207 against 86 ms for 500 turns); the first page a window draws (30 runs) costs 14.5 ms.
- **Nothing measured contradicts `process-model.md`'s decisions.** Two of its figures are now superseded by measured ones: "importing the runtime takes 0.5 s in the Flatpak" (D4) is 0.36 s here for the daemon's imports with bytecode cached, and the start-up time it lists as missing is above.
- **Stopping is quick:** 0.12 s idle, 0.15 s with a run working, 0.17 s after the last run finishes with nobody attached; far inside the 30 s watchdog.

## What was not measured, and why

- **A cold page cache.** Dropping caches needs root; not done. Every figure is with files cached. D4's 0.9 s more for a cold read of the same kind of files is the only figure there is.
- **The installed app**: `flatpak run`, the installed launcher, bytecode as the Flatpak ships it (or does not). Nothing was installed; `flatpak build` from the source was used, and its entry was timed from the host as an analogue (115 ms).
- **The keyring's cost at the daemon's start** (the real `CredentialStore`): forbidden to read the keyring; `MemoryKeys` was used.
- **A take-over with a run working**, and a take-over between two real releases or across a Flatpak update (D12): there is no earlier release with a daemon, and installing is out of bounds.
- **D6, D7, D11, D12.** None of them is closed by this package: D6 needs the keyring with no desktop session (forbidden here); D7 needs models (forbidden); D11 needs real SSH, cron and lingering sessions; D12 needs an installed Flatpak of the app with a daemon, `flatpak kill`, an update and a logout. Nothing measured here bears on them. From reading the code, not measured: the daemon refuses to start with no `XDG_RUNTIME_DIR` (`NO_RUNTIME_FOLDER`, exit 3), which D11's cron case meets.
- **The layout tests' resize on a real compositor**: they cannot pass on this one as written (above).
- **Another machine, x86, Fedora.**

## How to rerun

From the repository root, on a clean tree, with `_build` configured:

```sh
for phase in setup cold warm window calls memory grace takeover probe session; do
  flatpak build _flatpak python3 docs/new-features/experiments/wp58/run.py $phase 10   # grace, takeover: 5; memory: 3; session: 5
done
python3 docs/new-features/experiments/wp58/sandbox_entry.py 10                   # on the host
flatpak build _flatpak python3 docs/new-features/experiments/wp58/wdisplay.py /run/user/$(id -u)/wayland-0   # opens windows
flatpak build _flatpak python3 docs/new-features/experiments/wp58/wdisplay.py /run/user/$(id -u)/wayland-0 resize
flatpak build _flatpak python3 docs/new-features/experiments/wp58/run.py clean
python3 docs/new-features/experiments/wp58/report.py > docs/new-features/experiments/wp58/raw/summary.md
```

`setup` empties nothing: remove `_build/wp58_out` and `raw/` first for a run from empty (the uncached first run is only uncached then). Each phase prints `PROCESSES LEFT` and exits 1 if any process naming `_build/wp58_out` is still running; none was. A process started detached inside `flatpak build` outlives that command (checked before this work: a `setsid sleep` did), so every daemon here was this driver's child (the driver is a subreaper), waited for by its process id, with an alarm of its own.
