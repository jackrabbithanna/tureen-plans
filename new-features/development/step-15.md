# Step 15: Compact

Written on 2026-12-24. This page cuts step 15 of the [development plan](README.md) into packages, WP-336 to WP-344. The user asked for it that day, while [step 14](step-14.md) was being built: "A compact option a user can choose to use. Consider Autocompact? Iterative compact option?" The lead read the source, wrote the options with a recommendation for each, and the user [decided seven points](#decided-on-2026-12-24). **Nothing is built,** and the build waits for the user's word and for the packages of step 14 [named below](#what-it-needs-of-step-14).

| Part | What it holds |
| --- | --- |
| [What step 15 is](#what-step-15-is) | The step, in a few lines |
| [What the source has today](#what-the-source-has-today) | How an agent's run summarises, and what a chat does |
| [What the source makes hard](#what-the-source-makes-hard) | Three findings the packages must answer |
| [What the hosts offer](#what-the-hosts-offer) | OpenAI's and Anthropic's own compaction, and one paper |
| [Decided on 2026-12-24](#decided-on-2026-12-24) | The user's points |
| [Proposed by the lead and not asked](#proposed-by-the-lead-and-not-asked) | Defaults and details the user has not decided |
| [The packages](#the-packages) | WP-336 to WP-344 |
| [Stop and look](#stop-and-look) | What the user tries at the end |
| [Left out of this step](#left-out-of-this-step) | What was weighed and is not built |

---

## What step 15 is

- **Compact now:** a person shortens what the model is sent of a chat or an agent's session, when they choose, and may say what to keep.
- **Autocompact:** the same before the context is full, by itself in agents' runs and as an offer in chats.
- **Nothing is deleted.** The timeline, the log and an export stay whole. Only what the model is sent gets shorter.
- **Iterative in two ways:** each compact takes in the summary before it, as today; or, at the person's choice, it is rebuilt from the full history.
- **One summariser** for chats and agents, and one word on screen: Compact.

## What the source has today

Read by the lead on 2026-12-24, on `step-14` at `160219b`, with WP-323 under way in the working tree. Each package checks again what it builds on.

**An agent's run already compacts itself** (`src/agent/summary.py`, and `_full`, `_refused`, `_summarise` and `_ask_summary` in `src/agent/loop.py`; [WP-107](step-4.md)).

- **When:** only when the next request would not fit, or the host refused one as too long. Once for a request.
- **What is kept word for word:** the run's own task, and the recent part, up to half (`KEPT`) of what is left once the reply's cap, the system prompt and the tools are set aside. A call is never parted from its result.
- **What goes with the summary:** the plan, an approved plan's text, and loaded skills.
- **Iterative already:** an earlier summary goes in first and is carried over (`OUTLINE`). The full log is never read again for it.
- **Who writes it:** the run's own model, with no tools and thinking off, capped at an eighth of the context or the run's own cap, the smaller.
- **The record:** a `CUSTOM` event (`events.SUMMARY`) in the run that made it, which says which runs and which range of a run it covers. Requests are built from the latest one onward (`latest`, `without`).
- **On screen:** the step **Summarising earlier work**, with the tokens before and after and **Show the summary**.

**A person has no say in it:** no button, no earlier time, no words on what to keep.

**A chat has nothing.** Every turn sends the whole history. A refusal as too long fails the reply (`ask_model`, `src/chat_run.py`). The composer has an estimate of the context (`_estimate_now`, `src/widgets/chat_view.py`), worked out from `sessions/context`.

## What the source makes hard

**1. At 80% of the context, today's figures would compact nothing on a smaller model.** A summary is made only where the older part is at least twice the summary's cap (`worth`). With the automatic reply cap, on a context of 131,072 tokens or less, and leaving out the system prompt and tools:

| Share of the context L | When full, as today | At 80% |
| --- | --- | --- |
| The reply's cap | 25% | 25% |
| The messages | 75% | 55% |
| Kept word for word (half of the room) | 37.5% | 37.5% |
| The older part | 37.5% | **17.5%** |
| What `worth` asks (twice an eighth) | 25% | 25% |
| Is it summarised? | Yes | **No** |

So an earlier compact has to keep less word for word. With a quarter of the room kept (18.75%) the older part is 36%, and it is worth it. [WP-240](step-10.md#wp-240-the-output-cap-worked-out-for-each-model) met the same trap. This is the lead's arithmetic from the code, not a measurement; WP-339 proves it with a table.

**2. A compact between runs has no place in the store yet.** `RunStore.context_details` reads events only of runs that hold a current message. A run made only to compact holds none, so its summary would never be read.

**3. Edit and Run Again replace turns a summary may cover.** Then the summary tells the model of messages that are no longer there. Agents' runs do not meet this today; chats will.

## What the hosts offer

Read on 2026-12-24 by a sub-agent of the lead's. To be read again before use.

- **OpenAI** ([the guide](https://developers.openai.com/api/docs/guides/compaction)): at a threshold, or on demand. The result "is opaque and not intended to be human-interpretable".
- **Anthropic** ([the guide](https://platform.claude.com/docs/en/build-with-claude/compaction)): at a threshold, 50,000 tokens at least, or on demand. The summary can be read, and takes instructions. Both are in beta.
- **What a changed history costs in reasoning** (added the same day, while [step 16](step-16.md) was read for): from GPT-6.2 on, OpenAI "drops reasoning items after mid-conversation edits", by a sub-agent's report of [its page](https://developers.openai.com/api/docs/guides/keep-prefix-unchanged). A compact, and WP-341's trimmed results, are such edits. Claude's models have a like rule, which Tureen handles (`drop_block`). WP-339 and WP-341 measure what is lost.
- **CompactionBench,** Microsoft ([the abstract](https://www.microsoft.com/en-us/research/publication/benchmarking-long-horizon-agent-context-compaction-with-compactionbench); the paper itself was not read): compaction "sharply reduces prefix-cache reuse". Its own method, summaries prepared in the background, is reported to cut cost by up to 25.4%.

## Decided on 2026-12-24

In the session, in answer to the lead's questions.

| # | Decided | In the user's words |
| --- | --- | --- |
| 1 | **Compact is for chats and agents both.** | "Both" |
| 2 | **Autocompact is on by default for agents, at 80% of the context.** In chats it is off by default: at 80% a **Compact** button is offered. | "Yes your recommendations" |
| 3 | **A chat that is already too long asks first:** a button on the refusal's notice compacts and tries again. It never does so unasked. | "Go with recommendation" |
| 4 | **The session's own model writes the summary, and a setting may name another.** | "I like the session's own default with ability to choose another as a setting." |
| 5 | **A summary is not edited by the person.** They read it, undo it, or compact again with other words. | "No for now." |
| 6 | **No "Continue in a new chat" from a summary.** | "Not now." |
| 7 | **The word is Compact everywhere,** in place of "Summarising earlier work". | "Yes compact everywhere." |

**Shown to the user in the options, with no word against:** Compact now before Autocompact; trimming old tool results in agents' runs; rebuilding from the full history as a choice; no background compaction and no host's own compaction in this step.

## Proposed by the lead and not asked

Each is put to the user at its package's start, or stands if nothing is said.

| | Matter | Proposed |
| --- | --- | --- |
| A | How much Compact now and Autocompact keep word for word | A quarter of the room, for [the first finding](#what-the-source-makes-hard). The compact made when a request does not fit keeps today's half |
| B | The share at which Autocompact works | The one [WP-326](step-14.md#wp-326-fixed-limits-that-become-settings) makes a setting of (80%), so that one figure says "nearly full". Where Autocompact is on, it takes the warning's place |
| C | Autocompact switched off for an agent | The compact made when a request does not fit stays. Without it the run would only end |
| D | A summary's model on another host | The setting's row says that the conversation is sent to that host. A recipe, or an agent from elsewhere, may not bring this setting |
| E | The summary's model fails or is gone | The session's own model writes it, and the timeline says so |
| F | What to keep | One optional field, at most 2,000 characters, added to the outline and never in its place. It holds for that one compact |
| G | Undo | Until the next message is sent, or a run begins. A compact made during a run has none |
| H | Sub-agents | Autocompact holds for each by its own model's context. No button of their own |
| I | The event's name and the step's name in the log | Unchanged: only the words on screen change, so old sessions read as before |

## What it needs of step 14

- **[WP-323](step-14.md#wp-323-a-context-size-the-person-gives) and [WP-324](step-14.md#wp-324-an-unknown-context-and-a-refusal-to-act-on):** a context known or assumed, in a chat too, and the refusal's notice, which gains a button here.
- **[WP-326](step-14.md#wp-326-fixed-limits-that-become-settings) and [WP-328](step-14.md#wp-328-one-place-for-the-limits):** the share and the part kept as settings, and their group, Summaries, in Preferences and on the agent tab.
- **[WP-334](step-14.md#wp-334-later-runs-sub-agents-and-summaries):** the plan document after a summary.

Both steps change `src/agent/summary.py`, `src/agent/loop.py` and `src/chat_run.py`, so step 15 begins once these are in.

## The packages

| Package | What | Size |
| --- | --- | --- |
| [WP-336](#wp-336-one-summariser-for-both) | One summariser for both, and a place for a compact between runs | L |
| [WP-337](#wp-337-compact-now-in-an-agents-session) | Compact now in an agent's session, and the word everywhere | M |
| [WP-338](#wp-338-compact-now-in-a-chat) | Compact now in a chat | L |
| [WP-339](#wp-339-autocompact) | Autocompact | M |
| [WP-340](#wp-340-the-summarys-model) | The summary's model | M |
| [WP-341](#wp-341-old-tool-results-trimmed) | Old tool results trimmed in agents' runs | M |
| [WP-342](#wp-342-undo) | Undo | S |
| [WP-343](#wp-343-rebuilt-from-the-full-history) | Rebuilt from the full history | M |
| [WP-344](#wp-344-the-command-the-users-pages-and-the-real-check) | The command, the user's pages and the real check | M |
| | **[Stop and look](#stop-and-look)** | |

**Order.** As numbered. WP-341 needs only WP-336 and may be left for last or dropped without harm to the others.

**Safety, for every package.** [Step 10's rules](step-10.md#the-packages), whole: never Tureen's real data folder, database or keyring; a scripted model throughout, a real one only at WP-344; a builder runs the test files it touched, headless, and the whole suite runs in CI; a new or changed string is translated in all 14 catalogues.

### WP-336. One summariser for both

- **What it builds:** the cut, the request, the record and the asking, taken out of the agent's loop into one place that a run, a chat and a compact between runs all call. The outline, the part kept and the reason become things it is given.
- **What it builds, the place:** a compact made with no run under way is kept in the session and read by every later request. It can be stopped, its cost counts, and it is no turn of the session.
- **A summary that covers a replaced turn is not used** ([the third finding](#what-the-source-makes-hard)): `latest` passes over it, and takes the newest one that still holds.
- **What it must keep:** a run's own summary gives the same bytes as before; summaries in old sessions read as before; a carried part made before a summary is treated as today (`carries_past_summary`).
- **To settle at its start:** where the compact between runs is kept: a run of a kind of its own that `context_details` also reads, which the lead prefers since stopping, cost and the log come with it; or a record on the session. Whether the schema changes.
- **Tests.** `test_agent_summary`, `test_skill_summary`, `test_agent_loop`, `test_chat_run`, the run store's, the lists of kinds and events.
- **Done when,** proposed: the tests of today's summaries pass unchanged; a compact between two scripted runs is read by the second, after a restart too; a summary whose turns were replaced is not sent.

### WP-337. Compact now, in an agent's session

- **What it builds:** **Compact…** in the agent tab's menu, with the field **What to keep** (F) and the size of the next request before; when done, the tokens before and after.
- **Between runs** it works at once. **During a run** it is taken before the next request, as a sent message is, and the button says that it waits.
- **The word:** "Summarising earlier work" and the like become Compact's words in the window, the command, exports and the user's pages (decision 7).
- **What it must keep:** the run's task, the plan and its document, and loaded skills, as today; where there is too little to win, it says so and asks no model.
- **To settle at its start:** the place of the button and every changed string, put to the user as a drawing and a list.
- **Tests.** `test_agent_view`, `test_timeline`, `test_agent_summary`, `test_agent_session`, the command's and the export's, the lists of calls, `test_i18n`.
- **Done when,** proposed: a finished session is compacted and its next run's first request is shorter by what was said; the same asked for in the middle of a run; words given in the field are in the summary's request.

### WP-338. Compact now, in a chat

- **What it builds:** the same **Compact…** in a chat, when no reply is on its way; a marker in the conversation where the kept part begins, which opens to the summary.
- **An outline for conversation:** what was discussed and settled, facts, names and numbers copied exactly, what the person asked for and prefers, questions still open. English, as today's, with quoted words left in their own language.
- **What a chat sends then:** its system prompt, the summary, and the recent turns word for word. Pictures and PDFs of the older turns are no longer sent, which the dialog says before.
- **On a refusal as too long:** the notice of WP-324 gains **Compact and Try Again** (decision 3).
- **Edit and Run Again** on a turn the summary covers send the original messages again; on a later turn the summary stays.
- **The estimate** in the composer counts what will be sent, the summary and not what it stands for.
- **What it must keep:** a chat never compacted sends the same bytes as before; a source found in a collection goes with its own turn alone, as today; servers whose templates refuse two user messages running (`JOINED`).
- **What it is not:** comparisons, model conversations and quick ask have no Compact.
- **Tests.** `test_chat_run`, `test_chat_view`, `test_timeline`, `test_quick_session`, the export's, `test_i18n`.
- **Done when,** proposed: a chat over a scripted server's size is refused, compacted from the notice and answered; Edit on an early turn sends that turn and not the summary; the estimate falls.

### WP-339. Autocompact

- **What it builds:** a switch **Autocompact** in Preferences for agents (on) and for chats (off), and one for a session, which a saved agent carries. The share is B's.
- **In an agent's run** it is made before the request that would reach the share. **In a chat** with it on, before the turn is sent; with it off, a line by the estimate offers **Compact**.
- **It does not go round and round:** it is not made again until the messages have grown by enough to be worth it. Where the system prompt and the tools alone reach the share, it says so once and does nothing.
- **What it must keep:** the compact when a request does not fit, whatever the switch (C); an unknown context on Ollama, where nothing is compacted early.
- **Tests.** `test_agent_summary`, `test_agent_loop`, `test_agent_subagents`, `test_chat_run`, `test_chat_view`, the settings' and saved agents', `test_i18n`.
- **Done when,** proposed: a table of contexts of 8,192, 32,768, 131,072, 400,000 and 1,000,000 tokens, each with the automatic cap, shows where it compacts and what is left after; a scripted run of 200 turns compacts no oftener than the table says.

### WP-340. The summary's model

- **What it builds:** a setting, **Model for Compact**, on the Summaries group: **The session's own** (the default), or a host and a model (decision 4). Used for every compact, chats' and agents'.
- **Fitted to the model that writes:** the older part is cut to that model's context, and the summary's length to what the session's model can hold.
- **What it must keep:** D and E; the summary's cost in the session's spending, by the prices of the model that wrote it; the record names that model.
- **To settle at its start:** whether an agent's compact on a paid host other than the session's asks, as other calls to a paid host do, or the setting is itself the consent. The lead proposes the second, since only the person can set it.
- **Tests.** `test_agent_summary`, `test_chat_run`, `test_agent_cost`, the settings', saved agents' and recipes', `test_i18n`.
- **Done when,** proposed: a session on one scripted host is compacted by a model on another, smaller one; with that host gone, the session's own writes it and the timeline says so.

### WP-341. Old tool results trimmed

- **What it builds:** in an agent's run, before a summary is made, large results of the older part are sent as a short line that names the tool and the handle, which the agent reads again with `read_result`. No model is asked. If that brings the request under the share, no summary is made.
- **In one go, and kept:** which results are trimmed is written in the log, so that every later request sends the same bytes and the host's cache holds.
- **What it must keep:** the recent part whole; a skill's text; a result with no handle, or whose handle cannot be read again; nothing trimmed where the agent does not have `read_result`.
- **To settle at its start:** which results have a handle today; the least size worth trimming.
- **Tests.** `test_agent_summary`, `test_agent_loop`, `test_result_fits`, `test_timeline`.
- **Done when,** proposed: a scripted run with ten large results goes on with no summary, and reads one of them again whole.

### WP-342. Undo

- **What it builds:** **Undo** on the compact's marker, as G has it: the next request is sent as if the compact had not been made. The log keeps both.
- **What it must keep:** an undone summary is never sent, nor carried into a later one; Undo brings back an earlier summary where there was one.
- **Done when,** proposed: compacted and undone, a chat's and an agent's next request are byte for byte what they would have been.

### WP-343. Rebuilt from the full history

- **What it builds:** a choice in Compact's dialog, **Rebuild from the full history**, shown where there is an earlier summary: the older part is read from the log again, and not from the summary of it.
- **In passes:** a history longer than the model's context is summarised a part at a time, each with the summary of the parts before. The dialog says about how many requests that is before it starts.
- **What it must keep:** one that is stopped or fails leaves the earlier summary in use; a cost budget holds.
- **Done when,** proposed: a fact in the first turn that the first summary lost is in the rebuilt one's request; a history of five contexts takes the number of requests that was said.

### WP-344. The command, the user's pages and the real check

- **The command:** a session compacted from the command line, with words on what to keep. Its form is settled at its start.
- **The pages:** a section on Compact in [chats](../../../documentation/chats.md) and [agent runs](../../../documentation/agents.md#summarising); `model-updates.md`; what is lost, what is kept, and that a compact costs a request and most of the host's prompt cache once.
- **The real check:** a small local model and the cheapest hosted one. Ten facts are planted in a long chat and a long run, and counted after one compact, after three in a row, and after a rebuild. The results are written here, whatever they are.

## Stop and look

The user's, after WP-344. It holds at least:

1. Compact in a chat, with and without words on what to keep, and the summary read.
2. A chat refused as too long, and Compact and Try Again.
3. Edit on a turn from before the compact.
4. An agent's long run with Autocompact, and Compact pressed during one.
5. Another model writing the summary.
6. Undo, and Rebuild from the full history.
7. The words on screen, and the two outlines.

## Left out of this step

| | Matter | Why |
| --- | --- | --- |
| 1 | Editing a summary | Decision 5 |
| 2 | Continue in a new chat from a summary | Decision 6 |
| 3 | Summaries prepared in the background | They would compete with the reply on a local model. Worth another look if WP-344 shows compacts to be slow |
| 4 | OpenAI's and Anthropic's own compaction | One cannot be read, the other is in beta, and neither is there for a local model |
| 5 | Compact in comparisons, model conversations and quick ask | Short by nature; not asked for |
