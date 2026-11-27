I want you to run an experiment, not build a feature. Nothing in the Tureen app
(src/), its Flatpak manifest, pyproject.toml or requirements.lock is to be
changed, and nothing committed.

## Background

Tureen will speak MCP as a server (`tureen mcp`, started by a client over
stdio) and as a client. A6 asks whether that goes through the official Python
SDK, through our own code, or through our own transports built on the SDK's
message types, which are a separate package, `mcp-types`, needing only
pydantic. A9 asks what new dependencies cost and whether Python 3.11 stays the
minimum. D4 is the measurement both are waiting on: what `mcp-types` and
pydantic weigh. The plans are in docs/new-features/ (a separate private git
repo; I commit there myself). Read these first:

- docs/new-features/open-questions-before-development.md, entries A6, A9, D4
  and E3
- docs/new-features/decisions/mcp-sdk-or-own-code.md, all of it (MC2 is the
  part D4 answers)
- docs/new-features/architecture.md, section "MCP SDK or own JSON-RPC"
- docs/new-features/mcp-server.md, sections on the protocol and on how
  `tureen mcp` starts, and docs/new-features/tureen-cli.md, "How it starts"
- docs/new-features/references.md, the MCP rows
- docs/new-features/experiments/d2/results.md and d3/results.md, for the form
  I want results in. d3.py shows how to run things inside the installed
  Flatpak (`flatpak run --command=python3 ...`); copy what fits, change
  neither.

The SDK is cloned read-only at ~/repos/mcp-python-sdk (v2.3.0-20-g77001c96,
2026-11-05); `mcp-types` is src/mcp-types there. Don't change, check out or
build in that clone.

D4 asks: on the slowest machine Tureen supports (this one), how much do
`mcp-types` and pydantic add to the start of `tureen mcp`, to memory, and to
the Flatpak and a native install? What I believe, which you should check
rather than take as fact:

- `mcp-types` is pure Python, about 10,000 lines, with both protocol forms
  (`_v2025_11_25`, `_v2026_07_28`), requires Python 3.11 or later, pydantic
  2.12 or later and typing-extensions 4.13 or later. Whether it is published
  on PyPI, and at which version, I don't know.
- pydantic needs pydantic-core, which is compiled (Rust). It builds its
  models when a module defining them is imported.
- Ubuntu 26.04 offers python3-pydantic 2.12.5 and python3-pydantic-core
  2.41.5 (`apt-cache policy`, not installed), and no MCP package.
- Neither GNOME runtime ships pydantic. Tureen's Flatpak already ships five
  compiled wheels for two architectures (MC2).
- The full SDK (`mcp`) has about 17 required packages. It is a different
  order of cost, measured here only for comparison.

Tell me where any of this is wrong.

## Budget

[I will fill this in before you start: the start-up time for `tureen mcp`
that is too much, and the extra installed size that is too much. If it is
still empty when you read this, ask me before measuring, and don't invent
one.]

## What to measure

Write a standalone Python script (standard library only), d4.py, in the form
of d2.py and d3.py: record every command, exit code, stdout, stderr and time
to a JSONL file, and print the report tables from that file alone. It must
run unchanged on another machine: no path, user name or architecture written
into it. Measure in two places: the host's Python (a native install) and the
installed Tureen Flatpak's Python (the runtime's), since the Flatpak is the
one users get from a store. Inside the Flatpak, make the packages visible for
one run only (`flatpak run --filesystem=<scratch>:ro --env=PYTHONPATH=...`);
no override.

Part 1: the facts.
- Host Python, the Flatpak runtime and its Python, the machine (CPU, memory,
  storage type: an SD card is slow to read, which matters for cold starts).
