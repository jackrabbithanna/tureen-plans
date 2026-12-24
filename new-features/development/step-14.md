# Step 14: context and limits, web search on OpenAI hosts, and PDFs on more hosts

Written on 2026-12-24. This page cuts step 14 of the [development plan](README.md) into packages, from WP-317 on. **Thirteen packages: WP-317 to WP-322, and a second set, WP-323 to WP-329, which is built first.** The user asked for it on 2026-12-24, the day step 13 was merged, beginning from row E4 of the [package proposals](package-proposals.md): "A PDF and web search where they are not yet". The lead read the source and the hosts' pages the same day, and the user [decided seven points](#decided-on-2026-12-24). The second set was asked for the same day, from row B13: a context size the person gives, every limit looked at again, and [eight points decided](#context-and-limits-decided-on-2026-12-24). **Nothing is built.** More packages may be added as the user describes them.

| Part | What it holds |
| --- | --- |
| [What step 14 is](#what-step-14-is) | The step, in eight lines |
| [What the source has today](#what-the-source-has-today) | Which models fetch, search and read a PDF, and what the packages rest on |
| [What the hosts' pages say](#what-the-hosts-pages-say) | OpenAI's search and PDF input; a PDF through OpenRouter and Vercel; what no page settles |
| [Decided on 2026-12-24](#decided-on-2026-12-24) | The user's points |
| [Proposed by the lead and not asked](#proposed-by-the-lead-and-not-asked) | Defaults and names the user has not decided |
| [Context and limits: what the source has](#context-and-limits-what-the-source-has) | An unknown context, a refusal as too long, each limit and where it is kept |
| [Context and limits: decided on 2026-12-24](#context-and-limits-decided-on-2026-12-24) | The user's points on the second set |
| [The packages](#the-packages) | WP-317 to WP-329 |
| [Left out of this step](#left-out-of-this-step) | What was weighed and is not built |
| [Search services, read for later](#search-services-read-for-later) | What a search tool of Tureen's own could use, kept for another step |

---

## What step 14 is

- **A model's context is known, given or assumed,** so that the checks, shares and summaries hold on every host.
- **The limits suit larger models to begin with,** can be set or taken away, and are in one place.
- **A small local model has an agent and a page of its own.**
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

**Proposed by the lead and shown to the user, with no word against:** the new defaults (turns 50, tool calls 100, calls at once 4, chat tool rounds 20); Unlimited for chat tool rounds too; the list of fixed limits that become settings.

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

**Order.** WP-323 to WP-329 in their numbers, then the rest. A PDF's text (WP-321) needs a context that is known. **Of search and PDFs** WP-317 is first. WP-318 and WP-319 both change `openai_platform.py` and are built one after the other. WP-320 and WP-321 both change what a chat's attachment becomes, and follow in that order. WP-322 last.

**Safety, for every package.** [Step 10's rules](step-10.md#the-packages), whole: never Tureen's real data folder, database or keyring; a scripted model throughout, a real one only at WP-317, WP-322 and WP-329; a builder runs the test files it touched, headless, and the whole suite runs in CI; a new or changed string is translated in all 14 catalogues. A real request uses the cheapest model that shows the point, and what it was charged is reported.

### WP-323. A context size the person gives

- **What it builds:** a key `context_size` in `model_settings`; a row **Context Size (tokens)** on a chat model's page, empty for what the host says, showing that figure where there is one; the same from the command line; `agent.context.window` told of it, so that every check, warning, share, cap and summary follows, in a chat and in an agent's run, a sub-agent's by its own model.
- **On Ollama** it is sent as `num_ctx`, so it is the real size. A chat's own option wins over it.
- **Elsewhere** it only tells Tureen. **It never raises a size the host reports as loaded;** a smaller one holds.
- **What it is not:** no loading of a model at a size on LM Studio (row E1 of the [proposals](package-proposals.md)). No other limit is kept by model (point 10).
- **What it must keep:** a model with no size given behaves as before; the size is the person's, never written by a run; a change reaches the next request and no result already given.
- **To settle at its start:** the command's form; whether a settings file should carry `model_settings`, which it does not today.
- **Tests.** `test_agent_context` or where `window` is tested, `test_chat_run`, `test_agent_loop`, `test_agent_subagents`, the Model Manager's, the lists of calls and commands, `test_i18n`.
- **Done when,** proposed: on a scripted server that reports nothing, a size of 32,768 gives a warning at the share, a summary before the request is refused, and results of 4,096 tokens; the same size on a scripted Ollama is in the request; a size over the reported one changes nothing.

### WP-324. An unknown context, and a refusal to act on

- **What it builds, the size assumed:** one setting, 128,000 tokens to begin with, used where neither the host nor the person says. It takes the place of the fixed figures for an unknown context.
- **Not on Ollama,** which cuts a long request without a word: there the size stays unknown until the model is loaded, as today.
- **What it builds, the refusal:** where a server refuses a request as too long, a notice in the timeline with **the server's own words, the size Tureen went by and where it came from** (the host's, the person's, assumed), and a button, **Set Context Size…**, that opens that model's row. In an agent's run the summary and the second try go on as today, and the notice stays. In a chat the turn fails with the notice, and Run Again uses the new size. A command prints the same and names the command that sets it.
- **Where the server's words name its limit,** the notice offers that number in the row, never sets it. **Proposed.**
- **What it must keep:** a size assumed is never shown as one the host gave; a server's words are shown as plain text, cut to a length; a refusal for another reason has no such notice.
- **Tests.** Where `too_long` is tested, `test_agent_summary`, `test_chat_run`, `test_timeline`, `test_agent_view`, `test_chat_view`, `test_i18n`, and the documentation tests that hold 4,096 to the pages.
- **Done when,** proposed: a scripted server of 8,192 tokens refuses a run's request; the person sees why, sets the size from the notice, and the next run is summarised before it is refused; the same in a chat by Run Again.

### WP-325. Unlimited turns and tool calls

- **What it builds:** `limits.max_turns`, `limits.max_tool_calls` and `limits.chat_tool_rounds` may be empty, meaning no limit, as `limits.cost_budget` is; an **Unlimited** choice on their rows in Preferences, a session, a saved agent, the MCP Clients page (point 14) and the command line.
- **0 stays "no tool call".** It never comes to mean unlimited.
- **A warning beside Unlimited** where neither a cost budget nor a time limit is set (point 13). It says too that a budget counts nothing on a host that gives no price.
- **What it must keep:** a recipe, and an agent from elsewhere, may only lower a limit, so neither may bring Unlimited where the setting is a number; the stuck rules hold whatever the limits; a sub-agent's turns follow the setting, and one with no limit still ends with its parent; the host's search keeps its number for one request; the status shows a count with no "of".
- **Reads.** `src/tools/policy.py:333` to `:360`, `src/tools/executor.py:1475`, `src/cli/run.py`, `src/agent/saved.py`, `src/widgets/recipe_dialogs.py`, `src/preferences.py`.
- **Tests.** The policy's, `test_tool_executor`, `test_agent_loop`, `test_agent_subagents`, `test_recipe_run`, `test_mcp_server`, the settings', `test_i18n`.
- **Done when,** proposed: a scripted run with no limits passes 200 turns and 500 calls unasked, and ends by its answer; one that repeats itself is stopped; an outside client with no limit is not asked at the 51st call; an imported recipe that says unlimited is refused in words.

### WP-326. Fixed limits that become settings

- **What it builds:** a setting for each row of [the second table](#context-and-limits-what-the-source-has): its default today's figure, its bounds, and one function that reads it.
- **What stays fixed:** what guards the computer or a protocol, and is no matter of a model's size: downloads, the time to parse a page, an archive's size, the sandbox, frames of the engine's protocol, a plan's 50 steps. The [settings inventory](../settings-inventory.md#not-settings) is brought up to date with the difference.
- **What it must keep:** each figure at its default gives the bytes it gave; no combination can send a request with no room for a reply; the search's number for one request stays one for a whole run (WP-254).
- **To settle at its start:** each setting's name, bounds and words, put to the user as a table.
- **Done when,** proposed: a table of each setting at its least, default and most passes on the functions that read them.

### WP-327. Defaults for larger models

- **What it builds:** turns 50, tool calls 100 (an outside client's stay 50), calls at once 4, chat tool rounds 20. The shares of the context stay: they grow with the model.
- **What it must keep:** a value the person set is not changed; a recipe or a saved agent that names a limit keeps it. An unset value takes the new default, which the page on [upgrades](../../../documentation/data-and-upgrades.md) and the release text say, since a run may now spend more before it asks.
- **Tests.** Every test and page that holds 12, 20, 2 or 8 by hand.

### WP-328. One place for the limits

- **What it builds:** Limits in Preferences in five groups, Run, Replies, Tool Results, Skills, Summaries, each row with its default said and a way back to it; the same limits on the agent tab for one session, `skills.list_share` among them, so that a saved agent carries them all.
- **What it is not:** no profile or preset that switches many at once: that is a saved agent's work (point 10).
- **What it must keep:** the page at its narrowest width; a session's value shown as its own and not the global one; what an outside client may do stays on its own page.
- **To settle at its start:** where they go on the tab, whose Asking page holds three of them today. The lead puts a drawing to the user.

### WP-329. Small local models

- **What it measures first:** runs on LM Studio's small model at contexts of about 8,000, 16,000 and 32,000 tokens: what the instructions and the tools' definitions take, which tools it calls rightly, where it fails.
- **What it builds, an agent:** **Small Model**, listed after **Agent**, built in and not editable, a copy of it saved as any other: few tools, short instructions, lower limits, no sub-agents, no plan first. Its settings are what was measured.
- **What it builds, a page:** `documentation/small-models.md`: setting the context on Ollama, LM Studio and a plain server; a table of settings for each of the three sizes; which tools to switch off, and what each costs in tokens; how to keep it as a saved agent; what a small model does badly whatever is set.
- **What it must keep:** a saved agent of the person's named Small Model is not replaced or hidden; a recipe and `tureen run --agent` find the built-in by its English name too.
- **Done when,** proposed: with the agent chosen, the small model finishes a task of reading and answering about a folder at 8,000 tokens; a test holds the page's figures to the source.

**Stop and look: context and limits.** The user's, after WP-329. It holds at least: a size given to a model on a server that reports none; a refusal and its button; a run with Unlimited; the groups in Preferences and on the tab; the Small Model agent on a local model.

### WP-317. OpenAI's search, and a PDF on three hosts, measured

- **What it builds:** nothing in `src/`. Scripts and kept replies in `experiments/wp317/`, as [WP-242](step-10.md#wp-242-the-two-apis-measured) did, with no key, request id or account in them; a results page; fixtures for the later packages' tests.
- **What it measures:** the list under [What the hosts' pages say](#what-the-hosts-pages-say). Of the search: one request alone, one beside function tools, one a model and effort; the next turn with the search's items sent back, left out, and with the reasoning alone; `max_tool_calls` at 1. Of a PDF: `tests/pdf_kit.py`'s two pages on each host, streamed.
- **What it must keep:** a request only where a point needs one. The lead states the expected cost before the first.
- **Done when,** proposed: each open point has an answer with its kept reply, and any answer that changes a decision above has been put to the user.

### WP-318. Web search on an OpenAI host

- **What it builds:** `web_search` in the type's capabilities and in each model's details, by WP-317's table; the entry translated to OpenAI's tool, with `max_tool_calls` the same for a whole run; the searches, sources and count read from the stream; what the next turn needs carried by [WP-243](step-10.md#wp-243-reasoning-carried-between-turns)'s mechanism; **citations as links in the text** (point 3), and the sources under the reply as now.
- **What it is not:** no new switch, question or tool. The chat's switch, the agent's tool, the permit and the count are WP-254's.
- **What it must keep:** a request with no search is the same bytes as before; an address that is not http or https is never a link; a citation inside code or an equation breaks neither; the reply's kept text stays as the model wrote it, so that a copy, an export and the next turn are not changed by the links; Anthropic's and Gemini's replies look as they did.
- **To settle at its start:** how a citation is drawn (the lead proposes a small numbered link that matches the list under the reply), and whether Anthropic's citations are drawn so too, which the shared code would allow.
- **Reads.** `src/providers/openai_platform.py`, `base.py`, `anthropic.py`; `src/tools/host_search.py`; `src/chat_run.py`; `src/widgets/timeline.py` and what draws a reply's Markdown.
- **Tests.** `test_host_search`, `test_openai_platform`, `test_chat_view`, `test_model_updates_documentation` (the new table needs its row in `documentation/model-updates.md`), `test_i18n`.
- **Done when,** proposed: a scripted OpenAI host that searches is asked about once, counted, and withheld when the count is spent; citations at the start, the end and across a chunk's edge are links to the right address; an MCP client's request never has the search; a model that cannot is never sent it.

### WP-319. A PDF on an OpenAI host

- **What it builds:** `documents` for the chat models that take images; the `input_file` part before the message's text; `page_tokens` by WP-317's figure; the 50 MB limit checked before sending, in words.
- **What it is not:** no Files API and no `file_id`: nothing is stored with OpenAI.
- **What it must keep:** `store: false`; a conversation without a PDF sends the same bytes; a file's name reaches OpenAI only as the person's file is named, and the user's page says so.
- **Tests.** `test_documents`, `test_openai_platform`, `test_model_updates_documentation`.
- **Done when,** proposed: a scripted chat sends a PDF, and again with the next turn; a change to a model that takes none leaves it out and says so; over the limit is refused before a request; the estimate counts its pages.

### WP-320. A PDF through the gateways

- **What it builds:** the `file` part in `wire_messages`, used only by a type whose capabilities say `documents`; who reads one, from OpenRouter's `input_modalities` and Vercel's `file-input` tag; OpenRouter's engine `native` (row D above).
- **What it is not:** none of OpenRouter's parsers, free or paid. A model that reads no files has WP-321's text.
- **What it must keep:** every other OpenAI-shaped server (LM Studio, a plain server, Inference Manager) sends what it sent; OpenRouter's `provider.require_parameters` stays.
- **Open:** a limit of size or pages is stated by neither gateway. **Proposed:** none is made up; the gateway's refusal is shown in its own words.
- **Tests.** `test_openrouter`, `test_vercel`, `test_openai`, `test_documents`.
- **Done when,** proposed: on a scripted gateway a model that lists files is sent the PDF and the engine, one that does not is never sent a `file` part, and a model whose list says nothing is taken as reading none.

### WP-321. A PDF's text for every other model

- **What it builds, in a chat:** a PDF attached for a model that reads none goes as its text, taken out by `knowledge.extract_document`, on a worker; the composer takes it and its chip says that the text goes; the reply's end no longer says that earlier PDFs were left out where their text was sent; `tureen chat --document` does the same.
- **In an agent's run:** `read` gives a PDF's text, with a `pages` argument, and says how many pages there are, which have no text, and where to go on.
- **What it is not:** no reading of a scan (OCR), and no picture of a page. Tables, columns and figures are lost or out of order, and the user's page says so.
- **What it must keep:** a model that reads PDFs is sent the PDF, never the text; the text is marked as the file's own, which may hold instructions that are not the user's; pypdf's work is bounded in pages, time and memory, off the window's main loop and off the engine's; a PDF with a password is refused as now; `read`'s rules on folders and secret files are unchanged.
- **To settle at its start:** whether the text is kept with the artifact, so that a later turn does not take it out again (a schema change), or taken out each time and held in memory. The lead measures how long a PDF of 100 pages takes first.
- **Tests.** `test_documents`, `test_os_read`, `test_result_fits`, `test_cli_chat`, `test_chat_run`, `test_i18n`; if the schema changes, the tests that list tables by hand.
- **Done when,** proposed: a scripted local model answers from a PDF's text in a chat, and again the next turn; a scan is refused in words; a scripted agent reads a PDF of many pages in a folder to its end by ranges; a PDF made to exhaust memory ends the one call and nothing else.

### WP-322. The real check and the user's pages

- **What it checks,** on a scratch store, by the lead: on OpenAI, one search in a chat of two turns and one in an agent's run, and the PDF of two pages; the same PDF on one model through each gateway; its text on a local model, in a chat and by `read`.
- **What it writes:** `documentation/chats.md`, `agents.md`, `os-agent.md`, `hosts-and-providers.md` (the two rows of the table of host types, and what OpenAI and each gateway are sent), `command-line.md`, `model-updates.md`; `docs/openai-provider.md` and `docs/multiple-providers.md`.
- **Done when,** proposed: each check's result and charge is on this page, and the pages' tests pass.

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
