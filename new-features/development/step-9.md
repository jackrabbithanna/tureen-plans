# Step 9: the loose ends, three features, the Flatpak and the release entry

Written on 2026-12-11. This page cuts step 9 of the [development plan](README.md) into packages, WP-220 to WP-239. The cutting, the order and the sizes are my proposal. What the user decided is in [one table](#decided-on-2026-12-11); everything else that is new is marked **proposed**.

It was not in the build order. It was added on 2026-12-11, after a review of steps 1 to 8 found one platform never tried, a list of small faults, rows waiting for the user's word and three features decided earlier and placed in no step.

---

## What step 9 is

Four things, in this order.

1. **The loose ends.** Two tests that failed once each, the small faults the earlier steps' "Left open" tables list, and four rows the user has now decided.
2. **Three features.** Run Again and Edit in a chat. Settings export and import. A recipe for the New Agent, with a check by a command; and MCP roots from an agent's folders.
3. **The Flatpak on a real desktop,** once, with D12, and a package for what it finds. Nothing of step 8 has been seen there, and the daemon's notices probably do not arrive there.
4. **The release entry:** the version, its date, the metainfo text, the README's statement.

It does not hold what needs another machine: the x86 Ubuntu and Fedora re-runs of D2, D3 and D8, and Landlock's rule for Unix sockets on a 7.1 kernel. It does not hold the old line's last release, which is built on the old line. It does not hold anything [later by decision](#left-open): recipe branches and loops, `compare` and `converse`, MCP resources, prompts and OAuth, screen tools, the Files and Shell extensions, outside agents.

## What the source has today

Three subagents read the plan pages and the source on 2026-12-11 (branch `agentic-architecture-step-8-gnome` at `7904e63`). These are their readings; I checked the ones marked ✓ myself. Each package checks again what it builds on.

**Run Again and Edit.**

- **The helpers exist and no view calls them.** `chat_run.regenerate_params` and `edit_params` build a send that replaces a turn "and all after it"; `turn_of` reads a turn's prompt, attachments and message ids. Their only callers are two tests. ✓
- **The store does what the plans say.** A run that names `supersedes` takes the places of the rows it replaces, clears their `is_current` and removes their search entries, if it writes a message (`run_store._replaced`, `run_derived`). ✓ Only current rows are sent to a model. An id that is unknown, another session's or a later run's is skipped without a word; only the type is checked.
- **No view knows a replaced turn.** The reader, the timeline and the chat view have no notion of "current": a replaced run is drawn as any other. `ChatView._hidden` hides only a run its host never saw.
- **Export includes replaced turns** (`chat_run.exported_runs` drops only runs never asked), where [the scope's page](../decisions/re-architecture-scope.md) says export reads current messages only. Search does read current rows only.
- **A chat's reply has one button,** Copy Answer (`AiBubble`); the user's row has none. There is no menu on either.
- **Retry.** The chat view has none for a failed turn: a turn its host never saw goes back into the composer. Quick ask's Retry sends a superseding run. The Agents tab has none.
- **The command line** has no option to ask again or edit.

**Settings export and import.**

- **None of it is built.** The protocol names three calls: `settings/export` (Read, gives an `artifactId`), `settings/import` (Write, gives `applied`, `waiting` and an `importId`) and `settings/confirmImport` (Window). ✓ "A waiting import is kept until the daemon stops."
- **Decided on 2026-11-28:** one JSON document with a version number; settings, rules, allowed models, role bindings, hosts without their keys, MCP server entries and agent folders; a marker in place of a secret; the file's name recorded on every rule it brought. Not written: the file's keys, and what the command prints.
- **Where each layer lives:** `settings`, `allowed_models` and `roles` (`settings_store`); `approval_rules` (`rule_store`); `hosts` (`host_store`), a key in the keyring by the row's `credential_id`; `mcp_servers` and its two tool tables, a secret as `{"secret": true}` in the row and the value in the keyring; `agent_folders` and `agent_folder_binds`, the same.
- **Who may write what.** A command may make Read and Write calls. `settings/set`, `hosts/*`, `servers/*` and `folders/*` writes are Window calls. No call adds a rule.
- **A descriptor is "policy" when it has `tighter`:** the `limits.*` and `approval.<class>` settings only. `agent.contain`, the network ports, the secret patterns and `mcp_server.tools` have no such mark.
- **Patterns.** The server list's import (`mcp_import.py`: the window reads the file, each entry goes to `servers/add` with `importedFrom`, a secret becomes a placeholder). A recipe's import (`recipes/import` with `dryRun`, then for real; the Tightens and Changes lists of `recipe_form.tightens_rows`). Bytes to the daemon: `artifacts.write_whole`, then a call that names the `artifactId`.
- **Preferences rows are not read again** after the window attaches to a daemon again: `directory.restart` tells of hosts, the library, tools, jobs and folders, not of settings, rules, roles or servers (step 2's row 20).
- **`tureen settings`** has `list` and `get`.

**Recipes.**

- **A recipe's run has no folder and no OS tool.** `RecipeKind.fill` takes its tools from a Conductor's session or the Conductor preset; `tureen recipe run` has no `--folder` and sets the preset `conductor`. `loop.py` says "a Conductor's, a recipe's and a chat's never have them."
- **The format** (`agent/recipe.py`, `FORMAT = 1`) has thirteen top-level fields, none for a preset, a folder or a check. An unknown field is refused, and so is a higher format.
- **Where a recipe's run ends:** `_PromptLoop._answered` checks `result`; `tureen recipe run`'s exit status comes from `recipe_ending`.
- **The command runner** is `tools.runner.run(command, folder, …)`: it needs a folder only, takes a lock for the folder, and starts through the reaper. The `shell` tool (`os_shell.Shell.run`) is what puts the policy, the containment and the Flatpak's two other runners around it.
- **A recipe's fixed steps are asked about as a model's calls are.** The typed rule covers a `tool` run of the `cli` profile only. The blocked list refuses whoever asks.

**MCP roots.**

- **Not declared, and refused.** The client's capabilities are `{'elicitation': {'form': {}}}`. A `roots/list` request gets `MethodNotFoundError` in the first form and ends the call in words in the second.
- **A server's request is tied to a run by the call that was waiting** (`_askers`); the asker holds the call's `ToolContext`, which has the run's folders. With no asker, or several, an elicitation is declined.
- **Only a New Agent's run has both outside tools and folders.** A chat, a Conductor and a recipe have outside tools and no folder.
- **A contained stdio server sees its own folders only** (its working folder and up to 16 more, set on the server's row), never an agent's.
- **In the Flatpak** a folder's real path is read from the document portal's attribute (`flatpak.host_path`), and `paths.real` maps a seen path to it.

**The loose ends.** ✓ each.

- The diff header is `a/` followed by an absolute path (`os_write.py:426`), hence `a//var/…`.
- The environment's fixed list is `LANG`, `TERM`, `PAGER`, `NO_COLOR`, `GIT_EDITOR` (`runner.FIXED`): no `PYTHONDONTWRITEBYTECODE`.
- `generate_text` says "gave an empty reply" for any reply with no text (`tools/tureen.py:697`), a reply cut at its token limit while reasoning included.
- An image is decoded whole by `Gdk.Texture.new_from_bytes` before it is reduced (`decision_images.load`): the bytes are bounded for a file, the pixels are not.
- `widgets/answering.py`'s `Answering` is used by the Agents tab and the Activity window; the chat view has its own (`_answer`, `_card_answered`, `_choose`).
- The Folders page's description says commands "never reach Tureen's own data and settings" (`settings_descriptors.py:101`).
- The daemon's notices: outside a Flatpak `org.gtk.Notifications` first; inside one, the portal, then the classic service (`notifications.py`). The portal refuses a process that is not dumpable.
- `test_daemon`'s SIGTERM test failed once in CI's `core` job on `a35f780`: the daemon ended with 0 and left nothing, and the client's stream never got its closing answer ([the baseline](baseline.md)).
- The schema is at version 31; `search_reader.SCHEMA_VERSION` is 31.

**Not measured:** anything of step 8 in the Flatpak; D12; whether the terminal's approver works in the Flatpak (step 3's row 25); a file-dialog folder end to end (step 7's row 17).

## Decided on 2026-12-11

Three rounds of questions. The user chose the recommended answer each time, and accepted all four of row 9.

| | Matter | Decided |
| --- | --- | --- |
| 1 | How much step 9 holds | **The loose ends, all three features, the Flatpak pass with D12, and the release entry.** Closing step 8 is not part of it: that was done in another session the same day. |
| 2 | A recipe's success check | **Recipes for the New Agent.** A prompt recipe may ask for the New Agent. It is given a folder when it is run, works there with the OS tools, and may name a check command that runs in that folder when the run ends. Recipes of fixed steps stay as they are. |
| 3 | A failed check | **The model is told, then the run fails.** The command's output goes back to the model as one more turn; the check runs again; a failure after the last try ends the run as failed, with the output shown. The number of tries is a field of the recipe, 1 by default, 3 at most. |
| 4 | What an import applies without asking | **Plain settings only.** Rules, allowed models, limits, role bindings, hosts, MCP servers and folder grants are listed with what each would change and applied only when confirmed in Tureen's window. A command can import; those wait for the window. |
| 5 | Where Run Again and Edit are offered | **Chats only.** Edit on each of the user's messages, Run Again on each reply; either replaces that turn and every turn after it. Not in an agent's session. Quick ask keeps its Retry. |
| 6 | A replaced turn | **Hidden, with a way to see it.** The chat shows current turns. Where a turn replaced others a line says so and opens them read-only. The Markdown export has current turns; the JSON export keeps everything. |
| 7 | MCP roots | **A switch for each server, off to begin with.** On, a request made during a New Agent's call is answered with that run's folders, as real paths. A request tied to no call gets an empty list. |
| 8 | The Flatpak on a real desktop | **Once, after the features,** with D12: one change of install, one list, and a package after it for what it finds. |
| 9 | Four rows of the earlier steps | **All four accepted.** `.env.example`, `.env.sample`, `.env.template` and `cacert.pem` are not secrets (step 7, row 18). A host whose address changes asks for its key again (WP-54). A contained stdio MCP server gets a switch for the network, on to begin with (step 7, row 20). "Allow Once" in an Ask Before Writing folder says what it covers (step 7, row 19). |

### What follows from these

- **Decision 2 makes a second kind of recipe.** A recipe today is a Conductor's by construction. A recipe for the New Agent is a prompt recipe whose session has the New Agent preset. The folder is never in the file: a path means nothing on another machine, and a file must not be able to grant itself one.
- **Decision 2 and step 4's decision on recipes meet at the import dialog.** A recipe file may now carry a command. It is shown in words before the recipe is saved, it runs through the same policy as a model's `shell` call, and the blocked list refuses it at the check, not at the run.
- **Decision 3 is not goose's design,** which makes the whole run again from the start. Here the model sees why it failed and goes on in the same run, inside the run's own limits.
- **Decision 4 needs a mark the descriptors do not have.** "Policy" today means `limits.*` and `approval.<class>`. `agent.contain`, the ports and the secret patterns bound what an agent may do and are not marked. **Proposed:** every descriptor says whether an import applies it or it waits, with no default, and a test fails for one that says neither.
- **Decision 6 corrects the export,** which the scope's page had as current messages only and the source never did.
- **Decision 7 makes roots a run's, not a connection's.** One connection to a server serves every session, so there is no one list to announce: `notifications/roots/list_changed` is never sent (**proposed**).
- **Decision 8 leaves the notices' fault in the Flatpak until late.** WP-237 is sized for it.

### Kept

C28 and C38 (nothing a file, a command or the bus brings changes policy without the window). C58 (the log is the record; a replaced turn is never deleted). Step 4's decision 6 (a recipe may only tighten what the user's settings allow). Step 6's decision 3 (a tool the user has not accepted is not offered). Step 7's safety rules, whole. B10 (nothing starts at login). The daemon stays not dumpable (2026-12-11).

### Where the pages disagreed

Each is settled here, by a decision or by my reading, and the older page gets a dated note.

| | Matter | One page | Another | Settled |
| --- | --- | --- | --- | --- |
| 1 | What export holds | [Scope](../decisions/re-architecture-scope.md): "search and export read current messages only". | The source exports every run that was asked. | Decision 6. |
| 2 | What an import applies | [Settings storage](../decisions/settings-storage.md#still-open): plain values applied; rules, allowed models and limits wait. | The same file holds hosts, servers and folders, which it does not class. | Decision 4. |
| 3 | A host's address in the file | "Hosts without their keys." | An address may hold a user and a password, which only `hosts/address` (Window) gives whole. | **My reading:** the file has the address as every Read answer has it, and the password is a secret like a key. |
| 4 | A failed success check | [Conductor](../conductor.md): goose's, "retried from the start". | Nothing of Tureen's own. | Decision 3. |
| 5 | Roots | [MCP client](../mcp-client.md): "Later, from the OS agent's folders"; step 6: refused with the standard error. | Step 7, row 9: "can now be built". | Decision 7. |
| 6 | A recipe and the OS tools | `loop.py`, [step 7](step-7.md): a recipe never has them. | Step 4's row 1: success checks need the command tool. | Decision 2. The sentence in `loop.py` is corrected in WP-230. |
| 7 | The Flatpak and D12 | [Step 8](step-8.md#left-open) and the README: gates before a release, not a step. | — | Decision 1: in this step. |
| 8 | The last step | The README: step 8 "is the last step of the build order". | — | A dated note: step 9 follows. |
| 9 | `default_model` in Preferences | [Step 3](step-3.md#left-open), row 12: no row. | Built in step 8 (WP-209's Models group). | A dated note closes the row. |
| 10 | The release text | The README's proposed entry names `pre-v19`. | The schema is at 31 and will be higher. | WP-238 writes it for the version that ships. |

## How the pieces fit

```
a chat's message ──Edit──> the composer ──send──> a run that supersedes ──> the old turns: not current
a chat's reply ──Run Again──────────────────────> the same                    └─ "2 earlier versions"

Preferences ──Export…──> settings/export ──> one JSON file, no secret in it
a file ──Import… or `tureen settings import`──> settings/import ──> plain settings applied
                                                     └─ the rest waits ──> the window confirms

a recipe (prompt, New Agent) + a folder given at the run ──> the agent's loop with the OS tools
        its last answer ──> the check command, as a shell call ──fails──> the model is told ──> again

an MCP server ──roots/list, during a New Agent's call──> that run's folders (its switch on)
```

- **Run Again and Edit** build nothing in the engine: the run kind and the store have honoured `supersedes` since step 1. The work is in the chat view and the export.
- **The settings file** is read and written by the daemon alone, in a headless module. The window and the command each hand it bytes and show what comes back.
- **A recipe for the New Agent** is the New Agent's own loop under a recipe's rules. The check is a call of the `shell` tool that the player makes, so it is contained, asked about, blocked, logged and drawn as any command is.
- **Roots** are an answer to a question a server asks. Nothing is sent that was not asked for.

## The packages

One at a time, in this order. Sizes are S, M and L, and are guesses.

| Package | What | Size |
| --- | --- | --- |
| [WP-220](#wp-220-the-two-tests-that-failed-once) | The two tests that failed once | M |
| [WP-221](#wp-221-small-faults) | Small faults | M |
| [WP-222](#wp-222-the-chats-answering-onto-the-shared-code) | The chat's answering, onto the shared code | M |
| [WP-223](#wp-223-a-changed-address-asks-for-the-key) | A changed address asks for the key | S |
| [WP-224](#wp-224-a-contained-servers-network-switch) | A contained server's network switch | M |
| [WP-225](#wp-225-replaced-turns-in-the-chat-and-the-export) | Replaced turns, in the chat and the export | M |
| [WP-226](#wp-226-run-again-and-edit) | Run Again and Edit | L |
| | **Stop and look** | |
| [WP-227](#wp-227-the-settings-file-and-its-export) | The settings file, and its export | M |
| [WP-228](#wp-228-import-what-is-applied-and-what-waits) | Import: what is applied and what waits | L |
| [WP-229](#wp-229-export-and-import-in-the-window-and-the-command) | Export and import, in the window and the command | M |
| [WP-230](#wp-230-a-recipe-for-the-new-agent) | A recipe for the New Agent | L |
| [WP-231](#wp-231-a-recipes-check) | A recipe's check | M |
| [WP-232](#wp-232-mcp-roots) | MCP roots | M |
| | **Stop and look again** | |
| [WP-233](#wp-233-words) | Words | S |
| [WP-234](#wp-234-documentation) | Documentation | M |
| [WP-235](#wp-235-the-flatpak-built-for-the-users-desktop) | The Flatpak, built for the user's desktop | S |
| [WP-236](#wp-236-the-flatpak-on-a-real-desktop-with-d12) | **Stop:** the Flatpak on a real desktop, with D12 | M |
| [WP-237](#wp-237-what-the-flatpak-showed) | What the Flatpak showed | L |
| [WP-238](#wp-238-the-release-entry) | The release entry | S |
| [WP-239](#wp-239-closing-step-9) | Closing step 9 | S |

**What depends on what.** WP-220 to WP-224 need nothing of this step and not each other. WP-226 needs WP-222 and WP-225. WP-228 needs WP-227, and WP-223 and WP-224, whose behaviour and column it carries. WP-229 needs WP-228. WP-231 needs WP-230. WP-232 needs WP-224 only for the schema's order. WP-237 needs WP-236.

Every package also meets the [agent brief](agent-brief.md)'s "done": the tests it touched pass, `ruff` and `mypy` are clean, and nothing is left running.

**Safety, for every package of this step.** Step 7's rules and step 8's, whole. In short:

- **Folders and commands.** A builder works only in folders it made, never under the user's home, and under `/var/tmp` where the sandbox hides `/tmp`. A check command in a test is a harmless one the test wrote.
- **The bus and the desktop.** A private bus only. Never `dbus-run-session` on the host. No file installed under the user's home, no `gsettings` write, no portal called. The Flatpak is installed by the user, at WP-236, and by nobody else.
- **Data.** Never Tureen's real data folder, database or keyring. A settings file in a test is one the test made; a secret in one is a made-up value.
- **Signals.** None but the reaper's one. Never a process group, PID 0 or -1, `killall`, `pkill` or `os.killpg`. Every process a test starts ends by itself at a deadline.
- **Models and servers.** A scripted model and a scripted server throughout. A real one only where the user says so, and none is installed or loaded.
- **The disk** has about 1 GB free: a builder copies no large file and says what it wrote.
- **The schema.** A package that raises the version changes `search_reader.SCHEMA_VERSION`, the documentation's number and the tests that pin it in the same commit.
- **Strings.** A package that adds or changes one translates it in all 14 catalogues.

---

### WP-220. The two tests that failed once

**Builds.** An explanation of each, and a fix where the fault is the application's.

- **`test_daemon`'s `test_sigterm_with_a_run_in_progress…`** ("The stream did not close", CI `core`, `a35f780`). The daemon ended with 0 and the client's stream never got its closing answer. Read first: the order in which a stopping daemon closes a run, answers its streams and closes its connections. If a stream's end can be cut off by the connection's close, that is a fault for every client of a stopping daemon, and it is fixed there with a test that holds the order.
- **`test_socket`'s `test_the_in_process_engine_and_the_socket_behave_the_same`** (a stream item with no `sequence` when one side subscribes in the middle of a message). Whether the item is right and the test's comparison wrong, or the reverse, is the package's to find.
- Each is run many times under the [delay aid](tools/README.md) before and after.

**Reads.** [The baseline](baseline.md)'s entries for both; [the daemon's life](../decisions/process-model.md#pm7-the-daemons-life); [rules for the daemon, as writer](../engine-protocol.md#rules-for-the-daemon-as-writer).

**Touches.** `src/daemon.py`, `src/engine/server.py` or the connection's close, as found; `tests/test_daemon.py`, `tests/test_socket.py`.

**Done when.** Each failure is explained on this page. A fault found has a test that fails without the fix. A hundred delayed runs of each test pass.

---

### WP-221. Small faults

**Builds.** Each with a test that fails before it. No string of the window's is added.

- **The diff header** names the path as the folder shows it, with one slash (`os_write.py`).
- **A command's Python writes no bytecode:** `PYTHONDONTWRITEBYTECODE=1` in `runner.FIXED`, and in the Flatpak's two runners where they keep their own list.
- **`--trace` prints a command's last line** when it has no newline.
- **`folders/list` bounds the git it starts** for repositories whose configuration changed: a limit on how many and for how long (**proposed:** 8 at a time, 5 s each; one over the limit is said in the folder's record as not looked at).
- **`generate_text` says a reply was cut** when it ended at its token limit with no text, and "empty" only when it was not (step 2, row 14). The tool's words, English as they are.
- **An image is not decoded past a bound of pixels.** The size is read from the header first (GdkPixbuf's file info); one over the bound is refused as one that cannot be read (**proposed:** 64 million pixels). One function, used by the views, Open With and a tool's image (step 2, row 19).
- **A sidebar reload at a window's teardown** does not submit to a pool already shut down (step 4, row 28).
- **The secret patterns' exceptions** (decision 9): `.env.example`, `.env.sample`, `.env.template` and `cacert.pem` are not covered, in the default list and in the sandbox's covering (WP-191).
- **A probe answered `{}`** with no `supportedVersions` falls back to `initialize` (step 6, row 11, its second half).

**Reads.** [Step 7](step-7.md#left-open) rows 18 and 22, [step 2](step-2.md#left-open) rows 14 and 19, [step 4](step-4.md#left-open) row 28, [step 6](step-6.md#left-open) row 11.

**Touches.** `src/tools/os_write.py`, `runner.py`, `portal.py`, `host.py`, `paths.py`, `contain.py`, `tureen.py`; `src/cli/runner.py`; `src/agent_folders.py` or `src/engine/folders.py`; `src/widgets/decision_images.py`, `src/image_files.py`; `src/window_link.py`, `src/widgets/history_sidebar.py`; `src/mcp/client.py`; their tests.

**Out of scope.** Revert All for a run that is not the newest, and a revert from the terminal: both are features, [left open](#left-open). A rejected run's message in a reopened session. The first form's GET stream.

**Done when.** Nine tests, one for each.

---

### WP-222. The chat's answering, onto the shared code

**Builds.** The chat view answers a waiting run through `widgets/answering.py`'s `Answering`, as the Agents tab and the Activity window do; its own `_answer`, `_card_answered` and `_choose` go (step 4, row 31; the brief's "remove what you replace"). What the chat alone has stays the chat's: the search question, and several questions of one stretch answered together.

It is done here because WP-226 changes the same view.

**Reads.** [WP-112](step-4.md#wp-112-the-activity-window), [WP-104](step-4.md#wp-104-the-large-card), [WP-71](step-2.md#wp-71-the-chat-tab).

**Touches.** `src/widgets/chat_view.py`, `src/widgets/answering.py`; `tests/test_chat_view.py` and the tests that click a chat's card.

**Done when.** The chat's card tests pass unchanged in what they click and see. A test answers the same question from a chat tab and from the Activity window, and the second is told it was answered.

---

### WP-223. A changed address asks for the key

**Builds.** Decision 9. When `hosts/update` changes a host's address to another origin (scheme, host or port), the saved key is not kept for it: the keyring entry is removed, the host shows as one that needs its key, and the dialog says why. A change of path alone keeps the key (**proposed**). The dialog may give the new key in the same save.

**Reads.** [WP-54's note](README.md#stage-3-the-types-move) ("a saved key follows a change of a host's address"), [the host calls](../engine-protocol.md#the-calls-written-out).

**Touches.** `src/engine/` (the host calls), `src/host_store.py`, `src/credentials.py`, `src/host_manager.py`; `tests/test_host_calls.py`. Strings.

**Done when.** A test changes an address and the next request carries no key. A path change keeps it. The dialog's words are read in a window.

---

### WP-224. A contained server's network switch

**Builds.** Decision 9. A stdio MCP server that is run contained has a switch, **Network**, on to begin with. Off, its sandbox has no network (`--unshare-net`), as a command's has by default. The switch is shown only while **Contained** is on. Schema version 32: a column on `mcp_servers` (**proposed:** `contained_network`, 1).

**Reads.** [WP-188](step-7.md#wp-188-a-stdio-mcp-server-contained), [WP-192](step-7.md#wp-192-landlock-under-bwrap-with-the-network-on).

**Touches.** `src/mcp_servers.py`, `src/tools/contain.py` (`server_arguments`), `src/engine/servers.py`, `src/widgets/mcp_servers.py`, `src/mcp_import.py` (the export leaves it in), `src/database.py`, `src/search_reader.py`; tests of each.

**Out of scope.** Landlock port rules for a server. Whether a declined bind-back suggestion is remembered.

**Done when.** The arguments, as data, have the flag when the switch is off. A scripted server that tries a loopback listener is refused with it off and connects with it on. A migration test.

---

### WP-225. Replaced turns, in the chat and the export

**Builds.**

- **The reader knows which runs are current.** `read_session` (or the fold) says of each run whether its messages are current, and which run replaced it. Nothing is deleted.
- **The chat draws current turns only.** Where a current turn replaced others, a line under it says so ("2 earlier versions", **proposed**) and opens them in a dialog, read-only, newest first, each with when it was asked. Nothing can be sent from there.
- **A turn that failed and was then replaced** is hidden as any other, which closes [step 8's row 13](step-8.md#left-open) for a chat continued from quick ask.
- **Export.** Markdown has current turns only. JSON keeps every run and marks the replaced ones (**proposed:** `"replacedBy": <run id>`).
- **Only the chat view changes.** The Agents tab and the conversation never have a replaced turn of this kind.

**Reads.** [Scope: what is current](../decisions/re-architecture-scope.md), [`messages` and `message_artifacts`](../storage-schema.md#messages-and-message_artifacts), [rules for a client, as reader](../engine-protocol.md#rules-for-a-client-as-reader).

**Touches.** `src/engine/reader.py` or `src/engine/sessions.py`, `src/widgets/chat_view.py`, `src/chat_run.py` (`exported_runs`, `snapshot`), `src/export.py`; a new small dialog; `tests/test_chat_view.py`, `tests/test_export_files.py`, `tests/test_quick_ask.py` (its test that says the main window "does not leave a superseded turn out" is rewritten, and read by the lead against the old behaviour). Strings.

**Done when.** A session with a turn replaced twice draws one turn and a line; the dialog shows two. Reopened, the same. The Markdown file has one; the JSON file has three, two marked.

---

### WP-226. Run Again and Edit

**Builds.** Decision 5, in the chat tab only.

- **Run Again,** a button on each reply beside Copy Answer. It asks that turn's prompt again, with its attachments and its tools, through `regenerate_params`.
- **Edit,** a button on each of the user's messages. The message's text and attachments go into the composer, which says it is editing and offers Cancel; Send goes through `edit_params`. Cancel puts back whatever draft was there.
- **Either replaces that turn and every turn after it.** On any turn but the last, a question says how many turns will be replaced (**proposed:** asked every time; there is no setting).
- **Refused while the session's run works or waits,** as a send is. The model and options are the composer's as they stand, as for a send.
- **The run kind checks what the view sends.** A `supersedes` that names messages of the session which are not a whole tail of its current turns is refused in words (**proposed:** by the chat kind, for a request made by `regenerate_params` or `edit_params`'s shape; quick ask's Retry names a tail and passes). Today an id that matches nothing is skipped silently.
- **Not built:** the same in the command line; in the single-response tab; branching, where both versions stay live.

**Reads.** [Step 2's row 21](step-2.md#left-open), [the chat run, as built](../engine-protocol.md#what-the-walks-found), WP-225 above.

**Touches.** `src/widgets/chat_view.py`, `src/bubbles.py`, `src/ai_bubble.ui`, `src/widgets/composer.py`, `src/chat_run.py`; `tests/test_chat_run.py`, the chat view's tests. Strings.

**Done when.** Tests click each button in a window, mapped and sensitive: Run Again on the last reply, and on an earlier one with the question; Edit, sent; Edit, cancelled, the draft back; both refused while a run works; a turn with an image and a tool. The provider is given what a new chat with the same turns would be given.

---

### Stop and look

The lead builds and installs natively and gives the user a list. What they report is written here before WP-227.

| | What | Expected |
| --- | --- | --- |
| 1 | In a chat of four turns, **Run Again** on the last reply. | A new reply in its place; "1 earlier version" under it, which opens the old one. |
| 2 | **Edit** the second message, change it, send. | A question names three turns; then the chat has two turns and a line. |
| 3 | **Edit**, then Cancel. | The composer is as it was. |
| 4 | Export that chat as Markdown and as JSON. | Current turns in the first; everything in the second. |
| 5 | Search the sidebar for words of a replaced reply. | Not found. |
| 6 | Change a host's address to another server. | Its key is asked for again. |
| 7 | A chat's approval card, answered; the same question answered from the Activity window. | As before WP-222. |

---

### WP-227. The settings file, and its export

**Builds.** `src/settings_file.py`, headless, and `settings/export`.

- **The document (proposed):** `{"format": "tureen-settings", "version": 1, "exported": <time>, "tureen": <version>}` and seven members: `settings` (key, profile, value: only what is set, never a default), `rules`, `allowedModels`, `roles`, `hosts`, `mcpServers` and `folders`. No session's own settings. No tool lists a server gave, no fingerprints, no `seen` path.
- **A secret is never written.** A host's key, the password in a host's address, a server's secret header or variable and a folder's secret variable are each `{"secret": true}`. A test fails if any value from the keyring's fake is in the file.
- **`settings/export`** (Read) builds the document, stores it as an artifact and answers its `artifactId`, as `sessions/export` does.
- **The version rule,** as a recipe's: a higher version is refused whole, with "made by a newer version"; an unknown member or field is refused by name.
- **A JSON Schema for the document** is kept with the source and the daemon checks what it writes against it.

**Reads.** [Settings storage, decided on 2026-11-28](../decisions/settings-storage.md#still-open), [the settings calls](../engine-protocol.md#tureens-own-calls), [settings inventory](../settings-inventory.md).

**Touches.** New `src/settings_file.py`; `src/engine/settings.py`, `own.py`, `calls.py` (`OWN_ACCESS`), `client.py` (`MIRRORED`); `tests/test_own_calls.py` and `tests/test_socket.py` (their hand-kept lists), a new `tests/test_settings_file.py`.

**Done when.** A store filled with one of everything exports a document that passes the schema and holds no secret. A marked command may export.

---

### WP-228. Import: what is applied and what waits

**Builds.** `settings/import` and `settings/confirmImport`, by decision 4.

- **Every descriptor says `imports`: `apply` or `confirm`** (**proposed**), with no default; a test fails for one that says neither. `confirm` for every `limits.*` and `approval.*`, `agent.contain`, `agent.hide_home`, the ports, the secret patterns, `mcp_server.*`, `mcp_client.*`, `default_model` and `quick_ask.model` (a model is a host that is sent the user's words). The lead's first cut; the user reads the list at the stop.
- **`settings/import`** (Write): `artifactId`, `filename`. The file is checked whole first; a bad one changes nothing and is refused with its reason. Settings marked `apply` are set (`set_by: import`, `set_ref`: the file's name). Everything else becomes a list of **changes**, each with what it is, what is there now and what it would become, and is kept under an `importId`. Answers `applied`, `waiting`, `importId`.
- **A change is one of:** a setting; a rule added; the allowed models of a profile; a role's binding; a host added or changed; a server added or changed; a folder granted or its trust changed.
- **Nothing is removed by an import.** What the file does not name is left. A rule is added only.
- **What matches what (proposed):** a host by its name and type; a server by its name; a folder by its real path; a rule by its whole content.
- **`settings/confirmImport`** (Window): `importId`, `accept` (which changes). Applied through the stores' own checks, each recorded as `import` with the file's name. Then:
  - a host or server whose secret was a marker is one that asks for it;
  - a server arrives switched off and unaccepted, as the server list's import does;
  - a folder is granted only if its path is there and is a folder, and never in the Flatpak, where a grant is the portal's to give: there it is listed as not importable;
  - an allowed model or a binding that names a host the store does not have after the import is refused by name.
- **A waiting import** is kept until confirmed, dismissed (`accept: []`) or the daemon stops. `notifications/settings/import_waiting` tells a window (**proposed**).

**Reads.** The same as WP-227; [the layering rule](../decisions/settings-storage.md#the-layering-rule); [SS7, a rule's arrival](../decisions/settings-storage.md); [WP-157](step-6.md#wp-157-import-and-export).

**Touches.** `src/settings_file.py`, `src/settings_descriptors.py`, `settings_policy.py`, `settings_registry.py`, `src/engine/settings.py`, the stores' `add` paths (`rule_store`, `host_store`, `mcp_servers`, `agent_folders`, `settings_store`); the hand-kept lists as in WP-227; `tests/test_settings_file.py`, `tests/test_settings.py`, `tests/test_settings_store.py`.

**Done when.** A table test: each kind of change, new and changed, waits and is applied only by a window. A command's import sets a plain setting and leaves a looser limit waiting. A file with a secret marker gives a host that asks. A bad member, a newer version and a file over the size are refused with nothing changed. An export imported into an empty store and exported again is the same document, but for its time.

---

### WP-229. Export and import, in the window and the command

**Builds.**

- **Preferences, General:** a group "Settings File" (**proposed**) with **Export…** and **Import…**, through `Gtk.FileDialog`. Export says where it wrote and that no key is in the file.
- **The confirmation.** After an import, and when a window gains focus while one waits: a dialog lists what was applied and, under it, each change that waits, in words, with a switch, all off to begin with (**proposed**), grouped by kind. Apply Selected, and Dismiss. The rows reuse `recipe_form`'s presentation of what tightens and what changes.
- **`tureen settings export [-o FILE]`** writes the file, or prints it. **`tureen settings import FILE`** prints what was applied and, where changes wait, "N changes wait for confirmation in Tureen's window" with each in a line, and ends with status 0; a refused file ends with 2 (**proposed**). `--json` gives the call's answer. A marked command may export and not import.
- **Preferences reads again** after an import is confirmed and after the window attaches to a daemon again: `directory.restart` tells of settings, rules, roles and servers too (step 2, row 20).
- **Completion, the manual page and the help** gain the two words.

**Reads.** [Command line: settings](../tureen-cli.md), [WP-89](step-3.md#wp-89-history-settings-and-rules), [WP-115](step-4.md#wp-115-recipes-in-the-window).

**Touches.** `src/preferences.py`, a new dialog under `src/widgets/`, `src/window.py`, `src/directory.py`; `src/cli/settings.py`, `names.py`, `complete.py`, the manual page and the three completions; `tests/test_preferences.py`, `tests/test_cli_history.py` (WP-89's commands), `tests/test_cli.py`, `tests/test_cli_complete.py`. Strings.

**Done when.** Tests click Export and Import in a window against a file the test made, accept two of three changes and see two applied. The command's three endings. Preferences shows an imported value without being reopened.

---

### WP-230. A recipe for the New Agent

**Builds.** Decision 2.

- **The format gains one field, `preset`** (**proposed:** `"conductor"`, the default, or `"agent"`), in format 1: no release has read a recipe, so the number stays. `"agent"` with `steps` is refused: a file's fixed steps do not write files or run commands.
- **A folder is given at the run, never in the file.** `tureen recipe run --folder PATH`, with `tureen run`'s rules for a folder not yet granted. On the recipe's form, the folder picker the New Agent has. Without one, a recipe for the New Agent does not start, and says so.
- **Its session has the New Agent preset:** the OS tools, the agent's prompt for working on files with the recipe's `system` after it, containment and the Folders page's settings as for any New Agent. The recipe's `tools` may narrow the OS tools as it narrows the others.
- **Unattended.** `whenUnattended` holds as today. A recipe for the New Agent with no terminal and no window is refused unless its folder is granted and every question it could ask is ruled on, as `tureen run --folder` is.
- **The checks say what a file would do.** `recipes/check`, the import dialog and `--explain` say "Works in a folder you choose, with the agent's file and command tools" under Changes.
- **Save Task as Recipe** in a New Agent's session writes `preset: "agent"`; the folder is not saved. Save Run as Recipe (fixed steps) stays refused there.
- `loop.py`'s sentence and the pages that say a recipe never has the OS tools are corrected.

**Reads.** [WP-113](step-4.md#wp-113-recipes-the-format-and-the-store) to [WP-116](step-4.md#wp-116-tureen-recipe), [WP-180](step-7.md#wp-180-the-new-agent), [WP-184](step-7.md#wp-184-the-command-line), [step 7's decisions](step-7.md#decided-on-2026-12-05).

**Touches.** `src/agent/recipe.py`, `player.py`, `presets.py`, `loop.py`, `saving.py`; `src/engine/recipes.py`; `src/widgets/recipe_form.py`, `recipe_dialogs.py`; `src/cli/recipe.py`; `tests/test_recipe*.py`, `tests/test_cli_recipe.py`, `tests/test_agent_session.py`. Strings.

**Done when.** A scripted model in a recipe for the New Agent edits a file in a folder the test made. The same recipe with no folder, with `steps`, and imported (its Changes line) each have a test. A Conductor's recipe behaves as before.

---

### WP-231. A recipe's check

**Builds.** Decisions 2 and 3.

- **The field (proposed):** `check: {"command": "…", "tries": 1}`, for `preset: "agent"` only; `tries` from 1 to 3. `recipes/check` refuses a command the blocked list would refuse, and a git line that would change a repository, before the recipe is saved.
- **When it runs.** After the model's last answer, and after `result` fits where there is one. The player makes one call of the `shell` tool with the command, in the working folder: it goes through the executor, so it is contained where commands are, asked about where a model's command would be, logged, and drawn as a command card marked as the recipe's check.
- **Exit status 0:** the run completes.
- **Anything else:** the command's output, cut to the tool's own limit, goes to the model as a turn that says the recipe's check failed and to fix the work; the loop goes on; at its next answer the check runs again. After `tries` such turns a failure ends the run as failed with the code `check`, and the output is in the closing's words. `tureen recipe run` ends with the status a failed run has.
- **The run's own limits hold throughout:** turns, cost, the time a command may take. A limit reached while fixing ends the run as a limit does.
- **A check that is refused or not answered** (blocked, declined on its card, nobody there) fails the run with the code `check` and the reason; it is never taken as passed.
- **What a file would do is shown** wherever WP-230 shows it: "When the run ends, runs this command in the folder: …".

**Reads.** [WP-114](step-4.md#wp-114-the-recipe-player), [WP-177](step-7.md#wp-177-the-shell-tool), [WP-172](step-7.md#wp-172-policy-for-paths-and-commands), [Conductor: recipes](../conductor.md).

**Touches.** `src/agent/recipe.py`, `player.py`; `src/widgets/recipe_form.py`, `recipe_dialogs.py`, the command card; `src/cli/recipe.py`, `run.py` (`recipe_ending`); `tests/test_recipe_run.py`, `tests/test_cli_recipe.py`. Strings.

**Done when.** With a scripted model and a command the test wrote: passes first time; fails, the model fixes the file, passes; fails every time with `tries` 2 (three runs of the command, the code `check`); a blocked command refused at the check; declined on the card; a turn limit reached while fixing.

---

### WP-232. MCP roots

**Builds.** Decision 7.

- **A switch on each server,** "Tell this server the agent's folders" (**proposed**), off to begin with. Schema version 33: a column on `mcp_servers` (**proposed:** `roots`, 0). A change takes effect at the server's next connection, since a capability is stated as a connection opens; the page says so.
- **With it on, the client declares `roots`** to that server, in both forms. With it off nothing changes: the request is refused as today.
- **`roots/list`, asked while one call of a run waits:** the run's working folder and its other folders, each as a `file://` URI of its real path (`paths.real`, in the Flatpak the host's) with its last part as the name. A run with no folder, and a request tied to no call or to several, get an empty list.
- **The second form:** a request for roots among a result's input requests is answered and the call retried, as an elicitation is.
- **`notifications/roots/list_changed` is never sent** and the capability says `listChanged: false`.
- **The servers page** shows the switch for every server, with a line that a server over HTTP is told the paths too.
- **The settings file** carries the switch (WP-227's schema gains it in this package).

**Reads.** [MCP client: what servers may ask](../mcp-client.md#what-servers-may-ask-of-tureen), [WP-159](step-6.md#wp-159-a-servers-questions), [WP-171](step-7.md#wp-171-folders), [WP-186](step-7.md#wp-186-the-flatpak-a-granted-folder).

**Touches.** `src/mcp/client.py`, `client_http.py`, `src/tools/mcp.py`, `src/mcp_servers.py`, `src/engine/servers.py`, `src/widgets/mcp_servers.py`, `src/mcp_import.py`, `src/settings_file.py`, `src/database.py`, `src/search_reader.py`; `tests/test_mcp_client*.py`, the conformance job's expected-failures file if a roots scenario now passes.

**Done when.** A scripted server asks during a New Agent's call and gets the run's two folders; during a chat's call, an empty list; with the switch off, the error as before; in the second form, the retry. A migration test.

---

### Stop and look again

A list for the user, native, before the words and the Flatpak. Their report is written here.

| | What | Expected |
| --- | --- | --- |
| 1 | Preferences → **Export…**; open the file. | Hosts, servers and folders are there; no key is. |
| 2 | Edit the file: a looser limit, a new rule, a plain setting. **Import…**. | The plain setting is applied; the other two wait in a dialog, off; accepting one applies one. |
| 3 | `tureen settings import` of the same file, Tureen open. | The command says what waits; the window shows it. |
| 4 | A New Agent's session: **Save Task as Recipe**, give it a check (`python3 test_calc.py`, in a scratch repository), run it with a folder. | The agent works; the check's card; the run completes or, with the test broken, the model is told and tries again. |
| 5 | Import a recipe file that has a check. | The dialog shows the command before anything is saved. |
| 6 | If wished, a real MCP server that asks for roots, its switch on. | It is told the run's folders. |
| 7 | The list of settings an import applies without asking (WP-228). | The user reads it and moves what they wish. |

A real model is used only with the user's go-ahead for which one.

---

### WP-233. Words

**Builds.** What says more than is so, or less, in all 14 catalogues.

- **The Folders page's description and the home-folder warning** ("never reach Tureen's own data": a model's read there is asked about, and a typed call reads it) (step 7, row 21).
- **`tureen tools call`'s help,** which still says a changing call is asked about on the terminal.
- **"Allow Once" in an Ask Before Writing folder** (decision 9): the card says the run's later changes, the commit included, go through too. **Proposed:** the button reads "Allow for This Run" there, as the option it already is elsewhere, and the card's line says what that covers.
- **The first search switch's label** says "chats" where all six kinds are found (step 8).
- The pot is made again, which also corrects the location comments of the rule's words (step 3, row 31).

**Reads.** The rows named.

**Touches.** `src/settings_descriptors.py`, `src/widgets/agent_folders.py`, `src/cli/tools.py`, `src/tools/executor.py`, `po/`; the tests that pin these words.

**Done when.** `test_i18n` passes. Each changed sentence is read against what the code does, by the lead.

---

### WP-234. Documentation

**Builds.** `documentation/`: Run Again, Edit and earlier versions in `chats.md`; a section on the settings file in `data-and-upgrades.md` or a page of its own (the package's choice), with what an import applies and what waits; recipes for the New Agent and the check in `recipes.md`; roots and the network switch in the MCP servers' page; the changed address in the hosts' page; `command-line.md` for `settings export`, `settings import` and `recipe run --folder`. Every "not built" these pages say of the above goes.

**Done when.** A test holds the new pages' setting names, commands and quoted labels to the source, as `test_desktop_documentation` does. The link check is clean.

---

### WP-235. The Flatpak, built for the user's desktop

**Builds.** What the user installs at the next stop, and nothing on their desktop.

- The Flatpak is built from the step's branch as a bundle, or the steps to build it are written down, whichever the disk allows (about 1 GB is free; the lead asks before a build that needs more).
- **The list for WP-236** is written in full, in the order that changes installs once, with how the native install is put out of the desktop's way and put back.
- **Read before the stop, not tried:** what the portal's Notification call needs of its caller in a Flatpak (`/proc/<pid>/root` again, or the instance's own id), so that the stop's first row has an expectation; the Background portal's call, for D12.

**Done when.** The bundle or the steps exist, and the list is on this page.

---

### WP-236. The Flatpak on a real desktop, with D12

A stop for the user. The lead runs nothing on the desktop. With the Flatpak installed and no native install of the same id beside it:

| | What | Expected |
| --- | --- | --- |
| 1 | **Notices.** A run that waits with the window closed; a run that finishes with nobody attached. | Unknown: the portal may refuse the daemon as it did natively. What the daemon's log says is written down. |
| 2 | Desktop search: off to begin with, on, a title, message text, a result opened with Tureen closed. | As natively; the provider started from the exported service file. |
| 3 | Open With for an image and a text file from a folder the Flatpak cannot see. | Attached; nothing sent. |
| 4 | Quick Ask from the launcher; `flatpak run … quick-ask`; a key bound to that command; **Set Shortcut…**. | As natively; the portal's row was never tried here. |
| 5 | `tureen run` in a terminal with a tool that asks. | The question on the terminal, or what `/dev/tty` gives there (step 3, row 25). |
| 6 | **Add Folder…** with the file dialog; an agent's command in it. A folder after a `--filesystem=` override, if wished. | The real path both ways (step 7, row 17). |
| 7 | This step's features: Run Again, an export and an import (a folder in the file is listed as not importable), a recipe for the New Agent in the workspace, roots to an HTTP server if wished. | As natively, but for the folder. |
| 8 | **D12.** With a long run working and the window closed: `flatpak kill`; an update of the app (a second install of a rebuilt bundle); logout and login. | What happens to the daemon and the run each time. A run cut off is closed as interrupted at the next start. |
| 9 | **D12.** With only the daemon alive: GNOME's Background Apps list. | Whether Tureen is listed, and what its row offers. |

**Done when.** The user's report is on this page, each row as pass, fail or not tried, with the daemon's log lines for row 1.

---

### WP-237. What the Flatpak showed

**Builds.** Whatever WP-236 found, each a fix with a test. Sized for one certain thing:

- **The daemon's notices in the Flatpak,** if row 1 fails. The route is the user's to choose once the trial has shown what the portal says. The candidates, none preferred before the trial: the window's process sends for the daemon while one is attached, and the daemon sends alone only when none is; a small helper process, dumpable, started by the daemon to make the one call; the Background portal's status with no notice. Whatever is chosen, the daemon stays not dumpable.
- **D12's answers** go into [PM7](../decisions/process-model.md#pm7-the-daemons-life): whether the Background portal must be asked, and how a run cut off is told.

**Done when.** Each failed row of WP-236 is fixed and tried again by the user, or listed in [Left open](#left-open) with why.

---

### WP-238. The release entry

**Builds.** With the user, since each is theirs to set.

- **The version and its date** in `meson.build`, `src/main.py` and a new `<release>` in the metainfo. The number is the user's; the plan has called it a major version since 2026-11-27.
- **The release text,** from [WP-41's proposal](README.md#stage-4-closing-step-1), corrected: the backup's name is the one the shipped schema version gives, and the text says what is new in a few lines. The same day's take-over rule is said: a database at this version is not opened by an earlier build.
- **The README's statement on how the code was written.** The lead drafts it once the user has read Flathub's Generative AI policy at its source; the user edits it; it is committed alone (decided on 2026-11-28).
- **CI's Flatpak install** is tried once without `--no-static-deltas` ([step 5](step-5.md#left-open), row 13); the flag goes if the jobs pass.
- **The suite's time.** It takes 41 to 57 minutes against a limit of 90. Looked at, not changed, unless this step's tests push it past 70: then the slowest files are named and the user decides whether the suite is split.

**Done when.** The entry validates (`appstreamcli`), the README has the statement, and CI is green on the commit.

---

### WP-239. Closing step 9

**Builds.** The pages brought up to what was built: this page's "Done on" notes; the plans' pages (Conductor's recipes, the MCP client's roots, the command line, settings storage, the schema, the protocol's calls, the settings inventory); every row of every step's "Left open" marked closed, kept or later; the README's gates left with only what needs another machine or the old line.

**Done when.** Every **proposed** on this page is settled or listed. The link check is clean. CI is green in all four jobs on the step's last commit.

---

## Left open

| | What | Where it goes |
| --- | --- | --- |
| 1 | D2, D3 and D8 again on x86 Ubuntu and on Fedora; Landlock's rule for Unix sockets on a 7.1 kernel. | A gate before a release; they need other machines. |
| 2 | The old line's last release, which announces the upgrade and offers an export. | A gate before a release; built on the old line. |
| 3 | B14's second look at quick ask. | When Warty's design is published (expected January 2027). |
| 4 | Run Again and Edit outside a chat: an agent's session, the single-response tab, the command line. Branching, with both versions live. | Later, if wanted (decision 5). |
| 5 | A recipe of fixed steps with the OS tools; recipe branches and loops; the mixed form; sub-recipes; a date variable. | Later (decision 2; step 4's row 1). |
| 6 | Roots announced as they change; roots for a contained server from its own folders. | Later, if a server needs them (decision 7). |
| 7 | Named settings profiles (B8); a session's own settings in the file; an import that removes what the file does not name. | Later. |
| 8 | Revert All for a run that is not the newest; a revert from the terminal. | Later; features, not faults (step 7's row 22). |
| 9 | A rejected run's message in a reopened session; a tab closed after its connection was lost does not stop its run; the first form's GET stream. | When wanted (step 1; step 2's row 19; step 6's row 11). |
| 10 | Real SSH, cron and lingering; a key by variable or file (D6, D11). | Measured first; the documentation says they are not. |
| 11 | The rows of steps 3 to 6 marked "when wanted" or "the user's" that this step does not name. | They stand as they are; WP-239 marks each. |
| 12 | The names, numbers and shapes marked **proposed** on this page. | Settled by the lead at the start of the package that needs each; the list of settings an import applies is the user's at the second stop. |

## Related

- [Development plan](README.md), [step 2](step-2.md), [step 3](step-3.md), [step 4](step-4.md), [step 5](step-5.md), [step 6](step-6.md), [step 7](step-7.md), [step 8](step-8.md), [agent brief](agent-brief.md), [lead prompt](lead-prompt.md), [source map](source-map.md), [baseline](baseline.md).
- [Settings storage](../decisions/settings-storage.md), [re-architecture scope](../decisions/re-architecture-scope.md), [process model](../decisions/process-model.md), [containment and the Flatpak](../decisions/containment-and-flatpak.md).
- [Conductor](../conductor.md), [MCP client](../mcp-client.md), [command line](../tureen-cli.md), [GNOME desktop integration](../gnome-desktop-integration.md), [engine protocol](../engine-protocol.md), [storage schema](../storage-schema.md), [settings inventory](../settings-inventory.md), [architecture](../architecture.md).
