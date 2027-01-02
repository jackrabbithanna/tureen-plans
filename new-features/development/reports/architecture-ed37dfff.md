# The architecture report: ed37dfff

Made by `tools/sides.py report`. Files stand here where step 29 puts them, whether they have moved or not, and a file that two sides use stands whole on the side that keeps the rest of it. An import is counted for the file that defines the name, and for the one that is named where that only hands it on. Imports inside functions count.

## Files and lines by destination

| To | Python files | Lines | Of them to be split |
| --- | --- | --- | --- |
| `src` | 2 | 100 |  |
| `common/base` | 5 | 416 |  |
| `common/images` | 4 | 540 |  |
| `common/models` | 7 | 1,130 |  |
| `common/protocol` | 10 | 4,248 |  |
| `common/requests` | 16 | 4,211 |  |
| `common/settings` | 4 | 1,138 |  |
| `common/text` | 8 | 1,669 |  |
| `common/tools` | 5 | 1,760 |  |
| `common/words` | 5 | 2,446 |  |
| `daemon/base` | 5 | 1,395 | 1 |
| `daemon/store` | 39 | 12,901 | 4 |
| `daemon/providers` | 18 | 7,901 | 3 |
| `daemon/chatgpt` | 6 | 1,449 |  |
| `daemon/library` | 3 | 1,357 | 2 |
| `daemon/skills` | 17 | 4,252 | 5 |
| `daemon/diagrams` | 6 | 799 | 2 |
| `daemon/tools` | 34 | 24,888 | 5 |
| `daemon/mcp` | 13 | 6,755 |  |
| `daemon/runs` | 9 | 6,047 | 6 |
| `daemon/agent` | 30 | 15,836 | 6 |
| `daemon/serving` | 5 | 3,358 |  |
| `daemon/engine` | 44 | 18,976 | 4 |
| `daemon` | 5 | 2,465 | 1 |
| `clients/link` | 4 | 2,215 | 2 |
| `clients/words` | 4 | 748 |  |
| `clients/state` | 16 | 4,843 | 5 |
| `clients/widgets` | 128 | 60,535 |  |
| `clients/window` | 10 | 6,204 |  |
| `clients/cli` | 37 | 12,869 | 2 |
| `clients/search` | 2 | 362 | 1 |
| All | 501 | 213,813 | 49 |

## What goes against the order, by cause

270 pairs of files, 39 of them only inside functions: 176 clients to daemon; 45 within daemon, against its order; 30 daemon to clients; 15 common to daemon; 3 common to clients; 1 within clients, against its order.

