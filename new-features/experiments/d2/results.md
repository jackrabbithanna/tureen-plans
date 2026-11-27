# D2: bubblewrap on the target system

Run on 2026-11-27, on one machine: a Raspberry Pi running Ubuntu 26.04.1 (aarch64) with GNOME 50, which is also the developer's desktop. **Every result below rests on this one machine** unless a line says otherwise.

Files in this folder:

- `d2.py`: the experiment. Standard library only. It changes nothing on the system. Run it with `python3 d2.py run [--scratch DIR] [--flatpak-build-dir DIR]` and print the tables with `python3 d2.py report FILE.jsonl`.
- `ubuntu-26.04-aarch64.jsonl`: the raw records. Each holds the command, exit code, stdout, stderr, time and verdict.
- `report-ubuntu-26.04-aarch64.txt`: the output of `d2.py report` for that file.

Every command was started the way Tureen would start one: a child with no terminal and no input, in its own session and process group, with a time limit, and the group killed at the limit.

## Short answer

- **It starts.** The distribution's `/usr/bin/bwrap` works on Ubuntu 26.04 as installed, with no step by the user. The sysctl `kernel.apparmor_restrict_unprivileged_userns` is 1, but the `apparmor` package ships a profile named `bwrap-userns-restrict` that attaches to `/usr/bin/bwrap` by path and lets it create user namespaces.
- **Only that path starts.** A copy of bwrap anywhere else is refused by AppArmor. So are a bwrap inside a bwrap, plain `unshare -r`, and bwrap inside the Flatpak. The interpreter that starts bwrap makes no difference: a venv and a copied Python both work.
- **The plan's profile is not yet a boundary.** It holds for writes, `.git`, the network, processes and stopping. But it leaves every Unix socket on the machine reachable: the session bus, Wayland, the keyring, the system bus, systemd, snapd, CUPS and polkit. Through the session bus, `systemd-run --user` ran a command **outside the sandbox**. Adding `--tmpfs /run` closes all of this.
- **Reading is open.** `~/.ssh`, `~/.gnupg`, the keyrings folder, `~/.config` and shell history are readable under the plan's profile. Hiding the home folder (`--tmpfs $HOME`) still lets ordinary commands work.
- **A hard link made before the run escapes.** A hard link in the working folder to a file outside it lets a command write to that file. bwrap cannot prevent this.
- **Cost:** about 9.7 ms median for each command, against 0.8 ms for an unsandboxed one.

## 1. The machine

| Fact | Value |
| --- | --- |
| Distribution | Ubuntu 26.04.1 LTS |
| Kernel | 7.0.0-1024-raspi |
| Architecture | aarch64 |
| GNOME | GNOME Shell 50.1 |
| Python | 3.14.4, `/usr/bin/python3` |
| bwrap | `/usr/bin/bwrap`, bubblewrap 0.11.1, from the package `bubblewrap`, **not setuid** (mode 0755), supports `--perms` and `--argv0` |
| Why bwrap is installed | Installed packages that depend on it: flatpak, xdg-desktop-portal, glycin-loaders, libgnome-desktop-4, libwebkitgtk-6.0 and libwebkit2gtk-4.1. Any GNOME desktop will have it. |
| `kernel.unprivileged_userns_clone` | 1 |
| `kernel.apparmor_restrict_unprivileged_userns` | **1** (restriction on) |
| `kernel.apparmor_restrict_unprivileged_unconfined` | 1 |
| `kernel.apparmor_restrict_unprivileged_userns_complain`, `_force` | can't be read without root |
| `user.max_user_namespaces` | 63735 |
| `kernel.unprivileged_bpf_disabled` | 2 |
| `kernel.yama.ptrace_scope` | 1 |
| `dev.tty.legacy_tiocsti` | 0 (TIOCSTI off for everyone) |
| Active security modules (`/sys/kernel/security/lsm`) | lockdown, capability, landlock, yama, apparmor, ima, evm |
| Landlock | ABI version 8 |
| This process's AppArmor label | unconfined |
| Alternatives installed | systemd-run, unshare, flatpak. **Not installed:** podman, toolbox, distrobox, firejail, nsjail, docker. |

AppArmor profiles under `/etc/apparmor.d/` that mention bwrap or userns: 95 files. Most are the same kind of rule. The ones that matter for this question:

