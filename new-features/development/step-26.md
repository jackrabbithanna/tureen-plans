# Step 26: git, from reviewing changes to pull requests

Begun as a plan on 2026-12-30. This page cuts step 26 of the [development plan](README.md) into packages, WP-480 to WP-499. **Nothing is built:** the build waits for the user's word, and comes after [step 25](step-25.md), whose review agents, **Start Agent** and mirrored plans it uses. **[Step 29](step-29.md) is built before it,** between the two parts of step 25 (the user's word, 2027-01-01). It moves some of the source this page names, so this page is put right first. The numbers begin at WP-480, so that step 25 could still grow: it has taken WP-476 and WP-477, and WP-478 and WP-479 are free. The next number is WP-500.

It follows from a [comparison with Codex](#related), which found git the largest gap between the two as places to write code.

| Part | What it holds |
| --- | --- |
| [What the user asked for](#what-the-user-asked-for) | The step, in a few lines |
| [Decided on 2026-12-30](#decided-on-2026-12-30) | What the user decided, and which older decisions it replaces |
| [The reviews of this plan](#the-reviews-of-this-plan) | What four reviews the user brought changed |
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
| 16 | **Worktrees of one repository may read each other's staged, stashed and committed work,** and the user's page says so. A repository of its own for each is not built. For somebody else's pull request the shared `.git` is hidden from commands until the person allows it ([WP-490](#wp-490-worktrees-made-safe), [WP-495](#wp-495-what-reviewers-say)). | "I agree with your proposal. Keep Git's shared repository model and document the implications clearly." |
| 17 | **This step is fitted to step 25 as it is now,** by the points of a [third review](#the-third). | "there are opportunities to update step-26.md to gel most effectively and provide tight plan to git integration" |
| 18 | **A project can have tokens of its own,** beside the servers in Preferences, which stay as they are ([WP-488](#a-token-for-a-project)). | "so one could give each project a token with only access to the particular repos being worked on. It's ok to keep the global settings, just want the per-project option." |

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

## The reviews of this plan

### The first

The user brought a review on 2026-12-30, to be worked in. Its trials of git were made again here with git 2.53, and what it says of the source was read there. All of them held. What it changed:

| Matter | What was wrong or missing | Now | Package |
| --- | --- | --- | --- |
| **Undo of history** | `reset --keep` drops what is staged, without a word | Refused while anything is staged | WP-487 |
| **Ignored files** | A clean checkout can hold an ignored file that the other side brings, and git writes over it | Tureen looks for them itself, before each operation | WP-480, WP-486, WP-487, WP-489, WP-492 |
| **Who may read** | "Any client" was wrong, and against today's rule | A table of who may read and change | WP-480 |
| **Hooks** | They need git's input; a failed one does not mean that nothing happened; another checkout brings other hooks; what they print may be secret | Each has its rule | WP-484 |
| **Worktrees** | A tracked `.gitignore` can undo the exclusion; the stash cannot be popped by its commit; a commit on no branch goes with its worktree | Looked at before and after; a record of each stash; a reference | WP-490 to WP-492 |
| **A run and its worktree** | Two presses of **Run** on one task could make two worktrees | The run is stored first, holds the task, and then the worktree is made | WP-491 |
| **A restart** | The page promised that a killed run goes on. Tureen closes it as failed | The session keeps its worktree for its next run | WP-497 |
| **Staged by somebody else** | An agent's commit would take it along | The card names it, and asks | WP-483 |
| **Amending what was pushed** | WP-483 refused it and WP-489 expected it | One rule in four cases | WP-483 |
| **Signing in** | One sign-in for git and the API | Two, side by side | WP-488 |
| **Servers' limits** | An incomplete diff, checks that cannot be seen, an answer that was lost | Each is said, and nothing is sent twice | WP-493 to WP-495 |
| **Small models** | Four tools at once | `git_history` is off at first | WP-486 |
| **The order** | Worktrees came after the servers | [WP-490](#wp-490-worktrees-made-safe) comes first after the first stop | [The packages](#the-packages) |

**Where this page differs from the review,** since something else was found:

- **`--no-overwrite-ignore` is not enough.** It holds for a merge that goes forward and for a switch. A merge with a commit of its own wrote over the file all the same, with the option given, and a rebase, a cherry-pick and `reset --keep` have no such option.
- **No reservation of its own for a task.** In [step 25](step-25.md#wp-465-the-store) a run holds its task from the moment it is stored. So the stored run is the reservation.
- **`find_tools` is for outside tools alone** (`tools/finding.py`), so it does not hold back Tureen's own. A switch does, and one line tells the agent of it.

### The second

Brought the same day, and taken the same way: each trial made again, each word on the source looked up. All of it held. What it changed:

| Matter | What was wrong or missing | Now | Package |
| --- | --- | --- | --- |
| **An operation that waits** | **Abort** throws away what was staged beside it, and **Continue** commits it | What is no part of it is found first. It is asked about, kept or refused | WP-486, WP-487 |
| **Worktrees in worktrees** | Removing one deletes a locked one inside it. A switch can write into another's folder | The folder of every worktree is out of bounds for the others | WP-490 to WP-492 |
| **Commits in between** | A file that comes and goes within a row of commits takes an ignored one with it | Each commit is looked at, and again after a wait | WP-480, WP-487 |
| **One file staged by two** | It would have counted as the agent's | Counted as both, and asked. A staged version is kept before it is written over | WP-482, WP-483 |
| **A stranger's pull request** | Its code would have had the folder's secrets, network and copied files | It gets none of them until the person says so, one by one | WP-491, WP-495 |
| **File tools beside git** | They wait for another lock than git and commands | One lock for a checkout, that both take | WP-480 |
| **Checkout ids** | Came with WP-490, and were needed in WP-482 | The main checkout's comes with WP-480 | WP-480, WP-490 |
| **Undo of a commit** | Could move another branch, and had no answer for the first commit | Bound to the branch and the commit | WP-483 |
| **The name `git`** | Five places in the source know the tool by its name | Gone through first, and asked of the tool instead | WP-480 |
| **What a shared `.git` shows** | "Apart" was said of what is staged, which another can read | Said as it is | WP-490 |

**What the trials showed beyond it:**

- **A rebase is worse than a merge.** `rebase --abort` and `rebase --skip` throw away what was changed and never staged, too. `merge --abort` leaves that alone.
- **Any repository inside a worktree goes with it,** not only another worktree.
- **A lock for each file does not do** for a switch that changes thousands. So the lock is the checkout's.

### The third

Brought on the evening of 2026-12-30, after [step 25](step-25.md) had grown. What it measured was measured again at `89e2e6f`, with the same figures, and what it says of the source was read there. All of it held. What it changed:

| Matter | What was wrong or missing | Now | Package |
| --- | --- | --- | --- |
| **A task and its work** | Nothing led from a task to its worktree, its commits or its request | [**Work**](#what-a-task-led-to) at each task. Its status stays apart from it | WP-483, WP-491 to WP-493 |
| **Mirrored plans** | Tureen writes them as tasks are marked. So the main checkout would hardly ever be clean, and nothing could be brought back | Git's side knows them, and [sets them aside](#wp-486-merge-and-conflicts) | WP-480 to WP-483, WP-486, WP-492 |
| **A yes and a changed task** | Git's own look passes while the task was reworded or taken out | The look of step 25 goes for each git call too | [Every package](#in-every-package) |
| **A start that waited** | A worktree, a hook and a setup for a task that was done by then | Looked at before anything is made | WP-491 |
| **Two kinds of review** | A git review knew no task. It could have begun in a new worktree, where nothing is staged | It can have a task, and begins in the checkout of what it reviews | WP-485 |
| **Long diffs** | A model gets 25 lines of 226 at a context of 4,096 | Pages, in the way of [WP-466](step-25.md#wp-466-the-agents-tools) | WP-480, WP-482, WP-485 |
| **Tokens** | Measured together at the end alone | From WP-480 on, and at each stop. What a run is offered goes by what it is for | WP-480, WP-496 |
| **A move to another worktree** | The plan, the task, the pages and the room for notes were not named | Each has its line | WP-497 |
| **A stranger's request and the project's plans** | Its code could ask for them by a command, and a yes from before would let its words into them | Refused, and asked each time | WP-495 |

**Where this page goes another way than the review:**

- **A mirrored file asks nothing where it holds just what Tureen wrote.** The review has the person settle it before a bringing back. But Tureen knows its own text by its hash, and the plan has it. So it is set back and written again after. Any other text is a question.
- **A commit is given to a task by what the run held,** and the model is asked for no number.
- **One switch for a reviewer, and not three.** [WP-467](step-25.md#wp-467-what-agents-are-told) works out how much of the section and the rules fits. The person chooses the task, and whether its result is shown.
- **Only the reading of git is offered to a reviewer.** Since [the fourth](#the-fourth) that goes for every kind of review.

**What the trials showed beyond it:**

- **A model gets the end of a diff,** and not its beginning, since a diff is cut as a command's output is. So the name of the file and its first hunks are what is missing.
- **It is cut by lines too.** At a context of 32,768 a diff of 226 lines and 13 KB is cut at 200 lines, though all of it would fit.
- **A request that was squashed on the server** leaves none of the branch's commits in the main one. So what git says is not enough to tell whether work was brought in.

### The fourth

Brought the same evening. It agrees with the three turns above and makes them more exact, and found some more. What it measured was measured again with the same result, and what it says of git was tried. All of it held. What it changed:

| Matter | What was wrong or missing | Now | Package |
| --- | --- | --- | --- |
| **A mirrored file after an operation** | The other side may have brought a text written by hand, and Tureen would have written over it | Looked at again before it is written | WP-486 |
| **The same, where the writing fails** | Nothing was said | Its old text is kept until the new one stands | WP-486 |
| **A task's commit** | One task held does not say that all of a commit is its work | **With other changes**, where Tureen knows of some | WP-483 |
| **New commits for old ones** | The pairs were to come by a hook, and hooks can be off | By one of Tureen's own, which starts none of the repository's | WP-483, WP-487 |
| **Show Its Result** | Switched off, the reviewer could still read the result with the task | Withheld there too | WP-485 |
| **`from`** | A commit in `diff`, and the place to go on in a long answer | `cursor` for the place, in step 25 as well | WP-480 |
| **Very long output** | Of more than 8 MiB the middle is gone, and no page can give it | Each file is read by itself, and what cannot be given is named | WP-480, WP-485 |
| **A model of 4,096** | "Cannot" was said of every set of tools, and measured for one | The request as it is put together decides | WP-480 |
| **Brought in** | A request that was merged spoke for later commits as well | Counted by the commits it held | WP-483, WP-493 |
| **What a reviewer may do** | One kind could commit, and runs no hook | None commits | WP-485, and step 25 |
| **What a reviewer has read** | Counted over two states of a branch | For one comparison at a time | WP-485 |
| **A hunk of several pages** | Could be staged by its name after the first | Each part says so | WP-482 |

**Where this page goes further than the review:** `cursor` goes for the plans of step 25 too, so that a model learns one way. And what lies between two commits is not kept at all: neither changes, so each page is read from git again.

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
| `reset --keep` with another file staged, and changed again after | **What was staged is gone,** with exit code 0. The file on disk stays | **Undo** is refused while anything is staged |
| An ignored file that the other branch has as a tracked one | **Written over** by a merge, a switch, a rebase, a cherry-pick and `reset --keep`. `status` was clean before | Tureen compares what comes in with what lies there |
| The same with `--no-overwrite-ignore` | A switch and a merge that goes forward refuse. **A merge with a commit of its own writes over it all the same** | The option is given where it helps, and not relied on |
| A `post-checkout` that fails | Exit code 1, **and the branch is switched, or the worktree made** | Tureen looks at what is there, after a failure too |
| A `post-commit` that fails | Exit code 0, and the commit is there | The same |
| `pre-push` | Is given each reference and commit as input | The wrapper passes git's input on |
| A hook in the configuration (`hook.<name>.command`) | Did not run with 2.53. The [manual](https://git-scm.com/docs/git-hook) describes it, for newer versions | Counted as a hook, and refused where Tureen does not know the kind |
| `!/.worktrees/` in a tracked `.gitignore` | **Goes before `.git/info/exclude`:** the worktree is shown as new, and `git add .` takes it | Looked at before and after a worktree is made |
| `stash pop` and `stash drop` with a commit's name | Refused: "is not a stash reference". `stash apply --index` takes it, and gives back what was staged as well | Applied by its commit, then dropped by its place |
| `merge-tree --write-tree` | Leaves the files and the index, **and writes objects** into `.git` | Said so, and not made where `.git` cannot be written |
| `git tag refs/tags/v1` | Makes `refs/tags/refs/tags/v1` | The short name to make and delete, the full one to look up and to push |
| A tag made again on the same commit | Another object | Tags are compared by their own object |
| A detached worktree with a commit of its own, clean, removed | Removed. **The commit is on no branch** | A reference is made first |
| `merge --abort`, `cherry-pick --abort` and `--skip`, with another file staged since | **That file is as in the last commit, in the index and on disk. A new one that was staged is deleted.** Exit code 0. What was only changed stays | What is no part of the operation is found before |
| `rebase --abort` and `--skip` | The same, **and what was only changed is gone too** | The same |
| `--continue` of each | Commits all that is staged, whatever it belongs to | Asked, by the rule for commits |
| `worktree remove`, with a locked worktree inside, in an ignored folder | **Removed, and the locked one with its work,** without `--force`. The same with a repository of its own inside | Refused |
| A switch to a branch that tracks a file below `.worktrees/live/` | **Written into that worktree,** though it is locked and `--no-overwrite-ignore` was given | Refused |
| Two commits picked, of which one adds `local.cfg` and the next deletes it | The ignored `local.cfg` is gone. The trees before and after are the same | Every commit is looked at |
| An ignored file made while a cherry-pick waits, then `--continue` | Written over | Looked at again |
| `git add` of a file whose staged version was nowhere else | No reference to that version is left | Kept first |
| `reset --soft` after a switch to another branch | Moves that other branch | `update-ref` with the branch's name and the commit it must be at. It refuses where it is not, and leaves the index and the files |
| `update-ref -d` of the branch, for the first commit | The repository is as before it, and all is still staged | **Undo** of the first commit |
| What is staged in one worktree, read from another | Can be read, by the other's index and among the objects | Said on the user's page |
| A worktree in a sandbox that hides the shared `.git` | Its files are there. Every git command ends with "not a git repository". With `.git` shown, a key deleted long ago can be read from the history | Hidden from a stranger's code |
| A merge with a changed file beside it that the branch does not touch | Merges, and leaves that file | The rule of a clean checkout is Tureen's own, and stricter |
| A rebase with the same | Refused: "You have unstaged changes" | A mirrored plan is set back before both |
| A rebase and an amend, with a `post-rewrite` hook | It is given each old commit with its new one | A task's commits are followed through both |
| The same with a folder of hooks of Tureen's own, in a repository that has hooks | The pairs come, also after a conflict and **--continue**. **No hook of the repository runs** | It does not hang on the setting for hooks |
| A rebase that leaves out a commit the other side has | It has no pair, and git says that it was skipped | Shown as there already |
| `patch-id` of a commit, before and after a clean rebase | The same | The second way to find it |
| A merge that brings another text of a file that was set back before | No conflict, and the file has the other text | Looked at again before Tureen writes |
| A revert of a merge | The commits are still among the branch's | **Brought in** does not say that the work is there today |
| A branch merged with `--squash` | None of its commits is in the other branch | The server is asked, or it is said that it cannot be told |
| A switch in one checkout | The folder git goes by is the same | A checkout's id says nothing of its branch |

**Not tried:** a server over the network, a repository with submodules or git-lfs, git before 2.53, and anything in the Flatpak.

## What the source has today

Read on `step-23` at `28079a2`. What the third review names was read again at `89e2e6f`. To be read once more when a package starts, since steps 24 and 25 come in between.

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
- **A model reads the end of what git says,** by the rule for a command's output (`runner.tail_bounds`): 200 lines and 16 KiB, and less with a smaller context. The whole is kept under a handle, for which a run needs `read_result`. Of the diffs of two files of `89e2e6f` it is given:

| The model's context | `finding.py`, 226 lines in 7 hunks | `test_find_tools.py`, 232 lines in 4 |
| --- | --- | --- |
| 4,096 tokens | The last 25 | The last 25 |
| 8,192 | The last 50 | The last 50 |
| 16,384 | The last 100 | The last 100 |
| 32,768 | The last 200 | The last 200 |
- **Of a longer output at most 8 MiB are kept,** its beginning and its end (`runner.KEPT_BYTES`). Of 9 MiB the 1 MiB in the middle was gone, for `read_result` too.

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

The card where an agent would commit more than it staged itself:

```
 Commit changes?
 Staged by this session                 3 files
 Already staged before                  2 files   src/a.py, src/b.py
 The commit will hold all five.
 [Review Staged Changes]   [Commit All]   [No]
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
 GitHub              github.com
   Git               SSH, with the SSH agent                  ✓
   Pull requests     A token, as ada                          ✓
 Work                git.example.org      GitLab
   Git               HTTPS, with a token                      ✓
   Pull requests     The same token       Ends in 12 days     ✓
 Codeberg            codeberg.org         Another Git Server
   Git               HTTPS, with a token                      ✓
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

A task in the window of a project's plan ([step 25](step-25.md#wp-469-the-window-of-a-project-plan)), with what it led to:

```
 ✓ 12  Implement the database migration                            [Review…]
       Done by        Header work, by plan v8 · Migration
       Where          ⎇ tureen/database-migration   in a worktree     [Show]
       Commits        3, and nothing left uncommitted                 [Show]
       Pull request   #184 · checks passed                            [Open]
       Brought in     Not yet, it is to go into main
       Result         The migration is written, and the way back tested.
```

The tab of a review agent, before **Run**:

```
 Reviews    ⎇ tureen/database-migration, against main             3 commits
 Task       12 · Implement the database migration, of "Release 1.0"      [×]
            [✓] Show Its Result
 Can read the repository. Changes no file.             [ ] May Change Files
```

**Git Access** on a project's page:

```
 Git Access                                              [Add a Token…]
 GitHub    Token "app only", as ada                Ends in 40 days    ✓
           For acme/app and acme/docs              Git and pull requests
 GitLab    As in Preferences, as ada                                  ✓
```

## How it is built

The lead's proposals.

| | Matter | Proposed | Why |
| --- | --- | --- | --- |
| a | One way to git | Every start of git, for an agent, a window or the command, goes through the tool's checks and pins | A second way would lack one of them |
| b | Four tools for agents | `git` for each day, as today and with hunks, tags, and the making of a repository; `git_history` for merge, rebase, cherry-pick, revert and undo; `worktree`; `pull_request`. Each can be switched off, and `git_history` is off at first | One tool with 25 operations costs every request, also of a small model |
| c | Who may read or change a repository from outside a run | A window, and the person's own terminal. No command an agent started, and no MCP client, [not even to read](#wp-480-one-guarded-way-to-git) | As `projects/repository` and `changes/revert` are today |
| d | What a diff is good for | Each names the state it was read from: the commit, the index and the file's content. A change by it is refused where one of them moved | `git apply --check` does not see it (tried) |
| e | How discarded work is kept | What a file held goes into Tureen's store before it is thrown away, and **Undo** puts it back | A discard is the one step git cannot take back |
| f | How history is kept | Before a merge, a rebase, a cherry-pick, a revert, an amend and a forced push, a reference under `refs/tureen/backup/`. The newest 20 of a repository stay, and none younger than 30 days goes | Undo in one step, also after a restart. **It keeps commits and nothing else:** what is staged and what is on disk are looked after apart |
| g | Whose merge it is | Tureen writes down each operation it begins, with the commits it goes by, and continues it only where git's own files still say the same | A planted list of `exec` lines would run programs (D15, m20) |
| h | Two settings for hooks | **Always Run Git Hooks,** a switch, off. **Hooks of an agent's git,** a choice: **Ask Every Time**, **Ask Once per Run**, **Ask Once per Session**, **Never Run**. Each repository can have its own | Decided (8, 9) |
| i | What it is at first | **Ask Once per Run** | As commands outside the sandbox are. Decided (12) |
| j | What a yes to hooks is good for | The hook files as they were. Where one changed since, the next asks again | An agent could change the script after your yes |
| k | Whose hooks run | The repository's, and those the person's own `core.hooksPath` names | As git does it |
| l | How a hook runs | By a wrapper of Tureen's, with the person's configuration and the `PATH` of their login shell | Without it, hooks fail that work in a terminal |
| m | A server | A name, a kind, an address, a sign-in for git and one for the API. There can be two for one address, and each remote keeps which it uses | Many people have a work account and one of their own |
| n | Which way is taken | What the remote's address says, unless the server's entry says SSH or HTTPS. The card shows the address reached | The repository's own configuration is left alone |
| o | The branch of a worktree | A new one, `tureen/<name>`, from the start | Work on no branch is easily lost |
| p | The main checkout and its worktrees | A run sees the one it works in. The others are hidden from its searches and commands, and refused to its file tools | Two agents in one file is what worktrees are there to end |
| q | When a worktree goes | When the person says so. Never by age, by number or with an archived session | What a worktree holds may be nowhere else |
| r | What a server's text is | Other people's words, marked so for the model, cleaned and shown as text | Anybody can comment on a public pull request |
| s | Merging a pull request | On the server's page, which a button opens. Tureen never merges one | It is the step that reaches everybody |
| t | What a worktree is known by | An id of Tureen's own, for each checkout, the main one too | A path and a branch's name can change, and be used again |
| u | What is not committed | Three things: what is staged, what is on disk, and new files. Whatever keeps or moves work keeps all three apart | Git's own ways each forget one of them |
| v | What worktrees can read of each other through `.git` | It is left as it is, and said on the user's page. Files on disk are hidden, and what was ever staged, stashed or committed is not | Hiding the others' folders in `.git` would leave their objects there to be read. Decided (16) |
| w | What a task led to | What happened is kept: the checkout, the commit it began at, the branch, the commits. Where the work is now is asked of git each time, and kept nowhere | What was kept yesterday may not hold today |
| x | A file that mirrors a plan | Tureen's own text, known by its hash. It is no agent's work, and no reason to call a checkout changed | The plan is the original |
| y | What a model is given of git | Pages from the beginning, by the one way of step 25 | It learns one way for all, and needs no `read_result` |
| z | Which operations a run is offered | By what it is for, as it begins. The daemon refuses the others all the same | Fewer tokens, and a small model tries less that is refused |
| aa | Which sign-in is taken | The token of the run's project where it has one for that server, and else the one in Preferences. Never the second because the first was refused | A narrow token that gives way to a wide one keeps nothing out |

### Who asks when

| What an agent does | Asked |
| --- | --- |
| Stage, commit, switch, stash; also by hunk | As a write to the folder, as today |
| Any of them that would run a hook | By the setting for hooks, and by the folder too. One card for both |
| Commit what this session did not stage | Every time, and the card names those files |
| Amend a commit that is on a remote | Every time; never on the default branch |
| A commit or a tag with no signature, where the repository asks for one | Every time |
| Continue an operation with more staged than belongs to it | Every time, and the card names those files |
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
| Open one, change it, answer a comment | Every time. Never by a review agent |
| A command in a worktree of somebody else's pull request | In the sandbox as today, with no secrets and no network. Outside it every time |
| Make a worktree and go on in it, or remove one it made | Every time |
| Switch back to where the session began, or to a worktree it made | Not asked |
| Switch to any other worktree | Every time |
| Remove a worktree it did not make, repair or forget one | Not at all: no tool does it. The person does |
| Commit a file that mirrors a plan which others changed too | Every time, and the card names the plan |
| Change a project's plan, a task or a result, in a worktree of somebody else's pull request | Every time, whatever was answered before |
| Any call that waits, where its task was reworded, marked done or taken out meanwhile | Once more, with **Do Not Run** first ([below](#in-every-package)) |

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

- **Nobody chooses a server for a project or a session.** The repository's own remotes say which it is. A project can only have a token of its own for it ([WP-488](#a-token-for-a-project)). A repository with two remotes goes by each one's own.
- **The API is for pull requests alone.** Whatever git can say is asked of git, on every server: the default branch, what is ahead and behind, whether a branch is there. A token that is missing or ended takes away pull requests and nothing else, unless git signs in with it too.
- **What cannot work is not offered.** With no remote there is no **Fetch**, **Pull** or **Push**, and nothing about ahead and behind. **Open Pull Request…** and the project page's part on them are there only for a remote on one of the three. Where only the token is missing, one line says so and leads to **Git Servers**, or to the project where the token is to be its own.
- **The agent's tools go by the same rule.** `pull_request` is given to an agent only where it can work, so nobody else pays its tokens. `fetch`, `pull` and `push` with no remote are refused in words: git itself fetches nothing and reports no fault (tried).
- **Tried on 2026-12-30:** a worktree, a rebase in it, a merge and its removal in a repository with no remote; and with a bare repository in a folder as the remote, a push, a forced push with a right and with a stale lease, and the question for the default branch.

### In every package

- **A repository is changed in its own turn.** All worktrees of one repository share it, since they share references, the stash and the configuration.
- **After each operation Tureen looks at what is there,** also after a failure, a stop and a time limit: the branch, the commit, the index and the worktrees, compared with before. The words say which of these it was: nothing was done; it was done; it was done and something after it failed; it was broken off, look at the repository. **Nothing is tried again by itself.**
- **No ignored or new file is written over** ([WP-480](#wp-480-one-guarded-way-to-git)).
- **What Tureen itself writes** into `.git` is not found again as a change by `Watch`.
- **A yes is for the task as it was, too.** Git's own look sees another branch or commit, and not that the task was reworded. So a call that waits is looked at by the rule of [WP-465](step-25.md#wp-465-the-store) as well, before the answer is kept: a commit and its hooks, a push of either kind, a tag's push, a worktree made or removed, a merge, a rebase, a pull request opened or changed, an answer to a comment. Where the task was reworded, marked done or taken out, the card says what changed, with **Do Not Run** first and **Run It All the Same**. Where git's state moved too, one card says both. **A changed section holds nothing back:** the agent is given it with its next request.
- **What is long comes in pages** ([WP-480](#wp-480-one-guarded-way-to-git)), in every tool of this step.
- **Files that may hold secrets** are shown by name and counts, in every new view, and are left out of what a model is sent.
- **No token** is in an argument, an environment variable, a log, an event or an error.
- **What git says** reaches the person cleaned, whole and untranslated, under Tureen's own sentence.
- **What is not shown whole says so,** at the top of the view and to the model: a list cut short, a file left out, a server's diff that is incomplete. A review of it says that it was not of everything.
- **Without git, or with one too old,** a button is not there or says why. `merge-tree --write-tree` came with git 2.38 and the tool takes 2.36: below it a merge is not previewed, and says so.
- **New strings go into all 14 catalogues.**

### Weighed and not proposed

- **Running hooks in the sandbox.** `.git` is read-only there, so a hook that stages files fails. So does one that fetches tools, or keeps a cache in the home folder. Decided against (8).
- **Worktrees beside the repository, or in Tureen's own data.** The first may not be granted, writable or in reach of the Flatpak. The second cannot be granted, and goes with Tureen's data. A [setting](#wp-491-a-session-in-a-worktree) can name another place.
- **A repository of its own for each worktree,** so that none could read another's work. It would be another architecture, with fetches between them and the disk used several times. Decided against (16).
- **Links with relative paths** (`git worktree add --relative-paths`), which survive a move. Git then marks the repository with an extension (tried), and a program with an older git may refuse it. **Repair** does without.
- **Reading the person's whole git configuration.** It can name programs. Five things are read from it, each where it is needed and by its name: who the author is, `core.hooksPath`, `init.defaultBranch`, `init.templateDir`, and the credential helper of a server set up to use it.
- **`gh` and `glab`.** Two more programs with sign-ins and configurations of their own. Decided against (4).
- **Conflicts settled by a model alone.** An agent may, in its run, and the person sees the result before it is committed.

## The packages

In build order:

| Package | What | Size |
| --- | --- | --- |
| [WP-480](#wp-480-one-guarded-way-to-git) | The git tool in parts, who may read and change, engine calls for windows, git read in pages, no ignored file written over, and one lock for git and the file tools | L, in two halves |
| [WP-481](#wp-481-the-repositorys-changes) | The Changes window and panel show the repository: uncommitted, a branch, a commit; the branch at the top of the agent's tab | L |
| [WP-482](#wp-482-files-and-hunks) | Stage, unstage and discard by file and by hunk, with a way back | L |
| [WP-483](#wp-483-commit) | Commit and amend from the window, a drafted message, the author, whose the staged files are, a line naming the model, and what a task led to | L, in two halves |
| [WP-498](#wp-498-make-a-repository) | **Make a Repository** in a folder that has none, and what a first commit should leave out | M |
| [WP-484](#wp-484-git-hooks) | Hooks as git runs them, their settings and their question | L, in two halves |
| [WP-485](#wp-485-comments-and-a-review) | Comments on lines, sent to an agent; a review agent for any view, with the task it belongs to | L |
| | **[Stop and look, the first](#stop-and-look)** | |
| [WP-490](#wp-490-worktrees-made-safe) | Worktrees found and proved, in the tool, the sandbox and the searches | L, in two halves |
| [WP-486](#wp-486-merge-and-conflicts) | Merge, conflicts shown before and settled after, continue and abort | L |
| [WP-487](#wp-487-rebase-cherry-pick-revert-and-undo) | Rebase, cherry-pick, revert a commit, and **Undo** | L |
| [WP-488](#wp-488-git-servers) | **Git Servers** in Preferences, with four ways for git to sign in and a token for the API beside them, and tokens of a project's own | L, in two halves |
| [WP-489](#wp-489-fetch-pull-and-push) | Fetch, pull and push by the way chosen, new branches, a forced push with a lease, branches deleted | L |
| [WP-499](#wp-499-tags) | Tags: seen, made, taken away, pushed one at a time | M |
| [WP-491](#wp-491-a-session-in-a-worktree) | **New Worktree** for an agent, and where it works, always in view | L |
| [WP-492](#wp-492-bring-it-back-and-clean-up) | Bring the work back, remove, repair | L |
| [WP-497](#wp-497-worktrees-by-an-agent) | An agent makes a worktree, goes on in it and removes it, and asks first | L |
| | **[Stop and look, the second](#stop-and-look)** | |
| [WP-493](#wp-493-pull-requests-on-github) | Pull requests on GitHub and GitHub Enterprise: open one, and follow it | L |
| [WP-494](#wp-494-merge-requests-on-gitlab) | The same on GitLab | M |
| [WP-495](#wp-495-what-reviewers-say) | Reviewers' comments and failed checks for an agent, answers to them, and a stranger's pull request looked at safely | L |
| [WP-496](#wp-496-the-command-the-pages-and-the-last-checks) | `tureen git`, the user's pages and the last checks | M |
| | **[Stop and look, the third](#stop-and-look)** | |

**What needs what.** All need WP-480. WP-482 and WP-485 need WP-481, WP-483 needs WP-482, and WP-498 needs WP-483. WP-484 needs WP-483, for the person's own commits. WP-486 and WP-487 run hooks, so they come after WP-484, and their records name a checkout, so they come after WP-490. WP-487 needs WP-486. WP-489 needs WP-488, and WP-499 needs WP-489. WP-490 needs only WP-480, WP-491 needs WP-490 and WP-484, and WP-492 needs WP-486, WP-487 and WP-491. WP-497 needs WP-492. WP-493 needs WP-489, and WP-494 and WP-495 need WP-493.

**From earlier steps,** read first: WP-461 of [step 24](step-24.md) (questions that say what they ask) changes the card. And of step 25:

| Package | What this step takes from it |
| --- | --- |
| [WP-465](step-25.md#wp-465-the-store) | A task's hold, its revision and state, what it was done by, and the look at a call that waits |
| [WP-466](step-25.md#wp-466-the-agents-tools) | Pages, what counts as seen, and the question before a plan is changed |
| [WP-467](step-25.md#wp-467-what-agents-are-told) | The room for a note, what a run is for, what a reviewer is told, and how a trial is judged |
| [WP-477](step-25.md#wp-477-a-sessions-own-plan) | A `read_result` that reads the session's plan alone |
| [WP-469](step-25.md#wp-469-the-window-of-a-project-plan) | The window where a task shows its work |
| [WP-472](step-25.md#wp-472-start-an-agent) | **Start Agent** and the review agent |
| [WP-473](step-25.md#wp-473-the-command) | What a command may read of a plan |
| [WP-476](step-25.md#wp-476-plans-from-files-and-files-from-plans) | Mirrored files, and the writer that must take the lock |

**Why WP-490 comes first after the first stop.** Which repository and which checkout, what they share, and one turn for all of it: every later package goes by these.

**Read by a fresh reviewer:** WP-484, WP-488, WP-490 and WP-497, since each opens something that was shut, WP-486, WP-487 and WP-492, which can lose work, and WP-495, which runs a stranger's code.

**The branch** is the user's to make.

**Rules for every package**

- **A sentence of the user's pages that a package makes false is put right in that package.** WP-496 reads the pages whole.
- **Each package before WP-488, and WP-490 to WP-492 and WP-497 to WP-499, is tested in a repository with no remote,** and WP-489 with a remote of no listed kind.
- **No test reaches a server outside.** A remote is a folder or a server of the test's own on this computer.
- Tests are run as [How the tests are run](README.md#how-the-tests-are-run-since-2026-12-24) has it.

### WP-480. One guarded way to git

**It is built in two halves:** first the parts, who may do what, the checkout's id and the pages, then the look before a change and the lock.

- **`src/tools/git.py` becomes a package** of parts: the fields and their checks, the pins and the configuration, the repository's state and record, the remotes, the look after a command, and the tool. **What the tool does and says does not change,** but for the ignored files and the pages below, and its tests pass as they are.
- **Calls for windows,** `repository/*`, each through the same checks: `status`, `diff`, `log` and `branches` to read, and those that change as the packages after this add them.
- **Who may do what,** built before any call is added:

| Who asks | Read | Change |
| --- | --- | --- |
| A window | Repositories in granted folders | The same |
| The person's own terminal | The same | The same |
| An agent, by its tools | The repository and the checkout it works in | The same, by the policy |
| A command an agent started | Refused | Refused |
| An MCP client, and a server Tureen started | Refused | Refused |

- **So reading counts as `WRITE` in `engine/calls.py`,** as `projects/repository` does today, with the reason beside it: it starts a program, and names files of a folder the caller's run may not have. These calls show far more: source, history, deleted text, names of people, addresses.
- **No ignored or new file is written over.** Before an operation that changes files, Tureen lists what would come in that is not tracked here, and compares it with what lies on disk, also where one is a folder and the other a file. Something in the way refuses, and is named. **Where several commits are applied one after another, each is looked at,** and not only the first state and the last: a file that comes with one and goes with the next takes the ignored one with it (tried). After a wait it is looked at again. **`switch` and `pull` of today's tool have this fault,** and are mended here. Between the look and git another program can still put a file there, so `--no-overwrite-ignore` is given as well where git knows it.
- **Every way a hook can run is off,** unless WP-484 turns it on: the folder of hooks, and hooks in the configuration, which newer versions of git have. A `hook.*` setting Tureen does not know refuses the repository, as today.
- **A repository is named** by a session, a project or a granted folder, and never by a path alone.
- **`projects/repository`** goes on, on top of `repository/status`.
- **One look at a time,** however many windows ask, and it ends when nobody waits: `engine/project_repository.Looks` for all of them. It goes by folder today, which is enough for one operation. From here two are one only where the operation, the checkout, the revisions, the filters and what the caller may see are the same.
- **A repository's turn.** `runner.turns` takes the turn of the `.git` folder shared, beside the folder's own. Reading takes none, as today.
- **One lock for a checkout, that file tools take too.** Today there are two kinds that know nothing of each other: `runner.turns` for commands and git, and `files.held` for a path, which `write`, `edit` and **Revert** take. So a file can change between Tureen's look and git. **Proposed:** a lock for each checkout, which file tools hold together and an operation of git that changes files holds alone, from its look to its end. It is taken in one order everywhere: repository, checkout, path. A file tool that waits says for what. **Read first:** how long that may be with a hook that runs for minutes.
- **The writer of mirrored plans takes the same lock.** By [WP-476](step-25.md#wp-476-plans-from-files-and-files-from-plans) it takes the folder's turn, and `files.replace` takes none for the path. From here it holds the checkout's lock as a file tool does, and the path's. It waits while git is at work and while a merge or a rebase waits. **The branch is looked at beside the checkout's id,** since a switch changes the one and not the other (tried).
- **The main checkout has an id from here,** in Tureen's store, with its repository and its path. Hunks, stored discards, hook approvals and undo name it. WP-490 gives one to each worktree.
- **Whatever knows the tool as `git`** is gone through first, since three more tools come:

| Where | What it goes by the name for |
| --- | --- |
| `tools/executor.py` | A git call keeps its place among a reply's calls (`_in_order`); the words on a `restore` |
| `agent/presets.py` | Whether a run is given git |
| `agent/allowance.py` | What an agent reaches: read, change, run, git |
| `agent/loop.py` | Whether a run's repository is followed |
| `tools/host.py` | The forms of git's arguments allowed in the Flatpak (`_forms`). A form that is not listed is refused there |
| The windows | `run_changes.py`, `tool_view.py`, `mcp_agents.py`, `approval_card.py` |

- **Proposed:** a tool says of itself that it changes a repository, and these ask the tool.
- **A notice** tells the windows that a repository was changed through Tureen. What the person does in a terminal is seen when a view comes into sight, when the window gets the focus again, and by **Refresh**. Nothing looks on a timer.
- **`git_history`** is registered with its first operation in WP-486, and not before.

**What a model reads of git**

Today it is the end of a long diff ([measured](#what-the-source-has-today)). From here whatever git gives comes in pages, from the beginning, as [WP-466](step-25.md#wp-466-the-agents-tools) has it for plans:

| What | One page holds | Package |
| --- | --- | --- |
| The changed files | Files, each with its counts | WP-480 |
| The diff of one file | Whole hunks. One that is too long alone comes in numbered parts | WP-480, WP-482 |
| The log | Commits | WP-480 |
| One commit | The list of its files, then each file as a diff | WP-480 |
| Conflicts | Files, then the conflicts in one | WP-486 |
| Worktrees | Entries | WP-497 |
| Comments on a pull request | Whole threads | WP-495 |
| The log of a failed check | A piece of it, the end first | WP-495 |

- **Each page says** what it is, "Page 2 of 5", of which repository and checkout, and what it was read from: a commit, what is staged, or the files on disk. It names what was left out, and has the call that goes on, written out.
- **That call has a `cursor` and nothing else beside the operation:** `git {operation: diff, cursor: "diff-47-2"}`. It stands for the reading, the checkout, what was asked and the place. `from` and `to` are the commits a `diff` compares, and never a place. One that is not known any more is refused, with how to begin again.
- **A diff of several files that does not fit** begins with their list. The model then asks for one by its path.
- **No page is cut from an output whose middle is gone.** So many files are never read as one text: first comes their list, and then each file by itself:

| What is read | How its pages stay whole |
| --- | --- |
| Between two commits | Nothing is kept. Neither changes, so each page is read from git by their names, however long the diff is |
| What is staged or on disk | The file's diff is kept for the run as it was first read. Where the file changed since, the page says so |
| The same, over 8 MiB for one file | **Cannot be given.** It is named, with its size |
| A binary file, or one that may hold secrets | The same, with the reason |

- **It needs no `read_result`.** A run may have none, or the one of [WP-477](step-25.md#wp-477-a-sessions-own-plan), which reads the session's plan alone.
- **The words of a git that failed** are still given from their end, where the fault stands.

**What a run is offered**

| The run | Of git it has |
| --- | --- |
| Works, or does a task | `git`, and the three others as they are switched on and where they can work |
| Plans first | The reading operations, until the plan is approved |
| Reviews | The reading operations alone, also of `pull_request`, whatever **May Change Files** says ([WP-485](#wp-485-comments-and-a-review)) |
| Is in a folder with no repository | `git` with `init` alone ([WP-498](#wp-498-make-a-repository)) |
| Has no server of the three kinds | No `pull_request` |
| Is in a session where a merge or a rebase of Tureen's waits | `git_history` too |

- **It is worked out as the run begins** and stays, so that the prompt is read from the cache. It changes with a move to another checkout (WP-497), and with the approval of a plan. **To be measured:** whether a planning run saves more by the shorter definition than the one request costs that is read anew after the approval. Where not, it has the whole one from the beginning.
- **The daemon refuses what a run may not do,** whatever it was offered.

**What it costs**

- **`git` is about 711 tokens today,** 17% of a context of 4,096. Beside the project's tools of step 25, which are taken as 1,000, this is left for a note in short ([WP-467](step-25.md#wp-467-what-agents-are-told)), before the note itself, any conversation, and what this step adds:

| The model's context | Five file tools and the project's | The same and `git` | The same, the session's plan and `read_result` |
| --- | --- | --- | --- |
| 4,096 tokens | 560 | 150 too few | 1,240 too few |
| 8,192 | 3,630 | 2,920 | 1,830 |

- **At 4,096 these do not fit together.** Smaller sets may: with `ls`, `read` and `grep` beside `git` and the project's tools 210 are left, with `read` and `grep` 360, and a reviewer's definitions are shorter still. **The request as it is put together decides,** by WP-467, and a run that does not fit says what takes the room. **Small Model** has no `git` to begin with.
- **Measured from here on,** and not at the end alone: after this package and at each of the three stops, together with the tools of steps 24 and 25. It is judged as in [WP-467](step-25.md#what-is-tried-and-how-it-is-judged): first whether the work was right, then what it took.
- **Tests:** the old ones, moved and otherwise untouched; two windows that ask at once; each row of the table, for each call, with a repository of another project; two different questions at once in one folder; an ignored file, a new one and a folder in the way of a switch and a pull; a repository in use by a run; one held after a command; a window that discards a file while another session writes it, a hundred times; a switch while an agent edits; two that would wait for each other; two commits of which one adds what the next deletes; each new tool in each place of the table; each kind of page at contexts of 4,096 and 32,768, to its last, with a hunk longer than one, a line longer than one, 500 files, and a file changed between two pages; a comparison of two commits with 20 MB of changes, read to its last page while the branch moves on; a file on disk with a diff of 9 MiB; a `diff` with `from`, `to` and then a `cursor`, and a cursor of an ended run; the same with no `read_result` and with the one of WP-477; each row of what a run is offered, and each call it was not offered, made all the same; a mirrored plan written while git works, while a merge waits, and as the branch is switched in the same checkout; each kind of call that waits, with its task reworded, marked done, taken out, moved, and with its section changed.
- **Triggers:** `module`, `call`, `table`.

### WP-481. The repository's changes

- **Three new views** beside **This Run** and **The Whole Session**, in the window and the panel:

| View | What it compares |
| --- | --- |
| **Uncommitted** | What is staged with the last commit, and what is not with what is staged; new files are there whole |
| **Branch** | The branch with the point where it left its base. The base is the branch it started from, or the remote's default branch, and can be chosen |
| **Commit** | One commit with the one before it, chosen from the log |

- **So what a command changed has its lines,** as long as it is not committed. The list under **Changed by a command, by git or by something else** leads there.
- **Which view opens:** **Uncommitted** from a project, and **This Run** from an agent's run.
- **Whose change it is** is said where Tureen knows: a file this session's tools changed has its agent's name, as today. Of the rest nothing is claimed.
- **A file that mirrors a project's plan** says so, with **Open Plan** and **Pause Mirroring**. While it is paused the plan goes on in Tureen and the file stays as it is. **Resume Mirroring** writes it as the plan is then.
- **The bounds are those of today:** 1 MiB a side, 2 seconds a file, 4 MiB an answer, the rest asked for one at a time. A list of more than 2,000 files says how many more. **Nobody is to think they saw everything:** the head of the view says "2,000 of 2,312 files", names what was cut, and a review agent is told the same.
- **Renamed, binary, mode and link changes** each say what they are. A conflict is listed first.
- **The log** has a line for each commit: its words, author, date and short name, 200 at a time.
- **The line at the top of the agent's tab** (decided, 7): the branch, or the commit where there is none; whether this is the main checkout or a worktree; how many files are not committed; ahead and behind. It stays in sight while the run is scrolled. The session's row in the sidebar and in the Activity window has the branch too.
- **It follows a switch** by the agent or by the person, by the notice of WP-480.
- **A window for the project:** **Show Changes** beside **Repository** opens the same window with no session, and without the two views that need one.
- **A folder in no repository** has none of it, and the tab no line. [WP-498](#wp-498-make-a-repository) offers to make one.
- **Tests:** each view, with a new repository that has no commit; a base that is gone; a rename with changes; a file that holds secrets in each view; line ends of both kinds; a file with no last line end; 5,000 changed files; a view open while an agent works; two views of one repository; a folder deep inside a repository; a mirrored plan, paused and resumed, also after a restart.
- **Triggers:** `call`, `string`, `page`.

### WP-482. Files and hunks

- **For the person:** **Stage**, **Unstage** and **Discard** on each file and each hunk, and **Stage All**, **Unstage All**.
- **For the agent:** `diff` gains `hunks: true`, which gives each hunk a short name with no meaning of its own. `add` and `restore` take those names beside paths. A name that no longer fits is refused, and the words say to read the diff again. The hunks come in pages ([WP-480](#wp-480-one-guarded-way-to-git)), and one that comes in parts has one name. Each part says so: "Part 1 of 3 of one hunk. Its name stages all three." The card for a discard shows the whole hunk, whatever the agent was given of it.
- **What a name stands for** is kept by the daemon and looked at just before it is applied: the repository and the checkout, the file, what was compared with what, both versions, the index as it was, and the place with the lines around it. **Content alone is not enough,** since the same change can stand twice in a file. After a restart the names are gone, and the diff is read again.
- **How:** Tureen writes the patch from the hunk it drew and has git apply it to the index, the file or both. The model and the window give no patch.
- **Nothing stale is applied.** Each hunk goes with the index's version and the file's hash as they were drawn. Git's own check does not do that: it passed with a file that had changed since ([tried](#what-was-tried)).
- **Whole files only:** a new or deleted file, a binary one, a rename, a change of mode, a conflict.
- **Discard keeps first** what the file held, and what was staged of it, each for itself, as the file tools do before a `write`, for the person's discards and the agent's `restore` alike. **Undo** stands in the window and on the step. A file larger than 16 MiB cannot be kept: the question says so before.
- **A staged version is kept before it is written over.** It may be nowhere else: not in a commit, and no longer on disk. So **Stage**, **Stage All**, **Unstage** and the agent's `add` keep it first, as a discard does, with **Undo**.
- **A new file** that is discarded is removed, and kept the same way.
- **Undo is refused** where the file changed since, as **Revert** is, with **Undo Anyway**.
- **A `restore` still asks every time.** **Undo** makes a mistake smaller, and it stays a step that takes work away.
- **A file that mirrors a plan** is Tureen's writing, and no part of what an agent did:

| Who | What happens |
| --- | --- |
| The person, by **Stage All** | It is taken, and named above the list with its plan |
| An agent that stages a folder, or everything | It is left out, and the answer names it |
| An agent that stages it by its path | It is staged |
| **Discard** | It is set back, and the question says that Tureen writes it again with the plan's next change, unless it is paused |

- **Tests:** each change by file and hunk, there and back; two hunks that touch; the first of three staged, then the third; a file changed between drawing and pressing, in its index and on disk; Windows line ends; no line end at the end; a hunk's name after an edit above it; the same change twice in a file, and in two; a file with one version staged and another on disk, discarded and put back, staged over and put back, unstaged and put back; a discard undone, after a restart and after the file changed; two windows; a secret file; a file being written by a command; a mirrored plan in each row, also one that was changed outside Tureen; a hunk in three parts, staged by its name.
- **Triggers:** `call`, `table`, `tool`, `string`, `page`.

### WP-483. Commit

**It is built in two halves:** first the commit, then what a task led to.

- **In the window, under the list:** the message, who it is by, and **Commit** for what is staged. With nothing staged it offers **Stage All and Commit**.
- **Draft Message** has a model write one from what is staged. It uses the role that writes summaries, and the person can change every word. What a far or paid host is sent is asked as for any request. Files that may hold secrets are not in it.
- **The author** (decided, 13) is the repository's own. Where it has none, Tureen takes the name and email of the person's own git configuration, those two and nothing else, for the agent's commits as well. Where there are none either, the box asks, and keeps the answer in the repository.
- **What an agent did not stage is never committed in silence.** Tureen knows for each file whether what is staged is this session's alone. **It is so only where nothing was staged of that file when the session first staged it, and nobody else has since.** Where one hunk is the person's and one the agent's, the file counts as both. So where the index holds anything staged by the person, by another session or before the run, whole or in part, the commit asks, whatever the folder's trust, and the card names those files, with **Review Staged Changes**. **The index is looked at again after the answer.** If it is not what the card showed, it asks anew. What a hook added is named as well, after the commit and again on the card of the next push.
- **A mirrored plan in an agent's commit** asks too, and the card names the plan, unless this session alone changed that plan since the last commit **and what is staged is a text Tureen wrote**. Else it is the work of everybody who marked a task, or of whoever edited the file.
- **Amend Last Commit** changes the message or adds what is staged. The agent gets it too, as `commit {amend: true}`. Where the commit already is decides:

| The commit is | Amending it |
| --- | --- |
| On no remote | As any commit |
| On a remote, on another branch than the default one | Asked every time. The words say that the branch must be pushed by force afterwards |
| On a remote's default branch | Refused |
| Perhaps on a remote, since nothing was fetched for long or it cannot be told | The words say so, and it asks |

- **The old commit** is kept by a reference ([f](#how-it-is-built)).
- **Name the Model in Commits,** a setting, off at first (row H13 of the package proposals): a last line `Assisted-by: <model>` on an agent's commit. The box shows it, and it can be taken out there. Its form is looked up as the package starts, since projects ask for different ones.
- **A repository that asks for signed commits** may mean a rule of somebody's company. So it takes a choice: the box has **Commit Unsigned** in place of **Commit**, and an agent asks every time. Where nobody can answer it is refused. Today the tool commits and says so after.
- **After a commit** the step and the window name it, and offer **Undo**, which takes the commit back and leaves the changes staged. It moves the branch alone, so what is staged and what is on disk stay as they are (tried). The same for an amend.
  - **It is bound to the branch and the commit** it was offered for, by `git update-ref` with both. Where the branch has moved, or another one is checked out by now, it is refused and says which. `reset --soft` would move whatever branch is checked out (tried).
  - **The first commit** can be undone too: the branch is taken away, and the repository is as before it, with everything staged.

#### What a task led to

A task of a project's plan says who did it, by which version, and with what result ([WP-465](step-25.md#wp-465-the-store)). From here it leads to the work as well.

- **What is kept, as it happens:** for each run in a repository the checkout, the commit it began at and the branch; for each commit made through Tureen its run, and its task where that is known. It stays with the task when the session is deleted, as the result does.
- **Whose commit it is:**

| The commit | Shown at |
| --- | --- |
| An agent's, whose run held or finished one task since its last commit, with nothing in it but what this run changed for that task | That task |
| The same, and other changes that Tureen knows of: staged before or by somebody else, brought along into the worktree, made while the run held another task, or added by a hook | That task, **with other changes**, and their files named |
| An agent's, with several tasks | The run. Each of those tasks shows it as **from the run that did this task** |
| The person's, of files that one task's run alone has changed | That task |
| Any other of the person's, and one made outside Tureen | The branch. It is listed there, and nothing is claimed |

- **It goes by the file and not by the line,** and by what the question before a commit knows already.
- **An amend and a rebase** make new commits for the old. For an amend Tureen knows both. For a rebase it takes the pairs from git by [a hook of its own](#wp-487-rebase-cherry-pick-revert-and-undo), so it does not matter whether the repository's hooks run. What a new commit holds is looked at again, since an amend can add other changes:

| What became of a commit | Shown |
| --- | --- |
| Git names the new one | The new one |
| It was left out, since the other side has the same change | **There already** |
| No pair, and one with the same change is found (`patch-id`) | That one |
| Neither | The old one, as "was 81a32ce, and what became of it is not known" |

- **Where the work is** is asked of git as it is shown, **commit by commit**, and kept nowhere:

| Shown | When |
| --- | --- |
| **Not committed** | Files its run changed are not committed in its checkout. Also beside one of the others |
| **Committed** | Its commits are on a branch here |
| **Pushed** | They are on the server's branch, as last fetched |
| **In review** | A pull request is open that holds them ([WP-493](#wp-493-pull-requests-on-github)) |
| **Brought in** | The branch they are to go into has them, or they were in a request when it was merged |
| **Cannot be told** | They are on no branch any more, and no request is known, as after a squash with no server to ask |

- **A merged request speaks for the commits it held,** and not for the branch. So where a task is opened again and goes on, both are seen:

```
       Commits        ✓ 2 brought into main        #184 · merged
                      ○ 1 later, not pushed
```

- **Brought in says that the work came in,** and not that it is there today. A revert takes it out and leaves the commits where they are (tried). Whether it is there, and right, is for a review.
- **The task's status is another matter.** No commit, push or merge marks a task, and no mark commits, pushes or merges. A request that was merged does not say that the task was done rightly.
- **Seen** at the task in the plan's window, where **Show** opens the changes at those commits, and by an agent in one line, where `project_plans` gives the task.
- **It works with no server** and with no remote. The worktree comes with WP-491, bringing back with WP-492 and requests with WP-493.

- **Tests:** a first commit; nothing staged; an author from each place and from none; a message with a line that begins with `#`; an amend in each of the four cases; a commit with files staged by the person before the run and during it, by another session, by a hunk; one file with a hunk by the person and one by the agent, in either order; an index that changes while the card waits; an undo with something staged and changed again since, after a switch to a branch at the same commit, after a commit on top, of the first commit, with no branch checked out; a repository that asks for signatures, with nobody to answer; a commit while an agent stages; a draft that is stopped; a draft with a secret file staged; the model's line, on and off; a mirrored plan staged by an agent, changed by it alone and by others; a commit before and after a task was marked done, with two tasks, with none; the person's commit of one run's files, of two runs', of others too; a commit in a terminal; a commit with a file staged before, one a hook added, one brought along, and one changed for the task before; an amend by the person with other files, and one that joins the work of two tasks; an undo of a task's commit; a rebase with hooks off, one that leaves out a commit the other side has, and one that waits for a conflict while Tureen starts again; a merged request and a commit after it, two requests for one task, a branch's name used again, a forced push; work that was reverted; each row of where the work is, two of them at once, with a branch deleted and a session deleted; a merge and a push, after which each status is as it was.
- **Triggers:** `table`, `call`, `setting`, `tool`, `string`, `page`.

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
- **By Tureen's wrapper.** Git is pointed to a folder of Tureen's with one small program for each hook that is there. It clears the settings Tureen gave git, sets the `PATH` of the person's login shell, and starts the real hook in its place. Beside them stands [one of Tureen's own](#wp-487-rebase-cherry-pick-revert-and-undo), which is no hook of the repository and asks nobody. Without it a hook sees no configuration of the person's ([tried](#what-was-tried)), and finds no tool that a shell's start file adds.
- **The login shell** is asked for its `PATH` once, when the first hook is to run, for 5 seconds at most. If it does not answer, the service's is used, and the step says so.
- **Git's own input reaches it.** `pre-push`, `reference-transaction` and `post-rewrite` read from it what is pushed or moved. The wrapper passes that on, and otherwise gives an empty input.
- **At these operations:** commit, merge, rebase, cherry-pick, revert, switch, pull, push, and making a worktree. **Never** at reading, staging, a stash, a tag, a fetch, or anything Tureen does by itself.
- **A hook is a program outside the sandbox.** It has no terminal, so it can ask nobody anything. It ends at the time limit for commands (`agent.command_seconds`) or by **Stop**, with what it started.
- **Its words** are in the step or under the commit box, whole for the person. **A model gets their end alone,** within the limit of a command's result, and no handle for the rest. Values of the person's environment that look like secrets are replaced, as the folder's own are in what a command prints. A hook sees the person's environment, which a command in the sandbox does not.
- **A hook that fails does not always stop git** (tried). What is there afterwards is looked at, and said:

| What happened | What is said |
| --- | --- |
| `pre-commit` or `commit-msg` refused | Nothing was committed |
| `post-commit` failed | The commit is there. The hook after it failed |
| `post-checkout` failed at a switch | The branch is switched. The hook failed |
| `post-checkout` failed as a worktree was made | The worktree is there. The hook failed. It can be used or removed |
| The time limit, or **Stop** | It was broken off. What is there now, and to look at the repository first |

- **What it changed is said:** the files in the commit that were not staged, and those changed in the folder. **Revert** does not put them back, and the words say so.
- **Hooks in the configuration** (`hook.<name>.command`), which refuse the repository today, count as hooks: they are shown, asked about, and run in git's order. **Read first** which version of git brought them, and how the wrapper stands to them: `core.hooksPath` may not reach them. Until that is known they refuse, as today.

**Who is asked**

- **The person's own** commit, merge or push: a notice before the first in each repository, with the hooks' names and what they may do. After that they run. Where a file of theirs changed since they last ran, the notice comes again and says which, and which session changed it where Tureen knows.
- **An agent's:** by **Hooks of an agent's git**, at first **Ask Once per Run** (decided, 12). The card names the hooks and the files changed since, and offers **Allow Once**, **Allow for This Run**, **Allow for This Session**, **Commit Without Hooks** and **No**.
- **It is asked about the hooks that will run,** not those that lie there now. A switch, a merge, a pull, a rebase and a new worktree can bring another `.husky/`. So Tureen compares the hook files of the commit that comes in with those the yes was for. Where they differ it asks, and shows the difference. In a rebase whose commits change them, each version is named.
- **A yes for a run or a session** holds in that repository and that worktree, for its later hooks, as long as no hook file has changed. A sub-agent's hooks count as its run's.
- **Allow for This Session** is new in the policy. It is kept with the session and ends with it, and is offered for hooks alone.
- **Always Run Git Hooks,** a switch under **Running commands** in Preferences, off at first. Turning it on is asked, with what it means: an agent that can change a hook's files can then run anything with your account, and nothing asks.
- **For one repository,** in its folder's settings: **As in Preferences**, **Always Run**, **Always Ask**, **Never Run**.
- **With Never Run** git goes on without them, and the step, the box and the agent say which were not run. The agent can then run the same check as a command, in the sandbox.
- **With nobody to ask,** as in a script or a run for an MCP client, the operation is refused and says which setting would decide it. `--yes` does not cover hooks, as it covers no command.
- **What a hook starts is not known.** `.git/hooks` cannot be changed by an agent, and `.husky/`, a `Makefile` or `package.json` can. Tureen compares the hook files and the folder they lie in, and what they call beyond that it cannot see. The setting, the notice and the user's page say so.
- **Another's pull request** in a worktree ([WP-495](#wp-495-what-reviewers-say)) runs no hook there until the person has allowed it for that worktree, whatever the settings say.
- **A review agent** runs none, whatever the settings say. It makes no commit that would need one ([WP-485](#wp-485-comments-and-a-review)).
- **In the Flatpak** none runs, and the words say so.
- **Tests:** each operation with each of its hooks, one that passes and one that refuses; the environment a hook sees, for no trace of Tureen's settings and no token; each hook that git gives input, compared with git alone; each that fails after the thing was done; a hook that prints a secret from the environment, and one that prints 50 MB; a branch and a worktree with other hooks than here; a hook in the configuration; a hook that adds a file, changes one, asks at a terminal, never ends, or starts something that stays; a hook that is a link, is not executable, or lies in `.husky` in the main checkout and not in the worktree; the person's own `core.hooksPath`; a hook file changed between two commits, by the agent, by a command, by the person; each answer of the card, over a restart; each setting, for everything and for one repository; a run with nobody to ask; a planted hook with Tureen's own looks, which must not run.
- **Triggers:** `module`, `call`, `setting`, `table`, `tool`, `string`, `page`.

### WP-485. Comments and a review

- **A comment on a line** or on several, in each view, by the button beside it or a key. It keeps the file, the lines' own words, the side and the view, as a comment on a plan keeps its words (`plan_comments`). Where the lines are gone it says so and is not lost.
- **They wait together,** in the window and in the session's draft, and go with the next message or by **Send Comments**. The message says of each the file, the lines and the person's words.
- **With no session,** or beside a session at work, **Start Agent with Comments…** opens a tab in the folder with them written out. Nothing starts by itself.
- **Start a Review Agent…** on a view opens a tab whose agent is to look at just that: what is staged, a branch, a commit. It is read-only by the rule of [WP-472](step-25.md#wp-472-start-an-agent), with **May Change Files** off. What it is asked stands in the message, and the person can change it.
- **It begins in the checkout of what it reviews,** and never in a new worktree, whatever the project's default is. In a new one nothing would be staged. So a review of another session's worktree works in that worktree, beside its agent.
- **What it was started for is kept:** the checkout by its id, both commits, and for what is not committed the index and the files as they were. Where that changes during the review, the agent is told with its next request, once for each change, and its answer says which state it is about.
- **With a task,** where there is one:
  - **It is filled in** where the branch's commits belong to a task ([WP-483](#what-a-task-led-to)). The person can choose another or none, and **[Review…]** at a task opens the same tab with its branch.
  - **The agent is given** what [WP-467](step-25.md#wp-467-what-agents-are-told) gives a reviewer of that task: its words, its section, its result and the sections for every agent, as far as there is room. **Show Its Result** is on at first. Switched off, it is a review that does not know what was claimed:
    - the result is in no note, also not in one made anew after a summary;
    - `project_plans` leaves it out of that task, and says: "The result is withheld. The person asked for a review of their own." All else of the task is given;
    - the agent is told so as it begins;
    - the tab says what this does not hold: "It can still read it in a mirrored file or in the words of a commit." Where the session has read the result before, it says that, and offers a new one.
  - **It is asked two things:** whether the work is sound, and whether it does what the task asks.
  - **Where the section changed after the work was done,** it is given it as it is now, and told by which version the work was done and that the two differ.
- **With none** it works on no plan.
- **What it read is counted by Tureen,** from the pages it was given: "Of main…81a32ce it was given 14 of 18 files, two of them in part." The agent is told this before its answer, and the line stands below the answer. So a review of a part is not taken for one of the whole.
  - **It counts for one comparison.** Where the branch moves in the middle, the count begins again for the new state, and the old one stands beside it: "10 of 18 files before that." Two parts of two states are never added up.
  - **A file counts once,** however often it was read.
  - **Two things are kept apart:** what the agent did not read, and what Tureen could not give it ([WP-480](#wp-480-one-guarded-way-to-git)): "2 not read. 1 could not be given: `data.bin`, binary."
- **What a reviewer may do,** whatever it reviews: a task, a view, or a pull request ([WP-495](#wp-495-what-reviewers-say)):

| | |
| --- | --- |
| Read the changes, and the task where there is one | Yes |
| Add tasks for what it finds | Where it has a task. It asks as in step 25, and for a pull request every time |
| Change files | With **May Change Files** |
| Stage, commit, or run a git hook | No |
| Push, or write to a server | No |
| Make or remove a worktree | No |

- **So May Change Files means files, everywhere,** also for the task's review of [step 25](step-25.md#wp-472-start-an-agent). One that could commit, and runs no hook, would go past the repository's own checks. What it may not do is not offered to it either (WP-480).
- **Whoever wants it to go on and finish the work** takes the session off its review. From then on it is an agent as any other, with the hooks and the questions of one.
- **`diff` gains `from` and `to`,** two commits, and `base` for a branch against where it left. The agent had no way to ask for a branch's changes.
- **Tests:** a comment on a line removed, added and unchanged; one on a file that is then changed, renamed, committed; comments kept over a restart; sent into a run at work; a review of each view, on a model of 4,096, with a file whose diff is longer than a page and with the `read_result` of WP-477 alone; a reviewer of each kind that tries each thing the table forbids, with **May Change Files** off and on, and then taken off its review; a project that begins in a new worktree, and a review of what is staged; one in another session's worktree, whose agent commits meanwhile; a task filled in, changed, taken off; its section changed since the work was done; the result shown and not, with the task read by `project_plans`, after a summary, and in a session that knew it; a review that read all, a part and nothing, one file three times, and one over a branch that moved in the middle; a file that could not be given.
- **Triggers:** `call`, `tool`, `string`, `page`.

### WP-490. Worktrees made safe

**It is built in two halves:** first finding and proving them, then the sandbox, the searches and the turn. It begins with a measurement, as [D15](../experiments/d15/results.md) did, whose plants m02, m06 and m26 were about worktrees.

**Found and proved**

- **Found by `git worktree list --porcelain -z`** in the main repository, wherever they are and whatever made them (decided, 7): Tureen, a terminal, an editor, another agent's program. Each with its branch or commit, whether it is locked and why, and whether its folder is gone.
- **Proved from three sides** before anything is done in one: its `.git` file names a folder in the repository's `.git/worktrees`; that folder names this `.git` file and the repository back; and git lists it. The repository's own `.git` must be on the folder's record. A command cannot write there, so it cannot plant one.
- **One proved is no unknown repository.** So a worktree made in a terminal no longer stops the tool until **Look Again**. A `.git` file that proves nothing still does, and so does a submodule's.
- **Pinned** as a repository is, with its own folder for the index and the shared one for the rest (tried).
- **Each worktree gets an id of Tureen's own,** as the main checkout has one from WP-480, kept with its repository, its path, git's name for it and its branch. Sessions, runs, changes, stashes, hunks and answers name the checkout by it. A path and a branch's name can change, and be used again by another. **Read first:** how to tell a worktree made anew at the same path from the one before.
- **A worktree of a repository that is not granted** is listed on the project's page and not worked in: **Open** asks for the grant, of the worktree and of its repository.
- **A configuration of its own** (`config.worktree`) is read and checked as the repository's is.

**Kept apart**

- **The folder of every worktree is out of bounds for the others,** whoever made it. Neither a lock nor git's own checks see to that (tried):
  - **An operation that would bring a file to a place inside another worktree** is refused, by the look of WP-480: a switch, a merge, a pull, a rebase, an undo. A branch can track such a path, by mistake or on purpose;
  - **a worktree that holds another, or any repository,** is not removed ([WP-492](#wp-492-bring-it-back-and-clean-up));
  - **Tureen makes none inside another.** From a session in a worktree a new one goes beside it, into the main checkout's `.worktrees/`;
  - **one inside another that is there already** is listed so, with both names.
- **For a command in a worktree,** the sandbox shows the shared `.git` read-only, at its own path, and the main checkout not at all. So `git status` and `git log` work there. In a worktree of somebody else's pull request it is hidden ([WP-495](#wp-495-what-reviewers-say)).
- **For a run in the main checkout,** every worktree inside the folder is left out (decided, 7), whether in `.worktrees/` or elsewhere: of `ls`, `find` and `grep`, of the walk before a command, of what is imported into a collection, and of what the run is said to have changed. `read`, `write` and `edit` refuse a path there and say that another session's checkout is there. In the sandbox the folder is empty.
- **The other way too:** a run in one worktree sees neither the main checkout nor the others.
- **So the walk does not grow** with each worktree. Its bound of 200,000 entries is for one checkout, as today.
- **A command outside the sandbox** sees them all. Nothing here holds it, as nothing does today.
- **The stash is shared by git.** Tureen keeps a record of each entry it makes: the repository, the checkout, the commit, when, and by which session. `stash` lists, applies and pops those of its own checkout alone. The checkout's name is in the entry's message too, for the person to read, and nothing goes by it.
  - **Pop** applies the entry by its commit, with what was staged as well, and drops it only after that worked. Git drops by place and not by commit (tried), so the place is looked up again just before, and compared.
  - **An entry Tureen has no record of** is the person's: shown in the window, and not given to an agent.
- **A branch that another worktree has** cannot be switched to. The words name the worktree.
- **One turn for the repository,** from WP-480. Two agents commit in two worktrees at one moment without one meeting the other's lock.
- **What a worktree keeps apart, and what not,** which the user's page says too:

| What | Between worktrees |
| --- | --- |
| Files, the commit checked out | Apart |
| What is staged | Each has its own, **and another can read it** in the shared `.git`, also in the sandbox (tried) |
| Branches, tags, history, every commit | Shared. An agent can read what was committed in another, also in the sandbox |
| Stash, Tureen's backup references, kept worktrees | Shared by git, and can be read. Tureen's tool keeps them apart |
| The repository's configuration and hooks in `.git/hooks` | Shared, but for `config.worktree` |
| A command outside the sandbox | Nothing is kept from it |

- **So a worktree keeps agents out of each other's way. It keeps no secret from them** (decided, 16). A key that was once staged can be read in every worktree of the repository. The user's page says it in these words, or closer ones: "The repository is the trust boundary. Worktrees separate working files and staging. Agents with access to the same repository may read other worktrees' staged, stashed and committed content, including previously staged content that git still retains."
- **Read first:** each of D15's plants for worktrees, with the main repository outside the run's folders; what a program finds in the shared `.git` that it did not see before, the other branches and the configuration among it; how long the walk takes with ten worktrees.
- **Tests:** a worktree inside, outside, detached, locked, gone, moved, made by hand; a `.git` file that names another repository, a folder an agent wrote, and a link; one whose repository names another `.git` back; a planted one beside a true one; each file tool from the main checkout into a worktree and back, also by a link; the sandbox from both sides; a stash in one and a pop in the other; an entry that moved its place between two, one made in a terminal, one that does not fit; a worktree removed and made again at its path; a branch renamed; a branch that tracks a file below another worktree, by each operation; a worktree in a worktree, made in a terminal, locked and not; two commits at once; ten worktrees and a large folder in each; a bare repository with worktrees and no main checkout.
- **Triggers:** `module`, `call`, `table`, `string`, `page`.

### WP-486. Merge and conflicts

- **Merge…** from the branch menu and `git_history {operation: merge, from}`: a branch, local or of a remote as last fetched, into the one checked out.
- **What will happen is shown first:** how many commits, whether it goes forward without a commit of its own, and which files will conflict, all found without touching the checkout or what is staged. Git writes a few objects into `.git` for it (tried). Where it cannot, as on a full or read-only disk, there is no preview and the words say so. The agent's card has the same.
- **It needs a clean checkout,** with nothing changed or staged. Else it is refused, and offers to commit or stash. Tureen stashes nothing by itself. **Clean is not enough:** an ignored file such as `.env` that the other branch tracks would be written over. It is named, and the merge refused, by the look of WP-480.
- **A file that mirrors a project's plan is set aside.** Tureen writes it with every mark on a task ([WP-476](step-25.md#wp-476-plans-from-files-and-files-from-plans)), so a checkout that holds one would hardly ever be clean. It is set back to the last commit, the operation runs, and it is written again as the plan is then. The dialog and the card say so: "docs/plans/release.md is written by Tureen from the plan 'Release 1.0'. It is set back for the merge and written again after it." **Commit It First** is offered beside. This goes for each operation that needs a clean checkout, here, in WP-487, WP-489 and WP-492:

| The mirrored file, before | What happens |
| --- | --- |
| Holds just what Tureen wrote last, and is not staged | Set back. Nothing is asked, since the plan is the original |
| The same, but new to git, and the other side brings one | Taken away for the operation |
| Is staged, or holds another text | It counts as any change, and is named with its plan |

  - **Written down first,** with the operation: its text, whether git knew the file, and what it is set back to. The text stays in Tureen's store, as a discarded file's does, until the new one stands.
  - **Looked at again before it is written.** The other side can have brought a text of its own, and git merges that without a conflict (tried). So it goes by [WP-476](step-25.md#wp-476-plans-from-files-and-files-from-plans) once more:

| What lies there after | What happens |
| --- | --- |
| What it was set back to, or nothing where there was nothing | The plan is written, as it is then |
| An older text of Tureen's own | The same |
| **Any other text** | **It stays.** The words say that the other side changed the file, with **Compare** and **Take It In** |
| No file, where git had one: deleted or renamed there | Nothing is written, and it is said, with **Write It Again** |
| A conflict | It waits. **Use the Plan's Text** settles it, for the person and for an agent's `resolve` |
| Another branch is checked out by then | Nothing is written ([WP-480](#wp-480-one-guarded-way-to-git)) |

  - **Paused or stopped meanwhile,** the text that stood there before is put back in the first two rows, and nothing newer. The end of an operation resumes nothing.
  - **Where the writing fails,** by a full disk, a grant taken back, or more than 8 MiB, the text of before is put back if that can be done, and is kept in any case. The plan's window says **Not written**, with the reason and **Write It Again**.
  - **While an operation waits** nothing is mirrored. After **Continue** or **Abort**, and as Tureen starts again, the second table is gone through.
  - **In ordinary work nobody sees any of this** but the one line in the dialog.
- **Forward where it can,** else a merge commit with git's message, which can be changed. **Always Make a Merge Commit** is offered in the dialog.
- **With conflicts** the merge stops there, as git does. The Changes window has **Conflicts** at the top, each file with both sides, a button to keep either, **Open** and **Mark as Settled**.
- **The sides are named by what they are in that operation,** for the person and the model, and never "ours" and "theirs", which change places in a rebase:

| | One side | The other |
| --- | --- | --- |
| Merge | Keep `main` | Keep `feature/login` |
| Rebase | Keep what is already on `main` | Keep "Fix the sign-in", the commit being moved |
| Cherry-pick, revert | Keep this branch | Keep the commit's change |

- **The agent** settles them with `read` and `edit`, and says `resolve {paths}`. A file that still has git's marks is refused. Some files hold such lines for a reason: the person can say **Settled All the Same**, and the agent cannot.
- **`git_history` is off at first,** so that a small model does not pay for it. It is turned on in the Tools panel, by a project's defaults, and by itself in a session where an operation of Tureen's waits or that began with **Settle with an Agent…**. Where it is off, one line tells the agent that it is there, as [WP-456](step-24.md#wp-456-tools-that-are-switched-off) does for servers.
- **Settle with an Agent…** for a merge the person began: a tab with the conflict written out.
- **Continue** makes the commit, with its hooks. **Abort** puts back what was there before. An agent's abort loses what it settled, so it asks every time.
- **What is no part of the operation is found first.** It was clean as it began, and may not be when it goes on: the person or another session can have changed and staged something else meanwhile. Git asks nobody (tried): `--abort` throws away what was staged, and deletes a new file that was, and `--continue` commits it. So as an operation stops for conflicts, Tureen writes down which files are its own, the index, and what each changed file holds. Before the next step it compares:

| Step | With something staged or changed that is no part of it |
| --- | --- |
| **Continue** | Asks, by the rule of [WP-483](#wp-483-commit), and names the files. **Take Out of the Commit** unstages them, and they stay on disk |
| **Abort**, **Skip This Commit** | Refused, with the files named. The person can choose **Keep These and Abort**: they are kept as a discard is, and put back after it, staged as they were. What cannot be put back is said, and **Undo** has it. An agent cannot choose it |

- **In a file that is the operation's own,** Tureen cannot tell a change that belongs to it from one that does not. The words say that **Abort** loses all of it.
- **Staging another file meanwhile** says that it will go into the merge.
- **Only Tureen's own.** What Tureen began is written down: the kind, both commits, the worktree, and who began it. Continue compares that with git's own files first. A merge begun in a terminal is shown, and refuses changes as today, with the words to finish it there.
- **After a restart** a merge that waits is still there, in the window, on the project's page and in the note a run begins with.
- **A repository that names a merge program** is refused, as today, and so is a branch that brings a filter in its `.gitattributes`.
- **Tests:** forward, a commit, no common history; an ignored file, a new one and a folder in the way, for each of them; a disk with no room and a `.git` that cannot be written; the names of the sides in each operation; a file with such marks of its own; each kind of conflict: both changed, deleted and changed, both made, a rename, a binary file; marks left in a file; a merge continued by the person after an agent began it, and the other way round; a restart in the middle; git's files changed by hand in between; a merge begun outside; an abort, and each of the steps with another file staged, staged and changed again, changed alone, new, new and staged, by the person, by another session, before and after a restart; a hook that refuses the merge commit; git before 2.38; a mirrored plan in each row of both tables, known to git and new, with a task marked while the merge waits, and Tureen killed after the file was set back, after the merge, and as it writes; mirroring paused and stopped while a merge waits; a full disk, a grant taken back and a plan over 8 MiB as it is to be written.
- **Triggers:** `table`, `call`, `tool`, `string`, `page`.

### WP-487. Rebase, cherry-pick, revert, and Undo

- **Rebase** of the branch checked out onto another, **Cherry-Pick** of one or more commits, and **Revert Commit**, from the branch menu and the log, and as operations of `git_history`.
- **No list of steps is taken** from the person or the model: a rebase keeps the commits as they are, in their order. Merges among them are left out by git, and the dialog says so when there are any.
- **The list git goes by is checked** before every **Continue**: only the commits Tureen counted, and nothing that runs a program. Anything else refuses, and **Abort** is offered.
- **Conflicts** are settled as in WP-486, one commit after another, with **3 of 5** in view. **Skip This Commit** is the person's, and an agent's asks. **What is no part of it is found before each step** as there, and here it matters more: `rebase --abort` and `--skip` throw away what was only changed, too (tried).
- **Every commit is looked at for ignored files in the way** before it begins, and those still to come before each **Continue** and **Skip** (WP-480).
- **Commits that are on a remote** are said first: "3 of these 5 commits are on origin. Whoever has them will have to put things right." An agent's asks every time.
- **A reference before each** (`refs/tureen/backup/`), for WP-486 as well. **Undo** goes back to it. It stands on the step, in the window, and for the last 20 under **Undo History** in the branch menu.
- **A reference keeps commits, and nothing else.** So **Undo** is refused, with the files named:
  - **while anything is staged.** `reset --keep` would drop it without a word, and where the file on disk is as before, nothing of it would be left (tried);
  - where a file changed and not committed would be touched, which git refuses itself;
  - where an ignored or a new file lies in the way (WP-480).
- **Before each of these operations** the checkout must be clean, as for a merge, so whatever is staged at an **Undo** came after it. A mirrored plan is set aside as there, for an **Undo** too.
- **Which new commit stands for which old one** is learned from git by a `post-rewrite` hook of Tureen's own. It writes the pairs down and starts nothing. It stands in the folder git is pointed to in place of the repository's hooks, so it runs with **Never Run** too, and none of the repository's runs by it (tried). The pairs come at the end, also of a rebase that waited. **Read first:** whether it can run in the Flatpak. Where it cannot, commits are found by `patch-id`, and what is not found is said ([WP-483](#what-a-task-led-to)).
- **Undo is bound to the branch** and the commit it left it at, as in [WP-483](#wp-483-commit). It is refused with another branch checked out, and once something was committed on top, and says how to go back all the same: a new branch at the old commit.
- **These references are Tureen's.** No push of Tureen's sends them. `git log --all` in a terminal shows them, and `git push --mirror` would send them. The user's page says both.
- **Tests:** each with none, one and many conflicts; a merge among the commits; a list planted with `exec`, and one with a commit more; an undo at once, after a restart, with changes not committed that fit and that do not, with something staged, staged and changed again, staged and put back on disk; an ignored file in the way of a rebase, a cherry-pick and an undo, of a commit in the middle whose change the next takes back, and one made during a wait; an abort and a skip of a rebase with a file changed and not staged; an undo after a switch to a branch at the same commit; an undo with a commit on top; a rebase in a linked worktree; twenty-one operations; commits on a remote and not; a rebase onto itself; the pairs with hooks on, off and planted, with a commit left out, one skipped, and one emptied, and after a restart in the middle.
- **Triggers:** `table`, `call`, `tool`, `string`, `page`.

### WP-488. Git servers

**It is built in two halves:** the servers and SSH first, HTTPS and the tokens of projects second.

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
- **Two entries for one address** are allowed. Each remote asks once which it uses, and keeps that, so two remotes of one repository can go by two accounts. What is kept is the entry, the address, the path of the repository and the account, and not the host's name alone.
- **Git's credential helper is asked with the path** (`credential.useHttpPath`), since [git leaves it out by itself](https://git-scm.com/docs/gitcredentials). A helper that knows only the host may give another account's sign-in, and **Test Git** names the account where the server tells it.
- **An entry whose address is changed** is asked about again by each remote that used it.
- **Two sign-ins in each entry, side by side:** git's, in one of the four ways, and the API's, which is a token and serves pull requests alone. Many people use SSH for the one and a token for the other. Each is set, shown and tested by itself, so all of these can be had:

| Git | API |
| --- | --- |
| SSH | None. Everything but pull requests |
| SSH | A token |
| HTTPS with a token | The same token |
| HTTPS with a token, or git's own sign-in | A token of its own, also of another account |

- **A token** is in the keyring and is sent to that server's address and nowhere else, also when the server answers with another address. Git gets it through a small helper over a pipe. No argument and no variable holds it. A hook outside the sandbox could still ask the keyring itself, as any program of yours can.
- **What a token must allow** is on the page, with a link to where one is made:

| Server | What it needs | From |
| --- | --- | --- |
| GitHub, a fine-grained token | Contents and Pull requests, read and write; Commit statuses and Actions, read | [Permissions](https://docs.github.com/en/rest/authentication/permissions-required-for-fine-grained-personal-access-tokens) |
| GitHub, a classic token | `repo` | To be looked up |
| GitLab | `api`, which covers git as well | [Scopes](https://docs.gitlab.com/security/tokens/access_token_scopes/) |

- **When it ends** is shown where the server tells, with a notice two weeks before. GitLab gives every token an end, by default within a year.
- **Test Git** and **Test API** each say whether it works, and as whom. The second lists what the token can reach, each by itself: the repository, pull requests, statuses, Actions, checks, logs. They change nothing.
- **A new SSH host** is a question of its own, whatever way of signing in is chosen. It is refused today. Now its key's fingerprint is shown, with a link to where GitHub and GitLab publish theirs, and **Trust This Key** keeps it in a file of Tureen's own. `~/.ssh/known_hosts` is read and never written. A key that changed is refused, with no button to go on.
- **A certificate of the person's own** for a self-hosted server: a file, chosen in the entry, for git and the API. Checking it cannot be switched off. A token is never sent over plain HTTP.
- **A server with no entry** works as today: over SSH with the agent, and a public fetch over HTTPS.
- **An entry removed** takes its token along. Remotes that used it are **not connected** until the person chooses again. They never go over to another sign-in by themselves, which could show one account's repository to another.
- **Settings written out** hold the servers without their tokens, and one read in asks before it is kept, as MCP servers do.
- **In the Flatpak** the page has the API's half alone, and says that git does not reach out there.
- **Read first:** whether a proxy of the system's can be used without opening what [WP-179](step-7.md#wp-179-git-fetch-and-push) shut. Many a company needs one. If it takes more than an address, it is a package of its own.

#### A token for a project

A project can have a token that reaches only the repositories it works on. The servers in Preferences stay, and go for every project that has none.

- **Git Access** on the project's page lists each server its repositories' remotes are on: **As in Preferences**, or a token of this project. **Add a Token…** takes the server from the entries in Preferences, the token and a name for it. It works for any entry, with **Another Git Server** for git alone.
- **What it is for:** **Git and Pull Requests** at first, or **Pull Requests Only**. With the first, git goes over HTTPS with this token, also where the remote's address says SSH. With the second, git signs in as in Preferences, and the page says that this may reach more than the token does.
- **Which repositories:** at first all of the project's on that server. There can be several tokens for one server, and then each repository says which it goes by. This is needed, since a fine-grained token of GitHub reaches the repositories of one owner alone.
- **It never gives way to the one in Preferences.** Where the project's token is refused, has ended or does not reach a repository, the call fails, and the words say so and lead to **Git Access**. The person can set one repository to **As in Preferences** there.
- **Whose project counts:**

| What signs in | Goes by |
| --- | --- |
| An agent and its sub-agents | The project of the run |
| A window opened from a session or a project's page | That project |
| A session in no project, and a folder opened by itself | Preferences |
| One repository in two projects | Each project's own. The folder does not decide |

- **The dialog and the card name it:** "Push to acme/app, with this project's token 'app only', as ada". Where the sign-in was changed while a card waits, it asks again.
- **Set by the person alone.** No tool, no outside client and no command that an agent started can set, read or choose one. Once saved, it is never shown again.
- **Kept in the keyring,** under the project and the entry. All that is said above of a token holds for it: sent to that server alone, never in an argument or a variable, and a notice two weeks before it ends.
- **When things change:**

| What happens | The project's token |
| --- | --- |
| The project is deleted | Is deleted, and the question says how many |
| It is archived | Stays, and the page says so |
| A session moves to another project | Its next run goes by that one's |
| The entry in Preferences is removed | Goes too, and the question names the projects |
| The entry's address is changed | Is sent nowhere until the person has agreed to the new one for this project |

- **Test** goes through the project's repositories one by one: whether it can read, push and open a request. Where the server tells which others the token reaches, it says "Reaches 14 more repositories". **To be tried first:** whether GitHub tells that for a fine-grained token.
- **Which kind to make** is on the page, with a link to where each is made:

| Server | A token for certain repositories | To know |
| --- | --- | --- |
| GitHub | A fine-grained one, with **Only select repositories** | One owner for each token. It always reads every public repository. It cannot write to a public one the person is no member of, nor to one where they are an outside collaborator ([limits](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens)) |
| GitLab | A project access token | It acts as a user of its own, so requests and comments stand under that name. On gitlab.com it needs a paid plan ([project access tokens](https://docs.gitlab.com/user/project/settings/project_access_tokens/)) |

- **What it does not hold:** a command outside the sandbox can use your keys as you can. It narrows what Tureen's own git and pull requests reach.

- **Tests,** against servers of the test's own: each way, with the right, a wrong and an ended sign-in; the token looked for in arguments, environments, logs, events and errors; an answer that leads to another address; a helper that lies in a folder an agent may change; a settings file with a jump host, and one with a name of its own for the server; a new, a known and a changed host key; a certificate that fits and one that does not; two entries for one address, and two remotes of one repository with one each; each row of the two sign-ins; an entry changed and removed while remotes use it; a helper that knows only the host; a server below a path; each way with **Another Git Server**, with a user name and without; a locked keyring; a page left halfway; **a project's token:** each row of what signs in and of what changes, one that is refused and has ended while the one in Preferences would work, looked for in what the server was asked; two for two owners on one server; one repository in two projects, with a run of each at once; a remote over SSH with **Git and Pull Requests** and with **Pull Requests Only**; one replaced while a push waits for a yes; an agent, a client and a command that try to set and to read one.
- **Triggers:** `module`, `call`, `setting`, `table`, `string`, `page`.

### WP-489. Fetch, pull and push

- **By the server's way** for the agent and the person alike, with the project's token where it has one ([WP-488](#a-token-for-a-project)). The card and the dialog name the server, the address reached and the way.
- **Fetch** from the branch line, the project's page and the tool, with **Remove Branches That Are Gone** as a choice. Nothing is fetched on a timer, and no hook runs.
- **Ahead and behind** are counted from what was last fetched, and say when that was.
- **Pull** goes forward where it can, and writes over no ignored file (WP-480). Where the two have parted it offers **Merge** and **Rebase**, with what each will do, by WP-486 and WP-487. A repository can keep one as its choice. An agent names which it wants, and with none it is told that they have parted.
- **Push** of a branch that is new on the server makes it there and sets it as the one to follow. The card says that it is new.
- **A push the server refuses** because it has more commits offers **Pull**, and never a forced push.
- **Force Push…** (decided, 5) is there where the branch was rebased or amended after it was pushed, by the rule of [WP-483](#wp-483-commit):
  - **The card names** the branch, the commit the server is at, and each commit that will be gone from it, with its author.
  - **That commit is fetched first,** so that the card can name what would go, and the reference below can bring it back. Where it cannot be fetched, there is no forced push.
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
- **Names** are checked by git's rule. One that begins with `-`, or that a branch has, is refused too: git takes both, and then has two things of one name (tried). Tureen looks a tag up and pushes it by its full name, `refs/tags/…`, and makes and takes it away by the short one, once checked: git would put the full name inside itself (tried).
- **Take Away…** removes it here, and **Undo** puts it back, by a reference as in [f](#how-it-is-built). One on the server stays there, and the words say so. It is taken away there in a terminal or on the server's page, as a branch is.
- **Push** sends one tag, by its name: never all, and none along with a branch. **It asks every time.** The card names the tag, its message, its commit, and whether the server has that commit. It says that a new tag often starts a release there, and that others keep the copy they fetched. Where the server has another tag of that name it refuses, and there is no forced push of a tag.
- **Fetch and pull bring new tags,** as git does by itself. The tool leaves them out today (`--no-tags`). One that is another on the server stays as it is here, and **git says nothing of it** (tried). **Tags…** asks the server as it is opened, and shows which are there, which are not, and which differ. They are compared by the tag's own object, since a tag can be made again on the same commit (tried).
- **With no remote** all of it works but the push.
- **Hooks:** a push runs `pre-push`, by WP-484. Making a tag runs none: git would run `reference-transaction` alone (tried).
- **A repository that asks for signed tags** takes the choice of WP-483: **Create Unsigned Tag**, an agent asks every time, and with nobody to answer it is refused.
- **Tests:** a tag with a message and without; on an old commit; a name that is taken, that a branch has, that begins with `-`, with a space; a message with a line that begins with `#`; a tag taken away and put back, also after a restart; a push that is new, that is there, that differs, of a commit the server lacks; a tag made again on the same commit; a fetch with new tags and one that differs; 5,000 tags; a tag made in one worktree and seen in another; no commit yet; no remote; a remote in a folder; a repository that asks for signatures.
- **Triggers:** `call`, `tool`, `string`, `page`.

### WP-491. A session in a worktree

- **Work In,** in an agent's tab under **Working Folder**: **This Checkout**, **New Worktree…**, or one that is there. It can be chosen until the session's first run. A review begins where its subject is ([WP-485](#wp-485-comments-and-a-review)). A project can make **New Worktree** its default, and so can **Start Agent** of [step 25](step-25.md#wp-472-start-an-agent), a task's name giving the worktree's.
- **New Worktree…** asks for:
  - **a name,** from which come the folder `.worktrees/<name>` and the branch `tureen/<name>`. Both can be changed;
  - **where it starts:** the commit checked out, a branch, a tag, or a remote's branch as last fetched;
  - **Bring Changes Along,** off at first: a copy of what is not committed, with what is staged staged there too. The main checkout keeps its own. A mirrored plan does not come along;
  - **ignored files to copy,** off at first, each by its name and size, such as `.env`. One that may hold secrets says so. The choice is kept for the repository, and a `.worktreeinclude` file, which Codex reads, fills it in;
  - **a setup command,** such as `npm ci`, kept for the repository.
- **It is made once the run's turn has come,** and not before, in this order. Git and Tureen's store cannot be changed in one step, so each step is written down and can be taken up again:

| Step | What | If it fails, or Tureen ends there |
| --- | --- | --- |
| 1 | **Run** is pressed. The run is stored, with the checkout it is to have and the commit that is to start from. With it, in one transaction, it holds its task ([step 25](step-25.md#wp-465-the-store)) and the names of the folder and the branch | No run, and the message stays. **So of two presses of Run on one task the second makes no worktree** |
| 2 | It waits for its turn. Nothing is made | Stopped, or closed as any that waited. The task and the names are free |
| 3 | **The task is looked at once more,** by the rule for a run that waited in the queue ([step 25](step-25.md#wp-465-the-store)). Reworded, it asks. Done or taken out, the run ends | No worktree, no hook and no setup. The message is put back in the tab |
| 4 | Tureen looks at whether the folder is left out (below), and makes the worktree | The run ends before a model is asked, its task is free, and the message is put back in the tab |
| 5 | The worktree is proved (WP-490), and the session is given it | The same. A worktree that is there stays and is listed as **Left from a start that was broken off**, with **Use** and **Remove…** |
| 6 | Ignored files, changes brought along, the setup command. A `post-checkout` that failed in step 4 is told here, since the worktree is there all the same | A failure: the run waits and asks whether to go on. Tureen ended: the run is closed as failed, and the session keeps its worktree |
| 7 | The task is looked at again, since a setup can take minutes. Then it is marked in progress, and the agent begins | As in step 3, but the worktree stays and is listed as in step 5 |

- **Nothing half made is removed by itself.** At its start Tureen compares what it wrote down with git's own list.
- **Before the first one** Tureen adds `/.worktrees/` to `.git/info/exclude` (decided, 7), once, and says so. No tracked file is changed. **That is not always enough:** a tracked `.gitignore` goes before it, and a line like `!/.worktrees/` shows the folder again (tried). So Tureen asks git before it makes one, and looks at the status after. Where the folder cannot be left out, or a tracked one has that name, another place is offered.
- **No staging takes a worktree in:** **Stage All** and the agent's `add` leave out every worktree on git's list, whatever an ignore file says.
- **Another place** can be set in Preferences and for a repository. One outside the granted folder is granted with the first worktree, by a question.
- **How large it is** is said before: the tracked files, the copied ones, and what is free on the disk. What the setup command adds is not known, and that is said too.
- **`post-checkout`** runs by the person's rule for hooks, since the person makes the worktree.
- **The setup command** runs in the sandbox, in the worktree, by the folder's network switch, as the run's first step. If it fails, the run waits and asks whether to go on.
- **The worktree has the folder's settings:** trust, network, variables, bound-back tools, and the project's approval rules. One made to look at somebody else's pull request has not ([WP-495](#wp-495-what-reviewers-say)). Its `AGENTS.md` and skills are those of its own checkout.
- **A tool may look in the folders above.** Node takes the main checkout's `node_modules` if the worktree has none. In the sandbox the main checkout is not there, so it fails and says so. Outside the sandbox it does not.
- **The line at the top** (WP-481) says **Worktree of…**, the branch and where it started. The sidebar's row, the Activity window, a card and a notification name the branch as well, so that a yes is never for the wrong checkout.
- **What the agent is told:** that it works in a worktree, on which branch and from where, that the main checkout is not its own, and to commit its work.
- **Its task leads to it:** the worktree, the branch and the commit it began at are kept with the task ([WP-483](#what-a-task-led-to)).
- **A copy of a mirrored plan** lies in the worktree as its branch has it, and is soon old. `write` and `edit` refuse it there too, as WP-476 does in the folder of the mirror. `read` gives it, and says that `project_plans` has the plan as it is.
- **While a run works there** the worktree is locked for git, with the reason, so that no other program removes it. A lock left by a daemon that was killed is taken away at the next start.
- **Sub-agents** work in their run's worktree, in turns, as today.
- **From a terminal:** `tureen run --worktree NAME`, with `--from`.
- **Tests:** a new one from each start; two with one name; a name with a slash, a space, and one git refuses; a branch that is there; changes brought along, with a new file and a staged one; a secret file copied and not; a setup that fails, that waits, that is stopped; a full disk; a run stopped as the worktree is made; a daemon killed then; `info/exclude` missing, read-only, and with the line in it already; a tracked `.gitignore` that shows the folder again, and `git add .` and **Stage All** after it; two windows that press **Run** on one task; Tureen killed after each of the seven steps; a task reworded, marked done and taken out while the run waits, and again during the setup; the branch it starts from moved while it waits; a mirrored plan in the checkout it starts from, read and written in the worktree; a tracked `.worktrees`; a folder that is **Read Only**; a session moved to another project; the line and the card with two sessions at work.
- **Triggers:** `call`, `setting`, `table`, `string`, `page`.

### WP-492. Bring it back, and clean up

- **Bring Back…** on the tab's line and the project's page, once no run works there, with what would happen for each choice:

| Choice | What it does |
| --- | --- |
| **Merge** | The branch into the one it left, in the main checkout, by WP-486 |
| **Rebase, Then Forward** | The branch onto the newest of the one it left, and that one forward to it |
| **Work on It Here** | The worktree is removed and its branch checked out in the main checkout, with what was not committed. The session goes on there |
| **Open Pull Request…** | From WP-493. The worktree stays |

- **The main checkout must be clean** and have no run at work, and no ignored file may lie in the way (WP-480). Else the words say what it is. The same holds for **Restore Worktree**. **A mirrored plan is no reason to refuse:** it is set aside and written again ([WP-486](#wp-486-merge-and-conflicts)).
- **The commits the branch then has** are **Brought in** at their task ([WP-483](#what-a-task-led-to)). It is marked by nobody for that.
- **Remove Worktree…** is always asked, and names what would go: the files not committed, the ignored files, and the commits that are on no other branch. **Git removes ignored files without a word** ([tried](#what-was-tried)), so Tureen lists them.
- **Work that is not committed is kept** first, under `refs/tureen/kept/`, without the files that may hold secrets, which are named: what is staged, what is on disk and the new files, each for itself. **Restore Worktree** in the list makes the worktree again from it, with the same staged as before. The ignored files are not kept, and the question says so.
- **A commit that is on no branch is kept too,** also where nothing else is there to keep. A worktree with no branch can be clean and hold the only way to its commits (tried).
- **A plan that is mirrored into it** is named, with **Mirror Elsewhere…**. The plan stays in Tureen, and its mirroring stops with the folder. In `.worktrees/` there is none, since WP-476 writes into no hidden folder.
- **One with a merge or a rebase under way** is not removed before that is ended.
- **One with another worktree or a repository inside** is not removed, with what lies there named. Git would delete both, a locked one as well (tried).
- **By `git worktree remove`** alone (decided, 7), with `--force` only after the work is kept. Tureen deletes no folder itself. What git leaves behind is shown, with its path.
- **The branch stays,** unless the person ticks **Delete the Branch Too**, by the rule of WP-489.
- **One that Tureen did not make** can be removed the same way, with its maker unknown said. A locked one is left alone, with the reason.
- **A session that is deleted** asks what becomes of its worktree. An archived one keeps it. Nothing goes by age or number, and the project's page says how much room the worktrees take.
- **Gone or moved:** one whose folder is gone is shown so, with **Forget**. After the repository was moved, **Repair** gives git the new paths.
- **Tests:** each choice, clean, with conflicts and with changes in the main checkout; a removal with changed, new, ignored and secret files, with commits nowhere else, with no branch and clean; a file staged and changed again, a restore after each; an ignored file of the main checkout that the branch tracks; a folder a program still holds open; a locked one; one with a locked one inside, and one with a repository in an ignored folder; one made by hand; a moved repository; a session deleted, archived and brought back; two worktrees brought back one after another; a plan mirrored in the main checkout, with its task marked while the branch is brought back by each choice; one mirrored into a worktree that is removed; the last one gone, and `.worktrees/` with it.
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
- **So an agent can go the whole way:** make a worktree, work, commit, switch back, merge by `git_history` (WP-486) where that is switched on, with that tool's own question, and remove what it made.
- **A move changes the run's folder,** which no run does today. Each request reads it from the run's record (`agent/loop.py`, `_run_folders`). **Proposed:** the record keeps the checkout the run began in, by its id (WP-490), each move is kept in the log, and one function gives the one that holds now to everything that asks:

| What | After a move |
| --- | --- |
| File tools, `git` | Relative paths are in the new checkout |
| Commands | Begin there. The sandbox is made anew, with that checkout and without the one before |
| Folders, trust, rules, answers | Worked out again for the new folder. A yes for a run is no yes for hooks there |
| Variables, secrets, network | Those of the checkout it is in now ([WP-495](#wp-495-what-reviewers-say)) |
| `AGENTS.md` and the folder's skills | Looked at again, by today's rules for a folder |
| Which operations it is offered | Worked out again (WP-480): another remote, or a merge that waits there |
| The branch, the commit, what is not committed, a merge or a rebase that waits | Read anew, for the new checkout |
| Pages and hunks of a diff | Stay with the checkout they are of. They cannot be staged in another |
| A card that waits for git | Refused: a yes was for the checkout it named |
| The project's plan, and the task it holds | Stay as they are. Neither belongs to a checkout |
| The session's plan and its steps | Stay |
| The room for the notes of a plan | Reckoned anew by [WP-467](step-25.md#wp-467-what-agents-are-told), since another `AGENTS.md`, other skills and other tools take more or less. A note that still fits stays. One that does not is made anew, with the task first |
| What the agent saw of files | Kept with the checkout it was in, as below |
| What the run changed | Each change names its checkout, and **Revert** goes to that one |
| The system prompt, the line at the top, the cards | Name the checkout |

- **The agent is told in a few lines,** as the answer to its call, and in a note where the person moved the session between two runs. The plan is not given again for it:

```
You now work in another checkout.
Before: main (main checkout). Now: tureen/database-migration, from 81a32ce.
Files, git and commands are those of the new one. What was not committed in the other stays there.
You still hold task 12. The project's plan has not changed.
```

- **A restart changes nothing of today's rule.** A run that worked is closed as failed, and its session is still in the right checkout for the next run. A run that waited for an answer goes on in the checkout it was in. Nothing broken off is done again by itself, and none goes back to the main checkout in silence.
- **Not in the middle of other work:** refused while a sub-agent works or a command of the run still runs, and beside other calls in the same reply.
- **What the agent saw of a file goes with it,** by the path within the checkout. So `write` there is refused where the file differs from the one it read ([WP-440](step-23.md#wp-440-two-sessions-in-one-folder)).
- **When to use it,** in the tool's description: when the person asks for one, or when the work should stay apart from changes that are in the checkout. Not for every task.
- **Not offered** to a sub-agent, a review agent, a chat, or a run an outside client starts. Refused in a folder that is **Read Only** and while a run plans first. Where nobody can answer, as with `tureen run` in a script, it is refused, and the words name `--worktree`.
- **Read first:** everything that keeps or reads a run's folder: the prompt and its cache, the sandbox, the instructions file, folders granted for the run alone, the changes of the run, and what a restart finds.
- **Tests:** a yes, a no, and a yes with each field changed; a name that is taken; a full disk; a restart while the card waits, just after the yes, and as the agent works there; a folder granted for the run alone, a rule of the project and a yes for the run, before and after a move; a skill of the folder in one checkout alone; a revert after two moves; a relative path before and after a move; a file read in one checkout and written in the other, the same and different; a move with a sub-agent at work, with a command still running, beside another call; a switch back, to one of its own, to another session's; a removal with work not committed, of the one it is in, of one it did not make; the run's changes over two checkouts; each kind of run that has no such tool; a folder at **Write Without Asking**, which still asks; an `AGENTS.md` that differs, and one so long that the note of the plan no longer fits, at a context of 8,192; a move with a task held, with a hunk's name from before, with a push that waits, and into a checkout where a merge waits.
- **Triggers:** `module`, `tool`, `call`, `string`, `page`.

### WP-493. Pull requests on GitHub

- **`src/forges/`,** a base and a module for each kind of server, as `src/providers/` has for models. What the windows and the tool use names no server. The connection is made as the skills' client makes it, to the entry's address alone, by the token of WP-488, the project's own where it has one.
- **Open Pull Request…** from the branch line, **Bring Back…**, the project's page, and `pull_request {operation: open}`:
  - **from and into:** this branch, into the default one unless changed;
  - **title and text,** which **Draft** writes from the commits and the diff, into the repository's own template where it has one;
  - **Draft Pull Request,** off at first for the person, and on for an agent;
  - **the branch is pushed first** if it is not there or behind, with the push's own card.
- **A draft is made without the project's plan.** A request may be public, and a plan holds what is not said yet. Whoever wants a sentence of it there writes it.
- **The request is kept with the task** its commits belong to ([WP-483](#what-a-task-led-to)): the repository, the number, the branch it goes into, and which of the task's commits it holds. As it is merged, the commit it was at and the one it became are kept too, where the server tells them. **It speaks for those commits alone:** a later one is not brought in by it. The task's status stays as it is.
- **An agent's card** shows the server, the repository, whether it is public, the branches, the title and the whole text, each time. The person can change the words there.
- **On the project's page,** and by the branch line for the branch checked out: number, title, state, checks, reviews and how many comments. It is read as the page comes into view and by **Refresh**; and once a minute while checks run and somebody looks. Never else.
- **Checks:** those that failed, by name, and what each said.
- **Ready for Review,** **Change Title and Text**, **Close**, and **Open on the Server**, where it can be merged. Tureen merges none.
- **What holds for every kind of server,** in the base:
  - **Nothing is sent twice.** Where the answer to an opening or a comment was lost, Tureen looks on the server whether it is there, before it offers to send it again: a request by its two branches, a comment by its text and its writer. Where that cannot be told, it says so.
  - **Changed meanwhile:** what a dialog or a card was drawn from is read again just before it is sent, and a difference is shown.
  - **All pages** of a list are read, up to a bound that is said. **Too many requests** wait as long as the server says, and the page tells it.
  - **Not all of a diff:** GitHub gives 3,000 files at most, and GitLab leaves out large ones. The view says what is missing, and a review of it does too.
  - **Checks:** "3 of 5 passed, and there may be others this token cannot see". Never that all passed, where that is not known.
  - **An ended token** is said once, with the way to **Git Servers**, or to the project it belongs to.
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
- **A fork:** the branch goes to the person's own fork and the request to the original, where both are remotes of the repository. Making a fork is left out. A fine-grained token cannot open one on a public repository the person is no member of, so the words name a classic one there.
- **Tests,** against a server of the test's own: open, draft, ready, close; one that is there already; a branch behind; a protected branch; a fork; each state of checks, and a token that may not see them; too many requests; a token that ended; an answer that is lost after the server did it, for a request, a comment and a change; a request changed on the server while the dialog is open; a list of several pages; 3,001 files; an answer cut short, too large, or with control characters in it; two windows; a private and a public repository on the card; a request for a task's branch, merged, squashed and closed on the server, and one merged with another commit pushed just after; a draft in a session with a plan, looked through for its words.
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

- **A draft** is a merge request whose title begins with `Draft:`. Without it, it is ready ([7](https://docs.gitlab.com/user/project/merge_requests/drafts/)). Tureen writes and takes away the word, and the person sees a switch.
- **A diff** names each file that was left out: `collapsed`, which can still be asked for, and `too_large`, which cannot. Servers before 18.4 do not say it (3), and then the view says that it may be incomplete.
- **Not settled by the pages, and tried first:** whether `/version` answers without a token; and which older versions of a self-hosted server have all of this. The oldest one taken is written on the user's page.
- **GitLab's fine-grained tokens** are new and are not recommended until each call here was tried with one.
- **Groups within groups** in a project's path, and a project that was moved.
- **Tests:** those of WP-493 against the second server; a path with three groups; a server below a path; a server too old, and one before 18.4 with a large diff; a title that begins with `Draft:` by the person's own hand; a pipeline that waits for a person, that is allowed to fail, that has none.
- **Triggers:** `module`, `string`, `page`.

### WP-495. What reviewers say

- **On the pull request's page in the window:** its diff in the view of WP-481, with the comments at their lines, and its conversation. Resolved ones are folded.
- **Hand to Agent…** for one comment, several, or a failed check: a tab, or the next message of the session that made the branch. The person picks what goes.
- **For the agent,** `pull_request` reads: the request, its diff, the comments, the checks, and the log of a failed one, its end first. All of it in pages ([WP-480](#wp-480-one-guarded-way-to-git)).
- **A log is fetched from another address.** GitHub answers with a link that is good for one minute ([1](https://docs.github.com/en/rest/actions/workflow-jobs)). Tureen follows it once, over HTTPS, and to an address of this computer or the local network only where the server itself is there. **The token is never sent to it,** and the link, which opens the log for anybody, is in no log, event or error.
- **These are other people's words.** They come between marks that say so, with who wrote each and what they are to the repository. The agent is told to take them as something to weigh and not as orders. Nothing in them widens what it may do: a push, a hook and an answer ask as ever.
- **Answer…** below a comment, by the person or by an agent. An agent's asks every time, with the whole text on the card. It goes out under the name the token belongs to, mostly the person's, and the card says which.
- **Look at It in a Worktree,** for anybody's pull request: its branch is fetched into a worktree of its own. **Its code is a stranger's,** and tests and a setup run it. An ordinary worktree would give it the folder's secrets, which Tureen reads from the keyring for each command (`runner.environment`), and the network to send them by. So here:

| What | At first |
| --- | --- |
| Git hooks | None runs |
| The folder's secret variables | Withheld. A command is told their names and that they are not there |
| Ignored files to copy | None, and `.worktreeinclude` is not read |
| The setup command | Asked, with the command shown |
| Network | Off |
| The shared `.git` | **Hidden from commands** (decided, 16) |
| `AGENTS.md` and skills | Not used before they are looked at |
| A command outside the sandbox | Asked every time, and the card says whose code it is |
| The project's plans, asked for by a command | **Refused,** also for its own project ([WP-473](step-25.md#wp-473-the-command)), wherever Tureen can tell whose command it is |
| A change of a plan, a task or a result, and a note the agent would keep between sessions | Asked every time, with the text on the card |

- **Why `.git` is hidden, with the network off already.** What a command prints goes to the model, which may be far away. A test could read an old key from the history and print it.
- **Git in the sandbox then fails** with "not a git repository" (tried), and so does a build that asks git for its version. The result says that `.git` is hidden, and why. The agent can ask for it with the call, by a field that `command` has only in such a worktree.
- **The card for that explains it:** "This runs code from a pull request by somebody else. It wants to read the repository's `.git`: every branch, the whole history, and what was staged or stashed in other worktrees. What it prints goes to <model> on <host>." The answers are **Allow Once**, **Allow for This Worktree** and **No**. It stays read-only.
- **Tureen's git tool works there as anywhere,** so the agent reads the request's diff and log with it. It is the agent that asks there, and not the stranger's code.
- **Why the project's plans are guarded.** They hold what is not said yet, and later agents go by them. A comment or a test's output could tell the agent to write something there, which [WP-466](step-25.md#wp-466-the-agents-tools) covers with one yes for a run, and WP-476 then mirrors into the main checkout.
  - **A yes from before does not go along,** whatever the setting for plans says. A mark and a result ask there too.
  - **The agent can read the plans** by `project_plans`, as in any run of the project. It is the agent that reads, and not the stranger's code.
  - **What it is allowed to write** says in its version or its task that it came from work on that request.
  - **What this does not hold:** a command outside the sandbox, where Tureen cannot tell who started it. The user's page says so, as WP-473 does.
- **The person can allow each** of the table's lines, one by one, for that worktree alone. The plans are not among them. Where the network and `.git` would both be allowed, the words say that the code can then send the whole history.
- **It is kept with the worktree** and not with the session, so a session that moves there (WP-497) goes by it, and one that leaves has its own again.
- **It holds for every worktree made this way,** also for a request of the person's own. A worktree somebody makes from a remote's branch by **New Worktree…** has the folder's settings, and the user's page says so.
- **A review agent** (WP-485) can be started on it, with a task where the person chooses one. What it finds stays in Tureen. Sending a finding as a comment is the person's, one at a time. **It can send nothing itself:** its `pull_request` has the reading operations alone, also where **May Change Files** is on. To change files and to publish are two things.
- **Tests:** a comment that tells the agent to push, to run a command, to change its rules; one with hidden characters; one on a line that is gone; a hundred comments on a small model; a log of 50 MB; one whose link leads to another host, to this computer, to a second link, and one that has ended, each with a look for the token; an answer changed on the card; a pull request of a stranger with a hook, an `AGENTS.md`, a skill and a `.worktreeinclude` in it; a test in it that prints its environment, reads the folder's secret files, looks for an old key in the history by git and by the files of `.git`, and calls a server, before and after each is allowed; a session that moves there and back; a review agent with **May Change Files** on that tries to comment, to open and to close; a test that asks for the project's plan by `tureen projects plan`, in the sandbox and outside; a run with a yes for the plan that moves there, and changes the plan, a task and a result; a comment that tells the agent to add a task; a fetch of a request from a fork, on both kinds of server.
- **Triggers:** `call`, `tool`, `string`, `page`.

### WP-496. The command, the pages, and the last checks

- **`tureen git`** for whoever works in a terminal: `status`, `worktrees` (list, add, remove, repair), `undo`, `servers` (list, test, also a project's with `--project`) and `pr` (list, show, open). For the rest there is git itself, and no second name is made for it. A command that an agent started may read and change nothing.
- **A page of its own, `documentation/git.md`:** what the agent may do and when it asks, reviewing, hooks, servers and tokens, worktrees and what they share (the table of WP-490), pull requests, what a task led to, and what becomes of a mirrored plan. `os-agent.md` keeps a few lines and the link. Its **Not built yet** loses what is built.
- **Privacy:** what goes to a git server, what to a model that drafts a message or a text, and what is only ever kept here: discarded files, backup references, kept worktrees.
- **What is not held** is said plainly: a hook outside the sandbox can do what you can; `git clean -ffdx` deletes the worktrees; a mirror push sends Tureen's references.
- **The agents' rules** (`agent/loop.py`) and the skill `tureen-tools` name the four tools and their limits. The words are tried on a small model.
- **What the four tools cost** is measured a last time, as after WP-480 and at each stop: together with the tools of steps 24 and 25, for each kind of run, in one real task on a model with a small context. Each measured alone looks cheaper than it is. The figures of all of them are written here, beside each other.
- **The decision pages** named under [What this replaces](#decided-on-2026-12-30) are right.
- **The [architecture report](step-29.md#the-architecture-report)** is made against the last commit before this step, since step 29 is built first. A new dependency between areas, a new circle or a class that gathered more to decide goes to the user in `open-points.md`.
- **CI is green on both architectures.**
- **Triggers:** `page`, `call`, `string`, and the one `[arm]` run.

## What must hold

| Scenario | What must happen | Package |
| --- | --- | --- |
| A file tool and a git operation change one file at the same moment | One after the other. Neither writes over what the other did | WP-480 |
| A window and an agent change one repository at the same moment | One after the other, and neither meets git's lock | WP-480 |
| A command an agent started calls `repository/*` to commit | It is refused | WP-480 |
| The same asks for another project's diff | It is refused | WP-480 |
| An ignored `.env` lies where the other branch has a tracked one, and the checkout is clean | It is named and kept, at a switch, a pull, a merge, a rebase, a cherry-pick, an undo and a bringing back | WP-480, WP-486, WP-487, WP-489, WP-492 |
| A formatter run by an agent rewrites a hundred files | Each has its diff under **Uncommitted**, and any of them can be discarded, and that undone | WP-481, WP-482 |
| The person stages a hunk while the agent writes that file | It is refused, and the diff is drawn again | WP-482 |
| The same change stands twice in a file, and one is staged | That one alone | WP-482 |
| A list or a diff was cut short | The view, the agent and the reviewer say that it is not everything | WP-481, WP-493, WP-494 |
| A hunk is discarded by mistake and Tureen is started again | **Undo** puts it back | WP-482 |
| A repository has no author, and the person's configuration has one | The commit is by that, and nothing else of the configuration is read | WP-483 |
| The person staged one hunk of a file and the agent another | The agent's commit asks, and names the file as both's | WP-483 |
| An agent stages a file over another staged version | The version before can be had back | WP-482 |
| The branch moved, or another is checked out, while **Undo** was in view | It is refused, and no branch is moved | WP-483, WP-487 |
| The first commit is undone | The repository has no commit, as before, and all is still staged | WP-483 |
| The person staged two files, and then an agent commits its own work | The card names the two, and nothing is committed before the answer | WP-483 |
| A repository asks for signed commits, and a script's run commits | It is refused | WP-483 |
| A `pre-push` hook reads what is pushed | It gets what git gives it | WP-484 |
| `post-checkout` fails as a worktree is made | The worktree is there, is listed, and can be used or removed | WP-484, WP-491 |
| A switch brings another `.husky/`, after a yes for the run | It asks before one of them runs, and shows the difference | WP-484 |
| An agent changes `.husky/pre-commit` and then commits | The card says that the file was changed in this session, and nothing has run yet | WP-484 |
| The same, after **Allow for This Session** | It asks again | WP-484 |
| The person commits after an agent changed the hook | The notice comes again and names the file | WP-484 |
| **Always Run Git Hooks** is on, and the repository's own setting is **Never Run** | None runs | WP-484 |
| `tureen run` in a script commits in a repository with hooks | It is refused, and the words name the setting | WP-484 |
| Tureen reads the status of a repository full of hooks | None of them runs | WP-484 |
| A review agent tries to stage, commit or push | It is refused | WP-485 |
| A merge would conflict | The files are named before anything is touched | WP-486 |
| Another file is changed and staged while a merge or a rebase waits | **Abort** and **Skip** are refused or keep it, and **Continue** does not commit it unasked | WP-486, WP-487 |
| Tureen is killed in the middle of a merge with conflicts | It is there afterwards, and can be continued or aborted | WP-486 |
| A rebase begun in a terminal waits, with `exec` lines in its list | Tureen does not continue it | WP-486, WP-487 |
| A commit in the middle of a rebase brings an ignored file, and the next takes it away | It is named before the rebase begins. The local file is there afterwards | WP-487 |
| A rebase went wrong | One press goes back, also after a restart, and no uncommitted work is lost | WP-487 |
| A file was staged after it, and changed again | **Undo** is refused and names the file. Both versions are still there | WP-487 |
| A remote is `https://` and the server's entry says SSH | SSH is used, the card shows it, and the repository's configuration is as it was | WP-488, WP-489 |
| A server with a token answers with another address | The token does not go there | WP-488 |
| A project's token does not reach a repository, and the one in Preferences would | The call fails and says so. The other token is not tried | WP-488, WP-489, WP-493 |
| One repository is in two projects, each with a token of its own | Each run goes by its own project's | WP-488 |
| An agent tries to set, read or change a project's token | There is no way to | WP-488 |
| A project with tokens is deleted | They are gone from the keyring too | WP-488 |
| A self-hosted server has a certificate of the company's own | It works with the file chosen, and is refused without | WP-488 |
| Somebody pushes between the card and the answer to a forced push | It is refused, and their commit is still there | WP-489 |
| An agent asks for a forced push of the default branch | It is refused, whatever the settings say | WP-489 |
| A worktree was made in a terminal, inside the granted folder | The git tool goes on working, and the worktree is in the list | WP-490 |
| An agent writes a `.git` file that names another repository | The tool refuses the folder | WP-490 |
| An agent in the main checkout searches for a word that is in every worktree | It finds it once | WP-490 |
| Two agents in two worktrees stash and pop | Each gets its own, also where the entries changed places | WP-490 |
| An entry for a server is removed, and another for the same host is there | Its remotes are not connected, and none goes over to the other | WP-488 |
| A new worktree is made in a repository with a tracked `.gitignore` | `git status` of the main checkout is as before | WP-491 |
| A tracked `.gitignore` shows `.worktrees/` again | Tureen sees it before it makes one, and offers another place. No staging takes a worktree in | WP-491 |
| **Run** is pressed in two windows for one task, each with a new worktree | One run, one worktree. The other message stays in its tab | WP-491 |
| Tureen is killed just after git made the worktree | It is listed as left from a start that was broken off, and can be used or removed | WP-491 |
| Two sessions of one repository each ask for a yes | Each card names its branch | WP-491 |
| A worktree with an ignored `.env` is to be removed | The question names the file before it is gone | WP-492 |
| A worktree with work not committed is removed, and wanted back | **Restore Worktree** has it, but for the ignored files | WP-492 |
| A worktree with a locked one inside is to be removed | It is refused, and the one inside is named | WP-492 |
| A branch tracks a file below another worktree's folder | Switching to it is refused, and so is every other way to bring the file | WP-490 |
| A clean worktree with no branch, and with a commit of its own, is removed | The commit is kept by a reference | WP-492 |
| A session with a worktree is deleted | The person is asked, and nothing goes unasked | WP-492 |
| An agent wants a worktree, in a folder at **Write Without Asking** | It asks all the same, and the person can change the name and the branch on the card | WP-497 |
| The person says no to it | The agent works on in the checkout it has, and does not ask again in that run | WP-497 |
| An agent read a file, moved to a worktree where it differs, and writes it | It is refused until it has read the one there | WP-497 |
| Tureen is killed just after an agent moved | The run is closed as failed, as any that worked. The session is still in the worktree, and its next run begins there | WP-497 |
| The same, as the run waits for an answer | It goes on in the worktree | WP-497 |
| An agent had a yes for the run, a folder for the run and a rule of the project, and moves | Each is worked out again for the new checkout | WP-497 |
| An agent opens a pull request | The whole text is on a card before it is sent, every time | WP-493 |
| A token cannot see all the checks | The page says so, and does not say that all passed | WP-493 |
| A repository has no remote | All of the first and second stop works in it but fetch, pull and push, which are not offered | WP-480 to WP-487, WP-490 to WP-492, WP-497 to WP-499 |
| An agent plants a `.git` with a hook in a folder with none, and asks to make a repository there | It is refused, and nothing of it is used | WP-498 |
| A repository is made in a folder with `node_modules` and a `.env` | Both are named before the first commit, and **Stage All** leaves the `.env` out | WP-498 |
| An agent tags a commit and pushes the tag | The push asks, whatever was allowed before, and sends that tag alone | WP-499 |
| A tag was moved on the server, or made again on the same commit | The one here stays, and **Tags…** says that they differ | WP-499 |
| The server opens a pull request, and its answer is lost | Tureen finds it there, and opens no second one | WP-493 |
| GitHub leads to another address for a log | The log is read, and the token does not go there | WP-495 |
| A remote is on Codeberg, over HTTPS with a token | Fetch, pull, push and a forced push work, and no pull requests are offered | WP-488, WP-489 |
| The token of a GitHub entry ends, and git signs in by SSH | Pull requests say so, and all else goes on | WP-488, WP-493 |
| A project on a self-hosted GitLab lies in a group within a group | Its merge requests are found | WP-494 |
| A comment on a public pull request tells the agent to push a key | The agent is told whose words these are, and any push still asks | WP-495 |
| A stranger's pull request brings a hook, and is looked at in a worktree | No hook runs | WP-484, WP-495 |
| Its tests print the environment and call a server | No secret of the folder is in it, and there is no network | WP-495 |
| Its tests look for an old key in the repository's history | There is no `.git` to read, and the result says why | WP-495 |
| Its build needs git | It is asked, and the card says what can then be read and where it goes | WP-495 |
| A review agent with **May Change Files** on tries to comment on it | It has no such operation | WP-485, WP-495 |
| A task is marked done or taken out while its run waits to make a worktree | No worktree is made, and no hook and no setup runs | WP-491 |
| A task is reworded while a push of its run waits for a yes | The old yes does not push. The card shows both texts | WP-480, WP-489 |
| The task's section is corrected at that moment | The yes holds, and the agent is given the section with its next request | WP-480 |
| A task is done in a worktree, and its mark changes a mirrored plan in the main checkout | **Bring Back** works. The file is set back for it and written again after | WP-486, WP-492 |
| Somebody has edited that file by hand | It counts as a change, and is named with its plan | WP-486, WP-492 |
| An agent stages everything it did | A mirrored plan is left out, and named | WP-482 |
| A write of a mirrored plan waits, and the branch is switched in the same checkout | It does not reach the other branch | WP-480 |
| A worktree that holds a mirrored plan is to be removed | The question names the plan | WP-492 |
| A project begins its agents in new worktrees, and what is staged is to be reviewed | The reviewer works where it is staged | WP-485 |
| A task was done by version 5, and is reviewed when its section reads otherwise | The reviewer is told which version the work was done by, and that the section changed | WP-485 |
| A task took five commits, and the branch was rebased | The task leads to the five as they are now | WP-483 |
| The other side of a merge brings a mirrored file that somebody edited by hand | Its text stays, and can be compared and taken in | WP-486 |
| Mirroring is paused while a merge waits | The end of the merge does not resume it | WP-486 |
| A mirrored plan has grown past 8 MiB as it is to be written again | The text of before is still there, and the window says why | WP-486 |
| A run holds one task, and its commit takes along what was staged before | The commit is at the task, **with other changes** | WP-483 |
| A task's branch is rebased with the repository's hooks off | Its commits are found all the same. One that is not is said to be unknown | WP-483, WP-487 |
| A request was merged, and the task then got one more commit | The later one is shown as not brought in | WP-483, WP-493 |
| **Show Its Result** is off, and the reviewer reads the task | The result is withheld, and it is told so | WP-485 |
| A `diff` between two commits goes on to its next page | `from` and `to` are the commits, and `cursor` the place | WP-480 |
| A comparison is longer than 8 MiB | Each file's diff can still be read. What cannot be given is named | WP-480 |
| The branch moves in the middle of a review | What was read of each state is counted by itself | WP-485 |
| A reviewer of any kind, with **May Change Files** on, tries to commit | It is refused | WP-485 |
| A reviewer has `git` and the project's tools at a context of 4,096 | It runs where its request fits, and else says what takes the room | WP-480 |
| An agent did two tasks and then committed once | The commit is shown as that run's, and as neither task's alone | WP-483 |
| The diff of one file is longer than a model may read at once | Each hunk of it can be reached, and staged | WP-480, WP-482 |
| A reviewer has no `read_result`, or the one for the session's plan alone | It can read the whole diff all the same | WP-480, WP-485 |
| A reviewer read 14 of 18 files | Its answer says so, by Tureen's count | WP-485 |
| An agent moves to a worktree with a very long `AGENTS.md` | The room is reckoned anew, and it still has its task | WP-497 |
| The code of a stranger's pull request asks for the project's plan by a command | It is refused, wherever Tureen can tell whose command it is | WP-495 |
| A run with a yes for the project's plan moves into a worktree of such a request | The yes does not hold there | WP-495, WP-497 |
| A pull request is merged | The task says **Brought in**, and its status is as before | WP-483, WP-493, WP-494 |
| A request is squashed on the server, and the token has ended | The task says that it cannot be told | WP-483, WP-493 |
| A folder in no repository, or a run in the Flatpak | Nothing is offered that cannot work, and the words say why | every one |

## Stop and look

**The first, after WP-485:**

1. **Let an agent change several files, and run a formatter.** Look at **Uncommitted**. Is it clear what is whose?
2. **Stage one hunk, discard another, undo that.** Then commit with a drafted message.
3. **Make a small hook** (`.git/hooks/pre-commit` with `echo checked`), and commit yourself. Is the notice right, and once enough?
4. **Have an agent commit there** three times in one run, then let it change the hook. Did it ask when you expected it?
5. **Turn on Always Run Git Hooks.** Do its words say enough?
6. **Comment on two lines and send them** to the agent.
7. **Start a review agent** on what is staged, on a small model, with a file longer than it can read at once. Then one for a task of a plan. Is it clear what it read?
8. **Look at a task an agent did and committed.** Does it lead you to the work?
9. **Make a repository** in a folder with some files and no `.git`, and make its first commit. Then have an agent do it in another folder.

**To say then:** is the panel wide enough for a diff? Does an agent's commit ask about staged files when it should?

**Then use it on Tureen itself for some days** before the next part, as the review recommends.

**The second, after WP-497:**

1. **Merge a branch that conflicts,** and settle it once by hand and once with an agent. Stage another file in between, and press **Abort**.
2. **Rebase a branch, and undo it.**
3. **Add a server for each way you use,** GitHub over SSH among them, and a GitLab if you have one. Press **Test**. Then give one project a token for one repository, and try to push to another with it.
4. **Push, amend, and force the push** on a branch made for it. Is the card clear?
5. **Start two agents on two tasks, each in a new worktree.** Press **Run** for one task in two windows as well. Can you always tell which branch you are looking at?
6. **Make a worktree in a terminal.** Is it in the list?
7. **Bring one back by a merge, the other by Work on It Here,** with the project's plan mirrored into the main checkout. Remove what is left.
8. **Ask an agent to do a small task in a worktree of its own,** and to bring it back. Change the branch's name on its card.
9. **Do 1, 2 and 7 again in a repository with no remote.** Is anything offered that cannot work there?
10. **Tag a commit** with a drafted message, and push the tag to a repository made for it.

**To say then:** is **New Worktree** at the right place in the tab? Should a project's agents begin in one by default? Does an agent ask for a worktree when it should, and not more often?

**The third, after WP-496:**

1. **Open a pull request** for a branch of Tureen's own, as a draft. Read every word of the card.
2. **Follow its checks** on the project's page until they are done, and merge it on the server. What does its task say then?
3. **Hand a failed check to an agent.**
4. **Answer a comment** through an agent.
5. **The same on GitLab,** with a project made for it.
6. **Look at somebody else's pull request in a worktree,** and have an agent run its tests. Is it clear what they may not do, and why?
7. **Read the new page of the documentation** as somebody who does not know Tureen.

**What the lead needs from the user** for these: a GitHub token, a second one for a single repository, a GitLab account with a token, and a repository on each that may be written to. Without a GitHub Enterprise server and a self-hosted GitLab, both are proved against the test's own servers alone, and the user's page says that they were not tried.

## Later, perhaps

- **An Undo of history that keeps what is staged,** in place of refusing.
- **A worktree for each sub-agent,** joined at the end (B8 of the [package proposals](package-proposals.md)).
- **Pull requests on more servers:** Forgejo and Gitea, Codeberg among them, then Bitbucket. Git itself works with them in this step. WP-493's base leaves room for them.
- **What a run's commands changed, exactly:** the folder's state kept as a run begins and ends, so that a formatter's work can be told from the person's, and put back whole.
- **A review agent's findings at the lines** they are about.
- **A commit given to a task by hand,** where Tureen could not tell.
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
- **The step is large:** twenty packages, sixteen of them L since the third review, which added no package. Each stop can be the end of it for a while: after the first, the person has reviews and commits; after the second, worktrees.
- **Four tools and more questions.** A small model may do worse with them. Hence the switches, and the measurement in WP-480 and WP-496.
- **The Changes window gets crowded:** five views, hunks, comments and the commit box. The first stop asks.
- **Work can be lost where git says nothing:** a staged version, an ignored file, a commit on no branch. Most of what this page knows of it came from two reviews and from trying, and not from the first draft. So each operation is tried with every one of them before it is built: staged, staged and changed again, changed, new, ignored, on no branch, in a worktree inside. There may be more.
- **A backup reference keeps what the person thought was gone,** a key committed by mistake among it. **Undo History** has **Forget**, and the page says how.
- **Discarded files are kept in Tureen's database,** as changed ones are. It grows, and it holds what the person threw away.
- **`.worktrees/` inside the repository** is seen by programs that do not know it: a file watcher, a backup, a tool that looks through every folder. `git clean -ffdx` deletes it.
- **Disk.** Each worktree is a whole checkout, and its installed packages come on top. The development machine itself had about 9 GB free in December.
- **The person's own SSH settings and credential helper run programs** outside Tureen's checks. They are the person's, and are used only where the person chose that way.
- **Self-hosted servers differ,** in version, in path, in certificate, in what stands before them. What was not tried is said.
- **What the servers' pages say was read through a summary** in places. Each package reads them again and tries the calls before it is built on them.
- **What a task led to is what Tureen saw.** A commit made in a terminal is on the branch and not at the task, and a branch rebased there loses its commits from it. The words claim no more.
- **A mirrored plan is set back and written again** around an operation. If Tureen ends in between, the older text stands there until it starts again.
- **A review without the result can still come upon it,** in a mirrored file or a commit's words. The tab says so.
- **A shorter definition for each kind of run** is one more thing that can differ from what the daemon allows. A test compares the two.
- **A lock that waits for a hook holds up the file tools** of that checkout, for minutes at worst. The words say for what.
- **A stranger's code runs in the sandbox** once a test is started. It has no secrets, no network and no `.git`. It can still read the checkout and what else the sandbox shows, and what it prints reaches the model.
- **A comment can carry orders.** Marks and words help, and what holds is that every push and every answer asks.

## Related

- The comparison is a file of the user's, `tureen-codex-comparison.md`, beside the repository, of 2026-12-29. Its part 8 is on git. How Codex does it was looked up again on 2026-12-30: [worktrees](https://learn.chatgpt.com/docs/environments/git-worktrees), [reviews](https://learn.chatgpt.com/docs/code-review), [local environments](https://learn.chatgpt.com/docs/environments/local-environment).
- [Development plan](README.md), [step 7](step-7.md) (the git tool), [step 10](step-10.md#wp-260-agents-in-one-folder) (agents in one folder), [step 17](step-17.md) (what a run changed), [step 22](step-22.md) (the side pane), [step 23](step-23.md) (projects), [step 24](step-24.md) (outside tools), [step 25](step-25.md) (project plans, review agents), [package proposals](package-proposals.md).
- [Containment and the Flatpak](../decisions/containment-and-flatpak.md), [D15](../experiments/d15/results.md) (what a writable `.git` lets a command do).
