I want you to run an experiment, not build a feature. Nothing in the Tureen app
(src/) is to be changed, and nothing committed.

## Background

Tureen is planning an OS agent whose `shell` tool runs commands a model asks
for. The plan leans towards running those commands inside a bubblewrap sandbox,
as Codex does, and asking the user only when a command needs to leave it. The
plans are in docs/new-features/ (a separate private git repo; I commit there
myself). Read these first:

- docs/new-features/open-questions-before-development.md, entries D2, A7, A8
- docs/new-features/os-agent-computer-tools-use.md, sections "Containment and
  approval", "Commands" and "Flatpak options"
- docs/new-features/architecture.md, section "Policy", and in "Process model"
  the point that the approval channel must be out of the agent's reach
- docs/new-features/references.md, the rows on Codex's sandbox. If the Codex
  checkout it names is still on disk, read linux-sandbox/README.md and
  linux-sandbox/src/bwrap.rs for the exact bubblewrap arguments it uses. If it
  isn't, say so and work from the plan's description; do not clone it again
  without asking.

D2 asks: does a bubblewrap sandbox start on the systems Tureen targets, and is
it a usable boundary once started? Ubuntu has restricted unprivileged user
namespaces through AppArmor since 24.04, and nobody has checked what that does
on 26.04. The answer decides A7 (contain, or ask by rule) and bears on A8
(Flatpak) and A1 (how safe a daemon is).

This machine is a target system: Ubuntu 26.04 on a Raspberry Pi (aarch64),
GNOME 50. It is also my desktop. See "Rules" below before running anything.

## What to measure

Write a standalone Python script (standard library only), d2.py, that runs
every check below, records each command, exit code, stdout and stderr to a
JSONL file, and can print the report tables from that file alone. Start
commands the way Tureen would: a child process with no terminal and no input,
in its own process group, with a time limit.

Part 1: the facts of the machine. Record, without changing any of them:
- distribution, kernel, architecture, GNOME and Python versions;
- whether bwrap is installed, its version, its path, which package owns it,
  and whether it is setuid;
- the sysctls that govern this: kernel.unprivileged_userns_clone,
  kernel.apparmor_restrict_unprivileged_userns,
  kernel.apparmor_restrict_unprivileged_unconfined, user.max_user_namespaces,
  and any other the kernel documents for it;
- the AppArmor profiles that mention bwrap or userns (names and files under
  /etc/apparmor.d/), and what they allow, in a sentence each;
- which security modules are active (/sys/kernel/security/lsm) and the
  Landlock version, if any;
- whether podman, toolbox, distrobox, systemd-run or firejail are installed.
  Only whether they are there. Install nothing.

Part 2: does it start? Run `bwrap ... true` in each of these ways and record
which work and the exact error of those that don't:
1. The system's bwrap, started from the system's python3.
2. The same, started from a Python that is not the system's: a venv, and a
   copy of the interpreter in another folder. A native Tureen install runs
   from /usr/local, and AppArmor rules go by path.
3. A copy of the bwrap binary in another folder. Codex ships its own bwrap; I
   need to know whether a bundled one is treated differently from the
   system's.
4. A user namespace made with no bwrap at all (`unshare --user`, and
   os.unshare if this Python has it).
5. From inside a sandbox that is already running (bwrap inside bwrap), since
   tools the agent runs may make their own.
6. From inside the Tureen Flatpak, if the development build in your memory
   notes is there (`flatpak build`). The plan says bubblewrap can't be started
   from inside it. Confirm or correct that in one check; the wider Flatpak
   question is D3 and is not part of this.
Where a start is refused, find the refusal in the kernel or audit log if you
can read it without sudo. If you can't, give me the one command to run and
carry on without it.

Part 3: is it a boundary? Use the profile the plan describes: the whole system
read-only, one working folder writable, `.git` inside it read-only, /tmp and
/dev and /proc fresh, new user, process and network namespaces, new session,
die with parent. Inside it, check and record each of these as held or not:
- writing inside the working folder works; writing anywhere else fails;
- `.git` in the working folder can't be written, replaced or renamed;
- a symbolic link and a hard link in the working folder that point outside it
  don't give a way to write outside;