| Taken from | By | Until | Why |
| --- | --- | --- | --- |
| `directory.py` | 1 | WP-563 | The context for tests that have the engine in their own process makes the window's directory. Such wiring goes to the tests' helpers. |
| `window_context.py` | 1 | WP-563 | The runtime for tests that have the engine in their own process makes the window's context. Such wiring goes to the tests' helpers. |
| `notifications.py` | 57 | WP-565 | One file has the daemon's delivery, the words of a notification, which the window uses when it delivers one itself, and `plain`, by which every view cleans a text. Most views take `plain` of widgets/timeline.py. |
| `cli/output.py` | 19 | WP-565 | Taking out of a text what would work a terminal began as the command line's, and now whatever a model reads or writes goes through it in the daemon. |
| `history.py` | 14 | WP-565 | The kinds of session, the title of one without any and the matching of words stand with the queries of the lists. Of the clients only the desktop's search queries, through a reader of its own. |
| `providers/__init__.py` | 13 | WP-565 | The package hands on the plain values of a model and a host beside the classes that reach one, and loading a value loads the package. |
| `providers/transport.py` | 12 | WP-565 | The check of an address and two errors stand in the file that reaches a host. They need nothing of it. |
| `engine/artifacts.py` | 11 | WP-565 | Reading and writing an artifact in pieces is done by calls, and stands beside the daemon's answers to them. |
| `knowledge.py` | 10 | WP-565 | Reading a document, which the window does for a PDF itself, and the settings of a collection stand with the cutting into passages and their embedding. |
| `providers/base.py` | 9 | WP-565 | What a model can do, which the window shows and `common` reasons about, is defined beside `Provider`, which every type of host builds on. |
| `tools/types.py` | 9 | WP-565 | The words for a tool's trust and origin, which clients show and stores keep, stand with `Tool` and `ToolContext`, and those need all that a folder permits. |
| `engine/own.py` | 7 | WP-565 | The module that checks every call also has the limits clients keep to and the forms of capabilities and times, and it hands on the notices' names, which are engine/names.py's. |
| `agent/plan.py` | 5 | WP-565 | Cleaning a text a model wrote is one line that the plan's tool had first. The window and the store of runs clean by it too. |
| `diagrams/settings.py` | 5 | WP-565 | The colours and the longest source of a diagram stand with the renderer's configuration, and the window, the files of drawings and the store hold to them. |
| `tools/host_search.py` | 5 | WP-565 | The search a host makes is shown among the tools before there is a run, by the name and listing that stand with the tool. |
| `tools/paths.py` | 4 | WP-565 | Whether one path is inside another is asked of the text alone, and stands with what a folder permits. |
| `engine/server.py` | 4 | WP-565 | The names of the first calls and the check of a socket's path stand in the file that serves the socket. |
| `cli/history.py` | 2 | WP-565 | A size in words began as the command line's, and an agent is told of a file's size by it. |
| `mcp_import.py` | 2 | WP-565 | What an outside server may be called is defined where the window reads another program's list of servers, and the store holds to it. |
| `project_giving.py` | 2 | WP-565 | The window works out what a project gives a new tab. The daemon needs one line of it for a name and, for a plan, the model and the settings a project's agent begins with. |
| `agent/create_skill.py` | 2 | WP-565 | The lists of tools show this one before there is a run, and its name and description stand with the tool. |
| `engine/project_models.py` | 2 | WP-565 | The command line asks about the models of a project's default before a run, by the class the engine asks with. A recipe as it is played takes the name of a model from it. |
| `skills/github_address.py` | 2 | WP-565 | Reading an address at GitHub needs no network, and stands with what is kept of a skill's source. |
| `skills/making.py` | 2 | WP-565 | The card and the command show a skill as the text it will be, which the file that writes it makes. |
| `run_instructions.py` | 2 | WP-565 | The names of the parts of a system prompt, by which the window shows them, stand with the store of the prompts. |
| `engine/attach.py` | 1 | WP-565 | One file says where the daemon of a data folder is found and what the two say to each other, which the daemon needs as it starts, and how a client attaches and starts one. |
| `attach_failure.py` | 1 | WP-565 | The daemon says why it has no folder for its socket in the words a client uses for that. |
| `search_reader.py` | 1 | WP-565 | The registry of settings takes two keys from the file that reads the database for the desktop's search. |
| `plan_comments.py` | 1 | WP-565 | The store of comments works out the place of a comment in a plan as the window does, by two names of the window's file. |
| `sending.py` | 1 | WP-565 | Why a host cannot give a single response is said by the view before it sends and by the daemon that refuses. |
| `widgets/feedback.py` | 1 | WP-565 | The functions that ask for a file to export to say in a toast how it went, and stand with those that write the file, which load no GTK. |
| `agent/allowance.py` | 1 | WP-565 | The page of MCP clients shows by the same words and figures as the daemon decides by, and they stand with the decision. |
| `agent/blocks.py` | 1 | WP-565 | The list of models names the two forms of an edit, which stand with the reading of one. |
| `agent/plan_first.py` | 1 | WP-565 | The command that prints a session says why a plan is not approved as a request for approval does. |
| `agent/diagram_faults.py` | 1 | WP-565 | The window draws the diagrams of a plan by the same limits as the daemon looks for their faults. |
| `web_import.py` | 1 | WP-565 | The window reads a pasted list of addresses and says how large a page may be. Fetching one is the daemon's, in the same file. |
| `providers/systemone.py` | 1 | WP-565 | A function of one line that shortens a decision model's name stands with the request to such a model. |
| `skills/project.py` | 1 | WP-565 | The sentence that says some skills were left out names the limit, which stands with the reading of a folder's skills. |
| `skills/unpacking.py` | 1 | WP-565 | The command that takes a skill out of an archive catches the refusal of the file that opens archives. |
| `vectors.py` | 1 | WP-565 | The names of the ways to compare two vectors, which the window offers, stand with the table of vectors. |
| `tools/registry.py` | 1 | WP-565 | A recipe checks the arguments of its steps against a tool's schema. The function reads the schema alone, and stands with the registry of the tools. |
| `tools/workspace.py` | 1 | WP-565 | A command makes the Flatpak's workspace as the daemon does, by the same function. |
| `comparison.py` | 5 | WP-577 | The view of a comparison makes its request and reads it back by functions that stand with the run, and four views check a model by `EngineTargets`, which makes the real provider class in the window. |
| `chat_run.py` | 3 | WP-577 | The chat makes its requests and reads its turns back from the log by functions that stand with the run itself. |
| `decision_run.py` | 3 | WP-577 | The view of a decision makes its request, checks it and reads it back from the log by functions that stand with the run. |
| `image_run.py` | 2 | WP-577 | The view of images makes its request, checks it and reads it back from the log by functions that stand with the run. |
| `model_conversation.py` | 2 | WP-577 | The view of a conversation of two models makes its requests and reads it back by functions that stand with the run. |
| `export.py` | 1 | WP-577 | The engine answers a request for an export with the functions of the window's file. They need the snapshot of each kind of run, and so leave it last. |
| `agent/loop.py` | 1 | WP-577 | An export of an agent's session is put together by a function that stands with the loop. |
| `generate_run.py` | 1 | WP-577 | The request for a single response is made by the file that runs it. |
| `mcp/oauth_http.py` | 3 | WP-578 | Signing in with ChatGPT makes its requests as signing in to an outside server does. What both need of OAuth goes to daemon/base. |
| `tools/web.py` | 3 | WP-578 | Skills are fetched from the network through the address checks of the tool that fetches a page. They go to daemon/base, whole, so that there is one guard. |
| `chatgpt_oauth.py` | 2 | WP-578 | The provider and the store know the failure of a sign-in by the class of the file that signs in. |
| `mcp/oauth.py` | 2 | WP-578 | Signing in with ChatGPT makes its proof and checks a token's form as signing in to an outside server does. |
| `providers/registry.py` | 2 | WP-578 | The store asks the registry whether an address fits its type of host, and whether a host is paid. |
| `agent/blocks.py` | 1 | WP-578 | The messages of a run tell a model what came of its edit blocks by a function that stands with the reading of them. |
| `agent/draw_diagram.py` | 1 | WP-578 | The tool for a project's diagrams has the schema and the answers of the agent's tool that draws one. |
| `agent/loop.py` | 1 | WP-578 | The chat asks a function of the loop whether a model can call tools. |
| `agent/plan.py` | 1 | WP-578 | The tool that changes a project's plan cleans a text and replaces one by the functions of the agent's own plan. |
| `agent/plan_first.py` | 1 | WP-578 | The executor reads from the log whether a run planned first and its plan was approved, by the agent's own functions. |
| `agent/project_skills.py` | 1 | WP-578 | The executor makes the list of a folder's skills itself. It is to be handed what it asks of it. |
| `agent/skill_list.py` | 1 | WP-578 | The executor reads from the log which skills a run was given, by the agent's own function. It is to be handed the answer. |
| `agent/skill_scripts.py` | 1 | WP-578 | The executor asks which scripts of skills may run. It is to be handed the answer. |
| `agent/summary.py` | 1 | WP-578 | A chat is compacted by the agent's summary: its marks, its note and what it leaves out. |
| `chatgpt_reasons.py` | 1 | WP-578 | The provider and the sessions say why a connection ended in the same words, which are a file of their own that imports nothing. |
| `chatgpt_sessions.py` | 1 | WP-578 | The store makes the sessions of ChatGPT itself, where it could be handed them as it is made. |
| `engine/server.py` | 1 | WP-578 | MCP over HTTP says who calls by the class of the socket's server. The class goes to daemon/base. |
| `mcp/oauth_listener.py` | 1 | WP-578 | Signing in with ChatGPT waits for the browser with the listener made for outside servers. |
| `notifications.py` | 1 | WP-578 | The tool `notify` makes its notice by the file that delivers it. It is to be handed the sender. |
| `providers/__init__.py` | 1 | WP-578 | The store of hosts takes the type of a host from the package that hands on the registry's function. |
| `providers/base.py` | 1 | WP-578 | A change of settings is refused where a type of host has no such switch, by a function that stands with the types. |
| `chat_run.py` | 1 | WP-578 | The tool `generate_text` asks a model within the calling run by the chat's own checks, sizes, pieces and costs. |
| `decision_run.py` | 1 | WP-578 | The tool `decide` prepares and sends its questions within the calling run as a decision does. |
| `image_run.py` | 1 | WP-578 | The tool `generate_image` checks its options, sends and reads the answer within the calling run as an image run does. |
| `tools/files.py` | 1 | WP-578 | Putting a change back reads and writes the file by the functions of the file tools. |
| `tools/plan_looks.py` | 1 | WP-578 | The store of the work on a plan names a diagram as the tool that reads plans does. |

