# Step 21: one connection for a run on a ChatGPT plan

Begun as a plan on 2026-12-28. This page cuts step 21 of the [development plan](README.md) into packages, WP-404 to WP-408. **The build has not begun:** the user's word was to write this page only. The user makes the branch, `step-21`. The next number is WP-409.

It follows from the live testing of the ChatGPT host of [step 19](step-19.md), and from [a trial the user ran on their own plan](../experiments/ws-trial/trial.py).

| Part | What it holds |
| --- | --- |
| [What the user asked for](#what-the-user-asked-for) | The step, in a few lines |
| [Decided on 2026-12-28](#decided-on-2026-12-28) | What the user decided |
| [What was found](#what-was-found) | The trial's figures, and what they mean for real runs |
| [What the source has today](#what-the-source-has-today) | What the packages build on |
| [How it is built](#how-it-is-built) | The lead's proposals, which stand unless the user objects |
| [The packages](#the-packages) | WP-404 to WP-408 |
| [Stop and look](#stop-and-look) | What the user tries, after WP-407 |
| [Later, perhaps](#later-perhaps) | What is left out |
| [Risks](#risks) | What may go wrong |

## What the user asked for

- A run on the ChatGPT host uses less of the plan, by letting OpenAI reuse what it has read before (its prompt cache).
- One WebSocket is kept open for this, and each request still holds the whole conversation: the way the trial calls `ws-full`.

## Decided on 2026-12-28

| # | Decided |
| --- | --- |
| 1 | **The whole conversation is sent each time** (`ws-full`), not only what is new (`ws`). |
| 2 | **The connection is also kept for some minutes after a run,** for the session's next one. |
| 3 | **Chats are included,** not agents alone. |
| 4 | **The branch is `step-21`,** made by the user. |
| 5 | **This page first.** The build waits for the user's word. |

## What was found

### The trial

Run by the user on their plan on 2026-12-28 with `gpt-6.3-astra`: one invented task of six replies, three ways, with Tureen's own tool definitions. [The figures](../experiments/ws-trial/out/20261228-133739-plan.json).

| Way | Cached from the second reply on | Cached in all | Middle reply | Sent |
| --- | --- | --- | --- | --- |
| `http`: a request for each reply, as today | 24 to 31% | 28% | 3.1 s | 294 KB |
| `ws-full`: one WebSocket, the whole conversation each time | 92 to 93% | 85% | 3.1 s | 294 KB |
| `ws`: one WebSocket, only what is new | 92 to 93% | 85% | 3.0 s | 232 KB |

- **Over HTTP the same 3,712 tokens were found each time,** whatever the conversation had grown to.
- **The open connection is what matters.** Sending only what is new made no difference to the cache, the tokens counted or the time.
- **Over an API key HTTP is enough:** the same requests cached 92 to 93% there (`gpt-6-luna`). The fault is the plan's route, not Tureen's requests. A `prompt_cache_key` did not help (`9ca241d`).

### What it means for real runs

Estimated from the three runs of the user's Game of Life session, in credits. The rates are those of OpenAI's [rate card for Enterprise and Edu](https://help.openai.com/en/articles/20001106-codex-rate-card), read on 2026-12-28: 200 a million input tokens, 10 cached, 1,000 output. A Plus or Pro plan may count otherwise.

| Run | Replies | As it ran | Connection ends at each wait for the person | Kept for the whole run | Kept ten minutes more |
| --- | --- | --- | --- | --- | --- |
| First | 32 | 155 | 44 | 28 | 28 |
| Second, 25 minutes later | 4 | 33 | 10 | 10 | 10 |
| Third, 2 minutes later | 5 | 46 | 21 | 12 | 4 |
| **All** | 41 | **234** | **74** | **51** | **43** |

- **The connection must outlive an approval card.** The first run waited for the person five times, once for 83 seconds.
- **In a short follow-up run nearly all of the cost is its first reply.** That is what decision 2 saves.

### What OpenAI's guide says

Read on 2026-12-28 in [WebSocket mode](https://developers.openai.com/api/docs/guides/websocket-mode) and the [preview limitations](https://developers.openai.com/siwc/token-sharing-open-source/preview-limitations) of plan use.

- The address is `wss://api.openai.com/v1/responses`. A request is an event `response.create` with the body HTTP takes, but for `stream`. The reply's events are those of HTTP.
- A connection lasts 60 minutes at most. Past that a request is refused with `websocket_connection_limit_reached`.
- Errors come as events with a `status`, not as HTTP answers.
- The limitations allow a WebSocket on a plan and name no further bound.

**Not known:** how long the cache holds while nothing is sent; whether a new connection finds what an old one cached; how large one request may be; whether a connection outlives the access token it was opened with.

## What the source has today

Read on `step-20` at `4453e41`. To be read again when a package starts.

- **Each reply is a request of its own.** `ChatGPTProvider._reply` (`src/providers/chatgpt.py`) goes through `Transport.stream_lines` (`src/providers/transport.py`), which makes and ends a libsoup session each time.
- **The parser needs no change.** `functions.Round` read the trial's WebSocket events as they came.
- **Permission lasts for a stretch.** `plans.Access` (`src/engine/plans.py`) belongs to one stretch of a run, and each wait for the person ends a stretch. The connection has to be kept elsewhere.
- **Every request is checked** before it is sent and as it is read (`guard`): the permission, the registration, the model. The token is read from the keyring for each (`Sessions.authorization`).
- **Sign Out cancels what is under way** (`_Entry._cancel`, `src/chatgpt_sessions.py`). It knows of requests, not of a connection at rest.
- **An error's kind is worked out from HTTP's status.** `_Request.failure` calls an error in an event `ANSWER` and not `STATUS`, and the way back for a refused `prompt_cache_key` looks for `STATUS`.
- **libsoup 3 has WebSockets,** so nothing new is bundled. It takes messages of 128 KiB at most unless told otherwise, and it needs a main loop that runs, also while nothing is asked, to answer the server's pings.

## How it is built

| | Matter | Proposed | Why |
| --- | --- | --- | --- |
| a | Whose connection | One for a chat, one for an agent's run, and one for each sub-agent | Each has a conversation of its own |
| b | Who keeps it | The daemon, beside the sign-in it was opened with, for the session and not for the stretch | A wait for the person ends a stretch |
| c | Who reads it | One thread of the daemon for all of them. The run's worker waits for its events | Pings are answered while a tool works or a card waits |
| d | How long it rests | 15 minutes in a run that waits, 10 after a run. Constants, settled by WP-404 | Long enough for a person, not for a day |
| e | When a new one is opened | After 55 minutes, where the token was renewed since, or where it is found closed before a request is sent | OpenAI's limit is 60 minutes, a token's life one hour |
| f | A reply that breaks off | It fails, as today. A request that may have been taken is never sent twice | It may have been paid for |
| g | Where no WebSocket can be opened | HTTP, as today, for the rest of that run | Some networks block them |
| h | What an open connection permits | Nothing. Permission, sign-in and the plan's limit are checked for each request, and Tureen asks before each run | Step 19's rules stand |
| i | How many may rest | Eight. The one unused longest is closed first | A person has a few sessions at work, not dozens |
| j | What is recorded | A line in `daemon.log` when one opens and closes, with the reason, its age and how many requests it carried | To see that it works. Never contents, tokens or account names |

**It closes** when its rest is over; at Stop, Sign Out and Delete Host; when the host is changed; when the session is deleted; when the window or command that started the run goes, unless the run may continue without it, and then when that run ends; and when the daemon ends. A sub-agent's closes when the sub-agent has ended.

**Stays on HTTP:** Quick Ask, summaries and compacts, **Generate Text**, the model list, and every other host.

**No new setting, and no new string is expected.**

**Weighed and not proposed**

- **Sending only what is new** (`ws`). It needs `ws-full` as its way back, and it goes wrong without a word where Tureen rewrites the conversation, as Compact does. It gained nothing in the trial.
- **One connection for all agents of a run** (OpenAI's `stream_id`). Fewer connections, but a loss breaks every agent's reply at once.

## The packages

| Package | What | Size |
| --- | --- | --- |
| [WP-404](#wp-404-how-long-a-kept-connection-helps) | How long a kept connection helps, measured | S |
| [WP-405](#wp-405-websockets-in-the-transport) | WebSockets in the transport | M |
| [WP-406](#wp-406-a-run-on-one-connection) | A run on one connection, an agent's or a chat's | M to L |
| [WP-407](#wp-407-kept-for-the-next-run) | Kept for the session's next run | S to M |
| | **[Stop and look](#stop-and-look)** | |
| [WP-408](#wp-408-the-pages-and-the-last-checks) | The pages and the last checks | S |

**Order.** As numbered. WP-405 needs nothing of WP-404, so it can be built while the user's figures are awaited. The times of point d wait for them.

**Rules for every package**

- **The plan is the user's to spend.** No agent sends a request on it. Checks on an API key use the cheapest model and invented prompts.
- **Tests use a local server** and invented credentials, never the keyring or the data folder of the person.
- Tests are run as [How the tests are run](README.md#how-the-tests-are-run-since-2026-12-24) has it.

### WP-404. How long a kept connection helps

- **What it builds:** a second mode of [the trial](../experiments/ws-trial/trial.py), `--waits`. No product code.
- **On the plan, run by the user:** one connection with two replies at once, then one after 90 seconds, one after 5 minutes and one after 15 minutes, then a new connection with the same conversation. Six requests, about 80,000 input tokens and 25 minutes.
- **On an API key, run by the lead,** for some cents: requests of several megabytes with images, eight connections at once, and what the server says when a connection is closed on it.
- **Done when,** proposed: point d has a measured figure, and it is known whether a new connection finds the old one's cache.

### WP-405. WebSockets in the transport

- **What it builds:** a connection that is opened, sent on, read, cancelled and closed, beside `Transport` in `src/providers/`. No provider uses it yet.
- **As HTTP has them:** the time limits, the kinds of failure (`CONNECTION`, `TIMEOUT`, `STATUS`, `ANSWER`, `PROTOCOL`), no redirects, and the secret cut out of every error.
- **The thread** (point c) starts with the first connection and ends with the last.
- **Messages** of up to 32 MiB are taken, as the trial does.
- **To settle at the start:** the oldest libsoup among the runtimes and CI's Ubuntu, and what of its WebSockets that one has.
- **Tests,** against a local libsoup server: an opening refused with 401, 403 and 503; silence at the opening and in a reply; a loss before, during and after a reply; a cancel in each state; a message over the bound; pings while nothing is asked; two connections at once; the transport shut down.
- **Done when,** proposed: they pass on both runtimes, and no connection or thread is left after any of them.
- **Triggers:** `module`.

### WP-406. A run on one connection

- **What it builds:** points a to c and e to j, for an agent's run, a chat's turn and a prompt recipe, each with its sub-agents. Until WP-407 a connection closes with its run.
- **The body is the one HTTP sends,** made by the same function, without `stream`.
- **Errors keep today's words and recovery:** the plan's limit, a rejected sign-in, a restriction, a busy host, and a refused `prompt_cache_key`. `_Request.failure` has to take the status out of the event.
- **One request goes again, once:** where the connection was closed before it was sent, or was refused as past its 60 minutes.
- **A request too large for a WebSocket** goes over HTTP, by the bound WP-404 finds.
- **Tests,** with a scripted server: the same bodies as over HTTP; five replies with an approval card between them; a chat's turn with tools; two sub-agents; Stop, Sign Out, a deleted host and a closed window, each during a reply and at rest; the 55 minutes; a renewed token; a loss in a reply, not sent again; each error above; the way back to HTTP; a declined question, with nothing opened.
- **Lists kept by hand:** `test_settings` (`test_request_bodies_hold_only_wire_options`).
- **Done when,** proposed: a scripted run of five replies with an approval card opens one connection, and each way of ending leaves none.
- **Triggers:** `module`.

### WP-407. Kept for the next run

- **What it builds** (decision 2): when a run ends, its first agent's connection, or the chat's, rests for the time of point d. The session's next run takes it, if the same window started it and it is on the same registration.
- **Tureen asks before the next run,** as now. A declined question sends nothing and leaves the connection to its rest.
- **A changed conversation is no matter:** Run Again, an edited message and a compact send another beginning, and are only paid for as such. Another model starts a cache of its own.
- **A terminal's command** gains only within its run: the connection goes with the command.
- **Tests:** a second run in time, and one too late; the question declined; another window; another host and back; Run Again; the session deleted at rest; the ninth connection; the daemon asked to give way to another build while one rests.
- **Done when,** proposed: two scripted runs in one session open one connection, and an idle daemon has none after ten minutes.

### WP-408. The pages and the last checks

- **`documentation/hosts-and-providers.md`:** what is kept open and when it closes, in the section on ChatGPT and in its privacy notice.
- **`documentation/agents.md`,** in the lines on cost: what of a run is reused on a plan, and what makes a reply dear again (a long wait, a compact).
- **CI on both architectures,** and what the stop and look brought.
- **Triggers:** `page`.

## Stop and look

**After WP-407, if the user chooses to spend plan allowance.** The lead reads the figures from the database and `daemon.log`.

1. Build, install and give an agent a small coding task in a disposable folder. Let one approval card wait for a minute or two. Expected: over 80% cached from the second reply on, and one connection in the log.
2. Ask it something more within ten minutes. Expected: the first reply is cached too.
3. The same in a chat with two short turns.
4. Stop a run in the middle of a reply, then sign out. Expected: the log says that each connection closed.
5. Compare **Manage usage** in ChatGPT before and after, to see whether the plan counts cached tokens for less.

## Later, perhaps

- **Sending only what is new,** if uploads are found to slow long runs down.
- **WebSockets for the OpenAI API-key host.** Its cache works over HTTP, so only time could be gained.
- **Quick Ask** on a kept connection.

## Risks

- **One trial, one model, seconds between replies.** WP-404 and the stop measure the rest.
- **OpenAI may change how a plan's requests are cached,** either way. The preview's pages promise nothing of it.
- **The plan may count usage otherwise** than the rate card. Then less is gained than the table says.
- **Images may be read again after a fall back to HTTP:** OpenAI's guide says that it may treat a tool's images otherwise on the two routes.
- **An idle connection may be cut** by a router or a proxy. The next reply is then paid in full, once.

## Related

- [Development plan](README.md), [step 19](step-19.md) (the ChatGPT host, WP-385 to WP-393), [the trial](../experiments/ws-trial/trial.py), [engine protocol](../engine-protocol.md#hosts).
