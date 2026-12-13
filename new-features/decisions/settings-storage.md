# Decision: settings storage

Opened on 2026-11-27. **Decided on 2026-11-27: settings are kept in the database, as tables.** Listed as A5 in [Open questions](../open-questions-before-development.md), with B8. The three options and the provisional answer are in [the overview](../architecture.md#settings-storage), and what the settings are for is in [Settings](../architecture.md#settings). This page is where the decision was worked through; the analysis below is kept as the record, and most of its parts are still to go through. The other pages are listed in [Decisions](README.md).

**One project.** Every plan that has a setting keeps it here.

## The question

Tureen has no global settings today: no Preferences dialog, no GSettings schema, no settings table. Where are global settings kept, in what shape, and how does a change reach the parts of the program that care?

## What rests on it

| Plan | Settings it needs |
| --- | --- |
| [Conductor](../conductor.md#roles-and-allowed-models) | Roles, allowed models, guardrail defaults. |
| [OS agent](../os-agent-computer-tools-use.md#approval) | Folders and their trust levels, command prefixes, the sandbox profile. |
| [MCP client](../mcp-client.md#server-configuration) | The server list, per-tool switches and trust levels. |
| [MCP server](../mcp-server.md#policy-for-outside-clients) | On or off, port, allowed models. The token stays in libsecret. |
| [Command line](../tureen-cli.md#conventions) | Default host and model. It must read settings with no session. |
| All consumers | Approval rules that were remembered. |

## The decision

Decided on 2026-11-27, while the [storage schema](../storage-schema.md#settings) was gone through: **settings go into a table in `tureen.db`.**

| | |
| --- | --- |
| Where | The database. One file under the existing backup and migration, open to any process, written by the daemon alone. |
| Closed | A GSettings schema as the store. A file in `~/.config/tureen/` as the store. |
| Window state | **In GSettings, and nothing else there** (decided the same day; [SS8](#ss8-is-anything-left-for-gsettings)). |
| The first table | `settings`: a key, a JSON value, when it changed. For single values. Created, empty, by the re-architecture's migration. |
| Secrets | In the keyring, as before. Never in the table. |
| A session's own settings | A JSON column on the session: the defaults for its next request. |
| A run's settings | Kept with the run, in its request record. Changing a setting does not change a run that has started. |

Not decided by this, and not yet discussed:

- Descriptors (SS4), versions of stored values (SS5), `tureen settings` and import and export (SS6).

Decided the same day, from the [settings inventory](../settings-inventory.md):

| | |
| --- | --- |
| Lists and rules | Tables of their own: `allowed_models`, `roles`, `approval_rules` (one table for all three kinds of rule), `agent_folders`, `mcp_servers` with `mcp_server_tools`, `model_settings`. `hosts` gains whether a host is paid. |
| Profiles | A layer of the store: a global value may be set for each profile. |
| Session overrides | Only limits, allowed models, role bindings, system prompts and approval. |
| Allowed models | "Any configured host" is a row, so no rows always means nothing allowed. |
| Policy values | Each records how it was last set, as a rule records how it arrived. |
| Not settings | The inventory's [list](../settings-inventory.md#not-settings) stands. |
| The layering rule | [Below](#the-layering-rule): seven layers; above the session, policy can only be tightened; rules and lists are read live. |

## The layering rule

**Written and decided on 2026-11-27.** Its eight questions were gone through the same day; seven are answered as written, and the eighth is taken up as C38 ([Questions](#questions)). It finishes [SS2](#ss2-layers-and-which-wins). It says, once and for every setting, where a value comes from and what each layer is allowed to do.

### The layers

A value is looked for from the bottom of this table upwards. The first layer that has one supplies it.

| | Layer | Kept in | Written by |
| --- | --- | --- | --- |
| 1 | Built-in default | The code, with the setting's description | Tureen |
| 2 | Built-in default for the profile | The same | Tureen |
| 3 | Global value | `settings`, profile empty | The user: Preferences, `tureen settings` |
| 4 | Global value for the profile | `settings`, with a profile | The same |
| 5 | The session | `sessions.settings` | The user, in the tab's own panel |
| 6 | The recipe, when a run is made from one | The recipe | The recipe's author, who may be someone else |
| 7 | The request | The request record | Whoever sent it: a tab, a command's options, an outside MCP client |

Then the run begins, and what was found is written into its request record and echoed on its first event. Decided: a run keeps the values it started with.

All seven layers and their order are decided.

A recipe sits above the session because it is the thing being run: the tab is where it happens to run. A request sits above both because it is the most particular: one invocation.

### What a layer may do

Not every layer may set every setting. Two rules, and they are the heart of this.

**Rule 1. Only some settings can be set above the global layers.** Decided, from the [inventory](../settings-inventory.md#findings): limits, allowed models, role bindings, system prompts, approval. A value for anything else in a session, a recipe or a request is refused, not ignored.

**Rule 2. Above the session, policy can only be tightened.** A recipe may have been written by someone else, and a request may come from an outside client or from a command a model started. Neither is the user saying "I allow more".

| Layer | May loosen policy? |
| --- | --- |
| Global (3, 4) | Yes. This is where the user says what is allowed. |
| Session (5) | Yes. It is the user's own tab, set in its panel, and it reaches no other session. |
| Recipe (6) | No. It may lower a limit, narrow the allowed models, ask more often. A looser value is refused when the recipe is loaded, with a message saying which: not clamped, and not quietly ignored, so that its author finds out. |
| Request (7) | No, with one exception the [command line plan](../tureen-cli.md#approval) already makes: `--yes paid`, `--yes read`, `--yes write` and `--yes network` stop the asking for that class for one invocation. Never `execute`, and never for the `mcp` profile. The four classes were confirmed on 2026-11-27. |

What "tighter" means, for each kind of policy setting:

| Setting | Tighter is |
| --- | --- |
| A limit (`limits.max_tool_calls`, `limits.max_turns`) | A smaller number. |
| `limits.cost_budget` | A smaller amount. No budget is the loosest. |
| `approval.*` | Asking more: `never`, then `once_per_run`, then `always`. |
| Allowed models | Fewer. See below. |

A tightened limit does not trap the user. When a run reaches a limit it stops and asks, and the user can allow more ([specification](../engine-protocol.md#other-reasons-to-wait)). That answer is the user's, given to one run.

Settings that are not policy (role bindings, system prompts, `limits.parallel_tool_calls`) are simply replaced by the nearest layer that has one.

### How each kind combines

| Kind | Rule |
| --- | --- |
| A single value | The nearest layer allowed to set it wins. |
| Allowed models | **The intersection, never the union.** A model must be allowed by the profile's list, and by the session's if it has one, and by the recipe's if it has one. No layer adds a model the one below it lacks. Decided for the session and the recipe alike. |
| Role bindings | The nearest binding of a role wins: request, recipe, session, then the global `roles` table. A binding to a model that is not allowed counts as no binding, and the run asks. |
| A value on a thing | The nearer thing wins over the general value: a tool's trust level over its server's; a server's own time limits over the global ones; a host's `is_paid` over its type; a model's `model_settings` over the default. |

**Details settled while building it (WP-13, 2026-11-28).** A recipe's and a request's values take three parts, `overrides`, `allowedModels` and `roles`; only a session has `request`. A request's `allowedModels`, when given, narrows like a recipe's. The nearest binding of a role decides: if its model is not allowed the role is unbound, and a farther binding is not tried. For `approval.remember` the tighter value is the earlier one (`call`, `run`, `always`). An unknown host type counts as paid. Model names are compared exactly.

**As built in step 4 (2026-12-04): the recipe layer.** First read by WP-113 and WP-114 ([step 4](../development/step-4.md#wp-113-recipes-the-format-and-the-store)).

- **Where it sits:** between the session and the request, as layer 6 says. A recipe's run passes `agent.recipe.layer(document)` to every resolution (`resolve`, `resolve_all`, `resolve_role`, `allowed`): its `settings` as `overrides`, its `allowedModels`, and the roles it binds (a role it saves empty is left out, so it narrows nothing). The executor reads the same layer for each call's roles and allowed models, after an approval and a restart alike (`recipeLayer` in the run's record).
- **What it may hold:** the keys a session may override (`Descriptor.session`): `limits.max_tool_calls`, `limits.max_turns`, `limits.parallel_tool_calls`, `limits.cost_budget`, `limits.chat_tool_rounds`, the five `approval.*` classes and `agent.max_output_tokens`. Not `approval.wait_seconds`. A recipe's system prompt is a field of its document (a prompt recipe's `system`), not a setting.
- **Only tighter:** a setting with a direction that is looser than what the layers below give, for the profile, is a finding when the recipe is loaded (`recipes/check`, `put`, `import`) and refuses the run when it starts (the session's own values among the layers below). A setting with no direction (`limits.parallel_tool_calls`, `agent.max_output_tokens`) is replaced, not tightened; whether the reply's length should only tighten was left to the user. Its allowed models may only narrow, and a role it binds must be to a model it may use. Its `tools` only narrow the session's; nothing switches a tool on for a recipe.
- **For whose profile:** the checks run for the profile a recipe's run would have from whoever loads it (`names.run_profile`): from a window, `agent`; from a command, `cli`. A recipe clean for one may have findings for the other.
- **`recipes/check`'s `tightens`** lists each of its settings with the value below (`was`) and whether it tightens. A value equal to the one below is listed with `tightens` false; the window and the command leave such an entry out of "Changes" (WP-118).
- **`--yes`** is read before a recipe's tightened approval, by design: it is the person's for one invocation.

**Settings added or changed in step 4 (2026-12-04).** `agent.system_prompt` (text, a shipped default in English; not shown in Preferences); `agent.max_output_tokens` (number, 4096, 0 or empty leaves it to the host; for each profile, a session may override it); `notify.approval` and `notify.run_finished` (switches, on) and `notify.reply_finished` (off), global only; the built-in role `orchestrator` (kind chat, schema version 21). `approval.remember` was removed (WP-105): it had no reader, a stored row is ignored, and `settings/clear` still removes it, so its tighter order above no longer applies. `limits.max_turns` and `limits.cost_budget` got their readers and rows. A run's profile is `agent` when its kind is `agent` or `recipe` and its sender's profile is `tab` (a window, and the `notification` and `search` client kinds), so the `agent` rows of the tables have a reader from step 4 on.

**Settings changed in step 9 (2026-12-12 and 2026-12-13).** No key was added or removed. Every descriptor gained a required field, `imports`, `apply` or `confirm`, with no default (`settings_descriptors.IMPORTS`; a test fails for a key that says neither): `apply` for `notify.approval`, `notify.reply_finished` and `notify.run_finished` alone, `confirm` for every other key ([WP-228](../development/step-9.md#wp-228-import-what-is-applied-and-what-waits)). The words of `search.enabled` and `search.message_text` say sessions where they said chats, and in the Flatpak the Desktop Search group says that Tureen must also be switched on in GNOME's Settings ([WP-233](../development/step-9.md#wp-233-words), [WP-237](../development/step-9.md#wp-237-what-the-flatpak-showed)).

**Planned for step 10 (noted on 2026-12-13, not built).** No key is added. `agent.max_output_tokens` changes its default and one meaning ([WP-240](../development/step-10.md#wp-240-the-output-cap-worked-out-for-each-model)): the default is null, which is automatic, a cap worked out for each model (the least of its own most, a quarter of its context and 32,768; 8192 where neither of the first two is known); 0 sends no cap; a positive number is fixed, and brought down to the model's own most. Today null and 0 both leave the cap to the host, so a stored null changes what it does; nothing is migrated, since no release has shipped the setting and a default is not stored. The descriptor stays nullable, for each profile, a session's to override, and `confirm` on import. A descriptor may name its empty state in a word, which Preferences draws on the empty row: "Automatic" here. **WP-240 built on 2026-12-13 (`1353a57`),** as planned but for one figure: the summary's own request is capped at the smaller of the run's cap and an eighth of the context, not a quarter, since with a quarter for both no run on a context of 131,072 or less would have summarised (the user's, the same day).

### Rules and lists are read live

A run keeps the **values** it started with. It does not keep a copy of the **rules and lists**: `approval_rules`, `allowed_models`, a server's or a tool's switch and trust level, an agent folder's trust level.

- "Always allow", answered during a run, has to cover the next call of the same run.
- Taking a model off the allowed list, removing a rule or switching a server off should bite at once, on a run that is already going. A user who sees an agent misbehave reaches for exactly these.

So the same run can be refused something it was allowed a minute ago. That is intended, and decided.

### The order of the check

For one tool call, in this order. The first that settles it ends the check.

1. **The fixed refusals:** the blocked commands; a tool or server switched off. Nothing lifts these.
2. **Allowed models,** for a call that names or needs a model. Not allowed is a refusal the model can read.
3. **A `deny` rule** that matches. Refused.
4. **Limits.** Over one, the run stops and asks.
5. **Whether to ask,** from the call's risk class and `approval.*`; for an outside tool, from its trust level instead (below). If the answer is "no need", it runs.
6. **An `allow` rule** that matches. It runs unasked.
7. **Ask.** With nobody to ask, refuse.

Two points in that order were choices, both decided as written:

- **A remembered "always allow" is honoured even where the setting says "always ask".** That is what remembering means, and Preferences lists the rules so that one can be removed. The other reading, that "always ask" silences every rule, would make the setting a way to suspend rules without deleting them.
- **For an outside tool, the trust level stands in for `approval.*`.** It is the user's statement about that server or that tool, and nearer than a class. A server at "never ask" is not asked about even where `approval.network` is `always`. The limits, the allowed models and the rules apply to it like any other.

### A session's settings

`sessions.settings` is one JSON object with two parts:

```json
{
  "request": {
    "kind": "chat",
    "target": {"hostId": "a41d", "model": "qwen3.5:0.8b"},
    "system": "Answer briefly.",
    "thinking": true,
    "options": {"temperature": 0.2},
    "knowledge": ["c7"]
  },
  "overrides": {
    "limits.max_tool_calls": 40,
    "approval.write": "always"
  },
  "allowedModels": [{"hostId": "a41d", "model": null}],
  "roles": {"writer": {"hostId": "a41d", "model": "qwen3.5:0.8b"}}
}
```

| Part | Holds |
| --- | --- |
| `request` | The defaults for the tab's next request, in the fields of the [request record](../engine-protocol.md#starting-a-run) for its kind. What a tab keeps today. |
| `overrides` | Values for keys of `settings`, under the same names. Only keys Rule 1 allows. |
| `allowedModels` | The session's narrowing of the list, in the shape of an `allowed_models` row. Absent means the profile's list as it is. |
| `roles` | The session's own bindings, by role name. |

The daemon checks it when it is written, and refuses a key it does not know or that a session may not set. A recipe's own values take the same three shapes. The shape is decided.

**As built in step 4 (2026-12-04).** An agent session's `request` holds `preset`, `tools` (the names switched on), `system` and `thinking`; a run fixes its own from them as it starts. `sessions/update` takes `settingsChange`, the parts named changed in one transaction, so a writer of one part does not erase another's (WP-105). A send that makes its session may carry `sessionSettings`, the new session's settings, so that a new tab's choices reach its first run. A session's own roles and allowed models are written with `roles/set`, `roles/clear` and `allowedModels/set` with `contextId` (Write class); the profile's with the same calls without it (window only). **Still open:** any unmarked client may change a session's settings by its id; who may is the user's to decide.

### Seeing where a value comes from

Asking the daemon for a setting returns the value and the layer that supplied it. Preferences and a tab's panel can then say "set for this tab" or "default" beside a value, and offer to clear it. This is the banner Newelle shows for its profiles, made part of the call.

### What is left out

- **Named settings profiles** (B8). They would be one more layer between 4 and 5. Nothing here rules them out.
- **Environment variables as a layer.** None. `TUREEN_KEY_…` carries a key for one invocation and is not a setting.
- **A hand-edited file.** Not read (SS6).

### Questions

Gone through on 2026-11-27.

| | Question | Decided |
| --- | --- | --- |
| L1 | Which layers may loosen policy. | **The session may; a recipe and a request may not.** |
| L2 | A recipe carrying a looser value. | **Refused when loaded.** |
| L3 | Rules and lists read live by a running run; single values frozen. | **Yes.** |
| L4 | A remembered "always allow" where the setting says "always ask". | **The rule is honoured.** |
| L5 | An outside tool: its trust level, or the class setting. | **The trust level.** |
| L6 | The classes `--yes` may wave through. | **`paid`, `read`, `write`, `network`.** Never `execute`, never for `mcp`. |
| L7 | The shape of `sessions.settings`. | **As written.** |
| L8 | Rule 2 rests on telling the user's own tab from a command a model started, which is C38. Until it is answered, a command the agent runs that reaches the daemon's socket could write a session's or a global value like any client. | **Not decided here: C38 was taken up next,** in [Process model](process-model.md#c38-telling-a-frontend-from-a-command-the-agent-started), and decided there the same day, then measured in D14 (it holds natively; in the Flatpak it does not reach a host command): a connection that descends from a tool call is read-only, so it cannot write a setting or a rule. |

## Where it stood

Three options: a table in `tureen.db`, a GSettings schema, or a file in `~/.config/tureen/`. The provisional answer is **the table, with import and export of the MCP server list as JSON.** It is one file under the existing backup and migration, works in any process, and holds lists and nested values. Newelle's 128 GSettings keys with JSON strings inside are the caution against the second option. Secrets stay in libsecret whichever is chosen.

The overview also adopts four practices from Newelle (settings described as data, a run keeps the settings it started with, reload only what changed, one list of long tasks) and lists what to avoid.

## The decision in parts

A first analysis, not yet discussed, written before the decision. None of it argues against the table; SS1 to SS7 are what is left to settle inside it. See [what is new and what is not](README.md#what-a-page-holds).

### SS1. One table, or several

"A table (key and JSON value)" fits single values: a default model, a port, a limit. It fits lists badly, for the reason the overview gives against Newelle: a list kept as one JSON value is rewritten whole on every change, and two writers lose each other's change. With several processes writing one database, that is a real case, not a theoretical one.

| Kind of setting | Examples | Suggested shape |
| --- | --- | --- |
| Single values | default host and model, MCP port, limits, switches | a row per key, JSON value |
| Lists of records the user edits one at a time | MCP servers, roles, agent folders | a table each, a row per record |
| Rules that accumulate | remembered approvals, command prefixes, allowed models | a table each, a row per rule, with when and how it was added |

So the answer may be "the database, as tables", of which the key and value table is one. Is that still option one, or a refinement worth recording?

2026-11-27: recorded as the decision's wording, "in the database, as tables". The key and value table is in the [storage schema](../storage-schema.md#settings). A table for each list and each kind of rule was decided the same day, from the [inventory](../settings-inventory.md#the-tables-this-gives).

### SS2. Layers and which wins

A value can come from several places. The order needs stating once, for every setting:

1. the built-in default
2. the global setting
3. the [policy profile](../architecture.md#policy) in force: `tab`, `cli`, `mcp`, `agent`
4. the session's own override, as today's per-chat settings are
5. the run, which keeps a copy of what it started with
6. for a command, an option or an environment variable

Questions: are profiles a layer of settings or a separate thing that reads settings? Does every setting allow a per-session override, or only those marked so?

2026-11-27: both answered from the inventory. A profile is a layer of the store. Only five groups of settings may be overridden by a session. The rest is written out as [the layering rule](#the-layering-rule), decided the same day. Named settings profiles, as Newelle has (B8), would be one more layer between 2 and 3; the overview leaves them for later, and the layering should not rule them out.

### SS3. Telling others about a change

| Who needs to know | How |
| --- | --- |
| The rest of the daemon | A change signal from the store. Reload only what the change affects. |
| A client: the window, a command, `tureen mcp` | An event from the daemon. A client changes a setting by asking the daemon, never by writing the table. |
| A running run | Nothing: it keeps its copy. |

This was harder before the [process model](process-model.md) was decided, when another process might have had its own engine and the table gave it no signal. With one engine the daemon owns the settings and tells its clients. What is left is the search provider, which reads the database on its own: it reads what it needs on each query and needs no notice.

### SS4. Described as data

Decided on 2026-11-27: **each part declares its own descriptors, and the store validates.** A provider, a tool source or a feature declares its settings beside its code; they are gathered into one registry when the daemon starts. The store refuses a value that fails its descriptor, whichever frontend sent it. Labels and help are ordinary translated strings.

The overview adopts descriptors: each setting declared as data (type, default, label, help, choices), drawn by one builder, and used for the command line's help. To decide:

- Who declares them: one central list, or each provider and tool source for its own?
- Do descriptors carry the validation, so the store refuses a bad value from any frontend?
- Are labels and help translated strings? Then each new setting needs its translations in every catalogue, as any other string does.

**As built on 2026-11-29 (WP-42).** `Descriptor` gained `group` (a `Group` on a `Page`, plain data with translated titles), `shown` (false unless said: declaring a setting never puts a control in Preferences) and `choice_labels`. One builder (`widgets/setting_rows.SettingRow`) makes the row: a switch and a choice write at once, a number 500 ms after the last change or as the dialog closes, a text or a nullable number on apply or Enter (empty is None). A refusal, the row's or the store's, shows on the row and leaves the stored value. A reset button shows only while the global layer holds a value (`SettingsDatabase.resolve_global`: layers 1 to 3). The dialog follows the store's changes while open. Values kept as columns (the default host) have rows of their own beside the built ones (`preferences.COLUMN_ROWS`). Writes go through the storage writer (`storage.set_setting`, `clear_setting`).

### SS5. Versions and migration

Decided on 2026-11-27: **values are kept simple, and the schema's migrations rewrite them.** A value is a scalar or a flat list wherever possible; anything richer has a table of its own. No version inside a value.

The database's migrations cover the shape of tables. They do not cover the shape of a JSON value inside a row. Newelle has no version for stored settings and it is on the list of things to avoid. Either each value carries a version, or the values are kept simple enough that a schema migration can rewrite them.

### SS6. Reading and editing without the window

Decided on 2026-11-27: **`tureen settings list` and `get`, read-only, and export and import as JSON in the window,** the MCP server list in the `mcpServers` form included. No `set` from the command, and no hand-edited file. **Step 9 (noted on 2026-12-13):** built. In the window: Preferences → General → **Settings File**, **Export…** and **Import…**, and a dialog that confirms what waits. In the command: `tureen settings export` and `import`, whose import applies only the three `notify.*` switches ([WP-229](../development/step-9.md#wp-229-export-and-import-in-the-window-and-the-command)). Still no `set`, and the file is imported once, never read as a layer.

The table's stated weakness is that it is invisible to `gsettings` and can't be edited by hand. The answers on offer:

- `tureen settings get`, `set` and `list`, made from the descriptors. Not in the [command line plan](../tureen-cli.md#commands) yet.
- Export and import as JSON: the MCP server list in the `mcpServers` form other programs use, and perhaps everything.
- Is a hand-edited file ever read as well, for people who keep configuration in dotfiles? That is the third option returning as a layer, and brings back two sources of truth.

A native install and the Flatpak keep separate databases, so they share no settings. The [command line plan](../tureen-cli.md#flatpak) already notes this for hosts and sessions.

### SS7. Settings the agent must not change

Some settings are the policy: allowed models, remembered approvals, command prefixes, trust levels. If a command the agent runs can change them, it can approve itself.

- Contained: the sandbox profile keeps Tureen's settings folder read-only, and with the home folder hidden the database is not visible at all ([D2](../experiments/d2/results.md)).
- Contained in the Flatpak's inner sandbox: Tureen's data folder, the database in it, is not visible ([D3](../experiments/d3/results.md)).
- Contained in the host's bubblewrap, from the Flatpak with host access: the same as natively ([D8](../experiments/d8/results.md)). D8 also found that with the home folder left visible the database is readable, so Tureen's data folder is hidden on its own, always.
- Landlock only (D9): the database can't be read or written through the filesystem, but the command reaches the session bus and through it can start a process that can. Restricted, not protected.
- Not contained ("ask by rule", or a Flatpak with host access and no sandbox): a command runs as the user and can write to `tureen.db`. Nothing about where settings are stored prevents that.

This does not choose between the three options; all three are files the user can write. It does mean the policy tables are worth a record of how each rule arrived (by which approval card, when), so that a rule nobody approved can at least be seen. The same point is made for the approval channel in [Process model](process-model.md#pm8-the-approval-channel).

### SS8. Is anything left for GSettings

A mixed design is possible: GSettings for what is purely about the window, the database for everything else. The app has no GSettings schema now. Adding one for a handful of values means a schema to install and compile, and a second place to look. Unless something needs GSettings' binding to widgets, probably not; listed so that it is a decision and not an omission.

**Decided on 2026-11-27: GSettings is used for window state, and for nothing else.**

| | |
| --- | --- |
| What goes there | The window's size and whether it is maximized. Decided on 2026-11-27: also the sidebar's width and whether it is shown. The last section and the open tabs are not remembered. |
| Why there | Only the window reads these. The daemon is the one writer of the database, so the window would have to ask it to save a width, and wait for it to start to learn its own size. They are flat values, bound straight to the window's properties, and losing them costs nothing. |
| The rule | If only the window reads a setting and losing it does not matter, GSettings. Otherwise the database. Anything the engine or a command reads, any list, and anything that is policy never goes in GSettings. |
| What it costs | A schema file installed and compiled by the Meson build and shipped in the Flatpak. A native install and the Flatpak keep separate values, which for window state is harmless. |
| New for the app | Tureen does not remember its window's size today. Doing so is a small feature this brings. |
| Not needed | A light or dark switch: libadwaita follows the system. |

## Evidence

| Have | From |
| --- | --- |
| Newelle's settings system read twice; Alpaca's storage read. | [Settings](../architecture.md#settings), [Reference projects](../references.md) |
| The database opens in any process and already has migrations. | The source |

| Missing | Id |
| --- | --- |
| A full inventory of settings across the plans, with type, layer and who reads it. | Collected on 2026-11-27: [Settings inventory](../settings-inventory.md) |
| Whether dconf is usable in a session-less shell. Only matters if GSettings is reconsidered. | None |

Nothing here needs measuring.

## Still open

All four of this list's questions were answered on 2026-11-27: descriptors (SS4), versions (SS5), access outside the window (SS6), and what the record of a rule's arrival holds (SS7: the session and run that asked, where there was one; an import's file name; nothing more for Preferences). Window state: the sidebar's width and whether it is shown, beside size and maximized.

1. ~~What the exported file looks like, and what an import does with a policy value or a secret.~~ **Decided on 2026-11-28:**
   - **The file** is one JSON document with a version number. It holds the global layers: settings, rules, allowed models, role bindings, hosts without their keys, MCP server entries and agent folders. A session's own settings are not exported. **Step 9 (noted on 2026-12-13):** `{"format": "tureen-settings", "version": 1, "exported": <time>, "tureen": <version>}` and seven members, each always a list: `settings` (`{key, profile, value}`, only what is set), `rules`, `allowedModels`, `roles`, `hosts`, `mcpServers`, `folders`. No local id: a host is its name and type, a server its name, a folder its path. Left out: a server's tool list and switches, a folder's repositories, times and who added a thing, a model's own settings, a session's own settings. The schema is `src/engine/schema/settings-file.schema.json` ([WP-227](../development/step-9.md#wp-227-the-settings-file-and-its-export), `7bc4564`).
   - **A secret is never written.** In its place is a marker that names the keyring entry. **Step 9 (noted on 2026-12-13):** the marker is `{"secret": true}` and names nothing: an entry's name means nothing on another computer. Marked so: a host's key, a server's secret headers and environment values, a folder's secret environment values. An address with a user and password is written without them, with `urlCredentials` beside it.
   - **On import, plain values are applied.** Policy values (rules, allowed models, limits) are listed with what each would change and applied only when confirmed in Tureen's window, never from the command alone: a file could widen what a model may do. **Step 9 (noted on 2026-12-13):** stricter, by the user's decision of 2026-12-12: only the three `notify.*` switches are applied; every other setting waits, whichever way it changes, with rules, allowed models, roles, hosts, servers and folders. The calls are `settings/import` (Write), and `settings/imports` and `settings/confirmImport` (Window). Nothing is removed by an import, and a rule here that refuses is never made one that allows ([WP-228](../development/step-9.md#wp-228-import-what-is-applied-and-what-waits), `dad7d5d`).
   - **A secret marker becomes an entry that asks for its key.** **Step 9 (noted on 2026-12-13):** not for a host of a type that requires a key (Ollama Cloud, OpenRouter, Vercel, OpenAI): the store holds no such host without one, so it is not importable and is added in the host manager, with its key (the user's decision of 2026-12-12). A host whose key is optional arrives without one. A server's or folder's secret name with no value here is left out, with a note that names it.
   - **The file's name is recorded** on every rule it brought (SS7). **Step 9 (noted on 2026-12-13):** on settings, rules, allowed models, and servers and folders it added (`import`, with the file's name). Hosts and roles record no origin, nor does a change to a server or a folder that was already here.
   - Not yet written: the file's exact keys, and what the command prints when policy values wait for confirmation. **Decided on 2026-12-11, for [step 9](../development/step-9.md#decided-on-2026-12-11):** an import applies plain settings only. Role bindings, hosts, MCP servers and folder grants wait for confirmation in the window as rules, allowed models and limits do. The keys are proposed in [WP-227](../development/step-9.md#wp-227-the-settings-file-and-its-export), and which settings count as plain in [WP-228](../development/step-9.md#wp-228-import-what-is-applied-and-what-waits). **Built in step 9 (2026-12-12):** [WP-227](../development/step-9.md#wp-227-the-settings-file-and-its-export) to [WP-229](../development/step-9.md#wp-229-export-and-import-in-the-window-and-the-command); the notes on the lines above say where the build differs. A waiting import is kept in the background service's memory alone, eight at most, until it is confirmed, dismissed or the service ends.
2. B8, named settings profiles: later. **Step 9 (noted on 2026-12-13):** still later, with a session's own settings in the file and an import that removes what the file does not name ([left open](../development/step-9.md#left-open), row 7).

## Next steps

1. Decide SS4 and SS5 together: descriptors and versions.
2. Add `tureen settings` to the command line plan, or decide against it.
3. Revise the plans in the table above.

## Related

- [Process model](process-model.md): decided; the daemon is the one owner of the store.
- [Storage schema](../storage-schema.md#settings): the `settings` table.
- [Containment and the Flatpak](containment-and-flatpak.md): what the sandbox keeps read-only.
- [MCP: SDK or own code](mcp-sdk-or-own-code.md): the server list's import and export.

**As built on 2026-11-29 (WP-43).** Schema `io.github.jackrabbithanna.Tureen` with `window-width` (1000), `window-height` (800), `window-maximized` (false) and `sidebar-shown` (true), in `data/`, compiled by Meson. **The sidebar's width is not stored:** the sidebar is an `Adw.OverlaySplitView`, which the user cannot resize; its width is a quarter of the window's, kept between 220 and 300, so the window's size brings it back. A key can be added without a migration if the sidebar is made resizable. "Shown" is one value for the three sections and is the user's choice only while the window is wide; a narrow window hiding the sidebar is not saved. Without the schema installed the window opens at its defaults and saves nothing (`window_state.window_settings`). The test runner uses the memory backend, points `GSETTINGS_SCHEMA_DIR` at the build's `data` and resets the keys after each test.
