# Step 26: git, from reviewing changes to pull requests

Begun as a plan on 2026-12-30. This page cuts step 26 of the [development plan](README.md) into packages, WP-480 to WP-499. **Nothing is built:** the build waits for the user's word, and comes after [step 25](step-25.md), whose review agents and **Start Agent** it uses. The numbers begin at WP-480, so that WP-476 to WP-479 are free for what step 25 may still need. The next number is WP-500.

It follows from a [comparison with Codex](#related), which found git the largest gap between the two as places to write code.

| Part | What it holds |
| --- | --- |
| [What the user asked for](#what-the-user-asked-for) | The step, in a few lines |
| [Decided on 2026-12-30](#decided-on-2026-12-30) | What the user decided, and which older decisions it replaces |
| [What was tried](#what-was-tried) | How git itself behaves where the packages rely on it |
| [What the source has today](#what-the-source-has-today) | What the packages build on |
| [How it looks](#how-it-looks) | The changes, the agent's tab, the servers and a pull request, drawn |
| [How it is built](#how-it-is-built) | The lead's proposals, which stand unless the user objects |
| [The packages](#the-packages) | WP-480 to WP-499, in build order |
| [What must hold](#what-must-hold) | Scenarios, each with the package that proves it |
| [Stop and look](#stop-and-look) | What the user tries, three times |
| [Later, perhaps](#later-perhaps) | What is left out |
| [Risks](#risks) | What may go wrong |

## What the user asked for

- **More of git.** "We have limited support for push, pull, fetch, worktrees, rebase, merge workflows, pull requests, staging and reverting individual hunks."
- **For agents and for the person.** "Let's brainstorm for packages for step-26.md to improve git functionality in Tureen's agentic architecture."
- **Any way of signing in.** "We should be flexible and allow the user to use the method they prefer. Could be HTTP with token or SSH."
- **A place for the servers.** "I like preferences for managing configured git servers."

## Decided on 2026-12-30

| # | Decided | In the user's words |
| --- | --- | --- |
| 1 | **One large step,** with three stops. | "one large step" |
| 2 | **The person chooses how git signs in,** for each server: SSH or HTTPS, each in two ways ([WP-488](#wp-488-git-servers)). | "allow the user to use the method they prefer" |
| 3 | **Three kinds of server at first:** GitHub, GitHub Enterprise, and GitLab, both gitlab.com and self-hosted. They are managed in Preferences. For any other server git itself works, without pull requests (14). | "Focus on Github, Github Enterprise, Gitlab (gitlab.com and self-hosted) only at first." |
| 4 | **Each server is asked by its own API,** and not through `gh` or another program. | "API" |
| 5 | **A forced push, with a lease.** Never of the default branch, asked every time, and only where the remote is still at the commit the card showed. | "Use your recommendation." |
| 6 | **Tureen's worktrees are inside the repository,** in `.worktrees/`. | "I lean toward 'Inside the repository' unless you convince me otherwise." The lead agreed. |
| 7 | **How worktrees behave,** five points: `/.worktrees/` is added to `.git/info/exclude` and no tracked file is changed; the folder is left out of searches and indexing in the main checkout; every worktree is found by `git worktree list --porcelain`, wherever it is and whatever made it; `git worktree remove` takes one away, and never a deleted folder; the worktree and its branch are shown prominently in the agent's tab. | Given as a list |
| 8 | **Git hooks run as git runs them, with guards.** Your own commits run them after one notice for each repository. An agent's ask first. | "Use your recommendations for git hooks, 'C with guards'." |
| 9 | **How often an agent's hooks ask can be chosen,** once per run and once per session among it. **Always Run Git Hooks** is a switch in Preferences, off at first. | "Its good to ask. Perhaps an option to ask once per run or session. Perhaps an option that is off by default to 'Always run hooks' in the settings." |
| 10 | **A worktree for each sub-agent comes later.** It stands at B8 of the [package proposals](package-proposals.md). | "Later is ok" |
| 11 | **An agent may make a worktree too, and asks first** ([WP-497](#wp-497-worktrees-by-an-agent)). | "Could this be done by agents, but they ask first?" |
| 12 | **An agent's hooks ask once per run at first** ([WP-484](#wp-484-git-hooks)). | "The two choices are appropriate." |
| 13 | **A repository with no author of its own takes the person's name and email** from their git configuration, for an agent's commits as well ([WP-483](#wp-483-commit)). | The same words |
| 14 | **What git can do by itself needs no server.** Only pull requests need GitHub or GitLab ([what works without them](#what-works-without-github-or-gitlab)). | "I just want to make sure people not using Github/Gitlab have as many features as possible." |
| 15 | **Making a repository and tags are in this step** ([WP-498](#wp-498-make-a-repository), [WP-499](#wp-499-tags)). | "let's add initializing the repository, and git tags to this step" |

**What this replaces.** Each package that changes one of these puts the old page right:

| Decided before | Where | Now |
| --- | --- | --- |
| Git gets the SSH agent's socket and nothing else (2026-12-05) | [WP-179](step-7.md#wp-179-git-fetch-and-push) | One of four ways, and the one used where no server is set up (2) |
| A forced push is refused (2026-12-05) | WP-179 | With a lease that names a commit (5) |
| `pull` is fast-forward only (2026-12-05) | WP-179 | The default, with merge and rebase beside it |
| Hooks never run (2026-11-28) | [After D15](../decisions/containment-and-flatpak.md#decided-on-2026-11-28-after-d15) | They run where the person said so (8, 9). For everything else they stay off |
| A linked worktree is refused (2026-12-05) | [WP-178](step-7.md#wp-178-the-git-tool-local-work) | Taken, once it is proved to belong to a repository on record (6, 7) |
| Tureen never continues a merge or a rebase (2026-12-05) | WP-178 | It continues one that it began itself, and no other |

**What stays:** the whole of `.git` is read-only for commands. A push asks every time. The model never writes a git command line. In the Flatpak there is no fetch, pull or push, and no hook.

## What was tried

On 2026-12-30, with git 2.53 in repositories made for it, with no configuration of the person's. Each line is something a package relies on.

| Tried | What git does | What follows |
| --- | --- | --- |
| A worktree in `.worktrees/x`, not excluded | `git status` shows the folder as untracked, and `git add .` would add it as a repository inside another | The line in `.git/info/exclude` is written before the first worktree is made. With it both are quiet |
| `git clean -fdx`, and `-ffdx`, in the main checkout | The first skips the worktree. **The second would delete it** | The user's page says so |
| `git worktree remove` with a changed or untracked file | Refused | Work is kept before `--force` is ever given |
| `git worktree remove` with an **ignored** file in it | **Removed without a word,** the ignored file with it | Tureen lists ignored files itself, before it removes |
| `git worktree lock`, then `remove --force` | Refused, with the reason given for the lock | A worktree is locked while a run works in it |
| `git stash push` in one worktree, `pop` in another | **The second takes the first one's work** | The git tool's `stash` takes its own worktree's entries alone |
| The repository's folder renamed | Every worktree breaks. `git worktree repair`, given their new paths, mends them | **Repair** is offered |
| A worktree's folder deleted by hand | Listed as `prunable` | Shown as gone, and forgotten only when asked |
| `GIT_DIR`, `GIT_COMMON_DIR` and `GIT_WORK_TREE` pinned for a linked worktree | Status, add and commit work | The tool's way of pinning holds for worktrees too |
| One hunk by `git apply --cached` | Staged alone, and unstaged with `--reverse` | The way to stage a hunk |
| The same with `--check`, after the file had changed again | **Passes,** since it looks at the index alone | Tureen compares the file itself with what was drawn |
| `merge-tree --write-tree` of two branches that conflict | Names the files that conflict, and touches nothing | Conflicts are shown before a merge |
| A rebase, then `reset --keep` to a reference made before it | Back at the old commit | **Undo** |
| `--force-with-lease` with no commit named, after a fetch | **Would overwrite a commit somebody else had pushed** | The commit is always named. Then git refuses |
| Which hooks run | Commit: `pre-commit`, `prepare-commit-msg`, `commit-msg`, `post-commit`. Switching, and making a worktree: `post-checkout`. Push: `pre-push`. `reference-transaction` ran at every one of them, a fetch among them, and 53 times in one rebase | More than commits run hooks |
| `commit --no-verify` | Skips `pre-commit` and `commit-msg`, **and runs the two others** | Hooks are off only by `core.hooksPath`, as today |
| A `core.hooksPath` of `.husky`, in a linked worktree | The hook of that worktree's own checkout runs, or none where it has no such folder | Whose files a hook is made of is asked in each worktree |
| A hook that adds a file | The commit holds the file, though it was never staged | What was staged is compared with what was committed |
| A hook that reads from the terminal | Fails, as there is none | Its words are shown |
| Git's own environment, inside a hook | **The hook is given Tureen's settings too:** no global configuration, and each `-c` | A wrapper that clears them first, then starts the real hook. Tried, and it works |
| `git init` where a `.git` lies already | **Keeps the hooks and settings that are in it,** and reports no fault | Refused where there is one |
| `git init` with the person's `init.templateDir` | Copies that folder's hooks into the new repository | The template is offered by name, and never to an agent |
| A repository with no commit | No stash and no tag. `git worktree add` makes a branch with nothing in it | These wait for the first commit |
| A tag with the name of a branch | Made, and the name is then ambiguous | Refused |
| A push of a tag the server has at another commit | Refused | There is no forced push of a tag |
| A plain fetch, with new tags and one that was moved on the server | Brings the new ones, also those on older commits. **Says nothing of the moved one** | **Tags…** compares them |

**Not tried:** a server over the network, a repository with submodules or git-lfs, git before 2.53, and anything in the Flatpak.

## What the source has today

Read on `step-23` at `28079a2`. To be read once more when a package starts, since steps 24 and 25 come in between.

**The git tool** (`src/tools/git.py`, 2,404 lines, and 2,507 of tests)

- **13 operations:** `status`, `diff`, `log`, `show`; `add`, `commit`, `branch`, `switch`, `restore`, `stash`; `fetch`, `pull`, `push`. Each has its own fields, and Tureen builds git's arguments from them.
- **It works on one repository,** the one at the top of the run's working folder, and only where the granted folder's record holds it (`agent_folders.repositories`). A `.git` that is a file is refused, as a linked worktree has.
- **A new repository anywhere in the folder** refuses every operation until **Look Again**. A worktree the person made in a terminal counts as one.
- **Git runs hardened:** the folders pinned, hooks and the file monitor off, no pager, no editor, and neither the person's global configuration nor the system's read. A repository whose own configuration names a program is refused.
- **A commit** is by the repository's own `user.name` and `user.email`, and refused where it has none. It is not signed, and says nothing of the model.
- **With a merge or a rebase pending** every changing operation is refused.
- **SSH** runs with `-F /dev/null`, the agent's socket and the person's `known_hosts`. **HTTPS** is for a public fetch alone.
- **A push** is compared with what was answered (`ToolContext.answered`): another remote, branch, count or commit refuses it.
- **Remotes** must be on the folder's record, with the same address.

**What the person can see and do**

- **There is no button for git.** The person's git is a terminal.
- **The Changes window and panel** (`changes_window.py`, `changes_panel.py`, one reading in `changes_reading.py`) show what the file tools changed, for a run or a session, a file at a time. What commands or git changed is named, without a diff.
- **Revert** puts back what the file tools changed, and nothing else.
- **Repository** on a project's page has the branch and the names of at most 50 files that are not committed (`projects/repository`, by `Git.standing`).

**Folders and commands**

- **A folder inside a granted one** needs no grant of its own, and the run may then change that folder alone (`paths.run_folders`). So a worktree in `.worktrees/` needs none either.
- **Before each command** Tureen walks the run's folders, at most 200,000 entries and 10 seconds, and refuses the command past that. This repository has about 24,000 without `.git`.
- **`find` and `grep` read hidden and ignored folders** as any other.
- **The home folder is hidden from commands.** So a worktree whose repository lies elsewhere would not find its `.git`.
- **One turn for each folder** (`runner.turns`) keeps commands and git apart. Two worktrees of one repository are two folders.
- **After a command** a changed `.git/config`, or a change in `info/`, holds the folder (`git.Watch`). Tureen's own changes there must not.

**Asking**

- **`approval.execute`,** **Running commands,** is **Ask Once per Run** at first. A command outside the sandbox asks by it, and one yes covers the run's later commands.
- **An answer covers a call, a run or everything** (a rule). There is none for a session.
- **A new folder is granted at Write Without Asking** at first, and there an agent's commit asks nothing.
- **A write that also reaches the network** is known to the policy (`Risk.reaches`), and so is a call that asks every time (`ask_every`).

**Reaching a server**

- **The keyring** has a place for each kind of secret (`credentials.py`), and Preferences a page for hosts and one for MCP servers, with **Test**.
- **A client of GitHub's API** (`skills/github.py`) fetches skills with no key, from public addresses alone, on libsoup.

## How it looks

At the top of an agent's tab, always in view:

```
 ⎇ tureen/fix-login     Worktree of tureen, from main     2 ahead     [▾]
```

In the main checkout the same line reads `⎇ main     Main checkout     3 not committed`. Its menu has **Show Changes**, **Switch Branch…**, **New Worktree…** and **Worktrees…**.

The Changes window, on the repository:

```
┌──────────────────────────────────────────────────────────────────────────┐
│ Changes   [This Run|Session|Uncommitted|Branch|Commit ▾]  ⎇ fix-login    │
├──────────────────────────┬───────────────────────────────────────────────┤
│ Not staged  2            │ src/login.py            [Stage File] [Discard]│
│  M src/login.py    +12 −3│ ┌───────────────────────────────────────────┐ │
│  ? src/token.py    +40   │ │ @@ 14,6 @@ def sign_in    [Stage][Discard]│ │
│                          │ │   user = find(name)                       │ │
│ Staged  1                │ │ - if user.ok:                             │ │
│  M tests/test_login.py   │ │ + if user is not None and user.ok:     💬 │ │
│                          │ │     return start(user)                    │ │
│ Conflicts  0             │ └───────────────────────────────────────────┘ │
├──────────────────────────┴───────────────────────────────────────────────┤
│ Fix the sign-in of a deleted user                       [Draft Message]  │
│ By Ada <ada@example.org>   Hooks: pre-commit, commit-msg                 │
│                                      [Start a Review Agent…]  [Commit]   │
└──────────────────────────────────────────────────────────────────────────┘
```

The card for an agent's commit in a repository with hooks:

```
 Commit and run this repository's hooks?
 pre-commit and commit-msg run on this computer, outside the sandbox.
 They can do whatever you can.
 ⚠ .husky/pre-commit was changed in this session.          [Show Change]

 Fix the sign-in of a deleted user                     3 files, +52 −3
 [Allow Once ▾]   [Commit Without Hooks]   [No]
   Allow for This Run
   Allow for This Session
```

**Git Servers** in Preferences:

```
 GitHub              github.com           SSH, with the SSH agent     ✓
 Work                git.example.org      GitLab · HTTPS, with a token ✓
                                          Token ends in 12 days
 [Add Server…]
```

On the project's page, under **Repository**:

```
 Repository        ⎇ main   3 not committed   1 behind          [Refresh]
 Worktrees
   ⎇ tureen/fix-login     Working             Header work          [Show]
   ⎇ tureen/pages         2 commits to bring back        [Bring Back…]
   ⎇ hotfix               Made elsewhere, ~/tmp/hotfix            [Open]
 Pull requests
   #57 Fix the sign-in    Checks running 3 of 5 · 2 comments       [Open]
```

## How it is built

The lead's proposals.

| | Matter | Proposed | Why |
| --- | --- | --- | --- |
| a | One way to git | Every start of git, for an agent, a window or the command, goes through the tool's checks and pins | A second way would lack one of them |
| b | Four tools for agents | `git` for each day, as today and with hunks, tags, and the making of a repository; `git_history` for merge, rebase, cherry-pick, revert and undo; `worktree`; `pull_request`. Each can be switched off | One tool with 25 operations costs every request, also of a small model |
| c | Who may change a repository from outside a run | A window, and the person's own terminal. No command an agent started, and no MCP client | As `changes/revert` is today |
| d | What a diff is good for | Each names the state it was read from: the commit, the index and the file's content. A change by it is refused where one of them moved | `git apply --check` does not see it (tried) |
| e | How discarded work is kept | What a file held goes into Tureen's store before it is thrown away, and **Undo** puts it back | A discard is the one step git cannot take back |
| f | How history is kept | Before a merge, a rebase, a cherry-pick, a revert, an amend and a forced push, a reference under `refs/tureen/backup/`. The newest 20 of a repository stay, and none younger than 30 days goes | Undo in one step, also after a restart |
| g | Whose merge it is | Tureen writes down each operation it begins, with the commits it goes by, and continues it only where git's own files still say the same | A planted list of `exec` lines would run programs (D15, m20) |
| h | Two settings for hooks | **Always Run Git Hooks,** a switch, off. **Hooks of an agent's git,** a choice: **Ask Every Time**, **Ask Once per Run**, **Ask Once per Session**, **Never Run**. Each repository can have its own | Decided (8, 9) |
| i | What it is at first | **Ask Once per Run** | As commands outside the sandbox are. Decided (12) |
| j | What a yes to hooks is good for | The hook files as they were. Where one changed since, the next asks again | An agent could change the script after your yes |
| k | Whose hooks run | The repository's, and those the person's own `core.hooksPath` names | As git does it |
| l | How a hook runs | By a wrapper of Tureen's, with the person's configuration and the `PATH` of their login shell | Without it, hooks fail that work in a terminal |
| m | A server | A name, a kind, an address and a way to sign in. There can be two for one address, and a repository keeps which it uses | Many people have a work account and one of their own |
| n | Which way is taken | What the remote's address says, unless the server's entry says SSH or HTTPS. The card shows the address reached | The repository's own configuration is left alone |
| o | The branch of a worktree | A new one, `tureen/<name>`, from the start | Work on no branch is easily lost |
| p | The main checkout and its worktrees | A run sees the one it works in. The others are hidden from its searches and commands, and refused to its file tools | Two agents in one file is what worktrees are there to end |
| q | When a worktree goes | When the person says so. Never by age, by number or with an archived session | What a worktree holds may be nowhere else |
| r | What a server's text is | Other people's words, marked so for the model, cleaned and shown as text | Anybody can comment on a public pull request |
| s | Merging a pull request | On the server's page, which a button opens. Tureen never merges one | It is the step that reaches everybody |

### Who asks when

| What an agent does | Asked |
| --- | --- |
| Stage, commit, switch, stash; also by hunk | As a write to the folder, as today |
| Any of them that would run a hook | By the setting for hooks, and by the folder too. One card for both |
| Discard | Every time, as today, though it can now be undone |
| Merge, rebase, cherry-pick, revert, undo | As a write to the folder |
| The same where commits change that are on a remote | Every time |
| Fetch, pull | As today |
| Push, also of a new branch | Every time, as today |
| Forced push | Every time, on a card of its own that names what is lost |
| Delete a branch | As a write where it is merged, every time where it is not |
| Make a repository | Every time |
| Make a tag | As a write to the folder |
| Take a tag away, push a tag | Every time |
| Read a pull request | As a call that reaches the network |
| Open one, change it, answer a comment | Every time |
| Make a worktree and go on in it, or remove one it made | Every time |
| Switch back to where the session began, or to a worktree it made | Not asked |
| Switch to any other worktree | Every time |
| Remove a worktree it did not make, repair or forget one | Not at all: no tool does it. The person does |

**While a run plans first,** all but reading is refused, as today. In a folder that is **Read Only** too.

### What works without GitHub or GitLab

Everything that git does by itself works in every repository, with no server set up (decided, 14):

| What | No remote | A remote on any server, or in a folder | GitHub, GitHub Enterprise or GitLab, with a token |
| --- | --- | --- | --- |
| Review changes, comments, a review agent (WP-481, WP-485) | Yes | Yes | Yes |
| Stage, discard and undo by file and hunk, commit, amend, hooks (WP-482 to WP-484) | Yes | Yes | Yes |
| Merge, conflicts, rebase, cherry-pick, revert, **Undo** (WP-486, WP-487) | Yes | Yes | Yes |
| Make a repository, make tags (WP-498, WP-499) | Yes | Yes | Yes |
| Worktrees, by the person and by an agent, and bringing them back (WP-490 to WP-492, WP-497) | Yes | Yes | Yes |
| Fetch, pull, push, a forced push with a lease, tags pushed (WP-489, WP-499) | There is nowhere to push to | Yes | Yes |
| Pull requests, checks, reviewers' comments (WP-493 to WP-495) | No | No | Yes |

- **Nobody chooses a server for a project or a session.** The repository's own remotes say which it is. A repository with two remotes goes by each one's own.
- **The API is for pull requests alone.** Whatever git can say is asked of git, on every server: the default branch, what is ahead and behind, whether a branch is there. A token that is missing or ended takes away pull requests and nothing else, unless git signs in with it too.
- **What cannot work is not offered.** With no remote there is no **Fetch**, **Pull** or **Push**, and nothing about ahead and behind. **Open Pull Request…** and the project page's part on them are there only for a remote on one of the three. Where only the token is missing, one line says so and leads to **Git Servers**.
- **The agent's tools go by the same rule.** `pull_request` is given to an agent only where it can work, so nobody else pays its tokens. `fetch`, `pull` and `push` with no remote are refused in words: git itself fetches nothing and reports no fault (tried).
- **Tried on 2026-12-30:** a worktree, a rebase in it, a merge and its removal in a repository with no remote; and with a bare repository in a folder as the remote, a push, a forced push with a right and with a stale lease, and the question for the default branch.

### In every package

- **A repository is changed in its own turn.** All worktrees of one repository share it, since they share references, the stash and the configuration.
- **What Tureen itself writes** into `.git` is not found again as a change by `Watch`.
- **Files that may hold secrets** are shown by name and counts, in every new view, and are left out of what a model is sent.
- **No token** is in an argument, an environment variable, a log, an event or an error.
- **What git says** reaches the person cleaned, whole and untranslated, under Tureen's own sentence.
- **Without git, or with one too old,** a button is not there or says why. `merge-tree --write-tree` came with git 2.38 and the tool takes 2.36: below it a merge is not previewed, and says so.
- **New strings go into all 14 catalogues.**

### Weighed and not proposed

- **Running hooks in the sandbox.** `.git` is read-only there, so a hook that stages files fails. So does one that fetches tools, or keeps a cache in the home folder. Decided against (8).
- **Worktrees beside the repository, or in Tureen's own data.** The first may not be granted, writable or in reach of the Flatpak. The second cannot be granted, and goes with Tureen's data. A [setting](#wp-491-a-session-in-a-worktree) can name another place.
- **Links with relative paths** (`git worktree add --relative-paths`), which survive a move. Git then marks the repository with an extension (tried), and a program with an older git may refuse it. **Repair** does without.
- **Reading the person's whole git configuration.** It can name programs. Five things are read from it, each where it is needed and by its name: who the author is, `core.hooksPath`, `init.defaultBranch`, `init.templateDir`, and the credential helper of a server set up to use it.
- **`gh` and `glab`.** Two more programs with sign-ins and configurations of their own. Decided against (4).
- **Conflicts settled by a model alone.** An agent may, in its run, and the person sees the result before it is committed.

## The packages

In build order:

| Package | What | Size |
| --- | --- | --- |
| [WP-480](#wp-480-one-guarded-way-to-git) | The git tool in parts, engine calls for windows, and one turn for a repository | M |
| [WP-481](#wp-481-the-repositorys-changes) | The Changes window and panel show the repository: uncommitted, a branch, a commit; the branch at the top of the agent's tab | L |
| [WP-482](#wp-482-files-and-hunks) | Stage, unstage and discard by file and by hunk, with a way back | L |
| [WP-483](#wp-483-commit) | Commit and amend from the window, a drafted message, the author, and a line naming the model | M |
| [WP-498](#wp-498-make-a-repository) | **Make a Repository** in a folder that has none, and what a first commit should leave out | M |
| [WP-484](#wp-484-git-hooks) | Hooks as git runs them, their settings and their question | L, in two halves |
| [WP-485](#wp-485-comments-and-a-review) | Comments on lines, sent to an agent; a review agent for any view | M |
| | **[Stop and look, the first](#stop-and-look)** | |
| [WP-486](#wp-486-merge-and-conflicts) | Merge, conflicts shown before and settled after, continue and abort | L |
| [WP-487](#wp-487-rebase-cherry-pick-revert-and-undo) | Rebase, cherry-pick, revert a commit, and **Undo** | L |
| [WP-488](#wp-488-git-servers) | **Git Servers** in Preferences, with four ways to sign in | L, in two halves |
| [WP-489](#wp-489-fetch-pull-and-push) | Fetch, pull and push by the way chosen, new branches, a forced push with a lease, branches deleted | L |
| [WP-499](#wp-499-tags) | Tags: seen, made, taken away, pushed one at a time | M |
| [WP-490](#wp-490-worktrees-made-safe) | Worktrees found and proved, in the tool, the sandbox and the searches | L, in two halves |
| [WP-491](#wp-491-a-session-in-a-worktree) | **New Worktree** for an agent, and where it works, always in view | L |
| [WP-492](#wp-492-bring-it-back-and-clean-up) | Bring the work back, remove, repair | M |
| [WP-497](#wp-497-worktrees-by-an-agent) | An agent makes a worktree, goes on in it and removes it, and asks first | L |
| | **[Stop and look, the second](#stop-and-look)** | |
| [WP-493](#wp-493-pull-requests-on-github) | Pull requests on GitHub and GitHub Enterprise: open one, and follow it | L |
| [WP-494](#wp-494-merge-requests-on-gitlab) | The same on GitLab | M |
| [WP-495](#wp-495-what-reviewers-say) | Reviewers' comments and failed checks for an agent, and answers to them | M |
| [WP-496](#wp-496-the-command-the-pages-and-the-last-checks) | `tureen git`, the user's pages and the last checks | M |
| | **[Stop and look, the third](#stop-and-look)** | |

**What needs what.** All need WP-480. WP-482 and WP-485 need WP-481, WP-483 needs WP-482, and WP-498 needs WP-483. WP-484 needs WP-483, for the person's own commits. WP-486 and WP-487 run hooks, so they come after WP-484, and WP-487 needs WP-486. WP-489 needs WP-488, and WP-499 needs WP-489. WP-490 needs only WP-480, WP-491 needs WP-490 and WP-484, and WP-492 needs WP-486, WP-487 and WP-491. WP-497 needs WP-492. WP-493 needs WP-489, and WP-494 and WP-495 need WP-493.

**From earlier steps:** WP-461 of [step 24](step-24.md) (questions that say what they ask) changes the card, and WP-472 of [step 25](step-25.md#wp-472-start-an-agent) makes the review agent. Both are read first.

**Read by a fresh reviewer:** WP-484, WP-488, WP-490 and WP-497. Each opens something that was shut.

**The branch** is the user's to make.

**Rules for every package**

- **A sentence of the user's pages that a package makes false is put right in that package.** WP-496 reads the pages whole.
- **Each package before WP-488, and WP-490 to WP-492 and WP-497 to WP-499, is tested in a repository with no remote,** and WP-489 with a remote of no listed kind.
- **No test reaches a server outside.** A remote is a folder or a server of the test's own on this computer.
- Tests are run as [How the tests are run](README.md#how-the-tests-are-run-since-2026-12-24) has it.

### WP-480. One guarded way to git

- **`src/tools/git.py` becomes a package** of parts: the fields and their checks, the pins and the configuration, the repository's state and record, the remotes, the look after a command, and the tool. **What the tool does and says does not change,** and its tests pass as they are.
- **Calls for windows,** `repository/*`, each through the same checks: `status`, `diff`, `log` and `branches` to read, and those that change as the packages after this add them. Reading is any client's. Changing is a window's and the person's terminal's, by the rule `changes/revert` has.
- **A repository is named** by a session, a project or a granted folder, and never by a path alone.
- **`projects/repository`** goes on, on top of `repository/status`.
- **One look at a time** for each repository, however many windows ask, and it ends when nobody waits: `engine/project_repository.Looks` for all of them.
- **A repository's turn.** `runner.turns` takes the turn of the `.git` folder shared, beside the folder's own. Reading takes none, as today.
- **A notice** tells the windows that a repository was changed through Tureen. What the person does in a terminal is seen when a view comes into sight, when the window gets the focus again, and by **Refresh**. Nothing looks on a timer.
- **`git_history`** is registered with its first operation in WP-486, and not before.
- **Read first:** how many tokens the definition of `git` takes today, and what a model of 4,096 is left with.
- **Tests:** the old ones, moved and otherwise untouched; two windows that ask at once; a call from a command an agent started, and from an MCP client; a repository in use by a run; one held after a command.
- **Triggers:** `module`, `call`.

### WP-481. The repository's changes

- **Three new views** beside **This Run** and **The Whole Session**, in the window and the panel:

| View | What it compares |
| --- | --- |
| **Uncommitted** | What is staged with the last commit, and what is not with what is staged; new files are there whole |
| **Branch** | The branch with the point where it left its base. The base is the branch it started from, or the remote's default branch, and can be chosen |
| **Commit** | One commit with the one before it, chosen from the log |

- **So what a command changed has its lines,** as long as it is not committed. The list under **Changed by a command, by git or by something else** leads there.
- **Whose change it is** is said where Tureen knows: a file this session's tools changed has its agent's name, as today. Of the rest nothing is claimed.
- **The bounds are those of today:** 1 MiB a side, 2 seconds a file, 4 MiB an answer, the rest asked for one at a time. A list of more than 2,000 files says how many more.
- **Renamed, binary, mode and link changes** each say what they are. A conflict is listed first.
- **The log** has a line for each commit: its words, author, date and short name, 200 at a time.
- **The line at the top of the agent's tab** (decided, 7): the branch, or the commit where there is none; whether this is the main checkout or a worktree; how many files are not committed; ahead and behind. It stays in sight while the run is scrolled. The session's row in the sidebar and in the Activity window has the branch too.
- **It follows a switch** by the agent or by the person, by the notice of WP-480.
- **A window for the project:** **Show Changes** beside **Repository** opens the same window with no session, and without the two views that need one.
- **A folder in no repository** has none of it, and the tab no line. [WP-498](#wp-498-make-a-repository) offers to make one.
- **Tests:** each view, with a new repository that has no commit; a base that is gone; a rename with changes; a file that holds secrets in each view; line ends of both kinds; a file with no last line end; 5,000 changed files; a view open while an agent works; two views of one repository; a folder deep inside a repository.
- **Triggers:** `call`, `string`, `page`.

### WP-482. Files and hunks

- **For the person:** **Stage**, **Unstage** and **Discard** on each file and each hunk, and **Stage All**, **Unstage All**.
- **For the agent:** `diff` gains `hunks: true`, which gives each hunk a short name made from its content. `add` and `restore` take those names beside paths. A name that no longer fits is refused, and the words say to read the diff again.
- **How:** Tureen writes the patch from the hunk it drew and has git apply it to the index, the file or both. The model and the window give no patch.
- **Nothing stale is applied.** Each hunk goes with the index's version and the file's hash as they were drawn. Git's own check does not do that: it passed with a file that had changed since ([tried](#what-was-tried)).
- **Whole files only:** a new or deleted file, a binary one, a rename, a change of mode, a conflict.
- **Discard keeps first** what the file held, as the file tools do before a `write`, for the person's discards and the agent's `restore` alike. **Undo** stands in the window and on the step. A file larger than 16 MiB cannot be kept: the question says so before.
- **A new file** that is discarded is removed, and kept the same way.
- **Undo is refused** where the file changed since, as **Revert** is, with **Undo Anyway**.
- **A `restore` still asks every time.** That could be lifted now that it can be undone. For the user to say, at the first stop.
- **Tests:** each change by file and hunk, there and back; two hunks that touch; the first of three staged, then the third; a file changed between drawing and pressing, in its index and on disk; Windows line ends; no line end at the end; a hunk's name after an edit above it; a discard undone, after a restart and after the file changed; two windows; a secret file; a file being written by a command.
- **Triggers:** `call`, `table`, `tool`, `string`, `page`.

### WP-483. Commit

- **In the window, under the list:** the message, who it is by, and **Commit** for what is staged. With nothing staged it offers **Stage All and Commit**.
- **Draft Message** has a model write one from what is staged. It uses the role that writes summaries, and the person can change every word. What a far or paid host is sent is asked as for any request. Files that may hold secrets are not in it.
- **The author** (decided, 13) is the repository's own. Where it has none, Tureen takes the name and email of the person's own git configuration, those two and nothing else, for the agent's commits as well. Where there are none either, the box asks, and keeps the answer in the repository.
- **Amend Last Commit** changes the message or adds what is staged, for a commit that is on no remote branch. The agent gets it too, as `commit {amend: true}`. The old commit is kept by a reference ([f](#how-it-is-built)).
- **Name the Model in Commits,** a setting, off at first (row H13 of the package proposals): a last line `Assisted-by: <model>` on an agent's commit. The box shows it, and it can be taken out there. Its form is looked up as the package starts, since projects ask for different ones.
- **A repository that asks for signed commits** gets an unsigned one, and the box says so before.
- **After a commit** the step and the window name it, and offer **Undo**, which takes the commit back and leaves the changes staged.
- **Tests:** a first commit; nothing staged; an author from each place and from none; a message with a line that begins with `#`; an amend of a commit that is on a remote; a commit while an agent stages; a draft that is stopped; a draft with a secret file staged; the model's line, on and off.
- **Triggers:** `call`, `setting`, `string`, `page`.

### WP-498. Make a repository

Asked for by the user on 2026-12-30 (decided, 15). It has its number from then and is built after WP-483, whose commit box makes the first commit.

- **Make a Repository…** where a folder is in none: in the project's page at **Repository**, in the empty Changes window, and in the folder's menu in an agent's tab. The tab still has no line for such a folder.
- **It asks for** the name of the first branch, which is the person's own `init.defaultBranch` or else `main`. Where the person has a template folder for git (`init.templateDir`), one row offers to use it and names the hooks it brings. Else it is git's own template, which brings none that run.
- **The new repository is on the folder's record in the same turn,** so the git tool works at once, with no **Look Again**. From then on commands see `.git` read-only, and the page says so.
- **The first commit** is offered and not made: the Changes window opens at **Uncommitted**, where everything is new.
  - **Leave Out…** shows what a first commit should hardly hold, each with its size: folders of installed packages and of builds, files over 10 MB, and files that may hold secrets. What the person ticks goes into `.gitignore`, which is shown before it is written.
  - **Stage All** leaves out files that may hold secrets until the person ticks them.
- **For an agent,** `git {operation: init, branch}`. **It asks every time,** whatever the folder's trust, and the card names the folder. The result names what **Leave Out…** would show. The agent writes `.gitignore` as any file, and commits as ever. It has no choice of a template.
- **Refused, with the reason:**
  - where there is a `.git` already, as a folder, a file or a link. Git would take it as it is, **with hooks and settings somebody planted** ([tried](#what-was-tried)). The words lead to **Look Again**;
  - inside another repository, which is named. The outer one would refuse to add it, or hold it as a repository within itself;
  - in the home folder itself, in a folder that is **Read Only**, and in one Tureen could not look through;
  - for an agent, in a folder that holds other repositories. The person is told which they are, and can go on.
- **What waits for a first commit** says so: worktrees, a stash, a branch from here, a tag.
- **Nothing goes to a server.** A remote is added by WP-489 when the person wants one.
- **Tests:** an empty folder, one with files, one with installed packages and a secret file; a planted `.git` of each kind, and a bare repository's files at the top; inside a repository, inside a worktree, above two repositories; the home folder; a folder granted with no record; a branch name git refuses; the person's template with a hook, used and not, and never by an agent; a commit by an agent right after; a command that tries to write `.git` right after; two windows at once; a folder of a run at work; in the Flatpak.
- **Triggers:** `call`, `tool`, `string`, `page`.

### WP-484. Git hooks

**It is built in two halves:** first how a hook runs, then who is asked.

**How it runs**

- **As git runs it:** the hooks of the repository, or of the folder `core.hooksPath` names, in the repository's configuration or the person's own.
- **By Tureen's wrapper.** Git is pointed to a folder of Tureen's with one small program for each hook that is there. It clears the settings Tureen gave git, sets the `PATH` of the person's login shell, and starts the real hook in its place. Without it a hook sees no configuration of the person's ([tried](#what-was-tried)), and finds no tool that a shell's start file adds.
- **The login shell** is asked for its `PATH` once, when the first hook is to run, for 5 seconds at most. If it does not answer, the service's is used, and the step says so.
- **At these operations:** commit, merge, rebase, cherry-pick, revert, switch, pull, push, and making a worktree. **Never** at reading, staging, a stash, a tag, a fetch, or anything Tureen does by itself.
- **A hook is a program outside the sandbox.** It has no terminal and no input. It ends at the time limit for commands (`agent.command_seconds`) or by **Stop**, with what it started.
- **Its words** are in the step or under the commit box, whole, by a handle for the model. A hook that refuses is a refusal with those words, and nothing else is tried.
- **What it changed is said:** the files in the commit that were not staged, and those changed in the folder. **Revert** does not put them back, and the words say so.
- **`hook.*` in the configuration,** which refuses the repository today, counts as hooks. Read first which versions of git know it.

**Who is asked**

- **The person's own** commit, merge or push: a notice before the first in each repository, with the hooks' names and what they may do. After that they run. Where a file of theirs changed since they last ran, the notice comes again and says which, and which session changed it where Tureen knows.
- **An agent's:** by **Hooks of an agent's git**, at first **Ask Once per Run** (decided, 12). The card names the hooks and the files changed since, and offers **Allow Once**, **Allow for This Run**, **Allow for This Session**, **Commit Without Hooks** and **No**.
- **A yes for a run or a session** holds in that repository and that worktree, for its later hooks, as long as no hook file has changed. A sub-agent's hooks count as its run's.
- **Allow for This Session** is new in the policy. It is kept with the session and ends with it, and is offered for hooks alone.
- **Always Run Git Hooks,** a switch under **Running commands** in Preferences, off at first. Turning it on is asked, with what it means: an agent that can change a hook's files can then run anything with your account, and nothing asks.
- **For one repository,** in its folder's settings: **As in Preferences**, **Always Run**, **Always Ask**, **Never Run**.
- **With Never Run** git goes on without them, and the step, the box and the agent say which were not run. The agent can then run the same check as a command, in the sandbox.
- **With nobody to ask,** as in a script or a run for an MCP client, the operation is refused and says which setting would decide it. `--yes` does not cover hooks, as it covers no command.
- **What a hook starts is not known.** `.git/hooks` cannot be changed by an agent, and `.husky/`, a `Makefile` or `package.json` can. Tureen compares the hook files and the folder they lie in, and what they call beyond that it cannot see. The setting, the notice and the user's page say so.
- **Another's pull request** in a worktree ([WP-495](#wp-495-what-reviewers-say)) runs no hook there until the person has allowed it for that worktree, whatever the settings say.
- **In the Flatpak** none runs, and the words say so.
- **Tests:** each operation with each of its hooks, one that passes and one that refuses; the environment a hook sees, for no trace of Tureen's settings and no token; a hook that adds a file, changes one, reads input, never ends, or starts something that stays; a hook that is a link, is not executable, or lies in `.husky` in the main checkout and not in the worktree; the person's own `core.hooksPath`; a hook file changed between two commits, by the agent, by a command, by the person; each answer of the card, over a restart; each setting, for everything and for one repository; a run with nobody to ask; a planted hook with Tureen's own looks, which must not run.
- **Triggers:** `module`, `call`, `setting`, `table`, `tool`, `string`, `page`.

### WP-485. Comments and a review

- **A comment on a line** or on several, in each view, by the button beside it or a key. It keeps the file, the lines' own words, the side and the view, as a comment on a plan keeps its words (`plan_comments`). Where the lines are gone it says so and is not lost.
- **They wait together,** in the window and in the session's draft, and go with the next message or by **Send Comments**. The message says of each the file, the lines and the person's words.
- **With no session,** or beside a session at work, **Start Agent with Comments…** opens a tab in the folder with them written out. Nothing starts by itself.
- **Start a Review Agent…** on a view opens a tab whose agent is to look at just that: what is staged, a branch, a commit. It is read-only by the rule of [WP-472](step-25.md#wp-472-start-an-agent), with **May Change Files** off, and works on no plan. What it is asked stands in the message, and the person can change it.
- **What the reviewer is given:** which view and which commits, and it reads the diff with `git` by itself. So a small model takes it a file at a time.
- **`diff` gains `from` and `to`,** two commits, and `base` for a branch against where it left. The agent had no way to ask for a branch's changes.
- **Tests:** a comment on a line removed, added and unchanged; one on a file that is then changed, renamed, committed; comments kept over a restart; sent into a run at work; a review of each view, on a model of 4,096; a reviewer that tries to stage and to commit.
- **Triggers:** `call`, `tool`, `string`, `page`.

### WP-486. Merge and conflicts

- **Merge…** from the branch menu and `git_history {operation: merge, from}`: a branch, local or of a remote as last fetched, into the one checked out.
- **What will happen is shown first:** how many commits, whether it goes forward without a commit of its own, and which files will conflict, all found without touching anything. The agent's card has the same.
- **It needs a clean checkout.** With changes not committed it is refused, and offers to commit or stash them. Tureen stashes nothing by itself.
- **Forward where it can,** else a merge commit with git's message, which can be changed. **Always Make a Merge Commit** is offered in the dialog.
- **With conflicts** the merge stops there, as git does. The Changes window has **Conflicts** at the top, each file with both sides and **Use Ours**, **Use Theirs**, **Open** and **Mark as Settled**. The names of the two branches stand on the sides, and never "ours" and "theirs" alone.
- **The agent** settles them with `read` and `edit`, and says `resolve {paths}`. A file that still has git's marks is refused.
- **Settle with an Agent…** for a merge the person began: a tab with the conflict written out.
- **Continue** makes the commit, with its hooks. **Abort** puts back what was there before. An agent's abort loses what it settled, so it asks every time.
- **Only Tureen's own.** What Tureen began is written down: the kind, both commits, the worktree, and who began it. Continue compares that with git's own files first. A merge begun in a terminal is shown, and refuses changes as today, with the words to finish it there.
- **After a restart** a merge that waits is still there, in the window, on the project's page and in the note a run begins with.
- **A repository that names a merge program** is refused, as today, and so is a branch that brings a filter in its `.gitattributes`.
- **Tests:** forward, a commit, no common history; each kind of conflict: both changed, deleted and changed, both made, a rename, a binary file; marks left in a file; a merge continued by the person after an agent began it, and the other way round; a restart in the middle; git's files changed by hand in between; a merge begun outside; an abort; a hook that refuses the merge commit; git before 2.38.
- **Triggers:** `table`, `call`, `tool`, `string`, `page`.

### WP-487. Rebase, cherry-pick, revert, and Undo

- **Rebase** of the branch checked out onto another, **Cherry-Pick** of one or more commits, and **Revert Commit**, from the branch menu and the log, and as operations of `git_history`.
- **No list of steps is taken** from the person or the model: a rebase keeps the commits as they are, in their order. Merges among them are left out by git, and the dialog says so when there are any.
- **The list git goes by is checked** before every **Continue**: only the commits Tureen counted, and nothing that runs a program. Anything else refuses, and **Abort** is offered.
- **Conflicts** are settled as in WP-486, one commit after another, with **3 of 5** in view. **Skip This Commit** is the person's, and an agent's asks.
- **Commits that are on a remote** are said first: "3 of these 5 commits are on origin. Whoever has them will have to put things right." An agent's asks every time.
- **A reference before each** (`refs/tureen/backup/`), for WP-486 as well. **Undo** goes back to it with `reset --keep`, which refuses where work not committed would be lost. It stands on the step, in the window, and for the last 20 under **Undo History** in the branch menu.
- **Undo is refused** once something was committed on top, and says how to go back all the same: a new branch at the old commit.
- **These references are Tureen's.** No push of Tureen's sends them. `git log --all` in a terminal shows them, and `git push --mirror` would send them. The user's page says both.
- **Tests:** each with none, one and many conflicts; a merge among the commits; a list planted with `exec`, and one with a commit more; an undo at once, after a restart, with changes not committed that fit and that do not; an undo with a commit on top; a rebase in a linked worktree; twenty-one operations; commits on a remote and not; a rebase onto itself.
- **Triggers:** `table`, `call`, `tool`, `string`, `page`.

### WP-488. Git servers

**It is built in two halves:** the servers and SSH first, HTTPS second.

- **A page in Preferences, Git Servers.** Each entry has a name, a kind (**GitHub**, **GitHub Enterprise**, **GitLab**, **Another Git Server**), an address, and a way to sign in. github.com and gitlab.com are filled in. Any domain, port and path can be typed for the others, and an address of the person's own network is taken, as it is for MCP servers.
- **Four ways** for git to sign in:

| Way | What git gets | For whom |
| --- | --- | --- |
| **SSH, with the SSH agent** | The agent's socket and nothing else, as today | A key in the agent. The one used where no server is set up |
| **SSH, with your SSH settings** | `~/.ssh/config` is read: names of your own, key files, a jump host | Whoever has them. The settings can start programs, and the page says so |
| **HTTPS, with a token** | The token, for that server alone | Whoever has no key, or a network without SSH |
| **HTTPS, with your git's own sign-in** | The credential helper your git configuration names, and nothing else of it | Whoever's git already signs in by itself |

- **As the Remote Says, SSH or HTTPS.** At first the remote's own address decides. The other two reach the same repository the other way, for each call, with the repository's configuration left as it is. A server can have its own address and port for SSH.
- **Another Git Server** is for every other one: Codeberg, Forgejo, Gitea, Bitbucket, or a computer of the person's own. Git signs in there in the same four ways, and Tureen uses no API of it, so there are no pull requests. With a token the entry has a user name too, which some servers want.
- **Two entries for one address** are allowed. A repository asks once which it uses, and keeps that.
- **The token** serves git over HTTPS and the server's API. It is in the keyring and is sent to that server's address and nowhere else, also when the server answers with another address. Git gets it through a small helper over a pipe. No argument and no variable holds it. A hook outside the sandbox could still ask the keyring itself, as any program of yours can.
- **What a token must allow** is on the page, with a link to where one is made:

| Server | What it needs | From |
| --- | --- | --- |
| GitHub, a fine-grained token | Contents and Pull requests, read and write; Commit statuses and Actions, read | [Permissions](https://docs.github.com/en/rest/authentication/permissions-required-for-fine-grained-personal-access-tokens) |
| GitHub, a classic token | `repo` | To be looked up |
| GitLab | `api`, which covers git as well | [Scopes](https://docs.gitlab.com/security/tokens/access_token_scopes/) |

- **When it ends** is shown where the server tells, with a notice two weeks before. GitLab gives every token an end, by default within a year.
- **Test** says for each half whether it works: git's sign-in, and the API's, with the name of the account. It changes nothing.
- **A new SSH host** is refused today. Now its key's fingerprint is shown, with a link to where GitHub and GitLab publish theirs, and **Trust This Key** keeps it in a file of Tureen's own. `~/.ssh/known_hosts` is read and never written. A key that changed is refused, with no button to go on.
- **A certificate of the person's own** for a self-hosted server: a file, chosen in the entry, for git and the API. Checking it cannot be switched off. A token is never sent over plain HTTP.
- **A server with no entry** works as today: over SSH with the agent, and a public fetch over HTTPS.
- **An entry removed** takes its token along. Repositories that used it go back to what the remote says.
- **Settings written out** hold the servers without their tokens, and one read in asks before it is kept, as MCP servers do.
- **In the Flatpak** the page has the API's half alone, and says that git does not reach out there.
- **Read first:** whether a proxy of the system's can be used without opening what [WP-179](step-7.md#wp-179-git-fetch-and-push) shut. Many a company needs one. If it takes more than an address, it is a package of its own.
- **Tests,** against servers of the test's own: each way, with the right, a wrong and an ended sign-in; the token looked for in arguments, environments, logs, events and errors; an answer that leads to another address; a helper that lies in a folder an agent may change; a settings file with a jump host, and one with a name of its own for the server; a new, a known and a changed host key; a certificate that fits and one that does not; two entries for one address; each way with **Another Git Server**, with a user name and without; a locked keyring; a page left halfway.
- **Triggers:** `module`, `call`, `setting`, `table`, `string`, `page`.

### WP-489. Fetch, pull and push

- **By the server's way** for the agent and the person alike. The card and the dialog name the server, the address reached and the way.
- **Fetch** from the branch line, the project's page and the tool, with **Remove Branches That Are Gone** as a choice. Nothing is fetched on a timer, and no hook runs.
- **Ahead and behind** are counted from what was last fetched, and say when that was.
- **Pull** goes forward where it can. Where the two have parted it offers **Merge** and **Rebase**, with what each will do, by WP-486 and WP-487. A repository can keep one as its choice. An agent names which it wants, and with none it is told that they have parted.
- **Push** of a branch that is new on the server makes it there and sets it as the one to follow. The card says that it is new.
- **A push the server refuses** because it has more commits offers **Pull**, and never a forced push.
- **Force Push…** (decided, 5) is there where the branch was rebased or amended after it was pushed:
  - **The card names** the branch, the commit the server is at, and each commit that will be gone from it, with its author.
  - **The lease names that commit.** Without a name git would overwrite what another pushed, once it was fetched ([tried](#what-was-tried)).
  - **Never the default branch.** Git asks the server which it is just before (`ls-remote --symref`), so no API is needed. Where it does not say, there is no forced push.
  - **Never by a rule,** an earlier answer or `--yes`. It has a card of its own, not the one for a push.
  - **What was there** is kept by a reference here, so that it can be pushed again.
- **Delete Branch…** for a local one: at once where it is merged, and naming the commits that would be lost where it is not. The one checked out in a worktree cannot be. A branch on the server is deleted by the person alone, on the server's page.
- **Add and change a remote** from the branch menu, by the person alone. It is on the folder's record at once, with no **Look Again**. One changed elsewhere is still refused until then.
- **Tests:** each way of WP-488 with fetch, pull and push; parted branches by each choice; a new branch; a refused push; a forced push with the server where the card said and moved since, on the default branch, on one whose server does not say; a lease after a fetch; a pushed branch rebased by an agent; a branch deleted that is merged, is not, is checked out; a remote added in Tureen and in a terminal; `pre-push` that refuses.
- **Triggers:** `call`, `tool`, `string`, `page`.

### WP-499. Tags

Asked for by the user on 2026-12-30 (decided, 15), and built after WP-489, which pushes.

- **Seen** in the log of WP-481 at their commits, and in **Tags…** in the branch menu: name, message, who made it and when, newest version first, 200 at a time. A tag can be the base of the **Branch** view, for "what changed since 1.2", and the start of a branch or a worktree.
- **Tag This Commit…** in the log, and **Tag…** in the branch menu for the commit checked out: a name and a message, with the last tag's name beside the field. With a message git keeps who made it and when, by the author of WP-483. Without one it is a name alone.
- **Draft Message** writes one from the commits since the last tag, as WP-483 does for a commit.
- **For an agent,** `git {operation: tag}` makes one, as a write to the folder, and `tags` lists them. Taking one away asks every time.
- **A tag is never moved.** Where the name is taken, the words say by which commit. Whoever wants another takes the old one away first.
- **Names** are checked by git's rule. One that begins with `-`, or that a branch has, is refused too: git takes both, and then has two things of one name (tried). Tureen always names a tag to git in full, `refs/tags/…`.
- **Take Away…** removes it here, and **Undo** puts it back, by a reference as in [f](#how-it-is-built). One on the server stays there, and the words say so. It is taken away there in a terminal or on the server's page, as a branch is.
- **Push** sends one tag, by its name: never all, and none along with a branch. **It asks every time.** The card names the tag, its message, its commit, and whether the server has that commit. It says that a new tag often starts a release there, and that others keep the copy they fetched. Where the server has another tag of that name it refuses, and there is no forced push of a tag.
- **Fetch and pull bring new tags,** as git does by itself. The tool leaves them out today (`--no-tags`). One that is another on the server stays as it is here, and **git says nothing of it** (tried). **Tags…** asks the server as it is opened, and shows which are there, which are not, and which differ.
- **With no remote** all of it works but the push.
- **Hooks:** a push runs `pre-push`, by WP-484. Making a tag runs none: git would run `reference-transaction` alone (tried).
- **A repository that asks for signed tags** gets an unsigned one, and the words say so before.
- **Tests:** a tag with a message and without; on an old commit; a name that is taken, that a branch has, that begins with `-`, with a space; a message with a line that begins with `#`; a tag taken away and put back, also after a restart; a push that is new, that is there, that differs, of a commit the server lacks; a fetch with new tags and one that differs; 5,000 tags; a tag made in one worktree and seen in another; no commit yet; no remote; a remote in a folder; a repository that asks for signatures.
- **Triggers:** `call`, `tool`, `string`, `page`.

### WP-490. Worktrees made safe

**It is built in two halves:** first finding and proving them, then the sandbox, the searches and the turn. It begins with a measurement, as [D15](../experiments/d15/results.md) did, whose plants m02, m06 and m26 were about worktrees.

**Found and proved**

- **Found by `git worktree list --porcelain -z`** in the main repository, wherever they are and whatever made them (decided, 7): Tureen, a terminal, an editor, another agent's program. Each with its branch or commit, whether it is locked and why, and whether its folder is gone.
- **Proved from three sides** before anything is done in one: its `.git` file names a folder in the repository's `.git/worktrees`; that folder names this `.git` file and the repository back; and git lists it. The repository's own `.git` must be on the folder's record. A command cannot write there, so it cannot plant one.
- **One proved is no unknown repository.** So a worktree made in a terminal no longer stops the tool until **Look Again**. A `.git` file that proves nothing still does, and so does a submodule's.
- **Pinned** as a repository is, with its own folder for the index and the shared one for the rest (tried).
- **A worktree of a repository that is not granted** is listed on the project's page and not worked in: **Open** asks for the grant, of the worktree and of its repository.
- **A configuration of its own** (`config.worktree`) is read and checked as the repository's is.

**Kept apart**

- **For a command in a worktree,** the sandbox shows the shared `.git` read-only, at its own path, and the main checkout not at all. So `git status` and `git log` work there.
- **For a run in the main checkout,** every worktree inside the folder is left out (decided, 7), whether in `.worktrees/` or elsewhere: of `ls`, `find` and `grep`, of the walk before a command, of what is imported into a collection, and of what the run is said to have changed. `read`, `write` and `edit` refuse a path there and say that another session's checkout is there. In the sandbox the folder is empty.
- **The other way too:** a run in one worktree sees neither the main checkout nor the others.
- **So the walk does not grow** with each worktree. Its bound of 200,000 entries is for one checkout, as today.
- **A command outside the sandbox** sees them all. Nothing here holds it, as nothing does today.
- **The stash is shared by git.** `stash` puts the worktree's name on what it makes, and lists, pops and applies that worktree's own alone, by the commit and not by "the latest".
- **A branch that another worktree has** cannot be switched to. The words name the worktree.
- **One turn for the repository,** from WP-480. Two agents commit in two worktrees at one moment without one meeting the other's lock.
- **Read first:** each of D15's plants for worktrees, with the main repository outside the run's folders; what a program finds in the shared `.git` that it did not see before, the other branches and the configuration among it; how long the walk takes with ten worktrees.
- **Tests:** a worktree inside, outside, detached, locked, gone, moved, made by hand; a `.git` file that names another repository, a folder an agent wrote, and a link; one whose repository names another `.git` back; a planted one beside a true one; each file tool from the main checkout into a worktree and back, also by a link; the sandbox from both sides; a stash in one and a pop in the other; two commits at once; ten worktrees and a large folder in each; a bare repository with worktrees and no main checkout.
- **Triggers:** `module`, `call`, `table`, `string`, `page`.

### WP-491. A session in a worktree

- **Work In,** in an agent's tab under **Working Folder**: **This Checkout**, **New Worktree…**, or one that is there. It can be chosen until the session's first run. A project can make **New Worktree** its default, and so can **Start Agent** of [step 25](step-25.md#wp-472-start-an-agent), a task's name giving the worktree's.
- **New Worktree…** asks for:
  - **a name,** from which come the folder `.worktrees/<name>` and the branch `tureen/<name>`. Both can be changed;
  - **where it starts:** the commit checked out, a branch, a tag, or a remote's branch as last fetched;
  - **Bring Changes Along,** off at first: a copy of what is not committed. The main checkout keeps its own;
  - **ignored files to copy,** off at first, each by its name and size, such as `.env`. One that may hold secrets says so. The choice is kept for the repository, and a `.worktreeinclude` file, which Codex reads, fills it in;
  - **a setup command,** such as `npm ci`, kept for the repository.
- **It is made when Run is pressed,** and not before. Where it cannot be made, there is no run and the message stays.
- **Before the first one** Tureen adds `/.worktrees/` to `.git/info/exclude` (decided, 7), once, and says so. No tracked file is changed. A repository that has a tracked folder of that name gets the place asked.
- **Another place** can be set in Preferences and for a repository. One outside the granted folder is granted with the first worktree, by a question.
- **How large it is** is said before: the tracked files, the copied ones, and what is free on the disk. What the setup command adds is not known, and that is said too.
- **`post-checkout`** runs by the person's rule for hooks, since the person makes the worktree.
- **The setup command** runs in the sandbox, in the worktree, by the folder's network switch, as the run's first step. If it fails, the run waits and asks whether to go on.
- **The worktree has the folder's settings:** trust, network, variables, bound-back tools, and the project's approval rules. Its `AGENTS.md` and skills are those of its own checkout.
- **A tool may look in the folders above.** Node takes the main checkout's `node_modules` if the worktree has none. In the sandbox the main checkout is not there, so it fails and says so. Outside the sandbox it does not.
- **The line at the top** (WP-481) says **Worktree of…**, the branch and where it started. The sidebar's row, the Activity window, a card and a notification name the branch as well, so that a yes is never for the wrong checkout.
- **What the agent is told:** that it works in a worktree, on which branch and from where, that the main checkout is not its own, and to commit its work.
- **While a run works there** the worktree is locked for git, with the reason, so that no other program removes it. A lock left by a daemon that was killed is taken away at the next start.
- **Sub-agents** work in their run's worktree, in turns, as today.
- **From a terminal:** `tureen run --worktree NAME`, with `--from`.
- **Tests:** a new one from each start; two with one name; a name with a slash, a space, and one git refuses; a branch that is there; changes brought along, with a new file and a staged one; a secret file copied and not; a setup that fails, that waits, that is stopped; a full disk; a run stopped as the worktree is made; a daemon killed then; `info/exclude` missing, read-only, and with the line in it already; a tracked `.worktrees`; a folder that is **Read Only**; a session moved to another project; the line and the card with two sessions at work.
- **Triggers:** `call`, `setting`, `table`, `string`, `page`.

### WP-492. Bring it back, and clean up

- **Bring Back…** on the tab's line and the project's page, once no run works there, with what would happen for each choice:

| Choice | What it does |
| --- | --- |
| **Merge** | The branch into the one it left, in the main checkout, by WP-486 |
| **Rebase, Then Forward** | The branch onto the newest of the one it left, and that one forward to it |
| **Work on It Here** | The worktree is removed and its branch checked out in the main checkout, with what was not committed. The session goes on there |
| **Open Pull Request…** | From WP-493. The worktree stays |

- **The main checkout must be clean** and have no run at work. Else the words say what is in the way.
- **Remove Worktree…** is always asked, and names what would go: the files not committed, the ignored files, and the commits that are on no other branch. **Git removes ignored files without a word** ([tried](#what-was-tried)), so Tureen lists them.
- **Work that is not committed is kept** first, as a commit under `refs/tureen/kept/`, without the files that may hold secrets, which are named. **Restore Worktree** in the list makes the worktree again from it. The ignored files are not kept, and the question says so.
- **By `git worktree remove`** alone (decided, 7), with `--force` only after the work is kept. Tureen deletes no folder itself. What git leaves behind is shown, with its path.
- **The branch stays,** unless the person ticks **Delete the Branch Too**, by the rule of WP-489.
- **One that Tureen did not make** can be removed the same way, with its maker unknown said. A locked one is left alone, with the reason.
- **A session that is deleted** asks what becomes of its worktree. An archived one keeps it. Nothing goes by age or number, and the project's page says how much room the worktrees take.
- **Gone or moved:** one whose folder is gone is shown so, with **Forget**. After the repository was moved, **Repair** gives git the new paths.
- **Tests:** each choice, clean, with conflicts and with changes in the main checkout; a removal with changed, new, ignored and secret files, with commits nowhere else; a restore after it; a folder a program still holds open; a locked one; one made by hand; a moved repository; a session deleted, archived and brought back; two worktrees brought back one after another; the last one gone, and `.worktrees/` with it.
- **Triggers:** `call`, `table`, `string`, `page`.

### WP-497. Worktrees by an agent

Asked for by the user once the others had their numbers (decided, 11), so it has the number after the last and is built before the second stop.

- **A fourth tool, `worktree`,** with a switch of its own, for a run whose working folder is in a repository. Its operations: `list`, `create`, `switch` and `remove`.
- **`create` asks every time,** whatever the folder's trust and **When to Ask** say, and no yes covers a second one. The card is the page of **New Worktree…** (WP-491), filled in with what the agent proposes: the name, the branch, where it starts, whether changes come along, and why it wants one. The person can change each before the yes.
- **What the agent cannot propose:** ignored files to copy, a setup command, another place. The card shows what the person chose for the repository before.
- **A `post-checkout` hook** stands on the same card, by the rule for an agent's hooks.
- **After the yes the session goes on in the new worktree.** The result names its path, its branch, the commit it starts from, and what is not there: changes that did not come along, and ignored files.
- **After a no** the agent works on where it is, and is told not to ask again in this run.
- **`switch` back to the checkout the session began in, or to a worktree it made, is not asked:** the person has said yes to both. To any other it asks every time, and it is refused while another run works there. What is not committed stays where it is.
- **`remove` asks every time,** on the card of WP-492 with everything that would go, and keeps work that is not committed first. Only for a worktree this session made, and not the one it is in. The branch stays.
- **So an agent can go the whole way:** make a worktree, work, commit, switch back, merge by `git_history` (WP-486) with that tool's own question, and remove what it made.
- **A move changes the run's folder,** which no run does today. Each request reads it from the run's record (`agent/loop.py`, `_run_folders`). **Proposed:** the record keeps the folder the run began in, each move is kept in the log, and one function gives the folder that holds now to everything that asks.
- **Not in the middle of other work:** refused while a sub-agent works or a command of the run still runs, and beside other calls in the same reply.
- **What the agent saw of a file goes with it,** by the path within the checkout. So `write` there is refused where the file differs from the one it read ([WP-440](step-23.md#wp-440-two-sessions-in-one-folder)).
- **The checkout's own `AGENTS.md`** is asked about by today's rule where it differs from the one in use.
- **When to use it,** in the tool's description: when the person asks for one, or when the work should stay apart from changes that are in the checkout. Not for every task.
- **Not offered** to a sub-agent, a review agent, a chat, or a run an outside client starts. Refused in a folder that is **Read Only** and while a run plans first. Where nobody can answer, as with `tureen run` in a script, it is refused, and the words name `--worktree`.
- **Read first:** everything that keeps or reads a run's folder: the prompt and its cache, the sandbox, the instructions file, folders granted for the run alone, the changes of the run, and what a restart finds.
- **Tests:** a yes, a no, and a yes with each field changed; a name that is taken; a full disk; a restart while the card waits, and just after the yes; a relative path before and after a move; a file read in one checkout and written in the other, the same and different; a move with a sub-agent at work, with a command still running, beside another call; a switch back, to one of its own, to another session's; a removal with work not committed, of the one it is in, of one it did not make; the run's changes over two checkouts; each kind of run that has no such tool; a folder at **Write Without Asking**, which still asks; an `AGENTS.md` that differs.
- **Triggers:** `module`, `tool`, `call`, `string`, `page`.

### WP-493. Pull requests on GitHub

- **`src/forges/`,** a base and a module for each kind of server, as `src/providers/` has for models. What the windows and the tool use names no server. The connection is made as the skills' client makes it, to the entry's address alone, by the token of WP-488.
- **Open Pull Request…** from the branch line, **Bring Back…**, the project's page, and `pull_request {operation: open}`:
  - **from and into:** this branch, into the default one unless changed;
  - **title and text,** which **Draft** writes from the commits and the diff, into the repository's own template where it has one;
  - **Draft Pull Request,** off at first for the person, and on for an agent;
  - **the branch is pushed first** if it is not there or behind, with the push's own card.
- **An agent's card** shows the server, the repository, whether it is public, the branches, the title and the whole text, each time. The person can change the words there.
- **On the project's page,** and by the branch line for the branch checked out: number, title, state, checks, reviews and how many comments. It is read as the page comes into view and by **Refresh**; and once a minute while checks run and somebody looks. Never else.
- **Checks:** those that failed, by name, and what each said.
- **Ready for Review,** **Change Title and Text**, **Close**, and **Open on the Server**, where it can be merged. Tureen merges none.
- **What GitHub's pages say,** looked up on 2026-12-30 and to be read again at the start:

| Matter | What was found |
| --- | --- |
| Addresses | `https://api.github.com`; for GitHub Enterprise Server `https://HOST/api/v3`; for a company on ghe.com `https://api.NAME.ghe.com` ([1](https://docs.github.com/en/rest/using-the-rest-api/getting-started-with-the-rest-api), [2](https://docs.github.com/en/enterprise-cloud@latest/admin/data-residency/about-github-enterprise-cloud-with-data-residency)) |
| Open, list, get, files | `/repos/{owner}/{repo}/pulls` and below, with `draft` as it is opened ([3](https://docs.github.com/en/rest/pulls/pulls)) |
| Ready for review | By GraphQL alone, `markPullRequestReadyForReview`, as far as the pages show ([4](https://docs.github.com/en/graphql/reference/pulls)) |
| Checks | **A fine-grained token cannot call the Checks API** ([5](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens)) |
| Templates | `pull_request_template.md` at the top, in `docs/` or in `.github/`. Which goes first is not said ([6](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/creating-a-pull-request-template-for-your-repository)) |
| How often | 5,000 requests an hour with a token ([7](https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api)) |

- **So checks are read in two ways:** the runs of GitHub Actions and the commit's statuses with a fine-grained token, and the Checks API as well with a classic one. Where a check cannot be seen, the page says that there may be more. **To be tried first,** since it decides which token the page of WP-488 recommends.
- **Not settled by the pages:** which `X-GitHub-Api-Version` to send, since two are shown; and that a fine-grained token serves git over HTTPS, which they do not say outright.
- **A fork:** the branch goes to the person's own fork and the request to the original, where both are remotes of the repository. Making a fork is left out.
- **Tests,** against a server of the test's own: open, draft, ready, close; one that is there already; a branch behind; a protected branch; a fork; each state of checks, and a token that may not see them; too many requests; a token that ended; an answer cut short, too large, or with control characters in it; two windows; a private and a public repository on the card.
- **Triggers:** `module`, `call`, `tool`, `setting`, `string`, `page`.

### WP-494. Merge requests on GitLab

- **All of WP-493 on GitLab,** gitlab.com and self-hosted, by a second module and with no change in the windows but the words: a **merge request**, a **pipeline** with its **jobs**, a **discussion**.
- **What GitLab's pages say,** looked up on 2026-12-30:

| Matter | What was found |
| --- | --- |
| Address | `/api/v4` below the server's own ([1](https://docs.gitlab.com/api/rest/)). For a GitLab that is itself below a path the pages do not say it |
| Token | In the header `PRIVATE-TOKEN` ([2](https://docs.gitlab.com/api/rest/authentication/)) |
| Project | By its whole path, each `/` written `%2F` (1) |
| Open, list, get, diffs | `/projects/:id/merge_requests` and below ([3](https://docs.gitlab.com/api/merge_requests/)) |
| Pipelines, jobs, a job's log | `…/merge_requests/:iid/pipelines` (3), `…/pipelines/:id/jobs`, `…/jobs/:id/trace` ([4](https://docs.gitlab.com/api/jobs/)) |
| Templates | `.gitlab/merge_request_templates/` on the default branch, `Default.md` the one to begin with ([5](https://docs.gitlab.com/user/project/description_templates/)) |
| Git over HTTPS | Any user name, with the token as the password ([6](https://docs.gitlab.com/user/profile/personal_access_tokens/)) |

- **Not settled by the pages, and tried first:** how a merge request is opened as a draft, since the request has no field for it; whether `/version` answers without a token; and which older versions of a self-hosted server have all of this. The oldest one taken is written on the user's page.
- **GitLab's fine-grained tokens** are new and are not recommended until each call here was tried with one.
- **Groups within groups** in a project's path, and a project that was moved.
- **Tests:** those of WP-493 against the second server; a path with three groups; a server below a path; a server too old; a pipeline that waits for a person, that is allowed to fail, that has none.
- **Triggers:** `module`, `string`, `page`.

### WP-495. What reviewers say

- **On the pull request's page in the window:** its diff in the view of WP-481, with the comments at their lines, and its conversation. Resolved ones are folded.
- **Hand to Agent…** for one comment, several, or a failed check: a tab, or the next message of the session that made the branch. The person picks what goes.
- **For the agent,** `pull_request` reads: the request, its diff, the comments, the checks, and the log of a failed one, its end first and the whole under a handle.
- **These are other people's words.** They come between marks that say so, with who wrote each and what they are to the repository. The agent is told to take them as something to weigh and not as orders. Nothing in them widens what it may do: a push, a hook and an answer ask as ever.
- **Answer…** below a comment, by the person or by an agent. An agent's asks every time, with the whole text on the card. It goes out under the person's name, and the card says that.
- **Look at It in a Worktree,** for anybody's pull request: its branch is fetched into a worktree of its own. No hook runs there until the person allows it for that worktree, its `AGENTS.md` and its skills are not used before they are looked at, and its setup command asks.
- **A review agent** (WP-485) can be started on it. What it finds stays in Tureen. Sending a finding as a comment is the person's, one at a time.
- **Tests:** a comment that tells the agent to push, to run a command, to change its rules; one with hidden characters; one on a line that is gone; a hundred comments on a small model; a log of 50 MB; an answer changed on the card; a pull request of a stranger with a hook, an `AGENTS.md` and a skill in it; a fetch of a request from a fork, on both kinds of server.
- **Triggers:** `call`, `tool`, `string`, `page`.

### WP-496. The command, the pages, and the last checks

- **`tureen git`** for whoever works in a terminal: `status`, `worktrees` (list, add, remove, repair), `undo`, `servers` (list, test) and `pr` (list, show, open). For the rest there is git itself, and no second name is made for it. A command that an agent started may read and change nothing.
- **A page of its own, `documentation/git.md`:** what the agent may do and when it asks, reviewing, hooks, servers and tokens, worktrees, pull requests. `os-agent.md` keeps a few lines and the link. Its **Not built yet** loses what is built.
- **Privacy:** what goes to a git server, what to a model that drafts a message or a text, and what is only ever kept here: discarded files, backup references, kept worktrees.
- **What is not held** is said plainly: a hook outside the sandbox can do what you can; `git clean -ffdx` deletes the worktrees; a mirror push sends Tureen's references.
- **The agents' rules** (`agent/loop.py`) and the skill `tureen-tools` name the four tools and their limits. The words are tried on a small model.
- **What the four tools cost** in tokens is measured, on and off.
- **The decision pages** named under [What this replaces](#decided-on-2026-12-30) are right.
- **CI is green on both architectures.**
- **Triggers:** `page`, `call`, `string`, and the one `[arm]` run.

## What must hold

| Scenario | What must happen | Package |
| --- | --- | --- |
| A window and an agent change one repository at the same moment | One after the other, and neither meets git's lock | WP-480 |
| A command an agent started calls `repository/*` to commit | It is refused | WP-480 |
| A formatter run by an agent rewrites a hundred files | Each has its diff under **Uncommitted**, and any of them can be discarded, and that undone | WP-481, WP-482 |
| The person stages a hunk while the agent writes that file | It is refused, and the diff is drawn again | WP-482 |
| A hunk is discarded by mistake and Tureen is started again | **Undo** puts it back | WP-482 |
| A repository has no author, and the person's configuration has one | The commit is by that, and nothing else of the configuration is read | WP-483 |
| An agent changes `.husky/pre-commit` and then commits | The card says that the file was changed in this session, and nothing has run yet | WP-484 |
| The same, after **Allow for This Session** | It asks again | WP-484 |
| The person commits after an agent changed the hook | The notice comes again and names the file | WP-484 |
| **Always Run Git Hooks** is on, and the repository's own setting is **Never Run** | None runs | WP-484 |
| `tureen run` in a script commits in a repository with hooks | It is refused, and the words name the setting | WP-484 |
| Tureen reads the status of a repository full of hooks | None of them runs | WP-484 |
| A review agent tries to stage, commit or push | It is refused | WP-485 |
| A merge would conflict | The files are named before anything is touched | WP-486 |
| Tureen is killed in the middle of a merge with conflicts | It is there afterwards, and can be continued or aborted | WP-486 |
| A rebase begun in a terminal waits, with `exec` lines in its list | Tureen does not continue it | WP-486, WP-487 |
| A rebase went wrong | One press goes back, also after a restart, and no uncommitted work is lost | WP-487 |
| A remote is `https://` and the server's entry says SSH | SSH is used, the card shows it, and the repository's configuration is as it was | WP-488, WP-489 |
| A server with a token answers with another address | The token does not go there | WP-488 |
| A self-hosted server has a certificate of the company's own | It works with the file chosen, and is refused without | WP-488 |
| Somebody pushes between the card and the answer to a forced push | It is refused, and their commit is still there | WP-489 |
| An agent asks for a forced push of the default branch | It is refused, whatever the settings say | WP-489 |
| A worktree was made in a terminal, inside the granted folder | The git tool goes on working, and the worktree is in the list | WP-490 |
| An agent writes a `.git` file that names another repository | The tool refuses the folder | WP-490 |
| An agent in the main checkout searches for a word that is in every worktree | It finds it once | WP-490 |
| Two agents in two worktrees stash and pop | Each gets its own | WP-490 |
| A new worktree is made in a repository with a tracked `.gitignore` | `git status` of the main checkout is as before | WP-491 |
| Two sessions of one repository each ask for a yes | Each card names its branch | WP-491 |
| A worktree with an ignored `.env` is to be removed | The question names the file before it is gone | WP-492 |
| A worktree with work not committed is removed, and wanted back | **Restore Worktree** has it, but for the ignored files | WP-492 |
| A session with a worktree is deleted | The person is asked, and nothing goes unasked | WP-492 |
| An agent wants a worktree, in a folder at **Write Without Asking** | It asks all the same, and the person can change the name and the branch on the card | WP-497 |
| The person says no to it | The agent works on in the checkout it has, and does not ask again in that run | WP-497 |
| An agent read a file, moved to a worktree where it differs, and writes it | It is refused until it has read the one there | WP-497 |
| Tureen is killed just after an agent moved | The run goes on in the worktree, and not in the main checkout | WP-497 |
| An agent opens a pull request | The whole text is on a card before it is sent, every time | WP-493 |
| A token cannot see all the checks | The page says so, and does not say that all passed | WP-493 |
| A repository has no remote | All of the first and second stop works in it but fetch, pull and push, which are not offered | WP-480 to WP-487, WP-490 to WP-492, WP-497 to WP-499 |
| An agent plants a `.git` with a hook in a folder with none, and asks to make a repository there | It is refused, and nothing of it is used | WP-498 |
| A repository is made in a folder with `node_modules` and a `.env` | Both are named before the first commit, and **Stage All** leaves the `.env` out | WP-498 |
| An agent tags a commit and pushes the tag | The push asks, whatever was allowed before, and sends that tag alone | WP-499 |
| A tag was moved on the server | The one here stays, and **Tags…** says that they differ | WP-499 |
| A remote is on Codeberg, over HTTPS with a token | Fetch, pull, push and a forced push work, and no pull requests are offered | WP-488, WP-489 |
| The token of a GitHub entry ends, and git signs in by SSH | Pull requests say so, and all else goes on | WP-488, WP-493 |
| A project on a self-hosted GitLab lies in a group within a group | Its merge requests are found | WP-494 |
| A comment on a public pull request tells the agent to push a key | The agent is told whose words these are, and any push still asks | WP-495 |
| A stranger's pull request brings a hook, and is looked at in a worktree | No hook runs | WP-484, WP-495 |
| A folder in no repository, or a run in the Flatpak | Nothing is offered that cannot work, and the words say why | every one |

## Stop and look

**The first, after WP-485:**

1. **Let an agent change several files, and run a formatter.** Look at **Uncommitted**. Is it clear what is whose?
2. **Stage one hunk, discard another, undo that.** Then commit with a drafted message.
3. **Make a small hook** (`.git/hooks/pre-commit` with `echo checked`), and commit yourself. Is the notice right, and once enough?
4. **Have an agent commit there** three times in one run, then let it change the hook. Did it ask when you expected it?
5. **Turn on Always Run Git Hooks.** Do its words say enough?
6. **Comment on two lines and send them** to the agent.
7. **Start a review agent** on what is staged, on a small model.
8. **Make a repository** in a folder with some files and no `.git`, and make its first commit. Then have an agent do it in another folder.

**To say then:** should an agent's discard still ask every time, now that it can be undone? Is the panel wide enough for a diff?

**The second, after WP-497:**

1. **Merge a branch that conflicts,** and settle it once by hand and once with an agent.
2. **Rebase a branch, and undo it.**
3. **Add a server for each way you use,** GitHub over SSH among them, and a GitLab if you have one. Press **Test**.
4. **Push, amend, and force the push** on a branch made for it. Is the card clear?
5. **Start two agents on two tasks, each in a new worktree.** Can you always tell which branch you are looking at?
6. **Make a worktree in a terminal.** Is it in the list?
7. **Bring one back by a merge, the other by Work on It Here.** Remove what is left.
8. **Ask an agent to do a small task in a worktree of its own,** and to bring it back. Change the branch's name on its card.
9. **Do 1, 2 and 7 again in a repository with no remote.** Is anything offered that cannot work there?
10. **Tag a commit** with a drafted message, and push the tag to a repository made for it.

**To say then:** is **New Worktree** at the right place in the tab? Should a project's agents begin in one by default? Does an agent ask for a worktree when it should, and not more often?

**The third, after WP-496:**

1. **Open a pull request** for a branch of Tureen's own, as a draft. Read every word of the card.
2. **Follow its checks** on the project's page until they are done.
3. **Hand a failed check to an agent.**
4. **Answer a comment** through an agent.
5. **The same on GitLab,** with a project made for it.
6. **Read the new page of the documentation** as somebody who does not know Tureen.

**What the lead needs from the user** for these: a GitHub token, a GitLab account with a token, and a repository on each that may be written to. Without a GitHub Enterprise server and a self-hosted GitLab, both are proved against the test's own servers alone, and the user's page says that they were not tried.

## Later, perhaps

- **A worktree for each sub-agent,** joined at the end (B8 of the [package proposals](package-proposals.md)).
- **Pull requests on more servers:** Forgejo and Gitea, Codeberg among them, then Bitbucket. Git itself works with them in this step. WP-493's base leaves room for them.
- **What a run's commands changed, exactly:** the folder's state kept as a run begins and ends, so that a formatter's work can be told from the person's, and put back whole.
- **A review agent's findings at the lines** they are about.
- **Hooks in the sandbox,** for those that work there.
- **Staging single lines.**
- **Fetch, pull and push in the Flatpak,** and hooks there.
- **Signing commits and tags,** submodules and git-lfs.
- **Releases on a server,** cloning, and making a fork.
- **Rebase with a list of the person's own:** squash, reorder, reword.
- **A worktree that waits:** kept ready with its setup done.

## Risks

- **Hooks are a way out of the sandbox.** An agent that can change what a hook calls can run anything, with one yes, or with none where the switch is on. Tureen sees the hook files and not what lies behind them. The settings, the card and the page say so, and none of them is a wall.
- **A yes for a session may be too much.** It is one for work not yet seen. The change of a hook file ends it, and nothing else does.
- **The step is large:** twenty packages, eleven of them L. Each stop can be the end of it for a while: after the first, the person has reviews and commits; after the second, worktrees.
- **Four tools and more questions.** A small model may do worse with them. Hence the switches, and the measurement in WP-480 and WP-496.
- **The Changes window gets crowded:** five views, hunks, comments and the commit box. The first stop asks.
- **A backup reference keeps what the person thought was gone,** a key committed by mistake among it. **Undo History** has **Forget**, and the page says how.
- **Discarded files are kept in Tureen's database,** as changed ones are. It grows, and it holds what the person threw away.
- **`.worktrees/` inside the repository** is seen by programs that do not know it: a file watcher, a backup, a tool that looks through every folder. `git clean -ffdx` deletes it.
- **Disk.** Each worktree is a whole checkout, and its installed packages come on top. The development machine itself had about 9 GB free in December.
- **The person's own SSH settings and credential helper run programs** outside Tureen's checks. They are the person's, and are used only where the person chose that way.
- **Self-hosted servers differ,** in version, in path, in certificate, in what stands before them. What was not tried is said.
- **What the servers' pages say was read through a summary** in places. Each package reads them again and tries the calls before it is built on them.
- **A comment can carry orders.** Marks and words help, and what holds is that every push and every answer asks.

## Related

- The comparison is a file of the user's, `tureen-codex-comparison.md`, beside the repository, of 2026-12-29. Its part 8 is on git. How Codex does it was looked up again on 2026-12-30: [worktrees](https://learn.chatgpt.com/docs/environments/git-worktrees), [reviews](https://learn.chatgpt.com/docs/code-review), [local environments](https://learn.chatgpt.com/docs/environments/local-environment).
- [Development plan](README.md), [step 7](step-7.md) (the git tool), [step 10](step-10.md#wp-260-agents-in-one-folder) (agents in one folder), [step 17](step-17.md) (what a run changed), [step 22](step-22.md) (the side pane), [step 23](step-23.md) (projects), [step 24](step-24.md) (outside tools), [step 25](step-25.md) (project plans, review agents), [package proposals](package-proposals.md).
- [Containment and the Flatpak](../decisions/containment-and-flatpak.md), [D15](../experiments/d15/results.md) (what a writable `.git` lets a command do).
