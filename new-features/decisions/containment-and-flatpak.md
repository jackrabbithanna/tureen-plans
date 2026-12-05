# Decision: containment and the Flatpak

Opened on 2026-11-27. **Decided on 2026-11-27: commands are contained wherever a sandbox works, and the published Flatpak is unchanged.** Listed as A7 and A8 in [Open questions](../open-questions-before-development.md), with C31 to C37, D2, D3, D8, D9 and D10. The overview has a short [Flatpak](../architecture.md#flatpak) section; the argument is in the OS agent plan, under [Containment and approval](../os-agent-computer-tools-use.md#containment-and-approval) and [Flatpak options](../os-agent-computer-tools-use.md#flatpak-options). This page holds the two decisions together and works through what is left. The other pages are listed in [Decisions](README.md).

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

## The decision

Decided on 2026-11-27, in five rounds of questions. The analysis further down is kept as the record of how it was reached.

### A7: contain where a sandbox works

**Commands run in a sandbox wherever one works, and the user is asked only about a command that needs to leave it.** Where bubblewrap can't start, a native install falls back to "ask by rule" and says so. The Flatpak does not fall back: it offers no `shell` there ([C38](process-model.md#what-d14-found)).

### A8: the published Flatpak is unchanged

**The manifest stays as it is** (option 1): network, display and GPU. Whatever more a user wants, the user grants with `flatpak override`, and Tureen detects it and explains it. **Contained commands are offered in every build** (option 4). Options 2 (the manifest grants host access), 3 (sandbox only) and 5 (say so by packaging) are closed. Option 6, commands over SSH, is not now.

### Every build and mode, as decided

| Build and mode | Offered? | What `shell` has | Who is confined |
| --- | --- | --- | --- |
| Native, bubblewrap | **Yes, the default** | The working folders; the system read-only; the host's tools | The commands |
| Native, bubblewrap can't start | **Yes: "ask by rule", and said so** | Everything the user can | Nobody |
| Native, Landlock beneath "ask by rule" | **Later**, when Landlock can refuse sockets | | |
| Flatpak, nothing granted | **Yes: a workspace** in Tureen's data folder, in the inner sandbox | The runtime's tools: a shell and Python's standard library. No git, no compiler. | The commands and Tureen |
| Flatpak, a folder granted | **Yes**, in the inner sandbox | The same tools, in that folder at its real path | The commands and Tureen |
| Flatpak, host access granted | **Yes, always in the host's bubblewrap** | As native, in any folder, file-chooser folders included | The commands only. Tureen has the whole host. |
| Flatpak, a host command with no sandbox | **Never.** Not as a fallback and not as "run outside" for one command | | |
| Flatpak, a command in the app's own sandbox | **Never** (D3) | | |
| Flatpak, a stdio MCP server | **Not for now.** HTTP servers only | | |

```
 The Flatpak, as published
 │
 ├─ Nothing granted
 │    └─ File tools on folders picked in the file chooser.
 │       Contained commands in a workspace inside Tureen's data folder.
 │
 ├─ A folder granted (flatpak override --filesystem=FOLDER)
 │    └─ Contained commands in that folder. For an assistant that works on files.
 │
 └─ Host access granted (flatpak override --talk-name=org.freedesktop.Flatpak)
      └─ Contained commands in the host's bubblewrap, with the host's tools, in any folder.
         For a coding agent. The app is then, in effect, a native app packaged as a Flatpak.
         Where the host's bubblewrap can't start: no shell.
```

### The details

| | Question | Decided |
| --- | --- | --- |
| CF8 | Which override Tureen recommends. | **Both, by purpose.** A folder grant for an assistant that works on files; host access for a coding agent that builds and tests. With host access, the explanation says plainly that the app is in effect a native app packaged as a Flatpak. |
| C34 | A workspace when nothing is granted. | **Yes.** The tab shows its files and offers to export them, since it is a folder no user would look in. |
| C34 | Git shipped in the Flatpak. | **No.** The workspace and a granted folder have the runtime's tools only. Git needs host access. |
| C31 | Git inside the sandbox. | **Changed on 2026-11-28, [after D15](#decided-on-2026-11-28-after-d15): all of `.git` is read-only, and git writes go through Tureen's git tool outside.** As first decided: **Only its hooks and configuration are read-only;** the rest of `.git` is writable, so `add`, `commit`, `branch` and `stash` work contained and unasked. |
| C32 | Which folders under the hidden home folder a project's tools need. | **Tureen suggests, the user confirms once,** and the answer is kept with the folder. |
| C33 | Hard links out of the working folder. | **Changed on 2026-11-28, [after D15](#decided-on-2026-11-28-after-d15): folders merged upward to about 100 read-only binds.** As first decided: **Each such file is bound read-only,** and the agent is told. Above a limit Tureen warns instead. The cost on a large project is measured before this is relied on. |
| C35 | A command's environment. | **A short fixed list** (`PATH`, `HOME`, `LANG`, `TERM=dumb` and the few a tool needs), **plus what the user adds** for a working folder. |
| C36 | Stopping an uncontained command. | **The daemon adopts its orphans and ends each by its own id; a systemd scope as well where there is one.** The card still says such a command may not be fully stoppable. **Changed on 2026-12-05:** not built. The staged ending goes to the one PID the daemon started; what stays is reaped when it ends, and the card and the record say so ([step 7, decision 3](../development/step-7.md#decided-on-2026-12-05)). |
| C37 | Landlock beneath "ask by rule". | **Later,** when Landlock can refuse Unix sockets by path (ABI 9, Linux 7.1), to be measured again then ([E10](../open-questions-before-development.md)). Not built now. |
| CF3 | Where Tureen's own file tools run. | **In Tureen's process, with path checks.** The working folder is a rule for file tools and a boundary for commands. |
| CF4 | Containing stdio MCP servers. | **Not at first.** Taken up when the MCP client is built. |
| CF4 | Stdio MCP servers in the Flatpak. | **Not offered for now: the Flatpak has HTTP MCP servers only.** A stdio server could only be started on the host, and the Flatpak never runs a host program outside the host's bubblewrap. Stdio servers come to the Flatpak when a sandbox profile for them exists. A native install has both kinds. |
| | The network in the sandbox. | **Off by default; on for a working folder.** The switch is built only after the profile with the network on has been measured. |
| | Other systems. | **D2's, D3's and D8's scripts are run again on an x86 Ubuntu machine and on Fedora before the agent is released,** not before it is built. Elsewhere the start-up check decides. |
| CF6 | What the user is told. | **Every approval card for a command says where it will run,** in plain words. Preferences shows which mode this installation is in, and why. |
| | Portal paths. | **The real path everywhere.** Tureen maps between the portal's path and the real one in tool arguments and output. |
| CF8 | The guard in Tureen's code, with host access. | **One function** calls the host-command service and always builds the bubblewrap arguments. **A test** fails if anything else calls it or if it can pass a bare command. |
| CF7 | Older or untried Flatpak versions. | **The start-up check decides.** No stated minimum. |

Two of these went against the leaning offered: git is not shipped, and Landlock waits.

### What follows

My reading of the answers, not yet discussed:

- **Which paths are "hooks and configuration"** is proposed as `.git/hooks`, `.git/config`, `.git/info`, and the same inside each worktree and submodule. It needs checking against everything git can be made to run (a `config` can name a hooks folder, a filter, a pager, an editor). The profile D2 measured had all of `.git` read-only, so this narrower one is unmeasured.
- **Without git in the Flatpak,** the folder-grant route is for working on files with a shell and Python's standard library. The words describing it should not suggest more.
- **With Landlock left for later,** a native "ask by rule" command has the user's full rights and nothing beneath it. The card says so.
- **In the Flatpak without host access, a run can edit a folder it can't run commands in:** file tools reach a file-chooser folder, contained commands don't. Said on the card, as CF3 found.
- **A working folder needs three things kept with it:** the folders bound back, whether the network is on, and the names of environment variables the user added. The first is in the [storage schema](../storage-schema.md#agent_folders); the other two are added there as proposed columns.
- **The adopter that C36 uses is the one the daemon already has** for marking connections ([C38](process-model.md#c38-telling-a-frontend-from-a-command-the-agent-started)).

## Where it stood

Written before the decision.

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

The analysis the decision was made from, kept as the record. What each part came to is in [The details](#the-details). A first analysis, as it stood before discussion. See [what is new and what is not](README.md#what-a-page-holds).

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

2026-11-27: every row below is decided ([The details](#the-details)), except that the profile with the network on, and the hard-link remedy's cost, are still to be measured.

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

2026-11-27: decided, the first way. In Tureen's process, with path checks.

A question the plans touch but don't answer. `shell` runs a program, which can be started inside bubblewrap. `read`, `write`, `edit`, `grep`, `find` and `ls` are Tureen's own code. Where do they run?

| Way | For | Against |
| --- | --- | --- |
| In Tureen's process, with path checks | Simple and fast. Undo and diffs are easy. | The path check is the only guard. A hard link or a symbolic link swapped between check and use points outside the folder. |
| Through a small helper started inside the sandbox | The kernel enforces the same boundary as for `shell`. This is what Codex's "edits still run inside the sandbox" means. | A process per call, about 9 ms each on the machine measured. A helper to write and install. |

With the first, the working folder is a rule for file tools and a boundary only for commands. Is that acceptable, given that file tools ask before writing outside the folders anyway?

D3 adds two facts. In the Flatpak a helper per call would cost about 170 ms, not 9, which rules it out for `read` and `grep`. And in the Flatpak the two kinds of tool can see different folders: Tureen's own file tools can read and edit a folder picked in the file chooser, and a contained command can't see it at all. A run could then edit files it can't run anything on. That has to be either prevented (one kind of folder per run) or said plainly on the card.

D8 resolves this for the host-access branch, at the cost of translation. A file-chooser folder is the same folder at two paths: the portal path for Tureen's file tools, the real path for commands. Tureen must map between them in tool arguments and in output, so that the model sees one. D9 adds a warning about portal folders themselves: creating a SQLite database and making a virtual environment both failed in a file-chooser folder accessed from inside the app, with no sandbox at all. Commands that work at the real path may not work at the portal path. A folder the app was never given is visible to commands only; Tureen's file tools would have to go through host commands too.

### CF4. Outside MCP servers

2026-11-27: decided, not at first. Taken up with the MCP client. In the Flatpak, HTTP servers only for now.

A stdio MCP server is someone else's program, started by Tureen, running as the user. The [MCP client plan](../mcp-client.md#trust) limits its environment and treats its output as untrusted, but does not contain it. Should containment be offered for stdio servers as well as for `shell`, with the same sandbox? Many servers need the network and a package cache under the home folder, which is exactly what the agent's profile hides, so it would be a different profile. Not in any plan yet.

D3 settles the Flatpak half of this: the inner sandbox has no `npx`, `uvx` or `docker`, so it can't run the usual stdio servers, contained or not. In the Flatpak a stdio server still needs host access. Only a server written in Python's standard library, or shipped with Tureen, could run contained there.

With host access, D8's route could run a stdio server in the host's bubblewrap. It would need a profile of its own (the network on, and the folders its package manager uses), which has not been written or measured.

### CF5. The Flatpak, as a tree

Decided on 2026-11-27 ([C38, P7](process-model.md#what-d14-found)): **from the Flatpak, a host command always runs in the host's bubblewrap. An uncontained host command is not offered from the Flatpak at all.** D14 found the Flatpak's daemon sees a host command it started exactly as it sees a window (process id 0), so nothing could stop such a command acting as a full client. Two things follow: where the start-up check fails, the Flatpak offers no `shell` and does not fall back to "ask by rule"; and an approved "run outside" for one command is not offered from the Flatpak either. A native install keeps both. The tree below was drawn before this; its line "'Ask by rule' only where the start-up check fails, or for an approved 'run outside'" no longer holds for the Flatpak.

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

2026-11-27: decided, the stronger form. Every card says where a command runs, and Preferences shows the mode.

"No silent weakening" is already a rule: if the sandbox doesn't work, the user is told and the mode is "ask by rule". The table in CF1 suggests a stronger form: every approval card for a command says where the command will run, in the words of that table's first column, and Preferences shows which row the installation is in and why. Newelle labels its sandbox setting "virtual machine", which the plans already note as what not to do.

### CF7. What the Flatpak offers for commands

2026-11-27: a workspace, yes; the folder grant, recommended for work on files; git, not shipped; the network, off by default; versions, by the start-up check. Calling the portal through Gio stays as written, unmeasured.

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

2026-11-27: both recommended, by purpose; the explanation is plain about host access; the guard is one function with a test.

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

## What D15 found

Measured on 2026-11-27 on the same machine, natively, by a subagent ([D15](../experiments/d15/results.md)). It bears on three things decided here. **Two of the decisions can't stand as worded,** and are yours to revisit; I have not changed them.

| Decided | What D15 measured | What it means |
| --- | --- | --- |
| C31: only git's hooks and configuration are read-only | **The three paths proposed are not a boundary.** A command can rename `.git` itself, since a folder above a mount point can be renamed, and make its own. Of 32 attempts to plant something that a later git command outside would run, 20 succeeded. A tightened profile (bind `.git` onto itself first; then `config`, `hooks`, `info`; the same for worktrees and submodules; the hooks folder a configuration names) cut that to 9. Git itself works under it: `add`, `commit`, `branch`, `stash`, `checkout`, `gc`, `rebase`, `worktree add`. | The decision holds only with the longer list, and even then not alone. Git that Tureen runs outside must pin its folders and pass options that switch off hooks, the file monitor, pager and editor, and ignore submodules: with those, 2 of 32 remain. A `git status` the user types afterwards stays exposed to a planted nested repository or worktree. Two cases nothing closed: a program in the work tree that the user's own configuration already names, and a planted rebase to-do list. |
| C33: bind each hard-linked file read-only | **A bind per file does not scale.** bwrap refuses beyond about 2,990 binds, and start time grows with the square of the count: 82 ms at 100, 3.4 s at 1,000, 27 s at 2,950, for every command. Finding the linked files is cheap (294 ms for 50,000). | "Each file" can't be the rule. What worked: walk once, group into folders that hold only linked files, and merge upward to a budget of about 100 binds, which for a pnpm tree ends as one bind on `node_modules/.pnpm` (16 ms). An overlay on `node_modules` is the only remedy under which the command's write succeeds, with the real tree untouched. |
| The network: off by default, on per folder, after measuring | **With `/run` hidden, name lookup fails;** binding the one file `/etc/resolv.conf` points to, read-only, fixes it and exposes nothing else. **With the network on, everything on localhost is reachable:** all 15 loopback listeners, the model server among them, and the host's abstract Unix sockets. The buses and `/run/user` stay out of reach. | The switch can be built. Its card must say that localhost services are in reach. Landlock under bwrap (ABI 8, no root) closed both gaps in a trial: abstract sockets scoped, and TCP allowed only to chosen ports. That is Landlock earning a place inside the sandbox, a different use from C37's. |

Also found, in the profile D2 measured: a CUPS socket under `/var/snap` accepts a connection even with the network off. Hiding `/var/snap` removed it; what that breaks was not measured.

Not measured: a real pnpm project (the trees were synthetic, on a tmpfs), the user's own global git configuration, these profiles through `flatpak-spawn --host`, and the checks after a run that the results propose.

## Decided on 2026-11-28, after D15

| Matter | Decided |
| --- | --- |
| C31, `.git` | **All of `.git` is read-only inside the sandbox.** A contained command reads history and changes nothing in it. A script that runs `git commit` inside fails. |
| Git writes | **Done by Tureen's own git tool, outside the sandbox,** with the folders pinned and git's hardening options set. |
| The git tool in the Flatpak | **The host's git, through the host's bubblewrap, in a second fixed profile:** the working folder and `.git` writable, no network, hooks off. Nothing uncontained runs, so the rule that the Flatpak never runs an uncontained host command holds. With no host access there is no git tool, and the card says why. Git is still not shipped. |
| C33, hard links | **Folders are merged upward until about 100 read-only binds cover the linked files.** For pnpm that ends as one bind on `node_modules/.pnpm`. A write there fails with a plain error. No overlay. |
| Landlock with the network on | **Used under bubblewrap where the kernel has it** (Linux 7.1: Ubuntu 26.10, Fedora), so that a folder with the network on reaches the internet and not localhost or the host's abstract sockets. **Where the kernel lacks it** (Ubuntu 26.04), the folder's network switch warns that local services, the model server among them, are reachable. This is narrower than C37, which stays deferred. |
| `/var/snap` | **Hidden in the profile.** What that breaks, such as a tool installed as a snap, is measured before the OS tools are built. |

What follows, my reading and not yet discussed:

- **The agent's git is a tool, not a shell command.** An agent that types `git commit` in the shell gets a refusal that names the tool. Which git operations the tool offers (`add`, `commit`, `branch`, `checkout`, `stash`; whether `rebase`, `fetch` and `push`) is not chosen. `fetch` and `push` need the network and the user's credentials, which the second profile does not have.
- **The second profile's exact options** are to be written from D15's hardened set and measured through `flatpak-spawn --host`, which D15 did not do.
- **The tool's own git is still exposed to what the user's global git configuration names.** D15 could not close that; the tool runs with the global configuration ignored.
- **The start-up check gains a line:** whether Landlock can refuse these sockets on this kernel.
- **D15's two findings that nothing closed** (a planted rebase to-do list, a nested repository met by a `git status` the user types) no longer arise from a contained command, since it cannot write `.git`. A nested repository planted in the working folder itself still can be made; the tool refuses to act on one it did not expect. **Proposed.**

## Still open

1. ~~C31 to revisit after D15.~~ Decided on 2026-11-28, above. Left: the list of operations the git tool offers, and the second profile's options. Before: the three paths are not a boundary. Choose between the longer list with pinned, option-hardened git outside (and an accepted remainder), or going back to all of `.git` read-only.
2. ~~The profile with the network on.~~ Measured (D15). ~~Whether Landlock goes under the sandbox when the network is on.~~ Decided on 2026-11-28: yes where the kernel has it, a warning where not. Left: measuring it on a 7.1 kernel, which the development machine does not have.
3. ~~C33 to revisit after D15.~~ Decided on 2026-11-28: merged folders, about 100 binds. Left: a real pnpm project, and what hiding `/var/snap` breaks. Before: a bind per file fails near 3,000 files. Choose between folders merged to a budget of about 100 binds, and an overlay on `node_modules`. A real pnpm project is still unmeasured.
4. D2, D3 and D8 on an x86 Ubuntu machine and on Fedora, before release.
5. The short fixed list of environment variables, name by name (C35). Decided on 2026-11-27: a variable the user adds is typed as a name and a value in the folder's settings and kept with the folder, a secret one in the keyring. Nothing comes from the daemon's or a client's environment.
6. ~~How Tureen works out which home folders to suggest (C32).~~ Decided on 2026-11-27: a shipped table of toolchains, checked against the project's files, `PATH` and what exists on disk; and when a contained command isn't found, the card offers to add the folder that has it. The table's contents are not written.
7. Stopping through the portal's own calls, from one D-Bus connection (CF7): documented, not measured.
8. Containing stdio MCP servers (CF4): with the MCP client. Until a sandbox profile for them exists (the network on, a package manager's folders), the Flatpak offers HTTP servers only (decided on 2026-11-27).
9. Landlock (C37): when ABI 9 is common enough to measure (E10). Looked up on 2026-11-27 ([facts](../experiments/e-facts/pi-warty-a2a-landlock.md)): it is in Linux 7.1, so Ubuntu 26.10 and current Fedora have it and Ubuntu 26.04 does not yet. It can be measured on one of those, not on the development machine.
10. ~~Flathub's policy on an app that documents an override.~~ Looked up on 2026-11-27 ([facts](../experiments/e-facts/gnome-portals-flathub.md#flathub-policy)), by a subagent; I have not read the pages myself. The documentation is silent on an app that tells users to run `flatpak override`, on running commands a model supplies, and on the sub-sandbox. Newelle is published that way, which shows the practice and not approval. Since 2026-10-26 a manifest's permissions get a moderator review of their own, which leaving the manifest unchanged avoids.
12. **Flathub's Generative AI policy, reported by the same lookup and not asked for.** As quoted: a Flathub manifest must not contain AI-generated or AI-assisted content; AI-generated code and documentation in an app must be disclosed; AI tools must not open or automate Flathub submission pull requests or write their messages. It says new policies are not applied retroactively but later changes may trigger a re-review. What this means for Tureen's manifest and its listing is yours to judge and worth reading at the source before the major version is submitted.
11. The words: the first-run explanation of the two overrides, and what each card says.

**Noted on 2026-12-05, when [step 7](../development/step-7.md) was cut.**

- Item 1: the git tool's operations are decided (local work, and fetch and push). Its second profile through `flatpak-spawn --host` is measured in [WP-187](../development/step-7.md#wp-187-the-flatpak-host-access), with the user's go-ahead for the override.
- Item 3: the first package measures merged binds on a made-up tree; a real pnpm project waits for the user to allow pnpm on the machine.
- Item 5: the names are **proposed** in [WP-175](../development/step-7.md#wp-175-the-command-runner).
- Item 7: [WP-185](../development/step-7.md#wp-185-the-flatpak-the-workspace) and [WP-187](../development/step-7.md#wp-187-the-flatpak-host-access) settle it before code; nothing like D3's or D8's kill step is built.
- Item 8: a switch for each stdio server, natively ([WP-188](../development/step-7.md#wp-188-a-stdio-mcp-server-contained)).
- Item 11: [WP-182](../development/step-7.md#wp-182-the-window-cards-and-the-timeline) and [WP-183](../development/step-7.md#wp-183-the-window-folders).
- Where the start-up check fails in the Flatpak there is no `shell`; the experiments' sentence "commands will ask before they run" holds natively only.
- A7 was confirmed against the lines that had every command ask: inside the sandbox nothing is asked.

## Next steps

1. Revise the OS agent plan's phases for the decisions: the three command runners (bubblewrap, the inner sandbox, the host's bubblewrap) behind one interface, and "ask by rule" natively.
2. Write the measurements in items 1 to 3 as experiments, when the agent's turn comes in the build order.
3. Draft the wording in item 11.

## Related

- [Process model](process-model.md): decided, a daemon; its socket is the approval channel.
- [Settings storage](settings-storage.md): policy settings and who can write them.
- [MCP: SDK or own code](mcp-sdk-or-own-code.md): stdio servers.
- [OS agent](../os-agent-computer-tools-use.md): the full argument for both decisions.
