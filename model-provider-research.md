# Model provider research

Recorded 2026-11-24, as input to [multiple-providers.md](multiple-providers.md). It covers what an OpenAI-compatible API can and cannot carry of Gnollama's features, and what LM Studio, llama.cpp, vLLM, and OpenRouter expose beyond the bare `/v1/models`.

Nothing here was tested against a running server. Each section says where its facts come from. Confirm field names against a live server before coding to them.

## Summary

- Most chat settings map to `/v1/chat/completions`, some only on some servers. Six things have no equivalent: keep-alive, model management, model details, a model digest, a context-size option, and refusing to truncate embedding input.
- LM Studio, llama.cpp, and OpenRouter expose model metadata on their own endpoints: context length, vision, and (except llama.cpp) tool support and thinking levels. vLLM adds only the context length.
- No server exposes a content digest. Each offers something weaker to build a fingerprint from.

## Gnollama features against the OpenAI-compatible API

Source: reading Gnollama's code, and general knowledge of the API. Not tested.

### No equivalent

| Feature | Notes |
| --- | --- |
| Keep-alive | No field. `Capabilities.keep_alive` already disables the panel group. |
| Pull, delete, running models, unload, version | `/v1/models` is the only discovery endpoint. |
| Model details (`show_model`) | `/v1/models` returns `id`, `created`, and `owned_by`. Lost: the vision and tool checks in `widgets/chat_input.py`, per-model thinking levels (including the `gptoss` family case), the embedding-model filter in `widgets/knowledge_common.py`, and the model manager's details. |
| Model digest | `knowledge.model_identity` and the collection editor refuse to build or reuse an index without one. The model manager's count of stored data per digest depends on it too. |
| `num_ctx` | Context size is fixed by the server. The context estimate's explicit-context line and its 80% warning never apply. |
| Embedding `truncate: false` | `/v1/embeddings` has no such flag. OpenAI rejects input that is too long; some servers truncate without saying so. |

### Partial or server-dependent

| Setting | Behaviour |
| --- | --- |
| `top_k`, `min_p` | Not in the specification. llama.cpp and vLLM accept them; OpenAI rejects unknown parameters. |
| Thinking control | `reasoning_effort` only (low, medium, high), on reasoning models. No standard on/off and no `max`. |
| Thinking text | Not in the specification. Some servers stream `delta.reasoning_content` or `delta.reasoning`. No standard way to return it in history. |
| Statistics | Token counts and `finish_reason` only, and only with `stream_options: {"include_usage": true}`. No load, prompt-evaluation, or generation durations. |
| Logprobs | `logprobs` and `top_logprobs` (0 to 20), in a similar shape. Many servers and OpenAI's reasoning models reject them. |
| Structured output | `response_format` with `json_object` or `json_schema`. Support varies; OpenAI's strict mode takes a subset of JSON Schema. |
| Embedding `dimensions` | Honoured by some models only. |
| Generate tab | `/v1/completions` is legacy, often absent, and takes no system prompt or images. |

### Supported with translation

- `temperature`, `top_p`, `seed`, and `stop` pass through. OpenAI allows at most four stop sequences.
- `num_predict` becomes `max_tokens` or `max_completion_tokens`; `-1` is omitted.
- The system prompt is a system message.
- Images are `image_url` content parts holding data URLs.
- Tool-call arguments are a JSON string, and streamed calls arrive as deltas to assemble. A tool result needs a `tool_call_id`, so a call saved from Ollama without an id needs one made up.
- Closing the socket cancels a request, as it does now.

### Found in the code

- `Capabilities.raw_generate` is declared and set but nothing reads it.
- `Capabilities` has no flag for `top_k`/`min_p`, context size, thinking text, or timing statistics.
- `ProviderRegistry.local(url)` builds an `OllamaProvider` from a URL alone. The pull dialog and the unload action use it.
- `KnowledgeService.require_host` finds a host by URL only.
- `ChatStorage.save_host` knows a required key or no key; it has no optional key.
- The host editor offers two types and tests `provider == 'ollama_cloud'`.

## Metadata by server

