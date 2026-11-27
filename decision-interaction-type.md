# Decision interaction type

Implemented on 2026-11-24 on the branch `decision-interaction-type`, with database schema 14. The API is the one described in [TypeSafe AI System One](typesafe-ai-system-one.md); the host types are those of [Multiple model providers](multiple-providers.md).

## Summary

A decision model does not write text. One request carries a `state` (the content to judge) and a map of named questions, and the answer is a map of named answers with probabilities. Nothing streams.

Choose **New Decision** (Ctrl+Shift+E). The tab holds a host and a decision model, the state as text or JSON, any images, and a form of questions. **Run** sends them and adds one result to the session: a card for each question. Decision tabs and sessions have their own **Decisions** section in the header, whose sidebar lists Drafts, Pinned, and **Recent decisions**, with search, pin, rename, delete, and export, as chats have. See [Sections](image-generation.md) in the image document.

Question types:

| Type | Asks | Criteria | Answer card |
| --- | --- | --- | --- |
| `noul` (Yes/No) | whether something holds | optional text for what counts as yes and as no | Yes or No, the probability of yes as a bar, confidence where the host gives one |
| `choice` | which of 1–255 named options | a name and an optional description for each | the chosen name, confidence, and every option's probability, highest first |
| `score` | a level from 0 up, of 1–10 levels | an ordered list of level descriptions | the score of the highest possible, the nearest level's description, confidence, and the distribution |
| `box` | where something is in one image | none | the image with the box drawn over it, the four edges as fractions, and confidence |

An answer may also be a refusal, be missing, or not fit its question; each has a card of its own that keeps what the host sent.

## Host behaviour

Checked against each host on 2026-11-24.

