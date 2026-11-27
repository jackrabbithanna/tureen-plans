# Inference Manager as a host type

Design written on 2026-11-26. Phases 1 and 2 were done the same day: the trial (below) and the host type for a local server, labelled **Ubuntu Inference Manager**. This is the part of [Ubuntu: Inference Manager and Warty](new-features/ubuntu-inference-and-warty.md) that can be built now. It needs none of the [shared layers](new-features/architecture.md) and none of the re-architecture: it is one more host type in the provider layer Tureen already has, like LM Studio.

## Summary

Canonical's Inference Manager serves every local model installed through it at one address, `http://<machine>:8400/v1`, in the OpenAI form. Tureen adds a host type for it: **Inference Manager**, chosen in the Add Host dialog like the others. A host of this type lists the server's models grouped by provider, knows which of them take images, call tools, think, embed or decide, and sends chat, embeddings and decisions through the endpoint.

**The focus is the service on the user's own machine,** which is how most people will use it. A server on another computer works with the same host type and is tested and documented second.

Not in this plan: installing providers from Tureen, finding the service without being told, an endpoint of Tureen's own, and anything to do with Warty. Those stay in [the wider plan](new-features/ubuntu-inference-and-warty.md).

## What the server gives and doesn't

Learned from its source (`~/repos/inference`) and the copy installed on the development machine, version 1.0.1. Several points are marked **to try**: they can't be told from the source, because the proxy passes requests through to each provider's own server (llama.cpp for most) without looking at them.