- the network is off: no route, no DNS, and a connection to a listener on this
  machine's loopback outside the sandbox fails;
- the user's session bus, the Wayland socket, the keyring and the files under
  /run/user/ can't be reached. This is the approval-channel question: if the
  run-time folder is visible, a command could talk to Tureen or to a future
  daemon. Say exactly what is visible by default and which arguments hide it;
- processes outside can't be seen or signalled;
- what can be *read*. The whole system read-only means ~/.ssh, browser
  profiles and ~/.config are readable. Record that plainly, and test a second
  profile that hides the home folder except the working folder: does a normal
  command still work with it?
- typing into the parent's terminal (TIOCSTI) is refused.
Then the things the profile might break:
- ordinary commands in a real project: `git status`, `git diff`, `python3 -c`,
  `python3 -m pytest --version` if there is one, a compiler if there is one,
  `ls`, `grep`, `find`. Use a throwaway copy of a small folder, not the Tureen
  checkout itself;
- commands that need the network (`git fetch`, `pip download`, `curl`): record
  the exit code and the message of each. The plan says telling "the sandbox
  refused" from "the command failed" is a guess from the output. I want the
  table that guess would be made from: for each kind of refusal (write to a
  read-only path, network, a missing device, a nested sandbox), the exit code
  and the text;
- stopping: a command that starts children and sleeps. Kill the process group
  at the time limit and confirm nothing is left, inside or outside.

Part 4: cost. Time `bwrap ... true` against plain `true`, 200 runs each, and
report the median and the worst. Every `shell` call would pay this.

Part 5: the start-up check. The plan says Tureen tests at start-up whether the
sandbox works, and never weakens silently. From what parts 1 to 3 found,
propose that check: the one command, how long it takes, and how to tell the
causes of failure apart (bwrap missing; user namespaces off; AppArmor refusing
this path; something else), each with the sentence Tureen would show.

## Rules

- No sudo. Change no sysctl, no AppArmor profile, no system file. Install and
  remove nothing. If something needs root to answer, write the exact command,
  say what it does and what it would change, and wait for me.
- If bwrap isn't installed, stop after part 1 and tell me.
- Every "can it write outside" test aims at a canary folder you made in your
  scratch folder, never at a real file. Every test that is expected to fail
  must be harmless if it succeeds.
- Nothing heavy. This machine has 15 GB of memory and my desktop session runs
  on it; a memory spike has killed the session before. No model is loaded and
  no build is started.
- Start with part 1 and one check from part 2, show me the output format, then
  run the rest without waiting for me.
- This is one machine. When it is done and written up, list what you would
  want measured on others (Ubuntu 24.04, Fedora, Debian, Arch, an x86 machine)
  and ask me which I have. The script must run unchanged on those, so I can
  take it there myself: no path, user name or architecture written into it.

## What I want back

Put everything in docs/new-features/experiments/d2/: the script, the raw JSONL
(one file per machine, named for the machine's distribution and architecture),
and a results.md with
- the facts of the machine as a table;
- a table of the six ways of starting, each "starts" or the exact error;
- the boundary checks as a table: held, not held, or held only with an extra
  argument (name it);
- the bubblewrap command line you would give Tureen, argument by argument,
  with a sentence on what each is for, and where it differs from Codex's;
- the refusal table from part 3 and the cost from part 4;
- the proposed start-up check;
- a plain recommendation for D2 and what it means for A7: can Tureen rely on
  bubblewrap on Ubuntu 26.04 as installed, with no step by the user? If not,
  what is the least the user or a package must do (an AppArmor profile shipped
  by a .deb, a command to run once), and does that differ for an install under
  /usr/local, a .deb, a snap and the Flatpak? If bubblewrap can't be relied
  on, which of the alternatives found in part 1 is worth a D2b;
- what you could not test and why.
Say plainly where a result rests on one machine. Do not edit the plan
documents; I will fold the results in myself.
