# Step 10: what is built before the release

Written on 2026-12-13. This page cuts step 10 of the [development plan](README.md) into packages, from WP-240 on. **It is being written: twenty-eight packages are defined so far, in three parts,** and the user may describe more, each added here as it is given. What the user gave and decided is in the tables of [the first part](#decided-on-2026-12-13), of [the second](#decided-on-2026-12-13-for-the-host-types) and of [the third](#decided-on-2026-12-13-for-sub-agents); what is still marked **proposed** is the lead's and is settled when its package starts.

**WP-240 and WP-241 were made final on 2026-12-13,** the day the page was written: seven matters were asked and answered, and the one package of the first draft became two. **Both were built the same day** (`1353a57`, `e3024ca`), and [the stop after them](#stop-and-look) has its list.

**WP-242 to WP-255 were defined the same day:** two host types, [Anthropic and Google Gemini](#the-anthropic-and-gemini-host-types), and four things the user chose to build with them. Nine matters were asked and answered. None is built. **The two APIs were measured on 2026-12-13** ([WP-242's results](../experiments/wp242/results.md)), and this page was brought up to date from it the same day: what was marked "to be measured" now says what was found.

**WP-256 to WP-267 were defined the same day:** [sub-agents](#sub-agents-and-what-else-an-agent-has-elsewhere), which the user asked about, and four more things an agent has elsewhere. Eight matters were asked and answered. None is built.

It was not in the build order. Step 9 was closed on 2026-12-13 without the release's version, since the user wants more built before 1.0.0 ([WP-238](step-9.md#wp-238-the-release-entry)). Step 10 is that.

The title is a working one, to be changed when the step's packages are all named.

---

## What step 10 is

- **What is built between step 9's close and the release.** Each package is described by the user, in a page of their own or in a session, and cut here.
- **The first part is two packages, from one page of the user's,** [max-completion-tokens-prompt.md](../max-completion-tokens-prompt.md): the output cap worked out for each model ([WP-240](#wp-240-the-output-cap-worked-out-for-each-model)), and a fault seen on a real run, a reply cut off while the model was still reasoning ([WP-241](#wp-241-a-reply-cut-off-as-it-reasoned)).
- **The second part is fourteen packages, asked for in the session:** a host type for [Anthropic and one for Google Gemini](#the-anthropic-and-gemini-host-types), so that credit with each company reaches its models directly; a model's reasoning carried between turns, for those two and for OpenAI; and prompt caching on every host that takes it, exact token counts, a PDF attached to a chat, and web search by the host ([WP-242](#wp-242-the-two-apis-measured) to [WP-255](#wp-255-documentation)).
- **The third part is twelve packages, asked for in the session:** [sub-agents](#sub-agents-and-what-else-an-agent-has-elsewhere), started and spoken to by an agent as its tools, inside its own run; and a time limit for a run, a project's instructions file, a plan the agent keeps and commands that keep running ([WP-256](#wp-256-the-loop-reads-the-log-by-owner) to [WP-267](#wp-267-documentation-of-the-third-part)).
- **The branch** is `agentic-architecture-step-10-subagents`, cut from `agentic-architecture` after step 9 was merged into it (PR #40, `b9b0663`), and one commit ahead of it, at `52edd69`. Its name says subagents are among what follows, and since 2026-12-13 they are the third part.

It does not hold the release entry, the README's statement, or what needs another machine or the old line: those stay [gates before a release](README.md#gates-before-a-release). The release text drafted in step 9 is brought up to date with what this step builds, at its close.

## What the source has today

Read by me on 2026-12-13, on `agentic-architecture-step-10-subagents` at `52edd69`. Every point is my own reading, and each package checks again what it builds on. **Nothing of either package is built.**

**The run that showed the fault.** Read from the stored events, the database opened read-only (session `b7f41281-f444-4f10-8d75-4e9697271ea8`, run 1, sequences 14 to 25).

- **Turn 1** wrote a file (`TOOL_CALL_RESULT`, "a new file of 74 lines").
- **Turn 2 is reasoning and nothing else:** one reasoning message of 14,045 characters, which begins "Good, I've created the script. Now let me make it executable and test it." and goes on with `<tool_call> <function=shell> <parameter=command>` as text. Then a text message that starts and ends with nothing in it.
- **The run ended `TASK_STATE_COMPLETED`, outcome `success`,** with no status message. Its closing metadata has `doneReason: "length"`; the usage of that reply is 4096 output tokens, the cap exactly; 12.9 seconds; `qwen/qwen3.5-9b` on OpenRouter.
- **The reply's own figures:** `contextEstimate` has `output_allowance: 4096`, the system prompt at 730 tokens and the tools' definitions at 4115.

**A reply of reasoning alone, cut at its length.**

- **`chat_run.said_nothing`** (`src/chat_run.py:1219`) gives (unsaid, reasoned, failure). `reasoned` is false where `done_reason` is `length`, by design ("unless the host cut it short at its length"), so such a reply is never asked again, and no failure is made for it: the failure for an empty reply needs a reply with no reasoning.
- **The loop** (`src/agent/loop.py:1118` to `1145`): `empty` needs no reasoning and a reason other than `length`; `cut` needs calls. A reply of reasoning alone, cut, has neither, so there is no failure and no mark, and it falls to `_Answer(reply.text)` with `''`. The run completes.
- **The cut-call case has a path:** the calls are dropped, the mark `again: cut` is kept on the reply's end, the next request carries `CUT_OFF` as a note, and a second cut fails the run with the code `length`.
- **The marks** are `reasoned`, `empty` and `cut` (`loop.py:124`). `loop.state` reads the last one from the log; `widgets/agent_view.turn_note` has a line for each (`agent_view.py:346` to `352`).
- **The chat kind** (`chat_run.py:1563` to `1583`): the same reply ends `COMPLETE` and the turn closes with an empty answer. Its comment says so: "A reply cut short at its length ends as a reply cut short always did." A chat does ask again once after reasoning alone (`'retry'`). What a person sees of the cut is one field among the reply's figures, "Finish: length" (`bubbles.py:222`). Quick ask is a chat, and follows the chat kind.
- **The single response** ends any reply as complete and closes with its text (`generate_run.py:165`). It imports from `chat_run` already, not `said_nothing`.
- **A comparison's column** ends such a reply as answered (`comparison.py:449` to `453`, `column.ended = ANSWERED`). A column can already fail alone, the others going on (`column.subagent.fail`).
- **A model-to-model turn already fails** on a reply with no text, in general words: "The model returned no usable text answer. Retry this turn." (`model_conversation.py:474`). It does not say why.
- **`generate_text` says it in words** since step 9 ([WP-221](step-9.md#wp-221-small-faults)): "was cut: it reached its token limit before it gave any text, having spent them on reasoning".

**The output cap.**

- **The setting** is `agent.max_output_tokens` (`settings_registry.py:38` and `:163`): a number, default `DEFAULT_MAX_OUTPUT = 4096`, minimum 0, nullable, for each profile, a session may override it, `imports='confirm'`. Its help reads "0 or empty leaves it to the host."
- **An emptied field is stored as null today, and null means "leave it to the host".** Preferences draws a nullable number as an `Adw.EntryRow` with an Apply button; empty text is written as `None`; a **Reset to Default** button shows while the layer holds a value (`widgets/setting_rows.py`). Nothing on the row says what empty means.
- **Who reads it.** `AgentKind._sending` (`loop.py:753`) sets `num_predict` on the stretch's wire, once, where the value is a positive int and the model's capabilities do not leave `num_predict` out. `_Stretch.output` (`loop.py:552`) is that `num_predict`, and is what the context's measure keeps for the reply. `_summarise` (`loop.py:1030`) hands the setting to `summary.cap`, which takes the smaller of it and a quarter of the context, else `CAP` (1024); and `stretch.output` to `summary.keep`, which keeps word for word half of what the context has left after the reply's cap, the system prompt and the tools.
- **A request is not sent** where its estimate and the reply's cap pass the context (`Fullness.over`), and is warned of from 80% (`NEAR`), the cap counted in both.
- **The model's own most for a reply,** `max_completion_tokens`, is in the details from OpenRouter (`providers/openrouter.py:51`), Vercel (`vercel.py:80`) and the OpenAI platform (`openai_platform.py:137`). Ollama, LM Studio and the plain OpenAI-compatible type give none. Nothing reads it today.
- **The context** is `agent.context.window(details, options, per_request, loaded)`: `limit`, what the model is loaded with, and `most`. **On a host that sets the context for each request (Ollama) the limit is often not known when the stretch begins:** it is asked of the host once, after the run's first request has loaded the model (`loop.py:968` to `971`), and the stretch's window is set again there.
- **The cap of a chat, a single response, a comparison and a model-to-model conversation** is not this setting: it is the tab's own option "Maximum output tokens" (`widgets/options_panel.py`), or the host's.
- **What every request holds, from the stored runs** (the chat estimate's parts): the New Agent's system prompt and tools are 730 and 4,115 tokens; a recipe for the New Agent's, 729 and 2,241. No Conductor's run is stored.

**Where the user's page and the source differ.** None changes what is wanted.

| | The page | The source |
| --- | --- | --- |
| 1 | Line numbers: `chat_run.py:1199` and `:1541`; `loop.py:750`, `:754`, `:1021`, `1109–1131`; `summary.py:198` and `:206`; `openrouter.py:50`. | `chat_run.py:1219` and `:1563`; `loop.py:753`, `:757`, `:1030`, `1118–1145`; `summary.py:200` and `:208`; `openrouter.py:51`. The packages go by names, not lines. |
| 2 | Empty or null is "the new default: automatic"; 0 sends no cap "as today". | Today **both** 0 and empty send no cap. A stored null changes its meaning; see [what follows](#what-follows-from-these). |
| 3 | `_sending` computes the cap. | `_sending` runs once, before the first request. On Ollama the context is learned after it. |
| 4 | "The context estimate's `output_allowance`" and "the `contextEstimate` metadata on each reply". | Those are the chat's estimate (`context.estimate_context`), which reads the wire's `num_predict` and so follows by itself. The loop's own figure is `output` in the reply's `context` (`Fullness.figures`), from `_Stretch.output`. Both must agree. |
| 5 | "A model at a 4096 context must still work." | The New Agent's system prompt and tools are about 4,845 tokens by estimate, more than such a context: its request is not sent today, whatever the cap. See [the figures](#the-share-in-figures). |
| 6 | The chat's failure may say "Raise Maximum reply length". | That setting is the agent's. A chat's cap is its own option or the host's. |
| 7 | Two kinds, the agent's loop and the chat. | Three more ask a chat model and meet the same reply; one of them fails it already, in general words. |

## Decided on 2026-12-13

**What the user's page gives.** The user gave the work as [a page of their own](../max-completion-tokens-prompt.md), written on 2026-12-12.

| | Matter | Given |
| --- | --- | --- |
| 1 | A reply that is only reasoning and was cut off at its length | **It must not end as an empty success,** in an agent's run or in a chat. The window shows the run or the turn as ended, with the reason. |
| 2 | Calls a model wrote as text in its reasoning | **Never parsed and never run.** |
| 3 | The output cap | **Worked out for each model by default; a flat value only where nothing is known.** |
| 4 | What the setting means | **Empty: automatic,** the new default. **0: no cap is sent.** **A positive number: the person's fixed cap.** Preferences shows "automatic" and lets a person return to it. |
| 5 | The automatic cap | The model's `max_completion_tokens` where its details give one; never more than a share of the loaded context that leaves room for the system prompt, the tools and some history; a flat fallback, a named constant, only where neither is known. |
| 6 | A fixed cap above the model's most | **Limited to the model's most,** so the host does not refuse the request; the help text says so. |
| 7 | Where the cap is worked out | **One function, pure and tested,** used by the request, the context's measure and the summary, so that every place agrees. |
| 8 | A recipe's or a session's cap | Still settable. [Step 4's row 25](step-4.md#left-open) (whether a recipe's cap may only tighten) is left as it is, with a note on how "automatic" fits it. |

**Asked and answered.** Two rounds of questions the same day, after the page's first draft. The user chose the recommended answer each time.

| | Matter | Decided |
| --- | --- | --- |
| 9 | A ceiling on the automatic cap | **32,768,** a named constant. A fixed number is never brought down to it. |
| 10 | The same reply in the single response, a comparison and a model-to-model conversation | **All three, by the one rule,** with no retry in any. |
| 11 | A chat's reply of reasoning alone, cut | **Failed at once,** in words. Not asked again. |
| 12 | The context's share | **A quarter** of the context the model is loaded with. |
| 13 | The cutting | **Two packages:** the cap first, then the reply cut off as it reasoned. |
| 14 | How Preferences shows automatic | **The word "Automatic" on the empty row,** dim, at the row's end. Emptying the field and applying, or Reset to Default, returns to it. |
| 15 | A reasoning that holds a literal `<tool_call>` or `<function=` | **The note to the model and the failure add a sentence** that says the model wrote its calls as text, which Tureen does not run. |

**Settled by the lead,** where the user's page left the choice to the builder:

- **The flat fallback is 8192,** the page's own example: `FLAT_OUTPUT`.
- **A fixed number is brought down to the model's most only,** not to the context's share: it is the person's word, and a request that then does not fit is not sent and says why, as today.
- **A context learned after the run's first request has the cap worked out again.**
- **The mark** is `again: 'cutReasoning'`, the note a constant `CUT_REASONING`, and the failure's code `length` in every kind.

### What follows from these

- **Decision 4 changes what a stored null means.** Today an emptied field is null and sends no cap; after WP-240 it is automatic. Nothing is migrated: no release has shipped the setting, and a default is not stored. A person who emptied the field to leave the cap to the host types 0. The same goes for a session's override and a settings file that holds null. The package says so in the user documentation.
- **Decision 7 and the Ollama case meet.** The cap depends on the context, and the context may be learned after the run's first request. So the cap is not the stretch's, fixed at `_sending`: where the stretch's window is set again, the cap is worked out again, and the wire and the measure follow. The first request of such a run goes with the cap for a context not known.
- **Decision 5 makes a cut-off reply longer and dearer where the model loops.** The stored reply looped until 4096 tokens, in 13 seconds. Decision 9's ceiling bounds it: at 32,768 the same loop runs eight times as long, twice, since the model is told once and asked again. `limits.cost_budget` counts it.
- **Decision 12 takes room from the history.** The cap is counted in the context's measure, so the older work is summarised sooner: when a request passes three quarters of the context, where 4096 in a 256K context left 98%.
- **Decisions 1 and 10 need words that differ by kind.** An agent's failure names its setting. The four other kinds' names the tab's own "Maximum output tokens" where the request named a cap, and the host where it did not. The words are made in one place for those four.
- **Decision 13 orders the two:** the cap first, since the failure's words name the cap that was sent.

### The share in figures

The automatic cap is the least of the model's own most, a quarter of the context and 32,768. What is then left for the history, by the stored runs' sizes of what every request holds:

| Context | Cap | Left, the New Agent (4,845) | Left, a recipe for the New Agent (2,970) | Left, a Conductor (2,299) |
| --- | --- | --- | --- | --- |
| 4,096 | 1,024 | It does not fit. | 102 | 773 |
| 8,192 | 2,048 | 1,299 | 3,174 | 3,845 |
| 32,768 | 8,192 | 19,731 | 21,606 | 22,277 |
| 131,072 | 32,768 | 93,459 | 95,334 | 96,005 |
| 262,144 | 32,768, the ceiling | 224,531 | 226,406 | 227,077 |

- **Today's flat 4096 leaves nothing at 8,192** for the New Agent: 8,192 less 4,096 less 4,845 is below zero. A quarter makes that context usable, barely.
- **No cap makes the New Agent fit a 4,096 context.** Its tools alone are larger. The request is not sent and the run says why, as today.
- **A summary keeps word for word half of what is left** (`summary.keep`).
- **The summary's own request is capped at an eighth of the context, not a quarter** (decided by the user on 2026-12-13, when WP-240's build found the fault): the smaller of the run's cap and that eighth. A summary is made only where the older part is twice its cap (`summary.worth`), and at the moment a context fills the older part is under three eighths of it. With a quarter for both, no run on a context of 131,072 or less would have summarised, where with 4096 those of 32,768 and more did. With an eighth every context that summarised before still does, and a Conductor at 16,384 newly does.
- **The Conductor's figures were measured in WP-240's build** (2026-12-13) with the loop's `_fixed` on the real preset in a new store: its system prompt 425 tokens and its seven tools 1,874, together 2,299. Bound roles and more registered tools make a person's own somewhat larger. The table was checked against `output_cap`: every cap and every figure agrees where the model gives no most of its own; on OpenRouter, Vercel and the OpenAI platform a model's own most can make the cap smaller.

### Kept

The small-model rules of [the architecture](../architecture.md#small-local-models): a reply of reasoning alone, not cut, is asked again once; an empty reply that counted tokens is an error that names the host; nothing Tureen writes uses a model's own tool markers. The cut-call path, as built in step 4. Step 4's decision 6 (a recipe may only tighten what the user's settings allow), which does not cover this setting today. C28 and C38: a settings file's value for this key still waits for the window (`imports='confirm'`).

## How the pieces fit

```
the setting: empty, 0 or a number ──┐
the model's most for a reply ───────┼──> one function ──> the cap ──> the request's `num_predict`
the context it is loaded with ──────┘                        ├──> what the context's measure keeps for the reply
                                                             └──> the summary's cap, and what it keeps word for word

a reply ends ──> the one rule ──> text, or calls ──────────────────────> as today
                      ├─ reasoning alone ──────────────────────────────> as today (asked again once, where the kind does)
                      └─ reasoning alone, cut at its length
                            ├─ an agent's run ──> told once (`again`) ──> cut again ──> the run fails, `length`, in words
                            ├─ a chat's turn, a single response ──────────────────────> it fails, `length`, in words
                            ├─ a comparison's column ─────────────────────────────────> that column fails, in words
                            └─ a model-to-model turn ─────────────────────────────────> it fails as today, the words naming why
```

- **The cap is worked out in one place and read in three.** A host that takes no cap gets none, and nothing is kept for the reply, as today.
- **The rule for a reply that said nothing is one function,** beside `said_nothing`, read by all five kinds. None works it out for itself.

## The Anthropic and Gemini host types

Asked for by the user on 2026-12-13, in the session, after WP-240 and WP-241 were made final: two host types, so that credit held with each company reaches its models directly, with what its own API has that a gateway may not pass on. In the user's words it is "likely similar to what we did for OpenAI", with decision models, image models and the rest checked for each. It is cut into fourteen packages, [WP-242](#wp-242-the-two-apis-measured) to [WP-255](#wp-255-documentation). None is built.

**Measured on 2026-12-13** with real keys through Tureen's own transport, as [OpenAI's was](../../openai-provider.md): [the results](../experiments/wp242/results.md). Both APIs were first read from their documentation; a point it did not settle says **measured** below, with what was found.

### What the source has today, for a host type

Read by me on 2026-12-13, at `52edd69`.

- **A host type is one module and three registrations.** `src/providers/openai_platform.py` (531 lines) is the nearest model: a fixed address, a key, and an API of the company's own, translated to and from the shapes Tureen keeps. A type is named in `providers/registry.py` (`PROVIDERS`, by `kind`), `providers/__init__.py` (`LAZY`) and `src/meson.build`. No source outside `src/providers/` names a kind: the host editor and every view read the class's `label`, `key_url`, `fixed_url`, `requires_key` and `is_paid`, and its `Capabilities`.
- **What a type can do is its `Capabilities`** (`providers/base.py`): embeddings, thinking levels, structured output, tools, log probabilities, decisions and their images and boxes, image generation and references, and what is left out of a request (`left_out`). A view offers what the flags say and nothing else.
- **No company's library is used.** Every type speaks through `providers/transport.py`: libsoup, Gio cancellation, the key read from the keyring when a request is sent. It sends the key as `Authorization: Bearer` (`transport.py:285`). Both new APIs take it in a header of their own.
- **A model's reasoning is not carried between turns.** A reply's thinking is kept as text and shown. The protocol has an event for what a provider wants back unread, `REASONING_ENCRYPTED_VALUE` (`engine/events.py`, `reasoning_encrypted_value`), and `engine/reader.py` marks the item it names. No kind writes it, and `chat_run.context_of` gives a provider nothing of it. OpenAI's page has it [open](../../openai-provider.md#open).
- **The agent's loop changes what it sends.** A summary takes the place of earlier turns. A note (`NUDGE`, `CUT_OFF`, the stuck-loop warning, `agent/loop.py:959–963`) is added to one request and is not in the next.
- **Cached tokens are read, and none are asked for.** A host's count of them is `prompt_eval_cached_count` (`openai.py:402`, `openai_platform.py:529`), shown as "Cached: N tokens" (`bubbles.py:210`) and priced where the model lists a cache-read price (`chat_run.py:1200–1214`). The usage event has a field for tokens written to a cache (`cacheWriteInputTokens`, `engine/events.py:357`) that no provider fills. No request carries a cache marker.
- **The context's measure is an estimate that the last reply corrects.** `agent/context.py`: `estimate` counts bytes, and `before` and `ratio` scale it by what the last reply counted. A run's first request, and one after a large result, have only the estimate.
- **A chat takes images and nothing else.** The attach button offers image types (`widgets/chat_input.py:399–413`), and a message's `images` are artifact ids (`chat_run.py:550`, `:1096–1104`). `sent_files.MAGIC` knows a PDF by its first bytes, and Knowledge takes a PDF's text out (`knowledge.py:118`).
- **Tureen has no web search.** `fetch_url` (`tools/web.py`) reads a page whose address it is given.
- **A host's own values** are four columns of `hosts`: `provider`, `credential_id`, `is_paid` and `short_name`. The schema is at version 33.
- **Tests that name a host type by hand** (found by `openai_official`): `test_agent_summary.py`, `test_architecture.py`, `test_cloud.py`, `test_decision_providers.py`, `test_image_providers.py`, `test_knowledge_images.py`, `test_openai_platform.py`, `test_settings.py`, `test_settings_store.py`, `test_window_imports.py`.

### What the two APIs give

Anthropic's is read from the Claude API reference that comes with Claude Code (its copy dated 2026-11-03) and the index of platform.claude.com. Google's is read from aistudio.google.com/docs, where the ai.google.dev pages now lead, on 2026-12-13.

| | Anthropic | Google Gemini |
| --- | --- | --- |
| Chat, comparison, model-to-model, agent runs | The Messages API, streamed | The Interactions API, streamed, nothing stored (`store: false`) |
| The model list | Each model's limits and a tree of what it supports | Each model's limits, its methods, and whether it thinks |
| Thinking | Adaptive, with an effort from low to max. Its text only as a summary, on request. On the newest models it cannot be turned off. | A level from minimal to xhigh, by model. A summary on request. |
| What the model wants back | Signed thinking blocks | Thought steps, each with a signature |
| Knowledge (embeddings) | **None** | `gemini-embedding-2`, text and images; `gemini-embedding-001`, text |
| Images | **None** | Six image models, on the Interactions API |
| Decisions | **None** | `gemini-decision-1`, on a Decisions API of its own |
| A token count | A call for it | A call for it |
| Prompt caching | Asked for by a marker; read and written tokens counted | Done by the host; explicit caching is not on the Interactions API yet |
| A PDF as input | A `document` block | A `document` part |
| Web search by the host | A server tool | The `google_search` tool |
| Prices in the model list | No | No |
| Log probabilities | No | None found |

**Anthropic.**

- **One endpoint for every kind of chat:** `POST https://api.anthropic.com/v1/messages`, the key in `x-api-key`, the API's version in `anthropic-version` (`2026-10-21`). A stream is server-sent events: `message_start`, `content_block_start`, `_delta` and `_stop`, `message_delta` with the stop reason and the usage, `message_stop`.
- **The model list tells what OpenAI's did not.** `GET /v1/models` gives each model's `max_input_tokens`, `max_tokens` and a `capabilities` tree: image input, structured outputs, the kinds of thinking, the effort levels. No table by hand is needed for limits. **Measured:** the tree says whether thinking can be turned off (`thinking.types.disabled.supported`, false on Fable 5.2, 5.1 and 5, Opus 5.5 and Sonnet 5.5) and which efforts a model takes, and 143 requests agreed with it in every case. With the fallback's beta header the list also gives each model's `allowed_fallback_models`. So no table by hand is needed for Anthropic at all.
- **`max_tokens` is required** on every request (measured: left out, null and over the model's most are each refused).
- **Sampling is refused.** At this version of the API a request with a temperature, Top P or Top K is refused on every model.
- **Thinking.** `thinking: {type: "adaptive"}` and `output_config.effort` (low, medium, high, xhigh, max). The reasoning itself is never returned: a summary is, when asked for (`display: "summarized"`); by default the block is empty. Opus 5.5 and Fable 5.2 refuse a request that turns thinking off. Haiku 4.5 still takes a token budget in place of an effort.
- **The stop reasons** are `end_turn`, `max_tokens`, `stop_sequence`, `tool_use`, `pause_turn` and `refusal`.
- **A refusal is a reply, not an error:** HTTP 200, `stop_reason: "refusal"`, a category in `stop_details`. A beta (`fallbacks`, header `server-side-fallback-2026-07-01`) runs a declined request on another model within the same call, on the models that have it. Haiku 5.5 does not.
- **A thinking block is signed and bound to the conversation before it.** It is sent back unchanged in a history that only grows, or every block is left out. A history changed before a block makes that block invalid, and the newest models refuse the request. A beta (`thinking-binding-controls-2026-08-01`, `prefix_mismatch_behavior: "drop_block"`) has the server drop such a block and go on. **Measured, on Haiku 5.5: the block is bound to the system prompt and the tool list as well as the messages.** A note gone from the next request, one word of the system prompt changed, a tool added, taken away or its description changed: each is HTTP 400 with blocks sent back plain. With `drop_block` each is taken, the blocks after the change are dropped, and the reply says so in `input_transformations`. Effort, the cap and a response format may change freely. Every block left out is always taken.
- **No assistant prefill, and no forced tool choice** on the newest models.
- **Structured output** is `output_config.format` with a JSON schema. There is no JSON mode without a schema. **Measured:** every object in the schema must have `additionalProperties: false`. Tureen's 15 tool definitions are taken whole; with `strict: true` eight are refused, so `strict` is not sent.
- **No embeddings, no image generation, no decision model.** Its index has an embeddings guide and no endpoint.

**Google.**

- **Two chat APIs.** The Interactions API (`POST https://generativelanguage.googleapis.com/v1beta/interactions`, the key in `x-goog-api-key`) is "the simplest and recommended way to build". `generateContent` is "still supported for existing integrations, but is considered a legacy API".
- **Stateless use is allowed and is what Tureen wants:** no `previous_interaction_id`, the whole history in each request, `store: false`. Stored interactions are otherwise kept 55 days on the paid tier and one day on the free one.
- **The shape of a history sent whole, measured:** `input` is a list of steps: `user_input` with a `content` list, then the model's `thought`, `model_output` and `function_call` steps as received, then `function_result` with `name`, `call_id` and `result`. `store: false` is at the top of the body, and the reply then has no id. The `Api-Revision` header is not needed. A result must have its `name`. Two user inputs in a row, a call with no result before a user input, and model text written by Tureen are all taken.
- **A stream** is `step.start`, `step.delta` and `step.stop`. A thought's summary comes as deltas of type `thought_summary`, and its signature as the last delta, of type `thought_signature`.
- **Thinking** is `generation_config.thinking_level`, and the levels differ by model: Gemini 4's Carbon takes low to high; Neon and Hydrogen add xhigh; the Flash-Lite models take minimal to high and think least by default. `thinking_summaries: "auto"` asks for summaries. The model list says only whether a model thinks.
- **`max_output_tokens` covers thinking and the answer together.** A reply that reaches it has the status `incomplete` (measured: cut while thinking it is one `thought` step with a summary and no `model_output`).
- **`generation_config`, measured:** `temperature`, `top_p`, `seed`, `stop_sequences`, `max_output_tokens`, `thinking_level` and `thinking_summaries` are taken. **`top_k`,** both penalties and log probabilities are refused as unknown.
- **Structured output, measured:** `response_format: {type: "text", mime_type: "application/json", schema}`, and the same with no schema is a JSON mode. Tureen's 15 tool definitions are taken whole.
- **Errors, measured:** `{error: {message, code}}` with the HTTP status, but **a wrong key is HTTP 400 and its body is a list.** An input too long is "The input token count exceeds the maximum number of tokens allowed", which Tureen's patterns do not have yet. No rate-limit headers.
- **The count call takes no Interactions request,** measured: only the older `generateContent` shape, and with tools it counted 4,050 where the request used 3,939.
- **Thought steps are to be sent back exactly as received,** the documentation says, also after a change of model. **Measured: a thought is not bound to what is before it.** A note gone, a summary, an earlier thought removed, another model: all taken. A changed signature is refused. **A function call in the turn still open must have a thought step before it,** or the request is refused; a call of an earlier turn, with a user's input after it, needs none. For a call with no thought two fixed words are taken as a signature today (`context_engineering_is_the_way_to_go`, `skip_thought_signature_validator`), which the pages read do not name; the call and its result written as text always hold.
- **The model list** (`GET /v1beta/models`) gives `inputTokenLimit`, `outputTokenLimit`, `supportedGenerationMethods`, `thinking` and the default sampling values. **Measured:** an embedding model is told by `embedContent` and the decision model by `createDecision`; **an image model has a chat model's methods and is told by its name;** speech, music, video, live and agent models are left out by name; and some listed models answer "no longer available to new users" (`gemini-4-argon` did).
- **Embeddings** are `:embedContent` and `:batchEmbedContents` on a model. `gemini-embedding-2` takes 8,192 tokens of text, images (six a request), audio, video and PDF, gives 128 to 3,072 dimensions (3,072 by default), and takes the task as words before the text, not as a field. An input over the limit is cut short without a word (measured: 12,002 tokens gave a vector). **Measured:** 100 inputs at most in one `:batchEmbedContents`; the dimension is `outputDimensionality`; `gemini-embedding-2` gives a vector of length 1 at every size, and `gemini-embedding-001` does not below 3,072.
- **Images** are the Interactions API with `response_format: {type: "image"}`: a media type, an aspect ratio, a size (1K, 2K, 4K, and 8K on `gemini-nano-banana-3`), a background on that model alone, up to 14 reference images. Every image carries a SynthID watermark.
- **Decisions** are `POST /v1beta/decisions` with `gemini-decision-1`: a shared input of text, images, audio, video or PDF, and 1 to 1,000 questions of type `noul`, `choice` or `score`, System One's own names. Each answer has its probabilities and a confidence. There are no box questions. The context is 262,144 tokens, and only input is charged.
- **Not on the Interactions API yet:** explicit caching, and the batch API.

### Decided on 2026-12-13, for the host types

Three rounds of questions in the session. The numbers go on from [the first part's](#decided-on-2026-12-13).

| | Matter | Decided |
| --- | --- | --- |
| 16 | How Tureen talks to the two | **Its own transport,** a provider module for each, as OpenAI's. No library of either company. Asked because the Claude API's own guidance is to use its library; the project's rule is its own code, as for [MCP](../decisions/mcp-sdk-or-own-code.md). |
| 17 | Gemini's chat API | **Interactions, stateless,** `store: false` on every request. Not `generateContent`. |
| 18 | A model's reasoning between turns | **A package first, for all three hosts:** one mechanism, used by Anthropic and Gemini from their first day and by OpenAI after. |
| 19 | Real keys | **A key file for each, and about $5 each** for the measuring and the stops. |
| 20 | What is built beyond plain chat | **Prompt caching, exact token counts, a PDF as input, web search by the host.** Of the first, in the user's words: "I want to add prompt caching / cache_control support to all hosts, including OpenRouter and Vercel, that can be a separate development package". |
| 21 | Cost | **Unknown, as OpenAI's:** no table of prices. Cost budget does not count these hosts. |
| 22 | A request Anthropic declines | **A switch on the host, on to begin with,** for the fallback: another model answers, and the reply says which. Off, the refusal is shown in words. |
| 23 | Web search by the host | **Chats and agent runs:** a switch in a chat, and a tool an agent's session may have on, governed by Network access once for a run and counted against Maximum tool calls. |
| 24 | A PDF on a host that takes no documents | **Not offered there.** No text taken out in its place. |

**Settled by the lead:**

- **The kinds are `anthropic` and `gemini`,** and the labels "Anthropic" and "Google Gemini" (**proposed**).
- **Each API is measured before it is built on,** in a package of its own, since OpenAI's page shows how much of a model table came only from sending requests.
- **A table by hand only where the list does not tell:** none for Anthropic's limits; one for Gemini's thinking levels and its image models' settings.
- **Neither company's OpenAI-compatible endpoint is used.** Each would be a second way in that loses what the host type is for.
- **Decisions are not made up on Anthropic** from a chat model and a schema: it has no decision model, and an answer without probabilities is not what the Decisions tab shows.
- **Prompt caching is one package for every host,** after both types exist, since it changes what the agent sends more than what any one provider does.

### What follows from these, for the host types

- **An Anthropic host has chats, comparisons, model-to-model conversations and agent runs, and no Knowledge, Images or Decisions.** The views go by `Capabilities` already.
- **"0: no cap is sent" cannot hold on Anthropic.** There the provider sends the model's own most, which its list gives. [WP-240](#wp-240-the-output-cap-worked-out-for-each-model)'s function is unchanged.
- **On both, the cap covers thinking and the answer together,** which is the case [WP-241](#wp-241-a-reply-cut-off-as-it-reasoned) was written for: `max_tokens` and `incomplete` are both a reply cut at its length.
- **On an Anthropic host the sampling options are left out** and shown as such (`left_out`), and thinking Off is not offered for a model that cannot turn it off.
- **What the loop changes can cost a model its earlier reasoning.** A block made before a summary is left out after it. **Measured ([WP-242](#wp-242-the-two-apis-measured)):** on Anthropic a note gone from the next request, a changed system prompt or a changed tool list fails the request unless `drop_block` is sent, which then costs the reasoning after the change; on Google none of these costs anything, but a call of the open turn must keep its thought. What Tureen does about it is [the user's](#left-open), before WP-243.
- **Nothing is kept by Google beyond the request,** by `store: false`. What each company keeps of a request all the same is said in the documentation ([WP-255](#wp-255-documentation)).
- **Cost budget does not bound a run on these hosts.** Maximum turns, Maximum tool calls and asking before a paid host still do.
- **The fallback and web search are each had by some models only.** Each is offered by model, from the list where it tells and from the measuring where it does not.
- **A search the host runs cannot be asked about one at a time.** It is asked about once for a run, and counted after it is made.

### How the host types fit

```
a host of type `anthropic` ──> providers/anthropic.py ──> api.anthropic.com
                                   /v1/models   /v1/messages   /v1/messages/count_tokens
a host of type `gemini` ─────> providers/gemini.py ─────> generativelanguage.googleapis.com
                                   /v1beta/models   /interactions   :embedContent   /decisions
                 both over providers/transport.py, the key in the host's own header, read when sent

a reply ──> text, thinking as a summary, calls ───────────────────────> as from every host
        └─> what the host wants back, unread ──> REASONING_ENCRYPTED_VALUE ──> the store
the next request ──> `context_of` ──> made by this host type and model, and after the last summary?
                                          ├─ yes ──> sent back as it came
                                          └─ no ───> left out
```

- **What a host wants back is kept unread and returned unread,** to the type and model that made it and to no other.
- **Every view goes by `Capabilities`:** a new type adds a module, and no view learns its name.

## Sub-agents, and what else an agent has elsewhere

Asked by the user on 2026-12-13, in the session, after the host types were cut: "I want to know if we made agents a tool, and can we add that if not. Would this make it possible to have subagents. In this way our OS tools agent could be fully featured to match codex or other agents."

**The answers.** Agents were not made a tool. One can be added, and it is what a sub-agent is. With it, and with four more things the user chose, the New Agent has what Codex and its like have. It is cut into twelve packages, [WP-256](#wp-256-the-loop-reads-the-log-by-owner) to [WP-267](#wp-267-documentation-of-the-third-part). None is built.

### What the source has today, for sub-agents

Read on 2026-12-13, at `52edd69`, by a reader I sent, with the file and line of each point; I checked the ones marked ✓ myself. Each package checks again what it builds on.

- **No run starts another agent.** `generate_text` (`src/tools/tureen.py:596–732`) asks another model once, "with no history and no tools": one call and its result in the log, nothing written while it runs. No tool, no step of a recipe and no path of the engine starts an agent's run. [Step 7 found the same](step-7.md) on 2026-12-05 ✓.
- **Tureen's MCP server offers the single-request tools alone** (`src/mcp/server.py:638–652`): each call is one run of the kind `tool`. `tureen run` starts an agent's run, and nothing a model can call does.
- **The engine was built for sub-agents, and little uses it.** `RunContext.subagent` takes a parent sub-agent and a parent call (`engine/run.py:437`). Every event takes a `subagentRunId` ✓. `runs/stopSubagent` stops one and what is under it, by hooks a kind sets (`engine/engine.py:450–470`). A sub-agent still open when a stretch ends is closed as suspended and may go on under the same id (`engine/engine.py:668–673`). The reader nests one under another (`engine/reader.py:905–919`), and the timeline has a row for one, indented by depth, with a Stop (`widgets/timeline.py:693–754`).
- **Who uses it today:** a comparison's columns (`comparison.py:369`), an outside MCP server being started (`tools/starting.py:166`), and a server's question (`tools/executor.py:1741`). The protocol's page says "each sub-recipe"; nothing writes one.
- **The loop already passes over events that have an owner** (`agent/loop.py:305`, `:317`, `:386`, `:416`, `:437`; `chat_run.py:507–509` ✓). A child's work in the same log is therefore unseen by its parent's model. Nothing yet reads the log as a child would.
- **A tool cannot reach its run.** `ToolContext` has no `RunContext`, no event and no interrupt (`tools/types.py:181–240`). The one call that waits across stretches is an outside server's question, held in memory and lost at a restart (`tools/executor.py:1694–1791`).
- **The calls of one reply run side by side,** up to `limits.parallel_tool_calls`, and are put in order where a write's path meets another's or one is a command (`tools/executor.py:760`, `:1984–2045`). Nothing orders calls between agents.
- **Turns and tool calls are counted from the log each time,** not kept (`agent/loop.py:302–305`, `tools/executor.py:2240` ✓).
- **Two presets,** `conductor` and `agent` (`agent/presets.py:40` ✓). A recipe's run has one of them, and a prompt recipe runs as the same loop on the same run (`agent/player.py:291`, `:562`).
- **A recipe holds what a named agent needs** (`agent/recipe.py` ✓): a prompt and its instructions, typed variables, roles, tools that may only narrow, settings that may only tighten, a schema for its answer, a preset, a check.
- **Not there at all** ✓: a project's instructions file; a plan the agent writes (the activity events carry only a call's progress, `tools/executor.py:913–938`); a command that outlives its call; a time limit for a run.
- **Not checked by the reader:** whether a sub-agent's text, which `run_derived.py:88–119` turns into message rows of the session, could reach a model by another way than `context_of`. [WP-256](#wp-256-the-loop-reads-the-log-by-owner) checks it.

### What three other agents do

Read from their sources on this machine on 2026-12-13 by a reader I sent (Codex at `9e51c74` and goose at `51f875e`, both of 2026-11-26, and OpenHands' software-agent-sdk). I have not read the files myself. The files are in [the references](../references.md).

| | Codex | goose | OpenHands' SDK |
| --- | --- | --- | --- |
| The tools | `spawn_agent`, `send_input`, `wait_agent`, `resume_agent`, `close_agent` | `delegate` | `task` |
| Waiting | The parent goes on working. It waits when it chooses, and is told when a child ends. | The parent's turn waits for the children | The call waits |
| At once | 6 | 5 | 1, unless a setting is raised |
| Children of children | None by default | None | None by the agents built in |
| The child's model | The parent's, unless the call, a setting or a role names one | The parent's, unless a recipe, the environment or the call names one | The parent's, unless its definition names one |
| Its tools | The parent's; a role may take some away | The parent's extensions, or fewer | What its definition lists, and no more |
| Folder, sandbox, approvals | The parent's, never wider | The parent's | The parent's; **a definition may turn asking off, and with no handler set a child's calls run unasked** |
| What it sees of the parent | Its task, or a copy of the whole history | Its task, and a text of context | Its task |
| Named agents | Roles: three built in, and files in a folder | Recipes, and agent files | Markdown files |
| What comes back | Its last message, whole | An answer given through a tool | Its last message |
| A child's question | To the person, marked with the child | To the person, through the parent, not marked | To the application's handler |
| Limits | One budget for the tree | A turn limit for a child | A turn and a cost limit for a child |
| Kept as | A thread of its own, linked | A session of its own, linked | A conversation under the parent's |

All three tell their models the same things: delegate sparingly; two children must not write the same files; a child is not alone in the code. Codex's words go further: not to start a sub-agent unless the person or the project's instructions ask for one.

### Decided on 2026-12-13, for sub-agents

Two rounds of questions in the session. The numbers go on from [the host types'](#decided-on-2026-12-13-for-the-host-types).

| | Matter | Decided |
| --- | --- | --- |
| 25 | How a parent uses sub-agents | **In the background, as Codex:** it starts one and goes on working, waits when it chooses, sends more, and closes one. The lead recommended a call that waits; the user chose this. |
| 26 | A named sub-agent | **A recipe.** No second format. |
| 27 | An agent's run as a tool for a client of Tureen's MCP server, or for `tureen tools call` | **Later, a package of its own.** |
| 28 | What else is cut now | **All four offered:** a project's instructions file, a plan the agent keeps, commands that keep running, a time limit for a run. |
| 29 | Where a sub-agent lives | **Inside the parent's run.** In the user's words: "we can document 'sessions of their own, linked' as an option for later". |
| 30 | The parent answers while sub-agents work | **The run waits for them.** Each one's answer is given to the parent, who gets a turn to use it. |
| 31 | The instructions file | **A switch on each folder, asked once.** Read, it is the project's words, below Tureen's rules, and never widens what a run may do. |
| 32 | The tools' switch in a new session | **On for the New Agent.** Off for a Conductor, where it is a switch. |

**Settled by the lead,** each **proposed** until its package starts:

- **The tools are named after Codex's:** `spawn_agent`, `wait_agent`, `send_input`, `close_agent`, `list_agents`. A model that has used the one knows the other.
- **A child begins with its task alone,** not a copy of the parent's history.
- **Its model is the parent's** unless the call names a role or an allowed model, checked as `generate_text`'s is.
- **Its tools and folders are the parent's or fewer, never more.** [Step 6](step-6.md) and [step 7](step-7.md) wrote this rule before there was anything for it to act on.
- **No children of children.** A child is not offered the five tools.
- **Three at once,** by a setting.
- **The run's limits are the tree's:** Maximum tool calls, the cost and the time are counted over every agent. Each agent has its own turns.
- **The five are not tools of the ordinary kind,** since a tool cannot reach its run: they are the loop's own, as `find_tools` is.

### What follows from these, for sub-agents

- **One run holds a tree of agents,** in one log, each event marked with whose it is. History has one entry for it.
- **A run ends when every agent of it has ended.** A parent that answers early is given what comes in and answers again.
- **Nothing of an agent is kept that the log does not hold.** A stretch that ends for a question closes every agent as suspended, and each goes on from the log, after a restart of the daemon too.
- **A question from any agent is the run's question,** and names who asks. An answer "for this run" covers the tree.
- **What tells a parent that a child has ended is a message kept in the log,** not a note added to one request: a note costs a host its cache and a model its reasoning ([WP-251](#wp-251-prompt-caching-for-every-host-that-takes-it), [WP-243](#wp-243-reasoning-carried-between-turns)).
- **Agents on one local model take turns,** since a loaded model takes one request at a time. Sub-agents are quicker than one agent only across hosts, or on a host that serves several requests at once.
- **The four other things are built after sub-agents, and each says what it is for a child:** the time covers the tree, a child reads the same instructions file, each agent has its own plan, a command belongs to the agent that started it.
- **On for the New Agent (decision 32) means its instructions say when to delegate.** The words are proposed by the lead and are the user's at the stop.

### How sub-agents fit

```
the run: one log, one set of limits, one set of answers
 └─ the parent ── turn ── turn ── turn ────── waits ── turn ── answers ──> the run ends when all have ended
       │ spawn_agent            ▲ told, in a kept message: "a has answered"
       ├─ child a, its events marked a ── turn ── turn ── answers ─┘
       └─ child b, its events marked b ── turn ── must ask ──> every agent comes to its next safe point
                                                               the stretch ends with the question, naming b
                                                               answered ──> each goes on from the log
```

## The packages

One at a time, in this order. Sizes are S, M and L, and are guesses. **More rows follow if the user describes more.**

| Package | What | Size |
| --- | --- | --- |
| [WP-240](#wp-240-the-output-cap-worked-out-for-each-model) | The output cap, worked out for each model | L |
| [WP-241](#wp-241-a-reply-cut-off-as-it-reasoned) | A reply cut off as it reasoned | L |
| | **[Stop and look](#stop-and-look):** a list for the user to try, native, with the model that showed the fault | |
| [WP-242](#wp-242-the-two-apis-measured) | The two APIs, measured with real keys. No source. | L |
| [WP-243](#wp-243-reasoning-carried-between-turns) | Reasoning carried between turns: what a host wants back, kept unread and returned | L |
| [WP-244](#wp-244-the-anthropic-host-type) | The Anthropic host type: chats, comparisons, model-to-model, agent runs | L |
| [WP-245](#wp-245-anthropics-refusals) | Anthropic's refusals: in words, and the host's switch for the fallback | M |
| [WP-246](#wp-246-the-gemini-host-type-chat) | The Gemini host type: chat, on the Interactions API with nothing stored | L |
| | **[Stop and look: the two hosts](#stop-and-look-the-two-hosts)** | |
| [WP-247](#wp-247-gemini-embeddings) | Gemini embeddings: text and images | M |
| [WP-248](#wp-248-gemini-images) | Gemini images | M |
| [WP-249](#wp-249-gemini-decisions) | Gemini decisions | M |
| [WP-250](#wp-250-openais-reasoning-carried) | OpenAI's reasoning, carried | S |
| | **[Stop and look: Gemini's other kinds](#stop-and-look-geminis-other-kinds)** | |
| [WP-251](#wp-251-prompt-caching-for-every-host-that-takes-it) | Prompt caching, for every host that takes it, OpenRouter and Vercel among them | L |
| [WP-252](#wp-252-exact-token-counts) | Exact token counts, where a host has a call for them | M |
| [WP-253](#wp-253-a-pdf-attached-to-a-chat) | A PDF attached to a chat, where the host and model read documents | L |
| [WP-254](#wp-254-web-search-by-the-host) | Web search by the host, in chats and agent runs | L |
| [WP-255](#wp-255-documentation) | Documentation | M |
| | **[Stop and look: caching, a PDF and search](#stop-and-look-caching-a-pdf-and-search)** | |
| [WP-256](#wp-256-the-loop-reads-the-log-by-owner) | The loop reads the log by owner. No behaviour changes. | M |
| [WP-257](#wp-257-a-sub-agent-in-a-run) | A sub-agent in a run: `spawn_agent` and `wait_agent` | L |
| [WP-258](#wp-258-talking-to-a-sub-agent-and-ending-one) | Talking to a sub-agent, and ending one; the run waits for its agents | L |
| [WP-259](#wp-259-approvals-questions-and-limits-over-a-runs-agents) | Approvals, questions and limits over a run's agents | L |
| [WP-260](#wp-260-agents-in-one-folder) | Agents in one folder | M |
| [WP-261](#wp-261-a-recipe-as-a-sub-agent) | A recipe as a sub-agent | M |
| [WP-262](#wp-262-the-views) | The views: the timeline, the cards, the Activity window, the commands, the switches | L |
| | **[Stop and look: sub-agents](#stop-and-look-sub-agents)** | |
| [WP-263](#wp-263-a-time-limit-for-a-run) | A time limit for a run | S |
| [WP-264](#wp-264-a-projects-instructions-file) | A project's instructions file | M |
| [WP-265](#wp-265-a-plan-the-agent-keeps) | A plan the agent keeps | M |
| [WP-266](#wp-266-commands-that-keep-running) | Commands that keep running | L |
| [WP-267](#wp-267-documentation-of-the-third-part) | Documentation of the third part | M |
| | **[Stop and look: the last](#stop-and-look-the-last)** | |

**What depends on what.** WP-240 needs nothing of this step. WP-241 needs WP-240: its failure names the cap that was sent.

- **WP-242** needs the two key files and nothing built. It may be run before WP-240 if the keys are there first.
- **WP-243** needs WP-242: what breaks a signed block decides what it does at a note.
- **WP-244 and WP-246** need WP-240 (the cap, and the model's own most), WP-241 (a reply cut at its length), WP-242 and WP-243. Neither needs the other.
- **WP-245** needs WP-244. **WP-247, WP-248 and WP-249** each need WP-246 and none of the others. **WP-250** needs WP-243.
- **WP-251 to WP-254** need both host types. WP-253 follows WP-251, since a document is sent again on every turn. WP-254 needs WP-243.
- **WP-255** is the last of the second part.
- **The third part needs nothing of the second** but its order: it changes the same loop as WP-240, WP-241, WP-243 and WP-251, and is built after them. **WP-256** comes first; **WP-257** needs it; **WP-258** to **WP-262** each need WP-257, in this order, WP-262 last. **WP-263** to **WP-266** need WP-256 to WP-259, since each says what it is for a child, and none needs another of the four. **WP-267** is last.

Every package also meets the [agent brief](agent-brief.md)'s "done": the tests it touched pass, `ruff` and `mypy` are clean, and nothing is left running.

**Safety, for every package of this step.** [Step 9's rules](step-9.md#the-packages), whole, with these changes:

- **Data.** Never Tureen's real data folder, database or keyring, but for one thing: the stored run named above may be read, with the database opened read-only (`file:…?mode=ro`), while the daemon is live. Nothing is written there.
- **Models.** A scripted model throughout. A real one only at a stop, on the user's word, and then a free or the cheapest one; none is installed or loaded.
- **The two companies' APIs,** from WP-242 on: a real request only where the package's "done" names one, with the cheapest model that shows the point, and what it was charged is reported. **About $5 for each company over the whole step** (decision 19), with a running total kept on this page. **So far, by list price: Anthropic $0.07, Google $0.11** (WP-242 and three more points for WP-244's brief, 2026-12-13). The keys are two files the user makes, `~/.config/tureen/anthropic.key` and `~/.config/tureen/google.key` as the user made them (2026-12-13), beside the others: read when a request is sent, never printed, and never in a log, a fixture, a page or a commit. Nothing that names the user's account goes into a fixture. No request is made to provoke a refusal or a safety block.
- **Signals.** None but the reaper's one. Never a process group, PID 0 or -1, `killall`, `pkill` or `os.killpg`. Every process a test starts ends by itself at a deadline.
- **The disk** has about 9 GB free (2026-12-13): a builder still copies no large file and says what it wrote.
- **Tests.** A builder runs the test files it touched and the ones its package names, headless, as the repository's test setup does. The whole suite runs in CI.
- **Strings.** A package that adds or changes one translates it in all 14 catalogues.

---

### WP-240. The output cap, worked out for each model

**Builds.**

- **The setting:** default null, which is automatic; 0 sends no cap; a positive number is fixed. `DEFAULT_MAX_OUTPUT` goes.
- **Its label and help** say the three meanings, and that a number above the model's own most is brought down to it.
- **One pure function** in `src/agent/context.py` (the name **proposed:** `output_cap(setting, window, details, takes) -> Optional[int]`, None for no cap sent), with its constants beside it, `FLAT_OUTPUT = 8192` and the ceiling of 32,768 (the name **proposed:** `AUTO_MOST`):
  - a host or model that takes no cap (`num_predict` in `left_out`): None, whatever the setting;
  - 0: None;
  - a positive number: the smaller of it and the model's `max_completion_tokens`;
  - null: the least of the model's `max_completion_tokens`, a quarter of `window.limit` and the ceiling, of those that are known; `FLAT_OUTPUT` where neither of the first two is.
- **Three readers, one number:** `_sending` (the request's `num_predict`), `_Stretch.output` (the measure, and through the wire the chat estimate's `output_allowance`), and `_summarise` (`summary.cap` and `summary.keep`). `summary.cap` no longer reads the setting for itself: it is given the cap, and keeps its `CAP` for a run with none. **Its own share of the context is an eighth, not the quarter this point first said** (the user's, 2026-12-13, [the figures](#the-share-in-figures)).
- **A context learned after the first request** (`loop.py`, where `asked_loaded` is set) has the cap worked out again, and the wire and the measure set again with it.
- **Preferences:** the word "Automatic", dim, at the end of the row while its field is empty. Built for any number that may be empty: an optional word on the descriptor for its empty state, drawn by `SettingRow`; only this setting gives one. Emptying the field and applying returns to automatic, and so does Reset to Default. Wherever else the row is drawn, it follows.
- **A recipe and a session** may still hold a number or 0. Null in either is automatic. The recipe's Changes list says "automatic" for null, not an empty value. `documentation/recipes.md` says today that this setting has no direction and a recipe's value replaces the person's: it gains what null and 0 mean there.
- **The settings file** ([WP-227](step-9.md#wp-227-the-settings-file-and-its-export), [WP-228](step-9.md#wp-228-import-what-is-applied-and-what-waits)): a stored null exports and imports as null; an import that sets the key still waits for the window.
- **The Conductor's row** of [the figures](#the-share-in-figures), measured from the real preset with `_fixed`, and the table checked against the function.

**Reads.**

- [The user's page](../max-completion-tokens-prompt.md), "Change 2".
- `src/agent/context.py`'s module text, on what a context is for each kind of host.
- [Step 4](step-4.md), the output cap's point and [row 25](step-4.md#left-open); [settings storage](../decisions/settings-storage.md), the settings of step 4; [Conductor](../conductor.md), "Cost and context".

**Touches.** `src/agent/context.py`; `src/agent/loop.py` (`_sending`, `_Stretch`, `_request`, `_summarise`); `src/agent/summary.py`; `src/settings_registry.py`, `src/settings_descriptors.py`; `src/widgets/setting_rows.py`; the recipe's Changes list (`src/widgets/recipe_form.py`, as found); `po/`, 14 catalogues; `documentation/agents.md` and `documentation/recipes.md`; their tests.

**Tests that list this by hand,** to be changed and run before the builder reports:

- `tests/test_settings_store.py:171` (`'agent.max_output_tokens': (4096, {}, True, True)`), and `:198` and `:533`, which name the key.
- `tests/test_preferences.py:848` (resolves to `DEFAULT_MAX_OUTPUT`), and `:748` to `:762`.
- `tests/test_settings_file.py` and `tests/test_settings_import.py`, which set the key: null must travel as automatic.
- `tests/test_agent_summary.py`, `test_agent_cost.py`, `test_cli_agent.py` and `test_agent_view.py`, which set the key to a number, and `test_agent_cost.py`, which patches `AgentKind._wire`.
- **Every loop test that sets nothing and reads the cap sent, `output` in a reply's `context`, or `output_allowance`:** they hold 4096 without naming the setting. Found by what fails in `tests/test_agent_*.py`, `test_chat_run.py`, `test_recipe_agent.py` and `test_workspace.py`, not by a search for the key.
- `tests/test_model_tools.py`'s leak tests, which hold every run's kept settings.
- The documentation's tests (`test_*documentation*`), where they hold a page's defaults to the source.
- `tests/test_i18n.py`.

**New tests.**

- **The function, as a table:** details with `max_completion_tokens` and a large context; the same with a `max_completion_tokens` larger than the context's quarter; a local model at a 4096 context with none; nothing known (the flat fallback); a model's most above the ceiling; a fixed number below the model's most, above it, and above the ceiling (kept); 0; a model that takes no cap.
- **One loop test that the cap sent, `output` in the reply's `context`, `output_allowance` and the summary's cap agree;** and one with a context learned after the first request.
- **Preferences:** the empty row reads "Automatic", takes a number, and returns to automatic when emptied and when reset.
- **The settings file and a recipe:** null travels and reads as automatic.

**Pages changed with it.** `documentation/agents.md:88` (the default and the three meanings; that an emptied field no longer leaves the cap to the host); `documentation/recipes.md:140`; [step 4](step-4.md)'s point on the output cap and row 25; [settings storage](../decisions/settings-storage.md)'s list of step 4's settings; [Conductor](../conductor.md)'s point on cost and context; [engine protocol](../engine-protocol.md)'s on turns and steps; [settings inventory](../settings-inventory.md); [source map](source-map.md). The plan's pages among them, all but the source map, have a dated note since 2026-12-13 that says the change is planned and not built; the package adds what was built beside each. The two pages under `documentation/` say what the application does and are changed only with the code. Unrelated 4096s (read sizes, fixtures, a context's size) are left alone.

**Out of scope.** The cap of a chat, a single response, a comparison and a model-to-model conversation, which stays the tab's own option. `generate_text`'s `max_tokens`. Whether a recipe's cap may only tighten. Showing the cap in use in the Agents tab.

**Done when.** The table's rows pass. The three readers agree in a test, and again after a context is learned late. Preferences returns to automatic both ways. `test_i18n` passes. The builder's report has the Conductor's figures.

**Done on 2026-12-13** (`1353a57`), by a builder on Opus and a fix round, read by a reviewer who saw the diff and this page and not the builder's report.

- **What the build proved wrong here:** the summary's cap at a quarter of the context. With the automatic cap a quarter too, the older part of a run whose context has just filled is under three eighths of it, and `summary.worth` wants twice the summary's cap: no run on a context of 131,072 or less would have summarised, and each would have ended as full. Found by the builder, confirmed by the reviewer and by the lead's arithmetic, and put to the user, who chose **an eighth for the summary's own request** ([the figures](#the-share-in-figures)). A test fills a context on the automatic cap from the run's own rounds and holds one summary; it fails with the quarter put back.
- **Built as written:** `output_cap`, `FLAT_OUTPUT`, `AUTO_MOST` in `agent/context.py`; `loop.capped`, read by `_sending` and again where the context is learned after the first request, before the request is estimated; `summary.cap(output, limit)`; `Descriptor.empty`, a word for a nullable setting's empty state, drawn dim by `SettingRow` once the row's value has come and while no error shows; the same word in a recipe's Changes list and, through `import_words.value_words`, in the import window and the terminal.
- **Not asked and kept:** `import_words.value_words` reads the descriptor's word, so that the three places say the same.
- **Left as they are, by the lead:** a first request refused as too long on a host whose context is not yet known reads the flat 8,192 where it read 4,096 (the reviewer's point, plausible, not shown); a field emptied and not yet applied reads "Automatic", which the row's rule allows.
- **Tests:** the files that touch the changed modules, each passing: `test_agent_summary` 75, `test_agent_cost` 41, `test_preferences` 118 (and delayed, 333 handoffs), `test_settings_import` 74, `test_settings_store` 52, `test_chat_run` 201, `test_recipe_*` 209, `test_model_tools` 89, `test_workspace` 19, `test_*documentation*` 47, `test_i18n` 5, `test_architecture` 23, `test_import_*` 22, four `test_cli_*` files, `test_agent_folders_page` 29, `test_window_daemon` 20; ruff and mypy clean. No whole-suite run here: CI on PR 41.
- **New strings:** "Automatic", and the setting's help.

---

### WP-241. A reply cut off as it reasoned

**Builds.**

- **The rule, in one place** beside `chat_run.said_nothing`: no text, no call, reasoning, and `done_reason` `length`. It also says whether the reasoning holds a literal `<tool_call>` or `<function=`. `said_nothing`'s three answers are kept as they are for every other reply. All five kinds read it; nothing found in a reasoning is parsed.
- **An agent's run treats it as a cut call.** The reply's end keeps the mark `again: 'cutReasoning'`, the next request carries the note `CUT_REASONING`, and a second such reply fails the run with the code `length`. The note is a constant beside `CUT_OFF` and `NUDGE`, English as they are (**proposed:** "Your last reply was cut off at its length limit while you were still reasoning, so it gave no answer and no tool call. Reason briefly, then answer or call a tool. Tool calls go in the tool-call channel, never as text in your reasoning.").
- **The agent's failure names the cause and the remedy** (**proposed:** "The model’s reply was cut off at its length limit of {0} tokens while it was still reasoning, even when told so. Raise Maximum reply length, or turn thinking off for this model."). The number is the cap that was sent, since with an automatic cap a person has no other way to know it; where none was sent, the words say the host cut it.
- **A chat's turn fails at once,** in words, with the code `length`. Quick ask follows and keeps its Retry.
- **A single response** fails its run the same way.
- **A comparison's column** fails alone, in the same words, and the other columns go on.
- **A model-to-model turn** fails as it does today; its words name the cause in place of "returned no usable text answer" where the reply was cut as it reasoned.
- **The words of those four** are made by one function, and name the tab's "Maximum output tokens" where the request named a cap, and the host where it did not (**proposed:** "The reply was cut off at its length limit of {0} tokens while the model was still reasoning, so it gave no answer. Raise Maximum output tokens, or turn thinking off.").
- **The added sentence,** in the note and in every failure, where the reasoning holds the literal markers (**proposed:** "The model wrote its tool calls as text in its reasoning, which Tureen does not run.").
- **The window.** The agent view's turn line says the reply was cut off as it reasoned and the model was told (`turn_note`, a new string). A failed run reads as ended, with the failure's words, and not as working. The chat, the single response, a comparison's column and a model-to-model turn each show the failure where they show any other.
- **The terminal.** `tureen run` and `tureen chat` print the failure and end with the status a failed run has; so does any command that starts one of the other kinds. Checked, not assumed.

**Reads.**

- [The user's page](../max-completion-tokens-prompt.md), "Change 1". The stored run, read-only.
- [Architecture: small local models](../architecture.md#small-local-models); [Conductor](../conductor.md), "How a turn ends"; [engine protocol](../engine-protocol.md), "Turns and steps" and the small-model rule.
- Who reads `again`: `loop.state`, `agent_view.turn_note`, and whatever in `src/cli` prints a turn. Who reads a run's failure code.
- How each of the three other kinds fails a run, a column and a turn today, and what its view draws of it.

**Touches.** `src/chat_run.py` (the rule, the words, the chat's turn); `src/agent/loop.py` (the mark, the note, the failure); `src/generate_run.py`, `src/comparison.py`, `src/model_conversation.py`; `src/widgets/agent_view.py`, and the other four views only where a failure's words are not drawn already; `po/`, 14 catalogues; `documentation/agents.md` and the page of each other kind where it says how a reply ends; their tests.

**Tests that list this by hand.** `tests/test_i18n.py`. Any test that counts the marks or the turn notes of the agent view. The tests of the three other kinds that hold a reply with no text as complete: each is read, and changed only where its reply is reasoning alone and cut.

**New tests.**

- **The rule, as a table:** text; calls; reasoning alone, not cut; reasoning alone, cut; the same with `<tool_call>`, and with `<function=`; nothing at all, cut; reasoning and text, cut (not this case).
- **The loop:** a scripted reply of reasoning alone, cut, is told once (the note is in the next request, the mark on the reply's end), and a second fails the run with the code `length` and the words, the cap's number in them. One with `<tool_call>` in its reasoning has the added sentence and runs nothing. A reply of reasoning alone that was not cut is asked again as before. The cut-call path is unchanged.
- **The chat kind:** the turn ends failed, with the code and the words, and is not asked again.
- **The single response, a comparison and a model-to-model conversation:** one test each; in the comparison the other column answers.
- **The window:** the agent view draws the turn's line and the failed run's end; each other view draws its failure.

**Pages changed with it.** [Architecture](../architecture.md#small-local-models)'s table; [Conductor](../conductor.md)'s "How a turn ends"; [engine protocol](../engine-protocol.md)'s two points; [step 4](step-4.md)'s point on the output cap; the user documentation named above.

**Out of scope.** Finding a loop inside one reply as it streams. Any reading of calls from a model's text. A reply cut off after it gave some text, which is an answer cut short, as it always was. `generate_text`, which says it already.

**Done when.** The stored run's turn 2, replayed by a scripted model, is told once and then fails in words in the loop, and fails in words in each of the four other kinds. The rule's table passes. `test_i18n` passes.

**Done on 2026-12-13** (`e3024ca`), by a builder on Opus and a fix round, read by a reviewer who saw the diff and this page and not the builder's report.

- **The rule** is `chat_run.cut_reasoning(reply, done)`: None where the reply is not this case, else whether its reasoning holds `<tool_call>` or `<function=` (`CALL_MARKERS`). `said_nothing` is unchanged.
- **The agent's loop:** the mark `cutReasoning` (`loop.CUT_REASONED`), the note `CUT_REASONING`, and a flag `callsAsText` on the reply's end, from which the next request knows to add the sentence; both are read from the log, so a failed request, a pause or a restart between the two replies changes nothing. The failure's number is `stretch.output`, the cap on the wire. **A second such reply in a row** fails the run; a reply of another kind between them begins the count again ([left open](#left-open) 34).
- **Where the plan did not fit:** a model-to-model turn has no failure code. It fails as a turn does, paused with Retry turn, in the new words. The other four fail with the code `length`.
- **Changed from the proposal:** the sentence added to the note for the model is in the second person and does not name Tureen ("You wrote tool calls as text in your reasoning. Those are never run."); the sentence a person reads is as proposed. Two wordings were added for a request that named no cap, for the agent and for the other four.
- **The terminal, checked by test:** `tureen run` and `tureen chat` print the failure to the error stream and end with status 1. No command starts a single response, a comparison or a model-to-model conversation.
- **Noted and left, by the lead:** a reply of spaces with reasoning, cut, is still a reply, as `said_nothing` has it; rows 34 to 36 of [left open](#left-open).
- **Tests:** every file that touches a changed module, passing but the three layout tests that always time out here: `test_agent_cost` 53, `test_chat_run` 203, `test_generate_run` 18, `test_comparison_run` 52, `test_model_conversation_run` 66, `test_cli_chat` 41, `test_cli_agent` 55, `test_agent_view` 89, `test_chat_view` 145, `test_comparison_view` 16, `test_quick_ask` 66, `test_model_conversation` 17 (one baseline failure), `test_window_modes` 5, `test_i18n` 5, and 40 more files by module; the delayed aid on the five window files; ruff and mypy clean. One test was seen to fail with the rule read after the calls were cleared.
- **New strings, six,** in all 14 catalogues, each still **proposed** until the user reads it at the stop:
  1. "The reply was cut off as the model reasoned. The model was told." (the agent view's turn line)
  2. "The model’s reply was cut off at its length limit of {0} tokens while it was still reasoning, even when told so. Raise Maximum reply length, or turn thinking off for this model."
  3. "The host cut the model’s reply off at its length limit while it was still reasoning, even when told so. Turn thinking off for this model, or use a model with more room for a reply."
  4. "The reply was cut off at its length limit of {0} tokens while the model was still reasoning, so it gave no answer. Raise Maximum output tokens, or turn thinking off."
  5. "The host cut the reply off at its length limit while the model was still reasoning, so it gave no answer. Turn thinking off, or use a model with more room for a reply."
  6. "The model wrote its tool calls as text in its reasoning, which Tureen does not run." (added to 2 to 5 where it did)
- **To the model, English:** "Your last reply was cut off at its length limit while you were still reasoning, so it gave no answer and no tool call. Reason briefly, then answer or call a tool. Tool calls go in the tool-call channel, never as text in your reasoning.", and where it did, "You wrote tool calls as text in your reasoning. Those are never run."

---

### Stop and look

After WP-241, native, with a list written by the lead. On the user's word, with the model that showed the fault (`qwen/qwen3.5-9b` on OpenRouter, thinking on) and the same task:

- the run goes on past turn 2 where the automatic cap gives the model room, or ends as failed with the words where it loops again; either way it does not end as an empty success;
- the reply's figures show the cap that was sent;
- Preferences: empty reads "Automatic"; 0 and a number; back to empty, and by Reset to Default;
- a small local model at a small context, under a Conductor, still answers;
- a chat, a single response and one column of a comparison, each with thinking on and a small "Maximum output tokens", end as failed, in words;
- **the words themselves,** read by the user: the note to the model and the failures stay **proposed** until then.

**The list, as given to the user on 2026-12-13 (on `e3024ca`).** First: with `.venv` active, build and install; then end the old daemon (close Tureen and everything attached to it, wait 30 seconds; `ps` shows `tureen daemon` with its start time), since a daemon of the same version keeps the old code. No database change in these two packages. The rows as above, with these as built:

1. **Preferences, Tools, Limits:** *Maximum reply length (tokens)* is empty and reads a dim "Automatic" at the row's end. Type 2000 and apply: the word goes and Reset shows. Type 0: kept as 0. Empty the field and apply: "Automatic" again. Type a number and press Reset to Default: "Automatic" again.
2. **The run that showed the fault** (`qwen/qwen3.5-9b` on OpenRouter, thinking on, the same task): it either goes on past turn 2, or a turn's line reads "The reply was cut off as the model reasoned. The model was told." and, if it happens again at once, the run ends **failed** with words that name the cap. It does not end as completed with an empty answer.
3. **The cap that was sent** is in a reply's figures (its `context`, `output`): for that model the least of its own most, a quarter of its context and 32,768.
4. **A small local model at a small context, under a Conductor,** still answers; where its context fills, the run summarises ("Summarising earlier work") and goes on, and does not end as full.
5. **A chat,** thinking on, *Maximum output tokens* small (say 60), a question that makes the model think: the turn fails at once with "The reply was cut off at its length limit of 60 tokens while the model was still reasoning, so it gave no answer. Raise Maximum output tokens, or turn thinking off." **A single response** the same. **A comparison** with one such column: that column fails alone in those words and the other answers. **Quick ask** says it and keeps Retry.
6. **The terminal:** `tureen chat` and `tureen run` on such a model print the failure and end with status 1.
7. **The words,** which stay proposed until read: the six strings and the two notes to the model under [WP-241](#wp-241-a-reply-cut-off-as-it-reasoned)'s "Done", and "Automatic" with the setting's help under [WP-240](#wp-240-the-output-cap-worked-out-for-each-model)'s.

**Also told:** each of the loop's marks has its own "once", so a model that alternates between kinds of empty reply runs to Maximum turns and is not failed by them ([left open](#left-open) 34, the user's if wanted); and "Raise Maximum reply length" cannot help where the cap sent is already the model's own most.

**The user's report, 2026-12-13, row 2** (`qwen/qwen3.5-9b` on OpenRouter, thinking on, the prompt that showed the fault): turn 2 failed with the host's own words ("Upstream error from PrimeIntellect … temporarily available"), and the run went on; turn 3 read "The reply was cut off as the model reasoned. The model was told."; in turn 4 the model reasoned briefly and answered. "All this behavior in Tureen seemed correct." The cap for that model works out at 32,768 (its most is 40,960 and its context 262,144, by OpenRouter's list that day). The other rows and the words are not yet reported.

What else the user reports is written here.

---

### WP-242. The two APIs, measured

**Builds.** No source. Scripts in `docs/new-features/experiments/wp242/` that send requests to both APIs through Tureen's own `Transport`, and a `results.md` beside them, as [OpenAI's page](../../openai-provider.md) has its "checked against" part.

**Measured on Anthropic,** with `claude-haiku-5-5`, and one request on a dearer model only where Haiku cannot show the point:

- the model list: its pages, every field, the `capabilities` tree of each model, and whether it says that thinking cannot be turned off;
- a stream of text, of a thinking summary and of a tool call: every event as it comes, and the usage at the end;
- each of Tureen's thinking levels sent to each model, and which are taken;
- a reply cut at `max_tokens` while it thought (WP-241's case);
- a history as Tureen keeps one: two user messages in a row, a note in the middle, an assistant message with calls and no text, results, an image;
- **thinking blocks:** a history with every block sent back; with none; with a note in one request and not in the next; after a summary; and each again with `drop_block`: which is refused, and which loses blocks without a word;
- structured output with one of Tureen's schemas, and a request for JSON with no schema;
- Tureen's own tool definitions sent whole;
- the errors: a wrong key, an unknown model, an input too long, a rate limit's headers;
- the fallback: that the request is taken with the beta, and which field would name the model that answered. **No refusal is provoked:** its shape is taken from the documentation;
- caching: a marker, the same request twice, the two counts, and the least that caches;
- the count call against the usage of the same request;
- a PDF of two pages as a `document`, and one search by the server tool.

**Measured on Google,** on the free tier where it serves, else with the cheapest Flash-Lite model:

- the model list: its pages, every field, the methods of each family, and how a chat, an embedding, an image and a decision model are told apart;
- **the Interactions API with nothing stored:** the shape of a history of several turns with calls and results; where `store: false` goes; whether the `Api-Revision` header is needed;
- a stream of text, of a thought's summary and signature and of a function call, the names in `usage`, and the statuses;
- the names in `generation_config` for the sampling options, the cap, stop words and a seed; the thinking levels each model takes;
- **thought steps:** a history with them sent back; without them; after a summary and a note: which is refused;
- Tureen's tool definitions, since a function's declaration takes part of JSON Schema only;
- structured output; the errors and a safety block's shape;
- cached tokens in the usage, and the count call;
- embeddings: the reply as JSON, the most inputs in one request, an image, a dimension asked for;
- one image, the smallest, on the cheapest image model, and the settings each image model refuses;
- one decision with the three kinds of question and one image;
- a PDF, and one search;
- what the free tier serves and at what rate.

**Reads.** `src/providers/transport.py`, `src/providers/openai_platform.py`, [OpenAI's page](../../openai-provider.md); Google's index at `aistudio.google.com/llms.txt` and the references it lists for interactions, models, embeddings, tokens and decisions; Anthropic's at `platform.claude.com/llms.txt`.

**Touches.** `docs/new-features/experiments/wp242/` only. Replies kept as fixtures have no key, account, organisation or request id in them.

**Out of scope.** Any source change. Any model but the cheapest that shows a point. A refusal provoked on purpose. Audio, video and the live APIs.

**Done when.** `results.md` answers every point above or says why it could not, with what each host was charged. The lead then brings this page up to date from it, and whatever changes a decision goes to the user before WP-243 starts.

**Done on 2026-12-13,** by the lead, since a builder may call no provider: [the results](../experiments/wp242/results.md), 506 requests kept in `experiments/wp242/out/`, $0.06 and $0.11 by list price. No source, so no commit. Not measured, and said there: a refusal, a safety block and a rate limit (none provoked), and the free tier by request (the key is on a paid tier). Twelve findings change or settle something; the three that are the user's are [left open](#left-open) 9, 32 and 33.

---

### WP-243. Reasoning carried between turns

**Builds.** One way for a provider to get back what its model made, used by no real host yet.

- **A provider's chunk may carry parts for Tureen to keep unread** (a `carried` list on the message, the name **proposed**): each is what the provider will want back, as it made it, with where it stood in the reply: before the text, or with a call.
- **Each kind that asks a chat model writes them** as `REASONING_ENCRYPTED_VALUE`, on the reasoning, the message or the call they belong to. The type and model that made a part are kept with it. How is the builder's reading of [the protocol's decision](../decisions/engine-interface-and-protocol.md), which names a field of the next draft for it, and is put to the lead before code.
- **`context_of` gives them back with the message they came with.** The request's history carries them to the provider, in order.
- **They go only to the host, the type and the model that made them** (the host added by the lead at the package's start, 2026-12-13: a second host of one type may be another account, where a block does not work). For any other they are taken out before the provider is called, in one place, so that no provider is sent a key it does not know. A type says it takes them by a flag of `Capabilities` (**proposed** `carries_reasoning`).
- **After a summary, by a rule the host type gives** (decided 2026-12-13, [left open](#left-open) 33): a type says whether what was made before a summary may be sent after it with a reply that is kept. Anthropic's will say no (measured: such a block fails the request); Gemini's will say yes (measured: a kept call must keep its thought). A part is never sent without the reply it came with. A branch of a chat keeps what was made before the point it branches from.
- **A note stays in what is sent once it was sent** (decided 2026-12-13, [left open](#left-open) 9, after [WP-242](#wp-242-the-two-apis-measured) measured that a note gone from the next request fails it on Anthropic). The nudge, the cut-off note, WP-241's and the stuck-loop warning are kept with the run and sent again in their place in every later request of it, for every host type, so that what one host is sent does not differ from another's. What that adds to a request is reported.
- **Thinking's text is unchanged:** shown, searched and exported as today. What is carried is never shown, searched or exported, and never reaches a tool, a recipe's output or an MCP client.

**Reads.** `src/engine/events.py`, `src/engine/reader.py:653`, `src/chat_run.py` (`context_of`, the writer of a reply's events, the chunk's reading at `:919`), `src/agent/loop.py` (the summary, the notes), [engine protocol](../engine-protocol.md), [storage schema](../storage-schema.md#run_events).

**Touches.** `src/chat_run.py`, `src/providers/base.py`, `src/agent/loop.py`, `src/agent/summary.py`; the scripted provider of the tests. No schema change: the event is stored as every event is.

**Tests that list this by hand.** `tests/test_checklist.py:56` (the events), `tests/test_engine_records.py`, `tests/test_reader.py`; the tests that list the flags of `Capabilities`; `tests/provider_fixture.py`.

**New tests.** A scripted provider that makes a part with a reply and refuses a request where it is missing or changed: a chat of three turns, an agent's run with calls, a comparison's column, a model-to-model turn. A change of model, and of host, in a chat: nothing is sent to the other. After a summary: nothing from before it. A branch. A provider without the flag is never given the key. An export and a search hold nothing of it.

**Out of scope.** Any real host. Encrypting what is kept: it is in the database as the rest of a run is. Carrying across an import or an export.

**Done when.** The scripted provider's four kinds pass. The size a part adds to `run_events` is reported for a part of 4 KiB over a run of 30 turns.

---

### WP-244. The Anthropic host type

**Builds.** `src/providers/anthropic.py`, kind `anthropic`, label "Anthropic", the fixed address `https://api.anthropic.com`, a key required, paid by type.

- **The key goes in `x-api-key`,** with `anthropic-version`. The builder reads how `Transport`'s `prepare` gives a key its header and names this one there.
- **The model list,** every page, to Tureen's details: the context from `max_input_tokens`, `max_completion_tokens` from `max_tokens`, and images, structured output and the thinking levels from `capabilities`.
- **A chat, streamed.** The system prompt apart; text, images, calls and results as content blocks; a history's results gathered as the API wants them. The events to Tureen's chunks: text, thinking from the summary, calls whole at the end of their block, and a last chunk with the stop reason and the usage.
- **`max_tokens` on every request:** the cap [WP-240](#wp-240-the-output-cap-worked-out-for-each-model) works out, and the model's own most where none is to be sent.
- **Thinking:** `adaptive`, the summary asked for, and Tureen's levels onto `effort`. Off is offered only for a model that takes it. A model with a budget and no effort is offered with thinking on or off (**proposed**).
- **Sampling is left out** and said to be (`left_out`). Stop words are sent.
- **Structured output** by schema. A request for JSON with no schema is refused in words unless WP-242 found a way.
- **Tools** with the choice left to the model.
- **The stop reasons:** `max_tokens` is `length`, so [WP-241](#wp-241-a-reply-cut-off-as-it-reasoned)'s rule holds here; `tool_use` and `end_turn` as every host's; `refusal` fails in words until [WP-245](#wp-245-anthropics-refusals).
- **The usage:** input, output, and the cached and written counts, with the input given whole as the other types give it.
- **Thinking blocks carried** by [WP-243](#wp-243-reasoning-carried-between-turns), with `drop_block` if WP-242 showed it is needed for a request never to fail on one.
- **The errors** in Tureen's words: the key, the model, the rate, an overloaded host, an input too long (`too_long`).
- **A page,** `docs/anthropic-provider.md`, as [OpenAI's](../../openai-provider.md): what each kind has, the requests, what was checked against the real API and what it cost.

**Reads.** WP-242's results (`docs/new-features/experiments/wp242/results.md`); `src/providers/openai_platform.py`, `base.py`, `transport.py`, `registry.py`, `__init__.py`; the Claude API reference's pages for streaming, thinking and errors.

**Touches.** `src/providers/anthropic.py`, `registry.py`, `__init__.py`, `transport.py`, `src/meson.build`; `po/`.

**Tests that list this by hand.** The ten files [named above](#what-the-source-has-today-for-a-host-type), each read for whether a new kind belongs in its list; `tests/test_i18n.py`.

**New tests.** `tests/test_anthropic.py`, from WP-242's fixtures: the list, a stream of each kind, each stop reason, the usage's sum, each error, a history of every shape Tureen keeps, the cap sent when the setting is 0, the levels by model, what is left out.

**Out of scope.** Refusals' fallback (WP-245). Caching, the count call, PDF, web search (WP-251 to WP-254). Sign-in without a key. Claude through a cloud company. Batches, files, the server's own compaction and memory.

**Done when.** The tests pass. A chat, a comparison's column, a model-to-model turn and an agent's run of several calls are made on the real API with `claude-haiku-5-5`, and the page says what was checked and spent. The host editor shows the type with no source outside `src/providers/` changed for it.

---

### WP-245. Anthropic's refusals

**Builds.**

- **A refusal in words:** a reply that ends `refusal` fails with a code of its own (**proposed** `refusal`) and a sentence that names the category the host gave. What had streamed of it is treated as WP-242 and the reference say.
- **A switch on a host** of a type that has a fallback: "Let another model answer a declined request" (**proposed**), on to begin with. A column of `hosts`, version 34 of the schema (**proposed**), shown in the host editor for such a type alone.
- **On,** a request to a model that has the fallback asks for it (`fallbacks: "default"`, the beta's header). Off, or on a model without it, nothing is asked.
- **The reply says which model answered** where it was not the one asked: in its figures, and in its stored model. A comparison's column and a model-to-model turn show it too.
- **What was carried for the model asked is not sent to the one that answered.**

**Reads.** WP-242's results on the fallback; the Claude API reference's part on refusals; `src/settings_store.py:52` and `:663–678` (a host's own values), the host editor, `src/bubbles.py`.

**Touches.** `src/providers/anthropic.py`, `src/settings_store.py` or `src/database.py` (the column), the host editor, `src/bubbles.py`, the kinds' failure words; `po/`.

**Tests that list this by hand.** The tests that hold the schema's version and `hosts`' columns; `tests/test_i18n.py`; the tests that list failure codes.

**New tests.** A scripted refusal in each kind, with the switch off and on; a model without the fallback; the model that answered, shown and stored; the upgrade from 33, with its backup.

**Out of scope.** A fallback of Tureen's own to another host. A refusal provoked on the real API.

**Done when.** The tests pass, and one real request with the switch on is taken by the API. [Storage schema](../storage-schema.md) has the column.

---

### WP-246. The Gemini host type: chat

**Builds.** `src/providers/gemini.py`, kind `gemini`, label "Google Gemini", the fixed address `https://generativelanguage.googleapis.com`, a key required, paid by type. A person on the free tier may mark their host as not paid, as for any host.

- **The key goes in `x-goog-api-key`.**
- **The model list,** every page: the context, `max_completion_tokens` from `outputTokenLimit`, whether it thinks. What kind a model is comes from its methods where they tell, and from a short table by hand where they do not. Speech, music, video, live and agent models are not listed.
- **A chat on the Interactions API,** `store: false` on every request, the whole history each time, in the shape WP-242 found. The stream to Tureen's chunks: text, thinking from the summaries, calls, and a last chunk with the status and the usage.
- **The cap** as `max_output_tokens`. A status of `incomplete` is `length`.
- **Thinking levels by model,** from a table by hand, measured, with a careful default for a model not in it. `thinking_summaries: "auto"`. **Proposed:** Tureen's Off sends `minimal` where the model takes it and is not offered elsewhere.
- **The sampling options the API takes,** and the rest left out and said to be.
- **Tools,** each definition brought to what a declaration takes; a part of a schema that cannot be brought is said in the failure, not dropped without a word.
- **Structured output** by schema.
- **Images as input.**
- **Thought steps carried** by [WP-243](#wp-243-reasoning-carried-between-turns), as received.
- **The errors** in Tureen's words, a safety block among them by its code.
- **A page,** `docs/gemini-provider.md`, begun here and added to by the next three packages.

**Reads.** WP-242's results (`docs/new-features/experiments/wp242/results.md`); Google's references for interactions and models; `src/providers/openai_platform.py`, `base.py`, `transport.py`.

**Touches.** `src/providers/gemini.py`, `registry.py`, `__init__.py`, `transport.py`, `src/meson.build`; `po/`.

**Tests that list this by hand.** The ten files [named above](#what-the-source-has-today-for-a-host-type); `tests/test_i18n.py`.

**New tests.** `tests/test_gemini.py`, from WP-242's fixtures: the list and the kinds of model, a stream of each kind, `incomplete`, the usage, each error, a history of every shape, `store: false` on every request the module can make, the levels by model, a tool's definition brought down and one that cannot be.

**Out of scope.** Embeddings, images, decisions (the next three). `generateContent`. Stored interactions and `previous_interaction_id`. Google's own search, code and URL tools (search is WP-254). Sign-in by OAuth. Vertex AI.

**Done when.** The tests pass. A chat, a comparison's column, a model-to-model turn and an agent's run of several calls are made on the real API with the cheapest model, and the page says what was checked and spent.

---

### Stop and look: the two hosts

After WP-246, native, with a list written by the lead. On the user's word, with a host of each type and the cheapest model of each:

- a host of each type is added by its key, and its models are listed with their limits;
- a chat with thinking on shows the summary as the reply's thinking;
- an agent's run of several turns with tools ends, and its figures show the cap [WP-240](#wp-240-the-output-cap-worked-out-for-each-model) worked out;
- Knowledge, Images and Decisions do not offer the Anthropic host;
- an Anthropic host's editor has the switch, and sampling options are shown as left out;
- **the labels and the new words,** read by the user.

What the user reports is written here.

---

### WP-247. Gemini embeddings

**Builds.** Knowledge on a Gemini host.

- **`embed`** by `:batchEmbedContents`, in batches of what WP-242 found, and `list_embedding_models`.
- **`gemini-embedding-2`:** text and images (`image_embeddings`), six images a request at most; the task as the words the documentation gives, before a query and before a document, if the builder finds that `embed` is told which it is given, and none if not.
- **`gemini-embedding-001`:** text, the task as its field, and vectors made unit length by Tureen where it gives a size that is not.
- **The limit** (`embedding_context`): 8,192 and 2,048 tokens. Since the host cuts a long input short without a word, Tureen's own pieces are held under it.
- **The size of a vector:** what a collection asks for, as on an OpenAI host. **Proposed** for a new collection: 768, since 3,072 is 12 KiB a piece. Put to the user at the package's start.

**Reads.** `src/providers/base.py:222–263`, `:393–403`; `openai_platform.py`'s `embed` and `embedding_context`; `docs/multi-modal-embeddings.md`; `tests/test_knowledge_hosts.py`, `test_knowledge_images.py`.

**Touches.** `src/providers/gemini.py`; `docs/gemini-provider.md`; `po/` if a string is new.

**Tests that list this by hand.** `tests/test_knowledge_hosts.py`, `tests/test_knowledge_images.py`, `tests/test_cloud.py`.

**New tests.** Batches, an image, a size asked for and one refused, an input at the limit, a vector made unit length, each error.

**Out of scope.** Audio, video and PDF as what is embedded. The batch API.

**Done when.** The tests pass, and a small collection of text and one image is made and searched on the real API.

---

### WP-248. Gemini images

**Builds.** Images on a Gemini host.

- **`list_image_models`** and **`image_parameters`** by model, from a table by hand, measured: the aspect ratios, the sizes, the media types, a background on the one model that has it, how many reference images.
- **`generate_image`** on the Interactions API with `response_format: {type: "image"}` and `store: false`; the image read from the reply's steps; text beside it kept as the reply's text.
- **Reference images** (`image_references`), up to what the model takes.
- **A wait long enough** for the largest sizes, which the documentation puts at 300 seconds or more.

**Reads.** `docs/image-generation.md`; `openai_platform.py`'s `generate_image` and `image_parameters`; `src/providers/imaging.py`; `tests/test_image_providers.py`.

**Touches.** `src/providers/gemini.py`; `docs/gemini-provider.md`; `po/` if a string is new.

**Tests that list this by hand.** `tests/test_image_providers.py`.

**New tests.** Each model's settings, a setting a model does not take, references, a reply with text and an image, a safety block.

**Out of scope.** Upsampling, layered SVG, editing over several turns by a stored interaction. Video and music.

**Done when.** The tests pass, and one image at the smallest size is made on the real API with the cheapest image model. The documentation's note that every image carries a SynthID watermark is on the page for WP-255.

---

### WP-249. Gemini decisions

**Builds.** Decisions on a Gemini host, as [OpenAI's](../../openai-provider.md) are: Tureen's request in System One's shape, translated to and from the company's.

- **`list_decision_models`:** `gemini-decision-1`, from the list where it tells, else by hand.
- **`decide`** to `POST /v1beta/decisions`: the state as the input, images beside it, each question with its instructions and criteria. `noul`, `choice` and `score` keep their names.
- **The answers back:** a `noul`'s probability, a choice with its probabilities, a score with its legend and probabilities, a confidence for each, and the usage.
- **`decision_capabilities`:** no box questions; 1,000 questions; images in the formats WP-242 found.
- **A safety block** in words, by its code.

**Reads.** `docs/decision-interaction-type.md`, `docs/typesafe-ai-system-one.md`; `src/providers/systemone.py`; `openai_platform.py`'s `decide`; `tests/test_decision_providers.py`.

**Touches.** `src/providers/gemini.py`; `docs/gemini-provider.md`; `po/` if a string is new.

**Tests that list this by hand.** `tests/test_decision_providers.py`.

**New tests.** Each kind of question both ways, a box refused in words, an image, the limits, each error.

**Out of scope.** Audio, video and PDF as a decision's input.

**Done when.** The tests pass, and one decision of the three kinds with an image is made on the real API, from the Decisions tab's own request.

---

### WP-250. OpenAI's reasoning, carried

**Builds.** [WP-243](#wp-243-reasoning-carried-between-turns)'s mechanism on the OpenAI host type: a reasoning model's encrypted reasoning asked for with each reply, kept unread, and sent back in the next request's input. The builder reads OpenAI's reference for how it is asked for with nothing stored there, and measures it with the cheapest reasoning model, under what is left of that host's allowance.

**Reads.** `src/providers/openai_platform.py:316–322`, `:488–493`; [OpenAI's page](../../openai-provider.md#open).

**Touches.** `src/providers/openai_platform.py`; `docs/openai-provider.md` (its first open point closed).

**Tests that list this by hand.** `tests/test_openai_platform.py`.

**New tests.** A reply with reasoning to carry; the next request holds it; a model that does not reason is asked for none; a change of model sends none.

**Out of scope.** OpenRouter's and Vercel's reasoning details.

**Done when.** The tests pass, and a run of three turns on the real API sends back what it was given.

---

### Stop and look: Gemini's other kinds

After WP-250, native, on the user's word:

- a collection of text and an image, made and searched on a Gemini host;
- one image, with a setting changed;
- one decision of each kind of question;
- an agent's run on each of the three companies' hosts, with thinking on, of several turns.

What the user reports is written here.

---

### WP-251. Prompt caching, for every host that takes it

**Builds.**

- **What an agent sends is the same from one request to the next up to what is new.** A test holds two requests of one run against each other: the tools, the system prompt and the earlier messages are the same bytes. What is found to change (an order, a time, a note) is fixed or put last.
- **Anthropic:** cache markers, placed by one rule in the provider: after the tools and the system prompt, and at the end of the history, within the four the API allows.
- **OpenRouter and Vercel:** the same markers for the models that take them through each, as each gateway's own documentation gives them. The builder reads both and measures with the cheapest model that takes one.
- **OpenAI and Gemini** cache by themselves: nothing is sent, and their counts are read.
- **A local host** keeps its own, and nothing changes there.
- **The figures:** tokens read from a cache as today; tokens written to one new, in the usage event's own field and in a reply's figures.
- **Cost:** where a model lists a price for writing to a cache, a reply's cost counts it.
- **No switch (proposed).** It is on wherever the host takes it. If the measuring shows that a chat of one message pays more for it, the lead puts a switch to the user.

**Reads.** `src/agent/loop.py` (`_sending`, how the tools and the prompt are put together), `src/chat_run.py:1200–1214`, `src/engine/events.py:357–375`, `src/bubbles.py:210`, `src/model_summary.py:106–108`, `src/providers/openrouter.py`, `vercel.py`, `openai.py:402`; each company's page on caching.

**Touches.** `src/providers/anthropic.py`, `openrouter.py`, `vercel.py`, `openai.py`, `gemini.py`; `src/agent/loop.py`; `src/chat_run.py`; `src/bubbles.py`; `po/`.

**Tests that list this by hand.** `tests/test_openrouter.py`, `tests/test_vercel.py`, `tests/test_cloud.py`; the tests that list a reply's figures; `tests/test_i18n.py`.

**New tests.** The two requests of a run, byte for byte. Where the markers are, by provider and by model. The counts read, shown and priced. A host that takes none is sent none.

**Out of scope.** A cache kept for an hour. Google's explicit caches. A cache shared between sessions on purpose.

**Done when.** The tests pass. An agent's run of five turns on each of Anthropic, OpenRouter and Vercel shows tokens read from the cache from its second turn, and the page says what each run was charged with and without.

---

### WP-252. Exact token counts

**Builds.** A provider may count a request before it is sent (**proposed** `count`, and a flag of `Capabilities`): Anthropic's and Gemini's count calls.

- **The context's measure asks for it where being wrong matters (proposed):** on a run's first request, and when the estimate is at or over the share at which the loop acts (`NEAR`). Elsewhere the estimate, corrected by the last reply as today, is kept.
- **A count that fails or is late** leaves the estimate, and nothing is said.
- **The reply's figures** say whether the context was counted or estimated.

**Reads.** `src/agent/context.py` (`estimate`, `before`, `ratio`, `measure`), `src/agent/loop.py` where it measures; WP-242's results on both calls.

**Touches.** `src/agent/context.py`, `src/agent/loop.py`, `src/providers/base.py`, `anthropic.py`, `gemini.py`.

**Tests that list this by hand.** The tests of the context's measure, `tests/test_agent_summary.py`; the tests that list the flags.

**New tests.** A count used, one that fails, one over its time; a host without one; the share that makes the loop summarise, reached by a count where the estimate was under it.

**Out of scope.** A count in a chat's composer. A tokeniser of Tureen's own.

**Done when.** The tests pass, and the first request of a real run on each host shows the count beside what the reply then reported. **The lead says at the package's start what the measuring showed the estimate to be off by:** if it is little, the package is put to the user to drop.

---

### WP-253. A PDF attached to a chat

**Builds.**

- **A model says whether it reads documents** (a flag by model, as for images). Anthropic's and Gemini's models that do are marked from the list or the measuring.
- **The composer takes a PDF** where the host and the model read documents. Elsewhere the attach button does not offer one, and one dropped or pasted is refused in words.
- **A message's documents** are kept as its images are, as artifacts, and sent on every later turn as the history is.
- **The providers** send each as a `document`: Anthropic's block, Google's part. Each company's limit on size and pages is checked before sending and said in words.
- **The context's measure** counts a document by its pages, at a figure measured for each host.
- **A change to a model that reads none:** the documents are left out and the chat says so, as for images.
- **The command line** takes a PDF with a chat where it takes an image.

**Reads.** `src/widgets/chat_input.py:399–413`, `src/widgets/chat_view.py` (`_checked`, `_dispatch`), `src/chat_run.py:385–394`, `:550`, `:1096–1104`, `src/sent_files.py`, `src/cli/files.py`, `src/agent/context.py:29`; [engine protocol](../engine-protocol.md) on a file sent with a request.

**Touches.** The composer and the chat view; `src/chat_run.py`; `src/sent_files.py`; `src/agent/context.py`; `src/providers/base.py`, `anthropic.py`, `gemini.py`; `src/cli/`; `po/`.

**Tests that list this by hand.** The tests of a chat's attachments and of `sent_files`; the tests that list the flags; `tests/test_i18n.py`; the layout tests if the composer's row changes.

**New tests.** A PDF taken and refused by host and model; sent again on the next turn; left out after a change of model; over a limit; counted in the measure; from the command line.

**Out of scope.** A PDF's text taken out for a host that reads none (decision 24). Other documents. A PDF on an OpenAI host or through a gateway. A PDF to an agent's run by a tool.

**Done when.** The tests pass, and a question about a PDF of two pages is answered on each real host.

---

### WP-254. Web search by the host

**Begins with its open points put to the user:** whether a recipe may name the search; whether Anthropic's fetching of a page is offered with it; what the price of a search is on each host and how it is shown; whether the sources are kept with the reply.

**Builds,** as decided (23) and subject to those answers:

- **A model says whether its host can search.**
- **In a chat,** a switch "Let the host search the web" (**proposed**), off to begin with, shown for such a model alone. Turning it on is asked about as Network access says.
- **In an agent's run,** a tool the session may have on, of the network class. It is asked about once for the run, since no one search can be stopped to ask.
- **Each search the host made is written to the log as a call with its result,** after the fact, and counts against Maximum tool calls. When the count is spent the tool is not offered in the next request, and where the host takes a limit for one request it is given what is left.
- **What the host wants back with a search** is carried by [WP-243](#wp-243-reasoning-carried-between-turns).
- **A turn the host pauses** is sent again to go on.
- **The searches and their sources show in the reply** as steps, and a source is a link.
- **Never for an MCP client,** and never for a host or model that does not say it can.
- **A search's results are text from outside,** marked as `fetch_url`'s are.

**Reads.** `src/tools/web.py`, `src/tools/policy.py`, `src/tools/executor.py:115`, `:1259`, `src/tools/types.py` (`Risk`), `src/settings_policy.py`, `src/tools/tureen.py`; each company's page on its search tool; WP-242's one search on each.

**Touches.** `src/providers/anthropic.py`, `gemini.py`, `base.py`; `src/tools/`; `src/agent/loop.py`; `src/chat_run.py`; the chat's and the agent's views; `po/`.

**Tests that list this by hand.** The tests that list the tools, the classes and the events; `tests/test_i18n.py`; the layout tests if a row is added.

**New tests.** A scripted host that searches: asked once, counted, withheld when the count is spent; a pause; sources shown; an MCP client's request never has it; a model that cannot is never sent it.

**Out of scope.** A search tool of Tureen's own. Search on an OpenAI host or through a gateway. The hosts' code and URL tools.

**Done when.** The tests pass, and one search in a chat and one in an agent's run are made on each real host.

---

### WP-255. Documentation

**Builds.** The pages a person reads, for what this part built.

- **`documentation/hosts-and-providers.md`:** the two types, how a key is had for each, and their columns in "What each host type supports".
- **`documentation/chats.md`, `agents.md`, `knowledge.md`, `images.md`, `decisions.md`, `tool-calling.md`, `structured-output.md`, `command-line.md`:** what differs on these hosts (no sampling on Anthropic, thinking that cannot be off, the fallback, a PDF, the search, caching's figures).
- **What each company keeps and sees:** that nothing is stored by Google by Tureen's request, what each says it keeps all the same, that a search's words go to a search engine, that every image from Google carries a watermark, that the free tier's terms differ. Each from the company's own page, with its date.
- **That Cost budget does not count these hosts.**
- **`README.md`'s list of host types,** and the release text of step 9 brought up to date.

**Reads.** The three provider pages; every package's report.

**Touches.** `documentation/`, `README.md`. No source.

**Tests that list this by hand.** None known. The link check is run.

**Done when.** The link check is clean, and every statement about what a company keeps has its source and date.

---

### Stop and look: caching, a PDF and search

After WP-255, native, on the user's word:

- an agent's run on each host shows tokens read from the cache;
- a PDF in a chat on each of the two hosts, and the attach button on a local host;
- the search in a chat, and in an agent's run with Maximum tool calls set low;
- the documentation's pages, read by the user.

What the user reports is written here.

---

### WP-256. The loop reads the log by owner

**Builds.** No behaviour changes. Every place that reads a run's log for the agent's loop takes whose events it reads, and none is given an owner but by a test.

- **The readers:** the turns, the replies, what is counted, the summaries (`agent/loop.py:302–437`); `context_of` (`chat_run.py:487` on); `agent/summary.py`, `agent/stuck.py`, `agent/saving.py`, `agent/blocks.py`; the executor's reading of calls and results (`tools/executor.py`, `_fold`).
- **Which counts are an agent's and which the run's** is said in one place: turns, a summary and the stuck check are an agent's; tool calls and cost are the run's.
- **The writers:** one object that holds the owner, so that the loop's code writes a step, a message and a call without naming it each time.
- **Checked:** that a sub-agent's text reaches a model by no way but `context_of` (the message rows of `run_derived.py:88–119`).
- **Measured:** what a request's reading costs on a log of 2,000 turns shared by four owners, since each request reads the session's events whole.

**Reads.** The files above; `src/engine/run.py:389–440`; `src/engine/ordering.py`.

**Touches.** `src/agent/`, `src/chat_run.py`, `src/tools/executor.py`.

**Tests that list this by hand.** The tests of the loop, the summary, the stuck check and the blocks: every one passes unchanged.

**New tests.** A log written by hand with the run's own events and two owners': each reader gives each owner its own and the run its own as before.

**Out of scope.** Anything that starts a sub-agent.

**Done when.** The tests pass, no test of the loop was changed to pass, and the measure is reported.

---

### WP-257. A sub-agent in a run

**To settle, before code.** How the loop's own tools reach the run, since a `Tool` cannot: the builder proposes from how `find_tools` is offered, and the lead decides.

**Builds.**

- **`spawn_agent`** `{task, name?, role? or model?, tools?}` answers at once with the child's id and name.
- **A child** is the same loop on a thread of its own, inside the parent's stretch, reading and writing by its owner ([WP-256](#wp-256-the-loop-reads-the-log-by-owner)). It is announced with the call that started it. Its first message is its task.
- **Its instructions** are the preset's, with words for a child (**proposed**) and the same folder rules.
- **Its tools** are the parent's switched on, or the fewer the call names. Never the five of this part.
- **Its model** is the parent's, or the role or allowed model the call names, checked by the policy as `generate_text`'s is: a paid host is asked about.
- **`wait_agent`** `{agents, seconds?}` answers when one of them has ended or the time has passed, with each one's state and, where it ended, its answer.
- **A child's answer** is kept as a text under a handle, and given in the result up to the length a tool's text is shown at.
- **A child that fails** is a result for the parent. The run goes on.
- **Stopping one:** a child sets the hook `runs/stopSubagent` calls, so the timeline's Stop works.
- **A stretch that ends** brings each child to its next safe point. On the next stretch the loop finds in the log which were working and starts each again under its id. The same after the daemon starts again.
- **How many at once:** a setting (**proposed** `limits.agents_at_once`, 3, from 1 to 8). One more is refused in a result that says to wait.
- **A spawn is a tool call** and is counted as one.
- **The reader puts a child under the call that started it** (`parentToolCallId`, kept and unused today).
- **Until [WP-259](#wp-259-approvals-questions-and-limits-over-a-runs-agents),** a child's call that would have to ask is refused in words.

**Reads.** `src/agent/loop.py` whole, `src/agent/player.py:291`, `:443`, `:562`, `src/engine/run.py`, `src/engine/engine.py:450–470`, `:668–673`, `src/comparison.py:369–398` (streams side by side under sub-agents), `src/tools/finding.py`, `src/engine/reader.py:905–978`, [engine protocol](../engine-protocol.md).

**Touches.** `src/agent/` (a module of its own for the five), `src/tools/executor.py`, `src/engine/reader.py`, `src/settings_policy.py`; `po/`.

**Tests that list this by hand.** The tests that list the tools, the settings and their descriptors, the events; `tests/test_i18n.py`.

**New tests.** Scripted models throughout. A parent starts two and waits for both. One fails. One is stopped alone. A pause while a child works, and its going on. A new engine on the same store goes on. A child is offered no spawn. One over the number at once. The parent's context holds the result and nothing else of a child. The log passes the protocol's ordering rules.

**Out of scope.** Sending to a child, closing one, the run that waits ([WP-258](#wp-258-talking-to-a-sub-agent-and-ending-one)). Questions from a child (WP-259). Recipes (WP-261). Views beyond what the timeline draws already (WP-262).

**Done when.** The tests pass, and a scripted run of a parent and two children is read back by `tureen history show` with each child's work under its call.

---

### WP-258. Talking to a sub-agent, and ending one

**Builds.**

- **`send_input`** `{agent, message, interrupt?}`. To a working child the message is taken at its next step, as the person's steering is by the run; with `interrupt` its request is stopped first. To a child that has ended, it starts the child again on its own history, under the same id.
- **`close_agent`** `{agent}` stops a working child and ends it for good: nothing more is sent to it.
- **`list_agents`** gives each child's name, state and turns.
- **The parent is told when a child ends,** before its next request: a message kept in the log, as the run's words, with the child's name and its answer's handle. Once for each ending.
- **The run waits (decision 30).** A parent's reply with no call, while a child works, does not end the run: its text is kept, the run waits for the next child to end, and the parent is told and asked again. The run ends on a reply with no call when no child works.
- **A parent at its turn limit with children at work** is asked about as the limit is today.

**Reads.** WP-257's module; `src/engine/run.py` (`steering`, `safe_point`); `src/agent/loop.py:833–889`.

**Touches.** `src/agent/`; `po/`.

**Tests that list this by hand.** As WP-257's.

**New tests.** A message to a working child, taken at its next step; one that interrupts; one to an ended child, which goes on with its history. A close. The parent told once. A parent that answers early is asked again and answers with what came in. Two requests of the parent, byte for byte the same up to what is new, with a child ending between them.

**Out of scope.** The person writing to a child. A child writing to another.

**Done when.** The tests pass.

---

### WP-259. Approvals, questions and limits over a run's agents

**To settle, before code,** written by the lead into [the engine's page](../engine-protocol.md) first: how one agent's question stops the rest. **Proposed:** every other agent comes to its next safe point, as for Pause, and the stretch ends with the question, so that the person is asked at once. The other way, where the rest go on until none can, asks late.

**Builds.**

- **A child's call is decided by the same policy** as the parent's: the folders and their trust, the rules, the classes, a paid host, a role.
- **A question names who asks,** on the interrupt and on its card. An answer for this run, or for good, covers every agent of the run. "No" is that child's result.
- **Maximum tool calls and the cost are the run's,** counted over every agent, and asked about once for all.
- **Maximum turns is each agent's:** the parent's as today; a child's the same number afresh (**proposed**). A child at its limit ends with what it has and says so. Only the run's own limits are asked about.
- **With nobody to ask,** a child's question ends as the run's would by today's rule.
- **An outside MCP server** is started once for the run and shared. A server's question inside a child's call is the child's.
- **The person's steering goes to the parent.**

**Reads.** `src/tools/executor.py` (`_settle`, `_approval`, `resume`, `_fold`, `request_limit`), `src/tools/policy.py`, `src/engine/events.py:327`, [engine protocol](../engine-protocol.md) on interrupts and on pausing.

**Touches.** `src/tools/executor.py`, `src/tools/policy.py`, `src/agent/`; [engine protocol](../engine-protocol.md); `po/`.

**Tests that list this by hand.** The tests of the executor's questions and limits; those that list the interrupts' reasons and fields.

**New tests.** A child asks while another works: the question is asked, named, and each goes on after it. An answer for the run covers a second child. Tool calls of three agents reach the limit together. A child at its turns. An unattended run. A restart with a question open.

**Out of scope.** A budget for one child. An approval policy for a child wider or narrower than the run's, but through a recipe ([WP-261](#wp-261-a-recipe-as-a-sub-agent)).

**Done when.** The tests pass, and the engine's page says what was built.

---

### WP-260. Agents in one folder

**Builds.**

- **The executor's ordering holds across the agents of a run:** a write whose path meets another's, a command, and a git call that changes wait their turn, whoever's they are.
- **An edit to a file another agent changed since this one read it** fails with words that say to read it again, if the builder finds that `edit` and `write` do not already.
- **Revert covers a child's changes** as the run's. Whose each change was is kept where the builder finds the changes are kept.
- **The words (proposed, the user's at the stop):** to a parent, to divide the work so that no two agents write the same files; to a child, that it is not alone in the folder and does not undo another's change.

**Reads.** `src/tools/executor.py:760`, `:1984–2045`, `src/tools/os_write.py`, `src/tools/git.py`, `src/agent/saving.py`, [storage schema](../storage-schema.md#run_changes).

**Touches.** `src/tools/executor.py`, `src/tools/os_write.py`, `src/agent/`; `po/`.

**Tests that list this by hand.** The tests of the ordering and of Revert.

**New tests.** Two children write one file: one after the other, the second on what the first left or refused. Two commands in one folder. Revert All after both.

**Out of scope.** A work tree for each child. Reverting one agent's changes alone.

**Done when.** The tests pass.

---

### WP-261. A recipe as a sub-agent

**Builds.**

- **`spawn_agent` takes `recipe` and `variables`** in place of a task: a saved prompt recipe, run as a child.
- **It can only narrow.** Its tools are among the parent's. Its settings tighten the run's. Its allowed models are among the run's, and its roles are bound as a recipe's are. A recipe for the New Agent runs only under a New Agent, in the run's folders. None may start children of its own.
- **Its answer fits its schema** where it has one, and is given to the parent as JSON.
- **Its check** runs as it does for a recipe run alone.
- **A variable of the type `file`** takes a path inside the run's folders or a handle, decided as a `read` is: a model must not make a recipe read what it could not.
- **Which recipes:** the session chooses, in its tool panel, as an outside server's tools are chosen. Those chosen are named to the model with their descriptions and variables.

**Reads.** `src/agent/recipe.py`, `src/agent/player.py`, `src/settings_store.py` (`check_recipe`), `documentation/recipes.md`.

**Touches.** `src/agent/`, the session's settings (`agent/presets.py`, `agent/request.py`); `po/`.

**Tests that list this by hand.** The tests of a recipe's checks and of a session's request.

**New tests.** A recipe run as a child with variables. One that names a tool the parent lacks. One for the New Agent under a Conductor. An answer that does not fit. A file variable outside the folders. A recipe not chosen.

**Out of scope.** A recipe of fixed steps as a child. A recipe that starts children. Agent files as other tools read them.

**Done when.** The tests pass.

---

### WP-262. The views

**Builds.**

- **The timeline:** each agent a group under the call that started it, with its name, its state (working, waiting for an answer, ended, failed, stopped), its turns, its Stop and its answer. The head of the run says how many agents there are and how many work.
- **An approval card** says which agent asks.
- **The Activity window** lists a run's agents under it.
- **`tureen run`** marks each line with its agent's name, and `tureen history show` shows the tree.
- **The session's tool panel:** a group for the five tools, on for a New Agent and off for a Conductor (decision 32), and the recipes a session's agents may run ([WP-261](#wp-261-a-recipe-as-a-sub-agent)).
- **Preferences:** how many agents at once.
- **A notification** for a child's question says who asks.
- **An export and a search** mark a child's words with its name.

**Reads.** `src/widgets/timeline.py:102–120`, `:693–754`, `:1536`, `src/widgets/agent_view.py:559`, `:631`, `src/activity_window.py:197`, `src/cli/runner.py`, `src/cli/history.py`, `src/run_derived.py`.

**Touches.** `src/widgets/`, `src/activity_window.py`, `src/cli/`, `src/preferences.py`; `po/`.

**Tests that list this by hand.** The layout tests; the tests of the timeline's rows, of the command's output and of the tool panel; `tests/test_i18n.py`.

**New tests.** A run of three agents drawn, with one waiting. Stop on one. The command's output of the same run. An export.

**Out of scope.** A view of a child as a session of its own.

**Done when.** The tests pass.

---

### Stop and look: sub-agents

After WP-262, native, with a list written by the lead. Scripted first; then, on the user's word, a real model, free or the cheapest:

- a New Agent is asked for a piece of work in three parts and starts children for them;
- one child asks to write, and the card names it;
- one child is stopped from the timeline, and the parent goes on;
- the parent answers early and is given what comes in;
- the daemon is ended and started while two children work, and the run goes on;
- a recipe is run as a child;
- **the words to the models,** read by the user: when to delegate, and that a child is not alone.

What the user reports is written here.

---

### WP-263. A time limit for a run

**Builds.** A limit among the others (**proposed** `limits.max_minutes`, none by default, as Cost budget is): by profile, by session, and tightened by a recipe.

- **It counts time worked,** from the log's own times: not time spent waiting for the person.
- **It covers every agent of the run.**
- **Reached, it is asked about** as the other limits are, where somebody can be asked, and the run fails in words where nobody can.
- **A command running when it is reached** ends by its own limit.
- **`tureen run`** may lower it for a run.

**Reads.** `src/settings_policy.py:28–44`, `src/tools/policy.py` (`turn_limit`, `budget_limit`), `src/tools/executor.py:1122–1138`, `src/cli/run.py:180–186`.

**Touches.** `src/settings_policy.py`, `src/tools/policy.py`, `src/tools/executor.py`, `src/cli/run.py`, Preferences; `po/`.

**Tests that list this by hand.** The tests that list the settings and the limits; `src/widgets/recipe_dialogs.py:34`'s list; `tests/test_i18n.py`.

**New tests.** Time worked over two stretches with a wait between. Reached with children. Raised. Unattended.

**Out of scope.** A limit for one child.

**Done when.** The tests pass.

---

### WP-264. A project's instructions file

**Builds.**

- **The file is `AGENTS.md`, at the top of the working folder** (**proposed:** that name and place alone, to begin with).
- **A switch on the folder's grant** (decision 31): a column of `agent_folders`, version 35 of the schema (**proposed**), holding not asked, yes or no. The first New Agent's run in a folder that has the file asks whether to read it, and the answer is kept. It is changed in Preferences, on the Folders page.
- **`tureen run --folder`** in a folder with no grant asks on the terminal, for that run. With nobody to ask, the file is not read.
- **Read, it follows Tureen's own rules in the instructions,** under words that say it is the project's own text and changes nothing of what the run may do. At most a size (**proposed** 32 KiB), cut with words beyond it.
- **It is text and nothing else:** no tool, folder, trust level, limit or answer follows from it.
- **Read once, as a run starts,** so that what is sent stays the same through the run.
- **A child reads the same,** and so does a recipe's run for the New Agent.
- **The head of the run says that it was read,** and its size is in the context's measure.

**Reads.** `src/agent/loop.py:215`, `:279`, `:730–750`, `src/settings_store.py:123–131`, the Folders page of Preferences, `src/cli/folders.py`.

**Touches.** `src/agent/loop.py`, `src/settings_store.py`, Preferences, `src/cli/`; `po/`.

**Tests that list this by hand.** The tests that hold the schema's version and `agent_folders`' columns; the tests of the instructions' text; `tests/test_i18n.py`.

**New tests.** Asked once and kept; yes, no, and changed. A file over the size. A file that tells the model to use a tool the session has off: the policy refuses as before. No grant and nobody to ask. The upgrade.

**Out of scope.** Other names, and files deeper in the folder. A file in the person's own settings for every project.

**Done when.** The tests pass. [Storage schema](../storage-schema.md) has the column.

---

### WP-265. A plan the agent keeps

**Builds.**

- **A tool of the loop's own** (**proposed** `update_plan`): the whole plan each time, a list of steps, each pending, in work or done.
- **Written as an activity of the type `plan`,** which the protocol has for this, with its owner.
- **Not asked about and not counted** against Maximum tool calls (**proposed**).
- **Shown at the head of the run,** and in a child's group for a child's own. `tureen run` prints a change.
- **A summary keeps the newest plan** word for word.
- **On for both presets (proposed).**

**Reads.** `src/engine/events.py:235–242`, `src/engine/reader.py:937`, `src/tools/executor.py:913–938`, `src/agent/summary.py`, `src/tools/finding.py`.

**Touches.** `src/agent/`, `src/widgets/`, `src/cli/runner.py`; `po/`.

**Tests that list this by hand.** The tests that list the tools and the activity types; the layout tests.

**New tests.** A plan written, changed and finished. One of a child. Kept through a summary. A plan too long.

**Out of scope.** A plan the person approves before work begins.

**Done when.** The tests pass.

---

### WP-266. Commands that keep running

**To settle, before code.** Whether input sent to a running command is asked about as a command is, where commands are not contained. Pipes or a pseudo-terminal. What a command's children that outlive it are held by, natively.

**Builds.**

- **A command still running at its time limit is handed back, not ended** (**proposed**): with a handle, its output so far, and the words that it runs on.
- **A tool for a running command** (**proposed** `command`): wait again, read what it has written since, send it input, stop it.
- **It lives at most the longest a command may** (`agent.command_seconds_max`), and is then ended.
- **It belongs to the agent that started it.** It is ended when that agent ends, when the run ends or is stopped, and when the daemon goes.
- **It does not hold its folder's turn** while it runs, or nothing else could be done there.
- **Contained as it was started.** Where a command is not contained, what Tureen cannot end is said, as today.
- **Its output** is cut as a command's is, and kept whole as a file.

**Reads.** `src/tools/os_shell.py`, `src/tools/runner.py`, `src/tools/contain.py`, [the OS agent's page](../os-agent-computer-tools-use.md) on long commands, [step 7](step-7.md)'s open rows 1 and 7.

**Touches.** `src/tools/os_shell.py`, `src/tools/runner.py`, `src/tools/executor.py`; `po/`.

**Tests that list this by hand.** The tests of the shell tool and the runner; those that list the tools.

**New tests.** A command handed back, waited for, and ended by itself. Input. Stop. The longest life. Its agent ends. The run is stopped. **Every test ends what it started by its own process id and at a deadline: no group, no `pkill`, no `killall`, never PID 0 or -1.**

**Out of scope.** Commands over SSH. A terminal the person types into.

**Done when.** The tests pass, natively and as the Flatpak's tests run, and nothing is left running after them.

---

### WP-267. Documentation of the third part

**Builds.** `documentation/agents.md` (sub-agents, the plan, the time limit, and its "Not built yet"), `os-agent.md` (the instructions file, commands that keep running, agents in one folder, and its "Not built yet"), `recipes.md` (a recipe as a sub-agent), `command-line.md`, `tool-calling.md`. That agents on one local model take turns. That a project's instructions are another's words.

**Touches.** `documentation/`. No source.

**Done when.** The link check is clean.

---

### Stop and look: the last

After WP-267, native, on the user's word:

- a folder with an `AGENTS.md` is asked about once, and the run's head says it was read;
- a run keeps a plan, and a child its own;
- a build that outlasts its limit is handed back, waited for, and stopped;
- a run reaches its time limit;
- the documentation's pages, read by the user.

What the user reports is written here.

---

## Left open

| | What | Where it goes |
| --- | --- | --- |
| 1 | Whether a recipe's cap, like `limits.parallel_tool_calls`, may only tighten ([step 4's row 25](step-4.md#left-open)). With an automatic cap there is no one number to be tighter than: a recipe's number would be compared with what automatic gives for the model at the run. | The user's; left as it is (decision 8). |
| 2 | A loop inside one reply, seen as it streams (the stored reasoning repeats made-up `git` calls), stopped before the cap. | Later, if wanted: a design of its own. The stuck-loop warning of step 4 counts calls across turns, not text within one. The ceiling (decision 9) bounds what such a loop costs. |
| 3 | A model that writes its calls as text in its reasoning is a fault of the model or the host's template. Tureen says so and runs nothing. | Kept (decisions 2 and 15). |
| 4 | Preferences cannot show a number for automatic: it differs by model. The number is in each reply's figures. | When wanted: the Agents tab could say the cap in use beside the context's fullness. |
| 5 | The words of the note and the failures. | The user's, at the stop. |
| 6 | The names marked **proposed** on this page (`output_cap`, `AUTO_MOST`). | Settled by the lead at the start of WP-240. |
| 7 | The gates before a release, unchanged by this step; the release text is brought up to date at its close. | [The README](README.md#gates-before-a-release). |
| 8 | Everything of the two APIs marked **to be measured**. | **Done on 2026-12-13:** [WP-242's results](../experiments/wp242/results.md); this page was brought up to date from it. |
| 9 | Whether Tureen's notes stay in what is sent, if a note costs a model the reasoning after it. **Measured: on Anthropic a note gone fails the request,** or with `drop_block` costs the reasoning after it; on Google it costs nothing. | **Decided by the user on 2026-12-13, as the lead proposed:** a note stays in what is sent once it was sent, and `drop_block` goes on every request to an Anthropic host. Built in [WP-243](#wp-243-reasoning-carried-between-turns) (the notes) and [WP-244](#wp-244-the-anthropic-host-type) (`drop_block`). |
| 10 | Sign-in without a key: Anthropic's console profiles, Google's OAuth. | Later, if wanted. Every host type has a key today. |
| 11 | Claude and Gemini through a cloud company (Bedrock, Vertex AI, Foundry). | Later, if wanted: each is a type of its own, with its own sign-in. |
| 12 | Gemini's speech, music, video, live and agent models, and audio, video and PDF as what is embedded or decided on. | Not listed by the type. Later, if wanted. |
| 13 | A decision on an Anthropic host, from a chat model and a schema, without probabilities. | Not built (settled by the lead). The user's, if wanted. |
| 14 | OpenRouter's own decisions endpoint, in alpha, found while this was read. | Later: Tureen reaches decision models on OpenRouter as System One today. |
| 15 | Prices for these hosts: a dated table, or figures a person types. | Not built (decision 21). When a list gives prices, cost follows as on a gateway. |
| 16 | A switch for prompt caching; a cache kept for an hour. | [WP-251](#wp-251-prompt-caching-for-every-host-that-takes-it) proposes none. The user's, if the measuring shows a cost. |
| 17 | Whether exact token counts earn their request, since the estimate is corrected by each reply. | The lead reports at the start of [WP-252](#wp-252-exact-token-counts); the user may drop it. |
| 18 | A PDF on an OpenAI host and through a gateway; web search on an OpenAI host. | Later: each is a flag on a type that is already there. |
| 19 | Web search's four points: recipes, fetching, the price, the sources. | The user's, at the start of [WP-254](#wp-254-web-search-by-the-host). |
| 20 | The size of a vector for a new collection on a Gemini host. | The user's, at the start of [WP-247](#wp-247-gemini-embeddings). |
| 21 | The names and words marked **proposed** in the second part: the labels, `carried`, `carries_reasoning`, `count`, the switches' words, the key files' names, Off as `minimal`. | The lead's at each package's start; the words are the user's at the stops. |
| 22 | A sub-agent as a session of its own, linked to its parent, as the other agents keep one. | An option for later (decision 29, the user's words). It would let a child be carried on by hand; limits, answers, Revert and stopping would have to reach across sessions. |
| 23 | An agent's run as a tool for a client of Tureen's MCP server, and for `tureen tools call`. | Later, a package of its own (decision 27): who answers its questions, what it may spend, which folders. |
| 24 | A child given a copy of its parent's history, as Codex may. | Later, if wanted. A child begins with its task alone. |
| 25 | Agent files as other tools read them (`.agents/agents`), beside recipes. | Not built (decision 26). The user's, if wanted. |
| 26 | Children of children. | Not built (settled by the lead). A setting, if wanted. |
| 27 | A place for agents to write to each other; a work tree for each child; the person writing to a child; a budget for one child. | Later, each a design of its own. |
| 28 | A recipe of fixed steps as a child. | Later. [WP-261](#wp-261-a-recipe-as-a-sub-agent) runs prompt recipes. |
| 29 | How one agent's question stops the rest; how the loop's own tools reach the run; input to a running command, pipes or a pseudo-terminal. | Each settled before code, at [WP-259](#wp-259-approvals-questions-and-limits-over-a-runs-agents), [WP-257](#wp-257-a-sub-agent-in-a-run) and [WP-266](#wp-266-commands-that-keep-running). |
| 30 | Other names for a project's instructions file, files deeper in a folder, and one of the person's own for every project. A plan the person approves before work begins. | Later, if wanted. |
| 31 | The names, numbers and words marked **proposed** in the third part: the five tools, `limits.agents_at_once` and 3, `limits.max_minutes`, `update_plan`, `command`, the 32 KiB, a child's turns, the words to the models. | The lead's at each package's start; the words are the user's at the stops. |
| 32 | On Anthropic a thinking block is also bound to the system prompt and the tool list (measured, WP-242). A person who turns a tool on or off in a chat, or changes the instructions, loses the model's reasoning from that point with `drop_block`, and without it the request fails. | **Decided by the user on 2026-12-13, as the lead proposed:** `drop_block` always, and no attempt to hold the system prompt or the tools still. A drop is known from the reply's `input_transformations`. |
| 33 | On Google a call of the open turn needs its thought. WP-243's rule "left out after a summary" would take a thought from a call that is kept. | **Decided by the user on 2026-12-13, as the lead proposed:** a carried part is kept or dropped with its reply, by a rule each host type gives (Anthropic: nothing from before a summary; Gemini: what came with a kept reply). For a call with no thought at all the Gemini provider sends the fixed word, and writes the call as text if that is refused one day. |
| 34 | Each of the loop's four marks has its own "once": reasoning alone, an empty reply, a cut call and a reply cut as it reasoned (found by WP-241's reviewer, 2026-12-13). A model that alternates between them is never failed by them, and runs to Maximum turns, each reply up to the cap. It was so for the first three before this step, and WP-241 was built as a cut call is, by its plan. | The user's, at the stop after WP-241, if wanted: one count for every reply that said nothing, so that a second in a row of any kind fails the run. |
| 35 | A host that hides its reasoning gives a reply cut as it thought with no reasoning text at all, which is "nothing at all, cut" and not WP-241's case: the OpenAI platform before a summary came, and an Anthropic or a Gemini host the same (measured in WP-242: a thinking block and a thought step come with a summary where one was written, and may be empty). | [WP-244](#wp-244-the-anthropic-host-type) and [WP-246](#wp-246-the-gemini-host-type-chat): each provider says that the model reasoned where a cut reply has no reasoning text (its thinking tokens are counted in the usage), so that the rule holds there; settled at WP-244's start. OpenAI's is looked at in [WP-250](#wp-250-openais-reasoning-carried). |
| 36 | A comparison's column that fails, for this or any cause, before it wrote text keeps no figures of its own (`doneReason`, tokens, time): they are in the run's usage alone (WP-241's reviewer). | Later, if wanted. |
| 37 | What Tureen changes in a history beside its notes, found at WP-243's design (2026-12-13): a chat joins a note to a user's message that comes to stand beside it later, so a message's boundary moves; the words of a cancelled round are translated, so they change with the daemon's language; and **a turn's knowledge passages are on its message in its own run only,** so the next turn sends that message without them. On an Anthropic host each is a change before a thinking block: with `drop_block` it costs the reasoning before it and fails nothing, and it also ends what a prompt cache could read. | [WP-244](#wp-244-the-anthropic-host-type) (no joining on a type that takes two user messages in a row) and [WP-251](#wp-251-prompt-caching-for-every-host-that-takes-it), which measures what the passages cost a cache; the user's then, if it shows. |

## Related

- [Development plan](README.md), [step 9](step-9.md), [step 4](step-4.md), [agent brief](agent-brief.md), [lead prompt](lead-prompt.md), [source map](source-map.md), [baseline](baseline.md).
- [The user's page for WP-240 and WP-241](../max-completion-tokens-prompt.md).
- For sub-agents: [Conductor](../conductor.md), [the OS agent](../os-agent-computer-tools-use.md), [step 6](step-6.md), [step 7](step-7.md), [the references](../references.md), [the protocol's decision](../decisions/engine-interface-and-protocol.md).
- For the host types: [the OpenAI host type](../../openai-provider.md), [multiple providers](../../multiple-providers.md), [image generation](../../image-generation.md), [multi-modal embeddings](../../multi-modal-embeddings.md), [the decision interaction type](../../decision-interaction-type.md), [System One](../../typesafe-ai-system-one.md), [storage schema](../storage-schema.md), [MCP: a library or own code](../decisions/mcp-sdk-or-own-code.md), [the protocol's decision](../decisions/engine-interface-and-protocol.md).
- [Conductor](../conductor.md), [engine protocol](../engine-protocol.md), [architecture](../architecture.md), [settings storage](../decisions/settings-storage.md), [settings inventory](../settings-inventory.md).
