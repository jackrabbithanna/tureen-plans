# Step 15: Compact

Written on 2026-12-24. This page cuts step 15 of the [development plan](README.md) into packages, WP-336 to WP-344. The user asked for it that day, while [step 14](step-14.md) was being built: "A compact option a user can choose to use. Consider Autocompact? Iterative compact option?" The lead read the source, wrote the options with a recommendation for each, and the user [decided seven points](#decided-on-2026-12-24). **Nothing is built,** and the build waits for the user's word and for the packages of step 14 [named below](#what-it-needs-of-step-14).

**The build began on 2026-12-25,** at the user's word that day ("After all of step-14 is developed you can proceed development with the same process on step-15.md and step-16.md in order on this branch"; "Yes, all packages, no waiting at the stops."): on the branch `step-14` (PR #45), after `547b8ae`, one package at a time as in step 14, each proposed point standing unless the user says otherwise, and the stop-and-look list written at the end.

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

**Safety, for every package.** [Step 10's rules](step-10.md#the-packages), whole: never Tureen's real data folder, database or keyring; a scripted model throughout, a real one only at WP-344; tests as [How the tests are run](README.md#how-the-tests-are-run-since-2026-12-24) has it and no more, the whole suite in CI; a new or changed string is translated in all 14 catalogues.

### WP-336. One summariser for both

- **What it builds:** the cut, the request, the record and the asking, taken out of the agent's loop into one place that a run, a chat and a compact between runs all call. The outline, the part kept and the reason become things it is given.
- **What it builds, the place:** a compact made with no run under way is kept in the session and read by every later request. It can be stopped, its cost counts, and it is no turn of the session.
- **A summary that covers a replaced turn is not used** ([the third finding](#what-the-source-makes-hard)): `latest` passes over it, and takes the newest one that still holds.
- **What it must keep:** a run's own summary gives the same bytes as before; summaries in old sessions read as before; a carried part made before a summary is treated as today (`carries_past_summary`).
- **To settle at its start:** where the compact between runs is kept: a run of a kind of its own that `context_details` also reads, which the lead prefers since stopping, cost and the log come with it; or a record on the session. Whether the schema changes.
- **Tests.** `test_agent_summary`, `test_skill_summary`, `test_agent_loop`, `test_chat_run`, the run store's, the lists of kinds and events.
- **Done when,** proposed: the tests of today's summaries pass unchanged; a compact between two scripted runs is read by the second, after a restart too; a summary whose turns were replaced is not sent.
- **Settled at its start (2026-12-25), found by the builder and ruled by the lead, the user's to change:**
  - **A compact between runs is a run of a kind of its own, `compact`,** as the lead preferred: stopping, a restart, deletion, one run at a time and the cost come with a run. It is started with no user message, so it derives no row of `messages`, and the session's turns, replacing, search and the context's messages never see it. `context_details` also reads the events of a session's `compact` runs that completed; one stopped, failed or cut off by a restart is never read. A record on the session would have needed a table and its own stopping, cost, log and restart.
  - **The schema stays 47:** a run's kind is plain text in the store.
  - **The seam is one method in process,** `Engine.compact(context_id, …)`, given the model that writes, the outline, the share kept, the reason and optional words on what to keep (F, at most 2,000 characters); no call over the socket, no window, no command: WP-337 puts a call over it. Refused while a run of the session is not finished, for an unknown session, and **in this package for any session but an agent's:** a chat's requests read no summary until WP-338.
  - **A summary holds while every run whose messages it stands for still holds a current message of the session;** the run that wrote it counts only where it is one of those, never a `compact` run. `latest` passes over one that does not hold and takes the newest earlier one that does.
  - **Too little to win:** no run is started where that can be told before starting.
  - **What shows a `compact` run as a run with no message, asserted as it is and worded in WP-337:** `sessions/read`, `tureen history show`, A2A's task list. **Left to WP-337 and WP-338,** since nothing can start one before them: the agent tab's reading of the newest run (status, spending, the last run's record) and `tureen chat --continue`, which must pass over it.
- **As built (2026-12-25, `73db887`):**
  - **The taking apart:** the cut, the request, the asking with its shorter tries and the record are `summary.make`, `summary.ask` and `summary.older_part` in `src/agent/summary.py`, given a `Way` (outline, the asking's words, the share kept, the reason), a `Writer` (the connection, the model, what it spent, the context) and a `Whole` (the request's size, its fixed part, the pages); what goes with a summary (the plan, the plan document, the skills) is a `Beside` the caller gives. `AgentKind._summarise` is a thin caller. **No expected value of a summary test changed.**
  - **A compact between runs:** `src/agent/compact_run.py` (`CompactKind`, `Look`), started by `Engine.compact(context_id, target, outline, share, reason, keep_words)`. What it would do is measured **from the log alone** before a run is started: the next request's size is what the last measured request was kept with, less what its messages were, with what they are now; where no context is known, what the session holds now stands for it. Where there is too little to win it answers `{'task': None, 'nothing': {tokens, older, least, limit}}`, with no run and no model asked.
  - **Kept and read:** one step holding the same `SUMMARY` event as a run's own; `context_details` reads the events of compacts that completed (`KeptDetails` covers both sets of runs in one order). The summary and the run's end are two writes under one hold: if the process dies between them, the restart closes the run as failed and it is never read.
  - **A summary that still holds:** `chat_run.summary_holds`: every run in its `runs`, and its `taskId`, still holds a current message. `latest`, the carried parts "made before the summary" and the loaded skills go by it.
  - **What passes over a compact:** the session's newest run for the plan (`newest_activity`), sessions not kept, the "run finished" notification, an export's tools and system prompt.
  - **What a session with one compact shows today, to be worded in WP-337:** `sessions/read` a second run of kind `compact`; `tureen history show` two bare lines ("Run 2 · date · completed", "Model: …"); A2A's task list a completed task with no history; an export a `summary` entry after the last reply (Markdown: `## Summary` and the text).
  - **Mended in a fix round after the fresh reviewer's reading,** each with a test that failed without it: a plan document the person cleared came back through a compact (the compact now carries the document only as the session's stands); a session whose runs are a recipe's answered nothing to win (the runs of every agent's kind now count); a PDF's pages were counted for a model that is sent none (one rule, `chat_run.page_figure`, for the loop and the compact; the log's own mark that documents were left out decides where a measured request had one); a session not to be kept outlived its command until the next start.
  - **Changed, and accepted by the lead (the user's to turn back):** where a summary cannot be made, the summary's step now ends before the run's ending is written. Nothing differs for an agent's run; **a recipe's check, which lay inside the summary's step, now follows it,** and is drawn at the run's own level where it was drawn indented under "Summarising earlier work". A test holds the order.
  - **Not mended, said here:**
    - **A summary still holds over a run of which only a part was replaced.** No window sends that for an agent; a chat cannot (WP-338).
    - **No cost limit is checked before a compact's one request,** and what the last run's own request narrowed (its allowed models, its overrides) is not carried; the profile's and the session's allowed models are.
    - **A plan document cleared after a summary kept it is still sent with that summary,** a run's own as a compact's: there before this package. Given to WP-337, since mending it changes what an agent's run sends.
    - **The cost of a compact that gave no summary is missing from the session's spending,** as a run's own failed summary's was. Given to WP-337.
    - **With a large context and a small session a quarter of the room may hold everything,** so Compact answers "nothing to win": a session of 200,000 tokens on a context of a million. Put to WP-337's builder for a proposal.
  - **Tests:** `tests/test_compact_run.py` (31), **added to `tests/run_core.py`**: the exact messages of the next run's first request after a compact and after a restart, the cost, a stop, a failure, nothing to win, a replaced turn, a recipe's session, a cleared document, PDFs for a model that reads none.

### WP-337. Compact now, in an agent's session

- **What it builds:** **Compact…** in the agent tab's menu, with the field **What to keep** (F) and the size of the next request before; when done, the tokens before and after.
- **Between runs** it works at once. **During a run** it is taken before the next request, as a sent message is, and the button says that it waits.
- **The word:** "Summarising earlier work" and the like become Compact's words in the window, the command, exports and the user's pages (decision 7).
- **What it must keep:** the run's task, the plan and its document, and loaded skills, as today; where there is too little to win, it says so and asks no model.
- **To settle at its start:** the place of the button and every changed string, put to the user as a drawing and a list.
- **Tests.** `test_agent_view`, `test_timeline`, `test_agent_summary`, `test_agent_session`, the command's and the export's, the lists of calls, `test_i18n`.
- **Done when,** proposed: a finished session is compacted and its next run's first request is shorter by what was said; the same asked for in the middle of a run; words given in the field are in the summary's request.
- **Settled at its start (2026-12-25), proposed by the builder and ruled by the lead. The user said to go on without waiting at the stops, so this is written here for the user to change, and every point is the user's:**
  - **The place:** **Compact…** in the menu at the end of the agent's row (More Actions), after **Discard Draft** and before **Save Run as Recipe…**; insensitive where no run of the session holds a message.
  - **The dialog:**

    ```
    +--------------------------------------------------+
    |              Compact This Session?               |
    | The older part of the session is replaced, in    |
    | what the model is sent, by a summary the model   |
    | writes. Nothing is removed from the timeline.    |
    | The next request would hold about 84,000 tokens, |
    | 66% of the model’s context.                      |
    | What to keep (optional)                          |
    | [ multi-line field                             ] |
    |                             0 of 2,000 characters|
    |                        [Cancel]      [Compact]   |
    +--------------------------------------------------+
    ```

    Where there is too little: "There is too little earlier work to compact.", and **Compact** is insensitive. During a run: "A run is under way: the compact is made before its next request."
  - **When done,** a line in the timeline and no toast: "Earlier work was compacted, as you asked: about {0} tokens became about {1}. The next request holds about {2}, where it held {3}."
  - **The words that change (decision 7):**

    | Today | Becomes |
    | --- | --- |
    | Summarising earlier work | Compacting earlier work |
    | Summary of earlier work | Earlier work compacted |
    | Earlier work was summarised to fit the model’s context. (and with its figures) | Earlier work was compacted to fit the model’s context. |
    | Earlier work was summarised, and the next request still does not fit. (and its kin: "even after earlier work was summarised", "no earlier work to summarise", "could not be summarised to fit") | … compacted … |
    | Summary Limits (the settings' group) | Compact Limits |
    | Recent work a summary keeps (%) | Recent work kept word for word (%) |
    | Summarised to fit the model’s context: … (an export's Markdown) | Compacted to fit the model’s context: …; for one asked for, "Compacted: …" |
    | The heading "Summarising" of the agents' page | Compact |

    **Kept,** since the noun names the text itself: "Show the summary", "The summary was cut off at its length limit.", "the model gave no summary". Every word a model reads stays, and so do the log's names and an export's `## Summary` and `summary` role (I).
  - **During a run** the asking lies beside a sent message that waits (one slot; a later asking replaces its words) and is taken by the run's first agent once its next request is built and measured, before it is sent. It survives what a sent message survives, and no more: not the run's end, a stop, a pause, a question, or the daemon's end. Where it was not made, the timeline says so in one line ("Compact was not made: the run stopped or ended before its next request."), and a compact that fails does not end the run. These lines are a new event of the log, `tureen:compact`; no existing name changes.
  - **The figure, a change to point A:** by a quarter of the room a session of 60,000 tokens on a context of 131,000, or of 200,000 on a million, would answer "too little". **For a compact a person asks for, the context taken is the smaller of the model's and what the request holds now with its reply's room,** so that a quarter of that is kept: 200,000 on a million then leaves about 87,000, 60,000 on 131,000 about 34,000, and 20,000 is still too little. The compacts made when a request does not fit keep today's figures.
  - **The figures before anything starts** are a dry run of the same call (`sessions/compact` with `dryRun`).
- **As built (2026-12-25, `29d10e0`):**
  - **The call:** `sessions/compact`, `{contextId, keepWords?, target?, dryRun?}` → `{state, taskId?, figures?}`; `state` is `started` (a compact run, named by `taskId`), `waits` (the run at work makes it before its next request), `nothing` (too little to win) or, for a dry run, `ready`. Refused: a session that is not an agent's, a run that waits for an answer, a compact under way, a run of fixed steps, a `target` during a run, and a run just ending ("The run was just ending. Try again."). An MCP client and A2A have no way to compact.
  - **During a run** the asking is held in memory on the run, as a sent message is, and taken by the first agent once its next request is built and measured. The lines "too little", "the run went on without the compact" and "not made" are the event `tureen:compact` (states `nothing`, `failed`, `left`). A run never asked writes no such event. A stop while the summary is being written shows as the run's stop, with no line.
  - **The figure:** `summary.early_limit` and `share_kept`, one place each; a test holds the table of cases within 1,500 tokens. WP-339 is to call the same.
  - **The window:** `src/widgets/compact_dialog.py`. As ruled, except that **"Compact waits for the next request…" also stands in the tab's progress label under "Working…",** since nothing else says so once the toast is gone; a reopened tab or another window does not show it. The item is insensitive with no run yet, while a run waits for an answer, while a compact works, and while fixed steps run.
  - **The readers:** the timeline draws a compact between runs as the step "Compacting earlier work" with the note "Earlier work compacted", its figures and its cost; the tab's status, plan and spending stay the last agent's run's, with "Compacting…" and Stop while it works; `tureen history show` says "Compact N · date · state" and the figures; an export's Markdown says "Compacted: about … tokens became about …". **A2A gives no task history at all** (`GetTask` answers status and artifacts only), so an A2A client sees nothing of a compact's lines.
  - **Two mends carried in:** a plan document cleared after a summary kept it is no longer sent with that summary (`summary.standing`; the record is unchanged; a sub-agent keeps the document it was handed); a compact between runs counts its closing event's cost once in the session's spending, with or without a summary.
  - **New strings beyond those ruled:** "There was too little earlier work to compact.", "The run went on without the compact.", "This session is being compacted already.", "The run was just ending. Try again.", "Only an agent’s session can be compacted.", "A run of this session waits for an answer. Answer it or stop it first, then compact.", "Compact {0}". Twenty-four added and thirteen changed in all.
  - **The word for Compact in each language, for the user to change where one reads badly (no native speaker has read them):** ar ضغط · de Komprimieren · el Συμπύκνωση · es Compactar, compactación · fr Compacter, compactage · hi कॉम्पैक्ट · it Compatta, compattazione · ja 圧縮 · ko 압축 · pt Compactar, compactação · sw Bana, ubanaji · tr Sıkıştır, sıkıştırma · uk Стиснути, стиснення · zh_CN 压缩.
  - **One expected value of WP-336's tests changed:** the least worth it in "too little to win", 200 to 162, which follows from the figure's rule.
  - **Not tested:** the menu item during a recipe's fixed steps in a window (the engine's rule is); the look on a real desktop; any real model (WP-344).
  - **Tests:** `tests/test_compact_now.py` (43, **added to `tests/run_core.py`**), `tests/test_compact_dialog.py` (7 window tests; under the delay aid, 47 handoffs).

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
- **Settled at its start (2026-12-25), proposed by the builder and ruled by the lead; written here for the user to change, as the user said to go on without waiting at the stops:**
  - **The place:** a chat's tab has no menu, so **Compact…** is a button beside **Discard Draft**, under the context estimate, where WP-339's offer will stand too. Insensitive where the chat has no reply yet; absent in quick ask, comparisons and model conversations.

    ```
    > Context estimate
                         [Compact…] [Discard Draft]
    ```
  - **The marker,** above the first kept question, for the summary in force only:

    ```
    ---------------------------------------------
    Earlier messages compacted
    The model is sent this summary in place of the
    messages above: about 9,000 tokens became about 800.
    > Show the summary
    ---------------------------------------------
                              [ first kept question ]
    ```
  - **The refusal's notice,** on the newest turn only: `[Set Context Size…] [Compact and Try Again]`.
  - **The dialog** is the agent's with a chat's words: "Compact This Chat?", "The older part of the chat is replaced, in what the model is sent, by a summary the model writes. Nothing is removed from the chat.", and, where the older part holds one, "Pictures and PDFs in the older part are no longer sent to the model."
  - **What a chat sends then:** the system prompt, the summary's note, the recent turns, this turn. **The cut falls between turns only, and the last turn is kept whole;** the first question is summarised with the rest, a chat having no task. A source found in a collection goes with its own turn alone. On a server that refuses two user messages running, the note goes at the head of the first kept question.
  - **A PDF's content is lost to the chat after a compact unless the replies repeated it:** the summary's model is told only that a PDF was there, also where the chat had been sending the PDF's text. The dialog says that PDFs are no longer sent, and the chats' page says to name what is still needed in "What to keep" or to attach the document again. Accepted by the lead for this package; the user may want the summary's model to read the PDF's text.
  - **Edit and Run Again** follow from the rule of WP-336 with nothing added: both replace a turn and every turn after it, so a summary that covers one of them no longer holds, and the newest earlier one that holds is taken, else the originals are sent.
  - **The outline for conversation,** in English, a text a model reads (`documentation/model-updates.md`): headings "What the user wants", "Open questions", "Settled", "Facts" (copied exactly), "What was discussed"; quoted words left in their own language; an earlier summary's content carried over where it still holds.
- **As built (2026-12-25, `5c38f50`):**
  - **The engine:** `sessions/compact` serves a session of kind `chat` (a comparison, a model conversation and a quick ask are refused; a reply on its way and a chat that waits for an answer are refused in words); its answer gains `attached`, there only when the older part holds pictures or PDFs. The writer is the model the chat's **last asked turn** asked.
  - **A chat's request** is built in `chat_run.sent_messages`, for the run's two places and `sessions/context`. `Whole.turns` (off for agents) makes the cut fall between turns and keeps the last turn whole. Where the first kept message is not a user's, the note stands alone before it (no turn begins so today; tested as a function).
  - **The texts:** `summary.CHAT_OUTLINE`, `CHAT_ASK`, `CHAT_KEEP`, `CHAT_PREFIX` (the note says "conversation" where an agent's says "work"); the row `chat-summary-outline` on the model updates page.
  - **Compact and Try Again** compacts to the smallest of the known context, the limit the host named and three quarters of what was sent, then sends the turn again by the composer's current model and options, as Run Again does, as soon as a turn may be sent; a stop, an edit, any turn sent, the tab closing, or another window going on, drops it. **After a refusal with long turns only the refused turn may be kept; a second press then says there is too little and sends nothing.**
  - **Mended in a fix round after the fresh reviewer's reading,** each with a test that failed without it:
    - **The summary's request ignored the chat's own context size.** On Ollama with a context size in the chat's options the model would have been loaded anew at its default size and the older part cut by the host without a word, a summary of a part then standing for the whole. It is now sent with the last asked turn's `num_ctx` and keep-alive, and nothing else of the turn's options; another model as writer gets neither.
    - After a refusal that names no number, three quarters was taken of the context Tureen assumed (128,000) and not of what was sent.
    - The marker could stand in the middle of what was summarised after a Run Again that never reached its host.
    - A last turn that never reached its host was taken as the chat's last turn, so a compact could be written by a model that is gone.
    - A chat's Markdown export kept a summary whose turns were replaced; it is now left out, and marked `replacedBy` in the JSON export. An agent's exports write every summary, as before.
    - Try Again could be dropped without a word while a picture was still read into the composer.
  - **Left, said here:** while older pages of a long chat still load, the marker may stand on the first loaded kept turn and then move; no real Ollama was asked, so the options carried are proved on a scripted host only (WP-344's real check is to look at it); the drop of a waiting Try Again by an edit or by a send has no test of its own.
  - **Strings:** ten added, and "Only an agent’s session can be compacted." became "Only a chat or an agent’s session can be compacted.".
  - **Tests:** `tests/test_compact_chat.py` (31, **added to `tests/run_core.py`**), `tests/test_compact_tab.py` (12 window tests; under the delay aid, 218 handoffs); `test_chat_run` (221) with no expected value changed.

### WP-339. Autocompact

- **What it builds:** a switch **Autocompact** in Preferences for agents (on) and for chats (off), and one for a session, which a saved agent carries. The share is B's.
- **In an agent's run** it is made before the request that would reach the share. **In a chat** with it on, before the turn is sent; with it off, a line by the estimate offers **Compact**.
- **It does not go round and round:** it is not made again until the messages have grown by enough to be worth it. Where the system prompt and the tools alone reach the share, it says so once and does nothing.
- **What it must keep:** the compact when a request does not fit, whatever the switch (C); an unknown context on Ollama, where nothing is compacted early.
- **Tests.** `test_agent_summary`, `test_agent_loop`, `test_agent_subagents`, `test_chat_run`, `test_chat_view`, the settings' and saved agents', `test_i18n`.
- **Done when,** proposed: a table of contexts of 8,192, 32,768, 131,072, 400,000 and 1,000,000 tokens, each with the automatic cap, shows where it compacts and what is left after; a scripted run of 200 turns compacts no oftener than the table says.
- **Settled at its start (2026-12-25), proposed by the builder and ruled by the lead; written here for the user to change:**
  - **The table,** worked out by the code's own functions with the automatic reply cap and the summary taken as long as its cap (the worst case). "At" is the request without the reply's room:

    | Context | Fixed part | Compacts at | Kept word for word | Older part (least worth it) | Request after | Growth before the next |
    | --- | --- | --- | --- | --- | --- | --- |
    | 8,192 | 2,000 | 4,508 (80%) | 627 | 1,881 (1,638) | 3,446 | 1,832 |
    | 8,192 | 10,000 | never: the fixed part alone is over the context | | | | |
    | 32,768 | 2,000 | 18,032 (80%) | 4,008 | 12,024 (6,556) | 9,286 | 8,752 |
    | 32,768 | 10,000 | 19,104 (**83%**) | 2,276 | 6,828 (6,824) | 15,688 | 7,968 |
    | 131,072 | 2,000 | 72,135 (80%) | 17,533 | 52,602 (26,224) | 32,645 | 39,455 |
    | 131,072 | 10,000 | 72,140 (80%) | 15,535 | 46,605 (26,226) | 38,648 | 33,475 |
    | 400,000 | 2,000 | 287,400 (80%) | 71,350 | 214,050 (65,536) | 106,118 | 181,200 |
    | 400,000 | 10,000 | 287,400 (80%) | 69,350 | 208,050 (65,536) | 112,118 | 175,200 |
    | 1,000,000 | 2,000 | 767,500 (80%) | 191,375 | 574,125 (65,536) | 226,143 | 541,500 |
    | 1,000,000 | 10,000 | 767,500 (80%) | 189,375 | 568,125 (65,536) | 232,143 | 535,500 |

    It is worth it at the share in every row but two: 32,768 with a fixed part of 10,000 waits until 83%, and 8,192 with 10,000 cannot send at all.
  - **It does not go round and round,** by a rule read from the log alone: after a summary of any reason none is made early until the request holds at least the least worth it (twice the summary's cap) more than it held after that summary; after one that failed, the same, counted from the first request measured after it; too little to win asks no model and writes nothing, and the nearly-full warning then stands as today; where the fixed part and the reply's room alone reach the share, one line, once in a run; never on the retry of a refused request.
  - **The switches:** in Preferences, at the head of Compact Limits, "Autocompact in agents' runs" (on) and "Autocompact in chats" (off). For a session: a row on the agent tab's Limits page, which a saved agent carries; a recipe may carry both. **A chat's tab has no per-chat switch,** having no session settings at all today.
  - **A chat with it off:** under the context estimate, "The next message would reach {0}% of the model's context." with **Compact…**, which opens the dialog (the builder proposed one press with no dialog; the lead ruled the dialog, since a compact costs a request and the dialog says what is no longer sent).
  - **A chat with it on:** Send starts a compact of its own and the turn follows by itself; Stop sends nothing and leaves the composer as it was; a failure or too little sends the turn as it is; only a new message, never Run Again or Edit. The compact goes by the turn about to be sent (its model and context size), not the last one. **It is the window's doing: a turn sent by `tureen chat --continue` or another client is not compacted early.** The other way is the chat's run compacting inside itself, as an agent's does; the lead took the builder's, which the plan's words fit ("before the turn is sent").
  - **The warning's place (B):** in an agent's run the nearly-full mark stays only where no compact could be made, so nobody is left unwarned; in a chat's draft the line says instead "At {percent} of this context the earlier messages are compacted before the next message is sent, where there is enough to compact."
  - **The words:** the timeline's "Earlier work was compacted before the model's context was full: about {0} tokens became about {1}. The next request holds about {2}, where it held {3}."; for the fixed part, "Autocompact does nothing here: the system prompt, the tools and the room kept for a reply alone take {0}% of the model's context."
- **As built (2026-12-25, `50a5e89`):**
  - **The settings:** `agent.autocompact` (on) and `chat.autocompact` (off), per profile and per session; a saved agent and a recipe may carry both. Schema 47.
  - **In a run:** `AgentKind._early`, by each agent's own context, with the reason `auto`; the rule is read from the log (`_since_compact`, `_said_fixed`), and the new state `fixed` of `tureen:compact` says once that the fixed part alone reaches the share. Nothing is measured below the share; past it the log is read for the last compact and the older part measured once, and not again before the request holds what it must, or, with too little to win, an eighth of the least worth it more. **On a small context with large turns that can still be nearly every turn.** A request that does not fit after an early compact still gets the full one.
  - **In a chat:** `sessions/compact` takes `turn` (the model, tokens, fixed part, output, limit, and optionally the context size and keep-alive of the turn about to be sent, every number bounded; refused for an agent's session and beside `keepWords` or `target`). On Send with Autocompact on the tab always asks the engine, which decides from its own measure. A compact that was stopped counts as one that failed.
  - **Decided by the builder and accepted by the lead, the user's to change:** the offer is one line above the existing **Compact…**, with no second button; the offer's look is asked once per state of the chat, not as the draft grows; **the help of "Nearly full at this share" changed,** since the figure now also sets where Autocompact works; **Discard Draft while a message waits for its compact drops that message;** if the connection is lost during the compact, the message is not sent afterwards and stays in the composer, and only the window's banner says that the connection was lost.
  - **Existing tests:** no expected value of a compact changed. `SummaryCase.setUp` in `test_agent_summary.py` switches Autocompact off, which covers the 34 runs that would have compacted early (24 of `test_agent_summary`, 3 of `test_skill_summary`, 2 of `test_compact_run`, 2 of `test_sent_figures`, 3 of `test_context_size`); three tests of `test_agent_view.py` switch it off for themselves. Their points, the full compact and the warning, hold with it off.
  - **Strings:** nine added and one changed. For a chat's marker: "It was made by Autocompact, before the model's context was full."
  - **Not covered, said here:** no real model was asked; `tureen history show` does not list an Autocompact, as it does not list a full one; where only the asking of the engine failed and the connection is back before the send that follows at once, the message is sent as it is.
  - **Tests:** `tests/test_autocompact.py` (23, **added to `tests/run_core.py`**), `tests/test_autocompact_tab.py` (22 window tests; under the delay aid, 408 handoffs). The table above is held as cases worked out by the loop's own functions.
  - **Pushed with one local failure not run again, at the user's word (2026-12-25):** in the lead's run of 52 files, 51 passed and `test_autocompact_tab` failed on `test_the_connection_lost_while_the_compact_works`, a test the builder was writing in its fix round as the run reached the file (the file's last change is 25 seconds after that run began); the builder's final file passed four times. The user said to push without another local run and let CI show it.

### Where the build stands (2026-12-25)

**The build is stopped after WP-339, at the user's word of 2026-12-25:** "Then stop development. I'm going to work to optimize how we run tests." Four packages are left in this step, none begun: WP-340 (the summary's model; its brief is drafted, `/var/tmp/tureen-step15/brief-wp340.md`), WP-341, WP-342, WP-343 and WP-344 with the real check. Step 16 is not begun. Nothing goes on until the user says so.

**The build went on the same day, 2026-12-25, at the user's word** ("Build: step 15 and 16, WP-340 through WP-360. Then stop."), by the tightened rule on tests, with real calls by the lead alone, up to $1 for each service. **All nine packages of the step are built and pushed by 2026-12-26** (WP-340 `501ee19`, WP-341 `e26a88d`, WP-342 `0ecb6ad`, WP-343 `7db9330`, WP-344 `576de8b`), the real check is run, and [the list for the user](#stop-and-look) is written; the build goes on with step 16 without waiting, as the user said.

**Before that, the same day, at the user's word, no package:** the way tests are run was tightened (["How the tests are run"](README.md#how-the-tests-are-run-since-2026-12-24)), CI's parts balanced and ARM kept for `[arm]`, and the tests cleaned up (`3cac2e8` to `6ca25af`). `brief-wp340.md` is rewritten by the new rule. WP-339's one red test on CI is mended (`997d692`).

### WP-340. The summary's model

- **What it builds:** a setting, **Model for Compact**, on the Summaries group: **The session's own** (the default), or a host and a model (decision 4). Used for every compact, chats' and agents'.
- **Fitted to the model that writes:** the older part is cut to that model's context, and the summary's length to what the session's model can hold.
- **What it must keep:** D and E; the summary's cost in the session's spending, by the prices of the model that wrote it; the record names that model.
- **To settle at its start:** whether an agent's compact on a paid host other than the session's asks, as other calls to a paid host do, or the setting is itself the consent. The lead proposes the second, since only the person can set it.
- **Tests.** `test_agent_summary`, `test_chat_run`, `test_agent_cost`, the settings', saved agents' and recipes', `test_i18n`.
- **Done when,** proposed: a session on one scripted host is compacted by a model on another, smaller one; with that host gone, the session's own writes it and the timeline says so.
- **Settled at its start (2026-12-25), ruled by the lead; the user's to change:**
  - **The setting** is `agent.summary_model`, of the kind `model` (`{hostId, model}`), empty by default with the word **The session’s own**, in Compact Limits after the two Autocompact switches, for every session in Preferences and for one on the agent tab's Limits page. A saved agent of the person's own carries it. A chat goes by Preferences.
  - **The setting is itself the consent** for a paid host (the plan's proposal): nothing asks. The allowed-models rule still holds for the named model.
  - **D:** a recipe and an imported saved agent may not bring it.
- **As built (2026-12-25, `501ee19`):**
  - **One function chooses the writer,** `summary.chosen(values, own, allowed)`, called by `AgentKind._summarise` (a run's `full`, `refused`, `asked` and `auto`, and a sub-agent's) and by `CompactKind` (between runs and every compact of a chat; `CompactKind.writer` for the dry run). `summary.make` takes `named`: that model is asked first, and where it cannot write the session's own is, once, inside the same step.
  - **Fitted to the writer:** its request holds no more than its own context: long messages are cut to their beginning and end, then messages in the middle are left out, and the timeline says "The older part was shortened to fit that model’s context." The summary is capped by what the session's model can hold and by the writer's own most output. The named model is loaded by its own settings, never the chat's context size or keep-alive.
  - **E, the fallback, once, with the reason in the timeline:** the host deleted or not answering, the model gone, not allowed, **its context not known**, too small even shortened, the request failed (after the two tries any summary has), an empty reply. A stop while the named model writes asks no other. Where both fail, the ending's words are the own model's.
  - **The record** gains `writer` (`{hostId, model, hostName}`) where another than the session's own wrote, or `insteadOf` with `error` where the own wrote in its place; neither at the default, so a default summary's record and request are today's. The cost is by the writer's prices and counts toward the run.
  - **`sessions/compact`** answers `writer` on a dry run where the settings name one; an explicit `target` still wins, with no fallback. A compact asked for while a run works goes by the settings that run began with.
  - **D as built:** `Descriptor.brought` (false for this setting alone); `check_settings` refuses it in a recipe's layer, which an imported agent is checked by: "agent.summary_model is yours alone to set: a recipe or an imported agent may not bring it." **An agent of the person's own that is exported with the setting is so refused when imported again,** whole, until the setting is taken out of the file. A request's overrides (the command's, a client's) are not barred.
  - **The window:** `ModelSettingRow` (`widgets/setting_rows.py`), a role's picker of the chat models a tab may use; no row drew a setting of the kind `model` before. On the Limits page, choosing **The session’s own** is stored as the session's own value and holds over Preferences; Reset goes back to Preferences. The compact's dialog says "{0} writes the summary: the conversation is sent to that model’s host."
  - **Decided by the builder and accepted by the lead, the user's to change:** a named model whose context is not known (Ollama with no size given) is not asked, since its host would cut the older part without a word; the words say to give it a Context Size in Manage Models.
  - **Strings:** eleven added, none changed. The setting's help: "The model that writes the summary when an agent’s session or a chat is compacted. The conversation is sent to that model’s host, without asking, also where the host is paid. Where the model cannot write it, the session’s own does."
  - **Less than proved, said here:** the whole record, the shortened request and the cost are tested for a compact between runs; a run's `full` and `auto` for who wrote, `refused` also for the cost and the next request; the paid host only between runs; no window test of a chat's tab handing `writer` to the dialog; no real model (WP-344).
  - **Tests:** `tests/test_compact_writer.py` (20, **added to `tests/run_core.py`**), `tests/test_compact_writer_window.py` (3 window tests; under the delay aid, 16 handoffs). That the default sends today's bytes rests on CI's run of the compact's files, none of whose expected values changed.

### WP-341. Old tool results trimmed

- **What it builds:** in an agent's run, before a summary is made, large results of the older part are sent as a short line that names the tool and the handle, which the agent reads again with `read_result`. No model is asked. If that brings the request under the share, no summary is made.
- **In one go, and kept:** which results are trimmed is written in the log, so that every later request sends the same bytes and the host's cache holds.
- **What it must keep:** the recent part whole; a skill's text; a result with no handle, or whose handle cannot be read again; nothing trimmed where the agent does not have `read_result`.
- **To settle at its start:** which results have a handle today; the least size worth trimming.
- **Tests.** `test_agent_summary`, `test_agent_loop`, `test_result_fits`, `test_timeline`.
- **Done when,** proposed: a scripted run with ten large results goes on with no summary, and reads one of them again whole.
- **Settled at its start (2026-12-25), ruled by the lead from a survey of the source; the user's to change:**
  - **Which results have a handle today:** `fetch_url` always; `shell`, an ended `command` and `git`, for any output; `ls`, `find` and `grep` only when cut; `search_collection`, `generate_text`, `decide`; an MCP tool's text; any structured result over the limit. **None, and so kept whole:** `read`'s pages, `read_result`'s own pages, a skill's text, a running command's new output, `wait_agent`, the lists. So the commonest large result, a file read, is never trimmed.
  - **The least size worth trimming:** 1,024 tokens as the run measures the message; a constant (`trimming.LEAST`), not a setting.
  - **When:** before a summary a run would make because a request does not fit, after a host's refusal, or by Autocompact. **Not** before a compact a person asked for, between runs, or in a chat.
  - **No setting and no switch.**
- **As built (2026-12-26, `e26a88d`):**
  - **`src/agent/trimming.py`,** called by `AgentKind._trim` at the head of `_full`, `_early` and `_refused`. Where the request built again fits (under the share for Autocompact, under the context else), no summary is made and no model asked; otherwise the summary follows in the same turn, over the trimmed messages.
  - **What is sent in place of a result,** one rule for every tool: each line of the message that the stored content holds goes, and every other line stays, with one English line where the first went: "[To make room, Tureen left out here what {tool} gave, about {n} tokens. It is kept as {handle}. {how to read it}]". So a command's exit line and notes, a page's title and address and a listing's head stay; the first line of a call that failed always stays. **A result is trimmed only where at most a quarter of it is left** (`trimming.SHARE`, the builder's figure, accepted by the lead): an MCP result whose artifact is its structured value and not its text is so left whole.
  - **The record** is one `CUSTOM` event for each trimming, `io.github.jackrabbithanna.Tureen:trimmed`: the reason, each result's call id, tool, handle, tokens before and after, **and the very words sent for it from then on**, so that the bytes never vary; the first event that names a call holds. `context_of` sends those words in every later request of the session, after a restart and in a later run. It has no `text` and is never taken for a summary. `RunStore.context_details` reads it. Schema 47.
  - **The measure begins anew at a trimming,** as at a summary (the host's earlier ratio is kept as the scale).
  - **Not again at once:** after a trimming nothing is trimmed or summarised early until the request has grown by the least worth it from what the trimming left, read from the log across the session's runs. A refusal trims at most once in a turn; refused again, a summary follows. For a request that does not fit, the tokens trimmed count toward "worth summarising", so that no run that would have been summarised before now ends for "too little".
  - **On screen:** a line in the timeline, "Old tool results trimmed", with "{0} old tool results were trimmed to make room: about {1} tokens became about {2}. The next request holds about {3}, where it held {4}."; the same in `tureen history show` and during `tureen run`; an export's Markdown says which handles, and its JSON carries the record.
  - **Said here, not mended:** a later run of the session that has `read_result` switched off is still sent the short lines, which name a tool it lacks (`{{handle}}` still works there); a trimming restarts the host's cache even where it saves little, which the growth rule bounds; the rule was run on a command's output, a failed call, JSON, passages, an image and a missing artifact, and **not on real `fetch_url`, listing, git or MCP results,** which follow from the rule and a reading of the source; no test shows that a chat trims nothing (only the agent's loop calls it). What a changed history costs in reasoning on OpenAI is WP-344's to measure.
  - **Strings:** two added (the timeline's title, and the line in singular and plural).
  - **Tests:** `tests/test_trimming.py` (19, **added to `tests/run_core.py`**), one window test in `tests/test_compact_dialog.py`.

### WP-342. Undo

- **What it builds:** **Undo** on the compact's marker, as G has it: the next request is sent as if the compact had not been made. The log keeps both.
- **What it must keep:** an undone summary is never sent, nor carried into a later one; Undo brings back an earlier summary where there was one.
- **Done when,** proposed: compacted and undone, a chat's and an agent's next request are byte for byte what they would have been.
- **Settled at its start (2026-12-26), ruled by the lead; the user's to change:** only a compact **between runs** can be undone (the person's Compact…, Compact and Try Again, a chat's Autocompact), until the next message is sent or a run begins (G); one made during a run has none. A new call, no schema change. Trimmed results (WP-341) are not undone.
- **As built (2026-12-26, `0ecb6ad`):**
  - **The call:** `sessions/undoCompact`, `{contextId, taskId?}` → `{taskId, figures}`; `taskId`, given, is the compact a window shows, so that a stale window undoes no other. Refused in words: "There is no compact to undo." (also for one made during a run), "A message was sent or a run began since the compact, so it can no longer be undone.", "A run or a compact of this session is under way. Wait for it or stop it, then undo.", a session that is neither a chat's nor an agent's, one that is gone. An MCP client and A2A have no way to it.
  - **The record:** a run that is over takes no event more, so **an undo is a run of its own of the kind `compact`,** written whole and completed in one transaction (`RunStore.start_run(events=…)`), whose one event, `io.github.jackrabbithanna.Tureen:compactUndone`, names the compact's run and its summary's sequence. No model is asked. Schema 47.
  - **How it is read:** `RunStore.context_details` leaves out the undone compact and the run that undid it, whole, so everything built from the log is as if the compact had never been made: the next request byte for byte (tested against the answer from before the compact, after a restart too), the next compact's request, and whether a chat's Autocompact is due. **So with Autocompact on, the next Send may compact the chat again.**
  - **Twice:** after a second compact is undone the first is in force again, and can itself be undone where only compacts came after it.
  - **What ends it:** any run of the session that is no compact, whatever came of it (`RunStore.followed`). **A turn that failed before its host was asked counts as a message sent.**
  - **The window:** `src/widgets/compact_undo.py`. **Undo** is a flat button on a line of its own under the chat's marker and under the agent's note; undone, a chat's marker goes and the agent's note stays with "This compact was undone: the model is sent the earlier work again." A run begun in another window or by a command was not followed into an open tab before; **`WindowLink` now tells the tab of it** (`run_noticed`), which takes the button away, and where that run is a completed compact or an undo and nothing else is unknown to the tab, the tab follows it, so the marker goes there too.
  - **The readers:** `tureen history show` and an export's Markdown say that a compact was undone; an export's JSON marks the undone summary `undoneBy`, with the undoing run's id. What the compact cost stays in the session's spending.
  - **Mended by the lead in review:** a run written over was held in the store's memory as one at work (`_keep`); it is now let go of.
  - **Less than proved, said here:** a connection lost during the undo's call (the tab would say it failed though it was written); the agent's "was undone" note in a second window; the same line on the Activity window's page; that trimmed results stay trimmed after an undo has no test of its own.
  - **The pages** (`documentation/chats.md`, `agents.md`) are WP-344's to write.
  - **Strings:** six added ("Undo", "The compact was not undone: {0}", the note's line and the three refusals).
  - **Tests:** `tests/test_compact_undo.py` (24, also over the socket; **added to `tests/run_core.py`**), `tests/test_compact_undo_window.py` (7 window tests; under the delay aid, 125 handoffs).

### WP-343. Rebuilt from the full history

- **What it builds:** a choice in Compact's dialog, **Rebuild from the full history**, shown where there is an earlier summary: the older part is read from the log again, and not from the summary of it.
- **In passes:** a history longer than the model's context is summarised a part at a time, each with the summary of the parts before. The dialog says about how many requests that is before it starts.
- **What it must keep:** one that is stopped or fails leaves the earlier summary in use; a cost budget holds.
- **Done when,** proposed: a fact in the first turn that the first summary lost is in the rebuilt one's request; a history of five contexts takes the number of requests that was said.
- **Settled at its start (2026-12-26), ruled by the lead; the user's to change:** a flag `rebuild` on `sessions/compact`, between runs only; the dry run says the number of requests; one record, of the last request; the cost budget is held before each request but the first.
- **As built (2026-12-26, `7db9330`):**
  - **The call:** `sessions/compact` takes `rebuild`. A dry run answers `earlier: true` where a summary is in force (the dialog shows the choice only then) and, with `rebuild`, `requests`. Refused in words: "There is no earlier summary to rebuild from." (a dry run too), "A run of this session is under way. Wait for it or stop it, then rebuild from the full history.", and beside a chat's `turn`. The compact's record holds `rebuild: true`.
  - **What is read:** the whole history with no summary in its place, neither the one in force nor any before it (`summary.Rebuild`, `Passes`). Old results trimmed (WP-341) are read as their short lines. An undone compact (WP-342) is not read.
  - **What is kept word for word:** worked out for the whole history within the model's context, and not for the small request left after a compact, where the kept part and the summary would both be tiny. **So the next request may hold more after a rebuild than before it;** the words give both figures.
  - **A context not known** (an Ollama model before it has said): the most the session's requests held, now or before any of its summaries, stands for it.
  - **In passes:** each part is the most messages that fit the context of the model that writes, less the summary's cap, the outline and, after the first, the summary of the parts before, counted as no shorter than its cap. An agent's part ends before a reply or a user's message, never between a call and its result; a chat's between turns. One message with its results, or one turn, too large alone is a part of its own, shortened as ever.
  - **The number said beforehand** is worked out by the same rule as the requests are made (`Passes.end`). It can differ where a summary is longer than its cap, where another model than was reckoned with ends up writing, and by a request tried again after one that failed, which is not counted. In the test of a history over five contexts it was exact.
  - **The record:** one summary, reason `asked`, with `rebuilt`, the number of requests; `usage`, `cost` and `fitted` are of all of them together, `tokens.before` what the next request held with the earlier summary. The summaries of the earlier parts are in no log.
  - **Stopped, failed, over the budget:** nothing is written and the earlier summary stays in use. The budget is the compact's own spending against `limits.cost_budget` of the session's settings and profile, asked before every request but the first; it ends the rebuild when over, not at, as in a run; a cost no host reports never ends it. "The compact has spent ${0}, more than the cost budget of ${1}, so it was ended. The earlier summary stays in use."
  - **Another model writing (WP-340):** it writes each part by its own context; from the part it fails at, the session's own writes that part and the rest, and the record says `insteadOf`. **The dry run with `rebuild` may ask that model's host for its context,** for five seconds at most; no model is asked. Where the host cannot say, the number is the session's own model's.
  - **The dialog:** a check button, **Rebuild from the full history**, its words wrapping, a dim line under it ("The summary is written from everything said before, and not from the earlier summary, which it replaces.") and, while it is on, "This takes about {0} requests to the model." Both looks are asked off the main loop before the dialog opens, so switching is immediate; where the second fails the choice is not shown. **A plain look may say "too little to win" while a rebuild is worth it,** as is usual just after a compact: Compact is then insensitive until the choice is on.
  - **The readers:** the timeline's note, a chat's marker, `tureen history show` and the Markdown export say "It was rebuilt from the full history, in {0} requests to the model."
  - **Less than built or proved, said here:** the progress line does not say which request of how many ("Compacting earlier work" as ever); an earlier part's summary cut off at its length is not marked, only the last one's; no test of its own for trimmed results read as trimmed, for a plan, a plan document or skills kept through a rebuild, for a rebuild after a refused turn, or for the five seconds.
  - **Tests:** `tests/test_compact_rebuild.py` (22; **added to `tests/run_core.py`**), `tests/test_compact_rebuild_window.py` (6; under the delay aid, 46 handoffs).

### WP-344. The command, the user's pages and the real check

- **The command:** a session compacted from the command line, with words on what to keep. Its form is settled at its start.
- **The pages:** a section on Compact in [chats](../../../documentation/chats.md) and [agent runs](../../../documentation/agents.md#summarising); `model-updates.md`; what is lost, what is kept, and that a compact costs a request and most of the host's prompt cache once.
- **The real check:** a small local model and the cheapest hosted one. Ten facts are planted in a long chat and a long run, and counted after one compact, after three in a row, and after a rebuild. The results are written here, whatever they are.
- **Settled at its start (2026-12-26), ruled by the lead; the user's to change:** the command is an action of `tureen history`: `tureen history compact ID [--keep WORDS] [--rebuild] [--dry-run] [--json]` and `tureen history compact ID --undo [--json]`. It asks nothing before the request for the summary: the command is the person's own asking, as the button is.
- **As built (2026-12-26, `576de8b`):**
  - **The command** (`src/cli/history.py`): it says first what the next request would hold and what the dialog says besides (pictures and PDFs no longer sent, another model that writes, about how many requests a rebuild takes), follows the compact as any run a command starts (`Runner.follow`, new: `Runner.run` goes through it), Ctrl+C stopping it, and says what came of it in the timeline's words. Figures and results on standard output; the step, reasons and refusals on standard error.
  - **Statuses:** 0 where made, where there is too little, with `--dry-run`, and where an agent's run under way is to make it (said, not waited for); 1 where the engine refuses or the compact fails; 2 for an unknown session, one of another kind, and `--undo` beside another option; 130 on Ctrl+C.
  - **`--json`:** no look first; one object, the call's answer and, once a summary was written, `compact` with those of `tokens, usage, cost, writer, insteadOf, fitted, rebuilt, truncated` its record has, never its text.
  - **A dry run is a Write call** in the engine, so a command that Tureen's own agent started is refused it too.
  - **The dialog's lines** moved to `run_words`, shared by the window and the command, their words unchanged.
  - **The pages:** `documentation/chats.md` (Compact with what is kept, what is lost and what it costs; Undo; Rebuild from the full history), `documentation/agents.md` (Compact as one account; "no budget limits it" corrected, since a rebuild is held to the budget), `documentation/command-line.md`, `documentation/model-updates.md` (a row `summary-outline` for the agent's outline, the asking's words and the note), the three completion scripts and the manual page.
  - **Less than proved, said here:** Ctrl+C is tested by an interrupt in the test's process, not by a signal to a child; no test of a service that never answers the compact's call; the translations of the nine new strings are the builder's.
  - **Tests:** `tests/test_cli_compact.py` (15; **added to `tests/run_core.py`**).

#### The real check (the lead's, 2026-12-26)

**How.** A harness on a scratch store, the source an export of the committed tree at `7db9330` (`/var/tmp/tureen-step14/real/check_compact.py`, `run-compact.sh`; the logs in `/var/tmp/tureen-step15/real-*.log`). Ten facts (a door code, a train's time, a supplier's name, an invoice number, a neighbour's name, a date, a network's name, a temperature, a number plate, a budget), each counted by its value.

- **The chat:** twelve turns of about 400 tokens, a fact in the middle of each of the first ten ("Please note this for later: …"), then Compact as the dialog asks it. For three in a row, two turns without a fact before each further compact.
- **The agent:** a run that reads ten files of a folder with `read`, each holding a line "For the record: …", then Compact between runs; for three in a row, runs that read two more files each until a compact is worth it.
- **Counted:** the facts in the summary's text; then the model asked to list them all (**recall**), and asked three of them by name (**pointed**).
- **The models:** `google/gemma-4-e2b` on LM Studio (another machine), loaded at 8,192 tokens for the chat and 16,384 for the agent; `gpt-5.4-nano` on OpenAI, about a million input tokens in all, over half of them cached, **about $0.15 by the list price** (the scratch store reckoned no cost for the model). No other service was called.

**Facts of ten in the summary.**

| | One compact | Three in a row (after each) | Rebuilt |
| --- | --- | --- | --- |
| Chat, gemma-4-e2b at 8k | 5, 5, 5, 6, 8 (five runs) | 6 → 7 → 7; 8 → 9 → 9 | **5** (from 9; one request of 5,736 tokens) |
| Chat, gpt-5.4-nano | 9 in nine runs, 8 in one | 9 → 10 → **4**; 9 → 9 → 8; 9 → 9 → 9; 8 → 10 → 10 (low reasoning effort) | 10 (from 8; one request); 10 (from 9; **two requests, as said**, the context set to 7,000) |
| Agent, gpt-5.4-nano (context set to 24,000) | 8, 8, 9 | 9 → 10 → 9; 8 → 10 → 10 | 10 (one request of about 12,000 tokens) |
| Agent, gemma-4-e2b at 16k | **0, 0, 0** | 0 → 0 → 0, twice | **0** |

Where a count rises in a row, a fact's turn or result was still sent word for word at the compact before and was taken in by the next.

**What the model then answered.**

| | Recall (list all ten) | Pointed (three by name) |
| --- | --- | --- |
| Chat, gemma, after one | 6 and 6 (the summary's and one from a turn still sent) | 1 of 3 in the run asked |
| Chat, gemma, after three | 7 | — |
| Chat, gemma, after the rebuild | 5 | — |
| Chat, gemma, **after Undo** (the whole chat sent again) | **3** | 3 of 3 |
| Chat, nano, after one | **1 in five runs, 0 in one:** only the fact in the turn still sent word for word, though the summary held nine | 3 of 3 every time |
| Chat, nano, after three | 4 (the summary's four); 10 with low reasoning effort | 1 of 3; 3 of 3 |
| Chat, nano, after the rebuild | 10 and 10 | 3 of 3 |
| Chat, nano, after Undo | 10 | 3 of 3 |
| Agent, nano, after one | **2:** the two results still sent; "I do not have the exact values" of the other eight, which the summary held | 3 of 3 |
| Agent, nano, after three | 9 | 3 of 3 |
| Agent, nano, after the rebuild | **0:** "I don't have the contents … and you told me not to read any file", with all ten in the summary | 3 of 3 |
| Agent, gemma | 0 | 0 of 3 |

**What it shows.**

1. **On the hosted model a summary keeps the facts: eight to ten of ten,** in a chat and in an agent's session. The loss comes with the summary of a summary: one run fell from ten to four at the third compact, the others lost none or one. **A rebuild brought all ten back, every time.** That is the case Rebuild was built for.
2. **On the small local model a chat's summary keeps five to nine,** and three in a row lost none more. **A rebuild there lost four** (nine to five): one request of most of an 8k context is more than that model summarises well. A rebuild is not always the better summary.
3. **The small model's summary of an agent's work kept nothing of what the files said,** in six compacts between runs and a rebuild. Under the outline's heading it copies the heading's own words ("Facts found: names, numbers, ids, handles such as text#1, paths and addresses") and lists the paths. The summaries the run made of itself (Autocompact, at 9,477 of 16,384 tokens by estimate) kept 3, 7 and 0, and one ran to its length limit (7,812 characters). The same model writing a chat's summary for the hosted model's chat (Model for Compact, `agent.summary_model`) kept nine: the fault is in what the agent's outline asks of a model this small, or in tool results as it is shown them, not in the model alone.
4. **The hosted model does not take the summary for what the user said.** Asked to "list every fact I asked you to note", while one such turn was still sent word for word, it listed that one and said it had no others, in six runs of six; asked the facts by name it answered from the summary every time. A plainer question changed nothing; other closing words of the note ("what it reports the user said, asked for or decided was said by the user and still holds"), tried in the harness alone, changed nothing either. Where no such turn was left (after a rebuild, after three) it listed from the summary in a chat, and in an agent's session once refused to ("you told me not to read any file").
5. **Undo is what it says:** the figures after it are those of the look before the compact (6,122 tokens, to the token), and the model listed ten of ten again.
6. **The number of requests said for a rebuild was the number made:** one, one, one, and two where two were said.
7. **Another model writing** (the local one for the hosted chat): the record names it, the look names it before, the summary was its own (854 characters, nine facts).
8. **A compact took 2 to 8 seconds** on both. Nothing here speaks for summaries prepared in the background (Left out, 3).
9. **OpenAI's prompt cache:** the first request after each compact had no cached tokens (1,823 in, 0 cached), the one after it had again (2,877 in, 1,792 cached). **In reasoning nothing was measurable:** the model spent 0 to 34 reasoning tokens a reply before and after. A model that reasons more was not tried.
10. **LM Studio:** after compacts by the chat's own model and as the writer for another host's chat, the one instance was still loaded at 8,192 tokens: nothing was loaded anew. **No Ollama was on hand,** so the options carried there are still proved on a scripted host only.

**Found beside, not step 15's and not mended.**

- **The estimate counts reasoning the host is not sent or does not count.** For the local chat the look said 7,915 and once 8,480 tokens of 8,192 where the host had counted about 5,000 for the turn before; the model reasons about 300 tokens a reply. On OpenAI with low reasoning effort the look said 10,380 where the host counted about 5,400: the encrypted reasoning parts are counted by their size. So the share of the context said, and Autocompact's moment, come early for a model that reasons.
- **At 400,000 tokens of context a look at the agent's session said too little to compact** (6,335 older where 10,726 are the least): by design, and why the hosted agent was measured with its context set to 24,000.
- **An agent sent with no tools still has the skills' tools,** and called `load_skill` when asked to recall.
- **The harness's own fault:** a reasoning switch OpenAI does not take ended every turn before the host was asked ("Invalid thinking setting"); Compact then summarised the user's twelve messages alone, with nine facts. The run was made again with a reasoning effort.

### The wide run (2026-12-26)

**Made, whole:** the set's last tree run three times by CI, on both kinds of runner, and every window test file the set changed run whole under the delay aid here.

- **CI:** `a05382a` (the mend of WP-344, `[arm]`), then twice more on the same tree by two empty commits, `7be159e` and `5c4431e`, each with `[arm]` (the token may not ask GitHub to run a workflow again). **All three green, every job:** core in three parts, the Flatpak's tests in five parts on x86 and on ARM, conformance.
- **Under the delay aid, whole, each OK:** `test_compact_dialog` 8, `test_compact_writer_window` 3, `test_compact_undo_window` 7, `test_compact_rebuild_window` 6, `test_preferences` 67, `test_agent_view` 105.
- **Why whole:** the set changed what a window is told of a run (the notices of a compact, of an undo and of a rebuild), which is where a test that passes on one machine fails on another.

## Stop and look

The user's, after WP-344.

**For the user at this stop (2026-12-26).** All nine packages are built and pushed; the real check's results are [under WP-344](#the-real-check-the-leads-2026-12-26). What the lead ruled and what it found, for the user's word:

- **A. The rulings of WP-340 to WP-344,** each under its package's "Settled": Model for Compact is itself the consent for a paid host, and a recipe or an imported agent may not bring it; old results are trimmed from 1,024 tokens, with no setting; Undo is for a compact between runs only, until a message is sent or a run begins; Rebuild is between runs only and held to the cost budget; the command is `tureen history compact`.
- **B. The small local model's summary of an agent's work kept none of ten facts** (finding 3). The lead recommends a shorter outline for an agent's summary where the model is small, or that the Small Model agent names what to do; not built, since it changes the outline the user is to read (point 7 below).
- **C. The hosted model does not list from the summary what "I asked you to note"** (finding 4). Other closing words did not help. The lead recommends no change on this evidence, and that the summary's heading "Facts" be looked at with the outlines.
- **D. A rebuild lost facts on the small model** (finding 2). The page says that a rebuild may hold more, not that it may be worse; a sentence could say so.
- **E. The estimate counts reasoning** (found beside): Autocompact comes early for a model that reasons. Older than this step; a package of its own if wanted.
- **F. After an Undo with Autocompact on, the next Send may compact again;** a turn that failed before its host was asked ends the Undo as a sent message does.
- **G. The progress line of a rebuild** does not say which request of how many.
- **H. Tests added to `tests/run_core.py`,** which CI's core job runs without GTK and this machine cannot: `test_compact_writer`, `test_trimming`, `test_compact_undo`, `test_compact_rebuild`, `test_cli_compact`.

It holds at least:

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