## What others use of each area of the daemon

Each name with the number of files outside the area that use it, clients among them, and how many more names a single file uses. `tools/sides.py names AREA` has them all, with who uses them.

### `daemon/base`: 77 names of 5 files, used by 69 files

- `paths.py`: within 24, PathError 14, Folders 13, seen 10, follow 9, home_folder 9, open_checked 9, real 8, resolve 7, PathChanged 5, SKILLS 5, own_folders 5, owned 5, Grant 4, Where 4, is_git 4, grants_of_run 3, there 3, SYSTEM_SKILLS 2, TRUST 2, TUREEN 2, bind_fault 2, holds_in 2, in_skills 2, open_parent 2, workspace_of 2, 12 more
- `owner.py`: mine 19, of 9, Held 2, KEY 2, name_of 2, whose 2, 4 more
- `reaper.py`: PIPE 4, end 4, poll 4, spawn 4, Child 3, children_of 3, ENDING_SECONDS 2, KILL_SECONDS 2, STUCK 2, 9 more
- `credentials.py`: ABSENT 3, CredentialStore 2, LOCKED 2, 3 more
- `peer.py`: ForRun 3, 4 more

### `daemon/store`: 213 names of 25 files, used by 56 files

- `project_store.py`: ProjectError 8, ProjectGone 7, REVIEW 6, PlanGone 5, AUTOMATIC 3, ProjectArchived 3, VersionGone 3, Work 3, DO_TASK 2, NoPlan 2, PlanFinished 2, TaskGone 2, work_of 2, 8 more
- `run_instructions.py`: AGENT 3, AGENTS_FILE 3, COLLECTIONS 3, FOLDER 3, NOTES 3, OWN 3, PLANNED 3, PLANNING 3, PLANS 3, PROJECT 3, ROLES 3, SERVERS 3, SKILLS 3, SUBAGENTS 3, KINDS 2, RULES 2, WORKED 2, 3 more
- `history.py`: display_chat_title 10, HISTORY 4, LISTED 4, QUICK 3, ACTIVITY_KINDS 2, CATEGORIES 2, SHOWN 2, folded_words 2, is_activity 2, is_listed 2, words_begin 2, 14 more
- `project_task_store.py`: DONE 6, IN_PROGRESS 4, PERSON 3, BadChange 2, MOST_TASKS 2, PENDING 2, TaskHeld 2, TaskMarked 2, TaskOut 2, TooManyTasks 2, 12 more
- `notes_store.py`: place_of 3, CHARACTERS 2, EVERYWHERE 2, MOST 2, Place 2, TooMany 2, in_folder 2, in_project 2, 3 more
- `run_store.py`: DocumentTooLarge 3, MOST_DOCUMENT_BYTES 3, SessionGone 2, 9 more
- `agent_folders.py`: FolderRefused 3, check_path 3, 7 more
- `diagram_store.py`: MOST_DIAGRAMS 3, MOST_BYTES 2, MOST_CHARACTERS 2, NAME_MOST 2, SourceTooLong 2, 2 more
- `mcp_servers.py`: DENIED 2, ServerRefused 2, 9 more
- `plan_work_store.py`: next_of 2, 9 more
- `settings_changes.py`: 11 by one file each
- `project_plan_store.py`: MOST_PLANS 2, TooManyPlans 2, 6 more
- `settings_file.py`: FileRefused 2, 7 more
- `settings_store.py`: ORCHESTRATOR 2, 5 more
- `project_comment_store.py`: 6 by one file each
- `project_diagram_store.py`: TooManyDiagrams 2, 4 more
- `vectors.py`: validate_dimensions 2, 4 more
- `session_states.py`: 5 by one file each
- `store_common.py`: NameTaken 5
- `file_changes.py`: 3 by one file each
- `project_text_store.py`: 3 by one file each
- `writer.py`: write_guarded 2
- `origin_store.py`: SERVER 1
- `run_derived.py`: call_uid 1
- `storage.py`: ChatStorage 1

