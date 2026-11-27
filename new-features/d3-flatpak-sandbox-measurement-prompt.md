I want you to run an experiment, not build a feature. Nothing in the Tureen app
(src/) or its Flatpak manifest is to be changed, and nothing committed.

## Background

Tureen is planning an OS agent whose `shell` tool runs commands a model asks
for, inside a sandbox where one is available. D2 showed that on a native
install bubblewrap gives that sandbox, and that inside the Flatpak bubblewrap
can't be started at all. The plans are in docs/new-features/ (a separate
private git repo; I commit there myself). Read these first:

- docs/new-features/open-questions-before-development.md, entries D3, A7, A8
- docs/new-features/os-agent-computer-tools-use.md, sections "Containment and
  approval" (with "What was measured about the sandbox"), "Commands" and
  "Flatpak options"
- docs/new-features/experiments/d2/results.md, all of it, and d2.py. D3 asks
  the same questions of a different sandbox, so reuse d2.py's checks and its
  way of recording wherever they fit. Don't change d2.py; copy what you need.

D3 asks: from inside the Tureen Flatpak, does `flatpak-spawn --sandbox` give
an inner sandbox that could contain the agent's commands? The published
Flatpak has network, display and GPU access and nothing else. If the answer is
yes, the Flatpak can offer containment without host access. If no, the choice
for the Flatpak (A8) is between host access and no real `shell` at all.

Three questions decide whether it is usable, and I don't know the answer to
any of them. Don't take my descriptions below as facts about how it works:
read `man flatpak-spawn` (the host's and the runtime's may differ; record
both versions and the options each lists) and the documentation of the portal
it calls, org.freedesktop.portal.Flatpak, before you start, and tell me where
this prompt is wrong.

1. **Can a folder the user chose be made writable inside it?** The inner
   sandbox exposes folders by name from the app's own data folder, and perhaps
   by path. A working folder reaches the Flatpak through the file chooser and
   appears under /run/user/UID/doc/. Can that be passed in, writable, and at
   what path does the command see it?
2. **What is inside it?** The agent needs a shell and tools. The inner sandbox
   has the GNOME runtime, not the host's programs. What can it actually run?
3. **Is it a boundary?** The D2 checks: writes, network, sockets, the session
   bus, processes, reading the app's own data (Tureen's database and settings
   are there), stopping.

This machine is a target system (Ubuntu 26.04, aarch64, GNOME 50) and my
desktop. The Tureen Flatpak is installed for the user, branch master. See
"Rules" before running anything.

## What to measure

Write a standalone Python script (standard library only), d3.py. It has two
halves: an outer part that runs on the host and starts the Flatpak, and an
inner part that runs inside it and calls flatpak-spawn. Record every command,
exit code, stdout and stderr to a JSONL file, and print the report tables from
that file alone. Start commands as Tureen would: a child with no terminal and
no input, in its own process group, with a time limit, and never waiting for
end of file after a kill (D2 found that hangs).

Part 1: the facts.
- Flatpak's version on the host; the runtime and its version; the version of
  flatpak-spawn inside the runtime and the options it lists; the version of
  the Flatpak portal (xdg-desktop-portal and the org.freedesktop.portal.Flatpak
  interface, and its `supports` property if it has one).
