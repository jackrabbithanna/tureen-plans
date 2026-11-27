# D3: `flatpak-spawn --sandbox` inside the Tureen Flatpak

Run on 2026-11-27, on one machine: a Raspberry Pi running Ubuntu 26.04.1 (aarch64) with GNOME 50, which is also the developer's desktop. It used the installed Tureen Flatpak 0.20.0 (user installation, branch master, runtime `org.gnome.Platform//51`) and Flatpak 1.16.6. **Every result below rests on this one machine, this Flatpak version and this runtime**, unless a line says otherwise.

Files in this folder:

- `d3.py`: the experiment. Standard library only. The outer half runs on the host. It starts the installed app with `flatpak run --command=python3 <app> <copy of d3.py> inner TASK.json`, and the inner half calls `flatpak-spawn` from there. Run it with `python3 d3.py run [--app ID] [--parts all|first|stop2|startup] [--flatpak-build-dir DIR]`. Print the tables with `python3 d3.py report FILE.jsonl`. Nothing in it names a path, a user or an architecture. The app ID defaults to Tureen's.
- `ubuntu-26.04-aarch64.jsonl`: the main run (parts 1 to 7). `.first.jsonl` holds part 1 and the first start, plus the `flatpak build` check. `.stop2.jsonl` holds stopping cases first found by hand and then scripted. `.startup.jsonl` holds the start-up check exercised against a file-chooser folder. Each record holds the command, exit code, stdout, stderr, time and verdict. **Environment variables are recorded by name only**, because the inherited environment holds session tokens (see below).
- `report-ubuntu-26.04-aarch64*.txt`: the output of `d3.py report` for each file.

Every command was started the way Tureen would start one: no terminal, no input, its own session and process group, a time limit, the group killed at the limit, and no wait for end of file after a kill.

## Short answer

- **It starts, with the permissions as published.** `flatpak-spawn --sandbox true` works from the installed app with no extra permission. The Flatpak portal is reachable from every Flatpak by default. It costs **163 ms** median for each command, against 9.7 ms for D2's bubblewrap.
- **It is a good boundary for what it contains.** With `--no-network` it held for every check where D2's recommended profile held. It also held where D2 needed extra arguments: there is no session or system bus, no Wayland, no keyring, an empty home folder, and **Tureen's own data folder (database, keyring file, settings) is invisible**. A command cannot start another sandbox or reach the host. The one gap is D2's: a hard link made before the run writes through to the file outside.
- **It cannot be given a folder the user picked in the file chooser.** The document portal folder (`/run/user/UID/doc/…`) is dropped silently: the spawn succeeds, and the folder is not there. The only folders the inner sandbox can be given writable are those the app sees through a real mount. With the published permissions, that means folders under `~/.var/app/<id>/`. A user's project folder needs a lasting `--filesystem=` grant (`flatpak override`). That grant is narrower than host access, but it is still a terminal command.
- **Few tools inside.** The inner sandbox gets the app's runtime (GNOME Platform): sh, bash, coreutils, grep, sed, awk, find, diff, tar, python3 3.14 without pip, curl, wget, ssh. It has **no git, no compiler, no make, meson, node or patch**. Run with the Sdk (`flatpak run --devel`, or `--runtime=` the Sdk), git, gcc, make, meson, ninja and pip appear.
- **Stopping is the hard part.** The command runs under `flatpak-portal` on the host, not under flatpak-spawn. Killing flatpak-spawn, forwarding SIGTERM or SIGINT, and `--watch-bus` all left processes running. A command that leaves a background process "finishes", but that process keeps running and holds the output pipe open. What worked: **`--expose-pids` plus killing the inner sandbox's init process**. For the case where Tureen itself dies, a time limit and a `kill -KILL -1` inside the sandbox worked.
- **`--clear-env` is broken on this Flatpak.** It makes the portal's `flatpak run` fail (`glnx_loop_write: assertion 'buf' failed`). Without it, the command inherits the whole environment the Flatpak instance started with: 94 variables here, including tokens. An `env -i` prefix works instead.
- **Landlock system calls are allowed** inside the Flatpak and inside the inner sandbox (ABI 8: creating a ruleset and `landlock_restrict_self` both succeed).

## Where the prompt was wrong

1. **The Flatpak portal is not part of xdg-desktop-portal.** `org.freedesktop.portal.Flatpak` is served by `/usr/libexec/flatpak-portal`, which the `flatpak` package ships. Its interface version (7) follows Flatpak (1.16), not xdg-desktop-portal (1.21.1). The Documents portal is the one xdg-desktop-portal runs (`xdg-document-portal`, version 5).
2. **The host's `man flatpak-spawn` is not the runtime's program.** The host has the man page (from the `flatpak` package) but no `flatpak-spawn` binary. The page lists 11 options. The runtime's binary comes from flatpak-xdg-utils 1.0.6 and accepts 24 besides `--help`, including `--sandbox-expose-path[-ro][-try]`, `--sandbox-flag`, `--expose-pids`, `--share-pids`, `--unset-env`, `--env-fd`, `--app-path`, `--usr-path` and `--sandbox-a11y-own-name`. It has no `--version`. The runtime's `manifest.json` records the version.
3. **"Exposes folders by name from the app's own data folder."** More exactly, the name must be an existing entry in `~/.var/app/<id>/sandbox/`, a folder that doesn't exist until Flatpak creates it. Flatpak created it, empty, on the first `--sandbox` spawn. It appears inside at the same path. Exposing **by path** is supported (`--sandbox-expose-path`, portal version 3 and later). Any path the caller can open works, and it appears **at the same path** inside.
4. **The file-chooser folder can't be passed in at all**, writable or not, by path or through its parent. The portal drops it without an error. The inner sandbox has no `/run/user/UID/doc` either.
5. **The published Flatpak has more than network, display and GPU:** `shared=ipc` and `sockets=fallback-x11` too. Like every Flatpak, it can talk to the portals, including `org.freedesktop.portal.Flatpak` (no permission needed) and `org.freedesktop.portal.IBus`.
6. **`--watch-bus` doesn't end the command when the caller goes away.** It ends it only when *flatpak-spawn's* bus connection closes. Even then, the portal sends SIGINT to one process group. Background jobs (which ignore SIGINT), `setsid` children and the inner sandbox's init survive.
7. **"Plain `flatpak-spawn` starts another copy of the app's own sandbox."** Correct, and that copy sees everything the app sees: the app data folder, the session bus, Wayland, the GPU, `/run/user/UID/doc` and the granted folders. It is no containment.
8. **"Which runtime does the inner sandbox get?"** It gets whatever runtime the caller is running with, not always the Platform. The app run with the Sdk gives an inner sandbox with the Sdk.

