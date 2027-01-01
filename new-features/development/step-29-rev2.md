# Step 29. An architecture to grow in

Written on 2027-01-01 as a fresh plan, in place of the [first draft](step-29.md). It takes in the [critical review](step-29-critical-review.md) of that draft and what the user said after it. **Planning is open. Nothing is built.** It is built right after [step 25](step-25.md) and before [step 26](step-26.md).

It proposes WP-560 to WP-576. WP-544 to WP-557 are the first draft's numbers and fall away if this page is taken. The next number is WP-577.

After this step the path of a file says which process it runs in. A separate feature stands in one folder. An agent that builds can find its way by reading little. And the course of an agent's run has named places where a person's own hooks can join later. **A person who uses Tureen sees no difference.**

| Part | What it holds |
| --- | --- |
| [What the user asked for](#what-the-user-asked-for) | The goals, and what is decided |
| [What is in the way today](#what-is-in-the-way-today) | The measurements this plan rests on |
| [The architecture](#the-architecture) | The processes, the tree, who may import whom, modules, and the points of a run |
| [A tree an agent can work in](#a-tree-an-agent-can-work-in) | Notes, sizes, and lists that say what is missing |
| [How it is built](#how-it-is-built) | The rules for every package |
| [The packages](#the-packages) | WP-560 to WP-576, in build order |
| [What must hold](#what-must-hold) | Acceptance across packages |
| [Stop and look](#stop-and-look) | Three points to decide whether to go on |
| [Choices still open](#choices-still-open) | What the user decides, with recommendations |
| [Risks and later work](#risks-and-later-work) | What could go wrong, and what is left out |
| [Where each file goes](#where-each-file-goes) | The first sort of the loose files |

## What the user asked for

| Standing | In the user's words |
| --- | --- |
| Decided | It is built right after step 25, before any other step: "Get ourselves organized before we take on any more steps." |
| Decided | The loose files are sorted in this step: "No reason to do half measures." |
| Said | "Most important now is arrive at a proper updated architecture and organization." |
| The goals | "Organize the codebase along best development practices, organize files to optimize for agentic development, organize by process, organize for future modularity, and agent hooks." |
| The bound | "We're not figuring out other people's extensions at this time, just we want to organize the codebase in preparation for it at some point." |
| Allowed | To start over where that is better. |
| Open | The names, the packages, their sizes, and [the choices](#choices-still-open). |

**What each goal comes to here:**

| Goal | What is built | How it is known |
| --- | --- | --- |
| By process | Three sides, `common`, `daemon` and `clients`, in the path of every file | No import crosses between the daemon and the clients, and a test holds it |
| Good practice | One direction of imports, one place where each process is put together, parts that are given what they need, test helpers apart from tests | The rules of `test_architecture`, with a list of exceptions that only shrinks |
| For agents that build | Notes in each folder, a bound on size, a tool that finds, failing lists that say what to write | What a builder holds at its first edit, by `session_report.py` |
| For modules | A folder for a feature that stands apart, declared by itself | The folder is taken away, and Tureen still builds and starts |
| For hooks | Named points in a run, used by Tureen's own features first | A made-up listener refuses a tool call, and nothing in the loop changes for it |

## What is in the way today

Measured on `fb0393b`, while step 25 was being built. **The figures are taken again when it ends** ([WP-561](#wp-561-what-moves-and-proves)). The plan rests on what they show, not on the exact numbers.

**The line between the processes is not in the source.**

- The daemon's code and the clients' stand side by side in `src/`, and 134 files there have no folder.
- The window and the command line import 57 of the daemon's 247 modules, in about 200 places. Most want something small. The window loads `engine/own.py`, 2,051 lines, for one function.
- Seven imports go the other way, from the daemon to the window or the command line.
- On paper, moving whole files brings the 200 to about 110. Splitting some 19 files that are half one thing and half another brings them to 12. That assumes each split comes out clean.

**Features meet in the same few places.**

- Most large commits change one of four classes: `AgentKind`, `Executor`, `Engine` and `AgentTab`. They meet in the one method that puts everything together. `AgentTab.__init__` has 583 lines and `AgentKind._run` has 252.
- So moving code out makes files smaller and changes little about how often features meet. How a feature joins has to change too.

**A feature that stands apart is still spread everywhere.**

- SkillsMP has three files of its own and is named in 13 others, from the credentials to the command line.
- The tool `notify` has 86 lines and is joined on in about ten other files.
- [WP-518](step-28.md#wp-518-choosing-the-tools) plans the same for the GNOME tools: through the presets, the run's tools, the executor, the cards, the command line and saved agents.

**An agent reads too much before it writes.**

- In step 25 builders read 140,000 to 520,000 tokens before their first line, and four of eleven had their context summarised before it.
- 73 of the 476 source files are over 40,000 characters, about 13,000 tokens. Sixteen are over 100,000.
- The repository has no `AGENTS.md` and no `CLAUDE.md`. What a folder is for stands in `source-map.md`, 344 KB, which nobody may read whole.
- An engine call is written down in eleven places. A list that is missed fails in CI, far from the change.

**The tests mix helpers and tests.** 433 test files import from other test files 1,672 times. To read one is often to read `test_ui.py` or `test_chat_run.py` as well.

**What is already right and stays:** the daemon is a process of its own with a written protocol; the client's methods are written out and typed; access is listed a second time by hand in the tests; tools come from named sources in one registry; kinds of run are registered; settings are described as data; a run's log is the truth about it.

## The architecture

### The processes

| Process | Started as | What it loads |
| --- | --- | --- |
| The window | `tureen` | `clients` and `common` |
| A command | `tureen sessions list` | `clients/cli`, `clients/link` and `common` |
| The bridge for MCP clients | `tureen mcp` | The same, and less of it |
| The desktop's search | By the session bus | `clients/search` and very little else. It reads the database itself, read-only, and starts no daemon. This is the one exception, and its own test holds it |
| The daemon | `tureen daemon` | `daemon` and `common` |
| The diagram helper | By the daemon | One file that imports nothing of Tureen's |

### The tree

```text
src/
  common/     what both sides must know
  daemon/     what keeps data, reaches a host or runs something
  clients/    the window, the command line, the desktop's search
  modules/    features that stand apart, each in one folder
  __init__.py  meson.build  tureen.in
```

| Side | Folders in it |
| --- | --- |
| `common/` | `protocol` what goes over the socket and how a log is read · `requests` what each kind of run is asked for, with recipes and saved agents as documents · `models` what is known of a host or a model without asking it · `tools` what is known of a tool without running it · `settings` · `text` · `words` what is said to a person · `images` · `base` |
| `daemon/` | What starts it, in the folder itself · `store` · `providers` · `chatgpt` · `library` · `skills` · `diagrams` · `tools` · `mcp` · `runs` · `agent` · `engine` |
| `clients/` | `link` the connection to the daemon · `state` what the window knows, without a widget · `words` · `window` the windows and what starts them · `widgets`, by area · `cli` · `search` |

**Why the sides are in the path,** and not in a table of a test: an agent sees at once where it is, a folder's notes reach whoever works there, and lint, types, tests and later CI can go by a path.

**Widgets by area.** 110 files stand in one folder once the six with GTK outside it have joined them. They are sorted into `agent`, `chat`, `runs`, `projects`, `plans`, `library`, `servers`, `skills`, `sessions`, `changes` and `parts`, the last for what several areas use.

### Who may import whom

| From | May import |
| --- | --- |
| `common` | `common` alone. No SQL, no GTK, no host, no process |
| `daemon` | `common`, and in `daemon` what is lower in its order |
| `clients` | `common` and `clients`. The command line and the window do not import each other |
| `modules/x` | `common`. Its daemon part also what `daemon` offers to modules, its clients part what `clients` offers. Never another module |
| What starts a process | The list of modules for its side. Nothing else imports a module |

- **Between the sides there are no exceptions** once [WP-565](#wp-565-files-that-are-half-and-half) is built.
- **Inside the daemon** the order is `store`, `providers`, `chatgpt`, `library`, `skills`, `diagrams`, `tools`, `mcp`, `runs`, `agent`, `engine`, lowest first. Some 50 to 70 imports go against any order tried. They are listed in pairs, file and file, each with its reason, and the list may only shrink.
- **An import inside a function counts** like any other. There are 368 of Tureen's own today, and they hide a knot of 144 modules. A new one gives its reason: a start that stays light, or a library that may be missing.
- **Where a new file goes:** it needs a store, a host or a process, so `daemon`. It needs a widget or a terminal, so `clients`. Both sides need it, so `common`, and if it cannot go there whole, it is two files.

### How each process is put together

Each process has one place that makes its parts and joins them: `daemon/runtime.py`, the window's start and the command's start. Everything else is given what it needs. A part that is handed a whole object only to reach three things in it is given the three things.

### Modules

A module is a feature that can be taken away. **In this step all modules are Tureen's own,** built and shipped with it.

```text
src/modules/
  in_common.py  on_daemon.py  on_clients.py    the lists, one line for each module
  notify/
    AGENTS.md
    common.py     what it declares: its tools, settings and words
    daemon.py     what does the work
    clients.py    its card, page or command
    tests/
```

- **A module declares, and Tureen collects.** It says what it adds: tools, settings, engine calls, words, a card, a page in Preferences, a command, a skill. Nothing in `daemon` or `clients` knows a module by name.
- **Only what two modules need is made general.** The two are `notify` and SkillsMP ([WP-569](#wp-569-two-features-as-modules)). Between them they need most of that list. The GNOME tools are the third, in step 28.
- **What is not declared is refused or asked about.** A tool that does not say whether outside clients may have it is not given to them.
- **The daemon stays the judge.** A module says what a call would do. The policy, the folders, the approval and the log are as for any other tool.
- **The lists are plain imports,** so that the tests which read imports see them.

**Other people's extensions are not designed here.** [The architecture page](../architecture.md#settings) says that nothing in these plans loads third-party code into the app, and that MCP is the way in. This step neither changes that nor rests on it.

### The points of a run

Places in the course of an agent's run that have a name, each in exactly one spot. **A first list,** settled on paper in [WP-571](#wp-571-the-course-of-a-run-and-its-points):

| Point | What may come back | What stands there today |
| --- | --- | --- |
| A run begins | Words to add | Skills named for the run, the project's file |
| Before a request | Words to add | A plan's note, news of a plan |
| Before a tool call | Refuse, or ask | `Executor._before_checks`, before the lock |
| After a tool call | Words to add | The look at what is not committed |
| Before and after a compact | Nothing | Trimming, the summary |
| A run waits for a person | Nothing | The notice |
| A sub-agent begins, and ends | Nothing | `agent/subagents.py` |
| A run would end | "Not yet", with words | A recipe's check |
| A run has ended | Nothing | The notice |

What makes them fit for a person's hooks later:

- **What a point is given is plain data,** as JSON could hold it. A later hook is a program outside Tureen.
- **Watching needs no new place.** The log and `events/subscribe` tell it already. A point is for what may answer.
- **An answer can only tighten.** It may refuse a call or have it asked about. It never allows what the policy would not.
- **Nothing waits under the lock** that the agents of a run share. One slow answer would hold up all of them.
- **An answer is in the log,** so that a restart does not ask again.
- **A new request and a second try of the same one** are told apart. Something may be added to the first alone.

**No hook can be set by anyone after this step.** There is no setting, no file and no page. A recipe's own loop, which joins the agent's today by replacing its methods, is the second user that shows the points are right.

## A tree an agent can work in

| What | How |
| --- | --- |
| **Notes where the work is** | An `AGENTS.md` at the root, in each side and in each folder, at most 3,000 characters: what belongs here and what does not, where to begin reading, how the usual thing is added, which tests to run. `CLAUDE.md` beside it holds one line that takes it in. They say how things are, never how they came to be |
| **One tool that finds** | `tools/where.py WORD` says the file, the class or function with its lines and first sentence, who uses it, and the tests that do. `where.py FILE` gives a file's outline |
| **A bound on size** | A new file is at most 40,000 characters and a new function at most 100 lines. Those over it today are listed with their size and may shrink. One may grow with a reason beside it |
| **Lists that say what is missing** | Each list kept by hand is made from the source, or its test names the file and the line to write. The [table of such lists](agent-brief.md#lists-kept-by-hand) is the measure: each row goes or gets shorter |
| **One obvious way** | A call, a tool, a setting, a module and a point each have one worked example that the notes name |
| **Names that can be searched** | A new file's name is used once in the tree. Old files keep their names, so that every plan and note still finds them |
| **Comments that say what holds** | The source names a package 2,079 times. New comments do not, since git knows it. Old ones are left unless the code is rewritten anyway |

The notes are public, in Tureen's repository. They name nobody and do not point into `docs/`, which is a repository of its own.

**What it should come to,** as first guesses, set anew at the first stop:

| | Today | Worth having |
| --- | --- | --- |
| Held by a builder at its first edit | about 235,000 tokens | under 150,000 |
| Places to write for a new engine call | 11 | 5 |
| Files outside a module that a new tool in it changes | about ten | the lists and the catalogues |
| Red CI runs in a step from a list nobody thought of | at least 3 | none |

## How it is built

**Rules for every package**

1. **Nothing that is stored, sent or shown changes.** No migration, no new string, no change of a request to a model, of an answer or of an event. A fault found on the way is written down and mended in a commit of its own.
2. **Moving and changing are never in one commit.** A commit that moves says so in its first line.
3. **What is replaced goes.** No forwarding names, no switch between old and new. Widgets of the agent's tab that tests press stay reachable by their names.
4. **A trial that fails is taken back.** Two ways of doing one thing do not stay by accident.
5. **Nothing is made general before two features need it.**
6. **Each package leaves its folders' notes right.**
7. **The old tests are the proof.** They change only where a path moved. Any other change is named in the report, with the reason. For that reason the tests themselves are sorted last.
8. **One package at a time,** with no other step in the tree.

**Who reviews.** These go to `tureen-reviewer-sensitive`, since they touch who may call what, or what is asked before something runs: WP-566 to WP-569, WP-571, WP-572, and WP-573 where it touches answers.

## The packages

| Package | What | Size |
| --- | --- | --- |
| | **A safe start** | |
| [WP-560](#wp-560-runs-recorded-first) | A set of runs recorded as they are, to compare every later package with | M |
| [WP-561](#wp-561-what-moves-and-proves) | The scripts that move, prove and find, the figures taken again, and the import rule on today's files | M |
| | **Three sides** | |
| [WP-562](#wp-562-what-both-know) | `common/`, the files that can go whole | M |
| [WP-563](#wp-563-the-daemon) | `daemon/`, moved | M |
| [WP-564](#wp-564-the-clients) | `clients/`, moved, with the widgets by area | M |
| [WP-565](#wp-565-files-that-are-half-and-half) | The mixed files split, and the last crossing gone | L, in two halves |
| | **[Stop and look, the first](#stop-and-look)** | |
| | **Declared once, by what it belongs to** | |
| [WP-566](#wp-566-calls-the-trial) | One or two families of engine calls declared beside their work | M |
| [WP-567](#wp-567-calls-the-rest) | The other families | L, in two halves |
| [WP-568](#wp-568-tools-that-declare-themselves) | What others must know of a tool comes from the tool | L, in two halves |
| [WP-569](#wp-569-two-features-as-modules) | `modules/`, with `notify` and then SkillsMP | L, in two halves |
| | **[Stop and look, the second](#stop-and-look)** | |
| | **The course of a run** | |
| [WP-570](#wp-570-the-loops-parts) | Plans, compact, models and skills out of `AgentKind` | L, in two halves |
| [WP-571](#wp-571-the-course-of-a-run-and-its-points) | The points, and features joined on at them | L |
| | **[Stop and look, the third](#stop-and-look)** | |
| [WP-572](#wp-572-the-executors-parts) | Asking, running and going on, each a file | L, in two halves |
| [WP-573](#wp-573-the-engines-parts) | A run's class and compact out of `engine.py` | M |
| [WP-574](#wp-574-the-agents-tab) | The tab put together from parts | L, in two halves |
| | **The close** | |
| [WP-575](#wp-575-the-tests) | Helpers out of the tests, and the tests in folders | L, in two halves |
| [WP-576](#wp-576-what-came-of-it) | The figures again, and the pages of the next steps put right | M |

**Why this order.** The sides come first, since where a call or a tool is declared depends on them, and each path then changes once. Declaring comes before modules, which are made of declarations. The loop comes before the other classes because features meet there most.

**If it has to be shorter:** WP-560 to WP-565 are worth having alone. WP-566 to WP-569 can follow or wait, and so can WP-570 and WP-571. WP-572, WP-573, WP-574 and WP-575 need none of each other and can each be left out. WP-576 is built wherever the step ends.

### WP-560. Runs recorded first

- **A fixed set of runs,** played with a scripted host on the last green commit of step 25: a new chat; an agent with a plan; one with a project's plan and its news; a compact; a request refused as too long and tried again; a sub-agent; a recipe with a check that waits; a round of several calls of which one asks; a stop and a restart; a preview, which must write nothing.
- **What is kept of each:** every request as it leaves for the host, with its tools and settings, the events in order, and what was asked of the person. Times and ids are fixed.
- **A data folder from before,** with made-up content: a question left open, a saved agent, a recipe and a draft. Each later package opens a copy of it and goes on.
- **The recording is made twice on the same commit first,** and must be the same both times.

**Done when** both recordings agree, and one changed word in a tool's description is found and shown.

### WP-561. What moves and proves

- **`tools/move_modules.py`** takes a list of old and new places. It changes the imports, the names as text in the tests (`'src.records'`), Meson's lists, `po/POTFILES.in`, the reference lines of the catalogues, `pyproject.toml` and CI. What it finds and does not dare to change, it prints.
- **`tools/moved.py`** compares two revisions function by function and lists what is not the same. It proves that the text is the same, no more. It also names what could differ all the same: another import behind the same name, a changed constant, a default.
- **`tools/sides.py`** says for each file which side uses it, and takes the figures of this page again. Step 25's new files are sorted with it.
- **`tools/where.py`**, and the root `AGENTS.md`.
- **The import rule in `test_architecture`,** on today's files by a table of where each will go, with every exception as a pair of files.
- **Meson's list** is cut into one for each folder, so that a new file's line is beside it. The build's stamp still covers every file.

**Done when** the move script changes nothing when it is run on its own result, the rule fails for a made-up import from `clients` to `daemon` and names both files, and `moved.py` finds a word changed in a moved function and a constant changed behind an unchanged one.

### WP-562. What both know

Moves only, and first, so that each path changes once. About 30 modules of the daemon that the clients use, and that need nothing of the daemon themselves, with the loose files both sides use.

- **Not everything that could move should.** A file that decides what a command may do stays in the daemon, and what the clients want of it is taken out in WP-565. A mapper reads each before it goes.
- **The settings file's schema** and the events' schema are read from beside the module. Both are tried from an empty install, since a start alone does not read them.

**Done when** `common` imports nothing of the other sides but the listed pairs, and each of them belongs to a split of WP-565.

### WP-563. The daemon

Moves only. What is left of `agent`, `chatgpt`, `diagrams`, `engine`, `library`, `mcp`, `providers`, `runs`, `skills`, `store` and `tools` goes under `daemon/`, with what starts the daemon.

- **`app_context.py` stays beside `runtime.py`.** The first draft had it with the windows, which may not load it.
- **The engine in process, for tests,** makes `runtime` and `app_context` import the window's side. That part goes to the tests' helpers.
- **The reaper stays the one place that ends a process,** and its tests follow it by name.
- **Lists of what is forbidden get shorter.** `test_window_imports` names 23 modules the window may not load. Once WP-565 is built, forbidding `src.daemon` says all of it. Each old list is checked against the files that are there, since a name that is no longer a module passes for ever.

**Done when** the daemon starts from an install into an empty folder, a data folder of before opens, and the recordings are the same.

### WP-564. The clients

Moves only. The window, the widgets by area, the command line, the connection to the daemon and the desktop's search, with the `.ui` files, the styles and the icons.

- **`clients/state` has no widget,** and a test holds that. The six files with GTK that are neither a window nor in `widgets` today go to `widgets`.
- **The set of files each test looks at is compared** before and after. `view_modules()` picks four files by standing in `src/` itself, and would drop them without a word.

**Done when** the window, a command, the bridge and the search each start from an empty install and load no more than before, by their lists, and the window's layout pictures are the same.

### WP-565. Files that are half and half

Functions move from one file to another. Their text does not change.

| Half | Files | What goes to `common` |
| --- | --- | --- |
| First | `providers`, `agent/recipe.py`, `history.py`, `skills/words.py`, `knowledge.py`, `engine/own.py`, `engine/artifacts.py`, `run_instructions.py` | What is known of a model, a recipe as a document, the words, the library's settings, reading a capability, reading an artifact whole |
| Second | `chat_run.py`, `decision_run.py`, `image_run.py`, `comparison.py`, `model_conversation.py`, `generate_run.py`, `agent/loop.py` | For each kind of run: making its request, and reading it back from the log |

- **And the seven the other way:** the text of an export goes apart from its dialog. `size_text`, `line`, `plain` and `unavailable` go to `common`.
- **What is left,** about a dozen single names, is taken one by one.

**Done when** the list of exceptions between the sides is empty and is taken out of the test, and the window loads none of `src.daemon`.

### WP-566. Calls, the trial

One family, `projectPlans/*`, as [WP-473](step-25.md#wp-473-the-command) leaves it. Its calls are all the window's today and need nothing special. If that is still so, `projects/*` is tried as well, since three of its calls answer by who asks.

- **Declared beside the work,** in the family's own file of `daemon/engine/`: the name, who may call it and why, what goes in and out, whether it may carry a key, and who carries it out where the answer depends on the caller.
- **The client loads none of it.** Its methods stay written by hand, and so do the few waits that are longer than usual. A test compares the two, by the name each really sends.
- **One list by hand of who may make which call,** for every call, read by both suites that have their own today. It is never made from the source: it would agree with any mistake there.

**Done when** a made-up call needs five places, its declaration with the work, the client's method, valid params, its line in the access list and its test; a wrong access fails and is named; and a special answer that is broken while the access stays right fails too.

### WP-567. Calls, the rest

**Only if the first trial is plainly better.** First the families that only read a store or are the window's alone, then those with a caller, a connection or a wait of their own.

**Done when** `own.py` holds no call, and every call is the same as before by name, access, schema, wait, secrecy and answer, compared by a script over both revisions.

### WP-568. Tools that declare themselves

- **First a survey** of every place that names a tool outside its own file, with what it wants to know. It goes on this page.
- **Then each source of tools declares it:** the group, who is offered it, whether outside clients may have it, what it is called in a timeline, how its card looks. The presets, the command line, the policy's lists and the cards read that.
- **What depends on the moment stays where it is decided:** the caller, the project, an approval, a role. "Switched off", "held back but callable" and "never for outside clients" stay three different things.
- **A list by hand in the tests** says what outside clients are never given.

**Done when** a made-up tool changes its own file, its words and the tests of what is offered, and a tool that is forbidden outside is refused when it is called directly, through a saved agent and by a sub-agent.

### WP-569. Two features as modules

First `notify`: one tool, one setting, one line in the timeline. Then SkillsMP: calls, a key, a page and a command.

- **`daemon/for_modules.py` and `clients/for_modules.py`** name what a module may use. Each grows by a line with a reason.
- **A test takes each module away:** in a copy of the source the folder and its lines in the lists go. Every process still starts, the tools are listed without it, and the core's own tests pass.

**Done when** that test passes for both, a request with `notify` on is the same as before, and the notes say how a module is added.

### WP-570. The loop's parts

Moves only. First a project's plan and the session's own, then compact, models and roles, skills and memory.

- **For each part it is written down** what it does, what it needs and who owns what it changes. A part is given those things, and not the loop.
- **A part that cannot be cut so stays,** and the page says why.

**Done when** the recordings are the same, and the parts can be read without `loop.py`.

### WP-571. The course of a run, and its points

- **First on paper:** the order of things in a run today, each with what it needs, what it leaves and why it stands there. The [list of points](#the-points-of-a-run) is settled on that, and goes on this page before anything is built.
- **Waiting, pausing, changing the model, trying again and going round stay plain code** in `_run`. Only what adds to a request or answers at a point becomes a list, written out in one place in its order. Nothing adds itself from elsewhere but a module, by its declaration.
- **The recipe's loop joins at the points** where it replaces methods today, as far as that is plainer.
- **Tried on paper with** [WP-510](step-27.md#wp-510-date-time-and-working-environment-in-chats-and-agents), which must add the date to a new request and not to a second try.

**Done when** the recordings are the same byte for byte, a made-up feature that adds words before a request changes nothing in `_run`, and a made-up listener refuses a call without holding up another agent of the run.

**Stop and say so** if the list hides how the steps lean on each other. Then the points that are plain are kept, and the rest stays as WP-570 left it.

### WP-572. The executor's parts

First asking and its answers, with permits and limits. Then running and going on, where `_settle` is taken apart by what it settles.

- **The order of the checks is the thing to protect:** refusals first, then the checks under the lock, and a place held until its result is written.

**Done when** the recordings are the same with a round of several calls, two agents that want the last permitted call, an approval answered after a restart and one answered by somebody who may not, and each permitted call ran exactly once.

### WP-573. The engine's parts

- **`_Run` and compact with the counting of tokens** move to files of their own.
- **Starting a run and answering one stay.** They share the engine's locks, and apart they would be harder to check.
- **The 33 classes of calls stay as they are.** Most need only the engine's core and its notices.

**Done when** `moved.py` finds nothing changed but what the report names.

### WP-574. The agent's tab

- **Recipes first, as a trial,** and a look at it before the rest: the saved agent, the draft, plans, tools and folders, sending.
- **A part makes its own rows and is given what it may call,** as `WhatIsSent` is today. It does not get the tab, as `WorksOn` does.
- **For each part:** who says that something changed, who builds the request, and what is let go when the tab closes.
- **The order of the keyboard's focus does not change,** and is walked by key and not only looked at.

**Done when** a made-up part with one row changes its own file and two lines of the tab, and these go as before: a draft restored while defaults arrive, a preview that comes after the choice changed, one send, and a close with a write under way.

### WP-575. The tests

- **First, helpers go out of the tests:** the classes that other files take from `test_ui`, `test_chat_run`, `test_engine` and the like stand in `tests/kit/`. No test file imports another.
- **Then folders by what a test loads:** `common`, `daemon`, `clients`, `modules`, and `whole` for those that run a window over a real engine. The list of tests that need no display is made from that.
- **What to expect of it:** by what they import today, 189 files touch no client code, 22 no daemon code, and 204 touch both. So a change in `clients` could spare many tests, and one in `daemon` few.

**Done when** the same tests run as before, by name and number, and each file can be run alone.

### WP-576. What came of it

- **The figures again,** beside those at the head of this page. Whether builders read less is known only after the first three packages of step 26, and is written here then.
- **The pages of steps 26, 27 and 28 are put right before step 26 begins.** Step 28 gets the larger change: its tools become a module, and WP-518 says so.
- **The agent brief, the lead's prompt and the definitions of the builder, the mapper and the reviewers** point to the folders' notes. What still holds in `source-map.md` is in those notes, and the page is closed as history.
- **A recommendation** on CI by area and on two builders at once.

## What must hold

| Scenario | Evidence | Packages |
| --- | --- | --- |
| A file in `clients` imports one in `daemon` | A test fails and names both | 561 to 565 |
| A session of step 25 is opened and gone on with | The same request is sent, with the same cache key | 560 and after |
| A question left open before the update is answered after it | The run goes on, and the permitted call runs once | 560, 572 |
| A command that an agent started makes a call that is the window's alone | It is refused, by a list a person wrote | 566, 567 |
| A call answers less to one caller than to another | It still does, and a test fails if it stops | 566, 567 |
| A tool is never for outside clients | It is refused by each way of asking for it | 568, 569 |
| A saved agent and a recipe name their tools | They have the same ones as before | 568, 569 |
| A module's folder is taken away | Every process starts, and the core's tests pass | 569 |
| Something at a point takes ten seconds to answer | The other agents of the run go on | 571 |
| `tureen` lists sessions | It loads no more modules than before | 562 to 569 |
| Tureen is installed into an empty folder | The window, a command, the bridge, the daemon and the search start | 562 to 565 |
| The catalogues after the moves | Only their reference lines are different | 562 to 565 |
| A package of step 26 is begun from its page | Every file it names is there | 576 |

## Stop and look

Nothing new can be tried in the application, so each stop is a day of ordinary use and a look at the source.

1. **After WP-565.** Does the tree explain itself? A fresh agent that knows only the notes is asked where five planned things would go, and how much it read to answer. The guesses for what the step should come to are set anew here.
2. **After WP-569.** The GNOME tools on paper: which files outside `modules/gnome/` would step 28 change? More than the lists, the catalogues and the project's setting means the module form is not ready. WP-480's calls on a repository are tried on paper in the same way.
3. **After WP-571.** Three hooks on paper: one that runs the tests before a run may end, one that refuses a command, one that adds words to a request. Is each one listener at one point? If so, hooks are ready to be planned. Then each of WP-572 to WP-575 is decided by itself.

## Choices still open

| Decision | Options | Recommendation |
| --- | --- | --- |
| The sides | In the path, or a table in a test over folders side by side | **In the path.** Every path changes once. Most of the source's paths change anyway, and a script does it |
| Their names | `common`, `daemon`, `clients`, `modules`, or others | **These** |
| A file's own name | Kept, or made shorter in its new folder | **Kept.** Plans, notes and searches go on finding it |
| `AGENTS.md` and `CLAUDE.md` in the public repository | In it, or in `docs/` | **In it.** They only help where the work is |
| The second module | SkillsMP, or diagrams | **SkillsMP.** Diagrams are tied to plans, and `draw_diagram` is named in 27 source files |
| The tests | Sorted in this step, or left | **In it, last.** It can be left out with no harm to the rest |
| A bound on size | A test, or a figure to look at | **A test,** which a package may raise with a reason |

## Risks and later work

- **A long step that gives a person nothing new,** and holds up three. Each stop can end it, and each group of packages is worth having alone.
- **A change hidden in a move.** Separate commits, `moved.py`, the recordings, and the old tests left as they are.
- **A test that passes because it no longer looks.** Each list of names and each set of files is compared before and after a move.
- **Folders that are tidy over the same knot.** What a part needs is written down with it, and the list of exceptions is counted after each package.
- **Modules made for needs nobody has.** Two real features decide the form, and a third is tried on paper.
- **Notes that grow old.** They are short, each package puts its own right, and a test checks that what they name is there.
- **History is harder to follow over a move.** Commits that only move are listed in `.git-blame-ignore-revs`.
- **Later, each a plan of its own:** hooks a person can set; other people's extensions; CI by area and two builders at once (I15); `chat_view.py`, `subagents.py`, `timeline.py` and the other large files; stored data that belongs to a module. A module has no table of its own yet, and step 28's setting of a project is the first to ask for one.
- **Not checked for this page:** the splits of WP-565 were counted and not tried, the survey of the tools is not made, the order of things in a run is not written down, and the sizes are estimates.

## Where each file goes

The loose files of `fb0393b`, sorted by who uses them and by what they are. **A first sort:** WP-561 takes it again after step 25, and a mapper reads each file before it moves. A file in two rows is split.

| To | Files |
| --- | --- |
| `common/protocol` | `artifact_ids`; from `engine/`: `errors`, `events`, `feed`, `lock`, `names`, `reader`, `records`, `schema`, `wire` |
| `common/requests` | `asked_together`, `decision`, `image_generation`, `mcp_import`, `project_giving`, `project_models`, `project_words`, `records`, `sent_files`, `skill_choice`, `structured`; the request half of each kind of run; from `agent/`: `allowance`, `laying`, `presets`, `request`, `saved`, `saving` and half of `recipe` |
| `common/models` | `context`, `fallbacks`, `host_account`, `model_summary`, `quick_model`, `tool_calling`; half of `providers`; `agent/context` |
| `common/tools` | From `tools/`: `handles`, `host_search`, `questions`, `target`, `types` |
| `common/settings` | `allowed_entries`, `settings_descriptors`, `settings_policy`, `settings_registry`; half of `knowledge` |
| `common/text` | `attached_text`, `called`, `citations`, `hidden_text`, `line_diff`, `markdown_syntax`, `plan_compare`; `cli/output` |
| `common/words` | `notifications`, `rule_words`, `run_instructions`, `run_words`, `task_words`, `too_long`; `skills/words`; half of `history` |
| `common/images` | `image_bounds`, `image_convert`, `image_files`; from `diagrams/`: `files`, `raster`, `settings` |
| `common/base` | `flatpak`, `keys`, `lanes`, `sites` |
| `daemon` itself | `app_context`, `credentials`, `daemon`, `runtime`, `services` |
| `daemon/store` | `agent_folders`, `agent_store`, `artifact_store`, `collections_store`, `connections`, `database`, `diagram_store`, `file_changes`, `history`, `host_store`, `knowledge_store`, `legacy_tables`, `library_repository`, `mcp_servers`, `notes_store`, `origin_store`, `plan_work_store`, `project_diagram_store`, `project_plan_store`, `project_store`, `project_task_store`, `recipe_store`, `rule_store`, `run_costs`, `run_derived`, `run_instructions`, `run_store`, `session_states`, `settings_changes`, `settings_file`, `settings_store`, `skill_store`, `storage`, `store_common`, `vectors`, `web_store`, `writer` |
| `daemon/library` | `knowledge`, `knowledge_service`, `pdf_text`, `web_import` |
| `daemon/chatgpt` | The six `chatgpt_*` |
| `daemon/runs` | `chat_run`, `comparison`, `decision_run`, `generate_run`, `image_run`, `model_conversation`, `tool_run` |
| `daemon/agent` | `plan_sections`, and what is there |
| `clients/link` | `attach_failure`; from `engine/`: `attach`, `client`, `connection` |
| `clients/state` | `directory`, `drafts`, `export`, `named_diagrams`, `open_files`, `plan_comments`, `plan_pictures`, `sending`, `session_links`, `window_context`, `window_state` |
| `clients/words` | `change_words`, `import_words` |
| `clients/window` | `activity_window`, `global_shortcut`, `host_manager`, `main`, `preferences`, `quick_ask`, `startup`, `window`, `window_link`, `window_notices` |
| `clients/widgets` | `bubbles`, `diagram_block`, `markdown_view`, `math_render`, `model_manager`, `tab`, and what is there |
| `clients/search` | `search_provider`, `search_reader` |
