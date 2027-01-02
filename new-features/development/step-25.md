# Step 25: plans and task lists for a project

Begun as a plan on 2026-12-30. This page cuts step 25 of the [development plan](README.md) into packages, WP-465 to WP-477, and [WP-516](#wp-516-gtk-422-throughout-tureen), GTK 4.22 throughout Tureen, which the user moved here from [step 28](step-28.md) on 2026-12-31. **In building since 2026-12-31** on branch `step-25`, after [step 24](step-24.md) was merged; each built package has "As built" under its section. The next number is WP-478. Three reviews of the plan were worked in on the same day: [what they changed](#the-reviews-of-this-plan). After them the user added long documents, results of tasks, Markdown files and links between plans, and how much of a plan an agent is sent (decided, 15 to 23). A [fourth](#the-fourth) and a [fifth review](#the-fifth), of those additions, were worked in the same evening.

It follows from [step 23](step-23.md), which gave Tureen projects. A session has a plan today; a project has none.

| Part | What it holds |
| --- | --- |
| [What the user asked for](#what-the-user-asked-for) | The step, in a few lines |
| [Decided on 2026-12-30](#decided-on-2026-12-30) | What the user decided |
| [The reviews of this plan](#the-reviews-of-this-plan) | What a reader found, five times, and where it went |
| [What the source has today](#what-the-source-has-today) | What the packages build on |
| [How it looks](#how-it-looks) | The project's page, the plan's window and the agent's tab, drawn |
| [How it is built](#how-it-is-built) | The lead's proposals, which stand unless the user objects |
| [The packages](#the-packages) | WP-465 to WP-477 and WP-516, in build order |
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
- **Long documents.** "Step 25 currently limits individual plan documents to 64 KiB. Your current Step 25 document is approximately 86 KiB, and Step 26 is approximately 141 KiB. Your own planning workflow already exceeds that limit. I would revisit it or provide a convenient way to divide large development plans into related documents."
- **Files.** "I like the ability to bring existing markdown in, and have Tureen export or mirror to a documentation directory in the repo."
- **Tokens.** "we've increased the size of plans, but it is still good to optimize token usage. Did we bake in strategies to manage this? Being able to get a list of sections in a plan, and retrieve only a particular section maybe good."

## Decided on 2026-12-30

| # | Decided | In the user's words |
| --- | --- | --- |
| 1 | **Project plans are kept in Tureen,** several to a project, and not as files in a folder. | "In tureen." |
| 2 | **Task lists as well as narrative plans, as two halves of one plan:** a document and a task list, and either may be empty. A list alone is a plan with no document. [Two other ways](#how-it-is-built) were weighed. | "similar to what sessions have now"; "Let's use A for question 1" |
| 3 | **Tools offered only in a project's sessions.** Sub-agents and chats only read. A rewrite of a document that another session changed since it was read is refused. | "recommendations good to start" |
| 4 | **Tureen asks once per run** before an agent changes a plan, and the card shows the change. Marking a task's status never asks. Adding a task does. | "use recommendations", twice |
| 5 | **Every agent is told the plans' names and progress.** A session that works on a plan is given the whole of it, and which version the person approved. Point 22 has since changed how much of it. | "use recommendations" |
| 6 | **The person can edit a plan.** | "Yes make editable via simple Markdown editor." |
| 7 | **Diagrams:** Mermaid blocks as today, named diagrams that belong to a project, and both copied with a session's plan that becomes a project's. | "use recommendations" |
| 8 | **The project's page has one part for plans,** high up, and a plan opens in the plan window there is. | "Use recommendation." |
| 9 | **An agent can be started from a plan or a task** in this step. | "Yes." |
| 10 | **Chats record what they cost.** | "Yes" |
| 11 | **The numbers begin at WP-465,** so that step 24 can still grow. | "to allow step-24 a few more packages if necessary" |
| 12 | **A run on a host that is not paid counts as nothing to pay,** on a line of its own in **Spending**. | "For 1, yes." |
| 13 | **No more packages for now.** Points 18 and 26 have since added two, WP-476 and WP-477, and on 2026-12-31 the user moved WP-516 here from step 28. | "No extra packages in this step at this point." |
| 14 | **The points of the three reviews go into these packages.** | "I have some feedback to integrate into that"; "Another set of feedback to refine step-25.md further"; "One more round of feedback for the step-25.md plan" |
| 15 | **A document may have 256 KiB,** a session's plan too. | "Yes write the 4 recommendations into the step-25.md plan." |
| 16 | **An agent can write one section, a task can name its section,** and what an agent may rewrite whole goes by the length of its reply too. | The same |
| 17 | **Each task keeps a short result:** what was done, and what came out otherwise. | "Adding a short result on each task seems like a good idea. Include in step-25." |
| 18 | **Markdown files can be brought in as plans, and a plan saved or mirrored to a folder of the repository** ([WP-476](#wp-476-plans-from-files-and-files-from-plans)). The plan in Tureen stays the original (1). | "Let's bake this into step-25 as well." |
| 19 | **Plans can link to each other.** | "Links between plans would be good. May as well do in step-25" |
| 20 | **The way these pages are written is one way of working, which Tureen should handle well,** and not the only one. So nothing is built on their headings, their numbers or their form. | "These step documents are simply an example of how I've been working, other users will plan and document in other ways, but they are a very good working methodology we can make sure we handle well." |
| 21 | **Three choices of the lead stand:** a result asks nobody, unless the setting is **every time**; a mirror goes from Tureen to the file alone; and it writes the newest version to begin with. WP-476 stays in this step. | "Your three choices are fine. Its ok to keep WP-476 in step-25." |
| 22 | **What an agent is sent of a plan goes by what it is there for, and grows with its context** ([how](#what-an-agent-is-sent)). The aim is neither the fewest tokens nor the most text. No fixed length decides it, an agent can always read more, and the person can choose otherwise. | "we're not optimizing for least tokens, or the opposite of most information, but seeking a nuanced, appropriate balance / synthesis"; "I'm hesitant to make hard limits, but we may need one"; "This is great, bake these recommendations and my choices into step-25.md" |
| 23 | **A session's own plan is sent by the same thinking,** and differs where that helps ([how](#wp-477-a-sessions-own-plan)). | "I think the session plans should work similarly. They could differ it there is situational advantage though." |
| 24 | **The points of the fourth review go in as well.** | "Feedback to integrate into step-25.md related to our recent updates" |
| 25 | **The points of the fifth review go in as well.** | "One more round of feedback for step-25.md" |
| 26 | **A session's own plan is a package of its own,** [WP-477](#wp-477-a-sessions-own-plan), and no longer the third part of WP-467. | "Yes, split the session's own plan into WP-477" |
| 27 | **Larger contexts come first** (2026-12-31). What is built is made best for models with a large context. For small ones what can be done is done, and no more is worried over them. **Made concrete 2027-01-01:** for a small context it is enough that nothing crashes, that nothing the person wrote is lost, and that the agent and the person are told plainly when the plan does not fit. No special forms, no rounds of rewording and no rows of tests beyond that. Trials go mainly by the medium and the frontier model, with one pass of a small one at the end: what it gets wrong is reported and not mended further | "Mostly we optimize for larger context windows as I and most users will use models with much more, we do what we can for the small ones but don't overworry." |

### Decided on 2026-12-31, the open points

The lead's choices where this page is silent, as they stood in [the list of open points](open-points.md). The user read them and left each as it is: "All open decisions look good, I've read them." Numbers 30 and 32 to 34 were answered an hour before, by decision 27 and under [WP-477](#wp-477-a-sessions-own-plan). Where a line says that a later package changes something, it does.

| | Point | Stands as | From |
| --- | --- | --- | --- |
| 1 | **A review can still commit or push by way of a script.** With May Change Files on and commands outside the sandbox, a `git` that a script or `make` runs goes by your command rules | Not held there; held for the git tool, a typed `git`, and in the sandbox | WP-467a2 |
| 2 | **A run that ends because its plan's note has no room** leaves its task in progress with the session, and no run holds it | As any run that ends without marking its task | WP-467a3 |
| 3 | **With no room for the note, the conversation is summarised even with Autocompact off.** For a note that would merely be short, only with it on | As for any request that is too long | WP-467a3 |
| 4 | **A planner with a smaller context than the orchestrator** and no room for the note ends the run | It ends; a smaller orchestrator, or a context that is learned or assumed, never ends one | WP-467a3 |
| 5 | **A section rewritten with a heading of another level** (`# Store` for `## Store`) moves all that follows it, and tasks lose their sections. A small model did it in two of five rewrites | Allowed, and the answer says so. Refusing it is small; a passage could still change a level | WP-466, measured |
| 6 | The list of sections `project_plans` gives marks "for every agent" for every caller | Marked | WP-467a3 |
| 7 | A section too long to rewrite cannot be taken out in one call either | Refused, by the same limit | WP-466b2 |
| 8 | A passage may come with its section, a fifth form beyond the plan's four | Taken | WP-466, measured |
| 9 | A task marked done after its agent was given only the first page of its changed section | Kept as done with "part"; no window shows it yet (WP-469 could) | WP-466b1 |
| 10 | A change of more than 20,000 lines shows two counts and no diff on the card | Counts only; **Open** shows the new text | WP-466a2 |
| 11 | What one run may add: 50 open plans, 100 tasks a plan, 256 KiB a document, and no bound for the run itself | As said | WP-466a2 |
| 12 | The name of **Allow Once** where it covers the run's later changes too | The card says so before the answer | WP-466a2 |
| 13 | Whether a chat in a project has **Read Project Plans** on to begin with | Off | WP-466a1 |
| 14 | The slowest read of a plan takes about 2.5 s here (256 KiB that is nothing but headings) | Left so | WP-466a1 |
| 15 | Versions in use have no bound in number: a run that waits for weeks keeps each it read | No bound | WP-466a1 |
| 16 | After **Do Not Run,** a call that only reads and waited for a role's model still runs | It runs; the dialog's words promise more | WP-465c |
| 17 | An outside server's form in the middle of a call is taken though the task changed | Taken: the call has begun | WP-465c |
| 18 | The question before a run shows its line breaks as marks in a terminal | Left so | WP-465c |
| 19 | **Words a model reads of a plan say "the user" or "the person".** The section's examples for the note say "approved by the person" and "Do what the person asks"; the plan tools and the part of the instructions that names the plans say "the user", and the note's own fence says "it is not the user speaking to you" | The note says "the user" throughout, as those do | WP-467a3 |
| 20 | **Which medium model the measurements use.** You named "Muse glimmer 1.5 30b" on OpenRouter; its list has `meta/muse-glimmer-1.5` and `meta/muse-glimmer-30b` | `meta/muse-glimmer-1.5` was taken for WP-466, and would be for the trial after WP-467a4 | WP-466, measured |
| 21 | A sub-agent that has `project_plans` is told the plans' names too, as "every agent of a project" says | Told; about 100 to 260 tokens in each of its requests | WP-467a1 |
| 22 | A review cannot list branches or the stash with the git tool, which counts `branch` and `stash` as changing whatever their form | Refused, as in a read-only folder today; `git branch` typed into a command works | WP-467a2 |
| 23 | Where no cap is sent for the reply (the setting at 0, or a host that takes none), a document too long to rewrite is caught only by a reply that is cut off | The reply's limit counts as not known | WP-466b2 |
| 24 | The estimate in a chat's window leaves the definition of `project_plans` out, so it is 287 tokens low with **Read Project Plans** on | Left so; **Count Exactly** is right | WP-466a1 |
| 25 | After **Stop**, or a run that ended before it began, the same message is refused again until the tab names the task's newer revision | Refused; the tab that names it is WP-467a5's and WP-472's | WP-465c. **Closed by `23cc37c`** |
| 26 | A review whose task was marked done while one of its calls waited reads "Nothing more is to be done for task 5 unless the user asks for it", though it may go on reviewing | Left so; the news to a run at work (WP-467a5) can word it | WP-465c. **Closed by `23cc37c`** |
| 27 | A small model (`ministral-3b`) stops after a page or two of a long section, and now and then does not mark its task | The call is written out in the note since WP-467a4, and most runs mark it; nothing more is built against it | WP-466 and WP-467a4, tried |
| 28 | The same model rewrote a long section in one sentence where it was asked to change one; "change nothing else" did not hold it | Nothing built against it: a rewrite of a section is what it was allowed | WP-466, measured |
| 29 | The translations of new strings are the builders'; nobody who speaks the 14 languages has read them | As in every step | All of step 25 |
| 31 | **A note names what the task's section refers to, and writes out the call that marks the task,** both beyond the section's table. Measured: 0 of 4 and 6 of 12 right without, 5 of 5 and 11 of 12 with | Built so | WP-467a4, tried |
| 35 | **A project's diagram in a session's own approved plan** is shown at its newest version: a session's approval names the session's diagrams alone. In a project's plan the approved one is kept | As it says; the user, 2027-01-01 | WP-468a, before building |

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

### The fourth

A review of what was added on the evening of 2026-12-30: long documents, what an agent is sent, and files. Its points were read against the source at `3060593`, and all of them hold. What it measured of the pages, the packages, the steps and three of the tools was measured again, with the same result.

| # | What it found | What the source or this page says | Where it went |
| --- | --- | --- | --- |
| 26 | The bound of 256 KiB is nearly reached already, and a bare refusal helps nobody | The page of step 10 has 2,762 bytes left | [WP-465](#wp-465-the-store) |
| 27 | The room for a plan was reckoned from the context alone. Instructions, tools, the conversation and the reply need it too | At a context of 8,192 the set of tools it measured leaves about 420 tokens, and the share is 1,024 | [WP-467](#wp-467-what-agents-are-told) |
| 28 | Fixed shares cut a section that would have fitted | WP-465 takes 3,143 tokens where the share was 3,072, and the whole note, as the review put one together, 3,635 of 4,096 | WP-467 |
| 29 | A section for every agent that does not fit was only a name in a list, and a scenario promised that it is sent | The page contradicted itself | WP-467, [WP-469](#wp-469-the-window-of-a-project-plan) |
| 30 | A long section often has no smaller headings to go by | So have 14 of the 32 packages of steps 25 and 26, each with more than 1,000 tokens | [WP-466](#wp-466-the-agents-tools) |
| 31 | The opening, as it was defined, is empty where a document begins with its title | Both pages do | WP-466 |
| 32 | One changed word changes every section above it | A change in WP-465, of 3,106 tokens, made "The packages" and the whole page count as changed | WP-465, WP-467 |
| 33 | After a summary the newest note can speak of a text that is gone | The newest note alone was to be kept, and it may hold one line | WP-467 |
| 34 | A session's steps have no bound in a note | 50 steps of 500 characters take 6,700 tokens in plain letters, and 25,400 in four-byte ones | [WP-477](#wp-477-a-sessions-own-plan) |
| 35 | Old reads of a plan would seldom be trimmed on a small model | `loop._trim` does nothing without `read_result`, and `trimming.LEAST` is 1,024 tokens | WP-466 |
| 36 | A text's length is not what it takes in a request | This page took 32,739 tokens as a text and 33,069 as a message, with a bound of 32,768 between them | WP-467 |
| 37 | Two headings can be alike, with the same headings above them | Nothing is built yet | WP-465, WP-466 |
| 38 | One place said that a run at work is told of a changed task, and another that none is | So it was | WP-467, WP-469 |
| 39 | An agent that is refused a text it asks for needs another request to have it | Nothing is built yet, and nothing measured | WP-466 |
| 40 | A mirrored file can show an approved document beside tasks from after the approval | So it could, and nothing in the file said so | [WP-476](#wp-476-plans-from-files-and-files-from-plans) |
| 41 | A write that waits can reach another branch | It waits two seconds | WP-476 |
| 42 | A file Tureen wrote can be too long to be brought in again | The tasks, their results and the diagrams come on top of the document | WP-476 |
| 43 | The trial would have compared three ways that send the same | A document as long as this page goes back from **Whole** to **Automatic** at every context | WP-467 |

### The fifth

A review of the page as the fourth left it. Its points were read against the source at `7fc15b4`, and all of them hold. What it measured was reckoned again: one figure of its table for the room was 1,000 tokens too low, and the one below is right.

| # | What it found | What the source or this page says | Where it went |
| --- | --- | --- | --- |
| 44 | The room for a note was an aim and was used as a condition, so runs that fit were refused | At a context of 4,096, with five file tools and the project's, the aim is missed by 518 tokens while 814 are free | [WP-467](#wp-467-what-agents-are-told) |
| 45 | A task can be longer than a note's whole share, and most often stands in the message already | 516 tokens of 512. [WP-472](#wp-472-start-an-agent) writes the task into the message | WP-467 |
| 46 | The own text of a section that has smaller ones, a flat list of headings, and a result can each be too long for one answer | WP-467's own text took 3,600 tokens, 500 headings take 2,500, and a result in four-byte characters 2,000 | [WP-466](#wp-466-the-agents-tools) |
| 47 | A session's document of which the agent saw a part can be replaced or cleared, by `write_plan` and by an answer under **Plan first** | `plan_document.changed` takes a short text and an empty one over 11,000 tokens, and `keep_answer` does not look | [WP-477](#wp-477-a-sessions-own-plan) |
| 48 | A run can be given a part and have no tool to read the rest | **Small Model** has no `read_result`, and `presets.with_document` does not bring it with the plan | WP-477 |
| 49 | The revision does not tell two marks apart | It goes up with the words alone, and this page promised that the second change is refused | [WP-465](#wp-465-the-store), [WP-469](#wp-469-the-window-of-a-project-plan) |
| 50 | A task can be marked done by requirements that have changed since | Nothing was kept of which text of its section the work was done by | WP-465, WP-466, WP-469 |
| 51 | "Version 5 still holds" is not enough where a larger model, another choice or a newly marked section would bring more | The short note went by the document alone | WP-467 |
| 52 | A mirrored file can be longer than what Tureen reads back | `named_diagrams.standing` writes a diagram out at each place it is shown. One of 49,025 bytes shown 175 times makes 8.6 MB, and a document of 256 KiB could show it 15,000 times | [WP-476](#wp-476-plans-from-files-and-files-from-plans) |
| 53 | What was not touched in a file cannot be told once the version it was written from is gone | Only fifty versions are kept | WP-476 |
| 54 | The trial had no plan that is sure to fit, said that short plans are always sent whole, and tried no rule that must be found by a link | A project's plan is sent whole up to 256 tokens at a context of 4,096, and up to 512 at 8,192 | WP-467 |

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
- **The room a note aims at ends where a compact begins,** and not where the context does. The fourth review subtracts from the whole context. But a note that fills it to 80 percent would have the conversation summarised at once. Since the fifth review a run goes past that mark where its task needs it.
- **The trial does not try each task at each length.** With the review's six lengths, eight tasks, four ways and two models that would be 384 runs. What is sent can be told exactly by tests, and the trial is left for what a model makes of it.
- **An agent may put a new plan of its session in place of one it did not see,** where it says so in the call. Without that a small model could never begin a new plan after a long old one. For a project's plan it stays the person's to do, or a larger model's.
- **A mark is held back once for each change of a section,** and not until all of it was read. A small model would else go round in a loop. What it had read is kept with the task.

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
- **Only web addresses are links** in a drawn document (`markdown_view`). A link to a heading, `#goal`, or to a file does nothing.
- **No file is watched.** Tureen looks at a file when it needs it.
- **A session's document is sent again by every later run,** also where nothing changed: `loop._give_plan` looks only whether this run wrote it. The notes of the earlier runs, with their copies, are still sent. Read in the source on 2026-12-30, and not measured.
- **A session's steps** are given to a later run all at once, however long they are (`plan.note_words`), and `update_plan` replaces the whole list. So does `write_plan` with the document, whatever the agent has read of it.
- **Old results are trimmed only where they have a handle** (`agent/trimming.py`), before a summary is made. A page of a stored text is read by its characters (`read_result`), and not by a heading.
- **What an agent wrote** stays in the conversation as the words of its own call.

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

A task, opened in the column or in the list:

```
 ✓ 5  Measure the header                              by Header work
      Section   What changes                                 [Go To]
      Result    The header is 48 px and not 46. Two tests said
                otherwise and were put right.                 [Edit]
```

A mirrored plan, under its name:

```
 Mirrored to docs/plans/release-1.0.md        Written today, 14:05

 The file was changed outside Tureen.
 [Compare]  [Take It In]  [Write Over It]  [Stop Mirroring]
```

In an agent's tab, at the top of the **Plan** panel:

```
 Works on     Release 1.0  ▾
              Task 5, 4 of 12 done               [Open]
 Is sent      Automatic  ▾           About 1,400 tokens
 ────────────────────────────────────
 This session's plan, as today
```

## How it is built

The lead's proposals.

| | Matter | Proposed | Why |
| --- | --- | --- | --- |
| a | What a plan is | A name no other plan of the project has, case aside; a document with versions; a task list. Either half may be empty | Decided (2). A session then works on one thing, as it has one plan of its own today |
| b | What it is called | **Project plan** wherever both kinds can be meant, and **this session's plan** for the other | Two things called "the plan" would mislead a person and a model |
| c | A task | A number never used again in its plan, a text with a revision, a status (pending, in progress, done), a place in the list, the section it belongs to, a result, the session that took it last and the run that holds it | A number stays right while the list changes |
| d | How agents change tasks | One or more named changes in a call: a status, a text, a section, a place, a result, a new task, one taken out. All of them or none, but for [a result that is refused](#wp-466-the-agents-tools) | A whole list sent by two sessions loses work |
| e | A task another run holds | Refused while that run is unfinished. Else it can be taken over. A task is held from the moment **Run** is pressed ([the hold](#wp-465-the-store)) | Two agents should not do one task, and a mark made by the agent comes too late |
| f | How it differs from a session's steps | A task is what is to be done, and stays. Steps are how one run does it, and are the session's own | Small steps would fill the project's list |
| g | A turn made again | The project's versions and tasks stay as they are | Another session may have built on them. **Restore This Version** is the way back |
| h | When the writer goes | Versions, tasks and diagrams stay when the session is deleted. They go with the project | They are the project's |
| i | Approval | **Approve Document Version,** by the person alone. It is of one version of the document, with its diagrams as they were. It stops nothing, agents are told of it, and no later version takes it away ([three approvals](#three-approvals)) | The gate before work is **Plan first**, which stays the session's |
| j | The person's own edit | A version like any other, marked **by you**. It is not approved by being saved | The rest of the text may be an agent's |
| k | While a run plans first | An agent may write project plans and tasks, with the same question | The agent changes no file by it, and planning a project is planning. The file of a mirrored plan is [Tureen's to write](#wp-476-plans-from-files-and-files-from-plans) |
| l | What makes a change stale | For a document or a diagram, a newer version than the one this agent last read whole or wrote, in this run or the session's earlier ones. For one section of a document, another text of that section than it last read whole or wrote. For a task, other words than it was last shown whole ([what counts as seen](#wp-466-the-agents-tools)) | As `write` treats a file since WP-440 |
| m | How a plan ends | **Mark as Finished,** by the person. It is then under **Finished**, and agents are not told of it unless they ask | It keeps the prompt short |
| n | A session's link | A session works on one project plan or on none, chosen by the person in the tab. Moved to another project, it works on none, and is sent nothing more of the old one | A plan is one project's |
| o | Who may read and change plans | The window and the agents of the project's sessions do both. A command the person typed reads all, and one an agent started those of its own project, as far as Tureen can tell the two apart (WP-473). An outside MCP client is told of none | As with projects, but a plan says more than a name does |
| p | The bounds | 256 KiB and 50 versions a document, a session's too; 100 tasks of 500 characters, each with a result of 2,000; 50 plans that are not finished | A plan such as this one must fit ([a long document](#a-long-document)). What a model is given of it has [a bound of its own](#wp-467-what-agents-are-told) |
| q | A plan's identity | An id that is never used again. A yes, a hold, a note and a call go by it, and never by the name | A deleted plan's name may be used again |
| r | What a run is for | One of three, kept with the run and the session: to work on the plan, to do one task, or to review one ([what it is told](#wp-467-what-agents-are-told)) | A reviewer that is told what a worker is told begins to work |
| s | A task's section | A task may name one heading of its plan's document. Whoever does or reviews the task is given that section whole, where it fits | 500 characters name the work. The section says how it is to be done |
| t | A task's result | A short text the agent that did it leaves as it marks it done, or the person writes. It is no part of the approval | Notes on what was built would else go into the document, make it several times as long, and leave a new version unapproved each time |
| u | Writing a long document | A section at a time, by its heading, beside the whole and the passage | A long one fits in no reply |
| v | A plan's number | Each plan has a number never used again in its project. `plan:3` in a document is a link to it | A name can change, and a small model can write a number |
| w | Plans and files | A plan in Tureen is the original, and a file is a copy. What Tureen did not write is never written over unasked | Two originals drift apart, and nobody could say which one is approved |
| x | What an agent is sent unasked | By what its run is for: the document, or its task's section with what every agent needs. A list of the sections in any case where the document is not whole there | An agent with too little misses what it did not know of. One with too much pays for it in every request |
| y | Sections for every agent | The person can mark sections that hold for all work, such as shared rules. Whoever does or reviews a task is given them too | A task's section alone does not say what holds for all of them |
| z | How long "short enough" is | Half of a note's own share, so a sixteenth of the context by default, and no more than there is room for. It is a guide for what is sent unasked, and refuses nothing | A fixed figure is too much for a small model and too little for a large one |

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
| A task is marked, or gets a result | Nothing changes. Neither is part of the approval |
| A task is added, taken out, reworded or given another section | It is allowed, and the window and the page say so: "Since then: 2 tasks added, 1 reworded" |
| Fifty more versions are written | Version 5 and its diagrams are kept, whatever their age |
| Another version is approved | That one alone. A plan has one approved version, and the person can take it back |

### A long document

Why the bound is 256 KiB, and what else a long document needs. Measured on 2026-12-30 with the pages of this plan, as one example of long planning.

**Why it was 64 KiB:** the lead chose the figure for a session's plan on 2026-12-25 ([WP-330](step-14.md#wp-330-the-plan-document-and-its-tool)), and no reason was written down. Nothing in the source rests on it.

| What | Measured |
| --- | --- |
| The pages of steps 2 to 26 | 21 of 25 are over 64 KiB. The longest has 253 KiB |
| How they grow while they are built | From the last version before the build to today, seven pages became two to nearly four times as long, by packages that were added and by notes on what was built |
| The length of one package on this page and the next | 1 to 22 KiB |
| Two versions compared | About 10 ms, for a page of 253 KiB too |
| A whole page in one reply | The automatic cap is 32,768 tokens, about 125 KiB. [Step 26](step-26.md) is about 37,000 tokens |
| A whole page given to a model | At most what it reads of one result: 64 KiB at a context of 131,072, and never more than 128 KiB by itself |
| Drawing one in the window | Not measured. [WP-469](#wp-469-the-window-of-a-project-plan) does |

**So a higher bound lets Tureen keep such a plan, and an agent works on it in parts:**

- it reads a part by its heading, and writes one the same way;
- a task leads to its section, so that an agent that does one task need not look for it;
- what was built goes into the results of the tasks, and the document stays the plan;
- where the work is really several pieces of work, each is a plan, and they link to each other.

**What is approved, compared or refused as stale stays one document.** That is why a plan has not several.

### What an agent is sent

The aim is that an agent has what its work needs, and knows of the rest (decided, 22).

**What it costs,** on this page as it was on the evening of 2026-12-30, reckoned at 3.9 bytes a token:

| What is sent | About |
| --- | --- |
| The whole document | 29,700 tokens |
| The list of its 33 sections, with their lengths | 280 |
| One package, the middle one and the longest | 920 and 3,000 |
| "The packages", with all that is in it | 16,800 |

What is sent as a run begins is in each of its requests. Most of it is read from the cache, and all of it takes room.

**What is sent unasked,** within [the room for a note](#wp-467-what-agents-are-told):

| The run is to | It is sent |
| --- | --- |
| Work on the plan | The document whole, where it takes at most half of a note's share. Else its opening, the sections for every agent, and the list |
| Do one task, or review one | The section of the task, the sections for every agent, and the list. For a review the result too. Never the whole document unasked, however large the context |

| The model's context | The document is sent whole up to |
| --- | --- |
| 4,096 tokens | 256 tokens |
| 32,768 | 2,048 |
| 131,072 | 8,192 |
| 262,144 and more | 16,384 |

- **What else is in the request counts too.** Where instructions, tools and the conversation leave less room than that, less is sent ([the room for a note](#wp-467-what-agents-are-told)).
- **It is a guide and no wall.** An agent can read every section, and the whole, whenever it wants. The one firm limit is the one there is today: what a model reads of one result, an eighth of its context.
- **The person can choose otherwise** for a session: **Automatic**, **Whole** or **Sections**.
- **Most plans will be whole on a model of some size.** The two that are in the user's store have about 400 and 1,200 tokens. As plans of a project they would be sent whole from a context of 6,400 and of 19,200 on. The guide is there for plans such as this one.
- **Nothing is sent twice** while it still stands in the conversation, and what was read long ago can be [left out](#wp-466-the-agents-tools) before a summary is made.

### In every package

- **Nothing changes for a session in no project,** neither what it is sent nor which tools it has. Chats' costs are the one exception.
- **A session's plan stays as it is:** its tools, its panel, its window and its approval. Two things change: its bound grows to 256 KiB (WP-465), and it is [sent once and by sections](#wp-477-a-sessions-own-plan) (WP-477).
- **What is held, bound or refused is the daemon's to say,** in the transaction of the change. The window only shows it.
- **What an agent wrote is shown as text,** cleaned as outside text, and never as markup outside the document.
- **New strings go into all 14 catalogues.**

### Weighed and not proposed

- **Plans and task lists as two things,** linked. One list could serve several plans, but there would be two names, two links and two things to delete, which can drift apart. Decided against (2).
- **One task list for the project,** each task naming its plan, as an issue tracker has it. It grows long, for the person and for small models. Decided against (2). What it is good for, everything still to do in one view, can be had [later](#later-perhaps).
- **Plans as files in the main folder.** A project may have no folder, a run that plans first may write no file, and each write would ask. Decided against (1). [WP-476](#wp-476-plans-from-files-and-files-from-plans) keeps a copy there instead.
- **A file and a plan that follow each other by themselves.** A branch that is switched changes the file, and an agent's command can. Tureen would have to guess which of two texts is meant. So a change in the file is taken in by the person's word.
- **Several documents in one plan.** An approval, a comparison, a version in use and a stale change would each be of a set of documents. Plans that link to each other need none of that.
- **What was built, written into the document.** Nothing forbids it, and some will want it. But the document grows with it, and each note is a version nobody approved. So agents are told to use the result.
- **One fixed length up to which a plan is sent whole,** such as 4,000 tokens. It is half of a small context, and a two hundred and fiftieth of a large one.
- **The size of the context alone.** A large model would be sent all of this page to do one task of it.
- **A list alone, and the agent reads what it wants.** It costs least. But a small model may not look, and would work without what it was not told of.
- **A summary of the plan, made by a model.** It costs a request with each version, and can drift from the text that was approved. The list of the sections does the same work.
- **Sections found by their meaning,** with a model for embeddings. Headings, the section a task names, the marked ones and the links say what belongs together, and cost nothing.
- **Boxes in the document,** `- [ ]`, as the task list. It would be one text and no table. But a task could not name its session, a model that rewrites the document could lose the marks, and a list would need a document. The user asked for lists as sessions have them.
- **`write_plan` and `update_plan` with a place to write to.** One word left out would write the wrong plan, and the two differ in what they ask.
- **A plan that starts agents by itself.** See [Later, perhaps](#later-perhaps).

## The packages

**Built in two parts, with [step 29](step-29.md) between them** (the user's word, 2027-01-01). The first part ends with WP-473 and the pages of what is built, WP-474a. Then it is merged. Step 29 puts the source in a better order and changes nothing a person sees. Then come WP-476, WP-475, WP-516 and WP-474b, on a branch of their own, before step 26. Their sections name today's files, and [WP-576](step-29.md#wp-576-what-came-of-it) puts that right before they begin.

In build order:

| Package | What | Size |
| --- | --- | --- |
| [WP-465](#wp-465-the-store) | Plans, versions, tasks with their sections and results, holds, approvals and links in the store, with their calls; the bound of 256 KiB, and the list of a text's sections | L, in two halves |
| [WP-466](#wp-466-the-agents-tools) | Three tools, a document read and written by sections, the question before a change and what one yes covers, and the refusal of a stale change | L, in two halves |
| [WP-467](#wp-467-what-agents-are-told) | What agents are told, by what the run is for and within the room there is; the plan a session works on; and what is left behind by a move | L, in two halves |
| [WP-477](#wp-477-a-sessions-own-plan) | A session's own plan: sent once, by its opening and its sections where it is long, and nothing replaced that the agent did not see | L |
| [WP-468](#wp-468-a-projects-diagrams) | Named diagrams that belong to a project, and a fourth tool that draws them | L, in two halves |
| [WP-469](#wp-469-the-window-of-a-project-plan) | The plan window for a project's plan, with its tasks, and no session needed | L, in three parts |
| [WP-470](#wp-470-plans-on-the-projects-page) | **Plans** and **Diagrams** on the project's page, and **Make Project Plan** | M |
| | **[Stop and look, the first](#stop-and-look)** | |
| [WP-471](#wp-471-the-editor-and-comments) | The Markdown editor, and comments that can start an agent | M |
| [WP-472](#wp-472-start-an-agent) | **Start Agent**, from a plan or from one task, and **Start a Review Agent** | M |
| [WP-473](#wp-473-the-command) | Plans and tasks read from a terminal, and by an agent's command only its own project's | M |
| | **[Stop and look, the second](#stop-and-look)**, its points 1 to 6 | |
| [WP-474](#wp-474-the-pages-and-the-last-checks), part a | The user's pages and the last checks for what is built so far | S |
| | **The first part is merged. [Step 29](step-29.md) is built here** | |
| [WP-476](#wp-476-plans-from-files-and-files-from-plans) | Markdown files brought in as plans, tasks made from headings, and plans mirrored to a folder | L, in two halves |
| [WP-475](#wp-475-what-chats-cost) | Chats, comparisons and model conversations record what they cost | M |
| [WP-516](#wp-516-gtk-422-throughout-tureen) | GTK 4.22 throughout Tureen, moved here from step 28: the minimum with a native GNOME 50 job, then the survey and the contained upgrades | L, in two halves |
| | **[Stop and look, the second](#stop-and-look)**, its points 7 to 11 | |
| [WP-474](#wp-474-the-pages-and-the-last-checks), part b | The pages and the last checks for the rest | S |

**What needs what.** All but WP-475 and WP-516 need WP-465. WP-516 needs nothing here: it comes after WP-475 so that its survey has step 25's new windows before it. WP-467 needs WP-466, and WP-477 needs WP-467. Nothing waits for WP-477, but the first stop looks at it. WP-469 needs WP-468, to draw a project's diagrams. WP-470 needs WP-469. WP-471 and WP-472 need WP-469 and WP-467, and WP-472 puts **Start Agent** on the page of WP-470. WP-476 needs WP-470 and WP-471. WP-475 needs nothing here. It needs [WP-447](step-23.md#the-packages) of step 23, and may be built at any time after it.

**From step 24:** WP-450 (braces that stay as written) and WP-461 (questions that say what they ask) change what WP-466 builds on, so they are read first.

**The branch** is the user's to make.

**Rules for every package**

- **A sentence of the user's pages that a package makes false is put right in that package.** WP-474 reads the pages whole.
- **Nothing changes for a session in no project,** neither what it is sent nor which tools it has, and a session's own plan stays as it is but for what a package's section says. An old test that shows otherwise is a finding, not a test to change.
- **What an agent wrote is an outside party's words:** a plan's name, a task's text, a result.
- The rules for builders are the [agent brief](agent-brief.md)'s, and since 2026-12-31 no longer a file under `/var/tmp/tureen-step25/`.
- Tests are run as [How the tests are run](README.md#how-the-tests-are-run-since-2026-12-24) has it.

### WP-465. The store

**It is built in two halves,** as WP-445 of step 23 was: first plans, versions, approvals, links and the bound (465a), then tasks with their sections and results, holds and the copy from a session (465b).

- **The next free schema,** 64 once [WP-447](step-23.md#wp-447-a-cost-that-is-not-known-is-never-zero) of step 23 has taken 63:
  - `project_plans`: id, project, number, name, the headings of the sections for every agent, when made, changed and finished, and the approval or none: the version, when, the version of each diagram it shows, and the revision of each task there was.
  - `project_plan_versions`: plan, version, time, size, text, who wrote it (an agent, the person, copied from a session, or read from a file, with the file's name), the session and run it came from, whether the person saw it on a card first, and which plans it links to.
  - `project_tasks`: plan, number, place, text, section, revision, status, the number of its state, result (its text, who wrote it, when, in which session and run, and for which revision), what it was done by, when and by whom last changed, the session that took it last, the run that holds it, and when it was taken out.
  - `plan_id` for sessions and drafts, null for none; for a draft also the task it was opened for, with its revision; and how the plan is sent, **Automatic**, **Whole** or **Sections**. All of them keep what the work is for (proposal r). A run keeps the plan, the task and what it is for as it began, as it keeps its project: over a restart, a summary and a wait for the person.
- **What goes with what:** a plan with its project, its versions and tasks with the plan. A session or run that is deleted leaves its mark empty and takes nothing with it.
- **A session's plan is of its own project.** Moving the session clears the link, in the same transaction. **So it is with a draft, a closed one too,** which is the fault WP-446 mends for instructions.
- **A document has at most 256 KiB,** a session's too, by one constant. A named diagram's source borrows that constant today (`diagram_store`); it gets its own and stays at 64 KiB. A longer document is refused with both figures and with the way on: some of its sections as a plan of their own, linked from this one. The definitions of `write_plan` and `write_project_plan` name no figure, so that no model takes it for a length to reach.
- **An approval** goes by the rules under [three approvals](#three-approvals). The approved version is never removed as the oldest.
- **A version in use is not removed either:** one that an unfinished run was given in its note, or has read since, a run that waits for the person among them. It can so be read in pages to its end, whatever others write. So it is with the version last written to a mirrored file ([WP-476](#wp-476-plans-from-files-and-files-from-plans)). As the run ends the usual fifty hold again, with the next version written.
- **A task's revision** goes up when it is reworded, taken out or brought back, and not when it is marked, moved or held. Every change names the revision it was made from, and is refused where there is a newer one, with the words as they are now. A new place is given as "after task 5", so that two moves can both stand.
- **Three things of a task are kept apart:**

| | It changes with | It is there to tell |
| --- | --- | --- |
| Its revision | The words, the section, taking out and bringing back | Whether an agent knows the task as it is |
| The number of its state | Each mark and each result | Whether two changes crossed |
| What it was done by | The mark **done**, or a result | Which requirements the work met |

- **A mark or a result names the state it was made from** beside the revision. Where there is a newer state it is refused, with the state as it is now and who made it so. One that asks for what is there already is no conflict. So of two windows that mark one task done and to do, the second is told of the first. A model gives no number here either: Tureen knows which state it was last shown.
- **What a task was done by** is the version of the document, the text of the task's section by its hash, and whether the agent had all of that text, a part, or none. For the person's mark it is the newest version. Where the section has changed since, the task says so: "Done by version 5. Its section has changed since." The window shows it, `project_plans` gives it, and a review is told.
- **A task's section** is a heading of the plan's document, kept by its words, and by those of the headings above it where two are alike. Another section is another task: the revision goes up. Where the newest version has no such heading, the task says so, and whoever wrote that version is told at once which tasks it left without one.
- **A section for every agent** is kept as a task's section is, by its heading, and where that is gone it is said in the same way. The person marks it, and no agent does. The mark is no part of the approval.
- **The list of a text's sections** is worked out by one module without widgets, for a project's plan, a session's and any stored text: each heading with its level, about how many tokens it has with all that is in it, and the smaller headings below it. It tells headings as `plan_compare.blocks` does.
- **Each section has two texts,** and both come from the same reading of the document:

| Text | What it is for |
| --- | --- |
| Its own, up to the next heading of any size | To say what changed |
| All of it, with the smaller sections in it | To read it, to replace it, and to see whether it changed since it was read |

So a word changed in a small section makes a rewrite of the larger one stale, and counts as a change of the small one alone.
- **Two headings with the same words and the same ones above them** each get a name in the list, `#tests` and `#tests-1`, as links have it. Such a name holds for the version it was listed in. In a newer version it is taken only where the section has the same text, and else refused. A task's section and a mark that can no longer be told apart are lost, and that is said.
- **A task's result** has at most 2,000 characters, and a task has one. A later one takes its place, and names the one it was made from, as every change does. It raises no revision and touches no approval. It stays when the task is opened again or reworded, and then says that it is from before.
- **A plan's number** is given as the plan is made, and never again in that project.
- **A link to a plan** is `plan:3`, or `plan:3#the-store` for a heading of it, as any link in Markdown: `[the store](plan:3#the-store)`. It means a plan of the same project and can name no other. The plans a version links to are kept with it, so that a plan can say which others lead to it. A link that leads nowhere is no reason to refuse a version.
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
- **The text of its section is not the task's words.** Where that changes, nothing is asked and nothing is held back: a run that waited in the queue begins with the section as it is then, and a run at work is given the new text with its next request, whole or as far as it fits. A corrected word in a long section would else stop every agent that works by it. Only the mark **done** looks at it once more ([WP-466](#wp-466-the-agents-tools)).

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
| Other plans link to it, or it is mirrored to a file | The question names them. The links stay as words, and the file stays where it is |
| A session that works on it moves to another project | The link goes. The run under way keeps the plan to its end |
| It is marked finished while an agent works | Allowed. The question names who is at work, and who waits in the queue and will not begin. The run at work may still mark the tasks it holds. No agent takes another task, adds one or writes a version until the person chooses **Reopen** |
| It is deleted, and its name is used again | The new plan has another id. No hold, yes, note or waiting change of the old one reaches it |

- **Tests:** the upgrade from a store with sessions and plans; a name taken, case aside; two writers of one passage; a version of a session deleted since; a number after a task was taken out; a session moved while it works on a plan; a draft that becomes a session; the tests of WP-446 again, with a closed draft that works on a plan; fifty versions and more after an approved one; two runs sent for one task at the same moment; a hold through each row of its table, a killed daemon among them; each row of what changed in the queue, for a task, for a plan and for a review; the question answered both ways, and left over a restart; each row of what waits for an answer, with a task reworded, marked done and taken out; an **Allow** sent as the task changes; a call that needed no yes beside one that did; a sub-agent's call; sixty versions written while a run reads an old one in parts, and after it ended; each kind of task change from an old revision; two marks of one state, that differ and that agree, by two windows, by a window and an agent, and as a run begins; what a task was done by, with the section unchanged, changed, gone, and never given; a version last written to a file, with sixty after it; each row of the deletion's table; a copy that fails at each of its parts; the project deleted, and refused while a run is unfinished; each caller refused what it may not do; a document of just 256 KiB and one byte more, a session's and a project's, and a diagram of just 64 KiB; a section reworded, taken out and named twice, with other headings above and with the same; two such sections that change places; a word changed in a small section, and what counts as changed above it; a result written, replaced from an old one, kept over a rewording, and too long; a number after a plan was deleted; a link to a plan of another project, to one deleted and to the plan itself.
- **Triggers:** `table`, `call`, `module`, `string`.

**As built, the first half (WP-465a, 2026-12-31, `6fda1f1`).** Reviewed by the lead, and afresh by a reviewer that saw the diff and this section and ran no tests; six of its points were mended before the commit.

- **Corrected on 2026-12-31: the schema is 65,** not 64, which [WP-463](step-24.md#wp-463-trust-a-tool-as-read-only-in-chats) of step 24 took. Each part of this package has a migration of its own, 65, 66 and 67, since one that is committed is not changed.
- **Cut in three by the lead, not two** (2026-12-31): the plans (465a, built), the tasks in the store with the copy of a session's plan (465b), and what happens in a run's life: which task a draft, a session and a run are for, the hold as **Run** is pressed, the look as a queued run begins and the look as the person answers (465c). The app works after each.
- **The copy of a session's plan is built without its diagrams in this package,** and [WP-468](#wp-468-a-projects-diagrams), which makes a project's diagrams, adds them to the same transaction. Nothing a person can reach uses the copy before [WP-470](#wp-470-plans-on-the-projects-page).
- **What is there:** `project_plans` and `project_plan_versions` (`src/project_plan_store.py`); `plan_id` and `plan_sent` on `sessions` and `drafts`, `plan_id` on `runs`, and `projects.next_plan`, the number the next plan gets; `src/plan_sections.py`, the list of a text's sections; nine calls, `projectPlans/list`, `get`, `put`, `delete`, `version`, `write`, `restore`, `approve` and `takeBack` (`src/engine/project_plans.py`), the window's alone, and the notice `notifications/projectPlans/list_changed`, told to windows alone. `sessions/update` and `drafts/save` take `planId` and `planSent` from a window alone.
- **The versions kept** are the newest fifty by number, and besides them the approved one and those a caller names as in use. A session's own document keeps fifty in all, as it did.
- **A section kept by its heading** is found again, gone, or lost. Of two headings with the same words and the same ones above, one is found only while there are as many as there were and the one in its place has the text it had; reworded, taken out or with their places changed, both are lost. One whose words stand under other headings too is told apart by those, and is gone when it is taken out.
- **Both patterns that read a heading's marks and a text's links are linear.** As first built, 256 KiB of blanks after `](` took about two minutes and of underscores in a heading about twenty; they take a tenth of a second now, and a test holds a bound.
- **A command an agent started is told of no plan:** `planId` and `planSent` are left out of a session and a draft for it, as `counts.plans` is of a project.
- **Settled where this section was silent:** a finished plan can be worked on, approved and written by the person, and refuses only an agent's version; an archived project takes no new plan, and those it has can be changed; a text the same as the newest makes no version, whoever writes it; `planSent` is `automatic` where there is no plan, and for another plan than the session had unless the call says otherwise; a draft saved without `planId` keeps its plan while it stays in its project.
- **Open, for later packages:** undoing a move does not bring the plan back; the tab of WP-467 must have saved a draft's plan before it sends, since the session takes it from the stored draft, and `drafts._store` in the window catches only a project that is gone; after the window attaches again nothing tells `project-plans` by itself; `projectPlans/get` does not yet name the runs at work, which the window of WP-469 shows.

**As built, the second part (WP-465b, 2026-12-31, `905b9d1`).** Reviewed by the lead, and afresh by a reviewer that saw the diff, this section and the brief and ran no tests; it found nothing of weight, and seven small points of the source and four of the tests were mended before the commit.

- **Schema 66:** `project_tasks` and `project_plans.next_task`, the number the next task gets (`src/project_task_store.py`, `ProjectTaskDatabase`, the engine's `project_task_store`). Two calls more, the window's alone, with the plans' notice: `projectPlans/changeTasks` and `projectPlans/copySession`. A plan that is read has its `tasks`, those taken out (`tasksOut`), `taskCounts` and, with an approval, how many tasks were added, taken out, reworded or given another section `since`; a version written or restored says which tasks it left without their section (`tasksLeft`).
- **Nothing of a run's life is in this part:** no column on `sessions`, `drafts` or `runs`, and a run's start, the queue and the answers are as they were. The two functions the third part calls are built and proved on the store: `hold`, which takes one task for a run in the transaction that stores the run, and `hold_again`, which gives a session's next run what the session had in progress.
- **A call's changes** are kept all or not at all, at most 200 in one call. A task is named once in a call. One that asks for what is there already writes nothing and is no conflict. Several tasks put after one stand in the order of the call, a chain of them too.
- **The number of a task's state** goes up with each mark and each result, and with an agent's mark **in progress** on a task its run does not hold yet, which takes it. The hold Tureen takes as a run is stored changes neither number.
- **A result says it is from before** once the task was opened again, reworded or given another section, and not when it was taken out and brought back, which an approval counts as no change either. A result given in the change that rewords or reopens the task is for the task as that change makes it.
- **What a task was done by** says of its section: the same, changed, gone, lost, or never given, where who did it had none of its text or the version it was done by had no such section. A task with no section says nothing of one.
- **Whoever writes a version is told** only of tasks whose section the version before still had, so that a section long gone is not said again with every version.
- **Settled where this section was silent:**
  - a task that was taken out takes only being brought back, and keeps its place meanwhile;
  - an empty result takes the result away;
  - the person's mark **in progress** on a free task clears the session that took it last, so that no session takes it back;
  - the holder's mark as to do gives the task back, and a done one stays held until the run ends;
  - a step of a session's plan that was done becomes a task done by nothing given, and one in progress is the session's, which has it back with its next run;
  - the session's own approval is not copied, and the session works on the new plan as **Automatic**.
- **An agent may reword, move, give another section to or take out a task that another run holds;** only its mark and its result are refused while that run is unfinished. Proposal e speaks of taking a task, and "by somebody else" under the hold allows it. [WP-466](#wp-466-the-agents-tools) says what its tool lets through.
- **An agent's mark in progress may name no revision,** for a task its run was never shown: it is taken unless the task is done, taken out or held. Where the run was shown the task, WP-466 passes the revision it was last shown, and the store refuses a newer one.
- **The store cleans no text.** The window's calls clean a task's words and a result as a step of a session's plan is cleaned (`agent.plan.cleaned`); WP-466 must do so for an agent's.
- **Open, for later packages:**
  - the tasks taken out have no bound, as they are kept until the plan is deleted: an agent that adds and takes out for long makes a plan slow to read, so WP-466 should bound what one run may add;
  - each task's row keeps its section's heading, however long that is;
  - `TaskHeld` and `TaskDone` have no words for a person yet (the third part adds them);
  - no notice tells a window that a hold changed as a run begins, waits or ends (the third part);
  - nobody who speaks the 14 languages has read the nine new strings.

**As built, the third part (WP-465c, 2026-12-31, `86fb2c4`).** Reviewed by the lead, and afresh by a reviewer that saw the diff, this section and the brief and ran no tests. It found one hole in the guard and six smaller points; the builder's own new tests found another fault. All were mended before the commit.

- **Schema 67** (`src/plan_work_store.py`): what a session and a draft with no session are for (`plan_purpose`, one of the plan, a task or a review, and `plan_task`), for a draft also the task's revision and its words as it was opened; `runs.plan_purpose` and `runs.plan_task`, kept as the run began; and `run_plan_tasks`, what a run goes by of each task it holds or reviews: the words, the section, whether it was done, at a revision, and which of that its agent was last told. A task keeps no older words, so the run keeps them, for both texts to be shown.
- **Only an agent's session or draft is for a task.** A chat can work on a plan as a whole. `sessions/update` and `drafts/save` take `planWork` (`{for, task, revision}`) from a window alone.
- **As Run is pressed** the run holds its task in the transaction that stores it, or is not stored: another run holds the task, or it is done, taken out or reworded since the revision the send goes by. That is the draft's for a first message, what the tab names with a later one (`planTaskRevision` in the message's metadata, a window's alone), and else what the session's last run went by. A review holds nothing and is refused only where its task was taken out. A run that is rejected as it is stored, as for a model not allowed, takes no task. A compact keeps the plan alone.
- **As a queued run begins** (`engine/plan_work.begin`, before the run's kind is called, so before a host or a model is asked anything) every row of the table holds; the look and Tureen's mark in progress are one transaction. The question is a question of the run and is left over a restart. A run that ends there ends as failed, in words, and its message stays in the session as any failed run's does.
- **A higher revision with the same words and section is no news** (the lead's reading, where this section was silent): a task taken out and brought back, or reworded and put back. A task given another section asks as a rewording does, and the question names both sections.
- **As the person answers,** an answer that would let a call change something is looked at in the transaction that stores it. A call counts as changing by the executor's classes: a write (a file, a note, an outside tool not marked as reading), a paid call, a command unless it is let through unasked, and whatever its risk says besides; a call whose role has no model yet counts too. Reading and reaching the network do not, and neither does `notify`.
- **The answer does not name the revision its card showed, as this section said.** The daemon compares the task with what the run goes by, which only an answer, the run's own agent or the look as it begins moves on. Every case the sentence refuses is refused. More is refused than it says: a task that changed while the run was at work, before the card was made, since the agent asked for the call without the new words; that ends once [WP-467](#wp-467-what-agents-are-told) tells the agent and says so to the store (`project_task_store.follow`). Only the second answer names what the person was shown (`tasksAgreed`).
- **The order of two questions for one answer:** the hosts' ([WP-445](step-23.md)) first, then the task's. Closing the second with neither button leaves the run waiting.
- **Do Not Run** turns each Allow of the answer into a no, and the changing calls of that round that had not run yet are not run either, also where they needed no yes (a call allowed without asking has run before a card is shown, so this is a call that waits behind a limit or a role's question). **Allow for This Run** and **Always Allow** leave no rule and no yes behind then. The agent reads that the call was not made, the task as it is now as one line of JSON between two lines of Tureen's, marked as the plan's text and not the user's word, and what follows: to go by the task as it is now, or that nothing more is to be done for it.
- **A terminal's answer** to such a question is refused in words and the command waits for the window; the question before a run begins it can answer.
- **A run an outside client started and asks its own user for** is not looked at, as its hosts are not since WP-445; its sessions are in no project.
- **A connection an agent's own command made** is told nothing of a task: what names one in an event, a question or an answer is under one key (`events.PLAN_TASK`) and left out for it, a result of a call that was not run has other words for it, also in `sessions/context`, and its code is the plain `rejected`. It can still tell that a run asks whether to begin, by that question's own options.
- **A window is told** (`notifications/projectPlans/list_changed`) as a run takes a task, begins and ends.
- **Open, for the user:**
  - **Decided by the user on 2026-12-31: a later message in a session whose task is done is let through,** where the session has already had a run that began to work on that task, whoever marked it done. That run is stored for the plan as a whole (`plan`, not `task`), holds no task, and its agent is told that the task is done. A task that was done before the session's first run on it began is still refused, and so is one whose earlier run was stopped before it began. A task that is reworded, taken out or held by another run asks or refuses as said above, and the look as a queued run begins is as it was. As first built the message was refused, as this section's table says for Run, also where the session's own agent had marked the task done a moment before. The same rule stands in [step 27](step-27.md#wp-511-message-queuing-in-chats-and-agents), under "A project's task". **Built as WP-465d** (`15125fe`), see below.
  - **After Stop, or a run that ended before it began,** the same message is refused again until the tab names the newer revision.
  - An outside server's own form in the middle of a call is taken as it is: the call has begun, and accepting the form is no Allow.
  - After **Do Not Run,** a call that only reads and waited for a role's model still runs once the model is chosen. The dialog's words promise more than that.
  - A review whose task was marked done while one of its calls waited reads "Nothing more is to be done for task 5 unless the user asks for it", though it may go on reviewing; WP-467 words what a reviewer is told.
  - The question before a run begins shows its line breaks as marks in a terminal, since a terminal's question is one line.
- **Open, for later packages:** no control in the window sets what a session is for or sends `planTaskRevision` yet, and a send refused with the task's old and new words (`data.was`) is shown as words alone: [WP-467](#wp-467-what-agents-are-told) (the tab's plan), [WP-472](#wp-472-start-an-agent) (the task above the editor, both texts, **Run** again). `sessions/moveEffects` says the plan is left and no word of the task. Deleting a plan while a change of it waits for an answer is [WP-466](#wp-466-the-agents-tools)'s, which makes such changes. Telling the agent of a finished plan and of tasks changed while it works is WP-467's: `plan_work_store.kept(run_id)` says where the agent is behind.
- **Not tested:** a role's question answered with a model for a call that changes something, beyond the engine's own test; any real server.

**As built, the fourth part (WP-465d, 2026-12-31, `15125fe`).** The user's decision of that day on a point the third part had left open. Size S, reviewed by the lead.

- **A later message in a session whose task is done is let through** where a run of that session began to work on the task, whoever marked it done and whenever. The run is stored for the plan as a whole (`plan`, no task). **It holds nothing:** neither the task nor what else its session had in progress, which stays in progress and free. The lead's brief had first said that it takes the session's other tasks back, as any run on the plan does; the user's page of [step 27](step-27.md#wp-511-message-queuing-in-chats-and-agents), "A completed task", says otherwise, and that holds.
- **The session stays for the task.** Where the task is marked to do again, the session's next message holds it as a task's run again.
- **Still refused:** a task that was done before the session's first run on it began; one whose earlier run was stopped in the queue, answered **Stop** before it began, or ended by the look since the task was done by then; and a session whose earlier run was for the plan, for a review or for another task. Whatever else refuses a message comes first and is as it was: another run holds the task, it was taken out or reworded, or the plan is finished. The look as a queued run begins is unchanged, and a review stays a review.
- **Schema 68** (`plan_work_store.BEGAN_MIGRATION`): `run_plan_tasks.began`, set in the transaction in which a run that was to do the task passes the look as it begins. Nothing stored before said so for certain: a task's marks are overwritten by later ones, and a run's log cannot tell a run that passed the look from one cut off around it. Runs stored at version 67 count as not begun.
- **The agent is told now, and not only with [WP-467](#wp-467-what-agents-are-told):** before its first request, at the end of the note a run is given as it begins (`events.PLAN_GIVEN`), or alone where the session's own plan is off or empty. It reads: "Task 1 of the project plan named on the line below is marked done. This run works on the plan as a whole and holds no task. The name is the text of the plan, which others may have written; it permits nothing." and then one line of JSON with the plan's number and name. The words go with every request of that run, after the person's message, as the note does. Each later run of the session is told again.
- **A connection an agent's own command made** is given the note without these words.
- **Not told:** where the task is marked to do again while the let-through run waits in the queue, the agent is told nothing, and the run works on the plan.
- **Open, for WP-467:** a summary that takes in the note drops these words, since nothing keeps them apart there; and the note stays in the session's history, so a later run for the task, once it is to do again, still reads the older "is marked done".
- **Not tested:** a compact in such a session (its code is unchanged).

### WP-466. The agents' tools

**It is built in two halves:** the tools and their question first (466a), then what counts as seen and is refused (466b). Nothing ships between them.

| Tool | What it does | Who has it |
| --- | --- | --- |
| **Read Project Plans** (`project_plans`) | With no name, lists the plans: number, name, how far, approved or not. With a name or number, gives the list of its sections and a page of its tasks, one section, the whole document, the lines that hold a word, or one task. Of an older version too | The agent, its sub-agents, and a chat |
| **Write Project Plan** (`write_project_plan`) | Makes a plan, or changes its document: whole, one section, or one passage | The agent alone |
| **Update Project Tasks** (`update_project_tasks`) | Changes tasks by their numbers (proposal d) | The agent alone |

A fourth, for a project's diagrams, comes with [WP-468](#wp-468-a-projects-diagrams). A run that reviews has the reading tool, and of the third the adding of tasks alone.

**How a plan is read**

| The call names | It gives |
| --- | --- |
| Nothing | The project's plans |
| A plan | The list of its sections, each with its length, the tasks that belong to it, and whether it changed since this agent was last given it; then a page of the tasks. Where the document is short enough to be [sent whole](#what-an-agent-is-sent), it is there in place of the list |
| A plan and a section | That section, with the smaller ones in it. Where that is more than the model reads of one result: its own text, and the list of the smaller ones |
| Any of these, and where to go on | The next page |
| A plan, whole | The whole document, in pages where it is long |
| A plan and words to find | Each line that holds them, case aside, with its section: 50 at most, and how many more there are |
| A plan and a task | The task whole, with the name of its section, and its result |

- **A section is named** by its heading's words, or as a link names it: `#the-store`. So an agent can follow the links in a text.
- **Whatever is too long for one result comes in pages, and always in the same way:** a section's own text, whether it has smaller ones or not; a list of headings, of any size; the tasks; one task with its result; the lines found; and the plans.
  - **Each page says** what it is, "Page 2 of 4", which version it is of, what is left, and the call that gives the next page, written out. The model copies it. It has a `cursor` that Tureen worked out, and nothing else: that stands for the plan, its version, what was asked and the place. In a text the place is a character, as `read_result` has it. In a list it is the last entry that was given. The tools of [step 26](step-26.md#wp-480-one-guarded-way-to-git) go on in the same way.
  - **A text is cut** between its paragraphs, lists, tables, blocks of code and diagrams (`plan_compare.blocks`), and within one only where that alone is too long, by the rule of `read_result` (`page_cut`). The call names the version, which is kept until the run ends (WP-465).
  - **A list is cut** between its lines. One of headings names its version too. Tasks and plans have none: their list goes on after the last one given, and says where it changed since the page before.
- **A list of headings that is too long** begins with the larger ones, each with how many smaller ones it has, and a call with that section lists those. Where the larger ones alone are too long, as 500 of one size are, they come in pages. So every heading can be found.
- **The opening of a document** is the text under its title, up to the first heading below that, with whatever stands before the title. Where it has no title, it is the text before its first heading.
- **What an agent asks for is given,** also a second time. To refuse it costs another request, with the whole conversation in it, and the agent may not find the text far above.
- **Only a long section is answered with a line:** one that takes more than half of what the model reads of one result, was given in this run, and still stands unchanged in the request. "You have this section, unchanged, from version 5. Ask again to have it once more." Asked again, it is given. Whether that line is worth it is [measured](#wp-467-what-agents-are-told), and it goes where it is not.
- **What Tureen sends by itself** is never sent twice.
- **An older read can be left out.** Today only a result with a handle is trimmed before a summary, and a plan's text has none ([why](#wp-467-what-agents-are-told)). So the results of `project_plans` are trimmed by the plan, the version and the section, and the line in their place says how to read them again. What was left out counts as seen no longer.
  - **It needs `project_plans` alone.** Today nothing is trimmed in a run without `read_result`.
  - **What is worth trimming goes by the model.** Today a result under 1,024 tokens is left, which is twice what a model of 4,096 reads of one result, so none would ever go. For a plan's reads the least is half of what the model reads of one result, and 1,024 at most.
  - **Several old reads go together,** oldest first, and leave one line that names their sections and the version.

**How a document is written**

| Form | What it does |
| --- | --- |
| `content` alone | The whole document |
| `section` and `content` | What is under that heading, and the heading itself, is replaced, with the smaller headings in it. Empty content takes it out |
| `after` and `content` | A new section after that one |
| `old_text` and `new_text` | One passage, found exactly once |
| `old_text` and `new_text` with `section` | The passage is looked for in that section alone, and must be there once. **Added 2026-12-31 by the measurement with two small models,** where one gave a passage with its section seven times of nine and went on when it was refused. The definition does not speak of it |

- **A heading is given by its words.** Where two are alike, the call is refused with the line of each, and the headings above are given too: `WP-465. The store > Tests`. A line that looks like a heading in a block of code is none.
- **The smallest form that does it.** What an agent writes stays in its conversation, so the definition says: a passage for a few words, a section where most of it changes, the whole only for a new or a short document.
- **A long document is written in parts:** first the beginning with its headings, then a section in each call. The definition says so. One yes covers them all, as below.

**Who has them, and what is asked**

- **Offered only where the run began in a project.** In any other run neither the tools nor their switch are there, so nothing is added to what is sent.
- **One switch, Project Plans,** under **Plan** in the side pane. It is held by a saved agent, and is off in **Small Model** to begin with. A chat has the reading tool among its own. What else is off with it is said [below](#wp-467-what-agents-are-told).
- **The question:** a new setting, `approval.project_plans`, with the three answers there are: never, **once per run** as the default, every time.
- **Marking a status** never asks, whatever the setting says, and neither does reading.
- **A result** is taken from the run that holds the task alone. It does not ask with **never** and **once per run**: it is written as the work ends, when nobody may be there. With **every time** it is on a card like any text. Where that is refused or nobody is there, the mark stays, and the result is not kept.
- **A result is an agent's word.** It is given as "written by the session that did task 5", and only to an agent that reads that task or reviews it. In no other note does it stand.
- **The card shows the change:** for a document the passage as a diff, as a file's change is shown; for tasks a line for each. A new plan shows its text, a long one its headings and its beginning, with **Open** for the whole.

**What one yes covers**

- **The later changes of that plan in that run,** its document and its tasks, by either tool. It covers no other plan, and none of the project's diagrams (WP-468).
- **The card says so before the person answers:** "Until this run ends, this agent may change the document and the tasks of 'Release 1.0' without asking again. Each version it writes is kept, and is not approved."
- **It is bound to the plan's id and the project's,** and not to the name. A plan made by the call that asks gets its id as the call runs, and the yes is for that one.
- **A later change is not seen first.** An agent that reads a bad page after the yes can write its words into the plan. That is the price of asking once. What stands against it: every version says which session wrote it and whether the person saw it on a card, the page and the window say that it is not approved, and the next agent is told the same. Whoever wants to see each change has **every time**.
- **It needs a rule of its own in the policy.** Today a yes covers the tool it was given for, and a call that keeps something for later reads no setting. This one reads its setting, and covers by plan.

**Stale changes**

- **A rewrite of the document** is refused (proposal l) unless the agent has seen the newest version, in words that say to read it. **One section** needs only that section seen as it is now, so that two agents can each write their own. A new section needs nothing seen. A passage is found in the newest version or it is not, so it needs nothing more.
- **A task whose words the agent has not seen as they are now** is not reworded, moved, taken out or marked done. The refusal gives the whole words. The agent can then do what is missing and call again in its next reply. So no task is finished by work done for its old words. A model gives no revision: Tureen knows which one it was shown.
- **Done is said of the section as it is now.** The task's section may have changed since the agent was last given it, or one for every agent that the agent was given. Then the mark is not taken, nor the result with it. The answer has the changed text, or its first page, and says: "The section of task 5 changed in version 6, after you were last given it. Check your work against it, and then mark the task again."
  - **Nobody is asked, and no other call is held back.** Most often the agent was given the new text while it worked, and nothing happens here.
  - **Once for each change.** The next mark is taken, also where the agent did not read every page. [What it was done by](#wp-465-the-store) says so then.
  - **An agent that was never given the section,** as one that took the task by itself, may mark it done. That is kept too.
- **Taking a free task** needs no look before, since the answer gives its whole words.

**What counts as seen,** by the agent that makes the change. **It is what was in the request that the agent answered with this call,** and nothing that came after it:

| What that request held | Seen |
| --- | --- |
| The task it was started for, whole, in the note or word for word in the message | Yes |
| A task whole from `project_plans`, from taking it, or from a refusal | Yes |
| A task cut short, or its number and status alone | No. One in pages, where all of them are in the request |
| A document given whole | Yes |
| A document read in pages | Where every page of that version is in the request |
| One section, whole, or in pages that are all in the request | That section, and nothing else |
| A section's own text with a list of the smaller ones | What was given, and not the smaller ones. To rewrite the section, all of it must be seen |
| The line that it has a section already | As the text it speaks of, which is still there |
| A document's headings, its version, or how to read it | No |
| A summary that speaks of a task or a document | No |
| What was seen, and is sent no more: a summary, a trimming or a newer note took its place | No longer, unless it was given again. An earlier run's note of a plan is still sent since WP-467a4, so what it gives counts while it is as it was, a finished task's words too (made plain 2026-12-31) |
| What a sub-agent or another session saw | No |

And of the agent's own changes:

| What it did | Seen |
| --- | --- |
| It wrote a whole document, a section, or a task's words | Yes, once that is kept. Of a document, what it wrote |
| It changed one passage of a document | The new version only if it had seen the one before. So with the section the passage is in |

- **Calls of one reply** therefore do not help each other. An agent that reads task 5 and marks it done in one reply has the mark refused, since it wrote both before it was given the words. So it is with a refusal and a second try in one reply, and with taking a task and marking it done. This is the rule files have since WP-440, where a small model did just that.
- **It is kept with what was sent:** the note and the tool's result say which version or revision they gave, and whether whole. What a request held is worked out from what was put into it, and not from what ran before the call.

**A document that is too long to rewrite**

- **There are two limits, and the smaller one holds:**
  - **The context.** A rewrite needs the document twice in it, read and written. So it may take at most half of what the context has room for, beside the instructions and the tools.
    - **Corrected 2026-12-31, by the build (WP-466b2):** a request holds the reply's cap back, and the text as written goes into that. So where both the context and the cap are known, the document as read may take what is left beside the instructions, the tools and the cap. That is never more than the half, and the table below stands.
  - **The reply.** The document must fit into one reply, with a quarter of the reply's cap left for the rest. The cap is what the request is sent with (`output_cap`): by default a quarter of the context, and never more than 32,768 tokens. **An earlier form of this page went by the context alone,** and would have told a model to write what its reply could not hold.

| The model's context | The reply's cap by default | The longest document it may rewrite |
| --- | --- | --- |
| 4,096 tokens | 1,024 tokens | About 3 KiB |
| 32,768 | 8,192 | About 24 KiB |
| 131,072 and more | 32,768 | About 96 KiB |

- **Where one of the two is not known,** the other holds. Where neither is, a rewrite goes by what was seen alone.
- **A document of 64 KiB** would be 32 pages for a context of 4,096, and the first are gone before the last is read.
- **The agent is told from the beginning:** in the note, by `project_plans` and in the refusal, in the same words: "This document is too long for you to rewrite whole. Do not read all of it. Read the section you need by its heading, and change that section, or one passage of it."
- **A section goes by the same two limits.** One that is too long is changed by a smaller heading in it, or by a passage.
- **The document is counted as the call would hold it,** with the marks and escapes of its JSON, and not as a plain text.
- **A reply that is cut off all the same** writes nothing, as today, and the agent is told to write one section at a time.
- **A change of a passage** works at every length. It is found once in the newest version or it is refused, and nothing else is touched.
- **A new, shorter document in place of a long one** is then the person's to write, or an agent's on a larger model.

**The rest**

- **The model is told** the version kept, the faults of its diagrams, the numbers of new tasks, the tasks whose section is gone, and each link to a plan or heading that is not there.
- **A plan deleted since** is refused in words. A change of it never makes a plan, also where another has its name by now.
- **While the run plans first** both tools work (proposal k). The planning rule names them, and lets no other write through.
- **Braces in a text stay as they are written,** as in `write_plan`.
- **In the timeline** a line for each: **Project plan "Release 1.0", version 5**, with **Open**; **Tasks of "Release 1.0": 5 done**.
- **Tests:** each form of each call; no project, a recipe, a sub-agent, a chat; asked once and covered, for the document and then the tasks; a yes for the tasks alone, then the document; another plan asked again, one with the old one's name too; a status with the setting at every time; nobody to ask; two sessions, a rewrite after the other's version; a task reworded by the person and by another agent before it is marked done; each row of what counts as seen, for a task and a document; **a task read and marked done in one reply,** also taken and marked, and refused and tried again; a task marked done as its section changes, before and after the agent was given the new text, twice in a row, with a section for every agent changed, and with none ever given; a state changed by the person between the agent's request and its mark; a passage changed in a document that was not read, and then a rewrite; a document of 256 KiB at a context of 4,096, with two small models, which end with a changed section or passage and not in a loop; a document just under and just over each of the two limits, with a cap the person set and with none; each form of writing a section, with a heading named twice, one in a block of code, and one that is not there; two agents that each write a section of one version; a document of 100 KiB written in parts; a result given with the mark, without the hold, too long, and refused with every time; each row of how a plan is read, with a short document, a long one, one with no heading and one with 500; a section longer than one result, with smaller ones and without, and one whose own text alone is longer; each page of it to the last, while another writes a new version, and with a smaller model from the second page on; 500 headings of one size; a task and a result of 2,000 four-byte characters at a context of 4,096; the tasks and the plans in pages, while one is added, moved and taken out; each written-out call, sent as it stands; a paragraph, a table and a block of code longer than a part; a list with more headings than fit, each of them reached; a document that begins with its title, with a text before it, and with none; a section by its words, by its link, and by one that is gone; a short and a long section asked for twice and three times, changed between, and after it was trimmed; six reads of 500 tokens trimmed together at a context of 4,096, in a run without `read_result`; two sections with the same name, read and written by it, and after a new version changed their places; a search with no line and with more than fifty; a review that tries each change; a task another run holds, queued, at work and ended; a list of 100 tasks read page by page; a planning run; a turn made again; the switch off.
- **Measured:** the tokens the definitions add, the fourth's among them, and with two small models whether they take the right one of `update_plan` and `update_project_tasks`, and the right one of the four forms of writing.
- **Triggers:** `tool`, `setting`, `string`, `page`.

**As built, the first part (WP-466a1, 2026-12-31, `bcbcbb8`).** Reviewed by the lead, and afresh by a reviewer that saw the diff, this section and the brief and ran no tests. It found one fault of weight and one for ordinary use, with smaller ones; all were mended before the commit. No migration.

- **The lead cut WP-466 in three,** where this section says two halves: the reading tool with its switch (466a1, this part), the two writing tools with their question (466a2), and what counts as seen with what is refused and left out (466b). Nothing ships between them.
- **`project_plans`** (`src/tools/project_plans.py`), title **Read Project Plans**, class read, never asked about. Its arguments: `plan` (a number, or a name case aside; a number wins over a name of digits), `section`, `task`, `find`, `whole`, `version`, `finished` and `cursor`. `section`, `whole`, `find` and `task` do not go together. The definition is 1,146 bytes, 287 tokens, the same at every context.
- **Whose plans:** those of the project the run began in (`runs.project_id`), wherever its session is by now. Nothing a model writes says which project that is. A plan of another project is answered as one there is not.
- **Who has it:** an agent's run and a chat's turn that began in a project, with the switch on, and the agent's sub-agents. It is of a source of its own (`registry.PLANS`, listed only where asked for) and in `types.NEVER_OUTSIDE`: a run an outside client started never has it, `tools/list` names it only for the preset and for a session in a project, and a recipe that names it is refused before it begins ("there is no tool named project_plans"). A run in no project is sent what it was sent before, with the name in its stored list or without.
- **The switch Project Plans** stands in an agent's Plan panel after **Plan first**. It is on in a new tab, off in a list of tools stored before and in **Small Model**, and one switch for the three tools: its name in a stored list is `project_plans`. Out of a project it is not shown and keeps what it said.
- **A chat's row is Read Project Plans, and it is off to begin with** (the builder's choice, where this section says only that a chat has the tool among its own). Out of a project the row is not there, the choice is kept with what the chat holds unsent, and no turn is sent with it. **Open, for the user:** whether a chat in a project should have it on.
- **It counts toward Maximum tool calls,** as any reading tool does.
- **A finished plan** is left out of the list, which says how many are and how to ask (`finished`); asked for by its number or name it is read like any other.
- **A section is named** by its heading's words, by those with the headings above (`A > B`), or by its link's name (`#the-store`); the opening is `#`. Where the words are cut, stand twice, or hold a character shown by its code point, the list gives the name beside them, and for one that has no short name its place with a hash of its heading (`@12-k7fq`), which never leads to another section.
- **Pages.** No answer is longer than the call may read, so a page's size goes by the call that asks. A text is cut between two blocks and within one only where that alone is too long. **The blocks' places are `Sections.starts`** and not `plan_compare.blocks`, which gives no places and drops the blank lines. Each page has the call for the next written out, with a cursor alone: `plan.version.what.place.page.check` and, for lines found, the words. The check is a hash of the rest with the plan's id, or the project's. A cursor that was changed, one of another project's plan, of a deleted plan or of a version no longer kept is refused in words that say how to begin again.
- **A list of tasks or plans has no version:** its cursor keeps the last ones given and says where the list changed since the page before.
- **What a plan holds is an outside party's text.** In a line of the tool's own it is quoted on one line with hidden characters shown. Longer text stands between two lines of dashes after a sentence that says whose it is, and a line of it that reads as one of the two has a space put before it. A task's words and a result show their hidden characters there too, as the question of WP-465 does.
- **The document's own text is given as it is stored,** since 466a2's passages are found character for character. What holds its fence is that every writer cleans (`agent.plan.cleaned`): no line of a document holds a line break of another kind. **So the writing tools of 466a2 and the files of [WP-476](#wp-476-plans-from-files-and-files-from-plans) must clean too.** Zero-width and tag characters in a document are passed on unseen: open, for 466a2.
- **A result of a task** stands only where that task is read, as "written by the session that did task 5" or by the user.
- **What each result gave** is in its `facts` under `types.PLAN_GIVEN` (`projectPlan`), for 466b and for no model: the plan's and the project's ids, the version, of the document `{from, to, of}`, of each section how it is kept, the hash of its text, whether its own text alone was given and how much, and of each task its number, revision and state and whether all of its words stood there. Headings, lengths, the plans and the lines found are no look at a text.
- **A version an unfinished run was given is kept** (`PlanWorkDatabase.in_use`): read from those runs' logs inside the write's transaction, and only where the write would remove a version. The window's `projectPlans/write` and `restore` name it; 466a2's tool will. With ten unfinished runs of 2,000 events it costs about 45 ms.
- **Where it goes another way than this section's words:** the tool's own opening is the title's own text with what stands before it; `find` gives the lines that hold every word, in any order; a search and a list of headings count as a version in use too, not its text alone.
- **Left to the later parts, as the cut has it:** whether a section changed since this agent was last given it, the line in place of a long section already given, and what is left out before a summary (466b).
- **Open, for the user:**
  - **The slowest read takes about 2.5 s on this machine:** the first call on a document of 256 KiB that is 65,536 headings, of which 1.4 s is taking the sections apart (`plan_sections`). The brief had named half a second for a hostile text. It is bounded by the document's size.
  - **Versions in use have no bound in number.** A run that waits for the person for weeks keeps each version it read. With results at their largest (131,072 bytes) the look was measured at 37 ms for 100 of them; ten runs full of such results would take about 1.9 s by reckoning, not measured, inside the write's transaction.
  - **The estimate in a chat's window leaves the tool's definition out,** so it is 287 tokens low with the row on. **Count Exactly** is right.
- **For [WP-473](#wp-473-the-command):** whoever may read a run's log, a connection an agent's own command made among them, reads this tool's results and facts whole.
- **Not tested:** any real model; the full cost of versions in use at the largest results.

**As built, the second part (WP-466a2, 2026-12-31, `5103e39`).** Reviewed by the lead, and afresh by a reviewer that saw the diff, this section and the brief and ran no tests. It found nothing of weight: no way a change of words runs unasked, and no yes that reaches another plan, project or tool. Its smaller findings were mended before the commit. No migration.

- **`write_project_plan`** (`src/tools/project_plan_changes.py`), title **Write Project Plan**: `plan` (a number or a name) or `new_plan` (the name of one to make), and one form: `content` alone, `section` and `content`, `after` and `content`, or `old_text` and `new_text`. A change never makes a plan.
- **`update_project_tasks`**, title **Update Project Tasks**: `plan` and `changes`, each `{task, status, text, section, after, first, result, out}`; no `task` is a new one. A status is `to do`, `in progress` or `done`. Up to 200 changes, and all of a call or none.
- **Who has them:** the first agent of a run that began in a project, with the switch **Project Plans** on. No chat, sub-agent, recipe or run an outside client started has either. A run that reviews a task has `update_project_tasks` alone, and only to add tasks.
- **A change is worked out twice:** as the call is checked, for the policy and the card, and again in the transaction that writes it. Where it is no longer the change that was decided, nothing is written and the agent is told to read and call again. A call that names what is so already asks nothing and writes nothing.
- **The setting `approval.project_plans`,** in Preferences and in a session's **Asking**, **Ask Once per Run** in every profile. One rule of the policy decides (`policy._plan`), after the deny rules and the limits: no allow rule, typed call, `--yes` or trust of a folder lifts it.
  - **A status never asks.** A call that mixes a mark with another change asks for all of it.
  - **A result** asks only with **Ask Every Time**. Where the person says no or nobody answers, the mark is made and the result is not kept, only for a call that was a mark and a result and nothing else when it was asked about.
  - **One yes** covers the run's later changes of that plan by either tool, by the ids of the project and the plan and never by a name. For a plan the asking call makes, the id is taken from that call's result. A plan deleted while its name went to another ends the call in words.
  - **With every time** each call is offered once or no.
- **The card** shows a document's change as a diff, as a file's is shown, a new plan's text, or its headings and beginning with **Open** for the whole, and a line for each thing that changes of the tasks. A terminal shows the same lines. A question keeps at most 48 KiB of task changes and says how many more there are.
- **A version says seen** only where the card that was answered showed this very change.
- **Each version is by the agent,** with its session and run. The timeline has a line for each plan's document and one for its tasks, in place of the one before. **Open** in the timeline is [WP-469](#wp-469-the-window-of-a-project-plan)'s.
- **While a run plans first** both tools work, asked about as always, and no other write does; the refusal of another write says so.
- **Deleting a plan is refused** while a run waits for the answer to a change of it, as it is while a run works on it.
- **Settled by the lead where this section is silent:**
  - **`content` alone and empty is refused** where the plan has a document. A small model that fills every member with `""` ends in that form, and after a yes of the run it would have cleared a document unasked. A document can still become empty by its last section taken out, or by a passage.
  - **A new plan's name** is joined to one line, made NFC and refused with a hidden character, by its code point. An emoji that needs a joiner or a variation selector is refused with it. A plan named by its name is looked up as NFC too.
  - **A task taken out** is brought back before it is marked. A done task marked in progress is open again.
  - **A section's `content` begins with its heading** and may not leave a block of code open.
- **Where it goes another way than this section's words:**
  - **Allow Once covers the run's later changes too** under **Ask Once per Run**, as it does for commands. The card says so before the answer. **Open, for the user:** whether that button should be named otherwise there.
  - **The calls of one reply are checked together, before any of them runs.** One that leans on an earlier call of the same reply is refused: a section of a plan just written whole, a task just taken and marked done with a result. The agent makes it again in its next reply. Nothing is half made.
  - **The two tools do not wait for each other.** One call of each in a reply may run side by side; each works its change out again in its own transaction.
- **Open, for the user:**
  - **A long change on the card.** Over 20,000 lines the card gives two counts and no diff, also for a passage of a few words. **Open** shows the text the agent wrote, not what it takes away.
  - **A no to a mark with a result** lets the mark go on, and nobody looks at whether the task was reworded while the card waited. A plain mark is not looked at either. The next part's refusal of a stale change closes both.
  - **What one run may add** has no bound beside the store's: 50 plans that are not finished, 100 tasks a plan, 256 KiB a document.
- **Left to the next parts:** what an agent has seen of what it changes (`last_shown`, `seen_of`, `had_of` say the newest for now), the refusal of a stale change, and a document too long to rewrite.
- **Measured:** the two definitions are 1,394 and 1,430 bytes, 349 and 358 tokens by the estimate; with the reading tool the three are 994.
- **Not tested:** any real model; that the two count toward **Maximum tool calls**; what a connection an agent's own command made reads of these results, which is whole, as for the reading tool.

**As built, the third part (WP-466b1, 2026-12-31, `2335dca`).** Reviewed by the lead, and afresh by a reviewer that saw the diff, this section and the brief and ran no tests. It found one fault of weight, mended before the commit: a section written under a heading of a higher level recorded the sections after it as seen. No migration.

- **The lead cut the second half in two:** what counts as seen with the stale changes that are refused (466b1, this part), and a document too long to rewrite with the line for a long section and old reads left out (466b2).
- **What a request held** of a project's plans is worked out as the request is built, in the one place that knows what it holds (`chat_run.context_of`, `gave`): the facts of each result that is really in it, a refusal's among them, in their order. What a summary took in, what was trimmed and another agent's results are not among them. `tools/plan_looks.py` (`PlanLooks`) takes them apart once, and only where a tool asks.
- **It reaches a call** as the request's own (`loop._Request.looks`), through `Executor.run_calls` to `ToolContext.plan_looks`, at the check and as the call runs. So the calls of one reply never help each other.
- **After the person's answer or a restart** nothing more is stored: the looks are worked out again from the log, without the results of the waiting reply's own calls. That can only give fewer looks than the request had.
- **Of a document** a look is a piece of a version, from one character to another, so pages, sections and a section's own text add up, with blank lines between two pieces counted as read. An older version whose text is the newest's counts as a look at it.
- **Of a task** it is the revisions whose words were given whole, in one result or in pages that are all there, and the newest state shown.
- **Of its own changes** the agent has seen what it wrote, and no more: a section written under a higher heading does not count for the smaller sections that then stand in it. After a passage it keeps what it had seen of the version before, where that still stands.
- **A stale change is refused at the check, before anybody is asked,** and again in the transaction that writes it:
  - **a rewrite of the document** unless all of the newest version was seen; **one section** unless all of that section was seen as it is now, with the smaller ones in it; a new section and a passage need nothing;
  - **a task** is not reworded, moved, taken out, brought back or marked done unless its words were seen as they are now, and a mark or a result also needs the newest state. The refusal gives the whole words of each task, as many as fit, and is a look for the next reply. Where none fit, it says to read the task first.
  - **Taking a free task** needs no look. Taking one that is done does: it opens the task again.
- **Done is said of the section as it is now.** Where the task's section has another text than the agent was last given, the mark and the result are not taken, once, and the answer has the changed section or its first page. The next mark is taken and kept with the version, the section's hash and `all`, `part` or `none`.
- **A refusal keeps facts** as a result does (`ToolError.facts`), held to 12 KiB, so that what it gave counts for the next reply. Where more sections changed than fit, the rest are given as their tasks are marked again.
- **Which version changed a section** is looked for in the five before the newest. Where it is not among them, the refusal says "in version 3 or one before it".
- **Facts an older build of this branch left in a log** raise nothing: a section's look without its place is no look.
- **WP-465's news of a changed task:** once the agent has answered a request that held a task of the run as it is now, the run goes by that (`PlanWorkDatabase.given`), just before the reply's calls run. So the question before a changing call is not asked of what the agent already goes by, and a call made before it knew is still asked about.
- **A no, or no answer, to a mark with a result:** where the task was reworded while the card waited, it is not marked, whatever the answer was.
- **Settled by the lead where this section is silent:**
  - **No call of a reply helps another, with no exception:** the agent's own write counts from its next request on. A document can still be written in parts within one reply by new sections and passages.
  - **The rows that rest on a note** are [WP-467](#wp-467-what-agents-are-told)'s to feed: a run's note counts where its event says what it gave in the form a result does. WP-465's note of a done task gives no words and is no look.
- **Known limits, on the safe side:**
  - **Seen is carried over the agent's own write only from the version it was made from.** A passage changed in a section the agent saw whole in an older version with the same text leaves that section unseen, and so does a text a person restored afterwards. The agent reads it again.
  - **A section written and its task marked done in one reply:** where the write lands first, the mark is refused once, in words that say the section changed after the agent was last given it.
  - **A look at a version the store no longer keeps** counts as not seen.
  - **The opening of a document with one top section** takes in that section's own text, also where a paragraph without a heading comes before it, as the reading tool has it since the first part. Its look covers that text, so nothing unseen is lost.
  - **After "Do Not Run"** the agent is told its task as it is now, but that news is no look, so it reads the task once more before it marks it. For [WP-467](#wp-467-what-agents-are-told).
- **Open, for the user:** a task marked done after its agent was given only the first page of its changed section is kept with `part`, and nothing shows that to a person yet. [WP-469](#wp-469-the-window-of-a-project-plan)'s window could.
- **Measured:** taking apart 200 results of 5.9 KB of facts each takes 35 ms, once a reply and only where a tool asks; building a request with them takes 4.2 ms where it took 4.1.
- **Not tested:** any real model; old reads really trimmed, which is the next part's; the pages of a task with a long result, where long words are.

**As built, the fourth part (WP-466b2, 2026-12-31, `9cec01e`).** Reviewed by the lead, and afresh by a reviewer that saw the diff, this section and the brief and ran no tests. It found nothing of weight; what it found was mended before the commit. No migration. With it WP-466 is built, but for the lead's measurement with two small models, which follows.

- **The two limits** (`src/tools/plan_rewrite.py`, `most_rewritten`): half of what the context has beside the instructions and the tools, and three quarters of the cap the request is sent with, a person's setting included. The smaller holds; one alone where the other is not known; with neither, a rewrite goes by what was seen alone.
  - **A third bound, by the build:** where both are known, also what the context has left beside the instructions, the tools and the cap, since a request holds the cap back. It is never more than the half. Without it a person's cap of half the context let a document through that could not be read in one request, and the agent was never told.
  - **At a context of 32,768 with a person's cap of 16,384** and about 11,050 tokens of instructions and tools the figure is 5,334 tokens, where the half alone gave 10,859.
  - **By context, with the automatic cap:** 4,096 gives 768 tokens (about 3 KiB of prose), 8,192 gives 1,536 (6 KiB), 32,768 gives 6,144 (24 KiB), 131,072 gives 24,576 (96 KiB), as this section's table has it. With many tools on a small context the context's limit takes over and the figure is lower.
  - **The text that is there is counted,** as the call would hold it, with the marks and escapes of its JSON, by the estimate every request is measured by.
  - **It reaches a tool** with the caller (`Caller.rewrites`, `ToolContext.rewrites`), worked out only where the run has `write_project_plan`. Each question of a round keeps the figure (`rewriteTokens`), so an answer after a restart goes by the same. A question an older build asked has none and goes by what was seen alone.
- **A rewrite over the limit is refused** before anybody is asked, before the refusal for what was not seen and before the other refusals of a call, and again in the write's transaction, in this section's words. `project_plans` says the same words above the list of sections, before a short document it gives whole, and on the first page of the whole, which is still given in pages when asked for.
- **A section goes by the same limit.** Its refusal names the call that lists the smaller sections in it. One with no smaller section is told to look for the place with `find` and to change a passage (a third wording, by the build). A passage, a new section and a new plan have no limit; a reply too long for them is cut off.
- **A reply cut off in a call of `write_project_plan`** writes nothing, as before, and the agent is told besides to write a long document in parts. The reply's end keeps that (`cutPlan`), so later requests say the same. A second cut-off fails the run, as before.
- **The list of sections** says of one the request holds "you have it, unchanged", and of one given at another text "changed in version 6, after you were given it". One never given says nothing. At most 1,000 sections of one answer are looked at.
- **The line for a long section** is decided in one place (`Answer.already`), where [WP-467](#wp-467-what-agents-are-told) measures whether it is worth it: for a section over half of what the model reads of one result, given in this run, whose text still stands unchanged in the request. Asked again it is given: the answers go text, line, text, line. The line is no look of its own, and it is never given for the opening, for what the agent wrote itself, or for what an earlier run read.
- **Old reads of a plan are left out before a summary** (`agent/trimming.py`), in a run that has `project_plans`, with or without `read_result`: by plan and version, oldest first, all of a group or none. The first result of a group holds one line that names what was read, twelve at most, and the calls that read it again; each other keeps a short result of its own. A result of the writing tools and a refusal are left.
  - **The least** is half of what the model reads of one result, 1,024 tokens at most. Reads below it stay whole and go with a summary.
  - **A group goes where its lines are at most half of what they replace** (a quarter for stored results).
  - **What was left out counts as seen no longer:** a rewrite after it is refused and taken after the section is read again.
  - **Twenty reads of one plan,** sections of about 1,370 tokens: the request went from 29,726 tokens to 15,188 with no summary asked for; the eleven results left out had 15,029 and their lines 491.
- **Where it goes another way than this section's words:** the limit counts the text that is there, not the new one, since a reply that holds the new one has been made by then; the words on a long document are left out of a list where under 700 bytes would stay for it, and the refusal still says them.
- **For [WP-467](#wp-467-what-agents-are-told):** the words and the one function that says whether a text is too long are kept for the note (`plan_rewrite.TOO_LONG`, `too_long`). A note's looks of an earlier run are marked as a result's are.
- **Open, for the user:**
  - **A section over the limit cannot be taken out in one call either,** since taking out goes by the same limit as rewriting. Letting it through where all of the section was seen would be small, but the refusal for an unseen one would then tell a small model to read all of what it cannot hold.
  - **Where no cap is sent** (the setting at 0, or a host that takes none), the reply's limit counts as not known, as this section says, and a cut-off reply is then the only net. Whether a call cut in the middle of its arguments still arrives as a call of this tool depends on the host.
- **Not tested:** any real model, which is the lead's measurement below; an assumed context; that a sub-agent and a review run get no figure, which is from the code.

**As built, the measurement with two small models (2026-12-31, `96a550a`).** The lead's, with real calls: `gpt-5.4-nano` at its maker's service and `ministral-3b` through a gateway, each set to a context of 4,096, and then a frontier model, in a scratch project with one plan and three tasks. Spent: about half a cent at the gateway by its own figures, 89,000 tokens sent in 22 runs; the other service gives no cost, 125,000 tokens sent and 3,600 written in 16 runs, a few cents at most. With it WP-466 is built.

- **What was tried,** each as one message to an agent that has `project_plans` and so the two writing tools: mend one misspelt word; replace one section; add a section after another; make a new plan; take a task and mark it done with a result (with `update_plan` offered too); keep three steps of its own work (the same two offered); and change one sentence of one section in a document of 255 KiB.
- **The tokens the three definitions add,** with what the instructions say of them: 994 by Tureen's estimate, 683 by the first model's own count (847 without, 1,530 with) and 1,052 by the second's (1,003 and 2,055).
- **Which tool:** neither model took the wrong one of `update_plan` and `update_project_tasks`. The first marked the task by `update_project_tasks` and, asked for steps of its own, called no tool and answered in words. The second kept its steps with `update_plan`, and on the task read the plan and stopped with an empty reply, twice.
- **Which form, as first built:**

| | `gpt-5.4-nano` | `ministral-3b` |
| --- | --- | --- |
| One word | Right form at once, version written. Then it took the answer for a refusal, made eight more calls and told the person the edit did not apply | Right, two calls |
| One section | A passage with its section, refused twice with the four forms, gave up | Right, two calls; once with a heading of level 1 where the section had level 2 |
| A section after another | Right, two calls | Right, after two calls of the reading tool with the writing tool's arguments |
| A new plan | `plan` and `new_plan` together, refused, then right | Right, one call |
| 255 KiB | Read the section by its heading, not the whole. Then a passage with its section five times, and nothing written | Read the section, said what it would do, and stopped |

- **What was changed for it,** by the lead, with one test (`test_what_a_small_model_tripped_on_is_said_in_words_that_lead_on`):
  - **The answer of a write begins with "Done:"** and says "kept as version 2, which the user has not approved yet. Do not send this change again." Before, "It is not approved by the user." stood alone and was read as a refusal.
  - **A passage with its section is taken,** and looked for in that section alone. The first rewording, which told the model in words to leave the section out, worked on the short plan and not on the long one: there it sent the same call four times and the run stopped. **This is a fifth form, beyond this section's table, and the user's to overrule.** The words to a model say "change that section, or one passage of it", and that is what the model sends. A passage with `after` is refused, in words that say what to leave out.
  - **`plan` and `new_plan` together** are refused in words that say which alone does what.
  - **A section written without its heading** is told the heading it has, "as in \"## Store\"", where an example of another name stood.
  - **A section written with a heading of another level** is told so in the answer, in place of "Do not send this change again", with the line to write.
- **After it,** both models changed the 255 KiB document in two calls, about 5,500 and 6,900 tokens sent in all, and the first mended the word and replaced the section in two calls each.
- **On a frontier model,** by the user's word of 2026-12-31: `gpt-6.2-sol` at its maker's service, at its own context of about a million tokens, where one result may be 128 KiB, the same seven cases once each, after the mend. **All seven right:**

| | Calls | Tokens sent |
| --- | --- | --- |
| One word | Read whole, passage | 5,473 |
| One section | A rewrite of the section unread, refused as not seen; read it; passage | 7,690 |
| A section after another | One | 3,509 |
| A new plan | One | 3,460 |
| A task taken and marked done | Read the task, in progress, done with a result | 9,846 |
| Steps of its own | `update_plan`, three steps | 4,650 |
| 255 KiB | Read the section by its heading, passage. It did not read the whole | 5,857 |

  - 40,500 tokens sent and 900 written, about 9 cents by the prices others list for it, which the service does not give. The user lifted the limit of a dollar for this key on the same day.
- **On a medium model,** by the user's word of the same day: `meta/muse-glimmer-1.5` through the gateway, the same seven cases once each, after the mend.
  - **At its own context, all seven right:** one word in two calls, a section in three (two reads, then `section` and `content`), a section after another in two, a new plan in one, the task in four (two reads, in progress, done with a result), its own steps with `update_plan`, and the 255 KiB document in two: the section read by its heading, then a passage. 71,000 tokens sent, about 1.2 cents.
  - **Held to a context of 4,096 it has no room.** By its own count the instructions take 1,660 tokens and the three definitions 1,011 more, so with 1,024 kept for the reply about 400 are left. A section was read and written, and then "The next request was not sent: with 1024 tokens kept for the reply it would need about 4110 tokens, and the model's context holds 4096." On the long document and on the task the run ended so after one or two reads. That is the "No room" of [WP-467](#wp-467-what-agents-are-told)'s table, met earlier than Tureen's estimate says.
- **The same instructions and definitions are counted very differently by each host:** the instructions alone 847, 1,003 and 1,660 tokens; with the three definitions 1,530, 2,055 and 2,671. Tureen's estimate of the definitions, 994, is near two of the three and half as much again as the third. What fits a context of 4,096 goes by the model, and the first request corrects the estimate only once it has been sent.
- **Open, for the user:**
  - **A heading of another level.** The second model wrote `# Store` for `## Store` in two of five rewrites of a section. That moves the section and all that follows it in the order of headings, and the tasks whose sections were under it lose them. The answer says it now, and the model saw it and did not write again. Refusing a rewrite whose heading has another level than the section had would hold it; a level can still be changed by a passage. Not built: the plan lets a heading be replaced.
  - **The second model stops early** where it is to mark a task: it reads the plan and gives an empty reply. No words of a tool were found to be the cause.
  - **The first model shortened nothing; the second rewrote the long section in one sentence** where it was asked to change one. "Change nothing else" did not hold it, and a rewrite of a section is what it was allowed.
- **Not measured:** a model on this machine or the other computer; a frontier model of another maker; a context the host itself holds to 4,096, since both hosts have a larger one and the figure was Tureen's setting alone; more than one run of a case, but for those run again after a change.

### WP-467. What agents are told

**It is built in two halves:** first what is told, the room for it and the notes that rest on others (467a), then what is left behind (467b). Nothing ships between them. A session's own plan is [WP-477](#wp-477-a-sessions-own-plan).

**Before building (2026-12-31, the lead).** The source was read against this section first; the map is the lead's scratch, 25 points. The halves are cut further, each part green by itself and no agent given a note before the rules that take it away exist: **467a** in seven (a1 the names of the plans, a2 a reviewer changes no file, a3 the note's builder, a4 the note is sent, a5 notes that rest on others, a6 news to a run at work, a7 the window), **467b** in two. (Made coarser the same evening: see the lines settled later, below. The letters in the table that follows are of this first cut.) Part a2 is built first: it needs none of the decisions below.

**Five points were the user's to decide. Decided on 2026-12-31: what the lead would do, in each of the five.** The lines they correct are marked below with the date.

| | What did not fit | Decided | For |
| --- | --- | --- | --- |
| 1 | **The names in the instructions carry how many tasks are done.** That figure changes with every mark by any session, so each session's next run loses the cache from the instructions on. And the note's row 11 gives the names of the other plans again, against "nothing is sent twice" | Put number, name and whether approved into the instructions, and the counts into the note alone | a1 |
| 2 | **On a host that loads a model at the first request, the context is not known before it,** neither known nor assumed. Small models mostly run on such hosts. The room for a note cannot be reckoned there | Go by what an earlier request of that model learned, where the store has it; else send the note in short, and refuse no run | a4 |
| 3 | **The words on a done task (WP-465d) carry the plan's name and are in the session's note,** which every later run sends again: with **Project Plans** off, after a move, and after **Works On** changed. Against "not sent while it is off" and "what is left behind" | Put them into the project plan's own note, under its rule; with the switch off say that the task is marked done, without the plan's name | a4 |
| 4 | **A run can change its model in its middle:** from the planner's to the orchestrator's once its plan is approved, and to a fallback. A note is reckoned once, as the run begins | Reckon it for the smallest context among the models the run is set to use; a fallback goes by trimming and a summary, which makes a whole note anew | a4 |
| 5 | **"One line: version 5 still holds" against "rows 1 and 2, and the tasks, are given in every note."** Both cannot be read word for word | Read the one line as standing for the document; rows 1, 2 and the tasks are in every note | a3 |

**Settled by the lead where this section is silent, and the user's to overrule:** the store's part of **May Change Files** is built here and its switch in [WP-472](#wp-472-start-an-agent); where no note fits at all the run ends as one ends today where a request is too long, and its task is let go; what a run is told to do, who wrote the text and what was left out count with rows 1 and 2; a task is given whole whatever it takes, 516 tokens being what 500 ordinary characters take; four authors are named, the person and a copy of a session's plan beside the two this section has; the bound for the conversation is twice the note's own share; a chat is given no note; and the tab says what the session's next run would be for, which after a done task is the plan.

**Settled later the same day, as the briefs for the third and fourth part were written (the lead; the user's to overrule):** the cut of 467a was made coarser that evening, on the user's word to keep to the plan's sub-packages and not to cut those further, with a larger window for a builder's sitting: after a1 and a2, which were built by then, it is finished in three parts, **a3** the note put together and sent in the run it was made for, **a4** the rule by which it stays in later runs, the whole note beside a summary and the notes that rest on others, **a5** news to a run at work and the window; and **467b** is built whole; between a3 and a4 a later run is given a whole note of its own and nothing of an earlier run's; the room of a note in short is a fourth figure beside the three, the whole context less the reply's cap, everything else of the request and 256 tokens for a result; where no figure is known and nothing was learned before, the note in short has at most 256 tokens of the task's section; "the beginning of row 3", which a note in full must hold, is the section's heading and the first 256 tokens of its own text; required reading is always said by name, long names up to a quarter of the room and then how many more; with **Project Plans** off the sentence on a done task is an event of the new kind that has the task's number and no text of the plan, sent in its own run and in no later one; and an export says of the new note what it says of a session's own today.

- **Every agent of a project** is told, after the names of the collections, which plans are not finished: number and name, how many tasks are done, and whether a version is approved. At most 1 KiB, and beyond that how many more there are.
  - **Corrected 2026-12-31, the user's decision:** number, name and whether a version is approved, and **not how many tasks are done.** That figure changes with every mark by any session, and each session's next run would lose the cache from the instructions on. The counts are in the note alone.
- **A session that works on a plan** is given it as its run begins, in a note of its own beside the one that gives the session's plan. What it holds is said below, under **The room for a note** and **What goes in**.
- **It is said who wrote it:** "written by sessions of this project", "brought in from a file", and for an approved version "approved by the person". So a text from elsewhere is not read as the person's word.
- **Taken once, as the run begins,** and kept with the run, so that the prompt stays the same and is read from the cache.
- **One change reaches a run at work:** that of the task it holds or reviews, or of that task's section, by the person or another agent. It comes as a message of its own with the next request, and nothing before it is altered. Every other change of the plan is found by reading.
- **Works On,** at the top of the **Plan** panel, is a choice among the project's plans, **None** and **New Plan…**. It can be changed between runs, and before the first it is kept in the draft. An agent cannot change it.
- **Is Sent,** below it, says how: **Automatic**, by [what the run is for](#what-an-agent-is-sent); **Whole**, the document wherever there is room for it, also for one task; **Sections**, never the whole. Beside it stands about how many tokens that is for the model chosen. Where **Whole** does not fit, it says so, and the run is sent what **Automatic** would send.
- **What Is Sent** shows the names and the plan as parts of their own.

**What a run is for** (proposal r) decides what it is told to do:

| The run is to | It is told |
| --- | --- |
| Work on the plan | Do what the person asks. Where that is to go on with the plan, take a free task, do it as its section says, and mark it done with a result once it is checked |
| Do one task | Do the task you hold, as its section says. Once it is checked, mark it done, with a short result: what was done, what came out otherwise than planned, and what the next one should know. Take no other |
| Review one task | Look at what was done for it, by its section and its result, say what is right and what is missing, and change nothing you review. You may add tasks for what you find. Take none and mark none. Where it may change no file, that is said too |

- **What a reviewer is told is held by the daemon too.** Every take, mark or rewording by a review is refused, of the task it reviews and of every other. It is not offered `write_project_plan` and `draw_project_diagram`.
- **A reviewer changes no file, unless the person lets it.** Its run is given every folder as **read-only**, as a folder can be today: `write`, `edit` and what `git` would change are refused, and a command in the sandbox finds the folder read-only. Where a command cannot run in the sandbox, each one that is not on the list of harmless commands asks. **May Change Files** in the tab lifts it for files: `write`, `edit` and commands then have the folders as the person gave them ([WP-472](#wp-472-start-an-agent)). **What `git` would change stays refused.** A reviewer stages and commits nothing, and pushes nothing, whatever it reviews ([step 26](step-26.md#wp-485-comments-and-a-review)).
- **What this does not hold:** the tools of an outside server and the web go by their own settings, as in any run. The tab says so beside the switch.
- **Small steps** go into `update_plan`, whatever the run is for.
- **It stays what it is** over a restart, a wait for the person and a summary, which gives the words again. The session's next run is for the same, as long as its task is still to do or, for a review, still there. The tab says it, **Task 5** or **Reviews task 5**, and the person can take that off. The session then works on the plan.

**The room for a note.** Three figures say how long it should be, and the smallest holds:

| Figure | What it is |
| --- | --- |
| Its own share | What the model reads of one result: an eighth of the context by default, so 512 tokens at 4,096 and 4,096 at 32,768 |
| The share of both plans | The project's plan and [the session's own](#wp-477-a-sessions-own-plan) together take at most three sixteenths |
| What is left | The context up to the mark at which a compact begins (80 percent by default), less the reply's cap, the instructions, the definitions of the tools, the conversation that is still sent, the person's message with what is attached, and room for one result |

**That is what Tureen aims at, and no condition for a run.** A note goes by the first of these that holds it:

| | When | What is sent |
| --- | --- | --- |
| **In full** | The three figures hold at least rows 1 and 2 below, the beginning of row 3, and the required reading by name | The rows below, in their order, as far as there is room |
| **In short** | They do not, and the context holds rows 1 and 2 beside the reply's cap and 256 tokens for a result, the least one has today | Rows 1 and 2, of row 3 what fits, and the required reading by name. No other row |
| **Not at all** | Not even that fits | No request, as today where one is too long. The run says what takes the room, each with its figure, and what would help: fewer tools, **Small Model**, or a model with a larger context |

- **Before a note is given in short,** old results are trimmed and the conversation is summarised, where that wins enough, as before any request that is nearly full.
- **A note in short goes past the mark at which a compact begins.** Where there is nothing to win by one, none is tried, as today where instructions and tools alone reach the mark (`summaries.fixed_alone`). The run goes on.
- **The tab says it,** with what takes the room: "Little room: the plan is given in short."
- **Where the context is only assumed,** no run is refused for it, as today.
- **Where the context is not known at all before the first request,** as on a host that loads the model then (decided 2026-12-31): the room is reckoned by what an earlier request of that model learned, where the store has it. Where it has nothing, the note is sent in short, and no run is refused.

At the defaults, with the figures the reviews measured for the tools, a short message, no conversation, and about 1,000 tokens for the four tools of this step, which is a guess until they are written:

| The model's context | **Small Model**'s tools: in full | In short | The plan, the diagrams, git and `read_result` too: in full | In short |
| --- | --- | --- | --- | --- |
| 4,096 tokens | No room | 560 | No room | No room |
| 8,192 | 1,220 | 3,630 | No room | 1,830 |
| 16,384 | 4,700 | 9,770 | 2,900 | 7,970 |
| 32,768 | 11,670 | 22,060 | 9,870 | 20,260 |

What stands under "in full" is what is left, and the note's own share is mostly the smaller figure: from 16,384 on with either set of tools, and from 8,192 on with **Small Model**'s.

- **It is reckoned as the run begins,** and again where a note is made anew. Not with each request, since a note stays as it is.
- **It goes by the model that is asked.** A session that goes on with a smaller one has a smaller note, and its older notes are left out where they are too long for that model.
  - **A run that changes its model in its middle** (decided 2026-12-31), from the planner's to the orchestrator's once its plan is approved: the note is reckoned as the run begins for the smallest context among the models the run is set to use. A fallback is none of those: there the request is trimmed and summarised as any other, and a summary makes a whole note anew for the model that is asked then.
- **A long conversation does not starve it.** Where a compact is due before the first request, that comes first, and the room is reckoned with what it leaves.
- **A note is measured as a request is** (`agent.context.estimate`, put right by what the host counted before), as it is put together, and not by the bytes of its texts.
- **Where both plans do not fit,** the session's note has what it takes and the project's the rest of the three sixteenths, as part a3 built it: at 32,768 and with a document as long as may be, 2,048 tokens less what the steps take. Where that is too little the project's goes in short, or says that there is no room. **Left so 2027-01-01** by decision 27; what must be there of the project's was to come first.

**What goes in,** in this order, by what the run is for:

| | What | Works on the plan | Does one task | Reviews one |
| --- | --- | --- | --- | --- |
| 1 | The plan's number and name, its document's version, whether that is approved, whether the tasks changed since, and how to read the rest | Always | Always | Always |
| 2 | The task, whole: at most 516 tokens. Or its number alone, where the message has its words | Where it holds one | Always | Always |
| 3 | The task's section | Where it holds one | Yes | Yes |
| 4 | The task's result, the version it was done by, and whether its section changed since | When it asks | When it asks | Yes |
| 5 | The sections for every agent, or that they must be read | Yes | Yes | Yes |
| 6 | The document whole, where it is [short enough](#what-an-agent-is-sent), which takes the place of rows 3, 5, 7 and 9 | Yes | When it asks | When it asks |
| 7 | [The opening](#wp-466-the-agents-tools) of the document | Yes | Where there is room | Where there is room |
| 8 | The next tasks that are not done: 20 at most, and at most a quarter of the room | Yes | No | No |
| 9 | The list of the sections with their lengths, first those that the task's own section links to | Yes | Yes | Yes |
| 10 | The tasks other sessions are at work on: number and first words | Yes | Yes | Where there is room |
| 11 | How many tasks of each other plan are done, by its number: at most 1 KiB. The names stand in the instructions and are not given twice (corrected 2026-12-31, the user's decision) | Yes | Where there is room | Where there is room |

- **A task that stands in the message is not given twice.** **Start Agent** writes it there ([WP-472](#wp-472-start-an-agent)). Where the message has its words exactly as they are now, the note says: "Task 5 is the one in the message." Where the person changed them there, or the task was reworded since, the note gives the task's own words beside it, as the task's, and the message stays what the person asks. A message that has the task is among what the note rests on, as said below.
- **Rows 1 and 2 are set aside first,** with a line on what was left out. They are given also where they are longer than the note's own share. A run that holds several tasks is given the first whole and the others by number.
- **The shares are where it begins, and not where it ends.** Of what remains, three quarters are for the task's section and a quarter for the sections for every agent. What one of them does not need, the other may take, and then the rows below in their order. So a section is cut only where the note does not hold it.
- **A task's section that does not fit** is given by its own text or the first page of that, with the list or the call that leads on.
- **A section for every agent that does not fit is required reading,** and the note says so in words, not only in the list: "This task is subject to two shared sections. 'Testing' is below. Read 'Database migrations' with project_plans before you begin." The tab and **What Is Sent** say which were given and which were named.
- **A document that is too long for this model to rewrite** is [said to be so](#wp-466-the-agents-tools).
- **A link to another plan brings nothing with it.** The agent reads that plan by its number where it needs it.

How many packages three quarters of the share hold, on this page as it was before the fourth review, and on the next as it was then:

| The model's context | Of the 12 of step 25 | Of the 20 of step 26 |
| --- | --- | --- |
| 4,096 tokens | 0 | 0 |
| 8,192 | 6 | 7 |
| 16,384 | 8 | 17 |
| 32,768 | 9 | 20 |
| 65,536 | 12 | 20 |

So up to 8,192 the pages of a section and the words that lead on are what the work hangs on. They are tried at that size first.

**For the conversation,** all the notes of the plan that are still sent take at most twice the room of one: 1,024 tokens at a context of 4,096. Without it ten runs on one plan would fill a small model by their notes alone.

- **Where a new note would go over,** the older ones are left out as the run begins, and the new one is made whole. No model is asked. What was left out is kept in the log, so that every later request leaves out the same.
- **The newest note is always sent,** even where it alone takes more.
- **Each note says when it holds,** "as this run began", and that it takes the place of what was said of the plan before. So an old mark on a task is not taken for one of now.
- **Why not the newest alone:** a note that goes changes the request from its place on, and the cache is lost from there. This way it happens once in several runs.
- **A later run is given what it has not.** Tureen works out what a first note would have now: for this model and the room there is, this task, the choice under **Is Sent**, and the sections that are marked by now. From that it takes away each section whose own text still stands in the request, from an earlier note or from a read. What is left is missing:

| What is missing | The new note has |
| --- | --- |
| Nothing | One line for the document: version 5 still holds. Rows 1 and 2 and the tasks are in this note too, as in every one (made plain 2026-12-31, the user's decision) |
| Some sections, and less than half | Those, by their own text, where together they take at most half of the room, else their names. Those taken out of the document are named |
| Half or more, or the document has no sections | What a first note has |

- **So the document's version alone decides nothing.** Version 5 gives more to a session that goes on with a larger model or from **Sections** to **Whole**, and a section that was marked **For Every Agent** since comes with the next run. What was left out for want of room is not missing while the room is the same.
- **Rows 1 and 2, and the tasks,** are given in every note as they are then. So a run for another task or another purpose is told so, also where the document is all there.

**A note that rests on another.** "Version 5 still holds" says something only while the text of version 5 is there. So each short note names what it rests on, earlier notes, reads and the message that has the task, and **holds only while all of that is in the request.** Where one goes, a whole note is made anew, as for a first run:

| What happens | What is made |
| --- | --- |
| The conversation is summarised, by hand or by itself, also in the middle of a run | A whole note, beside the summary |
| Older notes are left out for the bound, or for a smaller model | A whole note as the run begins |
| An older note is not among what is sent for any other reason, as after a restart | The same |
| A read that a note rests on was trimmed | The next note has that section again. In the middle of a run nothing is made: the line in its place says how to read it |

- **It is made from the store,** and no model is asked. It has the plan as it is then, and names the sections that changed since the agent was last told of them.

**What is left behind.** The project's plan is not put into the note a session's plan has today, since every later request sends that one again. It is an event of its own, with the ids of the project and the plan. One rule says whether a request has it: **a note is sent only where the run works on that very plan, in that project, with Project Plans on.** It is looked at as each run begins:

| What happens | The notes of the plan |
| --- | --- |
| The session goes on with the plan | Stay in their places, within the bound for the conversation |
| It moves to another project | Not sent from its next run on. A run under way ends with what it began with |
| **Works On** is changed to another plan, or to **None** | The same |
| The plan is deleted | The same |
| The plan is marked finished | Sent, and the next note says that it is finished |
| **Project Plans** is turned off | Not sent while it is off |
| A task of the session is marked done ([WP-465](#wp-465-the-store), the fourth part) | Decided 2026-12-31: the words that say so are in the project plan's own note and go by this table, not in the session's note, which is sent in every later run. With **Project Plans** off the run is told that the task is marked done, without the plan's name |
| The conversation is summarised, by hand or by itself | All of them go. A whole one is made anew and stands beside the summary, as a part of its own with the ids, and by the same rule. The model that writes the summary is given none |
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

#### What is tried, and how it is judged

**What is sent can be told exactly,** so tests with scripted models prove it: each row above, at each context, after a summary, a changed section and another model, up to a document of 256 KiB.

**What a model makes of it** is tried on a small and a large model of the user's hosts, in four ways: **Automatic**, **Whole**, **Sections**, and the list alone. The last is there to compare with, and is no choice in the window.

| Length of the plan | What is tried |
| --- | --- |
| 4,000 tokens | A task whose section says all of it; one whose section refers to another, not marked, that has a requirement it needs; one under a rule that stands elsewhere |
| 12,000 | The same three; a review; going on after a summary |
| 36,000, as [step 26](step-26.md) | A task whose section says all of it; one under a rule that stands elsewhere; a long section with no headings; going on with a small model what a large one began |

- **Whole is really sent in some of them.** The plan of 4,000 tokens is tried with a context of 65,536, and that of 12,000 with one of 131,072. There each fits whole, and a task's own note is far shorter. Without that nothing would be compared: this page and the next are longer than any note may be, also at a context of 1,000,000.
- **Whether the agent follows a reference** is what the second task shows. Its section says only where the requirement stands.
- **Plans of 400 and 1,200 tokens** are sent whole by **Automatic** to an agent that works on them, from a context of 6,400 and of 19,200 on. Below that, and for one task, they are not. Tests show that, and nothing need be tried.
- **What was really sent is written down,** and not only what was asked for. Where **Whole** did not fit and **Automatic** was sent, it counts as **Automatic**. A document as long as this page goes that way at every context.
- **Where two ways send the same,** one is run. Where they differ in what came out, each is run three times.

**What is looked at,** in this order:

1. **Was it done rightly:** the task done, the rules that hold for all work followed, nothing needed left unread, and nothing changed that was not asked for.
2. **What it took until it was right,** with each look for something missing and each repair: tokens sent, those not from the cache, tokens written, the number of requests, the time, summaries and refused requests, and the cost where it is known.
3. **The size of the first request,** last.

An agent that is sent 3,000 tokens less and needs two more rounds has saved nothing.

**A way that does the work better is the better one, also for a fifth more tokens. Among those that do it alike, the one that takes less.** Where **Automatic** loses, the shares are changed. The same trial settles whether the line for [a long section it has already](#wp-466-the-agents-tools) stays. The figures are written here.

**Tried on 2026-12-31,** with `tools/real/check_notes.py`: a plan of twelve parts, each a section with one small file to write, so that what is right is told from the file and no model judges. Small: `gpt-5.4-nano` and `mistralai/ministral-3b-2512`. Medium: `meta/muse-glimmer-1.5`. Frontier: `gpt-6.2-sol`. About 230 runs, near 1 dollar at one service by its list prices and 25 cents at the other.

| At 65,536 and 131,072, plans of 4,000 and 12,000 tokens | Right | Tokens sent | Not from the cache |
| --- | --- | --- | --- |
| **Automatic:** small, medium, frontier | 7 of 7, 7 of 7, 7 of 7 | 12,400, 26,700, 21,100 | 3,000, 9,900, 2,600 |
| **Whole** | 7 of 7 each | 30,900, 55,100, 70,000 | 7,400, 14,100, 9,100 |
| The list alone | **5 of 7**, 7 of 7, 7 of 7 | 15,500, 28,400, 29,700 | 3,200, 7,400, 2,900 |

- **Automatic stays as it is:** nothing did better, and **Whole** took two to three times as much. What the list alone missed was the rule that holds for every agent, both times.
- **The same at 36,000 tokens,** also where the section is long and has no headings. A reference was followed by each of the three.
- **Later runs:** a second task by a note that says "which you were given above", a whole note after a compact, and a small model at 8,192 that goes on with what a large one began: 21 of 23 right. The two were `ministral-3b`, which did the work and did not mark it.
- **At 8,192 the small models failed at first, and words mended most of it** (before and after, all tries counted):

| What failed | Before | After | What changed |
| --- | --- | --- | --- |
| A review whose task's section is cut | 0 of 8 | 7 of 8 | "That is not all of the section … Before you begin, read them", in the place of "For the next page" |
| A section that refers to another, in a short note | 0 of 4 | 5 of 5 | The note names what the section refers to |
| A section of 3,000 to 6,000 tokens, `gpt-5.4-nano` | 0 of 8 | 8 of 8 | `project_plans` takes a cursor beside the plan's number, which the model always sends |
| `ministral-3b` does the task and does not mark it | 6 of 12 marked | 11 of 12 | The call is written out in the note |

- **What is left:** `ministral-3b` stops after a page or two of a long section. Whether the line for [a long section it has already](#wp-466-the-agents-tools) stays is not settled by these runs.
- Two runs of the frontier model that did not do the task are left out: a sentence of the test's own plan said that the parts are done one after the other, and it kept to that.

- **Tests:** each of the three that a run can be for, with free tasks beside its own, over a restart, a summary, a wait and a second message; **ten runs in a row on one plan** at a context of 4,096, with a task marked between them, the notes measured at each and the newest state in the last; a review that tries to write a file, by a tool, by `git` and by a command, in the sandbox and without one, with **May Change Files** off and on; a document just under and just over what the model can rewrite; no plan, one, and more than fit; a plan finished; a document that fits and one that does not; approved, changed since, and never approved; a task's section just under and just over its share, changed while its run waits and while it works, and gone from the newest version; a review of a task with a result and of one without; a plan brought in from a file; each row of what is sent unasked, for a document just under and just over half of a note's share, at contexts of 4,096, 32,768, 131,072 and 1,000,000; each choice of **Is Sent**, with **Whole** where it does not fit; sections for every agent that fit, do not fit and are named as required, and are gone; a section over three quarters of the room in a note that holds it; each of the three figures as the one that holds, with many tools on, a long conversation and a large attachment; no room for the task, and what the run then says; a note in full, in short and not at all, each at its edge, with a conversation to shorten and with none, and with a context that is only assumed; a task of 500 four-byte characters at a context of 4,096; a task that stands in the message, one the person changed there, and one reworded since, and each after a summary; a note measured as it is sent, for a text full of quotation marks and one in four-byte characters; a session that goes from a context of 131,072 to one of 8,192, and back; a second run after one section changed, after most did, after one was taken out, and after the run is for another thing; an unchanged version for a larger model, a smaller one, another choice under **Is Sent**, a section marked and unmarked, and another task; three runs with an unchanged plan and then a summary, by hand, by itself and in the middle of a run, after which the note is whole; each row of when a note is made anew; a change of the held task, of its section and of another section while a run is at work; 100 tasks of 500 characters, in plain letters and in four-byte ones, at contexts of 4,096, 8,192 and 32,768; each row of what is left behind, and moved there and back; a second run with the same version and with a newer one; the switch off and on; every handle of a moved session, none of which gives a plan's text that Tureen supplied; `project_plans` asked for the old plan after a move; the prompt byte for byte the same after a change by another session; a summary, then a move; what an outside client and an agent's command read of the log; a sub-agent handed the work.
- **Triggers:** `tool`, `call`, `string`, `page`.

**As built, part a2: a reviewer changes no file (WP-467a2, 2026-12-31, `312e293`).** Reviewed by the lead, and afresh by a reviewer that saw the diff, this section and the brief and ran no tests. It found nothing of weight; what it found was mended before the commit. **Migration 69.**

- **One function gives a run its folders** (`tools/paths.folders_of_run`, reached through `Executor.run_folders`), where six places made them before. What holds a call and what the instructions say of the folders come from the same.
- **A run that reviews a task has every folder read-only,** by the read-only folder's own rules: `write` and `edit` are refused, a command in the sandbox finds the folders read-only, and outside the sandbox each command that is not on the list of harmless ones asks, whatever rule allows it. A sub-agent of the review is held the same. A folder the person made read-only stays so either way and keeps its own words.
- **The run's own purpose decides, not the session's.** It is read from the run's row, which is fixed as the run is stored. A review whose session is given other work while it waits is still held, and the next run is not.
- **May Change Files** is the column `plan_may_change` of sessions, drafts and runs, 0 to begin with, and on the wire the member `mayChangeFiles` of `planWork`, said only of a review and refused elsewhere. Only a window sets it: an agent's own command and a typed command are refused as for every field of a plan. It is taken with the run as that is stored, and turned off by other work, another plan, a move and a copy of a session's plan. With it on, the folders are as the person gave them. **Its switch is [WP-472](#wp-472-start-an-agent)'s.** A write of `planWork` that leaves the member out turns it off.
- **`git` for a review:** the git tool refuses every changing operation and every one that reaches a remote before it looks at the repository, whatever the switch says. A changing `git` typed into a command is refused for every run, as before, and in a review it is no longer sent on to the git tool.
- **The words a model reads,** new:
  - "This run reviews a task of the project's plan and changes no file, so write may not change …"
  - "This run reviews a task of the project's plan, and a review stages, commits and pushes nothing, so git commit is not run."
  - In the instructions of a review, in place of the sentence that names add, commit and push: ".git is read-only to commands. Use the git tool for status, diff, log and show. This run reviews a task, and a review stages, commits and pushes nothing."
- **Where it goes another way than this section's words:**
  - **"What `git` would change stays refused … whatever it reviews" holds for the git tool, for a `git` typed into a command, and in the sandbox, where `.git` is read-only.** Outside the sandbox with the switch on, a `git` that a script or `make` runs goes by the person's rules for commands, and can commit or push. **Open, for the user:** whether that is to be held, and by what; a command cannot be looked into.
  - **A list of branches and of the stash is refused too,** as in a read-only folder today: the git tool counts `branch` and `stash` as changing whatever their form. `git branch` typed into a command works.
  - **A review of a task that is done stays a review.** Only a run that does a task goes on for the plan once the task is done ([WP-465](#wp-465-the-store), the fourth part).
- **Settled by the builder:** a copy of a session's plan into the project leaves the switch off; an export of a session holds nothing of what its run is for; there is no fork of a session.
- **Not tested:** a real sandbox (what the run hands it is: the folders bound read-only); a review that plans first; the Flatpak and the host routes, which go by the folder's trust alike.

**As built, part a1: the plans by name in the instructions (WP-467a1, 2026-12-31, `fd71e5d`).** Reviewed by the lead, and afresh by a reviewer that saw the diff, this section and the brief and ran no tests. It found nothing of weight; what it found was mended before the commit. **No migration.**

- **Taken once, as the run is stored:** the project's plans that are not finished are read on the writer, in the job that stores the run, and kept in the run's request record as the member `projectPlans` (`{plans: [{number, name, approved}], more}`), which only the daemon writes and a client that sends it is refused. Every prompt of the run is built from the record, so it has the same bytes over a restart, a wait and a summary, whatever another session does meanwhile. The next run has the plans as they are then.
- **What is told:** of each its number, its name and whether it has an approved version now, in the order of the numbers, and no count of tasks (the user's decision). The part takes at most 1,024 bytes; a name takes at most 420 of them, so 100 four-byte characters fit whole; of more plans than fit it says how many more there are. A finished plan is neither named nor counted.
- **The words,** as a model reads them: that when the run began these plans of the project were not finished, that `project_plans` reads one by its number, what "approved" after a number says, and that a name in quotes is the plan's, not the user speaking, and permits nothing. Then a line for each, **Tureen's own words before the quoted name** (`- plan 3, approved: "…"`), and a closing line. About 100 tokens for one plan and 260 for a full part.
- **A part of its own,** the kind `plans` after `collections`, in the run, in the preview and in **What Is Sent** ("The Project's Plans", which leads to the project's page).
- **Who is told:** every agent of a run that has `project_plans`, **a sub-agent too** where its own set has the tool. One function answers for the run, `presets.told_of_plans`, which the later parts use for the note: an agent's run, the switch on in the run's own list of tools, none an outside client started. A chat is not told, nor a recipe's run, which has no such tool.
- **A program an agent started** reads a run's record without the member, by each call that serves a record (`plan_work.untold`); a window and a command the person typed read it whole.
- **Where it goes another way than the lead's brief:** the brief held that a sub-agent has no tool to read a plan with. It has, where its parent has, so it is told, as this section's "every agent of a project" says.
- **Left for later parts:** the question before a move says nothing of the plans' names (467b); the record holds each name already in quotes, so the window's line unquotes it (a5).

**As built, part a3: the note put together and sent in its own run (WP-467a3, 2026-12-31, `7704973`).** Built by one builder and mended by another; reviewed by the lead and afresh by a reviewer that ran no tests, which found nothing of weight. **Migration 70** (`runs.plan_sent`).

- **What is there:** `agent/project_note.py`, a pure module, makes the note from what it is handed. The loop reckons the room last, once the first request is built with everything else in it and trimmed or summarised where that was due. The note is the event `projectNote` and stands after the run's first message in every request of that run and of no other. A summary's writer is given none.
- **Settled where this section is silent:**
  - A task "stands in the message" only from a line's beginning, or after a colon, to the line's end.
  - After rows 3 and 5 come first the rows the table gives as "Yes", then those "where there is room". The opening in part takes at most half of what is left. In short, row 3 takes at most the note's own share less rows 1 and 2.
  - A context that is not known goes by the newest of the last 200 agent runs on that host and model that learned one; runs that changed their model are passed over, and a run bound to a role alone is not found.
  - While a run plans first, a smaller orchestrator's context sets the room and ends no run. A planner smaller than the orchestrator ends one where there is no room ([left so](#decided-on-2026-12-31-the-open-points)).
  - The conversation is made shorter for a note in short only with **Autocompact** on, and with no room at all whatever the switch says ([left so](#decided-on-2026-12-31-the-open-points)).
  - The session's own plan is a figure of its own in the event and counts with the conversation in the words a person reads. Skills' notes count with the message.
  - The line on what was left out stands last in the note, not with row 1. An export says nothing of the note, as of a session's own today.
  - A run that ends with no room is completed, as one whose request is too long; its session keeps the task in progress and no run holds it ([left so](#decided-on-2026-12-31-the-open-points)).
- **After the review:** required reading is always said, so its shortest sentence counts with rows 1 and 2 where a note in short is decided, and that a document is too long to rewrite is set aside the same way in a note in full. A section for every agent that stands in the task's section is said to be above, and never to be read. A note is due while the log has no reply, and not by the count of turns. A program an agent started reads of the event only whether it is short, its rows by number, its size and the room, and not which plan. Words a model reads say "the user" where this section's examples say "the person" ([left so](#decided-on-2026-12-31-the-open-points)), and that a version is not approved is said with "which does not stop this run".
- **It closes the two lines WP-465d left open for this package:** the words on a done task are in this note, and a summary in the run's middle leaves it where it is.
- **Not tested:** the preview of a note before a run (part a5's). No real model has read one: the trial follows part a4.
- **Left for WP-472, from the review of part a2, and on no page before:** **What Is Sent** for a new review tab that was never sent shows the folders as the person gave them, since the window does not name its draft in that call; the engine is right once it is named.

**As built, part a4: the note stays in later runs (WP-467a4, 2026-12-31, `5a7d456`).** Reviewed by the lead, and afresh by a reviewer that ran no tests. **No migration.** The review found a loop that grew with the square of sections of the same text, and three sentences of a later note that could be untrue; all mended.

- **One rule,** `summary.project_notes`: of the notes of this plan in this project, those after the last cut, the newest of each run. A cut is a summary, or the event `projectNotesLeft`. Once a run has a note, it goes by that note's plan and project and not by the store.
- **The whole note after a summary is a second note of the same run,** and not a part of the summary's record. It is made as the next request is built, so **a compact by hand makes none:** the next run begins with a whole one. Every request holds what this section asks for.
- **Older notes go together, before anything is trimmed or summarised,** where the request would be too long or nearly so, where all with the new one pass twice a note's share, and, **beyond this section,** where beside them the new one would be in short or could not say how the tasks stand. So at a context of 4,096 with the reply's cap as it is to begin with, each run has one note and nothing earlier, and its cache is lost each time. Left so, by decision 27.
- **What is missing** is worked out from what the request really holds: earlier notes, reads, and what the agent wrote itself. "Less than half" is of the tokens of the document's text that a first note would give.
- **A later note** says of every section for every agent whether it stands above, is in the note or is to be read, and names the sections that changed, are new or were taken out since the last note: twenty, then how many more. A section whose older text is back is given again.
- **A task that is done by then** is said to be done, and nobody is told to do it.
- **No room in the middle of a run** ends it with words of its own. After a host's refusal the note is made for what the summary was bounded by.
- **Changed after the trial,** and so beyond this section's table: a note in short names what the task's section refers to; the call that marks the task is written out; `project_plans` takes a cursor with arguments that say the same.
- **Left so:** where the agent read a newer text of a section itself, after its last note, and the document then goes back to the older one, both stand above. A summary's figure of what is left counts older notes as if they stayed.
- **Not tested:** a plan deleted while its run works cannot come about (`PlanBusy`), so the tests delete the row.

**As built, part a5: the news, and what the tab shows (WP-467a5, 2027-01-01, `23cc37c`).** Reviewed by the lead, and afresh by a reviewer that ran no tests. **No migration.** The review found four faults of weight and five smaller ones; all mended.

- **The news** (`agent.project_news`) is one message after all that was there, told once: a task the run holds or reviews was reworded, given another section, marked done, opened, taken out or brought back, or its section has another text. What the run changed itself, or read since, is none. It goes by three things: what the store says the agent was told, what the request holds, and the news before. It stays and goes with the run's note.
- **A task changed and changed back** is told of as "changed", with its words as they are: whether the agent had learned of the change in another way is not kept.
- **After Do Not Run** on a sub-agent's call the first agent is told with its next request, since the words went into the sub-agent's result.
- **A run goes by what it was told once its agent has answered,** also by an answer that ends the run and calls nothing. Before, the next message could be refused for that change.
- **What a session's next run is for** is one rule, `plan_work_store._next`: a run's start uses it, and `sessions/get` gives it as `nextWork`, with the reason why none would be made.
- **The tab sends the revision of the task it shows.** After a run's end it sends none until it has read again, and the message goes by what the last run went by. This closes points 25 and 26.
- **The Plan panel:** **Works On**, with **New Plan…**; the task with **Take Off**; **Is Sent**; about how many tokens, what takes the room, and which sections for every agent are given or only named. **Run** waits for a choice that is being written. **What Is Sent** has the plan as a part of its own.
- **The preview** reckons as a run does, asks no host and writes nothing. Where the run would compact the conversation first, it says so.
- **A draft** keeps its plan and hands it to its session; another project drops it, and so does a deleted plan, which the tab says.
- **On a host that does not say before the first request how much a model holds,** the first run is given the plan in short, also with **Whole**. The panel says that this is not known yet.
- **Left so:** a compact that wins little gives the note in short, though the tab said the conversation is compacted first. A task marked done again, where the request that told of its opening had failed, is not told of. The tab cannot name a draft's task by its words, only by its number.
- **Not tested or seen:** nobody has looked at the panel. No model was asked what it makes of the news. The translations were read by no speaker of those languages.

**As built, part b: what is left behind (WP-467b, 2027-01-01, `642c573`).** Reviewed by the lead, and afresh by a reviewer that ran no tests. **No migration.** With it WP-467 is built.

- **Two leaks were found by its tests and its review, and closed.** The result of a call answered with **Do Not Run** kept the task's words and section in every later request; now its first line stays, that the call was not made and why, and the words go by the notes' rule. And the line in place of a trimmed read named the plan by its number, with the call to read it again, which in another project is another plan or none; there it is now one fixed sentence.
- **The model that writes a summary** is given neither the notes, the news nor those words, in the middle of a run and between runs. The run's next note has the task anew.
- **The question before a move** has the plan's three sentences where a run of the session was given a note of that very plan and the next run is told of plans; everywhere else the sentence there was, which is always true. It also says that the next runs are told, or no longer told, of the plans of a project, where that has plans that are not finished.
- **A plan does not come back** with a session moved there and back: it is chosen again under **Works On**, and the old notes then stand again unless a summary came between.
- **Left so:** with **Project Plans** off a task's new words are gone from the session's next run, as nothing of a plan is sent then. The estimate of a session's context (`sessions/context`) still counts those words. What the three tools gave stays as it was said.
- **Against its brief:** a sub-agent cannot mark a task, so its parent learns of none of its marks.

### WP-477. A session's own plan

It was the last part of [WP-467](#wp-467-what-agents-are-told) and is a package of its own by the user's word (decided, 26). It changes what works today, and other tools than WP-467 does. It builds on that package: the room for a note, the notes that rest on others, and what is tried. **Until it is built** a session's own plan is given as today, and counts in the room for a project's.

A session has one plan, and most often one agent that carries out all of it. So it is sent by the same thinking (decided, 23), with these differences:

| | A project's plan | A session's own |
| --- | --- | --- |
| Whole | Up to half of its share, and not for one task | Up to the whole of its share, as today: an eighth of the context, where [the room](#wp-467-what-agents-are-told) is there |
| Longer than that | The opening, the sections for every agent, and the list | The opening and the list, in place of a handle alone |
| How it is read | `project_plans` | `read_result`, by its handle as today, and now by a section too |
| A later run | Only what changed | One line, where the text still stands in the conversation |
| Sections for every agent, and **Is Sent** | Yes | No. One agent does all of the work |
| A sub-agent | Reads what it needs by itself | Is handed the document as today, or one section of it |
| Tasks and steps | The task held, whole, and the next ones | All the steps, as today |

**Decided on 2026-12-31, before building:**

- **It is built in two halves:** 477a, what an agent has seen of its plan and that nothing is lost; then 477b, what is sent. In that order nothing can be overwritten unread between them.
  - **The first in two parts since 2027-01-01,** by the rule on a place of its own to stop green: 477a1, the engine and the tools; 477a2, what the window shows of it (**Compare** after Plan first, the timeline's line). Between them the window draws such a question as one that names no version. 477b has nothing of a window and stays whole, and so does WP-467b, which is a sentence in one question and tests.
- **The steps are always sent whole,** as today (2027-01-01, by decision 27). Before that day a part of a long list was to be sent, and whole only where a part would have taken as much.
- **A new plan after an old, finished one is refused once** where a summary took the old text, as the table below has it, and the trial counts how often that happens.

- **Sent once.** Today every later run is given the document again, and the copies before it are sent on. From here a later run gets it only where its text is not in the conversation any more, or was changed by somebody else: after a summary or a trimming, or after **Restore This Version**. One that was cleared is given no more, as today. Else a line says: "The plan document, version 3, stands above as you wrote it." That line is a note that rests on another, and goes by the rule for those.
- **Where the agent changed passages since it wrote or was given the whole,** the line says so too. After several of them the newest text stands nowhere whole, and it is given once more. After **six**, as [tried](#wp-477-a-sessions-own-plan) with the medium and the frontier model on 2027-01-01.
- **`read_result` takes a section** of any stored text that has headings, and gives the list of them where it is asked for that. So a long web page and a long file are read the same way. The first page of such a text names that way.
- **`spawn_agent` takes a heading** beside `plan_document`, and the sub-agent is then handed that section and the list.
- **What does not fit** is left out, and one sentence stands in its place, for the document and for the steps alike: how long it is, that it does not fit this model's context, and how to read it, or that this run cannot. **The person is told too,** by a line in the timeline: today nobody is. What was left out was not seen, so the agent replaces none of it unknowingly. **Changed 2027-01-01** by decision 27: here stood a bound for the steps, with the step at work and the next ones as a form of their own.
- **Nothing is lost that the agent did not see.** Today `write_plan` replaces or clears a document whatever the agent has read of it, and from here it may have had only the opening and the list. So it goes by what counts as [seen](#wp-466-the-agents-tools), as a project's plan does. Where the agent had not all of the newest version:

| What it does | What happens |
| --- | --- |
| Changes one passage | It is changed, as today |
| Gives a whole new text, or an empty one to clear it | Refused, with how long the document is, how to read it, and the word for the next row |
| The same, with `new: true` | It is done. The timeline says that a new plan took the place of version 3, which the agent had not read whole. **Restore This Version** brings that back |
| Ends **Plan first** with an answer that would become the plan | The answer is not kept in its place yet. The question that asks for the approval says so: "This takes the place of version 3, of which the agent saw a part," with **Compare**. It becomes the next version as the person approves it. With nobody to ask it stays an answer, and the document stays |

- **`new: true` is there for a session that goes on to other work.** Without it a small model could never begin a plan after a long old one.
- **The steps go by the same rule and the same word.** `update_plan` replaces the whole list. An agent that was given a part of it is refused that until all of it was in its request, or until it says `new: true`. The old list stays in the timeline.
- **A run without `read_result` does not get it for this** (2027-01-01, decision 27). **Small Model** has none, and is told that it cannot read the rest. Before, the tool was to come with the part, bound to the session's plan.
- **`update_plan` can mark steps by their number,** beside giving the whole list: `marks: [{step: 7, status: completed}]`. So no model writes a long list again to mark one step.
- **What stays:** the note is the same for a whole run, steps that fit are given as today, and so is the line on a plan whose steps are all done.
- **Read first:** `test_plan_given`, `test_agent_plan`, and what a compact keeps of the document and the steps (WP-334).

**What a model makes of it** is tried as in [WP-467](#what-is-tried-and-how-it-is-judged), and judged in the same order, on the medium and the frontier model, with one pass of a small one at the end that is reported and not mended. A session's plan has no **Is Sent**, so two ways are compared: today's, where every later run is given the document again, and this one. With plans of 1,200, 4,000 and 12,000 tokens: going on after three runs, after a summary, and after several changed passages. It is counted how often `new: true` is said, and after which refusal. The figures are written here.

- **Tests:** a document that fits, just does not, and is far too long, at contexts of 32,768 and 131,072; a session's plan and a project's, both long; the steps marked by number, replaced unseen and refused, replaced with `new: true`; the same for a document given in part, and cleared; **Plan first** ending with an answer over such a document, approved, sent back, and with nobody to ask; ten runs of a session whose own plan does not change, which hold its text once; the same after a passage, a summary, a restored version and a clearing; a sub-agent handed one section; a web page read by its headings; every run of a session in no project, which has a plan as any other; **at 4,096 one test** of a document and of steps that do not fit: the run goes on, nothing is lost, and the agent and the person are told.
- **Triggers:** `tool`, `string`, `page`.

**As built, part a1: what an agent has seen of its own plan (WP-477a1, 2027-01-01, `6c4fdc3`).** Reviewed by the lead, and afresh by `tureen-reviewer-sensitive`, which ran no tests. **No migration.** The review found no way to replace anything unseen and no refusal without an exit; of what it found one was of weight, and four mends were made.

- **What was seen goes the way of a project's plan** (`tools.plan_looks`), under two names of its own: the session's document, by its version's number, and the list of steps, by a number made of its text. It is said by the results of `write_plan` and `update_plan`, by the note, by a page of `read_result` of a handle that holds the plan, by a summary's record, and by an answer that was approved or sent back as the plan.
- **Calls of one reply:** what the agent wrote in an earlier one counts, unlike with a project's plan, since nobody else writes a session's plan while a run works. What it read in one does not.
- **A refusal** says how long the text is and the call that reads it, or that this run cannot read it, or that it is too long to be written whole again; and `new: true` each time. Writing the text that is there already is not refused.
- **`marks`** go by the list as it stands for the agent and change nothing but statuses, so they are always taken.
- **Plan first** over a document seen in part: the question carries the whole answer and names the version it would replace. Nothing can change the document while it waits. Where it is not approved, `tureen run` prints the answer alone.
- **`read_result` by sections** works for every stored text, a chat's and an outside client's too, by the same names as `project_plans` (`tools.section_names`, lifted out of it). The first page of a text of up to 256 KiB says how many sections there are; asked for, they are looked for up to 1 MiB. The worst text, nothing but headings, takes 1.7 s and 7.2 s here.
- **A review and a sub-agent** are not told that a project's plan is too long for them: the figure for the session's document is a member of its own.
- **The definitions grew** by about 92 tokens (`update_plan`), 42 (`read_result`) and 21 (`write_plan`), in every agent's run that has them.
- **Left so:** a log of an older build says nothing of what was seen, so there an agent may be refused once. An answer kept with nobody to ask counts as unseen in the next run where it is given by a handle. Both cost one reading.
- **Not tested:** no model was asked; how models take the refusals, `new` and `marks` is for 477b's trial.

**As built, part a2: what the window shows of it (WP-477a2, 2027-01-01, `f29df1e`).** Reviewed by the lead, and afresh by a reviewer that ran no tests. **No migration.** The review found one fault of weight (a comment could be made on the answer, as "version 0") and three small ones; all mended.

- **The card** of a question with `replaces` says so, draws the whole answer, and has **Compare** in the place of **Open Plan** while it waits.
- **The plan's window** has **The answer** among its versions while the question waits, against the version it would replace. Its bar approves it, sends it back or stops. Approved, it becomes the version it was kept as, at the place where it was read; else the newest version is shown. It takes no comments, since those name a version by its number.
- **The timeline and `tureen run`** say of a version that it took the place of one the agent had not read whole, and of a clearing that it took one away. A run has one line for all its versions, so `engine/reader.py` keeps the last `replaces` beside the content: the sentence stays when the same run writes on.
- **Not built:** such a line for the steps. It would go with the first mark, and the whole list is sent nearly always.
- **Left so:** an answer over 256 KiB is cut as it is kept, so that version is drawn anew from the top.

**As built, part b: what is sent (WP-477b, 2027-01-01, `e0c0ca4`).** Reviewed by the lead, and afresh by a reviewer that ran no tests. **No migration.** The review found one fault of weight (steps left out by one summary were put back by the next, which could end the run as too large), one false line, and five small ones; eight mends were made.

- **What a note has of the document** is worked out in `agent.own_note`, from the request as it is built: a line that it stands above, the whole, its beginning and the list of its sections, or one sentence that it has no room. A line names what it rests on, and is cut out of a request that has that no more.
- **Each run's note ends with what to do with the document,** as before. Sent once alone, those words would be lost where a summary takes the older run.
- **A summary keeps the document** only where it takes its text away.
- **`spawn_agent`'s `plan_section`** is enough alone. A heading that names no one section is the call's error, and nothing starts.
- **The person reads one sentence for both reasons:** "The plan is too long to be given to this model whole. The agent was given a part of it." It may be longer than one result where the context would hold it.
- **Left so:** after a compact by hand that took in the text of an older version, a run with the plan switched off has only the passage changed since, and is not told. With the plan on it is given the whole.

**The trial** (2027-01-01, `tools/real/check_own.py`). The earlier runs of a session were a stand-in's, the same each time; a summary and the last run were the model's. What was right was told from the files and the store.

| Tokens of the first request, frontier model | Before | Now |
| --- | --- | --- |
| A plan of about 1,200 tokens, after three runs | 8,951 | 5,503 |
| 4,000 tokens | 24,205 | 8,653 |
| 12,000 tokens | 61,788 | 16,416 |
| 12,000, after a summary | 45,665 | 19,482 |
| 12,000, after four changed passages | 108,772 | 18,062 |

- **Medium and frontier: 59 of 59 right now, and 18 of 18 before.** The medium model's figures go the same way.
- **The text is given again after six changed passages,** not three. With up to five named in the line both models were right in 10 of 10, also where the first had put a rule into another section; after three it took 29,392 tokens in place of 18,062.
- **`new: true`** was said only where a new plan had been asked for, each time at once and after no refusal. Nobody was refused. Given a part, both models read the section they needed before they changed it or worked by it.
- **The small model** (`gpt-5.4-nano`, one pass): 8 of 10 now, 4 of 5 before. It missed the rule from another section both ways. Once it looked for the plan among the files and changed nothing. Once it was refused, and then said `new: true`, rightly. Reported and not mended.

### WP-468. A project's diagrams

**It is L and built in two halves** (the user's word, 2027-01-01; it was M here): a migration, a tool, calls of the engine and a card.

- **468a:** the store, what an approval holds of a diagram, the copy of a session's plan with its diagrams, and the engine's calls.
- **468b:** the tool, its question and what one yes covers, the card.
- **Both are reviewed by `tureen-reviewer-sensitive`:** the first changes what an approval holds, the second what is allowed without asking.
- **Where the source puts four details:** which run made a diagram is kept in 468a's table, since a run may write more versions than are kept. What an unfinished run has read is held back in 468b, since only the tool's results say it. A project's diagram is never given by `sessions/diagram`, which an agent's command and an outside client may read. A session's own approval names the session's diagrams alone, as today.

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

**As built, part a: the store, the approval, the copy and the calls (WP-468a, 2027-01-01, `9d58ec5`).** Reviewed by the lead, and afresh by `tureen-reviewer-sensitive`, which ran no tests. **Migration 71.** The review found no path that removes a version an approval names, and no refusal of the copy that leaves anything behind. Two findings were of middle weight, on what the store lets its callers know; four mends and one of the lead's.

- **An approval names what was on the screen.** `projectPlans/approve` is given the version of each diagram as shown. In its transaction each must be the newest, or the one this plan's approval of the same version names; else nothing is approved, and the words say that a diagram was drawn again or removed since.
- **Who made a diagram** (`made_in`) is the run that drew it first, or again after an agent's removal. One the person removed is nobody's, so that a yes for "every diagram this run makes" (468b) never brings it back. A copied one is nobody's either.
- **A writer is told of a removal** as of any newer version.
- **Removing** is a version with no source: the name and its numbers stay until the project goes, and a name that was removed is free in a copy.
- **The copy** refuses a taken name with all of them at once. A name is another one, or the project's own. It refuses a new name that a block of the text already has, since that block would come to show it.
- **A notice of its own,** `projectDiagrams/changed`, with the names: a drawing changes nothing in a list of plans.
- **Left so:** a name that comes into use also fills a block of another plan that showed none. Removed diagrams have no bound (468b bounds what one run makes). A session moved out of its project shows that project's diagrams no more, and the question before the move does not say so.

**As built, part b: the tool, its question and the card (WP-468b, 2027-01-01, `7e00240`).** No migration. Reviewed by the lead, and afresh by `tureen-reviewer-sensitive`. **The review found one fault of weight:** a yes given by a diagram's id outlived the person's removal of it, so the agent could draw it again unasked. Six mends.

- **The two kinds of yes are compared by keys of different form** (`PlanChange.covered`): a plan's is the project and the plan, a diagram's has a word of its own before them, and a question keeps a diagram under `changesDiagram`, a member of its own. The review found no place where they meet, in a log of an older build neither.
- **One the person removed asks each time it is drawn again,** whatever was allowed before (`PlanChange.again`), and the card says "You removed this diagram in version 3." The yes to that covers its later versions, until the person removes it once more.
- **One that an agent removed** counts as made by the run that draws it again.
- **There is no handle for a long source.** It is read by pages, and a page ends in the same place whatever was read before.
- **The switch is the one of the plans,** so a saved agent's list leaves the tool out with the plans' or not at all.
- **Three drawn in one reply show three cards** ([point 38](open-points.md)), and both larger models draw them so. The table above holds for calls of later replies.
- **The comparing on a card is given up after two seconds,** a plan's too: 20,000 short lines of 110 kinds took 2.7 s here.
- **It costs 344 tokens** in each request of a run with **Project Plans** on. At a context of 4,096 the note of a later run then left out how many tasks are done, and says so. The old test that showed it was given room: the plans' tools alone, and 20 tokens kept for the reply.
- **Tried with real models the same day** (`check_plans.py diagrams` and `redraw`, one run each, $0.013 at OpenRouter; OpenAI gives no cost):

| Model | A plan with three diagrams | A step added to a diagram that was there |
| --- | --- | --- |
| `gpt-6.2-sol` | Right: three drawn, then the plan that shows them. Four cards | Right: read, then a passage |
| `meta/muse-glimmer-1.5` | The same. Four cards | The same |
| `mistralai/ministral-3b-2512`, the small pass | Wrote the session's plan in place of the project's, and was refused five names that were no names | Drew the session's own diagram and left the project's as it was |

- **Not tested:** the worst case of the comparing.

### WP-469. The window of a project plan

**Built in three parts** (the lead's cut, 2027-01-01, from a map of the source; this section gave no halves). The first and the third are each a window of their own to look at, and the engine's part between them is small and is read by [WP-470](#wp-470-plans-on-the-projects-page) too.

- **469a, the window and the document:** the interface, a plan's document with no session open, approving, diagrams, links, finishing and deleting, and the measurement. No change of the engine.
- **469b, what the engine has to say:** who works on a plan and by which version, how the last run of a task ended, which tasks changed since the approval, a note's share, and a notice when an agent is given a newer version. No call gives these today. So **`call`** is a trigger too.
- **469c, the tasks and who works:** the tasks, **Sessions**, **See** and **For Every Agent**.

**Where the source has it otherwise:**

- **Write a Document** comes with the editor ([WP-471](#wp-471-the-editor-and-comments)), and **Start Agent** with [WP-472](#wp-472-start-an-agent). Until then a plan with no document only says so.
- **A task keeps no older words,** so **See** shows a reworded task as it is now.
- **A project's diagram had no window for its Open.** It is made in 469a, and WP-470's list uses it.
- **The same text with a newer diagram** is approved by taking the approval back first ([point 37](open-points.md)).

**From WP-468a:** **Approve** sends the version of each diagram as it is shown (`named_diagrams.read_project` gives them), and a refusal with `diagramsChanged` draws the plan again.

**First, the window that is there:** what it takes from its tab is put behind one small interface, with the session's plan as the first of two that fill it. That part changes nothing a person sees, and is proved by the tests there are.

- **One window for each plan,** which stays when a tab is closed. It closes when the plan or the project is deleted.
- **What it has from today:** contents, versions, comparing, restoring, copying, saving with pictures, the banner for a version written meanwhile.
- **Always in view,** without opening a menu: which version is shown, which one is the newest and which is approved, whether the tasks have changed since, who is at work, and whether the editor has text that is not saved (WP-471).
- **What is new:**
  - **Who wrote a version:** an agent, with its session and **Show**; **you**; or **from a session's plan**. An agent's version that no card showed before says so.
  - **Approve Document Version,** and what is approved, in the bar at the bottom. **See** lists the tasks that were added, taken out and reworded since.
  - **Tasks** in the column: ticked, added, reworded, moved, taken out and brought back by the person. **In a plan with no document they take the whole window,** with **Write a Document** at the top.
  - **A task opened** shows its section, with **Go To**, and its result, with who wrote it and [what it was done by](#wp-465-the-store). Where the section has changed since, **Compare** shows both texts. The person chooses the section from the document's headings, and can write or change a result. One without a result has nothing there.
  - **Links work.** One to a heading of this document goes there, one to another plan opens its window at that heading. **Linked Plans,** in the column, lists the plans this one leads to and those that lead here. A link to a plan that is gone is drawn as words, and says so. A link to a file stays words: Tureen opens no file by a document's word.
  - **For Every Agent,** in the menu of a heading under **Contents**, marks that section, and a sign beside the heading shows it. Below the contents stands about how many tokens the marked ones take together, since every agent of the plan is sent them. Where that is more than a quarter of a note's share for the model the project begins with, it says that some will only be named to it as required reading.
  - **Sessions** that work on the plan, each with its state, with **reviews task 5** where that is what it does, and with the version it uses.
  - **Mark as Finished**, **Reopen** and **Delete…** in its menu, by the rules of [WP-465](#wp-465-the-store).
- **A long document is measured first:** the time to draw 64, 128 and 256 KiB, and to go from one version to the next. Where 256 KiB take more than a second, the window draws what is in sight and then the rest. The measurement is written here.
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
- **A task changed in two windows at once** goes by its revision and the number of its state. The second change is not made, and the person sees both texts, or both marks and who made the first.
- **The person's change of a task asks nothing.** A run that holds or reviews that task is told with its next request ([WP-467](#wp-467-what-agents-are-told)). Any other finds it when it reads or marks the task.
- **By the keyboard and to a screen reader:** a task's state, number and session are said in words, and a task can be moved without dragging.
- **Tests:** the session's window as it was; a plan with no document, and one with no tasks; a version written while it is open; a task ticked here and by an agent at the same moment; one ticked in one window and opened again in another; a task done by an older text of its section; each state a task can show; a version written while two agents work, one of which then reads it; a task reworded from the page and the window; approved, then tasks added and reworded; a delete refused, and the plan marked finished in its place; the last session deleted; a link to a heading, to a plan, to one that is finished, renamed and deleted; two plans that link to each other; a section chosen, gone and named twice; a result of an agent with Markdown in it, shown as text; a document of 256 KiB; right to left, and a narrow window.
- **Triggers:** `module`, `string`, `page`.

**As built, part a: the window and the document (WP-469a, 2027-01-01, `17a7a15`).** No migration, no change of the engine. Reviewed by the lead, and afresh by `tureen-reviewer`, which found nothing heavy; nine mends. The old tests of a session's window pass unchanged.

- **One base with two sides:** `plan_window.PlanWindow`, and a module each for a session's plan and a project's. The project's windows are kept by the main window, one for each plan and each diagram, and opened from elsewhere by two actions of the application, which do not raise the main window.
- **What opens it now:** **Open** over **Works On**, also while a run works; a run's line of a project's plan, and of a diagram; a link.
- **Approve Document Version** is offered only once the version chosen is the one drawn and the words beside it name that version. The review had found a moment in which a press approved the version just drawn under words about the one before.
- **Links** are made by this window alone: a view is told which addresses are links and whom to call. In every other view the text of a model makes links to the web and nothing else, as since WP-318.
- **The headings drawn and the sections listed** are paired in order, by their words, their size, and whether they stand in a quotation or a list (`plan_sections.paired`).
- **Take Approval Back** is the button the page did not name.
- **Measured under X11, in seconds,** with this page cut to length, and prose and code alone. Where 256 KiB took over a second, the window now draws what is in sight and then the rest:

| First drawing | All at once, before | In sight | Whole | Longest hold of the window |
| --- | --- | --- | --- | --- |
| This page, 64 KiB | 1.19 | 0.18 | 1.33 | 0.17 |
| 128 KiB | 2.02 | 0.17 | 1.93 | 0.15 |
| 256 KiB | 4.08 | 0.19 | 3.82 | 0.19 |
| Prose, 256 KiB | 3.15 | 0.08 | 3.25 | 0.11 |
| Code, 256 KiB | 0.93 | 0.06 | 4.13 | 0.15 |
| This page compared, 256 KiB | 4.34 | 0.22 | 3.69 | 0.15 |
| Code compared, 256 KiB | 1.77 | 0.08 | 9.74 | 0.15 |

- **The next version** of this page is there in 0.16 s at 64 KiB and in 0.36 s at 256, changed at its top or at its end. Code is whole later than before, since each frame lays out again what stands.
- **Left so:** a project's diagram window does not say which version a plan was approved with; an approved diagram that was removed since says nothing; the line of changed tasks has no **Open** (469c).
- **Not tested:** anything by eye, and the translations, which no speaker has read.

**As built, part b: what the engine has to say (WP-469b, 2027-01-01, `3fb1535`).** No migration and no new call. Reviewed by the lead, and afresh by `tureen-reviewer`: one finding of middle weight, three small ones, four mends.

- **`projectPlans/get` has four members more:** `workers` (each session with its state, what it is there for, its run and the highest version that run was given, read or wrote) with `workersMore`; `last` of a task in progress that no run holds; `approved.changed`, the numbers behind the counts; and `noteShare`.
- **Who is at work** is a worker with a run (`taskId`), and not one whose state says so: a session may be at work on another plan than the one it is set to.
- **`noteShare` asks no host.** It is null where only a guess of the context is there. The review found that it read through the logs of up to 200 old runs at each look at a plan, for a host that says its context only once a model is loaded; what was learned is now kept until an agent's run ends.
- **The windows are told** as a run on a plan, a review and a compact among them, is made, begins, waits, goes on and ends; as it is given a newer version, once that is in its log; and a plan's notice names the plans whose links changed with it.
- **Which plans are told beside the changed one** is asked apart from the change: a fault there fails nothing.
- **Take Approval Back** names the version the person was shown, and is refused where another is approved by then.
- **Measured:** 37 ms for a read with ten runs at work of 2,000 events each, and 5.8 ms with fifty sessions and nobody at work.
- **Not tested:** the telling of plans by the activity's sweep.

**As built, part c: the tasks in the window (WP-469c, 2027-01-01, `55024ff`).** No migration and no new call. Reviewed by the lead, and afresh by `tureen-reviewer`: three findings of weight, five of middle weight, seven small ones, fifteen mends.

- **The tasks** are one list, beside the document or in place of one, and it moves into the column with the text being written as the first version comes. A row is kept and drawn again in place.
- **The words of a state** are in `task_states`, with no widgets, for the project's page too.
- **Changes go one after the other,** each from what the person was shown. The review found that an agent's result could be saved over unasked: an own change is answered with the task as it is by then, and the window took all of it for seen. It now moves on only as far as that change accounts for.
- **Save All the Same** is a button of its own. Ctrl+Enter does not press it, and a press that began before the refusal, or the second of a double click, does not count.
- **Told to the agent** is said of a mark either way, other words or section, and a task taken out or brought back, with **Stop Agent** as long as that run holds the task.
- **Settled by the lead, and the user's to overrule:** closing the window asks where a task's text is not saved. Nothing is asked as Tureen quits, or where the plan is deleted elsewhere.
- **Mark as Finished** names four groups: at work with a task, at work without one, in the queue and not to begin, in the queue and still to begin. A finished plan ends only the queued runs that are to do a task.
- **See** shows each task as it is now: a task keeps no older words.
- **Measured on X11:** 100 tasks open in 0.39 s, a redraw with nothing changed takes 2 ms, 500 headings open in 0.9 s.
- **Not proved:** whether a screen reader says a note that arrives with its words; paused, waiting and queued were shown from a made-up plan, not from real runs.

### WP-470. Plans on the project's page

**From WP-468a:** the dialog of **Make Project Plan** offers, for each name in `diagramsTaken`, another name or the project's own (`projectPlans/copySession`, `diagrams`); each refusal names its `diagram`.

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
- **New Plan…** asks for a name and opens the window, empty. **New Plan from File…** comes beside it with [WP-476](#wp-476-plans-from-files-and-files-from-plans).
- **Diagrams,** after **Plans**: the project's, each with its version and the plans that show it.
- **The page follows** as plans change, and reads them in the one read it has for its overview. **That is the page's own read on its worker, and not the call `projects/overview`** (the lead, 2027-01-01): any caller may have that one, and a plan is told of to the window alone.
- **The person removes a diagram here,** as [WP-468](#wp-468-a-projects-diagrams) says one can; that section named no place for it.
- **Tests:** no plan; twenty; a plan of each half alone; a session's plan made the project's, twice, with a diagram's name taken, and with the name taken while the question is open; an open row as its tasks change state; each of the four the row can say of its document, and an approval taken back; the focus kept as a row goes; the read measured with 50 plans of 100 tasks.
- **Triggers:** `call`, `string`, `page`.

**As built (WP-470, 2027-01-01, `b68514b`).** No migration and no new call. Read by the lead, as an M is; nothing to mend.

- **`projectPlans/list` takes `overview`,** and then says of each plan that is not finished who is at work on it, its next five tasks and how many more are not done. No document is read for it. **Measured** with 50 plans of 100 tasks: 25 ms with nobody at work, 45 ms with ten unfinished runs of 2,000 events each.
- **The words** of a state, of who works and of a version are `task_states`', as in the plan's window.
- **An agent at work with none of the five tasks shown,** one that reviews for instance, has a line of its own.
- **In Sessions** has the sessions whose plan has a step left, as **Unfinished Plans** had. One with a document alone is copied from the panel or the plan window.
- **Make Project Plan is one dialog** for its three places. Where the project has a diagram of the same name, it asks of each, and nothing is chosen beforehand.
- **A run at work as its session's plan is copied** keeps what it began with and is told nothing. A step in progress becomes a task that is **Interrupted**, until the session's next run takes it back.
- **The next run is told once** that the plan began as the session's own, in the first note it gets of it; nowhere else was it said.
- **No Start Agent yet:** WP-472 puts it at the free tasks.

**The wide run of the set (WP-465 to WP-470),** since the set changed how the window is told of things and added many window tests: three CI runs with `[arm]`, and each window test file the set changed, whole, under the delay aid. What came of it is in the [baseline](baseline.md).

### WP-471. The editor and comments

**Built in two parts** (the lead, 2027-01-01): a, the editor, with the text that is not saved kept in a table of its own (migration 72, which only adds); b, the comments. The section had room for no migration, but a text that outlives a restart has to be kept somewhere, and a draft is a session's. **Start an Agent With These** comes with [WP-472](#wp-472-start-an-agent), which is built after this one.

- **Edit,** in the plan's window, turns the text into its Markdown, in a plain editor that marks headings, lists and code by colour where GtkSourceView is there. **Preview** shows it drawn, with its diagrams, and which of them are faulty.
- **Link to a Plan…** puts in a link, chosen from the project's plans and their headings, so that nobody has to know a number.
- **Save** writes a version **by you**. **Cancel** asks where something would be lost. A text not saved is kept over a restart, and the window's bar says that it is there.
- **A version written meanwhile** is said before saving, with **Compare**. Saving is still possible, since the other's version is kept too, and **Compare** shows both.
- **Only a project's plan.** A session's stays as it is, changed by its agent.
- **From [WP-469](#wp-469-the-window-of-a-project-plan)** (the lead, 2027-01-01): closing the plan's window asks where a task's words or its result are half written, and nothing is asked as Tureen quits. What is settled here for a text of the document over a restart is settled for those too, or said not to be.
- **Comments** work as in a session's plan. They are kept with the plan until they are sent, and one button says where they go:

| When | The button |
| --- | --- |
| One session's agent is at work on the plan | **Send Comments**, to that run |
| Several are | The same, with a choice of the session |
| None is | **Start an Agent With These**, as in WP-472, the comments being its task |

- **Tests:** an empty plan written by hand; a text over the bound, said as it is typed; a faulty diagram; saved after another's version; Tureen ended with a text not saved; comments sent to one of two runs, and to one that ends meanwhile; no GtkSourceView.
- **Triggers:** `module`, `call`, `string`, `page`.

**As built, part a: the editor (WP-471a, 2027-01-01, `255ac98`).** **Migration 72,** a table that is only added. Read by the lead, and afresh by `tureen-reviewer-sensitive`, though an M asks for no review: the part had grown to an L's size, and two may write at once. **The review found two faults of weight,** three of middle weight and three small ones; nine mends.

- **A text that is not saved** is one row for a plan (`project_plan_texts`), with a revision that is never used again. Two calls, the window's alone. **Save** takes it away in the transaction that writes the version.
- **Of weight, mended:** a text refused just as the editor closed was thrown away, also after **Keep for Later**; and a **Discard** that failed had let the text go already, and could block the quit. Closing now waits for the answer, 30 seconds at most, and nothing is let go before a call has succeeded.
- **The editor's text is one entry more among the versions,** so its preview and its comparing are the window's own.
- **Save All the Same** stands in the place of **Save** where a newer version is there, also for a text begun from an older one.
- **Two windows on one text** (two Tureens, seldom): the person chooses **Keep This Text** or **Use the Other Text**, and the line says what each does. There is no comparing of the two.
- **Settled by the builder and kept:** brackets in a link's words are written as `&#91;` and `&#93;`, since `\[` begins a formula where a plan is drawn; in the link dialog the headings of the plan being written are those of its text as it is now.
- **Nothing is asked as Tureen quits:** a text over 512 KiB, or one that stands against another window's, is lost then, and the page says so.
- **Found on the way and mended:** the list of versions ended the process where a choice in it changed the list, in the session's plan window too.
- **Measured on X11 with 256 KiB:** opens in 0.53 s, a key takes 0.34 ms, keeping 12 ms, the preview 0.62 s. At most 50 diagrams of a text are looked at for faults.

**As built, part b: the comments (WP-471b, 2027-01-01, `58c4929`).** **Migration 73,** a table that is only added. Read by the lead, and afresh by `tureen-reviewer-sensitive`, which found nothing of great weight, two things of middle weight and five small ones; twelve points mended.

- **A comment is sent once the agent has read it.** The first build had the window send the message, as the lead's brief said, and took the comments away as the run had taken it. A run that was stopped or failed before its next turn drops such a message, and no view draws it. So `projectPlans/sendComments` marks each comment with the run and the message's id, and what became of it is worked out from the store at each read: read, and gone; on its way; or there again, since the run ended before.
- **That holds over a restart and in a second window,** and made a way of asking whether a message had arrived needless.
- **Of several agents none is chosen for the person,** and one that goes is not replaced.
- **A run on a ChatGPT plan that another connection started** takes no message from this window, and is not offered (`takesMessage` goes by `_steer`'s own test).
- **Kept as built:** a run whose host fails writes what was waiting into its log as it ends, so the comments count as read and stand in that session, unanswered. What was said here of a message taken in the moment a run stops to ask or to pause is mended: see [Late mends](#late-mends).
- **Left as it was:** in a session's own plan window the focus goes to the next **Remove** after one is pressed, which an old test holds. `plan_comments.find` is slow on a passage of one word over and over, about a second in 256 KiB.
- **No Start an Agent With These yet:** [WP-472](#wp-472-start-an-agent).

#### Late mends

**Made on 2027-01-02, before the first part is merged,** on the user's word, from two late reviews of what no fresh reviewer had seen: WP-470, the mend of the stored run, WP-473b, and how comments are sent. Points 1 to 5 were then read afresh by `tureen-reviewer-sensitive`, which found them right and no deadlock, one thing of middle weight that was new with them and five small ones; eight more points were mended. Each mend but the sentence on the page began with a test that failed.

- **No comment is lost or left locked by a run (`4b01f91`).** They are the plan's again, and the windows are told, where the run pauses or stops to ask before it was given them (`Engine.message_dropped`, last in `_Run.step`); where it is stopped before it began, and where its session is deleted before it began or as it begins (`_Run.open_stretch`); and for what a crash left, as the daemon starts (`_comments_left`). A message with no text, cut off by a Stop, was not read (`_READ`). What comes while a run comes to rest is taken until nothing is left, an ordinary message too (`AgentKind._take_all`).
- **Two decisions of the lead are taken back by it:** that comments count as read where a run is stopped in the queue, and that those dropped at a pause stay locked until the run has ended.
- **A run that is stored is begun (`e153c2b`),** whatever fails between its commit and the queue, a compact too, and its sender is answered with what was stored (`Engine._just_stored`). The first form told the sender of a fault; the review saw that a new tab would then have offered **Run** again and made a second run. A session whose deletion fails takes messages again.
- **Two handlers** caught `EngineError` where the store raises its own; they catch what comes now.
- **Make Project Plan (`ed37dff`)** keeps saying why it cannot be made as a name is typed. And `documentation/projects.md` says when a plan is open by itself.
- **Beside the list, by the lead (`2614c7d`):** what the model manager says under **Fallback Models** could be of an older choice. It had failed a test on CI twice.
- **Left as it is:** a Stop in the instant a worker begins a run, its session kept: the comments count as read and stand in that session, and no request was made. A plan read by a window between two writes as its session is deleted. A few instructions between `end()` and what `step` does after it. And a deletion that fails on a read before its write, or whose run could not be stopped in time, leaves the session refusing messages until a restart.
- **The rest of the two reviews** is in [open-points.md](open-points.md), points 42 to 45 and **Not tested**.

### WP-472. Start an agent

- **Start Agent…** in the window, for the plan or for one task, and beside each free task on the page, with no menu to open first.
- **It opens a new agent's tab** in the project, with the project's defaults, working on the plan, and with the task written out: "Do task 5 of the project plan 'Release 1.0': …". The person reads it, changes it, chooses the agent and the model, and presses **Run**. **Nothing starts by itself.**
- **The task's section is named in the message** and given by the note as the run begins ([WP-467](#wp-467-what-agents-are-told)), so that the message stays short and the section is the newest. **Is Sent** in the tab says how many tokens that is, before **Run** is pressed, and which of the sections for every agent are given and which only named.
- **The task is held as Run is pressed,** and marked in progress as the run begins to work, by [the hold](#wp-465-the-store). The tab names the task above the editor, and the person can take it off there. Then the run holds nothing, and works on the plan.
- **A task that changes while the run waits in the queue** is looked at again as the run begins ([WP-465](#wp-465-the-store)). Where that asks, the question is in this tab, and the page shows the task as **Waiting for you**.
- **Where the task cannot be held any more,** the message stays and the tab says why: another agent has it, with **Show**; it is done; or it reads otherwise now, with the new words. **Run** can then be pressed again.
- **A task another agent has** offers **Show** and **Start a Review Agent**, and no second agent to do it. A task that is done offers the review too.
- **A review agent** works on the plan, holds no task, and is told what a reviewer is told ([WP-467](#wp-467-what-agents-are-told)). Its message asks it to look at what was done for task 5, by its section and its result, and to say what is missing. It can take and mark no task, that one or another. It can add tasks for what it finds, which asks.
- **What a reviewer may do is on the tab before Run is pressed,** beside **Reviews task 5**: "Can read the project's folders. Changes no file." with the switch **May Change Files**, off to begin with, also where the agent chosen has file tools and its folder is trusted. The person can turn it on there, before a run and between two, and never the agent. It is kept with the session. Below it stands which outside servers the agent may use, since those are not held by it. Where commands cannot run in the sandbox, the words are "Changes no file, unless you allow a command that does."
- **Taken off its review,** the session works on the plan as any other, and the tab says that it may change files and commit from then on. That is the way for a reviewer that is to finish the work.
- **A task whose agent has ended** is free, and **Start Agent…** says who had it last.
- **So one plan serves several models:** one writes it, another builds a task, a third reviews. Each session is listed with the plan.
- **Tests:** a plan with no tasks; a task done, in progress and taken out; two tabs opened for one task, and **Run** pressed in both; a task reworded between the opening and **Run**; a run stopped in the queue; a task taken off the tab; a review of a task at work and of one done, each with free tasks in the plan; a task reworded, marked done and taken out in the queue; a reviewer with file tools, a trusted folder and an outside server, what its tab says and what it can do; the switch turned on, and the review taken off; an agent with **Project Plans** off; a project whose folder is not granted; an archived project, which offers none; defaults that need a question (WP-436); two agents on two tasks in one folder, which shows the line of WP-440.
- **Triggers:** `call`, `string`, `page`.

**As built (WP-472, 2027-01-01, `060dd0e`).** No migration. An M by the table that grew to the size of an L, so it was read by the lead and afresh by `tureen-reviewer`, which found three things of weight, four of middle weight and five small ones; thirteen points mended.

- **Where it is:** `TureenWindow.new_agent_on_plan`, the messages in `plan_messages`, the line over the composer in `widgets/task_line`, drawn by `works_on.WorksOn`, which reads the facts and says from them why no run would be made.
- **No run goes by words the person was not shown.** Each send names the revision that is shown, a review's too. What the store has of a draft stays as it was until a run is made, and `nextWork` says what the session's last run went by (`was`): so a change is said again after a restart, and where the tab was closed. A press of **Run** within a second of a change being shown does not count.
- **A send for a task is refused where the session is there for none now** (`PlanGone`, `WorkChanged`). Before, a tab that said "Changes no file" could have begun an ordinary agent, the plan deleted in the moment before.
- **May Change Files** says "Its git tool commits nothing" and no more: a script or `make` that the person allows outside the sandbox can commit. What the engine allows is as it was.
- **The mode of commands is told** (`Engine.mode_decided`): an open tab said "Changes no file." after the sandbox had been switched off in Preferences.
- **Start an Agent With These** carries the comments' ids in the send that makes the run, and marks them in its transaction. One goes only where what it is on and its words stand together in the message still (`plan_comments.standing`); in doubt it stays with the plan.
- **A run stopped while it waits in the queue** counted as having read them. That was the lead's decision and wrong by the package's own rule, since no agent had: they are the plan's again now, and stand in its session's first message too ([Late mends](#late-mends)).
- **Left as it is:** the switch alone is not bound to a send, so a second window that turned it on in the instant before **Run** would not be noticed. `_offer_button` in the plan's window asks `has_focus()`, which says no in a window that is not active, so that the focus can stay on a button that goes; the new buttons go by `handed_on`.

### A run that was stored and then forgotten

**A fault the user found by reading, mended by the lead on 2027-01-01 (`7fe3965`),** a commit of its own between WP-472 and WP-473. It was real: each of the tests below failed before the mend.

- **What happened:** `start_run` had committed, and then something else in the same job failed. The engine took the run for one that was not stored: it dropped it, removed the files of its attachments and said "The request could not be stored". The row was there, so the session refused the next message as busy until the daemon started again.
- **In four places and not two:** the session's settings and the move to the history, as a message starts a run; the settings again as a compact starts; and the files of the sent draft, which `start_run` itself removes after its commit.
- **The mend** is the first of the two ways the user named: both writes are in the run's own transaction (`start_run(…, settle=, to_history=)`). In the job itself nothing is left after the commit that can raise: what follows there puts notices into queues in memory. **The lead wrote here that nothing at all is left, which was not so:** behind the job, and before the run is queued, the run is read from the store again, and that can fail. A late review found it; it is mended with the [late mends](#late-mends).
- **A file that cannot be removed** is logged (`ArtifactDatabase._unlink`). As Tureen starts it tidies such files, and one that could not be removed then stopped the start: it does so no longer.
- **Tests:** the database itself refuses the write, by a trigger, so that they hold for whatever way it is written. `test_project_models` (a message, a compact, over the socket too), `test_cli_activity` (the history), `test_engine` (the file, and the start).

### WP-473. The command

- **`tureen projects plans PROJECT`** lists the plans: name, how far, approved or not. **`--all`** has the finished ones too.
- **`tureen projects plan PROJECT PLAN`** prints the document in Markdown and then the tasks with their marks and results. PLAN is a name or a number. **`--version N`** prints an older one, and `--json` is there for both.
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
- **From WP-466 and WP-468b:** a run's own log (`events/read`) gives a program an agent started each call's arguments and results whole, those of `project_plans`, `write_project_plan`, `update_project_tasks` and `draw_project_diagram` among them. `plan_work.untold` takes out only what names a task. The rule here is for that call too.
- **Tests:** a name that is near; a plan with one half; hidden characters in a text; an archived project; a command an agent started, for its own project, for another and in a session with none; one that detached itself from its parent; each way a command is started, with what holds there written into the package, the last row of the table among it; a session moved while its command runs; a server Tureen started.
- **Triggers:** `module`, `call`, `string`, `page`.

**Read first, and found (the lead, 2027-01-01, from a mapper's reading of `58c4929`).** What is marked untried is a reading of the source and no trial.

| A command of an agent | Reaches Tureen's daemon | Its run can be told |
| --- | --- | --- |
| Native, in the sandbox | No: the runtime folder is hidden from it | - |
| Native, where it asks by rule and runs without the sandbox | Yes | Yes, by its parents, but for one that detached itself: its parent is then the daemon, and it is told of no plan |
| In the Flatpak's sandbox | No: the socket's folder is not there | - |
| On the host, from a Flatpak | No: it runs in the host's bubblewrap, with the runtime folder hidden | - |
| A program of an outside server | Where the server runs without a sandbox | No: one process serves every run, so it is told of no plan |

- **The last row of the section's table has another example, then.** What Tureen cannot see that it started is native: a program started by `systemd-run --user` or by a service of the bus (measured in D14). It counts as the person's.
- **Built in two parts:** a, the caller's run, the plans' calls by caller, and the command; b, the logs.
- **Decided by the user on 2027-01-01** (points 39 and 40):
  - **The logs of other projects:** the calls, results and questions of the four plan tools are kept from an agent's command. Messages, answers and titles that quote a plan stay as they are today, since nothing marks that they do, and the user's page says so. The user's words: "Go with your suggestion."
  - **A command of an agent that is not given the plans itself,** in a recipe's run or where **Project Plans** is off, is told of none, as its agent is. The user's words: "build the narrower way". The section's table above is narrower by that.
- **The refusal** is said of the project, which the command names itself, before any plan is looked for: so it tells nothing of a plan.

**As built, part a (WP-473a, 2027-01-01, `3a0c5fa`).** No migration. Read by the lead, and afresh by `tureen-reviewer-sensitive`, since it opens three calls that were the window's alone. Nothing of great weight, two points of middle weight, three small ones; four mended.

- **Who asks:** the shell tool hands its run down (`peer.ForRun`: the run's id, and whether the agent that asked is given the plans), `reaper.spawn` keeps it beside the child with a pidfd, and the server finds it by the caller's parents, walked once more after the look-up (`peer.run_of_peer`). `Caller` has `run` and `given_plans`, which nothing a connection says of itself can set.
- **One place says who may:** `Engine._plans_refusal(caller, project_id)`, by three reasons in this order: it cannot be told for which agent; its agent is given no plans; they are another project's. It is asked before a plan is looked for.
- **By the agent and not by the run alone:** a sub-agent started without **Read Project Plans**, or a recipe as a sub-agent, is given none, and neither is its command. The first build went by the run.
- **An agent's command is not given** the comments, a text that is not saved, the note's share or the list of who works on the plan, and nothing is written for it. A task names the session that has it, as the agent's own tool does.
- **Where the kernel gives no pidfd of a socket's peer** (before Linux 6.5) no run can be told, so an agent's command reads no plan there.
- **A window that an agent's command started** is such a caller too. It says so in the plan's window and in the **Plan** panel, and shows nothing of the plan.

**As built, part b: the logs (WP-473b, 2027-01-01, `c628aed`).** No migration. Read by the lead alone: it only takes away.

- **What is kept back** of each call of the four plan tools: its arguments, its result with the facts, the question, what was answered beside the option, its line in the timeline, and the line a trimmed result leaves. Words stand in their place, and arguments are `{"notShown": "…"}`, so every client still reads the log. That the call was made, the tool, how it ended, its times and its figures stay.
- **Where:** `events/read`, `events/subscribe`, `sessions/read`, `runs/get`, `GetTask`, `ListTasks`, `SubscribeToTask` and `sessions/context`, by `plan_work.KeptBack` and `kept_back_details`. Who may read is asked of `_plans_refusal`, with the project the **read** run began in. `artifacts/read` needed nothing: the four tools store none.
- **The calls are known the other way round:** the ids of the other tools' calls let a thing through, so that in a run that used one of the four whatever has no known start is kept back. In a run that used none, nothing is.
- **Left as it is:** a session moved from one project to another may, in a later run, trim a result it read before; that line names a section and the number of the other project's plan, and a command of the new project's agent is given it. An answer's message names the plan's id, the task's number and its revision, and no words. A draft opened by **Start Agent…** holds the task's words as the person's message.

**Where this run of building ends, the user's word of 2027-01-01:** after WP-473 in both parts, the [mend of a run that is stored and then forgotten](#a-run-that-was-stored-and-then-forgotten), and [WP-474](#wp-474-the-pages-and-the-last-checks), part a.

### WP-476. Plans from files, and files from plans

**It is built in two halves:** from files (476a), then to files (476b). It uses the window and its comparing (WP-469), the project's page (WP-470) and what the editor does with a version written meanwhile (WP-471).

**From a file**

- **New Plan from File…** on the project's page takes one Markdown file or several, by the desktop's own chooser, so that no folder has to be granted for it. Each becomes a plan of its own.
- **A window lists them before anything is kept:** the name, which is the first heading or else the file's name and can be changed; the length; and what stands in the way, such as a name that is taken, more than 256 KiB, or a text that is not UTF-8. A file that cannot be taken is left out, and the window says why. The others are brought in together, all or none.
- **The text is kept as it is,** but for the cleaning that outside text gets, with what stands before its first heading. It is a version **from a file**, with the file's name, and is not approved by being brought in.
- **Links between the files chosen together** become links between their plans, at the same headings. A link to any other file stays as it is written.
- **Pictures beside a file** are not brought in. The window says how many there are.
- **Make Tasks From Headings…** is offered then, and later in the menu of any plan's window. It lists the document's headings, and the items of its lists that have a box. The person ticks those that are to be tasks; nothing is ticked at first. A heading gives the task its words and its section. A box that is ticked in the document gives a task that is done. There are 100 at most, and the document is not changed.
- **New Version from File…**, in a plan's window, brings a file into a plan that is there. The two are compared before it is kept.
- **A file that Tureen wrote,** here or on another computer, is known by its comments. Its document is taken apart as by **Take It In**, and its tasks are offered with their marks and results.

**To a file, once**

- **Save as Markdown…** stays what it is, and can add the tasks and their results.

**To a file, kept up to date**

- **Mirror to Folder…** The person chooses one folder for the project, such as `docs/plans`, and which plans are mirrored there. **New plans too** is off to begin with. A plan brought in from a file can be mirrored to that same file instead.
- **The plan in Tureen is the original** (decided, 1), and the file is a copy. Tureen commits nothing: the file is a change in the repository like any other.
- **What the file holds:**

| Part | How it is written |
| --- | --- |
| At its beginning | A comment, after whatever stands there for other programs: `<!-- Tureen project plan 3, approved document version 12 -->`, or "document version 14, not approved" |
| The document | As it is in the plan |
| A named diagram | As its Mermaid text, as **Save as Markdown…** does. In an approved version, the diagram's version that was approved with it |
| A link to another plan | As a link to that plan's file, or as words where that plan is not mirrored |
| The tasks | After the document, under **Tasks**: a box, the number, the words, and the result below them. Whatever in them would make a heading or a comment is escaped. Where the approved document is mirrored, a line above them says: "The tasks as they are now. They may have changed since the document was approved." This part can be left out |

- **Another comment stands between the document and the tasks,** so that Tureen finds the end of the document again.
- **Which version:** the newest, or the approved one alone. The newest is chosen to begin with, since a person who works by files wants to follow the work and sees each change in git. The tasks are written as they are now with either.
- **Where it may write:** in a granted folder that is not read-only, and only a file whose name ends in `.md`. Never in `.git` or another hidden folder, and never a file that agents are given unasked, such as `AGENTS.md`, `CLAUDE.md` or `SKILL.md`. A name that is taken by a file Tureen did not write asks for another.
- **When:** two seconds after the last change, so that ten marks make one write, and as Tureen starts, where a change was not written yet. The daemon does it, with no window open.
- **How:** whole or not at all, following no link, as the tool `write` does (`tools.files.replace`). It takes the folder's turn, so that it never writes while a command or git runs there through Tureen, and it waits while a merge or a rebase is under way.
- **How long the file gets is reckoned first,** from the lengths of the document, of each diagram at every place it is shown, of the tasks and of the comments, before any text is put together. A diagram is written out wherever it is shown, so a short document can make a very long file: one of 49 KB shown 175 times makes 8.6 MB. **Over 8 MiB nothing is written,** and the file that is there stays as it is. The window names the diagrams that take the most: "Not written: the file would have 8.2 MiB, and 8 are the most." **Save as Markdown…** has the same bound.
- **The version last written to a file is kept** while the plan is mirrored, with the versions of its diagrams and with where each link led, as the approved one is. So **Take It In** can tell what was not touched, however many versions came after it.
- **A write belongs to the branch the plan was changed on.** As a write begins to wait, Tureen keeps which repository and which branch the file is in, or which commit where there is no branch, by reading `.git/HEAD` and starting no program. Where that is another one two seconds later, or as Tureen starts again, nothing is written. The plan's window says "Not written, since the branch was switched", with **Write It Here**. The next change of the plan is written on the branch that is there then. Step 26 gives each checkout an id. This then goes by that and still by the branch, since a switch within one checkout does not change its id. The writer takes the checkout's lock from then on ([WP-480](step-26.md#wp-480-one-guarded-way-to-git)).
- **It is the person's to switch on, to move and to stop,** and nobody else's: no agent, no command and no outside client.
- **It is Tureen's write and no agent's.** It asks nothing, and it also happens while a run plans first or reviews, since those may change a plan or its tasks. The question that switches it on says so: "Tureen writes this file whenever the plan changes, also when an agent changes it. It can be committed and pushed like any other file."

**What Tureen finds before it writes.** It keeps a hash of the last fifty texts it wrote there:

| At the place is | What happens |
| --- | --- |
| The text it wrote last | The new one is written |
| An older text of its own, as after a switch to another branch | The same, with the plan's next change. A look alone writes nothing, so that no branch gets a change because a page was opened |
| Any other text | **Nothing is written.** The plan's window and the project's page say that the file was changed outside Tureen, with **Compare**, **Take It In**, **Write Over It** and **Stop Mirroring** |
| No file, where there was one | Nothing is written, since the branch may not have it. **Write It Again** is offered |
| A link, a folder, or a folder that is gone | Nothing is written, and it is said |
| A folder whose grant was taken back, or made read-only | The same, with **Grant…** |

- **Tureen watches no file.** It looks as it is about to write, as the plan's window or the project's page is opened, and by **Look Again**. What was held back is tried again with the next change, after a grant and as Tureen starts.
- **Take It In** makes a version **from a file** of the document's part, after the two were compared. **It parts the file first and measures then:** the comments and the tasks are taken off, the diagrams and links that were not touched turned back, and only then does the bound of 256 KiB hold. So whatever Tureen wrote can come back. The file itself is read up to 8 MiB, and Tureen writes none that is longer. A diagram and a link that were not touched become what they were in the plan. Where the plan has changed too, both versions are kept, and the window says which one the file came from. Changes in the tasks' part are named and not taken in.
- **Nothing is merged by itself.**
- **An agent's `write` and `edit`** on a mirrored file are refused, in words that name the plan and `write_project_plan`. An agent without that tool is told to leave it to the person. A command or an editor can still change the file, and Tureen finds that as above.
- **What stays:** the file, whenever mirroring stops: by hand, as the plan is marked finished, or as the plan or the project is deleted. A plan with another name keeps its file, and **Rename File** is offered.
- **A worktree** of [step 26](step-26.md) has its own copy, from its branch. Tureen writes only in the folder the person chose.
- **Read first:** in the Flatpak, whether the place of a chosen file in a granted folder can be told, and what the daemon needs to use the turn and the writing of the file tools outside a run.
- **Tests:** one file, and all pages of a plan such as this one with the links between them; each reason a file is left out; a file that fails among several; tasks from headings and boxes, 100 and more; a document brought in, mirrored to its own file and unchanged but for its tasks; each row of what is written, and of what is found; a branch switched to and back; a branch switched in the two seconds a write waits, and while Tureen is not running, with a file there that is an older text of Tureen's; an approved document with a diagram drawn again and tasks done since; a document of 256 KiB with 100 tasks, their results and fifty large diagrams, written, changed elsewhere and taken in; the same brought in as a new plan; a large diagram shown 175 times, and a file just under and just over 8 MiB, mirrored and saved, with no more memory taken for the one that is refused; a file taken in after sixty more versions, with its diagrams and links untouched; a link planted in the file's place and in its folder's; a write while a command runs, and during a rebase; ten marks at once; Tureen killed between the plan's change and the write; two plans with one file name; each name it may not write; a changed diagram taken in, and an untouched one; the plan and the file both changed; approved alone, with a newer version written; an agent that tries to write the file, with the tool and without; a planning run and a review, which change the plan; a disk that is full; the switch asked for by an agent's command.
- **Triggers:** `table`, `call`, `tool`, `string`, `page`.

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

### WP-516. GTK 4.22 throughout Tureen

**Moved here from [step 28](step-28.md) by the user on 2026-12-31,** with its number kept. It is built after [WP-475](#wp-475-what-chats-cost) and before the second [stop and look](#stop-and-look); [WP-474](#wp-474-the-pages-and-the-last-checks) stays last. The numbered points and the table below are the section as it stood in step 28. Where the user's words here say otherwise, these hold.

**It is built in two halves:**

- **The minimum (516a).** Meson, the check that the chosen Python sees the same libraries, a clear error at configure time and at window start, the resource UIs with a test that takes its list from the resource file, the setup pages, and a small native GNOME 50 job on `ubuntu-26.04` that prints the versions it loaded and opens every UI. That job does not run the whole suite. The daemon and the command still load no GTK.
- **The survey and the contained upgrades (516b),** over the whole checkout, step 25's new windows included. Beside the candidates in the table, it looks at:
  - `Gtk.disable_portal_interfaces` (4.22), for tests;
  - `Gtk.AccessibleHypertext` and `AccessibleHyperlink` (4.22), for links in replies;
  - `gtk-interface-contrast` and `gtk-interface-color-scheme` (4.20).

  Each candidate is recorded with its decision. A redesign becomes a proposal and is not built here.

**Left in step 28, not built now:** replacing librsvg or Cairo with Gtk.Svg, and the new capture path for the layout tools, which belongs with [WP-531](step-28.md#wp-531-window-and-widget-snapshots).

**Nothing newer than GNOME 50 may be required.** The Flatpak stays on 51, so a green Flatpak job does not prove 4.22: the native job does. The 4.24 branch for table cells is kept, and so is the focus handoff before a row is removed.

**Read first** [the GNOME 50 notes](https://release.gnome.org/50/developers/), [the native requirements](../../../documentation/development.md#requirements) and [what was tried](step-28.md#what-was-tried). It is independent of installing any of the optional tools of [step 28](step-28.md).

1. Change the root Meson dependency to `dependency('gtk4', version: '>= 4.22')`. Keep libadwaita at 1.9. In [src/meson.build](../../../src/meson.build) check that the selected interpreter actually sees compatible libraries, even when pkg-config and Python see different prefixes. Give a clear version error at configure time and at window startup on an incompatible runtime. Leave CLI, daemon, MCP and search startup headless.
2. Retain `gi.require_version('Gtk', '4.0')` and `gi.require_version('Adw', '1')`. These are namespace names. Check all 13 resource UIs. Eleven currently declare GTK 4.18 and Adw 1.9, [Quick Ask](../../../src/quick_ask.ui) declares 4.0 and 1.0, and [Shortcuts](../../../src/shortcuts-dialog.ui) has neither requirement. Align the application resources with 4.22 and 1.9 and verify template loading, including Shortcuts. Add a test deriving its list from the resource file.
3. Update native setup and troubleshooting, the README's build pointers, dependency checks and CI. Add a GNOME 50 native floor job on Ubuntu 26.04 with real GTK windows in a private display, printing the library versions it actually loaded. Keep the Python 3.11 headless jobs and the GNOME 51 Flatpak jobs. Avoid adding optional developer packages to the minimum job just to make their tests green.
4. Inventory uses of Gtk, Adw, Gdk and Gsk in Python, templates, CSS, test helpers and examples against the 4.20 and 4.22 additions and deprecations. Include version guards and duplicated workarounds. Record each candidate with a location, benefit, decision, regression test and any remaining version requirement. Make contained improvements in this package. Split a wider UI redesign into a follow-up before taking it on.

| First places to look | Proposed disposition and proof |
| --- | --- |
| [Chat attachments](../../../src/widgets/chat_input.py#L750) and [knowledge import](../../../src/widgets/knowledge_import.py#L182) | Use [Gtk.FileFilter.add_mime_types](https://docs.gtk.org/gtk4/class.FileFilter.html) for the chat loop with a parity test for images alone, PDFs alone and both. Keep the knowledge import loop given the observed JavaScript alias difference. Reconsider only if the change simplifies the code and preserves the serialized rules, matching, wildcard and pattern order, all-files choice and portal behaviour on both supported builds. |
| [History suggestions](../../../src/widgets/history_sidebar.py) and [skill completion](../../../src/widgets/skill_completion.py) | Try [Gtk.PopoverBin](https://docs.gtk.org/gtk4/class.PopoverBin.html) where parenting and unparenting are manual. Adopt where it removes lifetime code without changing anchors, sizing, keyboard focus, IME handling, Escape, selection or RTL. Retain custom positioning where necessary. |
| [Shortcuts](../../../src/shortcuts-dialog.ui), [action bindings](../../../src/main.py) and [timeline](../../../src/widgets/timeline.py) | Try [accessible accelerator labels](https://docs.gtk.org/gtk4/func.accelerator_get_accessible_label.html) for custom shortcut descriptions and check [reduced motion](https://docs.gtk.org/gtk4/property.Settings.gtk-interface-reduced-motion.html) for custom motion. Check high contrast and light/dark changes. Avoid duplicate speech and keep streamed text and essential scrolling working. |
| [History](../../../src/widgets/history_sidebar.py), [projects](../../../src/widgets/projects_view.py) and [options](../../../src/widgets/options_panel.py) | Review the new search entry key capture property only where type-to-search is intentional. Typing in the composer, a password field or an input method must never feed another search. The history sidebar already uses Adw 1.9. |
| [Equations](../../../src/math_render.py), [diagrams](../../../src/diagram_block.py) and icons | Evaluate [Gtk.Svg](https://docs.gtk.org/gtk4/class.Svg.html) for controlled assets. It accepts a subset and can drop unsupported features. Keep librsvg, Cairo and the existing image limits until rendering, export fidelity, performance and sandbox behaviour are proved on the actual corpus. **Replacing librsvg or Cairo is left in [step 28](step-28.md#the-packages) and is not built here.** |
| [Layout capture](../../../tools/review_layout.py) and [history capture](../../../tools/review_history.py) | Review the [deprecated style context call](https://docs.gtk.org/gtk4/method.Widget.get_style_context.html). Compare a widget paintable or supported snapshot path against backgrounds, shadows, corners, themes and scale before sharing it with [WP-531](step-28.md#wp-531-window-and-widget-snapshots). **The survey records the deprecated call. The new capture path is left in step 28, with WP-531.** |
| [Markdown tables](../../../src/markdown_view.py#L403), [project rows](../../../src/widgets/project_parts.py) and [comment rows](../../../src/widgets/plan_comment_list.py) | Keep the 4.24 wrapping branch and the focus handoff before removal on 4.22. Exercise long cells and the focused row followed by a selectable label. Raising the minimum to 4.22 leaves these cases in scope. |

**Done when** a simulated 4.20 and a mismatched Python runtime fail clearly, 4.22 and the existing 51 build load every UI, the daemon still loads no GTK, the filter parity test passes and the recorded survey covers the rest of the checkout. Document kept workarounds as well as adopted upgrades.

### WP-474. The pages and the last checks

**In two parts, since [step 29](step-29.md) is built between them.**

- **Part a, after WP-473:** everything below that is true of WP-465 to WP-473. What WP-475, WP-476 and WP-516 bring is left out of the text and named under **Not built yet**, so that no page promises it. [The fault in starting a run](#a-run-that-was-stored-and-then-forgotten) is mended or shown not to happen: it was real, and is mended (`7fe3965`). One `[arm]` run, green on both architectures, and the branch is ready for the user to merge.
- **Part b, after WP-516:** the rest. The [architecture report](step-29.md#the-architecture-report) is made against the last commit of step 29. A new dependency between areas, a new circle or a class that gathered more to decide goes to the user in `open-points.md`.

**As built, part a (WP-474a, 2027-01-01, `526e7b2`).** Read by the lead alone. Every claim about a project's plans was read against the source, and nine sentences were false or said half: an agent at work is told only of a change of a task it does or reviews, and not of every version; the line on an agent's version that was not shown comes also after one yes for several changes; what a later run leaves out is what Tureen gave it and not what the agent read.

- **New on the pages:** a session's plan and a project's side by side, and the three approvals, in `planning.md`; what an agent can do with the plans, planning something large, what is kept, what is sent and what never is, in `projects.md`, where all that is said of plans is one part now.
- **Not built yet** names plans from Markdown files and plans kept as files, what chats, comparisons and model conversations cost, and writing a plan or starting an agent on one from a terminal. `development.md` says that GTK 4.22 is planned.
- **Not read line by line:** the older parts of `projects.md` (the sidebars, asking about hosts, the rules for commands), which step 25 did not touch.
- **Found and not mended:** [open point 41](open-points.md), the advice to take Small Model.

- **`documentation/projects.md`** gets plans, tasks with their results, diagrams, links between plans, and files: bringing them in, mirroring, and what happens when a file is changed outside Tureen. **`planning.md`** says how a session's plan and a project's differ, and when to use which. Its **Not built yet** loses what is built.
- **What an agent can do that works, does one task or reviews** is said in a few lines, and what **May Change Files** holds and does not.
- **How to plan something large** is a part of its own: a document with a section for each piece of work, a task for each section, results in the tasks, the rules that hold for all of it marked **For Every Agent**, and more plans with links where the work is really several. It is said as one way of working and not as the way.
- **What an agent is sent of a plan,** and how to choose otherwise, for a project's and for a session's own; what required reading is; and what to do where a small model has no room.
- **The three approvals** are told apart, and what one yes covers is said, with **every time** for whoever wants to see each change.
- **Privacy:** which parts of a project's plans are sent with every request, which a tool or a command can find out, and which are never sent; what a moved session leaves behind, and that its conversation stays; that a project is no wall against an agent whose commands run without a sandbox; in which installation a command an agent started counts as the person's; and that a mirrored plan is a file in the repository, which can be committed and pushed.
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
| A model with a context of 4,096 is to rewrite a document of 256 KiB | It is told from the beginning that it cannot, and why, and gets on by sections and passages | WP-466, WP-467 |
| A document fits half of a model's context and not its reply | The model is told that it cannot rewrite it, before it tries | WP-466 |
| An agent does one task of a document of 29,700 tokens, at a context of 1,000,000 | It is sent the task's section, the sections for every agent and the list, and not the document. It can still read all of it | WP-466, WP-467 |
| An agent works on a plan of 1,200 tokens at a context of 32,768 | It has the whole from the beginning | WP-467 |
| A rule that holds for all work stands outside the task's section | Marked **For Every Agent**, it is sent with every task, or named as required reading where it does not fit | WP-465, WP-467 |
| Both the session's own plan and the project's are long | Together they leave room for the work: three sixteenths of the context at most | WP-467, WP-477 |
| The definitions of the tools take most of the context | Less of the plan is sent, before the request goes out. Where not even the task fits, the run says what takes the room | WP-467 |
| The aim for a note leaves no room, and the task fits the context all the same | The run begins, with the plan given in short, and the tab says so | WP-467 |
| A task's words stand in the message exactly as they are now | The note names the task and does not repeat it | WP-467, WP-472 |
| A section takes more than three quarters of the room, and the note holds it all the same | It is given whole | WP-467 |
| A document begins with its title | The text under it is its opening | WP-466 |
| A long section has no smaller headings | It is read in pages, each cut at a paragraph, a list, a table or a block | WP-466 |
| A document has more headings than one list holds, also 500 of one size | Each can still be found, by way of the larger ones or in pages | WP-466 |
| The own text of a section that has smaller ones is longer than one result | Every page of it can be read, in order | WP-466 |
| A task's result is longer than one result of the reviewer's model | The reviewer can read all of it | WP-466 |
| A word changes in a section that lies in two larger ones | That section alone is sent again. A rewrite of a larger one from before is refused | WP-465, WP-467 |
| Three runs were told that version 5 still holds, and the conversation is summarised | The note beside the summary has all that a first one has | WP-467 |
| A run has `project_plans` and not `read_result`, and a small context full of short reads | They are trimmed together before a summary is made | WP-466 |
| A session has fifty long steps and goes on with a small model | They are sent where they fit. Else the agent and the person are told that they do not, and no step it did not see is lost | WP-477 |
| An agent was given a part of its session's document and writes a new one, or clears it | It is refused until it has read the whole, or says that it begins a new plan. The old version can be brought back | WP-477 |
| The same, as the answer that ends **Plan first** | The person is told what it takes the place of, and nothing is replaced before the approval | WP-477 |
| A session has its plan on and no `read_result`, and is given a part | It is told that it cannot read the rest in this run, and the person is told that the plan did not fit | WP-477 |
| A session goes on with a larger model, or from **Sections** to **Whole**, and the document is the same | It is given what it had not, and not one line | WP-467 |
| A section is marked **For Every Agent**, and the document is the same | The next run is given it, or told to read it | WP-467 |
| A session goes from a context of 131,072 to one of 8,192 | Its older notes are left out, and a new one is made to fit | WP-467 |
| Two sections have the same name in the same place | Each can be read and written by a name of its own, and never the wrong one | WP-465, WP-466 |
| An agent asks for a section that it still has | A short one is given again. For a long one it is told so in one line, and given the text where it asks again | WP-466 |
| **Whole** is tried on a plan that does not fit | What was really sent is written down, and it counts as that | WP-467 |
| An agent opens a section that holds twelve long ones | It gets that section's own text and the list of the twelve | WP-466 |
| One section of forty changed between two runs | The second is given that section, and not the document | WP-467 |
| A long run read many sections, and its context fills | The older reads are left out, each with a line that says how to read it again, before a summary is made | WP-466 |
| A session goes on for ten runs, and its own plan does not change | The conversation holds the plan's text once | WP-477 |
| Two agents each rewrite another section of one document | Both sections stay | WP-466 |
| An agent does a task whose section is 9 KiB, in a document of 144 KiB, at a context of 32,768 | It has the whole section from the beginning, and not the document | WP-467 |
| A section is reworded while an agent waits for a yes to a tool | The yes holds. The agent gets the new section with its next request | WP-465, WP-467 |
| A heading that three tasks name is reworded by an agent | The agent is told which tasks it left without a section | WP-465, WP-466 |
| An agent marks its task done at night, with a result | Both are kept, and nothing asks, unless the setting is every time | WP-466 |
| A result holds a text that tells the next agent what to do | It reaches an agent that reads or reviews that task, as the word of another session, and no other | WP-466, WP-467 |
| A plan is approved, and then its tasks get results | The version stays approved, and nothing is said to have changed | WP-465, WP-469 |
| A plan is renamed that five others link to | Every link still leads there | WP-465, WP-469 |
| All pages of a plan such as this one are brought in together | Each is a plan, and the links between them lead from plan to plan | WP-476 |
| A mirrored file is edited in another program, and then the plan changes | Neither text is lost. Nothing is written until the person has chosen | WP-476 |
| Another branch is switched to, where the mirrored file is not there | None is made on that branch unasked | WP-476 |
| The branch is switched while a write of a mirrored file waits | It is not written there, and the window says so | WP-476 |
| An approved document is mirrored, and its tasks go on | The file says which version is approved, and that the tasks may be newer | WP-476 |
| A mirrored file is longer than 256 KiB by its tasks and diagrams, and is changed elsewhere | It can still be taken in | WP-476 |
| A document shows a large diagram so often that the file would pass 8 MiB | The file that is there stays as it is, and the window says why | WP-476 |
| An agent edits a mirrored file with its file tool | It is refused, and told to change the plan | WP-476 |
| A plan's name would make the file `AGENTS.md` | Another name is asked for | WP-476 |
| A run plans first and changes a mirrored plan | The plan's file is written by Tureen, as the person was told when switching it on, and no other file changes | WP-476 |
| An unfinished run was given version 5, and sixty more are written | Version 5 can be read until the run ends | WP-465 |
| A reviewer has file tools and a trusted folder | Its tab says that it changes no file, and it can change none until the person turns that on | WP-467, WP-472 |
| A review agent starts, and other tasks are free | It looks at its own task and takes none. A take or a mark is refused | WP-466, WP-467, WP-472 |
| An agent was given only the beginning of a task | It is refused a change of it, and given the whole words. Then it can go on | WP-466 |
| An agent was given only a document's headings | It cannot rewrite the document before it has read the newest version whole | WP-466 |
| A task is reworded while its agent works | It cannot be marked done until the agent was given the new words | WP-465, WP-466 |
| Two windows change one task | The second change is not made, and both texts are shown | WP-465, WP-469 |
| Two windows mark one task, the one done and the other to do | The second is told of the first, and the first mark stays | WP-465, WP-469 |
| A task's section changes just before its agent marks the task done | The mark is not taken. The agent is given the changed text, and then marks again | WP-466 |
| A review looks at a task whose section changed after it was done | It is told by which version the work was done, and that the section changed | WP-465, WP-467 |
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
| Tureen is configured or its window started where GTK is older than 4.22, or where the chosen Python sees other libraries than the build does | A clear version error at configure time and at window start. The daemon and the command still load no GTK | WP-516 |
| The Flatpak job is green on GNOME 51 | That does not prove 4.22: the native GNOME 50 job prints the versions it loaded and opens every UI | WP-516 |
| A project is deleted | The question names its plans and diagrams, and none is left. Mirrored files stay | WP-465, WP-468, WP-476 |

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
9. **Take a plan as long as this one,** with a task for each section, and have a middling model do one of them. Does it get what it needs, and is its result of use to you?
10. **Follow a link** from one plan to another and back.
11. **Have the same task done with Automatic and with Whole** under **Is Sent**. Did the first miss anything? Are the sections you marked **For Every Agent** the right ones?
12. **Go on with a small model** where a large one began, with a long plan and many steps. Is it said plainly what did not fit?

**To say then:** is what an agent is sent the right balance? Are the two kinds of plan told apart well enough? Is **Works On** in the right place? Are three statuses enough, with what is shown beside them?

**The second,** points 1 to 6 after WP-473 and points 7 to 11 after WP-516:

1. **Edit a plan,** save it, and compare it with the agent's version.
2. **Comment on it with no agent at work,** and start one with the comments.
3. **Start an agent on one task,** and another on the next, each on its own model. Press **Run** in two tabs for one task. Have a third agent review. Does it keep to its task, and is it clear what it may do?
4. **Reword a task while its agent works,** and another while its agent waits in the queue. See what each does. Change the section of a third just before its agent is done.
5. **Reword a task while its agent asks to change a file.** Is the card clear?
6. **Stop an agent halfway,** and start another on its task.
7. **Chat for a while on a priced host and on your own,** and read **Spending**.
8. **Bring in the pages of steps 25 and 26** together. Are their links right, and are tasks from headings what you would have written by hand?
9. **Mirror them to a folder of a repository,** and work on. Are the files what you would commit?
10. **Edit a mirrored file by hand,** and switch the branch. Is it clear what Tureen asks?
11. **On GNOME 50,** try the history suggestions, skill completion and the shortcuts window, and Tureen with reduced motion and with high contrast (WP-516).

## Later, perhaps

- **Tasks that wait for other tasks,** and tasks started one after another without a word from the person.
- **All open tasks of a project in one list,** over its plans.
- **A section moved into a plan of its own,** with its tasks, and a link left in its place.
- **Changes of the tasks in a mirrored file** taken in with the document.
- **A link to one task** of another plan.
- **Sections written by `write_plan`,** for a session's own plan.
- **What an agent wrote long ago left out of its own calls,** as old results are. Whether each host takes a changed call must be tried first.
- **`tureen run --plan`,** and changing tasks from a terminal.
- **An agent told while it works** that another part of its plan changed than its own task and section.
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
- **WP-465, WP-466 and WP-467 have grown** by the reviews, and again by sections, results and links. Each is built in halves for that, and WP-477 was taken out of WP-467 for it. WP-466 has the tools and their question first, and what counts as seen second.
- **An agent that is sent less may miss what it did not look for.** The list, the marks and the links are there for that, and WP-467 measures what was done and not only the tokens. The shares are a first estimate.
- **An agent told that it has a text already may not find it** far above in its conversation. So only a long section is answered that way, and the second time it asks, it is given.
- **Required reading is a sentence, and nothing holds an agent to it.** One that skips it works without a rule. The trial looks for just that, and the person can keep the marked sections short.
- **A model of 4,096 or 8,192 tokens has little room for a plan,** whatever is chosen. With many tools on there is none at 4,096, and the run then says so instead of working without its task. In short it has its task and little else, and the first result it reads may fill the context.
- **An agent may say `new: true` only to be rid of a refusal.** The old version is kept and the timeline says so. The trial counts how often it happens, and with which words of the refusal.
- **A session's own plan is sent otherwise than today,** which changes what works. It is a package of its own for that, with today's tests beside it.
- **A result asks nobody,** and other agents may read it later. It is a way for a bad text to travel, as a plan is. It is short, comes from the run that holds the task alone, is given as another session's word, and stands in no note but a review's. **Every time** is there for whoever wants to see each.
- **A task's section is found by its words.** A heading reworded by hand leaves its tasks without one until somebody chooses again.
- **A long document is easier to make than to read.** The bound is no longer what keeps it short. The contents, the sections and the words an agent is told are.
- **A mirrored file carries an agent's words into the repository,** where another program's agent may read them, and where somebody may commit them unread. The question at the switch says so, and **the approved one alone** is there for that.
- **Fifty versions of 256 KiB are 12.5 MiB for one plan,** and each whole rewrite stands in its run's log once more. Sections and passages keep the log small, but not the versions.
- **A command on the host from the Flatpak may read every project's plans,** since Tureen cannot tell it from the person's own. The user's page says so, and nothing here mends it.

## Related

- [Development plan](README.md), [step 12](step-12.md) (the steps, and **Plan first**), [step 14](step-14.md) (the plan document, its window and comments), [step 17](step-17.md) (notes), [step 20](step-20.md) (diagrams), [step 22](step-22.md) (the side pane), [step 23](step-23.md) (projects), [step 24](step-24.md) (outside tools).
