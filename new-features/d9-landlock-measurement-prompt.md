I want you to run an experiment, not build a feature. Nothing in the Tureen app
(src/) or its Flatpak manifest is to be changed, and nothing committed.

## Background

Tureen's OS agent will run commands, contained where a sandbox works. D2
measured bubblewrap on a native install; D3 measured `flatpak-spawn
--sandbox` in the Flatpak. Two gaps are left, and Landlock is the one idea
for both:

1. **File-chooser folders in the Flatpak without host access.** D3 found the
   inner sandbox can't be given a folder picked in the file chooser: the
   document-portal folder is dropped. D8 found a route that does reach it:
   with host access, the folder's real path (from `GetHostPaths` or the
   `user.document-portal.host-path` attribute) bound into the host's
   bubblewrap. But that needs the user to give Tureen the whole host. Without
   host access, Tureen's own process, in the app's sandbox, can still see the
   folder. Could a command run there, beside Tureen, be confined with
   Landlock to that one folder, so that a user who grants nothing still gets
   contained commands in the folder they picked?
2. **Where bubblewrap can't start** on a native install (user namespaces off,
   AppArmor refusing, no bwrap). Today the plan falls back to "ask by rule".
   Could Landlock give a weaker but real boundary instead?

D3 found the Landlock calls allowed inside the Flatpak and inside the inner
sandbox (ABI 8). D9 asks whether they are enough. The plans are in
docs/new-features/ (a separate private git repo; I commit there myself). Read
these first:

- docs/new-features/open-questions-before-development.md, entries A7, A8, C34,
  C35, D2, D3 and D9
- docs/new-features/decisions/containment-and-flatpak.md, all of it (CF2 and
  CF7 hold the questions D9 answers)
- docs/new-features/os-agent-computer-tools-use.md, sections "Containment and
  approval" and "What was measured about the sandbox"
- docs/new-features/experiments/d2/results.md and d2.py, and
  experiments/d3/results.md and d3.py: the boundary checks, the refusal and
  stopping cases, the start-up checks, and in D3 the Landlock paragraph of the
  recommendation and the baseline of what the app's own sandbox sees
- docs/new-features/experiments/d8/results.md: the host-access route, what it
  reaches and what it costs, the stopping results for uncontained host
  commands, and "An accident" at the top

Copy from d2.py and d3.py what fits; change neither.

What I believe, which you should check rather than take as fact:

- Landlock is an allow-list. A ruleset names the kinds of access it handles;
  everything of those kinds is then denied except beneath paths given a rule.
  So "everything except Tureen's data folder" can't be said directly: the
  command gets read access to a list of paths that leaves that folder out.
- The kernel here (7.0) has ABI 8. From `/usr/include/linux/landlock.h`:
  filesystem rights up to `IOCTL_DEV` (ABI 5), TCP bind and connect (ABI 4),
  scoping of abstract Unix sockets and of signals (ABI 6), logging flags
  (ABI 7), and `LANDLOCK_RESTRICT_SELF_TSYNC` (ABI 8). **No right covers
  connecting to a Unix socket on the filesystem.** `MAKE_SOCK` covers creating
  one, not connecting. If that is so, a Landlocked command beside Tureen can
  still connect to `/run/flatpak/bus` and ask the Flatpak portal for an
  unconfined process, since a process the portal starts is not the command's
  descendant and doesn't inherit its Landlock domain. On the host it could
  reach the session bus and `systemd-run --user`, the escape D2 found. That
  alone may decide D9, so test it first.
- Landlock doesn't cover UDP, so DNS and other UDP traffic aren't stopped. It
  has no notion of a network namespace. In the Flatpak the app shares the
  host's network, so the host's loopback, a local model server included, is
  reachable unless TCP connect is denied.
- A Landlocked process can't ptrace, or read `/proc/<pid>/environ` and `mem`
  of, a process outside its domain. With `LANDLOCK_SCOPE_SIGNAL` it can't
  signal one. Tureen runs as the same user beside it, so this matters.
- Python's standard library has no Landlock module; the calls go through
  `ctypes` and `syscall`. The numbers (444, 445, 446) are the same on every
  architecture, but check that, and don't write them in by architecture.
  `PR_SET_NO_NEW_PRIVS` is needed first unless it is already set; in the
  Flatpak it probably is.
