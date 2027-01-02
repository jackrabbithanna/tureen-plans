# Which features should be modules

Written on 2027-01-01, beside [step 29's second version](step-29-rev2.md), which says [what a module is](step-29-rev2.md#modules). **Nothing here is built.** Only `notify` and SkillsMP belong to step 29. The three after them are agreed. Everything else is a proposal.

- **22 of today's features should become modules,** in the three groups below. They hold 134 of the 480 source files and about 48,000 of 206,000 lines.
- **The rest stays in the core,** and [the last table](#what-stays-in-the-core) says why for each.
- **What is still to be built** should start as a module where it can. [That list](#planned-features-that-should-start-as-modules) is short.
- **The order is by what each one teaches,** and then by how little ties it to the rest.

## How they were judged

A feature should be a module when all four hold:

1. Tureen without it still makes sense to a person.
2. It declares what it brings: a tool, a call, a page, a command, a host type or a kind of run.
3. No other feature needs its insides. What others use can move to the core first.
4. Work on it is mostly work on its own files.

**The figures** are from commit `17a7a15c`. Every source file was given to one feature or to the core. **Used by** counts the files outside a feature that import it, an import inside a function included. It is a lower bound: code that only names a feature is not counted. `notify` is imported by two files and joined on in about ten.

## The five that are agreed

| | Feature | Files, lines | Used by | What it teaches | What comes first |
| --- | --- | --- | --- | --- | --- |
| 1 | **`notify`** (step 29) | 2, 182 | 2 | A tool, a setting, a line in the timeline | The tools' declarations, WP-568 |
| 2 | **SkillsMP** (step 29) | 3, 717 | 3 | Engine calls, a key, a page, a command | Its calls as an object, WP-566 |
| 3 | **Inference Manager** | 1, 262 | 2 | A host type | The list of host types takes entries. A rule in `agent/summary.py` that names it becomes a fact the type states |
| 4 | **Model conversations** | 2, 1,491 | 3 | A kind of run, with its tab, its draft and its export | Its request leaves the one table in `engine/records.py`. `EngineTargets` leaves `comparison.py` |
| 5 | **Agent notes** | 9, 1,772 | 7 | Data of its own, and words added to an agent's request | A decision on [a module's tables](#what-has-to-be-decided-on-the-way) |

## Then those that follow a proven pattern

Each uses a form that one of the five has proved. **Move one when a step is about to work on it,** not for its own sake.

| | Feature | Files, lines | Used by | Follows | What comes first |
| --- | --- | --- | --- | --- | --- |
| 6 | **LM Studio** | 1, 219 | 2 | Inference Manager | The same rule in `agent/summary.py` |
| 7 | **Gemini** | 1, 1,212 | 2 | Inference Manager | Nothing more |
| 8 | **Anthropic** | 1, 1,166 | 2 | Inference Manager | Nothing more |
| 9 | **OpenRouter and Vercel,** as one | 5, 1,032 | 8 | Inference Manager | The account and the fallback models become things a host type may offer. Vercel uses OpenRouter's code, so they go together |
| 10 | **Comparisons** | 2, 1,404 | 6 | Model conversations | `EngineTargets`, which three other tabs use, goes to the clients' shared code |
| 11 | **Single responses** | 1, 178 | 2 | Model conversations | Its tab is inside `chat_view.py` and has to come out |
| 12 | **Images** | 9, 1,962 | 20 | Model conversations | Reading and shrinking pictures goes to `common/images`, which is about half of the 20. `generate_image` leaves `tools/tureen.py` and comes along |
| 13 | **Decisions** | 7, 2,331 | 10 | Model conversations | The form of questions and answers goes to `common`. `decide` leaves `tools/tureen.py` and comes along |
| 14 | **Quick ask,** with its shortcut | 3, 1,193 | 4 | SkillsMP | Which model it uses is asked by chats and by plan use, and stays in the core. The launcher takes its word from a list |
| 15 | **MCP servers from other apps' files** | 1, 652 | 2 | SkillsMP | The rule for a server's name stays in the core. **Add Server** gets a place for it |
| 16 | **Mathematics in replies** | 1, 254 | 1 | None yet | The Markdown view gets a place for what draws a block. Diagrams would be its second user |

## Then the large ones

These are worth the most, and most of them are tied to much else. **Each first becomes a folder with one way in.** Whether it then becomes a module is decided from what still reaches past that.

| | Feature | Files, lines | Used by | Why it should stand apart | What ties it today |
| --- | --- | --- | --- | --- | --- |
| 17 | **Tureen as an MCP server,** with agents over MCP | 8, 4,657 | 8 | It opens Tureen to other programs, and many people never will | The daemon starts it. Four other files borrow small widgets from `mcp_clients.py`, which can move |
| 18 | **Skills from GitHub and files,** with updates | 9, 4,212 | 12 | Skills work without it. SkillsMP is a source of the same kind | SkillsMP uses it, and a module may not use another. What they share goes to `daemon/skills` first |
| 19 | **Diagrams,** with a project's | 23, 4,771 | 21 | A 2.7 MB library and a helper process of their own | Plans, replies and saved agents all draw them |
| 20 | **Recipes** | 8, 4,174 | 24 | Their own form, tab, command and call family | Sub-agents, saved agents and projects read the recipe's form, which would go to `common` |
| 21 | **The knowledge library,** with web pages | 24, 9,189 | 51 | The largest feature that stands by itself, and the only one that needs the vector extension | Chats, citations, tools and `search_collection`. Half of the 51 are in the core |
| 22 | **OpenAI, with Sign in with ChatGPT** | 13, 4,844 | 20 | Sign-in, limits and a connection that no other host has | `storage`, `app_context`, the run and many widgets ask whether a host is a ChatGPT plan. Each such question has to become a fact the host type states |

## Planned features that should start as modules

| Feature | Where it is planned | Why |
| --- | --- | --- |
| **GNOME and GTK tools** | [Step 28](step-28.md) | Apart from the rest by nature. Step 29's [second review](step-29-rev2.md#stop-and-look) decides, on paper |
| **Pull requests on GitHub, and on GitLab** | [Step 26](step-26.md), WP-493 to WP-495 | Git works without them, and each server has an API of its own. The servers' page, signing in and the guard on git stay in the core |
| **llama.cpp and vLLM** as host types | [Proposals](package-proposals.md), E6 | They follow Inference Manager |
| **Sessions from other apps** | F6 | One reader for each app, and nothing depends on it |
| **Runs by the clock, or on a new file** | C5, C7 | They start recipes from outside a run |
| **The bench** | C8 | Its own runs, page and records |
| **Sound** | E9 | Libraries of its own |
| **A registry of MCP servers** | D7 | One more source for **Add Server** |
| **Outside agents over ACP, and other protocols** | B18, D9 | Each is a protocol by itself |
| **The screen and the pointer** | B19 | Its own portals, and a risk of its own kind |

Only the first two are in a step. The others are proposals, and this page does not ask for any of them.

## What stays in the core

| Feature | Why |
| --- | --- |
| **Chats, and the agent's loop** with sub-agents, Compact, a session's plan and questions to the person | This is what modules are added to |
| **Approvals, rules and policy** | One place decides what is allowed. A module may bring a fact and never an answer |
| **Files, folders, commands and containment** | The guard itself. 68 files use it |
| **The git tool** | It works under the folders' guard and would take much of it along |
| **Changes and reverting** | Every tool that writes depends on it |
| **Outside MCP servers,** with signing in | They are how others extend Tureen today. Their tools pass through policy, search and approval like its own |
| **Projects, with their plans and tasks** | Sessions, drafts and runs each hold a link to a plan, and 58 files use projects |
| **Skills themselves:** reading, choosing, loading, and writing one by an agent | Agents, recipes and folders rely on them. Only the places they come from stand apart |
| **Saved agents** | A way to start an agent, used wherever one is started |
| **Ollama, OpenAI-compatible hosts and System One** | Ollama is the default type. Most other types are built on the second, and decisions on the third |
| **Managing hosts and models, costs and limits** | They serve every host type |
| **Sessions, history, search, export, settings** | They serve every kind of run. Each kind hands in its own part |
| **Notifications, attention, the activity window, Your Instructions, what is sent** | They report on or add to every run |
| **`fetch_url` and the host's web search** | The first is small once its address checks, which skills and signing in use, are shared. The second is part of a host type |
| **Tools called by hand** | The MCP server and recipes use the same kind of run |
| **Desktop search** | It is a process of its own already, in two files |
| **The command line, Markdown, the JSON view, Flatpak** | Shared parts, not features |

**`tools/tureen.py` is no feature.** It holds seven tools of several. `generate_image`, `decide` and `search_collection` go with their features. `generate_text`, `list_models`, `view_image` and `read_result` stay.

## What has to be decided on the way

| Question | With | Recommendation |
| --- | --- | --- |
| How does a module keep tables? | Agent notes | **One numbered list of changes to the database stays,** and the module hands in its own. What was kept stays when the module is not there |
| What does a person see of a run whose kind is missing? | Model conversations | **Its title and a plain line,** never an error. This matters only once a module can be switched off |
| May a module use another? | Skills from GitHub | **No.** What two share goes to the core |
| Can a person switch a module off? | After the first five | **Not decided here.** Step 29 has no switch |
| When is enough moved? | After the first five | **Stop when a move no longer makes the next step easier.** The groups after the first have no date |
