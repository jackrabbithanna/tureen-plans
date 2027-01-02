# What else knows of `notify` and SkillsMP

Read at `ed37dfff`, whose `src/` is the one of `af25d02e`. Each place outside a feature's own files that knows of it beyond importing it, found by its names in the code, on the wire, in stored data and in words. Line numbers are of that commit. Paths are below `src/` unless they begin otherwise.

"Comment" means the place only mentions it: nothing breaks there, and a sentence has to change.

## Where this says otherwise than the plan

| The plan has | The source |
| --- | --- |
| `modules.md`: `notify` has 2 files and 182 lines, used by 2. `step-29.md`: named in about ten other files | The second file is `engine/messages.py`, 96 lines, and it is the delivery: the table there says delivery stays in the core. The tool alone is one file of 86 lines. **Nine other files name the tool and nine more the delivery,** 18 in all, and the built-in skill and four pages besides |
| `step-29.md`: SkillsMP is named in 13 others | 13 files of Python, as the plan says. In 3 of them only a comment does (`skills/reaching.py`, `widgets/skill_import.py`, `engine/errors.py`). In 10 something has to change |
| `modules.md`: SkillsMP owns "its words among the faults of `skills/words.py`" | There are more: 16 faults, and 6 functions beside them (`_skillsmp`, `_limit`, `sent_words`, `left_words`, `dropped_words`, `result_words`). `source_words` has two sentences that must stay without the feature, since an installed skill keeps `via` |
| WP-566: "its four methods in `credentials.py`" | Four methods, two constants and the schema made in `__init__`. `has_skillsmp_token` has a search of its own, so that no unlock is asked for |
| `modules.md`'s rows for a feature's ties | They fit. Two kinds of tie have no row: **words a model reads** (`notify` is in the built-in skill and in a table of sizes in the pages) and **data another feature keeps** (`via`, which skills from GitHub keep and check by `skillsmp.page_of`) |

## `notify`

Own files: `tools/notify.py`. The delivery, `engine/messages.py`, is treated apart below.

### The tool

| Kind of tie | Where | What |
| --- | --- | --- |
| Identifier | `tools/types.py` 276-277, `NOTIFY = 'notify'` | The tool's name, for all that has to know it without loading it. Kept in saved agents, in recipes, in a run's request and in its log |
| Identifier | `tools/registry.py` 42-45, `NOTICES = 'notices'` | The name of its source, of which it is the only tool |
| Identifier | `agent/presets.py` 53, `NOTICES = 'notices'` | The same written out a second time, since `presets` loads no registry |
| Registration | `runtime.py` 148, `Runtime.start`: `tools.register(NOTICES, notify_tools(context, db.settings, db.runs))` | It is handed the whole context, of which it uses the engine |
| Registration | `agent/presets.py` 128, the preset `AGENT` | The source is among those of a new agent. Order counts: between `COLLECTIONS` and `HOST` |
| Registration | `tools/registry.py` 57, `NAMED_ONLY` | Offered only to a run whose record names it |
| Policy | `agent/loop.py` 1363-1364, `AgentKind.tool_set` | Left out of the request while `notify.agent_message` is off. The tool asks the setting again as it is called (`Notify.risk`) |
| Policy | `agent/loop.py` 1812, `AgentKind._own_tools`; `agent/subagents.py` 955, `Agents.offered` | Never a sub-agent's: said twice, once for its request and once for what an orchestrator may give it |
| Policy | `tools/types.py` 294, `NEVER_OUTSIDE` | Left out of a run an outside client started (`AgentKind.tool_set`) |
| Policy | `mcp/server.py` 126 and 700, `Connection._outside` | Tureen as a server neither lists nor calls it |
| Policy | `tools/types.py` 298, `AS_WRITTEN` | A recipe made of a run keeps its arguments as they were written (`agent/saving.py`) |
| Policy, by its own declaration | `Risk.unasked`, `in_turn`, `as_written` | Read by `tools/policy.py` and `tools/executor.py` of any tool. No tie by name |
| Setting | `settings_registry.py` 150 and 266-269, `NOTIFY_AGENT_MESSAGE = 'notify.agent_message'` | The key and its row under **Notifications**, `imports='apply'`. Three other keys begin with `notify.` and are not this feature's |
| Data | `run_store.py` 1305, `RunStore.facts_of`, asked for `notified` (`tools/notify.py` 27) | The count after a restart is read from the results in the log. The function is general and has no other user |
| Window | `widgets/tool_view.py` 284 `message_result`, 607 and 621 in `tool_renderers` (`'notify': message`) | The line in the timeline |
| Data kept by others | A saved agent's and a recipe's list of tools; a run's record | They keep the name. Without the feature it is "a name no longer registered", which `tool_set` leaves out |