| What `show_model` gives today | llama.cpp | LM Studio 0.4.0+ | vLLM | OpenRouter |
| --- | --- | --- | --- | --- |
| Endpoint | `/v1/models` `meta`, `/props` | `/api/v1/models` | `/v1/models` | `/api/v1/models` |
| Context length | `meta.n_ctx_train`; running `n_ctx` in `/props` | `max_context_length`; loaded `context_length` | `max_model_len` | `context_length`, `top_provider.max_completion_tokens` |
| Vision | `modalities.vision`, `architecture.input_modalities` | `capabilities.vision` | none | `architecture.input_modalities` |
| Tool support | none | `capabilities.trained_for_tool_use` | none | `tools` in `supported_parameters` |
| Thinking levels | `chat_template_caps.reasoning_effort_levels` | `capabilities.reasoning.allowed_options`, `default` | none | `reasoning.supported_efforts`, `mandatory`, `default_effort` |
| Chat or embedding model | none | `type`: `llm`, `embedding` | none | separate `/api/v1/embeddings/models` |
| Size, parameters, quantization | `meta.size`, `meta.n_params` | `size_bytes`, `params_string`, `quantization` | none | not applicable |
| Options the model accepts | none | none | none | `supported_parameters` |
| Content digest | none | none | none | none |
| Fingerprint material | `meta.size`, `n_params`, `n_embd` | `key`, `selected_variant` if present, `quantization.name`, `size_bytes` | `root`, `max_model_len` | `canonical_slug` |

A fingerprint is weaker than a digest. A model file replaced by another of the same size and shape would pass.

### llama.cpp

Source: `tools/server/README.md`. Only the start of the file was read word for word; the `/v1/models`, router, and `timings` details below come from a summarised read. **Confirm every field name against a live server.**

- `GET /props`: `default_generation_settings` (with the running `n_ctx`), `total_slots`, `model_path`, `chat_template`, `chat_template_caps` (with `reasoning_effort_levels`), `modalities` (`vision` shown), `build_info`, `is_sleeping`. Nothing reports tool support.
- `GET /v1/models`: one entry, with `id` (the model path, or `--alias`), `architecture` (`input_modalities`, `output_modalities`), and `meta`: `vocab_type`, `n_vocab`, `n_ctx_train`, `n_embd`, `n_params`, `size`. `meta` can be null while a model loads.
- Router mode: `GET /models` lists models with `path`, `status.value` (`unloaded`, `loading`, `loaded`, `sleeping`, `downloading`, `incomplete`), and `args`. `POST /models/load` and `POST /models/unload` take `{"model": "..."}`.
- Chat responses carry `timings`: `cache_n`, `prompt_n`, `prompt_ms`, `prompt_per_second`, `predicted_n`, `predicted_ms`, `predicted_per_second`. `usage` includes `prompt_tokens_details.cached_tokens`.
- Thinking is returned as `reasoning_content`, depending on `--reasoning-format`. The README does not describe the streamed form.
- `top_k`, `min_p`, and many more samplers are documented for `/completion`. The chat section says completion-specific features are supported but does not list them.
- Also present: `/v1/embeddings`, `/tokenize`, `/detokenize`, `/apply-template`, `/v1/rerank`.

### LM Studio

Source: the developer documentation, read in full for the pages listed under Sources.

- `GET /api/v1/models` returns `models`, each with:
  - `type` (`llm`, `embedding`, or `decision`), `publisher`, `key`, `display_name`, `architecture`
  - `quantization` (`name`, `bits_per_weight`), `size_bytes`, `params_string`, `format` (`gguf` or `mlx`)
  - `max_context_length`, and `loaded_instances` (each with `id` and `config.context_length`)
  - `capabilities` (absent for embedding models): `vision`, `trained_for_tool_use`, and optionally `reasoning` with `allowed_options` (`off`, `on`, `low`, `medium`, `high`) and `default`
  - `variants` and `selected_variant` for models with several variants
