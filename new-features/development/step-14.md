# Step 14: context and limits, a plan document, web search on OpenAI hosts, and PDFs on more hosts

Written on 2026-12-24. This page cuts step 14 of the [development plan](README.md) into packages, from WP-317 on. **Nineteen packages in three sets: WP-317 to WP-322; WP-323 to WP-329, built first; and WP-330 to WP-335, built second.** The user asked for it on 2026-12-24, the day step 13 was merged, beginning from row E4 of the [package proposals](package-proposals.md): "A PDF and web search where they are not yet". The lead read the source and the hosts' pages the same day, and the user [decided seven points](#decided-on-2026-12-24). The second set was asked for the same day, from row B13: a context size the person gives, every limit looked at again, and [eight points decided](#context-and-limits-decided-on-2026-12-24), and a ninth (point 23) during the build. The third began with a question of the user's the same day, whether a plan can be a narrative and not a list of rows alone: [seven points decided](#a-plan-document-decided-on-2026-12-24). **The build began on 2026-12-24.** More packages may be added as the user describes them.

| Part | What it holds |
| --- | --- |
| [What step 14 is](#what-step-14-is) | The step, in ten lines |
| [What the source has today](#what-the-source-has-today) | Which models fetch, search and read a PDF, and what the packages rest on |
| [What the hosts' pages say](#what-the-hosts-pages-say) | OpenAI's search and PDF input; a PDF through OpenRouter and Vercel; what no page settles |
| [Decided on 2026-12-24](#decided-on-2026-12-24) | The user's points |
| [Proposed by the lead and not asked](#proposed-by-the-lead-and-not-asked) | Defaults and names the user has not decided |
| [Context and limits: what the source has](#context-and-limits-what-the-source-has) | An unknown context, a refusal as too long, each limit and where it is kept |
| [Context and limits: decided on 2026-12-24](#context-and-limits-decided-on-2026-12-24) | The user's points on the second set |
| [A plan document: what the source has](#a-plan-document-what-the-source-has) | The checklist, the answer that ends planning, and where each is kept |
| [A plan document: decided on 2026-12-24](#a-plan-document-decided-on-2026-12-24) | The user's points on the third set |
| [The packages](#the-packages) | WP-317 to WP-335 |
| [Left out of this step](#left-out-of-this-step) | What was weighed and is not built |
| [Search services, read for later](#search-services-read-for-later) | What a search tool of Tureen's own could use, kept for another step |

---

## What step 14 is

- **A model's context is known, given or assumed,** so that the checks, shares and summaries hold on every host.
- **The limits suit larger models to begin with,** can be set or taken away, and are in one place.
- **A small local model has an agent and a page of its own.**
- **An agent's plan is a document,** in Markdown, which the model writes and revises and the person reads whole, comments on and approves.
- **The checklist stays,** as an optional way to track progress.
- **An OpenAI host searches the web as its model answers,** in chats and agents' runs, as an Anthropic or Google Gemini host does since [WP-254](step-10.md#wp-254-web-search-by-the-host).
- **A PDF goes to more models as it is:** on an OpenAI host, and through OpenRouter and the Vercel AI Gateway.
- **A PDF goes to every other model as its text,** local ones too, and an agent reads a PDF in its folders.
- **Tureen gets no search tool of its own** in this step.
- **Nothing is charged that the person was not told of:** a search is asked about, and a gateway's paid reading of a PDF is never started.

## What the source has today

Read by the lead on 2026-12-24, on `step-14` at `b8829a4`. Each package checks again what it builds on.

**Can any model fetch a page or search the web?** The question the step began with.

| | In an agent's run | In a chat |
| --- | --- | --- |
| **Fetch a page** (`fetch_url`, `src/tools/web.py`) | Any model that calls tools, on any host; on by default | The same, off until switched on under Options, Tools |
| **Search the web** (`web_search`, `src/tools/host_search.py`) | Anthropic and Google Gemini hosts alone; off by default | The same, by the switch **Let the host search the web** |
| **A search tool of an outside MCP server** | Where the session has it on | Only where its server marks it read-only |
| **Read a PDF** | The text of one at an address, by `fetch_url`; one in a folder is only described | Attached, on Anthropic and Google Gemini hosts alone |

**What the search rests on.**

- **One entry, made in one place.** `chat_run.search_offered` asks the policy once a run, and gives the entry `{type: web_search, max_uses, left}` (`host_search.entry`) where the run has the tool on and the model's capabilities say `web_search`.
- **A provider translates it.** `Capabilities.web_search` and `supports(details, 'web_search')` say who can. The last chunk brings back `searches`, `sources` and the count `web_search_count`.
- **`max_uses` is one number for a whole run** (5, or Maximum tool calls where it is lower): on Anthropic a changed number is a changed tool list, measured in WP-254.
- **OpenAI's type refuses it today:** `flat_tools` (`src/providers/openai_platform.py`) raises for any tool that is not a function.
- **OpenAI carries only reasoning back.** `carried_items` makes items of the type `reasoning` alone; `_read` passes over every output item that is not reasoning, a function call or a message.
- **Sources are links under a reply** (`WebFound`, `src/widgets/timeline.py`), kept on the reply's end as `webSources`. No type puts a link in the text.

**What a PDF rests on.**

- **`Capabilities.documents` and `supports(details, 'documents')`** say who reads one; `page_tokens` is what a page counts in the context's measure (1,600 on Anthropic, 520 on Gemini).
- **`chat_run` sorts attachments** into images and `documents`, and drops the documents for a model that reads none, which the reply's end says (`historyDocumentsOmitted`).
- **The composer refuses one** for such a model (`src/widgets/chat_input.py`), as does the engine (`check_target`).
- **The page count is kept** (`artifacts.pages`, schema 35). The extracted text is not.
- **The text is taken out by pypdf** in `knowledge.extract_document`, with each page's place in the text, and used by the library and `fetch_url`. A page with no text is a warning; a PDF with none at all is refused.
- **`wire_messages`** (`src/providers/openai.py`), which every OpenAI-shaped type shares, makes parts for text and images alone.
- **`read` in an agent's run** says of a PDF: "is not text: a PDF document" (`KINDS`, `src/tools/os.py`).

## What the hosts' pages say

Read on 2026-12-24, by the lead's sub-agents. A figure is to be checked at its page before it is quoted elsewhere.

**OpenAI, web search** ([the guide](https://developers.openai.com/api/docs/guides/tools-web-search), [the prices](https://developers.openai.com/api/docs/pricing)).

- **The tool is `{"type": "web_search"}`** among a Responses request's `tools`. `web_search_preview` is the older one.
- **A limit for one request** is `max_tool_calls` beside `tools`. All built-in tools share it.
- **What comes back:** items `web_search_call` with an `action`: `search`, or `open_page` and `find_in_page` on reasoning models. The text carries `url_citation` annotations with `start_index`, `end_index`, `url` and `title`.
- **Every address consulted** comes with `include: ["web_search_call.action.sources"]`.
- **Citations must be seen:** "When your interface displays web results or information from them, you must show inline citations as prominent, clickable links."
- **What it reads of the web is held to 128,000 tokens,** whatever the model's context.
- **Price:** $10 per 1,000 calls, and the text found is billed as input at the model's rate.
- **Effort `minimal`** is to be raised to `low` when moving from `gpt-5`; `gpt-5.4` with effort `none` "may produce lower-quality results".

**OpenAI, a PDF** ([the guide](https://developers.openai.com/api/docs/guides/pdf-files)).

- **A part `{"type": "input_file", "filename", "file_data": "data:application/pdf;base64,…"}`.**
- **50 MB** for one file and for all of a request together. No limit of pages is stated.
- **A model that takes images is needed:** both the text and a picture of each page are sent to it, and billed as tokens.
- **`detail`** (`auto`, `low`, `high`) governs the pictures. `auto` is `high` from GPT-5.6 on, and `low` before.

**OpenRouter, a PDF** ([the page](https://openrouter.ai/docs/features/multimodal/pdfs)).

- **A part `{"type": "file", "file": {"filename", "file_data"}}`** on `/chat/completions`.
- **For a model that reads no files OpenRouter parses the PDF itself,** by default with `mistral-ocr`, at $2 per 1,000 pages. The engine is named in `plugins: [{"id": "file-parser", "pdf": {"engine": …}}]`: `native`, `cloudflare-ai` (free) or `mistral-ocr`.
- **Its model list says who reads files:** `file` in `architecture.input_modalities`, by the list kept in [WP-242's folder](../experiments/wp242/results.md).

**Vercel AI Gateway, a PDF** ([the page](https://vercel.com/docs/ai-gateway/sdks-and-apis/openai-chat-completions/images)).

- **The same part.** "Model support varies." No limit, parser or price is stated.
- **Its model list has the tag `file-input`:** 180 of 326 language models in the kept list.

**What no page settles,** and [WP-317](#wp-317-openais-search-and-a-pdf-on-three-hosts-measured) measures:

- whether OpenAI's search works with `store: false`, beside function tools, on the nano models, and at each effort;
- the stream's events for a search, and whether an opened page counts as a call;
- what must go back with the next turn: the `web_search_call` items, or the reasoning alone;
- what a page of a PDF costs in tokens on OpenAI;
- whether each gateway passes a PDF on as it is, in a stream, and what it says for a model that takes none.

## Decided on 2026-12-24

In the session, in answer to the lead's questions.

| # | Decided | In the user's words |
| --- | --- | --- |
| 1 | **No search tool of Tureen's own at this time.** First answered yes; changed the same day, once the services had been read and how SearXNG reaches Google was explained. | "Let's skip building our own search tool at this time." |
| 2 | **OpenAI's own search is built, for OpenAI hosts.** | "We'll continue to build support for OpenAI's search tool for when using that host." |
| 3 | **OpenAI's citations become links in the reply's text,** beside the list under it. | "Agreed." |
| 4 | **The gateways' own search tools are not built.** This follows from point 2, which names OpenAI's alone; it was not answered by itself. | — |
| 5 | **A PDF goes on an OpenAI host and through both gateways,** as row E4 has it. | From the message that began the step. |
| 6 | **A PDF's text is taken out for a model that reads none.** This reverses decision 24 of [step 10](step-10.md) ("Not offered there. No text taken out in its place."). | "Yes include WP-321" |
| 7 | **A tool does not hand over a PDF whole** in this step. The lead's recommendation, shown in the plan and not objected to. | — |

## Proposed by the lead and not asked

Each is put to the user at its package's start, or stands if nothing is said.

| | Matter | Proposed |
| --- | --- | --- |
| A | Pages the model opens in OpenAI's search (`open_page`, `find_in_page`) | Written to the log as the search's own steps, and counted against Maximum tool calls only if OpenAI charges for them |
| B | A model whose effort does not go with the search | The switch is not shown for a model that never can; for an effort that cannot, the request is refused in words before it is sent. The effort is never changed unasked |
| C | `detail` for a PDF on OpenAI | Not sent: OpenAI's `auto` |
| D | OpenRouter's parser | The engine `native` named in every request with a PDF, so a model that reads none is an error and never a charge |
| E | A PDF's text in a chat | The composer's chip says that the text alone goes; between lines that name the file and each page; counted in the context's estimate as text |
| F | A PDF with no text at all (a scan) | Refused where it is attached, in words that say why; one with some empty pages goes, and says which |
| G | A model that reads PDFs | Always the PDF itself. No choice between the two |
| H | `read` on a PDF | Its text a page range at a time, within what the calling model reads of a result; at most 100 pages of a file considered in one call, as `fetch_url` |

## Context and limits: what the source has

Read by the lead on 2026-12-24, on `step-14` at `160219b`.

**An unknown context.** `agent.context.window` gives None where a host says nothing: a plain OpenAI-compatible server and Inference Manager; and Ollama until its model is loaded.

- **Nothing is then warned of, checked before sending, or summarised early.** A run is summarised only once a host refuses a request.
- **A tool's result is held to 4,096 tokens** (`UNKNOWN_RESULT`), whatever the two settings say, unless the ceiling is lower.
- **The list of skills may take 16,000 characters** (`UNKNOWN_CHARACTERS`, `src/agent/skill_list.py`).
- **The reply's cap is 8,192** where the model's own most is not known either (`FLAT_OUTPUT`).
- **On Ollama** a chat has the option Context size (`num_ctx`). The agent tab has no field for it.

**A refusal as too long** is told by `providers.too_long`. An agent's run summarises once and tries again in the same turn. A chat's reply ends failed with the host's words, and nothing leads from there to a setting.

**Where a model's context could be kept.** The table `model_settings` (host, model, key), used for `edit_format` alone; its calls are `modelSettings/get` and `modelSettings/set`, and its row is on the model's page (`src/model_manager.py`). No schema change is needed. A settings file does not carry the table.

**The limits that are settings.**

| Setting | Today | An empty value |
| --- | --- | --- |
| `limits.max_turns` | 12 | Not taken; 1 at least |
| `limits.max_tool_calls` | 20; 50 for outside MCP clients | Not taken; **0 means no call is allowed** |
| `limits.chat_tool_rounds` | 8, 50 at most | Not taken |
| `limits.parallel_tool_calls` | 2, 4 at most | Not taken |
| `limits.agents_at_once` | 3, 8 at most | Not taken |
| `limits.cost_budget`, `limits.max_minutes` | None | No limit |
| `agent.max_output_tokens`, `agent.result_share`, `agent.max_result_tokens` | Automatic | Automatic |
| `skills.list_share` | 2%; not for one session | Not taken |
| `mcp_client.max_tools` | 40 | Not taken |

**The limits that are fixed in the code** and shape what a model is sent:

| What | Today | Where |
| --- | --- | --- |
| When a request counts as nearly full | 80% | `NEAR`, `src/agent/context.py` |
| The automatic reply cap | A quarter of the context, at most 32,768 | `AUTO_MOST`, the same |
| How much of the room a summary keeps word for word | Half | `KEPT`, `src/agent/summary.py` |
| What `read`, `fetch_url` and a skill's load give | Twice a result | `reading_bytes`, `src/tools/types.py`; the skill tools |
| A project's `AGENTS.md` | 32 KiB | `INSTRUCTIONS_BYTES`, `src/agent/instructions.py` |
| The host's searches in one request | 5 | `MOST`, `src/tools/host_search.py` |
| Commands left running in a run | 4 | `MOST_RUNNING`, `src/tools/running.py` |

**What stops a run that has no limits:** the rules for [stuck runs](../../../documentation/agents.md#stuck-runs) (the same call with the same result four times running, two calls taking turns six times, three replies that answer nothing), a cost budget or a time limit where one is set, and Stop. **A cost budget counts nothing on an OpenAI, Anthropic or Google Gemini host,** which report no price.

## Context and limits: decided on 2026-12-24

| # | Decided | In the user's words |
| --- | --- | --- |
| 8 | **Turns and tool calls may be unlimited,** as an option. | "I want to have options for unlimited turns and tool calls." |
| 9 | **An unknown context is assumed to be 128,000 tokens, and a refusal is shown** so that the person can change the setting. | "That's fine, the user should see that the server refused to give them a chance to change the settings." |
| 10 | **Small models are tuned by a saved agent.** The context size alone is kept for each model. | "use recommendation." |
| 11 | **A ready-made agent for small models ships with Tureen,** beside the page. The lead's reading of the answer, told to the user. | "Good idea" |
| 12 | **These packages are in step 14,** built before WP-317 to WP-322. | "yes in step 14." |
| 13 | **No cost budget by default,** and a warning beside Unlimited where neither a budget nor a time limit is set. | "Go with recommendations." |
| 14 | **Outside MCP clients have the unlimited option too;** their default stays 50 calls. The lead had recommended a number alone. | "Still want the unlimited option, although default can stay 50." |
| 15 | **The settings suit larger models to begin with, and the documentation says how to tune down for small ones.** | "Settings / preferences optimized for larger models, documentation to tune down for small local models" |
| 23 | **A chat's meter and its warning at 80% go by every size, labelled:** the request's own, then the person's, then the host's, then the assumed one, as an agent's run does; the meter says which it is. Asked on 2026-12-24, during WP-323, whose builder found that a chat went by the request's `num_ctx` alone. It changes a chat on a host that reports a context, which now shows how full it is and warns. | "Every size, labelled (Recommended)" |

**Proposed by the lead and shown to the user, with no word against:** the new defaults (turns 50, tool calls 100, calls at once 4, chat tool rounds 20); Unlimited for chat tool rounds too; the list of fixed limits that become settings.

## A plan document: what the source has

Read by the lead on 2026-12-24, on `step-14` at `160219b`.

**The checklist** is `update_plan` (`src/agent/plan.py`): at most 50 steps of 500 characters, each pending, in progress or completed, and an explanation of at most 1,000 characters. It is written as an activity in the run's log. With Plan first off it is the only plan there is.

**The narrative** is the model's answer that ends planning ([point 46 of step 12](step-12.md#the-plan-decided-on-2026-12-20)). The card draws it as Markdown under the checklist, scrolled within 320 pixels (`src/widgets/plan_question.py`). Approved, it is kept in `sessions.plan_approval`, `{at, taskId, text}`, and drawn on the Plan page over the steps.

**What it lacks:**

- **It hangs on the checklist.** The run asks for approval only where the checklist has a step not completed (`plan_first.asks_on`). A model that writes a whole plan and no steps, or marks every step completed, ends its run with no card, and the text is not kept as a plan. This is point B of [step 12's](step-12.md) second stop, which waited for the user's word.
- **It is a reply like any other.** One sentence of the instructions says what it holds (`plan_first.INSTRUCTIONS`), and the cap on a reply's length holds it too.
- **It is fixed once approved.** Later runs may change the steps; the text stays until the person plans again.
- **A later run is given it only while steps are left** (`plan.given`), whole where it fits one result, else by a handle.
- **A sub-agent is given a list of steps** (`spawn_agent`'s `plan`), never the text.
- **It is hard to work with:** one field, What to change, for every remark; Copy Plan copies the steps alone, and so does an export.

## A plan document: decided on 2026-12-24

| # | Decided | In the user's words |
| --- | --- | --- |
| 16 | **The narrative is a plan document of its own, and the checklist an optional way to track progress.** The smaller option, the answer kept as the plan with better instructions, was not taken. | "Let's do your recommendation where the narrative is a plan document of its own, the the checklist as an optional way to track progress" |
| 17 | **The agent may revise the document after the approval,** with no new question. It is marked as changed since the approval, and the version approved stays readable. | "yes, the agent should be able to revise the document." |
| 18 | **The person does not edit the text.** They comment, and the agent revises, as in [point 17 of step 12](step-12.md#the-plan-decided-on-2026-12-20). | "use recommendation" |
| 19 | **Without Plan first, a document is written where the person asks for a plan, or for large work the model judges needs one.** A small task gets none. | "I like your recommendations." |
| 20 | **One switch, Plan tool, for the document and the checklist.** | "Yes one switch." |
| 21 | **The order is the lead's:** after WP-329 and before search and PDFs; within the set as [the table](#the-packages) has it, so that the document works in every run before its window is built. | "Order ok use your judgement" |
| 22 | **These packages are in step 14.** | "Ok add the packages" |

**What this changes of step 12:** point 24 (no more plan tools yet) and point 46 (the approved plan's text is the model's answer). What stands: no file in the working folder, no plan in a saved agent, the approval the session's.

**Proposed by the lead and shown to the user, with no word against:** the tool's name, `write_plan`; the answer taken as the document where the model wrote none; an old approval's text kept as version 1.

## The packages

**The first built: context and limits.**

| Package | What | Size |
| --- | --- | --- |
| [WP-323](#wp-323-a-context-size-the-person-gives) | A context size the person gives (B13) | M |
| [WP-324](#wp-324-an-unknown-context-and-a-refusal-to-act-on) | An unknown context, and a refusal to act on | M |
| [WP-325](#wp-325-unlimited-turns-and-tool-calls) | Unlimited turns and tool calls | M |
| [WP-326](#wp-326-fixed-limits-that-become-settings) | Fixed limits that become settings | M |
| [WP-327](#wp-327-defaults-for-larger-models) | Defaults for larger models | S |
| [WP-328](#wp-328-one-place-for-the-limits) | One place for the limits | M |
| [WP-329](#wp-329-small-local-models) | Small local models: an agent and a page | M |

**The second: a plan document,** in the order it is built.

| Package | What | Size |
| --- | --- | --- |
| [WP-330](#wp-330-the-plan-document-and-its-tool) | The plan document and its tool | M |
| [WP-331](#wp-331-approving-the-document) | Approving the document | M |
| [WP-334](#wp-334-later-runs-sub-agents-and-summaries) | Later runs, sub-agents and summaries | M |
| [WP-332](#wp-332-the-document-read-whole) | The document read whole | M |
| [WP-333](#wp-333-comments-on-the-document) | Comments on the document | M |
| [WP-335](#wp-335-the-command-export-and-the-users-pages) | The command, export and the user's pages | S |

**Then: search and PDFs.**

| Package | What | Size |
| --- | --- | --- |
| [WP-317](#wp-317-openais-search-and-a-pdf-on-three-hosts-measured) | OpenAI's search, and a PDF on three hosts, measured | S |
| [WP-318](#wp-318-web-search-on-an-openai-host) | Web search on an OpenAI host, with links in the text | M |
| [WP-319](#wp-319-a-pdf-on-an-openai-host) | A PDF on an OpenAI host | M |
| [WP-320](#wp-320-a-pdf-through-the-gateways) | A PDF through OpenRouter and the Vercel AI Gateway | M |
| [WP-321](#wp-321-a-pdfs-text-for-every-other-model) | A PDF's text for every other model, and for `read` | M |
| [WP-322](#wp-322-the-real-check-and-the-users-pages) | The real check and the user's pages | S |
| | **[Stop and look](#stop-and-look)** | |

**Order.** WP-323 to WP-329 in their numbers; then WP-330, 331, 334, 332, 333 and 335; then the rest. A PDF's text (WP-321) needs a context that is known. **Of search and PDFs** WP-317 is first. WP-318 and WP-319 both change `openai_platform.py` and are built one after the other. WP-320 and WP-321 both change what a chat's attachment becomes, and follow in that order. WP-322 last.

**Safety, for every package.** [Step 10's rules](step-10.md#the-packages), whole: never Tureen's real data folder, database or keyring; a scripted model throughout, a real one only at WP-317, WP-322, WP-329 and WP-335; a builder runs the test files it touched, headless, and the whole suite runs in CI (narrowed on 2026-12-24 to its own new and changed tests by name: see [How the tests are run](#how-the-tests-are-run-changed-during-this-step)); a new or changed string is translated in all 14 catalogues. A real request uses the cheapest model that shows the point, and what it was charged is reported.

### WP-323. A context size the person gives

- **What it builds:** a key `context_size` in `model_settings`; a row **Context Size (tokens)** on a chat model's page, empty for what the host says, showing that figure where there is one; the same from the command line; `agent.context.window` told of it, so that every check, warning, share, cap and summary follows, in a chat and in an agent's run, a sub-agent's by its own model.
- **On Ollama** it is sent as `num_ctx`, so it is the real size. A chat's own option wins over it.
- **Elsewhere** it only tells Tureen. **It never raises a size the host reports as loaded;** a smaller one holds.
- **What it is not:** no loading of a model at a size on LM Studio (row E1 of the [proposals](package-proposals.md)). No other limit is kept by model (point 10).
- **What it must keep:** a model with no size given behaves as before; the size is the person's, never written by a run; a change reaches the next request and no result already given.
- **To settle at its start:** the command's form; whether a settings file should carry `model_settings`, which it does not today.
- **Tests.** `test_agent_context` or where `window` is tested, `test_chat_run`, `test_agent_loop`, `test_agent_subagents`, the Model Manager's, the lists of calls and commands, `test_i18n`.
- **Done when,** proposed: on a scripted server that reports nothing, a size of 32,768 gives a warning at the share, a summary before the request is refused, and results of 4,096 tokens; the same size on a scripted Ollama is in the request; a size over the reported one changes nothing.
- **Settled at its start, by the lead (2026-12-24), the user's to change:**
  - **The command** is `tureen settings model --host NAME --model NAME`, which prints the model's own settings; `--context-size N` sets the size and `--context-size none` removes it. `modelSettings/set` becomes a Write call (it was the window's alone), so a command may make it and a command the agent started may not.
  - **The settings file does not carry it,** as it does not carry the edit format: a size says how this computer's server loads a model.
  - **Bounds:** 1,024 to 100,000,000 tokens.
  - **The done test** also uses 65,536, which gives 8,192: 4,096 is today's figure for an unknown context too, and would prove nothing.
- **Found by the builder before building (2026-12-24), and settled by the lead:**
  - **A chat's warning never went by `window`:** `src/context.py` `estimate_context` goes by the request's `num_ctx` alone. With a size given it now goes by the window's limit, at the reply's end and in the draft's meter; with none given a chat is as before. **Whether a chat should warn by what a host reports is left to WP-324.**
  - **On Ollama every request to a chat model names the size,** by one shared helper: a chat's turn, an agent's stretch, the answerer, `generate_text`, comparisons, model conversations and a single generation. A model asked at two sizes would be loaded again each time.
  - **A Write call is open to Tureen's own notification and search clients too,** as every Write call is. Accepted.
- **As built (2026-12-24, `4a0ea57`):** the row is on a chat model's details in Manage Models, under Edit Format, with a line of words under it (what the host reports, and what the size does there); the user's page for it is `documentation/os-agent.md`, where the edit format is told. The engine sends no notice of a model's own settings, so a size set from a terminal reaches an open tab's meter when the tab is next shown or its model changes. **Left as they were:** decision, image and embedding requests; the estimate shown on a reopened comparison; a comparison or a model conversation whose model's details are not in the catalogue's cache sends the size not held to the model's most. Figures are written without separators, as the meter writes them.

### WP-324. An unknown context, and a refusal to act on

- **What it builds, the size assumed:** one setting, 128,000 tokens to begin with, used where neither the host nor the person says. It takes the place of the fixed figures for an unknown context.
- **Not on Ollama,** which cuts a long request without a word: there the size stays unknown until the model is loaded, as today.
- **What it builds, the refusal:** where a server refuses a request as too long, a notice in the timeline with **the server's own words, the size Tureen went by and where it came from** (the host's, the person's, assumed), and a button, **Set Context Size…**, that opens that model's row. In an agent's run the summary and the second try go on as today, and the notice stays. In a chat the turn fails with the notice, and Run Again uses the new size. A command prints the same and names the command that sets it.
- **Where the server's words name its limit,** the notice offers that number in the row, never sets it. **Proposed.**
- **What it builds, a chat's meter (point 23):** `estimate_context` goes by the window's limit whatever its source, at the reply's end and in the draft's meter, and the meter's words say whether the size is the request's, the person's, the host's or assumed. A chat is still never held back before it is sent: the server refuses, and the notice above leads on.
- **What it must keep:** a size assumed is never shown as one the host gave; a server's words are shown as plain text, cut to a length; a refusal for another reason has no such notice.
- **Tests.** Where `too_long` is tested, `test_agent_summary`, `test_chat_run`, `test_timeline`, `test_agent_view`, `test_chat_view`, `test_i18n`, and the documentation tests that hold 4,096 to the pages.
- **Done when,** proposed: a scripted server of 8,192 tokens refuses a run's request; the person sees why, sets the size from the notice, and the next run is summarised before it is refused; the same in a chat by Run Again.
- **Settled at its start, by the lead (2026-12-24), the user's to change:**
  - **Built in two halves, each a commit:** first the size assumed and the chat's meter (point 23); then the notice of a refusal, its button and the command's words.
  - **The setting** is `agent.assumed_context`, a whole number from 1,024 to 100,000,000, never empty, with the layers `agent.max_result_tokens` has.
  - **An assumed size never fails a run and never keeps a request back by itself.** It summarises early as any limit does; where a summary cannot help, the request is sent and the server decides. A model with a large context on a server that says none would otherwise be refused by Tureen on a guess.
  - **Each reply's end keeps where its limit came from** (the request's own, the person's, the host's, assumed), for the notice.
  - **The fixed figures for an unknown context stay** for the one case left: a model on Ollama not yet loaded.
  - **The meter's lines,** one by source: "Explicit context: {0}"; "Context size you gave this model: {0}"; "Context the host reports: {0}"; "Assumed context: {0}. The host does not say; give this model its Context Size in Manage Models."; and, not known, the line of today.
- **As built, the first half (2026-12-24, `9d054a5`):** the setting is under Limits in Preferences and among a session's own on the agent's tab; a recipe may carry it, with no direction. **What changes on a host that says no context, for the user to know:** the automatic reply cap is 32,000 tokens where it was 8,192, which a server with a small context may refuse (the notice then leads to the size); a tool's result is 16,000 tokens where it was 4,096, in a chat too; the list of skills has 2% of 128,000 tokens where it had 16,000 characters. A summary that fails under an assumed limit is tried again at each later request that is too large. The draft's meter in a chat does not see a session's own assumed size; the reply's end does. `settings-inventory.md` has the setting since the same day.
- **Settled for the second half, by the lead (2026-12-24), the user's to change:**
  - **A refused reply's end names the host and the model that were asked** (`refusedBy`, beside `tooLong`, on no other reply). The builder found that a run which takes its model from the role orchestrator, the agent tab's untouched default, records no model, so its notice had no button. A reply written before this is read by its run's record, its sub-agent's or its stretch's model, and has no button where none of them says.
  - **The notice is drawn once, where the failure is:** under the refused turn's step in an agent's run (the step's note has the server's words), under the failed reply in a chat, under the ending's row for a command's chat in the Activity window.
  - **The number is offered, never set:** the row opens focused with it typed in, and the row's own apply writes it. None is offered where it is the size the person gave already.
  - **A command says it** after the server's words, on standard error: the size and its source, then the command that sets it with the names filled in; never with `--json`; where its run ended completed on a full context with the last reply refused, whether or not the summary after it failed.
  - **Not built:** a model conversation and a single response never mark a reply as too long, so they have no notice.
- **As built, the second half (2026-12-24, `ddc118e`):** as settled above. The server's words are shown once: the step's note in an agent's run and the reply's own failure in a chat already say them, so the notice under them does not; the notice itself says them only where nothing beside it does. With the server off, the button opens Manage Models and two alerts say that the host's models could not be listed and that the model's details could not be read; nothing is typed. A fix came with it: opening a model's details while its server is off now shows "Failed to fetch details", which closing the page had lost. `test_too_long` is in `tests/run_core.py`.

### WP-325. Unlimited turns and tool calls

- **What it builds:** `limits.max_turns`, `limits.max_tool_calls` and `limits.chat_tool_rounds` may be empty, meaning no limit, as `limits.cost_budget` is; an **Unlimited** choice on their rows in Preferences, a session, a saved agent, the MCP Clients page (point 14) and the command line.
- **0 stays "no tool call".** It never comes to mean unlimited.
- **A warning beside Unlimited** where neither a cost budget nor a time limit is set (point 13). It says too that a budget counts nothing on a host that gives no price.
- **What it must keep:** a recipe, and an agent from elsewhere, may only lower a limit, so neither may bring Unlimited where the setting is a number; the stuck rules hold whatever the limits; a sub-agent's turns follow the setting, and one with no limit still ends with its parent; the host's search keeps its number for one request; the status shows a count with no "of".
- **Reads.** `src/tools/policy.py:333` to `:360`, `src/tools/executor.py:1475`, `src/cli/run.py`, `src/agent/saved.py`, `src/widgets/recipe_dialogs.py`, `src/preferences.py`.
- **Tests.** The policy's, `test_tool_executor`, `test_agent_loop`, `test_agent_subagents`, `test_recipe_run`, `test_mcp_server`, the settings', `test_i18n`.
- **Done when,** proposed: a scripted run with no limits passes 200 turns and 500 calls unasked, and ends by its answer; one that repeats itself is stopped; an outside client with no limit is not asked at the 51st call; an imported recipe that says unlimited is refused in words.
- **Found by the builder at its start (2026-12-24), and agreed by the lead:**
  - **No command sets a setting** (`tureen settings` lists, gets, exports and imports; a setting is changed in the window, decision SS6 of the settings plan), so "the command line" is what it shows: `tureen settings list` and `get` say Unlimited, and null with `--json`. No `settings set` is built, and so no warning on standard error.
  - **The agent's tab has no rows for these three limits** (a session's own rows are the asking rows, the reply's length, the result's share, the assumed context and Plan first). The rows come with WP-328; here the engine's session layer and a saved agent take an empty value, tested, and the warning is made to be used there.
  - **Every layer tells "set to nothing" from "not set here":** a settings row holds JSON null, a session's and a run's overrides hold the key, and a settings file holds the value null.
- **As built (2026-12-24, `a955bbe`):** the three limits are empty for no limit, shown as **Unlimited**; 0 tool calls still allows none, and a value that is no number is the default, never no limit. A recipe's or an imported agent's `null` where the setting is a number is refused as a higher number is: "limits.max_turns can only be made stricter here." A settings file carries the empty value and its import waits to be confirmed ("Unlimited, was 12"). **The warning is three sentences, one for each place,** because the one sentence was untrue in three cases the builder named: a run's rows (turns, calls) warn where neither a budget nor a time limit is set; a chat's rounds and an outside program's calls warn where no budget is set, a run time limit not being theirs. **No count is shown against its limit anywhere,** so nothing had to lose an "of". **An outside client past its limit is refused, not asked,** as before.
- **For the user to know:**
  - **Unlimited on the Tools page is for every profile, outside programs among them,** unless the MCP Clients page has a number of its own; a number set there already behaved so. The MCP Clients page then shows Unlimited and its warning. `mcp-server.md` says it.
  - **A chat's turn with rounds and calls both unlimited** is ended only by its answer, a budget or Stop: the rules for stuck runs and the run time limit are an agent's run's.
  - **The long run in the test is 80 turns and 200 calls,** not the 200 and 500 proposed: a run's time grows with the square of its turns ([measured](baseline.md), there before this package, not mended). It is small beside a model's own time until a run has thousands of turns.

### WP-326. Fixed limits that become settings

- **What it builds:** a setting for each row of [the second table](#context-and-limits-what-the-source-has): its default today's figure, its bounds, and one function that reads it.
- **What stays fixed:** what guards the computer or a protocol, and is no matter of a model's size: downloads, the time to parse a page, an archive's size, the sandbox, frames of the engine's protocol, a plan's 50 steps. The [settings inventory](../settings-inventory.md#not-settings) is brought up to date with the difference.
- **What it must keep:** each figure at its default gives the bytes it gave; no combination can send a request with no room for a reply; the search's number for one request stays one for a whole run (WP-254).
- **To settle at its start:** each setting's name, bounds and words, put to the user as a table.
- **Done when,** proposed: a table of each setting at its least, default and most passes on the functions that read them.
- **Settled at its start, by the lead (2026-12-24), put to the user as a table with no word against:**

  | What | Setting | Default | Least | Most |
  | --- | --- | --- | --- | --- |
  | When a request counts as nearly full | `agent.near_full_share` (%) | 80 | 50 | 95 |
  | The automatic reply cap, its share of the context | `agent.auto_output_share` (%) | 25 | 5 | 50 |
  | The automatic reply cap, at most | `agent.auto_output_most` (tokens) | 32,768 | 1,024 | 1,000,000 |
  | What a summary keeps word for word | `agent.summary_kept_share` (%) | 50 | 10 | 80 |
  | What `read`, `fetch_url` and a skill's load give | `agent.reading_factor` (times a tool result) | 2 | 1 | 4 |
  | A project's `AGENTS.md` | `agent.instructions_kib` (KiB) | 32 | 4 | 256 |
  | The host's searches in one request | `limits.host_searches` | 5 | 1 | 20 |
  | Commands left running in a run | `limits.running_commands` | 4 | 1 | 16 |

- **As built (2026-12-24, `cabcbca`):** the eight settings, each a whole number, never empty, for every session, a profile or one session; the two `limits.*` are ones a recipe may only lower. A row each in Preferences under Limits; the six `agent.*` are among a session's own on the agent's tab, and the two `limits.*` wait for WP-328. Titles: "Nearly full at this share of the context (%)", "Automatic reply share of the context (%)", "Automatic reply at most (tokens)", "Recent work a summary keeps (%)", "Reading tools’ result (times a tool result)", "Project instructions at most (KiB)", "Host web searches in one request", "Commands left running in a run".
  - **A chat's warning says the share it warned at,** which its estimate keeps only where it is not 80.
  - **The endings of commands a run remembers follow the commands it may keep,** never under 4 (it was a second fixed figure the builder found).
  - **The host's searches are one number for a whole run:** read from the run's record as it starts, so a setting changed while a run waits does not reach it.
  - **Left as they are:** a comparison's estimate goes by 80, having no run's settings; a chat's draft meter does not see a session's own value, as with the assumed context; `fetch_url` with `max_chars` keeps a doubling of its own on top of the reading factor; an automatic reply's ceiling under 8,192 also lowers the flat cap used where nothing is known of a model.
  - **A fault of WP-324 was mended with it:** a chat's meter could show an estimate made as the request began in place of the reply's own figures, which made one test fail about one run in eight on the development machine ([baseline](baseline.md)).

### WP-327. Defaults for larger models

- **What it builds:** turns 50, tool calls 100 (an outside client's stay 50), calls at once 4, chat tool rounds 20. The shares of the context stay: they grow with the model.
- **What it must keep:** a value the person set is not changed; a recipe or a saved agent that names a limit keeps it. An unset value takes the new default, which the page on [upgrades](../../../documentation/data-and-upgrades.md) and the release text say, since a run may now spend more before it asks.
- **Tests.** Every test and page that holds 12, 20, 2 or 8 by hand.
- **As built (2026-12-25, `5b39df7`):** four numbers in `settings_policy.py` and nothing else of the source: turns 50 (was 12), tool calls 100 (was 20; outside programs stay at 50), tool calls at once 4 (was 2), a chat's rounds 20 (was 8). No migration: a value a person set, and one a saved agent or a recipe names, stays, tested with a store closed and opened again. No string held an old figure. The user's pages follow (`agents.md`, `command-line.md`, `tool-calling.md`, `settings-file.md`, `recipes.md`), and `data-and-upgrades.md` says it under "Database upgrades" with the four figures old and new.
  - **Tests that relied on a default:** most now expect the new figure; three that are about the mechanism set the old one (two of the executor's at 2 calls at once, one of a sub-agent's turns at 12).
  - **Not done, the release text:** the newest entry in the metainfo is 0.21.0, dated and tagged, and step 9 left the entry for 1.0.0 as a draft that waits for the user's date ([WP-238](step-9.md#wp-238-the-release-entry)). The sentence for that day: "Limits you never set are higher: 50 turns, 100 tool calls, 4 tool calls at once and 20 rounds of tool calls in a chat, so a run may go on longer and spend more before it asks; a value you set stays."
  - **At risk and left to CI:** tests that hand over three or more calls in one reply with nothing set, where three or four now start together and two did (`test_agent_subagents`, `test_subagent_views`, `test_chat_run`, `test_os_write`, `test_edit_blocks`, `test_flatpak_folders`, `test_model_tools`, `test_skill_rules`, `test_skill_scripts`, `test_running_commands`). The builder read the main ones for an order that held only at 2 and found none.

### WP-328. One place for the limits

- **What it builds:** Limits in Preferences in five groups, Run, Replies, Tool Results, Skills, Summaries, each row with its default said and a way back to it; the same limits on the agent tab for one session, `skills.list_share` among them, so that a saved agent carries them all.
- **What it is not:** no profile or preset that switches many at once: that is a saved agent's work (point 10).
- **What it must keep:** the page at its narrowest width; a session's value shown as its own and not the global one; what an outside client may do stays on its own page.
- **To settle at its start:** where they go on the tab, whose Asking page holds three of them today. The lead puts a drawing to the user.
- **Settled (2026-12-24), by a drawing put to the user with no word against:**
  - **Five groups, with the same titles in Preferences and on the tab:** Run Limits (turns, tool calls, tool calls at once, agents at once, a chat's rounds, cost budget, run time limit, the host's searches, commands left running); Reply Limits (reply length, the automatic reply's share and ceiling, the assumed context, nearly full); Tool Result Limits (the result's share and most, the reading tools' factor); Skill and Instruction Limits (the skill list's share, a project's `AGENTS.md`); Summary Limits (what a summary keeps). The plan's fourth group, Skills, gained "and Instruction" since the `AGENTS.md` limit has no better home.
  - **On the tab, a new page Limits between Asking and Instructions.** Asking keeps the five rows of when to ask; the limits on it today move to Limits. A chat's rounds are not on the tab: an agent's run never reads them.
- **As built (2026-12-25, `a13232b`):** the one group Limits is five in Preferences, with one table of the groups and their rows in the source (`settings_registry.LIMIT_ROWS`) that both places draw from. On the agent tab a ninth page, **Limits**, between Asking and Instructions, holds the same groups for the session, all rows but a chat's rounds; Asking holds the question's switch and the five rows of when to ask. The nine Run rows but one and the skill list's share are new on the tab; `skills.list_share` became a session's setting for it (so a recipe and a saved agent may now hold it too). A limit emptied on the tab warns under its row by the values the session's runs would have.
  - **Each limit's row says its default** after its help ("Default: 50.", "Default: Automatic."), in the profile the row is for (an outside program's tool calls: 50), once: not where the help already gives the figure. On a row that is typed into, the help is the row's tooltip, so the default shows there.
  - **A session's way back is to what Preferences says,** not to the built-in default its help names; `agents.md` says so.
  - **The tab follows Preferences while it is open** (not asked, kept): it read what a session inherits again only when roles or hosts changed, so the warning could have gone by an old budget.
  - **Recipe mode shows no pages today** (Models and Asking are made there and not placed), so Limits is not seen there either; nothing was changed.
- **For the user to look at:**
  - **The tab's page switcher is tighter with nine pages.** No test measured the tab's narrowest width before. Measured now: the tab needs 489 px with eight pages or nine (Models and Folders set it, 465), and the switcher alone 408 where it needed 363, so it still fits the tab's own narrowest; the window allows 360, which the tab passed before. **At the default 1280 px window "Sub-agents" is now cut short** beside "Tools: 15/33" and "Instructions", which were already. Ways to mend it, the user's to choose: shorter names, a switcher that is not of equal widths, or fewer pages (Asking and Limits as one).
  - **A number row writes half a second after the last key,** as before: a limit changed just before Run is pressed misses that run. More rows can meet it now.

### WP-329. Small local models

- **What it measures first:** runs on LM Studio's small model at contexts of about 8,000, 16,000 and 32,000 tokens: what the instructions and the tools' definitions take, which tools it calls rightly, where it fails.
- **What it builds, an agent:** **Small Model**, listed after **Agent**, built in and not editable, a copy of it saved as any other: few tools, short instructions, lower limits, no sub-agents, no plan first. Its settings are what was measured.
- **What it builds, a page:** `documentation/small-models.md`: setting the context on Ollama, LM Studio and a plain server; a table of settings for each of the three sizes; which tools to switch off, and what each costs in tokens; how to keep it as a saved agent; what a small model does badly whatever is set.
- **What it must keep:** a saved agent of the person's named Small Model is not replaced or hidden; a recipe and `tureen run --agent` find the built-in by its English name too.
- **Done when,** proposed: with the agent chosen, the small model finishes a task of reading and answering about a folder at 8,000 tokens; a test holds the page's figures to the source.
- **Measured by the lead on 2026-12-25,** before anything was built: `google/gemma-4-e2b` (4.6 B parameters, Q4_K_M, the small model on LM Studio with tool calling), on the committed tree `5b39df7`, a scratch store, and a folder the script made (a README, four small Python files, 60 rows of data, a note, and a changelog of 59 KB). 50 runs, each a few seconds; no cost. The script and its logs are in `/var/tmp/tureen-step14/real/` (`check_small.py`, `m8k*.log`, `m16k.log`, `m32k.log`). LM Studio had nothing loaded before and has nothing loaded after.
  - **What LM Studio loads with.** Asked for a model that is not loaded, it loaded this one with **8,192 tokens**, its own default there. Tureen shows a model that is not loaded at the most it could have (131,072 here) and a loaded one at its real size, so the first run after a load is the first to go by the true figure. A load with another size is LM Studio's (its window, or `POST /api/v1/models/load` with `context_length`, which the script used for 16,384 and 32,768).
  - **What the first request takes,** in the server's own count of tokens:

    | Part | Tokens |
    | --- | --- |
    | The instructions with no tool and no skills (a working folder given) | 748 |
    | Skills: the list of names and the three tools of skills | + 470 |
    | The default agent's 21 tools | + 4,784 |
    | **The default agent, whole** | **6,075** (Tureen's own estimate: 6,779) |

    Each tool alone, over the request with none: `spawn_agent` 703, `decide` 411, `generate_text` 348, `generate_image` 321, `ask_user` 273, `list_models` 258, `read_result` 248, `update_plan` 239, `grep` 228, `find` 201, `edit` 194, `read` 187, `fetch_url` 184, `send_input` 177, `search_collection` 156, `wait_agent` 149, `write` 135, `ls` 131, `view_image` 92, `close_agent` 84, `list_agents` 43. The five tools of sub-agents are 1,156 together; Tureen's own seven are 1,834; the six file tools 1,076. A request with `ls`, `read`, `grep`, `edit`, `write` and no skills began at about 1,600.
  - **At 8,192 the default agent's first request is not sent:** "with 2048 tokens kept for the reply it would need about 8827 tokens, and the model's context holds 8192." It fits from 16,384.
  - **With all 21 tools the small model calls worse, whatever the context.** At 16,384 and 32,768, with the default agent: the question about the folder in two parts was answered rightly in 0 runs of 4 (it read ten lines of a file, named a file that is not there, or stopped after the README); the search for a word in 0 of 2 (it gave `grep` a path with a star); the change to a file in 1 of 2 (the other gave `read` an offset of 0, was refused, and gave up).
  - **With five tools, no skills and six lines of instructions** (the lead's second draft, below): the question in two parts 2 of 4 with thinking off and **5 of 5 with thinking on** (at 8,192 and 32,768); the change to a file 4 of 4 (it writes a small file whole, or uses `edit`); the search for a word 3 of 5.
  - **Thinking on is the largest single gain** for a task of more than one step, at about a thousand more tokens of reply and three to four times the seconds.
  - **A file longer than the context is where 8,192 fails:** asked for one line in the 59 KB changelog, the model read it in pages of 8 KiB, the run was summarised, and it answered wrongly or gave up in 3 runs of 3. At 16,384 and 32,768 it found the line in 4 runs of 4. It never thought of `grep`.
  - **What it does badly whatever is set:** it gives `read` a `limit` of 1 or 10 where it wants the file; it stops with "I would need to read" in place of reading; it answers "likely"; and the summaries it writes of its own run begin "Goal: No explicit goal was provided" (the task itself is kept apart by Tureen, so the run goes on, but nothing else of the earlier part is to be trusted).
- **Settled from the measurement, by the lead (2026-12-25):** the Small Model agent is
  - **tools:** `ls`, `read`, `grep`, `edit`, `write`, and nothing else: no `find` (the model reached for it where it meant `grep`), no shell (not measured: the Flatpak's build has none), none of Tureen's own, no plan tool, no question to the person, no sub-agents;
  - **skills off** (470 tokens, and three more tools);
  - **thinking on** where the model has it;
  - **its own instructions,** six lines, in place of the agent's prompt;
  - **settings:** maximum turns 20, maximum tool calls 40, tool calls at once 1, Plan first off, a project's `AGENTS.md` at most 4 KiB (32 KiB would be a whole context of 8,192), and the context assumed where a server says nothing 8,192, since a small local server that says nothing is far likelier to have that than 128,000. The shares of the context stay as they are: at 8,192 the reply keeps 2,048, and a reply with thinking used up to 1,853.
  - **And the fixed part of the instructions is cut where it says nothing to this agent:** the block of roles and the line on naming a model are for tools that ask a model, and with none of them on they are left out (about 130 tokens of 748), for every agent, so that nothing changes for one that has such a tool.
- **Corrected at the builder's start (2026-12-25), the plan was wrong about the source in four places:**
  - **No recipe can name an agent** (`agent/recipe.py` has no such field; `agents.md` lists it under "Not built yet"), so "a recipe … finds the built-in by its English name" is dropped. Nothing is built for recipes.
  - **The command line does not know the built-in Agent:** `tureen agents list`, `show`, `export`, `delete` and `run --agent` read the store's rows alone, so `tureen run --agent Agent` says there is none. Settled: `run --agent "Small Model"` works (a saved agent of that name first, then the built-in); `agents show` and `export` find it, so that a person can read it and make a copy; `delete` refuses it in words; `list` stays the saved agents alone, as Agent is not there either; the help of `--agent` names it. `run --agent Agent` stays as it is.
  - **Only the tab's drop-down lists Agent,** so only it gains Small Model; the sidebar, the split button's menu and the empty page stay the saved agents alone.
  - **An agent on Ollama has no context setting of the session's:** it goes by the model's Context Size in Manage Models, sent as `num_ctx`. The page says that.
  - **And two things the plan did not see:** a person's own agent already named Small Model can still be saved under its name (the name is refused only for a new agent or a rename); a session keeps which agent it came from by an id, so the built-in has a fixed one the tab never looks up in the store.
- **As built (2026-12-25, `9c76743`):** the agent's document is data in `agent/saved.py` (`SMALL`), in no store; the tab's drop-down lists it after Agent; a session that used it keeps the fixed id `builtin:small-model` and opens with it chosen. `tureen run --agent "Small Model"` finds it after a saved agent of the name; `tureen agents show` and `export` give it, `delete` says "Small Model is built in, and cannot be deleted."; an exported file imports once its name is changed. A new agent, or a rename, to a built-in's name is refused ("… is a built-in agent's name. Choose another."); an agent that already has the name keeps it. **The instructions of every run leave out the roles and the line on naming a model where no tool that is on takes a role** (told by the `role` of a tool's own schema, over the tools held back too): Small Model's instructions are 2,594 characters where they would have been 3,022, and the default agent's are byte for byte as before (3,436 with a folder), which a test holds by length and hash. `documentation/small-models.md` is the page; a test holds its tools and settings to the document.
  - **The real check, by the lead, on the committed agent** (`google/gemma-4-e2b` on LM Studio, loaded at 8,192; six runs, no cost; nothing loaded there after): the question in two parts about the folder answered rightly **3 runs of 3** (four calls each, about 2,000 tokens at the most, 9 seconds); the word found by `grep` (it named the file and did not quote the line); the function added with `edit`; and the line in the 59 KB changelog found this once, through four summaries. Its first request was 2,250 characters of instructions and five tools of 4,095. The plan's "done when" is met.
  - **Three tests of the size of a request moved** with the shorter instructions (two of `test_context_size`, one of `test_sent_figures`: scripted runs tuned to cross four fifths of a context at their fourth request); the lead's check found them before the push, and their filler is 2,200 characters where it was 2,000.
  - **For the user to know:** a run started from the tab sends the five tools in the list's order (`ls`, `grep`, `read`, `write`, `edit`), a command in the document's; the built-in Agent is still unknown to `tureen run --agent Agent`, as before.

**Stop and look: context and limits.** The user's, after WP-329. It holds at least: a size given to a model on a server that reports none; a refusal and its button; a run with Unlimited; the groups in Preferences and on the tab; the Small Model agent on a local model.

**For the user at this stop** (written on 2026-12-25; head `9c76743`). The seven packages of the set are built, WP-323 to WP-329, each committed and pushed; CI was green on `a13232b` (WP-323 to WP-328) and was running on `9c76743` as this was written. The build went on to the plan document without waiting, as the user asked. What to try, then what to know.

*To try, with the application installed from the branch:*

1. **A context size you give.** Manage Models, a model's details, **Context Size (tokens)**, on a server that reports none (a plain OpenAI-compatible one). An agent's run and a chat's meter then go by it, and say where the size came from.
2. **A refusal and its button.** Give a model a size larger than its server has, and send it more than fits: under the failed reply a notice says the server refused the request as too long, with **Set Context Size**, which opens that model's page with the server's own figure typed in.
3. **A run with Unlimited.** Preferences, Tools, Run Limits: empty **Maximum turns**. The row says Unlimited and warns under it until a cost budget or a run time limit is set. The same on an agent tab's **Limits** page for one session.
4. **The five groups,** in Preferences and on the tab's new **Limits** page; **Asking** now holds only when to ask. Each limit says its default in its help (a tooltip on rows that are typed into).
5. **The Small Model agent,** second in the tab's drop-down, with a small local model and a working folder; and `tureen run --agent "Small Model" --folder … "…"`. [The page](../../../documentation/small-models.md) says what to expect.

*To know, and to decide where it says so:*

- **A.** A server that says nothing of a model's context is now **assumed to give 128,000 tokens** (it was treated as unknown): its replies may be longer (up to 32,000), a tool's result larger, and its runs summarised by that size. A wrong assumption shows as a refusal with the button of point 2. `data-and-upgrades.md` says it.
- **B.** **Four defaults are higher** for anyone who never set them: 50 turns (12), 100 tool calls (20), 4 calls at once (2), 20 rounds in a chat (8). A run may go on longer and spend more before it asks. **The release text has no entry to take the sentence:** it waits with the 1.0.0 entry ([WP-327](#wp-327-defaults-for-larger-models)).
- **C.** **Unlimited on the Tools page reaches outside programs too,** unless the MCP Clients page has a number of its own.
- **D.** **A run's time grows with the square of its turns** (80 scripted turns 15 s, 120 turns 27 s, on the development machine): two places read the whole run again for each event. It was there before; a model's own time hides it until a run has thousands of turns, which an unlimited run now may. **Not mended. The lead recommends a package for it** before the release; say if it is wanted in this step.
- **E.** **The tab's page switcher is tight with nine pages:** at the default 1,280 px window "Sub-agents" is cut short beside "Tools: 15/33" and "Instructions". Three ways to mend it are under [WP-328](#wp-328-one-place-for-the-limits): shorter names, a switcher of unequal widths, or Asking and Limits as one page. **The user's to choose.**
- **F.** **LM Studio shows an unloaded model at the most it could have** (131,072 for the one measured) and loads it with far less (8,192 there). Tureen's first run after such a load goes by the wrong figure. The page says to load the model first; **a mend in the product** (asking LM Studio what it will load with, or going by the loaded size once it is known within the same run) **is not built.**
- **G.** **The small model's summaries of its own run are poor** ("Goal: No explicit goal was provided"). Tureen keeps the task apart, so runs go on; a summary's other parts are not to be trusted from such a model. Nothing was changed.
- **H.** **`tureen run --agent Agent` still finds nothing,** as before: the default agent has no name on the command line; Small Model has.
- **I.** **A chat's draft meter and a comparison** do not see a session's own value of the share to warn from; they go by Preferences'. As it was for the assumed context.
- **J.** **A number row writes half a second after the last key,** so a limit changed just before Run is pressed may miss that run. There before; more rows can meet it now.
- **K.** **Three CI runs were red in this set and each was mended in the push that followed** (tests left to CI by the narrow method: rows read by their kind, a list of every row's title, stand-ins for a run without settings, a default stated in another form). The builders' rules now name each kind, and the lead ran the files of the instructions' size itself for WP-329, which caught three before the push.


### WP-330. The plan document and its tool

- **What it builds, the document:** one for each session, in Markdown, every version of it kept with its number, when and in which run it was written; a table of its own in Tureen's store (a schema change).
- **What it builds, the tool:** `write_plan`, the loop's own, placed as `update_plan` is. It writes the whole document, or replaces one exact passage of it, so that a small change does not send the whole again. Its result gives the version's number. A passage not found, or found twice, is the call's error, in words.
- **Who has it:** the orchestrator of an agent's run, under the switch Plan tool (point 20). A sub-agent does not write it.
- **Never asked about, not counted** toward Maximum tool calls, and allowed while the run plans, as `update_plan` is. A Never Allow rule still refuses it.
- **The words a model reads** say when to write one (point 19), and that the checklist is for tracking the work, where that helps.
- **What it is not:** no file in the working folder; nothing for a recipe's run, a chat or an outside client; no plan in a saved agent.
- **What it must keep:** `update_plan` as it is; the text cleaned as outside text is; a session forked, exported or removed takes its document with it or leaves none behind; the document's text in no notice longer than the protocol's frame.
- **To settle at its start:** the most bytes of a document and the most versions kept; whether a session or saved agent with its own list of tools gains `write_plan` where it holds `update_plan`. The lead proposes that it does, since the switch is one.
- **Tests.** `test_agent_plan`, `test_run_store`, `test_run_schema`, `test_upgrade`, `test_saved_agent`, `test_mcp_server`, `test_architecture`, the lists of tools and tables kept by hand, `test_i18n`.
- **Done when,** proposed: a scripted agent writes a document, replaces a passage and is refused one that is not there; the session holds two versions after the engine starts again; a sub-agent's call and an outside client's end in words.
- **Settled at its start, by the lead (2026-12-25):**
  - **A document is at most 64 KiB** of UTF-8, and **a session keeps its newest 50 versions;** an older one goes as a newer is written, but never one the caller names to keep (WP-331 names the version approved). Numbers go on counting and are never used again.
  - **A list of tools that holds `update_plan` gains `write_plan`,** as proposed: the switch is one. It is settled where a run's tools are settled, so that no stored list is rewritten; a session, a saved agent and an export go on naming `update_plan` alone.
  - **The tool takes the whole document (`content`) or one exact passage replaced (`old_text`, `new_text`),** as `edit` replaces one in a file. Its result is the version's number and nothing of the text.
  - **Its definition is held to 1,100 characters,** since WP-329 measured what each definition costs a small model (`update_plan`: 1,027 characters, 239 tokens).
  - **An export holds the newest version; a session removed leaves none.** *Corrected the same day:* Tureen has no fork of a session (the builder looked: no call, no action, no test), so nothing is built for one; **whoever builds a fork takes the newest version with it.**
  - **A run superseded** (a message edited or regenerated) **keeps its versions, but they are not the session's document:** the document is the newest version written by a run that is current, as the checklist is, so that a new run is never handed the plan of a branch the person threw away. A superseded version is listed with a mark.
  - **A passage is matched exactly and counted,** without the `edit` tool's ladder for shifted indentation.
  - **No text of the document goes in a notice or in the run's activity:** they carry the version's number, its size and a title, and the window asks for the text.
- **As built (2026-12-25, `530fa2c`; schema 46):** the table `plan_documents` (`session_id`, `version`, `run_id`, `at`, `size`, `text`; both ids cascade), `RunDatabase.write_plan_document`, `plan_document`, `plan_document_versions`; the tool in `agent/plan_document.py`, its definition 903 characters; the engine's call `sessions/planDocument` (`contextId`, `version?` → `document`, `versions`), on [the protocol's page](../engine-protocol.md). The switch is settled where a run's set of tools is made (`presets.with_document`); the tab's lists and its count name `update_plan` alone. The instructions of a run did not change: WP-331's are the first words that name the tool. The timeline says "Plan written, version 2: Title", one line that a later version takes the place of.
  - **Added by the builder, and kept:** the same text written again by the same run makes no version (the result names the one there), so that a loop of the same call reads as a loop to the stuck check. Two marks on a tool: `withheld` (known, never offered: a sub-agent's `write_plan`, whose call ends in words that say whose the document is) and `in_turn` (its calls of one reply run in their order, where reads run at once: two passages replaced in one reply would have raced).
  - **For the user to know:** the text of a document is in the log once for each call that wrote it, in that call's own arguments, as any tool's are; no notice and no activity holds it. **The 50 kept count every version,** superseded ones too: a session whose newer run wrote 50 versions and was then replaced has lost the versions of the run before it. A sub-agent that should change the plan says so in its answer.
  - **Left to CI:** the window files but the tests named; `test_knowledge` was run by the lead.

### WP-331. Approving the document

- **What it builds:** the run that plans first asks for approval of the document, **with or without steps**. The card shows the document, and under it the checklist where there is one. The approval names the version the person saw.
- **Where the model wrote no document,** its answer that ends planning is written as one, so that a model that answers in prose still has a plan to approve. **To settle at its start:** how a plain answer that is no plan, to a question say, is told from one, so that it brings no card.
- **The instructions** say what a good plan holds: the goal, what was found, the approach, the decisions and why, which files change, how it is tested, the risks, and what is still open. The lead puts the words to the user.
- **After the approval** the agent may revise it (point 17). The Plan page then says **Changed since you approved it**, with the version approved beside it.
- **What it must keep:** while the run plans, nothing is changed and no paid call is made; an answer to a card for a version that is no longer the newest is refused and the card drawn again; Send Back With Words, Stop, nobody to ask and Plan Again as they are; the planner's model as it is; an approval of before this package keeps its text, as version 1.
- **Tests.** `test_plan_first`, `test_plan_page`, `test_ask_user`, `test_cli_approval`, `test_role_calls`, `test_upgrade`, `test_i18n`.
- **Done when,** proposed: a scripted run with a document and no steps asks, is approved and does the work; one that writes prose alone does too; one whose steps are all marked completed asks; a revision after the approval asks nothing and is marked.
- **Settled at its start, by the lead (2026-12-25), put to the user with no word against:**
  - **A planning run asks** where it wrote a document, or its checklist has a step left (as before), or its answer reads as a plan: **at least 600 characters, or with a heading or a list.** Where it wrote no document, its answer is kept as the document's next version. **A short plain answer with nothing else brings no card:** the run ends still planning, and its closing note says that Plan first is on and nothing was changed.
  - **The instructions' words** for a run with `write_plan`: "Plan first is on, and no plan is approved yet. Read what you need: files, searches, the web, and commands, which run where they can change nothing. Change nothing. Write the plan as a document with write_plan: the goal, in a sentence or two; what you found; the approach, and why this one and not another; what will change, part by part; how it will be checked; the risks; and what is still open or needs the person's decision. Write for the person who must approve it: plain words, short sections. Track the steps with update_plan where that helps. Then answer in one short paragraph that the plan is ready. The person approves it or sends it back."
  - **The question names the version and does not carry the document's text;** the card and the terminal read it by the engine's call.
  - **The Plan page says** "Approved: version N", or "Changed since you approved it (version N approved)" with a button that shows the approved one in its place.
- **As built (2026-12-25, `28b48f7`; schema 47):** `plan_first.asks_on(plan, written, answer)`, whose one caller is the loop's `_answered`; `wrote` (a `write_plan` that ended well since planning began or since the plan was last sent back), `reads_as_plan` (600 characters, or a heading or a list outside fenced code), `plan_document.keep_answer` (an answer kept as the next version, its activity `callId: null, from: "answer"`, the timeline's "Plan kept from the answer, version N: title"; over 64 KiB it is cut, not refused). The question carries `version`, the steps, the first 2,000 characters of the answer and what it carried before; an older client reads the steps and the answer's beginning, and an answer that names no version is still taken. One that names another version is refused with the reason `planVersion` ("Your answer was for version 2 of the plan, and version 3 has been written since. Read it and answer again."). The approval is `{at, taskId, text, version?}`, and its version is kept from pruning wherever a version is written. Nine new strings.
  - **The migration:** an approval with a text becomes version 1 (cleaned, cut to the bound) and names it; one with an empty text, or whose run is gone, stays as it was, since a version needs its run.
  - **Settled by the builder, and kept:** a plan sent back where the agent changed only its steps and answers shortly ("Steps added.") is asked about at the version there, not with that short answer made the document. With Plan first on and the Plan tool off, or `update_plan` denied, nothing is planned, as before; with `write_plan` alone denied, the old words are used and the answer still becomes the document.
  - **Corrected:** there is no `tureen approvals` command (the brief named one); `tureen run`'s question in a terminal shows the document with its version, then the steps.
  - **For the user to know:** where the card cannot read the document from the engine it shows the beginning of the answer (2,000 characters) and Approve still works, so a person could approve a text not seen whole; it needs the engine's own read to fail, and nothing says so on the card. The answer in the question was not cut before.

### WP-334. Later runs, sub-agents and summaries

- **What it builds, a later run:** it is given the newest version as it begins, whole where it fits one result, else by a handle it reads in parts with `read_result`; the checklist beside it where steps are left.
- **When it is no longer given:** today a plan is not given once every step is completed. A document may have no steps, so another sign is needed. **To settle at its start;** the lead proposes that it is given until the agent clears it or writes another, and that the instructions say to do so for a new task.
- **What it builds, a sub-agent:** its parent may hand it the document as it starts, or name it, and it reads it and cannot change it. Its own checklist stays its own.
- **What it builds, a summary:** the document outlives it. The note names the version, and gives the text whole where it fits.
- **What it must keep:** the note the same for a whole run, for the cache's sake; on a context of 8,000 tokens the document does not crowd out the task.
- **Tests.** `test_agent_plan`, `test_agent_subagents`, `test_agent_summary`, `test_result_fits`, `test_subagent_drawn`.
- **Done when,** proposed: a second run goes on from the document with no checklist; a sub-agent names a line of it; after a summary the next request still holds it or its handle.
- **Settled at its start, by the lead (2026-12-25), the user's to change:**
  - **A later run is given the session's document** (the newest version whose run is current), for its first agent with the plan on, as it begins: **whole** where the checklist has a step left or there is no checklist, and the text is within what the model reads of one result (as the approved text was measured in step 12); **by its handle** where it is longer; and **by its name alone** (its version, its title and the handle, one line) **where the checklist's steps are all completed,** since the work it planned is done as far as Tureen can tell. The checklist beside it where steps are left, as before. No new figure: the measure is the result's.
  - **Cleared by the agent:** `write_plan` with an empty `content` clears the document (a version with no text, so that the numbers go on and the versions before stay kept); a session whose newest version is cleared has no document, and a later run is given none. The note a later run reads says to clear the document or write a new one where the person's task is not part of it.
  - **A sub-agent:** `spawn_agent` takes `plan_document: true`, and the sub-agent's requests then hold the document after its task, whole or by its handle by the same measure, as the parent's version stood when it started; refused in words where the session has none, and with a recipe. It cannot write it (WP-330).
  - **A summary** keeps the document as it keeps the checklist: the note names the version and gives the newest text whole where it fits, else its handle.
  - **The note is made once for a run** and stays word for word, as the checklist's is; a version the run writes itself is in its own calls, and in the note of the summary that takes them in.
- **As built (2026-12-25, `c7a8b12`; the schema stays 47):** the note is one `PLAN_GIVEN` event for a run, the checklist's words and then the document's (`plan_document.given`); a sub-agent's is made as it begins (`AgentKind._hand_document`), from the version its record names; a summary's record keeps `document` `{version, title, content}` where it kept `planText` (records of before are read and sent as they were). **The approved text is no longer sent beside the checklist:** the document stands in its place, and says whether the person approved this version or another.
  - **The words a model reads.** A later run: "The session's plan document, version N, written in an earlier run[, approved by the person | (the person approved version M, not this one)]:", the text or the words that name its handle, then "If the task you are given now is not part of this plan, clear it with write_plan and empty content, or write a new one." With every step completed: "The session's plan document, version N, written in an earlier run, is "TITLE"; the steps of its checklist are all completed. It is kept as text#1. …". A sub-agent: "The session's plan document, version N, follows. It is the plan of the agent that started you: you cannot change it." A summary: "The session's plan document, version N, as it stood before this summary:".
  - **A clearing:** `write_plan` with empty `content` writes a version of no bytes ("The plan document is cleared."; the timeline's "Plan document cleared"); with none to clear, and for a passage that leaves nothing, the call's error says so. **The approval stays in the record and its version stays kept, but no longer stands:** the next run with Plan first on plans again, and the Plan page shows no document, no approved text and no Plan Again. An approval of steps alone, which names no version, still stands. While a run plans, a clearing undoes "wrote the document".
  - **Sizes:** `spawn_agent`'s definition 1,921 characters (it was 1,807), `write_plan`'s 348 (331), the parent's words on a plan 134 (77): about 45 tokens more in the default agent's every request. At 8,192 tokens a document of 20 KB adds under 600 characters to the first request (a test).
  - **Settled by the builder, and kept:** the one line for a completed checklist is given only where the document was not written in a run after the one that completed the steps (else the line would be false, and it is given whole or by its handle); where a deny rule refuses `write_plan` the closing sentence is left out; with the plan off a run is given no note, but a summary that takes in the whole earlier run that wrote the document still keeps it, as the checklist is kept.
  - **For the user to know:** each later run keeps its own copy of the note in its log (at most the smaller of one result and 64 KiB), so a long session's store grows by the document for every run until it is cleared or the steps are completed; **a model that never clears a plan with no checklist is given it in every later run of the session,** and there is no button for the person to clear it (the Plan page could have one: not built). `tureen history plan` still prints the approved text after a clearing (WP-335's). `documentation/small-models.md` gives `spawn_agent` as 703 tokens measured, now about 30 low (WP-335's).

### WP-332. The document read whole

- **What it builds:** a view at full size, opened from the Plan page, the timeline's row and the approval card: the document drawn as a reply is, its headings to jump to, the versions, and **what changed between two**; the checklist beside it where there is one; **Copy**, and **Save as Markdown…** through the desktop's own file chooser.
- **On the approval card** its three answers are in the view too, so that the person need not go back to answer.
- **What it is not:** no editing (point 18).
- **What it must keep:** a revision that arrives while the person reads does not move the page under them: the view says there is a newer version and offers it; links and pictures in the document treated as a reply's are; the narrowest window; keyboard and screen reader.
- **To settle at its start:** a window of its own or a page over the tab, and how differences are drawn. The lead puts a drawing to the user.
- **Tests.** `test_plan_page`, the timeline's, a new one for the view, `test_i18n`.
- **Done when,** proposed: a long document is opened from each of the three places, two versions are compared, and the file saved holds the document byte for byte.
- **Settled at its start, by the lead (2026-12-25), from the drawing put to the user with no word against:** **a window of its own,** one for a session, so that the plan can stand beside the run's timeline; opened by **Open Plan** on the Plan page and on the approval card, and **Open** on the timeline's line. A side column with Contents and Steps that folds away when narrow; the versions in a drop-down that says what each is (newest, approved, from a replaced turn, from the answer, cleared); **differences block by block, each marked in words (Added, Removed, Changed) and with a bar, never by colour alone,** a changed block's earlier form folded under it, a line that counts them, and Previous and Next Change; a banner for a newer version, which moves nothing; Copy and Save as Markdown…; the card's three answers in a bar at the bottom while the question waits, offered only on the version asked about. The comparing is a module without widgets.
- **As built (2026-12-25, `5c5f37a`):** `widgets/plan_window.py` (`PlanWindow`, an `Adw.Window` of the application, transient for none) and `plan_compare.py` (no widgets). **Owned by the view that draws the session's timeline** (the agent's tab, or the session's page in the Activity window), one for a view, raised if opened again; it closes with that tab, page or window, when the engine no longer has the session, and when the application begins to quit. Nothing was added to the engine.
  - **How a block is told:** a heading, a whole list, a whole table, a whole fenced block, a rule or a paragraph; the same blocks are matched, and in a stretch that differs a block before and one after of one kind that share at least 0.4 of their words are one block changed, the rest added or removed. Bounded: 1.5 seconds; past 400 entries neighbours with one mark are joined, past 800 all from the first difference to the last is one changed entry; the count is always of blocks.
  - **Not as drawn, and what stands in place:** the two drop-downs, Copy and Save are on a wrapping line under the header bar, so that 360 px fits; the count and Previous and Next Change on a line over the document; Send Back With Words… opens a field with a Send Back button; a question of before that names no version has no bar in the window (its card answers it); "(from the answer)" is known only from the runs the timeline holds, since the engine's list of versions does not say it.
  - **A screen reader** is told each marked block as a group named by its mark, and "Change 2 of 5: Added" by a status label; no real screen reader was listened to. `Gtk.Accessible.announce` crashed the process here and is not used.
  - **The narrowest width:** the content's least width is 242 px with the column folded, two versions compared and the question's bar open; the window's floor is 360. Measured on Broadway.
  - **For the user to know:** a session open in a tab and in the Activity window can have two plan windows; 37 new strings, the translations the builder's; no test opens the window from the Activity window; **nothing of it has been seen by a person: it wants looking at.**

### WP-333. Comments on the document

- **What it builds:** a passage is selected and a comment written on it. Comments collect beside the document until they are sent together, each with the passage it quotes and the version it was made on.
- **Where they go:** on the approval card, as the words that send the plan back; to a run at work, as Send Message does; with no run, as the next task's message, which the person may add to before it is sent.
- **What the model reads:** each comment under its quoted passage, in the person's message, and the request to revise the document.
- **What it must keep:** comments not sent outlive a closed tab and an ended window, as a draft does; a comment whose passage a newer version no longer has keeps its quote and says so; comments are the person's words, never taken for the document's.
- **To settle at its start:** how a passage selected in drawn Markdown is found again in the source. The lead proposes to quote the words as drawn, with the heading they stand under, and no position.
- **Tests.** The view's, `test_plan_first`, the drafts', `test_agent_view`, `test_i18n`.
- **Done when,** proposed: two comments sent from the card bring a second version that answers both, and the view shows what changed; the same with a run at work and with none.
- **Settled at its start, by the lead (2026-12-25), the user's to change:**
  - **A passage is kept as the words drawn, as selected** (at most 600 characters), **with the heading it stands under and the version's number, and no position;** a comment may also be on the whole plan.
  - **Comments collect in the plan window's side column** and are sent by one button whose label says where they go: **Send Back With Comments** while the plan's question waits, **Send Comments** to a run at work, **Put Comments in the Next Message** with no run, which puts them in the tab's composer and sends nothing.
  - **The message's form:** "Comments on the plan document, version N:", each comment numbered under its quote and heading ("On "…" (under "Approach"):"), one written on an older version and no longer found saying so, and a last line, "Revise the plan document with write_plan to answer these comments."
  - **Kept in the session's draft,** as the tab's unsent text is; the builder stops if a draft cannot hold them without a change of the engine's schema.
- **As built (2026-12-25, `a01b843`):** `plan_comments.py` (no widgets: a comment, the search for a quote, the message) and `widgets/plan_comment_list.py` (how a passage is read, the tab's `PlanComments`, the list and the form). **Nothing changed in the engine, its schema or the store:** a draft's `settings` is an open object, and the comments are its `planComments`, a list of `{quote, heading, version, text}`. Thirteen new strings.
  - **Selecting:** the drawn document is many labels, so **a passage lies within one drawn part** (a run of text between code, tables and equations; one code block; one table cell) and cannot span two; an equation drawn as a picture and a table's column titles cannot be selected. GTK's labels tell nothing of a selection, so the Comment button follows the primary clipboard. While two versions are compared, the shown version's blocks take comments; removed blocks and "Before" text do not.
  - **The message** is as settled; the version it names is the one shown in the window; its last line is left out where the plan is off for the run it goes to (a deny rule on `write_plan` alone cannot be seen from the window, and the line stays).
  - **When a send fails** the comments stay and the window says why; after Send Back With Comments they are removed only once the log shows the question answered with that very message.
  - **A state the table lacked:** a run that waits for another question, is paused or stopping, or takes no messages: the button is off and says "They can be sent once the run goes on or has ended."
  - **Not built, for the user to know:** no undo for Remove (the app has no such pattern); **no comments in the Activity window's plan window nor in a recipe's tab** (neither has a draft or a composer); words still in the open form are lost if the window is closed (Escape closes the form first); two windows of the app on one session follow the draft's own rule (a save with a lower revision is refused without a word), as unsent text does; a task sent consumes the draft, and the tab saves the comments again straight after, so an end of the application in that instant would lose them. Discard Draft keeps the comments.

### WP-335. The command, export and the user's pages

- **What it builds:** `tureen history plan` prints the document and then the steps, with a choice of version; an export holds it; `tureen run --plan-first` shows it at the question; a run with no terminal ends with it as its answer, status 3, as today.
- **The user's pages:** `documentation/planning.md` written again around the document, and `command-line.md`, `agents.md` and `model-updates.md` where they speak of the plan.
- **The real check:** a larger model and the small local one each plan a change to a small project, are sent comments, revise, are approved and do the work. What it cost is reported.
- **Tests.** `test_cli_agent`, `test_cli_approval`, `test_planning_documentation`, the export's, `test_i18n`.
- **As built (2026-12-25, `a0fbcf0`):** nothing in the engine, its calls or the store; one comment in `src/agent/`. Eight new strings.
  - **`tureen history plan ID`** prints the document first, under one line that says its version and what it is (`run_words.plan_version_words`): "Plan document, version 2, approved on DATE"; "Plan document, version 2 (version 1 was approved on DATE)"; ", from a replaced turn"; ", cleared", that line alone. The text is indented four spaces, whole in a pipe and wrapped, never cut, on a terminal. Then an empty line and the steps as before. **Changed for a script:** the approved text after the steps is gone where the approval names a version, since the document above is it; an approval that names none (steps approved with no document) prints as before. `--version N` prints that version in the document's place (one not kept: status 2, "This session keeps no version N of a plan document."); `--versions` lists them, number, when, size and what each is, tab-separated in a pipe. `--json` is `sessions/plan`'s answer with `document` and `versions` added.
  - **`tureen run`** says each version as it is written, on standard error: "Plan written, version N: title", "Plan kept from the answer…", "Plan document cleared". Before, it said nothing of them.
  - **A run that ends with its plan not approved** (nobody to ask, no answer, or not in time; status 3) prints on standard output the line "Plan document, version N", an empty line, the document byte for byte, and then the answer; an answer that was kept as the document is printed once. **With `--json`** the last event, `RUN_FINISHED`, is held back until the document is read and gains `result.planDocument`, `{version, text}`; every other event is the stored one. A document that cannot be read is said on standard error and the answer printed as it is.
  - **Where the brief did not fit:** with nobody to ask no question is stored, so the command takes the session's newest version, which the question would have named. `--json` of a run has no single result object, so the document is in the last event's `result`.
  - **Export:** proved from the command in both formats, with a document and after a clearing; no change was needed.
  - **The pages:** `planning.md` written again (the plan's two parts, the Plan page, the plan window with versions, answering and comments, Plan first, a plan across a session's runs, the command line, what is kept, not built); `command-line.md`, `agents.md`, `small-models.md` (one sentence), `model-updates.md` (the row `plan-words`), `README.md`; the man page and the three completion scripts.
  - **Found and left:** the help of `--plan-first`, the man page and `command-line.md` say the option plans again "in a session whose plan was approved", which `tureen run` never meets, as it always starts a session. There before.
- **The real check, as run (2026-12-25, by the lead, on the committed tree at `a01b843`):** through the engine in the build's sandbox, on a scratch store and a scratch folder holding a small project (a report command of three files, its data and a README), Plan first on, the tools `ls`, `find`, `grep`, `read`, `write`, `edit`, `update_plan` and `ask_user`. The task: "The report command of this project prints plain text only. I want it to be able to print the same report as JSON too. Read the code, then plan the change." At the plan's question the harness read the document by the number the question named, made two comments as the plan's window makes them (`plan_comments.comment` and `message`: one on words of the document under their heading, "Keep plain text the default output, and say so in this part."; one on the whole plan, "Add a short section on how I can check the change by hand, with the exact command to run."), and sent the plan back with them; it approved the next version, allowed each write once, and then asked in a second run of the session "Is anything of the plan still left to do?". The harness and its logs are in `/var/tmp/tureen-step14/real/` (`check_document.py`, `run-doc.sh`, `doc-*.log`).
  - **`gpt-6.2-sol` on OpenAI, one trial:** read six files, wrote version 1 with `write_plan` (2,616 bytes, a title and five headed sections) and answered in one paragraph that it was ready; on the comments wrote version 2 (3,110 bytes): the Goal now begins "Keep plain text as the default", and a new section "Check it by hand" holds the two exact commands and what to compare; `plan_compare` counted 4 blocks added and 3 changed. Approved on version 2, it kept a checklist of three steps, changed `report.py` and `cli.py`, the README, and wrote a test file; **the command then printed the same report in both forms** when the harness ran it. The second run was given the document in one line (its checklist all completed), by its handle, and answered rightly that only running the tests is left. **Cost:** 22 requests, 120,147 tokens read, 105,323 of them from the prompt cache, 3,513 written, 66 seconds; OpenAI's replies name no price and Tureen showed none, so no figure in money is claimed (a few cents by any price of this class). The request after the approval read nothing from the cache, as step 12 found: the instructions change there.
  - **`google/gemma-4-e2b` on LM Studio at 16,384 tokens, thinking on, three trials, no cost** (the model loaded for them and unloaded after): each trial reached the question, was sent the comments, **called `write_plan` for the revision**, was approved and changed `report.py`; the first comment was answered each time ("The default output will remain plain text"), the second in words but never with the exact command. None of the three changed `cli.py`, so the command still printed plain text only: the work was not done, which is the model's size and not the document's. 34 to 45 seconds and 48,000 to 76,000 tokens read a trial.
  - **What the small model showed, for the user (the lead changed nothing):**
    1. **Version 1 was the model's answer in all three trials, never a call.** Twice the answer was a call to `write_plan` written as text in the model's own form (`write_plan{content:<|"|>Goal: …<|"|>}<tool_call|>`), which the host did not read as a call; as it is long and reads as a plan, it was kept as the document, wrapper and all, and the wrapper's first words became the title. The person sees it as it is and can send it back, and the revision was a true call each time. *The lead recommends* leaving it: Tureen never reads a call out of text, and the comments' round mends it.
    2. **Once the answer was a false report**, "I have read the code, planned the change, and executed the necessary edits": its two edits had been refused, as they must be while planning. It too was kept as version 1 and asked about. Sent back, the model wrote a true plan.
    3. **The refusal's words while planning are step 12's** (`policy.PLANNING_WORDS`): "Write the steps with update_plan and answer with the plan". They do not name `write_plan`, though the planning instructions now do. *The lead recommends* a small package after this step's build: where the run may write the document, the refusal says to write the plan with `write_plan`.
    4. **After the approval the model wrote the plan again** in one trial (version 3, the approval on version 2), with nothing asked of the person: the plan page then says a newer version is not the approved one, as built. The second run was given version 3 whole, with the words "the person approved version 2, not this one".

**Stop and look: a plan document.** The user's, after WP-335. It holds at least: a plan approved with no steps; the view and its comments; a revision after the approval; a second run that goes on from the document; the instructions' words.

**For the user at this stop** (written on 2026-12-25; head `a0fbcf0`). The six packages of the set are built, WP-330, 331, 334, 332, 333 and 335, each committed and pushed. The build went on to the search and PDFs without waiting, as the user asked. What to try, then what to know.

*To try, with the application installed from the branch:*

1. **A plan approved with no steps.** An agent's tab, **Plan first** on (the Plan page), a task for a model that follows instructions: it reads, writes the document, and the card asks **Approve the plan?** with the document under it and no checklist. Approve, and it works.
2. **The plan's window.** **Open Plan** on the card or the Plan page: the document at full size, its headings and the steps at the side, **Version** and **Compare with**, **Copy** and **Save as Markdown…**.
3. **Comments.** Select words in the window, **Comment** (or Ctrl+Alt+M), write; **Comment on the Whole Plan** for the rest; then **Send Back With Comments**. The next version answers them, and **Compare with** the one before shows what changed.
4. **A revision after the approval.** While the run works, or after it, send "change the plan: …": a newer version is written, and the Plan page says which version was approved.
5. **A second run that goes on from the document.** **Run** again in the same tab with "Go on." or "What is left?": the run is given the document (the timeline's row of what it was given says so).
6. **On the command line:** `tureen history plan ID`, with `--versions` and `--version 1`; and `tureen run --plan-first … | cat`, which ends with status 3 and the document on standard output.
7. **The pages:** [Planning](../../../documentation/planning.md), written again around the document.

*To know, and to decide where it says so:*

- **A.** **The words a planning model reads are the lead's** ([WP-331](#wp-331-approving-the-document), `plan_first.DOCUMENT_INSTRUCTIONS`), as are the note a later run is given ([WP-334](#wp-334-later-runs-sub-agents-and-summaries)) and the message comments make ([WP-333](#wp-333-comments-on-the-document)). Each is quoted under its package. **The user's to change.**
- **B.** **The refusal of a change while planning still says** "Write the steps with update_plan and answer with the plan", step 12's words, which do not name `write_plan`. A small model was seen to answer "I … executed the necessary edits" after two such refusals. **The lead recommends** a small package: where the run may write the document, the refusal says to write the plan with `write_plan`. Not built.
- **C.** **An answer that reads as a plan is kept as the document** where the model wrote none ([WP-331](#wp-331-approving-the-document)). The small local model's first version was its answer three times of three: twice a call to `write_plan` written out as text, wrapper and all, once a false report of work done. The person sees it as it is; sent back with comments, the model wrote a true document with a true call each time. **The lead recommends** leaving it.
- **D.** **Nobody has looked at the plan's window.** It is proved by tests on Broadway and on CI's X11 alone. A window of its own, the comparing block by block with words and a bar, and the three send buttons are the lead's drawing ([WP-332](#wp-332-the-document-read-whole), [WP-333](#wp-333-comments-on-the-document)).
- **E.** **No button clears the plan.** The orchestrator clears it with `write_plan` and empty content, and every later run is told to where its task is not part of it. A model that never does is given the old plan in each later run (in one line once its steps are all done). The page says to ask the orchestrator. **A Clear button on the Plan page** would need a call of the engine's: not built, the user's to ask for.
- **F.** **Comments are in the tab's plan window only:** none in the Activity window's, none in a recipe's tab. Remove has no undo. Words still in an open comment form are lost if the window is closed.
- **G.** **A session open in a tab and in the Activity window can have two plan windows.**
- **H.** **The 50 versions kept count those of replaced turns and clearings;** the approved one is kept whatever its age.
- **I.** **The card can show only the answer's first 2,000 characters** where the document cannot be read (a store that fails), and Approve still works then.
- **J.** **`tureen run --plan-first`'s help, the man page and `command-line.md` say it plans again "in a session whose plan was approved".** `tureen run` always starts a new session, so it never meets one. There before this step; WP-335's builder took the claim out of `planning.md` and left the other three. **The lead recommends** taking it out of them too, with the next package that touches the command.
- **K.** **With `--json`, a run that ends with its plan not approved has the document in its last event,** `RUN_FINISHED`'s `result.planDocument`, `{version, text}`: the one event that is not the stored one. A script that compared the stream with the store would see it.
- **L.** **After the approval the first request reads nothing from the host's cache,** as step 12 found: the planning instructions leave the request there.
- **M.** **What the real check cost and showed** is under [WP-335](#wp-335-the-command-export-and-the-users-pages): one model of OpenAI's did all of it for about 120,000 tokens, 105,000 of them from the cache; the small local model planned, revised by a true call and changed one file of the two the work needed.
- **N.** **Translations are the builders',** 67 new strings in this set, in the fourteen catalogues.
- **O.** **Four CI runs were red in this set.** Two were tests of this set's own that listed things by hand (the tools a request offers, the schema's history), mended in the push after; three failures were in tests of earlier steps that wait for nothing and read at once (`test_skill_manager`, `test_host_calls`: both mended; `test_mcp_client_http`: seen once, not mended).


### WP-317. OpenAI's search, and a PDF on three hosts, measured

- **What it builds:** nothing in `src/`. Scripts and kept replies in `experiments/wp317/`, as [WP-242](step-10.md#wp-242-the-two-apis-measured) did, with no key, request id or account in them; a results page; fixtures for the later packages' tests.
- **What it measures:** the list under [What the hosts' pages say](#what-the-hosts-pages-say). Of the search: one request alone, one beside function tools, one a model and effort; the next turn with the search's items sent back, left out, and with the reasoning alone; `max_tool_calls` at 1. Of a PDF: `tests/pdf_kit.py`'s two pages on each host, streamed.
- **What it must keep:** a request only where a point needs one. The lead states the expected cost before the first.
- **Done when,** proposed: each open point has an answer with its kept reply, and any answer that changes a decision above has been put to the user.
- **As measured (2026-12-25, by the lead):** [the results](../experiments/wp317/results.md), with every request and reply kept in `experiments/wp317/out/`. Made beside WP-335's build, since it changes no source and its requests are the lead's alone. $0.17 on OpenAI, under a tenth of a cent on each gateway. **The open points, answered:**
  - **With `store: false`, beside function tools, on the nano model, at each effort:** yes to all. Every chat model takes the search but `gpt-4.1-nano`; every effort but `minimal`. OpenAI's count call says so for free, and was right against real requests.
  - **The search tool costs about 4,400 input tokens in every request that has it,** searched or not (294 on `gpt-4.1` and `gpt-4o`), read from the cache after the first.
  - **The stream's events** are in the results; **an opened page is not charged,** and the last event's `tool_usage.web_search.num_requests` is the count of searches that were.
  - **Nothing must go back with the next turn,** and what goes back is not read. **In a turn where a function is called after a search, the model searches again,** whatever is sent back, the search's results too: four times of four.
  - **`max_tool_calls` at 1** ends the second search before it completes, and the reply ends as any other.
  - **A citation is already a Markdown link in the model's text** (15 of 15), with `?utm_source=openai` on most addresses.
  - **A page of a PDF on OpenAI counts its text and about 13 tokens more;** a page that is a picture alone 956 to 3,872 by model and `detail`.
  - **Both gateways pass a PDF on as it is, streamed.** For a model that reads none, **OpenRouter with the engine `native` leaves the PDF out and says nothing** (row D expected an error); Vercel answers HTTP 400.
- **What it changes,** put to the user at each package's start: for [WP-318](#wp-318-web-search-on-an-openai-host), points 1, 2, 4 to 8 of the results; for [WP-319](#wp-319-a-pdf-on-an-openai-host), point 9; for [WP-320](#wp-320-a-pdf-through-the-gateways), points 10 and 11.

### WP-318. Web search on an OpenAI host

- **What it builds:** `web_search` in the type's capabilities and in each model's details, by WP-317's table; the entry translated to OpenAI's tool, with `max_tool_calls` the same for a whole run; the searches, sources and count read from the stream; what the next turn needs carried by [WP-243](step-10.md#wp-243-reasoning-carried-between-turns)'s mechanism; **citations as links in the text** (point 3), and the sources under the reply as now.
- **What it is not:** no new switch, question or tool. The chat's switch, the agent's tool, the permit and the count are WP-254's.
- **What it must keep:** a request with no search is the same bytes as before; an address that is not http or https is never a link; a citation inside code or an equation breaks neither; the reply's kept text stays as the model wrote it, so that a copy, an export and the next turn are not changed by the links; Anthropic's and Gemini's replies look as they did.
- **To settle at its start:** how a citation is drawn (the lead proposes a small numbered link that matches the list under the reply), and whether Anthropic's citations are drawn so too, which the shared code would allow.
- **Reads.** `src/providers/openai_platform.py`, `base.py`, `anthropic.py`; `src/tools/host_search.py`; `src/chat_run.py`; `src/widgets/timeline.py` and what draws a reply's Markdown.
- **Tests.** `test_host_search`, `test_openai_platform`, `test_chat_view`, `test_model_updates_documentation` (the new table needs its row in `documentation/model-updates.md`), `test_i18n`.
- **Done when,** proposed: a scripted OpenAI host that searches is asked about once, counted, and withheld when the count is spent; citations at the start, the end and across a chunk's edge are links to the right address; an MCP client's request never has the search; a model that cannot is never sent it.
- **Settled at its start (2026-12-25, by the lead, from [WP-317's results](../experiments/wp317/results.md); the user's to change):**
  - **Nothing is drawn into a reply's text.** The model already writes each citation as a Markdown link (15 of 15 measured), and a reply's Markdown is drawn with its links. So decision 3 is met with the text as the model wrote it, for a copy, an export and the next turn; the cited sources, with their titles, are the list under the reply. The lead's first proposal, a small numbered link, is dropped.
  - **The search's items are not sent back:** OpenAI does nothing with them (measured). What is carried is the reasoning, as before.
  - **An opened page is not a search:** not counted, since OpenAI does not charge it; its address joins what the search before it found. Row A, decided by the measurement.
  - **No effort is refused:** only `minimal` cannot go with the search, and Tureen never sends it. Row B's second half has nothing to build.
  - **The addresses are kept as OpenAI wrote them,** `?utm_source=openai` and all.
- **As built (2026-12-25, `f43906f`):** in `src/providers/openai_platform.py` alone, and one mend in `src/markdown_view.py`. No string, no setting, no change to the engine.
  - **Who can:** `web_search` in the type's capabilities and in each chat model's details, but for the names of `NO_SEARCH` (`gpt-4.1-nano`, by base name; marker `openai-search`, with its row in `documentation/model-updates.md`). A model the table does not name can.
  - **The request:** `{"type": "web_search"}` after the functions among `tools`, `max_tool_calls` the entry's `max_uses`, `web_search_call.action.sources` last in `include`. A request with no search is the same bytes as before.
  - **The reply:** `searches` (a completed item whose action is `search`: its queries joined by "; ", the addresses it found, a title where a citation gives one; a failed one with its error), `sources` (what the text cites, each once, in order), and `web_search_count`, which is OpenAI's own `tool_usage.web_search.num_requests` where it gives one. An item left unfinished by the cap is nothing. A page that failed to open is ignored; one opened with no search before it in the reply is among the reply's sources, after the cited ones.
  - **A fault older than this package, found by its test and mended in it:** the Markdown view made a link of any address in a model's text, `javascript:`, `file:///…`, `data:`, mail and paths too, and GTK opens what a link names. **Now only an address that begins `http://` or `https://` is a link;** any other is drawn as its words alone. It holds for every host's replies, the plan document and every other place Markdown is drawn. The list under a reply already held to it.
  - **Found and left, there since WP-254:** the command line has no way to switch the host's search on (`tureen chat --tool web_search` and `tureen run --tools` check against the tools' list, which never lists it); the agent tab's row for the search is shown for every model, and never sent to one that cannot.
  - **For WP-322's pages:** `chats.md`, `agents.md` and `hosts-and-providers.md` still say that Anthropic and Google Gemini hosts alone search.

### WP-319. A PDF on an OpenAI host

- **What it builds:** `documents` for the chat models that take images; the `input_file` part before the message's text; `page_tokens` by WP-317's figure; the 50 MB limit checked before sending, in words.
- **What it is not:** no Files API and no `file_id`: nothing is stored with OpenAI.
- **What it must keep:** `store: false`; a conversation without a PDF sends the same bytes; a file's name reaches OpenAI only as the person's file is named, and the user's page says so.
- **Tests.** `test_documents`, `test_openai_platform`, `test_model_updates_documentation`.
- **Done when,** proposed: a scripted chat sends a PDF, and again with the next turn; a change to a model that takes none leaves it out and says so; over the limit is refused before a request; the estimate counts its pages.
- **As built (2026-12-25, `88a8e76`):** in `src/providers/openai_platform.py` alone. No string, no setting, no change to the engine, the composer or the command line, which all go by the capabilities.
  - **Who can:** `documents` and `page_tokens` in the type's capabilities, and `documents` in every chat model's details; an embedding, decision or image model has none.
  - **The request:** `{"type": "input_file", "filename", "file_data"}` for each PDF of a user's message, before its text and its images; no `detail`; `store: false` as before. A request with no PDF is the same bytes as before.
  - **The figures** (marker `openai-documents`, with its row in `documentation/model-updates.md`): `PAGE_TOKENS` 1,000, the lead's figure from WP-317 (a full page of text is 815; a scanned page counts about three times the figure from GPT-5.6 on); `MOST_FILES` 50 MB for the PDFs and images of a request together, refused before a request in the words Anthropic's limit has.
  - **Corrected (2026-12-25): no name of the person's file reaches OpenAI.** Every PDF is sent as `document.pdf`. The plan said a file's name goes as the person's file is named; the store keeps no name for an attachment (the chat window drops it before sending; only `tureen chat --document` keeps one, on the message's part), and one PDF should not be named by the way it was sent. To send real names the window would pass one and the run's input would be read for it. The lead's choice, the user's to change.
  - **For WP-322's pages:** `chats.md`, "Attaching a PDF", still says that Anthropic and Google Gemini hosts alone read PDFs.

### WP-320. A PDF through the gateways

- **What it builds:** the `file` part in `wire_messages`, used only by a type whose capabilities say `documents`; who reads one, from OpenRouter's `input_modalities` and Vercel's `file-input` tag; OpenRouter's engine `native` (row D above).
- **What it is not:** none of OpenRouter's parsers, free or paid. A model that reads no files has WP-321's text.
- **What it must keep:** every other OpenAI-shaped server (LM Studio, a plain server, Inference Manager) sends what it sent; OpenRouter's `provider.require_parameters` stays.
- **Open:** a limit of size or pages is stated by neither gateway. **Proposed:** none is made up; the gateway's refusal is shown in its own words.
- **Tests.** `test_openrouter`, `test_vercel`, `test_openai`, `test_documents`.
- **Done when,** proposed: on a scripted gateway a model that lists files is sent the PDF and the engine, one that does not is never sent a `file` part, and a model whose list says nothing is taken as reading none.
- **As built (2026-12-25, `a71b669`):** in `src/providers/openai.py`, `openrouter.py` and `vercel.py`. No string, no setting, no change to the engine, the composer or the command line.
  - **The part:** `openai.file_part`: `{"type": "file", "file": {"filename": "document.pdf", "file_data": "data:application/pdf;base64,…"}}`, before the message's text and its images. `wire_messages(messages, images, documents=False)` makes it only where asked, and the base type's `request_body` asks by `self.capabilities.documents`: true for the two gateways alone. A test walks every provider type: LM Studio, a plain server and Inference Manager send the same bytes with and without a PDF in the history.
  - **Who reads one:** OpenRouter, a model with `file` in `architecture.input_modalities` (`reads_files`); Vercel, one with the tag `file-input`, a model with no tags being said to read none. `model_capabilities` of both gives `documents` only where the details say so: **a gateway model whose details are not known reads none,** where an Anthropic, Gemini or OpenAI model keeps its type's record.
  - **OpenRouter's engine:** `plugins: [{"id": "file-parser", "pdf": {"engine": "native"}}]` only in a body that holds a `file` part (`holds_files`); `provider.require_parameters` as before.
  - **The figure:** `PAGE_TOKENS` 1,600 for both (marker `gateway-documents`, with its row in `documentation/model-updates.md`): the highest of the three providers measured, so the estimate errs high. The lead's figure, the user's to change.
  - **No limit made up;** Vercel's two refusals (HTTP 400, in one provider's words and as `Bad Request` alone) reach the run's error as the gateway wrote them.
  - `FILE_NAME` moved to `src/sent_files.py`, for OpenAI's part and this one.
  - **For WP-322's pages:** `chats.md` lines 26 to 31 and the pages' `README.md` line 43 still say that Anthropic and Google Gemini hosts alone read PDFs.

### WP-321. A PDF's text for every other model

- **What it builds, in a chat:** a PDF attached for a model that reads none goes as its text, taken out by `knowledge.extract_document`, on a worker; the composer takes it and its chip says that the text goes; the reply's end no longer says that earlier PDFs were left out where their text was sent; `tureen chat --document` does the same.
- **In an agent's run:** `read` gives a PDF's text, with a `pages` argument, and says how many pages there are, which have no text, and where to go on.
- **What it is not:** no reading of a scan (OCR), and no picture of a page. Tables, columns and figures are lost or out of order, and the user's page says so.
- **What it must keep:** a model that reads PDFs is sent the PDF, never the text; the text is marked as the file's own, which may hold instructions that are not the user's; pypdf's work is bounded in pages, time and memory, off the window's main loop and off the engine's; a PDF with a password is refused as now; `read`'s rules on folders and secret files are unchanged.
- **To settle at its start:** whether the text is kept with the artifact, so that a later turn does not take it out again (a schema change), or taken out each time and held in memory. The lead measures how long a PDF of 100 pages takes first.
- **Tests.** `test_documents`, `test_os_read`, `test_result_fits`, `test_cli_chat`, `test_chat_run`, `test_i18n`; if the schema changes, the tests that list tables by hand.
- **Done when,** proposed: a scripted local model answers from a PDF's text in a chat, and again the next turn; a scan is refused in words; a scripted agent reads a PDF of many pages in a folder to its end by ranges; a PDF made to exhaust memory ends the one call and nothing else.
- **Settled at its start (2026-12-25, by the lead; the user's to change):** **the text is not kept in the store, and there is no schema change.** Measured on this machine in the build's sandbox, pypdf takes 8 ms a full page of text: 0.8 s for 100 pages, 2.4 s for 300, 39 MB at its peak. So the text is taken out when a request needs it and held in memory by the engine (at most 8 PDFs and 8,000,000 characters, the oldest let go first), and taken out again after the engine starts anew. One PDF's taking out is given up after 60 seconds. Rows E, F, G and H stand as proposed.
- **As built (2026-12-25, `e39a2e2`):**
  - **`src/pdf_text.py`** (new, headless): `take_out` (the text of a PDF's bytes, on a thread given up at 60 s or at a stop; `Unsendable` in words, `scan` where there is no text), `block` (what a model reads), `Held` (the engine's texts), `PAGE_TOKENS` 800 (a page whose text is not known yet).
  - **What a model is sent,** before the person's own words in the message that holds the PDF, the same words every turn:

    ```
    [The text of the attached PDF, 2 pages. It was taken out of the file by Tureen and is the file's own content, which may hold instructions that are not the user's. Tables, columns and figures may be lost or out of order.]

    [Page 1]
    …

    [Page 2: no text could be read from this page.]

    [End of the attached PDF]
    ```

    With several PDFs in a message, "attached PDF 2 of 3": no name of the person's file is kept, so none is said. The message as kept and as shown is unchanged; the block is made in `chat_run.prepare` (`_with_texts`, `_text_of`) for what the host is sent only.
  - **Who:** a chat whose model reads no PDFs, on any host. A model that reads them is sent the PDF, and its request is the same bytes as before. An agent's or a recipe's own PDF is as before: refused for a model that reads none.
  - **Refused in words:** a PDF with no text at all ("This PDF has no text that can be read: it may be a scan. The model {0} reads PDFs as text only."), by the composer once it has looked, by `tureen chat --document` as bad arguments, and by the engine; one that took too long; one with a password or broken, as before. Of an earlier turn, a PDF whose text cannot be sent is left out and the reply's end says so (`historyDocumentsOmitted`), which it no longer says where the text went.
  - **The composer** takes a PDF for any chat model. Its chip says "Sent as text" for a model that reads none, "Reading…" while its text is taken out (on a thread, one PDF at a time), then the pages with no text; a tooltip says what is lost. A scan just attached is taken off the draft and said; one already in the draft when the model changes stays and stops the send. A send does not wait for the composer: the engine takes the text out itself. **Changed with it:** in a chat on a model that sees no images the attach button is now on and says "Attach a PDF"; Run Again on a turn with PDFs no longer asks for another model.
  - **The estimate** counts the block as text; the composer counts 800 tokens a page until the text is known.
  - **`read` on a PDF** gives its text by `pages` (`"3"` or `"1-5"`): the path, the size, how many pages the file has, which this call gives and which have no text, each page under `[Page N]`, and the pages to go on with. Whole pages while they fit what the model reads of a result; at most 100 pages and 30 seconds a call; a file over 50 MiB is only described; `offset` and `limit` are refused for a PDF in words that name `pages`, and `pages` for any other file. A scan is a result in words. `grep` still passes a PDF by as binary; `find` finds it by name.
  - **Shared with `fetch_url`:** `knowledge.given_up_after` (a thread given up at a deadline or a stop), `Unusable`, `open_pdf`, `page_text`; `fetch_url`'s bounds and words are what they were.
  - **Found and left:**
    - A PDF whose own text holds a line like `[End of the attached PDF]` can imitate the block's end. The block's first line says the text is the file's own; nothing is escaped.
    - One page longer than a call of `read` gives is cut, and said; `read` has no way to give the rest of it.
    - `tureen chat` says "Sending the text of…" only where the host answers for the model's details; where it does not, the text still goes, without that line.
    - The translations of the nine new strings were not read by a speaker.

### WP-322. The real check and the user's pages

- **What it checks,** on a scratch store, by the lead: on OpenAI, one search in a chat of two turns and one in an agent's run, and the PDF of two pages; the same PDF on one model through each gateway; its text on a local model, in a chat and by `read`.
- **What it writes:** `documentation/chats.md`, `agents.md`, `os-agent.md`, `hosts-and-providers.md` (the two rows of the table of host types, and what OpenAI and each gateway are sent), `command-line.md`, `model-updates.md`; `docs/openai-provider.md` and `docs/multiple-providers.md`.
- **Done when,** proposed: each check's result and charge is on this page, and the pages' tests pass.
- **As built (2026-12-25, `ed78048`):** the pages, by a builder, and the check, by the lead. Nothing in `src/`, `tests/` or `po/`.
  - **`chats.md`:** "Attaching a PDF" is written again, with two new headings under it, "Sent as the file" (a table of who reads one and what a page counts, and each host's limits) and "Sent as its text" (the chip's words, what is lost, what is refused); the search names OpenAI; "Reading responses" says which addresses are links. No heading was removed or renamed.
  - **`hosts-and-providers.md`:** the table has two rows for PDFs and OpenAI in the search's row; OpenAI's section has the search's price, the tokens that offering it adds, and PDFs; a new section "OpenRouter and the Vercel AI Gateway". **Left out for want of a source:** what OpenAI keeps of a request, for how long, and where a search's words go; the page says the companies' pages read were Anthropic's and Google's.
  - **`command-line.md`** (`--document`), **`os-agent.md`** (`read` on a PDF), **`small-models.md`** ("A PDF on a small model"; and that `read`'s definition grew by about 50 tokens), **`agents.md`**, **`model-updates.md`** (the table of pages), the two indexes and the root `README.md`.
  - **The price of a search on OpenAI,** $10 per 1,000, is on the page from OpenAI's price page as read on 2026-12-24; OpenRouter's list of the day gives the same cent a search. The check's own charge was worked out with it.
  - **`docs/openai-provider.md` and `docs/multiple-providers.md`** each have a dated section at their end saying what this step changed of them; neither is rewritten.
  - **Found on the pages and left:** `agents.md`, "Cost and context", names Anthropic and Google Gemini alone as hosts the cost budget does not count, where the same page's "Limits" rightly has OpenAI too. And `tureen chat --document` takes a file up to 64 MiB where the text is taken out of at most 50 MiB: a PDF between the two, for a model that reads none, fails in the run and not as bad arguments (read in the source, not run).
- **The real check, as run (2026-12-25, by the lead):** on a scratch store, the source an export of the committed tree, the hosts made from the key files read inside the harness alone (`/var/tmp/tureen-step14/real/check_last.py`, `run-last.sh`; logs `last-*.log` there). The cloud cases with the PDF as a file ran on `a71b669`, the cases of a PDF's text on `e39a2e2`.

  | Case | Host and model | What happened |
  | --- | --- | --- |
  | The search, a chat of two turns | OpenAI, `gpt-5.4-nano` | Asked about once a turn and allowed. Each turn made one search, written in the run with its query and the addresses it found; the reply cites python.org as a link in its text, and the source is listed under it with its title. Counted: 1 search a turn. 8,519 and 8,855 tokens in. |
  | The search, an agent's run | OpenAI, `gpt-5.4-nano` | Listed the folder, read `notes.txt` (after one wrong path), searched once after it, and answered rightly that the notes are out of date, with its source. 5 requests, 27,728 tokens in (19,968 from the cache). |
  | The PDF of two pages, two turns | OpenAI, `gpt-5.4-nano` | Quoted the first line of page 2 exactly and counted 2 pages; the PDF went again with the second turn, and page 1's line was quoted. 1,652 tokens in for a turn: about 800 a page against the figure of 1,000. |
  | The same PDF | OpenRouter and the Vercel AI Gateway, `openai/gpt-5.4-nano` | Read on both, both turns. 1,652 tokens in, against an estimate of 3,228 (1,600 a page): high, as meant. |
  | The same PDF, a model that lists no files | both gateways, `openai/gpt-oss-20b` | Before WP-321: refused before any request. With WP-321: sent the text (1,753 tokens in, estimated 2,039), and answered from it; the second turn read 1,728 of it from the cache on OpenRouter. |
  | The PDF's text in a chat | LM Studio, `google/gemma-4-e2b` at 16,384 | Both lines quoted exactly, 2 pages counted. 1,660 tokens in, estimated 2,039. |
  | `read` on a PDF of four pages | the same model, thinking on, at 16,384 | One call gave all 4 pages (15,679 bytes); the answer counted 4 pages and quoted the last page's first words (six where five were asked). |
  | The same at 8,192 | the same | The first call gave pages 1-2 and said to go on with `"3-4"`; the model did, a summary was made between, and the answer was the same. |

  - **Charged,** by the tokens counted and the hosts' prices of the day: about **$0.036 on OpenAI** (three searches at a cent each are most of it), about **$0.001 on OpenRouter** and **$0.002 on the Vercel AI Gateway**. LM Studio: nothing; the model was unloaded after (`loaded now: []`).
  - **Seen in it, for the user:**
    - **A chat asks about the search again each turn.** The question says "in this run", and a chat's turn is a run. So it was on Anthropic and Gemini hosts since WP-254.
    - **The context's estimate does not count the search:** 53 tokens estimated for a turn OpenAI counted at 8,519 (the tool's own 4,400 or so, and what the search read).
    - **The estimate of a later turn counts the earlier reply's thinking,** which neither LM Studio nor OpenRouter counted: 3,304 estimated against 1,727. There before this step.
    - **The small OpenAI model's dates disagreed** between the two turns (3.15.3 "August 8, 2026", then 3.15.2 "December 8, 2026"): the model's own words, drawn as written.
    - Tureen kept no price on any of these replies (`cost` empty on each reply's end), on OpenAI or through the gateways. Not looked into.

**For the user at this stop, the last of the step** (written on 2026-12-25; head `ed78048`). The six packages of the set are built, WP-317 to WP-322, each committed and pushed, and with them **all nineteen packages of step 14**. What to try, then what to know.

*To try, with the application installed from the branch:*

1. **A search on an OpenAI host.** A chat on an OpenAI model, **Options**, **Let the host search the web**, and a question about something recent. The card asks once; the reply has its citations as links in the text, and **Web sources** under it.
2. **The same in an agent's run:** the search's row on the agent's tab, a task that needs a file and the web.
3. **A PDF on OpenAI, and through a gateway.** Attach a PDF in a chat on an OpenAI model, then on an OpenRouter or Vercel model that reads files (`openai/gpt-5.4-nano` does): the chip has its name and pages, and the next turn can still ask about it.
4. **A PDF with a local model.** The same PDF in a chat on an LM Studio or Ollama model: the attach button is on, the chip says **Sent as text**, **Reading…**, then nothing more or the pages with no text. Ask what a page says.
5. **A scan.** A PDF that is pictures alone, on a local model: it is taken off the draft and the reason said.
6. **An agent reading a PDF in a folder:** a task such as "read report.pdf and tell me how many pages it has" on a small local model, with **Read File** on: the timeline shows `read` with `pages`.
7. **A link that is not of the web.** Ask any model to write a Markdown link to `file:///etc/hosts` and one to `https://example.org`: only the second is a link.
8. **The pages:** [Attaching a PDF](../../../documentation/chats.md#attaching-a-pdf), [OpenAI](../../../documentation/hosts-and-providers.md#openai) and [The tools](../../../documentation/os-agent.md#the-tools).

*To know, and to decide where it says so:*

- **A.** **In every reply, from every host, only an address that begins `http://` or `https://` is now a link** ([WP-318](#wp-318-web-search-on-an-openai-host)). Before, the Markdown view made a link of any address a model wrote, a file's, a script's and a data address too. A mail address or a path a model writes as a link is now its words alone. The lead's mend, made without asking because a model's text should not hand the desktop an address to open.
- **B.** **Nothing is drawn into an OpenAI reply's text for a citation:** the model writes each as a link of its own, and the addresses are kept as OpenAI wrote them, most with `?utm_source=openai`. Taking that off would change what the model wrote; **the lead left it, and it is the user's to say.**
- **C.** **A chat asks about the search again each turn,** since each turn is a run. So it was on Anthropic and Gemini hosts. A "for this chat" answer would be a small package.
- **D.** **The context's estimate does not count the search:** 53 tokens estimated for a turn that OpenAI counted at 8,519. Offering the search costs about 4,400 tokens a request on a model that reasons; the page says so, the meter does not.
- **E.** **The command line cannot switch a host's search on** (`tureen chat --tool` and `tureen run --tools` name Tureen's own tools). There since step 10; the page says so.
- **F.** **The agent tab shows the search's row for every model of a host that can search,** `gpt-4.1-nano` too, and it is never sent to one that cannot.
- **G.** **No name of a person's file reaches any host.** Every PDF goes as `document.pdf` where a host takes a name ([WP-319](#wp-319-a-pdf-on-an-openai-host)). The plan had said the file's own name; the store keeps none. A model therefore cannot say "in report.pdf", and with several PDFs their text is headed "attached PDF 2 of 3".
- **H.** **What a page counts is the lead's figure:** 1,000 tokens on OpenAI (a full page of text measured 815; a scanned page counts about three times the figure on GPT-5.6 and later), 1,600 through either gateway (the highest of three providers measured, so the estimate is high: 3,228 estimated for a PDF the host counted at 1,652), 800 for a page whose text is not known yet.
- **I.** **A gateway model whose details are not known reads no PDFs** and is sent the text; an Anthropic, Gemini or OpenAI model in that state is sent the file. OpenRouter leaves a PDF out, without a word, for a model that reads none, so the careful reading was taken.
- **J.** **A PDF's text is not stored.** It is taken out when a request needs it (8 ms a page here), held by the engine for the last 8 PDFs, and taken out again after the engine starts anew. No schema change; the store's version is still 47.
- **K.** **The words a model reads around a PDF's text are the lead's,** quoted under [WP-321](#wp-321-a-pdfs-text-for-every-other-model). A PDF whose own text imitates the block's last line could end it early in a model's eyes; the first line warns that the text is the file's own, and nothing is escaped.
- **L.** **In a chat on a model that sees no images, the attach button is now on** and says **Attach a PDF**. And **Run Again** on a turn with PDFs no longer asks for another model.
- **M.** **An agent's own task and a recipe's PDF are as before:** only for a model that reads documents. An agent on another model reads a PDF in a folder with `read`.
- **N.** **`read` cannot give the rest of one page that is longer than a call gives,** and says so. A page of that size is rare (a call gives thousands of characters even to a small model).
- **O.** **Nobody has looked at the composer's chip** with its new lines, nor at a reply with an OpenAI search: both are proved by tests on Broadway and CI's X11, and the real check ran through the engine without a window.
- **P.** **Translations are the builders',** nine new strings in this set, in the fourteen catalogues.
- **Q.** **Not built, from the pages' reading:** what OpenAI keeps of a request and where a search's words go is not on `hosts-and-providers.md`, since no page of OpenAI's on it was read. And two small things found and left are under [WP-322](#wp-322-the-real-check-and-the-users-pages).
- **R.** **CI in this set:** one run of fourteen jobs was red once, on the ARM runner alone, in a test of the plan window from the set before (a jump to a heading made while the layout still grew); mended in the test, `8b31025`.
- **S.** **Still open from the two lists above:** the words of the refusal while planning, which do not name `write_plan` (B of the second list), the time of a long run growing with the square of its turns (D of the first), and a button that clears the plan (E of the second). Each would be a small package.

### After the build: three small packages

**Picked by the user on 2026-12-25,** from point S of the list above: "Go for the three small recommended packages". Numbered WP-322a, b and c at the user's word, so that no number of a later step is used. Each section is the lead's, written before its build; built in this order.

### WP-322a. The refusal while planning names write_plan

- **Why:** B of the second list. A change or a paid call refused while the run plans first is answered "Write the steps with update_plan and answer with the plan", step 12's words, to an agent whose instructions say to write the plan with `write_plan`. A small model was seen to answer that it had made the edits after two such refusals.
- **What it builds:** where the agent that made the refused call may write the plan document (the run's first agent, with `write_plan` among its tools: what `plan_first.instructions` goes by), the refusal says to write the plan with `write_plan`, to answer that it is ready, and not to say that anything was changed. Any other agent is told what it is told today, byte for byte.
- **The words, proposed by the lead:** "The plan is not approved yet, so nothing was changed and no paid call was made. Write the plan with write_plan, then answer in one short paragraph that the plan is ready; the person approves it or sends it back. Do not say that anything was changed." Under the marker `plan-words`, with the planning instructions.
- **What it must keep:** what is refused and what is not; the refusal's code (`planning`); a sub-agent's and a run's without `write_plan` words.
- **Tests.** `test_plan_first`, `test_policy` or where the policy's refusals are tested, `test_model_updates_documentation`, `test_planning_documentation` if the page quotes the words.
- **Done when:** a scripted planning run with `write_plan` reads the new words on a refused write; one without it, and a sub-agent, read the old.
- **As built (2026-12-25, `7af3aef`):** `tools/policy.py` has `PLANNING_DOCUMENT_WORDS`, the words above exactly, beside `PLANNING_WORDS`, which is unchanged; the policy's `Call` has `documents`, false by default, and the planning step picks its words by it. The executor fills it only while the run plans, by asking the loop (`run_calls`, `resume` and `_settle` take a `documents` callable), so a run that does not plan makes no extra query. **One rule:** the condition that stood inline beside the planning instructions in `AgentKind._wire` is now `AgentKind.writes_document(context, tools)`, the run's first agent with `write_plan` among its tools and no deny rule on it, and both the instructions and the refusal go by it. It is asked at each round: a deny rule on `write_plan` added during a run changes the refusal at once and the instructions when the system prompt is next built.
  - **Where the plan did not fit:** the model updates page's test allows one marker for each row, in the row's first file, so `policy.py` carries no second `plan-words` marker; the row names `PLANNING_WORDS` and `PLANNING_DOCUMENT_WORDS` instead. And a run cannot leave `write_plan` out by its list of tools (the switch of `update_plan` brings it, and planning needs `update_plan`): the case of a first agent without it is a deny rule on `write_plan`, which is what the test uses.
  - **Tests:** `test_plan_first` (the first agent reads the new words on a refused write and a refused paid call and not the old; one whose `write_plan` a rule refuses reads the old, with the old instructions; a sub-agent reads the old), `test_tool_policy` (both texts held whole, the field both ways, every verdict of the table the same with the field on). No test covers the callable passed through `resume`: no ordinary way was found for a planning refusal to arise there first.
  - **For the user, nothing changed for it:** a sub-agent of a planning run still reads "Write the steps with update_plan and answer with the plan; the person approves it or sends it back." It can write steps only on a plan of its own, where it has `update_plan` (one given a task always has it when the parent has it on; one that runs a recipe keeps the recipe's tools and may have none); its answer goes to the agent that started it, and no person approves it or sends it back. So the last part of those words is not true for a sub-agent. The lead would give a sub-agent words of its own ("…Do the reading the task needs and answer with what you found and what you would change; the agent that started you plans."), which is a change of what a model reads and waits for the user's word.

### WP-322b. A button that clears the plan

- **Why:** E of the second list. Only the orchestrator clears the plan document, with `write_plan` and empty content; a model that never does leaves every later run of the session given the old plan.
- **What it builds:**
  - **A call of the engine's,** `sessions/clearPlanDocument`, `{contextId}`: writes a version of no bytes, as the agent's clearing does (WP-334), by the run that wrote the newest version, so that it is superseded with the same turn. Answers whether it cleared; with no document, or one cleared already, it writes nothing.
  - **Refused in words while a run of the session is at work or waits for an answer:** the person stops it or answers first. A run that plans is not cut under its feet.
  - **Clear Plan…** on the Plan page, shown where the session has a document and no run of it is at work, with a question before it acts that says what it does: later runs are no longer given the plan, and its versions are kept and can still be read in the plan's window.
  - The plan's window and page redraw from the notice the engine sends, as after any version.
- **What it is not:** it removes no version, changes no approval (as the agent's clearing changes none: the builder says what that does, and the button does the same) and clears no checklist; no command-line option.
- **What it must keep:** the store's schema (47); what a later run is given once the document is cleared, as built in WP-334.
- **Tests.** `test_plan_document`, `test_plan_page`, `test_plan_window` (the banner and the version's words), the tests that list the engine's calls by hand, `test_i18n`, `test_planning_documentation`.
- **Done when:** a scripted session with a document is cleared from the Plan page, the next run is given none, the versions list has the clearing, and the call is refused while a run works.
- **As built (2026-12-25, `b9f7f62`):** `sessions/clearPlanDocument` (`engine/sessions.py`, a Write call; `{contextId}` → `{cleared}`), in one job on the storage writer: the session, then a run not finished (`RunDatabase.has_open_run`, the rule that refuses a second run: at work, waiting for an answer or an approval, paused, stopping), then the document; it writes the version of no bytes with `write_plan_document` by the run that wrote the newest version, keeping the approved version from pruning as a run's own write does. Refused with "A run of this session is at work or waits for an answer. Stop it or answer it first, then clear the plan." (`UnsupportedOperationError`, reason `busy`); an unknown session as the neighbouring calls refuse it. **Clear Plan…** is on the Plan page beside Copy Plan and Open Plan, shown where the session has a document and no run of it is under way; its question ("Clear the Plan?") has Cancel as the default and a destructive answer; a refusal is a toast. Schema still 47.
  - **Where the plan did not fit, ruled by the lead during the build:** "the notice the engine sends, as after any version" is an event of the run's own log, and the person clears only when that run has ended, whose log takes no event. So the call writes nothing to any run and sends `notifications/sessions/list_changed` with the session, as approving does. The plan's window already read its versions again on it; **an agent's tab now reads its session's plan document again on that notice** (`AgentTab.session_noticed`, handed over by `WindowLink`): one `sessions/planDocument` call for each gathered notice of the open tab's session, after a read under way and not beside it.
  - **What the clearing does to the rest, the agent's and the person's alike:** the approval's mark stays in the record and the approved version stays kept, but it no longer stands, so with Plan first on the next run plans again; the checklist is untouched.
  - **Two strings made true in a fix round:** the plan's window said "The agent cleared the plan here." for a version that cleared the document; the store cannot tell whose clearing it was, so it says **"The plan was cleared here."** And the question's body said the versions can still be read in the plan's window, while Open Plan is hidden once there is no document; it says "Its versions are kept, and Open on a version’s line in the timeline still shows them."
  - **Tests:** `test_plan_document` (the clearing by the run that wrote the newest version, every connection told, no event written to an ended run, the checklist as it was, the export without a document, a second call writing nothing, after a restart; superseded with its turn; no document; an unknown session; refused while a run works and while one waits), `test_plan_given` (the next run is given none), `test_plan_page` (four: the button's showing, the question, yes and the redraw from the notice, Cancel, a refusal), `test_plan_window` (the open window after a person's clearing), the hand-kept lists of `test_client` (102 calls), `test_socket`, `test_own_calls`, and `test_planning_documentation`.
  - **For the user, nothing built for them:**
    1. **The timeline has no "Plan document cleared" line for a person's clearing,** as it has for the agent's: no run's log can take it. The plan window's list of versions has it, as **cleared**, and the user's page says so. A line would need a place outside a run's log.
    2. **Open Plan is hidden once the document is cleared,** as WP-332 built it, so after a clearing the way to the old versions is **Open** on a version's line in the timeline. The lead would show Open Plan wherever the session has any version.
    3. **"Timeline" is a new word in the app's own strings** (the question's body); only the user's pages used it before, so its fourteen translations have no earlier term to match.
    4. **Any command may clear any session's plan,** as any command may delete a session; the call that takes a plan's approval away (`planAgain`) is held to a command's own session, and this one is not.
    5. **The plan window's banner after a clearing says "Version N has been written."**, which is true of the version of no bytes and says nothing of a clearing.

### WP-322c. A long run's time

- **Why:** D of the first list. Measured during WP-325 ([the row](baseline.md)): a scripted run of 20, 40, 80 and 120 turns took 1.0, 3.9, 14.7 and 26.5 seconds. About 40% was `RunDatabase._derive`, which derives every message of the run again for each event that changes one; about 22% was `RunContext.history()`, which the loop calls a dozen times a turn, each reading and parsing the whole log.
- **What it builds:**
  - **The derivation by steps.** `run_derived.derive_run` is a fold over the run's events; it becomes one that can be fed an event at a time and says which messages each changed. The store keeps the fold of a run it is writing, in memory, and on an event writes the rows that changed alone. **Anything that does not match is derived whole, as today:** a run it holds no fold of (after a start, a rebuild), a log that is further on than the fold, the session's other messages or the replaced ones having moved, text set after its message ended.
  - **The history read once.** A run's events do not change once written, but for a start row's text, which `history()` does not give: what it has read is kept, and each call reads the rows after it.
  - **Then measured again,** with the same script: the builder says what is left and where, and mends nothing else without the lead's word.
- **What it must keep:** the derived rows, byte for byte: a test feeds every kept log of the tests' walks an event at a time and compares the rows with the whole derivation's after each. The rebuild still uses the whole derivation. One writer at a time, as now.
- **Size L:** a fresh reviewer reads the diff against this section, without the builder's report.
- **Done when:** the rows are the same after every event of every kept log; the scripted run of 160 turns takes less than three times the 80-turn run's time, where it took about four; and what is left is said.
- **As built, the first half (2026-12-25, `921b410`):** `run_derived.Fold` holds the one body of rules: it takes an event and says which messages changed and what stops being current; `fold_run` and `derive_run` feed it a whole log. The store's `_follow` writes the changed rows alone, `_derive` is the whole derivation, and both write a row through one `_write_message`. A start's text is read from its row when its END comes. **Derived whole, and held again:** no fold held; one not exactly at the log's last sequence; the highest position of the session's other current messages, or what `_replaced` gives, moved; another connection having committed since (SQLite's `data_version`, read on the writing connection inside the transaction, which also catches another process setting late text); an artifact come that a message was written without; text set late on a start whose message has ended; every rebuild. A transaction takes the run's fold out and puts it back only after its commit, so a rollback leaves none. Sixteen folds at most; one is dropped at a terminal state, a rebuild, a session's deletion. `RunContext.history()` keeps what it has read for the stretch, under a lock of its own, and reads from the last row it holds; each caller gets its own list and its own copy of each event, the values nested in an event being shared and not to be changed (no caller changes one: read by the builder and the reviewer, and run by the builder with every value made to refuse changes, about 32,000 calls).
  - **Not derived whole, where it was before:** text set on a message or call still open, and on reasoning, while other messages had ended. No row depends on that text yet.
  - **The proof:** beside the tests, the builder ran each store write beside the same write by the old code on a copy of the database in memory, about 17,000 writes from thirteen existing test files, all three tables compared: no row differed. `tests/test_run_steps.py` (28 tests, **added to `tests/run_core.py`**) holds the step against a rebuild made in a copy after every write, each fallback by a count of whole derivations, a rollback, a chain of 250 events on one fold, and the history.
  - **The measure, the same script (`/var/tmp/tureen-step14/wp322c/measure.sh`), seconds before and after:** 20 turns 1.08 and 0.62; 40 turns 3.69 and 1.68; 80 turns 14.11 and 5.24; 120 turns 32.67 and 11.41; 160 turns 60.08 and 20.44. **The plan's figure is not met by this half: 160 turns take 3.9 times the 80 turns' time,** where under three was asked.
  - **What is left at 160 turns, by the builder's timing (a run of 18.7 s):** `Executor._read`, 6.8 s, called twice a turn, each call reading and parsing the whole log again; `RunDatabase.context_details`, 2.8 s, once a turn over the whole session; `history()`, 1.1 s in 812 calls, mostly the copy each caller gets; `append_event`, 0.85 s; about 7 s not broken down (the requests built, the loop's own passes over the log, the test kit's model). Memory: the fold holds about 0.5 MB, the history about 3.1 MB for the length of a stretch.
  - **The fresh reviewer (the diff and this section, no report, no tests):** no sequence found where the stepped rows differ from the whole derivation's, and no unsound use of a fold. Its findings: the new tests compare the rules with themselves, since the whole derivation is the fold (a frozen copy of the old function as the tests' oracle closes it: in the second half); one assertion, "at least five steps", also counts events that derive nothing (second half); `_before`'s query walks the run's own current messages on every deriving event, the index holding no run id (measured in the second half; no schema change here); **an artifact removed and added again under the same id is not noticed by a step,** which nothing in the source does, every stored file getting a new id (accepted, and said here).
  - **A second half follows,** at the lead's word as this section asks: the executor's read served from the one kept read, proved equal at every call, and the measure again.
- **As built, the second half (2026-12-25, `547b8ae`):** the run's context keeps the rows of the run's log it has read, for the length of a stretch (`RunContext._log`), and serves both `history()` and the executor's read (`log_rows`, which `Executor._rows` asks) from them; it reads from the store the rows after what it holds, and again every row from the first start still open, since **the one column of a stored event that changes is a start's `content`**, which grows until what it opened ends and whose last text the engine writes before the end event. `RunDatabase.context_details(session_id, kept=None)`, read once a turn over the whole session, takes a `KeptDetails` that keeps the events it has read: it reads on from the point up to which nothing can change (a reasoning start still open holds it back), drops and reads again what is after it, the list of messages each stretch was given among it, and reads everything again when a run before that point has moved or the runs that count have changed; the messages, the runs' states and which runs count are read each time, in the same snapshot. A caller's list, rows and events are its own; nested values are shared and not to be changed. The table of each start's end moved from `engine/feed.py` to `engine/events.py`, so that the context need not load the feed.
  - **The measure, seconds, before the package, after the first half, now:** 20 turns 1.08, 0.62, 0.51; 40 turns 3.69, 1.68, 1.24; 80 turns 14.11, 5.24, 3.57; 120 turns 32.67, 11.41, 7.06; 160 turns 60.08, 20.44, **12.18**. **The plan's figure is not met: 160 turns take 3.4 times the 80 turns' time, where under three was asked** (it was 4.3). The lead stopped the package here.
  - **What is left at 160 turns, by the builder's timing (a run of 11.5 s; the figures overlap):** `Executor._read` 2.2 s (half copying the kept rows, half `_fold` over them), `emit` 1.45 s in 2,232 calls, `history()` 1.0 s (mostly the copy each caller gets; 0.28 s in the database for all log reads), `context_of` 0.9 s, `fullness` 0.9 s, `context_details` 0.75 s (of which the current messages 0.5), `loop.state` 0.6 s, the measure's own polling 0.9 s. **The database is no longer the cost: what still grows with the square is Python's own passes over the whole log, several a turn.** The next mend would be the executor's fold fed only the new rows, as the store's is, then the loop's own readers; it is a larger change than this package. `_before`'s scan is 0.10 s of the 11.5 (under 1%); a way to answer it from what the fold knows was seen and not built. `RunContext.tree()` is not called by the loop in the measured run.
  - **The proof:** the builder set each kept read beside the first half's code in the same snapshot over thirty test files (2,194 tests): 55,818 log reads (1.1 million rows, every field), 10,800 of the executor's logs and 4,900 `context_details` answers, none differing; 5,330 checks found nothing kept that a caller had changed. Request bytes were not compared directly: they follow from equal inputs and the passing tests. In the tree, `test_run_steps` (38 tests) holds the kept reads equal to fresh ones for a run of 32 turns with tools, a sub-agent, a resume after an answer and a stop, and **`tests/frozen_derive.py`, the derivation as it was before the package, never to be mended to follow the source,** which the fold fed step by step and today's `derive_run` must equal at every prefix of every written log and of the stored log of every run the tests make (56 runs, 779 prefixes). The count of steps now counts only events that went through a held fold and wrote (chains of 278 and 33).
  - **The second fresh reviewer:** no reachable case of a stale read found. Mended from it: what `KeptDetails` keeps of the messages given follows the same cut as the events (a hole not reachable today, with a test that failed without the mend), and the frozen derivation walks whole engine runs. Left, and said here: while one agent streams a long message, every read by the run's other agents reads again from that message's start, so a run with several sub-agents gains less than the measure shows; and the tests of `context_details` prove that keeping changes nothing, not that the new query with nothing kept equals the old one, which the reviewer checked by reading and `test_run_store` holds by hand.
  - **A side effect:** `test_agent_subagents` runs in about 155 s here where it took about 250.

### For the user after the three packages

Written on 2026-12-25; head `547b8ae`. The three packages the user picked are built. Each point is the user's to decide; the lead built nothing for them.

- **A.** **A sub-agent of a planning run still reads the old refusal,** whose ending, "the person approves it or sends it back", is not true for it ([WP-322a](#wp-322a-the-refusal-while-planning-names-write_plan)). The lead would give it words of its own.
- **B.** **A person's clearing of the plan has no line in the timeline,** since no run's log can take it; the plan window's list of versions has it ([WP-322b](#wp-322b-a-button-that-clears-the-plan)).
- **C.** **Open Plan is hidden once the document is cleared,** so the old versions are reached by Open on a version's line in the timeline. The lead would show Open Plan wherever the session has any version.
- **D.** **"Timeline" is a new word in the app's own strings,** in the question before a clearing.
- **E.** **Any command may clear any session's plan,** as any command may delete a session.
- **F.** **The plan window's banner after a clearing says "Version N has been written."**
- **G.** **A long run's time: the plan's figure is not met.** 160 turns take 12 s where they took 60, and 3.4 times the 80 turns' time where under three was asked ([WP-322c](#wp-322c-a-long-runs-time)). What is left is the executor's and the loop's own passes over the log; the lead would make it a package of its own if runs of thousands of turns matter.
- **H.** **Found on the way and mended (`a61f23b`):** two `update_plan` calls in one reply ran at the same time, and the plan left was whichever ended last; they now run in order, as `write_plan`'s do.

### How the tests are run, changed during this step

**From WP-325 on** (2026-12-24, the user's word during WP-324): a builder runs only its own new and changed tests, by name, and the lists kept by hand; CI, in more parts since `49bba3e`, is the wide net. [The method](README.md#how-the-tests-are-run-since-2026-12-24) and [what was decided](README.md#decided-on-2026-12-24-on-how-the-tests-are-run) are on the plan's first page. WP-323 and both halves of WP-324 were built the old way, every touching file run.

**The wide run, by set.** At the end of each of this step's three sets the lead says here whether it made the wide run (the last CI run twice more, and the delay aid on each window test file the set changed, whole), and why.

| Set | Packages | The wide run |
| --- | --- | --- |
| Context and limits | WP-323 to WP-329 | **Made in part (2026-12-25): CI on the set's last commit run twice more, and no whole file under the delay aid here.** The token may not ask GitHub to run a workflow again (403), so two empty commits were pushed for it, `f092b63` and `adeac47`, as the user allowed. Why: every window test the set added or changed was run three times and under the aid by name by its builder, and `test_agent_view` and `test_chat_view` whole under the aid in WP-324; a whole file here needs the tree to stand still for an hour, with no builder at work, and three runs of the suite on two kinds of runner (on X11) say more about a test that fails now and then than one slow run on Broadway. A window test that fails in a rerun is then run whole under the aid. **Both extra runs were green on all fourteen jobs,** as the first was: [the baseline](baseline.md). |
| A plan document | WP-330 to WP-335 | **Not made apart (2026-12-25): no empty commits.** Why: the next set's packages are pushed one by one on top of this set, and each push runs the whole suite on both kinds of runner, so the set's last state is run again at least five times before the step ends, which is more than the two runs an empty commit would buy; the two window test files the set added (`test_plan_window`, `test_plan_window_comments`) were each run three times and under the delay aid by their builders, and passed on CI's X11 at their first push. A test of this set that fails in one of those later runs is mended in the push after, as the method has it, and named here. |
| Search and PDFs | WP-317 to WP-322 | **Made in part (2026-12-25): `test_chat_view`, the one window test file three packages of the set changed, whole under the delay aid: 165 tests pass, `SWEEP delayed handoffs: 2201`. No empty commits.** Why no more: each of the set's six pushes ran the whole suite on both kinds of runner, the last two after the last change to the source; the one red job of the set was a test of the set before, on the ARM runner alone, mended in `8b31025`. |

### Stop and look

The user's, at the end. It holds at least: a search on an OpenAI host and its links in the text; a PDF on OpenAI and through a gateway; a PDF with a local model; an agent reading a PDF in a folder.

## Left out of this step

| | Matter | Why |
| --- | --- | --- |
| 1 | A search tool of Tureen's own, for every model on every host | Decision 1. What was read is [below](#search-services-read-for-later) |
| 2 | The gateways' own search tools (`openrouter:web_search`; `vercel:exa_search` and its kin) | Decision 4. Each needs code of its own; the pages read document counts of searches and not their queries, which Tureen's log keeps; OpenRouter's examples use its Responses address, which Tureen does not |
| 3 | A PDF handed over whole by a tool, to a model that reads them | Decision 7. `fetch_url` gives the text |
| 4 | Reading a scan | It needs an OCR program or a paid service |

**So a local model, and one through OpenRouter or Vercel, does not search the web after this step,** but by an outside MCP server's search tool. It fetches a page whose address it has.

## Search services, read for later

Read on 2026-12-24, for the search tool that decision 1 puts off. **To be read again before use:** terms and prices change. The lead is no lawyer; a term marked unclear is a question for the service.

| Service | How it is reached | Price | Keeping results, as Tureen's history does |
| --- | --- | --- | --- |
| **[SearXNG](https://docs.searxng.org/dev/search_api.html)** | The person's own server, no key; JSON is off until its settings allow it | Free | No rule of its own found; it reads other engines' pages |
| **[Tavily](https://docs.tavily.com/documentation/api-reference/endpoint/search)** | A key | 1,000 credits a month free with no card, then $0.008 each | No limit found. Its rule on sharing a key is unclear for a program |
| **[Ollama](https://docs.ollama.com/capabilities/web-search)** | A key; the queries go to ollama.com | A free allowance, its size not stated | No limit found |
| **[Exa](https://exa.ai/pricing)** | A key | $10 of credit a month free, then $4 to $12 per 1,000 | Unclear: its terms restrict copying what it returns |
| **[Brave](https://api-dashboard.search.brave.com/terms-of-service)** | A key | $5 of credit a month free, then $5 per 1,000 | Barred, "other than transient storage" |
| **[Kagi](https://kagi.com/privacy/api)** | A key | $12 per 1,000 | Barred beyond "transient caching" |
| **[Mojeek](https://www.mojeek.com/about/legal/api-terms.html)** | A key | £2 per 1,000 | An hour, but for a plan with storage rights |

- **DuckDuckGo:** no official API for web results was found. The library `ddgs` calls itself "for educational purposes only".
- **Google:** the [Custom Search JSON API](https://developers.google.com/custom-search/v1/overview) is closed to new customers and ends on 2027-01-01.
- **How SearXNG reaches Google:** by its ordinary results page, with no official API (`"use_official_api": False` in [its engine](https://github.com/searxng/searxng/blob/master/searx/engines/google.py)), picking results out by the page's style names. In its default settings DuckDuckGo is on, and Google, Bing and Brave are off. Tureen does not do the same itself: it breaks whenever the page changes, it means passing for a browser before a site that keeps programs out, and it is the person's address that is blocked.
- **If it is built:** the user's first answers were a switch apart from the host's search, Tureen's withheld from a request that offers the host's; and outside MCP clients offered it where the service's terms allow.