### The delivery

Core by the plan, and used by nothing else today.

| Kind of tie | Where | What |
| --- | --- | --- |
| Start, no end | `engine/engine.py` 89, 1289, 1383: `MessageCalls` is a base of `Engine`, `_init_messages()` in `__init__` | `engine.messages.MessageCalls._telling` holds the messages that wait. `Engine.stop` does nothing for them: `tell_person` ends by itself, at the run's stop or after 8 seconds |
| Handed over at the start | `engine/engine.py` 1352 `messenger`; `daemon.py` 609, `Daemon._serve`: `runtime.engine.messenger = self.notices.message` | How the daemon sends one itself |
| Words | `notifications.py` 122 `message_id`, 243-255 `message_notice`, 629 `Notices.message` | The notice's title and id, and its sending. `message_notice` is called by the tool alone |
| Call | `engine/names.py` 100-101 `MESSAGE = 'notifications/agents/message'`, and its place in the list at 110 | The notice a window hears |
| Call | `engine/own.py` 1619-1621 and 1808: the schemas of `MESSAGE` and `notices/answer`, and `answer_notice` in `CALLS` | |
| Policy of calls | `engine/calls.py` 316, `notices/answer` is the window's; 457, `_change`: `MESSAGE` goes to windows alone | |
| Call | `engine/client.py` 189, 244-246 (why `messenger` and `tell_person` are not mirrored), 1008 `answer_notice` | |
| Window | `directory.py` 64 (`'messages'`), 537 `connect`, 624-628 `_notice`, 633-637 `answer_notice` | With nobody listening it answers `none` itself |
| Window, start and end | `window_notices.py` 73, connected as the window opens; 144-154 `WindowNotices.message` | In view or not, sent or not |

### Build, words, pages and tests

| Kind of tie | Where |
| --- | --- |
| Build | `meson.build` 411 (`engine/messages.py`), 465 (`tools/notify.py`); `po/POTFILES.in` |
| Catalogues | `Send Notification`; `An agent sends a message` and its help; `Message from {agent}`, `{agent}: {title}`, `An Agent`, in 14 catalogues. The last three are `notifications.py`'s |
| Words a model reads | `skills/builtin/tureen-tools/SKILL.md` 27 |
| Pages | `documentation/agents.md` 25, 37, 720; `command-line.md` 705, 707; `mcp-server.md` 55, 245; `small-models.md` 133 (its size in a request); `settings-file.md` 91 (the key among those applied at once) |
| Its own tests | `test_notify_tool.py` (351 lines) |
| Shared tests that name it in a list or a figure | `test_settings_store` 184, 239, 552; `test_preferences` 790, 1207; `test_mcp_server` 285; `test_agent_view` 62 (`LATER`); `test_agent_pages` 270, 296; `test_small_model` 301, 314; `test_result_fits` 545, 1170; `test_library_documentation` 67, 124, 140; `test_own_calls` 162, 180; `test_socket` 60, 73. By its source, `notices`: `test_agent_session` 60, `test_agent_allowance` 159, `test_recipe_agent` 708 |
| Shared tests that use it | `test_window_notices` 254-309; `test_daemon` 636-690 (no window, the portal, no service); `test_tools` 223; `test_recipe_saving` 109; `test_agent_allowance` 178 |
| Recordings | The scene `every_other_tool` (`scenes.py` 402, `play.py` 396 answers for the window), `answers/tools.json`, `answers/calls.json` |

## SkillsMP

Own files: `skills/skillsmp.py`, `engine/skillsmp.py`, `widgets/skillsmp_page.py`.

