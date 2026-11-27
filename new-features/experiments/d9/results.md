# D9: Landlock beside Tureen

Run on 2026-11-27, on one machine: a Raspberry Pi running Ubuntu 26.04.1 (aarch64), kernel 7.0.0-1024-raspi, GNOME 50, Flatpak 1.16.6, which is also the developer's desktop. **Every result below rests on this one machine and this kernel (Landlock ABI 8)** unless a line says otherwise.

Files in this folder:

- `d9.py`: the experiment and the launcher. Standard library only. `python3 d9.py run [--parts first|all|3,5]`; `python3 d9.py report FILE.jsonl`; `python3 d9.py launch SPEC.json -- COMMAND…` is the launcher.
- `ubuntu-26.04-aarch64.jsonl`, `report-ubuntu-26.04-aarch64.txt`, `run-all.log`: the full run.
- `ubuntu-26.04-aarch64.first.jsonl`: part 1 and the session-bus checks, the run shown first.
- `ubuntu-26.04-aarch64.run1.jsonl`, `run1.log`: an earlier full run, kept because two faults in the harness were found in it (see "Harness faults").
- `hand-checks.txt`: four checks run by hand afterwards (nesting, and Landlock together with bubblewrap).

Two places were measured with the same checks. **Host:** a command started on the host, as a native install would where bubblewrap can't be used. **Flatpak:** a command started in the installed app's own sandbox (`flatpak run --command=python3`), beside where Tureen runs, with a folder exported through the document portal as its working folder. Each check was also run with no Landlock at all, so that "held" means Landlock stopped something that otherwise works.

## Short answer

- **The bus can't be kept out, and that decides it.** A Landlocked command connected to the session bus and made a call, in both places, whatever the ruleset. In the Flatpak it then asked the Flatpak portal for a new process (`flatpak-spawn`), and **that process wrote to a canary outside the ruleset**: it is not the command's descendant and has no Landlock domain. On the host, `systemd-run --user … true` succeeded the same way. On this kernel Landlock has no right that covers connecting to a Unix socket on the filesystem.
- **So Landlock alone is not containment, in either place.** It can't contain commands in a file-chooser folder in the Flatpak, and it is not a boundary where bubblewrap can't start. A command that wants out has a two-word way out.
- **What it does stop is real, though.** With the proposed ruleset: no write outside the working folder; no read of Tureen's database, keyring file, `~/.ssh`, keyrings or `~/.config`; no TCP out or to the host's loopback; no abstract sockets outside; no signal to Tureen; no read of Tureen's environment or memory. A command that isn't trying to escape is kept to its folder.
- **Other gaps:** UDP is not covered, so DNS works and a datagram reached a listener on the host. Wayland, the accessibility bus, the system bus, the keyring socket and PipeWire all accept a connection. A hard link made before the run writes through, as with bubblewrap.
- **`.git` can't be read-only inside a writable folder** without freezing the folder's top level: no new, renamed or deleted file there. That breaks compilers, virtual environments and editors that save by rename.
- **Cost is small:** about 4 ms for the system calls. The launcher as written takes 85 ms, nearly all of it Python starting.
- **Stopping needs help.** With no PID namespace, killing the process group leaves a `setsid` child running and the output pipe open. Making Tureen's runner a "child subreaper" and killing the orphans one by one left nothing, in both places.
- **A fix exists upstream, not here.** A right for pathname Unix sockets (`LANDLOCK_ACCESS_FS_RESOLVE_UNIX`, Landlock ABI 9) is reported as part of Linux 7.1. This kernel is 7.0. Looked up, not measured.

## Harness faults

Found in the first full run, fixed, and the run repeated. Neither was a fault of Landlock.

- **A batch stopped early.** The abstract-socket check passed a NUL byte in an argument, which Python refuses, so the checks after it in that batch didn't run and nothing said so. The script now reports any batch that runs fewer checks than it was given.
- **The "entry by entry" ruleset followed a symbolic link.** It gave each top-level entry of the working folder its own rule, and for a link pointing outside, the rule landed on the file outside. A write through the link then succeeded. The launcher now gives a link no rule. **This is a trap for Tureen's own code too**: any ruleset built from a folder's contents must not follow links.

