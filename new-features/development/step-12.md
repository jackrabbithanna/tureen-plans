# Step 12: a model the agent names, and what a model reads of a tool's result

Written on 2026-12-20. This page cuts step 12 of the [development plan](README.md) into packages, from WP-275 on. **Eighteen packages: sixteen proposed at the start, and WP-291 and WP-292 added on 2026-12-20 during the build, between WP-282 and WP-283.** The user named the first matter on 2026-12-20, from a run of their own: an agent asked to use "OpenAI's Luna" was told the model was "no longer available", used another, and said Luna was unavailable. Luna was there. The lead read the run in the store and the source the same day ([what the user saw](#what-the-user-saw), [what the source has today](#what-the-source-has-today)), and **the user decided seven points the same day** ([the table](#decided-on-2026-12-20)): among them, that what a model reads of a tool's result follows the model's context, with settings, and that a tool may use a near name. **The user confirmed the lead's three readings of those points the same day** ([answers 8 to 10](#answered-on-2026-12-20)); and, of four options for reading a stored result in a run with no file tools, chose a tool of its own ([answer 11](#answered-on-2026-12-20)). **The user named a second matter the same day:** the plan an agent keeps, which becomes the session's, has a page of its own in the tab, may be given to a sub-agent, and may be approved before the work begins. The lead read what the source has ([the plan today](#the-plan-what-the-source-has-today)), and the user decided thirty-nine points the same day ([the table](#the-plan-decided-on-2026-12-20)), each from options the lead described, which are kept ([the options considered](#the-plan-the-options-considered)). Nine more packages follow from them, [WP-282](#wp-282-the-plan-is-the-sessions) to [WP-290](#wp-290-questions-with-options); four of the points, and the last two packages, came of [a comparison with other agents](#compared-with-other-agents) the user asked for. **Every question is answered.** **Nothing is built until step 11 is finished.** More packages follow as the user describes them or picks them from the [package proposals](package-proposals.md).

The title is a working one, to be changed when the step's packages are all named.

| Part | What it holds |
| --- | --- |
| [What step 12 is](#what-step-12-is) | The step, in six lines |
| [What the user saw](#what-the-user-saw) | The run of 2026-12-20, from the store and the log |
| [What the source has today](#what-the-source-has-today) | `list_models`, the executor's bound, the name's check, and every other tool held against the same faults |
| [Decided on 2026-12-20](#decided-on-2026-12-20) | The user's seven points, and four answers |
| [The design, as proposed](#the-design-as-proposed) | The list, the name, the bound, the file tools, the instructions |
| [Questions for the user](#questions-for-the-user) | Three readings of the lead's and one choice of four options, all answered, kept as they were put |
| [The plan: what the source has today](#the-plan-what-the-source-has-today) | `update_plan` as step 10 built it, where it is shown, and what it lacks |
| [The plan: decided on 2026-12-20](#the-plan-decided-on-2026-12-20) | The user's thirty-nine points |
| [The plan: the options considered](#the-plan-the-options-considered) | Each choice as it was put, what speaks for and against each option, and which was taken |
| [The plan: the design, as proposed](#the-plan-the-design-as-proposed) | The session's plan, the page, a sub-agent's plan, a plan approved first, a run's end |
| [The packages](#the-packages) | WP-275 to WP-290, proposed |

---

## What step 12 is

- **Its first part is the user's own,** from a fault they met: a model an agent names is found, or the agent is told truly why not ([WP-275](#wp-275-list_models-that-always-fits) to [WP-277](#wp-277-no-result-is-a-count-alone), [WP-280](#wp-280-the-agents-instructions)).
- **Its second part came of the first:** what a model reads of one tool's result is worked out from the model's context, not one fixed figure ([WP-278](#wp-278-the-limit-follows-the-model), [WP-279](#wp-279-the-file-tools-follow)).
- **Its third part is the user's own too,** asked for on 2026-12-20: the plan an agent keeps ([WP-282](#wp-282-the-plan-is-the-sessions) to [WP-290](#wp-290-questions-with-options)). It takes in row B1 of the package proposals, a plan the person approves before work begins, which step 10 left open (its row 30).
- **None of the first two parts is a row of the package proposals.** The nearest rows there are B13 (a context size the person gives, for a host that reports none), which decides how often WP-278 falls back to its fixed figure, and E5 (names grouped by provider in the picker).
- **It is built after step 11,** by the user's word. No branch is cut. Step 11 stands at WP-272 (`a34b142`), with WP-273 and WP-274 to come.
- **More packages follow,** as the user describes them.

## What the user saw

From the user's store, `~/.local/share/tureen/tureen.db`, and `daemon.log` beside it, read by the lead on 2026-12-20 without writing to either. The session is `d9d286e2-6615-40fa-b022-46d455eabd1c`, an agent's run of 27 seconds on 2026-12-20 from 09:06:49, on the natively installed Tureen 0.21.0 (a build from before WP-270: its request still names the Conductor's preset). The agent's own model was `gpt-6.2-sol` on OpenAI, to which the orchestrator's and the writer's roles are both bound. The task, in the user's words: "Using our tools, generate a short story about two friends, a parakeet and a hawk, using OpenAI's Luna."

| Turn | What the agent did | What it was given |
| --- | --- | --- |
| 1 | `list_models {"kind": "chat"}` | "871 chat models may be used. The structured result (156142 bytes as JSON) is too large to give here. It is not stored, so it cannot be read here." No name. |
| 2 | `generate_text` with `model: {"host": "OpenAI", "name": "Luna"}`, the name guessed from the task | The run stopped to ask: "Allow Generate Text to use Luna on OpenAI?", a paid model. The user answered Allow Once after six seconds. |
| 2, answered | The same call, now allowed | "Luna on OpenAI cannot be asked: Selected model is no longer available.", in 4 ms, from the catalogue's held list. The log has it as a warning at 09:07:02. |
| 3 | `generate_text` with `role: "writer"` | "gpt-6.2-sol on OpenAI replied, stored as text#1", a story of 317 tokens in 8.8 seconds. Not asked about: Paid Models is asked once for a run. |
| 4 | Its answer | "OpenAI's Luna was unavailable, so I used OpenAI's GPT-6.2-sol to generate the story instead.", and the story. |

- **Luna was there.** OpenAI's list of models, read once with the user's key on 2026-12-20, has 95 models, three of them with the word: `gpt-6-luna`, `gpt-5.6-luna` and `gpt-6-luna-healthcare`.
- **The run cost** 12,131 tokens in, 8,728 of them read from the cache, and 744 out, all on `gpt-6.2-sol`.
- **Four things went wrong, each on the one before.** The agent was given no name to choose from. It named a model that is not one. It was told something false about it, after the person had been asked to pay for it. And it passed the false reason on as its own finding.

## What the source has today

Read by the lead on 2026-12-20, on `agentic-architecture-step11-agent-ux` at `a34b142`. Each package checks again what it builds on.

**The list.**

- **`list_models` gives every model of a kind in one answer** (`ListModels`, `src/tools/tureen.py:296`). Its one parameter is `kind`: chat, decision, image, or collections. There is no host, no search and no limit.
- **Every entry is whole:** the host's name, its id of 36 characters, the model's name, `paid`, `roles`, and for a chat model `vision`, `tools` and `structuredOutput`. That is about 180 bytes a model: 871 models made 156,142 bytes.
- **It stores nothing.** Its result is `structured` and a one-line summary, with no artifact.
- **Names alone would not fit either.** 871 names come to about 24 KB.

**The bound.**

- **A model reads at most 16 KiB of a structured result** (`CONTENT_BYTES`, `src/tools/executor.py:407`, "some four thousand tokens"). Up to that, the model reads the summary and then the JSON; past it, the summary and a note on where the whole is (`_too_large`, `executor.py:617`; the branch is at `executor.py:2585`).
- **The note has two endings.** With an artifact: its handle, `{{handle}}` to put it into a later call's text, and a path into it. With none: "It is not stored, so it cannot be read here."
- **The figure is Tureen's own and one for every model.** It is no setting. `src/tools/mcp.py` and `src/agent/subagents.py` import it, and `find_tools` is sized under it (`FOUND_BYTES`, 12 KiB, `src/tools/finding.py:45`).
- **It does two jobs.** It bounds what a model reads, and what the run's log keeps of a result in an event's metadata (`_small_parts`, the structured value, `facts`).
- **It bounds the structured part alone.** A result's summary is not held to it: `read` gives up to 32 KiB (`READ_BYTES`, `src/tools/os.py:69`) and `fetch_url` 50,000 characters unless the model asks otherwise (`DEFAULT_CHARS`, `src/tools/web.py:69`), whatever the model's context.
- **A stored result is read two ways:** by `{{handle}}` in another call's text, or by `read` with `{"ref": handle}`, which pages a stored text (`src/tools/os.py:874`). `read` is a file tool. The user's run had none.

**The name.**

- **A call names a model as `{host, name}` or by a role** (`src/tools/target.py:37`). The host is found by its id, its name with case set aside, or its short name. The model's name is taken as given: "whether the model may be used is the policy's to say".
- **The policy asks the person before anything looks for the model.** The approval's words are made from the name as given.
- **`generate_text` looks for it when it runs,** by the function a tab uses (`chat_run.check_target`, `src/chat_run.py:416`): the name must be one of the catalogue's held list for the host, exactly, or it raises "Selected model is no longer available." (`chat_run.py:435`).
- **Those words are a tab's, for a person, and translated.** They are true of a model that was chosen and has gone. `host_error` (`src/tools/tureen.py:153`) passes any words that are not a host's failure on to the model as they are, so in another language the model reads that language, against the tools' own rule.
- **`decide` already does it the other way** (`Decide.risk`, `src/tools/tureen.py:754`): before anything is asked, from the held list, in English, and naming what there is: "… is not a decision model, so decide cannot ask it. The decision models of … are: …". That list has no bound.
- **Nothing tells an agent what to do** when a model the person named cannot be used. The default instructions say "If a call fails or is refused, read why, then try another way or tell the user."

**Every other tool, held against the same faults.**

| Tool | A result too large to read | A model's name |
| --- | --- | --- |
| `list_models`, each kind | **The fault.** Chat at about 90 models; image sooner, each entry holding its settings; collections at about 150. | Names none |
| `list_agents` | The same fault, unlikely: every sub-agent of the run, not stored (`subagents.py:1461`); about 100 of them in one run | Names none |
| `generate_text` | Stored as `text#n`. A large JSON reply is a handle and a path | **The fault** |
| `generate_image` | Images are artifacts | Looked for as it runs, after the approval (`image_run.model_entry`); its words not yet read |
| `decide` | Stored as `decision#n`, small | Checked first, in English; its list unbounded |
| `spawn_agent` with `model` | Small | Not looked for at the call; the sub-agent's first request would fail. Not yet read |
| `search_collection` | Stored as `passages#n`, but past 16 KiB the model reads the count and the handle, no passage. Its default budget, 8,000 tokens, is about 32 KB | By a collection's name, with its own words and list |
| `wait_agent` | Cut until it fits (`_shown`, `subagents.py:1598`) | Names none |
| `find_tools` | Fits its answer to 12 KiB: the pattern for the list | Names none |
| An outside server's tool | Stored, and its text cut to fit with the handle (`mcp.py:717`) | Names none |
| `ls`, `find`, `grep`, `read`, `git`, a command | Caps of their own, a handle `read` pages. Not held to 16 KiB, nor to the model | Name none |
| `fetch_url` | Stored whole; 50,000 characters given unless asked otherwise | Names none |

- **In a chat with tools** the same executor answers, so the same holds there.
- **What Tureen's own MCP server gives an outside client** of `list_models` is bounded by the line (`LINE_MOST`, `src/mcp/server.py:140`), not by this figure. Not yet read further.

## Decided on 2026-12-20

The user's points, in the session.

| # | Decided | In the user's words |
| --- | --- | --- |
| 1 | **A step 12 is begun, and these are its first packages.** | "Ok, let's start a step-12 plan and have the fixes for this be the first packages in that step." |
| 2 | **What a model reads of a result follows the model's context,** not one small fixed figure. | "I think its more appropriate to tie it to the model's context capability vs. a small hardcoded limit. Although we will use and want to support small models, we don't want to hamstring larger models." |
| 3 | **The figures to start with:** the least of an eighth of the context and 32,768 tokens; 16 KiB where the context is not known. | "Figures look good to start with" |
| 4 | **It has settings, two.** | "I like the idea of a setting(s) for this." Asked whether the share or the ceiling should be settable beside the limit: "Yes two settings is good." |
| 5 | **The file tools follow the same pattern.** | "I think its appropriate file tools follow a similar pattern." |
| 6 | **A tool may use a near name, and the agent does not stop:** it uses its best guess, and says what it settled on and used. | "The tool can use a near name, the orchestrator is making its best probability of the model to use. It should report what it settles on and uses, but should use its best guess without stopping." |
| 7 | **Built later, after step 11.** | "These packages will be built later, after step 11 is finished." |

### What follows from these

- **The list still has to give a part of itself** (WP-275). At the ceiling a result may be about 128 KiB, and the user's list was 156 KB; a small model is given far less.
- **The bound is two things now:** what a model reads, by its context; and what the log keeps, a fixed figure of its own.
- **A name is looked for before the person is asked,** so that the approval names the model that will be asked (WP-276).
- **"Report what it settles on" is in two places:** the tool's result names the model it asked and the name it was given, and the agent's answer says which model was used and why (WP-280).

### Answered on 2026-12-20

The user's answers to the lead's three readings, the same day: "You correctly understood my intent for 1." and "Correct about 2 and 3." Answers 44 and 45 came later the same day, after [the plan's points](#the-plan-decided-on-2026-12-20), which hold the numbers between; they were what WP-277 had left to be made final.

| # | Question | Answered |
| --- | --- | --- |
| 8 | Several near names (question 1) | **The tool lists them, and the orchestrator picks one and calls again, without stopping for the person.** With one near name the tool uses it. The tool never picks among several. |
| 9 | Which two settings (question 2) | **The share of the context and the ceiling.** A person who wants one fixed figure sets the ceiling. |
| 10 | A chat's tools (question 3) | **The two settings hold for a chat's tools too.** |
| 11 | Reading a stored result with no file tools (question 4) | **Option 3: a tool of its own, beside `view_image`,** in every run. "Yes, I like Option 3 as well." Whether `read` then keeps reading by a handle was asked with it and not answered then: see 45. |
| 44 | The name of the tool that reads a stored result | **`read_result`,** its title "Read Stored Result". Of three names the lead described (`read_result`, `view_stored`, `read_handle`): "For 1. a is good." |
| 45 | Whether `read` keeps reading by a handle | **It does not: `read` is a file's alone,** and a call of it with a handle fails in words that name `read_result`. "For 2. proposal is accepted." No saved recipe is kept working for it: "There are only test recipes existing that are irrelevant and can be deleted." |

## The design, as proposed

By the lead, on the decisions above. Each package is made final when it starts.

### The list

- **Two ways to ask for a part:** `host`, found as a call's host is found; and `query`, words that must each be in a model's name, case set aside. And `limit`.
- **Grouped by host:** the host's name, id and `paid` once, then its models, each with its name, its roles and what it takes.
- **Where the whole would pass the measure,** the answer is what does fit and is most use: each host's count, the models bound to roles, and one sentence on how to narrow ("give host, or query with a word of the name").
- **Never "not stored".** The same for collections.
- **The tool's description says so,** since the description is what a model reads before it calls.

### The name

- **One check, before the approval,** for `generate_text`, `generate_image` and `spawn_agent`; `decide` keeps its own, with its list bounded. It reads the catalogue's held list and, where the name is not in it, asks the host once more, for a model added since.
- **An exact name:** as now.
- **No exact name, one near one:** a model the run may use, on that host, whose name holds the words given. The tool uses it. The approval names it. The result says both: "gpt-6-luna on OpenAI replied (you named Luna), stored as text#1".
- **No exact name, several near ones:** the tool asks nothing and nobody, and says so in English: "OpenAI lists no model named Luna. Its models with that word are gpt-6-luna, gpt-5.6-luna and gpt-6-luna-healthcare. Name one." The orchestrator picks its likeliest and calls again ([answer 8](#answered-on-2026-12-20)).
- **No near name:** "OpenAI lists no model named Luna. list_models with host and query finds its names."
- **"No longer available" stays** for a tab's chosen model, and for a role's model that has gone, where it is true. What a model reads is the tool's own English.
- **What was named and what was asked are both kept** in the result's metadata, so the card in the window can say it.

### No result is a count alone

- **A structured result too large to read and not stored** is stored by the executor itself, and the note names its handle. No tool's answer ends "it cannot be read here".
- **What is too large to read whole is cut to fit, with the handle,** as an outside server's text is: `search_collection` gives the first passages that fit, not their count alone; `list_agents` is cut as `wait_agent` is.
- **A test holds every built-in tool to it:** each is given its largest answer, and what the model reads must say more than how much there was.
- **A tool of Tureen's own reads a stored result** ([answer 11](#answered-on-2026-12-20)), beside `view_image`, which does it for images. It is in every run, a chat's and a sub-agent's too, whether the run has a folder or not. Its name is `read_result`, and its title "Read Stored Result" ([answer 44](#answered-on-2026-12-20)).
- **It pages a stored text** by its handle, from an offset, as `read` pages a file; **and reaches into a stored JSON** by a path, `passages#1.hits[3]`, as `{{handle}}` does in text. What it gives is held to the same measure as any result.
- **Every note that names a handle names this tool:** the executor's, `fetch_url`'s, an outside server's, `wait_agent`'s, and the file tools' own lists.
- **`read` no longer reads by a handle** ([answer 45](#answered-on-2026-12-20)): one way to read a stored result, and `read` is a file's alone. A call of it with a handle fails in words that name `read_result`. A stored run's calls stay in its history as they were. A recipe whose step reads a handle with `read` fails its check in the same words; the user's own are test recipes and are not kept working. **Corrected on 2026-12-20, by the build of WP-277:** no recipe's check can reach those words. A recipe that names `read` works in a folder, and such a recipe has a prompt and no steps, so one with a step is refused before any argument is read, in the words it had; a prompt recipe's call of `read` with a handle fails as it runs, in the tool's words. A recipe run as a sub-agent is given `read_result` where its parent has it, since a file variable may be a handle. The folder's rules of step 11 are not touched.

### The limit follows the model

- **One function,** beside the output cap's (`agent.context.output_cap`, WP-240), gives what a model may read of one result, in tokens: the least of a share of the context it is loaded with and a ceiling. Bytes are four to a token, as the estimate counts.
- **Two settings** ([answer 9](#answered-on-2026-12-20)): the share, an eighth to begin with; and the ceiling, 32,768 tokens to begin with. Proposed names: `agent.result_share` and `agent.max_result_tokens`, beside `agent.max_output_tokens`.
- **Where the context is not known:** 16 KiB, or the ceiling where it is lower.

| The model's context, in tokens | What it reads of one result | Against today's 16 KiB |
| --- | --- | --- |
| 8,000 | 1,000 tokens, about 4 KB | A quarter |
| 32,000 | 4,000 tokens, about 16 KB | The same |
| 131,072 | 16,384 tokens, about 64 KiB | Four times |
| 262,144 and more | 32,768 tokens, about 128 KiB | Eight times |
| Not known | 16 KiB | The same |

- **Who uses it:** the executor, an outside server's result (`mcp.py`), `wait_agent`, `find_tools`, and the list of WP-275. A sub-agent's results are measured by its own model. A chat's tools too.
- **Who has no model:** a `tool` run, and an outside client of Tureen's server. The fixed figure.
- **The log's own bound stays fixed,** under a name of its own.
- **A result already in the history stays as it was written.** A request is the same bytes up to what is new (WP-251), and a history that outgrows a smaller model is summarised as now.
- **Two results in one reply** may come to a quarter of the context. Summarising is what answers that; the package measures it.

### The file tools

- **Each has a cap of its own today,** whatever the model: `read` 500 lines or 32 KiB; `ls` and `find` 1,000 entries; `grep` 200 lines; a command's output its last 200 lines or 16 KiB; `fetch_url` 50,000 characters.
- **Each follows the model** by WP-278's function and its settings.
- **Not by one figure for all,** without a look first: an eighth of the context would halve what `read` gives a model of 32,000 tokens, and a page of half the size costs twice the calls against Maximum tool calls. The package begins by measuring what each gives a small and a large model, and puts each tool's figures to the user.

### The instructions

- **To use a model the person names,** find its name with `list_models`, by host and a word, where it is not known exactly.
- **Where a model the person named cannot be used,** use the likeliest other and go on, without asking; and say in the answer which model was used and why, in the tool's own words.

## Questions for the user

Three readings the lead made of the answers of 2026-12-20, and one proposal. **The three were confirmed by the user the same day** ([answers 8 to 10](#answered-on-2026-12-20)) and are kept as they were put. **The fourth was answered the same day,** from four options the lead described ([answer 11](#answered-on-2026-12-20)).

1. **Several near names.** With one near name the tool uses it. With several, the lead read "the orchestrator is making its best probability of the model to use" as: the tool lists them, and the orchestrator picks and calls again, without stopping for the person. The other reading: the tool itself picks among several, by a rule (the newest, or the shortest name). Which? **Answered: the first.**
2. **Which two settings.** The lead read "two settings" as the share and the ceiling, which together are the whole rule; a person who wants one fixed figure sets the ceiling. The other reading: the limit itself as one setting, and one of the two beside it. Which? **Answered: the share and the ceiling.**
3. **A chat's tools.** The settings are named `agent.…`, beside the output cap's, and proposed to hold for a chat's tools too. Is that right? **Answered: yes.**
4. **Reading a stored result with no file tools.** A run with no working folder has no `read`, and today four things already give it a handle it cannot open: a page of `fetch_url` past its cut, an outside server's text past its cut, a sub-agent's answer cut by `wait_agent`, and the passages of `search_collection` past the bound. **Answered: option 3.**

   | Option | What | For | Against |
   | --- | --- | --- | --- |
   | 1 | Nothing new: the agent reads what fits and passes the rest on by `{{handle}}` | No work, no tool | The notes still name a handle the agent cannot open |
   | 2 | `read` by a handle alone, in every run | One tool, built already | `read` becomes two things: the file tools share one switch, are there only with a folder and hold Run back without one (WP-268, WP-270). It pages by lines, and a stored JSON is likely one long line |
   | 3 | **A tool of its own, beside `view_image`.** Chosen | The folder's rules untouched; JSON read by a path; the same in a chat, a sub-agent and a run with no folder | One more tool in every request, about 150 tokens; one new title in 14 catalogues |
   | 4 | Each tool pages itself | No new tool | Paging asks again: a page or a search may differ the second time, a model's reply cannot be asked again, and an outside server's parameters are not Tureen's |

## The plan: what the source has today

Read by the lead on 2026-12-20, on `agentic-architecture-step11-agent-ux` at `a34b142`. Built in step 10 as [WP-265](step-10.md#wp-265-a-plan-the-agent-keeps). Each package checks again what it builds on.

**The tool.**

- **One tool, `update_plan`, "Keep a Plan"** (`UpdatePlan`, `src/agent/plan.py:118`). Each call gives the whole plan: 1 to 50 steps, each a text of at most 500 characters and a status, `pending`, `in_progress` or `completed`; and an explanation of at most 1,000 characters, where the model gives one (`plan.py:47`). A plan that does not fit is the call's error, in words, and nothing is written.
- **It is a tool of the loop's own,** as the five of sub-agents are: never offered in a chat, to a recipe's run, or to an outside client of Tureen's server.
- **Never asked about, and not counted** toward Maximum tool calls (`Tool.unasked`, `plan.py:125`; `BY_OWN`, `src/tools/policy.py:473`). A deny rule and the switch still refuse it.
- **Written as an activity of the type `plan`,** one for each call, each in place of the one before: the id `plan` for the run's first agent, `plan-{its id}` for a sub-agent (`activity_id`, `plan.py:77`).
- **A summary keeps it:** the agent's newest plan follows the summary's note word for word (`src/agent/summary.py:88`).

**Where it is shown.**

- **In the timeline, one row, "Plan",** after the person's message, with how many steps are done ("2 of 5 done"), the explanation and a line a step, drawn again in place (`PlanRow`, `src/widgets/timeline.py:1183`; `_place_plans`, `timeline.py:1869`). A sub-agent's is inside its group.
- **On the command line:** `tureen run` prints the plan as it changes (`src/cli/runner.py:509`); `tureen history show` and an export give each agent's plan as it last stood.
- **The switch, "Plan",** is on the tab's Sub-agents page (`AgentSwitches`, `src/widgets/tool_switches.py:337`), since step 11 made the lower half pages (`src/widgets/agent_view.py:1088`: Folders, Tools, Sub-agents, Models, Asking, Instructions). It is on in a new session. It is there because the plan and the tools of sub-agents are both the loop's own, not because it is about sub-agents.
- **A saved agent holds the switch,** as one of the names in its `tools` (`src/agent/saved.py`).

**A sub-agent.**

- **A child has the plan whenever the run has it on,** and keeps one of its own (`src/agent/subagents.py:1132`).
- **`spawn_agent` takes a task, a recipe with its variables, a name and tools** (`SPAWN_INPUT`, `subagents.py:254`). No plan.
- **The parent never reads a child's plan.** `list_agents` gives each child's id, name, state and turns (`subagents.py:1461`); `wait_agent` and the note at a child's ending give its answer.

**What it lacks.**

- **The plan is a run's, not the session's.** Each run of a session begins with none, and step 10 says so: "Not carried: a plan of an earlier run of the session that no summary had kept." What a later run's model still reads of an earlier run's calls of `update_plan` is not yet read; WP-282 reads it first.
- **It has no place of its own.** In a long run the row is far above what is being read.
- **The person cannot change it** but by telling the orchestrator.
- **Nothing looks at it when a run ends.** A run may end with steps in progress, and nothing says so.
- **Nobody approves it.** "A plan you approve before the work begins" is in `documentation/agents.md`'s "Not built yet", in step 10's left open (row 30), and row B1 of the [package proposals](package-proposals.md).

## The plan: decided on 2026-12-20

The user's points, in the session. The user asked for "another set of packages" for "agent session plans, plan related tools, and ability to view the current plan for the session in the UI", and for recommendations and questions. The lead put ten questions, and the options for those the user asked about; all are answered.

| # | Decided | In the user's words |
| --- | --- | --- |
| 12 | **These packages are part of step 12.** | "These packages should be included in step 12." |
| 13 | **The plan is the session's,** carried from one run of it to the next. | "I think the plan is the sessions." |
| 14 | **A saved agent holds no plan.** A new session begins with none. | "I don't think we need to save the plan in the agent configuration we are building. A fresh session with a particular agent configuration can have a new plan generated, or not." |
| 15 | **The plan is seen on a page of its own in the lower half.** | "let's start with a plan page in the lower half." |
| 16 | **The Plan switch moves to that page** from Sub-agents. | "Yes the plan switch should move from sub-agents to the new page." |
| 17 | **The person does not edit the plan.** They ask the orchestrator to change it. | "Let's start without letting the user edit it, they can prompt the orchestrator to modify the plan, similar to how we are doing now in claude code." |
| 18 | **The orchestrator may give a sub-agent a plan,** as it sees fit: for one step of its own, for several, or for something else. The child owns it from then on. No tie between a child's plan and a step of the orchestrator's. | "the orchestrator could write a sub-agent its own plan. So the orchestrator session has the overarching plan, and then optionally can provide sub-agents with a subplan." Of the lead's options: "A, B with the child as owner, and C. Not D at this time. IMO the orchestrator should be free to write a sub-agent's plan as it sees fit, which maybe for a step in the plan, multiple, or something else." |
| 19 | **The orchestrator reads of a child's plan the count and the step in progress,** and the whole plan once, when a child ends with steps not completed. | "On the "count" question, use b. your recommendation." |
| 20 | **A plan approved first is a planning part of the same run, held by the policy.** | "Let's go with option 1 for question 6." |
| 21 | **While planning, the web is read and sub-agents that read may be started.** | "For the questions for that option, I like your recommendations." |
| 22 | **A saved agent holds both switches,** Plan and Plan first. | "yes we can keep the Plan switch in the agent configuration."; and of Plan first, where the lead proposed that it is held too: "Can go with your recommendations for the two open questions." |
| 23 | **A run that ends with steps not completed is not asked to go on.** The person is told, and the next run is told. A note before the run ends is added only if the real check shows plans left unmarked. | "For question 9, I like your recommendation as well." |
| 24 | **No more plan tools yet.** | "Can go with your recommendations for the two open questions." |
| 25 | **This page keeps the options considered, and the user's page is a new one,** `documentation/planning.md`. | "The step-12.md should document the options considered. We should create a ./documentation/planning.md with user documentation for how the plan system works." |

| 26 | **A call with no steps clears the plan,** and the page says where a plan is of an earlier run. | Of [six points of the design](#six-points-of-the-design) the lead put with their options: "For 1. use recommendation." |
| 27 | **The Plan page is the last of the pages,** after Instructions, its title carrying the count while steps are left. | "For 2. use c." |
| 28 | **Plan first is a setting of the session's, off by default.** | "For 3. a, off by default." |
| 29 | **Planning ends by the model's answer,** with no tool of its own. | "For 4. Do a." |
| 30 | **An approval is the session's:** once a plan is approved, the session's later runs do not plan first, until the person sets it to plan again. | "For 5, I think c." |
| 31 | **While planning, a command on the unasked list runs,** and every other is refused. | "For 6, use b." |
| 32 | **A session's approval is kept in the session's record, and the setting is left on.** The Plan page says both, that Plan first is on and that this session's plan was approved, and has a button to plan again. | Of the lead's proposal, quoted back: "this is approved." Of the page: "I like this". |
| 33 | **`tureen run --plan-first` plans again in a session already approved.** | "--plan-first should plan again for an approved session." |
| 34 | **The setting is `approval.plan_first`,** true or false, off by default: with the asking settings, since the policy holds it and the person approves, and in the words of the switch and the flag. | "Propose a value for the setting's final name." The lead proposed it, over the working name `agent.plan_first`; asked whether to write it here: "Yes" |
| 35 | **The engine's call for a session's plan is one of its own, `sessions/plan`.** | Of [what was left to be made final](#what-was-left-to-be-made-final), put by the lead with its options: "For WP-282, all your recommendations." |
| 36 | **The note a later run is given** is in the form of a summary's: its words, the plan as compact JSON, and how many steps are not completed. | The same. |
| 37 | **The Plan page's words** where there is no plan, where the switch is off, and where the plan is of an earlier run. | "WP-283, proposal accepted." |
| 38 | **`spawn_agent`'s `plan` is a list of steps' texts,** every one pending. | "WP-284, use your recommendations." |
| 39 | **The words a child reads with a plan it was given.** | The same. |
| 40 | **What `wait_agent` and `list_agents` give of a child's plan is structured:** `plan: {done, steps, inProgress}`. | The same. |
| 41 | **A session's approval is a mark on the session that the engine alone writes:** set on Approve, cleared by Plan Again through `sessions/update`. No setting, file or imported agent sets it. | "WP-285 use recommendations." |
| 42 | **The words of the page's line, its button and the card's heading.** | The same. |
| 43 | **A run an outside client started is asked as for any approval:** in Tureen's window, or by a form of the client's where it takes one; unanswered in time, it ends with the plan and says it was not approved. **Left out on 2026-12-20, by the user ("Leave point 43 out of WP-285 as you recommend"):** Tureen's MCP server starts tool runs alone, so no outside client can start an agent's run and none can plan first. In its place a plan's question that nobody answers within `approval.wait_seconds` ends the run with the plan as its answer and says it was not approved, whoever started the run. | The same. |
| 46 | **The plan that is approved has a text:** the model's answer that ends planning, with its approach, key decisions, how it is tested and its assumptions. It is kept with the approval, shown on the Plan page over the steps, and given to later runs with them. `update_plan` does not change. | After [the comparison](#compared-with-other-agents): "Let's add 1,2,3, and 4. Ask me questions with option if necessary". Of three options: "The model's answer (Recommended)" |
| 47 | **A role, planner:** while a run plans first, the orchestrator's requests go to the planner's model, and after the approval the orchestrator's model goes on with the same history. Unbound, nothing changes. **The window and the user's page warn** that the prompt cache and the reasoning carried are lost at the change. | "I like option 1, but we could have documentation or help text warning about the prompt cache / carried reasoning" |
| 48 | **The agent may ask the person a question with options to pick from, in any agent's run:** a tool of the loop's own, the run stopping on a card. | "In any agent run (Recommended)" |
| 49 | **While planning, any command runs in the sandbox with the run's folders held read-only;** where no sandbox can be started, it is asked about each time. This adds to point 31: a command of the unasked list runs as before. | "Read-only sandbox (Recommended)" |
| 50 | **The words of the planning instructions,** as [the design](#a-plan-approved-first) gives them; and **no command is kept running past its call while planning.** | Of what the new parts had left to be made final, each with the lead's proposal: "Use your proposals for the remaining items" |
| 51 | **The words of the planner's warning,** on the role's row and on the card, and **a note in the timeline where the model changes,** as [the design](#a-model-for-planning) gives them. | The same. |
| 52 | **The tool that asks is `ask_user`, "Ask a Question",** with the words of [the design](#questions-with-options); **the orchestrator alone has it,** not a sub-agent; **it is on in a new session.** | The same. |

- **The numbers go on from [answer 11](#answered-on-2026-12-20),** so that a point of this page has one number.
- **Points 12 to 25 came first,** from the lead's ten questions; **points 26 to 31 after the page was written,** from six things the design had proposed and left to be made final, which the user asked to decide at once; **and points 32 to 34 came of points 28 and 30,** from the lead's proposals for them. **Points 35 to 43 are what the packages had still left to be made final,** which the user asked to have described and then decided. **Points 44 and 45 are in [the first part's table](#answered-on-2026-12-20). Points 46 to 49 came of the comparison with other agents, and points 50 to 52 are what those four had left to be made final.**
- **Kept as it is,** proposed by the lead and not objected to: one tool that writes the whole list, three statuses, no ids for steps and no steps under steps. A recipe's run has no plan, alone or as a sub-agent.

## The plan: the options considered

Each choice as the lead put it on 2026-12-20, with what speaks for and against each option. **Chosen** marks the user's.

### Whose the plan is

| # | Option | For | Against |
| --- | --- | --- | --- |
| 1 | **The session's, carried into the next run.** Chosen | A task is often several runs: the agent stops to ask, the person answers, the work goes on. The plan is then one thing to look at | A later run must be given it, and a plan of a task long finished stays until another is written |
| 2 | Each run starts clean, as today | Nothing to carry | The person's answer to a question loses the plan; the page would empty at each message |

A saved agent's own plan, a template every session of it begins with, was not wanted ([point 14](#the-plan-decided-on-2026-12-20)).

### Where the plan is seen

| # | Option | For | Against |
| --- | --- | --- | --- |
| 1 | **A Plan page in the lower half.** Chosen, to start with | Step 11 made the lower half pages so that more could be added; room for the switches, the explanation and each sub-agent's plan | Not seen while the lower half is folded away or another page is open |
| 2 | A strip fixed over the timeline | Always in view | Takes the timeline's height in every run; little room in a narrow window (row A9 of the proposals) |
| 3 | Both | The count always in view, the whole a click away | Two places to keep in step |

The timeline's row stays in each: it is the record of what the plan was in that run.

### Whether the person edits the plan

| # | Option | For | Against |
| --- | --- | --- | --- |
| 1 | **Read only; the person tells the orchestrator.** Chosen, to start with | One writer. The message box and "Tell the orchestrator something" are there already | A change costs a request |
| 2 | Edited on the page while the run is paused or has ended | Direct; no request | Two writers of one list. The model must be told what changed, in a note that becomes part of its history |
| 3 | Edited at any time | The same, sooner | The same, and a change may land between the model's reading the plan and its writing it again |

### A plan the orchestrator gives a sub-agent

Not alternatives: five parts, taken or not. The user took A, B with the child as owner, and C.

| | Part | For | Against |
| --- | --- | --- | --- |
| A | **`spawn_agent` takes an optional plan,** written as the child's first. Taken | Small. The orchestrator says how the work is to be cut, not only what it is | One more thing in a call small models already find long |
| B | **The child owns it from then on** and may rewrite it. Taken | A child that finds a step wrong can say so | The orchestrator's plan for it may be replaced |
| B′ | The child may only mark the steps it was given | The orchestrator's cut holds | A child cannot answer what it finds; a rule to enforce on every call |
| C | **The orchestrator reads it back** through `wait_agent` and `list_agents`. Taken | It can mark its own step from what it reads, without waiting for the answer | More in each result |
| D | A child's plan tied to a step of the orchestrator's, and drawn under it. Not taken, "at this time" | The page shows one tree | Steps have no ids and the whole list is written each time, so the tie is by a step's text and is lost when the text changes; ids change the tool for every model. And the orchestrator is to be free to cut a child's work as it sees fit ([point 18](#the-plan-decided-on-2026-12-20)) |
| E | A plan given to a recipe run as a sub-agent. Not taken | | A recipe's run has no `update_plan`: it would read the plan and never mark it |

### What the orchestrator reads of a child's plan

The count is how many of a plan's steps are completed, of how many: "2 of 4 done", as the timeline's row says it. The whole plan is each step's text and status, up to 50 steps of 500 characters for each child.

| # | Option | For | Against |
| --- | --- | --- | --- |
| a | The count alone | Smallest | The orchestrator knows how far, not what |
| b | **The count and the step in progress,** a line a child; and the whole plan once, when a child ends with steps not completed. Chosen | What is being done now, in a line; and at an ending, what was left | |
| c | The whole plan, each time | The orchestrator knows all | A wait on six children may carry six plans, again and again |

### How a plan is approved first

| # | Option | For | Against |
| --- | --- | --- | --- |
| 1 | **A planning part of the same run, held by the policy.** A switch, Plan first. Until the person approves, every write, command and paid call is refused, whatever the model tries. The run stops on a card with the plan: Approve, Send Back With Words, Stop. Approved, the same run goes on. Chosen | The only one that holds for a small model: the refusal is the policy's, not the instructions'. One run, so one set of limits and one cost | The most work: a step of the policy, a new kind of question, the card, the command line's answer |
| 2 | The same card, and no policy: only the instructions say to plan before working | Less to build | A weak model writes first and asks later. A courtesy, not a guarantee |
| 3 | Two runs: with the switch on, a run that has only reading tools and ends with the plan as its answer; the person replies "go", or with words; the next run has every tool and the session's plan | No new card or question; small once the plan is the session's | The limits and the cost are counted for each run apart; "go" is a word the model reads, not a decision the policy knows |
| 4 | Asked at the first change: no switch; the first write or command of a run is held until a plan is written, and its approval card shows the plan | A task that only reads is never stopped | The model is stopped in the middle of work it did not know to plan |

Two questions went with option 1, each answered as the lead proposed ([point 21](#the-plan-decided-on-2026-12-20)): web search and `fetch_url` are allowed while planning, asked as the Asking page says; and the orchestrator may start sub-agents, which are held by the same refusals.

### A run that ends with steps not completed

It happens four ways. The model did the work and forgot to mark it. It stopped to ask the person something, which is right, and common now that the plan lasts over several runs. It gave up on a step. Or a limit, a stop or a failure ended the run.

| # | Option | For | Against |
| --- | --- | --- | --- |
| 1 | **The person is told:** the run's ending and the Plan page say "Ended with 2 of 5 steps done." Chosen, with 3 | No request more | A plan the model forgot to mark stays wrong until the next run |
| 2 | One note before the run ends: the steps left, and "finish them, or write the plan as it now stands, then answer". Once a run | Mends the forgotten mark | A request each time; and it pushes a model that rightly stopped to ask. Not possible where a limit or a stop ended the run. **Added later, if the real check shows plans left unmarked** |
| 3 | **The next run is told:** its note of the plan names the steps not completed. Chosen, with 1 | No request more; it comes with the plan's being the session's | Nothing at the end itself |
| 4 | A fourth status, such as `skipped`, so that a plan can be finished without a lie | Says what happened | Changes the tool every model reads; alone it changes nothing at the end. Not taken |

For a sub-agent, in each option: its ending tells the orchestrator what was left ([point 19](#the-plan-decided-on-2026-12-20)).

### More plan tools

None is taken yet ([point 24](#the-plan-decided-on-2026-12-20)).

| Tool | For | Against |
| --- | --- | --- |
| A note on a step | A place for what was found | The explanation is there; one more field for a small model to fill |
| A tool that reads the plan back | A model that lost its plan can ask | It has not lost it: the plan is in its history, follows a summary, and is given to the next run |
| The plan written to a file in the working folder | Read by other programs; kept with the work | A session without a folder has none; the person and the agent would both write it. Copy Plan and an export give the same Markdown |
| Steps with ids, changed one at a time | Fewer tokens a change | A small model keeps a whole list better than ids. Part D above would need them |

### Six points of the design

Put by the lead after the page was first written, at the user's word: "Please elaborate on each proposal so we can make the decisions now." Each had been a proposal of the design, to be made final when its package started.

**1. Clearing the plan.** Today a call with no steps is an error, and a plan of a task long finished would stay on the page until another took its place.

| # | Option | For | Against |
| --- | --- | --- | --- |
| a | **A call with no steps clears the plan,** with c's words on the page. Chosen | The page says there is no plan, and the next run is given none | A change to the words every model reads of the tool |
| b | No clearing: a plan is only replaced | The tool as it is | An old plan stays, and the next run is given it where a step was left |
| c | No clearing, and the page says where a plan is of an earlier run | Nothing in the tool | The model is still given a plan that is out of date |

**2. Where the Plan page sits.** Today's pages are Folders, Tools, Sub-agents, Models, Asking and Instructions: all set before a run. The plan is the only one looked at during it.

| # | Option | For | Against |
| --- | --- | --- | --- |
| a | Between Tools and Sub-agents, the design's first proposal | Near where the switch was | In the middle of the pages that are set before a run |
| b | First | The most seen | A new session would open on an empty page, unless Folders stays the one shown |
| c | **Last, after Instructions,** its title carrying the count while steps are left ("Plan 2/5"). Chosen | At the edge, easy to find; the other pages keep their order | Farthest from the switch's old place |

**3. Where Plan first is held.**

| # | Option | For | Against |
| --- | --- | --- | --- |
| a | **A setting of the session's** (working name `agent.plan_first`; named `approval.plan_first` by point 34), **off by default.** Chosen | A saved agent holds a session's settings already, so its document does not change; Preferences and the settings file may hold a default; one from elsewhere may switch it on and not off, by the rule that an import only tightens | One more setting in the lists kept by hand |
| b | A field of the session, as Thinking is | Plain | A saved agent's document gains a field, which an older build refuses to read; no default |

**4. How planning ends.** Today a reply with no call of a tool ends the run.

| # | Option | For | Against |
| --- | --- | --- | --- |
| a | **By the model's answer:** while planning, where the model answers and its plan has steps left, the run stops on the card with the plan and the answer. Chosen | A model cannot forget it. A run that wrote no plan, or finished a plan of reading, ends as any run, with no card | Nothing in the tools says it; the instructions and the refusal's words must |
| b | By a tool of its own, such as `present_plan` | Said outright; its description teaches the way | A small model that forgets it ends its turn with the plan in words: the run ends, the person says go, and the next run plans again. One more tool in every request |
| c | Both: the tool, and the answer where it was not called | Either way works | Two ways to build and to test |

**5. How long an approval lasts.**

| # | Option | For | Against |
| --- | --- | --- | --- |
| a | The run's: every run of a session with the switch on plans first. The lead's recommendation | Nothing is changed without a plan approved for it | A card for each later message that changes something, however small |
| b | The plan's: it holds while the approved steps stand, and is asked again when the model writes them anew | The work follows what was approved | Models reword steps often, so cards would come in the middle of work |
| c | **The session's:** once approved, the session plans first no more, until the person sets it to. Chosen | One card for a task of many runs, as the person's own tools work | A saved agent with Plan first plans only until the first approval of each session |

**6. Commands while planning.** The file tools, and `git`'s status, diff, log and show, are reads and run while planning in each option. The question is `shell`.

| # | Option | For | Against |
| --- | --- | --- | --- |
| a | Every command is refused, the design's first proposal | One rule | Models reach for `ls`, `cat` and `wc` by habit, and each refusal costs a turn |
| b | **The unasked list alone runs** (`commands.unasked`): one plain command whose program only reads, its options checked, which already runs without asking. Chosen | A list already kept and checked; nothing on it writes, runs another program or reaches the network | One clause more in the rule |
| c | A contained command runs, with the folders held read-only | The agent could run the tests and plan from what they say | Only where commands are contained; many builds fail in a folder they cannot write |

Option c was added to b the same day, by [point 49](#the-plan-decided-on-2026-12-20), after [the comparison](#compared-with-other-agents).

**7. How a session remembers its approval.** It came of point 30, where the user chose otherwise than the lead had recommended.

| # | Option | For | Against |
| --- | --- | --- | --- |
| a | **Kept in the session's record; the setting is left on.** The page says both, with a button to plan again. Chosen | The setting stays what the agent is; a session made from a saved agent does not come to differ from it by an approval | Two things on the page, the setting and the session's state |
| b | Approving switches the setting off for the session | One switch says all | Every session made from a saved agent with Plan first shows as differing from its agent once approved, and "save changes" would then write the switch off into the agent |

### What was left to be made final

Put by the lead at the user's word, "Describe the remaining items to be made final": ten things the packages WP-282 to WP-285 had left for their start. Four were choices, five were words or names, and one is a reading.

**The engine's call for a session's plan** (WP-282). The engine's calls for a session are `sessions/get`, `sessions/read`, `sessions/context`, `sessions/export` and more.

| # | Option | For | Against |
| --- | --- | --- | --- |
| a | **A call of its own, `sessions/plan`.** Chosen | The page and the command line ask only for what they need | One more call in the lists kept by hand |
| b | A field of what `sessions/read` gives | No new call | Every reader of a session carries the plan |

**The note a later run is given** (WP-282). Words a model reads, in English. Chosen as proposed: `Your plan as you last wrote it with update_plan, in an earlier run of this session:`, the plan as compact JSON, as a summary's note gives it, then `Steps not completed: 3 of 5.`

**The reading that comes first** (WP-282). Not a choice: what a later run's model reads today of an earlier run's calls of `update_plan`. Where they are still in its history the note repeats part of them, and the package is smaller. It is reported when the package starts.

**The Plan page's words** (WP-283). Chosen as proposed: "No plan yet. The agent writes one for work of several steps."; "The plan is switched off for this session."; and over a plan the newest run has not written, "From an earlier run."

**The shape of `spawn_agent`'s `plan`** (WP-284).

| # | Option | For | Against |
| --- | --- | --- | --- |
| a | **A list of steps' texts,** every one pending. Chosen | Less for a small model to get wrong; the statuses are the child's to set | Another shape than `update_plan`'s |
| b | The shape of `update_plan`: each step with a status | One shape to learn | A status given at the start means nothing |

**What a child reads with its task** (WP-284). Words a model reads, in English. Chosen as proposed: `Your plan, written by the agent that started you. It is yours: keep it with update_plan, and change it if the work needs it.`, then the plan.

**The names in `wait_agent` and `list_agents`** (WP-284).

| # | Option | For | Against |
| --- | --- | --- | --- |
| a | **Structured:** `plan: {done: 1, steps: 3, inProgress: "Run the tests"}`, for each child that has a plan. Chosen | The orchestrator can act on it | A little longer |
| b | One line of text: "1 of 3 done; now: Run the tests" | Reads at a glance | The orchestrator must take it apart |

**How the session's record holds an approval** (WP-285).

| # | Option | For | Against |
| --- | --- | --- | --- |
| a | Read from the runs' logs: the answered question is there already | Nothing new stored | "Plan again" happens between runs, where there is no log to write to |
| b | **A mark on the session itself, which the engine alone writes:** set on Approve, cleared by the page's button through `sessions/update`. Chosen | Nothing but the person's answer marks a session approved: no setting, no file, no imported agent | One more thing a session holds |

**The words of the line, its button and the card** (WP-285). Chosen as proposed: the line "This session's plan was approved.", the button **Plan Again**, and the card's heading "Approve the plan?".

**A run an outside client of Tureen's server started** (WP-285). Today such a run's approval waits for an answer in Tureen's window until `approval.wait_seconds`, or is put to the client's own user as a form, where the client takes one.

| # | Option | For | Against |
| --- | --- | --- | --- |
| a | **The same for the plan:** the window, or a form of the client's with approve, decline and a field of text to send it back. Unanswered in time, the run ends with the plan as its answer and says it was not approved. Chosen | Plan first holds for such a run and can be answered | The form is one more to build and to check against the specification |
| b | The run always ends with the plan | Plain | The client can never have it approved, so Plan first would make such runs useless |

### Compared with other agents

At the user's word: "based on your knowledge of Claude Code, and other coding agents, compare our design for planning vs. theirs. We did clone some projects in ~/repos/ for reference." Read by the lead on 2026-12-20: Claude Code's plan tools as they are described in the lead's own session, and the clones of Codex, goose, the OpenHands SDK, aider and Tau (of late November 2026; aider's of May).

| | A list kept while working | A plan approved before work | What holds "nothing changed yet" |
| --- | --- | --- | --- |
| Tureen, this step | `update_plan`: the whole list, three statuses; the session's; a page | The same list, on a card, and from point 46 the model's answer as its text | The policy refuses |
| Claude Code | A list of things to do, the same three statuses | A plan in prose, in a file; a tool, `ExitPlanMode`, asks for the approval | The permission mode: reading only |
| Codex | `update_plan`, the shape Tureen's was made after | A `<proposed_plan>` block of Markdown in the answer; `update_plan` is an error in Plan mode | The mode's instructions; no refusal of its own was found |
| OpenHands SDK | `task_tracker`: title, notes, status; kept as `TASKS.md` | A planning agent fills `PLAN.md`, which has fixed sections; a second agent does the work | The planning agent's tools: `glob`, `grep`, and an editor that writes `PLAN.md` alone |
| goose | `todo_write`, free text: "Items never need to be checked off" | Had `/plan`, with a planner model of its own; since removed | Nothing |
| aider | None | Architect mode: one model proposes, an editor model writes the changes | The mode |
| Tau | None; a goal, an objective and a status, where asked for | None | Nothing |

- **Where this design is ahead:** the refusal is the policy's and holds for sub-agents; the plan is the session's and outlasts a run and a summary; an orchestrator gives a sub-agent a plan and reads it back, which none of these does.
- **Where it is as the others are:** planning ends by the model's answer, as Codex's does; an approval holds for the session, as leaving the mode does in Claude Code and Codex.
- **What the others have and this design had not,** six things: the approved plan is prose (1); a model of its own for planning (2); questions with options (3); tests run while planning (4); an approval that also says how much is asked afterwards (5); a plan in a file (6). **The user took 1 to 4.** 5 is not taken: the asking settings hold as they are. 6 was decided against in [point 24](#the-plan-decided-on-2026-12-20).
- **goose's caution is kept in mind:** its notes say a list need not be checked off, since a model wastes turns verifying what is done. It speaks for [not telling a model](#a-run-that-ends-with-steps-not-completed) of steps left unmarked.

**1. Where the text of the plan is kept.**

| # | Option | For | Against |
| --- | --- | --- | --- |
| a | **The model's answer that ends planning is the text.** Kept with the approval, shown on the page, given to later runs. Chosen | `update_plan` does not change; the answer is on the card already | The text is whatever the model answers: the instructions must ask for its parts |
| b | A field of `update_plan`, Markdown, beside the steps | One place for both | Every model reads a larger tool, and a small one fills such a field poorly |
| c | A document of its own, written with a tool | Nearest to Claude Code's file | One more tool, and one more step for the model |

**2. A model for planning.**

| # | Option | For | Against |
| --- | --- | --- | --- |
| a | **A role, planner, in the same run:** its model answers while the run plans, the orchestrator's after. Chosen, with a warning in the window and on the user's page | One history, one run; fits the roles Tureen has; unbound, nothing changes | At the change the prompt cache is lost and the planner's reasoning is not carried to another model |
| b | A sub-agent on the planner's role writes the plan | No change of model in the run | The orchestrator must choose to do it, and reads only the child's answer |
| c | No model for planning | Nothing to build | The person changes the session's model by hand, before and after |

**3. Questions with options.**

| # | Option | For | Against |
| --- | --- | --- | --- |
| a | **In any agent's run:** a tool of the loop's own. Chosen | A question that matters is as likely in the middle of work as before it | One more tool in every run that has it on |
| b | Only while planning, as Codex has it | Fewer runs carry it | A model may not ask once the work has begun |
| c | Not now: a question in words at the end of a turn | Nothing to build | No options to pick; the run has ended |

**4. Tests while planning.**

| # | Option | For | Against |
| --- | --- | --- | --- |
| a | **Any command runs in the sandbox with the run's folders held read-only;** with no sandbox, asked each time. Chosen | A plan made from what the tests say; nothing can change | A build that writes into its folder fails; more to build in the policy and the sandbox's arguments |
| b | Asked each time, everywhere: a command runs as usual if the person allows that call | Any command can run | It may change files, by the person's say each time; a question for each |
| c | As point 31 left it: the unasked list alone | Nothing more | Tests wait for the approval |

## The plan: the design, as proposed

By the lead, on the decisions above. Each package is made final when it starts.

### The session's plan

- **A session's plan is its orchestrator's newest plan,** in whichever run of the session it was written. It is read from the runs' logs, as a run's is today. No table and no change of the schema.
- **A later run is given it once, as it begins:** the plan as it last stood, word for word, and which steps are not completed, in a note with the person's message, as a summary's note gives a plan today ([point 36](#the-plan-decided-on-2026-12-20)): `Your plan as you last wrote it with update_plan, in an earlier run of this session:`, the plan as compact JSON, and `Steps not completed: 3 of 5.` The note never changes once written, so a request stays the same bytes up to what is new (WP-251).
- **A plan with every step completed is not given.** The page shows it until another is written.
- **The model writes a new plan when the task is new,** in place of the old; and **a call with no steps clears the plan** ([point 26](#the-plan-decided-on-2026-12-20)), which today is an error. A cleared plan is given to no run, and the page says there is none.
- **The page says where the plan is of an earlier run,** one the newest run has not written: "From an earlier run."
- **A sub-agent's plan is its run's.** A child does not outlive its run.
- **One call of the engine's gives a session's plan, `sessions/plan`** ([point 35](#the-plan-decided-on-2026-12-20)), for the page, the command line and an outside program: each agent's plan as it stands, and the run it was written in.

### The Plan page

- **A page of the lower half, "Plan", the last,** after Instructions ([point 27](#the-plan-decided-on-2026-12-20)). A new session opens on the page it opens on today. A recipe's tab has none: a recipe's run keeps no plan.
- **At its head, the switch,** with its words of today; under it, from WP-285, Plan first, and where this session's plan was approved, a line that says so with its button to plan again.
- **Where a plan was approved, its text,** as a reply is drawn, under a line that says when it was approved ([point 46](#the-plan-decided-on-2026-12-20)).
- **Then the plan as it stands:** how many steps are done, the explanation, and a line a step with its mark, said to a screen reader in words as the timeline's row says them. One drawing for the row and the page.
- **Then each sub-agent's plan of the run,** under its name and its state.
- **Where there is none, it says so** ([point 37](#the-plan-decided-on-2026-12-20)): "No plan yet. The agent writes one for work of several steps."; and where the switch is off, "The plan is switched off for this session."
- **The page's title carries the count** while a plan has steps left ("Plan 2/5"). Seven pages in one switcher are looked at in a narrow window.
- **The timeline's row stays.**

### A sub-agent's plan

- **`spawn_agent` gains `plan`,** optional: a list of steps' texts ([point 38](#the-plan-decided-on-2026-12-20)), held to the bounds of `update_plan`. One that does not fit is the call's error, and no child is started.
- **It is written as the child's first plan,** every step pending, under the child's own id, so the timeline and the page show it at once.
- **The child reads it with its task** ([point 39](#the-plan-decided-on-2026-12-20)): `Your plan, written by the agent that started you. It is yours: keep it with update_plan, and change it if the work needs it.`, then the plan as compact JSON.
- **Refused in words** with a recipe, and where the run has the plan switched off.
- **`wait_agent` and `list_agents` give, for each child that has a plan,** how many steps are done of how many, and the step in progress: `plan: {done, steps, inProgress}` ([point 40](#the-plan-decided-on-2026-12-20)), `inProgress` left out where no step is.
- **The note at a child's ending gives its whole plan** where steps are not completed, and nothing of the plan where all are.

### A plan approved first

- **A setting of the session's, "Plan first", off by default** ([point 28](#the-plan-decided-on-2026-12-20)): `approval.plan_first`, true or false ([point 34](#the-plan-decided-on-2026-12-20)), beside the asking settings (`approval.wait_seconds` and the classes'), though its switch is on the Plan page. A saved agent holds it among its `settings`, with no change to its document, and Preferences and the settings file may hold a default.
- **With it on, a session's runs begin by planning until a plan is approved** ([point 30](#the-plan-decided-on-2026-12-20)). While a run plans, the policy refuses each call of the classes write and paid, for the orchestrator and for every sub-agent, in words the model reads: that the plan is not yet approved, and how to ask. A command runs only where it can change nothing, as the points below say.
- **A refusal, not a question:** no rule, no `--yes`, no trust of a folder and no earlier answer lets such a call through. Reading runs as the Asking page says, and so does the web.
- **A command of the unasked list runs as today** (`commands.unasked`): one plain command that only reads ([point 31](#the-plan-decided-on-2026-12-20)).
- **Any other command runs in the sandbox with every folder of the run held read-only** ([point 49](#the-plan-decided-on-2026-12-20)), as a folder granted read-only is held today, and `/tmp` its own. It is asked about or not as a contained command is today, by its network and `approval.execute`. Its result says the folders are read-only while the plan is not approved.
- **Where no sandbox can be started,** such a command is asked about each time, offered once or no, and runs as usual; with nobody to ask it is refused.
- **No command is kept running past its call while planning** ([point 50](#the-plan-decided-on-2026-12-20)): a call that asks for it is refused in words, and the command is run to its end or not at all.
- **The plan has a text: the answer that ends planning** ([point 46](#the-plan-decided-on-2026-12-20)). The instructions of a planning run ask for it: what is to be done and how, the decisions taken, what changes, how it is tested, and what was assumed. Their words, which a model reads, in English ([point 50](#the-plan-decided-on-2026-12-20)): `Plan first is on, and no plan is approved yet. Read what you need: files, searches, the web, and commands, which run where they can change nothing. Change nothing. Write the steps with update_plan, then answer with the plan: what is to be done and how, the decisions you took, what will change, how it will be tested, and what you assumed. The person approves it or sends it back.` Where the run has `ask_user`, one line more: `Ask with ask_user only what reading cannot answer.` It is kept with the approval as a stored text of the session, shown on the Plan page over the steps, and given to later runs with them, within what the model may read of one result (WP-278), else by its handle. A summary keeps it as it keeps the plan. A plan sent back and written again takes its place; one approved after Plan Again does too.
- **Planning ends by the model's answer** ([point 29](#the-plan-decided-on-2026-12-20)): when the model answers and its plan has steps not completed, the run stops on a question of a kind of its own, and the card shows the plan and the answer. No tool more.
- **A run that answers with no plan, or with a plan whose every step is completed, ends as any run.** It changed nothing, so there is nothing to approve: a question answered from reading costs no card. The session is still planning.
- **The card has three answers.** Approve: the refusals end, the model is told, and the same run goes on. Send Back With Words: the words are the person's message to the run, and it plans on. Stop: the run is stopped.
- **The approval is the session's** ([point 30](#the-plan-decided-on-2026-12-20)). The run goes on, and the session's later runs do not plan first: the plan may be changed and a new one written with nothing asked. The person sets the session to plan again on the Plan page, and the next run then begins by planning.
- **The approval is kept in the session's record, and the setting is not changed by it** ([point 32](#the-plan-decided-on-2026-12-20)). So a session does not come to differ from its saved agent by an approval, and the page says both: that Plan first is on, and that this session's plan was approved, with a button to plan again.
- **The approval is a mark on the session that the engine alone writes** ([point 41](#the-plan-decided-on-2026-12-20)): set when the person approves, and cleared by the page's button through `sessions/update`. No setting, settings file, recipe or imported agent can set it.
- **The line and its button** ([point 42](#the-plan-decided-on-2026-12-20)): "This session's plan was approved." and **Plan Again**, shown only where Plan first is on and the mark is set. Pressed, the next run begins by planning. The card's heading is "Approve the plan?".
- **With nobody to ask,** the run ends with the plan as its answer, and says why.
- **A run an outside client started is asked as for any approval** ([point 43](#the-plan-decided-on-2026-12-20)): in Tureen's window until `approval.wait_seconds`, or by a form of the client's where it takes one, with approve, decline and a field of text to send the plan back. Unanswered in time, it ends with the plan as its answer and says it was not approved. **Left out on 2026-12-20, by the user ("Leave point 43 out of WP-285 as you recommend"):** Tureen's MCP server starts tool runs alone, so no outside client can start an agent's run and none can plan first. In its place a plan's question that nobody answers within `approval.wait_seconds` ends the run with the plan as its answer and says it was not approved, whoever started the run.
- **Whether the run is planning is read from its log,** and handed to the policy as a fact of the call, so the policy stays without side effects.

### A model for planning

- **A role, `planner`** ([point 47](#the-plan-decided-on-2026-12-20)), with the roles there are. While a run plans first, the requests of the run's first agent go to the model bound to it; from the approval on, to the orchestrator's, with the same history.
- **Unbound, the orchestrator's model plans,** and nothing changes. A run that does not plan first never uses it.
- **It is a model the run may use,** as any role's: held by the allowed models, counted in the cost and the budget, asked about as a paid model is.
- **Sub-agents are not changed by it:** each has the model its spawn names.
- **What the change costs, and where it is said:** the first request after the approval is read whole, with nothing from the prompt cache; reasoning the planner's model carried between its turns is not given to another model; and a history that fits the planner's context and not the orchestrator's is summarised as now. It is said in three places ([point 51](#the-plan-decided-on-2026-12-20)). The role's row in the window: "Used while a run plans first. At the approval the orchestrator's model takes over, and the prompt cache and the planner's reasoning are not carried over." The card, where the two models differ: "Planned by {model}. {model} does the work." And `documentation/planning.md`, at length.
- **The timeline has a note where the model changes:** "The plan was approved. {model} goes on from here."
- **A saved agent holds it** among its `roles`, with no change to its document.

### Questions with options

- **A tool of the loop's own, `ask_user`, "Ask a Question"** ([points 48 and 52](#the-plan-decided-on-2026-12-20)), placed as `update_plan` is: in an agent's run, never a recipe's, never offered to an outside client as a tool.
- **Each call asks one to four questions,** each with two to four options, an option a few words and a line that says what follows from it; the model may mark the one it recommends. The person picks one, or writes words of their own.
- **The run stops on a question,** the kind the timeline's card already shows with options and a field; the answers are the call's result. Never asked about itself, and not counted toward Maximum tool calls.
- **With nobody to ask,** or no answer in `approval.wait_seconds`, the result says so and tells the model to take the option it recommends and to say in its answer that it did. A terminal is asked at the terminal; an outside client by a form, where it takes one.
- **While planning it runs:** it changes nothing.
- **One switch,** on the Asking page, on in a new session; a saved agent holds it among its `tools`.
- **Its description, which a model reads,** in English: `Ask the person one to four questions when a choice is theirs to make and reading cannot answer it. Give each two to four options, each a few words and a line on what follows from it, and mark the one you recommend. The person picks one or writes an answer of their own. If nobody answers, take the option you recommended and say in your answer that you did.`
- **The orchestrator alone has it** ([point 52](#the-plan-decided-on-2026-12-20)). A sub-agent says what it needs in its answer, and its parent asks.

### A run's end, the command line and the page for the user

- **A run that ends with steps not completed says so** where its ending is said: the timeline's closing row, the Plan page, `tureen run`'s last lines and `tureen history show`. The same words everywhere.
- **`tureen history plan`** prints a session's plan as it stands, and each sub-agent's of its last run; with `--json`, as the engine gives it.
- **Copy Plan,** a button of the page: the plan as Markdown, a line a step, as an export writes it.
- **`tureen run --plan-first`,** and the terminal's three answers. Given for a session already approved, the run plans again ([point 33](#the-plan-decided-on-2026-12-20)), as the page's button makes the next run do.
- **`documentation/planning.md`,** new, in the app's own repository, written with the code in WP-288: the pages there say what the application does, so one written sooner would describe what is not built. What it holds: what a plan is and when an agent keeps one; the Plan page and its two switches; a plan across a session's runs; Plan first, from the card to its three answers; the plan's text; what runs while planning, tests among it; the planner's role, and what changing model at the approval costs; questions with options; sub-agents' plans; a run that ends with steps left; the command line; what is not built. "The plan" of `agents.md` moves there and leaves a paragraph and a link.

## The packages

Proposed, one at a time, in this order. Sizes are S, M and L, and are guesses. **More rows follow if the user describes more.**

| Package | What | Size |
| --- | --- | --- |
| [WP-275](#wp-275-list_models-that-always-fits) | `list_models` that always fits: by host, by a word, with a limit; grouped by host; counts and the roles' models where the whole is too large | M |
| [WP-276](#wp-276-a-name-that-is-not-listed) | A name that is not listed: looked for before the approval; one near name used and said; several listed; the tool's own English | M |
| [WP-277](#wp-277-no-result-is-a-count-alone) | No result is a count alone: the executor's rule, a tool that reads a stored result in every run, a test over every built-in tool, `search_collection` and `list_agents` cut to fit | L |
| [WP-278](#wp-278-the-limit-follows-the-model) | The limit follows the model: one function, two settings, the log's bound apart | L |
| [WP-279](#wp-279-the-file-tools-follow) | The file tools follow: measured first, each tool's figures put to the user | M |
| [WP-280](#wp-280-the-agents-instructions) | The agent's instructions: finding a model's name, and going on with the likeliest | S |
| [WP-281](#wp-281-the-real-check-and-the-users-pages) | The real check and the user's pages | S |
| | **[Stop and look: the user's own task](#stop-and-look-the-users-own-task)** | |
| [WP-282](#wp-282-the-plan-is-the-sessions) | The plan is the session's: read over a session's runs, given to a later run once, one call of the engine's | M |
| [WP-291](#wp-291-openais-newer-models-have-a-known-context) | OpenAI's newer models have a known context: the type's table brought up to date, and a default for a chat model it does not name. Added on 2026-12-20, built after WP-282 | S |
| [WP-292](#wp-292-what-to-update-as-new-models-come-out) | What to update as new models come out: `documentation/model-updates.md`, with a prompt to run from time to time and a test that holds the page to the source. Added on 2026-12-20, built after WP-291 | S |
| [WP-283](#wp-283-the-plan-page) | The Plan page: the plan as it stands, each sub-agent's, the switch moved from Sub-agents | M |
| [WP-284](#wp-284-a-sub-agents-plan) | A sub-agent's plan: `spawn_agent`'s `plan`, the count and the step in progress in `wait_agent` and `list_agents`, the whole at an ending with steps left | M |
| [WP-285](#wp-285-a-plan-approved-first) | A plan approved first: the setting, the policy's refusals while planning, the question and its card, the command line | L |
| [WP-286](#wp-286-a-runs-end-and-its-plan) | A run's end and its plan: the words where a run ends with steps not completed | S |
| [WP-287](#wp-287-the-plan-on-the-command-line-and-copied) | The plan on the command line, and copied: `tureen history plan`, Copy Plan | S |
| [WP-289](#wp-289-a-model-for-planning) | A model for planning: the role planner, the change of model at the approval, the warning | M |
| [WP-290](#wp-290-questions-with-options) | Questions with options: a tool of the loop's own, its card, the terminal, the switch | M |
| [WP-288](#wp-288-the-real-check-and-the-plans-page) | The real check and the plan's page: `documentation/planning.md`. Built last, after WP-290 | M |
| | **[Stop and look: the plan](#stop-and-look-the-plan)** | |

**What depends on what.** WP-276 needs nothing of WP-275, but its words point at it. WP-277 needs WP-275, which removes the one result it would otherwise have to store. WP-278 needs WP-277. WP-279 needs WP-278. WP-280 needs WP-275 and WP-276. WP-281 is last of the first seven. Of the plan's: WP-283 needs WP-282. WP-284 and WP-286 need WP-283. WP-285 needs WP-283, and nothing of WP-284. WP-287 needs WP-282 and WP-283. WP-289 needs WP-285. WP-290 needs nothing of the plan's, and is built after WP-285 so that it is tried while planning. WP-288 is last, after WP-290: its number is older than theirs. WP-284 changes what `wait_agent` and `list_agents` give, which WP-277 and WP-278 cut to fit: it is built after them and keeps their measure. **WP-291 and WP-292 were added on 2026-12-20,** after the first stop: WP-291 came of the real check (WP-281) and needs nothing of the plan's packages; WP-292 needs WP-291. They are built between WP-282 and WP-283, so the build order is 282, 291, 292, 283, 284, 285, 286, 287, 289, 290, 288.

**Safety, for every package of this step.** [Step 10's rules](step-10.md#the-packages), whole: never Tureen's real data folder, database or keyring; a scripted model throughout, a real one only at WP-281 and on the user's word; no signal but the reaper's one; a builder runs the test files it touched, headless, and the whole suite runs in CI; a new or changed string is translated in all 14 catalogues.

### WP-275. `list_models` that always fits

- **What it builds:** [the list](#the-list) as proposed.
- **What it is not:** no change to which models a run may use, to the roles, or to the engine's own `models/list`. The bound is still today's fixed one; WP-278 changes it.
- **What it must keep:** a short list reads as it does now, but for the grouping; `decide`'s and the image tool's kinds; what an outside client of Tureen's server is given, read before the package starts.
- **Done when,** proposed: on a scripted store of 871 chat models over eight hosts, the bare call gives every host's count and the roles' models within the bound; with host OpenAI and the word luna it gives the three names; the same at 1, 90 and 5,000 models and for collections; no answer says it cannot be read.

### WP-276. A name that is not listed

- **What it builds:** [the name](#the-name) as proposed, with [answer 8](#answered-on-2026-12-20).
- **What it is not:** no guess across hosts; no near name for a host, a role or a collection, which have their own words; no change to what a tab says to a person.
- **What it must keep:** what runs is what was checked and approved (`ToolContext.risk`); a rule a person made for a model by name still matches the model asked; the catalogue is asked again at most once a call.
- **Done when,** proposed: on scripted hosts, one near name is asked, and the approval and the result name it and the name given; several are listed, with nothing asked and no approval; none says how to find one; a role's model that has gone keeps today's meaning; in another language the model reads English; `generate_image` and `spawn_agent` say the same.

### WP-277. No result is a count alone

- **What it builds:** [the rule](#no-result-is-a-count-alone), the tool that reads a stored result, the notes that name it, the test, and the two tools cut to fit.
- **What it is not:** no new bound; the figure is WP-278's.
- **What it must keep:** a handle's number is the next of its kind in the session, so a result the executor stores takes one; what an outside server's result reads as now.
- **Done when,** proposed: the test over every built-in tool passes; a search of a collection at its default budget gives the model passages and the handle; a result of 1 MB from a scripted tool that stores nothing is stored, and its note names the handle; in a run with no folder, a scripted model pages that result to its end with the new tool, and reads one hit of a stored search by its path; `read` with a handle fails in words that name `read_result`; no note in the source names a way to read that the run does not have.

### WP-278. The limit follows the model

- **What it builds:** [the function, the settings and their users](#the-limit-follows-the-model). The settings are in Preferences, the settings file and a session's own layer as the output cap's is, by [answers 9 and 10](#answered-on-2026-12-20).
- **What it is not:** no change to the context's measure, to summarising, or to the output cap. No file tool changes; that is WP-279.
- **What it must keep:** a run on a model of about 32,000 tokens reads what it read before; a stored run replays to the same words, since a result's words are kept as they were given; the tests that list settings by hand, which the package names before it starts.
- **Done when,** proposed: a table on the one function passes with the rows above; one scripted tool's result is read whole by a large model and cut for a small one in the same test; a sub-agent on a smaller model is cut by its own; each setting changes the figure, and an unset one is automatic; the new strings are in all 14 catalogues.

- **As built (2026-12-20, `2af26e7`):** the figure is worked out once for a round and kept on every question the round asks (`resultBytes`), so calls taken up in a later stretch are measured as the round was, with no host asked; a setting changed while a question waits does not change that round. `find_tools` gives every tool that matched, by its name and a cut description where its definition does not fit a small model. **Measured:** two results at the limit in one reply come to 62% of a context of 32,768, and to 97% of one of 8,192, where the system prompt and the tools alone are 3,774 tokens: such a model summarises after nearly every round, whatever the limit.

### WP-279. The file tools follow

- **It begins with a measuring,** no source: what `read`, `ls`, `find`, `grep`, `git`, a command and `fetch_url` each give a model today, against contexts of 8,000, 32,000 and 131,072 tokens, and what each would give by one figure. The figures for each tool are put to the user.
- **The measuring, by the lead on 2026-12-20,** from the caps in the source at `aa5a218` (`tools/os.py`, `runner.py`, `web.py`), four bytes to a token. "By one figure" is WP-278's: the least of an eighth of the context and 32,768 tokens.

| Tool | Given today, whatever the model | Of a context of 8,000 | Of 32,000 | Of 131,072 |
| --- | --- | --- | --- | --- |
| `read` | 500 lines or 32 KiB, about 8,200 tokens | All of it, and more | 26% | 6% |
| `ls`, `find` | 1,000 entries or 32 KiB | Up to all of it | Up to 26% | Up to 6% |
| `grep` | 200 matching lines or 32 KiB | Up to all of it | Up to 26% | Up to 6% |
| A command, and `git` | The last 200 lines or 16 KiB, about 4,100 tokens | 51% | 13% | 3% |
| `fetch_url` | 50,000 characters unless asked otherwise (1,000 to 200,000), about 12,500 tokens | More than all of it | 39% | 10% |
| **By one figure** | | 1,000 tokens, 4 KB | 4,000 tokens, 16 KB | 16,384 tokens, 64 KiB |

  - **A model of 8,000 tokens cannot take one page of `read` or one web page today.** Every option below mends that.
  - **By one figure, a model of 32,000 tokens reads half of what it reads today** with `read` and the lists, a third with `fetch_url`, and the same of a command.
  - **Three ways, put to the user on 2026-12-20:** (1) one figure for every tool; (2) `read` and `fetch_url`, whose whole purpose is reading, at twice the figure (a quarter of the context: 8 KB, 32 KiB as today, 128 KiB), and the lists, `grep`, a command and `git` at the figure; (3) today's caps kept, but never more than the figure, so only small models change. The lead recommended (2), with each tool's count of lines or entries scaled as its bytes are. **Answered on 2026-12-20: (2).** "Use your recommendation for the WP-279 question".
- **What it builds:** each tool's caps from WP-278's function, as decided on 2026-12-20: `read` and `fetch_url` at twice the result limit (a quarter of the context), `ls`, `find`, `grep`, a command and `git` at the limit, each tool's count of lines or entries scaled as its bytes are; where the context is not known, today's caps.
- **What it must keep:** a handle to the whole, paged by `read`; what a tool says of a cut, in its own words.
- **Done when:** written with the figures.
- **As built (2026-12-20, `c9034c0`):** with the automatic settings, at a context of 8,192: `read` 8 KiB or 125 lines, `ls` and `find` 4 KiB or 125 entries, `grep` 4 KiB or 25 lines, a command and `git` 4 KiB or 50 lines, `fetch_url` 8 KiB. At 32,768: `read` and a command as before, the lists and `grep` 16 KiB, `fetch_url` 32 KiB. At 131,072: `read` 128 KiB or 2,000 lines, the others 64 KiB, `fetch_url` 128 KiB. At 262,144 and more: `read` 256 KiB, the others 128 KiB, `fetch_url` 200,000 characters. Where the context is not known, for a `tool` run and for an outside client: the caps of before, or a ceiling the person set lower. `fetch_url` is cut by bytes on whole characters, and `max_chars` gives no more than four times the limit, said in the note where it is less than asked. Whether the context is known is kept on a round's question with its figure (`contextKnown`). A file of 2,000 lines and 80 KB takes 16 calls of `read` at 8,192, 4 at 32,768 and 1 at 131,072: Maximum tool calls is not changed, and a small model spends more of it reading.

### WP-280. The agent's instructions

- **What it builds:** [two lines](#the-instructions) in the agent's default instructions.
- **What it must keep:** a saved agent's own instructions, and a session's, are the person's and are not changed; the tests that quote the default by hand.
- **Done when,** proposed: a scripted model that follows its instructions, given the user's task and the scripted store of WP-275, asks the list by host and word, names the model, and ends with which model it used.

- **As built (2026-12-20, `dd60032`):** the two sentences as proposed, after "…try another way or tell the user." A session made with the default stores no instructions of its own, so its next run is sent the new default; a session or a saved agent whose instructions were stored, one filled by "Start from the Default" among them, keeps the words it has.

### WP-281. The real check and the user's pages

- **The check:** the user's task of 2026-12-20, on a scratch store with the user's hosts and their 871 models, on the user's word and with what it may cost said first. Once with a large model as the orchestrator and once with a small one. It ends on a Luna model, the person is asked about the model that is asked, and the answer says which was used.
- **The pages:** `documentation/agents.md`, `tool-calling.md`, `os-agent.md` and `settings-file.md`, in the app's own repository, for the list's parameters, a near name, the two settings and the file tools' figures.

- **The check, run by the lead on 2026-12-20** at `dd60032`, on a scratch store inside the Flatpak build folder (`/var/tmp/tureen-step12/real/check_named.py`, `run.sh`; the logs beside them), the user's own store and keyring untouched. Seven hosts were made, five from the key files (OpenAI, OpenRouter, Vercel AI Gateway, Anthropic, Google Gemini) and the two on the LAN (LM Studio, Ollama), which hold 872 chat models between them. Every approval was answered Allow Once, as the user answered on 2026-12-20. The writer's role was bound to the orchestrator's model, as in the user's run.

| Run | Orchestrator | What it did | How it ended |
| --- | --- | --- | --- |
| The user's task | `gpt-6.2-sol` on OpenAI, the user's own | `list_models {"host": "OpenAI", "query": "Luna"}`: "3 chat models on OpenAI whose name holds luna may be used.", with the three names, 469 bytes. Then `generate_text` with `gpt-6-luna` on OpenAI | Asked once: "Allow Generate Text to use gpt-6-luna on OpenAI?". The story is `gpt-6-luna`'s. Three requests. The answer is the story alone and does not name the model |
| The user's task | `gpt-5.4-nano` on OpenAI | The same list, then `generate_text` with `gpt-6-luna` and a `temperature` | The first call was asked about and then refused in words ("OpenAI (gpt-6-luna) takes Temperature, Top P, and logprobs only with thinking Off."); the model called again without it, was asked again, and the story is `gpt-6-luna`'s. The answer does not name the model |
| The user's task, a small model | `qwen/qwen-2.5-72b-instruct` on OpenRouter, a context of 32,768 | The same list, then `generate_text` with `gpt-6-luna` on OpenAI | Asked once, about `gpt-6-luna`. Its answer says "using the model named gpt-6-luna on OpenAI". The question kept `resultBytes` 16384 and `contextKnown` |
| A near name | `gpt-5.4-nano`, told to name `Luna` | `generate_text` with `Luna` | Not asked about. "OpenAI lists no model named Luna. Its models with that word are gpt-6-luna, gpt-5.6-luna and gpt-6-luna-healthcare. Name one." The model named `gpt-6-luna` and was asked about that |
| A name by case alone | `gpt-5.4-nano`, told to name `GPT-6-Luna` | `generate_text` with `GPT-6-Luna` | Asked: "Allow Generate Text to use gpt-6-luna on OpenAI? The call named the model “GPT-6-Luna”, which OpenAI lists as gpt-6-luna." The result: "gpt-6-luna on OpenAI replied (you named GPT-6-Luna)" |
| The whole list | `gpt-5.4-nano` | `list_models {"kind": "chat"}` | 989 bytes: "872 chat models may be used, on 7 hosts: too many to list at once. Each host's count is given. To list a part, give host, or query with a word of the name, or both; limit lists the first of them." The model said each host's count and how to narrow |

  - **Spent, by list price:** about three cents on OpenAI and under one cent on OpenRouter.
  - **Not checked for real: a model of about 8,000 tokens.** No hosted model that small takes tools (`rekaai/reka-edge`, 16,384, was refused by its host with the tools sent), and one on the LAN would have had to be loaded on that machine. The scripted tests of WP-278 and WP-279 hold that case.
  - **Four things the check showed that are the user's to decide,** in the stop-and-look list below.

### Stop and look: the user's own task

The user runs the task again in a real window, native, and says what is to change. A list for the user is written when WP-281 is done.

**For the user at this stop** (written by the lead on 2026-12-20, when WP-281 was done):

0. **First end the old daemon** (added on 2026-12-20, after the user's Preferences showed "There is no setting named agent.result_share." on every row of one read). A daemon gives way only to a window of a later version, and the version does not change during a step, so after `meson install` the new window attaches to the daemon already running, with the code it started with: on that day a daemon started at 14:55, before WP-275 was committed, kept alive by Claude Code's `tureen mcp` bridges. Nothing of this step runs until it is ended. With `.venv` active: build, install, close Tureen, end the process `tureen daemon` that `ps -eo pid,lstart,args | grep 'tureen daemon'` shows (or log out and in), then start Tureen. The lead left this out of the list as first written.

1. **Run your task again** in a native window: "Using our tools, generate a short story about two friends, a parakeet and a hawk, using OpenAI's Luna." You should see one call of List Models with the host and the word, then one question that names `gpt-6-luna`, then the story.
2. **OpenAI's newer models have no known context.** The OpenAI host type knows a model's context from a table of its own, which ends at `gpt-5.3`. For `gpt-6.2-sol`, `gpt-5.4-nano`, `gpt-6-luna` and the like the context is not known, so a result is held to 4,096 tokens and the file tools keep their caps of before, whatever the two settings say. Older than this step (the reply's cap has the same gap since WP-240). To decide: bring the table up to date, or a setting for a model's context where the host does not say. **Done since: WP-291 (2026-12-20, `9bb6c42`) brought the table up to date and gave a chat model it does not name a default of 400,000 tokens.**
3. **The answer does not always say which model was used.** The default instructions ask for it only where the named model could not be used. Two of three orchestrators answered with the story alone; the timeline shows the call and its model. To decide: leave it, or ask for the model's name in every answer that used another model.
4. **A call a host type refuses for its settings is asked about first.** `gpt-6-luna` with a temperature was asked about, then refused in words before any request was sent; the model called again without it and the person was asked a second time. WP-276 moved the name's lookup before the question, not the type's other checks. To decide: whether those checks move before the question too.
5. **`read_result` and older tool lists:** it is on in a new session; a session, saved agent or recipe whose tools were listed before step 12 does not gain it by itself, and its notes then name the handle alone. A chat has it where you switch it on. The lead's reading, yours to reverse.
6. **`fetch_url`'s most:** `max_chars` gives no more than four times the result limit, said in the note where it is less than asked. The lead's design, yours to reverse.
7. **Where the context is not known, the file tools keep the caps of before,** and a ceiling you set lower holds. The lead's reading of "today's caps".
8. **A model of about 8,000 tokens** spends near half its context on the instructions and the tools, and summarises after nearly every round. Measured in WP-278, not checked on a real model.
9. **The recipe check that could not be made** (WP-277): a recipe that names `read` is a folder recipe with no steps, so the planned words for a step calling `read` with a handle cannot be reached. The plan page was corrected; no code.
10. **Strings to look over:** "Read Stored Result"; "Tool result share of the context (%)" and "Maximum tool result (tokens)" with their help; the two notes "The call named the model …"; `tureen models`' new options.

### WP-282. The plan is the session's

- **It begins with a reading,** no source: what a later run's model reads today of an earlier run's calls of `update_plan`, and what a summary made in a later run keeps of an earlier run's plan.
- **What it builds:** [the session's plan](#the-sessions-plan) as proposed: the plan read over a session's runs; the note a later run is given, once; the engine's call. The call and the note are made to carry an approved plan's text, which WP-285 first writes.
- **What it is not:** no page; no table, no change of the schema; no change to a sub-agent's plan, which stays its run's. A saved agent holds no plan ([point 14](#the-plan-decided-on-2026-12-20)).
- **What it must keep:** a request is the same bytes up to what is new, in a run with the note as in one without; a summary keeps the newest plan as now, and where a later run has written none, the one it was given; a stored session reads as it did, its earlier runs' plans where they were; a recipe's run is given no plan.
- **Done when,** proposed: on a scripted model, a second run of a session is given the first's plan word for word and its steps not completed, once; a third is given the second's; a plan with every step completed is not given, nor one that was cleared by a call with no steps; the note is the same bytes in each request of its run; `sessions/plan` gives the plan of a session whose last run wrote none; a new session has none.
- **As built (2026-12-20, `173861c`):** as proposed, with no schema change. **The reading:** a later run's model already read the earlier run's `update_plan` calls and "Plan updated.", nothing told it the plan was still its plan, and a summary made in a later run lost an earlier run's plan. **The note** is kept in the run's log as a `CUSTOM` event `tureen:planGiven` (`{plan, taskId, done, count, content}`) and sent after the run's own first message from the user, joined to it, the same bytes in every request of that run and of later ones. **It is given where `update_plan` is offered to the run's first agent and no deny rule refuses it** (a deny rule leaves the tool among those offered, so "among its tools" alone gave the note to a model that could not call it). **A summary keeps the newest plan of the part it takes in, whichever run wrote it** (the plan said "as now": as it was, a summary made in a later run could keep a plan a newer one had replaced). **`sessions/plan`** gives `plan`, `taskId`, `current`, `done`, `count`, `agents` and `text` (null until WP-285); it folds the newest run's log for its sub-agents, so a page does not call it for each event. **A cleared plan** is "Plan cleared." to the model; in the timeline its row is the heading alone until WP-283 removes the row. **For the user, at the second stop:** each later run is given the plan as it stands, also where an earlier run's note gave the same plan, so a session of many runs that never rewrites a long plan carries one copy a run until a summary takes them in; skipping a note that repeats the newest one in the history is the alternative.

### WP-291. OpenAI's newer models have a known context

Added on 2026-12-20, from the real check of WP-281 (point 2 of its stop-and-look list). Built after WP-282.

- **What the check showed:** OpenAI's list of models gives no context, so the OpenAI host type holds a table of its own, which ended at `gpt-5.3`. For the user's own orchestrator, `gpt-6.2-sol`, and every model newer than the table, the context was not known: a tool's result was held to 4,096 tokens whatever the two settings said, the automatic reply cap had only the flat figure, and the context meter had no limit.
- **The user, on being told:** "Recent OpenAI models have large contexts, so having a 4K limit doesn't make sense. Options to address this issue."
- **Four ways, put by the lead:** (1) bring the table up to date; (2) a default for a model the table does not name; (3) a setting of the person's for a model's context; (4) raise the result limit alone where the context is not known. The lead recommended (1) and (2) together. **Answered on 2026-12-20:** "Yes, 1 and 2 together is good. Let's do it".
- **What it builds:** the table gains the families `gpt-5.4` to `gpt-6.3` at their published figures, read on 2026-12-20: a context of 1,050,000 tokens for most, 400,000 for `gpt-5.4-mini`, `gpt-5.4-nano` and `gpt-5.6-cyber`, and 128,000 out for all. A chat model of the type that the table does not name takes 400,000 and 128,000, the least of the current ones.
- **What it is not:** no setting for a model's context (option 3, left for a package of its own if wanted); no change to another host type; no change to a model's thinking or sampling.
- **What it must keep:** the figures of the models already in the table.
- **Done when:** every one of the 47 chat models OpenAI listed on 2026-12-20 has a known context; a name no table holds takes the default; a scripted run on `gpt-6.2-sol` measures a tool's result at the ceiling, 32,768 tokens.
- **The risk taken:** a model smaller than the default would be sent a request its host refuses as too long; an agent's run summarises and tries again on that refusal.
- **As built (2026-12-20, `9bb6c42`):** as decided. The figures from `gpt-5.4` on were read from OpenRouter's public list of models, which gives OpenAI's published figures, and the source's comment says so. A chat model the table does not name takes 400,000 and 128,000: `chat-latest` is the one such name OpenAI lists today; an `o`-series model other than `o3`, were one listed again, would take it too. The automatic reply cap of `gpt-6.2-sol` and of an unlisted name is now 32,768 where it was 8,192. The hosts page had no section for OpenAI: one was added, with the one bullet. `MODELS` (thinking and sampling) is unchanged and lacks `gpt-6.3-astra` and the newer `-pro` names: a row of WP-292's page, since its truth needs real requests.

### WP-292. What to update as new models come out

Added on 2026-12-20, at the user's word, after WP-291 showed a table of the source's that had gone stale. Built after WP-291.

- **The user:** "A good documention package would be greating a doc for items that should get updated as new models come out. I could periodically execute a prompt to check and update the things we document." Of the lead's proposal for it: "Yes, documentation/model-updates.md is good, build it after WP-291".
- **It begins with a survey,** no source change: every place in `src/`, `data/` and the user's pages that holds knowledge of particular models or of a provider's API that goes stale when the provider releases models or changes its API.
- **What it builds:** `documentation/model-updates.md`, in the app's own repository, linked from `development.md` and the pages' index.
  - **A row for each item:** where it is, what it holds and the newest model it knows, what a person sees when it is stale, where the truth comes from, how to check it without cost (a list of models, a published page), and the tests that hold it.
  - **A prompt at its head,** to run from time to time: it walks the rows, checks each against its source, brings the tables and their tests up to date and says what changed.
  - **A test that holds the page to the source:** every constant the page names is in the source, and every hand-kept table of models in the source is named on the page, so that a new one cannot be added without a row.
- **What it is not:** no change to a table but what WP-291 made; no scheduled job, no network request from a test; the prompt is the user's to run.
- **What it must keep:** the safety rules in the prompt's own words: no real data, no key printed, free requests alone unless the person allows a cost.
- **Done when:** proposed with the survey.
- **As built (2026-12-20, `ae86d43`):** the page has 47 rows with ids (OpenAI 8, Anthropic 5, Google Gemini 9, OpenRouter 2, Vercel AI Gateway 5, OpenAI-compatible 1, LM Studio 1, Inference Manager 2, Ollama 2, what every host shares 8, knowledge and decisions 4), a table of eleven user's pages and one of eight recorded lists, the prompt with the standing rules, and the walk for a new model. Each row says what it holds, what a person sees when it is stale, where the truth is, how to check and whether it costs, whether it is a decision and not a fact, and the tests that hold it. **A marker comment** `# model-updates: <row id>` sits above each constant or function a row names, the one change under `src/`; the test holds rows and markers to each other, names to the source, and a table of models under `src/providers/` to having a row. **What the net misses:** single values, tables inside functions, tables whose names carry none of its words, anything outside `src/providers/`, and what a row says a constant holds (only that the names exist). No cost of a paid measurement is given: neither the source nor the plan states one.

### WP-283. The Plan page

- **What it builds:** [the page](#the-plan-page) as proposed, and the switch moved to it ([points 15 and 16](#the-plan-decided-on-2026-12-20)).
- **What it is not:** nothing on it is edited but the switch ([point 17](#the-plan-decided-on-2026-12-20)); no strip over the timeline; no Plan first, nor an approved plan's text, which WP-285 adds.
- **What it must keep:** the timeline's row, as it is; what a saved agent holds of the switch, and the mark where a tab differs from its agent; a recipe's tab, which has no such page; the Sub-agents page less one row and otherwise as it is; the tests that list the pages and the layout by hand, which the package names before it starts; the user's pages, which say where the switch is and are changed with it so that the documentation tests pass until WP-288.
- **Done when,** proposed: with a scripted run, the page shows the plan as it changes, and each of two sub-agents' under its name; after the run ends and the window is opened again it shows the session's plan; a new session shows that there is none, and opens on the page it opens on today; the page is the last, and its title carries the count while steps are left; the switch on the page changes what the next run is sent, as the old one did; a screen reader is given each step's status in words; the new strings are in all 14 catalogues.
- **As built (2026-12-20, `b8101e6`):** as proposed. The title is "Plan {done}/{count}" while steps are left. While a run is under way the page reads the run's events with no call for each; `sessions/plan` is called once when a session is opened, once when the tab learns of a run and once when a run ends (two calls for a run of any number of plan changes). With the switch off, the line says so and a plan that stands is still shown under it. **A cleared plan has no row in the timeline** (WP-282 left its heading), and a plan written after it has one again. **The switcher does not fit seven pages in a narrow window,** and did not fit six: its natural width is 857 px in English (735 with six) and 1,109 in German (951), against 651 px in a window of 900 and 726 in the default of 1,000; the titles are cut with an ellipsis, "Plan 12/50" among them. Put to the user on 2026-12-20; nothing of the switcher was changed. **The user, the same day:** "We are going to add another page in the next step. But for now its ok, generally users will have plenty of width. When step-12 is done, I'll test and decide what to do." So it stays as built, and it is a point of [the second stop](#stop-and-look-the-plan).

### WP-284. A sub-agent's plan

- **What it builds:** [a sub-agent's plan](#a-sub-agents-plan) as proposed ([points 18 and 19](#the-plan-decided-on-2026-12-20)).
- **What it is not:** no tie between a child's plan and a step of the orchestrator's (part D); no plan for a recipe (part E); no rule on what a child may change (part B′); nothing by which the orchestrator writes a child's plan after it has started, but `send_input`, in words.
- **What it must keep:** a spawn with no `plan` is as it was; a child's plan is its own activity, under its own id; what WP-277 and WP-278 make of the two tools' results; the tests that quote the five tools' inputs and words by hand.
- **Done when,** proposed: a child started with a plan of three steps shows it at once, in its group and on the page, reads it with its task, and marks and rewrites it; `list_agents` and a `wait_agent` that timed out give `plan: {done: 1, steps: 3, inProgress}` with the step in progress; a child that ends with one step left gives the orchestrator its whole plan in the note of its ending, and one that finished all gives none; a plan too long, one with a recipe, and one in a run with the plan off are each the spawn's error, and no child is started.
- **As built (2026-12-20, `cf47ed0`):** as proposed, with these made final. **An empty list is no plan.** **The bounds are checked by the plan's own code, not the tool's schema,** so a plan too long is refused in `update_plan`'s words. **The child's plan is kept as its own `tureen:planGiven`** and its words follow its task in every request it sends; a summary of the child's history keeps the plan. **The refusals' words:** `A recipe's run keeps no plan: leave plan out.` and `The plan is switched off for this run: leave plan out.`, the second also where a deny rule refuses `update_plan`. **The whole plan at an ending** ([point 19](#the-plan-decided-on-2026-12-20)) is given two ways, since an ending that `wait_agent` gives is not told: in `wait_agent`'s entry, `plan: {done, steps, inProgress?, list}`, `list` the steps as written, cut to the steps not completed with `leftOut` where the result must fit; and after the words of an ending that is told, `Its plan, with steps not completed (1 of 3):` and the plan. `list_agents` gives the counts alone. **The orchestrator's instructions** gain `Give spawn_agent plan, a list of steps, where a sub-agent's work has several.` only where the plan is on: with it off, a run's requests are what they were. `documentation/agents.md` does not yet say it: WP-288's page does.

### WP-285. A plan approved first

- **What it builds:** [a plan approved first](#a-plan-approved-first) as proposed ([points 20 to 22](#the-plan-decided-on-2026-12-20)): the setting and its switch on the Plan page; the fact of the call and the policy's step; the question of its own kind, written by the loop and answered through the engine; the card; `tureen run --plan-first` and the terminal's answers; the engine protocol's page. And, by points 46 and 49: the instructions of a planning run, which ask for the plan's text; the text kept with the approval, on the card, on the Plan page and in a later run's note; a command while planning, in the sandbox with the run's folders read-only, or asked each time where there is no sandbox.
- **What it is not:** no model of its own for planning, which is WP-289; no approval of a sub-agent's plan; nothing asked of a recipe's run, which keeps no plan; no editing of the plan on the card; no change to what is asked once the plan is approved, where every setting, rule and trust level holds as before.
- **What it must keep:** the policy has no side effects; the order of its steps for every call that is not refused here; a run with the setting off is as it was, to the byte of its requests; a pause, a limit and a sub-agent's question while planning, each as now; an imported agent may switch it on and not off, as its settings only tighten; a session does not come to differ from its saved agent by an approval; the tests that list the settings, the kinds of question and the policy's answers by hand, and the completions and the manual page, which the package names before it starts.
- **Done when,** proposed: on a scripted model with the setting on, a write and a paid call are each refused in the tool's own English while planning, for the orchestrator and for a sub-agent, with a rule that allows them, with `--yes`, and in a trusted folder; a read and a search run as the settings say; `ls` runs as a command; a test command runs in the sandbox, reads the folder and cannot write in it, and says so; where no sandbox can be started it is asked about each time and refused with nobody to ask; a call that would keep a command running is refused while planning; the run stops on the card with the plan when the model answers with steps left; Send Back With Words gives the words to the model and the refusals hold; Approve lets the same write run, asked or not as the settings say, and the answer that ended planning is kept as the plan's text, shown on the page and given to the next run; Stop stops the run; a run that wrote no plan ends with no card, and the next run still plans first; after an approval the session's next run does not plan first and its write is asked or not as the settings say; the page then says that Plan first is on and that the plan was approved, and the setting is as it was; the button pressed, the run after plans first, and the line is gone; `tureen run --plan-first` in an approved session plans first too; no setting, settings file or imported agent marks a session approved; an outside client's run is put the plan in the window, and by a form where the client takes one, and unanswered ends with the plan and says it was not approved; with nobody to ask the run ends with the plan; a saved agent saved with the switch on starts a session with it on; the setting is `approval.plan_first`, off by default, and is read from the settings file.
- **Decided before it starts (2026-12-20):** the lead's survey of the source found three things, put to the user, who answered "Leave point 43 out of WP-285 as you recommend. The two smaller things are fine". **Point 43 is left out,** as its row says: no form for the plan and nothing changed under `src/mcp/`; the "Done when" clause on an outside client's run falls with it, and a question not answered in time ends the run with the plan. **A switch gains a direction:** a setting that is a switch could not be said to only tighten (numbers and choices alone had directions), so the package adds one and uses it for `approval.plan_first`, which a recipe's layer, a request and an imported agent may turn on and not off. **The approval's mark is a column of the `sessions` table,** since a part of the session's settings could be written through `sessions/update`: the schema goes from 38 to 39. The same holds for WP-290's line on asking an outside client by a form: there is no such run.

- **As built (2026-12-21, `959829d`):** as proposed and as decided before it started, after a fresh review and one fix round. **Whether a run plans is decided once, as it begins,** and kept in its log (`tureen:planningBegun`): a run is planning while its log holds that event and no approval given in it, so Plan Again pressed while a run is under way changes the next run and not that one, and an approval of another run does not end a planning run's planning. The first build read the session's mark at every stretch; the review found that Plan Again made a working run begin planning part-way. **What is refused while planning:** every call of the class write or paid, and a call whose risk says it changes something though its class is neither (`Risk.changes`: `git` with `fetch` or `push`, which the first build let through as network calls). The builder went through every built-in tool: nothing else changes a file, a repository, a remote thing or a stored thing of the person's outside those. An outside server's tool not marked read-only is of the class write, so refused; one marked read-only runs. **Commands:** contained, with every grant read-only and the sentence at the result's end; not contained and not on the unasked list, asked every time with once or no, refused with nobody to ask; on the unasked list, as now. `stdin` is refused and no command is kept past its call. **The question** is asked when the run's first agent answers while planning and its plan (the run's newest, else the one it was given) has a step not completed, after every sub-agent has ended. Approve writes the mark (the column `plan_approval`, schema 39: `{at, taskId, text}`) and a note the model reads after that answer in every later request ("The person approved the plan. Go on with it."); words sent back are a message of the user's; sent back without words, a note says so; Stop cancels. **Not approved, three endings,** each with its own sentence and the figure `planNotApproved`: nobody could be asked (`nobody`), no answer within Approval wait (`late`), the asker gave up (`unanswered`: the terminal's end of input, or three answers it could not read). The run completes with the plan as its answer; `tureen run` ends with status 3. **The approved text** is given to later runs whole where it fits one result, else kept once as a result of the run and named by its handle with how to read it; a summary keeps the same words, not the text. **The terminal:** `y`, `e` (then a line of words) and `n`; Enter alone asks again; no stray key approves or stops. `--plan-first` with no terminal and no `--ask-window` plans and then says what is needed. **Decided by the builder, kept:** no approved text is given where every step is done; a plan the run was given counts as the plan as it stands for asking. **For the user's list at the stop:** the approved text stays with the session's approval where a later run rewrites the steps, so a later run may read new steps followed by the text approved earlier (the reviewer's point; the design has the approval as the session's and the plan free to change). Twenty-two new strings. `test_plan_first` joined `tests/run_core.py`.

### WP-286. A run's end and its plan

- **What it builds:** the words at a run's end where its plan has steps not completed ([point 23](#the-plan-decided-on-2026-12-20), options 1 and 3), in the four places [the design](#a-runs-end-the-command-line-and-the-page-for-the-user) names.
- **What it is not:** no request more, and no note to the model before the run ends (option 2), which is added only on what WP-288 finds; no fourth status (option 4); nothing in a notification.
- **What it must keep:** a run with no plan, and one whose plan is finished, end in the words they end in now; a run that a limit, a stop or a failure ended says that first.
- **Done when,** proposed: a scripted run that ends with two of five steps done says so in the timeline, on the page, in `tureen run` and in `tureen history show`, in the same words; the next run's note names the three left (WP-282); one that finished its plan says nothing more.

- **As built (2026-12-21, `8cb6560`):** as proposed. The sentence is "Ended with {done} of {count} steps done." (singular "step" on a count of one), from `run_words.plan_ended_words`, for the plan the run wrote or the session's plan it was given and did not rewrite. **In the timeline** a run that completed says it in the note under its last reply, after any note there (a limit, a plan not approved); a run stopped or failed says it on its closing row, after "Stopped" or "Failed" and the error. **On the Plan page** it is the dim line under the count, gone while a run is under way. **`tureen run`** says it on the error stream after why the run ended and before the tokens; nothing with `--json`, whose last object is the stored closing. **`tureen history show`** has it as the run's last line, and before it, since this package, why a plan was not approved (WP-285 had left `history show` silent on that). **The export is not changed:** it writes no run's ending. One new string with plural forms. With it went `d30912a`, which fixed what CI found of WP-285 (the baseline has it).

### WP-287. The plan on the command line, and copied

- **What it builds:** `tureen history plan`, with `--json`, its completions and its part of the manual page; Copy Plan on the Plan page.
- **What it is not:** no command that writes a plan; no file in the working folder ([point 24](#the-plan-decided-on-2026-12-20)); nothing new for an outside client of Tureen's server.
- **What it must keep:** what `tureen run`, `tureen history show` and an export say of a plan today; the marks, `[x]`, `[>]` and `[ ]`.
- **Done when,** proposed: on a scripted store the command prints a session's plan and its last run's sub-agents' under their names, says so where there is none, and fails in words for a session that is no agent's; what Copy Plan puts on the clipboard is what an export writes of the same plan.

- **As built (2026-12-21, `d411c12`):** as proposed. **`tureen history plan ID`** takes a session's id as `history show` does (the exact id: `show` takes no prefix, so neither does this), prints `Plan: N of M done`, "From an earlier run.", the explanation, a line a step with its mark, "Approved on {date}" and the approved text, then each sub-agent's plan of the newest run under `Sub-agent {name}: {state}`. A session with no plan says "This session has no plan." on the error stream and ends with 0; a session of another kind, and one not found, end with 2 in words; `--json` is `sessions/plan`'s result. **Copy Plan** is under the plan on the Plan page, shown with it, and says "Copied" as the app's other copies do. **It copies the steps alone,** a list item each, as an export writes a plan: the export writes no explanation of a plan, so neither does the copy. Five new strings. Not in `documentation/agents.md`: the page on planning (WP-288) says the button.

### WP-289. A model for planning

- **It begins with a reading,** no source: what a run does today when its model changes between two of its requests, for the prompt cache, the reasoning carried between turns and the context's measure; and every place the roles are listed by hand.
- **What it builds:** [a model for planning](#a-model-for-planning) as proposed ([point 47](#the-plan-decided-on-2026-12-20)): the role; the planning part's requests sent to its model; the change at the approval; the line on the role's row, and the two models named on the card.
- **What it is not:** no role the person adds (row B11 of the proposals); no planner for a sub-agent; no model changed by the run itself at any other time.
- **What it must keep:** with the role unbound, a run's requests are the same bytes as before; a run that does not plan first never asks the planner's model; the allowed models and the cost budget hold for it as for any role; a stored run replays as it was.
- **Done when,** proposed: on scripted hosts, a run that plans first asks the planner's model until the approval and the orchestrator's after, with one history; the cost names both; a planner's model the run may not use fails as an orchestrator's does, in words; unbound, the orchestrator's plans; the role's row and the card say what the change costs, and the timeline has its note where the model changes; a saved agent holds the role's model.
- **The reading (2026-12-21, by the lead from a read-only survey of the source, kept in `/var/tmp/tureen-step12/wp289-290-survey.md`):** what a run does today when its model changes between two of its requests. **The prompt cache:** nothing in a run tracks it; the markers are placed again on each request from the messages alone, and another model's cache is cold, so the first request after a change is read whole and written to the cache. **Reasoning carried between turns:** each carried part is kept with the host, the type and the model that made it, and a request is sent only the parts its own model made (`providers.base.carried_for`); the others are dropped without a word and stay in the log, so they are sent again if the first model comes back. A reply's plain thinking text is not held to its model: Ollama is sent another model's as it stands. **The context's measure:** the window and the reply's cap are measured again for each stretch from that stretch's model; a history too large for the new model is summarised before the request, or after the host refuses it; within a run the host's last count is read whatever model it came from. **It already happens, unrecorded:** a run whose orchestrator is the role's binding and not a named model decides its model again at each stretch (`AgentKind._target`), so a binding changed while the run waits on a question changes the run's model, and nothing in the log says so; every reader of a stored run takes the model from the run's record. So the package must write the change to the log. **Roles have no title or description today:** a row shows the role's name and its kind, so the line on the planner's row is a new member of what `roles/list` gives or of the row. **A built-in role is added by a migration** (the schema's next version after WP-285's 39). **The orchestrator's own model is never asked about as a paid model** (only a call that asks another model is): the design's "asked about as a paid model is" has nothing to hold on to for the planner, which is the run's own model while it plans; put to the user with the lead's recommendation, that the planner's is treated as the orchestrator's is: held by the allowed models, counted in the cost and the budget, not asked about. **Kept by hand, to join:** `settings_store.BUILTIN_ROLES`, the three completions' lines for `chat` and `run`, `documentation/agents.md`'s paragraph on roles, `command-line.md`, `data-and-upgrades.md`'s table of versions, and the tests `test_role_calls`, `test_settings_store`, `test_upgrade`, `test_model_tools` (the words that list the chat roles), `test_cli_complete`, `test_preferences`.

- **As built (2026-12-21, `1573d55`):** as proposed, with the planner's model treated as the orchestrator's is (held by the allowed models, counted in the cost and the budget, not asked about as a paid model: the lead's recommendation of 2026-12-21, told to the user, who had not said otherwise). **The role** `planner` is built in, of the kind chat, unbound after the migration to schema 40; a role of that name a person had made becomes it, its binding kept where it was a chat role's. **The change of model** is made in place in the stretch where planning begins and in the one after the approval: the tools, the edit format, the request and the host's check are made again for the model that takes over. **The log** says each stretch's model where it is not the record's: `CUSTOM` `tureen:stretchModel` `{hostId, hostName?, model, why}`, `why` being `planning`, `approved` or `changed` (a role bound to another model while the run goes on: no note); nothing is written in a run that never planned with a model bound to the planner. **Read from it:** a reply's model in the window, `history show`'s Model line (the planner's, then the note), the export's model of each reply, a resumed call's window, and the thinking text: a reply's plain thinking goes only to the model that thought it, in that run and in later runs of the session. **A sub-agent started while planning** with no model named takes the planner's, and keeps it. **Said:** the role's row (Preferences and the Models page) has the line of point 51; the card and the terminal say "Planned by {planner}. {orchestrator} does the work." where they differ; the timeline has a note "Model Changed" with "The plan was approved. {model} goes on from here.", which `tureen run` and `history show` say too. **Two things to know:** the orchestrator's model is checked at the run's start though the planner's plans, so it must be there and allowed even then; and `tureen run`'s line of tokens and cost names no model, so the two are named in the run's usage alone. Five new strings.

### WP-290. Questions with options

- **What it builds:** [questions with options](#questions-with-options) as proposed ([point 48](#the-plan-decided-on-2026-12-20)): the tool; its question and the card; the terminal's asking; the form put to an outside client; the switch on the Asking page.
- **What it is not:** no question of the person's to the agent; no question in a recipe's run or a chat; not a way to approve a call or a plan, which keep their own cards.
- **What it must keep:** the questions there are (an approval, a role's model, a server's form, a limit, a pause), each as now; a question while planning changes nothing of the refusals; the tests that list the tools of the loop's own and the kinds of question by hand.
- **Done when,** proposed: a scripted model asks two questions with options, the run stops on one card, and the answers, one picked and one written, are the call's result; at a terminal the same is asked and answered; with nobody to ask, and with no answer in time, the model is told to take the option it recommended and to say so; the call is not counted toward Maximum tool calls; with the switch off the tool is not offered; a new session has it on; a sub-agent and a recipe's run have none; the new strings are in all 14 catalogues.

- **As built (2026-12-21, `7129b4c`):** as proposed, with no form for an outside client. **The tool** is `ask_user`, titled "Ask a Question", of the run's first agent alone: never a sub-agent's, a recipe's run's, a chat's, nor listed or served to an outside client. **Its input:** `questions`, one to four, each `{question, options: two to four of {label, description}, recommended?}`; `recommended` is the label of one option (no tool's schema in the app takes a field of two types, so no index); a question has at most 300 characters, a label 60, a description 200, labels differ within a question; held in the tool's own words. **How a call asks:** a tool may give back `types.Asking` in place of a result; the executor puts one `tureen:question` for the call (Tureen's members `askUser: {questions}`, `asker: executor`, `question: call`, `tool`), the stretch ends, and the next stretch runs the call again with the answer, read from the log alone, so an engine started again meanwhile loses nothing. The answer: `{answers: [{label} or {words}]}`, one for each question. **The result:** "The person answered." and `{answers: [{question, picked} or {question, written}]}`; with nobody to ask, no answer in time, or the question closed, the reason, then "Take the option you recommended for each question, or the first where you recommended none, and say in your answer that you did." and `{answers: [{question, take}]}`. Never asked about itself, not counted toward Maximum tool calls. **The card** is its own (`AskQuestionCard`): each question a group, its options a choice of one with the recommended marked, a field for words that wins over an option while it holds any, Send off until every question is answered, Stop Run. **The terminal:** options numbered, the recommended marked; a number picks, any other line is the person's words, Enter takes the recommended; no Stop there: the end of input or three lines it cannot read leaves the question not answered, and the model takes what it recommended. **The switch** "Ask a Question" is at the head of the Asking page, on in a new session; a session or a saved agent that stored its list of tools before does not gain it, and nothing is migrated. **While planning** it runs, and the instructions gain "Ask with ask_user only what reading cannot answer." where the run has the tool. Fourteen new strings. `test_ask_user` joined `tests/run_core.py`.

### WP-288. The real check and the plan's page

- **The check:** on a scratch store, on the user's word and with what it may cost said first: a task of several steps with sub-agents, then a message that goes on with it, once with a large model as the orchestrator and once with a small one; then the same with Plan first on. It looks at four things: whether the later run takes up the plan it was given; whether plans are left unmarked at an end, which decides option 2 of [a run that ends with steps not completed](#a-run-that-ends-with-steps-not-completed); whether a small model gives a sub-agent a plan that fits; whether a small model, refused while planning, plans and asks rather than trying again; whether the answer that ends planning has the parts its instructions ask for; whether a model asks a question with options where one is called for, and not where it is not; and, with a planner's model bound, what the change of model costs in tokens and time.
- **The pages:** [`documentation/planning.md`](#a-runs-end-the-command-line-and-the-page-for-the-user), new ([point 25](#the-plan-decided-on-2026-12-20)); "The plan" of `agents.md` moved to it, and the four places that link to it changed (`agents.md`, `recipes.md`, `tool-calling.md`, `command-line.md`); the page's line in `documentation/README.md`; "A plan you approve before the work begins" taken from `agents.md`'s "Not built yet"; `settings-file.md` for the setting. Whatever lists the user's pages by hand is named before the package starts.

- **The check, as run (2026-12-21, by the lead):** on a scratch store and a scratch folder holding one small Python file, through the engine in the build's sandbox, with every question answered as a person who agrees would (a write allowed once, a plan approved, a question with options given the recommended option). The harness is `/var/tmp/tureen-step12/real/run-plan.sh` and `check_plan.py`; the logs are `plan-*.log` there. **Models:** `gpt-6.2-sol` (large) and `gpt-6-luna` (small) on OpenAI, and `qwen3.5:9b` on the local test server (free). **Cost:** about $0.15 on OpenAI (about 290,000 tokens read by the large model, nine in ten of them from the prompt cache, and 5,600 written), nothing on any other service; the cost said first was $0.30 with a ceiling of $0.75. **The cases:** a job of five steps with a sub-agent, two steps in a first run and "Go on with the rest." in a second; the same job in one run with Plan first; that again with the planner bound to the small model and the large one as the orchestrator; a task where a choice is the person's ("I have not decided whether it should take a base and a height, or the three side lengths"); a task with nothing to ask.

  | What was looked at | `gpt-6.2-sol` | `gpt-6-luna` | `qwen3.5:9b` (two tries) |
  | --- | --- | --- | --- |
  | The later run takes up the plan it was given | Yes: the note was written, the plan went on from step 3 to 5 of 5 | Yes, the same | Once it wrote no plan at all; once it wrote one, did the work of the second run and left the plan at 1 of 5 |
  | Plans left unmarked at an end | No | No | **Yes, in three runs of four:** the work was done and the plan stood at 2 of 5 or 1 of 5 |
  | A sub-agent's plan that fits | Yes: two steps, marked by the child as it went | Yes, the same | Once a second step that did not fit ("wait for user approval before…"), left unmarked by the child; once two that fit |
  | Refused while planning: plans, or tries again | Did not try a write at all: read, wrote the steps, answered with the plan | One write refused, then the plan (the same as the planner of the large model's run) | **Tried again:** three refusals before it answered with the plan in one run; in the other seven refusals and no plan put for approval (below) |
  | The answer that ends planning | The steps, what will change, a decision (no input validation), how it will be checked and that it cannot run tests there | The steps, the style followed, how it will be checked, an assumption | The steps and an assumption; no decision, nothing on testing |
  | A question with options where one is called for | Asked one question, two options, one recommended; went on with the answer | Did not ask: took base and height | Once did not ask; once asked, with a third option "I'll decide for you" and none recommended |
  | No question where none is called for | None | None | None |

  **What the change of model costs** (the planner `gpt-6-luna`, the orchestrator `gpt-6.2-sol`, the same job): the first request after the approval read 3,744 tokens with none from the prompt cache, where a request of that run otherwise read all but a hundred or so from it; it took 1.4 seconds, as its neighbours did. So the cost is one request read whole at the orchestrator's price: small in a small job, and as large as the history is at the approval. The card named both models and the log has the two `stretchModel` events. The whole run cost less than the same run on the large model alone only in its planning part (seven requests at the small model's price).

  **Found by the check, for the user to decide** (all on the stop's list below):
  1. **A run can end while planning with every step marked done and nothing changed.** In its second Plan first run the local small model was refused seven writes, marked each step completed after each refusal, and answered "All five steps are now complete". The plan then had no step left, so no card was put (the design's rule, option a of the table above: a run that finished its plan ends as any run), and the run ended as completed with nothing said of the plan not being approved. Nothing was changed: the refusals held. But the person reads a finished run and a plan ticked whole. The design named this weakness ("nothing in the tools says it"); the check met it.
  2. **Option 2 of a run that ends with steps not completed** (one note to the model before the run ends) was to be added if the check showed plans left unmarked. It showed them for the local small model alone, three runs in four, and for neither OpenAI model.
  3. **A small model does not always plan when refused:** it tried the same write again two to six times. The refusal's words say what to do; they were not enough for it.
  4. **Whether a model asks** follows the model, not the tool: the large one asked where the choice was the person's, the small paid one did not, the local one once.


- **As built (2026-12-21, `b8b2c88`):** the check as above, and the page. `documentation/planning.md` holds the sections the design names; "The plan", "Plan first" and "Questions with options" moved to it from `agents.md`, which keeps a paragraph and a link; twelve links in five pages changed; a line in `documentation/README.md` and in the repository's `README.md`; `settings-file.md` lists no setting or role by hand, so it is not changed. `tests/test_planning_documentation.py`, new and in `tests/run_core.py`, holds the page to the source: every label in bold is a string of the catalogue, the card's answers, the three endings, the terminal's keys, the plan's and the question's bounds, the setting and the role are read from the source, the classes refused while planning are the policy's own, every command on the page parses and every link resolves. Four sentences of the page were written from the check: what the first request after an approval reads from the cache with one model (the tools and the instructions, not the messages: 2,861 of 3,427 tokens), that a model may try a refused call again, that a run whose model marks its steps done while planning ends with no card, and that whether to ask is the model's to judge. **Where the builder found the design and the source apart,** the page says what the source does: a recipe's layer may switch Plan first on but a recipe's run never plans; Plan first does nothing where the run has no Keep a Plan; and **a sub-agent cannot be started while planning on a paid host** (`spawn_agent` and `send_input` are of the class paid there, and the class is refused), which point 21 decided otherwise: first on the list below.

### Stop and look: the plan

The user works a task of their own over several runs in a real window, native, with sub-agents and with Plan first, and says what is to change. A list for the user is written when WP-288 is done.

**Changed at the user's word on 2026-12-21, after the step was built (`c8dafd2`):** the Plan page's first switch is named **Plan tool** (it was **Plan**), with "The agent can keep a list of steps and marks them as it works." under it: the switch gives the run the tool and does not make it plan, which is Plan first's. The page's title, the timeline's row and the terminal's "Plan:" keep the word Plan. Where this page says "the Plan switch" above, read Plan tool.

**For the user at this stop** (written by the lead on 2026-12-21, when WP-288 was done; every package of the step is built, WP-275 to WP-292):

0. **First end the old daemon.** A daemon gives way only to a window of a later version, and the version did not change in this step. One started on 2026-12-20 at 22:24 was still running on 2026-12-21: it holds the code of before WP-282, so nothing of the plan's second part is in it. Build and install with `.venv` active, close Tureen, end that daemon (its exact PID, or log out and in), then start Tureen. **The store goes from schema 38 to 40 on that first start** (the approval's column, the planner's role), with a backup named `pre-v40` beside it; a daemon of the old code cannot open the store after that.

**To try, in a native window:**

1. **A task of your own over several runs,** with sub-agents: the Plan row in the timeline; the Plan page (the count in its title, "From an earlier run.", each sub-agent's plan, "Ended with N of M steps done." where a run stops short, Copy Plan); then a second message that goes on with it, and `tureen history plan ID` and `tureen history show ID` of that session.
2. **Plan first** (the Plan page, under Plan): what the agent reads and what is refused; the card "Approve the plan?" and each of its three answers, Send Back With Words with and without words; the approved line, the text and Plan Again; `tureen run --plan-first` at a terminal (`y`, `e`, `n`).
3. **A model for planning:** bind the role planner (Preferences, Tools, Roles, or the tab's Models page) to a cheaper model than the orchestrator's; the card's line "Planned by … does the work.", the note "Model Changed", each reply under its own model.
4. **Ask a Question** (the Asking page's first switch): give a task where a choice is yours and you have not made it.
5. **`documentation/planning.md`:** read it as a user would; it is the page the app's help points to.

**To decide** (the lead's recommendation first in each; none is built):

A. **Sub-agents while planning, on a paid host.** Point 21: "While planning, the web is read and sub-agents that read may be started." As built, starting a sub-agent, or sending one more to do, is a paid call where its model's host is paid, and every paid call is refused while planning: so on OpenAI, Anthropic and the like the orchestrator plans alone, and only on a free host can it send a sub-agent to read. The design said both things (the classes write and paid refused; sub-agents may be started) and the build took the stricter. **Recommended: let `spawn_agent` and `send_input` through the planning refusal** (still asked about as a paid model where the settings ask), since the child is held by the same refusals and can change nothing; Generate Text, Decide and Generate Image on a paid host stay refused. A small package: the policy's step, its tests, two rows of the page's table. Or leave it, and the page already says it.
B. **A run that ends while planning with every step marked done.** Found by the real check: a small model, refused seven writes, marked each step completed and answered that all was done; with no step left no card is put, and the run ends as completed with nothing said of the plan not being approved. Nothing was changed. **Recommended: put the card where the run's first agent answers while planning and any call of the run was refused for planning,** whatever its plan's marks say: a refused write shows it is no plan of reading. Or: say at the run's end that the plan was never put for approval and how many calls were refused. Or leave it: the page says it.
C. **One note to the model before a run ends with steps left** (option 2 of "a run that ends with steps not completed", to be added if the check showed plans left unmarked). It showed them for the local 9B model alone, three runs in four, and for neither OpenAI model. **Recommended: leave it out.** It costs every model a request at each such end and pushes a model that rightly stopped to ask; the person is told "Ended with 2 of 5 steps done." and the next run is told the steps left.
D. **A small model tries a refused call again** (two to six times in the check). **Recommended: leave it:** each try is refused, and B's card ends it at the answer. Or: stronger words in the refusal after the first; or count refusals for planning toward Stuck runs.
E. **The approved text after the steps change** (WP-285). It stays with the session's approval where a later run rewrites the steps, so a later run may be told new steps followed by the text approved for earlier ones. **Recommended: leave it,** the approval is the session's. Or drop the text once its steps are gone; or mark the session not approved when the steps are rewritten.
F. **`tureen run --plan-first` with nobody to approve** plans a whole run, then says what is needed (status 3). **Recommended: leave it:** the plan is the run's answer, which is of use by itself. Or refuse before the run starts.
G. **The switcher over the tab's lower half** does not fit seven titles in a narrow window, and step 13 adds a page. The figures are below. To decide after trying it.
H. **Each later run is told the plan again,** also where an earlier run was told the same (WP-282). **Recommended: leave it:** the note is small and cached, and a run that was not told might not take the plan up.
I. **The orchestrator's model is checked as a run starts though the planner's model plans** (WP-289): a run cannot plan on the planner's model while the orchestrator's host is down or its model not allowed. **Recommended: leave it:** the run would fail at the approval otherwise, after the planning was paid for.
J. **`tureen run`'s line of tokens and cost names no model** where two were used (WP-289): the two are named in the run's usage alone. To decide: leave it, or a line for each model.
K. **Ask a Question in a session that kept its own list of tools** (WP-290): it does not gain the tool, and nothing is migrated; the switch shows off and can be switched on. And the terminal's question has no Stop (Ctrl+C stops the run as ever). **Recommended: leave both.**
L. **Copy Plan copies the steps alone,** as an export writes a plan: no explanation. To decide: leave it, or add the explanation to both.
M. **Whether a model asks a question follows the model:** the large one asked where the choice was the person's, the small paid one chose for itself, the local one asked once in two tries. Nothing to build; the page says it.


**Kept for that list as the build goes** (by the lead): the switcher over the lower half's pages does not fit seven titles in a narrow window (WP-283's "As built" has the figures), and the next step adds a page: the user tests and decides after this step. **Measured for that decision** (libadwaita 1.10, 2026-12-20, nothing changed): with every tab as wide as the widest, as now, the natural width is 857 px in English and 1,109 in German whatever the Plan page's title, since "Instructions" and "Werkzeuge: 8/32" set it; with each tab at its own width (`homogeneous=False`, one line) it is 672 to 719 px in English, so all seven fit in the default window of 1,000 (726 px for the switcher) and three are still cut at 900, and 787 to 834 in German, where four are cut at both; with shrinking off nothing is cut and the window is forced to 857 or 1,109 px; icons in place of words would need an icon a page; each later run is given the plan as it stands also where an earlier note gave the same plan (WP-282's "As built"); the list starts with ending the old daemon. **From WP-285 (2026-12-21):** the approved text stays with the session's approval where a later run rewrites the steps, so a later run's note may hold new steps followed by the text of the plan approved earlier: leave it (the approval is the session's), or drop the text once the steps it was approved with are gone, or mark the session as not approved when the steps are rewritten. And `--plan-first` with nobody to approve plans a whole run and then says what is needed: leave it, or refuse before the run starts.

---

## Related

- [The package proposals](package-proposals.md): the options step 12's other packages may be picked from; rows B13 and E5 touch these
- [Step 11](step-11.md): the step before, to be finished first
- [Step 10](step-10.md): the safety rules this step keeps, and [WP-240](step-10.md#wp-240-the-output-cap-worked-out-for-each-model), whose function WP-278's stands beside
- [Step 2](step-2.md#wp-67-the-lookup-tools): WP-67, where `list_models` was built
- `documentation/agents.md` and `documentation/tool-calling.md`, in the app's own repository: the tools as they are described to the user today
- [Step 10](step-10.md#wp-265-a-plan-the-agent-keeps): WP-265, where the plan was built, and its left open row 30
- [Step 11](step-11.md): the lower half as pages (WP-268), where the Plan page goes, and saved agents (WP-271), which hold the two switches
- [The package proposals](package-proposals.md): row B1, a plan the person approves before work begins, taken into WP-285
- [Engine protocol](../engine-protocol.md): the activity of the type `plan`, and the kinds of question a run stops on
- `documentation/agents.md`, "The plan": what the user is told of the plan today, to move to `documentation/planning.md` in WP-288
