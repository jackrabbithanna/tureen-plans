# Multiple model providers

## Summary

Gnollama speaks only Ollama's native API. Phase 1 of the [architecture updates](architecture-updates.md) built the provider seam and left the OpenAI-compatible provider undone. This plan finishes that work, in the same application, for LM Studio, llama.cpp, vLLM, OpenRouter, and any other OpenAI-compatible server. The facts it rests on are in the [model provider research](model-provider-research.md).

The phases run in order: 1, 2, 2b, 3, 3b, and 4 are done, which is the core work; 3c waits for a server to test against; 5, 6, and 7 are optional. Phase 8, added later and done, is a type for the Vercel AI Gateway. Phase 3b depends only on Phase 3, so it can follow Phase 4 if knowledge is wanted sooner. Each phase is an independently reviewable change that leaves the suite passing.

Decisions taken:

- **Named host types.** The host editor offers LM Studio, llama.cpp, vLLM, OpenRouter, and a generic "OpenAI-compatible" type. One base class does chat, embeddings, and streaming. Each named type adds only its metadata lookup, default URL, and key rule. This replaces "no per-vendor subclasses" in the architecture updates.
- **Generate is unavailable on the new hosts.** The Generate tab says so; it is not emulated through chat.
- **Knowledge is supported**, with a fingerprint where Ollama has a digest.
- **Native extras come last and are optional**: llama.cpp timing statistics, and LM Studio model loading and retention.

Decisions taken on 2026-11-24, after Phases 1 and 2 and the first tests against LM Studio:

- **llama.cpp and vLLM wait.** Phase 3 builds the LM Studio and OpenRouter types, which can be tested live. The other two move to Phase 3c and use the generic type until then.
- **A response's header shows the host's name and the model**, for every host type.
- **Statistics show what was reported.** Fields the server did not send are left out, and total time and tokens per second are measured locally and labelled as such.
- **A key survives a type change when the address is unchanged.** It is dropped when the address changes.
- **Values for options a host or model lacks are remembered** with the chat and return when a host that accepts them is selected.
- **The context size of an LM Studio model is shown in Phase 3 and set from Gnollama only in Phase 6.**
- **Hosts are identified by type and address** in every cache, fixed at the start of Phase 3.
- **OpenRouter prices are shown in Phase 3b**: a model's prices in its details, and a summary to the right of the model selector that says whether the selected model is free, what it costs, and what it can do. An estimate of what one response cost waits for Phase 7.

Constraints for every phase:

- Preserve existing conversations, drafts, attachments, tool rounds, embedding indexes, and historical citations.
- No change in behaviour for Ollama and Ollama Cloud hosts unless the phase says so.
- An option a host lacks is disabled with an explanation, never silently dropped.
- A provider never holds an API key; it looks the key up as the request is prepared.
- Any schema change is an ordered migration with the existing backup and upgrade-error workflow. None is expected.

## Design

Each new provider produces the shapes the application already reads, so most callers do not change.

- `list_models` returns entries with `name` and a `digest`. For these providers the digest holds a fingerprint built from what the server reports.
- `show_model` returns the `capabilities` list (`vision`, `tools`, `thinking`, `embedding`) and the `details` that `ChatInput.set_model_details`, `widgets/knowledge_common.py`, and the model manager read. Where a server reports nothing, the key is absent and the existing "unknown" behaviour applies.
- `chat` yields the chunks `RequestState.consume` reads.
- What a provider cannot do is a `Capabilities` flag.

## Implementation phases

### 1. Capability record and Generate gating - DONE

**Problem.** `Capabilities` cannot say that a host lacks `top_k` and `min_p`, a context-size option, thinking text, or timing statistics, so those options would be dropped without notice. `raw_generate` is declared but nothing reads it, so the Generate tab would fail on a host without it.

**Changes.**

- Add to `Capabilities` (`src/providers/base.py`): `sampling_extras` (`top_k`, `min_p`), `context_size` (`num_ctx`), `thinking_text`, `timing_stats`, and `model_verification` (a true digest, not a fingerprint). Both Ollama providers set the values that match what they do today.
- Add `key_optional` to `Provider` beside `requires_key`.
- Read `raw_generate`: the Generate tab disables sending and shows a notice for a host without it, and `ChatController.send` refuses the request (`src/tab.py`, `src/chat_controller.py`).
- `OptionsPanel.set_capabilities` (`src/widgets/options_panel.py`) disables the fields for the new flags and leaves their values out of the request. Target validation in `src/comparison.py` and `src/model_conversation.py` rejects them as it rejects keep-alive.
- No new provider in this phase.

**Validation.**

- Each new flag, when false, disables its control with a notice and keeps the value out of the request body.
- Nothing changes for Ollama and Ollama Cloud hosts; existing tests pass unchanged.

### 2. Base OpenAI-compatible provider - DONE

**Problem.** A server that speaks only the OpenAI-compatible API cannot be added as a host.

**Changes.**

- Add `src/providers/openai.py` with `OpenAICompatibleProvider(Provider)`, kind `openai`, optional key.
  - `list_models` from `/v1/models`, and `probe`.
  - The bearer header through the `prepare` hook and 401, 403, and 429 messages through `explain`, as `OllamaCloudProvider` does.
  - `chat` over `/v1/chat/completions` with `Transport.stream_lines` and a `decode` hook for `data:` lines and `[DONE]`. It sends `stream_options.include_usage`.
- Translate the request:
  - `num_predict` to `max_tokens`, omitted when `-1`; `stop`, `seed`, `temperature`, and `top_p` as they are.
  - `format` to `response_format`.
  - Thinking levels to `reasoning_effort`.
  - Images to `image_url` parts holding data URLs.
  - Tool calls with string arguments, and tool results with a `tool_call_id`, made up when a stored call has none.
- Translate the response: content; `reasoning_content` or `reasoning` deltas to `thinking`; tool-call deltas assembled into whole calls; logprobs; `usage` and `finish_reason` to the keys in `METRIC_KEYS` (`src/session.py`).
- Register the class in `PROVIDERS` (`src/providers/registry.py`). `ProviderRegistry.local(url)` assumes Ollama; keep it for the Ollama-only pull and unload paths and name it so.
- `ChatStorage.save_host` (`src/storage.py`) accepts an optional key: stored when given, cleared when removed, never demanded.
- Host editor (`src/host_manager.py`, `src/host_edit_dialog.ui`): build the type list from `PROVIDERS`, and drive the URL field, key field, key link, and default name from class attributes, not from `provider == 'ollama_cloud'`.
- The generic type reports no model details. Thinking, vision, and tool support stay unknown, and the composer says so.

**Validation.**

- Loopback fixtures for an OpenAI-compatible server: streaming, tool-call deltas, thinking deltas, the usage chunk, a mid-stream error, cancellation that closes the socket, 401 and 429 mapping, key redaction.
- The request-body test in `tests/test_settings.py` covers the new class: only translated `WireOptions` fields, and none that the capabilities disable.
- A conversation started on an Ollama host, with tool rounds and images, continues on the new host.
- Comparison and model-to-model runs across mixed host types.

### 2b. Follow-ups to Phase 2 - DONE

**Problem.** Testing Phase 2 against LM Studio left three things that read wrongly or get in the way of Phase 3.

**Changes.**

