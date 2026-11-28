# D4: what `mcp-types` and pydantic weigh

Run on 2026-11-27 on one machine, the slowest Tureen supports and also the developer's desktop: a Raspberry Pi 5 (4 cores, 16 GB) running Ubuntu 26.04.1 (aarch64), with **its system, the scratch folder and the Flatpak installation all on one SD card**. Host Python 3.14.4. The installed Tureen Flatpak was 0.20.0 (user installation, `org.gnome.Platform//51`, whose Python is 3.14.9), with Flatpak 1.16.6. The packages were the newest on PyPI that day: `mcp-types` 2.3.0, pydantic 2.14.4 and pydantic-core 2.50.5. The SDK clone was `v2.3.0-20-g77001c96`. **Every timing rests on this machine and these versions.** The sizes rest on these versions only. A faster machine, an NVMe disk or another pydantic release would move the times.

There was no budget: the prompt's Budget section was left empty, and you asked for the costs only, with the decision deferred. So this page says what things cost and what follows, and doesn't judge any figure "too much".

Files in this folder:

- `d4.py`: the experiment. Standard library only. Run it with `python3 d4.py run [--parts first|all] [--runs 30] [--sdk-clone DIR] [--app ID]`, and print the tables with `python3 d4.py report FILE.jsonl`. `inner`, `bench` and `compat` are the halves it runs inside the Flatpak and under each interpreter. It names no path, user or architecture: platform tags come from each interpreter's glibc and machine.
- `standin_json.py` and `standin_types.py`: the two stand-ins for `tureen mcp`. Each is a stdio server with five tools that answers both protocol forms. The first uses `json` and hand-written checks; the second parses and builds every message with `mcp_types`.
- `ubuntu-26.04-aarch64.jsonl`: the full run (parts 1 to 5). `.first.jsonl` is the first run (part 1 plus the floor and `import mcp_types` timings), shown before the rest. Each record holds the command, exit code, stdout, stderr and time. Each timing series also holds every one of its 30 times, the load average before and after, CPU busy % and memory available.
- `report-ubuntu-26.04-aarch64.txt` and `.first.txt`: the output of `d4.py report` for each file.

**How things were run.** Downloads were wheels only, from files.pythonhosted.org, plus PyPI's JSON. Each file's URL, size and sha256 are in the JSONL: 61 files, 39.7 MB. pip resolved the sets with `--dry-run --report` against each interpreter's tags, fetching only `.metadata` files. Installs were `pip install --no-index --find-links --no-deps --target` into the scratch folder, `~/d4-experiment-*` on the same SD card. The trees were then compiled with `compileall` by the interpreter that would use them, the Flatpak's trees inside the Flatpak with a one-run `--filesystem=` grant. Inside the Flatpak the packages were made visible for one run with `--filesystem=<dir>:ro` and `PYTHONPATH`; there was no override. Every `flatpak run` used `--command=`. Nothing under `~/.var/app/` was touched, and the window was never started. The scratch folder peaked at **327.5 MB** (10,929 files), mostly PyPI JSON and the installed trees, and **was removed**. So was the dry-run folder used to debug the script.

**Load.** The desktop was in use throughout. During the series the 1-minute load average was 1.2 to 1.8 on 4 cores. CPU busy was about 26%, which is mostly the measurement's own single core. In the final run no series met the repeat rule (p95 over 1.5 × median, or worst over 3 × median), so each was run once. In the first run, the host's `python -c pass` series was disturbed and repeated automatically. Swap was full (25 MB free of 1,023 MB) before and after.

## Short answer

| | host (native install) | Flatpak |
| --- | --- | --- |
| **Time to the first answer**, stand-in `tureen mcp`, `json` | **25 ms** | **145 ms** (of which `flatpak run` is ~115 ms) |
| The same, parsing every message with `mcp_types` | **463 ms** (+438) | **738 ms** (+593) |
| The same, with the new packages' pages dropped from the page cache | 661–791 ms | 1,034–1,077 ms |
| Peak memory of the stand-in server | 12.3 MB → **42.7 MB** (+30) | 13.4 MB → **43.6 MB** (+30) |
| Added installed size (5 packages new to Tureen, with `.pyc`) | 10.2 MB | **10.2 MB, 288 files: +14% on today's 71.2 MB `/app`** |
| Added download, estimated | (Ubuntu has 4 of the 5; the deb sizes are below) | **2.4 MB (xz) to 3.7 MB (zlib per file)** |
| Per message: `tools/list` with 50 tools | 0.51 → 0.73–0.98 ms | 0.71 → 0.96–1.35 ms |
| The full SDK instead | 1.1 s to `import mcp`; 70 MB; 22 new packages, 37 MB | 1.35 s; 71 MB; 22 new packages, 37 MB |