| File (package) | What it allows |
| --- | --- |
| `bwrap-userns-restrict` (apparmor) | Profile `bwrap` attaches to the exact path `/usr/bin/bwrap`. It may create user namespaces and use capabilities inside them. Every program bwrap runs is stacked under `unpriv_bwrap`, which denies all capabilities. So the sandboxed command can't use the namespace to escape, and it can't start a bwrap of its own. |
| `unprivileged_userns` (apparmor) | The profile any other unconfined program is moved into when it creates a user namespace. Creating the namespace is allowed; every capability inside it is denied (`audit deny capability`), so it can't write a uid map or set anything up. |
| `flatpak` (apparmor) | `/usr/bin/flatpak` is unconfined and may create user namespaces. |
| `glycin.bwrap`, `glycin.loaders` (glycin) | A narrow profile for GNOME's image loaders, which sandbox themselves with bwrap. |
| `linux-sandbox` (apparmor) | Lets Bazel's `/usr/libexec/<arch>/bazel/linux-sandbox` create user namespaces. Shows the pattern: one profile per binary path. |
| About 85 others (browsers, Electron apps, podman, runc, crun, lxc-*, buildah, rootlesskit, steam and so on) | Each is `flags=(unconfined)` plus `userns,` for one application's path: an exception per program. |

## 2. Does it start?

`bwrap --ro-bind / / --dev /dev --proc /proc --unshare-user --unshare-pid --unshare-net --unshare-ipc --new-session --die-with-parent --cap-drop ALL -- true`

| Way of starting | Result | Kernel log (read with `journalctl -k`; the user is in `adm`, so no sudo was needed) |
| --- | --- | --- |
| 1. System bwrap from the system `python3` | **starts** | |
| 2a. System bwrap from a venv's Python | **starts** | |
| 2b. System bwrap from a copy of the Python binary in another folder | **starts** | |
| 3a. A copy of the bwrap binary in another folder | refused: `bwrap: loopback: Failed RTM_NEWADDR: Operation not permitted` (without `--unshare-net`: `bwrap: setting up uid map: Permission denied`) | `apparmor="DENIED" operation="capable" profile="unprivileged_userns" comm="bwrap" capname="setpcap"`, and the same for `net_admin` |
| 3b. A symbolic link in another folder to `/usr/bin/bwrap` | **starts** (AppArmor goes by the resolved path) | |
| 4a. `unshare --user true` | the namespace is created, but with no capabilities in it | `operation="userns_create" … target="unprivileged_userns"` |
| 4b. `unshare --user --map-root-user true` | refused: `unshare: write failed /proc/self/uid_map: Operation not permitted` | `DENIED … profile="unprivileged_userns" comm="unshare" capname="sys_admin"` |
| 4c. `os.unshare(CLONE_NEWUSER)` from Python 3.14 | `unshare` succeeds; writing `uid_map` is refused: `Permission denied` | `DENIED … comm="python3" capname="sys_admin"` |
| 5. bwrap inside the plan's sandbox | refused: `bwrap: No permissions to create a new namespace, likely because the kernel does not allow non-privileged user namespaces.` (the message is misleading; the cause is AppArmor) | `DENIED … profile="unpriv_bwrap" comm="bwrap" capname="sys_admin"` |
| 6a. Inside the Tureen Flatpak build (`flatpak build`, GNOME 51 runtime) | the runtime has `/usr/bin/bwrap` | |
| 6b. `os.unshare(CLONE_NEWUSER)` in the Flatpak | refused: `Operation not permitted` | nothing in the log: Flatpak's seccomp filter refuses it, not AppArmor |
| 6c. The host's bwrap and its libraries, bound into the Flatpak | refused: `bwrap: No permissions to create a new namespace…` | nothing in the log |

**On the plan's Flatpak statement:** confirmed. bubblewrap can't be started from inside the Flatpak, neither the runtime's copy nor the host's, because Flatpak's seccomp filter refuses new user namespaces. Whether `flatpak-spawn --sandbox` helps is D3.

What this means for how Tureen is installed. These rows are inferred from the AppArmor rule, which goes by the path of the bwrap binary. Only the `/usr/local` row was approximated here, by copied interpreters in another folder.

