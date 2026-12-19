# Anthropic host type

Built on 2026-12-13 as WP-244 of step 10, on the branch `agentic-architecture-step-10-subagents`. It follows the other host types of [Multiple model providers](multiple-providers.md) and is modelled on the [OpenAI host type](openai-provider.md). What the API does was measured first, in WP-242. WP-244 changed no schema; [WP-245](new-features/development/step-10.md#wp-245-anthropics-refusals) (refusals and the fallback, below) brought it to version 34 with one column on `hosts`.

## Summary

The host type **Anthropic** (`anthropic`, `src/providers/anthropic.py`) is Anthropic's own Messages API at `https://api.anthropic.com`. It has a fixed address and needs a key. It is listed last in the host editor, after OpenAI, with a link to `https://platform.claude.com/settings/keys`. It is paid by type.

| Interaction type | On an Anthropic host |
| --- | --- |
| Chat, comparison, model conversation, agent runs | Yes, through the Messages API (`POST /v1/messages`), always streamed |
| Knowledge collections (embeddings) | No: the API has none |
| Images | No |
| Decisions | No: there is no decision model, and none is made up from a chat model |

Every view goes by the type's `Capabilities`: thinking levels, structured output, tools, thinking text, what a reply carries (`carries_reasoning`), and whether another model may answer a declined request (`refusal_fallback`). No source outside `src/providers/` names the type.

Tureen speaks to the API through its own `Transport`, with no library of Anthropic's.

## Headers

- `x-api-key`: the host's key, read when a request is sent (`Transport`'s `prepare` hook), never logged; the transport takes it out of any error's words.
- `anthropic-version: 2026-10-21` on every request, the list's too.
- `anthropic-beta`, comma-separated, built from a list: `thinking-binding-controls-2026-08-01` on a request whose thinking is on and that may send back what a reply carried; `server-side-fallback-2026-07-01` on every list and entry request, and on a chat request that asks for a fallback (below). Nothing else yet.
- A redirect is not followed, so the key reaches no other address.

## The model list

`GET /v1/models?limit=100`, then `&after_id=<last_id>` while `has_more` is true (at most 50 pages). One model is `GET /v1/models/{id}`. No table of models is kept: everything comes from each model's entry.

| Tureen's detail | From |
| --- | --- |
| `context_length` | `max_input_tokens` |
| `max_completion_tokens` | `max_tokens` |
| `vision` | `capabilities.image_input.supported` |
| structured output (`supports.structured_output`) | `capabilities.structured_outputs.supported` |
| thinking and its levels | `capabilities.thinking.types` and `capabilities.effort` |
| the digest | the id and `created_at` |

`tools` and `completion` are given for every model. A model whose entry has no thinking tree is read with care: no thinking control, no images, no structured output, and the limits the entry gives, if any. The display name is not kept: no view shows one.

A request needs its model's entry, since its thinking and its cap depend on it. Every entry the list reads, and each one a look at one model (`GET /v1/models/{id}`) reads, is kept for 300 seconds, by host, key and model; a chat after the list asks for nothing more. An entry older than that is read again before the request. Where that read fails for any reason but a stop, the entry held is used. With nothing held, the chat fails as the read did (a 404: "The host has no such model, or this key may not use it: …"). The entries are kept in memory only.

## Thinking

Off, On and the levels are offered by model, from the tree alone. The tree was right for all 13 models over 143 requests (WP-242).

| Setting | Sent |
| --- | --- |
| Model default, or On | `thinking: {type: "adaptive", display: "summarized"}`, no effort |
| Low, Medium, High, Max | the same, with `output_config.effort`; each offered where `effort.<level>.supported`. Tureen has no `xhigh`. |
| Off | `{type: "disabled"}` where `disabled` is supported; else `{type: "between_tools"}` where that is (Sonnet 5.5), with no effort; else not offered |
| On, for a model with `enabled` and no `adaptive` | `{type: "enabled", budget_tokens: N}`, N half of the `max_tokens` sent; under 2,048 tokens of cap, `{type: "disabled"}` for that request |
| Model default, for such a model | `{type: "disabled"}` |

Thinking left out of a request still thinks on the newest models, so the field is always sent to a described model. A model the list does not describe is sent none, and only its default is offered.

**Model default asks for adaptive thinking with a summary on every model that has it**, also where the model's own default is no thinking (Opus 4.8, Opus 4.7, Opus 4.6, Sonnet 4.6): Tureen's "model default" is the host's way of thinking, not the model's own setting. Off is how to have none.