### `daemon/providers`: 42 names of 6 files, used by 54 files

- `transport.py`: RequestCancelled 27, ProviderError 20, validate_url 11, public_url 8, failure_code 3, too_long 2, 7 more
- `base.py`: supports 8, carried_for 4, thinking_values 4, Capabilities 3, generates 3, routing_refusal 2, sent_speed 2, sent_verbosity 2, 13 more
- `registry.py`: provider_class 8, PROVIDERS 2, 1 more
- `chatgpt.py`: describe 3, 1 more
- `systemone.py`: bare 2, 1 more
- `sockets.py`: Sockets 1

### `daemon/chatgpt`: 15 names of 4 files, used by 6 files

- `chatgpt_reasons.py`: LEFT 2, 9 more
- `chatgpt_oauth.py`: Failed 4
- `chatgpt_lines.py`: 3 by one file each
- `chatgpt_sessions.py`: Sessions 1

### `daemon/library`: 46 names of 3 files, used by 28 files

- `knowledge.py`: image_mime 8, MAX_FILE 5, TookTooLong 4, check_caption 4, given_up_after 4, make_document 4, DEFAULT_RAG 3, extract_document 3, new_config 3, passage 3, validate_rag 3, PRESETS 2, Unusable 2, augmented_messages 2, check_cancel 2, open_pdf 2, preset_for 2, 17 more
- `web_import.py`: REDIRECTS 3, MAX_CACHE 2, MAX_DOWNLOAD 2, normalize_url 2, 7 more
- `knowledge_service.py`: KnowledgeService 1

