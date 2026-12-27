# Step 18: the chat's composer in pages, the web on by default, and an agent's thinking levels

Begun as a plan on 2026-12-26. This page cuts step 18 of the [development plan](README.md) into packages. **Planning is open:** five packages are planned, WP-378 to WP-382, each with nothing left to ask, and the user may add more. The next number is WP-383. WP-382 was added on 2026-12-27, to be built after WP-378; the user gave the word for it the same day ("Build that next after wp-378"). **The build began on 2026-12-26,** on the branch `step-14`, by the user's word to build WP-379 through WP-381, which the lead read as WP-380, WP-381, then WP-379, without WP-378, and went on with where it should have asked. **On 2026-12-27 the user said** that the first word was in error and that WP-378 is built too, after WP-379. So the order built is WP-380 (`f70b479`), WP-381 (`ce97274`), WP-379 (`52fbc75`), then WP-378 (`ba7f84f`), then WP-382 (`ec4134a`): against the order below, WP-379 was built on the Options expander and WP-378 moves its switches to the Tools page. **All five packages were built by 2026-12-27;** the run's closing commit is `c3c1e50` `[arm]` (ARM green; on x86 one intermittent timeout of the compact tests is open, point 11 under WP-378), the head `b32c1b5`, and what each package leaves for the user is under it, "For the user at the stop".

