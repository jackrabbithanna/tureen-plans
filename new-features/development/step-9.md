# Step 9: the loose ends, three features, the Flatpak and the release entry

Written on 2026-12-11. This page cuts step 9 of the [development plan](README.md) into packages, WP-220 to WP-239. The cutting, the order and the sizes are my proposal. What the user decided is in [one table](#decided-on-2026-12-11); everything else that is new is marked **proposed**.

**Closed on 2026-12-13:** WP-220 to WP-239 built. The release's version is not changed: it will be 1.0.0, at a date the user has not picked ([WP-238](#wp-238-the-release-entry)). What is left is under [Left open](#left-open).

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

- **None of it is built** (the file and `settings/export` since WP-227). The protocol names three calls: `settings/export` (Read, gives an `artifactId`), `settings/import` (Write, gives `applied`, `waiting` and an `importId`) and `settings/confirmImport` (Window). ✓ "A waiting import is kept until the daemon stops."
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

**As built on 2026-12-12 (`b79a821`).** One build round, read and run by the lead. Both failures were reproduced here, under load (four busy loops on four cores): each failed within 15 runs before the change, and passed 100 of 100 after it, plain and under load.

- **The SIGTERM test: the application's fault,** in the server's stop. The daemon stops the engine, then the server. The engine ends a run's feed, and the stream's closing answer is *queued* on the connection (`Stream.end`); the connection's writer thread has yet to take it. `Server.stop` then closed each connection with no drain, which clears the queue and shuts the socket: if the writer had not run in between, the client saw end of file and a truncated stream. Every client of a stopping daemon could lose a stream's last answer so. **Fixed:** `Server.stop` closes each connection with `drain=True` (what is queued is written, nothing new is taken, the writer shuts the socket itself), waits for the writers `DRAIN_SECONDS` (2 s) at most within its own deadline of 5 s, and cuts a connection whose client reads nothing. The protocol, the order of the daemon's stop and `daemon.py` are unchanged.
- **The same-behaviour test: the test's fault.** It subscribes to a run straight after sending, while the run may be writing. A reader that joins late is given the text so far as one passing piece with no `sequence`, then the live pieces; the protocol says so ("Replay gives the same content in fewer pieces"). So the count of pieces depends on when each side joined, and the test compared pieces. **Fixed:** it joins consecutive passing pieces of one thing on both sides before comparing.
- **Three tests in `tests/test_socket.py`:** a stream ended before the stop has its end written before its connection closes (fails without the fix, `(None, True) != ('finished', False)`; the race is made certain by a queue of the test's own, no sleep); a client that reads nothing holds the stop no longer than the drain; a reader that joins in the middle of a message holds what one that joined first holds.
- **The delay aid did not apply:** neither test hands anything over with `GLib.idle_add`. The "hundred delayed runs" of this package's "done" were a hundred runs under load. **Corrected on 2026-12-12.**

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

**As built on 2026-12-12 (`e893d9a`).** One build round and one fix round, read and run by the lead. **Eight of the nine were built then; the image bound on the same day, in `c0e7b03`** (see the last point).

- **The diff header:** `os_write.header(path, working)`: the path from the working folder where the file lies inside it, else the whole path without its first slash (`a/sub/a.txt`, `a/var/tmp/other/b.txt`). The result's sentences and the card keep the whole path.
- **No bytecode:** `('PYTHONDONTWRITEBYTECODE', '1')` in `runner.FIXED`. **The plan was wrong about the Flatpak's runners:** neither keeps a list of its own; `portal.py` and `host.py` both call `runner.environment`. A test of each holds the variable. **Corrected on 2026-12-12.**
- **`--trace`:** the printer keeps each command's latest output and prints the unshown last line when the call has its result, before the "answered" line. **A limit:** the runner sends a command's output at most twice a second and not once more at its end, so the tail of a command that ends between two sendings is seen only in the "answered" line, as before.
- **`folders/list`:** `tools.git.changed_configs` and `looked_again` (`LOOK_MOST = 8`, `LOOK_SECONDS = 5.0`, both **settled** as proposed). "8 at a time" is at most eight git starts for one listing, in all folders together, run at once on a thread each; the listing waits five seconds more at most for the runner to have ended one that gave no answer. A repository past the eight, one that gave no answer and one whose git failed have `notLooked: true` in the folder's `remotes` (new, optional, in `own.py`'s schema). The window's Look Again leaves out a repository with nothing to list, so that one that is only `notLooked` asks no question with an empty list; no string was added. A folder's own record (after add or update) is bounded the same way.
- **`generate_text`:** with no text and `done_reason == 'length'` (every provider passes it so), "The reply of {model} on {host} was cut: it reached its token limit before it gave any text[, having spent them on reasoning]. A larger max_tokens leaves it room to answer." "Empty" otherwise.
- **The sidebar's reload:** `window_link._reload` and `history_sidebar.reload` return where the window's `WorkerPool` is `closed`.
- **The secrets' exceptions:** **the plan named the wrong files:** the default list is the constant `tools.os.SECRET_PATTERNS`, not a setting (`agent.guarded_files` holds the user's additions alone), so no database holds an old default. `tools.os.SECRET_EXCEPTIONS` holds the four names; `Guarded` leaves them unmatched by Tureen's patterns of one part, case aside, and still matched by a pattern of the user's, by `.ssh/*` and by any pattern of several parts. `contain.scan` follows, unchanged itself. **A third user the plan did not name, `tools.git.excludes`:** its glob `**/.env.*` would have left `.env.example` out of `git add`, `diff` and `show`. It keeps every glob unless a file of one of the four names, covered by nothing else, is among the listed changes; then that one pattern goes by the listed files' names, as it already did for a file named exactly. **Corrected on 2026-12-12.**
- **The probe:** a `server/discover` result with no list of `supportedVersions` is sent `initialize`, and the first form remembered.
- **Tests:** one or more for each of the eight, each failing with its fix taken out (shown on a scratch copy): in `test_os_write`, `test_runner`, `test_portal`, `test_flatpak_host`, `test_cli_agent`, `test_os_git` (`LookAgainTests`, and the excludes), `test_agent_folders` (the listing through the engine: eight starts for two folders of five), `test_agent_folders_page`, `test_model_tools`, `test_history_sidebar`, `test_os_read`, `test_contain`, `test_mcp_client_forms`. No new test file, so nothing joined `tests/run_core.py`. `test_window_modes`' count of `test_history_sidebar` is 14.
- **For WP-234:** `documentation/os-agent.md` lists the fixed variables without `PYTHONDONTWRITEBYTECODE=1` (about line 92) and says the patterns cover `.env.example` and `cacert.pem` (about line 110); the engine's protocol page has no `notLooked`.
- **The image bound, built on 2026-12-12 (`c0e7b03`)** as the user decided (a header reader of Tureen's own, 64 million pixels). One build round and one fix round, read and run by the lead.
  - `src/image_bounds.py`, headless: `MOST_PIXELS`, `kind`, `size`, `check`; `Refused`, `TooLarge`, `Unreadable`. Read: PNG (IHDR first), JPEG (the first frame marker, as libjpeg reads to it), GIF (the screen, or the first image where it reaches further), WebP (VP8, VP8L, and VP8X's canvas with every frame inside it), TIFF (the first directory, both byte orders, BigTIFF), BMP (core and info headers). No decompression, no recursion, every loop bounded.
  - **A known format whose size cannot be read is refused too**, as a decoder would refuse it later. Any bytes that begin `BM` count as BMP.
  - **Two ways past it found by the lead's review and closed:** a TIFF tag given twice (the reader took the last, libtiff the first: now refused), and a WebP canvas smaller than the frame inside (now the largest of the canvas and every frame).
  - `image_files.texture(data)` is the one decoding of a file's image; `image_files.bounded(data)` the check alone, for `image_convert`'s `PixbufLoader`. Used by Open With, the composer (four places), `decision_images.load`, `image_results`, the knowledge import and views. A refusal is a `GLib.Error` in Gdk's texture domain, so each place takes its path for an image that cannot be read; the log has the declared size and the bound. `test_architecture` holds that no other file names a decoder.
  - **No new string.** Two places already show a decoder's own message to the person (the composer's import toast and the send error): there a refused image reads "Image size 30000x30000 too large", untranslated, as GTK's own would.
  - **What stays bounded by bytes alone:** formats the reader does not know, which only a pasted file path or an attachment can bring (AVIF, HEIF, JPEG XL, SVG, ICO, TGA and the like); and a texture pasted from the clipboard, which GTK decodes before Tureen sees it. Open With and the knowledge import admit only the four formats read here.
  - Tests: new `tests/test_image_bounds.py` (15, headless, **added to `tests/run_core.py`**), `tests/image_kit.py` (a 33-byte PNG that declares 30000 × 30000, and the decoders watched), and one test at each place that the image is refused without reaching a decoder.
  - **For WP-234:** `documentation/desktop.md` near line 59 lists the largest files; it should name the pixel bound and what stays bounded by bytes alone.

---

### WP-222. The chat's answering, onto the shared code

**Builds.** The chat view answers a waiting run through `widgets/answering.py`'s `Answering`, as the Agents tab and the Activity window do; its own `_answer`, `_card_answered` and `_choose` go (step 4, row 31; the brief's "remove what you replace"). What the chat alone has stays the chat's: the search question, and several questions of one stretch answered together.

It is done here because WP-226 changes the same view.

