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

### WP-346. What no page settles, measured

A script in `experiments/wp346/`, with its results, on the cheapest models, before anything is built on them:

- **OpenAI:** which models take `fast` and `text.verbosity`, and what one that does not says; each with `store: false`; whether the count matches `input_tokens` for text, tools and an image, and how long it takes.
- **Anthropic:** whether changing the speed within a run ends the cache or drops thinking; how citations come in a stream, beside tools and carried thinking; whether a changed `ttl` in the middle of a run loses the cache.
- **OpenRouter and Vercel:** the words of a refusal where no provider is left, for privacy, region and price; whether the fields hold for images and embeddings; whether a fallback goes with `require_parameters` and with carried reasoning.
- **LM Studio,** on the test server: what a load does where the model is loaded already; whether a chat request loads a second instance; how long a load may take.

### WP-347. Fast, on OpenAI and Anthropic

- **What it builds:** **Speed**, Standard or Fast, in a chat's options and an agent's session, shown only for a model that has it; `service_tier` on OpenAI, `speed` on Anthropic.
- **The price is said beside it:** about twice the price, and that no cost budget counts it on these hosts.
- **What served it** is in the reply's figures, as the host says: a request may be downgraded.
- **What it must keep:** Standard sends what is sent today, so that a tier set in the person's OpenAI project still holds; a change of model to one without Fast goes back to Standard and says so; sub-agents and summaries run at Standard unless their own agent says otherwise. **Proposed.**
- **Tests.** Both types' own, `test_chat_run`, `test_agent_loop`, `test_agent_subagents`, the options panel's, saved agents', recipes', `test_i18n`.
- **Done when,** proposed: a scripted downgrade is shown as Standard; a 429 for Fast alone is sent once more at standard speed (F); a recipe that names Fast is refused in words.

### WP-348. How long replies are, on OpenAI

- **What it builds:** **Reply Detail**, Automatic, Low, Medium or High, in a chat's options and an agent's session, sent as `text.verbosity`. Automatic sends nothing.
- **Beside a schema** both go in the one `text` object.
- **What it is not:** no words added to the prompt for hosts that have no such field.
- **Tests.** The type's own, `test_chat_run`, the options panel's, saved agents', `test_i18n`.
- **Done when,** proposed: each value is in a scripted request, beside a schema too, and a model that takes none is not offered it.

### WP-349. An exact count, on OpenAI

- **What it builds:** a provider may count a request before it is sent (`count`, and a flag of `Capabilities`), as WP-252 was planned.
- **When it is asked for:** on a run's or a chat's first request where it holds a picture or a PDF, and whenever the estimate is at or over the share that counts as nearly full. Elsewhere the estimate stands, corrected by the last reply.
- **On demand:** the composer's estimate has **Count Exactly**, which sends the draft to be counted, and says so.
- **What it must keep:** a count that fails or is late leaves the estimate, and nothing is said; nothing typed is sent to be counted unasked.
- **Tests.** Where the measure is tested, `test_agent_summary`, `test_chat_run`, `test_chat_view`, the type's own, `test_i18n`.
- **Done when,** proposed: a count under the share stops a summary the estimate would have made, and one over it brings one; a late count changes nothing.

### WP-350. A cache kept for an hour

- **What it builds:** the switch of H. With it on, an agent's run marks its requests `"ttl": "1h"`.
- **Why:** a run that waits more than five minutes for an approval, a long command or a sub-agent loses its cache, and pays to write all of it again.
- **What it says:** writing costs 2 times the input's price and not 1.25, so it pays only where a run waits. The figures show what was written for an hour.
- **What it must keep:** a change of the switch reaches the next run and never one at work; a chat, a summary and a request sent once keep five minutes.
- **Tests.** The type's own, `test_agent_loop`, the host editor's, the schema's, `test_i18n`.
- **Done when,** proposed: every marker of a scripted run holds the hour, none of a chat does, and with the switch off the bytes are today's.

