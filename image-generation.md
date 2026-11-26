# Image interaction type

Implemented on 2026-11-24 on the branch `text-to-image`, with database schema 15. The host types are those of [Multiple model providers](multiple-providers.md). The session model follows the [Decision interaction type](decision-interaction-type.md).

## Summary

An image model takes a prompt, any reference images, and the settings it lists, and answers with one or more images. Nothing streams.

Choose **New Image** (Ctrl+Shift+G).

The tab holds:
- a host and an image model
- the prompt, with any reference images
- a form of the settings that model takes

**Generate** sends them and adds one run to the session. A run shows its prompt, references and settings, then the images made, with the cost where the host gives one. Each image can be saved, copied, or used as a reference for the next run.

Image tabs and sessions have their own **Images** section in the header, with its own sidebar: Drafts, Pinned, and **Recent images**, with search, pin, rename, delete, and export, as chats have.

## Host behaviour

Checked against each host on 2026-11-24.

| Host | Model list | Request | Settings | References | Cost |
| --- | --- | --- | --- | --- | --- |
| OpenRouter | `GET /api/v1/images/models`; models that also write text are listed too | `POST /api/v1/images`, `response_format: b64_json` | each model's `supported_parameters`: aspect ratio, resolution, quality, output format, background, count, seed | `input_references` as image parts, up to the model's own limit | `usage.cost` |
| Vercel AI Gateway, image-only models (`type: image`) | `GET /v1/models` | `POST /v1/images/generations`, or `POST /v1/images/edits` (JSON, `images: [{image_url}]`) with references | aspect ratio and a count of 1–4, the same for every model | where `modalities.input` lists `image`; up to 16 | `providerMetadata.gateway.cost` |
| Vercel AI Gateway, chat models tagged `image-generation` | `GET /v1/models` | `POST /v1/chat/completions` with `modalities: ["text","image"]`; images in `message.images` | aspect ratio, as `image_config` | where tagged `vision`; up to 14 | `usage.cost` |
| Ollama, Ollama Cloud | — | — | — | — | — |
| LM Studio, OpenAI-compatible | — | — | — | — | — |

Notes on each host:
- **OpenRouter**
  - `recraft/recraft-v4.1-flash-v2:free` is free. It answered in WebP and offers no output format.
  - Where a model offers PNG output and none is chosen, PNG is asked for: a model's own default may be SVG or WebP. The form shows PNG selected for such a model, and the run stores it.
  - A failed generation is a 502 and is not charged. Validation errors (a ZodError list) are read to the setting they are about.
- **Vercel**
  - The list describes no settings per model. The aspect ratios offered (1:1, 16:9, 9:16, 4:3, 3:4) are honoured only approximately: `bfl/flux-3-image-klein` gave 1360×768 for both 16:9 and 4:3, and 880×1184 for 9:16.
  - `google/gemini-3.1-flash-lite-image` gave 1408×768 for 16:9. A chat model may answer with text alone; the run then fails with "The model answered without an image." and keeps the text.
- **Ollama**
  - Ollama 0.14 to 0.32.5 generated images (on macOS, and on Linux with CUDA). 0.32.6 removed it, and `/api/generate` on such a model now answers 400.
  - The historical shape is recorded in a comment in `src/providers/ollama.py`, for when it returns.
  - Models listed with `image` and without `completion` are kept out of every chat picker.
- **LM Studio** has no image API.

A host that offers no image models stays listed in the tab and says "This server does not offer image generation."

## What was built

### Phase 1: the core module

`src/image_generation.py`, with no GTK and no network.

- **`ImageParameters`** is what one model takes. Each setting is a `Parameter`: a `choice` among values, an integer `range`, or any `integer` (seed). It also records the most reference images allowed.
- **`parameters_from_schema`** reads OpenRouter's spec shape. Vercel's entries are built in the same shape. Settings the application does not offer (`size`, `output_compression`) and specs it cannot read are left out, so nothing is offered that may be refused.
- **`check_request`** gives the reason a request cannot be sent, or `''`:
  - no image generation on the host
  - an empty prompt
  - references a model does not take, or too many
  - a setting or value the model does not list