### `daemon/skills`: 103 names of 15 files, used by 19 files

- `places.py`: Everything 4, Found 4, LIBRARY 4, PROJECT 4, FOLDER 3, Place 3, BUILTIN 2, on_unsaid 2, 5 more
- `files.py`: Late 4, has_scripts 4, look 4, Files 2, SCRIPT_NAMES_MOST 2, digest 2, 3 more
- `reading.py`: read_with_text 4, Skill 3, DESCRIPTION_MOST 2, NoSkill 2, 5 more
- `offered.py`: everything 3, offered 2, outside 2, 7 more
- `making.py`: NOT_AS_SHOWN 2, SESSION 2, runs 2, skill_text 2, 4 more
- `unpacking.py`: Refused 4, Stopped 2, 6 more
- `state.py`: named 4, Look 2, State 2, 3 more
- `fence.py`: fenced 2, fitted 2, given 2, 4 more
- `project.py`: Project 3, find 3, Reach 2, 1 more
- `trash.py`: own_entry 2, 7 more
- `check.py`: 6 by one file each
- `github_address.py`: parse 2, 3 more
- `installing.py`: 5 by one file each
- `skillsmp.py`: 4 by one file each
- `github.py`: Client 2, 1 more

### `daemon/diagrams`: 10 names of 3 files, used by 13 files

- `diagram_faults.py`: words 3, drawn 2, fault 2, of_one 2, 2 more
- `settings.py`: SOURCE_LIMIT 3, COLOURS 2, 1 more
- `renderer.py`: Renderer 1

### `daemon/tools`: 242 names of 31 files, used by 66 files