### WP-351. Citations, on Anthropic

- **What it builds, documents:** a PDF attached to a chat, or sent by a recipe, is sent with citations on. The reply's text gets a numbered mark where it cites, which opens the quoted words with the document's name and page.
- **What it builds, the library:** the passages of a [knowledge](../../../documentation/knowledge.md) search go to a Claude model as `search_result` blocks, so the answer says which passage it used. Tureen's list of sources stays, with those cited marked.
- **Kept with the reply** as places in its text, so that they are there after a restart, in an export and in `tureen history`.
- **What it must keep:** a schema and citations never in one request; a citation's words are the document's and are shown as plain text; a reply cited is sent back so that carried thinking still holds (measured in WP-346); every other host is sent what it is today.
- **What it is not:** no citations for a file an agent's tool read.
- **To settle at its start:** how the mark looks, with WP-318's links, put to the user as a drawing.
- **Tests.** The type's own, `test_chat_run`, `test_chat_view`, `test_timeline`, knowledge's, the export's, `test_i18n`.
- **Done when,** proposed: a scripted reply with two citations into a PDF and one into a passage shows three marks, each opening the right words, after a restart too.

### WP-352. Privacy and region, on the gateways

- **What it builds:** on a host of either type, **Only providers that keep nothing** and **Only providers that do not train on requests**; on Vercel, **Region** too: Any, or one of those listed. Sent with every request that takes them.
- **A refusal is explained:** no provider for this model with these switches; or Vercel's own words that zero retention needs credits.
- **What it says of itself, exactly:** what the company promises and what it does not: Safety Retention on OpenRouter, and that Vercel receives the request nearest the person whatever the region.
- **What it must keep:** `require_parameters` stays; with a switch on, no request leaves without it, a summary, a title, an image, an embedding and a decision among them. Where a kind of request cannot carry it, that request is refused and not sent.
- **Tests.** Both types' own for each kind of request, the host editor's, the host calls', the schema's, the settings file's, `test_i18n`.
- **Done when,** proposed: a test that lists every kind of request a gateway type makes finds the switches in each, or the refusal.

### WP-353. A price ceiling and fallback models

- **The ceiling, on OpenRouter:** C's two figures, sent as `provider.max_price`. A model whose listed price is over it is marked in the picker; a request refused for it says so and leads to the host's row.
- **Fallbacks, on both:** D's list, sent as `models`. **A reply another model gave says so,** as after a refusal ([WP-245](step-10.md#wp-245-anthropics-refusals)), and nothing of it is carried back to the first.
- **What it warns of:** a paid model after a free one; one that costs more, takes no tools or has a smaller context than the first.
- **What it must keep:** privacy, region and the ceiling hold for a fallback too; an agent's run is offered only fallbacks that call tools; the context is measured by the smallest of them.
- **To settle at its start:** whether a fallback holds for the next request of a run, or each begins again with the first.
- **Tests.** Both types' own, `test_chat_run`, `test_agent_loop`, the Model Manager's, the cost's, `test_i18n`.
- **Done when,** proposed: a scripted fallback is named on the reply and priced as itself; a request over the ceiling is not run.

### WP-354. What is left on the account

- **What it builds:** in the host's editor, and by `tureen` for a host: on Vercel the balance and what was spent; on OpenRouter what the key has spent, by day, week and month, and what is left of its limit. The account's own balance is shown only where the key may read it.
- **Asked for when it is looked at,** and by a button. Never by itself in the background.
- **What it must keep:** a key's limit is never called the account's balance; a figure that could not be read is said to be unknown and never shown as nothing.
- **Tests.** Both types' own, the Host Manager's, the lists of calls and commands, `test_i18n`.
- **Done when,** proposed: a scripted key with a limit, one with none and one refused the balance are each said rightly.

### WP-355. LM Studio's models loaded and unloaded