- The app's own sandbox also exposes Wayland, the accessibility bus, the
  document portal's FUSE mount, `/dev/dri`, and Tureen's database and keyring
  file (D3's baseline). Each is an allow or deny question for the ruleset.

Tell me where any of this is wrong.

## What to measure

Write a standalone Python script (standard library only), d9.py, in the form
of d2.py and d3.py. It runs in two places: on the host, as a native install
would, and inside the installed Flatpak (`flatpak run --command=python3 <app>
...`), as the app would. Record every command, exit code, stdout, stderr and
time to a JSONL file, and print the report tables from that file alone. It
must run unchanged on another machine: no path, user name or architecture
written into it. Start commands as Tureen would: no terminal, no input, their
own process group, a time limit, and never a wait for end of file after a
kill.

The confinement itself is a small launcher, part of d9.py or beside it: given
a ruleset (the paths readable, the paths writable, the rights handled, TCP
allowed or not, scopes), it sets no-new-privs, builds the ruleset, restricts
itself and execs the command. That is how Tureen would use it, so measure it
that way, not by calling the syscalls in the probe's own process.

Part 1: the facts.
- The kernel, the ABI reported, the errata reported, which LSMs are active
  (`/sys/kernel/security/lsm`), the Yama ptrace setting, and whether
  no-new-privs is already set in each place. The rights and scopes the header
  defines, with the ABI each came in.
- What each place exposes that a ruleset must decide about. Start from D3's
  baseline for the Flatpak: sockets, buses, the doc mount, devices, Tureen's
  data. Do the same for the host.

Part 2: the rulesets. Write the ruleset you would propose for each place, and
say which paths it allows and why:
- **Flatpak, file-chooser folder.** Readable: what a command needs to run
  (`/usr`, `/app`, `/etc`, `/proc/self`, `/dev` basics, `/tmp`?), and the
  folder. Writable: the folder, with its `.git` read-only. Not readable:
  `~/.var/app/<id>/` (Tureen's data), the runtime folder's sockets as far as
  Landlock can say so. Export a scratch folder through the document portal as
  D3 did, and use its `/run/user/UID/doc/…` path.
- **Native, no bubblewrap.** The same idea on the host: the system readable,
  the working folder writable, the home folder not readable apart from what
  the command needs. Tureen's own data folder on a native install must
  be out of reach even where the home folder is readable (D8 found this
  applies natively too, and D2 never checked it).
- Whether a writable folder with a read-only `.git` inside it can be said at
  all, since rules add up and a subfolder can't take away what its parent was
  given. If it can't, what are the alternatives (allow the folder's entries
  one by one, or leave `.git` writable), and what does each cost?

Part 3: is it a boundary? D2's boundary checks, all of them, with each
ruleset, beside D2's recommended bubblewrap profile and D3's inner sandbox,
check by check: held, not held, or held only with an option (name it). First
and above all:
- **Connect to the session bus** (`/run/flatpak/bus` in the Flatpak,
  `/run/user/UID/bus` on the host) and make one harmless call (`GetId`). Then,
  in the Flatpak, `flatpak-spawn true` and `flatpak-spawn --sandbox true`
  through the portal, and check whether what it started is confined (it
  should try to write to a canary). On the host, `systemd-run --user true`.
  If any of these works, say so in the first line of the results.
- Every other socket in reach: Wayland, the accessibility bus, p11-kit,
  journald, resolved; on the host everything D2 counted. Which can be
  connected to, and is there any way within Landlock to stop it?
- Tureen's database and keyring file: visible? readable?
- Abstract sockets, with and without `LANDLOCK_SCOPE_ABSTRACT_UNIX_SOCKET`.
- Signals to and ptrace or `/proc/<pid>` reads of a process outside (a
  stand-in for Tureen that you start, not Tureen itself), with and without
  `LANDLOCK_SCOPE_SIGNAL`.
- TCP to the host's loopback (a listener you start) and outward, with and
  without the TCP rights handled; UDP and DNS either way.
- Writes outside the folder (a canary folder you made), symbolic and hard
  links out of the folder (new ones and ones made before the run, as in D2;
  `REFER` matters here), rename and truncate, `.git` hooks.
- `/tmp`: Landlock gives no private `/tmp`. What does a command see there and
  can it write there? In the Flatpak `/tmp` is the app's own.
- Nested restriction and escape: a command calling `landlock_restrict_self`
  again (allowed, and only narrows); starting a child (inherits); `unshare`
  and bwrap from inside.

Part 4: what can run. Under each ruleset: sh, coreutils, python3, git
(host), a compile (host, if gcc is there: `cc hello.c`), `python3 -m venv`.
Which fail because of the ruleset, and what message do they give? Paths a
program needs and a ruleset easily forgets (`/dev/null`, `/dev/tty`,
`/proc/self`, locale files, the dynamic loader cache) are the likely failures;
list what you had to add.

Part 5: refusals and stopping.
- The refusal table, as D2's: what a command prints when Landlock refuses a
  read, a write, a connect, a signal. Is it `EACCES` throughout, and can
  Tureen tell a refusal from a missing permission on the file?
- Stopping: a Landlocked command is an ordinary child in Tureen's own PID
  namespace and process group, with no new namespace. Confirm that killing
  the group ends everything, including a `setsid` child (which leaves the
  group), and what Tureen must do about the `setsid` case without a PID
  namespace. D3's reaper (`kill -KILL -1` inside) **must not** be used here,
  because without a PID namespace it would kill Tureen and the desktop's
  other processes. Say what replaces it.
- D8 found that nothing it tried stops an uncontained host command
  completely, and proposed a cgroup instead: `systemd-run --user --scope`
  around the command, stopped with `systemctl --user kill`. A Landlocked
  command on the host has the same problem, so try it here. Tureen creates
  the scope before the command restricts itself, so the command needs no bus
  access. Does killing the scope end everything, the `setsid` child
  included? What does it cost per command? In the Flatpak there's no
  `systemd-run`; say what is left there.

Part 6: cost. 100 runs each in both places: `true`, and the launcher with each
ruleset running `true`. Beside D2's 9.7 ms and D3's 163 ms.

Part 7: the start-up check. A check that tells apart: Landlock not in the
kernel or not active; an ABI too old for the rights the ruleset needs; the
ruleset refused; and it works. Exercise what you can harmlessly; for the
rest, give what the kernel returns and say it wasn't exercised.

## Rules

- No sudo. Install and remove nothing: no Flatpak, runtime, extension or
  package. No `flatpak override`, `flatpak permission-set` or
  `flatpak permission-reset`, and no kernel or LSM setting changed: nothing
  that outlasts the run. Extra permissions for one run go on the `flatpak
  run` command line. If a check can't be done without a lasting change, write
  the exact command, what it changes and how to undo it, and wait for me.
- **Landlock is the only thing between the probes and my desktop**, in both
  places, and the tests are about whether it fails. Every "can it write
  outside" test aims at a canary folder you made, never at a real file. Every
  test expected to fail must be harmless if it succeeds: a bus call is
  `GetId`, a spawn runs `true` or writes to a canary, `systemd-run --user`
  runs only `true`. Signals and ptrace go only to a stand-in process you
  started. No polkit, no dialog, nothing that shows a window or a
  notification.
- **Never `kill -1`, and never a signal to a negative or zero pid that isn't
  a process group you created and checked.** D8's first full run used D3's
  reaper on a command outside a PID namespace. `kill -KILL -1` then killed
  every process I own, the systemd user manager included, and ended my
  desktop session. Nothing in D9 runs in a PID namespace of its own, so the
  harness must refuse such a signal rather than rely on you remembering.
- The installed Tureen has my real data under ~/.var/app/. Don't write to,
  move or delete anything there except a folder you create for this
  experiment, named so it is obviously yours, and removed at the end.
  Checking whether a command can read something means checking that a file is
  visible or opening it and closing it, not printing its contents. Don't
  start the Tureen window. If a `--sandbox` spawn creates
  `~/.var/app/<id>/sandbox` (D3) and it wasn't there, remove it.
- Document-portal entries you create are removed at the end (`flatpak
  document-unexport`). List the document store before and after and show
  that they match.
- Never record environment values: names only. Grep your JSONL for anything
  that looks like a token before you finish.
- Nothing heavy. This machine has 15 GB of memory and my desktop session runs
  on it; a memory spike has killed the session before. No build, no model, no
  download. Disk is short as well (under 9 GB free).
- Leave nothing running. At the end, show that no process you started is
  left.
- Start with part 1 and the session-bus check of part 3 in both places, show
  me the output format, then run the rest without waiting for me.

## What I want back

Put everything in docs/new-features/experiments/d9/: the script and launcher,
the raw JSONL (named for the machine's distribution and architecture), the
report, and a results.md with
- a short answer at the top, as D2's and D3's have, starting with whether the
  bus can be kept out;
- where this prompt was wrong;
- the facts: kernel, ABI, rights and scopes, LSMs, no-new-privs, and what each
  place exposes;
- each ruleset, path by path, with why;
- the boundary checks beside D2's and D3's, check by check, for both places;
- what can run, and what had to be added to make it run;
- the refusal table, the stopping result and the cost;
- the proposed start-up check;
- a plain recommendation for D9 and what it means for A7, A8, C34 and CF7:
  can Landlock contain commands in a file-chooser folder in the Flatpak? Is
  it a fallback worth offering where bubblewrap can't start, or is "ask by
  rule" more honest there? Is a Landlocked folder without host access a
  better offer than D8's host access for a user who picked a folder? Is Landlock worth adding as a second layer inside
  D2's bubblewrap, D3's inner sandbox or D8's host bubblewrap (for instance for TCP, or for the
  `.git` case), whatever the answer to the first two? What would the approval
  card say about a command contained this way?
- what you could not test and why, including any right newer than ABI 8 that
  would change the answer, if one has been proposed or merged upstream (look
  it up; don't guess).
Say plainly where a result rests on this one machine (a Raspberry Pi kernel,
7.0.0-1024-raspi) or one version of the kernel or Flatpak. Do not edit the
plan documents; I will fold the results in myself.