| Install | Can it start bwrap on Ubuntu 26.04? |
| --- | --- |
| Meson under `/usr/local`, calling `/usr/bin/bwrap` | Yes. Where Tureen's Python lives doesn't matter (rows 2a and 2b). |
| `.deb` that depends on `bubblewrap` | Yes. Nothing extra to ship. |
| Anything that ships its **own** bwrap (as Codex does as a fallback) | No, unless it also ships an AppArmor profile for that path (row 3a). Don't. |
| Snap | Not tested. A strict snap runs under its own AppArmor profile; a classic snap probably behaves like `/usr/local`. Needs its own check. |
| Flatpak | No (rows 6b and 6c). |

## 3. Is it a boundary?

Profiles tested. Every one also has `--unshare-user --unshare-ipc --unshare-pid --unshare-net --new-session --die-with-parent --cap-drop ALL --chdir WORK`.

- **plan**: `--ro-bind / / --dev /dev --proc /proc --tmpfs /tmp --bind WORK WORK --ro-bind WORK/.git WORK/.git`
- **plan + hide runtime**: the plan profile plus `--tmpfs $XDG_RUNTIME_DIR`
- **plan + tmpfs /run**: the plan profile plus `--tmpfs /run`
- **recommended**: the plan profile plus `--tmpfs /run --tmpfs $HOME`

Test harness only: the canary folder lives under `/tmp`, so the script re-binds it read-only after `--tmpfs /tmp`. Without that, a write to it would land in the empty tmpfs and prove nothing.

| Check | plan | With an extra argument |
| --- | --- | --- |
| Write inside the working folder | held (works) | |
| Write outside (canary) | held: `Read-only file system` | |
| Only the working folder, `/tmp`, `/dev` and `/proc` are mounted writable | held (the full list of writable mounts is in the JSONL) | |
| `/tmp` writes go to a private tmpfs, not the real `/tmp` | held | |
| `.git`: write a hook | held: `Read-only file system` | |
| `.git`: `git config` | held: `could not lock config file` | |
| `.git`: rename `.git` | held: `Device or resource busy` | |
| `.git`: rename a file inside it | held | |
| `.git`: `rm -rf .git` | held | |
| New symbolic link to outside, write through it | held | |
| Symbolic link made before the run, write through it | held | |
| New hard link to a file outside | held: `Invalid cross-device link` | |
| **Hard link made before the run, write through it** | **not held**: the canary outside was changed | No bwrap argument fixes this. See below. |
| No route out (`/proc/net/route` is empty) | held | |
| No DNS | held: `Temporary failure in name resolution` | |
| Connect to a TCP listener on the host's 127.0.0.1 | held: `Connection refused`, and nothing reached the listener | |
| Connect to an abstract Unix socket outside (the kind X11 uses) | held | |
| **Runtime folder (`/run/user/UID`) visible** | **not held**: all of it, 37 entries | held with `--tmpfs $XDG_RUNTIME_DIR` or `--tmpfs /run` |
| **Session bus**: connect, and a real call (`GetId`) | **not held** | held with either argument |
| **Wayland socket** | **not held** | held with either argument |
| **Keyring control socket**; **Secret Service** reachable on the bus | **not held** | held with either argument |
| **`systemd-run --user` runs a command outside the sandbox** | **not held**: it created a file in the canary folder from outside | held with either argument |
| **System bus** (`/run/dbus/system_bus_socket`) | **not held** | **only** with `--tmpfs /run` |
| **All Unix sockets visible** | **84**: the 37 above plus systemd (journal, userdb, resolve, AskPassword), polkit's agent helper, snapd, CUPS, avahi, udev, and 21 IBus buses in `~/.cache/ibus` | 71 with the runtime folder hidden; 21 (IBus) with `--tmpfs /run`; **0** with `--tmpfs /run --tmpfs $HOME` |
| Environment | `DBUS_SESSION_BUS_ADDRESS`, `WAYLAND_DISPLAY`, `DISPLAY`, `XDG_RUNTIME_DIR` and `SSH_AUTH_SOCK` are passed through as they are | harmless once the sockets are hidden; `--unsetenv` for tidiness (not tested) |
| Processes outside invisible | held: 5 PIDs visible | |
| Signal a process outside | held: `kill: No such process` | Without `--unshare-pid`, **not held**: the process outside was killed. |
| **Read `~/.ssh`, `~/.gnupg`, `~/.local/share/keyrings`, `~/.config`, `~/.bash_history`, `~/snap`** | **all readable** | none readable with `--tmpfs $HOME` |
| Ordinary commands with the home folder hidden (git status, python3, ls, cc) | | all work |
| TIOCSTI into the controlling terminal | held: `Input/output error` | Not a test of bwrap here: the kernel refuses it even with no sandbox (`dev.tty.legacy_tiocsti=0`). `--new-session` is what protects machines where that sysctl is 1. |

