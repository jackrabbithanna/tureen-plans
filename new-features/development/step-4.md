# Step 4: the agent loop, the Agents section and recipes

The packages of step 4 of the [build order](../architecture.md#build-order), in the detail a [lead session](lead-prompt.md) needs to build each one.

**Written on 2026-12-02.** The twelve decisions below are the user's, from three rounds of questions that day. The cutting into packages, their order, their sizes and every line marked **proposed** are mine and have not been gone through one by one.

## What step 4 is

When it is done:

- A model can work on a task over many rounds: it calls Tureen's tools, reads the results and carries on until it answers, is stopped or reaches a limit.
- The window has a fourth section, **Agents**, where such a run is started, watched, steered, paused and answered.
- A run that waits for a person says so with a notification, and the window can answer a command's run.
- `tureen run` does the same from a terminal or a script.
- A finished run can be saved as a **recipe**, and a recipe can be run again with other values, from the window or with `tureen recipe`.
- The window shows what commands did, in an Activity window.

It does not hold `tureen mcp` (step 5), tools from outside servers (step 6), or tools that touch files and run commands (step 7). No tool of the `write` or `execute` class exists until then.

## What the source has today

Read on 2026-12-02 by a subagent and spot-checked by me; a builder checks again.

- **There is no agent or recipe kind.** `engine/records.py` declares both request kinds (`agent`: `tools`, `folder`, `environment`; `recipe`: `recipe`, `variables`). `runtime.APP_KINDS` has neither, and there is no `src/agent/`.
- **The executor serves any kind.** `Executor.run_calls` and `resume`, the policy, the option ids and the limit's question are not the chat's. The chat's loop (`chat_run.ChatKind`) is the chat's own and is not the start of the agent's.
- **No run can have the `agent` profile.** `APPROVERS['agent']` is true and the settings tables take `agent`, but a run's profile is its sender's, and no client kind maps to `agent` (`engine/names.py`).
- **Three settings have no reader:** `limits.max_turns`, `approval.remember`, and `limits.cost_budget` has a reader in the policy and no row in Preferences. A model's own replies report no cost, so the budget counts tools only.
- **A tool's switch is not applied by the executor.** `policy.Call.switched_off` exists and nothing sets it; the only switch in use is a chat turn's own list of tool names.
- **The engine has the seams.** A kind may be `steerable` and `pausable`; `RunContext` has `step`, `subagent`, `steering`, `safe_point` and `interrupt`; `engine/events.py` builds the step and activity events. A kind keeps nothing between stretches: it is called again with the log and the answers.
- **The recipe layer exists in the settings store and nothing uses it:** `check_recipe`, and the `recipe` layer of `resolve_all` and `resolve_role`.
- **The window has three sections** (`widgets/workspace_section.py`) and Knowledge. The timeline (`widgets/timeline.py`) was written for agent runs too, and has rows for a step, a subagent, an interrupt and a note. The history has no category for agents.
- **No call lists or writes a role or an allowed model.** Roles are writer, judge, illustrator and researcher.
- **No notification is sent anywhere.** `daemon.finished_alone` is an empty seam. A run that waits does not keep the daemon alive.
- **Any unmarked client may answer any waiting run.**
- **The schema is at version 20** (21 since WP-100, 2026-12-02). There is no table for recipes.

## Decided on 2026-12-02

| | Question | Decided |
| --- | --- | --- |
| 1 | How step 4 is cut: the loop, the section, approvals, notifications, `tureen run`, the activity list and recipes. | **One step, recipes included.** |
| 2 | What the section offers. [B1](../decisions/sections-names-and-tools.md#the-decision) gives it two presets, and the Agent preset's tools arrive in step 7. | **Conductor only, for now.** One session kind and one run kind, `agent`. The preset mechanism is built (a tool set and a system prompt, recorded for each session); "New Agent" is added in step 7. |
| 3 | What the loop has beyond calling tools in rounds. | **All four:** stopping a stuck loop, steering, pause, and summarising a long run. Summarising is a package of its own; a run that still does not fit stops and says so. |
| 4 | A command with no terminal that needs an approval. Step 3 refuses at once. | **Ask only when the command says so.** Refusing at once stays the default, so a cron job never hangs. An option (**proposed** name `--ask-window`) makes the run wait for the window or a notification, for `approval.wait_seconds`; then it is refused. **Built (as built in step 4, 2026-12-04):** the name `--ask-window` (WP-108, WP-111, WP-116). |
| 5 | Where recipes live. | **In the database:** a `recipes` table, each recipe one JSON document with a format version, read and written through the daemon. Export and import move them as JSON files, and `tureen recipe run` also takes a file's path. |
| 6 | Which forms of [B4](../conductor.md#two-kinds-of-recipe)'s one format are built. | **Fixed steps, and a prompt.** A recipe is fixed steps replayed with no model, or a prompt with variables that starts an agent run under the recipe's limits, tools and roles. The mixed form waits. Variables are typed, and a recipe is checked when loaded. |
| 7 | How much of [GNOME phase 1](../gnome-desktop-integration.md#phases) goes in. | **All of it:** notifications, desktop actions and session links. |
| 8 | Where the window shows the activity list. | **Its own window, from the main menu.** A row opens the session read-only, with Keep in history and Delete. A command's run that waits shows its card there. |
| 9 | A run that waits for an answer with nobody attached. Today the daemon exits and nothing ends the wait. | **The daemon stays, notifies, and closes the question as unanswered** at `approval.wait_seconds` (five minutes), as [PM7](../decisions/process-model.md#pm7-the-daemons-life) proposed. With no notification service it is closed at once. |
| 10 | Which model runs the loop when none is named. | **A fifth built-in role, `orchestrator`.** |
| 11 | Whether `tureen run` keeps its run in the history. | **The activity record, like every command.** `--save` puts it in the Agents history. `--no-log` is refused for `run` and `recipe run`, so a run can always be looked at. |
| 12 | Who may answer a waiting run. | **A window, or the connection that started the run.** Any other command or outside client is refused. Proving that a client is the window is step 5's. |

Decided earlier and kept:

- **No "approve with edits"** in the first version ([the answers permitted](../engine-protocol.md#the-answers-permitted)). The card shows the arguments and does not let them be changed.
- **No Approve button on a notification;** it offers Open ([notifications](../gnome-desktop-integration.md#1-notifications)).
- **No scheduler in Tureen** (B5). Cron and systemd timers are documented for `tureen run` and `tureen recipe run`.
- **`compare` and `converse` tools are later** ([Conductor's phases](../conductor.md#phases)).

What follows from these, my reading:

- **Answer 2 settles the session kind.** [conductor.md](../conductor.md#storage) left open whether agent runs share a `conductor` kind. There is one kind, `agent`, in storage; "Conductor" is a preset's name, shown to the user and recorded with the session, as [UI1](../decisions/sections-names-and-tools.md#ui1-what-can-wait-and-what-must-not-be-assumed) asks.
- **A recipe's run lives in an `agent` session.** One section and one history, as B1 has it. A run of kind `recipe` is told from one of kind `agent` by its run, not by its session. Not asked.
- **A window's agent run has the `agent` profile; a command's has `cli`.** The daemon sets it from the run's kind and the sender's kind; a client cannot claim it. This is the only way the `agent` rows of the settings tables get a reader before step 7. Not asked, and **proposed**. **Built (as built in step 4, 2026-12-04):** the daemon sets it, but for any sender of profile `tab` (a window, and the `notification` and `search` client kinds), not a window alone (WP-100).
- **Answer 4 keeps step 3's promise to scripts** and sets aside the earlier plan's "the daemon asks every attached client" ([Policy](../architecture.md#policy), C40) for a command's run. The text is kept as the record.
- **Answer 9 makes the daemon's life depend on an open question.** As built, only a working run and an attached client keep it. A waiting run now does, until its expiry and no longer.
- **Answer 12 narrows a call, it does not prove anything.** A client still says itself that it is a window.
- **"What to do with nobody there" cannot be "allow".** goose lets a recipe say refuse, fail or allow. A recipe is a layer that [may only tighten](../decisions/settings-storage.md#what-a-layer-may-do), so a recipe here may say refuse or fail. Not asked.

## How the pieces fit

```text
Agents tab ──┐                         ┌─► AgentKind ─► agent/loop ──► orchestrator model
tureen run ──┼─► SendMessage (agent) ──┤                    │
             │                         │                    ▼
recipe form ─┼─► SendMessage (recipe) ─┴─► RecipeKind ─► executor ─► policy ─► tools
tureen recipe┘        prompt form: the same loop, under the recipe's layer
                      steps form: the saved calls, in order, no model

a call that asks ─► interrupt ─► the tab's card, the Activity window's card, or the terminal
                         │
                         └─► nobody in view ─► notification (Open) ─► expiry ─► unanswered
```

The loop is a third user of the executor, beside the chat kind and the `tool` kind. Nothing of the policy is the loop's own.

## The packages

One at a time, in this order. Sizes are S, M and L, and are guesses.

| Package | What | Size |
| --- | --- | --- |
| [WP-100](#wp-100-the-loop) | The loop | L |
| [WP-101](#wp-101-stuck-loops-steering-and-pause) | Stuck loops, steering and pause | M |
| [WP-102](#wp-102-the-session-and-its-tool-set) | The session and its tool set | M |
| [WP-103](#wp-103-the-agents-section-and-its-tab) | The Agents section and its tab | L |
| [WP-104](#wp-104-the-large-card) | The large card | M |
| | **Stop and look** | |
| [WP-105](#wp-105-roles-allowed-models-and-guardrails) | Roles, allowed models and guardrails | L |
| [WP-106](#wp-106-cost-and-context) | Cost and context | M |
| [WP-107](#wp-107-summarising) | Summarising | L |
| [WP-108](#wp-108-who-answers-and-waiting-alone) | Who answers, and waiting alone | M |
| [WP-109](#wp-109-notifications) | Notifications | M |
| [WP-110](#wp-110-desktop-actions-and-session-links) | Desktop actions and session links | M |
| [WP-111](#wp-111-tureen-run) | `tureen run` | M |
| [WP-112](#wp-112-the-activity-window) | The Activity window | M |
| | **Stop and look again** | |
| [WP-113](#wp-113-recipes-the-format-and-the-store) | Recipes: the format and the store | L |
| [WP-114](#wp-114-the-recipe-player) | The recipe player | L |
| [WP-115](#wp-115-recipes-in-the-window) | Recipes in the window | L |
| [WP-116](#wp-116-tureen-recipe) | `tureen recipe` | M |
| [WP-117](#wp-117-decides-criteria) | `decide`'s criteria | S |
| [WP-118](#wp-118-closing-step-4) | Closing step 4 | S |

**What depends on what.** WP-101 and WP-102 need only WP-100. WP-103 needs all three. WP-105, WP-106 and WP-107 need WP-104 and not each other. WP-109 needs WP-108. WP-111 needs WP-108. WP-112 needs WP-108 and WP-104. WP-113 needs only WP-102. WP-116 needs WP-114 and WP-111. WP-117 needs nothing of step 4.

Every package also meets the [agent brief](agent-brief.md)'s "done": the suite passes apart from the baseline's failures, `ruff` and `mypy` are clean, and nothing is left running.

**How a run is tested.** With a scripted host: `tests/test_chat_run.py` patches the provider's `chat` with a script of chunks (`piece`, `call`, `done`, `broken`), and `tests/tool_kit.py` has a tool of each risk class. **No package loads or asks a real model** until WP-118, and that one only with the user's go-ahead. No test starts a daemon on the user's data.

---

### WP-100. The loop

**Builds.**

- **A new package, `src/agent/`,** headless, with `loop.py` and an `AgentKind` added to `runtime.APP_KINDS`.
- **One stretch of the loop,** as [conductor.md's seven steps](../conductor.md#agent-loop-srcagentlooppy) have it: build the messages from the log; ask the orchestrator with the session's tools; check the calls; run the round through the executor; repeat. It ends with `Finish` when a reply has no calls, `Ask` when the executor or a limit asks, `Fail` when a request fails twice running.
- **Nothing kept in memory between stretches.** The messages are rebuilt from the log each time, an approval's answer among them.
- **Turns.** `limits.max_turns` gets its reader: one turn is one request to the orchestrator. Reaching it is the limit's question the executor already asks for tool calls (`limit_raise`, `limit_finish`), not an ending.
- **A step for each turn:** `STEP_STARTED` and `STEP_FINISHED` around the request and its round of calls.
- **Small-model rules,** as the chat's loop has them: a reply with neither text nor calls gets one nudge; a reasoning-only reply is asked again once.
- **The profile.** **Proposed:** a run of kind `agent` or `recipe` from a `window` client is given the profile `agent` by the daemon; from a `command` client it stays `cli`. **Built (as built in step 4, 2026-12-04):** as WP-100's note says, for any sender of profile `tab`.
- **The role `orchestrator`** (decision 10), a fifth built-in role of the chat kind. The request names a host and model, or the role is resolved.
- **The system prompt.** A fixed part Tureen writes (the tool rules, the roles bound, the allowed models, the handle syntax) and an editable part, the setting `agent.system_prompt`, with a shipped default. The fixed part cannot be edited (C1).

**Reads.** [Agent loop](../conductor.md#agent-loop-srcagentlooppy), [Roles and allowed models](../conductor.md#roles-and-allowed-models), [Guardrails](../conductor.md#guardrails), [Small local models](../architecture.md#small-local-models), [Starting a run](../engine-protocol.md#starting-a-run), [walk-through 7](../engine-protocol.md#7-an-agent-run-with-an-approval) and [9](../engine-protocol.md#9-the-daemon-restarts-while-a-run-waits), [Other reasons to wait](../engine-protocol.md#other-reasons-to-wait), [AE1](../decisions/agent-engine-build-or-reuse.md#ae1-what-native-means-writing), [WP-70 as built](step-2.md#wp-70-the-chats-loop-headless), [WP-64 as built](step-2.md#wp-64-asking).

**Touches.** New `src/agent/` (with its own source list and install block in `src/meson.build`). `src/runtime.py`, `src/engine/engine.py` (the profile), `src/engine/records.py`, `src/settings_store.py` and `src/settings_policy.py` (the role, the prompt's setting). `tests/test_architecture.py` (`HEADLESS`). `po/`. New `tests/test_agent_loop.py`.

**Reuses.** `Executor.run_calls`, `resume`, `Round`; `ToolRegistry.tool_set` and `wire_tools`; `chat_run.agui_tools` and its way of counting rounds from the log; `tools/target.py` for the role; `RunContext.step` and `interrupt`; `tests/engine_kind.py`, `tests/walkthroughs.py` (walks 7 and 9), `LoopCase` and `tool_kit.py`.

**Out of scope.** Stuck loops, steering and pause (WP-101). A session's own tool set (WP-102): until then the run is offered every Tureen tool. Any widget. Cost of the orchestrator's replies (WP-106). Summarising (WP-107).

**Done when.** With a scripted host, a test for each: a run that calls two tools and answers; a refused call the model reads and recovers from; a malformed call that counts as a turn; the turn limit raised, and finished; a stop during a request and during a tool; a request failing twice; an approval answered after the engine is restarted (walk 9 with the real kind). A test shows a window's run has the `agent` profile and a command's has `cli`.

**Done on 2026-12-02** (`674f447`). As built, and where it differs from the above:

- **The role needed a migration:** built-in roles are rows, so `orchestrator` is added by schema version 21. WP-113's table is then version 22.
- **A turn is one request, to the letter:** a retry after a failed request, the re-ask after a reply of reasoning alone, and the nudge are each a turn with its own step, checked against `limits.max_turns` first. What the next request is to do is read from the log, so it holds across the limit's question and a restart.
- **A reply that failed is kept in the log and never sent back to the model** (the review's first finding: a half reply would have been continued as a prefill).
- **Shared with the chat:** the asking of a host and the ending of a round are functions in `chat_run.py` both kinds use; no new module.
- **The profile `agent`** is given to any sender of profile `tab` (a window, and the `notification` and `search` client kinds), not to a window alone.
- **Left:** every failed request is asked again once whatever its cause (a 401 too). The role's model is resolved again at each stretch and is not recorded in the run. The prompt lists the profile's allowed models only, while the executor also enforces a session's and a request's narrower lists: no one function gives the merged list (WP-105). An approval nobody answered ends the run, as it ends a chat turn. The prompt's setting holds prose and is carried in every run's resolved settings.

**To settle in the package.** Whether moving what the chat's loop and this one share (asking the host, reading a reply's calls) into one module is worth it now; the brief's rule is that nothing is left twice. The default prompt's words.

---

### WP-101. Stuck loops, steering and pause

**Builds.**

- **Stuck loops,** the four rules conductor.md takes from OpenHands, read from the log: the same call and result four times running; the same call and error more than three times, with one warning to the model at the third; three replies in a row with no call and no message from the user; two calls alternating six times.
- **Its ending. Proposed:** the run finishes as a limit that was not raised does, completed, with `stuck` and the rule named in its metadata, and words the timeline shows. It is not a failure of a host. **Built (as built in step 4, 2026-12-04):** as proposed, with the rules named `repeated_call`, `repeated_error`, `monologue` and `alternating` (WP-101).
- **Steering.** `AgentKind.steerable` is true. A message sent to a working run is stored as a user's message and read at the next safe point: after the current round's results, before the next request.
- **Pause.** `pausable` is true: `runs/pause` stops the run at the end of its current step with a `tureen:paused` interrupt, and an answer carries it on.

**Reads.** The "Extra rules" of [Agent loop](../conductor.md#agent-loop-srcagentlooppy), [Sending to a working run](../engine-protocol.md#sending-to-a-working-run), [Pausing a run](../engine-protocol.md#pausing-a-run), [Lessons from other projects](../os-agent-computer-tools-use.md#lessons-from-other-projects), [AE1](../decisions/agent-engine-build-or-reuse.md#ae1-what-native-means-writing).

**Touches.** `src/agent/`. `po/`. `tests/test_agent_loop.py`, or a second file.

**Reuses.** `RunContext.steering` and `safe_point`; the engine's `_steer` and `pause`.

**Out of scope.** Tau's two queues (a message for now and one for after the run). The widgets.

**Done when.** A test for each of the four rules, and one that a run just under each is not stopped. A steered run's next request holds the message. A paused run resumes where it was, across a restart.

**Done on 2026-12-03** (`bb35b14`). As built:

- **A move** is a reply of the model that did not fail, or a call with its result; the rules read the last 20 moves since the last message from the user. A call is its tool and arguments, a result its content; an error is any ending but `ok`. A failed request is no move and breaks no run of them.
- **The rules:** the last four calls one call with one result (`repeated_call`); the same with an error (`repeated_error`), warned once at the third; the last three moves replies that called nothing (`monologue`); the last six calls A, B, A, B, A, B (`alternating`: OpenHands' six steps, not twelve calls).
- **The third rule can fire only on a mix** of reasoning-only and empty replies, since two of either running already fail the run (WP-100).
- **A steering message resets all four rules,** and one that comes while the answer is said gets another turn.
- **Left:** a steer in the instant between the kind's last look and the engine's closing of the stretch is dropped from the log (it stays in the task's history), as for the conversation; a pause asked during a round that ends in a question is dropped, the run waiting on the question anyway. Both need the engine changed.

**To settle.** Whether a steering message counts as "a message from the user" for the third rule (it should). The warning's words.

---

### WP-102. The session and its tool set

**Builds.**

- **The session kind `agent`,** listed by `sessions/list`, searchable, exported by `sessions/export`.
- **What a session records. Proposed:** its preset (`conductor`), its tool set (the names switched on) and its system prompt, as the session's own settings. A tab can drift from its preset; what is recorded is what was used. **Built (as built in step 4, 2026-12-04):** the session's settings' `request` holds `preset`, `tools`, `system` and `thinking`, and each run fixes what it uses in its own record (WP-102).
- **`tools/list` by `contextId`** gives that session's set (WP-65 takes the field and ignores it).
- **The executor applies a switch.** `policy.Call.switched_off` is set from the session's tool set, so a call to a tool switched off is refused in words the model reads, whatever the model was offered.
- **History** gets the category: `history.CATEGORIES` and `LISTED`, and a filter by preset.

**Reads.** [The decision](../decisions/sections-names-and-tools.md#the-decision) and [UI1](../decisions/sections-names-and-tools.md#ui1-what-can-wait-and-what-must-not-be-assumed), [`sessions`](../storage-schema.md#sessions), [A session's settings](../decisions/settings-storage.md#a-sessions-settings), [WP-65 as built](step-2.md#wp-65-the-tool-run-kind-and-toolslist), [WP-62](step-2.md#wp-62-the-policy-check).

**Touches.** `src/run_store.py` (the kind's CHECK, if there is one: then a migration), `src/engine/tools.py`, `src/tools/executor.py`, `src/history.py`, `src/agent/`, `src/engine/sessions.py`. Tests beside each.

**Reuses.** The chat turn's `toolNames` as the pattern; the session's settings layer.

**Out of scope.** Tools from outside servers and their panel (step 6). A working folder and `environment` (step 7): the record's fields are taken and unused.

**Done when.** A session with two tools on offers the model those two; a call to a third is refused with the `switched_off` code; `tools/list` with the session's id lists two. History lists an agent session under its own category.

**Done on 2026-12-03** (`965e8ba`). As built:

- **No migration:** `sessions.kind` has no CHECK. The schema stays at 21.
- **A run's own record rules.** The set a run uses is fixed as it starts (`RunKind.fill`): the request's `tools`, else the session's settings', else the preset's default. The executor's switch and the model's offer read the run's record, so a session changed while a run waits changes nothing of that run.
- **A session's settings are written by its tab,** with `sessions/update`; the engine does not write them.
- **The preset's filter** (`preset` on `sessions/list` and `sessions/search`) matches a session one of whose runs named it.
- **Left:** a call to a switched-off tool whose arguments do not fit is told of the arguments first. Clear History deletes agent sessions from this package on, the section showing them from WP-103.

**To settle.** Whether a migration is needed (the schema's version then moves here, and WP-113's is one more).

---

### WP-103. The Agents section and its tab

**Builds.**

- **The fourth section, Agents,** in `workspace_section.py` and `window.ui`, with its sidebar of agent sessions, its icon (`tureen-conductor-symbolic`) and a shortcut.
- **The tab** (`widgets/agent_view.py`): the task's entry, the orchestrator's host and model (the role's binding to start with), **Run** and **Stop**. Run adds one run to the session.
- **The timeline:** the orchestrator's text in the AI bubble; a card for each step, and inside it a card for each tool call with its title, role, host and model, the arguments collapsed, and the result in its own widget (a decision's answers, an image, a list of passages, text). A reopened session draws the same from the log.
- **While it works:** an entry to steer, and Pause.
- **The tool set** in the options sidebar: a switch for each tool, as the chat tab has.
- **Open a step as a session:** a text step as a chat, a decision step as a decision, an image step as an image session.

**Reads.** [Summary](../conductor.md#summary) and [UI](../conductor.md#ui) (read with the notes of 2026-12-02 there), [Rules for a client, as reader](../engine-protocol.md#rules-for-a-client-as-reader), [WP-71 as built](step-2.md#wp-71-the-chat-tab), the [checklist walk](checklist-walk.md) for what a new tab must do.

**Touches.** `src/window.py`, `src/window.ui`, `src/widgets/workspace_section.py`, new `src/widgets/agent_view.py`, `src/widgets/timeline.py`, `src/widgets/history_sidebar.py`, `data/icons/`, the shortcuts window. `po/`. New `tests/test_agent_view.py`.

**Reuses.** `Timeline` with `StepRow`, `SubagentRow`, `NoteRow`; `tool_view.py`'s result widgets; `decision_answers.py`, `image_results.py`; `model_target.py`; `options_panel.py`'s tool switches; `ViewCase`.

**Out of scope.** The approval card (WP-104): until then a call that asks shows the timeline's plain interrupt row. Roles and allowed models (WP-105). Recipes (WP-115).

**Done when.** On Broadway: a scripted run draws its steps and each kind of result; Stop ends it; a steering message appears in the timeline; a session closed and reopened draws the same rows; the tab's draft survives a restart as the other tabs' do.

**Done on 2026-12-03** (`cea7dec`). As built, and where it differs:

- **The shortcut is Ctrl+Shift+C** (Ctrl+Shift+A is a text field's "unselect all"). A long result uses the timeline's "Show more".
- **The tool switches are an expander in the tab's editor,** not in an options sidebar: the tab has none, like the decision, image and conversation tabs. **For the user to judge at the stop after WP-104,** with WP-105's panel, which the plan also puts "in the options sidebar".
- **The picker does not start from the role's binding:** no call reads a role until WP-105. The tab always names its target.
- **A turn with nothing to show** (a reply of reasoning alone, an empty one, a failed request, the stuck warning) has no blank card: its heading says what happened.
- **Open as Chat carries the prompt and the model, not the reply:** a reply could only be put there by writing a run by hand. Open as Decision carries the state, questions and target; Open as Image the prompt, options and target; image references and handles are not carried.
  - **2026-12-23 (WP-316):** a handle in the text of the prompt, the state or the questions is now carried as the text it stood for, up to 1 MiB for a draft; one that cannot be put in stays as the agent wrote it, and a toast names it. Image references are still not carried.
- **A model that takes no tools is refused before the send** only when the run would offer tools.
- **Left:** a box question in a decide card is drawn without its image (the call names it by handle). No test of the look for a send whose answer was lost. Nobody has looked at the tab on a real display: the layout tool's captures do not cover the section.

**To settle.** The shortcut. Whether a tool's result that is long is collapsed.

---

### WP-104. The large card

**Builds.**

- **The approval card** in the Agents timeline: the tool, the resolved host and model, whether it is paid, the address for a fetch, the arguments (read-only, as JSON), and the options the interrupt offers, by their built ids (`allow_once`, `allow_run`, `allow_always` or `allow_site`, `reject_once`, `reject_always`), and **Stop run**.
- **The limit's card:** allow N more, or finish here.
- **Several questions of one stretch** are answered together, as the chat tab does, with `ifGenerationMatch`; when another frontend answered first, the card shows that answer.
- **The card comes into view:** its step opens and the timeline scrolls to it.
- **Expiry** is shown as unanswered.

**Reads.** [Approvals and questions](../engine-protocol.md#approvals-and-questions) whole, [Answering a waiting run](../engine-protocol.md#answering-a-waiting-run), [UI](../conductor.md#ui), [tools in a chat tab](../decisions/sections-names-and-tools.md#proposed-on-2026-11-30-tools-in-a-chat-tab), [WP-71 as built](step-2.md#wp-71-the-chat-tab).

**Touches.** `src/widgets/agent_view.py`, `src/widgets/timeline.py`, perhaps a module for the card that the chat's compact card shares. `po/`. `tests/test_agent_view.py`.

**Reuses.** `chat_view.py`'s `_choose` and `_executors_fields`; `CompactToolRow` as the small form of the same card; `records.resume_message`.

**Out of scope.** Editing the arguments. A "Skip" of conductor.md's older wording: `reject_once` is it. The notification (WP-109).

**Done when.** On Broadway: each option answers and the run goes on or reads the refusal; "for this run" is not asked a second time; a limit raised and finished; two frontends, the second shown the first's answer; an expired question.

---

**Done on 2026-12-03** (`09b523d`). As built: the card is `widgets/approval_card.py`, which also holds the chat's compact card. A step in this timeline is a heading and does not fold, so "its step opens" has nothing to open: the card is brought into view by going to the end, unless the person has scrolled away. "Paid" is shown as the call's class, in the terminal's words. While it waits the card says the time it must be answered by, once, with no timer. A pause keeps the plain row.

---

### Stop and look

After WP-104 one agent run works in the window from end to end, with an approval. The lead runs it against a scripted host, writes into this page what that showed, and looks at what WP-105 to WP-112 assume before they are written. **Proposed:** this is also where the user looks at the tab, since its layout is my reading of a page written before the section had its name. **As built in step 4 (2026-12-04):** the lead looked, with five captures; the user's question below, whether the tab gets an options sidebar, was not answered in step 4 and is a row of [Left open](#left-open).

---

**Looked at on 2026-12-03** by the lead, with `tools/walk_agent.py` (one run over the socket, ten steps, its output in `tools/walk_agent.out`) and `tools/capture_agent.py` (five captures of the tab on Broadway, in `_build/stop-and-look/`). Fixed after it, as `809aa9c`:

- **A turn's step opened again after an answer drew a second, empty heading.** The view now draws one heading for a name.
- **The limit's question gave a stale count after a raise.** It says the limit as it stands and what a raise adds, for turns and tool calls.
- **A run ended at a limit could have an empty answer.** Its answer is its last reply that said something.
- **A GLib warning on every marked button** (older than this step); the pressed state is now really set.

What held: a question across a restart; "for this run" not asked again; a steer as the next request's last message; pause and continue; the warning once and the stop at the fourth; a switched-off tool refused in words; a command's run with nobody to ask refused and completed; the window's history showing the window's session only.

Seen and left:

- **A second task in a session is sent the whole of the first,** its calls and results too, as a chat's turns are (40 messages by the walk's eighth step). The stuck warning is not carried. This makes WP-107 matter sooner.
- **A waiting call shows twice:** its tool card, and the approval card under it. Stop Run wraps to a second row at this width. The open Tools list takes most of the editor's height.
- **`allowedBy: answer`** is on both the call that was asked about and a later one "for this run" let through.
- **The closing's `limit`** names the setting's value, not the turns reached after a raise; the last limit's interrupt has `raised`.
- **`sessions/list` by kind alone** lists a command's agent session too; the window's overview does not.

**For the user, not yet answered:** whether the tab gets an options sidebar (the plan puts the tool switches and WP-105's panel there; the tab has none). **Until answered, WP-105's panel goes in the tab's editor as further expanders.**

What WP-105 to WP-112 assume, checked against what was built:

- **WP-105:** an unbound role's question is drawn by `ApprovalRow`'s plain branch unless given a card; `Executor.role`/`binding` and `tools/target.py` are where a role is resolved; the loop's prompt lists the profile's allowed models only, so the merged list is this package's to give.
- **WP-108:** the card's readiness is its owner's (`said['ready']`), so who may answer is the tab's `_may_answer` and the engine's refusal; the terminal approver already words a raise of turns.
- **WP-109:** "the card is in view" has a test seam in the tab (`timeline.following`, the selected tab, the window's focus); nothing sends a notice yet.
- **WP-111:** `stuck` and `limit` in a closing's metadata are what give exit status 4; `request.send_params` has what a command needs.
- **WP-112:** `ApprovalCard` needs only an interrupt's fields, the call and a callback.

---

### WP-105. Roles, allowed models and guardrails

**Builds.**

- **Calls** to list, set and clear a role's binding and an allowed-models list, for a profile or a session: `roles/list` (Read), `roles/set`, `roles/clear`, `allowedModels/list` (Read), `allowedModels/set` (Window, or Write for a session's own; **proposed**). **Built (as built in step 4, 2026-12-04):** as proposed, a profile's set or clear Window and a session's own Write (WP-105).
- **The panel** in the tab's options sidebar: each role with its host and model, and the models this session may use.
- **A role with no binding** pauses the run. **Proposed:** a `tureen:question` interrupt whose answer is a host, a model, and whether to remember it for this run or for the session. With nobody to ask it stays the error the model reads, as built in step 2. **Built (as built in step 4, 2026-12-04):** as proposed (WP-105).
- **Preferences:** rows for turns and for the cost budget, and the default roles.
- **The tab's own control of asking. Proposed:** none of its own. The per-class settings `approval.*` are shown in the panel for this session and may be set there; conductor.md's "Never, Paid calls, Every call" is not built. `approval.remember` is removed, having no reader. **Built (as built in step 4, 2026-12-04):** as proposed: the Asking expander; a stored `approval.remember` row is ignored, with no migration (WP-105).
- **`decide` refuses a model that is not one of the host's decision models** (step 2's row 13).
- **`tureen` completion offers the user's roles,** now that a Read call lists them (step 3's row 18).

**Reads.** [Roles and allowed models](../conductor.md#roles-and-allowed-models), [Guardrails](../conductor.md#guardrails), [`roles`](../storage-schema.md#roles), [`allowed_models`](../storage-schema.md#allowed_models), [Who may call what](../engine-protocol.md#who-may-call-what), [The layering rule](../decisions/settings-storage.md#the-layering-rule), [WP-72 as built](step-2.md#wp-72-the-preferences-page).

**Touches.** `src/engine/calls.py`, `src/settings_store.py`, `src/agent/`, `src/tools/target.py`, `src/tools/tureen.py`, `src/widgets/agent_view.py`, `src/preferences.py`, `src/cli/complete.py`. `po/`. Tests beside each.

**Reuses.** `resolve_role`; `model_target.py`; `setting_rows.py`.

**Out of scope.** Roles the user adds beyond binding the five (**proposed** to wait: the table allows them, no page says how they are made; **kept** in step 4, row 12 of [Left open](#left-open)). Settings export and import.

**Done when.** A run that calls a tool by an unbound role pauses, is answered, and carries on with the choice, remembered or not as chosen. A model not allowed is refused in words. Each call passes over the socket, and a command is refused the Window ones. The rows change their settings.

**To settle.** The calls' classes for a session's own values. Whether removing `approval.remember` needs a migration of stored rows.

**Done on 2026-12-03** (`f88487b`). One build round, a fresh reviewer's findings fixed in a second, one whole-suite run. As built and settled:

- **Classes:** the lists are Read; a profile's set or clear is Window; a session's own (`contextId`) is Write, checked against the profile its runs get.
- **No migration:** a stored `approval.remember` row is ignored, and `settings/clear` still removes it.
- **`sessions/update` takes `settingsChange`,** parts changed in one transaction. The panel and the tool switches had read and replaced the whole, which could erase the engine's own write.
- **A send that makes its session may carry `sessionSettings`** (the user's decision, of three choices): no session exists before its first run, so a new tab's Asking, roles, models and tools could not otherwise reach run one.
- **The question's order:** switched off, fixed refusals and deny rules, the limit, then the role's question, then approval. A refused answer is no choice; a choice no longer fit falls through to the next binding.
- **The panel** is `widgets/session_guards.py` (`GuardPanel`), three expanders after Tools in the tab's editor; the picker is `widgets/role_picker.py`.
- **`decide`'s check** is in its `risk`, before any question; a list not held, or empty, is not known and the call goes on.

Left, each allowed by the brief:

- **The orchestrator role itself is not asked about:** a run with no target and no binding fails in words.
- **The model a role resolved to is not stamped on the run's record.**
- **A terminal's run keeps the error** for an unbound role: the approver answers option ids only. For WP-108.
- **Any unmarked command may set a session's own roles and narrowing by its id,** and may give `sessionSettings`, looser Asking included, as it could already with `sessions/update`. It cannot widen the allowed models. For WP-108.
- **The Asking rows show the value for every profile,** not the agent profile's own, so they can differ from what an agent run resolves when a value is set for that profile alone. Older than this package.
- **Completion offers the roles the user added,** and none can be added yet.

---

### WP-106. Cost and context

**Builds.**

- **Cost.** The orchestrator's replies and `generate_text`'s report a cost where the host gives one, so `limits.cost_budget` sees them. A host that reports none counts as unknown, which does not stop a run, as built.
- **Context size.** The run knows the context its model was loaded with, from the model's details. A request that will not fit is not sent: the run says so. A run that nears it shows a warning in the timeline.
- **An output cap** for each reply, and **thinking off by default** for the loop, with a switch for the run.

**Reads.** [Small local models](../architecture.md#small-local-models), [Guardrails](../conductor.md#guardrails), [Tureen's own figures](../engine-protocol.md#tureens-own-figures), [WP-68](step-2.md#wp-68-the-model-tools) and step 2's [left open](step-2.md#left-open) row 8.

**Touches.** `src/agent/`, `src/providers/` (what a reply's usage and cost carry), `src/tools/tureen.py`, `src/widgets/agent_view.py`. `po/`. Tests with a priced fake host.

**Reuses.** `executor.spent_by`; `RunContext.spent`; the model details the hosts already read.

**Out of scope.** The cost of a chat tab's own replies reaching a chat's budget, unless it falls out of the same change. Loading a model with a context size Tureen sets.

**Done when.** A scripted priced host: the budget stops a run at the limit's question after the orchestrator's own spending. A request larger than the model's context is refused before it is sent, in words. Thinking is off unless switched on.

**To settle.** How tokens are counted before a request is sent (an estimate from characters is **proposed**; no tokeniser is added). **Built (as built in step 4, 2026-12-04):** an estimate from characters, the host's own count standing where it gave one (WP-106).

**Done on 2026-12-03** (`3829639`). One build round, the lead's review, one fix, one whole-suite run. As built and settled:

- **Tokens are estimated from characters** (`agent/context.py`), and where the host counted the request before, its count stands for the part sent then. The higher figure is taken.
- **The chat computed no reply cost to reuse.** `chat_run.reply_cost` is new: the host's own cost, else the tokens at the prices the model's details list. The chat's own replies still report none.
- **The budget is checked in one place,** `Executor.request_limit`, before each request: turns, then the budget, with the limit's existing question.
- **A request that would not fit ends the run as completed,** like a limit nobody raised: `contextFull` in the closing and a note in words. It is not a turn.
- **The warning is from 80%,** once each time the run crosses it (`nearFull` on the reply's end).
- **The output cap is `agent.max_output_tokens`,** default 4096; 0 or empty leaves it to the host. A reply cut off while it wrote a call has no call run and the model is told; cut again, the run fails with the code `length`. **Step 10 (noted on 2026-12-13, planned and not built):** [WP-240](step-10.md#wp-240-the-output-cap-worked-out-for-each-model) makes the default automatic, worked out for each model, with empty for automatic and 0 alone leaving the cap to the host; [WP-241](step-10.md#wp-241-a-reply-cut-off-as-it-reasoned) gives a reply of reasoning alone that was cut off the same path as a cut call, where today it ends the run as an empty success. **WP-240 built on 2026-12-13 (`1353a57`),** as planned but for one figure: the summary's own request is capped at the smaller of the run's cap and an eighth of the context, not a quarter, since with a quarter for both no run on a context of 131,072 or less would have summarised (the user's, the same day). **WP-241 built on 2026-12-13 (`e3024ca`):** an agent's run marks such a reply `again: cutReasoning`, tells the model once (`CUT_REASONING`) and fails with the code `length` on a second in a row, in words that name the cap sent; a chat's turn, a single response and a comparison's column fail at once with that code, and a model-to-model turn fails as it did, in the new words (it has no failure code).
- **Thinking** is off unless the request or the session says; the switch shows only for a model that offers "off".

What each host gives for the context, found in the build:

| Host | The context taken |
| --- | --- |
| Ollama | The size it is loaded with: `num_ctx` in the model's parameters, else the running list's figure, asked once a stretch after the run's first request. Never the model's maximum. Not known: nothing refused or warned. |
| LM Studio | The loaded instance's, else the maximum. |
| OpenRouter, Vercel, OpenAI | The declared maximum. |
| Inference Manager, a plain OpenAI-compatible host | None given: nothing refused or warned. **For WP-118.** |

Cost is known for OpenRouter and Vercel only; elsewhere it is unknown, which stops nothing.

---

### WP-107. Summarising

**Builds.**

- **When.** Before a request that the estimate says will not fit, and once after a host refuses a request as too long.
- **How,** after Tau: the older part is summarised by the orchestrator's own model under a fixed outline; the cut never falls between a tool call and its result; the recent part is kept word for word.
- **Its record. Proposed:** a `CUSTOM` event named `tureen:summary` holding the summary and the range of `sequence` numbers the model no longer sees. The loop builds its messages from the latest such event onward. **Built (as built in step 4, 2026-12-04):** as a `CUSTOM` event, named `io.github.jackrabbithanna.Tureen:summary` (WP-107).
- **Nothing is lost.** The log, the timeline and exports stay whole; the timeline shows a note where the summary was made, which opens to its text.
- **Once, then stop.** A request that still does not fit after one summary ends the run in words.

**Reads.** [Runs and events](../architecture.md#runs-and-events), [Lessons from other projects](../os-agent-computer-tools-use.md#lessons-from-other-projects), [Events Tureen emits](../engine-protocol.md#events-tureen-emits), [Rules for a client, as reader](../engine-protocol.md#rules-for-a-client-as-reader), [AE1](../decisions/agent-engine-build-or-reuse.md#ae1-what-native-means-writing), C6 in [conductor.md's open questions](../conductor.md#open-questions).

**Touches.** `src/agent/`, `src/engine/events.py`, `src/engine/reader.py`, `src/widgets/timeline.py`. `po/`. Tests.

**Reuses.** `NoteRow`, which already draws a custom event.

**Out of scope.** Summarising a chat tab's history. Dropping tool results by age without a summary.

**Done when.** With a scripted host and a small context: the next request's messages are the summary and the recent part; the log holds every event; a cut that would split a call from its result moves; a second overflow ends the run saying why; an export holds everything.

**To settle.** The outline's words (in English, as the system prompt is; **proposed**). Whether the summary's own request counts as a turn (**proposed:** no, and its cost counts). **Built (as built in step 4, 2026-12-04):** both as proposed (WP-107).

**Done on 2026-12-04** (`9ceff95`). One build round, a fresh reviewer's ten findings fixed in a second, one whole-suite run. As built and settled:

- **The event's name is `io.github.jackrabbithanna.Tureen:summary`** (`events.SUMMARY`), not `tureen:summary`: a custom event's name begins with the app's id. **Corrected here on 2026-12-04.**
- **Its value:** `text`, `reason` (`full` or `refused`), `truncated?`, `runs` (earlier runs covered whole), `taskId`, `from`, `through` (what of this run is no longer shown), `covered` (what this summary itself took), `tokens` (`summarised`, `summary`, `before`, `after`), `fitted?` (how the older part was shortened to be sent), `usage`, `cost`, `doneReason`.
- **The outline** is in English, ordered so that a cut loses least: Goal, What remains, Last error, Facts found, What the user asked, What was done. It is `agent/summary.OUTLINE`.
- **The summary is no turn,** in a step `summary`; its cost counts. One retry of an ordinary failure.
- **The model is sent it fenced,** between marked lines, with a line saying it is a record and no instruction. It is its own message, except on LM Studio, Inference Manager and plain OpenAI-compatible hosts, whose templates may refuse two user messages running: there it is joined to the user's next, still fenced.
- **The cut:** about half the usable context is kept word for word; the run's own task is never summarised; never between a call and its result.
- **None where it cannot help:** the older part must be reckoned at least twice the summary's cap, else WP-106's plain refusal.
- **After a host's refusal** with no context known, the context is taken as the system prompt and tools and three quarters of the messages. The refused reply does not use the turn's retry: at most three requests and two summary requests a turn.
- **Refusals known:** the wordings and the code in `providers.too_long`, for status 400, 413, 422 or none; never a rate limit, a bare 413, a connection or a timeout.

Left: a summary's cap is not raised for a model that cannot switch thinking off, since whether a host counts thinking in the cap cannot be known. `tooLong` is also written on a chat's failed reply, and nothing reads it there.

---

### WP-108. Who answers, and waiting alone

**Builds.**

- **Who may answer** (decision 12): the engine takes an answer to a waiting run from a client of kind `window`, or from the connection that started the run. Anyone else is refused with a code a command can say in words. After a restart the starter is gone, and only a window may answer.
- **The daemon's life** (decision 9): an open question whose expiry has not passed keeps the daemon up, beside a working run and an attached client. At the expiry the question is closed as unanswered, as built, and the daemon may go.
- **With no notification service** and nobody attached, the question is closed at once. The check is a seam WP-109 fills; until then "nobody attached" closes at once.
- **`--ask-window`** (decision 4). **Proposed:** a request field `askWindow`, taken from a `command` client only. With it, a `cli` run that has no terminal counts as having somebody to ask: it waits, for `approval.wait_seconds`, for a window's answer. The command prints that it waits and where to answer. **Built (as built in step 4, 2026-12-04):** as proposed (WP-108).
- **A run whose command has gone** (step 3's row 11). **Proposed:** it carries on, as built; with `askWindow` it may still be answered in the window. **Built (as built in step 4, 2026-12-04):** as proposed (WP-108).

**Reads.** [PM7](../decisions/process-model.md#pm7-the-daemons-life), [PM8](../decisions/process-model.md#pm8-the-approval-channel), [Nobody to ask](../engine-protocol.md#nobody-to-ask), [Answering a waiting run](../engine-protocol.md#answering-a-waiting-run), [Approval](../tureen-cli.md#approval), [WP-82 as built](step-3.md#wp-82-the-cli-profile-in-the-engine), step 3's [left open](step-3.md#left-open) rows 4, 10 and 11.

**Touches.** `src/engine/engine.py`, `src/engine/records.py`, `src/engine/server.py`, `src/daemon.py`, `src/tools/executor.py`, `src/cli/options.py`, `src/cli/approver.py`, `data/` (completion, man page), `documentation/command-line.md`. `po/`. Tests in `test_engine.py`, `test_daemon.py`, `test_cli_approval.py`.

**Reuses.** `COMMAND_FIELDS`; `ANSWERED_BY_REQUEST`; the engine's `arm` and `_expire`; `DaemonCase`.

**Out of scope.** The card for a command's run (WP-112). The notification (WP-109). Proving a window is Tureen's own (step 5).

**Done when.** A second command's answer is refused; a window's and the starter's are taken. A daemon with one waiting run and no client outlives its grace, closes the question at the expiry and then exits; the test uses a short `approval.wait_seconds`. A command with `--ask-window` and no terminal waits and is answered by a window client; without the option it is refused at once, exit 3, as before.

**Done on 2026-12-04** (`9addaef`). One build round, the lead's review, one whole-suite run and a test put right after it. As built and settled:

- **The starter is a connection's `Holder`,** kept for each task while the engine lives. A caller in process has none: `tab` counts as a window, and another profile may answer only runs started in process in this engine's life.
- **The refusal** is `ClientNotPermittedError` with `data.reason` `notYours`; nothing is written and the generation stands.
- **Stopping, steering and pausing are not narrowed:** any unmarked client may.
- **A question with no expiry** (a pause, the chat's search question) is never closed by the engine. It keeps the daemon up for the run's `approval.wait_seconds` from when nobody is attached; then the daemon may go and the run waits, stored.
- **The seam** is `Daemon.notify_waiting(task_id) -> bool`, wired as `Engine.notifier`, asked through `Engine.reachable`: when a question with an expiry is asked, and for each open one whenever a connection closes. It may be asked again for the same question, so WP-109 must not notify twice. An engine with no notifier (in process) closes nothing at once.
- **A window that closes with a question open closes it at once,** unanswered and marked `unattended`, when it was the only one that could answer: there is no notification yet. A window reopened within the grace finds the call refused. **WP-109 changes this.**
- **A terminal and `--ask-window` together:** both may answer, the first by generation.
- **A call already asked about** is not refused as nobody's because its command left before a window allowed it.
- **Until WP-112 no window surface shows a command's waiting run:** `--ask-window` is answered only by a window client over the protocol.

**Still open, for the user:** who may change a session's settings (`sessions/update`, `sessionSettings`); this package narrows answers only.

---

### WP-109. Notifications

**Builds.**

- **An approval that waits,** when its card is not in view: the tab is not the selected one, the window is not focused, or no window is open. It offers **Open**, which shows the window on the card.
- **A run finished,** for a run longer than a few seconds, when the window is not focused.
- **A run finished with nobody attached** (`daemon.finished_alone`).
- **A reply finished** in a chat: optional, off (`notify.reply_finished`).
- **Settings** `notify.approval`, `notify.run_finished` (both on), `notify.reply_finished` (off), with rows in Preferences.
- **Withdrawn** when the question is answered or expires.

**Reads.** [Notifications](../gnome-desktop-integration.md#1-notifications), [Portals and a native install](../gnome-desktop-integration.md#portals-and-a-native-install), [PM7](../decisions/process-model.md#pm7-the-daemons-life), [PM8](../decisions/process-model.md#pm8-the-approval-channel) with C38, [The desktop](../settings-inventory.md#the-desktop).

**Touches.** `src/daemon.py`, a new headless module for the daemon's notices, `src/main.py` or `src/window.py` (the window's own), `src/settings_registry.py`, `src/preferences.py`. `po/`. Tests against a fake notification service on a private bus.

**Reuses.** The `app.` actions of WP-06; `dbus-run-session` in the test runner.

**Out of scope.** An Approve button. Sound, categories and markup, which the portal on GNOME 50 does not carry.

**Done when.** With a fake service: each of the three is sent in its case and none when the card is in view; Open activates the window on the session; a notice is withdrawn on an answer. With no service on the bus, WP-108's question closes at once.

**To settle before code.** Who sends: the window while it runs, and the daemon when nobody is attached (**proposed**). **Built (as built in step 4, 2026-12-04):** as proposed, settled by the lead below (WP-109). The daemon is headless and must stay so; whether it may use Gio's D-Bus for this, and what a native install without the portal does, is read from the two pages and decided by the lead. `engine/names.py` already has a client kind `notification`.

**Settled by the lead on 2026-12-04, before code.**

- **Who sends:** the window while one is attached, by the application's own notifications; the daemon only when no window is attached.
- **The daemon stays headless** and uses Gio's D-Bus, which is not GTK: the portal `org.freedesktop.portal.Notification` first, else the classic `org.freedesktop.Notifications`. With neither, there is no service, and WP-108's question closes at once.
- **Nothing on the bus approves:** the one action is Open.
- **In view** is: the window focused, and the question's section and tab selected. A finished run is told of after 10 seconds' work with the window not focused.
- **Not proved here:** which service a GNOME 50 desktop gives a natively installed daemon. The tests use a fake service on a private bus; the user tries a real desktop.

**Done on 2026-12-04** (`0bbc1cb`). One build round, the lead's review, one whole-suite run. As built:

- **The application's action is `open-session`,** renamed from `open_session`: GLib takes no underscore in a notice's action, and the notice reached the portal with none. WP-110 uses the new name.
- **Modules:** `src/notifications.py` (headless: the words, the ids, `Sender` with its two backends on a thread of its own, `Notices` for the daemon) and `src/window_notices.py` (the window's).
- **With `notify.approval` off** a question nobody can see is closed at once, in the unattended words.
- **The daemon's finished notice has no Open** on the old service, whose action works only while the daemon lives.
- **The window tells of a finished run only if it saw it working.**
- **Asking whether somebody can be told** may hold the run up to 8 seconds where the bus does not answer; each call is bounded at 2.
- **A test's daemon has no bus** unless the test names its own (`daemon.NOTIFY_BUS`, `daemon_child --bus`); the fake services (`tests/notify_service.py`) refuse the session's address.

**For the user to try on a real desktop,** native install and Flatpak: the question's notice with its tab not selected, Open, and the notice gone on an answer; a finished run's with the window not focused; the daemon's with the window closed, with Tureen's name and icon, Open starting Tureen (the uncertain one: which app id the portal gives a native daemon); gone at the expiry; `notify.approval` off closing an `--ask-window` question at once; no second notice when the window and the daemon both know of a question. From Builder, Open after the window has closed is not expected to work: nothing installs the desktop and service files.

---

### WP-110. Desktop actions and session links

**Builds.**

- **Desktop actions** in the `.desktop` file: New Chat, New Decision, New Image, New Conductor, each an `app.` action.
- **Session links:** `tureen://session/ID` opens that session in a running window or a new one. The desktop file declares the scheme; the application handles `open`.
- **A notification's Open** uses the same path.

**Reads.** [Desktop actions and `app.` actions](../gnome-desktop-integration.md#2-desktop-actions-and-app-actions), [Candidates](../gnome-desktop-integration.md#candidates), [Flatpak](../gnome-desktop-integration.md#flatpak).

**Touches.** `data/*.desktop.in`, `src/main.py`, `src/window.py`, the Flatpak manifest if the scheme needs it. `po/`. Tests.

**Out of scope.** Open-with for files, the search provider, quick ask (step 8).

**Done when.** `desktop-file-validate` passes in the build's test. A link to a session of each kind opens it, in a running window and from a cold start; a link to an id that does not exist says so and opens nothing else. A link never starts a run.

**To settle.** What a link to a `cli` session opens (**proposed:** the Activity window, from WP-112 on). **Built (as built in step 4, 2026-12-04):** as proposed (WP-110, WP-112).

**Done on 2026-12-04** (`4ef385a`). One build round, the lead's review, one whole-suite run. As built:

- **No existing `app.` action's name is one a desktop action may have** (underscores). Four more were added, `new-chat`, `new-decision`, `new-image`, `new-conductor`, calling the same functions; nothing was renamed.
- **The link is read by `src/session_links.py`:** ASCII, the scheme and host in either case, one segment that is a lower-case id; a query, fragment, port, credentials, an escape or more is refused.
- **The application handles `open`** (`HANDLES_OPEN`, `do_open` → `open_link`), which reaches only `open-session` and the window's toast.
- **`TureenWindow.open_session`** is the one function for a link, a notice's Open and the action. A command's session goes to `_activity_session`, a toast until WP-112 replaces it there.
- **A notice's Open on a command's `--ask-window` run** shows that toast until then; before, it opened the session as a tab.
- **The actions' `Exec` is `gapplication action`,** for a desktop that does not activate over the bus. Whether the GNOME Platform runtime has `gapplication` was not checked.

**For the user to try after an install:** the four actions from the icon, closed and running; `xdg-open tureen://session/ID`, closed and running; the same with `?x` and with a made-up id, a toast each; a notice's Open.

**From this package on the whole suite runs on GitHub** (the user, 2026-12-04): the lead pushes the step's branch once a package is reviewed and reads the pull request's checks; a whole run here only where the lead judges it needed.

---

### WP-111. `tureen run`

**Builds.**

- **`tureen run PROMPT`:** an agent run from a terminal. The prompt is the argument, standard input, or both, as `chat` has it.
- **Options:** `--tools` (names, or `all`; **proposed** default: all of Tureen's tools; **built:** the preset's own, which is all of Tureen's tools, and `none` too, WP-111), `--host`, `--model`, `--role`, `--system`, `--max-turns` (may lower, not raise), `--yes`, `--save`, `--ask-window`, `--json`, `--trace`.
- **Output:** the final answer on standard output; each step and tool call on standard error, in place on a terminal.
- **Approvals** on the terminal, by step 3's approver.
- **Exit statuses:** 4 when a limit ended it or it was stuck; the rest as built.
- **`--no-log` is refused** (decision 11), exit 2.
- **`history`** lists, shows and exports the kind. Completion, the man page and `documentation/command-line.md`.

**Reads.** [Commands](../tureen-cli.md#commands), [Approval](../tureen-cli.md#approval), [Exit statuses](../tureen-cli.md#exit-statuses), [Sessions](../tureen-cli.md#sessions), [WP-87 as built](step-3.md#wp-87-chat), [WP-83 as built](step-3.md#wp-83-running-a-run-from-a-command).

**Touches.** New `src/cli/run.py`, `src/cli/names.py`, `src/cli/history.py`, `src/cli/runner.py`, `data/completions/`, `data/tureen.1`, `documentation/command-line.md`. `po/`. New `tests/test_cli_run.py`.

**Reuses.** `approver.run`, `Runner`, `model_options.py`, `models/resolve`, `statuses.py`.

**Out of scope.** `--continue` for a run (**proposed** to wait: a second task in the same session, from a terminal, is not asked for; **kept** in step 4, row 13 of [Left open](#left-open)). A summary form of `--json`.

**Done when.** Against a scripted host over a test daemon: a run in words and in `--json`; a tool answered on a pseudo-terminal; a limit gives 4; `--no-log` gives 2; a command the agent started is refused, 3. The completion and man page tests of WP-91 pass with the new command.

**Done on 2026-12-04** (`7374e47`). One build round, the lead's review; the whole suite on GitHub. As built:

- **The tests are `tests/test_cli_agent.py`** (33; in `run_core`): `test_cli_run.py` was already `tools call`'s.
- **The answer is printed whole,** read from the task's result `text#1` once the run completed; nothing is streamed, and `--no-stream` changes nothing.
- **`--tools`:** names, `all` (every tool `tools/list` gives) or `none` (no tool offered); empty is refused. Without it the preset's own.
- **`--system` is text only,** as chat's.
- **`--max-turns` above `limits.max_turns` of the `cli` profile is refused, 2,** by the command and by the daemon; equal is allowed.
- **With no model named** the command asks whether the role `orchestrator` is bound first; unbound is 2 in words. A model that cannot call tools is refused before sending unless `--tools none`.
- **Statuses:** `limit`, `stuck`, `contextFull` give 4; a question nobody answered gives 3.
- **For WP-116:** `cli.run.follow(service, record, parts, chosen, titles)`; `start(...)` above it; `ending(made, status)`.
- **Seen once, not explained:** `test_cli_collections` `test_a_hangup_with_standard_error_gone…` failed twice on the builder's loaded tree and passed on a copy; it uses nothing this package touched.
- **Found by GitHub's first run:** PyGObject 3.50 hands a source's callback its user data; the notification sender's took none and sent nothing there. Fixed in this commit, with the suite's Meson limit raised from 1800 s to 3600 s (the x86 job was stopped at it).

---

### WP-112. The Activity window

**Builds.**

- **Activity,** in the main menu, opens a window with a list: what ran, from where (a command, later an outside client), when, how it ended, its cost. Newest first, by pages.
- **A row opens the session read-only** in the shared timeline. **Keep in history** moves it (`sessions/update`, origin `cli` to `window`); **Delete** removes it.
- **A waiting run's card** (decisions 4 and 8): a command's run that waits for the window shows the large card here, and its row says it waits.
- **The retention** is said at the foot: kept for the days of `activity.keep_days`.

**Reads.** [UI5](../decisions/sections-names-and-tools.md#ui5-calls-from-outside-the-window-c23), [Sessions](../tureen-cli.md#sessions), [WP-88 as built](step-3.md#wp-88-the-activity-record), [the activity record as built](../engine-protocol.md#as-built-on-2026-12-02-wp-88-the-activity-record).

**Touches.** New `src/activity_window.py` (and a `.ui`), `src/window.py` (the menu), `src/history.py`. `po/`. New `tests/test_activity_window.py`.

**Reuses.** `sessions/list` by origin; `Timeline`; WP-104's card; `cli/history.py`'s words for an ending, moved to a headless module both use if they are not one already.

**Out of scope.** Outside clients' sessions (`mcp`), which step 5 adds to the same list. A filter or search.

**Done when.** On Broadway, over a store with `cli` chat, `tool` and agent sessions: the list shows each; a row opens; Keep in history puts it in its section's sidebar; Delete removes it; a waiting run's card answers it and the command (a test client) receives the result.

**Done on 2026-12-04** (`5b12e34`). One build round, the lead's review; the whole suite on GitHub. As built:

- **`src/activity_window.py`** (`ActivityWindow`, `ActivityRow`, `SessionPage`), `win.activity`, `TureenWindow.show_activity(session_id=None)`; `_activity_session` opens it.
- **`src/run_words.py`** (headless): `when`, `state_words`, `ending_words`, `spending`, `cost_words`, `read_runs`, for the commands and the window.
- **`src/widgets/answering.py`** (`Answering`): the one way a waiting run is answered, moved out of the Agents tab. The chat tab's own answering code was not moved.
- **Keep in History** is offered for a kind the history lists (not a `tool` run). The page answers with the profile `cli`.
- **A question on the page in view** is not also told of by a notice.
- **To watch:** each read of the list reads every listed session's runs for its cost and ending (up to 100).

---

### Stop and look again

After WP-112 a command's run can be started in a script, wait, be noticed and be answered in the window. The lead runs that once from the real launcher, writes what it showed into this page, and checks the recipe packages' assumptions about the loop against what was built.

**Looked at on 2026-12-04** by the lead, with `tools/walk_command.py` (the real launcher, a scripted host, a fake notification service on a private bus, the window on Broadway; its output in `tools/walk_command.out`, six captures in `_build/stop-and-look-2/`): `tureen run --ask-window` from a script, answered Allow Once (0), No (0) and by nobody at a 5 s expiry (3). Fixed after it, as `0b327ab`:

- **The Activity page drew an agent's run with the plain rows:** "Done" for a refused call, raw step names twice, an empty bubble. It and the tab now share `agent_view.AgentRows` and `ROW_WIDGETS`.
- **A run ended unanswered, at a limit, stuck or context-full read "completed"** in the list, the page and `history`. `run_words.state_words` reads the closing's figures.
- **`history show` gave an answer by its option's id.**
- **The card was not answerable until its generation was read;** an early answer is held and sent then (`Answering`).
- **"Jump to latest" showed with the end in view** (`Timeline._show_jump`).
- **A session opened within the back animation was never shown** (the page's tag; it has none now).
- **The command said "answered in Tureen's window" after later steps' lines.**

What held: one notice a question, withdrawn at the answer and at the expiry, none twice with the window attached; the list following each run; Open from a cold start and a link through a second launcher reaching the page; the statuses.

Left, told to the user: the notice names neither the session nor its command; from cold the main window opens behind with an empty chat tab; "until 20:15:09" on the terminal and "Answer by 08:15:09 PM" on the card; titles cut at 30 characters; a terminal's "answered elsewhere" line keeps its old place.

**The recipe packages' assumptions hold:** `settings_store` has the recipe layer in `resolve`, `resolve_all`, `allowed` and `check_recipe`; `Executor.run_calls` takes calls no model wrote; an unattended question is closed at once (WP-108), which `whenUnattended` builds on; `cli.run.follow` is there for `tureen recipe run`.

---

### WP-113. Recipes: the format and the store

**Builds.**

- **The table. Proposed:** `recipes(id, name, document, format, created_at, updated_at)`, the name unique, the document JSON. The schema moves one version (to 22: WP-100 took 21; corrected on 2026-12-02). **Built (as built in step 4, 2026-12-04):** as proposed, with a unique index on `casefold(name)` beside the name's own (WP-113).
- **The document, format 1. Proposed:** **Built (as built in step 4, 2026-12-04):** as the table, with `format` itself, an optional `system` beside `prompt`, optional labels and defaults, and unknown fields refused; see [the user's page](../../../documentation/recipes.md#the-file-format-1) (WP-113).

  | Field | What |
  | --- | --- |
  | `name`, `description` | Words the user gave. |
  | `variables` | Each with a name, a type (`text`, `number`, `yes_no`, `choice` with its choices, `file`), a label, and a default (none for a file). |
  | `roles` | The roles the recipe uses, bound or empty. Saved empty by default. |
  | `settings` | Limits and approval values, which may only tighten. |
  | `allowedModels`, `tools` | May only narrow. |
  | `steps` **or** `prompt` | Fixed steps (`tool`, `args`, with `{{variable}}` and handles), or a prompt with `{{variable}}` and an optional system prompt. Not both. |
  | `result` | Optional: a JSON Schema the final answer must fit. |
  | `whenUnattended` | `refuse` (the default) or `fail`. |

- **Checks when loaded:** the format's version; every variable used is declared and every one declared is used; no default for a file; a looser value is refused (`check_recipe`); a tool that does not exist; hidden Unicode in any text shown to a person; a size limit.
- **The recipe as a settings layer:** the engine passes a recipe's values to `resolve_all` and `resolve_role`.
- **Calls:** `recipes/list` and `recipes/get` (Read); `recipes/put`, `recipes/delete`, `recipes/import` (Write); `recipes/check` for a document not stored (Read), which `tureen recipe run FILE` and `--explain` use.

**Reads.** [Recipes](../conductor.md#recipes) and [Two kinds of recipe](../conductor.md#two-kinds-of-recipe) with the note of 2026-12-02, [The layers](../decisions/settings-storage.md#the-layers), [What a layer may do](../decisions/settings-storage.md#what-a-layer-may-do), [Artifacts and handles](../conductor.md#artifacts-and-handles), [The upgrade](../storage-schema.md#the-upgrade).

**Touches.** New `src/recipe_store.py` (a store module: it may run SQL) and a headless `src/agent/recipe.py` for the document and its checks; `src/database.py` (the migration); `src/engine/calls.py`, `src/engine/engine.py`; `src/settings_store.py`. `po/`. Tests, a migration test among them.

**Reuses.** `check_recipe`; `tools/handles.py`; `jsonschema`, already a dependency of the daemon.

**Out of scope.** Sub-recipes, success checks, trust on first use, branches and loops, the mixed form. A date type (**proposed** to wait; **kept** in step 4, row 1 of [Left open](#left-open)).

**Done when.** A test for each check, each refusing with words that name the field. Each call passes over the socket; a marked client may list and read and is refused the rest. A database at version 21 upgrades and keeps its data (corrected on 2026-12-02: WP-100 took 21).

**To settle before code.** Whether a marked command may read recipes (they may hold prompts; **proposed:** yes, as it may read sessions). Whether `recipes/put` from a command is right, or recipes are written by the window alone (**proposed:** Write, so `tureen recipe import` works). **Built (as built in step 4, 2026-12-04):** both as proposed (WP-113).

**Done on 2026-12-04** (`afb351e`). Two build rounds, a fresh reviewer (14 findings, all settled); the whole suite on GitHub. Both proposals taken. As built:

- **`src/agent/recipe.py`** (headless, nothing of the engine): `check`, `checked`, `fill(value, values, handle=None)`, `uses`, `values`, `layer`, `tightening`, `form`, `when_unattended`, `hidden`, `shown`. **`src/recipe_store.py`**, **`src/engine/recipes.py`**. The calls and the document are in [engine-protocol.md](../engine-protocol.md).
- **Unknown fields are refused.** Limits: 256 KiB, 100 steps, 50 variables, 100 choices, 100 tools, allowed models and roles, 32 levels, 50 findings.
- **Names are unique whatever their case** (an index on `casefold(name)`), NFC, no outer space.
- **The checks run for the profile of who loads:** the window's `agent`, a command's `cli`.
- **A step's args with no placeholder are checked against the tool's schema;** with one, after filling (WP-114).
- **`tightens.settings` marks each entry** `tightens` true or false: a setting with no direction (the calls at once, the reply's length) is replaced, not tightened. Whether the reply's length should only tighten is the user's.
- **For WP-114:** fill with a resolver in one pass, and give the player's calls a way past `Executor._check`'s `handles.resolve_text`, which would read a filled text again; `LooserValue` at a run's start becomes words; intersect `tools` with what the session has; handles assume a fresh session; apply `result`.
- **Seen, not this package's:** `test_own_calls` `RuleCallTestsOverSocket.test_a_rule_deleted_is_told…` fails about one run in five (a notice of setUp's add arriving after the test listens).

---

### WP-114. The recipe player

**Builds.**

- **A `RecipeKind`** in `runtime.APP_KINDS`. Its request names a stored recipe by id or carries a checked document, and gives the variables' values.
- **The steps form:** each step's arguments are filled from the variables and from earlier results' handles, and the call goes through the executor as a model's would: the same policy, approvals, limits and role resolution. No model is asked. A step that fails ends the run, naming the step.
- **The prompt form:** the prompt is filled and the agent's loop runs it, under the recipe's layer.
- **A step event for each step;** the run's metadata names the recipe and its version.
- **A file variable** is sent as bytes with the request and named by a handle, as step 3's commands send a file.
- **`result`:** a final answer that does not fit the schema makes the run end as failed, with the answer kept.
- **`whenUnattended`:** with nobody to ask, `refuse` refuses the call and carries on (a steps recipe then ends, since its next step lacks a result); `fail` ends the run at once.

**Reads.** [Recipes](../conductor.md#recipes), [Starting a run](../engine-protocol.md#starting-a-run), [Bytes](../engine-protocol.md#bytes), [WP-66 as built](step-2.md#wp-66-artifacts-and-handles), [WP-86 as built](step-3.md#wp-86-decide-and-image).

**Touches.** `src/agent/` (a player module), `src/runtime.py`, `src/engine/records.py`. `po/`. New `tests/test_recipe_run.py`.

**Reuses.** `Executor.run_calls` with calls the player writes itself; `handles.py`; the loop of WP-100; `tool_run.py` as the pattern for a kind that runs calls no model chose.

**Out of scope.** Steering a steps recipe. Running steps at the same time: they run in order.

**Done when.** A recipe saved from a scripted run replays the same calls with the same arguments and none to a model. A variable changes an argument. An approval pauses a step and its answer carries on, across a restart. A limit applies. Each `whenUnattended` value does what it says. A prompt recipe runs under a lowered turn limit.

**To settle before code.** Whether a call a steps recipe makes counts as "typed" for a command (**proposed:** no: the user did not type that call, the recipe's author did, so it is asked about as a model's is). **Built (as built in step 4, 2026-12-04):** as proposed (WP-114).

**Done on 2026-12-04** (`e5dec14`). Two build rounds, a fresh reviewer (no way past policy found; 7 findings settled); the whole suite on GitHub. The proposal taken. As built:

- **`src/agent/player.py`** (`RecipeKind`, kind `recipe`, its session's kind `agent`): `_Steps` and `_PromptLoop(AgentKind)`. The request is `{recipeId | recipeName | document, values}`; the daemon fills `document`, `recipe` (`{id, name, format, updatedAt}`), `tools`, `recipeLayer`, `namesAttachments`. `request.recipe_params` builds it. See [engine-protocol.md](../engine-protocol.md).
- **New on `RunKind`:** `begin(record, message, profile)` → `Begun`, `session_kind`, `steers(record)`. On the loop: `_round_ended`, `_answered`, `_limited`, `abandoned`, `tool_set`.
- **The executor's seam:** `write_calls(filled=True)` marks a call whose text is not read again (`resolve_refs` still runs); a model cannot set it.
- **Steps are named `step N: <tool's title>`;** the views show them as written.
- **A file variable's value is `attachment#k`,** the k-th file sent with the run.
- **A handle counts results stored by this run's steps;** the load check is an upper bound.
- **`whenUnattended`:** with nobody to ask a steps recipe's step fails under either value (the words differ); a prompt recipe's model goes on under `refuse`. `fail` also fails at a limit nobody can raise.
- **`result`** is checked on a plain ending only; another completion carries `resultChecked: false`. A steps recipe's answer is its last step's text.
- **Sizes:** `values` 64 KiB, `document` 256 KiB, refused before anything is stored.
- **For WP-116:** failure codes `error`, `rejected`, `refused`, `nobody`, `unanswered`, `invalid`, `limit`, `result`, with `metadata.step`; `--yes` is read before a recipe's tightened approval, by design; a prompt recipe sends no `format`.
- **For WP-115:** a steps recipe takes no message: hide the composer.

---

### WP-115. Recipes in the window

**Builds.**

- **Save as recipe** on a finished run: its successful tool calls in order become steps; the user names it and marks which arguments become variables. Roles are saved empty.
- **A new recipe from a prompt:** the tab's task, tools and limits saved as the prompt form.
- **The list** of recipes in the Agents section, with run, rename, delete, export and import.
- **Recipe mode in the tab:** a form with a row for each variable by its type, the roles to bind, and Run.
- **Import** shows what the checks found, and what the recipe would tighten, before it is stored. A bad file is refused in words.

**Reads.** [Recipes](../conductor.md#recipes), [UI](../conductor.md#ui), [Phases](../conductor.md#phases).

**Touches.** `src/widgets/agent_view.py`, a new `src/widgets/recipe_form.py`, `src/widgets/history_sidebar.py` or the section, `src/export.py`. `po/`. New `tests/test_recipe_view.py`.

**Reuses.** `setting_rows.py`; `decision_form.py` as the pattern for a form from data; the file dialogs of the export.

**Out of scope.** An editor for a recipe's steps beyond naming variables: the JSON is exported, edited and imported. Sharing.

**Done when.** On Broadway: a run is saved and appears in the list; it runs with other values; a file variable takes a file; export then import gives the same document; a file with a looser limit, an undeclared variable or hidden Unicode is refused with the reason shown.

**Done on 2026-12-04** (`b4506e3`). Two build rounds, a fresh reviewer (15 findings settled); the whole suite on GitHub. As built:

- **`src/agent/saving.py`** (headless): a run's calls as steps (`steps_document`, `made_by`, `written_placeholders`, `takes_role`, `read_number`), a task as a prompt (`prompt_document`, `placeholders`). **`widgets/recipe_form.py`**, **`recipe_dialogs.py`** (`SaveDialog`, `ImportDialog`), **`recipe_list.py`** (`RecipeList`). `AgentTab(recipe=, checked=)` is recipe mode. `export.read_recipe`, `recipe_json`, `recipe_file_name`. `src/sent_files.py` for the cli and the window.
- **The list is a "Recipes" section of the Agents sidebar,** there while a recipe exists; Import is a button in the sidebar's header.
- **Only a whole argument value becomes a variable.** A handle no kept step made, or a literal `{{word}}` a model wrote, must be made a variable or the run cannot be saved. A run fixed steps filled is not saved again.
- **A recipe's tools only narrow in the window too** (the lead, at review): one it needs that is off is said, Run is off, nothing switches it on. All of Tureen's tools are on by default, so this bites only with outside tools: step 5's. (Corrected on 2026-12-04: outside tools are step 6's, the MCP client.)
- **A prompt recipe needs the role `orchestrator` bound:** the player takes no target. The form has its picker and Run is off without one.
- **A role chosen on the form is the session's,** not this run's alone.
- **Run reads the recipe again;** one changed since it was shown is shown again, not run.
- **Not built:** Run again from history (a recipe's session reopens as a plain Agents tab); the Recipes section is not narrowed by the sidebar's search.
- **The tests switch the kit's tools on through the tab's hidden switches,** a route no user has: running a recipe in an existing session does not exist.

---

### WP-116. `tureen recipe`

**Builds.**

- **`tureen recipe list`,** **`show NAME`,** **`run NAME|FILE --var k=v`,** **`import FILE`,** **`export NAME [-o FILE]`.**
- **`run --explain`** prints what would run and asks nothing: the steps with the variables filled, or the prompt; the tools, the limits, the roles and what is not bound.
- **A missing or mistyped variable** is exit 2, naming it. A file variable is `--var name=@PATH`.
- **`run` takes** `--yes`, `--save`, `--ask-window`, `--json`, `--trace`; `--no-log` is refused.
- **Documentation:** `documentation/command-line.md`, the man page and completion (recipe names through the helper); a section on running a recipe from cron and from a systemd timer, with `--ask-window` and `whenUnattended` explained.

**Reads.** [Commands](../tureen-cli.md#commands), [What others do](../tureen-cli.md#what-others-do), [WP-91 as built](step-3.md#wp-91-completion-man-page-and-documentation).

**Touches.** New `src/cli/recipe.py`, `src/cli/names.py`, `src/cli/complete.py`, `data/completions/`, `data/tureen.1`, `documentation/`. `po/`. New `tests/test_cli_recipe.py`.

**Reuses.** `approver.run`; `cli/files.py`; `tureen run`'s printing.

**Out of scope.** Editing a recipe from a command. Real cron or lingering, which stay unmeasured (D6, D11): the documentation says what is known and what is not.

**Done when.** Each command passes in words and `--json`; `run` of a name and of a file; `--explain` starts no run; a missing variable gives 2; a marked command may list and show only.

**Done on 2026-12-04** (`f6e7132`). One build round, the lead's review; the whole suite on GitHub. As built:

- **`src/cli/recipe.py`**; `cli.run.recipe_ending`; `runner.step_lead`; `complete` kinds `recipes` and `variables RECIPE`. Headless helpers moved from `widgets/recipe_form.py` to `agent/recipe.py` (`steps_of`, `roles_used`, `run_tools`, `type_words`, `form_words`, `value_words`).
- **`run`'s argument is a file** when it is one, ends in `.json` or holds a path separator; `--file` and `--name` force it. A kept recipe is sent by id, a file's document carried and not kept.
- **Before sending:** `--no-log`, the checks' findings, a tool that is off, a prompt recipe's unbound orchestrator, each 2.
- **`--explain` exits 0 when it could run and 2 when not.** `export` and `--explain` are Read calls, so a marked command may use them; `import --dry-run` is a Write call and is refused it.
- **Statuses:** `invalid` and `result` are 1 for a recipe (they are 2 elsewhere); a limit 4, with "Its result was not checked"; a refused or unanswered step 3.
- **No `--host` or `--model`:** the player takes no target.
- **Not checked here:** the zsh and fish completion scripts (neither shell is in the sandbox). Cron, a timer while logged out and lingering are unmeasured, and the documentation says so.
- **For the closing:** `recipes/check` lists a setting whose value equals the one below it ("Ask Every Time, was Ask Every Time") under Changes; a `result` of `{"type": "string"}` refuses a plain reply, since the answer is read as JSON.

---

### WP-117. `decide`'s criteria

**Done on 2026-12-02** (`1e7b2fa`), **ahead of step 4, on step 3's branch, at the user's word.** WP-92's real requests showed that a host refuses a `noul` question that says nothing of what is asked ("Noul question must have criteria or instructions"; OpenRouter, two decision models).

**What the three shapes were, and are.** The package as first written supposed the tool's `criteria` did not reach the host. It does:

- **The tool** takes a question's `criteria`, a string: what is asked.
- **The run** (`decision_run.py`) sends it as the question's `instructions`, System One's name for what is asked. System One's own `criteria` are a `choice`'s options and a `score`'s levels; a `noul` and a `box` take none.
- **The form** has an Instructions entry for each question, and stores it as `instructions`.
- **Only the command had no place for it.** So nothing of the tool, the run, the form or a stored decision changed.

**Built.** `tureen decide --criteria NAME=TEXT`, once for a question of any type: the question's `criteria` in the tool's arguments. The text is all after the first `=`. Bad arguments, in words, with nothing sent: criteria that do not read, that name a question no `--question` gives, or given twice for one. The completion scripts, the man page and `documentation/command-line.md` have it. Five strings, in all 14 catalogues.

**Proved.** Tests in `test_cli_files.py` (the host is sent `instructions`; each bad argument). One real request, with the user's go-ahead: `~typesafe/jev-latest` on OpenRouter answered `damaged: 0.97` and `tone: annoyed` to the question it had refused (`tools/real_cli_jev_criteria.out`). Whole suite: 3181 tests, 14 skips, the 3 layout failures, and once `test_cli_collections`' hangup test counting one cancelled job where it expects two, which passed twice when its file was run again: a test of WP-90 that depends on timing.

**Left.** The tool says `criteria` where the form and System One say `instructions`, and System One uses `criteria` for another thing. Renaming either would change the tool's schema or what a stored decision holds; nothing asks for it. A choice's option cannot be given its description from the command.

---

### WP-118. Closing step 4

**Builds.**

- **A measurement, with the user's go-ahead and the user's choice of model:** an agent run against the real Tureen tools on the small local models already installed, and on one larger host if the user names it. What is written down: whether the model calls tools in the right shape, how many turns a simple task takes, where it gets stuck. **The builder loads no model without being told which; a large model has ended the desktop session before.**
- **Documentation:** `documentation/` pages for agent runs and for recipes.
- **The pages say what was built:** each package's "Done on" note here; conductor.md, the command line's page, the engine protocol and the schema brought into line; every row of "Left open" closed or kept.

**Done when.** The measurement is on this page. The link check is clean. The suite, `ruff` and `mypy` are clean.

**Done on 2026-12-04** (`9e3aebf` for the documentation and the one fix; the measurement and the pages are not in git). The link check: 1979 links, none broken. The suite on GitHub for `f6e7132` passed whole; `ruff` and `mypy` clean.

**The documentation half, built on 2026-12-04** (not yet committed; the lead commits). As built:

- **User pages:** `documentation/agents.md` (the Agents section: the tools, a run and its timeline, steering, pause and stop, the approval card and its options, a role's question, the limits and their card, cost and context, summarising, stuck runs, the session's Roles, Models and Asking, the history, notifications, who may answer, the Activity window, links and desktop actions, what is not built) and `documentation/recipes.md` (the two forms, variables, Save Run and Save Task as Recipe and what cannot be saved, the form, import and export and what the checks refuse, what a recipe may change, `result` and `whenUnattended`, format 1 field by field with an example of each form, the sizes, what is not built). Linked from `documentation/README.md`, and cross-linked with `command-line.md` (`run`, `recipe`, scheduling); `chats.md`'s navigation names the fifth section.
- **The fix from WP-116's note:** `recipes/check` still lists a setting whose value is the one below it; both presenters now leave it out of Tightens and Changes (`recipe_form.tightens_rows`, which the form and the import dialog share; `cli/recipe.py`'s `tightens_lines`), and `--explain`'s table says "set by the recipe" without "was" for it. No string changed. Tests: `test_recipe_view` (one changed, one new), `test_cli_recipe` (one new).
- **The plan's pages:** as-built sections in [engine-protocol.md](../engine-protocol.md#as-built-in-step-4-2026-12-04-the-agents-run), [tureen-cli.md](../tureen-cli.md#as-built-in-step-4-2026-12-04) and [gnome-desktop-integration.md](../gnome-desktop-integration.md#as-built-in-step-4-2026-12-04); dated notes in conductor.md, storage-schema.md (versions 21 and 22) and [settings storage](../decisions/settings-storage.md). Walk-through 7 of the protocol showed a notification sending an answer; a note says it only opens the window. The recipe calls were missing from the protocol's table of who may call what.
- **The proposals on this page** are each marked where they stand: built as proposed, built otherwise, or kept in [Left open](#left-open) (row 16).
- **The link check:** no tool for it was found from steps 2 and 3. A script in the scratchpad reads every relative link and its anchor (GitHub's rules for a heading's anchor, and `<a id>`), over `documentation/` and `docs/new-features/`.

### The measurement

**Made on 2026-12-04** by the lead, with the user's go-ahead for two hosts: the model already loaded on LM Studio (`google/gemma-4-e2b`, loaded with a context of 32768; nothing was loaded) and one free model on OpenRouter (`nvidia/nemotron-3.5-lightning:free`, from the test key's file, cost 0). `tools/real_agent.py` runs `tureen run` four times through `cli.main` in temporary folders against a daemon of its own (`tools/real_agent_daemon.py`, which lets through only the named server and model, 30 requests at most); the outputs are `tools/real_agent_lmstudio.out` and `tools/real_agent_openrouter.out`. 9 and 12 model requests were sent. Every run ended with status 0.

| Task | `gemma-4-e2b` (LM Studio) | `nemotron-3.5-lightning:free` (OpenRouter) |
| --- | --- | --- |
| Call `list_models`, say how many (one tool offered) | 2 turns, the call well formed, the count right; 1.3 s; 1246 tokens in | 2 turns, right; 2.3 s; 1716 in |
| "17 + 25", every tool offered, none needed | 1 turn, "42", no call; 2062 tokens in | 1 turn, "42", no call; 3098 in |
| "Use `generate_text` to write a poem" (no role bound, no model named) | 2 turns: called it with a prompt alone, was told the role `writer` is not bound and to name a model or call `list_models`, and **stopped to ask the user** which model | 4 turns: the same refusal, then `list_models`, then `generate_text` with the model it listed; the poem |
| `list_models`, then `generate_text` with a model it listed | 3 turns, both calls well formed (`model: {host, name}`), the sentence; 3.0 s | 3 turns, the same; 8.2 s |

What it shows:

- **Both models write calls in the right shape,** `generate_text`'s nested `model` object among them, and neither called a tool it did not need.
- **A simple task takes one turn more than its calls.** Nothing was stuck, no limit was reached, no summary was made.
- **The small model does not recover from a tool's refusal by itself:** told in the result what to do next, it asked the user. The larger one did what the result said. The refusal's words are enough for a model that follows them; a role bound to a model avoids the detour.
- **The system prompt and the tools' schemas are the cost of a turn:** about 1250 tokens with one tool and 2060 with all of Tureen's on LM Studio's count, 1700 and 3100 on OpenRouter's, before the task. Against a context of 32768 that is 6 %; against a 4096-token context it would be half.
- **The cost line** was printed for OpenRouter (0 USD) and not for LM Studio, as built.
- **Not measured:** an approval answered with a real model in the loop, a long run to a summary or a limit, the small models in the local snap (not asked for), the window.

---

## Left open

**Gone through on 2026-12-13, for [WP-239](step-9.md#wp-239-closing-step-9).** The last column says where each row stands as step 9 closes: closed, kept (it stands as written, to be taken up when wanted or when the user says) or later.

Gone through row by row on 2026-12-04 (WP-118). Rows 1 to 16 are step 4's own from the start; rows 17 on were opened by step 4's packages, from their "Done on" notes and the two stops.

| | What | Where it goes | 2026-12-04 | At step 9's close |
| --- | --- | --- | --- | --- |
| 1 | The mixed recipe form (a prompt with some steps fixed); sub-recipes; success checks; trust on first use; branches and loops; a date variable. | Later. Success checks need step 7's command tool. | **Kept.** Steps and a prompt were built (WP-113, WP-114). **Noted on 2026-12-05:** success checks stay later; [step 7](step-7.md#left-open) builds the command tool they need. **Decided on 2026-12-11:** a prompt recipe for the New Agent, with a check by a command ([WP-230](step-9.md#wp-230-a-recipe-for-the-new-agent), [WP-231](step-9.md#wp-231-a-recipes-check)); the rest stays later. **Built on 2026-12-12** (`43a0392`, `0373972`): a recipe for the New Agent and a check by a command. The mixed form, sub-recipes, trust on first use, branches, loops and a date variable stay later. | **Closed**, the New Agent's recipe and the check; later, the rest. |
| 2 | The "New Agent" preset, the working folder and `environment`. | Step 7. | **Kept.** The preset mechanism is built (WP-102); the record's `folder` and `environment` are taken and unused. **Placed on 2026-12-05:** [WP-171](step-7.md#wp-171-folders) (the folder), [WP-180](step-7.md#wp-180-the-new-agent) (the preset). The request's `environment` stays unused. | **Closed**; `environment` kept unused. |
| 3 | Tools from outside servers in a run, and their panel. | Step 6. | **Kept.** A recipe's tools only narrow; that bites only once outside tools exist (WP-115). **Placed on 2026-12-04:** [WP-158](step-6.md#wp-158-outside-tools-in-runs). | **Closed.** |
| 4 | Outside clients' runs in the timeline and the Activity window; their approval cards. | Step 5. | **Kept.** The Activity window lists origin `cli` only (WP-112). **Cut on 2026-12-04:** [WP-136](step-5.md#wp-136-tureens-card-for-an-outside-call) and [WP-138](step-5.md#wp-138-outside-clients-in-the-record); in the Activity window, not the Agents timeline. | **Closed.** |
| 5 | Proving a client is the window (decision 12 narrows who may answer and does not prove it). | Step 5. | **Kept.** **Decided on 2026-12-04:** not proved; the door decides ([WP-131](step-5.md#wp-131-the-door)). | **Closed.** |
| 6 | `compare` and `converse` tools. | Later, as Conductor has it. | **Kept.** | **Later.** |
| 7 | Approve with edits. | Not in the first version. | **Kept.** The card shows the arguments read-only (WP-104). | **Later.** |
| 8 | A typed `write` or `execute` call from a command (WP-82's note). | With the first such tool, step 6 or 7; the user's. | **Kept.** **Decided on 2026-12-04 for outside tools:** typing the call is the approval ([step 6, decision 6](step-6.md#decided-on-2026-12-04)). Step 7's tools are still to decide. **Decided on 2026-12-05 for the OS tools:** typing the call is the approval for all of them, `shell` included; the blocked list still refuses ([step 7, decision 6](step-7.md#decided-on-2026-12-05)). | **Closed.** |
| 9 | A time limit for a run: the limit's question names one and no setting exists. | When wanted. | **Kept.** The user's pages say it is not built. | **Kept.** |
| 10 | Whether a model may pass on what a person attached (step 3's row 17). | Not decided; the user's. | **Kept.** | **Kept.** |
| 11 | Settings export and import. | Still not placed in a step. | **Kept.** A recipe's own export and import were built (WP-115, WP-116). **Placed on 2026-12-11:** [WP-227](step-9.md#wp-227-the-settings-file-and-its-export) to [WP-229](step-9.md#wp-229-export-and-import-in-the-window-and-the-command). **Built on 2026-12-12** (`7bc4564`, `dad7d5d`, `5856e92`). **Closed.** | **Closed.** |
| 12 | Roles the user adds. | When a page says how they are made. | **Kept.** Completion already offers them (WP-105). | **Kept.** |
| 13 | Tau's two steering queues; `--continue` for `tureen run`; a summary form of `--json`. | When wanted. | **Kept.** | **Kept.** |
| 14 | A tool's inner text streamed into its card, and models side by side shown as subagents (C3). As built in WP-68 a tool's model call is flat in the log. | With `compare`, later. | **Kept.** | **Later.** |
| 15 | Real cron, SSH and lingering for `tureen run` and `tureen recipe run` (D6, D11). | Measured first. | **Kept.** `documentation/command-line.md` says what is known and that these are unmeasured (WP-116). | **Kept.** |
| 16 | The names and shapes marked **proposed** on this page and on the pages it links to. | Settled by the lead at the start of the package that needs each. | **Closed** for this page: each proposal is marked built as proposed, built otherwise, or kept (rows 1, 12, 13 and 32). Proposals on the linked pages that step 4 did not need stay where they are; those it built carry an "As built in step 4" note there. | **Closed.** |
| 17 | Who may change a session's settings: any unmarked command may set its roles, its narrowing and a looser Asking by its id (`sessions/update`, `sessionSettings`, the session's own role calls); it cannot widen the allowed models (WP-105, WP-108). | The user's; before step 5's bridge. | **New.** **Decided on 2026-12-04:** a window, any session's; a command, a command's session's; an MCP client, none ([WP-131](step-5.md#wp-131-the-door)). | **Closed.** |
| 18 | No context check, no warning and no summary before a request, for a host that reports no context size: Inference Manager and a plain OpenAI-compatible host (WP-106). | When such a host gives one, or a setting for it; the user's. | **New.** Said in `documentation/agents.md`. | **Kept.** |
| 19 | The question's notice names neither the session nor its command (the stop after WP-112). | When wanted. | **New.** **Noted on 2026-12-06:** [step 8's first stop](step-8.md#stop-and-look) has the user try step 4's notices on a real desktop; this row is looked at again with what they report. | **Kept.** |
| 20 | From a cold start, a notice's Open on a command's run opens the main window behind the Activity window, with an empty chat tab (the stop after WP-112). | When wanted. | **New.** **Noted on 2026-12-06:** as row 19. | **Kept.** |
| 21 | Times are said differently on the terminal ("until 20:15:09") and on the card ("Answer by 08:15:09 PM") (the stop after WP-112). | When wanted. | **New.** | **Kept.** |
| 22 | Titles cut at 30 characters in the Activity window's list; a terminal's "answered elsewhere" line keeps its old place (the stop after WP-112). | When wanted. | **New.** | **Kept.** |
| 23 | Running a recipe in an existing agent session: a recipe runs in a tab of its own (WP-115). | The user's. | **New.** Said in `documentation/recipes.md`. | **Kept.** |
| 24 | `--host` and `--model` for `tureen recipe run`, and a target for the player: a prompt recipe always uses the role `orchestrator` (WP-115, WP-116). | The user's. | **New.** Said in `documentation/recipes.md`. | **Kept.** |
| 25 | Whether a recipe's maximum reply length (`agent.max_output_tokens`), like `limits.parallel_tool_calls`, should only tighten: today a recipe replaces it (WP-113). | The user's. | **New.** **Noted on 2026-12-13:** left as it is by [step 10](step-10.md#left-open), row 1. With the automatic cap [WP-240](step-10.md#wp-240-the-output-cap-worked-out-for-each-model) plans there is no one number to be tighter than; a recipe's null is automatic. | **Kept.** |
| 26 | **Run again** from the history: a recipe's session reopens as a plain Agents tab; the Recipes section is not narrowed by the sidebar's search (WP-115). | When wanted. | **New.** Said in `documentation/recipes.md`. | **Kept.** |
| 27 | The zsh and fish completion scripts were not run: neither shell is in the build sandbox (WP-116). | On a machine with both, or in CI. | **New.** | **Kept.** |
| 28 | `RuntimeError: cannot schedule new futures after shutdown` is logged at a window's teardown in tests: a sidebar reload (`window_link._reload` → `history_sidebar.reload`) submits to a pool already shut down. The tests pass. | When the window's teardown is next touched. | **New.** Seen again in WP-118's run of `test_recipe_view`. **Placed on 2026-12-11:** [WP-221](step-9.md#wp-221-small-faults). **Built on 2026-12-12** (`e893d9a`). **Closed.** | **Closed.** |
| 29 | A stop exactly between two steps has no test of its own: `test_a_stop_while_a_step_finishes_ends_the_run_before_the_next` stops during a step whose tool ignores the stop (WP-114). | When a seam lets a test hold the run between steps. | **New.** | **Kept.** |
| 30 | A model chosen for a role on the recipe form is written as the session's own, so the session's later runs have it too, not this run's alone (WP-115). | The user's to judge. | **New.** Said in `documentation/recipes.md`. | **Kept.** |
| 31 | The chat tab's own answering code was not moved to `widgets/answering.py`'s `Answering`, which the Agents tab and the Activity window share (WP-112): two ways remain. | When the chat tab is next touched; the brief's "remove what you replace". | **New.** **Placed on 2026-12-11:** [WP-222](step-9.md#wp-222-the-chats-answering-onto-the-shared-code). **Built on 2026-12-12** (`c4b8490`). | **Closed.** |
| 32 | Whether the Agents tab gets an options sidebar, as the plan put the tool switches and the guard panel there; they are expanders in the tab's editor (the stop after WP-104). | The user's. | **New.** | **Kept.** |
| 33 | Smaller things the "Done on" notes left: every failed request is asked again once whatever its cause (a 401 too); the model a role resolved to is not stamped on the run; `allowedBy: answer` is on both the call asked about and a later one "for this run" let through; the closing's `limit` names the setting's value, not the turns reached after a raise; a steer in the instant before a stretch closes, and a pause asked during a round that ends in a question, are dropped; a box question in a decide card is drawn without its image; the summary's cap is not raised for a model that cannot switch thinking off; a terminal's run keeps the error for an unbound role (WP-100 to WP-107). | When wanted. | **New.** | **Kept.** |

## Related

- [Development plan](README.md), [step 2](step-2.md), [step 3](step-3.md), [agent brief](agent-brief.md), [lead prompt](lead-prompt.md), [source map](source-map.md).
- [Conductor](../conductor.md), [engine protocol](../engine-protocol.md), [command line](../tureen-cli.md), [GNOME desktop integration](../gnome-desktop-integration.md).
- [Sections, names and where tools run](../decisions/sections-names-and-tools.md), [process model](../decisions/process-model.md), [settings storage](../decisions/settings-storage.md), [agent engine: build or reuse](../decisions/agent-engine-build-or-reuse.md), [storage schema](../storage-schema.md).