- The native API at `/api/v1` arrived in LM Studio 0.4.0. The older `/api/v0/models` (0.3.6 and later) has `id`, `type` (`llm`, `vlm`, `embeddings`), `arch`, `compatibility_type`, `quantization`, `state`, and `max_context_length`. It is not stated to be deprecated.
- `POST /api/v1/models/load` takes `model` and optional `context_length`. `POST /api/v1/models/unload` takes an `instance_id` from `loaded_instances`, not a model key. `POST /api/v1/models/download` takes a catalog id or a Hugging Face link and returns a job.
- Idle unload: a per-request `ttl` in seconds is documented for the OpenAI-compatible API and the v0 routes. The v1 chat and load pages do not list it. Models loaded on demand default to 60 minutes.
- `POST /api/v1/chat` is a native chat endpoint that accepts `top_k`, `min_p`, `repeat_penalty`, `reasoning`, and `context_length`.
- Authentication is off by default. When enabled in the server settings, every request needs `Authorization: Bearer <token>`.

Checked against a running LM Studio server on 2026-11-24 (model lists only; no chat or embedding request was sent):

- `GET /api/v1/models`, `/api/v0/models`, and `/v1/models` all answer without a key.
- `/api/v1/models` matches the documented shape. An embedding entry has no `capabilities`, `architecture`, or `description`. Neither entry had `variants` or `selected_variant`, so the fingerprint cannot rely on them.
- A model whose name says it reasons (`apriel-1.5-15b-thinker`) had `capabilities` of `vision` and `trained_for_tool_use` only, with no `reasoning` object. A missing `reasoning` therefore means "unknown", not "does not think".
- A second model (`k2-horizon-3.7b`) did have it: `"reasoning": {"allowed_options": ["off", "on"], "default": "on"}`. So the levels offered can be a plain on/off pair, not only effort levels.
- `trained_for_tool_use` was `false` for that model. It reports training, not whether the server will accept tools, so it should set the tool notice and not block tool calling.
- `/v1/models` returns only `id`, `object`, and `owned_by` for each model, and lists embedding models beside chat models. The `id` equals the native `key`.
- Chat through `/v1/chat/completions`, tried with `k2-horizon-3.7b` when Phase 2 was built:
  - Thinking streams as `delta.reasoning_content`. `reasoning_effort: "low"` is accepted.
  - `stream_options.include_usage` gives `prompt_tokens` and `completion_tokens`. There are no durations.
  - `response_format` of type `json_schema` works. Type `json_object` is refused: "'response_format.type' must be 'json_schema' or 'text'".
  - Tool calls work, and each has an `id`, although the model reports `trained_for_tool_use: false`. A history whose tool call has a made-up id is accepted.
  - `logprobs` with `top_logprobs` is accepted and returned for content tokens.
  - A request naming a model that does not exist returned no error.
- More chat checks once a vision model (`google/gemma-4-12b-qat`) was installed:
  - Images sent as `image_url` data URLs work, on the current message and in earlier history.
  - An image sent to a model without vision is refused with a clear message: "The provided messages contain images, but k2-horizon-3.7b does not support image inputs."
  - Two tool calls in one reply arrive as separate indexed deltas, each with its own `id`.
  - A stop sequence also ends the reply when it appears in the model's thinking. A prompt that asked for the stop word produced thinking that contained it, and the reply came back empty with `finish_reason: "stop"`.
  - Closing the connection ends the request at once. Whether the server stops generating was not observed.