- **Response header.** `AiBubble` shows "host name (model)". Phase 2 left the model name alone. A response records its host's address and, from this phase, its host id and name in `api_details`. An older message is matched to a configured host by address; where none matches, the header shows the model alone.
- **Statistics.** `format_statistics` (`src/bubbles.py`) leaves out a field whose value the server did not report. `RequestRunner` records the time from sending the request to its end and to the first token; where the provider lacks `timing_stats`, the line shows total time and tokens per second from those, marked as measured locally. The local figure includes network delay and model loading. Ollama hosts keep their server-reported figures.
- **Key on a type change.** `ChatStorage.save_host` keeps the stored and session key when the type changes and the address does not, and the new type takes a key. It still drops the key when the address changes or the new type takes none. The host editor's hint and "Remove the saved key" follow the same rule.
- **Host editor placeholders.** The name and address placeholders come from the selected type, not Ollama's examples for all.

**Validation.**

- A response on a host of each type shows that host's name; a message saved before this phase shows its host's name when the address still matches a host, and the model alone otherwise.
- The statistics line on an `openai` host shows token counts, a locally measured total and rate, and no "Unavailable"; on an Ollama host it is unchanged.
- Storage tests for the four type-change cases: same address with a keyed new type (kept), same address with a keyless new type (dropped), new address (dropped), new key entered (replaced).

### 3. LM Studio and OpenRouter types - DONE

**Problem.** The generic type knows nothing about a model, though these two servers report a good deal. Several caches also identify a host by address alone, so a generic host and a named host at one address would share a model list and model details.

**Changes.**

First, identify a host by type and address wherever it is a cache or reservation key: the model catalog (`src/services.py`), `ChatController.check_target`, the comparison and model-conversation validators, and the model manager's busy and reserved checks. `KnowledgeService.require_host` is changed with them.

Then add two subclasses of `OpenAICompatibleProvider` that override `list_models` and `show_model`, and set a default URL and key rule:

| Type | Default URL | Key | Metadata source | Fingerprint |
| --- | --- | --- | --- | --- |
| LM Studio | `http://localhost:1234` | optional | `/api/v1/models` | `key`, `selected_variant` if present, `quantization.name`, `size_bytes` |
| OpenRouter | `https://openrouter.ai/api` (fixed) | required | `/api/v1/models` | `canonical_slug` |

Both:

- Map their fields to the `show_model` shape: context length, `vision`, `tools`, `thinking_levels`, `embedding`, and size and quantization for the model manager. The research document has the field-by-field table.
- Leave a capability out when the server is silent about it, so the composer says "unknown".
- The model manager (`src/model_manager.py`) shows what the type reports. Pull, delete, and running models stay hidden through the existing flags.

LM Studio:

- A missing `reasoning` object means unknown, not "does not think". Where it is present, its `allowed_options` are the levels offered. Two models on the test server offer only `off` and `on`; find out how `/v1/chat/completions` takes those before building the control, since the generic provider sends only low, medium, and high.
- `trained_for_tool_use` sets the tool notice and never blocks tool calling; a model reporting `false` returned correct tool calls.
- Chat and embedding models are told apart by `type`. The server lists a bundled embedding model that LM Studio's own window does not show.
- Context length is the loaded instance's `context_length` when the model is loaded and `max_context_length`, labelled as the maximum, otherwise. A model loads with far less than its maximum, and the user sets that in LM Studio. Refresh the details after a request, since loading changes them. Gnollama's context-size field stays disabled until Phase 6.
- JSON mode is sent as a schema of `{"type": "object"}`. LM Studio refuses `response_format` of type `json_object`.
- Test whether the server accepts `top_k` and `min_p` on `/v1/chat/completions`, and set `sampling_extras` to match.

OpenRouter:

- `show_model` keeps `supported_parameters` and the `reasoning` object in the details it returns, for Phase 3b. In this phase the options panel still follows the provider's `Capabilities` alone.
- Find out whether the model list needs the key, and what the embedding catalog adds, before Phase 4 relies on either.

**Validation.**

- A recorded model list for each type, normalised to the `show_model` shape, as a fixture.
- The composer shows the right vision, tool, and thinking state for a model of each kind, and "unknown" where the server is silent.
- A generic host and an LM Studio host at one address keep separate model lists and details.
- JSON mode on an LM Studio host returns JSON.
- Manual runs against LM Studio and OpenRouter, including a keyed host, which Phase 2 could not check.

### 3b. Per-model capabilities - DONE

**Problem.** `Capabilities` belongs to the provider class, so every model on a host gets the same options panel. On OpenRouter the models differ: one accepts `top_k` and logprobs, the next rejects them. A provider-wide record must either disable an option for every model or let a request fail for some.

**Changes.**

- Add `Provider.model_capabilities(details)` (`src/providers/base.py`). It returns the `Capabilities` for one model, given what `show_model` returned. The default returns the provider's own record, so every other provider is unchanged.
- `OpenRouterProvider` overrides it and narrows its record with `dataclasses.replace`, from `supported_parameters`:

  | Flag | Kept when the model lists |
  | --- | --- |
  | `sampling_extras` | `top_k` and `min_p` |
  | `logprobs` | `logprobs` |
  | `structured_output` | `structured_outputs` or `response_format` |
  | `tools` | `tools` |
  | `thinking_levels` | `reasoning` or `reasoning_effort` |
  | `thinking_text` | `include_reasoning` or `reasoning` |

  The override only removes capabilities; it never adds one the provider lacks.
- While a model's details are loading, or when they could not be fetched, the provider's record applies.
- One function decides, and both the view and validation call it:
  - The chat tab (`src/tab.py`) calls `OptionsPanel.set_capabilities` on host change, as now, and again on `ChatInput`'s `capabilities-changed`, which already fires when details arrive.
  - The comparison editor and the model-conversation target picker (`src/widgets/comparison_view.py`, `src/widgets/model_target.py`) do the same for each target.
  - `ChatController.send` and target validation in `src/comparison.py` and `src/model_conversation.py` check the request against the model's record, where they check the provider's today.
- A value entered for an option the selected host or model lacks stays in the panel and in the saved chat options, is not sent, and applies again when one that accepts it is selected. Phase 1 does not do this: it keeps the value in the field and the draft and loses it on a save. Store such values with the chat's options, apart from what is sent, for every disabled option: the Phase 1 fields, keep-alive, the output mode, tool calling, and logprobs. `RequestSettings.to_chat_options` and `from_chat_options` (`src/records.py`) carry them; the stored JSON gains keys and needs no migration.
- Disable tool calling and logprobs in the panel for a host or model without them. Phase 1 left that to validation.
- `seed`, `stop`, and `max_tokens` have no flag. If a model omits one of them, leave that field out of the request body and say so in the provider notice. Add a flag only if testing shows models that reject these often enough to matter.
- Show OpenRouter's prices. The model list gives a `pricing` table for every model, in US dollars per token, as strings: `prompt` and `completion` always, and on some models `input_cache_read`, `input_cache_write`, `web_search`, `internal_reasoning`, and prices for images and audio.
  - `OpenRouterProvider.show_model` returns the prices, and the model details dialog (`src/model_manager.py`) shows the prompt and completion price per million tokens, and the others the model has. A model whose every price is zero reads "Free".
  - Prices are shown as the catalog gave them when the list was read. Say so near them, since they change.
  - This needs no capability flag: a provider that returns no prices shows none.
