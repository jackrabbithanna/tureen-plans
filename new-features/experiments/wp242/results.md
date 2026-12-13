# WP-242. The two APIs, measured

Measured on 2026-12-13 by the lead, from this folder, through Tureen's own `Transport` (`src/providers/transport.py`, loaded by path on the host's Python). Every request and reply is kept in `out/` with no key, request id, organisation or account in it. The key is read inside the transport's `prepare` hook when a request is sent, and is never printed.

- **Anthropic:** 276 records, `claude-haiku-5-5` for every point but the levels table, which sent one tiny request to each of the 13 models for each level.
- **Google:** 230 records, `gemini-3.5-flash-lite` for every point but the levels table, the embeddings, one decision and two images.

The scripts: `probe.py` (the harness), `a1.py` to `a5.py` (Anthropic), `g1.py` to `g5.py` (Google), `spent.py` (the totals). `tureen-tools.json` is Tureen's 15 tool definitions as the registry writes them.

## What changes a decision

These go to the user before WP-243, or to a later package's start. Each is set out again below.

1. **On Anthropic a thinking block is bound to everything before it: the messages, the system prompt and the tool list.** A note that is in one request and gone from the next makes the request fail (HTTP 400), as does a tool turned on or off, a tool's description changed, or one word of the system prompt changed. With `drop_block` the request is taken and the blocks after the change are dropped, which is said in the reply.
2. **On Google a thought step is not bound to what is before it.** A note gone, a summary, a first step removed: all taken. But **a function call in the turn that is still open must have a thought step before it,** or the request is refused. Calls of an earlier turn, with a user's message after them, need none.
3. **Google takes two fixed words in place of a signature** (`context_engineering_is_the_way_to_go`, `skip_thought_signature_validator`). They are taken today and are not in the pages read.
4. **Anthropic's model list does say whether thinking can be turned off,** and which efforts a model takes. No table by hand is needed for Anthropic at all. It was checked against 143 requests and matched every one.
5. **Google's `generation_config` takes `temperature`, `top_p`, `seed`, `stop_sequences` and `max_output_tokens`, and refuses `top_k`** and both penalties.
6. **Google's structured output is `response_format: {type: "text", mime_type: "application/json", schema}`.** There is a JSON mode without a schema. `json_schema` as a type is refused.
7. **Tureen's 15 tool definitions are taken whole by both.** No schema word has to be taken out for a request. Anthropic's `strict: true` refuses eight of them, so `strict` is not sent.
8. **Google's wrong-key error has another shape from its other errors** (a list, and HTTP 400, not 401). The provider has to read both.
9. **Google's count call does not take an Interactions request.** It takes the older `generateContent` shape only, where a tool's schema is refused unless it is sent as `parametersJsonSchema`, and then counts 4,050 where the request used 3,939. On Anthropic the count is exact. This bears on whether WP-252 is worth building for Google.
10. **Google's caching cannot be turned off** by `cache_control: "off"` on this model: the cached count was the same. It began on the second request.
11. **Anthropic's web search costs about 26,700 input tokens for one search** on Haiku 5.5, and brings a code-execution tool of the server's with it. Google's one search counted 21 input tokens.
12. **Google's image models cannot be told from chat models by the list,** and two listed models answered "no longer available to new users". The image sizes differ by model and the list of sizes in an error is not always the true one.

## Anthropic

### The model list

`GET /v1/models?limit=100`: 13 models in one page. Pages are `limit` and `after_id`, with `has_more`, `first_id` and `last_id` (`models-page-1`, `-2`). One model is `GET /v1/models/{id}`.

Each model: `id`, `display_name`, `created_at`, `line`, `max_input_tokens`, `max_tokens`, `capabilities`, `lifecycle`, `deprecated_at`, `retires_at`, `type`. Every model is 1,000,000 in and 128,000 out but `claude-haiku-4-5-20251001` (200,000 and 64,000).

The `capabilities` tree has 25 leaves, each `{supported: bool}`: `async_tools`, `batch`, `citations`, `code_execution`, `context_management.*`, `effort.{low,medium,high,xhigh,max}`, `image_input`, `pdf_input`, `server_tools.{code_execution,web_search}`, `structured_outputs`, `thinking.types.{enabled,adaptive,disabled,between_tools}`.

