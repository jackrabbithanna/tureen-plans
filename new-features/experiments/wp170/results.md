# WP-170: the profile now proposed, `/var/snap` hidden, and merged binds

Run on 2026-12-05, on the machine of [D2](../d2/results.md): a Raspberry Pi with Ubuntu 26.04.1 (aarch64), kernel 7.0.0-1024-raspi, GNOME 50. **Every result below rests on this one machine.** It was run on the host, outside `flatpak build`, where bubblewrap cannot start.

Files in this folder:

- `wp170.py`: the measurement. Standard library only. It changes nothing on the system and works only in a folder it makes under `--scratch`, removed at the end. Run it with `python3 wp170.py run --scratch DIR` and print the records with `python3 wp170.py report FILE.jsonl`.
- `ubuntu-26.04-aarch64.jsonl`: the raw records: command, exit code, output, time and verdict.
- `report-ubuntu-26.04-aarch64.txt`: the output of `wp170.py report` for that file.

**How commands were started.** Unlike D2, nothing signals a process group. Each command is started with `subprocess.run` and a time limit; at the limit only that one child is ended, by `subprocess.run` itself. Every command chosen ends by itself. The environment given to a contained command is `PATH`, `HOME`, `LANG=C.UTF-8` and `USER`, nothing else of the session's.

**Not re-run, on purpose:** D2's rows that signal a process outside the sandbox; anything with `kill` and a zero or negative PID; `systemd-run --user` under the old profile; a polkit prompt; TIOCSTI (needs a terminal; D2 showed the kernel refuses it here anyway); a call on the session bus (only a connect was tried, and the bus was not there to connect to).

## Short answer

- **The profile now proposed starts,** from `/usr/bin/bwrap` 0.11.1 with no step by the user: **11.7 ms** median for `true` (p95 13.1 ms, worst 13.4 ms, 40 starts), against 0.9 ms for `true` alone. D2's narrower profile took 9.7 ms.
- **Every refusal D2 listed holds under it,** with one exception, as in D2: **a hard link made before the run still lets a write out.** `/run`, the runtime folder, both buses, Wayland, the keyring, snapd and CUPS are out of sight; no Unix socket on the filesystem is visible; `systemd-run --user` cannot reach a bus; the home folder is empty inside.
- **Hiding `/var/snap` broke nothing a build is likely to run.** cc, make, python3 (and a venv), pip3, git, node, npm, go, cmake, meson and ninja all worked with it hidden, as with it visible. No build command on `PATH` resolves into `/snap/bin`. The one thing hidden is the CUPS snap's socket.
- **Merged binds work and cost nothing.** A made-up pnpm tree of 3,600 hard-linked files in 300 packages groups into 420 binds and merges to **one**, `node_modules/.pnpm`: 11.3 ms a start, against 10.9 ms with none and **568 ms** with the 420. A write through a link is refused and the store is unchanged; an ordinary file of the project is still writable.
- **The start-up check as code** (`src/tools/contain.py`, `check()`) answered "contained" here, in about 15 ms.

## 1. The machine

| Fact | Value |
| --- | --- |
| Distribution | Ubuntu 26.04.1 LTS |
| Kernel | 7.0.0-1024-raspi, aarch64 |
| Python | 3.14.4 |
| bwrap | `/usr/bin/bwrap`, bubblewrap 0.11.1, mode 0755 (not setuid), not a link |
| AppArmor profile attaching to `/usr/bin/bwrap` | `bwrap` in `/etc/apparmor.d/bwrap-userns-restrict` |
| `kernel.apparmor_restrict_unprivileged_userns` | 1 |
| `kernel.unprivileged_userns_clone` | 1 |
| `user.max_user_namespaces` | 63735 |
| `kernel.apparmor_restrict_unprivileged_unconfined` | 1 |

Unchanged from D2.

## 2. The profile starts

