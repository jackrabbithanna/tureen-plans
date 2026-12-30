# Step 25: plans and task lists for a project

Begun as a plan on 2026-12-30. This page cuts step 25 of the [development plan](README.md) into packages, WP-465 to WP-475. **Nothing is built:** the build waits for the user's word, and comes after [step 24](step-24.md), which also changes the approval card. The next number is WP-476. A review of the plan was worked in on the same day: [what it changed](#the-review-of-this-plan).

It follows from [step 23](step-23.md), which gave Tureen projects. A session has a plan today; a project has none.

| Part | What it holds |
| --- | --- |
| [What the user asked for](#what-the-user-asked-for) | The step, in a few lines |
| [Decided on 2026-12-30](#decided-on-2026-12-30) | What the user decided |
| [The review of this plan](#the-review-of-this-plan) | What a reader found, and where it went |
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
| 12 | **A run on a host that is not paid counts as nothing to pay,** on a line of its own in **Spending**. | "For 1, yes." |
| 13 | **No more packages for now.** | "No extra packages in this step at this point." |
| 14 | **The review's points go into these packages.** | "I have some feedback to integrate into that" |

## The review of this plan

A review of this page, brought by the user on 2026-12-30. Each point was read against the source at `e71bfdb`, and all of them hold. The review's own trial with two runs was not run again; the source says the same.

| # | What it found | What the source says | Where it went |
| --- | --- | --- | --- |
| 1 | Two agents can be started on one task before either has marked it | A run is stored in one transaction (`RunStore.start_run`), and the task can be taken in it | [WP-465](#wp-465-the-store), WP-466, WP-472 |
| 2 | A session that moves takes the old project's plan along | Every later request sends the plan notes of the earlier runs again, and a summary keeps them | [WP-467](#wp-467-what-agents-are-told) |
| 3 | It is not said what stays approved when the tasks or a diagram change | Both version stores can hold versions back from removal (`keep`) | WP-465, WP-468, WP-469 |
| 4 | With one yes for a run, a later bad text gets in unseen | True, and a yes covers one tool, so a yes for two tools needs a rule of its own | [WP-466](#wp-466-the-agents-tools) |
| 5 | The task list alone can be more than a model holds | Measured again: 100 tasks of 500 characters are about 13,000 tokens in plain letters, 38,000 in three-byte characters and 50,000 in four-byte ones | WP-467 |
| 6 | Two agents can overwrite one task's words, or finish a task that was reworded | Nothing is built yet | WP-465, WP-466 |
| 7 | `draw_diagram` counts as reading and never asks | So it is declared, for the whole tool and not for one call | [WP-468](#wp-468-a-projects-diagrams) |
| 8 | An agent's command could read the plans of every project | Tureen knows that a program it started is calling, and not for which run | [WP-473](#wp-473-the-command) |
| 9 | A plan can be deleted under an agent at work | A project with an unfinished run is refused today; a plan can be too | WP-465, WP-469 |
| 10 | **Make Project Plan** can stop halfway | Nothing is built yet | WP-465, [WP-470](#wp-470-plans-on-the-projects-page) |
| 11 | The page and the window should say more of who works, and what is approved | The states of sessions are there (WP-435) | WP-469, WP-470 |
| 12 | A host's payment mark, changed later, should not change past spending | Since WP-445 each run keeps whether its hosts were paid as it was sent | [WP-475](#wp-475-what-chats-cost) |

**Where this page goes another way than the review.** The aim is the same each time:

- **Nothing releases a hold.** The review has a task's reservation released when a run fails. Here it counts only while its run is unfinished, so a run that ends in any way, or a daemon that is killed, can leave no task locked.
- **Tureen marks a task in progress** as its run begins to work, and not the agent, which might forget it.
- **A project's diagrams get a tool of their own.** One tool cannot be a read for the session and a write for the project.
- **A model is not asked for a task's revision.** Tureen knows which wording it was last shown. A small model would get the number wrong.

## What the source has today

Read on `step-23` at `389d90e`, just before WP-443 was committed; what the review touches was read again at `e71bfdb`. To be read once more when a package starts, since step 24 comes in between.

**A session's plan**

- **Two halves under one switch,** **Plan tool:** the document (`write_plan`, `agent/plan_document.py`) and the steps (`update_plan`, `agent/plan.py`). Either may be there without the other. `draw_diagram` is under the same switch.
- **The document** is in `plan_documents`: at most 64 KiB, the newest 50 versions kept, a number never used again. It is changed whole, or by one passage found exactly once in the newest version.
- **It goes with its session, and with the run that wrote it.** Both columns delete the version with them. A version whose turn was made again counts no more.
- **The steps are no table.** Each call of `update_plan` sends the whole list, at most 50 steps of 500 characters, and the newest event in the run's log is the plan. Two sessions sending whole lists would each undo what the other did.
- **Neither tool asks or counts** (`Tool.unasked`), since they change only the run's own record.
- **A later run is given both** in one note as it begins (`events.PLAN_GIVEN`, `loop._give_plan`), the document whole or by a handle. A summary keeps them. **Every later request sends the earlier runs' notes again,** word for word (`chat_run.py`), whatever project the session is in by then.
- **The person does not edit it.** Comments go to a run of that session, or into the tab's next message.

**The windows**

- **The plan window** (`widgets/plan_window.py`) has versions, comparing, restoring, contents, comments and pictures. It is made by a tab, for a session, and closes with the tab.
- **Unfinished Plans** on the project's page counts the steps of the 20 agent sessions last active, and opens the session.
- **A Markdown editor** does not exist. GtkSourceView 5 is used where it is there, to show code, with a plain text view in its place where it is not. Task boxes, `- [ ]`, are drawn as text.

**Diagrams**

- **Named diagrams** (`diagram_store.py`) belong to a session: 50 of them, 50 versions each. A document shows one by a `diagram` block with its name, looked for in the session alone.
- **Versions can be held back** from the removal of the oldest (`keep`), here and for the document.
- **`draw_diagram` is declared as reading,** never asked about and never counted, for every call alike.
- **Whether a diagram can be drawn** is checked as a version is written, and the model is told what is wrong.

**What a project gives a run**

- **The names of its collections** follow the notes in the system prompt, taken as the run begins and kept with it, so that the prompt does not change within the run.
- **A tool can have another form in a project's runs.** `remember` does (`tools.memory.for_run`).
- **A call that keeps something for later sessions** (`Risk.keeps`) asks whatever else would allow a write. It reads no setting. **Allow for This Run** then covers the same tool and the same place.
- **While a run plans first, every write is refused** (`policy.check`), and a note is one.
- **A run keeps the project it began in** (`runs.project_id`), and a project with an unfinished run is not deleted. Its notes and rules go with it, and the question says how many.
- **A run is stored in one transaction** with its session, and a session has one unfinished run at most. As the daemon starts, it closes a run that was queued or at work as failed. One that waits for an answer stays.
- **What a model reads of one result** is an eighth of its context: 512 tokens at 4,096, 4,096 at 32,768, and 32,768 at most.
- **A program Tureen started may only read,** by the daemon's socket (`engine/peer.py`). For which run it was started is not known there.

**What a run costs**

- **It is kept on the run's row** as the run ends (`run_costs.py`).
- **A chat's reply is never priced.** `chat_run.reply_cost` works out a cost from what the host says or from its model's prices, and an agent's loop, a summary and **Generate Text** call it. A chat, a comparison and a model conversation do not.
- **Each run keeps what its hosts were,** paid or not among it, for every model it was sent for (`sentFor`, WP-445). Runs from before have nothing of it.

## How it looks

On the project's page, after **In progress**:

```
 Plans                                                        [New Plan…]
 ▾ Release 1.0      Approved v4                                    [Open]
   ███████░░░░░░░░░░░░░   4 of 12            2 agents working
     ◌  5  Measure the header…     Working            Header work
     ◌  6  Write the page…         Waiting for you    Pages
     ○  7  Sign the packages                          [Start Agent]
     ○  8  Check the installation                     [Start Agent]
     ○  9  Write what is new                          [Start Agent]
     and 3 more
 ▸ Small fixes                           3 of 9                    [Open]
 ▸ How memory works        Draft                                   [Open]
 ▸ Finished (2)
 ▸ In sessions (4)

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
│ │ Build   │ ─▶ │ Sign    │ ─▶ │ Publish │         │      Working         │
│ └─────────┘    └─────────┘    └─────────┘         │  ○ 7 Sign the…       │
│                                                   │  [Add Task…]         │
│                                                   │                      │
│                                                   │ Sessions             │
│                                                   │  Header work       ◌ │
├───────────────────────────────────────────────────┴──────────────────────┤
│ Version 5, by an agent, is not approved.     [Approve Document Version]  │
│ Version 4 is approved. Since then: 2 tasks added, 1 reworded.      [See] │
└──────────────────────────────────────────────────────────────────────────┘
```

A plan with no document gives its tasks the whole window:

```
┌──────────────────────────────────────────────────────────────────────────┐
│ Small fixes                          [Write a Document] [Start Agent…]   │
├──────────────────────────────────────────────────────────────────────────┤
│ 3 of 9 done                                                              │
│  ✓ 1  Mend the strip's test                                              │
│  ◌ 2  Say why a host is refused        Interrupted    Hosts       [Show] │
│  ○ 3  Shorten the empty page                              [Start Agent]  │
│  [Add Task…]                                                             │
└──────────────────────────────────────────────────────────────────────────┘
```

In an agent's tab, at the top of the **Plan** panel:

```
 Works on     Release 1.0  ▾
              Task 5, 4 of 12 done               [Open]
 ────────────────────────────────────
 This session's plan, as today
```

## How it is built

The lead's proposals.

| | Matter | Proposed | Why |
| --- | --- | --- | --- |
| a | What a plan is | A name no other plan of the project has, case aside; a document with versions; a task list. Either half may be empty | Decided (2). A session then works on one thing, as it has one plan of its own today |
| b | What it is called | **Project plan** wherever both kinds can be meant, and **this session's plan** for the other | Two things called "the plan" would mislead a person and a model |
| c | A task | A number never used again in its plan, a text with a revision, a status (pending, in progress, done), a place in the list, the session that took it last and the run that holds it | A number stays right while the list changes |
| d | How agents change tasks | One or more named changes in a call: a status, a text, a place, a new task, one taken out. All of them or none | A whole list sent by two sessions loses work |
| e | A task another run holds | Refused while that run is unfinished. Else it can be taken over. A task is held from the moment **Run** is pressed ([the hold](#wp-465-the-store)) | Two agents should not do one task, and a mark made by the agent comes too late |
| f | How it differs from a session's steps | A task is what is to be done, and stays. Steps are how one run does it, and are the session's own | Small steps would fill the project's list |
| g | A turn made again | The project's versions and tasks stay as they are | Another session may have built on them. **Restore This Version** is the way back |
| h | When the writer goes | Versions, tasks and diagrams stay when the session is deleted. They go with the project | They are the project's |
| i | Approval | **Approve Document Version,** by the person alone. It is of one version of the document, with its diagrams as they were. It stops nothing, agents are told of it, and no later version takes it away ([three approvals](#three-approvals)) | The gate before work is **Plan first**, which stays the session's |
| j | The person's own edit | A version like any other, marked **by you**. It is not approved by being saved | The rest of the text may be an agent's |
| k | While a run plans first | An agent may write project plans and tasks, with the same question | They change no file, and planning a project is planning |
| l | What makes a change stale | For a document or a diagram, a newer version than the one this agent last read or wrote, in this run or the session's earlier ones. For a task, other words than it was last shown | As `write` treats a file since WP-440 |
| m | How a plan ends | **Mark as Finished,** by the person. It is then under **Finished**, and agents are not told of it unless they ask | It keeps the prompt short |
| n | A session's link | A session works on one project plan or on none, chosen by the person in the tab. Moved to another project, it works on none, and is sent nothing more of the old one | A plan is one project's |
| o | Who may read and change plans | The window and the agents of the project's sessions do both. A command the person typed reads all, and one an agent started those of its own project. An outside MCP client is told of none | As with projects, but a plan says more than a name does |
| p | The bounds | 64 KiB and 50 versions a document, as a session's; 100 tasks of 500 characters; 50 plans that are not finished | The person must be able to read it. What a model is given of it has [a bound of its own](#wp-467-what-agents-are-told) |
| q | A plan's identity | An id that is never used again. A yes, a hold, a note and a call go by it, and never by the name | A deleted plan's name may be used again |

### Three approvals

Three things in this step can be called an approval. They stay apart, in the source and in their words, and none stands in for another:

| Approval | What the person says | Where |
| --- | --- | --- |
| **Approve Document Version** | This version of the project plan's document is right | The plan's window |
| **Allow** on a card | This agent may change what the project shares | The card in the agent's tab, WP-466 |
| **Approve** after **Plan first** | This session's agent may begin its work | The session's own plan, as today |

**What stays approved,** where version 5 was approved with twelve tasks and two diagrams:

| What changes then | What is approved |
| --- | --- |
| A new version of the document | Version 5 still. The new one is not approved, and both are said |
| A diagram is drawn again | Version 5 shows it as it was approved, and says that there is a newer one |
| A diagram is removed | The same: the approved one is still there to show |
| A task is marked | Nothing changes. Marks are not part of the approval |
| A task is added, taken out or reworded | It is allowed, and the window and the page say so: "Since then: 2 tasks added, 1 reworded" |
| Fifty more versions are written | Version 5 and its diagrams are kept, whatever their age |
| Another version is approved | That one alone. A plan has one approved version, and the person can take it back |

### In every package

- **Nothing changes for a session in no project,** neither what it is sent nor which tools it has. Chats' costs are the one exception.
- **A session's plan stays as it is:** its tools, its panel, its window and its approval.
- **What is held, bound or refused is the daemon's to say,** in the transaction of the change. The window only shows it.
- **What an agent wrote is shown as text,** cleaned as outside text, and never as markup outside the document.
- **New strings go into all 14 catalogues.**

### Weighed and not proposed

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
| [WP-465](#wp-465-the-store) | Plans, versions, tasks, holds, approvals and links in the store, with their calls | L, in two halves |
| [WP-466](#wp-466-the-agents-tools) | Three tools, the question before a change and what one yes covers, and the refusal of a stale change | L |
| [WP-467](#wp-467-what-agents-are-told) | What agents are told, within one bound; the plan a session works on; and what is left behind by a move | L |
| [WP-468](#wp-468-a-projects-diagrams) | Named diagrams that belong to a project, and a fourth tool that draws them | M |
| [WP-469](#wp-469-the-window-of-a-project-plan) | The plan window for a project's plan, with its tasks, and no session needed | L |
| [WP-470](#wp-470-plans-on-the-projects-page) | **Plans** and **Diagrams** on the project's page, and **Make Project Plan** | M |
| | **[Stop and look, the first](#stop-and-look)** | |
| [WP-471](#wp-471-the-editor-and-comments) | The Markdown editor, and comments that can start an agent | M |
| [WP-472](#wp-472-start-an-agent) | **Start Agent**, from a plan or from one task, and **Start a Review Agent** | M |
| [WP-473](#wp-473-the-command) | Plans and tasks read from a terminal, and by an agent's command only its own project's | M |
| [WP-475](#wp-475-what-chats-cost) | Chats, comparisons and model conversations record what they cost | M |
| | **[Stop and look, the second](#stop-and-look)** | |
| [WP-474](#wp-474-the-pages-and-the-last-checks) | The user's pages and the last checks | S |

**What needs what.** All but WP-475 need WP-465. WP-467 needs WP-466. WP-469 needs WP-468, to draw a project's diagrams. WP-470 needs WP-469. WP-471 and WP-472 need WP-469 and WP-467, and WP-472 puts **Start Agent** on the page of WP-470. WP-475 needs nothing here. It needs [WP-445 and WP-447](step-23.md#the-packages) of step 23, and may be built at any time after them.

**From step 24:** WP-450 (braces that stay as written) and WP-461 (questions that say what they ask) change what WP-466 builds on, so they are read first.

**The branch** is the user's to make.

**Rules for every package**

- **A sentence of the user's pages that a package makes false is put right in that package.** WP-474 reads the pages whole.
- Tests are run as [How the tests are run](README.md#how-the-tests-are-run-since-2026-12-24) has it.

### WP-465. The store

**It is built in two halves,** as WP-445 of step 23 was: first plans, versions, approvals and links (465a), then tasks, holds and the copy from a session (465b).

- **The next free schema,** 64 once [WP-447](step-23.md#wp-447-a-cost-that-is-not-known-is-never-zero) of step 23 has taken 63:
  - `project_plans`: id, project, name, when made, changed and finished, and the approval or none: the version, when, the version of each diagram it shows, and the revision of each task there was.
  - `project_plan_versions`: plan, version, time, size, text, who wrote it (an agent, the person, or copied from a session), the session and run it came from, and whether the person saw it on a card first.
  - `project_tasks`: plan, number, place, text, revision, status, when and by whom last changed, the session that took it last, the run that holds it, and when it was taken out.
  - `plan_id` for sessions and drafts, null for none; for a draft also the task it was opened for, with its revision, and whether for a review. A run keeps the plan and the task it began with, as it keeps its project.
- **What goes with what:** a plan with its project, its versions and tasks with the plan. A session or run that is deleted leaves its mark empty and takes nothing with it.
- **A session's plan is of its own project.** Moving the session clears the link, in the same transaction. **So it is with a draft, a closed one too,** which is the fault WP-446 mends for instructions.
- **An approval** goes by the rules under [three approvals](#three-approvals). The approved version is never removed as the oldest.
- **A task's revision** goes up when it is reworded, taken out or brought back, and not when it is marked, moved or held. Every change names the revision it was made from, and is refused where there is a newer one, with the words as they are now. A new place is given as "after task 5", so that two moves can both stand.
- **A task taken out** is kept and can be brought back, until the plan is deleted.
- **Copying a session's plan** is one call and one transaction: the document, the tasks, the diagrams, their new names in the document's text, and the session's link. Where any part cannot be done, none is, and the session is as it was.
- **Calls:** list, get, put and delete a plan; a version read, written and restored; approve, and take the approval back; tasks changed; the copy; and a notice that a project's plans changed. Refusals of proposals c to e, l and p are the daemon's and not only the window's.
- **Deleting a project** says how many plans and diagrams go with it, beside its notes and rules.
- **The settings file and a session's export** hold no project plan.

**The hold on a task**

| What happens | The task |
| --- | --- |
| **Start Agent** opens a tab | Nothing is held yet |
| The person presses **Run** | It is held by that run, in the transaction that stores the run. If another run holds it, or it is done, taken out or reworded since, no run is made. The tab says why, and the message stays in the editor |
| The run waits in the queue | Held |
| The run begins to work | Held, and Tureen marks it in progress |
| The run waits for the person | Held |
| The run ends, in whatever way | Free, since a hold counts only while its run is unfinished. What was not marked done stays as it was |
| The daemon ends and starts again | A run that was queued or at work is closed as failed, and its tasks are free. One that waits for an answer keeps its own |
| The session sends its next message, still working on the plan | It takes back the tasks it had in progress, where nobody else has taken them |

- **An agent that takes a task by its tool** gets the hold in that change, by the same check. A run can hold several.
- **The person can change any task,** a held one too. The window says who is at work on it, and the agent finds the new words as it marks the task.

**Deleting a plan while it is used**

| When | What happens |
| --- | --- |
| A run that is queued, at work or waiting works on it, or holds one of its tasks | Refused, as a project is. The window names the sessions and offers **Show** and **Mark as Finished** |
| A run waits for the answer to a change of it | The same, whichever plan its session works on |
| Its editor has text that is not saved | The question says so |
| A session that works on it moves to another project | The link goes. The run under way keeps the plan to its end |
| It is marked finished while an agent works | Allowed. That run may still mark the tasks it holds. No agent takes another task or writes a version until the person chooses **Reopen** |
| It is deleted, and its name is used again | The new plan has another id. No hold, yes, note or waiting change of the old one reaches it |

- **Tests:** the upgrade from a store with sessions and plans; a name taken, case aside; two writers of one passage; a version of a session deleted since; a number after a task was taken out; a session moved while it works on a plan; a draft that becomes a session; the tests of WP-446 again, with a closed draft that works on a plan; fifty versions and more after an approved one; two runs sent for one task at the same moment; a hold through each row of its table, a killed daemon among them; each kind of task change from an old revision; each row of the deletion's table; a copy that fails at each of its parts; the project deleted, and refused while a run is unfinished; each caller refused what it may not do.
- **Triggers:** `table`, `call`, `module`, `string`.

### WP-466. The agents' tools

| Tool | What it does | Who has it |
| --- | --- | --- |
| **Read Project Plans** (`project_plans`) | With no name, lists the plans: name, how far, approved or not. With one, gives its document and a page of its tasks, an older version, or one task by its number, whole | The agent, its sub-agents, and a chat |
| **Write Project Plan** (`write_project_plan`) | Makes a plan, or changes its document: whole, or one passage | The agent alone |
| **Update Project Tasks** (`update_project_tasks`) | Changes tasks by their numbers (proposal d) | The agent alone |

A fourth, for a project's diagrams, comes with [WP-468](#wp-468-a-projects-diagrams).

- **Offered only where the run began in a project.** In any other run neither the tools nor their switch are there, so nothing is added to what is sent.
- **One switch, Project Plans,** under **Plan** in the side pane. It is held by a saved agent, and is off in **Small Model** to begin with. A chat has the reading tool among its own. What else is off with it is said [below](#wp-467-what-agents-are-told).
- **The question:** a new setting, `approval.project_plans`, with the three answers there are: never, **once per run** as the default, every time.
- **Marking a status** never asks, whatever the setting says, and neither does reading.
- **The card shows the change:** for a document the passage as a diff, as a file's change is shown; for tasks a line for each. A new plan shows its text.

**What one yes covers**

- **The later changes of that plan in that run,** its document and its tasks, by either tool. It covers no other plan, and none of the project's diagrams (WP-468).
- **The card says so before the person answers:** "Until this run ends, this agent may change the document and the tasks of 'Release 1.0' without asking again. Each version it writes is kept, and is not approved."
- **It is bound to the plan's id and the project's,** and not to the name. A plan made by the call that asks gets its id as the call runs, and the yes is for that one.
- **A later change is not seen first.** An agent that reads a bad page after the yes can write its words into the plan. That is the price of asking once. What stands against it: every version says which session wrote it and whether the person saw it on a card, the page and the window say that it is not approved, and the next agent is told the same. Whoever wants to see each change has **every time**.
- **It needs a rule of its own in the policy.** Today a yes covers the tool it was given for, and a call that keeps something for later reads no setting. This one reads its setting, and covers by plan.

**Stale changes**

- **A rewrite of the document** is refused (proposal l), in words that say to read it again. A passage is found in the newest version or it is not, so it needs nothing more.
- **A task that reads otherwise than the agent was last shown it** is not reworded, moved, taken out, taken up or marked done. The answer gives the new words, and the agent can then do what is missing and mark it. So no task is finished by work done for its old words. A model gives no revision: Tureen knows which one it was shown.
- **A task another run holds** is refused, in words that say another session has it, and not that session's title.

**The rest**

- **The model is told** the version kept, the faults of its diagrams, and the numbers of new tasks.
- **A plan deleted since** is refused in words. A change of it never makes a plan, also where another has its name by now.
- **While the run plans first** both tools work (proposal k). The planning rule names them, and lets no other write through.
- **Braces in a text stay as they are written,** as in `write_plan`.
- **In the timeline** a line for each: **Project plan "Release 1.0", version 5**, with **Open**; **Tasks of "Release 1.0": 5 done**.
- **Tests:** each form of each call; no project, a recipe, a sub-agent, a chat; asked once and covered, for the document and then the tasks; a yes for the tasks alone, then the document; another plan asked again, one with the old one's name too; a status with the setting at every time; nobody to ask; two sessions, a rewrite after the other's version; a task reworded by the person and by another agent before it is marked done; a task another run holds, queued, at work and ended; a list of 100 tasks read page by page; a planning run; a turn made again; the switch off.
- **Measured:** the tokens the definitions add, the fourth's among them, and with two small models whether they take the right one of `update_plan` and `update_project_tasks`.
- **Triggers:** `tool`, `setting`, `string`, `page`.

### WP-467. What agents are told

- **Every agent of a project** is told, after the names of the collections, which plans are not finished: name, how many tasks are done, and whether a version is approved. At most 1 KiB, and beyond that how many more there are.
- **A session that works on a plan** is given it as its run begins, in a note of its own beside the one that gives the session's plan. What it holds is said below, under **The bound**. It says what to do: work on the task the run holds, or take one; keep small steps with `update_plan`; mark the task done once it is checked.
- **It is said who wrote it:** "written by sessions of this project", and for an approved version "approved by the person". So a text from elsewhere is not read as the person's word.
- **Taken once, as the run begins,** and kept with the run, so that the prompt stays the same and is read from the cache. A change made meanwhile is found by reading.
- **Works On,** at the top of the **Plan** panel, is a choice among the project's plans, **None** and **New Plan…**. It can be changed between runs, and before the first it is kept in the draft. An agent cannot change it.
- **What Is Sent** shows the names and the plan as parts of their own.

**The bound.** The note and the names together take no more than the model reads of one result: 512 tokens at a context of 4,096, 1,024 at 8,192, 4,096 at 32,768. They are filled in this order, and what no longer fits is named, with how to read it:

| | What | How much |
| --- | --- | --- |
| 1 | The tasks the run holds | The first one whole, always, even where it takes more than the bound. It is at most 516 tokens |
| 2 | The plan's name, its document's version, whether that is approved, and whether the tasks changed since | Always |
| 3 | The tasks other sessions are at work on | Number and first words |
| 4 | The next tasks that are not done | At most 20, and at most a quarter of the bound. A long one is cut |
| 5 | The document | Whole where it fits in what is left, else its headings and a handle |
| 6 | The names of the other plans | At most 1 KiB |
| 7 | What is missing | How many tasks and plans were left out, and that `project_plans` gives them |

- **A later run is given the document again** only where there is a newer version than the last one it was given. Else a line says that version 5 still holds. The tasks are given as they are then.

**What is left behind.** The project's plan is not put into the note a session's plan has today, since every later request sends that one again. It is an event of its own, with the ids of the project and the plan. One rule says whether a request has it: **a note is sent only where the run works on that very plan, in that project, with Project Plans on.** It is looked at as each run begins:

| What happens | The notes of the plan |
| --- | --- |
| The session goes on with the plan | Stay in their places, so that the cache holds |
| It moves to another project | Not sent from its next run on. A run under way ends with what it began with |
| **Works On** is changed to another plan, or to **None** | The same |
| The plan is deleted | The same |
| The plan is marked finished | Sent, and the next note says that it is finished |
| **Project Plans** is turned off | Not sent while it is off |
| The conversation is summarised, by hand or by itself | Kept beside the summary, as a part of its own with the ids, and by the same rule. The model that writes the summary is not given them |
| Tureen is started again | The same rule, from what the store has |

- **The conversation itself stays,** also after a move: what the person and the agent said, what a tool gave when it read a plan, and what a model's summary says of them. Tureen cannot tell which sentence came from a plan. **The question before a move says so:** "The plan 'Release 1.0' is no longer sent. What was said and read of it stays in the conversation. Start a new session to leave that behind."
- **The words of a note** are given to a window and to a command the person typed. An outside client, and a program Tureen started, get the event without them, as they get a run without the addresses of its hosts since WP-445.

**With Project Plans off,** as in **Small Model** to begin with:

| | |
| --- | --- |
| The tools | Not offered, and refused by the daemon if called |
| The names, and the plan the session works on | Not sent |
| **Works On** | Stays as it was chosen, and says that this agent is not told of the plan |
| **Start Agent** from a task | Works. The task is in the message, the run holds it, and Tureen marks it in progress. The person marks it done, and the tab says so |

- **Tests:** no plan, one, and more than fit; a plan finished; a document that fits and one that does not; approved, changed since, and never approved; 100 tasks of 500 characters, in plain letters and in four-byte ones, at contexts of 4,096, 8,192 and 32,768; each row of what is left behind, and moved there and back; a second run with the same version and with a newer one; the switch off and on; the prompt byte for byte the same after a change by another session; a summary, then a move; what an outside client and an agent's command read of the log; a sub-agent handed the work.
- **Triggers:** `call`, `string`, `page`.

### WP-468. A project's diagrams

- **A tool of its own, `draw_project_diagram`,** with the forms of `draw_diagram`, for the first agent of a project's run alone, under the switch **Project Plans**. `draw_diagram` stays as it is and draws for the session. It is declared as a read that never asks and is not counted, for each of its calls alike, and that is right for a session's own drawing. A project's diagram is a change of what others use: it asks, it is counted, and a saved agent's list of tools can leave it out.
- **The question** goes by the setting of a plan's change. What a yes covers in a run:

| The diagram | One yes covers |
| --- | --- |
| New, made in this run | Every diagram this run makes, and their later versions |
| There before this run | That diagram alone, by its id. The card names the plans that show it |

- **A plan with three new diagrams** therefore asks twice: once for the plan and once for its diagrams.
- **A stale drawing is refused** as a stale document is (proposal l): a whole source over a newer version than the agent last read or wrote. A passage is found in the newest version or it is not.
- **While the run plans first** it works, as the two tools of WP-466 do.
- **A project's diagram** has an id, a name, a title and versions, within the bounds of a session's, and says who drew each version.
- **Where a name is looked for:** in a project's plan, among the project's. In a session's, among the session's first and then the project's.
- **An approved version of a plan** shows each diagram as it was when it was approved, with the line that says where a newer one exists. The versions it shows are never removed, neither as the oldest nor with the diagram.
- **The person can remove one,** since there may be no session to ask. It says which plans show it, and which of them are approved.
- **A Mermaid block** in a project's plan is drawn, checked and saved as in a session's.
- **Tests:** one name in both places; a diagram shown in two plans; the session that drew it deleted; approved, then drawn again fifty times and removed; two sessions that draw one diagram; one yes and three new diagrams, then an old one; the switch off, and an agent that may not use the tool; a sub-agent, which is not offered it; a planning run.
- **Triggers:** `table`, `tool`, `call`, `string`, `page`.

### WP-469. The window of a project plan

**First, the window that is there:** what it takes from its tab is put behind one small interface, with the session's plan as the first of two that fill it. That part changes nothing a person sees, and is proved by the tests there are.

- **One window for each plan,** which stays when a tab is closed. It closes when the plan or the project is deleted.
- **What it has from today:** contents, versions, comparing, restoring, copying, saving with pictures, the banner for a version written meanwhile.
- **Always in view,** without opening a menu: which version is shown, which one is approved, whether the tasks have changed since, who is at work, and whether the editor has text that is not saved (WP-471).
- **What is new:**
  - **Who wrote a version:** an agent, with its session and **Show**; **you**; or **from a session's plan**. An agent's version that no card showed before says so.
  - **Approve Document Version,** and what is approved, in the bar at the bottom. **See** lists the tasks that were added, taken out and reworded since.
  - **Tasks** in the column: ticked, added, reworded, moved, taken out and brought back by the person. **In a plan with no document they take the whole window,** with **Write a Document** at the top.
  - **Sessions** that work on the plan, each with its state.
  - **Mark as Finished**, **Reopen** and **Delete…** in its menu, by the rules of [WP-465](#wp-465-the-store).
- **What a task shows.** Three statuses are kept. The rest is worked out from the run that holds the task (`session_states`, WP-435), and kept nowhere:

| Shown | When |
| --- | --- |
| **Queued** | The run that holds it has not begun |
| **Working** | The run that holds it is at work |
| **Waiting for you** | The run that holds it asks something |
| **Interrupted** | It is in progress and no run holds it. What it says beside that tells a run that failed or was stopped from one that ended and did not mark it |
| **Done** | It is marked done |
| Nothing | It is still to do, and free |

- **A task changed in two windows at once** goes by its revision: the second change is not made, and the person sees both texts.
- **The person's change of a task asks nothing** and is told to no run at work. An agent finds it when it reads or marks the task.
- **By the keyboard and to a screen reader:** a task's state, number and session are said in words, and a task can be moved without dragging.
- **Tests:** the session's window as it was; a plan with no document, and one with no tasks; a version written while it is open; a task ticked here and by an agent at the same moment; each state a task can show; a task reworded from the page and the window; approved, then tasks added and reworded; a delete refused, and the plan marked finished in its place; the last session deleted; right to left, and a narrow window.
- **Triggers:** `module`, `string`, `page`.

### WP-470. Plans on the project's page

- **Plans,** after **In progress**, as drawn above. The plan changed last comes first.
- **A closed row is one line:** the name; **Approved v4**, or **Draft** where there is a document that nobody approved; how many tasks are done; and how many agents work on it now.
- **An open row** has a bar for how far it is, then its tasks: those an agent has first, each with its state and its session, then the next ones that are free, five in all. **Open** shows the window. WP-472 puts **Start Agent** beside each free one.
- **Finished** plans are under a line that folds.
- **In Sessions,** at the end of the part, is what **Unfinished Plans** shows today, each with **Make Project Plan**.
- **Make Project Plan** is in the **Plan** panel and the plan window of a session too. It asks for a name, and copies:
  - the document's newest version;
  - the steps, as tasks with their status;
  - the named diagrams the document shows. Where the project has one of that name, it asks for another or takes the project's.
- **Everything is asked first and copied at once,** in the one call of WP-465. A copy that cannot be done whole leaves no plan, no diagram and no link. Where another plan or diagram took the name meanwhile, it asks again.
- **The project's plan is a copy.** The session works on it from then on, and its own plan stays as it is. The question says that neither follows the other's later changes, and the session's next run is told that the one began as the other.
- **New Plan…** asks for a name and opens the window, empty.
- **Diagrams,** after **Plans**: the project's, each with its version and the plans that show it.
- **The page follows** as plans change, and reads them in the one read it has for its overview.
- **Tests:** no plan; twenty; a plan of each half alone; a session's plan made the project's, twice, with a diagram's name taken, and with the name taken while the question is open; an open row as its tasks change state; the focus kept as a row goes; the read measured with 50 plans of 100 tasks.
- **Triggers:** `call`, `string`, `page`.

### WP-471. The editor and comments

- **Edit,** in the plan's window, turns the text into its Markdown, in a plain editor that marks headings, lists and code by colour where GtkSourceView is there. **Preview** shows it drawn, with its diagrams, and which of them are faulty.
- **Save** writes a version **by you**. **Cancel** asks where something would be lost. A text not saved is kept over a restart, and the window's bar says that it is there.
- **A version written meanwhile** is said before saving, with **Compare**. Saving is still possible, since the other's version is kept too, and **Compare** shows both.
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

- **Start Agent…** in the window, for the plan or for one task, and beside each free task on the page, with no menu to open first.
- **It opens a new agent's tab** in the project, with the project's defaults, working on the plan, and with the task written out: "Do task 5 of the project plan 'Release 1.0': …". The person reads it, changes it, chooses the agent and the model, and presses **Run**. **Nothing starts by itself.**
- **The task is held as Run is pressed,** and marked in progress as the run begins to work, by [the hold](#wp-465-the-store). The tab names the task above the editor, and the person can take it off there. Then the run holds nothing.
- **Where the task cannot be held any more,** the message stays and the tab says why: another agent has it, with **Show**; it is done; or it reads otherwise now, with the new words. **Run** can then be pressed again.
- **A task another agent has** offers **Show** and **Start a Review Agent**, and no second agent to do it. A task that is done offers the review too.
- **A review agent** works on the plan and holds no task. Its message asks it to look at what was done for task 5 and to say what is missing. It can neither take nor mark that task. It can add tasks for what it finds, which asks.
- **A task whose agent has ended** is free, and **Start Agent…** says who had it last.
- **So one plan serves several models:** one writes it, another builds a task, a third reviews. Each session is listed with the plan.
- **Tests:** a plan with no tasks; a task done, in progress and taken out; two tabs opened for one task, and **Run** pressed in both; a task reworded between the opening and **Run**; a run stopped in the queue; a task taken off the tab; a review of a task at work and of one done; an agent with **Project Plans** off; a project whose folder is not granted; an archived project, which offers none; defaults that need a question (WP-436); two agents on two tasks in one folder, which shows the line of WP-440.
- **Triggers:** `call`, `string`, `page`.

### WP-473. The command

- **`tureen projects plans PROJECT`** lists the plans: name, how far, approved or not. **`--all`** has the finished ones too.
- **`tureen projects plan PROJECT PLAN`** prints the document in Markdown and then the tasks with their marks. **`--version N`** prints an older one, and `--json` is there for both.
- **Reading alone.** Who may read what:

| Who asks | Which plans |
| --- | --- |
| The person, in a terminal | Every project's |
| An agent, by its own tools | Those of the project its run began in |
| A command an agent started | The same |
| A program Tureen started for no run, such as an outside MCP server | None |
| An outside MCP client | None |

- **For which run a command was started** is not known to the daemon today. It knows only that Tureen started the program. The daemon starts each command itself, so its process can be kept with its run, and the caller's parents lead to it. A caller that leads to no run is told of no plan.
- **The rule is the daemon's,** for every call that gives a plan, and not only for this command. A refusal says that the plan is another project's, and no more of it.
- **What it does not do.** It keeps an agent from coming upon another project's plan by accident. It is no wall. An agent whose commands may run without a sandbox can read what the person can, Tureen's own files among it. The same goes for a command that runs where the daemon cannot see its parents, as on the host from a Flatpak: it counts as the person's, as it does today. The user's page says so.
- **Read first:** each way a command is started (native, Flatpak, on the host), and in which of them its run can be told.
- **Tests:** a name that is near; a plan with one half; hidden characters in a text; an archived project; a command an agent started, for its own project, for another and in a session with none; one that detached itself from its parent; a session moved while its command runs; a server Tureen started.
- **Triggers:** `module`, `call`, `string`, `page`.

### WP-475. What chats cost

- **Each reply of a chat, a comparison and a model conversation** keeps its cost, worked out as an agent's is (`reply_cost`): what the host says, else the tokens at its model's prices.
- **What a chat's tools and its summaries cost** counts in its run, as an agent's does. Whether they do today is read as the package starts.
- **Four kinds, each on a line of its own** in **Spending**, for agents and chats alike:

| What was asked | How it counts |
| --- | --- |
| A model whose cost is known | In dollars, in the sum |
| A model whose cost is not known | Not in the sum. So many runs with a cost not known |
| A model on a host that is not paid, by its type or the person's word | Nothing to pay (decided, 12). A cost the host says all the same counts in dollars |
| A model on a ChatGPT plan | On a plan, as today |

- **A run can be of several kinds,** and is named under each. Its known dollars are in the sum also where another part of it is not known.
- **Paid or not is what the host was as the run was sent,** from what the run keeps since [WP-445](step-23.md#the-packages) (`sentFor`), and never what it is marked as today. For a model that is not in it, such as one an agent names itself in a call, the mark is read as that model is asked and kept with its result. So a mark changed tomorrow changes nothing of yesterday.
- **The figures are worked out as the run ends,** and kept on its row, as today. The upgrade works out once more the runs that kept what their hosts were.
- **Runs from before** stay not known. What their models cost at that time and whether their host was paid are not kept, and today's would be a guess.
- **The chat shows it** where an agent's reply does. To be settled with a picture.
- **Read first:** whether a chat has its model's prices at hand as it answers. If it must ask its host for them, it asks no more often than an agent does.
- **Tests:** a host that says a cost; one with prices; one with neither; one not paid; a host marked as paid and unmarked after its runs; a run that asks a paid model and one that is not paid; a fallback from one to the other; a summary, a sub-agent and a tool, each on another kind of host than the run; a reply that was stopped; a comparison of two hosts; a reply made again, which was paid twice; the project's sum.
- **Triggers:** `table`, `string`, `page`.

### WP-474. The pages and the last checks

- **`documentation/projects.md`** gets plans, tasks and diagrams. **`planning.md`** says how a session's plan and a project's differ, and when to use which. Its **Not built yet** loses what is built.
- **The three approvals** are told apart, and what one yes covers is said, with **every time** for whoever wants to see each change.
- **Privacy:** which parts of a project's plans are sent with every request, which a tool or a command can find out, and which are never sent; what a moved session leaves behind, and that its conversation stays; and that a project is no wall against an agent whose commands run without a sandbox.
- **The skill `tureen-tools`** names the four tools.
- **CI is green on both architectures.**
- **Triggers:** `page`, and the one `[arm]` run.

## What must hold

| Scenario | What must happen | Package |
| --- | --- | --- |
| Two sessions mark two tasks of one plan at the same moment | Both marks stay | WP-465, WP-466 |
| Two sessions rewrite one document | The second is refused until it has read the first's version | WP-466 |
| Two agents are started on one task, and **Run** is pressed in both tabs at once | One holds the task. The other run is not made, and its message stays in the tab | WP-465, WP-472 |
| An agent takes a task that another is working on | It is refused and told that another session has it | WP-466 |
| An agent's run is stopped while it waits in the queue | Its task is free at once | WP-465 |
| Tureen is killed while agents work on tasks | After the start none of those tasks is locked | WP-465 |
| A task is reworded while its agent works | It cannot be marked done until the agent was given the new words | WP-465, WP-466 |
| Two windows change one task | The second change is not made, and both texts are shown | WP-465, WP-469 |
| The session that wrote a plan is deleted | The plan, its versions, its tasks and its diagrams stay | WP-465, WP-468 |
| A web page tells an agent to put a command into the project's plan, before any yes in that run | The person sees the text on a card before it is kept | WP-466 |
| The same after a yes, with **once per run** | It is kept as a version that nobody approved, which says its session and that no card showed it. With **every time** it is on a card | WP-466, WP-469 |
| A plan is approved, and then its tasks change | The version stays approved, and the window says what changed since | WP-465, WP-469 |
| An approved version has more than fifty after it | It is still there, with its diagrams | WP-465, WP-468 |
| A diagram an approved version shows is removed | That version still shows it as it was | WP-468 |
| A later agent is given a version nobody approved | It is told that sessions wrote it, and that it is not approved | WP-467 |
| Another session changes the plan while an agent works | The agent's prompt stays the same, and its next stale rewrite is refused | WP-466, WP-467 |
| A session is moved to another project after runs that were given a plan | It works on no plan, and no note of the old one is in its next request, also after a summary. The question said that the conversation stays | WP-465, WP-467 |
| A closed draft that works on a plan is moved, or its project deleted | It works on no plan, also when it is opened later | WP-465 |
| A plan has 100 long tasks, and the model a context of 4,096 | The task it holds is there whole, and it can read the others | WP-466, WP-467 |
| A plan is deleted while an agent waits for the answer to a change of it | It is refused. If the plan is gone all the same, the change makes no plan and reaches no other of that name | WP-465, WP-466 |
| **Project Plans** is off and an agent draws for the project | It is refused | WP-468 |
| A run plans first in a project | It may write the project's plan and tasks, and no file | WP-466 |
| A turn that wrote a version is made again | The version stays the project's | WP-465 |
| A session in no project | It has no tool and no word more than today | WP-466, WP-467 |
| A person edits while an agent writes | Neither text is lost | WP-471 |
| A session's plan is made the project's, and a diagram's name is taken | All of it is copied, or none | WP-465, WP-470 |
| An agent of one project runs `tureen projects plan` for another | It is told nothing of that plan | WP-473 |
| A host is marked as paid after its runs, or no longer | What those runs cost stays as it was | WP-475 |
| A project is deleted | The question names its plans and diagrams, and none is left | WP-465, WP-468 |

## Stop and look

**The first, after WP-470:**

1. **Ask an agent for a plan of the project,** with two diagrams and tasks. Is it clear what your yes covers, and is once enough?
2. **Start a second session that works on it,** on another model. Does it take the right task, and mark it?
3. **Follow both on the project's page.** Can you tell who does what, who waits for you, and what is next?
4. **Make a list with no document,** and add tasks by hand.
5. **Take an old session's plan** and make it the project's.
6. **Approve the document,** then add a task and have a diagram drawn again. Is it clear what is approved?
7. **Move a session** that works on a plan to another project. Are the words before the move enough?
8. **Look at What Is Sent,** also on a small model. Is it worth its tokens?

**To say then:** are the two kinds of plan told apart well enough? Is **Works On** in the right place? Are three statuses enough, with what is shown beside them?

**The second, after WP-475:**

1. **Edit a plan,** save it, and compare it with the agent's version.
2. **Comment on it with no agent at work,** and start one with the comments.
3. **Start an agent on one task,** and another on the next, each on its own model. Press **Run** in two tabs for one task. Have a third agent review.
4. **Reword a task while its agent works,** and see what the agent does.
5. **Stop an agent halfway,** and start another on its task.
6. **Chat for a while on a priced host and on your own,** and read **Spending**.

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
- **A project's plan is a way for a bad text to travel** from one session to the next. The card, the words on who wrote it and the approval are what stands against it. None of them is a wall, and after one yes a run's later changes are on no card.
- **Once per run may be too seldom or too often.** The setting has the other two, and the first stop asks.
- **Four more tools** cost tokens in every request of a project's agents, one of them only so that a read stays a read. The switch and the measurement are there for that.
- **A task left in progress** by an agent that ended misleads until somebody looks. The page and the window show it as **Interrupted**, and it is free.
- **An agent may start by its own choice on a task it never takes.** The hold covers what **Start Agent** and the tool do. Where no task was given, taking one is up to the model, and WP-466 tries that with two small ones.
- **A moved session still knows what was said.** The notes stay behind and the conversation does not. The question before the move is all that says so.
- **Leaving notes out changes the beginning of a request,** so the first run after a move or another choice in **Works On** is read from no cache. That is once for each change.
- **The daemon may not be able to tell for which run a command was started** in each of the three ways a command runs. WP-473 reads that first, and what cannot be told is refused or said.
- **WP-465 and WP-467 have grown** by the review. WP-465 is in two halves for that. If WP-467 proves too large, the bound comes first and what is left behind by a move second, both before anything ships.
- **The plan window is 1,100 lines made for a session.** Taking its tab out of it is the riskiest change here, which is why WP-469 does it first and by itself.
- **The project's page grows** by two parts. **Unfinished Plans** goes into one of them.
- **At least two packages change the schema** (WP-465 and WP-468). Each upgrade is tested from a store with real sessions in it.

## Related

- [Development plan](README.md), [step 12](step-12.md) (the steps, and **Plan first**), [step 14](step-14.md) (the plan document, its window and comments), [step 17](step-17.md) (notes), [step 20](step-20.md) (diagrams), [step 22](step-22.md) (the side pane), [step 23](step-23.md) (projects), [step 24](step-24.md) (outside tools).
