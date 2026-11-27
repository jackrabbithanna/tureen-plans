# D1 results: tool calling and exact-text edits on local models

Experiment for open question D1. Script `d1.py` (standard library only), fixtures in `fixtures/` (expected
results in `fixtures/expected/`), raw requests and replies in `raw-phase1.jsonl` (Ollama),
`raw-phase2.jsonl` (LM Studio), `raw-openrouter.jsonl` (OpenRouter, added at the user's request) ,
`raw-phase3.jsonl` (LM Studio again, with fuller instructions) and `raw-phase4.jsonl` (gemma-4-e2b on LM Studio,
both prompt versions).
`python3 d1.py report <file>` regenerates every table below from the raw file alone; `d1.py selftest`
checks the scorers. Full generated reports: `report-<phase>-all.txt`, `-default.txt` (temperature left
out) and `-t0.txt` (temperature 0), for `phase1`, `phase2`, `openrouter`, `phase3` and `phase4`.

## How it was run

- **Requests as Tureen sends them.** Ollama: `POST /api/chat`, streamed, `tools`, `think`, `format`,
  `options`. OpenAI-compatible: `POST /v1/chat/completions`, streamed with `stream_options.include_usage`,
  `tools`, `response_format` as `json_schema`, `reasoning_effort` (LM Studio) or `reasoning` plus
  `provider.require_parameters` (OpenRouter). Tool results go back as `tool_calling.result_messages` builds
  them (`role: tool`, `tool_name`; ids as `wire_messages` makes them on OpenAI-compatible servers).
- **Fixed settings.** Ollama `num_ctx` 32768 for every request; output capped at 16384 tokens
  (`num_predict` / `max_tokens`), and a reply that reaches it is its own outcome (`length`); 900 s timeout
  per request, also its own outcome. No prompt in phase 1 came near the context: the largest was about
  5,000 tokens, and the truncation check (prompt count against `num_ctx` and against a size estimate)
  flagged none. Ollama reports the full prompt count even when it reuses its cache, so the check is valid.
- **Trials.** 6 per cell: 5 at the server's default temperature (the option left out; both Ollama models
  default to 1.0) and 1 at temperature 0. Thinking on and off are separate conditions.
- **Part 1 tasks** (seven tools offered: ls, find, grep, read, write, edit, shell): t1 one obvious call;
  t2 pick grep out of seven; t3 find → read → answer, with canned results; t4a a question needing no tool;
  t4b answer after the last result; t5a a multi-line string with quotes and backslashes; t5b a list
  argument; t5c an optional field left out; t6 recovery after "no such file".
- **Part 3 tasks**: e1 one-line change (40-line file, tab-indented); e2 two changes in a tab-indented block;
  e3 a change inside a block repeated 15 times in a 400-line file; e4 insert a function full of quotes and
  backslashes into the 400-line file; e5 a YAML value whose short form (`pool: 10`) occurs three times;
  e6 a Markdown line ending in two spaces (a hard line break). Formats: **A** `edit(path, old_text,
  new_text)` tool call; **B** aider's SEARCH/REPLACE block in the reply; **C** the whole file back;
  **E** Codex's `apply_patch` grammar as a tool call. A, B and E get up to four replies: each edit is
  applied, and the model is told "Applied." or why not (as Tureen would), so a failure can be corrected.
  C gets one reply. "Correct" means the file is byte for byte the expected file.