- The installed Tureen Flatpak's permissions as they are (`flatpak info
  --show-permissions`), and any override already set for it. Change neither.
- What a process inside the Flatpak sees before any inner sandbox: the home
  folder, /run/user, the session bus (filtered or not, and what it may talk
  to), which programs are on PATH. This is the baseline the inner sandbox is
  compared against, and it is also what option 3 of the plan ("sandbox only")
  would give the agent.

Part 2: does it start, and how? From inside the installed Flatpak, started
with its real permissions (`flatpak run --command=...`; a `flatpak build`
environment is not an installed app and may not reach the portal at all, so
check whether it does and say so):
1. `flatpak-spawn --sandbox true`.
2. The same with `--no-network`.
3. With each way of exposing a folder the installed version offers, read-only
   and writable.
4. With each `--sandbox-flag` it offers. Which of them would reopen something
   the agent shouldn't have (the display, the session bus)?
5. With `--directory`, `--env`, `--clear-env`, `--forward-fd`, `--watch-bus`.
   Tureen needs the working folder set, a clean environment, the output
   captured and the child ended when Tureen ends.
6. Without `--sandbox`: plain `flatpak-spawn` starts another copy of the app's
   own sandbox. Record what that is, for comparison.
7. `flatpak-spawn --host true`, which should be refused with the permissions
   as published. Confirm that it is, and record the message, since Tureen must
   tell "host access not granted" from other failures.
Where a start is refused, record the exact error and what the portal logged
(`journalctl --user`, if readable without sudo).

Part 3: the working folder. This is the question most likely to sink it.
- A folder under the app's data folder, exposed by name: writable inside? At
  what path?
- A folder outside the app's data folder that the app has been given. Try the
  ways a real user's folder would arrive, without changing the installed
  app's permissions: `flatpak run --filesystem=<canary folder>` for one run,
  and the document portal (`flatpak documents`, `flatpak document-export` of a
  canary folder, if this Flatpak version exports folders). For each: can the
  inner sandbox be given it, writable? Does the command see it at its real
  path, at a /run/user/UID/doc/ path, or somewhere else? Do changes made
  inside appear on the host at once?
- A git project in that folder: do `git status` and `git diff` work at the
  path the command sees? Git records absolute paths in places (worktrees,
  `safe.directory`, ownership checks).
- Protecting `.git` inside the working folder, or any path inside a writable
  folder: is there any way to make part of an exposed folder read-only? D2's
  profile depends on that.

Part 4: what can run. Inside the inner sandbox, record which of these exist
and work: sh, bash, coreutils, grep, find, sed, awk, git, python3 (and which
modules: can it import what the runtime ships?), cc or gcc, make, meson,
ninja, pip, node, npm, cargo, curl, ssh. The runtime (Platform) has far fewer
tools than the Sdk; say which one the inner sandbox gets. Then: is there any
way to give it more without host access (the Sdk as the app's runtime, an
extension, tools the app itself ships under /app)? Only what the documentation
says and what can be checked with what is installed. Build nothing.

Part 5: is it a boundary? Run D2's checks inside the inner sandbox, with a
working folder exposed writable, and report them in D2's table form so the two
can be read side by side:
- writes outside the exposed folder; a private /tmp;
- the network, with and without `--no-network`: routes, DNS, a listener on the
  host's loopback, abstract sockets;
- every Unix socket visible (D2's count); the session bus, the system bus,
  Wayland, the keyring, and whether a real call on the session bus succeeds.
  Can the command reach the Flatpak portal itself and spawn another process
  with more than it has? Can it call `flatpak-spawn` again?
- the app's own data: can the command read or write Tureen's database, its
  settings, anything under ~/.var/app/<id>/ that it wasn't given? This is the
  approval-channel question for the Flatpak;
- what of the user's home is readable (it should be nothing; confirm);
- processes outside it: visible, signallable?
- symbolic links and hard links in the working folder that point outside it,
  made before the run and made inside it;
- stopping: D2's command that starts children, one with setsid, and sleeps.
  Kill at the time limit. Is anything left, inside the outer Flatpak or on the
  host? What actually has to be killed: the flatpak-spawn process, or
  something the portal started that is not its child? Does `--watch-bus` end
  it when the caller goes away?
- the refusal table: for each kind of refusal (read-only path, network,
  missing program, hidden path, a nested sandbox), the exit code and the last
  line of stderr. Also what exit code and message flatpak-spawn itself gives
  when the portal fails, as distinct from the command failing.

Part 6: cost. Time `flatpak-spawn --sandbox true` against plain `true` inside
the Flatpak, 100 runs each: median, p95 and worst. D2's bubblewrap cost 9.7 ms
median here. Watch memory while it runs; if each spawn starts helper
processes (a bus proxy, for instance), count them and check they go away.

Part 7: the start-up check. Propose the one command Tureen would run inside
the Flatpak at start-up to learn whether the inner sandbox works, how long it
takes, and how to tell the causes of failure apart (portal missing or too old;
the option not supported; refused; something else), each with the sentence
Tureen would show. Follow D2's form.

## Rules

- No sudo. Install and remove nothing: no Flatpak, runtime, extension or
  package. No `flatpak override`, `flatpak permission-set` or
  `flatpak permission-reset`: nothing that outlasts the run. Extra permissions
  for one run go on the `flatpak run` command line. If a check can't be done
  without a lasting change, write the exact command, what it changes and how
  to undo it, and wait for me.
- The installed Tureen has my real data under ~/.var/app/. Don't write to,
  move or delete anything there except a folder you create for this
  experiment, named so it is obviously yours, and removed at the end. Reading
  to see whether the inner sandbox *can* read it means checking that a file is
  visible, not printing its contents. Don't start the Tureen window.
- Document-portal entries you create are removed at the end
  (`flatpak document-unexport`). List the document store before and after and
  show that they match.
- Every "can it write outside" test aims at a canary folder you made, never at
  a real file. Every test expected to fail must be harmless if it succeeds.
- Nothing heavy. This machine has 15 GB of memory and my desktop session runs
  on it; a memory spike has killed the session before. No build, no model, no
  download. Disk is short as well (under 9 GB free).
- Start with part 1 and the first check of part 2, show me the output format,
  then run the rest without waiting for me.
- The script must run unchanged on another machine with the Tureen Flatpak
  installed: no path, user name or architecture written into it.

## What I want back

Put everything in docs/new-features/experiments/d3/: the script, the raw JSONL
(named for the machine's distribution and architecture), and a results.md with
- a short answer at the top, as D2's has;
- where this prompt was wrong about how flatpak-spawn or the portal works;
- the facts as a table, and the baseline of what the Flatpak itself sees;
- the table of ways of starting, each "starts" or the exact error;
- the working-folder findings: what can be exposed, writable or not, at what
  path, and whether part of it can be protected;
- the table of what can run;
- the boundary checks beside D2's results for the recommended bubblewrap
  profile, check by check: held, not held, held only with an option (name it);
- the refusal table, the stopping result and the cost;
- the flatpak-spawn command line you would give Tureen, option by option, with
  a sentence on what each is for;
- the proposed start-up check;
- a plain recommendation for D3 and what it means for A8. Of the six Flatpak
  options in the plan, which does this support or rule out? Is the inner
  sandbox good enough to be the Flatpak's containment: for file edits only,
  for commands as well, or for neither? If commands can run but few tools
  exist, say what an agent could usefully do there and what it couldn't. If it
  is not good enough, is Landlock from inside the Flatpak worth its own
  experiment (D2's results say why it is the one alternative left)? Check only
  whether the landlock system calls are allowed inside the Flatpak; don't
  build a sandbox on them;
- what you could not test and why.
Say plainly where a result rests on one machine or one Flatpak version. Do not
edit the plan documents; I will fold the results in myself.
