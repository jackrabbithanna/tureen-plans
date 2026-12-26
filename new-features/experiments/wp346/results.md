# WP-346: what no page settles, measured

Measured by the lead on 2026-12-26, on the cheapest models that show each thing, with the key files of `~/.config/tureen` read at request time and sent nowhere else. The scripts are `openai.py`, `anthropic.py`, `gateways.py` and `lmstudio.py`, over `kit.py` and the probe of `experiments/wp242`; every request and reply is kept in `out/` with ids and what names the account taken out. `spent.py` sums what the kept replies cost.

**Spent,** by the kept replies at list price: OpenAI $0.01, Anthropic $0.16, OpenRouter 7 cents (two pictures a probe made by mistake, see the Image API below; the rest under a tenth of a cent), Vercel under a tenth of a cent, LM Studio nothing. A record asked again under the same name keeps only its last reply, so Anthropic's true figure is nearer $0.30 (one run of six small requests to Opus 5.5 was made twice, and one request was refused).

**Fast on Anthropic was measured here,** on `claude-opus-5-5`, with ten small requests, within the dollar a service this run was given. The plan puts "Fast on Anthropic" to the user before it is spent at WP-356's check; the lead took the dollar's word to cover a measurement of cents. It is said here so that the user knows.

## OpenAI

**Fast (`service_tier`).** Every model asked took both `"fast"` and `"priority"` with 200, `store: false` beside it. What the reply's own `service_tier` says differs:

| The reply says | Models |
| --- | --- |
| `priority` | `gpt-4o`, `gpt-4o-mini`, `gpt-4.1`, `gpt-4.1-mini`, `gpt-5.1`, `gpt-5.2`, `gpt-5.3-codex`, `gpt-5.4-mini`, `gpt-5.4`, `gpt-5.5`, `gpt-5.6-luna`, `gpt-5.6-sol`, `gpt-5.6-terra` |
| `fast` | `gpt-6-luna`, `gpt-6-sol`, `gpt-6-astra`, `gpt-6.1-sol`, `gpt-6.1-terra`, `gpt-6.2-sol`, `gpt-6.2-astra`, `gpt-6.3-astra` |
| `default` | `gpt-5.4-nano`, `chat-latest`, `gpt-5.2-pro`, `gpt-5.4-pro`, `gpt-5.5-pro` |

That is every chat model of Tureen's table that still answers. **Gone by 2026-12-26:** `gpt-5`, `gpt-5-mini`, `gpt-5-nano`, `gpt-5-pro` and `gpt-4.1-nano` answer 404, "The model `gpt-5` has been deprecated, learn more here: https://platform.openai.com/docs/deprecations"; `o3` answers 404 "does not exist or you do not have access to it" on this key.

- **A model with no fast tier refuses nothing:** it answers at the standard tier and says `default`. So the reply's `service_tier` is the one proof that a request ran fast, and the one thing to price it by.
- A value that does not exist is refused with 400: "Invalid service_tier argument", or for another word "Supported values are: 'auto', 'default', 'fast', 'flex', and 'priority'."
- Either word is taken for the same thing on the models tried; which of the two a reply says back is the model's generation, not the word sent.

**How long replies are (`text.verbosity`).**

- `low`, `medium` and `high` are taken by every model of the table from `gpt-5` on, the `-pro` ones among them, through `gpt-6.3-astra` (the count call took `low` for each, the gone ones too).
- `gpt-4o`, `gpt-4o-mini`, `gpt-4.1`, `gpt-4.1-mini`, `gpt-4.1-nano` and `chat-latest` take only `medium`: "Unsupported value: 'low' is not supported with the 'gpt-4.1-mini' model. Supported values are: 'medium'." (400).
- The free count call validates it too, so what a model takes can be learned at no cost.
- The effect, same question: `gpt-5.4-nano` 70, 134 and 216 output tokens at low, medium and high; `gpt-6-luna` 120, 137 and 148.

**The exact count (`POST /v1/responses/input_tokens`).** It equalled the `input_tokens` of the request itself in every case tried, on `gpt-5.4-nano` and `gpt-6-luna`: plain text (16), a long text (1,335), with tools (51), with a system text (20), a 64×64 image (16), an 800×600 image (582). A call took 0.25 to 0.56 seconds and cost nothing.

