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
| The first table | `settings`: a key, a JSON value, when it changed. For single values. Created, empty, by the re-architecture's migration. |
| Secrets | In the keyring, as before. Never in the table. |
| A session's own settings | A JSON column on the session: the defaults for its next request. |
| A run's settings | Kept with the run, in its request record. Changing a setting does not change a run that has started. |

Not decided by this, and not yet discussed:

- **Lists and rules as tables of their own** ([SS1](#ss1-one-table-or-several)). Proposed: yes, each designed with the feature that owns it.
- The layering rule (SS2), descriptors (SS4), versions of stored values (SS5), `tureen settings` and import and export (SS6).
- Whether GSettings is used for anything at all (SS8). My reading is that the decision leaves nothing for it, but that was not said.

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

2026-11-27: recorded as the decision's wording, "in the database, as tables". The key and value table is in the [storage schema](../storage-schema.md#settings). A table for each list and each kind of rule is still **proposed**.

### SS2. Layers and which wins

A value can come from several places. The order needs stating once, for every setting:

1. the built-in default
2. the global setting
3. the [policy profile](../architecture.md#policy) in force: `tab`, `cli`, `mcp`, `agent`
4. the session's own override, as today's per-chat settings are
5. the run, which keeps a copy of what it started with
6. for a command, an option or an environment variable

Questions: are profiles a layer of settings or a separate thing that reads settings? Does every setting allow a per-session override, or only those marked so? Named settings profiles, as Newelle has (B8), would be one more layer between 2 and 3; the overview leaves them for later, and the layering should not rule them out.

### SS3. Telling others about a change

| Who needs to know | How |
| --- | --- |
| The rest of the daemon | A change signal from the store. Reload only what the change affects. |
| A client: the window, a command, `tureen mcp` | An event from the daemon. A client changes a setting by asking the daemon, never by writing the table. |
| A running run | Nothing: it keeps its copy. |

This was harder before the [process model](process-model.md) was decided, when another process might have had its own engine and the table gave it no signal. With one engine the daemon owns the settings and tells its clients. What is left is the search provider, which reads the database on its own: it reads what it needs on each query and needs no notice.

### SS4. Described as data

The overview adopts descriptors: each setting declared as data (type, default, label, help, choices), drawn by one builder, and used for the command line's help. To decide:

- Who declares them: one central list, or each provider and tool source for its own?
- Do descriptors carry the validation, so the store refuses a bad value from any frontend?
- Are labels and help translated strings? Then each new setting needs its translations in every catalogue, as any other string does.

### SS5. Versions and migration

The database's migrations cover the shape of tables. They do not cover the shape of a JSON value inside a row. Newelle has no version for stored settings and it is on the list of things to avoid. Either each value carries a version, or the values are kept simple enough that a schema migration can rewrite them.

### SS6. Reading and editing without the window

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

## Evidence

| Have | From |
| --- | --- |
| Newelle's settings system read twice; Alpaca's storage read. | [Settings](../architecture.md#settings), [Reference projects](../references.md) |
| The database opens in any process and already has migrations. | The source |

| Missing | Id |
| --- | --- |
| A full inventory of settings across the plans, with type, layer and who reads it. | None yet |
| Whether dconf is usable in a session-less shell. Only matters if GSettings is reconsidered. | None |

Nothing here needs measuring.

## Still open

1. A table for each list and each kind of rule (SS1): proposed, not discussed.
2. The layering rule (SS2), and the shape of a session's settings that follows from it.
3. Descriptors and versions (SS4, SS5).
4. `tureen settings`, and import and export (SS6).
5. A record of how each policy rule arrived (SS7).
6. Whether GSettings is used for anything (SS8).
7. B8, named settings profiles: later, if wanted.

## Next steps

1. Collect the inventory: every setting the plans mention, with its kind (SS1), its layers (SS2) and who reads it. It no longer decides where settings are kept; it decides which tables exist.
2. Write the layering rule.
3. Decide SS4 and SS5 together.
4. Add `tureen settings` to the command line plan, or decide against it.
5. Revise the plans in the table above.

## Related

- [Process model](process-model.md): decided; the daemon is the one owner of the store.
- [Storage schema](../storage-schema.md#settings): the `settings` table.
- [Containment and the Flatpak](containment-and-flatpak.md): what the sandbox keeps read-only.
- [MCP: SDK or own code](mcp-sdk-or-own-code.md): the server list's import and export.