- `types.py`: ToolContext 12, ToolError 10, Tool 9, ToolResult 9, PLAN_GIVEN 7, READ 7, TRUSTED 5, how_to_read 5, result_bytes 5, Caller 4, READ_RESOURCE 4, READ_RESULT 4, Risk 4, UNMARKED 4, kept_chat_use 4, MARKED 3, ORIGINS 3, PLAN 3, READ_DOCUMENT 3, ROLE 3, UNACCEPTED 3, chat_may_choose 3, DRAW_PROJECT_DIAGRAM 2, FORGET 2, IMAGE_SHOWN 2, NETWORK 2, NEVER_OUTSIDE 2, NOTIFY 2, PLAN_CHANGES 2, PROJECT_PLANS 2, Preview 2, REMEMBER 2, WRITE 2, begins_in 2, 20 more
- `contain.py`: FLATPAK_SANDBOX 3, HOST 3, CONTAINED 2, Refused 2, server_sandbox_words 2, 21 more
- `registry.py`: ToolRegistry 4, PLANS 3, ToolSet 3, AGENTS 2, CLIENTS 2, COLLECTIONS 2, HOST 2, MEMORY 2, NOTICES 2, OUTSIDE_JOIN 2, SERVERS 2, 5 more
- `executor.py`: can_ask 4, released 4, spent_by 4, 9 more
- `plan_looks.py`: PlanLooks 5, SESSION 5, ALL 4, STEPS 3, 3 more
- `tureen.py`: _plural 2, search 2, 16 more
- `host_search.py`: NAME 7, listing 4, 8 more
- `project_plans.py`: reading_call 3, OUTSIDE 2, _cut 2, fenced 2, shown_words 2, 5 more
- `os.py`: secret 3, 9 more
- `memory.py`: 11 by one file each
- `host.py`: mode 2, 8 more
- `policy.py`: EDIT_TOOL 2, 6 more
- `web.py`: local_address 2, pinned 2, resolve 2, 1 more
- `git.py`: 6 by one file each
- `workspace.py`: make 2, 4 more
- `files.py`: 5 by one file each
- `finding.py`: over 2, searching 2, 1 more
- `plan_rewrite.py`: too_long 2, 2 more
- `section_names.py`: size 2, 2 more
- `os_write.py`: 3 by one file each
- `plan_sight.py`: Sight 2, 1 more
- `runner.py`: 3 by one file each
- `running.py`: 3 by one file each
- `shared.py`: 3 by one file each
- `documents.py`: 2 by one file each
- `portal.py`: 2 by one file each
- `project_plan_changes.py`: plan_changing_tools 2
- `collections.py`: collection_tools 1
- `diagram.py`: client_tools 1
- `notify.py`: notify_tools 1
- `os_shell.py`: shell_tools 1

### `daemon/mcp`: 83 names of 11 files, used by 13 files

- `jsonrpc.py`: CANCELLED 2, FIRST_FORM 2, META_CAPABILITIES 2, META_VERSION 2, MODERN 2, MissingRequiredClientCapabilityError 2, NOTIFICATION 2, RESPONSE 2, SUPPORTED 2, TASKS 2, UnsupportedProtocolVersionError 2, encode 2, error_response 2, parse 2, progress 2, 15 more
- `client.py`: Servers 2, 12 more
- `starting.py`: answered 3, left_out 3, start 3, without 3, left_out_names 2
- `oauth_http.py`: SignInFailed 3, Stop 3, 3 more
- `switched_off.py`: for_a_client 2, take 2, words 2, 3 more
- `oauth.py`: TOKEN 2, 3 more
- `outside_tools.py`: 5 by one file each
- `resources.py`: 5 by one file each
- `oauth_listener.py`: 4 by one file each
- `prompts.py`: 4 by one file each
- `sign_in.py`: 2 by one file each

### `daemon/runs`: 135 names of 8 files, used by 25 files

- `chat_run.py`: with_sizes 4, Spent 3, check_target 3, context_of 3, reply_cost 3, CANCELLED_RESULT 2, COMPLETE 2, CannotSend 2, GIVEN 2, INTERRUPTED 2, PROJECT_NEWS 2, PROJECT_NOTE 2, RETRY 2, WITHOUT 2, asking 2, chat_title 2, close 2, not_asked_runs 2, page_figure 2, send_params 2, stream_model 2, turn_of 2, window_of 2, 58 more
- `run.py`: Fail 5, RunKind 5, Ask 3, Begun 3, Finish 3, Paused 3, Cancel 2, RunContext 2, Stopped 2, 1 more
- `model_conversation.py`: 12 by one file each
- `comparison.py`: EngineTargets 4, 7 more
- `image_run.py`: prepare 2, 9 more
- `decision_run.py`: prepare 2, questions_from_decide 2, 6 more
- `generate_run.py`: 3 by one file each
- `tool_run.py`: 3 by one file each

