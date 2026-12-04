# WP-130: `tureen mcp`'s first answer, with and without bytecode

Run on 2026-12-04, on one machine, by a subagent (the builder of WP-130), against the working tree of branch `agentic-architecture-step-5-mcp-server` with WP-130's changes (not committed). **Every figure rests on this one machine, a warm page cache and a test daemon. These are not CI numbers.** No model, provider or outside service was called, no keyring was read, and the user's Tureen data and runtime folder were not touched.

The method is [WP-92's](../wp92/results.md#the-machine-and-how-it-ran), which is [WP-58's](../wp58/results.md#the-machine-and-how-it-ran): whole processes, the first run of each series kept apart, medians with the range.

## Short answer

Spawn of `tureen mcp` to the first whole line on its standard output, an `initialize` request written to its standard input at once. That line is the daemon's fixed refusal (`-32601`, "Tureen’s MCP server is not available yet"), so the figure is the path a client waits for before its first answer: the bridge's start, its attach (starting the daemon when none runs), the opening exchange, and one line each way. Milliseconds, median (min to max), n=10 after one run kept apart.

| Where | Bytecode | No daemon (the bridge starts it) | Daemon running | First run after install, no daemon | First run after install, daemon running |
| --- | --- | --- | --- | --- | --- |
| Native (host Python 3.14.4) | with | **587.8** (585.5 to 589.4) | **83.1** (80.3 to 86.6) | 687.0 | 85.3 |
| Native | without | 1,091.4 (1,087.5 to 1,093.2) | 134.8 (130.8 to 138.1) | 1,188.7 | 137.3 |
| Sandbox (`flatpak build _flatpak`, Python 3.14.9) | with | **728.2** (725.2 to 782.8) | **118.7** (117.1 to 139.7) | 975.5 | 131.6 |
| Sandbox | without | 1,423.3 (1,394.2 to 1,494.6) | 189.7 (185.0 to 201.1) | 1,498.9 | 191.0 |

- **The slowest case with bytecode is 0.98 s** (sandbox, the first run after install, no daemon, a new data folder whose database that run created). The stop line was 2.5 s. Adding WP-58's measured entry into the sandbox (about 0.115 s, a separate measurement, not taken here) gives about 1.09 s, against Claude Code's 3 s probe.
- **Bytecode halves the cold start:** 0.59 s against 1.09 s natively, 0.73 s against 1.42 s in the sandbox. With a daemon running it saves about 50 to 70 ms.
- Every run's answer was the fixed refusal with id 1, every bridge exited 0 once its input closed, nothing was said on standard error, and no process was left after any series (`raw/*.json`, `left`).

## The machine and how it ran

- **Raspberry Pi 5**, 4 cores, 16 GB, SD card, Ubuntu 26.04.1, kernel 7.0.0-1024-raspi, aarch64, as WP-58 and WP-92 (model read there; `platform.uname()` in `raw/`).
- **Sandbox:** the driver ran inside `flatpak build _flatpak` (GNOME SDK, Python 3.14.9). The build folder's `FLATPAK_ID` is still the old app id; the runtime folder was named after it, as `attach.runtime_folder` names it.
- **Native:** the driver ran on the host under a venv in the session's scratchpad made with `--system-site-packages` from the host's Python 3.14.4, with only what the host lacks added, at the versions of `requirements.lock`, from wheels already on disk in `.flatpak-builder/downloads/` (no download): `sqlite_vec` 0.1.9, `pypdf` 6.18.0, `trafilatura` 2.2.0, `markdownify` 1.2.3 (with their dependencies from the same folder), and `jsonschema` 4.26.0, `referencing` 0.37.0, `attrs` 26.1.0, `jsonschema-specifications` 2025.9.1, `rpds-py` 2026.6.3, because the host's jsonschema (4.19.2) is older than `src/meson.build` requires. Nothing was installed into the host's Python. A native build folder was configured with that venv's Python first on `PATH` (`meson setup _build/wp130/nb --prefix=/usr/local`), so Meson found it as `py3` and the install script compiled with it. **The daemon ran natively**; no shared-runtime fallback was needed.
- **The trees.** Each mode ran `meson install --destdir` into `_build/wp130/<mode>/dest` (sandbox: `_build`, prefix `/app`; native: `_build/wp130/nb`, prefix `/usr/local`), which ran the new install script: 208 `.pyc` for 208 `.py` in each, every one in checked-hash mode (flags 3). **With bytecode** is a copy of that package folder as installed. **Without** is the same copy with every `__pycache__` removed and `PYTHONDONTWRITEBYTECODE=1` for every process. Each of the four series (tree × case) of each mode had its own fresh copy, so its first run was that copy's first ever: "first run after install".
- **The launcher is the real one:** `src/tureen.in` with its `@…@` filled in for the copy (`@pkgdatadir@` the copy, `@PYTHON@` the driver's Python), as `tests/test_cli.py`'s `Launcher` and WP-92 build it. Its `@bindir@` holds a `tureen` that starts the test daemon.
- **The daemon is `tests/daemon_child.py --app`**, as the tests start it (the application's kinds, `OllamaProvider` patched, keys in memory), importing the copy's package: its root's `src` is a link to the copy's `tureen`, and `tests` a copy of the repository's, so the daemon's product modules have the copy's bytecode or none. The test scaffolding (`tests/*.py`) is compiled on the first run of a "with" series and every run of a "without" series; WP-58 put the scaffolding at about 12 ms of a daemon's start.
  - **No daemon:** the bridge started it through the launcher's `@bindir@/tureen` (the real `attach` start-on-demand), grace 0.5 s. Before each run the driver waited until no process naming the series' folder was left. The first run of each "no daemon" series created the database (every migration).
  - **Daemon running:** the driver started it, grace 600 s, 1 s after its socket appeared, and ended it by its PID at the end (exit 0 each time); one daemon served each whole series (`one_daemon`).
- **Folders:** `HOME`, `XDG_DATA_HOME`, `XDG_CONFIG_HOME`, `XDG_CACHE_HOME`, `XDG_STATE_HOME`, `XDG_RUNTIME_DIR` and `TMPDIR` under `_build/wp130/<two letters>`, made for each series and removed after it. `_build/wp130` was removed at the end. (The first sandbox attempt used longer folder names; the socket's path came to 108 bytes, one over a Unix socket's limit, and the bridge waited out its deadline. That found a fault: the bridge did not check the path as `Connection` does. It now refuses such a path at once, a test holds it, and the run was made again with short names.)
- **Times:** `time.monotonic()` just before `Popen`; the `initialize` line written and flushed at once; the first whole line read from the pipe with `select`; then standard input closed and the exit seen on the process's pidfd. The exit column in `raw/` (spawn to exit) is about 30 ms after the first line in every case.
- **The source tree.** `src/` held the same 207 `.pyc` (ignored by git, from earlier runs) before and after each install, none newer: the install writes bytecode into the destination only.

## What it shows

All reading.

- **A daemon running, the bridge answers in 83 ms natively and 119 ms in the sandbox.** That is the bridge's interpreter and imports (it loads no `gi`, no `engine.client`), a connect, the opening line and its answer, and one line each way. Against WP-92's `complete tools` (150 ms, the lightest command), the bridge does about the same work with about the same set of Tureen's modules (21 each).
- **No daemon, 0.59 s natively and 0.73 s in the sandbox.** Nearly all of it is the daemon's start (its imports, the store, the 50 ms polling for its socket), as WP-58's "attach first" found (0.756 s, a heavier client than this bridge).
- **Without bytecode a cold start nearly doubles,** since both processes compile everything they import, the daemon's much larger set included. That is the case the shipped bytecode removes: before this package an installed Tureen ran "without" until the user's own runs had written `__pycache__`, which a native install's folder (not the user's) and the Flatpak's read-only `/app` never allow.
- **The first run after install costs about 0.1 s more** natively and 0.25 s more in the sandbox when it starts the daemon. Part is the new data folder (database created), part the scaffolding's first compile; neither is separated here.
- **Margins** to Claude Code's 3 s, the sandbox's entry added (about 0.115 s, WP-58): about 2.15 s for a cold start with bytecode, about 1.9 s for the first one after install. Without bytecode it was about 1.4 s; with a cold page cache on top (D4: about 0.9 s more in the Flatpak) the old way would have come close, which is what shipping bytecode was for.

## What was not measured, and why

- **A cold page cache.** Dropping the caches needs `sudo`; it was not tried. Every figure is with the files already read (the copies had just been written).
- **`flatpak run` and an installed Flatpak.** Nothing was installed into Flatpak; `flatpak build` from the build folder was used, and its entry is not in the figures. WP-58 timed that entry at about 115 ms; D4 timed `flatpak run` at 115 to 145 ms. Whether ostree's checkout (every file's time 0) keeps checked-hash bytecode valid was not tested here; it is the reason for the checked-hash mode, which does not read the time.
- **The real `tureen daemon`.** The daemon was `daemon_child.py --app` (keys in memory, providers patched): the keyring's cost at a start is not in the figures, and the scaffolding is.
- **Any MCP message beyond the first line.** The daemon only refuses in this package.
- **A large data folder, memory, another machine.**

## Files in this folder

- `run.py`: the driver: `flatpak build _flatpak python3 -B docs/new-features/experiments/wp130/run.py sandbox`, and on the host, with the venv's Python first on `PATH`, `python -B docs/new-features/experiments/wp130/run.py native` (it expects the native build folder `_build/wp130/nb` configured and compiled); `run.py report` prints the rows from `_build/wp130/raw-*.json`.
- `raw/raw-native.json`, `raw/raw-sandbox.json`: every run's time and exit, each series' first run, the installed `.pyc` count and flags, the source tree's `.pyc` before and after, the machine and Python.