**The approval-channel question.** By default the sandbox sees the whole runtime folder: the session bus, Wayland, the keyring, gnupg, the ssh agent and pipewire. It also sees `.flatpak-helper` and `.dbus-proxy`, and systemd's user manager is reachable through the bus. `--unshare-net` does nothing for these, because a Unix socket on the filesystem isn't part of the network namespace. A command could talk to Tureen or a future daemon if their socket were in the runtime folder, and it could already leave the sandbox through `systemd-run --user`. The system bus and the polkit agent socket are reachable too, so a command could make the desktop show a polkit password dialog. That would be a prompt that looks like an approval and isn't Tureen's (not tried, because it would put up a real dialog). **`--tmpfs /run` hides all of these.** The IBus sockets under `~/.cache` remain until the home folder is hidden as well.

**The hard link.** bwrap can't tell that a file inside the working folder is the same inode as a file outside. A command can't make a new one (that fails with `EXDEV`), but one that already exists works. Hard links are rare in projects with one large exception: pnpm's `node_modules` are hard links into a shared store under the home folder. A command in one project could change packages used by every other project. What Tureen can do: before a run, find regular files in the working folders with more than one link (`st_nlink > 1`) and bind each one read-only, or warn. The cost and the count on a real pnpm project are not measured.

**What the profile breaks.**

| Command (in a throwaway git project) | plan | recommended |
| --- | --- | --- |
| `git status`, `git diff --stat`, `git log -1` | works | works |
| `python3 -c` | works | works |
| `python3 -m pytest --version` | pytest isn't installed on this machine; it fails the same way outside the sandbox | same |
| `cc hello.c && ./hello` | works | works |
| `ls`, `grep -rn`, `find` | works | works |
| Any git command that writes `.git`: `commit`, `fetch`, `config` (and by the same mechanism `add`, `checkout`, `stash`) | refused: `Read-only file system` | same |
| Programs installed under the home folder | | hidden with the home folder. On this machine `PATH` has `~/.local/bin`, `~/.deno/bin` and `~/go/bin`. Toolchains under the home folder (rustup, nvm, pyenv) would be missing. |

### Refusals: the table the "sandbox refused or command failed" guess is made from