- **Thinking cannot be turned off where `thinking.types.disabled.supported` is false:** `claude-fable-5-2`, `claude-fable-5-1`, `claude-fable-5`, `claude-opus-5-5`, `claude-sonnet-5-5`. On Sonnet 5.5 `between_tools` is true, the nearest thing to Off.
- **With the header `anthropic-beta: server-side-fallback-2026-07-01`** each model also has `allowed_fallback_models`: Fable 5.2 `[fable-5-1, opus-4-8, opus-5]`; Sonnet 5.5 `[sonnet-5]`; Opus 5.5, Fable 5.1 and Fable 5 `[opus-4-8, opus-5]`; Opus 5 `[opus-4-8]`; the rest `[]`. So the list says which models have the fallback.
- **No prices** in the list.

### Tureen's thinking levels, sent to each model

143 requests (`out/anthropic-levels-table.json`). The tree was right in every case.

| | `disabled` | `adaptive` + effort | `xhigh` | `enabled` + budget | `between_tools` |
| --- | --- | --- | --- | --- | --- |
| Fable 5.2, 5.1, 5; Opus 5.5 | 400 | taken | taken | 400 | 400 |
| Sonnet 5.5 | 400 (the words say to use `between_tools`) | taken | taken | 400 | taken |
| Opus 5, 4.8, 4.7; Sonnet 5; Haiku 5.5 | taken | taken | taken | 400 | 400 |
| Opus 4.6, Sonnet 4.6 | taken | taken | 400 | taken | 400 |
| Haiku 4.5 | taken | 400 | 400 | taken | 400 |

`thinking` left out of a request still thinks on Haiku 5.5.

### Streams

- **Text:** `message_start`, `content_block_start` (text), `ping`, `content_block_delta` (`text_delta`), `content_block_stop`, `message_delta`, `message_stop`.
- **Thinking,** with `display: "summarized"`: `thinking_delta`s, then one `signature_delta`, before the text's block.
- **A tool call:** `content_block_start` (`tool_use`, with `id` and `name`) and `input_json_delta`s; two calls in one reply come as two blocks.
- **Usage,** in `message_start` and `message_delta`: `input_tokens`, `cache_creation_input_tokens`, `cache_read_input_tokens`, `cache_creation.{ephemeral_5m_input_tokens, ephemeral_1h_input_tokens}`, `output_tokens`, `output_tokens_details.thinking_tokens`, `service_tier`, `inference_geo`, `speed`. `input_tokens` does not hold what was cached: the three are added for what was sent.

### A reply cut as it thought

`stop_reason: "max_tokens"`, one `thinking` block with its signature, no text block (`cut-*`, `cutback-b1`). WP-241's case holds on this host. The next request is taken with the cut block kept and a note after it, and with the block left out.

### A history as Tureen keeps one

| Sent | Result |
| --- | --- |
| Two user messages in a row | taken |
| An assistant message with calls and no text | taken |
| A result, then a user message of its own | taken |
| A result with `is_error` | taken |
| A call with no result after it | **400:** "tool_use ids were found without tool_result blocks immediately after" |
| An image; an image inside a tool's result | taken |
| An assistant message first; an assistant message with empty content | taken |
| A system prompt and `stop_sequences` | taken (`stop_reason: "stop_sequence"`) |
| `temperature`, `top_p`, `top_k` | each 400, "Extra inputs are not permitted" |
| `max_tokens` left out; null; over the model's most | each 400 |
| `tool_choice: {type: "any"}` | taken on Haiku 5.5 |

### Thinking blocks

On this account, on Haiku 5.5, the check is enforced.

| The history sent back | Plain | With `drop_block` |
| --- | --- | --- |
| Every block, the note still there | 200 | 200, nothing dropped |
| Every block, **the note gone** | **400** | 200, the later block dropped |
| Every block left out | 200 | |
| The first block alone left out | 200 | |
| The last block alone left out | 200 | |
| After a summary, the later blocks kept | **400** ("Content before this block was rewritten") | 200, dropped |
| After a summary, every block left out | 200 | |
| The same messages, **the system prompt changed or gone** | **400** ("The `system` prompt differs") | 200, dropped |
| The same messages, **a tool added (before or after), a tool's description changed, the tools gone, the search tool added** | **400** ("The `tools` list differs") | 200, dropped |
| The system prompt as a list of blocks, or with a cache marker | 200 | |
| Effort changed; `max_tokens` changed; `display` changed; `output_config.format` added | 200 | |
| The blocks sent to another model (Sonnet 5) | | 200, dropped (`model_binding_mismatch`) |

