# Decision: process model

Opened on 2026-11-27. **Open.** Listed as A1 in [Open questions](../open-questions-before-development.md). The summary, the four options and what other projects did are in [the overview](../architecture.md#process-model); this page is where the decision is worked through. The other pages are listed in [Decisions](README.md).

**One project.** This decision changes every plan. Revise it together with [Engine interface and protocol](engine-interface-and-protocol.md), which is the other half of the same design.

## The question

When more than one thing wants Tureen's engine at once (the window, a `tureen` command, `tureen mcp`, the search provider, a scheduled recipe), where does the engine run: in each process, in the window's process, or in a background process of its own?

## What rests on it

| Plan | What changes |
| --- | --- |
| [Command line](../tureen-cli.md#how-it-starts) | Own engine or thin client; whether a command works with no display; start-up time. |
| [MCP server](../mcp-server.md#stdio-tureen-mcp) | What `tureen mcp` is; where the HTTP listener lives when the window is closed. |
| [MCP client](../mcp-client.md#open-questions) | Whether one running stdio server is shared by the window and commands (C18). |
| [Conductor](../conductor.md#two-kinds-of-recipe) | Whether runs survive closing the window; whether recipes can be scheduled (B5). |
| [OS agent](../os-agent-computer-tools-use.md#containment-and-approval) | Where commands run, and whether they can reach the channel that approves them. |
| [GNOME](../gnome-desktop-integration.md#7-d-bus-interface) | The size of the D-Bus interface; the search provider's home; background running (B10). |

## Where it stands

Four options: **A** every process has its own engine; **B** everything goes through the running app; **C** a daemon owns the engine; **D** as A, with a small hand-off interface on the running app. The provisional answer is **C as the destination, reached through the engine interface**: define the interface, move every tab onto it in process, and only then choose where the engine is hosted. The reading of goose, Codex and OpenHands added three rules: the interface is designed as a protocol from the start, a client attaches to a daemon if one is running and embeds the engine if not, and the approval channel must be out of the agent's reach. **D** is the fallback.

## The decision in parts

A first analysis, not yet discussed. See [what is new and what is not](README.md#what-a-page-holds).

### PM1. What has to be decided before development, and what can wait

The provisional route already defers the choice between A and C: step 1 (the interface, in process) is the same under both. Read that way, the decision splits in two.

| Decide before development | Can wait until the interface exists |
| --- | --- |
| That the engine interface is a protocol, with an in-process form that is the same protocol without a socket. | Whether a daemon is built at all. |
| That B is not the design. It can't work without a graphical session, which the command line needs. | How a daemon is started, found and stopped. |
| The rules for several engines beside each other (PM3). They are needed under A, D, and C's embedded fallback, so under every option still standing. | Whether the window itself becomes a client of the daemon, or only commands do. |
| What the hand-off interface is (PM6), since D is the fallback and may be the first thing shipped. | |

If this split is right, A1 is less a choice among four options than a commitment to the left-hand column now and a dated question on the right.

### PM2. Is a daemon wanted at all

The overview's case for C is one writer, one view of which models are busy, runs that outlive the window, and a home for the HTTP MCP server, the search provider and scheduled recipes. Taking each need in turn, against what the other plans already propose:

| Need | Without a daemon | What a daemon adds |
| --- | --- | --- |
| A run carries on when the window closes | [GNOME item 5](../gnome-desktop-integration.md#5-background-running) already gives this: the application holds itself open while a run is active. | Nothing, while the session lasts. |
| Scheduled recipes (B5) | Only while the app is running, hidden or not. | Runs with the app never opened, and exactly one scheduler. |
| HTTP MCP server with the window closed | Only while the app is held open. | A listener that is there whenever the user is logged in. |
| The search provider | Reads the database directly, read-only, as [GNOME item 6](../gnome-desktop-integration.md#6-search-provider) proposes. | Nothing. |
| One writer to the database | Not available. Several writers, with the rules in PM3. | One writer, if every process attaches. Not if any embeds. |
| One view of busy models | Not available. See PM3. | The same condition. |
| A shared stdio MCP server (C18) | Each process starts its own. | One connection for all. |
| An engine with no GTK in its process | A command already has this. The window does not. | The window's crash or hang no longer stops runs. |

So the things only a daemon gives are: work when the app has never been started in this session, a single scheduler, shared MCP connections, and runs that survive the window process dying. The first two depend on B5 and B10. If the answer to both is no, the case for building the daemon is much weaker, though the case for a protocol-shaped interface is untouched.

Is that a fair reading, or does it undersell "one writer"?

### PM3. Rules for engines side by side

These are needed whenever two processes each hold an engine: the window and a command today's way, or a daemon and a command that could not reach it.

| Matter | Today, from the source | Needs deciding |
| --- | --- | --- |
| Two writers | `connections.py` sets WAL and no `busy_timeout`. Each process has one `OrderedWriter` thread. | The timeout, and a test with two processes writing. |
| Migrations | `database.py` runs `_run_migrations` whenever storage is opened, in whichever process opens it. A database newer than the code is refused with an error. | Which processes may migrate. The command line plan says a command never does, and stops with a message. Does the daemon? Does the window, when a daemon is running an older version? |
| Seeing another process's changes | Nothing. The window reads once and keeps what it read. | A D-Bus signal, watching `PRAGMA data_version`, or both. The first needs a session bus; the second works anywhere and must be polled. |
| Busy models | `ModelUseRegistry` in `services.py` is a lock and two collections in memory. | Whether to share it at all. The host queues requests anyway; what is lost is the app's own "wait for the model operation to finish". |
| The model list cache | Per process. | Probably nothing. |
| A second engine starting | Nothing stops it. | Whether a starting engine first looks for another (PM4). |

### PM4. Attach if present, embed if not: present how

"Attach to a daemon if one is running" needs a way to know. And it raises a case the overview does not cover: the window is running with an embedded engine, no daemon exists, and a command starts. Does the command

1. embed a second engine (the rules in PM3 apply), or
2. attach to the window's engine, which makes the window a server, and is option B arriving by another road?

Codex's terminal interface attaches to a daemon and otherwise embeds; whether its embedded copy ever serves others was not recorded in the reading. A simple rule would be: only a daemon is attached to, and anything else embeds. Then the daemon is the only server, and case 1 is the answer.

How a running engine is found:

| Way | For | Against |
| --- | --- | --- |
| A socket at a fixed path under `$XDG_RUNTIME_DIR` | Works with no session bus. The path is the discovery. Hidden from sandboxed commands by `--tmpfs /run` (D2). | A stale socket after a crash. No runtime folder in some session-less shells (PM5). |
| A D-Bus name on the session bus | Activation and single ownership for free. | No bus over SSH or from cron. |
| A systemd user unit with socket activation | Started on demand, restarted, logged. | Ties the design to systemd; not available inside the Flatpak. |

### PM5. With no session

The overview requires that commands work with no graphical session. What a session-less shell actually has is not known:

- Over SSH, is `$XDG_RUNTIME_DIR` set, and does a user's systemd instance run? Probably yes on Ubuntu, where a login session creates both; to check.
- From cron, probably neither, unless lingering is switched on for the user; to check.
- Whether the keyring can be read in either case is D6.

If the runtime folder is missing, a command embeds. That is acceptable, and it means the embedded path is the one scripts and CI will mostly use, so it can never be the less tested of the two.

### PM6. The hand-off interface

Under D, and as C's first step, the running app offers a few D-Bus methods. [GNOME item 7](../gnome-desktop-integration.md#7-d-bus-interface) lists them: `RequestApproval`, and a `SessionChanged` signal. Questions:

- Is the caller trusted? Any program on the session bus can call it. `RequestApproval` only shows a card, so the user still decides, but a card that appears from nowhere is a way to ask for an approval the user did not start.
- Does the answer return over D-Bus (the call waits, with a time limit), or does the app write the answer where the asking process reads it?
- When a daemon exists, is this interface removed, or kept as the way a process that could not attach still gets a card?

### PM7. The daemon's life

Only if PM2 says a daemon is wanted.

| Matter | Question |
| --- | --- |
| Starting | By the first client that wants it, by socket activation, or at login? At login is B10. |
| Stopping | After a time idle? Not while a run is waiting for approval? At logout, runs are interrupted; the [stored log](../architecture.md#runs-and-events) is what lets them be picked up. |
| Upgrades | The window and the daemon can be different versions. Each checks the other's protocol version on attaching. Which one gives way: the daemon restarts (interrupting runs), or the newer window refuses? |
| Environment | A daemon's clients get its environment, not their own (Codex documents this). A run started from a command must carry the working folder and the variables that matter. |
| The scheduler | In the daemon and nowhere else. goose starts one per desktop server and nothing was found that prevents duplicates. |
| A daemon in the Flatpak | Do two instances of the Flatpak share a runtime folder for a socket? Not looked at. |

### PM8. The approval channel

The approval channel must be out of reach of the commands the agent runs. D2 measured the contained case: with `/run` hidden, a socket under the runtime folder can't be reached from inside the sandbox. D3 measured the Flatpak's inner sandbox: no bus, no runtime folder and none of Tureen's data folder are visible in it, with no extra argument. A command run directly in the app's own sandbox reaches all three, so that is never done. D8 measured the Flatpak with host access: in the host's bubblewrap with D2's profile the bus, the runtime folder and `org.freedesktop.Flatpak` are out of reach, as natively. D9 measured Landlock on its own: it does **not** keep the bus out, so a socket in the runtime folder is in reach of a Landlocked command, which counts as uncontained here.

The uncontained case is harder to state than the plans do. In "ask by rule" mode, or a Flatpak with host access and no sandbox, a command runs as the user. The plans say the secret, passed by environment, is then the only guard, and that the command's environment has Tureen's secrets removed. But a command with the user's full rights can also read the database, where remembered approval rules will live ([Settings storage](settings-storage.md#ss7-settings-the-agent-must-not-change)), and may be able to read other processes' memory or environment. D8 adds that an uncontained host command can't be stopped completely, and that one short line run with the user's rights (`kill -KILL -1`) ended the whole desktop session during the experiment. So the question for the uncontained case is not "how is the secret hidden" but "what is the secret expected to stop". An honest answer may be: accidents and unsophisticated misuse, and nothing more, and the approval card should say so when no sandbox is in use.

This belongs to [Containment and the Flatpak](containment-and-flatpak.md) as much as here.

## Evidence

| Have | From |
| --- | --- |
| Three projects with a desktop app and a command line on one engine all ended with one protocol and embedded or daemon hosting. | [What other projects did](../architecture.md#what-other-projects-did) |
| A sandboxed command reaches every socket in the runtime folder unless `/run` is hidden. | [D2 results](../experiments/d2/results.md) |
| Tureen's `AppContext` already builds without GTK. | The source; [Runtime](../architecture.md#runtime) |

| Missing | Id |
| --- | --- |
| Start-up time of a command with the engine embedded, against attaching. | D5 |
| Whether the keyring can be read with no desktop session. | D6 |
| What a session-less shell has: a runtime folder, a user systemd instance. | PM5; no id yet |
| How long importing and opening the engine takes today with no GTK. | Part of D5 |
| Whether two processes writing `tureen.db` with a busy timeout behave under load. | No id yet |

## What would settle it

1. Your answers to B5 (scheduled recipes) and B10 (start at login and background running). They decide PM2.
2. D5. If an embedded command starts in well under a second, start-up time is no argument for a daemon.
3. Agreement on PM1: that what is decided now is the protocol-shaped interface, the side-by-side rules and the hand-off, and that the daemon is a dated question.

## Steps to a decision

1. Go through PM1 and PM2 together and correct them.
2. Answer B5 and B10.
3. Run D5 and D6. Both are scripts; neither needs anything built.
4. Write the side-by-side rules (PM3) as a short specification, with the two-process test it implies.
5. Settle the interface's shape on [its own page](engine-interface-and-protocol.md).
6. Put a date or a condition on the daemon: "after build-order step 4", or "when scheduled recipes are wanted".

## Related

- [Engine interface and protocol](engine-interface-and-protocol.md): what the processes say to each other.
- [Containment and the Flatpak](containment-and-flatpak.md): PM8.
- [Settings storage](settings-storage.md): how a change of settings crosses processes.
- [Re-architecture scope](re-architecture-scope.md): step 1 of the route is the re-architecture.
- Plans to revise in the same pass: every one; see the table above.