| | What is known | Consequence |
| --- | --- | --- |
| Address | `127.0.0.1:8400` by default. `sudo snap set inference http.host=0.0.0.0` opens it to the network; `http.port` changes the port. Plain HTTP. | Default address `http://localhost:8400`. Any address accepted. |
| Key | None. The proxy deletes an `Authorization` header before passing a request on. | No key field for this type. |
| Recognising it | `GET /v1/` answers `{"documentation-url":"https://github.com/canonical/inference"}`. | A cheap check that the address is what the user says it is. |
| Model list | `GET /v1/models` gives `id`, `object`, `created`, `owned_by`. Ids are `provider/model`, such as `gemma4/gemma4-e4b`; `owned_by` is the provider. Nothing about capabilities or context length. | Capabilities must come from elsewhere: [the catalogue](#capabilities). |
| Routing | The server learns of a newly installed provider only when `/v1/models` is fetched. | Tureen's model refresh already does this; nothing special. |
| A stopped provider | Silently missing from the list. Nothing starts it. | Its models vanish from Tureen. The message is in [Errors](#errors). |
| Chat | `POST /v1/chat/completions`, streamed, passed through. | The existing OpenAI-compatible chat code. Thinking, tools and structured output: **to try**. |
| Embeddings | `POST /v1/embeddings`, passed through. | The existing code. Which models embed comes from the catalogue. |
| Decisions | The store page says the endpoint serves "OpenAI and SystemOne". Two catalogue providers, `clef-flash` and `openjev`, have the `decision` capability. | The path and how images are sent: **to try**. Until then decisions are not offered. |
| Limits | A request body over 16 MiB is refused with 413. No time limit on a reply. | The server's error is shown as it comes. |
| Errors | The proxy's own are `{"error":{"message","type"}}`: 400 no model, 404 unknown model, 502 provider unreachable, 503 no provider list. A provider's errors pass through. | Read by the existing `error_text`. |

### Trial results (phase 1, 2026-11-26)

Run against the service on the development machine (1.0.1, a Raspberry Pi) with only `smollm2` (135m, text only) installed: the disk had 9 GB free, too little for qwen3-5's default 2.9 GB model. The answers are in `tests/fixtures/inference_manager_*`.

| Question | Answer |
| --- | --- |
| Served id against the catalogue | **Not the catalogue name in general.** A provider serves its model under the alias in its manifest, `/snap/<provider>/current/models/<catalogue name>/model.yaml` (`MODEL_NAME=` under `environment`): `qwen3-5/qwen-3-5-0.8b-q4-k-m` is the catalogue's `qwen3.5-0.8b`. A manifest without `MODEL_NAME`, as smollm2's, serves under the catalogue name. The type matches through the manifests, which any user can read; for a remote server they are out of reach, like the catalogue file. |
| Chat, plain and streamed | Work. llama.cpp's own chunks, with `usage` and `timings` in the last one. The reply's `model` is the native id (`smollm2-135m`), not the id sent. |
| Thinking | `reasoning_effort` (`none`, `medium`) and `thinking_budget_tokens: 0` are accepted and **ignored**: qwen3.5 thinks regardless. `chat_template_kwargs: {"enable_thinking": false}` turns it off and `true` on; the type sends that, so thinking is offered as Off and On. The thinking text arrives as `reasoning_content`. |
| `tools` | Work. qwen3.5 0.8b streamed a `get_weather` call in the standard `tool_calls` form. smollm2 accepts the field and answers in text. |
| `json_schema` | Enforced. |
| `json_object` | Accepted but not enforced: the reply was prose with a code fence. The type sends `json_schema`, as LM Studio's does. |
| `top_k`, `min_p`, `logprobs` | All accepted; `logprobs` with `top_logprobs` came back. |
| Images | Work with qwen3.5 (its `mmproj` is loaded): a 256×256 red and blue image was named correctly; a 32×32 one was too small to be read. A text model answers 500 from llama.cpp: "image input is not supported". |
| Embeddings from a chat model | 501 from llama.cpp: "This server does not support embeddings. Start it with `--embeddings`". |
| Unknown model, no model | The proxy's 404 "The requested model does not exist." and 400 "Request body must contain a model." |
| A stopped provider | Gone from the list (`data: []`). A chat to its model gets the proxy's 404, the same as an unknown model. There was no 502. |
| Over 16 MiB | The proxy's 413 "Request body is too large." |
| Option D | Dead. `/v1/props` and `/v1/slots` with `?model=` reach llama.cpp, which answers 404; it serves them only at its root. `/v1/health?model=` does answer. |

Embeddings, with `nomic-embed-text-v1-5` (served under its catalogue name): 768 numbers per input, in order with their indexes. `dimensions` is accepted and ignored, which Tureen already reports as an error. An input over 512 tokens is refused with a 500 ("input (3002 tokens) is too large to process. increase the physical batch size (current batch size: 512)"), although the model takes 2048: the provider's script does not set llama.cpp's `--ubatch-size`, and an embedding must fit in one batch. The type reports 512 as the input limit of a catalogue embedding model, so Knowledge splits text to fit. A chat model asked to embed answers 501.

Not yet done by hand: the server added as an OpenAI-Compatible Server in the previous release.

**The Flatpak build.** It can read neither the catalogue (`/var/snap`) nor the manifests (`/snap`), so every model's capabilities are unknown and embedding models appear in chat lists. Decided on 2026-11-26: no extra sandbox permissions; it is documented as a Flatpak limit. (Run from GNOME Builder, the sandbox has `filesystems=host`, which shows `/snap` but not `/var`, so the manifests alone apply there.)

**Memory, learned the hard way.** Each provider's server starts with `--fit-ctx 4096`: llama.cpp fits the context to the free memory, at least 4096 tokens. qwen3.5 4b loaded with a 262,144-token context and took 12 GB of the machine's 15 GB, and systemd-oomd killed the desktop session; 0.8b took 4.5 GB. Installing a provider installs its default model, 4b for qwen3-5, not its smallest. Worth a line in the documentation, and in any later "install from Tureen" work.

## The host type

A class in a new file, `src/providers/inference_manager.py`, subclassing `OpenAICompatibleProvider` as `LMStudioProvider` does, and added to `PROVIDERS` in `src/providers/registry.py`.

| Attribute | Value | Why |
| --- | --- | --- |
| `kind` | `inference_manager` | Stored in the `hosts.provider` column, which is free text; no migration. |
| `label`, `default_name`, `name_example` | `Inference Manager` | A product name; marked for extraction but the same in every language, as `LM Studio` is. |
| `default_url`, `url_example` | `http://localhost:8400` | The service's default. |
| `key_optional`, `requires_key` | both false | The dialog then hides the key field, as it does for Ollama. |
| `optional_suffix` | `/v1` | Inherited. `http://host:8400` and `http://host:8400/v1` are the same host. |
| `capabilities` | `embeddings`, `structured_output`, `tools`, `thinking_levels`, `thinking_text`, `logprobs` to start, each kept only if the trial confirms it; `decisions` and `decision_images` added with phase 3; `sampling_extras` if llama.cpp's `top_k` and `min_p` pass through. | The type's flags say what the *server* can be sent. What one *model* can do comes from `show_model`. |

Methods overridden, each small:

- `list_models`: the inherited list, with each entry's provider (from `owned_by`, or the part of the id before the first `/`) kept for grouping, and models the catalogue marks as embedding-only or decision-only left out of the chat list, as LM Studio's type leaves out decision models.
- `list_embedding_models`: only models whose catalogue entry has `text-embedding`. If the catalogue is unavailable, every model, as the plain OpenAI-compatible type does.
- `list_decision_models`, `decide`: phase 3.
- `show_model`: capabilities from the catalogue, in the form the model manager already reads: `supports` with `vision`, `tools` and `thinking` as true or false, `details` with the quantisation, and the size on disk. Where a model can't be matched, the inherited answer (nothing known).
- `thinking_fields`: whatever the trial shows llama.cpp behind the proxy takes. LM Studio's type maps the settings to `reasoning_effort` values; the same table may do.
- A `check` used when a host is saved or tested: `GET /v1/` and look for the `documentation-url`. If the address answers but isn't Inference Manager, say so and suggest the OpenAI-Compatible type.

No view asks which provider a host is; everything above reaches the interface through `Capabilities` and `show_model`, as the [providers design](multiple-providers.md) requires.

## Capabilities

The catalogue is a JSON file Canonical publishes and the service copies. Each provider entry has `snap`, `model_name`, `engines` and `models`; each model has `name`, `quantization`, `disk_size`, `capabilities` and `component`. On 2026-11-26 it held 22 providers and 46 models, with the capability names `text`, `thinking`, `tools`, `vision`, `text-embedding` and `decision`.

The endpoint doesn't serve it. Where Tureen gets it is the one real choice in this plan.

| Option | For | Against |
| --- | --- | --- |
| **A. The local file**, `/var/snap/inference/common/onboarded-snaps.json` | No network call. Exactly what that service is using. Covers the main case: the service on this machine, Tureen installed natively. The file is readable by any user. | Not there when the service is on another machine, and out of reach from a Flatpak. |
| **B. The published file**, fetched from `canonical.github.io` | Works for any address and any build. Always current. | A request to a third party that the user didn't start. Fails with no internet, which is when local models matter most. |
| **C. A copy shipped with Tureen** | No network call, works everywhere. | Out of date the day a provider is added. Needs refreshing each release. |
| **D. Ask the provider's own server through the proxy** | The truth about the model as loaded, context length included. No third party. | Not known to work: the proxy forwards a `GET` only when it carries `?model=`, and whether llama.cpp's properties page is reachable that way is **to try**. |

Provisional: **A, which is the whole answer for the local case and needs no setting.** B is added with the remote phase, behind the user's say-so, with what was last fetched kept for when there is no network. The say-so is one switch in the host's dialog, "Get model details from Canonical's catalogue", off by default and shown only when the local file can't be read, with one line saying what is fetched and from where. With it off and no local file, the host works with capabilities unknown, exactly like a plain OpenAI-compatible server. D is worth five minutes in the trial; if it works it is better than all three and the catalogue becomes a fallback.

For option B, storage of the fetched copy: the app's cache folder, with the time it was fetched; refetched no more than once a day and on the model manager's refresh. No schema change.

**Matching a served model to a catalogue entry.** The served id is `provider/native-id`; the catalogue has `snap` and model `name`. Whether `native-id` equals the catalogue's `name` is **to try** (the README shows `gemma4/gemma4-e4b` beside a catalogue name `gemma4-e4b`, which suggests it does). The rule: provider equals `snap`, and the native id equals a model `name`. No guessing by similarity; an unmatched model has unknown capabilities and still works.

Context length is in neither the list nor the catalogue. It stays unknown and the user's setting applies, as for other OpenAI-compatible hosts, unless D works.

## On another machine

Second in order; see [Phases](#phases). The service has no key and no TLS, and once opened to the network anyone on it can use the models. That is the server's design, not something Tureen can fix, so Tureen is plain about it:

- When the address of an Inference Manager host is not this machine, the dialog shows one line: the connection is not encrypted and the server has no password.
- The documentation gives the safe route: leave the server on its loopback address and forward a port over SSH (`ssh -L 8400:127.0.0.1:8400 other-machine`), then use `http://localhost:8400` in Tureen.

## Errors

| Situation | What the user sees |
| --- | --- |
| Nothing at the address | The existing connection error. |
| The address answers but isn't Inference Manager | "This server is not Inference Manager. Use the OpenAI-Compatible Server type for it." |
| No providers installed (an empty model list) | "No models are installed on this server. Install one there with `inference install`, for example `sudo inference install gemma4`." |
| A model that was listed is gone (404 from the proxy) | "This model is no longer served. Its provider may be stopped or removed on the server." and the list is refreshed. |
| 502 from the proxy | "The model's provider did not answer. It may still be loading, or it may be stopped." |
| 413 | The server's own message. |

## Phases

1. **Trial on this machine, with nothing built.** Install one small provider with tools, vision and thinking (`qwen3-5`, using its 0.8b model) and, disk allowing, `nomic-embed-text-v1-5`. With `curl` and a short script, record the real answers to: the model list; a chat, streamed; a chat with thinking on and off, and where the thinking text arrives; a tool call; an image; structured output with a JSON schema; `top_k` and `min_p`; an embedding; an unknown model; a stopped provider (`sudo snap stop <provider>`); and option D above. Save each answer as a fixture. Also add the host by hand as an OpenAI-Compatible Server in today's Tureen and note what already works and what is wrong. This settles every **to try** except decisions.
2. **The host type, for a local server.** The class, the registry entry, the check, the model list with providers, capabilities from the local catalogue file (option A), the error messages. Tests as below. Documentation.
3. **A server on another machine.** Partly done 2026-11-26, against the service on 10.0.0.231 with its port opened and smollm2 and clef-flash installed:
   - Done: the chat trial over the network (Test Connection, the list, a streamed chat with `top_k` and `min_p`, structured output, logprobs, the errors), which answered as the local service does. Decisions too; see phase 4.
   - Done: the remote-address line. `Provider.open_notice` is shown under any address that `on_this_machine` (localhost, `*.localhost`, a loopback address) does not call this computer; the dialog never asks the type.
   - Done: the SSH route and `http.host` in `documentation/hosts-and-providers.md`. The tunnel itself was not tried.
   - Done: the Flatpak reaches a local server; its capabilities are a documented limit.
   - Open: capabilities for a remote server. The catalogue fetch (option B) is not built. It would not be enough alone: an aliased model (qwen3-5's) can be matched only through the manifests on the server's own disk. Today a remote host uses this computer's catalogue and manifests where it has them, and otherwise works with capabilities unknown. To decide: build the fetch, keep that, or limit local files to local addresses. Worth asking Canonical to put each model's alias in the catalogue.
4. **Decisions.** Done 2026-11-26 against `clef-flash-9b` on a second computer (10.0.0.231), with the port opened. `/v1/systemone` answers as LM Studio's does; images go as data URLs; box questions and `assets` are not served; every question needs `instructions`. The server there refused images with "start it with `--mmproj`", so an image decision is still untried. `list_decision_models` and `decide` are built, with the answers in `tests/fixtures/systemone_inference_manager*.json` and a row in [the decision design](decision-interaction-type.md).
5. **Grouping in the model picker,** if the trial shows the flat `provider/model` names read badly. This is the only part that touches a widget, and it would serve OpenRouter's `vendor/model` names too.

Phases 1 and 2 are a complete feature: Ubuntu's local models in Tureen.

### What a provider installs

Found while preparing phase 1, and it matters to anyone with little disk. `inference install qwen3-5` takes no model argument. The provider snap is small (6.6 MB) and its models are separate components; the catalogue names the `cpu` engine's default model as `qwen3.5-4b`, 2.9 GB. So installing a provider most likely downloads its default model, not its smallest, and a smaller one is chosen afterwards with the provider's own command (`sudo qwen3-5 use-model …`, then `qwen3-5 prune-cache` to drop what is no longer used). That is from the catalogue and the documentation, not yet from doing it. The documentation also says a provider serves one model at a time; several sizes at once need snapd's parallel installs.

For Tureen this means the model list can change under it when the user switches models on the server, and that a provider's page in any later "install from Tureen" work must show the size of what will actually be downloaded.

## Files

| File | Change |
| --- | --- |
| `src/providers/inference_manager.py` | New. The class, the catalogue reader and the matching rule. |
| `src/providers/registry.py`, `src/providers/__init__.py` | Register and export the class. |
| `src/meson.build` | List the new file. |
| `po/POTFILES.in`, the 14 `po/*.po` files | The new strings, translated in every language, or `test_i18n` fails. |
| `src/host_manager.py` | Phase 3 only: the catalogue switch and the remote-address line, shown from attributes on the provider class, not by asking its kind. |
| `tests/test_inference_manager.py` | New, on the pattern of `tests/test_lmstudio.py`: a loopback server answering with recorded fixtures. |
| `tests/fixtures/inference_manager_*.json` | The answers recorded in phase 1, and a cut-down catalogue. |
| `tests/test_architecture.py` | Add the file to the headless list. |
| `tests/test_cloud.py`, `tests/test_settings.py`, `tests/test_model_capabilities.py` | Each has a table with a row per host type. |
| `documentation/hosts-and-providers.md`, `README.md`, the metainfo description | The new type, its defaults, the support table, the SSH route. |
| `../decision-interaction-type.md` | A row, with phase 3. |

## Tests

- The type's attributes and its place in `PROVIDERS` and in the dialog's list.
- The model list from a recorded answer: ids kept whole, provider taken from `owned_by`, embedding and decision models left out of the chat list.
- Capabilities: a matched model, an unmatched model, no catalogue at all, a catalogue with a capability name Tureen doesn't know (ignored, not an error).
- The catalogue: the local file preferred; no fetch when the switch is off; a fetch that fails falls back to the kept copy; a file that isn't the expected shape is ignored.
- No `Authorization` header is sent and no key is asked for.
- The check: Inference Manager recognised; another OpenAI-compatible server refused with the right message.
- Each error in the table above, against the loopback server.
- A chat, a streamed chat with thinking, a tool call and an embedding, from the recorded answers.
- By hand, against the local service: the same through the window, and a model comparison between an Inference Manager model and an Ollama one.

## Open questions

- **Where capabilities come from, for a remote server or a Flatpak:** is a fetch from Canonical acceptable behind a switch, and should the switch be on or off by default? Not needed for the local case.
- ~~**Name of the type in the list**~~: settled as "Ubuntu Inference Manager".
- **Offer it unasked?** On a machine where `localhost:8400` answers, should Add Host suggest it? Left to [the wider plan](new-features/ubuntu-inference-and-warty.md#design); easy to add once the check exists.
- **Say anything about the open endpoint?** The server answers any web page. Tureen could mention it in the host's page, or leave it to Canonical.
- **Trial:** settled; see the results above.
