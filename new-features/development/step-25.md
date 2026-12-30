# Step 25: plans and task lists for a project

Begun as a plan on 2026-12-30. This page cuts step 25 of the [development plan](README.md) into packages, WP-465 to WP-475. **Nothing is built:** the build waits for the user's word, and comes after [step 24](step-24.md), which also changes the approval card. The next number is WP-476. Three reviews of the plan were worked in on the same day: [what they changed](#the-reviews-of-this-plan).

It follows from [step 23](step-23.md), which gave Tureen projects. A session has a plan today; a project has none.

| Part | What it holds |
| --- | --- |
| [What the user asked for](#what-the-user-asked-for) | The step, in a few lines |
| [Decided on 2026-12-30](#decided-on-2026-12-30) | What the user decided |
| [The reviews of this plan](#the-reviews-of-this-plan) | What a reader found, three times, and where it went |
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
| 14 | **The points of the three reviews go into these packages.** | "I have some feedback to integrate into that"; "Another set of feedback to refine step-25.md further"; "One more round of feedback for the step-25.md plan" |

## The reviews of this plan

### The first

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

### The second

A review of the page as the first had left it, on the same day. Each point was read against the source at `e71bfdb`, and all of them hold.

| # | What it found | What the source says | Where it went |
| --- | --- | --- | --- |
| 13 | A review agent was told, as any other, to take a task | Nothing is built yet | [WP-467](#wp-467-what-agents-are-told), WP-472 |
| 14 | A task can change while its run waits in the queue, and the run would begin with the old words | A run can ask before its first request, as it does about a project's `AGENTS.md` | [WP-465](#wp-465-the-store) |
| 15 | It is not said when an agent has seen a task or a document | A file's look is kept with the result that gave it (WP-440) | [WP-466](#wp-466-the-agents-tools) |
| 16 | The notes of many runs add up | Measured again: eight notes of 2,000 bytes are 4,128 tokens, and ten are 5,160 | WP-467 |
| 17 | A document kept under a handle could be read after a move | A handle is good for the whole session (`ArtifactStore.find`), whatever project it is in | WP-467 |
| 18 | One run can ask a host before and after it was marked as paid | A yes to a changed host replaces what the run kept of it (`agreed_since`) | [WP-475](#wp-475-what-chats-cost) |
| 19 | The scenario for the command promised more than the package can hold | A caller whose parents cannot be seen is not marked (`engine/peer.py`) | [WP-473](#wp-473-the-command) |
| 20 | The page should say that there is a newer version than the approved one, and which one an agent uses | Nothing is built yet | WP-469, [WP-470](#wp-470-plans-on-the-projects-page) |

### The third

A review of the page as the second had left it. All of its points hold as well, read at `e71bfdb`.

| # | What it found | What the source says | Where it went |
| --- | --- | --- | --- |
| 21 | A small model can never have read a long document whole, and may try for ever | Measured again: 64 KiB are 32 pages for a context of 4,096, and 16,896 tokens | [WP-466](#wp-466-the-agents-tools), [WP-467](#wp-467-what-agents-are-told) |
| 22 | A task read and marked done in one reply was not read by the model before it marked it | Calls of one reply run together. For files the rule is there: a `read` of the same reply does not count (WP-440) | WP-466 |
| 23 | A tool that waits for a yes runs before the agent hears that its task was changed | So it is: what waits is taken up first, "before the host is asked anything" (`loop._waiting`) | [WP-465](#wp-465-the-store), WP-466 |
| 24 | The version an agent works from can be removed while it works | The stores can hold versions back, and nothing asks them to yet | WP-465, [WP-468](#wp-468-a-projects-diagrams) |
| 25 | A review agent may still change files | A folder can be given to a run as read-only, and then holds for its commands too | WP-467, [WP-472](#wp-472-start-an-agent) |

### Where this page goes another way than the reviews

The aim is the same each time:

- **Nothing releases a hold.** The first review has a task's reservation released when a run fails. Here it counts only while its run is unfinished, so a run that ends in any way, or a daemon that is killed, can leave no task locked.
- **Tureen marks a task in progress** as its run begins to work, and not the agent, which might forget it.
- **A project's diagrams get a tool of their own.** One tool cannot be a read for the session and a write for the project.
- **A model is not asked for a task's revision.** Tureen knows which wording it was last shown. A small model would get the number wrong.
- **A long document is under no handle at all.** The second review has the handle go by the project. Here the note names the plan and the version, and `project_plans` gives them, in that project alone. So there is no second way to the text that must be guarded.
- **Old notes go without a summary.** The newest note says all that an older one did, and says it as it is now. So Tureen can leave the older ones out by itself, and need not wait for a model to shorten them.
- **An agent that works on a plan does first what the person asks.** It takes a task where that is what they want, and not after each question about the plan.
- **Taking a task gives its whole words,** so an agent that saw only the beginning of it need not read it first.
- **A document that is too long is said to be so from the beginning,** in the note and by the reading tool, and not only as a rewrite is refused.
- **An agent at work is told of a changed task with its next request,** and not only as it marks the task or after a wait.
- **A change of one passage does not make the rest of a document seen.** The reviews do not speak of it. Without it an agent could change one word and then write over what it never read.

## What the source has today

Read on `step-23` at `389d90e`, just before WP-443 was committed; what the reviews touch was read again at `e71bfdb`. To be read once more when a package starts, since step 24 comes in between.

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
- **A long document is stored as a text of the session** when a run is given it, and its handle is good in every later run.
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
- **Each run keeps what its hosts were,** paid or not among it, for every model it was sent for (`sentFor`, WP-445). Runs from before have nothing of it. Where the person agrees to a changed host while the run waits, the new facts take the place of the old ones.

## How it looks

On the project's page, after **In progress**:

```
 Plans                                                        [New Plan…]
 ▾ Release 1.0      v5 Draft · v4 Approved                         [Open]
   ███████░░░░░░░░░░░░░   4 of 12 · 2 agents working
     ◌  5  Measure the header…     Working            Header work   Using v4
     ◌  6  Write the page…         Waiting for you    Pages         Using v5
     ○  7  Sign the packages                          [Start Agent]
     ○  8  Check the installation                     [Start Agent]
     ○  9  Write what is new                          [Start Agent]
     and 3 more
 ▸ Small fixes                           3 of 9                    [Open]
 ▸ How memory works        v2 Draft                                [Open]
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
│                                                   │  ◌ Header work   v4  │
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
| l | What makes a change stale | For a document or a diagram, a newer version than the one this agent last read whole or wrote, in this run or the session's earlier ones. For a task, other words than it was last shown whole ([what counts as seen](#wp-466-the-agents-tools)) | As `write` treats a file since WP-440 |
| m | How a plan ends | **Mark as Finished,** by the person. It is then under **Finished**, and agents are not told of it unless they ask | It keeps the prompt short |
| n | A session's link | A session works on one project plan or on none, chosen by the person in the tab. Moved to another project, it works on none, and is sent nothing more of the old one | A plan is one project's |
| o | Who may read and change plans | The window and the agents of the project's sessions do both. A command the person typed reads all, and one an agent started those of its own project, as far as Tureen can tell the two apart (WP-473). An outside MCP client is told of none | As with projects, but a plan says more than a name does |
| p | The bounds | 64 KiB and 50 versions a document, as a session's; 100 tasks of 500 characters; 50 plans that are not finished | The person must be able to read it. What a model is given of it has [a bound of its own](#wp-467-what-agents-are-told) |
| q | A plan's identity | An id that is never used again. A yes, a hold, a note and a call go by it, and never by the name | A deleted plan's name may be used again |
| r | What a run is for | One of three, kept with the run and the session: to work on the plan, to do one task, or to review one ([what it is told](#wp-467-what-agents-are-told)) | A reviewer that is told what a worker is told begins to work |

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
| [WP-466](#wp-466-the-agents-tools) | Three tools, the question before a change and what one yes covers, and the refusal of a stale change | L, in two halves |
| [WP-467](#wp-467-what-agents-are-told) | What agents are told, by what the run is for and within two bounds; the plan a session works on; and what is left behind by a move | L, in two halves |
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

**What needs what.** All but WP-475 need WP-465. WP-467 needs WP-466. WP-469 needs WP-468, to draw a project's diagrams. WP-470 needs WP-469. WP-471 and WP-472 need WP-469 and WP-467, and WP-472 puts **Start Agent** on the page of WP-470. WP-475 needs nothing here. It needs [WP-447](step-23.md#the-packages) of step 23, and may be built at any time after it.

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
  - `plan_id` for sessions and drafts, null for none; for a draft also the task it was opened for, with its revision. All of them keep what the work is for (proposal r). A run keeps the plan, the task and what it is for as it began, as it keeps its project: over a restart, a summary and a wait for the person.
- **What goes with what:** a plan with its project, its versions and tasks with the plan. A session or run that is deleted leaves its mark empty and takes nothing with it.
- **A session's plan is of its own project.** Moving the session clears the link, in the same transaction. **So it is with a draft, a closed one too,** which is the fault WP-446 mends for instructions.
- **An approval** goes by the rules under [three approvals](#three-approvals). The approved version is never removed as the oldest.
- **A version in use is not removed either:** one that an unfinished run was given in its note, or has read since, a run that waits for the person among them. It can so be read in parts to its end, whatever others write. As the run ends the usual fifty hold again, with the next version written.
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
| The run begins to work | Looked at once more, as said below, and then marked in progress by Tureen, in one transaction |
| The run waits for the person | Held |
| The run ends, in whatever way | Free, since a hold counts only while its run is unfinished. What was not marked done stays as it was |
| The daemon ends and starts again | A run that was queued or at work is closed as failed, and its tasks are free. One that waits for an answer keeps its own |
| The session sends its next message, still working on the plan | It takes back the tasks it had in progress, where nobody else has taken them |

**As a run begins that waited in the queue,** its task may not be what the person sent it for. So it is looked at again before anything is sent to a model, as its hosts are since WP-445:

| What changed meanwhile | What happens |
| --- | --- |
| The task was reworded | The run asks before it begins, and shows both texts: **Go On with the New Words**, or **Stop**. After a yes the agent is told that the task was reworded, and that the new words hold and not those in the message. A yes is for the text it was shown: reworded once more, it asks again |
| It was marked done | The run ends in words, and no model is asked. The message stays, to be sent again |
| It was taken out | The same |
| It was moved, or another task changed | The run begins |
| The plan was marked finished | A run that was to do a task ends in words, as above. One that works on the plan or reviews begins, and is told that the plan is finished |

- **A review** is looked at in the same way, but a task that is done is what it is for.
- **A run at work** is told with its next request to the model that a task it holds was reworded, marked done or taken out by somebody else, with the new words. What it does at that moment goes on. The window says so as the person changes the task, and offers **Stop Agent**.

**As the person answers a tool that waits,** the task may have changed since the agent asked. The tool would run before the agent hears of it. So the task is looked at with the answer, before the answer is stored and before a tool runs, as the hosts are since WP-445:

| What waits | Where the task was reworded, marked done or taken out since |
| --- | --- |
| A call that changes something: a file, a command, a paid call, a note, an outside tool that is not marked as reading | It does not run by an old **Allow**. The card says what changed, with both texts, and offers **Do Not Run**, which comes first, and **Run It All the Same** |
| Another call of the same reply that has not run yet and changes something | Held by the same question, also where it needed no yes |
| A call that only reads | It runs |
| A question of the agent's, or **Approve** after **Plan first** | Taken as it is, since no tool runs before the agent is asked again |

- **Do Not Run** tells the agent that its call was not made, and why, with the new words. It can then ask for what the new words need.
- **An Allow names the revision its card showed.** One that came from an older card, or crossed the change, is refused by the daemon, and the card asks again. So it holds for every window an answer can be given in. An answer in a terminal is refused in words, and the run waits on.
- **It goes for the whole run,** a sub-agent's call among it, and for a review of the task. A task that is moved, another task, and a plan marked finished change nothing here.
- **An agent that takes a task by its tool** gets the hold in that change, by the same check. A run can hold several.
- **The person can change any task,** a held one too. The window says who is at work on it, and the agent is told as said above.

**Deleting a plan while it is used**

| When | What happens |
| --- | --- |
| A run that is queued, at work or waiting works on it, or holds one of its tasks | Refused, as a project is. The window names the sessions and offers **Show** and **Mark as Finished** |
| A run waits for the answer to a change of it | The same, whichever plan its session works on |
| Its editor has text that is not saved | The question says so |
| A session that works on it moves to another project | The link goes. The run under way keeps the plan to its end |
| It is marked finished while an agent works | Allowed. The question names who is at work, and who waits in the queue and will not begin. The run at work may still mark the tasks it holds. No agent takes another task, adds one or writes a version until the person chooses **Reopen** |
| It is deleted, and its name is used again | The new plan has another id. No hold, yes, note or waiting change of the old one reaches it |

- **Tests:** the upgrade from a store with sessions and plans; a name taken, case aside; two writers of one passage; a version of a session deleted since; a number after a task was taken out; a session moved while it works on a plan; a draft that becomes a session; the tests of WP-446 again, with a closed draft that works on a plan; fifty versions and more after an approved one; two runs sent for one task at the same moment; a hold through each row of its table, a killed daemon among them; each row of what changed in the queue, for a task, for a plan and for a review; the question answered both ways, and left over a restart; each row of what waits for an answer, with a task reworded, marked done and taken out; an **Allow** sent as the task changes; a call that needed no yes beside one that did; a sub-agent's call; sixty versions written while a run reads an old one in parts, and after it ended; each kind of task change from an old revision; each row of the deletion's table; a copy that fails at each of its parts; the project deleted, and refused while a run is unfinished; each caller refused what it may not do.
- **Triggers:** `table`, `call`, `module`, `string`.

### WP-466. The agents' tools

**It is built in two halves:** the tools and their question first (466a), then what counts as seen and is refused (466b). Nothing ships between them.

| Tool | What it does | Who has it |
| --- | --- | --- |
| **Read Project Plans** (`project_plans`) | With no name, lists the plans: name, how far, approved or not. With one, gives its document and a page of its tasks, an older version, the part of the document under one heading, or one task by its number, whole | The agent, its sub-agents, and a chat |
| **Write Project Plan** (`write_project_plan`) | Makes a plan, or changes its document: whole, or one passage | The agent alone |
| **Update Project Tasks** (`update_project_tasks`) | Changes tasks by their numbers (proposal d) | The agent alone |

A fourth, for a project's diagrams, comes with [WP-468](#wp-468-a-projects-diagrams). A run that reviews has the reading tool, and of the third the adding of tasks alone.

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

- **A rewrite of the document** is refused (proposal l) unless the agent has seen the newest version, in words that say to read it. A passage is found in the newest version or it is not, so it needs nothing more.
- **A task whose words the agent has not seen as they are now** is not reworded, moved, taken out or marked done. The refusal gives the whole words. The agent can then do what is missing and call again in its next reply. So no task is finished by work done for its old words. A model gives no revision: Tureen knows which one it was shown.
- **Taking a free task** needs no look before, since the answer gives its whole words.

**What counts as seen,** by the agent that makes the change. **It is what was in the request that the agent answered with this call,** and nothing that came after it:

| What that request held | Seen |
| --- | --- |
| The task it was started for, whole | Yes |
| A task whole from `project_plans`, from taking it, or from a refusal | Yes |
| A task cut short, or its number and status alone | No |
| A document given whole | Yes |
| A document read in parts | Where every part of that version is in the request |
| A document's headings, its version, or how to read it | No |
| A summary that speaks of a task or a document | No |
| What was seen, and is sent no more: a summary, a trimming or a newer note took its place | No longer, unless it was given again |
| What a sub-agent or another session saw | No |

And of the agent's own changes:

| What it did | Seen |
| --- | --- |
| It wrote a whole document, or a task's words | Yes, once that is kept |
| It changed one passage of a document | The new version only if it had seen the one before |

- **Calls of one reply** therefore do not help each other. An agent that reads task 5 and marks it done in one reply has the mark refused, since it wrote both before it was given the words. So it is with a refusal and a second try in one reply, and with taking a task and marking it done. This is the rule files have since WP-440, where a small model did just that.
- **It is kept with what was sent:** the note and the tool's result say which version or revision they gave, and whether whole. What a request held is worked out from what was put into it, and not from what ran before the call.

**A document that is too long to rewrite**

- **A rewrite needs the document twice in the context,** read and written. So one that takes more than half of what the context has room for, beside the instructions and the tools, cannot be rewritten by that model. At 4,096 tokens that is less than 8 KiB. Where the context of a model is not known, a rewrite goes by what was seen alone. A document of 64 KiB would be 32 pages for it, and the first are gone before the last is read.
- **The agent is told from the beginning:** in the note, by `project_plans` and in the refusal, in the same words: "This document is too long for you to rewrite whole. Do not read all of it. Read the part you need by its heading, and change it with old_text and new_text."
- **A change of a passage** works at every length. It is found once in the newest version or it is refused, and nothing else is touched.
- **A new, shorter document in place of a long one** is then the person's to write, or an agent's on a larger model.

**The rest**

- **The model is told** the version kept, the faults of its diagrams, and the numbers of new tasks.
- **A plan deleted since** is refused in words. A change of it never makes a plan, also where another has its name by now.
- **While the run plans first** both tools work (proposal k). The planning rule names them, and lets no other write through.
- **Braces in a text stay as they are written,** as in `write_plan`.
- **In the timeline** a line for each: **Project plan "Release 1.0", version 5**, with **Open**; **Tasks of "Release 1.0": 5 done**.
- **Tests:** each form of each call; no project, a recipe, a sub-agent, a chat; asked once and covered, for the document and then the tasks; a yes for the tasks alone, then the document; another plan asked again, one with the old one's name too; a status with the setting at every time; nobody to ask; two sessions, a rewrite after the other's version; a task reworded by the person and by another agent before it is marked done; each row of what counts as seen, for a task and a document; **a task read and marked done in one reply,** also taken and marked, and refused and tried again; a passage changed in a document that was not read, and then a rewrite; a document of 64 KiB at a context of 4,096, with two small models, which end with a changed passage and not in a loop; a review that tries each change; a task another run holds, queued, at work and ended; a list of 100 tasks read page by page; a planning run; a turn made again; the switch off.
- **Measured:** the tokens the definitions add, the fourth's among them, and with two small models whether they take the right one of `update_plan` and `update_project_tasks`.
- **Triggers:** `tool`, `setting`, `string`, `page`.

### WP-467. What agents are told

**It is built in two halves:** first what is told and the bounds (467a), then what is left behind (467b). Nothing ships between them.

- **Every agent of a project** is told, after the names of the collections, which plans are not finished: name, how many tasks are done, and whether a version is approved. At most 1 KiB, and beyond that how many more there are.
- **A session that works on a plan** is given it as its run begins, in a note of its own beside the one that gives the session's plan. What it holds is said below, under **The bounds**.
- **It is said who wrote it:** "written by sessions of this project", and for an approved version "approved by the person". So a text from elsewhere is not read as the person's word.
- **Taken once, as the run begins,** and kept with the run, so that the prompt stays the same and is read from the cache. A change made meanwhile is found by reading.
- **Works On,** at the top of the **Plan** panel, is a choice among the project's plans, **None** and **New Plan…**. It can be changed between runs, and before the first it is kept in the draft. An agent cannot change it.
- **What Is Sent** shows the names and the plan as parts of their own.

**What a run is for** (proposal r) decides what it is told to do:

| The run is to | It is told |
| --- | --- |
| Work on the plan | Do what the person asks. Where that is to go on with the plan, take a free task, do it, and mark it done once it is checked |
| Do one task | Do the task you hold, and mark it done once it is checked. Take no other |
| Review one task | Look at what was done for it, say what is right and what is missing, and change nothing you review. You may add tasks for what you find. Take none and mark none. Where it may change no file, that is said too |

- **What a reviewer is told is held by the daemon too.** Every take, mark or rewording by a review is refused, of the task it reviews and of every other. It is not offered `write_project_plan` and `draw_project_diagram`.
- **A reviewer changes no file, unless the person lets it.** Its run is given every folder as **read-only**, as a folder can be today: `write`, `edit` and what `git` would change are refused, and a command in the sandbox finds the folder read-only. Where a command cannot run in the sandbox, each one that is not on the list of harmless commands asks. **May Change Files** in the tab lifts it, and the folders are then what the person gave them ([WP-472](#wp-472-start-an-agent)).
- **What this does not hold:** the tools of an outside server and the web go by their own settings, as in any run. The tab says so beside the switch.
- **Small steps** go into `update_plan`, whatever the run is for.
- **It stays what it is** over a restart, a wait for the person and a summary, which gives the words again. The session's next run is for the same, as long as its task is still to do or, for a review, still there. The tab says it, **Task 5** or **Reviews task 5**, and the person can take that off. The session then works on the plan.

**The bounds.** There are two. **For one run,** the note and the names together take no more than the model reads of one result: 512 tokens at a context of 4,096, 1,024 at 8,192, 4,096 at 32,768. They are filled in this order, and what no longer fits is named, with how to read it:

| | What | How much |
| --- | --- | --- |
| 1 | The tasks the run holds, or the one it reviews | The first one whole, always, even where it takes more than the bound. It is at most 516 tokens |
| 2 | The plan's name, its document's version, whether that is approved, and whether the tasks changed since | Always |
| 3 | The tasks other sessions are at work on | Number and first words |
| 4 | The next tasks that are not done | At most 20, and at most a quarter of the bound. A long one is cut, and says so |
| 5 | The document | Whole where it fits in what is left, else its headings, and how `project_plans` gives a part of that version. Where it is [too long for this model to rewrite](#wp-466-the-agents-tools), that too |
| 6 | The names of the other plans | At most 1 KiB |
| 7 | What is missing | How many tasks and plans were left out, and that `project_plans` gives them |

**For the conversation,** all the notes of the plan that are still sent take at most twice that: 1,024 tokens at a context of 4,096. Without it ten runs on one plan would fill a small model by their notes alone.

- **Where a new note would go over,** the older ones are left out as the run begins, and the new one is given whole, with the document again where it fits. No model is asked. What was left out is kept in the log, so that every later request leaves out the same.
- **The newest note is always sent,** even where it alone takes more.
- **Each note says when it holds,** "as this run began", and that it takes the place of what was said of the plan before. So an old mark on a task is not taken for one of now.
- **Why not the newest alone:** a note that goes changes the request from its place on, and the cache is lost from there. This way it happens once in several runs.
- **A later run is given the document again** only where there is a newer version than the last one it was given, or where that note is left out. Else a line says that version 5 still holds. The tasks are given as they are then.

**What is left behind.** The project's plan is not put into the note a session's plan has today, since every later request sends that one again. It is an event of its own, with the ids of the project and the plan. One rule says whether a request has it: **a note is sent only where the run works on that very plan, in that project, with Project Plans on.** It is looked at as each run begins:

| What happens | The notes of the plan |
| --- | --- |
| The session goes on with the plan | Stay in their places, within the bound for the conversation |
| It moves to another project | Not sent from its next run on. A run under way ends with what it began with |
| **Works On** is changed to another plan, or to **None** | The same |
| The plan is deleted | The same |
| The plan is marked finished | Sent, and the next note says that it is finished |
| **Project Plans** is turned off | Not sent while it is off |
| The conversation is summarised, by hand or by itself | The newest is kept beside the summary, as a part of its own with the ids, and by the same rule. The older ones go. The model that writes the summary is given none |
| Tureen is started again | The same rule, from what the store has |

- **No text of the plan is kept under a handle.** A session's long document is stored as a text of the session today, and its handle would open it after a move as before. A project's is already in the store: the note names the plan and the version, and `project_plans` gives them page by page, only in a run of that project. So nothing Tureen gave by itself can be read after the move, by a handle or otherwise.
- **The conversation itself stays,** also after a move: what the person and the agent said, what a tool gave when it read a plan, and what a model's summary says of them. Tureen cannot tell which sentence came from a plan. **The question before a move says so:** "The plan 'Release 1.0' is no longer sent. What was said and read of it stays in the conversation. Start a new session to leave that behind."
- **The words of a note** are given to a window and to a command the person typed. An outside client, and a program Tureen started, get the event without them, as they get a run without the addresses of its hosts since WP-445.

**With Project Plans off,** as in **Small Model** to begin with:

| | |
| --- | --- |
| The tools | Not offered, and refused by the daemon if called |
| The names, and the plan the session works on | Not sent |
| **Works On** | Stays as it was chosen, and says that this agent is not told of the plan |
| **Start Agent** from a task | Works. The task is in the message, the run holds it, and Tureen marks it in progress. The person marks it done, and the tab says so |

- **Tests:** each of the three that a run can be for, with free tasks beside its own, over a restart, a summary, a wait and a second message; **ten runs in a row on one plan** at a context of 4,096, with a task marked between them, the notes measured at each and the newest state in the last; a review that tries to write a file, by a tool, by `git` and by a command, in the sandbox and without one, with **May Change Files** off and on; a document just under and just over what the model can rewrite; no plan, one, and more than fit; a plan finished; a document that fits and one that does not; approved, changed since, and never approved; 100 tasks of 500 characters, in plain letters and in four-byte ones, at contexts of 4,096, 8,192 and 32,768; each row of what is left behind, and moved there and back; a second run with the same version and with a newer one; the switch off and on; every handle of a moved session, none of which gives a plan's text that Tureen supplied; `project_plans` asked for the old plan after a move; the prompt byte for byte the same after a change by another session; a summary, then a move; what an outside client and an agent's command read of the log; a sub-agent handed the work.
- **Triggers:** `call`, `string`, `page`.

### WP-468. A project's diagrams

- **A tool of its own, `draw_project_diagram`,** with the forms of `draw_diagram`, for the first agent of a project's run alone, under the switch **Project Plans**. `draw_diagram` stays as it is and draws for the session. It is declared as a read that never asks and is not counted, for each of its calls alike, and that is right for a session's own drawing. A project's diagram is a change of what others use: it asks, it is counted, and a saved agent's list of tools can leave it out.
- **The question** goes by the setting of a plan's change. What a yes covers in a run:

| The diagram | One yes covers |
| --- | --- |
| New, made in this run | Every diagram this run makes, and their later versions |
| There before this run | That diagram alone, by its id. The card names the plans that show it |

- **A plan with three new diagrams** therefore asks twice: once for the plan and once for its diagrams.
- **A stale drawing is refused** as a stale document is (proposal l): a whole source over a newer version than the agent last read whole or wrote. A passage is found in the newest version or it is not.
- **While the run plans first** it works, as the two tools of WP-466 do.
- **A project's diagram** has an id, a name, a title and versions, within the bounds of a session's, and says who drew each version.
- **Where a name is looked for:** in a project's plan, among the project's. In a session's, among the session's first and then the project's.
- **A version an unfinished run was given or has read** stays until the run ends, as a document's does (WP-465).
- **An approved version of a plan** shows each diagram as it was when it was approved, with the line that says where a newer one exists. The versions it shows are never removed, neither as the oldest nor with the diagram.
- **The person can remove one,** since there may be no session to ask. It says which plans show it, and which of them are approved.
- **A Mermaid block** in a project's plan is drawn, checked and saved as in a session's.
- **Tests:** one name in both places; a diagram shown in two plans; the session that drew it deleted; approved, then drawn again fifty times and removed; two sessions that draw one diagram; one yes and three new diagrams, then an old one; the switch off, and an agent that may not use the tool; a sub-agent, which is not offered it; a planning run.
- **Triggers:** `table`, `tool`, `call`, `string`, `page`.

### WP-469. The window of a project plan

**First, the window that is there:** what it takes from its tab is put behind one small interface, with the session's plan as the first of two that fill it. That part changes nothing a person sees, and is proved by the tests there are.

- **One window for each plan,** which stays when a tab is closed. It closes when the plan or the project is deleted.
- **What it has from today:** contents, versions, comparing, restoring, copying, saving with pictures, the banner for a version written meanwhile.
- **Always in view,** without opening a menu: which version is shown, which one is the newest and which is approved, whether the tasks have changed since, who is at work, and whether the editor has text that is not saved (WP-471).
- **What is new:**
  - **Who wrote a version:** an agent, with its session and **Show**; **you**; or **from a session's plan**. An agent's version that no card showed before says so.
  - **Approve Document Version,** and what is approved, in the bar at the bottom. **See** lists the tasks that were added, taken out and reworded since.
  - **Tasks** in the column: ticked, added, reworded, moved, taken out and brought back by the person. **In a plan with no document they take the whole window,** with **Write a Document** at the top.
  - **Sessions** that work on the plan, each with its state, with **reviews task 5** where that is what it does, and with the version it uses.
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

- **The version an agent uses** is the one its run's note named, or a later one it has read or written since. While agents at work use another version than the newest, each of them says which: **Using v4**. Where all use the newest, nothing is said.
- **A task changed in two windows at once** goes by its revision: the second change is not made, and the person sees both texts.
- **The person's change of a task asks nothing** and is told to no run at work. An agent finds it when it reads or marks the task.
- **By the keyboard and to a screen reader:** a task's state, number and session are said in words, and a task can be moved without dragging.
- **Tests:** the session's window as it was; a plan with no document, and one with no tasks; a version written while it is open; a task ticked here and by an agent at the same moment; each state a task can show; a version written while two agents work, one of which then reads it; a task reworded from the page and the window; approved, then tasks added and reworded; a delete refused, and the plan marked finished in its place; the last session deleted; right to left, and a narrow window.
- **Triggers:** `module`, `string`, `page`.

### WP-470. Plans on the project's page

- **Plans,** after **In progress**, as drawn above. The plan changed last comes first.
- **A closed row is one line:** the name, where the document stands, how many tasks are done, and how many agents work on it now. Where the document stands:

| The document | The row says |
| --- | --- |
| The newest version is approved | **v5 Approved** |
| There is a newer one than the approved | **v5 Draft · v4 Approved** |
| No version is approved | **v2 Draft** |
| There is none | Nothing |

- **An open row** has a bar for how far it is, then its tasks: those an agent has first, each with its state, its session and, as in the window, the version it uses, then the next ones that are free, five in all. **Open** shows the window. WP-472 puts **Start Agent** beside each free one.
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
- **Tests:** no plan; twenty; a plan of each half alone; a session's plan made the project's, twice, with a diagram's name taken, and with the name taken while the question is open; an open row as its tasks change state; each of the four the row can say of its document, and an approval taken back; the focus kept as a row goes; the read measured with 50 plans of 100 tasks.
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
- **The task is held as Run is pressed,** and marked in progress as the run begins to work, by [the hold](#wp-465-the-store). The tab names the task above the editor, and the person can take it off there. Then the run holds nothing, and works on the plan.
- **A task that changes while the run waits in the queue** is looked at again as the run begins ([WP-465](#wp-465-the-store)). Where that asks, the question is in this tab, and the page shows the task as **Waiting for you**.
- **Where the task cannot be held any more,** the message stays and the tab says why: another agent has it, with **Show**; it is done; or it reads otherwise now, with the new words. **Run** can then be pressed again.
- **A task another agent has** offers **Show** and **Start a Review Agent**, and no second agent to do it. A task that is done offers the review too.
- **A review agent** works on the plan, holds no task, and is told what a reviewer is told ([WP-467](#wp-467-what-agents-are-told)). Its message asks it to look at what was done for task 5 and to say what is missing. It can take and mark no task, that one or another. It can add tasks for what it finds, which asks.
- **What a reviewer may do is on the tab before Run is pressed,** beside **Reviews task 5**: "Can read the project's folders. Changes no file." with the switch **May Change Files**, off to begin with, also where the agent chosen has file tools and its folder is trusted. The person can turn it on there, before a run and between two, and never the agent. It is kept with the session. Below it stands which outside servers the agent may use, since those are not held by it. Where commands cannot run in the sandbox, the words are "Changes no file, unless you allow a command that does."
- **Taken off its review,** the session works on the plan as any other, and the tab says that it may change files from then on.
- **A task whose agent has ended** is free, and **Start Agent…** says who had it last.
- **So one plan serves several models:** one writes it, another builds a task, a third reviews. Each session is listed with the plan.
- **Tests:** a plan with no tasks; a task done, in progress and taken out; two tabs opened for one task, and **Run** pressed in both; a task reworded between the opening and **Run**; a run stopped in the queue; a task taken off the tab; a review of a task at work and of one done, each with free tasks in the plan; a task reworded, marked done and taken out in the queue; a reviewer with file tools, a trusted folder and an outside server, what its tab says and what it can do; the switch turned on, and the review taken off; an agent with **Project Plans** off; a project whose folder is not granted; an archived project, which offers none; defaults that need a question (WP-436); two agents on two tasks in one folder, which shows the line of WP-440.
- **Triggers:** `call`, `string`, `page`.

### WP-473. The command

- **`tureen projects plans PROJECT`** lists the plans: name, how far, approved or not. **`--all`** has the finished ones too.
- **`tureen projects plan PROJECT PLAN`** prints the document in Markdown and then the tasks with their marks. **`--version N`** prints an older one, and `--json` is there for both.
- **Reading alone.** Who may read what:

| Who asks | Which plans |
| --- | --- |
| The person, in a terminal | Every project's |
| An agent, by its own tools | Those of the project its run began in |
| A command an agent started, where Tureen can tell for which run | The same |
| A program Tureen started, where it cannot tell for which run: an outside MCP server, or a command that lost its parents | None |
| An outside MCP client | None |
| A command an agent started where Tureen cannot see that it did, as on the host from a Flatpak | It counts as the person's, as it does today: every project's |

- **For which run a command was started** is not known to the daemon today. It knows only that Tureen started the program. The daemon starts each command itself, so its process can be kept with its run, and the caller's parents lead to it. A caller that leads to no run is told of no plan.
- **The rule is the daemon's,** for every call that gives a plan, and not only for this command. A refusal says that the plan is another project's, and no more of it.
- **What it does not do.** It keeps an agent from coming upon another project's plan by accident. It is no wall. An agent whose commands may run without a sandbox can read what the person can, Tureen's own files among it. And the last row of the table is a limit of the platform, which this package does not mend. The user's page says both.
- **Read first:** each way a command is started (native, Flatpak, on the host), and in which of them its run can be told.
- **Tests:** a name that is near; a plan with one half; hidden characters in a text; an archived project; a command an agent started, for its own project, for another and in a session with none; one that detached itself from its parent; each way a command is started, with what holds there written into the package, the last row of the table among it; a session moved while its command runs; a server Tureen started.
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
- **Which kind it is, is kept with each request,** and not with the run: paid, not paid or on a plan, from the row of the host its connection was made with. It stands on the reply's end, a tool's result, a summary's record and a sub-agent's replies, wherever their cost stands. It is kept before the request goes out, so that a reply that was cut off has it too. The mark alone is kept there, and no address.
- **`sentFor` does not serve for this.** It says what the run may be sent for now. Where a host was marked as paid while a run waited, and the person agreed, the new mark takes the place of the old one, also for what was asked before.
- **The run's figures are worked out from those marks as it ends,** and kept on its row, as today. What a host is by then is not read, neither its mark nor its type. So a mark changed tomorrow changes nothing of yesterday.
- **Runs from before** stay as they are, and the upgrade works out none of them again. What their models cost at that time is not kept, `sentFor` may have been replaced in them, and today's prices and marks would be a guess.
- **The chat shows it** where an agent's reply does. To be settled with a picture.
- **Read first:** whether a chat has its model's prices at hand as it answers. If it must ask its host for them, it asks no more often than an agent does.
- **Tests:** a host that says a cost; one with prices; one with neither; one not paid; a host marked as paid and unmarked after its runs; **a host marked as paid while a run waits for an approval,** with requests before and after; a host whose type is changed before the run ends; a run that asks a paid model and one that is not paid; a fallback from one to the other; a summary, a sub-agent and a tool, each on another kind of host than the run; a reply that was stopped; a comparison of two hosts; a reply made again, which was paid twice; the project's sum.
- **Triggers:** `table`, `string`, `page`.

### WP-474. The pages and the last checks

- **`documentation/projects.md`** gets plans, tasks and diagrams. **`planning.md`** says how a session's plan and a project's differ, and when to use which. Its **Not built yet** loses what is built.
- **What an agent can do that works, does one task or reviews** is said in a few lines, and what **May Change Files** holds and does not.
- **The three approvals** are told apart, and what one yes covers is said, with **every time** for whoever wants to see each change.
- **Privacy:** which parts of a project's plans are sent with every request, which a tool or a command can find out, and which are never sent; what a moved session leaves behind, and that its conversation stays; that a project is no wall against an agent whose commands run without a sandbox; and in which installation a command an agent started counts as the person's.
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
| A task is reworded while its run waits in the queue | No model is asked before the person has seen both texts and said yes. The agent is then told the new words | WP-465 |
| A task is marked done or taken out while its run waits in the queue | The run ends in words, and no model is asked | WP-465 |
| A task is reworded while a tool that changes something waits for a yes | It does not run by an old **Allow**. The card shows both texts, and a yes given there is for the new ones | WP-465 |
| An agent reads a task it was never shown, and marks it done in the same reply | The mark is refused until its next reply | WP-466 |
| An agent changes a passage of a document it has not read, and then rewrites it | The change is made, and the rewrite refused | WP-466 |
| A model with a context of 4,096 is to rewrite a document of 64 KiB | It is told from the beginning that it cannot, and why, and gets on by passages | WP-466, WP-467 |
| An unfinished run was given version 5, and sixty more are written | Version 5 can be read until the run ends | WP-465 |
| A reviewer has file tools and a trusted folder | Its tab says that it changes no file, and it can change none until the person turns that on | WP-467, WP-472 |
| A review agent starts, and other tasks are free | It looks at its own task and takes none. A take or a mark is refused | WP-466, WP-467, WP-472 |
| An agent was given only the beginning of a task | It is refused a change of it, and given the whole words. Then it can go on | WP-466 |
| An agent was given only a document's headings | It cannot rewrite the document before it has read the newest version whole | WP-466 |
| A task is reworded while its agent works | It cannot be marked done until the agent was given the new words | WP-465, WP-466 |
| Two windows change one task | The second change is not made, and both texts are shown | WP-465, WP-469 |
| The session that wrote a plan is deleted | The plan, its versions, its tasks and its diagrams stay | WP-465, WP-468 |
| A web page tells an agent to put a command into the project's plan, before any yes in that run | The person sees the text on a card before it is kept | WP-466 |
| The same after a yes, with **once per run** | It is kept as a version that nobody approved, which says its session and that no card showed it. With **every time** it is on a card | WP-466, WP-469 |
| A document has a newer version than the approved one | The page and the window name both. Where the agents at work use different versions, each says which | WP-469, WP-470 |
| A plan is approved, and then its tasks change | The version stays approved, and the window says what changed since | WP-465, WP-469 |
| An approved version has more than fifty after it | It is still there, with its diagrams | WP-465, WP-468 |
| A diagram an approved version shows is removed | That version still shows it as it was | WP-468 |
| A later agent is given a version nobody approved | It is told that sessions wrote it, and that it is not approved | WP-467 |
| Another session changes the plan while an agent works | The agent's prompt stays the same, and its next stale rewrite is refused | WP-466, WP-467 |
| A session is moved to another project after runs that were given a plan | It works on no plan, and no note of the old one is in its next request, also after a summary. The question said that the conversation stays | WP-465, WP-467 |
| A closed draft that works on a plan is moved, or its project deleted | It works on no plan, also when it is opened later | WP-465 |
| A plan has 100 long tasks, and the model a context of 4,096 | The task it holds is there whole, and it can read the others | WP-466, WP-467 |
| Ten runs in a row work on one plan with that model | All the notes of the plan take no more than the bound for the conversation, and the last says how things are now | WP-467 |
| A session was given a long document and is moved | No handle of the session opens it, and `project_plans` does not give it | WP-467 |
| A plan is deleted while an agent waits for the answer to a change of it | It is refused. If the plan is gone all the same, the change makes no plan and reaches no other of that name | WP-465, WP-466 |
| **Project Plans** is off and an agent draws for the project | It is refused | WP-468 |
| A run plans first in a project | It may write the project's plan and tasks, and no file | WP-466 |
| A turn that wrote a version is made again | The version stays the project's | WP-465 |
| A session in no project | It has no tool and no word more than today | WP-466, WP-467 |
| A person edits while an agent writes | Neither text is lost | WP-471 |
| A session's plan is made the project's, and a diagram's name is taken | All of it is copied, or none | WP-465, WP-470 |
| An agent of one project runs `tureen projects plan` for another, and Tureen can tell for which run | It is told nothing of that plan | WP-473 |
| The same, and Tureen knows only that it started the program | It is told of no plan at all | WP-473 |
| The same, and Tureen cannot see that it started the program | It counts as the person's and reads the plan. The user's page says where that is so | WP-473, WP-474 |
| A host is marked as paid after its runs, or no longer | What those runs cost stays as it was | WP-475 |
| A host is marked as paid while a run waits for an approval | What was asked before counts as not paid, and what is asked after as paid | WP-475 |
| A project is deleted | The question names its plans and diagrams, and none is left | WP-465, WP-468 |

## Stop and look

**The first, after WP-470:**

1. **Ask an agent for a plan of the project,** with two diagrams and tasks. Is it clear what your yes covers, and is once enough?
2. **Start a second session that works on it,** on another model. Does it take the right task, and mark it?
3. **Follow both on the project's page.** Can you tell who does what and by which version, who waits for you, and what is next?
4. **Make a list with no document,** and add tasks by hand.
5. **Take an old session's plan** and make it the project's.
6. **Approve the document,** then add a task and have a diagram drawn again. Is it clear what is approved?
7. **Move a session** that works on a plan to another project. Are the words before the move enough?
8. **Look at What Is Sent,** also on a small model. Is it worth its tokens?

**To say then:** are the two kinds of plan told apart well enough? Is **Works On** in the right place? Are three statuses enough, with what is shown beside them?

**The second, after WP-475:**

1. **Edit a plan,** save it, and compare it with the agent's version.
2. **Comment on it with no agent at work,** and start one with the comments.
3. **Start an agent on one task,** and another on the next, each on its own model. Press **Run** in two tabs for one task. Have a third agent review. Does it keep to its task, and is it clear what it may do?
4. **Reword a task while its agent works,** and another while its agent waits in the queue. See what each does.
5. **Reword a task while its agent asks to change a file.** Is the card clear?
6. **Stop an agent halfway,** and start another on its task.
7. **Chat for a while on a priced host and on your own,** and read **Spending**.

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
- **Leaving notes out changes the beginning of a request,** so the first run after a move, after another choice in **Works On**, or where the bound for the conversation is reached, is read from no cache. That is once for each. On a small model it may be every second run, which WP-467 measures.
- **An agent may be asked to read again what it read before,** since what a summary took out counts as seen no more. It costs a call, and no text is overwritten unread.
- **The daemon may not be able to tell for which run a command was started** in each of the three ways a command runs. WP-473 reads that first, and what cannot be told is refused or said.
- **An agent at work goes on by the old words for a moment.** Between the change of a task and its next request it may still change a file that needs no yes. **Stop Agent** is there for whoever does not want that.
- **A reviewer that cannot write may not be able to run the tests,** where they write into the folder. **May Change Files** is there for that, and the second stop asks whether it is the right way round.
- **WP-465, WP-466 and WP-467 have grown** by the reviews. Each is built in two halves for that, WP-466 the tools and their question first, and what counts as seen second.
- **A command on the host from the Flatpak may read every project's plans,** since Tureen cannot tell it from the person's own. The user's page says so, and nothing here mends it.

## Related

- [Development plan](README.md), [step 12](step-12.md) (the steps, and **Plan first**), [step 14](step-14.md) (the plan document, its window and comments), [step 17](step-17.md) (notes), [step 20](step-20.md) (diagrams), [step 22](step-22.md) (the side pane), [step 23](step-23.md) (projects), [step 24](step-24.md) (outside tools).
