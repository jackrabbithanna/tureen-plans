# Step 29. An architecture to grow in

Written on 2027-01-01 and revised after the [first draft](https://github.com/jackrabbithanna/tureen-plans/blob/7f2f3bcc39f12483d7e514298dcb5e16ec073ffb/new-features/development/step-29.md), its [critical review](step-29-critical-review.md) and the discussion that followed. Revised again the same day on the user's word that [delay does not count and the quality of the architecture does](#what-the-user-asked-for). **Planning is open. Nothing is built.** Step 29 is built when [step 25](step-25.md#the-packages) has reached WP-473 and its first part is merged. The rest of step 25 follows it, and then [step 26](step-26.md).

Step 29 uses WP-560 to WP-584. The [build order](#the-packages) is not the order of the numbers. The next number is WP-585.

**A person who uses Tureen sees no difference.** The whole step is built. It has five jobs.

1. **Sort the files,** so that the path says which process uses one and a builder has a short way to the right place. WP-560 to WP-565 and WP-577.
2. **Put the daemon's own imports in order** and name the [entry points](#what-a-subsystem-offers) through which one area uses another. WP-578 and WP-581.
3. **Put the engine, the agent's loop, the executor and the agent's tab together from parts.** Each part owns its state and is handed what it needs. Where several parts must agree, [one coordinates the work](#when-several-parts-must-agree). WP-566, WP-567, WP-579, WP-570 and WP-572 to WP-574. Then the sub-agents, the timeline and the chat's tab follow the patterns that proved themselves. WP-582 to WP-584.
4. **Let a feature join in the same way as the core's own parts do.** [Two removable features](#modules) try it, and a copy tests [what a future hook may change](#the-points-of-a-run). WP-568, WP-569 and WP-571.
5. **Put the tests in the same order as the source.** WP-580 and WP-575.

[Which features should be modules](modules.md) sets out the candidates and what stays in the core. **A trial that fails leads to a better design,** as [rule 4](#how-it-is-built) says. [WP-576](#wp-576-what-came-of-it) closes the step.

| Part | What it holds |
| --- | --- |
| [What the user asked for](#what-the-user-asked-for) | The goals, and what is decided |
| [What is in the way today](#what-is-in-the-way-today) | The measurements this plan rests on |
| [The architecture](#the-architecture) | Processes, imports, entry points, work shared by several parts, modules and the points of a run |
| [A tree an agent can work in](#a-tree-an-agent-can-work-in) | Notes, navigation and [three changes for a builder to finish](#finishing-a-change) |
| [The architecture report](#the-architecture-report) | How to see where dependencies and repeated work grow after step 29 |
| [How it is built](#how-it-is-built) | The rules for every package |
| [The packages](#the-packages) | WP-560 to WP-584, in build order and in six runs |
| [What must hold](#what-must-hold) | Acceptance across packages |
| [Stop and look](#stop-and-look) | Three reviews of the design, with decisions on each trial as it ends |
| [Choices decided](#choices-decided) | What the user chose on 2027-01-01, and why |
| [Risks and later work](#risks-and-later-work) | What could go wrong, and what is left out |
| [Where each file goes](#where-each-file-goes) | The first sort of the loose files |

## What the user asked for

| Standing | In the user's words |
| --- | --- |
| Decided | "Get ourselves organized before we take on any more steps." Built after WP-473 of step 25, whose other packages come after it (2027-01-01) |
| Decided | "No reason to do half measures." Sort the loose files in this step |
| Said | "Most important now is arrive at a proper updated architecture and organization." |
| Decided | "Delay is irrelevant, the object is the highest quality of architecture for the long term." Building time, the number of packages and the wait for steps 26 to 28 are no reason to leave something out |
| Agreed | Five changes proposed to the user on 2027-01-01 and taken in on their word. Every family of calls becomes an object ([WP-579](#wp-579-the-engine-from-parts)). The daemon's imports against its order go ([WP-578](#wp-578-the-daemons-own-order)). The four large classes are required work. So is sorting the tests. A failed trial leads to another design |
| Decided | "No hard limit, we should be flexible. The goal is not the limits, but the best architecture." Said of sizes, and it holds for every figure on this page |
| Decided | [The choices](#choices-decided) this page put to the user |
| The goals | "Organize the codebase along best development practices, organize files to optimize for agentic development, organize by process, organize for future modularity, and agent hooks." |
| The bound | "We're not figuring out other people's extensions at this time, just we want to organize the codebase in preparation for it at some point." |
| Decided | "SkillsMP is a good second module." It follows `notify`. It proves calls, a key, a page and a command, which `notify` cannot |
| Decided | Three more modules follow after this step: Inference Manager, model conversations and agent notes. "Yes add these." They are [under later work](#the-next-three-modules) |
| Allowed | To start over where that is better. |
| Open | The packages and their sizes |

**How to tell whether the work helped**

| Goal | What is built | How it is known |
| --- | --- | --- |
| By process | The path shows the side in the core and the file's role shows it inside a feature | No import crosses between the daemon and the clients, including through a feature |
| Good practice | One place where each process is put together, named operations between subsystems and one owner for each decision | The architecture checks catch private imports. Races, interrupted writes and restarts prove which changes must hold together |
| For agents that build | Short notes, a tool that finds, tests that name a missed edit | Measure finding the right place and test separately from completing a correct change and getting it through review |
| For modules | A clear owner for each feature, one way to join for modules and the core's own parts, and a removal trial for `notify` and SkillsMP | The full build behaves as before. The reduced build starts and passes every shared check. Only tests dedicated to the absent feature may be left out |
| For hooks | A known place for each kind of answer a hook could give | In a copy, a made-up restriction can stop a call or require approval. Every existing refusal and limit still holds |

## What is in the way today

Measured on `fb0393b`, while step 25 was being built. **The figures are taken again when it ends** ([WP-561](#wp-561-what-moves-and-proves)). The counts below and the examples of today's code refer to that earlier revision unless another is named.

**The line between the processes is not in the source.**

- The daemon's code and the clients' stand side by side in `src/`. Of 134 Python files at its root, `__init__.py` stays and 133 need sorting.
- The window and the command line import 57 of the daemon's 247 modules, in about 200 places. The window loads all 2,051 lines of `engine/own.py`. In `directory.py` alone it uses the names of notices, job states, a size limit, times and both ways of turning capabilities into records and back.
- The earlier map counted seven imports back into client code. Splitting out only the shared parts of `cli/output.py` means tracking every use of `clean` and `MARK` too.
- **Counted by `tools/sides.py` since 2027-01-02:** 224 pairs of files cross between the sides once whole files have moved, and 45 go against the daemon's order. 49 files are split, into 64 parts. A first count on paper gave about 110 crossings after whole files moved and 12 after about 19 splits. It missed work inside some files, including the daemon's use of `engine/attach.py`. Seventeen of the 57 modules had no destination at first. [WP-565](#wp-565-files-that-are-half-and-half) has one for each. WP-561 counts again by the names each side uses.

**Features meet in the same few places.**

- Four large classes often change as features are added. They are `AgentKind`, `Executor`, `Engine` and `AgentTab`. In particular, `AgentTab.__init__` has 583 lines and `AgentKind._run` has 252. The latter calls on 40 methods of its own class.
- So moving code out makes files smaller and changes little about how often features meet. How a feature joins has to change too.
- **Nothing says who owns what in them.** At `255ac989` `AgentTab` sets 178 attributes on itself. 79 of them change after it is built, and 14 methods change `error`. `AgentKind` keeps almost nothing itself. What a run knows is in the 30 attributes of `_Stretch`, and 40 of the class's 143 methods are handed all of it.

**The engine is one object in 33 pieces.** Counted at `255ac989`.

- Each family of calls is a class that `Engine` inherits, so all of them share one `self`. `own.Part` lists 46 things they may find there.
- What a family needs is not said anywhere. `RuleCalls` uses five things and `DiagramCalls` two. `SettingImportCalls` uses methods of seven other families.
- 26 of the 33 use another family's methods, 17 of them for more than sending a notice. Ten share the engine's lock and three the lock for skills.
- `Engine` in turn calls 42 of its families' methods by name, 16 of them to start one.

**The daemon's imports go in circles.** At `255ac989`, with the files placed as [below](#where-each-file-goes), 69 pairs of files go against [the order](#who-may-import-whom). A few causes account for most of them. 13 of the pairs want `engine/run.py`, which says what a kind of run is. It stands at the top, although the kinds of run below it need it. Putting whole files in the right folder clears 40. The other 29 need a split or a value handed over.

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
  modules/    removable features, each in one folder
  __init__.py  meson.build  tureen.in
```

| Side | Folders in it |
| --- | --- |
| `common/` | `protocol` what goes over the socket and how a log is read · `requests` what each kind of run is asked for, with recipes and saved agents as documents · `models` what is known of a host or a model without asking it · `tools` what is known of a tool without running it · `settings` · `text` · `words` what is said to a person · `images` · `base` |
| `daemon/` | What starts it, in the folder itself · `base` what every area may use, such as credentials and the reaper · `store` · `providers` · `chatgpt` · `library` · `skills` · `diagrams` · `tools` · `mcp` outside servers · `runs` · `agent` · `serving` Tureen as an MCP server · `engine` |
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
- **Inside the daemon** the order is `base`, `store`, `providers`, `chatgpt`, `library`, `skills`, `diagrams`, `tools`, `mcp`, `runs`, `agent`, `serving`, `engine`, lowest first. What goes against it is listed in pairs, file and file, each with its reason, until [WP-578](#wp-578-the-daemons-own-order) has taken it out. **After that the list is empty.** A pair comes back only with a permanent reason that the user has agreed to.
- **Inside one area** files may import each other in a circle where they are one thing in several files. WP-578 writes down each circle that stays and why.
- **Inside the clients** the order is `link`, `words`, `state`, `widgets`, `window`, lowest first. `cli` stands beside `widgets` and `window` and may use the first three. `search` may use `session_links` alone. Today one import goes against this, from `export` to a widget, and WP-565 takes it out. What the window and the command line both use, such as `export` and `project_giving`, is in `state` and loads no GTK. The exact lists of what a command loads stay.
- **An import inside a function counts** like any other. There are 381 pairs of Tureen's own files that only such an import joins (368 in the first count). Counting them, 147 modules can reach each other, and without them none. A new one gives its reason, such as a start that stays light or a library that may be missing.
- **Where a new file goes.** The daemon owns stores, model calls and work done for a run. Clients own the terminal, the window and attaching to the daemon, including starting it. For something both sides need, take just the shared part to `common`. Keep the narrower rules on who opens a database, starts a program or reaps it.

### What a subsystem offers

**The import order says which way a dependency may go. The owner says what another subsystem may use.** This holds for the [core](modules.md#what-stays-in-the-core) as well as for features. For example, a caller can ask the store to accept a run. The steps that take a draft and its attachments belong to the store.

- Give each subsystem named entry points for its callers. Use the existing function, type or file where it already serves. A public operation here is for other parts of Tureen. There is no promise to outside code.
- Keep the names beside the implementation. Have `test_architecture` and the report read the same declarations without loading the application. Check production imports against the files, names and callers allowed. Cover local imports, aliases and access through an imported module. Flag uncertain references for review. Check operations handed over at startup in the wiring and in tests of the parts on their own.
- Keep `common` for values and rules both sides need. Give each service in `daemon/base` a named job and callers. Startup makes and connects the parts. Decisions about a run stay with the parts themselves. Giving a part access to the whole engine through callbacks breaks the same rule as handing over the engine.

### How each process is put together

The launcher chooses a process before loading any of its parts. The code for making and joining those parts stands in `daemon/runtime.py`, the window's start and the command's start. A part that uses three things in a larger object is given those three things.

**The engine, the loop, the executor and the agent's tab are put together in the same way.** A part is an object with one job. It names what it needs where it is made, and it owns the state that only it changes. It is never handed the whole object it came from, and no part is joined on by inheriting a class to reach its fields. What several parts use, such as sending a notice or starting a job, is a service handed to each of them.

### When several parts must agree

**One part owns the order of an operation from start to finish.** Each participant still owns its own state. Keep the order readable in the function that coordinates it. For each operation crossing owners where failure could leave partial work, record the following beside its tests.

| Question | What to name |
| --- | --- |
| Who decides? | The entry point, the part coordinating it and the checks each participant must repeat before accepting work |
| What must happen together? | The transaction and its owner, the locks in the order taken and released, and where a wait or a callback is safe |
| When has it happened? | The durable record or other evidence of acceptance, when others may be told and when outside work can begin |
| What if it stops? | What rolls back, what needs cleanup, what restart reads and how a repeated request or a lost reply is recognised |

Apply this first to two operations already in step 25. Compare with the final tree before moving them.

- **Starting a run.** At `58c49295`, `Engine._start` registers a run before storing it so a cancellation can reach it. `RunDatabase.start_run` in `run_store.py` claims the task where applicable, records the run and its first changes, transfers attachments and consumes the matching draft revision in one transaction. Trace a failed write and a cancellation between commit and enqueue. Keep a newer draft. **The same job writes the session's settings and its move to history after that commit,** each in a transaction of its own. Trace a failure of either, which today would forget a run that is stored ([the fault](step-25.md#a-run-that-was-stored-and-then-forgotten), to be mended in step 25).
- **Sending [plan comments](step-25.md#wp-471-the-editor-and-comments).** At the same revision `send_plan_comments` marks the comments and hands the message to a working run. Only the message in the run's log proves the agent read it. Trace refusal, a run ending before it reads the message and a restart after the log was written but before cleanup. Keep comments pending during delivery. Offer them again if the run ends without reading them.

**Try the next two designs on paper before settling [WP-573](#wp-573-the-engines-parts).** Mark the entry points on the proposed parts and walk the failures through them. Leave all new behaviour, records and interfaces to their own steps.

| Future change | What the design must explain |
| --- | --- |
| [A worktree, WP-491](step-26.md#wp-491-a-session-in-a-worktree) | Two windows want one task. The run, task and names are reserved together. Git works later, outside that transaction. Who rechecks the task after waiting and after setup? Who reconciles a worktree left by a crash? |
| [A queued message, WP-511](step-27.md#wp-511-message-queuing-in-chats-and-agents) | Two windows try to advance after compact. Recheck the item, holds, project work and permissions. Who accepts the item, transfers attachments and records the run against the message ID in one transaction? How does a lost reply avoid a second start? |

**The order of locks is checked as well as written down.** In the tests each lock named in these tables records what its thread already holds as it is taken. Two locks taken in one order here and in the other order there fail the suite with both places named, also when nothing hung that time. The check is in the tests alone and changes nothing in the application. [WP-579](#wp-579-the-engine-from-parts) brings it in.

If two parts must each know the other's private steps, revisit who coordinates the operation. Keep each decision in one place. These exercises require no general workflow framework.

### Modules

Use the [three outcomes in the feature inventory](modules.md#how-they-were-judged). A **core subsystem** owns a rule or service others depend on. A **self-contained feature folder** groups code within each relevant process behind named entry points. It can stay that way permanently. A **removable module** also passes [WP-569](#wp-569-two-features-as-modules) with its folder taken out of a copy of the source.

**All modules here are Tureen's own, built and shipped with it.** There is no switch in the application. Only `notify` and SkillsMP are tried in this step. Keep the same process and import rules in every arrangement.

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
- **A module's tests stay in `tests/`** with normal discovery and CI jobs. Its notes name dedicated tests and shared checks separately. A test that covers other features still runs when this one is absent.
- **The start of each process collects the declarations it needs** and gives them to the parts that use them. Neither `common` nor the parts themselves import the lists. Check for duplicate names and preserve the order of tools, switches and commands. Keep imports and settings that must stay light apart from handlers and schemas.
- **Tureen decides who may do what.** The daemon still checks caller, policy, folders and approval and keeps the log. A tool with no outside-client declaration cannot be offered to one. The test for a missing declaration names the tool.
- **Database history belongs to the core.** A feature may own access to its data. Its absence must never affect the migration sequence, the target version or the ability to run past upgrades. [Agent notes will test this later](modules.md#database-history). Step 29 adds no migration.
- **Add a shared interface only where a second feature needs the same thing.** `notify` comes first, with a tool, a setting and a line in the timeline. SkillsMP follows, with calls, a key, a page and a command. The GNOME tools of step 28 are a paper test.

**How a module adds an engine call**

Today it cannot. `Engine` inherits each of its 33 classes of calls by name, and `SkillsMPCalls` is started and stopped by name as well. `EngineClient` has a method for every call. So taking SkillsMP away would mean changing both classes. **A module's calls join in the same form as the core's own.**

| Part | How it is |
| --- | --- |
| **In the daemon** | A family of calls is an object that `runtime` gives to the engine. It is handed what it needs: checked values in and out, notices, the writer, and the stores or keys it names. It may have a `stop`, which the engine calls as it ends |
| **Its declaration** | The same form as for every other family ([WP-566](#wp-566-calls-the-trial)), served by the same route and under the same access rules |
| **In the clients** | Hand-written typed functions in `link.py` take the client and use a public operation for registered calls. It retains the deadline and error handling of `EngineClient._call`. Give the in-process tests the same interface and verify that the socket tests use the wire |
| **The core's own families** | The same. [WP-579](#wp-579-the-engine-from-parts) makes each of them an object. Their typed functions stay methods of `EngineClient`, which holds the protocol in one typed place and no state of theirs |

`SkillsMPCalls` is tried first. It has a lock and state of its own, and needs of the engine only the keys and the checking of values. `JobCalls` is tried with it, since four other families start jobs through it and it has to be stopped too. If the form fails, the next one is drawn up from what failed. Step 28's calls use the form that holds.

[The architecture page](../architecture.md#settings) keeps third-party extensions out of the app and names MCP as the way in. This step adds no runtime discovery, loading of other people's code or public interface for extensions.

### The points of a run

**Where a hook's answer would go**

| A hook would | Its place | What is there today |
| --- | --- | --- |
| Refuse a tool call, or have it asked about | One more fact for `policy.check`, gathered before the lock | The existing facts in `policy.Call` give one of four results, `Refuse`, `Limit`, `Ask` or `Allow` |
| Hold back the end of a run | One decision before a run completes | A recipe's check, in two methods of its loop |
| Add words to a request | Where a request is built, once for each fresh one | Several contributions whose rules differ. The map below comes first |
| Be told | The log and `events/subscribe` | All of it |

**A hook can only make the ordinary decision stricter.** In the trial, gather the fact outside the lock beside `Executor._before_checks`, including for tools with no preparation of their own. Inside `policy.check` work out the ordinary verdict first. An immediate return of `Ask` just after the deny rules would skip the planning restrictions and limits that follow.

| Ordinary verdict | Hook asks for approval | Hook refuses |
| --- | --- | --- |
| `Refuse` | Keep the refusal and reason | Keep the refusal and reason |
| `Limit` | Keep the limit and its handling | Keep the limit. Recheck the restriction if the limit is raised |
| `Ask` | Keep the existing question, restrictions and eligible answerers | Refuse |
| `Allow` | Require approval through the existing path. Refuse if nobody can approve. Preserve any restrictions on what may run | Refuse |

With no extra restriction the original verdict stands. Apply the same rule on the first check, when the tool confirms its risk and when a waiting call resumes. An answer to a question cannot lift a later refusal or limit. Keep the ordinary rules for reservations and partial results. A later hooks plan must decide when to obtain a fresh answer and what, if anything, to keep across restart.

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
| **A reason to look at size** | Flag new or growing files over 40,000 characters and functions over 100 lines for review. Neither figure is a limit, and no check fails on one. Keep a decision and the state it protects together. Give the reason in the review when keeping a long piece whole |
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

### Finishing a change

**Can a fresh builder finish the work correctly?** In WP-561 write three short briefs, their acceptance tests and the review questions, and two sister briefs for the call and the tool. In [WP-576](#wp-576-what-came-of-it) try each on the pinned step 25 tree and the finished tree. Use disposable copies. Nothing from the patches ships.

| Brief | What the independent checks must catch |
| --- | --- |
| Add an ordinary call to an existing family | The wrong access, a wrong wire name or a client that passes only in process |
| Add a tool using existing facilities | A missing registration, a wrong position in a list or an outside caller able to use it against the rule |
| Repair a fault in cancellation between storing a run and putting it on the queue | Seed the same observable failure on each tree. First prove the check passes on the clean copy and fails with the fault. A cancelled run must stay cancelled and never begin work |

Use the same briefs, model, agent settings, budget and review criteria on both trees. Give each builder the guidance and repository tools that ship with that tree. Use fresh sessions, alternate the order of the trees and repeat each task three times per tree. Keep the independent checks with the reviewer. Adapt paths and test setup through the map. Keep the expected behaviour fixed.

For each task record time and context up to the first patch that passes both the relevant suite and independent checks. Count wrong edits, unrelated files touched, failed checks and review corrections. Record time to approval. Show the number of accepted patches out of all attempts beside the medians for successful ones. Report unfinished attempts and missing measurements explicitly. Treat three runs as a check for recurring problems.

**Try sister tasks earlier, while the design can still change.** At the [second stop](#stop-and-look) give fresh builders another ordinary call and another tool of the same kind, three attempts each on the tree as it stands then. Use the same checks and measures. What goes wrong more than once is a fault of the form that WP-566 to WP-569 made, and it is put right before WP-570. Keep these attempts out of the comparison in WP-576, and keep its three briefs unseen until then, so that the tree is not shaped to fit them.

## The architecture report

Keep a short report after step 29. [WP-561](#wp-561-what-moves-and-proves) gives `tools/sides.py` a repeatable comparison of two revisions using the path map. Start with the pinned step 25 tree. At each [stop](#stop-and-look) and at WP-576 review what changed. Keep the command and a worked example in the root notes. **Every step built after this one makes the report as it closes. The first are the rest of [25](step-25.md#wp-474-the-pages-and-the-last-checks), then [26](step-26.md#wp-496-the-command-the-pages-and-the-last-checks), [27](step-27.md#wp-507-the-pages-and-the-last-checks) and [28](step-28.md#wp-539-setup-instructions-and-release-checks),** and the last package of each says so. Compare with the last commit of the step built before, and inspect the differences when changing a boundary. [The lead's prompt](lead-prompt.md#the-pages) asks for it as each step closes, so that it does not depend on anyone's memory.

| Look for | Evidence |
| --- | --- |
| New dependencies | List the caller, subsystem and entry point for added or removed imports, including local ones. Show cycles and exceptions with their reasons. Include the callers of `common` and `daemon/base` |
| Responsibilities collecting in one place | From the wiring and ownership tables, name the decisions, state changes and callers gained by a class or service. Check for callbacks that recreate a dependency the import count lost |
| A change spreading | For comparable feature changes record the unrelated areas touched and the places edited by hand for a call or tool. Follow moves and omit purely mechanical commits |

Generate the import comparison. For ownership and edits, cite the reviewed changes and name anything the tool cannot establish. Keep the findings with the step's review. Counts prompt investigation. Forbidden dependencies and broken behaviour still fail their checks.

## How it is built

**Rules for every package**

1. **Nothing that is stored, sent or shown changes.** No migration, new string, changed model request, answer or event. A fault found on the way is mended in a commit of its own and entered in the [list of accepted differences](#wp-560-runs-recorded-first). No package enters a difference for its own convenience.
2. **Separate mechanical moves from changing dependencies.** A move commit says so and includes the path changes needed to build and test it. Give splits that change bindings, callers or ownership a separate review.
3. **What is replaced goes.** No forwarding names or switches between implementations. Keep the names by which tests and other widgets reach the agent's tab.
4. **Decide at the end of each trial, by the quality of the design.** [Its pass marks](#what-each-trial-must-show) are written down before it starts. Record what got simpler, what still has to be changed by hand and which tests prove it. **When a trial fails, take it back, write down what made it fail and draw up another design from that.** Today's arrangement stays only where it is the better design, with the reason written down. Time is never that reason. If a second design fails too, bring both to the user before a third. Never leave two ways of doing one thing side by side at the end of a package, except where the next package named here removes the older one.
5. **Generalise only what two real features need.** A shared interface with one user is taken out again.
6. **A part is finished when it can be understood alone.** Name its job, what it offers, what it is handed and the owner of each state change. Use [named entry points](#what-a-subsystem-offers) and identify [who coordinates shared work](#when-several-parts-must-agree). A part that is handed the whole engine, loop, executor or tab, or that reaches into another part's state, is not finished.
7. **Leave the notes and path map right.** Check catalogues after extractions too. Only source references may change.
8. **Keep the old assertions.** Compare the tests discovered, run and skipped, and the files their checks cover, through the path map. Explain every change beyond paths. Keep fresh tests for the ways a move can go wrong.
9. **One package at a time.** Start when the first part of step 25 is merged, with no other step in the tree.

### Where this step departs from the lead's prompt

[The lead's prompt](lead-prompt.md) and the README's rules hold, except for these. They are for step 29 alone.

- **A trial may be designed again.** Where a trial misses its marks the lead draws up another design for it, by rule 4, says so and goes on. After a second miss it stops and asks. This covers the form of a part, a declaration or an interface. It does not cover [the choices decided](#choices-decided), the tree, the order of imports, which packages are built, or anything stored, sent or shown.
- **Figures on this page are expected to have moved.** They were counted while step 25 was being built. WP-561 puts them and the map right, and that is no reason to stop. A difference that would change a decision is.
- **A package may be several commits.** A move, made by the script with the paths it needs, is one. A change of bindings, callers or owners is another. A fault of today's that is mended is a third, entered in the [accepted differences](#wp-560-runs-recorded-first). Each builds and starts by itself, and its first line begins with the package and says which it is, as in `wp-563: move the daemon's files`. The next commit lists the moves in `.git-blame-ignore-revs`.
- **The proof is that nothing changed.** Before each commit compare with the recordings of WP-560, install into an empty folder and start each process, which [`tools/install-check.sh`](tools/README.md) does in the sandbox with a bus of its own. After a move `touching_tests.py` may name nearly every test. Then run `test_architecture`, `test_window_imports`, `test_cli` and `test_i18n`, and leave the rest to CI. **The next package begins when CI is green on this one.**
- **A move is reviewed by what the tools say of it.** The reviewer gets the map, the output of `moved.py` and the changed bindings in place of a diff of thousands of lines that only moved. A change is reviewed by its diff as always.
- **Trials run in copies.** A copy is made from a commit with `git archive`, under `/var/tmp/tureen-step29/copies/`, with a build folder and a made-up data folder of its own. There is one at a time. Look at `df` first and leave 2 GB free. When the result is on this page, delete that one folder by its exact path. The main tree holds no trial but the one being built to stay.
- **Builders in a trial are `tureen-builder`,** one at a time, each new, in the copy alone. The prompt gives the task as any brief would and the path of the copy. It does not say what is measured, and names neither this page nor the folder where the answers and checks lie. Their descriptions begin `Build wp-561 trial`, with the package's number and the attempt's, so that [`session_report.py`](tools/session_report.py) finds them. Keep each result, good or bad.
- **No model provider is called.** Every run is recorded against the scripted host.
- **A new string a person sees, a migration, or a change of a request, an answer or an event** means that something is wrong with the package, unless it is a mended fault in the list of accepted differences. Stop and say so.

### What each trial must show

**The marks stand here before a trial starts.** Write today's figure beside a mark first, where there is one. When the trial ends, add what came of it and the revision under this table.

- **What must stay the same is strict.** The recordings of [WP-560](#wp-560-runs-recorded-first) agree, and no refusal, limit or access changes. One miss fails the trial.
- **A count is a guide.** A design that misses one and is still the better design goes to the user with the reason. A mark is never changed quietly after the result is known.

| Trial | What it tells | Pass marks besides the recordings |
| --- | --- | --- |
| **Moving files,** in a copy. [WP-561](#wp-561-what-moves-and-proves) | Whether the tools can be trusted with the whole tree | A second pass changes nothing. A planted collision and a planted import each fail with both files named. Every process starts from an empty install. No check covers fewer files. Each edit made by hand is taken into the script or explained |
| **Finding the place.** WP-561 and the first stop | Whether the notes, the folders or both help | 15 runs at each of three stages. At the last, 14 of 15 name an accepted file and the right test, and the median context up to the first correct answer is a third lower than on the original tree. A smaller difference counts as none, since 15 runs cannot show it. A miss changes the notes and the areas before WP-580 |
| **Using a subsystem.** [WP-581](#wp-581-entry-points) | Whether a dependency can go the right way and still break a boundary | Every name used across areas is in one of the three piles, with its owner's reason. What is to be replaced or removed is gone. No entry point is there only because it was used before. The public operation works. A planted use of a name that is not offered fails and names the caller, target and offending name, whether the name looks private or not |
| **Declaring a call.** [WP-566](#wp-566-calls-the-trial) | Whether a call can be said in one place | An ordinary call needs 5 edits by hand in place of 11. Broken access fails a test, and so does a broken filtered reply. The server sees the right name for every call in socket mode |
| **A family as an object.** WP-566 | Whether a family works without the engine | `Engine` and `EngineClient` name SkillsMP nowhere. Neither family is handed the engine. No method is added to `Engine` for a call. All four families that start jobs do so through the service. An end with work pending goes as before |
| **Declaring a tool.** [WP-568](#wp-568-tools-that-declare-themselves) | Whether a tool can say itself what others must know | The survey first writes down today's edits for a tool that uses existing facilities. Afterwards it needs its own file, its words, its registration, the catalogues and the independent tests. It needs none in the presets, the executor, the cards, the command line or saved agents. Every ordered list of tools agrees |
| **`notify` as a module.** [WP-569](#wp-569-two-features-as-modules) | Whether a feature can be taken out | Without its folder, the tests that are missing are exactly those named beforehand, and everything else passes. A registration left out on purpose fails. Another tool that uses the same services needs no edit in an unrelated core method |
| **SkillsMP as a module.** WP-569 | The same for calls, a key, a page and a command | The marks of `notify`. The page is handed callbacks and never the skill manager. No general framework is made for one page |
| **The first part of the loop.** [WP-570](#wp-570-the-loops-parts) | Whether what a run knows can be divided | The room for a plan note is worked out from named values, and tested with no loop, application or stretch |
| **A hook's restriction,** in a copy. [WP-571](#wp-571-the-course-of-a-run-and-its-points) | Whether a hook can only ever tighten | Every row of [the verdict table](#the-points-of-a-run) holds with no restriction, a request for approval and a refusal, on the first check, after the risk changes and on resume. Another agent goes on during a wait of ten seconds. A permitted call runs once, a refused one never |
| **One decision for the end of a run.** WP-571 | Whether a recipe's two endings are one thing | One decision serves both. What differs, such as the retries, stays with who asks. Waiting and a restart can still be followed in `_run` |
| **One list for what goes into a request.** WP-571 | Whether contributions share rules | At least two have the same order and rules. On paper, the date of [WP-510](step-27.md#wp-510-date-time-and-working-environment-in-chats-and-agents) is added once to a fresh request and kept on a retry |
| **The recipe rows.** [WP-574](#wp-574-the-agents-tab) | Whether the tab can be put together from parts | The rows are not handed the tab. Each attribute they change is changed nowhere else. Focus order and layout pictures agree. The branch row of [WP-481](step-26.md#wp-481-the-repositorys-changes), on paper, touches its own file and the tab's list of parts |
| **The patterns again.** [WP-582](#wp-582-the-sub-agents) to [WP-584](#wp-584-the-chats-tab) | Whether the loop's and the tab's patterns hold for parts they were not made for | No part is handed the whole object it came from, and each attribute that changes has one owner. A new kind of row touches its own file and one list. A single response's tab loads nothing of a chat's. Where a pattern had to be bent, what was changed is taken back to WP-570 or WP-574 too |
| **[Finishing a change](#finishing-a-change).** The second stop and WP-576 | Whether easier navigation leads to better implementation | At the stop, no fault comes back in two of three attempts at one task. In WP-576, compare each brief separately. Look for at least as many correct completions, lower median context to a passing change and no increase in review corrections. Investigate regressions before closing. Report mixed results as such |

**What a miss means.** The two trials for WP-566, the one for WP-568, the loop's first part and the recipe rows are about the form, so a miss leads to another design. A module may end as a feature folder. The last two of WP-571 are kept only if they pass. The hook's restriction ships nothing, and a row that fails is left for the later hooks plan to solve.

**Who reviews.** WP-560 has a fresh reviewer though it is an M, since every later package is compared with what it records: the question is which change of behaviour its runs would not notice. Send WP-566 to WP-569, WP-571, WP-572, WP-579 and the parts of WP-573 that touch answers to `tureen-reviewer-sensitive`. The same goes for what WP-582 changes of waiting, answers and shared limits. Include any split in WP-561 to WP-565, WP-577, WP-578 or WP-581 that changes how the caller, grants or approvals are checked, and the hand-overs to the executor in WP-578.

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
| [WP-578](#wp-578-the-daemons-own-order) | The daemon's imports in one order, and the operations the model tools share | L, in two halves |
| [WP-581](#wp-581-entry-points) | What each part of the core offers the others, sorted by its owner and checked | L, in two halves |
| | **[Stop and look, the first](#stop-and-look)** | |
| [WP-580](#wp-580-what-the-tests-share) | Helpers out of the test files, before the packages that read the most tests | L, in two halves |
| | **Declared once, by what it belongs to** | |
| [WP-566](#wp-566-calls-the-trial) | A few small families of calls declared beside their work, two of them as objects | L, in two halves |
| [WP-567](#wp-567-calls-the-rest) | The other families, declared in the same form | L, in two halves |
| [WP-579](#wp-579-the-engine-from-parts) | Every family an object that the engine is given | L, in two halves |
| [WP-568](#wp-568-tools-that-declare-themselves) | What others must know of a tool comes from the tool | L, in two halves |
| [WP-569](#wp-569-two-features-as-modules) | `notify` as a module, then SkillsMP | M, then sized after WP-566 |
| | **[Stop and look, the second](#stop-and-look)** | |
| | **The course of a run** | |
| [WP-570](#wp-570-the-loops-parts) | Plans, compact, models and skills out of `AgentKind` | L, in two halves |
| [WP-571](#wp-571-the-course-of-a-run-and-its-points) | Map the course of a run, try a hook's refusal in a copy and one decision for the end of a run | M, review before more |
| | **[Stop and look, the third](#stop-and-look)** | |
| [WP-572](#wp-572-the-executors-parts) | Asking, running and going on, each a file | L, in two halves |
| [WP-573](#wp-573-the-engines-parts) | The rest of the engine, with one owner for each operation across parts | L, in two halves |
| [WP-574](#wp-574-the-agents-tab) | The tab put together from parts | L, in two halves |
| | **The same patterns in three more files** | |
| [WP-582](#wp-582-the-sub-agents) | The sub-agents: their tools, the child's own context and the keeping of them | L, in two halves |
| [WP-583](#wp-583-the-timeline) | The timeline: its rows by kind, its reading and the list itself | L, in two halves |
| [WP-584](#wp-584-the-chats-tab) | The chat's tab from parts, and a tab of its own for single responses | L, in two halves |
| | **The close** | |
| [WP-575](#wp-575-the-tests) | The tests in folders, by what they load | M |
| [WP-576](#wp-576-what-came-of-it) | Three changes by builders on both trees, the architecture report and the handoff | L, in two halves |

**What depends on what.** All the packages are built, in this order.

- The three sides come first, WP-577 included, then the daemon's order and the entry points. Every later package then hands over values along an order that holds.
- WP-566 settles two forms, how a call is declared and how a family is held. WP-567 and WP-579 take them to the other families. Each family is changed twice on purpose, so that a changed declaration and a changed owner are never in one diff.
- `notify` needs the tool declarations of WP-568. SkillsMP as a module needs its calls as an object and the services WP-579 gives the families.
- WP-572 to WP-574 follow the map that WP-571 makes of a run. WP-573 needs the families gone from `Engine`.
- WP-582 follows the loop's pattern, and WP-584 the tab's. WP-583 comes between them, since both tabs draw with the timeline.
- If a trial is being designed again, a later package that does not rest on it may go first, within the same run.

### The six runs

The step is built in six runs, each by a new session of the lead. Each ends with [`handoff.md`](handoff.md) written, CI green, nothing running and no copy left.

| Run | Packages, in this order | What the user reads at its end |
| --- | --- | --- |
| 1 | WP-560, WP-561 | The map of every file, the rehearsal, the first architecture report and the first two rounds of the navigation tasks. Everything after it rests on these |
| 2 | WP-562, 563, 564, 565, 577, 578, 581 | [The first stop](#stop-and-look) |
| 3 | WP-580, 566, 567, 579, 568, 569 | The second stop |
| 4 | WP-570, 571 | The third stop |
| 5 | WP-572, 573, 574 | The parts of the executor, the engine and the agent's tab, and **the detailed plan of WP-582 to WP-584,** which the lead writes here from what the patterns became |
| 6 | WP-582, 583, 584, 575, 576 | The results, the last architecture report and the handoff to what comes next |

**Before run 1,** three things:

1. [The first part of step 25](step-25.md#the-packages), through WP-473 and WP-474a, is merged with CI green on both architectures.
2. [The fault in starting a run](step-25.md#a-run-that-was-stored-and-then-forgotten) is mended (`7fe3965`), and so is what [two late reviews](step-25.md#wp-471-the-editor-and-comments) found in how a plan's comments are sent. WP-560 pins the tree after those mends.
3. The README says how the code is written: "How Tureen is made", added on 2027-01-01, is in the merge.

**What comes after this step** is the rest of step 25, which is WP-476, WP-475, WP-516 and WP-474b, and then step 26, whose plan needs WP-476.

### WP-560. Runs recorded first

Pin the last green commit of step 25's first part. Use a scripted host, fixed time, ids, locale and inputs. Build a data folder with made-up content, including a saved agent, a recipe, a draft and an open approval. Start each comparison from a fresh copy.

- Run an ordinary chat and agent, a session plan, a project's plan with news, a compact, a refusal for excess context followed by a retry, a sub-agent, a recipe check that waits and a round of several calls with one approval. Include a stop, a restart and a preview that must write nothing.
- Capture the ordered requests as the host receives them, including tools, settings, cache inputs and keys. Compare answers, questions, effects and logged events. Fix callback order for the scripted runs. In separate races check the required order within each run, links and ownership while allowing independent work to interleave.
- Try both a restart on the same version and resuming a question left open by step 25. Count actual executions as well as answers in the log.
- Pin the [run start and plan comment cases](#when-several-parts-must-agree) from `test_engine` and `test_project_plan_comments`. Hold the writer or the worker at the relevant step to reproduce each race. Compare stored rows, files, notices and actual work after failure or restart. Add missing cases before the split. One of them is a write that fails after the run is committed and before the job ends. Record it on the tree where step 25 has mended it. If that has not been done, mend it first and enter it in the list of accepted differences.
- Record the tests selected by each runner, the source files their checks cover, startup imports by process and the installed files. Keep the original alongside the map as it changes.

**The list of accepted differences** begins empty and is kept beside the recordings. Faults in Tureen are still mended while the step is built. Each one that changes a recorded request, answer or event is entered with its commit and what it changes, and the recording is made again on the pinned commit with that mend alone. Whatever else differs is a fault of the package at hand.

**Done when** two recordings on the pinned commit agree and changing one word in a tool description gives a readable difference. Compare every later package with the newest recording.

**Built in two parts,** since the recorder stands by itself: part a is the recorder and its runs, part b the failure cases, what the engine answers to calls that change nothing, and the inventory.

**As built, part a (WP-560a, 2027-01-02, `4b7dc287`).** The pinned source is that of `ed37dfff`. Read by the lead and afresh by `tureen-reviewer`.

- **Where:** `tests/recorded/` in Tureen's repository, and `tools/recorded.sh compare`, which records the tree it stands in and compares it with the kept recording in about 75 seconds. It is no test of the suite. Its README says what it would not notice, and `labels.py` holds the one table of what is replaced.
- **30 scenes.** All the plan names, and besides: each kind of run, the saved agent and both recipes, an outside server, OpenRouter for its prices, nearly every tool, a data folder made from nothing, and a change and a removal of each thing a person keeps. 94 different calls are made, and every table is written but one that only an old upgrade writes.
- **The engine is a real daemon** in a process of its own, and the host a real HTTP server on this computer that Tureen's own transport reaches. Everything that reaches into Tureen is in one file, `reach.py`, which each move mends.
- **The review found much of weight,** all of it in what the scenes did not reach: a person's comment that no run ever read, a project's plan told of only in its short form, the end of a stream recorded nowhere, what an outside server is sent, and no call that sets Tureen up. The builder found one more in its own first round: the daemon's log was never written, so "no warnings" had meant nothing. All sixteen points were mended, and each scene's recording was then read for the one thing that shows it reached what it is for.
- **The module's name is left out of the log's lines** that are compared, since a move changes it ([open point 46](open-points.md)).
- **Settled:** the recording is 1.96 MB and not 1.5, for the scenes the review asked for. An accepted difference is recorded on the commit that ends WP-560 and not on `ed37dfff`, which has no recorder.
- **Not recorded:** a command that runs contained (the build sandbox has no namespaces to give), a notification that is really sent, SkillsMP and GitHub, the hosts of other kinds, Tureen as an MCP server (part b has its lists of tools), and the window.

**As built, part b (WP-560b, 2027-01-02, `af25d02e`).** This commit is **the base:** a mend's recording is made on it. Read by the lead and afresh by `tureen-reviewer`.

- **`tools/recorded.sh compare`** now compares the runs, the answers and the inventory in just under three minutes, or one of them by its name. `--map FILE` turns the old recording by a map of moved files first.
- **The failure cases** are in `tests/recorded/cases.md`, with the four questions of [the table](#when-several-parts-must-agree) answered for both operations. `recorded.sh cases` runs the 40 tests it names. Eight were missing and are written. **WP-579 and WP-573 answer the four questions anew** for what they move.
- **Two small faults in starting a run were found there and left,** with the tests that show them: [open point 49](open-points.md). A third, on uploads, is [point 50](open-points.md). None changes a recording today.
- **What the engine answers:** every call the daemon knows, asked by a window, a person's command and an agent's command. What each call does is said by hand, so that a wrong access is seen. 40 forms that are refused inside a call are a list by hand too. 25 of 216 calls have an answer in no recording, each named in the README with its reason.
- **The inventory:** the tests each runner selects and what CI made of them on `ed37dfff` (13,571 ran in the Flatpak and 89 were skipped; 10,806 and 30 in the core jobs), what each check of the source reads, lists and goes by, what nine kinds of start load, the installed files with their modes and what the resource bundle holds.
- **The review found four things of weight,** each a kind of change that would have passed without a word: a start divided into two transactions, a refusal decided inside a call, a check that finds nothing any more after a move and passes, and an icon missing from the bundle. All ten points were mended and proved by planting each.
- **A test, a file or a member of a list that a package adds** is a difference in the inventory. The package names it, and it has no entry in the accepted differences.

### WP-561. What moves and proves

**First make the map and the checks.**

- `tools/sides.py` repeats the inventory, including step 25's new files, local imports and names used across sides. Assign every source a destination. For mixed files name the parts, their consumers and the file that keeps the rest. Reject two files with one destination, a missing source or a name bound to the wrong import. Start with [the first sort](#where-each-file-goes).
- Make the first [architecture report](#the-architecture-report). Map the names used between core subsystems, with who uses each. WP-581 sorts them. Verify the comparison on a pure move and a planted new dependency.
- For `notify` and SkillsMP record [dependencies beyond imports](modules.md#dependencies-beyond-imports) on the same revision. Include identifiers, registration, policy, data, startup and shutdown, build entries and shared tests. Track them through the moves. The other candidates wait for their own trials.
- Run `test_architecture` on today's files using their proposed sides. Record existing exceptions as exact pairs with a reason and the package that removes each one, crossings between the sides and imports against the daemon's order alike. Translate pairs on moves. Reject new and stale exceptions, including imports inside functions. Keep the rules on specific operations as well.
- `tools/move_modules.py` updates imports, module names used as strings, Meson, `po/POTFILES.in`, catalogue references, `pyproject.toml` and CI from the map. Print unresolved uses. Split Meson's list by folder in its own commit. Check installed destinations and build stamp inputs.
- `tools/moved.py` compares functions by text. Report ambiguous matches, changed bindings, imports including aliases, defaults, decorators and constants for review. Test it on both a changed body and an unchanged one using a changed constant. WP-560 checks behaviour.
- Run the [five navigation tasks](#a-tree-an-agent-can-work-in) on the original tree. Then add `tools/where.py`, the root notes and the notes of three folders that stay together, such as `agent`, `tools` and `skills`, and run them again. Nothing has moved yet.
- Set aside the [three implementation briefs](#finishing-a-change) and their independent checks for WP-576. Use different tasks from the navigation exercise and the examples given to builders.
- **Make the lead's own scripts ready before anything moves.** They are in [`tools/`](tools/README.md) beside this page and know today's folders. Go through `touching_tests.py`, `package-checks.sh`, `core-loads.sh`, `annotations.py`, `run-tests.sh`, `run-x11.sh`, `capture_agent.py`, `spread.py` and `real/`. `touching_tests.py` has to know a moved file by the map, so that a pure move names no test for its own sake and a changed function still names all of its tests. Try both in the rehearsal, with one function changed in a moved file. The commits in `docs/` are the user's.
- **The notes are public and show that agents build Tureen.** The README says so itself since 2027-01-01, under "How Tureen is made".
- Have a builder open a file in one of those folders with Read and another through the shell, and look each time whether the notes reached it. Settle from that what a brief has to say.

**Then rehearse in a copy.** Move `engine/names.py` whole. Separately split the socket names and `check_path` with its limit from `engine/server.py` for the connection, attachment and MCP bridge. Try the real imports from both sides. Install into an empty folder, start the daemon, attach a command and start the bridge. Check a too-long socket path too. Compare the affected tests, imports, installed files and recordings. Record the hand edits and time.

**As built, part a (WP-561a, 2027-01-02, `b838f646`).** Read by the lead and afresh by `tureen-reviewer`. The package is built in three parts: a the map and its checks, b what moves files and the rehearsal, c the notes.

- **The map is `tools/sides-map.txt`,** 560 files with a new place out of 563, and for the 49 that two sides use each part by name, with who uses it and the package that splits it. **The order and its exceptions are `tools/sides-rules.txt`:** 270 pairs, each group with its reason and the package that ends it (WP-563: 2, WP-565: 217, WP-577: 18, WP-578: 33). **From here on these two files say where a file goes,** and the tables on this page are how it was first thought.
- **`tools/sides.py check`** runs in `test_architecture`. Besides what this page asks, a name may cross through an excepted pair only if the map gives it to that side. So nothing new slips in beside what is known.
- **The [first report](reports/architecture-ed37dfff.md)** is for `ed37dfff`, and the [ties of `notify` and SkillsMP](reports/ties-ed37dfff.md) are beside it, with what they say otherwise than this page and `modules.md`.
- **Where the map departs from the sort below.** Each line says so with its reason. Placed by who uses them: `agent/owner` and `engine/peer` in `daemon/base`, `tools/paths` there too, `agent/diagram_faults` in `daemon/diagrams`, `image_convert` in `daemon/runs`, `agent/saving`, `diagrams/agentflow` and `mcp_import` in `clients/state`. Whole instead of divided: `agent/recipe`, `skills/words`, `tools/commands`. Divided instead of whole: `tools/types`, `tools/host_search`, `knowledge`, `diagrams/settings`. The dialogs of `export` go to `clients/widgets/parts`, since widgets use them and stand below the window.
- **Names that would say nothing in their new folder are changed:** `daemon/main`, `daemon/mcp/outside_tools`, `common/words/skill_words`, and in `common/requests` `agent_request`, `agent_presets`, `agent_laying` and `saved_agent`.
- **Not in any check of the map:** that `common` has no GTK, database, host or process. `test_architecture`'s own lists hold that, and WP-562 turns them with the files. A file missing from a folder that the map names whole is found by the inventory and Meson.

**Decide before WP-562.** A second pass of the move script changes nothing. A planted collision and a forbidden local import each fail with both files named. The new locations work from the install and no check lost a file. The lead's scripts give the right answer for a moved file and for a changed one. If any of these fail, fix the map or method and repeat in the copy. Bring back the tools and findings. The actual moves follow in order.

### WP-562. What both know

Move whole files that both sides need, including the launcher choices in `cli/names.py`. Read the dependencies of each. Where one side needs only a few names, leave the file for WP-565 or WP-577. Keep the exceptions for the remaining splits visible.

Move the schema package with its two JSON files, licence and provenance. Update the paths in `THIRD-PARTY-NOTICES`, `settings_file.py` and `test_engine_records`. Exercise both settings and event validation from an empty install here and again when the reader moves. Check that a client still avoids loading validators at startup.

**Done when** the installation and recordings agree with WP-560 through the map, and every remaining crossing involving `common` has an owner and a split in WP-565 or WP-577.

### WP-563. The daemon

Move what remains of `agent`, `chatgpt`, `diagrams`, `engine`, `library`, `mcp`, `providers`, `runs`, `skills`, `store` and `tools` under `daemon/`, with what starts it. Keep `app_context.py` beside `runtime.py`. Put mixed files on the side that keeps the main part. Keep the reaper's responsibilities and tests intact.

**Put whole files straight into the area they belong to,** as [the sort](#where-each-file-goes) says. `engine/run.py` goes to `daemon/runs`, `engine/reaper.py` and `credentials.py` to `daemon/base`, the five tool files that speak to an outside server to `daemon/mcp`, and the five files with which Tureen is a server itself to `daemon/serving`. Together with `plan_sections.py` and `agent/owner.py`, which WP-562 takes to `common`, this clears 40 of the 69 pairs against the order without a changed line beyond imports.

In a separate change take the wiring for tests that use an engine in process out of `runtime` and `app_context` where it reaches the window. Put that wiring in the test helpers. Preserve the same tests in process and over the socket.

**Done when** the installed daemon starts, opens the old data folder and passes the recordings and both schema checks. Compare migration order, version numbers and target version with step 25. Every name in the window's forbidden list still points to a real module. The pairs left against the daemon's order are those listed for [WP-578](#wp-578-the-daemons-own-order), and no others.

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

**What WP-561 adds.** Four crossings that no table had: `cli/in_project` takes `Asking` of `engine/project_models`, the daemon takes words of `attach_failure`, the store of comments takes two names of `plan_comments`, and `engine/project_plans` takes `begins_with` of `project_giving`. Two definitions that go to `common` still name the daemon when taken as they are: `check_arguments` has `Tool` in a hint, and `Asking` calls `type_name`, which loads the provider classes. `tools/sides.py where FILE` has the names of each part.

**Done when** the only crossings left are those of the kinds of run, each listed for WP-577. Take out every other exception. Recheck startup from the launcher, schemas and recordings.

### WP-577. What each run is asked for

For each kind of run two things go to `common/requests`: making its request, and reading it back from the log. Deciding what is permitted, and running it, stay in the daemon.

- **First** `decision_run.py`, `image_run.py`, `generate_run.py` and `comparison.py`, which are small.
- **Then** `chat_run.py`, `model_conversation.py` and what the clients take from `agent/loop.py`. `chat_run.py` has 2,700 lines and its `context_of` 352. Take out what the clients call and no more.
- **Follow the callers of both halves.** Quick Ask, a comparison and the command line make the same requests by other ways.
- **`EngineTargets` is the one crossing that no split takes out:** [open point 47](open-points.md).
- Use [model conversations](modules.md#dependencies-beyond-imports) as a check on the split. Keep `EngineTargets` with shared client code used by the four views. Check a draft and a continued run through request validation, cost attribution, history, desktop search and export. Moving the run kind into a module comes later.

**Done when** there are no crossings in either direction and `common` reaches neither side. Remove the temporary exceptions and use the actual paths. Prove a new crossing still fails. Reject loading any daemon module from a client and any client module from the daemon. Recheck startup from the launcher, schemas and recordings.

### WP-578. The daemon's own order

**Nothing in the daemon imports against [its order](#who-may-import-whom) any more.** Counted at `255ac989`, 29 pairs were left once the whole files stand where they belong. **WP-561 found 33,** listed in `tools/sides-rules.txt` with the reason of each. The table below has all but six: `chat_run` takes a note of `agent/blocks`, `tools/project_plan_changes` takes two functions of `agent/plan`, the executor one of `agent/plan_first`, `mcp/http` the class `Caller` of the socket's server, the store of hosts the type of a host, and the store of settings whether one is paid. **Settle first** that what both sign-ins need of OAuth itself uses `mcp/client_http` and `mcp/client`, which stand above `daemon/base`.

| What goes against the order | Pairs | What to do |
| --- | --- | --- |
| Signing in with ChatGPT uses parts of signing in to an outside MCP server | 6 | What both need of OAuth goes to `daemon/base`. Each keeps its own rules |
| `providers/chatgpt.py` and `storage.py` use the ChatGPT connection | 4 | The failure both know goes lower. `storage` is handed the sessions when it is made |
| Skills use the address checks in `tools/web.py` | 3 | The checks go to `daemon/base`, whole. There is still one guard |
| A store asks something of a provider or a tool | 4 | The check goes to who calls the store, or its rule goes to `common` if it only reads values |
| `notifications.py` is imported by a tool and a family of calls | 2 | The tool is handed the sender. Shared words are in `common` since WP-565 |
| `Executor` loads three files about skills | 3 | It is handed what it asks of them |
| `tools/tureen.py` borrows model operations from `chat_run`, `decision_run` and `image_run` | 3 | Give the tools and the corresponding run kinds the operations they share, as below |
| `chat_run.py` uses the agent's summary and one function of its loop | 2 | What both use goes to `daemon/runs` |
| A tool uses `agent/draw_diagram.py`, a recipe uses `engine/project_models.py` | 2 | The shared part goes lower |

- **The first half** takes the rows that are splits. **The second** takes those where something is handed over at the start, which are the executor, the tools, the sender and the store.
- **Follow the three model tools through an actual request.** At `58c49295` they do the work within the calling run. `generate_text` shares target checks, sizing, reading streamed pieces, usage and cost with chat. `decide` shares preparation and sending with decisions. `generate_image` also shares option checks and decoding the reply with images. Put shared operations below both callers or hand each caller the specific operation it needs. Keep tool results and artifact handling with the tool. Do not dispatch a new run by name. Compare provider requests, progress, cancellation, failures, usage, costs and artifacts. Check that no extra run or log entry appears.
- **Ask of each pair why it is there.** An import against the order can mean a file in the wrong place, two jobs in one file, or a part that decides something another part should. Write the answer in the map. Hiding the import behind a function or a registry looked up by name does not count as taking it out.
- **Then look at the circles inside an area.** The largest joins 14 files in `providers`, and it hangs on one import inside a function, from `providers/base.py` to the registry. Take that one out, since a host type has to stand alone before [Inference Manager](#the-next-three-modules) can be a module. Six files of `mcp`, four of `tools` and four of `agent` form the next ones. Take each apart or say why it is one thing.

**Done when** the list of pairs is empty, or each pair on it has a permanent reason for the user to agree to at the stop. A planted import against the order fails with both files named, inside a function too. The circles that stay are written down. No check of an address, a grant or an approval has changed its place in the order of a call, and the recordings agree.

### WP-581. Entry points

**Each part of the core says what it offers, and the others use that and nothing else,** by [the rules for entry points](#what-a-subsystem-offers). The order of WP-578 comes first, since a name is worth offering only once its file stands in the right place.

**The names that look private are the small part of this.** Counted on 2027-01-01 on the working tree after `58c49295`, with the files placed as planned, the daemon's areas use 474 names of each other's and 108 whole files, in 371 pairs of files. Only 12 of those pairs import a name with an underscore, and seven more such names are reached through a file. Declaring everything that is used today would pass a check and change nothing.

- **The owner of each area sorts every name others use into three piles,** with a line of reason for each of the last two and for anything in the first that is more than a value.

| Pile | When | What is done |
| --- | --- | --- |
| **Keep** | Callers need this operation or value, and its owner would offer it if nobody used it yet | It is declared as an entry point |
| **Replace** | Callers take several names to do one thing, or decide something the owner should | The owner offers one operation that does it. The callers use that |
| **Remove** | The caller needs it only because the decision or the file is in the wrong place, or uses it for what it happens to do | The decision moves to its owner, and the use goes |

- A whole file that is imported is sorted by the names used from it. Start with `store`, which others use most, then `tools` and `runs`.
- **The first half** takes the daemon. **The second** takes `common` and the clients, where a name used by one side only leaves `common`.
- Turn the check on for an area when its piles are done. Plant a use of a name that is not offered, in a permitted direction, as a plain name, under a local alias and through an imported file. Check a permitted use beside each. Keep the check as later packages bring in new parts.
- The counts are a guide. Fewer entry points are no aim by themselves, and a large operation that hides three decisions is worse than three names.

**Done when** the piles are in the map for the user to read at the [first stop](#stop-and-look), nothing is left in the last two, and the check covers every area. The recordings agree.

### WP-580. What the tests share

**The same 433 files that hold the tests also hold what tests share.** They import from each other about 1,700 times, so reading one often means reading `test_ui.py` or `test_chat_run.py` too. This comes before the packages that read the most tests, and after the first stop, so that it does not blur [what the moves did for finding things](#a-tree-an-agent-can-work-in).

- Take shared helpers from `test_ui`, `test_chat_run`, `test_engine` and the like to `tests/kit/`, sorted by what they stand in for, such as a scripted host, a data folder, an engine in either mode or a window.
- Give each helper one owner and one way to be made. Where two helpers do the same job, keep one. Keep every assertion.
- **The first half** takes the helpers for the daemon and the engine in both modes, the second those for windows.

**Done when** no test file imports another and a check says so. Every file runs alone. The test ids, skips, selection by name and pattern and the union of CI parts agree with the suite entering the package.

### WP-566. Calls, the trial

**First half.** Try `projectPlans/*` as [WP-473](step-25.md#wp-473-the-command) leaves it. Cover a window, a person's command and a command marked as an agent's, with and without a known run. Check what can also be read through `events/read`. If the family has no caller-specific reply, include `projects/*` and its filtering of notes. **Take `plans/*` with it,** three calls that are each tied to the connection that made them. There are eight such calls, and the form has to fit them before the other families follow.

**Second half.** Make `skillsmp/*` [an object that the engine is given](#modules). Its three calls are one of each access, one carries a key, one waits long, and the family has to be stopped as the engine ends. Take its four methods in `credentials.py` to one general way to keep a secret under a schema of its own, with the keyring's schema unchanged. Its files stay where they are until WP-569, and its typed functions for the client have a file of their own in `clients/link` until then. Test a locked keyring, a marked command, a cancelled search and an end with a search pending. No token reaches a reply or log. **Then make `jobs/*` one as well.** Four other families start jobs through it, it sends notices and it has to be stopped, so it shows how one family's work is offered to others as a service. On paper, write down what `SettingImportCalls` would be handed, since it uses more of the other families than any.

- **Declare beside the work** the wire name, public method, access and reason, input and result schemas, secret treatment and any special route. At `fb0393b` eight calls take a connection's holder and 36 use a caller-specific adapter. Keep a named adapter where the socket must do more than call the public method. Check who owns a resource after a disconnect.
- **Keep the client small.** Handwrite typed methods and special deadlines. Keep server schemas and handlers out of client imports. Check the actual name each wrapper sends, including two with the same signature. `MIRRORED` in `engine/client.py` also controls the socket double in `tests/engine_modes.py`. Derive the part for these calls from client-side names if reliable, or count its edit. Keep the independent signature, membership and deadline tests.
- **Prove both routes.** The socket double delegates unlisted names to its in-process engine. For all three SkillsMP functions observe the expected call at the socket server in socket mode. Make the test fail if it reaches the in-process route directly. Compare results and errors in both modes.
- **Both suites use one independent access table** written by hand for every Tureen call, reads included. Keep the separate socket checks for the other methods. Break access, then restore it and break only a filtered reply. Both must fail. Try a wrong connection and a malformed secret-bearing call with a made-up marker that must appear in no error or log.

**Settle two things before WP-567.**

1. **The form of a declaration.** In a copy, add the same ordinary call to an existing family both ways. Count each hand edit, including registration, build files and tests. Aim for five places covering the declaration with its work, client method, valid parameters, expected access and behaviour test. Count special adapters and deadlines separately. Sketch [WP-480](step-26.md#wp-480-one-guarded-way-to-git) too, where even a read can need write access. Keep the form if ordinary edits fall, special handling stays visible and the comparisons pass. Otherwise take it back and draw up another before WP-567, by [rule 4](#how-it-is-built). Today's eleven places are the thing to be rid of.
2. **The family as an object.** Keep the form if neither `Engine` nor `EngineClient` names SkillsMP any more, the typed functions are checked by `mypy` as the methods were, and starting and stopping are as before. Jobs must reach the families that start them without any of them being handed the engine. Settle too how a test that uses the engine in process reaches a family's method, without a method written on `Engine` for each call. The form is for all 33 families, so try it against `SettingImportCalls` on paper before settling.

### WP-567. Calls, the rest

First take families that only read a store or are the window's alone. Then take those with a caller, a connection or a wait of their own. Compare after each group. Each family stays a class of the engine until [WP-579](#wp-579-the-engine-from-parts). This package changes where a call is declared and nothing about who holds it.

**Done when** `own.py` holds no call declaration and every method has one route. Compare the two revisions by name, binding, access, reachable schema definitions, deadline and secret treatment. Exercise the same replies, errors and caller restrictions in process and over the socket, keeping the differences those paths have today. If a family exposes a case the trial missed, revisit the form before continuing. Keep the independent access and reply checks intact.

### WP-579. The engine from parts

**Every family of calls becomes an object that `runtime` makes and gives to the engine,** in the form WP-566 settled. What a family needs is then written where it is made.

| What families share today | How many use it | What it becomes |
| --- | --- | --- |
| Checking values in and out, and the writer | Nearly all | Handed to each |
| Sending a notice that something changed | 20 | A service handed to those that change something |
| Reaching a host and its row | 6 | A service below the family for hosts |
| Saying that sessions changed, reading for a caller, dropping an export | 6 | Handed by name to those that need it |
| Starting a job | 4 | The form from WP-566 |
| The four families for skills, three of which call each other both ways | 4 | The work they share goes to `daemon/skills`. Each family only answers its own calls |
| Settings brought in from a file | 1, which uses seven others | Handed the public operations of what it brings in |

- **The first half** takes the 16 families that use no other beyond sending a notice, apart from instructions. **The second half** takes the 17 that do, with sessions and a project's plans last. Instructions go with them, because they use ten methods of the engine that begin a session.
- **Two families that need each other share work that has no owner.** Give it one below both. Handing each the other is not an answer.
- **Write down the order of starting, sweeping and stopping first.** `Engine` does it by 42 names today. Afterwards each family says what it does at each of these moments, and one list gives the order.
- **Each lock has one owner.** Ten families take the engine's lock today and three the one for skills. Write down what each of them protects. Where a family only needs its own state to be safe, it has a lock of its own. Where several must agree, the service that owns the state holds the lock. Try two families at once in a test before and after.
- **Bring in [the check of the lock order](#when-several-parts-must-agree) before changing a lock.** Run it first on the tree as it enters this package and write down the orders it finds, a run's own lock and the writer's wait included. An order found both ways there is a fault of today's, mended in a commit of its own. Then change the locks with the check on.
- **Trace [the operations shared by families](#when-several-parts-must-agree) before changing their locks.** Start with a job racing shutdown and comments sent to a running agent. Give each handoff a named operation. Check the order of locks and writes in both directions, including callbacks. Replay the WP-560 cases with the new owners. Pass the run's side of the trace to WP-573.

**Done when** `Engine` inherits from no family, `own.Part` is gone and no family is handed the engine or calls another in a circle. A call that is added or a family that is taken out changes no line of `Engine`. The checks of WP-567 agree for every call, in process and over the socket. Starting, stopping with work pending and a restart go in the order written down. The check of the lock order passes over the whole suite, and a planted reversal fails it.

### WP-568. Tools that declare themselves

- Survey each place that names a tool outside its own file and what it needs. Record the results here, with the number of edits a tool needs today, before the first source is changed. Try one source with a switch that expands to several tools. Apply the checks below to that source before changing the others.
- Declare static facts by source, including group, switches, outside-client eligibility and names used by the timeline and cards. Let clients read the facts without importing execution code. Keep the card implementation in the window.
- Keep choices that depend on caller, project, current grants, approval and role in the code that makes them today. Check both what a request offers and what the executor permits. Preserve order, unknown names, tools switched off, tools held back but callable and tools never for outside clients.
- Write expected outside-client restrictions by hand in the tests, independently of `NEVER_OUTSIDE` and the declarations. Check direct calls, saved agents and sub-agents. Try a grant or switch changed since the request was made.

**Done when** a trial tool using existing facilities needs only the edits named in [its pass marks](#what-each-trial-must-show), all ordered tool lists agree with WP-560, and a forbidden tool is refused by every route. If the trial fails, keep the survey and tests, take the form back and draw up another from the source that broke it.

### WP-569. Two features as modules

**Before moving either**, update the [two dependency lists](modules.md#dependencies-beyond-imports) from WP-561. For each tie identify what moves, what stays, its owner and its test. Choose a [typical change](modules.md#where-a-feature-joins-the-core) to try in copies before and after the move. Apply the [same entry point checks as in the core](#what-a-subsystem-offers) to each role. Use [the separate lists](#modules) and give a reason for each item offered through `daemon/for_modules.py` or `clients/for_modules.py`. Keep the latter safe to import without GTK. A window can supply its own callbacks.

**Identify dedicated tests before removal.** Record their test ids and why each requires the feature. Keep shared assertions in place, including those in `test_client`, `test_own_calls`, `test_settings_store`, `test_agent_pages` and `test_skill_manager`. Separate a feature-only case from a mixed test first if necessary. If a dedicated file imports the feature at discovery time, exclude it before import and account for every id in it. Never omit a shared file or suite because one case needs the feature.

**Two checks for each**

1. **With the feature**, run the recordings and full suite as for every package. Keep the independent, hand-written expectations for calls, permissions, deadlines, tools and settings. Deliberately omit one registration and check that the suite fails.
2. **Without it**, remove just its folder and declared entries in a copy, including build and catalogue entries. Install into an empty folder and start every process. Run CI with only the dedicated test ids above excluded. The test runner names the omitted feature explicitly. Subtract only its predeclared entries from the independent expectations. Check that they are absent and everything else remains in order, with the same access, protocol, settings, build and catalogue checks. A missing registration or wrong permission elsewhere must still fail.

Compare the ids discovered, run and skipped in each suite and across its CI jobs. Fail on an unexpected omission or skip. Compare migration order and target version in both builds. WP-560 still checks old data in the full build. The [later notes trial](modules.md#database-history) covers upgrades with a data-owning module absent.

**First `notify`.** Check the switch at request and call time, the top-level agent and recipe, exclusions for sub-agents and outside clients, and rate limits across a restart. Cover a window sending, the session already in view, no window, a lost window and a timeout. Keep general notice delivery in the engine and window. Identify who owns `notices/answer` and its window-only access. Verify the exact result and the count of notices sent.

**Decide before SkillsMP.** Keep `notify` if both checks pass and another tool using the same services would need no edits to unrelated core methods. Otherwise find which way of joining was missing, put it right where it belongs and try again.

**Then SkillsMP.** Its calls are an object by now, like every other family's. What is left to move: its search, its page, its command, its words among the faults of `skills/words.py`, and its entry in the skill manager. The manager gets a place where a source of skills adds its entry and its page, and gives the page callbacks. The page does not get the manager. Assign who registers, starts and stops each part before moving code.

**Done when** each trial records the two builds, remaining dependencies, outside files and hand edits for a typical change, and which arrangement was kept. Leave SkillsMP in its process folders if the skill manager would need a general framework for one page. Its calls can stay an object if WP-566 proved that useful. Keep a successful `notify` independently. Document only the pattern proved.

### WP-570. The loop's parts

Start with one calculation, such as how much room a plan note has. Write down the values it reads and who changes them. Pass those values explicitly.

**Divide what a run knows before dividing the code.** `_Stretch` has 30 attributes, and 40 methods are handed all of them. Write down for each who sets it, who reads it and how long it lasts, whether for a request, a turn, a stretch or the run. Those that are set and read together are one part's state. If a part still needs the whole loop, application and stretch to do its work, the state has been divided in the wrong place. Divide it again.

Then take out the project's plan and the session's own, compact, models and roles, skills and memory, each with its state. Separate moving a body from changing how its inputs reach it. **`_run` keeps the course of a run and nothing else.** Waiting, pausing, changing model, rebuilding, retrying and ending stay readable there from top to bottom.

**Done when** each part owns its state and is tested without a loop around it, no method is handed a stretch for two or three of its values, and the recordings agree, including standalone compact, recipe overrides and a preview with no writes.

### WP-571. The course of a run, and its points

1. **Trace** the [points of a run](#the-points-of-a-run) on the final step 25 code. Write the order and the rules for each here. Mark what happens once per run, stretch, turn, request build, send, tool call or resumption. Use a test trace outside the run's log.
2. **Try a restriction in a copy.** Gather a made-up fact before the lock and apply [the verdict table](#the-points-of-a-run) in `policy.check`. For each ordinary verdict compare no restriction, a request for approval and a refusal. Include a denied command, a write during planning, an exhausted call limit, an existing question, a sub-agent and an otherwise unasked call. Check again after confirmation changes the risk and on resume with an earlier approval. Delay the answer ten seconds while another agent proceeds. Record what a later plan must settle. Leave the experiment in the copy.
3. **Try one decision for the end of a run,** with the recipe's check as its first user and both of its endings. Keep waiting, pausing, changing model, rebuilding, retrying and advancing a turn explicit in `_run`. Keep the recipe's own methods wherever its rules differ.
4. **Look at requests last.** Only if the trace shows two contributions with the same order and rules, write their order in one place. Try [WP-510](step-27.md#wp-510-date-time-and-working-environment-in-chats-and-agents) on paper. A fresh request after a tool round or resumption gets the new date. Several builds before one send must not add it twice. A retry keeps it even across midnight. Add no date in this step.

**Done when** the map is on this page and the notes in `daemon/tools` and `daemon/agent` record the results. The trial passes only if every row holds. No hook replaces a refusal or a limit with an approval question. A permitted call runs once and gains no extra effects. Record any failed case as unresolved for the later hooks plan.

**Keep 3 or 4 only if** the recorded requests and events agree and the trace accounts for every invocation. Include a rebuild for news, a compact, a refusal, a sub-agent, a recipe check that waits across restart and a stop. Cover both a normal recipe answer and completion at a limit. Otherwise leave WP-570 in place with the map.

### WP-572. The executor's parts

Take asking and answering first. Keep the owner of approvals, permits and limits clear. Then separate running and resuming. **The order in which a round of calls is settled stays in one place and becomes easier to read there.** `_settle` has 230 lines today. It should say the order and call on parts that each do one step.

- Keep cancellable preparation outside the shared lock. Preserve which calls skip it, how preparation faults are handled and what is repeated on resume. Delay one tool's preparation in a test and let another agent of the run proceed.
- Apply outstanding refusals in order before deciding the other calls. Recheck shared counts under the lock. Hold a reservation until its result is written. Preserve the path of a call waiting on its server's question.

**Done when** the recordings, reservations and actual effects agree for a mixed round, two agents wanting the last slot, a stale answer, a wrong answerer and a valid answer after restart. Each permitted operation runs exactly once and each refused one never runs. Approvals, permits and reservations each have one owner. If a line between two parts makes the order harder to follow, draw the line elsewhere.

### WP-573. The engine's parts

The families are objects by now. What is left in `Engine` is the life of a run, compact, counting tokens and keeping sessions.

- **First half.** Move `_Run`, and hand it what it uses in place of the engine. Then compact and counting tokens, each a part of its own.
- **Second half.** Starting, answering and stopping a run, together with the locks they share. `_start` has 239 lines. Divide checking what was asked, making the record and beginning the work, and keep the order of the three in one place.
- **Follow each operation across the split.** Complete the [ownership and recovery traces](#when-several-parts-must-agree) from WP-579. Show where a run becomes visible, what commits together, what releases a reservation and what a restart can recover. Run the WP-560 failure and cancellation cases on either side of the commit. Check for stale claims, lost drafts, duplicate work and notices of work that never committed.
- Walk WP-491 and WP-511 through the proposed parts before accepting the split. Record who would make each decision and where a new operation would belong. If a caller would have to coordinate private writes to several stores, fix the boundary here. Leave the feature itself to its plan.
- What stays is a small `Engine` that owns which runs exist, knows its parts and starts and stops them in order. Verify bindings against the build entering this package.

**Done when** no part holds the whole engine, `_Run` included, and each lock has one owner. The two existing operations pass their failure cases and both future designs have a named coordinator. The same methods handle each call, `moved.py` differences are accounted for and startup, answer ownership, compact and restart tests pass.

### WP-574. The agent's tab

**Write down the owner of each of the tab's 178 attributes first.** 79 change after the tab is built. Those that change together belong to one part. What several parts need to know, such as the chosen agent, folder and model, is one object in `clients/state` that says when it changes and loads no GTK. So it can be tested without a window.

Take the recipe rows first. Give them the callbacks they need, as `WhatIsSent` has today. Name who owns dirty state, shows an error, builds the request, ignores a stale reply and releases subscriptions when the tab closes.

Walk the keyboard focus order. Restore a draft while defaults arrive, deliver a preview after the choice changed, send once and close with a write pending. Compare the layout pictures too. Sketch the branch row from [WP-481](step-26.md#wp-481-the-repositorys-changes) and count the changes outside the new part.

**Before going on,** the checks pass and the new row can be put together without handing it the whole tab or changing unrelated handlers. If not, change who owns what and try the rows again. Then take the saved agent, draft, plans, tools and folders, and sending in turn.

**Done when** `AgentTab` makes its parts, lays them out and passes on what one tells another. Each attribute that changes has one owner that changes it. The branch row would touch its own file and the place where the tab lists its parts. Record the pattern in the notes of `clients/widgets`, since [WP-584](#wp-584-the-chats-tab) follows it.

### WP-582. The sub-agents

**WP-582 to WP-584 are written here by their job. At the end of run 5 the lead adds the parts, their owners and the order of the work,** from what WP-570 and WP-574 left, and the user reads it before run 6. Their figures were counted on 2027-01-01 on the working tree after `58c49295`.

`agent/subagents.py` has 2,245 lines. `Agents` has 66 methods and only 13 attributes, so its trouble is the number of its jobs and less the state it keeps. It starts a child, sends to it, reads it, waits for it and settles it when the parent's stretch ends. Beside it stand the tools with which a model does these things, and `Child`, the run's context as one child sees it. The file is in one circle of imports with `loop`, `player` and `stuck`.

- A child runs the same loop as its parent, so it is made of the parts of WP-570. What a child may not have is left out where it is put together, and not asked for inside each part.
- Separate the tools, the child's context, and who keeps the children of a stretch. The loop is handed a way to start and settle children, which ends the circle.
- **Keep who owns what of a run that has children:** whose each event is, the limits and reservations they share, who may answer for which of them, and what a stop or a pause of the parent does to them. Trace a child that waits for an answer while another works, two children that want the last slot, a parent stopped while a child starts, and a restart with one child waiting and one cut off.

**Done when** each part is tested without a loop around it, the circle is gone or has a written reason, and the recordings agree, including a child of an agent in a recipe and one that an outside client's run started.

### WP-583. The timeline

`widgets/timeline.py` has 2,580 lines: a class for each kind of row, what reads a session's pages on a thread, and `Timeline` itself with 43 attributes, 28 of which change after it is made. Chats, agents, the activity window and model conversations all draw with it.

- **Each kind of row stands in a file of its own or with its near kin,** and one list says which draws what. A feature brings its row and a line in that list. `notify` has tried this in [WP-569](#wp-569-two-features-as-modules). Use the form it proved.
- Separate reading and folding the pages from the list that shows them, and following the end of a run from both.
- **Keep what was learned the hard way.** A row that holds the focus hands it on before it goes. A row that is used again forgets what it was bound to. At most one drawing a frame. What the person opened stays open. Write these into the notes of the folder with the tests that hold them.

**Done when** each row is made and drawn in a test without a timeline, the timeline is driven by a list of made-up rows, a new kind of row on trial touches its own file and the list, and the layout pictures, the focus order and the reading of a long session agree.

### WP-584. The chat's tab

`widgets/chat_view.py` has 3,138 lines. `ChatTab` has 114 methods and sets 92 attributes, 56 of which change after it is made. It is two tabs in one: a chat, and with `mode='generate'` a tab of single responses.

- **Write down the owner of each attribute first,** as for the agent's tab, and which of the two tabs needs it.
- **Make two tabs from shared parts,** in place of one tab that asks at many places which it is. What both use, such as choosing a model, attachments and sending, is a part handed to each. Use the parts of WP-574 where the job is the same. Where it only looks the same, keep two and say why.
- Trace a draft that is restored while defaults arrive, editing an earlier message, a failed search and its four answers, a reply made again, a session that moves to another project and a tab closed while a reply comes in.

**Done when** each tab makes its parts, lays them out and passes on what one tells another, a tab of single responses loads nothing of a chat's, each attribute that changes has one owner, and the layout pictures, focus order, drafts and recordings agree. [Single responses](modules.md#then-those-that-follow-a-proven-pattern) can then be looked at again as a module.

### WP-575. The tests

The helpers stand in `tests/kit/` since [WP-580](#wp-580-what-the-tests-share). Now the tests get the order of the source they test.

- Sort them into folders by what a test loads. Use `common`, `daemon`, `clients` and `whole` for tests spanning both sides. A module's tests go by the same rule, and its notes follow. `tests/run.py` and `tests/test_suite_parts.py` look in one folder today and have to look in all. So do `run-tests.sh`, `run-x11.sh` and `touching_tests.py` in [`tools/`](tools/README.md). Verify which tests can run without a display by running them that way.
- The tests of single parts, written with WP-570 to WP-574, WP-579 and WP-582 to WP-584, go to the folder of the part's side. They load no loop, engine or window. The tests of the whole stay.
- Today's imports suggest that 189 files touch no client code, 22 no daemon code and 204 both. Use actual coverage and measurements before proposing to skip any tests in CI.

**Done when** the test ids through the map, skips, selection by name and pattern, headless coverage and union of CI parts agree with the suite entering the package. No test is lost or duplicated within a suite.

### WP-576. What came of it

**Close the step.** The first half is the builders' trials and what they lead to. The second is the report, the tables and the handoff.

- Run the [three implementation trials](#finishing-a-change) on both revisions. Record the results by task alongside the navigation results. Where builders repeatedly miss the same boundary or test, correct the cause and repeat the affected comparison. Keep the first results.
- Publish the [architecture report](#the-architecture-report) here against the pinned tree. Check that a builder can reproduce the import comparison from the root notes. Leave the comparison tool and boundary checks in place for later steps.
- Record the final map, any import against the order that stays and its reason, and for each trial the designs tried, the one kept and why.
- For the engine, the loop, the executor, the sub-agents, the timeline and the two kinds of tab give a table of the parts with the job of each, what it offers, what it is handed and the state it owns. Put the same table in the folder's notes. Say where a feature would join and point to the tests for shared operations.
- Refresh [the feature inventory](modules.md#what-step-29-already-does-for-the-others) on the final revision. Include outcomes and evidence for each trial reached, including any decision to keep a feature folder. Compare the figures on the same tasks with WP-561. Take the first three packages of step 26 as a later observation of reading and editing effort.
- Update live paths and assumptions in the rest of [step 25](step-25.md#the-packages) and in steps 26, 27 and 28, before the first of them begins. WP-475 changes what WP-577 divided, so its section is read again whole. Put the real command of the architecture report into the last package of each, WP-474b, WP-496, WP-507 and WP-539. Recommend a GNOME module in WP-518 only if the retained design fits the [second review](#stop-and-look). Otherwise describe a feature folder that joins by the same lists. Keep the project's schema, queued selections and permission work in step 28.
- Point the agent brief, lead's prompt and builder, mapper and reviewer definitions to the notes. Move still useful guidance from `source-map.md` before marking it historical by revision. Label earlier maps by revision too.
- Recommend whether to try CI by area or two builders at once. Record the evidence still missing.

**Done when** links, file names and examples in the live handoff match the tree that actually shipped. No next step assumes a design that was given up.

## What must hold

Use the rows for each package taken. Keep running its checks as later work lands.

| Scenario | Evidence | Packages |
| --- | --- | --- |
| A step 25 session continues | Requests, ordered tools, cache inputs and keys match. Preview makes no writes | 560 onward |
| A question survives the update | Only its rightful answerer can resume it. One permitted operation runs once | 560 onward, 572–573 |
| Two sources map to one file or a local import crosses sides | The check names both files. No temporary crossing remains after WP-577 | 561–565, 577 |
| A file in the daemon imports against the order, at the top or inside a function | The check names both files. The list of pairs is empty after WP-578, or holds only what the user agreed to | 578 onward |
| An import goes in a permitted direction but reaches a name that is not offered | The check names it and both files, whether or not it looks private. A call to the offered operation passes | 581 onward, 569 for modules |
| Two locks are taken in both orders | The suite fails and names both places, also when nothing hung | 579 onward |
| A model tool uses an operation shared with a run kind | Same requests, cancellation, results and accounting. No extra run starts | 578 onward |
| A file in `clients/state` imports a widget, or the command line a window | The check names both files | 564 onward |
| A headless view moves | The same checks see it and reject a planted import | 561–565, 577 |
| Install into an empty folder | Every process starts. Settings and event validation work. The build stamp covers the installed sources | 562–565, 577, 569 |
| A command parses, completes or lists sessions | The exact imports stay light through the map. No GTK, daemon or server schemas load | 562–569, 577 |
| A caller has limited access or uses another connection's resource | Handwritten expectations catch wrong access, extra fields and wrong ownership. A fake secret stays out of errors and logs | 566–567, 569, 579 |
| A saved agent, recipe or sub-agent uses a tool | Ordered offerings and execution agree with the baseline. All routes still enforce outside-client restrictions | 568–569, 572 |
| A module is removed in a copy | Every process starts. Only predeclared dedicated tests are absent. Shared checks still catch a missing registration or wrong permission elsewhere | 569 |
| A build moves the store or omits a module | Migration order, numbers and target version agree with step 25 | 563, 569 |
| A typed module call runs in socket mode | The server observes the expected wire name. A direct call to the in-process engine fails the test | 566, 569, 579 |
| The engine ends while a family given to it is at work | The family is stopped as before, and nothing waits for it | 566, 569, 579 |
| A family is added or taken out | No line of `Engine` changes. Start and stop keep their written order | 579 |
| Two families at work want the same state | The one owner of that state holds the lock. Neither waits for the other forever | 579, 573 |
| A run start fails before commit or is cancelled just after | A failed transaction leaves no partial run or task claim and preserves the draft and attachments. A cancellation before enqueue reaches the one stored run | 560, 579, 573 |
| A write of a run's start fails after the run is committed | The run is either not stored at all or stored whole, with its attachments and a worker. The session takes the next message. No comment stays on its way in a run that is gone | 560, 579, 573 |
| An agent may have read a plan comment before interruption | Recovery follows the log. Comments in transit stay pending. When a run ends, only unread comments can be sent again | 560, 579, 573 |
| A part is made in a test without the object it came from | It works with what it is handed, and a check finds no part that holds the engine, loop, executor or tab | 570, 572–574, 579, 582–584 |
| A hook asks for approval of a forbidden write or a call over its limit | The original refusal or limit stands, including on confirmation and resume. No extra question or side effect occurs | 571, in a copy |
| A hook tightens an allowed call | It can refuse or require approval. Other agents continue while the answer is gathered | 571, in a copy |
| A fault is mended while the step is built | It is in the list of accepted differences, with its commit. Nothing else differs | 560 onward |
| A request is rebuilt, retried or resumed | The trace accounts for each contribution and the host receives the same bytes | 570–571 |
| A tool takes ten seconds to prepare | Another agent can proceed. A stop cancels the wait | 572 |
| A tab closes while work is pending | No stale update, extra send or lost draft. Focus order agrees | 574, 584 |
| A parent is stopped, paused or cut off by a restart while its sub-agents work or wait | Each child ends or goes on as before, with its own events, and only its rightful answerer can answer | 582 |
| A row of the timeline goes while it holds the focus, or is used again for another | The focus is handed on first. Nothing of the earlier row is shown or acted on | 583 |
| A test file imports another | The check names both | 580 onward |
| Test paths change | Test ids, selected files, skips and CI parts reconcile with the map | 561 onward, 575, 580 |
| Code with translated strings moves | Only catalogue reference lines change | 562 onward |
| The architecture changes again | The report distinguishes a move from a new dependency and names changes to ownership and hand edits | 561, each stop, 576 and the last package of every step built after, the rest of 25 and 26 to 28 first |
| A builder completes a call, a tool or a repair | Both trees have results for each brief through independent checks and review, including unsuccessful attempts | 561, 576 |
| Step 26 begins | The paths, examples and assumptions in live plans match what was kept | 576 |

## Stop and look

**Each stop is a review of the design.** Read the [architecture report](#the-architecture-report) alongside the source. Look at a day of ordinary use and ask whether this is the architecture to keep for years. What falls short is designed again before the next package. No stop ends the step early. The smaller decisions in WP-561, WP-566, WP-568 and each half of WP-569 are made as those trials end.

1. **After WP-581.** Repeat the five tasks with a fresh builder and compare all three stages. Compare correct locations, tests, time, context and wrong turns. If the notes alone did most of it, say so, since that tells how much to put into the notes of later packages. Go through any import pair that is asked to stay and the circles inside an area. **Read the three piles of [WP-581](#wp-581-entry-points),** and ask of ten names in the first whether you would offer them if nobody used them yet. Agree on the names of the areas and on what each may hold, because every later package builds on them.
2. **After the engine's families, the tools and the two modules.** Read the list that puts the engine together and the needs of five families. Could a newcomer say from that alone what each does and what it can touch? Is a module's way of joining the same as the core's? **Have builders try [the two sister tasks](#finishing-a-change)** and read what went wrong before WP-570 begins. For [WP-518](step-28.md#wp-518-choosing-the-tools), trace how **Check Setup** and `tureen tools check gnome` would reach the daemon using the call pattern that survived. Try [a queued message as the project's switch changes](modules.md#planned-features-that-should-start-as-modules). Separate the project's schema, queued selections, current grants and independent tests from repeated edits to presets, dispatch, cards and commands. Recommend a module only where that repetition falls and the shared rules remain visible. Otherwise use feature folders. Revisit WP-480 and sketch which parts of the single `pull_request` tool GitHub and GitLab would share.
3. **After WP-571.** Read `_run` from top to bottom, and the table of who owns what a run knows. Review the verdict table against the results from the copy. Sketch a check before completion and a contribution to a request. Trace each through retries, cancellation and restart. Name each missing guarantee, especially where a decision would need a new record. Leave those decisions to a later hooks plan. Before WP-572, agree on the parts of the executor, engine and tab, who owns each state and who would coordinate [worktrees and queued messages](#when-several-parts-must-agree). WP-573 checks that sketch against the resulting code.

## Choices decided

All were decided by the user on 2027-01-01.

| Choice | Decided | Why |
| --- | --- | --- |
| The sides | **In the path.** WP-561 rehearses the move in a copy first | A path shows in every search result, import and traceback. A table helps only who knows to look it up |
| Their names | **`common`, `daemon`, `clients` and `modules`** | `clients` covers the window, the command line and the desktop's search |
| A file's own name | **It stays,** except for collisions and named splits. Each change is recorded in the map | About 40 file names already occur more than once in `src/`. One that says what it is without its folder is easier to find |
| `AGENTS.md` and `CLAUDE.md` | **In the public repository,** with no private references | Notes work only beside the code they are about |
| Where a hook's restriction goes | **A fact for `policy.check`.** The ordinary verdict is worked out first and the restriction may only tighten it. Every refusal and limit stands | The executor asks `policy.check` in two places, for a new call and for a resumed one. A separate step could be missed in one. `check` returns early in many places, so the tightening goes around it and never among its steps |
| Size | **No hard limit.** A size is a reason to look, and a part that stays large has its reason written down | A limit invites a cut in the wrong place. [Rule 6](#how-it-is-built) is the test |
| The client's side of a call | **The core's families keep their typed methods on `EngineClient`.** A module brings functions of its own. The second stop looks at it again | The client is one typed list of the protocol and holds no state of theirs, so dividing it would separate nothing that is shared |
| Two new folders in the daemon | **`base` and `serving`** | `serving` keeps Tureen as a server apart from `mcp`, which speaks to the servers of others |
| `chat_view.py`, `timeline.py` and `subagents.py` | **Divided in this step,** as WP-582 to WP-584 in its last run. At first they were to follow it, and the user moved them in on the same day | They follow the patterns that the tab and the loop prove here. They need the same recordings and rules, and the last comparison would leave out some of the largest files without them |
| When this step is built | **After WP-473 of step 25.** WP-476, WP-475, WP-516 and the rest of WP-474 come after it and before step 26 | [WP-566](#wp-566-calls-the-trial) tries its form on what WP-473 leaves. The others gain from being built on the new structure |

## Risks and later work

- **Two designs side by side.** A step that stopped halfway would leave some families as objects and some as classes, which is worse than either. So each form is settled in a trial and then taken everywhere.
- **Parts in name only.** A class cut into files that are all handed the whole is the same class. [Rule 6](#how-it-is-built) and the check on what a part holds are there for that.
- **Designing without end.** A second failed design goes to the user. The measure is whether a part can be understood alone, and a tidier picture is no reason to go on.
- **A behaviour change hidden in a move.** Keep mechanical commits separate, compare bindings and replay the pinned runs. List pure moves in `.git-blame-ignore-revs`.
- **Tidy folders with the same dependencies.** WP-578 takes the imports against the order out one by one. Count unrelated edits after it. Check the notes against the tree at each package.
- **Notes that nobody is shown.** They are printed by `where.py` and named in briefs, and WP-561 looks whether they arrive.
- **An experiment becomes a promise.** Record what each trial showed and where it failed. The next plans use only what survived.
- **Later work** includes configurable hooks, other people's extensions, CI by area and two builders at once (I15) and any storage owned by a module. WP-518's project field remains project data.
- **Still estimates.** The split inventory, tool survey and full order of a run await the final step 25 tree. The count of what builders hold and read is a rough one from their logs. No trial described here has been run.

### The next three modules

The next three trials come after this step, in this order, each as a package of its own. Model conversations then brings its tab in the pattern that WP-574 and WP-584 leave. Together with `notify` and SkillsMP they test five different responsibilities. [The other seventeen candidates](modules.md) have no schedule. Use what the first five actually proved before moving another.

| Module | What it proves that `notify` and SkillsMP do not | To settle first |
| --- | --- | --- |
| **Inference Manager** | A host type brought by a module | Preserve provider order and stored identity. The summary rule in `agent/summary.py` becomes a fact the type states |
| **Model conversations** | A whole kind of run, with its tab, draft and export | Use [the list of ties beyond imports](modules.md#dependencies-beyond-imports) and the WP-577 split. Check the request table, per-model costs, search and export |
| **Agent notes** | Data of its own and words added to an agent's request | Keep [upgrades 55 and 59](modules.md#database-history) in the core. Check project counts, access, deletion and replay of notes using the [request map](#wp-571-the-course-of-a-run-and-its-points) |

## Where each file goes

**First sort of the loose files at `fb0393b`.** Paths are relative to `src/` and omit `.py`. Existing folders follow WP-562 to WP-564 except for the parts called out here and in [WP-565](#wp-565-files-that-are-half-and-half) and [WP-577](#wp-577-what-each-run-is-asked-for). A file in several rows is split. WP-561 checks the full map again after step 25, including resources and any new files.

**One collision already known.** Keep `context.py` as `common/models/context.py`. Move `agent/context.py` to `common/models/agent_context.py`. The latter imports `estimate_tokens` and the names of context sources from the former. Check that binding after the move. `tools/resources.py` takes the place that `mcp/resources.py` leaves, so move the latter to `daemon/serving` first. `tools/mcp.py` needs a new name that says what it does, since `daemon/mcp/mcp.py` says nothing. The two `records.py` files and the two `names.py` files each have distinct destinations.

| To | Files |
| --- | --- |
| `common/protocol` | `artifact_ids`, `agent/owner`, plus `engine/` files `errors`, `events`, `feed`, `lock`, `names`, `reader`, `records`, `schema`, `wire` and the shared parts of `engine/attach`, `engine/server`, `engine/own` and `engine/artifacts` |
| `common/requests` | `asked_together`, `decision`, `image_generation`, `mcp_import`, `project_models`, `project_words`, `records`, `sent_files`, `skill_choice`, `structured`, request parts of each kind of run, `agent/laying`, `agent/presets`, `agent/request`, `agent/saved`, `agent/saving`, shared parts of `agent/allowance` and `agent/recipe`, `diagrams/agentflow`, `pdf_text`, `skills/packing` |
| `common/models` | `context`, `agent/context` as `agent_context`, `fallbacks`, `host_account`, `model_summary`, `quick_model`, `tool_calling` and shared parts of `providers`, names from `agent/blocks` |
| `common/tools` | `tools/handles`, `tools/host_search`, `tools/questions`, `tools/target`, `tools/types`, `mcp/addresses`, the listing from `agent/create_skill` and perhaps `tools/commands` |
| `common/settings` | `allowed_entries`, `settings_descriptors`, `settings_policy`, `settings_registry`, settings from `knowledge` and the two keys from `search_reader`, limits from `agent/diagram_faults`, `vectors` and `web_import` |
| `common/text` | `attached_text`, `called`, `citations`, `hidden_text`, `line_diff`, `markdown_syntax`, `plan_compare`, `plan_sections` and shared text from `cli/output`, `project_giving` and `export`, and single functions from `agent/plan`, `skills/github_address`, `skills/making`, `skills/unpacking` and `web_import` |
| `common/words` | `rule_words`, `run_words`, `task_words`, `too_long` and shared parts of `notifications`, `run_instructions`, `skills/words`, `history`, `cli/history` and `sending`, and words from `agent/plan_first` |
| `common/images` | `image_bounds`, `image_convert`, `image_files`, `diagrams/files`, `diagrams/raster`, `diagrams/settings` |
| `common/base` | `flatpak`, `keys`, `lanes`, `sites`, `cli/names`, single functions from `tools/paths` and perhaps `tools/workspace` |
| `daemon` itself | `app_context`, `daemon`, `runtime`, `services` and delivery from `notifications` |
| `daemon/base` | `credentials`, `engine/reaper`. From [WP-578](#wp-578-the-daemons-own-order) also the address checks of `tools/web` and what both sign-ins need of `mcp/oauth`, `mcp/oauth_http` and `mcp/oauth_listener` |
| `daemon/store` | `agent_folders`, `agent_store`, `artifact_store`, `collections_store`, `connections`, `database`, `diagram_store`, `file_changes`, `history`, `host_store`, `knowledge_store`, `legacy_tables`, `library_repository`, `mcp_servers`, `notes_store`, `origin_store`, `plan_work_store`, `project_diagram_store`, `project_plan_store`, `project_store`, `project_task_store`, `recipe_store`, `rule_store`, `run_costs`, `run_derived`, `run_instructions`, `run_store`, `session_states`, `settings_changes`, `settings_file`, `settings_store`, `skill_store`, `storage`, `store_common`, `vectors`, `web_store`, `writer` |
| `daemon/library` | `knowledge`, `knowledge_service`, `web_import` |
| `daemon/chatgpt` | The six `chatgpt_*` |
| `daemon/runs` | `engine/run`, `chat_run`, `comparison`, `decision_run`, `generate_run`, `image_run`, `model_conversation`, `tool_run` |
| `daemon/mcp` | `tools/` files `mcp`, `prompts`, `resources`, `starting` and `switched_off`, and the rest of `mcp/` |
| `daemon/agent` | The rest of `agent/`, including store and grant checks in `agent/allowance` |
| `daemon/serving` | `mcp/` files `server`, `agent_runs`, `http`, `http_token` and `resources` |
| `clients/link` | `attach_failure`, the client part of `engine/attach`, `engine/client`, `engine/connection` |
| `clients/cli` | The rest of `cli/`, including terminal output and the bridge |
| `clients/state` | `directory`, `drafts`, file handling from `export`, `named_diagrams`, `open_files`, `plan_comments`, `plan_pictures`, the client parts of `project_giving` and `sending`, `session_links`, `window_context`, `window_state` |
| `clients/words` | `change_words`, `import_words` |
| `clients/window` | `activity_window`, dialogs from `export`, `global_shortcut`, `host_manager`, `main`, `preferences`, `quick_ask`, `startup`, `window`, `window_link`, `window_notices` |
| `clients/widgets` | `bubbles`, `diagram_block`, `markdown_view`, `math_render`, `model_manager`, `tab`, and what is there |
| `clients/search` | `search_provider`, `search_reader` |