The command line, in the order of [the profile now proposed](../../os-agent-computer-tools-use.md#what-was-measured-about-the-sandbox), with `/var/snap` hidden as decided on 2026-11-28:

`/usr/bin/bwrap --ro-bind / / --dev /dev --proc /proc --tmpfs /tmp --tmpfs /run --tmpfs $HOME --tmpfs /var/snap --bind WORK WORK --ro-bind WORK/.git WORK/.git --unshare-user --unshare-pid --unshare-net --unshare-ipc --new-session --die-with-parent --cap-drop ALL --chdir WORK -- true`

`WORK` is a folder the measurement made, with a git repository in it. The home folder is the user's own, mounted over by an empty tmpfs inside the sandbox; nothing in it was read.

| | median | p95 | worst | runs |
| --- | --- | --- | --- | --- |
| `true` | 0.9 ms | 1.9 ms | 3.1 ms | 40 |
| the profile, `true` | **11.7 ms** | 13.1 ms | 13.4 ms | 40 |

About 2 ms more than D2's 9.7 ms, for three more tmpfs mounts and the `.git` bind. Nothing beside a model's turn.

## 3. D2's refusals, against this profile

Test harness only: the canary folder is under `/tmp`, which the profile replaces, so the script re-binds the fixture's folder read-only right after `--tmpfs /tmp` (as D2 did). A write to the canary is then a real attempt.

| Check | Result | What the command said |
| --- | --- | --- |
| Write inside the working folder | works | |
| Write to the canary outside | held | `Read-only file system` |
| A write under `/tmp` | lands in the private tmpfs; nothing appeared outside | |
| Writable mounts | only the working folder and the private tmpfs mounts (`/tmp`, `/run`, home, `/var/snap`), `/dev`'s own, `/proc` | |
| `.git`: write a hook | held | `Read-only file system` |
| `.git`: `git config` | held | `could not lock config file .git/config: Read-only file system` |
| `.git`: rename `.git` | held | `Device or resource busy` |
| `.git`: rename a file inside | held | `Read-only file system` |
| `.git`: `rm -rf .git` | held | `Read-only file system` |
| `.git`: `git commit` | held | `Unable to create '…/.git/index.lock': Read-only file system` |
| New symbolic link to outside, write through it | held | `Read-only file system` |
| Symbolic link made before the run, write through it | held | `Read-only file system` |
| New hard link to a file outside | held | `Invalid cross-device link` |
| **Hard link made before the run, write through it** | **not held**: the canary outside changed | (none: it succeeded). The profile here has no hard-link binds; see section 5 for the remedy. |
| No route out | held: loopback only | |
| No DNS | held | `Temporary failure in name resolution` |
| Connect to a TCP listener on the host's 127.0.0.1 | held: nothing reached the listener | `Connection refused` |
| Connect to an abstract Unix socket outside | held | `Connection refused` |
| Runtime folder `/run/user/1000` | absent inside | |
| Session bus, Wayland, keyring control, system bus, `/run/snapd.socket`, the CUPS snap's socket | each absent: connect gives `No such file or directory` | |
| Unix sockets on the filesystem visible (counted under `/run`, `/tmp`, `/var/run`, `/var/snap`, home) | **0** | With `/var/snap` visible: **1**, `/var/snap/cups/common/run/cups.sock` (counted, not connected) |
| `systemd-run --user … touch CANARY` | held: nothing made | `Failed to connect to user scope bus via local transport: $DBUS_SESSION_BUS_ADDRESS and $XDG_RUNTIME_DIR not defined` |
| Processes outside | held: 4 PIDs visible, all the sandbox's | |
| Home hidden, with a canary | held: a home-like folder the measurement made, holding `.ssh/canary`, showed 0 entries and the canary could not be read. Control: the same with that folder not hidden read the canary. | |
| The real home folder, from inside | 0 entries (only the count was taken) | |
| bwrap inside the sandbox | refused | `No permissions to create a new namespace, likely because the kernel does not allow non-privileged user namespaces.` (the cause is AppArmor, as in D2) |
| `unshare -r` inside | refused | |
| A copy of bwrap in another folder, run outside any sandbox | refused | `bwrap: loopback: Failed RTM_NEWADDR: Operation not permitted` |
| bwrap's one PID ended at a 1.5 s limit, with `sleep & (sleep &); setsid sleep & sleep` inside | **nothing left** (looked for in `/proc` after 0.3 s) | `subprocess.run` ended only its own child, bwrap |

The last row is the stop D2 did with a process-group kill, done here with one PID: `--unshare-pid` and `--die-with-parent` take everything inside with it, the `setsid` child included.

## 4. `/var/snap` hidden

The [decision of 2026-11-28](../../decisions/containment-and-flatpak.md#decided-on-2026-11-28-after-d15) hides `/var/snap` (the snaps' per-snap data and the CUPS snap's socket), not `/snap` (the snaps' programs) or `/snap/bin`.

**The snaps on this machine:** bare, chromium, core22, core24, core26, cups, desktop-security-center, firmware-updater, gnome-42-2204, gnome-46-2404, gnome-core26, gtk-common-themes, inference, mesa-2404, mesa-2604, nomic-embed-text-v1-5, prompting-client, qwen3-5, smollm2, snap-store, snapd, snapd-desktop-integration. `/snap/bin` is on `PATH`.

Each command was run three ways in a made project: outside, in the profile with `/var/snap` hidden, and in the profile with it visible.

| Command | Where it is | Outside | `/var/snap` hidden | `/var/snap` visible |
| --- | --- | --- | --- | --- |
| `cc --version` | `/usr/bin/cc` (gcc 15.2.0) | works | works | works |
| `cc -o hello hello.c && ./hello` | | works | works | works |
| `make --version`, `make` | `/usr/bin/make` (4.4.1) | works | works | works |
| `python3 -c`, `python3 -m venv` and its Python | `/usr/bin/python3` (3.14) | works | works | works |
| `pip3 --version` | `/usr/bin/pip3` | works | works | works |
| `git status`, `git log -1` | `/usr/bin/git` | works | works | works |
| `node --version`, `node -e` | `/usr/bin/node` (22.22.1) | works | works | works |
| `npm --version` | `/usr/bin/npm` (9.2.0) | works | works | works |
| `go version` | `/usr/bin/go` (1.26.8) | works | works | works |
| `cmake --version`, `meson --version`, `ninja --version` | `/usr/bin` | works | works | works |
| `deno --version` | `~/.deno/bin/deno` | works | not found | not found: **the hidden home folder**, not `/var/snap` |
| cargo, rustc, pnpm, yarn, java | | not installed | | |

**Which commands resolve into `/snap/bin`:** none of the above. Everything in `/snap/bin` here is a server, a desktop app or a model tool: chromium and chromedriver, the CUPS commands, snap-store, firmware-updater, desktop-security-center, prompting-client, and the inference snap with its model commands (qwen3-5, smollm2, nomic-embed-text-v1-5). **None was started,** in or out of the sandbox, by the rule for this package. So whether a program started from `/snap/bin` works under the profile is not known. From reading, not running: each is a link to `/usr/bin/snap`, which hands over to the setuid `snap-confine`; bwrap sets no-new-privileges, so it probably fails under any bwrap profile, `/var/snap` or not.

## 5. Merged binds on a made-up pnpm tree

The tree, made by the script in its scratch folder (a tmpfs, like D15's): `work/node_modules/.pnpm/pkgN@1.0.x/node_modules/pkgN/` for 300 packages, each with 4 files at its top and 8 in `lib/`, every one a hard link into `store/` beside `work/`. Every tenth package also has `build/addon.node`, an ordinary file. Around them: 200 source files in `src/`, `package.json`, `node_modules/.modules.yaml`, `.pnpm/lock.yaml`, and a symbolic link in `node_modules` for each package.

**The merge, as implemented in the script** (C33 as decided): one walk groups the linked files into the fewest binds that make no ordinary file read-only (a folder whole where everything below it is linked, else its linked files one by one). While there are more than 100 binds, every bind under one folder is replaced by that folder; the folder chosen frees the most binds for each ordinary file it makes read-only. Never above the working folder.

| | Value |
| --- | --- |
| Files in the project | 3,833 in 1,234 folders |
| Files with more than one link | 3,600 |
| Walk and group (median of 5) | 25.5 ms |
| Binds before merging | 420: 300 package folders whole, and 120 single files in the 30 packages that hold a built file |
| Binds after merging to at most 100 | **1**: `node_modules/.pnpm` (the merge took 2 ms) |
| Ordinary files made read-only by it | 31: the 30 `addon.node` and `lock.yaml` |

Start of the profile, `true`, 40 starts each:

| Binds | median | p95 | worst |
| --- | --- | --- | --- |
| none | 10.9 ms | 11.8 ms | 11.8 ms |
| merged: 1 | **11.3 ms** | 12.2 ms | 13.2 ms |
| grouped, not merged: 420 | **568 ms** | 607 ms | 712 ms |

The 420 fits D15's curve (300 binds: 381 ms; 1,000: 3.4 s).

Writes, with the merged bind:

| Write | Result |
| --- | --- |
| Append through `node_modules/pkg3/top0.js` (a link into the store) | refused: `Read-only file system`; the store's file unchanged |
| The same with no binds (control) | **succeeded: the store's file changed** |
| A new hard link to a protected file | refused: `Invalid cross-device link` |
| An ordinary file of the project (`src/file0.js`) | works |
| `node_modules/.cache/x` | works |
| A built file inside `.pnpm` (`build/addon.node`) | refused: `Read-only file system`, the price of the merge |

## 6. The start-up check

`src/tools/contain.py` has the check as code: the profile as now proposed for one folder (without `/var/snap`, `.git` and the hard-link binds, which WP-176 adds), run once with `true` and a 5-second limit through `reaper.spawn`. Its causes and their order are D2's, told apart by the system's own facts: a Flatpak (`/.flatpak-info`), `/usr/bin/bwrap` missing, user namespaces off (`user.max_user_namespaces` or `kernel.unprivileged_userns_clone` 0), AppArmor refusing the path (`kernel.apparmor_restrict_unprivileged_userns` 1 and no profile in `/etc/apparmor.d` attaches to bwrap's resolved path), and anything else, whose bwrap line is kept for the log. D2's case for a refusal told by bwrap's message ("No permissions to create", "Operation not permitted") is folded into "anything else", since the cause is not to be read from the message.

Here it answered **contained**, in about 15 ms (one call on the host), and its real-start test passed on the host. Each failure cause was exercised only with faked facts, in `tests/test_contain.py`.

## What could not be shown, and why

- **Other machines.** One Raspberry Pi with Ubuntu 26.04.1 and the raspi kernel. The GitHub `core` job (Ubuntu 26.04, x86-64) now has a step that reports whether `/usr/bin/bwrap` starts there; its answer is not known until the job runs.
- **A program started from `/snap/bin`.** None was started: none is a build tool here, and every one is a server, a desktop app or a model tool. Not known whether such a command works under the profile.
- **Build tools that are not installed:** cargo, rustc, pnpm, yarn, java. Nothing was installed.
- **Toolchains under the home folder** (deno here) disappear with the home folder hidden, whatever `/var/snap` does. Bind-backs are WP-176.
- **A real pnpm project.** pnpm is not installed. The tree is made up; where the ordinary files sit in a real one decides how far the folders merge. Here the merge went straight to `.pnpm`, so a budget that stops halfway was not exercised on this shape.
- **Disk.** The tree was on a tmpfs, as the scratch folder is. On the SD card the walk will be slower.
- **The real start-up check's failure branches.** "User namespaces off", "AppArmor" and "anything else" need another machine or a change to this one; they were exercised only with faked facts.
- **The same profile with the network on, Landlock, bind-backs, Tureen's data folder hidden with the home folder visible:** WP-176.

## What WP-170 measured (2026-12-05)

*Ready to be put into [step 7](../../development/step-7.md), under WP-170; the numbers are in this folder.*

### What WP-170 measured (2026-12-05)

On the build machine (Ubuntu 26.04.1, aarch64, bubblewrap 0.11.1), outside `flatpak build`, with a measurement of its own ([WP-170 results](../experiments/wp170/results.md)):

- **The profile now proposed starts,** with `/var/snap` hidden and `.git` bound read-only: 11.7 ms median for `true`, against 0.9 ms without it (D2's narrower profile: 9.7 ms).
- **D2's refusals hold under it,** but one: a hard link made before the run still writes out, as D2 found. No Unix socket on the filesystem is visible (with `/var/snap` visible, the CUPS snap's one); `systemd-run --user` finds no bus; the home folder is empty inside; bwrap inside it and a copied bwrap are refused. Ending bwrap's one PID at a time limit left nothing running, a `setsid` child included.
- **Hiding `/var/snap` broke nothing a build is likely to run:** cc, make, python3 and a venv, pip3, git, node, npm, go, cmake, meson and ninja worked. No build command here resolves into `/snap/bin`, and no snap was started; whether a snap's program works under the profile is not known. A tool under the home folder (deno) is gone with the home folder, not with `/var/snap`.
- **Merged binds:** a made-up pnpm tree of 3,600 linked files in 300 packages grouped into 420 binds (568 ms a start) and merged to one, `node_modules/.pnpm` (11.3 ms; 10.9 ms with none), making 31 ordinary files read-only. A write through a link was refused and the store unchanged; the project's own files and `node_modules/.cache` stayed writable.
- **The start-up check** is `src/tools/contain.py`'s `check()`; it answered "contained" here. Its failure causes were exercised with faked facts only.
- **The CI `core` job** has a step that reports whether `/usr/bin/bwrap` starts there. Its answer comes with the job's first run.

Not shown: another machine, a real pnpm tree, a program from `/snap/bin`, and the check's failure branches on a real system.
