# Step 25: plans and task lists for a project

Begun as a plan on 2026-12-30. This page cuts step 25 of the [development plan](README.md) into packages, WP-465 to WP-475. **Nothing is built:** the build waits for the user's word, and comes after [step 24](step-24.md), which also changes the approval card. The user will add more packages, so the list is not closed. The next number is WP-476.

It follows from [step 23](step-23.md), which gave Tureen projects. A session has a plan today; a project has none.

| Part | What it holds |
| --- | --- |
| [What the user asked for](#what-the-user-asked-for) | The step, in a few lines |
| [Decided on 2026-12-30](#decided-on-2026-12-30) | What the user decided |
| [Still open](#still-open) | What waits for the user's word |
| [What the source has today](#what-the-source-has-today) | What the packages build on |
| [How it looks](#how-it-looks) | The project's page, the plan's window and the agent's tab, drawn |
| [How it is built](#how-it-is-built) | The lead's proposals, which stand unless the user objects |
| [The packages](#the-packages) | WP-465 to WP-475, in build order |
| [What must hold](#what-must-hold) | Scenarios, each with the package that proves it |
| [Stop and look](#stop-and-look) | What the user tries, twice |
| [Later, perhaps](#later-perhaps) | What is left out |
| [Risks](#risks) | What may go wrong |

## What the user asked for

- **Plans for a project.** "I'm considering a 'project plan or plans' functionality. Let agents create plans at the project level as well as the current agent/session level."
- **Tools for agents.** "Agents should have tools to read and update them."
- **Diagrams.** "Diagram functionality should be included."
- **A place to see them.** "Then we need a UI to see and be able to view them from the project page."
- **Task lists too.** "let's consider project task lists as well as narrative plans, similar to what sessions have now."

## Decided on 2026-12-30

| # | Decided | In the user's words |
| --- | --- | --- |
| 1 | **Project plans are kept in Tureen,** several to a project, and not as files in a folder. | "In tureen." |
| 2 | **Task lists as well as narrative plans, as two halves of one plan:** a document and a task list, and either may be empty. A list alone is a plan with no document. [Two other ways](#how-it-is-built) were weighed. | "similar to what sessions have now"; "Let's use A for question 1" |
| 3 | **Tools offered only in a project's sessions.** Sub-agents and chats only read. A rewrite of a document that another session changed since it was read is refused. | "recommendations good to start" |
| 4 | **Tureen asks once per run** before an agent changes a plan, and the card shows the change. Marking a task's status never asks. Adding a task does. | "use recommendations", twice |
| 5 | **Every agent is told the plans' names and progress.** A session that works on a plan is given the whole of it, and which version the person approved. | "use recommendations" |
| 6 | **The person can edit a plan.** | "Yes make editable via simple Markdown editor." |
| 7 | **Diagrams:** Mermaid blocks as today, named diagrams that belong to a project, and both copied with a session's plan that becomes a project's. | "use recommendations" |
| 8 | **The project's page has one part for plans,** high up, and a plan opens in the plan window there is. | "Use recommendation." |
| 9 | **An agent can be started from a plan or a task** in this step. | "Yes." |
| 10 | **Chats record what they cost.** | "Yes" |
| 11 | **The numbers begin at WP-465,** so that step 24 can still grow. | "to allow step-24 a few more packages if necessary" |

## Still open

**1. What does a chat on a computer of your own cost?** Its host gives no price, so it would still count as not known. WP-475 proposes that a host the person marked as not paid counts as nothing to pay, on a line of its own.

**2. More packages,** which the user will add.

## What the source has today

Read on `step-23` at `389d90e`, just before WP-443 was committed. To be read again when a package starts, since step 24 comes in between.

**A session's plan**

- **Two halves under one switch,** **Plan tool:** the document (`write_plan`, `agent/plan_document.py`) and the steps (`update_plan`, `agent/plan.py`). Either may be there without the other. `draw_diagram` is under the same switch.
- **The document** is in `plan_documents`: at most 64 KiB, the newest 50 versions kept, a number never used again. It is changed whole, or by one passage found exactly once in the newest version.
- **It goes with its session, and with the run that wrote it.** Both columns delete the version with them. A version whose turn was made again counts no more.
- **The steps are no table.** Each call of `update_plan` sends the whole list, at most 50 steps of 500 characters, and the newest event in the run's log is the plan. Two sessions sending whole lists would each undo what the other did.
- **Neither tool asks or counts** (`Tool.unasked`), since they change only the run's own record.
- **A later run is given both** in one note as it begins (`events.PLAN_GIVEN`, `loop._give_plan`), the document whole or by a handle. A summary keeps them.
- **The person does not edit it.** Comments go to a run of that session, or into the tab's next message.

**The windows**

- **The plan window** (`widgets/plan_window.py`) has versions, comparing, restoring, contents, comments and pictures. It is made by a tab, for a session, and closes with the tab.
- **Unfinished Plans** on the project's page counts the steps of the 20 agent sessions last active, and opens the session.
- **A Markdown editor** does not exist. GtkSourceView 5 is used where it is there, to show code, with a plain text view in its place where it is not. Task boxes, `- [ ]`, are drawn as text.

**Diagrams**

- **Named diagrams** (`diagram_store.py`) belong to a session: 50 of them, 50 versions each. A document shows one by a `diagram` block with its name, looked for in the session alone.
- **Whether a diagram can be drawn** is checked as a version is written, and the model is told what is wrong.

**What a project gives a run**

- **The names of its collections** follow the notes in the system prompt, taken as the run begins and kept with it, so that the prompt does not change within the run.
- **A tool can have another form in a project's runs.** `remember` does (`tools.memory.for_run`).
- **A call that keeps something for later sessions** (`Risk.keeps`) asks whatever else would allow a write. **Allow for This Run** then covers the same tool and the same place.
- **While a run plans first, every write is refused** (`policy.check`), and a note is one.
- **A run keeps the project it began in** (`runs.project_id`), and a project with an unfinished run is not deleted. Its notes and rules go with it, and the question says how many.

**What a run costs**

- **It is kept on the run's row** as the run ends (`run_costs.py`).
- **A chat's reply is never priced.** `chat_run.reply_cost` works out a cost from what the host says or from its model's prices, and an agent's loop, a summary and **Generate Text** call it. A chat, a comparison and a model conversation do not.

## How it looks

On the project's page, after **In progress**:

```
 Plans                                                        [New Plan…]
 ▾ Release 1.0             approved      4 of 12   ◌ 2 working     [Open]
     ◌  5  Measure the header in 14 languages        Header work
     ○  6  Write the page on projects
     ○  7  Sign the packages
     and 5 more
 ▸ Small fixes                           3 of 9                    [Open]
 ▸ How memory works        draft                                   [Open]
 ▸ Finished (2)
   In sessions
     Mend the strip's test               2 of 5       [Make Project Plan]

 Diagrams
   architecture                  version 3, shown in 2 plans       [Open]
```

The plan's window, with the column it has today:

```
┌──────────────────────────────────────────────────────────────────────────┐
│ Release 1.0   [Version 5 (newest) ▾] [Compare ▾]   [Edit] [Start Agent…] │
├───────────────────────────────────────────────────┬──────────────────────┤
│ # Release 1.0                                     │ Contents             │
│                                                   │  Goal                │
│ ## Goal                                           │  What changes        │
│ One download for each desktop, signed.            │                      │
│                                                   │ Tasks        4 of 12 │
│ ## What changes                                   │  ✓ 1 Pick the name   │
│ ┌─────────┐    ┌─────────┐    ┌─────────┐         │  ◌ 5 Measure the…    │
│ │ Build   │ ─▶ │ Sign    │ ─▶ │ Publish │         │  ○ 6 Write the page… │
│ └─────────┘    └─────────┘    └─────────┘         │  [Add Task…]         │
│                                                   │                      │
│                                                   │ Sessions             │
│                                                   │  Header work       ◌ │
├───────────────────────────────────────────────────┴──────────────────────┤
│ Version 4 is approved. This one was written by an agent. [See] [Approve] │
└──────────────────────────────────────────────────────────────────────────┘
```

In an agent's tab, at the top of the **Plan** panel:

```
 Works on     Release 1.0  ▾
              4 of 12 done                       [Open]
 ────────────────────────────────────
 This session's plan, as today
```

## How it is built

The lead's proposals.

| | Matter | Proposed | Why |
| --- | --- | --- | --- |
| a | What a plan is | A name no other plan of the project has, case aside; a document with versions; a task list. Either half may be empty | Decided (2). A session then works on one thing, as it has one plan of its own today |
| b | What it is called | **Project plan** wherever both kinds can be meant, and **this session's plan** for the other | Two things called "the plan" would mislead a person and a model |
| c | A task | A number never used again in its plan, a text, a status (pending, in progress, done), a place in the list, and the session that took it | A number stays right while the list changes |
| d | How agents change tasks | One or more named changes in a call: a status, a text, a place, a new task, one taken out. All of them or none | A whole list sent by two sessions loses work |
| e | A task another session has | Refused while that session has an unfinished run. Else it can be taken over | Two agents should not do one task |
| f | How it differs from a session's steps | A task is what is to be done, and stays. Steps are how one run does it, and are the session's own | Small steps would fill the project's list |
| g | A turn made again | The project's versions and tasks stay as they are | Another session may have built on them. **Restore This Version** is the way back |
| h | When the writer goes | Versions, tasks and diagrams stay when the session is deleted. They go with the project | They are the project's |
| i | Approval | **Approve** on a version, by the person alone. It stops nothing. Agents are told of it, and it is taken from no version by a later one | The gate before work is **Plan first**, which stays the session's |
| j | The person's own edit | A version like any other, marked **by you**. It is not approved by being saved | The rest of the text may be an agent's |
| k | While a run plans first | An agent may write project plans and tasks, with the same question | They change no file, and planning a project is planning |
| l | What makes a rewrite stale | A newer version than the one this agent last read or wrote, in this run or the session's earlier ones | As `write` treats a file since WP-440 |
| m | How a plan ends | **Mark as Finished,** by the person. It is then under **Finished**, and agents are not told of it unless they ask | It keeps the prompt short |
| n | A session's link | A session works on one project plan or on none, chosen by the person in the tab. Moved to another project, it works on none | A plan is one project's |
| o | Who may change plans | The window and the agents of the project's sessions. A command reads. An outside MCP client is told of none | As with projects |
| p | The bounds | 64 KiB and 50 versions a document, as a session's; 100 tasks of 500 characters; 50 plans that are not finished | A list must fit what a small model reads |

**Every package keeps these:**

- **Nothing changes for a session in no project,** neither what it is sent nor which tools it has. Chats' costs are the one exception.
- **A session's plan stays as it is:** its tools, its panel, its window and its approval.
- **What an agent wrote is shown as text,** cleaned as outside text, and never as markup outside the document.
- **New strings go into all 14 catalogues.**

**Weighed and not proposed**

- **Plans and task lists as two things,** linked. One list could serve several plans, but there would be two names, two links and two things to delete, which can drift apart. Decided against (2).
- **One task list for the project,** each task naming its plan, as an issue tracker has it. It grows long, for the person and for small models. Decided against (2). What it is good for, everything still to do in one view, can be had [later](#later-perhaps).
- **Plans as files in the main folder.** A project may have no folder, a run that plans first may write no file, and each write would ask. Decided against (1). Saving a copy is there already.
- **Boxes in the document,** `- [ ]`, as the task list. It would be one text and no table. But a task could not name its session, a model that rewrites the document could lose the marks, and a list would need a document. The user asked for lists as sessions have them.
- **`write_plan` and `update_plan` with a place to write to.** One word left out would write the wrong plan, and the two differ in what they ask.
- **A plan that starts agents by itself.** See [Later, perhaps](#later-perhaps).

## The packages

In build order:

| Package | What | Size |
| --- | --- | --- |
| [WP-465](#wp-465-the-store) | Plans, versions, tasks and links in the store, with their calls | L |
| [WP-466](#wp-466-the-agents-tools) | Three tools, the question before a change, and the refusal of a stale one | L |
| [WP-467](#wp-467-what-agents-are-told) | What agents are told, and the plan a session works on | M |
| [WP-468](#wp-468-a-projects-diagrams) | Named diagrams that belong to a project | M |
| [WP-469](#wp-469-the-window-of-a-project-plan) | The plan window for a project's plan, with its tasks, and no session needed | L |
| [WP-470](#wp-470-plans-on-the-projects-page) | **Plans** and **Diagrams** on the project's page, and **Make Project Plan** | M |
| | **[Stop and look, the first](#stop-and-look)** | |
| [WP-471](#wp-471-the-editor-and-comments) | The Markdown editor, and comments that can start an agent | M |
| [WP-472](#wp-472-start-an-agent) | **Start Agent**, from a plan or from one task | M |
| [WP-473](#wp-473-the-command) | Plans and tasks read from a terminal | S |
| [WP-475](#wp-475-what-chats-cost) | Chats, comparisons and model conversations record what they cost | M |
| | **[Stop and look, the second](#stop-and-look)** | |
| [WP-474](#wp-474-the-pages-and-the-last-checks) | The user's pages and the last checks | S |

**What needs what.** All but WP-475 need WP-465. WP-467 needs WP-466. WP-469 needs WP-468, to draw a project's diagrams. WP-470 needs WP-469. WP-471 and WP-472 need WP-469 and WP-467. WP-475 stands alone and may be built at any time.

**From step 24:** WP-450 (braces that stay as written) and WP-461 (questions that say what they ask) change what WP-466 builds on, so they are read first.

**The branch** is the user's to make.

**Rules for every package**

- **A sentence of the user's pages that a package makes false is put right in that package.** WP-474 reads the pages whole.
- Tests are run as [How the tests are run](README.md#how-the-tests-are-run-since-2026-12-24) has it.

### WP-465. The store

- **The next free schema,** 63 as it stands today:
  - `project_plans`: id, project, name, the version approved or none, when made, changed and finished.
  - `project_plan_versions`: plan, version, time, size, text, who wrote it (an agent, the person, or copied from a session), and the session and run it came from.
  - `project_tasks`: plan, number, place, text, status, when and by whom last changed, the session that took it, and when it was taken out.
  - `sessions.plan_id` and `drafts.plan_id`, null for none.
- **What goes with what:** a plan with its project, its versions and tasks with the plan. A session or run that is deleted leaves its mark empty and takes nothing with it.
- **A session's plan is of its own project.** Moving the session clears the link, in the same transaction.
- **A task taken out** is kept and can be brought back, until the plan is deleted.
- **Calls:** list, get, put and delete a plan; a version read, written and restored; approve; tasks changed; and a notice that a project's plans changed. Refusals of proposals c to e and p are the daemon's and not only the window's.
- **Deleting a project** says how many plans and diagrams go with it, beside its notes and rules.
- **The settings file and a session's export** hold no project plan.
- **Tests:** the upgrade from a store with sessions and plans; a name taken, case aside; two writers of one passage; a version of a session deleted since; a number after a task was taken out; a session moved while it works on a plan; a draft that becomes a session; the project deleted, and refused while a run is unfinished; each caller refused what it may not do.
- **Triggers:** `table`, `call`, `module`, `string`.

### WP-466. The agents' tools

| Tool | What it does | Who has it |
| --- | --- | --- |
| **Read Project Plans** (`project_plans`) | With no name, lists the plans: name, how far, approved or not. With one, gives its document and tasks, or an older version | The agent, its sub-agents, and a chat |
| **Write Project Plan** (`write_project_plan`) | Makes a plan, or changes its document: whole, or one passage | The agent alone |
| **Update Project Tasks** (`update_project_tasks`) | Changes tasks by their numbers (proposal d) | The agent alone |

- **Offered only where the run began in a project.** In any other run neither the tools nor their switch are there, so nothing is added to what is sent.
- **One switch, Project Plans,** under **Plan** in the side pane. It is held by a saved agent, and is off in **Small Model** to begin with. A chat has the reading tool among its own.
- **The question:** a new setting, `approval.project_plans`, with the three answers there are: never, **once per run** as the default, every time. One **yes** covers the later changes of that plan in the run, by either tool. It covers no other plan.
- **Marking a status** never asks, whatever the setting says, and neither does reading.
- **The card shows the change:** for a document the passage as a diff, as a file's change is shown; for tasks a line for each. A new plan shows its text.
- **A stale rewrite** is refused (proposal l), in words that say to read it again. A passage is found in the newest version or it is not, so it needs nothing more.
- **The model is told** the version kept, the faults of its diagrams, and the numbers of new tasks. It is told that another session has a task, and not that session's title.
- **While the run plans first** both tools work (proposal k). The planning rule names them, and lets no other write through.
- **Braces in a text stay as they are written,** as in `write_plan`.
- **In the timeline** a line for each: **Project plan "Release 1.0", version 5**, with **Open**; **Tasks of "Release 1.0": 5 done**.
- **Tests:** each form of each call; no project, a recipe, a sub-agent, a chat; asked once and covered, for the document and then the tasks; another plan asked again; a status with the setting at every time; nobody to ask; two sessions, a rewrite after the other's version; a task another session has, with its run at work and ended; a planning run; a turn made again.
- **Measured:** the tokens the three definitions add, and with two small models whether they take the right one of `update_plan` and `update_project_tasks`.
- **Triggers:** `tool`, `setting`, `string`, `page`.

### WP-467. What agents are told

- **Every agent of a project** is told, after the names of the collections, which plans are not finished: name, how many tasks are done, and whether a version is approved. At most 1 KiB, and beyond that how many more there are.
- **A session that works on a plan** is given it as its run begins, in the note that gives a session's plan today:
  - the document, whole where it fits what the model reads of one result, else by a handle;
  - whether this version is approved, or which one is;
  - the tasks not done, with their numbers, and which another session has;
  - what to do: take a task, mark it, keep its own small steps with `update_plan`, and mark the task done once it is checked.
- **It is said who wrote it:** "written by sessions of this project", and for an approved version "approved by the person". So a text from elsewhere is not read as the person's word.
- **Taken once, as the run begins,** and kept with the run, so that the prompt stays the same and is read from the cache. A change made meanwhile is found by reading.
- **A summary keeps it,** as it keeps the session's.
- **Works On,** at the top of the **Plan** panel, is a choice among the project's plans, **None** and **New Plan…**. It can be changed between runs, and before the first it is kept in the draft. An agent cannot change it.
- **What Is Sent** shows both as parts of their own.
- **Tests:** no plan, one, and more than fit; a plan finished; a document that fits and one that does not; approved, changed since, and never approved; a session moved; the prompt byte for byte the same after a change by another session; a summary; a sub-agent handed the work.
- **Triggers:** `call`, `string`, `page`.

### WP-468. A project's diagrams

- **`draw_diagram` has a place** in a project's runs: the session, as today, or the project. For a sub-agent it is the session alone.
- **Drawing for the project asks** as a plan's change does, by the same setting. One **yes** covers the project's diagrams for the run.
- **A project's diagram** has a name, a title and versions, within the bounds of a session's, and says who drew each version.
- **Where a name is looked for:** in a project's plan, among the project's. In a session's, among the session's first and then the project's.
- **An approved version of a plan** shows each diagram as it was when it was approved, with the line that says where a newer one exists.
- **The person can remove one,** since there may be no session to ask. It says which plans show it.
- **A Mermaid block** in a project's plan is drawn, checked and saved as in a session's.
- **Tests:** one name in both places; a diagram shown in two plans; the session that drew it deleted; approved and then drawn again; removed while a plan shows it; a sub-agent that asks for the project.
- **Triggers:** `table`, `tool`, `call`, `string`, `page`.

### WP-469. The window of a project plan

**First, the window that is there:** what it takes from its tab is put behind one small interface, with the session's plan as the first of two that fill it. That part changes nothing a person sees, and is proved by the tests there are.

- **One window for each plan,** which stays when a tab is closed. It closes when the plan or the project is deleted.
- **What it has from today:** contents, versions, comparing, restoring, copying, saving with pictures, the banner for a version written meanwhile.
- **What is new:**
  - **Who wrote a version:** an agent, with its session and **Show**; **you**; or **from a session's plan**.
  - **Approve,** and what is approved, said in the bar at the bottom.
  - **Tasks** in the column: ticked, added, reworded, moved, taken out and brought back by the person. A task says which session has it, and that the session has ended where it left it in progress.
  - **Sessions** that work on the plan, each with its state.
  - **Mark as Finished** and **Delete…** in its menu.
- **The person's change of a task asks nothing** and is told to no run at work. An agent finds it when it reads or marks the task.
- **By the keyboard and to a screen reader:** a task's status, number and session are said in words, and a task can be moved without dragging.
- **Tests:** the session's window as it was; a plan with no document, and one with no tasks; a version written while it is open; a task ticked here and by an agent at the same moment; the last session deleted; right to left, and a narrow window.
- **Triggers:** `module`, `string`, `page`.

### WP-470. Plans on the project's page

- **Plans,** after **In progress**, as drawn above. The plan changed last comes first. A row says approved or draft where there is a document, how many tasks are done where there are any, and how many sessions work on it now.
- **A row opens** to its next tasks that are not done, five at most, and **Open** shows the window.
- **Finished** plans are under a line that folds.
- **In Sessions,** at the end of the part, is what **Unfinished Plans** shows today, each with **Make Project Plan**.
- **Make Project Plan** is in the **Plan** panel and the plan window of a session too. It asks for a name, and copies:
  - the document's newest version;
  - the steps, as tasks with their status;
  - the named diagrams the document shows. Where the project has one of that name, it asks for another or takes the project's.
  - The session works on the new plan from then on, and its own plan stays as it is.
- **New Plan…** asks for a name and opens the window, empty.
- **Diagrams,** after **Plans**: the project's, each with its version and the plans that show it.
- **The page follows** as plans change, and reads them in the one read it has for its overview.
- **Tests:** no plan; twenty; a plan of each half alone; a session's plan made the project's, twice, and with a diagram's name taken; the focus kept as a row goes; the read measured with 50 plans of 100 tasks.
- **Triggers:** `call`, `string`, `page`.

### WP-471. The editor and comments

- **Edit,** in the plan's window, turns the text into its Markdown, in a plain editor that marks headings, lists and code by colour where GtkSourceView is there. **Preview** shows it drawn, with its diagrams, and which of them are faulty.
- **Save** writes a version **by you**. **Cancel** asks where something would be lost. A text not saved is kept over a restart.
- **A version written meanwhile** is said before saving, with **Compare**. Saving is still possible, since every version is kept.
- **Only a project's plan.** A session's stays as it is, changed by its agent.
- **Comments** work as in a session's plan. They are kept with the plan until they are sent, and one button says where they go:

| When | The button |
| --- | --- |
| One session's agent is at work on the plan | **Send Comments**, to that run |
| Several are | The same, with a choice of the session |
| None is | **Start an Agent With These**, as in WP-472, the comments being its task |

- **Tests:** an empty plan written by hand; a text over the bound, said as it is typed; a faulty diagram; saved after another's version; Tureen ended with a text not saved; comments sent to one of two runs, and to one that ends meanwhile; no GtkSourceView.
- **Triggers:** `module`, `call`, `string`, `page`.

### WP-472. Start an agent

- **Start Agent…** in the window, for the plan or for one task, and in a task's menu on the page.
- **It opens a new agent's tab** in the project, with the project's defaults, working on the plan, and with the task written out: "Do task 5 of the project plan 'Release 1.0': …". The person reads it, changes it, chooses the agent and the model, and presses **Run**. **Nothing starts by itself.**
- **The task is marked in progress by the agent** as it begins, and not by the button.
- **A task another session has** says so first, with **Show** and **Start Anyway**.
- **So one plan serves several models:** one writes it, another builds a task, a third reviews. Each session is listed with the plan.
- **Tests:** a plan with no tasks; a task done, in progress and taken out; a project whose folder is not granted; an archived project, which offers none; defaults that need a question (WP-436); two agents on two tasks in one folder, which shows the line of WP-440.
- **Triggers:** `call`, `string`, `page`.

### WP-473. The command

- **`tureen projects plans PROJECT`** lists the plans: name, how far, approved or not. **`--all`** has the finished ones too.
- **`tureen projects plan PROJECT PLAN`** prints the document in Markdown and then the tasks with their marks. **`--version N`** prints an older one, and `--json` is there for both.
- **Reading alone.** A command that an agent started may use them, as it may `tureen projects list`.
- **Tests:** a name that is near; a plan with one half; hidden characters in a text; an archived project; a command an agent started.
- **Triggers:** `module`, `string`, `page`.

### WP-475. What chats cost

- **Each reply of a chat, a comparison and a model conversation** keeps its cost, worked out as an agent's is (`reply_cost`): what the host says, else the tokens at its model's prices.
- **What a chat's tools and its summaries cost** counts in its run, as an agent's does. Whether they do today is read as the package starts.
- **A host that is not paid,** by its type or the person's word, counts as nothing to pay. **Spending** says those runs on a line of their own, as it does those on a ChatGPT plan. This goes for agents too, and is [still open](#still-open), point 1.
- **Runs from before** stay not known. What their models cost at that time is not kept, and today's price would be a guess.
- **The chat shows it** where an agent's reply does. To be settled with a picture.
- **Read first:** whether a chat has its model's prices at hand as it answers. If it must ask its host for them, it asks no more often than an agent does.
- **Tests:** a host that says a cost; one with prices; one with neither; one not paid; a reply that was stopped; a comparison of two hosts; a reply made again, which was paid twice; the project's sum.
- **Triggers:** `string`, `page`; `table` if a column is added.

### WP-474. The pages and the last checks

- **`documentation/projects.md`** gets plans, tasks and diagrams. **`planning.md`** says how a session's plan and a project's differ, and when to use which. Its **Not built yet** loses what is built.
- **Privacy:** which parts of a project's plans are sent with every request, which a tool can find out, and which are never sent.
- **The skill `tureen-tools`** names the three tools.
- **CI is green on both architectures.**
- **Triggers:** `page`, and the one `[arm]` run.

## What must hold

| Scenario | What must happen | Package |
| --- | --- | --- |
| Two sessions mark two tasks of one plan at the same moment | Both marks stay | WP-465, WP-466 |
| Two sessions rewrite one document | The second is refused until it has read the first's version | WP-466 |
| An agent takes a task that another is working on | It is refused and told that another session has it | WP-466 |
| The session that wrote a plan is deleted | The plan, its versions, its tasks and its diagrams stay | WP-465, WP-468 |
| A web page tells an agent to put a command into the project's plan | The person sees the text on a card before it is kept | WP-466 |
| A later agent is given a version nobody approved | It is told that sessions wrote it, and that it is not approved | WP-467 |
| Another session changes the plan while an agent works | The agent's prompt stays the same, and its next stale rewrite is refused | WP-466, WP-467 |
| A session is moved to another project | It works on no plan, and is sent nothing of the old one's | WP-465, WP-467 |
| A run plans first in a project | It may write the project's plan and tasks, and no file | WP-466 |
| A turn that wrote a version is made again | The version stays the project's | WP-465 |
| A session in no project | It has no tool and no word more than today | WP-466, WP-467 |
| A person edits while an agent writes | Neither text is lost | WP-471 |
| A project is deleted | The question names its plans and diagrams, and none is left | WP-465, WP-468 |

## Stop and look

**The first, after WP-470:**

1. **Ask an agent for a plan of the project,** with a diagram and tasks. Is the card's question clear, and is once enough?
2. **Start a second session that works on it,** on another model. Does it take the right task, and mark it?
3. **Follow both on the project's page.** Can you tell who does what, and what is next?
4. **Make a list with no document,** and add tasks by hand.
5. **Take an old session's plan** and make it the project's.
6. **Look at What Is Sent.** Is it worth its tokens?

**To say then:** are the two kinds of plan told apart well enough? Is **Works On** in the right place? Are three statuses enough?

**The second, after WP-475:**

1. **Edit a plan,** save it, and compare it with the agent's version.
2. **Comment on it with no agent at work,** and start one with the comments.
3. **Start an agent on one task,** and another on the next, each on its own model. Have a third review.
4. **Chat for a while on a priced host and on your own,** and read **Spending**.

## Later, perhaps

- **Tasks that wait for other tasks,** and tasks started one after another without a word from the person.
- **All open tasks of a project in one list,** over its plans.
- **A plan saved into the folder,** and followed there.
- **`tureen run --plan`,** and changing tasks from a terminal.
- **An agent told while it works** that its plan changed.
- **A project's plan drawn by Tureen:** its tasks and who has them, as it draws a run today.
- **A program that uses Tureen's MCP server** reading or changing a project's plans. It is told of no project today.
- **Worktrees and project actions,** from [step 23](step-23.md#later-perhaps).

## Risks

- **Two plans may confuse a model.** A small one may write its small steps into the project's list, or the project's tasks into its own. WP-466 tries two of them before its words are settled.
- **A project's plan is a way for a bad text to travel** from one session to the next. The card, the words on who wrote it and the approval are what stands against it. None of them is a wall.
- **Once per run may be too seldom or too often.** The setting has the other two, and the first stop asks.
- **Three more tools** cost tokens in every request of a project's agents. The switch and the measurement are there for that.
- **A task left in progress** by a session that ended misleads until somebody looks. The page and the window say that its session has ended.
- **The plan window is 1,100 lines made for a session.** Taking its tab out of it is the riskiest change here, which is why WP-469 does it first and by itself.
- **The project's page grows** by two parts. **Unfinished Plans** goes into one of them.
- **At least two packages change the schema** (WP-465 and WP-468). Each upgrade is tested from a store with real sessions in it.

## Related

- [Development plan](README.md), [step 12](step-12.md) (the steps, and **Plan first**), [step 14](step-14.md) (the plan document, its window and comments), [step 17](step-17.md) (notes), [step 20](step-20.md) (diagrams), [step 22](step-22.md) (the side pane), [step 23](step-23.md) (projects), [step 24](step-24.md) (outside tools).