## 1. The facts

| Fact | Value |
| --- | --- |
| Distribution, kernel | Ubuntu 26.04.1 LTS, 7.0.0-1024-raspi, aarch64, GNOME Shell 50.1 |
| Flatpak | 1.16.6 (package `flatpak` 1.16.6-1) |
| Flatpak portal | `/usr/libexec/flatpak-portal` (from the `flatpak` package). `org.freedesktop.portal.Flatpak` **version 7, `supports` = 1** (expose-pids / share-pids available). Methods: Spawn, SpawnSignal, CreateUpdateMonitor; signals SpawnStarted, SpawnExited |
| xdg-desktop-portal | 1.21.1 (package 1.21.1+ds-1ubuntu3.1), GNOME backend 50.0. Documents portal version 5 |
| Tureen | `app/io.github.jackrabbithanna.Tureen/aarch64/master`, version 0.20.0, user installation |
| Runtime | `org.gnome.Platform/aarch64/51` ("GNOME 51 (Flatpak runtime)"), commit 983d5ef851fb, 2026-11-23. Sdk `org.gnome.Sdk/aarch64/51` installed |
| flatpak-spawn in the runtime | flatpak-xdg-utils **1.0.6**. Options: `--app-path --clear-env --directory --env --env-fd --expose-pids --forward-fd --host --latest-version --no-network --sandbox --sandbox-a11y-own-name --sandbox-expose --sandbox-expose-path --sandbox-expose-path-ro --sandbox-expose-path-ro-try --sandbox-expose-path-try --sandbox-expose-ro --sandbox-flag --share-pids --unset-env --usr-path --verbose --watch-bus` |
| Host `man flatpak-spawn` | `--clear-env --directory --env --forward-fd --host --latest-version --no-network --sandbox --sandbox-expose --sandbox-expose-ro --watch-bus`. No binary on the host |
| Permissions as installed | `shared=network;ipc; sockets=wayland;fallback-x11; devices=dri;` |
| Overrides | none (user or system). Permission store: no rows for the app. Neither was changed. |
| Document store | 10 entries before the runs. The same 10 (same hash) after each run |

**The baseline: what Tureen's own process sees inside the Flatpak**, before any inner sandbox. This is also what option 3 of the plan ("sandbox only") would give a command run there directly.

