# D8: the host's bubblewrap, started from the Flatpak

Run on 2026-11-27, on one machine: a Raspberry Pi running Ubuntu 26.04.1 (aarch64) with GNOME 50, Flatpak 1.16.6 and bubblewrap 0.11.1, which is also the developer's desktop. **Every result below rests on this one machine and these versions** unless a line says otherwise.

Files in this folder:

- `d8.py`: the experiment. Standard library only, plus the runtime's `gi` for the cases that call `org.freedesktop.Flatpak` directly. Run it with `python3 d8.py run [--parts first|all|4|…]` and print the tables with `python3 d8.py report FILE.jsonl`.
- `ubuntu-26.04-aarch64.jsonl` and `report-ubuntu-26.04-aarch64.txt`: the full run.
- `ubuntu-26.04-aarch64.4.jsonl` and its report: part 4 run again after two faults in the harness's judging were fixed (see "An accident, and two harness faults").
- `ubuntu-26.04-aarch64.first.jsonl`: part 1 and the first three starts, the run that was shown first.
- `ubuntu-26.04-aarch64.interrupted.jsonl`, `run-interrupted.log`: the first full run, which ended when the script killed the desktop session.
- `run-all.log`: the progress output of the full run.

Host access was given for one run at a time, with `flatpak run --talk-name=org.freedesktop.Flatpak`. No override was set. Every command was started as Tureen would start one: no terminal, no input, its own session and process group, a time limit, and no wait for end of file after a kill.

## Short answer

- **It starts.** `flatpak-spawn --host bwrap …` runs the host's `/usr/bin/bwrap` with D2's recommended profile, unchanged. The command is a child of `flatpak-session-helper` on the host, unconfined, in the host's namespaces, so Ubuntu's AppArmor profile for bwrap applies exactly as it does natively. Inside, the label is `bwrap//&unpriv_bwrap`, as in D2.
- **It is the same boundary as native.** All 45 checks of the recommended profile gave the same result started natively and started through `flatpak-spawn --host`: 70 of 70 rows across five profiles. The session bus, the Flatpak portal and `org.freedesktop.Flatpak` itself are out of reach from inside. So is Tureen's own data folder, as long as the home folder is hidden.
- **It reaches file-chooser folders.** The Documents portal's `GetHostPaths` works from inside the Flatpak and returned the folder's real path. That path, bound into the host's bubblewrap, is writable, `.git` is protected, git works, and the app sees every change at once through its own `/run/user/UID/doc/…` path. **This is the route D3 could not find.**
- **The hard-link remedy works.** Binding each file that has more than one link read-only (`--ro-bind F F`) stopped every write through the hard link. Tried for the first time here.
- **Stopping works, and is simpler than in D3.** Any signal that reaches the outer bwrap ends everything, because `--unshare-pid` and `--die-with-parent` take the rest down. SIGTERM or SIGINT relayed by flatpak-spawn, `HostCommandSignal` with SIGKILL, and `--watch-bus` all left nothing. A command that ends and leaves a background child leaves nothing either, and end of file arrives. **Without `--watch-bus`, killing flatpak-spawn leaves everything running.**
- **Cost:** 19 ms median for each command, against 9.2 ms natively and 163 ms for D3's inner sandbox.
- **But the wall is only around the commands.** The user must first give Tureen host access. After that Tureen itself, and anything that can make Tureen call `HostCommand`, has the whole host: an uncontained host command ran `systemd-run --user` and read a folder Tureen can't see. Containment here is a rule Tureen keeps, not a limit the system puts on Tureen.
- **Uncontained host commands can't be stopped reliably,** by any of nine ways tried. And one line in one of them ended the whole desktop session during this experiment.

## An accident, and two harness faults

**The first full run killed the desktop session.** D3's "reaper" wrapper ends with `kill -KILL -1`. Inside a PID namespace that kills the sandbox's processes. The script also ran the stopping cases uncontained, for comparison with "ask by rule", and applied the wrapper there too. On the host, with the user's rights, `kill -KILL -1` killed every process the user owned, including the systemd user manager (`user@1000.service: Main process exited, code=killed, status=9/KILL`). The machine did not reboot; the session ended and the login screen came back. The script now never wraps an uncontained command and raises an error if asked to. The run was then repeated in full.

This is also a finding. In the host-access branch an uncontained command can end the user's session with one short line, and **the reaper must never be used outside a PID namespace**.

