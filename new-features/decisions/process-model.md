# Decision: process model

Opened on 2026-11-27. **Decided on 2026-11-27: a background daemon owns the engine.** Listed as A1 in [Open questions](../open-questions-before-development.md). The four options and what other projects did are in [the overview](../architecture.md#process-model); this page holds the decision, how it was reached, and what is still open inside it. The other pages are listed in [Decisions](README.md).

**One project.** This decision changes every plan. Revise it together with [Engine interface and protocol](engine-interface-and-protocol.md), which is the other half of the same design.

## The question

When more than one thing wants Tureen's engine at once (the window, a `tureen` command, `tureen mcp`, the search provider, a scheduled recipe), where does the engine run: in each process, in the window's process, or in a background process of its own?

## What rests on it

| Plan | What the decision means there |
| --- | --- |
| [Command line](../tureen-cli.md#how-it-starts) | A command is a client. It starts the daemon if none is running. |
| [MCP server](../mcp-server.md#stdio-tureen-mcp) | `tureen mcp` is a bridge from stdio to the daemon. The HTTP listener lives in the daemon. |
| [MCP client](../mcp-client.md#open-questions) | The daemon owns the connections to MCP servers, so one running stdio server is shared by every client (C18). |
| [Conductor](../conductor.md#two-kinds-of-recipe) | A run in progress finishes after the window closes. A scheduler, if recipes are scheduled (B5), has one home. |
| [OS agent](../os-agent-computer-tools-use.md#containment-and-approval) | Commands are children of the daemon. The daemon's socket is the approval channel and must be out of their reach. |
| [GNOME](../gnome-desktop-integration.md#7-d-bus-interface) | The D-Bus interface shrinks to application actions. The search provider reads the database itself. |

## The decision

Of the four options (**A** every process has its own engine; **B** everything goes through the running app; **C** a daemon owns the engine; **D** as A, with a small hand-off interface on the running app), **C** is chosen. Five answers were given with it:

| | Decided on 2026-11-27 |
| --- | --- |
| **The engine** | A daemon, started as `tureen daemon`: a subcommand of the one `tureen` launcher, not a second program, with no GTK loaded in its process. |
| **One engine, always** | The window, every command and `tureen mcp` are clients. There is exactly one engine for each data folder, and a lock file beside the socket enforces it. No process embeds a second engine beside a running one. Where no daemon can be started, a command becomes the engine itself for its own lifetime, holding the same lock (PM5). |
| **Its life** | Never started at login. When its last client has gone it finishes the runs in progress, notifies, and exits; with no run in progress it exits after a grace period of seconds. Nothing new is started with no client attached. |
| **Starting** | The first client that needs it starts it, as a detached child. This is the way everywhere, the Flatpak included. Native installs also ship systemd user units with socket activation, which are optional: the daemon uses a socket it is handed, or binds its own. |
| **Build order** | The route is unchanged. First the engine protocol, and every existing tab moved onto it inside the window's process. Then the engine moves into the daemon. |

The lifetime answer refines B10, which was answered "no" earlier the same day. It still holds that Tureen does not start at login and that nothing lingers once work is done. What changed is that work already started is allowed to finish with no window.

## The decision in parts

PM1 and PM2 record how the decision was reached and are now history. PM3 to PM8 say what the decision makes of each matter. A line marked **proposed** is a consequence drawn while writing this page, not something discussed; see [what is new and what is not](README.md#what-a-page-holds).

### PM1. What has to be decided before development, and what can wait

Superseded. The first analysis proposed committing only to a protocol-shaped interface and leaving the daemon as a dated question. The daemon is now decided, so the split no longer applies. What survives is the order of the work: the interface in process first, the daemon second.

### PM2. Is a daemon wanted at all

Answered: yes. The table is kept because it shows what the daemon is for.

| Need | Without a daemon | What the daemon gives |
| --- | --- | --- |
| A run carries on when the window closes | The application would have to hold itself open. | The run finishes in the daemon, which then exits. A crash or hang of the window does not stop it. |
| One writer to the database | Several writers, with rules for all of them. | One writer, as a guarantee, because nothing else runs an engine. |
| One view of busy models | Each process knows only its own requests. | One registry. |
| A shared stdio MCP server (C18) | Each process starts its own. | One connection for all. |
| An engine with no GTK in its process | A command has this; the window does not. | Everything has it. |
| The HTTP MCP server | Only while the window is open. | While any client is attached. Not "whenever the user is logged in": that would be background running, and B10 is no. **As built (WP-139, 2026-12-04):** open while a client is attached, `mcp_server.http` is on and a token is held; an HTTP request does not keep the daemon alive by itself, and the listener's calls are cancelled when it closes. |
| Scheduled recipes (B5) | Only while the app is open. | One scheduler. They still fire only while the daemon is up, since it is not started at login. B5 is open and no longer bears on this decision. |
| The search provider | Reads the database directly, read-only. | Nothing. It stays a reader (PM3). |

### PM3. Rules for engines side by side

Mostly dissolved. With one engine there are not two writers, there is one busy registry and one model list cache, and a client learns of every change from the daemon's events. What is left:

| Matter | Rule |
| --- | --- |
| Starting a second engine | Can't happen: the lock (PM4) is taken before the database is opened for writing. |
| Migrations | Only the engine migrates, on starting, under the lock. No client opens the database for writing. **Proposed.** |
| Readers beside the writer | The search provider reads the database read-only, in WAL mode, without the daemon. The window and the command do not: every read of theirs is a call (decided on 2026-11-27, [C44](engine-interface-and-protocol.md#ep2-the-calls)). The provider never migrates, and when the database's version is not the one it was built for it gives no results (decided the same day). **Noted on 2026-12-06:** a read beside the writer is measured in [WP-200](../development/step-8.md#wp-200-measurements) before the reader is built. |
| `busy_timeout` | Still worth setting, for the readers. |

The two-process write test the first analysis asked for is no longer needed. A test that a second engine can't start is.

**Decided on 2026-12-04, for step 6:** the reaper's rule that it sends no signal gains one exception. A stdio MCP server that does not end when its input is closed is sent SIGTERM and then SIGKILL, by one function, to the one PID the daemon started and still holds unreaped. Never a process group, and never a server's own children ([WP-151](../development/step-6.md#wp-151-a-connection-over-stdio)). Whether a connected server keeps the daemon up is **proposed**: no.

**Decided on 2026-12-05, for step 7:** commands are started through `reaper.spawn` and ended by the same one function, to one PID. An uncontained command's children are not signalled; C36's adopter that ends orphans is not built ([WP-175](../development/step-7.md#wp-175-the-command-runner)).

### PM4. Attach if present, embed if not: present how

Replaced by the one-engine rule. "Embed if not" is gone: a client attaches, and if nothing is there it starts the daemon and attaches to that.

**Where the socket is.** The path is the discovery; no bus is needed.

| Install | Folder |
| --- | --- |
| Native | `$XDG_RUNTIME_DIR/tureen/` |
| Flatpak | `$XDG_RUNTIME_DIR/app/<app id>/`, which every instance of the app shares and the host also sees ([D10](../experiments/d10/results.md)) |

A socket file, mode 600, and a lock file beside it. Never an abstract socket, which with `--share=network` any process on the host could connect to, and never `/tmp`, which does not reliably last in the Flatpak (both D10).

**The lock is the rule.** The engine holds `flock` on the lock file for as long as it lives. So:

- A client that connects is attached.
- A client that can't connect, and finds the lock held, waits a moment and tries again: an engine is starting.
- A client that can't connect, and could take the lock, knows any socket file there is stale. It starts the daemon, which takes the lock, removes the old socket and binds a new one. D10 measured each of these steps across instances of the Flatpak.

**One daemon for each data folder.** A native install and the Flatpak keep their data in different places and so have different daemons and different sockets. D10 found the host can connect to the Flatpak's socket, so a native `tureen` could attach to the Flatpak's daemon; it does not, because it is looking in its own folder. **Proposed.**

A systemd user unit with socket activation is the optional second way of creating the same socket, on native installs only; see PM7.

### PM5. With no session

Commands must work with no graphical session. The daemon needs no bus and no display, only the runtime folder for its socket. What a session-less shell has is still not known:

- Over SSH, is `$XDG_RUNTIME_DIR` set, and does a user's systemd instance run? Probably yes on Ubuntu, where a login session creates both; to check.
- From cron, probably neither, unless lingering is switched on for the user; to check.
- Whether the keyring can be read in either case is D6.

**Decided on 2026-12-01:** this is not built. With `XDG_RUNTIME_DIR` unset a command uses `/run/user/<uid>` when it exists, is the user's own and is mode 700; otherwise it stops with a message. The command never runs the engine itself. To look at again when real SSH and cron are measured. The paragraph below is kept as the record.

**If there is no runtime folder,** no daemon can be reached or started, and the command becomes the engine itself: it takes the lock, runs the engine in its own process through the in-process form of the protocol, and exits when its work is done. This is the same code as the first step of the build order, so it stays tested.

Open: the lock has to be somewhere both a daemon and such a command would look, and without a runtime folder that can't be the runtime folder. A lock file in the data folder, held as well as the one beside the socket, would cover it. **Proposed, and to be worked out with the check above.**

### PM6. The hand-off interface

Dropped. It belonged to option D: a command with its own engine asked the running app, over D-Bus, to show an approval card (`RequestApproval`) and told it when a session changed (`SessionChanged`). With one engine both are the daemon's ordinary work. An approval request goes to every attached client and the first answer wins; a client hears of a changed session as an event.

What D-Bus keeps is in [GNOME item 7](../gnome-desktop-integration.md#7-d-bus-interface): application actions, and nothing that mirrors the engine.

The first analysis asked whether a caller of `RequestApproval` could be trusted, since any program on the session bus could call it. That question moves to the socket and is PM8.

### PM7. The daemon's life

**Decided on 2026-12-02,** for [step 4](../development/step-4.md#wp-108-who-answers-and-waiting-alone): a run that waits for an answer keeps the daemon up until the question's expiry (`approval.wait_seconds`, five minutes), with a notification; the question is then closed as unanswered. With no notification service it is closed at once. As built until then, a waiting run does not keep the daemon. The same day: an answer is taken only from a window or from the connection that started the run.

| Matter | Decided, or proposed |
| --- | --- |
| Starting | **Decided.** The first client starts `tureen daemon` detached, with no input or output inherited, and waits for the socket to answer. D10 found this works in the Flatpak as an ordinary child process, and that the daemon outlives the client that started it. |
| systemd | **Decided: optional, native only.** A `.socket` and a `.service` user unit. systemd then owns the socket, starts the daemon on the first connection, logs it and gives it the user manager's environment. The daemon uses the passed socket if there is one and binds its own if not, so no client knows which way it was started. Open: whether the units are enabled by default by a distribution package, and how the lock rule in PM4 reads when systemd holds the socket before any engine exists. |
| Stopping | **Decided.** With no client attached: if runs are in progress, finish them, send a notification for each, and exit; if none, exit after a grace period of seconds, so that commands run one after another reuse one daemon. Open: the length of the grace period. |
| A run that needs approval with nobody attached | **Proposed.** A desktop notification whose action opens the window on the approval card. If no answer comes within a time limit (five minutes unless changed; decided on 2026-11-27), the run is interrupted; the [stored log](../architecture.md#runs-and-events) lets it be picked up. With no notification service (SSH), it is interrupted at once. Since the [engine protocol](engine-interface-and-protocol.md) was decided, the waiting is a stored fact (the stretch ended with an interrupt) and the time limit is the interrupt's expiry. |
| Closing the window during a run | Follows from "stopping": the run carries on. The window should say so, and offer to stop it instead. See [GNOME item 5](../gnome-desktop-integration.md#5-background-running). |
| Logout | Runs are interrupted; the stored log is what lets them be picked up. |
| Upgrades | **Decided on 2026-11-27 (C41): the new version always takes over.** An older daemon is told to exit, whether or not a run is in progress, and the new one is started. A run in progress is interrupted and closed as the [specification](../engine-protocol.md#9-the-daemon-restarts-while-a-run-waits) closes runs when the daemon restarts; the window says a run was interrupted by the update (my reading). A daemon never serves a client newer than itself. The earlier proposal, kept as the record: **Proposed.** A client and the daemon check each other's protocol version on attaching. A newer client asks an idle older daemon to exit and starts its own version. If the older daemon has a run in progress, the client says so and offers to wait or to stop the run. A daemon never serves a client newer than itself by guessing. The version exchange is the protocol's `initialize` call, which carries this binding's version and those of A2A and AG-UI ([specification](../engine-protocol.md#opening-a-connection)). |
| Environment | A run started from a command carries its working folder and the variables that matter in the request, because the daemon's own environment is whichever client's happened to start it, or systemd's. |
| Logging | Open. Under systemd, the journal. Otherwise a file Tureen keeps. |
| The scheduler | In the daemon and nowhere else, if B5 is yes. |
| In the Flatpak | [D10](../experiments/d10/results.md): the socket and lock work across instances, and the instance that holds the daemon stays alive while it runs. Not measured: `flatpak kill`, an update of the app while the daemon runs, logout, and whether GNOME's background-apps list shows an instance kept alive only by the daemon. |
| Output of a started daemon | A client must never wait for end of file on a pipe the daemon, or its sandbox, may hold. D8 and D10 were both caught by this. |

**Measured on 2026-12-13 (D12, [WP-236](../development/step-9.md#wp-236-the-flatpak-on-a-real-desktop-with-d12)), on the user's desktop:** the Flatpak of step 9 (`f431a59`) on GNOME Shell 50.1 with xdg-desktop-portal 1.21.1, a long reply working and the window closed each time.

| Matter | What was seen |
| --- | --- |
| `flatpak kill` | The daemon ends with everything in its sandbox. At the next start the run is closed as failed with the code `interrupted`, as after a native daemon is killed. |
| An install of another build over it | The run goes on: the daemon stays on the deployment it was started from. A window started from the new deployment, in a sandbox of its own, attaches to it by the shared socket's folder (D10, seen on a desktop). The two builds had one version number, so the daemon was not asked to give way; with a later number the take-over rule above applies as natively. **Changed on 2026-12-27 (step 19, [WP-383](../development/step-19.md#wp-383-a-daemon-that-gives-way-to-a-new-build)):** each build has a stamp, and the next window started from another build of the same version takes the daemon over as a later version does, so such a run is then closed as interrupted. The install alone still leaves it going. Not measured again in the Flatpak. |
| Logout and login | The daemon is ended by a signal it handles and closes its working runs itself, as cancelled: the chat shows the reply with **Stopped**, the word for a person's own stop. **This is not what the table above says of a logout** ("Runs are interrupted"): as built since WP-51, SIGTERM closes working runs as cancelled, natively too. **Decided by the user on 2026-12-13: closed as interrupted, saying why. Built in step 9, WP-237 (`311975d`):** on SIGTERM or SIGINT the working runs are failed with the code `interrupted` and "Interrupted: Tureen’s background service was ended, as at a logout or a shutdown", no notice is sent for them, and those waiting for an answer stay waiting. The "As built" row "Stopping" below is of 2026-11-30 and is so changed. |
| GNOME's Background Apps | Tureen is not listed while only its daemon lives. Read from the portal's source and not tried further: its monitor counts a Flatpak as running only while the process that started the sandbox lives, which is the window; fixed on the portal's main branch alone (2026-10-28). **So the Background portal need not be asked for the daemon to go on,** and asking would not list it on this portal. Nothing of the desktop ends the daemon either: GNOME's backend allows a background app without asking, and the monitor ends one only where its stored permission is `no`. |
| The daemon's notices | Taken by the portal in the Flatpak, though the daemon is not dumpable: the bus's peer there is Flatpak's proxy, whose `.flatpak-info` the portal reads. A reply finished with nobody attached and a run waiting for an answer each gave a notice, and each opened Tureen at its session. Nothing was built for it. |

**As built on 2026-11-30 (WP-51).** `src/daemon.py`, with `engine/attach.py` (the client's side), `engine/lock.py` and `engine/reaper.py`.

| Matter | As built |
| --- | --- |
| Files | `tureen.sock` and `tureen.lock` in the runtime folder (`$XDG_RUNTIME_DIR/tureen/`, or `app/$FLATPAK_ID/` in the Flatpak); `engine.lock` and `daemon.log` in the data folder. With no `XDG_RUNTIME_DIR` the daemon refuses: there is no fallback (the user's choice stands from the brief; a session-less command is step 3's). |
| Two locks (PM5's proposal, built) | The daemon holds the lock beside the socket and then the data folder's. The window's own engine takes the data folder's lock as well, until WP-56: a window and a daemon on one folder refuse each other. The files are never deleted. |
| Exit codes | 0 stopped; 1 failed; 2 usage; 3 no runtime folder; 4 another daemon holds the lock; 5 another engine holds the data folder; 6 something else listens on the socket. |
| A client attaching (`attach`) | Connects, or waits while the lock is held, or starts the daemon when the connect failed for want of a listener and the lock is free: detached, its own session, nothing inherited, never read from. It waits 30 s for a daemon nobody is starting and up to 10 minutes while the lock is held (a migration). The daemon states the identity of its data folder in `initialize` (`dataFolder`), and a client of another folder refuses it. A daemon about to exit refuses `initialize` with -32004 and `{"reason": "stopping"}`, and the client tries again. |
| Its life | Clients are counted from `initialize`; a marked connection is not one. With none: runs in progress are finished and it exits at once; otherwise it exits after the grace (30 s, `--grace`). A run that waits for an answer does not keep it: the run stays stored as waiting and the next daemon has it. The notice for each run finished alone is a seam (`finished_alone`), not built. |
| Stopping | On SIGTERM or SIGINT, or its own decision: no new client, the engine stopped (working runs closed as cancelled, the engine's rule), the socket removed, the stores closed, the locks released; a watchdog ends it after 30 s. A daemon killed leaves its working runs to be closed as interrupted by the next. |
| Hardening | Not dumpable from its first statement (`TUREEN_DAEMON_DUMPABLE=1` for development). Its own files are made private by explicit modes; the process umask is left. It sends no signal to anything. |
| Children | It adopts orphans and reaps them by exact number. Code that starts a process uses `reaper.spawn` and `reaper.wait`, and a test fails for any other spawn in `src/` but the daemon's start in `attach`. |
| Logging | The journal when stderr is the journal; otherwise `daemon.log`, 2 MiB and two kept, mode 600, opened only once both locks are held. |
| systemd | The units are installed for a native prefix and enabled by nothing. A handed socket is used when `LISTEN_PID` is this process and it is the listening socket at the expected path; it is never shut down or unlinked. The lock rule with systemd: the daemon still takes both locks; a daemon not handed the socket refuses (6) when anything listens there, told from `/proc/net/unix` without connecting. |

### PM8. The approval channel

**Decided on 2026-12-04,** for [step 5](../development/step-5.md#wp-131-the-door): a client is not proved to be the window. An outside client arrives only through `tureen mcp` or HTTP, and the daemon gives those connections the `mcp` profile itself; they have no engine call and cannot answer a run. Other programs under the user's login are trusted. A bridge that Tureen's agent started is marked and may list tools and call none.

Unchanged by the decision, and now certain to matter: the daemon's socket is the approval channel, and it must be out of reach of the commands the agent runs.

D2 measured the contained case: with `/run` hidden, a socket under the runtime folder can't be reached from inside the sandbox. D3 measured the Flatpak's inner sandbox: no bus, no runtime folder and none of Tureen's data folder are visible in it, with no extra argument. A command run directly in the app's own sandbox reaches all three, so that is never done. D8 measured the Flatpak with host access: in the host's bubblewrap with D2's profile the bus, the runtime folder and `org.freedesktop.Flatpak` are out of reach, as natively. D9 measured Landlock on its own: it does **not** keep the bus out, so a socket in the runtime folder is in reach of a Landlocked command, which counts as uncontained here. D10 adds that the Flatpak's socket folder is visible on the host at the same path, so an uncontained host command reaches the Flatpak's daemon too.

The uncontained case is harder to state than the plans do. In "ask by rule" mode, or a Flatpak with host access and no sandbox, a command runs as the user. The plans say the secret, passed by environment, is then the only guard, and that the command's environment has Tureen's secrets removed. But a command with the user's full rights can also read the database, where remembered approval rules will live ([Settings storage](settings-storage.md#ss7-settings-the-agent-must-not-change)), and may be able to read other processes' memory or environment. D8 adds that an uncontained host command can't be stopped completely, and that one short line run with the user's rights (`kill -KILL -1`) ended the whole desktop session during the experiment. So the question for the uncontained case is not "how is the secret hidden" but "what is the secret expected to stop". An honest answer may be: accidents and unsophisticated misuse, and nothing more, and the approval card should say so when no sandbox is in use.

Open, and new with the daemon: how a client proves it is a frontend and not a command the agent started (C38). The socket's mode and the peer's user id show only that it is the same user. Worked through and decided [below](#c38-telling-a-frontend-from-a-command-the-agent-started), but for the Flatpak's host commands.

This belongs to [Containment and the Flatpak](containment-and-flatpak.md) as much as here.

#### C38: telling a frontend from a command the agent started

**Worked through and decided on 2026-11-27,** but for one question ([Questions](#questions)). The mark was then measured ([D14](../experiments/d14/results.md)): it works natively, with one correction to its wording, and it does not reach a host command started from the Flatpak. See [What D14 found](#what-d14-found). It was taken up because [the layering rule](settings-storage.md#what-a-layer-may-do) rests on it: "only the user may loosen policy" means nothing if a command a model started can say it is the user.

**What is being protected.** Three things a client of the daemon can do that a model's command must not:

1. answer an approval, its own included;
2. loosen a policy setting, add an "always allow" rule, or widen the allowed models;
3. start a run under looser rules than the run it came from: `tureen chat` on a paid host, from an agent's shell.

**The three cases.**

| Case | Can the command reach the socket? | From |
| --- | --- | --- |
| Contained: bubblewrap natively, the Flatpak's inner sandbox, the host's bubblewrap from the Flatpak | No. Nor the bus, nor Tureen's data folder. | D2, D3, D8 |
| Uncontained: "ask by rule", or Landlock alone | Yes. It is the user: the socket, the database file, the artifact files and the session bus. | D9, D10 |
| An outside MCP client | Only through `tureen mcp` or the HTTP listener, under the `mcp` profile. | [MCP server](../mcp-server.md#policy-for-outside-clients) |

So C38 is a question about the uncontained case only. Where commands are contained it does not arise, and containment is the default wherever a sandbox works.

**What cannot be had.** An uncontained command has every right the user has. Whatever the daemon checks on its socket, such a command can also:

- write `tureen.db` directly, and with it the rules, the allowed models and the record of how each arrived;
- call anything the window offers on the session bus;
- start any program the user could, and ask another service to start one for it.

No check at the socket makes that a boundary. What a check can do is stop a model that tries the obvious thing, and stop accidents: a script that happens to call `tureen`, a model that reads `--help` and answers its own question. That is worth having, and it should be described as that. PM8 says as much above; this makes it the premise.

**The options.**

| | Option | For | Against |
| --- | --- | --- | --- |
| 1 | **Nothing more.** The socket's permissions, and the approval card says the command runs with the user's rights. | Honest. Nothing to build. | A model need only run `tureen` to approve itself. The obvious thing works. |
| 2 | **A secret** frontends hold and commands don't. | Familiar. | Where does a second window, or a command on a terminal, get it? Any place they can read, a command with the user's rights can read: a file, the keyring, another process's environment. It adds a thing to manage and stops nothing option 3 doesn't. |
| 3 | **Descent.** The daemon knows the processes it started for tool calls. When a client connects, the kernel says which process it is (`SO_PEERCRED`); the daemon walks up its parents. A client that descends from a tool call is marked as agent-started for the life of the connection. | No secret. Nothing for a frontend to do. The mark is the daemon's own knowledge, not a claim. | A process can shed its parents: a double fork leaves it adopted by another process. See option 4. Process ids are reused, so the check must hold the process open while it looks (`pidfd`). |
| 4 | **The daemon adopts orphans.** Linux lets a process declare itself the adopter of its orphaned descendants (`PR_SET_CHILD_SUBREAPER`). With it, a double fork or `setsid` no longer sheds descent: the orphan's parent becomes the daemon. | Closes the plain way out of option 3 with one call. | Not a way out it closes: asking something else to start a process (`systemd-run --user`, a D-Bus service, `at`, a terminal emulator). That takes intent. The daemon must also reap what it adopts. |
| 5 | **A cgroup or systemd scope for each command.** Membership is kept across forks and can be read from `/proc`. | Survives anything option 4 survives. systemd already puts a terminal's children in a scope of their own on this machine. | A user's processes can move themselves between cgroups the user owns, as far as I know; to be measured. Needs systemd or direct cgroup writes, and neither is in the Flatpak's sandbox. More to build than 4 for about the same strength. |
| 6 | **In the Flatpak, the sandbox as the mark.** The daemon runs inside the app's sandbox; an uncontained host command runs outside it. If the kernel reports such a peer differently (no process id across the namespace), the daemon can tell. | A mark a host command can't forge from outside. | Unmeasured. And it would also catch a native `tureen` on a terminal attached to the Flatpak's daemon, which is a person. |
| 7 | **Require a person,** for approvals and policy changes: answered only in a window, which on Wayland a command can't type into or click. | The only option that is about the person and not the process. | It is undone by any other door into the window. See the finding below. No answer over SSH or under X11, where another program can send keys. And a command on a terminal that asks "y/n" is a person too. |

**A finding on the way: the session bus is a second approval channel.** The desktop plan has a notification with an **Approve** button, delivered as an application action ([Notifications](../gnome-desktop-integration.md#1-notifications)). An application action can be invoked by any program on the session bus, and D9 found an uncontained command reaches the bus. So a model's command could approve a paid call with one `gdbus` line, never touching the socket. The plan already keeps `write` and `execute` out of that button; `paid` is in it. Whatever is chosen for the socket, an action that approves must not be invocable with nothing but a run's id.

**The decision.** Options 3 and 4 together, with the two honest statements around them (decided on 2026-11-27; point 2 confirmed natively and reworded by D14, below):

1. **Containment is the boundary.** Nothing below is called protection.
2. **The daemon adopts orphans, and marks a client by descent.** A connection from a process that descends from a tool call is agent-started, whatever it says in `initialize`.
3. **An agent-started client may not** answer an approval, write a setting, a rule or the allowed models, or change a session's settings.
4. **Nor may it start a run.** A marked client is read-only: it may list and read, and nothing else. A model that wants another model's answer has the tools for it, under the run's own limits and allowed models, and shelling out to `tureen` is a way round both. The other answer considered was yes, as a child of the run it came from, inheriting that run's limits; not chosen.
5. **No action on the bus approves.** A notification's button opens the window on the card. This changes the desktop plan for `paid` calls.
6. **The approval card says where a command will run,** as already planned, so that "with your full rights" is read before it is approved.

Options 5 and 6 are held back until something is measured. Option 7 as a rule is not chosen: it would take approvals away from the terminal.

**What this does not do,** to be said wherever it is described: it does not stop an uncontained command that writes the database, that asks another service to start a process, or that changes Tureen's own files. A user who lets a model run commands uncontained has given it the user's rights, and Tureen says so.

##### What D14 found

Run on 2026-11-27 by a subagent, on this one machine; I checked its main claims against its raw output. Full results: [D14](../experiments/d14/results.md).

| Question | Found |
| --- | --- |
| Does a double fork with `setsid` come back to a daemon that adopts orphans? | **Yes, natively.** The orphan's parent became the server, from a double fork and from `setsid nohup … &` in a shell. Without adoption the same orphans went to `systemd --user` and descent was lost. |
| Can the daemon tell which tool call it was? | **No.** An adopted orphan's parent is the server; the chain no longer passes the tool call's process. |
| The ways round | A process started by `systemd-run --user`, or through the Flatpak's session helper over D-Bus, did not descend from the server. As expected. |
| A peer seen from inside the Flatpak | **Process id 0, and nothing in `/proc`,** for a process on the host, for a second instance of the app, and for a host command the server itself started with `flatpak-spawn --host`. The three cannot be told apart. The server's own children inside its sandbox are seen normally. |
| Can a process leave a cgroup scope? | Yes, into a sibling scope, with one write. A cgroup mark is no stronger than descent. |
| Can a same-user process read the daemon? | Its environment, yes, descendant or not. Its memory, no (`ptrace_scope` 1). A server that made itself not dumpable closed the environment too. |
| `SO_PEERPIDFD` from Python | Works by its number, 77. Python 3.14 has no name for it. |

What that changes:

1. **The mark is "descends from the daemon", not "descends from a tool call".** The rule the daemon must keep is that it starts nothing as a child that should be a full client. It never starts a frontend. What it does start are tool calls and outside MCP servers over stdio, and both should be read-only if they connect. So the wider wording is also the better rule.
2. **A refusal can't name the run it came from.** The error says the connection comes from something the daemon started, no more.
3. **In the Flatpak the mark reaches nothing that matters.** Commands there are never run in the app's own sandbox. A host command, the one uncontained case in the Flatpak, shows as process 0, exactly as a window in a second instance does. This answers P7: descent can't reach it, and neither can "the sandbox as the mark" (option 6), since a window is also outside the daemon's instance. Decided in consequence: the Flatpak always contains host commands ([Questions](#questions)).
4. **Nothing secret goes in the daemon's environment,** since any process of the user can read it. **Decided on 2026-11-27: the daemon marks itself not dumpable,** with a switch that leaves the mark off for development. Making the daemon not dumpable closes that; what else it costs (no core dumps, at least) was not looked at. Proposed, not discussed.
5. **Option 5 is closed:** a cgroup adds nothing as a mark. (A scope is still used, where there is one, to stop an uncontained command: C36, decided on 2026-11-27. The adopter above is the other half of that.)

Not measured: Tureen itself as the daemon; a daemon started on demand by a frontend; other machines.

##### Questions

Gone through on 2026-11-27.

| | Question | Decided |
| --- | --- | --- |
| P1 | The premise: for an uncontained command the aim is to stop the obvious and the accidental, and to say that plainly; the boundary is containment. | **Yes.** |
| P2 | How a connection is marked. | **By descent, with the daemon adopting its orphans.** No secret, no cgroup. Confirmed natively by D14, and reworded: descent from the daemon, since adoption hides which tool call it was. |
| P3, P4 | What a marked client may do. | **Read only.** It may not answer an approval, write a setting, a rule, the allowed models or a session's settings, or start a run. |
| P5 | The notification's Approve button, and actions on the session bus. | **Nothing on the bus approves.** The button opens the window on the card, for every risk class. |
| P6 | When to measure. | **Now:** D14, written and run by a subagent. |
| P7 | The Flatpak with host access and no sandbox, where the command is started by a host service and descent may not reach it. | **Measured: descent does not reach it.** A host command started from the Flatpak looks exactly like a window. **Decided on 2026-11-27: from the Flatpak, host commands are always contained** in the host's bubblewrap; an uncontained host command is not offered there at all. So C38 does not arise in the Flatpak. Where the host's bubblewrap can't start, the Flatpak offers no `shell`, and it offers no "run outside" for one command; a native install keeps "ask by rule". |

## Evidence

| Have | From |
| --- | --- |
| Three projects with a desktop app and a command line on one engine all ended with one protocol and embedded or daemon hosting. | [What other projects did](../architecture.md#what-other-projects-did) |
| A sandboxed command reaches every socket in the runtime folder unless `/run` is hidden. | [D2 results](../experiments/d2/results.md) |
| Tureen's `AppContext` already builds without GTK. | The source; [Runtime](../architecture.md#runtime) |
| Instances of the Flatpak share a folder for a socket, a lock file there detects a stale one, and a server started on demand outlives the client that started it. | [D10 results](../experiments/d10/results.md) |
| Importing the runtime (`tureen.app_context`) without Gtk takes 0.3 s natively and 0.5 s in the Flatpak on a Raspberry Pi 5. Nothing of MCP's adds to that: its code is Tureen's own, and `mcp-types` is not imported by the app (A6, decided on 2026-11-27). `flatpak run` alone costs about 145 ms. Opening the database and providers was not measured. | [D4 results](../experiments/d4/results.md) |

| Missing | Id |
| --- | --- |
| Start-up time of a client attaching to a running daemon, and of one that has to start it first. One target is known: `tureen mcp` with a daemon to start should answer its first message within 3 s, or Claude Code stops using the newer MCP form with it for 7 days ([E11](../experiments/e11/results.md)). | D5 |
| Whether the keyring can be read with no desktop session, by the daemon. | D6 |
| What a session-less shell has: a runtime folder, a user systemd instance. | PM5; D11 |
| How long opening the engine takes today with no GTK (the import was measured in D4). | Part of D5 |
| What `flatpak kill`, an update and logout do to a running daemon. | PM7; D12. **Measured on 2026-12-13** (step 9, WP-236): see PM7. |

## Still open

Nothing here reopens the decision. In rough order of how much rests on each:

Answered on 2026-11-27, and no longer open: C38 (marked by descent, read-only, measured in D14); the daemon marks itself not dumpable; a run that needs approval with nobody attached sends a notification that opens the window, and waits five minutes (C40); the new version always takes over (C41); about 30 seconds' grace and the journal or a file (C42); the window never reads the database (C44); no scheduler (B5).

1. Where the lock lives when there is no runtime folder (PM5, C39): a second lock in the data folder. [D11](../experiments/d11/results.md) supports it (2026-11-27): a cron job with nobody logged in has no runtime folder, by the PAM files read. It adds a rule, my reading: when `$XDG_RUNTIME_DIR` is unset a command uses `/run/user/<uid>` if it exists, is the user's own and is mode 700, or it would become a second engine beside a running daemon. Not measured: real SSH, real cron, lingering; the steps for you to run are in the results.
2. The systemd units' details.
3. The measurements: D5, D6, D11, D12. **Noted on 2026-12-11:** D5 is measured (WP-58); D12 is [WP-236](../development/step-9.md#wp-236-the-flatpak-on-a-real-desktop-with-d12) of step 9.

## Next steps

1. Go through the lines marked **proposed** and accept or correct them.
2. Run D5, D6 and D11. All three are scripts; none needs anything built.
3. The protocol's shape is decided on [its own page](engine-interface-and-protocol.md): existing protocols, composed. Its [specification](../engine-protocol.md) has a first draft.
4. Run D12 once a daemon exists to try it on.

## Related

- [Engine interface and protocol](engine-interface-and-protocol.md): what the processes say to each other.
- [Containment and the Flatpak](containment-and-flatpak.md): PM8.
- [Settings storage](settings-storage.md): the daemon is the one owner of settings.
- [Re-architecture scope](re-architecture-scope.md): step 1 of the route is the re-architecture.

### As built (WP-56, 2026-11-30): the window as a client

- Quitting with runs at work asks "Quit While Runs Are Working?": Cancel, Stop and Quit, Quit (the default, which leaves them to the daemon). With only runs waiting for an answer it says they wait. Stop and Quit stops this window's runs alone, within 15 s.
- A lost connection is said in a banner; the window attaches again (a few tries, then Retry), tabs follow their runs again by sequence, and a draft written meanwhile holds the quit until stored, or until the user chooses Quit Anyway, which says what is lost.
- The daemon says what it does while it opens (`start-status.json`) and why it could not (`start-failure.json`), beside the data lock.
- A daemon that holds writes it could not make does not count itself idle: it retries each minute and, with no client for ten minutes, exits and logs what was lost.
- Not built: the notice for runs finished alone; the five minutes for an answer. (The take-over was built in WP-57, below.)

### As built (WP-57, 2026-11-30): a later version takes over

**Decided on 2026-12-01, for step 3:** a command of a later version may take over too, but only an idle daemon: no other client, no run working or waiting. Otherwise it stops and says so. Built in [WP-81](../development/step-3.md#wp-81-an-older-daemon).

- A window that finds an earlier daemon calls `daemon/exit {version, reason: "update"}` (Window class). The daemon grants it only to a version later than its own, by numbers (`attach.compare_versions`); the same numbers with different labels order nothing and are refused with a message.
- The daemon then takes no client, tells every connection `notifications/daemon/exiting {reason, version}`, closes its working and submitted runs as the restart rule does (`RUN_ERROR`, code `interrupted`, the task failed) with the message "Interrupted by the update to Tureen X", leaves runs waiting for an answer as they wait, lets its writes be made, lets go of its locks and exits with code 7, all within its 30 s for a stop. It writes the record itself, so the new daemon's sweep finds nothing.
- The window waits up to 40 s for the connection to close, then attaches as usual (a new daemon starts) and says "Runs interrupted by the update: N". A daemon that stays is said and left: nothing is signalled.
- A window of the earlier version still open says "Tureen was updated… Close Tureen and start it again" and does not attach again.
- A daemon later than the window is never taken over: the same message.

**As built on 2026-12-27 (step 19, WP-383): another build of the same version takes over.**

- **The stamp** is a hash of what the build installs under `tureen` (the Python sources, the engine's schema, the built-in skills): each file's installed path and bytes, 32 characters of hex, made at build time from the lists of `src/meson.build` (`tools/build_stamp.py`) and installed beside the sources as `build-stamp`. No time and no folder's name are in it, and a file an earlier install left behind changes nothing. The launcher reads it before its first import of `tureen` (`attach.BUILD`); a checkout and a test have none. It does not cover the launcher, the resources of the window or the translations.
- **Stamps have no order.** The daemon grants `daemon/exit` at its own version where the call's `build` and its own stamp are both there and differ; the build started last wins. With the same stamp, or with none on a side, it refuses as before and nothing is asked.
- **A window that starts** takes such a daemon over by the path above; the working runs read "Interrupted by another build of Tureen X". **A window that attaches again** never asks: it shows "Another build of Tureen X was installed while this window was open…" and attaches to nothing, as it does when its daemon said, as it went, that a client of the window's own version took it over.
- **A command** asks, and is granted an idle daemon alone. Refused, it goes on with the daemon that is there and says so in one line on standard error. Only the asker itself is passed over as the daemon looks for what is in use: another command of the asker's build may be working with it.
- **The daemon cannot know a client's stamp before `daemon/exit`:** `initialize` takes no field it does not know. A window of another build is counted for the moment it is attached.

