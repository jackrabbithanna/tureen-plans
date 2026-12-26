# OpenAI host type

Implemented on 2026-11-24 on the branch `openai-official-provider`. It follows the other host types of [Multiple model providers](multiple-providers.md). Images follow the [Image interaction type](image-generation.md). There is no schema change.

## Summary

The host type **OpenAI** (`openai_official`, `src/providers/openai_platform.py`) is OpenAI's own API at `https://api.openai.com`. It has a fixed address and needs a key. It is listed after Vercel AI Gateway in the host editor, with a link to `https://platform.openai.com/api-keys`.

| Interaction type | On an OpenAI host |
| --- | --- |
| Chat, comparison, model conversation | Yes, through the Responses API (`POST /v1/responses`) |
| Knowledge collections (embeddings) | Yes, `POST /v1/embeddings` |
| Images | Yes, `POST /v1/images/generations`, or `/v1/images/edits` with references |
| Decisions | Yes, through OpenAI's Decisions API (`POST /v1/decisions`), translated to and from System One's shape. No box questions. |

The generic **OpenAI-Compatible Server** type is unchanged. It still uses Chat Completions, for LM Studio, llama.cpp, vLLM and others.

## Why the Responses API

- Chat Completions returns no thinking text from OpenAI's reasoning models. Responses streams reasoning summaries, which show as the bubble's thinking.
- Some models (the pro models, `gpt-5.3-codex`) are served only by Responses.
- Every request sends `store: false`, so OpenAI keeps no conversation state. History is sent in full each turn, as with every other type.

## The model table

`GET /v1/models` names each model and gives only `id`, `created`, `owned_by` and `shutdown_date`. Filter query strings are ignored. So what a model does and takes comes from a table in the module, measured on 2026-11-24 by sending each setting to each model. A refused request is not charged.

**What a model is**, from its name. A `-YYYY-MM-DD` snapshot, a `-healthcare` variant and an `ft:` fine-tune are read as their base model.
- `text-embedding-*` is an embedding model, `gpt-image-*` and `chatgpt-image-latest` are image models, and every other `gpt-*`, `o*` or `chat-*` name is a chat model.
- Speech, transcription, audio, realtime, live, moderation and search models are left out. On 2026-11-24 that is 53 chat, 3 embedding and 11 image models out of 103.

**Thinking.** The efforts each model took:

| Models | Efforts | Offered as |
| --- | --- | --- |
| o3 | low, medium, high | Low, Medium, High |
| gpt-5, -mini, -nano | minimal, low, medium, high | Low, Medium, High (minimal is not offered) |
| gpt-5-pro | high | High |
| gpt-5.1 | none, low, medium, high | Off, Low, Medium, High |
| gpt-5.2, gpt-5.3-codex, gpt-5.4, -mini, -nano, gpt-5.5 | none … xhigh | Off, Low, Medium, High, Max (= xhigh) |
| gpt-5.2-pro, 5.4-pro, 5.5-pro | medium, high, xhigh | Medium, High, Max |
| gpt-5.6-luna/sol/terra, gpt-6-luna, gpt-6-sol, gpt-6.1-terra | none … max | Off, Low, Medium, High, Max |
| gpt-6-astra, gpt-6.1-sol, gpt-6.2-astra, gpt-6.2-sol | low … max | Low, Medium, High, Max |
| chat-latest | medium | Medium |
| gpt-4.1, gpt-4o families | — | no thinking |

A chat model not in the table is treated as one that reasons with low, medium and high (a `-pro` name with high alone), and takes no temperature.

**Temperature, Top P and logprobs.** A reasoning model takes these only with effort `none`.
- On gpt-5.1 to 5.4 (codex included), `none` is the default, so they work with thinking at Model default or Off.
- From gpt-5.5 on, Off must be chosen. A request with them and another setting is refused before sending: "*host (model)* takes Temperature, Top P, and logprobs only with thinking Off."
- Models without `none` never take them, and the panel disables them with "Not available for this model."
- The gpt-4.1 and gpt-4o families always take them.

**Not in the Responses API:** seed and stop sequences. They are in the type's `left_out`, so the panel disables them.

**Limits** (context and output tokens) are given for gpt-4.1, gpt-4o, o3 and gpt-5 to 5.3, where OpenAI documents them, and left out elsewhere. `shutdown_date` is shown in the model manager where the list gives one. No prices are shown: the list has none, and a built-in table would go stale.

## Requests

**Chat.**
- History in Ollama's shape becomes Responses `input` items:
  - Text goes in role messages; images become `input_image` parts with data URLs.
  - Tool calls become `function_call` items, and their results `function_call_output` items. Ids are kept, or numbered as on the compatible type.
