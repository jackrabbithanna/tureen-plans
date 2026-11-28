# Decision: containment and the Flatpak

Opened on 2026-11-27. **Open.** Listed as A7 and A8 in [Open questions](../open-questions-before-development.md), with C31 to C37, D2, D3, D8, D9 and D10. The overview has a short [Flatpak](../architecture.md#flatpak) section; the argument is in the OS agent plan, under [Containment and approval](../os-agent-computer-tools-use.md#containment-and-approval) and [Flatpak options](../os-agent-computer-tools-use.md#flatpak-options). This page holds the two decisions together and works through what is left. The other pages are listed in [Decisions](README.md).

**One project.** The agent is where these matter most, but they also decide whether the MCP client can start stdio servers, what the command is called, and how safe the daemon is. (The daemon is decided; see [Process model](process-model.md).)

## The question

Two questions that are settled together.

- **A7.** Do the agent's commands run inside a sandbox, asking only to leave it, or with the user's full rights, asking by rule?
- **A8.** What can the published Flatpak do, given that it has network, display and GPU access and nothing else?

The baseline is a native install. The Flatpak's limits are options to choose among, not limits on the design.

## What rests on it

| Plan | What changes |
| --- | --- |
| [OS agent](../os-agent-computer-tools-use.md) | The approval settings, the number of prompts, what `shell` can reach in each build. |
| [MCP client](../mcp-client.md#flatpak) | Whether stdio servers started with `npx`, `uvx` or `docker` work in the Flatpak. |
| [Command line](../tureen-cli.md#flatpak) | The command's name in the Flatpak. |
| [Process model](process-model.md#pm8-the-approval-channel) | Whether the daemon's socket, which is the approval channel, is out of the agent's reach. Contained: yes. Uncontained: no, and D10 adds that the Flatpak's socket is visible on the host. |
| [Settings storage](settings-storage.md#ss7-settings-the-agent-must-not-change) | Whether the agent's commands can change the policy. |
| The store listing | What the Flatpak says it can do, and what Flathub accepts. |

## Where it stands

**A7.** Provisional: contain where a sandbox is available, with rules governing what happens at its edge and everything where it isn't. D2 measured it on one machine (Ubuntu 26.04.1, aarch64): bubblewrap starts with no step by the user, from the distribution's `/usr/bin/bwrap` only, and the profile is a boundary once `/run` and the home folder are hidden, except for hard links that already exist. The leaning holds for a native install on that system. D8 added two things that apply natively too: binding each hard-linked file read-only closes the hard-link gap, and Tureen's own data folder must be hidden whenever the home folder is left visible. D9 then asked whether Landlock could stand in where bubblewrap can't start. On this kernel it can't: a Landlocked command still reaches the session bus and leaves through `systemd-run --user`. So the fallback stays "ask by rule", with Landlock at most as a seat belt beneath it (C37).

**A8.** Six options. Provisional: **option 1** (portals, and host access the user turns on with `flatpak override`) for the published Flatpak, and **option 4** (commands in a sandbox) as a setting in every build. D2 confirmed bubblewrap can't start inside the Flatpak. D3 then measured `flatpak-spawn --sandbox` on the same machine, with the installed Flatpak (Flatpak 1.16.6, GNOME 51 runtime). Its answer has two halves:

- **As a boundary, yes.** With `--no-network` and a clean environment the inner sandbox held on every check where D2's recommended bubblewrap profile held, and needed no extra arguments to keep commands off the buses, the display and the home folder. Tureen's own database, keyring file and settings are not visible inside it. The one gap is D2's: a hard link that already exists.
- **As a way to the user's folders, no.** A folder picked in the file chooser can't be passed in. The portal drops it without an error. Only folders the app has through a real mount can go in: those under its own data folder, or those granted with `--filesystem=`, which for a user means a `flatpak override` in a terminal.

It also has the runtime's tools only (no git, no compiler, no pip), costs about 163 ms a command, and is hard to stop. So the leaning for A8 holds and gains a middle step: **containment in the Flatpak needs a folder grant, not host access.** Whether to offer that step, and a workspace inside Tureen's own data folder for those who grant nothing, is CF7 below.

D8 then measured the host-access branch on the same machine: the host's bubblewrap, started through `flatpak-spawn --host` once the user has granted host access. Its answer is also in two halves:

- **For the commands, as good as native.** D2's profile gave the same result on every check, with the host's tools, at 19 ms a command, and it stops cleanly. It reaches folders picked in the file chooser, through their real paths from the Documents portal, which D3's route can't.
- **For Tureen, no limit at all.** The grant gives Tureen the whole host. Containment is then a rule Tureen keeps in its own code, not one the system imposes on it.

So option 1 is no longer "ask by rule" with host access: it is contained, as natively. The choice between D3's folder grant and D8's host access becomes a choice of whom the user trusts, set out in CF8.

D9 closed the last idea for a user who grants nothing. Landlock in the app's own sandbox can restrict a command to a file-chooser folder, but not contain it: the command still reaches the app's session bus, asks the Flatpak portal for a new process, and that process has no Landlock and wrote outside the folder. **Without host access, containment and file-chooser folders don't meet**, on this kernel. A right for Unix sockets by path (Landlock ABI 9, reported for Linux 7.1) would reopen the question.

## The decision in parts

A first analysis, not yet discussed. See [what is new and what is not](README.md#what-a-page-holds).

### CF1. Every build and mode in one table

The plans describe each case in its own place. Side by side, with what is known:

| Build and mode | What `shell` reaches | A boundary | The approval channel | Known from |
| --- | --- | --- | --- | --- |
| Native, bubblewrap | The working folders, writable; the system, read-only; no network; no home folder | Yes; existing hard links need each file bound read-only (D8) | Out of reach, with `/run` hidden | D2, one machine; D8 for the hard links |
| Native, no sandbox ("ask by rule") | Everything the user can | No | In reach | By definition |
| Native, bubblewrap can't start | Falls back to "ask by rule", and says so | No | In reach | The plan; D2 exercised three of the five causes |
| Native, Landlock only | Files limited to the working folder; no TCP; no signals to Tureen; Tureen's data and `~/.ssh` unreadable. **But every socket in the session**, the bus included, and through it `systemd-run --user` | No: it ran a command outside | In reach | D9, ABI 8 |
| Flatpak, commands in the app's own sandbox | The runtime's commands; folders from the file chooser at document-portal paths; **Tureen's database, keyring file and settings; the portals, through which it can start more copies of the app's sandbox** | No: nothing stands between the command and Tureen | In reach | D3, part 1 |
| Flatpak, inner sandbox, nothing granted | The runtime's commands; a folder inside Tureen's own data folder, writable; no network, no buses, no home folder, none of Tureen's data | Yes, except existing hard links | Out of reach, with no extra argument | D3 |
| Flatpak, inner sandbox, a folder granted with `--filesystem=` | The same, with that folder writable at its real path and `.git` in it read-only | Yes, except existing hard links | Out of reach | D3; the grant was given per run, a lasting override is inferred to behave the same |
| Flatpak, inner sandbox, a file-chooser folder | Not possible: the folder isn't there, and the start-up check says so | — | — | D3 |
| Flatpak, Landlock in the app's own sandbox, a file-chooser folder | That folder for files, no TCP, none of Tureen's data. **But the app's bus and portals**: `flatpak-spawn` started a process outside the domain, which wrote outside the folder | No: restricted, not contained | In reach | D9, ABI 8 |
| Flatpak, host access the user turned on, no sandbox | Everything the user can, through `flatpak-spawn --host`. Can't be stopped completely by any way tried | No | In reach | D8 |
| Flatpak, host access, then bubblewrap on the host | As the first row, with the host's tools, in a granted folder, a file-chooser folder (at its real path) or one the app was never given | **As the first row, for the commands.** Tureen itself is not confined | Out of reach, with `/run` hidden; `org.freedesktop.Flatpak` too | D8, one machine |
| Snap | Unknown | Unknown | Unknown | No snap exists |

Three things stand out.

- **Commands must never run in the app's own sandbox.** The plans described "sandbox only" (option 3) as the safest case. D3 found the opposite for Tureen itself: a command there can read and change Tureen's database and keyring file, and can ask the Flatpak portal for more processes. In the Flatpak, a command runs in the inner sandbox, or on the host with the user's leave, or not at all.
- **Bubblewrap on the host, started from the Flatpak**, gives the Flatpak the same containment and the same tools as a native install, at the price of the user granting host access first (D8). It is the only row in which commands are contained in a folder picked in the file chooser. Its weakness is not in the sandbox but in the grant: Tureen, not Flatpak, is what puts every command inside it.
- **"A boundary: no" appears in rows that users will meet**, so what the approval card says in those rows matters as much as the sandbox does in the others.

### CF2. What is left of A7

The principle is supported. The details that remain are each small and each visible to the user:

| Matter | Question | Id |
| --- | --- | --- |
| Git | All of `.git` read-only, so every commit asks to run outside, or only its hooks and configuration? | C31 |
| The home folder | Hidden by default. Who works out which folders a project's tools need bound back: the user, per working folder, or Tureen from `PATH`? | C32 |
| Hard links | Bind each file with more than one link read-only before a run, or warn? D8 tried the bind: it holds, and the file can't then be edited, deleted or replaced by a command. A pnpm project may have tens of thousands; the cost there is not measured. | C33 |
| The network | The profile was measured with the network off. With it on, hiding `/run` probably hides the file `/etc/resolv.conf` points to on Ubuntu (D9 confirmed the link goes into `/run/systemd/resolve`). Not measured. Landlock inside bubblewrap could then allow chosen TCP ports and deny the rest, which bubblewrap can't; UDP would stay open. D9 checked by hand that Landlock works inside bwrap (not the other way round). | No id yet |
| Other systems | Which distributions and which architecture are checked before containment is relied on? D2 is one Raspberry Pi. | In the OS agent's open questions |
| Where bubblewrap can't start | "Ask by rule" stays the fallback: D9 found Landlock on this kernel lets a command reach the session bus and leave through `systemd-run --user`. Should Landlock run beneath "ask by rule" as a seat belt (4 ms; files kept to the folder, no TCP, `~/.ssh` and Tureen's data unreadable), described as limiting, never as containing, and asking just as much? | C37 |
| The environment | D3 found a command inherits everything the app was started with, tokens included, and D2's profile passes the environment through too. D8: a host command gets the session helper's environment, not the app's. The plan says "the user's, less anything Tureen holds as a secret". Should a command instead start from a short fixed list (`PATH`, `HOME`, `LANG`) plus what the user adds? | C35 |
| Stopping | D2: kill bwrap and the PID namespace ends. D3: the command is not Tureen's child, and only killing the inner sandbox's first process ended everything. D8: through `HostCommand` with the watch-bus flag, any signal to the outer bwrap ends everything, and the time limit sits outside the sandbox. Three runners behind one interface. D3's kill-everything step inside the sandbox is safe only in a PID namespace: run once outside one, by mistake, it ended the desktop session. | In the OS agent plan |
| Uncontained commands | D8: nothing tried stops an uncontained host command and everything it started, and a leftover can hold the output pipe open. "Ask by rule" needs a cgroup per command (`systemd-run --user --scope`), natively and with host access. D9 tried both answers on the host and in the app's sandbox: a scope stopped with `systemctl --user kill` left nothing; so did making Tureen's runner a child subreaper and killing each orphan in turn. The scope is airtight but needs the session bus; the subreaper works anywhere but a fast-forking command could outrun it. Neither covers Tureen's own exit. | C36 |
| Tureen's data folder | Hidden only because the home folder is. With "hide the home folder" off, D8 found the database and keyring file readable by commands. Hide the data folder always, as its own mount. | No id; a fix |

### CF3. Tureen's own file tools

A question the plans touch but don't answer. `shell` runs a program, which can be started inside bubblewrap. `read`, `write`, `edit`, `grep`, `find` and `ls` are Tureen's own code. Where do they run?

| Way | For | Against |
| --- | --- | --- |
| In Tureen's process, with path checks | Simple and fast. Undo and diffs are easy. | The path check is the only guard. A hard link or a symbolic link swapped between check and use points outside the folder. |
| Through a small helper started inside the sandbox | The kernel enforces the same boundary as for `shell`. This is what Codex's "edits still run inside the sandbox" means. | A process per call, about 9 ms each on the machine measured. A helper to write and install. |

With the first, the working folder is a rule for file tools and a boundary only for commands. Is that acceptable, given that file tools ask before writing outside the folders anyway?

D3 adds two facts. In the Flatpak a helper per call would cost about 170 ms, not 9, which rules it out for `read` and `grep`. And in the Flatpak the two kinds of tool can see different folders: Tureen's own file tools can read and edit a folder picked in the file chooser, and a contained command can't see it at all. A run could then edit files it can't run anything on. That has to be either prevented (one kind of folder per run) or said plainly on the card.

D8 resolves this for the host-access branch, at the cost of translation. A file-chooser folder is the same folder at two paths: the portal path for Tureen's file tools, the real path for commands. Tureen must map between them in tool arguments and in output, so that the model sees one. D9 adds a warning about portal folders themselves: creating a SQLite database and making a virtual environment both failed in a file-chooser folder accessed from inside the app, with no sandbox at all. Commands that work at the real path may not work at the portal path. A folder the app was never given is visible to commands only; Tureen's file tools would have to go through host commands too.

### CF4. Outside MCP servers

A stdio MCP server is someone else's program, started by Tureen, running as the user. The [MCP client plan](../mcp-client.md#trust) limits its environment and treats its output as untrusted, but does not contain it. Should containment be offered for stdio servers as well as for `shell`, with the same sandbox? Many servers need the network and a package cache under the home folder, which is exactly what the agent's profile hides, so it would be a different profile. Not in any plan yet.

D3 settles the Flatpak half of this: the inner sandbox has no `npx`, `uvx` or `docker`, so it can't run the usual stdio servers, contained or not. In the Flatpak a stdio server still needs host access. Only a server written in Python's standard library, or shipped with Tureen, could run contained there.

With host access, D8's route could run a stdio server in the host's bubblewrap. It would need a profile of its own (the network on, and the folders its package manager uses), which has not been written or measured.

### CF5. The Flatpak, as a tree

The six options are not all alternatives; several combine. D3 gave the tree a third branch that wasn't expected: the inner sandbox is a boundary, but only for folders the app holds through a mount.

```
 Is the inner sandbox (flatpak-spawn --sandbox) usable?            ← D3: as a boundary yes; for file-chooser folders no
 Is the host's bubblewrap usable with host access?                 ← D8: yes, as native, file-chooser folders included
 │
 ├─ Nothing granted (the Flatpak as published)
 │    └─ Tureen's file tools work on folders picked in the file chooser.
 │       Contained commands work only in a workspace inside Tureen's own data folder,
 │       with the runtime's tools: shell, Python's standard library, no git, no compiler.
 │
 ├─ A folder granted (flatpak override --filesystem=FOLDER)
 │    └─ Contained commands in that folder, at its real path, with the same few tools.
 │       Narrower than host access: the app gains that folder and nothing else.
 │
 └─ Host access granted (flatpak override --talk-name=org.freedesktop.Flatpak)
      └─ Contained in the host's bubblewrap with D2's profile and the host's tools,
         in any folder, file-chooser folders included (D8).
         "Ask by rule" only where the start-up check fails, or for an approved "run outside".
         Tureen itself has the whole host: it is trusted to keep the wrapper on.

 Or say so by packaging (option 5): git, compilers and the user's own toolchains,
 under containment, are a feature of a native install.
```

On every branch the published manifest stays as it is, which is the provisional answer. What D3 changes is what the Flatpak offers before the user has run `flatpak override`, that there are now two overrides to explain and not one, and so what the first-run explanation says. What D8 changes is what the second override is worth: contained commands with the host's tools, not uncontained ones.

Still to settle whichever branch it is:

- **The override step.** A terminal command before the main feature works. Alpaca shows it in a box to copy. Is that acceptable for Tureen's users, and where is it shown?
- **Paths.** Folders granted through the file chooser appear under `/run/user/…/doc/…`. The plan says this confuses models and users. Does Tureen translate them for display and in what the model sees? A folder granted with `--filesystem=` appears at its real path, in the app and in the inner sandbox, which is one more reason to prefer the grant for agent work. With host access, the real path of a file-chooser folder can be learned (`GetHostPaths`, or the `user.document-portal.host-path` attribute), so Tureen can show and use the real path throughout (D8).
- **Flathub.** The plan says a manifest that grants host access must be justified to Flathub. Option 1 avoids that. What Flathub's policy says about an app that documents the override was not looked up.
- **Option 6, SSH,** is independent of all this and useful outside the Flatpak. Is it wanted on its own merits?

### CF6. What the user is told

"No silent weakening" is already a rule: if the sandbox doesn't work, the user is told and the mode is "ask by rule". The table in CF1 suggests a stronger form: every approval card for a command says where the command will run, in the words of that table's first column, and Preferences shows which row the installation is in and why. Newelle labels its sandbox setting "virtual machine", which the plans already note as what not to do.

### CF7. What the Flatpak offers for commands

New with D3. The inner sandbox works, with limits that are each a choice about what to offer.

| Matter | Question |
| --- | --- |
| A workspace | With nothing granted, contained commands can work only inside Tureen's data folder. Does Tureen offer a workspace there (`~/.var/app/<id>/…`), into which a user copies or the agent writes files? It is safe and needs no terminal, and it is a folder no user would look in. |
| The folder grant | Is `flatpak override --user --filesystem=FOLDER` shown as the recommended step for agent work, ahead of host access? It is still a terminal command. Tureen can detect which folders it has been granted and offer only those as working folders for commands. |
| Tools | No git in the runtime. Ship git in the Flatpak (it is small, and visible to the inner sandbox under `/app`)? Compilers are not sensible to ship. Running with the Sdk gives them, but that is not something a published app can ask of its users. |
| The network | Without `--no-network` the inner sandbox shares the host's network, loopback included: a local model server or a development server is in reach. So "network on" in the Flatpak is all or nothing, where bubblewrap's is too, but here it also reaches the model host Tureen itself uses. |
| Calling the portal | Stopping reliably needs the process id the portal reports, which means calling `org.freedesktop.portal.Flatpak` through Gio and not through the `flatpak-spawn` program. Documented, not measured. |
| Versions | `--clear-env` fails on Flatpak 1.16.6, and the options used need portal version 3 or later. What is the oldest Flatpak the inner sandbox is offered on, and is it checked at start-up? |
| File-chooser folders | Without host access, containment and file-chooser folders don't meet. With it they do (D8). Landlock in the app's own sandbox restricts but does not contain (D9): the command reaches the bus and gets an unconfined process from the portal. So for a user who grants nothing, the limit is accepted and said plainly, until a kernel with Landlock ABI 9 is common enough to measure again. |

### CF8. Whom the user trusts

New with D8. In the Flatpak there are now two ways to contain commands, each behind one `flatpak override`, and they differ in who is confined.

| | Folder grant: the inner sandbox (D3) | Host access: the host's bubblewrap (D8) |
| --- | --- | --- |
| What the user grants | One folder (`--filesystem=FOLDER`) | The whole host (`--talk-name=org.freedesktop.Flatpak`) |
| Who is confined | The commands, **and Tureen**: Tureen has that folder and nothing more | **Only the commands.** Tureen can run anything on the host |
| Who enforces it | Flatpak | Tureen, by always putting bwrap in front |
| If Tureen has a bug, or a model finds a way past the wrapper | The folder is the limit | No limit |
| File-chooser folders | No | Yes |
| Tools | The runtime's: no git, no compiler | The host's |
| Cost per command | 163 ms | 19 ms |
| Stopping | Needs care | Simple |

Questions:

- Which does Tureen recommend first? The folder grant is the safer trust and the poorer tool; host access is the reverse. One reading: the folder grant for people who want an assistant that works on files, host access for people who want a coding agent, said in those words.
- What does the first-run explanation say about host access? D8's results suggest saying plainly that the app is then, in effect, a native app packaged as a Flatpak.
- The guard in Tureen's code: one function calls `HostCommand`, always builds the bwrap argv, and the only bare command it passes is an approved "run outside". Is that a rule for code review, a test, or both?

## Evidence

| Have | From |
| --- | --- |
| Bubblewrap on Ubuntu 26.04.1, aarch64: starting, the boundary, the cost, refusals, stopping, the start-up check. | [D2 results](../experiments/d2/results.md) |
| Codex's sandbox and approval design, read. | [Containment and approval](../os-agent-computer-tools-use.md#containment-and-approval) |
| The host's bubblewrap started from the Flatpak with host access, on the same machine: the boundary beside D2's (the same), file-chooser folders through `GetHostPaths`, the hard-link remedy, stopping, the cost, the start-up check. | [D8 results](../experiments/d8/results.md) |
| The inner sandbox in the Flatpak, on the same machine: starting, folders, tools, the boundary beside D2's, stopping, the cost, the start-up check. | [D3 results](../experiments/d3/results.md) |
| Landlock on the host and in the app's own sandbox, on the same machine (ABI 8): rulesets, the boundary beside D2 and D3, what runs, refusals, stopping, the cost, the start-up check. | [D9 results](../experiments/d9/results.md) |
| Instances of the Flatpak share `$XDG_RUNTIME_DIR/app/<app id>/`, and the host sees it at the same path. A daemon started there by the first client outlives it. | [D10 results](../experiments/d10/results.md) |
| Newelle's and Alpaca's manifests: one grants host access, one asks the user to. | [Flatpak options](../os-agent-computer-tools-use.md#flatpak-options) |

| Missing | Id |
| --- | --- |
| The inner sandbox on a second Flatpak version and machine. The dropped file-chooser folder and the `--clear-env` failure may be particular to 1.16.6. | D3's limits |
| A lasting `--filesystem=` override, as against one given for a single run. | D3's limits |
| Stopping through the portal's own calls, from one D-Bus connection. | CF7 |
| Landlock with ABI 9 (pathname Unix sockets, Linux 7.1), and which kernels the target systems ship. | E10 |
| Bubblewrap on a second system: x86, a generic kernel, another distribution. | D2's limits |
| The profile with the network on. | CF2 |
| The hard-link remedy's cost on a real pnpm project (it works on one file: D8). | C33 |
| A cgroup per uncontained command, and whether it stops everything. | C36 |
| D8 on a second machine, and on systems with a Documents portal older than version 5 (no `GetHostPaths`). | D8's limits |
| Flathub's policy on documented overrides. | None yet |
| A snap of Tureen. | B13 |

## What would settle it

- **A7** is settled in principle once D2 is repeated on one more kind of machine. C31 to C33 are then design choices that can be made one at a time.
- **A8** no longer waits on a measurement. D3 is written up, and what is left is a choice you make about what the Flatpak promises, with CF5 as the map and CF7 as the list of what to offer. D8 has shown the host-access branch can be contained; that changes what the branch is worth, not whether the manifest changes. CF8 is the new part of the choice.

## Steps to a decision

1. ~~Write up D3.~~ Done, and CF1 and CF5 are filled in from it.
2. ~~Measure bubblewrap on the host through `flatpak-spawn --host` (D8).~~ Done; CF1, CF5 and CF8 are filled in from it.
3. Repeat D2's and D3's scripts on an x86 machine with Ubuntu's generic kernel, and on one other distribution if one matters.
4. Decide CF3 and CF4, CF7 and CF8.
5. Decide C31 to C37.
6. ~~Decide whether Landlock is worth measuring (D9).~~ Measured: it restricts but does not contain, on ABI 8. The file-chooser limit for a user who grants nothing is accepted unless ABI 9 changes it (E10). Decide C37.
7. Close A7, then A8, and revise the OS agent, MCP client and command line plans.

## Related

- [Process model](process-model.md): decided, a daemon; its socket is the approval channel.
- [Settings storage](settings-storage.md): policy settings and who can write them.
- [MCP: SDK or own code](mcp-sdk-or-own-code.md): stdio servers.
- [OS agent](../os-agent-computer-tools-use.md): the full argument for both decisions.