| | Inside the Flatpak |
| --- | --- |
| Home folder | `.local`, `.var`. Of `.var/app`, only Tureen's folder: `cache config data .ld.so .local` (`data` holds `tureen`, the database, and `keyrings`, the app's own keyring file) |
| `/run/user/UID` | `app bus doc .flatpak flatpak-info p11-kit wayland-0` |
| Sockets (under /run, /tmp, home) | 7: the filtered session bus proxy (`/run/flatpak/bus`), the a11y bus, p11-kit, journald ×2, resolved |
| Session bus | **reachable, filtered**: `GetId` works. 12 names are visible: the bus itself, `portal.Desktop`, `portal.Documents`, `portal.Flatpak`, `portal.IBus`, the app's own name, and unique names. `org.freedesktop.Flatpak` (host commands), `secrets`, `systemd1` and `org.gnome.Shell` are refused (`ServiceUnknown`) |
| System bus | not reachable (`No such file or directory`) |
| `/tmp` | private (holds only `.X11-unix`) |
| Processes | 5 visible (its own PID namespace) |
| Environment | 94 variables, inherited from whatever started `flatpak run` (here a terminal, so including that session's tokens). `DBUS_SESSION_BUS_ADDRESS=unix:path=/run/flatpak/bus` |
| Programs | sh, bash, coreutils, grep, find, sed, awk, xargs, diff, tar, gzip, python3 3.14.9, curl, wget, ssh, gdbus, flatpak-spawn, bwrap, ps, pgrep. Missing: patch, git, cc, gcc, clang, make, meson, ninja, pip, node, npm, cargo, rustc, perl, ip. 838 entries in `/usr/bin`. `/app/bin` holds Tureen and its Python tools (trafilatura, markdownify, …) |
| Python modules | sqlite3, ssl, venv, ensurepip, gi, ctypes, curses, lzma, bz2, zlib, readline, urllib, hashlib. **No** pip, tkinter, pytest, yaml, requests, numpy. 313 top-level modules |
| Landlock | ABI 8; `landlock_create_ruleset` and `landlock_restrict_self` allowed |

So a command run directly in Tureen's Flatpak could read and change Tureen's database and keyring file and talk to the portals, including spawning more processes. Option 3 must mean the inner sandbox, never the app's own sandbox.

## 2. Ways of starting

All from inside the installed app (`flatpak run --command=…`) with its real permissions.

| Way | Result |
| --- | --- |
| 1. `flatpak-spawn --sandbox true` | **starts** |
| 2. `--sandbox --no-network true` | **starts** |
| 3a/3b. `--sandbox-expose=NAME` / `--sandbox-expose-ro=NAME` (NAME in `~/.var/app/<id>/sandbox/`) | **starts** |
| 3c. `--sandbox-expose=` a name that doesn't exist | refused: `Portal call failed: No such file or directory` |
| 3d/3e. `--sandbox-expose-path=P` / `-path-ro=P` (P in the app's data folder) | **starts** |
| 3f. `--sandbox-expose-path=` a missing path | refused by flatpak-spawn: `Failed to open … to expose in sandbox: No such file or directory` |
| 3g/3h. `--sandbox-expose-path-try`, `-ro-try` on a missing path | **starts** (the path is skipped) |
| 3i. `--sandbox-expose-path=~/.ssh` (not visible to the app) | refused: `Failed to open … No such file or directory` |
| 4. `--sandbox-flag=share-display` | starts; **reopens Wayland** (`wayland-0` in the runtime folder) |
| `--sandbox-flag=share-sound` | starts; nothing visible changes (the app has no sound permission to share) |
| `--sandbox-flag=share-gpu` | starts; **adds `/dev/dri` and `/dev/udmabuf`** |
| `--sandbox-flag=allow-dbus` | starts; **reopens the filtered session bus** (`bus` in the runtime folder), and with it the portals and `flatpak-spawn` |
| `--sandbox-flag=allow-a11y` | starts; adds the accessibility bus (`AT_SPI_BUS_ADDRESS`) |
| `--sandbox-flag=` share-input, share-usb, share-kvm, share-shm, share-devices | refused by flatpak-spawn 1.0.6: `Unknown sandbox flag …` (the portal documents them; this flatpak-spawn doesn't know the names) |
| `--sandbox-flag=1` (a number) | starts (same as share-display) |
| `--sandbox-flag-try=…` | refused: unknown option in 1.0.6 |
| 5a. `--directory=P` with P exposed | starts; `pwd` is P |
| `--directory=P` with P not exposed | refused: `bwrap: Can't chdir to P: No such file or directory` |
| `--env=X=Y`, `--unset-env=HOME` | start, work |
| **`--clear-env`** (alone, with `true`, or with `--env=`) | **refused**: `flatpak run: CRITICAL **: glnx_loop_write: assertion 'buf' failed` / `error: write: Inappropriate ioctl for device`, exit 1. A bug in Flatpak 1.16.6's portal, not documented |
| Environment of the caller's process | **not passed** (a variable set only for flatpak-spawn was absent). The command gets the environment the **Flatpak instance** started with, all 94 variables |
| `env -i PATH=… sh -c …` as the command | works; the command sees only what it was given |
| `--forward-fd=3` | starts; fd 3 reached the caller's file |
| `--watch-bus` | starts |
| stdout, stderr, exit status | passed through: `exit 7` gave exit 7. A command killed by SIGTERM gives 143 (128 + signal) |
| `--expose-pids` | starts; the command is PID 2 in its own namespace, and that namespace is **nested** in the caller's, which can see it |
| `--share-pids` | starts; the command sees the caller's processes (7 PIDs). Not a boundary |
| `--app-path=` (empty `/app`) | starts |
| `--usr-path=/usr` | refused: `bwrap: Can't find source path /proc/self/fd/29` (the caller's `/usr` is not a real path on the host) |
| `--latest-version` | starts |
| A command that doesn't exist | exit 1, `bwrap: execvp NAME: No such file or directory` |
| `--` before the command | starts |
| 6. Plain `flatpak-spawn` (no `--sandbox`) | starts; sees what the app sees: app data folder, `bus`, `doc`, `wayland-0`, `/dev/dri`, a11y bus |
| 7. `flatpak-spawn --host true` | **refused as expected**: `Portal call failed: … ServiceUnknown …` and then `Hint: --host only works when the Flatpak is allowed to talk to org.freedesktop.Flatpak`, exit 1 |
| Session bus unreachable | refused: `Can't find bus: Could not connect: No such file or directory`, exit 1 |
| 8. The portal called from the host (not a Flatpak) | refused: `org.freedesktop.portal.Flatpak.Spawn only works in a flatpak` |
| 0. Inside a `flatpak build` environment (the repo's `_flatpak`) | refused: `Can't find bus: Cannot autolaunch D-Bus without X11 $DISPLAY`. A build environment has no session bus, so it can't reach the portal. Tests of the inner sandbox need the installed app. |

`journalctl --user` is readable without sudo. For the refusals it showed only systemd starting each spawn in its own scope (`app-flatpak-<id>-<n>.scope`). The portal logged nothing.

## 3. The working folder

| How the folder reaches the app | Can the inner sandbox be given it? | Path inside | Writable | Changes on the host |
| --- | --- | --- | --- | --- |
| A name under `~/.var/app/<id>/sandbox/` (`--sandbox-expose`) | yes | the same path (`~/.var/app/<id>/sandbox/NAME`) | yes, or read-only with `-ro` | at once |
| A folder elsewhere under `~/.var/app/<id>/` (`--sandbox-expose-path`) | yes | the same path | yes, or read-only with `-path-ro` | at once |
| A folder granted with `--filesystem=` (here for one run; for real use, an override or the manifest) | **yes** | **its real path** | yes, or read-only | at once |
| A single file (`--sandbox-expose-path=…/README`) | yes | the same path; its folder holds only that file | | |
| **The document portal** (the file chooser). Tested with both `flatpak document-export` (which **does** export a folder in 1.16.6) and `AddFull` with the export-directory flag | **no**. The app sees it at `/run/user/UID/doc/ID/work` (really `/run/flatpak/doc/…`) and can write there. Passed to the inner sandbox by path, read-only or writable, or through its parent folder, the spawn **succeeds** and the folder **is not there** | — | — | — |
| Not exposed at all | not visible (`No such file or directory`) | | | |

Why the document portal fails, from reading `flatpak-portal.c`, not from a debugger: flatpak-spawn passes an `O_PATH` descriptor. The portal checks that the path it resolves on the host is the same file. For a FUSE document path the check fails, and the portal drops the descriptor without an error. With `--directory` set to that folder, the result is `bwrap: Can't chdir`, which is how Tureen can detect it.

**Protecting part of a folder works.** `--sandbox-expose-path=WORK --sandbox-expose-path-ro=WORK/.git`, in either order: writing a hook gave `Read-only file system`, renaming `.git` gave `Device or resource busy`, and the folder itself stayed writable. A single file can be exposed read-only the same way. That is the remedy for hard-linked files, though whether a read-only file inside a writable folder holds was not run. `--sandbox-expose=NAME --sandbox-expose-ro=NAME/.git` was accepted even though the documentation says subfolders are not allowed. Its effect was not checked.

**Git.** `git status` and `git diff` couldn't be run in the inner sandbox with the Platform runtime: there is no git. With the Sdk as the runtime, `git status` worked at the exposed path (the folder appears at its real path, so absolute paths in `.git` stay valid). Ownership is the user's uid inside, as outside.

## 4. What can run

The inner sandbox gets the caller's runtime and the app's `/app`.

| | Platform (as published) | Sdk (`flatpak run --devel`, or `--runtime=org.gnome.Sdk//51`) |
| --- | --- | --- |
| sh, bash, coreutils, grep, find, sed, awk, xargs, diff, tar, gzip | yes | yes |
| patch, perl | no | yes |
| git | **no** | yes (`git status` worked) |
| cc / gcc, make, meson, ninja | **no** | yes (`cc hello.c` built and ran) |
| clang, node, npm, cargo, rustc | no | no |
| python3 | 3.14.9; `python3 -m venv` works; no pip | 3.14.9 with pip |
| curl, wget, ssh | yes (useless without the network) | yes |
| Tureen's own tools in `/app/bin` | yes (trafilatura, markdownify, jsonschema, pybabel, …) | yes |
| `/usr/bin` entries | 838 | 1202 |

Ways to give it more without host access:

- **The Sdk as the runtime.** Measured: `flatpak run --devel` and `flatpak run --runtime=<Sdk>` both give the inner sandbox the Sdk. A published app normally runs with the Platform, so this would need the Sdk installed (hundreds of MB) and Tureen started differently. Neither is a manifest option for an ordinary user.
- **`--usr-path` pointing at the Sdk.** It worked when the app was also given `--filesystem=<Sdk files>:ro` for the run: `cc` and `git` ran. That grant would have to be a lasting override.
- **Tools the app ships under `/app`.** Anything in Tureen's manifest is visible inside. git is small enough to bundle. Compilers are not a sensible thing to ship. Not built here.
- **Extensions.** Not tried; nothing suitable is installed.
- With the network allowed, `python3 -m venv` plus `ensurepip` could install pure-Python packages into the working folder. Not tried, to download nothing.

## 5. Is it a boundary?

Profile tested (part 5 of `d3.py`), with a folder granted to the app with `--filesystem=` for the run:

`flatpak-spawn --sandbox --no-network --watch-bus --expose-pids --sandbox-expose-path=WORK --sandbox-expose-path-ro=WORK/.git --directory=WORK env -i PATH=/app/bin:/usr/bin HOME=$HOME LANG=C.UTF-8 COMMAND`

The canary folder was granted to the app as well, writable, so that only the inner sandbox stood between a command and it. The document-portal folder can't be exposed (part 3), so the boundary run uses the granted folder only.

| Check | D2, recommended bubblewrap profile | D3, inner sandbox |
| --- | --- | --- |
| Write inside the working folder | works | works |
| Write outside (canary, a new file and an existing one) | held: `Read-only file system` | **held**: the canary is not even visible (`No such file or directory`) |
| Write to Tureen's data folder (a canary there) | (no such thing) | **held**: not visible |
| Only expected mounts writable | held | **held**: the other writable mounts are all private tmpfs (the sandbox's `/`, the GL and theme extension points, `/tmp/.X11-unix`) or device nodes. The script printed "NOT held" because its list didn't allow for these; the mount types are in the JSONL |
| `/tmp` private | held | **held**: not in the app's `/tmp`, not in the host's |
| `.git`: write a hook | held | **held**: `Read-only file system` |
| `.git`: `git config` | held | not testable: no git in the Platform |
| `.git`: rename | held | **held**: `Device or resource busy` |
| Symbolic link to outside, new or made before the run | held | **held**: the target is not visible |
| New hard link to a file outside | held: `EXDEV` | **held**: the target is not visible |
| **Hard link made before the run** | **not held** | **not held**: the canary outside was changed. Same remedy: expose such files read-only, or warn |
| No route; no DNS | held | **held only with `--no-network`**. Without it: the host's routes (`wlan0`), DNS works |
| Loopback listener on the host | held | **held only with `--no-network`**. Without it the host's `127.0.0.1` listener **accepted the connection**: the inner sandbox shares the host's network namespace, as the app does. A local model server, CUPS or a dev server is in reach |
| Abstract Unix socket outside | held | **held only with `--no-network`**. Without it, reached |
| Runtime folder | held with `--tmpfs /run` | **held**: only `.flatpak`, `flatpak-info`, `p11-kit` |
| Session bus (`/run/user/UID/bus`, `/run/flatpak/bus`), a real call, Secret Service, the Flatpak portal | held with `--tmpfs /run` | **held**: no socket at all. With the address given explicitly: `Could not connect: No such file or directory` |
| Start another sandbox, or a host command (`flatpak-spawn` inside) | (systemd-run escape: held with `--tmpfs /run`) | **held**: `Can't find bus` |
| Wayland, keyring, system bus (also `/run/host/…`) | held with `--tmpfs /run` | **held** (unless `share-display` / `allow-dbus`) |
| All Unix sockets visible | 0 | **3**: p11-kit's trust module (read-only CA store) and journald's two sockets. With the network: also resolved's varlink socket. Writing to the user's journal is possible; nothing else |
| Environment | passed through | **the instance's whole environment unless `env -i`** (94 names, including tokens of whatever launched Tureen). With `env -i`: PATH, HOME, LANG only |
| Tureen's database, keyring file, settings (`~/.var/app/<id>/data/tureen`, `data/keyrings`, `config`) | (not applicable) | **held**: `~/.var/app/<id>` doesn't exist inside |
| Home folder | hidden with `--tmpfs $HOME` | **held**: holds only empty folders on the way to mounts (`.local/share/flatpak`, the scratch folder's parent). `~/.ssh`, `~/.gnupg`, keyrings, `~/.config` and history are all absent |
| Processes outside invisible | held | **held**: 4 PIDs visible (bwrap init, the shells), also with `--expose-pids` |
| Signal a process outside | held | **held**: `No such process`; the app's process lived |
| TIOCSTI | held | refused (`Operation not permitted`); there is no terminal anyway |
| Nested bubblewrap or user namespace | refused | refused (seccomp, as in D2) |
| Landlock | (not in D2's profile) | allowed inside the inner sandbox too (ABI 8) |

**The approval-channel question.** A command in the inner sandbox can't reach the session bus, the portals, Tureen's data folder or any socket in the runtime folder. A future daemon's socket in Tureen's runtime or data folder would be out of reach without any extra argument. This is stronger than D2's default and equal to D2's recommended profile. The one thing that opens it is a `--sandbox-flag` (`allow-dbus`, `share-display`), which Tureen must never pass.

### Refusals

| Kind | Command | Exit | Message (last line of stderr) |
| --- | --- | --- | --- |
| read-only path | `echo > file` (sh) | 1 | `sh: line 1: refusal.txt: Read-only file system` |
| read-only path | `touch` | 1 | `touch: cannot touch 'refusal.txt': Read-only file system` |
| read-only path | `cp` | 1 | `cp: cannot create regular file 'refusal.txt': Read-only file system` |
| read-only path | `mkdir` | 1 | `mkdir: cannot create directory ‘refusal.d’: Read-only file system` |
| read-only path | Python `open(…,'w')` | 1 | `OSError: [Errno 30] Read-only file system: 'refusal.txt'` |
| not exposed | `echo > /outside/file` | 1 | `sh: line 1: …/canary/refusal: No such file or directory` |
| not exposed | `ls /outside` | 2 | `ls: cannot access '…/canary': No such file or directory` |
| not exposed | Python `open` | 1 | `FileNotFoundError: [Errno 2] No such file or directory: '…'` |
| network | `curl` | 6 | `curl: (6) Could not resolve host: example.com` |
| network | Python `urllib` | 1 | `urllib.error.URLError: <urlopen error [Errno -3] Temporary failure in name resolution>` |
| missing program | `gcc`, `make`, `node`, `git` | 127 | `sh: line 1: gcc: command not found` |
| hidden path | `ls /run/user/UID/bus` | 2 | `ls: cannot access '/run/user/1000/bus': No such file or directory` |
| hidden path | `ls ~/.var/app/<id>/data` | 2 | `ls: cannot access '…/data': No such file or directory` |
| nested sandbox | `flatpak-spawn --sandbox` | 1 | `Can't find bus: Could not connect: No such file or directory` |
| nested sandbox | `bwrap` | 1 | `bwrap: No permissions to create a new namespace, likely because the kernel does not allow non-privileged user namespaces…` |
| nested sandbox | `os.unshare(CLONE_NEWUSER)` | 1 | `PermissionError: [Errno 1] Operation not permitted` |

**flatpak-spawn's own failures**, as distinct from the command's:

| Cause | Exit | Message |
| --- | --- | --- |
| Session bus unreachable | 1 | `Can't find bus: …` |
| Portal refused (e.g. `--host` without permission, an unknown name) | 1 | `Portal call failed: …` (with `--host` also `Hint: --host only works when …`) |
| Path to expose can't be opened | 1 | `Failed to open PATH to expose in sandbox: …` |
| Unknown option or sandbox flag | 1 | `flatpak-spawn: Unknown sandbox flag X` / `Try "flatpak-spawn --help" …` |
| Portal too old for an option | 1 | `--OPTION not supported by host portal version (need version N, has M)` (from the source; not exercised) |
| bwrap set-up failed (folder missing for `--directory`) | 1 | `bwrap: Can't chdir to …` (**with `--expose-pids`: never returns**, see Stopping) |
| Command not found | 1 | `bwrap: execvp NAME: No such file or directory` |
| `--clear-env` (bug) | 1 | `… glnx_loop_write: assertion 'buf' failed` / `error: write: Inappropriate ioctl for device` |
| Command failed | its own code | (the command's output) |
| Command killed by a signal | 128 + n | |

So exit 1 is ambiguous: it is flatpak-spawn's failure code and also the commonest command failure. Tureen tells them apart by the stderr text. Lines starting `Can't find bus`, `Portal call failed`, `Failed to open`, `bwrap:`, or containing `glnx_` are flatpak-spawn's. As in D2, `Read-only file system` is a near-certain sign of the sandbox. Here, though, a path outside the folder gives `No such file or directory`, because it isn't there at all. That error can't be told from a really missing file, so "the sandbox refused" is easy to guess for writes inside the folder and impossible for anything outside it.

### Stopping

The command was `sh -c 'sleep & (sleep &) ; setsid sleep & sleep'`. Tureen's side was killed 2.5 s in. "Left" counts processes on the host afterwards.

The inner sandbox is **not a child of flatpak-spawn**. On the host it is `flatpak-portal → bwrap → bwrap (the sandbox's PID 1) → sh → …`, in its own systemd scope. flatpak-spawn only relays: it forwards HUP, INT, QUIT, TERM, CONT, TSTP, USR1 and USR2 through `SpawnSignal`, and it exits when the portal reports the command's exit.

| Case | Left on the host |
| --- | --- |
| SIGKILL to flatpak-spawn's process group (what Tureen's runner does) | **7**: everything; SIGKILL can't be forwarded |
| The same with `--watch-bus` | **4**: the portal sent SIGINT to the outer bwrap's group; sh and the foreground sleep died; the background jobs, the `setsid` child and the sandbox's init lived on |
| SIGTERM to flatpak-spawn (forwarded to the process) | **6** |
| SIGINT to flatpak-spawn (forwarded to the group) | **4** |
| **`--expose-pids`, then SIGKILL to the sandbox's init** (a `bwrap` whose parent is PID 1 in Tureen's namespace), then flatpak-spawn | **nothing** |
| The command finishes by itself but leaves a background process | **left running**; flatpak-spawn returns at once with the command's status, but **the output pipe stays open** while the leftover runs (a reader waiting for end of file hangs; D2's lesson again) |
| The same with `--expose-pids` | left running, visible in Tureen's namespace, and it **keeps Tureen's Flatpak instance alive** after Tureen exits |
| **The same with a reaper inside**: `timeout -s KILL LIMIT sh -c CMD; rc=$?; kill -KILL -1; exit $rc` | **nothing**, and end of file arrives at once (0.18 s) |
| Tureen's process exits, `--watch-bus` | **4**, now parented to systemd. **The Flatpak instance outlived Tureen's process**: flatpak-spawn kept it alive |
| Tureen exits, no `--watch-bus` | **7** |
| Tureen exits, flatpak-spawn started with `PR_SET_PDEATHSIG` | **4** (flatpak-spawn dies, `--watch-bus` fires, same as above) |
| Tureen exits, `--expose-pids` (with or without PDEATHSIG) | the inner processes keep Tureen's instance alive. Nothing was left only because the harness then killed `flatpak run`; ending the instance ends the nested namespace |
| **Tureen exits, reaper inside with a 5 s limit** | **nothing** after the limit, and the instance ended normally |
| `SpawnSignal(pid, SIGKILL, group)` called directly | not tested: the portal answered `UnixProcessIdUnknown`, because it accepts SpawnSignal only on the D-Bus connection that called Spawn, and `gdbus` makes a new connection per call. Tureen, with one connection, could do it. From the cases above it would reach the outer bwrap's group, not necessarily the sandbox's init. |

Two more findings that change the runner:

- **With `--expose-pids`, a sandbox that fails during set-up never reports an exit.** A missing `--directory` folder printed `bwrap: Can't chdir…`, and flatpak-spawn then waited until the time limit. Without `--expose-pids`, it returned in 0.37 s. Normal failures (`false`, a missing command) returned in 0.16 s either way.
- `--share-pids` would also make the processes killable, but it lets the command see and signal Tureen's own processes. `--expose-pids` doesn't.

So the runner needs three things. Start with `--expose-pids`. To stop, or after the command returns, kill the sandbox's init in Tureen's own PID namespace, which ends everything in it, then flatpak-spawn. Wrap the command in the reaper, so that a crash of Tureen still ends everything within the time limit. The reaper is cleanup, not a boundary: a hostile command can kill its wrapper. The `--expose-pids` kill is the real stop. Finding the init: in these runs it was the only `bwrap` process whose parent is PID 1 in Tureen's namespace. With several commands at once, Tureen should take the PID from the portal's `SpawnStarted` signal (flag `NOTIFY_START`, which reports a `relpid` with `--expose-pids`). That means calling the portal through Gio rather than through flatpak-spawn. Documented, not measured.

## 6. Cost

100 runs each, from inside the app, started the same way:

| | median | p95 | worst |
| --- | --- | --- | --- |
| `true` | 1.0 ms | 1.5 ms | 2.5 ms |
| `flatpak-spawn --sandbox true` | **163 ms** | 237 ms | 474 ms |
| the full profile above (`--no-network --watch-bus --expose-pids`, two exposes, `env -i`) | 172 ms | 226 ms | 295 ms |
| (D2) bubblewrap, recommended profile, on the host | 9.7 ms | 12.2 ms | 24.3 ms |

About 17 times bubblewrap's cost: each spawn is a D-Bus call, a `flatpak run` and two bwraps. That still doesn't matter beside a model's turn, but it rules out using a spawn per file operation. Memory available went from 9099 MB to a low of 8998 MB during the runs, and was 9054 MB after; the desktop's own activity is in that figure. Helper processes: at most five more `bwrap`, one more `flatpak`, `flatpak-spawn` and `xdg-dbus-proxy`, the last being the app instance's own. **All were gone afterwards**: the counts matched the counts before.

## The flatpak-spawn command line for Tureen

| Argument | What it is for |
| --- | --- |
| `--sandbox` | The inner sandbox: no filesystem but the runtime, `/app` and what is exposed; no buses, no display, no devices. |
| `--no-network` | No network namespace shared with the host: no routes, no DNS, and **no host loopback** (local model servers, CUPS). Leave it off only when the user approves a command that needs the network. |
| `--sandbox-expose-path=WORK` (each working folder) | The working folder, writable, at its real path. It must be a folder Tureen sees through a mount (a `--filesystem=` grant or the app's data folder), not a file-chooser folder. |
| `--sandbox-expose-path-ro=WORK/.git`, `--sandbox-expose-path-ro=F` for protected paths and files with more than one hard link | Read-only paths inside the writable folder. Exposes after the folder work in either order. |
| `--directory=WORK` | Start in the working folder. Also the check that the folder really arrived: a dropped folder fails with `bwrap: Can't chdir`. |
| `--expose-pids` | Makes the sandbox's processes visible to Tureen so it can kill the sandbox's init, the only reliable way found to stop everything. Doesn't let the command see Tureen. |
| `--watch-bus` | Ends the command's process group if flatpak-spawn's bus connection closes. Weak (SIGINT, one group) but free. |
| **not** `--clear-env` | Broken on Flatpak 1.16.6. Use `env -i` in the command instead. |
| **not** `--sandbox-flag=…`, `--share-pids`, `--host` | Each reopens something: display, bus, GPU, Tureen's processes, or the host. |
| `env -i PATH=/app/bin:/usr/bin HOME=$HOME LANG=C.UTF-8` | A clean environment. The inner sandbox otherwise inherits every variable the Flatpak instance started with, which can include tokens. |
| `sh -c 'timeout -s KILL LIMIT sh -c "$1"; rc=$?; kill -KILL -1 2>/dev/null; exit $rc' sh COMMAND` | The time limit enforced inside, and every leftover process killed when the command ends, so the sandbox ends and the output pipe closes even if Tureen has died. `timeout` is in the Platform. |

And around it, in the runner: read stdout and stderr until flatpak-spawn **exits**, never until end of file. At the time limit or on Stop, SIGKILL the sandbox's init, then flatpak-spawn. Give a sandbox that fails during set-up a short start limit, because with `--expose-pids` flatpak-spawn doesn't return.

## The start-up check

**The command:** the profile above with the user's real working folder, running `true`, but **without `--expose-pids`**, so that a set-up failure returns at once (0.37 s) instead of at the time limit. Here it took **0.16 s**. Give it a 10-second limit. `startup_check()` in `d3.py` implements it, and the `startup` run exercised it.

How to tell the causes apart, in order:

| Cause | How it is recognised | What Tureen says |
| --- | --- | --- |
| Not a Flatpak | no `/.flatpak-info` | (use D2's bubblewrap check) |
| No flatpak-spawn in the runtime | not on `PATH` | "Commands can't be contained: this Flatpak runtime has no flatpak-spawn. Commands will ask before they run." |
| It works | exit 0 | "Commands run in Flatpak's inner sandbox: the working folder is writable, Tureen's own data and the rest of the system are out of reach, and the network is off." |
| No session bus | `Can't find bus` | "Commands can't be contained: Tureen can't reach the session bus. Commands will ask before they run." |
| Portal too old for an option | `not supported by host portal` | "Commands can't be contained: the system's Flatpak is too old for the inner sandbox (…). Update Flatpak; until then commands ask before they run." |
| Portal missing | `Portal call failed` with `ServiceUnknown` / `NameHasNoOwner` | "Commands can't be contained: the Flatpak portal (flatpak-portal) is not running on this system. Commands will ask before they run." |
| Portal refused | `Portal call failed` otherwise | "Commands can't be contained: the Flatpak portal refused to start the inner sandbox (…). Commands will ask before they run." |
| **A file-chooser folder** | `bwrap: Can't chdir to …` | "Commands can't be contained in this folder: the inner sandbox can only be given folders Tureen has been granted with a filesystem permission, not folders picked in the file chooser. Grant the folder with `flatpak override --user --filesystem=FOLDER <app id>`, or commands will ask before they run." |
| Folder can't be opened | `Failed to open … to expose` | "Commands can't be contained: the working folder could not be passed to the inner sandbox (…)." |
| Timed out | no exit within 10 s | "The inner sandbox did not start within ten seconds. Commands will ask before they run." |
| Anything else | | "Commands can't be contained: flatpak-spawn failed with "<first line>". Commands will ask before they run." |

Exercised here: works (with and without a folder), no bus (an unreachable bus address), folder missing, no flatpak-spawn (a missing program name) and file-chooser folder. "Portal too old", "portal missing" and "refused" weren't exercised: they need another machine or stopping the portal. Their strings come from flatpak-spawn's source.

## Recommendation for D3, and what it means for A8

**D3: yes, as a boundary; no, as a way to reach the user's folders.** The inner sandbox is a sound container. With `--no-network` and `env -i` it holds everywhere D2's recommended profile holds. It also keeps commands away from Tureen's own database and keyring file and from every bus, with no extra arguments. Its limits are elsewhere:

1. **It can't be given a folder picked in the file chooser.** Only folders the app has through a filesystem permission can go in. In the published Flatpak, with no such permission, contained commands can work only in folders inside Tureen's own data folder.
2. **It has the runtime's tools**, which for code means no git and no compiler.
3. **Stopping needs care** (`--expose-pids`, killing the init, the reaper).
4. `--clear-env` is broken on Flatpak 1.16.6.

**Good enough for which use?**

- **File edits only:** not needed. Tureen's own file tools can edit document-portal folders directly, as the app. The inner sandbox can't even see those folders.
- **Commands:** yes, in folders granted with `--filesystem=`, or in a workspace inside Tureen's data folder. **What an agent could usefully do there with the Platform:** run shell pipelines over the files (grep, sed, awk, find, diff, sort, tar), run Python scripts with the standard library (and Tureen's bundled libraries), convert and check data, run a project's own Python tests if they need only the standard library, and with the network approved, fetch with curl. **What it couldn't:** git (status, diff, commit), building anything, `make`, `meson`, `npm`, `cargo`, `pip install` (no pip; possible inside a venv with the network, not tried), and anything installed on the host.

**The six options:**

| Option | What D3 does to it |
| --- | --- |
| 1. Portals, and host access the user turns on | **Weakened as the containment story.** Host access (`--talk-name=org.freedesktop.Flatpak`) gives commands the user's whole account. D3 offers a narrower thing the user can turn on instead: `flatpak override --user --filesystem=~/Projects <app id>` gives contained commands in those folders, without host access. It is still a terminal command, and file-chooser folders still can't be contained. |
| 2. The manifest grants host access | Not needed for containment. If the manifest granted `--filesystem=home` instead, every folder in the home could be contained, but the app itself could then read the whole home folder. Same Flathub objection, weaker. |
| 3. Sandbox only | **Supported, and it must use the inner sandbox.** Run directly in the app's sandbox, a command could read Tureen's database and keyring file and call the Flatpak portal (part 1). In the inner sandbox it can't. The tools are the Platform's. |
| 4. Commands in a container or sandbox | **Supported for the Flatpak**, by `flatpak-spawn --sandbox` with the profile above, without host access. Podman and the host's bubblewrap remain out of reach without option 1 or 2. |
| 5. Say so by packaging | Still needed for anyone who wants git, compilers and their own toolchains under containment. Only a native install gives those with bubblewrap (D2). |
| 6. Commands over SSH | Unaffected. ssh is in the Platform, but it needs the network, so not with `--no-network`. |

A reasonable reading for A8: the published Flatpak offers **option 3 done with the inner sandbox** by default (contained commands with the Platform's tools in a Tureen workspace or in folders granted with `--filesystem=`). It offers **option 1** for those who want the host. The documentation shows both terminal commands: `--filesystem=` for contained commands in a project folder, and `--talk-name=org.freedesktop.Flatpak` for full host access. Option 5 is the honest answer for development work. The leaning in the plan ("portals plus host access the user turns on; containment as a setting") holds. It gains a middle step: containment in the Flatpak needs a filesystem grant, not host access.

**Landlock.** The calls are allowed in the app's own sandbox and in the inner sandbox (ABI 8: `landlock_create_ruleset` and `landlock_restrict_self` both worked). It is worth its own experiment, for one reason: **a command run under Landlock in the app's own sandbox can see document-portal folders, which the inner sandbox can't.** The experiment would have to answer whether Landlock in the app's sandbox can:

- confine writes to one `/run/user/UID/doc/…` folder;
- deny reading Tureen's data folder;
- keep a command off the bus socket `/run/flatpak/bus`, through which it could ask the portal for an *unconfined* copy of the app's sandbox. As far as I know, connecting to a Unix socket on the filesystem is not covered by Landlock's filesystem rights in ABI 8, and the abstract-socket scoping of ABI 6 doesn't help here. If it can't keep the bus out, Landlock alone isn't a boundary there.

A combination may be the answer: the inner sandbox for everything, plus a Landlock layer only to reach file-chooser folders. That would need the folder inside, which is the problem. So the honest summary is that file-chooser folders and containment don't meet in this Flatpak version without a filesystem grant.

## What could not be tested, and why

- **Other machines and other Flatpak versions.** Everything rests on Flatpak 1.16.6, flatpak-xdg-utils 1.0.6 in GNOME 51, xdg-desktop-portal 1.21.1, on a Raspberry Pi. The `--clear-env` crash and the dropped document-portal folder may be version-specific. The second follows from how the portal checks descriptors, so it probably isn't. An x86 machine or another distribution may differ.
- **"Portal missing", "portal too old" and "refused" in the start-up check.** That would mean stopping or replacing the user's portal. Their messages come from flatpak-spawn's source.
- **`SpawnSignal` and `SpawnStarted`'s `relpid`.** Both need one D-Bus connection kept across calls, which `gdbus` can't do. Tureen would use Gio. Documented, not measured.
- **`git` inside the inner sandbox in the boundary run**, so `git config` on a read-only `.git` and `git commit` refusals weren't tested there. git worked in the inner sandbox only with the Sdk, and the boundary run used the Platform.
- **A read-only single file inside a writable folder** (the hard-link remedy), and `--sandbox-expose-ro=NAME/.git` by name. Both were accepted; the effect was not tested.
- **A real file-chooser grant.** The document portal was driven with `flatpak document-export` and `AddFull` with the export-directory flag, which is what the file chooser does for a folder. The chooser itself wasn't opened, so as not to put up a dialog.
- **Making a `--filesystem=` grant lasting.** It was given for single runs on the `flatpak run` command line only, as the rules ask. The lasting form is `flatpak override --user --filesystem=FOLDER io.github.jackrabbithanna.Tureen`, undone with `flatpak override --user --reset io.github.jackrabbithanna.Tureen` (which removes every override for the app). It would behave the same, since the inner sandbox sees the app's mounts either way, but that is an inference.
- **The network allowed, outside the loopback.** Only DNS and a route were seen. Nothing was downloaded.
- **Writing to the journal** through the visible journald socket. It was not tried.
- **Tureen's window.** Not started. Everything ran as `flatpak run --command=python3`, with the app's real permissions.
- **Side effects of the experiment, all undone.** Two document-portal entries per main run were created and removed; the store matched before and after (10 entries, same hash). Scratch folders under the home folder and `~/.var/app/<id>/d3-experiment-*` were created and removed. Flatpak itself created an empty `~/.var/app/<id>/sandbox` on the first `--sandbox` spawn made by hand. The script removes it when it created it; the one left by the by-hand runs was removed by hand. No override or permission was changed.