- For `mcp-types`, pydantic, pydantic-core, typing-extensions and their
  dependencies: the version installed, its `Requires-Python`, its licence,
  whether it is pure Python or compiled, and for compiled ones which wheels
  PyPI has (cp311 to cp314; aarch64 and x86_64; manylinux tags against the
  runtime's glibc). Is `mcp-types` on PyPI, and does its version match the
  clone? If it isn't, use the clone's source directly and say so.
- What Ubuntu 26.04 packages (apt-cache policy and show, read only): pydantic,
  pydantic-core, typing-extensions, annotated-types, typing-inspection, and
  anything named mcp. Do the packaged versions meet what `mcp-types` needs?
- Whether each runtime (Platform and Sdk, 50 and 51) already has any of these.
- Does pydantic conflict with anything Tureen already pins
  (requirements.lock), typing-extensions in particular?

Part 2: size.
- Wheel sizes, installed sizes (`du` of what `pip install --target` puts in
  place, with and without `__pycache__`), and the number of files, for:
  `mcp-types` alone, pydantic plus pydantic-core, the two together, and the
  full `mcp` SDK with all its required dependencies.
- For scale: the same figures for what Tureen already ships (from the
  installed Flatpak's /app, the Python packages it contains, and their total).
- What the Flatpak would add. Don't build the Flatpak. Estimate from the
  installed size, and say how a Flatpak's download and disk size relate to it
  (OSTree stores files compressed; a file shared with another app is stored
  once). If an exact figure would need a build, write the command and what it
  costs in disk and time, and wait for me.

Part 3: start-up. This is the number A6 turns on. Each measured 30 times, with
the `.pyc` files already written (as a Flatpak and a distribution package
ship them), plus the first run after writing them, reporting median, p95,
worst and the first run:
- the bare interpreter (`python3 -c pass`, and `-I -S`), as the floor;
- `import json`, and `import jsonschema` (Tureen already imports it), for
  scale;
- `import pydantic`; `import mcp_types`; importing each protocol-form module
  on its own, if they can be imported separately; and `import mcp` (the full
  SDK);
- `python3 -X importtime` for `mcp_types`, kept in the JSONL, with the ten
  most expensive imports in the report;
- a stand-in for `tureen mcp`: a small stdio server written for the
  experiment in two versions, one with `json` and hand-written checks, one
  that parses and builds every message with `mcp_types`. Start it as a client
  would (a child with pipes, no terminal), send an old-form `initialize`, then
  `tools/list`, then a 2026-07-28-form request, and time from start to each
  answer. Run it on the host and through `flatpak run` (the way a client
  would start the Flatpak's `tureen mcp`). Time a bare `flatpak run
  --command=python3 <app> -c pass` too, since that may dwarf the rest;
- whether Tureen's own modules that `tureen mcp` would need can be imported
  without GTK, and what they cost. Which modules those are is your reading of
  mcp-server.md and tureen-cli.md; say which you chose. Skip this if it needs
  the app's code changed.

Cold starts: also measure one start with the page cache dropped for just these
files, if that can be done without root (for instance
`os.posix_fadvise(POSIX_FADV_DONTNEED)` on each file). If it can't, say so and
don't use `drop_caches`.

Part 4: memory and work per message.
- Peak RSS of each stand-in server after the three exchanges, and of a bare
  interpreter that has imported `mcp_types`.
- Time to validate and serialise a realistic `tools/list` result (50 tools
  with input schemas) and a `tools/call` result, with `mcp_types` and with
  `json` plus hand checks. Only to know whether it matters; I expect it
  doesn't.

Part 5: what pydantic costs the project, beyond the numbers. Look these up;
don't guess:
- How often pydantic-core releases, whether each release has cp314 wheels for
  both architectures on release day, and how long the last few GNOME runtime
  Python updates waited for wheels (the runtime moving to a new Python means
  new wheels for every compiled package; MC2).
- Whether pydantic 2.12 (Ubuntu's) works with the `mcp-types` in the clone,
  so a native install could use the distribution's package. Test it in a venv
  with that exact version from PyPI; don't install the deb.
- The minimum Python of each package, for A9.

## Rules

- Downloads are allowed for this one, and only these: wheels (no sdists;
  nothing is to be built) from PyPI for `mcp-types`, pydantic, pydantic-core,
  their dependencies, and the full `mcp` SDK with its dependencies, plus PyPI's
  JSON metadata for them. Record each file's URL, size and sha256. Put them in
  a scratch folder outside the repo, keep scripts in a different folder, and
  remove the scratch folder at the end. If something needs a download
  not on that list, ask.
- Install nothing on the system or in the user's site-packages: use
  `pip install --target` or a venv in the scratch folder, with `--no-index
  --find-links` against the downloaded wheels. No sudo, no apt install. No
  `flatpak override`, `flatpak install` or update. Extra access for one run
  goes on the `flatpak run` command line.
- The installed Tureen has my real data under ~/.var/app/. Don't touch it.
  Don't start the Tureen window. Every `flatpak run` uses `--command=`.
- Nothing heavy: this machine has 15 GB of memory and my desktop session runs
  on it, and under 9 GB of disk is free. Don't build the Flatpak or any wheel.
  Keep the scratch folder well under 1 GB, and say how big it got.
- The desktop stays in use while you measure, so record the machine's load
  during each timing series, and repeat any series whose spread suggests it
  was disturbed.
- Start with part 1 and the bare-interpreter and `import mcp_types` timings
  from part 3, show me the output format, then run the rest without waiting.

## What I want back

Put everything in docs/new-features/experiments/d4/: the script, the stand-in
servers, the raw JSONL (named for the machine's distribution and
architecture), the report, and a results.md with
- a short answer at the top, as D2's and D3's have, against the budget above;
- where this prompt was wrong;
- the facts as a table: versions, Python minimums, licences, pure or
  compiled, wheels available, what Ubuntu 26.04 and the runtimes package;
- the size table, with what Tureen ships now beside it, and the Flatpak
  estimate with how it was made;
- the start-up table, host and Flatpak, with the floor (bare interpreter,
  bare `flatpak run`) beside it, and the top of `-X importtime`;
- the stand-in server's time to first answer in both versions, host and
  Flatpak;
- memory and per-message cost;
- the maintenance findings from part 5;
- a plain recommendation for D4 and what it means for A6 and A9: is
  `mcp-types` light enough to build the server's and the client's transports
  on? Does it change MC1 (the server and the client deciding separately)? Can
  a native install on Ubuntu 26.04 rely on the distribution's pydantic? Does
  Python 3.11 as the minimum survive? What does the full SDK's figure say
  about the "SDK for the client" option;
- what you could not measure and why.
Say plainly where a result rests on this one machine (a Raspberry Pi with an
SD card) or on one version of a package. Do not edit the plan documents; I
will fold the results in myself.