The models as the list gave them on 2026-12-13:

| Model | Context, output | Offered | Off sends |
| --- | --- | --- | --- |
| claude-fable-5-2, claude-fable-5-1, claude-fable-5 | 1,000,000, 128,000 | On, Low to Max | not offered |
| claude-opus-5-5 | 1,000,000, 128,000 | On, Low to Max | not offered |
| claude-sonnet-5-5 | 1,000,000, 128,000 | Off, On, Low to Max | `between_tools` |
| claude-haiku-5-5, claude-opus-5, claude-sonnet-5, claude-opus-4-8, claude-opus-4-7 | 1,000,000, 128,000 | Off, On, Low to Max | `disabled` |
| claude-opus-4-6, claude-sonnet-4-6 | 1,000,000, 128,000 | Off, On, Low to Max (their `xhigh` is not offered) | `disabled` |
| claude-haiku-4-5-20251001 | 200,000, 64,000 | Off, On (a budget) | `disabled` |

The reply's thinking is shown from `thinking_delta`, which is a summary; each block is a paragraph of its own. The summary may be empty.

## Requests

`POST /v1/messages`, streamed, with these fields:

- `model`, and **`max_tokens` always**: the request's Maximum output tokens where it is a positive number (an agent's run gives the cap [WP-240](new-features/development/step-10.md#wp-240-the-output-cap-worked-out-for-each-model) works out), else the model's own most from the list, else 8,192. "0: no cap is sent" cannot hold here: the API refuses a request without one. A Maximum output tokens above the model's own most is sent as it is, and the API refuses it in its own words, which name the field; the model's most itself is taken (measured).
- `system`: the system prompt, apart from the messages, as one text block with a cache marker (below).
- `messages`: the history as content blocks (below).
- `thinking` and `output_config.effort`, as above.
- `output_config.format`: `{type: "json_schema", schema}` for structured output. The schema sent is a copy made fit for the API: `additionalProperties: false` on every object that lacks it, at any depth, and `minimum`, `maximum` and `maxItems` taken out; each is refused otherwise (measured). Tureen checks the reply against the person's own schema, as for every type.
- `stop_sequences`: the stop words.
- `tools`: `{name, description, input_schema}` from Tureen's definitions as they are. No `strict` (it refuses eight of Tureen's 15), and no `tool_choice`: the choice is the model's. Where there is no system prompt, the last tool has a cache marker (below).

**Left out** (`left_out`, shown as such in the options panel): Temperature, Top P and the seed. Top K, Min P, the context size, model retention and log probabilities are not offered by the type's `Capabilities`. Each is refused before sending if it is asked for.

**JSON without a schema** is refused before it is sent: "*host* takes structured output only with a JSON schema: it has no JSON mode." The API has no JSON mode (`json_object` is refused).

### The history

