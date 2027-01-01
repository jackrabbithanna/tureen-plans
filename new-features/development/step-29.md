# Step 29. Room to grow in the source

Begun as a plan on 2027-01-01. **Planning is open. Nothing is built.** It is built right after [step 25](step-25.md), before [step 26](step-26.md). This page turns three rows of the [package proposals](package-proposals.md#room-to-grow) into packages: **I1**, each thing declared in one place, **I7**, the biggest classes taken apart, and **I14**, a folder for every file and a rule for who may import whom. It proposes WP-544 to WP-557 of the [development plan](README.md). Step 28 ends at WP-539, and WP-540 to WP-543 are left free for it to grow. The next number after this proposal is WP-558.

Nearly every feature of Tureen passes through the same few files. After this step a new one should mostly stand in files of its own, a builder should need to read less before it starts, and a change should break fewer tests far from it. **A person who uses Tureen sees no difference.**

| Part | What it holds |
| --- | --- |
| [What the user asked for](#what-the-user-asked-for) | The request, and what is decided |
| [What was measured](#what-was-measured) | Where changes meet today, and what that says of I1 and I7 |
| [What the source has today](#what-the-source-has-today) | How a call, a tool and a setting are declared, and how the four classes hang together |
| [How it is built](#how-it-is-built) | The rules for every package |
| [The packages](#the-packages) | WP-544 to WP-557 in build order, which is not that of the numbers |
| [What must hold](#what-must-hold) | Acceptance across packages |
| [Stop and look](#stop-and-look) | Two points to decide whether to go on |
| [Choices still open](#choices-still-open) | What the user decides, with recommendations |
| [Risks and later work](#risks-and-later-work) | What could go wrong, and what is left out |

## What the user asked for

| Standing | Request |
| --- | --- |
| Said on 2027-01-01 | "This project is getting quite large, and at some point we'll need to think about how to organize or architect better to improve our process." |
| Asked on 2027-01-01 | Begin this page for I1 and I7. |
| Decided on 2027-01-01 | **The whole step is built right after [step 25](step-25.md), before any other step:** "Maybe best just to do all of these after step-25. Get ourselves organized before we take on any more steps." So [step 26](step-26.md) waits for it. All packages are meant, [WP-549](#wp-549-the-course-of-a-run) and [WP-552](#wp-552-the-agents-tab) among them, which go beyond I7. |
| Decided on 2027-01-01 | **The 133 loose files are sorted into folders in this step too** (I14, WP-554 to WP-557): "Let's bake in sorting the 133 loose files in step-29 as well. No reason to do half measures." |
| Open | The details of the packages, their sizes, the targets, and what each [stop](#stop-and-look) finds. |

## What was measured

On the tree of `23cc37c`, over the 287 commits from 2026-12-10 that changed the source. `tools/spread.py` takes the first table again.

| | |
| --- | --- |
| Large commits (eight source files or more) | 170 |
| Of these, commits that changed one of the six biggest files | 143, or 84 in 100 |
| Source files in a large commit | 14, in 5 folders (medians) |
| Most often changed | `engine/own.py` 101 times, `agent/loop.py` 99, `widgets/agent_view.py` 89 |

**Then each commit's changed lines were matched to the methods they stand in.** This is the finding that shapes the step. "Would stay" is what remains in the class once the groups named in [the source today](#the-four-classes) have moved out.

| Class | Commits | One method that keeps being changed | Would stay |
| --- | --- | --- | --- |
| `AgentKind` in `agent/loop.py` | 99 | `_run`, 248 lines, in 46 | 824 of 2,120 lines, changed in **76** of the 99 |
| `AgentTab` in `widgets/agent_view.py` | 89 | `__init__`, 583 lines, in **60** | 1,243 of 3,327 lines with `__init__` |
| `Executor` in `tools/executor.py` | 59 | `_settle`, 229 lines, in 29 | 182 of 1,941 lines |
| `Engine` in `engine/engine.py` | 55 | `__init__`, 88 lines, in 21 | 271 of 2,012 lines |

So **moving code out, which is all that I7 says, makes the files smaller and the reading less, and would hardly change how often features meet.** They meet in the one method that puts everything together. The step therefore has two kinds of packages: those that move code and change nothing, and those that change how a feature is joined on ([WP-549](#wp-549-the-course-of-a-run) and [WP-552](#wp-552-the-agents-tab)). The second kind goes beyond I7 as it was written.

**Not measured:** what share of the time of a build this would save. The matching by method was done once with a script that is not kept; WP-544 makes it a tool.

## What the source has today

### An engine call

Counted for `projectPlans/list`. Adding it meant a line in each of these, beside the work itself:

| Where | What is written there |
| --- | --- |
| `engine/calls.py`, `OWN_ACCESS` | Who may call it: `READ`, `WRITE` or `WINDOW`, with the reason beside it |
| `engine/own.py`, `DEFS`, twice | The schema of what goes in and of what comes out |
| `engine/own.py`, `CALLS` | Which method of the engine carries it out |
| `engine/client.py`, a method | The same call from a window or a command |
| `engine/project_plans.py` | The work |
| `tests/test_own_calls.py`, twice | Valid params in `SOME`; its class in `WRITES` or `WINDOW_CALLS` |
| `tests/test_client.py` | The number of calls that wait the ordinary time, 142 |
| `tests/test_socket.py` | Its class again, in `WRITES` |

That is six places in the source and four in the tests. A call that waits longer than usual has a line in `TIMEOUTS` too, one that may carry a key a line in `SECRET`, and one that is told who asks a line in `own_methods`. There are 187 such calls in 31 families.

Four things here are right and stay:

- **The access lists of the tests are written by hand on purpose.** They say a second time, apart from the source, who may make which call. A list made from the source would agree with any mistake in it.
- **The client loads none of the engine's calls.** `test_window_imports` (`CLIENT_SPARES`) and `test_cli` hold `engine/own.py`, `engine/calls.py` and `jsonschema` out of a command's start.
- **The client's methods are written out,** so that `mypy` and a reader see them.
- **`Engine` is already put together from 32 classes of calls,** one or more for each family.

### A tool and a setting

- **A tool** declares much about itself on its class (`tools.types.Tool`: its schema, its risk, `unasked`, `withheld`, `in_turn`). What others must know of it is listed by name elsewhere: the groups in `agent/presets.py`, `NEVER_OUTSIDE` in `tools/types.py`, the words in `run_words.py`, and more in the executor, the policy, the approval card and the command line. The two writing tools of WP-466a2 changed 26 source files beside the catalogues.
- **A setting** is nearly there: a `Descriptor` in `settings_registry.py` or beside what it governs holds its key, kind, default and words, and the store and Preferences read it. What is left by hand is the table `KEYS` in `tests/test_settings_store.py`, the order of the rows, and the user's page. **No package is proposed for settings.**

### The four classes

Lines and commits of each group of methods. "Called back" is how many of the group's methods the rest of the class calls.

| Class and group | Lines | Commits | Called back | Fields of the class it uses |
| --- | --- | --- | --- | --- |
| **`AgentKind`** | | | | |
| A project's plan: note, news and the room for them | 349 | 11 | 11 | 1 |
| Trimming and compact | 322 | 30 | 12 | 2 |
| Models, roles and the host asked | 218 | 38 | 12 | 2 |
| The session's own plan | 186 | 12 | 14 | 1 |
| Instructions and folders | 138 | 16 | 15 | 2 |
| Skills and memory | 83 | 8 | 9 | 3 |
| **`Executor`** | | | | |
| Asking and answers | 646 | 24 | 19 | 5 |
| Running a call and what comes back | 507 | 30 | 9 | 1 |
| Going on with calls that waited | 463 | 34 | 2 | 2 |
| Permits and limits | 143 | 9 | 0 | 2 |
| **`Engine`** | | | | |
| Starting a run | 451 | 13 | 7 | 17 |
| Compact and counting tokens | 388 | 14 | 0 | 11 |
| Answers, and who may give them | 326 | 7 | 5 | 13 |
| **`AgentTab`** | | | | |
| `__init__` | 583 | 60 | 0 | 179 |
| The saved agent | 560 | 20 | 16 | 61 |
| Sending and steering | 342 | 19 | 14 | 40 |
| Recipes | 323 | 17 | 11 | 37 |
| Tools and folders | 277 | 24 | 22 | 33 |
| Plans and What Is Sent | 233 | 21 | 14 | 24 |
| The draft | 164 | 14 | 10 | 32 |

- **The loop and the executor come apart easily.** They keep almost nothing on themselves: what a run knows is in its context, in `_Stretch` and in `_Request`.
- **The engine has a pattern to follow.** A group becomes one more class of calls. `_Run`, 874 lines in the same file, is a class of its own already and only has to move.
- **The tab is the hard one.** Nearly everything it knows is a field set in `__init__`. Some parts have left it before and show how: `DraftController`, `WhatIsSent`, `WorksOn`, `SidePane`.

### The files with no folder

133 files, 45,700 lines, stand in `src/` itself. They were read for what they are and for who imports them, and sorted on paper. **The table is a proposal;** [WP-554](#wp-554-where-each-file-belongs) settles it file by file.

| Folder | Files | What belongs there |
| --- | --- | --- |
| `store/` | 33 | What is kept: the database, its connections and upgrades, and each repository |
| `settings/` | 6 | The registry, the policy, and the settings file |
| `shared/` | 32 | Small modules with no window and no store that many parts use: records, artifact ids, hidden text, lanes, line differences, credentials |
| `words/` | 7 | What is said to a person of a run, a rule, a change or an import |
| `runs/` | 9 | The kinds of run that are not an agent's: a chat, a comparison, a decision, an image |
| `library/` | 4 | Knowledge, its service, and what is read from the web and from PDFs |
| `chatgpt/` | 6 | Sign-in, sessions and connections of a ChatGPT plan |
| `view/` | 16 | What the widgets use and is no widget of a tab: Markdown, drafts, sending, the directory |
| `window/` | 13 | The windows themselves and what starts them |
| `mcp/`, which is there | 1 | `mcp_import.py` |
| `src/` | 6 | What starts a process: `main`, `daemon`, `runtime`, `services`, `search_provider`, and `__init__` |

**File by file,** as first sorted:

| Folder | Files |
| --- | --- |
| `store/` | `agent_folders`, `agent_store`, `artifact_store`, `collections_store`, `connections`, `database`, `diagram_store`, `file_changes`, `history`, `host_store`, `knowledge_store`, `legacy_tables`, `library_repository`, `mcp_servers`, `notes_store`, `origin_store`, `plan_work_store`, `project_plan_store`, `project_store`, `project_task_store`, `recipe_store`, `rule_store`, `run_costs`, `run_derived`, `run_store`, `session_states`, `settings_store`, `skill_store`, `storage`, `store_common`, `vectors`, `web_store`, `writer` |
| `settings/` | `allowed_entries`, `settings_changes`, `settings_descriptors`, `settings_file`, `settings_policy`, `settings_registry` |
| `shared/` | `artifact_ids`, `asked_together`, `attached_text`, `called`, `citations`, `context`, `credentials`, `fallbacks`, `flatpak`, `hidden_text`, `host_account`, `image_bounds`, `image_convert`, `image_files`, `keys`, `lanes`, `line_diff`, `markdown_syntax`, `model_summary`, `plan_compare`, `plan_sections`, `project_models`, `project_words`, `quick_model`, `records`, `run_instructions`, `search_reader`, `sent_files`, `sites`, `skill_choice`, `structured`, `tool_calling` |
| `words/` | `attach_failure`, `change_words`, `import_words`, `rule_words`, `run_words`, `task_words`, `too_long` |
| `runs/` | `chat_run`, `comparison`, `decision`, `decision_run`, `generate_run`, `image_generation`, `image_run`, `model_conversation`, `tool_run` |
| `library/` | `knowledge`, `knowledge_service`, `pdf_text`, `web_import` |
| `chatgpt/` | `chatgpt_lines`, `chatgpt_oauth`, `chatgpt_reasons`, `chatgpt_records`, `chatgpt_sessions`, `chatgpt_sign_in` |
| `view/` | `bubbles`, `diagram_block`, `directory`, `drafts`, `export`, `markdown_view`, `math_render`, `model_manager`, `named_diagrams`, `notifications`, `plan_comments`, `plan_pictures`, `project_giving`, `sending`, `tab`, `window_state` |
| `window/` | `activity_window`, `app_context`, `global_shortcut`, `host_manager`, `open_files`, `preferences`, `quick_ask`, `session_links`, `startup`, `window`, `window_context`, `window_link`, `window_notices` |

**What the sorting showed.** With these folders in an order, lowest first (`shared`, `settings`, `protocol`, `store`, `library`, `words`, `providers`, `mcp`, `chatgpt`, `diagrams`, `skills`, `tools`, `runs`, `agent`, `engine`, `view`, `widgets`, `window`, `cli`), 1,837 imports go from one folder to another and 152 of them, from 85 files, go the wrong way. Without one more move it would be 256: **five small files of `engine/` are used by everybody,** `errors`, `events`, `names`, `records` and `schema`. They are what the daemon and its clients have in common, and get a folder of their own, `protocol/`. `cli/output.py`, which the tools and the engine import, is the same case.

**Where the path of such a file is written:** about 1,180 import lines in 370 test files and 1,100 in the source, 138 names as text in tests (`'src.records'`), `src/meson.build`, `po/POTFILES.in` and some 19,000 reference lines of the catalogues, the lists of `pyproject.toml`, `.github/workflows/validation.yml`, `test_architecture`, `test_window_imports` and `test_cli`, and the scripts in `tools/` and beside these pages.

## How it is built

**Rules for every package**

1. **Nothing that is stored, sent or shown changes.** No migration, no new string, no change of a request to a model, of a call's answer or of a log's event. A fault that is found on the way is written down and mended in a commit of its own.
2. **Moving and changing are never in one commit.** A commit that moves says so in its first line, and [the proof](#wp-544-the-proof-and-the-measures) shows that the code is the same. A reviewer then reads only what is not.
3. **What is replaced goes.** No forwarding names left for later, no switch between old and new. Names of `AgentTab` that the tests use are the exception, as [WP-552](#wp-552-the-agents-tab) says.
4. **Parts know less than the whole.** A module that has left a class is given what it needs. It does not get the class to reach back into. Where a group cannot be cut so, it stays, and the page says why.
5. **Nothing is made general before two features need it.**
6. **The tests stay as they are,** but for a path that moved. A test that must change otherwise is named in the builder's report, with the reason.
7. **One package at a time, with nothing else in the tree.** No other step is built meanwhile.

**Who reviews.** WP-545, WP-546 and WP-550 touch who may call what and what is asked before a tool runs. They go to `tureen-reviewer-sensitive`, whatever their size.

## The packages

| Package | What | Size |
| --- | --- | --- |
| [WP-544](#wp-544-the-proof-and-the-measures) | A tool that proves that moved code is the same, the measures by method, and a bound on the biggest classes | S |
| [WP-545](#wp-545-one-family-of-calls-in-one-place) | The eleven calls of a project's plans declared in one place | M |
| | **[Stop and look, the first](#stop-and-look)** | |
| [WP-546](#wp-546-every-call-in-one-place) | The other thirty families, and the lists made from them | L, in two halves |
| [WP-547](#wp-547-a-tool-in-one-place) | What others must know of a tool, in one place | L, in two halves |
| [WP-554](#wp-554-where-each-file-belongs) | The table of folders settled, the rule for imports, a script that moves, and what the daemon and its clients share | M |
| [WP-555](#wp-555-what-is-kept) | `store/` and `settings/`, 39 files | M |
| [WP-556](#wp-556-what-is-shared) | `shared/`, `words/`, `runs/`, `library/` and `chatgpt/`, 58 files | M |
| [WP-557](#wp-557-the-windows) | `view/` and `window/`, 29 files, and the one that goes to `mcp/` | M |
| [WP-548](#wp-548-the-loops-parts) | Plans, compact, models and skills out of `AgentKind` | L, in two halves |
| [WP-549](#wp-549-the-course-of-a-run) | How a feature takes part in a run without a change of `_run` | L |
| | **[Stop and look, the second](#stop-and-look)** | |
| [WP-550](#wp-550-the-executors-parts) | Asking, running and going on, each a module | L, in two halves |
| [WP-551](#wp-551-the-engines-parts) | `_Run` in a file of its own; compact, starting and answers as classes of calls | M |
| [WP-552](#wp-552-the-agents-tab) | The tab put together from parts that each make their own | L, in two halves |
| [WP-553](#wp-553-what-came-of-it) | The measures again, the pages, and what to do about CI | S |

**Why this order.** The calls come first: no module moves, one family can be tried alone, and every later package has fewer lists to keep right. The folders come next: what is taken out of a class later has a place to go, and the rule says at once if it reaches the wrong way. The loop comes before the tab, since it is changed most often and comes apart most easily. The tab is last of the four, when the way of working is known.

**What needs what.** All need WP-544. WP-546 needs WP-545, WP-555 to WP-557 need WP-554, and WP-549 needs WP-548. WP-547, WP-554, WP-548, WP-550, WP-551 and WP-552 need none of the others, so the step can be ended after any package if a stop says so.

### WP-544. The proof and the measures

- **`tools/moved.py`** compares two revisions function by function. It says which are the same but for their place, their indent and the name of what they belong to (`self.` against an argument), and lists the rest. It reads and runs nothing.
- **`tools/spread.py`** gains the matching of commits to methods, so that [the second table above](#what-was-measured) can be taken again.
- **A bound in `tests/test_architecture.py`:** the lines of the four classes, and of the methods `_run`, `AgentTab.__init__` and `_settle`, may not pass today's figure. Each package of this step lowers them. A later step that must raise one does so in the same commit, with the reason beside the figure.

**Done when** `moved.py` finds a function that was moved unchanged, one that was moved with one word changed, and one that is gone, in a small made-up case and in one past commit of Tureen's.

### WP-545. One family of calls in one place

The trial. Only `projectPlans/*`, eleven calls.

- **One declaration for each call:** its name, the engine's method, who may make it and why, the schemas in and out, how long a client waits, whether it may carry a key, and whether the engine is told who asks. It stands in a module of its own for the family.
- **`OWN_ACCESS`, `CALLS`, `DEFS`, `TIMEOUTS` and `SECRET` get the family's rows from it.** The other families stay as they are beside it.
- **The client must stay as light as it is.** What it needs, the name and the wait, has to be readable without the schemas and without `jsonschema`. Two ways to weigh: the declaration in two modules, or one module of plain data that imports nothing of the engine's inside. Try the second first.
- **The client's methods stay written by hand.** A test compares them with the declarations: one for each call and none too many.
- **Of the tests' lists,** the number in `test_client` and the second list in `test_socket` are made from the declarations. **One list by hand stays,** in `test_own_calls`: who may make which call.

**Done when** a made-up twelfth call in this family needs its declaration, its method, the client's method, its valid params and its line in the one access list, five places in place of ten, and when a wrong access in the declaration is caught by a test.

**Leave out** the other families, and any change of what a call does.

### WP-546. Every call in one place

**Only if the first stop says so.** In two halves: first the families that only read a store or are a window's alone, then those with a caller, a holder or a wait of their own (`hosts`, `plans`, `sessions`, `servers`, `documents`, `skills`), and the lists that are left.

- The functions in `own.py` that turn rows into records go to the family they belong to. What several families share stays.
- The reasons that stand in `OWN_ACCESS` as comments go with each call. They are decisions and none may be lost.
- `own_methods` no longer names calls: a declaration says whether the call is given the caller or the holder.

**Done when** `engine/own.py` holds no call, the 187 calls are the same by name, access, schema, wait and answer as before, compared by a script over both revisions, and the start of a command and of the window loads nothing new.

### WP-547. A tool in one place

In two halves: first a survey and the table, then those who read it.

- **First, every place that names a tool of Tureen's own** outside its module, in the source and in the tests, with what each wants to know: which group it is in, who is offered it, what it is called in a timeline, whether it is counted, whether an outside client may have it. A [mapper](lead-prompt.md) does this before the brief.
- **Then one row for each tool, in a light module,** since the window and the command line read names without loading the tools. What the class already says is not said twice.
- **The groups in `presets.py`, `NEVER_OUTSIDE` and the lists of the command line are made from it.** What a saved agent or a recipe has stored by name keeps its meaning.

**Done when** the next tool, tried with a made-up one, changes its own module, the table, its words and the tests of what is offered. The list of places the survey found is on this page, with what became of each.

### WP-554. Where each file belongs

- **The table of [folders](#the-files-with-no-folder) settled,** file by file, on this page. A file that fits two folders goes to the lower one.
- **A file keeps its name.** `settings_registry.py` becomes `settings/settings_registry.py`. That says "settings" twice, and every plan, note and search finds it as before.
- **The rule in `tests/test_architecture.py`:** the folders in their order, and no import from a lower one to a higher. Today's exceptions are listed by file and may only become fewer. An import inside a function counts too.
- **`tools/move_modules.py`** takes a list of old and new places and changes all that [names a path](#the-files-with-no-folder), the reference lines of the catalogues among it, with no other change to them. It says what it found as text and did not dare to change.
- **First used on the shared files:** `protocol/` out of `engine/`, and the part of `cli/output.py` that is not about a terminal. `schema.py` has data files beside it that move along.
- `engine/reaper.py` stays where it is, though the tools use it. It is the one place that may end a process, and the tests name it.

**Done when** the script run on its own result changes nothing, the rule fails for a made-up import the wrong way, and CI is green.

### WP-555. What is kept

`store/` and `settings/`. Moves only.

**Done when** `test_architecture` says by folder, and no longer by a list of names, who may use the database; a data folder of the version before opens; and CI is green.

### WP-556. What is shared

`shared/`, `words/`, `runs/`, `library/` and `chatgpt/`. Moves only. `knowledge.py` goes to `library/`, since a folder `knowledge/` beside imports of its names would be read two ways.

**Done when** a command's start loads no more than before, and CI is green.

### WP-557. The windows

`view/`, `window/` and `mcp_import.py`. Moves only.

- The `.ui` files and `style.css` stay where `tureen.gresource.xml` names them.
- **`src/` then holds the files that start a process,** and a test refuses a new one beside them.

**Done when** the application, the daemon, a command and the desktop's search provider each start from **an install into an empty folder,** and CI is green. An install over an older one proves nothing here: Meson leaves the old files in place, and a forgotten import would find them.

### WP-548. The loop's parts

Moves only. In two halves: first a project's plan and the session's own plan (535 lines), then trimming and compact, models and roles, skills and memory (623 lines). Instructions and folders follow if they can be cut by rule 4.

- Each group becomes a module under `agent/`, of functions or of one small class, given the application, the context and the stretch.
- `_Stretch` and `_Request` go to a module of their own first, since every part reads them.

**Done when** `moved.py` finds nothing changed but what the report names, `AgentKind` is under 1,100 lines (2,289 today), and the tests of the loop pass with no change but paths.

### WP-549. The course of a run

**The one package that changes how the loop is written, and the least certain.** `_run` and `_request` say in order what happens in a stretch: the target is checked, skills and plans are given, trimming or a compact comes first, the request goes, the reply is stored. Each feature adds its line to them.

- **First, on paper:** that order as it is today, each step with what it needs, what it leaves and why it stands where it does. It goes on this page before anything is written. WP-467 showed how much hangs on it: the room for a plan can be reckoned only once everything else is there.
- **Then a list of steps,** written out in one place in their order, each asked whether it is due and then run. The order stays plain to read. Nothing registers itself from elsewhere.
- **Proof:** the requests of a fixed set of scripted runs are recorded before and after, and are **the same byte for byte:** a new chat, a plan, a note of a project's plan, a compact, a sub-agent, a wait and a restart. A host's cache depends on that too.

**Done when** the recorded requests and events are the same, and a made-up feature that adds a message before a request changes the list by one line and nothing else in `loop.py`.

**Stop and say so** if the steps turn out to lean on each other so much that the list would hide it. Then WP-548 is where the loop stays.

### WP-550. The executor's parts

In two halves: first asking and answers, with permits and limits (789 lines), then running and going on (970 lines), where `_settle` is taken apart by what it settles.

**Done when** each part is a module, a call that waits for an answer and a restart goes on as before, and the policy's tests pass unchanged. **Review focus:** the order of the checks before a call runs, and that no way leads round a question.

### WP-551. The engine's parts

- **`_Run` moves** to a module of its own.
- **Compact and counting tokens, starting a run, and answers** become three more classes of calls, as the 32 are.
- `Engine.__init__` stays. It makes the stores and the services, and is the one place where they are all seen.

**Done when** `engine.py` is under 1,500 lines (3,410 today) and `moved.py` finds nothing changed but what the report names.

### WP-552. The agent's tab

In two halves: first the saved agent and recipes, then the draft, plans, tools and folders, and sending.

- **A part is a small class that makes its own rows and fields,** is asked for what it adds to a request, and is told when something changed. `__init__` makes the parts and puts them in their places.
- **98 test files use 183 names of the tab, 4,837 times.** 58 of the names are private. The widgets a test presses (`chat_input`, `run_button`, `draft`, `timeline`) stay reachable on the tab under their names. A private name moves with its part, and the tests follow in the same commit.
- **The order in which rows are made is the order of the keyboard's focus.** It may not change.

**Done when** `AgentTab.__init__` is under 200 lines, a screen capture of the tab is the same before and after, and a made-up part with one row changes its own file and two lines of the tab.

### WP-553. What came of it

- The sizes and the "called back" figures again, beside those at the head of this page. **Whether features meet less often cannot be known yet,** since nothing else is built meanwhile: `spread.py` is run again after the first three packages of step 26, and the result is written here.
- **The pages of steps 26, 27 and 28 are put right before step 26 begins.** They name 19, 37 and no source files, of which one and seventeen have no folder today. Each package of this step keeps a list of what it moved, and a [mapper](lead-prompt.md) goes through the two pages with it.
- [`source-map.md`](source-map.md) and the [agent brief](agent-brief.md): the table of lists kept by hand, without those that are gone.
- A recommendation to the user on I15 (CI by area), which this step leaves alone. With folders and a rule between them, it can be told for the first time what a change can reach.

## What must hold

| Scenario | Evidence | Packages |
| --- | --- | --- |
| A command an agent started makes a call that is the window's alone | It is refused, by a list a person wrote and not by one made from the source | 545, 546 |
| A call is declared with the wrong access | A test fails and names it | 545, 546 |
| `tureen` is started to list sessions | It loads no more modules than before, and no `jsonschema` | 545, 546, 547 |
| A session begun before this step is opened and gone on with | The log is read, the same request is sent, and the host's cache still serves | 548, 549 |
| A run waits for an answer, Tureen is restarted, and the answer is given | The run goes on as before | 548–551 |
| A tool asks, and the answer is Do Not Run | It does not run, and the model is told in the same words | 550 |
| A saved agent and a recipe name their tools | They have the same tools as before | 547 |
| A draft is restored with a saved agent, a folder and a plan | The tab shows the same, in the same order, with the same focus | 552 |
| Tureen is installed into an empty folder | The application, the daemon, a command and the search provider start | 554–557 |
| A file of `store/` imports one of `agent/` | A test fails and names both, unless it is one of today's exceptions | 554 |
| The catalogues after the moves | Every translation is there, and only the reference lines are different | 554–557 |
| A later step adds to one of the four classes | It raises no bound without a reason beside it | 544 |
| Step 26 is begun from its page | Every file and function the page names is there | 553 |

## Stop and look

There is nothing new to try in the application, so each stop is about the figures, with a day of ordinary use behind it.

1. **After WP-545.** Look at the one file of the eleven calls beside what it replaced. Is a further call plainly easier to add, and is it as easy to see who may make it? **If not, WP-546 is not built,** and the step goes on with WP-547.
2. **After WP-549.** Use Tureen for a day, with a plan and a long session among it. Then try it on paper with two features that are planned, WP-481 and one of step 27 that adds something to a request: which files would each change now, and which before? Go on with the other three classes if that is plainly fewer. If it is not, say what to do otherwise before WP-550.

## Choices still open

| Decision | Options | Recommendation |
| --- | --- | --- |
| The names of the folders, and a file's own name | As in the table; or shorter file names, such as `settings/registry.py` | **As in the table, and every file keeps its name.** |
| What is done about the imports that go the wrong way | Mend them all in this step, or list them and let the list shrink | **List them.** Mending 152 means changing code, which a move must not. Those that a later package of this step touches are mended there. |
| The access lists in the tests | By hand, or made from the declarations | **One by hand.** It is the only second opinion on who may do what. |
| The bound on the big classes | A test that fails, or a figure to look at | **A test,** which a package may raise with a reason. |
| What counts as success | The targets of [Room to grow](package-proposals.md#room-to-grow) | **Take them as a first guess** and set them anew at the first stop. |

## Risks and later work

- **A step that gives the person nothing new, and holds up the next three.** The stops are there to end it early, and each package is worth having alone. Faults in what is released are mended meanwhile as always.
- **A change that is hidden in a move.** `moved.py`, separate commits and the recorded requests are against that.
- **Parts that reach into each other as the methods did.** Then there are more files and the same knot. Rule 4, and "Called back" in the table above taken again after each package.
- **Plans that name what moved.** See [WP-553](#wp-553-what-came-of-it).
- **History is harder to follow** over a move. `git log --follow` and `git blame -C` help where a commit only moves.
- **A path that only a text names.** A test that refuses the import of `'src.records'` passes for ever once that is no module. `move_modules.py` changes such names, and each list of them is checked against the files that are there.
- **Left out:** folders for the 458 test files, CI by area and two builders at once (I15), `widgets/chat_view.py` and `chat_run.py`, which are of the same kind and can follow if this goes well, and the settings. `tools/git.py` is taken apart by [WP-480](step-26.md#wp-480-one-guarded-way-to-git).
- **Not yet done for this page:** no second session has reviewed it, the survey of the tools (WP-547) is not made, and the order of steps in a run (WP-549) is not written down. The sizes are estimates.
