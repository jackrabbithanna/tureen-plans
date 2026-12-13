Two changes to Tureen's agent loop, in /home/jackrabbithanna/Projects/tureen, on the current branch. Do not commit; I commit between pieces.

## What happened (the case to handle)

An agent run (model `qwen/qwen3.5-9b` on OpenRouter, thinking on) wrote a file in turn 1. In turn 2 the model put its next tool calls as Qwen's own XML text (`<tool_call><function=shell>…`) inside its *reasoning* stream. It then looped, writing made-up `git add`/`commit`/`log` calls, until the host stopped it at the 4096-token output cap (`done_reason: "length"`). The reply had reasoning, no text and no real calls. The run then ended as **TASK_STATE_COMPLETED, outcome success, with an empty answer**, and nothing told the user why. To the user it looked stuck. The stored events are in ~/.local/share/tureen/tureen.db, session `b7f41281-f444-4f10-8d75-4e9697271ea8`, sequences 17–25. Open it read-only (`file:…?mode=ro`); the daemon is live.

Why it ends silently:
- `said_nothing` in `src/chat_run.py:1199` sets `reasoned` to false when `done_reason == 'length'`, so a reply that is only reasoning and was cut off is never asked again.
- In `src/agent/loop.py` around 1109–1131, `empty` is false because the reply has a thought, and `cut` is 0 because there are no real calls. No nudge, no CUT mark and no failure applies, so the reply falls through to `_Answer(reply.text)` with `''`, and the run closes as a success.
- The case "cut off while writing a call" already has its own path: the `CUT_OFF` note to the model, retried once, then failing with words. "Only reasoning, then cut off" has neither.

## Change 1: a reply that is only reasoning and was cut off at its length must not end as an empty success

My recommendation (check it against the code and docs before you build it):
- Treat it like the cut-call case. Ask once more with a note to the model, a new constant next to `CUT_OFF` and `NUDGE`, saying roughly: its last reply ran out of room while it was still reasoning and gave no answer or call; reason briefly, then answer or call a tool; tool calls go in the tool-call channel, never written as text in its reasoning. Give it its own `AGAIN` mark so a second identical cut-off fails the run.
- If it happens again, fail the run with a message in words that names the cause and the remedy, for example: "The model's reply was cut off at its length limit while it was still reasoning, even when told so. Raise Maximum reply length, or turn thinking off for this model." The fail code should be `'length'`, as for `cut`.
- Do the same in the chat kind, which uses `said_nothing` at `src/chat_run.py:1541`. There, a turn that is only reasoning and cut off should end as failed with words, not as an empty completed turn. Decide whether a retry fits a chat. I lean to failing with words, since a chat has no loop.
- Optional, judge whether it is worth it: when the reasoning holds a literal `<tool_call>` or `<function=` block, the failure or note can say that the model wrote calls as text, which Tureen does not run. Do not parse and run calls found in reasoning.
- Check that the window shows the failure (agent view and chat view): the run must read as ended with the reason, not as working.

## Change 2: the output cap is worked out per model by default; a flat value only where nothing is known

Today `agent.max_output_tokens` (`src/settings_registry.py:38`, default `DEFAULT_MAX_OUTPUT = 4096`) is sent as `num_predict` for every model by `_sending` in `src/agent/loop.py:750`. One number can't suit both a 0.8B local model at a 4096 context and a thinking model with a 256K context. Reasoning tokens count against the cap, so 4096 starves thinking models.

What the model's details already hold:
- `max_completion_tokens`: OpenRouter (`src/providers/openrouter.py:50`, from `top_provider`), Vercel (`src/providers/vercel.py:80`, from `max_tokens`) and the OpenAI platform (`src/providers/openai_platform.py:137`) set it. Ollama, LM Studio and llama.cpp-style hosts don't.
- The context: `src/agent/context.py` `window(details, options, per_request, loaded)` gives what the model is loaded with and the most it takes. For local hosts this is the only limit known.

What to build:
- **Setting meaning:**
  - empty / null, the new default: automatic, worked out per model;
  - 0: send no cap, leave it to the host, as today;
  - a positive number: the user's fixed cap.

  Update the label and help text to match, and Preferences, which must show and let the user return to "automatic". Check that a stored 4096 equal to the old default is not something you need to migrate (the user never stored one; defaults are not stored).
- **Automatic cap:**
  - the model's `max_completion_tokens` where its details give one;
  - never more than a share of the loaded context that still leaves room for the system prompt, tools and some history. Pick the share and justify it against `summary.keep` (`src/agent/summary.py:206`) and the context reservation. A model at a 4096 context must still work: think of the dev machine's llama-server models;
  - **a flat fallback only when neither is known.** Choose the value, for example 8192, and name it in a constant.
- **A fixed user cap** above the model's `max_completion_tokens` is limited to it, so the host doesn't refuse the request. Say so in the help text if that's how it behaves.
- **One function computes the cap,** pure and testable, in `src/agent/context.py` or next to it. `_sending`, the context estimate's `output_allowance`, and the summary cap (`summary.cap`, `src/agent/summary.py:198`, already limited to a quarter of the context) all use it, so every place agrees on the number. The `contextEstimate` metadata on each reply should show the cap actually used.
- Check where else `DEFAULT_MAX_OUTPUT` is read (`src/agent/loop.py:754` and `:1021`), and anything that resolves the setting expecting an int.
- Recipes and session overrides can still set a fixed cap. `docs/new-features/development/step-4.md:894` (item 25) has an open question on whether a recipe's cap should only tighten. Leave that question as it is, but note how "automatic" fits it.

Places that list this setting or its default by hand and must change with it:
- `tests/test_settings_store.py:171` (`'agent.max_output_tokens': (4096, {}, True, True)`).
- `tests/test_preferences.py:848` (resolves to `DEFAULT_MAX_OUTPUT`).
- `tests/test_settings_file.py` and `tests/test_settings_import.py`, which set it. Check that export and import handle null as "automatic".
- `docs/new-features/development/step-4.md:392` ("default 4096").
- `docs/new-features/decisions/settings-storage.md:124`.
- Any other place a grep for the old default turns up in docs/, data/ or tests/. Leave unrelated 4096s alone; there are many, such as read sizes and fixtures.

Tests for Change 2, as a table on the pure function: OpenRouter-style details with `max_completion_tokens` and a large context; the same with a `max_completion_tokens` larger than the context's share; a local model at a 4096 context with no `max_completion_tokens`; details with nothing known (flat fallback); a fixed user cap below and above the model's maximum; 0 (no cap sent). Add one loop-level test that the cap sent, the `output_allowance` and the summary cap agree.

## Rules
- New and changed user-visible strings (the setting's label and help, Preferences, the new failure messages) need translations in all 14 po files under po/, or test_i18n fails.
- Tests: add a test for each new path in the agent loop (cut-off reasoning nudged once, then failing with words), in the chat kind, and the Change 2 tests above. Run only the test files you touch, headless, as the repo's test setup does (`flatpak build _flatpak` with a Broadway display). The whole suite runs on GitHub Actions.
- Never use broad signals (`kill -1`, `pkill -f` patterns) while testing. Stop only processes you started, by PID.
- At the end, report what changed per file, the tests you ran with their results, and the decisions you made: the context share, the flat fallback value, and how Preferences shows "automatic".