- **`with_defaults`** adds the PNG output described above.
- **`parse_result`** reads either answer shape into `ImageResult(images, text, cost, extra)`:
  - images API: `data[].b64_json`, or data URLs
  - chat: `choices[0].message.images[]`

  Links to images that are not data URLs are kept in `extra['links']` and not fetched.
- **`media_type` and `extension`** sniff PNG, JPEG, GIF, WebP and SVG, and give a file name ending.
- **Providers**
  - `Capabilities` gained `image_generation` and `image_references`.
  - `Provider.list_image_models` and `generate_image` are unavailable unless a type provides them.
  - `Provider.image_parameters(entry)` never allows more than the type's own record.

### Phase 2: providers

- `src/providers/imaging.py` holds what OpenRouter and Vercel share:
  - request bodies, for the images API and for chat
  - references as data URLs
  - settings a request cannot carry, refused by name and never dropped
  - `readable`, which turns validation errors into words
- `OpenRouterProvider` and `VercelProvider` list and generate as in the table above. Vercel looks up a model's route in its public list for each request.
- `ModelCatalog.request_image_models` shares and caches the list, as the decision list is.

### Phase 3: persistence

- **Sessions.** A session is a `chats` row of kind `image`. `chats.options` holds the settings and target of the latest run, for the next one.
- **Runs.** A run is:
  - one user message, holding the prompt and the reference images
  - one `image_runs` row
  - once it ends with images or text, one assistant message holding that text and the images made; `output_id` names it

  Search covers the prompt and the model's text. Pin, rename, delete, image storage and empty-chat cleanup work unchanged.
- **Migration 15** creates `image_runs(id, session_id, position, output_id, options, target, status, result, error, created_at, finished_at)`:
  - `id` is the prompt message's `uid`.
  - `id` and `session_id` cascade; `output_id` is set to null if its message goes.
- **`result`** is `{"media_types": [...], "cost": …, "extra": {...}}`, because `message_images` has no type column.
- **Run lifecycle.**
  - `create_image_run` saves a run as `running` before it is sent, and consumes the draft it came from.
  - `finish_image_run` saves how it ended.
  - A run left `running` reads as interrupted after a restart.
- **Paging.** Sessions page by run. A search hit on either message opens its run.
- **Drafts** use the mode `image`: the prompt, the references, and the settings.
- **Export.** Markdown has an image branch: a heading for each run, its prompt and references, the settings, the text and images made as data URIs, the cost, and any error. JSON is generic.

### Phase 4: the tab

**Run controller.** `src/image_run.py`: `prepare` resolves and checks a request, and `ImageController` runs one at a time.
- References are made PNG or JPEG on a control worker before the run is saved: every image API takes those two, not all take the rest.
- A run is saved, sent on an inference worker inside `services.models.using`, and saved again.
- An answer without images fails, keeping its text.
- An image that is not valid base64 fails the run with "The server returned an image that cannot be read."
- Images that arrive after **Stop** are kept, since they were made and paid for. Anything else ends the run as cancelled.

**Pickers.** `TargetPicker` and `ChatInput` take `kind` (`chat`, `decision` or `image`) in place of the decision flag.

**Settings form.** `src/widgets/image_settings.py`: `ImageSettingsForm` is rebuilt from the selected model's `ImageParameters`.
- A combo row for each choice, whose first entry, **Model default**, sends nothing.
- A spin row for the count, sent only when it differs from the least.
- A seed entry, empty for a random one.
- Values chosen are remembered across models and shown again where the next model takes them.

**Run view.** `src/widgets/image_results.py`: `ImageRunView` shows the prompt, reference thumbnails, the settings used, the cost, and a grid of the images made. They are decoded on a control worker through `decision_images.load`. Each image has:
- **Save Image…**: the original bytes, named `image-N.<ext>`.
- **Copy Image**: the full image as a texture.
- **Use as Reference**: added beside any attachments, including files still being read. Disabled while a run is on its way, or where the model takes no references.

An image GDK cannot decode shows "This image cannot be shown here. Use Save Image… to open it in another app." and can still be saved.

**The tab.** `src/widgets/image_view.py`: `ImageTab`, which the window treats as it does a decision tab.
- The attach button is gated by `ChatInput.set_image_support`, with the reason from `check_request`.