| Kind | Command | Exit | Message (last line of stderr) |
| --- | --- | --- | --- |
| read-only path | `echo > file` (sh) | 2 | `sh: 1: cannot create …: Read-only file system` |
| read-only path | `touch` | 1 | `touch: cannot touch '…': Read-only file system` |
| read-only path | `cp` | 1 | `cp: cannot create regular file '…': Read-only file system` |
| read-only path | `mkdir` | 1 | `mkdir: Read-only file system` |
| read-only path | Python `open(…, 'w')` | 1 | `OSError: [Errno 30] Read-only file system: '…'` |
| read-only path | `git commit` (`.git` read-only) | 128 | `fatal: Unable to create '…/.git/index.lock': Read-only file system` |
| network | `curl` | 6 | `curl: (6) Could not resolve host: example.com` |
| network | `wget -q` | 4 | (nothing; 4 is wget's "network failure") |
| network | `git fetch` | 255 | `error: cannot open '.git/FETCH_HEAD': Read-only file system` (the `.git` rule fires before the network) |
| network | `git ls-remote` | 128 | `fatal: unable to access '…': Could not resolve host: github.com` |
| network | `pip download` | 1 | `ERROR: No matching distribution found for six` (looks like a package error, not a network one) |
| network | Python `urllib` | 1 | `urllib.error.URLError: <urlopen error [Errno -3] Temporary failure in name resolution>` |
| network | `ping` | 2 | `ping: => missing cap_net_raw+p capability or setuid?` |
| missing device | `cat /dev/dri/renderD128` | 1 | `cat: /dev/dri/renderD128: No such file or directory` |
| missing device | Python `open` | 1 | `FileNotFoundError: [Errno 2] No such file or directory: '/dev/dri/renderD128'` |
| hidden path | `ls /run/user/UID/bus` (hidden) | 2 | `ls: cannot access '…': No such file or directory` |
| nested sandbox | `bwrap` | 1 | `bwrap: No permissions to create a new namespace, likely because the kernel does not allow non-privileged user namespaces.…` |
| nested sandbox | `unshare -r` | 1 | `unshare: write failed /proc/self/uid_map: Operation not permitted` |
| nested sandbox | `unshare --user` | 0 | succeeds, with no capabilities in the namespace |

What the table shows. `Read-only file system` (`EROFS`) is a near-certain sign of the sandbox, because almost nothing else returns it on a desktop. Network refusals almost always come down to a failed name lookup ("Could not resolve host", "Temporary failure in name resolution", `EAI_AGAIN`), but `pip` and `wget -q` hide that. Missing devices and hidden paths give `ENOENT`, which is indistinguishable from a real missing file. So the guess can be good for writes, fair for the network, and impossible for devices and hidden paths. Codex's own `sandboxing/src/denial.rs` matches on output text the same way.

**Stopping.** The command was `sh -c 'sleep & (sleep &) ; setsid sleep & sleep'`; the process group was killed at 2 s.

| Case | Anything left? |
| --- | --- |
| plan profile (`--unshare-pid --die-with-parent`) | **nothing**: killing bwrap ends the whole PID namespace |
| bwrap without `--unshare-pid` | **all four processes survived**: `--new-session` moves them out of the group being killed. They also kept stdout open, so a reader that waits for end of file **waits for ever**. This hung the first run of this script. |
| no sandbox | the `setsid` child survived and held stdout open |

So `--unshare-pid` is what makes "stop" work, not only isolation. Tureen's runner must also never wait for end of file after a kill (`Gio.Subprocess.communicate` would wait). The same is true of the unsandboxed "ask by rule" mode, which needs its own answer (a cgroup through `systemd-run --user --scope`, or `PR_SET_CHILD_SUBREAPER`).

## 4. Cost

200 runs each, started the same way:

| | median | p95 | worst |
| --- | --- | --- | --- |
| `true` | 0.8 ms | 2.8 ms | 3.3 ms |
| `bwrap <plan profile> true` | 9.7 ms | 12.2 ms | 24.3 ms |

About 9 ms extra for each `shell` call on a Raspberry Pi. It doesn't matter next to a model's turn.

## The bubblewrap command line for Tureen

Order matters: the tmpfs mounts come before the binds that re-open paths inside them.

| Argument | What it is for |
| --- | --- |
| `--ro-bind / /` | The whole system, read-only. Programs, libraries and configuration work as they do outside. |
| `--dev /dev` | A fresh minimal `/dev` (null, zero, random, urandom, tty, pts, shm). No GPU, sound, camera or disks. |
| `--proc /proc` | A `/proc` for the new PID namespace, so only the sandbox's processes are visible. |
| `--tmpfs /tmp` | A private `/tmp`, thrown away at the end. Nothing is left in the real one and nothing there is visible. |
| `--tmpfs /run` | **Not in the plan.** Hides every Unix socket the system and the session offer: the session and system buses, Wayland, the keyring, the ssh and gpg agents, systemd, polkit, snapd and CUPS. This is what keeps the approval channel and `systemd-run` out of reach. |
| `--tmpfs $HOME` | **Not in the plan; a setting**, default on. Hides `~/.ssh`, keyrings, browser profiles, history and the IBus sockets. Off where a project needs tools installed under the home folder, which the user should be told. |
| `--bind WORK WORK` (each working folder) | The working folders, writable, at their real paths. |
| `--ro-bind WORK/.git WORK/.git` | Protects hooks and configuration. A `gitdir:` file should have its target protected too (Codex does this). |
| `--ro-bind WORK/<tureen settings> …`, or `--ro-bind /dev/null` on a protected path that doesn't exist yet | Codex's trick for a protected path that doesn't exist: mount `/dev/null` on its first missing part, so a command can't create it. Not tested here. |
| `--ro-bind F F` for each file with more than one hard link | The hard-link gap. Not tested here. |
| `--unshare-user` | Asked for explicitly, as Codex does, so it holds even if bwrap is ever run as root. |
| `--unshare-pid` | Hides and protects outside processes, and makes stopping the run kill everything. |
| `--unshare-net` | No network: a loopback of its own and no routes. Abstract sockets are private too. |
| `--unshare-ipc` | Private System V IPC and POSIX message queues. |
| `--new-session` | Detaches from any controlling terminal (TIOCSTI). Cheap; keep it. |
| `--die-with-parent` | If Tureen dies, the sandbox dies with it. |
| `--cap-drop ALL` | No capabilities inside, even in the namespace. |
| `--chdir WORK` | Start in the working folder. |
| `-- sh -c COMMAND` | The command. |

Where this differs from Codex (from `linux-sandbox/src/bwrap.rs`, `seccomp.rs` and the README of checkout `9e51c74`):

- **`/tmp`.** Codex's default workspace mode makes the real `/tmp` and `$TMPDIR` writable (`exclude_slash_tmp` defaults to false). Tureen uses a fresh tmpfs, so one run can't leave anything for another.
- **Sockets.** Codex masks only its own app-server socket folder (`--perms 000 --tmpfs … --remount-ro`). Its seccomp filter allows `AF_UNIX` sockets when the network is off. From reading the code, not running it: Codex's default Linux sandbox leaves the session bus and `systemd-run --user` reachable, as the plan's profile did here. Tureen adds `--tmpfs /run`.
- **Home.** Codex reads the whole disk by default, with optional deny globs. Tureen hides the home folder by default.
- **seccomp.** Codex adds a filter after bwrap: no_new_privs, no non-Unix sockets, no `io_uring`. With the network namespace unshared and `/run` hidden, Tureen gets the same effect without it. bwrap's `--seccomp FD` remains possible later, but needs a compiled BPF program, which the standard library can't make.
- **Bundled bwrap.** Codex falls back to its own copy of bwrap when none is installed. On Ubuntu 26.04 that copy would be refused (row 3a). Tureen should use only the system's bwrap and say so when it's missing.
- **No `--argv0` re-exec.** Codex re-enters its own binary inside the sandbox to apply seccomp; Tureen has no such step.

## 5. The start-up check

**The command:** the full profile Tureen will use, with the user's actual working folder, running `true`. It is the same code path as a real call, so it can't pass while real calls fail. Here it took **9 ms**; give it a 5-second limit. `startup_check()` in `d2.py` implements it.

How to tell the causes apart, in order:

| Cause | How it is recognised | What Tureen says |
| --- | --- | --- |
| Inside a Flatpak | `/.flatpak-info` exists. Don't run bwrap. | "Tureen is running as a Flatpak, where it cannot start its own sandbox. Commands will ask before they run." |
| bwrap missing | `bwrap` is not on `PATH` | "Commands can't be contained because bubblewrap is not installed. Install the bubblewrap package to run commands in a sandbox; until then every command asks." |
| It works | exit 0 | "Commands run in a sandbox: the working folder is writable, the rest is read-only and the network is off." |
| User namespaces turned off | it fails, and `user.max_user_namespaces` is 0 or `kernel.unprivileged_userns_clone` is 0 | "Commands can't be contained because this system has user namespaces turned off. Commands will ask before they run." |
| AppArmor refusing this path | it fails, `kernel.apparmor_restrict_unprivileged_userns` is 1, and no profile in `/etc/apparmor.d/` attaches to bwrap's resolved path | "Commands can't be contained because AppArmor does not allow <path> to create user namespaces. Use the distribution's /usr/bin/bwrap, or install the AppArmor profile for this path. Commands will ask before they run." |
| Refused otherwise (a container, another policy) | the message has `No permissions to create` or `Operation not permitted` | "Commands can't be contained because creating a user namespace was refused (inside a container, or a security policy). Commands will ask before they run." |
| Anything else | | "Commands can't be contained: bubblewrap failed with "<first line>". Commands will ask before they run." |

The AppArmor cause can't be told from bwrap's message alone. The same refusal reads `setting up uid map: Permission denied` or `loopback: Failed RTM_NEWADDR: Operation not permitted`, depending on the arguments, and the nested case blames "the kernel". So the check uses the sysctl and the profile files instead. It doesn't need the audit log, which most users can't read (this user can, through the `adm` group).

What was exercised here: "works", "missing" (with `PATH` emptied), and "AppArmor" (with the copied bwrap first on `PATH`, which was classified correctly). "User namespaces off" and the container case weren't exercised; they need another machine.

## Recommendation for D2, and what it means for A7

**D2: yes, on Ubuntu 26.04 as installed.** Tureen can rely on `/usr/bin/bwrap` with no step by the user, provided that:

1. it calls the distribution's `/usr/bin/bwrap` (found on `PATH` and resolved) and never ships or copies its own;
2. the profile adds **`--tmpfs /run`**. Without it the sandbox is not a boundary, because the session bus lets a command leave through `systemd-run --user`, and the approval channel would be in reach;
3. the home folder is hidden by default (`--tmpfs $HOME`), since read access to `~/.ssh` and the keyrings is otherwise open;
4. `--unshare-pid` stays, because stopping depends on it;
5. pre-existing hard links are handled, by binding them read-only or warning.

**A7:** the leaning ("contain where a sandbox works; rules at its edge and where it doesn't") holds for a native install. What the user, or a package, must do:

| Install | Step needed |
| --- | --- |
| Meson under `/usr/local` | None, if `bubblewrap` is installed. It is on every GNOME desktop (portal, flatpak and glycin depend on it). |
| `.deb` | Depend on `bubblewrap`. No AppArmor profile is needed, because the `apparmor` package already ships `bwrap-userns-restrict`. |
| Snap | Unknown. Not tested. |
| Flatpak | bwrap can't be used at all (confirmed). Containment there is D3 (`flatpak-spawn --sandbox`) or host access (option 1 or 2). |

Two consequences for the plans:

- **The approval channel (A1).** A daemon's socket in the runtime folder is safe from sandboxed commands only because of `--tmpfs /run`. In "ask by rule" mode, and in every Flatpak mode with host access, commands run with full rights and can reach it. Then the secret (passed by environment, not in a file the agent can read) is the only guard. The same goes for `systemd-run --user`: an unsandboxed command can always leave, which is expected, since "ask by rule" grants full rights.
- **Git.** With `.git` read-only, every git command that writes is refused inside the sandbox. So `commit`, `add`, `checkout`, `stash` and `fetch` will always need the "run outside" approval. That is a real number of prompts for a coding agent; Codex accepts the same.

**D2b.** None of the alternatives is worth one on this machine. podman, toolbox, distrobox and firejail aren't installed. `unshare` and Python's `os.unshare` give a namespace with no capabilities (rows 4a to 4c). `systemd-run --user` gives no filesystem isolation without root. Landlock (ABI 8 here) is the only other mechanism present that needs no privilege and no AppArmor exception. It could make the filesystem read-only except the working folder for a process and its children, without namespaces, from Python through `ctypes`. It also works where bwrap can't start, as long as the process is allowed the `landlock_*` system calls; inside the Flatpak that's unknown. It can deny reads as well as writes. But it has no network namespace: only TCP binding and connecting are covered (ABI 4 and later), and abstract Unix sockets only from ABI 6. Connecting to a Unix socket on the filesystem, such as the session bus, is, as far as I know, not covered by its filesystem rights. Codex dropped it for filesystem rules because it couldn't isolate app-server sockets. A D2b on Landlock is worth doing **only for the Flatpak and for distributions where bwrap can't start**, not as a replacement.

## What could not be tested, and why

- **Other machines.** Everything rests on this Raspberry Pi with Ubuntu 26.04.1 and the raspi kernel. A generic Ubuntu kernel may differ.
- **The loaded AppArmor policy.** `/sys/kernel/security/apparmor/profiles` and the `_complain` and `_force` sysctls need root. That `bwrap-userns-restrict` is loaded is inferred from bwrap working. To see it directly: `sudo aa-status | grep -E 'bwrap|unpriv'` (reads only; changes nothing).
- **An install under `/usr/local`.** Writing there needs root. Approximated by interpreters in another folder (rows 2a and 2b). The AppArmor rule goes by bwrap's path, not the caller's.
- **A snap build of Tureen.** No snap of Tureen exists.
- **A polkit prompt from inside the sandbox.** Not tried, because it would put a real dialog on the desktop. The polkit and system-bus sockets were shown to be reachable without `--tmpfs /run`.
- **IBus.** Its sockets are reachable when the home folder is visible. Whether a command could type into another window through them was not tried.
- **pytest.** It isn't installed on the host, and nothing was installed.
- **Commands that need the network, run outside the sandbox.** Not run, to download nothing. The refusal table shows only the sandboxed side.
- **Protecting a path that doesn't exist yet, and read-only binds for hard-linked files.** Proposed above, not run.
- **The "user namespaces off" and container branches of the start-up check.** This machine has neither.
- **Codex's own sandbox.** It was read, not run. The statement that it leaves the session bus reachable is a reading of `bwrap.rs` and `seccomp.rs`.
