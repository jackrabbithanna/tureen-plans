# Decision: containment and the Flatpak

Opened on 2026-11-27. **Open.** Listed as A7 and A8 in [Open questions](../open-questions-before-development.md), with C31 to C35, D2, D3, D8 and D9. The overview has a short [Flatpak](../architecture.md#flatpak) section; the argument is in the OS agent plan, under [Containment and approval](../os-agent-computer-tools-use.md#containment-and-approval) and [Flatpak options](../os-agent-computer-tools-use.md#flatpak-options). This page holds the two decisions together and works through what is left. The other pages are listed in [Decisions](README.md).

**One project.** The agent is where these matter most, but they also decide whether the MCP client can start stdio servers, what the command is called, and how safe a daemon is.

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
| [Process model](process-model.md#pm8-the-approval-channel) | Whether a daemon's approval channel is out of the agent's reach. |
| [Settings storage](settings-storage.md#ss7-settings-the-agent-must-not-change) | Whether the agent's commands can change the policy. |
| The store listing | What the Flatpak says it can do, and what Flathub accepts. |

## Where it stands

**A7.** Provisional: contain where a sandbox is available, with rules governing what happens at its edge and everything where it isn't. D2 measured it on one machine (Ubuntu 26.04.1, aarch64): bubblewrap starts with no step by the user, from the distribution's `/usr/bin/bwrap` only, and the profile is a boundary once `/run` and the home folder are hidden, except for hard links that already exist. The leaning holds for a native install on that system.

**A8.** Six options. Provisional: **option 1** (portals, and host access the user turns on with `flatpak override`) for the published Flatpak, and **option 4** (commands in a sandbox) as a setting in every build. D2 confirmed bubblewrap can't start inside the Flatpak. D3 then measured `flatpak-spawn --sandbox` on the same machine, with the installed Flatpak (Flatpak 1.16.6, GNOME 51 runtime). Its answer has two halves:

- **As a boundary, yes.** With `--no-network` and a clean environment the inner sandbox held on every check where D2's recommended bubblewrap profile held, and needed no extra arguments to keep commands off the buses, the display and the home folder. Tureen's own database, keyring file and settings are not visible inside it. The one gap is D2's: a hard link that already exists.
- **As a way to the user's folders, no.** A folder picked in the file chooser can't be passed in. The portal drops it without an error. Only folders the app has through a real mount can go in: those under its own data folder, or those granted with `--filesystem=`, which for a user means a `flatpak override` in a terminal.

It also has the runtime's tools only (no git, no compiler, no pip), costs about 163 ms a command, and is hard to stop. So the leaning for A8 holds and gains a middle step: **containment in the Flatpak needs a folder grant, not host access.** Whether to offer that step, and a workspace inside Tureen's own data folder for those who grant nothing, is CF7 below.

## The decision in parts

A first analysis, not yet discussed. See [what is new and what is not](README.md#what-a-page-holds).

### CF1. Every build and mode in one table

The plans describe each case in its own place. Side by side, with what is known:

| Build and mode | What `shell` reaches | A boundary | The approval channel | Known from |
| --- | --- | --- | --- | --- |
| Native, bubblewrap | The working folders, writable; the system, read-only; no network; no home folder | Yes, except existing hard links | Out of reach, with `/run` hidden | D2, one machine |
| Native, no sandbox ("ask by rule") | Everything the user can | No | In reach | By definition |
| Native, bubblewrap can't start | Falls back to "ask by rule", and says so | No | In reach | The plan; D2 exercised three of the five causes |
| Flatpak, commands in the app's own sandbox | The runtime's commands; folders from the file chooser at document-portal paths; **Tureen's database, keyring file and settings; the portals, through which it can start more copies of the app's sandbox** | No: nothing stands between the command and Tureen | In reach | D3, part 1 |
| Flatpak, inner sandbox, nothing granted | The runtime's commands; a folder inside Tureen's own data folder, writable; no network, no buses, no home folder, none of Tureen's data | Yes, except existing hard links | Out of reach, with no extra argument | D3 |
| Flatpak, inner sandbox, a folder granted with `--filesystem=` | The same, with that folder writable at its real path and `.git` in it read-only | Yes, except existing hard links | Out of reach | D3; the grant was given per run, a lasting override is inferred to behave the same |
| Flatpak, inner sandbox, a file-chooser folder | Not possible: the folder isn't there, and the start-up check says so | — | — | D3 |
| Flatpak, host access the user turned on | Everything the user can, through `flatpak-spawn --host` | No | In reach | The plan |
| Flatpak, host access, then bubblewrap on the host | As the first row, if the host's `/usr/bin/bwrap` can be started through `flatpak-spawn --host` | Probably as the first row | Probably out of reach | Not measured; implied by option 4 |
| Snap | Unknown | Unknown | Unknown | No snap exists |

Three things stand out.

- **Commands must never run in the app's own sandbox.** The plans described "sandbox only" (option 3) as the safest case. D3 found the opposite for Tureen itself: a command there can read and change Tureen's database and keyring file, and can ask the Flatpak portal for more processes. In the Flatpak, a command runs in the inner sandbox, or on the host with the user's leave, or not at all.
- **Bubblewrap on the host, started from the Flatpak**, would give the Flatpak the same containment and the same tools as a native install, at the price of the user granting host access first. D3 did not cover it: host access was not granted, only confirmed refused. It is worth a small measurement (D8).
- **"A boundary: no" appears in rows that users will meet**, so what the approval card says in those rows matters as much as the sandbox does in the others.

### CF2. What is left of A7

The principle is supported. The details that remain are each small and each visible to the user:

| Matter | Question | Id |
| --- | --- | --- |
| Git | All of `.git` read-only, so every commit asks to run outside, or only its hooks and configuration? | C31 |
| The home folder | Hidden by default. Who works out which folders a project's tools need bound back: the user, per working folder, or Tureen from `PATH`? | C32 |
| Hard links | Bind each file with more than one link read-only before a run, or warn? A pnpm project may have tens of thousands. Not yet tried. | C33 |
| The network | The profile was measured with the network off. With it on, hiding `/run` probably hides the file `/etc/resolv.conf` points to on Ubuntu. Not measured. | No id yet |
| Other systems | Which distributions and which architecture are checked before containment is relied on? D2 is one Raspberry Pi. | In the OS agent's open questions |
| Where bubblewrap can't start | Is "ask by rule" the only fallback, or is Landlock worth a measurement for those systems? | D9. D3 found the Landlock calls are allowed inside the Flatpak. |
| The environment | D3 found a command inherits everything the app was started with, tokens included, and D2's profile passes the environment through too. The plan says "the user's, less anything Tureen holds as a secret". Should a command instead start from a short fixed list (`PATH`, `HOME`, `LANG`) plus what the user adds? | C35 |
| Stopping | D2: kill bwrap and the PID namespace ends. D3: the command is not Tureen's child, and only killing the inner sandbox's first process ended everything. Two runners behind one interface, each with a reaper inside. | In the OS agent plan |

### CF3. Tureen's own file tools

A question the plans touch but don't answer. `shell` runs a program, which can be started inside bubblewrap. `read`, `write`, `edit`, `grep`, `find` and `ls` are Tureen's own code. Where do they run?

| Way | For | Against |
| --- | --- | --- |
| In Tureen's process, with path checks | Simple and fast. Undo and diffs are easy. | The path check is the only guard. A hard link or a symbolic link swapped between check and use points outside the folder. |
| Through a small helper started inside the sandbox | The kernel enforces the same boundary as for `shell`. This is what Codex's "edits still run inside the sandbox" means. | A process per call, about 9 ms each on the machine measured. A helper to write and install. |

With the first, the working folder is a rule for file tools and a boundary only for commands. Is that acceptable, given that file tools ask before writing outside the folders anyway?

D3 adds two facts. In the Flatpak a helper per call would cost about 170 ms, not 9, which rules it out for `read` and `grep`. And in the Flatpak the two kinds of tool can see different folders: Tureen's own file tools can read and edit a folder picked in the file chooser, and a contained command can't see it at all. A run could then edit files it can't run anything on. That has to be either prevented (one kind of folder per run) or said plainly on the card.

### CF4. Outside MCP servers

A stdio MCP server is someone else's program, started by Tureen, running as the user. The [MCP client plan](../mcp-client.md#trust) limits its environment and treats its output as untrusted, but does not contain it. Should containment be offered for stdio servers as well as for `shell`, with the same sandbox? Many servers need the network and a package cache under the home folder, which is exactly what the agent's profile hides, so it would be a different profile. Not in any plan yet.

D3 settles the Flatpak half of this: the inner sandbox has no `npx`, `uvx` or `docker`, so it can't run the usual stdio servers, contained or not. In the Flatpak a stdio server still needs host access. Only a server written in Python's standard library, or shipped with Tureen, could run contained there.

### CF5. The Flatpak, as a tree

The six options are not all alternatives; several combine. D3 gave the tree a third branch that wasn't expected: the inner sandbox is a boundary, but only for folders the app holds through a mount.

```
 Is the inner sandbox (flatpak-spawn --sandbox) usable?            ← D3: as a boundary yes; for file-chooser folders no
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
      └─ Everything, uncontained ("ask by rule"),
         or contained with the host's tools if bubblewrap can be started there (D8, not measured).

 Or say so by packaging (option 5): git, compilers and the user's own toolchains,
 under containment, are a feature of a native install.
```

On every branch the published manifest stays as it is, which is the provisional answer. What D3 changes is what the Flatpak offers before the user has run `flatpak override`, that there are now two overrides to explain and not one, and so what the first-run explanation says.

Still to settle whichever branch it is:

- **The override step.** A terminal command before the main feature works. Alpaca shows it in a box to copy. Is that acceptable for Tureen's users, and where is it shown?
- **Paths.** Folders granted through the file chooser appear under `/run/user/…/doc/…`. The plan says this confuses models and users. Does Tureen translate them for display and in what the model sees? A folder granted with `--filesystem=` appears at its real path, in the app and in the inner sandbox, which is one more reason to prefer the grant for agent work.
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
| File-chooser folders | Containment and file-chooser folders don't meet. Landlock in the app's own sandbox is the only idea left for them, and it probably can't keep a command off the bus socket. Worth measuring (D9), or accept the limit and say so? |

## Evidence

| Have | From |
| --- | --- |
| Bubblewrap on Ubuntu 26.04.1, aarch64: starting, the boundary, the cost, refusals, stopping, the start-up check. | [D2 results](../experiments/d2/results.md) |
| Codex's sandbox and approval design, read. | [Containment and approval](../os-agent-computer-tools-use.md#containment-and-approval) |
| The inner sandbox in the Flatpak, on the same machine: starting, folders, tools, the boundary beside D2's, stopping, the cost, the start-up check. | [D3 results](../experiments/d3/results.md) |
| Newelle's and Alpaca's manifests: one grants host access, one asks the user to. | [Flatpak options](../os-agent-computer-tools-use.md#flatpak-options) |

| Missing | Id |
| --- | --- |
| The inner sandbox on a second Flatpak version and machine. The dropped file-chooser folder and the `--clear-env` failure may be particular to 1.16.6. | D3's limits |
| A lasting `--filesystem=` override, as against one given for a single run. | D3's limits |
| Stopping through the portal's own calls, from one D-Bus connection. | CF7 |
| Landlock in the app's sandbox, for file-chooser folders. | D9 |
| Bubblewrap on a second system: x86, a generic kernel, another distribution. | D2's limits |
| The profile with the network on. | CF2 |
| The hard-link remedy and its cost on a real pnpm project. | C33 |
| Bubblewrap on the host, started from the Flatpak with host access. | D8 |
| Flathub's policy on documented overrides. | None yet |
| A snap of Tureen. | B13 |

## What would settle it

- **A7** is settled in principle once D2 is repeated on one more kind of machine. C31 to C33 are then design choices that can be made one at a time.
- **A8** no longer waits on a measurement. D3 is written up, and what is left is a choice you make about what the Flatpak promises, with CF5 as the map and CF7 as the list of what to offer. D8 would say whether the host-access branch can be contained; it changes what that branch is worth, not whether the manifest changes.

## Steps to a decision

1. ~~Write up D3.~~ Done, and CF1 and CF5 are filled in from it.
2. Measure bubblewrap on the host through `flatpak-spawn --host` (D8). D3 did not cover it. It needs host access granted for one run, which `flatpak run --talk-name=org.freedesktop.Flatpak` gives with no lasting change.
3. Repeat D2's and D3's scripts on an x86 machine with Ubuntu's generic kernel, and on one other distribution if one matters.
4. Decide CF3 and CF4, and CF7, which is new.
5. Decide C31 to C35.
6. Decide whether Landlock is worth measuring (D9) or the file-chooser limit is accepted.
7. Close A7, then A8, and revise the OS agent, MCP client and command line plans.

## Related

- [Process model](process-model.md): the approval channel.
- [Settings storage](settings-storage.md): policy settings and who can write them.
- [MCP: SDK or own code](mcp-sdk-or-own-code.md): stdio servers.
- [OS agent](../os-agent-computer-tools-use.md): the full argument for both decisions.
