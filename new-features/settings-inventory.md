# Settings inventory

**Draft 2, 2026-11-27.** Every setting the plans mention, with what kind of thing it is, where it would be kept and which layers it has. It is step 1 of [Settings storage](decisions/settings-storage.md#next-steps), which decided where settings are kept (the database, as tables; window state in GSettings) and left open which tables exist. The settings are the plans'; the sorting, the tables and the findings were proposed here and **accepted the same day**: the nine [open questions](#open-questions) are all decided. The columns of each table have a first design in the [storage schema](storage-schema.md#settings), not yet discussed.

Jump to: [How to read](#how-to-read-the-tables) · [The inventory](#the-inventory) · [Not settings](#not-settings) · [The tables this gives](#the-tables-this-gives) · [Findings](#findings) · [Open questions](#open-questions)

## How to read the tables

**Kind**, from [SS1](decisions/settings-storage.md#ss1-one-table-or-several):

| Kind | Means | Kept in |
| --- | --- | --- |
| Value | One value: a number, a switch, a choice. | A row of `settings`. |
| List | Records the user adds, edits and removes one at a time. | A table of its own. |
| Rule | Something that piles up as the user answers approvals. | A table of its own, with when and how each row arrived. |
| Column | A fact about something that already has a table. | A column there. |
| Window | Only the window reads it. | GSettings. |

**Layers**, from [SS2](decisions/settings-storage.md#ss2-layers-and-which-wins), written as letters:

| | Layer |
| --- | --- |
| G | A global value, set in Preferences. |
| P | Differs by [policy profile](architecture.md#policy): `tab`, `cli`, `mcp`, `agent`. |
| S | A session (a tab) may override it. A recipe may too, where the plans say so. |
| C | A command's option or an environment variable may override it for one invocation. |

Every run keeps a copy of what it started with, so that layer is not listed.

**Policy** is marked where a setting decides what a model may do or spend. Those are the ones a command the agent runs must not be able to change ([SS7](decisions/settings-storage.md#ss7-settings-the-agent-must-not-change)). **Step 9 (noted on 2026-12-13):** a second mark, which the tables here have no column for: every setting says whether a settings file's import applies it at once or it waits for confirmation in the window (`imports`: `apply` or `confirm`). Only `notify.approval`, `notify.reply_finished` and `notify.run_finished` are applied; every other key waits ([WP-228](development/step-9.md#wp-228-import-what-is-applied-and-what-waits)).

## The inventory

### Hosts and models

| Setting | Kind | Layers | Policy | From |
| --- | --- | --- | --- | --- |
| Default host | Column: `hosts.is_default`, which exists today | G, C | | [Command line](tureen-cli.md#conventions) |
| Default model, for commands and quick ask | Value | G, C | | [Command line](tureen-cli.md#conventions), [Quick ask](gnome-desktop-integration.md#8-quick-ask) |
| Whether a host is paid | Column on `hosts`; the default comes from the host's type | G | Yes | [Guardrails](conductor.md#guardrails) |
| Allowed models: host and model pairs, or a whole host | List | G, P, S | Yes | [Roles and allowed models](conductor.md#roles-and-allowed-models), [MCP server](mcp-server.md#policy-for-outside-clients) |
| Roles and what each is bound to (`writer`, `judge`, `illustrator`, `researcher`, and the user's own) | List | G, S | | [Roles and allowed models](conductor.md#roles-and-allowed-models) |
| Edit format for a model (tool call, or search-and-replace block) | List, keyed by host and model | G | | [Edit format](os-agent-computer-tools-use.md#edit-format) |

### Limits and approval

The shared policy. Each has a default for every profile.

| Setting | Kind | Layers | Policy | From |
| --- | --- | --- | --- | --- |
| Maximum tool calls (20 for a run; 50 for an MCP session) | Value | G, P, S | Yes | [Guardrails](conductor.md#guardrails), [MCP server](mcp-server.md#policy-for-outside-clients) |
| Maximum orchestrator turns (12) | Value | G, P, S | Yes | [Guardrails](conductor.md#guardrails) |
| Parallel tool calls (2) | Value | G, P, S | | [Guardrails](conductor.md#guardrails) |
| Cost budget (none) | Value | G, P, S | Yes | [Guardrails](conductor.md#guardrails) |
| When to ask, for each risk class: `paid`, `read`, `write`, `execute`, `network` | Value for each class | G, P, S, C (`--yes paid`) | Yes | [Policy](architecture.md#policy), [Command line](tureen-cli.md#approval) |
| How long a remembered approval lasts by default (this call) | Value | G, P | Yes | [Guardrails](conductor.md#guardrails) |
| How long a waiting approval is kept before the run is interrupted | Value | G | | [Policy](architecture.md#policy) |

### Rules that pile up

| Setting | Kind | Layers | Policy | From |
| --- | --- | --- | --- | --- |
| "This tool and model, always" | Rule | G | Yes | [Guardrails](conductor.md#guardrails) |
| "Always allow" for an outside tool, by server and tool | Rule | G | Yes | [MCP client](mcp-client.md#what-others-do) |
| "Always allow commands starting with" a prefix | Rule | G | Yes | [Approval](os-agent-computer-tools-use.md#approval) |

### The agent and its commands

**Cut on 2026-12-05** into [step 7's packages](development/step-7.md). The request's `environment` is not read; a command's variables are a fixed list and the folder's own. Output limits stay "not settings", with numbers **proposed** on that page.

| Setting | Kind | Layers | Policy | From |
| --- | --- | --- | --- | --- |
| Folders and the trust level of each | List | G | Yes | [Approval](os-agent-computer-tools-use.md#approval) |
| Working folder and further allowed folders | Session setting, not global | S, C | Yes | [Working folder](os-agent-computer-tools-use.md#working-folder) |
| Contain commands, or ask by rule | Value | G | Yes | [Containment and approval](os-agent-computer-tools-use.md#containment-and-approval) |
| Hide the home folder in the sandbox (on) | Value | G | Yes | [Containment and approval](os-agent-computer-tools-use.md#what-was-measured-about-the-sandbox) |
| Folders bound back into the sandbox read-only, for a project's tools; whether the network is on there; variable names let through (decided on 2026-11-27) | List, by working folder | G | Yes | [Open questions](os-agent-computer-tools-use.md#open-questions) |
| Time limit for a command (two minutes), and the most a model may ask for | Value, two of them | G | | [Commands](os-agent-computer-tools-use.md#commands) |
| System prompt for agent runs | Value | G, S | | [Phases](os-agent-computer-tools-use.md#phases) |
| System prompt for the orchestrator, if editable | Value | G, S | | [Conductor](conductor.md#open-questions) |

### Outside MCP servers

**Cut on 2026-12-04** into [step 6's packages](development/step-6.md). **Proposed** there and not in the table: required, and whether the agent's model may answer the server's questions (columns on the server); the idle time and the most outside tools a run may carry (values); the accepted fingerprint of each tool (kept by Tureen).

| Setting | Kind | Layers | Policy | From |
| --- | --- | --- | --- | --- |
| The server list: name, transport, command and arguments or URL, folder, environment, headers, on or off | List | G | Yes | [Server configuration](mcp-client.md#server-configuration) |
| A server's trust level (ask every call) | Column on the server | G | Yes | [Server configuration](mcp-client.md#server-configuration) |
| For each tool of a server: on or off, and a trust level of its own | List, by server and tool | G | Yes | [Server configuration](mcp-client.md#server-configuration) |
| Which servers and tools a run offers its model (none to begin with) | Session setting | S | | [Where the tools appear](mcp-client.md#where-the-tools-appear) |
| The protocol form a server answered with, and when | Column on the server; kept by Tureen, not set by the user | | | [C57](open-questions-before-development.md) |
| Time limits for starting a server (60 s, decided) and for one call | Value, two; a server may have its own | G | | [What others do](mcp-client.md#what-others-do) |
| Look a package up in a malware database before starting it | Value | G | | [What others do](mcp-client.md#what-others-do) **Not built:** C19 did not take it (noted on 2026-12-04). |
| The network of a stdio server run in a sandbox (on). **Added in step 9** ([WP-224](development/step-9.md#wp-224-a-contained-servers-network-switch)); a column on the server, `mcp_servers.contained_network`. | Switch | G | Yes | [Server configuration](mcp-client.md#server-configuration) |
| Tell this server the agent's folders (off). **Added in step 9** ([WP-232](development/step-9.md#wp-232-mcp-roots)); a column on the server, `mcp_servers.roots`. | Switch | G | Yes | [What servers may ask of Tureen](mcp-client.md#what-servers-may-ask-of-tureen) |
| Secret environment values and headers | Not a setting: in the keyring, named from the server's row | | | [Server configuration](mcp-client.md#server-configuration) |

### Tureen as an MCP server

**Added on 2026-12-04,** for [step 5](development/step-5.md): a switch for each tool offered to outside clients (`mcp_server.tools`); the page in Preferences is [WP-135](development/step-5.md#wp-135-preferences-for-mcp-clients), the HTTP rows and the token [WP-140](development/step-5.md#wp-140-the-token-and-its-page). With no keyring HTTP stays off. **As built (WP-140):** the switch and the port are global rows (every profile) in the group "HTTP" of the MCP Clients page, with the listener's state, the token and the client's configuration lines.

| Setting | Kind | Layers | Policy | From |
| --- | --- | --- | --- | --- |
| HTTP listener on or off (off) | Value | G | Yes | [HTTP](mcp-server.md#http) |
| Its port | Value | G | | [HTTP](mcp-server.md#http) |
| Its token | Not a setting: in the keyring, made as HTTP is first switched on; shown, copied and made anew on the MCP Clients page, by the window alone (WP-140) | | | [HTTP](mcp-server.md#http) |
| Allowed models for MCP (none) | The allowed-models list, for the `mcp` profile | P | Yes | [Policy for outside clients](mcp-server.md#policy-for-outside-clients) |

### The desktop

| Setting | Kind | Layers | Policy | From |
| --- | --- | --- | --- | --- |
| Notify when an ordinary reply finishes and the window is unfocused (off) | Value | G | | [Notifications](gnome-desktop-integration.md#1-notifications) |
| Search provider: message text too, or titles only (titles only, decided) | Value | G | | [Search provider](gnome-desktop-integration.md#6-search-provider) |
| Search provider on or off | Not Tureen's: GNOME's own Settings, Search | | | [Search provider](gnome-desktop-integration.md#6-search-provider) **Corrected on 2026-12-06:** Tureen has a switch of its own too, off to begin with, as C27 decided; name `search.enabled` (built on 2026-12-11) ([WP-203](development/step-8.md#wp-203-the-search-switches)). **Step 9 (noted on 2026-12-13):** in the Flatpak GNOME's own switch for Tureen is off to begin with (Flatpak's export of the provider's file says so), and the Desktop Search group says it there ([WP-237](development/step-9.md#wp-237-what-the-flatpak-showed)); the switches' words say sessions where they said chats ([WP-233](development/step-9.md#wp-233-words)). |
| Quick ask's model, if not the default model | Value | G | | [Open questions](gnome-desktop-integration.md#open-questions) **Decided on 2026-12-06:** yes, `quick_ask.model`; empty means the default model. | **Built on 2026-12-11** (WP-209).
| Quick ask's key through the desktop's Global Shortcuts portal | Switch, off; written by Preferences' **Set Shortcut…** and **Turn Off**, and false again when the desktop's dialog is cancelled | G | | **Added on 2026-12-11:** `quick_ask.shortcut` ([WP-211](development/step-8.md#wp-211-the-global-shortcuts-portal-a-trial)). |
| Whether a direct command saves its session | Value, if it becomes one; today's draft is an option, `--save` | G, C | | [Sessions](tureen-cli.md#sessions) |

### The window

| Setting | Kind | From |
| --- | --- | --- |
| Size, and whether maximized | Window (decided) | [SS8](decisions/settings-storage.md#ss8-is-anything-left-for-gsettings) |
| Sidebar shown; the section last open | Window (proposed) | [SS8](decisions/settings-storage.md#ss8-is-anything-left-for-gsettings) |

### A session's own settings

What a tab keeps today and will keep: the host and model, the system prompt, the model's options (temperature, context size and the rest), thinking, tools, the knowledge collections and how they are searched, a comparison's targets, a conversation's participants and rounds, a decision's questions and state, an image request's options. To these the plans add, for a Conductor or agent tab: its orchestrator, role bindings, allowed models, limits, tool set and working folder.

These are the session layer, kept as JSON on the session ([Storage schema](storage-schema.md#sessions)). They are not global settings and need no table.

## Not settings

Things the plans fix, which read like settings and should not become them. A value nobody would sensibly change is one more thing to test, translate and explain.

| | Why not |
| --- | --- |
| The blocked commands (`rm -rf /`, `mkfs`, `dd` to a device) | "No rule or trust level lifts it." |
| The programs run unasked (`ls`, `cat`, `git status`) and their per-program checks | Part of the code that judges a command. |
| Interpreters and shells never offered "always allow" | The same. |
| Environment variables a server may not be given; variables forced on a command (`TERM=dumb`, `PAGER=cat`) | Safety, not preference. |
| The sandbox profile itself | Measured in D2 and D8. Two switches of it are settings, above. |
| Size limits: an HTTP request body, an attachment sent inline, tool output shown to a model | Protocol and model facts. |
| The daemon's grace period, the database's busy timeout, how often streamed text is written, how long an untaken artifact is kept | Internal. |
| A key in an environment variable or `--key-file` | A layer for one invocation; nothing is stored. |
| "This tool for this run", and a role binding chosen "for the rest of the run" | State of a run, kept with the run. |
| Recipes | Documents the user writes, with [Conductor](conductor.md#storage). |

## The tables this gives

**Decided on 2026-11-27.** Eight places, of which two exist. Their columns are in the [storage schema](storage-schema.md#settings), as a first design.

| Table | Holds | Notes |
| --- | --- | --- |
| `settings` | About twenty single values. | In the [storage schema](storage-schema.md#settings). A key needs room for a profile; see finding 1. |
| `hosts` (exists) | Gains whether the host is paid, where the user overrides the type's default. | `is_default` is there already. |
| `allowed_models` | Profile, host, model or "any model of this host". | See finding 2. |
| `roles` | Name, kind, host, model. | Built-in roles are rows like any other, so they can be bound. |
| `approval_rules` | What is allowed: a tool with a model, a server's tool, or a command prefix. When it was added, and by which approval. | One table for the three kinds of rule, since one check reads them all. |
| `agent_folders` | Path, trust level, and the folders bound back for it. | |
| `mcp_servers`, `mcp_server_tools` | The server list; each tool's switch and trust level. | The server's row also carries the protocol form it answered with. Secrets are in the keyring. |

| `model_settings` | Host, model, and a setting of that model. First use: the edit format. | Decided: a small table, not a JSON value in `settings`. Other per-model facts can join it. |

In `settings`, a policy value also records how it was last set (decided, I7), as a rule records how it arrived.

## Findings

1. **Profile has to be a layer in the store.** Seven settings are set for each profile. The plans give two of them different defaults already (tool calls: 20 for a run, 50 for an MCP session; allowed models: any host for a tab, none for MCP), and the MCP server's are meant to be set apart from a tab's. So a global value is not one row but up to one for each profile, with a row for "all profiles" beneath. This answers the first question of SS2: a profile is a layer of settings, not only a reader of them. Decided so.
2. **"Empty" means opposite things in the two allowed-models lists.** For a tab, an empty list means any configured host. For MCP, it means nothing is allowed. A table can't tell "the user allowed nothing" from "the user has not chosen" by having no rows. Decided: "any configured host" is itself a row, written for the `tab` profile when the database is made, so that no rows always means nothing allowed.
3. **Almost everything is policy.** Of the forty-three rows above, twenty decide what a model may do or spend. SS7's record of how each rule arrived therefore matters for the rule tables, and the policy values in `settings` deserve the same: who changed it, when.
4. **Few settings can be overridden by a session.** Limits, allowed models, role bindings, system prompts and approval. Everything else is global only. That is a short enough list to mark each one, as SS2 asks, and not to allow override everywhere. Decided: only these may be overridden by a session.
5. **Fewer settings than expected are plain values a person would type.** Most of the count is lists and rules. A Preferences dialog built from descriptors ([SS4](decisions/settings-storage.md#ss4-described-as-data)) covers the values; the lists each need a page of their own whatever is decided there.
6. **Two things are already where they belong.** The default host is a column on `hosts` today, and a host being paid is a fact about a host. Neither needs a setting.
7. **The search provider reads one setting on its own.** It opens the database read-only and must see whether message text may be searched. A row in `settings` serves it with no notice needed, as SS3 expected.
8. **Nothing found argues for a file.** The one case where a file's form matters, the MCP server list as `mcpServers` JSON, is import and export. **Step 9 (noted on 2026-12-13):** still so for where settings are kept. Step 9 built a settings file of Tureen's own for carrying the global layers to another computer, exported and imported, never read as a layer ([WP-227](development/step-9.md#wp-227-the-settings-file-and-its-export) to [WP-229](development/step-9.md#wp-229-export-and-import-in-the-window-and-the-command)).

**Added on 2026-12-01,** for [step 3](development/step-3.md#wp-88-the-activity-record): how many days a command's session is kept (30, decided on 2026-11-27), and whether commands are recorded at all (yes, C22). Their names, `activity.keep_days` and `activity.record_commands`, are proposed. Both are global only. The row above that makes "whether a direct command saves its session" an option is older than C22.

**Added on 2026-11-28.** One more setting: the most rounds of tool calls in one chat turn, 8 by default, for the `tab` profile. Its name, `chat.toolRounds`, is proposed. It is a limit, so a session may lower it. **On 2026-11-30** the name `limits.chat_tool_rounds` was proposed in its place, since the keys as built are written that way; settled when [WP-70](development/step-2.md#wp-70-the-chats-loop-headless) is built. The same day a fourth kind of remembered rule was decided: a site that `fetch_url` may always fetch from.

## Open questions

The first draft had nine. All were decided on 2026-11-27, as the draft leaned.

| | Question | Decided on 2026-11-27 |
| --- | --- | --- |
| I1 | The places settings are kept. | **As listed** in [The tables this gives](#the-tables-this-gives). |
| I2 | A profile as a layer of the store. | **Yes.** |
| I3 | "Any configured host" as a row, so that no rows means nothing allowed. | **Yes.** |
| I4 | One `approval_rules` table for tool, server-tool and command-prefix rules, or three. | **One.** |
| I5 | Where the per-model edit format lives. | **A small per-model table,** `model_settings`. |
| I6 | Which settings a session may override. | **Only five groups:** limits, allowed models, role bindings, system prompts, approval. |
| I7 | A record of who changed a policy value in `settings`. | **Yes:** a column for how it was last set. |
| I8 | Is anything on the [not settings](#not-settings) list wanted as a setting? | **No.** The list stands. |
| I9 | Settings the plans have not decided whether to have: an editable orchestrator prompt, the malware lookup, saving direct commands by default, a model picker in quick ask. | **Each is decided with its own plan,** not here. **Decided on 2026-12-06** for the last of them: quick ask has a small model picker, which writes `quick_ask.model`. |

Still to do, none of it a question yet:

- Going through the columns, designed in the [storage schema](storage-schema.md#settings) on 2026-11-27 with questions of their own (S12, S18 to S23 there), all answered the same day.
- [The layering rule](decisions/settings-storage.md#the-layering-rule) was written and decided on 2026-11-27. It leaves C38.
- Descriptors and versions ([SS4](decisions/settings-storage.md#ss4-described-as-data), [SS5](decisions/settings-storage.md#ss5-versions-and-migration)).

**Added on 2026-12-02,** for [step 4](development/step-4.md): the role `orchestrator`; `notify.approval` and `notify.run_finished`; `agent.system_prompt` as the one editable prompt; `approval.remember` removed (proposed). Recipes stay "not settings": they are documents in a table of their own, and a recipe's values are the recipe layer.

**Added on 2026-12-13, for [step 9](development/step-9.md):** no setting key was added or removed. Added: the `imports` mark on every descriptor; the two switches of a server above, which are columns of the server and not keys; and the settings file. Fixed bounds that are not settings, as the size limits above: an image decoded of at most 64 million pixels; a settings file of at most 1 MiB and 1,000 entries, eight imports waiting; a recipe's check of at most 500 characters and three tries; the git started under a folder listing, eight at once for five seconds. The four file names not covered as secrets (`.env.example`, `.env.sample`, `.env.template`, `cacert.pem`) are a constant; `agent.guarded_files` holds only what the user adds. A recipe's `preset` and `check` are the document's fields, and its folder is given at each run and kept nowhere.

**Noted on 2026-12-13, for [step 10](development/step-10.md), planned and not built:** no key is added. The agent's maximum reply length (`agent.max_output_tokens`, a value for each profile that a session may override; added in step 4 and not a row of the tables above) gets a default of automatic in place of 4096: the least of the model's own most, a quarter of its context and 32,768. Empty comes to mean automatic where it meant "leave it to the host", and Preferences reads "Automatic" on the empty row ([WP-240](development/step-10.md#wp-240-the-output-cap-worked-out-for-each-model)). **WP-240 built on 2026-12-13 (`1353a57`),** as planned but for one figure: the summary's own request is capped at the smaller of the run's cap and an eighth of the context, not a quarter, since with a quarter for both no run on a context of 131,072 or less would have summarised (the user's, the same day).

**Also noted on 2026-12-13, for step 10's host types, planned and not built:** no setting key is decided. Two switches are planned and neither is a key of the registry as planned: on a host of the Anthropic type, whether another model may answer a declined request, a column of `hosts` as `is_paid` is ([WP-245](development/step-10.md#wp-245-anthropics-refusals)); and in a chat, whether the host may search the web, off to begin with and asked about as Network access says ([WP-254](development/step-10.md#wp-254-web-search-by-the-host)). Where the chat's switch is kept is that package's to say. Prompt caching has no switch as proposed ([WP-251](development/step-10.md#wp-251-prompt-caching-for-every-host-that-takes-it)).

**Also noted on 2026-12-13, for step 10's sub-agents, planned and not built:** two keys are proposed, both limits, by profile and by session, which a recipe may tighten: how many sub-agents a run may have at work at once (`limits.agents_at_once`, 3; [WP-257](development/step-10.md#wp-257-a-sub-agent-in-a-run)) and a run's time limit (`limits.max_minutes`, none; [WP-263](development/step-10.md#wp-263-a-time-limit-for-a-run)). The names are settled at each package's start. Whether a project's instructions file is read is not a key: it is a value of a granted folder ([WP-264](development/step-10.md#wp-264-a-projects-instructions-file)). Whether the sub-agent tools are on is a session's tool switch, on for a New Agent ([WP-262](development/step-10.md#wp-262-the-views)).

**Added on 2026-12-24, for [step 14](development/step-14.md), as its packages are built:** a model's own settings (`model_settings`, by host and model, not carried by the settings file) gain `context_size`, the context a person gives a model, 1,024 to 100,000,000 tokens, set on the model's page and by `tureen settings model`, the one setting a command writes (WP-323, `4a0ea57`). The key `agent.assumed_context` (128,000; the same bounds; a value for each profile that a session may override, under Limits; an import asks first) is the context a model is taken to have where neither its host nor the person says, never on a host that sets the context with each request (WP-324, `9d054a5`). The figures for a context not known (4,096 tokens of a result, a reply cap of 8,192, 16,000 characters of skills) stay constants, for a model on Ollama not yet loaded. **Also added that day (WP-325, WP-326):** `limits.max_turns`, `limits.max_tool_calls` and `limits.chat_tool_rounds` may be empty, which is no limit; and eight figures that were fixed in the code are settings: `agent.near_full_share`, `agent.auto_output_share`, `agent.auto_output_most`, `agent.summary_kept_share`, `agent.reading_factor`, `agent.instructions_kib`, `limits.host_searches` and `limits.running_commands` ([their table](development/step-14.md#wp-326-fixed-limits-that-become-settings)). Still fixed, as guards of the computer or a protocol: downloads, the time to parse a page, an archive's size, the sandbox, frames of the engine's protocol, a plan's 50 steps, and the least endings of commands a run remembers (4).

## Related

- [Settings storage](decisions/settings-storage.md): the decision this inventory serves.
- [Storage schema](storage-schema.md#settings): the `settings` table.
- [Policy](architecture.md#policy): the profiles and risk classes.

**Built on 2026-12-18:** both keys are as proposed. `limits.agents_at_once` (3, 1 to 8; WP-257, shown by WP-262) and `limits.max_minutes` (a whole number of minutes, none by default; WP-263, `1a96e35`), each by profile and by session; a recipe tightens the second, and a recipe run as a sub-agent brings neither.
