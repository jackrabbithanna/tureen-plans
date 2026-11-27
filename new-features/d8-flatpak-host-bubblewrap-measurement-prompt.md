I want you to run an experiment, not build a feature. Nothing in the Tureen app
(src/) or its Flatpak manifest is to be changed, and nothing committed.

## Background

Tureen's OS agent will run commands. On a native install they run in
bubblewrap with the profile D2 measured and recommended. In the Flatpak, D3
found that `flatpak-spawn --sandbox` is a sound boundary but has the runtime's
few tools and can't be given a folder picked in the file chooser. A8's
remaining branch is host access: the user runs `flatpak override --user
--talk-name=org.freedesktop.Flatpak <app id>`, and Tureen can then start
programs on the host with `flatpak-spawn --host`. The plans treat that branch
as uncontained ("ask by rule"). D8 asks whether it needn't be: can Tureen,
once it has host access, start the **host's** bubblewrap with D2's profile, and
does that profile hold there as it did natively? The plans are in
docs/new-features/ (a separate private git repo; I commit there myself). Read
these first:

- docs/new-features/open-questions-before-development.md, entries A7, A8, C34,
  C35, D2, D3 and D8
- docs/new-features/decisions/containment-and-flatpak.md, all of it (CF1 and
  CF5 hold the row D8 fills in)
- docs/new-features/os-agent-computer-tools-use.md, sections "Containment and
  approval", "What was measured about the sandbox", "Commands" and "Flatpak
  options"
- docs/new-features/experiments/d2/results.md and d2.py: the profile, the
  boundary checks, the refusal and stopping cases, the start-up check
- docs/new-features/experiments/d3/results.md and d3.py: how to run things
  inside the installed Flatpak, the runner's lessons (wait for exit, never for
  end of file; a reaper inside), and the start-up check's form

Copy from d2.py and d3.py what fits; change neither.

What I believe, which you should check rather than take as fact:

- The host has `/usr/bin/bwrap` (bubblewrap 0.11.1, Ubuntu's package), and
  `kernel.apparmor_restrict_unprivileged_userns` is 1, so it works because of
  Ubuntu's AppArmor profile for bwrap. D2 ran it natively; nobody has run it
  started from a Flatpak.
- `flatpak run --talk-name=org.freedesktop.Flatpak` gives host access for that
  one run, with no lasting change. D3 confirmed `--host` is refused without it.
- A command started with `flatpak-spawn --host` is not Tureen's child. It is
  started by `flatpak-session-helper` on the host, with the helper's
  environment rather than Tureen's, and in the host's namespaces.
  flatpak-spawn relays signals through `HostCommandSignal`.
- Paths differ on the two sides. A folder granted with `--filesystem=` has
  the same path in both. A file-chooser folder is under `/run/user/UID/doc/…`
  inside the Flatpak, and on the host it is a different path, the real one.
  The Documents portal (version 5 here) has `GetHostPaths`, which might let
  Tureen find the real path and bind it in the host's bubblewrap. **If so,
  this is the only route found so far that contains commands in a
  file-chooser folder.** That is the most important thing to find out.
- With host access and no `--filesystem=` grant, Tureen's own file tools can't
  see a folder that host commands can (CF3).

Tell me where any of this is wrong.

## What to measure

Write a standalone Python script (standard library only), d8.py, in the form
of d2.py and d3.py: an outer half on the host that sets up and cleans up, and
an inner half run inside the installed Flatpak with `flatpak run
--talk-name=org.freedesktop.Flatpak --command=python3 <app> ...`. Record every
command, exit code, stdout, stderr and time to a JSONL file, and print the
report tables from that file alone. It must run unchanged on another machine:
no path, user name or architecture written into it. Start commands as Tureen
would: no terminal, no input, their own process group, a time limit, and
never a wait for end of file after a kill.

Part 1: the facts.
- The machine, Flatpak, the Flatpak portal and session helper (which program
  serves `org.freedesktop.Flatpak`, its version), bubblewrap on the host, the
  AppArmor setting and whether bwrap's AppArmor profile is loaded, the
  Documents portal version and whether `GetHostPaths` is there.
- What a plain `flatpak-spawn --host` command sees: its parent on the host,
  its namespaces against the host's (`/proc/self/ns/*`), its environment by
  name only (never values; see Rules), its working folder, uid, and whether
  `--env`, `--clear-env`, `--directory`, `--forward-fd` and `--watch-bus` work
  with `--host`. D3 found `--clear-env` broken with `--sandbox` on Flatpak
  1.16.6; is it broken with `--host` too?

Part 2: starting bubblewrap.
1. `flatpak-spawn --host bwrap --version`
2. `flatpak-spawn --host bwrap --ro-bind / / --dev /dev --proc /proc true`
3. D2's recommended profile, in full, running `true`, with the working folder
   a scratch folder of yours, given to the app with `--filesystem=` for that
   run so both sides see it at one path.
4. The same with the working folder **not** granted to the app (host access
   only).
5. Every bwrap failure you can provoke harmlessly (a missing bind source, a
   bad option), with its message and exit code, so the start-up check can
   tell them apart from flatpak-spawn's own failures (D3's list).

Part 3: the working folder.
- A granted folder (`--filesystem=` for the run): bound at its real path,
  writable, `.git` read-only, changes visible to the app at once.
- A folder exported through the document portal, as D3 did (`flatpak
  document-export`, or `AddFull` with the directory flag): can its host path
  be learned from inside the Flatpak (`GetHostPaths`, or anything else), can
  that path be bound into the host's bubblewrap, do writes reach the folder,
  and does the app's own view at `/run/user/UID/doc/…` see them? If the
  portal gives only a FUSE path on the host, does binding the FUSE path work?