- **`drop_block`** is `thinking.block_binding.prefix_mismatch_behavior: "drop_block"` with the header `anthropic-beta: thinking-binding-controls-2026-08-01`. Without the header the field is refused. The value `"error"`, and the field unset, both give the 400.
- **A drop is said in the reply:** `input_transformations: [{type: "thinking_dropped", path: "messages.3.content.0", reason: "prefix_binding_mismatch"}]`. Nothing is dropped without a word.
- **The 400's words** name the block, say what differs (the messages from a place, the system prompt, the tools) and name `drop_block`.

**What follows.** Tureen changes all three between requests today: a note is in one request and not the next; a person turns a tool on or off between turns; and the system prompt changes when the instructions, the folder or what is attached changes. Each would be a failed request on the newest models with blocks sent back plain. There are two ways that both hold, and they can be had together:

- **Tureen sends `drop_block` on every request.** No change fails a request; a change costs the model its reasoning from that point on, and Tureen knows when it happened.
- **Tureen leaves its notes in what is sent** (a note stays in the history once it was sent), so that the commonest change costs nothing. Anthropic's own guidance is to leave such reminders in place.

### Structured output

`output_config.format: {type: "json_schema", schema}` is taken, also beside tools. `json_object` is refused: there is no JSON without a schema. **Every object in the schema needs `additionalProperties: false`,** or the request is refused.

### Tureen's tool definitions

All 15 are taken whole (6,189 to 6,196 input tokens). With `strict: true` eight are refused (`search_collection`, `generate_text`, `decide`, `generate_image`, `fetch_url`, `read`, `git`, `shell`): strict takes no `minimum`, `maximum` or `maxItems`.

### Errors

The body is `{"type": "error", "error": {"type", "message"}, "request_id"}`. There is no `code`: the kind is in `error.type`.

| Case | Status | `error.type` | Words |
| --- | --- | --- | --- |
| A wrong key | 401 | `authentication_error` | "invalid x-api-key" |
| An unknown model | 404 | `not_found_error` | "model: …" |
| A bad request | 400 | `invalid_request_error` | names the field |
| An input too long | 400 | `invalid_request_error` | "prompt is too long: 2200057 tokens > 1000000 maximum" |

The last matches the pattern Tureen's `too_long` already has. A rate limit was not provoked; every reply carries `anthropic-ratelimit-{requests,input-tokens,output-tokens,tokens}-{limit,remaining,reset}`.

### The fallback

`fallbacks: "default"` with the header `server-side-fallback-2026-07-01` is taken on Haiku 5.5 and Sonnet 5.5, and refused without the header. The reply's `usage.iterations` is a list with one entry for each model that ran (`type`, `model`, the counts); with no fallback its `model` is null. No refusal was provoked: by the reference, a refusal is HTTP 200 with `stop_reason: "refusal"` and a category in `stop_details`, and the model that answered is the reply's `model`.

### Caching

- A marker on the system prompt: the first request wrote 4,408 tokens, the second read 4,408.
- **The least that caches on Haiku 5.5 is between 441 and 570 tokens:** prompts of 161, 301 and 441 tokens wrote nothing, and one of 570 did. The reference says 512. A shorter prefix is sent without a word and without a cache.
- Markers after the tools, the system prompt and the history's end: the second turn read 6,192 and wrote 67.
- One `cache_control` at the top of the request does the same with no placing (read 6,093 to 6,191).

### The count call

`POST /v1/messages/count_tokens` gives `{input_tokens}`: 6,196 against 6,196 in the reply's usage with the tools, 20 against 20 on plain text. It does not take `max_tokens`.

### A PDF and a search

- **A PDF of two pages** as a `document` block in base64 was answered rightly: 3,185 input tokens, 3,162 by the count call against 9 without it, about 1,580 a page for this file.
- **One search** (`web_search_20260318`, streamed): blocks of `server_tool_use`, `web_search_tool_result` (each result with `encrypted_content`), a `code_execution` tool of the server's with its own result block, and text blocks with `citations`. `usage.server_tool_use.web_search_requests: 1`. A `container` comes in `message_delta`. **26,742 input tokens** for the one search. With `max_uses: 1` the model's first call was malformed and its second was refused as over the limit, so no search ran: `max_uses` counts tries.

