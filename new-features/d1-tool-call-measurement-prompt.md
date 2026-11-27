
I want you to run an experiment, not build a feature. Nothing in the Tureen app
(src/) is to be changed, and nothing committed.

## Background

Tureen is planning an agent loop (a model calls tools in a loop) and file tools
for local models. The plans are in docs/new-features/ (a separate private git
repo; I commit there myself). Read these first:

- docs/new-features/open-questions-before-development.md, entry D1
- docs/new-features/os-agent-computer-tools-use.md, section "Edit format"
- docs/new-features/conductor.md, sections "Agent loop" and "Open questions"

D1 asks: how well do the local models people actually run manage tool calling,
and edits that need exact text? The answer decides the edit format, whether a
fallback is needed for models that can't call tools, and how much of the design
small models can use at all.

## What to measure

Write a standalone Python script (standard library only). It must be able to
talk to both kinds of server Tureen supports, chosen by an option: Ollama and
an OpenAI-compatible server (LM Studio). Look at src/providers/ to see which
endpoints and request fields Tureen itself uses for each, and use the same, so
the results describe what Tureen would get.

The work is in two phases. Do not start phase 2 until I answer.

Phase 1: Ollama, at 10.0.0.136 (default port 11434 unless that fails; check
the tags endpoint to confirm the server and the model names). Two models:
qwen3.5:9b and gemma4:12b. If either name isn't on the server, show me what is
and ask; do not pull or delete models.

Phase 2: LM Studio (the server in your memory notes). When phase 1 is finished
and its results are written up, list the models that server has and ask me
which to test. I will give the names. Then run the same tasks unchanged, so the
two phases can be compared, including the same model family on both servers if
there is one.

No hosted or paid models in either phase unless I ask for them.

Two things particular to Ollama, both of which change results:
- Context length. Ollama's default context is small and it truncates silently.
  Set num_ctx explicitly (large enough for the biggest task, and the same for
  every run), record it, and confirm from the reply's token counts that the
  prompt was not cut.
- Thinking. If a model has a thinking mode, run with it on and with it off, as
  separate conditions, and record reasoning text separately from the answer.

Part 1: tool calling. For each model, with the tools passed natively:
1. One obvious call with simple arguments.
2. Choosing the right tool out of seven (ls, find, grep, read, write, edit, shell).
3. A chain of three dependent steps (find a file, read it, answer from it),
   with you feeding back canned tool results.
4. Knowing when to stop: a question that needs no tool should get text, and
   after the last needed result the model should answer, not call again.
5. Nested and awkward arguments: a multi-line string with quotes and
   backslashes, a list, an optional field left out.
6. Recovery: return an error result ("no such file") and see whether the next
   call is corrected or repeated unchanged.
Classify every reply: valid call; call with invalid JSON; call that fails the
schema; tool call written as text in the content; no call; wrong tool.

Part 2: the fallbacks, on the same tasks, for models that did poorly in part 1:
A. No tools parameter; ask for one JSON action per turn using the server's
   structured output (Ollama's format field with a JSON schema; response_format
   on LM Studio).
B. No tools parameter and no structured output; describe the tools in the system
   prompt and parse a call out of the text.

Part 3: edits. Make a few fixture files (a 40-line and a 400-line Python file,
a YAML file, a Markdown file; include tabs in one, trailing spaces in one, and
a block of text that repeats so a short match is ambiguous). For each of about
six edit tasks, ask for the change in each of these formats:
A. An edit tool call with old_text and new_text.
B. A search-and-replace block in the reply text (aider's style).
C. The whole file back.
E. A patch in Codex's apply_patch grammar.
Apply each with a fixed matching ladder and record which rung succeeded:
exact; trailing whitespace ignored; leading and trailing blank lines ignored;
a uniform indentation shift; no match; more than one match. Then check the
resulting file is exactly the expected one. For C, also record whether the
model dropped or altered lines it wasn't asked to touch.

## How to run it

- At least five trials per model per task, at the server's default temperature,
  and one extra pass at temperature 0. Report rates, not single outcomes.
- Record for each model: name, size and quantisation if the server reports
  them, context length, tokens in and out, and seconds per reply.
- Load one model at a time and be patient: the server is a modest machine.
  Use a generous timeout and record timeouts as their own outcome.
- Save every raw request and reply to a JSONL file so results can be re-scored
  without re-running.
- Start with one model and two tasks, show me the output format, then run the
  rest of phase 1 without waiting for me.
- When a phase ends, write its results before asking me anything.

## What I want back

Put everything in docs/new-features/experiments/d1/: the script, the fixtures,
the raw JSONL (one file per phase), and a results.md with a section per phase
and, after phase 2, a comparison of the two servers. Each phase's section has
- a table of success rate by model and task for each part,
- the failure types that dominate for each model,
- which edit format works best at each model size, and how often each rung of
  the ladder was needed,
- a plain recommendation for D1: the default edit format, whether a fallback
  for models without tool calling is worth building and which one, and the
  smallest model size at which the agent loop is usable,
- what you could not test and why.
Say plainly where the numbers are too few to trust. Do not edit the plan
documents; I will fold the results in myself.