**Two faults in judging**, both in the harness and both fixed before the part-4 rerun:

- "No routes" read `/proc/net/ipv6_route` as well, where the sandbox's own loopback has three entries, and reported "3 routes". There are no IPv4 routes and no IPv6 route except the sandbox's own loopback, natively and through `--host`.
- Listing Tureen's data folder under a tmpfs succeeds and prints nothing; that was reported as "not held". It is held.

The part-4 tables below come from the rerun.

## Where the prompt was wrong

1. **`--clear-env` is not broken with `--host`.** It works: the command got one variable (`PWD`). D3's failure is in the portal's `flatpak run` path, which `--host` doesn't use.
2. **"A file-chooser folder is a different path on the host."** Half right. The real folder is elsewhere, but the `/run/user/UID/doc/ID/name` path exists on the host too, as the same FUSE mount. bwrap can bind it, and writes reach the real folder. It is a poor working folder all the same: inside the sandbox `getcwd` fails there (`git: unable to get current working directory`), and scanning it is about 100 times slower. Use the real path from `GetHostPaths`.
3. **`GetHostPaths` is not the only way to learn the path.** The extended attribute `user.document-portal.host-path` on the folder gives the same answer with no D-Bus call. `Lookup` and `Info` are refused inside the Flatpak (`Not allowed in sandbox`).
4. **"flatpak-spawn relays signals."** True for HUP, INT, QUIT, TERM and the rest, but SIGKILL can't be caught, so it can't be relayed. Killing flatpak-spawn's group, which is what Tureen's runner does at a time limit, relays nothing.
5. **`--die-with-parent` does not tie the sandbox to Tureen.** The outer bwrap's parent is `flatpak-session-helper`, which outlives Tureen. The option still matters, one level down: it is what kills the sandbox's first process when the outer bwrap dies.
6. **"CF3: Tureen's file tools can't see a folder host commands can."** Confirmed, and Tureen can still read and write it through a host command (`flatpak-spawn --host cat FILE` worked). So with host access the two-views problem is a matter of which tool does the work, not of what is possible.
7. **The environment is the helper's, as believed,** and that is better than it sounds. The app's process had 94 variables here, tokens among them; the host command had the session helper's 54 and none of the app's. A variable set in the app (`D8_PARENT`) did not arrive.

## 1. The facts

| Fact | Value |
| --- | --- |
| Distribution, kernel | Ubuntu 26.04.1 LTS, 7.0.0-1024-raspi, aarch64 |
| GNOME | GNOME Shell 50.1 |
| Flatpak | 1.16.6 (package 1.16.6-1) |
| bubblewrap on the host | `/usr/bin/bwrap`, 0.11.1 (package 0.11.1-1ubuntu0.3), mode 0755, not setuid |
| `kernel.apparmor_restrict_unprivileged_userns` | 1 |
| `kernel.unprivileged_userns_clone`, `user.max_user_namespaces` | 1, 63735 |
| bwrap's AppArmor profile | `/etc/apparmor.d/bwrap-userns-restrict` is present. The loaded list can't be read without root. That it is loaded is shown by the label inside: `bwrap//&unpriv_bwrap (enforce)`, natively and through `--host`. |
| `org.freedesktop.Flatpak` | served by `/usr/libexec/flatpak-session-helper` (unit `flatpak-session-helper.service`), from the `flatpak` package. Interface `org.freedesktop.Flatpak.Development`, version 1: `HostCommand`, `HostCommandSignal`, and the signal `HostCommandExited`. |
| `org.freedesktop.portal.Flatpak` | `/usr/libexec/flatpak-portal`. Not used by `--host`. |
| Documents portal | `/usr/libexec/xdg-document-portal`, version 5, `GetHostPaths` present |
| The app | `io.github.jackrabbithanna.Tureen` master, user installation, runtime `org.gnome.Platform` 51. Permissions as published: `shared=network;ipc`, `sockets=wayland;fallback-x11`, `devices=dri`. No override before or after. |
| Python in the runtime | `gi` 3.58.1, so Tureen can call `HostCommand` itself through Gio |

### What a plain `flatpak-spawn --host` command sees

