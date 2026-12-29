# Step 21: one connection for a run on a ChatGPT plan

Begun as a plan on 2026-12-28. This page cuts step 21 of the [development plan](README.md) into packages, WP-404 to WP-411 and WP-417 to WP-419. WP-409, plan use allowed once in Manage Hosts, WP-410, fewer questions and no counted limits by default, and WP-411, the checklist first on the Plan page, were added later the same day and are built first. **The build began on 2026-12-28** on the branch `step-21` (pull request 48), by the user's word to build WP-404 through WP-411 in the plan's order. WP-417 to WP-419 were added on the evening of the same day, after the user's first run on the new build (WP-412 to WP-416 are [step 22](step-22.md)'s). The next number is WP-420.

It follows from the live testing of the ChatGPT host of [step 19](step-19.md), and from [a trial the user ran on their own plan](../experiments/ws-trial/trial.py).

| Part | What it holds |
| --- | --- |
| [What the user asked for](#what-the-user-asked-for) | The step, in a few lines |
| [Decided on 2026-12-28](#decided-on-2026-12-28) | What the user decided |
| [What was found](#what-was-found) | The trial's figures, what they mean for real runs, and what OpenAI asks of consent |
| [What the source has today](#what-the-source-has-today) | What the packages build on |
| [How it is built](#how-it-is-built) | The lead's proposals, which stand unless the user objects |
| [The packages](#the-packages) | WP-404 to WP-411, and WP-417 to WP-419 |
| [Stop and look](#stop-and-look) | What the user tries, after WP-407 |
| [Later, perhaps](#later-perhaps) | What is left out |
| [Risks](#risks) | What may go wrong |

## What the user asked for

- A run on the ChatGPT host uses less of the plan, by letting OpenAI reuse what it has read before (its prompt cache).
- One WebSocket is kept open for this, and each request still holds the whole conversation: the way the trial calls `ws-full`.
- **Plan use is allowed once, in Manage Hosts,** and not asked for at every run. A user wanted to set it up there. "As it is now, Tureen asks permission to use the ChatGPT plan every run. Is that necessary?"
- **An agent asks less by default:** no limit of turns or tool calls, and looser defaults for writing files, commands and paid hosts. The web search question comes at every run, "whether or not its even used", and should not.
- **On the Plan page the checklist and its three buttons come first,** "before the narrative".

## Decided on 2026-12-28

| # | Decided |
| --- | --- |
| 1 | **The whole conversation is sent each time** (`ws-full`), not only what is new (`ws`). |
| 2 | **The connection is also kept for some minutes after a run,** for the session's next one. |
| 3 | **Chats are included,** not agents alone. |
| 4 | **The branch is `step-21`,** made by the user. |
| 5 | **This page first.** The build waits for the user's word. |
| 6 | **A package for plan use allowed once** (WP-409), with the lead's proposals 7 to 9: "go with your recommendations in the decisions". |
| 7 | **A new sign-in starts with asking off,** and the text before sign-in says so. A host already signed in keeps asking until it is switched, since its user was told that Tureen would. |
| 8 | **Terminal commands keep asking.** The answer there is the only sign that a person is present. |
| 9 | **WP-409 is built first,** so that WP-406 and WP-407 are tested against the final rule. |
| 10 | **New defaults for the built-in Agent** (WP-410): **Maximum turns** and **Maximum tool calls** Unlimited, **Writing files** and **Paid hosts** Allow Without Asking, **Running commands** Ask Once per Run. |
| 11 | **Web search by the host is a setting of its own,** allowed always by default (WP-410, proposal k). In the setting's words that is **Allow Without Asking**, as in the rows beside it. |
| 12 | **Writing files decides at which level a new folder is granted** (proposal l): **Write Without Asking** by default. The home folder, and folders granted before, stay as they are. |
| 13 | **The new defaults hold in the window,** for chats and agents (proposal m). Terminal commands and outside clients keep today's. |
| 14 | **The warning under an unlimited limit** is shown only where a person emptied it (proposal n). |
| 15 | **No budget and no time limit by default** (proposal o). |
| 16 | **The checklist, then the three buttons, stand over the document on the Plan page,** under the two switches (WP-411). |

## What was found

### The trial

Run by the user on their plan on 2026-12-28 with `gpt-6.3-astra`: one invented task of six replies, three ways, with Tureen's own tool definitions. [The figures](../experiments/ws-trial/out/20261228-133739-plan.json).

| Way | Cached from the second reply on | Cached in all | Middle reply | Sent |
| --- | --- | --- | --- | --- |
| `http`: a request for each reply, as today | 24 to 31% | 28% | 3.1 s | 294 KB |
| `ws-full`: one WebSocket, the whole conversation each time | 92 to 93% | 85% | 3.1 s | 294 KB |
| `ws`: one WebSocket, only what is new | 92 to 93% | 85% | 3.0 s | 232 KB |

- **Over HTTP the same 3,712 tokens were found each time,** whatever the conversation had grown to.
- **The open connection is what matters.** Sending only what is new made no difference to the cache, the tokens counted or the time.
- **Over an API key HTTP is enough:** the same requests cached 92 to 93% there (`gpt-6-luna`). The fault is the plan's route, not Tureen's requests. A `prompt_cache_key` did not help (`9ca241d`).

### What it means for real runs

Estimated from the three runs of the user's Game of Life session, in credits. The rates are those of OpenAI's [rate card for Enterprise and Edu](https://help.openai.com/en/articles/20001106-codex-rate-card), read on 2026-12-28: 200 a million input tokens, 10 cached, 1,000 output. A Plus or Pro plan may count otherwise.

| Run | Replies | As it ran | Connection ends at each wait for the person | Kept for the whole run | Kept ten minutes more |
| --- | --- | --- | --- | --- | --- |
| First | 32 | 155 | 44 | 28 | 28 |
| Second, 25 minutes later | 4 | 33 | 10 | 10 | 10 |
| Third, 2 minutes later | 5 | 46 | 21 | 12 | 4 |
| **All** | 41 | **234** | **74** | **51** | **43** |

- **The connection must outlive an approval card.** The first run waited for the person five times, once for 83 seconds.
- **In a short follow-up run nearly all of the cost is its first reply.** That is what decision 2 saves.

### What OpenAI's guide says

Read on 2026-12-28 in [WebSocket mode](https://developers.openai.com/api/docs/guides/websocket-mode) and the [preview limitations](https://developers.openai.com/siwc/token-sharing-open-source/preview-limitations) of plan use.

- The address is `wss://api.openai.com/v1/responses`. A request is an event `response.create` with the body HTTP takes, but for `stream`. The reply's events are those of HTTP.
- A connection lasts 60 minutes at most. Past that a request is refused with `websocket_connection_limit_reached`.
- Errors come as events with a `status`, not as HTTP answers.
- The limitations allow a WebSocket on a plan and name no further bound.

**Not known:** how long the cache holds while nothing is sent; whether a new connection finds what an old one cached; how large one request may be; whether a connection outlives the access token it was opened with.

### Whether Tureen must ask before each run

**No.** Asking at every run was the lead's own proposal in [step 19](step-19.md#wp-389-who-may-use-the-plan), not a rule of OpenAI's. Read on 2026-12-28:

- **The [terms](https://openai.com/policies/sign-in-with-chatgpt-terms/),** effective 2026-11-04, ask that requests are the signed-in person's and arise from their activity, or from automations they expressly authorized. They name no question for each run or request.
- **The [interface guidelines](https://developers.openai.com/siwc/ui-ux-guidelines)** ask for a welcome message at the first sign-in with plan use and not again, a lasting **Using ChatGPT plan** near the composer or the model choice, and a link to **Manage usage**. Tureen has all three.
- **The permission itself is given in the browser,** apart from the sign-in, and can be withdrawn in ChatGPT's settings: [Sign in with ChatGPT](https://learn.chatgpt.com/docs/sign-in-with-chatgpt).
- **One thing needs more.** "Obtain express consent before background use" (terms, 3.1). Neither background use nor the way to ask is defined. A switch that starts off is the lead's reading of it.
- **The plan may serve Tureen alone** (terms, 3.1: no "general-purpose API access for other tools"). So outside clients stay refused, whatever a switch says.

## What the source has today

Read on `step-20` at `4453e41`. To be read again when a package starts.

- **Each reply is a request of its own.** `ChatGPTProvider._reply` (`src/providers/chatgpt.py`) goes through `Transport.stream_lines` (`src/providers/transport.py`), which makes and ends a libsoup session each time.
- **The parser needs no change.** `functions.Round` read the trial's WebSocket events as they came.
- **Permission lasts for a stretch.** `plans.Access` (`src/engine/plans.py`) belongs to one stretch of a run, and each wait for the person ends a stretch. The connection has to be kept elsewhere.
- **Every request is checked** before it is sent and as it is read (`guard`): the permission, the registration, the model. The token is read from the keyring for each (`Sessions.authorization`).
- **Sign Out cancels what is under way** (`_Entry._cancel`, `src/chatgpt_sessions.py`). It knows of requests, not of a connection at rest.
- **An error's kind is worked out from HTTP's status.** `_Request.failure` calls an error in an event `ANSWER` and not `STATUS`, and the way back for a refused `prompt_cache_key` looks for `STATUS`.
- **libsoup 3 has WebSockets,** so nothing new is bundled. It takes messages of 128 KiB at most unless told otherwise, and it needs a main loop that runs, also while nothing is asked, to answer the server's pings.

**For WP-409**

- **The question is asked in one place,** `Access._ask` (`src/engine/plans.py`), for the run's own host and for one reached later through a role, a tool or a sub-agent. Quick Ask asks for each question.
- **The other checks are apart from it:** `permitted` for the caller, `Pending.check` for the sign-in, the host's record and the pause at a usage limit, and the keyring's tokens for each request.
- **The line Using ChatGPT plan by a running task** is filled in by the answer to the question (`Questions._present`, `src/widgets/chatgpt.py`). With no question it would stay hidden.
- **Going on after the window closes** is a check box in each question (`afterClose`). Without it `Engine.let_go` cancels the run. The question at Quit (`ask_about_runs`) is told only that runs work or wait, not that one is on a plan.
- **The session marker** (`src/chatgpt_records.py`) already remembers a grant after its first 64 bytes. A build of today takes any other text there for no grant known, and shows **Check sign-in**.

**For WP-410**

- **The defaults** are in `src/settings_policy.py`: 50 turns, 100 tool calls (50 for outside clients), paid hosts, commands and the network asked every time, writing once per run. They are the same for chats, agents and terminal commands. The built-in Agent holds nothing of its own. **Small Model** has its own lower limits.
- **The web search question is Network access's** (`approval.network`), not Paid hosts'. No single search can be stopped to ask, so Tureen asks before the first request that offers the search (`chat_run.search_offered`, `Executor.permit`), used or not. A chat remembers the answer for its later turns. An agent's session does not.
- **Ask Once per Run does not help there:** the search is offered once in a run, so once per run is every run. A yes to it covers no page fetched either, since the two have different sources.
- **Network access also decides** **Fetch Web Page**, git's fetch, and git's pull in a **Write Without Asking** folder. A push and an address on this computer or the local network are asked every time whatever it says.
- **Writing files (`approval.write`) decides almost nothing.** A change in a granted folder goes by the folder's trust level, one outside by a question each time, an outside server's tool by the server's level, and notes, collections and skills always ask. No built-in tool was found that goes by the setting (read in `src/tools/policy.py` and each tool's `risk`, not tried).
- **A folder is granted at Ask Before Writing** (`src/widgets/agent_folders.py`), which asks once in each run.
- **A command contained with the network off** already runs without a question.
- **A value a person set wins over a default.** On the user's own computer these are set: **Maximum turns** 50, **Running commands** Ask Every Time, **Paid hosts** and **Network access** Ask Once per Run. Its four folders are at Ask Before Writing.

**For WP-411**

- **The Plan page draws the document first,** then the steps, then **Copy Plan**, **Open Plan** and **Clear Plan…** (`plan_box` in `src/widgets/plan_page.py`). A long document pushes them out of sight.
- **No test was found that fixes this order.** The one that has the document before the steps (`test_plan_page`) is on the card that asks for approval, which stays.

## How it is built

| | Matter | Proposed | Why |
| --- | --- | --- | --- |
| a | Whose connection | One for a chat, one for an agent's run, and one for each sub-agent | Each has a conversation of its own |
| b | Who keeps it | The daemon, beside the sign-in it was opened with, for the session and not for the stretch | A wait for the person ends a stretch |
| c | Who reads it | One thread of the daemon for all of them. The run's worker waits for its events | Pings are answered while a tool works or a card waits |
| d | How long it rests | 15 minutes in a run that waits, 10 after a run. Constants, settled by WP-404 | Long enough for a person, not for a day |
| e | When a new one is opened | After 55 minutes, where the token was renewed since, or where it is found closed before a request is sent | OpenAI's limit is 60 minutes, a token's life one hour |
| f | A reply that breaks off | It fails, as today. A request that may have been taken is never sent twice | It may have been paid for |
| g | Where no WebSocket can be opened | HTTP, as today, for the rest of that run | Some networks block them |
| h | What an open connection permits | Nothing. Permission, sign-in and the plan's limit are checked for each request. Whether Tureen asks before a run is for [WP-409](#wp-409-plan-use-allowed-once-in-manage-hosts) to say, not for the connection | Step 19's checks stand |
| i | How many may rest | Eight. The one unused longest is closed first | A person has a few sessions at work, not dozens |
| j | What is recorded | A line in `daemon.log` when one opens and closes, with the reason, its age and how many requests it carried | To see that it works. Never contents, tokens or account names |

**It closes** when its rest is over; at Stop, Sign Out and Delete Host; when the host is changed; when the session is deleted; when the window or command that started the run goes, unless the run may continue without it, and then when that run ends; and when the daemon ends. A sub-agent's closes when the sub-agent has ended.

**Stays on HTTP:** Quick Ask, summaries and compacts, **Generate Text**, the model list, and every other host.

**WP-404 to WP-408 add no setting, and no new string is expected of them.** WP-409 and WP-410 have both.

**For WP-410,** all decided by the user on 2026-12-28 (decisions 11 to 15):

| | Matter | Proposed | Why |
| --- | --- | --- | --- |
| k | The web search question | A setting of its own under **When to Ask**, **Web search by the host**, Allow Without Asking by default. **Network access** stays at Ask Every Time | The search goes to the host that has the conversation already, and has a switch of its own. **Network access** at Allow Without Asking would also let an agent open any address unasked, and text in a file or a page could make it send what it read there |
| l | What **Writing files** does | It says at which level a new folder is granted: **Write Without Asking** at Allow Without Asking, else **Ask Before Writing**. The question at the grant says which. The home folder is always granted at Ask Before Writing. Folders granted before keep their level | Without this the new default would change nothing |
| m | Where the new defaults hold | In the window: chats and agents. Terminal commands and outside clients keep today's | A script or another program has nobody watching. With **Paid hosts** at Allow Without Asking, `tureen run` in a script could spend money unasked |
| n | The warning under an unlimited limit | Shown where a person emptied the limit, not where Tureen's own default is Unlimited. The row's help says what still ends a run | Otherwise every new installation shows two warnings about its own defaults |
| o | A budget or a time limit by default | None, as today | The user wants fewer interruptions. See [Risks](#risks) for what that leaves |

**Weighed and not proposed**

- **Sending only what is new** (`ws`). It needs `ws-full` as its way back, and it goes wrong without a word where Tureen rewrites the conversation, as Compact does. It gained nothing in the trial.
- **One connection for all agents of a run** (OpenAI's `stream_id`). Fewer connections, but a loss breaks every agent's reply at once.

## The packages

| Package | What | Size |
| --- | --- | --- |
| [WP-409](#wp-409-plan-use-allowed-once-in-manage-hosts) | Plan use allowed once, in Manage Hosts. **Built first** | M |
| [WP-410](#wp-410-fewer-questions-and-no-counted-limits-by-default) | Fewer questions, and no counted limits, by default. **Built second** | M |
| [WP-411](#wp-411-the-checklist-first-on-the-plan-page) | The checklist first on the Plan page. **Built third** | S |
| [WP-404](#wp-404-how-long-a-kept-connection-helps) | How long a kept connection helps, measured | S |
| [WP-405](#wp-405-websockets-in-the-transport) | WebSockets in the transport | M |
| [WP-406](#wp-406-a-run-on-one-connection) | A run on one connection, an agent's or a chat's | M to L |
| [WP-407](#wp-407-kept-for-the-next-run) | Kept for the session's next run | S to M |
| | **[Stop and look](#stop-and-look)** | |
| [WP-408](#wp-408-the-pages-and-the-last-checks) | The pages and the last checks | S |
| [WP-417](#wp-417-a-later-task-and-the-sessions-plan) | A later task and the session's plan: no more invitation to clear it. **Added after the user's first run** | S |
| [WP-418](#wp-418-a-cleared-plan-on-the-plan-page) | A cleared plan on the Plan page, and a version restored. **Added after the user's first run** | M |
| [WP-419](#wp-419-a-folders-settings-from-the-agents-tab) | A folder's settings from the agent's tab. **Added after the user's first run** | S |

**Order.** WP-409 first (decision 9), then WP-410 and WP-411, then as numbered; WP-417 to WP-419 last, in their order. WP-405 needs nothing of WP-404, so it can be built while the user's figures are awaited. The times of point d wait for them.

**Rules for every package**

- **The plan is the user's to spend.** No agent sends a request on it. Checks on an API key use the cheapest model and invented prompts.
- **Tests use a local server** and invented credentials, never the keyring or the data folder of the person.
- Tests are run as [How the tests are run](README.md#how-the-tests-are-run-since-2026-12-24) has it.

### WP-409. Plan use allowed once, in Manage Hosts

**What it builds.** Two switches on a signed-in ChatGPT host in Manage Hosts, under its connection. The words are proposals.

- **Ask before each use.** Off after a new sign-in that grants plan use, on for a host signed in before this package (decision 7).
- **Let runs use the plan after I close the window.** Starts off. It counts where asking is off. Where asking is on, each question has its own check box, as today.

| Where the request comes from | Asking off | Asking on |
| --- | --- | --- |
| Send, Run or a prompt recipe in the window, with its tool follow-ups | No question | One for each run, as today |
| A compact, a planner, a role, **Generate Text** or a sub-agent of such a run that reaches this host | No plan question. The ordinary tool, paid and network approvals go by their settings, whose defaults [WP-410](#wp-410-fewer-questions-and-no-counted-limits-by-default) changes | A question of its own, as today |
| Quick Ask | No question. Closing still cancels the exchange | One for each question, as today |
| Run on after a pause or a restart | The person's own press is enough | Asked again, as today |
| The window closes while a run works | The second switch decides | The check box in that run's question decides |
| `tureen chat`, `run` and `recipe run` on a terminal | Asked (decision 8) | Asked |
| Piped input, unattended jobs, commands an agent started, outside MCP clients | Refused | Refused |

- **The daemon decides,** in `Access._ask`: where the host's switch allows it and the caller is a window, the permission is made as an answer would make it. A client's request cannot claim it.
- **Each host for itself.** A run on one registration that reaches another goes by that one's switch.
- **Every other check stays, for each request:** the sign-in, the grant, the allowed models, the pause at a usage limit, Quick Ask's check that host, account and model are those shown, Stop and Sign Out.
- **Where it is kept:** with the sign-in, on this computer, for that registration. Only a window can change it. Sign Out, Delete Host and a grant found withdrawn clear it. A renewed token and a restart keep it, and so does signing in again where the person had chosen. It is in no settings file, export or import, and no recipe or saved agent can set it.
- **A switch changed while a run works** counts from the next run. Stop and Sign Out act at once.
- **The line Using ChatGPT plan** by a running task follows the run's host and model, with **Manage usage**, whether or not a question was asked. Without the question it is what tells the person.
- **The text before sign-in** says that Tureen will use the plan for what the person starts in its window without asking each time, and where to change that.
- **The question at Quit** says that a run on the plan ends with the window, where it does.

**Tests,** with the scripted service: each row of the table with asking off and on; the window closed with each setting; Sign Out, a withdrawn grant, a second registration and a restart; a host signed in before this package; a refused caller, with no token read; the switches absent from an export and refused from any client but a window; the line by a run that was not asked about. `test_chatgpt_plans` and `test_chatgpt_window` keep their cases with asking on.

**The pages:** `documentation/hosts-and-providers.md` with its privacy notice, `desktop.md` (Quick Ask), `command-line.md` (why a command still asks), and the [engine protocol](../engine-protocol.md#hosts). New strings go into all 14 catalogues.

**To settle at the start:** OpenAI's terms and guidelines, read again, with its pages on registration and on errors, which were not read for this plan.

**Done when,** proposed: after one sign-in, a chat of two turns, an agent's run with tools and a Quick Ask question go through with no plan question, and every caller refused today is still refused.

**Triggers:** `module`, `page`.

**As built, 2026-12-28 (`22ed482`).**

- **Settled at the start:** the terms, the interface guidelines, the user's page, the preview limitations and the pages on registration and on errors were read again. None asks for a question at each run or request, and none changed the package.
- **Where the choice is kept:** in the marker file after its first 64 bytes. `plan` is asking on (the old form, still written for it), `plan unasked` asking off, `plan unasked after` and `plan ask after` the same with the second switch on. In a state that is not signed in only the choice's words are written, so signing in again keeps them. Words not known say no grant is known, and asking on.
- **What each starts as:** a sign-in with no choice kept starts at asking off. A grant found by **Check sign-in** on an older marker starts at asking on. **One case differs from decision 7 in the letter:** a host that an older build had left at **Sign in again** holds no words, so its next sign-in is a new one and starts at asking off. Its person reads the new text before that sign-in.
- **The calls:** `hosts/planUse {id, generation, ask?, afterClose?}`, a window's alone, gives the registration's state, which now has `ask` and `afterClose`; `plans/ending {}` gives `{taskIds}`, the window's runs that end when it closes, for the question at Quit; the private notice `notifications/plans/use {taskId, hostId, generation, model, action}` goes to the run's window each time a permission is made without a question, and the line **Using ChatGPT plan** is shown from it.
- **Where the switch is read:** once, when a run begins or is run on (`plans.Access`), and carried across its stretches. A change reaches no run under way, in either direction, a sub-use that first reaches the host after the change included.
- **After the window has closed** a run goes on with the registration it began with, where the second switch allows it. It cannot begin to use another plan host, or the plan at all, without a window: `permitted` asks for one, as before this package.
- **Left as they were,** since the table does not name them: **Refresh models list**, a model's details and **Test Connection** still ask with asking off. The question at Quit keeps **Stop and Quit** also where every run ends anyway.
- **A fault the tests found, mended:** `hosts/planUse` first emptied the model catalogue as other host changes do, and a run waiting for the plan's model list then stayed at work. It now only sends `hosts/list_changed`. **Not tried:** whether a rename of a host does the same to a run that waits for the list.

### WP-410. Fewer questions, and no counted limits, by default

**What it builds** (decisions 10 to 15). In the window:

| Setting | Default today | New default |
| --- | --- | --- |
| **Maximum turns** | 50 | Unlimited |
| **Maximum tool calls** | 100 | Unlimited |
| **Writing files** | Ask Once per Run | Allow Without Asking, and new folders granted at **Write Without Asking** |
| **Running commands** | Ask Every Time | Ask Once per Run |
| **Paid hosts** | Ask Every Time | Allow Without Asking |
| **Web search by the host** (new) | As **Network access**: Ask Every Time | Allow Without Asking |
| **Network access** | Ask Every Time | Unchanged |

- **Terminal commands and outside clients keep today's defaults,** as defaults of their profiles, each written out so that a later change of the window's does not move them. In a terminal the search goes by **Network access**, as today.
- **A value a person set stays,** and so does what a saved agent, a recipe or **Small Model** names. **Reset to Default** brings the new one.
- **Unlimited turns hold for sub-agents too.** They end with their answer, their run or the rules for stuck runs.
- **Once per run for commands:** one yes covers the run's later commands of the same kind, contained or not and with the network or not. The card says so.
- **What is asked whatever the settings say stays:** paths outside the folders, files that may hold secrets, a push, local addresses, notes, collections and skills. So do **Read Only** folders, the blocked commands, **Never Allow** rules and **Plan first**.
- **A recipe may only be stricter than the settings.** With the new defaults a recipe that names 200 turns is no longer refused in the window.

**Tests:** each default for each of the four profiles; a stored value kept; an agent's run of over 50 turns and 100 calls with no question; a paid sub-agent, a second command and a search with no question in the window, and each asked in a terminal and for an outside client; a file changed in a folder granted after and before; the home folder; a **Never Allow** rule for the search; the warning in both cases.

**Lists kept by hand:** `test_preferences` (the defaults 100 and 50, and the order of the rows), `test_small_model` (it reads the usual number of turns from the default, which becomes empty), `test_settings_import` (looser and tighter than the defaults), `test_cli_recipe` (`was 100`, which stays).

**The pages:** `documentation/agents.md` (the tables of limits and approvals, the web search), `os-agent.md` (the levels of a folder), `chats.md`, `mcp-server.md`, `small-models.md`, `data-and-upgrades.md` (the defaults that changed, as it lists earlier ones) and the README. New strings go into all 14 catalogues.

**Done when,** proposed: on a new installation an agent works in a granted folder on a paid host, writes files and starts a sub-agent, and the only question is the first command that is not contained or has the network.

**Triggers:** `module`, `page`.

**As built, 2026-12-28 (`42cd4d6`).**

- **Which profile a run goes by:** the window's chats and tools `tab`, its agents and recipes `agent`, a terminal's commands `cli`, an outside client's calls and the runs it starts `mcp`. So the new defaults are the descriptors' own, and `cli` and `mcp` have today's written out as `profile_defaults`. An imported agent is checked against `agent` and `cli` both, so it is still held to a terminal's limits.
- **The new setting** is `approval.host_search`, read for `tab` and `agent` alone. For `cli` and `mcp` the search goes by `approval.network` as before, `--yes network` included, and the MCP Clients page has no row for it.
- **A new folder's level** is the daemon's to say: `folders/list` gives `newTrust`, and `folders/add` brings a `trusted` it is sent down to `ask` where **Writing files** does not resolve to Allow Without Asking for the window's agents (with the settings of the session named by `contextId`), or where the home folder was confirmed. **The plan was wrong in a detail:** before this package a window's `folders/add` took any level; it did not refuse one. A terminal's grant for one run stays at `ask`.
- **Once per run for commands:** a question asked under Ask Once per Run says so on its card, "If you allow it, this run’s later commands run without asking too, in the sandbox or not and with the network or not.", and its yes is kept as covering them (`Ask.covers`, `Answer.covers`). A yes to a question asked every time (a **Read Only** folder, a run that plans first) or about a skill's script covers no other kind of command. One agent's yes covers a sub-agent's command of the same source, as answers did before.
- **The warning** is given the layer each value comes from, and is silent where the empty limit is Tureen's own default. A limit emptied by hand shows it though the value equals the default; **Reset to Default** takes it away.
- **The lead's choices, for the user to change:**
  - **The Flatpak's workspace** is granted at the new level with no question, as it had none before. By default an agent writes there unasked.
  - **A chat in which a person once said no to the search** under the old default now searches unasked: with Allow Without Asking no earlier answer is read. The switch of the web in the composer still turns it off.
  - **A new tab with no session yet:** its own looser **Writing files** does not raise a folder's level, since the daemon cannot read it; a stricter one lowers it.
  - **A stored limit that cannot be read** falls back to the profile's default, which in the window is now no limit.
- **The tests:** the four shared fixtures (`ChatCase`, `ExecutorCase`, `ToolCase`, `ViewCase`) set the old values for every profile (`tool_kit.asks`), so the tests under them go on testing the asking; the window's own defaults are held by `test_fewer_questions` and the window tests of this package.

### WP-411. The checklist first on the Plan page

**What it builds** (decision 16). The agent tab's **Plan** page, from the top:

1. **The switches,** **Plan tool** and **Plan first**, as today.
2. **This session's plan was approved,** with **Plan Again**, or the line that there is no plan, as today.
3. **The checklist:** its count and its steps, with **From an earlier run.** over it where that holds.
4. **The buttons,** **Copy Plan**, **Open Plan** and **Clear Plan…**.
5. **The document,** with the line on its version and **Show the Approved Version** directly over it.
6. **Diagrams,** then each sub-agent's steps, as today.

- **What each button does, and when it is shown, stays.** A plan with a document and no checklist begins with the buttons.
- **Copy Plan** still copies the document and then the steps, as an export writes them.
- **The plan window and the approval card stay as they are.**
- **No new setting and no new string.** The order of the keyboard and of a screen reader follows the new one.

**Tests:** one new case in `test_plan_page` for the order: a document with steps, steps alone, a document alone.

**The pages:** the list under "The Plan page" in `documentation/planning.md`, and the description at the head of `plan_page.py`.

**Done when,** proposed: with a document longer than the page, the checklist and the buttons are seen without scrolling past it.

**Triggers:** `page`.

**As built, 2026-12-28 (`483291a`).** Only the order inside `plan_box` changed: **From an earlier run.**, the steps, the buttons, the version's line, **Show the Approved Version**, the line on when it was approved, the document. Nothing in the page sets a focus order by hand, so the keyboard and a screen reader follow. One new case in `test_plan_page` reads every text shown on a real tab's page in the order of its widgets, for a document with steps, steps alone and a document alone. **Not measured:** the "done" line on a laid-out page with a document longer than it; it follows from the order, and is the user's to look at.

### WP-404. How long a kept connection helps

- **What it builds:** a second mode of [the trial](../experiments/ws-trial/trial.py), `--waits`. No product code.
- **On the plan, run by the user:** one connection with two replies at once, then one after 90 seconds, one after 5 minutes and one after 15 minutes, then a new connection with the same conversation. Six requests, about 80,000 input tokens and 25 minutes.
- **On an API key, run by the lead,** for some cents: requests of several megabytes with images, eight connections at once, and what the server says when a connection is closed on it.
- **Done when,** proposed: point d has a measured figure, and it is known whether a new connection finds the old one's cache.

**As built, 2026-12-28 (the script and the lead's part; the plan's run is the user's and not yet made).** `trial.py` has two more modes. `--waits` is the run above; `--rests 0,0,5,5,5` gives other silences, and the token must have the silences and five minutes left. `--bounds`, with `--api-key` only, is the lead's part, and sends no tool definitions. Run by the lead on `gpt-6-luna`, for a few cents ([the figures](../experiments/ws-trial/out/20261228-144335-key-bounds.json), and [a short `--waits`](../experiments/ws-trial/out/20261228-144529-key-waits.json)):

| Asked | Found on the API key's route |
| --- | --- |
| How large a request a WebSocket takes | 2, 4, 8, 16 and 32 MB of images each went through, the 32 MB one in 12.8 s. No bound was found, and none larger was tried. **So WP-406 has no figure to go by.** The lead's reading of its line "a request too large for a WebSocket goes over HTTP": where the server closes the connection as too large (close code 1009) before any event of the reply, that request goes over HTTP, once. |
| Eight connections at once | All eight opened and each answered, within 0.84 s. |
| A faulty request | One event, `{"type": "error", "status": 404, "error": {"code": "model_not_found", "type": "invalid_request_error", "message": …}}`. The connection stays open, and the next request on it is answered. |
| A second request during a reply | Both were answered in full. Tureen never sends one. |
| The connection closed by Tureen in a reply | Answered with close code 1000 after 2 s, with 18 events unread. Whether the reply is counted in full cannot be seen from the connection. |
| A short `--waits`: 20 s and 65 s of silence, then a new connection | 92 to 93% cached each time, the new connection too. On this route HTTP caches as well, so this says only that the script works. |

**Still the plan's alone to show:** how long its cache holds while nothing is sent, and whether a new connection finds it. Until the user's run, point d's 15 and 10 minutes stand as proposed.

### WP-405. WebSockets in the transport

- **What it builds:** a connection that is opened, sent on, read, cancelled and closed, beside `Transport` in `src/providers/`. No provider uses it yet.
- **As HTTP has them:** the time limits, the kinds of failure (`CONNECTION`, `TIMEOUT`, `STATUS`, `ANSWER`, `PROTOCOL`), no redirects, and the secret cut out of every error.
- **The thread** (point c) starts with the first connection and ends with the last.
- **Messages** of up to 32 MiB are taken, as the trial does.
- **To settle at the start:** the oldest libsoup among the runtimes and CI's Ubuntu, and what of its WebSockets that one has.
- **Tests,** against a local libsoup server: an opening refused with 401, 403 and 503; silence at the opening and in a reply; a loss before, during and after a reply; a cancel in each state; a message over the bound; pings while nothing is asked; two connections at once; the transport shut down.
- **Done when,** proposed: they pass on both runtimes, and no connection or thread is left after any of them.
- **Triggers:** `module`.

**As built, 2026-12-28 (`7a3bd44`).** `src/providers/sockets.py`, used by no provider.

- **The shape:** `Sockets()` owns one application's connections; `open(url, timeout, cancellable, prepare, failure)` gives a `Socket` with `send(data)`, `events(timeout, cancellable, decode)`, `close()`, and `open`, `age`, `sent`, `close_code` and `close_words` to read. `shut_down()` cancels every opening and connection, refuses new ones and waits up to 6 seconds for the thread.
- **The thread** is one, `TureenSockets`, with a main context of its own. It starts with the first connection, ends after the last and starts again for the next. Every WebSocket call of libsoup is made on it.
- **The oldest libsoup is 3.6.6** (the GNOME 50 SDK and this machine); the manifest's runtime has 3.8.0. Nothing newer than 3.6 is used. 3.8 bounds a whole message (`max-total-message-size`); 3.6 bounds each piece, so the module checks the whole once it has come.
- **Figures:** a ping every 30 seconds; messages up to 32 MiB; at most 64 MiB or 100,000 messages unread; 10 seconds for the thread to take a message to send; 3 seconds for the server to answer a close before the stream is ended.
- **A refused opening's body is read whole** up to 64 KiB, through libsoup's logger, which is asked for responses alone; `failure(status, decoded)` gets the JSON as over HTTP. The response's headers are on the message `prepare` was given.
- **What WP-406 and WP-407 build on:**
  - The cancellable given to `open` is the connection's for its whole life; the one given to `events` is that reading's. Either, cancelled, closes the connection.
  - Silence in a reply (`TIMEOUT`) closes the connection, since the late rest would be read as the next reply. An error `decode` raises leaves it open.
  - `send` raises only where nothing was sent. After this side's `close()` it raises `CONNECTION`, not `RequestCancelled`.
  - Messages that came before a loss are read first, then the error. A server's close with code 1009 is `CONNECTION` with `close_code` 1009.
- **The plan expected no new string; two were needed:** "The server closed the connection." and "The server sent more than Tureen takes at once.", in all 14 catalogues.
- **Over TLS, by the lead with an API key** (`gpt-6-luna`, under a cent, 2026-12-28): a wrong key is refused with 401 and its body is read (`invalid_api_key`); an opening took 0.9 seconds; two replies with a rest of 65 seconds between them on one connection; a faulty request came as an event with `status` 404 and left the connection open; this side's close was answered with code 1000 after 2.1 seconds, and the thread ended. **So a close takes about two seconds:** nothing a person waits for may wait for `close()`.
- **Not proved:** a proxy, and the 32 MiB bound at its real size (tested with the bound set low, and 4 MiB each way).
- **Open, for the user: a link that dies without a close is not noticed.** The pings keep a router's entry alive, but after a change of network (another Wi-Fi, a VPN switched) a kept connection takes a request into nothing, and the reply fails after its time limit (300 seconds) and is not sent again. Over HTTP each request opens anew, so today this does not happen. libsoup 3.6 can end a connection whose ping is not answered (`keepalive-pong-timeout`); it is left off, because a ping waiting behind a slow upload of many megabytes would end a healthy connection. The lead's proposal: turn it on only while a connection rests and no request is being sent. Not built; for the user to decide before or at the stop and look.

### WP-406. A run on one connection

- **What it builds:** points a to c and e to j, for an agent's run, a chat's turn and a prompt recipe, each with its sub-agents. Until WP-407 a connection closes with its run.
- **The body is the one HTTP sends,** made by the same function, without `stream`.
- **Errors keep today's words and recovery:** the plan's limit, a rejected sign-in, a restriction, a busy host, and a refused `prompt_cache_key`. `_Request.failure` has to take the status out of the event.
- **One request goes again, once:** where the connection was closed before it was sent, or was refused as past its 60 minutes.
- **A request too large for a WebSocket** goes over HTTP, by the bound WP-404 finds.
- **Tests,** with a scripted server: the same bodies as over HTTP; five replies with an approval card between them; a chat's turn with tools; two sub-agents; Stop, Sign Out, a deleted host and a closed window, each during a reply and at rest; the 55 minutes; a renewed token; a loss in a reply, not sent again; each error above; the way back to HTTP; a declined question, with nothing opened.
- **Lists kept by hand:** `test_settings` (`test_request_bodies_hold_only_wire_options`).
- **Done when,** proposed: a scripted run of five replies with an approval card opens one connection, and each way of ending leaves none.
- **Triggers:** `module`.

**As built, 2026-12-28 (`82a3224`).** Reviewed by a fresh reader of the diff and the plan, who found no deadlock, no connection left open and no request sent twice; its points were mended before the commit.

- **The table** is `src/chatgpt_lines.py`: one `Lines` for the application (`AppContext.lines`) with one `sockets.Sockets`, and one `Line` for each key of host, generation, session, run and sub-agent. A run holds a `Seat`, which `plans.Access._seat` puts on the provider it gives.
- **What gets a seat:** the run's own requests, a sub-agent's (told by `owner.of(context)`, its id) and a planner's, which are the first agent's own turns and never beside another of them. **No seat, so HTTP:** Quick Ask, a compact, a summary, **Generate Text**, the answer to an outside server's question, the model list.
- **A request** passes every check of an HTTP request first (`_Request.authorize`: the guard, the token read from the keyring, the guard again), then takes its line, checks once more, sends, and is checked at each event. `Lines.take` opens a new connection where there is none, where the kept one is found closed, is 55 minutes old, was opened with another token or for another record of the host.
- **Sent again, once, on a new connection:** where `send` raised, or where the reply's first event is the error `websocket_connection_limit_reached`. **Over HTTP, once:** a request larger than 32 MiB, and a close with code 1009 before any event.
- **An error as an event** is `STATUS` where it is the reply's first event and carries a `status`; the connection stays, and a refused `prompt_cache_key` is sent again without it on the same connection. A later error, a failed or incomplete reply, silence and a loss end the reply and the connection; the next request opens a new one.
- **A server's close during a reply** reads "Response ended before completion.", as an HTTP body that ends early does. Silence reads "The host did not answer within 300 seconds." (WP-405's words; HTTP gives GLib's own).
- **The way back to HTTP:** every failed opening but a cancel. That request and the run's later ones, its sub-agents' included, go over HTTP; one warning in the log with the kind and the status.
- **Who closes one:** `Engine._released` (the run ended, however: Stop, finished, failed, the session deleted), `Engine.let_go` (the window or command gone, where the run may not go on), `_Entry._cancel` and the other places a sign-in ends or changes, `HostCalls._hosts_changed` (any change of the host's record), the sub-agent's end in `agent/subagents.py`, and `AppContext.cancel_requests` and `shutdown`. A line at rest closes at once and nobody waits for it; one in use is marked and closes when its reply ends or is cancelled. **The one place for WP-407** is `Lines.run_ended`.
- **A host changed during a reply:** the guard refuses the reply's next event and the run fails with "Check your ChatGPT sign-in and permission to use the plan.", as over HTTP.
- **The log** (`daemon.log`, INFO): "ChatGPT connection opened for run …: new" and "… closed for run …: the run ended; 42 seconds old, 5 requests". The reasons are in `src/chatgpt_reasons.py`. A run's and a sub-agent's ids, never a host, an account, a token or a reply.
- **`Socket.age`** (WP-405) now stops when the connection is over, so that a close's line says the connection's age and not the run's.
- **No string and no setting.** `src/chatgpt_lines.py` is in `po/POTFILES.in` for "Request stopped", which exists.
- **The tests:** 35 in `tests/test_chatgpt_lines.py`, with the real sockets against a scripted server on this computer. The older tests of the plan host say HTTP by patching `plans.Access._seat` to give no seat (four fixtures), so none can reach OpenAI's address.
- **Known, and left:**
  - A Stop in the moment between the last check and the send can still let the request go out; its reply is then cancelled unread and the connection closed. HTTP has a narrower moment of the same kind.
  - Sign Out during a reply ends the run cancelled, or failed where an event is read between the sign-in's end and the cancel; only the first order is tested.
  - A run that waits keeps its connection with no bound of time until OpenAI's 60 minutes; point d's 15 minutes come with WP-407.
  - **For the user:** a network that lets no WebSocket through costs each run its opening's time limit (10 seconds) once, and a chat's turn is a run. Remembering it longer than a run is not in the plan and not built.
  - The daemon's end waits for the sockets' thread where a connection was open: about two seconds against OpenAI, six at most.

### WP-407. Kept for the next run

- **What it builds** (decision 2): when a run ends, its first agent's connection, or the chat's, rests for the time of point d. The session's next run takes it, if the same window started it and it is on the same registration.
- **Where Tureen asks before the next run** ([WP-409](#wp-409-plan-use-allowed-once-in-manage-hosts)), a declined question sends nothing and leaves the connection to its rest.
- **A changed conversation is no matter:** Run Again, an edited message and a compact send another beginning, and are only paid for as such. Another model starts a cache of its own.
- **A terminal's command** gains only within its run: the connection goes with the command.
- **Tests:** a second run in time, and one too late; the question declined; another window; another host and back; Run Again; the session deleted at rest; the ninth connection; the daemon asked to give way to another build while one rests.
- **Done when,** proposed: two scripted runs in one session open one connection, and an idle daemon has none after ten minutes.

**As built, 2026-12-28 (`eb2c495`).** In `src/chatgpt_lines.py`, with two calls from the engine.

- **What is kept:** as a run ends, `Lines.run_ended` keeps its first agent's line, or the chat's, where the line is at rest, the run ended by itself (finished or failed, not Stop) and the window that started it is still there. Every other line of the run closes as before: a sub-agent's, a terminal command's, one after Stop.
- **Under what:** the same key with the run's id emptied and the window in a new last field (`Key.kept`). "The same window" is the window's connection to the daemon (`plans.Access.holder`), compared by identity: another window, one closed and opened again, and a terminal do not find it.
- **Who takes it:** the next run's first request, in `Lines.take`, after the request's checks; a declined question never gets there. The log says "ChatGPT connection taken for run B: left by run A; N seconds old, M requests".
- **The rests:** 15 minutes after the last reply within a run (`RUN_REST_SECONDS`), 10 after the run (`KEPT_REST_SECONDS`), on the clock that counts the computer's sleep. `take` gives no line past its rest, and one timer thread (`TureenChatGPTRests`), there only while a line rests, closes them; it looks again every 60 seconds at least, since its own wait does not count sleep.
- **A resting line closes** when its rest is over; when it is found closed, 55 minutes old or the token was renewed (at `take`); as the ninth comes to rest; when its window goes (`Engine.let_go`, `window_gone`); when the session is deleted (`session_deleted`); at Sign Out, Delete Host and a changed host; where a later run of the session left another; and as Tureen ends.
- **The daemon's end:** `Engine.idle` counts runs and jobs, so a resting line never keeps the daemon. As Tureen ends each server has 0.2 seconds to answer the close (`Sockets.shut_down(answer)`), not OpenAI's two, because the daemon of another build waits for the data folder's lock behind it.
- **Known, and left:**
  - A next run whose first request comes in the moment between the run's end being stored and its line being kept opens a new connection; the older one then closes as replaced. One reply paid in full.
  - The timer's thread starts and ends around each reply while no other line rests.
  - The real 10 and 15 minutes were never waited for; the tests patch them or move the clock.
- **Over TLS, by the lead with an API key** (`gpt-6-luna`, under a cent, 2026-12-28), the table driven by hand since the plan is the user's to spend: a line left by one run was taken by the next ("taken for run run-2: left by run run-1; 3 seconds old, 1 requests"); with the rest set to 2 seconds the timer closed it, OpenAI answered with code 1000 and both threads ended; and the application's end with a line at rest took 0.2 seconds and left nothing. The provider's own path over a WebSocket (`_over_socket`) needs a sign-in with a plan and was not run against OpenAI: that is the stop and look.

### WP-408. The pages and the last checks

- **`documentation/hosts-and-providers.md`:** what is kept open and when it closes, in the section on ChatGPT and in its privacy notice.
- **`documentation/agents.md`,** in the lines on cost: what of a run is reused on a plan, and what makes a reply dear again (a long wait, a compact).
- **CI on both architectures,** and what the stop and look brought.
- **Triggers:** `page`.

**As built, 2026-12-28 (`16056d7`, with `[arm]`).** The stop and look had not been made when the pages were written: what it brings is still to be worked in.

- **`documentation/hosts-and-providers.md`:** a new heading in the section on ChatGPT, "The connection a run keeps open" (what is kept, how long, when it closes sooner, what stays the same, what does not use it, where it cannot be opened, how to see it, what is not known), and a new bullet in the privacy notice, **Keeping a connection open**.
- **`documentation/agents.md`:** under "Cost and context", what of a run on a plan is read from the cache and after what one reply is dear again; the paragraph "Confirm the plan for each run…", false since WP-409, now says when Tureen asks; and under "With the window closed", that a run on a plan ends with the window even at **Quit** unless it may go on.
- **The figures are the code's,** held by one test of the page (`test_step11_documentation`): 15 and 10 minutes, 55 minutes, eight at rest, 10 seconds for an opening, a keep-alive every 30 seconds, and a close's line in the log.
- **The trial's figures on the page are "92 to 94%" and "24 to 32%",** from the trial's own file (92.0 to 93.9, 24.1 to 31.8); this page's table above rounds them down.
- **Left out, for the user to say:** a change of network (the open point under WP-405); `documentation/model-updates.md` has no line on the WebSocket's address or its 60 minutes for a maintainer to check.

**The wide run at the end of the set, 2026-12-28.** Made in full, because the set changed how the window is told of plan use (WP-409's notice and line), the question at a folder's grant and the Plan page, and because one window test failed once on CI.

- **On the development machine:** each window test file the set changed, whole, once under the delay aid, one at a time: `test_chatgpt_window` (13 tests), `test_plan_page` (19), `test_agent_folders_page` (33), `test_agent_pages` (26), `test_import_confirm` (11), `test_window_daemon` (23), `test_quick_ask` (43), `test_preferences` (73) and `test_chat_view` (161, 2,973 delayed handoffs). All passed.
- **On CI:** three runs with `[arm]`, on `16056d7` (one x86 job failed, below; ARM green), `602f99a` and `863aecc` (an empty commit), both green on both architectures; a fourth on the mend, `f3290d2` (all green but core part 3, below), and a fifth on `7da02ae`: **all 15 jobs green on both architectures.**
- **A third, older test failed once, on the mend's own run** (`f3290d2`, core part 3): `test_running_commands.AgentsTests.test_an_agent_s_end_ends_its_commands_not_another_s_and_it_cannot_reach_another_s` (WP-266, step 10). It looked once whether the command of an ended sub-agent had ended, while `end_agent` asks a command to end and does not wait: the command ends a moment later on its own watching thread. The test now waits for it, for at most three seconds of the loop's eight (`7da02ae`, by name once here). Nothing of this step touches that path.
- **Two flaky tests, one cause, found and mended:** `test_chatgpt_window.PlanTests.test_planner_asks_separately_from_local_orchestrator` failed once on `82a3224` (x86, Flatpak part 1: the run had ended and nothing was posted), and `test_quick_ask.QuickAskTests.test_plan_default_questions_and_continue` once on `16056d7` (x86, part 3: no answer came). Both passed in every other run and here, plain and delayed. **The fault was the tests' own:** their helper answered the plan question with a response emitted by hand and then closed the dialog, and the close gave a second response, `cancel`. The window sent both answers on its pool of two workers (seen with a spy: `allow`, then `decline`, for one question), and where the second reached the engine first the run was declined. A press of the real button gives one response, so Tureen itself is not at fault. Both helpers now set the answer as the close's response and close once; the spy then showed one answer (`f3290d2`; both files three times plain and once delayed here, all passed). The fault is older than this step (the helpers are step 19's); the failure itself was not made to happen here.

### WP-417. A later task and the session's plan

**Added on 2026-12-28, after the user's first run on the new build** (run `1effda41`, [seen on the user's plan](#stop-and-look)). The session's plan document was given to a run whose task, an Undo, was not in it, with the line "If the task you are given now is not part of this plan, clear it with write_plan and empty content, or write a new one." The model cleared the document in a reply of its own (6 seconds, 51,000 input tokens), wrote none, and kept no checklist. **The user's word:** no more invitation to clear; a small task may work without a new plan; the checklist or the document should get the new details. The lead's proposal "A and B together" was taken.

**What it builds.** The line a later run is given after the session's plan document (`agent.plan_document.NOT_THIS`, words a model reads, in English) says three cases in place of the clearing:

1. **The task is part of the plan:** carry on with it.
2. **The task adds to what the plan describes:** do the work, with a checklist (`update_plan`) where it has three or more steps, and once it is done add a short section on it to the document, with `old_text` and `new_text` and not the whole again.
3. **The task changes what the plan decided, or is large work of another kind:** write a new plan document.

- **The document is cleared only where the person asks for it.** The tool still clears with empty content, and **Clear Plan…** stays.
- **Both forms of the note carry the line:** the whole document, and the one line with its title and handle where its checklist is completed.
- **No engine logic changes.** With **Plan first** on and an approval that stands, a new plan written in the middle of a run is not asked about: that run began without planning. **Plan Again** is still the way to have the next run plan first.
- **The user's page** (`documentation/planning.md`) says what a later run is told, and no longer that the orchestrator clears a plan a new task is not part of; `documentation/model-updates.md` where it holds the words.
- **Not built:** a control beside Send to plan one message first, and a record written by Tureen of the work since the plan (the lead's options C and D).

- **Done when:** the note's words are the three cases in both forms, the tests that hold the old words hold the new, and the user's pages agree.
- **Size:** S. **Triggers:** `page`.

**As built, 2026-12-28 (`a32076f`).**

- **The line, the same in both forms of the note:** "If the task you are given now is part of this plan, carry on with it. If it adds to what the plan describes, do the work, keeping a checklist with update_plan where it has three or more steps, and once it is done add a short section on it to the document with write_plan, giving old_text and new_text and not the whole again (read it first where you have only its handle). If it changes what the plan decided, or is large work of another kind, write a new document with write_plan. Do not clear the document unless the user asks for that."
- **The words in brackets are the builder's,** for the form that gives only the title and the handle, and for a document too long to give whole.
- **The tools' descriptions stay:** "a small task gets none" is of a new document, "empty clears it" is still true, and the checklist's "Skip it for a task of one or two steps" agrees with three or more.
- **One bound of a test moved** with the line's length (`test_plan_given`, the first request's growth in a small context).
- **Two things to know:** a run that plans first with a document standing reads "do the work" beside its own "Change nothing", and the policy still refuses changes while it plans; and a small task that has nothing to do with the plan fits none of the three cases, so it is only told not to clear.
- **Not proved with a real model.** The user's next run in a session with a plan shows whether `gpt-6.3-astra` follows it.

### WP-418. A cleared plan on the Plan page

**Added on 2026-12-28, for the same run.** Once the document was cleared, the **Plan** page showed nothing of it: no line, and no **Open Plan**, though versions 1 and 2 were kept and the plan window lists every version. **The user's word:** they saw no way to the old versions.

**What it builds.**

1. **A line on the Plan page** where the session's document is cleared and versions with a text are kept: that it was cleared and when, by the agent or by the person where the store can tell, and how many versions are kept.
2. **Open Plan there too:** it opens the plan window at the newest version that has a text.
3. **Restore, in the plan window:** on a version with a text that is not the session's document now, **Restore This Version** writes its text as a new version, the person's own as **Clear Plan…** is (`sessions/clearPlanDocument`), by a new call of the engine. Not offered while a run of the session is at work or waits for an answer.

- **The approval follows today's rule** (`plan_first.stands`): its mark stays, and stands again once the document is no longer cleared. The page then says which version was approved, as it does for a version written after an approval.
- **A later run is given the restored document** as any newest version.
- **New strings** in all 14 catalogues; the call in `engine-protocol.md` and in the tests that list calls.

- **Done when:** after a clearing, by the agent or by the person, the Plan page says so and opens the plan window at the last text; a version restored there is the session's document again, on the page, in the window's list and in the next run's note.
- **Size:** M. **Triggers:** `module` (if one is added), `string`, `call`, `page`.

**As built, 2026-12-28 (`57f7c88`).**

- **The line on the Plan page,** in place of the document's line: "The agent cleared the plan document on {date}." or "You cleared the plan document on {date}.", then "{n} earlier version is kept." in its plural forms. The count is of versions with a text. **Open Plan** opens the newest of them among the turns that stand, and one of a replaced turn only where there is no other. **Copy Plan** is hidden where there is nothing to copy, and "No plan yet…" is not shown beside the line.
- **Who cleared it needed nothing new in the store:** the agent's clearing is a `planDocument` activity with that version in its run's log, the person's is in no log. `sessions/planDocument` gives it as `clearedBy`. Should Tureen end between the agent's write and its event, the page would say "You".
- **`sessions/restorePlanDocument`** (`contextId`, `version` → `version`): the text written as the newest version, by the run that wrote the newest version that stands. Nothing is written where the newest has that text already. Refused in words while a run is at work or waits, for a version not kept or with no text, and where every version kept is of a replaced turn. A version of a replaced turn is restored as any other.
- **Restore This Version** in the plan window is off, with the reason as its tooltip, while a run works or waits; afterwards the window shows the new version, and a refusal is a toast.
- **After a restore the approval stands again** (`plan_first.stands`, unchanged), and the page says "Changed since you approved it (version 1 approved)" even where the text is the approved one, because the number is new. The next run's note says the same.
- **Left as it was:** the question of **Clear Plan…** still names only the timeline's line as the way to the versions, which is true and no longer the only way.
- **Eight strings,** one of them plural; `test_client`'s count of calls is 117. No file added to `tests/run_core.py`.

### WP-419. A folder's settings from the agent's tab

**Added on 2026-12-28, for the same run.** The session had **Writing files** at **Allow Without Asking**, and the run still asked before five edits: the folder was granted at **Ask Before Writing**, and for a write in a granted folder the folder's level alone decides (`tools/policy.py`). The level can only be changed in Preferences, some pages away. **The user's word:** "get to the preferences for a folder from the folder tab in the agents, and not have to dig into the global Preferences dialog".

**What it builds.** On the agent tab's **Folders** page (`widgets.agent_folders.FolderPicker`):

1. **Beside the working folder and each further folder that is granted,** its trust level in words (**Read Only**, **Ask Before Writing**, **Write Without Asking**) and a button, **Folder Settings…**.
2. **The button opens Preferences at that folder's own page** (`AgentFolders.open_editor`), where its level, network and the rest are changed as today. Nothing of the folder is edited on the tab itself.
3. **Back on the tab, the level shown follows** what was changed.

- **No change to what decides a question:** the folder's level still decides a write in it.
- **Not built, and not answered by the user yet:** one **Allow for This Run** that settles every waiting card of the folder, and a line beside **Writing files** where the folder still asks.
- **New strings** in all 14 catalogues; the user's pages on folders and on the tab.

- **Done when:** from a tab whose working folder is granted, one press shows that folder's page in Preferences, and a level changed there is the level the tab shows.
- **Size:** S. **Triggers:** `string`, `page`.

**As built, 2026-12-28 (`1cedd58`, with `[arm]`).**

- **The page showed the level already,** which the plan section did not know: the working folder's drop-down says "path (Ask Before Writing)", and each further folder's row has its level under its path. So the working folder's level now stands twice: in the drop-down, and on the new dim line under it that carries the button.
- **Folder Settings…** is on that line and at the end of each further folder's row that is granted; its tooltip and accessible name are "Folder Settings: {path}". A further folder that is not granted keeps "Not granted" and has no button. A folder inside a granted one says "In {grant}: {trust}", and its button opens the grant's settings.
- **The way to Preferences** is a window action, `win.folder_settings`, with the folder's id (`TureenWindow.show_folder`, `PreferencesDialog.show_folder`, `AgentFolders.show_folder`): the Preferences dialog that is open is used, the list of folders is read anew, and the folder's page is pushed once it is read. A folder no longer granted shows the list alone.
- **The level follows a change** by the notice of changed folders, which the page read already. The button works while a run is at work.
- **Two strings.** Three window tests in `test_agent_view` (the picker's tests are there), three times and once delayed.
- **Seen and not mended, not of this package:** with a very long path the working folder's drop-down does not shrink (869 px in the builder's test), and GTK logs that the content exceeds the window's width.

## Stop and look

**After WP-407, if the user chooses to spend plan allowance.** The lead reads the figures from the database and `daemon.log`.

1. Build, install and give an agent a small coding task in a disposable folder. Let one approval card wait for a minute or two. Expected: over 80% cached from the second reply on, and one connection in the log.
2. Ask it something more within ten minutes. Expected: the first reply is cached too.
3. The same in a chat with two short turns.
4. Stop a run in the middle of a reply, then sign out. Expected: the log says that each connection closed.
5. Compare **Manage usage** in ChatGPT before and after, to see whether the plan counts cached tokens for less.

**Seen on the user's plan, 2026-12-28 (run `1effda41`, 20:31, the lead read the database and the log at the user's word).** A follow-up task in a session with three earlier runs, `gpt-6.3-astra`, 10 replies in 134 seconds:

- **One connection:** the log has "ChatGPT connection opened for run …: new" and, ten minutes after the run, "closed …: its rest is over; 724 seconds old, 10 requests".
- **The cache:** 7% of the first reply's input (51,076 tokens, eight hours after the session's last run), then 96 to 100% of each of the nine that followed; 90% of the run's 544,494 input tokens, against 8% in the two runs at midday.
- **A wait of 21 seconds on approval cards cost nothing:** the reply after it was 98% cached.
- **Not yet tried:** a second run within ten minutes (point 2), a chat (3), Stop and sign-out (4), and **Manage usage** (5).

**WP-409 can be tried as soon as it is built:**

1. Open the ChatGPT host in Manage Hosts. Expected: **Ask before each use** is on, since this sign-in is older. Switch it off.
2. Send a chat message, run an agent and ask something in Quick Ask. Expected: no plan question, and **Using ChatGPT plan** beside each.
3. Close the window while an agent works, once with the second switch off and once on. Expected: the run ends, then goes on.
4. `tureen run` on a terminal. Expected: it asks.

**WP-410, as soon as it is built:**

1. In Preferences, on the **Tools** page, press **Reset to Default** on **Maximum turns**, **Running commands** and **Paid hosts**. Your own values hide the new defaults until then.
2. Set the folders the agent may change to **Write Without Asking**. Folders granted before keep their level.
3. Give an agent a coding task. Expected: no question about the search, a file or a sub-agent, and one for the run's first command that needs it.

**WP-411, as soon as it is built:** open the **Plan** page of a session with a long plan. Expected: the checklist and the three buttons under the switches, then the document.

## Later, perhaps

- **Sending only what is new,** if uploads are found to slow long runs down.
- **WebSockets for the OpenAI API-key host.** Its cache works over HTTP, so only time could be gained.
- **Quick Ask** on a kept connection.

## Risks

- **One trial, one model, seconds between replies.** WP-404 and the stop measure the rest.
- **OpenAI may change how a plan's requests are cached,** either way. The preview's pages promise nothing of it.
- **The plan may count usage otherwise** than the rate card. Then less is gained than the table says.
- **Images may be read again after a fall back to HTTP:** OpenAI's guide says that it may treat a tool's images otherwise on the two routes.
- **An idle connection may be cut** by a router or a proxy. The next reply is then paid in full, once.
- **With asking off, plan allowance is spent without a word before it,** also by a role or a sub-agent that is bound to the host. What is left is the line, Stop, the run's own limits and the pause at the plan's limit.
- **OpenAI may come to define background use** more narrowly than a switch in Manage Hosts. The second switch would then have to ask for each run.
- **With WP-410 nothing asks before a run on a paid host has spent much.** Turns, calls and paid hosts were three separate stops, and all three go. What is left is the run's answer, the rules for stuck runs, Stop, and a budget or a time limit where the person sets one. A budget counts nothing on OpenAI, Anthropic and Google Gemini, which give no price. A time limit works there.
- **Files are changed unasked in new folders.** **Revert…** puts back what the file tools changed, not what a command or git changed.
- **One yes to a command covers the next ones.** Where commands are not contained, a yes to a harmless one also lets a harmful one run later in that run.

## Related

- [Development plan](README.md), [step 19](step-19.md) (the ChatGPT host, WP-385 to WP-393), [the trial](../experiments/ws-trial/trial.py), [engine protocol](../engine-protocol.md#hosts).