### `daemon/agent`: 80 names of 18 files, used by 26 files

- `allowance.py`: Around 2, MOST_MINUTES 2, WIDENED 2, profile_values 2, standings 2, 14 more
- `plan.py`: cleaned 7, TYPE 2, session_plan 2, 9 more
- `draw_diagram.py`: 10 by one file each
- `plan_first.py`: 8 by one file each
- `blocks.py`: TOOL 2, 5 more
- `summary.py`: 6 by one file each
- `create_skill.py`: listing 2, 2 more
- `loop.py`: 3 by one file each
- `project_skills.py`: Project 2, 1 more
- `preview.py`: 2 by one file each
- `subagents.py`: 2 by one file each
- `ask_user.py`: ask_tools 1
- `compact_run.py`: CompactKind 1
- `notes.py`: is_on 1
- `plan_document.py`: document_tools 1
- `player.py`: RecipeKind 1
- `skill_list.py`: kept 1
- `skill_scripts.py`: offered 1

### `daemon/serving`: 5 names of 3 files, used by 2 files

- `http.py`: 2 by one file each
- `server.py`: 2 by one file each
- `http_token.py`: HttpToken 1

### `daemon/engine`: 29 names of 6 files, used by 26 files

- `own.py`: seconds 4, JOB_STATES 2, read_capabilities 2, 8 more
- `server.py`: INITIALIZE 3, check_path 3, Caller 2, 8 more
- `artifacts.py`: read_whole 8, write_whole 6
- `project_models.py`: 3 by one file each
- `calls.py`: EngineService 1
- `engine.py`: Engine 1

### `daemon`: 13 names of 2 files, used by 59 files

- `notifications.py`: plain 55, ACTION 2, 10 more
- `main.py`: main 1

## Who uses `common` and `daemon/base`

| Of | Names used | Files that use it | By area |
| --- | --- | --- | --- |
| `common/base` | 34 | 53 | daemon/engine 8, daemon/tools 6, clients/cli 4, clients/widgets 4, clients/window 4, daemon/mcp 4, daemon/providers 4, daemon 3, clients/state 2, common/settings 2, daemon/base 2, daemon/library 2, daemon/store 2, common/requests 1, daemon/agent 1, daemon/chatgpt 1, daemon/runs 1, daemon/serving 1, src 1 |
| `common/images` | 17 | 17 | clients/widgets 10, daemon/tools 2, clients/cli 1, clients/state 1, clients/window 1, daemon/library 1, daemon/runs 1 |
| `common/models` | 67 | 47 | clients/widgets 13, daemon/agent 9, daemon/engine 6, daemon/runs 3, daemon/tools 3, clients/cli 2, clients/window 2, common/text 2, common/words 2, daemon/library 2, daemon/providers 2, daemon/store 1 |
| `common/protocol` | 400 | 192 | clients/widgets 47, daemon/engine 41, clients/cli 22, daemon/agent 22, daemon/store 11, daemon/runs 8, clients/window 7, daemon/mcp 5, clients/link 4, clients/state 4, daemon/serving 4, daemon/tools 4, common/text 3, daemon 3, common/requests 2, daemon/library 2, clients/words 1, common/tools 1, common/words 1 |
| `common/requests` | 262 | 136 | clients/widgets 39, daemon/agent 17, daemon/engine 15, clients/cli 11, daemon/providers 10, clients/state 8, daemon/runs 7, daemon/store 7, daemon/tools 6, clients/window 3, daemon/skills 3, common/models 2, common/protocol 2, clients/words 1, common/settings 1, daemon 1, daemon/library 1, daemon/mcp 1, daemon/serving 1 |
| `common/settings` | 126 | 87 | clients/widgets 17, daemon/agent 13, daemon/engine 12, daemon/tools 12, clients/window 6, clients/cli 5, common/models 4, common/requests 3, daemon/serving 3, daemon/store 3, clients/state 2, daemon 2, common/protocol 1, common/words 1, daemon/mcp 1, daemon/runs 1, daemon/skills 1 |
| `common/text` | 86 | 93 | clients/widgets 29, daemon/tools 11, clients/cli 9, daemon/agent 9, clients/state 8, daemon/engine 6, daemon/skills 6, daemon/store 5, clients/words 2, common/words 2, daemon/runs 2, common/protocol 1, daemon/diagrams 1, daemon/mcp 1, daemon/serving 1 |
| `common/tools` | 68 | 27 | daemon/engine 6, daemon/tools 6, daemon/agent 4, clients/widgets 3, daemon/mcp 3, clients/cli 2, clients/state 1, common/requests 1, common/words 1 |
| `common/words` | 181 | 90 | clients/widgets 44, clients/cli 13, daemon/agent 12, daemon/engine 9, clients/state 3, daemon/tools 3, clients/window 2, clients/words 2, daemon/runs 1, daemon/store 1 |
| `daemon/base` | 77 | 69 | daemon/agent 21, daemon/tools 14, daemon/engine 9, daemon/skills 8, daemon/store 4, clients/widgets 2, daemon 2, daemon/mcp 2, daemon/serving 2, clients/cli 1, common/words 1, daemon/chatgpt 1, daemon/diagrams 1, daemon/runs 1 |