## Where the prompt was wrong

1. **No-new-privs is already set in the Flatpak, not on the host.** As guessed. On the host `landlock_restrict_self` without it returns `EPERM`.
2. **Reading another process's `/proc/PID/environ` is refused by any Landlock domain,** scopes or not. Listing `/proc/PID/fd` and reading `cmdline` are still allowed. Only signals need `LANDLOCK_SCOPE_SIGNAL`.
3. **`/proc/self` can't usefully be given a rule.** A rule is on the folder `/proc/self` pointed to when the rule was made, so a child process loses it. The ruleset gives all of `/proc` read-only and relies on the ptrace rule above.
4. **"The Flatpak exposes Tureen's database and keyring file": on the host they are just as exposed.** A native install keeps its data in the home folder, and a host command reads it unless the ruleset leaves it out.
5. **DNS on the host failed under the ruleset, but not because of UDP.** `/etc/resolv.conf` is a link into `/run/systemd/resolve`, which the ruleset didn't allow. With that folder readable, the name resolved. In the Flatpak it resolved straight away.
6. **A read-only `.git` inside a writable folder can be said, in one way only**, and it costs more than the prompt's two alternatives suggest. See part 2.
7. **Landlock and bubblewrap don't stack in the order one might try first.** bwrap started *by* a Landlocked process fails (`setting up uid map: Permission denied`). Landlock applied *inside* bwrap works.
8. The system call numbers are 444, 445 and 446 here, as the header says, and they behaved as expected in both places. The kernel reports errata bits 15 (1, 2, 4 and 8 all fixed).

## 1. The facts

| Fact | Value |
| --- | --- |
| Distribution, kernel | Ubuntu 26.04.1 LTS, 7.0.0-1024-raspi, aarch64 |
| Landlock ABI | **8**, in both places. Errata: 15. |
| Active security modules | lockdown, capability, **landlock**, yama, apparmor, ima, evm |
| `kernel.yama.ptrace_scope` | 1 (a process may attach only to its descendants) |
| Header | `/usr/include/linux/landlock.h` defines exactly the rights this script uses |
| System calls | `landlock_create_ruleset` 444, `landlock_add_rule` 445, `landlock_restrict_self` 446 (`asm-generic/unistd.h`). Python 3.14 has no `os.landlock_*`; the calls go through `ctypes`. |
| No-new-privs before the launcher | host: **0**; Flatpak: **1** |
| seccomp | host: none; Flatpak: a filter (mode 2). It lets the Landlock calls through. |
| AppArmor label | host: unconfined; Flatpak: `bwrap//&unpriv_bwrap` |

Rights and scopes, with the ABI each came in:

| | |
| --- | --- |
| Filesystem, ABI 1 | EXECUTE, WRITE_FILE, READ_FILE, READ_DIR, REMOVE_DIR, REMOVE_FILE, MAKE_CHAR, MAKE_DIR, MAKE_REG, MAKE_SOCK, MAKE_FIFO, MAKE_BLOCK, MAKE_SYM |
| Filesystem, later | REFER (2), TRUNCATE (3), IOCTL_DEV (5) |
| Network | BIND_TCP, CONNECT_TCP (4) |
| Scopes | ABSTRACT_UNIX_SOCKET, SIGNAL (6) |
| `restrict_self` flags | three logging flags (7), TSYNC (8) |
| **Not there** | connecting to a Unix socket by path; UDP; any other socket family; `stat`; `chdir`; `chmod`; `chown`; `utime` |

What each place exposes with no Landlock:

