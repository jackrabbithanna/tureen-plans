# D7: what Ubuntu's Inference Manager does when asked

Run on 2026-11-27, on one machine: a Raspberry Pi running Ubuntu 26.04 (aarch64, kernel 7.0.0-1024-raspi), 15.6 GiB of memory, no GPU, Python 3.14.4, against the `inference` snap 1.0.1 (revision 184, `latest/stable`) at `http://localhost:8400`. **Every result below rests on this one machine, this version, and two small models.** Tureen itself was not started and its data was not opened. Nothing was installed, switched or configured.

The question is the D7 row of [the open questions](../../open-questions-before-development.md): chat, streaming, a tool call, an embedding, a decision, and whether the Flatpak reaches the server. The [host type's page](../../../ubuntu-inference-manager-provider-type.md) already records a trial of 2026-11-26. This run repeats part of it with a script, and adds timings, memory, two requests at once and the Flatpak.

Files in this folder:

- `d7.py`: the experiment. Standard library only. `python3 d7.py run OUT.jsonl LOG` runs every part in about two and a half minutes. `python3 d7.py idle OUT.jsonl LOG` then watches the servers' memory for eleven and a half minutes and asks the server nothing. Every request has a timeout. The script sends no signal to any process.
- `ubuntu-26.04-aarch64.jsonl`, `run.log`: the one run the results come from. One JSON object per line, with `part` and `case`. `at` is seconds from the start of that command, so it starts again at 0 for the idle watch.

Where a line below says **Measured**, it is read straight from the output. Where it says **Reading**, it is my interpretation.

## What was measured

1. The routes the server answers, and what a model entry holds.
2. A chat, plain and streamed, with each of two models: time to the first token, tokens per second, the usage figures, the last chunk.
3. One tool definition (`get_weather`) and a prompt that needs it, plain and streamed, then the tool's result sent back.
4. An embedding request to each of the two chat models.
5. Structured output with a two-field schema.
6. Memory and timing when each model is first asked, when both have been asked, and when both are left idle.
7. Whether `localhost:8400` answers from inside the installed Tureen Flatpak's sandbox.
8. A minimal "decision": the same short prompt three times to the smallest model, and two requests at once.

### What was there

**Measured.** Three providers were installed and listed, not two:

| Served id | Provider | Asked in this run |
| --- | --- | --- |
| `smollm2/smollm2-135m` | `smollm2` | Yes |
| `qwen3-5/qwen-3-5-0.8b-q4-k-m` | `qwen3-5` | Yes |
| `nomic-embed-text-v1-5/nomic-embed-text-v1-5` | `nomic-embed-text-v1-5` | **No.** See "What could not be tested and why". |

Each provider is its own `llama-server` process, started with `--sleep-idle-seconds 600 --fit-ctx 4096` (read from `ps`). The two chat providers run different llama.cpp builds: the replies carry `system_fingerprint` `b10344-7a20b417f` (smollm2) and `b9611-02182fc5b` (qwen3-5).

## Short answer

| | `smollm2-135m` | `qwen3.5 0.8b` |
| --- | --- | --- |
| Chat, plain | Works | Works |
| Chat, streamed | Works | Works |
| Tool call, plain | **No call.** 200, an answer in text, no `tool_calls` | Works: one well-formed call |
| Tool call, streamed | **No call.** Text only | Works: one well-formed call, in 5 pieces |
| `tool_choice: "required"` | **Ignored.** 200, text | A call (it made one anyway) |
| Tool result sent back | Answers in text (the call was written by the script) | Answers in text, from its own call |
| Embedding | **501**, "This server does not support embeddings" | **501**, the same |
| Structured output, `json_schema` | Works, and is enforced | Works, and is enforced |
| Structured output, `json_object` | Accepted, **not enforced**: prose | Accepted, **not enforced**: JSON in a code fence |

All measured, one request each unless said.

- **Chat and streaming work through the proxy** in the OpenAI form, with llama.cpp's own additions.
- **A tool call works with qwen3.5 0.8b and not with smollm2.** smollm2 does not refuse the `tools` field. It answers as if it were not there.
- **There is an embeddings route, but neither chat model serves it.** The embedding model that is installed was not asked.
- **`json_schema` is enforced by the server**, even when the prompt does not ask for JSON.
- **Asking the second model does not unload the first.** Each provider keeps its own server and its own memory. qwen3.5 0.8b took 4.5 GiB when first asked and 5.0 GiB later.
- **The Flatpak reaches it** with the permissions it already has. It does not see `/snap` or `/var/snap`.
- **Two requests at once to one model were both served at once**, not queued and not refused.

## 1. Routes

All measured.

| Request | Answer |
| --- | --- |
| `GET /`, `/v1`, `/v1/` | 200, `{"documentation-url":"https://github.com/canonical/inference"}`. No version in it. |
| `GET /v1/models` | 200, the list. With `?model=…` the same whole list. |
| `GET /v1/health?model=<id>` | 200, `{"status":"ok"}`, for both models, while both were asleep. |
| `GET /v1/props?model=<id>`, `/v1/slots?model=<id>` | 404 from llama.cpp, "File Not Found". |
| `GET` of anything else under `/v1/` with no model (`/v1/status`, `/v1/providers`, `/v1/engines`, `/v1/version`, `/v1/embeddings`, `/v1/chat/completions`, `/v1/completions`, `/v1/responses`, `/v1/systemone`) | 400, "Query parameters must contain a model." |
| `GET /health`, `/props`, `/slots`, `/metrics`, `/status`, `/version`, `/api/tags` | 404, plain text "404 page not found". |
| `OPTIONS /v1/chat/completions` with an `Origin` | 204, `Access-Control-Allow-Origin: *`, methods `*`, headers `*, Authorization`. |
| `POST /v1/chat/completions`, unknown model | 404, "The requested model does not exist." |
| The same with the bare alias `smollm2-135m`, no provider in front | 404, the same message. |
| The same with no `model` | 400, "Request body must contain a model." |
| `POST /v1/systemone` to either chat model | 404 from llama.cpp, "File Not Found". |

A model entry, whole: `{"id":"smollm2/smollm2-135m","object":"model","created":1795846897,"owned_by":"smollm2"}`. `created` is the time of the request, not of the model. Nothing about what the model can do, its size or its context length.

**Measured.** No route of the server's own for providers, engines or status was found. Those exist only as the `inference` command: `inference status --format json` gave the service state, the base URL and a health word per provider.

**Reading.** The server has three kinds of answer: its own page at the root, the model list, and "pass it to the provider named in `model`". A path it does not know is not a 404 but a 400 asking for a model. So a 400 from this server does not mean the route exists.

**Reading.** The version is nowhere in the HTTP interface. `system_fingerprint` gives each provider's llama.cpp build, and those differ between providers, so what is accepted can differ from one model to the next on the same server.

## 2. Chat

All measured. Thinking was switched off for qwen3.5 with `chat_template_kwargs: {"enable_thinking": false}` except where said. Tokens per second are llama.cpp's own figure, `timings.predicted_per_second`.

| | `smollm2-135m` | `qwen3.5 0.8b` |
| --- | --- | --- |
| Plain chat, 64 tokens at most | 0.67 s, 34 tokens, 58 tokens/s | 8.3 s, 64 tokens, 8.6 tokens/s |
| Streamed, the same prompt: first token | 0.02 s | 0.16 s |
| Streamed: whole reply | 2.0 s, 64 tokens, 33 tokens/s | 6.1 s, 52 tokens, 8.8 tokens/s |
| Streamed, 128 tokens: first token | 0.31 s | 0.39 s |
| Streamed, 128 tokens: whole reply | 3.7 s, 38 tokens/s | 16.6 s, 7.9 tokens/s |
| Tokens per second over every reply in the run | 33 to 71 for replies of 8 tokens or more, with one at 14 | 7.8 to 10.9 |

The one slow smollm2 reply was the plain tool request: 128 tokens in 9.1 s. The same request streamed took 2.2 s. Not looked into; the machine was not otherwise idle.

**Usage, measured.** Every reply, plain or streamed, carried:

```
"usage": {"completion_tokens": 64, "prompt_tokens": 37, "total_tokens": 101,
          "prompt_tokens_details": {"cached_tokens": 36}}
"timings": {"cache_n": 36, "prompt_n": 1, "prompt_ms": …, "prompt_per_second": …,
            "predicted_n": 64, "predicted_ms": …, "predicted_per_second": …}
```

`timings` is llama.cpp's own and is not in the OpenAI form. There is no count of thinking tokens: with thinking on, they are inside `completion_tokens`.

**The stream, measured.** `Content-Type: text/event-stream`. Every request was sent with `stream_options: {"include_usage": true}`. In order:

1. A first chunk with `delta: {"role":"assistant","content":null}`.
2. One chunk per piece of text, in `delta.content`.
3. A chunk with `finish_reason` (`stop`, `length` or `tool_calls`) and an empty `delta`.
4. A last chunk with `"choices": []`, `usage` and `timings`.
5. `data: [DONE]`.

The reply's `model` is the bare alias (`smollm2-135m`), not the id that was sent (`smollm2/smollm2-135m`).

**Thinking, measured.** With nothing said about thinking, qwen3.5 thinks. The text arrives as `reasoning_content` (in `message` for a plain reply, in `delta` for a stream). With 128 tokens allowed, both the plain and the streamed reply to "What is 7 plus 5?" were all thinking: `content` was the empty string and `finish_reason` was `length`.

## 3. A tool call

One tool, `get_weather(city)`. Prompt: "What is the weather in Paris right now? Use the get_weather tool." At most 128 tokens. All measured.

| | `smollm2-135m` | `qwen3.5 0.8b` |
| --- | --- | --- |
| Plain | 200. No `tool_calls`. Text: steps for searching the web. `finish_reason: length`. | 200. One call. `finish_reason: tool_calls`. 6.1 s. |
| Streamed | 200. No `tool_calls`. Text: "I don't have access to real-time data…" | 200. One call, the name and arguments in 5 pieces over 8 chunks. First piece at 1.4 s, done at 3.9 s. |
| `tool_choice: "required"` | 200. No `tool_calls`. Text again. | 200. One call. |
| Prompt tokens with the tool sent | 46 | 294 |

qwen3.5's call, whole:

```
{"role":"assistant","content":"","tool_calls":[{"type":"function",
  "function":{"name":"get_weather","arguments":"{\"city\":\"Paris\"}"},
  "id":"VQ8RpSM1bCDfSqZbxAIUqtWkJHEwDzgt"}]}
```

The arguments are a JSON string that parses. The id is 32 letters and digits with no `call_` in front, and was different in each of the three replies. `content` is the empty string, not null.

**The result sent back.** The tool message held `{"city": "Paris", "temperature_c": 18, "conditions": "light rain"}`.

| | `smollm2-135m` | `qwen3.5 0.8b` |
| --- | --- | --- |
| Whose call was in the history | One written by the script, since the model made none | The model's own |
| Accepted | Yes, 200 | Yes, 200 |
| Final answer | A paragraph about a day in Paris that mentions rain, not the temperature | "The weather in Paris right now is light rain." No temperature. |
| Called the tool again | No | No |

**Reading.** smollm2's 46 prompt tokens with a tool attached are too few to hold the tool's definition (a plain chat prompt of similar length was 37). So its chat template very likely drops the tools, and the model never sees them. The server says nothing about it: no error, no warning. `tool_choice: "required"` did not change that, which is the more surprising half: a client that asks for a forced call gets text back with status 200.

**Reading.** So "the request was accepted" says nothing about tool support. This agrees with what D1 found for LM Studio's flag. The only signal in advance is the catalogue's `tools` capability, which this run did not read.

## 4. Embeddings

**Measured.** `POST /v1/embeddings` exists as a route. Sent to each chat model it answered at once with 501 from llama.cpp:

```
{"error":{"code":501,"message":"This server does not support embeddings. Start it with `--embeddings`","type":"not_supported_error"}}
```

**Measured.** An embedding provider is installed: `nomic-embed-text-v1-5`, whose server runs with `--embedding --pooling mean`. It appears in `/v1/models` with nothing to tell it from a chat model.

**Not measured here:** an embedding from it, and so its dimension. The [host type's page](../../../ubuntu-inference-manager-provider-type.md) records 768 numbers per input from the trial of 2026-11-26. This run did not repeat it.

## 5. Structured output

Schema: an object with `animal` (string) and `legs` (integer), both required, nothing else allowed. All measured.

| `response_format` | `smollm2-135m` | `qwen3.5 0.8b` |
| --- | --- | --- |
| `json_schema`, prompt asks for an animal as JSON | `{"animal": "aardvark", "legs": 2}`: fits the schema | `{"animal": "Aphid", "legs": 0}`: fits the schema |
| `json_schema`, prompt is "Say hello." | `{"animal": "Alice", "legs": 2}` | `{"animal": "cat", "legs": 4}` |
| `json_object`, the first prompt | Prose, not JSON | The right JSON inside a Markdown code fence, which does not parse as it stands |

**Reading.** The second row shows it is the server that holds the reply to the schema, not the model's good will. The form is guaranteed; the content is not (an aardvark has four legs).

## 6. Two models in turn, and memory

Both servers were asleep at the start: nothing had asked them for more than ten minutes. All measured. "Resident" is the `llama-server` process's resident memory from `ps`. "Available" is `MemAvailable`.

| Moment | smollm2 resident | qwen3.5 resident | Available |
| --- | --- | --- | --- |
| Start, both asleep | 27 MiB | 169 MiB | 9.48 GiB |
| After smollm2's first request | 364 MiB | 169 MiB | 9.25 GiB |
| Before qwen3.5's first request | 400 MiB | 169 MiB | 9.14 GiB |
| After qwen3.5's first request | 400 MiB | 4,518 MiB | 5.57 GiB |
| After every part | 400 MiB | 5,016 MiB | 5.18 GiB |

`free -h` before the run: 6.1 GiB used, 9.5 GiB available. After: 10 GiB used, 5.2 GiB available. Swap (1.0 GiB) was full before the run and stayed full.

| The same short request | smollm2 | qwen3.5 |
| --- | --- | --- |
| First, from asleep | 2.24 s | 8.31 s |
| Again later, loaded | 0.19 s, then 0.06 s | 0.74 s |
| So the load took about | 2 s | 7.6 s |

- **Asking the second model did not unload the first.** smollm2 stayed at 400 MiB while qwen3.5 loaded, and answered in 0.19 s straight after.
- **The first request to a sleeping model simply takes longer.** No error, no "loading" status, nothing in the stream to say so.
- **Left idle, both gave their memory back together.** Memory was read every 30 seconds with no request sent. For 570 seconds nothing changed. At the 600-second reading smollm2 was at 74 MiB and qwen3.5 at 640 MiB, and available memory was back to 9.19 GiB. The watch began a few seconds after the last request, so this is the servers' `--sleep-idle-seconds 600`. The processes stayed; only the models were dropped.

**Reading.** There is no "one model at a time" here. Memory in use is the sum of every model asked in the last ten minutes. A client has no request that unloads one; the only release is the ten minutes. On this machine two small models are fine and the sum is what matters: qwen3.5 0.8b is a 0.5 GB file and holds 5 GiB, because `--fit-ctx` sizes the context to the free memory. This is the same effect that let the 4b model take 12 GB.

**Reading.** The load times here are for models whose files were probably still in the page cache. A first load after a restart would read from the SD card and take longer. Not measured.

## 7. From the Flatpak

**Measured.** `io.github.jackrabbithanna.Tureen` 0.20.0 is installed (user installation). Its permissions: `shared=network;ipc`, `sockets=wayland;fallback-x11`, `devices=dri`. The check was `flatpak run --command=python3 io.github.jackrabbithanna.Tureen -c "…"` with no override: Python in the app's sandbox, not the app. The build folder route was not needed and not used.

| From inside the sandbox | Result |
| --- | --- |
| `GET http://localhost:8400/v1/` | 200, the `documentation-url` object |
| `GET http://localhost:8400/v1/models` | 200, the same three models |
| `GET http://127.0.0.1:8400/v1/` | 200 |
| `/snap`, `/snap/smollm2` | Not there |
| `/var/snap/inference/common/onboarded-snaps.json` | Not there |
| `/run/snapd.socket` | Not there |

**Reading.** The Flatpak reaches the endpoint, so chat, tools and structured output will work as measured above. It cannot read the catalogue or the manifests, as already decided and documented, so it knows nothing of a model's capabilities. No chat was sent from inside the sandbox; a `GET` passing is taken as enough, since it is the same socket.

## 8. A minimal decision

Here a "decision" is the same prompt sent several times to compare the answers. Prompt: "Is 17 a prime number? Answer with one word, yes or no." to `smollm2-135m`, at most 12 tokens. All measured.

| Sampling | Three answers in turn | Seconds each |
| --- | --- | --- |
| The server's default | "No", "I'm sorry for any confusion, but I'm unable to", "Yes" | 0.12, 0.23, 0.06 |
| `temperature: 0` | "Yes", "Yes", "Yes" | 0.03, 0.03, 0.05 |
| `seed: 7` | "Yes", "Yes", "Yes" | 0.03, 0.06, 0.06 |
| `n: 2` in one request | 200, two choices: "No", "Yes" | 0.13 for both |

From the second request on, 46 of the 47 prompt tokens came from the server's cache (`cached_tokens`).

Two requests at once, each a stream of at most 96 tokens:

| | Result |
| --- | --- |
| Two to smollm2 | Both 200. Both gave a first token at 0.07 s and both ended at 2.44 s, 96 tokens each, 40.6 tokens/s each. **Served side by side: not queued, not refused.** |
| One to each model | Both 200, overlapping. smollm2's first token at 0.26 s, qwen3.5's at 1.27 s. qwen3.5 held 8.9 tokens/s. |
| One to smollm2 alone, for comparison | 73 tokens/s, but the reply stopped by itself after 16 tokens, so this is a weak comparison. |

**Reading.** With default sampling the smallest model gave three different answers to a yes-or-no question, which is what a decision is meant to show. `seed` made the answers repeat. `n: 2` gives several answers in one call and the prompt is read once, which is the cheap way to run "the same prompt several times" on this server.

**Reading.** llama.cpp serves several requests to one model at once and shares the processor between them. More than two were not tried, so the number of slots is not known. Requests to two models compete for the same four cores with nothing to arrange them.

## How it differs from a plain OpenAI-form server

What a client must handle. Each line is measured here unless marked.

| Difference | What to do |
| --- | --- |
| Ids are `provider/model`. The bare alias is a 404. The reply's `model` is the bare alias. | Send the listed id. Don't compare the reply's `model` with it. |
| The model list holds no capabilities, and lists the embedding model beside the chat models. | Capabilities come from the catalogue or the manifests, or stay unknown. |
| An unknown path under `/v1/` is 400 "must contain a model", not 404. | Don't probe for routes by status. |
| `tools` and `tool_choice: "required"` are accepted by a model that can't call tools. The answer is text with status 200. | Treat "no `tool_calls`" as a normal outcome. Don't rely on `required`. |
| A tool call has `content: ""` and an id with no `call_` in front. | Don't test `content` for null or the id for a prefix. |
| Thinking is on by default for a model that has it, arrives as `reasoning_content`, and can use the whole of `max_tokens`, leaving `content` empty. | Switch it with `chat_template_kwargs`, as the host type does. Show an empty reply with `finish_reason: length` for what it is. |
| `json_object` is accepted and not enforced. `json_schema` is enforced. | Send `json_schema`. |
| Embeddings from a chat model are 501. | Offer only embedding models for embedding. |
| The first request to a model that has been idle ten minutes is slower by the load time (2 s and 8 s here), with no sign. | A generous timeout for the first token. No "loading" state to show. |
| Every model asked stays in memory for ten minutes. Nothing unloads one on request. There is no `keep_alive`. | Asking several models in turn adds their memory up. A comparison across models needs room for all of them at once. |
| Replies carry `timings`, and `usage` has `prompt_tokens_details.cached_tokens`. | Extra; safe to ignore, useful for tokens per second. |
| The stream ends with a chunk whose `choices` is empty, holding `usage`. | Don't index `choices[0]` without looking. |
| Providers run different llama.cpp builds. | What one model accepts may not hold for the next. |
| No key; any web origin is allowed. | No key field. (That the proxy removes `Authorization` is from its source, not from this run.) |
| `POST /v1/systemone` to a chat model is 404. | Decisions in the System One form need a decision provider. |

## What could not be tested and why

| Not tested | Why |
| --- | --- |
| An embedding, and its dimension | The run was limited to the two chat models. `nomic-embed-text-v1-5` is installed, but asking it would have loaded a third model, which the rules for this run did not allow. It is a small one (an 81 MB file) and can be done on this machine once allowed. |
| A decision in the System One form, and images in one | Needs a decision provider (`clef-flash`, `openjev`). The smallest is 6.8 GB; this machine has 8.3 GB of disk free and too little memory. |
| A decision as "several models compared" with models of a useful size | Larger models on this machine have ended the desktop session before. |
| How many requests one model serves at once, and what happens beyond that number | Only two at once were sent, to keep the load small. |
| What happens when memory runs out as models add up | Not to be provoked on this machine. |
| A cold load from disk after a restart | Nothing was restarted. |
| A stream without `stream_options.include_usage` | Every stream was sent with it. Whether the last chunk still carries `usage` without it is not known. |
| Several tool calls in one reply, a tool with nested arguments, a tool call with thinking on | One simple tool, thinking off. |
| A chat from inside the Flatpak | Only two `GET`s were made there. |
| A stopped provider, the 16 MiB limit, images | Recorded in the trial of 2026-11-26; not repeated. |
| Another engine (a GPU), another architecture, another version | One machine. |

### Left for a larger machine

1. A decision provider installed and asked through `/v1/systemone`: which path it answers on, the form of the reply, how images are sent.
2. The same prompt to two or three models that can actually answer it, with all of them loaded: the memory in total, whether the second and third loads slow the first, and the time for the whole comparison.
3. Four, eight and sixteen requests at once to one model: the number of slots, and whether the rest are queued or refused.
4. A tool call with a model of 4b or more, with thinking on, and with two tools.
5. The idle sleep on a model that takes tens of seconds to load, and the first request after it.

## Limits

- One machine, one version of the snap, one run. Timings are single samples, on a machine with a desktop session running and its swap already full.
- The models are very small. smollm2's failures are a small model's failures, and say little about the server. qwen3.5 0.8b's one tool call says the path works, not that tool calls are reliable.
- Token rates come from llama.cpp's own `timings`. The script's own clock agreed within a few percent on the streamed text replies. On the streamed tool call it did not (10.2 against 7.8), because the call's pieces arrive in bursts.
- The provider processes' command lines and memory were read with `ps`. The context length each server chose was not read: `/v1/props` is a 404 through the proxy, and the providers' own ports were left alone.
- The script could only see what the endpoint returns. Why smollm2 ignores tools is a reading from the token count, not from its template.
