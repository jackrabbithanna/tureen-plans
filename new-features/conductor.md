# Conductor

Design written on 2026-11-24, revised on 2026-11-25. Nothing is built yet. The host types are those of [Multiple model providers](../multiple-providers.md); the tools wrap the [Decision](../decision-interaction-type.md) and [Image](../image-generation.md) interaction types, chat, and RAG collections.

The 2026-11-25 revision moved the MCP server to [its own plan](mcp-server.md) and the tool registry, policy and run model to the layers described in [New features: shared architecture](architecture.md), which the [OS agent](os-agent-computer-tools-use.md), the [MCP client](mcp-client.md) and the [command line](tureen-cli.md) also use. This page describes what Conductor adds: the Tureen tools, the agent loop, roles, recipes and the tab.

**One project.** This plan is one of seven that share an engine. A decision made here can change the other six, and a decision made in them can change this one. Read and revise it together with [the shared architecture](architecture.md), which lists [which decision touches which plan](architecture.md#how-the-decisions-connect).

## Summary

**Changed on 2026-12-02,** for [step 4](development/step-4.md#decided-on-2026-12-02). The section is called **Agents** and Conductor is a preset in it; there is one session kind and one run kind, `agent`. The model that runs the loop has a role of its own, `orchestrator`. Where this page says "Conductor section" or "Conductor tab", read the Agents section's tab. The wording below is kept as the record.

**As built in step 4 (2026-12-04):** WP-100 to WP-117 are built; each package's "Done on" note on [step 4's page](development/step-4.md) is the record, and the user's pages on agent runs and recipes are in `documentation/`. The notes marked "As built in step 4" below say where this page differs.

**As built in step 9 (2026-12-12 and 2026-12-13):** a prompt recipe for the New Agent, which gets its folder at each run ([WP-230](development/step-9.md#wp-230-a-recipe-for-the-new-agent)), and a recipe's check by a command ([WP-231](development/step-9.md#wp-231-a-recipes-check)); a recipe's tab split by a handle between the run and the form ([WP-237](development/step-9.md#wp-237-what-the-flatpak-showed)); and the order of a reply's calls where they meet (`c4605bb`). The paragraphs below that these changed carry a note of that date.

A Conductor run takes one prompt and chains Tureen's interaction types together. "Write a short fairy tale, check that it suits a six-year-old, and illustrate its three key scenes" becomes a text generation, a decision, and three image generations. Each step's output feeds the next.

Two modes share one engine:

- **Agent mode.** An *orchestrator* model gets the prompt and a set of tools. It answers with tool calls, Tureen runs them and returns the results, and this repeats until the model answers without a tool call. The model decides what happens next.
- **Recipe mode.** A finished agent run, or a hand-built list of steps, saved as a *recipe*. A recipe replays its steps in order, with `{{variables}}` filled in at the start, and needs no orchestrator. Recipes are linear in the first version. Branches and loops come later (see [Phases](#phases)).

The same tools are also offered to outside programs by the [MCP server](mcp-server.md) and to scripts by the [command line](tureen-cli.md). The same loop runs other tool sets too: the [OS tools](os-agent-computer-tools-use.md) and tools from [outside MCP servers](mcp-client.md).

Choose **New Conductor**. The tab holds:

- the prompt
- the orchestrator host and model (agent mode) or a recipe and its variables (recipe mode)
- the **roles** and the **allowed models**
- the guardrails

**Run** adds one run to the session. A run is a timeline of steps: the orchestrator's text, each tool call with its arguments, and each result in the widget its interaction type already uses (a text bubble, decision answer cards, images). Any step can be opened as a normal chat, decision or image session to keep working on it by hand. Conductor tabs and sessions get their own **Conductor** section in the header, with Drafts, Pinned and **Recent runs**, as the other sections have.

## Concepts

| Term | Meaning |
| --- | --- |
| Tool | One capability with a name, a description, a JSON Schema for its input, and one result shape. The same registry serves the orchestrator, the command line and the MCP server. |
| Run | One execution of a prompt (agent mode) or a recipe (recipe mode): its steps, artifacts, cost and outcome. |
| Step | One orchestrator turn, or one tool call and its result. |
| Artifact | A result kept in the run under a handle: `text#1`, `decision#2`, `image#3`, `passages#4`. Later steps refer to it by handle instead of copying it. |
| Role | A named job bound to a host and model: `writer`, `illustrator`, `judge`, `researcher`. Tools take a role rather than a host. |
| Allowed models | The whitelist: the hosts and models a run may use at all, for any role. |
| Recipe | A saved, linear list of tool calls with variables and handles, which replays without an orchestrator. |

## Architecture

```
            prompt                     other frontends on the same layers:
              │                        tureen CLI, MCP server (see architecture.md)
   ┌──────────▼──────────┐                         │
   │  Agent loop          │                         │
   │  (agent/loop.py)     │                         │
   │  Recipe player       │                         │
   └──────────┬───────────┘                         │
              │      policy: roles, allowed models, │
              │      approvals, limits              │
              └──────────────┬──────────────────────┘
                     ┌───────▼────────┐      ┌───────────────┐
                     │ Tool registry  │◄────►│ Artifact store │
                     │ (tools/)       │      │ (per run)      │
                     └───────┬────────┘      └───────────────┘
        ┌────────────┬───────┴──────┬────────────────┐
  generate_text    decide     generate_image   search_collection
        │            │              │                │
   Provider.chat  decision_run   image_run      KnowledgeService
                  .prepare +     .prepare +     .retrieve
                  Provider.decide Provider.generate_image
        └────────────┴──────┬───────┴────────────────┘
                     src/providers/*  (host differences stay here)
```

### Tool registry: `src/tools/registry.py`

The registry is [shared](architecture.md#tools); the Tureen tools below are one of its sources (`src/tools/tureen.py`). Each tool is a small class:

```python
class Tool:
    name: str                 # 'decide'
    title: str                # translated, for the timeline and approval card
    description: str          # untranslated, for the model
    input_schema: dict        # JSON Schema, object type
    kind: str                 # artifact kind it produces: 'text', 'decision', 'image', 'passages'
    def cost_class(self, args, ctx) -> str   # 'local' | 'paid'; read by approvals (other sources add read, write, execute, network)
    def run(self, args, ctx, cancel) -> ToolResult
```

`ToolResult` is the one result shape every tool returns:

```python
@dataclass
class ToolResult:
    artifact: str | None          # handle of what was stored, 'image#3'
    content: list                 # MCP content parts: {'type':'text',...}, {'type':'image','data','mimeType'}
    structured: dict | None       # machine-readable result (decision answers, passages)
    summary: str                  # short text the orchestrator sees (never base64)
    host: str; model: str
    cost: float | None            # where the host reports it
    elapsed_seconds: float
    error: str | None             # the words of a ProviderError/ValueError; is_error in MCP
```

**Changed on 2026-11-30.** `cost_class` goes away. A tool has `risk(args, ctx)`, which gives one of the five classes for a call: `read`, `write`, `execute`, `network`, `paid`. The class above is kept as the record.

The orchestrator gets `summary` plus `structured`. The timeline reads `content`. MCP clients get `content`, `structuredContent` and `isError`.

The registry gives the definitions in two shapes from one source:

- `wire_tools()`: OpenAI-style `{'type':'function','function':{name, description, parameters}}`, the form `tool_calling.parse_tools` checks and every provider already sends (`Capabilities.tools` is true for every type).
- `mcp_tools()`: `{name, title, description, inputSchema, outputSchema}`.

### Tool adapters

The adapters call the existing code. They don't copy it:

| Tool | Wraps | Notes |
| --- | --- | --- |
| `generate_text` | `Provider.chat` with `WireOptions` (`system`, `format`, `options`), checked through `Provider.check` | Not streamed to the orchestrator; the timeline still streams through `StreamDelivery`. A `schema` argument becomes `format`, and the reply is checked with `structured.validate_response`. |
| `decide` | `decision_run.prepare(context, host, settings, text, images, entry)`, then `connection.decide(...)` | Question limits, image formats and box support come from `decision_capabilities`, so a refusal says what the host lacks. |
| `generate_image` | `image_run.prepare(context, host, settings, prompt, references, entry)`, then `connection.generate_image(...)` | Ollama, LM Studio and generic hosts are refused through `image_generation.unavailable`, as in the tab. |
| `search_collection` | `KnowledgeService.retrieve(options, query, cancel)` (`src/knowledge.py`) | The collection is named by title or id; its saved embedding configuration supplies `config_id`, host and model. |

Busy models are reserved through `ModelUseRegistry.using` (`services.models`), as every other request is. Work runs on the worker pools in `services.py`, and the UI is updated with `GLib.idle_add`.

### Agent loop: `src/agent/loop.py`

The loop takes any tool set, so the OS agent uses it unchanged. Each step below is also sent as an event on the run's [event stream](architecture.md#runs-and-events), which the timeline reads. The events are AG-UI's ([engine protocol](architecture.md#engine-protocol), decided on 2026-11-27): the orchestrator's text is a message, each call is a tool call with its result, and models answering side by side are told apart by AG-UI's subagent events. **Step 10 (noted on 2026-12-13, planned and not built):** the loop is to read the log by owner ([WP-256](development/step-10.md#wp-256-the-loop-reads-the-log-by-owner)), so that an agent may start others inside its own run and speak to them as its tools: `spawn_agent`, `wait_agent`, `send_input`, `close_agent`, `list_agents` ([WP-257](development/step-10.md#wp-257-a-sub-agent-in-a-run), [WP-258](development/step-10.md#wp-258-talking-to-a-sub-agent-and-ending-one)). A child has its parent's tools and folders or fewer, the run's limits are the tree's, and a run ends when every agent of it has. A recipe may be run as one ([WP-261](development/step-10.md#wp-261-a-recipe-as-a-sub-agent)). An agent may also keep a plan ([WP-265](development/step-10.md#wp-265-a-plan-the-agent-keeps)), and a run may have a time limit ([WP-263](development/step-10.md#wp-263-a-time-limit-for-a-run)).

1. Build the messages: the orchestrator system prompt (the tool rules, the roles bound, the allowed models, the artifact handle syntax) and the user's prompt.
2. Send them with `wire_tools()` to the orchestrator model through `Provider.chat`.
3. When the reply has `tool_calls`, check them with `tool_calling.inspect_calls`. A malformed call, an unknown tool or a schema mismatch goes back to the model as an error result, so it can correct itself, and counts against the step limit.
4. Apply the policy to each valid call: resolve the role and model, check them against the allowed models, then approve (see [Guardrails](#guardrails)). A call that is waiting for approval pauses the run: the stretch of events ends with an interrupt, and the run waits in A2A's state `TASK_STATE_AUTH_REQUIRED` until it is answered ([specification](engine-protocol.md#approvals-and-questions)).
5. Run the approved calls. Independent calls in one round may run at the same time, up to the pool size. Store each result as an artifact.
6. Build the tool messages with `tool_calling.result_messages`, append them, and go to step 2.
7. Stop when the reply has no tool calls (status `complete`), a limit is reached (`limit`), the user stops it (`stopped`), or a request fails twice in a row (`failed`). On the wire these four are A2A's terminal states and AG-UI's endings; a reached limit is an interrupt the user may answer by raising it, not an ending (decided on 2026-11-27).

Rules from other engines worth building into the loop from the start ([Reference projects](references.md)):

- **How a turn ends.** A reply with tool calls continues the loop. A reply with text and no tool call ends it. A reply with neither gets one nudge ("use a tool or answer"), not an error. **Step 10 (noted on 2026-12-13, planned and not built):** a reply of reasoning alone that was cut off at its length ends the run today as a success with an empty answer; [WP-241](development/step-10.md#wp-241-a-reply-cut-off-as-it-reasoned) has the model told once, as for a call cut off, and the run fail in words if it happens again. On an Anthropic or a Gemini host the same rule holds: `max_tokens` and `incomplete` are a reply cut at its length ([WP-244](development/step-10.md#wp-244-the-anthropic-host-type), [WP-246](development/step-10.md#wp-246-the-gemini-host-type-chat)). **WP-241 built on 2026-12-13 (`e3024ca`):** an agent's run marks such a reply `again: cutReasoning`, tells the model once (`CUT_REASONING`) and fails with the code `length` on a second in a row, in words that name the cap sent; a chat's turn, a single response and a comparison's column fail at once with that code, and a model-to-model turn fails as it did, in the new words (it has no failure code).
- **Waiting for approval is a state of the log.** The call is stored before approval is asked. Approving resumes the loop, which runs any call that has no result; refusing stores a refusal as its result. Nothing waits in memory, so a restart loses nothing. See [Runs and events](architecture.md#runs-and-events).
- **Noticing a loop that is stuck.** OpenHands stops a run, with a status of its own, when over the last twenty events it sees the same call and result four times running, the same call and error more than three times (after one warning to the model at the third), three replies in a row with no tool call and no user message, or two calls alternating six times. A stuck run stops and says why; it does not count against the step limit silently.
- **Order.** Calls from one reply are stored in the order the model gave them, may run together, and their results are stored in that same order. **Step 9 (noted on 2026-12-13):** still so, and the executor now keeps the calls' order where they meet (`executor._waits_for`, `c4605bb`, in place of step 7's same-path rule). Up to `limits.parallel_tool_calls` of a reply's calls run at once; a call waits for an earlier call of the reply that has not ended where one of the two changes files and their paths meet (the same path, or a folder of one holding a path of the other), and where one of the two is a command or a git call that does more than read and the other is a file call, a command or a git call. Two reads, and calls that are no OS call, run side by side. A call that waits for an answer is not waited for by the calls after it ([left open](development/step-9.md#left-open), row 29).

Stop uses the existing `Gio.Cancellable` path. A stop cancels the orchestrator request and every tool request running at that moment.

**As built in step 4 (2026-12-04)** ([WP-100](development/step-4.md#wp-100-the-loop), [WP-101](development/step-4.md#wp-101-stuck-loops-steering-and-pause), [WP-106](development/step-4.md#wp-106-cost-and-context), [WP-107](development/step-4.md#wp-107-summarising)). The loop is `AgentKind` in `src/agent/loop.py`, run by the engine one stretch at a time; nothing is kept in memory between stretches, the messages being rebuilt from the log. Where it differs from the seven steps:

- **A turn is one request** to the orchestrator, and a step of the run named `turn N`. A retry after a failed request, the re-ask after a reply of reasoning alone and the nudge after an empty reply are each a turn. `limits.max_turns` (12) counts them; reaching it is the limit's question (**Allow More**, **Finish Here**), and with nobody to ask the run completes with the limit named. Calls are checked by the executor, not `inspect_calls`.
- **A run fails** when two requests in a row fail, whatever their cause. A failed reply is kept in the log and never sent back.
- **The system prompt** is a fixed part Tureen writes (the tool rules, the handle syntax, the roles bound, the models a call may name) then the editable part, the setting `agent.system_prompt` (English, not in Preferences), or a run's `system`.
- **Stuck loops** are read from the last 20 moves since the user's last message: `repeated_call` (one call with one result four times), `repeated_error` (the same with an error, the model warned once at the third), `monologue` (three replies that called nothing), `alternating` (A, B six times). The run completes, with `stuck` naming the rule and a note in words. A steering message resets them.
- **Steering and pause:** a message sent to a working run is the user's and read at the next safe point, between a round's results and the next request. Pause stops the run at its next safe point with a `tureen:paused` question; Continue carries it on.
- **Cost and context:** the orchestrator's replies report a cost where the host gives one or the model lists prices, so `limits.cost_budget` counts them. A request that would not fit the model's known context is not sent; the older part is summarised once by the same model under a fixed outline (a step named `summary`, not a turn), never between a call and its result; still too large, the run completes with `contextFull`. A warning shows from 80%. Each reply is capped at `agent.max_output_tokens` (4096). Thinking is off unless switched on. **Step 10 (noted on 2026-12-13, planned and not built):** the cap becomes automatic by default: the least of the model's own most for a reply, a quarter of the context it is loaded with and 32,768, with a flat 8192 only where neither of the first two is known; a number is a person's fixed cap and 0 sends none ([WP-240](development/step-10.md#wp-240-the-output-cap-worked-out-for-each-model)). A larger cap is counted in the context's measure, so the older work is summarised sooner. **Also planned for step 10, not built:** what the loop sends is kept the same bytes from one request to the next up to what is new, so that a host's prompt cache serves it, with cache markers where a host wants them ([WP-251](development/step-10.md#wp-251-prompt-caching-for-every-host-that-takes-it)); the context's measure uses a host's own count where it has a call for one ([WP-252](development/step-10.md#wp-252-exact-token-counts)); a model's reasoning is returned to the host that made it and left out after a summary ([WP-243](development/step-10.md#wp-243-reasoning-carried-between-turns)); and a host's own web search may be a tool of a session, asked about once for the run and counted against `limits.max_tool_calls` ([WP-254](development/step-10.md#wp-254-web-search-by-the-host)). A run on an Anthropic, a Gemini or an OpenAI host has no cost, so `limits.cost_budget` does not count it. **WP-240 built on 2026-12-13 (`1353a57`),** as planned but for one figure: the summary's own request is capped at the smaller of the run's cap and an eighth of the context, not a quarter, since with a quarter for both no run on a context of 131,072 or less would have summarised (the user's, the same day).
- **Not built:** a time limit; Tau's two steering queues; a tool's text streamed into its card.

### Artifacts and handles

Every tool result is stored in the run under the next handle of its kind (`text#1`, `image#2`, ...). Arguments refer to artifacts two ways:

- **In text:** `"Illustrate this scene: {{text#1}}"`. Before the call runs, the handle is replaced with the artifact's text: a text reply, a decision's answers as short JSON, or passages joined as the RAG prompt joins them (`knowledge.augmented_messages`).
- **As a value:** `{"ref": "image#2"}` wherever a tool takes images (`decide.images`, `generate_image.references`). The bytes never pass through the orchestrator.

Handles can also take a path to part of an artifact: `{{decision#3.answers.age_fit.answer}}`, `{{passages#4.hits[0].text}}`. An unknown handle is an argument error returned to the model. The orchestrator only ever sees `summary` plus the handle, never base64, so a run stays cheap in tokens even with many images.

**As built on 2026-12-02 (WP-86).** In a `tool` run, the call the run was started with may also name what was attached to the run's starting message: `attachment#k` is the k-th `tureen:artifact/` part of that message, counted from 1 in the message's order, as a value (`{"ref": "attachment#1"}`) or in text (`{{attachment#1}}`); in any other kind of run, where a call is a model's, it is an unknown handle. A `tool` run's result lists the URL of every artifact its tool stored as `artifactUrls`.

### Roles and allowed models

Role binding and model choice combine three things:

1. **Allowed models.** A list of host + model pairs, or a whole host ("any model on LM Studio"). Kept as a global default in the [settings store](architecture.md#settings), overridable per tab and per recipe. Empty means *any configured host* (corrected on 2026-11-28: decided otherwise in the [settings inventory](settings-inventory.md#findings); no rows means nothing allowed, and "any configured host" is a row written by default for `tab`, `cli` and `agent`), which is not the default for the [MCP server](mcp-server.md#policy-for-outside-clients).
2. **Roles.** The tab binds roles to an allowed model. The built-in roles are `writer`, `judge`, `illustrator` and `researcher` (embedding search), and users can add their own. Each tool takes `role`, which defaults to its natural one.
3. **Models named in the prompt.** The orchestrator can call `list_models` (limited to the allowed models) and pass `model: {"host": "...", "name": "..."}` instead of a role. "Write with qwen3 on LM Studio" therefore works without binding anything, provided that model is allowed.

How a call is resolved:

1. An explicit `model` that is allowed is used.
2. An explicit `model` that is not allowed is refused with an error the model can read ("not in allowed models; choose one of ...").
3. Otherwise the call's role binding is used.
4. A role with no binding pauses the run and shows a host and model picker, limited to allowed models of the right kind (decision, image, chat or embedding). The choice can be remembered for the rest of the run or saved to the tab.

**As built in step 4 (2026-12-04)** ([WP-105](development/step-4.md#wp-105-roles-allowed-models-and-guardrails)). Five built-in roles: `writer`, `judge`, `illustrator`, `researcher` and `orchestrator` (chat, the loop's model). No role can be added yet. A role with no model asks a `tureen:question` ("Model needed") whose answer is a host, a model and "for this run" or "for this session"; with nobody to ask it stays an error the model reads. The orchestrator role itself is not asked about: a run with no target and no binding fails in words. The order of the check: switched off, fixed refusals and deny rules, the limit, then the role's question, then approval. A session's own bindings and narrowing are set in the tab's Roles and Models expanders (`roles/set`, `allowedModels/set` with `contextId`); the profile's in Preferences.

### Recipes

A recipe is built from a run, or by hand:

```json
{
  "name": "Illustrated bedtime story",
  "variables": {"topic": {"type": "string"}, "age": {"type": "integer", "default": 6}},
  "roles": {"writer": null, "judge": null, "illustrator": null},
  "steps": [
    {"tool": "generate_text", "args": {"role": "writer", "prompt": "Write a bedtime story about {{topic}} for a {{age}}-year-old."}},
    {"tool": "decide", "args": {"role": "judge", "state": "{{text#1}}", "questions": {"suitable": {"type": "noul", "criteria": "Suitable for a {{age}}-year-old"}}}},
    {"tool": "generate_image", "args": {"role": "illustrator", "prompt": "Storybook illustration of: {{text#1}}"}}
  ]
}
```

- **Save as recipe** on a finished run takes its successful tool calls in order. It keeps their handles, keeps their arguments, and turns literal text that came from the prompt into variables the user names. Role bindings are saved empty by default, so a recipe can be shared without host details.
- Replay runs the same guardrails, approvals and role resolution as agent mode, so a recipe is never a way around them.
- A recipe can be exported and imported as JSON, as chats can.

**As built in step 4 (2026-12-04)** ([WP-113](development/step-4.md#wp-113-recipes-the-format-and-the-store) to [WP-116](development/step-4.md#wp-116-tureen-recipe)). The example above is the design's; format 1 differs. A document is a JSON object with `format` (1), `name`, `description`, `variables` (a list, each `{name, type, label?, default?, choices?}`, the type `text`, `number`, `yes_no`, `choice` or `file`), `roles` (each bound `{hostId, model}` or null), `settings`, `allowedModels`, `tools`, then `steps` (each `{tool, args}`) **or** `prompt` with an optional `system`, and `result` and `whenUnattended` (`refuse` or `fail`). Unknown fields are refused. **Save as recipe** keeps a finished run's successful calls in order; only a whole argument value becomes a variable, named, labelled and typed by its value, its present value the default (none for a file); a handle no kept step made, or a literal `{{word}}` a model wrote, must be made a variable or the run cannot be saved; a run whose steps were filled from a recipe is not saved again. A task is saved as a prompt recipe with its `{{name}}` placeholders as variables, its tools and the session's limits and asking. The engine's format and calls are in [the protocol](engine-protocol.md#as-built-on-2026-12-04-wp-113-recipes); a recipe's run in [WP-114's section](engine-protocol.md#as-built-on-2026-12-04-wp-114-a-recipes-run). **Step 9 (noted on 2026-12-13):** format 1 gained two fields and is still format 1, no release having read a recipe: `preset`, `"conductor"` (the default, never written) or `"agent"` ([WP-230](development/step-9.md#wp-230-a-recipe-for-the-new-agent)), and `check`, `{command, tries}` ([WP-231](development/step-9.md#wp-231-a-recipes-check)). The fields and their order are `recipe.FIELDS`; there is no schema file for recipes. **Save Task as Recipe…** in a New Agent's session writes `preset: "agent"`, the session's tools and no folder.

### Two kinds of recipe

**Decided on 2026-12-02:** step 4 builds two forms of the one format: fixed steps, replayed with no model, and a prompt with variables that starts an agent run under the recipe's limits, tools and roles. The mixed form waits. Variables are typed and a recipe is checked when loaded. Of goose's parts, sub-recipes, success checks and trust on first use wait; "what to do with nobody there" is `refuse` or `fail` and never `allow`, since a recipe may only tighten (my reading, not asked). The document is **proposed** in [WP-113](development/step-4.md#wp-113-recipes-the-format-and-the-store). **Step 9 (noted on 2026-12-13):** success checks were built in step 9, in Tureen's own form (below); sub-recipes and trust on first use still wait.

**As built in step 4 (2026-12-04):** both forms, as decided. A steps recipe runs with no model, each step through the executor as a model's call is (asked about, limited, never typed); a prompt recipe runs the agent's loop under the recipe's layer and needs `orchestrator` bound (the player takes no target). Of goose's parts, built: typed variables (no date), the checks when loaded (every variable used is declared and every one declared used, no default for a file, hidden Unicode refused, sizes bounded: 256 KiB, 100 steps, 50 variables), `result` (checked on a plain ending only; an answer is read as JSON, so a schema of `{"type": "string"}` refuses a plain reply), and `whenUnattended`. Not built: the mixed form, sub-recipes, success checks, trust on first use, branches and loops, a date variable, includes. **Decided on 2026-12-11, for [step 9](development/step-9.md#decided-on-2026-12-11):** a prompt recipe may ask for the New Agent; it is given a folder when it is run, never in the file, and may name a check command. A failed check is told to the model, which goes on in the same run, up to a number of tries the recipe names (1, at most 3); this is not goose's retry from the start. **Built in step 9 (2026-12-12).** A recipe for the New Agent ([WP-230](development/step-9.md#wp-230-a-recipe-for-the-new-agent), `43a0392`): `preset: "agent"` on a prompt recipe; the folder is given at each run and never kept in the file; `"agent"` with `steps` is refused. A check ([WP-231](development/step-9.md#wp-231-a-recipes-check), `0373972`): `check: {command, tries}`, only on such a recipe whose tools keep `shell`; `command` one line of at most 500 characters, never filled from a value; `tries` 1 to 3. The command runs in the run's folder as the run would complete, approved as any command. Where it fails, its output goes to the model as the user's words and the run goes on, up to `tries` times; the last failure, or a check refused, declined, not answered or not started, fails the run with the code `check`. A run with a check completes only when its last check passed: the endings that complete a run (stuck, the context full, a limit finished) run the check first. A command the blocked list would refuse, and a git line that would change a repository, are refused before the recipe is saved. The window has no editor for a check: it arrives by an import or a call. Still not built: the mixed form, sub-recipes, trust on first use, branches and loops, a date variable, includes, and a recipe of fixed steps with the OS tools.

goose has recipes too, and they are a different thing ([Reference projects](references.md)).

| | **Replayed steps** (this design) | **A prepared prompt** (goose) |
| --- | --- | --- |
| What is saved | The tool calls of a run, in order, with variables. | Instructions and a prompt with variables, the tools and model to use, and what a finished result must look like. |
| Who decides at run time | Nobody. The steps run as written. | A model, every time. |
| Strength | The same every run. Cheap: no orchestrator. Each step can be inspected before it runs. | Copes with input the author didn't foresee. Short to write by hand. |
| Weakness | Rigid. Anything unforeseen fails or needs branches. | Different each run. Needs a capable model. Costs an orchestrator's tokens. |

They are not rivals. A prepared prompt is how a task is first done; replayed steps are what it can be frozen into once it works. A recipe file could hold either, or a prompt with some steps fixed. Whether to have both is an [open question](#open-questions).

Whichever kinds exist, goose's format has parts worth taking:

- **Typed variables:** text, number, yes or no, date, a choice from a list, a file. Each is required, optional with a default, or asked for when the recipe starts.
- **Checked when loaded:** every variable used is declared and every one declared is used; a file variable can't have a default, so a shared recipe can't quietly read a file of its author's choosing; includes can't reach outside the recipe's folder; hidden Unicode characters are refused.
- **A required result:** a JSON Schema the final answer must match.
- **Success checks:** commands that must succeed after the run; on failure the run is retried from the start, a limited number of times. **Step 9 (noted on 2026-12-13):** Tureen's check does not retry from the start: the model is told what failed and goes on in the same run ([WP-231](development/step-9.md#wp-231-a-recipes-check)).
- **Sub-recipes:** a recipe may call others, each in its own run with its own tools. No nesting beyond one level, and a limit on how many run at once.
- **What to do when approval is needed and nobody is there:** stated in the recipe (refuse, fail, or allow), not left to a mode. goose fails a headless run that would need approval, and forces its automatic mode for scheduled ones.
- **Trust on first use:** a recipe from elsewhere, or one that has changed, is shown and confirmed before its first run.

Scheduled recipes need a scheduler in exactly one process, and the [daemon](architecture.md#process-model) is that process. But the daemon is not started at login and exits when its last client has gone (B10), so a scheduled recipe would fire only while Tureen is in use. Whether scheduling is worth having on those terms is the open question below.

### Storage

**Decided on 2026-12-02:** recipes are in the database, in a `recipes` table, each one JSON document with a format version; the `conductor_recipes` table below is not built. Agent sessions have the kind `agent`; whether they share a `conductor` kind is no longer open.

**As built in step 4 (2026-12-04):** as decided. One session kind, `agent`, for the window's runs, a command's and a recipe's; the run kinds are `agent` and `recipe`. The session's settings hold its preset (`conductor`), tools, system prompt and thinking. The `recipes` table is version 22 ([storage schema](storage-schema.md#recipes)); version 21 added the `orchestrator` role. None of the `conductor_*` tables below exists. **Step 9 (noted on 2026-12-13):** a recipe's run record has `preset`, filled by the daemon (`"agent"` for a recipe for the New Agent) and refused from a client; the request of kind `recipe` takes `folder`, `allowedFolders` and, from a command, `runGrants`, for such a recipe alone ([WP-230](development/step-9.md#wp-230-a-recipe-for-the-new-agent)).

A new schema version after 16, the current one, following `decision_store.py` / `image_store.py`:

| Table | Holds |
| --- | --- |
| `chats` (existing) | a Conductor session is a row with `kind` set to `conductor`, as every other session kind is; `conductor` is added to `history.CATEGORIES` and `workspace_section.KINDS` |
| `conductor_sessions` | per session: tab settings (orchestrator target, roles, allowed models, guardrails, tool set) |
| `conductor_runs` | session, mode (agent/recipe), prompt or recipe id + variables, status, total cost, started/finished |
| `conductor_steps` | run, ordinal, kind (orchestrator/tool), tool name, arguments as sent, approval outcome, result JSON, error, cost, timing |
| `conductor_artifacts` | run, handle, kind, data (text/JSON) or image blob as image runs store them |
| `conductor_recipes` | name, JSON body, created/updated |

Drafts use the existing `drafts.py` machinery.

These tables were designed before the re-architecture was decided, and are superseded in part. Decided on 2026-11-27: every interaction type is a run stored one way, so the run tables are shared by the whole app, the event log is the record, and the schema is designed fresh; they are named `runs`, `run_events` and `artifacts`, and a first design is in [Storage schema](storage-schema.md). Whether agent runs share the `conductor` kind is still undecided. See [Decisions: Re-architecture scope](decisions/re-architecture-scope.md#ra3-what-happens-to-stored-messages) and [Sections, names and where tools run](decisions/sections-names-and-tools.md#ui1-what-can-wait-and-what-must-not-be-assumed).

### UI

**Read with these, noted on 2026-12-02:** the section is Agents. The approval card shows the arguments read-only and offers the built answers (once, for this run, always, no, never) and Stop run; editable JSON was set aside on 2026-11-27 and "Skip" is the answer "no". A tool's text is not streamed into its card, and models side by side are not shown as subagents: as built in step 2 a tool's model call is flat in the log. The details are in [WP-103](development/step-4.md#wp-103-the-agents-section-and-its-tab) and [WP-104](development/step-4.md#wp-104-the-large-card).

**As built in step 4 (2026-12-04).** The Agents section (icon `tureen-conductor-symbolic`, **New Conductor** on Ctrl+Shift+C) has a sidebar of saved agent runs and, while a recipe exists, a Recipes list with Import Recipe in its header. The tab has no options sidebar: under the timeline its editor holds the task, the orchestrator's host and model, Thinking (for a model that can switch it off), and expanders for Tools, Roles, Models and Asking, then Run, Stop, Discard Draft, **Save Run as Recipe…** and **Save Task as Recipe…**. While a run works: a message entry for the orchestrator, Pause and Continue, and the spending against the budget. The approval card shows the tool, its class in words, the address, the model and host, the arguments read-only, when it must be answered by, a button for each option offered (**Allow Once**, **Allow for This Run**, **Always Allow** or **Always Allow This Site**, **No**, **Never Allow**) and **Stop Run**; an always-ask call offers **Allow Once** and **No**. Open as Chat, Decision or Image is on a step's card. A command's runs are shown in the Activity window, from the main menu. A recipe runs from a form in the tab (a row for each variable by its type, the roles to bind, what it tightens). The user has not yet looked at the tab on a real display. **Step 9 (noted on 2026-12-13):** a recipe for the New Agent's form has the New Agent's folder picker, and Run needs a folder chosen, which goes with the run and is kept nowhere ([WP-230](development/step-9.md#wp-230-a-recipe-for-the-new-agent)). What the recipe changes says that it works in a folder you choose, and, with a check, the command that runs when the run ends. A recipe's tab is split by a handle (`agent_view.RecipeSplit`): the run above, given at least half of the height to begin with, the form and the folder picker scrolling together below, Run and Stop always in view ([WP-237](development/step-9.md#wp-237-what-the-flatpak-showed), `311975d`).

- **Conductor section** in the header, with an icon in `src/icons/scalable/actions/` (`tureen-conductor-symbolic.svg`). The keyboard shortcut is still to be chosen.
- **Timeline:** orchestrator text in the AI bubble (`bubbles.py`). Each tool step is a card with its title, role, host and model, collapsed arguments, then the result in its own widget: `widgets/decision_answers.py` for decisions, the image run widgets for images, passage lists as in the RAG view.
- **Approval card:** shows the tool, the resolved host and model, whether it is paid, and the arguments as editable JSON (validated against the tool's schema), with **Run**, **Skip** (returns "skipped by user" to the model) and **Stop run**.
- **Roles and allowed models panel** in the options sidebar.
- **Open as session:** a text step opens a chat with that prompt and reply; a decision step opens a decision session with its state and questions; an image step opens an image session with its prompt and settings. These reuse the existing session store calls.

What Newelle's chat view shows about drawing a run in GTK ([Reference projects](references.md)):

- **Streaming text.** The worker thread keeps only the latest text under a lock and asks the main loop to draw once, however many pieces arrive. The main loop then reveals the new text a slice at a time every 30 ms, and all at once when animations are turned off in the desktop's settings. A counter that goes up on Stop or Regenerate makes late results from an old request drop out.
- **Tool calls in the timeline.** The calls of one step sit in one expander, with a spinner and the running tool's icon in its header. When a call needs approval the expander opens, scrolls into view, and a notification is sent if the window isn't focused.
- **Long conversations.** It loads the last ten messages and more on scrolling, in a `Gtk.ListBox`, at the cost of several hundred lines of scroll bookkeeping. A `Gtk.ListView` over the run's events is the thing to try first.
- **What not to copy.** It parses the whole reply again on every update to find code blocks, tables and tool calls. Tureen's events already say what each piece is.

## Tool schemas, version 1

`role` and `model` are common to every tool except `list_models`:

```json
"role":  {"type": "string", "description": "Role whose bound model does this, such as writer or judge."},
"model": {"type": "object", "description": "A specific allowed model, from list_models; overrides role.",
          "properties": {"host": {"type": "string"}, "name": {"type": "string"}},
          "required": ["host", "name"], "additionalProperties": false}
```

### `generate_text`

```json
{
  "type": "object",
  "properties": {
    "role": {"$ref": "#/$defs/role"}, "model": {"$ref": "#/$defs/model"},
    "prompt": {"type": "string", "minLength": 1, "description": "The request. May hold {{handle}} references."},
    "system": {"type": "string"},
    "images": {"type": "array", "items": {"$ref": "#/$defs/ref"}, "maxItems": 8},
    "schema": {"type": "object", "description": "JSON Schema the reply must match."},
    "temperature": {"type": "number", "minimum": 0, "maximum": 2},
    "max_tokens": {"type": "integer", "minimum": 1}
  },
  "required": ["prompt"],
  "additionalProperties": false
}
```

Result: a `text#n` artifact. `structured` holds the parsed JSON when `schema` was given.

### `decide`

```json
{
  "type": "object",
  "properties": {
    "role": {}, "model": {},
    "state": {"type": "string", "minLength": 1, "description": "What to judge. Usually {{text#n}}."},
    "images": {"type": "array", "items": {"$ref": "#/$defs/ref"}},
    "questions": {
      "type": "object", "minProperties": 1,
      "additionalProperties": {
        "type": "object",
        "properties": {
          "type": {"enum": ["noul", "choice", "score", "box"]},
          "criteria": {"type": "string"},
          "options": {"type": "array", "items": {"type": "object",
                       "properties": {"name": {"type": "string"}, "description": {"type": "string"}},
                       "required": ["name"]}},
          "levels": {"type": "array", "items": {"type": "string"}, "minItems": 1, "maxItems": 10}
        },
        "required": ["type"]
      }
    }
  },
  "required": ["state", "questions"],
  "additionalProperties": false
}
```

The adapter turns this into the form `decision.parse_questions` reads. Result: a `decision#n` artifact. `structured.answers` holds, per question, the answer, probability and confidence, or the refusal or mismatch that the decision cards show.

### `generate_image`

```json
{
  "type": "object",
  "properties": {
    "role": {}, "model": {},
    "prompt": {"type": "string", "minLength": 1},
    "references": {"type": "array", "items": {"$ref": "#/$defs/ref"}},
    "aspect_ratio": {"type": "string", "description": "Such as 1:1, 16:9."},
    "count": {"type": "integer", "minimum": 1, "maximum": 4},
    "options": {"type": "object", "description": "Other settings the model lists; see list_models."}
  },
  "required": ["prompt"],
  "additionalProperties": false
}
```

Settings the model doesn't take are refused by `image_generation.check_request`, in the words the tab uses. Result: one `image#n` artifact per image.

### `search_collection`

```json
{
  "type": "object",
  "properties": {
    "collection": {"type": "string", "description": "Collection title or id, from list_models(kind: collections)."},
    "query": {"type": "string", "minLength": 1},
    "count": {"type": "integer", "minimum": 1, "maximum": 20, "default": 6},
    "budget": {"type": "integer", "minimum": 256, "maximum": 64000, "default": 8000}
  },
  "required": ["collection", "query"],
  "additionalProperties": false
}
```

The limits are those of `knowledge.validate_rag`. Result: a `passages#n` artifact. `structured.hits` holds the title, source and text of each hit.

### `list_models`

```json
{
  "type": "object",
  "properties": {"kind": {"enum": ["chat", "decision", "image", "collections"]}},
  "additionalProperties": false
}
```

Returns the allowed models of that kind, with host name, model name, the roles bound to them, and what they take (vision, image settings, decision question types), plus whether each is paid. It reads `ModelCatalog` (`request_models`, `request_decision_models`, `request_image_models`), so the lists the tabs already cache are reused.

The `$defs` for `ref` is `{"type": "object", "properties": {"ref": {"type": "string", "pattern": "^[a-z]+#[0-9]+$"}}, "required": ["ref"]}`.

### `view_image`

**Proposed on 2026-11-30;** C5 decided the tool and gave it no schema.

```json
{
  "type": "object",
  "properties": {"image": {"$ref": "#/$defs/ref"}},
  "required": ["image"],
  "additionalProperties": false
}
```

The result's `content` is the image, which the model is sent as an image with the tool's result. `summary` is its size and kind. For a model that cannot see, the result is an error saying so. It takes no `role` or `model`: the one looking is the model that called it.

### `fetch_url`

**Decided on 2026-11-30 that the tool exists;** the schema is proposed.

```json
{
  "type": "object",
  "properties": {
    "url": {"type": "string", "description": "An http or https address."},
    "max_chars": {"type": "integer", "minimum": 1000, "maximum": 200000}
  },
  "required": ["url"],
  "additionalProperties": false
}
```

Returns the page's text, by the extraction the library's web import has, cut at `max_chars` (default 50,000, my figure). `structured` holds the final address, the title and whether the text was cut. It takes no `role` or `model`. A private, local or link-local address asks every time; "always" remembers the site. Both were decided on 2026-11-30 and are in [step 2's page](development/step-2.md#decided-on-2026-11-30).

### The class of each tool

Decided on 2026-11-30.

| Tool | Class |
| --- | --- |
| `search_collection`, `list_models`, `view_image` | `read` |
| `generate_text`, `decide`, `generate_image` | `read` on a local host, `paid` on a paid one |
| `fetch_url` | `network` |

**As built on 2026-12-01 (step 2, WP-60 to WP-73).** Seven of these tools exist and a chat's model may call them: `search_collection`, `list_models`, `view_image`, `generate_text`, `decide`, `generate_image` and `fetch_url`; `compare`, `converse` and collection management are later. Where the build differs from the schemas above, [step 2's page](development/step-2.md) says how in each package's "Done on" note. In short: a tool stores what it made and returns a handle (`text#1`, `image#2`); a handle in a later call's arguments is replaced before the tool runs; a tool that asks a model names it by role or by host and name, and the policy checks that model against the run's allowed models; `fetch_url` asks about a site by host name, and always about an address on this computer or the local network; every call goes through one executor, which asks a person where the settings say to and remembers "always" as a rule. A small local model was tried once (`google/gemma-4-e2b`): it called the tools correctly when told plainly to.

## Guardrails

**Proposed on 2026-12-02,** for [WP-105](development/step-4.md#wp-105-roles-allowed-models-and-guardrails): a tab has no approval control of its own; it shows and may set the per-class `approval.*` values for its session. "Never, Paid calls, Every call" and "Remember approval" below are not built, and `approval.remember` is removed.

**As built in step 4 (2026-12-04):** as proposed. The tab's Asking expander shows the five `approval.*` classes for the session, which may be set looser or tighter there. Preferences' Tools page has rows for Maximum turns, Cost budget, Maximum reply length (tokens) and the default roles. `limits.max_tool_calls` is 0 or more with no upper bound in the settings; a limit reached asks **Allow More** or **Finish Here**. `approval.remember` was removed.

**Noted on 2026-11-30.** The Approval row below (Never, Paid calls, Every call) is older than the settings as built, which ask for each risk class (`approval.read`, `approval.write`, `approval.execute`, `approval.network`, `approval.paid`). The built keys stand; a Conductor tab's own control is step 4's to design over them.

These are the shared [policy](architecture.md#policy) as a Conductor tab uses it. Every setting has a global default in Preferences, which a tab and a recipe can override. Decided on 2026-11-27 ([the layering rule](decisions/settings-storage.md#what-a-layer-may-do)): a tab may set a value either way; a recipe may only tighten (a lower limit, fewer models, more asking), and a recipe with a looser value is refused when it is loaded. Tureen has no Preferences dialog or global settings yet; both come with the [settings store](architecture.md#settings). The MCP server has [its own defaults](mcp-server.md#policy-for-outside-clients).

| Setting | Values | Default |
| --- | --- | --- |
| Maximum tool calls per run | 1–200 | 20 |
| Maximum orchestrator turns | 1–100 | 12 |
| Approval | **Never**, **Paid calls**, **Every call** | Paid calls |
| Paid hosts | per host; defaults from type: `openrouter`, `vercel`, `openai_official`, `ollama_cloud` are paid; `ollama`, `lmstudio`, `openai` (compatible) are local | from type |
| Remember approval | for this call only / this tool for this run / this tool and model always | this call |
| Cost budget (optional) | none or an amount; stop and ask when the summed `cost` passes it | none |
| Parallel tool calls | 1–4 | 2 |

A tool call that would go over a limit is not sent. The run pauses with **Allow N more** and **Stop**.

## Phases

**Cut on 2026-12-02:** phases 2 and 3, with the loop of phase 1, are [step 4's packages](development/step-4.md), WP-100 to WP-118.

**As built in step 4 (2026-12-04):** phases 1 to 3 are built, but open step as session reaches a chat, a decision or an image only from a step's card, and a recipe's session reopens as a plain Agents tab (no Run again). Phase 4 is not built.

1. **Engine:** `src/tools/` and `src/agent/` with the registry, the four tool adapters plus `list_models`, artifacts and handles, role and allowed-model resolution, the agent loop and approval policy, all headless. Unit tests run the loop against a fake provider that replays scripted tool calls, and test each adapter against the fake hosts in `tests/provider_fixture.py`.
2. **Conductor tab:** the section, timeline, approval card, roles and allowed-models panel, and guardrails in preferences. Translations into all 14 po files.
3. **Storage and recipes:** the schema migration, session sidebar, save-as-recipe, recipe mode with variables, open step as session, export and import.
4. **Later:** recipe branches on decision answers and bounded loops / for-each; `converse` and `compare` tools.

The [MCP server](mcp-server.md), the [MCP client](mcp-client.md) and the [OS tools](os-agent-computer-tools-use.md) have their own plans. Where these phases fall among them is in the shared [build order](architecture.md#build-order): phase 1 is step 2 there, phases 2 and 3 are step 4. **Changed on 2026-11-30:** the agent loop of phase 1 is built in step 4 with the tab. Step 2 builds the rest of phase 1, and a chat tab's own small loop; its [packages](development/step-2.md) are written.

## Open questions

Decided on 2026-11-28: a chat's own small tool loop is limited to 8 rounds in a turn, under the ordinary policy. See [Sections, names and where tools run](decisions/sections-names-and-tools.md#the-decision).

Decided on 2026-11-27, when every open question was gone through:

- **Sections and name (B1, B2):** one section with several starting points; Conductor is one preset and Agent another. See [Sections, names and where tools run](decisions/sections-names-and-tools.md#the-decision).
- **Recipes (B4):** one format holding both kinds: a prompt, fixed steps, or a prompt with some steps fixed.
- **Scheduling (B5):** no scheduler in Tureen. `tureen run` under a systemd timer or cron is documented.
- **System prompt (C1):** a shipped default per preset, editable per tab and kept with the session. The parts Tureen adds about tools and safety are not editable.
- **Cost budget (C2):** offered, off by default.
- **A tool's text (C3):** streamed into its card.
- **One model in two roles (C4):** allowed within a run; the model stays loaded and takes one call at a time.
- **Images (C5):** not shown to the orchestrator automatically. A `view_image` tool lets it look at one when it chooses, under the ordinary policy, so a paid host asks.
- **Long runs (C6):** summarised, and the summary is an event in the log.
- **The timeline (C7):** a list view first. [D16](experiments/d16/results.md), measured by a subagent on 2026-11-28 with plain labels, supports it and adds things the widget must handle. These are its findings, not yet discussed:
  - A list view builds about 205 rows however small the view, so a short session is no faster than with one widget per row.
  - Most of the drawing time was GTK finding each wrapping label's smallest width. A width hint (`width-chars`) on each label cut it by 2.5 to 3.8 times, with the same heights.
  - `ListView.scroll_to` did nothing when the last row was taller than the view, or before the first layout. Moving the adjustment worked but took more frames.
  - The list view's guess at the total height was far off (493,464 px against a real 1,219,200), so the scroll bar's size cannot be trusted in a long session.

The questions as they stood:

- **One kind of recipe or two?** Replayed steps only (this design), prepared prompts as well (goose), or one file format holding both.
- **Scheduled recipes:** wanted? They no longer decide whether there is a daemon; there is one. They would run only while the daemon is up, unless B10 is reopened. See [Decisions: Process model](decisions/process-model.md#pm2-is-a-daemon-wanted-at-all).
- **Orchestrator quality on small local models.** Measured ([D1 results](experiments/d1/results.md)), and the answer is that no fallback is built now. Four of the five models tried, from 3.7B to 27B, made native calls correctly at least 80% of the time in one thinking setting or the other; the fifth (gemma-4-e2b, 4.6B) got 72 to 78%. None ever produced malformed JSON. The fallbacks (one JSON action per turn through `format`; calls written as text) helped one model, hurt one, and for gemma-4-e2b made little difference and broke its escaping. Cheaper repairs come first and are in [Architecture: Small local models](architecture.md#small-local-models). Two limits on this: the tasks used the OS agent's seven tools, not Conductor's five with their nested schemas (`decide`'s questions and options), and no conversation was longer than six replies. An orchestrator run against the real Tureen tools is still to be measured in phase 1.
- **Orchestrator system prompt:** fixed, or editable per tab with a default?
- **Cost budget:** offered but not on by default; is the summed host `cost` good enough, given that Ollama and LM Studio report none?
- **Streaming in the timeline:** stream `generate_text` output into its card while the orchestrator waits, or show it when done?
- **Same model as orchestrator and writer:** `ModelUseRegistry` marks a model busy, so the orchestrator must release it between turns, or reuse be allowed for the same run.
- **Images to the orchestrator:** a vision-capable orchestrator could be shown generated images (for example, to judge them itself). Off by default because of tokens; `decide` with a vision model covers the main case.
