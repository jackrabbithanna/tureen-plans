# D10: a daemon's socket between instances of the Flatpak

Run on 2026-11-27, on one machine: a Raspberry Pi running Ubuntu 26.04.1 (aarch64) with GNOME 50 and Flatpak 1.16.6, against the installed `io.github.jackrabbithanna.Tureen` (user installation, GNOME 51 runtime) with its published permissions and no override. **Every result below rests on this one machine and this Flatpak version.**

The question came from [Process model, PM7](../../decisions/process-model.md#pm7-the-daemons-life): do two instances of the Flatpak share a runtime folder where a daemon's socket could live? Tureen itself was not started; the script ran `python3` in the app's sandbox.

Files in this folder:

- `d10.py`: the experiment. Standard library only. `python3 d10.py run OUT.jsonl` on the host runs everything; a final argument `4` runs part 4 alone. It starts each role in a new instance with `flatpak run --command=python3`. Every process ends by itself at a deadline, and the script sends no signals.
- `ubuntu-26.04-aarch64.jsonl`: the full run. Its part 4 is not to be used (see "A harness fault").
- `ubuntu-26.04-aarch64.part4.jsonl`, `run-part4.log`: part 4 run again after the fault was fixed.

## Short answer

- **Yes, they share one.** `$XDG_RUNTIME_DIR/app/io.github.jackrabbithanna.Tureen/` is the same folder in every instance of the app and on the host, at the same path (`/run/user/1000/app/<app id>/`). A socket bound there by one instance was connected to from a second instance and from the host.
- **A lock file there works across instances.** While the server held `flock` on it, a second instance could not take it. After the server died without tidying up, the socket file was still there, connecting gave `ECONNREFUSED`, and the lock was free. A new server then took the lock, removed the stale socket and was reachable. So "the lock is free" is a sound test for a stale socket.
- **A server started by a first client outlives that client.** A detached child (`start_new_session`, no inherited input or output) carried on after the command that started it had ended and `flatpak run` had returned, and answered a new instance and the host. No portal call is needed for this.
- **The folder outlives the instances.** It stays until logout, so a crashed server's socket and lock file are still there for the next one to find.
- **The host is inside the trust boundary, other Flatpaks are not.** Anything running as the user on the host can reach the socket. Another app's sandbox does not have this app's folder.

## What was measured

### 1. What two instances share

| Place, as the app sees it | Same in two instances running together | Seen from the host | After the last instance exits |
| --- | --- | --- | --- |
| `$XDG_RUNTIME_DIR/app/<app id>/` | Yes | Yes, at the same path | Kept, with its contents |
| `$XDG_RUNTIME_DIR/` itself | Yes. It is not the host's runtime folder but one made for the app, on the host at `$XDG_RUNTIME_DIR/.flatpak/<app id>/xdg-run`. | Only at that other path | Kept in these runs |
| `/tmp` | Yes | No | Usually replaced by a new one; once it was kept. Not to be relied on. |
| An abstract socket | Yes | Yes | Gone with its process |

Each instance had its own instance id, and instances running together had different PID and mount namespaces. All shared the host's network namespace, because the manifest has `--share=network`; that is why the abstract socket was reachable from everywhere.

The app's own `$XDG_RUNTIME_DIR` holds only `.flatpak`, `app`, `bus`, `doc`, `flatpak-info`, `p11-kit` and `wayland-0`.

### 2. A server in one instance, a client in another

The server held a lock on `d10-a.lock`, bound `d10-a.sock` (mode 600) and an abstract socket, and answered each connection with its instance id.

| Client | Socket in the app folder | Abstract socket | Lock |
| --- | --- | --- | --- |
| A second instance | Connected; the reply named the server's instance | Connected | Held by another process |
| The host | Connected | Connected | not tried |

Starting a new instance, connecting and exiting took about 0.4 s in all, against 0.2 s for an instance that only printed its identity.

### 3. A server that dies without tidying up

The server ended with `os._exit`, leaving its socket and lock file.

| Then | Result |
| --- | --- |
| The socket file | Still there, seen from a new instance and from the host |
| Connecting to it | `ECONNREFUSED`, from both |
| The lock | Free: the new instance took it |
| A new server | Took the lock, removed the old socket, bound a new one; a client in another instance connected |

### 4. A first client starts the server and exits

A command in one instance started the server detached, checked that it answered, and exited. A client in a new instance and the host then tried at once, while `flatpak ps` was read.

| How the server was started | `flatpak run` returned after | Where the server ran | Still answering afterwards | Gone after its deadline |
| --- | --- | --- | --- | --- |
| A detached child process | 0.32 s | The starter's own instance, as process 3 | Yes, to a new instance and to the host | Yes; instance no longer listed |
| `flatpak-spawn` (the Flatpak portal) | 0.52 s | A new instance | Yes | Yes |
| `flatpak-spawn --watch-bus` | 0.52 s | A new instance | Yes | Yes |

In the first row the instance stays alive, and listed by `flatpak ps`, for as long as the server runs, though the command it was started for has ended.

`--watch-bus` did not end the server when the starter exited. The likely reason is the first row's result again: the detached `flatpak-spawn` process itself outlived the starter and kept its bus connection. It was not looked into further, because the plain child process is enough.

## A harness fault

The first run of part 4 reported nothing useful. The driver read each command's output through pipes and waited for end of file. The sandbox's own first process keeps those pipes open for as long as anything in the instance lives, so the driver did not get control back until the server had already ended (10.5 s instead of 0.3 s), and the "afterwards" check found nothing. The driver now writes output to files and waits only for the process. This is D8's lesson again: never wait for end of file on a pipe a sandbox may be holding. It will matter to Tureen too, wherever a client starts a daemon and reads its output.

## What it means for the plans

The process model was decided later the same day: a daemon, with its socket and lock where this section puts them. See [Process model](../../decisions/process-model.md).

- **The socket has a home in the Flatpak:** `$XDG_RUNTIME_DIR/app/$FLATPAK_ID/`, with a lock file beside it. Natively the plans use a folder under `$XDG_RUNTIME_DIR`; the two can be one rule, "the app's folder in the runtime folder".
- **Starting on demand works in the Flatpak** with an ordinary detached child. Neither systemd nor the portal is needed.
- **Not the abstract socket.** With `--share=network` it is in the host's network namespace, where any process on the host, and any other sandboxed app that shares the network, can connect to it. The file socket is reachable only by this app and the host.
- **Not `/tmp`,** which does not reliably last.
- **The host can reach the Flatpak's daemon.** A natively installed `tureen` command could attach to a daemon running in the Flatpak, and the protocol's version check would have to cover that. It also means the socket is in reach of any uncontained host command, which is the case [PM8](../../decisions/process-model.md#pm8-the-approval-channel) already describes.
- **Contained commands are unaffected.** The folder is under `/run/user`, which D2's and D8's profile hides, and D3's inner sandbox has no runtime folder. Neither was measured again here.

## Not measured

- Tureen itself as the server, or a server with GTK loaded.
- What `flatpak kill`, an update of the app while a server runs, or logout do to the server.
- Whether GNOME's background-apps list shows an instance kept alive only by a detached server, and whether the Background portal has a say.
- Another Flatpak version, or a system-wide installation.
- Whether another sandboxed app really can't see the folder. That is Flatpak's design and was taken as given.
