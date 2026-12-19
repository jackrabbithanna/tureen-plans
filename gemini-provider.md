# Google Gemini host type

Built on 2026-12-13 as WP-246 of step 10, on the branch `agentic-architecture-step-10-subagents`. It follows the other host types of [Multiple model providers](multiple-providers.md) and is modelled on the [Anthropic host type](anthropic-provider.md). What the API does was measured first, in WP-242. No schema change. Embeddings were added by WP-247, images by WP-248 and decisions by WP-249 (below).

## Summary

The host type **Google Gemini** (`gemini`, `src/providers/gemini.py`) is Google's Gemini API at `https://generativelanguage.googleapis.com`. It has a fixed address and needs a key. It is listed last in the host editor, after Anthropic, with a link to `https://aistudio.google.com/apikey`. It is paid by type; a person on the free tier may mark their host as not paid, as for any host.

| Interaction type | On a Google Gemini host |
| --- | --- |
| Chat, comparison, model conversation, agent runs | Yes, through the Interactions API (`POST /v1beta/interactions`), always streamed, nothing stored |
| Knowledge collections (embeddings) | Yes, text and images, through `batchEmbedContents` ([Embeddings](#embeddings)) |
| Images | Yes, through the Interactions API, not streamed, nothing stored ([Images](#images)) |
| Decisions | Yes, `noul`, `choice` and `score` with images, through the Decisions API (`POST /v1beta/decisions`), not streamed, nothing stored ([Decisions](#decisions)) |

Every view goes by the type's `Capabilities`: embeddings and image embeddings, image generation with reference images, decisions with images and no box questions, thinking levels, structured output, tools, thinking text, what a reply carries (`carries_reasoning`), and that it may be carried past an agent's summary (`carries_past_summary`). No source outside `src/providers/` names the type.

Tureen speaks to the API through its own `Transport`, with no library of Google's. `generateContent`, stored interactions and `previous_interaction_id` are not used.

## Headers

- `x-goog-api-key`: the host's key, read when a request is sent (`Transport`'s `prepare` hook), never logged; the transport takes it out of any error's words.
- No other header. The `Api-Revision` header is not needed (measured).
- A redirect is not followed, so the key reaches no other address.

## The model list

`GET /v1beta/models?pageSize=1000`, then `&pageToken=<nextPageToken>` while a `nextPageToken` comes (at most 50 pages). One model is `GET /v1beta/models/{name}`. A model's name is kept without `models/`.

**Listed:** a model with `generateContent` among its `supportedGenerationMethods`, no `bidiGenerateContent` (a live model), and none of these in its name: `image`, `banana` (image models, WP-248), `tts`, `lyria`, `transcribe`, `omni`, `robotics`, `computer-use`, `antigravity`, `deep-research`, `aqa`, `genie`, `embedding`, `decision`. An image model has a chat model's methods and is told by its name alone (measured). Of the 70 models the list gave on 2026-12-13, 22 are listed. The embedding models ([Embeddings](#embeddings)), the image models ([Images](#images)) and the decision model ([Decisions](#decisions)) are lists of their own; no model is in two of the four.

| Tureen's detail | From |
| --- | --- |
| `context_length` | `inputTokenLimit` |
| `max_completion_tokens` | `outputTokenLimit` |
| `vision` | said for a name that begins `gemini-`; nothing is said either way for any other (Gemma) |
| tools, structured output | said for every listed model |
| thinking | said for every listed model; its levels from the table (below) |
| the digest | the name and `version` |

Details are given one by one (`supports`), not as a complete list, so a model's images are unknown, not refused, where nothing is said.

**Some listed models are no longer served:** `gemini-4-argon` and `gemini-2.5-flash-lite` answered 404 "This model … is no longer available to new users …" (measured). The list does not say so, and nothing is done for it: a request fails in the not-found words with the API's own message, which names the model to use instead.

**Nothing is looked up before a chat.** The list's `thinking` flag was true for every chat model on 2026-12-13 (the entries with no flag are speech, music, transcription and agent models), and `thinking_summaries: "auto"` was taken by every model tried, so every chat model is taken to think and a request is sent with nothing asked first. A look at one model (`show_model`) reads its entry for its details alone, and nothing is kept.

## Thinking

The list says only whether a model thinks, and every chat model does. The levels each model takes are a table in the module, matched by the start of the model's name, the longest match winning and a name matching only at a `-`, so a dated or `-preview` name of a family is found. Each level was sent to each model on **2026-12-13** (WP-242); one a model does not take is refused with HTTP 400.

| Models | Levels the API takes | Tureen offers |
| --- | --- | --- |
| `gemini-4-neon`, `gemini-4-hydrogen` | low, medium, high, xhigh | On, Low, Medium, High, Max |
| `gemini-4-carbon`, `gemini-3.8-flash`, `gemini-3.7-flash`, `gemini-3.1-pro` | low, medium, high | On, Low, Medium, High |
| `gemini-3.6-flash`, `gemini-3.5-flash` (and `-lite`), `gemini-3.1-flash-lite`, `gemini-3-flash` | minimal, low, medium, high | Off, On, Low, Medium, High |
| `gemma-4` | minimal, high | Off, On, High |
| any other | not measured | On |

| Setting | Sent (`generation_config`) |
| --- | --- |
| Model default, On | no `thinking_level`: the model's own default, which differs by model (measured: the Flash-Lite models and Carbon answer at once, the rest think) |
| Off | `thinking_level: "minimal"` where the model takes it; not offered elsewhere |
| Low, Medium, High | the level of that name, where taken |
| Max | `thinking_level: "xhigh"` where taken; not offered elsewhere |

`thinking_summaries: "auto"` is sent on every request, so the reply's thinking is shown from the summaries. A summary may be empty. `gemini-3.1-pro-preview-customtools` takes `low` and `high` and refuses `minimal` and `xhigh`, as its row of the table says (measured).

## Requests

`POST /v1beta/interactions`, streamed, with these fields:

- `model`, **`store: false` at the top of every request** (nothing is kept by Google beyond the request; the reply then has no id), `stream: true`.
- `system_instruction`: the system prompt, a string. A `system_input` step is refused by the API (measured) and is never sent.
- `input`: the whole history as steps (below), each time.
- `tools`: `{type: "function", name, description, parameters}` from Tureen's definitions as they are (all 15 were taken whole, measured). Where the API refuses a definition, its own words, which name the field, are the request's failure: nothing is dropped without a word. Google's own tools (search, code, URL) are not sent.
- `generation_config`: `temperature`, `top_p`, `seed`, `stop_sequences` (the stop words), `max_output_tokens` from a positive Maximum output tokens (none sent otherwise; it holds the thoughts and the answer together), `thinking_level` and `thinking_summaries` as above. Left out where empty.
- `response_format`: `{type: "text", mime_type: "application/json", schema}` for structured output, with the person's schema as it is (measured taken with `minLength`, `minimum`, `maxItems` and no `additionalProperties`); JSON with no schema is the same with no `schema`, a JSON mode (measured).

**Left out:** Top K and Min P (`sampling_extras` is false), the context size, model retention and log probabilities, each refused before sending if asked for. The API refuses `top_k`, both penalties, `min_p` and log probabilities as unknown (measured). Every other sampling option Tureen has is taken, so `left_out` is empty.

### The history

| Tureen's message | Sent as |
| --- | --- |
| a user's message | `{type: "user_input", content: [{type: "text", text}, {type: "image", data, mime_type}]}`; two in a row stay two (measured taken) |
| a reply's text | `{type: "model_output", content: [{type: "text", text}]}`, written by Tureen (measured taken with no thought) |
| a reply's call | `{type: "function_call", id, name, arguments}`, arguments that do not parse sent as `{}` |
| a call's result | `{type: "function_result", name, call_id, result}`, right after its reply's calls, in their order. **`name` always:** a result without it is refused (measured). The result a string, or a list of text and `image` parts where it holds an image (measured taken). |
| a thought a reply carried | `{type: "thought", signature, summary}` as it came, at its place (below) |

- **Text of nothing is left out:** a text part that is empty, a reply's text that is empty (no `model_output`), and a user's message with nothing left in it (no step). Measured: a text of nothing is refused in a `user_input` and a `model_output` ("Missing text in content of type text."); spaces alone and an empty `content` list are taken; an empty `input` is refused. A history may begin or end with a reply.
- **A call with no result** is sent with none: a call with no result before a user's message is taken (measured).
- A result no call in the history asked for is not sent. Call ids are sent as the history keeps them, numbered as on the other types where a stored call has none: any shape is taken (measured: other hosts' shapes, dots, a colon, a space, an accented letter, 200 characters, the empty string), and so is one id in two turns. A result of the empty string is taken, and a tool with no `parameters` is taken (it is sent an empty object).
- **One id twice in one reply is refused** (measured, "Request contains an invalid argument."). Where a reply's calls repeat an id, the later ones are sent with a suffix that makes them unique in that reply (`_2`, `_3`, …, past any id the reply already has), and each result of that id goes to its calls in order: the first result to the first call, the next to the next.
- The images of a request go on its last user message.

## The stream

Server-sent events, the kind in `event_type`:

- `step.start` of a `thought`, then `step.delta` of `thought_summary` (its `content.text` is the reply's thinking) and of `thought_signature` (kept for the part, never shown), then `step.stop`.
- `step.start` of a `model_output`, `step.delta` of `text` (the reply's text), `step.stop`.
- `step.start` of a `function_call` with its `id` and `name`, `step.delta` of `arguments_delta` pieces, whole at `step.stop`. Arguments that do not parse are handed on as text, as the other types hand them on, for the loop's malformed-call path; arguments given whole at the start are taken.
- `interaction.completed` with the status and the usage. A stream that ends before it, and a body of no event, is reported by the caller as one that ended early ("Response ended before completion.").
- `interaction.created`, `interaction.status_update`, `data: [DONE]`, and any event, step or delta of a type not known (a search's steps, `text_annotation_delta`) are skipped. A status update that says `failed` or `cancelled` is the reply's failure.
- An `error` event (`{error: {message, code}}`) is the request's failure, in the same words as an HTTP error of its code.

Each thought is a paragraph of its own in the thinking shown.

**Statuses.**

| `status` | Tureen's `done_reason` |
| --- | --- |
| `completed` | `stop` (also where a stop word ended it, measured) |
| `requires_action` | `tool_calls` |
| `incomplete` | `length`: the cap was reached. Cut while thinking, it is one `thought` step with a summary and an empty signature, and no output (measured), so [WP-241](new-features/development/step-10.md#wp-241-a-reply-cut-off-as-it-reasoned)'s rule holds; with no summary, the thought tokens counted say the model reasoned. |
| `failed`, `cancelled` | the request fails: the interaction's `error` in Tureen's words where it has one, else "The response failed." |

**Figures on the last chunk:**

| Figure | From |
| --- | --- |
| `prompt_eval_count` | `total_input_tokens` (what was cached is within it) |
| `prompt_eval_cached_count` | `total_cached_tokens` (Google caches by itself; measured from the second request of a long system prompt) |
| `eval_count` | `total_output_tokens + total_thought_tokens`: the API's output count leaves the thoughts out, and they are charged as output |
| `eval_reasoning_count` | `total_thought_tokens` |
| `reasoning_resent_count` | 1 where the request was sent again as text (below) |

## What a reply carries

The type takes back what its replies carried ([WP-243](new-features/development/step-10.md#wp-243-reasoning-carried-between-turns)): `carries_reasoning` and `carries_past_summary` are both true. Measured: a thought is not bound to what is before it. A note gone, a summary, an earlier thought removed and another model were all taken; a changed signature is refused.

- **Each `thought` step of a reply is one carried part,** whole and unread: the step as JSON (`type`, `signature`, and `summary` where it had one, the summary's text as one part, as a reply that is not streamed gives it; a streamed thought often has only its signature), with its place: before the text, or with the call it came before (`call`, the call's place among the reply's calls). It goes back as a `thought` step at that place. **A thought is kept or dropped with its reply, never alone** (decided by the user on 2026-12-13): `carried_for` gives it with its reply, also after an agent's summary, and only to the host, type and model that made it.
- **A summary's text of nothing is never carried or sent:** a thought sent back with a summary whose text is empty is refused, while one with no `summary`, an empty list or other words is taken (measured: the summary is not what is signed). A text item that is empty is left out when the part is made and again when it is sent, and `summary` itself where nothing is left.
- **A thought with no signature is no thought,** wherever it came from: a signature that is empty does not count (measured: refused as missing). It is not carried (a reply cut as it thought has one), a part that holds one is not sent, and in the open turn the fixed word takes its place before the call. A thought after the reply's text began and before no call is not carried: it has no place that keeps its order. Two calls of one reply come after one thought, which goes with the first.
- **A call of the turn still open needs a thought before it** (measured: HTTP 400 "Function call is missing a thought_signature" otherwise). The open turn is every reply after the last user's message, a note among them. **Each reply there that calls needs its own thought** (measured: a second reply's call with no thought is refused though the first reply's had one). For each reply there that calls and has no thought before its first call (a reply another model or host made, or one whose part was not carried or has no signature), a thought step whose signature is the fixed word `skip_thought_signature_validator` is put before that call (measured taken, as `context_engineering_is_the_way_to_go` was; the pages read do not name either). Measured orders: the word and a real thought mix across the replies of the open turn in either order; with text before the call, the word or a thought may stand before or after the text (Tureen puts the word after the text, right before the call); two calls after one word are taken, their results in either order; the word is taken with thinking at `minimal`. Calls of an earlier turn, with a user's message after them, need none and are given none.
- **A request refused for a thought is sent once more in a shape that always holds.** Where a request that held a carried thought or the fixed word is refused with HTTP 400 before anything streamed, and not as too long nor for its key (a wrong key also comes as 400, and its words are the failure at once), it is sent once more with every thought step left out and every call and result of the open turn written as text (measured taken): the reply's calls as lines of its text ("I called the tool *name* with the arguments *JSON*."), and their results as a user's message after it ("The tool *name* returned: *result*", with the result's images). Calls of earlier turns stay calls. `reasoning_resent_count` says so. A second refusal is the request's failure, in the API's words. Never more than one resend, never for a request that held no thought, and never for an `error` event in a stream that began. **Such a request costs two before its words are shown** where the 400 was for something else: the first sending is refused, and only the second's refusal is shown.
- **The fixed word refused is remembered.** Where the refused request held only the fixed word, no carried thought, and its second sending was taken, the word itself is kept with the refused parts: from then on, a request that would send the word is sent once, at once in the written shape (every thought left out and the open turn's calls and results as text), with no first refusal and no `reasoning_resent_count`. Where a real thought was refused as well, the word is not taken as refused. Forgotten with the fingerprints.
- **What was refused is not carried again** while the daemon runs: a fingerprint of each part the refused request's history carried is kept (`providers.base.keep_refused`, the same code the Anthropic type uses, moved there for both), and those parts are left out of every later request; where such a part stood before a call of the open turn, the fixed word stands in its place, and elsewhere nothing does. The fingerprints are in memory only, at most 4,096, and are forgotten by `forget_refused`.
- A thought of another model was measured as taken; nothing is done with that, since a part goes only where it was made.

## Google's search

[WP-254](new-features/development/step-10.md#wp-254-web-search-by-the-host). The host searches as the model answers, where the request offers it: a chat whose switch "Let the host search the web" is on, or an agent's session with the tool `web_search` on. Every chat model takes it (measured on each model of the list, `out/google-search-tool-*.json`), so `describe` says `supports.web_search` for each; details that say otherwise narrow it.

- **Sent:** `{"type": "google_search"}`, first among the tools, beside the function tools (measured taken together, `out/google-search-and-function-*.json`). It takes no limit: Maximum tool calls is kept by Tureen, which offers it no more once the count is spent; the entry is the same in every request of a run.
- **Beside structured output:** taken (measured, `response_format`, results.md "Added for WP-254's review"): the model searched once and answered in the schema.
- **Read:** a `google_search_call` step (its `arguments.queries` come in a `step.delta`; each query is a search of its own in the log, a step with none one search of no query) and its `google_search_result` (`is_error` true is a failed search). The text's `url_citation` annotations (in a `text_annotation_delta`) give the reply's sources, each once by address: the address is a redirect of Google's and the title the site's name (measured). The host lists nothing of a search's own: the sources the reply cites go once, on the first search that did not fail; every other search, and that one where the reply cites none, says "The host does not say what the search found." and is no failure. A step that failed fails each of its queries.
- **The count:** `usage.grounding_tool_count`, the entry of type `google_search`, as `web_search_count` where above zero, shown as "Web searches: N"; no price is put on it.
- **Search suggestions:** each result's `search_suggestions` is a block of Google's HTML; each `<a class="chip">` in it whose address begins `https://www.google.com/search?` is read (its words and address) with the standard library's `html.parser`, nothing rendered; anything else in the block is ignored, a block that does not parse gives none, and one longer than 200,000 characters is not read and gives none. At most the first 10 are kept. They are kept with the reply beside its sources (`searchSuggestions` on the reply's end) and shown under them as links that open in the browser, under "Search suggestions from Google", again when the chat or session is opened. Google's terms want a grounded answer shown with them; they are shown as links and not in Google's own styling, since Tureen renders no HTML. The user's choice on 2026-12-17.
- **Back:** nothing of a search. Measured, every way was taken (the whole reply, its steps left out, the text alone, with and without the search offered: `out/google-search-plain-2-*.json`), and what the search read is not counted in the next prompt (75 tokens each way). So its steps are read for the log and the sources and dropped; the thought after them is carried as any other. The suggestions are not sent back either. Measured: a reply that searched and then called a function, sent back in its open turn without its search steps (the thought and the call kept), was taken, as it was with them.
- **In the log:** as for the Anthropic type: each search written after the reply as a call of `web_search` with its result, counted against Maximum tool calls; asked once for the run per Network access. The first 50 sources are kept, titles cut to 300 characters, no address longer than 2,000.
- **Not counted, said plainly:** a reply stopped by the person, or one that failed before its end, has its searches neither counted nor logged, though the host charges for them; a request tried again may search again.

| Check (for the lead) | Result | Charged |
| --- | --- | --- |
| `gemini-3.5-flash-lite`, 2026-12-17, the harness's mode `i`: a chat of two turns with the switch on, then an agent's run with the tool on | All three runs completed. Each asked once ("Allow Google Gemini to search the web…"). Chat turn 1: one search, counted, one call in the log, one source and one of Google's suggestions kept. Turn 2, asked not to search: no search, no search step sent back, answered. The agent's run: one search, one call in the log, one suggestion kept; the model cited no source. `google_search` went with all three requests. | About $0.03 a time, run twice (before and after the fix round): two searches at $0.014 |

## A PDF attached to a chat

[WP-253](new-features/development/step-10.md#wp-253-a-pdf-attached-to-a-chat). Every chat model the type lists reads a PDF (measured on 2026-12-17, `g9.py`: the 18 of the list's 22 names still served, the two Gemma models among them), so `describe` says `supports.documents` for each and `Capabilities.documents` is true for the type; details that say otherwise narrow it. Every other host type reads none.

- **Sent:** `{"type": "document", "data": …, "mime_type": "application/pdf"}` in the user input's content, before the text (measured taken, `out/google-pdf.json`), and before the images. A provider is given a message's PDFs as `documents` beside `images`, each its base64 and its pages. A PDF goes again with every later turn, as an image does.
- **Its pages** are counted once, with pypdf, when it is attached, and again by the daemon as it stores the file, whose count is kept (`artifacts.pages`, schema 35); a file the daemon cannot read is kept with none, counted as one page.
- **Limits, checked before sending, in words:** 1,000 pages a PDF (by the documentation, not measured: `DOCUMENT_PAGES`), and 50 MB a PDF as base64 (by the documentation's summary, not confirmed word for word: `DOCUMENT_BYTES`, taken as 50,000,000 bytes). One PDF holds at most what an image may (`sent_files.IMAGE_BYTES`), checked where it is attached. A PDF with a password, a broken one, or a file that is not a PDF by its first bytes is refused where it is attached.
- **The context's measure:** 520 tokens a page (`PAGE_TOKENS`, `Capabilities.page_tokens`), measured: 1,040 image tokens for the two pages on every Gemini model. The Gemma models counted 1,102 a page; the figure is the type's, so the measure runs low for them. The bytes are never counted.
- **A model that reads none:** as for the Anthropic type, in the same words.

- **Refused, said plainly:** every encrypted PDF is refused where it is attached, one with only an owner's password too (pypdf reads such a file as encrypted). A PDF stored with no count (kept before version 35, or one the daemon could not read) is counted when it is first read to be sent and the count kept; one of the turn's own that cannot be read fails the turn in words before the host is asked, an earlier turn's is left out.
- **The daemon counts** the pages of every artifact stored with a PDF's type, whoever wrote it, with no bound of its own on the time it takes: the files are the person's own, as a knowledge import's are.
- **Said where left out:** in the window and by `tureen chat`; an agent's session and `tureen run` print no such notice.

| Check (for the lead) | Result | Charged |
| --- | --- | --- |
| `gemini-3.5-flash-lite`, 2026-12-17, the harness's mode `h`: the same two turns | Both turns completed. The store kept 2 pages. Turn 1: "The heron is grey, and the kettle holds 3 litres."; estimated 1,066 tokens, counted by the host 1,065. Turn 2, with no attachment: the PDF sent again in its place, "Page two."; estimated 1,092, counted 1,093. One `document` part in each request. | Under $0.001 |

## Errors

The body is `{error: {message, code}}` with the HTTP status; **a wrong key is HTTP 400 and its body is a list** of the older endpoints' shape (`[{error: {code: 400, message, status, details: [{reason: "API_KEY_INVALID"}]}}]`), and the model list's endpoints answer in that older shape as an object. The transport reads a list of one error as that error (`error_detail`). Each is read by its reason, its code, else its status:

| Case | Shown |
| --- | --- |
| `details[].reason` `API_KEY_INVALID`, or 401, 403 | "The server rejected the API key, or requires one. Edit this host to check its API key." |
| code `safety`, `recitation`, `language`, `prohibited_content`, `spii`, `blocklist`, `content_blocked`, and an image's `image_safety`, `image_prohibited_content`, `image_recitation`, `image_other` | "The host blocked this request or its reply (*code*)." It is not a refusal of the model's: no failure code of its own. |
| 429, or code `rate_limit_exceeded`, `quota_exceeded`, `too_many_requests` | "The server reported a usage or rate limit. Try again later." |
| 500, 503 | "The host is busy or could not answer. Try again later." |
| 404, code `not_found` | "The host has no such model, or this key may not use it: *the API's words*" (which say where a model is no longer served); where the body has no message of the API's, the plain status words the other types give ("HTTP Error 404: Not Found") |
| `invalid_request` "The input token count exceeds the maximum number of tokens allowed (…)" | the API's own words; too long (`too_long`), so an agent's run summarises and tries again. The pattern now takes Google's own wording as well as a relay's. |
| `invalid_request`, any other | the API's own words, which name the field |

No rate-limit headers come with a reply (measured). A safety block was not provoked: its codes are from the documentation. The API's words are shown as they come; a key they hold, in an HTTP error, a list-bodied one or a stream's `error` event, is replaced by `[redacted]`.

## Embeddings

Added on 2026-12-13 by WP-247. Knowledge collections can be built and searched on a Google Gemini host.

**The models.** `list_embedding_models` gives the entries of the same model list whose `supportedGenerationMethods` hold `embedContent`: on 2026-12-13 `gemini-embedding-001`, `gemini-embedding-2-preview` and `gemini-embedding-2`. A chat model stays out of this list and an embedding model out of the chat list. Each entry is the name and the digest, `capabilities` holding `embedding` (and `vision` for a model that takes an image), and `context_length` from the entry's `inputTokenLimit`. `show_model` of an embedding model gives the same details, and `model_tag` finds an embedding model as well as a chat model, so a collection's model and its digest are checked as on the other types.

| Model | Text | Images | Limit (`inputTokenLimit`) | Usage in the reply |
| --- | --- | --- | --- | --- |
| `gemini-embedding-2` (and `-preview`) | Yes | Yes | 8,192 tokens | `usageMetadata.promptTokenCount` |
| `gemini-embedding-001` | Yes | No (refused before sending) | 2,048 tokens | none |
| any other | Yes | not known: sent, and the API's answer shown | from its entry | as given |

**Which model takes an image** is a small table by hand, matched by the start of the name as the thinking levels are: the list does not say. `embeds_images` gives True for `gemini-embedding-2`, False for `gemini-embedding-001`, and None (not known) for any other, so an image document is tried on such a model and its refusal shown.

**Requests.** `POST /v1beta/models/{model}:batchEmbedContents` with `{requests: [{model: "models/{model}", content: {parts: [part]}, outputDimensionality}]}`. A text is `{text}`; an image is `{inline_data: {mime_type, data}}`, its type found from its bytes as a chat finds it (PNG, JPEG, GIF, WebP). One input is one content of one part: Tureen never puts two images in one content (the API takes six at most in one).

- **At most 100 inputs in one call** (measured: 101 is refused, "at most 100 requests can be in one batch"). A longer list is sent as several calls in order, and the vectors are joined in order; each call's count is checked against what it sent. A collection's build sends 16 pieces at a time, so the split is for a longer list (a caller other than the build).
- **The size** (`outputDimensionality`) is what the collection asks for. **Where it asks for none, 768** (`EMBEDDING_SIZE` in the module, **proposed** until the user confirms): the models' own size, 3,072, is 12 KiB a piece. 128 to 3,072 are taken; 4,000 is refused in the API's words ("… the supported range is from 1 (inclusive) to 3073 (exclusive) …").
- **Unit length.** `gemini-embedding-2` gives a vector of length 1 at every size; `gemini-embedding-001` does not below 3,072 (0.59 at 768, 0.31 at 128, measured). Every returned vector whose length is not 1 within 0.0001 is divided by its length, on any model; one already of length 1 is left as it came. A zero vector is still an error, as on every type.
- **No `taskType` is sent:** `embed` is not told whether it has a query or a document. The task goes in as words before the text by Tureen's embedding format (below).
- **No `keep_alive`:** refused before sending, in the words the OpenAI type uses ("This server does not accept: keep_alive.").
- **The usage** is the sum of `usageMetadata.promptTokenCount` over the calls, as `prompt_eval_count`; none where no reply has it (`gemini-embedding-001`).

**The limit and the silent cut.** The host cuts an input longer than the model's limit short without a word (measured: 12,002 tokens to `gemini-embedding-2` gave a vector and a usage of 12,002). So the type does not say it refuses long input (`refuses_long_input` is false), and `embedding_context` gives the entry's `inputTokenLimit`, never a table's number. `knowledge.input_limit` (`knowledge.py:193`) is the one place that asks for it: a collection's build refuses a piece, and a search a query, whose estimate is over four fifths of it, before anything is sent. No other path sends text to `embed`.

**The format by name.** `PRESETS['embeddinggemma']` is exactly the words Google's documentation gives for `gemini-embedding-2`: `title: none | text: ` before a document and `task: search result | query: ` before a query. A model whose name begins `gemini-embedding-2` is given that format by the index dialog (`IndexDialog._model_changed`) and by the command line (`collections.preset_for`), which agree. `gemini-embedding-001` stays `plain`. No new format and no new string.

**Errors** are the type's own (`explain`, [Errors](#errors)): a wrong key (HTTP 400 and a list), an unknown model (404), a rate limit (429), a size refused and a batch too large in the API's words. An image sent to a model that reads only text is refused by the API as "The text content is empty." (measured on `gemini-embedding-001`), which an embedding request's texts never are: it is shown as "This model does not accept images." (a string Tureen already had).

**Not built:** audio, video and PDF as what is embedded; several images in one content; the batch API (`asyncBatchEmbedContent`); `taskType`; `:embedContent` for one input (the batch call does it).

| Real check (the lead's) | Result | Charged, by list price |
| --- | --- | --- |
| A small collection of text and one image made and searched on `gemini-embedding-2` (2026-12-13, through the application's own collection build and search on a scratch store) | Three documents, three pieces, vectors of 768 of length 1.0000; the format chosen by name was `embeddinggemma`. Each of three searches put the right document first: the tide tables (0.86 against 0.56), the sourdough (0.79 against 0.56), and "a plain red square" found the picture (0.72 against 0.57), whose caption does not name its colour. Six `batchEmbedContents` requests, 429 tokens by the host's count. | under $0.01 |
| The same on `gemini-embedding-001` | The two texts built, at 768 and length 1.0000 (the host's own are 0.59 long at that size); the picture's job failed alone in Tureen's words, with nothing sent for it. The collection is then not ready to search until the picture is taken out, as for any model that reads no images. | under $0.01 |
| What the build asks of the list | `GET /v1beta/models` 13 times and the model's entry 5 times for three documents and three searches: each job and each search checks the model is still there, as on every hosted type. Nothing is kept between them. | nothing |

## Images

Added on 2026-12-13 by WP-248. The Images page and the `generate_image` tool can use a Google Gemini host.

**The models.** `list_image_models` gives the entries of the same model list that have a chat model's methods (`generateContent`, no `bidiGenerateContent`), no `embedContent`, and `image` or `banana` in the name, and no word of another kind (`is_imager`); `is_chat` leaves exactly these out, so every listed model is a chat model, an embedding model, an image model, or none, never two. On 2026-12-13 nine: `gemini-3.1-flash-lite-image`, `gemini-3.1-flash-image` and its `-preview`, `gemini-nano-banana-2.1`, `gemini-nano-banana-3`, `gemini-3-pro-image` and its `-preview`, `nano-banana-pro-preview`, `gemini-2.5-flash-image`. Each entry is the name and the digest, `capabilities` `image` and `vision`, and `image_parameters` from the table below; `show_model` of an image model gives the same details.

**The settings by model** are a table by hand in the module (`IMAGE_MODELS`), found by the start of the name as the thinking levels are. The list says nothing of them, and the list of sizes in an error is not a model's own (measured: `gemini-3.1-flash-lite-image` names `512`, `2K` and `4K` there and refuses all three).

| Model (by the start of its name) | Resolution (`image_size`) | Background | From |
| --- | --- | --- | --- |
| `gemini-3.1-flash-lite-image` | `1K` alone | none | measured, 2026-12-13 |
| `gemini-3.1-flash-image` (and `-preview`) | `512`, `1K`, `2K`, `4K` | none | measured, 2026-12-13 |
| `gemini-nano-banana-2.1` | `1K`, `2K`, `4K` | none | measured, 2026-12-13 |
| `gemini-3-pro-image` (and `-preview`), `nano-banana-pro-preview` | `1K`, `2K`, `4K` | none | measured, 2026-12-13 (the last by its being the same model: the rate limit names it so) |
| `gemini-nano-banana-3` | `512`, `1K`, `2K`, `4K`, `8K` | `transparent`, `opaque` | the documentation; not asked |
| `gemini-2.5-flash-image` | no setting: it makes one size | none | measured, 2026-12-13 (it took `8K` and made its own size) |
| an image model not in the table | `1K` alone | none | the least any model takes |

| Tureen's setting | Sent as (`response_format`) | Values |
| --- | --- | --- |
| Aspect ratio (`aspect_ratio`) | `aspect_ratio` | `1:1`, `2:3`, `3:2`, `3:4`, `4:3`, `4:5`, `5:4`, `9:16`, `16:9`, `21:9`, `1:8`, `8:1`, `1:4`, `4:1`, every model (measured) |
| Resolution (`resolution`) | `image_size` | by the table; shown as the API names them, as OpenRouter's are |
| Output format (`output_format`) | `mime_type`: `image/png`, `image/jpeg` | `png`, `jpeg`; WebP is refused (measured). PNG is chosen where none is, as on every type that offers it |
| Background (`background`) | `background` | `gemini-nano-banana-3` alone |

**No number of images, quality or seed:** one request makes one image. A setting not in a model's row is not offered, and if it comes anyway it is refused before anything is sent, in the words the other types use ("This server does not accept: n."). A value the model does not take is sent, and refused by the API in its own words, which are clear (below).

**References.** Up to 14 reference images (`input_references`, the documentation's number: 15 and 17 passed the checks the API makes before it generates, so how many a model takes could not be measured). They go first in the one `user_input`, each `{type: "image", data, mime_type}` with its type found from its bytes as a chat finds it, then the prompt as `{type: "text"}`.

**The request.** `POST /v1beta/interactions`, **not streamed**, `store: false`: `{model, store: false, input: [{type: "user_input", content: [...]}], response_format: {type: "image", aspect_ratio, image_size, mime_type, background}}`, `response_format` holding only what was chosen. No `generation_config`, no tools, no system instruction.

**The wait.** The largest sizes take 300 seconds or more by the documentation. `generate_image`'s own wait is `IMAGE_WAIT`, 600 seconds, the default of its `timeout`; a caller that names another wait is obeyed. The image run (`image_run.send`, for the Images page and the `generate_image` tool alike) names none, so **600 seconds reach the transport**, as Soup's timeout for the request.

**The reply** is `steps`: perhaps a `thought` (its signature, never shown or kept) and a `model_output` whose content holds `{type: "image", data, mime_type}` and perhaps `{type: "text"}`. It is handed to the image run in the chat shape `image_generation.parse_result` already reads (`choices[0].message`, with `images` as data URLs and the text as `content`), so nothing outside the type changed: the image as it came, the text beside it as the reply's text, the model's name, and the usage. **Nothing is carried from an image reply,** and none of its steps is kept. A reply with no image, text alone or nothing, fails as on every type: "The model answered without an image.", with the model's text kept with the run.

**The usage** is `input_tokens` from `total_input_tokens` and `output_tokens` from `total_output_tokens` and `total_thought_tokens` together, as a chat counts them; the image's own tokens are within the output (1,120 of 1,410 on the kept reply). Google gives no price.

**Errors** are the type's own (`explain`, [Errors](#errors)):

| Case | Shown |
| --- | --- |
| A size, ratio, type or background the model refuses (HTTP 400, `invalid_request`) | the API's words, as "Image size 512 is not supported for this model", "The value '7:3' is not supported for 'response_format.aspect_ratio'. Supported values: …", "The value 'image/webp' is not supported for 'response_format.mime_type'. …", "Transparent image generation is not supported by this model." (measured) |
| `image_safety`, `image_prohibited_content`, `image_recitation`, `image_other`, and the general safety codes | "The host blocked this request or its reply (*code*)." (from the documentation; not provoked) |
| A rate limit: HTTP 429, `too_many_requests`, with a `retry-after` header (measured, by accident) | "The server reported a usage or rate limit. Try again later." No type reads `retry-after`; the transport does not either. |
| A wrong key; a model no longer served (404, "no longer available to new users") | as for a chat |

**Every image carries a SynthID watermark,** by the documentation. WP-255 puts this in the user's documentation.

**Not built:** upsampling, layered SVG, editing over several turns by a stored interaction, video and music, more than one image a request.

| Real check (the lead's) | Result | Charged, by list price |
| --- | --- | --- |
| One image on the cheapest model at its smallest size, `1:1`, JPEG, through the application's own image run on a scratch store (2026-12-13, `gemini-3.1-flash-lite-image`, `1K`) | The run completed in 3.5 seconds: a JPEG of 1024 by 1024, 388 KiB, no text beside it; 15 tokens in and 1,464 out by the host's count, kept with the run. One `POST /v1beta/interactions` with `store: false`, and the model list read twice. No key in the log. | $0.035 |

## Decisions

Added on 2026-12-13 by WP-249. The Decisions tab and the `decide` tool can use a Google Gemini host.

**The model.** `list_decision_models` gives the entries of the same model list whose `supportedGenerationMethods` hold `createDecision` (`is_decider`): on 2026-12-13 one, `gemini-decision-1`, with `inputTokenLimit` 262,144. The list tells, so there is no table by hand. Each entry is the name and the digest, `capabilities` `decision` and `vision` (it takes an image, measured), and `context_length` from the entry; `show_model` of the decision model gives the same details. `is_chat`, `is_embedder` and `is_imager` leave it out (its one method is `createDecision`, and `decision` is among the words a chat model's name may not hold), so it is in no picker but the Decisions tab's. The decision run asks the list alone: neither `show_model` nor `model_tag` is asked before a decision (`decision_run.prepare` takes the list's entry, the tab's picker likewise), and `model_tag` gives none for it.

**What a decision may ask** (`Capabilities`): `decisions` and `decision_images` on; `decision_boxes` off; `decision_question_limit` 1,000, the documentation's number, not measured. `decision_image_formats` is empty, as it is for a host that reads what it is sent: no image is made PNG first. PNG, WebP and GIF were measured; JPEG is the documentation's.

**The request** beside System One's (`decision_body`). The kinds keep System One's names, which are the API's own (measured):

| | System One (Tureen's own form) | The Decisions API |
| --- | --- | --- |
| Address | `/v1/systemone` (by host) | `POST /v1beta/decisions`, not streamed |
| The state | `state`: text or JSON | `input`: a list, the state as `{type: "text", text}` (JSON as its text), left out where it is empty |
| Images | by host: `images` or `assets` | in `input` after the state, each `{type: "image", data, mime_type}` with its type found from its bytes as a chat finds it |
| Questions | `questions`: `{name: {type, instructions, criteria}}` | the same map by name |
| `noul` | `criteria`: `{true, false}`, each a description | `instructions` alone: the two descriptions are written into it as `true: …` and `false: …` lines after the instructions, as for OpenAI's API. The measured request sent no `criteria` on a noul, and no place for them was measured |
| `choice` | `criteria`: each option to its description or null | `criteria`: each option to its description, the empty string where there is none |
| `score` | `criteria`: the levels' descriptions in order | the same list |
| No instructions | allowed | the question's name is sent as its instructions, as for OpenAI's |
| JSON in a description or instructions | allowed | sent as its JSON text |
| `store` | none | **never sent:** the API refuses it ("Unknown parameter 'store'.", measured) and stores nothing |

**What is refused before sending,** in the words the other types use: a `box` question ("This server does not accept: box questions."; the API has no box, and its own refusal is "The value 'box' is not supported for 'type' at 'questions.where'. Supported values: 'choice', 'noul', 'score'.", measured), any other kind it has no name for, and `keep_alive` ("This server does not accept: keep_alive."). The Decisions tab holds **Run** back before that for a box ("This model cannot answer box questions.") and for more than 1,000 questions ("This model takes at most 1000 questions.").

**The answer** (`decision_answer`) is already System One's shape, `answers` by question name: a `noul` with its probability of yes under `noul` and a `confidence` (the larger of yes and no: a WebP answered no had `noul` 0.13 and `confidence` 0.87); a `choice` with the option chosen, `probabilities` by option and a `confidence`; a `score` with its value, `probabilities` and `legend` by level and a `confidence`. They are handed on as they came. The usage's `total_input_tokens` and `total_output_tokens` become `input_tokens` and `output_tokens`, the ones `decision.parse_result` reads; the rest of the usage (`total_tokens`, `input_tokens_by_modality`) is kept beside them. Only input is charged; an image was 1,089 tokens. A reply with no `answers` map fails as on every type ("The response has no answers."). A question asked and not answered, and an answer of the wrong kind or out of its range, are left for the reading, as on OpenAI's type: the first is shown as missing, the others as "The answer is not valid for this question.", with what the host sent kept.

**Errors** are the type's own (`explain`, [Errors](#errors)): the API's own words for a request it refuses (400, `invalid_request`), a wrong key, an unknown model, a rate limit (429), and a safety block by its code, "The host blocked this request or its reply (*code*)." (from the documentation; not provoked). The wait is 120 seconds, the default of `decide`'s `timeout`, which the decision run does not change.

**Not built:** audio, video and PDF as a decision's input (the API takes them by the documentation).

| Real check (the lead's) | Result | Charged, by list price |
| --- | --- | --- |
| One decision of the three kinds with one image, from the Decisions tab's own request, through the application's decision run on a scratch store (`run.sh N gemini gemini-decision-1 g`) (2026-12-13) | The run completed in 1.7 seconds. The picture of a red square was judged red at 0.93; the choice was `red` at 0.97; the score 1.99 of 2 with its legend. 1,319 tokens read (230 of text, 1,089 for the picture), none written. One `POST /v1beta/decisions` with no `store`, and the model list read twice. No key in the log. | under $0.01 |

## Not in this type yet

Caching asked for and the count call (WP-251, WP-252). A PDF given by a tool and another kind of document. `generateContent`, stored interactions, OAuth, Vertex AI.

## Checked against the real API

Made by the lead on 2026-12-13 through Tureen's own engine on a scratch store, as for the Anthropic type: on `gemini-3.5-flash-lite` with thinking on, and again on `gemini-3.5-flash` at `high`. Every request held `store: false`. No key is in either log.

| Check | Result | Charged, by list price |
| --- | --- | --- |
| A chat of two turns | Complete on both models. The first reply's thought was carried and sent back with the second request (one thought sent). On Flash at `high`: 537 and 492 thinking tokens, in the output's count. | under $0.01 |
| A comparison, the model in two columns | Both columns complete; each reply kept its part, nothing sent back (one request each). | under $0.01 |
| A model-to-model conversation of two turns | Complete; each reply kept its part; nothing carried across the two people, as built. | under $0.01 |
| An agent's run of several calls (`ls`, `read`, `read`, then the answer) | Complete on both: four requests, each reply's thought carried, and 1, 2, then 3 thoughts sent back; no request refused, nothing resent, the fixed word never needed. | under $0.01 |
| The model list | Read once for a chat and a comparison, with the model's entry once for its details; none before an agent's or a conversation's request. | nothing |
| The builder's nine questions and the review's orders (`g6.py`, `g7.py`) | 65 requests; see the results page. | $0.02 |
| Total | | about $0.04 |

Measured before the build (WP-242): 230 requests, about $0.11, the two images among them.

## Translations

Three strings were added to the template and the 14 catalogues: "Google Gemini", "Google Gemini requires {0}." and "The host blocked this request or its reply ({0})." They are machine translated and have not been reviewed by native speakers.

WP-254's eight strings are listed on the Anthropic type's page; "Search suggestions from Google" is shown for this type alone.