- Add a model summary to the right of the model selector in `ChatInput` (`src/widgets/chat_input.py`, `chat_input.ui`). It describes the selected model, from the details `show_model` returned:
  - "Free", or the prompt and completion price per million tokens, where the provider gave prices.
  - What the model can do: images, tools, thinking, and its context length. Each is shown as supported, not supported, or left out where the server did not say, through `supports`. On LM Studio the context length is the loaded one, or the maximum marked as such.
  - It is empty while details load and for a model the server says nothing about, and it is hidden when empty. The model name in the selector is unchanged, so what is stored and sent stays the model id.
  - It wraps below the selector where the composer is narrow. Give it text a screen reader can read, not icons alone.
  - It works for every host type: an Ollama model shows its capabilities and no price.
  - Ollama gives a model's context length in `model_info`, under a key named for the architecture (`<architecture>.context_length`), and nothing reads it today. `OllamaProvider.show_model` adds it to what it returns under the `context_length` key the other types use, so the summary reads one key for every host. This is the model's maximum; the context a request runs with is still the context-size option.
  - LM Studio's `trained_for_tool_use` is advice: a model reporting `false` returned correct tool calls. Where it is false, the summary says the model is not trained for tools, not that it lacks them, and tool calling stays available. This needs the provider to say which kind of "no" it is; add a key to the details for it, and do not read the host type in the widget.
  - The capability notice under the composer keeps its job of saying what stops a send or needs action, such as draft images on a model without vision. Drop from it what the summary now says, so nothing is stated twice.
  - The comparison and model-conversation target pickers build on `ChatInput`; check that the summary fits each target's row, and hide it there if it does not.
  - The model manager's list is left as it is; its details dialog shows the prices.
- OpenRouter leaves out an option a model lacks and does not refuse the request. On a model that lists neither, `top_k` and `min_p` had no effect and a request for logprobs returned none, with no error. So this phase is what tells the user; nothing else will.
- Confirm before building: whether `supported_parameters` is what every upstream provider of a model accepts, or what any one of them accepts. If it is the latter, send OpenRouter's routing option that requires a provider supporting the parameters in the request.

**Validation.**

- An OpenRouter model without `tools` or `logprobs` in `supported_parameters` has those controls disabled with a notice, and they are enabled again on switching to a model that lists them.
- A stored value for a disabled option is kept through a save and reload, and is absent from the request body.
- The send path and both target validators refuse what the panel disables: a request built without the view, as in `tests/test_chat_controller.py`, cannot carry an option the model lacks.
- Hosts of every other type show the same panel before and after this phase.
- Manual: two OpenRouter models with different `supported_parameters`, in one chat and side by side in a comparison.
- A recorded priced model and a free one show their prices and "Free" in the details dialog, and the summary beside the model selector reads "Free" for the free one and gives the two prices for the other. A host of another type shows no prices.
- The summary shows supported, unsupported, and unreported capabilities for a model of each kind on Ollama, LM Studio, and OpenRouter, is hidden for a generic host's model, and wraps at a narrow width without widening the composer.
- An Ollama model shows its context length, from a recorded `/api/show` result. An LM Studio model reporting no training for tools reads "not trained for tools", and tool calling can still be switched on for it.

### 3c. llama.cpp and vLLM types (when a server is available)

**Problem.** These two servers report model metadata too, but neither can be tested yet, and the llama.cpp field names in the research come from a summarised read of its README.

**Changes.** Begin by checking the field names against a live server. Then add two more subclasses in the manner of Phase 3:

| Type | Default URL | Key | Metadata source | Fingerprint |
| --- | --- | --- | --- | --- |
| llama.cpp | `http://localhost:8080` | optional | `/v1/models` `meta`, `/props` | `size`, `n_params`, `n_embd` |
| vLLM | `http://localhost:8000` | optional | `/v1/models` | `root`, `max_model_len` |

Both accept `top_k` and `min_p` according to their documentation; confirm it, then set `sampling_extras`. Until this phase, these servers are added as the generic type.

**Validation.** As for Phase 3, with a manual run against each server.

### 4. Embeddings and knowledge - DONE

**Problem.** Knowledge collections need embeddings and a model identity. The new hosts have `/v1/embeddings` but no digest, and no way to refuse truncated input.

**Changes.**

- `embed` over `/v1/embeddings` in the base class, with the vector checks `OllamaProvider.embed` makes. Set `embeddings` on the types that offer it.
- No `truncate` flag exists. Where the type reports a context length, refuse a chunk whose estimate exceeds it before sending.
- `model_identity` (`src/knowledge.py`) works on the fingerprint unchanged. Where `model_verification` is false, the collection editor and the index details say the model cannot be fully verified. The generic type uses the model id alone.
- Embedding model list (`src/widgets/knowledge_common.py`): LM Studio by `type`, OpenRouter from `/api/v1/embeddings/models`. The generic type lists every model, as llama.cpp and vLLM will.
- Read the index's dimensions from the first returned vector; no server lists them.
- Collections, indexes, and the knowledge options saved with a chat store the embedding host's address alone. Since Phase 3, `KnowledgeService.require_host` takes the host at that address that can embed and prefers an Ollama one. Once a second type can embed, store the host's type or id with them, in an ordered migration, and make the two embedding host pickers (`src/widgets/knowledge_common.py`, `src/widgets/source_views.py`) select by the same identity.
- Context length now comes from `show_model` on the LM Studio and OpenRouter types. If the chunk check reads it through the catalog, the catalog needs a way to drop one model's details after a request, because loading a model on LM Studio changes them.

**Validation.**

- Build and query a collection on a fingerprint host through the loopback fixture.
- A changed fingerprint is refused as a changed digest is.
- An over-long chunk is refused before the request where the context length is known.
- Existing collections on Ollama hosts are untouched; the embedding-host tests pass unchanged.
- Manual: a collection on LM Studio and one on OpenRouter.

### 5. llama.cpp timing statistics (optional)

**Changes.** Map the `timings` object of a llama.cpp response to the duration metrics, and set `timing_stats` for that type, so its figures come from the server and not from the local clock of Phase 2b. Needs Phase 3c.

**Validation.** The statistics line on a llama.cpp response is as complete as on an Ollama response.

### 6. LM Studio model management (optional)

**Changes.** Offer load, unload, and download through `/api/v1/models/*`, show loaded instances as running models, and send the per-request `ttl` as keep-alive. First confirm that the route used accepts `ttl`. Enable the context-size field for LM Studio hosts: load the model with that `context_length` before the first request and reload it when the value changes, telling the user that a reload is happening.

**Validation.** The model manager's running, unload, and pull paths work against LM Studio as they do against Ollama, with the loopback fixture and a manual run.

### 7. Response cost estimate (optional)

**Changes.** Show what a response on an OpenRouter host cost, beside its statistics. First check whether the final usage chunk carries a cost; if it does, show that figure, and estimate from the token counts and the Phase 3b prices only where it does not. Record the figure in the response metadata, so a saved message shows what it cost when it was made. Decide then whether a chat shows a running total.

**Validation.** A loopback response with a known usage shows the expected cost; a saved message shows the same figure after the catalog's prices change; a host of another type shows none.

The Vercel AI Gateway's final usage chunk carries a `cost` (see Phase 8), so this phase can cover that type too.

### 8. Vercel AI Gateway type - DONE

**Problem.** The Vercel AI Gateway is a hosted OpenAI-compatible service like OpenRouter, with a public model list that says what each model costs, takes, and can do. As a generic host it would show none of that, and its list mixes chat models with image, video, and speech models.

**Changes.**

