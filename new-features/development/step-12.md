# Step 12: a model the agent names, and what a model reads of a tool's result

Written on 2026-12-20. This page cuts step 12 of the [development plan](README.md) into packages, from WP-275 on. **It is being written: seven packages are proposed, and none is final.** The user named the first matter on 2026-12-20, from a run of their own: an agent asked to use "OpenAI's Luna" was told the model was "no longer available", used another, and said Luna was unavailable. Luna was there. The lead read the run in the store and the source the same day ([what the user saw](#what-the-user-saw), [what the source has today](#what-the-source-has-today)), and **the user decided seven points the same day** ([the table](#decided-on-2026-12-20)): among them, that what a model reads of a tool's result follows the model's context, with settings, and that a tool may use a near name. **The user confirmed the lead's three readings of those points the same day** ([answers 8 to 10](#answered-on-2026-12-20)); and, of four options for reading a stored result in a run with no file tools, chose a tool of its own ([answer 11](#answered-on-2026-12-20)). **Every question is answered.** **Nothing is built until step 11 is finished.** More packages follow as the user describes them or picks them from the [package proposals](package-proposals.md).

The title is a working one, to be changed when the step's packages are all named.

| Part | What it holds |
| --- | --- |
| [What step 12 is](#what-step-12-is) | The step, in five lines |
| [What the user saw](#what-the-user-saw) | The run of 2026-12-20, from the store and the log |
| [What the source has today](#what-the-source-has-today) | `list_models`, the executor's bound, the name's check, and every other tool held against the same faults |
| [Decided on 2026-12-20](#decided-on-2026-12-20) | The user's seven points, and four answers |
| [The design, as proposed](#the-design-as-proposed) | The list, the name, the bound, the file tools, the instructions |
| [Questions for the user](#questions-for-the-user) | Three readings of the lead's and one choice of four options, all answered, kept as they were put |
| [The packages](#the-packages) | WP-275 to WP-281, proposed |

---

## What step 12 is

- **Its first part is the user's own,** from a fault they met: a model an agent names is found, or the agent is told truly why not ([WP-275](#wp-275-list_models-that-always-fits) to [WP-277](#wp-277-no-result-is-a-count-alone), [WP-280](#wp-280-the-agents-instructions)).
- **Its second part came of the first:** what a model reads of one tool's result is worked out from the model's context, not one fixed figure ([WP-278](#wp-278-the-limit-follows-the-model), [WP-279](#wp-279-the-file-tools-follow)).
- **None is a row of the package proposals.** The nearest rows there are B13 (a context size the person gives, for a host that reports none), which decides how often WP-278 falls back to its fixed figure, and E5 (names grouped by provider in the picker).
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

The user's answers to the lead's three readings, the same day: "You correctly understood my intent for 1." and "Correct about 2 and 3."

| # | Question | Answered |
| --- | --- | --- |
| 8 | Several near names (question 1) | **The tool lists them, and the orchestrator picks one and calls again, without stopping for the person.** With one near name the tool uses it. The tool never picks among several. |
| 9 | Which two settings (question 2) | **The share of the context and the ceiling.** A person who wants one fixed figure sets the ceiling. |
| 10 | A chat's tools (question 3) | **The two settings hold for a chat's tools too.** |
| 11 | Reading a stored result with no file tools (question 4) | **Option 3: a tool of its own, beside `view_image`,** in every run. "Yes, I like Option 3 as well." Whether `read` then keeps reading by a handle was asked with it and not answered: the lead proposes it does not, made final when WP-277 starts. |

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
- **A tool of Tureen's own reads a stored result** ([answer 11](#answered-on-2026-12-20)), beside `view_image`, which does it for images. It is in every run, a chat's and a sub-agent's too, whether the run has a folder or not. Working name: `read_result`.
- **It pages a stored text** by its handle, from an offset, as `read` pages a file; **and reaches into a stored JSON** by a path, `passages#1.hits[3]`, as `{{handle}}` does in text. What it gives is held to the same measure as any result.
- **Every note that names a handle names this tool:** the executor's, `fetch_url`'s, an outside server's, `wait_agent`'s, and the file tools' own lists.
- **`read` no longer reads by a handle,** proposed: one way to read a stored result, and `read` is a file's alone. The folder's rules of step 11 are not touched either way.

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

**What depends on what.** WP-276 needs nothing of WP-275, but its words point at it. WP-277 needs WP-275, which removes the one result it would otherwise have to store. WP-278 needs WP-277. WP-279 needs WP-278. WP-280 needs WP-275 and WP-276. WP-281 is last.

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
- **Made final when it starts:** the tool's name; and whether `read` keeps reading by a handle (proposed: no).
- **What it is not:** no new bound; the figure is WP-278's.
- **What it must keep:** a handle's number is the next of its kind in the session, so a result the executor stores takes one; what an outside server's result reads as now.
- **Done when,** proposed: the test over every built-in tool passes; a search of a collection at its default budget gives the model passages and the handle; a result of 1 MB from a scripted tool that stores nothing is stored, and its note names the handle; in a run with no folder, a scripted model pages that result to its end with the new tool, and reads one hit of a stored search by its path; no note in the source names a way to read that the run does not have.

### WP-278. The limit follows the model

- **What it builds:** [the function, the settings and their users](#the-limit-follows-the-model). The settings are in Preferences, the settings file and a session's own layer as the output cap's is, by [answers 9 and 10](#answered-on-2026-12-20).
- **What it is not:** no change to the context's measure, to summarising, or to the output cap. No file tool changes; that is WP-279.
- **What it must keep:** a run on a model of about 32,000 tokens reads what it read before; a stored run replays to the same words, since a result's words are kept as they were given; the tests that list settings by hand, which the package names before it starts.
- **Done when,** proposed: a table on the one function passes with the rows above; one scripted tool's result is read whole by a large model and cut for a small one in the same test; a sub-agent on a smaller model is cut by its own; each setting changes the figure, and an unset one is automatic; the new strings are in all 14 catalogues.

### WP-279. The file tools follow

- **It begins with a measuring,** no source: what `read`, `ls`, `find`, `grep`, `git`, a command and `fetch_url` each give a model today, against contexts of 8,000, 32,000 and 131,072 tokens, and what each would give by one figure. The figures for each tool are put to the user.
- **What it builds:** each tool's caps from WP-278's function, as decided then.
- **What it must keep:** a handle to the whole, paged by `read`; what a tool says of a cut, in its own words.
- **Done when:** written with the figures.

### WP-280. The agent's instructions

- **What it builds:** [two lines](#the-instructions) in the agent's default instructions.
- **What it must keep:** a saved agent's own instructions, and a session's, are the person's and are not changed; the tests that quote the default by hand.
- **Done when,** proposed: a scripted model that follows its instructions, given the user's task and the scripted store of WP-275, asks the list by host and word, names the model, and ends with which model it used.

### WP-281. The real check and the user's pages

- **The check:** the user's task of 2026-12-20, on a scratch store with the user's hosts and their 871 models, on the user's word and with what it may cost said first. Once with a large model as the orchestrator and once with a small one. It ends on a Luna model, the person is asked about the model that is asked, and the answer says which was used.
- **The pages:** `documentation/agents.md`, `tool-calling.md`, `os-agent.md` and `settings-file.md`, in the app's own repository, for the list's parameters, a near name, the two settings and the file tools' figures.

### Stop and look: the user's own task

The user runs the task again in a real window, native, and says what is to change. A list for the user is written when WP-281 is done.

---

## Related

- [The package proposals](package-proposals.md): the options step 12's other packages may be picked from; rows B13 and E5 touch these
- [Step 11](step-11.md): the step before, to be finished first
- [Step 10](step-10.md): the safety rules this step keeps, and [WP-240](step-10.md#wp-240-the-output-cap-worked-out-for-each-model), whose function WP-278's stands beside
- [Step 2](step-2.md#wp-67-the-lookup-tools): WP-67, where `list_models` was built
- `documentation/agents.md` and `documentation/tool-calling.md`, in the app's own repository: the tools as they are described to the user today
