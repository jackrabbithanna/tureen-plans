# OS agent: files, commands and computer use

Design written on 2026-11-25. Nothing is built yet. The shared parts (tools, policy, runs, the runtime) are described in [New features: shared architecture](architecture.md).

**One project.** This plan is one of six that share an engine. A decision made here can change the other five, and a decision made in them can change this one. Read and revise it together with [the shared architecture](architecture.md), which lists [which decision touches which plan](architecture.md#how-the-decisions-connect).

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

### Working folder

Each run has one **working folder** and may have further **allowed folders**. Paths in tool calls are resolved against the working folder, and symbolic links are followed before the check.

| Call | Inside the folders | Outside |
| --- | --- | --- |
| read class | runs | asks |
| write class | asks once per run (default) | asks every time |
| `shell` | asks every time (default) | — |

This is a rule about asking, not a sandbox. A command approved in `shell` can touch anything the user can. Real containment needs a container; see [option 4](#flatpak-options).

### Approval

The approval card shows what will happen in the form that is quickest to judge:

- `edit` and `write`: a diff.
- `shell`: the command, the folder it runs in, and its time limit.

Remembering works as in [Conductor](conductor.md#guardrails), with one addition for `shell`: **always allow commands starting with** a prefix the user confirms (`git status`, `meson test`). A remembered prefix never covers a command containing `;`, `&&`, `|`, a redirection or a substitution.

With nobody to ask (a script, an MCP session), write and execute calls are refused unless a remembered rule covers them.

### Commands

- Started with `Gio.Subprocess` in the working folder, with no terminal and no input.
- A time limit per call (default two minutes). Stop and timeout end the whole process group.
- The environment is the user's, less anything Tureen holds as a secret.
- Long output is cut to its first and last lines for the model. The whole output is kept as an `output#n` artifact that `read` can page through.

### Undo

Before `write` or `edit` changes a file, the old content is saved with the run. The timeline offers **Revert** on each file step and **Revert all** on the run. Changes made by `shell` commands are not tracked.

## Seeing and controlling the screen (later)

| Approach | How | For | Against |
| --- | --- | --- | --- |
| **Portals** | The ScreenCast and RemoteDesktop portals give frames, pointer and keyboard after a system consent dialog. | The supported way on Wayland. Works in the Flatpak. The user sees and can end the session. | Needs a model with vision that can place clicks well. Slow and costly in tokens. |
| **Accessibility tree** | AT-SPI gives each window's buttons, fields and text as a tree; actions are invoked by name. | Text, so cheap and usable by models without vision. More exact than coordinates. | Coverage varies by application. Not reachable from the sandbox. |

Both must work on GNOME 50, the [compatibility target](architecture.md#ground-rules). They can be combined: the tree to find things, a screenshot to check. The tools would be `screenshot`, `pointer`, `keyboard` and `inspect_window`, each with its own risk class, `control`, asked every time by default.

## Pi options

[Pi](https://docs.pi.dev/latest) is a terminal agent with the tools `read`, `bash`, `edit`, `write`, `grep`, `find` and `ls`. Findings from its documentation on 2026-11-25:

| Question | Finding |
| --- | --- |
| Runtime | Node.js 22.19 or newer; installed with npm (`@earendil-works/pi-coding-agent`) or an install script. The SDK and extensions are TypeScript. |
| Ways to drive it | `pi --mode rpc` (JSON lines on stdin and stdout: `prompt`, `steer`, `abort`, `set_model`, …; events such as `message_update`, `tool_execution_start`, `tool_execution_end`, `agent_settled`), `pi --mode json` for one run, and the TypeScript SDK. |
| Models | Its own configuration: `auth.json`, environment variables, and `models.json` for OpenAI-compatible servers such as Ollama and LM Studio. |
| Approval | It "does not ask for approval before every tool call". A host can't approve or refuse calls over RPC; that takes a TypeScript extension running inside Pi. |
| Sandbox | None built in. The documentation points to Docker and similar. |
| Screen control | No such tools. |
| MCP | Yes, as a built-in extension. |
| Protocol stability | No promise found; the documentation calls the interface version-specific. |
| Licence | Not found in the pages read. Check before any bundling. |

| Option | How | For | Against |
| --- | --- | --- | --- |
| **1. Native tools, no Pi** | The seven tools above in Python, on the shared registry, loop and policy. | One provider layer, one approval card, one timeline. No Node.js. Works with decisions, images and collections in the same run. Works in the command line and tests like every other tool. | Tureen writes and maintains its own loop and system prompt, and it will be behind a dedicated agent for some time, most of all in context handling on long runs. |
| **2. Pi as an optional outside engine** | Native tools stay the default. If `pi` is installed, a run can be handed to `pi --mode rpc`, with a generated `models.json` pointing at Tureen's hosts, and its events mapped onto the run's event stream. | A capable agent for those who want it, at no cost to those who don't. | A second engine with different rules: no approval cards without a TypeScript extension, Tureen's limits don't apply, and keys must be passed to another program. An unversioned protocol to follow. |
| **3. Pi embedded as the engine** | Node.js and Pi are shipped with Tureen and every agent run goes through RPC. | The quickest way to a strong agent. | A Node.js runtime in every install and in the Flatpak. Hosts configured twice. A TypeScript extension to write and maintain for approvals. Tureen's tools would reach Pi only as an MCP server or extension. The agent would not share the Conductor loop. |

Provisional: **option 1**. Pi remains a good reference for a small tool set, for steering a running agent, and for the shape of an event stream. Option 2 can be added later without changing anything in option 1, since it is one more consumer writing to the same event stream.

## Flatpak options

The Flatpak has network, display and GPU access and nothing more: no files outside the sandbox, and no way to start a program on the host. Inside it the agent sees an almost empty home folder and a shell with only the GNOME runtime's commands.

| Option | How | For | Against |
| --- | --- | --- | --- |
| **1. Portals, and host access the user turns on** | The manifest stays as it is. Folders are granted by picking them in the file chooser. Commands run inside the sandbox unless the user has run `flatpak override --user --talk-name=org.freedesktop.Flatpak io.github.jackrabbithanna.Tureen`, after which `shell` uses `flatpak-spawn --host`. Tureen detects which case it is in and says so. | The published Flatpak stays acceptable to Flathub. Nothing is opened that the user didn't open. | A terminal command before the main feature works. Granted folders appear under `/run/user/…/doc/…`, not at their real paths, which confuses models and users. Two behaviours to explain and test. |
| **2. The manifest grants host access** | `--talk-name=org.freedesktop.Flatpak` and `--filesystem=home` (or `host`) in `finish-args`. | Behaves like the Meson install. Nothing to set up. | The sandbox is then in name only, for every user, whether or not they use the agent. Software centres mark such apps as unsafe, and Flathub asks for a justification. |
| **3. Sandbox only** | The agent works on granted folders with the commands in the sandbox, and never leaves. | The safest, and easy to explain. | No compilers, package managers or project tools. Stdio MCP servers can't be started either. For most real tasks the agent can read and edit but not build or test. |
| **4. Commands in a container** | `shell` runs in a podman or toolbox container with the working folder mounted. | A real boundary, in any build: this is as useful to the Meson install as to the Flatpak. A known set of tools. | Needs podman and a first-time setup. From the Flatpak it still needs option 1 or 2 to reach podman. Slower to start. |
| **5. Say so by packaging** | The Flatpak offers what works in a sandbox; the agent's `shell` and stdio MCP servers are features of a native package. | Honest and no extra code. | Flatpak users get less, and native packages must exist for the distributions that matter. |

Provisional: **option 1** for the published Flatpak, and **option 4** as a setting in every build for anyone who wants containment. These are to be discussed.

**For development**, whatever is chosen: the permission can be given to one run with `flatpak run --talk-name=org.freedesktop.Flatpak --filesystem=home io.github.jackrabbithanna.Tureen`, with no change to the manifest. The headless test build has no host access, so tests of `shell` there run commands inside the sandbox.

## Phases

1. **File and command tools:** `tools/os.py`, working and allowed folders, risk classes, the diff and command approval cards, output artifacts, revert. Unit tests in a temporary folder; `shell` tests with harmless commands.
2. **Agent defaults:** an `agent` profile, a system prompt for working on files, the working-folder picker, command prefixes in Preferences.
3. **Containment:** the container option for `shell`; the Flatpak option that was chosen.
4. **Later:** screen and input tools; Pi as an outside engine if wanted.

Phase 1 needs steps 1, 2 and 4 of the [build order](architecture.md#build-order).

## Open questions

- **One section or two.** Is the agent a Conductor tab with the OS tools switched on, or an **Agent** section with its own history and defaults? The engine is the same either way.
- **Local models.** How well do the models people run in Ollama and LM Studio manage `edit`, which needs exact text? To be measured in phase 1; a line-range edit may be needed as a fallback.
- **Long runs.** When the conversation outgrows the model's context, is it cut, summarised, or stopped with a message?
- **Secrets in files.** `read` on `~/.ssh` or an `.env` file sends its content to the host, which may be a paid outside service. Should some paths always ask, even inside the working folder?
- **Version control.** Should the agent refuse to edit a folder with uncommitted changes unless told to, so that revert is always possible with git?
- **Which Flatpak option, and which Pi option.**
