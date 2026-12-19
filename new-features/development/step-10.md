# Step 10: what is built before the release

Written on 2026-12-13. This page cuts step 10 of the [development plan](README.md) into packages, from WP-240 on. **It is being written: twenty-eight packages are defined so far, in three parts,** and the user may describe more, each added here as it is given. What the user gave and decided is in the tables of [the first part](#decided-on-2026-12-13), of [the second](#decided-on-2026-12-13-for-the-host-types) and of [the third](#decided-on-2026-12-13-for-sub-agents); what is still marked **proposed** is the lead's and is settled when its package starts.

**WP-240 and WP-241 were made final on 2026-12-13,** the day the page was written: seven matters were asked and answered, and the one package of the first draft became two. **Both were built the same day** (`1353a57`, `e3024ca`), and [the stop after them](#stop-and-look) has its list. **WP-243 was built the same day** (`85cedfa`), WP-244 (`71391d7`), WP-245 (`240f1bf`), WP-246 (`31aeaf9`), WP-247 (`0264fdd`), WP-248 (`f67ff45`), WP-249 (`d776373`) and WP-250 (`7d25c9f`).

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
- **The two companies' APIs,** from WP-242 on: a real request only where the package's "done" names one, with the cheapest model that shows the point, and what it was charged is reported. **About $5 for each company over the whole step** (decision 19), with a running total kept on this page. **So far, by list price: Anthropic about $0.21, Google about $0.34, OpenAI under $0.01, OpenRouter about $0.07, Vercel about $0.04** (2026-12-17, WP-254: seven searches on Anthropic at $0.01 and some 200,000 input tokens on Haiku 5.5, eight on Google at $0.014, for the brief's two probes, the review's three and the real check run twice) (2026-12-17: for WP-251, about 120 requests on OpenRouter and 60 on Vercel for the brief, the review and the real checks, 20 on Anthropic; for WP-253's and WP-254's briefs, 42 on Google, a PDF of two pages to each chat model and the search tool offered and not used) (OpenAI: 36 requests on `gpt-5.4-nano` for WP-250's brief and 20 for its real checks) (WP-242; 129 more Anthropic requests for WP-244's brief, its builder's questions and its review; WP-244's real checks, 26 requests; WP-245's, 8; for WP-246, 65 Google requests for its builder's questions and its review and 36 for its real checks; WP-247's two collections; 77 refused image requests for WP-248's brief, which cost nothing; WP-248's one image, $0.035; 2026-12-13). The keys are two files the user makes, `~/.config/tureen/anthropic.key` and `~/.config/tureen/google.key` as the user made them (2026-12-13), beside the others: read when a request is sent, never printed, and never in a log, a fixture, a page or a commit. Nothing that names the user's account goes into a fixture. No request is made to provoke a refusal or a safety block.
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
- **New strings, six,** in all 14 catalogues. **Read and accepted by the user on 2026-12-13,** as they are:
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

**The user's report, 2026-12-13, row 2** (`qwen/qwen3.5-9b` on OpenRouter, thinking on, the prompt that showed the fault): turn 2 failed with the host's own words ("Upstream error from PrimeIntellect … temporarily available"), and the run went on; turn 3 read "The reply was cut off as the model reasoned. The model was told."; in turn 4 the model reasoned briefly and answered. "All this behavior in Tureen seemed correct." The cap for that model works out at 32,768 (its most is 40,960 and its context 262,144, by OpenRouter's list that day). **The words, the same day:** "The new proposed strings in WP-241. I have reviewed and accept them." The six strings are final; the lead takes the two notes to the model, listed with them, as accepted too, and said so. Not yet reported: rows 1 and 3 to 6, and WP-240's "Automatic" with the setting's help.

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


**Done on 2026-12-13** (`85cedfa`), by a builder on Opus who gave its design to the lead before any code, read by a reviewer who saw the diff and this page and not the builder's report, with one fix round.

- **The event:** one `REASONING_ENCRYPTED_VALUE` for each part, `subtype: 'message'`, `entityId` the reply's text message, written as the reply ends, before its `TEXT_MESSAGE_END`. Under Tureen's metadata (`ev.carried_metadata`): `provider`, `hostId`, `model`, `encryptedValueType` and, for a part of a call, `call`, the model's own id of that call. **Not `subtype: 'tool-call'`,** as this page had it: the log's call ids are made after the reply ends, so nothing could name the call then.
- **Only a reply the host gave whole** writes its parts (`_Reply.whole`): one cut at its length keeps them; one stopped, or failed as it streamed, writes none. A single response writes none; a comparison writes and gives none back; a model-to-model turn gives a participant its own turns' parts of this run, and an earlier conversation's are left out.
- **On a chunk:** `message['carried'] = [{'value', 'type'?, 'call'?}]`, `call` the place of a call in the chunk's `tool_calls`. **On a message from `context_of`:** the same with `provider`, `hostId`, `model` and `summarised`, `call` the place among the calls sent; a part whose call is not sent goes with it.
- **The one place** is `providers.base.carried_for(messages, capabilities, host_id, kind, model)`, called by `chat_run.prepare` (a chat and an agent) and by a model-to-model turn. A part goes to the host, type and model that made it; a connection or a part with no host id gets and matches nothing; one made before the latest summary goes only where `carries_past_summary`. The summary's request, the question's answerer, `generate_text` and a comparison build messages of their own and hold none.
- **The flags:** `Capabilities.carries_reasoning` and `carries_past_summary`, both false, set by no real type yet.
- **The notes** are made by `loop.told(warn)` from the replies' ends (`again`, `callsAsText`, `warned`) and placed by `context_of(..., notes=)`: after the reply and its results, the warning after the results of its call, in every later request and every later run of the session, until a summary takes the reply. Nothing new is stored. **The first request's place changed too:** a note used to stand last, and now stands after its reply, which differs only where a message the person sent came between. `RunStore.context_details` reads each reply's end for this (`END_KEYS`, never its log probabilities).
- **The summary's cut** measures the messages as the request sends them (`given`).
- **Measured:** a part of 4 KiB over 30 turns adds 130,987 bytes to `run_events`, about 4,366 a part. The five notes, once all are sent, add 319 tokens to each later request by estimate (nudge 28, cut call 52, cut reasoning 75, with the calls-as-text sentence 92, warning 72): 6,908 over 30 turns.
- **Nothing of a part** is in an export, the search index, the messages table, a tool's result or what the MCP server gives a client, each held by a test. `tureen run --json` and `tureen chat --json` print the event as it is ([left open](#left-open) 38).
- **Noted and left:** a warning after a reply that was skipped as empty stands before its malformed-call note, in the same place every time; [left open](#left-open) 37 to 39.
- **Tests:** `tests/test_carried.py`, 65 with their twins over the socket (one left out there, since a window answers the question), **added to `tests/run_core.py`**; expectations changed in `test_agent_cost`, `test_agent_stuck` and `test_run_store` as the notes' place requires. Every file that touches a changed module was run, 99 files, passing but the three layout tests that always time out here and two that failed under load and passed alone (`test_chat_view`, `test_search_provider`). Seen to fail: the cut's measure with the filter gone, a stopped reply with the check gone, the summary's mark inverted and "any summary marks all". ruff and mypy clean. No new string.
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


**Done on 2026-12-13** (`71391d7`), by a builder on Opus, read by a reviewer who saw the diff, this page and the brief and not the builder's report, with one fix round; the real checks by the lead.

- **The type** is `src/providers/anthropic.py`, as above. `anthropic-version: 2026-10-21`. Redirects are not followed.
- **A model's entry for a request.** `chat()` has no channel for a model's details, and thinking and `max_tokens` need the list's tree, so the type keeps each model's entry for 300 seconds, filled by the list and by `show_model`, and asks `GET /v1/models/{id}` itself only when none is held; a refresh that fails uses the one held.
- **Thinking, as built:** "Model default" asks for adaptive thinking with its summary on every model that has it, which turns thinking on for Opus 4.8, 4.7, 4.6 and Sonnet 4.6, whose own default is none; Off is how to have none. **The lead's call; the user's at [the stop](#stop-and-look-the-two-hosts).** A model the list does not describe is sent no `thinking` and offered no level.
- **A history another host made** (measured at the review): a call's id is made to fit `^[a-zA-Z0-9_-]+$` and unique within its reply, the same for the call and its result; text of nothing or of spaces is left out, and a user's message left empty is sent as `(empty)`. A history that ends with the model's own message is refused by the API, and nothing is done for it.
- **What is carried:** each `thinking` and `redacted_thinking` block whole, as JSON, before the text or with the call it came before; a block after the text began with no call after it is not carried, since Tureen keeps a reply's text as one string and its place cannot be given back. `drop_block` and its beta on every request whose thinking is `adaptive` or `enabled`, and no part and no binding beside `disabled` or `between_tools`.
- **A request refused for what it carried** (HTTP 400 before anything streamed, parts held, not too long) is sent once more without any, and those parts are not carried again while the daemon runs (their fingerprints kept in memory). Measured: a block with a signature that is not the host's own is refused with `drop_block` as without it. This is [left open](#left-open) 39's answer for this type.
- **[Left open](#left-open) 35, settled here:** a reply cut at its length with thinking tokens and no thinking text (the summary may be empty) is told once as WP-241 has it: `chat_run.cut_reasoning` and `said_nothing` read `eval_reasoning_count`, which this type gives from `usage.output_tokens_details.thinking_tokens`. No other type gives that count yet (WP-246, WP-250).
- **New figures on a reply's end,** kept and not drawn (`records.METRIC_KEYS`): `eval_reasoning_count`, `reasoning_dropped_count` (blocks the host said it dropped), `reasoning_resent_count`. The usage event's `reasoningTokens` stays empty until [WP-250](#wp-250-openais-reasoning-carried).
- **Where the plan did not fit:** two changes outside `src/providers/` (`chat_run.py`, `records.py`), both for the point above. `Capabilities` cannot say "a schema and no JSON mode", so JSON with no schema is refused in words by `check()` and by the request. No `retry-after` (the transport gives a type no headers). No `is_error` on a result Tureen's history does not mark as failed. The joining of a note to a user's message is unchanged ([left open](#left-open) 37).
- **Real checks** (the lead, `claude-haiku-5-5`, through the real `Runtime` on a scratch store with the key held in memory; harness `/var/tmp/tureen-step10/real/`): a chat of two turns, a comparison of two columns, a model-to-model conversation of two turns and an agent's run of `ls`, `read`, `read` and an answer, each once with thinking on and once at `max`. All complete. At `max` the chat's second request and the agent's later requests gave the earlier blocks back, nothing was dropped and nothing sent again. Under one cent. The page `docs/anthropic-provider.md` has the table and what was not checked.
- **Tests:** `tests/test_anthropic.py`, 39, from replies kept at WP-242, with a loopback server, **added to `tests/run_core.py`**; rows in `test_chat_run` and `test_agent_summary`; the hand-kept lists in `test_settings`, `test_cloud`, `test_settings_store`, `test_architecture` and `test_window_imports`. 30 files run by the builder, all passing; ruff and mypy clean. Seen to fail: the key's redaction with the secret not given to the transport.
- **New strings, seven,** in all 14 catalogues, **proposed** until the user reads them at the stop: "Anthropic"; "Anthropic requires {0}."; "The host has no such model, or this key may not use it: {0}"; "The host is busy or could not answer. Try again later."; "{host} takes structured output only with a JSON schema: it has no JSON mode."; "The model declined to answer (category: {0})."; "The model declined to answer."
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


**Done on 2026-12-13** (`240f1bf`), by a builder on Opus with one fix round, read by the lead.

- **The code** is `refusal` (`providers.transport.REFUSAL`): a provider raises `Declined`, and `failure_code(exc)` gives a kind its code, for every type. A chat's turn, a single response and a comparison's column fail with it; an agent's run fails at once, is not asked again and sends no note; a model-to-model turn fails as a turn does, in the words. What had streamed stays, and a refused reply writes no carried part.
- **The switch:** `Capabilities.refusal_fallback` (the type can), `hosts.refusal_fallback INTEGER NOT NULL DEFAULT 1` (**version 34,** `settings_store.migrate_refusal_fallback`, on for every host kept before), `refusalFallback` in the engine's host calls, the host's record, a settings file and an import, where a file that does not name it changes nothing. A provider is given its host's switch by `registry.connection`.
- **Asked for** as `fallbacks: "default"` with the beta `server-side-fallback-2026-07-01`, with the switch on and a model whose entry names a fallback; the list and the entry requests always send that beta, since `allowed_fallback_models` comes only with it.
- **A reply another model answered** (a `fallback` block, or a `fallback_message` among `usage.iterations` on a turn sent straight to that model): the text before the switch stays, the calls and blocks before it are dropped, **nothing of it is carried back,** and its last chunk has `answered_by`, kept with the reply's figures (`records.METRIC_KEYS`) and drawn as "Answered by: {0}" under a chat's reply, a comparison's column and a model-to-model turn. A reply keeps no model of its own in the log, so the figures are where it is stored.
- **Not counted:** the usage stays the attempt's that made the message; a declined attempt is charged by the host and is not in Tureen's figures. Said on the page.
- **Where the plan did not fit:** `documentation/data-and-upgrades.md` and its test had to change with the schema, in this package and not at WP-255. `host_store` reads hosts with `SELECT *`, since four upgrade tests open a store pinned at an older version; the application runs every migration before any store is read.
- **Real:** a chat of two turns on `claude-sonnet-5-5` with the switch on: both requests held `fallbacks` and both betas in one header, and completed; on `claude-haiku-5-5`, which has no fallback, nothing was asked. $0.004.
- **Tests:** a refusal scripted before any output and mid-stream in each kind, the switch off and on, a reply served by a fallback three ways, the upgrade from 33 with its backup, the editor's row (delayed aid: 45 handoffs), the host calls; the schema's version pinned by hand in 18 test files, each brought to 34. 105 files run by the builder, passing but the one layout test that always times out here; ruff and mypy clean.
- **New strings, three,** in all 14 catalogues, **proposed** until the user reads them at the stop: "Let another model answer a declined request" (the editor's row and the import window); "Where the model has one, a request it declines is passed to another model of this host, and the reply names the model that answered."; "Answered by: {0}".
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


**Done on 2026-12-13** (`31aeaf9`), by a builder on Opus, read by a fresh reviewer, one fix round.

- **The module** is `src/providers/gemini.py`, kind `gemini`, label "Google Gemini", paid by type, the key in `x-goog-api-key`, redirects not followed. `POST /v1beta/interactions`, streamed, **`store: false` at the top of every body.**
- **The list:** `GET /v1beta/models` by `pageSize=1000` and `pageToken`; a chat model is an entry that has `generateContent` and is not an embedding, image, speech, music, transcription, live or agent model (22 of the 70 on the day). The context and the most a reply holds are the entry's `inputTokenLimit` and `outputTokenLimit`.
- **Thinking** by a table by name (the longest prefix at a `-`): the levels WP-242 measured for each row; a model not in it is offered On alone and sent no level. **Nothing is looked up before a chat:** every chat model in the list had `thinking: true` on the day, and `thinking_summaries: "auto"` is taken by all that were tried, so it goes on every request.
- **The history** as steps: `user_input`, `model_output`, `thought`, `function_call`, `function_result` with its call's `name` and `call_id`. Blank text is left out (measured refused); a result with no call is not sent; **ids are made unique within a reply** (the same id twice in one reply is refused; any other shape is taken).
- **Carried:** a reply's `thought` step, whole, as one part before its call (`Capabilities.carries_reasoning` and `carries_past_summary` both on). A thought with no signature is no thought (measured: refused as missing), and a summary item with empty text is never sent (measured refused; the summary is not what is signed).
- **The open turn** (after the last user input): each reply that calls needs its own thought before its call (measured). Where Tureen has none, the fixed word `skip_thought_signature_validator` is sent as the thought's signature; with text before the call it stands after the text. Earlier turns need none.
- **The one resend:** an HTTP 400 before anything streamed, on a request that held a thought or the word, is sent once more with no thoughts and the open turn's calls and results written as English text; the refused parts are not carried again (the fingerprints, now in `providers/base.py` for both types), and where the word alone was refused that is remembered and the written form is sent at once from then on. Not for a wrong key (which is a 400 here), nor an error mid-stream. Such a refused request costs two before its words.
- **Figures:** output is `total_output_tokens + total_thought_tokens`, with `eval_reasoning_count` apart; cached input where the usage says.
- **Errors:** by status and the API's code, in Tureen's words; the wrong key's reply is a JSON *list*, which `transport.error_detail` now reads; Google's wording of an input too long added to the common pattern. A safety block fails in its own words with no code (not `refusal`, which is a model's own).
- **Where the plan did not fit:** nothing of weight. `left_out` is empty, since every option Tureen labels is taken and Top K and Min P are said by the flags there already were.
- **Real, by the lead:** a chat of two turns, a comparison of two columns, a conversation of two turns and an agent's run (`ls`, `read`, `read`, answer), complete on `gemini-3.5-flash-lite` with thinking on and on `gemini-3.5-flash` at `high` (537 and 492 thinking tokens in the chat); thoughts carried and sent back (1, 2, then 3 in the agent's run), nothing refused, nothing resent, no key in a log. 81 more requests for the builder's nine questions and the review's orders (`g6.py`, `g7.py`, in the results page). About $0.04.
- **Tests:** `tests/test_gemini.py`, 46, from the kept replies, **added to `tests/run_core.py`**; 17 files run by the builder, all passing; twelve mutations seen to fail. ruff and mypy clean.
- **New strings, three,** in all 14 catalogues, **proposed** until the user reads them: "Google Gemini"; "Google Gemini requires {0}."; "The host blocked this request or its reply ({0}).". Three notes to the model, in English and not translated, write a call and its result as text for the resend.
- **From CI, beside this package:** WP-245's commit failed two jobs. `tests/test_window_modes.py` counts by hand the tests of each GUI file that open a window (`80941ac`), and `tests/test_model_conversation_run.py`, a core test, had imported `src.bubbles` and with it GTK (`8af7097`). A check that every core test module loads with GTK unimportable is now `/var/tmp/tureen-step10/core-loads.sh`, and both rules are in the builders' common file.
---

### Stop and look: the two hosts

After WP-246, native, with a list written by the lead. On the user's word, with a host of each type and the cheapest model of each:

- a host of each type is added by its key, and its models are listed with their limits;
- a chat with thinking on shows the summary as the reply's thinking;
- an agent's run of several turns with tools ends, and its figures show the cap [WP-240](#wp-240-the-output-cap-worked-out-for-each-model) worked out;
- Knowledge, Images and Decisions do not offer the Anthropic host;
- an Anthropic host's editor has the switch, and sampling options are shown as left out;
- **the labels and the new words,** read by the user.

**For the user at this stop, from the build** (added by the lead, 2026-12-13): "Model default" thinking on an Anthropic host turns thinking on for four older models (WP-244's "Done"); `--json` prints a carried part ([left open](#left-open) 38); WP-244's seven strings and WP-245's three, with the switch's row in the host editor. From WP-246: its three strings; a request Gemini refuses for a thought it was sent costs two requests before its words; a Gemini model Tureen's table does not know is offered thinking On alone, with no levels. Still open from the first stop: its rows 1 and 3 to 6, WP-240's "Automatic" with the setting's help, and [left open](#left-open) 34.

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


**Done on 2026-12-13** (`0264fdd`), by a builder on Opus, read by the lead.

- **The list:** an embedding model is a listed entry whose methods hold `embedContent`; its limit is the entry's `inputTokenLimit` (8,192 and 2,048 today), with no table, and `knowledge.py`'s `input_limit` is the one place that asks it, so Tureen's pieces stay under what the host would cut without a word.
- **`embed`:** `POST /v1beta/models/{model}:batchEmbedContents`, at most 100 inputs a call (`BATCH`), a longer list as several calls joined in order; a text or an image (`inline_data`, its type from its bytes) as one content of one part; each call's count and size checked.
- **The size:** what the collection asks, and **768 where it asks for none** (`EMBEDDING_SIZE`; proposed, put to the user on 2026-12-13, not yet answered). A collection made with none asked stores 768; were the constant changed later, such a collection would say its query's size differs and ask to be rebuilt.
- **Unit length:** every vector whose length is not 1 within 1e-4 is divided by its length (`gemini-embedding-001` gives 0.59 at 768).
- **Images** by a table by name (`EMBEDS_IMAGES`): `gemini-embedding-2` yes, `gemini-embedding-001` no and refused before sending, any other not known and sent; the API's "The text content is empty." for an image a model cannot read is told as "This model does not accept images."
- **The task, where the plan did not fit:** `embed` is not told whether it has a query or a document, so by the plan no task would go. **Built instead:** no `taskType` is sent, and the window and the CLI choose Tureen's `embeddinggemma` format, whose two prefixes are word for word what Google documents for `gemini-embedding-2`, for a model whose name begins so (`cli/collections.py` `preset_for`, `widgets/knowledge_common.py` `_model_changed`). `gemini-embedding-001` stays plain. Told to the user on 2026-12-13.
- **Not in the plan and needed:** `model_tag` finds an embedding model too, without which no collection could be made on this type.
- **Real, by the lead** (a new mode `e` of the harness, through the application's own build and search): on `gemini-embedding-2`, two texts and a red square whose caption does not name its colour; 768 numbers of length 1.0000; each of three searches put the right document first (0.86, 0.79, and 0.72 for "a plain red square" against the picture). On `gemini-embedding-001` the texts built and the picture's job failed alone in Tureen's words. Under a cent.
- **Seen and left:** a build of three documents and three searches read the model list 13 times and the entry 5: each job and search checks the model is there, as on every hosted type, and nothing is kept between them. For [WP-255](#wp-255-documentation)'s page, or a later package if it is felt.
- **Tests:** 12 more in `tests/test_gemini.py` (58), from kept replies; `test_cli_collections` 48, `test_knowledge` 12 (delayed: 18 handoffs), `test_knowledge_hosts` 14, `test_knowledge_images` 14, `test_cloud` 53, `test_window_modes` 5 and four more, all passing; ruff and mypy clean. No new string.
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


**Done on 2026-12-13** (`f67ff45`), by a builder on Opus, read by the lead.

- **Which models:** by name, since the list gives an image model a chat model's methods: `IMAGE_WORDS` (`image`, `banana`), shared with the chat filter so that no listed model is two kinds. Nine on the day.
- **The settings are a table by name** (`IMAGE_MODELS`), and **the sizes were measured, not taken from the plan:** each model was asked for a size together with a transparent background, which it refuses before it makes anything; the size is checked first, so a refused size says so and a taken one falls through to the background's refusal (`g8.py`, 77 requests, nothing charged). `gemini-3.1-flash-lite-image` takes `1K` alone; `gemini-3.1-flash-image` `512` to `4K`; `gemini-nano-banana-2.1` and `gemini-3-pro-image` `1K` to `4K`; `gemini-2.5-flash-image` has no size setting. **`gemini-nano-banana-3` (`512` to `8K`, a background) is from the documentation and was not asked;** a model not in the table is offered `1K`. The list of sizes in an error is not a model's own, in either of its wordings.
- **For every model:** the 14 aspect ratios, PNG or JPEG, 0 to 14 reference images (the documentation's number: the count could not be measured this way), and no count, quality or seed. A setting not in a model's row is refused before sending.
- **The request:** `POST /v1beta/interactions`, not streamed, `store: false`, one `user_input` of the references and then the prompt, and `response_format` holding only what was chosen (`resolution` as `image_size`, `output_format` as `mime_type`).
- **The reply** is given back in the chat shape `image_generation.parse_result` already reads (the image as a data URL, the text beside it as the reply's text, the usage with thoughts counted as output); `parse_result` was not changed and nothing is carried.
- **The wait:** 600 seconds (`IMAGE_WAIT`), which is what reaches the transport, since the image run names no wait.
- **Where the brief did not fit:** a reply with no image is not an error of the provider's: the image run fails it with the words it has, "The model answered without an image.", the model's text kept with the run and the usage still counted. And **no type reads `retry-after`:** a 429 is told in the same words as on every type. Measured on the way: Google does send `retry-after` on a 429 (20 requests a minute on `gemini-3-pro-image`, Tier 1).
- **Real, by the lead** (mode `f` of the harness, through the application's own image run): one JPEG of 1024 by 1024, 388 KiB, in 3.5 seconds; 15 tokens in, 1,464 out. $0.035.
- **Tests:** 10 more in `tests/test_gemini.py` (68) and the shared image tests run on this type in `tests/test_image_providers.py` (37); `test_image_run` 46, `test_image_generation` 21, `test_cloud` 53 and three more, all passing; ruff and mypy clean. No new string.
- **For [WP-255](#wp-255-documentation):** every image carries a SynthID watermark, by the documentation; it is on the type's page.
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


**Done on 2026-12-13** (`d776373`), by a builder on Opus, read by the lead.

- **The model** is found in the list by its method, `createDecision` (`gemini-decision-1`, 262,144 tokens); no table.
- **The request:** `POST /v1beta/decisions`, not streamed, **with no `store`** (refused as an unknown parameter; the API keeps nothing): the state as text, each image with its type from its bytes, and the questions by name with System One's own types. A choice's `criteria` is its options, each with its description; a score's is its levels in order.
- **A noul's two descriptions** go into its instructions as `true: …` and `false: …` lines, as on the OpenAI type: the measured request sent none, and the shape the documentation means was not measured.
- **The answer** is already System One's shape and is given back as it came, the usage's totals under Tureen's names. A question not answered or answered in the wrong kind is marked by `decision.parse_result`, as for every type, and is not the provider's error; only a reply with no answers at all is.
- **Capabilities:** images, no boxes (a box question is refused before sending), 1,000 questions (the documentation's number, not measured). No image is converted before it is sent; a format the API does not take is refused in its words.
- **The decision run asks neither `show_model` nor `model_tag`:** it reads the list's entry.
- **Real, by the lead** (mode `g` of the harness, by the tab's own request through the decision run): a picture of a red square judged red at 0.93, the choice `red` at 0.97, the score 1.99 of 2 with its legend; 1,319 tokens read, none written; 1.7 seconds. Under a cent.
- **Tests:** 9 more in `tests/test_gemini.py` (77) and 2 in `tests/test_decision_providers.py` (72, delayed: no handoffs); `test_decision_run` 34, `test_decision` 30, `test_decision_view` 61, `test_window_modes` 5 and eight more, all passing; ruff and mypy clean. No new string.
---

### WP-250. OpenAI's reasoning, carried

**Builds.** [WP-243](#wp-243-reasoning-carried-between-turns)'s mechanism on the OpenAI host type: a reasoning model's encrypted reasoning asked for with each reply, kept unread, and sent back in the next request's input. The builder reads OpenAI's reference for how it is asked for with nothing stored there, and measures it with the cheapest reasoning model, under what is left of that host's allowance.

**Reads.** `src/providers/openai_platform.py:316–322`, `:488–493`; [OpenAI's page](../../openai-provider.md#open).

**Touches.** `src/providers/openai_platform.py`; `docs/openai-provider.md` (its first open point closed).

**Tests that list this by hand.** `tests/test_openai_platform.py`.

**New tests.** A reply with reasoning to carry; the next request holds it; a model that does not reason is asked for none; a change of model sends none.

**Out of scope.** OpenRouter's and Vercel's reasoning details.

**Done when.** The tests pass, and a run of three turns on the real API sends back what it was given.


**Done on 2026-12-13** (`7d25c9f`), by a builder on Opus, read by the lead. **How it is asked for was measured by the lead, not read by the builder** (`experiments/wp242/o1.py`, 36 requests on `gpt-5.4-nano`; the results page's part "OpenAI: reasoning carried").

- **Asked for** by `include: ["reasoning.encrypted_content"]` on a request to a model whose row has efforts, beside the logprobs entry where that is asked; a model that does not reason is asked for none. Taken with `store: false`.
- **Kept:** a `response.output_item.done` whose item is a `reasoning` with a non-empty `encrypted_content` is one part on the reply's last chunk, its value the encrypted content alone, with the place of the call it came before where it came before one. The summary is shown as thinking, as before, and is not kept.
- **Sent back** as `{type: "reasoning", encrypted_content, summary: []}` (`summary` is required; no `id`) before its call, or before the reply's text where it led to none. `Capabilities.carries_reasoning` and `carries_past_summary` are on: an item is taken alone and in any order.
- **The one resend,** narrow: an HTTP 400 with the code `invalid_encrypted_content`, before anything streamed, on a request that held an item, is sent once more with none; the refused items are not carried again, and the reply's figures say it (`reasoning_resent_count`). This is what a key changed in place for another organisation's would meet ([left open](#left-open) 39). No other error is resent.
- **The figures:** `eval_reasoning_count` from `output_tokens_details.reasoning_tokens`, within the output's count.
- **Measured besides:** another model, and a model that does not reason, take an item and do not count it, with no error; Tureen's filter sends it to neither. An item with its id and no encrypted content is taken and not counted.
- **No class inherits from `OpenAIProvider`:** OpenRouter's, Vercel's and the OpenAI-compatible types are unchanged.
- **Real, by the lead** (the harness's four kinds on `gpt-5.4-nano`): all complete at Low and at High. The model reasons seldom on these small prompts: at High the agent's first reply reasoned (21 tokens) and its item went back with each of the three later requests, none refused, none resent; both turns of a model-to-model conversation kept an item. Under a cent.
- **Tests:** 9 more in `tests/test_openai_platform.py` (32; delayed, no handoffs), with two fixtures made from the kept streams, every id and the encrypted content replaced; `test_carried` 65, `test_window_modes` 5 and eight more, all passing; two mutations seen to fail; ruff and mypy clean. No new string.
- **Seen and left:** the fixture `tests/fixtures/openai_responses_think.txt`, committed on 2026-11-24, holds a real reply's item ids and encrypted reasoning as they came. Neither is a key or names the account; for the user to say if it should be scrubbed.
- **From CI:** `tests/test_settings.py` holds by hand what each type's request body holds, and wanted the new `include` entry (`6a901c4`); all six jobs are green on that commit.
- **The build stopped here on the user's word** ("Please stop after developing WP-250 and don't start WP-251 until I give the word.", 2026-12-13).
---

### Stop and look: Gemini's other kinds

After WP-250, native, on the user's word:

- a collection of text and an image, made and searched on a Gemini host;
- one image, with a setting changed;
- one decision of each kind of question;
- an agent's run on each of the three companies' hosts, with thinking on, of several turns.

**For the user at this stop, from the build** (added by the lead, 2026-12-13):

- **The size of a vector on a Gemini host where a collection asks for none: 768** (WP-247), proposed and not yet answered.
- **The embedding format chosen by name for `gemini-embedding-2`** (Tureen's `embeddinggemma`, Google's documented words), where the plan would have sent no task (WP-247).
- **`gemini-nano-banana-3`'s image settings are from the documentation,** not measured; every other image model's sizes were measured (WP-248). The cheapest image model makes `1K` alone.
- **A yes or no question's two descriptions** go into its instructions on a Gemini host, as on OpenAI's (WP-249).
- **A rate limit's `retry-after` is read by no type** (WP-248): told in the same words everywhere.
- **Building a collection reads the model list once for each job and search** on every hosted type (WP-247): 13 times for three documents and three searches.
- **The old OpenAI fixture** with a real reply's ids and encrypted reasoning (WP-250's "Done").
- **New words since the last stop:** none in WP-247 to WP-250.
- **Still open from the stops before:** the two hosts' list, and the first stop's rows 1 and 3 to 6.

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

**Done on 2026-12-17** (`745eafa`), by a builder on Opus, read by a fresh reviewer, one fix round. **How each gateway takes a marker was measured by the lead, not read by the builder** (`experiments/wp242/c1.py`, `c2.py`; the results page's parts "OpenRouter and Vercel: cache markers" and those added under it).

- **The switch was put to the user before the build,** as this section asks: one request alone with a long prompt cost 21% more with a marker ($0.000368 against $0.000304). **The user chose always on, no switch** (2026-12-17), over markers on agents and on chats from their second turn, and over a switch on a host.
- **One rule of placing on the three types:** `{"type": "ephemeral"}` at the end of the system prompt and at the end of the history, two at most. Anthropic's own type: `system` as one marked block, or the last tool where there is no system prompt; the last block of the last message that can take one, never a thinking block nor an empty text. OpenRouter and Vercel: on a text part of the content of the last system message and of the last message, a string made a list of one part for those two messages alone. No field at the top of the request (Vercel ignores it) and no `providerOptions` (OpenRouter ignores it).
- **Which models, by name: `anthropic/…` on both gateways** (after a leading `~` on OpenRouter). **Not a Gemini model on OpenRouter, which the first build marked:** the reviewer saw that it had been measured with one marker and was sent two; a loop of four requests then showed that the marker that moves makes it write the whole prompt again each time ($0.0103 against $0.0045 with none). It caches by itself there, as through Vercel and on Google's own API. Alibaba's Qwen, documented on OpenRouter, was not measured and is sent none.
- **Every other model and type is sent the body it was sent before;** a test walks every registered kind but the three.
- **Measured on Anthropic's own API:** a marker that moves with each request, beside thinking blocks bound with `drop_block`, dropped none.
- **The figure `prompt_eval_cache_write_count`:** from `cache_creation_input_tokens` (Anthropic), `prompt_tokens_details.cache_write_tokens` (OpenRouter) or `cache_creation_input_tokens` at the top of the usage (Vercel). It goes to the usage event's `cacheWriteInputTokens` where it fits beside the cached count within the prompt, into the stored figures, and into a reply's figures as **"Written to cache: {0} tokens"** where above zero (a zero would show on every reply of a gateway). `reply_cost` prices it at `input_cache_write` where the host says no cost: by hand from a kept reply it gives the host's own cost to the last digit.
- **The agent's requests, byte for byte:** `SameBytesTests` in `tests/test_agent_loop.py` holds a stretch of four requests and a second turn of two: the tools, the system prompt and every earlier message are the same in the next request. **Nothing was found to change;** the builder read the loop for an order or a time and found none. The three known decisions (a tool found mid-run, a note at the tail, knowledge passages) are not in the test.
- **Not asked, and fixed:** a system prompt of spaces alone is no longer sent to Anthropic (it went as a string before, and would have become a marked block of spaces).
- **The real check** (`/var/tmp/tureen-step10/real/run.sh 70 <kind> <model> d --reads3 [--nocache]`, the second flag taking the markers out), an agent listing a folder and reading three files, five requests, Claude Haiku 5.5, 2026-12-17:

  | Host | Written, by request | Read, by request | Charged | Charged without |
  | --- | --- | --- | --- | --- |
  | Anthropic | 1,782, 134, 112, 111, 110 | 0, 1,782, 1,916, 2,028, 2,139 | $0.00053 (the usage at list prices; the API gives no cost) | $0.00122 |
  | OpenRouter | 1,784, 138, 114, 113, 112 | 0, 1,784, 1,922, 2,036, 2,149 | $0.00053 (its own `cost`) | $0.00118 |
  | Vercel | 1,784, 138, 114, 113, 112 | 0, 1,784, 1,922, 2,036, 2,149 | $0.00056 (its own `cost`) | $0.00118 |

  A Gemini model through OpenRouter after the fix: five requests, nothing written, no marker sent.
- **Left open 37 was measured** and is in its row: a chat that uses a knowledge collection on a Claude model never reads its history from the cache, since a turn's passages are gone from its message after its own run, and pays a quarter more on that history each turn. **The user's, at the stop after WP-255.**
- **Also the user's, from the review:** a request sent once is written and never read, a quarter more on its input: an agent's summary of its history is the large one (`src/agent/summary.py`), then `generate_text` and a comparison's column. That is "always on" as chosen; a way out would be a word from the caller to the provider that a request is sent once.
- **By the documentation, not measured:** the host looks back about 20 blocks from a marker, so a reply of ten or more calls at once may leave the next request reading the system prompt alone.
- **One new string:** "Written to cache: {0} tokens", in the 14 catalogues.
- **Seen once by the builder and not again:** `test_ui`'s `test_a_host_changed_but_listed_as_before_has_its_models_asked_again` failed under the delayed aid twice in its first round; the lead ran the file delayed once on the commit before and twice on the package, and the builder once more: all passing. Its last assertion is not what its wait holds. Left as it is, noted in the baseline.
- **No file was added to `tests/run_core.py`.**

---

### WP-252. Exact token counts

**Dropped by the user on 2026-12-17, on the measuring this section asks for.** Tureen's estimate (bytes ÷ 4) against what each host counted, over the kept requests of `experiments/wp242/out/`: the host counted 1.07 to 1.12 times the estimate on OpenAI's and Mistral's models, about 1.3 times on Gemini's through a gateway (0.90 to 0.96 on Google's own API, on other text), and 1.35 to 1.44 times on Claude Haiku 5.5. That is for a run's first request alone: from the second on, the measure is raised by the host's own count of the request before. Only Anthropic and Gemini have a count call, their contexts are 200,000 to 1,000,000 tokens, and Gemini's count is near, not exact. Put to the user with three choices (drop; build; raise a first request's estimate by a factor per type): **dropped.** Nothing was built; the text below is the plan as it stood.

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

**Corrected on 2026-12-17, from the build.** The first builder stopped before building: an artifact has nowhere to keep a document's page count (`artifacts` holds an id, a session, a run, a name, a type, a size and a hash), and a later turn sees only an attachment's id and type, so neither the measure nor a page limit can know the pages without parsing the file again at each request. Put to the user with three choices (a column; parse each time; count by size): **a column, `artifacts.pages`, schema 35,** filled when a PDF is attached. "Touches" gains `src/database.py`, `src/run_store.py`, `src/artifact_store.py`, `src/engine/own.py` and [the storage schema](../storage-schema.md). **Built after WP-254,** which was started while this waited for the answer.

**Done when.** The tests pass, and a question about a PDF of two pages is answered on each real host.

**Done on 2026-12-17 and 18** (`849e53d`), built after WP-254, by a builder on Opus, read by a fresh reviewer, one fix round of twelve points. Which models read a PDF and the limits were measured and read by the lead (`experiments/wp242/g9.py`; the results page, "A PDF: which models read one, and the limits").

- **Built as the plan and its correction say:**
  - **A model says whether it reads documents:** from Anthropic's list (`capabilities.pdf_input.supported`), and every Gemini chat model (all 18 read the test file).
  - **Only a chat takes one:** the composer of a chat tab, by the chooser or pasted, shown as a chip with its name and pages; `tureen chat --document`, in the completions and the manual page. Every other composer pastes a copied PDF file's path as text, as before. A recipe's file variable that is a PDF now goes as a document too (before, every attachment went as an image).
  - **Schema 35:** `artifacts.pages`, counted by the daemon with pypdf as the file is stored, never a client's count; null for a file kept before or unreadable, and then counted when first read to be sent and written to its row. A PDF that cannot be read or has a password (an owner's password too) is refused in words; nothing goes out as "one page" unread.
  - **On the wire:** a `document` block before the text, sent again in its place on every later turn, so Anthropic's cached prefix holds.
  - **The measure:** pages times the type's figure (Anthropic 1,600, Gemini 520), in the window's estimate, the agent's measure and its summary; a PDF that is not sent is not counted.
  - **The limits, refused before sending:** Anthropic 600 pages a request summed over the chat, 100 where the context is under a million tokens or not known, 128 MB a request; Gemini 1,000 pages and 50 MB a file. From each company's documentation, not measured.
  - **A model that reads none:** offered none; a turn that holds one refused; earlier ones left out with a notice on the reply, and on `tureen chat`'s stderr. An agent's session and `tureen run` print no such notice.
  - **An export** writes a PDF as a link of its own type, not as an image.
- **Found by the reviewer and fixed:** `--document` missing from the completions (CI's core job would have failed); the agent's summary sizing a PDF at zero; the export writing a PDF as a PNG; an unread PDF sent as one page; a restored PDF parsed on the window's main loop; a file's name in a toast read as markup (a toast's words are now plain text everywhere); the estimate counting PDFs not sent; the paste of a PDF file lost in the other composers.
- **Left as they are:** the composer's meter counts only while the estimate is shown, as before; a PDF brought back by Edit or Run Again is counted on a worker, and shows with no name until attached again; the daemon counts the pages of every stored PDF with no bound of its own on time.
- **Twenty-four new strings,** proposed (the list is in the builder's report; among them "This model does not read documents.", "Remove the PDFs or select a model that reads documents to send.", "Attach an Image or a PDF", "Earlier PDFs were left out: this model does not read documents.", the limits' four sentences and two plurals, "{0} page / {0} pages" and "{0} file selected / {0} files selected").
- **`tests/test_documents.py` is new and in the core job's list** (`tests/run_core.py`), with `tests/pdf_kit.py` (a PDF of two pages made by hand, 896 bytes, the same bytes as WP-242's measured file). pypdf is in `requirements.lock`.
- **Protocol:** `artifacts/write` takes an optional `pages`; `drafts/get` gives a stored count; `historyDocumentsOmitted` at a run's end (noted on `engine-protocol.md`).

| Real check, the harness's mode `h`, run before and after the fix round | Result |
| --- | --- |
| `claude-haiku-5-5`, a chat of two turns about the PDF of two pages | Both answered rightly ("The heron is grey, and the kettle holds 3 litres."; "Page two."). The store kept 2 pages. Estimated 3,226 tokens, counted by the host 3,196; turn 2 estimated 3,252, counted 3,240, of which 3,192 read from the cache. Under $0.001. |
| `gemini-3.5-flash-lite`, the same | Both answered rightly. Estimated 1,066, counted 1,065; turn 2 estimated 1,092, counted 1,093. Under $0.001. |

The lead's tests after the fix round, all passing: `test_documents` 22, `test_cli_complete` 36, `test_step9_documentation` 22, `test_upgrade` 23, `test_upgrade_warning` 6, `test_run_schema` 8, `test_artifact_store` 20, `test_run_store` 18, `test_socket` 58, `test_own_calls` 58, `test_anthropic` 67, `test_gemini` 84, `test_host_search` 22, `test_settings` 9, `test_i18n` 5, `test_architecture` 23, `test_window_modes` 5, `test_cli_chat` 46, `test_agent_loop` 88, `test_agent_summary` 76, `test_recipe_run` 108, `test_export_files` 2, `test_chat_run` 221, `test_engine` 246, `test_ui` 52, `test_chat_view` 155; ruff and mypy clean; the no-GTK load check 121 of 121.

---

### WP-254. Web search by the host

**Begins with its open points put to the user:** whether a recipe may name the search; whether Anthropic's fetching of a page is offered with it; what the price of a search is on each host and how it is shown; whether the sources are kept with the reply.

**Answered by the user on 2026-12-17:**

1. **A recipe may name the search, like any tool.** It is used only where the session has it on and the model's host can search, asked about once for a run.
2. **Anthropic's fetching of a page is not offered.** The search alone, on both hosts; Tureen's own `fetch_url` stays what fetches.
3. **The price is not written in dollars.** A reply's figures gain the number of searches, and the switch's description says a search is charged by the host beside its tokens. (Measured and told to the user: about $0.01 a search on Anthropic and some 27,000 input tokens for what it read on Haiku 5.5; about $0.014 on Google, whose reading is not counted as tokens.)
4. **The sources are kept with the reply** and shown as links when the chat is opened again.

**A fifth point, found by the lead while reading Google's terms for WP-255 and answered by the user the same day (2026-12-17):** the Gemini API's additional terms (effective March 23, 2026) say a grounded answer is shown "with the associated Search Suggestion(s)", which Google returns as a block of its own HTML. Tureen has no web view. Put to the user with four choices (the suggestions as links; Anthropic hosts alone for now; a web view; sources only): **the suggested queries are kept with the reply and shown under the sources as links that open Google Search in the browser,** labelled as Google's, not in Google's own styling, and the pages say so.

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

**Done on 2026-12-17** (`6a16986`), by a builder on Opus, read by a fresh reviewer, one fix round. What each host takes was measured by the lead before and during the review (`experiments/wp242/g10.py`, `g11.py`, `s1.py`, `s2.py`, `s3.py`; the results page's search parts).

- **Built as the plan says, with these corrections to it:**
  - **"Where the host takes a limit for one request it is given what is left" is wrong and was not built.** Measured in the review: the same reply sent back with a different `max_uses` drops every bound thinking block (a changed tool list) and would end the cache's prefix. **`max_uses` is one number for a whole run:** the smaller of 5 and the run's Maximum tool calls. The tool is still withheld once the count is spent; a reply that makes more searches than were left has them all counted.
  - **Anthropic is sent its older search tool** (`web_search_20250305`) on purpose: it needs no code execution and no container, and was measured on Haiku 5.5.
  - **A paused turn is sent again unchanged,** five times at most and not once the turn's searches reach what was left when it began. The pause was never provoked on the real API; the tests script it.
  - **Anthropic's search blocks are carried whole in their order,** wherever they come in the reply, and sent back only to the host, type and model that made them, with thinking on or off; a search's call with no result is never carried. Measured: sent back whole, nothing dropped; left out, the thinking is dropped; a result without its encrypted content, 400.
  - **Nothing of a search goes back to Gemini** (measured: taken either way, also in the open turn of a reply that searched and called a function).
  - **On Gemini one call is logged for each query;** the reply's cited sources go on the first, and the others say "The host does not say what the search found."
  - **Kept with the reply, no schema change:** at most 50 sources and 10 suggestions, a title cut at 300 characters, an address over 2,000 left out; Google's suggestions read from its HTML block (none from a block over 200,000 characters), only addresses that begin `https://www.google.com/search?`.
  - **The stuck check leaves the host's searches and the permit out.**
- **The policy, found right by the reviewer:** the entry is made in one place, for a chat and the agent's loop alone, and needs the tool on, the model's own word that it can search, calls left and a permit that passed the policy. Never on a summary or title request, `generate_text`, a comparison, a model-to-model conversation, a quick ask, a steps recipe, the command line's `--tool`, or for an MCP client; a model's own call named `web_search` ends invalid before the policy.
- **Not counted, and said on the provider pages:** a reply stopped by the person or failed before its end has its searches neither counted nor logged though the host charges for them, and a request tried again may search again. After a search on Anthropic the context's measure runs high for one request (by the reviewer, not measured).
- **The command line has no switch for the search.** A `tureen run` continuing a session that has it on inherits it and asks at the terminal.
- **Nine new strings,** proposed: "Web search by the host"; "Allow {0} to search the web as the model answers, in this run? The host charges for each search beside the tokens."; "Web searches: {0}"; "Let the host search the web"; "The host runs each search and charges for it beside the tokens."; "Web sources"; "Search suggestions from Google"; "The search found nothing."; "The host does not say what the search found."
- **`tests/test_host_search.py` is new and in the core job's list** (`tests/run_core.py`); it imports no GTK.

| Real check, the harness's mode `i`, 2026-12-17, run before and after the fix round | Result |
| --- | --- |
| `claude-haiku-5-5`, a chat of two turns with the switch on, then an agent's run | All three runs completed, each asked once. Turn 1: one search, counted, one call in the log, four parts carried, one source kept. Turn 2: no search, the four parts sent back, nothing dropped or refused, 11,698 of 11,988 prompt tokens read from the cache. The run: one search, one call, one source. `max_uses: 5` with every request. About $0.03 a time. |
| `gemini-3.5-flash-lite`, the same | All three completed, each asked once. Turn 1: one search, counted, one call, three sources and one suggestion kept. Turn 2: no search, nothing of the search sent back. The run: one search, one call, one suggestion; the model cited no source. About $0.03 a time. |

The lead's tests after the fix round, all passing: `test_host_search` 22, `test_anthropic` 67, `test_gemini` 84, `test_agent_stuck` 45, `test_timeline` 34, `test_tool_executor` 169, `test_mcp_server` 184, `test_carried` 65, `test_settings` 9, `test_i18n` 5, `test_architecture` 23, `test_window_modes` 5, `test_cloud` 54, `test_chat_run` 207, `test_agent_loop` 86, `test_recipe_run` 106, `test_ui` 51, `test_chat_view` 147, `test_agent_view` 90; ruff and mypy clean; the no-GTK load check 120 of 120.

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

**Done on 2026-12-18** (`3b36b8d`), by a builder on Opus, read by the lead (M). No source changed; the version is unchanged and no release entry was added.

- **Written:** `documentation/hosts-and-providers.md` (the two types' keys, their columns in "What each host type supports" from each type's `Capabilities`, four new rows, a section for each type, "Prompt caching", "Reasoning carried between turns", "What each company keeps and sees"); `chats.md` ("Attaching a PDF", "A request the model declines", "Web search by the host", the figures); `agents.md` (the search as a tool, the cost budget, caching in a run); `knowledge.md`, `images.md`, `decisions.md`, `tool-calling.md`, `structured-output.md`, `command-line.md`, `recipes.md` (what differs on the two types); the index; `README.md`; the metainfo's description and two keywords (its one changed string translated in the 14 catalogues).
- **Each statement about a company has its page and the day it was read** (17 December 2026), from the lead's reading (`/var/tmp/tureen-step10/wp255-sources.md`): Anthropic's 30 days and its exceptions, no training by default, $10 per 1,000 searches; Google's paid and unpaid terms, 55 days, the Interactions API's logging on by default, $14 per 1,000 searches, the search suggestions, the SynthID watermark. The lead held each figure and link to the sources file: all match.
- **Not said, since no page read says it:** what `store: false` changes at Google (the page says Tureen asks for nothing to be stored and Google's logging stands all the same); who runs Anthropic's searches; whether a declined attempt is charged; either company's cache prices.
- **Said as built though still marked proposed on this page:** a Gemini collection's size of 768 where none is asked.
- **The cost budget:** neither type gives a cost nor lists prices (`chat_run.reply_cost`, each type's details), so a run on them is never stopped by the budget, and no search is priced. The agents page says so.
- **The release text is not written:** the draft is step 9's ([WP-238](step-9.md)), the user's to edit, and it names the backup of version 33; the schema is now 35 (`pre-v35`). A line for it, proposed by the builder: "On Anthropic and Google Gemini hosts: chats with PDFs and the host's web search, Google's embeddings, images and decisions; prompt caching, and a model's reasoning carried between turns on OpenAI, Anthropic and Google Gemini."
- **Tests, by the lead:** `test_step9_documentation` 22 (the link check among them), `test_desktop_documentation` 11, `test_os_agent_documentation` 7, `test_i18n` 5, all passing. The builder checked each bold label it added against `po/tureen.pot`.

---

### Stop and look: caching, a PDF and search

After WP-255, native, on the user's word:

- an agent's run on each host shows tokens read from the cache;
- a PDF in a chat on each of the two hosts, and the attach button on a local host;
- the search in a chat, and in an agent's run with Maximum tool calls set low;
- the documentation's pages, read by the user.

What the user reports is written here.

**Reached on 2026-12-18:** WP-251, WP-253, WP-254 and WP-255 are built and pushed (`745eafa`, `849e53d`, `6a16986`, `3b36b8d`); WP-252 was dropped. The build stops here, as the user said ("continue through to the end of step 10" of the packages then defined, WP-251 to WP-255). The look is the user's.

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

**Done on 2026-12-18** (`fea19b9`).

- **Built:** `src/agent/owner.py`, the one place that says whose each count is: `whose`, `mine` (the one test every reader asks), `of` (the owner of what the loop is handed) and `Owned`, the writer. Every reader of `agent/loop.py`, `summary.py`, `stuck.py`, `blocks.py` and `chat_run.context_of` takes `owner=None` as its last keyword argument; `player.py`'s five reads use `mine` and stay the run's own. `Executor._fold` keeps each call's owner (`Written.owner`) and its counts stay the run's; `Executor.resume(owner=)` takes up one agent's calls.
- **The writer:** `Owned(context, owner)` overrides `emit`, `text`, `reasoning`, `tool_call`, `tool_result`, `step` and `interrupt` and passes everything else to the `RunContext`. With no owner, each event is what the context writes.
- **Checked:** a row of another owner's text message would have reached a model through `context_of` before this package (owned events were passed over, owned rows were not), and `_said_last` read every message of the tree. Both now read by owner. No chat's or agent's run writes such a row today, so no output changed. A comparison sends one prompt to each column and never history; a model-to-model conversation writes no sub-agent; the export and the command line show and do not send.
- **Left as they were, outside the package's files:** the owner tests of `cli/runner.py`, `model_conversation.py:278`, `tools/starting.py`, `run_derived.py:129` and `widgets/agent_view.py:1499` (where the steps saved as a recipe are gathered; `agent/saving.py` reads no event).
- **Measured** (the median of five, this machine, in the Flatpak's build folder): on a log of 2,000 turns shared by four owners (20,010 events, 6,004 message rows), what one request reads before it is sent takes about **3.3 seconds**, for the parent and for a child alike; on 500 turns of one owner (today's shape) about **0.75 seconds**. Most of it grows with the whole log whoever reads: `history()` 346 ms, read five times for a request (in the loop, `summarised`, `state`, `_counted`, `_near_before`); `context_details()` 445 ms; the executor's `_read` 358 ms; `context_of` 62 ms; the stuck check 35 ms. `_said_last`, read only as a run ends without an answer, 2.3 seconds (it folds the tree). Nothing was made quicker. **Open, the lead's proposal:** the loop reads the log once for a request and hands it to its readers; not built, since no package asks for it.
- **What a child will need that the writer does not give** (for [WP-257](#wp-257-a-sub-agent-in-a-run)): `spent` is one figure a stretch, each call replacing the one before; `on_cancel` must be given the child's id; the pause is taken by whoever reaches `safe_point` first; `steering()` writes the person's messages as the parent's; `asked()` and `resume` are the stretch's; `first`, `message`, `request` and `settings` are the run's; an outcome ends the whole stretch.
- **Tests:** `tests/test_agent_owner.py`, 10, added to `tests/run_core.py`. By the builder: 16 files or globs, all passing, none changed but the two lists. By the lead: `test_agent_owner` 10, `test_agent_loop` 88, `test_tool_executor` 169, `test_chat_run` 221, `test_architecture` 23, all passing; `ruff` and `mypy` clean; the core job's modules load.

---

### WP-257. A sub-agent in a run

**To settle, before code.** How the loop's own tools reach the run, since a `Tool` cannot: the builder proposes from how `find_tools` is offered, and the lead decides.

**Settled on 2026-12-18,** from the builder's proposal (`/var/tmp/tureen-step10/wp257/proposal.md`):

- **The two are `Tool` objects the loop builds each stretch** around one object that holds the run's agents (`src/agent/subagents.py`), put in the run's set as `find_tools` is, so the executor checks, asks about, logs and counts their calls as any tool's. The call's id reaches a tool already (`ToolContext.call_id`).
- **Placeholders are registered** under a source of their own, `agents`, listed only where named, as the host's search is ([WP-254](#wp-254-web-search-by-the-host)): a record's `tools` can then name them. They are in no default, no recipe may name them, and `tools/list`, Tureen's MCP server and `tureen tools call` never offer them, until [WP-262](#wp-262-the-views) builds the panel. This corrects "in no registry" above.
- **A child runs the loop's stretch on a thread** with a writer of its own that answers what is the stretch's: it never takes the run's pause nor the person's messages, has nobody to ask, and its outcome ends it and not the stretch.
- **A stretch that ends to wait** (a pause, a question) brings each child to its next safe point, written suspended. **One that ends the run** (the parent's answer, a failure) stops each child, written `cancelled`: such a run never goes on. This corrects "each child still working closed as suspended" for those ends.
- **The engine gains two small things:** `RunContext.pause_asked()`, which looks at a pause without taking it, and `close_owned(owner)`, which closes one agent's open step, message and calls as a stop of the run closes everyone's.
- **A limit nobody raised ends a child** as it ends a run, a result for the parent.
- **Not held here:** Maximum tool calls and the budget are counted from the log, so calls in flight in other agents may pass them. [WP-259](#wp-259-approvals-questions-and-limits-over-a-runs-agents) holds Maximum tool calls; the budget is not held (corrected on 2026-12-18).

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

**Done on 2026-12-18** (`a28884a`).

- **Built:** `src/agent/subagents.py`: the tools `SpawnAgent` and `WaitAgent` (placeholders with no hub), the hub `Agents` (`resume`, `spawn`, `wait`, `spend`, `settle`), a child's context `Child` and the parent's `Parent`, the words `CHILD` and `PARENT`. `agent/loop.py`: `AgentKind.run` makes the hub where the record names either tool and settles it at every end; `_run` puts the loop's own tools in the parent's set and drops them from a child's; `system_prompt(part=)`. `tools/registry.py`: the source `agents` in `NAMED_ONLY`, `ToolSet.putting`. `presets.listed(agents=)`, `AgentKind.offers_agents` (False on a recipe's loop). `tools/executor.py`: an agent that is not the run's first has nobody to ask. `tools/finding.py`: `found` and `offering` by owner. `engine/run.py` and `engine/engine.py`: `pause_asked`, `close_owned`. `engine/reader.py`: a sub-agent under the call that started it. `cli/history.py`: a call's children shown under it. `settings_policy.py`: `limits.agents_at_once`, 3, from 1 to 8, not yet shown in Preferences.
- **`wait_agent`, as built after the review:** it waits for one of the chosen children that was working as the wait began; with none working it answers at once. A wait that came back with nothing (the seconds passed, a pause was asked) is marked on its result, is no move for the stuck check and is not counted toward Maximum tool calls; one that gave an ending is a call as any. Before the fix, four waits running on one slow child ended the run as stuck.
- **A spawn on a paid host is asked about, the parent's own model included** (the class `paid`, as `generate_text`'s). An answer for the run covers the later ones. **Open, the user's at the stop:** whether a child on the parent's own model should be asked about at all.
- **What the review found, and what was done:** a stop of the run while the parent's answer was being settled could close the run as failed or leave a child suspended in a completed run (the child's end is now written under the parent's hold); a default name could repeat a given one; the sum spent could go backwards for a moment; a new child on a model not yet loaded learned no context size; a child ended at a limit looked like any other to the parent (its state now carries a note in English). Tests owed were written: 52 in `tests/test_agent_subagents.py`, three in `test_engine`, one each in `test_reader`, `test_mcp_server` and `test_recipe`.
- **Left as they are:** on a pause or a question the stretch waits, with no deadline, for each child's turn to end (Stop still works); children are started again before the parent's own resume is decided, so a stretch that ends at once has made one request for each; a child that worked in two stretches is two items under its call (for [WP-262](#wp-262-the-views)); a cancelled waiting run leaves its children marked suspended in the log; `find_tools` cannot be named in a child's `tools`; a failed child's words reach the parent's model as the loop wrote them for a person, translated.
- **The words to the models** (`CHILD`, `PARENT`, the two descriptions, the note of a child ended at a limit) are the lead's proposals and are read by the user at the stop.
- **New strings** (four, in the 14 catalogues): "Agents at once", "How many sub-agents of a run may work at the same time.", "Start a Sub-agent", "Wait for Sub-agents".
- **Tests:** by the builder, 27 files or globs in the first round and 12 in the fix round, all passing. By the lead after the fix round: `test_agent_subagents` 52 (twice), `test_reader` 54, `test_mcp_server` 186, `test_recipe` 72, `test_agent_stuck` 45, `test_tool_executor` 169, `test_agent_loop` 88, and before it `test_engine` 252, `test_cli_history` 34, `test_settings_store` 52, `test_i18n` 5, `test_architecture` 23, `test_tool_registry` 17, `test_agent_owner` 10, `test_find_tools` 13, all passing; `ruff` and `mypy` clean; the core job's modules load. `test_agent_subagents` is in `tests/run_core.py`.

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

**Done on 2026-12-18** (`5d01612`).

- **Built:** in `src/agent/subagents.py`, the tools `SendInput`, `CloseAgent` and `ListAgents`, placed and kept out as the first two are (`NAMES` holds the five); a child's inbox, taken at its safe point (`Child.steering`); the interrupt (`Child.cut`, `Agents._again`); the telling (`Agents.tell`, at the parent's safe point, a message marked `agentEnded`); `wait_for_any`. In `src/agent/loop.py`, the run that waits (the answer's branch, `_since_answer`), and `state` reading interrupted replies and failures since the agent's last message. In `src/chat_run.py`, the mark `interrupted` on a cut reply's end, which `context_of` leaves out with what is its own.
- **The engine,** as the lead allowed and no wider: the ordering rules and the reader take a sub-agent announced again once it has ended in the stretch, and refuse one still active or one that names another parent; a sub-agent announced again can be stopped alone again (the run forgets its earlier stop and hooks).
- **An interrupt does not end the sub-agent in the log.** The cut reply is closed and marked; where the cut came as the model reasoned, an empty reply is written to carry the mark, so the reasoning is not taken for the next reply's.
- **`close_agent`** writes a working child's end with the code `closed`; one that had ended is closed by the call's own result, read back from the log.
- **Settled in the review, beyond the plan's words:**
  - **An empty reply to a telling is nothing to add:** no nudge and no failure, and the parent's earlier answer stands. Before, a parent that had answered in full and was told of an ending failed the run with "gave no answer".
  - **Failed requests in a row are counted since the agent's last message,** so a child started again has its tries again. This holds for a run's own agent too.
  - **A telling is no message of the user's for the stuck check.**
  - **`send_input` to a child whose ending was not yet told** names that answer's handle in its result.
- **What the review found, and what was done:** what a child spent before an interrupt or a restart dropped out of the stretch's figures (kept now); a parent with the host's search on, paused as it waited, was asked again at once; Stop on a child stopped and started again in one stretch did nothing; the interrupt's tests passed with its closing step removed (pinned now, and each fix was checked by breaking it).
- **Left as they are:** the telling is shown as the person's message in the timeline, the export, the search and `tureen history show` until [WP-262](#wp-262-the-views); a failed child's words reach the parent's model as the loop wrote them for a person; an unattended run waits for as long as a child's request hangs ([WP-263](#wp-263-a-time-limit-for-a-run) bounds it); four `list_agents` running with one result end the run as stuck; two endings at one safe point are two messages in a row; a parent that answers on its last turn while a child works meets its turn limit once the child ends.
- **The words to the models** (the sentence added to `PARENT`, the three tellings, the three descriptions) are the lead's proposals, read by the user at the stop.
- **New strings** (three, in the 14 catalogues): "Send to a Sub-agent", "Close a Sub-agent", "List Sub-agents".
- **Tests:** `tests/test_agent_subagents.py` holds 114 (in process and over the socket); more in `test_engine` (260), `test_reader` (55), `test_agent_stuck` (46), `test_mcp_server`. By the lead after the fix round: `test_agent_subagents` 114 three times, `test_engine` 260, `test_agent_stuck` 46, `test_agent_loop` 88 (unchanged), `test_chat_run` 221, `test_reader` 55, `test_architecture` 23, and before it `test_mcp_server` 186, `test_i18n` 5, `test_recipe_run` 108, all passing; `ruff` and `mypy` clean; the core job's modules load.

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

**Done on 2026-12-18** (`5b65834`).

- **Built:** in `src/tools/executor.py`, the stand-in of WP-257 removed (a sub-agent's call is asked about); who asks named on the interrupt (`agent: {id, name}` under Tureen's key, and the message "Sub-agent {name}: …"); a limit of the run's written as the run's, naming no agent; Maximum tool calls counted under the one lock of the run's agents, each call held from its yes to its result (`owner.Held`); the search's permit asked once. In `src/agent/subagents.py`, an agent's question ending the stretch (`will_ask`, `before_request`, `gate`, a child at rest), `settle` writing each waiting agent suspended and giving one outcome, `read` and `start_again` for the next stretch. In `src/agent/loop.py`, the run's side of it.
- **The engine,** as the lead allowed: `close_owned` closes an owner's calls taken up from an earlier stretch (the ordering keeps each call's owner across stretches); `RunContext.restamped` stamps an interrupt's expiry anew.
- **Settled in the review, beyond the plan's words:**
  - **A question and a pause never go out together.** Where a question is open as the stretch ends, the pause is dropped, as one agent's run drops it. Before the fix the two went out as one outcome nobody could answer.
  - **A sub-agent stopped or closed after it asked asks nothing;** where nothing is then left to ask, the stretch goes on with no pause.
  - **A question's time to answer counts from the stretch's end,** not from when the agent asked.
  - **The hub's own tools start the suspended sub-agents first,** so a `wait_agent` or `close_agent` taken up after a raise acts on agents that are running.
- **The cost budget is not reserved** (corrected here: WP-257's line said this package would hold it). It is checked before each request against the log, by each agent, so it may be passed by the requests and paid calls in flight in other agents. It is asked about once, as the run's.
- **Left as they are:**
  - Each round's settling reads the log under the agents' lock (about 0.36 s at 20,000 events); the others' safe points and a Stop wait behind it.
  - A `wait_agent` in flight is one held call, so another agent may meet Maximum tool calls one call early.
  - Each sub-agent's question wakes a waiting parent and costs it a request and a turn.
  - Where two agents reach the budget together, the one question carries the first agent's figure; a raise that does not cover the second asks again.
  - A server's question held while the other agents rest runs against that server's own time.
- **New string** (one, in the 14 catalogues): "Sub-agent {0}: {1}". **The child's words** lost their last sentence ("You cannot ask the user anything…"), which was no longer true.
- **Tests:** `tests/test_agent_subagents.py` holds 165; one more in `test_engine` (262). By the lead after the fix round: `test_agent_subagents` 165 three times, `test_engine` 262, `test_tool_executor` 169, `test_agent_loop` 88, `test_reader` 55, `test_socket` 58, `test_host_search` 22, `test_architecture` 23, and before it `test_who_answers` 39, `test_server_question` 10, `test_i18n` 5, all passing; `ruff` and `mypy` clean; the core job's modules load. Each fix was proved by breaking it.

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

**Done on 2026-12-18** (`5113a5c`).

- **Built:** in `src/tools/executor.py`, the order of a reply's calls held between the rounds of a run's agents, under the agents' one lock (`owner.Held.flight` and `queue`; `_turn`, `_leave`): a call starts once no other round's call in flight, and none that came first and waits its turn, makes it wait by `_waits_for`'s own rule. A run of one agent takes no lock.
- **A call still waiting its turn as the stretch ends to wait** (an agent asks) does not run: it ends cancelled with the code `not_run` and words for its model to make it again, and is not counted toward Maximum tool calls.
- **`write` over a file another agent changed** since this agent last read or changed it is refused: "{path} was changed by another agent of this run since you read it. Read it again, then make your change." It is decided from the run's log and the changes kept (`ToolContext.seen`, `Write._changed_by_others`), with no new store.
- **`edit` needed nothing:** it matches `old_text` against the file as it is under the file's lock, and fails in words that say to read the file again.
- **Corrected here:** the changes Revert puts back are kept in `file_changes` (`src/file_changes.py`), not `run_changes`, which is the run's history for A2A. A sub-agent's changes were kept already, under the run and its own call; whose each was is that call's owner in the log. **No schema change.**
- **Not caught, and said so in the source:** a file an agent never read or changed is replaced by its `write` as before; a change another agent made with a command is not kept in `file_changes`.
- **The words** (the lead's proposals, read by the user at the stop): to a parent in a run that works in folders, "Divide the work so that no two agents write the same files."; to a child there, "You are not alone in this folder: other agents of this run may change files while you work. Do not undo a change you did not make, and read a file again before you change it." A Conductor's run gets neither.
- **A fix to WP-259 that CI found** (both first Flatpak jobs failed on `5b65834`): an agent that looked for the host's search permit just after another agent's was answered waited 30 seconds for a result already written. The state is now read once under the lock, and only a permit still open is waited for. A test that holds it for certain is owed in [WP-261](#wp-261-a-recipe-as-a-sub-agent).
- **No new string** for a person. **No new test file.**
- **Tests:** `tests/test_os_write.py` 110 (the order between agents, each in process and over the socket), `tests/test_agent_subagents.py` 173 (two children on one file, the refused `write`, Revert of one and Revert All, the words). By the lead: `test_os_write` 110 twice, `test_agent_subagents` 173 four times after the permit fix (one run in eight failed before it), `test_tool_executor` 169, `test_host_search` 22, `test_os_git` 136, `test_os_shell` 29, `test_edit_blocks` 29, `test_agent_loop` 88, all passing; `ruff` and `mypy` clean; the core job's modules load.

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

**Done on 2026-12-18** (`628f1b6`).

- **Built:** `spawn_agent` takes `recipe` and `variables` in place of `task` (`subagents.Agents.recipe`, `_shaped`, `_file`, `_recipe_record`, `_tightened`, `recipes_words`); the run's record's new member `agentRecipes` (`engine/records.py`, `agent/request.py`, `presets.requested`, `AgentKind.check`, `fill`, `refuse`); the child's loop is the recipe's own (`player.RecipeLoop`), and the player's readers of the check and of the last reply read by owner.
- **Exactly one of `task` and `recipe`** is said in the tool's words and held by the call's error, since a host takes no `oneOf` at the top of a tool's schema.
- **Settled in the build, beyond the plan's words:**
  - **A file variable given as a path** is for a New Agent's recipe alone: the spawn's risk carries where the path lies and whether it may hold keys, as a `read` of it does, the prompt reads its full path, and the child reads the file itself, checked again by its own `read`. A Conductor's recipe takes a handle only.
  - **A recipe child's model is fixed at the spawn** from its role orchestrator, as its roles and allowed models narrow the run's.
  - **The limits counted over the run** (Maximum tool calls, the cost budget, agents at once) are never a recipe child's own: the run's stand (`subagents.RUN_LIMITS`). Maximum turns and the rest are tightened, never loosened.
  - **A recipe a session chose that was deleted or made a list of steps since** is left out as the run starts; one the request itself names is refused.
- **Left as they are:** the list of recipes in the parent's prompt is read from the store as each stretch starts, so a recipe edited while the run waits changes the prompt from the next stretch; a recipe's own words for a wrong variable reach the model translated.
- **The words to the model** (`subagents.RECIPES`, the tool's descriptions) are the lead's and the builder's proposals, read by the user at the stop.
- **New string** (one, in the 14 catalogues): "{0} is not the id of a saved prompt recipe, so this run cannot offer it to its sub-agents."
- **CI on `5113a5c`:** one of six jobs failed, on a budget test that assumed the child meets the budget before the parent does; the test now holds the child's spending until the parent waits. The permit fix held in every job.
- **Tests:** `tests/test_agent_subagents.py` holds 209 (among them the test owed from WP-259, which fails with the old wait put back); `test_engine_records` 38. By the lead: `test_agent_subagents` 209 four times, `test_agent_loop` 88, `test_recipe_run` 108, `test_recipe` 72, `test_recipe_agent` 32, `test_agent_session` 28, `test_engine_records` 38, `test_own_calls` 58, `test_i18n` 5, `test_architecture` 23, all passing; `ruff` and `mypy` clean; the core job's modules load. No new test file.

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

**Done on 2026-12-18** (`e90170c`).

- **Built:**
  - **Shared words and states** in `src/run_words.py` (no GTK): `agents(run)`, `agent_state`, `agent_state_words`, `turns_of`, `told`, `agents_words`. Every view reads an agent's state from here.
  - **The timeline** (`src/widgets/timeline.py`, `src/widgets/agent_view.py`): one group for each agent under the call that started it, with its name, a recipe's beside it, its state, its turns and Stop while it works; the later headings of an agent announced again are hidden, so its rows follow the first. The telling and what a child is sent are small notes (`RunWordsRow`). The run's line says "3 sub-agents, 2 working".
  - **The Activity window:** the agents' list under the facts (`AgentsList`), with Stop.
  - **`tureen run`:** a child's lines, and its trace lines, carry its name; `tureen history show`: one heading for each agent.
  - **Search and export:** a hit in a child's reply carries its name; an export puts a child's work under its call; the telling is not searched.
  - **The tool panel:** the group "Sub-agents" (`tool_switches.AgentSwitches`), one switch, and under it the recipes the session's agents may run.
  - **Preferences:** "Agents at once".
- **The approval card, the answering bar, the notification and the command's approver** needed no change: the question's own words name the agent (WP-259). Tests hold it.
- **Corrected by the lead in the review: the default.** The brief said a session made before keeps the tools off, and the first build put the default in the window alone, by storing the tools. A new tab then lost its sub-agents after the first send, every new session was pinned to a fixed list, and the command had none. Now the five are part of the New Agent's default tools wherever nothing names tools and the run's kind offers them (`presets.default_tools(agents=)`, `AgentKind.fill`, `tools/list`): never a Conductor's, a recipe's or a child's. A session that follows the default has them, old or new; one that stored its tools keeps them.
- **States, as built:** Working; Waiting for an answer; Waiting; Ended; Failed; Stopped (a closed one too). Under a run that has ended, an agent left suspended or working reads Stopped.
- **The recipe's tests moved** from `subagents._shaped` to `recipe.unfit_as_subagent`, which the window asks too; a spawn now checks a recipe as a recipe's run alone is checked, with the settings.
- **Corrected here:** a sub-agent announced again is not an item whose id ends `:2`; the reader's item is named by the stretch (`subagent:<stretch>:<agent>`), and the views group by the agent's id.
- **Not built:** the window does not say that a recipe's model is one the run may not use (it says where no model is bound to the role at all); a spawn's error says it.
- **Left as they are:** `agentRecipes` is in the list's order, not the order chosen; an export groups a child's work after its spawn, not by time; a child's task is drawn whole as a note; the run's line stays under a finished run; a session whose stored tools name some of the five shows the group off and keeps what it stored.
- **New strings** (fourteen, in the 14 catalogues): "{0} ended and the agent was told.", "Working", "Ended", "{0} turn" and its plural, "{0} sub-agent, {1} working" and its plural, "Sub-agents", "The agent may start other agents and give them work.", "Recipes sub-agents may run", "A list of steps cannot run as a sub-agent.", "It no longer passes its checks.", "It is for the New Agent, and runs only under a New Agent.", "It needs the tool {0}, which is not on.", "Sent to {0}:", "No model is bound to its role orchestrator."
- **A new test file in `tests/run_core.py`:** `test_subagent_views`. Two more new files: `tests/subagent_log.py` (the scene of three agents, by hand) and `tests/test_subagent_drawn.py` (GUI).
- **An aid outside git:** `tools/capture_subagents.py` writes five captures of these views to `_build/stop-and-look/`; the lead read four of them.
- **Tests, by the lead after the fix round:** `test_subagent_views` 17, `test_subagent_drawn` 13, `test_agent_view` 98, `test_timeline` 34, `test_preferences` 118, `test_agent_subagents` 209, `test_cli_agent` 57, `test_cli_recipe` 55, `test_cli_history` 34, `test_cli_run` 75, `test_activity_window` 19, `test_recipe_view` 35, `test_recipe_run` 108, `test_new_agent` 23, `test_agent_session` 28, `test_agent_loop` 88, `test_mcp_server` 186, `test_own_calls` 58, `test_settings_store` 52, `test_search_reader` 21, `test_history_sidebar` 37, `test_chat_run` 221, `test_i18n` 5, `test_architecture` 23, `test_window_modes` 5, all passing; `ruff` and `mypy` clean; the core job's modules load (124). The builder ran the GUI files delayed too.

---

### Stop and look: sub-agents

After WP-262, native, with a list written by the lead. Scripted first; then, on the user's word, a real model, free or the cheapest:

- a New Agent is asked for a piece of work in three parts and starts children for them;
- one child asks to write, and the card names it;
- one child is stopped from the timeline, and the parent goes on;
- the parent answers early and is given what comes in;
- a run is paused while two children work, the daemon is ended and started, and the run goes on with both (corrected on 2026-12-18: a run that was working when the daemon ended is closed as interrupted, as every run is; only one that waits goes on);
- a recipe is run as a child;
- **the words to the models,** read by the user: when to delegate, and that a child is not alone.

**The list, written by the lead on 2026-12-18.** Native, your own build, your own data. The scripted part is done: every point below is held by a test with a scripted model, and the lead looked at five captures of the views (`_build/stop-and-look/sub-*.png`, made by `tools/capture_subagents.py`). What is left is yours, with a real model, on your word: a local one costs nothing; the cheapest paid one that calls tools well shows more. First: with `.venv` active, build and install; then end the old daemon (close Tureen and everything attached to it, wait 30 seconds; `ps` shows `tureen daemon` with its start time), since a daemon of the same version keeps the old code. No database change in WP-256 to WP-262 (the schema stays 35).

1. **The switch.** Open a new New Agent tab and open Tools: the group "Sub-agents" is on, with its five tools under it. Open a new Conductor tab: it is off. Preferences, Tools: "Agents at once" is 3.
2. **Three parts.** In a New Agent, with a folder granted, ask for a piece of work in three parts that stand by themselves (for example: "Read the three files a.txt, b.txt and c.txt, one sub-agent for each, and tell me what each says"). **You should see:** three groups in the timeline, each under the call that started it, with its name, "Working" and then "Ended", and its turns; the run's line says "3 sub-agents, N working"; the parent's answer comes after them.
3. **A child asks.** Ask for work where a sub-agent must write a file in a folder that asks. **You should see:** one card, "Sub-agent {name}: …", and that agent's group says "Waiting for an answer"; the others say "Waiting". Allow it: each goes on. A notification, if the window is not in front, says the same words.
4. **Stop one.** While a sub-agent works, press Stop on its row. **You should see:** that one "Stopped", the others and the parent going on, and the parent told.
5. **The parent answers early.** Ask for something where the parent can say a first thing at once while its sub-agents still work. **You should see:** the run does not end at that reply; a small note "{name} ended and the agent was told." as each ends; then the parent's last answer.
6. **A pause and a new daemon.** While two sub-agents work, press Pause, wait for the run to say it waits, end the daemon and start it, and press Continue. **You should see:** both go on under their names, each one group, not two.
7. **A recipe as a sub-agent.** Save a prompt recipe with one variable. In a New Agent's Tools, under Sub-agents, switch it on under "Recipes sub-agents may run", and ask the agent to use it. **You should see:** a group headed "{name} · {recipe}". A recipe that cannot run there is grey, with why.
8. **Two agents, one file.** Ask two sub-agents to change the same file. **You should see:** one after the other, never a half-written file; the second told to read the file again where it wrote over it whole. Revert All puts back every change, whoever made it.
9. **The command.** `tureen run` with a New Agent's task that delegates: each sub-agent's line carries its name; `tureen history show` shows the tree, one heading for each agent.
10. **The words to the models,** to read and change as you see fit. They are constants in `src/agent/subagents.py`: `PARENT` (when to delegate, and that the run waits), `CHILD`, `PARENT_FOLDERS` and `CHILD_FOLDERS` (that a child is not alone), `RECIPES`, the three tellings (`ENDED_WORDS`, `FAILED_WORDS`, `STOPPED_WORDS`), the five tools' descriptions, and in `src/tools/os_write.py` and `src/tools/executor.py` the words for a file another agent changed and a call that did not run.

**Decisions the lead made in the build, each yours to reverse:**

- **The five tools are part of the New Agent's default tools.** A New Agent session that follows the default has sub-agents on, one made before this step too, and so has a New Agent run from the command; a session that stored its own tools keeps them. (The brief first said old sessions stay off; it was corrected in the review of WP-262, because the other way pinned every new session to a fixed list of tools.)
- **A spawn on a paid host is asked about** as `generate_text` is, also where the child runs on the parent's own model.
- **The cost budget is not reserved across agents:** requests in flight in other agents can pass it before the run is asked.
- **A question and a pause never go out together:** the pause is dropped.
- **An empty reply to "a sub-agent ended" is nothing to add,** and the parent's earlier answer stands.
- **Failed requests in a row are counted since the agent's last message,** for a run of one agent too.
- **A recipe run as a sub-agent never has its own Maximum tool calls or budget;** the run's stand.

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

**Done on 2026-12-18** (`1a96e35`).

- **Built:** the setting `limits.max_minutes` (a whole number of minutes, 1 or more, none by default; by profile and by session, tightened by a recipe, confirmed on import), shown in Preferences as "Run time limit". `policy.time_limit` and `time_left`; in `src/tools/executor.py`, `Executor.clock`, `worked`, `_worked`, `time_due`, and `_Log.stretches` and `raised_minutes`.
- **Time worked** is the sum over the run's stretches of each one's first event to its last (`run_events.at`, by `stretch_id`), the stretch open now counted to the present. A question ends the stretch, so the wait for an answer is not counted; a wait inside a stretch (a parent waiting for its agents) is work. It is the run's own, never its session's other runs'.
- **Met before any agent's next request** (`request_limit`, after the turn limit, beside the budget) and asked about once as the run's. **A raise gives the setting's minutes of further work from where the run stands** (the setting and how far over, as the budget's raise): corrected in the review, since a request that ran far past the limit would else have been asked about again at once.
- **A parent that waits for its agents** (`wait_for_any`, `wait_agent`) is woken when the time is due, worked out once as the wait begins; with no limit set no log is read.
- **With nobody to ask the run fails in words** ("This run reached its time limit of {0} minutes."), which stops every sub-agent, one whose request hangs too. This is unlike the turns and the budget, which complete with a note. A recipe's run fails in the same words whatever it says of an unattended limit. **Corrected on 2026-12-19:** every time limit nobody raised fails the run, so also where the person answers Finish Here or does not answer in time; `tureen run` then ends with status 4.
- **Nothing is cut in the middle:** a request and a command in flight end by their own limits. So a run of one agent whose request hangs is bounded by its host's limit, not by this one.
- **A sub-agent that meets it with nobody to ask** fails in the same words, and the parent meets it at its next safe point.
- **A recipe run as a sub-agent never brings its own** (`subagents.RUN_LIMITS`).
- **`tureen run --max-minutes N`** lowers it; a number above the command's setting is bad arguments; in the three completion scripts and the manual page, which a test holds by hand.
- **Not added, on purpose:** the MCP Clients page (an outside client's runs make no requests of a model), the per-call check, the session's sum.
- **Eight new strings**, with plural forms: "Run time limit"; "How many minutes a run may work before it stops and asks. Time spent waiting for an answer does not count. Empty means no limit."; "This run has reached its time limit of {0} minutes. Allow {1} more?"; "This run reached its time limit of {0} minutes."; "--max-minutes is a whole number, 1 or more."; "--max-minutes can only lower the time limit, which is {0} minutes for a command."; "Stop the run after N minutes of work, at most the setting limits.max_minutes"; "carry on, the time limit raised by {0} minutes". **No new test file.**
- **Tests:** by the builder and again by the lead: `test_tool_policy` 9, `test_tool_executor` 171, `test_agent_loop` 96, `test_agent_subagents` 217, `test_settings_store` 52, `test_cli_agent` 59, `test_cli_approval` 56, `test_i18n` 5, `test_recipe` 73, `test_settings_import` 76, `test_preferences` 118, `test_cli_complete` 36, `test_recipe_run` 108, `test_recipe_agent` 32, `test_architecture` 23, `test_import_confirm` 11, all passing; `ruff` and `mypy` clean; the core job's modules load (124). The wake and the raise were each proved by breaking.

---

### WP-264. A project's instructions file

**Builds.**

- **The file is `AGENTS.md`, at the top of the working folder** (**proposed:** that name and place alone, to begin with).
- **A switch on the folder's grant** (decision 31): a column of `agent_folders`, version 36 of the schema (**proposed**; it was 35 until WP-253 took that number for `artifacts.pages` on 2026-12-17), holding not asked, yes or no. The first New Agent's run in a folder that has the file asks whether to read it, and the answer is kept. It is changed in Preferences, on the Folders page.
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

**Done on 2026-12-18** (`41f3b4c`).

- **Built:** `src/agent/instructions.py` (new, headless): `read`, `decide`, `question`, `answered`, `kept`, `block`. The file is `AGENTS.md` at the top of the working folder, at most 32 KiB, cut at a character's boundary.
- **Read as the `read` tool would read it unasked, or not at all:** a regular file whose real path is inside the working folder, opened through the tools' own checked open. A link that leads out of the folder, a folder of that name, a guarded name, an empty file: not read and not asked about.
- **Schema 36:** `agent_folders.instructions TEXT NOT NULL DEFAULT 'ask' CHECK(instructions IN ('ask', 'yes', 'no'))`, by `migrate_folder_instructions`; every folder kept before is at `ask`. The folder's record has `instructions`; `folders/update` takes it and `folders/add` does not. **A settings file does not carry it,** so an imported folder starts at `ask`.
- **Decided once, by the run's first agent, before the run's first request:** the grant's `yes` reads, `no` does not; at `ask`, or in a folder granted for the run alone, a `tureen:question` with two options ("Read It", "Do Not Read It") ends the stretch where somebody can answer (a window, or the terminal of `tureen run`), and with nobody to ask the file is not read. A file the agent writes in the run is never read into it.
- **The answer is kept on the grant that holds the working folder,** which may be a folder above it: the question then says "The answer is kept for the granted folder {0} and every folder in it" (corrected in the review: it first said "this folder" there). For a run's own grant nothing is kept. No rule is written for the answer.
- **Read, it is one `CUSTOM` event** of the run's own, `tureen:instructions`, with the text; every request of the run, a later stretch's, a new daemon's, a sub-agent's and a recipe run as one, sends the text from the log, after the folder's rules and before the person's own instructions. A recipe's run for the New Agent asks and reads the same; a Conductor's never looks.
- **It is text and nothing else:** a test holds that a file telling the model to use a tool the session has off changes nothing: the policy refuses the call.
- **Shown:** a note at the head of the run in the timeline, a line in `tureen run` and `tureen history show`, each with the size and never the text. Preferences, the folder's page: a choice "Project Instructions" of Ask, Read and Do Not Read.
- **The words to the model** (the lead's proposals, for the user to read at the stop): `instructions.PROJECT`, `PROJECT_BEGINS`, `PROJECT_ENDS`, `PROJECT_CUT`.
- **Where the plan did not fit:** there is no `tureen folders` command to list or set a folder's switches (`src/cli/folders.py` holds only the options of a run), so the terminal has the run's question alone. Who is asked is anyone who can answer the run (`can_ask`), the terminal included, which `tools.starting`'s own rule leaves out.
- **Fourteen new strings:** the two notes, the question and its two endings, "Read It", "Do Not Read It", "yes, read it", "no, do not read it", "Project Instructions", "Whether a New Agent run in this folder reads its AGENTS.md file.", "Ask", "Read", "Do Not Read". **A new test file, `tests/test_project_instructions.py`, added to `tests/run_core.py`.**
- **Tests:** `tests/test_project_instructions.py` 23. By the lead: that, `test_agent_folders` 28, `test_agent_folders_page` 30 and `test_os_cards` 39 (each also delayed), `test_agent_subagents` 219, `test_agent_loop` 96, `test_upgrade` 25, `test_upgrade_warning` 6, `test_settings_store` 52, `test_settings_file` 20, `test_step9_documentation` 22, `test_architecture` 23, `test_i18n` 5, `test_cli_history` 34, `test_cli_approval` 56, `test_cli_agent` 59, `test_new_agent` 23, `test_engine` 262, `test_recipe_agent` 32, `test_storage` 6, `test_run_schema` 8, `test_window_modes` 5, `test_search_provider` 23, `test_timeline` 34, all passing; `ruff` and `mypy` clean; the core job's modules load (125).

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

**Done on 2026-12-18** (`2024b78`).

- **Built:** `src/agent/plan.py` (new, headless): the tool `update_plan` ("Keep a Plan"), its input `{plan: [{step, status}], explanation?}` with the statuses `pending`, `in_progress` and `completed`, at most 50 steps of 500 characters and an explanation of 1,000; a plan that does not fit is the call's error in words. Its result to the model is "Plan updated."
- **Placed as the five of sub-agents are:** a placeholder under the source `agents`, the live tool put in its place for the run's first agent and for each sub-agent. A sub-agent has it whenever the run has it on, and keeps a plan of its own. A recipe's run never has it; an outside client is never offered it.
- **Written as an activity of the type `plan`** with its agent's owner: the id `plan` for the first agent, `plan-{sub-agent's id}` for a child, each plan in place of the one before; its content `{steps, explanation?, callId}`.
- **Never asked about, and not counted:** a new mark on a tool, `Tool.unasked`, which the policy lets through after the deny rules and before the limits (`policy.BY_OWN`); the executor does not count such a call toward Maximum tool calls, does not hold it among the run's calls, and runs it while a limit is asked about. A deny rule and a tool switched off still refuse it. For the stuck check it is a call as any.
- **A summary keeps the plan:** the newest plan of that agent at or before the summary's range is kept in the summary's value (`plan`), and the note gives it after the closing words as compact JSON, under "Your plan as you last wrote it with update_plan, before this summary:". A summary of a summary carries it forward. The note's bytes do not change once sent. **Not carried:** a plan of an earlier run of the session that no summary had kept.
- **On for both presets:** `Preset.own` names the loop's own tools a preset has on (the Conductor's the plan, the New Agent's the plan and the five); a session that follows the default has it, one made before too; a session that stored its tools keeps them. The session's tool panel has one switch, "Plan", above the Sub-agents group.
- **Shown:** the timeline draws one row for an agent's plan, after the person's message for the first agent and inside its group after its task for a sub-agent: "Plan", "{0} of {1} done", the explanation, and a line a step with a mark (said as "Done", "In progress" or "Pending" to a reader of the screen); the calls stay ordinary rows. `tureen run` prints "Plan:" and the whole list when the steps change, else the lines whose status changed. `tureen history show` and the export give each agent's plan as it last stood, once.
- **Left as they are:** the list in the tool panel that holds the Plan switch is still labelled "Sub-agents" for a reader of the screen; an unknown status is refused by the schema's own words, not the tool's.
- **The words to the model** (the lead's proposals, for the user at the stop): `plan.DESCRIPTION`, `plan.UPDATED`, the bounds' errors, `summary.PLAN`.
- **Seven new strings:** "Keep a Plan", "Plan", "The agent keeps a list of steps and marks them as it works.", "{0} of {1} done", "In progress", "Pending", "Plan:". **A new test file, `tests/test_agent_plan.py`, added to `tests/run_core.py`.**
- **Tests:** `tests/test_agent_plan.py` 18. By the lead, 35 files, all passing: that, `test_subagent_drawn` 15 and `test_agent_view` 99 (each also delayed), `test_timeline` 34, `test_recipe_view` 35, `test_window_modes` 5, `test_architecture` 23, `test_i18n` 5, `test_tool_policy` 9, `test_tool_executor` 171, `test_agent_subagents` 219, `test_agent_loop` 96, `test_agent_summary` 76, `test_agent_stuck` 46, `test_mcp_server` 186, `test_own_calls` 58, `test_agent_session` 28, `test_new_agent` 23, `test_cli_agent` 59, `test_cli_recipe` 55, `test_cli_history` 34, `test_cli_run` 75, `test_export_files` 2, `test_engine` 262, `test_reader` 55, `test_subagent_views` 17, `test_recipe_run` 108, `test_recipe_agent` 32, the three documentation tests, `test_preferences` 118, `test_project_instructions` 23, `test_chat_run` 221, `test_activity_window` 19; `ruff` and `mypy` clean; the core job's modules load (126).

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

**Done on 2026-12-19** (`b27a273`).

- **Settled before code, by the lead, each the user's to reverse:**
  1. **Input sent to a running command is asked about every time,** once or no, and never writes a rule nor is covered by one; only where the command is contained with its network off does it run as a contained command does (it can do no more there).
  2. **Pipes, no pseudo-terminal.** A command's input stays empty unless its `shell` call has `stdin: true`.
  3. **Natively nothing new holds an uncontained command's children.** Only the one process is ended; what may remain is said, as before.
- **Built:** a `shell` command still running at its call's limit, **in a run that has the tool `command` on**, is handed back: a handle (`c1`, `c2`… of the run, never given twice, also after a new daemon), its output so far, and words that say it runs on, how it is waited for and when it is ended. The folder's turn is given at the hand-back; the look at the repositories is made then and again at the end.
- **The tool `command`** ("Running Commands", source `os`, offered wherever `shell` is and on by default for a New Agent): `{handle, action: wait|read|send|stop, seconds, input, close}`. `wait`, `read` and `stop` are never asked about (a new mark, `Risk.unasked`, let through after the deny rules and the limits: `policy.BY_RUNNING`) and are counted, except a wait that only waited. `send` takes at most 64 KiB and gives up after 5 seconds, saying how much went.
- **Bounds:** at most 4 of a run kept at once (`running.MOST_RUNNING`; a further one is ended at its limit and the result names those that run); each lives at most `agent.command_seconds_max` from its start, enforced by its own watching thread; the endings of 4 that ended with nobody asking are held, the oldest forgotten.
- **Ended:** when its agent's end is written (ended, failed, stopped or closed, at work or at rest), when its run ends however it ends (which only asks, and never waits), at the daemon's orderly close (which waits up to 10 seconds, also for those asked just before, and keeps nothing after), each by its one process id through `reaper.end`. A run that waits for an answer keeps its commands, and so does a sub-agent that rests.
- **The ending is reported once,** by the call that finds it, with the whole output kept as a file; then the handle is gone. A call that was stopped as it waited spends no report. Another agent's handle is refused in words.
- **Every command is started on a thread of the runner's own** that lives as long as the command: bubblewrap's `--die-with-parent` follows the thread that started it (shown on the host: a contained command was killed when its starting thread ended), so a contained command handed back outlives its call's thread.
- **As before:** a run without `command`, a typed call, a recipe's check, and the git tool end a command at its limit. A start that fails in any way gives the folder's turn back.
- **Where the plan did not fit:** the brief's "never asked" could not use WP-265's `Tool.unasked` (it is the whole tool's and passes the limits): a mark on the risk was added, which passes neither. A recipe's check would have been kept in a run with `command`: the executor gives a check no commands. A test process starts many runtimes, so the close's "nothing is kept after" is lifted as a runtime starts (`running.opened`).
- **Not proved:** `stdin` and keeping in the Flatpak's own form and on the host are tested against the faked bus alone. `--die-with-parent` is shown natively; inside `flatpak build` that test is skipped.
- **For the documentation (WP-267), the builder's sentence:** "If Tureen's daemon is killed rather than closed, a command kept running that is not contained, and any program it started, go on until they end by themselves; a contained one ends with the daemon; in the Flatpak, a command run on the host ends when the daemon's connection goes, and one in the Flatpak's own sandbox runs on until it ends by itself."
- **The words to the model** (the lead's and the builder's proposals, for the user at the stop): `shell`'s description and `stdin`'s, `command`'s description, the hand-back's words in `runner.py`, `running.GONE`, `OTHERS`, `CLOSING`, `loop.KEPT`.
- **Eight new strings:** "Running Commands", the two sentences of the input's card (in a sandbox; not contained), "Input: {0}", "Input ({0} byte in all, its beginning shown): {1}" with its plural, "Its input is closed after this.", "Nothing is sent: its input is closed.", "Still running when the call returned." **A new test file, `tests/test_running_commands.py`, added to `tests/run_core.py`.**
- **Fixed after CI on 2026-12-19** (`ec5764b`): CI failed in three tests the lead had not run. The window's process loaded the command runner and the reaper through the new holder (`test_window_imports`, two tests): the refusal's class `Unkept` is now the holder's own, the holder imports nothing of the runner, and the loop asks for the runner where a run works. Two lists kept by hand gained `command` and `src.tools.running` (`test_os_read`, `test_window_imports`).
- **Review:** a fresh reviewer found two defects that had to be fixed (the close did not wait for a command asked to end just before it; a sub-agent stopped or closed at rest kept its commands) and twelve smaller points; all were fixed in one round, the two proved by breaking.
- **Tests:** `tests/test_running_commands.py` 30 (one skipped where bubblewrap cannot start), run three times; by the lead, 27 files, all passing: that, `test_agent_subagents` 229, `test_runtime` 12, `test_runner` 36, `test_os_shell` 29, `test_portal` 33, `test_flatpak_host` 42, `test_architecture` 23, `test_new_agent` 23, `test_tool_executor` 171, `test_command_policy` 11, `test_tool_policy` 9, `test_agent_loop` 96, `test_recipe_agent` 32, `test_os_git` 136, `test_daemon` 63, `test_i18n` 5, `test_os_cards` 39, `test_cli_run` 75, `test_mcp_server` 186, `test_cli_approval` 56, `test_os_steps` 16, `test_tools` 10, two documentation tests; `ruff` and `mypy` clean; the core job's modules load (127). By the builder on the host with real bubblewrap: the contained test and `test_contain_real`, 44. **Nothing was left running** (one look at the process list after the lead's run).

---

### WP-267. Documentation of the third part

**Builds.** `documentation/agents.md` (sub-agents, the plan, the time limit, and its "Not built yet"), `os-agent.md` (the instructions file, commands that keep running, agents in one folder, and its "Not built yet"), `recipes.md` (a recipe as a sub-agent), `command-line.md`, `tool-calling.md`. That agents on one local model take turns. That a project's instructions are another's words.

**Touches.** `documentation/`. No source.

**Done when.** The link check is clean.

**Done on 2026-12-19** (`4327fdf`). No source changed.

- **`documentation/agents.md`:** a section "Sub-agents" (the five tools, what one begins with, the switch and Agents at once, the timeline, questions, how the run ends, which limits are the run's, that agents on one local model take turns), a section "The plan", a subsection "Run time limit", the two limits in the table, and its "Not built yet" (a limit for one sub-agent, sub-agents of a sub-agent, writing to one yourself, a sub-agent as a session of its own, a plan you approve first).
- **`documentation/os-agent.md`:** sections "The project's instructions file" (with "A project's instructions are another's words"), "Commands that keep running" (with what a killed daemon leaves) and "Agents in one folder"; its "Not built yet" (a terminal you type into and a pseudo-terminal; other names and places for the instructions file).
- **`documentation/recipes.md`:** a section "A recipe as a sub-agent"; Run time limit among a recipe's limits.
- **`documentation/command-line.md`:** `--max-minutes`; the lines of a sub-agent, a plan and the instructions file; the keys of the new questions; `history show`'s headings.
- **`documentation/tool-calling.md`:** "Tools an agent's run keeps to itself". **`documentation/README.md`:** the index's lines.
- **Said with care:** that a local server answers one request at a time is not in the source (Tureen holds no request back), so the page says such a server "usually answers one request at a time". `command` is described below the OS tools' table, not in it: a test holds that table to the eight tools.
- **Found by the builder:** WP-263's Done block was too narrow about when the time limit fails the run; corrected above.
- **Tests, by the lead:** `test_step9_documentation` 22 (the link check), `test_os_agent_documentation` 7, `test_desktop_documentation` 11, `test_mcp_documentation` 5, `test_mcp_client_documentation` 2, all passing.

---

### Stop and look: the last

After WP-267, native, on the user's word:

- a folder with an `AGENTS.md` is asked about once, and the run's head says it was read;
- a run keeps a plan, and a child its own;
- a build that outlasts its limit is handed back, waited for, and stopped;
- a run reaches its time limit;
- the documentation's pages, read by the user.

**The list, written by the lead on 2026-12-19.** Native, your own build, your own data. Every point is held by a test with a scripted model; no real model was called for the third part. A real model, free or the cheapest, is yours to choose here.

1. **First, the build.** With `.venv` active, build and install as you do; then end the old daemon (the version is the same, so a new one does not take over by itself) and start Tureen. The store moves to schema 36 (a backup `pre-v36-…` is written).
2. **The instructions file.** Put an `AGENTS.md` at the top of a granted folder and start a New Agent run there. **You should see:** one question, "… has a file AGENTS.md, instructions its project wrote for agents. Read it into this run?", with "Read It" and "Do Not Read It". Answer Read It: the run's head says "Read the project's instructions, AGENTS.md (…)." and never its text. Start a second run there: no question. In Preferences, Folders, the folder's "Project Instructions" says Read; set it to Ask and the next run asks again. In a folder inside a granted folder the question says the answer is kept for the granted folder.
3. **The plan.** Ask a New Agent for work of several steps, with sub-agents. **You should see:** one row "Plan" after your message, "{n} of {m} done", drawn again in place as it changes, never a card for it; a sub-agent's own plan inside its group. In the session's Tools, "Plan" is one switch above "Sub-agents". A Conductor tab has it too.
4. **A command that keeps running.** In Preferences set "Time for a command (seconds)" low (say 5) and ask a New Agent to run something that takes longer (`sleep 20; echo done`, or a real build). **You should see:** the step says "Still running when the call returned.", the agent waits for it with the tool "Running Commands" and reports its ending; ask it to stop one and it is stopped. Ask it to start a program that reads its input (`stdin`) and to send it a line: where commands are not contained, a card asks every time, with Allow Once and No alone. End the run while one runs: it is ended (look with `ps`).
5. **The time limit.** Set "Run time limit" to 1 minute and give a task that takes longer. **You should see:** the question "This run has reached its time limit of 1 minute. Allow 1 more?"; Allow More goes on for a minute of work; Finish Here fails the run in words. `tureen run --max-minutes 1` with nobody to answer ends with status 4.
6. **The command.** `tureen run --folder` in a folder with an `AGENTS.md`: the question on the terminal, y or n. The plan printed under "Plan:" with `[x]`, `[>]`, `[ ]`. `tureen history show`: each agent's plan as it last stood.
7. **The pages,** to read: `documentation/agents.md` (Sub-agents, The plan, Run time limit), `os-agent.md` (The project's instructions file, Commands that keep running, Agents in one folder), `recipes.md` (A recipe as a sub-agent), `command-line.md`, `tool-calling.md`.
8. **The words to the models,** to read and change as you see fit: `PROJECT`, `PROJECT_BEGINS`, `PROJECT_ENDS`, `PROJECT_CUT` in `src/agent/instructions.py`; `DESCRIPTION` and `UPDATED` in `src/agent/plan.py`, `PLAN` in `src/agent/summary.py`; `shell`'s and `command`'s descriptions in `src/tools/os_shell.py`, the hand-back's words in `src/tools/runner.py`, `GONE`, `OTHERS` and `CLOSING` in `src/tools/running.py`, `KEPT` in `src/agent/loop.py`.

**Decisions the lead made in the build, each yours to reverse:**

- **The time limit (WP-263):** a run nobody allows more fails at it, in words, unlike turns and the budget, which complete with a note; Allow More gives the setting's minutes of further work from where the run stands; nothing is cut in the middle, so a request or a command under way can pass it.
- **The instructions file (WP-264):** the answer is kept on the grant that holds the working folder, a folder above it too, and covers every folder in it; it is left out of a settings file; there is no `tureen folders` command to set it; with nobody to ask it is not read.
- **The plan (WP-265):** on by default for both presets, a Conductor's too, and for a session made before that follows the default; a call of it is never asked about, not counted, and runs past a limit; a summary carries only the plan of its own run.
- **Commands that keep running (WP-266):** the three points settled before code (input asked about every time unless contained with the network off; pipes, no pseudo-terminal; nothing new holds an uncontained command's children); at most 4 of a run at once; handed back only where the run has the tool `command`, which is on by default for a New Agent, a session made before too.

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
| 29 | How one agent's question stops the rest; how the loop's own tools reach the run; input to a running command, pipes or a pseudo-terminal. | Each settled before code, at [WP-259](#wp-259-approvals-questions-and-limits-over-a-runs-agents), [WP-257](#wp-257-a-sub-agent-in-a-run) and [WP-266](#wp-266-commands-that-keep-running). **All three settled by 2026-12-18;** WP-266's: pipes, no pseudo-terminal, input asked about every time. |
| 30 | Other names for a project's instructions file, files deeper in a folder, and one of the person's own for every project. A plan the person approves before work begins. | Later, if wanted. |
| 31 | The names, numbers and words marked **proposed** in the third part: the five tools, `limits.agents_at_once` and 3, `limits.max_minutes`, `update_plan`, `command`, the 32 KiB, a child's turns, the words to the models. | The lead's at each package's start; the words are the user's at the stops. |
| 32 | On Anthropic a thinking block is also bound to the system prompt and the tool list (measured, WP-242). A person who turns a tool on or off in a chat, or changes the instructions, loses the model's reasoning from that point with `drop_block`, and without it the request fails. | **Decided by the user on 2026-12-13, as the lead proposed:** `drop_block` always, and no attempt to hold the system prompt or the tools still. A drop is known from the reply's `input_transformations`. |
| 33 | On Google a call of the open turn needs its thought. WP-243's rule "left out after a summary" would take a thought from a call that is kept. | **Decided by the user on 2026-12-13, as the lead proposed:** a carried part is kept or dropped with its reply, by a rule each host type gives (Anthropic: nothing from before a summary; Gemini: what came with a kept reply). For a call with no thought at all the Gemini provider sends the fixed word, and writes the call as text if that is refused one day. |
| 34 | Each of the loop's four marks has its own "once": reasoning alone, an empty reply, a cut call and a reply cut as it reasoned (found by WP-241's reviewer, 2026-12-13). A model that alternates between them is never failed by them, and runs to Maximum turns, each reply up to the cap. It was so for the first three before this step, and WP-241 was built as a cut call is, by its plan. | The user's, at the stop after WP-241, if wanted: one count for every reply that said nothing, so that a second in a row of any kind fails the run. |
| 35 | A host that hides its reasoning gives a reply cut as it thought with no reasoning text at all, which is "nothing at all, cut" and not WP-241's case: the OpenAI platform before a summary came, and an Anthropic or a Gemini host the same (measured in WP-242: a thinking block and a thought step come with a summary where one was written, and may be empty). | [WP-244](#wp-244-the-anthropic-host-type) and [WP-246](#wp-246-the-gemini-host-type-chat): each provider says that the model reasoned where a cut reply has no reasoning text (its thinking tokens are counted in the usage), so that the rule holds there; settled at WP-244's start. OpenAI's is looked at in [WP-250](#wp-250-openais-reasoning-carried). **Settled for Anthropic at WP-244 (2026-12-13):** the count of thinking tokens is read where there is no thinking text. |
| 36 | A comparison's column that fails, for this or any cause, before it wrote text keeps no figures of its own (`doneReason`, tokens, time): they are in the run's usage alone (WP-241's reviewer). | Later, if wanted. |
| 37 | What Tureen changes in a history beside its notes, found at WP-243's design (2026-12-13): a chat joins a note to a user's message that comes to stand beside it later, so a message's boundary moves; the words of a cancelled round are translated, so they change with the daemon's language; and **a turn's knowledge passages are on its message in its own run only,** so the next turn sends that message without them. On an Anthropic host each is a change before a thinking block: with `drop_block` it costs the reasoning before it and fails nothing, and it also ends what a prompt cache could read. | [WP-251](#wp-251-prompt-caching-for-every-host-that-takes-it), which measures what each costs a cache; the user's then, if it shows. **Not WP-244** (decided by the lead at its review, 2026-12-13): a note is only ever joined at the tail of the history, after every block, so the joining costs no reasoning, and stopping it for one type needs a flag and a change outside `src/providers/`. **Measured by WP-251, 2026-12-17** (`experiments/wp242/results.md`, the part added to "OpenRouter and Vercel: cache markers"): in a chat of three turns with about 1,800 tokens of passages a turn, on Claude Haiku 5.5, each later turn read the system prompt alone from the cache and wrote the rest again; with the passages left on their messages each turn read all that came before. So **a chat that uses a knowledge collection on a Claude model, on any of the three types that mark, never reads its history from the cache and pays a quarter more on it each turn than with no marker.** An agent's run is not touched (its passages come by a tool). Also found at WP-251's review: `src/knowledge.py:285` joins the instructions for images to the system prompt only on a turn whose hits have images, which changes the system prompt between such turns. **The user's, at the stop after WP-255:** leave it; keep a turn's passages on its message in later turns (more tokens each turn, read from the cache at a tenth); or send no marker at the end of the history on a request with no tools. |
| 38 | `tureen run --json` and `tureen chat --json` print every event of the run as it is, so a reply's carried part is printed with its value (WP-243's review, 2026-12-13). The page says such a part is never shown or exported; the lead left it, since `--json` is the protocol's own events for a script and a gap would look like a lost event, and the value is the person's own and of no use outside the account that made it. | The user's, at the stop after [WP-246](#stop-and-look-the-two-hosts): leave it and say so in the documentation ([WP-255](#wp-255-documentation)), or leave the value out there. |
| 39 | A host whose key is changed in place keeps its id, so the old account's parts are sent to the new one (WP-243's review). | [WP-244](#wp-244-the-anthropic-host-type): a request refused for what it carried is sent once more without any. The same for [WP-246](#wp-246-the-gemini-host-type-chat) and [WP-250](#wp-250-openais-reasoning-carried) if their hosts refuse such a part. |

## Related

- [Development plan](README.md), [step 9](step-9.md), [step 4](step-4.md), [agent brief](agent-brief.md), [lead prompt](lead-prompt.md), [source map](source-map.md), [baseline](baseline.md).
- [The user's page for WP-240 and WP-241](../max-completion-tokens-prompt.md).
- For sub-agents: [Conductor](../conductor.md), [the OS agent](../os-agent-computer-tools-use.md), [step 6](step-6.md), [step 7](step-7.md), [the references](../references.md), [the protocol's decision](../decisions/engine-interface-and-protocol.md).
- For the host types: [the OpenAI host type](../../openai-provider.md), [multiple providers](../../multiple-providers.md), [image generation](../../image-generation.md), [multi-modal embeddings](../../multi-modal-embeddings.md), [the decision interaction type](../../decision-interaction-type.md), [System One](../../typesafe-ai-system-one.md), [storage schema](../storage-schema.md), [MCP: a library or own code](../decisions/mcp-sdk-or-own-code.md), [the protocol's decision](../decisions/engine-interface-and-protocol.md).
- [Conductor](../conductor.md), [engine protocol](../engine-protocol.md), [architecture](../architecture.md), [settings storage](../decisions/settings-storage.md), [settings inventory](../settings-inventory.md).
