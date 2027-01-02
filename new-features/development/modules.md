# Which features should be modules

Written on 2027-01-01 alongside [step 29](step-29.md). **Nothing here is built.** The first five trials are agreed, in order. Only `notify` and SkillsMP belong to step 29. Inference Manager, model conversations and agent notes follow, each in a later package, after step 29 is closed. Revised the same day on the user's word that delay does not count and [the quality of the architecture does](step-29.md#what-the-user-asked-for).

**There are 22 candidates.** The first five test how Tureen can take a feature out without disturbing the rest. The other seventeen have no date. Revisit one when work on it would benefit from a clearer boundary. [New features](#planned-features-that-should-start-as-modules) can use a pattern once a trial has proved it.

## How they were judged

**Choose the arrangement that will still be right in years.** One owner for each rule, ties that are written down, and no interface that serves only one feature. How long the work takes does not count. Neither does the number of modules. A module that needs half of itself left in the core is worse than a good feature folder.

**Every arrangement joins in the same way.** [WP-579](step-29.md#wp-579-the-engine-from-parts) makes each family of the engine's calls an object that is handed what it needs, in the core as in a module. The [entry point rules](step-29.md#what-a-subsystem-offers) apply to all three arrangements. A feature can move from a folder to a module while keeping the same operations and tests.

| Outcome | When it fits | What the builder should be able to show |
| --- | --- | --- |
| **Core subsystem** | Several parts of Tureen need one rule or service, such as approval, storage or the engine's protocol | One owner makes the decision. Callers use its public operations. [These parts stay in the core](#what-stays-in-the-core) |
| **Self-contained feature folder** | A feature has a clear job but still depends on shared state, history or other parts of the application | Group its files within each relevant process and name the entry points. A normal change stays inside those files. This can be the finished design |
| **Removable module** | Tureen still works without the feature and the shared services have clear boundaries | Put its parts together under `src/modules/`. Both builds pass [the removal test](step-29.md#wp-569-two-features-as-modules) |

Try a removable module when all four hold.

1. Tureen without it still makes sense to a person.
2. It can declare what it brings, such as a tool, a call, a page, a command, a host type or a kind of run.
3. Other features depend only on shared services. Move a responsibility into the core when it genuinely belongs to several features.
4. Work on it is mostly work on its own files.

**The figures** are from commit `17a7a15c`. The 22 candidates account for 134 of 480 Python files and 47,874 of 206,438 lines. Each file was counted once, against a feature or the core. These are starting sizes. Shared pieces may stay behind. **Used by** counts files outside the feature that import it, including inside a function.

## Dependencies beyond imports

Keep a second list alongside **Used by**. Before a trial, record the revision, the files counted for the feature and the following ties. Search by the names used on the wire and in stored data as well as by Python names. Follow each match to its caller to rule out unrelated uses.

| Look for | Record |
| --- | --- |
| Entry points | Which operations the feature offers and which it needs from the core, by process. Include callbacks and services supplied at startup, with their callers |
| Registration and names | Where a tool, call, provider or run kind is registered, where its name is recognised and which lists depend on order |
| Shared state and lifetime | Who starts, owns, cancels and stops work, including outstanding calls, subscriptions and keys |
| Work crossing owners | Who coordinates it, what commits together, lock order, when other parts are told and how a failure or restart is resolved |
| Stored identifiers | Tables, migration numbers, settings, drafts, log entries and exports that must keep their meaning |
| Policy | Who may list, call or see a result, what is checked again on resume and where the core enforces it |
| Build and tests | Files installed, catalogue entries, tests dedicated to the feature and shared checks that must still run without it |

For each tie say what moves, what stays, who will own it and which test catches a mistake. Count distinct outside files and the hand edits a typical change needs before and after. Some files occur in both lists. Keep the counts separate. Use the same revision and path map as the [architecture report](step-29.md#the-architecture-report).

**Model conversations show why.** Three files import the feature. At the same revision at least ten outside files explicitly recognise the run kind `conversation`. These include files that also import it.

| Responsibility | Files under `src/` at `17a7a15c` |
| --- | --- |
| Describe the run, check its request and account for its models | `engine/calls.py`, `engine/records.py`, `engine/project_models.py`, `run_costs.py` |
| Open a tab or draft and choose its part of the window | `window.py`, `widgets/workspace_section.py` |
| List, search and export it | `history.py`, `cli/history.py`, `search_provider.py`, `export.py` |

When that trial comes, replay a saved draft and a continued run. Check cost attribution as the two models alternate, the CLI filters, desktop search and the exported kind `model_conversation`. Keep the search reader light. It needs no code that runs a conversation.

**For `notify` and SkillsMP it is made:** [the ties at `ed37dfff`](reports/ties-ed37dfff.md), on 2027-01-02. Two kinds of tie have no row in the table above: words a model reads, and data that another feature keeps.

## Where a feature joins the core

**Follow a change in both directions.** Start at the feature and list the core operations it calls. Then start at the core and identify how it learns what the feature offers. Keep the declarations and the feature's own decisions with the feature. Each process collects its own declarations at startup. A caller uses the operations its role is offered, even where the import order would let it reach further.

For [work shared by several parts](step-29.md#when-several-parts-must-agree), give the order to the part responsible for the outcome. A feature can coordinate its own work. The core keeps decisions that must hold across features, including acceptance of a run, permissions and recovery from the log. Exercise the handoff at the point where an interrupted operation could be mistaken for a completed one.

| Trial | What the feature owns | What must still hold across the boundary |
| --- | --- | --- |
| `notify` | The tool, its switch and its rules for counting notices | General delivery stays in the core. Follow a lost window through fallback and a late answer. Verify the result and the count after restart |
| SkillsMP | Its search, token use, outstanding work and page | The core owns access checks, key storage and shutdown order. Cancel a pending search during shutdown and check that a closed page receives no stale update |
| Agent notes, later | Reading and writing notes and supplying their text | The core owns project deletion, caller access and database history. Check counts, deletion and replay with the [database cases](#database-history) |

**Test a change as well as removal.** Name a typical change before a trial. In a copy, follow it through implementation, its tests and review. Record which edits outside the feature were necessary and why. Reuse the [builder trials](step-29.md#finishing-a-change) where the task matches. If a change still needs unrelated handlers or direct access to another part's state, revisit the boundary even if both builds pass.

## The five that are agreed

Each trial tests a different way of joining Tureen. Keep a module when removing its folder and declared entries in a copy leaves every other feature working. Only dedicated tests named in advance may be left out. The shared tests of permissions, settings, protocol completeness and installation run in both builds. Record the result even when the feature stays in its own folder inside the core.

| | Feature | Files, lines | Used by | What it teaches | What comes first |
| --- | --- | --- | --- | --- | --- |
| 1 | **`notify`** (step 29) | 2, 182 | 2 | A tool, a setting, a line in the timeline | WP-568 declares the tool. Separate its switch and rate limits from delivery by the window or daemon. Account for `notices/answer` |
| 2 | **SkillsMP** (step 29) | 3, 717 | 3 | Engine calls, a key, a page, a command | WP-566 tries its calls as an object, and WP-579 gives every other family that form. Preserve the keyring identity, access, deadlines and cancellation on shutdown |
| 3 | **Inference Manager** | 1, 262 | 2 | A host type | WP-578 takes out the import that joins 14 provider files in one circle. Register the provider and declare its rule for joining summary messages. Keep host type order and the stored name `inference_manager` |
| 4 | **Model conversations** | 2, 1,491 | 3 | A kind of run, with its tab, draft and export | Move `EngineTargets` to shared client code. Trace [all uses of the run kind](#dependencies-beyond-imports) before moving its request out of `engine/records.py` |
| 5 | **Agent notes** | 9, 1,772 | 7 | Data of its own, and words added to an agent's request | Apply [the migration rule](#database-history). Trace project counts, deletion, notice filtering and what each agent reads from the log |

## What step 29 already does for the others

**These ties go whether or not a feature ever becomes a module.** They were counted at `255ac989`.

| What goes | Package | Which candidates it frees |
| --- | --- | --- |
| The calls of a feature as a class of `Engine`, sharing its fields and lock | [WP-579](step-29.md#wp-579-the-engine-from-parts) | Every one with calls of its own, such as agent notes, recipes, diagrams, the knowledge library and skills from GitHub |
| The circle between three of the four families for skills | WP-579 | Skills from GitHub and files. What SkillsMP shares with them is in `daemon/skills` by then |
| One circle through all the host types | [WP-578](step-29.md#wp-578-the-daemons-own-order) | Inference Manager, LM Studio, Gemini, Anthropic, and OpenRouter with Vercel |
| Parts of signing in to MCP servers used for ChatGPT | WP-578 | OpenAI with Sign in with ChatGPT. `storage` no longer imports it either |
| Tureen as a server in one folder with the outside servers | WP-563 | Tureen as an MCP server, which gets `daemon/serving` for itself |
| `tools/tureen.py` reaching into the implementations of chat, decision and image runs | [WP-578](step-29.md#wp-578-the-daemons-own-order) | The tools and run kinds use named model operations. Images and decisions can later take their tools with them |
| A tab that is one object | [WP-574](step-29.md#wp-574-the-agents-tab) | Recipes, whose rows in the agent's tab are the first part taken out |
| One tab for chats and for single responses | [WP-584](step-29.md#wp-584-the-chats-tab) | Single responses |
| A timeline that knows every kind of row | [WP-583](step-29.md#wp-583-the-timeline) | Every feature with a row of its own in a run, such as agent notes, images and decisions |

Count **Used by** and the other known ties again for every candidate when step 29 closes. Keep the original revision for comparison and identify any ties still to investigate. Take the import counts from the architecture report and review the dependencies it cannot see. A callback to another feature's private method still counts even if the import disappeared.

## Then those that follow a proven pattern

**Revisit one when a step is about to work on it.** The column **Follows** names the trial to learn from. Check what that trial actually proved. If a new interface would serve just one feature, keep its code together in the relevant process folders first.

| | Feature | Files, lines | Used by | Follows | What comes first |
| --- | --- | --- | --- | --- | --- |
| 6 | **LM Studio** | 1, 219 | 2 | Inference Manager | The same rule in `agent/summary.py` |
| 7 | **Gemini** | 1, 1,212 | 2 | Inference Manager | Nothing more |
| 8 | **Anthropic** | 1, 1,166 | 2 | Inference Manager | Nothing more |
| 9 | **OpenRouter and Vercel,** as one | 5, 1,032 | 8 | Inference Manager | The account and the fallback models become things a host type may offer. Vercel uses OpenRouter's code, so they go together |
| 10 | **Comparisons** | 2, 1,404 | 6 | Model conversations | `EngineTargets`, which three other tabs use, goes to the clients' shared code |
| 11 | **Single responses** | 1, 178 | 2 | Model conversations | Its tab is inside `chat_view.py`. [WP-584](step-29.md#wp-584-the-chats-tab) gives it one of its own |
| 12 | **Images** | 9, 1,962 | 20 | Model conversations | Reading and shrinking pictures goes to `common/images`, which is about half of the 20. `generate_image` leaves `tools/tureen.py` and comes along |
| 13 | **Decisions** | 7, 2,331 | 10 | Model conversations | The form of questions and answers goes to `common`. `decide` leaves `tools/tureen.py` and comes along |
| 14 | **Quick ask,** with its shortcut | 3, 1,193 | 4 | SkillsMP | Which model it uses is asked by chats and by plan use, and stays in the core. The launcher takes its word from a list |
| 15 | **MCP servers from other apps' files** | 1, 652 | 2 | SkillsMP | The rule for a server's name stays in the core. **Add Server** gets a place for it |
| 16 | **Mathematics in replies** | 1, 254 | 1 | None yet | The Markdown view gets a place for what draws a block. Diagrams would be its second user |

## Then the large ones

**Aim first for self-contained feature folders.** Recipes, diagrams and the knowledge library can benefit from named entry points even if they stay that way permanently. Consider removal only when the dependency list shows that the feature would leave fewer ties behind than it has now. Moving most of a feature into shared code just to pass the removal test defeats the purpose.

| | Feature | Files, lines | Used by | Why it should stand apart | What ties it today |
| --- | --- | --- | --- | --- | --- |
| 17 | **Tureen as an MCP server,** with agents over MCP | 8, 4,657 | 8 | It opens Tureen to other programs, and many people never will | The daemon starts it. Four other files borrow small widgets from `mcp_clients.py`, which can move |
| 18 | **Skills from GitHub and files,** with updates | 9, 4,212 | 12 | Skills work without it. SkillsMP is a source of the same kind | SkillsMP uses it, and a module may not use another. What they share goes to `daemon/skills` first |
| 19 | **Diagrams,** with a project's | 23, 4,771 | 21 | A 2.7 MB library and a helper process of their own | Plans, replies and saved agents all draw them |
| 20 | **Recipes** | 8, 4,174 | 24 | Their own form, tab, command and call family | Sub-agents, saved agents and projects read the recipe's form, which would go to `common` |
| 21 | **The knowledge library,** with web pages | 24, 9,189 | 51 | The largest feature that stands by itself, and the only one that needs the vector extension | Chats, citations, tools and `search_collection`. Half of the 51 are in the core |
| 22 | **OpenAI, with Sign in with ChatGPT** | 13, 4,844 | 20 | Sign-in, limits and a connection that no other host has | `storage`, `app_context`, the run and many widgets ask whether a host is a ChatGPT plan. Each such question has to become a fact the host type states |

## Planned features that should start as modules

Use the trials as a guide when each feature is planned. Where the pattern still needs proving, start with a feature folder and keep the same process boundaries.

| Feature | Where it is planned | Why |
| --- | --- | --- |
| **GNOME and GTK tools** | [WP-518](step-28.md#wp-518-choosing-the-tools) | Try the boundary below at step 29's [second review](step-29.md#stop-and-look) |
| **Pull requests on GitHub, and on GitLab** | [Step 26](step-26.md), WP-493 to WP-495 | Each server has an API of its own. Trace which parts of the single `pull_request` tool and review flow they share. Keep the servers' page, signing in and the guard on git in the core |
| **llama.cpp and vLLM** as host types | [Proposals](package-proposals.md), E6 | They follow Inference Manager |
| **Sessions from other apps** | F6 | One reader for each app, and nothing depends on it |
| **Runs by the clock, or on a new file** | C5, C7 | They start recipes from outside a run |
| **The bench** | C8 | Its own runs, page and records |
| **Sound** | E9 | Libraries of its own |
| **A registry of MCP servers** | D7 | One more source for **Add Server** |
| **Outside agents over ACP, and other protocols** | B18, D9 | Each is a protocol by itself |
| **The screen and the pointer** | B19 | Its own portals, and a risk of its own kind |

Only the first two are in a step. The others are proposals, and this page does not ask for any of them.

**Try GNOME tools with a queued message.** The feature can describe and check its tools. The project owns its switch. The queue keeps the effective selection and the core rechecks eligibility after compact and when accepting the message. A later switch-on adds nothing to a saved selection. A switch-off that prevents honouring it holds the item. Once the run starts, keep its recorded eligibility through approval and resume, and check current grants at execution. Trace those decisions through [WP-511](step-27.md#wp-511-message-queuing-in-chats-and-agents) and WP-518 on paper. A separate feature folder is a good outcome if removal would spread these rules across the core.

## What stays in the core

**Each core subsystem has one owner and a folder of its own.** Name what it needs and the operations it offers beside the code. Check private imports by the same [rules](step-29.md#what-a-subsystem-offers) as for modules. Review new callers of shared code and new responsibilities in the [architecture report](step-29.md#the-architecture-report).

| Feature | Why |
| --- | --- |
| **Chats, and the agent's loop** with sub-agents, Compact, a session's plan and questions to the person | This is what modules are added to |
| **Approvals, rules and policy** | One place decides what is allowed. A module may bring a fact and never an answer |
| **Files, folders, commands and containment** | The guard itself. 68 files use it |
| **The git tool** | It works under the folders' guard and would take much of it along |
| **Changes and reverting** | Every tool that writes depends on it |
| **Outside MCP servers,** with signing in | They are how others extend Tureen today. Their tools pass through policy, search and approval like its own |
| **Projects, with their plans and tasks** | Sessions, drafts and runs each hold a link to a plan, and 58 files use projects. Claiming a task belongs in the transaction accepting the run. [Worktree creation](step-26.md#wp-491-a-session-in-a-worktree) follows separately and needs recovery if interrupted |
| **Skills themselves**, including reading, choosing, loading and writing one by an agent | Agents, recipes and folders rely on them. Only the places they come from stand apart |
| **Saved agents** | A way to start an agent, used wherever one is started |
| **Ollama, OpenAI-compatible hosts and System One** | Ollama is the default type. Most other types are built on the second, and decisions on the third |
| **Managing hosts and models, costs and limits** | They serve every host type |
| **Sessions, history, search, export, settings** | They serve every kind of run. Each kind hands in its own part |
| **Storage and database history** | The same numbered upgrades must run for every build, including one with a feature removed |
| **Notifications, attention, the activity window, Your Instructions, what is sent** | They report on or add to every run |
| **`fetch_url` and the host's web search** | The first is small once its address checks, which skills and signing in use, are shared. The second is part of a host type |
| **Tools called by hand** | The MCP server and recipes use the same kind of run |
| **Desktop search** | It is a process of its own already, in two files |
| **The command line, Markdown, the JSON view, Flatpak** | Shared by several features |

**`tools/tureen.py` holds seven tools of several features.** If their features move, `generate_image`, `decide` and `search_collection` go with them. `generate_text`, `list_models`, `view_image` and `read_result` stay.

## Database history

**The core owns the numbered upgrades permanently.** A feature may own the code that reads and writes its tables. Every schema change it needs joins the core's ordered migrations, with the SQL, callbacks and constants needed to run it available even when the feature is absent. Removing a feature must never remove, skip or renumber a migration, change the target version or drop its data.

Agent notes are the first test of this rule, after step 29. At `17a7a15c`, `database.py` imports two migrations from `notes_store.py`. Version 55 creates the notes table. Version 59 links a note to a project and deletes it with that project. The version follows the position in the list, and `search_reader.py` checks the database version before answering. Keep both migrations in their original positions and make their definitions independent of the removable code before extracting notes.

For that later trial use separate copies of synthetic data.

- Start both builds from empty databases and from versions 54 and 58. Compare migration order, final schema, version and search results.
- Open a database with existing notes in the reduced build. Reopen it in the full build and verify the notes survived. On another copy delete a project and check that its notes go with it and unrelated notes remain.
- Today `projects/list` and `projects/get` consult permission for `notes/list` before showing note counts. With that call absent, both project calls must still work and a marked command must still learn nothing about those counts.

Step 29 introduces no migration, user switch or support for uninstalling a feature. Its two trials use the [build checks in WP-569](step-29.md#wp-569-two-features-as-modules).

## What has to be decided on the way

| Question | With | Recommendation |
| --- | --- | --- |
| Which operations on notes must remain available to projects? | Agent notes | Keep [database history](#database-history) in the core. Specify how project counts, permissions and deletion work with and without the feature before moving it |
| What does a person see of a run whose kind is missing? | Model conversations | **Its title and a plain line,** never an error. This matters only once a module can be switched off |
| How do two sources of skills share installation? | Skills from GitHub | Each uses the shared service in `daemon/skills`. Neither imports the other |
| Can a person switch a module off? | After the first five | **Not decided here.** Step 29 has no switch |
| When is enough moved? | After the first five | **Stop when a move no longer makes the architecture clearer,** which means fewer hidden ties and one owner where there were several. The groups after the first have no date, because what the first five prove decides their form |