### Added the same day, for WP-244's brief (`a6.py`)

- **`block_binding` is taken only beside thinking that is on:** with `adaptive` on every model that has it, and with `enabled` and a budget on Sonnet 4.6, Opus 4.6 and Haiku 4.5. Beside `disabled` or `between_tools` it is refused on all 13 models ("thinking.disabled.block_binding: Extra inputs are not permitted"). The beta's header alone, with no `thinking` field, is taken by every model. So a request with thinking off cannot ask for `drop_block`: it leaves every block out, which is always taken.
- **A drop in a stream** is in `message_start`: `message.input_transformations`, the same list as in a reply that is not streamed. The message also has `diagnostics`.
- **A response format's schema** (`output_config.format`): `minimum`, `maximum` and `maxItems` are refused ("For 'integer' type, property 'minimum' is not supported"), and an object without `additionalProperties: false` at any depth. Taken: `minLength`, `maxLength`, `pattern`, `enum`, `const`, `minItems`, `anyOf`, a list of types, `default`, `description`, `format`, a property not required, an array at the top.
- 87 more requests, about one cent.

## Google

### The model list

`GET /v1beta/models?pageSize=1000`: 70 models. The default page is 50, with `nextPageToken`, sent back as `pageToken`. One model is `GET /v1beta/models/{name}`.

Each model: `name` (`models/…`), `version`, `displayName`, `description`, `inputTokenLimit`, `outputTokenLimit`, `supportedGenerationMethods`, `temperature`, `topP`, `topK`, `maxTemperature`, `thinking`.

- **A chat model** has `generateContent`. No method names the Interactions API.
- **An embedding model** has `embedContent` (`gemini-embedding-001`, 2,048 tokens; `gemini-embedding-2` and its preview, 8,192).
- **The decision model** has `createDecision` (`gemini-decision-1`, 262,144).
- **An image model has the same methods as a chat model.** It is known by name (`image`, `banana`).
- **Not to be listed,** by name: `tts`, `lyria`, `transcribe`, `omni`, `robotics`, `computer-use`, `antigravity`, `deep-research`, `aqa`, `genie`, and the live models (`bidiGenerateContent`).
- **Some listed models answer 404,** "no longer available to new users": `gemini-4-argon` and `gemini-2.5-flash-lite` did. The list does not say so, and the other 2.5 chat models were not tried.

### The Interactions API with nothing stored

`POST /v1beta/interactions` with `store: false` at the top of the body. The reply then has no `id`. The `Api-Revision` header is not needed and is taken. `system_instruction` is a string.

A history of several turns is `input`, a list of steps:

```
{"type": "user_input", "content": [{"type": "text", "text": …}, {"type": "image", "data", "mime_type"}, {"type": "document", …}]}
{"type": "thought", "signature": …, "summary": […]}                      as received
{"type": "model_output", "content": [{"type": "text", "text": …}]}       as received, or written by Tureen
{"type": "function_call", "id", "name", "arguments": {…}}                as received
{"type": "function_result", "name", "call_id", "result": …}
```

| Sent | Result |
| --- | --- |
| Two user inputs in a row | taken |
| Model text written by Tureen, with no thought | taken |
| A call with no result, then a user input | taken |
| One result of two; results in the other order | taken (the model calls again for the missing one) |
| A result as a string, as a list of text, as an object; with `is_error` | taken |
| **A result with no `name`** | **400** |
| A result with text and an image | taken (2,178 image tokens for the picture twice) |
| A `system_input` step in the history | 400, "Role 'developer' is not supported" |
| An image, a PDF in a user input | taken |

### Streams, usage and statuses

Server-sent events with `event:` and `data:` lines; the kind is also `event_type` in the data.