- Text, and images as base64 `image` blocks, in a user message and inside a call's result.
- A reply's calls are `tool_use` blocks, with the model's own ids, or ids numbered as on the other types where a stored call has none.
- **A history made on another host is made fit as it is sent** (measured, WP-242's `a8.py`). A call's id must match `^[a-zA-Z0-9_-]+$` and be unique within its reply; the same id in two turns is taken. An id that fits and is the first of its reply is sent unchanged. In any other, each other character becomes `_` (`functions.get_weather:0` becomes `functions_get_weather_0`), and one that is then empty or already used in that reply has a suffix, `_2`, `_3` and on, that makes it unique. The result of a call is sent with the same id as its call. The history in Tureen keeps the ids as they were.
- **Text of spaces alone is left out**, in a user message and in a reply: the API refuses an empty text block and one of spaces alone. A user message left with nothing is sent as the text `(empty)`. A reply left with nothing is sent with empty content, as before.
- A call's name the tools sent do not list, calls in the history with no tools sent, and a result of the empty string are sent as they are: the API takes each.
- **A history that ends with a reply is refused by the API** ("This model does not support assistant message prefill."). Tureen sends it as it is and shows the API's words: no view of Tureen sends a history that ends so.
- **Each reply's results are gathered into one user message right after it**, in the order of its calls, before anything else of the user's. **A call with no result in the history is answered by the provider** with `is_error: true` and "This call was not run, and has no result.", since the API refuses a call left open. Tureen's history has no mark of a call that failed, so `is_error` is set only there: a result the history does not mark as failed is never sent with `is_error`, even where its text says the call failed.
- Two user messages in a row are sent as two, a reply with calls and no text, a reply with empty content, and a history that begins with a reply are sent as they are: the API takes each (measured).

### The stream

- `text_delta` is the reply's text; `thinking_delta` its thinking.
- A call is whole at its block's end, from its `input_json_delta`s. Arguments that do not parse are handed on as text, as the other types hand them on, for the loop's malformed-call path.
- `message_delta` gives the stop reason and the usage; `message_stop` ends the reply. A stream that ends after a stop reason with no `message_stop` still ends the reply with that reason. A stream that ends before a stop reason, and a body of no event at all, is reported by the caller as one that ended early ("Response ended before completion.").
- `ping`, and any event, block or delta of a type not known, is skipped.
- An `error` event is the request's failure, in the same words as an HTTP error of that type.

**Stop reasons.**

| `stop_reason` | Tureen's `done_reason` |
| --- | --- |
| `end_turn`, `stop_sequence`, `pause_turn` | `stop` (`pause_turn` comes only with the server's own tools, which are not sent) |
| `tool_use` | `tool_calls` |
| `max_tokens`, `model_context_window_exceeded` | `length` |
| `refusal` | the request fails with the failure code `refusal`: "The model declined to answer (category: *category*)." from `stop_details.category`, or "The model declined to answer." where none is given (below). |

**Figures on the last chunk**, kept with the reply's figures:

| Figure | From |
| --- | --- |
| `prompt_eval_count` | `input_tokens + cache_creation_input_tokens + cache_read_input_tokens` (the API's `input_tokens` leaves out what was cached) |
| `prompt_eval_cached_count` | `cache_read_input_tokens` |
| `prompt_eval_cache_write_count` | `cache_creation_input_tokens` |
| `eval_count` | `output_tokens`, which holds the thinking |
| `eval_reasoning_count` | `output_tokens_details.thinking_tokens` |
| `reasoning_dropped_count` | the blocks the host dropped (below), where any was |
| `reasoning_resent_count` | 1 where the request was sent again without what it carried (below) |

The reply's usage (`usage_of`) has no `reasoningTokens` for this type: `eval_reasoning_count` is kept with the reply's figures and not given to the usage.

Each count is kept where it is a whole number, a zero among them, as the cached count's zero always was; the written one only where it is zero or more. The written count goes to the usage as `cacheWriteInputTokens` where it fits beside the cached count within the prompt's (the two are disjoint), and to the reply's figures as "Written to cache: *n* tokens" only where it is above zero; "Cached: 0 tokens" is shown as before.

**A reply cut off as it reasoned** may have no thinking text at all, since a summary may be empty. `chat_run.cut_reasoning` takes a reply with no text, no call, a done reason of `length` and either reasoning text or `eval_reasoning_count` above zero, so [WP-241](new-features/development/step-10.md#wp-241-a-reply-cut-off-as-it-reasoned)'s rule holds here; `said_nothing` does not call such a reply empty.

## Prompt caching

**Always on, for every model, with no switch** (the user's choice, 2026-12-17, knowing that a request alone pays a quarter more on the input it writes to a cache). [WP-251](new-features/development/step-10.md#wp-251-prompt-caching-for-every-host-that-takes-it).

- **What is marked:** `cache_control: {"type": "ephemeral"}`, five minutes; never the hour.
- **Where, by one rule:** at the end of the system prompt, its one block (a system prompt of spaces alone is not sent, nor marked); and at the end of the history, the last block of the last message. Two markers at most, of the four the API takes. Where there is no system prompt, the last tool definition is marked in its place where there are tools; with neither, the history's marker alone.
- **Never on a thinking block** (`thinking`, `redacted_thinking`), **nor on a text block that is empty or of spaces** (the API refuses it): the nearest block before it in that message that can take one is marked instead; where none can (a reply of thinking alone, a reply that said nothing), there is no history marker. A user message sent as a string is made one text block to take it. A call's result is marked on its `tool_result` block, not inside it.
- **A marker that moves with each request drops no bound thinking block** (measured, WP-242's `c2.py`: `input_transformations` empty on each of three requests with `drop_block`), and each request read all that came before it.
- **What is read back:** `cache_creation_input_tokens` as `prompt_eval_cache_write_count`, and `cache_read_input_tokens` as before (above). Where the model's details list a price for writing to a cache (`input_cache_write`), a reply's cost counts the tokens written at it; this type's list gives no prices, so a reply's cost here is not known.
- **By the documentation, not measured:** the host looks back about 20 blocks from a marker for an earlier cache entry, so a reply with ten or more calls at once (each call and each result a block) may leave its next request reading only the system prompt from the cache.
- **A request sent once is written and never read:** an agent's summary of its history, `generate_text`, a comparison's column. Each pays a quarter more on its input for a cache nothing reads, by the user's choice of always on.
- **The least that caches** is between 441 and 570 tokens on Haiku 5.5 (measured); a shorter prefix is sent without a word and without a cache.
- **What ends what a cache can read** in Tureen's own history: a note joined to a message that comes to stand beside it later, the words of a cancelled round in another language, and a turn's knowledge passages, which are on its message in its own run only, so the next turn reads only the system prompt from the cache (measured; [Left open](new-features/development/step-10.md#left-open) 37). An agent's run sends each request's tools, system prompt and earlier messages again the same, which a test holds.

**For the lead's real check** (an agent's run of five turns; tokens read from the cache from its second turn):

| run | request | written | read | charged | charged without |
| --- | --- | --- | --- | --- | --- |
| `claude-haiku-5-5`, 2026-12-17 | 1 | 1,782 | 0 | $0.000260 | $0.000243 |
| `claude-haiku-5-5`, 2026-12-17 | 2 | 134 | 1,782 | $0.000060 | $0.000222 |
| `claude-haiku-5-5`, 2026-12-17 | 3 | 112 | 1,916 | $0.000058 | $0.000233 |
| `claude-haiku-5-5`, 2026-12-17 | 4 | 111 | 2,028 | $0.000059 | $0.000244 |
| `claude-haiku-5-5`, 2026-12-17 | 5 | 110 | 2,139 | $0.000094 | $0.000277 |
| the run | all five | 2,249 | 7,865 | **$0.000530** | **$0.001218** |

Two runs of the same task through Tureen's own engine, the second with the markers taken out of each request; an agent listing a folder and reading three files, a call in each reply. The API gives no cost: these are the usage at the model's listed prices ($0.10 in, $0.50 out, $0.125 written and $0.01 read per million tokens). Each request after the first read all that the one before it sent and wrote only what was new.

## Refusals and the fallback

Built as [WP-245](new-features/development/step-10.md#wp-245-anthropics-refusals).

**A refusal.** A reply whose `stop_reason` is `refusal` is the request's failure, by the stop reason alone (`stop_details` may be null, and its category is only used for the words). The provider raises `Declined` (`src/providers/transport.py`), whose failure code is `refusal` (`REFUSAL`, given by `failure_code`), for every type that ever raises it. What streamed before stays in the reply as it was written; the reply ends failed; nothing it carried is written. In a chat's turn and a single response the turn fails with the code; in a comparison the column fails with it and the other columns go on; a model-to-model turn fails as any turn does, in the words, and is retried by hand; an agent's run fails at once with the code, is not asked again as a failed request is, and tells the model nothing. `tureen chat` and `tureen run` print the words and end with status 1.

**The switch.** A host type that can let another model answer says so in `Capabilities.refusal_fallback` (true for this type alone). A host keeps its own switch in `hosts.refusal_fallback` (schema version 34, on by default, for new hosts and for every host an upgrade finds). The host editor shows it, "Let another model answer a declined request", only for a type with the capability; the engine's host calls take and give it as `refusalFallback`, and the settings file carries it (optional, so a file made before it changes nothing). The provider is given the switch by the registry (`connection(host)`), as it is given the host's address and key.

**When it is asked for.** With the switch on and the model's entry naming at least one model in `allowed_fallback_models`, a chat request sends `fallbacks: "default"` and the beta `server-side-fallback-2026-07-01`; otherwise neither. The entry holds that list only when it is read with the beta, so every list and entry request sends it. Measured in WP-242: Fable 5.2 names three models, Opus 5.5, Fable 5.1 and Fable 5 two, Sonnet 5.5 and Opus 5 one, the others none. A model with none is never sent the field, whatever the switch.

**What is read.** Another model answered where the stream has a `fallback` content block (`{"from": {"model"}, "to": {"model"}}`), or, with no block (a later turn that stays with the model that answered), where `usage.iterations` holds an entry of type `fallback_message`. The model that answered is `message.model` in `message_start`, or the block's `to.model`. On a `fallback` block, the text that came before stays in the reply; the calls and the carried blocks before it are dropped, since the attempt they belonged to was declined. A reply another model answered carries nothing (no carried part is written), since its blocks belong to that model.

**What is shown.** The reply's last chunk holds `answered_by`, the id of the model that answered, where that is not the model asked. It is kept with the reply's figures (`records.METRIC_KEYS`) and shown at the end of the figures' line as "Answered by: *model*" under a chat's reply, a comparison's column and a model-to-model turn. Replies keep no model of their own in the run log (the run's target holds it), so the figures are where it is kept.

**Not counted.** The usage at the top of the reply is the attempt that made the message, and that is what Tureen counts. A declined attempt before it is billed by Anthropic but is not counted in the reply's figures or a run's usage; its tokens are only in `usage.iterations`, which is not read for counts.

## What a reply carries

The type takes back what its replies carried ([WP-243](new-features/development/step-10.md#wp-243-reasoning-carried-between-turns)): `carries_reasoning` is true, `carries_past_summary` false, so nothing made before an agent's latest summary is sent after it (measured: such a block fails the request).

- **Each `thinking` block of a reply is one carried part,** whole and unread: the block as JSON, its summary and its `signature`, with where it stood: before the text, or with the call it came before. A `redacted_thinking` block is kept the same way. Each goes back at the same place in the reply's content: the blocks before the text first, then the text, then each call after its own blocks.
- **A block after the reply's text began and before no call is not carried**: thinking between two blocks of text, or last in a reply with text. The history has no place for it that keeps its order. A block before a call is carried with that call, also after text; blocks before the first text are carried as before, and so are the blocks of a reply with no text at all.
- **`drop_block` on every request whose thinking is on** (`adaptive` or `enabled`): `thinking.block_binding = {prefix_mismatch_behavior: "drop_block"}` with the beta's header. A block is bound to everything before it, the system prompt and the tool list among them; a change before it would fail the request, and with `drop_block` costs the reasoning after the change instead. Decided by the user on 2026-12-13.
- **A request whose thinking is off** (`disabled`, `between_tools`) sends no carried part and no binding: the API refuses the binding there on every model, and takes every block left out.
- **A drop is said** in `message_start` (`message.input_transformations`, entries of type `thinking_dropped`) and counted in `reasoning_dropped_count`.
- **A request refused for what it carried is sent once more without any.** A block works only in the account that made it, and a host's key can change in place (same host id), which the filter cannot see. Where a request that held carried parts is refused with HTTP 400 before anything streamed (and not as too long), it is sent once more with every part left out and no binding, and `reasoning_resent_count` says so. A second refusal is the request's failure, in the API's words. Never more than one resend, and never for a request that held no part.
- **What was refused is not carried again.** After a request that held carried parts was refused and then taken without them, a fingerprint (SHA-256) of each part it held is kept, and those parts are left out of every later request: each later request of the same history is sent once. A block made after it is carried as any other. The fingerprints are in memory only, at most 4,096 (all forgotten when more would be kept), and are forgotten with the model entries (`forget_models`).
- **No joining change.** An agent's note to the model is only ever joined at the tail of the history, after every block, so no carried block is moved by it. Left open 37 moves to [WP-251](new-features/development/step-10.md#wp-251-prompt-caching-for-every-host-that-takes-it).

## Web search by the host

[WP-254](new-features/development/step-10.md#wp-254-web-search-by-the-host). The host searches as the model answers, where the model's list entry says it can (`capabilities.server_tools.web_search.supported`, read into `supports.web_search`; every model listed on 2026-12-13 said so) and the request offers it: a chat whose switch "Let the host search the web" is on, or an agent's session with the tool `web_search` on. Tureen's own tools stay as they were.

- **Sent:** `{"type": "web_search_20250305", "name": "web_search", "max_uses": N}`, first among the tools, by one rule in every request that offers it. The older tool on purpose: the newer one (`web_search_20260318`) runs the search inside the host's code tool, which Tureen cannot show or carry (measured: `out/anthropic-search-stream-2.json`). `N` is one number for the whole run: the run's Maximum tool calls setting where it is below 5, at least 1, else 5 (`tools.host_search.MOST`), in a chat and an agent's run alike. Not what is left: measured (`s3.py`, results.md "Added for WP-254's review"), the same reply sent back with a `max_uses` other than the one it was made with dropped both its thinking blocks (`prefix_binding_mismatch`), and a changed tool list would end the cache's prefix at every request. The search is still withheld from the next request once the run's count is spent; a reply that made more searches than were left has them all counted. The page-fetch tool is not offered.
- **Beside structured output:** taken (measured, `output_config.format`): the model searched once and answered in the schema.
- **The cache's marker** (WP-251) stays where it was: on the system prompt, or where there is none on the last function tool; never on the search's entry, which goes first. A request whose only tool is the search, with no system prompt, marks only the history's end.
- **Read:** a `server_tool_use` block (its `id`, `input.query`, which streams as `input_json_delta` after an empty `input`), and its `web_search_tool_result` (whole in `content_block_start`, its `tool_use_id`; `content` a list of `web_search_result` with `title`, `url`, `encrypted_content` and `page_age`, or an error object `web_search_tool_result_error` with its `error_code`, read as a failed search). Each search goes on the last chunk as `searches` (`{query, results: [{title, url}]}`, or `error`); a search with no result block is `no_result`. A text block's `citations` (in its start, or as `citations_delta`) give the reply's sources, each address once, in the order first cited, with its title (`sources`). Measured: the model may write its query under another name; the host then refuses it (`invalid_tool_input`) and the search names no query.
- **The count:** `usage.server_tool_use.web_search_requests`, as `web_search_count` where above zero, shown as "Web searches: N" with the reply's figures. No price is put on it: the host charges for each search beside the tokens, at a price Tureen does not read.
- **A pause:** `stop_reason: pause_turn` (the host stopped a long turn) is sent again at once with the reply so far as the assistant's message after the request's own, whole as it came, its tools unchanged (a changed `max_uses` drops the thinking carried); at most 5 times (`PAUSES`), and no more once the turn's searches reached what was left of the run's count when the turn began (handed to the provider beside the entry as `left`, `providers.SEARCHES_LEFT`, read and never sent). The person sees one reply; the usage of each response is added up (input tokens too, since each was charged), so a paused turn's prompt count is the sum of its requests'.
- **Back:** the search's blocks are carried beside the thinking blocks, by the mechanism of WP-243 (the part's `type` is the block's), whole, `encrypted_content` with each result (measured: a result without it is refused, `out/anthropic-search-back-result-without-encrypted.json`), in the order they came, and only to the host, type and model that made them (`carried_for`). Measured, all taken: thinking, the search, its result, thinking, then the reply's text (`out/anthropic-search-back-carried-then-one-text.json`); the same with the search no longer offered (`…-tool-gone.json`); and with thinking off, the search's blocks alone before the text (`out/anthropic-search-back-search-blocks-no-thinking-tool-gone.json`). So they go with thinking off too, and when the search is no longer offered. A model's change gives none. The rule of placing is the thinking blocks' (above), with one more: search blocks after the text began are carried wherever they come, in the order they came, before the call that follows them, else before the text (with any thinking among them); thinking alone there is still not. A `server_tool_use` with no `web_search_tool_result` in the turn (a turn that ended paused, cut at `max_tokens` or stopped) is never carried: the log has it as a search that came to nothing. A switch to another model (`fallback`) keeps the searches made before it: they were made, and are counted and logged; nothing of such a reply is carried.
- **In the log:** each search is written after the reply as a call of `web_search` with its result (its query the argument; each title and address found, then that what the sites hold is theirs), counted against Maximum tool calls. Asked once for the run per Network access before the first request that offers it. Nothing of what the log keeps goes back as a call: what the host wants back goes as the reply carried it. The stuck check leaves these calls and the permit out (they are not the model's calls). What is kept of a reply: its first 50 sources, each title cut to 300 characters, no address longer than 2,000.
- **Not counted, said plainly:** a reply stopped by the person, or one that failed before its end, has its searches neither counted nor logged, though the host charges for them; a request tried again may search again.
- **Not measured (from the review):** after a search, the context's measure runs high for one request: the reply's prompt count holds what the search read, and the carried blocks are counted again in the next estimate.

| Check (for the lead) | Result | Charged |
| --- | --- | --- |
| `claude-haiku-5-5`, 2026-12-17, the harness's mode `i`: a chat of two turns with the switch on, then an agent's run with the tool on | All three runs completed. Each asked once ("Allow Anthropic to search the web…"). Chat turn 1: one search, counted (`web_search_count` 1), written to the log as one call, four parts carried (two thinking blocks, the search's call and its result); one source kept (in a first run, before the fix round, the model named its source in its own words and cited none, and none was kept). The tool went as `max_uses: 5` with every request. Turn 2, asked not to search: no search, **the four parts sent back, nothing dropped or refused,** 11,692 of 11,938 prompt tokens read from the cache. The agent's run: one search, one call in the log, one source kept. | About $0.03 a time, run twice (before and after the fix round): two searches at $0.01 and about 42,000 input tokens |

## A PDF attached to a chat

[WP-253](new-features/development/step-10.md#wp-253-a-pdf-attached-to-a-chat). A PDF goes to a model whose list entry says it reads one (`capabilities.pdf_input.supported`, read into `supports.documents`); `Capabilities.documents` is true for the type, narrowed by each model's details. A model the list does not describe is taken by the type's record. Every other host type reads none.

- **Sent:** `{"type": "document", "source": {"type": "base64", "media_type": "application/pdf", "data": …}}`, before the message's text and its images, as the documentation asks ("Place PDFs before text"; measured taken in WP-242, `out/anthropic-pdf.json`). A provider is given a message's PDFs as `documents` beside `images`, each its base64 and its pages; never among the images. A PDF goes again with every later turn, as an image does. The prompt cache's marker (WP-251) goes on the message's last block, which is the document where the message has no text.
- **Its pages** are counted once, with pypdf, when it is attached (the composer, `tureen chat --document`), and again by the daemon as it stores the file, whose count is kept (`artifacts.pages`, schema 35); a file the daemon cannot read is kept with none, counted as one page.
- **Limits, checked before sending, in words:** 600 pages in one request, summed over every PDF of the chat, and 100 where the model's context (`max_input_tokens`) is under 1,000,000 tokens or not known (by the documentation, not measured: `MOST_PAGES`, `NARROW_PAGES`, `WIDE_CONTEXT`); what the PDFs and images of a request hold as base64, at most 128 MB (by the documentation, `MOST_REQUEST`). One PDF holds at most what an image may (`sent_files.IMAGE_BYTES`), checked where it is attached. A PDF with a password, a broken one, or a file that is not a PDF by its first bytes is refused where it is attached.
- **The context's measure:** 1,600 tokens a page (`PAGE_TOKENS`, `Capabilities.page_tokens`), from the measured 3,185 input tokens for the two pages of WP-242's file, about 1,580 a page; the documentation gives 1,500 to 3,000 text tokens a page and an image of at most 1,568. The bytes are never counted.
- **A model that reads none:** the composer offers no PDF and refuses one pasted ("This model does not read documents."); a turn that attaches one is refused before sending ("Remove the PDFs or select a model that reads documents to send."); a later turn on such a model leaves the history's PDFs out, and the reply says "Earlier PDFs were left out: this model does not read documents."

- **Refused, said plainly:** every encrypted PDF is refused where it is attached, one with only an owner's password too (pypdf reads such a file as encrypted). A PDF stored with no count (kept before version 35, or one the daemon could not read) is counted when it is first read to be sent and the count kept; one of the turn's own that cannot be read fails the turn in words before the host is asked, an earlier turn's is left out.
- **The daemon counts** the pages of every artifact stored with a PDF's type, whoever wrote it, with no bound of its own on the time it takes: the files are the person's own, as a knowledge import's are.
- **Said where left out:** in the window and by `tureen chat`; an agent's session and `tureen run` print no such notice.

| Check (for the lead) | Result | Charged |
| --- | --- | --- |
| `claude-haiku-5-5`, 2026-12-17, the harness's mode `h`: a chat of two turns, the first carrying the PDF of two pages and asking what colour the heron is and how much the kettle holds, the second asking which page spoke of the kettle | Both turns completed. The store kept 2 pages. Turn 1: "The heron is grey, and the kettle holds 3 litres."; estimated 3,226 tokens, counted by the host 3,196. Turn 2, with no attachment: the PDF sent again in its place, "Page two."; estimated 3,252, counted 3,240, of which 3,192 read from the cache. One `document` block in each request. | Under $0.001 |

## Errors

The body is `{type: "error", error: {type, message}}`, with no code. Each is read by `error.type`, else by the status:

| `error.type` (status) | Shown |
| --- | --- |
| `authentication_error` (401) | "The server rejected the API key, or requires one. Edit this host to check its API key." |
| `permission_error` (403) | the API's own words |
| `not_found_error` (404) | "The host has no such model, or this key may not use it: *the API's words*" |
| `request_too_large` (413) | the API's own words; too long for the context (`too_long`), so an agent's run summarises and tries again |
| `invalid_request_error` (400) "prompt is too long: …" | the API's own words; too long (`too_long`), by the pattern every type has |
| `invalid_request_error` (400), any other | the API's own words, which name the field |
| `rate_limit_error` (429) | "The server reported a usage or rate limit. Try again later." |
| `overloaded_error` (529), `api_error` (500) | "The host is busy or could not answer. Try again later." |
| any other | the API's own words |

`retry-after` is not read or shown: the transport gives a provider's words no header, and a request is not retried by the type.

The API's words are shown as they come. A key they hold, in an HTTP error or in a stream's `error` event, is replaced by `[redacted]` before any caller sees it. A redirect is never followed, so the key never goes to another address: it is the request's failure.

## Not in this type yet

The count call (WP-252). A PDF given by a tool, another kind of document, and a PDF's text for a model that reads none. The newer search tool, the page-fetch tool and the code tool. A cache kept for an hour. Sign-in without a key, Claude through a cloud company, batches, files, the server's own compaction and memory.

## Checked against the real API

Made by the lead on 2026-12-13 with `claude-haiku-5-5`, through Tureen's own engine on a scratch store (the real `Runtime`, the real registry, a key held in memory for the session), each kind once with thinking on and once at the level `max`, since at plain "on" the model chose not to think for most of these questions.

| Check | Result | Charged, by list price |
| --- | --- | --- |
| A chat of two turns | Both complete. At `max`: each reply thought (2,638 and 1,964 thinking tokens) and wrote one carried block; the second request gave the first's block back (its prompt 2,869 tokens against 217 without it), nothing was dropped, nothing was sent again. | $0.003 |
| A comparison, the model in two columns | Both columns complete, `stop`, 115 and 113 tokens. | $0.0001 |
| A model-to-model conversation of two turns | Both turns complete. At `max` each turn wrote one block; none is given back within two turns, as each participant has spoken once. | $0.001 |
| An agent's run: `ls`, `read`, `read`, then the answer | Complete in four requests. At `max` the first reply's block went back with each of the next three requests, with the call it came before, and the last reply wrote another; nothing dropped, nothing sent again. Prompt 1,773 to 2,270 tokens. | $0.001 |
| The model's entry | One `GET /v1/models` and one `GET /v1/models/{id}` for a run, by the catalogue; the type asked for nothing more. | — |
| Total | 20 replies, 2 list and 4 entry requests | under $0.01 |

Measured before the build and for its review (the requests, and what each showed, are in the step's results page): 529 requests, $0.08.

**For the lead (WP-245):** one chat request on a model whose entry names a fallback, with the host's switch on (the default), sent once: the API takes `fallbacks: "default"` with the beta and the reply completes. No refusal is provoked.

| Check | Result | Charged, by list price |
| --- | --- | --- |
| A chat of two turns with the host's switch on, on `claude-sonnet-5-5` (its list entry names `claude-sonnet-5`) | Both complete. Each request held `fallbacks: "default"` and both betas in one header (`thinking-binding-controls-2026-08-01,server-side-fallback-2026-07-01`); the list and the entry requests held the fallback's beta. The model asked answered, so no `answered_by`. On `claude-haiku-5-5`, whose entry names none, nothing was asked. No refusal was provoked. | $0.004 |

**Not checked on the real API:** a refusal, a fallback that answered, a block dropped inside Tureen (each scripted in the tests from a kept reply), a request sent again after a refused block (scripted; the refusal itself was measured), an image in a chat through the engine (the block's shape was measured), structured output through the engine (measured as a request), `request_too_large`.

## Translations

Seven strings were added to the template and the 14 catalogues: "Anthropic", "Anthropic requires {0}.", the not-found, busy and JSON-mode sentences, and the two refusal sentences. WP-245 added three: "Let another model answer a declined request", its subtitle, and "Answered by: {0}". They are machine translated and have not been reviewed by native speakers.

WP-254 added eight, shared with the Gemini type: "Web search by the host", the question of Network access for it, "Web searches: {0}", "Let the host search the web" with its subtitle, "Web sources", "Search suggestions from Google" and "The search found nothing." Machine translated, not reviewed.
