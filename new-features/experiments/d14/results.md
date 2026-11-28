# D14: can the daemon tell that a client descends from a tool call?

Run on 2026-11-27, on one machine: a Raspberry Pi running Ubuntu 26.04 (aarch64, kernel 7.0.0-1024-raspi) with GNOME on Wayland, Python 3.14.4 and Flatpak 1.16.6, against the installed `io.github.jackrabbithanna.Tureen` (user installation) with its published permissions and no override. **Every result below rests on this one machine, this kernel and this Flatpak version.** Tureen itself was not started and its data was not opened; the script ran `python3` on the host and in the app's sandbox.

The question came from [Process model, C38](../../decisions/process-model.md#c38-telling-a-frontend-from-a-command-the-agent-started): the daemon is to mark a connection by the peer's descent from a tool call, with the daemon adopting its orphans. Several facts under that decision were not measured. This measures them.

Files in this folder:

- `d14.py`: the experiment. Standard library only. `python3 d14.py run OUT.jsonl` on the host runs every part. Every process it starts ends by itself: each role sets an alarm for itself and every loop has a deadline. It sends no signal to any other process and uses no timeout that kills.
- `ubuntu-26.04-aarch64.jsonl`, `run.log`: the run the results come from. One JSON object per line, with `part` and `case`.
- `first-run.jsonl`, `first-run.log`: the first run, kept because one case in it failed through a fault in the script. See "A fault in the first run". Everything else in it agrees with the second run.

The output holds process names from the parent chains (the terminal, the shell and so on). It holds no environment contents but the marker the script put there.

Where a line below says **Measured**, it is read straight from the output. Where it says **Reading**, it is my interpretation.

## Short answer

- **Natively, descent with adoption works as designed.** With the server as child subreaper, a double fork with `setsid` and a `setsid nohup … &` from a shell both came back as direct children of the server. Without the subreaper, the same orphans went to `systemd --user` and descent was lost.
- **But adoption erases which tool call it was.** An adopted orphan's parent is the server. The chain does not pass through the tool-call PID, even while that tool call is still running. The server can know "this peer descends from me and I did not start it myself"; it cannot know from parents which tool call it came from.
- **The ways round are ways round.** A process started with `systemd-run --user`, or by a D-Bus call to the Flatpak session helper, did not descend from the server.
- **In the Flatpak, a peer outside the server's own instance has PID 0.** That was so for a host process, for a second instance of the app, and for a host command the server itself started with `flatpak-spawn --host`. `/proc` has nothing to walk. The three cannot be told apart.
- **So the descent mark cannot reach a host command started from the Flatpak.** The subreaper setting made no difference to it. This is the answer to P7.
- **`SO_PEERPIDFD` works from Python** by its number, 77. It still gave a pidfd after the peer had exited and been reaped, when `os.pidfd_open` on the PID failed.
- **A process can leave its scope.** A process in a `systemd-run --user --scope` moved itself into a sibling scope with one write. A cgroup mark is no stronger than descent.
- **The server's environment is readable by any process of the same user; its memory is not.** That held for a descendant and for a non-descendant alike. A server that made itself not dumpable closed the environment too.

## What was measured

### 1. Descent with adoption, natively

A server set `PR_SET_CHILD_SUBREAPER` (read back as 1), listened on a Unix socket and started each "tool call" as a child in its own session. When a client connected, the server read `SO_PEERCRED` and walked `PPid` in `/proc/<pid>/status`. In every case `SO_PEERCRED` gave the peer's real PID (the same PID the client reported for itself), uid 1000 and gid 1000.

All measured:

| How the client was started | Tool call when the client connected | Chain from the peer | Reaches the server | Passes the tool-call PID | Peer's session is the tool call's |
| --- | --- | --- | --- | --- | --- |
| (a) The tool call connects itself | Running | peer, server | Yes | Yes (it is the peer) | Yes |
| The tool call's ordinary child (for comparison) | Running | peer, tool call, server | Yes | Yes | Yes |
| (b) Double fork with `setsid`, middle exited | Exited and reaped | peer, server | Yes | **No** | No |
| (b) The same, tool call kept alive | **Running** | peer, server | Yes | **No** | No |
| (c) Shell: `setsid nohup python3 … &`, shell exited | Exited and reaped | peer, server | Yes | **No** | No |
| A process the driver started, not the server (for comparison) | none | peer, driver, shell, …, `systemd` | No | n/a | n/a |

The control, with the subreaper not set (read back as 0):

| How the client was started | Chain from the peer | Reaches the server |
| --- | --- | --- |
| The tool call connects itself | peer, server | Yes |
| Double fork with `setsid`, tool call exited | peer, `systemd --user`, `systemd` (PID 1) | **No** |
| Double fork with `setsid`, tool call running | peer, `systemd --user`, `systemd` (PID 1) | **No** |
| Shell: `setsid nohup … &` | peer, `systemd --user`, `systemd` (PID 1) | **No** |

**The subtlety, measured.** Once the process in the middle exits, the orphan's parent is the server, not the tool call. That is so even while the tool-call process is still running (fourth row of the first table). The session id is shed by `setsid` too. So walking parents tells "descends from the server" and no more.

What the server could still tell, all measured:

- The peer's parent is the server, and the peer's PID is not one the server started. In these runs that was true of the three adopted orphans and of nothing else.
- The server's `waitpid` later returned those three PIDs, which it had never started. So the server sees its adoptions when they exit, though not when they arrive.
- The server reaped them. Nothing was left as a zombie at the end.

**Reading.** The rule that works is not "the chain passes through a tool-call PID". It is "the chain reaches the daemon". That is sound only as long as the daemon starts nothing but tool calls as children, or can list the children that are something else. A frontend is never the daemon's child, so every descendant is tool-call descent. Which tool call, or which run, an adopted orphan belongs to cannot be told from parents. With two tool calls running at once the daemon could not say whose orphan it is. If that is ever needed, it takes something else.

**Reading.** Without the subreaper the orphans went to `systemd --user`, because that is the nearest ancestor that adopts. Somewhere else they might go to another process. The point stands either way: not to the server.

### 2. The ways round

The tool call asked something else to start the client. Server with the subreaper set. All measured:

| Route | Chain from the peer | Reaches the server |
| --- | --- | --- |
| (a) `systemd-run --user --collect python3 …` | peer, `systemd --user`, `systemd` | No |
| (b) D-Bus: `HostCommand` on `org.freedesktop.Flatpak` (the Flatpak session helper), called with `busctl` | peer, `flatpak-session-helper` (shown as `flatpak-session`, the name being cut at 15 characters), `systemd --user`, `systemd` | No |

Both as expected. Route (b) is the same call `flatpak-spawn --host` makes, here made from the host, where any process on the session bus may make it. A `gdbus call` to `org.freedesktop.systemd1` would be route (a) again and was not run.

### 3. pidfd

**Measured.** `/usr/include/asm-generic/socket.h` on this machine has `#define SO_PEERPIDFD 77`. Python 3.14.4's `socket` module has no `SO_PEERPIDFD` name. `sock.getsockopt(socket.SOL_SOCKET, 77, 4)` returned four bytes that unpack to a file descriptor, and that descriptor was a pidfd for the peer in every case tried.

| State of the peer | `SO_PEERCRED` pid | `/proc/<pid>/status` | `SO_PEERPIDFD` | `os.pidfd_open(pid)` |
| --- | --- | --- | --- | --- |
| Running | The peer's PID | Readable | A pidfd; its `fdinfo` gives the same PID; does not poll as exited | A pidfd for the same process (same inode number) |
| Exited, not yet reaped | Unchanged | Readable, state `Z`, parent still shown | A pidfd; polls as exited | A pidfd; polls as exited |
| Exited and reaped | **Unchanged: still the old PID** | `ENOENT` | **Still a pidfd**; `fdinfo` gives PID `-1`; polls as exited | `ESRCH` |

The script tested a pidfd by reading `/proc/self/fdinfo/<fd>` and by polling it. It sent no signal through one.

**Reading.** `os.pidfd_open(peer_pid)` is a workable stand-in while the peer lives, but it trusts a number: `SO_PEERCRED` goes on reporting the PID after the process is gone, and a new process could take that number before the daemon looks. `SO_PEERPIDFD` has no such gap, and it works here. A safe order would be: take the pidfd from the socket, read the chain from `/proc`, then check the pidfd still names a live process (its `fdinfo` PID is the one walked). PID reuse itself was not provoked.

### 4. The Flatpak's edges

The server ran in the app's sandbox with the published permissions, as PID 2 under `bwrap` (PID 1), subreaper set, socket in `$XDG_RUNTIME_DIR/app/io.github.jackrabbithanna.Tureen/`. All measured:

| Peer | Connected | `SO_PEERCRED` | `/proc/<pid>/status` | `SO_PEERPIDFD` |
| --- | --- | --- | --- | --- |
| (a) A process on the host | Yes | pid **0**, uid 1000, gid 1000 | Nothing to read (`/proc/0`: `ENOENT`) | A pidfd whose `fdinfo` gives PID `0` |
| (b) A process in a second instance of the app | Yes | pid **0**, uid 1000, gid 1000 | Nothing to read | A pidfd, PID `0` |
| (c) A child the server started | Yes | pid 3, uid 1000, gid 1000 | Readable. Chain: peer, server, `bwrap` | A pidfd, PID `3` |
| A double fork with `setsid` from such a child | Yes | pid 6, uid 1000, gid 1000 | Readable. Chain: peer, server, `bwrap`. Adopted by the server, as natively | A pidfd, PID `6` |
| (d) `flatpak-spawn --sandbox python3 …` | **No** | n/a | n/a | n/a |

For (d): in the inner sandbox the socket's folder does not exist. `$XDG_RUNTIME_DIR` there held only `.flatpak`, `flatpak-info` and `p11-kit`, and connecting gave `ENOENT`. This agrees with D3.

`os.pidfd_open(0)` gave `EINVAL`.

Two more, measured:

- A second instance started with `flatpak run --parent-pid=<the server's instance> --parent-share-pids`, to see whether it would then have a PID the server can see, did not start: `bwrap: Setting pidns failed: Operation not permitted`. Not looked into further.
- `flatpak-spawn --host` from the server, with the published permissions, failed: `Portal call failed: org.freedesktop.DBus.Error.ServiceUnknown`. Without the permission there is no host command to mark.

**Reading.** Each instance has its own PID namespace, and the kernel reports a peer outside the reader's namespace as PID 0. So inside the Flatpak, "PID 0" means "not in my instance" and nothing finer. The pidfd for such a peer is a real handle, but the server has nothing to compare it with.

### 5. A host command started from the Flatpak

The server ran in the sandbox with `--talk-name=org.freedesktop.Flatpak` for that one invocation, and started `flatpak-spawn --host python3 … connect` as a tool call. Run once with the subreaper set and once without. All measured:

| | Subreaper set | Subreaper not set |
| --- | --- | --- |
| The host command connected | Yes | Yes |
| `SO_PEERCRED` | pid **0**, uid 1000, gid 1000 | pid **0**, uid 1000, gid 1000 |
| Chain the server could walk | None | None |
| Reaches the server, or the tool-call PID | No | No |
| `SO_PEERPIDFD` | A pidfd, PID `0` | A pidfd, PID `0` |
| The server's own child at that moment | `flatpak-spawn` (PID 4), running | `flatpak-spawn` (PID 4), running |
| The client's parents, as it saw them on the host | `flatpak-session-helper`, `systemd --user`, `systemd` | The same |

For comparison, a child the server started inside the sandbox in the same runs was PID 3 with a chain to the server.

**The result.** The host command is not a descendant of anything the server can see. On the host its parent is the Flatpak session helper, a service of the user's session, not the sandbox. From inside, the server sees PID 0. The subreaper setting changes nothing, because the host command was never in the server's tree. What the server does see is its own `flatpak-spawn` child, alive while the host command runs. Nothing measured ties the PID 0 peer to that child.

### 6. Leaving a cgroup

A process started with `systemd-run --user --scope` tried to move itself by writing its PID to another cgroup's `cgroup.procs`. Both files were owned by uid 1000, mode 644. Measured:

| Target | Write | `/proc/self/cgroup` after |
| --- | --- | --- |
| A sibling scope the script had started (`…/app.slice/d14-…-scope-b.scope`) | **Accepted** | The sibling scope: it moved |
| The parent, `…/user@1000.service/app.slice` | Refused: `EBUSY` | Unchanged |

Before the first write it was in `…/app.slice/d14-…-scope-a.scope`. Both processes then exited by themselves and both scopes were gone at the end.

**Reading.** The refusal for `app.slice` is, I believe, the kernel's rule that a cgroup with controllers handed down to children holds no processes of its own. It is not a permission check. Any other scope or service of the user would do as a target.

### 7. Reading the server

`/proc/sys/kernel/yama/ptrace_scope` is `1`. The server had `D14_MARKER=d14-marker-7c1e` in its environment. All measured:

| Reader | `/proc/<server>/environ` | `/proc/<server>/maps` | `/proc/<server>/mem` |
| --- | --- | --- | --- |
| Not a descendant: started by the driver | Read; marker found | Read | Open refused: `EACCES` |
| Not a descendant: a transient systemd service | Read; marker found | Read | Open refused: `EACCES` |
| A descendant: a tool call of the server | Read; marker found | Read | Open refused: `EACCES` |
| Not a descendant; server had set `PR_SET_DUMPABLE` to 0 | `EACCES` | `EACCES` | `EACCES` |
| A descendant; server had set `PR_SET_DUMPABLE` to 0 | `EACCES` | `EACCES` | `EACCES` |

`mem` was refused at `open`, so no read at an address was reached. `/proc/<server>/status` stayed readable in every row, and the not-dumpable server still got `SO_PEERCRED` and walked a chain as before.

**Reading.** With `ptrace_scope` at 1 a process may attach only to its own descendants. A tool call is the daemon's descendant, not its ancestor, so it is refused like anyone else. The environment needs only read access, which the same user has. So a secret in the daemon's environment is open to any command of the user, and one in its memory is not, on this setting.

## What it means

### (i) Marking a client by descent, with the daemon as subreaper

- **Confirmed natively, with one correction to the wording.** The mark is "descends from the daemon", not "descends from a tool-call process". After adoption the tool-call PID is not in the chain. (Reading, from part 1.)
- **It rests on a rule the daemon must keep:** everything it starts as a child is either a tool call or known by PID to be something else. A helper the daemon starts for its own use, if it ever connected back, would be marked.
- **It does not say which tool call.** If a mark ever has to carry a run's id, descent with adoption cannot supply it for an orphan.
- **The daemon must reap.** It did here, and its `waitpid` returns PIDs it never started. Code that waits for children must expect them.
- **Use `SO_PEERPIDFD`, by number.** It works from Python 3.14 and closes the gap that `SO_PEERCRED`'s number leaves.
- **The ways round are as the decision says:** `systemd-run --user` and a D-Bus service both shed descent. Nothing new there.
- **A cgroup per command would not be a stronger mark** (option 5): a process moved itself out with one write. It stays what D9 used it for, a way to stop a command and what it started.
- **Keep secrets out of the daemon's environment,** or make the daemon not dumpable. This bears on option 2 more than on the mark: a secret a frontend gets from the daemon's environment is one any command can read. What else `PR_SET_DUMPABLE` changes for the daemon was not measured.

### (ii) A host command started from the Flatpak

- **The descent mark cannot reach it.** The peer is PID 0, with or without the subreaper. This is measured, and it answers P7: no.
- **Option 6, "the sandbox as the mark", is half right.** A peer outside the instance is told apart from one inside: PID 0 against a real PID. But PID 0 was also what a second instance of the app showed, and a process on the host. If the window is a second instance, as D10's start-on-demand makes likely, the window is PID 0 too. (Measured for a second instance running `python3`; that the window would be one is a reading.)
- **So in the Flatpak, with host access and no sandbox, the daemon cannot tell a frontend from a host command by anything the kernel reports about the peer.** Only peers in the daemon's own instance can be walked, and those worked as natively, adoption included.
- **What is left is outside this experiment.** The contained case is unaffected: the inner sandbox could not reach the socket at all. For the uncontained host command the choices are a mark that is not descent, or saying plainly that in this one arrangement the mark does not exist. A frontend started by the daemon's own instance would have a walkable PID; a frontend in another instance does not. None of that was measured here.

## A fault in the first run

The first run's D-Bus case (part 2 b) made the `HostCommand` call with `gdbus call`, giving the command as `[b'…', …]`. The session helper answered `InvalidArgs: No command given`, so nothing connected. The fault was in how the script spelled the arguments, not in the route. The script now makes the call with `busctl`, spelling each byte string out, and the whole run was repeated. Before the second run the `busctl` form was tried once by hand with `/usr/bin/true` as the command, which ran and exited.

The second run also added the `--parent-share-pids` case in part 4. Every other result is the same in both runs.

## Not measured

- **Tureen itself as the daemon,** or a daemon with GTK or threads. A subreaper set in one thread holds for the whole process; that is the kernel's documented behaviour and was not tested.
- **PID reuse.** The gap `SO_PEERPIDFD` closes was reasoned, not provoked.
- **When an orphan arrives.** The server saw adopted orphans as its children and at `waitpid`. Whether it can be told at the moment of adoption was not tried.
- **A daemon started on demand by a frontend,** as D10 describes. Its parents would differ; the peer checks should not, but it was not run.
- **Whether a pidfd for a PID 0 peer polls as exited when that peer ends.** Only its state while the peer lived was read.
- **Why `--parent-share-pids` was refused,** and whether any arrangement lets two instances share a PID namespace.
- **Other routes round descent:** `at`, a terminal emulator, a D-Bus activated service of some other kind. Two routes were enough to show the class.
- **Creating a new cgroup and moving into it.** That would have made something outside the experiment's folder. Moving to an existing sibling was enough.
- **Reading the server's memory at an address.** `open` was refused, so there was nothing to read from. `ptrace` attach itself was not tried; the `mem` refusal is the same check.
- **A different `ptrace_scope`.** With 0, memory would likely be readable by any process of the user. Not changed, because that needs root.
- **Reading a daemon in the Flatpak from the host,** through `/proc` on the host side.
- **Another kernel, distribution, Flatpak version, or a system-wide installation.**
- **Nothing was left unmeasured because of the safety rules** except the two cgroup and `ptrace_scope` points above. No process had to be stopped: at the end none of the 58 host PIDs the run recorded was alive, every transient unit the run had named was inactive, the app's runtime folder was empty again, and `flatpak ps` listed no instance of the app.
