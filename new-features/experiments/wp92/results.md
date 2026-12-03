# WP-92: how long a command takes, and what it imports

Run on 2026-12-02, on one machine, by a subagent, against the tree at `b7a3850` (branch `agentic-architecture-step-3-cli`, clean): step 3 as built, WP-80 to WP-91. **Every figure below rests on this one machine, a warm page cache and a test daemon. These are not CI numbers.** No model, provider or outside service was called, no keyring was read, and the user's Tureen data and runtime folder were not touched.

The method is [WP-58's](../wp58/results.md#the-machine-and-how-it-ran): whole processes timed from inside the Flatpak build sandbox, bytecode cached, the first run of each series thrown away, medians with the range.

## The machine and how it ran

- **Raspberry Pi 5 Model B Rev 1.1**, 4 cores, 16 GB of memory, the same SD card as WP-58. Ubuntu 26.04.1, kernel 7.0.0-1024-raspi, aarch64. Flatpak 1.16.6. Inside the sandbox `uname -m` is `aarch64` and the board's model is not visible (`/proc/device-tree` is not in the sandbox); the model above was read on the host.
- **Everything ran inside `flatpak build _flatpak`**: the GNOME SDK's Python 3.14.9, from the repository's source (`src/`, not an installed copy). The build folder's metadata still has the old app id, so `FLATPAK_ID` inside is `io.github.jackrabbithanna.Gnollama`; the runtime folder was named after it, as `attach.runtime_folder` names it, and made by the driver as Flatpak makes `$XDG_RUNTIME_DIR/app/<id>` for an app.
- **The launcher is the real one:** `src/tureen.in` with its `@…@` filled in, as `tests/test_cli.py`'s `Launcher` builds it, run as `python3 <launcher> ARGS`. Its `@bindir@` holds a `tureen` that starts the test daemon, as `LauncherTakeOverTests` does, so that a command with no daemon running starts one through the real `attach`.
- **The daemon is `tests/daemon_child.py --app --kit`**, as the tests start it: the application's kinds, `OllamaProvider` patched, keys in memory (`host_kit.MemoryKeys`), the test tools (`kit_read` and the rest) registered beside Tureen's own, and an alarm (`--life`). Its scaffolding (`unittest.mock`, the patches) costs about 12 ms of a daemon's start ([WP-58](../wp58/results.md#a-cold-no-daemon-a-client-starts-one)); it is not subtracted below.
  - **With none running,** the command started it through the launcher's `@bindir@/tureen`, with a grace of 0.5 s. Before each run the driver waited until no process naming the run's folder was left.
  - **With one running,** the driver started it itself, with a grace of 600 s, 1 s before the first run, and ended it by its process id at the end (exit status 0).
- **Folders.** `HOME`, `XDG_DATA_HOME`, `XDG_CONFIG_HOME`, `XDG_CACHE_HOME`, `XDG_STATE_HOME`, `XDG_RUNTIME_DIR` and `TMPDIR` were each a folder under `_build/wp92/b`, set for every process. The data folder was made by the first run (the database created and migrated) and used by the rest. `_build/wp92` was removed at the end.
- **Bytecode.** `PYTHONPYCACHEPREFIX` named a folder under `_build/wp92`, so the first start compiled there and the repository's `__pycache__` was not touched. That first start is kept apart below ("uncached").
- **Times** are spawn to exit of the command's process: `time.monotonic()` just before `Popen`, and the moment the process's pidfd became readable. `Popen.wait(timeout)` was tried first and gave figures in steps of up to 50 ms (it polls); the pidfd does not.
- **Imports** were read twice. `python3 -X importtime` gave the timings, but it does not see a module imported through `importlib.import_module`, which is how the parser loads each command's module, so the **module counts below are `sys.modules` when the command ended**, read by a wrapper that ran the launcher with `runpy`; the wrapper adds `runpy`, `json` and their few imports to every count.
- **Nothing left behind.** Every process whose command line named the run's folder was looked for at the end of each phase; none was left (`raw/times.json`, `left_at_end`; `raw/modules.json`, `left`).

## Short answer

| Command | Daemon | n | Median, ms | Range, ms |
| --- | --- | --- | --- | --- |
| `tureen --version` | | 15 | **134.6** | 133.0 to 142.0 |
| `tureen complete tools` | none | 15 | **145.7** | 142.9 to 148.2 |
| `tureen complete tools` | running | 15 | **149.5** | 148.5 to 159.3 |
| `tureen tools list` | running | 15 | **257.3** | 253.5 to 275.5 |
| `tureen tools list --json` | running | 15 | 259.8 | 254.2 to 269.5 |
| `tureen tools list` | none (the command starts it) | 10 | **866.7** | 862.1 to 882.8 |
| `tureen tools call kit_read --args '{"key": "a"}'` | running | 15 | **409.8** | 400.7 to 594.8 |
| `tureen tools call kit_read --args '{"key": "a"}'` | none (the command starts it) | 10 | **1,023.0** | 1,017.8 to 1,038.0 |
| `tureen tools list`, bytecode not cached, a new data folder | none | 1 | 2,941 | |
| `python3 -c pass` (the interpreter alone) | | 15 | 27.4 | 26.8 to 28.2 |
| `python3 -c "from gi.repository import GLib"` | | 15 | 167.6 | 164.7 to 178.0 |

Every command ended with status 0. `kit_read` is a test tool of the read class: the call the person typed, so not asked about, and its run is a real `tool` run, followed and printed through `approver.run`. Each run made a session in the activity record. `complete tools` printed the eighteen tool names with a daemon running and nothing with none, and started nothing (checked after the series).

## What each path imports

Modules loaded when the command ended (`sys.modules`, the wrapper's own included), and of those Tureen's.

| Command | Modules | Tureen's | `gi` and GLib | `jsonschema` | Gio, Gtk, a provider, `knowledge` |
| --- | --- | --- | --- | --- | --- |
| `--version` | 143 | 20: `cli` and every command's module | no | no | no |
| `complete tools`, either way | 154 | 21: `cli.main`, `complete`, `output`, `names`, `statuses`; `engine.attach`, `connection`, `lock`, `peer`, `server`, `wire`, `records`, `events`, `schema`, `errors`, `names`; `settings_descriptors`, `settings_policy` | no | no | no |
| `tools list`, either way | 254 | 38: the parser's 20, `cli.service`, `attach_failure`, and the client: `engine.client`, `feed`, `attach`, `connection`, `records`, `events`, `schema`, … | **yes**, with `asyncio` | no | no |
| `tools call` | 323 | 42: as `tools list`, and `cli.runner`, `cli.approver`, `engine.reader`, `artifact_ids` | **yes** | **yes** | no |

- **`gi` and GLib come through `engine.feed`.** `-X importtime` gives the chain: `gi` ← `gi.repository` ← `engine.feed` ← `engine.client` ← `cli.service`. `engine.feed` imports `GLib` at its top for `MainLoopReader`, which a command never uses. `import gi` alone loads `asyncio`: that is where a command's `asyncio` comes from.
- **`jsonschema` comes only with a run,** at the first check of `engine.schema` (which imports it at its first check since WP-73). `-X importtime` shows it as about 87 ms of the run command's imports.
- **`--version` loads every command's module,** since the parser is built before `--version` is read; it loads nothing of the engine.
- **`complete` loads no command's module and no `gi`:** it is dispatched before the parser is built, and it connects with `Connection` alone, never `engine.client`.
- **Neither path loads Gio, Gtk, a provider or `knowledge`.** WP-58's client, before WP-73, brought all of them.

## What it shows

All of this section is reading.

- **A command against a running daemon takes about a quarter of a second here** (257 ms for `tools list`, spawn to exit), and about 0.87 s when it has to start the daemon. The difference, about 0.61 s, is the daemon's start: its imports, the store, the polling for its socket.
- **A run costs about 150 ms more than a plain call,** either way (410 against 257 ms warm, 1,023 against 867 ms cold): the runner, the reader and `jsonschema`'s import, then the run itself.
- **GLib is the largest single thing a command imports that it does not use.** In a fresh interpreter `from gi.repository import GLib` costs about 140 ms above the interpreter's start (167.6 against 27.4 ms). That is not a measurement of what moving `engine.feed`'s import would save: some of what `gi` loads is loaded anyway. But `complete`, which reaches the same daemon without `engine.client`, ends in 150 ms against 257 ms for `tools list`, and the two do the same kind of work (attach, one Read call).
- **`--version` (135 ms) is about 107 ms above the interpreter's start.** About 23 ms of it is `_colorize`, which Python 3.14's `argparse` imports, and about 15 ms `cli.main`.
- **The first start after an install or an update is the slow one:** 2.9 s with nothing compiled and a new data folder, against 0.87 s once compiled. WP-58 found 2.69 s for its smaller client; [left open](../../development/step-3.md#left-open) for step 5 is compiled bytecode in the Flatpak.
- **Compared with earlier figures.** WP-58's smallest client (before WP-73) exited 382 ms after spawn with a daemon running; `tools list` now exits at 257 ms. WP-80 measured 105 ms for `--version` and 236 ms for `tools list` warm, by a method its note does not give in full; the figures here are 30 and 21 ms higher. The difference was not looked into: the bytecode folder (here on the SD card under `_build`) and the timer are the two places a reader would look first. WP-81 measured a command that starts a daemon attached 556 ms after spawn; here the whole process, with its import before attaching and its call and exit after, takes 867 ms.

## What was not measured, and why

- **`flatpak run` and the installed app.** Nothing was installed; `flatpak build` from the source was used, and entering it is not in the figures. WP-58 timed that entry at about 115 ms from the host, and D4 timed `flatpak run` at 115 to 145 ms.
- **The real `tureen daemon`.** The daemon was `daemon_child.py --app --kit`, whose keys are in memory, so the keyring's cost at a start is not in the cold figures, and its test scaffolding (about 12 ms) is.
- **A command that asks a model** (`chat`, `decide`, `image`, `search`): no model may be loaded or called. `kit_read` stands in for a run.
- **A cold page cache** (no sudo to drop it), **a large data folder** (WP-58 found it made no difference at 29 MB), memory, another machine.
- **`tools list` with a daemon of an earlier version** (the take-over), and every command not named above.

## Files in this folder

- `run.py`: the timing driver, run from the repository root as `flatpak build _flatpak python3 docs/new-features/experiments/wp92/run.py` after copying it to `_build/wp92/` (it works under `_build/wp92/b` and expects that folder not to exist).
- `mods.py`: the module counts and the two interpreter figures, run the same way after `run.py`, with the folders it left.
- `raw/times.json`: every run's time, the machine, the importtime readings; `raw/modules.json`: the module lists and the interpreter figures.

`_build/wp92` was removed after both ran.
