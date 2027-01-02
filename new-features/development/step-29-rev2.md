# Step 29. An architecture to grow in

Written on 2027-01-01 following the [first draft](step-29.md), its [critical review](step-29-critical-review.md) and the discussion that followed. A review of this page on the same day is taken in. **Planning is open. Nothing is built.** Step 29 comes right after [step 25](step-25.md) and before [step 26](step-26.md).

It proposes WP-560 to WP-577. WP-577 is built right after WP-565. WP-544 to WP-557 are the first draft's numbers and fall away if this page is taken. The next number is WP-578.

**A person who uses Tureen sees no difference.** The first job is to sort the loose files, make the path say which process uses a file and give a builder a short way to the right place. WP-560 to WP-565 and WP-577 do that. Try one real split in WP-561 before moving the tree.

The rest prepares for modules and for hooks. This page settles [what a module is and how it adds an engine call](#modules), and [where a hook's answer would go](#the-points-of-a-run). The trials show how best to get there and how far to go. Keep what works. [WP-576](#wp-576-what-came-of-it) closes the step wherever it ends.

| Part | What it holds |
| --- | --- |
| [What the user asked for](#what-the-user-asked-for) | The goals, and what is decided |
| [What is in the way today](#what-is-in-the-way-today) | The measurements this plan rests on |
| [The architecture](#the-architecture) | The processes, the tree, who may import whom, modules, and the points of a run |
| [A tree an agent can work in](#a-tree-an-agent-can-work-in) | Notes, sizes, and lists that say what is missing |
| [How it is built](#how-it-is-built) | The rules for every package |
| [The packages](#the-packages) | WP-560 to WP-576, in build order |
| [What must hold](#what-must-hold) | Acceptance across packages |
| [Stop and look](#stop-and-look) | Three reviews of the whole, with decisions on each trial as it ends |
| [Choices still open](#choices-still-open) | What the user decides, with recommendations |
| [Risks and later work](#risks-and-later-work) | What could go wrong, and what is left out |
| [Where each file goes](#where-each-file-goes) | The first sort of the loose files |

## What the user asked for

| Standing | In the user's words |
| --- | --- |
| Decided | "Get ourselves organized before we take on any more steps." Build right after step 25 |
| Decided | "No reason to do half measures." Sort the loose files in this step |
| Said | "Most important now is arrive at a proper updated architecture and organization." |
| The goals | "Organize the codebase along best development practices, organize files to optimize for agentic development, organize by process, organize for future modularity, and agent hooks." |
| The bound | "We're not figuring out other people's extensions at this time, just we want to organize the codebase in preparation for it at some point." |
| Decided | "SkillsMP is a good second module." It follows `notify`. It proves calls, a key, a page and a command, which `notify` cannot |
| Decided | Three more modules follow after this step: Inference Manager, model conversations and agent notes. "Yes add these." They are [under later work](#the-next-three-modules) |
| Allowed | To start over where that is better. |
| Open | The names, the packages, their sizes, and [the choices](#choices-still-open). |

**How to tell whether the work helped**

| Goal | What is built | How it is known |
| --- | --- | --- |
| By process | The path shows the side in the core and the file's role shows it inside a feature | No import crosses between the daemon and the clients, including through a feature |
| Good practice | One place where each process is put together, parts given what they need, an order of imports in the daemon | Each part names who owns its state. The exceptions in `test_architecture` only shrink |
| For agents that build | Short notes, a tool that finds, tests that name a missed edit | Time and context to find the right place and test, then the number of hand edits |
| For modules | A folder for a feature that stands apart, declared by itself, engine calls included | The full build behaves as before. Without that folder, its entries and its tests the rest still builds, starts and passes |
| For hooks | A known place for each kind of answer a hook could give | A made-up answer refuses a tool call in a copy, and the notes say where each kind belongs |

## What is in the way today

Measured on `fb0393b`, while step 25 was being built. **The figures are taken again when it ends** ([WP-561](#wp-561-what-moves-and-proves)). The counts below and the examples of today's code refer to that earlier revision.

**The line between the processes is not in the source.**

- The daemon's code and the clients' stand side by side in `src/`. Of 134 Python files at its root, `__init__.py` stays and 133 need sorting.
- The window and the command line import 57 of the daemon's 247 modules, in about 200 places. The window loads all 2,051 lines of `engine/own.py`. In `directory.py` alone it uses the names of notices, job states, a size limit, times and both ways of turning capabilities into records and back.
- The earlier map counted seven imports back into client code. Splitting out only the shared parts of `cli/output.py` means tracking every use of `clean` and `MARK` too.
- A first count on paper gave about 110 crossings after whole files moved and 12 after about 19 splits. It missed work inside some files, including the daemon's use of `engine/attach.py`. Seventeen of the 57 modules had no destination at first. [WP-565](#wp-565-files-that-are-half-and-half) has one for each. WP-561 counts again by the names each side uses.

**Features meet in the same few places.**

- Four large classes often change as features are added. They are `AgentKind`, `Executor`, `Engine` and `AgentTab`. In particular, `AgentTab.__init__` has 583 lines and `AgentKind._run` has 252. The latter calls on 40 methods of its own class.
- So moving code out makes files smaller and changes little about how often features meet. How a feature joins has to change too.

**A feature that stands apart is still spread everywhere.**

- SkillsMP has three files of its own and is named in 13 others, from the credentials to the command line.
- The tool `notify` has 86 lines and is joined on in about ten other files. A window or the daemon sends the notice and the run's log keeps the count.
- [WP-518](step-28.md#wp-518-choosing-the-tools) would add GNOME tools through the presets, the run's tools, the executor, the cards, the command line and saved agents.

**An agent reads too much before it writes.**

- An early sample of eleven step 25 builders put the reading before a first edit at 140,000 to 520,000 tokens. Four had their context summarised before that edit. A rough count over the last 24 runs of builders gives a median near 285,000 held at the first edit, from 94,000 to 346,000. Recheck both when comparing steps.
- **Builders open source through the shell.** In those 24 runs there were about 2,170 such reads and 74 with the Read tool. Seventeen runs never used Read on a source file.
- 73 of the 476 source files are over 40,000 characters, about 13,000 tokens. Sixteen are over 100,000.
- The repository has no `AGENTS.md` and no `CLAUDE.md`. What a folder is for stands in `source-map.md`, 344 KB, which nobody may read whole.
- The first count found eleven places to write for an engine call. A list that is missed fails in CI, far from the change. WP-566 counts the same kind of call both ways.

**The tests mix helpers and tests.** 433 test files import from other test files 1,672 times. To read one is often to read `test_ui.py` or `test_chat_run.py` as well.

**What stays.** The daemon has its own process and a written protocol. Client methods are written out and typed. The tests list access independently by hand. Tools come from named sources in one registry. Kinds of run are registered. Settings are described as data. A run's log is the truth about it.

## The architecture

### The processes

| Process | Started as | What it loads |
| --- | --- | --- |
| The window | `tureen` | The window, widgets, state, words and link in `clients`, and `common` |
| A command | `tureen sessions list` | `clients/cli`, `clients/link`, `clients/words`, the few files of `clients/state` it shares with the window, and `common`. No GTK |
| The bridge for MCP clients | `tureen mcp` | The bridge and its connection, without the command parser or GTK |
| The desktop's search | By the session bus | `clients/search`, `session_links` and very little of `common`. It reads the database itself, read-only, and starts no daemon. This is the one exception, and its own test holds it |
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

**Why the sides are in the path.** A builder sees where a file runs, the folder's notes reach whoever works there and lint, types, tests and later CI can use the path. Inside a feature the same rules follow the file's role.

**Widgets by area.** 110 files stand in one folder once the six with GTK outside it have joined them. They are sorted into `agent`, `chat`, `runs`, `projects`, `plans`, `library`, `servers`, `skills`, `sessions`, `changes` and `parts`, the last for what several areas use.

### Who may import whom

| From | May import |
| --- | --- |
| `common` | `common` alone. No database connection or query, GTK, contact with a host or starting another process |
| `daemon` | `common`, its own area and lower areas of `daemon`. Startup wires the areas together |
| `clients` | `common`, and in `clients` what is lower in [its order](#who-may-import-whom). The command line and the window do not import each other |
| `modules/x` | Its own shared declarations and `common`. Each part may also use the interfaces offered to it by its own side. No other feature, and no window code on the command line |
| What starts a process | Its own code and the lists for that process. Only those lists import a feature from outside its folder in production |

- **Between the sides there are no exceptions** once [WP-577](#wp-577-what-each-run-is-asked-for) is built.
- **Inside the daemon** the order is `store`, `providers`, `chatgpt`, `library`, `skills`, `diagrams`, `tools`, `mcp`, `runs`, `agent`, `engine`, lowest first. Some 50 to 70 imports go against any order tried. They are listed in pairs, file and file, each with its reason, and the list may only shrink.
- **Inside the clients** the order is `link`, `words`, `state`, `widgets`, `window`, lowest first. `cli` stands beside `widgets` and `window` and may use the first three. `search` may use `session_links` alone. Today one import goes against this, from `export` to a widget, and WP-565 takes it out. What the window and the command line both use, such as `export` and `project_giving`, is in `state` and loads no GTK. The exact lists of what a command loads stay.
- **An import inside a function counts** like any other. There are 368 of Tureen's own today. Counting them, 144 modules can reach each other. A new one gives its reason, such as a start that stays light or a library that may be missing.
- **Where a new file goes.** The daemon owns stores, model calls and work done for a run. Clients own the terminal, the window and attaching to the daemon, including starting it. For something both sides need, take just the shared part to `common`. Keep the narrower rules on who opens a database, starts a program or reaps it.

### How each process is put together

The launcher chooses a process before loading any of its parts. The code for making and joining those parts stands in `daemon/runtime.py`, the window's start and the command's start. A part that uses three things in a larger object is given those three things.

### Modules

A module is a feature that can be taken away. **All modules here are Tureen's own, built and shipped with it.** The test takes one away in a copy of the source. There is no switch in the application.

```text
src/modules/
  in_common.py  on_daemon.py  on_link.py  on_cli.py  on_window.py
  notify/
    AGENTS.md
    common.py      its declarations, settings and words
    daemon.py      its tool
    window.py      what the window shows
```

- **Use only the files a feature needs.** SkillsMP would also have `link.py` for typed client calls and `cli.py` for its command. Each list above has plain imports for its part only. A command never loads a window, the parser never loads the connection, and the bridge and search load no feature list they do not use.
- **A module's tests stay in `tests/`** with the others, found and shared out among CI's jobs as today. Its notes name them, and the test that takes the module away leaves them out by that list.
- **The start of each process collects the declarations it needs** and gives them to the parts that use them. Neither `common` nor the parts themselves import the lists. Check for duplicate names and preserve the order of tools, switches and commands. Keep imports and settings that must stay light apart from handlers and schemas.
- **Tureen decides who may do what.** The daemon still checks caller, policy, folders and approval and keeps the log. A tool with no outside-client declaration cannot be offered to one. The test for a missing declaration names the tool.
- **Add a shared interface only where a second feature needs the same thing.** `notify` comes first, with a tool, a setting and a line in the timeline. SkillsMP follows, with calls, a key, a page and a command. The GNOME tools of step 28 are a paper test.

**How a module adds an engine call**

Today it cannot. `Engine` inherits each of its 33 classes of calls by name, and `SkillsMPCalls` is started and stopped by name as well. `EngineClient` has a method for every call. So taking SkillsMP away would mean changing both classes.

| Part | How it is |
| --- | --- |
| **In the daemon** | A family of calls is an object that `runtime` gives to the engine. It is handed what it needs: checked values in and out, notices, the writer, and the stores or keys it names. It may have a `stop`, which the engine calls as it ends |
| **Its declaration** | The same form as for every other family ([WP-566](#wp-566-calls-the-trial)), served by the same route and under the same access rules |
| **In the clients** | Typed functions in the module's `link.py`, written by hand, that take the client and make a call by its name. The client's own `_call` is made public for them. An engine in process answers the same way, so that tests in both modes reach it |
| **The families that stay** | The others stay classes of the engine. They are declared alike, and only who holds the method differs. One becomes an object when a module needs it |

`SkillsMPCalls` is the one to try. It has a lock and state of its own, and needs of the engine only the keys and the checking of values. If the trial fails, modules are for tools, settings and pages alone, and step 28 says what it does for its calls.

[The architecture page](../architecture.md#settings) keeps third-party extensions out of the app and names MCP as the way in. This step adds no runtime discovery, loading of other people's code or public interface for extensions.

### The points of a run

**Where a hook's answer would go.** Settled here, so that nothing built in this step stands in its way:

| A hook would | Its place | What is there today |
| --- | --- | --- |
| Refuse a tool call, or have it asked about | One more fact for `policy.check`, gathered before the lock | The pattern. `policy.check` is one function that takes a record of facts (`policy.Call`) and gives allow, ask or refuse. Switched off, planning and allowed models are such facts |
| Hold back the end of a run | One decision before a run completes | A recipe's check, in two methods of its loop |
| Add words to a request | Where a request is built, once for each fresh one | Several contributions whose rules differ. The map below comes first |
| Be told | The log and `events/subscribe` | All of it |

**The first of these in detail.** The answer is read right after the deny rules. Everything before that place only refuses, and nothing has allowed the call yet, so an answer can tighten and never permit. It is gathered beside `Executor._before_checks`, for every call and not only for tools that prepare something. A call that waited for approval is checked again when the answer comes, so a later plan has to say whether the hook is asked again or its answer is kept with the question.

**Then map when things happen.** A stretch is the part of a run from starting or resuming until it waits or ends. In one stretch there may be several turns. Making a request, sending it and trying it again are three different occasions.

| Where to look today | What the code does | What to try in WP-571 |
| --- | --- | --- |
| `AgentKind._run`, `_request` and `_kept` | News, a compact or a plan note can cause several builds before one send. A refusal can lead to another try in the same turn | Only after the trace, and only where two contributions agree in order and inputs. Keep decisions to rebuild, send or retry visible in the loop |
| `AgentKind.following` and `_uncommitted` | The warning is once at the start. A repository that is followed is checked before the first request and as each stretch ends, even on failure | Keep the warning and the cleanup where they are. Neither runs after each tool call |
| `Executor._before_checks` and `_settle` | Preparation can run again on resume. Tools with the default `before_check` skip it. An exception is logged and work continues. Refusals and locked checks follow | Keep preparation separate from permission. Try the made-up answer above in a copy, through a fresh call and a resumed one |
| The recipe's `_answered`, `_completing` and `_waiting` | A check may run on an answer or another ending, wait, then continue through the executor | Try one decision for both endings. Keep it if their different retries and the waiting path remain clear |
| Compact, waiting, sub-agents and the end of a run | Some work changes the run, some only tells a person what happened | Keep the work explicit. Use the log and `events/subscribe` for what they already report |

For each proposed point write down who calls it, for which agent, how often, in what order and with which plain values. Say what it may change, who keeps the result and what happens on a rebuild, retry, pause, restart, stop, failure or timeout. Keep previews free of side effects. A shared list needs two real users with the same rules.

**What binds a later hooks plan.** A decision may tighten a rule or ask for approval. It can never grant permission. No listener waits under the lock shared by the agents of a run. Show how an answer would survive a restart. Where that needs a new event or stored value, leave it to that plan. **This step adds no hook a person can set, no new answer to the log and no general dispatcher.**

## A tree an agent can work in

| What | How |
| --- | --- |
| **Notes where the work is** | An `AGENTS.md` at the root, in each side and in each folder with work of its own. In at most 3,000 characters say what belongs here, where to start, how the usual thing is added and which tests to run. `CLAUDE.md` beside it takes it in with one line. Leave out what a parent already says |
| **Notes that arrive** | Claude Code loads a folder's `CLAUDE.md` when it reads a file there. Whether a read through the shell counts is not known, and that is how builders read. So `where.py` prints the notes of the folder it points to, and a brief names the folders. WP-561 tries both ways with a builder |
| **One tool that finds** | `tools/where.py WORD` gives matching files, classes and functions with lines, first sentences, uses and tests, then the folder's notes. `where.py FILE` gives an outline and the notes. Say where references are uncertain |
| **A reason to look at size** | Flag new or growing files over 40,000 characters and functions over 100 lines for review. Keep a decision and the state it protects together. Give the reason in the review when keeping a long piece whole |
| **Lists that say what is missing** | For each [list kept by hand](agent-brief.md#lists-kept-by-hand) derive the repetition or have a test name the missing entry and where it goes. Keep independent expectations for access, deadlines and what may run |
| **Examples** | Point to one working example of each pattern actually kept, from a call to a feature joining a run |
| **Searchable names** | Keep existing names where they fit. Resolve collisions before moving. Use descriptive names for new files. Repeated roles such as `modules/*/daemon.py` are found by their full path |
| **Comments** | Say what must hold and why. Leave package history to Git. Keep existing comments unless rewriting that code |

The notes are public, in Tureen's repository. They name nobody and do not point into `docs/`, which is a repository of its own.

**First estimates to check at the first stop**

| Measure | First count | Worth having |
| --- | --- | --- |
| Context held at the first edit | About 235,000 tokens in two parts of step 25, and a median near 285,000 by the rough count over 24 runs | Under 150,000 for comparable work |
| Places to edit by hand for an ordinary call in an existing family | 11 | 5 |
| Places outside a module for a tool using existing facilities | About ten files for `notify` today | Registration, catalogues and independent tests |
| Red CI runs in a step from a missed list | At least 3 | None |

In WP-561 choose five small changes from the next plans. Write down acceptable starting files, the decision each belongs to and the test that would catch a mistake. Give a fresh builder the same prompts **at three stages:** on the tree as it is, with the notes and `where.py` before anything moves, and after the moves. Without the middle one nobody can say whether the notes or the folders helped. Ask each task three times at each stage, since one run says little. Record correct answers, time and context to the first correct answer, wrong turns and summaries. A quick edit in the wrong place buys nothing.

For actual packages record context at the first edit separately from peak context. [`session_report.py`](tools/session_report.py) reports the peak today. Read the first edit from the session trace where available and mark missing figures as unknown. Compare similar tasks over named revisions, counting manual edits and unrelated methods touched. Follow each responsibility across moves and omit move commits. The figures are guides for review.

## How it is built

**Rules for every package**

1. **Nothing that is stored, sent or shown changes.** No migration, new string, changed model request, answer or event. A fault found on the way is mended in a commit of its own and entered in the [list of accepted differences](#wp-560-runs-recorded-first). No package enters a difference for its own convenience.
2. **Separate mechanical moves from changing dependencies.** A move commit says so and includes the path changes needed to build and test it. Give splits that change bindings, callers or ownership a separate review.
3. **What is replaced goes.** No forwarding names or switches between implementations. Keep the names by which tests and other widgets reach the agent's tab.
4. **Decide at the end of each trial.** Record what got simpler, what still has to be changed by hand and which tests prove it. Take a failed trial back before moving on, and write down what the next plans do instead. What a module is and where a hook's answer goes do not fall with a trial.
5. **Generalise only what two real features need.** For a part taken out, name its job, inputs and the owner of each state change.
6. **Leave the notes and path map right.** Check catalogues after extractions too. Only source references may change.
7. **Keep the old assertions.** Compare the tests discovered, run and skipped, and the files their checks cover, through the path map. Explain every change beyond paths. Keep fresh tests for the ways a move can go wrong.
8. **One package at a time.** Start after step 25 is finished, with no other step in the tree.

**Who reviews.** Send WP-566 to WP-569, WP-571, WP-572 and the parts of WP-573 that touch answers to `tureen-reviewer-sensitive`. Include any split in WP-561 to WP-565 or WP-577 that changes how the caller, grants or approvals are checked.

## The packages

| Package | What | Size |
| --- | --- | --- |
| | **A safe start** | |
| [WP-560](#wp-560-runs-recorded-first) | A set of runs recorded as they are, to compare every later package with | M |
| [WP-561](#wp-561-what-moves-and-proves) | Measure and map, then rehearse a move and a protocol split in a copy | L, in two halves |
| | **Three sides** | |
| [WP-562](#wp-562-what-both-know) | `common/`, the files that can go whole | M |
| [WP-563](#wp-563-the-daemon) | `daemon/`, moved | M |
| [WP-564](#wp-564-the-clients) | `clients/`, moved, with the widgets by area | M |
| [WP-565](#wp-565-files-that-are-half-and-half) | The names, values and words both sides need, out of mixed files | L, in two halves |
| [WP-577](#wp-577-what-each-run-is-asked-for) | The request half of each kind of run, and the last crossing gone | L, in two halves |
| | **[Stop and look, the first](#stop-and-look)** | |
| | **Declared once, by what it belongs to** | |
| [WP-566](#wp-566-calls-the-trial) | Three or four small families of calls declared beside their work, one of them as an object | L, in two halves |
| [WP-567](#wp-567-calls-the-rest) | The other families | L, in two halves |
| [WP-568](#wp-568-tools-that-declare-themselves) | What others must know of a tool comes from the tool | L, in two halves |
| [WP-569](#wp-569-two-features-as-modules) | `notify` as a module, then SkillsMP | M, then sized after WP-566 |
| | **[Stop and look, the second](#stop-and-look)** | |
| | **The course of a run** | |
| [WP-570](#wp-570-the-loops-parts) | Plans, compact, models and skills out of `AgentKind` | L, in two halves |
| [WP-571](#wp-571-the-course-of-a-run-and-its-points) | Map the course of a run, try a hook's refusal in a copy and one decision for the end of a run | M, review before more |
| | **[Stop and look, the third](#stop-and-look)** | |
| [WP-572](#wp-572-the-executors-parts) | Asking, running and going on, each a file | L, in two halves |
| [WP-573](#wp-573-the-engines-parts) | A run's class and compact out of `engine.py` | M |
| [WP-574](#wp-574-the-agents-tab) | The tab put together from parts | L, in two halves |
| | **The close** | |
| [WP-575](#wp-575-the-tests) | Helpers out of the tests, and the tests in folders | L, in two halves |
| [WP-576](#wp-576-what-came-of-it) | The figures again, and the pages of the next steps put right | M |

**What depends on what.** Finish the three sides first, WP-577 included. Decide on WP-567 at the end of WP-566. WP-568 can go ahead either way. Try `notify` only with the tool declarations in place. SkillsMP as a module needs its calls as an object, from the second half of WP-566. WP-570 and WP-571 can go ahead without modules. Decide on WP-572 through WP-575 one by one. Always finish with WP-576.

### WP-560. Runs recorded first

Pin the last green commit of step 25. Use a scripted host, fixed time, ids, locale and inputs. Build a data folder with made-up content, including a saved agent, a recipe, a draft and an open approval. Start each comparison from a fresh copy.

- Run an ordinary chat and agent, a session plan, a project's plan with news, a compact, a refusal for excess context followed by a retry, a sub-agent, a recipe check that waits and a round of several calls with one approval. Include a stop, a restart and a preview that must write nothing.
- Capture the ordered requests as the host receives them, including tools, settings, cache inputs and keys. Compare answers, questions, effects and logged events. Fix callback order for the scripted runs. In separate races check the required order within each run, links and ownership while allowing independent work to interleave.
- Try both a restart on the same version and resuming a question left open by step 25. Count actual executions as well as answers in the log.
- Record the tests selected by each runner, the source files their checks cover, startup imports by process and the installed files. Keep the original alongside the map as it changes.

**The list of accepted differences** begins empty and is kept beside the recordings. Faults in Tureen are still mended while the step is built. Each one that changes a recorded request, answer or event is entered with its commit and what it changes, and the recording is made again on the pinned commit with that mend alone. Whatever else differs is a fault of the package at hand.

**Done when** two recordings on the pinned commit agree and changing one word in a tool description gives a readable difference. Compare every later package with the newest recording.

### WP-561. What moves and proves

**First make the map and the checks.**

- `tools/sides.py` repeats the inventory, including step 25's new files, local imports and names used across sides. Assign every source a destination. For mixed files name the parts, their consumers and the file that keeps the rest. Reject two files with one destination, a missing source or a name bound to the wrong import. Start with [the first sort](#where-each-file-goes).
- Run `test_architecture` on today's files using their proposed sides. Record existing exceptions as exact pairs with a reason and the split that removes each crossing. Translate pairs on moves. Reject new and stale exceptions, including imports inside functions. Keep the rules on specific operations as well.
- `tools/move_modules.py` updates imports, module names used as strings, Meson, `po/POTFILES.in`, catalogue references, `pyproject.toml` and CI from the map. Print unresolved uses. Split Meson's list by folder in its own commit. Check installed destinations and build stamp inputs.
- `tools/moved.py` compares functions by text. Report ambiguous matches, changed bindings, imports including aliases, defaults, decorators and constants for review. Test it on both a changed body and an unchanged one using a changed constant. WP-560 checks behaviour.
- Run the [five navigation tasks](#a-tree-an-agent-can-work-in) on the original tree. Then add `tools/where.py`, the root notes and the notes of three folders that stay together, such as `agent`, `tools` and `skills`, and run them again. Nothing has moved yet.
- Have a builder open a file in one of those folders with Read and another through the shell, and look each time whether the notes reached it. Settle from that what a brief has to say.

**Then rehearse in a copy.** Move `engine/names.py` whole. Separately split the socket names and `check_path` with its limit from `engine/server.py` for the connection, attachment and MCP bridge. Try the real imports from both sides. Install into an empty folder, start the daemon, attach a command and start the bridge. Check a too-long socket path too. Compare the affected tests, imports, installed files and recordings. Record the hand edits and time.

**Decide before WP-562.** A second pass of the move script changes nothing. A planted collision and a forbidden local import each fail with both files named. The new locations work from the install and no check lost a file. If any of these fail, fix the map or method and repeat in the copy. Bring back the tools and findings. The actual moves follow in order.

### WP-562. What both know

Move whole files that both sides need, including the launcher choices in `cli/names.py`. Read the dependencies of each. Where one side needs only a few names, leave the file for WP-565 or WP-577. Keep the exceptions for the remaining splits visible.

Move the schema package with its two JSON files, licence and provenance. Update the paths in `THIRD-PARTY-NOTICES`, `settings_file.py` and `test_engine_records`. Exercise both settings and event validation from an empty install here and again when the reader moves. Check that a client still avoids loading validators at startup.

**Done when** the installation and recordings agree with WP-560 through the map, and every remaining crossing involving `common` has an owner and a split in WP-565 or WP-577.

### WP-563. The daemon

Move what remains of `agent`, `chatgpt`, `diagrams`, `engine`, `library`, `mcp`, `providers`, `runs`, `skills`, `store` and `tools` under `daemon/`, with what starts it. Keep `app_context.py` beside `runtime.py`. Put mixed files on the side that keeps the main part. Keep the reaper's responsibilities and tests intact.

In a separate change take the wiring for tests that use an engine in process out of `runtime` and `app_context` where it reaches the window. Put that wiring in the test helpers. Preserve the same tests in process and over the socket.

**Done when** the installed daemon starts, opens the old data folder and passes the recordings and both schema checks. Every name in the window's forbidden list still points to a real module.

### WP-564. The clients

Move the window, the widgets by area, the command line, the link and desktop search, with the `.ui` files, resource manifest, styles and icons. The six loose GTK files outside the windows go to `widgets`. Track any remaining dialog imports in mixed files until WP-565. Then enforce a widget-free `clients/state`.

- Compare the files checked by `view_modules()` and `test_window_imports` through the map. Today `drafts`, `sending`, `export` and `directory` count as views only if their parent is named `src`. Plant a forbidden import in one after moving it. Require the window test to load the actual window module. Follow both parts of any subsequent split.
- Check the parser, commands, runner, completion, MCP bridge, plain client, Quick Ask, window, search reader and provider separately. Translate exact import lists through the map, accounting for empty package initialisers. Explain and review any extra executable import. Retain each path's forbidden imports.
- Keep the search reader the sole client that opens the database. Check read-only access, no migration and no daemon start. Exercise the provider with each search switch off and on.

**Done when** those starts work from an empty install, the checks catch the planted import and the layout pictures and recordings agree.

### WP-565. Files that are half and half

**The first half takes the first five rows, the second the rest and the list below.** Move unchanged definitions together with their dependencies where possible. Separate changes to who supplies a value or makes a decision. Work from the inventory, including these cases.

| From | What both sides need | What stays on its side |
| --- | --- | --- |
| `engine/server.py`, `engine/attach.py`, `tureen.in` | Protocol names including `INITIALIZE`, `CANCELLED` and `OPENED`, socket path checks, shared paths, version and takeover rules and the build stamp as read by the launcher | Attachment and starting a daemon in `clients/link`, serving and deciding on a takeover in the daemon. Try two clients starting together and a replacement build |
| `engine/own.py`, `engine/artifacts.py` | Existing notice names from `engine/names.py`, job states, piece limits, times, capabilities in both directions and reading an artifact whole | Access, dispatch and call schemas stay in the daemon. Check every name used by `directory.py` |
| `settings_registry.py`, `search_reader.py`, `history.py` | Two search setting keys in a tiny shared file, shared words, categories and matching rules | The registry no longer imports the reader. Keep the queries with the store and the read-only reader. Compare their results including sub-agents |
| `providers`, `agent/recipe.py`, `skills/words.py`, `knowledge.py`, `run_instructions.py` | Model data, recipe documents, words, library settings and the prompt value | Host access, execution and repositories |
| `agent/allowance.py` | Values and calculations on supplied data used by Preferences | The daemon owns `profile_values`, `not_granted`, `state_of`, the store reads and `tools.paths` checks. Test a grant withdrawn between requests |
| `cli/output.py`, `cli/history.py`, `project_giving.py`, `sending.py` and `export.py` | `clean`, `MARK`, `size_text`, `line`, `unavailable` and export text | Terminal output, project defaults for a tab and sending from a view stay with clients. Keep GTK dialogs apart from the command's file handling |
| `notifications.py` | Notice values, shared wording, `plain` and session bus address lookup | The daemon's `Sender` and `Notices` stay together. The window keeps its own delivery code |

**Seventeen more modules of the daemon that clients import.** Most want one or two names. A first sort, to be confirmed by a mapper:

| From | What clients use | Where it goes |
| --- | --- | --- |
| `agent/blocks` | The names of the two edit forms | `common/models` |
| `agent/create_skill` | The tool's name and its listing | `common/tools` |
| `agent/diagram_faults`, `vectors`, `web_import` | Limits, the metrics of a search, reading a list of addresses | `common/settings` and `common/text` |
| `agent/plan`, `agent/plan_first` | `cleaned` and the words for a plan not approved | `common/text` and `common/words` |
| `diagrams/agentflow`, `pdf_text` | Most of each | `common/requests`, whole, once recipes, the library's settings and the providers' types are there |
| `mcp/addresses`, `skills/packing` | One or a few functions. Neither needs anything of the daemon | `common/tools` and `common/requests`, whole |
| `skills/github_address`, `skills/making`, `skills/unpacking` | Reading an address, the text of a skill, the refusal they share | `common/text` |
| `tools/paths` | `there`, `within` and `holds_in` | `common/base`. What a folder permits stays in the daemon |
| `tools/commands` | The first words of a command line, what is not offered for it, the characters and words never allowed in a rule | Read it first. If it only reads a command line, it goes whole to `common/tools`, and `policy.py` goes on deciding |
| `tools/workspace` | `make`, for the command line | Read it first. To `common/base` if the daemon makes folders with it too |

**Done when** the only crossings left are those of the kinds of run, each listed for WP-577. Take out every other exception. Recheck startup from the launcher, schemas and recordings.

### WP-577. What each run is asked for

For each kind of run two things go to `common/requests`: making its request, and reading it back from the log. Deciding what is permitted, and running it, stay in the daemon.

- **First** `decision_run.py`, `image_run.py`, `generate_run.py` and `comparison.py`, which are small.
- **Then** `chat_run.py`, `model_conversation.py` and what the clients take from `agent/loop.py`. `chat_run.py` has 2,700 lines and its `context_of` 352. Take out what the clients call and no more.
- **Follow the callers of both halves.** Quick Ask, a comparison and the command line make the same requests by other ways.

**Done when** there are no crossings in either direction and `common` reaches neither side. Remove the temporary exceptions and use the actual paths. Prove a new crossing still fails. Reject loading any daemon module from a client and any client module from the daemon. Recheck startup from the launcher, schemas and recordings.

### WP-566. Calls, the trial

**First half.** Try `projectPlans/*` as [WP-473](step-25.md#wp-473-the-command) leaves it. Cover a window, a person's command and a command marked as an agent's, with and without a known run. Check what can also be read through `events/read`. If the family has no caller-specific reply, include `projects/*` and its filtering of notes. **Take `plans/*` with it,** three calls that are each tied to the connection that made them. There are eight such calls, and the form has to fit them before the other families follow.

**Second half.** Make `skillsmp/*` [an object that the engine is given](#modules). Its three calls are one of each access, one carries a key, one waits long, and the family has to be stopped as the engine ends. Take its four methods in `credentials.py` to one general way to keep a secret under a schema of its own, with the keyring's schema unchanged. Its files stay where they are until WP-569, and its typed functions for the client have a file of their own in `clients/link` until then. Test a locked keyring, a marked command, a cancelled search and an end with a search pending. No token reaches a reply or log.

- **Declare beside the work** the wire name, public method, access and reason, input and result schemas, secret treatment and any special route. At `fb0393b` eight calls take a connection's holder and 36 use a caller-specific adapter. Keep a named adapter where the socket must do more than call the public method. Check who owns a resource after a disconnect.
- **Keep the client small.** Handwrite typed methods and special deadlines. Keep server schemas and handlers out of client imports. Check the actual name each wrapper sends, including two with the same signature. `MIRRORED` in `engine/client.py` also controls the socket double in `tests/engine_modes.py`. Derive the part for these calls from client-side names if reliable, or count its edit. Keep the independent signature, membership and deadline tests.
- **Both suites use one independent access table** written by hand for every Tureen call, reads included. Keep the separate socket checks for the other methods. Break access, then restore it and break only a filtered reply. Both must fail. Try a wrong connection and a malformed secret-bearing call with a made-up marker that must appear in no error or log.

**Decide two things before WP-567.**

1. **The form of a declaration.** In a copy, add the same ordinary call to an existing family both ways. Count each hand edit, including registration, build files and tests. Aim for five places covering the declaration with its work, client method, valid parameters, expected access and behaviour test. Count special adapters and deadlines separately. Sketch [WP-480](step-26.md#wp-480-one-guarded-way-to-git) too, where even a read can need write access. Proceed only if ordinary edits fall, special handling stays visible and the comparisons pass. Otherwise undo the trial and skip WP-567.
2. **The family as an object.** Keep it if neither `Engine` nor `EngineClient` names SkillsMP any more, the typed functions are checked by `mypy` as the methods were, and starting and stopping are as before. This can be kept where the first is not.

### WP-567. Calls, the rest

First take families that only read a store or are the window's alone. Then take those with a caller, a connection or a wait of their own. Compare after each group.

**Done when** `own.py` holds no call declaration and every method has one route. Compare the two revisions by name, binding, access, reachable schema definitions, deadline and secret treatment. Exercise the same replies, errors and caller restrictions in process and over the socket, keeping the differences those paths have today. The trial has met each kind of special handling, so a family that does not fit is a fault in its own declaration. Settle it there before the next family.

### WP-568. Tools that declare themselves

- Survey each place that names a tool outside its own file and what it needs. Record the results here. Try one source with a switch that expands to several tools. Apply the checks below to that source before changing the others.
- Declare static facts by source, including group, switches, outside-client eligibility and names used by the timeline and cards. Let clients read the facts without importing execution code. Keep the card implementation in the window.
- Keep choices that depend on caller, project, current grants, approval and role in the code that makes them today. Check both what a request offers and what the executor permits. Preserve order, unknown names, tools switched off, tools held back but callable and tools never for outside clients.
- Write expected outside-client restrictions by hand in the tests, independently of `NEVER_OUTSIDE` and the declarations. Check direct calls, saved agents and sub-agents. Try a grant or switch changed since the request was made.

**Done when** a trial tool using existing facilities needs fewer hand edits outside its own source, words and tests, all ordered tool lists agree with WP-560, and a forbidden tool is refused by every route. If the trial fails, keep the survey and tests and drop the new form.

### WP-569. Two features as modules

**Before moving either**, list the code that knows its name, how it starts and stops, and each shared service it needs. Use [the separate lists](#modules) and give a reason for each item offered through `daemon/for_modules.py` or `clients/for_modules.py`. Keep the latter safe to import without GTK. A window can supply its own callbacks.

**Two checks for each**

1. **With the feature,** the recordings and the suite as for every package. The independent expectations in `test_client`, `test_own_calls`, `test_settings_store` and `test_agent_pages` stay, and a missing registration must still fail.
2. **Without it,** in a copy. Remove the folder, its declared entries and the tests its notes name, those for build and catalogues included. Install into an empty folder, start each process, and list tools and calls. Let CI run the rest of the suite once. Nothing else may be missing or fail.

Nobody can take a module out of an installed Tureen, so there is no check of old data without one.

**First `notify`.** Check the switch at request and call time, the top-level agent and recipe, exclusions for sub-agents and outside clients, and rate limits across a restart. Cover a window sending, the session already in view, no window, a lost window and a timeout. Keep general notice delivery in the engine and window. Verify the exact result and the count of notices sent.

**Decide before SkillsMP.** Keep `notify` if both checks pass and another tool using the same services would need no edits to unrelated core methods. Otherwise take it back.

**Then SkillsMP,** if its calls are an object by now. What is left to move: its search, its page, its command, its words among the faults of `skills/words.py`, and its entry in the skill manager. The manager gets a place where a source of skills adds its entry and its page, and gives the page callbacks. The page does not get the manager. Assign who registers, starts and stops each part before moving code.

**Done when** the results for each feature say which files outside it changed and which parts were kept. Leave SkillsMP where it is if the skill manager would need a general framework for one page. Its calls stay an object all the same. Keep a successful `notify` independently. Document only the pattern proved.

### WP-570. The loop's parts

Start with one calculation, such as how much room a plan note has. Write down the values it reads and who changes them. Pass those values explicitly. If the part still needs the whole loop, application and mutable stretch to do its work, keep it in place and say why.

Then consider the project's plan and the session's own, compact, models and roles, skills and memory. Separate moving a body from changing how its inputs reach it.

**Done when** each extracted part can be understood and tested on its own and the recordings agree, including standalone compact, recipe overrides and a preview with no writes.

### WP-571. The course of a run, and its points

1. **Trace** the [points of a run](#the-points-of-a-run) on the final step 25 code. Write the order and the rules for each here. Mark what happens once per run, stretch, turn, request build, send, tool call or resumption. Use a test trace outside the run's log.
2. **Try a hook's refusal in a copy.** Add one fact to `policy.Call`, gathered before the lock, and have it refuse one call and ask about another. Go through a fresh call, one resumed after approval, a sub-agent and a call that would otherwise run unasked. Delay the answer by ten seconds while another agent of the run goes on. Write down what had to change and what a later plan must settle. Do not bring the code back. The notes of `daemon/tools` and `daemon/agent` say where the fact belongs.
3. **Try one decision for the end of a run,** with the recipe's check as its first user and both of its endings. Keep waiting, pausing, changing model, rebuilding, retrying and advancing a turn explicit in `_run`. Keep the recipe's own methods wherever its rules differ.
4. **Look at requests last.** Only if the trace shows two contributions with the same order and rules, write their order in one place. Try [WP-510](step-27.md#wp-510-date-time-and-working-environment-in-chats-and-agents) on paper. A fresh request after a tool round or resumption gets the new date. Several builds before one send must not add it twice. A retry keeps it even across midnight. Add no date in this step.

**Done when** the map is on this page, the refusal worked in the copy by every way named and allowed nothing the policy would not, and the findings say what a hooks plan can rely on. **Keep 3 or 4 only if** the recorded requests and events agree and the trace accounts for every invocation. Include a rebuild for news, a compact, a refusal, a sub-agent, a recipe check that waits across restart and a stop. Cover both a normal recipe answer and completion at a limit. Otherwise leave WP-570 in place with the map.

### WP-572. The executor's parts

Try asking and answering first. Keep the owner of approvals, permits and limits clear. Separate running and resuming only if the order through `_settle` can still be followed in one place.

- Keep cancellable preparation outside the shared lock. Preserve which calls skip it, how preparation faults are handled and what is repeated on resume. Delay one tool's preparation in a test and let another agent of the run proceed.
- Apply outstanding refusals in order before deciding the other calls. Recheck shared counts under the lock. Hold a reservation until its result is written. Preserve the path of a call waiting on its server's question.

**Done when** the recordings, reservations and actual effects agree for a mixed round, two agents wanting the last slot, a stale answer, a wrong answerer and a valid answer after restart. Each permitted operation runs exactly once and each refused one never runs. Keep the existing method if extraction obscures that order.

### WP-573. The engine's parts

Move `_Run` first. Consider compact and token counting separately. Keep starting and answering a run together with the locks they share. Record where a moved class still holds the whole engine.

The families of calls stay as WP-566, WP-567 and WP-569 left them. Those that are classes of the engine are not made objects here. The 33 bases at `fb0393b` are a starting count. Verify bindings against the build entering this package.

**Done when** no new duplicate method hides an existing one, the same methods handle each call, `moved.py` differences are accounted for and startup, answer ownership, compact and restart tests pass.

### WP-574. The agent's tab

Try the recipe rows first. Give them the callbacks they need, as `WhatIsSent` has today. Name who owns dirty state, builds the request, ignores a stale reply and releases subscriptions when the tab closes.

Walk the keyboard focus order. Restore a draft while defaults arrive, deliver a preview after the choice changed, send once and close with a write pending. Compare the layout pictures too. Sketch the branch row from [WP-481](step-26.md#wp-481-the-repositorys-changes) and count the changes outside the new part.

**Continue only if** the checks pass and the new row can be put together without handing it the whole tab or changing unrelated handlers. Then take the saved agent, draft, plans, tools and folders, and sending in turn.

### WP-575. The tests

This package is optional. A module's tests already stand with the others.

- Take shared helpers from `test_ui`, `test_chat_run`, `test_engine` and the like to `tests/kit/`. Check that tests run alone. Aim to leave no test file importing another.
- Decide separately on folders by what a test loads. Use `common`, `daemon`, `clients` and `whole` for tests spanning both sides. A module's tests go by the same rule, and its notes follow. `tests/run.py` and `tests/test_suite_parts.py` look in one folder today and have to look in all. Verify which tests can run without a display by running them that way.
- Today's imports suggest that 189 files touch no client code, 22 no daemon code and 204 both. Use actual coverage and measurements before proposing to skip any tests in CI.

**Done when** the test ids through the map, skips, selection by name and pattern, headless coverage and union of CI parts agree with the suite entering the package. No test is lost or duplicated within a suite.

### WP-576. What came of it

**Always close the step**, including when a trial stops it early.

- Record the final map, remaining exceptions inside the daemon, trials kept or undone and untried work. Compare the figures on the same tasks with WP-561. Take the first three packages of step 26 as a later observation of reading and editing effort.
- Update live paths and assumptions in steps 26, 27 and 28 before step 26 begins. Recommend a GNOME module in WP-518 only if the retained design fits the [second review](#stop-and-look). Otherwise describe the existing registration path. Keep the project's schema, queued selections and permission work in step 28.
- Point the agent brief, lead's prompt and builder, mapper and reviewer definitions to the notes. Move still useful guidance from `source-map.md` before marking it historical by revision. Label earlier maps by revision too.
- Recommend whether to try CI by area or two builders at once. Record the evidence still missing.

**Done when** links, file names and examples in the live handoff match the tree that actually shipped. No next step assumes a trial that was dropped.

## What must hold

Use the rows for each package taken. Keep running its checks as later work lands.

| Scenario | Evidence | Packages |
| --- | --- | --- |
| A step 25 session continues | Requests, ordered tools, cache inputs and keys match. Preview makes no writes | 560 onward |
| A question survives the update | Only its rightful answerer can resume it. One permitted operation runs once | 560 onward, 572–573 |
| Two sources map to one file or a local import crosses sides | The check names both files. No temporary crossing remains after WP-577 | 561–565, 577 |
| A file in `clients/state` imports a widget, or the command line a window | The check names both files | 564 onward |
| A headless view moves | The same checks see it and reject a planted import | 561–565, 577 |
| Install into an empty folder | Every process starts. Settings and event validation work. The build stamp covers the installed sources | 562–565, 577, 569 |
| A command parses, completes or lists sessions | The exact imports stay light through the map. No GTK, daemon or server schemas load | 562–569, 577 |
| A caller has limited access or uses another connection's resource | Handwritten expectations catch wrong access, extra fields and wrong ownership. A fake secret stays out of errors and logs | 566–567, 569 |
| A saved agent, recipe or sub-agent uses a tool | Ordered offerings and execution agree with the baseline. All routes still enforce outside-client restrictions | 568–569, 572 |
| A module is removed in a copy | Every process starts and the rest of the suite passes. Only the tests its notes name are gone | 569 |
| The engine ends while a family given to it is at work | The family is stopped as before, and nothing waits for it | 566, 569 |
| Something answers before a tool call | It can refuse or have it asked about, and never allow. The other agents of the run go on | 571, in a copy |
| A fault is mended while the step is built | It is in the list of accepted differences, with its commit. Nothing else differs | 560 onward |
| A request is rebuilt, retried or resumed | The trace accounts for each contribution and the host receives the same bytes | 570–571 |
| A tool takes ten seconds to prepare | Another agent can proceed. A stop cancels the wait | 572 |
| A tab closes while work is pending | No stale update, extra send or lost draft. Focus order agrees | 574 |
| Test paths change | Test ids, selected files, skips and CI parts reconcile with the map | 561 onward |
| Code with translated strings moves | Only catalogue reference lines change | 562 onward |
| Step 26 begins | The paths, examples and assumptions in live plans match what was kept | 576 |

## Stop and look

Review a day of ordinary use and the source at each stop reached. The smaller decisions in WP-561, WP-566, WP-568 and each half of WP-569 happen before spending time on the next part. Each stop can lead straight to WP-576.

1. **After WP-577.** Repeat the five tasks with a fresh builder and compare all three stages. Compare correct locations, tests, time, context and wrong turns. If the notes alone did most of it, say so. Review the remaining import pairs inside the daemon. Choose which later trials justify their cost before continuing in package order.
2. **After the declaration and module trials.** For [WP-518](step-28.md#wp-518-choosing-the-tools), separate the work any design needs from the work needed just to add another tool. Say how **Check Setup** and `tureen tools check gnome` would reach the daemon, as a family of calls of the module's own. The project's schema, queued selections, current grants and independent tests belong to the feature. Count repeated edits to existing presets, dispatch, cards and commands separately. Recommend a module only where that repetition falls and the shared rules remain visible. Revisit the WP-480 sketch with the actual calls kept.
3. **After WP-571.** With the refusal from the copy in hand, sketch a check before completion and a contribution to a request. Trace each through retries, cancellation and restart. Name each missing guarantee, especially where a decision would need a new record. Leave those decisions to a later hooks plan. Decide on WP-572 to WP-575 separately.

## Choices still open

| Decision | Options | Recommendation |
| --- | --- | --- |
| The sides | In the path or in a table over today's folders | **In the path**, after the rehearsal |
| Their names | `common`, `daemon`, `clients`, `modules`, or others | **These** |
| A file's own name | Keep it or shorten it | **Keep it** except for collisions and named splits. Record each change in the map |
| `AGENTS.md` and `CLAUDE.md` | Public repository or `docs/` | **Public repository**, with no private references |
| How a module adds a call | Its family as an object given to the engine, all families as objects, or none | **Its own alone.** The other families gain little by it |
| Where a hook's refusal goes | A fact for `policy.check`, or a place of its own in the executor | **A fact for `policy.check`.** There stays one place that decides |
| The tests | Sort in this step or leave | **Helpers first if time allows.** Decide on moving tests after that |
| Size | A hard limit or a reason to review | **Review.** Record the reason to keep a large part together |

## Risks and later work

- **Delay to steps 26 through 28.** Re-estimate from the rehearsal before the bulk moves. Protect the first useful stopping place at WP-577.
- **A behaviour change hidden in a move.** Keep mechanical commits separate, compare bindings and replay the pinned runs. List pure moves in `.git-blame-ignore-revs`.
- **Tidy folders with the same dependencies.** Count remaining exceptions and unrelated edits. Check the notes against the tree at each package.
- **Notes that nobody is shown.** They are printed by `where.py` and named in briefs, and WP-561 looks whether they arrive.
- **An experiment becomes a promise.** Record what each trial showed and where it failed. The next plans use only what survived.
- **Later work** includes configurable hooks, other people's extensions, CI by area and two builders at once (I15), further large files such as `chat_view.py`, `subagents.py` and `timeline.py`, and any storage owned by a module. WP-518's project field remains project data.
- **Still estimates.** The split inventory, tool survey and full order of a run await the final step 25 tree. The count of what builders hold and read is a rough one from their logs. No trial described here has been run.

### The next three modules

They come after this step, in this order, each as a package of its own. [Which features should be modules](modules.md) lists the others, and what stays in the core.

| Module | What it proves that `notify` and SkillsMP do not | To settle first |
| --- | --- | --- |
| **Inference Manager** | A host type brought by a module. It is one file of 262 lines, and the cheapest of the three | A rule in `agent/summary.py` that names it becomes a fact the type states |
| **Model conversations** | A whole kind of run, with its tab, its draft and its export | Its request leaves the one table in `engine/records.py`. `EngineTargets`, which it takes from `comparison.py`, goes to shared code |
| **Agent notes** | Data of its own, and words added to an agent's request. If only one is built, it should be this one | How a module's tables join the numbered changes to the database. The map of a request from [WP-571](#wp-571-the-course-of-a-run-and-its-points) |

## Where each file goes

**First sort of the loose files at `fb0393b`.** Paths are relative to `src/` and omit `.py`. Existing folders follow WP-562 to WP-564 except for the parts called out here and in [WP-565](#wp-565-files-that-are-half-and-half) and [WP-577](#wp-577-what-each-run-is-asked-for). A file in several rows is split. WP-561 checks the full map again after step 25, including resources and any new files.

**One collision already known.** Keep `context.py` as `common/models/context.py`. Move `agent/context.py` to `common/models/agent_context.py`. The latter imports `estimate_tokens` and the names of context sources from the former. Check that binding after the move. The two `records.py` files and the two `names.py` files each have distinct destinations.

| To | Files |
| --- | --- |
| `common/protocol` | `artifact_ids`, plus `engine/` files `errors`, `events`, `feed`, `lock`, `names`, `reader`, `records`, `schema`, `wire` and the shared parts of `engine/attach`, `engine/server`, `engine/own` and `engine/artifacts` |
| `common/requests` | `asked_together`, `decision`, `image_generation`, `mcp_import`, `project_models`, `project_words`, `records`, `sent_files`, `skill_choice`, `structured`, request parts of each kind of run, `agent/laying`, `agent/presets`, `agent/request`, `agent/saved`, `agent/saving`, shared parts of `agent/allowance` and `agent/recipe`, `diagrams/agentflow`, `pdf_text`, `skills/packing` |
| `common/models` | `context`, `agent/context` as `agent_context`, `fallbacks`, `host_account`, `model_summary`, `quick_model`, `tool_calling` and shared parts of `providers`, names from `agent/blocks` |
| `common/tools` | `tools/handles`, `tools/host_search`, `tools/questions`, `tools/target`, `tools/types`, `mcp/addresses`, the listing from `agent/create_skill` and perhaps `tools/commands` |
| `common/settings` | `allowed_entries`, `settings_descriptors`, `settings_policy`, `settings_registry`, settings from `knowledge` and the two keys from `search_reader`, limits from `agent/diagram_faults`, `vectors` and `web_import` |
| `common/text` | `attached_text`, `called`, `citations`, `hidden_text`, `line_diff`, `markdown_syntax`, `plan_compare` and shared text from `cli/output`, `project_giving` and `export`, and single functions from `agent/plan`, `skills/github_address`, `skills/making`, `skills/unpacking` and `web_import` |
| `common/words` | `rule_words`, `run_words`, `task_words`, `too_long` and shared parts of `notifications`, `run_instructions`, `skills/words`, `history`, `cli/history` and `sending`, and words from `agent/plan_first` |
| `common/images` | `image_bounds`, `image_convert`, `image_files`, `diagrams/files`, `diagrams/raster`, `diagrams/settings` |
| `common/base` | `flatpak`, `keys`, `lanes`, `sites`, `cli/names`, single functions from `tools/paths` and perhaps `tools/workspace` |
| `daemon` itself | `app_context`, `credentials`, `daemon`, `runtime`, `services` and delivery from `notifications` |
| `daemon/store` | `agent_folders`, `agent_store`, `artifact_store`, `collections_store`, `connections`, `database`, `diagram_store`, `file_changes`, `history`, `host_store`, `knowledge_store`, `legacy_tables`, `library_repository`, `mcp_servers`, `notes_store`, `origin_store`, `plan_work_store`, `project_diagram_store`, `project_plan_store`, `project_store`, `project_task_store`, `recipe_store`, `rule_store`, `run_costs`, `run_derived`, `run_instructions`, `run_store`, `session_states`, `settings_changes`, `settings_file`, `settings_store`, `skill_store`, `storage`, `store_common`, `vectors`, `web_store`, `writer` |
| `daemon/library` | `knowledge`, `knowledge_service`, `web_import` |
| `daemon/chatgpt` | The six `chatgpt_*` |
| `daemon/runs` | `chat_run`, `comparison`, `decision_run`, `generate_run`, `image_run`, `model_conversation`, `tool_run` |
| `daemon/agent` | `plan_sections` and the rest of `agent/`, including store and grant checks in `agent/allowance` |
| `clients/link` | `attach_failure`, the client part of `engine/attach`, `engine/client`, `engine/connection` |
| `clients/cli` | The rest of `cli/`, including terminal output and the bridge |
| `clients/state` | `directory`, `drafts`, file handling from `export`, `named_diagrams`, `open_files`, `plan_comments`, `plan_pictures`, the client parts of `project_giving` and `sending`, `session_links`, `window_context`, `window_state` |
| `clients/words` | `change_words`, `import_words` |
| `clients/window` | `activity_window`, dialogs from `export`, `global_shortcut`, `host_manager`, `main`, `preferences`, `quick_ask`, `startup`, `window`, `window_link`, `window_notices` |
| `clients/widgets` | `bubbles`, `diagram_block`, `markdown_view`, `math_render`, `model_manager`, `tab`, and what is there |
| `clients/search` | `search_provider`, `search_reader` |