- A hard link made before the run, as in D2 and D3, and the remedy C33 names:
  bind each file with more than one link read-only. Try the remedy here; it
  was never tried in D2 or D3.

Part 4: is it a boundary? D2's boundary checks, all of them, with D2's
recommended profile started through `flatpak-spawn --host`, beside D2's
native result check by check: held, not held, or held only with an option
(name it). Add:
- Tureen's own data (`~/.var/app/<id>/…`) must be invisible. It is on the
  host, so only `--tmpfs $HOME` hides it.
- The session bus, the Flatpak portal and `org.freedesktop.Flatpak` itself
  (the host-command service) must be out of reach from inside the bubblewrap.
  If a contained command could reach `org.freedesktop.Flatpak` it could start
  an uncontained one.
- `systemd-run --user`, as in D2.
- The environment the command ends up with, by name.

Part 5: stopping. The case D3 found hard.
- The command `sh -c 'sleep & (sleep &) ; setsid sleep & sleep'` inside the
  bubblewrap. Stop it each way Tureen could: SIGKILL to flatpak-spawn's group;
  SIGTERM and SIGINT to flatpak-spawn (relayed); `--watch-bus`; bwrap's
  `--die-with-parent` (whose parent is that?); and `HostCommandSignal` from
  the connection that made the call, if you can keep one connection (D3
  couldn't with gdbus; a Python script using Gio from the runtime can). Count
  what is left on the host each time.
- A command that ends and leaves a background child: does flatpak-spawn
  return, and does the output pipe close?
- Tureen exits mid-command, with and without `--watch-bus`.
- D3's reaper inside (`timeout -s KILL LIMIT …; kill -KILL -1`), for every
  case above.

Part 6: cost. 100 runs each, as in D2 and D3: `flatpak-spawn --host true`,
and the full profile running `true`. Put D2's 9.7 ms and D3's 163 ms beside
them. Memory and helper processes before, at the peak and after.

Part 7: the start-up check. A check Tureen can run when the user turns
containment on in the Flatpak with host access, which tells apart: no host
access; no bubblewrap on the host; bubblewrap refused (user namespaces, or
AppArmor); a folder that can't be bound; and it works. Exercise every cause
you can reach harmlessly; for the others, give the message the source would
print, and say it wasn't exercised.

## Rules

- No sudo. Install and remove nothing: no Flatpak, runtime, extension or
  package. No `flatpak override`, `flatpak permission-set` or
  `flatpak permission-reset`: nothing that outlasts the run. Host access and
  any `--filesystem=` grant go on the `flatpak run` command line for that run
  only. If a check can't be done without a lasting change, write the exact
  command, what it changes and how to undo it, and wait for me.
- **With host access, everything runs on my real desktop with my rights.**
  Every probe that goes outside bubblewrap is a read of something harmless
  or a check that a path exists. Every "can it write outside" test aims at a
  canary folder you made, never at a real file. Every test expected to fail
  must be harmless if it succeeds. `systemd-run --user` runs only `true`. No
  polkit, no dialog, nothing that shows a window or a notification.
- The installed Tureen has my real data under ~/.var/app/. Don't write to,
  move or delete anything there except a folder you create for this
  experiment, named so it is obviously yours, and removed at the end.
  Checking whether a command can read something means checking that a file
  is visible, not printing its contents. Don't start the Tureen window. Flatpak
  creates `~/.var/app/<id>/sandbox` on any `--sandbox` spawn (D3); if you use
  one and it wasn't there, remove it.
- Document-portal entries you create are removed at the end (`flatpak
  document-unexport`). List the document store before and after and show
  that they match.
- Never record environment values: names only. D3 found tokens in the
  inherited environment. Grep your JSONL for anything that looks like a token
  before you finish.
- Nothing heavy. This machine has 15 GB of memory and my desktop session runs
  on it; a memory spike has killed the session before. No build, no model, no
  download. Disk is short as well (under 9 GB free).
- Leave nothing running. At the end, show that no process you started is left
  on the host.
- Start with part 1 and steps 1 to 3 of part 2, show me the output format,
  then run the rest without waiting for me.

## What I want back

Put everything in docs/new-features/experiments/d8/: the script, the raw JSONL
(named for the machine's distribution and architecture), the report, and a
results.md with
- a short answer at the top, as D2's and D3's have;
- where this prompt was wrong;
- the facts, and what a plain `--host` command sees;
- the table of ways of starting, with every failure and its message;
- the working-folder findings, the file-chooser folder first;
- the boundary checks beside D2's native result, check by check;
- the stopping table, and the runner that follows from it;
- the cost beside D2's and D3's;
- the command line, option by option, as D2's and D3's have, and what differs
  from D2's because it is started from the Flatpak;
- the proposed start-up check, with its messages;
- a plain recommendation for D8 and what it means for A8 and CF1: is the
  host-access branch contained with the host's tools, or does it stay "ask by
  rule"? Does it reach file-chooser folders, which D3's route can't? What
  does it mean that the user must grant host access first, so that Tureen
  itself, and anything that misuses Tureen, has the host whether or not
  commands are contained? Does it change which of the six Flatpak options the
  plans lean to;
- what you could not test and why.
Say plainly where a result rests on this one machine or one version of
Flatpak or bubblewrap. Do not edit the plan documents; I will fold the
results in myself.