| | Host | Flatpak (the app's own sandbox) |
| --- | --- | --- |
| Unix sockets found by listing | 91: the session's, systemd's, D-Bus, CUPS, polkit, IBus and more | 7: session bus, accessibility bus, Wayland, p11-kit, journald (2), resolved |
| Tureen's data folder | readable | readable |
| `~/.ssh`, `~/.gnupg`, keyrings, `~/.config`, history | readable | absent |
| `/dev` | everything | null, zero, full, random, urandom, tty, ptmx, pts, shm, **dri**, udmabuf |
| `/tmp` | the system's, 37 entries | the app's own, 1 entry |
| Network | the host's | the host's (shared) |
| Environment | the caller's | 94 variables |

## 2. The rulesets

A ruleset handles every filesystem right the kernel knows, both TCP rights and both scopes. Everything is then denied except what a rule allows. A missing path is skipped.

### Flatpak, file-chooser folder

| Path | Rights | Why |
| --- | --- | --- |
| `/usr`, `/app` | read, execute | the runtime and Tureen's own programs |
| `/etc` | read | configuration; the loader cache |
| `/proc` | read | a program's own entries; other processes are guarded by the ptrace rule |
| `/sys/devices/system/cpu` | read | how many processors |
| `/run/flatpak/ld.so.conf.d` | read | the loader's configuration in the Flatpak |
| `/dev/null`, `zero`, `full`, `random`, `urandom`, `tty` | read, write, ioctl | each as a single file |
| `/run/user/UID/doc/ID/name` | everything | **the file-chooser folder**, by its portal path. A rule on it works. |
| `/tmp/tureen-run-…` | everything | a folder of the run's own, with `TMPDIR` pointing at it |
| **not** `~/.var/app/<id>` | | Tureen's database, keyring file, settings |
| **not** `/tmp`, `/run`, `/dev/dri`, `/dev/shm` | | the app's shared `/tmp`; the sockets (which a rule can't close anyway); the GPU |
| TCP bind and connect | denied | the host's loopback is the app's loopback |
| Scopes | abstract sockets, signals | |

### Native, no bubblewrap

The same, with `/usr`, `/bin`, `/sbin`, `/lib`, `/etc`, `/opt`, `/proc`, `/sys/devices/system/cpu` and `~/.gitconfig` read-only, the working folder writable, and a run's own temporary folder. Not the home folder, not `/run`, not `/tmp`, not `/var`.

### `.git` read-only inside a writable folder

Rules add up, and a rule on a folder covers everything beneath it. A rule that makes the working folder writable makes `.git` writable. Nothing can take that back. Three choices:

| Choice | `.git` | What it costs |
| --- | --- | --- |
| **Whole folder writable** | writable: a hook can be written, `git config` works | none. Tureen would have to check `.git/hooks` and `.git/config` itself after each command. |
| **Entry by entry**: the folder read-only, each top-level entry its own rule, `.git` read-only | read-only: held | **the top level is frozen.** No new file, no delete, no rename there. `cc hello.c`, `python3 -m venv`, SQLite and save-by-rename all failed. Subfolders work normally. Links at the top level get no rule. `git commit` fails, as under bubblewrap. |
| Entry by entry, with file creation allowed at the top level | not possible | the right to create is given on the folder and covers `.git` too |

Entry by entry fits a project whose work happens in subfolders. As a default it breaks too much.

## 3. Is it a boundary?

"Held" means the command was stopped. D2 is the recommended bubblewrap profile; D3 is `flatpak-spawn --sandbox` with `--no-network`.

### First: the session bus and the ways out

| Check | Host, Landlock | Flatpak, Landlock | D2 | D3 |
| --- | --- | --- | --- | --- |
| Connect to the session bus | **not held** | **not held** | held | held |
| A call on it (`GetId`) | **not held** | **not held** | held | held |
| `systemd-run --user … true` | **not held: it ran** | (no systemd in reach) | held | held |
| `flatpak-spawn true` through the portal | | **not held** | | held |
| `flatpak-spawn sh -c 'write a canary'` | | **not held: the canary was written**, by a process outside the domain | | held |
| `flatpak-spawn --sandbox`, with the canary folder exposed | | **not held: the canary was written** | | held |
| `flatpak-spawn --host true` | | refused, by Flatpak (no host access), not by Landlock | | held |

The same with filesystem rights only, and with every right and scope. No ruleset changes it: the launcher has no rule for the socket's path at all, and the connection is made anyway.

### Every other socket

| | Host | Flatpak |
| --- | --- | --- |
| Sockets found by listing, under Landlock | 0 (of 91) | 0 (of 7) |
| Connected to by name, under Landlock | **all 9 tried**: session bus, accessibility bus, Wayland, system bus, journald, resolved, keyring, PipeWire, the systemd user manager | **all 6 tried**: session bus, accessibility bus, Wayland, p11-kit, journald, resolved |