| Kind of tie | Where | What |
| --- | --- | --- |
| Registration, by name | `engine/engine.py` 86, 1288: `SkillsMPCalls` is a base of `Engine` | |
| Start and end | `engine/engine.py` 1379 `_init_skillsmp()` in `__init__`; 1470 `_stop_skillsmp()` in `stop` | The end cancels each search under way and refuses a later one. It stands after the outboxes are ended and the previews swept, and before the diagrams stop |
| State | `engine/skillsmp.py`: a lock, `_skillsmp_left`, `_skillsmp_stops`, `_skillsmp_ended`, all attributes of `Engine` | What is left of the day is in memory alone |
| Calls | `engine/own.py` 1157-1177 (three pairs of schemas, `SkillsMPStatus`, `SKILLSMP_LEFT`), 1793 in `CALLS` | `skillsmp/status`, `skillsmp/setToken`, `skillsmp/search` |
| Policy of calls | `engine/calls.py` 283, `OWN_ACCESS`: read, window, write; `engine/own.py` 1815, in `SECRET`: a refusal of its params never quotes them | An agent's own command is a marked connection, and so cannot search |
| Calls, the client | `engine/client.py` 83 `SKILLSMP_SECONDS = 45.0`, 122 (two waits, one the keyring's), 168-169 in `MIRRORED`, 783-792 three methods | |
| Key | `credentials.py` 31 `SKILLSMP_SCHEMA = '….SkillsMPToken'`, 32 `SKILLSMP_ATTRIBUTES`, 63 in `__init__`, 252-310 four methods | **The schema's name and the attribute are the stored identity:** change either and the token a person saved is not found |
| Data another feature keeps | `engine/own.py` 1006 `SKILL_VIA` (`kind` is the constant `skillsmp`), 1122 in `skills/fetch`; `engine/skill_imports.py` 59 and 367, `_fetch_skills`, by `skillsmp.page_of` | Kept with the skill as its source, in the store and for good. Without the feature it has still to be read and shown |
| Words | `skills/words.py` 152 `_skillsmp`, 163 `_limit`, 286-305 (16 faults in the table), 416-436 `sent_words`, `left_words`, `dropped_words`, `result_words` | The codes `skillsmp_…` go over the socket, so a command of another build may ask for one |
| Words that stay | `skills/words.py` 462-463, `source_words` | "Listed by SkillsMP", said of an installed skill |
| Window, its entry | `widgets/skill_manager.py` 54, 373 `searching`, 403 and 409 `_add_actions`, 422 `_list_page`, 543 `offer_adding`, 568 `search_skillsmp`, 576 `install_found` | The page is handed the whole manager. `offer_adding` joins its state with that of an import |
| Command | `cli/skills.py` 116-127, `_add_imports` (the parser of `skills search`); `cli/skill_imports.py` 690-740, `search_skills` and `_after` | The command's name is `search`, without the site's |
| Shared code it uses | `skills/reaching.py` (with `skills/github.py`), `tools/web.pinned`, `web_import.REDIRECTS`, `skills/unpacking.Refused` and `Stopped`, `engine/skills._plain`, `widgets/skill_import.ImportLane`, `label` and `said` | Imports, named here since each is a private or a borrowed name |
| Comment | `skills/reaching.py` 1-2, `widgets/skill_import.py` 12-13, `engine/errors.py` 242-244, `engine/own.py` 1 and 2057, `engine/engine.py` 1295 | |
| Setting, table, migration | None | |
| Build | `meson.build` 285, 403, 568; `po/POTFILES.in` 110 and 255; `data/completions/tureen.fish` 362 and `data/tureen.1` 1126-1127, both written by hand and held to the parser by `test_cli_complete` | |
| Catalogues | The entry in the menu, 20 sentences of `skills/words.py` that name the site and a few that do not, 3 of `engine/skillsmp.py`, the page's and the command's, in 14 catalogues | |
| Pages | `documentation/skills.md` 152, 185-195, 351, 380; `command-line.md` 37, 445; `hosts-and-providers.md` 356 (what the keyring holds); `settings-file.md` 35 (what is not in the file); `README.md` 24 | |
| Its own tests | `test_skillsmp.py` (597 lines), `test_skillsmp_page.py` (363), `skillsmp_kit.py` (70) | |
| Shared tests that name it in a list | `test_own_calls` 120, 173, 193, 677, 811-815; `test_socket` 88; `test_client` 482-483; `test_mcp_door` 145-147; `test_skill_manager` 274-276; `test_skill_import` 140; `test_skill_rules` 194 (why its calls are not there); `test_skills_documentation` 43, 106, 258-263 | |
| Shared tests that use it | `test_cli_skill_imports` 545-592; `test_skill_updates` 204, 380 (`via`) | |
| Shared helpers of the tests | `host_kit.py` 34, 99-123 (the keyring in memory, held to every public method of `CredentialStore`); `daemon_child.py` 37, 622-628, 715, 744; `outside_kit.py` 20, 44; `runner_home.py` 22 (that no test reaches it) | |
| Recordings | `answers/calls.json`; the scene `the_other_calls` (`scenes.py` 721-722) | |

## What the next packages can use of this

- **`notify` has one tie that is easy to miss:** the name of its source is written out twice (`tools/registry.py`, `agent/presets.py`). Nothing but a test would say that they differ.
- **A removal trial of `notify` has to settle who owns `engine/messages.py`.** As the core's it has no user in a build without the tool. Its calls are in the lists that the shared tests hold whole (`test_own_calls`, `test_socket`).
- **SkillsMP's ties to imports of skills go both ways.** `engine/skill_imports.py` asks `skillsmp.page_of` to clean the page an address came with, and the page of results fetches by the import's own lane.