- **The ladder** (A, B, E): exact → trailing whitespace ignored → blank lines at the ends ignored →
  uniform indentation shift; the first rung with exactly one match wins, more than one match is
  "ambiguous" and stops. Exact is a substring match for A (Tureen's "appears exactly once") and whole lines
  for B and E. For E, as Codex does, the first match after the `@@` anchor is taken.

## Phase 1: Ollama 0.40.18 at 10.0.0.136

| Model | Size | Quantisation | Server's max context | `num_ctx` used |
|---|---|---|---|---|
| qwen3.5:9b | 9.7B | Q4_K_M | 262,144 | 32,768 |
| gemma4:12b | 11.9B | Q4_K_M | 262,144 | 32,768 |

Both report the `tools` and `thinking` capabilities, so each was run with thinking off and on: four
conditions, 396 conversations per model, plus the part 2 fallbacks. Replies took a median of 1–5 s; the
server was not the bottleneck.

**How far to trust the numbers.** Each task cell is 6 trials, which is too few to tell 5/6 from 6/6 apart
or to rank two cells that differ by one. The totals per condition (54 tool-calling conversations, 36 per
edit format) are good enough to separate "nearly always" from "about half" from "almost never", and no
finer. Temperature 0 is one trial per cell, so its column is only a check that nothing changes
dramatically; it doesn't.

### Part 1: native tool calling

Success by task (6 trials each). Strict: the right tool, valid arguments, the expected values.

| | t1 | t2 | t3 | t4a | t4b | t5a | t5b | t5c | t6 | Total |
|---|---|---|---|---|---|---|---|---|---|---|
| gemma4:12b, thinking off | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | **54/54** |
| gemma4:12b, thinking on | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | **54/54** |
| qwen3.5:9b, thinking off | 6/6 | 5/6 | 5/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | **52/54** |
| qwen3.5:9b, thinking on | 6/6 | 0/6 | 3/6 | 6/6 | 4/6 | 6/6 | 6/6 | 6/6 | 6/6 | **43/54** |

No reply in part 1 was invalid JSON, failed the schema, wrote a call as text, or called a tool it didn't
need. Every multi-line string with quotes and backslashes (t5a) came through with its quotes and
backslashes intact (2 of 24 lost only the final newline); no optional field
was filled with a null (t5c); every list argument (t5b) was right; every model recovered from "no such
file" (t6) with a different call rather than repeating the failed one.

**What the failures are:**

- **qwen3.5:9b looks before it searches.** All 7 of its t2 failures (and one t3 step) are a call to `ls`
  on the project before the search the prompt asked for. That's a reasonable move scored strictly; in a
  real loop it would cost one extra step, not the task.
- **qwen3.5:9b with thinking on loses answers into its reasoning.** In 5 replies (t3 and t4b) the final
  answer ("The staging server uses port 8443") is in the reasoning field and the content is empty. Tureen
  would show an empty reply. This is the only failure that would break a run.

### Part 2: the fallbacks

Run only where native success was under 80%: qwen3.5:9b with thinking on (43/54, 79.6%). Same tasks,
6 trials each.

| Fallback | Success | Failures |
|---|---|---|
| Native tools (for comparison) | 43/54 | 6 `ls` first, 5 answer in reasoning |
| A: one JSON action per turn through `format` | 47/54 | 5 wrong arguments (t5a, mostly a lost trailing newline or escaping), 2 wrong tool |
| B: calls described in the prompt, `<tool_call>` tag | 12/54 | 42 Ollama server errors |
| B: calls described in the prompt, neutral `<action>` tag | **53/54** | 1 wrong argument |

- **Both fallbacks beat native tools for this condition**, mainly because the answer must go in the
  content: no answer was lost into the reasoning, and the model didn't explore with `ls` first.
- **A fallback in plain text must not use the model's own tool markers.** Asked to wrap calls in
  `<tool_call>…</tool_call>`, which is Qwen's native tag, Ollama's parser intercepted the text although no
  tools were sent, failed to parse it and ended the request with an error (`EOF`). Only the questions
  that need no tool succeeded. With a neutral tag the same prompt scored 53/54.
- **Structured output costs some argument accuracy.** Writing t5a's content inside a JSON string
  constrained by a grammar lost the trailing newline or an escape in 4 of 6 trials.

### Part 3: edits

File exactly right at the end (6 tasks × 6 trials = 36 per cell), then after the first reply only:

| | A edit tool | B search/replace | C whole file | E apply_patch |
|---|---|---|---|---|
| qwen3.5:9b, thinking off | **35/36** (32 first) | 33/36 (31) | 27/36 (27) | 15/36 (14) |
| qwen3.5:9b, thinking on | **34/36** (27) | 30/36 (28) | **36/36** (36) | 9/36 (9) |
| gemma4:12b, thinking off | 21/36 (17) | 25/36 (25) | **36/36** (36) | 0/36 |
| gemma4:12b, thinking on | **29/36** (12) | 14/36 (14) | 27/36 (27) | 1/36 (0) |

By model, both thinking settings together (72 each):

| | A | B | C | E |
|---|---|---|---|---|
| qwen3.5:9b | **69/72** | 63/72 | 63/72 | 24/72 |
| gemma4:12b | 50/72 | 39/72 | **63/72** | 1/72 |

Per task, for each cell, see `report-phase1-all.txt`. The patterns that matter:

**A, the edit tool.** For qwen3.5:9b it's the best format. For gemma4:12b it's hurt by two things that are
not the model's skill at copying text:
- *Ollama drops gemma4's edit call.* On e3 (thinking off) every reply generated about 60 tokens and
  returned nothing: no content, no thinking, no call. Re-sent with thinking on, the reasoning came back
  but the call after it still vanished. The likeliest cause is that Ollama's built-in gemma4 parser fails
  on the call and drops it without an error. (Its qwen parser returns an error in the same situation: one
  qwen edit failed with "XML syntax error on line 130: unexpected EOF".)
- *Fixing an ambiguous match can delete lines.* gemma4:12b's first try on e5 is usually
  `old_text: "    pool: 10"`, which matches three times. Told so, it added the following lines to
  `old_text` (`timeout: 30`, `queue:`) but not to `new_text`; the edit then matched exactly and deleted
  two lines of the file. 5 of 6 e5 runs with thinking off ended this way. Nothing in the ladder can catch
  this; the edit applied as written.

**B, search/replace.** Usually right first time when it's right at all. Misses: trailing spaces dropped in
e6 (the result is right apart from whitespace, but the Markdown hard break is gone), placeholder paths
copied from the prompt's example (`path/to/large.py`), and, for gemma4:12b, replies that never arrive
(below).

**C, the whole file.** Nothing to match, so nothing to mismatch, and gemma4:12b with thinking off got all
36 right. But it's where unrequested changes show up: qwen3.5:9b (thinking off) also changed a print line
in e2 to show the minimum it had just added, and added a blank line in e4; gemma4:12b with thinking on
rewrote lines elsewhere in the 400-line file (a variable renamed, "invoices" changed to "rewards" in an
error message) in 7 of 34 replies. No reply dropped lines, and no reply was cut short by the output cap,
but the files are 40 and 400 lines; longer files were not tried.

**E, Codex's apply_patch.** Almost never works with these models. Both write unified-diff headers
(`@@ -4,7 +4,7 @@`) where the grammar wants a context line; gemma4:12b also leaves out `*** End Patch` in
52 of 72 first replies. Codex's own parser would refuse these too. qwen3.5:9b's patches that did apply
mostly applied exactly.

**Thinking.** It helps neither tool calling nor edits reliably. It helped qwen3.5:9b's whole-file edits
(27 → 36) and hurt gemma4:12b's search/replace and whole-file edits. With thinking off, gemma4:12b on
Ollama still sometimes "thinks": 11 replies ran to the 16,384-token cap and returned nothing at all, and
one of them, re-sent with thinking on, looped in its reasoning to the cap. With `think: false` Ollama
discards that text, so the user would wait about six minutes for an empty reply. With thinking on, 33
gemma4:12b edit replies hit the cap.

**Ladder rungs, first replies only** (later replies are dominated by models re-sending an edit that was
already applied, which then can't match):

| | exact | trailing whitespace | blank lines at ends | indentation shift | ambiguous | no match |
|---|---|---|---|---|---|---|
| A, qwen3.5:9b | 68 | 0 | 0 | 0 | 3 | 1 |
| A, gemma4:12b | 38 | 0 | 0 | 0 | 14 | 0 |
| B, qwen3.5:9b | 60 | 3 | 0 | 5 | 0 | 0 |
| B, gemma4:12b | 46 | 1 | 0 | 0 | 0 | 0 |
| E, qwen3.5:9b (hunks) | 29 | 5 | 0 | 0 | 0 | 6 |

Exact matching carries nearly everything. The tolerant rungs were used only in the line-based formats
(B and E), and only on two tasks:
- *Indentation shift*, 5 times, all qwen3.5:9b search/replace blocks for the tab-indented e2 whose
  indentation was off. Every one ended with the file exactly right, tabs intact.
- *Trailing whitespace*, 9 times (4 blocks, 5 patch hunks), all on e6, where the model left out the two
  trailing spaces. The match was right, but the replacement line came without them too, so the file lost
  its Markdown hard break: right apart from whitespace, not right. A tolerant match carries the model's
  replacement as written; it can't put back whitespace the model dropped.
- *Blank lines at the ends* were never needed.

For A the real failure is
ambiguity: a short `old_text` that occurs several times. With an error message saying so, both models
fixed it on the next reply in most cases, which is why A's end totals exceed its first-reply totals.

**Tabs.** The 40-line file is indented with tabs. Apart from the five e2 blocks above, which the
indentation rung repaired, the replies kept them, the whole-file replies included.

### Phase 1 conclusions

These are from two models at 9.7B and 11.9B, at Q4, on one server. The recommendation is in the
comparison section after phase 2.

- At this size native tool calling works: 96–100% of replies were well-formed calls to the right tool,
  except qwen3.5:9b with thinking on (80%), whose failures are an extra `ls` and answers left in the
  reasoning, not malformed calls.
- For edits, the exact-text edit tool (A) is the best format for one of the two models and second-best
  for the other, and its failures with gemma4:12b come partly from Ollama's parser, not the model.
- Codex's patch grammar is not usable at this size.
- Thinking is better left off for tool calling and edits on these models.

## OpenRouter: prism-ml/ternary-bonsai-2-27b

Added at the user's request after phase 1, with the user's key and the user's permission to pay for this
model (none other was used). The model is PrismML's Ternary Bonsai 2 27B: a 27B reasoning model derived
from Qwen3.8-27B, compressed to ternary weights, listed with a 262,144-token context. Requests went through
`/api/v1/chat/completions` with `provider.require_parameters: true` and thinking as Tureen's OpenRouter
provider sends it (`reasoning: {enabled: true}` / `{effort: "none"}`). Every one of the 811 replies came
from the same provider, Darkbloom. Same tasks, 6 trials per cell, 396 conversations. The default
temperature here is whatever the provider uses, since the field is left out; 0 was sent on the sixth
trial as elsewhere. The context is the provider's, so there is no `num_ctx` to set; no prompt was over
about 5,000 tokens, and the truncation check flagged none.

Cost **$0.237** for the whole run (OpenRouter's `usage.cost`, summed). Replies took a median of 3 s
(thinking off) and 3–6 s (thinking on); the run took 2.9 hours because the provider was slow at times and
a few requests were retried after rate limits. One request timed out at 900 s. Full reports:
`report-openrouter-{all,default,t0}.txt`.

### Part 1: native tool calling

| | t1 | t2 | t3 | t4a | t4b | t5a | t5b | t5c | t6 | Total |
|---|---|---|---|---|---|---|---|---|---|---|
| bonsai-2-27b, thinking off | 6/6 | 1/6 | 6/6 | 6/6 | 6/6 | 5/6 | 5/6 | 6/6 | 4/6 | **45/54** |
| bonsai-2-27b, thinking on | 6/6 | 0/6 | 6/6 | 6/6 | 6/6 | 4/6 | 6/6 | 6/6 | 6/6 | **46/54** |

Both conditions are above 80%, so part 2 was not run. The failures are nearly all one mistake:

- **A string where the schema wants a list.** grep's `paths` is an array; on t2 the model sent
  `"paths": "/srv/project"` in 11 of 12 replies (once `"[srv/project/src, /srv/project/tests]"` on t5b,
  once on t6). It chose the right tool every time. A strict validator rejects the call; wrapping a lone
  string into a one-item list when the schema says `array` would have made 13 of the 14 schema failures
  valid. (Whether the model fixes it when told the arguments were invalid was not tested: part 1 has no
  such turn.)
- **Escaping**, 2 of 12 t5a calls: `C:\Users` written with single backslashes (the same mistake as the
  3.7B model, far less often). One t5a call left out `path`.
- t6 with thinking off: one `shell` (`pwd && ls -la`) instead of `ls`.

### Part 3: edits

| | A edit tool | B search/replace | C whole file | E apply_patch |
|---|---|---|---|---|
| bonsai-2-27b, thinking off | **35/36** (29 first) | 35/36 (31) | **36/36** (36) | 19/36 (15) |
| bonsai-2-27b, thinking on | **36/36** (29) | 33/36 (30) | 33/36 (33) | 21/36 (12) |

- **A, B and C all work.** A: 71 of 72; its first-reply misses are ambiguous or unmatched `old_text` that
  the model fixed when told. 81 of 87 edit attempts matched exactly; one needed the indentation shift.
- **B's misses are whitespace**: the e6 hard break dropped (thinking on, 2), one timeout, one unchanged.
- **C made no structural damage**: no line dropped. With thinking on, 3 replies changed whitespace
  elsewhere in the file (counted as wrong).
- **E is still unreliable at 27B** (40/72). Unlike the smaller models, every one of its 120 patches ends
  with `*** End Patch`, and only 3 have unified-diff headers; the hunk lines are what's wrong: context
  lines without their leading space, or a `+` line for the new text with no `-` line for the old, so the
  old line would stay.
- **It inspects before editing**, although the file is in the message: in A and E it made 185 calls to
  `read`, `grep` and `shell` (mostly `cat -A` or `sed -n` to see whitespace; twice `sed -i` to make the
  edit itself, which Tureen would hold for approval). The harness answers a read of the target with the
  file and other calls with canned text, and these turns count against the four-reply budget, so some E
  conversations ran out of replies while still looking.
- **Thinking** made no difference worth stating: 45 vs 46 in part 1, 140 vs 143 of 144 edits (A–C).

## Phase 2: LM Studio at 10.0.0.136:1234

| Model | Size | Quantisation | Context loaded | Thinking |
|---|---|---|---|---|
| k2-horizon-3.7b | 5.1B (as LM Studio reports it; the name says 3.7B) | Q4_K_M | 67,584 tokens, 4 parallel slots | off and on (`reasoning_effort` none / medium) |

The user chose this model after phase 1. LM Studio lists it as `trained_for_tool_use: false`; it still
returns native tool calls, through LM Studio's own tool prompt. Tureen sets no context length, and LM
Studio loaded the model with 67,584 tokens on the first request (recorded in `lmstudio-models-at-load.json`);
the largest prompt was about 4,000 tokens, and the truncation check flagged none. Same tasks, same prompts,
6 trials per cell, 396 conversations plus the fallbacks. Replies took a median of under 1 s.

LM Studio's engine failed during one batch (e2, thinking on, then three e6 conversations): 15 requests ended
with "Engine protocol predict request failed: fetch failed" or "Model is unloaded". Those are the server's
failures, not the model's; the cells were run again (`--retry-errors`), and scoring uses the retries. The
failed records are still in `raw-phase2.jsonl`, marked by the retries that follow them.

### Part 1: native tool calling

| | t1 | t2 | t3 | t4a | t4b | t5a | t5b | t5c | t6 | Total |
|---|---|---|---|---|---|---|---|---|---|---|
| k2-horizon-3.7b, thinking off | 5/6 | 6/6 | 5/6 | 6/6 | 6/6 | 0/6 | 6/6 | 6/6 | 3/6 | **43/54** |
| k2-horizon-3.7b, thinking on | 6/6 | 6/6 | 5/6 | 6/6 | 6/6 | 1/6 | 6/6 | 6/6 | 5/6 | **47/54** |

Every call was well-formed JSON that fitted the schema. The failures are of two kinds:

- **Escaping inside JSON strings.** On t5a (write a Python file containing `\"world\"` and
  `C:\\Users`), 11 of 12 calls lost one level of escaping: the file it would write has `"world"` inside a
  double-quoted string, which is a syntax error. This is the problem aider measured for code inside JSON,
  and the only model here that showed it. The 9–12B models got it right every time.
- **Shell instead of the file tools.** With thinking off it ran `ls -R` or `find …` through `shell`
  (t1, t3's first step, and 3 of 6 t6 recoveries). The command would work, but every `shell` call needs
  approval in Tureen's design, where `ls` and `find` do not.

### Part 2: the fallbacks (thinking off, 43/54 = 79.6% native)

| | Success | What goes wrong |
|---|---|---|
| Native tools (for comparison) | **43/54** | escaping (t5a), `shell` |
| A: one JSON action per turn through `response_format` | 40/54 | 13 calls to `shell` where a file tool was wanted |
| B: calls in the prompt, `<tool_call>` tag | 17/54 | the model's own markup instead (`<ifm\|tool_call>`) or no call |
| B: calls in the prompt, neutral `<action>` tag | 19/54 | the same, plus `<function=ls\|path=…>` |

For this model the fallbacks are worse than native tools. Structured output fixes the escaping (t5a 6/6:
the grammar makes the string escaping right) but steers it to `shell` more often. In plain text it ignores
the requested format and writes its native tool-call markup, which only a parser for that model would read.
(Two tolerances are applied to every fallback reply, in every phase: an answer under `arguments.answer` in
JSON mode, and a call written as bare JSON without its tag in text mode. Without them JSON mode scored 23/54
here; phase 1 is unchanged by them.)

### Part 3: edits

| | A edit tool | B search/replace | C whole file | E apply_patch |
|---|---|---|---|---|
| k2-horizon-3.7b, thinking off | **36/36** (35 first) | 7/36 (1) | 27/36 (27) | 3/36 (3) |
| k2-horizon-3.7b, thinking on | **35/36** (34) | 16/36 (13) | 30/36 (30) | 6/36 (5) |

- **A is nearly perfect: 71 of 72.** 78 edit attempts matched exactly and one was ambiguous; no tolerant
  rung was ever needed. The one failure is the e5 lost-context mistake seen with gemma4:12b (context lines
  in `old_text`, not in `new_text`).
- **B mostly fails on form, not on matching.** The model copies the example path from the prompt
  (`path/to/file.py`), answers with the whole file instead of a block, or describes the change in prose.
  Ignoring the path (as Tureen could, with one file in play) raises B to 20/36 and 21/36: still poor.
- **C loses most of the 400-line file.** For e4 it often returns only the new function, and with thinking
  on it sometimes answers with its own tool-call markup asking to read the file (no tools were offered).
  Between them, those replies would have deleted 2,077 lines in all. Whole-file editing is dangerous at
  this size.
- **E fails as in phase 1**: no `*** End Patch` in 48 of 72 first replies, and unified-diff headers.

## Phase 3: the same model with fuller instructions (k2-horizon-3.7b, LM Studio)

Added at the user's request after phase 2: can better instructions make the 3.7B model usable, especially
for search/replace? Same server, model, tasks, trials and settings as phase 2, into `raw-phase3.jsonl`.
Only the prompts and error messages differ (`d1.py run --prompts v2`; v1, the default, is what phases 1–2
used, and their reports regenerate unchanged). Records carry `"prompts": "v2"`. Reports:
`report-phase3-{all,default,t0}.txt`; `python3 d1.py report raw-phase2.jsonl raw-phase3.jsonl` puts both
side by side.

**What v2 changes.** Everything in it is something Tureen could know or say:
- *Part 1 system prompt*: eight short rules:
  1. prefer ls/find/grep/read/write/edit to `shell`, which needs approval;
  2. one call at a time;
  3. an array parameter takes a list even for one item;
  4. how to escape backslashes and quotes in JSON strings (generic examples, not the task's text);
  5. file text ends with a newline;
  6. leave optional parameters out;
  7. don't repeat a failed call;
  8. put the answer in the reply, not only in the reasoning.
- *Edit prompts*:
  - The real path in place of `path/to/file.py`.
  - The file's line count, its indentation (tabs or spaces) and, where present, lines ending in two spaces.
  - Each format's rules as numbered steps.
  - For A and B: "lines left out of the replacement are deleted".
  - For B and C: "no tools are available".
  - For C: "every line, never a shortened file".
  - For E: the `-`/`+` pair for a changed line, and no line numbers after `@@`.
- *Error messages*:
  - A wrong path names the right one.
  - "Appears more than once" says to add the same lines to the replacement.
  - The patch errors explain the fix.
  - A search/replace reply with no block gets a reminder instead of ending the conversation (only while nothing has been applied).

The v2 prompts are about 300 tokens longer per request (median prompt 638 → 951 tokens in part 1).

| k2-horizon-3.7b | v1 thinking off | v2 thinking off | v1 thinking on | v2 thinking on |
|---|---|---|---|---|
| Part 1 native (of 54) | 43 | 44 | 47 | 48 |
| Part 2 JSON / `<tool_call>` / `<action>` (of 54) | 40 / 17 / 19 | 40 / 17 / 20 | – | – |
| A edit tool, end (first reply), of 36 | 36 (35) | 36 (36) | 35 (34) | 34 (33) |
| **B search/replace** | 7 (1) | **30 (32)** | 16 (13) | **32 (32)** |
| C whole file | 27 | 29 | 30 | 31 |
| C: lines dropped / replies changing other lines | 1,199 / 4 | 0 / 2 | 878 / 6 | 4 / 2 |
| E apply_patch | 3 (3) | 2 (2) | 6 (5) | 4 (4) |

**Search/replace became usable: 14/72 right first time with v1, 64/72 with v2.**
- The gain comes from the prompt alone. Only one conversation started with a reply that had no block, and the reminder didn't rescue it: all four replies had no block.
- With the real path in the example, the model wrote the path correctly.
- With "no whole file, no explanation" and the markers spelled out as required, it wrote blocks instead of fragments, whole files or prose.
- The 8 first-reply misses:
  - e2: three. Twice it made only one of the two changes; once its block didn't match.
  - e6: two, where it dropped the trailing spaces.
  - e3: two. One reply had no block; one block didn't match.
  - e5: one block that didn't match, fixed on the next reply.
- The *end* results (62) are lower than the first replies (64). After "Applied. … do not make it again", k2 sometimes sent more blocks anyway:
  - in one e5 conversation it sent the reverse block and undid its own correct change;
  - in two e6 conversations further blocks broke the file.
- So for B the loop should end once the blocks apply, rather than invite another reply.

**Whole file stopped deleting.** v1 would have dropped 2,077 lines. v2 dropped 4, in one reply. Stating the
line count and "never only the part that changes" was enough. The remaining C misses are mostly the model's
reading of the task: in e2 it put the new `"min"` entry after `"max"` instead of after `"mean"` in 5 of 6
replies with thinking off, in both v1 and v2.

**What instructions did not fix:**
- *Escaping (t5a): 0/6 and 0/6, as in v1.* Every call still loses one level of escaping in `\"world\"` and `C:\\Users`, and it drops the final newline, despite a rule with examples. The one thing that did fix this in phase 2 was structured output (JSON mode, 6/6), where the server's grammar does the escaping. Either it's beyond this model, or it needs the grammar.
- *`shell` instead of `ls`*: t6 with thinking off is still 3/6, with `ls -la` through `shell`. Part 2 with JSON still chose `shell` 13 times.
- *The fallbacks*: the same scores as v1. In plain text the model still writes its own `<ifm|tool_call>` markup.
- *apply_patch: worse, not better.*
  - `*** End Patch` is still missing in 28 of 72 first replies.
  - Shown a patch in the prompt, the model more often wrote the patch as text in its reply instead of calling the tool (20 conversations). Applied from the text, only 1 of those 20 would have been right.
  - With thinking on, 9 replies ran to the output cap.

**Thinking** made no difference to the v1/v2 comparison above. With thinking on, v2 had more replies that
reached the output cap: 11 in part 3, against 5 with v1.

**What this means.** The numbers are small: one model, and 6 trials per cell. But the B change is large
enough to trust: 23/72 → 62/72 at the end, 14 → 64 on the first reply. The C change is too: 2,077 lines dropped → 4. For a small model, how the
format is explained matters as much as which format is used.
- A needed no help: its tool schema already says what goes where.
- B and C needed the instructions.
- E and the escaping of code inside JSON strings didn't respond to instructions.

## Phase 4: gemma-4-e2b on LM Studio, with both prompt versions

| Model | Size | Quantisation | Context loaded | Thinking |
|---|---|---|---|---|
| google/gemma-4-e2b | 4.6B (as LM Studio reports it) | Q4_K_M | 32,768 tokens (set by hand; see below), 4 parallel slots | off and on (`reasoning_effort` none / medium) |

Added by the user after phase 3. LM Studio lists it as trained for tool use, with vision and a thinking switch.
k2-horizon-3.7b was unloaded first (LM Studio's `POST /api/v1/models/unload`; nothing deleted), so only one
model was loaded at a time. Each part was run twice, once with the original prompts (v1, comparable with
phases 1–2 and OpenRouter) and once with the fuller ones (v2, as in phase 3), with thinking off and on and
6 trials per cell. That is 792 conversations, plus 648 for the fallbacks. All went into `raw-phase4.jsonl`,
with reports in `report-phase4-{all,default,t0}.txt`. The run was stopped once when this computer ran short
of memory, and resumed from the saved records; no conversation was lost or repeated. No server errors.

**Context: LM Studio gave this model 8,192 tokens unless told otherwise.** Tureen sends no context length,
and the first (pilot) request loaded the model at 8,192. The largest prompts here are about 4,500 tokens,
and a whole-file reply for the 400-line file is about as long again, so some tasks would not have fitted.
For the run, the model was unloaded and loaded again with `context_length: 32768` (as every Ollama run
used), recorded in `lmstudio-models-at-load-e2b.json` and checked again at the end. k2-horizon-3.7b had
loaded at 67,584 by itself; the default depends on the model. *For Tureen:* with LM Studio, the context
a model gets is whatever LM Studio picks, unless Tureen sets it at load time.

| gemma-4-e2b | v1 thinking off | v2 thinking off | v1 thinking on | v2 thinking on |
|---|---|---|---|---|
| Part 1 native (of 54) | 42 | 42 | 42 | 39 |
| Part 2 JSON / `<tool_call>` / `<action>` (of 54) | 36 / 24 / 34 | 37 / 32 / 35 | 41 / 31 / 30 | 45 / 31 / 36 |
| A edit tool, end (first reply), of 36 | 12 (12) | 8 (8) | 21 (20) | 20 (18) |
| B search/replace | 0 (0) | **30 (24)** | 26 (23) | **35 (24)** |
| C whole file | 24 | 25 | 31 | 34 |
| C: lines dropped | 558 | 0 | 148 | 0 |
| E apply_patch | 0 | 0 | 0 | 0 |

### Tool calling

Every condition is under 80% (72–78%). The misses are judgement, not form: every call was well-formed
and fitted its schema.
- **t2, 1 of 24: the wrong search.** Asked to "search the file contents" for `parse_config`, it used
  `find` (file names, `*parse_config*` or `*.py`) with thinking off, and `ls` with thinking on.
- **t6, thinking off, 0 of 12: it gives up.** After "no such file", it apologises and asks the user
  ("I was unable to read the file …") instead of looking with `find` or `ls`. That is a reasonable answer
  in a chat, but not what an agent should do. With thinking on it looked in 7 of 12.
- **t3 with thinking on: extra exploration.** It ran `ls` before `find`, which the strict score counts as
  a miss; it reached the right answer every time.
- **Escaping was right.** t5a 24 of 24 natively, where k2-horizon-3.7b got 1 of 24. This gemma escapes code
  inside JSON correctly.
- **v2 didn't help** (42/42 off, 42/39 on). The prompt says "if a tool returns an error … look for the
  file with find or ls", and the model still gave up on t6.

**The fallbacks didn't help either.** JSON through `response_format` beat native only with thinking on
(41 and 45 against 42 and 39), and it broke t5a: JSON mode got 0, 2, 0 and 6 of 6 on it across the four conditions.
That is the opposite of k2, where the server's grammar fixed the escaping. The text fallbacks did no better than JSON.

### Edits

- **A, the edit tool, was poor: 33 of 72 with v1 and 28 with v2.**
  - *It can't resolve an ambiguous match.* On e3 and e5, where the obvious `old_text` occurs several times, it got 0 of 24 right. Told the text appears more than once, it sent the same `old_text` again, gave up ("I was unable to make the change …"), or claimed success it hadn't had ("I have updated the message"). Once it rewrote the whole file with `write`. Of its 212 edit attempts in part 3, 110 were ambiguous.
  - *It makes one of two changes.* On e2 it added the `"min"` line but not the changed `values` line, and said it was done.
  - *With v2 and thinking off, 12 calls had nonsense arguments*: `"new_text": 1047.03, "old_text": true`, or `{"count": 0}` for every field. The same tasks gave strings with v1. The likeliest cause is LM Studio misparsing gemma's native call syntax, which isn't JSON, but the raw model output isn't available to confirm it.
- **B, search/replace, depended entirely on the prompt.**
  - With v1 and thinking off it got none right. It copied the placeholder path (`path/to/file.py`) in 36 of 36, and in 26 of them sent the whole file under it instead of a block.
  - With v2 it got 30/36 with thinking off and 35/36 with it on, **65 of 72, its best format.**
  - Unlike A, it recovered from ambiguity. On e3 the first block was always ambiguous, and the next one, after the v2 message, was right every time.
- **C, whole file: 55 of 72 with v1, 59 with v2.**
  - With v1 it dropped 706 lines in all, mostly by returning e4's 400-line file shortened (369 lines instead of 406).
  - With v2 it dropped none.
  - It still changed lines it wasn't asked to: in e2 with thinking off it reordered the dictionary in 6 of 6 replies (v1) and 5 of 6 (v2).
- **E, apply_patch: 0 of 144.**
  - With thinking off and v1 it called the tool, with line-number headers or patches that changed nothing.
  - Otherwise it wrote "I will use the `apply_patch` tool", or the patch itself, as text, and never called it: 102 of 108 conversations.

### What this says about a 4–5B model

The two models of this size fail in different places, but both need help.
- k2-horizon-3.7b is good with the edit tool and poor at escaping.
- gemma-4-e2b escapes well, but can't recover from an ambiguous edit and gives up after a tool error.

For both, search/replace with the v2 instructions was a usable edit format: k2 62 of 72, gemma-4-e2b 65 of
72. That is two models with 6 trials per cell; the B result is large enough to trust, the rest isn't.

## Comparing the servers

Each server ran a different model, so most differences below are the models', not the servers'. A real
server comparison needs the same model on two servers. Two such pairs were available, and neither was
run (see "What was not tested"): `gemma4:12b` on Ollama against `google/gemma-4-12b-qat` on LM Studio
(the same model, but a different quantisation), and bonsai-27b on OpenRouter against
`MichelRosselli/bonsai-27b` on Ollama (a Q1_0 GGUF). The nearest thing to a family comparison that did run is
qwen3.5:9b against bonsai-2-27b, which is derived from Qwen3.8-27B. They have the same shape, with A and B
good and E weak, but they differ in generation and in size by three times, so this is not a control.

| Server · model | Size | Part 1 native, off / on (of 54) | A | B | C | E (of 72, both settings) |
|---|---|---|---|---|---|---|
| Ollama · qwen3.5:9b | 9.7B Q4_K_M | 52 / 43 | **69** | 63 | 63 | 24 |
| Ollama · gemma4:12b | 11.9B Q4_K_M | **54 / 54** | 50 | 39 | 63 | 1 |
| LM Studio · k2-horizon-3.7b | 5.1B Q4_K_M | 43 / 47 | **71** | 23 | 57 | 9 |
| OpenRouter · bonsai-2-27b | 27B ternary | 45 / 46 | **71** | 68 | 69 | 40 |
| LM Studio · gemma-4-e2b | 4.6B Q4_K_M | 42 / 42 | 33 | 26 | **55** | 0 |
| **All five** | | **468/540 (87%)** | **294/360 (82%)** | 219 (61%) | 307 (85%) | 74 (21%) |

All with the original (v1) prompts. With the v2 prompts (phases 3 and 4), B rose to 62 for k2-horizon-3.7b and 65
for gemma-4-e2b; A and C changed little; E got no better.

These effects belong to the servers, not the models:

- **Ollama's built-in parsers act on the model's text.**
  - The gemma4 parser silently dropped edit calls. Some replies came back empty: output tokens were spent, but there was no content, thinking or call.
  - With `think: false`, gemma4 sometimes reasoned anyway. Ollama discarded that text, so the user would wait up to 6 minutes for nothing.
  - The qwen parser caught a `<tool_call>` tag in plain text when no tools had been sent, and ended the request with an error.
- **LM Studio's engine fell over once** under this load: 15 requests got "fetch failed" or "Model is unloaded" and succeeded when retried. LM Studio also chose the context length itself because none was sent: 67,584 for k2-horizon-3.7b, but only 8,192 for gemma-4-e2b, too small for whole-file edits of the 400-line file (phase 4 was run at 32,768, set by hand).
- **OpenRouter:**
  - It sent every request to one provider (Darkbloom). `require_parameters` made sure that provider accepted the `reasoning`, `tools` and `response_format` fields.
  - It was the only server where a request timed out (1 of 811), and it was rate-limited at times.
  - It was also the only one that cost money: $0.24 for 396 conversations.

## What could not be tested, and why

- **The same model on two servers.**
  - Gemma 4 12B is on both Ollama and LM Studio, and bonsai-27b is on both OpenRouter and Ollama.
  - Neither pair was run because each needs another round on the shared server, and the bonsai GGUF on Ollama is a different (1-bit) quantisation.
  - The gemma pair is the one to run if the server comparison matters. It takes about three hours.
- **Size apart from family.** There is one model per size, so size and family can't be separated. "Smallest usable" below rests on two 4–5B models (k2-horizon-3.7b, gemma-4-e2b) and one 9.7B model. No model between them, or below 3.7B, was tried (LM Studio also lists `google/gemma-3-1b`, not run).
- **llama.cpp and vLLM.** There are no servers for them.
- **Hosted models other than bonsai-27b.** None was paid for or asked for.
- **Option D** of the plan's edit-format list. The brief asked for A, B, C and E.
- **Long files and long conversations.**
  - Fixtures are 40 and 400 lines, and conversations are at most 6 replies.
  - Whole-file editing on a 2,000-line file, or the loop after 30 tool results, could behave differently, especially near the output cap.
- **Real tools.** Results were canned, apart from reads of the file being edited. The `sed -i` edits bonsai tried through `shell` did nothing.
- **Recovery from a schema error.** Part 1 doesn't tell the model its arguments were invalid. So it's unknown whether bonsai would have fixed `paths: "/srv/project"` when told.
- **Fallbacks for models that didn't need them.** Part 2 ran only where native tool calls succeeded less than 80% of the time: qwen with thinking on, and k2 with thinking off.
- **Speed on Tureen's own hardware.** Every model ran on another machine (or a hosted provider), so the seconds above measure those servers.

## D1 recommendation

**How far to trust this:**
- Five models on three servers, at 6 trials per cell.
- The totals in the table above (54 per condition for tool calling, 72 per model and format for edits) separate "nearly always", "about half" and "rarely".
- Single-task cells don't.
- With the original prompts, A ranks first or joint first for three of five models. The exceptions are gemma4:12b on Ollama, where the server is part of the cause, and gemma-4-e2b, where C was best and B with the v2 prompts better still.

1. **Default edit format: A, the exact-text edit tool** (`edit(path, old_text, new_text)`, unique match).
   - It was the best or joint-best format for three of five models, 82% overall (91% before gemma-4-e2b), and 71/72 for both k2-horizon-3.7b and the 27B model.
   - Its weak point is the model's ability to recover. gemma-4-e2b couldn't make an ambiguous `old_text` unique when told (0 of 24 on e3 and e5), and scored 33/72 with A.
   - Its errors are recoverable when the message says what went wrong ("appears more than once", "not found"): the gap between first-reply and final success is mostly that.
   - Keep the ladder, but expect little of it. Exact matching carried 603 of the 627 edits that matched (96%). The indentation shift earned its place on tab-indented code. The trailing-whitespace rung matched only lines whose trailing spaces the model had dropped, and it can't restore them. Blank lines at the ends were never needed.
   - Guard against the lost-context retry. After an "ambiguous" error, two models added context lines to `old_text` but not to `new_text`, which deleted them. Returning the applied diff (or the count of lines removed) in the tool result would make that visible to the model and the user. Flagging an edit that removes lines that were only context would catch it outright.
2. **Whole file (C): only as the `write` tool, not as the edit format.**
   - The bigger models did well with it (85% overall).
   - The 3.7–5B model would have deleted 2,077 lines in all by answering with a fragment. With the phase 3 instructions (state the line count, "never only the part that changes") it deleted 4, so this risk is mostly the prompt's. A is still as good and cheaper in output.
   - Two models also changed lines nobody asked about.
   - A `write` that shrinks an existing file sharply deserves a warning in the approval.
3. **Not B as the default, and not E at all.**
   - With the original prompt, search/replace was close to A for the Qwen-family models, but collapsed for the smallest model (placeholder paths, prose, whole files) and for gemma on Ollama.
   - With the v2 prompt, k2-horizon-3.7b got 64/72 right on the first reply (14/72 before), and gemma-4-e2b got 65/72 at the end (26/72 before), its best format by far.
   - For models of 4–5B, B with these instructions is the safest format seen here. Tureen could make the edit format a per-model setting, with A as the default. B is the edit format to keep for a model or server without tool calls, because it needs none. If it is used, apply the blocks and end the turn: inviting another reply let k2 undo or break correct edits.
   - Codex's patch grammar failed for every model: 21% overall, 56% even at 27B, and 0 of 144 for gemma-4-e2b.
4. **A fallback for servers without tool calling: not worth building now.**
   - Four of the five models made native calls correctly at least 80% of the time in at least one thinking setting. gemma-4-e2b (phase 4) got 72–78% in every condition, and the fallbacks didn't help it either.
   - Where native calls fell short, the causes were thinking (qwen) and escaping and `shell` (k2). The fallbacks fixed the first (qwen: JSON 47, neutral text 53 of 54) and made the second worse (k2: 40 and 19).
   - If one is built later:
     - Prefer one JSON action per turn through `format` / `response_format`: the server enforces it and it is one shape for every server.
     - A text fallback must use a neutral tag. A model's own tag (`<tool_call>`) is intercepted by Ollama.
   - Cheaper fixes come first:
     - Wrap a lone string into a list where the schema says `array` (13 of bonsai's 14 schema failures).
     - Treat a reply with an empty content but non-empty reasoning as a failure to re-ask, not as an answer.
5. **Smallest usable model: about 9B at Q4 for the agent loop.**
   - qwen3.5:9b with thinking off had 52/54 tool calls right and 35/36 edits with A.
   - The 3.7–5B model (k2-horizon-3.7b) edits well with A, but:
     - it got the escaping wrong on code written through a JSON string (11 of 12);
     - it reaches for `shell` where a file tool is meant;
     - it is not trained for tool use.
   - It is usable with approval on every call, not as a recommended default.
   - gemma-4-e2b (4.6B, phase 4) is no better for the loop: 42/54 native, giving up after a tool error and searching file names instead of contents. It escapes code correctly, which k2 doesn't, but it can't recover from an ambiguous edit.
   - Better instructions (phases 3 and 4) didn't change this. Tool calls went from 43 to 44 and from 47 to 48 of 54. The escaping errors (0/6) and the turn to `shell` stayed.
   - This rests on two models at 4–5B and one at 9.7B.
6. **Thinking: off by default for the agent loop.**
   - It never helped tool calling much.
   - It cost qwen3.5:9b 9 of 54 (answers left in the reasoning, extra exploration).
   - It made no difference for bonsai, and on Ollama gemma it led to output-cap runs.
   - Let the user turn it on per conversation.
7. **Write the format instructions as carefully as the format is chosen** (phase 3).
   - For a small model, the prompt decided whether B and C worked at all. What mattered:
     - the real path instead of a placeholder;
     - the markers named as required;
     - "no whole file, no explanation";
     - "no tools are available";
     - the file's line count for a whole-file reply.
   - None of these costs much: about 300 tokens per request.
   - Error messages should say how to fix the problem, not just name it. The data show no gain from that alone, because the prompts carried the improvement; it is cheap all the same.