- **What the count call takes of a request:** `model`, `input`, `instructions`, `tools`, `tool_choice`, `parallel_tool_calls`, `reasoning`, `text` (a format and a verbosity) and `truncation`; an assistant message with a `phase` among the input.
- **What it refuses,** each with 400 "Unknown parameter: 'stream'." and `code: "unknown_parameter"`: `stream`, `store`, `max_output_tokens`, `include`, `max_tool_calls`, `service_tier`, `temperature`, `top_p`, `top_logprobs`. So a count is not a request's body sent to another address: those are taken off first.
- The host's own search tool, `{type: "web_search"}`, counts 4,445 tokens where a function tool counts about 35.
- Carried reasoning (an encrypted item among the input) was not tried.

**What is written to the cache.** On `gpt-6-luna` and `gpt-5.6-luna` the first request of a long prompt has `input_tokens_details.cache_write_tokens: 2650` of `input_tokens: 2653`, and the next ones `cached_tokens: 2650`: **what was written is part of `input_tokens`**, as what was read is. `gpt-5.4-nano` reports no writes (0) and reads of 1,792. (WP-345 reads the figure; this is its proof.)

## Anthropic

**Speed within a run** (`claude-opus-5-5`, a system text of 3,779 tokens cached, a tool, adaptive thinking).

| Request | Speed | Cache read | Cache written |
| --- | --- | --- | --- |
| 1 | standard | 0 | 3,779 |
| 2 | fast | 0 | 3,779 |
| 3 | fast | 3,779 | 0 |
| 4 | standard | 3,779 | 0 |

- **Changing the speed does not end the cache; each speed has its own.** The first fast request after standard ones reads nothing and writes the prefix again; going back to standard reads the standard entry, still alive. A run that changes once pays one more write; one that goes to and fro pays nothing more.
- **Thinking is not dropped.** A reply made at standard speed with a `thinking` block was sent back whole in a fast request, and replies of both speeds in a standard and a fast request after: all taken (200), with the blocks as they came.
- The reply says its speed in `usage.speed`, and the headers `anthropic-fast-input-tokens-limit`, `-remaining`, `-reset` and the same for output give fast's own limit (800,000 and 160,000 a minute on this key).
- **Fast with the refusal fallback** (`fallbacks: "default"` and its beta header, which Tureen sends by default): taken, 200, `usage.speed` fast. The list read with that header gives `allowed_fallback_models` for each model (`claude-opus-5-5`: `claude-opus-4-8`, `claude-opus-5`).
- A model with no fast mode: 400, "'claude-haiku-5-5' does not support the `speed` parameter. This feature is only available on supported models." A wrong word: 400, "speed: Input should be 'fast' or 'standard', got 'bogus'".
- **Found beside:** a request whose words asked the model to "think through" its reasons first was ended at once with `stop_reason: "refusal"` and `stop_details: {type: "refusal", category: "reasoning_extraction", explanation: "This request was blocked as it seems to violate Anthropic's Terms of Service restrictions on reverse engineering or duplicating model outputs…"}`, no content, the cache write still counted. The same task put without those words was taken. A refusal's `stop_details.explanation` is worth showing where there is one.

**Citations in a stream** (`claude-haiku-5-5`, a text document with `citations: {enabled: true}`, a tool, thinking).

- A cited piece is a text block of its own. It starts as `{type: "text", text: "", citations: []}`; then one `citations_delta` for each citation; then its `text_delta`s. Text with no citation is an ordinary text block before or after it.
- The order of a reply's blocks was thinking, text, cited text, text, tool_use.
- A citation is `{type: "char_location", cited_text, document_index, document_title, start_char_index, end_char_index}`.
- **Sent back,** the reply was taken (200) in all three forms tried: whole; with the `citations` taken off its blocks; with its text blocks joined into one. The thinking block went back each time. So keeping a reply's text as one, as Tureen does, costs nothing at the API; what is lost is the model's own record of what it cited.
- Citations and an output format together: 400, "Citations cannot be enabled when output format is set. Please disable citations on uploaded document blocks."
- Haiku 5.5 sent a thinking block (empty text, a signature) where no thinking was asked.

**A PDF's citations and the passages of a search** (asked later the same day, for WP-351; `anthropic.py pdf`, a two-page PDF written by hand).