- **Text:** `interaction.created`, `interaction.status_update`, `step.start` (thought), `step.delta` (`thought_summary`, then `thought_signature`), `step.stop`, `step.start` (`model_output`), `step.delta` (`text`), `step.stop`, `interaction.completed`.
- **A call:** `step.start` (`function_call`, with `id` and `name`), `step.delta` (`arguments_delta`), `step.stop`. Two calls in one reply come after one thought.
- **A thought step with a signature comes even for "Say OK".**
- **An error in a stream** is an event `error` with `{error: {message, code}}` (from the documentation).
- **Usage,** in `interaction.completed`: `total_tokens`, `total_input_tokens`, `input_tokens_by_modality`, `total_cached_tokens` (and `cached_tokens_by_modality`), `total_output_tokens`, `total_thought_tokens`, `total_tool_use_tokens`, `initial_input_tokens`, and `grounding_tool_count` after a search. **`total_output_tokens` does not hold the thoughts.**
- **Statuses:** `completed`; `requires_action` when it calls; `incomplete` when cut at the cap; `failed`, `cancelled`, `in_progress` by the reference.

### `generation_config`

| Name | |
| --- | --- |
| `temperature`, `top_p`, `seed` | taken |
| `stop_sequences` | taken; the reply stops before the word, status `completed` |
| `max_output_tokens` | taken; covers thoughts and answer; status `incomplete` |
| `thinking_level`, `thinking_summaries` (`auto`, `none`) | taken |
| **`top_k`**, `presence_penalty`, `frequency_penalty`, `min_p`, `logprobs`, `response_logprobs` | **400,** "Unknown parameter" |

**A reply cut as it thought** has status `incomplete` and one `thought` step with a summary and an empty signature, no `model_output`. WP-241's case holds here too. Sent back with a note after it, kept or left out, it is taken.

### The thinking levels each model takes

Each level sent to each chat model the key reaches (`out/google-levels-table.json`):

| Model | minimal | low | medium | high | xhigh |
| --- | --- | --- | --- | --- | --- |
| `gemini-4-neon`, `gemini-4-hydrogen` | no | yes | yes | yes | yes |
| `gemini-4-carbon`, `gemini-3.8-flash`, `gemini-3.7-flash`, `gemini-3.1-pro-preview` | no | yes | yes | yes | no |
| `gemini-3.6-flash`, `gemini-3.5-flash`, `gemini-3.5-flash-lite`, `gemini-3.1-flash-lite` (and its preview), `gemini-3-flash-preview` | yes | yes | yes | yes | no |
| `gemma-4-31b-it`, `gemma-4-26b-a4b-it` | yes | no | no | yes | no |

A level a model does not take is a 400 that names it. With no level sent, the Flash-Lite models and Carbon answered "Say OK" within 16 tokens and the rest were cut while thinking: the default differs by model. This agrees with the documentation's table but for `gemini-3.7-flash`, which the table does not have, and the Gemma models.

### Thought steps

| The history sent back | Result |
| --- | --- |
| Every step, the note still there | 200 |
| Every step, the note gone | 200 |
| After a summary, the later steps kept | 200 |
| The first thought removed, a later one kept | 200 |
| The steps sent to another model (`gemini-3.1-flash-lite`) | 200 |
| A signature changed | **400,** "Corrupted thought signature." |
| **Every thought removed, a call in the open turn** | **400,** "Function call is missing a thought_signature in functionCall parts … position 2" |
| A call written by Tureen with no thought, in the open turn; also with thinking at `minimal`, with no tools declared, on `gemini-4-carbon` | **400,** the same |
| The same call and result **with a user input after them** (an earlier turn) | 200 |
| A thought step before the call whose signature is one of the two fixed words | 200 |
| The fixed word as a `signature` on the call itself | 200 |
| A thought borrowed from another reply, before the call | 200 |
| The call and its result written as text | 200 |

**What follows.** Nothing Tureen does to the history before a thought costs it. What must hold is that a call of the open turn goes with the thought that came with it, so on this host a thought is kept or dropped with its reply, never alone. The one case left is a call Tureen has no thought for in the open turn: a run carried on by another model or host before its turn ended, or a part lost. For that the fixed word is taken today; writing the call and its result as text always holds.

### Tureen's tool definitions

All 15 are taken whole as `tools: [{type: "function", name, description, parameters}]` (3,933 input tokens), and the model called `ls` rightly. No schema word was refused by the Interactions API.

### Structured output

- `response_format: {type: "text", mime_type: "application/json", schema}` gives JSON to the schema, also for a schema with `minLength`, `minimum` and `maxItems` and no `additionalProperties`.
- The same with no schema gives JSON: a JSON mode.
- `{type: "json_schema"}` is refused; the types are `text`, `image`, `audio`, `video` and the JSON types.

### Errors