- Move the per-model narrowing of Phase 3b out of `OpenRouterProvider` into `src/providers/openai.py`, since the gateway's list uses the same `supported_parameters` names.
- Add `VercelProvider` (`src/providers/vercel.py`), a subclass of `OpenAICompatibleProvider`:

  | Type | Default URL | Key | Metadata source | Fingerprint |
  | --- | --- | --- | --- | --- |
  | Vercel AI Gateway | `https://ai-gateway.vercel.sh` (fixed) | required | `/v1/models` | `id`, `released` |

- One list serves chat and embedding models, told apart by `type`. Every other type is left out.
- Map the list to the `show_model` shape: context length, `vision` from the tags, `tools` and the thinking levels from `supported_parameters` and `reasoning_options`, and the prices under the names the summary reads.
- Thinking goes as the `reasoning` object, as on OpenRouter.
- The connection check asks for the credit balance, which needs the key, since the model list does not.
- 402 and 403 show the gateway's own message. They are about credit, a payment method, or the free tier, not the key.

**Validation.**

- A recorded model list as a fixture, with a model of each thinking kind, one without tags, an embedding model, and an image model.
- Loopback tests for the lists, details, narrowing, request body, error messages, connection check, a tab send, and an embedding call.
- Existing OpenRouter tests pass unchanged after the narrowing moves.
- Manual runs against the gateway with a key.

### Prompt caching on OpenRouter and Vercel ([WP-251](new-features/development/step-10.md#wp-251-prompt-caching-for-every-host-that-takes-it)) - DONE

Always on, with no switch (the user's choice, 2026-12-17). Measured on both services with `anthropic/claude-haiku-5.5` and Google's Gemini models (WP-242's `c1.py`, and the loop of two markers on a Gemini model for WP-251's review).

- **Which models are marked, by the start of their id** (`CACHE_MARKED` in each type's module): `anthropic/` alone on both, after a leading `~` where the id has one (an alias) on **OpenRouter**. **A Gemini model is sent no marker:** through OpenRouter, a marker that moves with each request made it write a new cache of the whole prompt at every request, at more than the plain price (measured: $0.0103 for a loop of four against $0.0045 unmarked); through Vercel it lets a marker pass. On both it caches by itself. Every other model, and every other OpenAI-compatible type (the generic one, LM Studio, the Inference Manager, OpenAI's own), is sent the body it was sent before, byte for byte.
- **What is marked, and where:** `cache_control: {"type": "ephemeral"}` (five minutes) on a text part of a message's content, the one form both services take. Two markers: the system message, and the last message of the history, which may be a `user` or a `tool` message (both measured). The marked message's content, where it is a string, becomes a list of one text part; only those two messages change. Where the last message's content is a list, its last text part that is not empty is marked; where it has none (an empty text, an image alone, a reply that said nothing), there is no history marker. With no system message, only the history's. No field at the top of the request (Vercel ignores it), no `providerOptions` (OpenRouter ignores it).
- **What is read:** from the cache, `usage.prompt_tokens_details.cached_tokens` as before; **written to one**, `usage.prompt_tokens_details.cache_write_tokens` (OpenRouter's) or, where that is absent, `usage.cache_creation_input_tokens` at the top of the usage (Vercel's), as `prompt_eval_cache_write_count`: a whole number of zero or more, kept on the last chunk and in the stored figures, a zero among them. `prompt_tokens` holds both on both services. It goes to the usage as `cacheWriteInputTokens` only where it fits beside the cached count within the prompt's (the two are disjoint; a marked Gemini request gave both as the whole prompt), and to the reply's figures as "Written to cache: *n* tokens" only where it is above zero.
- **Cost:** each service's own `cost` counts the tokens written and read, and wins. Where it is missing, the model's `input_cache_write` price (OpenRouter's entry has it; Vercel's list is mapped to it) prices the tokens written, as `input_cache_read` prices those read.
- **Measured:** a run of four requests read all that came before each time and wrote the 50 to 62 new tokens; $0.00029 with the markers against $0.00124 without on OpenRouter, $0.00028 against $0.00132 on Vercel. One request alone pays about a fifth more.
- **By the documentation, not measured:** the host looks back about 20 blocks from a marker for an earlier cache entry, so a reply with ten or more calls at once (each call and each result a block) may leave its next request reading only the system prompt from the cache.
- **A request sent once is written and never read:** an agent's summary of its history, `generate_text`, a comparison's column. Each pays a quarter more on its input for a cache nothing reads, by the user's choice of always on.

**For the lead's real check** (an agent's run of five turns on each service; tokens read from the cache from its second turn):

| run | request | written | read | charged | charged without |
| --- | --- | --- | --- | --- | --- |
| OpenRouter, `anthropic/claude-haiku-5.5`, 2026-12-17 | 1 | 1,784 | 0 | $0.000261 | $0.000216 |
| OpenRouter, `anthropic/claude-haiku-5.5`, 2026-12-17 | 2 | 138 | 1,784 | $0.000060 | $0.000217 |
| OpenRouter, `anthropic/claude-haiku-5.5`, 2026-12-17 | 3 | 114 | 1,922 | $0.000058 | $0.000228 |
| OpenRouter, `anthropic/claude-haiku-5.5`, 2026-12-17 | 4 | 113 | 2,036 | $0.000059 | $0.000240 |
| OpenRouter, `anthropic/claude-haiku-5.5`, 2026-12-17 | 5 | 112 | 2,149 | $0.000093 | $0.000283 |
| OpenRouter, the run | all five | 2,261 | 7,891 | **$0.000531** | **$0.001184** |
| Vercel, `anthropic/claude-haiku-5.5`, 2026-12-17 | 1 | 1,784 | 0 | $0.000288 | $0.000215 |
| Vercel, `anthropic/claude-haiku-5.5`, 2026-12-17 | 2 | 138 | 1,784 | $0.000060 | $0.000217 |
| Vercel, `anthropic/claude-haiku-5.5`, 2026-12-17 | 3 | 114 | 1,922 | $0.000058 | $0.000228 |
| Vercel, `anthropic/claude-haiku-5.5`, 2026-12-17 | 4 | 113 | 2,036 | $0.000059 | $0.000239 |
| Vercel, `anthropic/claude-haiku-5.5`, 2026-12-17 | 5 | 112 | 2,149 | $0.000099 | $0.000284 |
| Vercel, the run | all five | 2,261 | 7,891 | **$0.000565** | **$0.001182** |

Two runs of the same task on each service through Tureen's own engine, the second with the markers taken out; the sums are each service's own `cost` for each reply. Each request after the first read all that the one before it sent and wrote only what was new.

## Validation across phases

- Run the suite in the Flatpak build environment (`flatpak build _flatpak`, Broadway display). `ruff check .` and `mypy` pass. New GTK-free modules join the `check_untyped_defs` list in `pyproject.toml`.
- `tests/test_architecture.py` continues to pass: no key held by a provider, no `.db.` outside the persistence modules.
- After each phase, test by hand against LM Studio and OpenRouter, which are available now, and against llama.cpp and vLLM when they are. Record the evidence under `docs/validation/`.

## Out of scope