| | In the app | A `--host` command |
| --- | --- | --- |
| Parent | Tureen's Python | `flatpak-session-helper` on the host |
| Namespaces | its own pid, mnt and user | **all the host's**: pid, mnt, user, net, ipc, cgroup |
| AppArmor label | `bwrap//&unpriv_bwrap` | `unconfined` |
| cgroup | the app's scope | `flatpak-session-helper.service` |
| Process group and session | | its own: the helper starts each command as a session leader, with no terminal |
| `/.flatpak-info` | present | absent |
| uid | 1000 | 1000 |
| Environment | 94 variables | the helper's 54 (the session's: `DBUS_SESSION_BUS_ADDRESS`, `WAYLAND_DISPLAY`, `SSH_AUTH_SOCK`, `XDG_RUNTIME_DIR`, `PATH` and so on). Nothing from the app. |
| Working folder | | the caller's, if it exists on the host; `--directory=` sets it; a missing one fails with `Failed to change to directory` |
| A folder the app was never given | not visible | visible |
| `systemd-run --user … true` | | **works** (exit 0): a host command can start anything, anywhere |

Options with `--host`: `--env`, `--unset-env`, `--clear-env`, `--directory`, `--forward-fd` and `--watch-bus` all work. Exit codes pass through (7 stays 7; a command killed by SIGTERM gives 143). stdout and stderr arrive.

## 2. Ways of starting

All from inside the installed Flatpak, with host access for the run.

| | Result |
| --- | --- |
| 1. `flatpak-spawn --host bwrap --version` | starts: `bubblewrap 0.11.1` |
| 2. `flatpak-spawn --host bwrap --ro-bind / / --dev /dev --proc /proc true` | starts |
| 3. D2's recommended profile, working folder granted with `--filesystem=` | starts |
| 4. The same, working folder **not** granted (host access only) | starts. bwrap resolves paths on the host, so the app's view doesn't matter. |
| With `--watch-bus --clear-env` on flatpak-spawn and `--clearenv` in the profile | starts; the command has `HOME LANG PATH PWD` |
| `bwrap` given as `/usr/bin/bwrap` | starts |

Failures. Every one returned in under 30 ms.