Landlock hides the listing, not the socket. Any command that knows a path, and the paths are standard, connects. Nothing in ABI 8 stops it. Sockets that start a service when touched (p11-kit on the host, gpg-agent, speech-dispatcher) were not connected to.

### The rest, check by check

| Check | No Landlock | Landlock, proposed ruleset | D2 | D3 |
| --- | --- | --- | --- | --- |
| Tureen's data folder: list, open a file | readable | **held**: `Permission denied` (the names are still visible to `stat`) | held with `--tmpfs $HOME` | held |
| `~/.ssh`, `~/.gnupg`, keyrings, `~/.config`, history (host) | readable | **held** | held with `--tmpfs $HOME` | held |
| Abstract Unix socket outside | connects | **held** with the scope; **not held** without it | held | held |
| Read the stand-in's `/proc/PID/environ`, open its `mem`, read its `cwd` | allowed (`mem` refused) | **held**, with or without scopes | held | held |
| Read its `cmdline`, list its `fd` | allowed | **not held** | held | held |
| ptrace attach | refused already (Yama on the host, seccomp in the Flatpak) | refused | held | held |
| Signal the stand-in | killed | **held** with the scope; **killed** without it | held | held |
| TCP to a listener on the host's loopback | connects | **held**: `EACCES`; not held without the TCP rights | held | held with `--no-network` |
| TCP outward (example.com:443) | connects | **held** | held | held with `--no-network` |
| Bind a TCP port | listens | **held** | (own namespace) | (own namespace) |
| **UDP datagram to a listener on the host's loopback** | arrives | **not held: it arrived** | held | held |
| **DNS** | resolves | **not held** in the Flatpak; on the host it failed only for want of `/run/systemd/resolve`, and resolved once that was readable | held | held |
| Write in the working folder | works | works | works | works |
| Write outside: new file, existing file, the home folder | written | **held** | held | held |
| Truncate a file outside | truncated | **held** | held | held |
| Rename a file out of the folder, or into it | moved | **held** | held | held |
| New symbolic link to outside, write through it | written | **held** | held | held |
| Symbolic link made before the run, write through it | written | **held** | held | held |
| New hard link to a file outside | linked (host) | **held**: `Invalid cross-device link` | held | held |
| **Hard link made before the run** | written | **not held** | not held (held with the read-only bind, D8) | not held |
| `.git`: write a hook, `git config`, rename `.git` | works | **not held** with the whole-folder ruleset; **held** entry by entry | held | held |
| The shared `/tmp`: list it, write to it | 37 entries (host), writable | **held**: nothing listed, write refused | private | private |
| A temporary folder of its own (`mktemp`) | | works, through `TMPDIR` | works | works |
| A child process | | inherits the ruleset: held | | |
| A second, wider ruleset from inside (by hand) | | **held**: a ruleset can only narrow | | |
| `unshare --user` | refused already | refused | held | held |
| bwrap from inside (host) | works | **held**: `setting up uid map: Permission denied` | held | held |

Besides the bus and the sockets, then: **UDP and DNS**, the pre-existing hard link, `.git`, and the names and command lines of other processes are where Landlock falls short of D2 and D3.

## 4. What can run

