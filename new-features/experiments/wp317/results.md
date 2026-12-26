# WP-317. OpenAI's search, and a PDF on three hosts, measured

Measured on 2026-12-25 by the lead, from this folder, on [WP-242's harness](../wp242/probe.py) (Tureen's own `Transport`, loaded by path on the host's Python). Every request and reply is kept in `out/` with no key, request id, organisation or account in it. Nothing sent names a person or a project: the prompts are in the scripts, and the PDFs are the tests' two pages (`tests/pdf_kit.py`) and pages made by hand here.

- **OpenAI:** 27 kept replies, on `gpt-5.4-nano` but for one search on `gpt-4.1-mini` and three PDFs on `gpt-6-luna`; 13 searches charged. About 750 calls of the count call, which generates nothing and is not charged.
- **OpenRouter and the Vercel AI Gateway:** four and five requests, and each one's public list of models.
- **What it cost,** by `spent.py`: **$0.17 on OpenAI** (13 searches at 1 cent, 152,000 tokens read on the nano model), **under a tenth of a cent on each gateway.**

The scripts: `kit.py` (the harness), `s1.py` to `s6.py` (the search), `p1.py` to `p4.py` (a PDF), `spent.py` (the totals). The kept streams are the fixtures for WP-318 to WP-320.

## What changes a decision

Each goes to the user at its package's start. Each is set out again below.

1. **The search tool costs about 4,400 input tokens in every request that has it, searched or not** (4,436 on every model from `gpt-5` on; 294 on `gpt-4.1` and `gpt-4o`). After the first request they are read from the cache. An agent's run with the search on pays it on each turn. *For WP-318 and the user's page.*
2. **Every chat model takes the search but `gpt-4.1-nano`, and every effort but `minimal`.** So row B of the step's proposals holds as written, and is small: the switch is hidden for one model, and a request is refused in words for `minimal`, which only `gpt-5`, `gpt-5-mini` and `gpt-5-nano` have, and which Tureen sends them when thinking is off. *For WP-318.* **Corrected on 2026-12-25, by WP-318's builder from the source:** Tureen never sends `minimal`; it refuses thinking off for those three models. So no effort is refused, and of row B only the table of one model was built.
3. **The count call tells all of it, and is free.** `POST /v1/responses/input_tokens` takes a request's `model`, `input`, `tools` and `reasoning`, answers with the input tokens the request would use, exact to the token, and refuses what a real request refuses, in the same words. *For a later step: Tureen's estimate on an OpenAI host could ask it.*
4. **An opened page is not charged, and the reply says how many searches were.** The last event's `response.tool_usage.web_search.num_requests` counted 2 for a reply of two searches and one `open_page`. So row A holds: a page the model opens is a step in the log, and not counted. *For WP-318: the count is that figure.*
5. **Nothing has to go back with the next turn, and what does go back is not read.** A turn after a search was taken with every item, without the search's items, without the reasoning, and with the message alone. The search's items cost 91 tokens when sent, the reasoning of a turn that ended none. *For WP-318: the lead proposes to carry what is carried today, the reasoning, and to leave the search's items out.*
6. **What a search found is lost when a function is called in the same turn, and the model searches again.** Four times of four, with every item sent back, and with the search's `results` asked for (`include: ["web_search_call.results"]`, 18 KB) and sent back too: the second request searched again, for another cent. With nothing stored at OpenAI there is no way round it. Tureen's count of a run's searches is what bounds it. *For WP-318 and the user's page: in an agent's run a search may be made again after each tool call, until the run's searches are spent.*
7. **The model already writes each citation as a link.** In all 15 citations kept, the annotation's `start_index` and `end_index` span a Markdown link in parentheses that the text itself holds, such as `([python.org](https://www.python.org/downloads/release/python-3153/))`, to the annotation's own address. Tureen's replies draw Markdown, so the link is there with no change to the text. *For WP-318's "how a citation is drawn": the lead proposes that nothing is drawn into the text, which then stays as the model wrote it for a copy, an export and the next turn; the annotations give the list under the reply its titles.*
8. **OpenAI adds `?utm_source=openai` to most cited addresses,** in the text and in the annotation alike (12 of 15). *For the user: left as written, or taken off in the list under the reply.*
9. **A page of a PDF is charged as its text, and a page that is a picture as an image.** A full page of text counted its text's tokens and about 13 more (815 for a page of 801). A page with no text, as a scan is, counted 956 tokens at `detail` `low` and 2,878 at `high` (1,280 and 3,872 on `gpt-4.1-mini`). With `detail` left out it is `low` before GPT-5.6 and `high` from it on, as the guide says. *For WP-319's `page_tokens`: the lead proposes 1,000, a full page of text with room; a scan of many pages on a newer model then counts three times its estimate, which the page says.*
10. **OpenRouter with the engine `native` does not refuse a model that reads no files: it leaves the PDF out and says nothing.** `openai/gpt-oss-20b` answered with a colour and a volume it made up, from 88 tokens, and nothing was charged for reading. So row D is right that it is never a charge, and wrong that it is an error. *For WP-320: Tureen's own check is the only guard, as its "what it must keep" already has it.*
11. **Vercel refuses such a model with HTTP 400,** in words that differ by the model's provider: `'Non-image file content parts' functionality not supported.` for one, `Bad Request` alone for another. *For WP-320: the words shown are the gateway's, and may say little.*
12. **`gpt-4.1-nano` is gone** (a request: 404, "has been deprecated"), and `o3` does not exist for this account; `gpt-5`, `gpt-5-mini`, `gpt-5-nano`, `gpt-5-pro` and `gpt-5.3-codex` still answer but are no longer listed. Tureen's tables name them all. *Not this step's: for `documentation/model-updates.md`'s next reading.*

## The search

### Who takes it

`out/search-table.json` (the 32 chat models the list gives that are not dated snapshots) and `out/search-table-unlisted.json` (seven more that Tureen's table names), each at no effort and at each of `none`, `minimal`, `low`, `medium`, `high`, `xhigh`, `max`, with the tool and without, by the count call (`s3.py`, `s3b.py`). Two real requests agreed with it (`s2.py`).

- **Taken at every effort the model itself takes:** all 32 listed, and `gpt-5`, `gpt-5-mini`, `gpt-5-nano`, `gpt-5-pro`, `gpt-5.3-codex`.
- **Refused:** `gpt-4.1-nano` ("Tool 'web_search_preview' is not supported with gpt-4.1-nano."); and the effort `minimal` on any model ("The following tools cannot be used with reasoning.effort 'minimal': web_search.").
- **What the tool adds to the input,** searched or not: 4,436 tokens; 5,251 on the six `-healthcare` models; 2,768 on `gpt-5.3-codex`; 294 on `gpt-4.1`, `gpt-4.1-mini`, `gpt-4o`, `gpt-4o-mini`.

### One search

`{"type": "web_search"}` among `tools`, `store: false`, streamed, `include: ["web_search_call.action.sources", "reasoning.encrypted_content"]` (`s4.py alone`; `out/openai-search-alone-gpt-5.4-nano-low.json`).

- **The items, in order:** `reasoning`, `web_search_call`, `reasoning`, `web_search_call`, `reasoning`, `message`. On `gpt-4.1-mini`, which does not reason: `web_search_call`, `message`. At effort `none` on the nano model: the same two.
- **A search's item:** `{id: "ws_…", type: "web_search_call", status: "completed", action: {type: "search", query, queries: […], sources: [{type: "url", url}, …]}}`, 12 to 21 sources. An opened page's: `action: {type: "open_page", url}`. No `find_in_page` was seen.
- **The stream's events for one:** `response.output_item.added` (the item, `in_progress`), `response.web_search_call.in_progress`, `response.web_search_call.searching`, `response.web_search_call.completed`, `response.output_item.done` (the item, `completed`, with its action). A citation comes as `response.output_text.annotation.added`, and again in the message's `content[].annotations` when the item is done.
- **A citation:** `{type: "url_citation", start_index, end_index, url, title}`, the indexes counted in the text's characters.
- **The usage** has no word of the search. The last event's `response.tool_usage` has `web_search: {num_requests: N}`.
- **What it read:** the request used 12,840 input tokens where the same without a search used 4,448.
- **The response echoes the tool as it was run:** `search_context_size: "medium"`, `user_location: {type: "approximate", country: "US"}`. Tureen sent neither; OpenAI assumed the country.

### Beside function tools, and the turn after

- **A search and a function tool in one request** are taken (`s4.py beside`). The model called the function first and searched in the request after.
- **The turn after a search that ended** (`s4.py next`): taken four ways. Input tokens: 4,636 with every item, 4,545 without the search's two, 4,636 without the reasoning, 4,545 with the message alone. No search was made again: the answer was in the message.
- **A search and then a function call in one reply** (`s5.py`): `reasoning`, `web_search_call`, `function_call`. The function's result sent back with every item, without the search's, and with the call alone: all taken, **and each searched again.** Without the search's items the model also called the function a second time.
- **`include: ["web_search_call.results"]`** (`s6.py`) is taken, and the search's item then has `results`, 18,423 characters for one search. Sent back with the function's result, it changed nothing: 8,707 input tokens against 8,812 without it, and another search.

### A limit

`max_tool_calls: 1` beside `tools`, on a task that invites several searches (`s4.py capped`): the first search completed; a second item began and was left at `status: "searching"`, with no sources; the reply ended `completed` with its answer, and `num_requests` was 1. The same task with no limit made two searches and opened one page: `num_requests` 2.

## A PDF on OpenAI

A part `{"type": "input_file", "filename", "file_data": "data:application/pdf;base64,…"}` before the text, streamed, `store: false` (`p1.py`, `p2.py`, `p4.py`).

- **The tests' two pages** (a line of text each): read rightly by `gpt-5.4-nano`, `gpt-6-luna` and `gpt-4.1-mini`. 76 input tokens, where the question alone is 27; 81 from GPT-5.6 on. The count call gave the same figures.
- **Full pages of text** (45 lines of about 85 characters; `out/dense-1.pdf`, `-2`, `-4`), by the count call:

  | | The text as text | The PDF | A page more than its text |
  | --- | --- | --- | --- |
  | 1 page | 801 | 815 | 14 |
  | 2 pages | 1,594 | 1,621 | 13.5 |
  | 4 pages | 3,179 | 3,232 | 13 |

  `detail: "high"` adds 5 tokens to a file, whatever its pages. A real request with the two pages used 1,639 with its question.
- **A page that is a picture alone** (`out/picture.pdf`, 600 by 800, no text):

  | | `detail` left out | `low` | `high` |
  | --- | --- | --- | --- |
  | `gpt-4.1-mini` | 1,280 | 1,280 | 3,872 |
  | `gpt-5.4-nano`, `gpt-5.5` | 956 | 956 | 2,878 |
  | `gpt-6-luna`, `gpt-6.2-sol` | 2,878 | 956 | 2,878 |

  Real requests agreed: 974 on the nano model and 2,896 on `gpt-6-luna`, each with its question.
- **No picture is charged for a page whose text can be read,** by these figures, whatever the guide says of both being sent.

## A PDF through the gateways

A part `{"type": "file", "file": {"filename", "file_data": "data:application/pdf;base64,…"}}` before the text on chat completions, streamed, with `stream_options: {include_usage: true}` (`p3.py`).

| | OpenRouter, with `plugins: [{id: "file-parser", pdf: {engine: "native"}}]` | Vercel |
| --- | --- | --- |
| `openai/gpt-5.4-nano` | read rightly, 76 tokens | read rightly, 76 tokens |
| `google/gemini-2.5-flash-lite` | read rightly, 537 tokens | read rightly, 536 tokens |
| `anthropic/claude-haiku-5.5` | read rightly, 3,193 tokens | read rightly, 3,212 tokens |
| `openai/gpt-oss-20b`, which lists no files | **taken, the PDF left out,** an answer made up, 88 tokens | HTTP 400, `'Non-image file content parts' functionality not supported.` |
| `nvidia/nemotron-3.5-lightning-free`, not tagged | not sent | HTTP 400, `Bad Request` |

- **Each passes the PDF on as it is:** the tokens are the provider's own (OpenAI's 76, Google's about 270 a page, Anthropic's about 1,600 a page).
- **Who reads files, by the lists of today** (`out/openrouter-models.json`, `out/vercel-models.json`): 169 of OpenRouter's 452 models have `file` in `architecture.input_modalities`; 182 of Vercel's 332 language models have the tag `file-input`.
- **OpenRouter without the plugins field was not sent** to a model that reads no files: it would then parse the PDF itself, for a charge.
- **No limit of size or pages** was met or stated.