- **A PDF** cites by page: `{type: "page_location", cited_text, document_index, document_title, start_page_number, end_page_number}`. Pages count from 1 and the end is the page after the last: page 1 is `1, 2`. `document_title` is null where the document was sent with no title, and nothing is refused for that.
- **`document_index` counts the documents of the whole request,** in order, across messages: a PDF in the third message after a text document in the first is `1`. In a later turn, with the earlier reply sent back as one text and no citations, the document is cited again as `0`.
- **All or none:** citations on one document and off, or unsaid, on another is 400, "messages.0.content: Citations must be either enabled or disabled on all `document` blocks. A mixture of enabling and disabling is not supported at this time."
- **Passages** sent as `{type: "search_result", source, title, content: [{type: "text", text}], citations: {enabled: true}}` in a user's message are cited as `{type: "search_result_location", cited_text, source, title, search_result_index, start_block_index, end_block_index}`. `search_result_index` counts the search results of the request, apart from the documents. A `source` that is no web address (`tureen:passage/1`) is taken. Passages in an earlier message are cited from a later one.
- **Together:** a PDF and passages in one message are each cited in one reply, a page and a passage side by side. Passages with citations off beside a PDF with them on are taken.
- **A cited piece can be a word:** "1987" came as a block of its own between two plain ones.
- **With a schema,** passages that ask for citations are taken (200) and the reply cites nothing; documents that ask are refused (above).
- **Haiku 5.5 thinks unasked** and spends on it: a two-sentence answer was 470 to 760 output tokens, and with `max_tokens: 400` two replies were thinking alone.

**A changed `ttl` in the middle of a run.**

- An entry written with five minutes is **read** by a request that marks the same place `1h`, and stays a five-minute entry: nothing is written again, so nothing is lost and nothing is lengthened.
- An entry written with `1h` is read by a marker of five minutes and by one of an hour.
- An hour's marker after a five-minute one in the same request: 400, "a ttl='1h' cache_control block must not come after a ttl='5m' cache_control block. Note that blocks are processed in the following order: `tools`, `system`, `messages`." Five minutes after an hour is taken.
- Another word: 400, "system.0.cache_control.ephemeral.ttl: Input should be '5m' or '1h'".
- So a run that turns the hour on in its middle keeps reading what it had, and gets the hour only for what it writes from then; it must put the hour on every marker, or on the earlier ones.

## OpenRouter

**A refusal where no provider is left.** Always 404, `{error: {message, code: 404, metadata: {routing_funnel: [{step, endpoint_count}], failed_routing_step}}}`, and the same before a stream begins:

| For | `message` | `failed_routing_step` |
| --- | --- | --- |
| `zdr: true` | "No endpoints found matching your data policy (Zero data retention). Configure: https://openrouter.ai/settings/privacy" | Filter by Data Policy |
| `data_collection: "deny"`, a free model | "No endpoints found matching your data policy (Free model training). Configure: https://openrouter.ai/settings/privacy" | Filter by Data Policy |
| `max_price` | "No endpoints found that satisfy the max price for this request" | Filter by Max Price |
| tools | "No endpoints found that support tool use. Try disabling \"get_weather\". To learn more about provider routing, visit: …/provider-selection" | Filter by Tool Compatibility |

- **`max_price`** is taken as numbers and as strings, in dollars a million tokens; a free model passes any ceiling. An unknown field of `provider` is refused: 400, "provider: Unrecognized key: \"bogus\"".
- **Tools are a hard filter whether or not `require_parameters` is set:** a model with no tool endpoint is refused with or without it.
- A free model that is busy answers 429 with `metadata.raw` "… is temporarily rate-limited upstream. Please retry shortly…", `provider_name` and a `remedy_hint`; this is not a routing refusal.