## Circles among the files

**With the imports inside functions:** 6, of 147, 23, 3, 3, 2, 2 files.

- 147: daemon/agent 27, daemon/tools 26, daemon/providers 15, clients/cli 14, daemon/store 14, daemon/mcp 9, common/models 6, common/requests 6, daemon/runs 5, clients/link 4, common/settings 3, common/words 3, common/protocol 2, common/text 2, daemon/engine 2, daemon/library 2, clients/search 1, clients/state 1, common/base 1, common/tools 1, daemon 1, daemon/chatgpt 1, daemon/skills 1
- 23: clients/widgets 23
- 3: `clients/cli/agents.py`, `clients/cli/recipe.py`, `clients/cli/run.py`
- 3: `clients/widgets/plans/project_plan_window.py`, `clients/widgets/plans/works_on.py`, `clients/widgets/projects/project_windows.py`
- 2: `clients/window/activity_window.py`, `clients/window/window.py`
- 2: `daemon/serving/agent_runs.py`, `daemon/serving/server.py`

**Without them:** none.

## What the text alone does not say

- `cli/main.py`, line 82: importlib.import_module(f'{__package__}.{name}') may load a module that the text does not name. Stays: Each command has its parser in a file of its own in this folder, and the names are those of `cli.names.COMMANDS`.
- `cli/skills.py`, line 139: the module src/cli/skill_imports.py is handed on as a value. Stays: A command of `skills` is a function of that file, whose name the parser gives. Both files are in this folder.
- `providers/__init__.py`, line 50: importlib.import_module(f'{__name__}.{module}') may load a module that the text does not name. Stays: The provider classes are loaded when first named, by the table `LAZY` above it, all from this folder. The imports under TYPE_CHECKING name them for a reader.
- `widgets/chat_view.py`, line 2285: the module src/chat_run.py is handed on as a value. WP-577: The tab reads a record's settings by `settings_from_record` of the chat or of the single response, as its mode is, and takes the whole module for it.
- `widgets/chat_view.py`, line 2285: the module src/generate_run.py is handed on as a value. WP-577: The other of the two.

## What the splits leave

Worked out from the parts of `tools/sides-map.txt`, each definition with what it needs, and not by the tool.

- **After WP-565** two kinds of crossing are left between the sides: 18 pairs for the kinds of run (WP-577) and, until WP-563 has taken them, the two that wire tests. Two definitions that go to `common` still name something of the daemon: `check_arguments` of `tools/registry.py` has `Tool` in a hint, and `Asking` of `engine/project_models.py` asks for a host type's name, which loads the provider classes.
- **After WP-577** one is left: `EngineTargets` makes the real provider class in the window.
- **Against the daemon's order** 33 pairs are left for WP-578. The other 12 go with the parts of WP-565, as does the one among the clients.
