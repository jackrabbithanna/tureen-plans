# Step 11: the agent's tab drawn again, and saved agents

Written on 2026-12-19. This page cuts step 11 of the [development plan](README.md) into packages, from WP-268 on. **Its seven packages were built by 2026-12-20, each made final as it started (corrected on 2026-12-20; the page first said none was final).** The user named the first matter on 2026-12-19: a new design for how the Agents tab shows what a run needs, for the Conductor and the New Agent alike. The lead listed six layouts the same day, and **the user chose the same day:** [pages in the lower half](#l4-pages-in-the-lower-half), with a button that folds the lower half away and back, and [saved, named agents](#l6-agents-that-are-saved-and-named), now ([what was decided](#decided-on-2026-12-19)). **The user answered five of the lead's seven questions the same day** ([the second table](#answered-on-2026-12-19)): among them, a saved agent holds no folders. **Two more were answered the same day:** a session copies its agent and says when the agent has changed since, and the Conductor and the New Agent become one kind. **The last was answered the same day:** the Conductor goes altogether, from the window and from the engine ([answers 15 and 16](#answered-on-2026-12-19)). **Every question is answered.** What follows is [proposed](#the-design-as-proposed), and each package is made final when it starts. More packages follow as the user describes them or picks them from the [package proposals](package-proposals.md).

The title is a working one, to be changed when the step's packages are all named.

| Part | What it holds |
| --- | --- |
| [What step 11 is](#what-step-11-is) | The step, in four lines |
| [What the user saw](#what-the-user-saw) | The fault, from the user's screenshot |
| [What the source has today](#what-the-source-has-today) | The tab as it is built, and what a saved agent would build on |
| [What the tab has to hold](#what-the-tab-has-to-hold) | Every control, and how often a person needs it |
| [The layouts](#the-layouts) | The six options the lead listed; L4 and L6 were chosen |
| [Decided on 2026-12-19](#decided-on-2026-12-19) | The user's six points, and the answers to five questions |
| [The design, as proposed](#the-design-as-proposed) | The lower half, folding it away, and saved agents |
| [Questions for the user](#questions-for-the-user) | Eight questions, all answered, kept as they were put |
| [The packages](#the-packages) | WP-268 to WP-274, proposed |

---

## What step 11 is

- **What is built after step 10,** before the release or after it: that is not decided ([package proposals, question 1](package-proposals.md#questions-for-the-user)).
- **Its first part is the user's own:** the Agents tab drawn again ([WP-268](#wp-268-the-lower-half-as-pages) and [WP-269](#wp-269-the-lower-half-folded-away-and-back)), one kind of agent in the window and the engine, the Conductor gone ([WP-270](#wp-270-one-kind-in-the-engine)), and saved, named agents ([WP-271](#wp-271-saved-agents-the-store-and-the-engine) to [WP-274](#wp-274-documentation)). Neither is a row of the package proposals. The nearest rows there are B14 (the small rows of the Agents tab), A9 (the narrow window) and B11 (roles the person adds), and these packages may take in part of each.
- **Skills come later** (the proposals' B5), and the design leaves them a place: a page of the lower half, and a field of a saved agent.
- **The branch** is not cut. `agentic-architecture` stands at `af9cbf8`, three commits of the user's after step 10's last.

## What the user saw

From the user's screenshot of 2026-12-19, `~/Pictures/tureen-agent-view.png`: a New Agent's tab after a run, in a window 1374 by 1047 pixels. The figures are read off the picture by the lead and are near, not exact.

- **The lower half is about 545 pixels high, and its settings about 410 of them; they need about 1,400.** The tab is split in two, half for the run and half for the editor. Under the task's field, the model's row, the working folder's row, two further folders and the Thinking switch take about 290 pixels before the first group that opens.
- **A group that is opened shows one row.** "Tools: 16/17" is open and shows "View Image" alone; the other sixteen switches, the Plan switch and the sub-agents' group are below the edge. "Roles" is open and shows nothing.
- **The run has about 400 pixels too.** One approval card fills it: the card's last line and "Turn 2" share the bottom edge with a "Jump to latest" button.
- **The width is not short.** The tab's column is about 1,070 pixels wide, and most rows hold one label and one switch.
- **Six buttons stand in the last row,** Run, Discard Draft, Save Run as Recipe…, Save Task as Recipe… and Revert All… among them. Four of them matter only before a run or only after one.

In the user's words: "In the vertical direction we simply are not able to see everything very well. See how when the fieldsets are expanded, one can barely see one row. We need a new way to organize everything to allow the user to configure everything."

## What the source has today

Read by the lead on 2026-12-19, on `agentic-architecture` at `af9cbf8`. Each package checks again what it builds on.

**The tab.**

- **The tab is `AgentTab`** (`src/widgets/agent_view.py:665`), one class for the Conductor, the New Agent and a recipe's run. Its window part is a `RunSplit` (`agent_view.py:96`), a `Gtk.Paned` with a handle to drag: the run above, the editor below, half each since `b195f13`. The run's area is at least 160 pixels high, the settings at least 96.
- **Above the handle:** the timeline, a line for an error, one for progress, one for spending, a field to tell the orchestrator something with Send Message, and Pause and Continue.
- **Below the handle, in one column:** the task's field, then a scrolling box with everything else, then the line on why Run is off, then the buttons.
- **The scrolling box holds five things, in this order:** the orchestrator's host and model (`TargetPicker`); the folders (`FolderPicker`, `agent_folders.py:388`); the Thinking switch; the Tools group (`Gtk.Expander`); and the guards (`GuardPanel`, `session_guards.py:60`), which are three more `Gtk.Expander`s: Roles, Models and Asking.
- **A scroller inside a scroller.** Each group that opens has a scroller of its own, at most 260 pixels high, inside the settings' scroller.
- **The folders are three parts:** the working folder (a drop-down and Choose Folder…), the further folders (a row with a check for every folder granted, not only for those chosen, and Add Folder…), and the workspace's files with Refresh and Export… where the workspace is the working folder. The Conductor has no folders.
- **The Tools group is two lists:** a switch for each tool, the tools of outside servers grouped by server with a switch for the whole server (`tool_switches.py:37`); and under them Plan, and Sub-agents as an `Adw.ExpanderRow` with its five tools and the recipes sub-agents may run (`tool_switches.py:207`).
- **Roles** has a host and a model for each role. **Models** has Only These Models, a check for each host, the pairs chosen, and one to add. **Asking** has five settings: paid, read, write, execute and network (`session_guards.ASKING`).
- **The task's field is a chat's** (`ChatInput`), with its send button hidden; Run is a button of its own in the last row.
- **A recipe's run has another editor:** the recipe's form (`recipe_form.RecipeForm`) in place of the task, the orchestrator and the tools, and the folders under it for a New Agent's recipe.
- **A chat does it another way.** Its options are a short band of controls (`options_panel.ui`, an `Adw.WrapBox`) and a dialog, "Chat Settings" (`options_panel.py:286`, an `Adw.Dialog` 600 wide).
- **Preferences holds what is not a session's:** each granted folder's trust, network, secret files, instructions file, variables and bound folders (`FolderEditor`, `agent_folders.py:951`), the limits, the rules, and the system prompts.
- **The app needs libadwaita 1.9** (`meson.build:11`). `Adw.ViewSwitcher` and `Adw.ViewStack` are used already (`window.ui`, `model_manager.ui`); `Adw.InlineViewSwitcher`, made for a switcher inside a page, is there since 1.7.

**What a saved agent would build on.**

- **A session's settings are one JSON object** in `sessions.settings` (`run_store.py:28`). For an agent's session they hold `request` (the next run's `preset`, `tools`, `system`, `thinking`, `folder`, `allowedFolders`, `agentRecipes`, and the orchestrator's target), and the session's own `roles`, `allowedModels` and `overrides` (`approval.*`, and `agent.max_output_tokens`, the one setting a session may hold). A run copies what it uses into its own record as it starts (`agent/presets.py`, the module's words).
- **The two presets are code, not data** (`agent/presets.py:76`): Conductor, with Tureen's own tools and the plan, and the New Agent, with the OS tools beside them and the tools of sub-agents. Each takes the editable part of its system prompt from the setting `agent.system_prompt`.
- **The tab has no editor for the orchestrator's instructions.** It keeps a session's `system` where its settings name one (`self._system`), and sends it; nothing in the window writes it but a recipe. It is a row of the proposals (B14).
- **A recipe is the nearest thing kept** (`recipe_store.py`, `agent/recipe.py`): a table of its own since version 22, a JSON document under a name no other recipe has, case set aside; checked as it is loaded; `roles`, `settings`, `allowedModels`, `tools`, `system` and `preset` among its fields. What it sets may only tighten what the profile allows (`settings_store.check_recipe`), and no field names a folder, "a path means nothing on another computer, and a file must not grant itself one". A recipe has its file, export and import, its sidebar section (`recipe_list.py`, an `Adw.SidebarSection`), its calls (`engine/recipes.py`) and its commands (`cli/recipe.py`).
- **`tureen run`** takes `--tools`, `--system`, `--folder`, `--allow-folder`, `--host`, `--model`, `--max-turns` and `--max-minutes` (`cli/run.py:61`); a run with `--folder` is a New Agent's.
- **The schema is at version 36.**

**Not read yet,** and to be read before the packages are final: which settings a working run reads again and which it took at its start; what the window does below its least width; and the tests that name the tab's widgets by hand.

## What the tab has to hold

Every control of the tab, by how often a person needs it. The last two columns are the lead's judgement.

| What | When it is needed | How much room it wants |
| --- | --- | --- |
| The task, and Run | Every run | Two lines to a paragraph |
| Stop, Pause, Continue, a message to the orchestrator | While a run works | One line |
| An approval or a question | While a run waits for the person | As much as there is: a diff is read here |
| The timeline | While a run works, and after | As much as there is |
| The orchestrator's host and model | Once a session; often left alone | One line |
| The working folder | Once a session, for a New Agent | One line |
| Thinking | Now and then | A switch |
| Further folders | Now and then | A line for each chosen |
| Tools on and off | Now and then; more with outside servers | Seventeen rows today, and every outside server's |
| Plan, sub-agents and the recipes they may run | Now and then | Eight rows and a line for each recipe |
| Roles' models | Seldom | A line for each role |
| Only These Models | Seldom | A line for each pair |
| Asking | Seldom, and it matters much | Five rows |
| The workspace's files, Export… | After a run | A list |
| Save Run as Recipe…, Save Task as Recipe…, Revert All… | After a run | A button each |
| Discard Draft | Before a run | A button |
| A recipe's form | Every run of a recipe | A field for each variable |

**Three things follow.**

- **The run and the settings are seldom needed at once.** The settings are read before Run; the timeline and the cards are read after it. Today each has half the height all the time.
- **Two things are needed on every run, and twelve are not.** The task and Run are a small band. The rest can live where it has room.
- **Some lists have no end.** The tools of outside servers, the granted folders, the recipes and the pairs of models all grow. Any layout that gives them a fixed share of the tab fails again later.

## The layouts

The six options the lead listed on 2026-12-19, kept as they were offered. **The user chose L4 and L6 the same day,** with a change to L4 that answers its fault ([decided](#decided-on-2026-12-19)). The sketches show a tab as in the screenshot, without the window's own sidebar.

### L1. A band and a dialog, as a chat has

```
┌──────────────────────────────────────────────────────────┐
│  the run: timeline, cards                                │
│                                                          │
├──────────────────────────────────────────────────────────┤
│  Describe the task…                                      │
│  [qwen3.5-9b ▾] [test-qwen-agent ▾] [Tools 16/17]        │
│  [Thinking on] [Asks before writing]      [⋮]  [ Run ]   │
└──────────────────────────────────────────────────────────┘
```

- **The band** holds the task, Run, and a wrapping row of short buttons, one for each group, each saying what is set. A button opens **Agent Settings**, an `Adw.Dialog` with a page for each group.
- **For it:** it is what a chat does already. Each list gets the dialog's whole height.
- **Against it:** a dialog covers the run while it is open. Two clicks to reach a switch.

### L2. A pane at the side

- **The pane** is the end side of an `Adw.OverlaySplitView`, the tab's whole height, with a button to show and hide it.
- **For it:** the settings have about 900 pixels of height, beside the run.
- **Against it:** with the window's own sidebar there are three columns, and the run keeps about 700 pixels, tight for a diff.

### L3. Two pages: set up, then run

- **A new tab opens on a page of settings,** the whole tab high; Run turns it to the run's page.
- **For it:** each of the two has the whole tab.
- **Against it:** the run is out of sight while a setting is changed, and a session's second run needs the task's field on the run's page too.

### L4. Pages in the lower half

- **The split stays.** The one scrolling column becomes a stack with a switcher.
- **For it:** the smallest change. No scroller inside a scroller, no group to open.
- **Against it,** as first offered: each page still has half the tab. **The user's answer:** a button that folds the lower half away and back, the handle kept ([decision 4](#decided-on-2026-12-19)).

### L5. Two columns in the lower half

- **The split stays,** and the settings are laid in columns where the tab is wide.
- **Against it:** the lists that grow still do not fit.

### L6. Agents that are saved and named

- **The settings leave the run.** A person makes an agent once: a name, a model, folders, tools, roles and what it asks about. A run picks one and has a task.
- **For it:** what is set up once is not set up again.
- **Against it:** it is a new thing to store, with a schema change, its calls, its file and its commands. It needs one of L1 to L4 to be edited in: L4's pages are that editor.

## Decided on 2026-12-19

The user's points, in the session, on the lead's layouts.

| # | Decided | In the user's words |
| --- | --- | --- |
| 1 | **Thinking moves up, to the right of the model's choice.** | "Move the 'Thinking' option up to the right of the model selection." |
| 2 | **Saved, named agents (L6) are built now,** in this step. | "I like the idea of L6, saved, named agents, let's do that now." |
| 3 | **The lower half becomes pages (L4).** | "I'm leaning toward L4 at this time." |
| 4 | **A button folds the lower half away and back,** like the sidebar's button. The handle is kept and dragged as now; the button folds it to one line and opens it again to the height it was set to. **Half the tab to begin with,** as now. | "Perhaps we make the bottom settings pane have a button similar to the left sidebar collapse/expand button. We can keep it resizeable as it is, but then quick collapse and quick expand back to what the height it was set to. Default to 50% like it is now. Like the 'shrink it to one line' idea. That would help with L4's fault." |
| 5 | **Skills come later, and the design leaves room for them and more:** a library of skills to manage, chosen for a run or left to be chosen on their own. Pages are the right form because more will be added. | "I plan on adding the Skills feature later, a Skill library that can be managed, and skills selected (or allowed to be auto-selected). We'll build that later, but its a factor in the design. We may add more so pages makes sense." |
| 6 | **The Conductor's tab is the same as the New Agent's.** | "I think this applies to the Conductor as well, keep the UI looking the same." |

### What follows from these

- **L4 is now the layout,** and the lead's proposal of L2 is withdrawn.
- **Decision 4 answers L4's fault:** half the tab is where it begins, not where it must stay.
- **A saved agent is edited in the tab's pages,** since the pages hold every setting a run has. There is no second editor.
- **A page is added for each later feature,** Skills first; the switcher wraps or scrolls where pages are many.
- **Every tab has every page,** since the Conductor and the New Agent are one kind (answer 13).

### Answered on 2026-12-19

The user's answers to the lead's questions, the same day.

| # | Question | Answered |
| --- | --- | --- |
| 7 | What the folded line holds (question 1) | **As the lead proposed:** the button, the agent, model, folder and tool count in words, and Run or Stop. A task is typed with the lower half opened. |
| 8 | Whether Run folds the lower half (question 2) | **Yes,** once the run is sent. The end of a run does not open it again, and the person's own button always wins. |
| 9 | Whether a saved agent holds its folders (question 3) | **No, neither the working folder nor the further folders.** "A saved agent configuration would commonly be used on any folder a user selects. Keep 'Further Folders' out of the stored agent configuration as well, to be set when used." |
| 10 | An Instructions page, now (question 5) | **Yes, in this step.** |
| 11 | Whether the two kinds' defaults become editable (question 7) | **Not in this step:** "making the kinds editable can be a future possible package." It is [row B21 of the package proposals](package-proposals.md#b-the-agent). |
| 12 | Copy or follow (question 4) | **Copy, with the line that says the agent changed since:** a session keeps the settings it took; where its agent has changed since, a line says so, with Use Its New Settings. |
| 13 | One kind for the Conductor and the New Agent (question 6) | **One kind.** One New button; the Folders page in every tab; the window sends the run's preset from its folder. |
| 14 | File tools on and no folder (question 6a) | **Run is off without a folder.** Read by the lead as the proposal offered: where a file tool is on and no folder is chosen, Run is off and the line under the task says why. |
| 15 | Whether the Conductor goes from the engine too (question 8a) | **Both: the window and the engine.** "Let's remove conductor from both." [WP-270](#wp-270-one-kind-in-the-engine) is built. |
| 16 | A new tab's tools (question 8b) | **As the lead proposed:** every tool on, the file tools among them, so that Run waits for a folder; one switch turns the file tools off. |

**What follows from these.** An agent's file now has nothing a folder would need left out of it; it can still not grant one. Since no agent holds a folder, nothing about an agent depends on the computer it was saved on, beyond its hosts. And with the folder gone, the one thing a New Agent's saved configuration had that a Conductor's had not is gone too, which is why [question 6](#question-6-one-kind-for-the-conductor-and-the-new-agent-answered-one-kind) was asked, and answered with one kind.

## The design, as proposed

The lead's, from the decisions. **Proposed:** each point is settled when its package starts, and those marked **asked** wait for [the questions](#questions-for-the-user).

### The lower half

```
┌──────────────────────────────────────────────────────────────────────┐
│  the run: timeline, cards, the message for the orchestrator, Pause   │
│                                                                      │
├───────────────────────────────── ═══ ────────────────────────────────┤  the handle, as now
│ [▾] Agent [Code Reviewer ▾] •  [OpenRouter ▾] [qwen3.5-9b ▾]         │
│     Thinking [●]   $0.05 / $0.08 per 1M tokens · 262K context    [⋮] │
│ ┌──────────────────────────────────────────────────────────┐ [Run]   │
│ │ Describe the task…                                       │         │
│ └──────────────────────────────────────────────────────────┘         │
│  ( Folders │ Tools 16/17 │ Sub-agents │ Models │ Asking )            │
│ ┌──────────────────────────────────────────────────────────────────┐ │
│ │ the page chosen: every row of it, scrolling alone                │ │
│ │                                                                  │ │
│ └──────────────────────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────────────────┘

Folded:
├──────────────────────────────────────────────────────────────────────┤
│ [▴]  Code Reviewer · qwen3.5-9b · test-qwen-agent · 16 tools   [Run] │
└──────────────────────────────────────────────────────────────────────┘
```

- **The first row is the agent:** the button that folds the lower half, the agent chosen ([below](#saved-agents)), a mark where the tab's settings differ from it, the orchestrator's host and model, **Thinking at their right** (decision 1), the model's prices and context as now, and a menu.
- **The task's field, with Run at its right** where a chat has its send button, and Stop in its place while a run works. The line on why Run is off sits under the field. A recipe's run has the recipe's form here.
- **The menu (⋮)** holds what is not needed on every run: Save as Agent…, Save Changes to the agent, Discard Draft, Save Run as Recipe…, Save Task as Recipe…, Revert All….
- **The switcher** is an `Adw.InlineViewSwitcher` over an `Adw.ViewStack`. Each page scrolls alone, has no group to open and no scroller inside it, and fills what is left of the lower half. A page's name says how much is on where a number helps ("Tools 16/17").
- **What is left for a page,** by the lead's arithmetic from the screenshot: about 385 pixels of the 545 at half, about seven rows. Dragged higher, more; and the run's own room comes back with the fold.

**The pages:**

| Page | What it holds | Today |
| --- | --- | --- |
| Folders | The working folder and Choose Folder…; the further folders chosen, a line each, and Add Folder…; the workspace's files with Refresh and Export…. Never saved with an agent (answer 9) | The folders' part. Only the New Agent and its recipes have it. |
| Tools | A switch for each tool, the outside servers' grouped by server; a field to find a tool by name, once there are many | The Tools group, less what moves to Sub-agents |
| Sub-agents | Plan; the tools of sub-agents; the recipes sub-agents may run | Under the tools today |
| Models | The roles' models; Only These Models and its pairs | Two groups of the guards |
| Asking | The five asking settings; the reply's most length (`agent.max_output_tokens`), which a session may hold | A group of the guards; the length is only in Preferences |
| Instructions | The orchestrator's instructions for this agent, in place of `agent.system_prompt` (answer 10) | Not in the window |
| Skills | **Later** (decision 5) | — |

- **Further folders show what is chosen,** a line each, and Add Folder… offers the granted ones. Today every granted folder has a row with a check.
- **Above the handle** nothing moves: the timeline, the lines for an error, progress and spending, the message for the orchestrator, Pause and Continue.

### The lower half folded away and back

- **A button folds it,** at the start of the agent's row, where it is seen folded or not; the icon is the sidebar button's turned on its side. A key does the same; which one is chosen with the proposals' shortcuts window (A6).
- **Folded, it is one line:** the button, what the tab will run in words (the agent, the model, the folder, how many tools), and Run or Stop (answer 7).
- **Opened, it has the height it had** when it was folded. The handle still drags it, and a drag to its least folds it.
- **Each tab keeps its own height and its own fold,** while it is open. A new tab begins at half (decision 4), opened.
- **Run folds it** once the run is sent; the end of a run does not open it again, and the person's own button always wins (answer 8).

### Saved agents

- **What one holds:** a name and a few words; no kind (answer 13); the orchestrator's host and model; Thinking; its instructions; the tools on; Plan, the tools of sub-agents and the recipes they may run; the roles' models; Only These Models and its pairs; the asking settings and the reply's most length. Skills, later. **It holds no folder and no task** (answer 9): the working folder and the further folders are chosen in the tab each time it is used, and a task with its agent is a recipe.
- **Kept like a recipe:** a table of its own (`agents`, schema 38; 37 is WP-270's migration, corrected on 2026-12-20), a JSON document with a format number under a name no other agent has, case set aside; checked as it is loaded; told to every listener when it changes. The engine's calls are a recipe's: list, get, put, delete, import.
- **Choosing one copies its settings into the tab** (answer 12), and the session records the agent's id and name and when the agent was last changed. A change made in the tab marks the agent's name, and the menu then offers Save Changes to "Code Reviewer" and Save as Agent…. **Where the agent has changed since the session took it,** a line over the pages says so, with **Use Its New Settings**; where it was deleted, the line says that. A later change to an agent never reaches a session by itself.
- **One built-in, "Agent", is the first choice** of the agent's drop-down (answer 13): not stored, not deleted, its defaults from Preferences as now (answer 11).
- **The sidebar gets a section, Agents,** above Recipes and like it: a saved agent opened starts a new tab with it chosen; its menu has Rename, Duplicate, Export… and Delete. The tab bar's new-tab menu and the empty page offer the saved agents beside New Agent.
- **An agent's file** is its document, as a recipe's is. **A file never grants:** a field that names a folder is unknown and refused, as a recipe's is; what an imported agent sets may only narrow the tools and models the profile allows and only tighten the asking, as a recipe's may (`settings_store.check_recipe`). The person's own agent, saved in the window, is not narrowed: it holds what the person set.
- **The command line:** `tureen run --agent NAME`, the other options laid over it; `tureen agents list`, `show`, `export`, `import` and `delete`.
- **Not in this step:** the built-in's defaults made editable (answer 11, the proposals' B21); a recipe that names an agent in place of its settings; an agent offered over MCP or A2A; a saved agent as a sub-agent's kind (the proposals' B11). Each is a later row.

## Questions for the user

All eight were [answered on 2026-12-19](#answered-on-2026-12-19), and are kept as they were put to the user.

### Question 4. Copy or follow: answered, copy with the line

Answered on 2026-12-19 ([answer 12](#answered-on-2026-12-19)). Kept as it was put to the user.

**What it decides:** what happens to a session made from a saved agent when that agent is changed afterwards. It does not touch a run already made: each run's record holds what it used, fixed as it started, in every option below.

**An example.** "Code Reviewer" is saved with `qwen3.5-9b`, sixteen tools with `shell` among them, and Write set to ask. On Monday a person opens a tab from it, picks a folder and runs a review: session S1. On Tuesday they edit the agent: the model becomes `claude-haiku-5-5`, `shell` is switched off, and Write is set to always ask. On Wednesday they open S1 from the sidebar and give it a second task. What does the second run get?

| | **Copy** | **Follow** | **Copy, and say when the agent changed** |
| --- | --- | --- | --- |
| What the session stores | Every setting of the agent, as it was when chosen, and the agent's id | The agent's id, and only what was changed in the tab | As copy |
| Wednesday's run | `qwen3.5-9b`, with `shell`, Write as before: what Monday had | `claude-haiku-5-5`, no `shell`, Write always asks: Tuesday's agent | As copy, and the tab says "Code Reviewer has changed since this session took it", with **Use Its New Settings** |
| A change made in the tab | Is the session's own; the agent's name is marked | Is laid over the agent, one setting at a time; each such setting is marked, with a way back to the agent's | As copy |
| The agent deleted or renamed | Nothing changes in S1 | S1 needs the copy it does not have: kept as it last ran, or Run off | Nothing changes; the line says the agent is gone |
| An agent loosened (Write set to ask no more) | Reaches no session | **Reaches every session that follows it, silently** | Reaches a session when the person presses the button there |
| An agent tightened, or its instructions fixed | Reaches no session until it is chosen again | Reaches every session at its next run | Reaches a session when the person presses the button there |
| What is built | The least: a session's settings are what they are today | Layers: the agent, then the session's own; which setting came from where; a mark for each; a way back for each | Copy, a comparison of the session's settings with the agent's, and one line with a button |
| Like | A recipe's run, and how a session works today | A theme, or a profile in a browser | A copy of a file that says when the original changed |

**The lead's proposal: the third, copy and say when the agent changed.**

- **A session stays what its person last saw.** Nothing in an open or saved session moves without the person, which is how sessions work today and what the timeline above them shows.
- **Loosening never travels by itself.** In follow, a change to the asking made for one task reaches every session made from the agent, including one on another folder that nobody is looking at. That is the one outcome to rule out.
- **An improvement still reaches a session in one press,** and the line says why it is offered.
- **Follow is the most to build,** and a later package could add it if copying turns out to be the wrong default: the session already records which agent it came from.

### Question 6. One kind for the Conductor and the New Agent: answered, one kind

Answered on 2026-12-19 ([answers 13 and 14](#answered-on-2026-12-19)). Kept as it was put to the user; 6b is taken up by [question 8](#question-8-no-conductor-at-all-answered-gone-from-both).

**The user's question:** with folders out of the stored configuration, could there be one kind used for both? **The lead's answer: yes, in the window, and the engine need not change.**

**What tells the two apart today** (read by the lead on 2026-12-19):

- **The preset is the only difference,** and it is code (`agent/presets.py:76`): Conductor's runs have Tureen's own tools and the plan; the New Agent's have the OS tools beside them, the tools of sub-agents, and need a working folder. Both take the editable part of their system prompt from the one setting `agent.system_prompt`. Both run under the `agent` profile.
- **The engine reads the preset in about a dozen places,** all asking one thing: does this run work in folders (`presets.works_in_folders`): the loop's system prompt, the folder's instructions file, MCP's roots, a sub-agent's words, the policy's folder checks.
- **The command line already has one kind:** `tureen run` is a Conductor's run, and the same command with `--folder` is a New Agent's (`cli/run.py`, "the run is a New Agent's").

**One kind, as the lead would build it:**

- **One button, New Agent;** the tab's title is "New Agent". The words "New Conductor" leave the window.
- **The Folders page is in every tab,** and its working folder can be "No folder". With no folder the run is a Conductor's; with one it is a New Agent's. The window sends the preset that matches, as `tureen run` does; the engine, the stored runs, recipes and their files keep `preset` as it is.
- **The Tools page shows every tool,** the OS tools among them. With no folder they say "Needs a working folder" and are not sent. One default for a new tab: the New Agent's, which the Conductor's is a part of.
- **A saved agent has no kind.** It holds its tools; where its file tools are on and no folder is chosen, Run is off and the line under the task says "Choose a working folder, or No Folder to run without the file tools." That last choice is **asked:** see below.
- **A session that ran without a folder can be given one,** and its next run is a New Agent's. The engine reads a session's settings only where its preset matches the run's (`loop.AgentKind.fill`); the window sends a whole request each run, so this does not bite, but the package checks it.

**What it costs and what it changes:**

- **Small in the source:** the window's choice of a preset moves from the tab's kind to its folder, and the New buttons become one. About as much again in tests and strings.
- **Saved runs of both kinds open as now.** The sidebar's search by preset (`sessions/list`'s `preset`) is kept for the command line.
- **The word "Conductor" stays in the documentation and the code,** as the name of a run without folders. Whether it stays anywhere the person sees it is the user's choice.
- **WP-268 takes it in,** since it is drawn in the pages; WP-272's drop-down then holds one built-in, "Agent", and the saved ones.

**Asked, if one kind is wanted:**

- **6a.** A saved agent with file tools on, and no folder chosen: is Run off until a folder or "No folder" is chosen (the lead's proposal: a person who forgot the folder is told, not given an agent that cannot touch files), or does it run without them?
- **6b.** Does the word "Conductor" stay anywhere in the window, say as the subtitle of a run with no folder, or go?

### Question 8. No Conductor at all: answered, gone from both

Answered on 2026-12-19 ([answers 15 and 16](#answered-on-2026-12-19)). Kept as it was put to the user.

**The user's question,** 2026-12-19: "I'm starting to consider that we don't need this separate 'Conductor' concept. We could do the same thing with an 'Agent' and limit the tools as a saved configuration if the user chose. Would having no Conductor simplify things, while not losing any functionality?"

**The lead's answer: yes, with one rule in place of the kind: a file tool needs a working folder.** Nothing a person can do today is lost, if a run with no file tool on still needs no folder. Answer 14 says Run is off without a folder; the lead reads it, here, as "where a file tool is on". If every run needed a folder, an agent that only makes images or searches a collection would have to be given one it never uses, and that would be the one loss.

**What answers 13 and 14 have left of the Conductor:**

- **In the window:** the name. "New Conductor" on the empty page and the new-tab menu; its words, "Works with Tureen's own tools: chats, images and more."; the desktop file's action `new-conductor`; the shortcut Ctrl+Shift+C (`main.py:70`). Its icon, `tureen-conductor-symbolic`, marks every agent's run and every recipe, and is only a file's name.
- **In the engine:** the preset `conductor` (`agent/presets.py:76`), named in 24 source files and about 39 test files. What it decides is one thing, whether a run works in folders, and the defaults that follow: Tureen's tools and the plan, where the New Agent's add the file tools and the tools of sub-agents.
- **In what is stored:** every run's record and every agent session's settings hold `preset`; a recipe's document holds it where it is the New Agent's, and a document without it is a Conductor's (`agent/recipe.py:205`). Recipe files on other computers hold it too.

**What a person does today with the Conductor, and with one kind:**

| Today, with the Conductor | With one kind and no Conductor |
| --- | --- |
| A run with Tureen's tools and no folder: images, a collection searched, a decision | A run with no file tool on: no folder asked. One switch on the Tools page turns every file tool off; a saved agent "Images and Research" keeps it so |
| A run that can never touch a file or run a command | The same: with no folder, no file tool is sent, whatever is switched on |
| New Conductor, from the window, the desktop's menu, or Ctrl+Shift+C | New Agent, with a saved agent chosen; the desktop's action and the key go. Saved agents as desktop actions are a later row |
| A recipe that is the Conductor's: no folder, fixed steps of Tureen's tools | The same: a recipe whose tools need no folder runs without one; fixed steps still write no file and run no command |
| `tureen run` without `--folder` | The same; it is one kind already |
| Saved runs of the Conductor | Open as an agent's run with no folder |
| Sub-agents in a Conductor's run, switched on by hand | The same, and on by default, as the New Agent's are (a change) |

**Two depths:**

- **In the window only,** which answer 13 decided already. The name goes from the window, the desktop file and the key; the window sends `preset` from whether a folder is chosen. The engine keeps two presets that nobody sees. Small, and inside WP-268.
- **In the engine too:** one preset, and "works in folders" read from the run's folder in place of its preset; one default for the tools, the file tools sent only where there is a folder; a recipe and a saved agent written without `preset`; `fill`'s rule that a session's settings count only for a run of the same preset dropped. **`preset` is still read for ever** where old data holds it: a stored run, a session, and a recipe file, since a recipe without `preset` and without `tools` must keep meaning Tureen's tools alone. M to L, mostly in tests: [WP-270](#wp-270-one-kind-in-the-engine).

**The lead's proposal: both depths, the engine in its own package before saved agents.**

- **Saved agents are built on one idea, not two.** Without the engine part, every saved agent, recipe and session goes on carrying a kind the person cannot see, and the window has to keep turning a folder into a preset.
- **The rule is one a person can say:** a file tool needs a folder. Today it is two: the kind decides the tools, and the tools decide the folder.
- **Old data keeps its meaning,** because the field is still read; only new things stop writing it.
- **The design page keeps its name.** `conductor.md` is the architecture's page for the orchestrator and its tools' schema (`tools/tureen.py:57`); it is not renamed. The user's pages lose the word.

**Asked:**

- **8a.** Is the Conductor gone in the window only, or in the engine too (WP-270)?
- **8b.** A new tab's tools: every tool on, the file tools among them, so that Run waits for a folder (the lead's proposal: it is the New Agent's today, and what most runs want); or the file tools off until a folder is chosen?

## The packages

Proposed, one at a time, in this order. Sizes are S, M and L, and are guesses. **More rows follow if the user describes more.**

| Package | What | Size |
| --- | --- | --- |
| [WP-268](#wp-268-the-lower-half-as-pages) | The lower half as pages: the agent's row with Thinking beside the model, the task with Run, the switcher and its pages, the menu; the Conductor's the same | L |
| [WP-269](#wp-269-the-lower-half-folded-away-and-back) | The lower half folded away and back: the button, the height kept, half to begin, one line folded | M |
| | **[Stop and look: the layout](#stop-and-look-the-layout):** the user, in a real window | |
| [WP-270](#wp-270-one-kind-in-the-engine) | One kind in the engine: one preset, a file tool needs a folder, `preset` read from old data and no longer written (answer 15) | M to L |
| [WP-271](#wp-271-saved-agents-the-store-and-the-engine) | Saved agents: the store, the document and its check, the engine's calls. Schema 38 (37 is WP-270's migration). No window. | L |
| [WP-272](#wp-272-saved-agents-in-the-window) | Saved agents in the window: the drop-down, save and save as, the mark, the sidebar's section, the Instructions page | L |
| [WP-273](#wp-273-saved-agents-in-files-and-on-the-command-line) | Saved agents in files and on the command line: export, import, `tureen run --agent`, `tureen agents` | M |
| [WP-274](#wp-274-documentation) | Documentation | M |
| | **[Stop and look: saved agents](#stop-and-look-saved-agents)** | |

**What depends on what.** WP-269 needs WP-268. WP-270 needs WP-268, which sends the preset from the folder. WP-271 needs WP-270. WP-272 needs WP-268 and WP-271. WP-273 needs WP-271. WP-274 is last.

**Safety, for every package of this step.** [Step 10's rules](step-10.md#the-packages), whole: never Tureen's real data folder, database or keyring; a scripted model throughout, a real one only at a stop and on the user's word; no signal but the reaper's one; a builder runs the test files it touched, headless, and the whole suite runs in CI; a new or changed string is translated in all 14 catalogues.

### WP-268. The lower half as pages

**Made final on 2026-12-19, as its build began,** with these details settled by the lead from reading the source:

- **A recipe's run keeps WP-237's layout:** its form and, for a recipe for the New Agent, the folder picker scroll together above the line and Run. A recipe leaves only the folders to the person, so it has no switcher. (Corrected on 2026-12-19 from "its pages are those a recipe leaves to the person": one page needs no switcher.)
- **The Tools page's search field is shown always,** at the page's top.
- **The file tools** are the tools only the New Agent's preset lists (`tools/list` with `preset: agent`), as the tab tells them apart today; `tools/list` gives no source, and none is added.
- **`ToolSwitches` keeps its grouped form** (a server's tools in an `Adw.ExpanderRow`) for the chat's tools editor and the MCP pages, which share it; the agent tab gets a flat form.
- **An old Conductor session or draft** (stored preset `conductor`, its tools the preset's default) shows and runs the Conductor's default, no file tool on, with no folder. Where the default shown is not that of the preset a run is sent, the run and the session are sent the tools by name.
- **New Agent gets no shortcut** in Ctrl+Shift+C's place: not decided. **Decided by the user at the first stop and look, 2026-12-20: Ctrl+Shift+A** (`5aeead3`), listed in the shortcuts window. In a text field GTK's own Ctrl+Shift+A (select none) is the one it replaces, if the window's key comes first.

**Built on 2026-12-19 (`9af3d50`).** What the build found:

- **The six rows fit by about 3 px** at 1374×1047 with the handle at half, and only with the editor's rows close together (the picker's labels beside their choices, the chat's thinking level and the task's own model line hidden). Anything more in the lower half, above the pages, costs a row; WP-269's fold is the way to more.
- **The prices and context** stay in the model picker's own line, which wraps in the agent's row, not a line of their own.
- **With a file tool on and no folder granted,** the line under the task says to grant one with Choose Folder… on the Folders page or to switch off Files and Commands; a recipe for the New Agent keeps its old line, as it has no switch to turn off.
- **Save Run as Recipe… follows the run's own preset** (the request it was sent), not the folder chosen since.
- **Further folders may be chosen with no working folder.** A run without one is sent none, though the session keeps them. Left for the stop and look.

- **What it builds:** [the lower half](#the-lower-half) as proposed, for every agent's tab and a recipe's run. The agent's row has no drop-down of agents yet (WP-272): it shows "Agent". **One kind in the window** (answers 13 and 14): one New Agent, the Folders page in every tab, the preset sent from whether a folder is chosen, Run off where a file tool is on and no folder is chosen, one switch for every file tool; "New Conductor", its desktop action and Ctrl+Shift+C go.
- **What it is not:** no new setting, no change to what a run does, to the engine or to what is stored. The Instructions page is WP-272's.
- **What it must keep:** every control the tab has today ([the table](#what-the-tab-has-to-hold)); a draft's values and a saved session's, read and written as now; the keyboard's way through the tab, and every accessible name; the tests that name the tab's widgets by hand, which the package lists before it starts.
- **A recipe's run:** its form in the task's place; its pages are those a recipe leaves to the person (Folders, for a recipe for the New Agent), and the rest are not shown.
- **Done when,** proposed: at the screenshot's size, with the handle at half, the chosen page shows at least six rows of its own; no page has a group to open or a scroller inside it; Thinking stands right of the model; Run and Stop are beside the task; a tab with no folder and no file tool on runs, and one with a file tool on says why Run is off; a draft and a saved session open with every value where it was.

### WP-269. The lower half folded away and back

**Made final on 2026-12-19, as its build began:** no key (A6 is not built); the icon the sidebar's turned on its side.

**Built on 2026-12-19 (`2a4c39a`).** What the build found:

- **Opening restores the lower half's height,** not the handle's position: the same unless the window was resized while folded.
- **A folded handle dragged up** opens the lower half where it is let go, once past the opened half's least height by 12 px; a smaller drag leaves it folded, so a drag held at the fold does not flicker.
- **Folded, the line on why Run is off is hidden** with the rest; Run greyed in the line, its words say "No folder chosen". For the stop and look.
- **The approval card with a 40-line diff** is 324 px high at 1374×1047, and the timeline is 477 px at half: it fits there too, so the test proves it is whole folded, not that folding was needed.
- **The screen reader:** GTK gives Python no read of the pressed state's value; the test reads the role (a toggle button), that the state is set, and the button's state following the fold.

- **What it builds:** [the fold](#the-lower-half-folded-away-and-back): the button, its key, the one line, the height kept for each tab, half to begin; Run folds it once the run is sent (answers 7 and 8).
- **Done when,** proposed: folded and opened again, the lower half has the height it was dragged to; a new tab is at half; folded, the run has all but one line of the tab, and an approval card with a diff of forty lines is read without a drag; the button's state is said to a screen reader.

### Stop and look: the layout

The user opens the tab in a real window, native, with a folder and without, with a recipe and with outside servers' tools, and says what is to change before saved agents are built on it. A list for the user is written when WP-269 is done.

**Reached on 2026-12-19,** after WP-269 (`2a4c39a`). The list for the user is in the lead's message of that day; the points the build left open are under WP-268's and WP-269's "What the build found".

### WP-270. One kind in the engine

**Made final on 2026-12-20, as its build began.** The user chose, at the first stop and look, how old data keeps its meaning: **a migration, schema 37,** gives `preset: conductor` to every stored agent session and draft that names neither a preset nor tools (a Conductor's session where nobody changed a setting stored no request, and the engine read that as the Conductor's). After it, nothing named means the one default, and nothing new writes `preset`. The lead's rules from reading the source:

- **A file tool needs a working folder.** A run works in folders where its record has a working folder; nothing else decides it. The one default is the New Agent's today, the file tools left out where the run has no folder. A request that itself names a file tool with no folder is refused in words.
- **`preset` is read, never written:** a stored `conductor` (old, or marked by the migration) keeps the Conductor's default where nothing names the tools; a run's record is read by its recorded tools; a recipe's `preset: agent` still means it works in a folder, and a recipe that names a file tool works in one too; a recipe with neither `preset` nor `tools` is Tureen's tools alone.
- **`fill` reads a session's settings whatever its preset.**
- **`sessions/list` and `sessions/search` lose their `preset` filter,** which read the runs' recorded preset and has no caller.
- **The words** that name the Conductor or the New Agent as a kind are reworded to the one rule; "New Agent" stays as the tab's title, the button and the action.
- **Saved agents' schema becomes 38** (WP-271).

**Built on 2026-12-20 (`2bed988`).** What the build found:

- **An old Conductor session, once a setting is changed in it, keeps the Conductor's default as tool names** and loses its mark: its meaning is kept, and from then on its tools are named. A draft written before its tools are read keeps `preset: conductor` until they are.
- **A write of the session's request waits while its tools are being read, or could not be:** written earlier, it would drop the stored tools or the mark. A change made in a tab whose read keeps failing is lost when the tab closes.
- **A run with no working folder is sent `allowedFolders: []`,** so the folders a session still keeps (written a moment late, or further ones with no working folder) never reach it.
- **The migration also marks a malformed tools list** (an empty name, a number), as the engine read one as naming nothing.
- **A recipe's run never takes the loop's own tools from the session** (the plan, the tools of sub-agents): a session that has them on no longer makes a recipe that names no tools fail.
- **Save Run as Recipe… refuses any run that worked in a folder,** whether or not Files and Commands was on.
- **The file tools by name** (`presets.FILE_TOOLS`) are read where there is no registry: a recipe's document, the window, the command line (which keeps its own copy, so that a command loads nothing of the agent); tests hold the three equal to the registry's.
- **The man page and the shell completions** had the old words for `--folder`, `--allow-folder` and `--tools`, and were reworded with the strings.
- **For WP-274:** `test_step9_documentation` fails until the pages quote the new words and say schema 37; the pages that name the New Agent or the Conductor as a kind are data-and-upgrades, mcp-client, mcp-server, os-agent, agents, recipes, command-line, tool-calling and README. No page names the removed `preset` filter; `docs/new-features/engine-protocol.md` does.

Was: **Not final.** Decided by [answer 15](#answered-on-2026-12-19); a new tab's default is answer 16's.

- **What it builds:** one preset; whether a run works in folders read from its folder, in the dozen places that read the preset today; one default for the tools, the file tools sent only where there is a folder; recipes, saved runs and sessions written without `preset`; the session's settings read for a run whatever its preset.
- **What it must keep:** `preset` read wherever old data holds it, with the meaning it had: a stored run, a session's settings, a recipe's document and file. A recipe with neither `preset` nor `tools` is Tureen's tools alone, as now.
- **Done when,** proposed: a run with a folder has the file tools and one without has none, whatever was switched on; a stored run, session and recipe of each old preset open and run as before; no new record or document writes `preset`; the tests that name the presets by hand are listed before it starts.

### WP-271. Saved agents: the store and the engine

**Made final on 2026-12-20, as its build began,** with these details settled by the lead from reading the source:

- **The document, format 1:** `format`, `name`, `description`; `target` (`{hostId, model}`, the orchestrator's; absent, the role's); `thinking`; `system` (the instructions); `tools` (the plan and the tools of sub-agents among them; absent, the one default); `agentRecipes`; `roles`; `allowedModels`; `settings` (the session's own overrides). No folder, task, kind or preset: any other field is unknown.
- **`agentRecipes` names the recipes by name,** not by id as a session's request does: a recipe's name is unique, case set aside, and means the same on another computer, as a role's does. WP-272 turns the names into ids when an agent is chosen.
- **`agents/put` is the window's alone** (the class `WINDOW`), and checks the document as a session's settings are checked: the person's own agent is not narrowed. `agents/import` may be called by a command, and checks it as a recipe's: settings only tighten, allowed models only narrow, roles and the target only bind models the profile allows. List and get are `READ`, delete and import `WRITE`, as a recipe's.
- **No `agents/check`:** the five calls of the plan; an import with `dryRun` checks.
- **The session's link** is a new settings part, `agent`: `{id, name, updatedAt}`. Nothing writes it until WP-272.

**Built on 2026-12-20 (`7ea42e1`).** What the build found:

- **An import is narrowed for every profile an agent's run may have,** the window's (`agent`) and a command's (`cli`), not only the caller's. A saved agent's settings become a session's own, which Rule 2 does not check again at a run, so a file imported from a terminal could otherwise have held an approval looser than the window's. A recipe is not affected: its settings are a layer checked at every run.
- **The built-in's name is reserved:** "Agent", case set aside, in English or in the running language.
- **`system` and `description` may not be null** in an agent's document.
- **`thinking` is true or false,** as the tab's switch is; a request's may also be a level, which an agent cannot hold.
- **The recipe store's code is shared** (`store_common.NamedDocuments`), and the agent's check is the recipe's, with hooks. Every recipe test passes unchanged.
- **The directory sent an unknown notice to the jobs signal;** saved agents' notice has its own, `agents`.
- **CI went red on the user pages after WP-270,** which quote the app's words and the schema version. The lead fixed the quotes and the version in `e67e436`, so that CI shows what breaks until WP-274 writes the pages again.

- **What it builds:** the table `agents` (schema 38); the document, format 1, and its check, as a recipe's is checked; the engine's calls (`agents/list`, `agents/get`, `agents/put`, `agents/delete`, `agents/import`) and their notice; a session's settings that name the agent they came from and when it was last changed.
- **Done when,** proposed: an agent is put, read, renamed, listed and deleted through the engine; a name taken in another case is refused; a document with an unknown field, a tool that does not exist or a setting that loosens is refused with its field named; the database moves from 37 to 38 and back up from a copy of a store at 37 (corrected on 2026-12-20 from 36 to 37: 37 is WP-270's migration).

### WP-272. Saved agents in the window

**Made final on 2026-12-20, as its brief was written,** with these details settled by the lead from reading the source:

- **The Instructions page** comes after Asking. Its text field fills the page. Left empty, Tureen's default instructions for an agent (the setting `agent.system_prompt`) are used, and **Start from the Default** copies them in to edit. (Corrected on 2026-12-20 from "the instructions in Preferences": that setting is not shown in Preferences.) What is typed is kept in the session's `request.system`, which the tab reads today but never writes, so a write of the tools dropped a stored `system`.
- **The drop-down** takes the place of the "Agent" label, with "Agent", the built-in, first. Choosing asks nothing. It copies the model, Thinking, the instructions, the tools, the recipes, the roles, Only These Models and the asking settings. The recipes' names become the ids of the saved prompt recipes of those names, and a name none has is left out and said. Choosing "Agent" puts the defaults back. The folders and the task are never touched.
- **The mark** compares the tab with the agent as it is now. "Agent" has no mark and no Save Changes.
- **The tab's menu** has Save as Agent… and Save Changes to "{name}". Rename, Duplicate ("{name} (Copy)") and Delete are the sidebar's.
- **The tab bar's "+"** in the Agents section is a split button while there are saved agents, its menu the saved agents. The empty page lists them under New Agent. One window action, taking the agent's id, opens a tab with it chosen.

**Built on 2026-12-20 (`a34b142`).** What the build found:

- **The drop-down is off while choosing cannot be safe:** while a run is sent, the tab loads, or the session's settings or the tools are being read or could not be. A choice then would have written a request without the session's folders, or been overwritten by the read.
- **The recipes an agent names are compared and saved as chosen,** whether or not they can run in this tab now (one that works in a folder, in a tab with none). **Known limit, for the stop and look:** the session's own `request.agentRecipes` keeps only those that can run now, as before, so a session reopened after such a run shows the mark.
- **A rename is nothing new to take:** where only the name or the words changed, a tab that took the agent quietly takes its new name, with no line.
- **The model an agent sets is not kept by a session until a run,** as any model chosen in a session's tab is not. Reopened without a run, the newest run's model is chosen, and the mark shows. Known limit, for the stop and look.
- **The session's own overrides are kept whole,** where the guards kept only those they show: an agent's other settings would have been dropped on a session's first read.
- **A saved agent's target is kept only where a run would send one,** not where the picker shows the orchestrator role's binding.
- **A recipe tab's menu** was never in Run's row: WP-269 appended it while it was still in the agent's row, which GTK refuses. Fixed here.
- **A name 64 characters long** costs the Tools page none of its six rows: the drop-down is held to 24 characters and the picker narrows.
- **Underscores in an agent's name** are doubled in the split button's menu, which reads mnemonics.

- **What it builds:** the agent's drop-down in the tab's first row, with "Agent" first; Save as Agent… and Save Changes in the menu; the mark where the tab differs from its agent, and the line where the agent has changed since, with Use Its New Settings; the Agents section in the sidebar, with Rename, Duplicate and Delete; the new-tab menu and the empty page offering saved agents; the Instructions page (answer 10).
- **Done when,** proposed: an agent saved from a tab opens in a new tab with every page as it was saved; a change in the tab marks the agent and Save Changes clears the mark; a session made from an agent that was changed later keeps what it had, says so, and takes the new settings when asked.

### WP-273. Saved agents in files and on the command line

**Made final on 2026-12-20, as its brief was written,** with these details settled by the lead from reading the source:

- **The Agents sidebar's one import button** (Import Recipe…) becomes a menu button, "Import…", with Import Recipe… and Import Agent…. An agent's file is checked with `dryRun` and shown in short before Import, as a recipe's is.
- **`tureen agents delete`** asks for the name again on a terminal, as `tureen collections delete` does; `--yes-delete` asks nothing.
- **`tureen run --agent NAME`** lays the command's options over the agent: `--host`, `--model` and `--role` over its model, `--system` over its instructions. `--tools` narrows the agent's tools, and a name the agent does not have is refused. Its roles, allowed models and settings become the new session's own, as in the window, and the command's limits stay the request's, which only tighten. A command may already give a new session its settings, so `--agent` opens no new way around the asking.
- **Without `--folder`,** the agent's file tools are left out of the run and a line on standard error says so; its recipes that are not saved here are left out and said too.

- **What it builds:** Export… and Import… for an agent's file, in the window and as commands; `tureen run --agent NAME` with the other options laid over it; `tureen agents list`, `show`, `export`, `import` and `delete`; completion for the names.
- **Done when,** proposed: an agent exported and imported elsewhere has every field; a file that names a folder, or would loosen the asking or grant a folder is refused, naming the field; `tureen run --agent` runs with the agent's tools and model, and `--tools` laid over them narrows them.

**Built on 2026-12-20 (`ef3cbaf`).** What the build found:

- **An agent that names a model is refused on another installation** unless a host there has the same id (`target: names a host that does not exist.`, and the same for its roles and allowed models): host ids are made at random for each installation. This is WP-271's check, shared with recipes, which have had the same limit since step 9. Imported into a second data folder whose host has the same id, every field arrives. For the stop and look.
- **A run with `--agent` gives the new session a `request` part** as well, holding the tools, instructions, Thinking and recipes the run was sent, and no folder, so that the session opened in the window shows what it ran with, as a tab's session does. A run without `--agent` still gives none.
- **An agent's stored asking settings are checked against the profiles once,** when it is saved or imported. A profile tightened afterwards in Preferences is loosened again by choosing that agent, in the window or with `--agent`. It opens no new way around the asking, since any unmarked sender may give a new session looser settings of its own; for the stop and look.
- **What is left out is said on standard error:** the file tools without `--folder`, the recipes that no saved prompt recipe here has the name of (only while the sub-agent tools are on, as only then are recipes sent), and the tools this daemon does not list.
- **The recipe's file helpers in `export.py`** now share private helpers with the agent's; their words and behaviour are unchanged.

### WP-274. Documentation

The user's pages for the tab and for saved agents, and the command's page; screenshots of the new tab for the store entry, if the proposals' A2 has not been taken by then.

**Made final on 2026-12-20:** the screenshots are left out. The proposals' A2 says they are the user's own, taken on a real desktop; they wait for it.

**Built on 2026-12-20 (`47b8606`).** What the build found:

- **A new tab cannot run until a working folder is chosen or Files and Commands is switched off:** every file tool is on in a new tab, as the one default has them, and a file tool needs a working folder. The pages say so, with the line under the task.
- **Save Task as Recipe… in a new tab saves a recipe that works in a folder,** as the file tools are on, unless Files and Commands is switched off first.
- **Choosing Agent keeps the model chosen:** the built-in names no model, so the picker stays; every other setting goes back to a new tab's.
- **The fold has no key:** WP-269 left it to the proposals' shortcuts window (A6); the pages describe the button and the handle.
- **The repository's README** still named the Conductor and the New Agent as kinds; the lead reworded it with the pages.
- **A new test, `tests/test_step11_documentation.py`,** in the core job, holds the pages' quoted words, the New Agent's key, the `tureen agents` and `--agent` commands, the file limits and the desktop actions to the source.

### Stop and look: saved agents

The user makes, changes, exports and imports an agent in a real window, and runs one from the command line. A list for the user is written when WP-274 is done.

---

## Related

- [The package proposals](package-proposals.md): the options step 11's other packages may be picked from
- [Step 10](step-10.md): the step before, and the safety rules this step keeps
- `documentation/agents.md` and `documentation/recipes.md`, in the app's own repository: the tab and recipes as they are described to the user today
