# Step 23: projects

Begun as a plan on 2026-12-29. This page cuts step 23 of the [development plan](README.md) into packages, WP-432 to WP-444. **In building since 2026-12-29** on branch `step-23`, by the user's word: all thirteen packages, WP-444 among them, and both stop-and-look lists at the end. The user reviewed the first draft the same day, and [what they recommended](#the-users-review), in two rounds, is worked in. When it was written, WP-431 and WP-416 of [step 22](step-22.md) were still open.

It follows from the user's comparison of Tureen with Codex, which names "Project-oriented navigation and multiple task management" as its fourth priority.

| Part | What it holds |
| --- | --- |
| [What the user asked for](#what-the-user-asked-for) | The step, in a few lines |
| [Decided on 2026-12-29](#decided-on-2026-12-29) | What the user decided |
| [The user's review](#the-users-review) | What the user recommended for the first draft, and where it went |
| [What the source has today](#what-the-source-has-today) | What the packages build on |
| [How it looks](#how-it-looks) | The header, a project's page and the groups, drawn |
| [How it is built](#how-it-is-built) | The lead's proposals, which stand unless the user objects |
| [The packages](#the-packages) | WP-432 to WP-444, in build order |
| [What must hold](#what-must-hold) | The review's scenarios, each with the package that proves it |
| [Stop and look](#stop-and-look) | What the user tries, twice |
| [Later, perhaps](#later-perhaps) | What is left out |
| [Risks](#risks) | What may go wrong |

## What the user asked for

- **An agent that is more project oriented.** "Any Agent has many of the features of a project, we can select the main working folder and add more folders. In what ways could we make Tureen's Agent more project oriented?"
- **A project that is a thing of its own,** with a folder or without one.
- **Everything of a project together:** its agents, chats, images, decisions and knowledge collections.
- **Ongoing work, not only order.** From the review: the first draft was "more complete as a system for organizing sessions than it is as a system for managing ongoing work".

## Decided on 2026-12-29

| # | Decided | In the user's words |
| --- | --- | --- |
| 1 | **A project is a record of its own,** not the main folder under another name. | "I think the project should be its own record." |
| 2 | **A project may have no folder.** | "It's a good feature to allow projects to optionally not be associated with a folder." |
| 3 | **Agents, chats, images, decisions and knowledge collections** can belong to a project. | "I think it would be good to allow agents, chats, images, decisions, and knowledge collections to be associated with a project." |
| 4 | **The sidebars group sessions by project,** with those outside any project below. Not a switcher that shows one project at a time, which would hide a run that waits in another. | "use your recommendation of groups" |
| 5 | **A sixth section in the header, Projects.** | "yes a sixth section in the header" |
| 6 | **Notes for a project,** a third kind beside a folder's and those for everywhere. | "Yes." |
| 7 | **A project's collections are offered in its chats, not switched on.** | "Yes" |
| 8 | **Tureen offers to make projects from folders already used,** by a button and never unasked. | "Yes." |
| 9 | **The recommendations of the user's review are taken in,** those of its second round too. | "let's integrate these into step-23.md"; "a little more feedback" |

**In the plan the user read before asking for this page,** and so agreed with it:

- **A session is in one project or in none.** A collection can be in several, since the library is shared.
- **A project grants nothing.** Folder permissions, and what outside MCP clients may use, stay where they are.
- **A new session copies the project's defaults,** as it does a saved agent's. Later changes to the project leave it alone.
- **Moving a session** to another project does not change its settings. What does change for its next runs is said before it is moved (point 4 of the review).
- **Deleting a project** deletes no session and no collection. A finished project can be archived. Since the second round, one with an unfinished run cannot be deleted.
- **With no folder,** a new agent begins with **Files and Commands** off.

## The user's review

Written by the user on 2026-12-29 against the first draft and the source (`~/Projects/tureen-projects-step23-analysis-recommendations.md`). It keeps the design and asks for these:

| # | Recommended | Where it went |
| --- | --- | --- |
| 1 | **An indicator for the whole app** of what waits and what works, seen from every section. "A request for user attention should never disappear because another project was used more recently." | [WP-435](#wp-435-what-runs-and-what-waits) |
| 2 | **A group with a waiting run** is shown whatever the limit of five | [WP-434](#wp-434-groups-in-the-sidebars) |
| 3 | **A project's page led by current work:** "Where did I leave off, and what needs my attention?" | [WP-433](#wp-433-the-projects-section), [WP-441](#wp-441-the-project-page-second-half) |
| 4 | **What a move changes, said before it is made;** a project's rule bound to a folder too | [WP-434](#wp-434-groups-in-the-sidebars), [WP-439](#wp-439-approval-rules-for-a-project) |
| 5 | **Three separate scopes for notes,** so that a project's note never reads as one for everywhere | [WP-438](#wp-438-notes-for-a-project) |
| 6 | **The project in a rule's identity,** and what always holds of rules written down | [WP-439](#wp-439-approval-rules-for-a-project) |
| 7 | **Protection of files built early,** for every run, by comparing what a file holds | [WP-440](#wp-440-two-sessions-in-one-folder), now second |
| 8 | **Spending belongs to the project a run began in** | [WP-432](#wp-432-the-project-record), [WP-441](#wp-441-the-project-page-second-half) |
| 9 | **Where a command's session is seen,** how long it is kept and whether it counts | [WP-442](#wp-442-the-command) |
| 10 | **A tab the person has set up is not overwritten** by a project's defaults | [WP-436](#wp-436-what-a-project-gives-a-new-session) |
| 11 | **No silent change from a local model to a remote one** | [WP-436](#wp-436-what-a-project-gives-a-new-session) |
| 12 | **A view of the instructions in effect:** each part, where it comes from and about how much context it takes | [WP-444](#wp-444-what-instructions-are-sent), a new package |
| 13 | **The project's collections under a heading of their own,** those that do not fit marked before a message is sent, and it is said that an agent can search the others too | [WP-437](#wp-437-a-projects-collections) |
| 14 | **Groups that fold** and stay as they were left; **the project's name as the way back** to its page | [WP-434](#wp-434-groups-in-the-sidebars) |
| 15 | **More widths and languages measured,** and the sidebars' cost while four runs work | [WP-433](#wp-433-the-projects-section), [WP-435](#wp-435-what-runs-and-what-waits), [WP-434](#wp-434-groups-in-the-sidebars) |
| 16 | **Another order,** and larger sizes for WP-435, WP-439, WP-440 and WP-442 | [The packages](#the-packages) |
| 17 | **Thirteen scenarios** to be proved | [What must hold](#what-must-hold) |
| 18 | **Handing on, the task list and project actions** weighed for what comes next | [Later, perhaps](#later-perhaps) |

**The second round,** the same day, against the page as the first had left it:

| # | Recommended | Where it went |
| --- | --- | --- |
| 19 | **No change of a project's folders may widen an allowance:** the folders it was given for are kept with it. "A change to project organization should never silently broaden an existing permission." | [WP-439](#wp-439-approval-rules-for-a-project), proposal n |
| 20 | **A way to make a project's Never** | [WP-439](#wp-439-approval-rules-for-a-project) |
| 21 | **No deletion while a run of the project is unfinished,** wherever its session is now; archiving at any time | [WP-432](#wp-432-the-project-record), [WP-433](#wp-433-the-projects-section), proposal r |
| 22 | **A file deleted since it was read** is a conflict too | [WP-440](#wp-440-two-sessions-in-one-folder) |
| 23 | **The hash is of the very version the agent was given,** also when it read a part | [WP-440](#wp-440-two-sessions-in-one-folder) |
| 24 | **A host that leads elsewhere now** is asked about as a model that is gone is | [WP-436](#wp-436-what-a-project-gives-a-new-session) |
| 25 | **Two views of the instructions:** the last request sent, and the next one | [WP-444](#wp-444-what-instructions-are-sent) |
| 26 | **`--no-log` and Record commands** told apart, by command | [WP-442](#wp-442-the-command) |
| 27 | **The question of a move** says which allowances stop, and that others may still allow | [WP-434](#wp-434-groups-in-the-sidebars) |
| 28 | **A mark for a failed run not read,** when nothing works or waits | [WP-435](#wp-435-what-runs-and-what-waits) |
| 29 | **Another session's title** is for the person, not for the model | [WP-440](#wp-440-two-sessions-in-one-folder) |
| 30 | **Privacy in three parts:** what is sent unasked, what a tool can find out, what is never sent | [WP-443](#wp-443-the-pages-and-the-last-checks) |
| 31 | **Seven more scenarios** | [What must hold](#what-must-hold) |

**Where the lead settled something the review left open,** for the user to change:

- **A group folds by a row of its own.** Libadwaita's group heading (1.9.1) has a title and a menu for its rows, and can be neither pressed nor folded.
- **A file the agent never looked at** is still replaced as today.
- **Deleting sessions lowers a project's spending,** since a run's cost goes with the run. The page says what it counts.
- **In a project with no folder, no command can be allowed for the project,** since there is no folder to allow it in. A tool or a site can.
- **A folder taken out of a project and put back** has its allowances again, since they were given for it. The dialog says so as it is put back.
- **A project's Never can be made without a card.** What is allowed everywhere is never asked about, so no card would offer it.
- **Each system prompt sent is kept with its run.** Nothing keeps it today, and it cannot be made again afterwards.
- **A host that moved from one remote address to another,** neither newly paid, is named in the tab and not asked about.

## What the source has today

Read on `step-21` at `d4f4afa`, with WP-431 in work in the tree, and again for the review, its second round at `ab8ae6e`. To be read again when a package starts.

**What already belongs to a folder**

- **The granted folder's row** (`agent_folders`) keeps its trust level, network, environment values, `AGENTS.md` answer, skills answer and skills chosen by name.
- **Notes** (`notes`) are for one granted folder or, with no folder, for every folder. A project with no folder has only the second.
- **"For every folder" is written as no folder at all.** `NoteDatabase.of(None)` asks for `folder IS NULL`, and so do the count of a place's notes and **Forget All**. A project's note with no folder would match all three.

**What belongs to nothing**

- **Sessions.** The table `sessions` has a kind, a title, a pin, an origin and settings. An agent's folders are in its settings (`request.folder`, `allowedFolders`), so no query lists the sessions of a folder.
- **Approval rules** (`approval_rules`) are kept for a profile, not for a folder: one that allows a command allows it in any folder.
- **A rule is one row for what it names** (the index `approval_rules_key`). The same rule given again with another effect replaces the first. Without the project in that index, project B's answer would change project A's.
- **A rule is made from an approval's card alone,** by **Always Allow** or **Never Allow**. Preferences lists rules and removes them, and the daemon has no call that adds one. A command that is allowed everywhere shows no card, so a card alone could never make a project's Never against it.
- **A file's path has no rule.** Writing is decided by the folder's trust. Of the four kinds of rule, only a command's depends on where it runs, which is always the run's working folder.
- **Saved agents** hold no folder, on purpose: "no file grants a folder" (`agent/saved.py`).
- **A new agent's tab** has no folder chosen. With a file tool on, **Run** is off until one is.

**The window**

- **Five sections** in one `Adw.ViewStack`: Chats, Decisions, Images, Agents, Knowledge. The switcher in the header has the narrow form, each icon over its title.
- **Four of them are a `WorkspaceSection`** (`widgets/workspace_section.py`): a sidebar and tabs. Knowledge is a view of its own.
- **A sidebar's groups are fixed** (`history.CATEGORIES`): Drafts, Pinned, then one for each kind, five rows each and **Show more**. All come from one read, `sessions/overview`.
- **A row has a title and, in a search, the words found.** It says nothing of its run. Nothing in the store says whether a session was looked at since its run ended.
- **When any run moves, every section's sidebar is read again** (`WindowLink`, gathered over 150 ms, then `load_history_sidebar`). A run's state can be shown with no new notice, and each read costs four.
- **The Activity window** lists what commands and outside clients did, never the window's own sessions.

**Several runs at once**

- **Four runs work at once** across the app (`engine.MAX_RUNNING`). The next waits as submitted.
- **Commands in one folder take turns,** whichever run they are of (`runner._Turns`). `edit` matches the file as it is under a lock.
- **`write` is guarded only in a run of several agents.** There it refuses to replace a file another agent of the run changed since this one read it (`_changed_by_others`, [WP-260](step-10.md#wp-260-agents-in-one-folder)). In a run of one agent the executor does not even tell it what the agent last saw (`ToolContext.seen` is None), so two ordinary sessions have no protection at all. The first draft of this page had only half of this.
- **Even there it looks only at a file that still exists.** One deleted since it was read is made again without a word.
- **`write` reads the file whole under the path's lock** before it replaces it, so a comparison there costs little. `read` reads only the part it gives.
- **What commands changed is told by comparing the repository before and after the run** (`file_changes.outside_paths`). By my reading, a file another session's agent wrote meanwhile is then listed as this run's. To be shown by a test first.

**Collections**

- **A chat's collections must fit together:** the first one chosen decides the embedding configuration. One that is empty or not fully indexed stops the message, and the draft is kept.
- **An agent may search every collection** (`tools/shared.py`). An outside MCP client sees only those the person shares.

**Models and cost**

- **Tureen knows whether a host is paid** (`SettingsDatabase.is_paid`), by the person's answer or its type. It does not say whether one is near or far. A host's row is gone once it is removed.
- **A host can lead elsewhere and stay the same host.** `update_host` changes its address and its type and keeps its id, so a saved model goes on being found.
- **In the window, paid hosts are not asked about** since [WP-410](step-21.md#wp-410-fewer-questions-and-no-counted-limits-by-default). So nothing would stop a default from passing to one.
- **A run's cost is worked out from its whole log** (`run_words.spending`): what is known, and whether some is not.

**Instructions**

- **The system prompt is put together for each request** (`agent.loop._wire`), and what was sent is not kept. The log has some of its parts: `AGENTS.md`, **Your Instructions**, the notes, the skills. The roles, the allowed models and the folder's rules are read as they are at that moment, so an old prompt cannot be made again.
- **It changes within a run.** The planning instructions go as the plan is approved, and the model can change there too.

**Commands**

- **A command's session is in the activity record,** not in the sidebars, until `--save` moves it. It is removed after **Keep activity for (days)**, 30.
- **`--no-log` keeps nothing,** and `run` and `recipe run` refuse it: "a run is always kept, so that what it did can be looked at."
- **Record commands** is another matter. With it off, the daemon keeps no command's new session unless `--save` is given (`engine._keeping`). By my reading that goes for `run` and `recipe run` too, which is not what their refusal says. This step does not change it.
- **A command an agent started may only read,** so an agent cannot start a run in a project from its shell.

## How it looks

The header, with the indicator beside the menu, and a project's page:

```
┌──────────────────────────────────────────────────────────────────────────┐
│    Projects  Chats  Decisions  Images  Agents  Knowledge   [? 2  ◌ 3] [≡]│
├──────────────────────┬───────────────────────────────────────────────────┤
│ Projects         [+] │  Tureen                     [New ▾]  [Edit…]  [⋮] │
│ [Search projects   ] │  ~/Projects/tureen and 2 further folders          │
│                      │                                                   │
│ Tureen        1 asks │  Needs attention                                  │
│ Garden house         │   ? Update the agent's sidebar             [Open] │
│ Translations  2 work │  In progress                                      │
│                      │   ◌ Look into the failing tests           working │
│ Archived             │   … Review the translations                queued │
│   Old site           │  Unfinished plans                                 │
│                      │   Projects, first part                    4 of 12 │
│                      │  Repository                                       │
│                      │   step-23                         8 files changed │
│                      │  Recent sessions                                  │
│                      │   ◆ Mend the memory dialog                        │
│                      │   ▭ Layouts in GTK                                │
│                      │  Knowledge                                        │
│                      │   GTK documentation                 [Use in Chat] │
│                      │  Spending                                         │
│                      │   30 days $12.48, and some cost not known         │
└──────────────────────┴───────────────────────────────────────────────────┘
        projects                          the project's page
```

The indicator, pressed:

```
 Waiting for you
   Tureen          Approve changes to window.py      Open
   Garden house    Allow access to a website         Open
 Failed, not read yet
   Research        Compare the providers             Open
 Working
   Tureen          Look into the failing tests       Open
   Translations    Review the German words           Open
   No project      Rename my photos          queued  Open
```

A sidebar of the other sections, here Agents:

```
 Drafts
 Pinned
 ▾ Tureen                  [+]   the project used last here first
     Plan the side pane     ?    waits for you
     Mend the strip's test  ◌    working
     Show more
 ▸ Garden house             1    folded: one of its sessions waits
 ▾ Translations            [+]
     Check the plurals      •    finished, not read yet
 Recent agent runs               sessions in no project
     Rename my photos
 Saved agents, Recipes           as today
```

## How it is built

The lead's proposals, with the review worked in.

| | Matter | Proposed | Why |
| --- | --- | --- | --- |
| a | What a project keeps | A name no other project has, case aside; a description; a main folder and further folders; defaults; when it was archived | As agents and recipes are named |
| b | A folder of a project | Its path alone. One that is not granted, or not there any more, is shown as such, with **Grant…** | A project grants nothing |
| c | Copied, or asked each time | **Copied into a new session:** folders, agent, models, instructions. **Asked as a run begins:** the project's notes and collections. **Asked at each call:** its rules, so that one taken back is gone from the next call | The first are a session's own settings today. The others are kept beside it today |
| d | A session moved while it works | The run keeps the project it began in, for its rules, its notes and its cost. The next run has the new one | Rules must not change under a run |
| e | Who may change a project | The window. A command may read projects and start a session in one. An outside MCP client is told of none | A project's rules allow things |
| f | Which kinds "chats" means | The whole Chats section: chats, comparisons and model conversations. A recipe's session counts as an agent's. A quick ask has no project | They share a sidebar |
| g | Where Projects stands | First in the header. Tureen still opens on Chats | It is the widest view |
| h | How many groups | The five projects used last in that section, **and every other one with a session there that waits for you.** Each has five rows and **Show more**. All others are in Projects | A sidebar with twenty groups is no overview, and a question must not be hidden |
| i | Pinned sessions | They stay in **Pinned** at the top, with the project's name under the title | One place for what is pinned, as today |
| j | A group's heading | A row: the project's name, pressed to fold or open it, and **+** for a new session there. Folded, it says how many wait | A heading of libadwaita's can do neither |
| k | Which project a tab is in | A button with its name, whose menu has **Open Project**, **New Session in Project**, **Move to Project…** and **Remove from Project** | It decides folders and rules, so it must be seen, and it is the way back |
| l | Notes when a project is deleted | Deleted with it. The question says how many | Nothing could show them or send them |
| m | Rules when a project is deleted | Deleted with it, and the question says so | An allowance must not outlive its place |
| n | A project's rule for a command | An allowance keeps the folders it was given for: those the project had, named on the card. It holds only where the run's working folder is in one of those **and** in a folder the project has now. A **Never** holds in any folder | Neither a session moved nor a folder added or taken out may widen it |
| o | Waiting and paused | Two states. The indicator counts what waits for an answer, not what the person paused | A pause is the person's own doing |
| p | What makes a file "changed since it was read" | Its content, compared by a hash, or that it is not there any more, whoever changed it | It also catches an editor, a formatter and a checkout |
| q | Near and far | A host is near at an address of this computer or of the local network. Beside each model its defaults lead to, the project keeps the host's type and address, and whether it was near and paid | The host's row may be gone when it matters, or lead elsewhere |
| r | When a project can be deleted | Once no run that began in it is unfinished: queued, working, waiting or paused, wherever its session is now. It can be archived at any time | A run keeps its project's rules to its end. Were a **Never** gone meanwhile, an allowance for everywhere would hold |

**Every package keeps these:**

- **Nothing changes for a person with no project,** but the sixth section, the indicator, the state shown on a row, **What Is Sent**, and a safer `write`.
- **A project's name and description are shown as plain text,** never as markup.
- **New strings go into all 14 catalogues.**

**Weighed and not proposed**

- **A project as another name for a folder.** Two projects could not share a folder, and one with none could not be. Decided against (1 and 2).
- **A project as a layer of settings** between the app's and the session's. Seven layers are enough, and a change to a project would reach into sessions begun long ago.
- **Folders of sessions or labels** (F4 of the [package proposals](package-proposals.md)). A project does what F4 asks of folders and an archive. Labels stay a proposal.
- **A whole development workspace in this step.** The review: "I would resist expanding this step into a complete IDE."

## The packages

In build order, as the review has it:

| Package | What | Size |
| --- | --- | --- |
| [WP-432](#wp-432-the-project-record) | The project record, its calls, and the project of each session, run, draft and collection | M |
| [WP-440](#wp-440-two-sessions-in-one-folder) | Two sessions in one folder: `write` refuses a file that changed since it was read, whoever changed it, and a line in the tab | L |
| [WP-433](#wp-433-the-projects-section) | The Projects section: the list, the page, create, edit, archive, delete; projects from folders already used | L |
| [WP-435](#wp-435-what-runs-and-what-waits) | The state of each session's run, on its row and in an indicator for the whole app | L |
| [WP-434](#wp-434-groups-in-the-sidebars) | Groups that fold in the four sidebars, a session moved, the way back to the project | L |
| [WP-436](#wp-436-what-a-project-gives-a-new-session) | Defaults for new sessions: folders, agent, models, instructions | M |
| | **[Stop and look, the first](#stop-and-look)** | |
| [WP-437](#wp-437-a-projects-collections) | A project's collections, offered in its chats and named to its agents | M |
| [WP-438](#wp-438-notes-for-a-project) | Notes for a project | M |
| [WP-439](#wp-439-approval-rules-for-a-project) | Approval rules that hold in one project | L |
| [WP-441](#wp-441-the-project-page-second-half) | The project's page: unfinished plans, the repository, spending | M |
| [WP-444](#wp-444-what-instructions-are-sent) | What instructions are sent, in the last request and in the next: each part, its source and its size | M |
| | **[Stop and look, the second](#stop-and-look)** | |
| [WP-442](#wp-442-the-command) | `--project` for the commands that start sessions, and what becomes of those sessions | M |
| [WP-443](#wp-443-the-pages-and-the-last-checks) | The user's pages and the last checks | S |

**Why this order.** WP-440 comes before anything that invites several agents into one folder. WP-435 comes before WP-434, so that the groups are ordered and shown by state from the beginning. WP-444 comes after the notes and the project's instructions, which are two of its parts.

**What needs what.** All but WP-440 need WP-432. WP-434 needs WP-433 and WP-435. WP-441 needs WP-433 and WP-435. WP-442 needs WP-436.

**The branch** is the user's to make. The next number after this step is WP-445.

**Rules for every package**

- **A sentence of the user's pages that a package makes false is put right in that package.** WP-443 reads the pages whole.
- Tests are run as [How the tests are run](README.md#how-the-tests-are-run-since-2026-12-24) has it.

### WP-432. The project record

- **Schema 57:**
  - `projects`: id, name, description, main folder or none, further folders, defaults, when made, changed and archived. An id is never used again, so a project made anew under an old name starts with nothing.
  - `project_collections`: which collections are in which projects. A row goes with its project or its collection.
  - `sessions.project_id`, null for none.
  - `runs.project_id`, with an index: the project the run began in, never changed by a move.
  - `drafts.project_id`, for a draft with no session yet. A draft of a session has the session's project and none of its own, and the table refuses both at once.
  - Deleting a project sets the three columns to null.
- **A project with an unfinished run is not deleted** (proposal r). The daemon refuses it by `runs.project_id`, not by where the sessions are now, and names the runs. It looks and deletes in one transaction, so that no run can begin in between.
- **Every session, run and draft there is has no project** after the upgrade.
- **Calls:** `projects/list`, `projects/get`, `projects/put`, `projects/delete`, and a notice that the projects changed. `sessions/update` takes a project or null. A message that makes a session may name its project, beside `sessionSettings`. `sessions/list` and `sessions/overview` give each session's project.
- **Who may:** proposal e, refused in the daemon and not only in the window.
- **A folder** is checked as a path when it is stored and kept by its real path, as the Folders page does it. It is not granted.
- **Tests:** the upgrade from 56 with sessions, runs and drafts in it; a name taken, case aside; a project deleted with sessions, drafts and collections in it, all of which stay; the deletion refused for a run in each of the four states, one of them in a session moved elsewhere and one a command's; a run started as the project is deleted; a session moved while its run works, and its earlier runs, which stay where they were; a draft that becomes a session; each caller refused what it may not do.
- **Triggers:** `table`, `call`, `module`, `string` for the refusals.

**As built (2026-12-29, `032f20f`).**

- **The store** is `src/project_store.py` (`ProjectDatabase`: `projects`, `get`, `named`, `put`, `delete`, `unfinished`, `check_open`, `move`), the calls `src/engine/projects.py` (`ProjectCalls`). The errors are `ProjectNotFoundError` (-32080), `ProjectRefusedError` (-32081, `data.field`, or `data.reason` `archived`) and `ProjectBusyError` (-32082, `data.runs`: `taskId`, `contextId`, `title`, `kind`, `origin`, `state`).
- **The migration** adds the three columns with `ALTER TABLE`, the draft's `CHECK` among them, so no table is made anew. Indexes: `projects_folded_name`, `sessions_of_project(project_id, updated_at DESC, id)`, `runs_of_project(project_id, created_at DESC)`, `project_collections_by_collection`.
- **A record of a project** has `lastActiveAt` beside what the page lists: when a session of it was last active, null for none. The lead's brief allowed it where the index gives it for nothing.
- **`projects/put`** takes `name`, `description`, `folder`, `folders`, `archived`, `collectionIds` and `homeConfirmed` (the home folder's second confirmation, as `folders/add` has it), and answers `{project, created}`. What is left out of a put with `id` stays. **`defaults` is not taken yet:** WP-436 gives it its checks. A name is held to a saved agent's rules: one line, at most 100 characters, no space at either end, NFC. A description has at most 2,000 characters, a project at most 32 further folders.
- **Case aside is `casefold`:** "Straße" and "STRASSE" are one name.
- **A folder's refusals are the Folders page's own sentences,** and some say "cannot be granted" though a project grants nothing. WP-433's dialog says them in its own words.
- **A paused run is kept in the state of one that waits** (`TASK_STATE_INPUT_REQUIRED`), told from it by its interrupt's reason, `tureen:paused`. The deletion looks for the four states of `runs_one_open`.
- **One writer:** `runs` is written only in `RunDatabase.start_run`, whose three callers (`_start`, `undo_compact`, `compact`) are jobs of the writer, as the deletion is. A message that names a project is looked at twice, as it arrives and in the transaction that makes its session: one deleted in between refuses the message and makes nothing.
- **A draft:** `drafts/save` takes `projectId` for a draft with no session, and one with a session that names a project is refused. A save that leaves it out takes it away, so WP-434's window sends it with every save. A draft may name an archived project, so that saving loses nothing; the send is then refused.
- **A session of a quick ask or of an outside client** is refused a project. A command's session may be in one.
- **A command an agent started** may call `projects/list` and `projects/get` (they are of the class that reads), and nothing else here: as WP-442 and WP-443 have it.
- **`sessions/get`, `sessions/list` and `sessions/overview`** give `projectId`; a draft's row in the overview gives its own, or its session's.
- **An outside MCP client:** no record that reaches one holds a project. The lane reads a session's `origin` alone; a test asks through the door and finds none.
- **The window** ignores the new notice until WP-433 gives it a list (`directory.py`).
- **CI:** the token could not open the pull request, and the workflow runs on a pull request only. It runs once the user has opened #49.

### WP-440. Two sessions in one folder

- **What an agent saw of a file is kept as a hash of the whole file,** with the result of each `read`, `edit` and `write`, in the run's log. For every run that has file tools, also one with a single agent and sub-agents off.
- **The hash is of the version the agent was given.** `read` opens the file once and goes through it once, and the bytes it gives are among the bytes it hashes. It never opens the path again for the hash. A file that changes under the read then gives a hash that no file has, and `write` is refused, which is the safe side.
- **A `read` of a part counts for the whole file:** a change anywhere in it refuses the `write`.
- **"There is no such file" is something seen too.** A `read` that finds none keeps that.
- **`write` compares under the lock,** just before it writes: if the path does not hold what this agent last saw, it is refused, in words that tell the model to read it again. So it is when:
  - the file changed;
  - **the file was deleted since.** The agent may make it again once it has looked and found none;
  - another made a file where this agent had found none.
- **`export_diagram`** goes by the same rule. **`edit`** needs nothing more.
- **A file larger than `write` takes** is kept as too large and not hashed, by the mark `file_changes` has for it.
- **It catches** a change by another session's tools or commands, by the person's editor, by a formatter and by a checkout. The agent's own command counts too, which costs it one more read.
- **Who changed it.** The model reads that another agent of the run did, or another session, or only that the file changed. **It is not given the other session's title,** which may say what the person is doing elsewhere. The step in the timeline names the session, with **Show**.
- **What a run's commands changed** leaves nothing out in the window. A file that another session's tools wrote in the same time is listed with that session's name, and where Tureen cannot tell who changed it, the line says so.
- **A line in the tab** while another session's agent works in the same folder, one inside it or one that holds it: which session, with **Show**. It stops nothing.
- **Still not caught, and said on the user's page:** a file this agent never looked at, which is replaced as today; and a program outside Tureen that writes between the comparison and the replacement.
- **Measured:** what the hash adds to a `read` of a small part of a file of 16 MiB, the largest the file tools write.
- **Tests:** two runs of one agent each, sub-agents off, on one real file; a file changed by a command, by hand and by a checkout between read and write; a file deleted between them, then read, then made again; a file made where none was found; a file read in part and changed elsewhere in it; a file replaced, and one written over in place, in the middle of a read; a title that is not in what the model reads; a file changed and changed back, which is written; a new file nobody looked for; a restart between read and write; the line as the other run begins and ends; a folder inside another.
- **Triggers:** `tool`, `string`, `page`; `table` if an index is added.

**Cut in two by the lead (2026-12-29),** as the lead's prompt allows for a package marked L: WP-440a, the tools and the engine (what an agent saw, the comparison, the words, what commands changed), and WP-440b, the window (the step that names the other session, the changes' list, the line in the tab). The app works after each.

**Settled by the lead, for the user to change:** what "this agent last saw" reaches back to. Within a run it is the run's log. Where the run under way has not looked at the path, **the newest look of the session's earlier runs counts,** for the session's first agent: the model still has that `read` in front of it and writes from it. A sub-agent lives in one run and has its own looks alone.

**As built, the first half (WP-440a, 2026-12-29, `ba59781`).** Read by a fresh reviewer; six of its points and one of the lead's trial were mended before the commit.

- **What a result keeps:** `facts.saw` (`types.SAW`), `{path, holds}`: the file's real path and the SHA-256 of the whole of it, `none` for no file, or `large` past 16 MiB. A `read` that finds no file keeps it with its error; no other failed call keeps one.
- **`read` passes the file through once** (`files.Passing`): text, a PDF's bytes and a picture's alike. The start of the file is read beside it only to tell what it is.
- **The comparison** is in `_FileTool._change`, under the path's lock, for `write` and `export_diagram`. A refusal keeps `facts.stale` (`types.STALE`): `{path, why}`, `why` one of `agent`, `session`, `changed`, `deleted`, `made`, with `{contextId, runId}` where another session is known. A file that is over 16 MiB now is refused in the words `write` had for that, whatever was seen.
- **Where the look comes from** (`Executor._seen`): the run's log, the calls of the reply under way that came before, and for the session's first agent the earlier runs whose messages are still current (`RunDatabase.look_before`).
- **A `read` of the same reply does not count.** The model wrote its `write` before it was given that `read`'s result. Found by the trial below: a small model answered a refusal with `read` and `write` in one reply every time, and as first built the stale write then passed.
- **An `edit` moves the look on only where it began from what the agent saw,** or the agent had no look. An `edit` of a file that changed elsewhere still edits; the agent's next `write` is then refused until it reads. The plan's "`edit` needs nothing more" holds for the edit itself. Settled by the lead after the reviewer showed the other session's change lost without it.
- **In the Flatpak** the check for a deleted file goes through the path as Tureen opens it (`paths.seen`). As first built it looked at the real path, which a folder from the file dialog does not have in the sandbox, and every `write` after a `read` was refused as deleted.
- **Who changed it** is known only where a file tool did (`FileChangeDatabase.changed_by`, the newest change alone). A command's change, an editor's and a checkout's are "changed". After the agent's own `edit` of a file another session changed, a refused `write` says "changed" too.
- **What commands changed:** the test showed the lead's reading right. A file another session wrote meanwhile was listed as this run's. `changes/diff`'s `outside.changedBy` now names such a session, `[{path, contextId, runId}]`: one whose file tool changed the path while the run worked, not that it alone did. Nothing is left out of the list.
- **Not caught, three things:** a file the agent never looked at; a program outside Tureen that writes between the comparison and the replacement; **and a link pointed at another file since it was read,** since a look is kept by the real path. The third is the lead's addition to the user's page.
- **The five sentences,** as tried on three small models through OpenRouter (`liquid/lfm-3-1.7b:free`, `meta-llama/llama-3.1-8b-instruct`, `mistralai/mistral-nemo`; 60 requests, $0.0007). The first wording, "Read it again, then make your change", was taken by one model as words for the person. With the tool named, it read again more often: "{path} has changed since you last read it, so nothing was written. Call read on {path} now, then make your change to what it holds." A file deleted is still told to the person by that model in place of a `read`, which does no harm.
- **Measured:** the hash adds 15.5 ms to a `read` of the first 100 lines of a file of 16 MiB (0.40 to 15.86 ms, median of ten), 1.5 ms at 1 MiB, 0.4 ms at 64 KiB. The look across 50 earlier runs with 2,000 calls takes 0.2 to 0.6 ms where the newest call matches and 8 to 41 ms where none does, by the size of the results (500 to 16,000 characters each). It is asked under the file's lock, only where the run has no look at the path, so for each new file a later run makes. A session far longer than that will pass 50 ms.
- **No table, column or index** was added: the schema is still 57.

**As built, the second half (WP-440b, 2026-12-29, `04fe43b`).** Read by a fresh reviewer; six of its points and one of the lead's were mended before the commit.

- **The step** of a refused `write` or `export_diagram` has a line for the person over the model's own words: which of the five it was, and that nothing was written. Another session is named by its title as it is now, with **Show** (`other_sessions.SessionLine`, the title read by `sessions/get` each time the line comes into view; `run_words.stale_words`). A session deleted since is "another session", with no button. `tureen agent` and `tureen history show` print the same sentence after the step's ending, with the title and no button; a title that cannot be read in 2 seconds is "another session", and the print goes on.
- **What commands changed:** under a path in `changedBy`, **Also changed by “{session}”** with **Show**, in the panel, the Changes window and `tureen history changes`. Under the list one line: "Where no session is named, Tureen cannot tell who changed the file." where a session is named, and "Tureen cannot tell who changed these files." where none is. **So every such list has a line more than before.** The list is drawn anew only where it differs from what was drawn; a title changed while it stays in view is seen when it next comes into view.
- **The line in the tab** (`other_sessions.FolderWorkers`), under the task after the line of a refused setting, and in a recipe's tab after the folder's note: "“{session}” has an unfinished run in this folder.", "in a folder inside this one" or "in a folder that holds this one", with **Show**; for more, a count, the first by name and **Show All**, a list with a **Show** each. Run is as it was.
- **"Has an unfinished run", not "is working".** The four states count: queued, working, waiting for the person, paused. A pause does not expire, so "is working" would have stood for days and been false. The lead's wording; the plan's "works" is meant widely.
- **The engine's read** is `folders/workers`, `{folder, contextId?}` giving `{folder, sessions: [{contextId, title, folder, state}]}`, the window's alone: one query of the open runs of kind `agent` or `recipe` whose request names a folder (`RunDatabase.open_in_folders`), each folder resolved, the asking session left out. A command's and an outside client's run in the folder is in it. A single tool run is not.
- **When it is read:** while the tab is in view, as it opens, as its folder or session changes, and once for a burst of the notices that any run moved (`WindowLink` calls `runs_moved` on each agent's tab). One read under way and one after it at most. A tab with no working folder, and one whose session is being made, asks nothing. A read that fails leaves the line and is asked again at the next move.
- **During the tab's own run the line is out of sight,** folded with the other lines under the task; opening the lower part shows it. Left so by the lead, for the user to judge at the stop and look.
- **A command an agent runs can read other sessions' titles,** and could before this step: `sessions/list` and `sessions/get` are open to it. What point 29 keeps is that Tureen puts no title into a tool's result by itself. `tureen history show` and `history changes` now print the title beside the file.
- **18 strings** in 14 catalogues; "Show" was not there before. The translations were read by nobody who speaks the languages.
- **`COUNTS` is gone** from `tests/test_window_modes.py` (since `6ca25af`); a brief should not name it. `tests/seconds.json` holds the seconds a file takes for CI's parts, and a file missing there gets a default.

### WP-433. The Projects section

**First, a measurement:** the header with six titles and the indicator of WP-435 at its widest, in all 14 languages, at 360, 600, 900 and 1200 px, with large text, in German and in Arabic from right to left, and an agent's side pane open in a narrow window. If it does not fit, stop and bring the figures to the user.

- **The sidebar:** search by name, the active projects with the one used last first, then **Archived**. An empty list says what a project is.
- **The page of a project** answers "Where did I leave off, and what needs my attention?" From the top: name, description and folders, with **New**, **Edit…** and the menu; **Needs attention**; **In progress**; **Recent sessions**; **Knowledge**. WP-441 adds the plans, the repository and the spending in between. A part with nothing in it is not shown.
- **The order of the sessions:** waiting for you, working, queued, failed and not read, pinned, then the newest. Until WP-435 is built, which gives the states, pinned and then the newest.
- **Collections** have **Add Collection…** and **Remove**, which takes one out of the project and not out of the library.
- **A session opens in its own section,** in a tab, as from that section's sidebar.
- **New and Edit** are one dialog: name, description, main folder and further folders, chosen with the folder picker there is. A folder not granted yet is granted there by the picker's own question or left as it is.
- **Archive and Unarchive.** An archived project has no group in the sidebars and is offered for no new session. Its sessions stay in Projects and are found by search. A run that works goes on, and is still in the indicator.
- **Delete…** says what stays and what goes: how many sessions and collections stay, how many notes and rules go. **While a run of the project is unfinished** it cannot be deleted: the dialog lists those runs, each with **Open**, those in sessions moved elsewhere too, and offers **Archive Instead**.
- **From Folders You Used…** (decision 8): on the empty page, and in the sidebar's menu later. It lists the working folders of the agent sessions that are in no project, each with its number of sessions and a name made from the folder's last part, which can be changed. Nothing is ticked to begin with. For each one ticked, Tureen makes a project and moves those sessions into it. A session that already has a project is never moved by it.
- **Tests:** made, edited, archived and deleted; a project with no folder; a folder that is gone; a name that holds markup; archived while a run works; the dialog that refuses, and Archive Instead; the list of folders with two sessions in one folder, one in a folder inside it and one that has a project.
- **Triggers:** `module`, `string`, `page`.

**The measurement (2026-12-29), brought to the user.** The real window on Broadway with a stand-in sixth page and a stand-in indicator, Adwaita Sans 11, in all 14 languages. Scripts and figures: `/var/tmp/tureen-step23/wp433/`. X11 and Wayland were not tried.

The header's least width in px, the same in every language, since the switcher only shortens titles (`policy` narrow):

| Header | Close alone | Minimize, maximize, close | Close alone, text 1.5 | Three buttons, text 1.5 |
|---|---|---|---|---|
| Today: five titles | 194 | 268 | 219 | 293 |
| Six titles | 215 | 289 | 245 | 319 |
| Six and an icon alone | 257 | 331 | 287 | 361 |
| Six and one number | 260 | 334 | 300 | 374 |
| Six and the indicator at its widest | 314 | **388** | 359 | 433 |

- **With three buttons in the title bar, Ubuntu's default, the widest indicator does not fit 360 px** (388). With the one number that WP-435 keeps in a narrow window it fits (334), and with GNOME's close alone everything fits.
- **No title is cut at 900 px or more** in any language at ordinary size.
- **At 360 px all six titles are cut** in English and ten more languages (today two to five are). At 600 px one to four are cut where none or one is today.
- **With large text (1.5)** one title is cut at 900 px in de, es, fr, pt and sw, where none is today.
- **Seen on the way, there before this step:** in Spanish the window's content needs 372 px at ordinary size, so it does not fit 360 today; with large text seven more languages need 371 to 521. An agent's tab with the side pane open needs about 535 px.
- **Ways out, not chosen:** the titles in a bar at the foot of a narrow window (`AdwViewSwitcherBar`), which by subtraction leaves the header about 265 px and cuts fewer titles than today's header does; or a larger least width.
- **The lead went on building** with Projects first in the switcher as it is and no indicator, since the plan's own narrow indicator fits. The narrow form of the titles is the user's to judge.
- **The section in view is not kept today,** and none is added: the window opens on Chats, as the plan says.

**Cut in two by the lead:** the section, its page and its dialogs (WP-433a), then **From Folders You Used…** (WP-433b).

**As built, the first half (WP-433a, 2026-12-29, `091d832`).** Read by a fresh reviewer; twelve of its points were mended before the commit.

- **The section** is a view of its own, as Knowledge is (`widgets/projects_view.py`): an `Adw.NavigationSplitView` with an `Adw.Sidebar`, folded by the window's `narrow` breakpoint, with Back between the list and the page. Projects is the first page of the header's stack, and Chats is chosen explicitly as the window is built. Nothing in the source goes to a section by its number.
- **The sidebar:** search by name, case and accents aside; the active with the one used last first (`lastActiveAt`, else `updatedAt`); **Archived** by name; **+**. With no project the page says what one is, with **New Project**.
- **The page** (`widgets/project_page.py`), from the top: the name, **Edit…** and a menu (**Add Collection…**, **Archive** or **Unarchive**, **Delete…**); a line that it is archived, with **Unarchive**; the description; the main folder and, in an expander, "and N further folders", each with **Not granted** and **Grant…** or **Not there any more**; **Recent Sessions**, ten and then **Show more**; **Knowledge** with **Add Collection…** and **Remove**. A part with no row is away (`Part`). In the Flatpak a folder that is not granted is never said to be gone, since it may only be out of sight.
- **New on the page is left out** until WP-434 can put the new session into the project.
- **It follows by reading again,** on a worker and only while in view: at the notices of projects, folders and collections, and once for a burst of the notices of sessions and runs (`WindowLink` calls `ProjectsView.moved`). A search draws the list alone.
- **New and Edit** are `ProjectDialog`. A name is held to one line and 100 characters before the call. An edit sends only what changed; **the further folders are sent as what was added and taken out, applied to what the project has at the save,** so that another window's change to them is kept. A refusal is said at its field and the dialog stays: a taken name by `data` `{field: 'name', reason: 'taken', name}` (added in this half), a folder by `{reason, path}` (`path` added for every reason), in words of the dialog's own, since the Folders page's say "cannot be granted". A project deleted meanwhile: "There is no such project.", and the dialog stays.
- **Delete…** reads `projects/get` for its `counts` (`{sessions, drafts, collections}`, added in this half; every session, a command's too) and says what stays; drafts are counted too. The refusal's dialog (`UnfinishedRuns`) lists the runs from the refusal itself, each with **Open**, and **Archive Instead** unless it is archived already. "Waiting" stands for a paused run too, until WP-435.
- **`sessions/list` takes `projectId`,** an id or null: the history's sessions alone unless an origin is asked, the pinned first and then the one last active, with a cursor of its own. Without it the call is as it was. The statement names its index (`INDEXED BY sessions_of_project`): after an `ANALYZE` SQLite chose `sessions_recent` and walked every session; Tureen runs none today. **For null it sorts every session in no project at each page,** since `is_pinned` is not in the index: nothing asks for null yet, and WP-434 should not through this call.
- **Not tried:** a screen reader and movement by keyboard, by hand or by a test; any language but English at 360 px with this section; X11 before CI.
- **39 strings** in 14 catalogues. The translations were read by nobody who speaks the languages.

**As built, the second half (WP-433b, 2026-12-30, `a167cc7`).** Read by a fresh reviewer, who found no way for a session that has a project to be moved; seven of its points were mended before the commit.

- **Two calls, the window's alone:** `projects/usedFolders` gives `{folders: [{folder, sessions, name, gone}], more}`, and `projects/fromFolders` takes up to 200 lines `{folder, name, homeConfirmed?}` and answers for each the project and how many sessions were moved, or the refusal, with the `data` `projects/put` gives.
- **A session's working folder** is `request.folder` of its settings, which is what its agent's tab shows. So **only an agent's session is in a line:** a recipe's folder is chosen for each run and `tureen run --folder` keeps none in the session. A command's session that was given a folder in a tab counts. A quick ask's and an outside client's never do (`project_store.APART`, which `sessions/update` now uses too).
- **By the real path, exactly.** Spellings of one folder are joined before the list is cut at the 200 used last. A folder inside another is a line of its own. 2,000 spellings, half of them links, cost 86 ms to resolve.
- **One transaction a line** (`ProjectDatabase.make_of_folder`): the project is made and the sessions are looked for and moved in it, so a session given a project a moment before stays where it is, and a refused line leaves nothing and undoes no other.
- **A ticked folder that leads elsewhere by the time of the write is refused** (`moved`), with nothing made: it was replaced by a link since the list was read. Found by the reviewer; without it the project took the link's target and that folder's sessions.
- **A folder that is gone can be ticked** and is the project's folder, as a project keeps one that goes missing later. Settled by the lead: the brief said both that and "the same checks as `projects/put`", which refuses one. `projects/put` is as it was.
- **The dialog** (`widgets/used_folders.py`): a line a folder with a tick box, its path, "{n} agent sessions" and the name in a field; nothing ticked; **Make Projects** off until a line is ticked, every ticked name fits and no two are alike. A refusal is said at its line, which takes the focus. Where the whole call fails, the list is read again, so that lines made before the failure leave it. It is on the empty page beside **New Project** and in a menu in the sidebar's header.
- **Whether a folder is there** is one rule now, `tools.paths.there`, for this list and the project's page: one that may not be looked at counts as there.
- **Not closed:** past the client's 30 seconds the daemon may still be making lines; one made after the dialog read the list again is still listed.
- **9 strings.**

### WP-435. What runs and what waits

**First, a measurement, before anything changes:** four runs at work for some minutes, how often the sidebars are read again, how long each read takes and how long the window's main loop is held. Every section's sidebar is read at each move today, so the sum matters more than one read. If the rows' states make it worse, only the section in view is read again and the others as they are shown.

**The states**

- **Six on a row,** in the sidebars and on a project's page: **Waiting for you**, **Paused**, **Working**, **Queued** where four runs work already, **Failed** and **Finished**, the last two until they are read. Else nothing.
- **Read** means that the session's tab was in view after its run ended. `sessions.seen_at` keeps it. After the upgrade every session counts as read.
- **By an icon and in words:** the words are the icon's tooltip and what a screen reader is told. No state is shown by colour alone.
- **A project in the list of Projects** says how many of its sessions wait, or else how many work.
- **A queued run says so in its tab** too, with how many work before it.

**The indicator**

- **A button in the header, beside the menu, in every section:** how many wait for you and how many work. With neither it is an icon alone, so that the header does not move, **with a small dot while a run that failed has not been read,** which its tooltip and a screen reader say in words. In a narrow window it keeps only the number that waits.
- **Pressed, it lists them:** waiting for you, failed and not read, working and queued, each with its project, its title and **Open**. **Show Activity** at its foot opens the Activity window.
- **It reaches past the sidebars:** a session in no project, in an archived one or beyond the five groups is there too. So is a run of a command or an outside client that waits for the window, whose **Open** leads to its card in the Activity window.
- **Nothing is answered from the list.** A question is answered on its card, as from a notification.

- **It may be cut in two as it starts,** the states and then the indicator.
- **Tests:** each state and each change between them; paused and waiting told apart; a run that fails with nothing else at work, and the dot gone once it is read; a run that ends while its tab is in view, and while another is; an agent that waits while Images is in view; six projects, the one used longest ago waiting; a command's run that waits; an archived project's run; a restart.
- **Triggers:** `table`, `call`, `module`, `string`, `page`.

### WP-434. Groups in the sidebars

- **The groups** as drawn above, in Chats, Decisions, Images and Agents, each with the kinds of its own section. The groups for sessions in no project keep today's titles.
- **Which groups:** proposal h. A project with a session there that waits is shown whatever was used last.
- **A group folds** by its heading, and stays as it was left, for each section, over a restart. Folded, it says how many of its sessions wait. **+** on the heading starts a new session there.
- **`sessions/overview` gives the groups in one read,** as it does now, however many projects there are.
- **A search** goes through every project, the archived too, and through folded groups. A row found says its project.
- **Move to Project…** in a row's menu: the active projects, **No Project** and **New Project…**. A draft has it too.
- **What a move changes is said first,** where it changes something for the session's next runs, as for an agent when either project has notes, rules or collections:

```
Move to Garden house?

This session keeps its folders, model, tools and instructions.
Its next runs use the notes, collections and approval rules of Garden house.

The 3 commands always allowed in Translations are no longer allowed by it.
Its working folder, ~/Projects/translations, is not a folder of Garden house,
so the commands always allowed there are not allowed here either.
What you allow everywhere stays allowed.

                                                    [Cancel]  [Move]
```

- **Each sentence is there only where it is true.** The last one always is, where a rule is spoken of: another rule, a setting or the folder's trust may still let a command run unasked.
- **The tab says its project** on a button (proposal k), which is the way back to the project's page. An agent's tab has it first in the agent's row. Where it goes in the other tabs is settled in the package, with a picture for the user.
- **Measured:** the overview's read with 2,000 sessions in 50 projects, against today's, and WP-435's measurement again with the groups there.
- **Tests:** each section's groups; six projects, the one used longest ago waiting; folded and opened, and after a restart; a session moved, by this window and by another client, with the question and without; Show more in a group; the narrow window; a right-to-left language; the heading by keyboard and to a screen reader.
- **Triggers:** `call`, `string`, `page`; `setting` if the folds are kept as one.

### WP-436. What a project gives a new session

- **For an agent:** the folders, a saved agent or the built-in one, and what differs from it: model, tools, MCP servers' tools, skills, limits. Kept in the form of a saved agent's document, so that the same checks are made. It is set by **Save as Project Defaults** in a tab's menu, or on the project's page.
- **For a chat, a decision and an image:** a model for each.
- **Instructions for the project,** at most 8 KiB, checked as **Your Instructions** are. A new chat has them in its system prompt field. A new agent has them as a text of its own beside its instructions, shown in the Instructions panel and sent after **Your Instructions** and before the notes. A saved agent's instructions are not replaced.
- **A tab moved into a project before its first run:**
  - The task written and the files attached are never touched.
  - Where the person has changed no setting, the project's defaults are put in.
  - Where they have, Tureen asks: **Keep My Settings** or **Use the Project's**.
- **A folder that is not granted** is chosen all the same, and the tab says that it needs a grant, with the way there. Nothing is granted by a default.
- **With no folder,** the tab begins with **Files and Commands** off, so that **Run** is on. Choosing a folder later leaves the switches as they are and says where they are.
- **A saved agent that is gone** gives way to the built-in one, and the tab says so.
- **A model that is gone** gives way to the app's own default, and the tab names both.
- **A host that leads elsewhere** is noticed as well: its address or its type is not what the project kept (proposal q). The tab says what it was and what it is.
- **In both cases Tureen asks before anything is sent,** where the model was near and is now far, or was not paid and is now: which model, on which host, at which address, in place of what. The first message or run waits for the answer. It is asked whatever **Paid hosts** says, and looked at as the message or run is sent, not only as the tab opens.
- **Yes** holds for this session. **Use This from Now On** also makes it what the project keeps.
- **It goes for every model the defaults lead to:** an agent's own, those of its roles, and those for chats, decisions and images.
- **Tests:** each default in a new session; the project changed afterwards and the session as it was; a tab moved to a project untouched, with settings changed and with a task and files; no folder; the agent gone; a near model gone with a near, a far and a paid default; the host itself removed; a host moved from near to far, made paid, given another type and only another name; a host changed after the tab was opened and before it was sent; the two answers.
- **Triggers:** `setting`, `call`, `tool`, `string`, `page`.

### WP-437. A project's collections

- **In a chat of the project,** the choice of sources has two headings, **Project Collections** and **Other Collections**. **Use Knowledge** stays off (decision 7).
- **A collection that does not fit** with those chosen, is empty or is not fully indexed says so in the list, before a message is written.
- **To an agent of the project** that may search collections, the system prompt names them, by name alone and at most 1 KiB. **List Models** gives them first and marks them.
- **The others stay within an agent's reach,** and the project's page says so under **Knowledge**: a collection in a project is not private to it.
- **On the Knowledge page,** a collection says which projects it is in.
- **Use in Chat,** on the project's page, opens a new chat of the project with that collection on.
- **What outside MCP clients see does not change.**
- **Tests:** two collections that do not fit together; one not ready; one in two projects; one deleted; a collection's name that holds line breaks.
- **Triggers:** `tool`, `string`, `page`.

### WP-438. Notes for a project

- **Three scopes, and a check in the table** that refuses a fourth:

| Scope | `folder` | `project_id` |
| --- | --- | --- |
| Everywhere | null | null |
| A folder | set | null |
| A project | null | set |

- **Every query names its scope.** None asks for "no folder" alone any more: a place's notes, its count and its limit, a note corrected or moved, **Forget All**, the folders' counts for the page, and the notes a run's log holds by place.
- **An agent of the project** is sent its working folder's notes, then the project's, then those of its further folders, then those for everywhere, still 4 KiB in all.
- **`remember` can save for the project,** and asks every time, as it does today. `recall` and `forget` follow.
- **The limits are a folder's:** 200 notes, 500 characters each.
- **The Memory panel and the Memory page** show them under the project's name, and **Belongs To** offers projects.
- **Deleting the project deletes its notes** (proposal l), by the table itself and never by setting the project to null, which would make them notes for everywhere. Archiving keeps them.
- **Tests:** a project's note made with no working folder, which no other run is sent, finds or counts; each query above with all three scopes there; what each run is sent, with and without a folder; a session moved between two runs; a sub-agent, which may only read; the question's words; another project's note, which must read as one that is not there; the project deleted, and one made again under its name.
- **Triggers:** `table`, `tool`, `call`, `string`, `page`.

### WP-439. Approval rules for a project

**What always holds:**

1. **A Never for everywhere** wins over a project's allowance.
2. **A project's Never** wins over an allowance for everywhere.
3. **A project's allowance** holds in no other project and in no session without one.
4. **For a command,** it holds only in the folders it was given for, and only while they are the project's (proposal n).
5. **No rule of a project** reaches a run that an outside MCP client started.
6. **A project deleted** takes its rules with it, by the table itself. None becomes a rule for everywhere. No unfinished run is left to miss them (proposal r).
7. **A rule taken back** is gone from the next call, also in a run that works.
8. **A question keeps the project it was asked in.** Its session moved meanwhile, a rule it writes is for the project and the folders the card named.

**What a change does to the commands a project allows:**

| Change | What becomes of them |
| --- | --- |
| A folder is taken out | They stop there |
| The last folder is taken out | None holds. They stay in the list, marked as holding nowhere |
| A folder is added | They do not hold there. The next such command asks, and **Always Allow in This Project** on its card adds the folder |
| A folder is put back | They hold there again, and the dialog says how many as it is put back |
| A session is moved | Its working folder must pass as any other's |
| Any of these | The project's Nevers hold as before |

- **The project is part of what a rule is:** in the table, in the index that makes it one row, and in the comparison an import makes. So the same rule stands for two projects and for everywhere side by side.
- **On the card,** in a session of a project, **Always Allow** and **Never Allow** each get a second form, **in This Project**. The first names the folders where it will hold. In a project with no folder it is not offered for a command. How five or six answers fit the card is settled with the card drawn for the user.
- **Without a card:** a project's rules have **Add Never…**, which takes one of the rules that allow something everywhere, or the first words of a command. It needs a call of its own, the window's alone. It can only refuse, so nothing is ever allowed that way.
- **Preferences** shows a project's rules under its name, each allowance with its folders, and the project's page has a line that leads there.
- **A sub-agent's calls** go by the run's project.
- **The settings file leaves these rules out** and says how many.
- **A fresh reviewer reads this package,** since it decides what runs unasked. They begin with a list of every place where rules are read, written, compared, exported or handed on.
- **Tests:** each of the eight; the same rule for two projects with different effects; a session with project A's folder in project B; each row of the table above; a folder replaced by the one that holds it; a project that never had a folder; a Never made from an allowance for everywhere, which then refuses in this project alone, also in a run that works.
- **Triggers:** `table`, `call`, `setting`, `string`, `page`.

### WP-441. The project page, second half

- **Unfinished plans:** each agent session whose checklist has a step left, with its count, from the newest 20. A click opens the session at its plan.
- **The repository** of the main folder: its branch, and how many files are not committed, with their names. Read through the git tool's own checks, as the page is opened and by **Refresh**, never on a timer. Where the tool would refuse, the page says so.
- **Spending,** for the last 30 days and in all:
  - **By the project each run began in,** so that a session moved leaves its earlier cost behind.
  - **Four things told apart:** a cost that is known, zero among them; a sum of which some is not known; none known; and runs on a ChatGPT plan, which have no price. A compact's cost counts.
  - **What it counts:** the runs still kept. A session deleted, or removed from the activity, takes its cost with it, and the page says so.
  - **Not worked out from every run's log each time.** Whether `runs.usage` holds enough is read as the package starts. Else each run keeps its cost on its row as it ends, and older runs are worked out once.
- **Each part is left out where it has nothing to show,** as for a project with no folder.
- **Tests:** each part empty, full and refused; a repository that takes long; a session that cost something in two projects; each of the four; a compact; a session deleted.
- **Triggers:** `call`, `string`, `page`; `table` if a column is added.

### WP-444. What instructions are sent

With this step an agent's instructions come from up to ten places. In a model with a small context they compete with the task.

- **In the Instructions panel, What Is Sent,** with two views:

| View | What it shows |
| --- | --- |
| **Last Request Sent** | The instructions of the newest request, as they were sent, with its model, its time and its phase: planning, or at work |
| **Preview Next Request** | What the session's next run would begin with, under the settings as they are now |

- **Each view has the parts in the order they are sent,** each with where it comes from and about how many tokens it takes, by the estimate the context uses. Opened, a part shows its words, to be read. A line leads to where it is changed.
- **The parts,** as `agent.loop.system_prompt` joins them: Tureen's rules for tools; the words on sub-agents; roles and models; the folder's rules; `AGENTS.md`; **Your Instructions**; the project's instructions; the notes and the project's collections; the skills; the planning instructions; the agent's own.
- **What was sent is kept,** since nothing keeps it today and it cannot be made again. Each system prompt that differs from the one before is kept once with its run, cut into its parts, and each reply says which it was asked with. So the view stays right after a restart and after any change to the project, the settings or the folders. It goes when the run goes.
- **A run can have several.** An earlier one is chosen by its phase and time.
- **A run from before this package** says that its instructions were not kept. Nothing is guessed.
- **The preview** is made by the code that makes the request, so that the two cannot drift apart. `AGENTS.md` is marked where a run would ask about it first.
- **It says what it leaves out:** the tools' definitions, the conversation and what tools gave back take context too.
- **Agents only.** Chats can follow.
- **Tests:** the parts joined are byte for byte the system prompt that was sent; a run that plans first, looked at before and after its plan is approved, with another model there: the planning instructions are gone from the second; the same view after the project's defaults changed, after a role was bound anew and after a restart; the preview against what the next run then sends; a prompt sent many times and kept once; each part there and not there; a sub-agent's prompt not mixed in; a long part; an old run.
- **Triggers:** `table`, `call`, `string`, `page`.

### WP-442. The command

- **`--project NAME`** for `chat`, `decide`, `image`, `run` and `recipe run`: the session is made in the project, with its defaults. What the command names itself wins.
- **What becomes of such a session.** The history and the activity stay as they are:

| | A command's session in a project |
| --- | --- |
| On the project's page | Yes, marked **From a command** and with the day it will be removed |
| In the sidebars | No, until it is saved |
| In the indicator | Yes, while it works or waits for the window |
| In the project's spending | Yes, while it is kept |
| **Keep activity for (days)** | Removes it as today |
| `--save` | Puts it in the history: in the sidebar's group, and kept |

- **What keeps nothing** differs by command, as today:

| | `chat`, `decide`, `image` | `run`, `recipe run` |
| --- | --- | --- |
| `--no-log` | Nothing is kept once it has ended | Refused, with or without `--project` |
| **Record commands** off, no `--save` | Nothing is kept once it has ended | The same, which the package first shows by a test. The user's page says so |

- **What is not kept** is on no project's page and in no spending once it has ended.

- **With `--continue`** the session keeps its project, and `--project` is refused beside it. Moving is the window's.
- **`tureen projects list`,** so that a name can be found, without the descriptions, and the names in shell completion. The lead's addition.
- **An archived project** is refused, and so is a name there is none of, with the names that are near.
- **A project's folders** are asked about at the terminal as those of `--folder` are.
- **A default model that is gone,** or whose host leads to a far or a paid place now (WP-436), is an error that names both. A command never passes to another model by itself. With the model named in the command, it goes on.
- **Tests:** each command; each row of both tables, **Record commands** and `--no-log` each by itself; a host that leads elsewhere; a command that an agent started, which may list projects and start nothing.
- **Triggers:** `call`, `module`, `string`, `page`.

### WP-443. The pages and the last checks

- **A page of its own,** `documentation/projects.md`, and what changes in the pages on agents, chats, knowledge, the command, settings and data.
- **What it must cover beside the use:**
  - **The upgrade:** what a store from before has, and that nothing is put into a project unasked.
  - **Privacy,** in three parts:
    - **Sent with every request:** the project's instructions, its notes as far as they fit, the names of its collections, the paths of the run's folders.
    - **Not sent, but a tool can find it out:** its other notes, by `recall`; what its collections hold, by a search; and with commands on, what `tureen projects list`, `tureen rules list` and `tureen history list` print, so the names of all projects, the rules and the titles of sessions.
    - **Never sent, and printed by none of these:** a project's description.
  - **How runs behave:** four at once, the queue, two agents in one folder, a session moved, a project that cannot be deleted yet.
- **What a project does not do** is said there: it grants nothing, and it is no sandbox between projects.
- **CI is green on both architectures.**
- **Triggers:** `page`, and the one `[arm]` run.

## What must hold

The review's scenarios, those of its second round last. Each is a test of the package named.

| Scenario | What must happen | Package |
| --- | --- | --- |
| Six projects, the one used longest ago waits for an approval | It is in the indicator, and its group is shown | WP-435, WP-434 |
| An agent waits while Images is in view | The indicator says so | WP-435 |
| A project is archived while a run works in it | The run goes on and can be reached | WP-433, WP-435 |
| A project is deleted while an approval is open | It is refused, and **Archive Instead** offered. No rule of the project is ever one for everywhere | WP-432, WP-433, WP-439 |
| An agent moves between projects with different rules | What changes is said before the move | WP-434 |
| A project's note is made with no working folder | It is never a note for everywhere | WP-438 |
| Two agents in two sessions, sub-agents off, change one file | The stale replacement is refused | WP-440 |
| The project's local model is gone | A far or paid one is used only after a question | WP-436 |
| A tab the person has set up changes project | Their settings are kept, or replaced at their word | WP-436 |
| **From Folders You Used…** meets sessions that have a project | They stay where they are | WP-433 |
| A session with past cost changes project | The past cost stays with the first | WP-441 |
| A command's session starts in a project | It is seen and kept as the table of WP-442 says | WP-442 |
| A project is deleted and made again under the same name | It has none of the old rules or notes | WP-432, WP-438, WP-439 |
| The last folder of a project that allows commands is taken out | None of those allowances holds | WP-439 |
| A folder is added to a project that allows commands | They do not hold there until the person says so on a card | WP-439 |
| A project's agent works, and its session has moved elsewhere | The project cannot be deleted | WP-432 |
| An agent reads a file that another session then deletes | Its `write` is refused | WP-440 |
| The host of a saved model is changed from near to far | Tureen asks before it sends anything | WP-436 |
| An agent's plan is approved | **What Is Sent** shows the instructions without those for planning | WP-444 |
| A run in a project is given `--no-log` | It is refused, as today | WP-442 |

## Stop and look

**The first, after WP-436:**

1. **Make projects from the folders you used.** Are the names and the counts right?
2. **Make one with no folder.** Start a chat and an agent in it. Expected: **Run** is on at once.
3. **Start two agents in two projects, and go to Chats.** Expected: the header says that one waits, and leads you to it.
4. **Have two agents, in two sessions, replace the same file.** Let both read it before either writes. Then let the first write, and then the second. Expected: the second is refused, reads it again, and can then write. A file an agent never read is replaced without a word, so the reading matters.
5. **Move an old session into a project,** and one out of it. Does the question say what you need to know, and not more?
6. **Set up a tab, then choose a project.** Expected: you are asked, and your task is untouched.
7. **Set defaults, start a session, change the defaults.** Expected: the session stays as it was.
8. **Archive a project,** find one of its sessions by search, and bring the project back.

**To say then:** is Projects right as the first section? Are five groups in a sidebar too many, now that they fold? Is it clear which project a tab is in? Is the indicator quiet enough when nothing waits?

**The second, after WP-444:**

1. **Allow a command in one project,** and have an agent in another run it. Expected: it asks.
2. **Move that session to the first project,** with its old folder. Expected: it still asks.
3. **Have an agent keep a note for the project,** and start another there, and one outside it.
4. **Read What Is Sent** for an agent on a small local model that plans first, before and after you approve its plan. Is there something you would take out?
5. **Take the folder out of the first project** and put in another. Expected: the command asks there. Is it clear why?
6. **Read the project's page** after a day of work. What is missing, and what is never looked at?

## Later, perhaps

In the order the review gives them weight:

- **Handing on:** a summary or an approved plan given to a new session of the project, so that one agent researches, another plans, a third builds and a fourth reviews, each on its own model. The review calls it "particularly valuable for Tureen", and projects are what it needs first.
- **A task list:** tasks written down now and started later, or one after another. "Strong candidate for the next step."
- **Project actions:** test, build and run as buttons.
- **Worktrees:** a checkout for each task, and the full answer to several agents in one repository. A step of its own: the git tool refuses a linked worktree today (`tools/git.py`), as B8 of the [package proposals](package-proposals.md) says. The record leaves room for it, since a session's folder and its project are two things.
- **Collections kept to a project,** for a person who works for several clients.
- **A project written out** for another computer, once its form has settled. Its folders are paths of this one.
- **Recipes in a project,** and a schedule.

## Risks

- **Six titles and the indicator in the header** may not fit in some languages. WP-433 measures both before either is built.
- **The sidebars get longer.** A person with many projects may find a session less quickly than today. The limit of five groups, the folds and the search are the answer to try first.
- **The sidebars are read more often than they need be,** at every move of every run. WP-435 measures it first.
- **A project can look like a wall.** It is none: an agent in one project may search every collection and use every granted folder that is chosen for it.
- **A run that waits for days keeps its project from being deleted.** The dialog leads to it, and archiving is always there.
- **Two ways to give defaults,** a saved agent and a project. A tab must say where its settings came from.
- **`write` refuses more often than today,** also for a person who never makes a project. A small model may take the refusal badly. The words are tried on one before the package is done.
- **Rules are read, written and compared in many places.** One missed in WP-439 or one query missed in WP-438 would give a project's words or allowances to every agent. Hence the check in the table, the list for the reviewer and [what must hold](#what-must-hold).
- **At least five packages change the schema** (WP-432, WP-435, WP-438, WP-439 and WP-444). Each upgrade is tested from a store with real sessions in it.
- **The step is large:** thirteen packages, five of them L. The first stop comes after six.

## Related

- [Development plan](README.md), [step 10](step-10.md) (agents in one folder), [step 11](step-11.md) (saved agents), [step 17](step-17.md) (notes, and what a run changed), [step 21](step-21.md) (fewer questions by default), [step 22](step-22.md) (the side pane, the instructions a person may change), [package proposals](package-proposals.md).