| Case | Status | Body |
| --- | --- | --- |
| **A wrong key** | **400** | **a list:** `[{"error": {"code": 400, "message": "API key not valid. Please pass a valid API key.", "status": "INVALID_ARGUMENT", "details": [{"reason": "API_KEY_INVALID", …}]}}]` |
| An unknown model | 404 | `{"error": {"message": "Model '…' not found. Did you mean …", "code": "not_found"}}` |
| A model no longer served | 404 | `{"error": {"message": "This model … is no longer available to new users. …", "code": "not_found"}}` |
| A bad request | 400 | `{"error": {"message", "code": "invalid_request"}}`; the message names the field and lists what is allowed |
| An input too long | 400 | "The input token count exceeds the maximum number of tokens allowed (1048576)." |

- **The last is not in Tureen's `too_long` patterns** and is added with the provider.
- **The older endpoints** (`:embedContent`, `:countTokens`) answer in the first shape, as an object: `{"error": {"code": 400, "message", "status"}}`.
- **No rate-limit headers** come with a reply. By the documentation a limit is 429 with `rate_limit_exceeded`, `quota_exceeded` or `too_many_requests`.
- **A safety block was not provoked.** By the documentation it is an error whose `code` is one of `safety`, `recitation`, `language`, `prohibited_content`, `spii`, `blocklist`, `content_blocked` and four for images (`image_safety`, `image_prohibited_content`, `image_recitation`, `image_other`).

### Cached tokens and the count call

- **Caching is the host's own.** A system instruction of 5,600 tokens: the first request cached nothing, the second and third had `total_cached_tokens: 2034`. `cache_control: "off"` changed nothing.
- **The count call** is `POST /v1beta/models/{model}:countTokens` with `contents` in the older shape: `{"totalTokens", "promptTokensDetails"}`. There is no count for an Interactions request (`/v1beta/interactions:countTokens` is 404). To count tools and a system instruction it takes `generateContentRequest`, where a tool's `parameters` is refused for `additionalProperties`, and `parametersJsonSchema` is taken: **4,050 counted, 3,939 used** by the same request. Without `additionalProperties`: 3,895. So it is near, not exact, and asks for the request to be written a second way.

### Embeddings

- `POST /v1beta/models/{model}:embedContent` with `{content: {parts: [{text}]}}` gives `{embedding: {values}, usageMetadata: {promptTokenCount, promptTokenDetails}}` as JSON. `gemini-embedding-001` gives no usage.
- **A dimension asked for** is `outputDimensionality`: 100, 128, 768 and 3,072 are taken on both models, 4,000 is refused. **`gemini-embedding-2` gives a vector of length 1 at every size; `gemini-embedding-001` does not below 3,072** (0.59 at 768, 0.31 at 128) and Tureen would have to normalise it.
- **The most in one request** is 100, by `:batchEmbedContents` with `{requests: [{model, content, outputDimensionality}]}`: 101 is refused, "at most 100 requests can be in one batch". One usage for the whole batch.
- **An image** is a part `{inline_data: {mime_type, data}}` on `gemini-embedding-2`: 258 tokens. Six images at most in one content (seven refused); seven contents of one image each in a batch are taken. `gemini-embedding-001` refuses an image.
- **An input over the limit is cut without a word** on `gemini-embedding-2`: 12,002 tokens against a limit of 8,192 gave a vector and a usage of 12,002, with nothing to say it was cut.
- **`taskType` as a field is taken by both** and is not an error on `gemini-embedding-2`, though its documentation wants the task as words before the text (`task: search result | query: …`, `title: none | text: …`).

### One image

`gemini-3.1-flash-lite-image`, the cheapest, by the Interactions API with `response_format: {type: "image", aspect_ratio: "1:1", image_size: "1K", mime_type: "image/jpeg"}`: a `thought` step and a `model_output` whose content has `{type: "image", data, mime_type}`. 1,120 image tokens out; a JPEG of 400 KiB. Kept as `out/one-image.jpg`.

| Setting | On `gemini-3.1-flash-lite-image` |
| --- | --- |
| `image_size` | `1K`, `2K`, `4K` taken by the error's list; **`512` is in that list and is refused** ("Image size 512 is not supported for this model"); `8K` refused |
| `aspect_ratio` | `1:1`, `2:3`, `3:2`, `3:4`, `4:3`, `4:5`, `5:4`, `9:16`, `16:9`, `21:9`, `1:8`, `8:1`, `1:4`, `4:1` |
| `mime_type` | `image/jpeg`, `image/png`; `image/webp` refused |
| `background: "transparent"` | refused, "not supported by this model" |