**Noted on 2026-12-13:** two more host types, Anthropic and Google Gemini, are planned in [step 10 of the new-features plan](new-features/development/step-10.md#the-anthropic-and-gemini-host-types), as the OpenAI type was added after this plan. Neither is built.

- Decision models. They have their own interaction type, recorded in [Decision interaction type](decision-interaction-type.md).
- A fork or a rename of the application.
- The OpenAI Responses API and `/v1/completions`.
- vLLM's `/version` and server information.

## Delivery

Deliver every phase on the `provider-capabilities` branch (pull request 21), one commit or more per phase, made by the maintainer when the phase is done. Phases 2, 2b, 3, 3b, 3c, 4, and 6 change visible behaviour: update translations, README, screenshots, and release metadata with them. Add an implementation record to this document as each phase lands, as the architecture updates did.

## Implementation record

### Phase 1

Implemented on the `provider-capabilities` branch. No schema change, and no change in behaviour for Ollama or Ollama Cloud hosts through the interface.

- `Capabilities` (`src/providers/base.py`) has `sampling_extras`, `context_size`, `thinking_text`, `timing_stats`, and `model_verification`. Both Ollama providers set all five. `Provider.key_optional` is declared and not yet read.
- `Capabilities.unsupported(wire)` names the settings of a `WireOptions` that a provider cannot be sent, and `Capabilities.require(wire, host)` raises with those names. It covers `top_k`, `min_p`, `num_ctx`, the output format, keep-alive, tools, and logprobs. This is the one decision point: `ChatController.send`, `prepare_run` (`src/comparison.py`), and `validate_participants` (`src/model_conversation.py`) all call it. The two older, cloud-worded checks for format and keep-alive run first and are unchanged.
- `OptionsPanel.set_capabilities` disables the Top K, Min P, and context-size fields, and replaces each field's hint with "Not available on this server." `get_options_from_ui` leaves those values out and does not validate them.
- `chat_controller.unavailable(capabilities, mode)` gives the reason a mode cannot use a host. The tab passes it to the new `ChatInput.set_unavailable`, which disables Send and shows the reason where the image notice appears; `ChatController.send` raises the same reason.

Differences from the plan, and things left for later phases:

- `ChatController.send` now refuses a request that carries a format or keep-alive to an Ollama Cloud host. The cloud provider used to drop them. The options panel never produces such a request, so this is only reachable by a caller that builds a `ComposerInput` itself.
- A value in a disabled field stays in the field and in the draft, but is not in the saved chat options, so it is lost when the chat is reopened. Keep-alive and the output mode on Ollama Cloud already behave this way. Phase 3b states the stricter rule (kept through a save); it will need the panel to store what it does not send.
- The panel does not yet disable tool calling or logprobs for a provider without them. Validation refuses them, and no provider lacks them until Phase 3b.
- `thinking_text`, `timing_stats`, and `model_verification` are declared and set but nothing reads them yet. They are for Phases 2, 5, and 4.

**Tests added.** A `LimitedProvider` in `tests/provider_fixture.py` (chat with tools and nothing else), registered for a test with `patch.dict(PROVIDERS, LIMITED)`. Six tests use it or a narrowed record: the names `unsupported` reports (`test_settings`); the controller refusing each option and single responses, and still sending what the host takes (`test_chat_controller`); the panel disabling, explaining, and omitting each field, then restoring it (`test_cloud`); the Generate tab blocked on such a host while a chat on it is not (`test_ui`); and the comparison and model-conversation validators (`test_workspace`, `test_model_conversation`).

Four strings were added to the template and to all fourteen catalogs, translated with AI assistance and not reviewed by native speakers. The catalogs were edited by hand: the Meson `gnollama-update-po` target rewraps every entry, which would have changed about 18,000 lines.

The suite ran 327 tests in the Flatpak build environment on a headless Broadway display, with the same three layout time-outs and two ziamath skips as before. `ruff check .` and `mypy` pass with the versions the workflow pins.

### Phase 2

Implemented on the same branch by two subagents working on separate files, then reviewed, corrected, and tested by the coordinating session. No schema change.

**Provider.**

- `src/providers/openai.py` has `OpenAICompatibleProvider`, kind `openai`, registered third in `PROVIDERS`. It offers `list_models`, `show_model`, `probe`, and `chat`. A base URL may end in `/v1` or not.
- Capabilities: thinking levels, structured output, tools, logprobs, and thinking text. It has no keep-alive, single responses, `top_k`/`min_p`, context size, embeddings, timing statistics, or model management, and its notice says that thinking, image, and tool support are not checked.
- `show_model` makes no request. It returns no `capabilities` key, so the composer's "unknown" paths apply, and `thinking_levels` of low, medium, and high. `ChatInput._set_thinking_options` and both target validators read that key, which is new.
- The key is optional. The bearer header is sent only when the host has a stored or session key, and such a request does not follow redirects.
- Requests: `num_predict` becomes `max_tokens` and is left out when negative. Any other option the API lacks, a keep-alive, or a thinking value outside the three levels raises; nothing is dropped. A stored tool call without an id gets `call00001`, `call00002`, and so on, in order through the request, and its result is matched by function name.
- Responses: `reasoning_content` or `reasoning` becomes thinking. Tool-call deltas are assembled and delivered whole in the final chunk; arguments that are not a JSON object are kept as text so they are reported as malformed. Token counts and the finish reason map to the existing metric keys. A stream that ends without a finish reason is reported as ended before completion.
- `ProviderRegistry.local` is now `ollama_at`, since it only ever built an Ollama provider.

**Hosts.**

- `Provider` has `label`, `default_url`, `default_name`, and `key_url`. The host editor builds its type list from `PROVIDERS` and reads only these and `fixed_url`, `requires_key`, and `key_optional`.
- `ChatStorage.save_host` takes `clear_key`. For a type with an optional key, a blank field keeps the key and the editor's "Remove the saved key" check box removes it.
- A key does not follow a host to another type. Changing the type drops the stored and session key unless a new one is entered in the same save, so a key entered for one service is never sent to another.
- `fixed_url` is a class variable. It was an annotated dataclass field, so an instance always read `None`.

**Wording that named Ollama.**

- A response's header shows the model name alone. It read "Ollama (model)" for every host. **This is visible on Ollama hosts too.**
- The host list heading is "Servers". The URL and JSON errors say "server". The keyring item for a new key is labelled "Gnollama API key".
- The two cloud-worded validator messages are gone. `Capabilities.require` reports a format or keep-alive a target lacks, naming the host, for every provider.
- A model row with no details shows its host type's label, where it showed "Ollama Cloud" for any host without model management.

**Left for later.**

- The statistics line shows "Unavailable" for each duration on these hosts. Nothing reads `timing_stats` yet.
- The name and URL placeholders in the host editor still give Ollama examples for every type.
- Hosts are still keyed by URL alone in several places (`services.py`, `chat_controller.py`, `comparison.py`, `model_conversation.py`, `model_manager.py`), so two types at one URL would share a model cache. Phase 4 lists this for `require_host`; it applies to these too.
- A mixed-type comparison is validated in tests but not run end to end.

**Tests added.** `tests/test_openai.py` (28 tests: loopback streaming, thinking and tool-call deltas, usage, mid-stream error, cancellation, 401 and 429, key redaction, no header without a key, keep-alive comments, and request translation). `tests/test_cloud.py` gained optional-key storage tests and host-editor tests using an `OptionalKeyProvider` fixture. `tests/test_ui.py` sends a chat through `/v1/chat/completions` from a tab on an `openai` host. The request-body test in `tests/test_settings.py` has one case per provider and fails if a registered provider has none.

Fifteen strings were added and six removed in the template and all fourteen catalogs, translated with AI assistance and not reviewed by native speakers.

The suite ran 365 tests in the Flatpak build environment on a headless Broadway display, with the same three layout time-outs and two ziamath skips. `ruff check .` and `mypy` pass.

**Checked against LM Studio** (`k2-horizon-3.7b`, calling the provider directly, not through the interface): the model list and connection check; streamed content and thinking; token counts and finish reason; `reasoning_effort` of low; logprobs; a JSON schema; a tool call with its id; and a continued conversation holding a tool call without an id and its result. Later, with `google/gemma-4-12b-qat` installed: images on the current message and in history, the server's refusal of an image for a model without vision, two tool calls in one reply, and cancellation. A stop sequence was honoured, but it matched inside the model's thinking and left the reply empty. Not checked: a keyed host.

### Phase 2b

Implemented on 2026-11-24. The suite has 380 tests; the three layout tests still time out on Broadway. `ruff check .` and `mypy` pass.

**Response header**

- `ModelTarget` has a `host_name` field, set where the host record is resolved: the composer, comparison targets, and model-conversation participants. `api_details` records `host_id` and `host_name` beside `host` and `model`.
- A stored record writes `host_name` only when it is set, so an older record round-trips unchanged. No migration.
- `response_host_name` (`src/session.py`) picks the name to show: the one recorded with the response, then a configured host with the recorded id, then one at the recorded address, else none. A response keeps the name its host had when it was made.
- `AiBubble` shows "host name (model)", or the model alone. In a model conversation it follows the round, participant, and attempt.
- The export is unchanged; its headings never named Ollama.

**Statistics**

- `format_statistics` leaves out a field the server did not report. With every field present the line is as it was. A real Ollama response no longer shows "Cached: Unavailable tokens", since Ollama does not send that count.
- Where the server sent no duration, the line shows "Total (measured locally)" and "Tokens/s (measured locally)", with a tooltip saying the total includes network delay and model loading. This follows what the response holds, not the provider type, so a saved message shows the same line.
- `RequestRunner` records `first_token_seconds` in the response metadata. The rate is generated tokens over the time from the first token to the end, or over the whole request where there is no first-token time.
- The separate "Elapsed" label is hidden when the statistics line holds the local total. The statistics expander is not created for an empty line.
- Against LM Studio: `Total (measured locally): 2.97s | Prompt: 14 tokens | Generated: 300 tokens | Tokens/s (measured locally): 102.42 | Finish: length`. LM Studio sends no cached-token count.

**Key on a type change**

- `Provider.keeps_key(host, url)` (`src/providers/base.py`) is the one rule; `ChatStorage.save_host` and the host editor both call it. A key is kept when the new type takes one and either the type is unchanged or the address is the same.
- `same_address` ignores trailing slashes, the case of the scheme and host name, and default ports. A path counts, so `http://host:1234` and `http://host:1234/v1` differ and the key is dropped between them. Phase 3 should fold a trailing `/v1` for the OpenAI-compatible types, or a generic host saved with `/v1` loses its key on becoming an LM Studio host.
- The editor's hint, the "Remove the saved key" check, and whether Save needs a key now follow the address field as it is typed.
- Unchanged and open: a host that keeps its type keeps its key at any new address.

**Host editor placeholders**

- `Provider.name_example` and `Provider.url_example`. Ollama keeps its two texts; the generic type shows "For example: Local Server" and `http://localhost:8080`. The LM Studio and OpenRouter types need their own, or they inherit the generic ones.

**Translations**

- Four strings added to the template and the 14 catalogs, machine translated and not reviewed by native speakers.

### Phase 3

Implemented on 2026-11-24. The suite has 418 tests; the three layout tests still time out on Broadway. `ruff check .` and `mypy` pass.

**Host identity**

- `host_key` (`src/services.py`) identifies a server by provider type and address, from a host record or a connection. `model_key` builds on it and no longer takes a bare address.
- Keyed this way: model reservations and busy markers, the model catalog, `ChatController.check_target`, `RequestRunner`, the window's busy check, the model manager's running rows and delete checks, and the knowledge service's active embedding calls.
- The catalog key also keeps the host id and credential, as before, since two hosts with different keys can see different model lists.
- Left keyed by address, because nothing stores a type there: a model-conversation participant's changed-address check, the name shown for a response saved before Phase 2b, and knowledge jobs and collections (see Phase 4).

**The two types**

- `LMStudioProvider` (`src/providers/lmstudio.py`) and `OpenRouterProvider` (`src/providers/openrouter.py`) subclass `OpenAICompatibleProvider` and are in `PROVIDERS`, so the host editor offers them.
- The base class has three things a type changes: `thinking_fields`, `json_mode`, and the option names accepted, which include `top_k` and `min_p` where `sampling_extras` is set. The generic type behaves as it did.
- Both types set `sampling_extras` and carry no notice about unreported capabilities. Neither embeds until Phase 4.
- `show_model` reads the whole model list again on both types; neither server describes one model alone. The catalog's cache absorbs repeats.
- The fingerprint is a SHA-256 over the fields in the Phase 3 table.

**Known, absent, and unknown capabilities**

- `supports(details, name)` (`src/providers/base.py`) returns true, false, or none. `capabilities` stays a complete list, as Ollama gives it. A new `supports` table holds what a server reported one by one, and a name missing from it is unknown.
- `ChatInput` and the comparison image check read it. LM Studio chat models report through `supports`; OpenRouter gives a complete `capabilities` list.

**LM Studio, checked against the server**

- Thinking goes as `reasoning_effort`: Off as `none`, On as `medium`, Max as `xhigh`. The route refuses `on` and `off`. With Off, the K2 model returned no thinking; it put some reasoning in its answer, which is the model's doing.
- `top_k` and `min_p` are accepted. JSON mode as a schema of `{"type": "object"}` returned JSON.
- `trained_for_tool_use: false` shows the existing "reports no tool support" notice and blocks nothing.
- Models of type `decision` are left out of the list. An embedding model's list entry carries the `embedding` capability, and `ChatInput` leaves such an entry out of a chat model list without asking for its details. On Ollama a chat list still drops an embedding model only once its details are known. OpenRouter's model list holds no embedding models; they have their own list, for Phase 4.
- `show_model` gives `max_context_length` always and `context_length` only while the model is loaded (67584 against 524288 for K2). The model details dialog shows both; it asks the server each time, so it is current. Nothing else reads a model's context length yet.
- A generic host at an address ending `/v1` keeps its key on becoming an LM Studio host at the bare address: `Provider.optional_suffix` is folded when both types declare it.

**OpenRouter, checked against the service with free models**

- The model list needs no key, so "Connected" in the host editor does not prove the key works. A wrong key is refused on the first chat, with the message that names the key.
- Thinking goes as the `reasoning` object: an effort, or `{"enabled": true}` for On. The levels offered come from `supported_efforts`; `minimal` is not offered, `xhigh` is offered as Max where there is no `max`, and Off is never offered for a model whose reasoning is mandatory.
- Checked: thinking text arrives and is shown; On, Low, and Max are accepted; Off returns no thinking. A model whose catalog entry says reasoning is mandatory refuses Off ("Reasoning is mandatory for this endpoint and cannot be disabled"), and the composer does not offer Off for it.
- Checked: token counts, JSON mode as `json_object`, a JSON schema, a tool call with its id, and an image to a vision model. An image to a model without vision is refused ("No endpoints found that support image input"), and an unknown model id is refused by name.
- An option a model lacks is left out without an error; see Phase 3b.
- Free models are rate limited upstream: two of them answered every request with the usage-limit message during the tests.
- Models that do not output text are left out. `show_model` keeps `supported_parameters` and `reasoning` for Phase 3b.
- No `HTTP-Referer` or `X-Title` header is sent.
- Not checked: a tool result sent back, logprobs on a model that lists them, and the embedding list.

**Translations**

- Five strings added to the template and the 14 catalogs, machine translated and not reviewed by native speakers. The two product names are left as they are.

### Phase 3b

Implemented on 2026-11-24. The suite has 455 tests; the three layout tests still time out on Broadway. `ruff check .` and `mypy` pass.

**Per-model capabilities**

- `Provider.model_capabilities(details)` returns the provider's record by default. `OpenRouterProvider` narrows it from `supported_parameters` by the Phase 3b table, and only narrows. Details that are missing, or that list no parameters, give the provider's record.
- `Provider.check(wire, host, model, details)` checks the provider's record, then the model's, and names the model in the second message. The comparison and model-conversation validators call it.
- `ModelLimits` (`src/chat_controller.py`) is what the chat tab and `ChatController.send` both ask. It reads the catalog's cached details and keeps the last ones seen, since the catalog forgets after a minute.
- The chat tab sets the options panel on host change, when a model's details arrive, and before a send.
- A comparison sends one set of options to every target, so its panel offers what every target takes (`Capabilities.both`), and each target is still checked against its own model. An Ollama and Ollama Cloud comparison now shows the output mode and retention disabled, where it refused them at validation before.
- In a model conversation each participant's panel follows its own model.

**Options without a flag**

- `Capabilities.left_out` names the sampling options a model does not list: temperature, top P, seed, stop sequences, and maximum output tokens (kept where either `max_tokens` or `max_completion_tokens` is listed). Each is disabled with the hint used for the other fields, held, and not sent. Temperature and top P are beyond the plan, which named three; with the routing rule below, sending either to a model that does not list it would get the request refused.
- `sampling_extras` needs both `top_k` and `min_p`, so a model listing one loses both fields.

**Disabled controls and their wording**

- Tool calling and logprobs are disabled in the panel for a host or model without them.
- "Not available on this server." where the host type lacks the option, "Not available for this model." where the model does, and "Not available for every target." in a comparison.
- The disabled output mode says why in a tooltip, which Ollama Cloud did not have before.
- The "Options:" line on the chat tab lists only what will be sent.

**Values that are not sent**

- A chat's options gain one key, `unsent`, a table of the values the panel holds for disabled options, as typed. It is written only when it holds something, so an older record is written back unchanged. No migration.
- Its keys are the chat-option names: `top_k`, `min_p`, `num_ctx`, `seed`, `stop`, `num_predict`, `temperature`, `top_p`, `keep_alive`, `output_mode`, `tools_enabled`, `logprobs`, `top_logprobs`.
- The request body and a response's `api_details` hold only what was sent.

**OpenRouter routing, checked against the service**

- Every chat request carries `provider: {"require_parameters": true}`, so the service routes only to an upstream provider that takes every option sent. Its documentation gives the option; it does not say whether `supported_parameters` is the union over upstream providers, which the tests below suggest.
- With it, `top_k`, logprobs, or JSON mode sent to a model that lists none of them is refused ("No endpoints found that can handle the requested parameters"), where before each was ignored. The panel no longer lets such a request be built.
- Requests with every listed option, thinking settings, and tools went through. `stream_options` and the `reasoning` object do not trip the rule.

**Model summary**

- `src/model_summary.py` is free of GTK and turns a model's details into short parts; `ChatInput` joins them into one dim line in a fourth cell of the row that holds the model and thinking selectors. The line is hidden when empty and while details load, wraps below the selectors at a narrow width, and is the model selector's accessible description.
- Lines from the servers and the recorded catalog:
  - OpenRouter: `$0.075 / $0.30 per 1M tokens · Images · Tools · Thinking · 1M context`, and `Free · No images · Tools · Thinking · 1M context`.
  - Ollama: `Images · Tools · No thinking · 131K context`.
  - LM Studio: `No images · Not trained for tools · Thinking · 68K context` for a loaded model, and `Images · Tools · Thinking · 262K context max` for one that is not.
  - A generic host: hidden.
- Details gained keys for it: `pricing` on OpenRouter, `context_length` on Ollama (from `model_info`), and on LM Studio `advisory: ['tools']` and thinking in `supports`. `advisory(details, name)` sits beside `supports`.
- The summary fits both target pickers, and the comparison editor's own selector row was already hidden, so nothing hides it.

**The notice under the composer**

- "Image support unknown." is gone. "This model does not support images." appears only with the sentence about draft or earlier images. The disabled attach button's tooltip says why.

**Prices**

- Prices are parsed as decimals and shown per million tokens. A price that is not a number is left out, and so is a negative one, which the catalog uses for a router model whose price varies; such a model shows no price.
- A model is free when its prompt and completion prices are present and every price is zero.
- The model details dialog has a "Pricing" field with one line for each price the model has, "Free" for a free model, and a line saying prices are as listed when read. It also lists `supported_parameters` as text and LM Studio's capabilities in words.
- The decimal separator is always a full stop.

**Translations**

- 33 strings added and one removed, in the template and the 14 catalogs, machine translated and not reviewed by native speakers.

**Not done**

- The summary and the per-model panel were checked by tests and against live details, not by hand in the running application.
- `# Translators:` comments in `src/model_summary.py` reach the template only if extraction passes `--add-comments`.

### Phase 4

Implemented on 2026-11-24. The suite has 485 tests; the three layout tests still time out on Broadway. `ruff check .` and `mypy` pass.

**Providers**

- `OpenAICompatibleProvider.embed` posts to `/v1/embeddings` and returns `{'embeddings': [...]}` in the order of the texts, placing vectors by their `index`. It sends no `truncate` and refuses `keep_alive`. The vector checks are shared with Ollama (`embedding_texts`, `check_vectors` in `src/providers/base.py`).
- Three methods on every provider:
  - `list_embedding_models` gives only models that embed. The default lists and asks about each model, as the picker did for Ollama. LM Studio filters by `type`, OpenRouter reads `/api/v1/embeddings/models`, and the generic type gives every model.
  - `model_tag` gives a model's list entry with its digest. OpenRouter looks in the embedding list, then the chat list.
  - `embedding_context` gives the tokens one input may hold, or none where the server does not say.
- `embeddings` is set on the generic, LM Studio, and OpenRouter types. `model_verification` stays off on them. The generic type's digest is a fingerprint of the model id.
- `Capabilities.refuses_long_input` is set on Ollama and Ollama Cloud, which send `truncate: false`.
- OpenRouter's `show_model` describes an embedding model too.
- A server that answers in another size than the dimensions requested gets a message that says so. Ollama gets the same message, since the check is shared.

**Host identity in storage**

- Migration 13 adds `host_kind TEXT NOT NULL DEFAULT 'ollama'` to `knowledge_collections` and `knowledge_indexes`, through the existing runner: a backup first, and on failure a rollback, the version left at 12, and an upgrade error naming the backup.
- The knowledge options saved with a chat gain `host_kind` beside `host`. A chat saved before reads as Ollama; no chat is rewritten.
- `embedding_host_key` (`src/knowledge.py`) is `host_key` on the stored type and address. `require_host`, `busy`, queued jobs, both host pickers, and changing a collection's embedding model use it. The preference for an Ollama host at a shared address is gone.
- Left by address: the host recorded in a response's retrieval snapshot, which is shown and compared with nothing.

**Over-long text**

- Where `refuses_long_input` is off and the server gives a context, a chunk or a query is refused before it is sent when its estimate exceeds 80% of that context. The estimate is UTF-8 bytes over four, the one the context estimate uses (`estimate_tokens` in `src/context.py`); it runs low for dense text, which is why a fifth is held back.
- An index job checks every chunk before the first request and fails with the message; it does not split the chunk.
- Ollama hosts are not asked for a context and behave as before.
- LM Studio gives only a model's maximum until the model is loaded, and loads with far less: 8192 against 262144 for one model on the test server. `LMStudioProvider.embedding_context` therefore embeds one word to load a model that is not loaded, then reads what it loaded with.

**Verification notice**

- Where the host type lacks `model_verification`, a sentence says the model is recognised by what the server reports and not by its contents. It appears under the embedding model selector, in a collection's embedding details, and in each index block of a document's details.

**Other changes**

- `model_identity` asks `model_tag`. A changed fingerprint is refused as a changed digest is.
- The embedding model picker makes one call, and its empty notice follows the host type.
- "Check Model" in the knowledge view passed an address where a connection was expected and could only fail; it now resolves the host first.
- An index's dimensions come from the first returned vector, as before.

**Checked against the servers**

- LM Studio: both embedding models listed and no chat or decision model; 768-dimension vectors; a related sentence scored nearest the query; a request for 256 dimensions refused with the new message, since the server returns 768 regardless; a changed fingerprint refused.
- OpenRouter, on `nvidia/nemotron-3.5-embed-1b:free`: 40 embedding models listed; 2048-dimension vectors; a request for 256 dimensions honoured; a context of 32768 read from the list.
- Not checked by hand: building and querying a collection in the running application on either server. The loopback tests cover that path.

**Translations**

- Six strings added to the template and the 14 catalogs, machine translated and not reviewed by native speakers.

**Open**

- OpenRouter's embedding list has a `links.next` field, null today. It is not followed.
- The retrieval snapshot does not record `host_kind`.
- "Manage Models…" is offered beside the embedding model selector for every host type.

### Phase 8

Implemented on 2026-11-24 by three subagents on separate files (the provider, its tests, and the catalogs), then reviewed and tested by the coordinating session. The suite has 504 tests; the three layout tests still time out on Broadway. `ruff check .` and `mypy` pass. No schema change, and no change for the other host types.

**The type**

- `VercelProvider` (`src/providers/vercel.py`) is in `PROVIDERS` after OpenRouter, so the host editor offers "Vercel AI Gateway" with a fixed address and a required key.
- Capabilities: embeddings, thinking levels, structured output, tools, and thinking text. No `top_k` and `min_p`, and no logprobs.
- `FLAG_PARAMETERS`, `OPTION_PARAMETERS`, and `narrowed(capabilities, details)` are in `src/providers/openai.py`. Both hosted types call `narrowed` from `model_capabilities`.
- The key link is the dashboard's own redirect, which fills in the team of whoever follows it.
- No `HTTP-Referer` or `X-Title` header is sent.

**The model list, read without a key on 2026-11-24**

- 517 entries: 322 of type `language`, 28 `embedding`, and the rest image, video, speech, transcription, realtime, reranking, evaluation, and extraction. Only the first two are listed.
- Every chat model has `supported_parameters` and a `context_window`. All but one have `tags`.
- A model without `tags` reports tools and thinking through `supports` and leaves vision unknown.
- The digest is a fingerprint of `id` and `released`. The list has no revision field, so it changes only when the gateway changes the release date; `model_verification` is off.
- `show_model` reads the whole list again, as on OpenRouter.

**Thinking**

- Levels come from `reasoning_options`: the listed efforts among low, medium, high, and max; On where there is a `toggle`; Off where there is a `toggle` or `none` is listed. `xhigh` is offered as Max where there is no `max`, and `minimal` is not offered.
- A model with no options but `reasoning` in `supported_parameters` gets Off and On.
- No model has a `budget_tokens` option alone.

**Options**

- No model lists `top_p`, `seed`, `top_k`, `min_p`, or `logprobs`. The gateway accepts each with no error; a request for logprobs returned none.
- So the panel follows `supported_parameters`, as on OpenRouter. Top P and Seed are disabled for every model with "Not available for this model."
- `top_p` is among the gateway's documented request fields. Disabling it may hide an option that works; it is disabled because nothing shows that it is applied.
- The gateway has no documented equivalent of OpenRouter's `require_parameters`, and none is sent.

**Prices**

- `input` and `output` are shown as the prompt and completion price. `input_cache_read` and `input_cache_write` keep their names.
- Every other price is left out, which differs from the first plan: `web_search` reads `10` on one model, and nothing says per how many searches. Tiered, regional, and media prices are tables and lists.

**Checked against the gateway, through `VercelProvider`**

On `nvidia/nemotron-3.5-lightning-free`, with `alibaba/qwen3.7-flash` for the image and `alibaba/qwen3-embedding-0.6b` for embeddings:

- The connection check with the key, and its refusal of a wrong key with the message that names the key. A wrong key at chat gets the same message.
- 322 chat models and 28 embedding models listed.
- Streamed content and thinking text, token counts, and the finish reason.
- Thinking On, Low, and Off. Off returned no thinking, including on a model with a toggle alone (`inclusionai/ling-3.0-flash`), where it is sent as effort `none`.
- Effort `none` sent directly to a model that lists neither `none` nor a toggle (`reflection/beam-free`) was ignored, which is why Off is not offered there.
- A tool call with its id, and the result sent back.
- JSON mode and a JSON schema.
- An image to a vision model. An image to a model without vision was refused by the upstream server, in its own words.
- Embeddings of 1024 dimensions, and a request for 256 honoured. A context of 32768 read from the list.
- An unknown model refused by name.
- The final usage chunk carries a `cost`, which nothing reads yet.

**Not checked**

- The 402 and 403 responses, which need an account without credit or a payment method. The loopback tests use made-up bodies.
- The host editor, the summary line, and a chat in the running application.
- Building and querying a collection in the running application.

**Translations**

- Two strings added to the template and the 14 catalogs. The product name is left as it is; the other was made from each catalog's OpenRouter sentence and not reviewed by native speakers.

## Changed by step 14 of the new-features plan (noted on 2026-12-25)

This page is not rewritten. What [step 14](new-features/development/step-14.md) changed of what it says:

- **PDFs through OpenRouter and the Vercel AI Gateway** (Phase 2, Phase 3b, Phase 8). On these two types a user's PDFs are `file` parts (`{"type": "file", "file": {"filename": "document.pdf", "file_data": …}}`) before the message's text and its images. LM Studio, a plain OpenAI-compatible server and Inference Manager are never sent one: their requests are the bytes they were. A page counts 1,600 tokens in the estimate on both.
- **Who reads one:** `documents` is kept where the model lists it, from `file` in `architecture.input_modalities` on OpenRouter and from the tag `file-input` on Vercel. A Vercel model without `tags` leaves vision unknown, as this page says, and **is said to read no PDFs**.
- **Missing details.** "While a model's details are loading, or when they could not be fetched, the provider's record applies" no longer holds for `documents` on these two types: a gateway model whose details are not known reads none. For every other capability it holds.
- **OpenRouter's request.** Beside `provider: {"require_parameters": true}`, a request that holds a PDF, and only such a request, has `plugins: [{"id": "file-parser", "pdf": {"engine": "native"}}]`. Measured: OpenRouter leaves a PDF out, without a word, for a model that reads none, so Tureen's own check is the guard, and the engine keeps a parser charged by the page from being chosen.
- **A model that reads no PDFs,** on any type, local ones too, is sent a chat's PDF as its text (`src/pdf_text.py`).
- **The note of 2026-12-13** that the Anthropic and Google Gemini types are planned: both were built in step 10.

