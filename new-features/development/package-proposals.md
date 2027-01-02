# Package proposals: what could be built next

Written on 2026-12-19, the day step 10's last package landed. **This page is a list of options. Nothing on it is decided, nothing is cut into packages, and no code was written for it.** It gathers what steps 1 to 10 put off, left open or asked and did not have answered, what a fresh look at the app shows, and what a reading of the AI Interaction Atlas suggests. The user picks; the next step is then cut from the rows picked, on a page of its own. **[Step 11](step-11.md) was begun the same day** with a package of the user's own, WP-268, which is not a row here; its other packages may be picked from this page.

| Part | What it holds |
| --- | --- |
| [Where the project stands](#where-the-project-stands) | What is built, and what waits for the user |
| [How to read the options](#how-to-read-the-options) | The columns, the sizes, where each option comes from |
| [A. The release, and what a person first meets](#a-the-release-and-what-a-person-first-meets) | The gates, the store entry, a first run, accessibility |
| [B. The agent](#b-the-agent) | What an agent has elsewhere and Tureen's has not |
| [C. Recipes, schedules and the bench](#c-recipes-schedules-and-the-bench) | Recipes' missing forms, running by the clock, testing models |
| [D. MCP](#d-mcp) | OAuth, resources, prompts, the Flatpak |
| [E. Hosts and models](#e-hosts-and-models) | Local servers, cost, what each company's API still has |
| [F. Chats, history and knowledge](#f-chats-history-and-knowledge) | Branches, order in the history, import and export |
| [G. The desktop and the command line](#g-the-desktop-and-the-command-line) | Search, extensions, a login with no keyring |
| [H. From the AI Interaction Atlas](#h-from-the-ai-interaction-atlas) | The second reading the user asked for |
| [I. The source and its tests](#i-the-source-and-its-tests) | What slows every step; since 2027-01-01 also [Room to grow](#room-to-grow), one line of work from five of its rows |
| [J. Small faults and words](#j-small-faults-and-words) | One package of small things, as WP-221 was |
| [K. Asked and not answered](#k-asked-and-not-answered) | Rows that wait for the user's word |
| [Three shapes the next step could take](#three-shapes-the-next-step-could-take) | The lead's proposal |
| [Not proposed](#not-proposed) | What was decided against, and stays so |
| [How this was gathered](#how-this-was-gathered) | What was read, by whom, and what was not checked |

---

## Where the project stands

- **Steps 1 to 10 are built.** WP-10 to WP-267, schema 36, the suite green in CI at `ec5764b`; PR #41 is merged into `agentic-architecture`, and three commits of the user's follow it (the Agents tab's start, its split view, the README). PR #31, `agentic-architecture` into `main`, is open.
- **The release is 1.0.0, with no date.** The code says 0.21.0. [The gates](README.md#gates-before-a-release) are unchanged since step 9.
- **Two stop-and-looks of step 10 are the user's and not yet reported:** ["sub-agents"](step-10.md#stop-and-look-sub-agents) and ["the last"](step-10.md#stop-and-look-the-last). No real model has run the third part: every point of it is held by a scripted one.
- **Step 10 added a great deal in six days:** two host types, reasoning carried between turns, prompt caching, a PDF, web search, sub-agents, a plan, a project's instructions file, commands that keep running, a run's time limit. Much of what follows is the next row under one of those.

## How to read the options

- **Each option has a letter and a number,** so that it can be named in an answer ("A5, B1 to B3, D1").
- **Size** is S (under a day of agent work), M or L, as on the step pages. Every size is the lead's guess.
- **From** says where the option comes from: a step's Left open row ("7:2" is step 7, row 2), a plan page, a user page's "Not built yet", an experiment, the fresh look ("new"), or the Atlas.
- **Needs** names what must come first: another option, another machine, a key, an outside release, or the user's word.
- **An option marked ◆ is one the lead would take.** The reasons are under [the three shapes](#three-shapes-the-next-step-could-take).
- Nothing here repeats what is built. Where a page still says "not built" of something step 10 built, the page is out of date and [I12](#i-the-source-and-its-tests) lists it.

---

## A. The release, and what a person first meets

Tureen has grown from a chat window into an agent, a command and two MCP ends, and the parts a newcomer meets first have not followed. None of this is a feature. All of it is seen before any feature is.

| | Option | What is there today | Size | From | Needs |
| --- | --- | --- | --- | --- | --- |
| A1 ◆ | **A first run.** A page for a store with no host that answers: it looks for Ollama, LM Studio and Inference Manager on their usual ports, offers a key for a hosted company, and says in three lines what the tabs are. | A new store is given one host, `localhost:11434`, whether or not Ollama is there (`src/storage.py`). The empty chat says "Choose a model and enter a message". | M | new; [Inference Manager's open question](../../ubuntu-inference-manager-provider-type.md#open-questions) (offer it unasked when `localhost:8400` answers) | Nothing |
| A2 ◆ | **The store entry says what the app is.** The metainfo's description and screenshots for agents, the New Agent's tools, recipes, the two MCP ends, the command, quick ask and search. | The description and the four screenshots show chats, comparisons, model conversations and collections, pinned to the tag `0.20.0`. No picture of an agent, an approval or the Activity window. | S | new | The user's screenshots, on a real desktop |
| A3 ◆ | **A release workflow.** On a tag, CI builds the x86_64 and ARM bundles and attaches them with checksums. | Only `validation.yml`. A person on x86 builds from source: the bundle is built by hand on the Pi. [The page](../../release-flatpak-bundle.md) says the workflow "has not been written yet". | M | [release bundle](../../release-flatpak-bundle.md) | Nothing |
| A4 ◆ | **What leaves this computer.** One user page: what goes to which host, to a web search, to `fetch_url`, to an MCP server; that Tureen reports nothing home; what OpenAI, OpenRouter and Vercel keep, beside the two companies WP-255 covered. | `documentation/hosts-and-providers.md` has it for Anthropic and Google. No page says there is no telemetry. | S | new; WP-255 | The pages read at source, as WP-255 did |
| A5 ◆ | **An accessibility pass.** Orca on the timeline as a reply streams, on an approval card and on the Plan row; an approval answered by keyboard alone; the two attachment buttons without a tooltip; the style sheet looked at in high contrast. | 69 calls set an accessible property; nobody has gone through the window with a screen reader, and no page records one. | M | new | A person at a real desktop for the Orca part |
| A6 ◆ | **The shortcuts window and a way to the pages.** New Agent, stop, the composer, the history's search and quick ask in the shortcuts window; a Help item that opens the user's pages. | Twelve shortcuts, "New Conductor" among them and no New Agent. The nineteen pages of `documentation/` are reached from the repository alone. | S | new | Nothing |
| A7 | **What is new, after an upgrade.** The release's notes shown once at the first start of a new version. | In the About window only. | S | new | The release text ([WP-238](step-9.md#wp-238-the-release-entry)) |
| A8 | **Back up and restore, in the window.** The whole store written to one file and read back; said plainly beside the settings file, which carries no sessions, library or keys. | A backup is made before a schema change alone. | M | new; `documentation/data-and-upgrades.md` | Nothing |
| A9 | **The narrow window.** The Agents tab since its split view, an approval card and Preferences at phone width; and the least height, where 46 px of every page is cut off. | Narrow screenshots exist for chat, history and model conversation. | S to M | new; 9:25 | Nothing |
| A10 | **The catalogues' standing.** `po/README.md` brought up to date (it records a review of 715 messages at 0.14.0; there are about 2,960 now), and the words of approvals and refusals read by a speaker where one can be found. | Every catalogue is complete, filled with AI assistance, none read by a native speaker since. | S, and a person | new | People |
| A11 | **The gates that need other machines.** D2, D3 and D8 again on x86 Ubuntu and Fedora; Landlock's rule for Unix sockets on a 7.1 kernel; the headless keyring (D11's steps A to E). | Open since step 7. CI's x86 runners could carry part of D2 and D3 as a job; that was not looked into. | M | [the gates](README.md#gates-before-a-release); 9:1 | Other machines, or a CI job |
| A12 | **The gate "Checking".** The schema's and the protocol's lists read against the tests item by item. | "Nobody has read the two lists against the tests item by item since" steps 1 and 2. | S | [the gates](README.md#gates-before-a-release) | Nothing |
| A13 | **The release's own rows:** the number, the date, the metainfo entry, the README's statement, the old line's last release, Flathub. | Drafted on [WP-238](step-9.md#wp-238-the-release-entry). Flathub's policy forbids an AI tool opening the submission: that part is the user's by rule. | S | the gates; 9:2, 9:34 | The user |

## B. The agent

Step 10's question was what an agent has elsewhere. These are the rows it left, and three things it did not ask about (B4 to B6).

| | Option | What is there today | Size | From | Needs |
| --- | --- | --- | --- | --- | --- |
| B1 ◆ | **A plan the person approves before work begins.** A run that reads and plans, shows the plan, and writes nothing until the person says go; the plan can be sent back with words. **Taken into step 12 on 2026-12-20:** [WP-285](step-12.md#wp-285-a-plan-approved-first). | `update_plan` keeps a plan nobody approves ([WP-265](step-10.md#wp-265-a-plan-the-agent-keeps)). | M | 10:30; `agents.md` "Not built yet" | Nothing |
| B2 ◆ | **Approve with edits.** The card's arguments made editable; the policy is applied again to what was changed. The protocol left room: "it would be one more option". | The card shows the arguments read-only. | M | 4:7, 7:2; [the protocol's Q7](../engine-protocol.md#open-questions) | Nothing |
| B3 ◆ | **A run's changes, looked at as one.** One view of every file a run changed, with its diff; Revert All for a run that is not the newest; `tureen revert`. **Taken into step 17 on 2026-12-26:** [WP-376](step-17.md#wp-376-what-a-run-changed-kept-and-compared), [WP-377](step-17.md#wp-377-a-runs-changes-in-one-view). | A diff on each call's card. Revert All for the newest run, from the window. | M | 9:8, 7:22; `os-agent.md` "Not built yet" | Nothing |
| B4 ◆ | **Instructions of the person's own, and a memory.** A file of the person's for every project, beside `AGENTS.md`; and notes an agent may write and read across sessions, kept where the person can see, change and empty them. **Taken into step 17 on 2026-12-26,** with H6: [WP-373 to WP-375](step-17.md#the-packages). | `AGENTS.md` in the working folder alone. Nothing is remembered between sessions but approval rules. | M | 10:30; new | The Atlas's rule for it is at [H6](#h-from-the-ai-interaction-atlas) |
| B5 ◆ | **Skills.** Folders of instructions with a `SKILL.md`, named to the model by a line each and read when it asks, as Claude Code, Codex and goose now read them. Another's words, as a project's file is: they widen nothing. **Taken into step 13 on 2026-12-20:** [its page](step-13.md). | Nothing. A recipe is the nearest: a whole task, not a piece of knowledge. | M | new; 10:25 (agent files as other tools read them) | A reading of the format at source |
| B6 | **Hooks.** A command of the person's run before or after a tool's call, or at a run's end (a formatter, the tests, a notice), under the run's own containment and policy. | Nothing. A recipe's check is the one command Tureen runs by itself. | M | new | A design: what a hook may refuse |
| B7 | **A sub-agent's next rows:** a budget, a time or a call limit for one child; children of children, by a setting; the person writing to a child; a child given its parent's history. | Limits are the run's; one level; what the person sends goes to the orchestrator; a child begins with its task. | M each | 10:24, 10:26, 10:27 | The user's report of the stop "sub-agents" |
| B8 | **A work tree for each child.** Each agent of a run in a git work tree of its own, joined at the end. | Agents in one folder take turns ([WP-260](step-10.md#wp-260-agents-in-one-folder)); the git tool refuses a linked work tree. | L | 10:27 | After step 26 (the user, 2026-12-30): there a session gets a work tree of its own first, as proposed, and a sub-agent's follows once that has shown that it works |
| B9 | **A sub-agent as a session of its own,** linked to its parent, so that it can be carried on by hand. | Inside its parent's run (decision 29). | L | 10:22 | The user: "an option for later" |
| B10 | **An agent's run as a tool,** for a client of Tureen's MCP server and for `tureen tools call`. **Taken into step 16 on 2026-12-24:** [WP-359](step-16.md#wp-359-an-agents-run-as-a-tool). | Nothing starts a run but a person and a parent. | L | 10:23; 5:2; B7 of [the open questions](../open-questions-before-development.md) | Who answers its questions, what it may spend, which folders |
| B11 | **Roles the person adds.** `roles/add`, `remove` and `rename`, and a place in Preferences. | Three calls: list, set, clear. "No role can be added yet." | M | 4:12; [Conductor](../conductor.md) | Nothing |
| B12 | **One count for a reply that said nothing.** A second in a row of any of the four kinds fails the run; and a loop inside one reply seen as it streams. | Each of the four marks has its own "once": a model that alternates runs to Maximum turns. | S, and M for the loop | 10:34, 10:2 | The user's word (10:34 was theirs at a stop) |
| B13 | **A context size the person gives,** for a host that reports none. **Taken into step 14 on 2026-12-24:** [WP-323](step-14.md#wp-323-a-context-size-the-person-gives). | No check, warning or summary there: Inference Manager and a plain OpenAI-compatible host. | S | 4:18; `agents.md` | Nothing |
| B14 | **The small rows of the Agents tab:** an Approve button on a notice; an editor for the default instructions, the setting `agent.system_prompt`, which Preferences does not show (a tab's own instructions have had a page of their own since [WP-272](step-11.md#wp-272-saved-agents-in-the-window): corrected on 2026-12-20); the cap in use shown beside the context's fullness. | Each listed as not built. | S each | `agents.md`; 10:4 | Nothing |
| B15 | **The desktop tools:** `notify`, `open`, and the clipboard read and set. "Safe by comparison with `shell`." **`notify` alone taken into step 17 on 2026-12-26:** [WP-372](step-17.md#wp-372-an-agent-sends-a-notification). | Not built; no `tools/desktop.py`. | M | 7:12, 8:4; [GNOME phase 4](../gnome-desktop-integration.md#phases) | Nothing |
| B16 | **A terminal.** A pseudo-terminal for a command, and a view of it the person can type into. | A pipe, input asked about every time ([WP-266](step-10.md#wp-266-commands-that-keep-running)). | L | `os-agent.md`; 10:29 | VTE in the runtime, to be looked at |
| B17 | **Containment's open rows:** a scope for an uncontained command, so its children end with it (`systemd-run --user --scope`, "proposed, not run"); a time limit on the host's side of bubblewrap; fetch, pull and push in the Flatpak; a real pnpm tree. | Each kept or later. | M each | 7:7, 7:14, 7:15, 7:5; D8 | Measured first; pnpm needs the user's word |
| B18 | **Outside agents over ACP.** Claude Code, Codex, goose or Pi driven from an Agents tab, their permission requests drawn as Tureen's cards. | Answered yes on 2026-11-27 (B6), "when is not set". | L | [the OS agent's page](../os-agent-computer-tools-use.md#phases); [build or reuse](../decisions/agent-engine-build-or-reuse.md#still-open) | ACP's version 2, a preview then; a reading of it today |
| B19 | **The screen and the pointer.** Screenshots and input through the portals, a new risk class asked every time. | Designed, later (B9). | L, the largest here | [the OS agent's page](../os-agent-computer-tools-use.md#seeing-and-controlling-the-screen-later) | A model good at placing clicks; a real desktop |
| B20 | **Commands over SSH,** and a container as a place to run them. | Later; an idea from Alpaca. | L | 7:4 | A design |
| B21 | **The built-in agent's defaults made editable:** **Agent**'s tools, instructions and the rest changed in place, as a saved agent is. Added on 2026-12-19, from [step 11's answer 11](step-11.md#answered-on-2026-12-19); reworded on 2026-12-20, step 11 having made one kind of agent where there were two. | Preferences sets its limits; its instructions are the setting `agent.system_prompt`, which Preferences does not show (corrected on 2026-12-20: this row said Preferences set them), and its default tools are code. Since step 11 a saved agent is the way to start from other settings. | M | step 11 | Step 11's saved agents |
| B22 | **A place to manage saved agents.** One list of every saved agent, each with its description and its settings in short (model, Thinking, tools, recipes, roles, allowed models, settings, instructions), where an agent's name and description are changed in place, an agent is deleted, and its settings are changed without a tab of a run: an editor with the tab's own pages (the model and Thinking, Tools, Sub-agents, Models, Asking, Instructions) and no task or folders, kept with `agents/put` and its checks. Where the list lives (a window of its own, a page of Preferences, or the Agents section's page while no tab is open) and whether the editor is a tab in a mode of its own or a dialog are the package's to design. The built-in **Agent** could head the list, its settings the defaults, so that B21 is built with it. Added on 2026-12-20 at the user's word. | The sidebar's Agents section lists them by name, with Rename…, Duplicate, Export… and Delete…. A description is given only at Save as Agent…, and changed after only by exporting the file, deleting the agent, editing the file and importing it. Settings are changed by choosing the agent in a tab, changing it there and Save Changes. `tureen agents show` prints one. | M; L if the pages are drawn a second time outside a tab | the user, 2026-12-20 | Step 11's saved agents (built); with B21, B21's design |

## C. Recipes, schedules and the bench

| | Option | What is there today | Size | From | Needs |
| --- | --- | --- | --- | --- | --- |
| C1 ◆ | **A recipe's everyday rows:** Run Again from the history; a host and a model for one run (`--host`, `--model`, and on the form); a recipe run inside a session that is open; the Recipes section narrowed by the sidebar's search. | A recipe's session reopens as a plain Agents tab; a prompt recipe always uses `orchestrator`. | M | 4:23, 4:24, 4:26; `recipes.md` | 4:30 answered with it (a model chosen on the form lasts for the session) |
| C2 | **An editor for a recipe's steps and its check.** | Export the JSON, edit it, import it. | M | `recipes.md` | Nothing |
| C3 | **The forms not built:** fixed steps with the New Agent's tools; a prompt with some steps fixed; a recipe that calls a recipe; a date variable; a recipe of fixed steps as a sub-agent. | Prompt recipes and step recipes of Tureen's own tools. | M each | 4:1, 9:5, 10:28 | Nothing |
| C4 | **Branches and loops.** A step taken on a decision's answer, a bounded loop, one step for each of a list. | [Conductor's phase 4](../conductor.md#phases), not built. | L | 9:5 | C3's fixed steps first |
| C5 ◆ | **A run by the clock.** A recipe given a time in the window; Tureen writes the systemd user timer and lists what is scheduled, the last result of each, and what waits for an answer. | "Use cron or a timer" on `command-line.md`, and a note that logged out it "has not been tried". | L | 3:3, 4:15, 9:10; [what Tureen could be known for](../../tureen-differentiation.md) | C6 |
| C6 ◆ | **A login with no keyring, measured and served.** D6 and D11 run as written; then a key by variable or `--key-file`, and the second lock where there is no runtime folder. | "A later package, after D6 is measured." The steps for the user are on D11's page. | M | [the command's page](../tureen-cli.md#keys-without-a-keyring); [the process model](../decisions/process-model.md#still-open) | A second machine for step C; the user's word |
| C7 | **A run started by something that happens:** a file that appears in a folder, at first. | Nothing. | M | new; the Atlas's "Webhook Listener" | C5's list of what runs unattended |
| C8 | **The bench.** One task, a list of models, on a schedule or by hand; each result judged by a recipe's check or a decision model; a table of who passed, how long and at what cost, kept over time. The page of 2026-11-25 names it first among what Tureen could be known for, and "agent work" was chosen over it on 2026-11-27. | The parts: recipes, the command, comparisons, decisions, cost. No table. | L | [what Tureen could be known for](../../tureen-differentiation.md); B12 | C1's model for one run; [H3](#h-from-the-ai-interaction-atlas) feeds it |

## D. MCP

| | Option | What is there today | Size | From | Needs |
| --- | --- | --- | --- | --- | --- |
| D1 ◆ | **Signing in to a server with OAuth.** The authorization flow of the specification, the tokens in the keyring. **Taken into step 16 on 2026-12-24:** [WP-357](step-16.md#wp-357-signing-in-to-an-mcp-server). | "The server … asks to sign in (OAuth), which Tureen does not do yet." The Flatpak, which has HTTP alone, reaches only servers that take a token in a header. | L | 6:1; [MC7](../decisions/mcp-sdk-or-own-code.md#still-open) | **The one thing that reopens "own code or the SDK" for the client:** that decision first |
| D2 ◆ | **A server's resources and prompts.** A resource attached to a chat as a file is; a prompt offered in the composer. **Taken into step 17 on 2026-12-26:** [WP-366 to WP-369](step-17.md#the-packages). | Tools, a server's questions (forms) and roots. The server's stated abilities are kept and "not yet used". | M | 6:2; [the client's phases](../mcp-client.md#phases) | Nothing |
| D3 | **Sampling, a web address a server asks to open, roots told as they change, the first form's GET stream.** | Later, each. | M | 6:2, 6:11, 9:6 | Sampling is a `generate_text` under the policy, off to begin with |
| D4 | **stdio servers in the Flatpak.** | Not there. Most local servers are stdio, and the Flatpak is how most people will have Tureen. | L | 6:3, 7:8; CF4 | A profile with the network and the package managers' folders, measured |
| D5 | **Tureen's server gives more:** collections and their documents as resources; recipes as prompts; an output schema for each tool; a list of models for each client. **Taken into step 17 in part on 2026-12-26,** the documents and two tools' schemas: [WP-361 to WP-365](step-17.md#the-packages). | Six tools; `resources/*` for artifacts alone. | M | 5:1, 5:6, 5:7; [the server's phases](../mcp-server.md#phases) | Nothing |
| D6 | **`compare`, `converse` and collection management as tools,** for an agent and for an outside client; a tool's inner text streamed into its card. **Taken into step 17 in part on 2026-12-26,** an agent adding to collections and the live text: [WP-370](step-17.md#wp-370-an-agent-adds-to-a-collection), [WP-371](step-17.md#wp-371-live-text-in-a-tools-card); `compare` and `converse` left out. | Later since step 2. | M | 2:4, 4:6, 4:14, 5:2 | Nothing |
| D7 | **The registry.** Servers found and added from the official registry, each shown with what it asks for. | Import and export of a list in Claude Desktop's form. | M | new | D1 for most hosted ones |
| D8 | **Small rows:** a proxy for a server over HTTP; `mcp_client.max_tools` in Preferences; a removed server's log; `servers/list` giving an address's user and password to any reader (9:20); who approved an outside call, shown. | Each kept or later. | S each | 6:12, 9:20, 5:15 | Nothing |
| D9 | **The other protocols:** A2A and AG-UI on the HTTP listener, an OpenAI-form endpoint (the "local model router"), MCP over ACP. | Later, "none asked". A2A 1.1 and ACP 2 were unreleased when the pages were written. | L each | 5:3, 6:6; B15 to B17 | A reading of where each specification stands today |

## E. Hosts and models

| | Option | What is there today | Size | From | Needs |
| --- | --- | --- | --- | --- | --- |
| E1 ◆ | **LM Studio's models managed.** Load and unload, what is loaded shown as running, `ttl` as keep-alive, and the context size set by loading with it. **Taken into step 16 on 2026-12-24,** without `ttl`: [WP-355](step-16.md#wp-355-lm-studios-models-loaded-and-unloaded). | `show_model` alone. A person cannot set a context size for LM Studio from Tureen. | M | [phase 6](../../multiple-providers.md#6-lm-studio-model-management-optional) | The test server is there (10.0.0.136); whether the route takes `ttl` is asked first |
| E2 ◆ | **Cost where a chat is.** A reply's cost beside its figures in a chat, a comparison and a model-to-model conversation; a total for a session; then spending by host and model over days, from what is stored. | An agent's run has it ([WP-106](step-4.md#wp-106-cost-and-context)); the pages say a chat's replies report none. | M, and M for the view over time | [phase 7](../../multiple-providers.md#7-response-cost-estimate-optional); new | To be read in the source first: WP-251 priced cached tokens since |
| E3 | **Prices for the three direct hosts.** A dated table, or figures the person types. | Cost is unknown on Anthropic, Gemini and OpenAI, so `limits.cost_budget` does not count them. | M | 10:15; [Conductor's open question](../conductor.md#open-questions) | The user: decision 21 said no table. E2 is half a feature without it |
| E4 | **A PDF and web search where they are not yet:** a PDF on an OpenAI host and through a gateway, web search on an OpenAI host; a PDF's text taken out for a model that reads none; a PDF a tool returns. **Taken into step 14 on 2026-12-24,** but for a PDF a tool returns: [its page](step-14.md). | Anthropic and Gemini. "Each is a flag on a type that is already there." | M | 10:18; [Anthropic's page](../../anthropic-provider.md#not-in-this-type-yet) | An OpenAI key is there |
| E5 | **Inference Manager's next rows:** what is installed and what could be, with the command to copy; installing from Tureen, natively; capabilities for a far server; names grouped by provider in the picker (OpenRouter's `vendor/model` gains by it too). | A host type; none of these. | S to L | [its phases](../ubuntu-inference-and-warty.md#phases) | The dev machine holds two small models; large ones end the desktop |
| E6 | **llama.cpp and vLLM as host types.** | Added as plain OpenAI-compatible hosts. | M | [phase 3c](../../multiple-providers.md#3c-llamacpp-and-vllm-types-when-a-server-is-available) | A server of each: there is none |
| E7 | **A model that cannot is told so before it is asked.** Images sent to a model that sees none, a `decide --image` that is no image, a schema for the single response; tool switches that go grey by model and not by host. | Sent all the same, and the host refuses. | M | 3:14 to 3:16, 2:17 | Nothing |
| E8 | **Another model when one fails.** A second choice for a role, taken when the first host does not answer or refuses for its rate; the reply says which answered. | Anthropic's own fallback after a refusal ([WP-245](step-10.md#wp-245-anthropics-refusals)). Any other failure fails the run. | M | new; the Atlas's "Model Portability" | Nothing |
| E9 | **Sound.** A recording or a video attached where a model takes one (Gemini, OpenAI); speaking a message; a reply read aloud. | Pictures, text and a PDF. Voice was "out of scope" in 2026-11 for its dependencies. | L | 10:12; new | A choice: a host's transcription, or a local model |
| E10 | **What each company's API still has.** **Read again and taken into step 16 in part on 2026-12-24:** [its page](step-16.md), with what was left. As first listed: batches at half the price; an hour's cache; the newer search, fetch and code tools; sign-in without a key; Bedrock and Vertex; a decision on an Anthropic host; the gateways' own decisions endpoints. | Each listed on the type's page as not in it. | S to L each | 10:10 to 10:14, 10:16 | Each a key or an account |
| E11 | **Model-to-model conversations with more than text:** images, a collection, tools. | Text alone since the first release of the kind. | M | [its page](../../model-to-model-conversation.md) | Nothing |
| E12 | **An Ollama model made in Tureen,** from a Modelfile with instructions and settings. | Pull, delete, unload, and the Modelfile shown. | M | new | Nothing |
| E13 | **Tools loaded later, the host's own way, on Anthropic.** A run with many outside tools sends them all marked `defer_loading`, and `find_tools` answers with `tool_reference` blocks; the model then calls a found tool by its own name, and the host holds the arguments to the schema. Added on 2026-12-31 from [WP-454](step-24.md#wp-454-found-tools-and-the-cache)'s measurement; [the details](#tools-loaded-later-the-hosts-own-way-on-anthropic-and-openai). | Since step 24 a found tool is called through one fixed tool, `call_tool`, on every host, which keeps the cache and leaves the schema to Tureen's own check. | M | 24: WP-454, way C | E14 decided with it: one design for both. A session that changes its host between runs |
| E14 | **The same on OpenAI's Responses API,** for an API key and for the ChatGPT plan: the host's `tool_search` tool, run by the client, in `find_tools`' place on the wire, answered with the definitions. [The details](#tools-loaded-later-the-hosts-own-way-on-anthropic-and-openai). | As E13. | M | 24: WP-454, way C | A trial on the ChatGPT plan's route, which needs the user's sign-in; GPT-5.4 and later |

### Tools loaded later, the host's own way, on Anthropic and OpenAI

Written on 2026-12-31, when the user chose way B for [WP-454](step-24.md#wp-454-found-tools-and-the-cache) and asked that way C's handling for these two hosts be kept here. **Nothing of it is built.** Rows E13 and E14 above.

**Why it would be built.** Way B keeps the cache on every host, and the model writes a found tool's arguments inside `call_tool`, checked by Tureen after it wrote them. With the host's own way the model calls the tool by its own name and the host holds the arguments to the schema as it writes them. The cache is kept as well. What it adds over way B is that hold on the arguments, and a call that reads as any other.

**What was measured,** by direct requests with no Tureen in them, on 66 made-up tools and one task that needs five (figures on the step's page):

| Host, model | Read from the cache after a search | First request |
| --- | --- | --- |
| Anthropic `claude-haiku-5-5` | all that the request before it sent, at each of four searches | 4,488 tokens |
| OpenAI `gpt-5.6-luna`, Responses | all of it, at each of five searches | 3,404 tokens |

**Anthropic (Messages API).**

- **Every request sends every outside tool the run may use,** each with `"defer_loading": true`. They are not in the model's context until loaded, and the list is the same bytes in every request. At least one tool must not be deferred; a deferred tool takes no `cache_control`; 10,000 at most.
- **`find_tools` stays Tureen's own tool** and answers with a `tool_result` whose content is `{"type": "tool_reference", "tool_name": "…"}` blocks. The API puts the definitions in at that place of the conversation. So the result as Tureen keeps it has two forms: the references for this host, the definitions for a person and for any other host.
- **The model then calls the tool by its name,** as any tool. Policy, question and record need nothing new.
- **Models:** Claude 4.5 and later, by the host's page. No beta header.

**OpenAI (Responses API).**

- **The host's own tool type takes `find_tools`' place on the wire:** `{"type": "tool_search", "execution": "client", "description": …, "parameters": {…}}`. The model's search arrives as an item `tool_search_call`, not as a function call.
- **Tureen answers with an item `tool_search_output`** that holds the definitions (`"tools": [{"type": "function", "name": …, "description": …, "parameters": {…}, "defer_loading": true}]`). The tools need not have been in the first request.
- **The model then calls the tool by its name.** In the trial the call carried no `namespace`, where the host's guide shows one equal to the name: both must be read.
- **Both items stay in the conversation** and are sent again as they were, or the host refuses the request.
- **Models:** `gpt-5.4` and later by the guide, not `gpt-5.4-nano`.
- **Two more things the host has,** not tried: an `additional_tools` item that adds tools after the conversation began, and `tool_choice` with `allowed_tools`, which sends every tool always and lets a part be called.

**What would have to be built.**

- **In each of the two providers,** the tools held back as the host wants them, and the search's call and answer in the host's shapes, on a request and when the conversation is sent again. For OpenAI in both of its types: `openai_platform` and the ChatGPT plan's.
- **One record of a search in the log that both shapes and way B's are made from,** so that a session can change its host between runs. A conversation that holds one host's items cannot be sent to another as it is.
- **Which way a run takes** is chosen by its host and model at its start and kept for the run: the host's own way where the model has it, `call_tool` elsewhere. `call_tool` stays for every host without it: chat completions, so OpenRouter's and Vercel's usual routes, and the local servers.
- **`find_tools` in the window and the log** stays one tool with one name, whatever the wire calls it.

**Not known.**

- **The ChatGPT plan's route** was not tried: that needs the user's sign-in. It is the route the user tests on.
- **Whether a small model searches as well** with the host's tool as with Tureen's own description.
- **Anthropic:** whether a deferred definition that is new in a later request, a tool accepted in the middle of a run, keeps the cache.
- **OpenAI:** whether an `additional_tools` item would serve better than `tool_search`, and which models take it.
- **Gemini** has the same in its Interactions API as a preview, and **OpenRouter** a beta that passes `defer_loading` on: neither was tried, and each would be a row of its own.

**How it would be proved:** the lists and items sent, by scripted hosts; then one real run for each host, with the cache's figures by reply beside way B's.

## F. Chats, history and knowledge

| | Option | What is there today | Size | From | Needs |
| --- | --- | --- | --- | --- | --- |
| F1 ◆ | **A chat continued from an earlier turn, as a new chat.** The small half of branching: the history up to a turn copied into a session of its own. | Earlier versions are kept and can be read; nothing can be sent from one. | M | 9:4; [the scope's page](../decisions/re-architecture-scope.md#still-open) ("branching … is larger and is not designed now") | Nothing |
| F2 | **Branches, both alive.** A tree of a chat's turns and a way to move between siblings. | Not designed. | L | 9:4 | F1 first, and a design |
| F3 | **Run Again and Edit outside a chat:** an agent's session, the single response, the command. | A chat alone (decision 5 of step 9). | M | 9:4 | Nothing |
| F4 | **Order in the history.** Folders or labels, an archive, several sessions deleted at once. | Pin, rename, delete. | M | new | A schema change |
| F5 | **A search that finds more.** By date, kind and model; in a tool's results; and by meaning, with the embeddings Tureen already has. | Titles and messages by the start of a word. | M | new | Nothing |
| F6 | **Sessions brought in:** from ChatGPT's, Claude's and Open WebUI's exports, and from the 0.21.0 line's backup, which the new store did not carry over. | None. The old line's last release "offers an export" and nothing reads it. | M | new; 9:2 | The old line's export form, which is a gate |
| F7 | **Sessions taken out:** HTML or print; an agent's session with its calls in a form a person reads; a `tool` session. | Markdown and JSON. | M | new; 3:22 | Nothing |
| F8 | **What a reply can draw:** a Mermaid or Graphviz diagram; a code block saved to a file. | Tables, mathematics, highlighting, copy. | M | new | A renderer that needs no network |
| F9 | **A long text beside the chat,** which the model changes in place and the person edits. | Nothing. | L | new; the Atlas's "Edit Content" | A design |
| F10 | **Instructions kept and named,** chosen in any tab. | A session's own setting. | S to M | new | Nothing |
| F11 | **Knowledge's standing rows:** a search of 50,000 vectors takes about half a second, where every other measured action takes under ten milliseconds; a collection on a Claude model never reads its history from the cache ([K4](#k-asked-and-not-answered)); `--collection` on `tureen chat` and a web page added from the command; search by a picture; sound embedded. | Each as written. | S to M each | [the validation's page](../../stabilization-validation.md); 3:8; [later passes](../../multi-modal-embeddings.md#later-passes) | Nothing |
| F12 | **Two windows.** A second window; a tab that follows a run another client started in its session. | One window. An edit of a turn replaced elsewhere is stored as a new turn. | M | 9:18; new | Nothing |
| F13 | **What no view draws:** a `tool` session; a rejected run's message in a reopened session; every image of a `generate_image` call. | Listed since step 1 and step 2. | S each | 9:9, 2:15; the checklist's exceptions | Nothing |

## G. The desktop and the command line

| | Option | What is there today | Size | From | Needs |
| --- | --- | --- | --- | --- | --- |
| G1 | **More in desktop search:** an "Ask Tureen" result that opens quick ask with the words typed; collections; recipes, with one started from the result. | Sessions. | M | 8:1 | Nothing |
| G2 | **The Files extension:** "Ask Tureen about this file". A package of its own; it cannot ship in the Flatpak. | Open With, for the listed types. | M | 8:4; [GNOME phase 4](../gnome-desktop-integration.md#phases) | A second thing to package |
| G3 | **The Shell extension:** what runs and what waits, in the panel. JavaScript, reviewed for each Shell release. | Notices. | L | 8:4 | "A project of its own" |
| G4 | **Quick ask's second look.** | Waits for Warty's design, expected in January 2027. | ? | 8:3, 9:3 | Canonical |
| G5 | **The command's rows:** `--continue` for `tureen run`, and the newest session with no id; one object at the end for `--json`; model names completed; `default_model` set by a command; `history show` marking a replaced turn; zsh's and fish's completion run in CI. | Each kept. | S each | 3:6, 3:12, 3:19, 3:26, 4:13, 9:15 | Nothing |
| G6 | **A notice that says more:** which session and which command asks; Open from a cold start that lands on the run. | Kept twice (4:19, 4:20). | S | 8:8 | Nothing |

## H. From the AI Interaction Atlas

The user asked, as a second part of this work, for a reading of [the AI Interaction Atlas](https://ai-interaction.com/) (the repository as cloned, at `34e2f27`). It is a vocabulary and not a product: 23 things an AI does, 24 a person does, 22 a system does, 38 constraints, the surfaces, and seven worked templates, each with a risk, a tip and what to avoid. It is Apache-2.0; nothing of it is copied here.

**What it confirms.** Read against it, Tureen already has most of what the Atlas asks of an agent that acts: a stop, a review before a change, a way back (Revert), limits on cost, time and turns, a record of who allowed what, and models that can be exchanged without the task changing. Its template "Tool-Using Agent" has nothing Tureen lacks.

**What it shows missing** is mostly on the person's side of the table: Tureen has many ways for a person to *permit* and almost none to *judge* or to *teach*. Each row names the Atlas's entry.

| | Option | The Atlas's entry | What is there today | Size |
| --- | --- | --- | --- | --- |
| H1 ◆ | **Check this answer.** One click on a reply: a second model, or a decision model, is given the reply and what it was drawn from (the passages, the fetched pages, the PDF) and says, claim by claim, what the sources bear out, with the place. | *Verify*: "Cite evidence sources directly"; *Synthesize*, to avoid: "No way to trace claims back to sources". | The parts, and nothing that joins them: `generate_text`, `decide` with probabilities, passages labelled `[S1]`. No other chat app has decision models to do this with. | M |
| H2 ◆ | **Suggest a rule from what was allowed.** Where the same kind of call was allowed by hand several times, Tureen offers the rule, and names the approvals it rests on. Never made unasked. | *Harvest*: "Every discovered pattern must link to specific source decisions"; *Delegate Authority*. | Rules come from a card's "Always" and from an import. The approvals are all in the store. | M |
| H3 ◆ | **Say which was better.** In a comparison, mark the better column; on any reply, a mark of good or bad with a word. Kept in the store, sent nowhere, shown by model over time. | *Choose Winner*, *Provide Feedback*, *Flag Content*; *Evaluate Model*. | Nothing: a comparison is looked at and closed. It is the bench's ([C8](#c-recipes-schedules-and-the-bench)) cheapest input. | S to M |
| H4 | **What this run may do, on one card, before it starts.** The folders, the tools, the rules that will apply and the limits, as the policy reads them; and a rule that ends by itself after a time. | *Delegate Authority*: "spending caps, scope limits, time windows"; variant `revoke_delegation`. | `tureen run --explain` prints it for a command. The window shows the pieces in four places. No rule expires. | M |
| H5 | **A run that changes nothing.** The agent works on a copy; at the end the person sees one diff and takes it whole, in part, or not at all. With B1 and B3 it is one design: look first, then let it happen. | *Act*: "Implement emergency stop and simulation mode"; to avoid: "No rollback mechanism". | Ask Before Writing asks at each change; Revert undoes after. Nothing gathers. | L |
| H6 | **A memory the person can see, correct and empty.** The Atlas's rule for B4: what was learned is shown with where it came from, and one action forgets it. | *Adapt*: "Allow profile reset and show adaptation controls"; to avoid: "No transparency in what's being learned". | See B4. | with B4 |
| H7 | **How old is this.** A passage shown with the day its document was read; a web page in a collection read again on request; a fetched page's time on its card. | The constraint *Data Freshness / Recency*: "Stamp values with an as-of timestamp". | The dates are stored. Not looked at: whether any view shows them. | S to M |
| H8 | **A source that can be followed.** `[S1]` in a reply opens its passage; the score beside it, with the words Tureen already tells the model ("scores are not confidence"); web search's sources kept in an export. | *Retrieve*: "Allow filtering and show relevance scores"; *Source Citation*; *Data Provenance*. | The labels are asked of the model. Not looked at: how far the window follows them. | S to M |
| H9 | **Ask the person when the model is unsure.** A recipe's step on a decision whose score is under a number stops and asks. | The constraint *Confidence Threshold*: "Route low-confidence to human review". | Decisions give the score. A recipe cannot branch ([C4](#c-recipes-schedules-and-the-bench)). | with C4 |
| H10 | **Many documents, one question, a table.** A schema and a folder of files or a collection; one row for each, a person's look at the doubtful ones, a CSV out. Where the company has a batch API, at half the price. | The template *Document Extraction Pipeline*; *Extract*; *Validate Data*. | Structured output for one request; a PDF in a chat. | L |
| H11 | **Change the reply, and go on from it.** The person edits what the model wrote; the turn is marked as edited and the history carries the edit. | *Edit Content*. | Edit is for the person's own message. | M |
| H12 | **Ask about this part.** Text chosen in a reply is quoted into the composer. | *Annotate & Mark Up*. | Copy. | S |
| H13 | **Who wrote this commit.** A setting for whether a commit the git tool makes carries a line that names the model; off or on, the person's choice, said in the tool's page. | The constraint *Attribution Required*: "add co-author tags". | Not looked at: what `commit` writes today. Flathub's policy makes the question a live one for projects that use Tureen. | S |
| H14 | **Told once what a hosted model is sent.** The first request to a hosted company's host says, once, what goes and what the company keeps (A4's words), and is remembered for the host. | *Grant / Revoke Consent*; the constraints *User Consent* and *Privacy Preserving*. | The user's page, for two companies. | S, with A4 |

The Atlas's *Scheduled Timer* and *Webhook Listener* are C5 and C7; its *Voice Command* is E9; its *Organize & Label* is F4.

## I. The source and its tests

Nothing here is seen by a person who uses Tureen. Each has cost a package time, some more than once.

| | Option | What is there today | Size | From |
| --- | --- | --- | --- | --- |
| I1 ◆ | **The lists kept by hand, made by the source.** `tests/run_core.py`'s files; the tables of tools, calls, settings and counts that tests hold. | CI's core job failed on them on 2026-12-13 and on 2026-12-19; `ec5764b` again "gains" entries by hand. | M | the baseline; 5 failures in two steps |
| I2 | **The suite's time.** 6,167 tests and more, 60 to 76 minutes in a Flatpak job, split in two. Tests run side by side, or the slow files cut. | No whole run is made locally any more. | L | 8:14, 9:32 |
| I3 | **The three layout tests.** They pass under xvfb alone; they fail on Broadway and on real Wayland, where a shown window does not take a new default size. `tools/review_layout.py` fails on Wayland too, "not diagnosed". | Failing locally since the baseline of 2026-11-28. | M | the baseline; [WP-58](../experiments/wp58/results.md) |
| I4 | **Tests that wait for an idle loop.** `pump_until` never ends while a spinner draws slowly; five tests failed once each under load. | Fixed one at a time. | M | the baseline |
| I5 | **Start-up.** A first start on a new data folder took 7.5 seconds, 5.9 of them opening the store: "why it took that long was not found". A command loads GLib for 140 ms it may not need. | Measured, left. | M | [WP-58](../experiments/wp58/results.md); 3:32 |
| I6 | **A long history.** A request's reading of a log of 2,000 turns shared by four owners takes about 3.3 seconds on this machine ([WP-256](step-10.md#wp-256-the-loop-reads-the-log-by-owner)): once for every request of a long run with sub-agents. A whole session read cold takes 1.3 to 2.0 seconds. | "Nothing was made quicker." | M | WP-256; [the schema's page](../storage-schema.md) |
| I7 ◆ | **The largest files taken apart,** `tools/executor.py`, `agent/loop.py` and `engine/engine.py` first, each a package of its own that moves code and changes nothing else. | **Measured on 2026-12-31:** 3,658, 3,192 and 3,409 lines, about 91,000, 80,000 and 72,000 tokens whole, each mostly one class of 80 to 118 methods; `widgets/agent_view.py` is 4,559 lines, its `AgentTab` 181 methods. Nearly every agent-side package changes one of them (58 commits touched `loop.py` in a week), and in step 25 one builder read 119,000 tokens of `loop.py`, another 74,000 of `executor.py` and 60,000 of `engine.py`. Best built between two steps, when nothing else is in the tree. Its place in the whole: [Room to grow](#room-to-grow). | M each | new; [the time a part takes](README.md#decided-on-2026-12-31-the-time-a-part-takes) |
| I8 | **Stricter checks.** `ruff` selects four rule groups; `mypy` reads the bodies of listed modules alone. No coverage figure exists. | A "permissive baseline". | M, in rounds | new |
| I9 | **Old code:** the JSON renames and `print` calls of `src/storage.py`, 28 `print` calls in all, `Capabilities.raw_generate` that nothing reads, two stale comments. | Left from before the engine. | S | new; [the research page](../../model-provider-research.md) |
| I10 | **The conformance suite's fixture tools** in the test daemon: about thirty of its scenarios test nothing of Tureen's. | Kept. | M | 5:16 |
| I11 | **CI on the sandbox.** CI reports whether bubblewrap starts and never fails on it. | By WP-170's design. | S | new; A11 could ride on it |
| I12 | **The plans brought up to date.** Pages that still say "not built" of what step 10 built; `mcp-client.md`'s and the protocol's lists of calls. | The sweep for this page met several. | S | this page's reading |
| I13 ◆ | **A daemon that gives way to a newer build.** Today a daemon gives way only to a window of a later version (`daemon/exit`, refused as `notLater`), and the version does not change during a step: after `meson install` the new window attaches to the daemon already running, with the code it started with. The daemon and the window would each carry a stamp of their build (made at build time, kept in no store), and a daemon whose stamp differs from the window's at the same version would give way as it does to a later version, with the same care for runs under way (`inUse`). **With it,** one row of Preferences that the daemon refuses no longer marks every row read with it: the rows the daemon knows are shown, and the one it does not says so. Added on 2026-12-20, at the user's word. **Taken into step 19 on 2026-12-27:** [WP-383](step-19.md#wp-383-a-daemon-that-gives-way-to-a-new-build). | New settings are refused ("There is no setting named …" on every row of Preferences read in the same call), new calls and migrations are missing, and what is tried is the old engine. It cost the user's first try of step 8 on 2026-12-11 (a daemon of 2026-12-04) and of step 12 on 2026-12-20 (a daemon started before WP-275, kept alive by two `tureen mcp` bridges: none of WP-275 to WP-281 ran). Until built, every list for the user starts with ending the old daemon. | S | the user, 2026-12-20; [step 12's first stop](step-12.md#stop-and-look-the-users-own-task) |
| I14 | **Folders for the modules that have none, and a rule for who may import whom.** | 133 of 469 source files stand in `src/` itself, a third of them in families by name (`project_*`, `settings_*`, `chatgpt_*`, `image_*`). The folders import each other both ways: `agent` and `engine` 59 and 43 times. Some rules are held by `test_architecture`. About 1,180 import lines of the tests name one of the 133. | L | new; [Room to grow](#room-to-grow) |
| I15 | **CI by area, and two builders at once.** A push runs the tests of what it changed; the whole suite runs before a merge. | Each push runs everything, 35 to 50 minutes. One builder at a time, in the one tree. | M | new; after I1, I7 and I14; [Room to grow](#room-to-grow) |
| I16 | **The pages of finished steps put away,** so that what an agent is sent to read is about what is being built. | `README.md`, `source-map.md`, `baseline.md` and `step-25.md` are 1.3 MB. Nobody reads the first three whole since 2026-12-31; they are searched. | S | new; [Room to grow](#room-to-grow) |

### Room to grow

**Proposed on 2027-01-01, after the user's remark** that the project is getting large and will need a better order to keep its pace. It puts I1, I7, I14, I15 and I16 into one line of work. Nothing of it is decided. **I1, I7 and I14 are being planned as [step 29](step-29.md)** since the same day, to be built after WP-473 of step 25 and before any other step; what was measured there corrects point 2 below: moving code alone would hardly change how often features meet.

**What is in the way is not the size, but that nearly every feature goes through the same few files.** Counted over the commits from 2026-12-10 to 2026-12-31 that changed the source (`tools/spread.py` takes the figures again):

| | |
| --- | --- |
| The source | 469 files, 202,000 lines; the tests are 248,000 more |
| Commits that changed it | 286, of them 169 large (eight source files or more) |
| Large ones that changed one of the six biggest files | **142 of 169** |
| A large one, in the middle | 14 source files in 5 folders |
| Most often changed | `engine/own.py` in 100 commits, `agent/loop.py` in 98, `widgets/agent_view.py` in 88 |
| The biggest classes | `AgentTab` 182 methods, and an `__init__` of 583 lines; `AgentKind` 133; `Engine` 102; `Executor` 80 |

**What it costs:** a builder reads much before it writes (225,000 and 244,000 tokens held at the first edit of WP-467a4 and a5); two cannot work at once; and a change breaks a list or a count in a test far from it, which made at least three of step 25's red CI runs (`test_agent_pages`, `test_agent_allowance`, `test_review_files`).

**In this order,** each worth having if the next is never built:

1. **One place for each thing that is declared (I1).** An engine call such as `projectPlans/list` is written down today in `engine/calls.py` (who may call it), three times in `engine/own.py` (what goes in, what comes out, which method), in `engine/client.py` and where it is carried out; and in tests that count calls and name them. One declaration would hold all of that, and the lists and the tests would be made from it. Then the same for tools and settings.
   - **Begin with one family, the calls of a project's plans,** and compare: what a further call then costs, and what of the types is lost. Go on only if it is plainly better.
   - **To settle:** the client and the command line may load nothing of the engine's inside, so a declaration is data in a light module. The client's methods have types that `mypy` reads, so they are likely to stay written by hand and be checked against the declaration.
2. **The biggest classes by feature (I7).** What `AgentKind` does for a project's plans goes to a module of its own, likewise a compact, skills, sub-agents; the same in `AgentTab`, `Engine` and `Executor`. Code moves and nothing else changes; each class is a package. Few tests replace something in `loop.py`, `agent_view.py` or `executor.py` by its path (42, 5 and 11 places), more in `engine.py` or its folder (142).
3. **Folders and directions (I14).** Mechanical, and wide: it touches the imports of 370 of the 458 test files. A rule in `test_architecture` first, with what breaks it today listed, so that the list can only grow shorter.
4. **Then the way of working (I15).** What a push must run can be told from the area it changed only once areas are real. Two builders need a tree and a build folder each, and on the user's machine they share the one test run that may be going.
5. **The pages (I16)** at any time between two steps.

**When:** between two steps, with nothing else in the tree. The pages of steps 26 and 27 name 19 and 37 source files, so each move makes some of their lines wrong. Point 1 moves no module and can come first at little cost there. WP-480 takes the git tool apart already, and is an example of point 2.

**How it is known to have worked,** by `tools/spread.py` and the rows of the baseline, over the step after:

| | Now | Worth having |
| --- | --- | --- |
| Large commits that change one of the six biggest files | 84 in 100 | under 50 |
| Source files in a large commit | 14 | 9 or fewer |
| Held by a builder at its first edit | about 235,000 tokens | under 150,000 |
| Red CI runs from a list or count in a test | at least 3 in a step | none |

The right column is a guess, to be set by the user or after the first family of calls.

**What it could make worse:** old commits are harder to follow over a move; a class in parts can hide what depends on what, if the parts reach into each other as before; and a step that gives the person nothing new. **Not proposed:** writing anything anew, or several repositories.

**Decided on 2027-01-01:** a step of its own right after step 25, before git (step 26), with a stop after the first family of calls and one after the loop. I14 is part of it.

## J. Small faults and words

One package, as [WP-221](step-9.md#wp-221-small-faults) was: each a test, none a design. **◆ as a whole.**

- **From the steps' rows:** the composer's words for an image refused for its size are English alone (9:31); a recipe's check not run for want of anybody ends with status 1 and not 3 (9:31); `--trace` shows a command's last output only in the "answered" line (9:16); times said two ways on the terminal and the card (4:21); titles cut at 30 characters in the Activity window (4:22); every failed request asked again once, a 401 too (4:33); the model a role came to is not stamped on the run (4:33); `history show`'s one word `refused` for three endings, and its `Why:` repeating `Result:` (5:15); a hard kill as a file is written leaves part of it under its own name (3:27); the covers-folder line names a commit where the Flatpak has no git tool (9:27).
- **From the older pages:** two questions of one name in a decision's draft, of which the later alone is kept; Run stays lit while a pasted image is read; a PDF left out of a request is said in a chat and not in an agent's session or `tureen run`; "whether a notification service is there could not be found" written to the log at every call without a bus.
- **Words:** the engine's refusals and a tool's own words are English, and a command prints them as they came (3:29); `argparse`'s own messages (3:28).

## K. Asked and not answered

These wait for the user's word and for nothing else. A next step that begins by settling them costs a conversation.

| | The question | Where | The lead's recommendation, as it stood |
| --- | --- | --- | --- |
| K1 | The two stop-and-looks of step 10, "sub-agents" and "the last". | [step 10](step-10.md#stop-and-look-the-last) | The user's to walk; what they show comes before any of B7 to B9. |
| K2 | A recipe that lists a tool this install does not offer: refused, or run without it and said so? | 9:22 | Run without it: it only narrows. |
| K3 | An import made from a command with no window open is gone when the daemon ends. | 9:23 | Left, with the command saying so where no window is attached. |
| K4 | A chat with a collection on a Claude model pays a quarter more each turn than with no cache marker. | 10:37 | Three ways are on the row; none was chosen. |
| K5 | `--json` prints a reply's carried part with its value. | 10:38 | Leave it and say so. |
| K6 | One count for every reply that said nothing. | 10:34 | B12. |
| K7 | Whether a recipe's output cap may only tighten. | 4:25, 10:1 | Left as it is. |
| K8 | The words to the models and the strings marked proposed through step 10; the size of a vector on a Gemini host (768). | [step 10](step-10.md#left-open), rows 5, 20, 21, 31 | The user's, at the stops. |
| K9 | The second try of WP-237's four fixes in the Flatpak. | [the gates](README.md#gates-before-a-release) | Not a gate unless the user makes it one. |
| K10 | Whether a model may pass on what a person attached; whether `hosts/test` and `models/list` stay Read; whether `artifacts/read` is narrowed. | 3:17, 3:23, 5:11 | Noted, not changed. |

---

## Three shapes the next step could take

All three are the lead's proposal. The user said on 2026-12-13 that more is built before 1.0.0, and has not said how much more.

**1. The release.** A1 to A6, J, I1, and K settled; A7 to A10 where wanted. A11 to A13 are gates and stay gates. No new feature. It is what stands between today's branch and a 1.0.0 a stranger can install, find their way in and trust: about ten packages, most of them small. *The lead recommends that this is built whichever other shape is chosen, and before it,* because A1 to A6 are true of the app today whatever else is added, and because step 10's third part has not yet met a real model.

**2. An agent trusted with more.** B1, B2, B3 and H5 as one design (look first, change the call, see everything it did), then B4 with H6, B5, and H2 and H4. Step 10 gave the agent more hands; this gives the person more say over them, which is where the Atlas found Tureen thin. About nine packages, H5 the large one.

**3. Reach.** D1 and D2, so that hosted MCP servers work at all; E1 and E2, the two rows most asked of a local-model app; C1, C5 and C6, so that a recipe runs by the clock; F1. Eight packages, D1 and C5 the large ones, and D1 waits on a decision of its own.

**The lead's pick, if one is wanted, is the ◆ rows:** shape 1; shape 2 without H4 and H5, which can follow once B1 to B3 have shown what the person uses; shape 3; and H1 and H3, since they are small and no other app has decision models to do H1 with. That is twenty-four packages, near the size of step 10, and it cuts cleanly in two if the user would rather release between: shape 1 and shape 2's rows as the next step, then the release, then shape 3's rows as the step after it. C8, the bench, is the best single thing left out; it is a step of its own, and H3 starts filling it in the meantime.

**What the lead would not take now:** B19 (the screen), B18 (outside agents), D9 (the other protocols) and G3 (the Shell extension). Each is large, each leans on something outside Tureen that was unfinished when last read, and none is missed by a person who has not been told of it.

## Not proposed

Decided against, and nothing found since that changes it. Listed so that their absence is not read as an oversight.

- **A snap of Tureen** (B13, "no snap for now"), and Tureen as a provider inside Inference Manager, which needs one.
- **KRunner and other desktops** (B11: GNOME alone).
- **`tureen settings set` and hosts managed from the command** (C26: the window's).
- **A check of a package for malware before `npx` or `uvx`** (C19, not taken).
- **A fallback for models with no tool calling** (D1's results were mixed).
- **An HTTP listener that stays up with nothing attached** (B10).
- **A move to Blueprint,** and a managed Ollama process.
- **Exact token counts** (WP-252, dropped on the measuring on 2026-12-17).
- **Telemetry or a crash reporter.** There is none, and A4 would say so.

## Questions for the user

1. **How much is built before 1.0.0?** One more step, or the release now and the rest after it. Everything in B to H can ship in a 1.1.
2. **Which shape,** or which rows by their letters.
3. **Is the bench (C8) wanted,** and as a step of its own? It was the first opportunity on the page of 2026-11-25 and has never been taken up.
4. **D1 needs the SDK question reopened.** Own code for OAuth is the larger part of what the SDK was passed over to avoid.
5. **E3:** a table of prices for the three direct hosts, which decision 21 declined. Without it E2 shows a cost on gateways alone.
6. **Other machines.** A11 and C6 wait for an x86 machine, a Fedora, a 7.1 kernel and a headless login. Are any to hand, or is CI the only x86 there is?
7. **The rows of K.**

## How this was gathered

- **Read by the lead:** the [development plan](README.md) (the step tables, the gates, what is still open), every row of "Left open" on steps 2 to 10, step 10's opening and its last stop, the "Not built yet" lists of the five user pages that have one, and the Atlas's data files (`ai_tasks`, `human_tasks`, `system_tasks`, `constraints`, `touchpoints`, the templates' names).
- **Read by three subagents, each without writing anything,** whose reports the lead read whole: the design pages and decisions of this folder; the older pages under `docs/`, every experiment's results, the baseline and the checklist; and the app as it stands (the README, the user's pages, the metainfo, CI, the source's layout). No test was run and no model was asked.
- **Checked by the lead in the source, after the reports:** that `compare` and `converse` are not tools (one report said they were built; `src/tools/tureen.py` has six tools and neither); the metainfo's screenshots and newest release; the one workflow; that nothing in `src/` records a person's judgement of a reply.
- **Not checked, and said so where it matters:** whether a chat's reply shows a cost today (E2); what the window does with `[S1]` and with a passage's date (H7, H8); what the git tool writes into a commit (H13); whether a far model host follows the system's proxy. Every "what is there today" that names no file is from a page or a report and is to be read again by the package that takes it, as every package does.
- **Sizes and the ◆ marks are the lead's judgement.** So is the grouping: several options would be one package, and several are three.

## Related

- [Development plan](README.md), [step 9](step-9.md), [step 10](step-10.md), [source map](source-map.md), [baseline](baseline.md), [agent brief](agent-brief.md), [lead prompt](lead-prompt.md).
- [Architecture](../architecture.md), [Conductor](../conductor.md), [the OS agent](../os-agent-computer-tools-use.md), [MCP client](../mcp-client.md), [MCP server](../mcp-server.md), [the command line](../tureen-cli.md), [GNOME](../gnome-desktop-integration.md), [Inference Manager and Warty](../ubuntu-inference-and-warty.md), [the open questions before development](../open-questions-before-development.md), [the references](../references.md).
- [What Tureen could be known for](../../tureen-differentiation.md), [multiple providers](../../multiple-providers.md), [the Anthropic host type](../../anthropic-provider.md), [the Gemini host type](../../gemini-provider.md), [the release bundle](../../release-flatpak-bundle.md).
- [The AI Interaction Atlas](https://ai-interaction.com/), and [its repository](https://github.com/quietloudlab/ai-interaction-atlas).
