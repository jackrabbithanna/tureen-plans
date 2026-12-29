# Development plan

How the [architecture](../architecture.md) is built, in pieces small enough for one agent to finish and prove.

**Proposed on 2026-11-28. The way of working was decided the same day** ([below](#decided-on-2026-11-28)). The cutting into packages and their order are still my proposal, not yet discussed package by package. Steps 1 and 1b of the [build order](../architecture.md#build-order) are in detail. Steps 2 to 8 are outlines, to be detailed when step 1 has landed and shown what it changes. **Step 2 was cut into packages on 2026-11-30,** on [its own page](step-2.md).

| Page | What it holds |
| --- | --- |
| This page | The stages, the packages, what each needs and how it is proved |
| [Step 2](step-2.md) | Step 2's packages, each in detail, and what was decided for them on 2026-11-30 |
| [Step 3](step-3.md) | Step 3's packages, each in detail, and what was decided for them on 2026-12-01 |
| [Step 4](step-4.md) | Step 4's packages, each in detail, and what was decided for them on 2026-12-02 |
| [Step 5](step-5.md) | Step 5's packages, each in detail, and what was decided for them on 2026-12-04 |
| [Step 6](step-6.md) | Step 6's packages, each in detail, and what was decided for them on 2026-12-04 |
| [Step 7](step-7.md) | Step 7's packages, each in detail, and what was decided for them on 2026-12-05 |
| [Step 8](step-8.md) | Step 8's packages, each in detail, and what was decided for them on 2026-12-06 |
| [Step 9](step-9.md) | Step 9's packages, each in detail, and what was decided for them on 2026-12-11 |
| [Step 10](step-10.md) | Step 10's packages, each in detail, as the user describes them from 2026-12-13 on |
| [Step 11](step-11.md) | Step 11's packages, each in detail, as the user describes them from 2026-12-19 on |
| [Step 12](step-12.md) | Step 12's packages, each in detail, as the user describes them from 2026-12-20 on |
| [Step 13](step-13.md) | Step 13's packages, each in detail: skills, as the user decided them on 2026-12-20 |
| [Step 14](step-14.md) | Step 14's packages, each in detail: a model's context and the limits, a plan document, web search on OpenAI hosts, and PDFs on more hosts, as the user decided them on 2026-12-24 |
| [Step 15](step-15.md) | Step 15's packages, each in detail: Compact, for chats and agents, as the user decided it on 2026-12-24 |
| [Step 16](step-16.md) | Step 16's packages, each in detail: more of the APIs of OpenAI, Anthropic, OpenRouter, Vercel and LM Studio, as the user chose them on 2026-12-24 |
| [Step 17](step-17.md) | Step 17's packages, each in detail, as the user chose them on 2026-12-26: the library's documents for outside clients, other servers' resources and prompts, agents adding to collections, live text in a tool's card, a notification from an agent, memory, a run's changes in one view |
| [Step 18](step-18.md) | Step 18's packages, each in detail, as the user decided them on 2026-12-26: the chat's composer in pages, as an agent's is, the web on by default, thinking levels for agents and their sub-agents, and an agent's memory on its Folders page. Planning is open |
| [Step 19](step-19.md) | Step 19's packages, each in detail, as the user decides them from 2026-12-27 on: a daemon that gives way to a new build, and a chat's pages at half of the height. Planning is open |
| [Step 20](step-20.md) | Step 20's packages, each in detail, as the user decided them on 2026-12-27: diagrams in Mermaid, drawn offline, in plans and replies and as named diagrams with a history of their own |
| [Step 21](step-21.md) | Step 21's packages, each in detail, as the user decided them on 2026-12-28: one connection kept open for a run on a ChatGPT plan, so that OpenAI's cache is used, plan use allowed once in Manage Hosts, fewer questions by default, and the checklist first on the Plan page |
| [Step 22](step-22.md) | Step 22's packages, each in detail, as the user decided them on 2026-12-28: a pane at the right of an agent's tab, for which the window grows, with the plan, a run's changes and the tools in it |
| [Package proposals](package-proposals.md) | What could be built after step 10: a list of options, none decided |
| [Source map](source-map.md) | Where today's code sits and what changes it |
| [Agent brief](agent-brief.md) | The rules every building or reviewing agent is given |
| [Lead prompt](lead-prompt.md) | The prompt for the session that runs a package with subagents |

## What a package is

- **One piece of work that leaves the app working.** After it, the whole test suite passes and the app starts.
- **It names its plan sections.** The plans say what and why. The package says which sections apply.
- **It has a "done" test** that an agent can run.
- **It ends with one commit, made by the lead session** once its checks pass (decided on 2026-11-28). No subagent commits, and nothing is pushed.

## How a package is built

| Step | Who | What |
| --- | --- | --- |
| 1 | Lead session (Mythos 5.2) | Reads the package and its plan sections. Writes the builder's brief. |
| 2 | Builder subagent (Opus 5.5) | Writes the code and its tests. Runs [the narrow set](#how-the-tests-are-run-since-2026-12-24) (B1 to B5) and nothing else. Reports what it did, what it could not do and what it found that the plan did not expect. |
| 3 | Lead session | Reviews the diff against the plan sections: faults, departures from the plan, an old path left beside the new one. Sends faults back to the builder. |
| 4 | Lead session | With the builder finished, runs `tools/package-checks.sh` once. No test subagent, no whole suite, no second run of the builder's tests. |
| 5 | Lead session | Commits the package on the step's branch and pushes it; CI runs the whole suite. Writes findings into the plans where a plan was wrong. Tells the user what landed. |

**The table is as it stands since 2026-12-25.** As decided on 2026-11-28, a test subagent ran the whole suite here for each package and the lead did not push; the user changed that on 2026-12-04 (CI runs the suite, the lead pushes to the step's branch) and on 2026-12-24 and 2026-12-25 (what is run here is narrow).

### How the tests are run, since 2026-12-24

**Tightened on 2026-12-25; this section replaces every older rule on tests, wherever it stands.** [What was decided and why](#decided-on-2026-12-25-tests-only-where-they-can-tell-something). It binds the lead, every builder and every reviewer. **Where a brief, a prompt or a step's page asks for more tests than this section, this section wins:** run what is here, and say in the report which line of the brief you did not follow.

The rule in one sentence: **on the development machine a test is run only if this package wrote it, changed it, broke it, or it is one of the fixed checks below; everything else is CI's.** The machine takes about ten times as long as a CI runner for a window test.

**1. The builder** runs these five things and nothing else:

| | What | How, and how many times |
| --- | --- | --- |
| B1 | Test files it **added** | Whole, once. A new *window* test file: three times, and once under the delay aid. |
| B2 | Tests it **added or changed** in a file that was there | **By name,** once. A *window* test: three times by name, and once by name under [the delay aid](tools/README.md#run_delayedpy-find-tests-that-read-the-window-too-early), which must say it delayed more than 0 handoffs. |
| B3 | Tests that were there and that its change **breaks or must change,** found by grep for the name, figure or words it changed | By name, once after the mend. |
| B4 | The **fixed checks** whose trigger applies (the table under 3) | Once, at the very end, after the last edit: `tools/package-checks.sh`. |
| B5 | `core-loads.sh`, for a test file it added to `tests/run_core.py` | Once. |

- **While it writes,** a builder may run the one test it is working on, by name, as often as it needs. A test that failed is run again alone, not its file.
- **"Three times" is for window tests only** (a test that opens a window or a widget). An engine, store, command or documentation test is run once.
- **It never runs:** the whole suite; an old window test file whole; a file because it *touches*, *uses* or *tests* a module it changed; a file a second time because "the tree has changed since".
- **It reports "left to CI":** the test files that touch what it changed and that it did not run, by name. Finding them is a grep, not a run.
- **A fix round** runs the tests it added or changed in that round, by name, and B4 once more at its end.
- **If local testing passes thirty minutes in all,** it stops testing, reports what ran and what did not, and leaves the rest to CI.

**2. The lead** runs one thing, once for each package, **after the builder's last report, with no builder at work in the tree:**

| | What | How |
| --- | --- | --- |
| L1 | `ruff`, `mypy`, the check of type hints, and the fixed checks whose trigger applies | `tools/package-checks.sh TAG trigger…`, once. |
| L2 | A test the lead itself wrote or changed | By name, once (a window test as B2). |

- **It does not run the builder's tests again,** and makes no list of files "to be safe": it reads the diff and the builder's result lines, commits, pushes, and goes on. (On WP-339 the lead ran 52 whole files for 45 minutes; the lead's runs of WP-336 to WP-339 were 208 files and 169 minutes, and found one failure, in a test the builder was still writing.)
- **A builder must not be editing while the lead checks:** the one failure above was that.
- **If CI is red,** the lead or a builder runs the failing test by name, mends it, and pushes a further commit. No commit is amended. A test that failed on time alone is mended by the helper that fits (**5** below), not by a longer timeout.

**What a brief says about tests, and what it may not.** A brief's section on tests has exactly three parts: the **cases to write**; the **triggers** that apply; and the files **left to CI.** It does not list files to run whole, does not ask for "any other file that tests a module you changed", and does not repeat this section in its own words: it links it.

**3. The fixed checks.** Fast checks (none opens the app's window but two tests of the Preferences dialog, by name) that a package breaks without knowing it. The triggers are the script's arguments; without one, only the source's checks run:

| Trigger | Give it when the package | What runs |
| --- | --- | --- |
| (none) | always | `ruff`, `mypy`, `annotations.sh` |
| `module` | added a module under `src/`, or an import in one | `test_architecture`, `test_window_imports`, `test_cli`, `test_mcp_bridge` |
| `string` | added, changed or removed a string shown to a person | `test_i18n` |
| `page` | changed a page under `documentation/`, or a label, figure, default or command that one states | the nine `test_*documentation` files |
| `call` | added or changed a call or notice of the engine | `test_client`, `test_socket`, `test_own_calls` |
| `setting` | added or changed a setting or its row | `test_settings_store`, `test_settings_import`, `test_settings_file`, `test_sent_figures`, `test_checklist`; by name the list of rows in `test_preferences` and the leak test in `test_model_tools` |
| `table` | added a table, a column or a migration | `test_upgrade`, `test_upgrade_warning`, `test_run_schema`, `test_checklist` |
| `tool` | added a tool or changed what a run is offered | `test_new_agent`, `test_os_read`; by name the lists in `test_mcp_server` |

```sh
docs/new-features/development/tools/package-checks.sh wp340 module string page setting   # its last line says passed or FAILED
```

The script takes triggers, not test files, and refuses anything else, so that the list cannot grow by habit. **To add a file to it,** it must have been the cause of a red CI run at least twice, and take under a minute on a runner; write the runs beside it here.

**4. CI is the wide net.** The lead pushes after its review and goes on with the next package. Every push runs, on the step's pull request:

| Job | What | Parts | When |
| --- | --- | --- | --- |
| `core (K)` | The core tests on Python 3.11 with no GTK (`tests/run_core.py`); `ruff` and `mypy` in part 1 | 3 | every push |
| `flatpak (ubuntu-26.04, K)` | The whole suite in the Flatpak on xvfb, x86_64 | 5 | every push |
| `flatpak (ubuntu-26.04-arm, K)` | The same on aarch64 | 5 | **only where the pushed commit's message holds `[arm]`,** on a push to `main`, or by hand |
| `conformance` | The MCP conformance suites | 1 | every push |

- **`[arm]` is required twice:** on the last commit of a set of packages, and on the last commit before the pull request is merged. Where that commit is already pushed, push an empty one: `git commit --allow-empty -m "run ci on arm as well, at the end of the set [arm]"`. It is not put on other commits: the ARM jobs were 97 of a push's 247 machine-minutes. **A pull request is not merged until an `[arm]` run of its last source is green.**
- **The parts** are `TUREEN_TEST_PART=K/N`, balanced by the seconds each file took (`tests/seconds.json`; a new file counts as five seconds until it is recorded, and needs no list). When one part takes half as long again as another, record the seconds anew from a run's artifacts: `tools/test_seconds.py` says how. `tests/test_suite_parts.py` holds each job's matrix to the number its step asks for.
- **The lead reads the result** with `gh pr checks`, and a failure with `gh run view --log-failed`. The Flatpak jobs' full log, with the seconds each test file took, is in each part's artifact, `validation-<runner>-part<K>`, at `_build/meson-logs/testlog.txt`.

**5. Writing a test that does not fail now and then.** Six of the sixteen red runs of step 14 were tests that read the window too early. Before a window test is written, read the helpers in `tests/test_ui.py` and use them:

- **Wait with `pump_until` on the very condition asserted,** not on "idle", and not on something that happens before it.
- **Never keep a row's widget across a wait.** The list binds widgets only to the rows near what is on screen, and may bind another: look the row up each time and bring it into view, `shown_row(timeline, row_id)`.
- **An exact list of the engine's notices over a socket** starts from `heard(engine, wait)` of `tests/engine_modes.py`, which lets go of the notices of calls made before.
- **A window test case runs as the application does,** its engine over the socket: its `setUp` is `test_ui.UITests.setUp`, or calls `window_modes.connect(self)` before any view is made. There is one setup, and no second copy of a test in another. What a test writes straight to the store, the window learns by `self.context.directory.load()`.
- **No test that a thing is gone,** no list of phrases a page must not say, and no test that repeats a page's sentence: a test of a page holds its names, figures, commands and links to the source. A list kept by hand that the source could give is worked out from the source.

**6. Tests by name.** `TUREEN_TEST_NAMES` has `tests/run.py` run only the tests whose names (`module.Class.method`) hold one of its words, separated by spaces or commas; a word with `*` is a pattern for the whole name. `TUREEN_TEST_PATTERN` says which files are loaded, one glob or several with spaces between. A file that does not load still fails the run, and a name that finds no test ends it in words. The work folder's scripts take both: `run-tests.sh N 'test_chat_view.py' 'too_long'`, and the same for `run-delayed.sh`.

**7. The wide run at the end of a set of packages.** What the narrow runs give up is a window test that is flaky. At the end of a set (a group of a step's table, before its stop and look):

- **Always:** one CI run with `[arm]`.
- **Where the set changed how the window is told of things** (the timeline, a tab's rows, notices, a dialog opened from a row) **or added many window tests:** that run three times, by two more empty commits with `[arm]` (the token may not run a workflow again); and each window test file the set changed, whole, once under the delay aid on the development machine, one at a time. A job that fails in one run and passes in another names a flaky test, which is mended before the set is called done.
- The lead says on the step's page which it made and why, and adds a row to the [baseline](baseline.md).

**8. What this costs, and was accepted:** a commit on the step's branch may be red for the twenty minutes CI takes and the time a mend takes; a fault may be found under the next package's work; and a fault that only ARM shows is found at the end of a set.

**One package at a time, in the main tree** (decided on 2026-11-28). `docs/` is excluded from git, so an agent in a separate worktree would not see the plans, and two test runs at once on the development machine slow each other and fail on time.

**The review is the lead's own** is my reading of "Mythos 5.2 orchestrates, reviews". For a package marked L the lead may also start a fresh reviewer that sees the diff and the plan and not the builder's report.

**When the plan is wrong.** A builder that finds the plan does not fit the code stops and says so. It does not quietly build something else. The lead brings the question to the user if it changes a decision, and corrects the plan page if it is only a detail.

## Before starting

| Matter | Standing |
| --- | --- |
| The branch | **Step 4 is on `agentic-architecture-step-4-agent-loop`** (the user's, 2026-12-02), cut from `agentic-architecture` after step 3 was merged into it. The work is on a branch and nothing is released until every type has moved (decided on 2026-11-27). The branch is `agentic-architecture`, checked out and ready (2026-11-28). |
| Flathub's Generative AI policy | To be read at source by the user before agents write the app. It asks that AI-generated code be disclosed. **Decided on 2026-11-28: disclosed in the README; commits carry no attribution line.** The README's statement is not yet written; its wording is the user's. See [Containment and Flatpak](../decisions/containment-and-flatpak.md#still-open). |
| The baseline | **Recorded on 2026-11-28** in the [baseline](baseline.md): 852 tests, 3 failing, 4 skipped; `ruff` and `mypy` clean. The three failures are the layout tests that time out on a Broadway display. |

## Step 1: the engine, and every tab onto it

Five stages. Sizes are S (under a day of agent work), M and L; they are guesses.

### Stage 0. Groundwork

Work that [waits on nothing](../decisions/re-architecture-scope.md#ra6-work-that-waits-on-nothing). Each package is independent of the others.

| Package | What | Touches | Done when | Size |
| --- | --- | --- | --- | --- |
| WP-01 | **Done on 2026-11-28:** [baseline](baseline.md). The baseline: run the suite, `ruff` and `mypy`; record the result in `development/baseline.md`. | Nothing in `src/` | The page exists and names every failing test. | S |
| WP-02 | **Done on 2026-11-28.** A busy timeout on every connection. | `connections.py` | A new test has two processes writing and neither fails. | S |
| WP-03 | **Done on 2026-11-28.** An image converter with no display, using GdkPixbuf, falling back to `Gdk.Texture`. | New `image_convert.py`; `widgets/decision_images.py` calls it | The decision and image tests pass; a new test converts with no display. | S |
| WP-04 | **Done on 2026-11-28.** One answer to "is this model busy", from `services.models`. | `services.py`, `window.py`, `model_manager.py` | `TureenWindow.is_model_busy` is gone; the model manager's tests pass. | S |
| WP-05 | **Done on 2026-11-28.** The rest of comparison's orchestration out of its widget. | `comparison.py`, `widgets/comparison_view.py` | A test runs a comparison with no widget. | M |
| WP-06 | **Done on 2026-11-28.** `app.` actions for what a notification or D-Bus call will start. | `main.py`, `window.py` | The shortcuts and menu still work; `test_ui.py` passes. | S |

### Stage 1. The new store

The new tables are added beside the old ones. The old tables stay until stage 4, because a type that has not moved still uses them.

| Package | What | Plan sections | Touches | Done when | Size |
| --- | --- | --- | --- | --- | --- |
| WP-10 | **Done on 2026-11-28.** The tables: `sessions`, `runs`, `run_events`, `run_changes`, `artifacts`, the derived `messages` and `message_artifacts`, the search tables, and the new `drafts` and `draft_artifacts`. One migration, which first renames today's `messages`, `drafts`, `title_search` and `message_search` to `legacy_…` ([decided on 2026-11-28](#decided-on-2026-11-28), row 9); the old stores' SQL follows the new names. | [Storage schema: Tables](../storage-schema.md#tables) | `database.py`, the five per-type stores, `store_common.py`, `history.py`, `tests/legacy_schema.py` | The schema's SQL loads; a migration test goes from today's schema to the new one, with the old sessions still readable. | L (was M) |
| WP-11 | **Done on 2026-11-28.** The run store: append an event, read a session's log from a sequence, read pages from the end, close unfinished runs. | [How it is written](../storage-schema.md#how-it-is-written), [How it is read](../storage-schema.md#how-it-is-read) | New `run_store.py` | Tests for order, `sequence`, `generation`, paging and the restart rule. D13's figures hold on the same machine. | M |
| WP-12 | **Done on 2026-11-28.** The artifact store: the folder, the digest, the handle, keeping an untaken artifact a day. | [`artifacts`](../storage-schema.md#artifacts) | New `artifact_store.py` | Tests for write, read, removal with a session, and the one-day rule. | M |
| WP-13 | **Done on 2026-11-28.** The settings tables, the descriptors and the layering rule. No dialog yet. | [Settings storage](../decisions/settings-storage.md#the-layering-rule), [Settings inventory](../settings-inventory.md), [Storage schema: Settings](../storage-schema.md#settings) | New `settings_store.py` | Tests for each layer, each way of combining, validation by descriptor, and a change notice. | L |
| WP-14 | **Done on 2026-11-28.** The derived rows: `messages`, the "current" mark and the search entries built from the log, in the same transaction as the event. | [`messages` and `message_artifacts`](../storage-schema.md#messages-and-message_artifacts), [Search](../storage-schema.md#search) | `run_store.py` | Rebuilding the derived rows from the log gives the same rows. | M |

WP-12 and WP-13 are independent of WP-11 and of each other.

### Stage 2. The engine interface, in process

The interface has the shape of the [protocol's](../engine-protocol.md) calls from the first day, so that step 1b adds a socket and changes no view.

| Package | What | Plan sections | Touches | Done when | Size |
| --- | --- | --- | --- | --- | --- |
| WP-20 | **Done on 2026-11-28.** The records: AG-UI events, the envelope, A2A tasks, states and parts, as plain records. The vendored AG-UI schema, checked with `jsonschema`. | [The inside view](../engine-protocol.md#the-inside-view-ag-ui-events), [The outside view](../engine-protocol.md#the-outside-view-a-run-as-an-a2a-task), [Divergence register](../engine-protocol.md#divergence-register) | New `engine/events.py`, `engine/records.py`, `engine/schema/` | Every event in the nine walk-throughs is built and passes the schema. | M |
| WP-21 | **Done on 2026-11-28.** The runtime: starts and stops `AppContext`, the stores and the engine with no window. | [Runtime](../architecture.md#runtime) | New `runtime.py`; `main.py` uses it | The window starts through the runtime. A test starts and stops it with no display. | S |
| WP-22 | The engine: start a run, write its events, follow a run live, join late, send to a run, stop it, answer an interrupt, close runs left open by a restart. One run kind for tests only. | [Sending](../engine-protocol.md#sending-start-steer-answer), [Following a run](../engine-protocol.md#following-a-run), [Rules for the daemon, as writer](../engine-protocol.md#rules-for-the-daemon-as-writer), [Approvals and questions](../engine-protocol.md#approvals-and-questions) | New `engine/engine.py`, `engine/run.py` | Walk-throughs 8 and 9 pass as tests with the test run kind. **Done on 2026-11-28.** | L |
| WP-23 | The reader: turns a stream of events into what a view draws, with no widgets. One for live and for replay. | [Rules for a client, as reader](../engine-protocol.md#rules-for-a-client-as-reader) | New `engine/reader.py` | A test replays a stored run and a live run to the same result. **Done on 2026-11-28.** | M |
| WP-24 | The timeline widget: a list view over a reader, newest part first, filled backwards, keeping its place. | [Conductor: UI](../conductor.md#ui), [D16](../experiments/d16/results.md) | New `widgets/timeline.py` | A test fills 2,000 turns and the place does not move. D16's four findings are each handled or noted. **Done on 2026-11-28.** | L |

### Stage 3. The types move

In the decided order. Each package meets the [checklist](../decisions/re-architecture-scope.md#ra2-what-moved-onto-the-engine-means) for its type: a request record, a run kind, a view that draws only from events, the run store only, the old callback path gone, the old tests passing, new tests with no widgets.

| Package | Type | Walk-through | Touches | Size |
| --- | --- | --- | --- | --- |
| WP-30 | Decision | [3](../engine-protocol.md#3-a-decision) | `decision_run.py`, `decision_store.py`, `widgets/decision_*.py`. **Done on 2026-11-28.** | L |
| WP-31 | Image | [4](../engine-protocol.md#4-an-image-generation) | `image_run.py`, `image_store.py`, `widgets/image_*.py` **Done on 2026-11-29.** | L |
| WP-32 | Comparison | [5](../engine-protocol.md#5-a-comparison) | `comparison.py`, `workspace_store.py`, `widgets/comparison_view.py` **Done on 2026-11-29.** | L |
| WP-33 | Model-to-model conversation | [6](../engine-protocol.md#6-a-model-to-model-conversation) | `model_conversation.py`, `model_conversation_store.py`, `widgets/model_conversation_view.py` **Done on 2026-11-29.** | L |
| WP-34 | Chat: the run kind. Streaming, thinking, knowledge sources, the tool playground. | [1](../engine-protocol.md#1-a-chat-turn-with-thinking), [2](../engine-protocol.md#2-a-chat-turn-whose-tool-call-the-user-answers) | `chat_controller.py`, `session.py`, `records.py` **Done on 2026-11-29.** | L |
| WP-35 | Chat: the view as a reader, on the timeline widget. | | `tab.py`, `bubbles.py`, `widgets/message_list.py` **Done on 2026-11-29.** | L |
| WP-36 | History, search and export on the new store. | [How it is read](../storage-schema.md#how-it-is-read) | `history.py`, `export.py`, `widgets/history_sidebar.py` **Done on 2026-11-29.** | M |

**After WP-30, stop and look.** It is the first type through the whole stack. What it shows is written back into stages 1 and 2 before WP-31 starts.

Drafts are moved with each type: a draft's images become artifacts with no run.

#### What the first type showed

Written on 2026-11-28, after WP-30 and before WP-31, as the stop above asks. The decision type went through the whole stack, was reviewed independently, and one real decision was run against a host (`typesafe/jev-1.14` on OpenRouter). Each gap below was closed in the stack in WP-30, not worked around in the view, so the next four types start from it. The details are in the [specification](../engine-protocol.md#what-the-walks-found) ("Settled on 2026-11-28, when the first type moved") and the [source map](source-map.md#things-a-builder-trips-on).

| Layer | What fitted | What was missing, and what was done |
| --- | --- | --- |
| Stage 1: run store | The log, the derived rows, search entries, paging newest first. | **No way to write a draft.** `save_draft`, `get_draft`, `attach`, `delete_draft` were added. **A draft was consumed after the send, not with it:** `start_run(draft=, taken=)` now does it in the run's transaction. |
| Stage 1: artifacts | Bytes as files, artifacts with no run, removal with a session. | **A message could not name an artifact already stored.** It can now; one another session or draft holds is refused before any byte is written. |
| Stage 1: settings | The layering rule and allowed models applied to a request unchanged. | Nothing. |
| Stage 2: records | The request record and `check_request` held a decision with no change. | The send gained the draft it consumes, in the message's metadata. Walk-through 3 had an invented shape and was corrected to the real one. |
| Stage 2: engine | Start, cancel, the restart rule, the cancel hook reaching the HTTP request. | **Deleting a session under a working run** left a run writing into nothing: `delete_session` stops the runs first. **The engine titled every session its own way:** `RunKind.title`. **Views read the store directly:** `read_session`, `read_events`, `get_session`, `get_run` are engine calls. |
| Stage 2: run kind | `tool_call`, `tool_result`, `finish`, `fail`, `on_cancel` mapped one to one. | **A kind needs the application's services.** Kinds are made from the context when the runtime starts (`runtime.APP_KINDS`), and read bytes through `RunContext.read_artifact`. |
| Stage 2: reader | `fold`, `add_run`, `Follower` as written. | **A run with no events drew as running for ever** (a rejected run, a submitted run closed by a restart): the reader is told the task's state. `find`/`find_all` replace digging through trees by hand. |
| The view | The layout stayed; one drawing path for live and reopened. | Faults a view repeats unless told: catch every exception around a send; keep the editor insensitive while a session loads; look hosts up on a worker; claim the model for the whole run. |
| History, search, export | — | Since WP-36 (2026-11-29) they read the run store only (`sessions`, `title_search`, `message_search`, `drafts`), through one function a question in `history.py`: `list_sessions`, `search_sessions`, `list_drafts`, `title_completions`, together `sidebar_snapshot`. `history.LISTED` names the kinds listed; a new type adds its name there. |

Three things the tests did not catch and other checks did:

- **A fault the builder's own suite run missed.** Clearing the history deleted the empty chat the window had just made, because the clear had moved to a worker and lost its place in the writer's queue. The independent test run found it. Anything that was queued on the writer in order must stay queued in order.
- **Tests that pass alone and fail under load.** Five so far, all the same shape: the test waits for an early event and asserts on a later one. Each type's tests are run beside busy loops before the package is done.
- **The walk-through proved the code against itself** once it had been rewritten to match. A real host's answer settled it. Each remaining type gets one real request after it moves.

After the second type (WP-31, 2026-11-29): the recipe held; image needed five more things of the stack (the hold, cost on a failed run, an artifact's handle, a tool result's text in search, a deeper metadata merge), listed in the specification. Its review found a paid answer dropped by a stop pressed while it was being stored, which no test of the builder's caught because the test had been rewritten to expect it: **a test rewritten to the opposite of the old one is read by the lead against the old behaviour.**

After the third type (WP-32, 2026-11-29), the first to stream and the first with subagents: the engine gained `runs/stopSubagent`, `RunContext.spent`, a short hold (`holding`) and a cancelled outcome. Its review found the Stop All button hidden for the whole of a run, which every test missed by calling the handler from code: **a test of a control clicks the control, in a window, and checks it is mapped and sensitive.**

After the fourth type (WP-33, 2026-11-29), the first with turns, pauses, steering and the timeline: the engine gained a kind's reading of its own run and of a run it refers to, `continues`, and the rule that usage is a stretch's own. Its review found that quitting hung until the conversation finished and that a crash or a quit ended a conversation for good where it had been resumable: **what the engine's rules make final, the type keeps resumable by a new run that reads the old one, and every way a run can end (quit, close, crash, stop, fail) is tried through the window before the package is done.** The builder added steering to both models, which the old view did not have; it was kept.

After the chat run kind (WP-34, 2026-11-29), built headless with the view left on its old path: two reviews and three rounds. The first build agreed with itself and not with the old chat at the edges (a turn that never reached its host stayed in the context; saved tool results were lost on a cancel; the context was rebuilt by folding every earlier run, 840 ms at 300 turns against 30 ms after). **For a type whose old path still stands, one test drives the old controller and the new kind through the same turns and compares what the provider is given;** `test_chat_run.ParityTests` is the model. **A review of a fix round reads the shared stack hardest,** since every moved type runs on it. Regenerate and edit-and-resend are not features of the chat before the move: the kind honours `supersedes`, and no view offers them.

Left open, for the packages named:

- **A rejected run's message** is in `run_changes` and nowhere a view reads, so a reopened session cannot show what a refused run asked. Not built in WP-36: it needs `read_session` (or the reader's fold) to read the first `run_changes` record of a run with no events, `RunReader` to add a user item for it, and each view's display function to accept it. Open.
- **Old sessions are gone since WP-40** (2026-11-29): version 19 drops their tables; the backup made before it keeps them.
- **The `decide` tool's `criteria`** is mapped to the form's instructions by a function in `decision_run.py`; conductor.md's schema and the form's question shape differ. The Conductor package. **The command has had `--criteria` since 2026-12-02** ([WP-117](step-4.md#wp-117-decides-criteria)); the two names are left as they are.
- **Token probabilities are shown when an answer ends** in comparison: since WP-34 a content piece may carry them (see the specification), and chat does; comparison's view may be moved to it.
- **A stop asked before a column's last chunk is read** may lose that chunk's token counts; no test pins it.
- **Reopening a comparison session saved a default draft** when its pickers settled. Fixed in WP-36: what the pickers first settle on is not an edit. Left: a target changed while another picker is still loading is taken as the baseline, not as an edit.
- **`conductor.md` has no `compare` tool;** `comparison.request_from_arguments` takes the record's own shape. The Conductor package.
- **The derived `messages` rows do not carry a message's status.** Settled in WP-36: no column. Chat reads each run's state beside the rows, and export reads the log through each kind's `snapshot`.
- **A pause clicked in the last instant of a turn** is asked of the engine by a worker; if the turn ends first, one more turn runs after the label said it was pausing. **A steer that arrives as a stretch closes** is dropped (it stays in the task's history).
- **The model-conversation type is `conversation` everywhere** since WP-36 (session kind, draft mode, tab mode, sidebar). Module, class, action and icon names keep `model_conversation`. An exported JSON file keeps `"kind": "model_conversation"` (`export.FILE_KINDS`), so files stay as they were. No migration: only drafts of this unreleased branch had the old mode, and they are no longer listed.
- **After the chat view (WP-35, 2026-11-29):** the old chat path is gone (`chat_controller.py`, `request_runner.py`, `session.py`, `widgets/message_list.py`); the single-response tab runs as the `generate` kind, which the plan did not have (the user agreed); the full token-probability list is stored on the message end when the option is on (the user agreed). Lessons: a review after a fix round found faults three times, each time fewer, mostly on quit, close and Keep Open paths, so those paths get a test with a run working, not only an idle tab; a builder's fix round runs only the test files it touches and the whole suite is run independently once, on the final tree (the user, 2026-11-29).
- **Differences from 0.21.0's chat that stand** (told to the user): a turn never sent to its host is not drawn and its prompt comes back once; the composer is empty during the search; refusals show in one notice line, not as rows; Stop during the search question stops the run; the context estimate at send leaves out the sources until the reply ends; a crash after the host was asked and before its first token gives the prompt back (the WP-34 rule; on a paid host the prompt was processed once).
- **`generate` sessions are out of** the list, search, completions, pinning, Clear History and export through `history.LISTED` (WP-36); their drafts stay listed (`history.DRAFT_MODES`). Sessions and drafts in the old tables are not read by anything the history does. **Clear History** deletes the listed sessions as the writer had them when it was confirmed, each through the engine; it no longer clears the old `chats` rows, which WP-40 deletes.
- **After the upgrade (WP-40):** the old stores are removed (`chat_store`, `workspace_store`, `decision_store`, `image_store`, `model_conversation_store`); hosts are in `host_store.py` (`db.hosts`); the old migrations 11, 12, 14, 15 and the drop are in `legacy_tables.py`. A new database still runs every migration, creating and then dropping the old tables. The warning that old sessions were removed is owed in the table `removed_sessions_notice` (one row, the backup's path), written in version 19's transaction for a database that existed before, and deleted when the user closes the warning (`db.notices`, `storage.owed_notice()`, `settle_notice()`); `main.py` shows it in place of "Database Upgraded" until it is read, and the old dialog is for other upgrades (WP-41). Not built: a button to open the backup's folder (the portal was not verified in the sandbox); the path is selectable. Very old installs may have `history.json.legacy` and `hosts.json.legacy` in the data folder, left alone.
- **Open after WP-35:** the generation an answer names is read by a worker, so it could be newer than what is drawn if a second answerer existed; `model_conversation_view._call` has no guard for workers already shut down; comparison and the conversation do not record `hostName`/`hostUrl`; `regenerate_params`/`edit_params` still have no view.
- **CI runs more than the suite** (found on 2026-11-29, after the user pushed WP-36): `.github/workflows/validation.yml` also runs `tools/review_layout.py`, `benchmark_rendering.py`, `benchmark_workspace.py` and `evaluate_retrieval.py`, which no package had run; they had been stale since the types moved. Fixed, with `test_architecture.test_tools_use_only_what_the_sources_define` and `tests/test_validation_tools.py` (runs the layout review's capture path, about 11 s). CI uses xvfb, which this machine does not have: on Broadway some captures are blank and sizes do not settle, so the tools' width checks are verified only in CI. Two tests failed there on timing and were fixed: a tab closed before it had read that its run waits cancelled the round (now it asks the engine first), and the engine's race test counted a finished run made to answer a late cancel. The model-conversation tab still stops on close what it believes is running.
- **Preferences (WP-42):** a later package that adds a consumer sets `group` and `shown=True` on its descriptors and adds the group's translated title; nothing registered is shown yet, since nothing reads `default_model`, `limits.*`, `approval.*` or `hosts.is_paid`. The `model` kind has no row: it needs a host and model picker as a row (`knowledge_common.HostModels` is a box for embedding hosts only), to be built with its first consumer. A per-profile editor is not built. Seen and left: the host manager closes an alert that has already closed itself (libadwaita warns).
- **More tests failed in CI on timing after WP-43** and were fixed: decision and image tests asserted a stopped run had let go of its model before its host call had returned; the maximized-window test waited for a display with no window manager to maximize.
- **Left by the checklist walk (WP-44, 2026-11-29),** each in `EXCEPTIONS` of `tests/test_checklist.py`, which fails when one is closed and still listed: (a) no tool starts a single response, since `generate_text` makes a chat turn: **decided by the user on 2026-11-29, point 8 does not apply to it**, a single response being Ollama's own endpoint (`raw_generate`) and so a tab's kind only; (b) the chat tab reads its context estimate from the store (`storage.chat_context`), not the engine: WP-53 or WP-56; (c) comparison, chat and single response reach a widget through a lazy import (`knowledge.extract_image` → `image_files` → `widgets/decision_images`), which no run calls: no package owned it, WP-55 at the latest. On paper only: `compare` and `converse` have no schema in conductor.md, and a chat tool's result lacks `structured` and `{{handle}}` (step 2). The runtime registers six kinds; RA1 names five types, single response having been chat's mode.
- **Settled by the user on 2026-11-29, at the end of step 1:** the sidebar's width is not saved; a turn whose host was asked but that crashed before a token is given back as a draft; the `image_files` import waits for WP-55; the release's version and date are decided when all steps are built.
- **For the packages after the socket (WP-50, 2026-11-30):** WP-51 sets the subreaper (`peer.adopt_orphans`) and must reap what it adopts. WP-52 builds on `connection.Connection` (`call`, `stream`, `on`); a call's timeout covers its send; a stream is `ended`, `interrupted` (with its `reason`) or `truncated`; the client's queue of stream items is bounded since WP-52; a call that times out is forgotten and no cancel is sent. With 32 calls in flight a connection's cancels are not read until one returns. `events/read` needs a page size (WP-53). `Service.attached(caller, notify, close)`.
- **After the daemon (WP-51, 2026-11-30):** `attach()` is WP-52's way in. WP-56 removes the window's own engine and with it the window's hold on the data folder's lock. Left: the notice for a run finished with nobody attached, and PM7's wait of five minutes for an answer (the notifications package); a migration's progress is printed to a stdout that is `/dev/null` for a started daemon; no test of a waiting run with nobody attached. A process started detached inside `flatpak build` outlives that command, so a test daemon must always end itself (60 s alarm).
- **After the session calls (WP-53, 2026-11-30):** what views may still call on `storage` is the asserted table `STILL_ON_STORAGE` in `tests/test_architecture.py`, each entry with its owner: hosts (WP-54), `library` and `submit` for knowledge (WP-55), the settings, and `writer`, `on_error` and the upgrade notice (WP-56). Each package shrinks it. The two checklist exceptions for the chat's context estimate are closed. Not built: a job form of `sessions/deleteAll`; a damaged draft image is left out without a word, as before. The CI tool scripts write only where the sandbox can see: run them locally with outputs under `_build`.
- **After the host and model calls (WP-54, 2026-11-30):** `STILL_ON_STORAGE` now holds only WP-55's (`library`, `submit`) and WP-56's (`writer`, `on_error`, the upgrade notice) entries; `SERVICES_IN_VIEWS` and `CONTEXT_IN_VIEWS` in `tests/test_architecture.py` are the same kind of table for `context.services` and the context (`knowledge`: WP-55; `control`, `cancel_requests`, `resume_requests`, `idle`: WP-56), and no view imports a provider class or `credentials`. WP-55 builds its builds and imports on `engine/jobs.py` (`start_job`, state `queued`, `on_host` for a call to a host within its time). The window reads hosts and model records from `directory.Directory`, which the notices keep in step. Before the independent run a builder now lists and runs every test file that touches a module it changed (four such files were missed here and cost a second whole-suite run). Open with the user: a saved key follows a change of a host's address (as before the calls; the lead recommends asking for the key again; **built on 2026-12-12**, [WP-223](step-9.md#wp-223-a-changed-address-asks-for-the-key): the key stays only at the same origin); `unloading` is known only to the window that began it (the engine refuses the send by server all the same); a busy refusal does not name the run. Departures kept: Model Manager's Refresh renews the engine's cache for the chosen host only (the window's copies for all); `hosts/test` answers `message`, not `version`; `hosts/list` also gives `types` and `keyring`; `hosts/address` (Window) gives an address whole when it holds a user and password, which every other answer leaves out; a failed setting write shows on its row.
- **After the knowledge calls (WP-55, 2026-11-30):** `STILL_ON_STORAGE` holds only WP-56's entries (`writer`, `on_error`, `owed_notice`, `settle_notice`, `backup_path`); `CONTEXT_IN_VIEWS` is `engine`, `directory`, `storage`, `services`, `cancel_requests`, `resume_requests`, `idle`; `SERVICES_IN_VIEWS` is `control`, `lookups`. The checklist's point 7 exceptions (`image_files`) are closed. `KnowledgeService` no longer needs a GLib main loop (its writes waited on one, and would have hung in the daemon). Fetched pages wait in `page-downloads` in the data folder, emptied at the engine's start. Left: a `DocumentPicker` that was never presented closes itself after its add (an Adwaita warning in two tests of `test_collections`, no fault for a user); `_cancel_job.found`'s closed check and the upload gap of the file dialog have no test. Open with the user: web import has no check against private addresses (as before; `documents/fetch` is Window class and a preview is its connection's alone) — the lead recommends deciding it when agents can ask for imports.
- **After the window became a client (WP-56, 2026-11-30):** `main.py` attaches (`window_context.attached`), and `tests/test_window_imports.py` refuses a store, engine, service or provider class on the window's start path. The in-process form is `Runtime.window_context()`, for tests and the two review tools only. For WP-57: a window counts with the daemon only once its version matches (`Counted.counts`), and a mismatch is said (`OtherVersion`), nothing more; the daemon writes `start-status.json` (what it does while it opens) and `start-failure.json` beside the data lock, read by `attach.read_record`. Bounds chosen by the builder, not asked: a quit waits 10 s for writes and drafts and 15 s for Stop and Quit; a daemon holding writes it could not make retries each minute and, with no client for 10 minutes, exits and logs how many were lost. Left: no test of job waiters and the pull dialog after attaching again, or of `rejoin` in the decision, image and comparison tabs; runs that outlast Stop and Quit's bound are named in the log only; start timeout and wrong data folder are tested with a stand-in; the installed launcher's window was not run. Still PM7's and not built: the notice for runs finished alone, and the five minutes for an answer. Closing one tab stops its run, as before.
- **After the take-over (WP-57, 2026-11-30):** `daemon/exit` and `notifications/daemon/exiting` are fixed for good: a later release must serve them with this meaning, and a release with a later binding reaches today's daemon by saying `initialize` in binding 1. Only a window may ask, so a command of a later version meeting an earlier daemon is refused: to decide when commands are built (step 2). Runs waiting for an answer are kept through a take-over, as walk-through 9 says. Not proved, and cannot be until a second release with a daemon exists: a take-over between two real releases, and across a Flatpak update (D12). Left: an earlier window's sidebar says the connection is closed three times as its daemon goes; while developing, a rebuilt Tureen of the same version attaches to the last build's daemon for the 30 s of its grace.
- **After the measurements (WP-58, 2026-11-30), step 1b is done.** On the Raspberry Pi 5, in the sandbox, warm page cache: a command reaches a running daemon in 0.30 s and starts one in 0.76 s; the window's context is ready in 0.42 s and 0.87 s; a take-over 0.95 s; the idle daemon about 60 MB; the grace 30.07 s. The time is Python imports (client 272 ms, daemon 359 ms), not the socket or the store. For step 2: (a) trim what `engine.client` imports (`engine.calls` brings `knowledge`, `providers`, `jsonschema`: 218 ms); (b) with bytecode not cached a start took 2.7 s (n=1), so `tureen mcp` under Claude Code's 3 s needs compiled files shipped in the Flatpak, or the answer-first design; (c) `attach` polls each 50 ms. To look into: `tools/review_layout.py` did not settle on the real Wayland display with the 500-turn chat (not diagnosed); the first window start in a new folder took 5.9 s to open the store once (unexplained, discarded as a warm-up); the three layout tests fail on a real compositor too, because a shown window is not resized there: they need a display with no window manager; the `_flatpak` build folder's metadata still says `Gnollama`. D6, D7, D11, D12 stay open.
- **Comparison and the conversation do not gather pieces** (`batch=`); their gated tests depend on one event a chunk.
- **The whole suite takes about six minutes** on this machine, a sixth of it the timeline waiting on Broadway's frames.

### Stage 4. Closing step 1

| Package | What | Plan sections | Done when | Size |
| --- | --- | --- | --- | --- |
| WP-40 | The upgrade: the backup file, the old session rows and per-type tables deleted, hosts, collections and keys kept. The old stores removed. | [The upgrade](../storage-schema.md#the-upgrade) | A test upgrades a 0.21.0 database. No module imports a removed store. **Done on 2026-11-29.** | M |
| WP-41 | The warning on first start, naming the backup; the release notes and metainfo text. | [Releases partway](../decisions/re-architecture-scope.md#ra5-releases-partway) | The strings are translated in all 14 catalogues. **Done on 2026-11-29, but for the release entry:** the version and date of the major release are the user's to set; the proposed text is below the table. | S |
| WP-42 | The Preferences dialog, built from the descriptors. | [Settings](../architecture.md#settings) | Each setting in the inventory that has a use so far is shown and saved. **Done on 2026-11-29:** the dialog and its builder; it shows the default host only (the user, 2026-11-29: show only what works today; a setting is added when its consumer lands). | L |
| WP-43 | Window state: size, maximized, sidebar width and whether it is shown. | [Settings storage](../decisions/settings-storage.md) | Restored on start. **Done on 2026-11-29, without the sidebar's width:** the user cannot change it (see SS8). | S |
| WP-44 | The checklist walked for all five types, on paper and in tests. | [RA2](../decisions/re-architecture-scope.md#ra2-what-moved-onto-the-engine-means) | Each point is met or its exception written down. **Walked on 2026-11-29:** [the walk](checklist-walk.md) and `tests/test_checklist.py`. Decision and image meet all eight. One point is not met (no tool starts a single response) and six are met with a written exception. | S |

WP-42 depends only on WP-13 and can be built any time after it.

**The release entry for the major version (WP-41, proposed on 2026-11-29; not in the metainfo yet).** A release touches the version in `meson.build`, `src/main.py` (`TureenApplication`'s default) and a new `<release>` in `data/io.github.jackrabbithanna.Tureen.metainfo.xml.in`; there is no NEWS file or release script. Proposed description:

```xml
<description translate="no">
  <p>Tureen has been rebuilt around a new engine that runs chats, comparisons, model conversations, decisions, and images the same way, and keeps every session in a new format.</p>
  <p>Sessions from earlier versions are not carried over: chats, comparisons, model conversations, decisions, images, and unsent drafts. Hosts, knowledge collections, and API keys are kept.</p>
  <p>Before upgrading, Tureen saves a backup of the previous database, which still holds the earlier sessions, beside it as tureen.db.pre-v19-&lt;time&gt;.bak. On the first start, Tureen names that file. It is kept until you remove it.</p>
  <p>Older versions of Tureen cannot open the upgraded database.</p>
</description>
```

## Step 1b: the daemon

| Package | What | Plan sections | Done when | Size |
| --- | --- | --- | --- | --- |
| WP-50 | The socket: framing, opening a connection, streams, errors, who may connect. Server and client halves. | [Transport](../engine-protocol.md#transport) | Two processes talk in a test. The messages pass the A2A and AG-UI schemas. **Done on 2026-11-30**; what it settled is in [the protocol](../engine-protocol.md#as-built-on-2026-11-30-wp-50). | L |
| WP-51 | `tureen daemon`: the lock, starting on demand, the listener only while in use, about 30 seconds' grace, not dumpable, the journal or a file. | [The daemon's life](../decisions/process-model.md#pm7-the-daemons-life), [Present how](../decisions/process-model.md#pm4-attach-if-present-embed-if-not-present-how) | A test starts it, connects, disconnects and sees it exit. A second daemon refuses to start. **Done on 2026-11-30**; as built in [PM7](../decisions/process-model.md#pm7-the-daemons-life). | L |
| WP-52 | The client: the same interface as the in-process engine, over the socket. | [The hand-off interface](../decisions/process-model.md#pm6-the-hand-off-interface) | Stage 2's engine tests pass against the client. **Done on 2026-11-30**; as built in [the protocol](../engine-protocol.md#as-built-on-2026-11-30-wp-52-the-client). | M |
| WP-53 | Tureen's own calls for sessions, history, drafts and artifacts. | [Tureen's own calls](../engine-protocol.md#tureens-own-calls) | The window's history and tabs work with no database connection. **Done on 2026-11-30**; as built in [the protocol](../engine-protocol.md#as-built-on-2026-11-30-wp-53-sessions-drafts-artifacts). | L |
| WP-54 | Calls for hosts, models and credentials. | The same | The host and model managers work with no database connection. **Done on 2026-11-30** (`7d11a77`); jobs and the settings calls were built here too. | L |
| WP-55 | Calls for knowledge: collections, imports, sources. | The same | The knowledge section works with no database connection. **Done on 2026-11-30** (`c1cf30f`). | L |
| WP-56 | The window as a client. `AppContext` is no longer built in the window's process. A test fails if a view module imports a store. | [Process model](../decisions/process-model.md#the-decision) | The app runs with the daemon as a separate process. **Done on 2026-11-30** (`8fe2577`). | M |
| WP-57 | A new version takes over: the old daemon exits and a run in progress is closed as interrupted. | [PM7](../decisions/process-model.md#pm7-the-daemons-life) | A test starts an old daemon, then a new client, and reads the interrupted run. **Done on 2026-11-30** (`7c2421e`). | M |
| WP-58 | The measurements: D5 in full, the 3 s probe, a session over the real socket, drawing on a real display. | [Open questions: D5](../open-questions-before-development.md) | The results are in `experiments/` and on the D5 row. **Done on 2026-11-30**: [results](../experiments/wp58/results.md). | S |

The calls of WP-53 to WP-55 were written on 2026-11-28, as a draft to be reviewed: [the calls, written out](../engine-protocol.md#the-calls-written-out). Each package builds to them, writes a JSON Schema for each record, and names the functions the window still hands to the core's worker pools, which that pass could not list in full.

**After step 1b, before step 2 (2026-11-30): CI and manual testing.** GitHub CI passed on `2200621` (the user's word), and the user's manual testing was good so far. Seven commits after WP-57, none a package:

- `e37a35b`: the daemon finds GLib's signal watch under either name (`GLibUnix.signal_add`, else `GLib.unix_signal_add`; CI pairs PyGObject 3.50 with a newer GLib); an HTTP status is taken as a number; the suite's meson timeout is 1800 s.
- `4d7a9e3`: the timeline ignores an event that arrives as `None`.
- `c8ea0b0`: the socket refuses a line nested too deep by its own bound (`wire.DEPTH_LIMIT` 128, always read to 64); a client does not bound its daemon's answers.
- `875d569`, `467768f`: a sweep for tests that read the window before a notice arrived, with [a delay aid](tools/README.md). One product fault: a storage-failure notice read after the Retry that fixed it put the dialog back; the window now asks the engine what stands (`_storage_noticed`), and a quit asks once before it goes on (`_ask_store`). `pump_until` returns only when nothing is left for the main loop.
- `ba6744c`: the Add URLs dialog shows the next page after a save or skip and closes after the last, unless a saved page has a warning.
- `2200621`: the same-behaviour socket test sets aside what depends on timing.

The suite is 2125 tests; the three Broadway layout failures stand. Left: `test_edits_made_while_the_writer_holds_an_error_are_stored_after_retry` failed once in five delayed runs and never again (not explained). The CI `core` job runs Python 3.11 with PyGObject 3.50 and no GTK; nothing here can run that pair, so a core-list change is proved only by a push.

## Step 2: tools, policy and the chat's loop

Cut into packages on 2026-11-30. Each package's detail (what it builds, the plan sections it reads, the files it touches, what it reuses, what is out of scope and its "done" test) is on [the step's own page](step-2.md), with the [eight decisions](step-2.md#decided-on-2026-11-30) made for it. The cutting and the order are my proposal.

| Package | What | Done when | Size |
| --- | --- | --- | --- |
| [WP-60](step-2.md#wp-60-tool-types-and-registry) | Tool types and registry: `src/tools/`, the five risk classes, tool sets, definitions in two shapes. | Tests for registering, sets, both shapes and argument checks.  **Done on 2026-11-30** (`08c5790`). | M |
| [WP-61](step-2.md#wp-61-rule-store-and-its-calls) | Rule store and its calls: schema 20 with a rule for a site, `rules/list`, `rules/delete`. | Store tests for each kind; the calls pass in process and over the socket.  **Done on 2026-11-30** (`78ccd6e`). | M |
| [WP-62](step-2.md#wp-62-the-policy-check) | The policy check: the order of the check as one function with no side effects. | A table test with a row for every step, class, profile and rule kind.  **Done on 2026-11-30** (`845956e`). | M |
| [WP-63](step-2.md#wp-63-the-executor-without-asking) | The executor, without asking: the one function every tool call goes through. | Engine tests with test tools of every class.  **Done on 2026-11-30** (`fafa13b`). | L |
| [WP-64](step-2.md#wp-64-asking) | Asking: approvals, each answer, rules written, limits, expiry. | Walk-through 7 passes with the real executor.  **Done on 2026-12-01** (`4c11286`). | L |
| [WP-65](step-2.md#wp-65-the-tool-run-kind-and-toolslist) | The `tool` run kind and `tools/list`. | A `tool` run of a test tool passes in process and over the socket.  **Done on 2026-12-01** (`db23189`). | M |
| | **Stop and look:** one tool end to end, before the real tools are written. | | |
| [WP-66](step-2.md#wp-66-artifacts-and-handles) | Artifacts and handles. | Tests for each handle form. **Done on 2026-12-01** (`a4686c4`). | M |
| [WP-67](step-2.md#wp-67-the-lookup-tools) | The lookup tools: `search_collection`, `list_models`, `view_image`. | Each passes as a `tool` run. **Done on 2026-12-01** (`2380a7b`). | M |
| [WP-68](step-2.md#wp-68-the-model-tools) | The model tools: `generate_text`, `decide`, `generate_image`. | Each passes as a `tool` run against the fake hosts. **Done on 2026-12-01** (`73d2771`). | L |
| [WP-69](step-2.md#wp-69-fetch_url) | `fetch_url`. | Tests against a server on the loopback address; no request leaves the machine. **Done on 2026-12-01** (`e73be0c`). | M |
| [WP-70](step-2.md#wp-70-the-chats-loop-headless) | The chat's loop, headless. | A walk-through with a tool the engine runs passes. **Done on 2026-12-01** (`cee05c9`). | L |
| [WP-71](step-2.md#wp-71-the-chat-tab) | The chat tab: a switch for each tool, the compact card. | Tests click each switch and button in a window. **Done on 2026-12-01** (`4d5632d`). | L |
| [WP-72](step-2.md#wp-72-the-preferences-page) | The Preferences page: asking, limits, rules. | Tests change each row and remove a rule. **Done on 2026-12-01** (`487f2fb`). | M |
| [WP-73](step-2.md#wp-73-closing-step-2) | Closing step 2. | The pages say what was built; the suite is clean. **Done on 2026-12-01** (`3d0e4ac`): step 2 is built. | S |

WP-61 and WP-62 do not depend on each other. WP-67, WP-68 and WP-69 do not depend on each other. WP-72 needs only WP-61 and WP-64.

## Step 3: the command line

Cut into packages on 2026-12-01. Each package's detail is on [the step's own page](step-3.md), with the [eight decisions](step-3.md#decided-on-2026-12-01) made for it. The cutting and the order are my proposal.

| Package | What | Done when | Size |
| --- | --- | --- | --- |
| [WP-80](step-3.md#wp-80-the-launcher-and-the-skeleton) | The launcher and the skeleton: a subcommand goes to a headless `src/cli/`; `tureen tools list`. | A test runs `tureen tools list` through the real launcher; the command's imports are held to a list. **Done on 2026-12-01** (`48cf0e0`). | M |
| [WP-81](step-3.md#wp-81-an-older-daemon) | An older daemon: taken over only when idle. | Tests for idle, a window attached, a run working, a run waiting. **Done on 2026-12-01** (`7c23f47`). | M |
| [WP-82](step-3.md#wp-82-the-cli-profile-in-the-engine) | The `cli` profile in the engine: a terminal can answer, `--yes`, the typed call not asked about. | Policy and executor tests for each. **Done on 2026-12-01** (`15ba0e8`). | M |
| [WP-83](step-3.md#wp-83-running-a-run-from-a-command) | Running a run from a command: follow, print, `--json`, Ctrl+C, exit statuses; `tureen tools call`. | Each of a tool run's seven endings gives its status; `--json` validates. **Done on 2026-12-01** (`e406091`). | L |
| [WP-84](step-3.md#wp-84-the-terminals-approver) | The terminal's approver. | Tests on a pseudo-terminal for each answer; a pipe is refused, exit 3. **Done on 2026-12-02** (`05310a3`). | M |
| | **Stop and look:** one command end to end, with an approval. | | |
| [WP-85](step-3.md#wp-85-search-models-and-hosts) | `search`, `models`, `hosts`; choosing a model. | Each passes in words and in JSON. **Done on 2026-12-02** (`c535408`). | M |
| [WP-86](step-3.md#wp-86-decide-and-image) | `decide` and `image`; files in and out. | Each passes against the fake hosts. **Done on 2026-12-02** (`f73b661`). | M |
| [WP-87](step-3.md#wp-87-chat) | `chat`, a real chat run. | Streamed, piped, continued, with a tool answered on the terminal. **Done on 2026-12-02** (`a741e08`). | L |
| [WP-88](step-3.md#wp-88-the-activity-record) | The activity record: origin, `--save`, `--no-log`, the sweep. | A command's session is not in the sidebar; the sweep removes only what it should. **Done on 2026-12-02** (`b0657a3`). | M |
| [WP-89](step-3.md#wp-89-history-settings-and-rules) | `history`, `settings`, `rules`. | Each passes; a command the agent started may only read. **Done on 2026-12-02** (`4aa5765`). | M |
| [WP-90](step-3.md#wp-90-collections) | `collections`, with a job's progress. | A build shows progress and can be stopped. **Done on 2026-12-02** (`1178c42`). | L |
| [WP-91](step-3.md#wp-91-completion-man-page-and-documentation) | Completion, man page, documentation. | The helper is tested; the files install in a native build. **Done on 2026-12-02** (`b7a3850`). | M |
| [WP-92](step-3.md#wp-92-closing-step-3) | Closing step 3. | Times written down; the pages say what was built. **Done on 2026-12-02** (`b7a3850`). | S |

WP-81 and WP-82 need only WP-80. WP-85, WP-86 and WP-87 need WP-84 and not each other. WP-89 needs WP-88. WP-90 needs only WP-83.

## Step 4: the agent loop, the Agents section and recipes

Cut into packages on 2026-12-02. Each package's detail is on [the step's own page](step-4.md), with the [twelve decisions](step-4.md#decided-on-2026-12-02) made for it. The cutting and the order are my proposal.

| Package | What | Done when | Size |
| --- | --- | --- | --- |
| [WP-100](step-4.md#wp-100-the-loop) | The loop: `src/agent/`, an `AgentKind`, turns, the `agent` profile, the `orchestrator` role. | A scripted-host test for each ending; an approval answered across a restart. **Done on 2026-12-02** (`674f447`). | L |
| [WP-101](step-4.md#wp-101-stuck-loops-steering-and-pause) | Stuck loops, steering and pause. | A test for each of the four rules; a steered and a paused run. **Done on 2026-12-03** (`bb35b14`). | M |
| [WP-102](step-4.md#wp-102-the-session-and-its-tool-set) | The session and its tool set: kind `agent`, the preset recorded, a switch applied by the executor. | A session's set limits what is offered and what runs. **Done on 2026-12-03** (`965e8ba`). | M |
| [WP-103](step-4.md#wp-103-the-agents-section-and-its-tab) | The Agents section and its tab. | A scripted run draws its steps; a reopened session draws the same. **Done on 2026-12-03** (`cea7dec`). | L |
| [WP-104](step-4.md#wp-104-the-large-card) | The large card: approval and limit. | Each option, two frontends, expiry. **Done on 2026-12-03** (`09b523d`). | M |
| | **Stop and look** | | |
| [WP-105](step-4.md#wp-105-roles-allowed-models-and-guardrails) | Roles, allowed models and guardrails: the calls, the panel, the picker. | An unbound role pauses and resumes with the choice. **Done on 2026-12-03** (`f88487b`). | L |
| [WP-106](step-4.md#wp-106-cost-and-context) | Cost and context: the budget sees a model's replies; the context size; thinking off. | A priced fake host; a request that will not fit is not sent. **Done on 2026-12-03** (`3829639`). | M |
| [WP-107](step-4.md#wp-107-summarising) | Summarising a long run. | The model's messages shrink, the log does not. **Done on 2026-12-04** (`9ceff95`). | L |
| [WP-108](step-4.md#wp-108-who-answers-and-waiting-alone) | Who answers, and waiting alone; `--ask-window`. | Another command refused; the daemon ends the wait at its expiry. **Done on 2026-12-04** (`9addaef`). | M |
| [WP-109](step-4.md#wp-109-notifications) | Notifications. | Each sent in its case against a fake service; none when the card is in view. **Done on 2026-12-04** (`0bbc1cb`). | M |
| [WP-110](step-4.md#wp-110-desktop-actions-and-session-links) | Desktop actions and session links. | The desktop file validates; a link opens its session. **Done on 2026-12-04** (`4ef385a`). | M |
| [WP-111](step-4.md#wp-111-tureen-run) | `tureen run`. | Words and JSON, each ending's status, `--no-log` refused. **Done on 2026-12-04** (`7374e47`). | M |
| [WP-112](step-4.md#wp-112-the-activity-window) | The Activity window. | A waiting command's run is answered from its card. **Done on 2026-12-04** (`5b12e34`). | M |
| | **Stop and look** | | |
| [WP-113](step-4.md#wp-113-recipes-the-format-and-the-store) | Recipes: the format and the store (schema 22; corrected on 2026-12-02). | A test for each check and call; a migration test. **Done on 2026-12-04** (`afb351e`). | L |
| [WP-114](step-4.md#wp-114-the-recipe-player) | The recipe player: fixed steps, and a prompt. | A replay equals the saved run's calls. **Done on 2026-12-04** (`e5dec14`). | L |
| [WP-115](step-4.md#wp-115-recipes-in-the-window) | Recipes in the window: save, list, run with variables, export and import. | A bad file is refused with its reason. **Done on 2026-12-04** (`b4506e3`). | L |
| [WP-116](step-4.md#wp-116-tureen-recipe) | `tureen recipe`, and cron and systemd documented. | Each command passes; `--explain` starts no run. **Done on 2026-12-04** (`f6e7132`). | M |
| [WP-117](step-4.md#wp-117-decides-criteria) | `decide`'s criteria. | `tureen decide --criteria`; the tool's `criteria` already reached the host as instructions. **Done on 2026-12-02** (`1e7b2fa`), ahead of step 4. | S |
| [WP-118](step-4.md#wp-118-closing-step-4) | Closing step 4: a measurement on real models with the user's go-ahead; documentation. | The measurement and the pages are written. **Done on 2026-12-04** (`9e3aebf`). | S |

WP-101 and WP-102 need only WP-100. WP-105, WP-106 and WP-107 need WP-104 and not each other. WP-109 and WP-111 need WP-108. WP-113 needs only WP-102. WP-116 needs WP-114 and WP-111. No package loads a real model before WP-118.

## Step 5: the MCP server

Cut into packages on 2026-12-04. Each package's detail is on [the step's own page](step-5.md), with the [eight decisions](step-5.md#decided-on-2026-12-04) made for it. The cutting and the order are my proposal.

| Package | What | Done when | Size |
| --- | --- | --- | --- |
| [WP-130](step-5.md#wp-130-the-bridge-and-the-start-time) | The bridge `tureen mcp`, compiled files, and the first answer timed. | Timed cold and warm, native and in the sandbox; under 3 s or the lead stops. **Done on 2026-12-04** (`d27298a`). | M |
| [WP-131](step-5.md#wp-131-the-door) | The door: the daemon names an MCP connection; who may change a session's settings. | An MCP connection can make no engine call. **Done on 2026-12-04** (`e541990`). | M |
| [WP-132](step-5.md#wp-132-the-protocol-first-form) | The protocol, first form (2025-11-25): `src/mcp/`, list, call, results, cancel, progress. | Every message validates; each of the seven endings has its answer. **Done on 2026-12-04** (`b8fdc42`). | L |
| [WP-133](step-5.md#wp-133-an-mcp-session-in-tureen) | An MCP session in Tureen: limits, handles, images. | The 50-call limit; a handle used in the next call. **Done on 2026-12-04** (`9ceb5f4`). | M |
| [WP-134](step-5.md#wp-134-the-second-form) | The second form (2026-07-28). | The same exchanges pass in this form. **Done on 2026-12-04** (`3dce98d`); its session is by client name, the user's decision of that day. | M |
| | **Stop and look** | | |
| [WP-135](step-5.md#wp-135-preferences-for-mcp-clients) | Preferences for MCP clients: a switch for each tool, models, asking, limits, rules. | A tool switched off is not listed and not callable. **Done on 2026-12-04** (`4dc4053`). | M |
| [WP-136](step-5.md#wp-136-tureens-card-for-an-outside-call) | Tureen's card for an outside call. | Each answer, expiry, nobody to tell. **Done on 2026-12-04** (`54c1e57`). | M |
| [WP-137](step-5.md#wp-137-elicitation) | Elicitation: the client's own user is asked. | Each answer in both forms; a client without it reaches the card. **Done on 2026-12-04** (`54c1e57`). | L |
| [WP-138](step-5.md#wp-138-outside-clients-in-the-record) | Outside clients in the record: the Activity window and `tureen history`. | `mcp` sessions listed, kept and swept. **Done on 2026-12-04** (`54c1e57`), without Keep (left open by the user). | M |
| | **Stop and look** | | |
| [WP-139](step-5.md#wp-139-http-in-the-daemon) | HTTP in the daemon, on loopback. | Each check refuses; the exchanges pass over HTTP. **Done on 2026-12-04** (`54c1e57`). | L |
| [WP-140](step-5.md#wp-140-the-token-and-its-page) | The token and its page. | No token, no listener; a locked keyring leaves HTTP off. **Done on 2026-12-04** (`54c1e57`). | M |
| [WP-141](step-5.md#wp-141-the-conformance-suite-in-ci) | The conformance suite in CI. | The job is written; each expected failure explained. **Done on 2026-12-04** (`54c1e57`). | M |
| [WP-142](step-5.md#wp-142-documentation) | Documentation. | A test runs the page's configuration. **Done on 2026-12-04** (`54c1e57`). | S |
| [WP-143](step-5.md#wp-143-closing-step-5) | Closing step 5: a real client, with the user's go-ahead. | The trial and the pages are written. **Done on 2026-12-05** (`fd244d0`): the trial with Claude Code, its defect fixed, the pages in line. | S |

WP-131 needs only WP-130. WP-133 and WP-134 need WP-132 and not each other. WP-135, WP-136 and WP-138 need WP-133. WP-137 needs WP-136 and WP-134. WP-139 needs WP-134. No package starts a real MCP client before WP-143.

## Step 6: the MCP client

Cut into packages on 2026-12-04. Each package's detail is on [the step's own page](step-6.md), with the [eight decisions](step-6.md#decided-on-2026-12-04) made for it. The cutting and the order are my proposal.

| Package | What | Done when | Size |
| --- | --- | --- | --- |
| [WP-150](step-6.md#wp-150-the-server-list) | The server list: its store, its secrets, its engine calls. | A secret is in no row or answer; only a window may write. **Done on 2026-12-04** (`e70d00f`). | M |
| [WP-151](step-6.md#wp-151-a-connection-over-stdio) | A connection over stdio: starting, the environment, the log, the ending. | Each stage of the ending; no signal but to the one PID. **Done on 2026-12-04** (`1eb8c20`). | L |
| [WP-152](step-6.md#wp-152-both-forms-and-the-tool-list) | Both protocol forms, and the tool list kept with fingerprints. | Each form connects and is remembered; a change is marked. **Done on 2026-12-04** (`c8a82b3`). | M |
| [WP-153](step-6.md#wp-153-http) | HTTP, as a client. | The same exchanges over a loopback server. **Done on 2026-12-04** (`f26fe10`), with the standard library, not libsoup. | L |
| [WP-154](step-6.md#wp-154-outside-tools-in-the-registry) | Outside tools in the registry, as `server__tool`. | A call through the engine reaches the scripted server; Tureen's MCP clients see none. **Done on 2026-12-04** (`f884bd7`). | L |
| | **Stop and look** | | |
| [WP-155](step-6.md#wp-155-policy-for-outside-tools) | Policy for outside tools: class, trust level, rules, the card. | Each trust level against each hint, in each kind of run. **Done on 2026-12-04** (`32e7e72`). | M |
| [WP-156](step-6.md#wp-156-the-servers-page) | The servers page in Preferences. | Add, Test, accept; a changed tool shown. **Done on 2026-12-04** (`4d04eac`). | L |
| [WP-157](step-6.md#wp-157-import-and-export) | Import and export of `mcpServers` JSON. | Each shape imports, off; secrets not exported. **Done on 2026-12-04** (`fdea2bf`). | S |
| [WP-158](step-6.md#wp-158-outside-tools-in-runs) | Outside tools in runs: the panels, the limit, required servers, the record. | An agent run and a chat use one; over the limit. **Done on 2026-12-05** (`eaa97f2`). | L |
| | **Stop and look** | | |
| [WP-159](step-6.md#wp-159-a-servers-questions) | A server's questions (elicitation). | Each answer; nobody there in each kind of run. **Done on 2026-12-05** (`e69f75e`). | L |
| [WP-160](step-6.md#wp-160-the-search-tool) | The search tool. | A run over the limit finds a tool and calls it. **Done on 2026-12-05** (`b5510ab`). | M |
| [WP-161](step-6.md#wp-161-conformance-for-the-client-in-ci) | Conformance for the client in CI. | The job is written; each expected failure explained. **Done on 2026-12-05** (`6a18222`). | M |
| [WP-162](step-6.md#wp-162-documentation) | Documentation. | A test runs the page's example. **Done on 2026-12-05** (`4b0c3a1`). | S |
| [WP-163](step-6.md#wp-163-closing-step-6) | Closing step 6: a real server, with the user's go-ahead. | The trial and the pages are written. **Done on 2026-12-05** (no code; the trial and the settled list are on the step's page). | S |

WP-152 and WP-153 need WP-151. WP-154 needs WP-150 and WP-152. WP-155, WP-156 and WP-158 need WP-154. WP-157 needs WP-156. WP-159 and WP-160 need WP-158. WP-161 needs WP-153. No package starts a real MCP server before WP-163.

## Step 7: OS tools, files and shell

Cut into packages on 2026-12-05. Each package's detail is on [the step's own page](step-7.md), with the [eight decisions](step-7.md#decided-on-2026-12-05) made for it and [the safety rules](step-7.md#the-packages) every package of it keeps. The cutting and the order are my proposal.

| Package | What | Done when | Size |
| --- | --- | --- | --- |
| [WP-170](step-7.md#wp-170-measurements-and-the-start-up-check) | Measurements, and the start-up check. | Written down; the lead stops if the profile does not hold. **Done on 2026-12-05** (`5cc7402`); the profile holds. | M |
| [WP-171](step-7.md#wp-171-folders) | Folders: their store, a session's folders, the path check. | Each kind of path, in a temporary folder. **Done on 2026-12-05** (`4c983e8`). | M |
| [WP-172](step-7.md#wp-172-policy-for-paths-and-commands) | Policy for paths and commands: rules, the blocked and unasked lists. | A yes to one write does not cover another tool's. **Done on 2026-12-05** (`a44f17d`). | L |
| [WP-173](step-7.md#wp-173-reading-tools) | Reading tools: `ls`, `find`, `grep`, `read`. | Each limit; a secret-pattern file asks. **Done on 2026-12-05** (`5513a7d`). | M |
| [WP-174](step-7.md#wp-174-writing-tools) | Writing tools: `write`, `edit`; the old content kept. | Each rung of matching; revert of one and all. **Done on 2026-12-05** (`7989af6`). | L |
| [WP-175](step-7.md#wp-175-the-command-runner) | The command runner, through the reaper. | The time limit, a cancel, the environment held to its list. **Done on 2026-12-05** (`7f5ec06`). | L |
| [WP-176](step-7.md#wp-176-the-bubblewrap-profile) | The bubblewrap profile. | A command cannot leave its folder; one signal ends it whole. **Done on 2026-12-05** (`d134ec5`). | L |
| [WP-177](step-7.md#wp-177-the-shell-tool) | The `shell` tool. | Unasked when contained; asked by rule otherwise. **Done on 2026-12-05** (`338e6e9`). | M |
| | **Stop and look** | | |
| [WP-178](step-7.md#wp-178-the-git-tool-local-work) | The git tool, local work. | A hook does not run; a planted repository is refused. **Done on 2026-12-05** (`fe09199`). | L |
| [WP-179](step-7.md#wp-179-git-fetch-and-push) | Git fetch and push. | A push asks every time; a forced one is refused. **Done on 2026-12-06** (`0b77160`). | M |
| [WP-180](step-7.md#wp-180-the-new-agent) | The New Agent: the preset, its prompt, the `os` source kept to it. | Conductor, a chat and an MCP client have none of its tools. **Done on 2026-12-05** (`6f45d76`). | M |
| [WP-181](step-7.md#wp-181-the-edit-format-for-each-model) | The edit format for each model. | The same change in each form. **Done on 2026-12-05** (`a2f61da`). | M |
| [WP-182](step-7.md#wp-182-the-window-cards-and-the-timeline) | The window: the diff and command cards, output, revert. | Each card with each warning. **Done on 2026-12-05** (`0ad7bb3`). | L |
| [WP-183](step-7.md#wp-183-the-window-folders) | The window: the folder picker and the Folders page. | A folder granted; each setting changed. **Done on 2026-12-05** (`e18d814`). | L |
| [WP-184](step-7.md#wp-184-the-command-line) | The command line: `--folder`, typed calls. | A run with `--folder`; refused with no terminal and no grant. **Done on 2026-12-06** (`1c32e32`). | M |
| | **Stop and look** | | |
| [WP-185](step-7.md#wp-185-the-flatpak-the-workspace) | The Flatpak: the workspace. | The arguments as data; a trial with the user's go-ahead. **Done on 2026-12-06** (`277cd22`). | L |
| [WP-186](step-7.md#wp-186-the-flatpak-a-granted-folder) | The Flatpak: a granted folder. | The real path both ways. **Done on 2026-12-06** (`b5189da`). | M |
| [WP-187](step-7.md#wp-187-the-flatpak-host-access) | The Flatpak: host access, through one guarded function. | The guard has one caller; a trial with the user's go-ahead. **Done on 2026-12-06** (`7585a0d`). | L |
| [WP-188](step-7.md#wp-188-a-stdio-mcp-server-contained) | A stdio MCP server, contained, by a switch. | It connects contained and is ended whole. **Done on 2026-12-06** (`72294eb`). | M |
| [WP-189](step-7.md#wp-189-documentation) | Documentation. | A test runs the page's first example. **Done on 2026-12-06** (`cee190b`). | S |
| [WP-191](step-7.md#wp-191-secret-files-covered-in-the-sandbox) | Secret files covered in the sandbox (added 2026-12-05; built after WP-179). | A contained command cannot read a `.env`. **Done on 2026-12-06** (`9e28cbe`). | M |
| [WP-192](step-7.md#wp-192-landlock-under-bwrap-with-the-network-on) | Landlock under bwrap with the network on (added 2026-12-05; built after WP-191). | A local listener and an abstract socket are not reached. **Done on 2026-12-06** (`376b537`). | M |
| [WP-190](step-7.md#wp-190-closing-step-7) | Closing step 7: a real model, with the user's go-ahead. | The trial and the pages are written. **Done on 2026-12-06** (no commit: the trial is on the step's page; the last source commit is `cee190b`). | S |

WP-172 to WP-175 need WP-171. WP-176 needs WP-170 and WP-175. WP-177 needs WP-172 and WP-176. WP-180 needs WP-174 and WP-177. WP-182 to WP-184 need WP-180. The Flatpak's packages come after the second stop. No package uses a real model before WP-190, and none works outside a folder it made.

## Step 8: GNOME: search, Open with, quick ask

Cut into packages on 2026-12-06. Each package's detail is on [the step's own page](step-8.md), with the [eight decisions](step-8.md#decided-on-2026-12-06) made for it and [the safety rules](step-8.md#the-packages) every package of it keeps. The cutting and the order are my proposal. It is the last step of the build order. **Noted on 2026-12-11:** a [step 9](#step-9-the-loose-ends-three-features-the-flatpak-and-the-release-entry) was added that day.

| Package | What | Done when | Size |
| --- | --- | --- | --- |
| [WP-200](step-8.md#wp-200-measurements) | Measurements: the provider's start in both forms, a read beside a writer. | Written down; the provider's form is named. **Done on 2026-12-10** (no commit: [the results](../experiments/wp200/results.md)); the form is the small process, 182 ms against 573 ms. | M |
| [WP-201](step-8.md#wp-201-the-read-only-reader) | The read-only reader: the version check, the switches, the query. | Off, a wrong version and a tool result all return nothing. **Done on 2026-12-10** (`b40328b`). | M |
| [WP-202](step-8.md#wp-202-the-search-provider) | The search provider, its service file and its `.ini`. | Each method answers on a private bus; a result opens a session link. **Done on 2026-12-10** (`a943f1e`). | L |
| [WP-203](step-8.md#wp-203-the-search-switches) | The search switches, in Preferences. | The reader reads what Preferences wrote. **Done on 2026-12-10** (`bb36a9b`). | S |
| [WP-204](step-8.md#wp-204-the-missing-actions) | The missing actions: New Agent. | The pinned lists hold five. **Done on 2026-12-10** (`aed8802`). | S |
| WP-204a | Added on 2026-12-11 at the stop: the daemon's notices on a native desktop, through `org.gtk.Notifications`. | The fake of the Shell's service is called first outside a Flatpak. **Done on 2026-12-11** (`50fc08f`). | M |
| | **Stop and look:** a list for the user to try. Native half done on 2026-12-11 (see step 8); the rest moved to the next stop. | | |
| [WP-205](step-8.md#wp-205-open-with-images) | Open with: images. | An image attaches to a new chat; nothing is sent. **Done on 2026-12-11** (`d06b105`). | M |
| [WP-206](step-8.md#wp-206-open-with-documents) | Open with: documents. | Attach or import; Cancel does nothing. **Done on 2026-12-11** (`186378f`), after WP-207. | M |
| [WP-207](step-8.md#wp-207-rejoining-a-run-on-opening) | Rejoining a run on opening, in each kind of tab. | Each kind has its test. **Done on 2026-12-11** (`28ca427`), before WP-206. | M |
| | **Stop and look:** a list for the user to try | | |
| [WP-208](step-8.md#wp-208-the-quick-ask-session) | The quick ask session: shown nowhere, deleted on close. | In no list and no search; swept at the daemon's start. **Done on 2026-12-11** (`b6b49db`). | M |
| [WP-209](step-8.md#wp-209-the-quick-ask-view) | The quick ask view. | An answer streams; Escape leaves nothing; Continue leaves one chat. **Done on 2026-12-11** (`327ea05`). | L |
| [WP-210](step-8.md#wp-210-the-quick-ask-command) | The quick ask command, `tureen quick-ask`. | The word reaches the action, with Tureen running and not. **Done on 2026-12-11** (`b8deb88`). | S |
| [WP-211](step-8.md#wp-211-the-global-shortcuts-portal-a-trial) | The Global Shortcuts portal: a trial, with the user's go-ahead. | The trial is written; built only if it worked. **Done on 2026-12-11** (`1155f47`); the Flatpak not tried yet. | M |
| [WP-212](step-8.md#wp-212-documentation) | Documentation. | The page's names are held to the source. **Done on 2026-12-11** (`e39c21a`). | S |
| [WP-213](step-8.md#wp-213-closing-step-8) | Closing step 8. | The user's report and the pages are written. **Done on 2026-12-11:** the last list was given, the user reported "Generally testing is good" and closed the step; no commit of its own (the pages are not in git). | S |

WP-202 needs WP-200 and WP-201. WP-203 needs WP-201. WP-206 needs WP-205. WP-209 needs WP-208. WP-210 and WP-211 need WP-209. No package touches the desktop's session bus, the Shell or the user's keys: what only the real desktop can show is a list the user tries at each stop.

## Step 9: the loose ends, three features, the Flatpak and the release entry

Added and cut into packages on 2026-12-11, after a review of steps 1 to 8. Each package's detail is on [the step's own page](step-9.md), with the [nine decisions](step-9.md#decided-on-2026-12-11) made for it and [the safety rules](step-9.md#the-packages) every package of it keeps. The cutting and the order are my proposal.

| Package | What | Done when | Size |
| --- | --- | --- | --- |
| [WP-220](step-9.md#wp-220-the-two-tests-that-failed-once) | The two tests that failed once: explained, and fixed where the fault is the daemon's. | A hundred delayed runs of each pass. **Done on 2026-12-12** (`b79a821`). The hundred runs were under load; the delay aid does not reach these tests. | M |
| [WP-221](step-9.md#wp-221-small-faults) | Small faults: the diff header, bytecode, `--trace`'s last line, git under `folders/list`, a cut reply's words, a bound on an image's pixels, a reload at teardown, the secrets' exceptions, a probe answered `{}`. | Nine tests, one for each. **Done on 2026-12-12** (`e893d9a`). Eight of the nine then; the bound on an image's pixels on the same day (`c0e7b03`), a header reader of Tureen's own, as the user decided. | M |
| [WP-222](step-9.md#wp-222-the-chats-answering-onto-the-shared-code) | The chat's answering, onto the code the Agents tab and the Activity window share. | The chat's card tests pass unchanged. **Done on 2026-12-12** (`c4b8490`). `_card_answered` stays as routing for the chat's own two questions. | M |
| [WP-223](step-9.md#wp-223-a-changed-address-asks-for-the-key) | A host whose address changes asks for its key again. | The next request carries no key. **Done on 2026-12-12** (`2bf3733`). The rule is `providers.base.keeps_key`'s, asked by the store and the editor. | S |
| [WP-224](step-9.md#wp-224-a-contained-servers-network-switch) | A contained stdio server's network switch (schema 32). | Off, a loopback listener is not reached. **Done on 2026-12-12** (`14564c9`). Schema version 32. The export is Claude Desktop's form and carries nothing of the sandbox: left so. | M |
| [WP-225](step-9.md#wp-225-replaced-turns-in-the-chat-and-the-export) | Replaced turns: hidden in the chat with a line that opens them; current turns in Markdown, everything in JSON. | A turn replaced twice draws once, with two behind it. **Done on 2026-12-12** (`52a1bc6`). A chat's JSON is a list of messages: `replacedBy` is on each message of a replaced turn. | M |
| [WP-226](step-9.md#wp-226-run-again-and-edit) | Run Again and Edit, in a chat. | Tests click each in a window; both refused while a run works. **Done on 2026-12-12** (`9e54c81`). Run Again and Edit in the chat tab; the chat kind refuses a supersedes that is not a whole tail; a replacing turn its host never saw is drawn | L |
| | **Stop and look:** a list for the user to try, native. | | |
| [WP-227](step-9.md#wp-227-the-settings-file-and-its-export) | The settings file and `settings/export`. | One of everything exports with no secret in it. **Done on 2026-12-12** (`7bc4564`). settings_file and settings/export; test_settings_file joined the core list | M |
| [WP-228](step-9.md#wp-228-import-what-is-applied-and-what-waits) | Import: plain settings applied, the rest waits for a window. | Each kind of change waits; a bad file changes nothing. **Done on 2026-12-12** (`dad7d5d`). settings/import, settings/imports and settings/confirmImport; test_settings_import joined the core list | L |
| [WP-229](step-9.md#wp-229-export-and-import-in-the-window-and-the-command) | Export and import in Preferences and `tureen settings`. | Two of three changes accepted and applied. **Done on 2026-12-12** (`5856e92`). Settings File group, the confirmation dialog, tureen settings export and import; test_import_words joined the core list | M |
| [WP-230](step-9.md#wp-230-a-recipe-for-the-new-agent) | A recipe for the New Agent: `preset`, a folder given at the run. | A scripted model edits a file in the test's folder. **Done on 2026-12-12** (`43a0392`). preset agent, the folder given at the run; test_recipe_agent joined the core list | L |
| [WP-231](step-9.md#wp-231-a-recipes-check) | A recipe's check by a command: the model is told, then the run fails. | Passes, fails then passes, fails for good, blocked, declined. **Done on 2026-12-12** (`0373972`). check: command and tries; a run with a check completes only when it passes | M |
| [WP-232](step-9.md#wp-232-mcp-roots) | MCP roots, by a switch for each server (schema 33). | A New Agent's call gets the run's folders; a chat's an empty list. **Done on 2026-12-12** (`375aa4c`). Schema 33; `test_mcp_roots` joins the core job's list. | M |
| | **Stop and look again:** a list for the user to try, native. | | |
| [WP-233](step-9.md#wp-233-words) | Words that say more than is so, in 14 catalogues. | `test_i18n` passes. **Done on 2026-12-13** (`a648d30`). The Allow Once item built as one line on the card, no button changed. | S |
| [WP-234](step-9.md#wp-234-documentation) | Documentation. | The pages' names are held to the source. **Done on 2026-12-13** (`f431a59`). A page of its own for the settings file; `test_step9_documentation` joins the core job's list. | M |
| [WP-235](step-9.md#wp-235-the-flatpak-built-for-the-users-desktop) | The Flatpak, built for the user's desktop; the list written. | The bundle or the steps exist. **Done on 2026-12-13** (`f431a59`). The bundle is under /var/tmp/tureen-step9; no commit of its own. | S |
| [WP-236](step-9.md#wp-236-the-flatpak-on-a-real-desktop-with-d12) | **Stop:** the Flatpak on a real desktop, with D12. | The user's report, row by row. **Done on 2026-12-13** (`f431a59`). Rows 1 to 7 pass; row 8 as written on the step's page; row 9 not listed. No commit of its own. | M |
| [WP-237](step-9.md#wp-237-what-the-flatpak-showed) | What the Flatpak showed: the daemon's notices there, at the least. | Each failed row fixed and tried again, or listed. **Done on 2026-12-13** (`311975d`). four fixes from the Flatpak stop; to be tried again by the user | L |
| [WP-238](step-9.md#wp-238-the-release-entry) | The release entry: version, date, metainfo, the README's statement. | The entry validates; CI green. **Done on 2026-12-13** (`64e810f`). Closed on the user's word without the version: the release will be 1.0.0, no date is picked, and more is to be built first. Done here: CI's install with static deltas (`2adcb59`), the suite's time named by file (`4b2ca17`) and the suite run as two jobs for each kind of runner (`64e810f`); the release text and the README's statement are drafted on the step's page. The number, the date, the entry and the statement are gates before a release. | S |
| [WP-239](step-9.md#wp-239-closing-step-9) | Closing step 9. | Every proposal settled or listed. **Done on 2026-12-13** (`bf25f6b`). The pages brought up to what was built, every Left open row of steps 2 to 9 marked, every proposal settled; the link check clean. | S |

WP-220 to WP-224 need nothing of this step. WP-226 needs WP-222 and WP-225. WP-228 needs WP-227, WP-223 and WP-224. WP-229 needs WP-228. WP-231 needs WP-230. WP-237 needs WP-236. The Flatpak is installed by the user, at WP-236, and by nobody else; no package uses a real model or a real server without the user's word.

## Step 10: what is built before the release

Begun on 2026-12-13, the day step 9 was closed without the release's version: more is built before 1.0.0, and this step holds it. **It is being cut:** the user describes each package, and it is added to [the step's own page](step-10.md), with [what was given and decided for it](step-10.md#decided-on-2026-12-13) and [the safety rules](step-10.md#the-packages) every package of it keeps. Twenty-eight packages are defined so far, in three parts: two made final on 2026-12-13; twelve defined the same day for [sub-agents and four more things an agent has elsewhere](step-10.md#sub-agents-and-what-else-an-agent-has-elsewhere), with [what was decided for them](step-10.md#decided-on-2026-12-13-for-sub-agents); and fourteen defined the same day for [two host types, Anthropic and Google Gemini](step-10.md#the-anthropic-and-gemini-host-types), with [what was decided for them](step-10.md#decided-on-2026-12-13-for-the-host-types). The cutting and the sizes are my proposal. The branch is `agentic-architecture-step-10-subagents`.

| Package | What | Done when | Size |
| --- | --- | --- | --- |
| [WP-240](step-10.md#wp-240-the-output-cap-worked-out-for-each-model) | The agent's output cap (`agent.max_output_tokens`), worked out for each model: the least of its own most, a quarter of its context and 32,768; empty is automatic, 0 sends none, a number is fixed. "Automatic" on Preferences' empty row. | A table on the one function passes; the cap sent, the context's measure and the summary's cap agree in a test. **Done on 2026-12-13** (`1353a57`). One figure changed in the build, by the user's word: the summary's own request is capped at an eighth of the context, not a quarter, or no run on a context of 131,072 or less would have summarised. A reviewer read the diff without the builder's report. No file was added to `tests/run_core.py`. | L |
| [WP-241](step-10.md#wp-241-a-reply-cut-off-as-it-reasoned) | A reply of reasoning alone, cut off at its length, no longer ends as an empty success: an agent's run tells the model once and then fails in words; a chat, a single response, a comparison's column and a model-to-model turn fail in words at once. | The stored run's reply, replayed, fails in words in each of the five kinds. **Done on 2026-12-13** (`e3024ca`). The reply was scripted from the user's page; the stored run was not opened. A reviewer read the diff without the builder's report. No file was added to `tests/run_core.py`. The six new strings were read and accepted by the user on 2026-12-13. | L |
| | **Stop and look:** a list for the user to try, native, with the model that showed the fault. | | |
| [WP-242](step-10.md#wp-242-the-two-apis-measured) | Anthropic's and Google's APIs measured with real keys through Tureen's own transport: the model lists, the streams, thinking by model, what each does with a history that lacks or changes a model's reasoning, errors, caching, the count calls. No source. | A results page answers every point, with what was charged. **Done on 2026-12-13** by the lead, no source and no commit: [the results](../experiments/wp242/results.md), 506 requests, $0.06 and $0.11 by list price. A refusal, a safety block and a rate limit were not provoked; the free tier was not reached, the key being on a paid one. | L |
| [WP-243](step-10.md#wp-243-reasoning-carried-between-turns) | What a host wants back from a reply (signed thinking, thought steps, encrypted reasoning) is kept unread as `REASONING_ENCRYPTED_VALUE` and returned to the type and model that made it, and left out after a summary. | A scripted provider that refuses a request without it passes in four kinds. **Done on 2026-12-13** (`85cedfa`). No real host type carries anything yet; the two flags are set by the tests' scripted types alone. A reviewer read the diff without the builder's report, and a fix round followed. `tests/test_carried.py` was added to `tests/run_core.py`. | L |
| [WP-244](step-10.md#wp-244-the-anthropic-host-type) | The Anthropic host type: the Messages API streamed, the model list with its limits, thinking as a summary with effort levels, tools, structured output, images in. Chats, comparisons, model-to-model and agent runs; no Knowledge, Images or Decisions. | Its tests pass, and each kind runs on the real API with the cheapest model. **Done on 2026-12-13** (`71391d7`). The four real checks were made by the lead with `claude-haiku-5-5` through Tureen's own engine on a scratch store, each at plain "on" and at `max`: all complete, blocks carried back, nothing dropped or sent again, under one cent. A reviewer read the diff without the builder's report, and a fix round followed. `tests/test_anthropic.py` was added to `tests/run_core.py`. | L |
| [WP-245](step-10.md#wp-245-anthropics-refusals) | A request Anthropic declines: in words, and a switch on the host, on to begin with, that lets another model answer; the reply says which. Schema 34. | Scripted refusals pass in each kind, switch off and on. **Done on 2026-12-13** (`240f1bf`). Schema 34. One real chat of two turns with the switch on was taken by the API on `claude-sonnet-5-5`; no refusal was provoked. Read by the lead (M). No file was added to `tests/run_core.py`. Three new strings, proposed until the user reads them. | M |
| [WP-246](step-10.md#wp-246-the-gemini-host-type-chat) | The Gemini host type: chat on the Interactions API with nothing stored, the model list, thinking levels by model, tools, structured output. | Its tests pass, and each kind runs on the real API with the cheapest model. **Done on 2026-12-13** (`31aeaf9`). Read by a fresh reviewer (L), one fix round. Each kind ran on the real API on `gemini-3.5-flash-lite` and on `gemini-3.5-flash` at `high`. **`tests/test_gemini.py` was added to `tests/run_core.py`.** Three new strings, proposed until the user reads them. Two fixes to WP-245 came from CI beside it: `80941ac` (the window-modes count) and `8af7097` (a GTK import in a core test). | L |
| | **Stop and look:** the two hosts in a chat and an agent's run. | | |
| [WP-247](step-10.md#wp-247-gemini-embeddings) | Knowledge on a Gemini host: text and images. | A small collection is made and searched on the real API. **Done on 2026-12-13** (`0264fdd`). Read by the lead (M). A collection of two texts and a picture was made and searched on the real API on `gemini-embedding-2`, and on `gemini-embedding-001` for the texts. No file was added to `tests/run_core.py`; no new string. The size where none is asked, 768, is proposed until the user answers. | M |
| [WP-248](step-10.md#wp-248-gemini-images) | Images on a Gemini host, each model's settings from a measured table. | One image is made on the real API. **Done on 2026-12-13** (`f67ff45`). Read by the lead (M). One image was made on the real API on `gemini-3.1-flash-lite-image` at `1K`. No file was added to `tests/run_core.py`; no new string. | M |
| [WP-249](step-10.md#wp-249-gemini-decisions) | Decisions on a Gemini host: yes or no, choice and score, with images; no boxes. | One decision of the three kinds is made from the Decisions tab's own request. **Done on 2026-12-13** (`d776373`). Read by the lead (M). One decision of the three kinds with a picture was made on the real API from the Decisions tab's own request. No file was added to `tests/run_core.py`; no new string. | M |
| [WP-250](step-10.md#wp-250-openais-reasoning-carried) | OpenAI's encrypted reasoning carried by WP-243's mechanism. | A run of three turns on the real API sends back what it was given. **Done on 2026-12-13** (`7d25c9f`). Read by the lead (S). An agent's run of four requests on the real API sent the first reply's item back three times, nothing refused. No file was added to `tests/run_core.py`; no new string. **The build stopped here on the user's word** (2026-12-13): WP-251 is not begun until they say. | S |
| | **Stop and look:** Gemini's other kinds, and an agent's run on each of the three companies' hosts. | | |
| [WP-251](step-10.md#wp-251-prompt-caching-for-every-host-that-takes-it) | Prompt caching on every host that takes it: what an agent sends is the same bytes up to what is new; cache markers on Anthropic and, through OpenRouter and Vercel, on the models that take them; the tokens read and written shown and priced. | A run of five turns on each of the three shows tokens read from the cache from its second turn. **Done on 2026-12-17** (`745eafa`). Read by a fresh reviewer (L); one fix round. An agent's run of five requests on Claude Haiku 5.5 read from the cache from its second request on all three and was charged $0.00053 against $0.00122 (Anthropic, by list price), $0.00053 against $0.00118 (OpenRouter) and $0.00056 against $0.00118 (Vercel). **Always on, no switch,** by the user (2026-12-17). OpenRouter and Vercel mark Anthropic's models alone: two markers on a Gemini model through OpenRouter cost more than none (measured at the review). One new string. No file was added to `tests/run_core.py`. | L |
| [WP-252](step-10.md#wp-252-exact-token-counts) | The context's measure uses the host's own count where it has a call for one and being wrong matters. | A count is shown beside what the reply reported. **Dropped by the user, 2026-12-17,** on the measuring: the estimate is 7% to 44% low on a run's first request alone and corrected by the host's count from the second. Nothing built. | M |
| [WP-253](step-10.md#wp-253-a-pdf-attached-to-a-chat) | A PDF attached to a chat, sent as a document where the host and model read them; not offered elsewhere. | A question about a PDF is answered on each real host. **Done on 2026-12-18** (`849e53d`), after WP-254. Schema 35 (`artifacts.pages`, the user's choice of 2026-12-17). Read by a fresh reviewer, one fix round of twelve points (`--document` in the completions, the summary's size, the export, an unread PDF never sent as one page, nothing parsed on the main loop). The real check on `claude-haiku-5-5` and `gemini-3.5-flash-lite`, twice: two right answers on each, the estimate within 1% of the host's count, the PDF read from the cache on Anthropic's second turn. Twenty-four new strings; `test_documents` added to the core job's list. | L |
| [WP-254](step-10.md#wp-254-web-search-by-the-host) | Web search by the host: a switch in a chat, a tool in an agent's run, asked about once for a run and counted against Maximum tool calls. Begins with four points put to the user. | One search in a chat and one in a run on each real host. **Done on 2026-12-17** (`6a16986`). Read by a fresh reviewer, one fix round: `max_uses` is one number for a run (a changed one drops bound thinking, measured), a paused turn resent unchanged, search blocks carried wherever they come and never without their result, one logged call for each of Gemini's queries, caps on what is kept. The real check on `claude-haiku-5-5` and `gemini-3.5-flash-lite`, twice: asked once, counted, logged, the blocks sent back with nothing dropped on Anthropic and nothing sent back on Gemini. Nine new strings; `test_host_search` added to the core job's list. | L |
| [WP-255](step-10.md#wp-255-documentation) | The user's pages for the two host types and the four features, and what each company keeps. | The link check is clean, and each statement about a company has its source. **Done on 2026-12-18** (`3b36b8d`). Read by the lead: each figure and link of "What each company keeps and sees" held to the pages read on 2026-12-17. No source changed, the version unchanged, no release entry. | M |
| | **Stop and look:** caching, a PDF and search. | | |
| [WP-256](step-10.md#wp-256-the-loop-reads-the-log-by-owner) | Every reader of the log in the agent's loop takes whose events it reads. No behaviour changes. | The loop's tests pass unchanged; a log of two owners is read apart. **Done on 2026-12-18** (`fea19b9`). One request's reading of a log of 2,000 turns shared by four owners takes about 3.3 seconds on this machine, and 0.75 on 500 turns of one; nothing was made quicker. | M |
| [WP-257](step-10.md#wp-257-a-sub-agent-in-a-run) | A sub-agent inside its parent's run: `spawn_agent` starts one in the background and `wait_agent` waits; the child is the same loop on its own thread, with the parent's tools or fewer, its failure a result, stopped alone, and carried on from the log after a pause or a restart. Three at once. | Scripted runs of a parent and two children pass, a restart among them. **Done on 2026-12-18** (`a28884a`). The two tools are registered as placeholders only a run's record can name, until WP-262; a wait that came back with nothing is no move for the stuck check and is not counted. | L |
| [WP-258](step-10.md#wp-258-talking-to-a-sub-agent-and-ending-one) | `send_input`, `close_agent`, `list_agents`; the parent is told, in a kept message, when a child ends; a run does not end while a child works. | A parent that answers early is asked again and uses what came in. **Done on 2026-12-18** (`5d01612`). An empty reply to a telling is nothing to add; failed requests in a row are counted since the agent's last message. | L |
| [WP-259](step-10.md#wp-259-approvals-questions-and-limits-over-a-runs-agents) | A child's call is decided by the run's policy; a question names who asks, and an answer for the run covers the tree; tool calls and cost are counted over every agent, turns for each. | A child asks while another works, and each goes on. **Done on 2026-12-18** (`5b65834`). A question and a pause never go out together; the budget is not reserved. | L |
| [WP-260](step-10.md#wp-260-agents-in-one-folder) | Writes and commands wait their turn across a run's agents; Revert covers a child's changes. | Two children write one file, one after the other. **Done on 2026-12-18** (`5113a5c`). No schema change: the changes are in `file_changes`, under each call. | M |
| [WP-261](step-10.md#wp-261-a-recipe-as-a-sub-agent) | A saved prompt recipe run as a sub-agent, with its variables; it can only narrow what the parent has. | A recipe runs as a child; one that asks for more is refused. **Done on 2026-12-18** (`628f1b6`). The run's record gains `agentRecipes`; the limits counted over the run are never a recipe child's own. | M |
| [WP-262](step-10.md#wp-262-the-views) | The timeline's groups with state and Stop, the cards, the Activity window, the commands' output, the session's switch (on for a New Agent), Preferences. | A run of three agents is drawn and printed. **Done on 2026-12-18** (`e90170c`). The five tools are part of the New Agent's default tools. The build stopped here; the stop-and-look is the user's. | L |
| | **Stop and look:** sub-agents, scripted and then with a real model on the user's word. | | |
| [WP-263](step-10.md#wp-263-a-time-limit-for-a-run) | A time limit for a run: time worked, over every agent; none by default. | Reached, it is asked about or fails in words. **Done on 2026-12-18** (`1a96e35`). `limits.max_minutes`; `tureen run --max-minutes`. | S |
| [WP-264](step-10.md#wp-264-a-projects-instructions-file) | `AGENTS.md` in the working folder, read by a switch on the folder that is asked once; the project's words, which widen nothing. Schema 35. | Asked once and kept; a file that asks for more changes nothing. **Done on 2026-12-18** (`41f3b4c`). Schema 36. | M |
| [WP-265](step-10.md#wp-265-a-plan-the-agent-keeps) | A plan the agent writes and ticks off, shown at the head of the run; one for each agent. | A plan is kept through a summary. **Done on 2026-12-18** (`2024b78`). `update_plan`, on for both presets. | M |
| [WP-266](step-10.md#wp-266-commands-that-keep-running) | A command still running at its limit is handed back with a handle: wait, read, send input, stop. Ended with its agent and its run. | Nothing is left running after its tests, natively and in the Flatpak's. **Done on 2026-12-19** (`b27a273`). The tool `command`; input asked about every time. | L |
| [WP-267](step-10.md#wp-267-documentation-of-the-third-part) | The user's pages for the third part. | The link check is clean. **Done on 2026-12-19** (`4327fdf`). | M |
| | **Stop and look, the last.** | | |
| | *More packages, if the user describes them.* | | |

WP-240 needs nothing of this step. WP-241 needs WP-240. WP-242 needs two key files from the user; WP-243 needs it; the two host types need WP-240 to WP-243; the rest need the host types ([what depends on what](step-10.md#the-packages)). No package uses a real model without the user's word but where its "done" names a request to Anthropic or Google, with the cheapest model, within about $5 for each company over the step. None reads Tureen's real data but the first two, which may read one stored run with the database opened read-only. The third part needs nothing of the second but its order, since it changes the same loop: WP-256 first, WP-257 on it, the rest on WP-257, and the four other things after WP-259.

## Step 11: the agent's tab drawn again, and saved agents

Begun on 2026-12-19. **It is being cut:** the user describes each package, or picks it from the [package proposals](package-proposals.md), and it is added to [the step's own page](step-11.md). On 2026-12-19 the user chose [pages in the lower half, folded away and back, and saved, named agents](step-11.md#decided-on-2026-12-19). Seven packages are proposed and none is final. The user answered seven questions the same day: a saved agent holds no folders, a session copies its agent and says when it changed, and the Conductor and the New Agent are one kind. The same day the user answered the last: [the Conductor goes from the window and the engine](step-11.md#answered-on-2026-12-19). Every question is answered; each package is made final when it starts. No branch is cut.

| Package | What | Done when | Size |
| --- | --- | --- | --- |
| [WP-268](step-11.md#wp-268-the-lower-half-as-pages) | The lower half as pages: the agent's row with Thinking beside the model, the task with Run, the switcher and its pages, the menu; the Conductor's the same. | At the screenshot's size the chosen page shows six rows; nothing on a page opens or scrolls inside it. **Done on 2026-12-19** (`9af3d50`). One kind of agent in the window: New Conductor, its desktop action and Ctrl+Shift+C gone. | L |
| [WP-269](step-11.md#wp-269-the-lower-half-folded-away-and-back) | The lower half folded away and back: a button, the height kept, half to begin, one line folded. | Folded and opened, the height it had; Run folds it. **Done on 2026-12-19** (`2a4c39a`). | M |
| | **Stop and look: the layout.** | | |
| [WP-270](step-11.md#wp-270-one-kind-in-the-engine) | One kind in the engine, the Conductor gone: one preset, a file tool needs a folder, `preset` read from old data. | A run with a folder has the file tools, one without none; old data keeps its meaning (schema 37). **Done on 2026-12-20** (`2bed988`). | M to L |
| [WP-271](step-11.md#wp-271-saved-agents-the-store-and-the-engine) | Saved agents: the store, the document and its check, the engine's calls. Schema 38 (37 is WP-270's migration). | Put, read, renamed, listed, deleted and imported through the engine; an import narrowed for every run profile. **Done on 2026-12-20** (`7ea42e1`). | L |
| [WP-272](step-11.md#wp-272-saved-agents-in-the-window) | Saved agents in the window: the drop-down, save and save as, the sidebar's section, the Instructions page. | Saved from a tab, opened from the sidebar with every page; the mark, Save Changes, the changed-since line. **Done on 2026-12-20** (`a34b142`). | L |
| [WP-273](step-11.md#wp-273-saved-agents-in-files-and-on-the-command-line) | Saved agents in files and on the command line. | Export and import in the window and as `tureen agents`; `tureen run --agent`. **Done on 2026-12-20** (`ef3cbaf`). | M |
| [WP-274](step-11.md#wp-274-documentation) | Documentation. | The user's pages, the README and a test holding them to the source; no screenshots (A2). **Done on 2026-12-20** (`47b8606`). | M |
| | **Stop and look: saved agents.** | | |
| | *More packages, as the user describes or picks them.* | | |

## Step 12: a model the agent names, and what a model reads of a tool's result

Begun on 2026-12-20, from a run of the user's own: an agent asked to use "OpenAI's Luna" was given no list of models to choose from (871 of them, 156 KB, past the 16 KiB a model reads of one result, and not stored), named a model that is not one, was told it was "no longer available", and said so in its answer. Luna was there. [What the user saw, and what the source has](step-12.md#what-the-user-saw), are on [the step's own page](step-12.md). The user [decided seven points the same day](step-12.md#decided-on-2026-12-20): what a model reads of a result follows its context (an eighth, at most 32,768 tokens, 16 KiB where the context is not known), with two settings; the file tools follow; a tool may use a near name, and the agent goes on with its best guess and says what it used. Sixteen packages are proposed and none is final. The user [confirmed the lead's three readings](step-12.md#answered-on-2026-12-20) the same day: with several near names the tool lists them and the orchestrator picks, the two settings are the share and the ceiling, and they hold for a chat's tools. And a stored result is read by a tool of its own, `read_result`, in every run, and `read` then reads files alone. **A second matter was named by the user the same day: the plan an agent keeps** ([what the source has](step-12.md#the-plan-what-the-source-has-today)). The user [decided thirty-nine points](step-12.md#the-plan-decided-on-2026-12-20), each from [options the lead described](step-12.md#the-plan-the-options-considered): the plan is the session's and is carried into its next run; it is seen on a Plan page, the last of the lower half, where its switch moves; the person does not edit it; the orchestrator may give a sub-agent a plan, which the child then owns, and reads back the count and the step in progress; a plan approved first is a planning part of the same run in which the policy refuses every write and paid call and a command runs only where it can change nothing, ended by the model's answer, its approval holding for the session and kept in the session's record, the setting left on; a run that ends with steps not completed says so and is not asked to go on; and the user's page is a new `documentation/planning.md`. Four more came of [a comparison with Claude Code, Codex, goose, the OpenHands SDK, aider and Tau](step-12.md#compared-with-other-agents): the approved plan has a text, the answer that ends planning; a role, planner, whose model answers while a run plans; questions with options, in any agent's run; and while planning any command runs in the sandbox with the folders held read-only. Every question is answered. **It is built after step 11.** No branch is cut.

| Package | What | Done when | Size |
| --- | --- | --- | --- |
| [WP-275](step-12.md#wp-275-list_models-that-always-fits) | `list_models` that always fits: by host, by a word of the name, with a limit; grouped by host; counts and the roles' models where the whole is too large. | Proposed: on 871 scripted models the bare call fits and the word finds the three names. **Done on 2026-12-20** (`57b04a1`). | M |
| [WP-276](step-12.md#wp-276-a-name-that-is-not-listed) | A name that is not listed: looked for before the approval; one near name used and said; several listed; the tool's own English. | Proposed. **Done on 2026-12-20** (`aa5a218`). | M |
| [WP-277](step-12.md#wp-277-no-result-is-a-count-alone) | No result is a count alone: the executor's rule, a tool of its own that reads a stored result in every run, a test over every built-in tool, `search_collection` and `list_agents` cut to fit. | Proposed. **Done on 2026-12-20** (`96ceea2`). | L |
| [WP-278](step-12.md#wp-278-the-limit-follows-the-model) | The limit on what a model reads of a result follows the model's context: one function, two settings, the log's bound apart. | Proposed: a table on the one function passes. **Done on 2026-12-20** (`2af26e7`). | L |
| [WP-279](step-12.md#wp-279-the-file-tools-follow) | The file tools follow: measured first, each tool's figures put to the user. | Written with the figures. **Done on 2026-12-20** (`c9034c0`). | M |
| [WP-280](step-12.md#wp-280-the-agents-instructions) | The agent's instructions: finding a model's name, and going on with the likeliest. | Proposed. **Done on 2026-12-20** (`dd60032`). | S |
| [WP-281](step-12.md#wp-281-the-real-check-and-the-users-pages) | The real check, with the user's task, and the user's pages. | Proposed. **Done on 2026-12-20** (`39877c7`; the check is on the step's page). | S |
| | **Stop and look: the user's own task.** | | |
| [WP-282](step-12.md#wp-282-the-plan-is-the-sessions) | The plan is the session's: read over a session's runs, given to a later run once, one call of the engine's. | Proposed: a second run is given the first's plan word for word, once. **Done on 2026-12-20** (`173861c`). | M |
| [WP-291](step-12.md#wp-291-openais-newer-models-have-a-known-context) | OpenAI's newer models have a known context: the type's table brought up to date, and a default for a chat model it does not name. Added on 2026-12-20 from the real check of WP-281; built after WP-282. | Every chat model OpenAI listed on 2026-12-20 has a known context, and an unlisted name takes the default. **Done on 2026-12-20** (`9bb6c42`). | S |
| [WP-292](step-12.md#wp-292-what-to-update-as-new-models-come-out) | What to update as new models come out: `documentation/model-updates.md`, a row for each hand-kept table or fact that a provider's new models make stale, a prompt to run from time to time, and a test that holds the page to the source. Added on 2026-12-20 at the user's word; built after WP-291. | Every hand-kept model table in the source has a row, and every constant the page names is in the source. **Done on 2026-12-20** (`ae86d43`). | S |
| [WP-283](step-12.md#wp-283-the-plan-page) | The Plan page in the lower half: the plan as it stands, each sub-agent's, the switch moved from Sub-agents. | Proposed. **Done on 2026-12-20** (`b8101e6`). | M |
| [WP-284](step-12.md#wp-284-a-sub-agents-plan) | A sub-agent's plan: `spawn_agent`'s `plan`; the count and the step in progress in `wait_agent` and `list_agents`; the whole at an ending with steps left. | Proposed. **Done on 2026-12-20** (`cf47ed0`). | M |
| [WP-285](step-12.md#wp-285-a-plan-approved-first) | A plan approved first: the setting, the policy's refusals while planning, a command in the sandbox read-only, the question and its card with the plan's text, the command line. | Proposed: a write and a paid call are refused while planning, whatever the rules say, and a test command runs and cannot write. **Done on 2026-12-21** (`959829d`). | L |
| [WP-286](step-12.md#wp-286-a-runs-end-and-its-plan) | A run's end and its plan: the words where a run ends with steps not completed. | Proposed. **Done on 2026-12-21** (`8cb6560`). | S |
| [WP-287](step-12.md#wp-287-the-plan-on-the-command-line-and-copied) | The plan on the command line, and copied: `tureen history plan`, Copy Plan. | Proposed. **Done on 2026-12-21** (`d411c12`). | S |
| [WP-289](step-12.md#wp-289-a-model-for-planning) | A model for planning: the role planner, the change of model at the approval, the warning of what it costs. | Proposed. **Done on 2026-12-21** (`1573d55`). | M |
| [WP-290](step-12.md#wp-290-questions-with-options) | Questions with options: a tool of the loop's own in any agent's run, its card, the terminal, the switch. | Proposed. **Done on 2026-12-21** (`7129b4c`). | M |
| [WP-288](step-12.md#wp-288-the-real-check-and-the-plans-page) | The real check of the plan, and `documentation/planning.md`. Built last, after WP-290. | Proposed. **Done on 2026-12-21** (`b8b2c88`; the real check cost about $0.15 on OpenAI). | M |
| | **Stop and look: the plan.** | | |
| | *More packages, as the user describes or picks them.* | | |

## Step 13: skills

Begun on 2026-12-20, at the user's word: a system for skills, folders of instructions with a `SKILL.md` in the form of the Agent Skills standard, which an agent is told of by a line each, loads when a task calls for one, and reads the files of as it needs them. It takes in row B5 of the [package proposals](package-proposals.md) and the place [step 11](step-11.md) left for a Skills page. The lead read the standard, eight other agents, the SkillsMP API and the source the same day ([compared with other agents](step-13.md#compared-with-other-agents), [what the source has today](step-13.md#what-the-source-has-today)), and the user [decided seventy-nine points](step-13.md#decided-on-2026-12-20): skills are read from Tureen's own library, from the folders other agents keep in the home folder (`~/.agents/skills`, `~/.claude/skills`, `~/.codex/skills`), where a skill is off until switched on, from the project's own, by its granted folder's switch, and from three built into Tureen; a model reads them by three tools of Tureen's own (`search_skills`, `load_skill`, `read_skill_resource`) and nothing is asked at a load; a script runs through `shell` alone, and only where the person has allowed that skill's scripts; a skill widens nothing; a menu item, Skill Manager, opens a dialog that lists, finds and imports them, from GitHub, a zip, a folder and SkillsMP's search, into Tureen's library alone; updates are checked from the manager and never at start; a project's choice of skills is kept on its granted folder; and the agent may write a skill, approved on a card every time. Nineteen packages are proposed, WP-295 to WP-313, with WP-293 and WP-294 left free at the user's word, and every question the lead foresaw is answered. **Built after step 12 is finished,** on the branch `agentic-architecture-step13-skills`, all nineteen without a wait at the first stop.

| Package | What | Done when | Size |
| --- | --- | --- | --- |
| [WP-295](step-13.md#wp-295-reading-a-skill) | Reading a skill: `SKILL.md` by the standard, leniently, with PyYAML. | Proposed. **Done on 2026-12-21** (`4a8bdb2`). | M |
| [WP-296](step-13.md#wp-296-the-places-and-the-store) | The places and the store: every level found, what is on, the store's table, the engine's calls, `tureen skills`' first four commands, the Flatpak's permission. | Proposed. Cut in two by the lead. **Done on 2026-12-21** in two halves: `eb0f276` (the places, the store at schema 41, the engine's calls, the setting, the Flatpak's permission), `ec6071e` (a type hint that stopped the engine loading on Python 3.11) and `35d86dc` (`tureen skills list`, `show`, `on`, `off`). | L |
| [WP-297](step-13.md#wp-297-built-in-skills) | Built-in skills: how they ship, and the three written. | Proposed. **Done on 2026-12-21** (`5750829`). | M |
| [WP-298](step-13.md#wp-298-the-list-in-a-run) | The list in a run: taken once, kept in the log, fitted to the model. | Proposed. **Done on 2026-12-21** (`f2b023a`). Not released alone: it lands with WP-299. | M |
| [WP-299](step-13.md#wp-299-the-three-tools) | The three tools: `load_skill`, `read_skill_resource`, `search_skills`. | Proposed. **Done on 2026-12-21** (`95e75ec`), after a fresh reviewer and a fix round. | L |
| [WP-300](step-13.md#wp-300-through-a-summary) | Through a summary: loaded skills recorded and given again. | Proposed. **Done on 2026-12-21** (`689e2b1`). | M |
| [WP-301](step-13.md#wp-301-scripts-the-sandbox-and-the-rules) | Scripts, the sandbox and the rules: a skill's folder seen read-only, skills folders kept from writes, the twelve rules tested together (corrected on 2026-12-21: the step page has twelve). | Proposed. **Done on 2026-12-21**, in two halves, each read by a fresh reviewer: what a run knows of its skills' scripts, the refusal by a command's words, a write into a skills folder asked every time, the mark and the twelve rules' test (`ff00690`); the sandbox, natively and in the Flatpak's two forms (`57f4d3b`). | L |
| [WP-302](step-13.md#wp-302-a-projects-skills) | A project's skills: the walk, the folder's switch, the question. | Proposed. **Done on 2026-12-22** (`cd405e4`; schema 42). | M |
| [WP-303](step-13.md#wp-303-sub-agents-recipes-and-saved-agents) | Sub-agents, recipes and saved agents: `spawn_agent`'s `skills`, the documents' field, the request's member. | Proposed. **Done on 2026-12-22** (`8b34584`; lists of tests mended in `035d7a3`). | M |
| | **Stop and look: skills in a run.** | | |
| [WP-304](step-13.md#wp-304-the-skills-page-and-name) | The Skills page and `/name`. | Proposed. Cut in two by the lead. **First half done on 2026-12-22** (`475185f`): `/name`, `tureen run --skill`, and `skills/list` and `skills/get` for a folder's project. **Second half done on 2026-12-22** (`8c31103`): the page, the view of one skill and the completion in the message's field. | M |
| [WP-305](step-13.md#wp-305-a-projects-choice) | A project's choice: kept on the granted folder. | Proposed. **Done on 2026-12-22** (`76473de`, schema 43). | S |
| [WP-306](step-13.md#wp-306-the-skill-manager) | The Skill Manager: the menu item, the dialog, the list, one skill, switch and remove. | Proposed. **Done on 2026-12-22** (`8f3eab7`), after a fresh reviewer's round. | L |
| [WP-307](step-13.md#wp-307-import-a-zip-and-a-folder) | Import, a zip and a folder: the one path, the limits, the check, the review. | Proposed. Cut in two by the lead. **The engine's part done on 2026-12-22** (`37d1574`, schema 44), after a fresh reviewer's round: packing, unpacking, the check, the preview, the install. **The window's part done on 2026-12-22** (`d36f9b7`), after a fresh reviewer's round: the manager's two entries and the review's pages. | L |
| [WP-308](step-13.md#wp-308-from-github) | From GitHub: the address's forms, the commit, the archive. | Proposed. **Done on 2026-12-22** (`e5b8b32`). The interface is from the lead's memory of GitHub's; the one real fetch is WP-313's. | M |
| [WP-309](step-13.md#wp-309-skillsmp) | SkillsMP: the search, its page, the token in the keyring. | Proposed. **Done on 2026-12-22** (`401c826`). SkillsMP's answers are not yet known: the client takes several forms, and the one real search is WP-313's. | M |
| [WP-310](step-13.md#wp-310-sources-versions-and-updates) | Sources, versions and updates: the check on a button, an update shown as what changes. | Proposed. **Done on 2026-12-22** (`f0e1328`, schema 45). | M |
| [WP-311](step-13.md#wp-311-the-command-line) | The command line: the rest of `tureen skills`. | Proposed. **Done on 2026-12-22** (`b189744`). | S |
| [WP-312](step-13.md#wp-312-create_skill) | `create_skill`: the tool, its card, its switch. | Proposed. **Done on 2026-12-22** (`25ea45c`). | M |
| [WP-313](step-13.md#wp-313-the-real-check-and-the-users-page) | The real check and the user's page: `documentation/skills.md`. | Proposed. **Done on 2026-12-22** (`81ecbde`; the real check by the lead at `25ea45c`). | M |
| [WP-314](step-13.md#after-the-build-wp-314-to-wp-316) | The built-in skill `tureen-tools` on a choice no option of which fits: a yes or no question beside it, not "none of these". Asked by the user on 2026-12-23, after a real run. | **Done on 2026-12-23** (`19fd300`), by the lead. | S |
| [WP-315](step-13.md#after-the-build-wp-314-to-wp-316) | A load says "Read a file of it with read_skill_resource." only of a skill with a file beside its `SKILL.md` (finding A of the real check). | **Done on 2026-12-23** (`d869d84`), by the lead. | S |
| [WP-316](step-13.md#after-the-build-wp-314-to-wp-316) | **Open as Chat**, **Open as Decision** and **Open as Image** put in the text a handle stood for; what cannot be put in stays as written and a toast names it. | **Done on 2026-12-23** (`e7c9e4d`). | M |
| | **Stop and look: the manager.** | | |

## Step 14: context and limits, a plan document, web search on OpenAI hosts, and PDFs on more hosts

Begun on 2026-12-24, from row E4 of the [package proposals](package-proposals.md) and a question of the user's: can any model fetch a page or search the web, as an agent and in a chat? [What the source has](step-14.md#what-the-source-has-today): any model that calls tools fetches, and only an Anthropic or Google Gemini host searches. The user [decided the same day](step-14.md#decided-on-2026-12-24): OpenAI's own search is built for OpenAI hosts, its citations drawn as links in the text; a PDF goes on an OpenAI host and through OpenRouter and the Vercel AI Gateway; every other model is given a PDF's text, which reverses decision 24 of step 10; and Tureen gets no search tool of its own at this time, [what was read of the services](step-14.md#search-services-read-for-later) being kept for later. **A second set was asked for the same day, and is built first:** a context size the person gives (row B13), a refusal as too long shown with a way to the setting, turns and tool calls that may be unlimited, more of the fixed limits made settings, defaults for larger models, and an agent and a page for small local ones ([what was decided](step-14.md#context-and-limits-decided-on-2026-12-24)). **A third set is built after it:** an agent's plan becomes a document in Markdown, which the model writes and revises and the person reads whole, comments on and approves, with the checklist an optional way to track progress ([what was decided](step-14.md#a-plan-document-decided-on-2026-12-24)). Nineteen packages are proposed. **The build began on 2026-12-24** on `step-14` (PR #45), the lead committing and pushing each package after its review.

| Package | What | Done when | Size |
| --- | --- | --- | --- |
| [WP-323](step-14.md#wp-323-a-context-size-the-person-gives) | A context size the person gives, by host and model. | **Done 2026-12-24, `4a0ea57`.** | M |
| [WP-324](step-14.md#wp-324-an-unknown-context-and-a-refusal-to-act-on) | An unknown context assumed to be 128,000 tokens; a refusal as too long shown, with Set Context Size…. | **Done 2026-12-24, `9d054a5` and `ddc118e`.** | M |
| [WP-325](step-14.md#wp-325-unlimited-turns-and-tool-calls) | Unlimited turns, tool calls and chat tool rounds, as a choice. | **Done 2026-12-24, `a955bbe`.** | M |
| [WP-326](step-14.md#wp-326-fixed-limits-that-become-settings) | Fixed limits that become settings. | **Done 2026-12-24, `cabcbca`.** | M |
| [WP-327](step-14.md#wp-327-defaults-for-larger-models) | Defaults for larger models. | **Done 2026-12-25, `5b39df7`.** | S |
| [WP-328](step-14.md#wp-328-one-place-for-the-limits) | One place for the limits, in Preferences and for a session. | **Done 2026-12-25, `a13232b`.** | M |
| [WP-329](step-14.md#wp-329-small-local-models) | Small local models: the agent Small Model, and `documentation/small-models.md`. | **Done 2026-12-25, `9c76743`.** | M |
| | **Stop and look: context and limits.** | | |
| [WP-330](step-14.md#wp-330-the-plan-document-and-its-tool) | The plan document, its versions, and the tool `write_plan`. | **Done 2026-12-25, `530fa2c`.** | M |
| [WP-331](step-14.md#wp-331-approving-the-document) | The document approved, with or without steps. | **Done 2026-12-25, `28b48f7`.** | M |
| [WP-334](step-14.md#wp-334-later-runs-sub-agents-and-summaries) | The document in later runs, sub-agents and summaries. | **Done 2026-12-25, `c7a8b12`.** | M |
| [WP-332](step-14.md#wp-332-the-document-read-whole) | The document read at full size, its versions compared, copied and saved. | **Done 2026-12-25, `5c5f37a`.** | M |
| [WP-333](step-14.md#wp-333-comments-on-the-document) | Comments on passages, sent together. | **Done 2026-12-25, `a01b843`.** | M |
| [WP-335](step-14.md#wp-335-the-command-export-and-the-users-pages) | The command, export, the user's pages and the real check. | **Done 2026-12-25, `a0fbcf0`;** the real check run by the lead the same day. | S |
| | **Stop and look: a plan document.** | | |
| [WP-317](step-14.md#wp-317-openais-search-and-a-pdf-on-three-hosts-measured) | OpenAI's search, and a PDF on three hosts, measured. | **Done 2026-12-25, by the lead** (no source, no commit: [the results](../experiments/wp317/results.md)). | S |
| [WP-318](step-14.md#wp-318-web-search-on-an-openai-host) | Web search on an OpenAI host, with links in the text. | **Done 2026-12-25, `f43906f`** (the model's own links; and only web addresses are links in drawn Markdown from here on). | M |
| [WP-319](step-14.md#wp-319-a-pdf-on-an-openai-host) | A PDF on an OpenAI host. | **Done 2026-12-25, `88a8e76`** (every PDF is sent as `document.pdf`: no name of the person's file). | M |
| [WP-320](step-14.md#wp-320-a-pdf-through-the-gateways) | A PDF through OpenRouter and the Vercel AI Gateway. | **Done 2026-12-25, `a71b669`** (a gateway model whose details are not known reads none). | M |
| [WP-321](step-14.md#wp-321-a-pdfs-text-for-every-other-model) | A PDF's text for every other model, and for `read` in an agent's run. | **Done 2026-12-25, `e39a2e2`** (the text held in memory, not stored; no schema change). | M |
| [WP-322](step-14.md#wp-322-the-real-check-and-the-users-pages) | The real check and the user's pages. | **Done 2026-12-25, `ed78048`** (the check run by the lead: about $0.04 in all). **All nineteen packages of step 14 are built.** | S |
| | **Stop and look.** | | |
| [WP-322a](step-14.md#wp-322a-the-refusal-while-planning-names-write_plan) | The refusal of a change while planning names `write_plan`. Picked by the user on 2026-12-25, after the build. | **Done 2026-12-25, `7af3aef`.** | S |
| [WP-322b](step-14.md#wp-322b-a-button-that-clears-the-plan) | A button on the Plan page that clears the plan document. Picked by the user on 2026-12-25. | **Done 2026-12-25, `b9f7f62`.** | M |
| [WP-322c](step-14.md#wp-322c-a-long-runs-time) | A long run's time no longer grows with the square of its turns. Picked by the user on 2026-12-25. | **Done 2026-12-25, `921b410` and `547b8ae`.** 160 turns 12 s where 60; the plan's ratio not met (3.4 for under 3). | L |
| | *More packages, as the user describes or picks them.* | | |

## Step 15: Compact

Planned on 2026-12-24, at the user's request, while step 14 was being built. A person shortens what the model is sent of a chat or an agent's session, by a button or by itself before the context is full; nothing is deleted. The user [decided seven points](step-15.md#decided-on-2026-12-24) the same day. It begins after WP-323, 324, 326, 328 and 334 of step 14. **Nothing is built.**

| Package | What | Done when | Size |
| --- | --- | --- | --- |
| [WP-336](step-15.md#wp-336-one-summariser-for-both) | One summariser for both, and a place for a compact between runs. | **Done 2026-12-25, `73db887`.** A compact between runs is a run of kind `compact`; schema still 47. | L |
| [WP-337](step-15.md#wp-337-compact-now-in-an-agents-session) | Compact now in an agent's session, and the word everywhere. | **Done 2026-12-25, `29d10e0`.** `sessions/compact`; the place, the dialog and the words were ruled by the lead and are on the step page for the user. | M |
| [WP-338](step-15.md#wp-338-compact-now-in-a-chat) | Compact now in a chat. | **Done 2026-12-25, `5c38f50`.** The place, the marker, the notice's button and the outline were ruled by the lead and are on the step page for the user. | L |
| [WP-339](step-15.md#wp-339-autocompact) | Autocompact. | **Done 2026-12-25, `50a5e89`.** Pushed at the user's word with one local failure not run again (see the step page); the build is stopped after it. | M |
| [WP-340](step-15.md#wp-340-the-summarys-model) | The summary's model, as a setting. | **Done 2026-12-25, `501ee19`.** `agent.summary_model`; the setting is itself the consent for a paid host; one fallback to the session's own. | M |
| [WP-341](step-15.md#wp-341-old-tool-results-trimmed) | Old tool results trimmed in agents' runs. | **Done 2026-12-26, `e26a88d`.** Results with a handle from 1,024 tokens, kept as one event of the log; a file read has no handle and is never trimmed. | M |
| [WP-342](step-15.md#wp-342-undo) | Undo. | **Done 2026-12-26, `0ecb6ad`.** `sessions/undoCompact`; an undo is a run of the kind `compact` of its own, and the store leaves both out. | S |
| [WP-343](step-15.md#wp-343-rebuilt-from-the-full-history) | Rebuilt from the full history. | **Done 2026-12-26, `7db9330`.** `sessions/compact` `rebuild`; a part at a time, one record; the dry run says the requests. | M |
| [WP-344](step-15.md#wp-344-the-command-the-users-pages-and-the-real-check) | The command, the user's pages and the real check. | **Done 2026-12-26, `576de8b`.** `tureen history compact`; the pages; the real check run by the lead, its results on the step page. | M |
| | **Stop and look.** | | |

## Step 16: more of each company's API, signing in to MCP servers, and an agent's run as a tool

Planned on 2026-12-24, from row E10 of the [package proposals](package-proposals.md). The user [chose by company](step-16.md#decided-on-2026-12-24): nothing with sound or video, and nothing for Google Gemini or Ollama. Rows D1 and B10 were [added the same day](step-16.md#two-more-mcp), signing in by our own code and with a client document on GitHub Pages; a client may start only a saved agent the person allowed. It is built after steps 14 and 15. **Nothing is built.**

| Package | What | Done when | Size |
| --- | --- | --- | --- |
| [WP-345](step-16.md#wp-345-openais-type-brought-up-to-date) | OpenAI's type brought up to date. | **Done 2026-12-26, `e66949a`.** A row for `gpt-6.3-astra`; `phase` kept and sent back; the tokens written to the cache; shutdown dates on image and embedding models. | S |
| [WP-346](step-16.md#wp-346-what-no-page-settles-measured) | What no page settles, measured. | **Done 2026-12-26, by the lead, no commit.** [Results](../experiments/wp346/results.md) in `experiments/wp346/`. | S |
| [WP-347](step-16.md#wp-347-fast-on-openai-and-anthropic) | Fast, on OpenAI and Anthropic. | **Done 2026-12-26, `d5c933a`.** Speed, Standard or Fast, in a chat and an agent's session; what served it in the reply's figures; Fast over its limit on Anthropic sent once more at standard. | M |
| [WP-348](step-16.md#wp-348-how-long-replies-are-on-openai) | How long replies are, on OpenAI. | **Done 2026-12-26, `6c7f11e`.** Reply Detail, Automatic, Low, Medium or High, in a chat and an agent's session, for the models the type's table names. | S |
| [WP-349](step-16.md#wp-349-an-exact-count-on-openai) | An exact count of tokens, on OpenAI. | **Done 2026-12-26, `c60e736`.** A provider may count a request before it is sent; asked on a first request with a picture or PDF and where the estimate is near or over; Count Exactly in a chat. | M |
| [WP-350](step-16.md#wp-350-a-cache-kept-for-an-hour) | A cache kept for an hour, on Anthropic. | **Done 2026-12-26, `b010019`.** A host's switch, off to begin with; every cache marker of an agent's turn holds the hour, settled as the run begins; schema 48. | S |
| [WP-351](step-16.md#wp-351-citations-on-anthropic) | Citations, on Anthropic. | **Done 2026-12-26, `76dd0d7`.** A PDF and a library's passages cited by a model that cites; the reply keeps where each cited text came from; numbered marks that open the quoted words; exports and history list them. | L |
| [WP-352](step-16.md#wp-352-privacy-and-region-on-the-gateways) | Privacy and region, on the gateways. | **Done 2026-12-26, `4e1e2cf`.** Two switches on an OpenRouter or a Vercel host and a region on a Vercel host, in every request that holds anything of the person's; schema 49. | M |
| [WP-353](step-16.md#wp-353-a-price-ceiling-and-fallback-models) | A price ceiling and fallback models. | **Done 2026-12-26, `1386b54`.** A ceiling on an OpenRouter host's chat models; up to three fallback models as a model's setting on both gateways, the reply naming who answered; schema 50. | M |
| [WP-354](step-16.md#wp-354-what-is-left-on-the-account) | What is left on the account. | **Done 2026-12-26, `4f3648b`.** What an OpenRouter key and account, and a Vercel account, have spent and have left, in the host editor and by `tureen hosts account`. | S |
| [WP-355](step-16.md#wp-355-lm-studios-models-loaded-and-unloaded) | LM Studio's models loaded and unloaded, at a context size. | **Done 2026-12-26, `858a0fe`.** Load, Reload and Unload on a model's page, a load as a job at the size the person gave; what is loaded shown with its context. | M |
| [WP-356](step-16.md#wp-356-the-real-check-and-the-users-pages) | The real check and the user's pages. | **Done 2026-12-26, `3db089b`.** A real check for each package through Tureen's own providers; the support table's new rows; what OpenAI keeps and what the gateways keep, in their own words. | S |
| | **Stop and look.** | | |
| [WP-357](step-16.md#wp-357-signing-in-to-an-mcp-server) | Signing in to an MCP server: the flow and its tokens. | **Done 2026-12-26, `a7844b6`.** The sign-in's flow in the engine, its tokens in the keyring, schema 51; every auth scenario of the conformance suite passes; a fresh review found nothing serious. | L |
| [WP-358](step-16.md#wp-358-signing-in-from-the-window) | Signing in from the window. | **Done 2026-12-26, `e07d78c`.** Sign In…, Give Up and Sign Out on a server's page, three window-only calls, a client id and secret in the editor; proved on scripted servers. **The real check with two hosted servers is the user's and was not made.** | M |
| [WP-359](step-16.md#wp-359-an-agents-run-as-a-tool) | An agent's run as a tool. | **Done 2026-12-26, `dfa10b5`.** `run_agent`, `wait_agent_run`, `stop_agent_run` and tasks, by the user's three decisions of that day (a session of its own, the window answers all, over HTTP too with a lease); the allowed list is a setting until WP-360; a fresh review found nothing serious. | L |
| [WP-360](step-16.md#wp-360-letting-a-client-start-an-agent) | Letting a client start an agent. | **Done 2026-12-26, `2cdf79a`.** The Agents group on the MCP Clients page; an entry keeps what was allowed and a widened agent waits; removing an entry stops its runs; the card names the client's run; the MCP server page written anew. Real check by the lead with a scripted client and a real model; Claude Code itself is the user's. | M |
| | **Stop and look.** | | |

## Step 17: documents in and out, an agent's notes, and a run's changes

Planned on 2026-12-26, from rows D5, D2, D6, B15, B4 and B3 of the [package proposals](package-proposals.md), and **complete as a plan** by the user's word of that day. A client sees only the collections the person shares, none to begin with, and reads their documents without being asked about ([what was decided](step-17.md#decided-on-2026-12-26)). It is built after step 16. **The build began on 2026-12-26,** on the branch `step-14`, by the user's word to build WP-361 through WP-377.

| Package | What | Done when | Size |
| --- | --- | --- | --- |
| [WP-361](step-17.md#wp-361-collections-shared-with-outside-clients) | Collections shared with outside clients. | **Done 2026-12-26, `e010645`.** The setting `mcp_server.collections`, the group Collections on the MCP Clients page, and one place (`tools.shared`) that says which collections a run may see, read at each call. | M |
| [WP-362](step-17.md#wp-362-a-document-read-by-a-tool) | A document read, by a tool. | **Done 2026-12-26, `ad0baae`.** `read_document`: a document's text a page at a time by an offset or by pages, an image document, or a collection's list, in the collections a run may see; a hit gains `offset`; a person's own agent has it by default. | M |
| [WP-363](step-17.md#wp-363-documents-as-resources) | Documents as resources. | **Done 2026-12-26, `4ecf2b0`.** `tureen:collection/<id>` and `tureen:document/<id>` with `?offset=`; a read is a run of `read_document` in the client's session; parts of 100,000 characters and 500 documents; links in the two tools' answers. | M |
| [WP-364](step-17.md#wp-364-output-schemas) | Output schemas for the two tools. | **Done 2026-12-26, `e226f9e`.** `search_collection` and `read_document` declare their object's shape, closed, with room for `_tureen`, which the server adds wherever a schema has that room. | S |
| [WP-366](step-17.md#wp-366-an-agent-opens-a-servers-resources) | An agent opens a server's resources. | **Done 2026-12-26, `f6c0d66`.** A switch **Resources and Prompts** on each server (schema 52); the client's three resource methods; `read_resource`, one tool for every such server, in a request only while a server has the switch on, never a client's. | M |
| [WP-367](step-17.md#wp-367-a-servers-resource-attached) | A server's resource attached. | **Done 2026-12-26, `2377a9a`.** A second button and a dialog **From a Server** in a chat; a text, an image or a PDF attached as a copy, the text a new kind of attachment (`src/attached_text.py`); in the agent tab the dialog inserts the resource's name and address. | M |
| [WP-368](step-17.md#wp-368-a-servers-prompts-in-the-composer) | A server's prompts in the composer. | **Done 2026-12-26, `c925aa0`.** `prompts/list`, `prompts/get` and suggestions in the client under the server's switch; the prompts in the `/` list of the agent tab and, for the first time, of a chat; taken only by choosing, put in the field to change, never sent by itself. | M |
| [WP-369](step-17.md#wp-369-a-resource-saved-to-a-collection) | A resource saved to a collection. | **Done 2026-12-26, `ad46e98`.** **Save to Collection…** in the dialog From a Server and on a server's text attached to a message, through the library's own import; a record of a document's origin (`knowledge_origins`, schema 53), shown where a web page's address is. | S |
| [WP-370](step-17.md#wp-370-an-agent-adds-to-a-collection) | An agent adds to a collection. | **Done 2026-12-26, `df253a5`.** `create_collection` and `add_to_collection` for the person's own agents; each call asked about whatever allows a write (`Risk.keeps`), with "for this run" for one collection; the origin kept in WP-369's record. No step of the schema. | M |
| [WP-371](step-17.md#wp-371-live-text-in-a-tools-card) | Live text in a tool's card. | **Done 2026-12-26, `24b31d8`.** `generate_text`'s reply in its call's card as it is written, at a command's own pace (twice a second for ten seconds, then once in five); `Tool.live_output`. No string, setting, call or schema change. | S to M |
| [WP-372](step-17.md#wp-372-an-agent-sends-a-notification) | An agent sends a notification. | **Done 2026-12-26, `123afe0`.** `notify`: a person's own agent sends a desktop notification in the middle of its work; a switch in Preferences; one in 30 seconds, ten in a run; nothing while the session is in view. A new notice and the call `notices/answer`. No step of the schema. With it `ea3cd21`: the agent tab's **Files and Commands** holds the file tools alone. | S |
| [WP-365](step-17.md#wp-365-the-real-check-and-the-users-pages) | The real check and the user's pages, first part. | **Done 2026-12-26, `d174f33`** (the pages), with `f405306` (a template's `{?…}` may be absent, a fault the harness found). The real check run by the lead the same day; its results and the first stop-and-look list are on the step page. The set's last commit is `781b1bf` `[arm]`. | M |
| | **Stop and look.** | | |
| [WP-373](step-17.md#wp-373-instructions-of-the-persons-own) | Instructions of the person's own. | **Done 2026-12-26, `6afe590`.** `agent.own_instructions`: **Your Instructions** on the Tools page of Preferences, sent to every agent of the person's after the project's file, taken once into the run's log. No step of the schema. | S |
| [WP-374](step-17.md#wp-374-notes-an-agent-keeps) | Notes an agent keeps. | **Done 2026-12-26, `408666e`** (schema 55; L, fresh review: nothing serious, five points mended before the commit). `remember`, `recall`, `forget`; notes by granted folder and for every folder; asked each time; no mark for this computer's models (the user's word of 2026-12-26). | L |
| [WP-375](step-17.md#wp-375-notes-seen-corrected-and-emptied) | Notes seen, corrected and emptied. | **Done 2026-12-26, `5b90fb7`.** A page **Memory** in Preferences (the switch, a search, notes by folder and Everywhere, Add, Edit, Forget, Forget All); five calls of the window alone; **Read n notes** at a run's head; Forget beside a step; `tureen memory list`. | M |
| [WP-376](step-17.md#wp-376-what-a-run-changed-kept-and-compared) | What a run changed, kept and compared. | **Done 2026-12-26, `c1f4e18`** (schema 54). What a `write` or an `edit` wrote is kept; `changes/diff` gives one diff a file for a run or a session; what commands and git changed in a repository is named; a notice when changes are put back. Built before WP-374, which waited for the user's word. | M |
| [WP-377](step-17.md#wp-377-a-runs-changes-in-one-view) | A run's changes in one view. | **Done 2026-12-26, `fbc81fd`.** The line under a run and **Show Changes**; the window **Changes** (This Run, The Whole Session; each file once with its diff and who changed it; what commands changed, named); Revert for a file, any run or the session; `tureen history changes`, `tureen revert`. | M |
| [WP-365](step-17.md#wp-365-the-real-check-and-the-users-pages) | The real check and the user's pages, second part. | **Done 2026-12-26, `2637881`** (the pages). The last real check run by the lead the same day (`run-last17.sh`): notes, your instructions and a run's changes with the window, on a small local model and a hosted one; its results and the last stop-and-look list are on the step page. The step's last commit is `9095eee` `[arm]`, CI green with ARM. | S |
| | **Stop and look.** | | |

## Step 18: the chat's composer in pages, the web on by default, and an agent's thinking levels

Planned on 2026-12-26, from the user's own words. **Planning is open:** the user may add packages ([what was decided](step-18.md#decided-on-2026-12-26)). **The build began on 2026-12-26,** on the branch `step-14`, by the user's word to build WP-379 through WP-381 in the plan's order (WP-380, WP-381, WP-379), without WP-378.

| Package | What | Done when | Size |
| --- | --- | --- | --- |
| [WP-380](step-18.md#wp-380-thinking-levels-for-agents) | Thinking levels for agents, at Model default to begin with. Built first. | **Done 2026-12-26, `f70b479`.** The composer's list Thinking in the agent's row for every model that offers more than its default; Model default unless chosen, in the tab, `fill`, `tureen run` and a client's agent; a level kept in the draft, the session and a saved agent (format still 1), the word `default` taken wherever a level is; a sub-agent on the run's model at its level, on another at the model's default. | M |
| [WP-381](step-18.md#wp-381-a-sub-agents-thinking-level) | A sub-agent's thinking level, chosen by the orchestrator as it starts it. | **Done 2026-12-27, `ce97274`.** `spawn_agent`'s `thinking`, checked against the call's model before anything is asked and kept in the sub-agent's record from its start; `list_models` says which levels a chat model takes; the heading, the card and the terminal's question name model and level; a sentence on choosing in the default instructions. | S to M |
| [WP-378](step-18.md#wp-378-the-chats-composer-in-pages) | The chat's composer in pages, for chats, responses and comparisons. | **Done 2026-12-27, `ba7f84f`,** after WP-379 at the user's word. The model's row, the message, the lines by it and four pages under a switcher that fold away; a response and a comparison with theirs; the split shared with the agent's tab in `widgets/run_split.py`; nothing sent or kept changed. Fresh review: nothing serious, one small fault mended by the lead. | L |
| [WP-379](step-18.md#wp-379-the-web-on-by-default) | The web on by default: the host's search for agents and chats, Fetch Web Page for chats. | **Done 2026-12-27, `52fbc75`,** before WP-378, on the Options expander of then. The search is in an agent's default tools and never in a recipe's; a new chat starts with the search and Fetch Web Page on; a chat asks once and a turn goes by the answer of the turn before; a question about the search nobody answers lets the run go on without it. | M |
| [WP-382](step-18.md#wp-382-an-agents-memory-on-its-folders-page) | An agent's memory on its Folders page: the notes of the folders chosen, managed there, and further folders' notes read by the agent. Added 2026-12-27; built after WP-378, on the user's word. | **Done 2026-12-27, `ec4134a`,** after WP-378. A run is sent its further folders' notes, each under its path; `recall` names the folder, `remember` and `forget` refuse a further folder's note; the section Memory on the Folders page with the rows and dialogs of Preferences, now in `widgets/note_rows.py`. Checked by the lead on a real host. | M |
| | **Stop and look.** | | |

## Step 19: a daemon that gives way to a new build, and small packages

Planned from 2026-12-27 on. **Planning is open:** the user may add packages ([what was decided](step-19.md#decided-on-2026-12-27)). **The build began on 2026-12-27,** on the branch `step-19` (pull request 46), by the user's word to build WP-383 and WP-384, then stop. **Both are built** (2026-12-27); CI found one fault of the tests' own teardown, one of step 17's product (**Open Memory** opened nothing) and one test that answered too early, mended in `b2be9ef`, `5dc58bf` and `ceae9bd`, the last green with ARM. On 2026-12-27 the user asked to build WP-385 through WP-391 on the same branch, then extended the run to WP-392 and WP-393 in that order.

| Package | What | Done when | Size |
| --- | --- | --- | --- |
| [WP-383](step-19.md#wp-383-a-daemon-that-gives-way-to-a-new-build) | A daemon that gives way to a new build at the same version, and one unknown setting that marks one row of Preferences. | **Done 2026-12-27, `5fad266`.** A stamp installed beside the sources, a hash of them made at build time (`tools/build_stamp.py`); the daemon says its own in `initialize`'s result and grants `daemon/exit` at its own version where two stamps differ; a window that starts takes such a daemon over, one that attaches again shows a banner and asks nothing; a command asks only an idle daemon and otherwise goes on with one line on standard error; one unknown setting marks one row of Preferences. Two details ruled by the lead, on [the step's page](step-19.md#wp-383-a-daemon-that-gives-way-to-a-new-build). | S to M |
| [WP-384](step-19.md#wp-384-a-chats-pages-start-at-half-of-the-height) | A chat's pages start at half of the height, as an agent's. | **Done 2026-12-27, `46a704a`.** `SHARE` in `src/tab.py` is `1 / 2`; a test holds a new chat's editor and a new agent's to the same height in a tall window (477 px each of a tab of 955). | S |
| | **Stop and look.** | | |
| [WP-385](step-19.md#wp-385-register-tureen-and-verify-the-sign-in) | Register Tureen and verify the sign-in. | **Done 2026-12-27, `104f78a`.** The daemon can prepare one browser sign-in, check the callback and verify the ID token for a new or returning registration. A grant without plan use remains separate. No host is offered yet. | M to L |
| [WP-386](step-19.md#wp-386-keep-renew-and-end-a-session) | Keep, renew and end a session. | **Done 2026-12-27, `e97078f`.** Each saved host has its own keyring record. A request renews it once when needed. Sign Out cancels work and keeps the registration, Delete Host forgets it, and unfinished keyring cleanup blocks further use. | M |
| [WP-387](step-19.md#wp-387-models-and-replies-on-a-chatgpt-plan) | Models and replies on a ChatGPT plan. | **Done 2026-12-27, `b571d8b`.** Test Connection lists models. Each turn rechecks the selected model and sends local history. Only a completed response succeeds. A usage limit stops further requests pending review. Registration in Manage Hosts waits for WP-390. | L |
| [WP-388](step-19.md#wp-388-tools-for-chats-and-coding-agents) | Tools for chats and coding agents. | **Done 2026-12-27, `85dfce2`.** A chat or agent offers local functions in one namespace. Only complete, matched calls reach the usual approvals and tools. Replies carry their phases and reasoning back to the same model and registration. | M |
| [WP-389](step-19.md#wp-389-who-may-use-the-plan) | Who may use the plan. | **Done 2026-12-27, `39c2c61`.** The daemon asks the initiating connection about the resolved action and account. Permission ends with the task or session. Background permission is separate. Outside clients cannot list or invoke a plan host, including through saved agents. | L |
| [WP-390](step-19.md#wp-390-chatgpt-in-manage-hosts-and-the-model-picker) | ChatGPT in Manage Hosts and the model picker. | **Done 2026-12-27, `79358b4`.** Add a separate ChatGPT host, sign in through the browser and choose the named registration in chats, agents and prompt recipes. The window asks about the resolved action and offers separate permission to continue after closing. | M to L |
| [WP-391](step-19.md#wp-391-the-terminal-and-the-final-checks) | The terminal and the final checks. | **Done 2026-12-27, `ec85eb5`.** A chat, an agent or a prompt recipe can use an existing registration after a fresh answer on the foreground terminal or in the requested window. Only an explicit host name selects a plan for model discovery or a connection test. Disconnect ends the command’s permission. | M |
| | **[Try the ChatGPT host](step-19.md#try-the-chatgpt-host).** | | |
| [WP-392](step-19.md#wp-392-web-search-on-a-chatgpt-plan) | Web search on a ChatGPT plan. | **Done 2026-12-27, `a68b195`.** Eligible models can search after Network permission. The timeline keeps queries, results, failures and clickable citations. Each completed reply counts all reported searches against Maximum tool calls, even if it goes over. The per-request limit still applies to the OpenAI API-key host. | M |
| | **[Try web search](step-19.md#try-web-search).** | | |
| [WP-393](step-19.md#wp-393-quick-ask-on-a-chatgpt-plan) | Quick Ask on a ChatGPT plan. | **Done 2026-12-27, `420dd06`.** Quick Ask shows the host, local registration and model, even on its own. Each question or retry needs a fresh decision. A changed selection keeps the question. Closing cancels and deletes the exchange. Continue in Tureen saves it once. | S to M |
| | **[Try Quick Ask](step-19.md#try-quick-ask).** | | |

## Step 20: diagrams

Planned on 2026-12-27; [its page](step-20.md). Diagrams in Mermaid 13, drawn offline by librsvg, with no embedded browser: first in plans and replies, then as named diagrams with a history of their own. **The build began on 2026-12-27,** on the branch `step-20` (pull request 47), by the user's word to build WP-395 through WP-403 in the plan's order, then stop.

| Package | What | Done when | Size |
| --- | --- | --- | --- |
| [WP-394](step-20.md#wp-394-what-a-large-model-writes) | What a large model writes, measured. | **Done 2026-12-27.** Sol 6.2 writes four of the six types with no help. Sequence diagrams need one rule and AgentFlow its syntax. [Results](../experiments/wp394/results.md). | S |
| [WP-395](step-20.md#wp-395-the-renderer) | The renderer: a helper process of the daemon, with Mermaid pinned. | **Done 2026-12-27, `606da4b`.** `src/diagrams/`: Mermaid 13.0.0's file unchanged, a helper process started through `reaper.spawn`, fixed light and dark colours, and the call `diagrams/draw` (a form that draws, one that only checks). A diagram has 10 s, an idle helper ends after 60 s, and one above 512 MB resident is ended. The set of nine sources gives the same bytes in the GNOME 50 and 51 runtimes on ARM; x86 is CI's. [As built](step-20.md#wp-395-the-renderer). | M to L |
| [WP-396](step-20.md#wp-396-a-mermaid-block-drawn) | A Mermaid block drawn wherever Markdown is. | **Done 2026-12-27, `d4c1378`.** `src/diagram_block.py`: a closed `mermaid` fence is a `DiagramBlock`, asked of the daemon and made into a texture on the window's own threads, with **Show Source**, **Copy Source** and **Save As…** (SVG, PNG, Mermaid text). It stays code while it streams and where it is faulty, with the line and Mermaid's message below. The six types are drawn in a chat, an agent, Quick Ask and the plan window by a test with the real renderer. [As built](step-20.md#wp-396-a-mermaid-block-drawn). | M |
| [WP-397](step-20.md#wp-397-a-diagram-at-full-size) | A diagram at full size. | **Done 2026-12-28, `b2f7b74`.** `src/widgets/diagram_window.py`: **Open** in a block's bar shows the diagram in a window of its own, with zoom from Fit to 800 %, moving by dragging, the scroll bars and the keyboard, the part in view drawn again sharp at each zoom, the source and the text form beside it, and **Save As…**. A flowchart of 1,000 nodes (153,039 by 651 pixels) is read to its far corner by the keyboard alone and by dragging alone in a test. [As built](step-20.md#wp-397-a-diagram-at-full-size). | S to M |
| [WP-398](step-20.md#wp-398-diagrams-in-the-plan) | Diagrams in the plan, and the skill that teaches them. | **Done 2026-12-28, `2a098cc`.** `write_plan`'s result names each new or changed diagram that is faulty, with its line, Mermaid's message and the hint; the version is kept. The built-in skill `tureen-diagrams` has a page for each of the six types. In the plan window a changed diagram is compared as two pictures, and a diagram takes a comment from a button in its bar. In the real check `gpt-6.2-sol` mended the one faulty diagram it wrote with no word from a person. [As built](step-20.md#wp-398-diagrams-in-the-plan). | M |
| [WP-399](step-20.md#wp-399-into-the-projects-documentation) | Into the project's documentation. | **Done 2026-12-28, `9e2a375`.** `write` and `edit` of a Markdown file name its new or changed faulty diagrams. The tool `export_diagram` draws a diagram into an SVG or PNG file under `write`'s permissions, kept among the run's changes and put back by Revert. The plan window saves a plan with its diagrams as SVG or PNG files beside it. A saved SVG has its own size, background and fonts, and no SVG keeps an address that leads out of it. A saved plan of three diagrams was read back with its three pictures. [As built](step-20.md#wp-399-into-the-projects-documentation). | M |
| [WP-400](step-20.md#wp-400-the-command-outside-clients-and-the-users-pages) | The command, outside clients and the user's pages. | **Done 2026-12-28, `7ecdd14`.** `tureen diagram [FILE]` prints the text form, writes an SVG or PNG with `-o`, or only checks with `--check`; a faulty diagram is said as `FILE:LINE:COLUMN: message` with status 1. Outside MCP clients have the read-only tool `render_diagram`, with its switch in Preferences. The new page `documentation/diagrams.md`, and what changed in nine other pages; `development.md` says how Mermaid is updated. Every command on the pages is run again by `test_diagrams_documentation`. [As built](step-20.md#wp-400-the-command-outside-clients-and-the-users-pages). | S to M |
| | **[Stop and look](step-20.md#stop-and-look).** | | |
| [WP-401](step-20.md#wp-401-named-diagrams) | Named diagrams with a history of their own. | **Done 2026-12-28, `5057e4e`.** A session's named diagrams are kept with every version in the table `named_diagrams` (schema 56). The tool `draw_diagram` writes one whole, replaces a passage, reads or removes it, under the switch Plan and for a sub-agent too. The Plan page lists them, the timeline has a line for each, the diagram window shows a name's versions and compares two as pictures held together and by their lines, and a plan shows one by a `diagram` block, at the version it was approved with. A fresh review found no serious fault. [As built](step-20.md#wp-401-named-diagrams). | M to L |
| [WP-402](step-20.md#wp-402-tureen-draws-an-agent-and-a-run) | Tureen draws an agent and a run, with no model asked. | **Done 2026-12-28, `faca583`.** Tureen writes an AgentFlow diagram of a saved agent and of a finished run itself, with no model asked and nothing kept: names and numbers only. A run is counted in the daemon by the new read call `runs/outline`. **Show as Diagram** is in a saved agent's menu, the agent tab's menu and the Activity window's page. The two built-in agents and a real run with three sub-agents drew without a fault. [As built](step-20.md#wp-402-tureen-draws-an-agent-and-a-run). | M |
| [WP-403](step-20.md#wp-403-the-pages-and-checks-of-the-second-part) | The pages and checks of the second part. | **Done 2026-12-28, `5a17dd3`.** `documentation/diagrams.md` has the sections "Named diagrams" and "A diagram of an agent or a run", and six more points under what Tureen does not do; seven other pages link to them. The page's test holds the new names, bounds and menu entries to the source. With `gpt-6.2-sol` a named diagram was revised over three runs, and a plan showed one by its name. [As built](step-20.md#wp-403-the-pages-and-checks-of-the-second-part). | S |

## Step 21: one connection for a run on a ChatGPT plan

Planned on 2026-12-28; [its page](step-21.md). A run on the ChatGPT host keeps one WebSocket open and sends the whole conversation with each request. In the user's trial that raised what OpenAI's cache gave from 28% to 85%. **WP-409,** added the same day and built first, lets a person allow plan use once in Manage Hosts instead of at every run. **WP-410,** built second, gives agents looser defaults: no limit of turns or tool calls, and fewer questions. **WP-411,** built third, puts the checklist and its buttons over the document on the Plan page. **The build began on 2026-12-28,** on the branch `step-21` (pull request 48), by the user's word to build WP-404 through WP-411 in the plan's order, then stop.

| Package | What | Done when | Size |
| --- | --- | --- | --- |
| [WP-409](step-21.md#wp-409-plan-use-allowed-once-in-manage-hosts) | Plan use allowed once, in Manage Hosts, with a switch to be asked each time. **Built first.** | **Done 2026-12-28, `22ed482`.** A signed-in ChatGPT host has two switches in Manage Hosts, kept in the sign-in's marker file and changed only by a window (`hosts/planUse`): **Ask before each use**, off after a new sign-in and on for a host signed in before, and **Let runs use the plan after I close the window**, off at first. With asking off the daemon makes a window run's permission itself, with every other check kept; a terminal still asks, and pipes, unattended jobs and outside clients stay refused. The line **Using ChatGPT plan** is shown from a private notice, and the question at Quit says which runs end. [As built](step-21.md#wp-409-plan-use-allowed-once-in-manage-hosts). | M |
| [WP-410](step-21.md#wp-410-fewer-questions-and-no-counted-limits-by-default) | Fewer questions, and no counted limits, by default, in the window. **Built second.** | **Done 2026-12-28, `42cd4d6`.** In the window (`tab`, `agent`) **Maximum turns** and **Maximum tool calls** are Unlimited, **Writing files** and **Paid hosts** Allow Without Asking, **Running commands** Ask Once per Run, where one yes covers the run's later commands and the card says so. **Web search by the host** (`approval.host_search`) is a setting of the window's, allowed by default. A folder granted from now on gets **Write Without Asking** where writing is allowed, the home folder never, and the daemon decides it. The warning under an unlimited limit is shown only where a person emptied it. A terminal and outside clients keep their defaults, written out. The scripted done case asks about the first uncontained command alone. [As built](step-21.md#wp-410-fewer-questions-and-no-counted-limits-by-default). | M |
| [WP-411](step-21.md#wp-411-the-checklist-first-on-the-plan-page) | The checklist and the three buttons over the document on the Plan page. **Built third.** | **Done 2026-12-28, `483291a`.** On the Plan page the steps stand first, then **Copy Plan**, **Open Plan** and **Clear Plan…**, then the document with its version's line; without steps the buttons come first. What each button does and copies is unchanged, and so are the plan window and the approval card. [As built](step-21.md#wp-411-the-checklist-first-on-the-plan-page). | S |
| [WP-404](step-21.md#wp-404-how-long-a-kept-connection-helps) | How long a kept connection helps, measured on the plan by the user. | **The script and the lead's part done 2026-12-28; the run on the plan is the user's and not yet made.** `trial.py --waits` is that run. On an API key (`--bounds`) a request of 32 MB went through one WebSocket, eight connections answered at once, and a faulty request is an event with a `status` that leaves the connection open. [As built](step-21.md#wp-404-how-long-a-kept-connection-helps). | S |
| [WP-405](step-21.md#wp-405-websockets-in-the-transport) | WebSockets in the transport, used by no provider yet. | **Done 2026-12-28, `7a3bd44`.** `src/providers/sockets.py`: `Sockets` and `Socket`, one thread with a main context of its own from the first connection to the last, the time limits, kinds of failure and cut secret of HTTP, a refused opening's body read for `failure`, messages to 32 MiB. 25 tests pass on libsoup 3.6.6 and 3.8.0 and each ends with no thread and no connection. Open: a link that dies without a close. [As built](step-21.md#wp-405-websockets-in-the-transport). | M |
| [WP-406](step-21.md#wp-406-a-run-on-one-connection) | A run on one connection, an agent's or a chat's, with HTTP as the way back. | **Done 2026-12-28, `82a3224`.** `src/chatgpt_lines.py` keeps one WebSocket for each run on a ChatGPT plan and one for each sub-agent; `ChatGPTProvider` sends a reply's request on it with every check of an HTTP request, sends again once only where nothing was taken, and goes back to HTTP where no WebSocket opens. Closed with the run, the sign-in, the host, the window and the daemon. 35 tests against a scripted server; a fresh reviewer read the diff against the plan. [As built](step-21.md#wp-406-a-run-on-one-connection). | M to L |
| [WP-407](step-21.md#wp-407-kept-for-the-next-run) | The connection kept some minutes for the session's next run. | **Done 2026-12-28, `eb2c495`.** As a run ends by itself, its first agent's connection, or the chat's, rests for 10 minutes and the session's next run from the same window takes it; within a run a connection rests 15 minutes at most. Closed by one timer, and with its window, session, sign-in and host. The daemon's end gives a server 0.2 seconds to answer a close. 13 new tests, one of them with a real daemon giving way to another build. [As built](step-21.md#wp-407-kept-for-the-next-run). | S to M |
| | **[Stop and look](step-21.md#stop-and-look).** | | |
| [WP-408](step-21.md#wp-408-the-pages-and-the-last-checks) | The pages and the last checks. | **Done 2026-12-28, `16056d7`.** `documentation/hosts-and-providers.md` has "The connection a run keeps open" and a bullet in the privacy notice; `documentation/agents.md` says what of a run on a plan is read from the cache, and when Tureen asks before using the plan. The figures are held to the code's constants by a page test. The commit carries `[arm]`. What the stop and look brings is still to be worked in. [As built](step-21.md#wp-408-the-pages-and-the-last-checks). | S |
| [WP-417](step-21.md#wp-417-a-later-task-and-the-sessions-plan) | A later task and the session's plan: the line a later run is given no longer invites a clearing. | A task that adds to the plan is worked, with a checklist for three or more steps, and the document gets a section on it. | S |
| [WP-418](step-21.md#wp-418-a-cleared-plan-on-the-plan-page) | A cleared plan on the Plan page: a line, Open Plan, and Restore This Version in the plan window. | After a clearing the old versions are one press away, and one restored is the session's document again. | M |
| [WP-419](step-21.md#wp-419-a-folders-settings-from-the-agents-tab) | A folder's trust level and **Folder Settings…** on the agent tab's Folders page. | One press from the tab shows the folder's page in Preferences. | S |

## Step 22: a pane beside the run

Planned on 2026-12-28; [its page](step-22.md). An agent's tab gets a pane at its right, opened by a strip of buttons that are always in view. The window grows by 600 px for it and gives them back when it closes, and the app's default width goes from 1280 to 1000 px. The Plan page and the Tools page move into it from the lower half, and a run's changes are read there with their diffs. **Nothing is built:** the build waits for the user's word.

| Package | What | Done when | Size |
| --- | --- | --- | --- |
| [WP-412](step-22.md#wp-412-the-pane-and-a-window-that-grows) | The pane, its strip and a window that grows, after a trial on GNOME; the default width. | Proposed: opening and closing the pane ten times leaves the run, the left sidebar and the saved width as they were. | L |
| [WP-413](step-22.md#wp-413-the-plan-in-the-pane) | The plan in the pane, opened by itself at a session's first plan; its two switches on the Tools page. | Proposed: with the lower half folded by Run, the steps are seen being marked while the run works. | M |
| [WP-414](step-22.md#wp-414-the-changes-in-the-pane) | The changes in the pane, each file's diff in place. | Proposed: while an agent works, a file it has written appears in the panel and its diff can be read there, with no window opened. | M |
| [WP-415](step-22.md#wp-415-the-tools-in-the-pane) | The Tools page in the pane. | Proposed: every tool can be switched with the lower half folded, and a saved agent sends the same tools as before. | S to M |
| | **[Stop and look](step-22.md#stop-and-look).** | | |
| [WP-416](step-22.md#wp-416-the-pages-and-the-last-checks) | The pages and the last checks. | Proposed: the user's pages say where everything now is, and CI is green on both architectures. | S |

## Steps 2 to 8, in outline

Steps 2 and 3 are cut into packages, [above](#step-2-tools-policy-and-the-chats-loop). Steps 4 to 8 are not yet. **On 2026-12-02 step 4 was cut too;** steps 5 to 8 are not yet. **On 2026-12-04 step 5 was cut;** steps 6 to 8 are not yet.

| Step | What | Plan | Needs deciding first |
| --- | --- | --- | --- |
| 2 | Tool types, the registry, policy, the Tureen tools, and (decided on 2026-11-30) the chat's own loop | [Conductor phase 1](../conductor.md#phases), without the agent loop; [step 2's page](step-2.md) | Nothing |
| 3 | Direct commands, and (decided on 2026-12-01) `history`, `collections`, `settings` and `rules` commands, the activity record, completion and the documentation | [Command line](../tureen-cli.md#phases), all phases but `run` and `recipe`; [step 3's page](step-3.md) | ~~D11's cases with no session, if commands are to work there.~~ Decided on 2026-12-01: a command looks for `/run/user/<uid>` and otherwise fails clearly. |
| 4 | The agent loop, the Agents section, approvals (the large card and the notification; the policy, the rules and the chat's card are step 2), notifications | [Conductor](../conductor.md#phases), [GNOME phase 1](../gnome-desktop-integration.md#phases) | Nothing **Decided on 2026-12-02:** recipes, `tureen run` and `tureen recipe`, the Activity window and all of GNOME phase 1 are in this step; see [step 4's page](step-4.md). |
| 5 | The MCP server | [MCP server](../mcp-server.md#phases) | Nothing **Decided on 2026-12-04:** all three of its phases; see [step 5's page](step-5.md). |
| 6 | The MCP client | [MCP client](../mcp-client.md#phases) | Nothing **Decided on 2026-12-04:** its first three phases, and a server's questions; see [step 6's page](step-6.md). |
| 7 | OS tools: files and shell | [OS agent](../os-agent-computer-tools-use.md#phases) | ~~C31, C33, and Landlock with the network on.~~ [Decided on 2026-11-28](../decisions/containment-and-flatpak.md#decided-on-2026-11-28-after-d15). Before it is built: a measurement of what hiding `/var/snap` breaks, of a real pnpm tree under merged binds, and of the git tool's second profile through `flatpak-spawn --host`. **Decided on 2026-12-05:** all three of its phases, native first; the first package measures what needs nothing installed, and the lead asks before each of the rest. See [step 7's page](step-7.md). |
| 8 | The search provider, D-Bus actions, quick ask | [GNOME phases 2 and 3](../gnome-desktop-integration.md#phases) | Nothing **Corrected on 2026-12-06:** eight things were asked and decided; most of the D-Bus actions were already built in step 4. See [step 8's page](step-8.md). |

## Gates before a release

**Noted on 2026-12-11:** [step 9](step-9.md) takes D12, step 8 in the Flatpak, the two tests and the version's entry from this list. Left as gates: the x86 Ubuntu and Fedora repeats, a 7.1 kernel for Landlock, and the old line's last release.

**Gone through on 2026-12-13, at the close of [step 9](step-9.md#wp-239-closing-step-9).** What is left needs another machine, the old line or the user, but for the "Checking" gate.

- The x86 Ubuntu and Fedora repeats of the sandbox measurements (D2, D3, D8), and Landlock's rule for Unix sockets on a 7.1 kernel. **Open:** they need other machines.
- The last release of the old line, which announces the upgrade and offers an export. **Open:** built on the old line.
- The checks each plan lists under "Checking" ([the schema's](../storage-schema.md#checking), [the protocol's](../engine-protocol.md#checking)). **Open, and not gone through in step 9:** the tests that hold them are steps 1 and 2's (`test_run_derived`, `test_run_store`, `test_engine_records` among them) and run in CI at every push; nobody has read the two lists against the tests item by item since.
- B14's second look at quick ask, once Warty's design is published (expected January 2027): not a gate unless the user makes it one.
- ~~D12.~~ **Done on 2026-12-13** ([WP-236](step-9.md#wp-236-the-flatpak-on-a-real-desktop-with-d12)); the answers are in [PM7](../decisions/process-model.md#pm7-the-daemons-life).
- ~~Step 8 in the Flatpak on a real desktop: desktop search and its switches, the provider started from the exported service file, the daemon's notices through the portal, Open With for a file from a folder the Flatpak cannot see, quick ask, its command and the portal's key.~~ **Done on 2026-12-13** (WP-236, rows 1 to 4, each a pass; GNOME's own switch for Tureen under Search is off to begin with in the Flatpak, which the page and the Preferences group now say, [WP-237](step-9.md#wp-237-what-the-flatpak-showed)).
- ~~The two tests that failed once each on the build machines.~~ **Done on 2026-12-12** ([WP-220](step-9.md#wp-220-the-two-tests-that-failed-once), `b79a821`).
- **Noted on 2026-12-13:** [step 10](step-10.md) is built before the release and takes nothing from this list; the release text is brought up to date with it at its close.
- **The version, its date and its metainfo entry. Open, the user's (2026-12-13):** the release will be **1.0.0**; no date is picked, since more features are to be built first; the code says 0.21.0 until then (`meson.build`, `src/main.py`, the metainfo's newest `<release>`). The text is drafted on [WP-238](step-9.md#wp-238-the-release-entry) and is to be brought up to date with what is built after step 9; the entry is then validated with `appstreamcli`. A database at schema version 33 is not opened by an earlier build.
- **The README's statement on how the code was written. Open, the user's:** drafted by the lead on 2026-12-13 ([WP-238](step-9.md#wp-238-the-release-entry)), with the parts only the user knows left in brackets; the user edits it and it is committed alone. Flathub's policy also forbids AI-written content in a Flathub manifest and an AI tool opening the submission: both the user's to keep.
- **The user's second try of [WP-237](step-9.md#wp-237-what-the-flatpak-showed)'s four fixes in the Flatpak** (the bundle of `311975d`): not a gate unless the user makes it one; each is held by tests.

## Decided on 2026-11-28

| | Question | Decided |
| --- | --- | --- |
| 1 | One package at a time, or independent packages in parallel? | **One at a time.** |
| 2 | Who commits? | **The lead session,** on `agentic-architecture`, one commit for each package, after its own checks pass. This replaces the earlier rule that the user commits. |
| 3 | Is the branch pushed? | **No.** Commits stay local; the user pushes. |
| 4 | An attribution line on commits? | **No.** How the code was written is disclosed in the README. |
| 5 | Where does the engine's code live? | **`src/engine/`** for the interface, events, runs and reader. `src/agent/` later, for the loop. |
| 6 | Are the old tables kept beside the new until stage 4? | **Yes.** |
| 7 | One timeline widget for all five types? | **No. The reader is shared by all five.** The widget is shared by chat, model-to-model conversation and, later, agent runs. Decision, image and comparison keep their layouts. |
| 8 | Which model does what? | **Mythos 5.2 orchestrates and reviews. Opus 5.5 subagents build and run the test suites.** |
| 9 | Four new tables have the names of tables the app uses today (`messages`, `drafts`, `title_search`, `message_search`), so they cannot sit beside them. Found while reading for WP-10. | **The old four are renamed out of the way now,** to `legacy_messages`, `legacy_drafts`, `legacy_title_search` and `legacy_message_search`, in WP-10's migration. They are kept, as the old tables are, until stage 4 drops them. The new tables have their final names and shape from the first day. `chats` keeps its name: `sessions` is new and does not collide. The prefix `legacy_` is the lead's choice. |

## Decided on 2026-11-30

Eight questions on step 2 were asked and answered: where the step ends, how a tool states its risk, which tools a chat may call, a tool that fetches a web page and its rules, where the policy is shown, and how a chat chooses its tools. They are in [a table on step 2's page](step-2.md#decided-on-2026-11-30).

## Decided on 2026-12-01

Eight questions on step 3 were asked and answered: how much the step holds, what `tureen chat` is underneath, what a command's own call needs, the activity record, a command with no runtime folder, keys without a keyring, a newer command meeting an older daemon, and approval with no terminal. They are in [a table on step 3's page](step-3.md#decided-on-2026-12-01).

## Decided on 2026-12-02

Twelve questions on step 4 were asked and answered: how the step is cut, the presets, what the loop has, a command with no terminal, where recipes live, which forms of recipe, how much of GNOME phase 1, where the activity list is shown, a run that waits with nobody attached, the loop's model, `tureen run`'s record, and who may answer a waiting run. They are in [a table on step 4's page](step-4.md#decided-on-2026-12-02).

## Decided on 2026-12-04

Eight questions on step 5 were asked and answered: how much the step holds, a call that needs approval, what a client's user may answer, the first answer in three seconds, proving a window, which tools are offered, HTTP with no keyring, and who may change a session's settings. They are in [a table on step 5's page](step-5.md#decided-on-2026-12-04).

## Decided on 2026-12-04, for step 6

Eight questions on step 6 were asked and answered the same day: how much the step holds, an outside tool's risk class, a tool the user has not seen, ending a stdio server, many tools, a call typed by hand, where a server's `PATH` comes from, and who answers a server's question. They are in [a table on step 6's page](step-6.md#decided-on-2026-12-04).

## Decided on 2026-12-05

Eight questions on step 7 were asked and answered: how much the step holds, whether a command in the sandbox is asked about, stopping an uncontained command, the three measurements, the git tool, a call typed by hand, a command's working folder, and stdio MCP servers. They are in [a table on step 7's page](step-7.md#decided-on-2026-12-05).

## Decided on 2026-12-06

Eight questions on step 8 were asked and answered: how much the step holds, what the search provider returns, how quick ask holds its exchange, quick ask's model, which process the provider is, quick ask's key, Open with, and the checks on a real desktop. They are in [a table on step 8's page](step-8.md#decided-on-2026-12-06).

## Decided on 2026-12-11

A review of steps 1 to 8 found step 8 untried in the Flatpak, small faults listed and not fixed, rows waiting for the user's word and three features in no step. The user decided there is a step 9 and what it holds; nine matters in all were asked and answered: how much the step holds, a recipe's success check, a failed check, what an import applies without asking, where Run Again and Edit are offered, how a replaced turn is shown, MCP roots, when the Flatpak is tried, and four rows of the earlier steps. They are in [a table on step 9's page](step-9.md#decided-on-2026-12-11).

## Decided on 2026-12-13

Step 9 was closed on the user's word without the release's version: the release will be 1.0.0, with no date yet, and more is built first. What is built first is a step 10. The user gave its first package as [a page of their own](../max-completion-tokens-prompt.md): a reply of reasoning alone that was cut off at its length must not end as an empty success, and the agent's output cap is worked out for each model, with a flat value only where nothing is known. What that page states as wanted is in [a table on step 10's page](step-10.md#decided-on-2026-12-13). Seven matters were then asked and answered the same day, in the table under it: a ceiling on the automatic cap, the same reply in the three other kinds that ask a chat model, a chat's turn, the context's share, the cutting into two packages, how Preferences shows automatic, and calls a model wrote as text.

The user then asked, in the session, for two host types, Anthropic and Google Gemini, "likely similar to what we did for OpenAI". Nine matters were asked and answered, in [a table of their own](step-10.md#decided-on-2026-12-13-for-the-host-types): Tureen's own transport and no library of either company; Gemini's Interactions API with nothing stored; a model's reasoning carried between turns by one mechanism, for both and for OpenAI; a key file and about $5 for each; prompt caching (on every host that takes it, as a package of its own), exact token counts, a PDF as input and web search by the host; cost left unknown as OpenAI's; a switch on an Anthropic host for its fallback when a request is declined; web search in chats and agent runs; and a PDF not offered where a host reads none. What was read of the two APIs, none of it measured, is on [the step's page](step-10.md#what-the-two-apis-give).

The user then asked whether agents had been made a tool, and whether adding one would give sub-agents, so that the New Agent matches Codex and its like. They had not: `generate_text` asks a model once, with no tools and no history, and nothing starts an agent's run but a person. Eight matters were asked and answered, in [a table of their own](step-10.md#decided-on-2026-12-13-for-sub-agents): sub-agents in the background, as Codex has them (the lead recommended a call that waits); a named sub-agent is a recipe; an agent's run as a tool for an outside client is later; a project's instructions file, a plan, commands that keep running and a time limit for a run are cut now; a sub-agent lives inside its parent's run, with sessions of their own written down as an option for later; a run waits for its sub-agents; the instructions file is read by a switch on each folder, asked once; and the tools are on for a New Agent. What the source has for it, and what Codex, goose and OpenHands do, is on [the step's page](step-10.md#sub-agents-and-what-else-an-agent-has-elsewhere).

## Decided on 2026-12-24, on how the tests are run

During step 14, after WP-324's builder had spent three times as long testing as writing. The lead put what took the time (every test file that touches a changed module, 52 files in 47 minutes; whole window files run four times, `test_agent_view` at twenty minutes a run) and three proposals, with their cost.

| Decided | In the user's words |
| --- | --- |
| **Less is run on the development machine, and CI is the wide net.** A builder runs its own new and changed tests, by name, and the lists kept by hand; the rest is listed as left to CI. A way to run tests by name is added to `tests/run.py`. | "I feel like we're spending way more time running tests than writing code. We do have the CI available to run tests, and it runs faster there." To the proposals: "Yes please do." |
| **CI runs in more parts.** | "Can we make the tests on the CI run in more parallel as well?" |
| **The wider run, three times, is kept for the end of a set of packages,** where the lead judges the set needs it, against a flaky window test landing. | "we can still run the more extensive 'three times' run, but perhaps at the end of a set of packages, if you feel it is necessary for the set of features that is built." |
| **The method is written into the development pages.** | "let's make sure we document this new methodology you just created, and this update, in our step development documentation." |

Built as `49bba3e` on `step-14` (no package): `TUREEN_TEST_NAMES`; the Flatpak's tests in five parts on each runner where they were two, and the core tests in three where they were one. [How the tests are run](#how-the-tests-are-run-since-2026-12-24) has the method. **The lead's own reading, told to the user:** the three runs of the wider run are made on CI, by running the last run again, since a runner is ten times as fast and is where a flaky test would show; the delay aid, which CI does not have, is run on whole files on the development machine.

## Decided on 2026-12-25, tests only where they can tell something

The user stopped step 15 after WP-339 "to optimize how we run tests" and asked whether the tests are all needed. What was found, from the sources, CI's logs and the 3,211 logs of local runs of steps 13 to 15:

- About 37 hours of local test runs; 219 of 263 files never failed in any of them.
- The rule of 2026-12-24 was right and was not followed: WP-339's and WP-340's briefs still listed files to run whole, and the lead ran 52 whole files before a commit.
- Of 41 CI runs on step 14's branch 16 were red: eight for a test out of date (a list or a sentence kept by hand), six for a test that failed on time, two for a real fault.

| Decided | In the user's words |
| --- | --- |
| **The rule is tightened and made explicit,** for the lead and for builders, and overrides any brief. WP-340's brief is rewritten by it. | "Yes, rewrite the brief and tighten the README rule. Be explicit with instructions so future orchestrator and builder agents are clear." |
| **The lead's local checks are the fixed list, once, after the builder has finished;** the three repeats and the delay aid are for new or changed window tests only; the three layout tests that cannot pass on Broadway are skipped there and run on CI. | "You can also implement steps 1 through 5 in 'What I'd do now'" |
| **CI:** ARM at the end of a set and before a merge; parts balanced by recorded time. **Tests:** low-value ones removed, lists worked out from the source, shared helpers for what fails on time, window tests in the setup the application has. | "and proceed with recommended changes from your first answer." |

Chosen by the lead in carrying it out, for the user to change: the `[arm]` mark in a commit's message as what asks for the ARM jobs; the thirty minutes after which a builder stops testing; the bar for adding a file to the fixed checks. **Done at the user's word (`01d7759`):** the unreleased migrations 17 to 47 are one step, 16 to 47, the user's own databases having all been opened at 47. A database at 17 to 46 is refused; the next version is 48.

## Still open in this plan

1. The packages themselves, their order and their "done" tests have not been gone through one by one. Steps 2 to 8 are not yet cut into packages; that follows the review of [Tureen's own calls](../engine-protocol.md#tureens-own-calls), written on 2026-11-28. **On 2026-11-30 step 2 was cut** ([its page](step-2.md)); its packages have not been gone through one by one either, and what it leaves open is [listed there](step-2.md#left-open). Steps 3 to 8 are still outlines. **On 2026-12-01 step 3 was cut** ([its page](step-3.md)), with what it leaves open [listed there](step-3.md#left-open). Steps 4 to 8 are still outlines. **On 2026-12-02 step 4 was cut** ([its page](step-4.md)), with what it leaves open [listed there](step-4.md#left-open). Steps 5 to 8 are still outlines. **On 2026-12-04 step 5 was cut** ([its page](step-5.md)), with what it leaves open [listed there](step-5.md#left-open). Steps 6 to 8 are still outlines. **On 2026-12-05 step 5 was built and closed,** WP-130 to WP-143 on branch `agentic-architecture-step-5-mcp-server` (PR #36), CI green at `fd244d0`.

   **On 2026-12-04 step 6 was cut** ([its page](step-6.md)), the same day as step 5. Steps 7 and 8 are still outlines.

   **On 2026-12-05 step 7 was cut** ([its page](step-7.md)). Step 8 is still an outline. **On 2026-12-06 step 7 was closed:** WP-170 to WP-192 built, the trial with one real model on its page, what is left in its [Left open](step-7.md#left-open).

   **On 2026-12-06 step 8 was cut** ([its page](step-8.md)). No step is an outline now; what follows step 8 is [the gates before a release](#gates-before-a-release).

   **On 2026-12-11 step 8 was closed:** WP-200 to WP-213 built, with WP-204a added; the user's reports of the two stops and the close are on its page, and what is left is in its [Left open](step-8.md#left-open) and in the gates below. Every step is built.

   **On 2026-12-11 a step 9 was added and cut** ([its page](step-9.md)), with what it leaves open [listed there](step-9.md#left-open).

   **On 2026-12-13 step 9 was closed:** WP-220 to WP-239 built, the Flatpak tried by the user on a real desktop (rows 1 to 7 a pass), and the suite run in CI as two jobs for each kind of runner. It was closed on the user's word without the version's change: the release will be 1.0.0, has no date yet, and more features are to be built before it. What is left is in its [Left open](step-9.md#left-open) and in [the gates before a release](#gates-before-a-release).

   **On 2026-12-13 a step 10 was begun** ([its page](step-10.md)): what is built before the release, one package at a time as the user describes each. Two are defined and final, [WP-240](step-10.md#wp-240-the-output-cap-worked-out-for-each-model) and [WP-241](step-10.md#wp-241-a-reply-cut-off-as-it-reasoned), and fourteen more are defined for the Anthropic and Gemini host types, [WP-242](step-10.md#wp-242-the-two-apis-measured) to [WP-255](step-10.md#wp-255-documentation), whose details wait on what WP-242 measures, and twelve for sub-agents and what else an agent has elsewhere, [WP-256](step-10.md#wp-256-the-loop-reads-the-log-by-owner) to [WP-267](step-10.md#wp-267-documentation-of-the-third-part). None is built; the step is not yet cut whole.
2. The wording of the README's statement on how the code was written. Decided on 2026-11-28: the lead drafts it after the user has read Flathub's policy, the user edits it, and it is committed as a small package of its own.
3. The stop after WP-30, and the calls of WP-53 to WP-55 being written at the start of each package, are my choices and were not asked.