| Host | Endpoint | Images | `box` | Decision model list |
| --- | --- | --- | --- | --- |
| Ollama 0.40.18 (`d3`) | `/v1/systemone` | top-level `images`, raw base64. `assets` is ignored without an error and gives a wrong answer, so it is never sent | refused (400); not offered | list entries whose `capabilities` hold `decision`, and `vision` for images |
| Ubuntu Inference Manager 1.0.1 (`clef-flash-9b`, Canonical's llama.cpp build) | `/v1/systemone` | `images` as data URLs; raw base64 is a 400. `assets` is ignored without an error and gives a wrong answer, so it is never sent. A server started without `--mmproj` refuses images with a 501 | refused (400); not offered | the served list, matched to the catalogue entries whose `capabilities` hold `decision`, and `vision` for images. Every question needs `instructions` |
| LM Studio (`elephant-1-decision`) | `/v1/systemone` | `images` as data URLs; raw base64 is a 400 | not offered; untested | the native list, `type: "decision"` |
| OpenRouter | `/api/v1/systemone` | an `assets` map, each named by a placeholder in `state`; PNG or JPEG | answered by `typesafe/jev-1.14`; other models answer 400 in words | `GET /api/v1/models?output_modalities=decisions`; `architecture.input_modalities` says whether a model takes images |
| Vercel AI Gateway | `/typesafe/v1/systemone` | `assets`, and the header `TypeSafe-Danger-Zone-Images: true` with any image or box question; PNG or JPEG | answered by `typesafe-ai/jev-1.14.0`; other models answer 400 in words | `GET /v1/models` entries of `type: "evaluation"`; `tags` holds `vision` |

- Ollama takes at most 64 questions. The others set no limit that is known.
- `noul` answers carry no `confidence` on Ollama and LM Studio. A box answer's `confidence` may be null.
- Cost is read from `usage.cost` (OpenRouter) or `provider_metadata.gateway.cost` (Vercel).
- Errors arrive in five shapes: `{"error": "text"}`, `{"error": {"message": …}}`, `{"message": …, "error_type": …}`, `{"detail": …}`, and another server's error as JSON text inside `error.message`. All are read to their words.
- Jev takes images whose sides are each 256–1568 pixels and that hold at least 78,400 pixels in all: 256×256 is refused and 320×320 is taken. It reads PNG and JPEG, and does not apply EXIF orientation. Other models have other limits.
- Ollama Cloud and the generic OpenAI-compatible type offer no decision models. A host that offers none stays listed in the tab and says so.

## What was built

### Phase 1: the core module

`src/decision.py`, with no GTK and no network.

- Records `Question`, `Answer`, and `Result`. An answer's type is its question's, or `refusal`, `missing`, or `invalid`.
- `parse_questions` takes JSON text, an object, or records, and names the question at fault: names unique and not blank, a known type, `true` and `false` alone as `noul` criteria, 1–255 options, 1–10 levels, no criteria on a box.
- `questions_object` is the canonical JSON: what is exported and what is sent.
- `check_request(questions, images, capabilities)` returns the reason a host and model cannot be sent a request, or `''`: no decision models, more questions than the limit, images or boxes the model does not take, a box question without exactly one image.
- `parse_result` matches answers to questions by name. A number that is not finite or lies outside its range makes the answer `invalid`; fields this version does not know are kept in `extra`.
- `box_rect(box, image_w, image_h, width, height)` is where a box lies in a widget that shows its image whole and centred.

### Phase 2: providers

- `Capabilities` gained `decisions`, `decision_images`, `decision_boxes`, and `decision_question_limit`. `Provider.decision_capabilities(details)` takes images and boxes away from a model that says it does not see images.
- `Provider.decide(model, state, questions, images, keep_alive, timeout, cancellable)` and `list_decision_models` on Ollama, LM Studio, OpenRouter, and Vercel; unavailable elsewhere.
- `src/providers/systemone.py` holds what they share: `flat_body` for images in a list, `assets_body` for images as assets named in the state, `explain` for an error inside another server's error, and `checked` for an answer that can be read.
- `transport.error_detail` reads an error from `error`, `message`, or `detail`.
- `ModelCatalog.request_decision_models` shares and caches the list as the chat list is.
- A model whose listed capabilities lack `completion` and hold `embedding` or `decision` is left out of every chat, comparison, and model conversation picker. Ollama's decision models appeared there before.

### Phase 3: persistence

- A session is a `chats` row of kind `decision`. Each run is one `messages` row, holding the state and its images, and one `decision_runs` row, so search, pin, rename, delete, image storage, and the cleanup of empty chats work unchanged.
- Migration 14 creates `decision_runs(id, session_id, position, state_mode, questions, target, status, result, error, created_at, finished_at)`. `id` is the message's `uid`, and both foreign keys cascade.
- `chats.options` holds the questions and target of the latest run, for the next one.
- `create_decision_run` saves a run as `running` before it is sent and consumes the draft it came from; `finish_decision_run` saves how it ended. A run left `running` reads as interrupted after a restart.
- Drafts use the mode `decision`: state text, images, and the questions, state mode, host, and model.
- Markdown and JSON export have a decision branch: a heading for each run, its state and images, its questions, a table of answers, and what the run used.

### Phase 4: the tab

- `src/decision_run.py`: `prepare` resolves and checks a request, and `DecisionController` runs one at a time. A run is saved, sent on an inference worker inside `services.models.using`, and saved again. It has no widgets.
- `src/widgets/decision_view.py`: `DecisionTab`, which the window treats as it does a comparison tab.
- `src/widgets/decision_form.py`: `QuestionForm`, rows of name, type, instructions, and an editor for the type's criteria, with add, duplicate, reorder, and remove; **Edit as JSON…** with import and export. A value that is not text is shown as compact JSON and kept until it is edited.
- `src/widgets/decision_answers.py`: `RunView` and one card function for each answer type in `CARDS`.
- `TargetPicker(decisions=True)` lists a host's decision models. The summary beside the selector says whether the selected one takes images.
- Whatever a host or model cannot do holds **Run** back with the reason from `check_request`. Nothing is dropped from a request.
- The window's action `win.new_decision`, the menu entry, the shortcut, the sidebar group and its icon.

### Phase 5: images and boxes

**Attaching images**

- The tab's attach row, preview, and paste handling are `ChatInput`'s. `ChatInput.set_image_support(supported, refusal)` lets a view whose model is chosen in another widget allow or refuse attachments; the tab calls it from `DecisionTab._show_capabilities` whenever the host, model, or what is known of the model changes.
- With a model that takes no images the attach button is disabled and its tooltip is the reason from `check_request`. Images already attached stay in view, and **Run** is held back with the same reason until they are removed or another model is chosen.
- The attach row and the preview sit below the state, in `DecisionTab.attachments`, so they stay when the state is written as JSON.
- Images are part of the draft, and of each run. After a run the editor keeps the state and the images that run was sent; **Discard Draft** returns to them.
- `RunView` shows a run's images as thumbnails of at most 80 pixels under its state.

**Formats**

- `Capabilities.decision_image_formats` names the formats a host's decisions take: `('png', 'jpeg')` for OpenRouter and Vercel, from `systemone.ASSET_FORMATS`, and empty for a host that reads whatever it is sent. No view asks which provider a host is.
- `prepare` puts the formats on the `DecisionRequest`. For a host that names any, `DecisionController.start` calls its `convert(images, formats)` on a control worker before the run is saved, so the run stores what was sent. A run stopped meanwhile is neither saved nor sent.
- The controller is given `decision_images.in_formats` by the tab, because reading an image needs GDK and the controller imports none. It leaves PNG and JPEG untouched and makes anything else PNG through `Gdk.Texture.save_to_png_bytes`: WebP, the first frame of a GIF, and whatever else the installed loaders read.
- An image that cannot be read is sent as it is, and `systemone.assets_body` refuses it with "Images sent to this server must be PNG or JPEG." The run is saved as failed with that message.
- EXIF orientation is not applied, here or in chats. Jev does not apply it either, so a box is drawn where the model found it in the stored pixels.

**Box questions**

- `QuestionForm.offer_boxes` adds Box to every question's type list when the selected model's `decision_boxes` is set. A question that already is one keeps its type with any model, and **Run** is held back with "This model cannot answer box questions." A box row has instructions and no criteria.
- `BoxPicture` is an overlay of a `Gtk.Picture` and a drawing area. The area draws the rectangle `box_rect` gives for the size it has, as a pale halo 6 pixels wide under a 3 pixel line in the accent colour, so one of the two shows on any image in either theme. The picture's alternative text is the line of edges shown below it.
- `BoxPicture` measures itself: the image's own size up to 480 pixels on its longer side, and for a narrower width exactly the height that keeps the image's shape. `Gtk.Picture` could not be left to do this: one that may shrink asks for no height, and the tab's scrolled page allocates the least asked for; one that may not would stop a narrow window from shrinking.
- A run without an image, or whose image cannot be read, shows the edges as numbers alone.

**Reading images for display** (`src/widgets/decision_images.py`)

- `load(image, done, submit)` reads an image on a control worker and hands over a `Seen`: a texture reduced to 960 pixels on its longer side, and the size the image was sent at. The last 16 are kept by a digest of their data, and an image wanted twice at once is read once, so a session of many runs about one image reads it once.
- Nothing is decoded on the main thread for a run view.

**Advice on size**

- With a box question, an attached image under 256 pixels or over 1568 pixels on a side shows "Some models need images between 256 and 1568 pixels on each side." under the attach row. It blocks nothing and nothing is resized: the limits are Jev's, and a model's own refusal is shown as the run's error.
- The advice does not cover Jev's least total of 78,400 pixels. A 256×256 image gets no advice and is refused by the model.

## Records and schema

- Schema 14 adds `decision_runs`. No existing table changes, and no existing conversation is touched.
- `DecisionSettings(target, questions, state_mode)` in `src/records.py` is what a run asks; a draft stores the same.
- A run as views receive it: `id`, `session_id`, `position`, `state`, `state_mode`, `images` (base64), `questions`, `target`, `status` (`running`, `done`, `failed`, `cancelled`, or `interrupted`), `result` (the host's answer as it came), and `error`.

## Known limitations

- **LM Studio images and boxes are untested.** Its only decision model, `elephant-1-decision`, reports a vision adapter, but a request with an image times out in LM Studio's engine. Images are allowed there on the model's own word; box questions are not offered.
- **Two questions with one name in a draft.** The form shows the error, but the draft keeps one of them, the later.
- **Question instructions are not searchable.** Search covers a session's title and the state of each run.
- **No audio, video, or file input, and no multipart upload.** Images go as base64 in the request.
- **TypeSafe's own API is not a host type.** A host with no chat models would be empty in every other picker.
- **OpenRouter's `/api/alpha/decisions` and Vercel's `/v1/decisions`** request shapes are not used.
- **Formats other than PNG and JPEG depend on the image loaders installed.** GTK reads PNG, JPEG, and TIFF itself and hands the rest to gdk-pixbuf. The file chooser offers PNG and JPEG; other formats arrive as pasted files.
- **The Run button stays enabled while a pasted image is being read.** Pressing it does nothing until the image is attached.

## Tests

- `tests/test_decision.py`: questions, requests, answers, `box_rect`, and the size advice.
- `tests/test_decision_providers.py`: each host type against a loopback server with recorded answers and errors in `tests/fixtures/systemone_*.json`.
- `tests/test_decision_store.py`: the upgrade from 13, cascades, interruption, search, cleanup, and export.
- `tests/test_decision_run.py`: the controller without widgets, including conversion before a run is saved.
- `tests/test_decision_view.py`: the form, gating, attachments, drafts, runs and their cards, the box overlay's geometry, and reopening.

The headless suite decodes PNG only: gdk-pixbuf's loaders start a sandboxed process that `flatpak build` cannot. The conversion test supplies the textures that reading a WebP and a GIF would give.

## Live verification

On each host: a run with `noul`, `choice`, and `score` questions; a second run in the same session; **Stop**; a model that does not exist; reopening after a restart; and that no decision model is listed in a chat, comparison, or model conversation picker.

- Ollama `d3`: an image answered correctly. A box question, and a 65th question, held back before sending.
- LM Studio `elephant-1-decision`: listed in the Decision tab only.
- OpenRouter `typesafe/jev-1.14`, and a `:free` decision model: the cost shown, an error from the upstream server in its own words, and the box drawn over a 320 pixel image.
- Vercel `openai/gpt-6-luna-decisions` with an image; a box on `typesafe-ai/jev-1.14.0`; the images header sent only with an image or a box question; a wrong key refused in clear words.
- For Phase 5 in the running application: a WebP or GIF pasted as a file and sent through OpenRouter or Vercel; the box over a photograph in the light and the dark theme, and in a narrow window; a reopened session's thumbnails and box; the size advice for an image of 200 pixels.