- Fields:
  - `max_output_tokens`, `temperature` and `top_p`.
  - `reasoning: {summary: "auto", effort}` on a reasoning model; the summary is asked for even at Model default.
  - `text.format` as `json_object`, or `json_schema` with `strict: false`.
  - Tools are flattened to `{type: "function", name, description, parameters, strict: false}`; strict mode would refuse a schema that leaves anything open.
  - `top_logprobs` with `include: ["message.output_text.logprobs"]`.
  - `include: ["reasoning.encrypted_content"]` on a reasoning model, and each reasoning item a reply carried sent back at its place (see Open).
- The stream:
  - Text deltas, with their logprobs, which already have the Chat Completions shape.
  - Reasoning summary deltas, each part a paragraph of its own.
  - Function calls by `output_index`.
  - `response.completed` ends with `stop` or `tool_calls`; `response.incomplete` ends with `length` for `max_output_tokens`.
  - `response.failed` and `error` events raise with OpenAI's message.
  - Usage maps to the prompt, output, cached and reasoning token counts.
  - A reasoning item's encrypted content is kept on the last chunk (see Open).

**Embeddings.**
- `dimensions` works on `text-embedding-3-*`. `text-embedding-ada-002` refuses it in OpenAI's words.
- The context is 8191 tokens. `refuses_long_input` stays off, so the application checks and shortens over-long text itself instead of having it refused part way through an index.

**Images.**
- Every image model offers:
  - aspect ratio 1:1, 3:2 or 2:3, sent as `size` 1024x1024, 1536x1024 or 1024x1536
  - quality low/medium/high
  - output format png/jpeg/webp
  - background transparent/opaque
  - 1 to 10 images
  - up to 16 references
- gpt-image-2 refuses a transparent background, so it offers opaque only.
- References go to `/v1/images/edits` as JSON (`images: [{image_url}]`), which OpenAI accepts; no multipart was needed.
- Answers are `data[].b64_json`. The cost is unknown: OpenAI gives tokens, not a price.

**Decisions.** OpenAI's Decisions API ([reference](https://developers.openai.com/api/reference/resources/decisions/methods/create)) is not System One. It was missed at first, when only `/v1/systemone` (404) was checked. The provider translates in both directions, so the decision tab, storage and `decision.parse_result` are unchanged.
- **Models.** `gpt-6-luna` is the only model the reference lists and the only one the endpoint accepted on 2026-11-24. Eleven other gpt-5.5 to gpt-6.2 models were refused as not existing. The model list does not mark decision models, so `list_decision_models` gives the listed models whose base name is in `DECIDERS`. `gpt-6-luna` also stays in the chat list, because it chats too.
- **Questions** go as a list, each named:
  - `noul` becomes `predicate`. Its true/false descriptions, which a predicate has no field for, are added to the instructions.
  - `choice` options become `choices: [{value, description}]`, and `score` levels become `levels: [{label}]`. A description or label given as JSON is sent as JSON text.
  - Instructions given as JSON become an `input_json` part. A question without instructions is asked by its name, since the API requires them.
  - `box` is refused before sending: the API takes predicate, choice and score only.
- **Input.** Text state is the `input` string. JSON state is an `input_json` part, or JSON text where it is not an object or a list of objects. Images are `input_image` data URLs in the same user message, converted to PNG or JPEG first.
- **Answers.** The list is turned back into a map by question name, or by place where an answer has no name:
  - `predicate` gives `noul` from its probability.
  - Choice and score probabilities become maps, and a score's labels become its legend.
  - A refusal stays a refusal. Any other answer type is kept as it came and reads as invalid.
  - Usage passes through. There is no cost.
- **Limits:** 400 questions per request.

**Errors.**
- A 401 gets the usual key message.
- A 403 (organisation verification, region, project limits), a 404 (unknown model) and a 429 with `insufficient_quota` are shown in OpenAI's own words.
- Any other 429 gets the rate-limit message.

## Checked against api.openai.com on 2026-11-24, through `OpenAIProvider`

- The connection check, and a wrong key refused with the key message at the check and at chat.
- Lists of 53 chat, 3 embedding and 11 image models.
- Embeddings on `text-embedding-3-small`: 1536 dimensions, and 256 when asked. ada-002 refused 256 in OpenAI's words.
- On `gpt-5.4-nano`:
  - Text, and thinking Off, Low, High and Max (sent as xhigh). High and Max streamed a reasoning summary.
  - A tool round trip, with the call id kept and also with the id missing from history.
  - JSON mode and a JSON schema.
  - An image input.
- On `gpt-4.1-mini`: logprobs with two alternatives, and a 16-token limit ending with `length`.
- An unknown model refused in OpenAI's words (404).
- Images:
  - gpt-image-1-mini at low quality in each aspect ratio, as PNG, JPEG, and WebP with a transparent background; each came back at the size asked.
  - An edit with one reference.
  - A transparent background on gpt-image-1.5, 2.5 and 2.6, and chatgpt-image-latest; refused on gpt-image-2.
  - 3:2 and 2:3 honoured on gpt-image-2, 2.5-sunburst and 2.6-flare. Without a size, 2.5 and 2.6 chose sizes of their own (1254×1254, 1312×1199).
