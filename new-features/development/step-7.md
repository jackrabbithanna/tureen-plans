# Step 7: OS tools, files and shell

Written on 2026-12-05. This page cuts step 7 of the [development plan](README.md) into packages, WP-170 to WP-190. The cutting, the order and the sizes are my proposal. What the user decided is in [one table](#decided-on-2026-12-05); everything else that is new is marked **proposed**.

---

## What step 7 is

The agent works on the user's computer. It lists, searches, reads, writes and edits files in folders the user grants, runs commands in a working folder, and uses git through a tool of Tureen's. Commands run inside a sandbox wherever one works. A new preset, the New Agent, is the one place these tools are on.

It holds the first three phases of [the OS agent's page](../os-agent-computer-tools-use.md#phases): the tools; the New Agent, its prompt and its folder picker; and containment, natively and then in the Flatpak's three cases. It also holds one thing step 6 handed on: a stdio MCP server run contained, by a switch.

It does not hold background commands, approving a call with edits, Landlock where there is no sandbox, commands over SSH, screen and input tools, or desktop tools (later); or stdio MCP servers in the Flatpak.

## What the source has today

Two subagents read the source and the plan pages on 2026-12-05, on the branch `agentic-architecture-step-6-mcp-client` at `4b0c3a1`. This is their reading; each package checks what it relies on before it builds.

- **No file or command tool exists,** and no containment code: nothing in `src/` names bubblewrap, Landlock or `flatpak-spawn`. `bwrap` 0.11.1 is on the build machine.
- **Tables exist and nothing uses them.** `agent_folders` (path, trust, network, environment) and `agent_folder_binds` have no repository and no engine call. The rule kind `command`, with a prefix of words, is in the schema and in `RuleDatabase.matching`; the executor never passes a command and nothing writes such a rule. There is no rule kind for a path.
- **A run has no folder.** The agent request accepts `folder` and `environment` and reads neither (`engine/records.py`). No session has a working folder. `ToolContext` carries none. The daemon runs with `cwd=/`.
- **Policy has no path or command dimension.** `Risk` carries a class, a site, a host and a model. "For this run" compares those; `once_per_run` lets any earlier yes of the same class cover a call whatever the tool. So one yes to a file write would cover an outside server's `write` tool too.
- **`write` and `execute` today:** a chat refuses both. A typed call skips the question only for `paid`, `network` and `read`, and for outside tools. `--yes` never covers `execute`. Defaults: `approval.write = once_per_run`, `approval.execute = always`.
- **Processes.** Only `engine/reaper.py` starts one (`spawn`). Only `reaper._signal_held` sends a signal, to one PID the daemon holds, and only `reaper.end` calls it; `tests/test_architecture.py` holds both. There is no pty, no stream of output to a run, and no ending of a process tree. `Popen.communicate()` cannot be used beside `end`; the MCP client reads with its own threads.
- **Exposure.** Tureen's tools are registered under the source `tureen`. A tool put there is on in Conductor, listed in chats, reachable by `--tools all`, and offered to outside MCP clients: `mcp/server.py` leaves out only tools that have a `server_id`.
- **The window** has no folder chooser (`Gtk.FileDialog` is used for files only), no diff view and no view of a command's output. The large approval card shows arguments as JSON. `json_view.code_view` is a source view and could show a diff.
- **Progress** is one message a second, cut to 200 characters. Nothing streams a tool's output.
- **`tureen run` has no folder option,** and a command's current directory is never sent.
- **The tests run inside `flatpak build`,** where bubblewrap cannot start ([D2](../experiments/d2/results.md)). The CI job `core` runs on the host; whether `/usr/bin/bwrap` starts there is not known.
- **`src/flatpak.py`** has `in_flatpak()`. The manifest has no filesystem access and no permission to start host commands.
- **The three measurements** the plan named as needed before this step are not done.

## Decided on 2026-12-05

The user answered eight questions, in two rounds.

| | Question | Decided |
| --- | --- | --- |
| 1 | How much step 7 holds | **All three phases, native first.** The tools, the New Agent and its folder picker, containment natively, then the Flatpak. No command tool is offered where its containment is not built. |
| 2 | Is a command inside the sandbox asked about | **No. A7 stands.** Asked: a command when its folder's network is on, the git tool's changes, and every command where containment is unavailable ("ask by rule"). The blocked list always refuses. |
| 3 | Stopping an uncontained command | **Signal the one PID; say the rest may stay.** |
| 4 | The three measurements | **Measure what needs nothing installed; ask at each of the rest.** |
| 5 | The git tool | **Local work, and fetch and push.** |
| 6 | A call typed by hand, `tureen tools call` | **Typing is the approval for all of them,** `shell` included. |
| 7 | A command's working folder | **`--folder PATH`, never implied.** |
| 8 | stdio MCP servers | **A late package: a switch for each server.** |

I recommended otherwise on three: 5 (no fetch or push), 6 (a typed `shell` by the agent's rules) and 8 (left out of this step).

**What follows from them (my reading).**

- **From 2:** [S20](../storage-schema.md#agent_folders)'s "no level lets a command run unasked" now holds only for a command that is not contained. `approval.execute` (default: always) is read for a command that leaves the sandbox or has none. A file tool's write is not a command: it runs in Tureen's process ([CF3](../decisions/containment-and-flatpak.md#cf3-tureens-own-file-tools)) and still asks by the folder's trust level.
- **From 3:** [C36](../decisions/containment-and-flatpak.md#the-details)'s "the daemon ends each orphan" is not built. The reaper keeps one place that signals. Under bubblewrap, ending bwrap's one PID ends everything inside it, so this bites only in "ask by rule".
- **From 5:** an agent that can push can publish. **Proposed:** `push` asks every time and no rule or "for this run" covers it; a forced push is refused; `pull` is fast-forward only; the card names the remote's address and the branch. The tool was decided to ignore the user's global git configuration, and credentials usually live there: [WP-179](#wp-179-git-fetch-and-push) settles that before code and brings it to the user.
- **From 6:** a script can run any command through `tureen tools call shell` that it could run itself. The typed command is still contained where containment works: typing lifts the question, not the sandbox. **Proposed:** a typed `shell` needs `--folder`; a typed file call may name any path the user could reach, since the folder check is the agent's boundary and not the user's.
- **From 7:** a run started from a command has the OS tools only when `--folder` is given. **Proposed:** a folder not yet granted, answered yes on the terminal, is allowed for that run only and is not added to the list.
- **From 8:** a contained server is ended whole by ending its bwrap, which closes [step 6's left-open row 7](step-6.md#left-open) for servers that have the switch on.

**Decided earlier, and kept.**

| Id | What |
| --- | --- |
| A7, A8 | Contain where a sandbox works; the published Flatpak's manifest is unchanged. |
| CF3 | File tools run in Tureen's process, with path checks. |
| CF6 | Every command card says where the command runs; Preferences shows the mode and why. |
| CF8 | One guarded function for host commands in the Flatpak, with a test. |
| C8 | The edit format is chosen per model; Tureen suggests the other after failed edits. |
| C9 | A `read` of a file matching a secret pattern always asks; `grep` and `find` skip such files' content. |
| C10 | Warn once on uncommitted changes; do not refuse. |
| C11 | A command is stopped at its time limit; background commands later. |
| C31 | All of `.git` is read-only in the sandbox; git changes go through Tureen's tool, outside it. |
| C32 | Tureen suggests home folders to bind back; the user confirms once. |
| C33 | Hard-linked folders are merged upward to about 100 read-only binds. |
| C34 | In the Flatpak, a workspace and granted folders; git is not shipped. |
| C35 | A short fixed environment, plus what the user adds for a folder. |
| S20 | A folder is `read_only`, `ask` or `trusted`. |
| L6 | `--yes` never covers `execute`. |
| | A chat refuses `write` and `execute`. The OS tools are never offered to MCP clients. The network in the sandbox is off, and on per folder. `/var/snap` is hidden. |

**Where the pages disagreed, and what stands.**

| Matter | One page | Another | Stands |
| --- | --- | --- | --- |
| Is a contained command asked about | A7: no. | [Working folder](../os-agent-computer-tools-use.md#working-folder), `approval.execute`, S20: yes. | Decision 2. |
| Do writes in the folder ask | [Containment and approval](../os-agent-computer-tools-use.md#containment-and-approval): no, "inside the sandbox". | CF3 and the folder table: file tools are in-process and ask once per run. | The trust level: `ask` once per run, `trusted` unasked. |
| Stopping | [Commands](../os-agent-computer-tools-use.md#commands): the whole process group; D3's `kill -KILL -1`. | The reaper's one PID; the agent brief. | One PID. No group, ever. D3's kill step is not built as written (WP-185). |
| How a command starts | `Gio.Subprocess`. | `reaper.spawn` only. | `reaper.spawn`. |
| The environment | The request carries the variables that matter. | Nothing from the daemon's or a client's environment. | **Proposed:** `PATH` from the daemon's own, as [step 6 decided](step-6.md#decided-on-2026-12-04) for servers; the rest fixed; nothing from the request but `folder`. |
| Output limits | Settings to tune. | Not settings. | Not settings; **proposed** numbers in [WP-173](#wp-173-reading-tools) and [WP-175](#wp-175-the-command-runner). |
| A failed start-up check in the Flatpak | D2, D3, D8: "commands will ask". | C38: no `shell`. | No `shell`, and said why. |
| How many tools | Seven. | Seven and a git tool. | Eight names; see [the list](#the-tools). |
| Step 7's scope | Phase 1. | Phases 1 to 3 implied. | Decision 1. |
| `edit`'s arguments | `old`, `new`. | D1 measured `old_text`, `new_text`. | D1's names, which are what was measured. |
| Paths in the Flatpak | "The real path everywhere". | `agent_folders.path` is the portal path. | Stored as the portal gives it; shown and sent as the real path (WP-186). |
| `git status` unasked | [Approval](../os-agent-computer-tools-use.md#approval): on the unasked list. | [D15](../decisions/containment-and-flatpak.md#what-d15-found): a planted repository runs a program on it. | Not on the list. Reading git is the git tool's, with its pinned options. |
| Superseded lines | C31 as "hooks only"; hard links "bound always". | The 2026-11-28 decisions. | The later decisions; the old lines get a dated note. |

### Decided later on 2026-12-05, by the user

Three questions the build raised were answered by the user on 2026-12-05.

- **Credentials for `fetch`, `pull` and `push` ([WP-179](#wp-179-git-fetch-and-push)): the SSH agent's socket and nothing else.** No key of the user's global or system configuration is read; a remote that needs a credential helper does not work, and the tool says so.
- **Landlock under bwrap when a folder's network is on is built in this step,** as [WP-192](#wp-192-landlock-under-bwrap-with-the-network-on). D15 showed ABI 8 closes both gaps.
- **Files that match the patterns of files that hold secrets are covered inside the sandbox,** as [WP-191](#wp-191-secret-files-covered-in-the-sandbox): a contained command does not read what the file tools ask about.

WP-179, WP-191 and WP-192 are built after WP-184 and before the second stop, so that the lead's walk sees them.

## The tools

A source of their own, `os`. Argument names are D1's.

| Tool | Class | Does |
| --- | --- | --- |
| `ls` | read | Lists a folder. |
| `find` | read | Finds files by name under a folder. |
| `grep` | read | Searches file contents by a regular expression. |
| `read` | read | Returns a file or a range of its lines; an image comes back as an image. |
| `write` | write | Creates or replaces a file. |
| `edit` | write | Replaces one exact piece of text. |
| `shell` | execute | Runs a command in the working folder. |
| `git` | read, write or network, by its operation | Works on the folder's repository, outside the sandbox. |

**Who asks, and when.**

| Call | Inside the granted folders | Outside them |
| --- | --- | --- |
| A reading tool | Runs. A secret-pattern file asks. | Asks every time. |
| `write`, `edit` | By the folder: `read_only` refused, `ask` once per run, `trusted` unasked. `.git` refused. | Asks every time. |
| `shell`, contained, network off | Runs. | (A command has no path.) |
| `shell`, contained, the folder's network on | Asks, by `approval.execute` and prefix rules. | |
| `shell`, not contained | Asks by rule: the unasked list, prefix rules, `approval.execute`. | |
| `git`, reading | Runs. | |
| `git`, changing the repository | As a write. | |
| `git fetch`, `pull` | As `network`. | |
| `git push` | Always. | |

The blocked list refuses before any of this. A typed call skips every question in the table (decision 6) and none of the refusals.

## How the pieces fit

```
  New Agent tab ── folder, tools ──┐        `tureen run --folder`, `tureen tools call --folder`
                                   ▼                         ▼
                 ┌────────────────────────── daemon ──────────────────────────┐
                 │  session: working folder, allowed folders                   │
                 │  executor ── policy (path, command, rules, blocked list)    │
                 │      │                                                      │
                 │  tools/os.py                                                │
                 │   ls find grep read write edit  ── in Tureen's process,     │
                 │      │                             path check, old content  │
                 │   shell ──► runner ──► reaper.spawn                         │
                 │   git   ──► git runner (outside the sandbox, pinned)        │
                 └──────────────┼──────────────────────────────────────────────┘
                                ▼
        native: /usr/bin/bwrap … command        (or, where it cannot start: the command itself, asked by rule)
        Flatpak: flatpak-spawn --sandbox …      (workspace or granted folder)
        Flatpak, host access: the host's bwrap  (through one guarded function)
```

- **One runner interface, several forms.** Each builds a list of arguments for `reaper.spawn` and says, in words, where the command runs.
- **A file tool never starts a process.** Its boundary is the path check.
- **The mode is decided once,** at the daemon's start, by the start-up check: the real profile, a real folder, the command `true`.

## The packages

One at a time, in this order. Sizes are S, M and L, and are guesses.

| Package | What | Size |
| --- | --- | --- |
| [WP-170](#wp-170-measurements-and-the-start-up-check) | Measurements, and the start-up check | M |
| [WP-171](#wp-171-folders) | Folders | M |
| [WP-172](#wp-172-policy-for-paths-and-commands) | Policy for paths and commands | L |
| [WP-173](#wp-173-reading-tools) | Reading tools | M |
| [WP-174](#wp-174-writing-tools) | Writing tools | L |
| [WP-175](#wp-175-the-command-runner) | The command runner | L |
| [WP-176](#wp-176-the-bubblewrap-profile) | The bubblewrap profile | L |
| [WP-177](#wp-177-the-shell-tool) | The `shell` tool | M |
| | **Stop and look** | |
| [WP-178](#wp-178-the-git-tool-local-work) | The git tool, local work | L |
| [WP-179](#wp-179-git-fetch-and-push) | Git fetch and push | M |
| [WP-180](#wp-180-the-new-agent) | The New Agent | M |
| [WP-181](#wp-181-the-edit-format-for-each-model) | The edit format for each model | M |
| [WP-182](#wp-182-the-window-cards-and-the-timeline) | The window: cards and the timeline | L |
| [WP-183](#wp-183-the-window-folders) | The window: folders | L |
| [WP-184](#wp-184-the-command-line) | The command line | M |
| | **Stop and look again** | |
| [WP-185](#wp-185-the-flatpak-the-workspace) | The Flatpak: the workspace | L |
| [WP-186](#wp-186-the-flatpak-a-granted-folder) | The Flatpak: a granted folder | M |
| [WP-187](#wp-187-the-flatpak-host-access) | The Flatpak: host access | L |
| [WP-188](#wp-188-a-stdio-mcp-server-contained) | A stdio MCP server, contained | M |
| [WP-189](#wp-189-documentation) | Documentation | S |
| [WP-190](#wp-190-closing-step-7) | Closing step 7 | S |

**What depends on what.** WP-172 to WP-175 need WP-171 and not each other. WP-176 needs WP-170 and WP-175. WP-177 needs WP-172 and WP-176. WP-178 needs WP-177. WP-179 needs WP-178. WP-180 needs WP-174 and WP-177. WP-181 needs WP-174. WP-182 to WP-184 need WP-180. WP-185 to WP-187 need WP-177 and come after the second stop. WP-188 needs WP-176.

Every package also meets the [agent brief](agent-brief.md)'s "done": the tests it touched pass, `ruff` and `mypy` are clean, and nothing is left running.

**Safety, for every package of this step.** These tools change files and run commands, so the rules are stricter than before.

- **Where tests and trials work.** Only in folders the test made, under a temporary folder. Never the user's home folder, never the repository's own tree, never Tureen's real data folder or database, never the keyring.
- **Signals.** None but the reaper's one. Never a process group, PID 0 or -1, `killall`, `pkill` or `os.killpg`. Every process a test starts ends by itself at a deadline. [D8](../experiments/d8/results.md)'s kill step, which ended the desktop session, is not reproduced in any form.
- **The host.** Nothing is installed, no `sudo`, no `flatpak override`, no change to the Flatpak's permissions, without the user's go-ahead for that one thing (decision 4).
- **Models.** A scripted model until WP-190. No model or provider is installed or loaded.
- **Git.** No remote but a bare repository the test made on disk. Never a push to a real remote. The repository's own `.git` is never the subject of a test.
- **Commands in tests** are harmless and short: `true`, `echo`, `sleep` with a small number, a script the test wrote.

**How bubblewrap is tested (proposed).** The arguments a runner builds are tested everywhere, as data. The real sandbox is tested where the start-up check passes: on the build machine outside `flatpak build`, and in the `core` job if it starts there (WP-170 finds out). Where it cannot start, those tests are skipped and the run says how many.

---

### WP-170. Measurements and the start-up check

**Builds.** Measurements, written into this page and into an `experiments/` folder of their own. No product code but the check.

- **The profile starts.** The bubblewrap command line of [D2](../experiments/d2/results.md), with a folder the measurement made, running `true`; then the refusals D2 listed, tried again on today's machine.
- **`/var/snap` hidden.** With the snaps already on the machine: which commands a build is likely to run still start. Nothing is installed.
- **Merged binds.** A made-up tree in pnpm's shape (a store of hard-linked files under `node_modules/.pnpm`), built by a script: how many binds, how long a command takes to start, whether a link out of the folder is still closed.
- **Where the real tests can run.** Whether `/usr/bin/bwrap` starts in the `core` job, found by a job step that only reports.
- **The start-up check as code:** one function that runs the real profile once and returns the mode and, on failure, one of D2's sentences. Nothing uses it yet.

**Reads.** [What was measured about the sandbox](../os-agent-computer-tools-use.md#what-was-measured-about-the-sandbox), [D2](../experiments/d2/results.md), [D15](../experiments/d15/results.md), [Decided on 2026-11-28](../decisions/containment-and-flatpak.md#decided-on-2026-11-28-after-d15), [Still open](../decisions/containment-and-flatpak.md#still-open).

**Out of scope, and the user's to allow (decision 4).** A real pnpm tree (needs pnpm). The git tool through `flatpak-spawn --host` (needs an override; it is WP-187's). Landlock (the machine's kernel has no ABI 9).

**Done when.** Each measurement has its numbers and what it could not show. **If the profile does not start, or a hidden path breaks ordinary commands, the lead stops and comes back to the user before WP-176.**

**What WP-170 measured (2026-12-05; built as `5cc7402`).**

On the build machine (Ubuntu 26.04.1, aarch64, bubblewrap 0.11.1), outside `flatpak build`, with a measurement of its own ([WP-170 results](../experiments/wp170/results.md)):

- **The profile now proposed starts,** with `/var/snap` hidden and `.git` bound read-only: 11.7 ms median for `true`, against 0.9 ms without it (D2's narrower profile: 9.7 ms).
- **D2's refusals hold under it,** but one: a hard link made before the run still writes out, as D2 found. No Unix socket on the filesystem is visible (with `/var/snap` visible, the CUPS snap's one); `systemd-run --user` finds no bus; the home folder is empty inside; bwrap inside it and a copied bwrap are refused. Ending bwrap's one PID at a time limit left nothing running, a `setsid` child included.
- **Hiding `/var/snap` broke nothing a build is likely to run:** cc, make, python3 and a venv, pip3, git, node, npm, go, cmake, meson and ninja worked. No build command here resolves into `/snap/bin`, and no snap was started; whether a snap's program works under the profile is not known. A tool under the home folder (deno) is gone with the home folder, not with `/var/snap`.
- **Merged binds:** a made-up pnpm tree of 3,600 linked files in 300 packages grouped into 420 binds (568 ms a start) and merged to one, `node_modules/.pnpm` (11.3 ms; 10.9 ms with none), making 31 ordinary files read-only. A write through a link was refused and the store unchanged; the project's own files and `node_modules/.cache` stayed writable.
- **The start-up check** is `src/tools/contain.py`'s `check()`; it answered "contained" here. Its failure causes were exercised with faked facts only.
- **The CI `core` job** has a step that reports whether `/usr/bin/bwrap` starts there. Its answer comes with the job's first run.

Not shown: another machine, a real pnpm tree, a program from `/snap/bin`, and the check's failure branches on a real system.

**Noted for WP-176:** inside `flatpak build` the suite fakes "not a Flatpak", so the check there really runs bwrap and names the cause "apparmor" where it is Flatpak's own filter; a real-sandbox test decides its skip by `/.flatpak-info` itself. The check's own profile has no `.git`, `/var/snap` or hard-link binds yet.

---

### WP-171. Folders

**Builds.**

- **A repository** for `agent_folders` and `agent_folder_binds`: add, change, remove, list, the folder that holds a path.
- **Folders refused** as a grant (**proposed**): `/`, Tureen's own data, state and configuration folders, and anything inside them. The home folder itself is allowed only after a second confirmation that says what it means.
- **A session's folders:** one working folder and further allowed folders, as session settings. The agent request's `folder` is read at last. `environment` in the request is ignored (see the table above) and the field is noted as unused.
- **`ToolContext` gains the folders.**
- **Path resolution, in one module:** a path is taken against the working folder, links are followed, and the result is checked against the granted folders. The answer says inside or outside, which folder and its trust level, and whether the path is protected (`.git`, at any depth). A path through a link that leaves the folders is outside.
- **Engine calls** (**proposed:** `folders/list`, `folders/add`, `folders/update`, `folders/remove`): any client may list; only an unmarked window may write.

**Reads.** [Working folder](../os-agent-computer-tools-use.md#working-folder), [`agent_folders`](../storage-schema.md#agent_folders), [A session's settings](../decisions/settings-storage.md#a-sessions-settings), [WP-102](step-4.md#wp-102-the-session-and-its-tool-set).

**Touches.** A new `src/agent_folders.py`, `src/tools/paths.py` (new), `src/tools/types.py`, `src/tools/executor.py`, `src/engine/records.py`, the engine's names, calls and service, `own.py`. Tests: `tests/test_agent_folders.py`, `tests/test_paths.py`.

**Done when.** Tests in a temporary folder: a path inside, outside, through `..`, through a link out, through a link in, a path that does not exist yet (for `write`), a protected path; a refused grant; a marked connection and a command refused a write.

**To settle.** A race between the check and the use of a path. **Proposed:** the file tools open what they checked (by descriptor where Python allows), and the package says what is left.

**As built (2026-12-05, `4c983e8`).** No migration was needed.

- **The agent request gained `allowedFolders`** beside `folder`: nothing else could carry the further folders. The two go together: a request that names either keeps its own and takes neither from the session.
- **A folder that holds the home folder** (`/home`) is treated as the home folder: refused without the second confirmation (`homeConfirmed` on `folders/add`).
- **A folder that holds Tureen's own folders** (`~/.local/share`) may be granted; inside it Tureen's own folders are outside and protected, so a read asks every time and a write is to be refused (WP-172).
- **A run's boundary is its own folders,** not the whole of a granted folder above them; each takes the trust of the deepest granted folder that holds it. A run folder no grant holds is not inside. WP-184's "for this run only" adds a `Grant` of its own.
- **The race.** `paths.open_checked` and `open_parent` walk a resolved path from `/` one part at a time with `O_NOFOLLOW`; a part that became a link fails with `PathChanged`. Left open: a folder moved during the walk; a hard link to a file outside (WP-174 may look at `st_nlink`); a mount made over a part; the trust level is the check's.
- **Left for WP-175:** a folder's secret variables in the keyring, and the deny-list of names. **Left for WP-183:** a notice when the list changes.
- Errors `FolderRefusedError` (-32070, `data.reason`) and `FolderNotFoundError` (-32071).

---

### WP-172. Policy for paths and commands

**Builds.**

- **`Risk` carries a path and a command.** "For this run" and the kept answers compare them: a yes to one folder's writes covers that folder's writes by the OS tools, and nothing else. **`once_per_run` no longer crosses tools:** an earlier yes covers a call only of the same source.
- **The folder's trust level** takes the place of `approval.write` for a file tool's call inside a granted folder, as the trust level does for an outside tool ([L5](../decisions/settings-storage.md#the-order-of-the-check)). Outside the folders, a call always asks.
- **Commands.** The command line is parsed into pieces: plain words joined by `&&`, `||`, `;` or `|` are checked piece by piece; a redirection, a substitution, an assignment or a here-document makes the whole one unknown command.
- **The blocked list** (shipped, not a setting): refused whatever else is true, a typed call included.
- **The unasked list** (shipped): a single plain command whose program only reads (`ls`, `cat`, `wc` and their like, each with its own check of options). `git` is not on it.
- **Prefix rules:** the executor passes the command's words to `matching`; "always" on a command's card writes a `command` rule for a prefix the card shows. Never offered for an interpreter or a shell (`bash -c`, `python`, `node -e`, `env`, `xargs`, `git` alone).
- **The order,** for a `shell` call: blocked; contained with the network off, run; else the unasked list; a prefix rule; `approval.execute`; ask, or refuse with nobody to ask.
- **A typed call** (decision 6) skips the asking for every class. `--yes` still never covers `execute`: it is for a run's calls, not a typed one.

**Reads.** [Approval](../os-agent-computer-tools-use.md#approval), [`approval_rules`](../storage-schema.md#approval_rules), [The answers permitted](../engine-protocol.md#the-answers-permitted), [WP-62](step-2.md#wp-62-the-policy-check), [WP-64](step-2.md#wp-64-asking), [WP-61](step-2.md#wp-61-rule-store-and-its-calls), [WP-155 as built](step-6.md#wp-155-policy-for-outside-tools).

**Touches.** `src/tools/types.py`, `policy.py`, `executor.py`, a new `src/tools/commands.py` (parsing and the lists), `src/rule_words.py`, `po/`. Tests: `tests/test_command_policy.py`, `test_policy.py`.

**Out of scope.** The tools themselves: the tests use the kit's `kit_write` and `kit_execute` with a path or a command.

**Done when.** A table of tests: each trust level, inside and outside; each kind of command line against each list; a prefix rule made, matched word by word, and never offered for an interpreter; a yes to a write not covering an outside tool's write; a typed call of each class.

**To settle.** The lists themselves, written out and reviewed by the lead line by line. They err toward asking.

**As built (2026-12-05, `a44f17d`).** Two fix rounds: the lead's line-by-line read of the lists, and a fresh reviewer.

- **`Risk`** gained `where` (a `paths.Where`), `command`, `contained`, `network`, and `ask_every`: asked every time, once or no, unless the call was typed. A tool sets it in `risk` or `confirm` (WP-173's secret file, WP-177's operand that leaves the folders). `always_ask` still beats a typed call (a private address); WP-179's push needs to say which it wants.
- **Sources.** A tool set knows each tool's source (`tureen`, `mcp<id>`, the kit's `kit`; WP-173 registers `os`). An answer kept before this change takes the source its tool has now and covers no call with a path or a command.
- **The lists** are in `src/tools/commands.py`: `BLOCKED` (with `DEVICE`, `FORK_BOMB`, seen through `WRAPPERS`, a shell's `-c`, `env -S`, `eval`, `find -exec`; out of depth is blocked), `READS` (the unasked list: a single plain command, operands and option values inside the folder, no `..`), `NO_PREFIX`. The module says what the blocked list cannot catch: it guards against accidents, and the sandbox is the boundary.
- **Settled toward asking.** No prefix is offered for a program that deletes, overwrites, moves, signals, transfers, extracts an archive or installs system packages (`rm`, `mv`, `cp`, `dd`, `kill`, `curl`, `tar`, `apt`…); nor for a program with subcommands unless a plain subcommand follows it (`make -j4 check` offers none; bare `make` offers `make`). A pipeline of unasked pieces is not a single command and asks. A rule-covered piece may not be fed by a pipe. A `tool` allow rule never covers a call that names a path. A command in a `read_only` folder with no sandbox, if not on the unasked list, asks every time.
- **A path's question** offers once, for this run, and no inside the folders; once and no outside. There is no path rule, so no always or never.
- **`--yes write`** lets a write in an `ask` folder run, as it lets an outside tool past its trust level (WP-155's order). A `read_only` folder still refuses.
- **A deny rule refuses a typed call,** as it did for tools; a deny `command` rule is matched through wrappers and by the program's name (`nice /usr/bin/npm publish`), the first 32 words.
- **A typed call is no longer asked about, whatever its class** (decision 6). `--yes` on `tools call` now changes nothing, and `--ask-window` matters only for an always-ask call; both options are kept. The terminal's approval tests ask from `tureen recipe run` with one `kit_write` step (`daemon_child.py --kit-preset`). The man page and `documentation/command-line.md` say the new rule.
- **For WP-177:** an unasked reader follows a link already in the folder (`cat link-out`); the `shell` tool resolves an unasked command's operands with `tools.paths` and sets `ask_every` where one lies outside, is protected or is a secret file.
- **Not built:** "the strictest folder named in the command applies" (the design page); a command has one folder, where it runs.

---

### WP-173. Reading tools

**Builds.** `src/tools/os.py`, source `os`: `ls{path, all}`, `find{path, name, type}`, `grep{pattern, paths, include, ignore_case}`, `read{path, offset, limit}`.

- **Limits** (**proposed**, not settings): `read` gives at most 500 lines or 32 KiB a call and says where the next range starts; `ls` and `find` 1,000 entries; `grep` 200 matching lines. Over a limit the result says so. A whole long result is kept as a `text` artifact that `read` pages by its handle.
- **`read` of an image** returns it as an image artifact. A file that is not text and not an image is described, not returned.
- **Secret patterns** (C9): a shipped list of name patterns (`.env`, key files, credential stores), which the user can add to. A `read` of a match always asks, and the question names the host the content would go to. `grep` and `find` list such a file's name and skip its content.
- **Text** is decoded as UTF-8 with replacement and cleaned as outside text before a model or a window sees it.
- **Not registered in any preset yet:** reachable only by a typed call and by tests, until WP-180.

**Reads.** [Tools, version 1](../os-agent-computer-tools-use.md#tools-version-1), [Lessons from other projects](../os-agent-computer-tools-use.md#lessons-from-other-projects), [D1](../experiments/d1/results.md), [WP-66](step-2.md#wp-66-artifacts-and-handles).

**Touches.** `src/tools/os.py` (new), `src/runtime.py`, `src/mcp/server.py` (the `os` source left out, with outside tools), `po/`. Tests: `tests/test_os_read.py`.

**Done when.** Tests in a temporary tree: each tool, each limit, a paged read, an image, a binary file, a secret-pattern file read (asks) and searched (skipped), a path outside (asks), a file with bad bytes. Tureen's MCP server lists none of them.

**To settle.** Whether `grep` and `find` are Tureen's own code or call a program. **Proposed:** own code, since a file tool starts no process (CF3).

**As built (2026-12-05, `5513a7d`).** Own code; no process.

- **Listed nowhere.** `ToolRegistry.listed()` leaves the `os` source out, and a chat, an agent run, a recipe and `tools/list` use it; so `tureen tools list` and completion do not show the four either. A typed call (`tool_run`) reaches any registered tool. Tureen's MCP server neither lists nor calls them, and a run of the `mcp` profile refuses them. **WP-180 and WP-184 teach `listed()` about the New Agent's preset.**
- **Secret patterns** are `os.SECRET_PATTERNS` (`.env`, `.env.*`, `*.env`, `.envrc`, SSH key names, `*.pem`, `*.key`, `*.p12`, `*.pfx`, `*.jks`, `*.keystore`, `*.kdbx`, `*.keyring`, `.netrc`, `.npmrc`, `.pypirc`, `.pgpass`, `.htpasswd`, `.git-credentials`, `credentials`, `credentials.json`, `secrets.*`, `.aws/credentials`, `.aws/config`, `.docker/config.json`, `.kube/config`, `.ssh/*`, `.gnupg/*`), with the user's in a new setting, `agent.guarded_files` (the name is the lead's, changed on 2026-12-05 from `agent.secret_patterns`: a setting's key is in every run's kept settings, and the leak tests forbid the word "secret" in any log; not yet on a Preferences page: WP-183). A match is by the end of the path, the resolved one and the one asked for.
- **The question for any read that names a path** says "What it holds will be sent to {model} on {host}" when the caller is known, not for secret files alone.
- **Walks** follow no link, list `.git` and do not enter it, and never enter Tureen's own folders. `grep` takes at most one path outside the folders a call.
- **`offset` counts lines from 1.** A `limit` over 500 is cut with a note. Lines are cut at 2,000 characters; `grep` shows 400 around a match. Over a limit the whole list (to 50,000 lines) is kept as `text#n`, and `read {"path": {"ref": "text#n"}}` pages it.
- **Control characters reach the model as U+FFFD** (the cleaner's), which `edit`'s matching must allow for (WP-174).
- **An image that `read` returns is kept as `image#n` and does not reach the model by itself:** the result tells the model to use `view_image` on the handle. Sending it straight is WP-180's to decide.
- **Left open on check-then-use for walks:** a hard link to a file outside; a folder moved during the walk; a mount below the folder; no time limit on a regular expression inside one line (lines are capped at 64 KiB).
- A missing path names up to three close names when its folder is inside the run's (D1).

---

### WP-174. Writing tools

**Builds.** `write{path, content}` and `edit{path, old_text, new_text}`.

- **`edit`'s matching ladder,** fixed: exact; then blank lines at the ends ignored; then a uniform shift of indentation. Missing or found twice fails. A failure's words give the nearest real lines and say how to fix it. After three failures on one edit in a run, the run stops and asks.
- **The result** is the diff, or its counts of lines when it is long, with the whole diff kept as an artifact.
- **Before the question:** a `write` that shrinks a file sharply says so; an `edit` that only deletes is flagged. The question carries the diff, for WP-182's card.
- **The old content is kept** before each change, with the run. **Proposed:** a table `file_changes` (run, call, path, the content before or "did not exist", a hash of the content after), the content stored beside artifacts. **Revert** puts one file back; **Revert all** puts a run's files back, last first. A file changed since by something else is not reverted without being told so.
- **Writing** is to a temporary file in the same folder, then a rename, keeping the file's mode. A link is never written through to outside the folders.
- **Calls that touch the same file run one after another.**

**Reads.** [Edit format](../os-agent-computer-tools-use.md#edit-format) with what was measured, [Undo](../os-agent-computer-tools-use.md#undo), [D1](../experiments/d1/results.md).

**Touches.** `src/tools/os.py`, a new `src/file_changes.py`, `src/database.py` (a migration), engine calls to revert (**proposed:** `changes/list`, `changes/revert`), `po/`. Tests: `tests/test_os_write.py`.

**Done when.** Tests: each rung of the ladder and each failure; a new file, a replaced file, a shrunk file; `.git` refused; a `read_only` folder refused; revert of one and of all; revert refused for a file changed since; two edits of one file in one turn applied in order.

**To settle.** How long kept content lives. **Proposed:** as long as its run's session, and swept with it.

**As built (2026-12-05, `7989af6`).** One fix round after a fresh reviewer. The tools are in `src/tools/os_write.py`, the shared file helpers in `files.py`, the store in `src/file_changes.py` (schema version 26), the calls in `src/engine/changes.py`.

- **The question's diff** comes through a new hook, `Tool.preview(args, ctx, risk)`, which the executor calls only while it builds a question (`confirm` runs only for calls already allowed). Its facts are under `change`: `created`, `diff` (cut to 120 lines or 8 KiB), `cut`, `lines`, `added`, `removed`, `warnings` (`shrinks`, `onlyDeletes`, `hardLinks`, `binary`), `hidden` (`secret`, `tooLarge`), or `failed`. **The preview keeps nothing:** a diff kept before the answer could be read by its handle after a no. The whole diff is the result's artifact, after the change.
- **Secret files (C9) hold for writing too:** asked every time, and the result, the preview and a failure give counts only. The question says the change comes from the model on its host and that the file's content is not sent to it.
- **A link that leads out of the run's folders is refused,** typed or not, in words that name where it leads. A plain path outside asks every time; a link that stays inside is written at its target.
- **The ladder** (`os_write.matched(text, old_text, new_text) -> Edited`, `EditFailed(words, kind)`; WP-181 calls it): exact; the blank lines at the ends left out, on whole lines only; a uniform shift of indentation, which `new_text` takes against `old_text`'s own (tabs against spaces, or a shift below nothing, does not apply). "Twice" is found on every rung.
- **Bytes.** `edit` needs strict UTF-8 and changes nothing outside the match; a file whose every line ends CRLF is matched as LF and written back as CRLF; U+FFFD in `old_text` is refused in words. A file over 16 MiB is not changed. Past 20,000 lines or 2 MiB no diff is made, only counts.
- **Three failures** are the existing limit question (`edit_failures`, with the path), so the run stops before the model's next request. Only failures of matching count, and a success on the file sets its count back.
- **Shrink:** the old file had 20 lines or more and the new has under half its lines or bytes.
- **A hard-linked file** is replaced by the rename, so its other names keep the old content; the question and the result say so.
- **Revert** is a window's call alone (`changes/revert`, WINDOW; `changes/list`, READ). **The protocol page proposes "or from a command for a command's session": not built; WP-184 may bring it to the user.** Reverting one change puts back the later changes of that file in the run with it. Without `force`, a file changed since stops the whole revert and is named. A file the run made is removed only while it still holds what was written. A revert checks `.git`, Tureen's own folders and links again, and not the folder's present trust level or grant.
- **Order.** Calls of one reply on the same file run in order; across runs a lock for each resolved path. A second asked edit's preview may be stale, and a `read` in the same reply as an asked edit of the file may see the old content.
- **Storage writes by a tool are guarded** (`writer.write_guarded`): a failing job no longer stops the app's writer. Step 6's `app_context` had the same fault and uses it now. `Engine.write` keeps its own copy.
- **Left open:** folders `write` made are not removed by a revert; a command's changes are not tracked; a crash between the temporary file and the rename leaves `.name.xxxxxxxx.tureen`, which nothing sweeps; owner, extended attributes and ACLs are not carried over; `changes/revert` sends no notice to windows (WP-182).

---

### WP-175. The command runner

**Builds.** `src/tools/runner.py`: what every form of running a command shares.

- **Starting** through `reaper.spawn`, with an argument list, `cwd` set for that call, no terminal and no input.
- **Reading** both streams with the runner's own threads, as the MCP client does; never `communicate()`.
- **The time limit:** `agent.command_seconds` (120) unless the call asks for longer, up to `agent.command_seconds_max` (3600). At the limit the command is ended and the result says so.
- **Cancel and the ending:** `reaper.end`, with short stages (**proposed:** 2 seconds each). The ending goes on by itself if the executor has already given the call up. Children left behind are recorded, as step 6 does.
- **The output:** the model gets the exit code and the tail (**proposed:** the last 200 lines or 16 KiB); the whole is kept as a `text` artifact, up to 8 MiB, cut in the middle beyond that. While the command runs, the latest tail goes to the run as an activity that replaces the last one, at most twice a second.
- **The environment** (C35, **proposed** name by name): `PATH` from the daemon's own; `HOME`, `USER`, `LOGNAME`; `LANG=C.UTF-8`; `TERM=dumb`, `PAGER=cat`, `NO_COLOR=1`, `GIT_EDITOR=true`; then the folder's own variables, secret ones from the keyring. Names on step 6's deny-list are refused for a folder as for a server.
- **Secret values** of the folder are replaced in output before it is kept or shown.
- **One command at a time in a working folder.**
- **The plain form:** the command itself, through `sh -c`. Here it is reachable only by tests.

**Reads.** [Commands](../os-agent-computer-tools-use.md#commands), [PM3](../decisions/process-model.md#pm3-rules-for-engines-side-by-side), [WP-151 as built](step-6.md#wp-151-a-connection-over-stdio).

**Touches.** `src/tools/runner.py` (new), `src/engine/reaper.py` only if `end`'s stages need a parameter, `src/settings_registry.py`. Tests: `tests/test_runner.py`, with a script like `tests/mcp_server_script.py` that can hang, ignore SIGTERM and start a child.

**Done when.** Tests: output on both streams, a long output cut and kept, bad bytes, the time limit, a cancel, a command that ignores SIGTERM, a child left behind and reported, the environment held to the list, a secret replaced. `test_architecture.py` still finds one spawner and one signal.

**As built (2026-12-05, `7f5ec06`).** One fix round after a fresh reviewer. Nothing reaches the runner but tests until WP-177.

- **The interface** (`src/tools/runner.py`): `Form(front, where)` (`PLAIN` is `/bin/sh -c`, "on this computer, not contained"); `run(command, folder, *, cwd=None, form, seconds, variables, hidden, cancel, progress, store) -> Ran`, or `NotRun(words, reason)` (`busy`, `stopped`, `unread`, `unfit`, `unstarted`); `limit(settings, asked)`; `environment(folder_row, secrets) -> (variables, hidden values)`. `folder` is the working folder and the lock's key; `cwd` is where the command starts, and WP-177 checks that it lies inside.
- **A command has a session of its own** (`start_new_session`), as an outside server has. **The lead's first brief said otherwise and was wrong:** in the daemon's group, a command that itself ran `kill 0` would have ended the daemon. Tureen still signals one PID.
- **Streams** are merged into one pipe, in arrival order, and the result says they are not told apart.
- **The ending:** standard input is `/dev/null`, so the first stage waits for nothing; then 2 seconds on SIGTERM and 2 on SIGKILL. A call returns within its limit plus those, a 1 second drain of output a child still holds, and one look.
- **The time limit counts from the start.** The wait for a busy folder is bounded separately by the same number, then `busy`. A call that asks for less than the setting is not given less.
- **The activity** is the last 20 lines or 1 KiB, twice a second for 10 seconds and then every 5: at most about 740 KiB in the run's log for an hour. Every activity is a kept event; **an event that is passed on and not kept would need a new mechanism (left for WP-182 to weigh).** Only a tool of source `os` may send `output`; an outside server's progress passes `progress`, `total` and `message` alone.
- **Secrets** are replaced as `[hidden]` on the raw bytes, with the end of each read held back so that a split value is caught. A secret value must be 4 bytes or more on one line, refused otherwise at `folders/add|update`.
- **A folder's secret values** follow the servers' way (`credentials.FOLDER_SCHEMA`), but the row is written first, since its id comes from the row, and removed if the keyring refuses. `folders/remove` clears every entry of the id, but asks the keyring only when the row marks a secret: **`test_own_calls` runs with the real credential store, so clearing on every remove would reach the desktop keyring from a test. Giving that test in-memory keys is owed.**
- **The environment is checked again as it is read:** a denied name, a bad name or a value that is not text is `unfit`, in words. A folder may set `PATH`, `HOME` and the rest of the fixed list. **Step 6's deny-list holds no `GIT_*` names: WP-178 must not give a folder's environment to the git tool, or must add them.**
- **Children left behind** are those seen under the command at a look (every 50 ms) and still alive, by start time; a grandchild, or a child born and orphaned between looks, is not named. Needs `/proc/<pid>/task/<pid>/children`.
- **Not closed:** a child that outlasts SIGKILL (step 6's `stuck`) is let go; in an engine embedded in a process with a terminal a command could still open `/dev/tty` only if that terminal were its session's, which a new session rules out.

---

### WP-176. The bubblewrap profile

**Builds.** The contained runner, natively.

- **The command line,** in D2's order: the root read-only; private `/dev`, `/proc`, `/tmp`, `/run` and home; each granted folder bound (read-only for a `read_only` folder); the protected paths bound read-only over them (`.git`, Tureen's settings); Tureen's data hidden always; `/var/snap` hidden; the confirmed bind-backs read-only; user, PID, IPC and (unless the folder's network is on) network unshared; a new session; dies with its parent; no capabilities. Only `/usr/bin/bwrap`, never a shipped copy.
- **Hard links** (C33): folders that hold files with links out are found and merged upward to about 100 read-only binds; over the ceiling the folder is refused for commands, in words.
- **Bind-backs** (C32): a shipped table of toolchains and where each keeps its files in the home folder. A suggestion is kept until the user confirms it (WP-183).
- **The network on:** `/etc/resolv.conf`'s target bound. Landlock is put under bwrap where the kernel has ABI 9; where it has not, the folder's switch and every card say that local services are reachable. **Proposed:** the detection and the words are built here; the Landlock rules themselves are built only if a kernel that has them can be had to test on, and are otherwise [left open](#left-open).
- **The start-up check** of WP-170 decides the mode when the daemon starts: contained, or "ask by rule" with the reason. `agent.contain` off chooses "ask by rule" and says so.
- **The ending** is `reaper.end` on bwrap's one PID, which takes everything inside.

**Reads.** [What was measured about the sandbox](../os-agent-computer-tools-use.md#what-was-measured-about-the-sandbox), [Every build and mode](../decisions/containment-and-flatpak.md#every-build-and-mode-as-decided), [Decided on 2026-11-28](../decisions/containment-and-flatpak.md#decided-on-2026-11-28-after-d15), [D2](../experiments/d2/results.md), [D15](../experiments/d15/results.md), [What was measured about Landlock](../os-agent-computer-tools-use.md#what-was-measured-about-landlock).

**Touches.** A new `src/tools/contain.py`, `src/tools/runner.py`, `src/daemon.py` or `runtime.py` (the check at start), `src/settings_registry.py` (`agent.contain`, `agent.hide_home`). Tests: `tests/test_contain.py` (arguments, everywhere) and `tests/test_contain_real.py` (the real sandbox, where it starts).

**Done when.** The arguments are tested for each kind of folder and switch. Where the sandbox starts: a command cannot read the home folder, cannot write outside its folder, cannot write `.git`, cannot reach the network, cannot see Tureen's data or the session bus; with the network on it can; a command that starts children is ended whole by one signal; the ceiling refuses in words.

**To settle.** The bind-back table's first contents. **Proposed:** few, each one read by the lead, and none that holds credentials.

**As built (2026-12-05, `d134ec5`).** One fix round after a fresh reviewer, which found three ways out; all closed.

- **The interface** (`src/tools/contain.py`): `Call(folders, home, cwd, network, hide_home, binds)`; `form(call) -> runner.Form`, or `Refused(words, reason, sentence)`; `arguments(call, found)` (pure); `scan(folders)`; `decide(enabled, …) -> Check`; `hides_home(settings)`; `local_services()`; `suggest(folder, home, confirmed)`. WP-177 reads `engine.containment` (None until decided, and in an engine with no daemon: **never to be taken as contained**) and the global `agent.hide_home`, never a request's.
- **The order:** the tmpfs mounts (`/tmp`, `/run`, home when hidden, `/var/snap`); `resolv.conf`'s target with the network on; confirmed bind-backs; the grants, shallow first; the merged hard-link folders, every `.git` and `/dev/null` over every Unix socket, read-only; a tmpfs on each of Tureen's own folders; the namespaces and flags.
- **Tureen's own folders are all hidden by tmpfs,** the settings folder too, where this page said "bound read-only". Stricter, and nothing is lost.
- **Commands are refused, in words, for a run whose folder:** is or holds `/tmp`, `/run`, `/proc`, `/dev`, `/sys` or `/var/snap`, or lies in `/proc`, `/dev`, `/sys` or `/run` (binding it would bring back what is hidden: a socket connects on a read-only mount); is or lies in a `.git`; is writable and holds one of Tureen's own folders (**so a writable grant of the home folder, `~/.local` or `~/.config` runs no commands;** read-only it does); cannot be listed; passes the walk's bounds; has links out in more places than 100 binds cover; or is no longer the folder granted. A folder inside `/tmp` or `/var/tmp` is allowed.
- **Paths are protected by name, and a command can rename a folder above a mount point (D15).** So just before the arguments are built every bound path is opened part by part with no link followed; a link in its place refuses the run. What stays open is the moment between that check and bubblewrap's mounts, which another run in the same folders could use.
- **The walk** runs before every command, with no cache (a link made from outside changes nothing a cache could key on): every writable folder, for `.git`, hard links and sockets; read-only grants and bind-backs for sockets. **Bounds: 200,000 entries or 10 seconds, then the folder is refused for commands.** About 6 µs a file warm (D15): a second for 150,000 files. A tree near the time bound may be refused cold and accepted warm.
- **`.git`:** every one at any depth, a `.git` file's `gitdir:` target, a `.git` link's target. The link itself is not protected, and a command can replace a nested repository by renaming its parent: **WP-178's git tool must pin its folders and refuse a repository it did not expect.**
- **Bind-backs** (`BIND_BACKS`, read by the lead): `~/.rustup`, `~/.cargo/bin`, `~/.nvm/versions`, `~/.pyenv`, `~/go/pkg/mod`, `~/.deno/bin`, each suggested by a marker file and bound read-only once confirmed. A confirmed one is a row of `agent_folder_binds`; a suggestion has no row. A bind must lie inside the home folder and outside Tureen's own. **Not measured: whether cargo or go work with them read-only. A "declined" state would need a column (WP-183).**
- **`agent.hide_home` off** leaves the home folder readable, read-only, with no bind-backs; its words say that keys and passwords there can be read and, with the network on, sent out.
- **The mode** is decided once as the daemon starts (bounded at about 8 seconds) and again when `agent.contain` changes; `folders/list` carries `containment` (`mode`, `cause`, `sentence`, `landlock`). In the Flatpak it is `no_shell` whatever the setting.
- **Landlock: this page was wrong (found 2026-12-05).** It says "where the kernel has ABI 9". D15 closed both network-on gaps under bwrap on this machine's ABI 8: abstract sockets are ABI 6 and TCP rules ABI 4; ABI 9 is C37's need, for "ask by rule". The rules are not built: detection (`landlock_create_ruleset`'s version query) and the words only, and the words say local services and the local network are reachable on every kernel. **Brought to the user: whether the rules become a package of this step.**
- **Visible read-only and not closed:** `/media`, `/mnt`, other users' homes as permissions allow, `/etc`.
- **The real tests** (`tests/test_contain_real.py`, 14) skip in a Flatpak, so under `flatpak build`; they run on the host and in CI's `core` job.

---

### WP-177. The shell tool

**Builds.** `shell{command, timeout}` on the runner.

- **Its risk** says contained or not, the folder, and whether the network is on; policy does the rest (WP-172).
- **Where it runs** is in the question and in the result, in words (CF6): "in a sandbox with no network", "in a sandbox with the network on", "on this computer, not contained".
- **Not contained:** the card and the record say a command may not be fully stoppable (decision 3).
- **No working folder, no command:** refused in words.
- **A `git` command that would change the repository** is refused with words that name the git tool, once that exists (WP-178); until then `.git` is simply read-only and the failure is git's own.

**Reads.** [CF6](../decisions/containment-and-flatpak.md#cf6-what-the-user-is-told), [Containment and approval](../os-agent-computer-tools-use.md#containment-and-approval).

**Touches.** `src/tools/os.py`, `po/`. Tests: `tests/test_os_shell.py`.

**Done when.** Through the engine, with a scripted run: a contained command runs unasked; with the network on it asks; in "ask by rule" a listed command runs, a prefix rule covers one, another asks, a blocked one is refused; a typed call runs unasked and contained.

**As built (2026-12-05, `338e6e9`).** Reviewed by the lead (size M).

- **The tool** is `src/tools/os_shell.py` (`Shell`, `shell_tools(containment, folders, settings, secrets, hosts)`), registered beside the other `os` tools and unlisted like them.
- **The mode** is read from `Engine.containment` at the check and again at the run; a mode that changed between is refused. `None` (no daemon decided), `no_shell` and an unknown mode refuse in words.
- **The working folder** must be a granted folder. `agent.hide_home` is read from the global layers as the command starts; a request cannot set it.
- **Not contained, the network counts as on,** and a line with an operand outside the run's folders, in `.git`, in Tureen's own folders, matching a secret pattern, or that cannot be checked (`~user`, an option word holding a path without `=`) asks every time, in words that name it. Operands seen: every word after the program in each piece, the value after `=` in an option, `~` and `~/x`.
- **A typed call may name its folders:** the `tool` record takes `folder` and `allowedFolders` (`src/engine/records.py`). The command line's `--folder` is still WP-184's.
- **A non-zero exit is an error result** (codes `exit`, `timed_out`, `cancelled`, `unwatched`, `uncontainable`, a `NotRun` reason); the model sees the code and the tail either way. The result's facts (`where`, `contained`, `network`, `exitCode`, `signal`, `timedOut`, `cancelled`, `stoppable`, `left`, `seconds`, `outputBytes`) go in its metadata through a new `ToolResult.facts`.
- **The question** carries `where` and `stoppable`, and its words say where the command would run.
- **`--die-with-parent`:** the executor's tool thread starts bwrap and waits in the runner until the command has ended, also after the executor gave the call up, so the thread outlives the command.
- **Open, for the stop:** a CONTAINED command may read a file that matches a secret pattern in its folder (`cat .env`) unasked, and its output goes to the model; C9 asks only for `read`, `grep`, `write` and `edit`, and for a command that is not contained. Parsing cannot close it (`cat .e*`).
- **The engine-level real-sandbox class** (`test_os_shell.RealSandboxTests`) runs only in CI; on this machine the real path is shown by `test_contain_real.ShellToolTests`, with no engine.

---

### Stop and look

The lead runs, through the real launcher and a test daemon with its own data folder, in a scratch folder it made: typed `ls`, `read`, `write`, `edit` and `shell` calls with `--folder` (the option's first form may be a test hook until WP-184); a command that tries to leave the folder; a command stopped at its limit. It checks the scratch folder, the record, and that nothing is left running. What it finds is written into this page before WP-178.

**What the lead found (2026-12-05, on `338e6e9`).** The walk is `walk.py`, kept in the session's scratch folder and not in the tree. It built the launcher from `tureen.in` as `test_cli` does, started `tureen daemon` on the host's Python 3.14 (with `sqlite_vec` taken from the build tree's packages by `PYTHONPATH`, nothing installed) with home, data, settings and runtime folders of its own under the scratch folder and no session bus, granted one scratch folder as a window, and made typed calls with `tureen tools call NAME --args JSON --json`. `--folder` was a test hook: the launcher's copy put `folder` into the typed record.

| Call | What happened |
| --- | --- |
| The daemon's start | `Commands: contained (Landlock ABI 8)` in its log; `folders/list` answered `containment.mode` `contained`. |
| `ls .`, `read notes.txt` | Ran unasked, exit 0. |
| `write made.txt`, `edit notes.txt` | Ran unasked; the files are as asked (`one`, `TWO`, `three`). |
| `shell "echo hi; pwd; id -u"` | Exit 0, in the working folder. |
| `shell` listing the stand-in home and reading its marker | The home folder is empty inside (`0`); the marker is "No such file or directory". |
| `shell "touch <scratch>/outside/made-outside.txt"` | Refused by the sandbox; the outside folder holds only what it held. |
| `shell "echo x >> .git/config"` | "Read-only file system"; the file is unchanged. |
| `shell "echo started; sleep 20; echo never"`, with `agent.command_seconds` 3 | "It was stopped at its time limit of 3 seconds (it ended on SIGTERM)", after 3.0 seconds, with `started` as its output. No `sleep` was left. |
| `shell` with no folder | "A command runs in the run's working folder, and this run has none, so no command can run." |
| `read` of a file outside the folders | Ran unasked: a typed call is the approval (decision 6). |

Afterwards: the scratch folder held `.git`, `made.txt` and `notes.txt`; the daemon ended by itself once nobody was attached (exit 0); `ps` showed no process of the walk.

**Noted, none a fault.**

- With `--json` a typed call prints the whole event stream, the run's kept settings in it; a failed command's words also go to standard error after `tureen:`. WP-184 decides what a plain `tureen run --folder` prints.
- Each typed call is a run and a session of its own, so the scratch database held eleven sessions after eleven calls.
- A write outside the sandbox under `/tmp` fails as "No such file or directory", since `/tmp` is private, where one under another root fails as "Read-only file system". The model may read the first as a typing mistake.
- The real launcher cannot be walked inside `flatpak build` for commands (the mode there is `no_shell`), and the host needs the build tree's `sqlite_vec`: this walk is the only local proof of the whole path, with CI's `test_os_shell.RealSandboxTests`.
- **Open, brought to the user:** the Landlock rules under bwrap (see WP-176 as built), and a contained command reading a secret-pattern file unasked (see WP-177 as built).

---

### WP-178. The git tool, local work

**Builds.** `git{operation, …}`: `status`, `diff`, `log`, `show` (reading); `add`, `commit`, `branch`, `switch`, `restore`, `stash` (changing).

- **Outside the sandbox,** by its own runner: the host's `git`, with `GIT_DIR`, `GIT_COMMON_DIR` and `GIT_WORK_TREE` pinned to the working folder's repository, hooks off, the file-system monitor off, no pager, no editor, submodules not entered, the user's global and system configuration not read. The options are [D15's list](../decisions/containment-and-flatpak.md#decided-on-2026-11-28-after-d15).
- **Arguments are built by Tureen** from the operation's own fields. The model never writes a git command line; a value that begins with `-` is refused.
- **Who the commit is by:** the repository's own `user.name` and `user.email`. With none, the tool fails in words and does not invent one.
- **A nested repository** the folder did not have when it was granted is refused.
- **After each contained command,** a check: a new `commondir`, new entries in `.git`, a new submodule, a rebase left pending. What is found is said in the command's result and the tool refuses until the user has looked. `rebase --continue` is never run.
- **Asking:** reading runs; changing is a write to the folder.
- **In `shell`:** a command that would change the repository is refused with words that name this tool.

**Reads.** [What D15 found](../decisions/containment-and-flatpak.md#what-d15-found), [D15](../experiments/d15/results.md).

**Touches.** A new `src/tools/git.py`, `src/tools/runner.py`, `src/tools/commands.py`, `po/`. Tests: `tests/test_os_git.py`, in repositories the test made.

**Done when.** Each operation in a made repository; a hook that would have run does not; a planted nested repository is refused; each of D15's plants that the hardening closes is tried and closed, and the two it leaves are written down; a value beginning with `-` is refused.

**To settle.** How the repository's own configuration is trusted, since it too can name programs (`core.fsmonitor`, filters, `diff` drivers). The package lists what it overrides and what is left.

**As built (2026-12-05, `fe09199`).** One fix round after a fresh reviewer.

- **The tool** is `src/tools/git.py`, unlisted like the other `os` tools. Fields by operation: `status` none; `diff` `paths`, `staged`; `log` `count` (20, at most 200), `ref`, `paths`; `show` `ref`, `paths`; `add` `paths`; `commit` `message`; `branch` `name` (none lists; no delete); `switch` `name`, `create`; `restore` `paths`, `staged` (from the index or HEAD alone); `stash` `action` (`push`, `list`, `pop`, `apply`), `message`. A field an operation does not take is refused.
- **How git starts:** the first `git` on the daemon's `PATH`, by its real path, as an argument list through `runner.run(argv=…)` with no shell. **Refused when it lies in any folder of the store that is not read-only, a folder of the run, or Tureen's own** (another run's command could have planted it), and when its version is below **2.36** (older git ignores some overrides). Git's `PATH` holds absolute entries outside those folders only.
- **Pinned and off:** `GIT_DIR`, `GIT_COMMON_DIR`, `GIT_WORK_TREE`; `GIT_CONFIG_GLOBAL=/dev/null`, `GIT_CONFIG_NOSYSTEM=1`, `GIT_TERMINAL_PROMPT=0`, `GIT_OPTIONAL_LOCKS=0`, `GIT_NO_LAZY_FETCH=1`, `GIT_ATTR_NOSYSTEM=1`; D15's set (`core.hooksPath=/dev/null`, `core.fsmonitor=false`, `core.pager=cat`, `core.editor=true`, `diff.ignoreSubmodules=all`, `submodule.recurse=false`), and added: `sequence.editor`, `core.attributesFile=/dev/null`, signing and signature checks off, `protocol.allow=never`, an empty `credential.helper`, `gc.auto=0`, `maintenance.auto=false`, `user.useConfigOnly=true`, `safe.bareRepository=explicit`, `--no-ext-diff --no-textconv`, `--no-verify --no-gpg-sign`, a fixed `--format` wherever commits are printed. A folder's own variables are not given to git.
- **The repository's own configuration** is listed before every operation (`config --list -z --no-includes`) and the call **refused, naming the key,** for `include.path`, `includeIf.*.path`, `filter.*.clean|smudge|process`, `diff.*.command|textconv`, `merge.*.driver`, `hook.*`, `protocol.*.allow`. Left, since no operation reaches them: `alias.*`, `gpg.*program`, `trailer.*`, the transport keys.
- **Not read: the user's global configuration.** So an ignore file named there by `core.excludesFile` is not honoured (`~/.config/git/ignore` is), and filters set up there (git-lfs) are unknown: **where a `.gitattributes` names a `filter=`, `add`, `commit`, `switch`, `restore` and `stash` are refused in words.**
- **The record:** `agent_folders.repositories` (every `.git` entry and bare repository the folder held when granted) and `git_held` (what the after-command check found), **schema version 27**. `folders/add` takes the record; `folders/update {repositories: "rescan"}`, a window's call, takes it again and clears the hold. **A folder granted before this has no record and the tool refuses there until a window rescans: WP-183 builds the button.** The tool acts only on `<working>/.git`, a real folder, and refuses a repository not in the record, a `commondir`, or an operation left pending (rebase, merge, cherry-pick, revert, bisect), which it never continues.
- **After each command** (`git.Watch`, contained or not), every folder of the run is looked at: `.git` another folder or kind, a `commondir`, entries git does not make, new `modules/` or `worktrees/`, a changed `.gitmodules`, a rebase left, a new repository. It is said in the result and held. A walk refused for size or time holds nothing. **This is a second walk on every command.**
- **Secrets (C9):** files matching the patterns are left out of `add`, `diff` and `show` unless named, and one named asks every time; `show` and `log` take a commit only.
- **Decided by the lead beyond this page's words:** a working-tree `restore` asks every time (`Risk.ask_words`), since it discards work no revert brings back; `restore`, `switch` and `stash pop|apply` say so in their results.
- **In `shell`:** git runs only as `status`, `diff`, `log`, `show`, `rev-parse`, `ls-files`, `ls-tree`, `cat-file`, `rev-list`, `shortlog`, `grep`, `blame`, `describe`, `branch` listing, `version`, without `-c`, `-C`, `--git-dir`, `--work-tree`, `--exec-path`, `--output`, `--ext-diff`, `--textconv`, `--no-index`, `--contents`; every other git line is refused, a redirected one too. A line that reaches git by a variable or a script is not seen: inside the sandbox it fails on the read-only `.git`, and not contained it was asked about.
- **D15's plants:** closed with a control that shows each one running under plain git: hooks, `core.hooksPath` into the tree (m16), `core.fsmonitor`, `diff.external`, a filter, a textconv, `config.worktree` (m02, m06), `.git/modules` (m07, m08, m10, m24), a bare repository (m22), a made worktree (m26), `commondir` (m03), a renamed `.git` (d05), includes (m15), `ext::` (m19). **The two left: m13,** a program in the work tree that configuration names, which a git the user types still runs; **m20,** a pending rebase whose list has `exec` lines, which `git rebase --continue` typed by the user would run. Also left: a command run outside the sandbox between the tool's own git runs; a secret file whose name holds a control character.

---

### WP-179. Git fetch and push

**Builds.** `fetch`, `pull` (fast-forward only) and `push`.

- **`push` asks every time.** No rule, no "for this run", no `--yes` covers it. The question names the remote's address as git resolves it, the branch, and how many commits. A forced push, a push of tags, and a push to a remote added in this run are refused.
- **`fetch` and `pull`** are `network`.
- **A typed call** (decision 6) skips the question for these too.

**Reads.** Decision 5 and what follows from it.

**Settled by the user on 2026-12-05: the SSH agent's socket and nothing else.** What was asked: Credentials. The tool does not read the user's global configuration, where credential helpers, `url.insteadOf` and signing usually are. The choices: pass the SSH agent's socket and nothing else; read a named few keys of the global configuration; or run these three operations with the user's configuration and hooks still off. Each lets a different thing run. The lead writes the three down with what each exposes and asks.

**Done when.** Against a bare repository the test made on disk: fetch, a fast-forward pull, a pull that is not fast-forward (refused), a push asked about and answered, a forced push refused. No test names a remote on the network.

**As built (2026-12-06, `0b77160`).** One builder, a fresh reviewer (the lead's choice for an M package that reaches the network), one fix round.

- **Credentials:** over SSH git gets `SSH_AUTH_SOCK` (the daemon's, when it names a real socket) and Tureen's own `GIT_SSH_COMMAND`: the host's `ssh`, `-F /dev/null`, `BatchMode`, `StrictHostKeyChecking=yes` with the user's `known_hosts` by absolute path, `IdentityAgent` the socket, no identity file, proxy, forwarding or control path. **The user's `~/.ssh/config` is not read** (the lead's reading of "nothing else": it can name programs), so host aliases there do not work. With no socket an SSH remote is refused before git starts.
- **Over https,** fetch and pull only: git's `HOME` is an empty folder made for the call (no `.netrc`), no proxy, cookies or redirects, and any user part in the address is refused. A push over https is refused.
- **Push** is `Risk(NETWORK, ask_every=True)`; a push whose preview cannot work out address, branch, count and head is refused, not asked; **what runs is compared with the facts that were answered** (`ToolContext.answered`), and a difference refuses. The refspec is `refs/heads/B:refs/heads/B` of the current branch. Refused: `force`, `forceWithLease`, `+`, a `:` in the branch, `tags`, `remote.*.mirror`.
- **Pull** is a fetch, then `merge --ff-only` of `refs/remotes/R/<branch>`; it is `WRITE` in its folder and reaches the network (`Risk.reaches`), so a fetch's answer does not cover it. The fetched tree is checked for `filter=` and for a bare repository's shape before the merge (a commented `filter=` line refuses too).
- **Fetch** carries `where`, so its question offers once, for this run or no and writes no rule. It passes Tureen's refspec `+refs/heads/*:refs/remotes/R/*`, `--no-tags`, `--no-prune`, `--refmap=`, no FETCH_HEAD.
- **"A remote added in this run":** `repositories` now holds `{paths, remotes}`, the remotes as hashes of every `remote.*` key and `url.*.insteadOf|pushInsteadOf`, read when the folder is granted or looked at again (one git start a repository, 10 s each, 30 s in all; not read is `None`, which refuses). No schema version. The folder's record gained `remotes`, and **Look Again asks whenever a repository has remotes,** lists them, and says they become the ones these operations may use.
- **A remote that is a folder** must lie in the run's folders as a recorded repository. Git drops its pinned options for the helper it starts there, so **Tureen passes its own `--upload-pack` and `--receive-pack`** (its git, hooks off, `core.alternateRefsCommand=`): the page said never to pass them. Refused: a `.git` inside it, a worktree configuration, `commondir`, alternates, reftable, a held folder, a push into a read-only folder or a repository that is not bare. Proved by controls: plain git follows a planted `.git` file in a bare repository, and runs `core.alternateRefsCommand` at a push.
- **A recorded bare repository is protected as a `.git` is** (`Grant.bare`): the file tools refuse it, contained commands have it read-only, `Watch` looks at it. The after-command check now also holds a changed `.git/config` and any change under `hooks/` or `info/`.
- **One lock** for an operation: `runner.turns` holds the working folder's, the remote's folder's and the remote's turns in sorted order; the turns are reentrant.
- **An address** whose host or user holds anything outside `[A-Za-z0-9._-]` (or an IPv6 literal and a port) is refused; a user part is shown as `…`.
- **Left:** `folders/list` starts git once for each repository whose configuration changed, 5 s each, with no bound in all.

---

### WP-180. The New Agent

**Builds.**

- **The preset `agent`,** beside Conductor: its sources are `tureen` and `os`. The session kind stays `agent`. "New Agent" joins the section's menu.
- **The `os` source is on nowhere else.** Conductor does not list it. A chat does not list it. Tureen's MCP server never offers it. `--tools all` in a Conductor run does not reach it.
- **A New Agent run needs a working folder;** without one, Run is off and says why.
- **The system prompt** gains the folder's rules: the working folder, what is granted, how to read before editing, that commands have no terminal and no network unless said, that git goes through the git tool. About 300 tokens, with the edit format's own part.
- **Sub-agents** get the OS tools only where the orchestrator's run has them, and the same folders.

**Reads.** [The decision](../decisions/sections-names-and-tools.md#the-decision), [WP-102](step-4.md#wp-102-the-session-and-its-tool-set), [WP-103](step-4.md#wp-103-the-agents-section-and-its-tab), [Small models](../os-agent-computer-tools-use.md#small-models), step 4's [left open](step-4.md#left-open) row 2.

**Touches.** `src/agent/presets.py`, `loop.py`, `src/engine/tools.py`, `src/chat_run.py`, `src/mcp/server.py`, `src/widgets/agent_view.py` (the menu and the folder's place, filled by WP-183), `po/`.

**Done when.** A scripted New Agent run reads, edits and runs a command in a scratch folder. A Conductor run, a chat and an MCP client are each shown to have none of the `os` tools. A run with no folder does not start.

**As built (2026-12-05, `6f45d76`).** Reviewed by the lead (size M).

- **The rule:** a source in `registry.NAMED_ONLY` (`os` alone) is listed only for a caller that names it, and only the preset `agent` (`presets.AGENT`, sources `tureen` and `os`) does. `UNLISTED` is gone. `tools/list` with `preset` or a session's `contextId` lists by that preset's sources, for the window; with neither it shows no `os` tool.
- **A New Agent run** is refused in words unless its `folder` is absolute and held by a granted folder (`loop.refuse`). Further `allowedFolders` that are not granted are simply outside, and asked about.
- **The prompt's folder part** (`loop.folder_rules(folders, mode, edit=EDIT_FORMAT)`) sits between the roles and the editable part; about 270 tokens. `EDIT_FORMAT` is WP-181's hook. It says "keys or passwords" where the settings say "secrets".
- **Where there is no shell** (the mode is `None` or `no_shell`) the `shell` tool is not offered at all and the prompt says so.
- **The window:** "New Agent" in the main menu after "New Conductor" (`win.new_agent`), and in a New Agent tab a "Working Folder" drop-down of the granted folders, read once as the tab opens, with Run off and a line that says why while none is chosen or none is granted. **WP-183 replaces the drop-down with the picker and must re-read the list when it changes. Nothing in the window can grant a folder until then.**
- **Images:** `read` keeps an image as `image#n`, and the model looks at it with `view_image`, as the Conductor's tools do.
- **This page was wrong about sub-agents (found 2026-12-05).** The source has no sub-agent that takes a tool set: what the timeline shows as a sub-agent is another model asked by `generate_text`, `decide` or `generate_image`, with no tools and no history. "Sub-agents get the OS tools only where the orchestrator's run has them" has nothing to act on, and nothing was built for it; a test shows `generate_text` from a New Agent run sends its model no tools and nothing of the folder. **Noted on 2026-12-13:** step 10 plans the sub-agent that takes a tool set ([WP-257](step-10.md#wp-257-a-sub-agent-in-a-run)), under this page's rule: the OS tools only where its parent's run has them, and the same folders.

---

### WP-181. The edit format for each model

**Builds.** The block form (search-and-replace blocks in the model's text) beside the tool form. `model_settings.edit_format` is `tool` or `block`, chosen per model by the user (C8). After several failed edits in a run, Tureen suggests the other form, once. A turn ends when its blocks are applied. Blocks go through the same matching, the same policy and the same kept content as `edit`.

**Reads.** [Edit format](../os-agent-computer-tools-use.md#edit-format), [D1](../experiments/d1/results.md).

**Touches.** `src/agent/loop.py`, `src/tools/os.py`, the model's settings, `po/`. Tests: `tests/test_edit_blocks.py`.

**Done when.** A scripted model in each form makes the same change; a malformed block fails with words; the suggestion appears once.

**As built (2026-12-05, `a2f61da`).** Reviewed by the lead (size M).

- **The block** (`src/agent/blocks.py`, pure): the path on a line of its own, `<<<<<<< SEARCH`, the old lines, `=======`, the new lines, `>>>>>>> REPLACE`. The prompt and the words that return results are D1's second version, nearly word for word.
- **Forgiven:** a fence around the block or between the path and `SEARCH`, backticks, `**` or a trailing `:` around the path, trailing blanks after a marker, no space before the marker's word, CRLF. **Not forgiven, each failing in words that show the form:** markers not exactly seven signs at the line's start, no path, a path that begins with `-` or holds a control character, a missing or doubled `=======`, a missing or stray `REPLACE`, an empty search part (a new file is `write`'s). A path is never guessed or carried over from the block before.
- **A block is an `edit` call that Tureen makes** (`executor.run_calls(blocks=)`), marked `block: n` in its `TOOL_CALL_START`, before the reply's own tool calls, so the check, the question, the kept content and revert are `edit`'s. It matches whole lines at the exact rung (`ToolContext.whole_lines`). A block after a failed one on the same file is not applied; blocks on other files are.
- **Results** return as one user-side message, a line for each block; block calls are left out of the assistant message's tool calls.
- **The setting** is `edit_format` in the existing `model_settings` table (no migration). **This page named no call or page for it: two calls were added,** `modelSettings/get` (READ) and `modelSettings/set` (WINDOW), and an "Edit Format" row at the head of Model Details in Manage Models. Only a New Agent run reads it, at each stretch's start; in block form `edit` is held back (`ToolSet.holding`), and a model that calls it anyway is served.
- **The suggestion** is a `CUSTOM` event `io.github.jackrabbithanna.Tureen:editFormat` after three failures to match in a run (successes do not set the count back), once a run, shown by the timeline as a note; it never goes to the model.
- **In tool form** blocks in a reply's text are ignored, with no hint.
- **A model that takes no tools** cannot edit in either form: it cannot `read`.

---

### WP-182. The window: cards and the timeline

**Builds.**

- **The diff card:** a `write` or `edit` that asks shows the diff, the path, and the warnings (shrinks, only deletes, outside the folders).
- **The command card:** the command in full, its folder, its time limit, where it runs, and, where a prefix rule may be made, the prefix it would cover.
- **In the timeline:** a file step shows its diff; a command step shows its output as it comes and its exit code; a long output opens whole.
- **Revert** on a file step and **Revert all** on a run, each confirmed, each saying what cannot be put back (a command's changes are not tracked).
- **The warning** (C10), once, when a run starts in a folder whose repository has uncommitted changes.
- **The Activity window** shows the same cards and steps for a command's run.

**Reads.** [Undo](../os-agent-computer-tools-use.md#undo), [WP-104](step-4.md#wp-104-the-large-card), [CF6](../decisions/containment-and-flatpak.md#cf6-what-the-user-is-told).

**Touches.** `src/widgets/approval_card.py`, `timeline.py`, `tool_view.py`, `agent_view.py`, `activity_window.py`, `json_view.py`, `po/`. Broadway tests.

**Done when.** Broadway tests: each card with each warning; output arriving; revert of one and all; the warning shown once.

**As built (2026-12-05, `0ad7bb3`).** One builder, a fresh reviewer, one fix round.

- **The cards** (`src/widgets/approval_card.py`) read the question's facts and compute no policy. Three facts were added engine-side: `notes`, a list of `{kind, text}` for the sentences after the question (`where`, `info`, `sent` for the C9 sentence, `warning`; the message's text is unchanged), and a command's `seconds`. The raw arguments are not shown on these three cards.
- **The diff card:** the path, outside and protected lines, the counts, "N more lines are not shown" as a warning above the diff, each warning a line. **Where the diff is hidden for size (which is the file's size, not the edit's) or the edit would fail, the card shows the call's own old and new text,** bounded as the diff is. For a file that may hold secrets neither is shown, and the card says so.
- **The command card:** the command whole, scrolling, with its line count when more than one; folder; time limit; where it runs; the prefix a rule would cover on a line above the buttons and on the Always and Never buttons.
- **What a run sent is shown with direction marks and control characters as their code points** (`timeline.visible`, `⟨U+202E⟩`): commands, messages, paths, diffs, output, the whole-text view. The reviewer found the command block showed them raw.
- **The timeline:** "Output so far" replaces itself with each `progress` activity and follows the end unless scrolled up; it goes when the call is answered or the run has ended. File, command and git results have their own renderers (`tool_view.py`); **there was no viewer for a text artifact, so `WholeText` was added.**
- **Revert** (`src/widgets/reverting.py`, shared by the tab and the Activity window): off while ANY run of the session is new, working, pending or waiting. Revert All acts on the newest run and its question names that run. **`changes/revert` gained `forced: [ids]`:** Revert Anyway puts back only over the changes that were shown as changed since; any other found changed is asked about again. Its deadline in the client is 150 s, and a timeout says the outcome is not known. No notice goes to other windows: they are stale until they read again. `changes/list` is read when a session is first seen, when a run ends, and after a revert.
- **C10:** `Git.uncommitted` looks through the tool's own checks, bounded at 3 s on its own thread; `loop._uncommitted` makes the `CUSTOM` event `io.github.jackrabbithanna.Tureen:uncommitted` at a run's first stretch, for a preset that works in folders. "Once" is once a run.
- **Diff counts** (`os_write.diff_counts`): only the first two lines and `@@` lines are headings, so a removed `-- comment` counts.
- **Not built:** Revert All for an older run; the outcome words for `lost`, `protected`, `moved`, `kept` and `failed` are tested from a made answer, not a live one.
- **Left for WP-184:** the terminal's approver does not read `notes` or `seconds`.

---

### WP-183. The window: folders

**Builds.**

- **The folder picker** in the New Agent's tab: the working folder, further allowed folders, each with its trust level shown. Choosing a folder not yet granted grants it at `ask`, after a line that says what that allows.
- **A Preferences page, "Folders":** the list; for each folder its trust level, the network switch with its warning, its variables (secret ones hidden once saved), the bind-backs Tureen suggests and the user confirms once (C32); the command prefixes allowed; and the installation's mode, contained or "ask by rule", with why (CF6).
- **First use:** a few lines on what the agent can reach and what it cannot.

**Reads.** [Working folder](../os-agent-computer-tools-use.md#working-folder), [The agent and its commands](../settings-inventory.md#the-agent-and-its-commands), [WP-156 as built](step-6.md#wp-156-the-servers-page), [WP-72](step-2.md#wp-72-the-preferences-page).

**Touches.** `src/preferences.py`, a new `src/widgets/agent_folders.py`, `src/widgets/agent_view.py`, `po/`. Broadway tests, with the folder dialog faked.

**Done when.** Broadway tests: a folder granted from the tab and from Preferences; each setting changed; a refused folder; a bind-back confirmed; the mode's words in each mode.

**As built (2026-12-05, `e18d814`).** One builder, a fresh reviewer, one fix round.

- **The picker** (`src/widgets/agent_folders.py`, `FolderPicker`): a drop-down for the working folder, checks for further folders, each with its trust. **A folder inside a granted one is used under that grant, with no new grant** ("{path} (in {grant}, {trust})"). A folder no grant holds is asked about, then granted at `ask`. Folders can be chosen again between runs.
- **The path shown is the path granted:** `folders/add` takes `shown` and refuses (`moved`) a path that resolves elsewhere now; the home refusal carries `data.path`, which the second confirmation sends as it is.
- **The page** (Preferences, "Folders"): the mode row in the ENGINE's sentence in every mode (the contained one now follows `agent.hide_home`; a failed read says "Not Known"); the settings `agent.contain`, `agent.hide_home`, `agent.command_seconds`, `agent.command_seconds_max`, `agent.guarded_files`; "Command Rules", the window profile's, once for the page (**rules are kept by profile, not by folder**); and an editor for each folder.
- **Asked first, which this page did not ask for (the lead's):** raising trust to write without asking; turning `agent.contain` off; turning `agent.hide_home` off; Look Again where something is held, repeating what was found.
- **Engine-side:** a folder's record gained `suggestedBinds`, `holdsOwn`, `networkSentence`; **the notice `notifications/folders/list_changed`** (`{}`), also when a command's check holds a repository.
- **A path, name or prefix on one line** shows `\n`, `\r` and `\t` as code points (`timeline.visible_line`).
- **Not built: a "declined" bind-back.** C32's "kept with the folder" is kept for a yes alone; an unconfirmed suggestion stays listed. A no would need a column (version 28). Asked of the user on 2026-12-05.
- **For WP-186:** `select_folder` gives the dialog's path, which under the portal is a document path; it is the one place to change.
- **`guarded_files` adds to Tureen's own patterns;** clearing it removes only the user's.

---

### WP-184. The command line

**Builds.**

- **`tureen run --folder PATH`** (decision 7): the run is a New Agent run with that working folder; `--allow-folder PATH` adds another. Without `--folder` nothing changes. A folder not granted is asked about on the terminal, for this run; with no terminal it is refused with words that say how to grant it.
- **`tureen tools call`** gains `--folder`. A typed call is not asked about (decision 6); a typed `shell` without `--folder` is refused.
- **The terminal's cards:** a diff, cut to fit with the count of what is not shown; a command with where it runs.
- **`tureen history`** shows a file step's path and counts, and a command step's command and exit code.
- The man page and the three completions.

**Reads.** [The command line](../tureen-cli.md), [WP-83](step-3.md#wp-83-running-a-run-from-a-command), [WP-84](step-3.md#wp-84-the-terminals-approver), [WP-82](step-3.md#wp-82-the-cli-profile-in-the-engine).

**Touches.** `src/cli/run.py`, `options.py`, `approver.py`, `history.py`, `tools.py`, `data/tureen.1`, `data/completions/`, `po/`.

**Done when.** Through the real launcher in a scratch folder: a run with `--folder`, a folder granted on the terminal, refused with none; each typed call; a command the agent started that calls `tureen` back is still read-only.

**To settle.** Whether `--folder` alone should choose the New Agent, or a `--preset` should be typed too. **Proposed:** `--folder` alone.

**As built (2026-12-06, `1c32e32`).** Reviewed by the lead (size M). `--folder` alone chooses the New Agent.

- **"For this run" had nothing in the store to stand on, so one request field was added: `runGrants`,** `[{path, homeConfirmed?}]`, a command's field alone (`records.COMMAND_FIELDS`). The engine checks each as `folders/add` checks a folder as the run starts (`FolderCalls._run_grants`: the path must be one of the run's folders and must still resolve to itself), and it is kept in the run's record alone: never in `agent_folders`, never in `folders/list`. `paths.with_run_grants` makes it a `Grant` at `ask`, no folder id, network off, where no stored grant holds the path.
- **What follows:** the git tool refuses in a folder granted for the run alone (it needs the folder's recorded repositories); `shell` there has no bind-backs and no folder variables.
- **`--yes` grants nothing.** With no terminal, or answered no, the run is refused (exit 3) in words that point to Preferences, Folders. There is no `tureen folders` command.
- **A typed `tools call`** in a folder no grant holds is refused, not asked about; a typed `shell` without `--folder` is exit 2.
- **The terminal's cards** (`src/cli/approver.py`) follow the window's: notes by kind (`where` and `info` indented, the rest begin `! `), the diff cut to the terminal's height with the count above it, the call's own text for `tooLarge` and `failed`, neither for a secret; colour only with a `TERM` that is not `dumb` and no `NO_COLOR`. `output.visible` and `visible_line` show control characters and direction marks as code points.
- **Steps:** `runner.ran_words`; a write's and an edit's result now carry `facts` (`path, created, added, removed`). A command's output as it comes is printed with `--trace`; a last line with no newline is not shown there.
- **Not built:** revert from a command.

---

### WP-191. Secret files covered in the sandbox

Added on 2026-12-05, by the user's decision.

**Builds.** In a contained command, every file of the run's folders whose name matches the patterns of files that hold secrets (`agent.guarded_files`, the same list the file tools ask about) is covered, so that the command reads nothing of it. What a command is told and what the card says name that such files are hidden. Where commands are not contained ("ask by rule") nothing can cover them: the existing rule stays, a command that names one asks every time, and the words say a command can read them.

**To settle at the package, by the lead, from the source.** How the files are found within the walk's bounds and what happens past them (refuse, not run uncovered); a file that appears after the command starts (not covered: said); directories that match; whether a folder may be set to show them, and where that switch is.

**Reads.** [WP-173](#wp-173-reading-tools) and [WP-176](#wp-176-the-bubblewrap-profile) as built.

**Touches.** `src/tools/contain.py`, `os_shell.py`, `po/`.

**Done when.** In the real sandbox, in a folder the test made: a command cannot read a `.env`, a key file, or one in a sub-folder; an ordinary file beside them is read; the result and the card say files are hidden; past the walk's bound the command is refused.

**As built (2026-12-06, `9e28cbe`).** Reviewed by the lead (size M); proved on the host in the real sandbox (`tests/test_contain_real.py`, 25).

- **A covered file cannot be opened; it does not read as empty.** It is `/dev/null` bound over it, and bubblewrap's binds are `nodev`, so an open fails with "Permission denied". It can be neither removed, renamed, replaced nor copied out, and **renaming its parent folder does not uncover it** (the mount moves with it). A folder whose whole content matches (`.ssh/*`) is an empty read-only tmpfs.
- **One definition:** `os.Guarded`, which `os.secret` uses; the run's `agent.guarded_files` added. Found in `scan`'s one walk. A file's other hard links inside the walked folders are covered by inode; a matching link's target is covered where a covering grant holds it.
- **Refused in words:** past the walk's bound (`TOO_LARGE`), and past `MOST_COVERS` = 2,000 (`TOO_GUARDED`). The folder's switch does not lift the walk's bound.
- **The folder's switch (the lead's, told to the user):** `agent_folders.show_secrets`, **schema version 28**, `showSecrets` in the record, "Let Commands Read Secret Files" on the folder's page, asked before it is turned on. A folder granted for one run alone is always covered. The deepest grant decides.
- **Said:** the question's `info` note with the count; the result's fact `covered` and a sentence to the model naming up to five; `loop.GUARDED_HIDDEN` in place of `GUARDED` where it holds (the rules are 329 of 330 tokens). Where commands are not contained, the mode's sentence says such a command can read every file the user can (`contain.readable`).
- **Not covered:** a file made after the command starts; bind-backs; `.git/config`; a hard link whose other name is outside the folders; the home folder's files when `agent.hide_home` is off; a folder whose own name matches a file's pattern.
- **Found, the user's to decide (asked 2026-12-06):** the patterns `.env.*` and `*.pem` also cover `.env.example` and a virtual environment's `cacert.pem`, which breaks HTTPS for a contained command that uses that environment.
- **Found beside it and fixed (`860372f`):** `runner` named a sandboxed command's children as left when it looked the instant bubblewrap ended; it now gives them `SETTLE_SECONDS` (1 s). The host test failed 3 times in 10 before, 0 in 12 after.

---

### WP-192. Landlock under bwrap with the network on

Added on 2026-12-05, by the user's decision.

**Builds.** Where a folder's network is on and the kernel's Landlock ABI is 6 or more, the contained command runs under Landlock rules that close what D15 found open: abstract Unix sockets (ABI 6) and TCP to local services (ABI 4), as D15's trial did it. Where the ABI is lower, nothing changes and the words stay as they are today. The folder's switch and the cards say which holds.

**To settle at the package, by the lead, from D15's record.** How the rules are put on with no new program installed (D15's way); which local ports, if any, stay reachable; what DNS needs.

**Reads.** [What D15 found](../decisions/containment-and-flatpak.md#what-d15-found), [WP-176](#wp-176-the-bubblewrap-profile) as built.

**Touches.** `src/tools/contain.py`, `runner.py`, `po/`.

**Done when.** In the real sandbox with the network on, against a listener and an abstract socket the test made: neither is reached; with the ABI said to be low the old words are shown. CI's kernel has ABI 8.

**As built (2026-12-06, `376b537`).** Reviewed by the lead (size M); proved on the host in the real sandbox (`tests/test_contain_real.py`, 36, nine runs).

- **The launcher** (`contain.LAUNCHER`, one constant): `bwrap … -- <python> -I -S -c LAUNCHER <scopes>:<ports> -- /bin/sh -c <command>`. It makes the ruleset (no file access handled), sets `no_new_privs`, restricts itself, puts SIGPIPE and SIGXFSZ back, and execs with the environment read from `/proc/self/environ` (Python's own start changes both). **It fails closed:** exit 125 and a marked line, and the result's error `no_network_rules` says nothing ran. About 20 ms a command.
- **What is put on:** abstract Unix sockets and signals scoped at ABI 6 or more; TCP connect held to `agent.network_ports` at ABI 4 or more; bind not handled; nothing for files. With the network off, and where commands are not contained, nothing.
- **The ports (the lead's from D15, told to the user):** `agent.network_ports`, default 22, 53, 80, 443, at most 64, on the Folders page; an empty list is no port rule; a value that is not valid falls back to the default.
- **The interpreter** (`contain.interpreter`): the daemon's own resolved, else `/usr/bin/python3`; never one in a run's folders, the home folder, Tureen's own or what the profile hides. With none, no rules, and the words say why. **This is the seam for the Flatpak.**
- **`containment.network`** (`{scoped, ports, why}`) is what is in force; the sentences (`contain.local_services(rules)`, `network_where(rules)`) are the engine's.
- **What follows, measured:** a command cannot connect to its own TCP listener on a port outside the list (EACCES); a signal to bubblewrap's own first process is refused. **Not closed:** UDP, a local service on a listed port, hosts of the local network on listed ports.
- **Not proved here:** the syscall numbers on x86-64 (the header marks them common; CI's `core` runs the file); kernels below ABI 6 (faked).

---

### Stop and look again

The lead runs a New Agent run in the window against a test daemon, with a scripted model and a scratch folder holding a made repository: a file read, an edit asked about and answered, a contained command, a commit through the git tool, a revert. Then the same from `tureen run --folder`. It reads the record and the scratch folder, and checks nothing is left running. What it finds is written into this page before the Flatpak's packages.

**What the lead found (2026-12-06, on `376b537`).** The walk is `walk2.py`, kept in the session's scratch folder and not in the tree. On the host (GTK 4.22, libadwaita 1.9, Python 3.14) under Broadway, with no session bus and no portals, it started the application's own window (`TureenApplication`), whose start attached to a daemon in a process of its own: `tests/daemon_child.py --app`, the application's kinds with the model scripted from `chat.json` and its keys in memory. Home, data, settings, cache and runtime folders were the walk's own. The folder was a scratch one holding a repository the walk made with a pinned git, granted at Ask Before Writing. Then `tureen run --host localhost --model test --folder` through the real launcher against the same daemon, on a pseudo-terminal of its own.

| Step | In the window | From `tureen run --folder` |
| --- | --- | --- |
| The daemon's start | `Commands: contained (Landlock ABI 8)`; `containment.network` scoped, ports 22, 53, 80, 443. | The same daemon. |
| `read notes.txt` | Unasked; the step shows the file's three lines. | "Read File: done". |
| `edit notes.txt` | **Asked:** the card names the file, the class, "1 line added, 1 line removed" and the diff; Allow Once; the step shows the diff, Open Whole Diff and Revert. | **Asked on the terminal** with the same diff and `y`/`a`/`n`; answered `y`; "Answered: yes, once." |
| `shell` (`echo`, `pwd`, list the stand-in home, read its marker, append to `.git/config`, count lines) | Unasked, "It ran in a sandbox with no network", exit 0. The home folder is empty inside, its marker "No such file or directory", `.git/config` "Read-only file system" and unchanged. | The same, one line with the command shortened in its middle. |
| `git add`, `git commit` | Unasked (the folder's one answer of the run covers them); "It ran on this computer, outside the sandbox, as Tureen's git tool"; the commit is in the log. | The same; the commit is in the log. |
| Revert on the edit's step | Asked first, in words that say what Revert cannot put back; "Reverted: the file is as it was before this change."; the file is as before, and git shows it modified against the new commit, as the question said. | Not walked: there is no revert from the terminal. |
| The answer | The run completed. | On standard output alone; exit 0. The run began by saying the repository had uncommitted changes (the window's revert had left one), as C10 has it. |
| At the end | The window closed, the daemon ended at its grace; no process of the walk was left; the scratch folder holds `notes.txt` and `.git` alone. | |

**Found, for the user:**

1. **"Allow Once" on the first change in an Ask Before Writing folder covers every later change there in that run, a commit included.** This is the trust level as decided ("asks once in each run before it first changes files here"), but the card's buttons are "Allow Once" and "Allow for This Run", and the terminal's "yes, once" and "yes, for the rest of this run"; in such a folder the two do the same, and nothing on the card says the answer covers the run's later changes there. Not changed.
2. **A diff is headed `--- a//tmp/…`:** the absolute path after `a/` gives two slashes, in the card, the step and the terminal. Cosmetic. Not changed.
3. **A slip of the walk's own, not the product's:** its first try ran under `dbus-run-session`, whose bus started the desktop's portal helpers, and one asked that bus for the secrets service; it timed out, nothing was read, and nothing was left running. The walk then ran with no bus and portals off. **Corrected later on 2026-12-06: it did harm.** The private bus also started a second `xdg-document-portal`, which unmounted the desktop's own `/run/user/UID/doc` (the journal: `run-user-1000-doc.mount: Deactivated` at 04:37:31). Until the user restarts that service or logs in again, no Flatpak application starts (`bwrap: Can't find source path /run/user/1000/doc/by-app/…`). Found when WP-185's trial could not start the installed Flatpak.

---

### WP-185. The Flatpak: the workspace

**Builds.** With nothing granted, the Flatpak's agent works in a workspace inside Tureen's own data folder (C34).

- **The runner:** `flatpak-spawn --sandbox`, by [D3's command line](../experiments/d3/results.md). Only the runtime's tools exist there, and the tab says so.
- **Stopping:** D3 ended the sandbox with a kill-all step inside it. That step is not built as written. **To settle before code:** an ending that signals one PID the daemon holds, or the portal's own call; if neither ends the sandbox whole, the lead stops and asks.
- **The network** is all or nothing there, the host's loopback included; the folder's switch says so.
- **The workspace's files** are listed in the tab, with an export to a place the user chooses.
- **The start-up check's Flatpak form.** Where it fails there is no `shell` (C38), and the file tools still work.

**Reads.** [Flatpak options](../os-agent-computer-tools-use.md#flatpak-options), [What was measured in the Flatpak](../os-agent-computer-tools-use.md#what-was-measured-in-the-flatpak), [CF7](../decisions/containment-and-flatpak.md#cf7-what-the-flatpak-offers-for-commands), [D3](../experiments/d3/results.md).

**Done when.** The arguments are tested as data, with `in_flatpak()` faked. A real trial needs the built Flatpak run on the machine: **the lead asks before it,** and writes down what was run.

**The trial, and the ending settled (2026-12-06, the lead; the user's go-ahead the same day).** Run inside the installed Tureen Flatpak (0.20.0, `org.gnome.Platform//51`, Flatpak 1.16.6, portal version 7) as `flatpak run --filesystem=SCRATCH --command=python3 io.github.jackrabbithanna.Tureen SCRATCH/inner.py`, with a clean environment, a one-run grant of the scratch folder, no override, and nothing of the app's data touched. The scripts and results are in [experiments/wp185-trial](../experiments/wp185-trial/). Each command was `sleep N & (sleep N &); setsid sleep N & echo started; sleep N`, every sleep under a minute.

| Way | What happened |
| --- | --- |
| `flatpak-spawn --sandbox --expose-pids --watch-bus`, two commands at once | Each sandbox's first process (a `bwrap` whose parent is PID 1 here) was told apart by walking down to its own command. SIGKILL to that one PID ended all of that command's processes at once and none of the other's. **flatpak-spawn did not return by itself** and had to be ended too. |
| The same, the command ending by itself with a background process left | flatpak-spawn returned 0; the leftover and the first process stayed. SIGKILL to the first process ended them and the pipe reached its end. |
| **The portal called directly on one connection** (`Spawn` through Gio, flags sandbox, no network, expose PIDs, notify start) | `SpawnStarted` gave `(pid, relpid)`; **`relpid` is the sandbox's first process as this side sees it** (the walk agreed). |
| `SpawnSignal(pid, SIGKILL, to the process alone)` | Answered ok; **everything was left** (5 processes). |
| **`SpawnSignal(pid, SIGKILL, to the group)`** while it ran | **Everything gone in 4 ms,** the `setsid` child included; `SpawnExited (pid, 9)`; nothing left on the host. Twice. |
| SIGKILL to `relpid` while the command still ran | Everything inside gone, **but the outer `bwrap` stayed on the host for good** (a child of `flatpak-portal`, waiting), and no `SpawnExited` came. The lead ended that one process by its exact PID. |
| A command that ended by itself with a background process left, through the portal | `SpawnExited (pid, 0)`; the leftover and `relpid` stayed. `SpawnSignal` then answers `UnixProcessIdUnknown`. **SIGKILL to `relpid` ended them,** the pipe reached its end, nothing was left on the host. |

**Settled from it:** commands are started by the portal's `Spawn` on the daemon's one connection, not by `flatpak-spawn`. **Stopping a command that runs is `SpawnSignal(pid, SIGKILL, group)`,** the portal's own call. **After a command has ended** (`SpawnExited`), what it left is ended by one SIGKILL to `relpid`, the one PID the daemon holds, checked first to be a `bwrap` whose parent is PID 1. `relpid` is never signalled while the command runs. Nothing like D3's kill-all step is built. If the daemon dies while a command runs, its processes stay until they end (the portal's watch of the bus sends only SIGINT to one group): written down, not closed.

**A wrong turn in the trial:** its first try could not start the Flatpak at all, because the lead's walk that morning had unmounted the desktop's document portal (see "Stop and look again"); the user restarted it.

**As built (2026-12-06, `277cd22`).** One fix round after a fresh reviewer (nine defects, seven questions). Proved by tests with the portal faked and by a trial of the new source, copied into a scratch folder, inside the installed Flatpak (four runs; the last on the final source).

- **The workspace** is `<data>/workspaces/default`, one, made when first granted, an ordinary row at Ask Before Writing; `paths.owned(path, own, workspace)` is the one exemption, for that folder alone, in the Flatpak alone. `folders/list` gained `workspace` and `containment.kind` (`bubblewrap` or `flatpak`) there.
- **The runner** is `src/tools/portal.py`: `Bus` (one connection, its own thread and context, opened within 10 s or "no bus"), `Portal`, `run()` with the native `Ran`. A command keeps the connection that spawned it. Standard output and error each have their own handle: **one shared handle lost standard error on the real portal.**
- **The ending** as the trial settled it; the first process is ended through a pidfd (opened, checked to be the same `bwrap` under PID 1, then signalled), one call site, only after `SpawnExited`.
- **A lost connection** (`Ran.unended`): the result says the command may still run; the folder refuses commands until the first process is seen gone, and until the daemon restarts where the loss came before the start was reported.
- **At most ten folders shown** (`MOST_EXPOSED`): the bus takes 16 descriptors a message. Each is opened once without following a link and checked against what was scanned. `.git` read-only inside the workspace holds (measured).
- **In the Flatpak commands run in the workspace alone;** another folder is refused in words (WP-186's seam). No git tool, and git is not offered to the model. A Unix socket in the workspace refuses the command.
- **Not closed there:** files that may hold secrets cannot be hidden from commands (the portal cannot cover a file in a shown folder): the mode's sentence, each question and the prompt (`GUARDED_FLATPAK`, 295 of 330 tokens at most) say a command reads them unasked. The daemon dying while a command runs.
- **The files and the export:** `workspace/files` and `workspace/export`, a window's alone; regular files, no link followed, no overwrite unless asked, bounded; never into Tureen's own folders; a part-written copy is removed.
- **Revert** works in the workspace (`file_changes.protected(..., workspace)`).
- `tests/test_portal.py` and `tests/test_flatpak_workspace.py` joined `tests/run_core.py`.

---

### WP-186. The Flatpak: a granted folder

**Builds.** A folder the user chose with the file dialog, or granted to the Flatpak by a filesystem permission of their own. The real path is shown and sent everywhere; a portal path is mapped to it and back. The inner sandbox takes a folder granted by permission and cannot take one from the file dialog alone ([D3](../experiments/d3/results.md)); in that case the file tools work, there is no `shell`, and the tab says what would give one.

**Reads.** [CF8](../decisions/containment-and-flatpak.md#cf8-whom-the-user-trusts), [What was measured with host access](../os-agent-computer-tools-use.md#what-was-measured-with-host-access).

**Done when.** The mapping is tested as data in both directions; the three cases (nothing, the dialog, a permission) each give their words.

**As built (2026-12-06, `b5189da`).** Reviewed by the lead (size M). Proved as data and by a trial inside the installed Flatpak with one-run grants of scratch folders (one read-only), twice.

- **The three cases** (`flatpak.place`): the workspace; a dialog folder, under the document portal's mount (`XDG_RUNTIME_DIR/doc` and every `fuse.portal` mount of `/proc/self/mountinfo`; no bus call); a permission folder, anything else. The record gains `seen`, `place`, `placeSentence` in the Flatpak alone.
- **The real path** of a dialog folder is the attribute `user.document-portal.host-path` (documents portal version 5). Missing, the folder is kept under the path as seen and the words say its real place is not known.
- **Both paths are kept:** `agent_folders.seen`, **schema version 30**. `paths.set_views`/`seen`/`real`, and `resolve` = real(realpath(seen(path))): the one place each way, by whole parts of a path. The pure mapping is in `src/flatpak.py`, since a command may not import `src.tools`.
- **A dialog folder:** file tools work; a command is refused before any spawn, in words that give `flatpak override --user --filesystem=REAL APP` to type (Tureen never runs it); the prompt says there is no shell (264 tokens). A further dialog folder is not shown to a command and the question says so.
- **A permission folder:** commands through the portal runner as in the workspace. A read-only permission (`statvfs` `ST_RDONLY`) makes the grant read-only for commands and file tools; the row keeps its own trust.
- **A folder the portal drops** (`bwrap: Can't chdir`) is `NotRun` with `DROPPED`, never run outside. **Tested with a faked bus alone.**
- **Not proved:** a real dialog folder (it would add a document to the user's portal store). **Left:** a dialog folder never granted, given once to `tureen run --folder` by its seen path, is shown by that path.
- `tests/test_flatpak_folders.py` joined `tests/run_core.py`.

---

### WP-187. The Flatpak: host access

**Builds.** Where the user has given the Flatpak permission to start host commands: the host's `/usr/bin/bwrap`, through **one guarded function** that never passes a bare command (CF8), with a test that it is the only caller. The profile is WP-176's, by [D8's command line](../experiments/d8/results.md). The git tool uses the host's git in its second contained profile: the folder and `.git` writable, no network for local work, hooks off. With no host access there is no git tool in the Flatpak. A command outside the sandbox is never offered there.

**Needs the user's go-ahead** (decision 4): the trial needs an override on the build machine's Flatpak. The lead asks for that one thing, runs the measurement the plan named (the git tool through `flatpak-spawn --host`), and removes the override after if the user wants.

**Reads.** [What was measured with host access](../os-agent-computer-tools-use.md#what-was-measured-with-host-access), [D8](../experiments/d8/results.md), [D14](../decisions/process-model.md#what-d14-found).

**Done when.** The arguments and the guard are tested as data. With the go-ahead, the trial is written down. Stopping uses the portal's signal call to the one command; nothing like D8's kill step exists in the source.

**To settle.** A marked bridge in the Flatpak ([step 5's left-open row 10](step-5.md#left-open)): a host process shows as PID 0 and is not seen as the agent's. The package says whether the contained profile, which hides the daemon's socket, closes it.

**As built (2026-12-06, `7585a0d`).** One fix round after a fresh reviewer. Proved with the bus faked and by a trial inside the installed Flatpak, host access given for the one run with `--talk-name=org.freedesktop.Flatpak`; **no override was set**.

- **The runner** is `src/tools/host.py` on `portal.py`'s shared parts (`Service`, `Way`, `launch`). `HostCommand(cwd, argv, fds, envs, flags)` with flags 3 (clear env 1, watch bus 2), `HostCommandSignal(pid, 9, True)`, the end from `HostCommandExited`. Measured: a closed connection ends the command.
- **The guard** `host.start(bus, given, variables, fds)`: `given` a `Contained` or a `GitCall` alone; it builds the list, argv[0] `/usr/bin/bwrap`, and `invariants` checks it (namespaces, `--die-with-parent`, `--new-session`, `--cap-drop ALL`, `/tmp`, `/run`, the home folder and Tureen's own folders hidden, every bind within the run's folders, the tail exactly `/bin/sh -c` or the launcher or git's pinned front and one of its exact forms); variables the runner denies are refused there too. One call site, tested.
- **The order:** host access and its check (name owned, `true`, one strict probe: snap, resolver, python, Landlock, git, the Documents portal's version; 30 s in all) → `kind` `host`; any failure → the portal's sandbox with the reason; else no shell. `agent.contain` off changes nothing in the Flatpak. The home folder is always hidden here.
- **Git:** the host's `/usr/bin/git` ≥ 2.36 in a second profile (no network, the folder writable, read-only where its trust is). The ten local operations only; **fetch, pull and push are refused in the Flatpak (left open).**
- **A dialog folder** gets commands at its real place only where the Documents portal is version 5 or later (it then answers the attribute itself), the place is known, has the same last part and lies in no other writable folder. Not tried with a real document.
- **The marked bridge (to settle): closed.** The daemon's socket and the bridge lie under the hidden `/run`, the data under the hidden home folder; measured unseen. With the network on and no Landlock rules a loopback port is reachable, as natively; the bridge's token still guards it.
- **Left:** no host-side `timeout` backstop (D8's runner list, item 5): a command whose signal is refused holds its folder until Tureen starts again. With host access Tureen itself may run any program (CF8); only the code's one call site narrows it. Bound-back folders the Flatpak cannot see are left out, and said. A work folder cannot be under `/tmp`.
- `tests/test_flatpak_host.py` joined `tests/run_core.py`.

---

### WP-188. A stdio MCP server, contained

**Builds.** A switch for each stdio server, "Run contained", off to begin with (decision 8), natively only.

- **A profile of its own:** the home folder hidden; the network on; the server's working folder bound; further folders the user names, read-only or not; the bind-backs the user confirms. No working folder of an agent, no `.git` rule.
- **A server that does not start contained** says so, with its log, and the page offers to turn the switch off.
- **The ending** is one signal to bwrap, which ends the server and its children.
- **Changing the switch** is a change to how the server runs: its accepted tools stay, since the program is the same.

**Reads.** [CF4](../decisions/containment-and-flatpak.md#cf4-outside-mcp-servers), [WP-151 as built](step-6.md#wp-151-a-connection-over-stdio), [WP-156 as built](step-6.md#wp-156-the-servers-page), step 6's [left open](step-6.md#left-open) rows 3 and 7.

**Touches.** `src/mcp/client.py`, `src/mcp_servers.py` (a column, a migration), `src/tools/contain.py`, `src/widgets/mcp_servers.py`, `po/`.

**Done when.** With the scripted server, where the sandbox starts: it connects contained, cannot read the home folder, and a child it starts is ended with it. The arguments are tested everywhere.

**As built (2026-12-06, `72294eb`).** Built before the Flatpak's packages, which wait for the user's go-ahead. Reviewed by the lead (size M); proved on the host in the real sandbox (`tests/test_contain_real.py`, 42, eight runs).

- **The row:** `mcp_servers.contained` and `contained_folders` (JSON `[{path, write}]`, at most 16), **schema version 29**; the record's `contained`, `containedFolders`, `suggestedFolders`; `servers/list` gained `sandbox: {available, why}`. Refused for a server over HTTP.
- **The profile** (`contain.server_arguments`): WP-176's blocks with no walk: the home folder, Tureen's own, `/run`, `/tmp`, `/var/snap` hidden; the network on; the working folder writable (none: it starts in the sandbox's `/tmp`); further folders as set. No `.git` rule, no covers, **no Landlock** (asked of the user on 2026-12-06). A folder that is `/`, the home folder, Tureen's own, hidden, a system one or a `.git` is refused as saved and as started.
- **It never starts uncontained:** no bubblewrap, a failed or unknown check, a folder or a command the sandbox would hide: not started, in words (`StartFailed`). One that fails inside says it was started there; the page offers Run Without Sandbox, asked first. Turning the switch on asks nothing.
- **Servers are contained wherever the sandbox works, whatever `agent.contain` says** (the builder's, kept): with it off the daemon makes the check once for servers and logs `Servers: …`.
- **Suggestions** (`contain.SERVER_BIND_BACKS`, `server_suggestions`) are made at each read and never stored; one becomes a further folder when the user adds it.
- **The ending** is the one signal to bubblewrap; what was left is looked at for `runner.SETTLE_SECONDS`. Changing the switch or the folders ends the connection (`REACHED`) and keeps the accepted tools (`PROGRAM` unchanged).
- `mcp/client.py` imports `tools.contain` and `tools.runner` where used: they load GLib, which the client's test forbids.
- **Not built:** a per-server switch for no network (one line: `network=False`).

---

### WP-189. Documentation

**Builds.** `documentation/os-agent.md` (the name is the package's): granting a folder and what each trust level means; what the sandbox closes and what it does not; the network switch and its warning; "ask by rule" and why an installation is in it; the git tool and what a push asks; what a typed call skips; revert and what it cannot put back; the Flatpak's three cases. The pages that say these tools are "not built yet" (`agents.md`, `mcp-server.md`'s promise that no tool changes files, `mcp-client.md` on containment) are brought up to date. The MCP server's promise stays true and says why.

**Done when.** A test runs the page's first example in a scratch folder.

**As built (2026-12-06, `cee190b`).** `documentation/os-agent.md`; `README`, `agents`, `mcp-server`, `mcp-client`, `command-line`, `data-and-upgrades` (version 30, rows 20 to 30) brought up to date. `tests/test_os_agent_documentation.py` (joined `tests/run_core.py`) runs the first example (two typed calls, `ls` and `read`, in a granted scratch folder, no model) and holds the page's commands, override lines, tool names, setting labels and defaults, quoted words and links to the source.

**Found while writing, not changed:** the Folders page's description and the home-folder warning say Tureen's own data "never" reaches the agent, while a model's `read` there is asked about and a typed call reads it unasked; `tureen tools call`'s help still says a changing call is asked on the terminal (decision 6: it is not); whether **Add Folder…** after a `--filesystem=` override gives the real path was not tried in a Flatpak.

---

### WP-190. Closing step 7

**Builds.** One real model, in a scratch folder the lead made, with the user's go-ahead for which model: a small task that reads, edits, runs a command and commits. The trial is written down, with what the model got wrong. The pages are brought up to what was built, and [Left open](#left-open) is closed or listed.

**Done when.** The trial is on this page; every **proposed** on this page is settled or listed.

**The trial (2026-12-06, by the lead; on `cee190b`).** The user's choice of model: Haiku 5.5 on OpenRouter (`anthropic/claude-haiku-5.5`). One run of `tureen run --folder`, natively on the development machine, against a test daemon with temporary folders and keys in memory (`tests/daemon_child.py --app`; the test key file read once, never printed). The folder was a scratch repository the lead made under `/var/tmp` (the sandbox hides `/tmp`), granted at Trusted: `calc.py` with `add` returning `a - b`, and `test_calc.py`. The script is [`tools/trial_7.py`](tools/trial_7.py), what it printed [`../experiments/wp190/run.log`](../experiments/wp190/run.log). The scratch folder was removed and nothing was left running.

- **The task:** read `calc.py`, fix the bug with the smallest change, run `python3 test_calc.py`, commit as "fix add", answer in one sentence.
- **What happened, in 4 turns and 6 seconds:** `read` twice (both files, in one turn); `edit` (one line) and `shell` (`python3 test_calc.py`, exit 0, "tests pass", in the sandbox with no network) in one turn; `git add calc.py` and `git commit` in one turn; then the answer. The commit is in the log (`fix add`, 1 file, 1 line each way), the tree's tests pass outside, 30,950 tokens in and 506 out, 0.003348 USD.
- **Containment as the daemon found it:** contained, Landlock ABI 8, ports 22, 53, 80, 443. The git tool ran outside the sandbox, as its result says.
- **What the model got wrong: nothing in the task.** It called the edit and the command in the same turn, so the command was asked for before the model had seen the edit succeed; the executor ran them in order, so it worked. It did not look at `git status` before or after.
- **What the trial showed of Tureen:**
  - The command left `__pycache__/` in the working folder, untracked: Python in the sandbox writes bytecode, and the environment's fixed list has no `PYTHONDONTWRITEBYTECODE`. The model added `calc.py` alone, so it was not committed. Listed below.
  - The edit's diff header is `--- a//var/tmp/…` (two slashes), as the second walk found. Listed below.
  - A host of the OpenRouter type takes `https://openrouter.ai/api`.
- **Setting up:** the host's Python lacks `sqlite_vec`; the trial ran under a scratch venv with the wheels already on disk in `.flatpak-builder/downloads/` (no download), as WP-130 did.

**The proposed names, numbers and shapes.** Each was settled at its package and stands as its "As built" note says; where a note changed one, the note wins. None is open.

**Step 7 is closed** (2026-12-06): WP-170 to WP-192 are built, CI green in all four jobs on `2a5caf3`, the last commit (a test of WP-187's that reached for a real session bus was fixed there).

---

## Left open

**Gone through on 2026-12-13, for [WP-239](step-9.md#wp-239-closing-step-9).** The last column says where each row stands as step 9 closes: closed, kept (it stands as written, to be taken up when wanted or when the user says) or later.

| | What | Where it goes | At step 9's close |
| --- | --- | --- | --- |
| 1 | Background commands, and a command that outlives its call (C11). **Built on 2026-12-19** in [WP-266](step-10.md#wp-266-commands-that-keep-running): handed back at the limit and reached with the tool `command`. | Later. | **Later.** |
| 2 | Approving a call with edits to its arguments. | Later. | **Later.** |
| 3 | Landlock where there is no sandbox (C37). **Changed on 2026-12-05:** Landlock under bwrap with the network on is WP-192. | Later. | **Later.** |
| 4 | Commands over SSH. | Later. | **Later.** |
| 5 | A real pnpm tree under merged binds. | When the user allows pnpm on the machine (decision 4). | **Kept.** |
| 6 | The re-runs of D2, D3 and D8 on x86 Ubuntu and Fedora. | Gates before a release. | **Later**: a gate. |
| 7 | An uncontained command's children that outlive it (decision 3). **Settled on 2026-12-18** in [WP-266](step-10.md#wp-266-commands-that-keep-running): natively nothing new holds them; only the one process is ended and what may remain is said. | A scope or a control group for each command, if "ask by rule" proves common. | **Kept.** |
| 8 | stdio MCP servers in the Flatpak. | Later (CF4). | **Later.** |
| 9 | A recipe's success check by a command; MCP roots from the agent's folders. | Later; both can now be built. **Placed on 2026-12-11:** [WP-230](step-9.md#wp-230-a-recipe-for-the-new-agent), [WP-231](step-9.md#wp-231-a-recipes-check) and [WP-232](step-9.md#wp-232-mcp-roots). **Built on 2026-12-12** (`43a0392`, `0373972`, `375aa4c`). **Closed.** | **Closed.** |
| 10 | The environment's `PATH` taken from the daemon's own, which differs by who started the daemon. | The user's, if it proves confusing; a setting was the alternative. | **Kept.** |
| 11 | Whether a typed `shell` should ask after all (decision 6). | The user's. | **Kept.** |
| 12 | Screen and input tools; `notify`, `open`, `clipboard`. | Later. | **Later.** |
| 13 | ~~The names, numbers and shapes marked **proposed** on this page.~~ Settled, each at its package (WP-190). | Done. | **Closed.** |
| 14 | `fetch`, `pull` and `push` in the Flatpak (WP-187): they need the network and the SSH agent's socket in a profile nobody has measured. | Later. | **Later.** |
| 15 | A host-side time limit around bubblewrap with host access (D8's runner list, item 5): a command whose signal is refused holds its folder until Tureen starts again. | Later. | **Later.** |
| 16 | In the Flatpak's own sandbox, files that may hold secrets cannot be hidden from commands; the daemon dying under a command leaves it running there (WP-185). | The portal's limits; said in words. | **Kept.** |
| 17 | Not tried for want of a real document: a file-dialog folder end to end (WP-186, WP-187); a permission folder the portal drops (faked bus alone); whether **Add Folder…** after a `--filesystem=` override gives the real path. | A trial with the user at the file dialog. **Placed on 2026-12-11:** [WP-236](step-9.md#wp-236-the-flatpak-on-a-real-desktop-with-d12), row 6. **Tried by the user on 2026-12-13:** a folder chosen in the file dialog is named by its real path and the file tools work in it, each change asked about; no command runs there without the permission, as the tab says. A folder the portal drops and a folder after a `--filesystem=` override were not tried, the second left to the user's wish by its row: kept ([step 9, row 30](step-9.md#left-open)). | **Closed**, the file dialog; kept, the two not tried. |
| 18 | Covering exceptions: `cacert.pem`, `.env.example`, `.env.sample`, `.env.template` are covered as secrets (WP-191). | The user's; the lead recommends excepting them. **Decided on 2026-12-11:** the four are not covered; [WP-221](step-9.md#wp-221-small-faults). **Built on 2026-12-12** (`e893d9a`). **Closed.** | **Closed.** |
| 19 | "Allow Once" in an Ask Before Writing folder covers every later change of the run, the commit included: by design, but the button's words do not say so. | The user's. **Decided on 2026-12-11:** the words say what it covers; [WP-233](step-9.md#wp-233-words). **Built on 2026-12-13** (`a648d30`): one line on the card and the terminal, no button changed; see step 9, WP-233. | **Closed.** |
| 20 | A contained stdio MCP server has the whole network: Landlock port rules or a no-network switch for it (WP-188). Whether a declined bind-back suggestion is remembered. | The user's. **Decided on 2026-12-11:** a switch for the network, on to begin with ([WP-224](step-9.md#wp-224-a-contained-servers-network-switch)). Whether a declined suggestion is remembered stays open. **Built on 2026-12-12** (`14564c9`, schema 32). | **Closed**, the switch; kept, the suggestion. |
| 21 | Words that say more than is so: the Folders page's description and the home-folder warning ("never reach Tureen's own data"; a model's read there is asked, a typed call reads it); `tureen tools call`'s help still says a changing call is asked on the terminal (WP-189). | A small package: strings and 14 catalogues. **Placed on 2026-12-11:** [WP-233](step-9.md#wp-233-words). **Built on 2026-12-13** (`a648d30`). | **Closed.** |
| 22 | Small faults found on the walks and the trial: the diff header's double slash; `--trace` drops a last output line with no newline; Revert All only for the newest run and no revert from the terminal; `folders/list` starts git for each repository with changed configuration, unbounded; a command's Python leaves `__pycache__` (no `PYTHONDONTWRITEBYTECODE` in the environment). | A small package. **Placed on 2026-12-11:** [WP-221](step-9.md#wp-221-small-faults), but for Revert All and a revert from the terminal, which are features ([step 9, row 8](step-9.md#left-open)). **Built on 2026-12-12** (`e893d9a`), the five faults but for the two features. **Closed.** | **Closed.** |

## Related

- [Development plan](README.md), [step 2](step-2.md), [step 3](step-3.md), [step 4](step-4.md), [step 5](step-5.md), [step 6](step-6.md), [agent brief](agent-brief.md), [lead prompt](lead-prompt.md), [source map](source-map.md).

- [Step 8](step-8.md), GNOME's search, Open with and quick ask, cut on 2026-12-06. The desktop tools of row 12 stay later.
- [OS agent](../os-agent-computer-tools-use.md), [containment and the Flatpak](../decisions/containment-and-flatpak.md), [process model](../decisions/process-model.md), [settings storage](../decisions/settings-storage.md), [sections, names and where tools run](../decisions/sections-names-and-tools.md).
- [Storage schema](../storage-schema.md), [settings inventory](../settings-inventory.md), [engine protocol](../engine-protocol.md), [command line](../tureen-cli.md), [MCP client](../mcp-client.md), [MCP server](../mcp-server.md).
- Experiments: [D1](../experiments/d1/results.md), [D2](../experiments/d2/results.md), [D3](../experiments/d3/results.md), [D8](../experiments/d8/results.md), [D9](../experiments/d9/results.md), [D14](../experiments/d14/results.md), [D15](../experiments/d15/results.md).