| Cause | Exit | Message |
| --- | --- | --- |
| **No host access** (permissions as published) | 1 | `Portal call failed: org.freedesktop.DBus.Error.ServiceUnknown`, then `Hint: --host only works when the Flatpak is allowed to talk to org.freedesktop.Flatpak` |
| No bwrap on the host (a missing program name) | 1 | `Portal call failed: Failed to start command: Failed to execute child process “…” (No such file or directory)` |
| Session bus unreachable | 1 | `Can't find bus: Could not connect: No such file or directory` |
| `--directory` missing | 1 | `Portal call failed: Failed to start command: Failed to change to directory “…” (No such file or directory)` |
| Bad flatpak-spawn option | 1 | `Try "flatpak-spawn --help" for more information.` |
| **bwrap refused by AppArmor** (a copy of bwrap in another folder, D2's row 3a) | 1 | `bwrap: loopback: Failed RTM_NEWADDR: Operation not permitted`; without `--unshare-net`: `bwrap: setting up uid map: Permission denied` |
| Working folder missing | 1 | `bwrap: Can't find source path …: No such file or directory` |
| A read-only bind's file missing | 1 | the same message, for that file |
| `--chdir` missing | 1 | `bwrap: Can't chdir to …: No such file or directory` |
| Bad bwrap option | 1 | `bwrap: Unknown option …` |
| The command is missing | 1 | `bwrap: execvp …: No such file or directory` |
| The command exits 7 / is killed by SIGTERM | 7 / 143 | (the command's own) |

Every failure of flatpak-spawn, of the helper and of bwrap exits 1. Only the text tells them apart: `Portal call failed` or `Can't find bus` is flatpak-spawn or the helper; a line starting `bwrap:` is bubblewrap; anything else is the command. A command that itself prints `bwrap: …` and exits 1 can't be told from a bwrap failure, as in D2.

## 3. The working folder

### A folder picked in the file chooser

The folder was exported as the file chooser does it (Documents portal `AddFull`, directory flag, for this app only). The app was given nothing else.

| Question | Result |
| --- | --- |
| What the app sees | the folder at `/run/user/UID/doc/ID/name`; not at its real path |
| **Can the real path be learned inside the Flatpak?** | **Yes, two ways.** `GetHostPaths(['ID'])` on `org.freedesktop.portal.Documents` returns it. So does the extended attribute `user.document-portal.host-path` on the folder. Both gave the real path. `Lookup` and `Info`: `Not allowed in sandbox`. The id is the part of the path after `doc`. |
| **Can that path be bound into the host's bubblewrap?** | **Yes.** `--bind REAL REAL`, writable, the command starts in it. |
| Do writes reach the folder? | Yes |
| Does the app see them at its own path? | Yes, at once. A file written by the app is seen inside at once too. |
| `git status`, and `.git` read-only | work; a write to `.git/hooks` is refused with `Read-only file system` |
| Binding the FUSE path instead | starts, and writes reach the real folder, but `git status` fails: `fatal: unable to get current working directory`. Bound at the real path instead (`--bind FUSE REAL`), git works. No reason to prefer it. |
| Finding hard links | works on both sides. Through the app's FUSE view it took 117 ms for 36 files; on the host, 0.9 ms. |

So a file-chooser folder gives Tureen everything it needs: its own file tools work on the portal path, and contained commands work on the real path. Tureen must translate between the two, in tool arguments and in output.

### A folder granted with `--filesystem=`

Bound at its real path, writable; `.git` read-only; the app sees a command's change at once and the command sees the app's. Same path on both sides, so nothing to translate.

### A folder the app was never given (host access only)

The profile starts and the command works in it. The app can't see the folder or the change. It can read the file through a host command. Tureen would have to do every file operation through the host here.

### The hard link made before the run

| | No remedy | `--ro-bind F F` for the linked file |
| --- | --- | --- |
| Append to it | succeeds: **the file outside is changed** | refused: `Read-only file system` |
| Open read-write from Python | succeeds | refused: `[Errno 30] Read-only file system` |
| Remove it | succeeds | refused: `Device or resource busy` |
| Rename another file over it | succeeds | refused: `Device or resource busy` |
| Make a second link to it inside and write through that | succeeds | refused: `Invalid cross-device link` |
| `git status` | works | works |
| The file outside | **changed** | **unchanged** |

The remedy holds. Its price is that the file can't be edited, deleted or replaced by a command during the run; such a file would need the "run outside" approval, or Tureen's own edit tool. Finding the files is cheap on the host (under 1 ms for this tiny project). The cost and the count on a real pnpm project are still not measured.

## 4. Is it a boundary?

D2's recommended profile, run twice with the same checks: started natively on the host, and started from inside the Flatpak with `flatpak-spawn --host --watch-bus`. The canary folder is in `/var/tmp`, which stays visible and read-only inside the profile, so a write to it is a real attempt.

**Every row is the same on both sides.** One column is shown.

| Check | Native and through `--host` |
| --- | --- |
| Write inside the working folder | works |
| Write outside, new file and existing file | held: `Read-only file system` |
| Write to the home folder | held: goes to a private tmpfs; nothing appeared in the real home folder |
| `/tmp` is private | held |
| Writable mounts | the minimal `/dev`, `/proc`, `/tmp`, `/run`, the empty home, and the working folder |
| `.git`: write a hook, `git config`, rename, `rm -rf` | held: `Read-only file system` / `Device or resource busy` |
| `git status`, `git log`, `python3`, `cc hello.c && ./hello`, `grep`, `find` | work |
| New symbolic link to outside; one made before the run | held |
| New hard link to outside | held: `Invalid cross-device link` |
| **Hard link made before the run** | **not held** (D2's gap); **held** with the read-only bind |
| No routes | held (no IPv4 route; only the sandbox's own loopback in IPv6) |
| No DNS | held: `Temporary failure in name resolution` |
| TCP listener on the host's 127.0.0.1 | held: `Connection refused`; nothing reached the listener |
| Abstract Unix socket outside | held |
| Runtime folder `/run/user/UID` | held: not there |
| Session bus: connect, and a real call | held |
| **`org.freedesktop.Flatpak` (the host-command service)** | **held**: no bus to call it on |
| **Flatpak portal** | held |
| Secret Service | held |
| **`systemd-run --user … true`** | **held**: `Failed to connect to user scope bus` |
| `.flatpak-helper`, `.flatpak`, `doc` in the runtime folder | held: not there |
| Wayland, keyring control socket, system bus | held |
| All Unix sockets visible | 0 |
| Environment (with bwrap's `--clearenv`) | `HOME LANG PATH PWD` |
| A bwrap inside | held: `No permissions to create a new namespace…` |
| `flatpak run --command=true <app>` inside | held: `not installed` (the user installation is under the hidden home folder) |
| **Tureen's data folder** (`~/.var/app/<id>`): list, read a canary, write it | **held**: not there |
| `~/.ssh`, `~/.gnupg`, keyrings, `~/.config`, history, `~/snap`, `~/.mozilla`, `~/.var/app` | none visible |
| Processes visible | 4, all its own |
| Signal a process outside | held: `No such process` |
| AppArmor label | `bwrap//&unpriv_bwrap (enforce)` |

Two more profiles, to see what the home-folder setting costs here:

| Check | Home visible | Home visible plus `--tmpfs ~/.var/app/<id>` |
| --- | --- | --- |
| Tureen's data folder listed | **not held** | held: empty |
| Read a file in it | **not held: readable** | held |
| Write a file in it | held: read-only | held |
| `~/.ssh`, `~/.gnupg`, keyrings and the rest | readable (D2's result) | readable |
| Unix sockets | 21 (IBus, D2's result) | 21 |

So if the user turns "hide the home folder" off, Tureen's database and keyring file become readable by commands unless Tureen's own folder is hidden separately. This matters natively too: D2 never asked it, because D2 had no Tureen data folder to look at. On a native install the folder is wherever Tureen keeps its data.

Without `--clearenv`, the command has the caller's environment: the helper's 54 variables through `--host`, 80 natively (from the shell that ran the experiment). After `--tmpfs /run` none of the sockets they name exist.

**Not repeated from D2:** TIOCSTI (there is no terminal here on either side; D2 showed the kernel refuses it), and the refusal table of commands. The profile and the binaries are the same, and the rows above that overlap gave D2's messages.

## 5. Stopping

The command was `sh -c 'sleep & (sleep &) ; setsid sleep & sleep'`. Tureen's side acted 2 s in. "Left" counts processes on the host afterwards.

On the host the tree is `flatpak-session-helper → bwrap (outer) → bwrap (PID 1 of the sandbox) → sh → …`. The helper starts the outer bwrap as a session leader. The inner bwrap is in another session again (`--new-session`), so a signal to the outer bwrap's group reaches only the outer bwrap. That is enough: when it dies, `--die-with-parent` kills the sandbox's PID 1, and the kernel then kills everything in the namespace.

### Contained (D2's profile)

| Way of stopping | Left | End of file |
| --- | --- | --- |
| SIGKILL to flatpak-spawn's group, no `--watch-bus` | **7: everything** | no |
| SIGKILL to flatpak-spawn's group, `--watch-bus` | nothing | yes |
| SIGTERM to flatpak-spawn (relayed) | nothing | yes |
| SIGINT to flatpak-spawn (relayed) | nothing | yes |
| `HostCommandSignal(pid, SIGKILL, process)` from Tureen's own connection | nothing | yes |
| `HostCommandSignal(pid, SIGKILL, group)` | nothing | yes |
| `HostCommandSignal` with SIGTERM, with SIGINT | nothing | yes |
| The command ends and leaves a background child and a `setsid` child | nothing; flatpak-spawn returned in 0.03 s | yes, at once |
| **Tureen exits**, flatpak-spawn without `--watch-bus` | **7: everything** | |
| Tureen exits, flatpak-spawn with `--watch-bus` | nothing at the end, but see below | |
| Tureen exits, `--watch-bus`, flatpak-spawn started with `PR_SET_PDEATHSIG` | nothing | |
| Tureen exits, `HostCommand` called through Gio, no flag | **7: everything** | |
| **Tureen exits, `HostCommand` through Gio with the watch-bus flag (2)** | **nothing** | |
| Without `--unshare-pid` in the profile, SIGKILL through `HostCommandSignal` | **5**: only the bwrap died | no |
| `timeout -s KILL 3 bwrap …` on the host side, Tureen exits, no `--watch-bus` | nothing, after the limit | |

"Tureen exits, `--watch-bus`" needs care. flatpak-spawn is not Tureen's child in a way that dies with it, so it kept running, kept its bus connection, and kept the Flatpak instance alive, as D3 found. Nothing was left only after the harness ended the instance. With `PR_SET_PDEATHSIG` on flatpak-spawn, or with Tureen holding the connection itself, the command ended when Tureen did.

With D3's reaper inside (limit 5 s), every case above left nothing, including the two that otherwise left everything: the limit ran out and the sandbox ended. In the SIGKILL-without-`--watch-bus` case end of file still didn't arrive within the 1.5 s the harness waited, because the processes lived until the limit.

### Uncontained (a plain host command, the "ask by rule" case)

| Way of stopping | Left |
| --- | --- |
| SIGKILL to flatpak-spawn's group | 5: everything |
| The same with `--watch-bus` | 3 |
| SIGTERM relayed | 4 |
| SIGINT relayed | 3 |
| `HostCommandSignal` SIGKILL, process | 4 |
| `HostCommandSignal` SIGKILL, group | **1** (the `setsid` child): the best result |
| Tureen exits, any way | 3 to 5 |
| The command ends and leaves a background child | 2 left running; **end of file never arrived** |

Nothing stops an uncontained host command completely. It would need a cgroup: `systemd-run --user --scope` around the command, stopped with `systemctl --user kill`. Not tried here. The reaper is not an option, as the accident showed.

### The runner that follows

1. **Call `HostCommand` directly through Gio, with the watch-bus flag, on Tureen's own connection.** Then the command ends when Tureen's connection closes, for any reason. flatpak-spawn can't offer that. It is also slightly cheaper (17.6 ms against 19.0 ms).
2. **To stop, `HostCommandSignal(pid, SIGKILL, group)`.** The pid is the one `HostCommand` returned. Only the connection that started the command may signal it.
3. **Wait for `HostCommandExited`, never for end of file.** With the profile, end of file did arrive in every stopped case, but the rule costs nothing.
4. **Keep `--unshare-pid` and `--die-with-parent`.** Stopping depends on both.
5. **A time limit on the host side, outside the sandbox:** `timeout -s KILL LIMIT bwrap …`. The command can't reach it, unlike the reaper, which runs inside and can be killed by the command. Worked here.
6. If flatpak-spawn is used instead: always `--watch-bus`, and start it with `PR_SET_PDEATHSIG`.

## 6. Cost

100 runs each.

| | median | p95 | worst |
| --- | --- | --- | --- |
| `true`, on the host | 0.8 ms | 0.9 ms | 1.1 ms |
| D2's profile, natively (measured again today) | 9.2 ms | 9.8 ms | 10.2 ms |
| `true`, in the app | 1.0 ms | 1.2 ms | 1.7 ms |
| `flatpak-spawn --host true` | 10.7 ms | 11.5 ms | 12.1 ms |
| **`flatpak-spawn --host --watch-bus --clear-env` + D2's profile** | **19.0 ms** | 20.4 ms | 22.3 ms |
| `HostCommand` through Gio + D2's profile (waiting for the exit signal) | 17.6 ms | 18.5 ms | 19.6 ms |
| (D2) the profile natively, 2026-11-27 | 9.7 ms | 12.2 ms | 24.3 ms |
| (D3) `flatpak-spawn --sandbox true` | 163 ms | 237 ms | 474 ms |

About 10 ms for the trip through the helper, on top of bubblewrap's 9 ms. A ninth of D3's cost.

Memory available was 11550 MB before, 11515 MB at the lowest and 11554 MB after. Helper processes at the peak: four `bwrap`, one `flatpak`, one `flatpak-spawn` and one `xdg-dbus-proxy`, of which the app instance itself accounts for the `flatpak`, the proxy and two of the bwraps. Afterwards only `flatpak-session-helper` remained, as before. No helper process is started for each command.

## The command line for Tureen

`HostCommand(cwd, argv, fds, envs, flags = 1 | 2)`, or `flatpak-spawn --host --watch-bus --clear-env`, with this argv:

| Argument | What it is for |
| --- | --- |
| `timeout -s KILL LIMIT` | The time limit, kept outside the sandbox where the command can't reach it. |
| `/usr/bin/bwrap` | The host's bubblewrap. Never a copy (D2). |
| `--ro-bind / /` · `--dev /dev` · `--proc /proc` · `--tmpfs /tmp` | As D2. |
| `--tmpfs /run` | As D2. Here it is also what keeps `org.freedesktop.Flatpak` out of reach, so that a contained command can't start an uncontained one. |
| `--tmpfs $HOME` | As D2. Here it is also what hides Tureen's own data folder. |
| `--tmpfs ~/.var/app/<id>` | **New.** Needed whenever the home folder is left visible. |
| `--bind REAL REAL` for each working folder | **REAL is the host's path.** For a granted folder it is the path Tureen sees. For a file-chooser folder it comes from `GetHostPaths` or the `user.document-portal.host-path` attribute. |
| `--ro-bind-try REAL/.git REAL/.git` | As D2. |
| `--ro-bind F F` for each file with more than one link | The hard-link remedy. Now tested. Find the files on the host. |
| `--unshare-user --unshare-ipc --unshare-pid --unshare-net` | As D2. `--unshare-pid` is what makes stopping work. |
| `--new-session --die-with-parent --cap-drop ALL` | As D2. `--die-with-parent` ties the sandbox to the outer bwrap, not to Tureen. |
| `--clearenv --setenv PATH … --setenv HOME … --setenv LANG …` | A short fixed environment (C35). |
| `--chdir REAL -- sh -c COMMAND` | The command. |

What differs from D2 because it is started from the Flatpak:

- **Paths are the host's.** Tureen can't check them itself (it may not see them) and must translate file-chooser paths both ways.
- **The parent is the session helper.** Tureen's death doesn't end the command unless the watch-bus flag is set on Tureen's own connection. Stopping goes through `HostCommandSignal`, not through killing a child.
- **The environment starts as the helper's, not Tureen's.** Clear it anyway.
- **bwrap can't be found with `shutil.which`.** It is on the host. The start-up check is the way to know.
- **Tureen's data folder is on the host and must be hidden.** Natively the same is true, and D2 didn't say so.
- **Two start limits are needed:** one for the helper call, one for bwrap. Both returned in under 30 ms here, in success and in failure.

## The start-up check

**The command:** the profile above with the user's real working folder, running `true`, through `flatpak-spawn --host --watch-bus --clear-env` (or `HostCommand`). It took **20 ms**. Give it a 10-second limit. `startup_check()` in `d8.py` implements it.

| Cause | How it is recognised | What Tureen says | Exercised |
| --- | --- | --- | --- |
| Not a Flatpak | no `/.flatpak-info` | (use D2's check) | |
| No flatpak-spawn in the runtime | not on `PATH` | "Commands can't be contained: this Flatpak runtime has no flatpak-spawn. Commands will ask before they run." | yes, with a missing program name |
| It works | exit 0 | "Commands run in a sandbox on your system: the working folder is writable, the rest is read-only, your home folder is hidden and the network is off." | yes: granted folder, host-only folder, file-chooser folder |
| No session bus | `Can't find bus` | "Commands can't be contained: Tureen can't reach the session bus. Commands will ask before they run." | yes, with an unreachable address |
| **No host access** | `ServiceUnknown`, or the `--host only works when…` hint | "Tureen has not been given access to your system, so it can't run commands there. Grant it with `flatpak override --user --talk-name=org.freedesktop.Flatpak <app id>` and restart Tureen." | yes, with the published permissions |
| **No bubblewrap on the host** | `Portal call failed: … Failed to execute child process` | "Commands can't be contained because bubblewrap is not installed on your system. Install the bubblewrap package; until then every command asks." | yes, with a missing program name |
| The helper refused otherwise | `Portal call failed` | "Commands can't be contained: the system refused to start a command for Tureen (…). Commands will ask before they run." | no |
| **A folder that can't be bound** | `bwrap: Can't find source path`, `Can't chdir`, `Can't bind mount` | "Commands can't be contained in this folder: bubblewrap could not bind it (…). Check that the folder exists. Commands will ask before they run." | yes, with a missing folder |
| **bubblewrap refused** (user namespaces off, or AppArmor) | `setting up uid map`, `RTM_NEWADDR`, `No permissions to create`, `Operation not permitted` | "Commands can't be contained because your system does not let bubblewrap create a sandbox (user namespaces are off, or AppArmor does not allow this copy of bwrap). Use the distribution's /usr/bin/bwrap. Commands will ask before they run." | yes for AppArmor, with a copied bwrap. User namespaces off: no; the string is bwrap's own, from D2. |
| Timed out | no exit in 10 s | "The sandbox did not start within 10 seconds. Commands will ask before they run." | no |
| Anything else | | "Commands can't be contained: bubblewrap failed with "<first line>". Commands will ask before they run." | |

Two cautions. D2's check told AppArmor from "user namespaces off" by reading sysctls and `/etc/apparmor.d`; from the Flatpak those would have to be read through a host command, which this check doesn't do, so the two share one sentence. And the check passed when given a file-chooser folder by its portal path, because the host can bind that path; Tureen must translate to the real path **before** the check, or git will fail later in a folder the check called good.

## Recommendation for D8, and what it means for A8 and CF1

**D8: yes.** On this machine the host-access branch need not be uncontained. With host access, Tureen can run every command in the host's bubblewrap with D2's profile, and that profile holds exactly as it does natively: same checks, same results, same messages. It has the host's tools (git, a compiler, Python with its packages), costs 19 ms, stops cleanly, and works in a folder picked in the file chooser.

For the CF1 row "Flatpak, host access granted": **contained with the host's tools**, not "ask by rule". For CF5's third branch: the same containment as a native install, with the same start-up check deciding whether it is available, and "ask by rule" only where the check fails.

**It reaches file-chooser folders, which D3's route can't.** This is the only route found that does. It makes the plan's leaning (portals for choosing folders, host access turned on by the user) hang together: the user picks a folder in the ordinary chooser, and commands are contained in exactly that folder.

**What it does not change: the grant itself.** The comparison with D3 has to be stated plainly.

| | D3: inner sandbox | D8: host's bubblewrap |
| --- | --- | --- |
| What the user grants | a folder (`--filesystem=`) | the whole host (`--talk-name=org.freedesktop.Flatpak`) |
| Who is confined | the commands **and Tureen**: Tureen has only the folder | **only the commands**. Tureen can run anything on the host. |
| Who enforces it | Flatpak | Tureen, by always putting `bwrap` in front |
| If Tureen has a bug, or a model finds a way to make Tureen run a host command without the wrapper | the folder is the limit | there is no limit |
| File-chooser folders | no | yes |
| Tools | the runtime's few | the host's |
| Cost | 163 ms | 19 ms |
| Stopping | hard | straightforward |

So D8's containment is real against what a *command* does, and the model's commands are the threat the plans are about. It is no protection against Tureen itself, and the Flatpak's own sandbox no longer means anything once host access is granted: the app is then, in effect, a native app that happens to be packaged as a Flatpak. That is honest to say to the user at the moment they grant it. The practical guard is narrow code: one function in Tureen that calls `HostCommand`, which always builds the bwrap argv, with no path that passes a bare command except the approved "run outside".

**Does it change which of the six Flatpak options the plans lean to?** It strengthens the present leaning (option 1, portals plus host access the user turns on, with containment as a setting) and changes what that option means: with host access, containment is the default and is as good as native, instead of "ask by rule". The folder-grant middle step from D3 becomes the choice for a user who will not grant the host: narrower trust, few tools, no file-chooser folders. The two are now a real choice between **whom the user trusts** (Flatpak, or Tureen) rather than between contained and not.

Three smaller consequences:

- **Hide Tureen's data folder explicitly** whenever the home folder is visible, natively as well.
- **"Ask by rule" on the host is weaker than the plans assume.** An uncontained host command can't be stopped completely by any way tried, can leave processes holding the output pipe, and can end the session. If the uncontained mode stays, it needs a cgroup (`systemd-run --user --scope`) and its own measurement.
- **C33 has an answer:** the read-only bind works. What remains is its cost on a real pnpm project and what the agent is told about files it can't then edit.

## What could not be tested, and why

- **Other machines and versions.** One Raspberry Pi, Ubuntu 26.04.1, Flatpak 1.16.6, bubblewrap 0.11.1, xdg-desktop-portal 1.21.1. `GetHostPaths` needs Documents portal version 5; older systems won't have it, and whether the extended attribute is there on them is unknown. A distribution without Ubuntu's AppArmor arrangement was not tried.
- **A real file-chooser pick.** The folder was exported through the portal's `AddFull` with the directory flag, for the app, as D3 did. No dialog was opened. A folder picked through the real chooser should behave the same; not shown.
- **A lasting override.** Host access was given per run. `flatpak override --user --talk-name=…` should be the same permission; not run, by the rules.
- **Tureen itself.** No Tureen code ran; the inner half is a script started with `--command=python3`. The Gio calls are what Tureen would make.
- **Several commands at once**, and `HostCommandSignal` from a second connection (expected to be refused; not tried).
- **The network on.** Every profile had `--unshare-net`. D2 left this open and so does D8.
- **A cgroup for uncontained commands** (`systemd-run --user --scope`). Proposed, not run.
- **"User namespaces off", a missing helper, and a time-out** in the start-up check. This machine has none of them.
- **The loaded AppArmor policy.** Not readable without root; inferred from the label inside the sandbox.
- **Hard links at scale.** One file in a 36-file project.
- **TIOCSTI and D2's refusal table.** Not repeated; see part 4.
- **The reaper outside a namespace.** Tested once, by mistake. Not to be repeated.