- Decisions on `gpt-6-luna`:
  - A noul, a choice and a score question, read through `decision.parse_result` as calm, urgency 2.0, and so on.
  - An image with JSON state.
  - A box question refused before sending.
  - `gpt-5.4-nano` refused in OpenAI's words (404).

  Each costs a few hundred input tokens and no output tokens.
- Estimated spend: about $0.30 of the $2 allowed. The API does not report cost to a project key.

## Not checked

- The 403 and `insufficient_quota` 429 responses; the tests use bodies in OpenAI's shape.
- The host editor, composer and a chat in the running application. The GTK tests cover them on Broadway.
- Building a knowledge collection or an image session in the running application.

## Open

- ~~Encrypted reasoning items are not carried between turns.~~ **Closed on 2026-12-13 by [WP-250](new-features/development/step-10.md#wp-250-openais-reasoning-carried),** on [WP-243](new-features/development/step-10.md#wp-243-reasoning-carried-between-turns)'s mechanism, as measured in WP-242 (`experiments/wp242/results.md`, "OpenAI: reasoning carried"):
  - **Asked for:** `include: ["reasoning.encrypted_content"]` on every request to a model whose row in the table has efforts, beside `message.output_text.logprobs` where logprobs are asked; still `store: false`. A model that does not reason is asked for none.
  - **Kept:** each `response.output_item.done` whose item is `reasoning` with a non-empty `encrypted_content` becomes one part on the reply's last chunk, `{value: <the encrypted content>, type: "reasoning", call: <the place of the call it came before>}`, with no `call` where it came before the text or before nothing. An item with no or empty content is not kept. The summary is shown as thinking, as before, and is not in the part. Only the item's end is read: the content it began with is not the same.
  - **Sent back:** through `carried_for`, to the same host, type and model only, also from before an agent's summary (`carries_reasoning`, `carries_past_summary`: the API takes an item alone, in any order). Each as `{type: "reasoning", encrypted_content, summary: []}` (no `id`; `summary` is required) before its call, or before the reply's text where it has no call; one whose call is not in the reply goes before the first call. A value that is not a non-empty string is left out.
  - **The one resend:** an HTTP 400 with the code `invalid_encrypted_content`, before anything streamed, on a request that held an item, is sent once more with none; the refused items are not carried again while the application runs (`base.keep_refused`), and the last chunk says `reasoning_resent_count`. This is what a key changed in place to another organisation's meets. No other error is resent, nor one in the stream.
  - **The usage:** `eval_reasoning_count` from `output_tokens_details.reasoning_tokens`; `eval_count` stays `output_tokens`, which holds them.
  - **Real check (the lead):** a run of three turns on the real API that sends back what it was given.

    | Date | Model | Turns | Items sent back | Refused | Resent |
    |------|-------|-------|-----------------|---------|--------|
    | 2026-12-13 | `gpt-5.4-nano`, thinking High | an agent's run of four requests (`ls`, `read`, `read`, the answer), through Tureen's own engine on a scratch store | the first reply's one item, sent back with each of the three later requests | none | none |
- The model table must be updated as OpenAI adds models. An unknown model gets the conservative defaults above.
- `minimal` (gpt-5 family) is not offered, since the application has no level for it.

## Translations

Four strings were added to the template and the 14 catalogs: "OpenAI", "OpenAI requires {0}." (made from each catalog's Vercel sentence), the sampling rule, and "The response failed." They are machine translated and have not been reviewed by native speakers.

## Changed by step 14 of the new-features plan (noted on 2026-12-25)

This page was written for the first build of the type and is not rewritten. What [step 14](new-features/development/step-14.md) added, each measured in [WP-317](new-features/experiments/wp317/results.md):

- **The web search.** A chat or an agent's run can let OpenAI search the web: every chat model but `gpt-4.1-nano` (`NO_SEARCH`), which now answers 404 as a model too. A request that offers it has `{"type": "web_search"}` after the functions among `tools`, `max_tool_calls`, and `web_search_call.action.sources` last in `include`.
- **The stream** then also has `web_search_call` items: a completed one whose action is `search` is a search, with its queries and the addresses it found; a failed one is a search with its error; one that opened a page is no search and is not counted; one left unfinished by `max_tool_calls` is nothing. The sources under a reply are the `url_citation` annotations of its text. The count is `tool_usage.web_search.num_requests`. Nothing of a search is sent back with the next turn.
- **PDFs.** Each PDF of a user's message is an `input_file` part (`filename` `document.pdf`, `file_data` a data address, no `detail`) before the message's text and its images, for every chat model. The PDFs and images of a request are held to 50 MB before anything is sent. A page counts 1,000 tokens in the context's estimate.
- **A chat model not in the table** is also taken to search and to read PDFs.
- **The limits** ("Limits … are given for gpt-4.1, gpt-4o, o3 and gpt-5 to 5.3") now run to the newest models in `LIMITS`, and a chat model the table does not name takes 400,000 and 128,000: see `documentation/model-updates.md`, which says what to update as models come out.