- This model does have `variants` (`["google/gemma-4-12b-qat@q4_0"]`) and `selected_variant`, so those fields appear for some models and not others. Its `capabilities` report `vision`, `trained_for_tool_use: true`, and reasoning `off`/`on`.
- A model loads with a much smaller context than it reports: `k2-horizon-3.7b` lists `max_context_length` 524288 and was loaded with `loaded_instances[].config.context_length` 8192. The loaded value is the one that limits a request.
- Loading one chat model unloaded the other (LM Studio's auto-evict), so alternating models in a comparison reloads on every request.
- `/api/v0/models` reports the same vision model as `type: "vlm"` and the embedding model as `type: "embeddings"`, with `state: "not-loaded"`.

### vLLM

Source: the `ModelCard` class on the `main` branch (not a tagged release), and the online-serving documentation.

- `GET /v1/models` entries have `id`, `object`, `created`, `owned_by`, `root`, `parent`, `max_model_len`, and `permission`. For a base model, `root` is the model path. For a LoRA adapter, `root` is the adapter path, `parent` is the base model, and `max_model_len` is unset.
- There is no capability, model-type, hash, or revision field.
- Extra chat parameters go directly in the JSON body: `top_k`, `min_p`, `repetition_penalty`, `stop_token_ids`, `min_tokens`, `structured_outputs`, and others.
- `/version`, `/health`, and `/metrics` exist outside `/v1/`, so `--api-key` does not protect them.
- Also present: `/v1/embeddings`, `/tokenize`, `/detokenize`, `/v1/rerank`.
- Not confirmed from the pages read: the name of the streamed thinking field, and `response_format` on chat completions.

### OpenRouter

Source: the models guide and the OpenAPI schema on the API reference pages.

- `GET /api/v1/models` entries have, among others:
  - `id`, `canonical_slug` ("permanent slug for the model that never changes"), `name`, `created`, `expiration_date`
  - `context_length`, and `top_provider` (`context_length`, `max_completion_tokens`, `is_moderated`)
  - `architecture`: `input_modalities` (text, image, file, audio, video), `output_modalities`, `tokenizer`
  - `supported_parameters`: any of `temperature`, `top_p`, `top_k`, `min_p`, `top_a`, `frequency_penalty`, `presence_penalty`, `repetition_penalty`, `max_tokens`, `max_completion_tokens`, `logit_bias`, `logprobs`, `top_logprobs`, `seed`, `response_format`, `structured_outputs`, `stop`, `tools`, `tool_choice`, `parallel_tool_calls`, `include_reasoning`, `reasoning`, `reasoning_effort`, and a few more
  - `reasoning` (reasoning models only): `mandatory`, `default_enabled`, `default_effort`, `supported_efforts`, `supports_max_tokens`
  - `pricing`, `default_parameters`, `hugging_face_id`
- Without a filter the list holds text-output models only. Query filters include `output_modalities`, `supported_parameters`, and `input_modalities`.
- Embedding models are listed at `GET /api/v1/embeddings/models`, in the same shape. There is no vector-dimension field.
- `GET /api/v1/models/{author}/{slug}/endpoints` gives per-provider quantization, pricing, and limits.

## Open questions

- Does OpenRouter's model list work without a key? The schema requires one; the guide's examples send none.
- Is OpenRouter's `supported_parameters` what every upstream provider of a model accepts, or what any one of them accepts? If the latter, a request may need the routing option that requires a provider supporting its parameters.
- Does LM Studio's v1 API accept `ttl`?
- Every llama.cpp field name above, and whether its chat endpoint accepts `top_k` and `min_p`.
- Whether LM Studio accepts `top_k` and `min_p` on `/v1/chat/completions`.
- vLLM's streamed thinking field, and whether a tagged release matches `main`.
- Which servers accept a `system` role for every model.

## Sources

- [llama.cpp server README](https://raw.githubusercontent.com/ggml-org/llama.cpp/HEAD/tools/server/README.md)
- [LM Studio: list models](https://lmstudio.ai/docs/developer/rest/list)
- [LM Studio: REST API overview](https://lmstudio.ai/docs/developer/rest)
- [LM Studio: v0 REST endpoints](https://lmstudio.ai/docs/developer/rest/endpoints)
- [LM Studio: load](https://lmstudio.ai/docs/developer/rest/load), [unload](https://lmstudio.ai/docs/developer/rest/unload), [download](https://lmstudio.ai/docs/developer/rest/download), [chat](https://lmstudio.ai/docs/developer/rest/chat)
- [LM Studio: TTL and auto-evict](https://lmstudio.ai/docs/developer/core/ttl-and-auto-evict)
- [LM Studio: authentication](https://lmstudio.ai/docs/developer/core/authentication)
- [vLLM `ModelCard` source](https://raw.githubusercontent.com/vllm-project/vllm/main/vllm/entrypoints/serve/engine/protocol.py)
- [vLLM: OpenAI-compatible server](https://docs.vllm.ai/en/latest/serving/online_serving/openai_compatible_server/)
- [OpenRouter: models guide](https://openrouter.ai/docs/guides/overview/models.md)
- [OpenRouter: get models](https://openrouter.ai/docs/api/api-reference/models/get-models.md)
- [OpenRouter: list embeddings models](https://www.openrouter.ai/docs/api/api-reference/embeddings/list-all-embeddings-models.md)