| Part | What it holds |
| --- | --- |
| [What step 18 is](#what-step-18-is) | The step, in a few lines |
| [What the source has today](#what-the-source-has-today) | What the packages build on |
| [Decided on 2026-12-26](#decided-on-2026-12-26) | What the user decided |
| [Proposed by the lead and not asked](#proposed-by-the-lead-and-not-asked) | Defaults the user has not decided |
| [The packages](#the-packages) | WP-378 to WP-382 |
| [Stop and look](#stop-and-look) | What the user tries at the end |
| [Left out of this step](#left-out-of-this-step) | What was weighed and is not built |

---

## What step 18 is

- **A chat's composer looks and works as an agent's does:** the model's row, the message, and under them pages in place of expanders and a dialog, with **Toggle Bottom Panel** to fold the pages away.
- **A response and a comparison follow,** since they share the chat's editor.
- **The web is at hand without a switch:** the host's search for agents and chats, and **Fetch Web Page** for chats, on by default.
- **It does not ask at every message:** one answer to the host's search covers a chat.
- **An agent thinks unless told not to, and how much is the person's to choose:** the levels a chat has, for every model that thinks.
- **The orchestrator chooses a sub-agent's thinking level,** as it chooses its model already.
- **An agent's notes are seen where its folders are chosen,** and it reads those of every folder chosen.

## What the source has today

Read by the lead on 2026-12-26, on `step-14` at `9095eee`. To be read again at each package's start.

**The chat's editor** (`src/tab.py`, `src/tab.ui`: `ChatEditor`)

- **Shared by three:** a chat and a response (`ChatTab`, mode `chat` or `generate`) and a comparison (`comparison_view`, mode `generate`, its host and model row hidden, its sources shown).
- **From the top:** **Use Knowledge** (`KnowledgeControl`), the composer with Server and Model over the message, a row with Thinking, Speed and Reply Detail, the expander **Options**, the button **Chat Settings…**, the expander **Context estimate** with **Count Exactly**, the line on a nearly full context, then **Compact…** and **Discard Draft**.
- **Thinking is a list of levels,** where an agent has a switch.
- **The context is measured only while its expander is open** (`update_context`). A warning opens it as a message is sent (`show_estimate`).

**The options** (`src/widgets/options_panel.py`)

- **It builds the settings once** (`settings_content`) and puts them in a dialog. A wrong value opens the dialog with the field in focus (`field_error`).
- **Also used by `TargetPicker`** (`model_target.py`), whose **Advanced settings…** in a model-to-model conversation opens the same dialog.

**The agent's tab** (`src/widgets/agent_view.py`)

- **`RunSplit`** is the handle, the first height and the fold; **`add_page`** a page in a scroller of its own; the switcher an `Adw.InlineViewSwitcher`; `_folded` hides what the line leaves out.
- **Its fold hides the task too,** and Run folds it.
- **Folded, the editor has its least height.**

**The search and the fetch**

- **`presets.default_tools`** leaves out the source `HOST`, whose one tool is `web_search`, from every default. The agent's loop, `tools/list` and the recipes' player all ask there.
- **A chat's switches** start off; a draft or a last turn sets them (`set_tool_names`).
- **The search is asked for once a run** (`Executor.permit`, `chat_run.search_offered`), by Network access, which begins as Ask Every Time. **Each message of a chat is a run,** so each asks again; `test_host_search` holds that.
- **A question not answered** within **Approval wait**, 300 seconds, ends the run.

**Thinking in an agent** (read for WP-380)

- **The tab has a switch alone,** on or off, shown only for a model that can be switched off (`agent_view.thinks`). A model that always thinks, such as `gpt-6.2-sol`, shows no control, though it takes Low to Max.
- **Off is the default,** in the tab and in `loop.AgentKind.fill`. For a model that has no Off, `sent_thinking` sends nothing and the host's default holds; the same where the switch is on and the model takes levels alone.
- **The engine takes a level already:** a run's record and a session's settings hold a boolean or a text. **A saved agent does not:** its check refuses anything but true or false (`agent/saved.py`), and the tab and the `tureen agents` words read a boolean alone.
- **A recipe's run has thinking off** (`agent/player.py`), and so has a recipe a sub-agent runs (`agent/subagents.py`). The writer of a compact's summary has it off too.

**A sub-agent's model and thinking** (`src/agent/subagents.py`, read for WP-381)

- **`spawn_agent` takes a `role` or a `model`** already, among those the run may use, a near name looked up (WP-276). With neither, the sub-agent has its parent's model. A recipe's sub-agent has the recipe's own.
- **It takes no thinking.** The sub-agent has its parent's setting.
- **`list_models`** gives each model's name, its roles and what it takes. That it gives no thinking levels is to be read again at the start.

**An agent's notes** (step 17's WP-374 and WP-375, read on 2026-12-27 for WP-382)

- **A run is sent** the notes of the deepest granted folder that holds its working folder, then those for everywhere (`tools.memory.folder_of`, `readable`; `agent.notes.take`). A further folder's reach no run.
- **They are seen and changed** on the Memory page of Preferences alone (`widgets/memory_page.py`: `MemoryNotes`, `NoteDialog`, `ask_forget`), by calls that only an unmarked window may make (`engine/notes.py`).
- **The Folders page** is `agent_folders.FolderPicker`: the working folder, the further ones, lines of notice, and in the Flatpak the workspace's files. It is locked while a run is under way.

## Decided on 2026-12-26

| # | Decided | In the user's words |
| --- | --- | --- |
| 1 | **A chat's settings are on pages under tabs,** as an agent's: tools, chat settings in place of the dialog, the context estimate. Thinking stands at the right of the model. | "match what we did for Agents, where we have tabs with pages instead of fieldsets" |
| 2 | **Folding hides the pages alone.** The server, the model, Thinking, the message and the attachments stay. | "fold hides the pages, not the server/model and "thinking" .. Not the image selection either." |
| 3 | **A new chat starts open, Send folds it, a reopened chat starts folded.** Only the person opens it again, except for a wrong setting. The fold is not kept after the tab closes. | "use recommendation" |
| 4 | **A handle to drag while open,** starting at a third of the height. | "Yes, and starting at 1/3 the height is good." |
| 5 | **Use Knowledge has a page of its own.** | "Yes move "Use Knowledge" to its own page." |
| 6 | **Output is a group on Chat Settings,** and system instructions stay there, at the top, with Output next. | "Chat settings, correct." |
| 7 | **Compact… and Discard Draft go into More Actions.** The line on a nearly full context stays by the message and gains a **Compact…** button. | "Yes" |
| 8 | **A nearly full context is said in that line** as a message is sent; the panel does not spring open. | "Yes." |
| 9 | **Responses and comparisons change with chats.** A comparison's fold button and menu stand in a row of their own above the message. | "Comparison, go with recommendation." |
| 10 | **Web search by the host is on by default for agents.** | "Change to on by default." |
| 11 | **Let the host search the web and Fetch Web Page are on by default in chats.** | "turn on tools "Let the host search the web" and "Fetch Web Page" by default" |
| 12 | **One yes to the host's search covers the rest of that chat,** on the same host. A no covers it too, until the search is switched off and on. Fetch Web Page still asks for each page. | "1. Yes." |
| 13 | **An agent's run whose question about the search nobody answers goes on without it.** It is still asked once a run. | "2. Yes." |
| 14 | **A recipe that names no tools does not get the search.** One that names `web_search` has it as today. | "3. Yes" |
| 15 | **An agent's thinking level is chosen in its tab,** as a chat's is, for every model that thinks, one that cannot be switched off among them. | "let's add the thinking level selection on Agents" |
| 16 | **An agent thinks by default,** at **Model default**. Off is a choice, where the model has it. | "It should be on by default, using the "Model default" by default." |
| 17 | **The orchestrator may choose a sub-agent's thinking level,** beside its model, as it starts it. | "make that wp-381 with your recommendations" |
| 18 | **Where it names no level,** a sub-agent on the orchestrator's model has the orchestrator's level, and one on another model has **Model default**. | The same |
| 19 | **It may choose a higher level than the person chose for the agent.** The cost budget, the allowed models and the asking for paid hosts hold as they do. | The same |
| 20 | **The level is set as the sub-agent starts.** `send_input` does not change it. | The same |
| 21 | **An agent's Folders page lists the notes of the folders chosen,** in a section under them, to be managed there. *Decided on 2026-12-27, as 22 to 27.* | "Have memories for the selected folders in an Agent be listed and manageable from the Folders tab, in a section under the folder selection area." |
| 22 | **An agent reads its further folders' notes too:** the working folder's first, then theirs, then those for everywhere, in the same 4 KiB. It saves to the working folder or everywhere alone. This changes step 17's rule that a folder's notes reach no run in another folder. | "All as recommended" |
| 23 | **Notes for everywhere are listed too,** last, closed to begin with. | The same |
| 24 | **All that Preferences offers for a note is there,** but the search: Add Note, Edit…, Forget…, Open Session, Forget All…, and Open Memory. | The same |
| 25 | **The five newest of each folder, then Show All.** | The same |
| 26 | **With memory off the notes are still listed,** under a line that says they are not sent. | The same |
| 27 | **Notes can be changed while a run is under way,** with a line that the change reaches the next run. WP-382 is built after WP-378. | The same |

## Proposed by the lead and not asked

Each stands unless the user says otherwise.

| | Matter | Proposed |
| --- | --- | --- |
| A | Thinking in a chat | Stays a list (Model default, Off, On, Low to Max). A switch would lose the levels |
| B | The order of the pages | Knowledge, Tools, Chat Settings, Context Estimate. A new chat opens at Tools |
| C | A page's title | Tools says how many are on, as an agent's does, and Knowledge that it is on |
| D | "Retrieving sources…" | Said in a line by the message, so that it is seen while folded |
| E | A model reported to take no tools | Fetch Web Page on **by default** is not sent to it, so that a small local model's chat does not fail. Switched on by hand, it is sent as today |
| F | Saved chats and drafts | Keep the tools they have, none among them |
| G | A draft made by **Open as Chat** from an agent's call | Has the tools it has today, none |
| H | An agent's session or saved agent that names no tools | Follows the default, so it gains the search. **Small Model** names its own and does not |
| I | `tureen run` | Has the agents' default, so it gains the search, with point 13 where nobody can answer |
| J | `tureen chat` and quick ask | As they are |
| K | A session, draft or saved agent that says nothing of thinking | Follows the new default, so it thinks where it did not. One that says off stays off, and one that says on stays as it is |
| L | **Small Model** | Keeps thinking on, as measured for it |
| M | Recipes, and recipes a sub-agent runs | Keep thinking off, as the pages say. A recipe has no field for it |
| N | A model chosen that lacks the level | Back to **Model default**, said in words, as Speed and Reply Detail do |
| O | A sub-agent's level where the call names none | Settled: [point 18](#decided-on-2026-12-26) |
| P | `tureen run` | The new default. No option for a level; a saved agent gives one |
| Q | A level the sub-agent's model does not take | The call is refused in words that list the levels it takes, before anything is asked of the person |
| R | A level named with a recipe | Refused in words, as a role, a model and tools are: the recipe's run has thinking off |
| S | A model whose details are not known | A level cannot be checked: the call is refused with words that say to leave it out |
| T | A further folder's note, changed or forgotten by the agent | Refused, in words that say whose note it is. The person does it on the page |
| U | The section's title | **Memory**, as the page in Preferences |
| V | A chosen folder inside a granted one | Its notes are the grant's, so the heading is the grant's path, and two folders under one grant share a group |
| W | A recipe's tab | No section: a recipe has no memory |

## The packages

| Package | What | Size |
| --- | --- | --- |
| [WP-380](#wp-380-thinking-levels-for-agents) | Thinking levels for agents | M |
| [WP-381](#wp-381-a-sub-agents-thinking-level) | A sub-agent's thinking level, chosen by the orchestrator | S to M |
| [WP-378](#wp-378-the-chats-composer-in-pages) | The chat's composer in pages | L |
| [WP-379](#wp-379-the-web-on-by-default) | The web on by default | M |
| [WP-382](#wp-382-an-agents-memory-on-its-folders-page) | An agent's memory on its Folders page | M |
| | **[Stop and look](#stop-and-look)** | |

**Order:** as the table has it. WP-380 is first: it needs neither of the others, and today an agent on a model that always thinks has no control over it. WP-381 is straight after it, on the levels it brings. WP-378 is before WP-379, whose switches stand on its Tools page. WP-382 is last, since WP-378 changes the agent tab's file too.

**Safety, for every package.** [Step 10's rules](step-10.md#the-packages), whole: never Tureen's real data folder, database or keyring; a scripted server; tests as [How the tests are run](README.md#how-the-tests-are-run-since-2026-12-24) has it and no more, the whole suite in CI; a new or changed string is translated in all 14 catalogues.

### WP-378. The chat's composer in pages

- **What it builds,** from the top:
  - **The model's row:** Toggle Bottom Panel, Server, Model, Thinking, then Speed and Reply Detail where the model has them, its prices and context, and **More Actions**. It wraps in a narrow window.
  - **The message** with Send, the attach buttons and what is attached; by it the lines on the context, the sources and an edit.
  - **The pages** under a switcher, each scrolling alone: **Knowledge**, **Tools**, **Chat Settings**, **Context Estimate**.
- **Knowledge:** Use Knowledge, Choose sources…, the collections' state, the search query override.
- **Tools:** a search, Tureen's tools and the outside servers', the host's web search, Manual Tools.
- **Chat Settings:** System Instructions, Output, then the other groups of today's dialog. A wrong value at Send opens the panel at this page, with the field in focus.
- **Context Estimate:** today's words and Count Exactly, measured only while the page is shown.
- **For a response:** Chat Settings and Context Estimate. **For a comparison:** Knowledge and Chat Settings, its targets where they are.
- **How:** `RunSplit`, the pages and the fold go from `agent_view.py` to a module both use, and are not copied. `OptionsPanel` gives its parts to be placed, and keeps the dialog for a model-to-model conversation.
- **The main risk, tried first:** folded, the message must still grow as it is typed and show what is attached, where the agent's split gives a folded editor its least height alone.
- **What it must keep:** what is sent; what a draft and a session store, so no step of the schema; an agent's tab and a recipe's as they are; the focus, which goes to the fold's button when what held it is hidden.
- **Tests.** Those that use the old expanders, dialog and buttons: `test_chat_view`, `test_ui`, `test_usability`, `test_workspace`, `test_tools`, `test_model_capabilities`, `test_comparison_view`, `test_exact_count_window`, `test_speed_window`, `test_compact_tab`, `test_autocompact_tab`, `test_compact_undo_window`, `test_server_resources_window`, `i18n_probe`. For the code moved: `test_agent_pages` and the agent's fold tests. `test_i18n`. By name, never whole files.
- **The user's pages:** `chats.md`, and what `tool-calling.md`, `structured-output.md`, `hosts-and-providers.md`, `small-models.md` and `mcp-client.md` say of **Options**, **Chat Settings…** and **Context estimate**. `tureen-chat-settings.png` and the chat's other screenshots are the user's to retake.
- **Done when,** proposed: every control of today is reached by the keyboard and at the narrow width; an old draft and an old chat reopen with their settings; folding loses no text and no focus; an agent's tab behaves as before.

**As built, 2026-12-27 (`ba7f84f`),** after WP-379.

- **Shared with the agent's tab:** `src/widgets/run_split.py` holds `RunSplit`, its three figures and `page_scroller` (the body of the agent's `add_page`). `RunSplit(share=)` takes the place of `even` (an agent's a half, a chat's a third), and `opens` is the chat's alone: a folded editor has its natural height, so the message grows as it is typed (to 184 px) and what is attached shows, the conversation giving the height down to 160 px. With `opens` not given every branch is the old one.
- **`ChatEditor`** (`src/tab.py`, `tab.ui`) has the row, the message, the lines and the pages; a third mode, `comparison`. `OptionsPanel` hands out its parts and keeps the dialog for a model-to-model conversation alone.
- **The pages' titles:** "Knowledge" or "Knowledge: On"; "Tools: {on}/{total}", plain "Tools" until the list is read, the host's search counted where it is shown and Manual Tools as one; "Chat Settings"; "Context Estimate".
- **When it folds:** Send folds the pages each time a message is taken, also after the person opened them again, as an agent's Run does; Run Again, a send refused and one stopped do not.
- **Strings:** gained "Context Estimate" and "Knowledge: On"; lost "{0} Tool"/"{0} Tools", "Output:" and "Chat Settings…".
- **What is sent** was captured from the source before the change (`tests/composer_requests.json`) for a chat, a response and a comparison with one of each setting, and is the same.
- **The fresh review** (the diff and the plan, no tests run): nothing serious. One small fault mended by the lead: a reopened chat's Tools title was not set from its last turn's tools.
- **Seen as pictures by the lead** (`/var/tmp/tureen-step18/shots/`, made by `shots.py` from CI's layout tool on a scratch home): a new chat open at each page, folded, a reopened chat, a comparison, and the narrow width.

**For the user at the stop, from the build and the review:**

1. **A third is not reached at usual sizes.** The editor's least height (about 334 px) wins: in a 768 px high window a new chat's editor has about half.
2. **At 360 px wide the four titles are shortened** ("Kno…", "Tools…", "Chat…", "Cont…"), so the count of tools is not read there.
3. **Send folds at every message,** also after you opened the pages again (decision 3 as the builder and the reviewer read it). The other reading, that it folds a new chat once, is a small change.
4. **The output's kind** (JSON, JSON Schema) is no longer seen without opening Chat Settings; the old Options label said it. No place was invented for it.
5. **A chat's Tools page has a search,** which a chat had not; it does not cover **Let the host search the web** nor Manual Tools.
6. **Changed beside the layout:** after Send the keyboard's focus goes back to the message (before, it went nowhere while the entry was insensitive); Chat Settings are insensitive in the moment between Send and the engine having the run (before, only tools and output were); and **Advanced settings…** of a model-to-model conversation now opens its dialog, where by reading the source it opened nothing before.
7. **Small, left as they are:** an editor opened by the button to a height under its new least cannot be folded by a drag down until it is dragged up first; Count Exactly with a wrong value shows Chat Settings and writes its line on the page just left; a chat whose only turn was refused reopens folded; the line on what the host takes stands between Output and Generation Limits.
8. **Tests that prove less than their names:** the participant's wrong value (the dialog is opened, no wrong value given); `test_usability`'s height after a wrong value (no pump before the assertion); the "refused" send (a failed send, not a rejected task); `test_model_capabilities` no longer holds that a JSON output a model lacks is not counted.
9. **One agent test fails on this machine's 768 px display at `HEAD` too** (`test_a_session_s_tab_is_split_half_and_half_its_settings_scroll_run_in_view`): not of this package; CI passes it.
10. **Pictures to retake:** `tureen-screenshot.png`, `tureen-chat-narrow.png`, `tureen-chat-settings.png` (now a page), `tureen-history.png`, `tureen-history-expanded.png`, and a sliver in `tureen-history-narrow-ar.png`.
11. **Open, found by CI after the build: a refused turn's notice out of view.** Since this package, `test_compact_tab` times out now and then on CI (3 of 9 x86 runs, 1 of 3 ARM runs, one or two of its tests each time) where it presses **Compact and Try Again** on a turn its host refused as too long. CI's kept log shows the button visible and sensitive and its row in the conversation not mapped: the newest row is out of view, so the conversation did not keep its end in view. The lead suspects the conversation's height, which now changes around Send, against the rule by which it follows its end (`timeline.go_to_end`, `_resized`, `_scrolled_to`): not proved, and whether a person would meet it is not known. It cannot show on this machine: under Broadway these tests' conversation is never laid out. The tests were not made to scroll the row into view, which would hide it; `ChatCompactCase.click` (`61580c4`, `002f297`) says where the conversation stands at the next timeout (following, the adjustment, the rows bound and mapped, the sizes). To try by hand on X11 or Wayland: a chat of several long turns, then a message, and whether the reply's end is in view each time.

### WP-379. The web on by default

- **What it builds for agents:** `web_search` in the agents' default, never in a recipe's (point 14).
- **What it builds for chats:** a new chat with both switches on. They are the start's and not an edit of the person's: an untouched new chat is still no draft.
- **The answer that covers a chat** (point 12): a later turn finds what an earlier turn of the chat was answered for the same host. Another host asks anew, and so does the search switched off and on. Whether the log is enough to find it, or the session must keep it, is settled at the package's start.
- **The question nobody answers** (point 13): the permit of the host's search alone ends as a refusal and the run goes on. Every other question ends the run as today.
- **What it costs, for the user's pages:** the hosts charge about $10 to $14 per 1,000 searches; on OpenAI, offering the search adds about 4,400 tokens to every request to a model that reasons, searched or not ([hosts and providers](../../../documentation/hosts-and-providers.md#openai)). Asking stays as Network access says: nothing is searched without a yes, unless the person set otherwise.
- **To look at in the build:** an agent allowed to outside MCP clients that names no tools. The search is offered to no outside client's own calls; whether that agent has it, and so counts as changed and must be allowed again, is read at the start and told to the user.
- **What it must keep:** a host that cannot search is sent nothing of it and asks nothing; **Small Model** without it; an `approval.network` or a rule the person set.
- **Tests.** `test_host_search` (its "a second turn asks again" turns round), `test_openai_search`, `test_agent_session`, `test_new_agent`, `test_recipe_agent`, `test_small_model`, `test_chat_view`, `test_tools`. By name.
- **The user's pages:** `agents.md`, `chats.md` and `recipes.md`, which say the search is off to begin with.
- **Done when,** proposed: a new chat on a scripted host that searches asks once, at its first message, and not at its second; a no holds as long; a new chat on a local model without tools answers with nothing sent of either; an agent's run left unanswered ends with its answer; no recipe gains the search.

**As built, 2026-12-27 (`52fbc75`),** before WP-378, on the chat's Options expander as it stood.

- **Agents.** `presets.default_tools` has the host's search with `agents`, never without: a new session, a saved agent or session that names no tools, `tureen run` and an agent a client starts have it; a recipe's default never; Small Model names its own. `tools/list` with `preset` or `contextId` lists `web_search` where it is on (`ToolSet.mcp_tools(hosted=)`); the plain list does not.
- **Outside clients.** Nothing built: an agent allowed to them that names no tools stands widened by `web_search` and waits for **Allow Again** once. A test holds it and `mcp-server.md` says it.
- **A new chat** (`options_panel.START_TOOLS`, `start_tools`, `started`): the search and `fetch_url` on, no draft made of it. While untouched, neither is sent to a model reported to take no tools; where the host does not say, they are sent.
- **One answer a chat.** A turn that would ask reads the turn before (`RunDatabase.turn_before`, `Executor.permit_answer`, `ChatKind._answered_before`): the same host and a person's yes or no, its own or one it went by. It then writes its own permit answered the same way (`answer`, and `goneBy`, that turn's run) and its card says "Allowed earlier in this chat, so it was not asked again." or "Not allowed earlier in this chat, so it was not asked again. Switch the search off and on to be asked." The question's words say "in this chat?". Asked anew: the first turn, another host, the search off the turn before, a turn stopped or unanswered, one the policy let through or refused without asking, and where the person switched the search on by hand since (the chat's request member `askSearch`, the panel's `search_switched`).
- **Nobody answers** (`Settled.permit`): the permit is refused as `unanswered`, the round counts as answered and the run or turn goes on without the search; every other unanswered question ends the run as before. `tureen run` with no terminal: refused by the policy (`nobody`), status 0; with `--ask-window` and no answer: `unanswered`, status 0.
- **Also:** a draft now keeps the search's switch, which it lost before; `tureen run --tools` takes `web_search` by name.
- **Found, for the user at the stop:**
  1. `tureen run --tools all` has `web_search` with `--folder` and not without: `all` is the list the command reads, and only the default's list, read with a folder, names it (as it is with the plan and the tools of sub-agents). The page says so.
  2. An old session or client preset of the Conductor that names no tools gains the search too.
  3. **Save Task as Recipe…** leaves `web_search` out while the tab's tools are the untouched default; else every recipe saved from a new tab would name it, and `tureen recipe run` would refuse it as switched off. With the tools chosen by hand it is saved as switched.
  4. A recipe that names no tools, run as a sub-agent, has its parent's tools without the search (decision 14), also where the person had switched the search on for the parent.
  5. Not tested: the import dialog's and `tureen recipe`'s leaving the search out of a recipe's default (two lines each, read by the lead).
  6. **Found by CI:** a recipe saved by **Save Task as Recipe…** from a tab whose tools were chosen by hand names `web_search`, since the search was on there; opened to run, its tab has the search off and says the tool is missing until it is switched on. This is a recipe's rule for any tool it names (decision 14, "as today"), but most recipes saved from now on will meet it.

**Checked on a real host by the lead, 2026-12-27** (`run-sub18.sh N web openai gpt-5.4-nano`, an export of `52fbc75`): all ten points passed.

- **An agent's default run, answered yes:** asked once, "Allow OpenAI to search the web as the model answers, in this run?"; its request then offered the host's search beside its functions.
- **The same, answered no:** asked once, the run went on and answered, and no request offered the search.
- **A new chat,** with what it starts with: the first message asked once, in the words "in this chat?", and the host searched once; the second message asked nothing, its permit written as gone by the first's answer, and the host searched once more.
- **On a scripted host that cannot search** nothing was asked and nothing of the search sent.
- **Cost:** two searches and some 40,000 tokens on `gpt-5.4-nano`, a few cents.

### WP-380. Thinking levels for agents

- **What it builds:** in the agent's row, right of the model, the chat's **Thinking** list in place of the switch: **Model default**, then those of Off, On, Low, Medium, High and Max the model offers (`providers.thinking_values`). Shown for every model that offers more than its default; not shown while the model's details are not known, as today.
- **The default** is **Model default** (point 16), in the tab, in `fill` and so for `tureen run`.
- **Kept** in the draft, the session's settings and a saved agent, whose check, export, import, `tureen agents show` and dialog take a level beside true and false. An agent file of today reads as before.
- **To settle at the start:** how a tab says "Model default" where it was chosen over something kept, since "nothing said" now means the same; and whether the format of a saved agent needs a new number for an older Tureen to refuse a level in words.
- **For a sub-agent:** the agent's level on the same model, and Model default on another (point 18), held by a test. Choosing one is WP-381's.
- **What it must keep:** a recipe's run and a summary with thinking off; **Small Model**; the record of a run, which says what it was sent.
- **What it costs, for the user's pages:** thinking takes time and tokens the host charges for, and more agents will think than before. A run may more often meet the limit on a reply that only reasons.
- **Tests.** `test_agent_loop`, `test_agent_view`, `test_agent_pages`, `test_saved_agent`, `test_saved_agents_view`, `test_agent_subagents`, `test_cli_agent`, `test_cli_agents`, `test_mcp_agent_runs`, `test_agent_allowance`, `test_small_model`, `test_recipe_run`, `test_speed_window`, `test_i18n`. By name.
- **The user's pages:** `agents.md`, `command-line.md`, and what `small-models.md` says of thinking.
- **Done when,** proposed: a tab on a scripted `gpt-6.2-sol` offers Model default, Low, Medium, High and Max, and High reaches the host in the run's every request; a new tab sends no level; Off is sent where chosen and offered; a level is there after a restart and in a saved agent; an agent saved with true or false runs as before.

**As built, 2026-12-26 (`f70b479`).** Settled by the lead at the start, and built so:

- **The values.** An agent's `thinking`, wherever it is kept or sent, is `false`, `true`, `low`, `medium`, `high`, `max`, or the word `default` for Model default (`records.MODEL_DEFAULT`, `is_thinking`, `chosen_thinking`); absent means nothing was said, which is Model default too. `THINKING` moved to `src/records.py`.
- **Model default chosen over something kept.** The tab keeps nothing for it: the draft, the session's `request` and a saved agent's fields then say nothing of thinking. The run's request from the tab says `default` by name, so a run never takes a level the session's settings still hold while the tab's write of them is on its way. Where the list is not shown, the request says nothing, as before.
- **A saved agent's format stays 1.** No released Tureen reads saved agents, and a build from before refuses a level in words by its own check. The check's words: "{field}: must be true, false, default, low, medium, high or max."
- **The list is the composer's own** (`ChatInput.keep_thinking`, `thinking`), no second widget; the switch and `agent_view.thinks` are gone. A recipe's tab shows nothing of thinking, as before: its row is not shown.
- **A model that lacks what is kept** (default N): back to Model default with a toast, "This model does not offer High for Thinking. Thinking is Model default again.", told with the speed's and Reply Detail's where more than one goes back.
- **With it, not asked:** `ChatInput.await_model`: while an agent's tab still reads its session's runs or the role orchestrator's binding, no choice goes back for a model that only stands in. It mends the same loss for the speed and Reply Detail.
- **A sub-agent** (`subagents.Agents._record`): on the run's own model (its request's target, else the role orchestrator's as resolved) the run's `thinking`; on another, `default`. A recipe's sub-agent false.
- **Found, for the user at the stop:**
  1. **Small Model chosen while a model that has no On is selected** (one that takes levels alone, or does not think) says "This model does not offer On for Thinking…" and its thinking is then at Model default: a model chosen afterwards that has On is not switched on, where the switch of before kept it. It follows default N; the speed does the same. Choosing the model first, then Small Model, keeps On.
  2. **A sub-agent started while the run plans on a planner's model** runs on that model and has Model default, since the level is the orchestrator's model's.
  3. **Sessions and saved agents that say nothing of thinking now think at the model's default** (default K): a line for the release text.
  4. The engine's check of a request takes any text for `thinking`, as a chat's does; a word that is no level is sent as the model's default.

### WP-381. A sub-agent's thinking level

- **What it builds:** an argument `thinking` of `spawn_agent`: `default`, `off`, `on`, `low`, `medium`, `high` or `max`, checked against what the model of the call takes (`providers.thinking_values`), a near name settled first.
- **`list_models`** says of each chat model that thinks which of them it takes, in few bytes, since the list is held to what fits.
- **What the person sees:** the sub-agent's heading in the timeline and in the Activity window names its model and its level; the card, where starting it asks, says the level too.
- **The default instructions** (`agent.system_prompt`) say when to choose: a cheaper model or less thinking for a simple search, more for hard reasoning, and neither where nothing speaks for it. A session or saved agent with instructions of its own keeps its words.
- **What it must keep:** a call without the argument, but for point 18; a sub-agent carried on after a question or a restart, or given more by `send_input`, at the level it began with; a recipe's sub-agent with thinking off; the definition short, since every run with sub-agents pays for it.
- **To measure by the lead:** what the argument, the list and the words add in tokens to a run; and whether a small and a hosted model choose sensibly, on the cheapest models.
- **Tests.** `test_agent_subagents`, `test_subagent_views`, `test_named_model`, `test_tureen_tools`, `test_recipe_agent`, `test_small_model`, `test_agent_loop`, `test_i18n`. By name.
- **The user's pages:** [Sub-agents](../../../documentation/agents.md#sub-agents) in `agents.md`, which says too, more plainly than today, that the orchestrator chooses the model.
- **Done when,** proposed: a scripted orchestrator starts two sub-agents on two models at two levels, and each level reaches its host in every request; a level the model lacks is refused with those it takes, and nothing is asked; with none named, the same model has the agent's level and another its default; the timeline says each one's model and level.

**As built, 2026-12-27 (`ce97274`).**

- **The argument:** `thinking`, an enum of the seven words, its description 149 bytes: "With task: how much it thinks, one its model takes, as list_models says. By default as much as you on your model, and the model's default on another." The tool's own description is unchanged.
- **The refusals,** words a model reads: "{who} does not take thinking {name}. It takes {takes}." (as "two on OpenRouter (you named TW) does not take thinking high. It takes default, off and on."); "What thinking {who} takes is not known, so {name} cannot be checked: leave thinking out."; "thinking is not given with a recipe: its run has thinking off." (any value, `default` too).
- **The model's details** are had before the check as the loop has a run's model's (`AgentKind.details_of`: the catalogue's, else asked of the host), outside the lock the run's agents share.
- **Kept** as the member `thinking` of the sub-agent's record on its start, read by every later stretch.
- **`list_models`:** 24 bytes more for a model that takes Off and On, 41 for four levels, 52 for all six; none for a model with its default alone, one whose details are not held, and (the lead's mend) one whose details say nothing of thinking, for which a chat's list offers every level and a spawn's check takes any.
- **What it costs a run:** `spawn_agent`'s definition 2,511 to 2,777 bytes (+266, about 67 tokens); the default instructions 704 to 938 bytes (+234, about 58 tokens), sent to every run on the default instructions, one with no sub-agents too.
- **The heading:** "links · gpt-6-luna · Thinking: Low", with a recipe "b · Summarise · two · Thinking: Off", a record from before "c · two". The card and the terminal's question gain "Thinking: High" after the model's line. No new string.
- **Not changed:** the trace of `tureen run` and `tureen history show` name a sub-agent by its name alone.
- **Found, for the user at the stop:** a sub-agent that has the run's level by decision 18 keeps it as recorded where its model does not take it (it is then sent the default), so its heading may name a level the model was not sent.

**Measured by the lead, 2026-12-27** (harness `/var/tmp/tureen-step18/real/run-sub18.sh`, `check_sub18.py`; the source an export of `2dc0342`, scratch stores, no display).

- **What it adds to a run.** The default agent's first request with no folder, before (`f70b479`) and after: the tools 23,437 to 23,703 bytes (+266, about 67 tokens, all of it `spawn_agent`, 2,511 to 2,777); the system prompt 3,799 to 4,033 bytes (+234, about 59 tokens). About 125 tokens more in every request of a run on the default instructions, whether it starts a sub-agent or not. `list_models` adds 24 to 52 bytes a model that says its levels, only where it is called.
- **On a scripted host,** through the real provider path: `thinking` `off` was sent as `reasoning_effort: none`, `high` as `high`, `default` as nothing; the three records kept `False`, `high` and `default`.
- **OpenAI, `gpt-5.4-nano`, said nothing of a choice:** it loaded the skill on sub-agents, started both sub-agents on its own model and named no thinking; both kept `default`. Both answers right (Canberra; seven crossings).
- **OpenAI, `gpt-5.4-nano`, told to look at the list and choose:** it called `list_models`, then started the easy question on `gpt-4o-mini` with `thinking: low`, which was refused ("gpt-4o-mini on OpenAI does not take thinking low. It takes default."), started it again with `default`, and the hard question on `gpt-5.4-mini` with `medium`. The requests sent: the easy sub-agent's says nothing of reasoning, the hard one's `"effort": "medium"`. Two sub-agents on two models at the two levels named, the package's test, on a real host. It was asked before each start (a paid host), the question naming the model. A sensible choice, and the refusal's words were enough to mend the call at once.
- **In the first try on OpenAI** the same model named the role `writer`, which has no model, and the run asked which model to use: a model does name roles for a sub-agent, as it may.
- **LM Studio, `google/gemma-4-e2b` (16,384 tokens of context), said nothing:** both sub-agents started on its own model with no thinking named, both answers right.
- **LM Studio, `google/gemma-4-e2b`, told to choose:** it called `list_models`, then failed nine calls in a row: a model's name given as a tool, a model's name given as its host, the task left out; no sub-agent started. It then answered both questions itself, rightly, and **did not say that no sub-agent had answered**. A model of this size does not manage the choice; left alone it leaves both out, which is what the instructions ask.
- **Cost:** about 110,000 tokens of input on `gpt-5.4-nano` and one request each on two other small models, a few cents, far under the dollar; nothing on the other services.

### WP-382. An agent's memory on its Folders page

Added on 2026-12-27 (decisions 21 to 27). Two parts in one commit: what a run reads, then the page.

**What a run reads** (`src/tools/memory.py`, `src/agent/notes.py`)

- **Further folders' notes too:** `readable` gives the working folder's notes, then each further folder's in the order chosen, then those for everywhere, the newest first in each. `BYTES`, 4 KiB in all, stays, and so does the count of those not shown.
- **Whose they are:** a further folder is found as the working one is, by the deepest granted folder that holds it (`folder_of`), a folder granted for one run alone among them. Two chosen folders under one grant give its notes once.
- **The part of the prompt** has a heading for each further folder, with its path on one line. The log's event keeps which folder each note is of; one from before, with `here` alone, reads as it did.
- **`recall`** finds them and names the folder of each.
- **`remember` and `forget`** act on the working folder and everywhere alone, as today. A change or a forgetting of a further folder's note is refused in words that say whose note it is (proposal T).
- **A sub-agent** reads what its own folders give, by the same rule.

**The section Memory** on the agent tab's Folders page, under the further folders

- **The groups:** the working folder's, each further folder's, then **Everywhere**, closed to begin with. Each is headed by the granted folder's path and its count. With no folder chosen, **Everywhere** alone.
- **A group shows its five newest notes,** then **Show All**.
- **A note's row** is the Memory page's: its words, who wrote it and when, **Open Session**, **Edit…**, **Forget…**. A group has **Forget All…**; the section has **Add Note**, whose **Belongs To** starts at the working folder's grant, and **Open Memory**.
- **One set of rows and dialogs for both places:** taken out of `MemoryNotes` (`src/widgets/memory_page.py`), not written again. The calls are those there are (`notes/list`, `add`, `change`, `forget`, `forgetAll`); no new call and no step of the schema is expected.
- **Memory off,** for this agent or in Preferences: the notes are listed and can be changed, under a line that says they are not sent and where to switch it on.
- **While a run is under way** the folders are locked and the notes are not; a line says that a change reaches the next run.
- **Read again** at each notice of the notes and of the granted folders, as the folders chosen change, and as the page is shown; not while it is hidden.

**What it must keep**

- The notes of a folder neither chosen nor holding a chosen one reach no run, and are not on the page.
- A run with no further folder is sent what it is sent today, byte for byte.
- A recipe's run, a chat and an agent an outside client starts have no notes; a recipe's tab has no section.
- A note changed meanwhile is not overwritten, and Forget All… leaves what came since.
- The Memory page of Preferences behaves as before.
- **Read n notes** at a run's head shows the further folders' notes, each under its folder.

**To look at in the build:** `agent_view.py` as WP-378 leaves it; the page's height with many folders at the narrow width; in the Flatpak, the section above **Workspace Files**, and a folder shown by its real path.

**Tests.** `test_memory`, `test_memory_calls`, `test_memory_page`, `test_memory_window`, `test_agent_folders`, `test_agent_folders_page`, `test_i18n`. By name.

**The user's pages:** [Memory](../../../documentation/agents.md#memory) in `agents.md`, which says today that a folder's notes reach no run in another folder, and that an agent has only the notes of its own.

**Done when,** proposed: a note of a further folder is in the next run's first request and in none once the folder is taken away; one corrected on the Folders page is sent as corrected, and Preferences shows it so; a further folder's note is refused to `remember` and `forget`; with memory off the notes are listed and none is sent.

**As built, 2026-12-27 (`ec4134a`),** after WP-378.

- **What a run reads:** `memory.folders_of` (the working folder's grant, then each further folder's, each once) and `readable(notes, folders)`. The part of the prompt heads a further folder's notes `For the folder {path}:`, between `For this folder:` and `For every folder:`. A path too long for the 4 KiB stops the taking there, as a note does.
- **The log's event:** a further folder's note has `here` false and `folder`, the granted folder's real path; an event from before reads as it did (`run_words.notes_by_place`).
- **`recall`** marks such a note `"scope": "other_folder"` with `folder`. **`remember`** with its number and **`forget`** are refused before anything is asked: `Note #{id} belongs to {path}, a further folder of this run: you can read it, and only the user can change or forget it.` The three tools' definitions did not change.
- **Shared rows:** `src/widgets/note_rows.py` holds `NoteList`, `NoteDialog` (with a starting place), `ask_forget`, `CHARACTERS`; `memory_page.py` keeps `MemoryNotes` alone. A note's buttons are now in a box that wraps, in Preferences too.
- **The section:** `src/widgets/folder_notes.py` (`FolderNotes`, `FIRST` five), put by `FolderPicker.add_section` above the workspace's files. A chosen folder that is no longer granted has a group only where notes of that very path exist, and says they are sent to no agent. The line on a run under way is hidden while a memory-off line shows.
- **Strings:** six added, none changed or removed.
- **Not as the brief said:** Preferences' Memory page has no count at a group's heading and was left so; only the section counts. `tureen history show` does not say "Read n notes", so nothing changed there.
- **`tests/run_core.py`** gained `test_memory_folders` (headless), which CI's core job runs without GTK.

**Checked on a real host by the lead, 2026-12-27** (`real/run-sub18.sh N notes`, OpenAI `gpt-5.4-nano`, three runs, under a cent; the scratch home under a path that names nothing, since a folder's path is sent):

- A person's note for a further folder was in the run's first request under `For the folder …/harbour:`, the log's event held it with its folder, and the model answered from it. A note of a granted folder that was not chosen was in no request.
- Told to forget that note, the model called `forget` once, was refused in the words above with nothing asked, and said so; the note stayed.
- With the further folder taken away the log held no notes and no request held either.
- 10 of 11 checks passed. The one that failed was the check's own: it counted WP-379's question about the web search as a question of the notes. On the scripted host all 11 passed.

**For the user at the stop:**

1. **Further folders with no working folder.** The tab then sends no folders, so those notes reach no run, yet the section lists them. The user's page says so; a line in the section could.
2. **A long working folder widens the whole tab: there before, seen now.** The section itself asks for 212 px. The picker's first row, the working folder's dropdown with its buttons, asks for 908 px with a path of 51 characters chosen (the dropdown alone 614 px), so the window asks for 1,152 px: at 1,024 px wide its right edge is cut, and at 360 px the sidebar does not fold away. WP-382 changed four lines of `agent_folders.py` (`add_section`) and none of that row; it was not mended in this step. Pictures by the lead of the section: `/var/tmp/tureen-step18/shots/11` to `14-folders-page-*.png` (`shots382.py`).
3. **Rows that wrap** are on Preferences' Memory page too now, since both places share them.
4. **Step 11's rule and decision 23 disagree, and the lead went by the newer.** Step 11's done test says that no page of the agent's tab has a group to open, and `test_agent_pages` held it; decision 23 has **Everywhere** closed to begin with, which is a group that opens. CI found it (the builder had read that test and missed it). The test now lets the notes' groups alone fold (`06a35e6`), and still refuses any other expander and every scroller inside a page. If the old rule is to stand, the other way is groups that do not fold, with **Everywhere** shown by a button.

## Stop and look

The user's, after the last package. It holds at least:

1. A chat at the usual width and at the narrow one: the row, the pages, the fold, the handle, and whether a third is the right height.
2. Send folding a new chat, and a reopened chat starting folded.
3. Knowledge a page away, and whether it is plain that it is on.
4. A response and a comparison.
5. A new chat on a paid host: the one question, then the messages after it.
6. An agent on a model that always thinks, at two levels: the time, the cost and the work.
7. A task that wants several sub-agents: which models and levels the orchestrator chooses, and whether they are worth it.
8. The Folders page with notes in two folders: whether it is plain which notes the agent is sent, and whether the section crowds the page.

## Left out of this step

| | Matter | Why |
| --- | --- | --- |
| 1 | The fold and the page remembered between tabs or starts | An agent's are not either |
| 2 | Model-to-model conversations in pages | They have an editor of their own, two models each with settings |
| 3 | A default for a chat's tools chosen in Preferences | Not asked |
| 4 | A sub-agent's level changed while it works | Point 20. The orchestrator starts another |
| 5 | A most for the levels an orchestrator may choose | Point 19 |

## Related

- [Development plan](README.md), [step 11](step-11.md) (the agent tab's pages and fold), [step 10](step-10.md) (the host's web search), [step 17](step-17.md), [agent brief](agent-brief.md), [lead prompt](lead-prompt.md).
- [Chats](../../../documentation/chats.md), [Agents](../../../documentation/agents.md), [Recipes](../../../documentation/recipes.md).