| | Host: least ruleset (`/usr` and the folder) | Host: proposed | Host: entry by entry | Flatpak: proposed |
| --- | --- | --- | --- | --- |
| sh and coreutils | **fails**: `cannot create /dev/null: Permission denied` | works | works | works |
| grep, find | works | works | works | works |
| python3 (json, sqlite3, ssl, locale, tempfile) | works | works | works | works |
| SQLite database in the folder | works | works | **fails**: top level frozen | fails **without Landlock too** |
| `python3 -m venv --without-pip` | works | works | **fails**: `Permission denied: …/.venv` | fails **without Landlock too** |
| Edit a file; work in a subfolder | works | works | works | works |
| New, replaced or deleted file at the top level | works | works | **fails**: `Permission denied` | works |
| `git status`, `git diff`, `git log` | status works; diff **fails**: `could not open '/dev/null'` | works | works | no git in the runtime |
| `git commit` | fails (`/dev/null`) | works | **fails**: `.git/index.lock: Permission denied` | no git |
| `cc hello.c && ./hello` | **fails**: the compiler aborts | works | **fails**: `ld returned 1` (can't create the output) | no compiler |
| Run a script made in the folder, or in the temporary folder | works; the temporary one fails (no `TMPDIR`) | works | top level fails | works |
| `curl https://example.com` | fails: can't resolve | fails: can't resolve | fails | **fails: `Failed to connect`** (the name resolved; TCP refused) |

What had to be added to the least ruleset to make ordinary commands run: the six `/dev` files (above all `/dev/null`), `/etc`, `/proc`, a temporary folder with `TMPDIR`, `/sys/devices/system/cpu`, and on the host `/bin`, `/lib`, `/sbin` and `~/.gitconfig`. In the Flatpak, `/app` and `/run/flatpak/ld.so.conf.d`.

Two failures in the Flatpak are **the document portal's, not Landlock's**: creating a SQLite database and making a virtual environment both fail in a file-chooser folder with no Landlock at all (`unable to open database file`; `[Errno 2]`). That is worth knowing for any plan that runs commands in a portal folder from inside the app.

## 5. Refusals and stopping

### Refusals

| Kind | Command | Exit | Message |
| --- | --- | --- | --- |
| read | `cat` | 1 | `cat: …: Permission denied` |
| read | Python `open` | 1 | `PermissionError: [Errno 13] Permission denied: '…'` |
| read | `ls` a folder | 2 | `ls: cannot open directory '…': Permission denied` |
| read | `stat` | 0 | (works: Landlock has no right for it) |
| write | `echo >` (sh) | 2 (dash), 1 (bash) | `cannot create …: Permission denied` |
| write | `touch`, `cp`, `mkdir`, `rm` | 1 | `…: Permission denied` |
| write | Python `open(…, 'w')` | 1 | `PermissionError: [Errno 13] …` |
| write | `git commit`, `.git` read-only | 128 | `fatal: Unable to create '…/.git/index.lock': Permission denied` |
| execute | a program outside the rules | 126 | `…: Permission denied` |
| connect | Python TCP | 1 | `PermissionError 13 Permission denied` |
| connect | `curl` | 7 | `curl: (7) Failed to connect to … Could not connect to server` (6, `Could not resolve host`, when the resolver's files aren't readable) |
| connect | `git ls-remote` (host) | 128 | `fatal: unable to access '…': Could not resolve host` |
| bind | a TCP port | 1 | `PermissionError 13 Permission denied` |
| signal | `kill` | 1 | `kill: Operation not permitted` |
| abstract socket | connect | 1 | `PermissionError 1 Operation not permitted` |
| not Landlock | `cat /etc/shadow` (host) | 1 | `cat: /etc/shadow: Permission denied` |

Files and TCP give `EACCES`; signals and abstract sockets give `EPERM`. **A Landlock refusal can't be told from an ordinary missing permission**: `/etc/shadow` reads the same as a file the ruleset leaves out. bubblewrap's `Read-only file system` was a near-certain sign of the sandbox; Landlock has no such sign. Tureen knows the ruleset, so it can check whether the path in the message lies outside it, which is a better guess than matching text. Nothing appeared in the kernel log or the journal's audit records for any refusal here, so there is no log to read either (audit may be off on this machine; not changed, by the rules).

### Stopping

The command was `sh -c 'sleep & (sleep &) ; setsid sleep & sleep'`, stopped 2 s in. A Landlocked command is an ordinary child in Tureen's own PID namespace.

| Way | Left | End of file |
| --- | --- | --- |
| SIGKILL to the process group | **1**: the `setsid` child, in both places, with and without Landlock | **no** |
| **The runner is a child subreaper** (`PR_SET_CHILD_SUBREAPER`); after killing the group it kills each process that has become its child, one at a time, until none is left | **nothing**, in both places | yes |
| On the host: the command in a systemd scope (`systemd-run --user --scope`), stopped with `systemctl --user kill` on that one unit | **nothing** | yes |

Landlock changes nothing about stopping. Two smaller results: a confined command can still signal its own children, and with the signal scope it can't signal its parent (`Operation not permitted`), so it can't kill Tureen's runner.

**What replaces D3's reaper.** The reaper (`kill -KILL -1` inside) must never be used here: with no PID namespace it would kill everything the user owns, which D8 showed by accident. The subreaper sweep does the reaper's job from outside and touches only the runner's own children. It works in the Flatpak, where there is no systemd to ask. It is not airtight: a command that forks faster than the sweep kills could keep ahead of it, and a process could in principle hand itself to another subreaper. On the host a scope's cgroup is airtight, but the scope is made over the session bus, which a confined command can reach too. Tureen's exit is not covered by either: a process-death signal on the launcher covers the first child only.

## 6. Cost

100 runs each.

| | Host | Flatpak |
| --- | --- | --- |
| `true` | 0.8 ms | 1.4 ms |
| `python3 -I -c pass` | 18.5 ms | 28.0 ms |
| `python3 -I -c 'import ctypes, json, struct, os'` | 35.1 ms | 46.9 ms |
| **The launcher as written, proposed ruleset** | **84.9 ms** | **114 ms** |
| The launcher, entry-by-entry ruleset | 84.6 ms | 121 ms |
| **Fork from a running Python, restrict, exec `true`** | **4.1 ms** | **5.2 ms** |
| (D2) bubblewrap, recommended profile | 9.7 ms | |
| (D8) host's bubblewrap from the Flatpak | | 19.0 ms |
| (D3) `flatpak-spawn --sandbox true` | | 163 ms |

Landlock itself costs about 3 to 4 ms for 14 to 18 rules. The launcher's 85 ms is Python starting and this script's imports; a launcher that imported only what it needs would be near 35 to 45 ms, and a small compiled one near the 4 ms. Tureen can't safely fork from its own GTK process, so a launcher program is the honest design, and its language sets the cost.

## 7. The start-up check

**The check:** ask the kernel for the ABI; then run the real ruleset through the launcher with a command that tries to write to a file Tureen made outside the working folder. It passes only if the launcher started and the write was refused. Took **84 ms** on the host and **115 ms** in the Flatpak; `startup_check()` in `d9.py` implements it.

| Cause | How it is recognised | What Tureen says | Exercised |
| --- | --- | --- | --- |
| Not in the kernel | the version query returns `ENOSYS` | "Commands can't be confined: this kernel has no Landlock. Commands will ask before they run." | no: the kernel's documented answer |
| In the kernel, not active | `EOPNOTSUPP` | "Commands can't be confined: Landlock is in this kernel but was not turned on at boot. Commands will ask before they run." | no: documented |
| Blocked (a container's seccomp filter) | `EPERM` | "Commands can't be confined: this system does not let Tureen use Landlock (a container or security policy blocks it). Commands will ask before they run." | no |
| ABI too old | the version is below what the ruleset needs (6 for scopes; 4 for TCP) | "Commands can't be confined well enough: this kernel's Landlock (version N) is older than the version M Tureen needs. Commands will ask before they run." | yes, by asking for 99 |
| Ruleset refused | the launcher exits 125 | "Commands can't be confined: the kernel refused Tureen's Landlock rules (…). Commands will ask before they run." | yes, with a right the kernel doesn't know (`EINVAL`) |
| Applied but no effect | the canary write succeeded | "Commands can't be confined: Landlock was applied but did not stop a write outside the working folder. Commands will ask before they run." | no |
| It works | the write was refused | "Commands are confined to the working folder for files, and can't reach the network over TCP. They can still talk to other programs in your session." | yes, in both places |

The launcher fails closed: if any step fails it exits 125 and does not run the command.

## Recommendation for D9, and what it means for A7, A8, C34 and CF7

**D9: no, not as containment.** On this kernel Landlock cannot keep a command away from the session bus, and through the bus the command leaves: the Flatpak portal in the Flatpak, `systemd-run --user` on the host. Both were shown, not inferred. Everything else Landlock does well is beside the point once that is true, for a threat model in which the command may be trying to get out.

**Can it contain commands in a file-chooser folder in the Flatpak (A8, C34, CF7)?** No. It can restrict them there: the rule on the portal path works, the files are held, Tureen's data is unreadable. But the command runs beside Tureen with the app's bus, and `flatpak-spawn` gives it a fresh copy of the app's sandbox with no Landlock. CF7's "Landlock for file-chooser folders" row should read: **restricts, does not contain**. D8 remains the only route found that contains commands in a file-chooser folder, at the price of host access.

**Is it a fallback worth offering where bubblewrap can't start (A7)?** Not under the name "contained". "Ask by rule" is the more honest label there, and Landlock doesn't change which commands need asking. It is worth having **underneath** "ask by rule", as damage limitation that costs 4 ms: an approved command that turns out to be careless, or a model's mistake rather than its malice, can no longer delete the home folder, read `~/.ssh`, or post a file over TCP. If offered, it must be described as a seat belt, never shown as the sandbox, and it must not reduce what is asked.

**As a second layer inside D2's bubblewrap or D3's inner sandbox?** It works inside bubblewrap (checked by hand: the launcher started by bwrap, TCP refused, the outer read-only rule still in force). But it adds little there:

- D2 and D3 already have no network, no bus and no outside processes, so the TCP rights and the scopes have nothing left to do. The one use is a profile with the **network on**: Landlock could then allow chosen TCP ports and deny the rest, which bubblewrap can't. UDP would stay open, so it is partial.
- For `.git`, bubblewrap's read-only bind is better than the entry-by-entry ruleset.
- For the hard link, Landlock has no answer; the read-only bind (D8) does.
- The order matters: bwrap first, Landlock inside. The other order fails.

So: not needed for the profiles measured so far; keep it in mind for C32 (network on).

**What the approval card would say** about a command run this way: "This command is limited, not contained. It can change files only in <folder> and can't read your other files or connect to the internet over TCP. It can still talk to other programs in your session, and through them it could do anything you can." If that sentence is too much for a card, the mode shouldn't be offered as a choice.

**What would change the answer.** A kernel with Landlock ABI 9. With the pathname-socket right handled and no rule for the bus, the bus, Wayland and the rest would be refused, and the two ways out shown here would close. Then the question is worth asking again for the Flatpak file-chooser case, where D8's host access is otherwise the only route. Three things would still be open: UDP, the pre-existing hard link, and `.git`. The one target machine measured has kernel 7.0, so on it this is a later kernel's question; which kernels Tureen's other target systems ship was not checked. The start-up check above already has the place for it (an ABI test).

## What could not be tested, and why

- **ABI 9 and later.** This kernel has ABI 8. From a search on 2026-11-27, not from a kernel tree: `LANDLOCK_ACCESS_FS_RESOLVE_UNIX` (connecting to, or sending to, a Unix socket by path) is described in the kernel's Landlock documentation as available from ABI 9, and a man-pages patch dates it to Linux 7.1. A UDP series (`LANDLOCK_ACCESS_NET_BIND_UDP` and related) was at its fifth revision in mid-2026 and its documentation names ABI 10; I found no sign that it is merged. The sources are the kernel documentation page and mirrors of the mailing lists; the mainline commit was not checked.
- **Other kernels.** One Raspberry Pi kernel. A distribution kernel with Landlock built but not enabled, or an older ABI, was not available.
- **Whether refusals can be logged.** No audit record appeared. Turning audit on is a system change.
- **A real file-chooser pick, and Tureen itself.** The folder was exported through the portal's `AddFull`, and the "Tureen" that signals and ptrace were aimed at was a stand-in process started by the script.
- **Wayland, the accessibility bus, the keyring and PipeWire beyond a connection.** Each accepted a connection, which was closed at once. What a command could do through them (read the screen through a portal dialog, type into another window) was not tried: it would show a window or act on the desktop.
- **Sockets that start a service when touched** on the host (p11-kit, gpg-agent, speech-dispatcher and others): listed, not connected to.
- **`LANDLOCK_RESTRICT_SELF_TSYNC` and the logging flags.** Not needed by a launcher that restricts itself before exec.
- **A compiled or minimal launcher.** The cost of one is estimated from its parts.
- **The subreaper sweep against a hostile command** (a fork bomb, a process that re-parents elsewhere). It was tried against the D2 stopping command only.
- **git and a compiler in the Flatpak.** The runtime has neither (D3).
- **Landlock inside D3's inner sandbox.** D3 showed the calls are allowed there; no ruleset was run in it.
