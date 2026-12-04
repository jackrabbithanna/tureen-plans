# Step 5, first stop and look: the server through the real launcher, and its first answer timed again

Run on 2026-12-04, on one machine, by a subagent, against branch `agentic-architecture-step-5-mcp-server` at `3dce98d` (clean; WP-130 to WP-134 committed). **Every figure rests on this one machine, a warm page cache and a test daemon. These are not CI numbers.** No model, provider or outside service was called, no real MCP client was started, no keyring was read, and the user's Tureen data and runtime folder were not touched.

## Short answer

- **The walk passed in both forms, every step, every line the server wrote valid against its revision's schema.** Through `tureen mcp` from the real launcher, a daemon of the application's kinds with the kit's tools started by the bridge itself: `initialize` (or `server/discover`), `tools/list` (18 tools), a lookup call, a call with a progress token (three notifications, then the answer), and two calls that would ask, each refused as a result with `isError`. Two sessions of origin `mcp` were made, titled `MCP: Walk client (first form)` and `MCP: Walk client (second form)`. The bridge exited 0 each time with nothing on standard error, and nothing was left running.
- **The first answer, with the real server behind it, takes what WP-130's fixed refusal took.** The difference is under 4 ms in every case, inside each series' own spread. The second form's `server/discover` is no faster than `initialize`: the path is the bridge, its attach and the daemon's start, not the answer.

## How it ran