- **Start-up is the whole cost.** Size, memory, work per message and upkeep are small or ordinary. Importing `mcp_types` makes the first answer of a stdio server about **0.44 s later natively and 0.6 s later in the Flatpak** on this machine, and about 0.9 s later in the Flatpak when its files are not in the page cache. pydantic builds the models at import time. `mcp_types._types`, the version-free models, alone takes 150 ms of it. Each protocol-form module adds about 90 ms natively and 120 to 130 ms in the Flatpak.
- **That cost lands on `tureen mcp` only if the bridge parses messages.** The plans make `tureen mcp` a bridge from stdio to the daemon. If the bridge relays lines and the long-lived daemon parses them, a client waits for the bridge (the `json` figure) plus the daemon's start the first time (D5). The daemon pays the `mcp_types` import once, not once per client. This is my reading of the plans, not something measured.
- **Size and upkeep are as MC2 expected, and in one way better.** The new packages add a sixth compiled package, pydantic-core, alongside the four of today's five that depend on the Python version. Its releases carry cp314 wheels for both architectures within minutes of the first upload. Its first cp313 and cp314 wheels came out more than a year before the GNOME runtime moved to each Python. pydantic-core releases about every 8 days, though.
- **A native install on Ubuntu 26.04 can use the distribution's pydantic.** Ubuntu's versions (pydantic 2.12.5, pydantic-core 2.41.5, typing-extensions 4.15.0, annotated-types 0.7.0 and typing-inspection 0.4.2) were installed from PyPI into a venv. Every one of the 253 `mcp_types.methods` adapters built with them, all checks passed, and the stand-in worked, with both the PyPI `mcp-types` 2.3.0 and the clone. Ubuntu doesn't package `mcp-types`, so a native install would have to bundle it (pure Python, 0.36 MB, MIT) or install it with pip.
- **Python 3.11 as the minimum survives.** No package in either set needs more than 3.11. The clone, though not yet a release, has dropped 3.10.

## Where the prompt was wrong

1. **`mcp-types` is on PyPI**, and was then at **2.3.0** (2026-10-02). It has had 12 releases since 0.0.1 in June 2025, with the 2.x line starting at 2.0.0a3 in June 2026. The clone is 20 commits past 2.3.0, five of which touch `mcp-types`. Their effect: **Python 3.10 dropped** (c4492554), Python 3.15 added, unknown keys kept on client and server capabilities, `capabilities.extensions` carried on the old `initialize` handshake, and the generator's `model_config` written on one line. Three files differ: 315 lines added and 905 removed, almost all of it that last formatting change. The measurements use the PyPI wheel, as that is what would ship. The compatibility test used both.
2. **"Requires Python 3.11 or later"** holds for the clone. The released 2.3.0 says `>=3.10`.
3. **"pydantic 2.12 or later"** holds for Python before 3.15. On 3.15 the clone wants pydantic 2.14 or later, a marker 2.3.0 doesn't have.
4. **"Needing only pydantic"** means four packages: pydantic, pydantic-core, annotated-types and typing-inspection. typing-extensions is the fifth requirement, and Tureen already ships it at the same version. So it is **five new packages, one of them compiled**.
5. **The protocol-form modules can't be imported on their own.** Importing `mcp_types._v2025_11_25` imports the package first, and with it the version-free models in `_types`, which are the most expensive part. The `_v*` modules are documented as internal. The supported way to parse and serialise per version is `mcp_types.methods`, and that imports both forms.
6. **pydantic's newest release needs a newer typing-extensions than Ubuntu has.** pydantic 2.14.4 and pydantic-core 2.50.5 need typing-extensions ≥ 4.16.0. Tureen pins exactly 4.16.0, so the Flatpak is fine, but Ubuntu has 4.15.0. A native install can't mix the distribution's typing-extensions with the newest pydantic from PyPI. It has to take Ubuntu's whole set, which works (above), or none of it.
7. **Ubuntu's pydantic is in universe**, and it has a hard dependency on `python3-email-validator`, which upstream makes optional. `python3-pydantic-core` is tied to `python3 (>= 3.14~), (<< 3.15)`, as compiled debs are. The versions in the prompt are right.
8. **Not five compiled wheels that follow the runtime's Python.** `sqlite_vec` is a `py3-none-manylinux` wheel, a shared library loaded by SQLite and not a CPython extension. A runtime that changes Python rebuilds four: rpds-py, lxml, regex and charset-normalizer. pydantic-core would be a fifth of those, and the sixth compiled package overall.
9. **"About 17 required packages" for the full SDK:** `mcp` 2.3.0 requires 13 distinct packages on Linux. Its metadata has 16 requirement lines, some of them repeated per Python version, and one for pywin32 on Windows. With their dependencies these resolve to **28 packages**. 6 are ones Tureen already ships at the same version: jsonschema with attrs, referencing, rpds-py, jsonschema-specifications, and typing-extensions. **22 are new**, three of them compiled (pydantic-core, cryptography and cffi). The SDK now uses `httpx2` and `httpcore2`, and pulls in `truststore`, `click` and `pycparser`.
10. **"Neither GNOME runtime ships pydantic"** is right, for both the Platform and the Sdk, 50 and 51. None of them ships any of the other packages looked for either (mcp, anyio, httpx, starlette, uvicorn, jsonschema). **GNOME 50's Python is 3.13 and GNOME 51's is 3.14.**
11. "Builds its models when a module defining them is imported": right. In addition, each `TypeAdapter` is built on first use (cached by `methods._adapter`), which adds 0.1 to 1.7 ms to the first message of each kind.
12. Not in the prompt, but a finding: **my hand-written stand-in was wrong at first.** Its 2026-07-28 `tools/list` result lacked `ttlMs`, which that form requires. `mcp_types` refused it at once; the hand-written checks hadn't. That is MC5's point (knowing our own code is right) in miniature.

