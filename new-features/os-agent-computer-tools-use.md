# OS agent: files, commands and computer use

Design written on 2026-11-25. Nothing is built yet. The shared parts (tools, policy, runs, the runtime) are described in [New features: shared architecture](architecture.md).

**One project.** This plan is one of seven that share an engine. A decision made here can change the other six, and a decision made in them can change this one. Read and revise it together with [the shared architecture](architecture.md), which lists [which decision touches which plan](architecture.md#how-the-decisions-connect).

## Summary

A model works on this computer: it reads and searches files, edits them, and runs commands, one approved step at a time. "Find why the build fails in ~/Projects/foo and fix it" becomes a series of `grep`, `read`, `edit` and `shell` calls shown in a timeline.

The agent is not a separate engine. It is a **tool source**, the OS tools, run by the [Conductor](conductor.md) agent loop, with the shared approvals, limits, artifacts and timeline. An agent run can use the Tureen tools and [outside MCP tools](mcp-client.md) in the same run.

The first version covers files and commands. Seeing the screen and moving the pointer is designed for here and built later.

The design assumes Tureen is installed with Meson and runs as an ordinary program with the user's permissions. What the Flatpak can do is a separate question with [its own options](#flatpak-options).

## Tools, version 1

| Tool | Risk class | Does |
| --- | --- | --- |
| `ls` | read | Lists a folder. |
| `find` | read | Finds files by name pattern under a folder. |
| `grep` | read | Searches file contents with a regular expression. |
| `read` | read | Returns a file, or a range of lines. Images are returned as images for models with vision. |
| `write` | write | Creates or replaces a file. |
| `edit` | write | Replaces one exact piece of text in a file with another. Fails if the text is missing or appears twice. |
| `shell` | execute | Runs a command in the working folder and returns its exit code and output. |

Seven tools is deliberately few. Small local models choose badly among many tools, and `shell` covers everything else.

**Noted on 2026-12-05:** there are eight with the git tool decided on 2026-11-28. Their argument names are the ones D1 measured (`old_text`, `new_text` for `edit`); the list as it will be built is on [step 7's page](development/step-7.md#the-tools).

### Edit format

How a model states a change to a file is a design choice with evidence behind it, and it matters most for the models people run locally.

| Option | What the model produces | For | Against |
| --- | --- | --- | --- |
| **A. A tool call with exact text** | `edit(path, old, new)` as JSON arguments; `old` must appear exactly once. | One mechanism for every tool. Fits approval, limits and the timeline with no special case. What Tau, Pi and the computer-use reference do. | Code inside JSON strings must be escaped, and aider measured worse code and more failures that way; it built this path and disabled it. Weak models rarely reproduce `old` exactly. |
| **B. A search-and-replace block in plain text** | In its reply: the path, then a block with the lines to find and the lines to put. Tureen parses the reply. | Aider's default for capable models. No escaping. | A second way of acting beside tool calls, with its own parser, and the reply text must be scanned on every turn. Models imitate whichever form is in the history. |
| **C. The whole file** | The complete new file. | What aider gives unknown and local models: nothing to match, so nothing to mismatch. | Slow and costly for large files; models drop parts of long files. |
| **D. By model** | A as the default; B or C for models marked as needing it. | Each model gets the form it manages. | A setting per model to maintain. Aider keeps some eight hundred entries. |
| **E. A patch** | One tool call holding a patch in a small fixed grammar: for each file, add, delete or update, with context lines and `+`/`-` lines. Codex's `apply_patch`. | Several files and several changes in one approved step. No line numbers to get wrong. | A format models must have learned; Codex added leniency for one model that wrapped it wrongly. Still text inside a JSON string. |

Provisional: **A as the default, with tolerant matching and good failure messages; B kept as a per-model alternative; C only as the `write` tool; E not at all.** This was "A, to be measured" until the measurement was made (below). Whatever the format, matching follows aider's rule: a fixed ladder of exact steps (the text as given; blank lines at the ends ignored; a uniform shift in indentation), never the closest match by similarity. Codex's ladder is the same idea (exact; ignoring trailing spaces; ignoring leading and trailing spaces; odd Unicode quotes and dashes read as plain ones), and goose matches exactly and puts its effort into the failure message. A step that tolerates a difference changes only the lines matched, not the rest of the file.

A failed edit tells the model what would help: the nearest real lines from the file, whether the new text is already there, which other edits in the turn did apply. After three failed attempts on one edit the run stops and asks.

#### What was measured

Formats A, B, C and E were run on five models (3.7B to 27B) on Ollama, LM Studio and OpenRouter, on 2026-11-25 and 26: six edit tasks, six trials each, with thinking off and on. The full account is in [D1 results](experiments/d1/results.md). The numbers are small, good enough to tell "nearly always" from "about half" from "rarely", and no finer. Correct files of 72 per model, with the original prompts:

| Model | A edit tool | B search/replace | C whole file | E patch |
| --- | --- | --- | --- | --- |
| qwen3.5:9b (Ollama) | **69** | 63 | 63 | 24 |
| gemma4:12b (Ollama) | 50 | 39 | **63** | 1 |
| k2-horizon-3.7b (LM Studio) | **71** | 23 | 57 | 9 |
| bonsai-2-27b (OpenRouter) | **71** | 68 | 69 | 40 |
| gemma-4-e2b (LM Studio) | 33 | 26 | **55** | 0 |

What it says about each format:

- **A is the default.** Best or joint best for three of the five, and its failures are mostly recoverable: a short `old` that occurs several times, fixed on the next reply once the message says so. Aider's worry about code inside JSON strings showed almost only in one model (k2-horizon-3.7b, 11 of 12 calls), and when writing a file through `write`, not when editing.
- **A's two real dangers.** Some models can't recover: gemma-4-e2b never made an ambiguous `old` unique when told (0 of 24), and sometimes claimed a success it hadn't had. And the retry after "appears more than once" can delete lines: two models added context lines to `old` but not to `new`, the edit then matched exactly, and the context was removed. No ladder catches that, because the edit applied as written.
- **B depends on how it is explained.** With a plain prompt it collapsed on the two smallest models (a placeholder path copied from the example, prose, whole files). With fuller instructions (the real path, the markers named as required, "no whole file, no explanation", "no tools are available") it rose from 23 to 62 of 72 for k2-horizon-3.7b and from 26 to 65 for gemma-4-e2b, the best format either had. It needs no tool calling, so it is also the format for a model or server without it.
- **C deletes and rewrites.** The smallest models returned fragments of the 400-line file: 2,077 lines would have been lost by one model, 706 by another. Stating the line count and "every line, never a shortened file" brought both to nearly none. Models also changed lines nobody asked about. Files longer than 400 lines were not tried.
- **E is not usable**, at any size tried: 21% overall, 56% at 27B, 0 of 144 for gemma-4-e2b. The models write unified-diff headers and leave out the end marker.
- **The ladder does little.** Exact matching carried 96% of the edits that matched. The indentation rung was needed six times, on tab-indented code; the five in the first phase all ended with the file right. The trailing-whitespace rung matched only lines whose trailing spaces the model had itself dropped, so the match was right and the result still lost them. Blank lines at the ends were never needed.

What the design takes from it:

- **The result of `edit` shows what changed.** The applied diff, or at least the number of lines removed and added, goes back to the model and into the timeline. An edit that removes lines which appear in `old` only as context around the change is flagged before it is applied.
- **A `write` that shrinks an existing file sharply says so** in its approval.
- **The edit format is a setting per model, A by default.** B for a model that does better with it or has no tool calling. This is option D with two entries, not aider's eight hundred. When B is used, the blocks are applied and the turn ends: invited to reply again, one model undid or broke its own correct edits.
- **The instructions are part of the format.** They carry the real path, the file's line count and indentation, and each rule as a numbered step. About 300 tokens per request, and for a small model they decided whether B and C worked at all.
- **Error messages say how to fix the problem.** "Appears more than once: add the same lines to the replacement as well", not only "ambiguous".
- **The trailing-whitespace rung is kept only if it restores what it tolerated**, by carrying the file's own trailing spaces over to the replacement line where the model's line is otherwise the same. Otherwise it reports a match that damages the file.

### Small models

The same measurement covered tool calling itself, on nine tasks with the seven tools above ([D1 results](experiments/d1/results.md)).

- **About 9B at Q4 is the smallest size recommended for the loop.** qwen3.5:9b with thinking off got 52 of 54 calls right and 35 of 36 edits. The two models of 4 to 5B got 42 to 47 of 54 with the original prompts, and fuller instructions didn't raise that.
- **The failures are of judgement, not form.** No reply in any phase was invalid JSON. What went wrong: `shell` used where `ls` or `find` was meant, which costs an approval each time; giving up after "no such file" and asking the user; one level of escaping lost when writing code through a JSON string; a string sent where the schema wants a list.
- **A smaller model is usable with approval on every call**, and is not offered as a default.

What the design takes from it is in [Architecture: Small local models](architecture.md#small-local-models), since it applies to every consumer of tools, not only this one.

### Working folder

Each run has one **working folder** and may have further **allowed folders**. Paths in tool calls are resolved against the working folder, and symbolic links are followed before the check.

| Call | Inside the folders | Outside |
| --- | --- | --- |
| read class | runs | asks |
| write class | asks once per run (default) | asks every time |
| `shell` | asks every time (default) | — |

This is a rule about asking, not a sandbox. A command approved in `shell` can touch anything the user can. Real containment needs a container; see [option 4](#flatpak-options).

**Decided on 2026-12-05** ([step 7](development/step-7.md#decided-on-2026-12-05)): the table's last row is replaced. A command inside the sandbox is not asked about (A7). A command is asked about when its folder's network is on and where containment is unavailable; the git tool's changes ask as writes. A file tool's write asks by the folder's trust level, as the table's second row says. The whole table as decided is on [step 7's page](development/step-7.md#the-tools).

### Approval

The approval card shows what will happen in the form that is quickest to judge:

- `edit` and `write`: a diff.
- `shell`: the command, the folder it runs in, and its time limit.

Remembering works as in [Conductor](conductor.md#guardrails), with rules for `shell` modelled on Newelle's, which are the most developed of the projects read:

- **Blocked.** A short list of commands that are never run, whatever else is set (`rm -rf /`, `mkfs`, `dd` to a device). No rule or trust level lifts it.
- **Run unasked.** Only a single command with no `;`, `&&`, `|`, redirection or substitution, whose program is on a read-only list (`ls`, `cat`, `git status`), with per-program checks (`find -exec` is not read-only).
- **Always allow commands starting with** a prefix the user confirms (`meson test`), under the same single-command condition.
- **Folders.** A trust level per folder; the strictest folder named in the command applies.
- Everything else asks.

No setting allows every command. A general "yes to all" does not cover `shell`.

With nobody to ask (a script, an MCP session), write and execute calls are refused unless a remembered rule covers them.

### Containment and approval

There are two ways to keep `shell` safe, and the projects read divide between them.

| | **Ask by rule** | **Contain, then ask to leave** |
| --- | --- | --- |
| Who does it | Newelle, aider, goose | Codex |
| How | Commands run with the user's full permissions. Rules decide which run unasked, which ask and which are blocked. | Commands run inside a sandbox where the working folder is writable, the rest of the system is read-only and the network is off. Inside it nothing is asked. The model asks, with a reason, when a command needs to leave. |
| What protects the user | The rules being right, and the user reading each prompt. | The kernel. |
| Prompts | Many. Every command that isn't on a safe list. | Few. Only to leave the sandbox, for dangerous commands, and for writes outside the folders. |
| Weak point | A rule that reads a command line can be fooled by it, and people stop reading prompts. | Needs a sandbox that works on the machine. Telling "the sandbox refused" from "the command failed" is a guess from the exit code and the output. Tasks that need the network ask often. |

Codex had a list of commands safe to run unasked and removed it in favour of the sandbox. Its sandbox on Linux is bubblewrap: the whole system mounted read-only, the working folders bound writable, a few paths inside them kept read-only, and new user, process and network namespaces, with a system-call filter inside that refuses network calls. It tried the kernel's Landlock feature first and dropped it for filesystem rules. D9 found why that matters here: on this kernel Landlock can't keep a command off the session bus (below).

This decision and the Flatpak's are worked through together in [Decisions: Containment and the Flatpak](decisions/containment-and-flatpak.md).

**Decided on 2026-11-27** ([A7](decisions/containment-and-flatpak.md#the-decision)): **contain where a sandbox is available, with the rules above governing what happens at its edge and everything when it isn't.** It is the only one of the two that is a boundary. The settings then separate into the two questions the [shared policy](architecture.md#policy) names: what can be reached (read-only, working folders writable, everything; network on or off), and who decides.

Details worth taking from Codex:

- **Protected paths inside a writable folder.** `.git` and Tureen's own settings folder stay read-only, so a command can't plant a hook or a setting that runs later with more rights.
- **No silent weakening.** Whether the sandbox works is tested at start-up. If it doesn't, the user is told and the mode is "ask by rule"; a command is never run unsandboxed in place of sandboxed without saying so.
- **Reading a command line.** Only a script made of plain words joined by `&&`, `||`, `;` and `|` is checked piece by piece against rules. Anything with a redirection, a substitution, a variable assignment or a here-document is treated as one unknown command, which asks.
- **"Always allow" is never offered for an interpreter or a shell** (`bash -c`, `python`, `node -e`, `env`, `git` alone), since such a prefix allows anything.
- **Edits inside the working folders run without asking but still inside the sandbox**, because a hard link can make a path inside the folder point outside it. The measurement below showed the sandbox alone doesn't close this: a hard link that already exists is written straight through. Binding each such file read-only does close it (D8).
- **One path for every tool:** approve, run contained, and on a likely refusal offer once to run outside.

**Where commands run, and the approval channel.** The engine is in the [daemon](architecture.md#process-model) (decided on 2026-11-27), so the agent's commands are started by the daemon, not by the window. The daemon's socket is also how an approval is answered, so it must be out of reach of those commands. Contained, it is: the socket is under the runtime folder, which the profile hides. Uncontained, it is not, natively or in the Flatpak, whose socket folder the host sees ([D10 results](experiments/d10/results.md)). How a frontend is then told from a command the agent started is open; see [Process model](decisions/process-model.md#pm8-the-approval-channel).

For a Flatpak build, bubblewrap can't be started from inside the sandbox (confirmed below). `flatpak-spawn --sandbox` gives an inner sandbox that is as good a boundary, with limits on which folders and tools it has. Once the user has granted host access, the host's bubblewrap can be started instead, with this profile and the host's tools. See [Flatpak options](#flatpak-options).

#### What was measured about the sandbox

Whether bubblewrap starts, and whether the profile above is a boundary, was measured on 2026-11-27 on Ubuntu 26.04.1 with GNOME 50 ([D2 results](experiments/d2/results.md)). It is one machine, a Raspberry Pi. Nothing here is known for another distribution, an x86 machine, or Ubuntu's generic kernel.

**It starts, with no step by the user, from one path only.**

| Way of starting | Result |
| --- | --- |
| The distribution's `/usr/bin/bwrap`, from any Python (the system's, a venv, a copy elsewhere) | starts |
| A copy of the bwrap binary anywhere else | refused by AppArmor |
| A user namespace made without bwrap (`unshare`, `os.unshare`) | created, but with no capabilities, so useless |
| bwrap inside the sandbox | refused |
| Inside the Flatpak, the runtime's bwrap or the host's | refused, by Flatpak's own system-call filter |

Ubuntu's restriction on user namespaces is on. bwrap works because the `apparmor` package ships a profile for the exact path `/usr/bin/bwrap`. bubblewrap itself is on every GNOME desktop: the portal, Flatpak and the image loaders depend on it. So a Meson install or a `.deb` needs nothing more than the `bubblewrap` package, and Tureen must never ship or copy its own bwrap, as Codex does for a fallback. A snap of Tureen was not tested.

**The profile as first written was not a boundary.** It held for writes, `.git`, the network, outside processes and stopping. It did not hold for three things:

| Gap | What happened | What closes it |
| --- | --- | --- |
| Every Unix socket on the machine was reachable: the session bus, Wayland, the keyring, the system bus, systemd, polkit, snapd. Turning the network off does nothing for a socket that is a file. | Through the session bus, `systemd-run --user` ran a command outside the sandbox. A future daemon's socket in the runtime folder would have been in reach too. | `--tmpfs /run` |
| The whole home folder was readable: `~/.ssh`, `~/.gnupg`, the keyrings, `~/.config`, shell history. | Any of it could be read and, with the network allowed, sent. | `--tmpfs $HOME`, with the working folders bound back in |
| A hard link in the working folder to a file outside it, made before the run. | A write through it changed the file outside. A command can't make a new one, but pnpm's `node_modules` are exactly this, linked into a store shared by every project. | Nothing in bwrap alone. Before a run, find files with more than one link and bind each read-only. Tried in D8: every write through the link was refused and the file outside was unchanged. The price is that a command can't edit, delete or replace such a file during the run. |

Reading from Codex's source, not from running it, its default Linux sandbox has the first two gaps as well.

**The profile now proposed**, in this order, since a tmpfs must come before the binds that re-open paths inside it:

`--ro-bind / /` · `--dev /dev` · `--proc /proc` · `--tmpfs /tmp` · `--tmpfs /run` · `--tmpfs $HOME` · `--bind` each working folder · `--ro-bind` each protected path (`.git`, Tureen's settings folder, hard-linked files) · `--tmpfs` Tureen's own data folder whenever the home folder is left visible · `--unshare-user --unshare-pid --unshare-net --unshare-ipc` · `--new-session` · `--die-with-parent` · `--cap-drop ALL` · `--chdir` the working folder

It differs from Codex's in three ways: a private `/tmp` where Codex makes the real one writable, `/run` hidden, and the home folder hidden by default. It has no system-call filter. With the network namespace private and `/run` hidden there is nothing left for one to block, and bwrap's filter needs a compiled program that Python's standard library can't make.

**What it costs the user.**

- **Git commands that write are refused.** With `.git` read-only, `commit`, `add`, `checkout`, `stash` and `fetch` fail inside the sandbox and need the approval to run outside. For an agent working on code that is many prompts. Codex accepts the same. Whether to protect only `.git/hooks` and `.git/config`, which is where a command can plant something that runs later, is an open question below.
- **Tools installed under the home folder disappear** with it: `~/.local/bin`, rustup, nvm, pyenv, deno, go. So do `~/.gitconfig` and the package caches. Hiding the home folder is therefore a setting, on by default, and the folders a project needs can be bound back read-only. **With the setting off, Tureen's own database and keyring file become readable by commands** unless Tureen's data folder is hidden separately (D8 found this; D2 never looked). So that folder is always hidden, whatever the setting.
- **About 9 ms per command** on a Raspberry Pi, against under 1 ms without. Nothing beside a model's turn.

**Telling a refusal from a failure**, which decides when "run outside?" is offered:

| Kind of refusal | What the command says | How sure |
| --- | --- | --- |
| Write to a read-only path | `Read-only file system`, from every program tried | Near certain. Almost nothing else on a desktop gives this error. |
| Network | Usually a failed name lookup. `pip` reports "no matching distribution" and `wget -q` nothing at all. | Fair |
| A device or a hidden path | `No such file or directory` | Can't be told from a file that is really missing |
| A sandbox inside the sandbox | bwrap blames the kernel; the cause is AppArmor | Recognisable by the text |

**Stopping depends on the sandbox.** With `--unshare-pid`, killing bwrap ended every process inside, including one that had called `setsid`. Without the sandbox, that process survived the kill of the process group and kept the output pipe open, so a reader waiting for end of file waited for ever. Two rules for [Commands](#commands) follow: after a kill, never wait for end of file; and "ask by rule" mode needs its own way to end everything a command started, such as a scope from `systemd-run --user --scope`.

**The start-up check** is the real profile, with the real working folder, running `true`: about 9 ms, and it can't pass while real calls fail. The causes of failure are told apart by what the system says, not by bwrap's message, which is different for the same refusal depending on the arguments: a Flatpak (`/.flatpak-info`), bwrap not installed, user namespaces switched off (sysctl), AppArmor refusing this path (the sysctl is on and no profile names the path), or something else. Each has its own sentence for the user, in the results. Only the first, second and fourth were exercised.

**Not measured:** any other machine; a snap; the profile with the network allowed (hiding `/run` also hides the file `/etc/resolv.conf` points to on Ubuntu, so name lookups probably need it bound back in); the hard-link remedy's cost on a real pnpm project (it works, on one file: D8); protecting a path that doesn't exist yet.

#### What was measured about Landlock

Whether the kernel's Landlock can stand in for bubblewrap was measured on 2026-11-27 on the same machine, on the host and in the app's own sandbox ([D9 results](experiments/d9/results.md)). One kernel, 7.0, Landlock ABI 8.

| Question | Answer |
| --- | --- |
| Can it keep a command off the session bus? | **No.** ABI 8 has no right for connecting to a Unix socket by path. A Landlocked command connected to the bus and made a call in both places, under every ruleset. |
| So can a command leave? | **Yes.** On the host `systemd-run --user` ran a command outside. In the Flatpak the Flatpak portal started a process with no Landlock, which wrote outside the folder. |
| What does it stop? | Writes outside the working folder, reads of Tureen's data and `~/.ssh`, TCP out and to the host's loopback, abstract sockets, signals to Tureen, reading Tureen's environment and memory. Not UDP (DNS works), not any socket by path (Wayland, the accessibility bus, PipeWire, the keyring), not a hard link made before the run. |
| `.git` read-only inside a writable folder? | Only by giving each top-level entry its own rule, which freezes the top level: no new, renamed or deleted file there, so compilers, venvs and save-by-rename fail. A ruleset built from a folder's entries must not follow symbolic links, or a rule lands outside. |
| Can a refusal be recognised? | Not by its text: `Permission denied`, the same as any missing permission. Tureen can check whether the path lies outside the ruleset. |
| What does it cost? | About 4 ms for the calls. A launcher in Python costs 85 ms, nearly all of it Python starting; a small launcher is near 35 ms. |
| Can it be stopped? | It has no PID namespace, so a `setsid` child survives killing the group. Tureen's runner as a child subreaper, killing each orphan, left nothing; so did a scope from `systemd-run --user --scope` on the host. |
| Does it stack with bubblewrap? | Inside bwrap, yes. bwrap started by a Landlocked process fails. |

So Landlock is not containment on this kernel, in either place: not for file-chooser folders in the Flatpak, and not where bubblewrap can't start. "Ask by rule" stays the fallback. Landlock may still be worth running beneath it, as a seat belt for an approved command that is careless rather than hostile, described as such and never as a sandbox; that is C37. The approval card for it would have to say: "limited, not contained … it can still talk to other programs in your session, and through them it could do anything you can." A kernel with ABI 9 (a right for Unix sockets by path, reported for Linux 7.1) would reopen the question.

### Commands

- Started by the daemon with `Gio.Subprocess` in the run's working folder, with no terminal and no input. The working folder comes with the request, since the daemon's own is not the user's.

  **Changed on 2026-12-05:** a command is started through `reaper.spawn`, not `Gio.Subprocess` ([WP-175](development/step-7.md#wp-175-the-command-runner)). The request carries the folder and no variables; `PATH` is **proposed** to come from the daemon's own.
- In the Flatpak the command is not Tureen's child and is stopped a different way (see [What was measured in the Flatpak](#what-was-measured-in-the-flatpak)). The two runners sit behind one interface.
- A time limit per call (default two minutes). Stop and timeout end the whole process group. Inside the sandbox that ends everything; outside it a process that left the group survives and holds the output open (see [What was measured](#what-was-measured-about-the-sandbox)), so the runner never waits for end of file after a kill.

  **Changed on 2026-12-05:** no process group is ever signalled. A stop or a time limit is the reaper's staged ending to the one PID the daemon started. Under bubblewrap that ends everything inside. For a command that is not contained, what stays is reaped when it ends and the card and the record say so; C36's ending of each orphan is not built ([decision 3](development/step-7.md#decided-on-2026-12-05)).
- Decided on 2026-11-27 (C35): a command starts from a short fixed list of variables, plus what the user adds for a working folder. What follows was the earlier plan. The environment is the user's, less anything Tureen holds as a secret. Both measurements put this in doubt: the user's environment carries tokens of its own, and in the Flatpak it is whatever started the app. A short fixed list may be the better default (C35). The daemon makes the doubt larger: its environment is that of whichever client started it, or systemd's, so "the user's environment" has to be sent with the request or not relied on at all.
- Long output is cut to its first and last lines for the model. The whole output is kept as an `output#n` artifact that `read` can page through.

  **Proposed on 2026-12-05:** the model gets the tail of a command's output; the whole is a `text` artifact ([WP-175](development/step-7.md#wp-175-the-command-runner)).

### Undo

Before `write` or `edit` changes a file, the old content is saved with the run. The timeline offers **Revert** on each file step and **Revert all** on the run. Changes made by `shell` commands are not tracked.

**Proposed on 2026-12-05:** a table `file_changes`, and a revert that refuses a file changed since without saying so ([WP-174](development/step-7.md#wp-174-writing-tools)).

## Lessons from other projects

From reading Tau, aider, Newelle and the computer-use reference; sources and file paths are in [Reference projects](references.md).

| Topic | What they do | For this plan |
| --- | --- | --- |
| Output limits | Tau: 2000 lines or 50 KB, the head of a file and the tail of a command's output, the rest in a file the model is told about. Newelle: 2500 characters of head and 1500 of tail. | Head for `read`, tail for `shell`, and a note the model can act on ("use offset 2001 to continue"). The numbers are settings to tune. |
| Ending a command | Own process group; terminate, then kill; no stdin; `GIT_EDITOR=true` so git never opens an editor. | As described under [Commands](#commands); add the git setting. |
| Time limits | Newelle 120 s by default and an hour at most. Tau has no default. | Keep a default; let the model ask for longer, up to a maximum. |
| Errors | A failed tool, a refused call and a missing tool all come back as results the model reads. A non-zero exit code is an error result with the output attached. | The same. A run fails only when the engine does. |
| Two edits to one file | Tau runs a turn's tools together and takes no lock, so one edit can overwrite another. OpenHands has each tool declare what it touches; calls touching the same thing wait their turn, and a tool that declares nothing never runs beside itself. | Each tool declares the files or resources a call touches; calls that share one run one after another. |
| A command that goes quiet | OpenHands hands control back after 30 seconds without output, with the command still running, and tells the model it can wait, send input, or send Ctrl+C. Its terminal is a real pseudo-terminal. | The same idea as Codex's yield-and-continue, with a better trigger than elapsed time. |
| Secrets | OpenHands gives the model secret names only. A command that mentions a name gets the value as an environment variable, and every tool result and every streamed reply is searched for the values, which are replaced, with care for a value split across two chunks. | The same, at the one place all tool results pass through. Tureen's keys never appear in a run's text. |
| Step limit | Tau and Alpaca have none. | The run limits in [Conductor](conductor.md#guardrails) apply to agent runs with no way to switch them off. |
| Context size on Ollama | The default context is small and input beyond it is dropped silently. Aider sets it on every request. | An agent run sets the context size explicitly from the model's details, and warns when a run approaches it. |
| Long runs | Tau summarises the older part under a fixed outline, never cuts at a tool result, keeps the recent part word for word, and on overflow summarises once and retries once. It also replaces very large tool outputs with a marker and a tool to search them. | A starting design for the [open question](#open-questions) on long runs. |
| Steering | Tau has two queues: messages to inject at the next step, and messages to send when the run would otherwise end. | Worth having: typing while the agent works should not need Stop. |
| Long commands | Codex returns after a set time with the command still running and a handle; the model can wait again, send input, or stop it. | Better than killing a build at two minutes. Worth having after the first version. |
| The command's environment | Codex forces `TERM=dumb`, `PAGER=cat`, `NO_COLOR=1` so nothing waits for a key or paints the screen. Its switch for stripping variables that look like secrets is off by default. | Force the same variables. Strip secret-looking variables by default, not as an option. |
| Models without tool calling | goose has a second, small model turn a reply written as text into a proper tool call. | An answer to the [Conductor question](conductor.md#open-questions) about small local models, beside asking for JSON. |
| Where commands run | Newelle labels its sandbox setting "virtual machine". | The approval card says plainly where a command will run: on this computer, in the sandbox, or in a container. |

**Built on 2026-12-19** ([WP-266](development/step-10.md#wp-266-commands-that-keep-running), its Done block says how). As planned on 2026-12-13: long commands are [WP-266](development/step-10.md#wp-266-commands-that-keep-running): a command still running at its limit is handed back with a handle, to wait for, read, write to or stop. Three more things the others have are planned with it: sub-agents ([WP-257](development/step-10.md#wp-257-a-sub-agent-in-a-run)), a project's instructions file, `AGENTS.md`, read by a switch on the folder ([WP-264](development/step-10.md#wp-264-a-projects-instructions-file)), and a plan the agent keeps ([WP-265](development/step-10.md#wp-265-a-plan-the-agent-keeps)).

## Seeing and controlling the screen (later)

| Approach | How | For | Against |
| --- | --- | --- | --- |
| **Portals** | The ScreenCast and RemoteDesktop portals give frames, pointer and keyboard after a system consent dialog. | The supported way on Wayland. Works in the Flatpak. The user sees and can end the session. | Needs a model with vision that can place clicks well. Slow and costly in tokens. |
| **Accessibility tree** | AT-SPI gives each window's buttons, fields and text as a tree; actions are invoked by name. | Text, so cheap and usable by models without vision. More exact than coordinates. | Coverage varies by application. Not reachable from the sandbox. |

On Wayland the portal route is RemoteDesktop for input, which from version 2 offers a direct libei connection and a token to restore permission without asking again, together with ScreenCast for the picture. Anthropic's computer-use reference is a useful model for the loop, for scaling screenshots down to about 1024×768 and coordinates back up, and for keeping only the latest few screenshots in context; its input and capture code is X11-only and does not carry over. Both must work on GNOME 50, the [compatibility target](architecture.md#ground-rules). They can be combined: the tree to find things, a screenshot to check. The tools would be `screenshot`, `pointer`, `keyboard` and `inspect_window`, each with its own risk class, `control`, asked every time by default.

## Build or reuse

An agent loop with file and command tools has been built many times. Before writing another, the question is whether an existing one can be used, forked, or learned from. This is a decision for the whole project, not only this plan: an agent framework brings its own loop, tools, model providers, sessions and events, which are the layers every plan here shares. It is listed with the other [shared decisions](architecture.md#agent-engine-build-or-reuse), and was **decided on 2026-11-27: Tureen builds its own**. What that commits Tureen to is worked through in [Decisions: Agent engine, build or reuse](decisions/agent-engine-build-or-reuse.md).

### What was looked at

Pi's column is from its documentation only. Tau's was first written from its documentation and then corrected from a reading of its source (release 0.60.18); see [Reference projects](references.md).

| | [Pi](https://docs.pi.dev/latest) | [Tau by Clarity](https://github.com/Nuosis/tau-by-clarity) |
| --- | --- | --- |
| What it is | A terminal coding agent with an SDK and an RPC mode. | "Python port of pi-mono": a terminal coding agent and agent framework, forked from an earlier Python port of Pi (`openxjarvis/pi-mono-python`). Adds PII tokenization and reversible compression of tool output, both on by default. |
| Language and runtime | TypeScript; Node.js 22.19 or newer. | Python 3.11 to 3.14. One wheel holding `pi_ai`, `pi_agent`, `pi_coding_agent`, `pi_tui`. |
| Concurrency | Node event loop. | asyncio throughout (`async def`, `AsyncGenerator`). Tureen has no asyncio; it uses threads and the GLib main loop. |
| Dependencies | Node packages. | 18 runtime packages, among them pydantic, anthropic, openai, google-genai, boto3, httpx, aiohttp, tiktoken, pillow, typer and rich. |
| Tools | `read`, `bash`, `edit`, `write`, `grep`, `find`, `ls`. | Shell and editing tools (names not listed), `ccr_retrieve`; custom tools registered from Python extension files. |
| Model providers | Its own: `auth.json`, `models.json`; OpenAI-compatible servers such as Ollama and LM Studio by configuration. | Its own: Anthropic, OpenAI, Azure, Google, Bedrock. Ollama, LM Studio and OpenRouter are not among them. Whether a host can supply its own provider: *not found*. |
| Approval of a tool call by the host | Not over RPC; needs a TypeScript extension inside Pi. Pi "does not ask for approval before every tool call". | Yes, in code: a `before_tool_call` hook can refuse a call with a reason, or change its arguments (which are then not re-checked against the schema). It is not in the documentation. The files `hooks.py` and `policy_registry.py` are something else: shell-command hooks on final text, and a signed policy banner for the vendor's product. |
| Ways to drive it | `pi --mode rpc` (JSON lines: `prompt`, `steer`, `abort`, …; events such as `tool_execution_start`, `agent_settled`), `pi --mode json`, the SDK. | `tau --print`, `tau --mode json`; importable packages. RPC mode: *not found*. |
| MCP | Yes, as a built-in extension. | *Not found.* |
| Sandbox | None. | None. |
| Maturity | Not assessed beyond its documentation, which is extensive. No stability promise for the RPC protocol. | One maintainer, no stars or forks on GitHub, marked Beta, frequent releases (some 75 seen, going back at least to June 2026), the latest on 2026-11-22. Its README claims 578 tests; no CI was seen. PyPI releases carry no provenance. |
| Licence | Not found in the pages read. | MIT according to its metadata; no LICENSE file was found in the repository. The projects it derives from were not checked. |

### How well each layer fits

What Tureen would get from a framework, set against what it already has or has planned:

| Layer | Tureen | A framework's version |
| --- | --- | --- |
| Model providers | Seven host types behind `Provider`, with capability flags, keys in libsecret, and the decision and image interfaces. This is the heart of the app. | A second provider layer that knows nothing of decisions, images or Tureen's hosts. Either Tureen's hosts are configured twice, or a bridge is written from the framework's provider interface to `Provider`. |
| Tools | A registry that also serves MCP, the command line and Conductor; tools return artifacts. | A registry for coding tools. Tureen's tools would be registered into it, or its tools wrapped into Tureen's. |
| Approval and policy | Per call, by risk class, shown as a card, a terminal prompt or a notification. | Tau has the hook but no policy, rules or interface behind it. Pi needs an extension. |
| Events and storage | One event stream and one run store for every interaction type. | Its own session files and event shapes, to be translated. |
| Agent loop | Small: send, read tool calls, run them, repeat. | Small. |
| File and command tools | Seven tools to write. | Written and exercised. The value is in details: how `edit` matches text, how output is cut, how errors are worded for the model. |
| Long-run handling | Nothing yet. An [open question](#open-questions). | Compaction, steering a running agent, retries. Real work that is easy to underestimate. |
| System prompts | To be written and tuned. | Tuned by use. |

The layers a framework would replace are the ones Tureen is built around. The layers where a framework is ahead (the last three) are small in code and large in experience.

### Options

| Option | How | For | Against |
| --- | --- | --- | --- |
| **1. Native, informed by Pi and Tau** | Tureen's own loop and tools in Python on the shared layers. Pi's and Tau's designs are studied and followed where they are good: the tool set, `edit` semantics, output handling, compaction, the event vocabulary. | One provider layer, one approval path, one event stream, one store. No new runtime or dependencies. Fits threads and GLib. Nothing outside Tureen can break it. | Tureen writes and maintains it, and will trail a dedicated agent for a while, most of all on long runs. |
| **2. Native, with code borrowed** | As 1, and individual pieces are adapted from a permissively licensed project, with attribution: the file tools, the compaction logic. | Saves writing the parts where details matter most. | Borrowed asyncio code must be rewritten for threads anyway. Needs the licence chain confirmed back to the original (Tau, the port it forked, Pi). Tureen is GPL-3.0-or-later, which can take MIT code; the notices must be kept. |
| **3. Depend on a Python framework** | Tau (or another) is a dependency. Tureen supplies a provider bridge and registers its tools. | The loop, tools, compaction and prompts arrive working, and improve upstream. | A bridge between asyncio and Tureen's threads on every call. 18 packages to pin and to ship as Flatpak wheels for two architectures. Approval may need changes upstream. Tureen's most important new layers would follow one maintainer's young project. Features Tureen doesn't want (PII tokenization, a TUI) come along and must be switched off. |
| **4. Fork a framework** | Take the code once, cut it down, own it from then on. | A working start without the upstream risk. | Most of what is taken would be removed or rewritten (providers, TUI, async), leaving little that option 2 would not have borrowed more cleanly. |
| **5. An outside agent as an optional engine** | Native stays the default. A run can be handed to an agent the user has installed. For Pi that is `pi --mode rpc`. More generally it is ACP, the protocol goose and OpenHands use to drive Claude Code, Codex, Pi and others, and which carries the outside agent's permission requests back to the host. | A capable agent for those who want it, at no cost to those who don't. Can be added at any time. Over ACP, one integration covers many agents, and approvals can be shown in Tureen. | A second engine with different rules: Tureen's limits and tools don't apply inside it, and it uses its own models and keys. Its tool calls are reported, not run by Tureen. The stable transport is a process Tureen starts, which suits this use exactly. See [Engine protocol](architecture.md#engine-protocol). |
| **6. Embed an agent as the engine** | Pi (with Node.js) or Tau is shipped with Tureen and every agent run goes through it. | The quickest route to a strong agent. | Hosts configured twice. Approval added from outside. The agent would not share the Conductor loop, so "one engine" is lost. |

**Decided on 2026-11-27: option 1.** Options 3, 4 and 6 are closed. Option 2, borrowing a single piece, is judged piece by piece as each is built, and option 5 is wanted as well, beside the native engine (B6, answered yes on 2026-11-27; when it is built is not set). The reasoning is in the fit table: what a framework replaces is what Tureen already does and must keep doing its own way, and what a framework is better at can be learned from its design. Tureen's task also differs from a coding agent's: its loop must run decisions, image generation and collection searches as first-class steps, under approval, shown in a GTK timeline and reachable over MCP.

The readings behind it:

- Tau's source has now been read. Its core loop is about 1,200 lines and readable; around it are 46,000 lines of coding agent in which the vendor's own features (policy sealing, PII, a reviewer model) are mixed. It has no step limit, loses a steering message that arrives while tools run, and its tolerant edit rewrites the whole file. This strengthens option 1 over 3 and 4.
- Tau's licence can't be relied on for borrowing code: MIT is declared, but no licence text or copyright notice has ever been in the repository. Option 2 would draw on aider (Apache-2.0) and Newelle (GPL-3.0-or-later, the same as Tureen) before Tau.
- Codex and goose have now been read. Both engines are Rust and can't be built on; their designs are the most mature seen, and are drawn on throughout this plan.
- OpenHands' engine has been read. It is Python and MIT, with a blocking loop, but large and built on litellm, pydantic and asyncio libraries; see [Agent engine](architecture.md#agent-engine-build-or-reuse). On option 5 it is a caution: it drives outside agents over ACP in their permission-bypassing modes and answers every permission request by choosing the first option offered. Tureen would show those requests as approval cards instead.
- Not done, and no longer needed for this decision: reading Pi's own code and licence (E5).

## Flatpak options

The Flatpak has network, display and GPU access and nothing more: no files outside the sandbox, and no way to start a program on the host. Inside it the agent sees an almost empty home folder and a shell with only the GNOME runtime's commands.

| Option | How | For | Against |
| --- | --- | --- | --- |
| **1. Portals, and host access the user turns on** | The manifest stays as it is. Folders are granted by picking them in the file chooser. Commands run inside the sandbox unless the user has run `flatpak override --user --talk-name=org.freedesktop.Flatpak io.github.jackrabbithanna.Tureen`, after which `shell` uses `flatpak-spawn --host`. Tureen detects which case it is in and says so. | The published Flatpak stays acceptable to Flathub. Nothing is opened that the user didn't open. | A terminal command before the main feature works. Granted folders appear under `/run/user/…/doc/…`, not at their real paths, which confuses models and users; the real path can be looked up (D8). Two behaviours to explain and test. Once granted, host access is Tureen's, not only its commands'. |
| **2. The manifest grants host access** | `--talk-name=org.freedesktop.Flatpak` and `--filesystem=home` (or `host`) in `finish-args`. | Behaves like the Meson install. Nothing to set up. | The sandbox is then in name only, for every user, whether or not they use the agent. Software centres mark such apps as unsafe, and Flathub asks for a justification. |
| **3. Sandbox only** | The agent works on granted folders with the commands in the sandbox, and never leaves. | The safest, and easy to explain. | No compilers, package managers or project tools. Stdio MCP servers can't be started either. For most real tasks the agent can read and edit but not build or test. |
| **4. Commands in a container or sandbox** | `shell` runs in bubblewrap (light, the host's own tools, what Codex does) or in a podman or toolbox container (heavier, its own tools) with the working folder mounted. See [Containment and approval](#containment-and-approval). | A real boundary, in any build: this is as useful to the Meson install as to the Flatpak. | From inside the Flatpak neither can be started directly. With option 1 or 2 the host's bubblewrap works through `flatpak-spawn --host` (D8); without them, the inner sandbox through `flatpak-spawn --sandbox` (D3). Podman needs installing and setting up. |
| **5. Say so by packaging** | The Flatpak offers what works in a sandbox; the agent's `shell` and stdio MCP servers are features of a native package. | Honest and no extra code. | Flatpak users get less, and native packages must exist for the distributions that matter. |
| **6. Commands over SSH** | `shell` runs on a machine the user names, through `ssh`. Alpaca offers this. | Needs no host permission. Also useful outside the Flatpak, for working on another machine. | File tools would have to go over SSH too, or the agent edits one machine and runs on another. Keys and host checking inside the sandbox. |

Both of the similar apps read took a side: Newelle's manifest is option 2, and Alpaca's is option 1, showing the `flatpak override` command in a box to copy when the permission is missing. Newelle also wraps stdio MCP servers in `flatpak-spawn --host`, passing the environment across with `--env=`. To tell whether it is sandboxed Tureen should read `/.flatpak-info` or `FLATPAK_ID`; the `container` variable Newelle checks is also set inside toolbox and podman.

#### What was measured in the Flatpak

`flatpak-spawn --sandbox` was measured on 2026-11-27 with the installed Flatpak, on the machine D2 used ([D3 results](experiments/d3/results.md)). One machine, Flatpak 1.16.6, the GNOME 51 runtime.

| Question | Answer |
| --- | --- |
| Does it start? | Yes, with the permissions as published. Every Flatpak may call the portal that does it. |
| Is it a boundary? | Yes. With `--no-network` and a clean environment it held wherever D2's recommended profile held: no buses, no display, no keyring, an empty home folder, no way to start another sandbox or reach the host. Tureen's database, keyring file and settings are not visible inside. The gap is D2's: a hard link that already exists. |
| Can it be given the user's folder? | **Not one picked in the file chooser.** The spawn succeeds and the folder isn't there. A folder granted with `--filesystem=` can be, writable, at its real path, with `.git` read-only inside it. So can a folder inside the app's own data folder. |
| What can run? | The runtime's programs: a shell, the usual text tools, Python 3.14 with its standard library, curl. **No git, no compiler, no make, no pip, no node.** |
| What does it cost? | About 163 ms a command, against 9.7 ms for bubblewrap. Nothing beside a model's turn, but too much for a process per file operation. |
| Can it be stopped? | With care. The command is the portal's child, not Tureen's. Killing `flatpak-spawn`, forwarding a signal and `--watch-bus` all left processes running. What worked: `--expose-pids` and killing the inner sandbox's first process, with a time limit and a kill-everything step inside the sandbox for the case where Tureen itself has died. |

Four things change in the plan:

- **Option 3 as written is unsafe.** A command run directly in the app's own sandbox can read and change Tureen's database and its keyring file, and can ask the portal for more processes. "Sandbox only" has to mean the inner sandbox.
- **Option 4 is possible in the Flatpak without host access**, for folders the app has been granted. That is a narrower step than option 1's: `flatpak override --user --filesystem=FOLDER` gives Tureen that folder and nothing else.
- **The environment has to be cleared.** A command inherits every variable the app was started with, 94 here, tokens among them. `--clear-env` fails on this Flatpak version, so the command is started through `env -i` with a short list.
- **Without `--no-network` the host's loopback is in reach**, and with it a local model server. The network in the Flatpak is all or nothing.

The command line, the refusal table and the start-up check, with a sentence for each cause of failure, are in the results. What an agent can usefully do in the Flatpak with nothing but the runtime: shell pipelines over files, Python scripts, checking and converting data. What it can't: git, building, installing packages, anything installed on the host.

#### What was measured with host access

The host's bubblewrap, started from the Flatpak through `flatpak-spawn --host`, was measured on 2026-11-27 on the same machine, with host access given for one run (`flatpak run --talk-name=org.freedesktop.Flatpak`) ([D8 results](experiments/d8/results.md)). One machine, Flatpak 1.16.6, bubblewrap 0.11.1.

| Question | Answer |
| --- | --- |
| Does it start? | Yes. The command runs on the host as a child of `flatpak-session-helper`, outside the Flatpak, so Ubuntu's AppArmor profile for `/usr/bin/bwrap` applies as it does natively. |
| Is it a boundary? | **The same as native.** Every check of D2's recommended profile gave the same result started natively and through `--host`. The session bus, the Flatpak portal and `org.freedesktop.Flatpak` (the service that runs host commands) are out of reach inside, so a contained command can't start an uncontained one. Tureen's data folder is hidden with the home folder. |
| Can it be given the user's folder? | **Yes, including one picked in the file chooser.** The Documents portal's `GetHostPaths`, or the folder's `user.document-portal.host-path` attribute, gives the real path from inside the Flatpak. Bound at that path the folder is writable, `.git` is protected, git works, and Tureen sees every change at once through its own portal path. Binding the portal path itself works but breaks git. |
| What can run? | The host's programs: git, the compiler, the user's Python. |
| What does it cost? | 19 ms a command: about 10 ms for the trip through the helper on top of bubblewrap's 9. |
| Can it be stopped? | Yes, simply. Any signal that reaches the outer bwrap ends everything, because of `--unshare-pid` and `--die-with-parent`. Tureen calls `HostCommand` itself through Gio with the watch-bus flag, so the command ends when Tureen does; stops with `HostCommandSignal`; waits for `HostCommandExited`; and keeps the time limit on the host side (`timeout -s KILL LIMIT bwrap …`), where the command can't reach it. Without the watch-bus flag, killing `flatpak-spawn` or Tureen leaves everything running. |

Four things change in the plan:

- **And from the Flatpak it always is.** Decided on 2026-11-27 ([C38, P7](decisions/process-model.md#what-d14-found)): **from the Flatpak, a host command always runs in the host's bubblewrap. An uncontained host command is not offered from the Flatpak at all.** D14 found the Flatpak's daemon sees a host command it started exactly as it sees a window (process id 0), so nothing could stop such a command acting as a full client. Two things follow: where the start-up check fails, the Flatpak offers no `shell` and does not fall back to "ask by rule"; and an approved "run outside" for one command is not offered from the Flatpak either. A native install keeps both.
- **Option 1 can be contained.** With host access, the host-access branch need not be "ask by rule": commands run in the host's bubblewrap with D2's profile and the host's tools, in exactly the folder the user picked. It is the only route found that contains commands in a file-chooser folder.
- **Only the commands are contained, not Tureen.** After the grant, Tureen itself, and anything that can make it call `HostCommand` without the wrapper, has the whole host. Containment is then a rule Tureen keeps, not a limit the system puts on Tureen. The folder grant of D3 is the opposite trade: Flatpak confines Tureen too, but the tools are few and file-chooser folders can't be used. The guard on Tureen's side is narrow code: one function calls `HostCommand` and always builds the bwrap argv, and the only way past it is the approved "run outside".
- **Uncontained host commands can't be stopped completely.** None of nine ways tried ended every process; a leftover can hold the output pipe open for ever. And D3's kill-everything step, run once outside a PID namespace by mistake, killed every process the user owned and ended the desktop session. "Ask by rule" on the host needs a cgroup (`systemd-run --user --scope`), not yet tried.
- **The environment is the helper's, not Tureen's.** A host command gets the session's 54 variables and none of the app's 94. `--clear-env` works with `--host`. It is cleared anyway, to a short fixed list.

Paths are the host's: Tureen must translate a file-chooser folder's portal path to its real path before the start-up check, in tool arguments and in output. A folder the app was never given can be worked on through host commands only; Tureen's own file tools can't see it.

**Decided on 2026-11-27** ([A8](decisions/containment-and-flatpak.md#the-decision)): **option 1** for the published Flatpak, and **option 4** in every build. Options 2, 3 and 5 are closed, and option 6 is not now. Git is not shipped in the Flatpak, and with host access a command always runs in the host's bubblewrap. Written before the decision: D3 adds a step between them: a folder grant gives contained commands in the Flatpak without host access. D8 makes option 1 itself contained: with host access, commands run in the host's bubblewrap, as on a native install. D9 rules out Landlock for a user who grants nothing: in the app's own sandbox it restricts a command but doesn't contain it, since the command still reaches the portal through the bus. So the two steps are a choice of whom the user trusts (Flatpak, with a granted folder and the runtime's tools; or Tureen, with the host and its tools), not of contained or not. These are to be discussed, and how the options combine is set out in [Decisions: Containment and the Flatpak](decisions/containment-and-flatpak.md#cf5-the-flatpak-as-a-tree).

**For development**, whatever is chosen: the permission can be given to one run with `flatpak run --talk-name=org.freedesktop.Flatpak --filesystem=home io.github.jackrabbithanna.Tureen`, with no change to the manifest. The headless test build has no host access, so tests of `shell` there run commands inside the sandbox.

## Phases

1. **File and command tools:** `tools/os.py`, working and allowed folders, risk classes, the diff and command approval cards, output artifacts, revert. Unit tests in a temporary folder; `shell` tests with harmless commands.
2. **Agent defaults:** an `agent` profile, a system prompt for working on files, the working-folder picker, command prefixes in Preferences.
3. **Containment:** three command runners behind one interface (bubblewrap natively; the Flatpak's inner sandbox for the workspace and a granted folder; the host's bubblewrap from the Flatpak with host access), and "ask by rule" natively where bubblewrap can't start. The start-up check, the card that says where a command runs, portal paths mapped to real ones. Decided on 2026-11-27 ([Containment and the Flatpak](decisions/containment-and-flatpak.md#the-decision)).
4. **Later:** screen and input tools; Pi as an outside engine if wanted (see [Build or reuse](#build-or-reuse)).

Phase 1 needs steps 1, 2 and 4 of the [build order](architecture.md#build-order).

**Cut on 2026-12-05:** phases 1 to 3 are [step 7's packages](development/step-7.md), WP-170 to WP-190, native first and the Flatpak after.

## Open questions

Decided on 2026-11-28, [after D15](decisions/containment-and-flatpak.md#decided-on-2026-11-28-after-d15). These replace what the page says above about `.git` and hard-linked files:

- **Git (C31):** all of `.git` is read-only inside the sandbox. Git writes go through Tureen's own git tool, outside it, hardened. In the Flatpak the tool uses the host's git in a second contained profile; with no host access there is no git tool.

  **Decided on 2026-12-05:** the tool does local work (status, diff, log, show, add, commit, branch, switch, restore, stash), and fetch, fast-forward pull and push ([WP-178](development/step-7.md#wp-178-the-git-tool-local-work), [WP-179](development/step-7.md#wp-179-git-fetch-and-push)). A push asks every time. `git status` is not on the list of commands that run unasked, after what D15 found.
- **Hard links (C33):** folders merged upward to about 100 read-only binds. No overlay.
- **The network on:** Landlock under bubblewrap where the kernel has it, to keep localhost and abstract sockets out of reach; a warning on the folder's switch where not.
- **`/var/snap`:** hidden; what that breaks is measured before this is built.

Decided on 2026-11-27, when every open question was gone through:

- **One section or two (B1):** one section, with "New Agent" as a starting point. See [Sections, names and where tools run](decisions/sections-names-and-tools.md#the-decision).
- **Edit format (C8):** the user chooses per model; after several failed edits in a run Tureen suggests the other format.
- **Long runs (C6):** summarised, recorded as an event.
- **Secrets in files (C9):** a `read` that matches a shipped list of patterns always asks, naming the host the content would go to, whatever the folder's trust. The user can add patterns. `grep` and `find` skip such files' content. A contained command can still read them inside the working folder, and the folder's card says so.
- **Version control (C10):** warn once when a run starts in a folder with uncommitted changes; don't refuse.
- **Long commands (C11):** ended at a time limit in the first version; commands that carry on in the background come later.
- **Screen and input (B9):** later.

The questions as they stood:

- **One section or two.** Is the agent a Conductor tab with the OS tools switched on, or an **Agent** section with its own history and defaults? The engine is the same either way. See [Decisions: Sections, names and where tools run](decisions/sections-names-and-tools.md).
- **Local models.** Measured; see [What was measured](#what-was-measured). What is left open: whether the edit format is chosen per model by the user, by a list Tureen ships, or by watching a model fail with A and offering B. Long files (over 400 lines) and long conversations were not measured.
- **Long runs.** When the conversation outgrows the model's context, is it cut, summarised, or stopped with a message?
- **Secrets in files.** `read` on `~/.ssh` or an `.env` file sends its content to the host, which may be a paid outside service. Should some paths always ask, even inside the working folder?
- **Version control.** Should the agent refuse to edit a folder with uncommitted changes unless told to, so that revert is always possible with git?
- **Git inside the sandbox.** Is all of `.git` read-only, so every commit, add and checkout asks to run outside, or only `.git/hooks` and `.git/config`? The first is Codex's and is simple to state. The second is far fewer prompts and needs a careful list of what in `.git` can make something run later. **Answered on 2026-11-27:** only hooks and configuration are read-only; the exact list is still to be written and measured.
- **The home folder.** Hidden by default in the sandbox, with folders bound back for the tools a project needs. Who works out which folders: the user, per working folder, or Tureen from `PATH`? **Answered on 2026-11-27:** Tureen suggests, the user confirms once, and it is kept with the folder.
- **Hard links.** Binding each file with more than one link read-only works (D8). Is it done always, or does Tureen warn and let the user decide? A pnpm project may have tens of thousands, none of which a command could then change. Its cost there is not measured. **Answered on 2026-11-27:** bound always, with a limit above which Tureen warns; the cost is measured first.
- **Uncontained commands on the host.** In "ask by rule", natively or with host access, nothing tried stops a command and everything it started (D8). Run each in a scope from `systemd-run --user --scope` and stop the scope, or make the runner a child subreaper and kill each orphan? D9 found both left nothing; the scope needs the session bus, the subreaper works in the Flatpak too. **Answered on 2026-11-27:** the daemon adopts and ends orphans, with a scope as well where there is one. Native only.
- **Landlock beneath "ask by rule".** Apply it to every uncontained command as a seat belt, or keep the modes simple? It doesn't contain (D9), so it can't reduce what is asked. See C37. **Answered on 2026-11-27:** later, when it can refuse sockets (ABI 9).
- **The Flatpak's commands.** A workspace inside Tureen's data folder, folders granted with `flatpak override --filesystem=`, or both? Is git shipped in the Flatpak? See [CF7](decisions/containment-and-flatpak.md#cf7-what-the-flatpak-offers-for-commands). **Answered on 2026-11-27:** both a workspace and granted folders; git is not shipped.
- **Other systems.** Containment is measured on Ubuntu 26.04 only. Which other distributions are checked before it is relied on, and is a snap of Tureen among them? **Answered on 2026-11-27:** an x86 Ubuntu machine and Fedora, before release. A snap is not among them.
- **Which Flatpak option.** [Build or reuse](#build-or-reuse) is decided: build. See [Containment and the Flatpak](decisions/containment-and-flatpak.md) and [Agent engine, build or reuse](decisions/agent-engine-build-or-reuse.md). **Answered on 2026-11-27:** option 1, with option 4 in every build.
