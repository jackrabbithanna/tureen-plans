# Multimodal embeddings in Knowledge collections

Implemented on the branch `multimodal-embeddings` (2026-11-25). This first pass covers **images**. Audio and video come later.

## Why

Knowledge (RAG) used to be text-only from end to end. Multimodal embedders such as [EmbeddingGemma 2](https://huggingface.co/google/embeddinggemma-2) map text, images, video and audio into one 768-dimensional space. A text question can then find a photo, a diagram or a screenshot in a collection.

## Decisions

| Question | Decision |
| --- | --- |
| Modalities in this pass | Images only. Audio and video need local decoding (GStreamer: 16 kHz mono segments, frame sampling) and are deferred. |
| What a chat model gets for an image hit | A text label `[S{n}] Image: {title}` plus the caption, always. The image itself is attached to the last user turn **only when the chat model supports vision**. |
| Captions | Optional and written by hand at import, editable later. The caption is **not embedded**; the vector is the image alone. Editing it never invalidates vectors. |
| Queries | Stay text-only. Search by image is deferred. |

## What the servers accept (researched 2026-11-25)

| Host type | Image input to embeddings | Wire format |
| --- | --- | --- |
| Ollama | Yes, since [ollama#18820](https://github.com/ollama/ollama/pull/18820) (merged 2026-10-06; the official API docs still show only text). Needs an Ollama newer than 0.13.0. Video is not accepted. | `input: ["text", {"image": "<base64>"}]`; the model reports `vision` in `/api/show` capabilities |
| OpenRouter | Yes, for the models whose `architecture.input_modalities` holds `image` on `/api/v1/embeddings/models` (for example `nvidia/nemotron-3.5-embed-1b:free`, `google/gemini-embedding-2`) | `input: [{"content": [{"type": "image_url", "image_url": {"url": "data:image/png;base64,…"}}]}]` |
| OpenAI-compatible server (llama-server) | Yes, upstream llama.cpp accepts typed content parts. The server does not say which models see images, so a build is attempted. | Same as OpenRouter |
| LM Studio | No. `/v1/embeddings` rejects non-string input ([lmstudio-bug-tracker#2486](https://github.com/lmstudio-ai/lmstudio-bug-tracker/issues/2486), open) | — |
| Vercel AI Gateway, OpenAI | Not documented, so off | — |

EmbeddingGemma 2 notes from the model card:
- The `title: none | text: ` / `task: search result | query: ` prefixes apply to text only, so **images are sent without the document prefix**.
- Images cost about 280 tokens each by default.
- Matryoshka dimensions are 768, 512, 256 and 128. The card warns that 128 hurts multimodal quality.
- The existing `embeddinggemma` preset already matches `embeddinggemma2` and `embeddinggemma-2` by name.

## Design

### Providers (`src/providers/`)
- `Capabilities.image_embeddings` is a new flag. It is on for Ollama (not Ollama Cloud), the OpenAI-compatible server and OpenRouter. LM Studio, Vercel and OpenAI define their own capabilities without it.
- `base.embedding_inputs()` validates a mix of nonempty strings and `{'image': base64}` items. `embedding_texts()` remains the text-only check, so a provider without the flag refuses images with a `ProviderError`.
- `Provider.embeds_images(model)` returns True, False, or None when the server does not say:
  - The base version reads `vision` from the `list_embedding_models` entry.
  - Ollama overrides it to ask `/api/show` for that one model.
  - The base `list_embedding_models` now keeps each model's `capabilities` list.
- `ollama.embed()` sends image items unchanged. `openai.embed()` turns them into `image_url` content parts through the existing `image_url()` helper.
- `openrouter.describe_embedding()` and `list_embedding_models()` add `vision` for embedders that take images.

### Storage (schema version 16)
```sql
ALTER TABLE knowledge_documents ADD COLUMN media_type TEXT;   -- NULL = text document
CREATE TABLE knowledge_media (document_id TEXT PRIMARY KEY REFERENCES knowledge_documents(id) ON DELETE CASCADE,
    mime TEXT NOT NULL, data BLOB NOT NULL, width INTEGER NOT NULL, height INTEGER NOT NULL);
```

An image document is stored like this:
- `text` holds the caption, which may be empty.
- `content_hash` is the sha256 of the stored PNG, so re-importing the same image reuses the library document.
- `pages = []`.

New and changed storage code:
- `knowledge_store.insert_document()` writes the row and the media.
- New methods `knowledge_media()` and `set_document_caption()`.
- `document_page()` and `knowledge_documents()` also return `media_type`.
- `knowledge_chunk_page()` shows the whole caption for an image chunk.
- `search_knowledge()`: an image hit carries `media: {type, document_id}` and the **current** caption. The caption may have changed since the image was embedded. Blobs never go into the retrieval snapshot, which is saved with the chat message.

### Import and indexing (`src/knowledge.py`)
- `extract_document()` recognizes PNG, JPEG, GIF and WebP by their magic bytes and passes them to `extract_image()`.
- `extract_image()` decodes through `src/image_files.reduced_png()`. That function uses GTK's own loaders (`Gdk.Texture`) and `decision_images.reduced()`, scales the longer side down to 1024 px (`IMAGE_SIDE`) and stores PNG.
  - `knowledge.py` imports it only inside the function, so the module stays headless.
  - GdkPixbuf was tried first, but its sandboxed loader processes fail inside the build sandbox.
- `create_index()` hands image documents to `_index_image()`, which handles the whole build:
  - It produces one chunk (ordinal 0).
  - It embeds `[{'image': b64}]` with no prefix.
  - It checks the model digest before and after.
  - It refuses with "This embedding model does not accept images…" when `embeds_images` is False.
  - Each document is its own build job, so only that image's build fails. The rest of the collection still builds.
- `KnowledgeService.hit_images(snapshot)` loads the PNGs of a retrieval's image hits, skipping any that were deleted.

### Chat use
- `augmented_messages(messages, snapshot, images=None)` labels image hits. Given `images`, it appends them after any images the user attached, and adds one sentence to the source instructions saying the attached images are the references, in passage order.
- `RequestState` gains `image_support` and `reference_images`, set by `chat_controller.send` from the chat input's vision check.
- `session.retrieved_images(state)` attaches images only when `image_support is True`. Continuations replay the same snapshot and reload the same images.
- Comparisons build two message sets and send the one with images only to targets whose details report `vision`.

### UI
- **Add Files:**
  - The file chooser accepts PNG, JPEG, GIF and WebP.
  - The preview shows the picture.
  - The content box becomes an editable "Description (optional)" field.
- **Library document view:**
  - Shows the image, its size and its caption.
  - "Edit Description" replaces "Preview Text".
- **Sources (chat, comparison, Test Search):**
  - An image hit shows a thumbnail, read on a worker.
  - If the image has been deleted, it says the image is no longer in the library.
- **Embedding model picker:** says "This model also embeds images." when the selected model reports vision.
- **Translations:** the 17 new strings are translated in all 14 catalogs, and the 3 replaced strings are removed.

## Files touched
`src/providers/{base,ollama,openai,openrouter}.py`, `src/knowledge.py`, `src/image_files.py` (new), `src/meson.build`, `src/knowledge_store.py`, `src/web_store.py`, `src/database.py`, `src/library_repository.py`, `src/session.py`, `src/chat_controller.py`, `src/comparison.py`, `src/tab.py`, `src/widgets/{knowledge_import,knowledge_view,knowledge_common,source_views,comparison_view}.py`, `po/*`, and the new test file `tests/test_knowledge_images.py`. Schema-version assertions in existing tests were updated from 15 to 16.

## Results

**Test suite:** the full suite ran with `flatpak build _flatpak` on a Broadway display. 823 tests ran, 3 were skipped, and 3 failed. The 3 failures are the layout tests that always time out on Broadway (`test_model_conversation…test_layout_resizes…` and the two `test_response_layout` tests). Every other test passes, including `test_i18n` and `test_architecture`.

**New tests** in `tests/test_knowledge_images.py` (11 tests):
- Wire formats: Ollama sends `{"image": …}` items, and the OpenAI-compatible server sends `image_url` parts.
- LM Studio, Vercel and OpenAI refuse images.
- OpenRouter sets `vision` from `input_modalities`.
- Ollama asks `/api/show` whether a model sees images.
- Extraction recognizes image types, scales down to 1024 px, and refuses broken files.
- Storage: deduplication by image hash, caption editing, a text document cannot take a caption, and media is deleted with the document.
- Indexing: an image is one chunk with no text prefix, and a text query finds it with the current caption. `hit_images` loads the PNG.
- A non-vision embedder fails only that image's build.
- `augmented_messages` labels image hits and appends images after the user's own.
- `retrieved_images` attaches images only when `image_support is True`.

**Fixed along the way:**
- **Real bug:** `web_store.save_web_document` inserted into `knowledge_documents` without a column list, so the new column broke URL imports. It now names its columns.
- **Headless rule:** `knowledge.py` first imported Gdk and a widgets module, which the architecture rule forbids. Decoding moved to `src/image_files.py`.
- **Updated tests:**
  - Legacy-schema fixtures: `tests/legacy_schema.remove_media()`, called from `remove_workspace()` and the version-11 test.
  - Schema-version and backup-name assertions: 15 → 16.
  - Tests that list capability flags or embedding-model entries exactly (`test_openai`, `test_openrouter`, `test_model_capabilities`): they now include `image_embeddings`, the kept `capabilities` lists, and `vision` for OpenRouter's image embedders.

**Not yet checked by hand:** no real multimodal embedder has been run end to end. The local Ollama is 0.13.0, which predates image input. To try it:
1. Upgrade Ollama past the #18820 release, then run `ollama pull embeddinggemma-2:440m`. The 440m and 740m tags take images.
2. Build a collection with photos and a text document.
3. Ask a question with a vision chat model, then with a non-vision one. The vision model should receive the image; the other should get only the label and caption.
4. Repeat the build with OpenRouter's `nvidia/nemotron-3.5-embed-1b:free`.

## Later passes
- **Audio:** Ollama accepts `{"audio": base64}`. Audio needs 16 kHz mono and segments of at most about 5 minutes, decoded with GStreamer.
- **Video:** no server accepts it yet, so it would be sampled into frames plus audio segments.
- Search by image, automatic captions from a vision chat model, and LM Studio once its issue is fixed.