## The facts

| Package | Version (resolved) | Requires-Python | Licence | Pure or compiled | Wheels on PyPI | Ubuntu 26.04 | GNOME 50 / 51 runtimes | Tureen's lock |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `mcp-types` | 2.3.0 (clone: 2.3.0+20) | `>=3.10` (clone `>=3.11`) | MIT | pure | `py3-none-any`, 69 KB | **not packaged** | no | — |
| pydantic | 2.14.4 | `>=3.10` | MIT | pure | `py3-none-any` | 2.12.5 (universe), meets `>=2.12` | no | — |
| pydantic-core | 2.50.5 (Ubuntu's: 2.41.5) | `>=3.10` | MIT | **compiled (Rust)** | cp311 to cp315 (2.41.5: to cp314), aarch64 and x86_64, all `manylinux_2_17`, so fine for the runtime's glibc 2.44 | 2.41.5 | no | — |
| typing-extensions | 4.16.0 (Ubuntu's: 4.15.0) | `>=3.9` | PSF-2.0 | pure | `py3-none-any` | 4.15.0 (installed), meets `>=4.13`, not pydantic 2.14's `>=4.16` | no | **4.16.0, already shipped** |
| annotated-types | 0.8.0 (Ubuntu's: 0.7.0) | `>=3.10` (0.7.0: `>=3.8`) | MIT | pure | `py3-none-any` | 0.7.0 | no | — |
| typing-inspection | 0.4.5 (Ubuntu's: 0.4.2) | `>=3.10` | MIT | pure | `py3-none-any` | 0.4.2 | no | — |
| anything named mcp | | | | | | **none** for Python (24 package names contain "mcp"; none is) | | |

- **Conflicts with Tureen's lock: none.** Both sets, `mcp-types` and the full SDK, resolve with every pin in `requirements.lock` as a constraint, for both interpreters' tags. The SDK reuses Tureen's exact jsonschema, attrs, referencing, rpds-py, jsonschema-specifications and typing-extensions.
- Ubuntu also packages older versions of some SDK dependencies: anyio 4.11.0, httpx 0.28.1 (not `httpx2`), starlette 0.50.0, uvicorn 0.38.0, pyjwt 2.10.1 and jsonschema 4.19.2. Some are below what the SDK asks for (e.g. starlette ≥ 0.48 on 3.14 is met, `httpx2` is not packaged at all). Checked only as far as the `apt-cache policy` table in the JSONL.
- Debs, from `apt-cache show`: python3-pydantic 312 KB download, 1.9 MB installed; python3-pydantic-core 1.6 MB and 4.9 MB; annotated-types 19 KB and 60 KB; typing-inspection 13 KB and 71 KB. Plus python3-email-validator, not measured. typing-extensions is already installed.

## Size

From `pip install --target --no-deps` of each wheel, then `compileall`, then a count of the files:

| | wheels | installed | files | with `.pyc` | files | zlib per file |
| --- | --- | --- | --- | --- | --- | --- |
| `mcp-types` alone | 0.07 MB | 0.36 MB | 16 | 0.65 MB | 24 | 0.16 MB |
| pydantic + pydantic-core | 2.63 MB | 6.90 MB | 129 | 9.39 MB | 237 | 3.48 MB |
| the two together, with annotated-types and typing-inspection (**the new packages**) | 2.73 MB | 7.35 MB | 167 | **10.20 MB** | 288 | 3.69 MB |
| the same plus typing-extensions | 2.77 MB | 7.54 MB | 175 | 10.57 MB | 297 | 3.81 MB |
| **the full SDK**, all 28 packages | 9.62 MB | 29.26 MB | 1,050 | **40.55 MB** | 1,763 | 13.85 MB |
| the full SDK, the 22 new to Tureen | | | | 37.41 MB | 1,530 | 12.86 MB |

pydantic-core's `.so` alone is 4.9 MB; pydantic's `.pyc` files are 2.3 MB. In the full SDK, cryptography is the largest at 14.9 MB.

**What Tureen ships now** (the installed Flatpak's `/app`): **71.2 MB in 3,697 files** (`flatpak info` says 72.4 MB installed), of which `lib/python3.14/site-packages` is 70.0 MB: 32 distributions, 5 with compiled code. The largest are babel at 31.5 MB, lxml at 12.4 MB, pypdf at 4.0 MB, dateparser at 2.5 MB, justext at 2.5 MB, ziamath at 2.2 MB and regex at 1.9 MB. The full list is in the report. On that scale the new packages are the size of pypdf plus dateparser.

**The Flatpak estimate**, made without building:

| | installed (with `.pyc`, compiled by the runtime's Python) | on disk | zlib per file | xz of one tar |
| --- | --- | --- | --- | --- |
| Tureen's `/app` today | 71.2 MB | | 24.9 MB | 15.3 MB |
| + the 5 new packages | **+10.2 MB (+14%)** | +10.9 MB | **+3.7 MB (+15%)** | **+2.4 MB** |
| + the full SDK's 22 new packages | +37.4 MB (+53%) | +41.0 MB | +12.9 MB | +8.3 MB |

How the columns relate to a store: an OSTree repository meant for downloading (Flathub's) stores each file as a zlib-compressed object. A client fetches the objects it doesn't have, or a static delta between two commits, which is LZMA-compressed. So a fresh install's download is roughly the zlib column, an update's is closer to the xz column, and on the user's disk the files are stored uncompressed and hard-linked into place, which is the installed column. A file is stored once if another installed app or runtime has an identical one. Pydantic built for this runtime's Python is unlikely to be shared that way, so I counted no saving. **The calibration failed:** `flatpak remote-info` for Tureen reports a download of 71.3 MB for 72.4 MB installed. Its remote, `tureen-origin`, is the flatpak-builder cache (`bare-user-only`, uncompressed), not a store-style repository. So my method could not be checked against a real download.

**An exact figure needs a build.** Add five `python3-mcp-types` style modules (the wheels for both architectures) to the manifest, run `flatpak-builder --user --force-clean --repo=<repo> <builddir> io.github.jackrabbithanna.Tureen.json`, then `flatpak build-update-repo --generate-static-deltas <repo>` and compare commits with `ostree --repo=<repo> static-delta show`. Going by today's `_flatpak` (77 MB) and `.flatpak-builder` (102 MB), that would take about 200 to 300 MB of disk plus a second repository of the same order. The time would be at least one full build of Tureen on this Pi. I haven't done it; tell me if you want it.

## Start-up

Times from starting the process to its exit, 30 runs each, with `.pyc` already written. ms; the floor is in the first rows.

| | host: first run | median | p95 | worst | Flatpak: first run | median | p95 | worst |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `python3 -c pass` | 33 | **19** | 28 | 33 | 28 | **28** | 30 | 31 |
| `python3 -I -S -c pass` | 13 | 13 | 13 | 13 | 15 | 15 | 16 | 16 |
| `import json` | 31 | 31 | 32 | 32 | 44 | 44 | 46 | 53 |
| `import jsonschema` (Tureen imports it already) | 196 | 190 | 195 | 198 | 210 | 198 | 205 | 212 |
| `import pydantic` (lazy) | 96 | 97 | 98 | 100 | 134 | 130 | 135 | 138 |
| `from pydantic import BaseModel, TypeAdapter` | 155 | 154 | 158 | 160 | 192 | 199 | 205 | 212 |
| `import mcp_types` | 399 | **393** | 397 | 412 | 497 | **485** | 497 | 499 |
| `import mcp_types._v2025_11_25` (with the package) | 523 | 513 | 534 | 637 | 622 | 613 | 642 | 650 |
| `import mcp_types._v2026_07_28` (with the package) | 513 | 521 | 541 | 569 | 657 | 629 | 654 | 663 |
| `import mcp_types.methods` (both forms) | 661 | **628** | 638 | 642 | 768 | **775** | 810 | 830 |
| `import mcp` (the full SDK) | 1,134 | **1,106** | 1,133 | 1,142 | 1,337 | **1,350** | 1,370 | 1,372 |

From the host, through `flatpak run`, the way a client starts the Flatpak's `tureen mcp`:

| | first run | median | p95 | worst |
| --- | --- | --- | --- | --- |
| `flatpak run --command=python3 <app> -c pass` | 139 | **144** | 149 | 151 |
| the same with `--filesystem=…:ro --env=PYTHONPATH=…` | 144 | 142 | 150 | 155 |
| the same, `-c 'import mcp_types.methods'` | 881 | **891** | 910 | 935 |

These include the interpreter's shutdown, which with pydantic loaded is about 150 ms. That is why the stand-in's first answer (below) comes sooner than `-c 'import mcp_types.methods'` exits. For a client's wait, the stand-in's figures are the ones to use.

"First run" means the first run after the `.pyc` were written. It differs little from the median because writing the `.pyc` had just pulled the files into the page cache.

**Cold starts.** Pages can be dropped without root (`os.posix_fadvise(POSIX_FADV_DONTNEED)` after `fsync`), and the effect was checked with `mincore`. For the new packages it worked completely: their files went from 48–100% resident to **0%** before each run. For the interpreter's own files it did not: the host's stdlib and libpython stayed **85–100% resident**, because pages other running processes have mapped are not dropped. The runtime's Python was mostly not resident to begin with (18% → 6%). So these are "the new packages cold, the interpreter warm" times, read from the SD card. `drop_caches` was not used.

| ms, 3 runs | host | Flatpak |
| --- | --- | --- |
| `import mcp_types`, packages dropped | 571, 495, 501 | 726, 600, 582 |
| `import mcp_types.methods`, packages dropped | 726, 729, 737 | 890, 885, 924 |
| the same, packages and interpreter dropped (as far as it went) | 817, 835, 833 | 1,065, 1,060, 1,099 |
| `python3 -c pass`, interpreter dropped (as far as it went) | 37, 35, 35 | 67, 66, 68 |

Reading the new packages from the SD card adds about 100 ms. Reading what could be dropped of the interpreter adds 100 to 200 ms more.

**`-X importtime`, top ten by self time** (host; the Flatpak's order is the same, each 10–40% slower):

| `import mcp_types.methods` (502 ms by its own count) | self ms | cumulative ms |
| --- | --- | --- |
| `mcp_types._types` | 147.9 | 318.2 |
| `mcp_types._v2025_11_25` | 95.4 | 95.9 |
| `mcp_types._v2026_07_28` | 86.5 | 86.5 |
| `pydantic_core.core_schema` | 14.4 | 17.9 |
| `mcp_types.jsonrpc` | 12.7 | 12.9 |
| `pydantic.types` | 11.4 | 16.7 |
| `annotated_types` | 7.8 | 7.8 |
| `pydantic._internal._decorators` | 6.8 | 9.8 |
| `pydantic._internal._generate_schema` | 6.1 | 25.0 |
| `pydantic.functional_validators` | 4.3 | 4.3 |

`import mcp_types` alone is 300 ms by its own count, 149 ms of it in `_types`. `import mcp` is 771 ms; beyond `mcp_types` its largest items are `queue`, `mcp.client.extension` and `mcp.shared.auth`. In the Flatpak, `click.core` comes in too. The full tables, Flatpak included, are in the report.

**Tureen's own modules** that `tureen mcp` might need. By mcp-server.md and tureen-cli.md, `tureen mcp` is a bridge from stdio to the daemon. It needs no module of the app as it stands, only a socket client and a way to start `tureen daemon`, and its JSON-RPC module (`src/mcp/jsonrpc.py`) doesn't exist yet. So I measured three things for scale. The host used a copy of `src/` in the scratch folder, so nothing was written into `src/`. The Flatpak used `/app/share/tureen`. None of the three loads Gtk or Adw.

| ms, median of 30 | host | Flatpak |
| --- | --- | --- |
| `gi` with GLib and Gio (if the bridge's socket and child process go through Gio) | 163 | 203 |
| `import tureen.tool_calling` (pulls in jsonschema through `structured`) | 194 | 212 |
| `import tureen.app_context` (the whole runtime: the daemon's start, or the engine run in-process when there is no runtime folder) | 315 | 501 |

## The stand-in `tureen mcp`

Each run started the server as a client would: a child with pipes, no terminal, its own process group. It sent `initialize` (2025-11-25) and `notifications/initialized`, then `tools/list`, then a 2026-07-28 `tools/call` carrying its version and capabilities in `_meta`, and recorded the time from the start to each answer. Every answer was checked: the ids, a `result` in each, `resultType: "complete"` on the last. All 138 sessions were correct: 4 × 31 warm, 12 cold, and 2 in the Ubuntu-versions venv. The answers of the two servers match apart from key order.

| ms from the start | first run | `initialize`: median (p95) | `tools/list` | 2026-07-28 `tools/call` | exit |
| --- | --- | --- | --- | --- | --- |
| host, `json` | 26 | **25** (26) | 26 (26) | 26 (26) | 34 |
| host, `mcp_types` | 466 | **463** (475) | 464 (476) | 465 (477) | 612 |
| Flatpak (`flatpak run`), `json` | 145 | **145** (148) | 145 (148) | 145 (149) | 156 |
| Flatpak (`flatpak run`), `mcp_types` | 750 | **738** (771) | 739 (772) | 740 (773) | 890 |
| host, `json`, packages and interpreter dropped | 52, 50, 51 | | | | |
| host, `mcp_types`, the same | 791, 661, 661 | | | | |
| Flatpak, `json`, packages and runtime Python dropped | 196, 193, 199 | | | | |
| Flatpak, `mcp_types`, the same | 1,050, 1,077, 1,034 | | | | |

Once the first answer is out, the rest follow within 1 to 2 ms in both versions. The cost is all in the start. By its own count the `mcp_types` server spent 446 ms (host) and 603 ms (Flatpak) importing.

## Memory and work per message

Peak RSS (`VmHWM`), MB:

| | host | Flatpak |
| --- | --- | --- |
| bare interpreter | 10.9 | 12.0 |
| `import json` | 12.2 | 13.2 |
| `from pydantic import BaseModel` | 22.1 | 22.3 |
| `import mcp_types` | 34.8 | 36.3 |
| `import mcp_types.methods` | 42.4 | 42.0 |
| `import mcp` | 69.3 | 71.1 |
| stand-in server after the three exchanges, `json` | **12.3** | **13.4** |
| stand-in server after the three exchanges, `mcp_types` | **42.7** | **43.6** |

Per message (µs, median of 5 repeats). The `tools/list` result has 50 tools with input schemas and is 49.6 KB; the `tools/call` result has 40 lines of text plus `structuredContent` and is 3.9 KB.

| | host | Flatpak |
| --- | --- | --- |
| `json`: `tools/list` result, hand checks + `dumps` | 512 | 715 |
| `mcp_types`: `tools/list` result, 2025-11-25 | 984 | 1,350 |
| `mcp_types`: `tools/list` result, 2026-07-28 | 732 | 959 |
| `json`: `tools/call` result | 34 | 47 |
| `mcp_types`: `tools/call` result (either form) | 42–43 | 53 |
| `json`: parse a `tools/call` request | 5.7 | 8.9 |
| `mcp_types`: parse a 2026-07-28 `tools/call` request | 21 | 28 |
| first use of each adapter, once per message kind | 0.1–1.6 ms | 0.1–1.8 ms |

As expected, it doesn't matter. At most it costs half a millisecond per `tools/list`, against a model's turn of seconds. With Ubuntu's pydantic 2.12.5 the figures are 5 to 20% slower than with 2.14.4.

## Maintenance (part 5)

**pydantic-core releases** (from PyPI's upload times): **48 releases in two years, a median of 8 days apart**. pydantic itself had 40, 7 days apart. In each of the last 12 releases, the cp314 wheels for aarch64 and x86_64 were uploaded **within 2 to 3 minutes of the first file**. The one exception: 2.50.3 (2026-11-04) has no x86_64 cp314 wheel, and 2.50.4 followed 11.5 hours later. cp315 wheels have been in every release since 2.48.0 (August 2026), ahead of Python 3.15's release. The two exceptions are 2.46.5, a patch on an older branch, and 2.50.3.

**The waits for wheels when the runtime changed Python:**

| Runtime move | When | pydantic-core's first wheels for that Python (both architectures) | Wait |
| --- | --- | --- | --- |
| to Python 3.13 (Freedesktop 25.08, GNOME 49/50; this machine's GNOME 50 runtime has 3.13) | August–September 2025 | cp313: 2.20.0, 2024-06-25 | **none**: a year earlier |
| to Python 3.14 (Freedesktop 26.08, GNOME 51; released early September 2026) | September 2026 | cp314: 2.35.0, 2025-06-11 | **none**: 15 months earlier |

The runtime versions come from the installed runtimes. The dates come from the [Freedesktop SDK 25.08 announcement](https://discourse.flathub.org/t/freedesktop-sdk-25-08-0-released/10399), [Phoronix on 26.08](https://phoronix.com/news/FreeDesktop-SDK-26.08) and [This Week in GNOME #263](https://thisweek.gnome.org/posts/2026/08/twig-263/), which says GNOME 51 is based on 26.08. I didn't find which Python Freedesktop 24.08 had, so the earlier move is not in the table. For comparison, the other compiled packages in the SDK set behave the same way: cffi's first cp314 wheels came with 2.0.0 on 2025-09-08, and cryptography and rpds-py ship wheels at release. The release histories of Tureen's other compiled packages (lxml, regex, charset-normalizer) were not fetched: their PyPI JSON was not on the download list.

So for the Flatpak the upkeep is a bump in the manifest when pydantic moves, as for rpds-py today. Wheels have never been the thing to wait for.

**Ubuntu's pydantic with `mcp-types`.** These were tested in a venv in the scratch folder with Ubuntu's exact versions from PyPI (pydantic 2.12.5, pydantic-core 2.41.5, typing-extensions 4.15.0, annotated-types 0.7.0, typing-inspection 0.4.2). The deb itself was not installed. With `mcp_types` from **the clone and from PyPI 2.3.0**, the results were the same:

- **all 253 adapters** of every map in `mcp_types.methods` built and produced their JSON schema;
- 12 of 12 checks passed, with **no warnings**: requests of both forms parsed, results of both forms serialised and parsed back, and a 2026-07-28 request without `_meta` refused;
- the stand-in server answered all three requests correctly.

The same check with pydantic 2.14.4 and the clone also passed. So a native install on Ubuntu 26.04 can depend on `python3-pydantic` as packaged. It still needs `mcp-types` from elsewhere.

**Minimum Python.** In the `mcp-types` set: `mcp-types` 2.3.0 needs `>=3.10` (the clone `>=3.11`), and pydantic 2.14.4, pydantic-core 2.50.5, annotated-types 0.8.0 and typing-inspection 0.4.5 need `>=3.10`. In the SDK set: `httpx2`, `httpcore2`, starlette, sse-starlette, python-multipart, pycparser and rpds-py need `>=3.11`, and the rest `>=3.10` or lower. **Nothing needs 3.12.** Ubuntu 26.04 has 3.14, and both GNOME runtimes in use have 3.13 or 3.14.

## Recommendation for D4, and what it means for A6 and A9

**Decided later the same day (2026-11-27):** own code at run time, with `mcp_types` in the tests only, which is the option the last paragraph of this section points at. See [MCP: SDK or own code](../../decisions/mcp-sdk-or-own-code.md#the-decision). The rest of this section is as written before the decision.

**D4: `mcp-types` is light in every way but one.** For the Flatpak it adds 10 MB installed (+14%) and about 2.4 to 3.7 MB of download. It adds one compiled package whose wheels arrive on release day for both architectures, with nothing in Tureen's lock to conflict with. It adds 30 MB of memory and well under a millisecond per message. Ubuntu 26.04 packages a pydantic that works with it. **The one heavy thing is the import: about 0.44 s natively and 0.6 s in the Flatpak before the first answer, on this Pi, warm.** That is about 18 times a `json` server's first answer natively and 5 times in the Flatpak, where `flatpak run` already costs 145 ms. Whether that is too much is the budget you deferred. The comparisons to set it against: Tureen's own runtime takes 0.3 s (host) and 0.5 s (Flatpak) to import, and a client waits for `tureen mcp` once per session.

**Is it light enough to build the transports on?** Yes, if the import happens in the daemon. The plans already make the daemon long-lived and make `tureen mcp` a relay to it. If the bridge passes lines through and the daemon parses them with `mcp_types`, the import is paid once per daemon start, not on every client connection. That puts it inside D5's figure, beside the 0.3 to 0.5 s the runtime already takes. If instead the bridge must parse, for example to answer `initialize` before the daemon is up, the whole cost lands on every `tureen mcp` start. The client side lives in the engine, so its import is paid once there too. **This is the design choice D4 points at:** parse in the daemon, keep the bridge to `json` and a socket. It is my reading of the plans, not something measured; neither a bridge nor a daemon exists to measure.

**MC1 (the server and the client deciding separately).** D4 gives no reason to split them. If both parse in the daemon, the start-up difference MC1's table lists ("start-up matters: yes / less") mostly goes away, and both pay the same one-time import. MC1 can still be decided on its other rows (protocol surface, OAuth, who is on the other end), but weight doesn't separate the two.

**A native install on Ubuntu 26.04** can rely on the distribution's pydantic, pydantic-core, annotated-types and typing-inspection; the exact versions were tested. Two things to know. `mcp-types` isn't packaged, so Meson would have to vendor it (pure Python, MIT, 0.36 MB) or require pip. And the deb brings `python3-email-validator` with it. Mixing in the newest pydantic from PyPI would not work against Ubuntu's typing-extensions 4.15.

**Python 3.11 as the minimum survives**, for `mcp-types`, pydantic and the full SDK. The clone has just dropped 3.10, which suggests the next `mcp-types` will need 3.11. That is still within Tureen's minimum.

**The full SDK for the client** costs a different order: 22 new packages, three of them compiled (pydantic-core, cryptography, cffi). That is 37 MB in the Flatpak (+53%) and about 8 to 13 MB of download, 1.1 s (host) to 1.35 s (Flatpak) to import, and 70 MB of memory. Its import, like `mcp-types`', would be paid in the engine once. So for the client the cost is not start-up but **size and the number of packages** to keep current: 22 packages, many releasing weekly (`httpx2`, starlette and `mcp` itself about every 6 to 7 days). On top of that come MC3's second HTTP stack and MC4's asyncio bridge, which D4 didn't measure. Measured this way, the "SDK for the client" option costs about four times `mcp-types` in installed size, and about twice its import time.

**Not measured, but D4 suggests it:** MC5's fifth option, own code at run time with `mcp_types` as the judge in the tests, would avoid the import entirely. The `ttlMs` slip shows its value, since `mcp_types` caught at once what the hand-written checks missed. Its cost is having pydantic available in the test environment, for which the Flatpak build would need the wheels (MC5's caveat).

## What could not be measured, and why

- **Another machine.** Everything rests on one Raspberry Pi 5 with an SD card. x86_64 was covered only by wheel availability and wheel sizes from PyPI. A faster CPU would shrink the import times roughly in proportion; nothing here says by how much.
- **A true cold start.** Without root the interpreter's own files couldn't be evicted: pages other processes have mapped stay resident (85–100%). The cold figures are for the new packages only, and a first start after a reboot would be slower by an unknown amount. `drop_caches` was not used.
- **A real store download.** The only remote is the flatpak-builder cache, which is uncompressed, so the compressed-size estimate couldn't be checked against a download. An exact figure needs the build described under Size. That is waiting for you.
- **`tureen mcp` and the daemon themselves.** Neither exists. The stand-in measures a stdio server that parses in-process. A bridge that relays to a daemon would be closer to the `json` figure plus the daemon's start (D5). Neither the bridge with Gio plus a socket nor the daemon's start with `mcp_types` loaded was measured as a whole.
- **The SDK's own tests against Ubuntu's pydantic.** They need pytest, which is not on the download list. The compatibility check instead built every adapter and round-tripped both forms.
- **The deb packages themselves.** No deb was installed. The same versions came from PyPI, and Ubuntu's patches, if any, weren't tested.
- **Release histories of Tureen's other compiled packages** (lxml, regex, charset-normalizer). Their PyPI JSON was not on the list of allowed downloads.
- **Which Python Freedesktop 24.08 had**, and so the GNOME 47/48 move. Not found in the sources searched.
- **What clients tolerate.** How long Claude Desktop, VS Code and others wait for a stdio server before giving up was not looked up. That belongs with E3.
