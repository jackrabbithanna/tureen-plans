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

---

### Stop and look

The lead runs, through the real launcher and a test daemon with its own data folder, in a scratch folder it made: typed `ls`, `read`, `write`, `edit` and `shell` calls with `--folder` (the option's first form may be a test hook until WP-184); a command that tries to leave the folder; a command stopped at its limit. It checks the scratch folder, the record, and that nothing is left running. What it finds is written into this page before WP-178.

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

---

### WP-179. Git fetch and push

**Builds.** `fetch`, `pull` (fast-forward only) and `push`.

- **`push` asks every time.** No rule, no "for this run", no `--yes` covers it. The question names the remote's address as git resolves it, the branch, and how many commits. A forced push, a push of tags, and a push to a remote added in this run are refused.
- **`fetch` and `pull`** are `network`.
- **A typed call** (decision 6) skips the question for these too.

**Reads.** Decision 5 and what follows from it.

**To settle, before code, and the user's.** Credentials. The tool does not read the user's global configuration, where credential helpers, `url.insteadOf` and signing usually are. The choices: pass the SSH agent's socket and nothing else; read a named few keys of the global configuration; or run these three operations with the user's configuration and hooks still off. Each lets a different thing run. The lead writes the three down with what each exposes and asks.

**Done when.** Against a bare repository the test made on disk: fetch, a fast-forward pull, a pull that is not fast-forward (refused), a push asked about and answered, a forced push refused. No test names a remote on the network.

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

---

### WP-181. The edit format for each model

**Builds.** The block form (search-and-replace blocks in the model's text) beside the tool form. `model_settings.edit_format` is `tool` or `block`, chosen per model by the user (C8). After several failed edits in a run, Tureen suggests the other form, once. A turn ends when its blocks are applied. Blocks go through the same matching, the same policy and the same kept content as `edit`.

**Reads.** [Edit format](../os-agent-computer-tools-use.md#edit-format), [D1](../experiments/d1/results.md).

**Touches.** `src/agent/loop.py`, `src/tools/os.py`, the model's settings, `po/`. Tests: `tests/test_edit_blocks.py`.

**Done when.** A scripted model in each form makes the same change; a malformed block fails with words; the suggestion appears once.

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

---

### WP-183. The window: folders

**Builds.**

- **The folder picker** in the New Agent's tab: the working folder, further allowed folders, each with its trust level shown. Choosing a folder not yet granted grants it at `ask`, after a line that says what that allows.
- **A Preferences page, "Folders":** the list; for each folder its trust level, the network switch with its warning, its variables (secret ones hidden once saved), the bind-backs Tureen suggests and the user confirms once (C32); the command prefixes allowed; and the installation's mode, contained or "ask by rule", with why (CF6).
- **First use:** a few lines on what the agent can reach and what it cannot.

**Reads.** [Working folder](../os-agent-computer-tools-use.md#working-folder), [The agent and its commands](../settings-inventory.md#the-agent-and-its-commands), [WP-156 as built](step-6.md#wp-156-the-servers-page), [WP-72](step-2.md#wp-72-the-preferences-page).

**Touches.** `src/preferences.py`, a new `src/widgets/agent_folders.py`, `src/widgets/agent_view.py`, `po/`. Broadway tests, with the folder dialog faked.

**Done when.** Broadway tests: a folder granted from the tab and from Preferences; each setting changed; a refused folder; a bind-back confirmed; the mode's words in each mode.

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

---

### Stop and look again

The lead runs a New Agent run in the window against a test daemon, with a scripted model and a scratch folder holding a made repository: a file read, an edit asked about and answered, a contained command, a commit through the git tool, a revert. Then the same from `tureen run --folder`. It reads the record and the scratch folder, and checks nothing is left running. What it finds is written into this page before the Flatpak's packages.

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

---

### WP-186. The Flatpak: a granted folder

**Builds.** A folder the user chose with the file dialog, or granted to the Flatpak by a filesystem permission of their own. The real path is shown and sent everywhere; a portal path is mapped to it and back. The inner sandbox takes a folder granted by permission and cannot take one from the file dialog alone ([D3](../experiments/d3/results.md)); in that case the file tools work, there is no `shell`, and the tab says what would give one.

**Reads.** [CF8](../decisions/containment-and-flatpak.md#cf8-whom-the-user-trusts), [What was measured with host access](../os-agent-computer-tools-use.md#what-was-measured-with-host-access).

**Done when.** The mapping is tested as data in both directions; the three cases (nothing, the dialog, a permission) each give their words.

---

### WP-187. The Flatpak: host access

**Builds.** Where the user has given the Flatpak permission to start host commands: the host's `/usr/bin/bwrap`, through **one guarded function** that never passes a bare command (CF8), with a test that it is the only caller. The profile is WP-176's, by [D8's command line](../experiments/d8/results.md). The git tool uses the host's git in its second contained profile: the folder and `.git` writable, no network for local work, hooks off. With no host access there is no git tool in the Flatpak. A command outside the sandbox is never offered there.

**Needs the user's go-ahead** (decision 4): the trial needs an override on the build machine's Flatpak. The lead asks for that one thing, runs the measurement the plan named (the git tool through `flatpak-spawn --host`), and removes the override after if the user wants.

**Reads.** [What was measured with host access](../os-agent-computer-tools-use.md#what-was-measured-with-host-access), [D8](../experiments/d8/results.md), [D14](../decisions/process-model.md#what-d14-found).

**Done when.** The arguments and the guard are tested as data. With the go-ahead, the trial is written down. Stopping uses the portal's signal call to the one command; nothing like D8's kill step exists in the source.

**To settle.** A marked bridge in the Flatpak ([step 5's left-open row 10](step-5.md#left-open)): a host process shows as PID 0 and is not seen as the agent's. The package says whether the contained profile, which hides the daemon's socket, closes it.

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

---

### WP-189. Documentation

**Builds.** `documentation/os-agent.md` (the name is the package's): granting a folder and what each trust level means; what the sandbox closes and what it does not; the network switch and its warning; "ask by rule" and why an installation is in it; the git tool and what a push asks; what a typed call skips; revert and what it cannot put back; the Flatpak's three cases. The pages that say these tools are "not built yet" (`agents.md`, `mcp-server.md`'s promise that no tool changes files, `mcp-client.md` on containment) are brought up to date. The MCP server's promise stays true and says why.

**Done when.** A test runs the page's first example in a scratch folder.

---

### WP-190. Closing step 7

**Builds.** One real model, in a scratch folder the lead made, with the user's go-ahead for which model: a small task that reads, edits, runs a command and commits. The trial is written down, with what the model got wrong. The pages are brought up to what was built, and [Left open](#left-open) is closed or listed.

**Done when.** The trial is on this page; every **proposed** on this page is settled or listed.

---

## Left open

| | What | Where it goes |
| --- | --- | --- |
| 1 | Background commands, and a command that outlives its call (C11). | Later. |
| 2 | Approving a call with edits to its arguments. | Later. |
| 3 | Landlock where there is no sandbox (C37); and Landlock under bwrap with the network on, if no kernel with ABI 9 could be had to test on. | When such a kernel is at hand. |
| 4 | Commands over SSH. | Later. |
| 5 | A real pnpm tree under merged binds. | When the user allows pnpm on the machine (decision 4). |
| 6 | The re-runs of D2, D3 and D8 on x86 Ubuntu and Fedora. | Gates before a release. |
| 7 | An uncontained command's children that outlive it (decision 3). | A scope or a control group for each command, if "ask by rule" proves common. |
| 8 | stdio MCP servers in the Flatpak. | Later (CF4). |
| 9 | A recipe's success check by a command; MCP roots from the agent's folders. | Later; both can now be built. |
| 10 | The environment's `PATH` taken from the daemon's own, which differs by who started the daemon. | The user's, if it proves confusing; a setting was the alternative. |
| 11 | Whether a typed `shell` should ask after all (decision 6). | The user's. |
| 12 | Screen and input tools; `notify`, `open`, `clipboard`. | Later. |
| 13 | The names, numbers and shapes marked **proposed** on this page. | Each at its package. |

## Related

- [Development plan](README.md), [step 2](step-2.md), [step 3](step-3.md), [step 4](step-4.md), [step 5](step-5.md), [step 6](step-6.md), [agent brief](agent-brief.md), [lead prompt](lead-prompt.md), [source map](source-map.md).
- [OS agent](../os-agent-computer-tools-use.md), [containment and the Flatpak](../decisions/containment-and-flatpak.md), [process model](../decisions/process-model.md), [settings storage](../decisions/settings-storage.md), [sections, names and where tools run](../decisions/sections-names-and-tools.md).
- [Storage schema](../storage-schema.md), [settings inventory](../settings-inventory.md), [engine protocol](../engine-protocol.md), [command line](../tureen-cli.md), [MCP client](../mcp-client.md), [MCP server](../mcp-server.md).
- Experiments: [D1](../experiments/d1/results.md), [D2](../experiments/d2/results.md), [D3](../experiments/d3/results.md), [D8](../experiments/d8/results.md), [D9](../experiments/d9/results.md), [D14](../experiments/d14/results.md), [D15](../experiments/d15/results.md).
