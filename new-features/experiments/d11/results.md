# D11 and D6: a shell with no desktop session, and the keyring there

Run on 2026-11-27, on one machine: a Raspberry Pi running Ubuntu 26.04.1 (aarch64, kernel 7.0.0-1024-raspi) with GNOME on Wayland, systemd 259, gnome-keyring 50.0 and Python 3.14.4. The user was logged in to a GNOME session the whole time. **Every measured result below rests on this one machine, with a desktop session logged in.** Tureen was not started and its data was not opened. No configuration was changed.

The questions came from [Process model, PM5](../../decisions/process-model.md#pm5-with-no-session) and [Keys without a keyring](../../tureen-cli.md#keys-without-a-keyring): what does a shell with no desktop session have for the daemon's socket and lock (D11), and can the keyring be read there (D6)?

**The cases that matter most could not be measured here.** There is no SSH server on the machine, a cron job was not allowed to be added, lingering was not allowed to be changed, and the user could not be logged out. What stands in for them is an environment-stripped shell, a transient user service, the PAM files, and the manual pages. See "What could not be tested and why", which has the steps to measure the rest.

Files in this folder:

- `d11.py`: the experiment. `python3 d11.py run OUT.jsonl` runs every part. `python3 d11.py probe LABEL` prints one JSON line for the shell it is run in; that is the piece to run over SSH or from cron later. Standard library, plus `gi`'s `Secret` for the test item. It sends no signals and changes no configuration.
- `ubuntu-26.04-aarch64.jsonl`, `run.log`: the run the results come from. One JSON object per line, with `part` and `case`. The user name, host name, uid and the bus's guid are replaced by `<user>`, `<host>`, `<uid>` and `<guid>`.

The run kept is the second. The first was complete and agreed with it; it was run again after two small changes to the script (a lookup with only `XDG_RUNTIME_DIR` set was added, and the closing list of transient units was narrowed).

Where a line says **Measured**, it is read straight from the output. **Read** means taken from a file or manual page on this machine and not tried. **Reading** is my interpretation.

## Short answer

- **While the user is logged in, everything is there, and a stripped shell can find it by convention.** `/run/user/<uid>` exists, is mode 700, and takes a lock and a socket. A shell with no `XDG_RUNTIME_DIR` and no bus address still found the folder, the bus and the user's systemd instance once it looked in `/run/user/<uid>`. (Measured.)
- **Nothing finds it unless told.** With both variables unset, `systemctl --user`, `systemd-run --user`, `gdbus` and libsecret all failed. Setting `XDG_RUNTIME_DIR` alone was enough for libsecret. (Measured.)
- **A user service has all of it.** A transient unit had the runtime folder, the bus address and the keyring. (Measured.)
- **Cron on this machine gets no session.** `/etc/pam.d/cron` does not load `pam_systemd`. So a cron job has no `XDG_RUNTIME_DIR`, and when nobody is logged in and lingering is off there is no `/run/user/<uid>` at all. (Read, not measured.) That is the case C39's second lock is for.
- **SSH was not measured.** No SSH server is installed.
- **Lingering is off** for the user, and no user on the machine has it on. (Measured.)
- **The keyring was readable from every shell that could find the bus.** gnome-keyring is the Secret Service provider, the default collection is `login`, and it is unlocked. A test item was stored, read back from four kinds of shell, deleted, and confirmed gone. (Measured.)
- **That is only because a graphical login unlocked it.** Only the `gdm-*` PAM files load `pam_gnome_keyring`. With no graphical login nothing unlocks the login keyring. (Read, not measured.) So a headless command needs another way to get a key: the environment variable or the key file.

## D11: what each shell has

### The table

All measured, except the two rows marked.

| | 1. Desktop session | 2. `env -i` (HOME, PATH, USER) | 3. SSH to localhost | 4. Cron-like environment | 5. Transient user service |
| --- | --- | --- | --- | --- | --- |
| How it was got | The script's own shell, in a terminal | `env -i …` from that shell | **Not obtained**: connection refused | **Not cron.** `env -i` with HOME, LOGNAME, PATH=/usr/bin:/bin, SHELL, under `setsid` | `systemd-run --user --wait --collect --pipe` |
| `$XDG_RUNTIME_DIR` | `/run/user/<uid>` | Unset | n/a | Unset | `/run/user/<uid>` |
| `/run/user/<uid>` exists, mine, mode 700, writable, tmpfs | Yes | Yes | n/a | Yes | Yes |
| `$DBUS_SESSION_BUS_ADDRESS` | `unix:path=/run/user/<uid>/bus,guid=…` | Unset | n/a | Unset | `unix:path=/run/user/<uid>/bus` |
| `/run/user/<uid>/bus` is a socket and accepts a connection | Yes | Yes | n/a | Yes | Yes |
| The bus answers, environment as it is | Yes | **No**: "Cannot autolaunch D-Bus without X11 $DISPLAY" | n/a | **No**, the same | Yes |
| The bus answers, with the two variables set by convention | Yes | Yes | n/a | Yes | Yes |
| `systemctl --user is-system-running`, as it is | `running` | **Fails**: "$DBUS_SESSION_BUS_ADDRESS and $XDG_RUNTIME_DIR not defined" | n/a | **Fails**, the same | `running` |
| `systemd-run --user --scope true`, as it is | Works | **Fails**, the same message | n/a | **Fails** | Works |
| Both, with the variables set by convention | Work | Work | n/a | Work | Work |
| `flock` in the runtime folder: taken, and refused to a second process while held | Yes (`EAGAIN`) | Yes | n/a | Yes | Yes |
| A Unix socket bound there and connected to by a child | Yes | Yes | n/a | Yes | Yes |
| Its cgroup | `user@<uid>.service/app.slice/ptyxis-spawn-….scope` | The same | n/a | The same | `user@<uid>.service/app.slice/run-….service` |
| `$XDG_SESSION_ID` | Unset | Unset | n/a | Unset | Unset |
| Audit session (`/proc/self/sessionid`) | 190 | 190 | n/a | 190 | 190 |
| Number of environment variables | 81 | 4 | n/a | 5 | 53 |

"By convention" means the probe set `XDG_RUNTIME_DIR=/run/user/<uid>` and `DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/<uid>/bus` for the one call, from the uid alone.

Rows 2 and 4 are the same shell in all that matters. Both are children of the desktop's terminal, so they sit in the desktop's cgroup and audit session. They show what a program finds when its environment is empty **and the user happens to be logged in**. They do not show cron's own session or cgroup.

### The user and the sessions

Measured, the same from every shell (`loginctl` needs only the system bus):

| `loginctl show-user <uid>` | |
| --- | --- |
| State | `active` |
| Linger | `no` |
| Sessions | `190 189` |
| RuntimePath | `/run/user/<uid>` |

| Session | Type | Class | Remote | Service | Scope | Seat, TTY |
| --- | --- | --- | --- | --- | --- | --- |
| 189 | `wayland` | `user` | `no` | `gdm-password` | `session-189.scope` | `seat0`, `tty2` |
| 190 | `unspecified` | `manager` | `no` | `systemd-user` | none | none |

**None of the shells is inside session 189's scope.** The terminal is started by the user's systemd instance, so even the baseline shell is in `user@<uid>.service`, with no `XDG_SESSION_ID`, and its audit session is 190, the manager's. `loginctl show-session auto` answered with session 189 from every shell, the transient service included. So "the shell's own session" is not a firm notion here: the shells belong to the user's service manager, and `auto` falls back to the user's display session.

**Reading.** This matters for the daemon. A daemon started by a command typed in a terminal is a child of the user's systemd instance already, whether or not Tureen ships a unit. Its life is tied to `user@<uid>.service`, not to the login session's scope.

### SSH

**Measured:** `ssh -o BatchMode=yes -o ConnectTimeout=5 localhost true` gave `Connection refused`. The `openssh-server` package is not installed, there is no `/usr/sbin/sshd`, and `ssh.service`, `ssh.socket` and `sshd.service` are inactive. There is no `/etc/pam.d/sshd` to read.

**Read:** `/etc/pam.d/common-session` on this machine loads `pam_systemd`. The `login`, `gdm-password`, `su-l` and `runuser-l` services all reach it.

**Not read here, from memory:** Ubuntu's packaged `/etc/pam.d/sshd` includes `common-session`. If so, an SSH login gets what `pam_systemd(8)` describes: a session of class `user` with `Remote=yes`, `XDG_RUNTIME_DIR` set, the runtime folder created and the user's systemd instance started. To be confirmed by measuring; steps below.

### Cron and `at`

Read only. Nothing was added to a crontab.

| Fact | Value |
| --- | --- |
| `cron` package | Installed, 3.0pl1-200ubuntu1 |
| `cron.service` | `active` |
| The user's crontab | None |
| `at` | Not installed; `atd.service` inactive |
| `/etc/pam.d/cron` session modules | `pam_loginuid`, `pam_env` (twice), `common-session-noninteractive`, `pam_limits` |
| `common-session-noninteractive` | `pam_permit`, `pam_deny`, `pam_umask`, `pam_unix`. **No `pam_systemd`.** |
| `pam_gnome_keyring` in cron's stack | No |

**Read, not measured.** Since cron's PAM stack does not load `pam_systemd`, a cron job on this machine:

- is not registered with logind as a session, so it starts no user systemd instance and creates no runtime folder;
- has no `XDG_RUNTIME_DIR` and no `DBUS_SESSION_BUS_ADDRESS` (`crontab(5)` gives it HOME, LOGNAME, PATH and SHELL);
- runs in cron's own cgroup, not the user's.

So what a cron job finds depends on who else is logged in:

| State of the user | `/run/user/<uid>` | A cron job |
| --- | --- | --- |
| Logged in (desktop or SSH) | Exists | Finds it by convention only. Rows 2 and 4 above are the nearest measurement. |
| Not logged in, lingering off | Does not exist | No runtime folder, no bus, no user systemd instance. The command is the engine. |
| Not logged in, lingering on | Exists | Finds it by convention. A user systemd instance and a bus are there. |

`pam_systemd(8)` notes that a cron job can pick a session class by setting `XDG_SESSION_CLASS` in the crontab. That only has an effect where cron's PAM stack loads the module, which it does not here.

### A transient user service

**Measured.** The probe run by `systemd-run --user --wait --collect --pipe` had `XDG_RUNTIME_DIR` and `DBUS_SESSION_BUS_ADDRESS` from the manager's environment, 53 variables in all, including `WAYLAND_DISPLAY` and `DISPLAY`. The lock, the socket, `systemctl --user` and a nested `systemd-run --user --scope` all worked. The unit was gone at the end.

**Reading.** This is what a daemon started as a user unit gets (PM7's optional systemd row): the runtime folder is guaranteed, because the unit cannot run without the instance that owns the folder.

### Lingering

**Measured.** `Linger=no`. `/var/lib/systemd/linger/` exists and is empty. `logind.conf` has one setting that is not a comment, `InhibitDelayMaxSec=30`, so `KillUserProcesses` and `UserStopDelaySec` are at their defaults. Nothing was changed.

### When the last session ends

**All of this is read from the manual pages on this machine. None of it was measured.**

| | Lingering off (as now) | Lingering on |
| --- | --- | --- |
| The user's systemd instance, `user@<uid>.service` | Stopped. `pam_systemd(8)`: "If the last concurrent session of a user ends, the user's systemd instance will be terminated too, and so will the user's slice unit." `logind.conf(5)`: after `UserStopDelaySec`, which "Defaults to 10s". | Kept. `loginctl(1)`: "a user manager is spawned for the user at boot and kept around after logouts." |
| `/run/user/<uid>` | Removed with all its contents. `pam_systemd(8)`: "the user runtime directory /run/user/$UID and all its contents are removed, too." `user@.service(5)`: `user-runtime-dir@UID.service` "creates the user's runtime directory /run/user/UID when started, and removes it when it is stopped." | Kept, since that unit stays up with the instance. (Reading: the pages say the manager is kept, and the folder belongs to the unit beside it.) |
| A process inside the login session's scope | Not killed: `KillUserProcesses` "Defaults to no", and the scope is abandoned. | The same. |
| A process under `user@<uid>.service`, such as a daemon started from a terminal here | Ends with the instance. (Reading, from the cgroups measured above.) | Carries on. |
| At boot, before any login | No folder, no instance. | Both are there. |

`pam_systemd(8)` also says of the folder that applications "must be able to deal with stale files", which is what the lock rule in PM4 does.

### What D11 means

- **Find the runtime folder in two steps** (reading, from rows 2 and 4): `$XDG_RUNTIME_DIR` if set; otherwise `/run/user/<uid>` if it exists and is the user's own with mode 700. The second step is what makes a cron job, or any stripped environment, attach to the daemon the desktop is already using. Without it, such a command would become a second engine beside a running one.
- **C39's second lock is confirmed as needed.** With no session and no lingering there is no runtime folder (read). A command there is the engine and can only take a lock in the data folder.
- **It is needed for a second reason** (reading). A daemon started from a cron job while the user is logged in would put its socket in `/run/user/<uid>` but live in cron's cgroup. At the last logout the folder is removed and that daemon is not. It is then an engine with no socket and no runtime lock. Only a lock in the data folder still shows it is there.
- **Is the engine-in-the-command case common or rare?** Reading: rare on a desktop, since every shell a logged-in user has can find the folder. It is the normal case for one arrangement only: a cron job or a boot-time script on a machine where the user is not logged in and lingering is off. SSH should not be such a case, but that is not measured.
- **The daemon should not need a bus** to do its work, as PM5 says. Where there is no bus, there is no keyring either; see D6.
- **Lingering is the clean answer for a server.** With it on, the folder and the instance are there from boot (read). The plan could say so in its documentation for headless use, with `loginctl enable-linger` as the user's own choice.

## D6: the keyring with no desktop session

### What is running

Measured, without reading any existing item or any item list:

| Fact | Value |
| --- | --- |
| Owner of `org.freedesktop.secrets` on the session bus | `gnome-keyring-daemon` (50.0) |
| How it runs | As the user unit `gnome-keyring-daemon.service`, with `--components=pkcs11,secrets`; `gnome-keyring-daemon.socket` is active too |
| Default collection (`ReadAlias("default")`) | `/org/freedesktop/secrets/collection/login` |
| Its `Locked` property | `false` |
| `secret-tool` | Not installed. The test item was handled with Python's `gi` `Secret`, using the schema name and flags `secret-tool` uses. |

### The test item from each shell

One item was stored from the desktop session: label "d11 test item (safe to delete)", attribute `d11-test=1`, a dummy value. Each shell then looked it up three ways. All measured:

| Shell | Environment as it is | With only `XDG_RUNTIME_DIR` set by convention | With that and the bus address set |
| --- | --- | --- | --- |
| 1. Desktop session | Found, value matches | Found | Found |
| 2. `env -i` | **Failed**: "Cannot autolaunch D-Bus without X11 $DISPLAY" | Found | Found |
| 3. SSH | Not obtained | | |
| 4. Cron-like environment | **Failed**, the same | Found | Found |
| 5. Transient user service | Found | Found | Found |

Reading the `Locked` property gave the same pattern: `false` wherever the bus was found, unreachable where it was not.

Then the item was cleared. The clear reported that it removed something, and a lookup afterwards found nothing. **The item is gone.**

**The bus address is the only gate that was observed.** The keyring daemon did not ask who was calling or from what session. Any process of the user that reached the bus read the item, with no prompt.

### What happens with no graphical login

**Read and reasoned from files on this machine. None of it was measured.**

- **What unlocks the login keyring is the graphical login.** `pam_gnome_keyring` is in the `gdm-password`, `gdm-autologin`, `gdm-fingerprint` and `gdm-smartcard*` services (auth and session lines) and in `common-password`. It is not in `login`, `cron`, `su-l` or `common-session`. `gnome-keyring-daemon(1)`: `--login` "reads all of stdin … as a login password", and `--unlock` uses a password from stdin "to unlock the login keyring". So only a login that passes a password through one of the `gdm-*` stacks unlocks it.
- **Cron with nobody logged in:** no runtime folder, so no bus, so no Secret Service to reach. The lookup fails at the connection, as rows 2 and 4 did.
- **A session with a bus but no graphical login** (SSH with nobody at the desktop, or lingering on after a reboot): the bus exists. `/usr/share/dbus-1/services/org.freedesktop.secrets.service` lets the bus start `gnome-keyring-daemon --start --foreground --components=secrets` on the first call. Nothing has given it a password, so the `login` collection is locked. A lookup would need an unlock prompt (`org.gnome.keyring.SystemPrompter`, `/usr/libexec/gcr-prompter`), and there is no display to show one on. Whether the lookup then fails at once or waits is **not known**; it must be measured before the daemon relies on it.
- **SSH while the desktop is logged in:** if the SSH session has the same bus as the desktop, which is what `pam_systemd` and one bus per user imply, the keyring is the same unlocked one and is readable. Rows 2 and 4 with the address set are the nearest measurement.
- **Automatic login, from memory and not from this machine:** `gdm-autologin` loads the module but has no password to hand it, so the login keyring stays locked unless its password is blank.

### What D6 means for "how do keys reach a headless command"

The plan's options, against what was found:

| Option | What this run says |
| --- | --- |
| The keyring | Works for any process of the user while a graphical login is in place, **if the process finds the bus**. Measured. The daemon should set the runtime folder by convention before asking libsecret; `XDG_RUNTIME_DIR` alone was enough. It does not work with no graphical login (read). |
| An environment variable per host, such as `TUREEN_KEY_OPENROUTER` | Needed. It is the only option that suits cron with nobody logged in. It has to be read by the **command** and carried to the daemon in the request, because the daemon's environment is some other client's or systemd's (PM7). D14 found the daemon's own environment is readable by any process of the user, so the key should not be put there. |
| `--key-file FILE` | Needed for the same case, and better than the variable where the crontab is readable by others. The same carrying applies. |
| `--key VALUE` | Works anywhere. Nothing new here. |
| Fail with a clear message | Still the fallback. This run gives the two messages to tell apart: "no session bus could be found" and "the keyring is locked and there is nobody to unlock it". |

Reading, in short:

1. The keyring is not enough alone. A headless command needs the variable or the file.
2. The fixed order in the plan (the option, then the keyring, then the environment) still works, with one care: the keyring step must never wait on a prompt. The daemon should read the collection's `Locked` property first, as this script does, and treat "locked" and "no bus" as "no key here" at once.
3. A key given by option, variable or file travels in the request and is used for that run only. It is still sent only to the host it is named for.
4. Hosts that need no key are unaffected.

## What could not be tested and why

| Case | Status | Why |
| --- | --- | --- |
| **Real SSH**, desktop logged in | **Not measured.** Stood in for by rows 2 and 4 plus PAM files. | No SSH server is installed, and installing one or making keys was not allowed. |
| **Real cron** | **Not measured.** Read from `/etc/pam.d/cron` and `crontab(5)`; environment approximated in row 4. | Adding a crontab entry was not allowed. Row 4 has cron's variables but the desktop's cgroup and audit session. |
| **Lingering on** | **Read from documentation.** Only the present value (`no`) is measured. | Changing lingering was not allowed. |
| **No session at all** (logged out; or after boot with no login) | **Read from documentation.** | Logging the user out was not allowed, and nothing can observe a logged-out machine without SSH or cron. |
| **The keyring with a bus but no graphical login** | **Read and reasoned.** Whether a lookup fails at once or hangs is unknown. | Needs the logged-out state. |
| **`at`** | Not measured. | Not installed, and not to be used. |
| **A locked keyring** | Not measured. | Locking it was not allowed, and would have raised a prompt on the desktop. |
| **`secret-tool`** | Not used. | Not installed. `gi`'s `Secret` did the same calls. |
| **Another provider** (KWallet, KeePassXC), another distribution, another display manager | Not measured. | One machine. |
| **The Flatpak** | Not measured here. | The app's sandbox has its own runtime folder and reaches secrets its own way; D10 covers the socket. |

### Steps for the user to measure the rest

Each step uses the probe, which prints one JSON line and changes nothing. `D=/home/<user>/Projects/tureen/docs/new-features/experiments/d11`. Add the word `lookup` after the label only where it says so.

**A. SSH with the desktop logged in.**

1. `sudo apt install openssh-server`
2. `ssh-keygen -t ed25519 -N '' -f ~/.ssh/d11_test`
3. `cat ~/.ssh/d11_test.pub >> ~/.ssh/authorized_keys`
4. `python3 $D/d11.py keyring store`
5. `ssh -i ~/.ssh/d11_test -o BatchMode=yes localhost python3 $D/d11.py probe ssh-desktop-in lookup > $D/ssh-desktop-in.jsonl`
6. `python3 $D/d11.py keyring clear`

**B. Real cron with the desktop logged in.**

1. `crontab -e` and add: `* * * * * python3 $D/d11.py probe cron-desktop-in > /tmp/d11-cron.jsonl 2>&1` (with the path written out; cron does not know `$D`).
2. Wait a minute, read `/tmp/d11-cron.jsonl`, then remove the line with `crontab -e`.

**C. No desktop session.** This needs a second machine to SSH from, with the key from A.

1. Leave the cron line from B in place, writing to a different file.
2. Log out of GNOME at the machine (or reboot and do not log in). Wait a minute for cron. That file is **cron with no session and no lingering**, the case C39 rests on.
3. From the second machine: `ssh <user>@<host> python3 $D/d11.py probe ssh-no-desktop`. That is **SSH with no desktop**: runtime folder, bus, user systemd instance, and whether `org.freedesktop.secrets` has an owner. Do **not** add `lookup` on the first try.
4. Then once more with `lookup`, to see what a lookup does against a locked keyring with no display. It should report an error or "not found"; the script gives up by itself after 40 seconds if it waits. Note which.
5. Log out of SSH, wait 15 seconds, and from the second machine run `ssh <user>@<host> ls -ld /run/user/$(id -u)` to see the folder made anew (its time will be now).

**D. Lingering on.**

1. `loginctl enable-linger` (as the user, no sudo needed on most setups).
2. Reboot, do not log in. Let the cron line run once: **cron with lingering on**.
3. From the second machine: `ssh <user>@<host> python3 $D/d11.py probe ssh-linger`.
4. `loginctl disable-linger` to put it back.

**E. Tidy up.** Remove the cron line; remove the `d11_test` line from `~/.ssh/authorized_keys` and delete `~/.ssh/d11_test*`; `sudo apt remove openssh-server` if it is not wanted; `python3 $D/d11.py keyring clear`.

## Left behind

Measured at the end of the run: no `d11-*` file in `/run/user/<uid>`, no transient unit of the run still listed, and the test item gone from the keyring. No crontab, key, unit file or setting was changed.
