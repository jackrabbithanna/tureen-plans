# Step 2: tools, policy and the chat's loop

The packages of step 2 of the [build order](../architecture.md#build-order), in the detail a [lead session](lead-prompt.md) needs to build each one.

**Written on 2026-11-30.** The eight decisions below are the user's, from two rounds of questions that day. The cutting into packages, their order, their sizes and every line marked **proposed** are mine and have not been gone through one by one.

## What step 2 is

When it is done:

- Every tool call in Tureen goes through **one executor**, which checks it against **one policy**.
- Tureen has seven tools of its own, and a run of kind `tool` that calls one.
- A chat tab runs its model's tool calls for real, up to a limit, and asks on a small card when the policy says to ask.
- Preferences shows the policy and the rules that have been remembered.

It does not hold the agent loop, the Agents section, recipes or notifications. Those are step 4.

## What the source has today

Read on 2026-11-30 by a subagent and spot-checked by me; a builder checks again.

- **Nothing runs a tool.** A model's tool call in a chat ends the stretch with `Pending`, and the user types the result (`chat_run.py`, `ChatKind._answered`). This is the playground, and it stays.
- **The search before a chat turn is the app's, not the model's.** `ChatKind._search` writes it as a tool call marked `origin: engine`.
- **The policy's settings and tables exist and nothing reads them.** `settings_policy.py` declares the limits and the `approval.*` keys; schema 18 has `approval_rules`. Only `approval.wait_seconds` has a reader. No store method touches `approval_rules`.
- **The engine can already ask.** `engine/events.py` has the approval interrupt, the permission options and the risk; `engine/run.py` has `RunContext.interrupt`, `ask` and `asked`; the reader has the "waiting for approval" state of a call; expiry and `AUTH_REQUIRED` work. [Walk-through 7](../engine-protocol.md#7-an-agent-run-with-an-approval) passes with a scripted kind.
- **The timeline has the cards.** `widgets/timeline.py` has `ToolRow` and `InterruptRow`. The chat tab hides every `TOOL` row and shows an interrupt only for a failed search.
- **The request kinds `agent`, `recipe` and `tool` are declared** in `engine/records.py` and have no code behind them.
- **Preferences shows one row.** No policy descriptor has `shown=True`.

## Decided on 2026-11-30

| | Question | Decided |
| --- | --- | --- |
| 1 | Where step 2 ends. [Conductor's phase 1](../conductor.md#phases) holds the agent loop; the build order puts it in step 4. | **Tools, policy and the chat's loop.** The registry, one executor, the policy check with approvals and remembered rules, Tureen's tools, a run of kind `tool`, and the chat's loop with its card. The agent loop stays in step 4. |
| 2 | How a tool states its risk. | **One class for each call.** `search_collection`, `list_models` and `view_image` are `read`. `generate_text`, `decide` and `generate_image` are `read` on a local host and `paid` on a paid one. Conductor's `cost_class` goes away. |
| 3 | Which of Tureen's tools a chat's model may call. | **All of them.** The policy decides each call; a paid host asks. A role with no binding is an error the model reads, since the picker belongs to step 4. |
| 4 | Whether step 2 adds a tool that fetches a web page. | **Yes: `fetch_url`,** in the `network` class. |
| 5 | What `fetch_url` does with a private, local or link-local address. | **It asks, every time.** Such an address is never covered by a remembered rule or by an answer for the run. |
| 6 | What "always" means on a `fetch_url` card. | **This site, always.** The rule holds the site's host name. This needs a new kind of rule and schema version 20. |
| 7 | Where the window's side of the policy is built. | **In step 2.** A Preferences page: asking for each class, the limits, the chat's round limit, and the rules with a way to remove each. The global layer only. |
| 8 | How a chat tab chooses its tools. | **A switch for each tool** in the options panel, off by default, saved with the session. The playground stays below it, and both may be on in one chat. |

What follows from these, my reading:

- **Answer 3 widens B3.** [B3](../decisions/sections-names-and-tools.md#the-decision) said anything that costs money needs a run. A chat may now make a `paid` call when the user allows it on the card. `write` and `execute` are still refused in a chat, pointing to Agents. No tool of those classes exists before step 6.
- **Answer 5 is not the library's rule.** Whether the library's web import checks addresses the same way (the point WP-55 left) was not asked and is [still open](#left-open).
- **Answer 2 retires an older table.** Conductor's [guardrails](../conductor.md#guardrails) offered Never, Paid calls and Every call. The built keys ask for each class (`approval.read` and the rest), and those stand.

## How the pieces fit

```text
chat kind ─┐
tool kind ─┼─►  executor  ─►  policy check  ─►  allow / ask / refuse / limit
(agent,    ┘       │               ▲
 step 4)           │               └── settings, rules, the run's own answers
                   ▼
              the tool's run()  ─►  ToolResult  ─►  tool-call events, artifact
```

- **A kind never calls a tool's `run` itself.** It hands the executor a list of calls and gets results back, or is told the run must wait.
- **The policy check has no side effects.** It is given the facts and returns a verdict. The executor does the asking, the counting and the rule writing.
- **Asking ends the stretch.** The executor cannot block: a kind returns `Ask`, the run waits, and the kind is called again with the answer. So the executor must be able to pick a round up again from the run's log. This is the hard part of the step and is why asking has a package of its own.

## The packages

One at a time, in this order. Sizes are S, M and L, and are guesses.

| Package | What | Size |
| --- | --- | --- |
| [WP-60](#wp-60-tool-types-and-registry) | Tool types and registry | M |
| [WP-61](#wp-61-rule-store-and-its-calls) | Rule store and its calls; schema 20 | M |
| [WP-62](#wp-62-the-policy-check) | The policy check | M |
| [WP-63](#wp-63-the-executor-without-asking) | The executor, without asking | L |
| [WP-64](#wp-64-asking) | Asking | L |
| [WP-65](#wp-65-the-tool-run-kind-and-toolslist) | The `tool` run kind and `tools/list` | M |
| | **Stop and look** | |
| [WP-66](#wp-66-artifacts-and-handles) | Artifacts and handles | M |
| [WP-67](#wp-67-the-lookup-tools) | The lookup tools | M |
| [WP-68](#wp-68-the-model-tools) | The model tools | L |
| [WP-69](#wp-69-fetch_url) | `fetch_url` | M |
| [WP-70](#wp-70-the-chats-loop-headless) | The chat's loop, headless | L |
| [WP-71](#wp-71-the-chat-tab) | The chat tab | L |
| [WP-72](#wp-72-the-preferences-page) | The Preferences page | M |
| [WP-73](#wp-73-closing-step-2) | Closing step 2 | S |

**What depends on what.** WP-61 and WP-62 need only WP-60 and not each other. WP-63 needs all three. WP-67, WP-68 and WP-69 need WP-66 and not each other. WP-72 needs only WP-61 and WP-64, so it can be built any time after them. The rest follow in order.

**After WP-65, stop and look.** One test tool then runs end to end: asked for, checked, approved, run, stored, read back. The lead writes what that showed into this page before the real tools are written, as was done [after WP-30](README.md#what-the-first-type-showed).

Every package also meets the [agent brief](agent-brief.md)'s "done": the suite passes apart from the baseline's failures, `ruff` and `mypy` are clean, and nothing is left running.

---

### WP-60. Tool types and registry

**Builds.** A new headless package, `src/tools/`:

- `Tool`: `name`, `title` (translated), `description` (for the model, not translated), `input_schema`, `kind` (the artifact it makes), and two methods, `risk(args, ctx)` and `run(args, ctx, cancel)`.
- `ToolResult`, as in [Conductor](../conductor.md#tool-registry-srctoolsregistrypy).
- The five risk classes as constants: `read`, `write`, `execute`, `network`, `paid`.
- `ToolContext`: what a tool is handed. **Proposed:** the profile, the session and run ids, the run's resolved settings, the app's services, and a way to store an artifact.
- The registry: sources register tools; a consumer asks for a **tool set** by names and never gets the whole registry; definitions come out in OpenAI's shape (`wire_tools()`) and MCP's (`mcp_tools()`).
- Argument checking against `input_schema`, with the [small-model rule](../architecture.md#small-local-models): a lone value where the schema says `array` is wrapped into a list of one.

**Reads.** [Tools](../architecture.md#tools), [Small local models](../architecture.md#small-local-models), [Tool registry](../conductor.md#tool-registry-srctoolsregistrypy).

**Touches.** New `src/tools/__init__.py`, `types.py`, `registry.py`. `src/meson.build` (a new source list and install block). `HEADLESS` in `tests/test_architecture.py`. New `tests/test_tool_registry.py`.

**Reuses.** `tool_calling.py` (`parse_tools`, `valid_call`) for the checks it already does. `jsonschema`, which the engine already uses.

**Out of scope.** Any real tool. The policy. Handles in arguments (WP-66).

**Done on 2026-11-30** (`08c5790`). As built: `ToolContext` is as proposed; `risk()` returns the class alone; the repair of a lone value is in `src/tools/registry.py` (`check_arguments`), and `tool_calling.py` gained only `mismatch_words`, so the playground checks as before ([architecture](../architecture.md#small-local-models) names `tool_calling.py` for the repair; corrected here). `ToolSet.check_call` and `ToolRegistry.names(source)` were added for WP-63 and WP-65.

**Done when.** Tests cover registering, a duplicate name refused, a set by names, an unknown name, both shapes, and argument checks with the wrapping rule. A test tool of each class lives in the tests' folder for the next packages.

### WP-61. Rule store and its calls

**Builds.**

- **Schema version 20.** `approval_rules` is rebuilt, since SQLite cannot change a `CHECK`:
  - a kind `site`, with a new column `site`: a host name in lower case, matched whole, with no pattern (**proposed**);
  - the `tool` kind may have `host_id` and `model` both empty, for a tool that uses no model. Today both are required, so "always allow `search_collection`" could not be stored (**proposed**, found while reading for this page);
  - the unique index gains `site`.
- **Store methods** for the table: add, find the rules that match a call, list, remove, mark as used. A `deny` wins over an `allow`. A rule with an empty `profile` never matches the `mcp` profile ([S19](../storage-schema.md#approval_rules)).
- **Two calls.** `rules/list` (Read) and `rules/delete` (Window), with a notice when the rules change. No call adds a rule: a rule is made by an answer, by Preferences later, or by an import.

**Reads.** [`approval_rules`](../storage-schema.md#approval_rules), [SS7](../decisions/settings-storage.md#ss7-settings-the-agent-must-not-change), [Rules and lists are read live](../decisions/settings-storage.md#rules-and-lists-are-read-live), [Who may call what](../engine-protocol.md#who-may-call-what), [the calls proposed for step 2](../engine-protocol.md#proposed-on-2026-11-30-for-step-2).

**Touches.** `src/settings_store.py` (or a new `rule_store.py` if the builder finds the file too long; say which). `src/database.py` (`MIGRATIONS`). `src/engine/own.py`, `calls.py`, `client.py` (`MIRRORED`), a new engine part for the calls. `tests/test_checklist.py`, `tests/test_settings_store.py`, `tests/test_own_calls.py`.

**Reuses.** The settings store's `subscribe` and `SettingsChange` for the notice. The pattern of `engine/settings.py` for a call.

**Out of scope.** Anything that decides with the rules (WP-62). Rules for commands and for outside tools are stored and matched here, since the table has them, but nothing makes one before steps 6 and 7.

**Done on 2026-11-30** (`78ccd6e`). As built: a new `src/rule_store.py`, not `settings_store.py`; a `site` rule names its `tool` as well as its `site` (the lead's choice: an answer for one tool's fetches does not cover another network tool); a rule matches a call's host and model exactly; a rule added again with the other effect changes the row; `rules/delete` of an id not there answers `deleted: false`; the notice is `notifications/settings/changed` with `rules`. Details in [the schema](../storage-schema.md#approval_rules) and [the protocol](../engine-protocol.md#proposed-on-2026-11-30-for-step-2).

**Done when.** Store tests cover each kind, the `deny`, S19, removing a host removing its rules, and an upgrade from version 19 with rows in the table. Both calls pass in process and over the socket; a marked client and a client that is not a window are refused `rules/delete`.

### WP-62. The policy check

**Builds.** `src/tools/policy.py`: one function with no side effects. It is given the tool, its class for this call, the arguments, the profile, the run's resolved settings, the rules that match, the answers already given in this run, and the counts so far. It returns one of:

| Verdict | Carries |
| --- | --- |
| allow | Which rule or setting allowed it |
| ask | The risk, the options to offer, the words for the card |
| refuse | A reason the model reads |
| limit | Which limit, and how far over |

The order is [the order of the check](../decisions/settings-storage.md#the-order-of-the-check), as written: fixed refusals, allowed models, a `deny` rule, limits, whether to ask by class, an `allow` rule, then ask or refuse.

**The chat rule** is a fixed refusal: for a run of kind `chat`, a call in the `write` or `execute` class is refused with a pointer to Agents.

**A call that must always ask** (a private address, decision 5) is marked so by the tool, and the check then skips rules and the run's answers for it. **Proposed:** `risk()` may return the class with a flag, `always_ask`.

**Reads.** [Policy](../architecture.md#policy), [The layering rule](../decisions/settings-storage.md#the-layering-rule) whole, [Limits and approval](../settings-inventory.md#limits-and-approval), [The answers permitted](../engine-protocol.md#the-answers-permitted), [Trust](../mcp-client.md#trust) for what step 6 will ask of it.

**Touches.** New `src/tools/policy.py`. New `tests/test_tool_policy.py`.

**Reuses.** `settings_policy.py` (`ASKING`, `REMEMBERING`, the keys). `SettingsDatabase.is_allowed` and `is_paid` are called by the executor, not here; the check is given their answers.

**Out of scope.** Asking, counting, writing rules. Trust levels of outside servers: the function takes a place for one, unused.

**Done on 2026-11-30** (`845956e`). Settled and built:

- `risk()` returns the class, or `Risk(risk_class, always_ask, site)`.
- An always-ask call passes the fixed refusals, allowed models, a `deny` rule and the limits like any call, and is then asked whatever `approval.*` says, `never` included; no `allow` rule and no answer of the run lets it through; it is offered `allow_once` and `reject_once`.
- Whether anybody can be asked is a fact handed in (`can_ask`); with nobody, the verdict is a refusal.
- `once_per_run` is met by any allowing answer to a call of the same class in the run, from any tool, one given to an always-ask call included.
- "For this run" covers the same tool with the same host and model, and the same site. An earlier "always" covers later calls through the rule it wrote, read live.
- The limit on tool calls counts this call as one more: at 20, the 21st is over. The budget stops a call once more than the budget is spent, for a call of any class; an unknown spend does not stop one. `limits.max_turns` is not read here.
- A setting the run does not carry falls back to the built-in default for the profile. `approval.remember` is not read: it is the card's first choice.

**Done when.** One table test has a row for each step of the order, each class, each profile, each rule kind, `once_per_run` before and after an answer, the chat rule, and the always-ask mark. A test proves the function touches no store.

### WP-63. The executor, without asking

**Builds.** `src/tools/executor.py`: the one function every tool call goes through. For a list of calls from one model reply:

1. Check each call's name and arguments. A fault is a result the model reads.
2. Get each call's class from its tool, and the facts the check needs.
3. Run the policy check on each, in order.
4. Run the allowed ones, up to `limits.parallel_tool_calls` at once, each with a cancel.
5. Write `TOOL_CALL_START`, `_ARGS`, `_END` and `TOOL_CALL_RESULT` for each, and return the results in the order the calls were made.

A refusal is a result. A tool that raises gives an error result and does not end the run. A call over `limits.max_tool_calls` is not run. In this package, "ask" and "limit" are treated as refusals; WP-64 replaces that.

**Reads.** [Policy](../architecture.md#policy) ("One executor"), [Events Tureen emits](../engine-protocol.md#events-tureen-emits), [Rules for the daemon, as writer](../engine-protocol.md#rules-for-the-daemon-as-writer), [Threads, not asyncio](../architecture.md#threads-not-asyncio).

**Touches.** New `src/tools/executor.py`. Perhaps `src/engine/run.py`, if `RunContext` lacks something the executor needs; say what. New `tests/test_tool_executor.py`.

**Reuses.** `RunContext.tool_call`, `tool_result`, `on_cancel`, `check`, `stopping` (`engine/run.py`). `tests/engine_kind.py` (`ScriptedKind`) to drive it inside a real run. WP-60's test tools.

**Out of scope.** Asking (WP-64). Handles (WP-66). Any change to how chat works.

**Done on 2026-11-30** (`fafa13b`). Built as written, with these additions and choices:

- **The run's profile** was not recorded anywhere. The engine now writes it into the run's kept request record beside the settings (`profile`); a client that sends one is refused. A run kept before reads as `tab`. No schema change.
- **A call's host and model** are given by the tool with its risk (`Risk.host_id`, `Risk.model`), and the executor checks allowed models and matches rules with them.
- **Ids.** A call is written under a new id of the log's own, and the model's call is kept in the start's metadata under `call`, as the chat already writes its calls. Models reuse ids such as `call_0` every turn, and the chat's context is built across the session.
- **All calls of a reply are checked before any tool starts,** as the order asks. So a rule changed while a reply's calls run bites from the next reply, not within it.
- **The spend handed to the check** is what tools' results reported. A run's own model cost is added by the kind that knows it (WP-68, WP-70).
- **`risk()` runs on the kind's thread with no cancel.** WP-69's must be quick or bounded.
- **A tool that takes no notice of its cancel** is waited for 3 seconds after a stop and then left, with a line in the log.
- **What counts toward `limits.max_tool_calls`:** a model's call the policy let run, whatever it then gave. Refused and unfit calls do not count.
- For WP-70: a malformed call is in the log with an empty name or arguments that are not JSON; the chat's context builder must not replay it to a provider as it stands.

**Done when.** Engine tests, in process and over the socket, show: an allowed call, a refused one, a bad argument, an unknown tool, a tool that raises, a cancel during a call, the limit reached, three calls with two at a time, and results in call order. The reader folds each into a tool-call item with the right state.

### WP-64. Asking

**Builds.** The executor's other half.

- **Ask.** For a verdict of "ask", the executor writes the call, raises the approval interrupt with its options and risk, and tells the kind to return `Ask`. Calls in the same reply that need no answer run first.
- **Take the answer.** In the next stretch the executor reads the answers (`RunContext.asked`) and finishes the round:

  | Answer | Effect |
  | --- | --- |
  | Once | The call runs. |
  | For this run | The call runs, and later calls it covers are not asked. Kept in the run's log, read back from it, never in a table. |
  | Always | The call runs, and a rule is written: `added_by` `approval`, `added_ref` the run, `added_profile` the profile. |
  | No | A refusal the model reads, with the user's message if one was given. |
  | Never | A refusal, and a `deny` rule is written. |
  | Expired, or walked away | A refusal. |

- **Limit.** A verdict of "limit" raises `tureen:limit`: allow N more, or stop.
- **Nobody to ask.** Where the profile has no approver, "ask" is a refusal at once.
- **Who may answer.** A marked client's answer is refused, as it is today for any interrupt.
- **Option ids** (**proposed**): `allow_once`, `allow_run`, `allow_always`, `allow_site`, `reject_once`, `reject_always`. An always-ask call is offered `allow_once` and `reject_once` only.

**Reads.** [Approvals and questions](../engine-protocol.md#approvals-and-questions) whole, [Answering a waiting run](../engine-protocol.md#answering-a-waiting-run), [PM8](../decisions/process-model.md#pm8-the-approval-channel), [What the tables leave to the session](../storage-schema.md#what-the-tables-leave-to-the-session), [Walk-through 7](../engine-protocol.md#7-an-agent-run-with-an-approval) and [9](../engine-protocol.md#9-the-daemon-restarts-while-a-run-waits).

**Touches.** `src/tools/executor.py`. `src/engine/events.py` only if an option is missing. `tests/test_tool_executor.py`, `tests/walkthroughs.py`.

**Reuses.** `ev.interrupt`, `ev.permission_option`, `ev.approval_schema`, `RunContext.interrupt`, `ask`, `asked`. WP-61's store. `walkthroughs.approval()` and `restart_while_waiting()`.

**Out of scope.** Any card. The five minutes with no client attached and its notification ([PM7](../decisions/process-model.md#pm7-the-daemons-life)), which are step 4. The terminal's approver, step 3.

**Done on 2026-12-01** (`4c11286`). Built as written; the shapes are in [the protocol](../engine-protocol.md#proposed-on-2026-11-30-for-step-2). What was settled:

- **The facts of an asked call are kept in its interrupt** (tool, class, always-ask, site, host, model), so a later stretch and a restart read everything from the log.
- **An answer that does not allow is applied first,** whatever else is true of the round. A review found a "No" lost when an earlier call of the reply met the limit; the refused call could then run.
- **An allowed call is checked again when its answer arrives.** A `deny` rule, a model no longer allowed or a budget passed while it waited still stands. A call whose risk has changed since the card is asked again.
- **"Always" and "never" write a rule only for the call the card showed.** "Never" writes a `deny` of the shape "always" would have had: a `site` rule for a call that reaches a site, else a `tool` rule with its host and model. An "always" never undoes a `deny`; a later "never" replaces an `allow`.
- **A call asked about holds its place in the count,** so calls of its own reply cannot put it over the limit while it waits.
- **A limit's question** offers as many calls again, or for the budget what is over plus the budget again, or to finish. With nobody to ask, or a limit of no calls, the calls are refused at once and the round tells the kind to finish.
- **An approval's time to answer runs from when the stretch ends,** not from when the call was checked.
- **Several answers in one stretch are taken in call order,** refusals first: a "never" on one of two like calls refuses the other, whichever came first.
- **An allowing answer whose call then did not run** is still an answer of the run and meets `once_per_run` later.
- **The option "Never Allow"** has that name, not "Never", which Preferences will want for "never ask".
- **For WP-70.** The engine ends a stretch to ask or to leave calls to the user, never both, and the calls a stretch leaves to the user must have been started in it. So a round that mixes both runs Tureen's tools through the executor first, across as many stretches as its questions take, and writes the user's calls only then, in the stretch that ends `Pending`. A round with a question nobody answered says so (`Round.unanswered`): the chat ends its turn there.
- **For WP-71.** The reader's interrupt item carries the question's facts (`metadata`). A call waiting on a limit shows as ended with no result; only a call waiting on an approval has the `approval` state.

**Done when.** Walk-through 7 passes with the real executor in place of the script. Tests cover each answer, two calls asked in one reply, `once_per_run`, the limit raised and the limit refused, expiry, a restart while waiting, an answer from a marked client, and the rule rows that "always" and "never" write.

### WP-65. The `tool` run kind and `tools/list`

**Builds.**

- **A run kind `tool`:** one tool call as a run, under the caller's profile, through the executor. Its request is the declared `name` and `arguments`. It cannot be steered or paused. Its result is the tool's result: the events, and the artifact if there is one.
- **`tools/list`** (Read): Tureen's tools in MCP's shape, as [the protocol says](../engine-protocol.md#tureens-own-calls).

This is what step 3's `tureen tools call` and step 5's MCP server will use, and it is how every later tool in this step is proved with no model.

**Reads.** [Starting a run](../engine-protocol.md#starting-a-run), [The request, echoed](../engine-protocol.md#the-request-echoed), [the calls proposed for step 2](../engine-protocol.md#proposed-on-2026-11-30-for-step-2), [Approval](../tureen-cli.md#approval) for what the `cli` profile expects.

**Touches.** New `src/tool_run.py`. `src/runtime.py` (`APP_KINDS`). `src/engine/own.py`, `calls.py`, `client.py`. `tests/test_checklist.py` if it counts kinds. New `tests/test_tool_run.py`.

**Reuses.** `RunKind` (`engine/run.py`), the `tool` entry of `records.KINDS`, `decision_run.py` as the pattern of a small kind.

**Out of scope.** The command. Real tools.

**Done when.** A `tool` run of a test tool passes in process and over the socket and reads back as one tool-call item. With the `tab` profile a `network` test tool asks and runs when allowed; with the `cli` profile it is refused, there being nobody to ask. `tools/list` validates against MCP's tool shape.

**Done on 2026-12-01** (`db23189`). Built as written. What was settled:

- **Before the run starts,** an unknown tool or arguments that do not fit reject the run in translated words, and nothing is written.
- **A call that did not end `ok` fails the run** with the words of its result and one of seven fixed codes: `refused`, `nobody`, `rejected`, `unanswered`, `limit`, `invalid`, `error`. Step 3's command maps them to exit statuses. A limit fails a `tool` run too, since its one call did not run; a chat or an agent that reaches a limit completes, as the protocol says.
- **The result** is one record, on `RUN_FINISHED.result` and as the task's one artifact (a data part, no name until WP-66 gives handles).
- **`tool` sessions are listed nowhere,** and nothing deletes them yet. Step 3 or step 5 decides on a sweep.
- **`tools/list`** reads the registry on the context the engine was made with; `contextId` is taken and changes nothing until step 4.

### Stop and look

**Written on 2026-12-01, after WP-60 to WP-65.** One test tool goes end to end: registered, listed, called as a run, checked by the policy, asked about, answered, run, and read back, in process and over the socket, across a restart. 2351 tests; the three layout failures only.

**The walk.** [`tools/walk_tool.py`](tools/README.md#walk_toolpy-one-test-tool-end-to-end) runs the whole story with one test tool and prints each step; its page says how to run it.

**What the six packages showed.**

- **The design holds.** One executor, a pure check, rules in a store, asking by ending the stretch and reading everything back from the log. No package needed a redesign.
- **Asking was the hard part,** as expected. A fresh review of WP-64 found a person's "No" could be lost beside a limit, a question could expire before it was shown, and an "always" could undo a `deny`. All are fixed and tested. The later packages should keep the rule that came out of it: a refusal is applied first, and an allowing answer is checked again.
- **Each L package needed its fresh reviewer.** WP-63 and WP-64 each took a second build round on what the reviews found.
- **A run did not record its profile.** The engine now stamps it into the kept request record (WP-63).

**Corrections to the packages below.**

- **WP-66.** `Settled.result` is there only when the tool ran in this stretch; after a resume or a restart a kind has the log's copy, which drops parts with bytes and structured values over 16 KiB. The stored artifact must be the full result, and `ToolContext.store_artifact` is still None from the executor: WP-66 fills it. The `tool` run's artifact then gets its handle.
- **WP-67.** The registry is on each runtime's context and starts empty. The product's tools must be registered in `Runtime.start` before `Engine.start()` re-arms waiting runs, or a run that waited across a restart finds its tool unknown.
- **WP-68.** The count toward the cost budget is what tools report in `ToolResult.cost`; the cost of the model's own turns is added by WP-70. A tool's `risk()` names the host and model the call will use (`Risk.host_id`, `Risk.model`).
- **WP-69.** `risk()` has no cancel and runs before any tool starts: it must be quick and must not reach the network. The site is `Risk.site`; a redirect to another site is a new fact the tool must refuse or return, not follow.
- **WP-70.** The engine ends a stretch to ask or to leave calls to the user, never both: Tureen's tools go through the executor first, across as many stretches as their questions take, and the user's calls are written with `context.tool_call` only in the stretch that ends `Pending`. `resume` first in every later stretch; one asking `run_calls` a stretch; end the turn on `Round.unanswered`; complete with the limit named on `Round.limit`. The context builder must not replay a call that ended `invalid`.
- **WP-71.** The reader's interrupt item carries the question's facts in `metadata`. A call waiting on a limit shows as ended with no result.
- **WP-72.** Re-read the rules when hosts change: deleting a host removes its rules and sends no rules notice. Label the `never` setting so it cannot be read as the option "Never Allow".

**Decided by the user on 2026-12-01.**

- **The library's web import keeps its behaviour.** It does not ask about private addresses: the user types its address. Extraction and limits are shared; the fetch is not (corrected on 2026-12-01). "Left open" item 1 is closed.
- **A `site` rule names a tool and a site,** as built.
- **The `cli` profile's defaults are step 3's to decide.** Step 2 stays as built: `cli` is refused where the policy would ask.
- **WP-73's real requests** use the LM Studio server at 10.0.0.136 with whatever model is loaded there, a temporary HOME and no keys. No model is loaded for it; with none loaded the step is skipped and said so.

**Asked of the user on 2026-12-01 (now answered above; kept for the record).**

- **The `cli` profile.** [The command line's page](../tureen-cli.md#approval) says a terminal can be asked and that `cli` asks about nothing for the Tureen tools by default. As built, `cli` has nobody to ask and the `approval.*` defaults are the same for every profile, so a `network` call from `cli` is refused. That is what WP-65's own test asks for, and step 3 builds the terminal approver; but whether `cli` gets its own defaults is not decided anywhere in step 2.
- **The `site` rule** names a tool and a site. A rule for a site whatever the tool was not built.
- **A tool's name** is at most 64 characters, which may be tight for step 6's `server__tool`.

### WP-66. Artifacts and handles

**Builds.**

- A tool's result is stored as an artifact, and `ToolResult.artifact` is its handle: `text#1`, `image#2`, `decision#3`, `passages#4`. A handle is numbered within its session.
- Handles in arguments are replaced before a tool runs: `{{text#1}}` inside text, `{"ref": "image#2"}` as a value, and a path into an artifact (`{{decision#3.answers.age_fit.answer}}`).
- An unknown handle, or a path that leads nowhere, is an argument error the model reads.

**Reads.** [Artifacts and handles](../conductor.md#artifacts-and-handles), [`artifacts`](../storage-schema.md#artifacts), [Chat's exceptions](checklist-walk.md#chat-6-m-2-mx).

**Touches.** New `src/tools/handles.py`. `src/tools/executor.py`. Perhaps `src/artifact_store.py`, if a handle needs a column or a lookup; say what, and whether the schema changes. New `tests/test_tool_handles.py`.

**Reuses.** `artifact_store.py`, `artifact_ids.py`, `RunContext.artifact` and `read_artifact`.

**Out of scope.** A handle shown or typed in the window.

**Done when.** Tests cover each of the three forms, a handle from an earlier run of the same session, an unknown handle, and a bad path. The walk's exception on `{{handle}}` is closed in `checklist-walk.md`.

**Done on 2026-12-01** (`a4686c4`). What was settled:

- **Where the number is kept:** the store already keeps it. `artifacts.name` is the handle, the next of its kind in the session, under the unique index of schema 13. No schema change. Generated images share the sequence; uploads and attachments have no kind and no handle.
- **The order:** handles in text are replaced, then the schema is checked (with the repair), then `{"ref"}` values are replaced, since a tool's schema describes the ref as written. The risk and the policy see the call as the tool gets it. The log, the request and the approval keep the arguments as the model wrote them, and a later stretch replaces again.
- **A ref a tool receives** is `{ref, artifactId, url, mediaType, size}`; the tool reads the bytes with `ctx.read_artifact`.
- **Braces that hold no handle** are left as they are. A handle that parses and names nothing of the session is an argument error.
- **The executor stores nothing by itself.** A tool stores its own result; WP-67 and WP-68 store any result that may pass the log's bound or carries bytes.
- **A `tool` run's task artifact** points at the stored artifact and has its handle as its name.
- **The walk's exception:** the `{{handle}}` half is closed; the `structured` half waits for WP-68.

**To settle in the package.** Where a handle's number is kept. Conductor's page does not say. **Proposed:** it is counted from the session's artifacts of that kind in order, with no new column. The builder says if that does not hold.

### WP-67. The lookup tools

**Builds.** In `src/tools/tureen.py`, three tools of the `read` class:

- `search_collection`, over `KnowledgeService.retrieve`.
- `list_models`, over the model catalogue, limited to the allowed models.
- `view_image` (**proposed**, [its schema](../conductor.md#view_image)): gives the model an image artifact to look at. For a model that cannot see, an error result.

The search the app makes before a chat turn (`ChatKind._search`) and before a comparison goes through the same adapter, so there is one way to search. It stays an `origin: engine` call and is not checked by the policy: the user asked for it.

**Reads.** [Tool adapters](../conductor.md#tool-adapters), [`search_collection`](../conductor.md#search_collection), [`list_models`](../conductor.md#list_models), [`view_image`](../conductor.md#view_image), C5 in [Conductor's open questions](../conductor.md#open-questions).

**Touches.** New `src/tools/tureen.py`. `src/runtime.py` (the source registered). `src/chat_run.py`, `src/comparison.py` (the shared adapter). `po/` for the titles. New `tests/test_tureen_tools.py`.

**Reuses.** `knowledge_service.py` (`retrieve`), `knowledge.py` (`augmented_messages`), the catalogue calls of `engine/models.py`, `SettingsDatabase.allowed_models`.

**Out of scope.** The model tools. A chat calling any of these (WP-70).

**Done when.** Each passes as a `tool` run against the test fixtures. The chat and comparison tests of the search before a turn pass unchanged. Titles are translated in all 14 catalogues.

**Done on 2026-12-01** (`2380a7b`). Built as written. What was settled:

- **Schemas** are Conductor's, `view_image`'s as proposed (`{"image": {"ref": …}}`).
- **Nothing found** is an `ok` result with no hits and no artifact.
- **`list_models`** lists chat models when no kind is given, keeps only what `is_allowed` allows (profile, session and request lists), and with no allow-list rows says no models are allowed and asks no host. A model is named `{host, hostId, name}`.
- **The calling model** reaches a tool as `ToolContext.caller`, which the kind passes to the executor. A `tool` run has none, and `view_image` then returns the image.
- **For WP-70.** `view_image`'s image is only in `Settled.result.content`, never in the log: after a wait the chat reads it again from the artifact the result names.

### WP-68. The model tools

**Builds.** In `src/tools/tureen.py`, three tools that ask another model:

- `generate_text`, over `Provider.chat`. With `schema`, the reply is checked and returned as `structured`.
- `decide`, over `decision_run.prepare`.
- `generate_image`, over `image_run.prepare`.

Each resolves `role` or `model` to a host and model ([the four steps](../conductor.md#roles-and-allowed-models)), refuses a model that is not allowed, and reserves the model while it is in use. Its class is `paid` when `is_paid(host)` and `read` when not. **A role with no binding is an error result** in this step.

**Reads.** [Tool adapters](../conductor.md#tool-adapters), [Roles and allowed models](../conductor.md#roles-and-allowed-models), [`generate_text`](../conductor.md#generate_text), [`decide`](../conductor.md#decide), [`generate_image`](../conductor.md#generate_image), [`allowed_models`](../storage-schema.md#allowed_models), [`roles`](../storage-schema.md#roles), the two notes left for "the Conductor package" in [what the first type showed](README.md#what-the-first-type-showed) (`criteria`, and `compare`).

**Touches.** `src/tools/tureen.py`. Perhaps `decision_run.py` and `image_run.py`, where `prepare` assumes a tab. `po/`. `tests/test_tureen_tools.py`.

**Reuses.** `SettingsDatabase.resolve_role`, `is_allowed`, `is_paid`. `structured.validate_response`. `ModelUseRegistry.using`. `tests/provider_fixture.py`.

**Out of scope.** `compare` and `converse`. The picker for an unbound role. A cost budget beyond what `limits.cost_budget` already means to the check.

**Done when.** Each passes as a `tool` run against the fake hosts: by role, by model, with a model not allowed, with a role unbound, on a paid host (asks) and on a local one (does not). `generate_text` with a `schema` returns `structured`; the walk's exception on it is closed.

**Done on 2026-12-01** (`73d2771`). What was settled:

- **A tool's model call is flat in the log:** the call and its result, whose metadata names the host, the model, the tokens (`usage`) and the cost. No subagent events and no streaming of the inner text: a subagent's reply would be replayed as the chat's own turn.
- **What runs is what was checked.** `risk()` resolves the model from the stores alone; the policy checks it; the tool is handed that risk and never resolves again. A binding changed while an approval waits is asked again.
- **A named model that is not allowed** is the policy's refusal. A role with no binding the run may use is an error the model reads, pointing to `list_models`.
- **`model.host`** is a host id, else a name, else a short name. `ToolResult.host` is the id.
- **`generate_text` reports no cost,** since the chat path parses none: the cost budget does not see it. A paid host is still asked about by its class. Provider work, left open.
- **Results:** a non-object JSON reply is `{"value": …}`; `decide` stores `{"answers": …, "model"}`; several images give the first handle as the artifact and all in `structured.images`.
- **A host's failure** reaches a model as its kind, never its address, and at most 500 characters; the full error is in the daemon's log. A fresh review found an address could leak.
- **An answer that cannot be stored** keeps its cost and usage. A result that arrives after a stop is not logged; the engine closes the call as cancelled.
- **A structured result past 16 KiB** is not given to the model whole: the model reads the summary and the handle.
- **For WP-70.** Add `executor.spent_by(round)` to the stretch's figures before returning, also when the stretch ends to ask. `generate_image` returns handles and no image content.

**To settle in the package.** How a tool's model call appears in the log: as a subagent under the call, as the other kinds' engine-made calls do, or flat. The builder proposes and the lead decides before code.

### WP-69. `fetch_url`

**Builds.** `src/tools/web.py`: one tool of the `network` class ([its schema](../conductor.md#fetch_url), **proposed**).

- `http` and `https` only.
- **The address is checked, not the name.** The name is resolved, and a private, loopback, link-local or unspecified address marks the call always-ask. The fetch then connects to the address that was checked. Each redirect is checked the same way; a redirect to such an address stops and asks.
- "Always" writes a `site` rule for the host name. A rule covers that name only, and never an always-ask call.
- The result is the page's text, by the extraction the library already has, cut at a size limit with a note that it was cut.

**Reads.** Decisions 4 to 6 above, [`approval_rules`](../storage-schema.md#approval_rules), [`fetch_url`](../conductor.md#fetch_url).

**Touches.** New `src/tools/web.py`. `src/web_import.py`, where the fetch must take a checked address and report each redirect. `src/tools/policy.py` and `executor.py` only for the `site` rule and option. `po/`. New `tests/test_fetch_tool.py`.

**Reuses.** `web_import.fetch_url`, `extract_html`, `extract_download`, `normalize_url`.

**Out of scope.** A web search. The library's own import, which keeps its behaviour until [the open point](#left-open) is answered. Cookies, logins, JavaScript.

**Done when.** Tests against a server the test starts on the loopback address cover: a page fetched and cut at the limit; a private address asking even with a `site` rule and an answer for the run; a redirect to a private address; a `site` rule covering the next call and not another site; a timeout; a cancel. **No test sends a request off the machine.**

**Done on 2026-12-01** (`e73be0c`). What was settled, and where the build differs from the text above:

- **libsoup can do it.** A `Gio.NetworkAddress` subclass keeps the name as the server's identity (SNI, `Host`, the certificate) and hands back only the checked addresses; it is the session's `remote-connectable`. Proxies are switched off: a proxy would resolve the name itself. On a network where only a proxy reaches the web, the tool fails.
- **No lookup before the policy allows the call.** As first built, the name was resolved while the risk was worked out, so a refused call had already sent a lookup: a page could have a model leak data in a host name. Now `risk()` never reaches the network, and a tool may `confirm` a risk the policy allowed; the policy is then checked again. A name that turns out local is asked about a second time, saying so. Lookups are bounded by the limit on tool calls.
- **A redirect** is followed only within the site and never from https to http. Any other target is not followed: the result names it (not when it is local), and the model calls again, which is checked as any call is. This is how "stops and asks" was built.
- **A site** is the host name for the scheme's own port and `host:port` otherwise. IP literals are canonical; decimal, octal, hex and short numeric hosts are refused; a name with no dot is local.
- **Bounds:** 10 MiB of body after decompression, 2 MiB of HTML, 20,000 elements, 100 PDF pages, 30 s of extraction, 5 s to resolve, 5 redirects, 2000 characters of address. Measured first: 1 MiB of small tags took 9.6 s and 250 MiB to extract.
- **The result:** the model reads the text cut at `max_chars`; the whole text is the `text` artifact; `structured` is `{url, title, truncated, contentType}`.
- **The library's import** keeps its own fetch and checks no address, as the user decided. Extraction, address rules and limits are shared.

**To settle in the package.** Whether libsoup lets the fetch connect to a checked address while sending the right host name and checking the right certificate. If it cannot, the builder stops and says so; resolving twice is not an answer, since the second answer can differ.

### WP-70. The chat's loop, headless

**Builds.** In `chat_run.py`:

- The chat's request record carries **the names of the tools switched on**, beside the playground's definitions. `ChatKind.tools` returns both.
- A reply's calls are split. Calls of Tureen's tools go to the executor. Calls of playground tools wait for the user, as now.
- The model is asked again with the results, for at most **8 rounds** in a turn (a setting, [named below](#wp-70s-setting)). At the limit the turn ends with a note.
- A round that mixes both: Tureen's tools run first, then the stretch ends as `Pending` for the rest.
- A reply with reasoning and nothing else gets one retry. An empty reply with output tokens is an error ([small local models](../architecture.md#small-local-models)).
- `limits.max_tool_calls` counts in a chat as well.

**Reads.** [UI4](../decisions/sections-names-and-tools.md#ui4-tools-in-chat-tabs-b3) and the decision above it, [Walk-through 2](../engine-protocol.md#2-a-chat-turn-whose-tool-call-the-user-answers), [Other reasons to wait](../engine-protocol.md#other-reasons-to-wait), [Small local models](../architecture.md#small-local-models), [Chat's row of the walk](checklist-walk.md#chat-6-m-2-mx).

**Touches.** `src/chat_run.py`. `src/engine/records.py` (the chat's record). `src/settings_policy.py` (the new key). `po/`. `tests/test_chat_run.py`, `tests/walkthroughs.py`.

**Reuses.** The executor. `ChatCase` and its `call()`, `piece()` and `script` helpers. `tool_calling.inspect_calls` for the playground's half.

**Out of scope.** The window. The agent loop: this loop is the chat's own and is not the start of `src/agent/`.

**Done on 2026-12-01** (`cee05c9`). Built as written; [the protocol's page](../engine-protocol.md#10-a-chat-turn-whose-tool-call-tureen-runs) has walk-through 10 and what a chat with tools writes. What was settled:

- **The setting** is `limits.chat_tool_rounds`, default 8, 1 to 50, which a session may lower. **The record's field** is `toolNames`.
- **A turn that ends early** (the round limit, a limit nobody raised, a question nobody answered) completes with the last reply and a note a person reads.
- **What the model is sent again is decided from each call's result in the log,** not from the model's own call. A review found a call the executor had run replayed as "could not be read", with a page's text in a user-role message.
- **No call is ever sent without an answer.** A restart closes every unanswered call of the run, where it closed only the open stretch's; a review found a session could be left unable to send.
- **Notes for the model** (a call that could not be read, an image a tool showed) are joined to a neighbouring user message, so two user messages never stand side by side.
- **Small local models:** "empty" means no text at all, and a reply cut for length is not asked again.
- **A host that cannot call tools** is refused for Tureen's tools as for the playground's. There is no check by model, for either.
- **The cost of the chat model's own turns** is not known (no pricing for chat replies), so the budget counts tools only.
- **For WP-71.** Send the names with `send_params(..., tool_names=)`; read a session's with `tool_names_in(trees)`. Draw calls from call starts only, never from `manualCalls`. A reply of reasoning alone that was asked again shows as an empty completed reply before the real one. The window's own context estimate must count the switched-on tools.

<a id="wp-70s-setting"></a>**The setting's name.** `chat.toolRounds` was proposed on 2026-11-28. The keys as built are written `limits.max_tool_calls`. **Proposed now:** `limits.chat_tool_rounds`, default 8, for the `tab` profile, which a session may lower. The lead settles the name before the builder starts.

**Done when.** A walk-through like 2, with a tool the engine runs, passes and is added to the protocol's page. Tests cover: one round, three rounds, the limit, a mixed round, a refusal the model reads, an approval in the middle of a turn, a `write` test tool refused with the pointer to Agents, a restart while a call waits, and a stop during a call. The playground's tests pass unchanged.

### WP-71. The chat tab

**Builds.**

- **The switches.** The options panel lists Tureen's tools by title, each with a switch, off by default, saved with the session and the draft. The playground is below, under "Manual Tools". A model that cannot call tools greys the list, as it does the playground today.
- **The card.** A call is one collapsed line in the message flow: the tool's title, its state, and a result that opens. An approval puts its buttons on that line. `TOOL` rows are no longer hidden for Tureen's tools.
- **Results.** An image shows as an image, passages as a list, a fetched page as its title and address.

**Reads.** [UI4](../decisions/sections-names-and-tools.md#ui4-tools-in-chat-tabs-b3), [the card as proposed](../decisions/sections-names-and-tools.md#proposed-on-2026-11-30-tools-in-a-chat-tab), [UI](../conductor.md#ui) for the large card this is the small form of, the lessons in [what the first type showed](README.md#what-the-first-type-showed).

**Touches.** `src/widgets/chat_view.py`, `options_panel.py`, `timeline.py` (a compact form of `ToolRow` and `InterruptRow`, or `row_widgets`), `tool_view.py`. `po/` and `POTFILES.in`. `tests/test_chat_view.py`, `tests/test_tools.py`, `tests/test_timeline.py`.

**Reuses.** `ToolRow`, `InterruptRow`, `renderers=`, `row_widgets=` and `hide=` of the timeline. `tools/list` for the titles. The draft's settings for what is switched on.

**Out of scope.** Arguments edited before approval (not in the first version). A page of rules (WP-72). Notifications.

**Done when.** Tests click each switch and each button in a window, with no database behind it: allow once, for this chat run, always, no, and stop. Every way a run can end is tried with a call open: quit, close the tab, stop, fail, the daemon gone. A session saved with tools on opens with them on. All 14 catalogues have the strings.

**Done on 2026-12-01** (`4d5632d`). Built as written, with these settled:

- **The card shows the call's arguments while it asks,** cut for length, the whole behind an arrow. A review found a person would otherwise approve a fetch seeing only the site, not the path and query a model wrote.
- **Answers of one reply go together.** The engine wants every question of a stretch answered in one message, so a press records a choice, marked on its button and changeable, and the last one sends them all.
- **Buttons are live** only for the tab's newest run, while it waits, is followed and has its generation read. A lost connection's mark is cleared when the run is followed again.
- **Text from a model or a server** is plain, with control and direction marks replaced; an address is never a link.
- **Words:** "Manual Tools" for the playground, "N Tools" in the options' summary; states Done, Failed, Not run, Not answered, Refused, Cancelled, Stopped, Interrupted, Running, Waiting, Waiting for approval.
- **A reply of calls alone has no bubble,** nor has one of reasoning that was asked again; the turn's note stands after its last row.
- **A turn is not sent** while tools are switched on and the list could not be read.
- **Not done:** only the first image of `generate_image` is shown (the result names one `artifactUrl`); every unanswered call of a working run says Running, since the log does not say which have started; switches grey by host, not by model. Run Again and editing a turn are not in the view yet.
- **Found, older than this package, left:** a tab closed after its connection was lost does not stop its run; image views decode an image whole before reducing it, with no bound on pixels.

### WP-72. The Preferences page

**Builds.** A page, **proposed** name "Tools":

- **Asking:** a row for each class (`approval.read` to `approval.paid`), what is remembered by default, and how long an approval waits.
- **Limits:** tool calls in a run, calls at once, the chat's rounds.
- **Rules:** each remembered rule in words ("Always allow fetching from example.org"), when it was made and last used, and a button to remove it.

The global layer only. A value for one profile is not edited here yet.

**Reads.** [SS4](../decisions/settings-storage.md#ss4-described-as-data), [Seeing where a value comes from](../decisions/settings-storage.md#seeing-where-a-value-comes-from), [Limits and approval](../settings-inventory.md#limits-and-approval), [Rules that pile up](../settings-inventory.md#rules-that-pile-up), WP-42's note in [what the first type showed](README.md#what-the-first-type-showed).

**Touches.** `src/settings_policy.py` (`group`, `shown`, labels and help). `src/settings_descriptors.py` (a page and its groups). `src/preferences.py` (a row class for rules, as `COLUMN_ROWS` does for hosts). `po/`. `tests/test_preferences.py`.

**Reuses.** `SettingRow` (`widgets/setting_rows.py`). `rules/list` and `rules/delete`. The directory the notices keep in step.

**Out of scope.** Turns and cost budget, which have no reader before step 4 and stay unshown. A rule added by hand. Allowed models and roles, which are step 4's panel.

**Done when.** Tests change each row and see the stored value, remove a rule and see it gone, and see a rule appear when another client's answer makes one. No database is behind the window. All 14 catalogues have the strings.

**Done on 2026-12-01** (`487f2fb`). Built as written, except:

- **"What is remembered by default" is not shown.** Nothing reads `approval.remember`: a card makes no answer the default. It waits for a reader.
- **`never` is worded "Allow Without Asking"** (it means never ask), beside "Ask Once per Run" and "Ask Every Time", so it cannot be read as the answer "Never Allow".
- **`approval.read` is named "Reading",** not "Reading files": the read tools today search, list and view.
- **A rule says where it came from** when that was not a tab, and "For MCP clients only" for a rule of that profile. Words exist for command and outside-server rules, which nothing makes yet.
- **Not done:** the rules are not read again after the window attaches to a daemon again; nor are the settings rows.

### WP-73. Closing step 2

**Builds.**

- **The client imports less.** `engine.client` brings in `knowledge`, `providers` and `jsonschema` through `engine.calls` (218 ms, WP-58's note). Trim it and measure before and after.
- **The pages say what was built:** as-built notes in the protocol, Conductor, the storage schema and this page; the source map brought up to date.
- **One real request for each tool,** on a model that is already loaded. **Only with the user's go-ahead, asked at the time.** No model is loaded or installed for it.

**Reads.** WP-58's note in [what the first type showed](README.md#what-the-first-type-showed), the [agent brief](agent-brief.md) on models.

**Done when.** The import time is written down, before and after. The suite, `ruff` and `mypy` are clean. Every item in "Left open" below is either closed or still listed.

**Done on 2026-12-01** (`3d0e4ac`). The client's imports: 268.8 ms before, 129.6 ms after (median of 15 fresh interpreters, in the sandbox, warm cache; 319 modules before, 213 after), by moving the names the client shares to `src/engine/names.py` and importing `jsonschema` at the first check. What is left is mostly `gi` (through `feed`). The window's own start gains nothing: it imports the rest by other paths.

One real request for each tool, with the user's word, against LM Studio and its one loaded model, `google/gemma-4-e2b`, which stayed the only one loaded (`tools/real_tools.py`, output in `tools/real_tools.out` and `real_tools_view.out`):

| Tool | Result |
| --- | --- |
| `list_models` | Passed. No address or key in the listing. It says `vision: null` for a model whose details nobody had read yet. |
| `generate_text` | Passed, plain and with a schema. At 60 tokens it failed as "empty": the reasoning used the limit (Left open 14). |
| `decide` | Passed, run afterwards at the user's word with `elephant-1-decision`, which the server loaded for it: asked whether "Paris" is a city, it answered `yes` with probabilities, stored as `decision#1` (`tools/real_tools_decide.out`). With the chat model named it is refused by the server (Left open 13). |
| `view_image` | Passed: in a chat turn the model called it, was shown the image and said "Red". At 200 tokens its second reply was reasoning cut for length, which rightly was not asked again. |
| `fetch_url` | Passed against the script's own page on 127.0.0.1: asked with the local-address words and two options, allowed once, text stored. |
| A chat turn with tools on | Passed on the third phrasing: the call, the approval, the result, and a reply naming the page's word. The first two phrasings got no call. |
| `search_collection`, `generate_image` | Not run: each needs a model the server would have had to load. |

---

## Left open

**Gone through on 2026-12-13, for [WP-239](step-9.md#wp-239-closing-step-9).** The last column says where each row stands as step 9 closes: closed, kept (it stands as written, to be taken up when wanted or when the user says) or later.

| | What | Where it goes | At step 9's close |
| --- | --- | --- | --- |
| 1 | ~~Whether the library's web import checks addresses as `fetch_url` does.~~ **Closed on 2026-12-01:** the import keeps its behaviour. | Closed. | **Closed.** |
| 2 | A command of a later version meeting an earlier daemon (WP-57's note names step 2; it is a command's matter). | Step 3: [WP-81](step-3.md#wp-81-an-older-daemon). | **Closed.** |
| 3 | Compiled files in the Flatpak, for a fast `tureen mcp` start, and `attach` polling every 50 ms (WP-58's notes b and c). | Step 3 for the polling ([WP-81](step-3.md#wp-81-an-older-daemon)), step 5 for the files. **Cut on 2026-12-04:** the files are [WP-130](step-5.md#wp-130-the-bridge-and-the-start-time). | **Closed.** |
| 4 | `compare`, `converse` and collection management as tools. | Later, as [Conductor](../conductor.md#phases) has it. | **Later.** |
| 5 | ~~A small local model driving the real tools.~~ **Tried on 2026-12-01** (WP-73) with `google/gemma-4-e2b` on LM Studio: it called `fetch_url` and `view_image` with correct arguments and used the results, but only when told plainly to call the tool (two softer phrasings got no call), and its reasoning ate a 200-token limit. Not measured beyond that: one model, a handful of turns. | A measurement over several models, with the user's word, when Conductor's phase 1 needs it. | **Kept.** |
| 6 | The picker for a role with no binding, and the approval notification with no window open. | Step 4. **Cut on 2026-12-02:** [WP-105](step-4.md#wp-105-roles-allowed-models-and-guardrails) and [WP-109](step-4.md#wp-109-notifications). | **Closed.** |
| 8 | The cost of a chat model's reply: providers report tokens and no cost on the chat path, so `generate_text` reports none and the cost budget does not see it (WP-68). | Provider work; step 4, where the budget gets its reader. **Cut on 2026-12-02:** [WP-106](step-4.md#wp-106-cost-and-context). | **Closed.** |
| 7 | ~~The names and shapes marked **proposed**.~~ **Closed on 2026-12-01:** each was settled in its package's "Done on" note. | Closed. | **Closed.** |
| 9 | The `cli` profile's defaults: step 2 refuses where the policy would ask. Decided by the user on 2026-12-01 to settle in step 3. **Settled the same day:** the call the user typed is not asked about; a call a model chooses is asked on the terminal. | Step 3: [WP-82](step-3.md#wp-82-the-cli-profile-in-the-engine). | **Closed.** |
| 10 | `tool` sessions are never deleted, and are in no history list. | Step 3: [WP-88](step-3.md#wp-88-the-activity-record). | **Closed.** |
| 11 | A tool name is at most 64 characters, which a prefixed MCP tool name may pass. | Step 6. **Placed on 2026-12-04:** [WP-154](step-6.md#wp-154-outside-tools-in-the-registry) rewrites and cuts the name to fit, and keeps the real one. | **Closed.** |
| 12 | `fetch_url` uses no proxy, so it fails where only a proxy reaches the web. | When someone needs it. | **Kept.** |
| 13 | `decide` sends its request even when the named model is not one of the host's decision models; the host then refuses it (seen in WP-73: LM Studio's 400 named another model to use). A check before sending would say so sooner. | With the role picker, step 4. **Cut on 2026-12-02:** [WP-105](step-4.md#wp-105-roles-allowed-models-and-guardrails). | **Closed.** |
| 14 | `generate_text` whose reply was cut at `max_tokens` while reasoning says "gave an empty reply", not that it was cut (seen in WP-73 at 60 tokens). | A small fix, any time. **Placed on 2026-12-11:** [WP-221](step-9.md#wp-221-small-faults). **Built on 2026-12-12** (`e893d9a`). **Closed.** | **Closed.** |
| 15 | `generate_image` shows only its first image in a chat card: the result names one `artifactUrl`. | With the next change to the executor's results. | **Kept.** |
| 16 | Every unanswered call of a working run says Running: the log does not say which have started. | If it confuses; an event at a call's start would be a protocol change. | **Kept.** |
| 17 | Switches for tools grey by host, not by model; there is no check by model for the playground either. | With model capabilities work. | **Kept.** |
| 18 | `approval.remember` has no reader and no row. | When a card preselects an answer, if ever. **Proposed on 2026-12-02:** removed in [WP-105](step-4.md#wp-105-roles-allowed-models-and-guardrails). | **Closed.** |
| 19 | Older than step 2, found in WP-71: a tab closed after its connection was lost does not stop its run; image views decode an image whole, with no bound on pixels, and a tool's image may come from a host. | The first to the user to decide; the second a shared change to `decision_images.load`. **Placed on 2026-12-11:** the bound on pixels is [WP-221](step-9.md#wp-221-small-faults), **built on 2026-12-12 (`c0e7b03`)**: `image_files.texture` is the one decoding, bounded at 64 million pixels; the closed tab stays open ([step 9, row 9](step-9.md#left-open)). | **Closed**, the bound; kept, the closed tab. |
| 20 | Rules and settings rows in Preferences are not read again after the window attaches to a daemon again. | With the next Preferences work. **Placed on 2026-12-11:** [WP-229](step-9.md#wp-229-export-and-import-in-the-window-and-the-command). **Built on 2026-12-12 (`5856e92`):** once attached again the directory tells of the settings, rules, roles, servers and folders. | **Closed.** |
| 21 | Run Again and editing a turn are not in the chat view; `regenerate_params` and `edit_params` keep `toolNames` for when they are. | Their own package. **Decided on 2026-12-11:** in chats only, a replaced turn hidden with a way to see it; [WP-225](step-9.md#wp-225-replaced-turns-in-the-chat-and-the-export), [WP-226](step-9.md#wp-226-run-again-and-edit). **Built on 2026-12-12** (`52a1bc6`, `9e54c81`). | **Closed.** |

## Related

- [Development plan](README.md), [agent brief](agent-brief.md), [lead prompt](lead-prompt.md), [source map](source-map.md).
- [Architecture](../architecture.md), [Conductor](../conductor.md), [engine protocol](../engine-protocol.md), [storage schema](../storage-schema.md).
- [Settings storage](../decisions/settings-storage.md), [sections, names and where tools run](../decisions/sections-names-and-tools.md).