**Embeddings and images.** `POST /api/v1/embeddings` reads `provider`: a ceiling nothing meets is refused with the same 404, and `zdr` and `data_collection` are taken (OpenAI's embedding model has such endpoints). An image model asked through chat completions reads it too: the ceiling refused; `zdr` was taken.

**Decisions and the Image API** (asked later the same day, for WP-352 and WP-353).

- **Decisions (`POST /api/v1/systemone`) read `provider`:** `zdr: true` on a free model was refused with the data-policy 404 above, and `only` with a provider that does not serve the model with 404, "No allowed providers are available for the selected model. Providers serving … : nvidia, but your request's provider.only preference permits only: no-such-provider." (`metadata.available_providers`, `requested_providers`).
- **The Image API (`POST /api/v1/images`) reads `provider` but not `max_price`:** `only` was refused as above; a ceiling nothing meets was **ignored and a picture was made** (about 3 cents each, twice: the probe's cost), and so was an unknown key. OpenRouter's page names `only`, `order`, `ignore`, `sort`, `allow_fallbacks`, `zdr` and `data_collection` for it and no ceiling. Through chat completions the same image model was refused for the ceiling. **So a ceiling does not hold for a picture made by the Image API.**
- **Embeddings** read the ceiling (above) and ignore an unknown key.

**Fallbacks (`models`).**

- `model` is tried first, then `models` in order: **`models` need not name the first model, and holds at most three**, so a model has up to three fallbacks. "'models' array must have 3 items or fewer." (400).
- **An unknown name among the fallbacks refuses the whole request,** though the first model would have answered: "bogus/no-such-model is not a valid model ID" (400).
- **A name that does not exist is not fallen back from:** "bogus/no-such-model is not a valid model ID" (400), wherever it stands in the list. The same holds for the request's `model`.
- A first model that the route refuses is fallen back from: with `zdr: true` a free model with no such endpoint gave way to the paid one; with a ceiling the paid one gave way to the free one. **So privacy and the ceiling hold for the fallback too,** and where none passes, the refusal is the last model's.
- With `require_parameters` and tools, a first model with no tools gave way to one that has them.
- **Who answered** is the reply's `model`, in every chunk of a stream too, and `usage.cost` is that model's.
- **Carried reasoning.** `reasoning_details` made by `gpt-5.4-nano` (a summary and an encrypted part) and by `gpt-oss-20b` (text) were sent on to the same model, to another paid model, to a free one and through a fallback: all taken (200). Nothing is refused for another model's reasoning; whether it is used is not shown.

**The account.** `GET /api/v1/key` answers with an ordinary key: `limit`, `limit_remaining`, `limit_reset`, `usage` with `usage_daily`, `_weekly`, `_monthly`, `is_free_tier`, `rate_limit`, `expires_at`, `data_policy`, `allowed_data_regions`, `free_model_daily_requests`, `budgets`. `GET /api/v1/credits` answered with this key too: `total_credits` and `total_usage`.

## Vercel

**A refusal where no provider is left.** Always 400, before a stream too: `{error: {message, type, param}}`, where `param` repeats the message with `statusCode` and a `name`.

| For | `message` | `type` |
| --- | --- | --- |
| `inferenceRegion` | "No provider for openai/gpt-5.4-nano supports the requested inference region. Providers considered: openai, azure. Choose a different model or relax the inference region constraint." | `invalid_request_error`; `param.name` `NoInferenceEndpointProvidersError` |
| `zeroDataRetention`, an image model | "No ZDR (Zero Data Retention) providers or ZDR-attested BYOK credentials available for model: recraft/recraft-v4.1-flash. Providers considered: recraft. Switch to a ZDR-supported model (…/v1/models/endpoints?has_zdr=true) or remove the ZDR requirement." | `no_zdr_providers_available` |
| `only` | "No available providers match the 'only' filter: groq. Available providers are: azure, openai" | `invalid_request_error`; `param.modelId` |

- **Region.** A region the model's list entry names is taken, and the reply says where it ran: `provider_metadata.gateway.routing.modelAttempts[].providerAttempts[].inferenceEndpoint` is `{slug: "geo-jp", scope: "zone", geoRegion: "jp"}`. A model whose entry has no `regions` is refused for every region, `us` included. **A region that does not exist, and `scope: "zone"` with none, get the same words** as one no provider has: the words do not tell a mistyped region from an unserved one, so the choice must be made from the list.
- **Zero retention** was taken on this account (it has bought credits), with `enabledZeroDataRetention: true` and `routing.skippedProviderAttempts: [{provider, reason: "zdr_not_supported"}]`. The words of an account that may not use it are on Vercel's page and were not seen here.
- **No training** was taken; no model was found whose providers all train, so its refusal's words are the page's, not measured.
- **An unknown field of `providerOptions.gateway` is ignored** (200). The top-level `provider` shorthand did not hold `only`: the request was answered by a provider outside it. Tureen should send `providerOptions.gateway` and nothing else.

**Embeddings and images.** `POST /v1/embeddings` reads `providerOptions.gateway`: with zero retention the provider changed (`azure`, the other skipped), a region it has none for was refused. `POST /v1/images/generations` reads it too: both were refused for the image model tried, which has no such provider and no region. No picture was made.

**Decisions and images by the chat route** (asked later the same day). `POST /typesafe/v1/systemone` reads `providerOptions.gateway`: a region the model's provider has none for was refused with the region's 400, `only` with its own, and zero retention was taken. An image model asked through chat completions with a region was refused with the region's 400.

**Fallbacks (`providerOptions.gateway.models`).**

- **A name that does not exist is fallen back from** (unlike OpenRouter): the attempt is listed with `success: false` and no provider attempt.
- Four names were taken; no limit was met.
- **Region holds for the fallback:** a first model with no endpoint in `jp` gave way to one that has, and it ran there. Where the fallback has none either, the refusal names the fallback, the last tried.
- **Who answered** is the reply's `model`, in a stream's chunks too, and `routing.modelAttempts[]` lists each model tried with `success`. The cost is `provider_metadata.gateway.cost`.
- **Carried reasoning** (`reasoning_details` of `gpt-5.4-nano`, a summary and an encrypted part) was taken by the same model, by another, and through a fallback. Vercel's reply for an OpenAI model carries `phase` on the message as well.

**The account.** `GET /v1/credits`: `balance` and `total_used` as strings of dollars, and `token_pass` (null here).

## LM Studio

On the test server (it serves `/api/v1`, so 0.4.0 or later; `google/gemma-4-e2b`, a small model on a fast machine; a large one will take longer than these figures).

| Request | Came of it | Seconds |
| --- | --- | --- |
| load, context 4,096, nothing loaded | instance `google/gemma-4-e2b` | 3.1 |
| load, the same again | **a second instance,** `google/gemma-4-e2b:2` | 3.3 |
| load, context 8,192 | a third, `:3` | 4.2 |
| load, no context named | a fourth, `:4`, at 8,192 (the model's set default) | 10.4 |
| unload one | `{instance_id}` | 0.4 to 3.6 |

- **A load where the model is loaded already loads another instance,** each time, whatever the context. Nothing is refused and nothing is reused. So Tureen must look at `loaded_instances` first, and a "load" of a loaded model is an unload and a load, or nothing.
- **A chat request loads no second instance.** By the model's key it is answered by the first instance; by an instance's id (`google/gemma-4-e2b:3`) by that one, and the reply's `model` says which.
- **With nothing loaded, a chat request loads the model itself** (just-in-time loading is on there): 8.1 seconds for the first reply, at the default context of 8,192; 0.05 for the next.
- **The native chat (`POST /api/v1/chat`) with a `context_length` other than the loaded instance's loaded a new instance (`:2`, 2,048) and the first was gone** after it: one model kept, as the page says of just-in-time loads. Its reply says `model_instance_id` and `stats.model_load_time_seconds` (3.5).
- **Refusals.** Unloading what is not loaded: 404, `{error: {type: "model_not_found", message: "Model with instance identifier 'no-such-instance' is not loaded."}}`. Loading what is not downloaded: 404, `model_not_found`, "Model bogus/no-such-model not found in downloaded models". A context the machine cannot hold: 500, `model_load_failed`, "Failed to load LLM 'google/gemma-4-e2b': Error: Model loading was stopped due to insufficient system resources. Under the current settings, this model requires approximately 1.23 TB of memory…", after 2 seconds, with the loaded instances untouched.
- `echo_load_config: true` gives `load_config` with the context applied, `parallel` (4) and more.
- Everything loaded was unloaded at the end; the server had nothing loaded before and has nothing after.

## What this changes in the plan

1. **WP-347, fast on OpenAI:** five models have no fast tier (`gpt-5.4-nano`, `chat-latest` and the three `-pro` ones that answer); no model refuses the word, so "what one that does not says" is nothing; whether a request ran fast is read from the reply's `service_tier` (`fast` or `priority`), and a model that answers `default` is said to have no fast tier. Both the price and the row's note follow the reply, not the request.
2. **WP-347, fast on Anthropic:** a change of speed is one more cache write and no loss of thinking. The models with fast are by Anthropic's page `claude-fable-5-2`, `claude-mythos-5-2`, `claude-opus-5-5` (and Opus 5 by a beta header); a model without it refuses with 400.
3. **WP-348:** the setting is offered from `gpt-5` on; `gpt-4o`, `gpt-4.1`, their smaller ones and `chat-latest` take only `medium`, which is leaving it out.
4. **WP-349:** the count is exact for text, tools and images, a quarter to half a second, free; it also validates a request's settings.
5. **WP-350:** the hour is asked on every marker of a request (never after a five-minute one); turning it on in a run loses nothing and lengthens nothing already written.
6. **WP-351:** a cited piece is a text block of its own with `citations_delta` before its text; the reply can go back with its text joined and no citations.
7. **WP-352:** OpenRouter's refusals are 404 with `failed_routing_step` ("Filter by Data Policy"), Vercel's 400 with a `type` or a `param.name`; both come before a stream. The switches hold for embeddings and images on both. Vercel's regions are chosen from each model's `regions`.
8. **WP-353:** `max_price` as two numbers; OpenRouter takes at most three `models` and refuses a name it does not know, Vercel falls back from one; privacy, region and the ceiling hold for a fallback; the reply's `model` names who answered, in a stream too; carried reasoning is refused by neither.
9. **WP-354:** `GET /api/v1/key` and `/api/v1/credits` on OpenRouter, `GET /v1/credits` on Vercel, with the members above.
10. **WP-355:** look before loading, since a load always adds an instance; a chat request by the key uses the first instance; a load of a small model takes 3 to 10 seconds, and the too-large refusal comes in 2.