**Reads.** [WP-112](step-4.md#wp-112-the-activity-window), [WP-104](step-4.md#wp-104-the-large-card), [WP-71](step-2.md#wp-71-the-chat-tab).

**Touches.** `src/widgets/chat_view.py`, `src/widgets/answering.py`; `tests/test_chat_view.py` and the tests that click a chat's card.

**Done when.** The chat's card tests pass unchanged in what they click and see. A test answers the same question from a chat tab and from the Activity window, and the second is told it was answered.

**As built on 2026-12-12 (`c4b8490`).** One build round, read and run by the lead.

- **`ChatTab.answers`** is an `Answering`, made as the Agents tab makes its own (`profile='tab'`; `blocked` is the tab closing, the application quitting, or the newest run not followed). Gone from `chat_view.py`: `_answer`, `_read_generation`, `_open_questions`, `_ready`, `_choose`, `_role_picker`, and `_generations`, `_choices`, `_answering`, `role_pickers`; about 95 lines fewer.
- **`_card_answered` stays, as three lines of routing,** where the plan said it goes: a question of the executor's goes to `answers.answered`; the two that are the chat's own (the failed search, an outside server's start out of time) are sent with `answers.answer`, since their stale words are "Not answered" and not `Answering`'s. The tool round is sent the same way.
- **`Answering.answer(task_id, make, stale='', done=None)`:** `done()` once the answer was taken, for the round's typed results; a held answer carries it. Nothing else of `answering.py` changed, and the Agents tab and the Activity window pass none.
- **What changed for a chat:** a card of the executor's may be pressed as soon as the run waits and is followed, before its generation is read; the answer is held and sent once it is read, as in the other two views. The chat's own two questions and the tool round are offered only once the generation is read, as before. Nothing drawn and no word changed.
- **Tests:** `test_activity_window`'s `test_a_question_a_chat_s_tab_answered_first_is_refused_from_the_page_and_said` (the plan's), and `test_chat_view`'s `test_the_card_may_be_answered_before_the_generation_is_read_and_the_answer_is_held`. In `test_chat_view`, `test_knowledge` and `test_mcp_runs_view` only the reach into a removed private name changed (`_answering`, `_generations`, `_ready`); no click and nothing asserted of what is seen. No new test file.
- [Step 4's row 31](step-4.md#left-open) is closed by this.

---

### WP-223. A changed address asks for the key

**Builds.** Decision 9. When `hosts/update` changes a host's address to another origin (scheme, host or port), the saved key is not kept for it: the keyring entry is removed, the host shows as one that needs its key, and the dialog says why. A change of path alone keeps the key (**proposed**). The dialog may give the new key in the same save.

**Reads.** [WP-54's note](README.md#stage-3-the-types-move) ("a saved key follows a change of a host's address"), [the host calls](../engine-protocol.md#the-calls-written-out).

**Touches.** `src/engine/` (the host calls), `src/host_store.py`, `src/credentials.py`, `src/host_manager.py`; `tests/test_host_calls.py`. Strings.

**Done when.** A test changes an address and the next request carries no key. A path change keeps it. The dialog's words are read in a window.

**As built on 2026-12-12 (`2bf3733`).** One build round, read and run by the lead.

- **Settled:** an origin is scheme, host name and port; scheme and name compare without case; a default port written out is the same origin (`https://x`, `https://x:443`). A change of path alone, a trailing slash, or of a user and password in the address, keeps the key. Any doubt (an address that cannot be parsed) counts as another origin.
- **Where the rule is: the plan named the wrong files.** Whether a key stays was already decided in one place, `providers/base.py`'s `keeps_key`, which the store (`storage._save_host`) and the host editor (`directory.HostType.keeps_key`) both ask; within one type it said yes to any address. It now asks `same_origin` there. The store already removed the keyring's entry and forgot the session's key where the answer is no, so `host_store.py` and `credentials.py` did not change. **Corrected on 2026-12-12.**
- **`hosts/update` gives back `keyRemoved`** (required in its result's schema, `own.HOST_RECORD` plus the flag): true where the host had a key before (saved or the session's), has none now, `clearKey` was not asked, no new key was given and the type takes a key.
- **The window:** the host manager shows an alert under the host's name: "Its address now names another server, so its saved API key was removed and is not sent there. Edit this host to enter a key for the new address." (one new string, in the 14 catalogues). The host then shows as any host with no key. Before the save, the editor's hint under the key field already changes from "Leave blank to keep the existing key." once the address typed is another origin; a key typed then is saved for the new address and nothing is said.
- **A type that requires a key** has a fixed address (Ollama Cloud, OpenRouter, Vercel, OpenAI), so only the types whose key is optional (OpenAI-compatible, LM Studio) can move with a key.
- **The command line** has `hosts list` and `hosts test` only; nothing to change.
- **Tests:** `test_host_calls.MovedAddressTests` (four, in process and over the socket: the next request's `Authorization` read at a scripted server of the test's own; a path; the default port and the case; a new key with the move) and `test_cloud.HostEditorTests.test_an_address_moved_to_another_server_is_saved_without_its_key_and_the_window_says_why`. One existing test that held the old rule (a key kept at another port) now moves along a path. `test_window_modes`' count of `test_cloud` is 10. No new test file.
- **For WP-234:** `documentation/hosts-and-providers.md` (about line 75) says a blank key field keeps the key, with no word of the address.

---

### WP-224. A contained server's network switch

**Builds.** Decision 9. A stdio MCP server that is run contained has a switch, **Network**, on to begin with. Off, its sandbox has no network (`--unshare-net`), as a command's has by default. The switch is shown only while **Contained** is on. Schema version 32: a column on `mcp_servers` (**proposed:** `contained_network`, 1).

**Reads.** [WP-188](step-7.md#wp-188-a-stdio-mcp-server-contained), [WP-192](step-7.md#wp-192-landlock-under-bwrap-with-the-network-on).

**Touches.** `src/mcp_servers.py`, `src/tools/contain.py` (`server_arguments`), `src/engine/servers.py`, `src/widgets/mcp_servers.py`, `src/mcp_import.py` (the export leaves it in), `src/database.py`, `src/search_reader.py`; tests of each.

**Out of scope.** Landlock port rules for a server. Whether a declined bind-back suggestion is remembered.

**Done when.** The arguments, as data, have the flag when the switch is off. A scripted server that tries a loopback listener is refused with it off and connects with it on. A migration test.

**As built on 2026-12-12 (`14564c9`).** One build round, read and run by the lead; the real sandbox on the host by both.

- **Settled as proposed:** `mcp_servers.contained_network INTEGER NOT NULL DEFAULT 1`, schema version 32 (`mcp_servers.migrate_server_network`, one `ALTER`; the usual backup). `search_reader.SCHEMA_VERSION` is 32; `documentation/data-and-upgrades.md` and the tests that pin the number went with it (18 test files).
- **The field** is `containedNetwork` in the engine's record and calls (`engine/servers.FIELDS`, `own.SERVER_FIELDS`), among `REACHED` (a change ends the connection) and `SANDBOX` (a test of a saved server takes it as kept). A server over HTTP keeps the flag and nothing reads it, so that a stdio server moved to HTTP is not refused for a switch the window no longer shows.
- **`contain.server_arguments(..., network=True)`:** off, the arguments have `--unshare-net` and leave out the bind of `/etc/resolv.conf`'s target, as a command's do. `mcp/client.py`, which the plan did not name, passes the row's flag.
- **The page:** a **Network** row under "Run in a Sandbox", shown only while that is on, on to begin with, saved as switched, asking nothing either way. Its words: "On: the server can reach the network, and services on this computer." and "Off: the server cannot reach the network, nor services on this computer." The sandbox row's own words lost their last sentence ("The network, and services on this computer, can still be reached."), which would be false with the switch off. "Network" is the folder switch's string, reused. In the Flatpak the whole sandbox group is hidden, so the row is never shown there.
- **The export: the plan and the source disagree, and nothing was built.** The plan says "the export leaves it in". `mcp_import.py`'s export writes Claude Desktop's `mcpServers` form, which carries nothing of the sandbox: not `contained`, not `containedFolders`. Adding this one key would put a key of Tureen's own into another program's format. Left as it is: an imported server has the default, on (and is not contained, as before). **Told to the user on 2026-12-12.** Tureen's own settings file (WP-227) is where a server's sandbox can travel.
- **Tests:** `test_contain` (the arguments as data: the one flag and the resolver's file, nothing else); `test_contain_real.ServerTests.test_its_network_switch_off_refuses_a_loopback_listener_and_on_reaches_it` (the scripted server's `tries` gained `connect`, to a listener of the test's own on 127.0.0.1; 43 on the host); `test_upgrade.ServerNetworkUpgradeTests` (31 → 32); `test_mcp_servers` (store and calls, in process and over the socket), `test_mcp_servers_import`, `test_mcp_tools` (a change ends the connection; a spy holds `REACHED`, since the connection went by another path too), `test_mcp_servers_page` (the row). No new test file.
- **For WP-234:** `documentation/mcp-client.md`, the "Run in a Sandbox" list, says "The network stays on".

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

**As built on 2026-12-12 (`52a1bc6`).** One build round and one fix round, read and run by the lead.

- **How a turn is replaced, as the source has it:** a run's request names message ids in `supersedes`; when the run writes its first message the store sets `is_current = 0` on those still current (`RunStore._replaced`). No schema change was needed: each message knows its run.
- **The reader:** `reader.replaced_runs(readers)` gives `{replaced task id: the run that replaced it directly}` by the store's own rule, read from the log (a run that never began replaces nothing; a message counts the first time only), and `earlier_runs` the runs a turn stands in place of through the chain, newest first. `SessionReader.replaced()`, `replaced_by(task_id)`, `earlier(task_id)`, `ordered()`. It is in the reader, not in `read_session`'s rows, so that a stored run and a live one go by one rule (WP-226). A test holds it equal to the store's `is_current`, run by run.
- **The chat:** `ChatTab._hidden` leaves out every row of a replaced run. The line is a flat button under the standing turn's last shown reply (under its question where no reply is shown), **settled** as `ngettext('{0} earlier version', '{0} earlier versions', n)`. The tab reads the map once per change of a run (`_replaced`, `_replacing`) and each row is a lookup; a fix round, since each row at first walked every run of the session on every streamed change.
- **The dialog:** a new module, `widgets/earlier_versions.py` (`EarlierVersions`, "Earlier Versions"): each version under "Asked at {0}" (`run_words.when`, the Activity window's format; the time read by `runs/get` on a worker), its question with its images, each reply in the chat's bubble, a failure in its words; a Close button, and a bubble's own Copy Answer. A replaced turn's tool cards are not drawn there.
- **The export: the plan spoke of runs, and a chat's JSON has none.** It is a flat list of messages; **settled:** each message of a replaced turn has `"replacedBy": <the id of the run that replaced it>`, a current one has no such key, so the pinned files did not change. Markdown skips a message that has it. **Corrected on 2026-12-12.**
- **Quick ask:** `test_retry_then_continue_keeps_both_runs_and_the_second_takes_the_firsts_place` now holds one question drawn, the failed turn still in the store and hidden, and "1 earlier version" under the reply, where it held that both were shown; read by the lead against the old assertions. `documentation/desktop.md`'s sentence on a retry says the same. [Step 8's row 13](step-8.md#left-open) is closed.
- **The context sent to a model** was already the current messages alone (`run_store._context_messages`, `WHERE m.is_current`); a test sends a later turn and reads what was sent.
- **The command line, unchanged and noted:** `tureen history show` prints every turn, a replaced one unmarked; its `--json` has every run with its `supersedes` and no word of what is current; `tureen history export` goes through the same snapshot and so follows this package; `tureen chat --continue` prints no earlier turn. A row under [Left open](#left-open).
- **Tests:** `test_reader.ReplacedTests` (two), `test_export_files.ReplacedTurnTests`, `test_chat_view` (a turn replaced twice, drawn, opened and reopened; the cost, counted; a run that begins live in place of a turn shown), the rewritten quick ask test. No new test file.
- **For WP-234:** `documentation/chats.md` (about line 83, on export) has nothing of replaced turns.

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

**As built on 2026-12-12 (`9e54c81`).** One build round, a fresh reviewer on the diff and the plan, one fix round; read and run by the lead.

- **The buttons.** Run Again is an icon button (`view-refresh-symbolic`) beside Copy Answer on `AiBubble`, made hidden; Edit (`document-edit-symbolic`) is under each user message (`ChatUserRow.edit_button`). Only `ChatTab._labels` offers them (`_offered`: chat mode, a current turn), so the single-response tab, the comparison, the conversation, quick ask and the Earlier Versions dialog never show them. No `.ui` file and not `composer.py`: the editing bar is the chat tab's own (`editing_bar`, above the composer).
- **When they may be pressed** (`_may_replace`): a chat with a session, not loading or closing, nothing sent, working or waiting, no lost send, no image still read into the composer, no edit held, no question open, no answer being sent, the connection there. They go insensitive, not hidden. `WindowLink._lost` now tells each tab (`lost_connection`), which had heard only of the reconnection.
- **The question, settled:** an `Adw.AlertDialog`, "Replace Turns?", the count in a plural sentence, asked every time on any turn but the last, Cancel the default and the close response; the other response is "Run Again", or "Send Message" for an edit. **For Edit it is asked when the edit is sent,** not at the press: the turns are read as they stand then. A turn never asked and drawn nowhere is replaced with the rest and not counted.
- **Run Again** sends `regenerate_params` with that turn's prompt, attachments, Tureen tool names and its own search query (never one typed in the composer for the draft), and the composer's model and options, checked as a send is. A model that cannot see a turn's images is refused in words of its own. The composer and the draft are untouched.
- **Edit** puts the text in the composer at the press and the attachments as they are read; Send is refused until they are in. It sends `edit_params` with the composer's tools. The draft held before is held aside (`_edit`): `read_draft` gives the held one, so every save, a close of the tab or the application included, keeps it; Cancel or a taken edit puts it back. A refused edit stays in the composer.
- **The engine's rule, settled:** `RunKind.check_replaced(record, turns)`, a new hook the engine asks at the start of a run that names `supersedes` in a session there is, with `RunDatabase.current_turns(session)`; `ChatKind` answers by `chat_run.whole_tail`. The ids that name current messages must be every current message of the runs from the first touched to the last. Refused as `-32602`, path `metadata.tureen.supersedes`, nothing stored (`kind.refuse` would have stored a refused run). Ids of no current message are skipped as before, so quick ask's Retry passes. Other kinds refuse nothing.
- **A hole the plan did not foresee, and what was done.** A replacing run that begins and ends before its host is asked (a stop while sources are searched, Keep Draft, a server's start refused) has already replaced the turns in the store. The chat hid it as a turn never asked, and the turns it replaced with it, with no line to reach them. **Settled by the lead, at the view only:** such a turn is drawn (`ChatTab._left_out`), with how it ended, the line under its question, and its own Run Again and Edit; it is never given back to the composer. A model is still not sent its question. The other answer, that a run its host never saw replaces nothing, changes the store's rule and quick ask's Retry; it is the user's, a row under [Left open](#left-open).
- **Also from the review:** an edit whose turn was replaced meanwhile stays in the composer and says so; a Run Again whose answer was lost says to press it again; Discard Draft from the sidebar during an edit empties the held draft; a turn given back during an edit goes into the held draft.
- **One existing test rewritten.** `test_chat_run.FixTests` replaced a middle turn alone, which the rule now refuses; it replaces the second and third of three. What it held, a longer replacement read back where the replaced turn stood before a later turn, is now held at the store's level (`test_run_derived`).
- **Tests:** `test_chat_view.ReplaceTurnTests` (19, each press a real click), `test_chat_run` (the refusal's shapes, in process and over the socket), `test_run_derived` (one). No new test file; none joined `tests/run_core.py`.
- **For WP-234:** `documentation/chats.md` has nothing of Run Again, Edit, the question or the editing bar, and its Drafts paragraph (about line 26) nothing of a draft held aside.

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

**The list, as given to the user on 2026-12-12 (on `9e54c81`).** First: with `.venv` active, build and install; then end the old daemon (close Tureen and everything attached to it, wait 30 seconds; `ps` shows `tureen daemon` with its start time), since a daemon of the same version keeps the old code. The new daemon takes the database to version 32 (WP-224) and keeps a `pre-v32` copy. The seven rows as above, with two things as built: Run Again is the round-arrow button beside Copy Answer and Edit the pencil under a message; the question for an edit comes at Send, and its button says Send Message. Also told: the turn drawn when a replacing run ends before its host is asked ([Left open](#left-open), row 17).

**Row 7 corrected on 2026-12-12.** The Activity window lists what commands and outside clients did, not a chat tab's sessions, so a chat's question cannot be found there by hand; the lead's first instructions to the user said it could. The double answer is held by `test_activity_window`'s test, which opens the session's page directly. By hand, row 7 is: answer the chat's card, and the run goes on as before WP-222.

**The user's report (2026-12-12, on `9e54c81`, native install).** "All steps worked per the table." Rows 1 to 6 as expected. Row 7 by hand as corrected: a chat's approval card for Fetch Web Page answered, the run went on. The first fetch ended with the tool's own "The name en.wikipedia.org did not resolve within 5 seconds, so nothing was fetched."; a second, approved the same way, fetched. The same lookup by the system's resolver took 0.03 s here at the time, and `tools/web.py` is unchanged in this step: taken as a slow lookup, not a defect. The user: "we can proceed with the next set of package development." The four questions put to the user (rows 13, 14, 17 and 19 under [Left open](#left-open)) were not answered and stand.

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

**As built on 2026-12-12 (`7bc4564`).** One build round, read and run by the lead.

- **The document, settled as proposed:** `format`, `version` 1, `exported` (RFC 3339, UTC, milliseconds), `tureen` (the daemon's version; null from an engine with no daemon), then the seven members, each a list and each always there. Written with an indent of 2, as a chat's JSON export.
- **No local id.** A host is `{"name", "provider"}` wherever one is named (a model setting's value, a rule, an allowed model, a role's binding), a server its name, a folder its path. What names a host or server that is gone is left out.
- **The members.** `settings`: `{key, profile, value}`, stored values only. `rules`: `{kind, effect, profile}` and the fields of its kind (`tool`, `mcp_tool`, `command`, `site`), each kind's own in the schema so that another kind's field is refused by name. `allowedModels`: one entry for each of `tab`, `cli`, `mcp`, `agent`, its list whole. `roles`: `{name, kind, binding}`, a built-in role only when bound. `hosts`: `name`, `shortName`, `provider`, `url`, `isDefault`, `paid` (as `hosts/list` gives it, resolved). `mcpServers`: the fields `servers/add` takes. `folders`: `path`, `trust`, `network`, `environment`, `binds`, `showSecrets`.
- **Secrets, each `{"secret": true}`:** a host's `apiKey` (one kept for the session only too); a secret header or environment value of a server; a secret environment value of a folder. An address that held a user and password is written without them (`public_url`) with `urlCredentials` beside it, for a host and for a server over HTTP. No setting is a secret. **The 2026-11-28 sentence, "a marker that names the keyring entry", is not followed:** an entry's name means nothing on another computer.
- **Left out besides:** a server's tool list, fingerprints and tool switches; a folder's repositories and `seen` path; every time and who added a thing; a model's own settings (`model_settings`, kept by a host's id); a session's own settings.
- **`settings_file.check`** refuses with `FileRefused` (`field`, words): not an object; another `format`; a `version` above 1, whole, before anything else is judged; then the schema's first fault by its path (`hosts[2].apiKey`, lists counted from 1). Five new strings; the rest are a recipe's.
- **The schema** is `src/engine/schema/settings-file.schema.json` (Draft 2020-12, `additionalProperties: false` throughout), installed with AG-UI's. A test holds its enums to the source's tuples.
- **`settings/export`** takes no parameters and answers `artifactId`, `mediaType` (`application/json`) and `size`. Read: a connection from a process Tureen started may make only Read calls, and a test exports from one that is refused `settings/set`. The artifact is let go once read, after five minutes, or when the engine stops, as `sessions/export`'s. A document of the engine's own that fails the check is not stored and the call fails (`-32603`).
- **Tests:** a new `tests/test_settings_file.py` (20, in process and over the socket), **added to `tests/run_core.py`**. `test_client`'s count of calls with the default deadline is 84.
- **For WP-228:** two hosts of one name and type are ambiguous to match; an address's user and password cannot be asked for as a key can (the address is edited); `paid` is written resolved, so an import sets it outright; no bound on a file's size or counts is checked yet.
- **For WP-234:** nothing of the file's format is in `documentation/`.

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

**As built on 2026-12-12 (`dad7d5d`).** One build round, a fresh reviewer on the code and the plan (asked to look for ways round the confirmation), one fix round; read and run by the lead.

- **`imports`, settled, and stricter than the first cut above.** A required field of `Descriptor`, `apply` or `confirm`, no default. **`apply`: `notify.approval`, `notify.reply_finished`, `notify.run_finished` only.** `confirm`: everything else, the plan's list and also `agent.system_prompt`, `agent.command_seconds`, `agent.command_seconds_max`, `agent.max_output_tokens`, `quick_ask.shortcut`, `activity.keep_days`, `activity.record_commands`, `search.enabled`, `search.message_text` and `edit_format` (which the file does not carry): each can steer an agent, cost money, delete history, show text to the desktop, rebind a key or hide what commands did. A `confirm` setting waits whatever the direction. `test_settings_store` pins the table key by key. **Decided by the user on 2026-12-12:** as recommended, the table stands as built.
- **Where the code is.** `src/settings_changes.py`, headless: `read` (the size, UTF-8, JSON without `NaN` or `Infinity`), `check` (what the schema cannot say), `plan` (the settings to apply and the changes that wait). `src/engine/settings_import.py`: the calls and the waiting imports.
- **The file's check, beyond the schema:** over 1 MiB; a member, an allowed list or an inner list over 1000; an unknown key, a profile a key may not hold, a value its descriptor refuses; the same thing twice; two default hosts; a user or password in an address. Refused whole with `-32072` and the field's path; nothing changed, the artifact let go.
- **`settings/import`** (Write): `artifactId`, `filename` (no `/`, control or bidi character). Answers `applied`, `waiting`, `importId` (null when nothing waits).
- **`settings/imports`** (Window), **a fourth call the plan did not name:** the imports that wait, their changes worked out against the stores now. A window that attaches after a command's import has no other way to learn of one.
- **`settings/confirmImport`** (Window): `importId`, `accept`. Answers `applied`, `refused` (each with why) and `unchanged`. An id the import has not is refused whole; `accept: []` dismisses; gone once confirmed (`-32073` after). Its deadline in the client is 720 s.
- **A change:** `{id, kind, action, named, now, becomes, importable}` and where they apply `reason`, `notes`, `needs`. Its `id` is its place in the file (`hosts[2]`). `now` and `becomes` hold only the fields that differ. Schemas in `own.py` (`ImportChange`, one per kind).
- **Each change is applied through the call that makes it,** in the order hosts, servers, folders, settings, rules, allowed models, roles, the plan worked out again before each kind. One whose action is no longer the one last listed is refused ("This changed in Tureen since the import was listed").
- **Nothing is removed.** Allowed models are added to. A role with no binding in the file changes nothing. Environment values, headers, binds and contained folders are joined with what is there. **A rule here that refuses is never made one that allows** (not importable; `keep_deny`); the file's refusal over an allowance here is a change.
- **Servers, a hole found by the review.** A changed address or program would have kept the server's secrets and left it on. **Settled:** a new server arrives off and unaccepted. For one that is here: a change of transport is never importable; where it keeps a secret, a change of its command, arguments or working folder, or of its address to another origin, is not importable; any other change switches it off in the same update, and says so; a change that resets what it earned (`mcp_servers.resets`, S21) says so before it is accepted.
- **Folders:** shown and granted by the real path, a note where the file's string is a link; the folder dialog's guard refuses a link that moved. Not importable: in the Flatpak; a path that is not there or not a folder; one that holds the home folder.
- **Where the plan and the source disagree (the user's, row 21 under [Left open](#left-open)).** "A file with a secret marker gives a host that asks" does not hold for a type that **requires** a key (Ollama Cloud, OpenRouter, Vercel, OpenAI): `storage._save_host` refuses such a host without one. **As built:** not importable, "add it in the host manager, with its key"; what names it is applied at the confirmation once it is there. A type whose key is optional arrives without it, with a note.
- **Also not as the plan says:** a server's or folder's secret name with no value here is left out, with a note that names it (the stores cannot hold a secret not yet given). An address's user and password cannot be asked for. Hosts and roles record no origin, nor a change through `servers/update` or `folders/update`; settings, rules, allowed models and added servers and folders are recorded as `import` with the file's name. No engine call added a role: `settings_store.add_role`, then `roles/set`.
- **Waiting imports:** in memory, at most 8; a ninth is refused before anything is applied; one with nothing left to change is let go. `notifications/settings/import_waiting` (`importId`, `filename`, the count) goes to windows only.
- **The round trip** holds exactly for a store with no keys and servers off; the differences are each held by a test (a key absent, an enabled server off, a secret name left out, a folder gone).
- **Tests:** a new `tests/test_settings_import.py` (70, in process and over the socket), **added to `tests/run_core.py`**.
- **For WP-229:** the window draws `ImportChange`; a change not importable is shown with its reason and no switch; `notes` under it.
- **For WP-234:** the three calls, the notice, the two error codes, `imports`, and everything above that a person meets.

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

**As built on 2026-12-12 (`5856e92`).** One build round and one fix round (two defects in the dialog's text, found by the lead), read and run by the lead.

- **Where the code is.** `src/import_words.py`, headless: a change's `title` and `details` lines, `grouped`, `kind_title`, and the words both ends say. `src/widgets/import_confirm.py`: `SettingsImports` (one for each window: the offers, the export and the import) and `ImportConfirm` (the dialog). `preferences.SettingsFileRows` (group `SETTINGS_FILE`, on General after Activity). `cli/settings.py`: `export_settings`, `import_settings`.
- **The dialog:** "Import Settings", under the file's name; "Applied"; then Hosts, Servers, Granted Folders, Settings, Rules, Allowed Models, Roles. Each change a row, its title and its detail lines, a switch that begins off; a change not importable has none and ends "Cannot Be Imported: …". **Apply Selected** (insensitive with no switch on) then a result page: "N changes applied", "Not Applied" with each reason, "Already So Here". **Dismiss** sends `accept: []`. Escape or the close button leaves the import waiting.
- **How it is offered.** The window's own import: the dialog at once. Another's (the notice, the window becoming active, attaching again): **a toast with Review…**, once for each import id in a window, never a dialog over what the person is doing. Preferences' row "N imports wait for confirmation" with Review… while any wait. One import at a time, the oldest first; after one is applied or dismissed the next opens.
- **The words.** Titles: "Add the host {name} ({provider})", "Change the server {name}", "Grant the folder {path}", "Set {label} ({key}) for {profile}", "Add a rule: {rule}", "Allow {count} more models for {profile}", "Add the role {name}" / "Bind the role {name}". Lines: `label: now → becomes`, of a thing added `label: value`; a setting and a rule as "{new}, was {old}"; a secret "(kept secret)"; then notes, needs, the reason. A setting's label is its descriptor's, a rule is in `rule_words`, a server's and a folder's fields by their rows' titles. **Of `recipe_form`'s presentation** the row (`plain_row`'s shape) and the "X, was Y" wording are reused (`was_words`, moved here with `value_words` and the servers' and folders' choice words); a change does not say whether it tightens, so there are no two lists.
- **The text is made safe where it is shown** (the fix round): each title and each line through `visible_line`, so a value with a newline cannot pass for another field; the file's name escaped in the group's heading, which reads markup (a name with `&` gave an empty heading).
- **The command.** `settings export` prints the document; `-o FILE` writes a new file (a name taken is numbered, as `history export`; a folder gets `tureen-settings.json`), "Written: …" and "No key or other secret is in the file." on standard error. `settings import FILE`: "Applied" and each setting, "N changes wait for confirmation in Tureen’s window" and each change with its lines indented, or "The file changes nothing here."; status 0. **2** for a refused file, one over 1 MiB (before anything is sent) and no room. `--json`: the call's answer. A marked command exports; its import is refused in `marked_words` with status 3 (at the artifact's write).
- **Preferences reads again.** After a confirmation each store's own notice reaches the open pages. Once attached again `directory._missed` tells `settings` (every key), `rules`, `roles` (every profile), `servers` and `folders` (step 2's row 20, done).
- **Tests:** new `tests/test_import_words.py` (10, headless, **added to `tests/run_core.py`**) and `tests/test_import_confirm.py` (11, in a window); `test_window_daemon` (the re-attach), `test_cli_history` `SettingsFileTests` and `MarkedTests`, `test_cli`, `test_cli_complete`, `test_preferences`.
- **For WP-234:** `documentation/command-line.md` has no `settings export` or `import` (its table near line 26, the settings section near 281), and near line 407 says the `settings` commands all work for a command the agent started, where import is refused. Nothing describes the Settings File group or the confirmation.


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

**As built on 2026-12-12 (`43a0392`).** One build round, a fresh reviewer on the code and the plan (asked for ways a recipe file or a client could get more than the New Agent alone gives: none found), one fix round; read and run by the lead.

- **`preset`**, as proposed: `"conductor"` (the default, never written) or `"agent"` (`recipe.RECIPE_PRESETS`, `preset_of`, `works_in_folder`). Another value is a finding at `preset`; `"agent"` with `steps` a finding at `steps`. Format 1. There is no schema file for recipes: the format is `recipe.FIELDS`.
- **No field names a folder:** `folder`, `folders`, `allowedFolders`, `runGrants`, `path`, `cwd` are unknown fields and refused as any is.
- **One way to start, the New Agent's.** `player.begin` writes `preset: agent` into the run's record (a client that sends `preset` is refused, `FILLED`); `RecipeKind.refuse` hands the record to `loop.AgentKind.refuse`, so no folder, a folder no grant holds and the home folder are refused in the New Agent's words. The record of kind `recipe` takes `folder`, `allowedFolders` and, from a command alone, `runGrants` (`records.KINDS`, the engine's `_run_grants`). A Conductor's recipe given any of the three is refused in `begin`.
- **Tools.** `player.fill` gives the tools of the recipe's preset: a session's own where the session has that preset, else the preset's default for this install (`presets.default_tools` with the engine's containment). The recipe's `tools` only narrows; a tool narrowed away is refused to the model as switched off. A Conductor's recipe that names an OS tool is told "… is one of the New Agent's tools, which only a recipe whose preset is agent may name."
- **The prompt:** Tureen's rules, the roles and allowed models, the folder's rules, then the recipe's `system` in place of the editable part (as a Conductor's recipe's `system` replaces it).
- **Tighten, never loosen, held by tests:** a looser `approval.*` is a finding and nothing starts; `agent.contain` and `agent.hide_home` are not a recipe's to set; no field names a trust level, and a run leaves the store's levels and the containment as they were; in an Ask Before Writing folder the edit is still asked about.
- **The command.** `tureen recipe run --folder PATH [--allow-folder PATH]` by `tureen run`'s own code (`cli/folders.py`; the home folder's second question is now `cli.run.follow_granted`, used by both). No `--folder`: status 2, "This recipe is for the New Agent and works in a folder, and none was given. Give one with --folder." A Conductor's recipe given `--folder`: status 2. Not granted with no terminal, or answered no: status 3, nothing sent. `--yes` is `tureen run`'s (never a command's execution).
- **Unattended, as `tureen run --folder` is:** the run starts once its folder is granted, and each question that nobody can answer is refused as it comes: with `whenUnattended: refuse` the model is told and goes on (status 0), with `fail` the run fails (3). **Not as the plan's sentence has it** ("refused unless … every question it could ask is ruled on"): nothing knows beforehand what a model will ask, and `tureen run` does not either.
- **The Changes line**, one string (`recipe.folder_words`), from `tightens.worksInFolder`: `recipes/check`, `recipes/import`, the import dialog, the form, the save dialog, `tureen recipe show`, `import` and `run --explain`. `--explain` with a folder no grant holds says it would be asked about on a terminal, and `folderGranted`/`notGranted` in its JSON.
- **The form:** the New Agent's `FolderPicker`, the tab's own, under the form; Run needs a folder chosen; the folder is sent with the run and kept nowhere. A stored recipe that changes preset under an open tab shows or hides it, and a folder chosen before is not sent to a Conductor's.
- **Saving:** Save Task as Recipe in a New Agent's session writes `preset: "agent"`, its tools and no folder; Save Run as Recipe is insensitive there with words that say why.
- **The window names the OS tools by their titles** in the recipe's dialogs and form (`recipe_form.PresetTitles`: the directory's list has no OS tool).
- **Left to the user (row 22 under [Left open](#left-open)):** a task saved from a New Agent's session lists every tool it had, `shell` and `git` among them, and a recipe is refused where one of its tools is not offered; so it does not run on an install without one (the Flatpak without host access has no `git`).
- **Seen and left:** a recipe may raise a setting that has no direction (`limits.parallel_tool_calls`, `agent.max_output_tokens`), shown under Changes; old, but it now means up to four commands at once, each still asked about as any. A granted folder deleted since is not refused as a run starts, for the New Agent or its recipe: its tools fail. `tureen recipe import` without `--dry-run` stores and then prints Changes, as it always did for Tightens.
- **Tests:** new `tests/test_recipe_agent.py` (14, headless, **added to `tests/run_core.py`**); `test_recipe` `PresetTests`, `test_cli_recipe` `AgentRecipeTests`, `test_recipe_view`, `test_recipe_saving`, `test_recipe_calls`, `test_new_agent`, `test_engine_records`.
- **For WP-231:** `check` beside `worksInFolder` in `own.Tightens` and `recipe.tightening`; its line where the folder's is (`recipe_form.tightens_rows`, `cli.recipe.Words.tightens_lines`, `explain`, the save dialog); `RecipeKind.refuse` for what is refused as a run starts.
- **For WP-234:** `documentation/os-agent.md` line 3 (a recipe never sees the OS tools); `documentation/recipes.md` (the format table lacks `preset`; "never switches a tool on" near line 92; Save Run and Save Task; a section on the folder and on Changes); `documentation/command-line.md` near lines 150 to 206 (`recipe run --folder`, the statuses, `--explain`).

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

**As built on 2026-12-12 (`0373972`).** One build round and one fix round, read and run by the lead.

- **The field,** as proposed: `check: {command, tries}` (`recipe.check_of`, `CHECK_FIELDS`, `MOST_TRIES` 3, `MOST_COMMAND` 500). `command`: one line, not blank, at most 500 characters, no placeholder and no handle (it is never filled: a value given at the run must not become part of a command line). `tries`: a whole number 1 to 3, 1 when left out. Unknown members refused by name. A finding at `check` on a Conductor's recipe, and **where the recipe's `tools` leave out `shell`** (added).
- **Refused before it is saved,** with nothing run: `commands.blocked_text(command)` (the blocked list) and `commands.git_refused(commands.parse(command))` (a git line that would change a repository), the policy's own functions, each a finding at `check.command`. A stored recipe is checked again as its run starts.
- **The call.** After an answer that fits `result` (an answer that does not fit fails with `result` as before: it was never sent back), `_PromptLoop._check` writes one `shell` call through `Executor.write_calls(check=True)`, the answer's message as its parent, in a step `check N`, and `Executor.settle` takes it as any call: the same policy, command rules, containment, question, log and limits. `check=True` adds a mark and keeps no model's call; nothing in the executor branches on it but the question's fact. `--yes` never answers a command.
- **`tries` counts the turns given back:** the command runs at most `tries + 1` times. A command that ran and ended otherwise than 0 (`chat_run.CHECK_RAN`) is given back as the user's words after the answer (`recipe.fix_note`, through `chat_run.context_of`: the check's call is never sent to a model as a call); one more failure fails the run with the code `check` (`player.CHECK`): "The recipe's check failed: {command} ended with exit status {status}." and the tool's result.
- **Refused, declined, not answered, timed out, could not start:** failed with `check` at once ("The recipe's check did not run, so the run failed: …"), never given back to the model.
- **A run with a check never ends completed unless its last check passed** (the fix round; the lead's first instruction, that no check runs after a limit, let a run complete on work that had failed it). Every ending that would complete the run without an answer of its own goes through `AgentKind._completing`: stuck, a full context, a round's limit, the turn or cost limit on Finish Here or with nobody there under `refuse`. There the check runs once first (the ending kept on the call as `closing`); it passes, the run completes as that ending would; anything else, failed with `check` and a sentence that the model was not asked to fix the work. A limit whose ending is a failure keeps its own code. A stopped run runs nothing.
- **A consequence:** the check is a call under the run's limits. With the cost budget already passed, no further call may run, so the check cannot, and the run fails with `check` ("reached the limit … before its recipe's check could run"). The turn limit has no such effect.
- **The stuck rules** (`agent/stuck.py`) do not count a check's call as a move of the model's.
- **Marked:** the question's first fact, on the card and on a terminal ("The recipe's check: Tureen runs it in the working folder once the model has answered, and the run completes only when it passes."), the tool row, the step's heading and the terminal's step line ("The recipe's check, run N"), `tureen.check: true` on the trace's call.
- **The Changes lines,** from `tightens.check`: "When the run ends, runs this command in the folder: {command}" and, with `tries` over 1, "If it fails, the model is told and may fix the work, up to {tries} times, before the run fails." In `recipes/check` and `recipes/import`, the import dialog, the form, `tureen recipe show`, `import` and `run --explain`.
- **`tureen recipe run`** with a failed check ends with status 1 (a failed run's). **A check not run because nobody was there also ends 1,** not the 3 an unanswered question of the model's gives under `fail`: the code is `check` either way.
- **The window has no editor of a recipe's document:** a check arrives by a file (Import) or a call. Save Task as Recipe writes none. So the stop's row 4 is: save the task, export it, add `check` to the file, import it.
- **Tests:** `test_recipe` `CheckFieldTests`, `test_recipe_agent` `CheckRunTests`, `CheckRefusedTests`, `CheckLimitTests` (a property over seven endings: a completed run's last check ended `ok`), `test_recipe_calls`, `test_cli_recipe`, `test_recipe_view`, `test_agent_stuck`. No test file joined `tests/run_core.py`.
- **For WP-234:** `documentation/recipes.md` (the fields near lines 82 and 125 to 132 lack `check`); `documentation/command-line.md` says nothing of a check.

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

**As built on 2026-12-12 (`375aa4c`).**

- **The column and the version.** `mcp_servers.roots INTEGER NOT NULL DEFAULT 0` (`mcp_servers.ROOTS`, `migrate_server_roots`), the database at version **33**; `search_reader.SCHEMA_VERSION`, every test that pinned 32 and `documentation/data-and-upgrades.md` changed in the commit. `roots` is in `mcp_servers.FIELDS`, `FLAGS` and `DEFAULTS` (off), not in `PROGRAM`: a change of it resets nothing a server earned.
- **The label is in the page's title case:** "Tell This Server the Agent’s Folders", as the page's other switches are written, not the sentence case proposed. Its line: "While a call of a New Agent’s run waits, the server may ask for the folders that run works in, and is told their real paths. A server reached over HTTP is told them too, and may be on another computer. A change takes effect when the server is next connected." An `Adw.SwitchRow` in the Use group, after the switch for a model's answers, for a server of either transport.
- **The capability.** `client.ROOTS_CAPABILITY = {'roots': {'listChanged': False}}`, joined to `CAPABILITIES` by `BaseConnection.declared()` only where the row's `roots` is true (`tells_roots`), in `initialize` and in the second form's `_meta` client capabilities.
- **A change of the switch ends the server's open connection** (`engine.servers.REACHED` holds `roots`), so the next call connects as the switch then says. The page's line is true of a server with a call running too: the change reaches it at the next connection.
- **How a request is tied.** As a server's question is (`BaseConnection._belongs`, factored out of `_elicited`): over HTTP the request whose stream carried it; over stdio the one request of the connection that takes them. `call(..., roots=)` gives the request a function for its folders (`_Asking.told`: none without it, none where it fails, the failure logged without a path). Tied to none, or asked while several calls run with nothing saying whose it is: `{roots: []}`, with a note in the server's log.
- **What is told.** `tools.mcp._Pending.told`: `roots_of(ctx.folders)` where `ToolContext.works_in_folders` is true, else none. `executor.works_in_folders(context)`: the run's kind is `agent` or `recipe` and its record's preset has the OS tools (`presets.works_in_folders`). `roots_of` walks `Folders.granted` as `paths.run_folders` made it for the executor, the working folder first, each by `paths.real`, **one inside another told already left out**, as `{uri, name}`: `file_uri` is `file://` and the path's bytes percent-encoded but for `/`; the name is the last part. A folder granted for a command's run alone (`runGrants`) is told. A chat's call, a Conductor's run or recipe, a typed call: none.
- **The second form.** `_answered` answers a `roots/list` among a result's input requests with `{roots: [...]}` and the call is sent again, within `ASKED_MOST` as a question is.
- **With the switch off** nothing is declared, a first-form `roots/list` is refused as a method not found (-32601) and a second-form one ends the call with the words it had; a test holds that the folders are never looked at.
- **`notifications/roots/list_changed` is never sent:** nothing in the source names it.
- **The log.** The server's log and the daemon's say that the server asked and how many folders were told, never which. No event joins a run's log.
- **The settings file.** `settings_file.SERVER_FIELDS` and the JSON schema hold `roots`; the export always writes it. An import of it is a change that waits (`settings_changes`' own comparison, unchanged), switches the server off as any change to a server does, and is said by its label (`import_words`).
- **Claude Desktop's form** (`mcp_import`) neither reads nor writes it: an imported server has it off. A test holds that.
- **The conformance job's expected failures** name no roots scenario; nothing changed there.
- **A contained stdio server** is told the host's real paths as any other is, though its sandbox may not show them ("Left open", row 6, stands).
- **Tests.** `tests/test_mcp_roots.py` (18, in the core job's list): the URI's encoding, the order and the nesting, each kind of run, both forms over stdio and over HTTP, the switch off, a request tied to none and to several, a link, a run's own grant, a recipe for the New Agent, the switch changed while connected. `test_upgrade.ServerRootsUpgradeTests`: a database at 32 with servers of both transports. The page's switch by its row in `test_mcp_servers_page`.
- **For WP-234.** `documentation/mcp-client.md` says the switch in a paragraph the lead wrote with this package and no longer lists roots as not built; its "Not built yet" still lists "A server in a sandbox with the network off", which WP-224 built.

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

**The list, as given to the user on 2026-12-12 (on `375aa4c`).** First: with `.venv` active, build and install; then end the old daemon (close Tureen and everything attached to it, wait 30 seconds; `ps` shows `tureen daemon` with its start time), since a daemon of the same version keeps the old code. The new daemon takes the database to version 33 (WP-232) and keeps a `pre-v33` copy. The rows as above, with these as built:

- **Rows 1 and 2:** Preferences → General → **Settings File**, **Export…** and **Import…**. Only the three `notify.*` settings are applied without asking (row 13 under [Left open](#left-open)); any other plain setting waits with the rest.
- **Row 3:** `tureen settings import FILE`; the window offers it by a toast with **Review…**.
- **Row 4:** the window has no editor for a recipe's check. **Save Task as Recipe…** in a New Agent's session, then `tureen recipe export NAME -o FILE`, add `"check": {"command": "python3 test_calc.py", "tries": 2}` to the file, give it another `name`, and import it (row 5 is this import). Run it from the recipe's tab with a folder chosen, or `tureen recipe run NAME --folder FOLDER`.
- **Row 6:** the switch is on the server's page, **Tell This Server the Agent’s Folders**; a chat's call is told no folder, so the call must be a New Agent's.
- **Row 7** was decided on 2026-12-12 and stands as built.

Also put to the user: row 22 under [Left open](#left-open); the refused image's words in the composer, which are English alone; that a check not run because nobody was there ends `tureen recipe run` with status 1.

**The user's report (2026-12-13, on `375aa4c`, native install).** "Rows 1-5 pass testing. That will be sufficient for now. We can proceed with development of the next packages". Row 2 was tried with a file the lead edited at the user's asking (`limits.max_turns` 50, a rule allowing `git status`, `notify.reply_finished` off); rows 4 and 5 with a recipe file the lead edited the same way (a check of `python3 test_calc.py`, two tries). Row 6, a real server asking for roots, was not tried. The three things put to the user were not answered and stand as built: row 22 stays the user's.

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

**As built on 2026-12-13 (`a648d30`).** Words only; no verdict, option or code changed. Each sentence was read against the code by the lead.

- **Tureen's own data, on the Folders page** (`settings_descriptors.reach_words`, shown on the New Agent's tab too). What is so (`tools/policy.py`, `tools/paths.py`): a path in one of Tureen's own folders is outside the run's folders even inside a folder granted whole; a model's read there is asked about every time; a write is refused, typed or not; `find` and `grep` do not go in; a contained command does not see them. The sentence now reads: "They ask every time before reading Tureen’s own data and settings, even inside a granted folder, and never change them, nor a repository’s .git, which only the git tool changes." The typed call, which reads there unasked, is the person's own and is not said on a page about the agent.
- **The row of a folder that holds them** (`widgets/agent_folders.py`): "The agent’s file tools ask every time before reading Tureen’s own data and settings inside it, and never change them. Commands in the sandbox do not see them, and while the folder is not read only, the sandbox runs no command in it." (read only: the first sentence and "Commands in the sandbox do not see them."). "No command runs in it" was true of the sandbox alone: where commands are asked about by rule and not contained, one runs plainly. `holds_own_words` says "The sandbox runs no command in {path} …" for the same reason.
- **The refusal of a grant** (`agent_folders.py`): "{path} holds Tureen’s own data or settings, which cannot be granted to an agent."
- **`tureen tools call`'s help:** "The call you type is not asked about, whatever it does, and --yes changes nothing for it; a call to an address on this computer or the local network is asked about all the same. Tureen’s refusals and limits hold." (`policy.check`: the always-ask step comes before the typed call's allow, and `--yes` is read after it.) The manual page and `documentation/command-line.md` already said so.
- **"Allow Once" in an Ask Before Writing folder: not as proposed.** The card for a file change there already offers "Allow for This Run" beside "Allow Once" (`policy._ask`: `ALLOW_ONCE, ALLOW_RUN, REJECT_ONCE`), and in such a folder the two do the same, so the proposed label would have put two buttons with the same words on one card. **Settled by the lead on 2026-12-13:** no button changes; the card and the terminal's question gain one line (`rule_words.covers_folder_words`): "Allowing this change, once or for this run, also lets this run’s later changes of files in this folder go through without asking, a commit among them, but not one that also reaches the network, such as a pull." It rests on `policy._once` and `_scope`: the same source (the file tools' and the git tool's are one), class and scope, the scope being the granted folder and whether the write reaches the network. It is shown only for that question (`rule_words.covers_folder`, from facts an approval already held: a `write` with `trust` `ask`, inside the folders, no command, not asked every time, not reaching the network, both allowing options offered); no fact is new. Offering "Allow for This Run" alone there would change which options are offered: the user's, if wanted, told on 2026-12-13.
- **The search switches** (`settings_registry`): "Show sessions in desktop search" and "Find sessions …" in both helps, and the group's description "The titles of the sessions in the sidebars …". The reader finds the six listed kinds of session made in a window. `documentation/desktop.md` and its test follow.
- **The pot** is made again by `xgettext` in the build sandbox (GNU gettext of the SDK), from `po/POTFILES.in`, with the keywords `_`, `ngettext:1,2` and `pgettext:1c,2` and `--add-comments=Translators:` (a bare `--add-comments`, the glib preset's, would have copied every code comment above a string). 2796 entries, every `msgstr` empty: it had held **41** Swahili translations, not 38 (three ran over several lines), each already in `po/sw.po`. Its locations are relative to the repository with line numbers, the rule's words under `src/rule_words.py` (step 3, row 31). The header's placeholder author line and "Generated-By: Babel" went; `Project-Id-Version` says 0.21.0. No `msgmerge` was run over the catalogues: each has the eleven sentences written again and nothing else changed.
- **Tests.** The sentences in `test_agent_folders_page`, `test_cli`, `test_cli_agent`, `test_preferences`, `test_desktop_documentation`; `test_os_cards.FolderCoverTests` and one in `test_cli_approval` (the line on that question once, both buttons as they were, on no other question); `test_os_git`: after Allow Once on a write in an `ask` folder, a second write, `git add` and `git commit` run unasked.

---

### WP-234. Documentation

**Builds.** `documentation/`: Run Again, Edit and earlier versions in `chats.md`; a section on the settings file in `data-and-upgrades.md` or a page of its own (the package's choice), with what an import applies and what waits; recipes for the New Agent and the check in `recipes.md`; roots and the network switch in the MCP servers' page; the changed address in the hosts' page; `command-line.md` for `settings export`, `settings import` and `recipe run --folder`. Every "not built" these pages say of the above goes.

**Done when.** A test holds the new pages' setting names, commands and quoted labels to the source, as `test_desktop_documentation` does. The link check is clean.

**As built on 2026-12-13 (`f431a59`).** No source, string or catalogue changed.

- **The settings file has a page of its own,** `documentation/settings-file.md` (settled by the lead), linked from the index and from the pages on data, the command line, hosts, the MCP client and recipes. Its example is of made-up values and goes through the import's own checks in the test.
- **The other pages:** `chats.md` (Run Again and Edit, Earlier versions, the export), `recipes.md` (A recipe for the New Agent, The check, the format table), `mcp-client.md` (the Network switch, roots read against the source, what Claude Desktop's form leaves out), `hosts-and-providers.md` (the changed address), `command-line.md` (`settings export` and `import`, `recipe run --folder` and `--allow-folder`, the check's ending, `history show`), `os-agent.md` (the fixed variables, the secret patterns' exceptions, WP-233's words), `desktop.md` (the pixel bound), `data-and-upgrades.md` (Moving to another computer), `README.md`.
- **`tests/test_step9_documentation.py`** (22, headless, in the core job's list): every label the pages quote in bold is a msgid of `po/tureen.pot` or one with its placeholders filled; every setting key, command, option, exit status and number is held to the source's own (`MOST_PIXELS`, `MOST_COMMAND`, `MOST_TRIES`, the import's limits, `MOST_WAITING`, `SCHEMA_VERSION`); the settings file's example through `settings_changes.read`, `check` and `plan`; the recipe's example through `recipe.check`; every relative link and anchor of every page under `documentation/`.
- **Found while writing, and said on the page as it is:** an import that waits does not keep the background service alive. `tureen settings import` with no window open says its changes wait for confirmation in Tureen's window, and the service then ends by itself after its grace period with nothing attached, and what waited is gone. A row under [Left open](#left-open).
- **Left as it was, outside this step:** `data-and-upgrades.md` says the New Agent's commands never see Tureen's data folder, which is true of contained commands alone. For WP-239.

---

### WP-235. The Flatpak, built for the user's desktop

**Builds.** What the user installs at the next stop, and nothing on their desktop.

- The Flatpak is built from the step's branch as a bundle, or the steps to build it are written down, whichever the disk allows (about 1 GB is free; the lead asks before a build that needs more).
- **The list for WP-236** is written in full, in the order that changes installs once, with how the native install is put out of the desktop's way and put back.
- **Read before the stop, not tried:** what the portal's Notification call needs of its caller in a Flatpak (`/proc/<pid>/root` again, or the instance's own id), so that the stop's first row has an expectation; the Background portal's call, for D12.

**Done when.** The bundle or the steps exist, and the list is on this page.

**Decided by the user on 2026-12-13, before the package:** "Let's do the full uninstall to get the best test." The native install is uninstalled for WP-236 and put back after, not left beside the Flatpak. What the lead read for the list (nothing run): the native build's prefix is `/usr/local` (`build/meson-info/intro-buildoptions.json`); `build/build.ninja` has an `uninstall` target that removes what `build/meson-logs/install-log.txt` lists (294 files: the command, the package under `share/tureen`, the desktop file, the two D-Bus service files, the search provider's file, the two systemd user units, the schema, the catalogues, the completions, the manual page, the icons, the metainfo); it is run by the user, with `sudo`, and `meson install -C build` puts it back. The Flatpak keeps its own data (`~/.var/app/io.github.jackrabbithanna.Tureen/`) and its own socket (`$XDG_RUNTIME_DIR/app/<id>/`, `engine/attach.py`), so it starts with no host and no key.

**As built on 2026-12-13 (nothing committed: the package writes no source).**

- **The bundle.** Built by the lead from the committed tree at `f431a59` (a `git archive` unpacked under `/var/tmp/tureen-step9/src`, `flatpak-builder --user --force-clean --disable-rofiles-fuse --state-dir=<the checkout's .flatpak-builder> --repo=… …/app io.github.jackrabbithanna.Tureen.json`, then `flatpak build-bundle`): `/var/tmp/tureen-step9/tureen-step9-f431a59-aarch64.flatpak`, 20.6 MB, commit `d1eea36b`. Nothing installed; the folder holds 186 MB. A second bundle of the same tree with another commit (`d5e1bc92`, by `flatpak build-export` of the same build), `…-aarch64-second.flatpak`, is the update of row 8. The runtime, `org.gnome.Platform//51`, is installed for the user already. The build exports the desktop file, the two D-Bus service files, the search provider's file and the icons; its permissions are the network, IPC, Wayland, X11 as a fallback and DRI.
- **Read before the stop, not tried** (xdg-desktop-portal 1.20.3 to 1.22.0 and main, flatpak, xdg-dbus-proxy, bubblewrap, GNOME Shell 51 and xdg-desktop-portal-gnome 51, from their public sources; a subagent's reading, each point with its file in the lead's record of the session):
  - **Row 1, the expectation: the portal takes the daemon's notice.** For a Flatpak the bus's peer is the `xdg-dbus-proxy`, not the process in the sandbox, and the portal opens `/proc/<the proxy's pid>/root/.flatpak-info` (`open_flatpak_info`, `xdp-app-info-flatpak.c`); the proxy runs in a bwrap of its own that has the app's `.flatpak-info`. The daemon's own `/proc/<pid>/root`, which is what failed natively, is never opened; no cgroup or pid mapping of the caller is used for a Notification call. That the proxy is dumpable is inferred. GNOME Shell shows a notice only for an app id whose desktop file it finds, and the call succeeds all the same where it does not: the exported desktop file is what matters. An action reaches the app by the app id's bus name, which the exported service file starts.
  - **Row 9, the expectation: Tureen is probably not in Background Apps once its window's process has ended.** The portal's monitor (1.21.1 and 1.22.0) takes an instance as running only while the outermost bwrap lives, and that one ends with the sandbox's first process, the window; an instance not running is neither listed nor watched. Fixed on the portal's main alone (2026-10-28). Where it is listed, the row's close button asks the app id's bus name for the action `quit`, which the bus may start a new process to answer, and falls back to `flatpak kill` only where that fails. GNOME's backend answers every "runs in the background" question with allow and no dialog; an app is ended by the monitor only where its stored permission is `no`.
  - **Row 8.** `flatpak kill` sends SIGKILL to the sandbox's first process, which ends every process in it, the daemon among them. An update leaves a running instance on its old deployment until it exits; a window started after it is a new instance beside it, and the version number is the same, so the old daemon is not taken over. A logout ends the daemon when the user's manager stops (no lingering), some seconds after the session ends.
- **The list, as given to the user on 2026-12-13.**
  1. *Natively, before anything is removed:* Preferences → General → Settings File → **Export…**, to a file kept for step 6 below.
  2. Close Tureen and everything attached to its daemon; wait 30 seconds; `ps -eo pid,lstart,cmd | grep "tureen daemon"` shows none.
  3. In the checkout: `sudo ninja -C build uninstall`. Then `command -v tureen` finds nothing, and `ls /usr/local/share/applications /usr/local/share/dbus-1/services /usr/local/share/gnome-shell/search-providers | grep -i tureen` prints nothing. If `systemctl --user is-enabled tureen.socket` says enabled, `systemctl --user disable --now tureen.socket` (and enable it again at the end).
  4. `flatpak install --user /var/tmp/tureen-step9/tureen-step9-f431a59-aarch64.flatpak`.
  5. Start Tureen from the launcher. It has no host: its data is its own.
  6. Row 7 first, since it brings the hosts and the notices' switches: Preferences → **Import…** with the file of step 1. The three notification switches are applied at once; a host with no key can be accepted; a host that needs a key and every folder are listed as not importable; add a key-holding host by hand if one is wanted.
  7. Rows 1 to 6, 8 and 9 as the table has them, with `flatpak run io.github.jackrabbithanna.Tureen …` for every command. Row 8's update is `flatpak install --user /var/tmp/tureen-step9/tureen-step9-f431a59-aarch64-second.flatpak` while a run works with the window closed.
  8. For row 1, the daemon's lines: `journalctl --user -b | grep -i "notification"`, or `~/.var/app/io.github.jackrabbithanna.Tureen/data/tureen/daemon.log`.
  9. *Afterwards:* `flatpak uninstall --user io.github.jackrabbithanna.Tureen` (its data stays under `~/.var/app/`, to be kept or removed as wished), then with `.venv` active `meson install -C build`.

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

**The user's report, the Flatpak (bundle `d1eea36b` of `f431a59`), 2026-12-13, as it comes.**

- **Row 1, a reply that finishes with nobody attached: pass.** "I tried a chat, asked a question that had a long response. I then quit the application. A minute later I saw the GNOME notification when the response had finished." The portal took the daemon's notice in the Flatpak, as the reading before the stop expected (the bus's peer there is Flatpak's proxy, not the daemon). The daemon's lines were not asked for, the notice having come.
- **Row 1, the rest: pass.** "Clicking the notice opened Tureen at that chat. I tested an agent that asked for approval, and the notification worked, and clicking on it opened Tureen and showed the agent with the approval card." So both notices come in the Flatpak with the window closed, and each opens Tureen where it belongs. **WP-237's one certain item, the daemon's notices in the Flatpak, needs nothing built:** no route has to be chosen.
- **Row 2, first try: nothing found** with both of Tureen's switches on, also after Tureen and its daemon were ended and started again. What the lead read (the exported files and the session's journal, nothing run on the bus): Flatpak's export of the search provider's file has a line the source's file has not, `DefaultDisabled=true`, so GNOME's own switch for Tureen, in Settings under Search, is off to begin with in the Flatpak, where natively it is on; and the journal shows the Shell asking the Settings and Calculator providers at each search of 22:14 to 22:16 and never Tureen's (its last activation was the native one's, on 2026-12-11). The exported service file is right (`flatpak run … --command=/app/bin/tureen … search-provider`). **Asked of the user:** GNOME Settings → Search → Tureen on, then search again. **For WP-237 whichever way it goes:** the Desktop Search group's description says GNOME's Settings "can also switch Tureen off", and `documentation/desktop.md` the same; in the Flatpak that switch must be switched on first, and neither says so.
- **Row 2, after that: results show.** "Enabling Tureen in GNOME Settings Search worked, results show now". So the cause was GNOME's own switch, off to begin with in the Flatpak. The rest of the row: "Finding by message text worked, and both work opening a result with Tureen closed". **Row 2: pass,** once GNOME's switch is on; the provider is started from the exported service file and Tureen from a result. **WP-237, certain now:** the words of the Desktop Search group and of `documentation/desktop.md` say, for the Flatpak, that Tureen is switched on in GNOME's Settings under Search first.
- **Row 3, an image: pass.** "I tried 'Open With' for an image, from ~/Pictures/ It did open tureen and I see the image that would be sent with a chat". The Flatpak has no permission for that folder, so the file came through the document portal; attached, nothing sent. A text file: "Open With for a text file worked too, attached to chat". **Row 3: pass.**
- **Row 4, the shortcut set in Preferences: pass.** "after turning on the Quick Ask shortcut in preferences, the shortcut worked bringing up the quick ask dialog". The GlobalShortcuts portal's row, never tried in a Flatpak before, works there. The launcher's action and the command: "Quick Ask from the launcher and the terminal command both worked". A key bound to that command in GNOME's Custom Shortcuts was not tried; it runs the same command. **Row 4: pass.**
- **Row 5, first try: the lead's command was wrong.** `flatpak run … run "Write a file hello.txt that says hello"`, with no `--folder`, is a Conductor's run, which has no file tool: the model answered that it cannot create files, and nothing was asked. The command ran and answered from a terminal in the Flatpak (1793 tokens in, 49 out), which is all it shows. Given again with `--folder` naming the workspace (`~/.var/app/io.github.jackrabbithanna.Tureen/data/tureen/workspaces/default`), the one folder the Flatpak's agent has with nothing granted.
- **Row 5, second try: refused.** `tureen: There is no folder at /home/…/.var/app/io.github.jackrabbithanna.Tureen/data/tureen/workspaces/default.` **A fault, for WP-237.** The workspace is made on first use by `folders/add` of its path alone (`engine/folders.py`, `_add_folder`), which the window's picker calls when **Workspace** is chosen; a command's run checks its folder as it is (`_run_grants`, `agent_folders._checked`), so in a Flatpak where the window has never granted the workspace, the command line has no folder it can work in and the refusal does not say how to get one. Neither `documentation/command-line.md` nor `os-agent.md` says the workspace must be chosen in the window first. Asked of the user: choose **Workspace** in the New Agent tab's folder picker once, then give the command again.
- **Row 5, third try, after Workspace was chosen in a New Agent tab: pass.** No question about the folder; then on the terminal `Allow Write File to change …/workspaces/default/hello.txt?`, with the tool, the class, the file, "A new file.", the diff, WP-233's line ("Allowing this change, once or for this run, also lets this run's later changes of files in this folder go through without asking, a commit among them, but not one that also reaches the network, such as a pull.") and the three keys; `y`, "Answered: yes, once.", the write done, the answer, 9834 tokens in and 56 out. So `/dev/tty` gives the question in the Flatpak (step 3, row 25). Noted by the lead: the line speaks of a commit and a pull where the Flatpak, without host access, has no git tool; true of nothing there, and left.
- **Row 6: pass.** "I created an Agent, with 'Add Folder' and selected ~/Projects/flatpak-terminal-test/ . I said I must run the 'flatpak override --user --filesystem=/home/jackrabbithanna/Projects/flatpak-terminal-test io.github.jackrabbithanna.Tureen' .. I did not run that command though. I gave prompt 'Create file hello-world.txt with the contents Hello World' .. and the file was created, asking me for approval". The folder came through the file dialog and is named by its real path, in the tab's words about commands too (step 7, row 17); the file tools work there with the approval; no command runs there without the permission, as the tab says. The folder after a `--filesystem=` override, which the row leaves to the user's wish, was not tried.
  - The user asked why the tab's warning shows when the override need not be run: it speaks of commands alone, and the task had written a file. Explained; the lead offered to lead the message with what works. **The user: "Oh I see. No its fine."** The words stay.
- **Row 7, so far.** "Run again worked. Export worked." A recipe for the New Agent made in the Flatpak (a task in the workspace, **Save Task as Recipe…**, run from the Recipes list): "all the things to look for were correct": it does not run until a folder is chosen, the folder is not remembered, with Workspace chosen it runs and asks about the write, and it was saved and run with the Flatpak's own tools. The import: "I tested the recipe import and it behaved as expected." (the lead's file with `git` taken out of its tools and the name `test-recipe-flatpak`, a check of `python3 test_calc.py`). **Row 7: pass.** Whether the imported recipe was also run through its check in the Flatpak's sandbox was not said. Roots to an HTTP server, which the row leaves to the user's wish, was not tried.
- **Row 9: Tureen is not listed.** "I don't see the Tureen listed with a background daemon running with a long chat response still going." As the reading before the stop expected: the portal's monitor counts a Flatpak as running only while the process that started its sandbox lives, and that is the window; the daemon that outlives it is neither listed nor watched. So in the Flatpak nothing of the desktop shows that Tureen still works after its window is closed, but for Tureen's own notices (row 1), and nothing of the desktop ends it. **D12's answer for [PM7](../decisions/process-model.md#pm7-the-daemons-life), part one:** the Background portal need not be asked for the daemon to go on, and asking would not list it on this portal (1.21.1); a fix is on the portal's main branch alone (2026-10-28), after which it would be listed, with a close button that asks the app for its `quit` action.
- **Row 8, `flatpak kill`: as expected.** With a long reply working and the window closed, `flatpak kill io.github.jackrabbithanna.Tureen`; "When i reopened Tureen after killing the flatpak, the chat has a message, 'Failed' 'Interrupted' 'Code: interrupted'". The kill ends the daemon with everything in its sandbox, and the run cut off is closed as interrupted at the next start, as a native daemon's is.
- **Row 8, an install over a running daemon: the run goes on.** With a long reply working and the window closed, `flatpak install --user …-aarch64-second.flatpak` (flatpak's own table: operation `i`, remote `tureen-origin`, 0 bytes, "Installation complete."); "when I reopened the window after the installation was finished, the response is still going." The daemon stayed on the deployment it was started from, as Flatpak keeps one in use; the window, started from the new deployment in a sandbox of its own, attached to it through the socket's folder that every instance of the app shares (D10, seen on a desktop for the first time). The two builds have one version number, so nothing asked the daemon to give way: as with a native reinstall, the old code runs until the daemon ends. With a release's later number the window asks the older daemon to exit, as natively.
- **Row 8, logout and login: the run is closed as stopped, not as interrupted.** "When I log out and log back in. The run had stopped, and the response looks normal except the word 'Stopped' at the bottom of the card." The lead had expected "interrupted". The daemon is ended at a logout by a signal it handles (`daemon.py`: "SIGTERM and SIGINT stop it at once: working runs are closed as cancelled"), so it closes its working runs itself, as cancelled, which the chat shows as **Stopped**, the word a run stopped by its person has; `flatpak kill`, which gives it no chance, leaves them to the next start's rule, which closes them as failed with the code `interrupted`. Natively the same signal does the same. **D12's answer for PM7, part two, and a question for the user:** whether a run the daemon closes because it is told to end should say that it was interrupted and why (`Engine.stop(interrupted=…)`, as a take-over by a later version already closes them), in place of the word for a person's own stop.
  - **Decided by the user on 2026-12-13: "Show it as interrupted, go with your recommendation".** PM7's own table already says a logout interrupts runs; the build of 2026-11-30 closed them as cancelled. Built in WP-237 as its fourth item.
- **The stop is whole on 2026-12-13.** Rows 1 to 7 pass; row 8 as above; row 9 not listed. Not tried, each left to the user's wish by its row: a key bound in GNOME's Custom Shortcuts, a folder after a `--filesystem=` override, roots to an HTTP server; whether the imported recipe's check ran in the Flatpak's sandbox was not said. The desktop: GNOME Shell 50.1, xdg-desktop-portal 1.21.1, the Flatpak on `org.gnome.Platform//51`. **For WP-237:** (1) the Desktop Search group's words and `documentation/desktop.md` for GNOME's own switch in the Flatpak; (2) a command's run in the Flatpak that names the workspace makes it on first use, with the documentation; (3) the recipe tab's layout, the user's item; (4) a run the daemon closes because it is told to end is closed as interrupted (decided); (5) PM7 and the pages' "not yet in the Flatpak".
  - **An item to do, from the user (2026-12-13):** "the area where the responses and approval cards show are very short height at the top. The settings for the recipe takes up most of the vertical space. We need a way to expand the top view more, and let the recipe settings have a scroll bar. Note as an item to do." The recipe's tab: its run's timeline is short and the recipe's form takes most of the height. Not the Flatpak's alone. Placed in WP-237.

---

### WP-237. What the Flatpak showed

**Builds.** Whatever WP-236 found, each a fix with a test. Sized for one certain thing:

- **The daemon's notices in the Flatpak,** if row 1 fails. The route is the user's to choose once the trial has shown what the portal says. The candidates, none preferred before the trial: the window's process sends for the daemon while one is attached, and the daemon sends alone only when none is; a small helper process, dumpable, started by the daemon to make the one call; the Background portal's status with no notice. Whatever is chosen, the daemon stays not dumpable.
- **D12's answers** go into [PM7](../decisions/process-model.md#pm7-the-daemons-life): whether the Background portal must be asked, and how a run cut off is told.

**Done when.** Each failed row of WP-236 is fixed and tried again by the user, or listed in [Left open](#left-open) with why.

**Settled by the lead on 2026-12-13, from the user's report under WP-236.** Row 1 passed, so nothing of the notices is built. Four items, each a fix with a test:

1. **Desktop search in the Flatpak.** Flatpak's export of the search provider's file adds `DefaultDisabled=true`, so GNOME's own switch for Tureen is off to begin with there. In the Flatpak alone the Desktop Search group's description says Tureen must also be switched on in GNOME's Settings, under Search; natively the sentence stays ("can also switch Tureen off"). No switch or setting changes. `documentation/desktop.md` says the same, and its three "not yet in the Flatpak" sentences, with `agents.md`'s on notices, say what the user saw on 2026-12-13 and no more.
2. **A command's run that names the Flatpak's workspace makes it on first use.** In the Flatpak alone, `tureen run` and `tureen recipe run` with `--folder` or `--allow-folder` naming the workspace's own path make it where it is not there (`workspace.make`, mode 0o700, a link in its place refused), at the point the path is first checked for the run; then everything goes on exactly as for any folder no grant holds: the question on the terminal for this run alone, refused with no terminal, `runGrants`, nothing written to the list of granted folders. Any other missing folder, a path inside the workspace among them, is refused as before in the same words; natively nothing changes; a typed call (`tools call`) makes nothing. The two user pages say where the workspace is and that `--folder` with it works from a terminal.
3. **The recipe tab's layout** (the user's item). In recipe mode only, the run's area (the timeline with the run's lines and controls) and the editor are the two children of a vertical `Gtk.Paned` whose handle the person drags; the timeline takes the height a window gains. The form scrolls by itself in what the folder picker and the buttons leave of the editor, with no `max_content_height`; Run, Stop and the folder picker stay in view at every position of the handle. To begin with the run's area has at least half of the tab's height, or more where the editor's natural height is less than half; the position is set once, when the tab first has a height, and is then the person's: not moved by a run, a redrawn form or a resize beyond what the paned does, kept for the life of the tab, stored nowhere, no setting, no string. Neither side can be dragged to nothing. The New Agent's and Conductor's task tabs are not changed.
4. **A run the daemon closes because it is told to end is closed as interrupted** (the user, 2026-12-13: "Show it as interrupted, go with your recommendation"; PM7's table already said so). On SIGTERM and SIGINT the daemon's stop closes its working runs through `Engine.stop(interrupted=…)` with one new sentence saying why, as the take-over by a later version does with its own; runs that wait for an answer are left waiting. The daemon's own decision to end with nobody attached, a person's Stop, a command's Ctrl-C and the take-over's sentence are unchanged.

**As built on 2026-12-13 (`311975d`).** One builder, a fresh reviewer who saw the diff and this section alone, and one fix round.

| Item | As built |
| --- | --- |
| 1. Desktop search | `settings_descriptors._desktop_search_words`, read at each call: in the Flatpak (`flatpak.in_flatpak()`) the group's description ends "In the Flatpak, Tureen must also be switched on in GNOME’s Settings, under Search, where it is off to begin with."; natively the old sentence. `documentation/desktop.md` says GNOME's switch is off to begin with in the Flatpak, and what was tried there for search, Open With and quick ask; `agents.md` what was seen of the notices. |
| 2. The workspace from a terminal | `cli/folders.made_workspace`, reached from `folders.read(run=True)`, which `tureen run` and `tureen recipe run` alone pass. In the Flatpak the one Read call the command already made (`folders/list`) also gives the workspace's path; where the path typed, made absolute or resolved, is that path and no folder is there, **the command itself** makes it (`tools.workspace.make`, as `folders/add` does: mode 0o700, a link refused), since every instance of the Flatpak shares the data folder. No call was added, and nothing is granted: the question, `runGrants` and the engine's own check follow as for any folder. **Made earlier than a run:** as the path is first read, so a run then refused for another reason (`--explain`, no terminal, a Conductor's recipe, a question answered no) leaves the empty folder, as the window's first grant would. The reviewer judged the command making it sound; it is the first thing a command writes in the data folder. |
| 3. The recipe tab | `agent_view.RecipeSplit`, a vertical `Gtk.Paned`, in recipe mode alone. Above: the timeline (least height `RUN_AREA_LEAST`, 160) with the run's notice, progress, spending, steering and controls. Below: a scroller (least `FORM_LEAST`, 96) holding **the form and then the folder picker**, then the picker's line that says why Run is off, moved out of the picker so that it is never scrolled away, then Run and Stop. Placed once, at the first idle after the first allocation with a height: the editor at its natural height where that leaves the run's area half, else half. **The lead's first settlement, the picker pinned in view, was wrong and is changed:** with it a New Agent's recipe could not be given half (the picker alone is about 200 px, and in the Flatpak lists the workspace's files with no bound); the reviewer found it. Measured under Broadway, a recipe of 40 variables: the tab's least height for a New Agent's recipe 945 px before the package and 335 now; for Conductor's 176 before and 311 now, the window's own least height (500) unchanged. |
| 4. The daemon told to end | `daemon.ended_words`: "Interrupted: Tureen’s background service was ended, as at a logout or a shutdown". `Daemon.stop(ended=True)` from the signal handler alone passes it to `Engine.stop(interrupted=…)`. **No notice:** a run closed so with nobody attached would have been told of as "A Run Failed in the Background" as the session goes away; `Notices.hush`, called before the engine stops, tells of none (the reviewer's finding). What follows, read and left: such a run is failed, so a command attached then ends with status 1 where it ended with 130; a reply with no text closed so is left out of the next request, as after a kill; nothing picks the run up again. A command's Ctrl-C never reaches the daemon (it is started in a session of its own; a test holds it). |

**Tests.** `test_cli_agent.WorkspaceTests` and `test_cli_recipe.WorkspaceTests` (a faked Flatpak, a data folder the test made), `test_recipe_view` (seven layout tests, each waiting on the allocation; the delay aid: 34 OK, 149 handoffs), `test_daemon.StopTests` and `NotificationTests` (a daemon the test started, signalled by its exact PID), `test_desktop_documentation`. No file joined `tests/run_core.py`. Two new strings in the fourteen catalogues; the pot made again by xgettext (2798 entries).

**To be tried by the user,** in a Flatpak of `311975d` (the bundle named under WP-236's "Tried again"): the Desktop Search group's words; `flatpak run … run --folder` with the workspace before the window has granted it (it needs a data folder with no workspace, so a fresh one or the folder removed by the user); the recipe tab's handle and scrolling; a logout with a reply working. Natively the last two can be tried as well.

**The bundle for it, built by the lead on 2026-12-13** as WP-235's was (`git archive 311975d`, `flatpak-builder` into the step's folder under `/var/tmp`, `flatpak build-bundle`): `/var/tmp/tureen-step9/tureen-step9-311975d-aarch64.flatpak`, 20.7 MB, commit `f6b62516`. Installed by the user and nobody else.

---

### WP-238. The release entry

**Builds.** With the user, since each is theirs to set.

- **The version and its date** in `meson.build`, `src/main.py` and a new `<release>` in the metainfo. The number is the user's; the plan has called it a major version since 2026-11-27.
- **The release text,** from [WP-41's proposal](README.md#stage-4-closing-step-1), corrected: the backup's name is the one the shipped schema version gives, and the text says what is new in a few lines. The same day's take-over rule is said: a database at this version is not opened by an earlier build.
- **The README's statement on how the code was written.** The lead drafts it once the user has read Flathub's Generative AI policy at its source; the user edits it; it is committed alone (decided on 2026-11-28).
- **CI's Flatpak install** is tried once without `--no-static-deltas` ([step 5](step-5.md#left-open), row 13); the flag goes if the jobs pass.
- **The suite's time.** It takes 41 to 57 minutes against a limit of 90. Looked at, not changed, unless this step's tests push it past 70: then the slowest files are named and the user decides whether the suite is split.

**Done when.** The entry validates (`appstreamcli`), the README has the statement, and CI is green on the commit.

**Closed on 2026-12-13, on the user's word, without the version's change.** The release will be 1.0.0; no date is picked, and more features are to be built before it. Of what this package was to build: CI's install with static deltas is done (`2adcb59`); the suite's time was named by file (`4b2ca17`) and the suite split in two jobs for each kind of runner, the user's choice (`64e810f`); the release text and the README's statement are drafted below. **Not done, and now [gates before a release](README.md#gates-before-a-release):** the number and the date in `meson.build`, `src/main.py` and the metainfo, the entry's validation, and the statement in the README, which waits for the user's edits. So "Done when" is not met as written; [Left open](#left-open), row 34.

**As it goes, 2026-12-13.**

- **The suite's time, looked at.** On `311975d` the Flatpak job's regression tests took 4063 s (67.7 minutes) on `ubuntu-26.04`, against meson's limit of 5400 s (`tests/meson.build`); the job whole 72 minutes there and 64 on arm; `core` 30 minutes. Step 9 began at 41 to 57 minutes for the suite. **Under the 70 minutes at which the plan has the slowest files named and the user decide on a split, by little:** told to the user. Meson's log gives no time by file.
- **CI's install without `--no-static-deltas`:** `2adcb59`, the flag taken out and the second try kept. With the flag the install took 1 minute 50 s on `311975d`. **Both Flatpak jobs passed on `2adcb59`** (the install 55 s, the tests 3605 s and 3627 s): the flag stays out, and step 5's row 13 is closed.
- **`core` failed on `2adcb59`, 1 of 4644, and the fault is the product's:** `test_flatpak_folders.RunTests.test_the_file_tools_work_through_the_mapping_and_nothing_names_the_path_opened` had `grep` over the folder answer "0 matching lines for TWO" after an `edit` of a file in it, both calls of one reply. The executor runs a reply's calls up to `limits.parallel_tool_calls` (2) at once, and a call waits for an earlier one only where both name **the same path** (`executor._same_file`, step 7): a folder that holds the file written is another path, and a command names none, so an edit and a search of its folder, or a write and a command, may run together. The test, of step 7, expects the order. **Settled by the lead, told to the user:** a call waits for an earlier unended call of the reply where one of the two changes a file and the other names that file or a folder that holds it, and a command or a git call keeps its order among the reply's file calls and commands. Built as a fix of its own, on this page under [Left open](#left-open), row 28.
- **CI on `c4605bb`, all four jobs green, and the suite past 70 minutes on one runner.** The Flatpak job's regression tests: **4557 s (75.9 minutes) on `ubuntu-26.04`**, 3719 s (62 minutes) on arm, 6167 tests; `core` 4663 tests in 1988 s. The same suite but for ten tests took 3605 s on the same kind of runner three hours before (`2adcb59`): the runner's speed moves it by a quarter, and the limit of 5400 s is 14 minutes away on the slow one. **Past the plan's 70: the slowest files are to be named and the user decides on a split.** By the `core` job's time stamps, the headless files that take longest there (Python 3.11, no display): `test_cli_run` 157 s, `test_cli_collections` 150, `test_os_git` 115, `test_cli_approval` 86, `test_mcp_http` 84, `test_cli_history` 81, `test_daemon` 80, `test_cli_commands` 70, `test_engine` 63, `test_mcp_server` 58; the 115 headless files are 1987 s of it, so the files that need a display, about 1,590 tests, are the larger half and no log times them by file.
- **The runner names the slowest files (`4b2ca17`).** `tests/run.py` ends a run of more than one file with "Seconds by test file, the slowest first" and the forty slowest, each test's time counted from the end of the test before, so a class's setting up counts for its file. It lands in meson's `testlog.txt`, which the Flatpak jobs keep as an artifact. No product code, no string. CI on it gives the list for the suite whole.
- **CI on `4b2ca17`, all four jobs green, and the list read (2026-12-13).** The Flatpak job's suite, 6167 tests (31 skipped): 4051 s (67.5 minutes) on `ubuntu-26.04`, 3664 s (61 minutes) on arm; `core` 33 minutes. So the same suite has taken 3605, 4063, 4557 and 4051 s on x86 in one day: the spread is the runner's. The slowest files on x86, in seconds (arm in brackets): `test_preferences` 208 (229), `test_chat_view` 179 (173), `test_cli_collections` 163 (154), `test_cli_run` 161 (157), `test_os_git` 123 (114), `test_quick_ask` 122 (99), `test_mcp_http` 105 (89), `test_ui` 94 (89), `test_rejoin` 94 (80), `test_recipe_view` 94 (99), `test_agent_view` 91 (82), `test_daemon` 90 (82), `test_cli_approval` 89 (86), `test_cli_history` 89 (84), `test_engine` 82 (65), `test_window_daemon` 81 (71), `test_cli_commands` 76 (72), `test_mcp_server` 68 (54), `test_tool_executor` 66 (47), `test_chat_run` 53 (42). The forty slowest files take 2888 s of the 4051, the slowest one 5 %: no one file is the cause, and the two orders are nearly the same, so the list is steady. **The lead's recommendation:** raise meson's limit from 5400 s to 7200 s, since the limit is a guard against a hang and a slow runner has come within 14 minutes of it, and leave the split until the suite's usual time passes 75 minutes; a split in two jobs would pay the Flatpak's build (about 5 minutes) twice. The user's to decide.
- **CI on `bf25f6b`, all four jobs green (2026-12-13).** The Flatpak job's suite took 4445 s (74 minutes) on `ubuntu-26.04` and 3675 s on arm: the fifth x86 time of the day, 60 to 76 minutes for one suite, 956 s from the limit at the nearest.
- **Asked of the user:** the version's number, the release's date, and whether Flathub's Generative AI policy has been read, before the README's statement is drafted.
- **Answered by the user on 2026-12-13.** The release will be **1.0.0**. **No date is picked:** more features are to be built before it. The lead may draft the README's statement. The suite's limit: the user asked for the problem and the options to be described, and has not decided.
- **The suite's time, decided by the user on 2026-12-13: split now** (the options put were: left; the limit raised to 120 minutes; two jobs for each kind of runner; two halves at once in one job; the headless files left to `core`). **Built by the lead, `64e810f`.** `tests/run.py` takes `TUREEN_TEST_PART=K/N` and runs that part: the test files' names, sorted, dealt out in turn (`tests/suite_parts.py`), so every file is in exactly one part and a new one needs no list. It says `Part 1 of 2: 90 of 179 test files` and ends, status 1, on a value it cannot read. Without the variable the whole suite runs, as `meson test` does natively. The workflow's `flatpak` job has `part: [1, 2]` beside the two runners, four jobs named `flatpak (ubuntu-26.04, 1)` and so on, **so a required check that names the old two jobs would wait for ever; told to the user.** The layouts, the benchmarks and the retrieval figures are recorded by part 1; artifacts are `validation-<runner>-part<K>`. By the times of `4b2ca17` the forty slowest files fall 1477 s and 1411 s to the two parts. Meson's limit stays 5400 s. `tests/test_suite_parts.py` (13 tests, headless, **added to `tests/run_core.py`, told to the user**) deals the real files into one to five parts, cuts a discovered suite of files it wrote (one that cannot be imported, one that skips itself whole, one with no test), and holds the workflow's list of parts to the number the runner is given. The development page says it. By the lead: `test_suite_parts` 13, `test_architecture` 23, `test_*documentation*` 47, all passing; `test_image*` as parts 1 and 2 ran 130 and 46 tests, the 176 of the whole; `3/2` refused in words; ruff and mypy clean.
- **What follows from no date, the lead's reading, told to the user:** the version in `meson.build` and `src/main.py` and the metainfo's new `<release>` wait for the date, since an entry needs one and the newest entry and the app's number are kept the same; they pass to [the gates before a release](README.md#gates-before-a-release). The draft text below stands for that day and is to be brought up to date with what is built after step 9.
- **The README's statement, the lead's draft for the user to edit (2026-12-13).** A section of its own before "Contribute". The policy, as quoted on [the facts page](../experiments/e-facts/gnome-portals-flathub.md#a-rule-that-was-not-asked-about), asks for "the affected parts and approximate extent". What is in square brackets only the user knows:

```markdown
## How Tureen is written

Tureen is written with AI coding tools, directed and tested by its author. Following Flathub's Generative AI policy, this is what they wrote:

- **Source code (`src/`) and tests (`tests/`).** [Most / nearly all] of it. Everything added for version 1.0.0 (the engine, the background service, the agents, recipes, the `tureen` command, the MCP server and client, the desktop integration) was written by Anthropic's Claude models from written plans, one reviewed change at a time. [Earlier versions: how much, and with which tools.]
- **Documentation (`documentation/`, the manual page, this README) and the release notes.** Drafted by AI and edited by the author.
- **Translations (`po/`).** All fourteen catalogues were made by AI and have not been reviewed by native speakers. See the [translation guide](po/README.md).
- **Icons and screenshots.** [By the author / say which.]
- **The Flatpak manifest.** [Written by the author without AI tools.]

The author decides what is built, tries each release on a real desktop, and answers for all of it. Corrections are welcome, to the translations most of all.
```

- **Noted with the draft, the user's to judge:** the policy's second rule is that a Flathub manifest "must not contain AI-generated or AI-assisted content", and disclosure does not lift it. No package of steps 1 to 9 changed `io.github.jackrabbithanna.Tureen.json` (its last commit is the rebrand's, `f93208d`, of 2026-11-25, and the ones before it are the user's own, back to June 2026); whether an AI tool had a hand in any of those, and in the manifest in Flathub's repository, is the user's knowledge. The third rule (no AI tool opens the submission's pull request or writes its messages) is kept by the user making the submission.
- **The release text, the lead's draft for the user to edit** (WP-41's, corrected: the backup's name is the one version 33 gives; what is new is said in two paragraphs, each claim a page of `documentation/`):

```xml
<description translate="no">
  <p>Tureen has been rebuilt around a new engine and a background service. Chats, comparisons, model conversations, decisions, images and agent runs work the same way, go on after the window is closed, and are kept in a new format.</p>
  <p>New in this version: agents that work on a task with tools, in folders you grant, asking before they change files or run commands; recipes that run a task again; a tureen command for terminals and scripts; an MCP server and the use of outside MCP servers; and a settings file to carry your setup to another computer.</p>
  <p>On GNOME, sessions can be found from the Activities overview, images and documents opened with Tureen from Files, a quick question asked from a shortcut, and notifications tell you when a run finishes or waits for an answer.</p>
  <p>Sessions from earlier versions are not carried over: chats, comparisons, model conversations, decisions, images, and unsent drafts. Hosts, knowledge collections, and API keys are kept.</p>
  <p>Before upgrading, Tureen saves a backup of the previous database, which still holds the earlier sessions, beside it as tureen.db.pre-v33-&lt;time&gt;.bak. On the first start, Tureen names that file. It is kept until you remove it.</p>
  <p>Older versions of Tureen cannot open the upgraded database.</p>
</description>
```

---

### WP-239. Closing step 9

**Builds.** The pages brought up to what was built: this page's "Done on" notes; the plans' pages (Conductor's recipes, the MCP client's roots, the command line, settings storage, the schema, the protocol's calls, the settings inventory); every row of every step's "Left open" marked closed, kept or later; the README's gates left with only what needs another machine or the old line.

**Done when.** Every **proposed** on this page is settled or listed. The link check is clean. CI is green in all four jobs on the step's last commit.

**Closed on 2026-12-13.** Every **proposed** on this page is settled, in the table below, but the release's number, date and text, which are the user's and are gates now. Every row of every step's "Left open" is marked. The link check is clean (3,142 links). The step's last commit is `64e810f`, and **CI is green on it in all six jobs**: the two parts ran 3239 and 2941 tests, the 6180 of the whole suite, in 28 and 21 minutes on x86 and 29 and 25 on arm, the longest Flatpak job 33 minutes whole. The two parts together took 2908 s on x86 where one run took 3605 to 4557 s: a long run slows as it goes. `core`, at 35 minutes, is now the longest job. What follows is the record of the work as it went.

**As it goes, 2026-12-13.** Begun while [WP-238](#wp-238-the-release-entry) waits for the user's number, date and statement; the plan pages by the lead, nothing built by a builder.

- **Every row of every step's "Left open" is marked.** Steps 2 to 9, 188 rows: a last column, "At step 9's close", says closed, kept or later for each. The rows that named a package of this step also say what was built and in which commit (28 rows of steps 2 to 8); those the Flatpak stop was to answer say what the user saw (step 3's row 25, step 7's row 17, step 8's rows 2, 5 and 10). Row 11 here is done by it. Four rows were added here (30 to 33) for what was noted on this page and in no row.
- **The README's gates** are gone through: D12, step 8 in the Flatpak and the two tests are struck as done; the x86 Ubuntu and Fedora repeats, the 7.1 kernel and the old line's last release stay. **One gate is neither another machine's nor the old line's and stays as it was: "the checks each plan lists under Checking"** (the schema's page and the protocol's). It was on the list before step 9 and no package of step 9 took it; told to the user.
- **`documentation/data-and-upgrades.md`** said the New Agent's commands never see Tureen's data folder, which is true of a contained command alone. Corrected (`bf25f6b`); `test_*documentation*`, 47 tests, pass.
- **The plans' pages, brought up to what was built.** Seven pages read whole against this page's "As built" blocks and the source (a read-only survey, then the lead's notes): `conductor.md` (8 notes: the format's two fields, the check as built against goose's, the order of a reply's calls, the recipe's tab), `mcp-client.md` (8: the two switches as rows, the capability, the probe, what the `mcpServers` form leaves out), `tureen-cli.md` (13 and a section "As built in step 9": the two commands, the options, the statuses, what a marked command may), `decisions/settings-storage.md` (9: the file as built line by line against SS6's five points, each of which the build made stricter or different), `storage-schema.md` (7: exports and replaced turns, how a row arrived, versions 32 and 33, the daemon told to end), `engine-protocol.md` (15 and a section: the four calls in the table and in who may call what, the sentence that said they were not built, `notLooked`, the ending `check`, the daemon told to end), `settings-inventory.md` (5: the `imports` mark, the two switches, the fixed bounds). Each note is dated 2026-12-13 and links the package. No design text was reworded. **No setting key was added in step 9.**
- **The link check is clean:** 3,130 links over the plans and `documentation/`, none broken (one old one in `experiments/wp170/results.md` fixed).
- **WP-236 is marked done in the README** (it had no mark: the stop was whole on 2026-12-13).

**Every "proposed" on this page, and how it was settled.**

| Where | Proposed | Settled |
| --- | --- | --- |
| The cutting, the order, the sizes | The lead's. | Built in the order written. The bound on an image's pixels became a package of its own after WP-229 (`c0e7b03`); the order of a reply's calls (`c4605bb`) and the runner's list of slow files (`4b2ca17`) were added at WP-238, neither a package. |
| Findings: decision 4 | Every descriptor says whether an import applies it or it waits. | **Built, stricter** (WP-228): `Descriptor.imports`, `apply` for the three `notify.*` switches alone, `confirm` for everything else. |
| Findings: decision 7 | `notifications/roots/list_changed` is never sent. | **As proposed** (WP-232): `listChanged: false`. |
| WP-221 | `folders/list`: 8 git starts at a time, 5 s each. | **As proposed:** `LOOK_MOST = 8`, `LOOK_SECONDS = 5.0`. |
| WP-221 | An image's bound: 64 million pixels, by GdkPixbuf's file info. | **The number as proposed; the reading not:** a header reader of Tureen's own (`image_files`), the user's decision of 2026-12-12 (row 13). |
| WP-223 | A change of an address's path alone keeps the key. | **As proposed:** `providers.base.keeps_key` asks `same_origin`. |
| WP-224 | `mcp_servers.contained_network`, 1. | **As proposed,** schema version 32. |
| WP-225 | The line "2 earlier versions". | **As proposed,** a plural: "{0} earlier version", "{0} earlier versions". |
| WP-225 | `"replacedBy": <run id>` in the JSON export. | **As proposed, on each message** of a replaced turn: a chat's JSON is a list of messages, not of runs. |
| WP-226 | The question asked every time; no setting. | **As proposed:** "Replace Turns?"; for an edit, asked when the edit is sent. |
| WP-226 | A `supersedes` that is not a whole tail refused by the chat kind. | **As proposed.** |
| WP-227 | The document: `format`, `version` 1, `exported`, `tureen`, seven members. | **As proposed.** |
| WP-228 | What matches what: a host by name and type, a server by name, a folder by real path, a rule by its whole content. | **As proposed.** |
| WP-228 | `notifications/settings/import_waiting`. | **As proposed,** to windows only; and a fourth call the plan did not name, `settings/imports`. |
| WP-229 | The group "Settings File"; switches all off to begin with; a refused file ends with status 2. | **As proposed.** Another window's import is offered by a toast with Review…, never a dialog over what the person is doing. |
| WP-230 | `preset`: `"conductor"` or `"agent"`, in format 1. | **As proposed.** |
| WP-231 | `check: {"command", "tries"}`, `tries` 1 to 3. | **As proposed;** a command of at most 500 characters, one line, never filled from a value. |
| WP-232 | The switch "Tell this server the agent's folders"; `mcp_servers.roots`, 0. | **The column as proposed,** schema version 33; **the label in title case,** "Tell This Server the Agent’s Folders". |
| WP-233 | The button reads "Allow for This Run" in an Ask Before Writing folder. | **Not as proposed:** the card already offers both buttons and they do the same there; one line on the card and the terminal says what allowing covers. Whether to offer one button alone was put to the user and not answered: kept. |
| WP-238 | The release text. | **Drafted,** the user's to edit. |

Nothing marked **proposed** on this page is left unsettled but the release text, which is the user's.

---

## Left open

**Gone through on 2026-12-13, for [WP-239](#wp-239-closing-step-9).** The last column says where each row stands as step 9 closes: closed, kept (it stands as written, to be taken up when wanted or when the user says) or later.

| | What | Where it goes | At step 9's close |
| --- | --- | --- | --- |
| 1 | D2, D3 and D8 again on x86 Ubuntu and on Fedora; Landlock's rule for Unix sockets on a 7.1 kernel. | A gate before a release; they need other machines. | **Later**: a gate. |
| 2 | The old line's last release, which announces the upgrade and offers an export. | A gate before a release; built on the old line. | **Later**: a gate. |
| 3 | B14's second look at quick ask. | When Warty's design is published (expected January 2027). | **Later.** |
| 4 | Run Again and Edit outside a chat: an agent's session, the single-response tab, the command line. Branching, with both versions live. | Later, if wanted (decision 5). | **Later.** |
| 5 | A recipe of fixed steps with the OS tools; recipe branches and loops; the mixed form; sub-recipes; a date variable. | Later (decision 2; step 4's row 1). | **Later.** |
| 6 | Roots announced as they change; roots for a contained server from its own folders. | Later, if a server needs them (decision 7). | **Later.** |
| 7 | Named settings profiles (B8); a session's own settings in the file; an import that removes what the file does not name. | Later. | **Later.** |
| 8 | Revert All for a run that is not the newest; a revert from the terminal. | Later; features, not faults (step 7's row 22). | **Later.** |
| 9 | A rejected run's message in a reopened session; a tab closed after its connection was lost does not stop its run; the first form's GET stream. | When wanted (step 1; step 2's row 19; step 6's row 11). | **Kept.** |
| 10 | Real SSH, cron and lingering; a key by variable or file (D6, D11). | Measured first; the documentation says they are not. | **Kept.** |
| 11 | The rows of steps 3 to 6 marked "when wanted" or "the user's" that this step does not name. | They stand as they are; WP-239 marks each. | **Closed.** |
| 12 | The names, numbers and shapes marked **proposed** on this page. | Settled by the lead at the start of the package that needs each; the list of settings an import applies is the user's at the second stop. | **Closed.** |
| 13 | **New (WP-221, 2026-12-12).** The bound on an image's pixels: GdkPixbuf's file info reads no header on the GNOME 50 runtime (glycin decodes whole, in a process the build sandbox cannot start). | **The user's:** a header reader of Tureen's own (the lead's recommendation), glycin's size call, or left open. Asked on 2026-12-12. **Decided by the user on 2026-12-12:** a header reader of Tureen's own, 64 million pixels; built as WP-221's ninth item, a package of its own after WP-229. **Built on 2026-12-12 (`c0e7b03`).** | **Closed.** |
| 14 | **New (WP-224, 2026-12-12).** The MCP servers' export (Claude Desktop's form) carries nothing of a server's sandbox, the network switch included. | Tureen's own settings file (WP-227) is where it can travel; the export stays as it is unless the user says otherwise. Told on 2026-12-12. **Decided by the user on 2026-12-12:** as recommended, the export stays as it is. | **Closed.** |
| 15 | **New (WP-225, 2026-12-12).** `tureen history show` prints a replaced turn as any other, unmarked, and its `--json` has no word of which runs are current. | When wanted; the export from the command line already follows WP-225. | **Kept.** |
| 16 | **New (WP-221, 2026-12-12).** `--trace` shows the tail of a command that ended between two sendings of its output only in the "answered" line: the runner sends output at most twice a second and not once more at its end. | When wanted; small. | **Kept.** |
| 17 | **New (WP-226, 2026-12-12).** A replacing run that ends before its host is asked has replaced its turns in the store all the same. The chat now draws it, with the line to what it replaced. | **The user's:** leave it so, or change the store's rule so that a run its host never saw replaces nothing (quick ask's Retry goes with it). Told on 2026-12-12. **Decided by the user on 2026-12-12:** as recommended, left as built: the turn is drawn. | **Closed.** |
| 18 | **New (WP-226, 2026-12-12).** A chat's tab does not follow a run another client starts in its session. An edit of a turn replaced that way names only ids replaced already, which the engine skips, so it is stored as a new turn. | When wanted: two windows on one chat. | **Kept.** |
| 19 | **New (WP-226's review, 2026-12-12).** `po/tureen.pot` has held 38 Swahili translations since `f93208d` (2026-11-25). | **Decided by the user on 2026-12-12:** cleared in WP-233. **Done on 2026-12-13** (`a648d30`): 41 of them, each already in `po/sw.po`. | **Closed.** |
| 20 | **New (WP-227, 2026-12-12).** `servers/list`, a Read call, gives a server's address whole, a user and password in it included, to a command the agent started as to anyone. `hosts/list` does not (`urlHasCredentials`). | When wanted; small: the public address and a flag, as a host's. | **Kept.** |
| 21 | **New (WP-228, 2026-12-12).** A host of a type that requires a key cannot be imported: the store refuses one without a key, where the plan says a marker gives a host that asks. | **The user's:** leave it not importable (as built), or let the store hold such a host with no key. Told on 2026-12-12. **Decided by the user on 2026-12-12:** as recommended, left not importable. | **Closed.** |
| 22 | **New (WP-230's review, 2026-12-12).** A task saved from a New Agent's session lists `shell` and `git`, and a recipe is refused where one of its tools is not offered: it does not run on an install without one. | **The user's:** run without a tool this install does not offer and say so (the lead's recommendation: it only narrows), or keep refusing. Told on 2026-12-12; before WP-236. | **Kept**: the user's, not answered. |
| 23 | **New (WP-234, 2026-12-13).** A waiting import is kept in the daemon's memory alone and does not keep the daemon alive: imported from a command with no window open, it is gone when the daemon ends by itself some thirty seconds later, though the command said the changes wait for confirmation in Tureen's window. Nothing is lost but the question; the file can be imported again. | **The user's:** leave it, with the documentation saying so (as built); or the command says so where no window is attached; or a waiting import holds the daemon for a bounded time. Told on 2026-12-13. | **Kept as built**: the user's, not answered. |
| 24 | **New (WP-236, 2026-12-13), the user's.** In a recipe's tab the run's timeline, where replies and approval cards show, is very short, and the recipe's form takes most of the height. | **Built in WP-237** (`311975d`): a handle to drag, the form and the folder picker scrolling together. To be tried by the user. | **Closed**; the user's second try is awaited. |
| 25 | **New (WP-237, 2026-12-13).** At the window's least height (500 px) the content needs 546: the bottom 46 px of every page is cut off, Run in a recipe's tab among it. Older than step 9; found by the builder's measuring. | Left: nobody works in a window that low. For WP-239 to list. | **Kept.** |
| 26 | **New (WP-237, 2026-12-13).** A take-over by a later version's window, with no window of the daemon's own version attached, can post "A Run Failed in the Background" for the run it interrupts, as the signalled stop would have before `Notices.hush`. Read, not seen. | Left: the window that took over is open and shows the run. For WP-239 to list. | **Kept.** |
| 27 | **New (WP-237, 2026-12-13).** The covers-folder line on an approval names a commit and a pull where the Flatpak has no git tool. | Left: true of nothing there, harmless. | **Kept.** |
| 28 | **New (CI on `2adcb59`, 2026-12-13).** A reply's calls run two at once, and a later one waited for an earlier one only where both named the same path: a search of a folder could run beside an edit of a file in it, a command beside a write (`executor._same_file`, step 7). | **Fixed on 2026-12-13 (`c4605bb`):** `executor._waits_for` in place of `_same_file`. A call waits for an earlier unended call of the reply where one of the two is of class write and their paths meet (the same, or a folder of one holding a path of the other; every path, `grep`'s several and a read-only git call's working folder on the new `Risk.names`, which nothing but the order reads), and where one of the two is a command or a git call that does more than read and the other an OS call. Two reads and calls that are no OS call run at once as before. Nine tests in `test_os_write.OrderTests` hold an earlier call open and prove the later one not started. No string, no user page. | **Closed.** |
| 29 | **New (the fix of row 28, 2026-12-13).** A call of a reply that is asked about is not waited for: the reply's later calls that did not need an answer run first, in the same stretch, and the asked call after the answer, so a later call may see a file as it was before an earlier one the person then allows. The results are still given in the calls' order. As built since step 2; read, not seen. | Left: the order of a question and the calls behind it is a design of its own. For WP-239 to list. | **Kept.** |
| 30 | **New (WP-236, 2026-12-13).** Not tried in the Flatpak, each left to the user's wish by its row: a key bound to `flatpak run … quick-ask` in GNOME's Custom Shortcuts; **Add Folder…** after a `--filesystem=` override; roots to an HTTP server; whether an imported recipe's check ran in the Flatpak's sandbox was not said. A permission folder the portal drops was never tried on a real portal (step 7's row 17). | When the user wishes; nothing waits for them. | **Kept.** |
| 31 | **New (WP-221 and WP-231, 2026-12-12), put to the user and not answered.** The composer's words for an image refused for its size are English alone (a tool's words, as `generate_text`'s). A recipe's check not run because nobody was there ends `tureen recipe run` with status 1, not the 3 an unanswered question gives. | The user's; small either way. | **Kept.** |
| 32 | **New (WP-238, 2026-12-13).** The suite: 6,167 tests, 60 to 76 minutes in the Flatpak jobs by the runner's speed, against a limit of 90 (step 8's row 14). `tests/run.py` names the slowest files since `4b2ca17`. | The user's at WP-238: left, the limit raised, or the suite split in two jobs. | **Closed.** Split in two jobs for each kind of runner on the user's word (`64e810f`). The list was read on `4b2ca17`: no one file is the cause (the slowest, `test_preferences`, 5 %); the lead recommends a limit of 7200 s and no split yet. |
| 33 | **New (WP-237, 2026-12-13).** A run from a terminal in the Flatpak that names the workspace makes the workspace before `--explain` and before a later refusal of the same command (the review's third finding). | Left: an empty folder of Tureen's own, in Tureen's own data. | **Kept.** |
| 34 | **New (WP-238, 2026-12-13).** The release entry is not written: the user set the number, 1.0.0, picked no date, and is to build more first. The README's statement is drafted and waits for the user's edits. | The user's; [gates before a release](README.md#gates-before-a-release). The draft text is to be brought up to date with what is built after this step. **Noted on 2026-12-13:** what is built after it is [step 10](step-10.md). | **Later.** |

## Related

- [Development plan](README.md), [step 2](step-2.md), [step 3](step-3.md), [step 4](step-4.md), [step 5](step-5.md), [step 6](step-6.md), [step 7](step-7.md), [step 8](step-8.md), [step 10](step-10.md), which follows this one, [agent brief](agent-brief.md), [lead prompt](lead-prompt.md), [source map](source-map.md), [baseline](baseline.md).
- [Settings storage](../decisions/settings-storage.md), [re-architecture scope](../decisions/re-architecture-scope.md), [process model](../decisions/process-model.md), [containment and the Flatpak](../decisions/containment-and-flatpak.md).
- [Conductor](../conductor.md), [MCP client](../mcp-client.md), [command line](../tureen-cli.md), [GNOME desktop integration](../gnome-desktop-integration.md), [engine protocol](../engine-protocol.md), [storage schema](../storage-schema.md), [settings inventory](../settings-inventory.md), [architecture](../architecture.md).