**Paging, shared with decision tabs.** A tab shows one unbroken stretch of its session's runs.
- A session opened at a search hit shows the page around the hit, with **Load earlier runs** above it and **Load later runs** below it.
- The editor is filled from the session's last run, which `conversation_page` returns as `last_run`.
- A run started while later runs are not shown brings up the session's last page, so it follows the run before it.

**Clear History** closes every tab that has a session: chat, comparison, model conversation, decision, and image. Before this, only chat tabs were closed.

**Window.** The action `win.new_image`, the menu entry, Ctrl+Shift+G, the **Images** section with its **Recent images** sidebar group, and the icon `gnollama-image-symbolic`.

**Sections.** The window has a section each for chats, decisions, and images (`src/widgets/workspace_section.py`), beside Knowledge. Each has its own tab view and its own `HistorySidebar`, which asks `sidebar_snapshot` for its own session kinds and draft modes only, so its Drafts, Pinned, search, and suggestions are its own. A tab, session, or draft opens in the section of its kind, and that section is shown. A section with no tab shows **Nothing Open** and a button for a new one. Close Tab, Next and Previous Tab, and Toggle Sidebar act on the section shown. Clear History closes tabs in every section and leaves the section shown as it was.

## Records and schema

- Schema 15 adds `image_runs`. No existing table changes.
- `ImageSettings(target, options)` in `src/records.py` is what a run asks; a draft stores the same.
- A run as views receive it is the `ImageRun` record:
  - `id`, `session_id`, `position`
  - `prompt`, `references` (base64), `options`, `target`
  - `status` (`running`, `done`, `failed`, `cancelled`, or `interrupted`)
  - `images` (`{data, media_type}`), `text`, `result`, `error`
  - `output_id`, `created_at`, `finished_at`

## Known limitations

- **No Ollama, LM Studio, or OpenAI-compatible support.** None of these offers an image API today.
- **No partial images.** OpenRouter streams them for a few models; requests are sent whole.
- **Vercel's settings are a fixed set.** Its list describes none per model, so aspect ratio and count are offered for every model and honoured as each model can. Size, quality, and seed are not offered there.
- **Vercel references follow `modalities.input`.** Image-only models whose list entry does not name image input, such as `openai/gpt-image-2`, get no references, though the edits API may take them.
- **WebP and other formats GTK does not read itself are shown through glycin.** That is the GNOME 51 runtime's sandboxed image loader. It works in the installed application. It cannot start in runs from GNOME Builder or `flatpak build`, which include the test suite: there the portal refuses its sandbox, and such an image shows "This image cannot be shown here. Use Save Image… to open it in another app." It can still be saved. Checked on 2026-11-24 with a WebP from `recraft/recraft-v4.1-flash-v2:free`. PNG is asked for wherever a model offers a choice of output format.

## Tests

- `tests/test_image_generation.py`: settings, requests, defaults, answers, media types, and the provider contract.
- `tests/test_image_providers.py`: OpenRouter and Vercel against a loopback server, with recorded answers and errors in `tests/fixtures/images_*.json`. Hosts without image generation are covered too.
- `tests/test_image_store.py`:
  - the upgrade from 14
  - cascades and `output_id`
  - interruption, paging, and search
  - cleanup, drafts, and export
- `tests/test_image_run.py`: the controller without widgets, including conversion, stopping, and unreadable images.
- `tests/test_image_view.py`:
  - picker gating, the settings form, and references
  - drafts and runs
  - save, copy, and use as reference
  - reopening, the window action, the sidebar group, and the shortcut

## Live verification

On 2026-11-24, through the provider classes and `parse_result`:
- **OpenRouter:** `recraft/recraft-v4.1-flash-v2:free` at 16:9 returned one WebP image at a cost of 0.
- **Vercel:**
  - `bfl/flux-3-image-klein` at 4:3 returned a JPEG, $0.009.
  - `meta/muse-image-1.0` with that image as a reference, through the edits API, returned a WebP, $0.01.
  - `google/gemini-3.1-flash-lite-image` by chat with `image_config` returned a JPEG, $0.034.

Still to try in the running application:
- a run on each host
- **Save Image…** opening the file in another program
- a WebP result shown in the tab
- reopening a session after a restart
- search by prompt
- the Markdown export