- **What it builds:** **Load** and **Unload** in the Model Manager for an LM Studio host, with what is loaded shown as on Ollama, its context beside it.
- **The context size** is the one the person gives on the model's page ([WP-323](step-14.md#wp-323-a-context-size-the-person-gives)). On LM Studio it so becomes the size it is loaded with, where WP-323 only tells Tureen.
- **Loaded already at another size:** the page says so and offers **Reload**. A request never reloads a model by itself: somebody else may be using it. **Proposed.**
- **What it must keep:** a model at work in Tureen is not unloaded (`models.reserved`, `busy`); a load can take minutes, is shown and can be left; an older LM Studio without these calls shows no buttons.
- **What it is not:** no download, no `ttl`, none of the load's other options.
- **Tests.** The type's own, the Model Manager's, `test_agent_context` or where `window` is tested, the engine's model calls, `test_i18n`.
- **Done when,** proposed: a scripted model is loaded at 32,768, shown as loaded with it, and the checks go by it; one in use refuses to be unloaded.

### WP-356. The real check and the user's pages

- **The check:** one real request for each package on the cheapest model that has it, with what it was charged. Fast on Anthropic needs Opus 5.5 at least, and is put to the user before it is spent. LM Studio on the user's test server.
- **The pages:** [hosts and providers](../../../documentation/hosts-and-providers.md), its table of what each type supports and **What each company keeps and sees**, which has no part on OpenAI, OpenRouter or Vercel today; [chats](../../../documentation/chats.md); [agent runs](../../../documentation/agents.md); `model-updates.md`.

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

### WP-358. Signing in from the window

- **What it builds:** on the server's page in Preferences, **Sign In…**, which says which site will open and then opens it in the browser; the state, **Signed in**, **Signed out** or **Sign in again**; **Sign Out**, which also takes the token back where the server lets it.
- **Only a person starts it,** from the window. A run or a command that meets a server signed out goes on without it, or fails where the server is required, and says where to sign in.
- **In the Flatpak** the browser opens through the desktop's portal. Hosted servers become of use there, where only HTTP servers are.
- **The pages:** [outside MCP servers](../../../documentation/mcp-client.md), and how to give a server that takes no unknown client an id of one's own.
- **The real check:** two hosted servers the user names and has an account with, natively and in the Flatpak.
- **Tests.** `test_mcp_servers_page`, `test_mcp_runs`, `test_mcp_client_documentation`, the lists of calls and commands, `test_i18n`.
- **Done when,** proposed: a scripted server is signed in to, used by an agent, signed out of and refused; a sign-in left in the browser can be given up.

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

### WP-360. Letting a client start an agent

- **What it builds:** on the **MCP Clients** page, **Agents**: each saved agent allowed, its working folder and further folders, and in one sentence what a client could so do, its tools for files and commands named.
- **The question in the window** says which client's run asks, on the card and in the notification.
- **An agent changed after it was allowed** in a way that widens it, more tools or another model, waits to be allowed again. **Proposed.**
- **The pages:** [MCP server](../../../documentation/mcp-server.md), whose promise is written anew, exactly; an example with Claude Code.
- **The real check:** Claude Code starts an agent on a scratch folder, by both ways, and one of its commands is answered in Tureen's window.
- **Tests.** The Preferences page's, `test_mcp_documentation`, `test_mcp_runs_view`, the settings file's, `test_i18n`.
- **Done when,** proposed: an agent allowed, widened and allowed again; one removed from the list is gone from the client within a minute.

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

## Stop and look, MCP

The user's, after WP-360. It holds at least:

1. A hosted server signed in to, used in a run, and signed out of; the same in the Flatpak.
2. A run that meets a server signed out.
3. An agent allowed to a client, with a folder, and started from it.
4. A command's question of that run, answered in the window, and one left without an answer.
5. The run stopped from the window, and its changes reverted.
6. The words on both pages that say what a server or a client may do.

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