**By model:** `8K` is refused by `gemini-3-pro-image`, `gemini-3.1-flash-image` and `gemini-nano-banana-2.1` with the same list of sizes, and `gemini-2.5-flash-image` took it and made an image (one made that was not meant: $0.039). The first check of a size gives one list for every model, so the list in an error is not the model's own. The table by hand comes from the documentation and is corrected by what a model refuses.

### One decision

`POST /v1beta/decisions` with `gemini-decision-1`, an input of text and one image, and the three kinds of question in one request:

```
"answers": {
  "is_red":   {"type": "noul",   "noul": 0.91, "confidence": 0.91},
  "colour":   {"type": "choice", "choice": "red", "probabilities": {"red": 0.97, …}, "confidence": 0.97},
  "mismatch": {"type": "score",  "score": 1.98, "probabilities": {"0": …, "1": …, "2": 0.98},
               "legend": {"0": "The same colour.", …}, "confidence": 0.98}},
"usage": {"total_tokens": 1319, "total_input_tokens": 1319, "input_tokens_by_modality": […], "total_output_tokens": 0}
```

- The names are System One's: `noul`, `choice`, `score`, with `instructions` and `criteria` (two descriptions for `noul`, a map for `choice`, a list for `score`).
- A `box` question is refused; the types are the three.
- `store` is refused here ("Unknown parameter"): nothing is stored by this API.
- An image is 1,089 tokens. PNG, WebP and GIF are taken.

### A PDF and a search

- **A PDF of two pages** as `{type: "document", data, mime_type: "application/pdf"}` in a user input was answered rightly: 1,040 tokens, counted as image tokens, 520 a page for this file.
- **One search** (`tools: [{type: "google_search"}]`, streamed): steps `google_search_call` (`search_type: "web_search"`) and `google_search_result`, each with a signature of its own, then a thought and the text, with `step.delta` of type `text_annotation_delta` carrying `annotations: [{type: "url_citation", start_index, end_index, url, title}]`. The URL is a redirect of Google's, the title the site's name. `usage.grounding_tool_count: [{type: "google_search", count: 1}]`; **21 input tokens:** what the search read is not counted as input.

### The free tier

This key is on a paid tier: it reaches models the price list marks "Not available" on the free one (Carbon, Neon, the image models). What the free tier serves is from the price list, not from a request:

- **Free:** `gemini-4-hydrogen`, `gemini-3.8-flash`, `gemini-3.6-flash`, `gemini-3.5-flash-lite`, `gemini-3.1-flash-lite`, `gemini-3-flash-preview`, both embedding models, the Gemma models.
- **Paid only:** `gemini-4-carbon`, `gemini-4-neon`, `gemini-3.1-pro-preview`, every image model.
- **The rates** by model are shown in AI Studio for the account and are not in a reply's headers. What the free tier sends may be used to improve Google's products, by the price list.

## What each host was charged

By the usage in the kept replies at each company's list price on the day (`spent.py`). Neither API says what a request cost.

| | Requests | By list price |
| --- | --- | --- |
| Anthropic | 363, of which 240 or so gave a reply with usage | **$0.07** (Haiku 5.5: about 102,000 tokens in, 18,000 written to cache, 30,000 read, 9,400 out, one search; the 12 other models about half of the sum, for under 2,000 tokens) |
| Google | 230, of which 135 gave a reply with usage | **about $0.11:** two images ($0.034 and $0.039), about 36,000 tokens in and 2,000 out on Flash-Lite ($0.02), one search, 15,000 tokens embedded, 3,700 on the decision model, and under 1,000 tokens on each other chat model |

Both refused requests that were too long (2.2 million and 1.1 million tokens) are not charged.

## Not measured, and why

- **A refusal and a safety block:** not provoked, by the package's rule. Their shapes are from the documentation.
- **A rate limit:** not provoked. Anthropic's headers were read; Google sends none.
- **The free tier by request:** the key is not on it.
- **Google's image settings on each model:** one image was meant and two were made. The other models' settings are from the documentation.
- **Audio, video and the live APIs:** out of scope.
