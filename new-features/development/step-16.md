# Step 16: more of each company's API, signing in to MCP servers, and an agent's run as a tool

Written on 2026-12-24. This page cuts step 16 of the [development plan](README.md) into packages: WP-345 to WP-356, and WP-357 to WP-360, added the same day from rows D1 and B10 ([below](#two-more-mcp)). The user asked for it that day, from row E10 of the [package proposals](package-proposals.md): "What is left to take advantage of for each company's API?" Four sub-agents of the lead's read the companies' pages, the lead compared them with the source, and the user [chose from the list](#decided-on-2026-12-24). **Nothing is built.** It is built after steps 14 and 15, at the user's word.

| Part | What it holds |
| --- | --- |
| [What step 16 is](#what-step-16-is) | The step, in a few lines |
| [What the source has today](#what-the-source-has-today) | What the packages build on |
| [What the companies' pages say](#what-the-companies-pages-say) | Each parameter, its price and its limits |
| [Decided on 2026-12-24](#decided-on-2026-12-24) | What the user took and left |
| [Proposed by the lead and not asked](#proposed-by-the-lead-and-not-asked) | Defaults the user has not decided |
| [Two more: MCP](#two-more-mcp) | Rows D1 and B10: what is known, and what the user decided |
| [The packages](#the-packages) | WP-345 to WP-360 |
| [Stop and look](#stop-and-look) | What the user tries at the end |
| [Left out of this step](#left-out-of-this-step) | What was weighed and is not built |

---

## What step 16 is

- **OpenAI:** a faster tier, how long replies are, and an exact count of a request's tokens.
- **Anthropic:** a cache kept for an hour, citations into a person's own documents, and fast mode.
- **OpenRouter and the Vercel AI Gateway:** who may see a request, what it may cost, which model steps in, and what is left on the account.
- **LM Studio:** models loaded and unloaded from Tureen, at a context size the person gives.
- **Nothing that costs more is on unless the person switches it on.**
- **No new company receives anything,** but for a fallback model the person names.

## What the source has today

Read by the lead on 2026-12-24, on `step-14` at `160219b`, with WP-323 under way in the working tree.

- **A switch of a host's own** has a pattern: `hosts.refusal_fallback` ([WP-245](step-10.md#wp-245-anthropics-refusals)), a column, a row in the host editor for the types that can, and the engine's host calls.
- **A reply another model answered** is told by `answered_by`, from the same package, and nothing of it is carried back.
- **A setting for one model on one host** has the table `model_settings`, which [WP-323](step-14.md#wp-323-a-context-size-the-person-gives) uses for `context_size`.
- **OpenRouter's `provider` object** is sent with `require_parameters` alone, in `request_body` and in `generate_image` (`src/providers/openrouter.py`). Vercel is sent no `providerOptions`.
- **Anthropic's cache markers** are `CACHED = {'type': 'ephemeral'}`, five minutes (`src/providers/anthropic.py`).
- **Loaded models and unloading** are there for Ollama: `Capabilities.running_models`, `models/unload` and the Model Manager's view. LM Studio's type has `show_model` alone, which reads the loaded instance's context.
- **Costs:** gateways report them. OpenAI and Anthropic do not, so a cost budget counts nothing there (decision 21 of step 10).

**Faults found on the way,** in `src/providers/openai_platform.py`:

- `gpt-6.3-astra` is in `LIMITS` and not in `MODELS`, so it is offered the efforts of an unknown model, without Max.
- A message's `phase` is not kept or sent back. OpenAI: "Missing or dropped `phase` can cause preambles to be treated as final answers", said of GPT-5.4 and GPT-5.5.
- Tokens written to the cache (`cache_write_tokens`) are not read by `counts`, so a reply's figures leave them out.

## What the companies' pages say

Read on 2026-12-24. **To be read again at each package's start.** A line marked † comes from a sub-agent's report and was not read again by the lead.

**OpenAI**

- **Fast** ([the guide](https://developers.openai.com/api/docs/guides/fast-mode)): `service_tier: "fast"`, once called priority. The response's `service_tier` says what served it, and a request may be downgraded to standard and charged so. Not every model has it. Twice the standard price on the models listed.† `ultrafast` is on `gpt-6.2-sol` alone, at three times.†
- **Verbosity** ([the checklist](https://developers.openai.com/api/docs/guides/deployment-checklist)): `text.verbosity`, `low`, `medium` or `high`. No page read lists its models.
- **Counting** ([the guide](https://developers.openai.com/api/docs/guides/token-counting)): `POST /v1/responses/input_tokens`, the same input as a request but no `max_output_tokens`; "the exact count the model will receive", images, files and tools among it. Price and keeping are not stated.
- **Shutdowns**†: `gpt-4o` and `gpt-4.1` with their minis on 14 January 2027; `gpt-image-2` on 10 February; `gpt-5.1`, `gpt-5.4-nano` and `gpt-5.3-codex` on 1 April.

**Anthropic**

- **An hour's cache** ([the page](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)): `"ttl": "1h"` on a marker. Writing costs 2 times the input's price, where five minutes cost 1.25;† reading costs the same. An hour's marker must come before any of five minutes.
- **Citations** ([the page](https://platform.claude.com/docs/en/build-with-claude/citations)): `citations: {"enabled": true}` on a document, with page numbers for a PDF and character places for text. Refused with a JSON schema. The quoted text is not billed as output. Pictures in a PDF cannot be cited.
- **Search results** ([the page](https://platform.claude.com/docs/en/build-with-claude/search-results)): `search_result` blocks with a source and a title, text alone, cited the same way. In a user's message or a tool's result.
- **Fast mode** ([the page](https://platform.claude.com/docs/en/build-with-claude/fast-mode)): `speed: "fast"`, up to 2.5 times the output speed, at twice the price.† On the Claude API: Fable 5.2 and Opus 5.5, and Opus 5 in preview. **Not Opus 5.6,** which has it on Google Cloud alone. A limit of its own, answered with a 429; `usage.speed` says what served.

**OpenRouter**

- **Privacy** ([the page](https://openrouter.ai/docs/guides/routing/provider-selection)): `provider.zdr: true` and `provider.data_collection: "deny"`. Zero retention still allows "Safety Retention" endpoints, which may keep a request to prevent abuse, unless the account is set to **ZDR only**.
- **A ceiling:** `provider.max_price`, by the million tokens. It "prevents your request from running" where no provider is within it. It caps the rate and not the total.
- **Fallbacks** ([the page](https://openrouter.ai/docs/guides/routing/model-fallbacks)): `models`, in order. Any error may bring the next, a request too long among them. Priced as the model that answered, which the reply names. A free model followed by a paid one may so cost.
- **Balance** ([the page](https://openrouter.ai/docs/api_reference/limits)): `GET /api/v1/key` works with any key, and gives what the key has spent and what is left of **its own** limit. The account's balance, `GET /api/v1/credits`, takes a management key or an owner's.

**Vercel AI Gateway,** all in `providerOptions.gateway`

- **Privacy:** [`zeroDataRetention: true`](https://vercel.com/docs/ai-gateway/security-and-compliance/zdr), which needs a paid plan, bought credits or a Token Pass, and is refused with a 403 in words that say so; [`disallowPromptTraining: true`](https://vercel.com/docs/ai-gateway/security-and-compliance/disallow-prompt-training), on any plan.
- **Region** ([the page](https://vercel.com/docs/ai-gateway/security-and-compliance/regional-inference)): `inferenceRegion: {scope: "zone", geoRegion}`; the United States, the European Union, Australia and Japan are listed. It says where the model runs, and **not** where the gateway receives the request.
- **Fallbacks** ([the page](https://vercel.com/docs/ai-gateway/models-and-providers/model-fallbacks)): `models`, tried in order.
- **Balance** ([the page](https://vercel.com/docs/ai-gateway/sdks-and-apis/rest-api)): `GET /v1/credits`, the balance and what was spent.

**LM Studio** ([load](https://lmstudio.ai/docs/developer/rest/load), [unload](https://lmstudio.ai/docs/developer/rest/unload)): `POST /api/v1/models/load` with `model`, `context_length` and `echo_load_config`, which answers once loaded, with an `instance_id`; `POST /api/v1/models/unload` with that id.

**Corrected on 2026-12-26,** from the pages read again that day and from [WP-346's measurements](../experiments/wp346/results.md):

- **OpenAI, fast:** no model asked refused `fast`; one with no fast tier (`gpt-5.4-nano`, `chat-latest`, `gpt-5.2-pro`, `gpt-5.4-pro`, `gpt-5.5-pro`) answers at the standard tier and says `service_tier: "default"`. The reply says `priority` on the models to `gpt-5.6` and `fast` on `gpt-6` and later.
- **OpenAI, verbosity:** taken from `gpt-5` on; `gpt-4o`, `gpt-4.1`, their smaller ones and `chat-latest` take only `medium` and refuse the others with 400.
- **OpenAI, gone:** `gpt-5`, `gpt-5-mini`, `gpt-5-nano`, `gpt-5-pro` and `gpt-4.1-nano` answer 404 as deprecated, and the list of that day no longer names them; their rows stay in the table for old sessions.
- **OpenAI, counting:** exact for text, tools and images, a quarter to half a second, free.
- **OpenAI, shutdowns:** the model list itself gives a `shutdown_date` for every model, so no date is kept in the source.
- **Anthropic, fast:** `claude-mythos-5-2` has it too (limited availability). Over its limit the answer is "a `429` or `529` error". Each speed has its own cache.
- **Anthropic, the hour:** a five-minute entry is read by an hour's marker and stays five minutes.
- **OpenRouter:** `models` holds at most three, and a name that does not exist is refused, not fallen back from. `max_price` is `{prompt, completion}`, numbers or strings. `GET /api/v1/credits` answered with an ordinary key of a single person's account; the page asks a management key of an organisation's.
- **Vercel:** no provider for zero retention is 400 `no_zdr_providers_available`; for a region 400 `invalid_request_error` in words that do not tell an unserved region from a mistyped one. A model's `regions` in the list say which it has.
- **LM Studio:** a load where the model is loaded already loads another instance.

## Decided on 2026-12-24

In the session, from the lead's list by company.

| # | Decided | In the user's words |
| --- | --- | --- |
| 1 | **No sound, video or speech** in this step. | "Anything with audio/video/speech we'll wait for another day." |
| 2 | **OpenAI:** the fast tier, verbosity, the exact count. | "do fast tier, reply verbosity, exact token count" |
| 3 | **Anthropic:** the hour's cache, citations, fast mode. | "one-hour cache, citations, fast mode" |
| 4 | **Google Gemini:** nothing. | "For Gemini nothing." |
| 5 | **OpenRouter:** the two privacy switches, the price ceiling, fallback models, the balance. Not signing in through the browser. | "zero-retention and no-training switches, price ceiling, fallback models, balance" |
| 6 | **Vercel:** the two privacy switches, the region, fallback models, the balance. | "all in 'worth using'" |
| 7 | **Ollama:** nothing. | "Ollama do none." |
| 8 | **LM Studio:** load, unload and context size. No download. | "load and unload, and context size" |

Answered the same day, once the page was written:

| # | Decided | In the user's words |
| --- | --- | --- |
| 9 | **WP-345 is built in this step,** after steps 14 and 15, and not at once. | "It's fine that WP-345 is build in step 16, after steps 14 and 15 are done." |
| 10 | **The gateways' privacy switches are off to begin with,** and are shown as a host is added. | "use your recommendation" |
| 11 | **Fallback models are set on a model's own page,** up to three of the same host, in order. The reply always says which model answered. | "use your recommendation" |

**What this changes:** the exact count was [dropped on 2026-12-17](step-10.md#wp-252-exact-token-counts), when OpenAI was not known to have a call for it and the estimate was within 7 to 12% there. Point 2 takes it up again, for OpenAI alone.

## Proposed by the lead and not asked

| | Matter | Proposed |
| --- | --- | --- |
| A | The order of the steps | Settled: [point 9](#decided-on-2026-12-24) |
| B | The privacy switches of a new host, and of one kept from before | Settled: [point 10](#decided-on-2026-12-24) |
| C | Where the ceiling is set | On the host, for its chat models: two figures, input and output, in dollars by the million tokens |
| D | Where fallback models are set | Settled: [point 11](#decided-on-2026-12-24) |
| E | Fast | A choice of a chat, a session and a saved agent, Standard to begin with. A recipe, or an agent from elsewhere, may not bring it |
| F | Fast refused for its own limit on Anthropic | Sent once more at standard speed, which the reply says. It never costs more than was chosen |
| G | `ultrafast` | Not offered: one model, three times the price |
| H | The hour's cache | A switch on the Anthropic host, off to begin with, for agents' runs alone |
| I | Citations | On wherever a document is sent to a model that takes them, with no switch; off for a request with a schema |

## Two more: MCP

Asked for on 2026-12-24: "Wondering if we can squeeze 2 more into Step 16 D1 - MCP OAuth, B10 - An agent's run as a tool". The lead's answer is yes, as a second set, built after the first and stopped at by itself: both are large, and neither touches what the first set changes. The five questions the lead put are [answered](#decided-on-mcp-2026-12-24).

### Signing in to a server: what is known

- **Today** a 401 whose challenge names `resource_metadata` is told apart and said to need what Tureen does not do (`src/mcp/client_http.py`). The conformance suite's `auth/` scenarios run in CI as expected failures, so there is a judge from the first day.
- **[The specification](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization)** (2026-07-28), read on 2026-12-24, asks of a client: the server's protected resource metadata, then its authorization server's; PKCE with `S256`, and to refuse a server that does not say it has it; `resource` in every request for a token; the `iss` of an answer checked; the token in the header of every request, and to no other server; HTTPS for everything but the way back to `localhost`.
- **How Tureen says who it is has changed** since [MC7](../decisions/mcp-sdk-or-own-code.md#mc7-oauth) was written. Registering by itself (Dynamic Client Registration) is deprecated, and stays for older servers. In its place is a **Client ID Metadata Document:** a small JSON file at an HTTPS address of Tureen's own, whose address is Tureen's id. Somebody must host it, for good.
- **The SDK question,** which this row reopens: the lead recommends **own code** again. The SDK brings 28 packages and 37 MB ([D4](../experiments/d4/results.md)), it would replace a client that works, and the flow is about 1,500 to 1,900 lines by MC7's figure, with the suite to hold it.

### An agent's run as a tool: what is known

- **Today** an outside client gets eight tools, and [the page](../../../documentation/mcp-server.md#what-is-not-offered) promises that none of them changes a file or runs a command. This package ends that promise for a client the person lets do so. A program that can start `tureen mcp` runs as the person already; what is new is that its *model* gets an agent.
- **A saved agent** holds a model, tools, instructions and limits, and by its design no folder.
- **A client that can ask its user is asked first,** and "may let its own model answer". That is well for a paid model's call. It is not for a command.
- **A run takes minutes** and most clients give up on a call before that. The protocol's answer is its [tasks extension](https://modelcontextprotocol.io/extensions/tasks/overview), which a client must have too.
- **Tureen's own agent cannot come in this way:** a `tureen mcp` it started is refused every call.

### Decided on MCP, 2026-12-24

| # | Decided | In the user's words |
| --- | --- | --- |
| 12 | **Rows D1 and B10 are in this step.** | "Wondering if we can squeeze 2 more into Step 16" |
| 13 | **Signing in is Tureen's own code,** not the SDK's. This settles for the client what [MC7](../decisions/mcp-sdk-or-own-code.md#mc7-oauth) left open. | "use our own code." |
| 14 | **Tureen's client document is hosted on GitHub Pages,** from the project's repository. One static file, with no secret and nothing about a person. Registering by itself stays as the way to older servers. | "Ok we'll use github pages." |
| 15 | **A client may start a saved agent, and nothing else:** one the person allowed on the **MCP Clients** page, with the folders chosen there; none to begin with. The client gives the task alone. | "saved agents" |
| 16 | **Tureen's window alone answers for files, commands and git** in such a run. Other questions go as an outside client's calls do today. | "Go with recommendations." |
| 17 | **Not for `tureen tools call`.** `tureen run --agent NAME` does it. | "no per recommendation" |

**What point 14 asks of the user,** before WP-357 can be tried on a real server: GitHub Pages switched on for the repository. The lead writes the file. Its address is Tureen's id, so renaming the account or the repository would break it, and everybody would sign in again.

## The packages

| Package | What | Size |
| --- | --- | --- |
| [WP-345](#wp-345-openais-type-brought-up-to-date) | OpenAI's type brought up to date | S |
| [WP-346](#wp-346-what-no-page-settles-measured) | What no page settles, measured | S |
| [WP-347](#wp-347-fast-on-openai-and-anthropic) | Fast, on OpenAI and Anthropic | M |
| [WP-348](#wp-348-how-long-replies-are-on-openai) | How long replies are, on OpenAI | S |
| [WP-349](#wp-349-an-exact-count-on-openai) | An exact count, on OpenAI | M |
| [WP-350](#wp-350-a-cache-kept-for-an-hour) | A cache kept for an hour | S |
| [WP-351](#wp-351-citations-on-anthropic) | Citations, on Anthropic | L |
| [WP-352](#wp-352-privacy-and-region-on-the-gateways) | Privacy and region, on the gateways | M |
| [WP-353](#wp-353-a-price-ceiling-and-fallback-models) | A price ceiling and fallback models | M |
| [WP-354](#wp-354-what-is-left-on-the-account) | What is left on the account | S |
| [WP-355](#wp-355-lm-studios-models-loaded-and-unloaded) | LM Studio's models loaded and unloaded | M |
| [WP-356](#wp-356-the-real-check-and-the-users-pages) | The real check and the user's pages | S |
| | **[Stop and look](#stop-and-look)** | |
| [WP-357](#wp-357-signing-in-to-an-mcp-server) | Signing in to an MCP server: the flow and its tokens | L |
| [WP-358](#wp-358-signing-in-from-the-window) | Signing in from the window, the pages and the real check | M |
| [WP-359](#wp-359-an-agents-run-as-a-tool) | An agent's run as a tool | L |
| [WP-360](#wp-360-letting-a-client-start-an-agent) | Letting a client start an agent, the pages and the real check | M |
| | **[Stop and look, MCP](#stop-and-look-mcp)** | |

**Order.** Of the first set, WP-345 and WP-346 first, WP-356 last. WP-357 to WP-360 follow in their numbers; the two pairs do not need each other. The rest stand alone by company; WP-352 is before WP-353, which adds to the same part of a request. **Of step 14:** WP-349 needs WP-323 and WP-324, WP-355 needs WP-323, and WP-351 is better after WP-318 and WP-321, whose links and extracted text it can use. **With step 15:** none needs the other, and step 15 is built first (point 9).

**Safety, for every package.** [Step 10's rules](step-10.md#the-packages), whole: never Tureen's real data folder, database or keyring; a scripted server throughout, a real one only at WP-346, WP-356, WP-358 and WP-360, with the cheapest model that shows the point and what it was charged reported; tests as [How the tests are run](README.md#how-the-tests-are-run-since-2026-12-24) has it and no more, the whole suite in CI; a new or changed string is translated in all 14 catalogues. Every table of models gets its mark in `documentation/model-updates.md`.

### WP-345. OpenAI's type brought up to date

- **What it builds:** a row for `gpt-6.3-astra`, and for any other listed model with none; `phase` kept with a reply and sent back as it came; the tokens written to the cache in a reply's figures; the image models as they now are.
- **What is gone by then:** this package is built after the first shutdowns may have passed, so OpenAI's list is read again at its start.
- **A model about to be shut down** has its date shown where the list gives none. **Proposed.**
- **What it must keep:** a reply from before is sent back with no `phase`; a model that is gone still shows in old sessions.
- **Tests.** The type's own, `test_chat_run`, `test_model_summary`.
- **Done when,** proposed: a scripted reply of a preamble, a call and an answer goes back with each `phase`; Max is offered on `gpt-6.3-astra`.
- **Settled at the start (2026-12-26, the lead, from the list and small asks of that day):**
  - `gpt-6.3-astra` takes `low` to `max`, refuses `none` and `minimal`, and refuses `temperature` and `top_p`: the row of `gpt-6.2-sol`.
  - A name that ends in `-healthcare` takes what the name without it does, by one rule and no rows.
  - `phase` is on a message item (`commentary` or `final_answer`), is taken back on an assistant message, and a wrong value is refused. It is kept as one more part of what a reply carried: each item's phase with the length of its text, since a reply's text is kept as one.
  - `cache_write_tokens` is in `input_tokens_details`.
  - The four image models of the day take what the table already says. No setting changed.
  - **No table of dates:** the list gives `shutdown_date` for every model, so the proposed line above is met by what was there.
- **As built (2026-12-26, `e66949a`):**
  - `src/providers/openai_platform.py`: the row; `SNAPSHOT` takes a date, `-healthcare` or both off a name (the ending was taken off before, so only `gpt-6.3-astra-healthcare` had lacked a row); `PHASE`, `phased()`, and `_read`, `carried_items` and `input_items` changed; `counts` reads the written tokens into `prompt_eval_cache_write_count`; `shutdown()` puts the date on image and embedding models too.
  - **How a phase travels:** as a carried part of the type `phase`, so a `REASONING_ENCRYPTED_VALUE` event in the log with no change to the engine or the schema. It goes back only to the host and model that made it, as carried reasoning does, and where the lengths no longer fit the text the reply goes as one message with none. After a refusal of carried reasoning the request sent again keeps the phases.
  - **Not done:** the recorded list `tests/fixtures/openai_models.json` is still that of 2026-11-24. The window shows a shutdown date nowhere, for no kind of model; an export's JSON holds no carried part, this one included.
  - **For the user:** after a change from one OpenAI model to another, the earlier replies go with no phase, where OpenAI asks for each to be kept and an older model was seen to ignore one. The lead left it: what a reply carried is held to its own model everywhere else.
  - **Proved by:** `tests/test_openai_phase.py` (11, with no GTK, **added to `tests/run_core.py`**), thirteen tests by name in `test_openai_platform`, two in `test_openai_search`; `package-checks.sh wp345 page` passed for the builder and for the lead (121 tests, ruff, mypy 342 files, type hints 13,522 failing 0).

### WP-346. What no page settles, measured

A script in `experiments/wp346/`, with its results, on the cheapest models, before anything is built on them:

- **OpenAI:** which models take `fast` and `text.verbosity`, and what one that does not says; each with `store: false`; whether the count matches `input_tokens` for text, tools and an image, and how long it takes.
- **Anthropic:** whether changing the speed within a run ends the cache or drops thinking; how citations come in a stream, beside tools and carried thinking; whether a changed `ttl` in the middle of a run loses the cache.
- **OpenRouter and Vercel:** the words of a refusal where no provider is left, for privacy, region and price; whether the fields hold for images and embeddings; whether a fallback goes with `require_parameters` and with carried reasoning.
- **LM Studio,** on the test server: what a load does where the model is loaded already; whether a chat request loads a second instance; how long a load may take.
- **Done 2026-12-26, by the lead.** The scripts, every request and reply, and [the results](../experiments/wp346/results.md) are in `experiments/wp346/`; its last part says what each later package takes from it, and the corrections are [above](#what-the-companies-pages-say). No source changed and nothing is committed in the app's repository. Spent: about 1 cent on OpenAI, about 30 on Anthropic, under a tenth of a cent on each gateway.
- **Fast on Anthropic was measured here** on `claude-opus-5-5`, ten small requests, within the dollar a service the run was given; [WP-356](#wp-356-the-real-check-and-the-users-pages) puts it to the user before it is spent, and the lead took the dollar's word to cover a measurement of cents.
- **The six answers that change a package most:**
  1. OpenAI refuses `fast` on no model; the reply's `service_tier` alone says whether it ran fast.
  2. On Anthropic a change of speed writes the cache once more and drops no thinking.
  3. A cited piece is a text block of its own, and a reply goes back with its text joined and no citations.
  4. Both gateways refuse before a stream begins, OpenRouter with 404 and a `failed_routing_step`, Vercel with 400; the switches hold for embeddings, images and a fallback.
  5. OpenRouter takes at most three `models` and refuses an unknown name; Vercel falls back from one.
  6. LM Studio loads another instance each time it is asked to load.

### WP-347. Fast, on OpenAI and Anthropic

- **What it builds:** **Speed**, Standard or Fast, in a chat's options and an agent's session, shown only for a model that has it; `service_tier` on OpenAI, `speed` on Anthropic.
- **The price is said beside it:** about twice the price, and that no cost budget counts it on these hosts.
- **What served it** is in the reply's figures, as the host says: a request may be downgraded.
- **What it must keep:** Standard sends what is sent today, so that a tier set in the person's OpenAI project still holds; a change of model to one without Fast goes back to Standard and says so; sub-agents and summaries run at Standard unless their own agent says otherwise. **Proposed.**
- **Tests.** Both types' own, `test_chat_run`, `test_agent_loop`, `test_agent_subagents`, the options panel's, saved agents', recipes', `test_i18n`.
- **Done when,** proposed: a scripted downgrade is shown as Standard; a 429 for Fast alone is sent once more at standard speed (F); a recipe that names Fast is refused in words.
- **Settled at the start (2026-12-26, the lead, from [WP-346](../experiments/wp346/results.md)):**
  - One value, `speed`: nothing for Standard, or `fast`. `ultrafast` is not offered (G).
  - **Which models:** a table in each type. OpenAI's is the 21 models that answered a request for fast at a fast tier; `gpt-5.4-nano`, `chat-latest` and the three `-pro` models answered at standard and are without it. Anthropic's list of models does not say it, so its table is the fast-mode page's: `claude-fable-5-2`, `claude-mythos-5-2`, `claude-opus-5-5`. A model in neither is not offered Fast.
  - **What served it:** a figure `speed` on a reply Fast was asked for, by the reply's own `service_tier` (`fast` or `priority` is fast) or `usage.speed`.
  - **F:** the error does not say which limit it was, so a request for Fast answered 429 or 529 before any of its reply is sent once more at standard speed. OpenAI gets no resend: it downgrades by itself and says so.
  - **Where:** beside Thinking in a chat's composer and in an agent's row, hidden for a model without it; a saved agent's field. Not in a comparison or a model conversation.
  - **An imported agent** that asks for Fast gets a finding, as a recipe that names it does.
- **As built (2026-12-26, `d5c933a`):**
  - `records.FAST`, `WireOptions.speed`, the figure `speed`; `providers.takes_fast` and `sent_speed`; `FAST_MODELS` in both types with their rows `openai-fast` and `anthropic-fast` on the page of model updates; a model's detail `speeds`.
  - Anthropic's `chat` loops over its two one-time resends, each at most once (the lead added the guard that makes it certain). A reply of several responses is Fast only if every one ran fast.
  - A sub-agent's record leaves `speed` out (`subagents.OWN`); a summary, a Compact and an answer to a server's question are asked at Standard; a model that writes the plan within a run follows the run's speed.
  - The words: "Fast answers sooner, at about twice the price. This host gives no price, so a cost budget counts nothing on it."; "This model has no Fast speed. Speed is Standard again."; "Speed: Standard (Fast was asked for and not given)".
  - **Measured by the lead before the commit:** Anthropic takes `speed: "fast"` together with `fallbacks: "default"`, which Tureen sends by default (200, `usage.speed` fast).
  - **Not built, as the source has it:** no sub-agent is made from a saved agent, so none runs at a Fast of its own. An agent's timeline, the command's output and the Markdown export say no figures of a reply, so they say no speed; a chat's reply does.
  - **For the user:** the person's own agent with Fast, exported and imported here again, is refused until `speed` is taken out of the file. Where another window sets Fast on a session while this tab shows Standard, this tab's next run is Fast.
  - **Proved by:** `tests/test_speed.py` (28, with no GTK, **added to `tests/run_core.py`**) and `tests/test_speed_window.py` (8; three times, and once under the delay aid, 35 handoffs); `package-checks.sh wp347 string page` passed for the builder and for the lead (126 tests, ruff, mypy 342 files, type hints 13,534 failing 0).

### WP-348. How long replies are, on OpenAI

- **What it builds:** **Reply Detail**, Automatic, Low, Medium or High, in a chat's options and an agent's session, sent as `text.verbosity`. Automatic sends nothing.
- **Beside a schema** both go in the one `text` object.
- **What it is not:** no words added to the prompt for hosts that have no such field.
- **Tests.** The type's own, `test_chat_run`, the options panel's, saved agents', `test_i18n`.
- **Done when,** proposed: each value is in a scripted request, beside a schema too, and a model that takes none is not offered it.
- **Settled at the start (2026-12-26, the lead, from [WP-346](../experiments/wp346/results.md)):**
  - **The field** is `verbosity`, `low`, `medium` or `high`, left out for Automatic, on a chat's and an agent's request and no other kind's.
  - **Which models** is a table of the type, `VERBOSITY_MODELS`, by base name: the twenty-five that took `low` by the count call, from `gpt-5` on. `gpt-4o`, `gpt-4.1`, their smaller ones and `chat-latest` take only `medium` and are offered nothing.
  - **Where:** beside Speed, in a chat's row under the prompt and in an agent's row, shown only for a model the table names. A change to a model that takes none goes back to Automatic and says so.
  - **Who has it:** a plain sub-agent has the run's, where its own model takes it. A summary, a Compact, a question's answerer and a recipe's run are at Automatic. A saved agent keeps it, and an imported one may bring it (it costs nothing and widens nothing).
- **As built (2026-12-26, `6c7f11e`):**
  - As settled. `tests/test_verbosity.py` (22, in `tests/run_core.py`) and `tests/test_verbosity_window.py` (8).
  - **The speed's code and this are one path now:** `ChatInput.choices()`, `offer_choices`, `load_choices`, `detach_choices`, the signal `choice-changed`; `WireOptions.asked()` where `asked_speed()` was. Where Speed and Reply Detail both go back at a change of model, one toast says both.
  - **The row under a chat's prompt wraps** (`Adw.WrapBox`): with three choices it needed 451 px where the narrowest window is 360. Measured by the builder on Broadway, not on X11.
  - **A recipe run as a sub-agent is at Automatic,** as its thinking is off: the builder's reading of "a recipe's run", kept by the lead.
  - **A miss of WP-347 mended here:** `tests/test_architecture.py`'s list of the names a view may import from the providers lacked `takes_fast`, which CI on `d5c933a` failed for (one test, one job); `takes_verbosity` joins it.
  - **For the user:** the translations of the five new strings are the builder's, with no native reader, as every string of this step.

### WP-349. An exact count, on OpenAI

- **What it builds:** a provider may count a request before it is sent (`count`, and a flag of `Capabilities`), as WP-252 was planned.
- **When it is asked for:** on a run's or a chat's first request where it holds a picture or a PDF, and whenever the estimate is at or over the share that counts as nearly full. Elsewhere the estimate stands, corrected by the last reply.
- **On demand:** the composer's estimate has **Count Exactly**, which sends the draft to be counted, and says so.
- **What it must keep:** a count that fails or is late leaves the estimate, and nothing is said; nothing typed is sent to be counted unasked.
- **Tests.** Where the measure is tested, `test_agent_summary`, `test_chat_run`, `test_chat_view`, the type's own, `test_i18n`.
- **Done when,** proposed: a count under the share stops a summary the estimate would have made, and one over it brings one; a late count changes nothing.
- **Settled at the start (2026-12-26, the lead, from [WP-346](../experiments/wp346/results.md)):**
  - **The provider's part:** `count`, with the arguments `chat` takes, and the flag `exact_count`; OpenAI's own type alone. The body is the request's own without what the count call refuses (`stream`, `store`, `max_output_tokens`, `include`, `max_tool_calls`, `service_tier`, `temperature`, `top_p`, `top_logprobs`).
  - **Three seconds in all** where the engine asks unasked, ten where a person did; a count that fails or is late is dropped with nothing said.
  - **An agent's request is measured by the count** (it may be less than the estimate); at most twice a turn. **A chat keeps its estimate and has the count beside it,** since a chat warns and does not refuse.
  - **Count Exactly** is a button under a chat's context lines, shown for a host that counts, and a call of the window's alone.
- **As built (2026-12-26, `c60e736`):**
  - As settled. `tests/test_exact_count.py` (21, in `tests/run_core.py`) and `tests/test_exact_count_window.py` (6). The call is `sessions/countTokens` (`Engine.count_tokens`): the params of the `SendMessage` that would send the draft, the result `{tokens}`; it writes no run, searches no source and starts no outside server, so **knowledge passages and the tools of a server not yet running are not in what Count Exactly counts**, which the page on chats says.
  - **Compact reckons from the count** where a chat's reply has one (`compact_run._held`).
  - **The lead's real check (free):** four counts through `OpenAIProvider.count` were taken by OpenAI on 2026-12-26 (`/var/tmp/tureen-step16/real/count_once.py`): plain text 18; a format, the host's search, a function tool, thinking and Reply Detail with Fast asked for 4,511 (the search tool is most of it); a picture and a two-page PDF with a tool 108; `gpt-4.1-mini` with log probabilities 19. None refused.
  - **Less than proved, by the builder's word:** no test drives a sub-agent's count (it goes through the same request); the agent view's counted sentence has no window test; Compact with a count is tested with the count patched in.
  - **For the user:** Count Exactly stores the draft's attachments as a send does before it counts them. The line reads "Counted by the host", not "by OpenAI", so that a chat and the meter share one string.

### WP-350. A cache kept for an hour

- **What it builds:** the switch of H. With it on, an agent's run marks its requests `"ttl": "1h"`.
- **Why:** a run that waits more than five minutes for an approval, a long command or a sub-agent loses its cache, and pays to write all of it again.
- **What it says:** writing costs 2 times the input's price and not 1.25, so it pays only where a run waits. The figures show what was written for an hour.
- **What it must keep:** a change of the switch reaches the next run and never one at work; a chat, a summary and a request sent once keep five minutes.
- **Tests.** The type's own, `test_agent_loop`, the host editor's, the schema's, `test_i18n`.
- **Done when,** proposed: every marker of a scripted run holds the hour, none of a chat does, and with the switch off the bytes are today's.
- **Settled at the start (2026-12-26, the lead, from [WP-346](../experiments/wp346/results.md)):**
  - **A switch of the host,** off to begin with, shown for Anthropic's type alone: a column of `hosts`, so the schema becomes 48, carried as the refusal switch is (the calls, the editor, the settings file).
  - **Every marker of a request or none:** the API refuses an hour's marker after a five minutes' one in one request. Only a turn of an agent's run asks for it; a chat, a summary, a Compact and every other request keep five minutes.
  - **Settled as the run begins:** a run goes on as it began, whatever the switch says later.
  - **A figure of its own** for the tokens written for an hour (`cache_creation.ephemeral_1h_input_tokens`).
- **As built (2026-12-26, `b010019`):**
  - As settled. `tests/test_cache_hour.py` (18, in `tests/run_core.py`). The switch is **Keep an Agent Run's Cache for an Hour**; the figure's line is "Of it for an hour: N tokens".
  - **How a run keeps what it began with:** as it starts, the daemon writes `cacheHourHosts` into the run's record, the ids of the hosts whose switch is on (several, since a run may ask a planner's host, a role's, a sub-agent's); a client may not send it; a sub-agent's record has its parent's. A run begun before this version marks none.
  - **Only the loop's turn says it is an agent's** (`agent_turn`), and `stream_model` hands the word only to a type that can keep its cache an hour, so no other type's `chat` changed.
  - **The lead's real check (about 3 cents):** an agent-shaped turn on `claude-haiku-5-5` through `AnthropicProvider.chat` with the switch on wrote 13,241 tokens for an hour, by the reply's own figure; the same again read all of them; a chat's request (five minutes' marker) read them too (`/var/tmp/tureen-step16/real/hour_once.py`).
  - **The lead added** the row `anthropic-cache-hour` to `documentation/model-updates.md` with its marker in the source: the switch's words name two prices (2 times and 1.25 times the input's), which go stale.
  - **For the user:** `settings-file.md` now also names the refusal switch, which it had left out. The cost of a run on Anthropic is not reckoned by Tureen, so the hour's price changes no figure of cost.

### WP-351. Citations, on Anthropic

- **What it builds, documents:** a PDF attached to a chat, or sent by a recipe, is sent with citations on. The reply's text gets a numbered mark where it cites, which opens the quoted words with the document's name and page.
- **What it builds, the library:** the passages of a [knowledge](../../../documentation/knowledge.md) search go to a Claude model as `search_result` blocks, so the answer says which passage it used. Tureen's list of sources stays, with those cited marked.
- **Kept with the reply** as places in its text, so that they are there after a restart, in an export and in `tureen history`.
- **What it must keep:** a schema and citations never in one request; a citation's words are the document's and are shown as plain text; a reply cited is sent back so that carried thinking still holds (measured in WP-346); every other host is sent what it is today.
- **What it is not:** no citations for a file an agent's tool read.
- **To settle at its start:** how the mark looks, with WP-318's links, put to the user as a drawing.
- **Tests.** The type's own, `test_chat_run`, `test_chat_view`, `test_timeline`, knowledge's, the export's, `test_i18n`.
- **Done when,** proposed: a scripted reply with two citations into a PDF and one into a passage shows three marks, each opening the right words, after a restart too.
- **Settled at the start (2026-12-26, the lead, from [WP-346's measurements](../experiments/wp346/results.md)):**
  - **On, with no switch,** for every `document` block of a request to a model whose list entry says it cites, all of them or none (Anthropic refuses a mixture); none where the request has a schema. No title is sent: the file's name stays on the machine, and Tureen turns the document's place in the request back into the attachment.
  - **Passages** go as `search_result` blocks in a chat's turn only, in Tureen's own order, the label `S1` as their source where they have no web address. Not in a comparison, and not for an agent's `search_collection` tool.
  - **Sent back** as today: the reply's text as one block with no citations, which Anthropic takes with the carried thinking (measured).
  - **The record:** on the reply's end beside the web sources: each citation's place in the text, the quoted words (2,000 characters at most), and what it cites: the attachment and its pages, or the passage's number and title. At most 200 a reply.
  - **The mark, put to the user as this drawing** (built so, since the run does not wait; say the word and it is changed):

    ```
    ┌─ the reply ───────────────────────────────────────────────────────────┐
    │ Flour is kept on the second shelf, in the tin with the green lid.[1]  │
    │ The cellar is kept at eleven degrees,[2] and the Bramley trees were   │
    │ planted in 1987.[3]                                                    │
    └───────────────────────────────────────────────────────────────────────┘
                    │  [2] pressed, by pointer or keyboard
                    ▼
            ┌─────────────────────────────────────────────┐
            │ larder-handbook.pdf · Page 2                │
            │                                             │
            │ The cellar is kept at eleven degrees, and   │
            │ the door to it is never left open for       │
            │ longer than one minute.                     │
            └─────────────────────────────────────────────┘

      [3] opens:   Orchard notes · S1
                   The Bramley trees were planted in 1987 along the north wall.

    ▸ Sources used (3)
        [S1] Orchard notes · …   Cited
        [S2] Orchard notes · …
        [S3] Bee journal · …     Cited
    ```

    - A mark is a small numbered link in the colour of WP-318's links, right after the words it stands for. The same place cited twice has one number; two places cited by one piece stand side by side, `[1][2]`.
    - The popover's first line is the document's name and page, or the passage's title and label; below it the quoted words, as plain text, never as Markdown.
    - Marks are shown when the reply is complete, in a chat's bubble and an agent's timeline. Copy Answer copies the text without them.
    - A Markdown export and `tureen history` show `[1]` in the text and a numbered list after it.
    - Whatever a model writes itself, `[1]` among it, opens nothing.
- **As built (2026-12-26, `76dd0d7`):**
  - As settled. New: `src/citations.py` (the record, its caps, the marks and where they stand, the lists for an export and the history), `src/widgets/citation_popover.py`, and `src/markdown_syntax.py`, the rules for fences, tables and equations moved out of `markdown_view.py` and `math_render.py` so that the marks and the drawing read Markdown by the same rules (not asked for; the reviewer compared it regex for regex and found nothing that draws differently). `tests/test_citations.py` (27, in `tests/run_core.py`) and `tests/test_citation_marks.py` (5).
  - **The record,** on the reply's end (`metadata.tureen.citations`): each entry `start`, `end`, `text`, `cut`, and either `artifact`, `name`, `pages` or `characters`, or `passage`, `title`, `url`; at most 200 entries, 2,000 characters each, 64 KiB of quoted words, `citationsDropped` where something was over. Nothing of it is sent back to a host.
  - **A mark the model writes itself opens nothing:** the view writes its own marks as tokens with a random secret of its own, and only those become links; the parser links only http and https addresses.
  - **Where the source did not fit:** the window sent a chat's PDFs with no file name, so the popover could not have named the file. The name now goes with the person's message into the log, and to no host (a test holds that on Anthropic). A PDF of a draft restored after a restart, and of a turn given back to the draft, has no name and is called "PDF".
  - **The lead's real check (about 2 cents, `claude-haiku-5-5`, through `AnthropicProvider.chat`; `/var/tmp/tureen-step16/real/cite_once.py`):** a two-page PDF: two sentences, each cited to its page, the places exact; two PDFs and two passages in one request, with words outside ASCII before the cited text: the passages cited as 0 and 1, the second file as document 1, the places exact; a PDF beside a schema: taken, no citations.
  - **The fresh review (the lead's model, the diff against the brief, no report of the builder's, no tests): nothing serious, six low findings.** Mended by the lead: a kept record that is no list, or whose address is no text, raised in the chat view, the export and the history; the popover's quoted words were not cleaned of control characters and direction marks as its heading is. **Left, for the user to weigh:**
    - **Two places decide whether a model cites:** the request's blocks go by the model's entry in the list as read for the request, the passages' form by the model's details in the catalogue. They are the same list; with a stale catalogue a request could send passages as search results that ask for no citations, or a PDF that asks for them where the engine keeps none. Nothing is lost but the citations of that reply.
    - **A guard in `markdown_view.linked_marks` watches the wrong characters** for an equation (those of before `math_render.restore`); another rule (`_Shape.within`) keeps a mark out of an inline equation all the same.
    - **`tureen history show` prints a backslash** before a bracket after a mark (`Said[1]\(so)`): the Markdown export's escaping, used there too.
    - **A stopped or failed reply keeps no citations:** they come on the last chunk.
    - **`citationsDropped` is said nowhere** but the record and the JSON export.
  - **Not tested, by the builder's and the reviewer's word:** a recipe's run with a PDF as a recipe; the file name after Run Again, an edit and an automatic compact; a real press of Enter and Escape on a mark; "Cited" for a passage only a later reply of the run cites; a comparison, a model conversation and a single response keeping no record.
  - **The drawing was not looked at by eye** by anybody: it is the user's, at the stop.

### WP-352. Privacy and region, on the gateways

- **What it builds:** on a host of either type, **Only providers that keep nothing** and **Only providers that do not train on requests**; on Vercel, **Region** too: Any, or one of those listed. Sent with every request that takes them.
- **A refusal is explained:** no provider for this model with these switches; or Vercel's own words that zero retention needs credits.
- **What it says of itself, exactly:** what the company promises and what it does not: Safety Retention on OpenRouter, and that Vercel receives the request nearest the person whatever the region.
- **What it must keep:** `require_parameters` stays; with a switch on, no request leaves without it, a summary, a title, an image, an embedding and a decision among them. Where a kind of request cannot carry it, that request is refused and not sent.
- **Tests.** Both types' own for each kind of request, the host editor's, the host calls', the schema's, the settings file's, `test_i18n`.
- **Done when,** proposed: a test that lists every kind of request a gateway type makes finds the switches in each, or the refusal.
- **As built (2026-12-26, `4e1e2cf`, schema 49):**
  - As settled. Three columns of `hosts` (`keep_nothing`, `no_training`, `region`), in a call and the settings file `keepNothing`, `noTraining`, `region` (null for Any); refused for a type that has none, before anything of the host is written, and listed as not importable with the reason in an import.
  - **One place for each type:** `OpenRouterProvider.routing(**rules)` builds `provider` (with `require_parameters` where the request had it), `VercelProvider.routing()` builds `providerOptions.gateway`; `routed(data)` puts it into a body, and is the same object on a type that is no gateway. Chat completions, embeddings, decisions and images go through it on both; OpenRouter's `/images/edits` carries it but was not measured.
  - **The done-when test** (`tests/test_gateway_routing.py`, 17, in `tests/run_core.py`) finds the methods that send a body by reading the type's own source and fails for one that is not asked.
  - **All off is today's bytes:** held by literal bodies, and compared once by the builder against the source of the commit before.
  - **The refusals:** Tureen's words, then the gateway's on a new line, only where the field in question is on. OpenRouter: 404 with `failed_routing_step` "Filter by Data Policy". Vercel: 400 with `type` `no_zdr_providers_available`, a message that begins "No providers that disallow prompt training", or `param.name` `NoInferenceEndpointProvidersError`.
  - **Region and a model:** a Vercel model's entry gives `regions`; a chat model with none in the host's region says "No endpoint in the host's region (Japan): requests to it will be refused" beside the picker and on its page. Nothing is hidden.
  - **Where the brief was silent:** a host given another type loses what the new type does not have (else its own exported file would be refused on import).
  - **The lead's real check (well under a cent; `/var/tmp/tureen-step16/real/gateways_once.py`, `gateways_embed.py`, through the two provider classes):** OpenRouter, no training: a paid model answers, a free one is refused in Tureen's words and then OpenRouter's ("Free model training"); keep nothing: a paid model answers; embeddings with both on answer. Vercel: no training, keep nothing and region `us` answer; region `jp` is refused in Tureen's words and Vercel's, for a chat and for an embedding; embeddings with no training and `us` answer.
  - **Not seen for real:** Vercel's refusal for no training, and its 403 for zero retention on a free account (this account is not refused): both are tested with the documentation's words.
  - **For the user:** a Vercel model's entry also says `zdr` and `no_training` of its providers; a warning before a privacy refusal, as the region's, could be built from it. Not built. The protocol page under `docs/` does not yet name the three fields.

### WP-353. A price ceiling and fallback models

- **The ceiling, on OpenRouter:** C's two figures, sent as `provider.max_price`. A model whose listed price is over it is marked in the picker; a request refused for it says so and leads to the host's row.
- **Fallbacks, on both:** D's list, sent as `models`. **A reply another model gave says so,** as after a refusal ([WP-245](step-10.md#wp-245-anthropics-refusals)), and nothing of it is carried back to the first.
- **What it warns of:** a paid model after a free one; one that costs more, takes no tools or has a smaller context than the first.
- **What it must keep:** privacy, region and the ceiling hold for a fallback too; an agent's run is offered only fallbacks that call tools; the context is measured by the smallest of them.
- **To settle at its start:** whether a fallback holds for the next request of a run, or each begins again with the first.
- **Tests.** Both types' own, `test_chat_run`, `test_agent_loop`, the Model Manager's, the cost's, `test_i18n`.
- **Done when,** proposed: a scripted fallback is named on the reply and priced as itself; a request over the ceiling is not run.
- **As built (2026-12-26, `1386b54`, schema 50):**
  - As settled. **The ceiling:** two columns of `hosts` (`max_input_price`, `max_output_price`; `maxInputPrice`, `maxOutputPrice` in a call and the settings file), two number rows in the host editor below WP-352's, for OpenRouter alone; sent as `provider.max_price` (`prompt`, `completion`) on chat completions only (`OpenRouterProvider._ceiling`). A model over it says so in the picker's line, its row and its page. A refusal says the figures and the host, then OpenRouter's words; nothing in the app leads from an error to a host's row, so the words say where to go.
  - **Fallbacks:** the model setting `fallback_models` (`src/fallbacks.py`), up to three, set on the model's page (`src/widgets/fallback_rows.py`) and by `tureen settings model --fallback NAME` (repeated; `none` clears). Looked up for every request in `chat_run.with_sizes` and never stored on a run or carried over; sent as top-level `models` on OpenRouter and as `providerOptions.gateway.models` on Vercel; those that take no tools are left out of a request with tools, and one the host no longer lists is left out where the list is known.
  - **Who answered** (`openai.answered_by`, `named_as`): the reply's `model`, matched by the exact name or the name with `-YYYYMMDD` or `-YYYY-MM-DD` before any `:variant`. The next turn asks the first model again (a test holds it).
  - **The window a request is measured by** (`chat_run.window_of`, which now takes the wire) and the most it may write are the least among the model and the fallbacks it goes with; a fallback whose context is not known lowers nothing.
  - **The lead's real check (under a cent; `/var/tmp/tureen-step16/real/fallbacks_once.py`, through the two provider classes):** OpenRouter: within a ceiling, answered; over it, refused in Tureen's words with the figures and the host's name, then OpenRouter's; over it with a free fallback, the fallback answered and was named; a fallback not needed, the first answered and nobody was named; a fallback OpenRouter does not know, refused with the words that say which and where to take it out; "no training" on a free model with a paid fallback, the paid one answered and was named by its listed name though the reply's was dated. Vercel: a first model the gateway does not know gave way to the fallback, named; a fallback not needed, nobody named; region `jp` with two fallbacks that have no endpoint there either, refused in the region's words, the gateway naming the last tried.
  - **A mend of the lead's:** `tests/test_client.py`'s list of deadlines (the model settings call now has a host call's, since a fallback new to a model is looked for on the host).
  - **For the user to weigh** (the builder's notes, none ruled):
    - **A PDF and a fallback that reads none:** OpenRouter leaves the file out for such a model without a word, so a fallback could answer without having seen it. Nothing warns of it.
    - **A model over the ceiling that has a cheaper fallback** still says "requests to it will be refused", though the gateway may use the fallback. The user's page says so.
    - **The estimate's line** still reads "Context the host reports: N" where a fallback's context is the smallest and N is that.
    - **A fallback the reply names by another name altogether** (a canonical slug unlike the listed one) is not recognised, and is then priced as the first model where the host gives no cost.
    - **A comma in a ceiling is read as a decimal point:** "1,000" is 1.
    - **`generate_text` now says** which model replied in the asked one's place. Not asked for.
    - A chat keeps only the host's own `cost`; pricing by tokens, a fallback's too, is an agent's run's, a summary's and `generate_text`'s, as before.

### WP-354. What is left on the account

- **What it builds:** in the host's editor, and by `tureen` for a host: on Vercel the balance and what was spent; on OpenRouter what the key has spent, by day, week and month, and what is left of its limit. The account's own balance is shown only where the key may read it.
- **Asked for when it is looked at,** and by a button. Never by itself in the background.
- **What it must keep:** a key's limit is never called the account's balance; a figure that could not be read is said to be unknown and never shown as nothing.
- **Tests.** Both types' own, the Host Manager's, the lists of calls and commands, `test_i18n`.
- **Done when,** proposed: a scripted key with a limit, one with none and one refused the balance are each said rightly.
- **As built (2026-12-26, `4f3648b`, no schema change):**
  - As settled. `src/host_account.py` (new, no GTK): the record `HostAccount(account, key)` with `KeyFigures` (`spent`, `spent_today`, `spent_week`, `spent_month`, `limited`, `limit`, `limit_left`, `limit_reset`) and `AccountFigures` (`readable`, `bought`, `spent`, `left`), and the lines the editor and the command both say. `limited` is the builder's: true, false (the host said null: no limit) or nothing (not readable), so that no limit and not known are told apart.
  - **The providers:** `Capabilities.account`; OpenRouter's `account` asks `GET /key`, then `GET /credits`, and a 401 or 403 on the second alone leaves the key's figures standing with the account marked not readable; any other failure of the second fails the whole. Vercel's asks `GET /credits` (`balance`, `total_used`, which it writes as text). Neither request holds anything of the person's, and neither goes through the routing part.
  - **The call:** `hosts/account` (`{id}`), in the host's lane, within a host call's time; another type is refused as an operation it has not. **Its access is a reader's, as `hosts/test`: a window, any command, and a command Tureen's own agent ran may ask what is left. For the user to say whether an agent's command should be kept from it.**
  - **The window:** a part **Account** in the host editor below the key and above the switches, asked when the editor opens and by **Refresh**, the old figures taken away while it asks. **The command:** `tureen hosts account NAME [--json]`, tab-parted into a pipe; status 2 for a type that says nothing of its account.
  - Amounts of 100 dollars or more are said to the cent (the four digits of a run's cost would round 12,345.67 up).
  - **The lead's real read (free; `/var/tmp/tureen-step16/real/account_once.py`):** OpenRouter: every figure of the key and of the account read, the key with a limit; Vercel: what is left and what was spent read, nothing of the key, as the gateway gives none. A wrong key on either: "The server rejected the API key…", and no figures.
  - **Not seen:** a key refused the balance (an organization's); the part on a screen (with a limit it is seven or eight rows above the switches, which move down as the figures arrive); focus after Refresh.

### WP-355. LM Studio's models loaded and unloaded

- **What it builds:** **Load** and **Unload** in the Model Manager for an LM Studio host, with what is loaded shown as on Ollama, its context beside it.
- **The context size** is the one the person gives on the model's page ([WP-323](step-14.md#wp-323-a-context-size-the-person-gives)). On LM Studio it so becomes the size it is loaded with, where WP-323 only tells Tureen.
- **Loaded already at another size:** the page says so and offers **Reload**. A request never reloads a model by itself: somebody else may be using it. **Proposed.**
- **What it must keep:** a model at work in Tureen is not unloaded (`models.reserved`, `busy`); a load can take minutes, is shown and can be left; an older LM Studio without these calls shows no buttons.
- **What it is not:** no download, no `ttl`, none of the load's other options.
- **Tests.** The type's own, the Model Manager's, `test_agent_context` or where `window` is tested, the engine's model calls, `test_i18n`.
- **Done when,** proposed: a scripted model is loaded at 32,768, shown as loaded with it, and the checks go by it; one in use refuses to be unloaded.
- **As built (2026-12-26, `858a0fe`, no schema change):**
  - As settled. **The provider** (`src/providers/lmstudio.py`): `Capabilities.loads_models` and `running_models`; `running` (every loaded copy with its own id and the context it is loaded with), `load_state(model)` (the most context the model takes, and its copies, in one read of the list), `load(model, context_length)` (`POST /api/v1/models/load` with `echo_load_config`), `unload(instance)`. `model_management` and `context_size` stay off: a request to a model sends no size, as before.
  - **The call** `models/load` (`{hostId, model, reload?}` → `{jobId}`; the job's kind `load`, its result `{instance, contextSize}`), a writer's as `models/unload` and `models/pull`: the window and a command, not a command an agent ran. `models/unload` takes an optional `instance`, looked for among that model's own copies only.
  - **A load is a job:** the model is reserved before the job starts and let go however it ends; ten minutes with no answer is its end; the load waits outside the host's lane, so the host's other requests go on; a request to the model meanwhile is refused with "Wait for this model to finish loading before sending." (a reason of its own, the builder's: the old words spoke of unloading). The engine stopped: the job is cancelled and the model let go; whether LM Studio then stops loading is not known.
  - **Never a second copy:** loaded as asked, nothing is sent; loaded at another size without `reload`, refused in words; `reload` unloads the model's own copies, then loads. A size over the most the model takes fails after one read, before anything is sent.
  - **The window:** a part **In Memory** on a model's page (`src/widgets/load_row.py`): Not loaded, Loading…, Loaded, Loaded with another context size, Not known; **Load** and **Reload** there, not in the list's row; the Running page has a row for each copy. An embedding model's page has Load too.
  - **An older LM Studio:** "too old" where the list has models and none says `loaded_instances`, or a 404 or 405 with no `error.type`.
  - **The agent's loop** asks an LM Studio host nothing new (`lists_running` narrowed to a type that also sets the context per request: Ollama).
  - **The lead's real check (the user's LM Studio test server, `google/gemma-3-1b`; `/var/tmp/tureen-step16/real/lmstudio_once.py`, through the provider):** nothing loaded, most 32,768; loaded at 4,096 in 2 s and shown so; a chat answered and made no second copy; unloaded; loaded at 8,192 and shown so; unloaded; a size of ten million refused in LM Studio's words ("…requires approximately 140.07 GB of memory…"); a model it has not, and a copy that is not, refused in its words; the server left with nothing loaded.
  - **Not seen:** the window against a real server; LM Studio loading at another size than asked (the page would then keep saying "another context size"); an old LM Studio.
  - **For the user:** after a failed Reload the old copy is gone (the page says so); on an old LM Studio the line under the context size still speaks of Load though there is no button.

### WP-356. The real check and the user's pages

- **The check:** one real request for each package on the cheapest model that has it, with what it was charged. Fast on Anthropic needs Opus 5.5 at least, and is put to the user before it is spent. LM Studio on the user's test server.
- **The pages:** [hosts and providers](../../../documentation/hosts-and-providers.md), its table of what each type supports and **What each company keeps and sees**, which has no part on OpenAI, OpenRouter or Vercel today; [chats](../../../documentation/chats.md); [agent runs](../../../documentation/agents.md); `model-updates.md`.
- **As built (2026-12-26, `3db089b`, and the strings' mend after it):**
  - **The real checks, by the lead, each through Tureen's own provider class on the cheapest model that has the thing.** Scripts in `/var/tmp/tureen-step16/real/`.

    | Package | What was asked | Model | Result | Cost |
    | --- | --- | --- | --- | --- |
    | WP-345, 347, 348 | a turn and the next with the reply sent back; Fast; Reply Detail low and high on one question | `gpt-5.4-mini` (OpenAI) | both turns taken; the Fast reply's speed said fast; low 126 output tokens, high 185 | under a cent |
    | WP-347 | Fast on Anthropic | `claude-opus-5-5` | measured in WP-346's experiments (ten small requests), not asked again | in WP-346's $0.16 |
    | WP-349 | four counts | `gpt-5.4-mini`, `gpt-4.1-mini` | all taken | free |
    | WP-350 | an agent's turn with the switch on, twice, and a chat's | `claude-haiku-5-5` | 13,241 tokens written for an hour, read back | about 3 cents |
    | WP-351 | a PDF; two PDFs and two passages; a PDF beside a schema | `claude-haiku-5-5` | every citation at its place, none beside the schema | about 2 cents |
    | WP-352 | the switches and the region, chats and embeddings | `openai/gpt-5.4-nano`, a free model, `text-embedding-3-small` on both gateways | answered or refused as measured, in Tureen's words then the gateway's | under a cent |
    | WP-353 | a ceiling met and not met; fallbacks that answer, are not needed, are not known | the same | as measured; the fallback named | under a cent |
    | WP-354 | both accounts, and a wrong key | none | every figure read; a wrong key refused | free |
    | WP-355 | a model loaded at two sizes, a chat, three refusals, unloaded | `google/gemma-3-1b` on the user's LM Studio server | as measured; nothing left loaded | nothing |

  - **Spent in this run, by the lead's reckoning at list prices:** OpenAI about 18 cents, Anthropic about 36 cents, OpenRouter about 8 cents (7 of them two pictures a probe made by mistake in WP-346), Vercel about a cent. Google: nothing was asked. Each under the dollar a service.
  - **Fast on Anthropic was not put to the user before it was spent,** as this section asks: it was measured in WP-346 under the run's word of a dollar a service. Said at WP-346 and here.
  - **The pages:** the table of what each host type supports has seven rows more (a fast speed, reply detail, a cache kept for an hour, which providers a gateway may use, a price ceiling, fallback models, what is left on the account); **What OpenAI keeps and sees** is new; **What the gateways promise** says first what OpenRouter and Vercel keep themselves, then what holds with both switches off, then what each switch and the region promise. Every sentence there is the company's own with its page and date; the pages were read on 26 December 2026 and each quotation was checked word for word by a second reading (`/var/tmp/tureen-step16/keeps-pages-2026-12-26.md`). Four quotations the first reading had cut short before an exception were completed by the lead.
  - **Where the page says "the page read does not say":** what `store: false` changes on OpenAI's Responses API; where the queries of OpenAI's web search go and how long they are kept; whether a file inside a request is kept as part of it.
  - **Five sentences on Vercel that its pages contradict were corrected on the page,** and two of them stood in the host editor's own rows too (WP-352's strings, the lead's ruling then): that Vercel "receives the request at the place nearest you" (Vercel: it "can terminate and be processed in any Vercel region"), and that zero retention "does not cover tools the gateway runs… or prompt caching" (Vercel: "tools that a provider runs"; a provider's cache of up to 24 hours is not counted as retaining). **Both strings were corrected in a commit after the pages'**, in all 14 catalogues.
  - **`store: false` is not in every request to OpenAI,** as the lead's brief had it: a chat model's requests have it; an image's, a decision's, an embedding's and a count have no such field. The page says so.
  - Also mended: a paragraph of the chats page that WP-349's part had cut off from what it spoke of; the agents page's context table for the gateways.

### WP-357. Signing in to an MCP server

- **What it builds:** the flow of the specification, by itself and with no window: finding the authorization server, saying who Tureen is, PKCE, the code taken at a loopback address the daemon opens for that one sign-in, the exchange, and the token renewed before it ends.
- **Who Tureen is, in the specification's order:** an id the person typed for that server; the client document; registering by itself, for an older server; else the person is asked for an id.
- **The tokens are in the keyring alone.** With no keyring there is no signing in, in words that say so.
- **A server that wants more rights** later is told to the person, who signs in again. Never by itself.
- **What it must keep:** a token goes to the server it was given for and to no other, a redirect and a changed address among them; no token, code or secret in a log, an error, an export, a settings file or anything a model reads; every address a server names is HTTPS, and bounded in time and size; a server with a token in a header works as before; two requests that find the token ended renew it once.
- **The client document** is written here and published on GitHub Pages (point 14), and a test holds the address and the way back that Tureen sends to what the file says.
- **To settle at its start:** the file's exact address, which must not change after; and the loopback port. The document must list it, and not every authorization server lets it vary.
- **Tests.** A scripted authorization server; `test_mcp_client_http`, `test_mcp_servers`, `test_mcp_client_conformance`, the keyring's.
- **Done when,** proposed: the suite's `auth/` scenarios that hold for a desktop client pass and leave the expected failures, each that stays with its reason; a wrong `iss`, a wrong `state` and a server with no PKCE are each refused.
- **Settled at the start (2026-12-26, the lead; the first two are put to the user, since they cannot be changed lightly after a release):**
  - **The file's address, which is Tureen's id:** `https://jackrabbithanna.github.io/tureen/oauth/client.json`. The file is `pages/oauth/client.json` in the application's repository (a new top folder: `docs/` is another repository and cannot carry it), published by a workflow of its own, `.github/workflows/pages.yml`, on a push to `main` that changes `pages/` and by hand. **What it asks of the user:** in the repository's settings, Pages, **Source: GitHub Actions**, before the branch is merged; until then that workflow fails on `main` and nothing else does.
  - **The way back:** `http://127.0.0.1:PORT/callback`, PORT the first free of **21837, 21838, 21839**. Fixed, because an authorization server may hold a client to the exact addresses of its document; three, because another program may hold one. The address can never change; **ports can be added to the file later**, never taken out while a release uses them.
  - **One sign-in at a time in a daemon,** ten minutes for the browser, then given up.
  - **HTTPS for every address a server names,** with one exception: a server on this machine may name addresses on this machine by `http`. A server elsewhere that names this machine or a private network is refused.
  - **A server whose row sets `Authorization` itself** is never signed in to: the header is removed first.
  - **Under the conformance suite the client document's id is the suite's own** (`https://conformance-test.local/client-metadata.json`): the suite fetches whatever id it is sent, and Tureen's address is not sent to it.
  - **An id the person gave** is a field of the server's row, its secret in the keyring: a column, so a version of the schema.
  - **The judge runs here now:** Node is on this machine since step 6 was built, and the suite, pinned as CI has it, is installed in the work folder (`/var/tmp/tureen-step16/conformance`, 52 MB, not in the tree). `python3 tools/mcp_conformance.py --client --suite …` ended "As expected." on `d5c933a`: 14 and 25 `auth/` scenarios expected to fail.
  - What the specification asks, as read that day: `/var/tmp/tureen-step16/mcp-pages-2026-12-26.md`; the brief: `brief-wp357.md` beside it.
- **As built (2026-12-26, `a7844b6`, schema 51):**
  - As settled, all 28 rulings. **The modules,** all headless, under `src/mcp/`: `oauth_http.py` (one request to an address a server names: the address's checks, the connection to the address that was judged, the limits, `Stop`, and the failure `SignInFailed` with its `code`); `oauth_listener.py` (the listener on 127.0.0.1 for one sign-in and its four one-sentence pages); `oauth.py` (`CLIENT_ID`, `PORTS`, the reading of `WWW-Authenticate`, both discoveries, registration, PKCE, the judging of the answer, exchange, renewal, revocation); `sign_in.py` (`SignIns`, the daemon's holder; `SignIn`, one under way; `Signer`, one connection's hold on its token).
  - **The entry for WP-358, `servers.sign_ins`:** `start(server_row, opener=None) -> SignIn` (blocks up to 30 seconds while it finds everything; the result has `.address`, `.site`, `.scopes`, `.done`, `.give_up()`, `.wait(seconds)`); `give_up(server_id=None)`; `sign_out(server_row) -> bool` (whether the sign-in server confirmed taking the tokens back); `state(server_row) -> {state: signedOut | signedIn | again | None, why: ended | moved | rights, site, waiting}`. A change is told through the holder's `moved`; a connection or a call that needs a person raises `client.SignInNeeded`, a kind of `StartFailed`.
  - **Three calls changed shape, none was added:** `servers/add`, `servers/update` and `servers/test` take `clientId` and `clientSecret`, and a server's record shows the id and whether a secret is kept: a settings import goes through these calls, so ruling 6 could not be built otherwise. The window does not set them yet (WP-358).
  - **What is kept where.** The keyring (the server's id, part `signIn`): `tokens` (access and refresh token, end, scopes granted and asked for, resource, issuer, site, token and revocation endpoints, the metadata's address, the client with its secret, the server's address they are for), `client` (a given id's secret and the issuer it is bound to), `registration:<issuer>`, and `check` (written and cleared at each start, to prove the keyring works before a browser opens). The row: `client_id`, `client_secret` (0 or 1), and `sign_in` as JSON (state, why, site, the metadata's address, the scopes last asked for). Memory: the token record once read, the tokens sent on a connection, a sign-in's state and verifier until it ends.
  - **The judge:** every `auth/` scenario of the suite passes, 14 at 2025-11-25 and 25 at 2026-07-28; "As expected." with the one old expected failure (`elicitation-sep1034-client-defaults`). Run by the builder and once by the lead. The suite runs its scenarios side by side, so the conformance program waits up to 15 seconds for one of the three ports; Tureen itself says at once that none is free.
  - **The fresh review (the lead's model, the diff against the brief and the specification's notes, no report of the builder's, no tests): nothing serious.** No path sends a token, a code, a verifier, a refresh token or a client's secret to another host than its own; no hang and no hijack found. **Mended before the commit, each with a test that failed before:** a token a hostile server echoes in an event's type or id, a Content-Type, a `WWW-Authenticate`, a redirect's address or with JSON escapes could reach the server's log, and by the challenge the row; a first sign-in at a server with another secret header lost the challenge (`Servers._ask`); a renewal that ended after a newer sign-in overwrote it; the Pages workflow could be run by hand from any branch.
  - **Left, for the user to weigh:**
    - **The `resource` a token is asked for may be the site's origin** where the server's own document is found only at the site's root and says so (the suite's `metadata-var2` asks it). The token still goes only to the server's own address; on a host shared by several servers one of them is then given a token good for the whole site, as that site said.
    - **The site a sign-in names is the sign-in server's (the issuer's), and the address the browser opens may be on another host.** WP-358's dialog is ruled to name the host that opens, and both where they differ.
    - **A company's own sign-in server on a private address is refused:** every address a server names must be public (ruling 17). The addresses Tureen builds from what the person typed may be private.
    - **A sign-in given up, or left to its ten minutes, forgets the registration kept for that site** and registers anew next time (some sign-in servers forget a registration and tell only the browser).
    - **Secrets that can stay in the keyring:** a registration's item where a server is removed while the keyring cannot be asked and the row marks nothing; an item for each site a sign-in was started at, until the server is removed.
    - **A 401 with scopes and no document's address** leaves the scopes in the row of a server that never asked to sign in.
    - **A local program can hold the listener's eight connections** for five seconds each and so make a sign-in end late. Nothing leaks.
    - **A 403 read just after a new sign-in was kept** could mark the new sign-in as needing more rights (one sign-in too many asked for). Read in the code by the builder, not reproduced, not mended.
    - **A token a server sends back re-encoded** (percent-encoding, base64) is not found by the hiding.
  - **Not built, being outside the rulings:** a client that proves itself with a signed key (`private_key_jwt`), the grants with no person in them, a second sign-in server where a server names several.
  - **Not proved here:** a whole sign-in over real HTTPS, with a real sign-in server and the real keyring (every flow ran over http on loopback with keys in memory; the HTTPS and private-address refusals are tested on the check itself); a sign-in inside a real daemon process; the ten seconds and the thirty of a request and of the finding; `pages.yml`, never run.
  - **For the user before a first real sign-in:** GitHub Pages switched on for the repository with its source set to **GitHub Actions**, and the branch merged, so that `https://jackrabbithanna.github.io/tureen/oauth/client.json` is live: a sign-in site that reads the document refuses Tureen until then. **Done on 2026-12-29:** the branch was already merged, Pages is on, `pages.yml` ran green by hand on `main`, and the address answers `200`.

### WP-358. Signing in from the window

- **What it builds:** on the server's page in Preferences, **Sign In…**, which says which site will open and then opens it in the browser; the state, **Signed in**, **Signed out** or **Sign in again**; **Sign Out**, which also takes the token back where the server lets it.
- **Only a person starts it,** from the window. A run or a command that meets a server signed out goes on without it, or fails where the server is required, and says where to sign in.
- **In the Flatpak** the browser opens through the desktop's portal. Hosted servers become of use there, where only HTTP servers are.
- **The pages:** [outside MCP servers](../../../documentation/mcp-client.md), and how to give a server that takes no unknown client an id of one's own.
- **The real check:** two hosted servers the user names and has an account with, natively and in the Flatpak.
- **Tests.** `test_mcp_servers_page`, `test_mcp_runs`, `test_mcp_client_documentation`, the lists of calls and commands, `test_i18n`.
- **Done when,** proposed: a scripted server is signed in to, used by an agent, signed out of and refused; a sign-in left in the browser can be given up.
- **Settled at the start (2026-12-26, the lead; `/var/tmp/tureen-step16/brief-wp358.md`):** three calls of the window's alone (`servers/signIn`, `servers/giveUpSignIn`, `servers/signOut`); the window opens the address, not the daemon, since in the Flatpak only the window can, through the portal; the dialog names the host the browser opens, and the sign-in server's site beside it where they differ (a finding of WP-357's review); a server's record carries `signIn`; a Client ID and a Client Secret in the editor; a run that meets a server signed out says where to sign in.
- **As built (2026-12-26, `e07d78c` `[arm]`, schema still 51):**
  - **The calls,** window-only and among those whose refused params are never quoted: `servers/signIn {id}` → `{site, opens}` (the sign-in server's site, and the address the browser opens; 150 seconds at most: the keyring's 120 and the finding's 30); `servers/giveUpSignIn {id}` → `{}`; `servers/signOut {id}` → `{revoked}`. A refusal is `SignInRefusedError` (-32078) with `{id, code}`.
  - **The address, which holds the sign-in's `state`,** passes from the engine to the answer of `servers/signIn` for the connection that asked, to the dialog, to the launcher; where the browser does not open, to a label and by a button to the clipboard. A test over a socket with three connections looks for it in the records all three read, the notices, the debug log, the tables, the keyring's values, the errors' words and the holder's files, and finds it in the asking connection's answer alone. A launcher's failure is told as yes or no, never in the desktop's words, which might quote the address.
  - **The record's `signIn`:** `{state, why, site, waiting, failed}`; absent for a stdio server, one with an `Authorization` header of its own, and one never signed in to that has not asked. **Why the last sign-in failed is kept in memory,** not in the row: a stranger's words are never written to the database and do not outlive a daemon's restart. Nothing of a tool, an agent or a command reads it.
  - **The window** (`src/widgets/mcp_servers.py`): the row **Sign-in** with its states and **Sign In…**, **Give Up**, **Sign Out**; `SignInDialog` ("Finding where to sign in…", then "Tureen will open {site} in your browser to sign in to {server}." and "{browser} signs in for {site}." where they differ, **Open Browser**); a second dialog with the address and **Copy Address** where the browser did not open; the expander **Sign-in client** with Client ID and Client Secret; the list's phrase "Asks you to sign in". `src/sites.py` (new, headless: how a site is named), so that the page imports nothing of the sign-in's modules. `directory.call_apart`: a lane of its own, so that a sign-in does not hold one of the window's two workers.
  - **A run that meets a server signed out:** the words end "Sign in to it in Preferences, under MCP Servers."
  - **The judge** once more at the end: "As expected."
  - **Not met, ruling 10 of the brief:** it asked that `tureen`'s listing of servers show the state. **No command lists servers** (the command's code reads them only for names, in rules). No command was added; the record has `signIn` for one that may come.
  - **Met in part, ruling 9, by older behaviour not changed:** a server remembered as speaking the newer protocol form is asked nothing as it starts, so once signed out its start in a run says done, its tools are offered, and the first call fails with the words. **A run that requires such a server is so not failed at its start** (read in the code, not tested). A server of the first form, or one not remembered, fails at the start as ruled. The page says both. For the user to say whether a required server signed out should fail a run's start in the newer form too.
  - **For the user:**
    - While a start is still finding, the row does not yet say "Signing in…": the dialog covers that time.
    - The words under the row after a sign-out stay until the next sign-in or sign-out, or the page closes; no timer.
    - Pressing Cancel while finding, where another window has a sign-in under way for the same server, can give that other one up.
    - Translations of 32 strings are the builder's; no speaker has read them.
  - **Not proved here, and the user's and the lead's to see:** a real browser; the portal in the Flatpak; a real keyring; a real hosted server; the page on a screen. `Gtk.UriLauncher` itself was never reached in a test (a test fails if it is).
  - **The real check this section asks, two hosted servers the user names and has an account with, natively and in the Flatpak, was not made:** it needs the user's servers and accounts, a browser, and the client document live at its address (GitHub Pages with its source set to GitHub Actions, and the branch merged). **The first of the two, 2026-12-29:** the document is live, and the user signed in to Notion's hosted server (`https://mcp.notion.com/mcp`), whose sign-in site says it takes client documents (`client_id_metadata_document_supported`). Still open: a second hosted server, and each in the Flatpak too (the Notion sign-in was made natively: its server is in the native store); the sign-in kept over a restart, renewed after the token ends (about 8 hours at Notion), and signing out.

### WP-359. An agent's run as a tool

By points 15 to 17.

- **What it builds:** the tool `run_agent` on Tureen's MCP server: `agent`, a name from the allowed list, and `task`. **Off,** and not listed, until an agent is allowed.
- **A long run:** a client that has the tasks extension is given a task. Any other is answered with the run's answer if it ends in time, else with its id, for `wait_agent_run` and `stop_agent_run` to follow, as a parent does its sub-agents.
- **What comes back:** the run's answer, how it ended, what it spent, and the files it changed by name; the whole answer under a handle where it is long.
- **What it may spend:** the agent's own limits and those for outside clients, the lower of each. **Never unlimited:** a client's session must have a number for its calls, and a time limit is set for such a run (30 minutes, **proposed**).
- **Its place:** a run of its own in the client's session, in the Activity window, with Stop and Revert as an agent's.
- **What it must keep:** no folder, model, tool, skill or rule that the person did not allow; a deny rule wins; guarded files, the sandbox and trust levels as in the window; one run at a time for each client; the client gone, the run stops, but for a task; the back door shut to Tureen's own agent.
- **Tests.** `test_mcp_server`, `test_mcp_policy`, `test_mcp_tools`, `test_mcp_bridge`, `test_mcp_http`, `test_agent_loop`, the conformance suite's server scenarios.
- **Done when,** proposed: a scripted client starts an allowed agent, polls it and gets its answer, by both ways; a command's question is not sent to the client; an agent not allowed is refused as one that does not exist.
- **Found before the build (2026-12-26, the lead, from a read-only study of the source at `76dd0d7`; `/var/tmp/tureen-step16/study-359-as-written.md`): three of this section's phrases do not hold in today's source as written. They are the user's to decide; the package is not begun without a word.** Everything else of it was found to need only contained changes (the tools defined in `src/mcp` alone and listed only while an agent is allowed; the profile `mcp` kept, a client's agent run told from its tool call by the run's kind; the agent's settings laid in the run's request, where a lower layer may only narrow; the folders those the person chose among the granted ones, at each folder's own trust; tasks in the newer protocol form, the run's id as the task's).
  1. **"A run of its own in the client's session."** A client's session is where each of its calls is a run, one at a time. An agent's run put there would be sent the session's earlier runs as its conversation, a second `run_agent` going on from the first; an answer "for this session" given in it would cover the client's later calls; one run could use up the session's count of calls; every other call of the client would wait behind it, `wait_agent_run` and `stop_agent_run` among them; and Stop and Revert on the Activity page act on the session's newest run, the agent's only until the client's next call. **The lead recommends a session of its own for each such run,** of origin `mcp`, titled with the client's name and the agent's, on the Activity window with Stop and Revert as an agent's. What that changes: the limits hold for each run, not for a client's runs together ("one run at a time for each client" is then kept by the server, not by the session); and **a long answer cannot come "under a handle"** the client's `read_result` reads, since a handle is good in its own session: `wait_agent_run` would give the answer in parts, by an offset.
  2. **Decision 16, "other questions go as an outside client's calls do today."** Who answers is decided for a whole run today (`askClient`), and one answer must cover every open question of a round. Sending a command's question to the window and a paid call's to the client in one run changes that rule of the engine, and a run that went on after its call was answered, or a task's, has no request of the client's to put a question on. **The lead recommends that Tureen's window answers every question of such a run,** whether the client can ask its own user or not; with no window to ask and no notification to send, the call is refused, as today.
  3. **Over HTTP: "the client gone, the run stops" and "the back door shut to Tureen's own agent."** In the newer form each request over HTTP is a connection of its own, so there is no "gone" to see; and over HTTP the token alone says who calls, a program Tureen's own agent started that holds the token being let in as any other (as `documentation/mcp-server.md` says under "Who is trusted"). **The lead recommends `run_agent` for `tureen mcp` alone at first,** not listed over HTTP, and said so on the page.
  - **Smaller, ruled by the lead unless the user says otherwise:** a task that begins with `/NAME` loads no skill in such a run (those words are the client's model's, not the person's); "in time" is the sub-agents' sixty seconds, six hundred at most; a run is refused where the number of calls resolved for it is unlimited.
- **Decided by the user (2026-12-26), each asked as a question with the lead's recommendation first:** (1) **a session of its own for each run,** so limits count per run and a long answer comes in parts by an offset; (2) **Tureen's window answers every question of such a run;** (3) **`run_agent` over HTTP too, with a lease** (the lead had recommended `tureen mcp` alone): a run started over HTTP, and not given as a task, is stopped when no wait for it arrives within a set time, and over HTTP the back door stays as open as the token, which the page says. The lead's rulings under the third: the lease is 120 seconds from the last `run_agent` or `wait_agent_run` answered for the run, over HTTP in both forms; a task's run is under no lease and is bounded by its limits and `tasks/cancel`; the `tasks/*` methods are answered over HTTP with the `Mcp-Name` check. The brief: `/var/tmp/tureen-step16/brief-wp359.md`.
- **As built (2026-12-26, `dfa10b5`, schema still 51):**
  - **The three tools** live in `src/mcp/agent_runs.py` alone, never in the registry: `run_agent {agent, task}` (a task of at most 32,000 characters; waits 60 seconds), `wait_agent_run {runId, seconds?, offset?}` (60 by default, 600 at most), `stop_agent_run {runId}`. Listed while at least one entry of the setting is allowed (its agent there and unchanged). The result: `runId`, `state`, `answer` (8,000 characters a part, then `more` and `offset`), `why`, `spent {inputTokens, outputTokens, cost}`, `changed`, `changedMore`; not ended: `state` working or waiting, `doing`, `next`.
  - **The setting `mcp_server.agents`:** a list of `{agent, folder, folders, updatedAt}`, at most 32 entries and 16 further folders each, paths absolute, each id a saved agent's when set or imported; the window's to set, an import waits for the window and is refused in words where the agent is not this computer's. **Nothing in the window sets it yet** (WP-360, which also replaces `updatedAt` by what was allowed). A built-in agent has no saved row and cannot be allowed.
  - **The run:** a session of its own, origin `mcp`, kind `agent`, titled by the client and the agent; the profile is `mcp`, told from a client's own call by the record's kind (`executor.client_agent`). The agent is laid as the command lays it, by `src/agent/laying.py`, which both now import; a setting of the agent's looser than the client profile's is left out (`tightened`). Refused where its tool calls would have no limit; `limits.max_minutes` is the lowest of the agent's, the profile's and 30; no limit is raised (`raises_nothing`). One run a lane, two in the daemon, tasks among them.
  - **Who is asked:** the window, always (`askClient` is never set); an unbound role's model and a question of an outside MCP server the agent uses are put to the window too. With nobody, refused.
  - **Over HTTP:** the lease is 120 seconds (`LEASE_SECONDS`) from the last `run_agent` or `wait_agent_run` answered, in both forms; in the first form a session's end also stops the run. On the bridge a connection's end stops it. A task's run does neither.
  - **Tasks** in the newer form: `server/discover` names the extension always; `tasks/get`, `tasks/cancel`, `tasks/update`; -32602 "Task not found" for another lane's or an unknown id; -32021 (HTTP 400) for a client that did not declare; over HTTP with the `Mcp-Name` check. A lane remembers an ended task an hour.
  - **Against ruling 20 of the brief, by ruling 17:** one old test's expectation changed (`server/discover` now names the tasks extension), and with no agent allowed the `tasks/*` methods answer their own errors in the newer form instead of "method not found". Nothing else a client sees changed with none allowed.
  - **The conformance suite's server scenarios:** the same lines before and after, "As expected."
  - **The fresh review (the lead's model, the diff against the brief, no report of the builder's, no tests): nothing serious.** It found no way for a client to get an agent, folder, tool, model or limit beyond what was allowed, to answer for its own run, to reach another lane's run, or to hang the daemon. **Mended before the commit, each with tests:** the person's own "Never" rules did not bind a client's agent run, since a run of the profile `mcp` read only the clients' rules: **now the deny rules of both hold, and the allow rules of the clients' alone** (`RuleDatabase.matching(own_denies=)`; a "Never" answered during such a run is written for clients, as before); `changed` could name a path outside the working folder with `..`: now relative under the working folder, by the further folder's last name under one of those, the base name alone for anything else; the lease's watcher could die for good after a failed stop; the three tools were callable where they were not listed (only un-granted entries): now listed exactly while callable.
  - **Left, for the user to weigh** (each goes on the MCP server page in WP-360):
    - **Each run has its own limits and its own cost budget, and a client may start one after another:** nothing caps what a client spends over a day.
    - **The thirty minutes are time worked:** a run that waits for an answer in the window waits as a question waits, uncounted, and holds one of the two places meanwhile.
    - **A recipe or a skill the agent names is read by name at each run:** one rewritten under that name, by the person or a program run as them, is what the next run uses, and the agent does not count as changed.
    - **A run under way is not stopped when its permission is taken back.** WP-360 is ruled to stop the runs of an entry removed from the list; HTTP switched off or the token renewed leaves a task's run going to its bounds (Stop in the Activity window).
    - **An entry outlives its grant:** a folder granted again later, or a parent of it, makes the entry good again at the trust that folder then has.
    - **An allowed agent whose folder is no longer granted** is told to the client in words of its own (ruling 6): the one case where a client learns more than "no such agent", and only of an agent the person allowed.
    - **The engine's own words of a refusal or a failure reach the client whole** and can name the folder's path.
    - **A start the engine refuses** (a model not allowed) leaves a refused session in the Activity window.
    - **In the newer form a lane is the name a client gives, on the bridge as over HTTP, and the two share it:** something with the token that gives a bridge client's name can wait for, read and stop that client's runs. The refusal of a second `run_agent` tells the run's id.
    - **In the first form over HTTP** a client that drops its stream during a wait is not seen: that wait runs on, up to 600 seconds, before the lease begins.
    - After the last entry is removed, a client with a run under way or remembered can still call `wait_agent_run` and `stop_agent_run`, though they are no longer listed (so that it can stop its run).
    - A failed cancel is not tried again by itself on the bridge or for a task: the next stop, `tasks/cancel` or close does.
  - **Not tested:** a run ended by its minutes (only the figure 30 is held); a sub-agent of such a run asking the window; the guarded files and the sandbox inside such a run (they are the agent loop's own, unchanged); a run started through one door and waited for through the other; a cost in the result; more than 200 changed files by real writes (the list is patched). No real client and no real model here: the real check is WP-360's.
  - **`tests/test_mcp_agent_runs.py` (117 tests) is new in `tests/run_core.py`.**

### WP-360. Letting a client start an agent

- **What it builds:** on the **MCP Clients** page, **Agents**: each saved agent allowed, its working folder and further folders, and in one sentence what a client could so do, its tools for files and commands named.
- **The question in the window** says which client's run asks, on the card and in the notification.
- **An agent changed after it was allowed** in a way that widens it, more tools or another model, waits to be allowed again. **Proposed.**
- **The pages:** [MCP server](../../../documentation/mcp-server.md), whose promise is written anew, exactly; an example with Claude Code.
- **The real check:** Claude Code starts an agent on a scratch folder, by both ways, and one of its commands is answered in Tureen's window.
- **Tests.** The Preferences page's, `test_mcp_documentation`, `test_mcp_runs_view`, the settings file's, `test_i18n`.
- **Done when,** proposed: an agent allowed, widened and allowed again; one removed from the list is gone from the client within a minute.
- **Settled at the start (2026-12-26, the lead; `/var/tmp/tureen-step16/brief-wp360.md`):** an entry keeps what was allowed, not when; widened waits, any other change leaves it offered; removing an entry stops the runs it started; the row's sentence is made from the agent's tools as the registry knows them; the question's card and notification name the client and the agent from names the server itself writes; the MCP server page is written so that every sentence is true with nothing allowed and with an agent allowed, and says each point the fresh review of WP-359 left.
- **As built (2026-12-26, `2cdf79a`, schema still 51):**
  - **An entry of `mcp_server.agents`:** `{agent, folder, folders, allowed: {tools, runs, models, skills, recipes, subagents}}`. `runs` is the models that run the agent, its target and each role's, compared exactly; `models` its allowed list (`*` where it has none), compared by cover; `skills` is `*` where its run has skills, `!NAME` for one switched off, `NAME` for one named. `src/agent/allowance.py` (headless) makes it, compares it (`beyond`) and says how an entry stands.
  - **Widened, and so waiting:** a tool not allowed, one the default gains later included; another model to run it or one of its roles, **also for an agent that may use every model** (the lead's mend: as first built, an agent with no allowed list could have its model changed to any other and stay offered); a model more on its list; skills switched on, one no longer off, one newly named; a recipe more, while it starts sub-agents; sub-agents switched on. Not widened: its name, description, instructions, thinking, a limit, anything taken away. An agent with no model of its own runs on the orchestrator role's, and a change of that role does not count.
  - **The page:** the group **Agents** on MCP Clients (`src/widgets/mcp_agents.py`), a row for each entry with its sentence ("A client can have it read files (ls, find, grep, read) and change files (write, edit) in FOLDER."), then where they hold "In this folder it changes files without asking you." (a tool that changes files, git among them, in a folder granted to write without asking) and "A command that runs contained with the network off is not asked about."; a warning in its place for an entry widened (with what is new, and **Allow Again**), its agent gone, a folder no longer granted, tool calls without a limit, a model clients may not use. **Allow an Agent…**, **Edit…**, **Remove**. One new call, the window's alone, `agents/forClients`, gives each entry as it stands from one reading.
  - **Taking the permission back:** removing an entry stops the runs it started, tasks' among them, as soon as the change is told, with "It was stopped, as the user no longer lets clients start this agent."; a failed stop is tried again after 20 seconds.
  - **How a change reaches a client:** `run_agent` computes the offer at every call, so a removed or widened agent is refused at once. Tureen sends no list-changed notice (as for a tool switched off on the page): a client sees the shorter list when it asks again, which the newer form tells it to do within 60 seconds and the older form does not. **So "gone within a minute" holds for the refusal in both forms, for the list only in the newer.**
  - **The question in the window:** "{client} started {agent}, which asks:" above the card, "{client}: {agent} asks" in the notification, from `startedFor: {client, agent}` in the run's request, written by the MCP server from the lane and the entry, 40 characters each, never from the client's arguments.
  - **The pages:** `documentation/mcp-server.md` has a new part "Starting an agent" (what a client can and cannot do, the three tools' table held to the source, who is asked, how long a run lasts, the lease, tasks, what counts as changed, runs under way, an exchange the page's test runs) and says each point WP-359's review left; Claude Code's part has six steps to allow an agent and start it, with the commands the page had already; `agents.md`, `planning.md`, `os-agent.md`, `skills.md`, `settings-file.md`, both READMEs follow.
  - **Mended on the way:** the setting refused any write while it named an agent since deleted, so one deleted agent would have blocked every change of the list.
  - **For the user:**
    - **A row can look startable and still be refused as it starts** where the agent's own allowed list leaves out its own model, or a role's model is not among those clients may use: the row judges the agent's own target against the clients' list and nothing more.
    - **Two windows writing at once:** each write reads the list just before and changes its own entry, so a stale page drops nothing; between that read and the write another window's write can still be lost, as `settings/set` has no compare-and-set.
    - **The confirmation of an imported settings file** shows `mcp_server.agents` as raw JSON, long now.
    - **The built-in Small Model agent cannot be allowed** (it has no saved row), with no word about it on the page.
    - The steps for Claude Code on the page were not tried with Claude Code.
    - Translations of some sixty strings in WP-359 and WP-360 are the builders'; no speaker has read them.
  - **Not tested:** a sub-agent's question under the same words; the words above a plan's question or an options question (the same code as the tested card).
  - **`tests/test_agent_allowance.py` is new in `tests/run_core.py`.**
- **The real check (2026-12-26, the lead, on `2cdf79a`):** harness `/var/tmp/tureen-step16/real/check_agent_tool.py` with `run-agent-tool.sh`, inside the Flatpak build folder on a scratch store and a scratch project, `gpt-5.4-mini` on OpenAI, three runs of it, about 4 cents in all. **A scripted client stood for Claude Code** (the tests' own client, which checks every message against the protocol's schema), and a window's connection answered as a person pressing a button; Claude Code itself and Tureen's real window were not used.
  - **Nothing allowed:** 8 tools; `run_agent` is an unknown tool.
  - **One agent allowed** (read, write, edit and shell, in a folder at Ask Before Writing): 11 tools; the description names the agent with its own description; an agent not allowed and a name that does not exist are refused in the same words.
  - **By the line, the first form, a plain call:** the agent wrote `NOTES.md` after the window was asked "Allow Write File to change …/NOTES.md?" and allowed it once; then asked to run the task's command, said to run "on this computer, not contained" (the scratch engine was given the mode a daemon has with containing switched off, since no sandbox starts inside the build folder). **In one run the model added a filter to the command, the stand-in window refused it, and the answer said the command could not be run; in the next the command was the one named, the window allowed it once, and the answer gave its first line, "60 items worth 1560.90".** The result came within the first wait (7 to 9 seconds): state completed, tokens spent, `changed: NOTES.md`. No cost was in `spent`.
  - **Over HTTP, the second form, a task:** answered at once with the task (`working`, a poll time of 5 seconds, kept an hour); `tasks/get` gave `completed` with the answer after 5 seconds; no question, as the task only read. The same task asked for under another client's name: "Task not found".
  - **The entry removed:** 8 tools again, `run_agent` unknown.
  - **Each run a session of its own,** titled "MCP: Claude Code (scripted): Larder Keeper".
  - **Not checked for real:** Claude Code itself; the page in Preferences on a screen; a card and a notification in the real window; a command contained; the lease's 120 seconds; a run stopped from the Activity window and reverted; the Flatpak as installed.

## Stop and look

The user's, after WP-356. It holds at least:

1. Fast in a chat on OpenAI, and the reply's figures.
2. Low and High detail on the same question.
3. A PDF asked about on Anthropic, its marks opened; a question to the library.
4. Zero retention on each gateway, with a model that has no such provider.
5. A ceiling under a model's price, and a fallback that answers.
6. The balances, against each company's own page.
7. A model loaded in LM Studio at a size, reloaded at another, and unloaded.
8. Every sentence that speaks of money or privacy.

**For the user at this stop (2026-12-26, the lead).** WP-345 to WP-356 are built and pushed; nobody has looked at any of it on a screen. Beside the eight above:

- A. **The citation mark's drawing** (WP-351): a numbered mark after each cited text that opens the quoted words. Put to the user at the package's start, no word against.
- B. **A model over the ceiling that has a cheaper fallback** still says "requests to it will be refused" (WP-353).
- C. **A PDF and a fallback that reads none:** OpenRouter leaves the file out for such a model without a word (WP-353). Nothing warns.
- D. **A comma in a ceiling is a decimal point:** "1,000" is 1 (WP-353).
- E. **Who may ask what is left on an account:** a reader's call, so a command Tureen's own agent ran may (WP-354).
- F. **The Account part** stands above the switches in the host editor and pushes them down as its figures arrive (WP-354).
- G. **After a failed Reload the old copy is gone** (WP-355).
- H. **A Vercel model's entry says `zdr` and `no_training`** of its providers; a warning before a privacy refusal could be built from it as the region's is (WP-352). Not built.
- I. **Two places decide whether a model cites** (WP-351), and the other four points left from its review, under that package.
- J. **Phase after a model change, and an own agent with Fast refused on import** (WP-345, WP-347): under those packages.
- K. **The trigger `module` of the package checks** should be given for any package that changes an import line under `src/`, not only one that adds a module: three packages were caught by CI or by the lead for it. Whether the README's table should say so is the user's.
- L. **Lists kept by hand that the builders missed in this set,** each found by the lead's checks or CI and mended: the views' provider names (`test_architecture`), the scripted OpenAI host's count, the migrations' count (`test_upgrade`), the client's deadlines (`test_client`), the wire fields a response's details leave out (`test_settings`), the model-updates markers' place.
- M. **The protocol page under `docs/`** does not yet name the host's new fields, `hosts/account`, `models/load` or `sessions/countTokens`.

## Stop and look, MCP

The user's, after WP-360. It holds at least:

1. A hosted server signed in to, used in a run, and signed out of; the same in the Flatpak.
2. A run that meets a server signed out.
3. An agent allowed to a client, with a folder, and started from it.
4. A command's question of that run, answered in the window, and one left without an answer.
5. The run stopped from the window, and its changes reverted.
6. The words on both pages that say what a server or a client may do.

**For the user at this stop (2026-12-26, the lead).** WP-357 to WP-360 are built and pushed; nobody has looked at any of it on a screen, no hosted server was signed in to (one was on 2026-12-29: A), and no real client started an agent. Beside the six above:

- A. **Before a first real sign-in:** GitHub Pages switched on for the repository with its source set to **GitHub Actions**, and the branch merged, so that the client document is live at `https://jackrabbithanna.github.io/tureen/oauth/client.json` (WP-357). **Done on 2026-12-29:** the workflow `pages.yml` failed on `main` on 2026-12-27, Pages being off, and ran green by hand on 2026-12-29; the user then signed in to Notion's hosted server. What is left of the real check is under WP-358.
- B. **The real check of signing in is the user's** (WP-358): two hosted servers the user has accounts with, natively and in the Flatpak, a real browser and the real keyring.
- C. **The three decisions of 2026-12-26 on an agent's run as a tool** are built as answered (WP-359): a session of its own, the window answers everything, over HTTP too with a lease of 120 seconds. **Over HTTP the token alone says who calls,** so a program Tureen's own agent started that has the token can start an allowed agent; the page says so.
- D. **Nothing caps what a client spends over a day:** each run has its own limits and budget, and a client may start one after another (WP-359).
- E. **Your own "Never" rules bind a client's agent, your "Always" rules give it nothing** (WP-359, the lead's ruling after the review). Whether an "Always" of yours should hold for an agent you allowed is yours to say.
- F. **The thirty minutes are time worked;** a run that waits for your answer holds one of the two places meanwhile (WP-359).
- G. **Removing an agent from the list stops its runs; switching HTTP off or renewing the token does not** stop a task's run, which goes to its bounds or to Stop in the Activity window (WP-360).
- H. **"Another model" waits also for an agent that may use every model** (WP-360, the lead's mend); an agent with no model of its own follows the orchestrator role without counting as changed.
- I. **A recipe or a skill rewritten under the name an agent has** is what its next run uses, without the agent counting as changed (WP-359).
- J. **A list a client holds:** Tureen sends no list-changed notice, so an older-form client that never asks again keeps showing an agent that is refused when called (WP-360).
- K. **A required server that is signed out does not fail a run's start in the newer protocol form** (WP-358, older behaviour): its first call fails with the words instead.
- L. **No command lists servers,** so the sign-in's state is in the window alone (WP-358, ruling 10 not met).
- M. **A company's own sign-in server on a private address is refused** (WP-357, ruling 17).
- N. **The row's two sentences on asking** (WP-360): files in a folder granted to write without asking, and a contained command with the network off, in any folder. To read on a screen.
- O. **Two tests that raced on CI and never here were mended** (`836dd8d`: the compact dialog's on ARM, the search provider's stand-in). The closing `[arm]` run, on `b4aab7a`, was green on every job, ARM among them.
- P. **Lists kept by hand that the builders missed in this set,** each found by the package checks and mended before a commit: the `mcp_servers` table's text (`test_settings_store`); every other was named in the briefs.
- Q. **The protocol page under `docs/`** does not yet name `servers/signIn`, `servers/giveUpSignIn`, `servers/signOut`, `agents/forClients`, a server's `signIn`, or a run's `startedFor`.
- R. **The points left under each package** (WP-357 nine, WP-358 four, WP-359 twelve, WP-360 six) are in their "As built" parts above.

## Left out of this step

| | Matter | Why |
| --- | --- | --- |
| 1 | Sound, speech and video, on every host | Decision 1. Row E9 |
| 2 | Google Gemini's half-price tier, office files, page fetching | Decision 4 |
| 3 | Signing in to OpenRouter through the browser | Not taken |
| 4 | Ollama's cloud search, balance and making a model | Decision 7. Row E12 stays |
| 5 | Downloading a model in LM Studio | Not taken |
| 6 | Batches at half the price | Results may take a day, which suits neither a chat nor a run |
| 7 | The companies' own code tools, file stores, stored conversations and hosted agents | They keep what is sent, and most repeat what Tureen does here |
| 8 | Tool search by the host | `find_tools` does it on every host |
| 9 | Bedrock, Vertex AI, Foundry, and sign-in without a key | Each needs an account to test with |
| 10 | A decision on an Anthropic host; the gateways' own decisions endpoints | No probabilities on the first; small, and can wait |