As [WP-130's page](../wp130/results.md#the-machine-and-how-it-ran) says, with these differences. The driver is `run.py` beside this page, which is WP-130's `run.py` with those changes.

- **The machine:** the same Raspberry Pi 5 (4 cores, 16 GB, SD card, Ubuntu 26.04.1, kernel 7.0.0-1024-raspi, aarch64).
- **The tree:** `meson install --destdir` into `_build/stop5a/<mode>/dest` as WP-130 did: 211 `.pyc` for 211 `.py`, every one checked-hash (flags 3). `src/`'s own 210 `.pyc` were the same before and after (none newer). **Only the tree with bytecode was timed;** WP-130 already measured the tree without it.
- **The request:** first form, `initialize` at 2025-11-25. Second form, `server/discover` with 2026-07-28's `_meta` (version, empty capabilities, client info). Each answer was checked: id 1, a result (not an error), the revision agreed (`2025-11-25`) or offered (`["2026-07-28"]`, `resultType: "complete"`), and the whole line valid against its revision's `schema.json` through `tests/mcp_schema.py`.
- **The daemon:** `tests/daemon_child.py --app`, as WP-130 (not `--kit`; nothing in the first answer touches a tool). With no daemon, the bridge started it through the launcher's `@bindir@/tureen` with grace 0.5 s. With a daemon running, the driver started it with grace 600 s, 1 s before the first run, and one daemon served each whole series.
- **Native:** WP-130's scratchpad venv still worked: host Python 3.14.4, with `sqlite_vec`, `pypdf`, `trafilatura`, `markdownify` and `jsonschema` 4.26.0 importable. A native build folder `_build/stop5a/nb` (prefix `/usr/local`) was configured and compiled with that venv's Python first on `PATH`. **Sandbox:** `flatpak build _flatpak`, Python 3.14.9, installing the repository's own `_build` (prefix `/app`), as WP-130 did.
- **Folders:** everything under `_build/stop5a`, which was removed at the end. In the sandbox the runtime folder is named after the build folder's `FLATPAK_ID`, which is still the old app id (`io.github.jackrabbithanna.Gnollama`), as in WP-130.

## The first answer

Spawn of `tureen mcp` to the first whole line on its standard output. The request was written to standard input at once. Milliseconds, median (min to max), n=10 after one run kept apart. WP-130's figures, which answered a fixed refusal (`-32601`), are given beside them. They are for the same machine, the "with bytecode" tree and the same method.

| Where | Case | First form: `initialize` | Second form: `server/discover` | WP-130 (fixed refusal) | First run after install: first form / second form (WP-130) |
| --- | --- | --- | --- | --- | --- |
| Native (host Python 3.14.4) | no daemon (the bridge starts it) | **589.2** (587.9 to 593.3) | **588.5** (586.2 to 590.6) | 587.8 (585.5 to 589.4) | 691.9 / 739.0 (687.0) |
| Native | daemon running | **84.1** (82.3 to 84.8) | **83.8** (81.6 to 85.8) | 83.1 (80.3 to 86.6) | 88.3 / 85.6 (85.3) |
| Sandbox (`flatpak build _flatpak`, Python 3.14.9) | no daemon | **729.0** (725.4 to 780.0) | **728.8** (724.1 to 734.3) | 728.2 (725.2 to 782.8) | 823.4 / 824.6 (975.5) |
| Sandbox | daemon running | **121.7** (120.7 to 123.9) | **119.4** (117.6 to 126.9) | 118.7 (117.1 to 139.7) | 124.6 / 120.7 (131.6) |

- **The real server adds nothing measurable to the first answer.** The answer is built from constants (`server/discover`) or from the client's request and the version (`initialize`). The MCP side's imports are part of the daemon's start, which WP-130's daemon already paid for: it had the same `src/` and refused from the same seam.
- **The slowest case is 0.82 s,** in the sandbox, on the first run after install, with no daemon and a new data folder. That is under WP-130's 0.98 s for the same case. The difference is in that one run, not in the series, so it is read as noise. With WP-58's entry into the sandbox added (about 0.115 s), it is about 0.94 s against Claude Code's 3 s probe.
- In each run, the exit came about 30 ms after the first line, once standard input was closed. In the "daemon running" series one daemon served every run and exited 0 when ended by its PID. No process was left after any series. All of this is in `raw/`.

## The walk

`walk.py` beside this page was run as `flatpak build _flatpak python3 -B docs/new-features/experiments/stop5a/walk.py`. Its whole output is `walk.out`: every line sent (`>>>`), every line read (`<<<`, with the time since the bridge started), the check of each line, the steps, the sessions read back and `daemon.log`.

- **The setup:** the real launcher built from `src/tureen.in` over the source tree, as `tests/test_cli.py`'s `Launcher` builds it. Its `@bindir@/tureen` starts `tests/daemon_child.py --app --kit` with grace 3 s. No daemon ran at the start: the first bridge started it, as a client's start would cause. The second bridge found it still running (one daemon, PID 5 in the sandbox's namespace, for both). Standard input was kept open until each answer had been read.
- **The client:** a scripted client of its own, not `tests/mcp_client.py`, which speaks to the socket rather than through the bridge's pipes. It uses the same checks: `mcp_schema.check_answer` for every line, by the method of the request it answers and by the revision.

### First form (2025-11-25)

| Step | What came back | Time since the bridge started |
| --- | --- | --- |
| `initialize` | `protocolVersion` 2025-11-25, `capabilities: {tools: {listChanged: false}, resources: {}}`, `serverInfo {name: tureen, title: Tureen, version}` | 1,139 ms (the daemon started by the bridge, over the source tree; not a timing figure) |
| `notifications/initialized`, `tools/list` | 18 tools: the product's seven, then the kit's eleven. `readOnlyHint: true` on `search_collection`, `list_models` and `view_image` only; `outputSchema` where a tool has one (`kit_paid`) | 1 ms later |
| `tools/call kit_read {key: "stop5a"}` | `isError: false`; text `kit_read ran\n{"tool":"kit_read","arguments":{"key":"stop5a"}}`, then the tool's own text `kit_read [('key', 'stop5a')]`; `structuredContent {tool, arguments}` | 31 ms |
| the same with `_meta.progressToken: "walk-progress"` | `notifications/progress` 1 `Started`, 2 `Calling kit_read`, 3 `kit_read answered`, then the result | 11, 13, 19 and 21 ms after the call |
| `tools/call kit_network {url: "https://example.org"}` (network: the `mcp` profile asks) | `isError: true`, "The call to kit_network needs approval, and nobody is there to approve it." | 21 ms |
| `tools/call kit_write {key, lines}` (write: asks too) | `isError: true`, "The call to kit_write needs approval, and nobody is there to approve it." | 19 ms |
| standard input closed | the bridge exited 0; nothing more on standard output, nothing on standard error | |

### Second form (2026-07-28), a new bridge to the same daemon

Each request carried `_meta` with the version, empty capabilities and `clientInfo {name: "Walk client (second form)"}`.

| Step | What came back | Time since the bridge started |
| --- | --- | --- |
| `server/discover` | `supportedVersions ["2026-07-28"]`, the same capabilities, `resultType: complete`, `_meta` server info, `ttlMs` 3,600,000, `cacheScope: public` | 127 ms (daemon running) |
| `tools/list` | the same 18 tools, `ttlMs` 60,000, `public` | 1 ms later |
| the four calls, as above | the same words, results and progress; every result had `resultType: complete` and the server info in `_meta` | about 20 ms each |
| standard input closed | exit 0, nothing on standard error | |

### What a client's model reads

- **A lookup:** "kit_read ran", the structured result as JSON text, and the tool's own text, as two text parts. The structured result is also given as `structuredContent`. Sending it as JSON text too is what the specification asks of a tool with structured output, for clients that read only text.
- **A call that would ask:** "The call to <tool> needs approval, and nobody is there to approve it." These words do not say what the client's user can do about it. As built, nothing can be done: there is no approval yet. WP-136 and WP-137 change this.

### The sessions made

Read back over the engine's socket while the second bridge still held the daemon, with a window's connection, `sessions/list {origin: "mcp"}`:

| Title | Kind | Origin | Made (UTC) |
| --- | --- | --- | --- |
| MCP: Walk client (first form) | tool | mcp | 2026-12-04T19:49:09.076Z (the first bridge's connection) |
| MCP: Walk client (second form) | tool | mcp | 2026-12-04T19:49:09.328Z (the client's name) |
 **`tureen history list --activity` through the same launcher and folders said "Nothing is in the activity."** and exited 0. As built, the activity is origin `cli` only, and WP-138 is the package that adds outside clients to the record. Today a person can find an MCP client's sessions only by the engine's `sessions/list` with origin `mcp`.

## What surprised me, and what looked wrong

- **Nothing in the server's answers looked wrong.** Every line validated. Each form's fields were where the schema puts them. Progress came before its answer and never after it. The refusals were results that a model reads, not protocol errors.
- **The walk's first figures were misleading, and the fault was the walk's.** On the first try, every first call of each kind seemed to take about 1 s more (between `Started` and `Calling kit_read`, for example). Sampling the daemon's threads showed it idle during that second. The time was the client's own: `mcp_schema.validator` builds each definition's validator the first time it is used, with `check_schema` over the whole file, and that takes about 0.35 s each here (seven definitions timed: 351 to 357 ms each). The walk now builds every validator it needs before it starts, and the calls show what the server takes: about 20 ms each. **For the tests:** a test whose deadline is tight, and which is the first in its process to check a given definition, pays about 0.35 s for it on this machine.
- **A second-form client is not named in `daemon.log`.** The first form writes "MCP client Walk client (first form) 1.0, revision 2025-11-25" at `initialize`. The second form has no such moment, and nothing about it was logged beyond the bridge's connection ("Connection 2 is a bridge (mcp) of tureen mcp …"). This is minor; WP-138 may want it.
- **`kit_read` (risk class `read`) has no `readOnlyHint`.** Only tools that set `Tool.read_only` get it, and the kit's tools do not. This is as WP-132 built it, and it says nothing about the product's tools.

## What was not done, and why

- **No real MCP client,** as asked. That is WP-143's, with the user's go-ahead.
- **A cold page cache:** it needs `sudo`.
- **`flatpak run` and an installed Flatpak:** nothing was installed. The sandbox's entry is not in the figures; WP-58 measured it at about 0.115 s.
- **The tree without bytecode:** not timed again. WP-130's figures stand.
- **The walk with installed bytecode:** the walk ran over the source tree. Its times are illustrations, not figures; the figures are in the table above.

## Files in this folder

- `run.py`: the timing driver. It runs as `flatpak build _flatpak python3 -B docs/new-features/experiments/stop5a/run.py sandbox`, and on the host as `python -B … native`, with WP-130's venv first on `PATH` and `_build/stop5a/nb` configured and compiled. `run.py report` prints the rows from `_build/stop5a/raw-*.json`.
- `raw/raw-native.json`, `raw/raw-sandbox.json`: every run's time and exit, each series' first run and its answer whole, the installed `.pyc` count and flags, the source tree's `.pyc` before and after, the machine and Python.
- `walk.py`: the walk. `walk.out`: its whole output, from the run whose validators were warmed first.
