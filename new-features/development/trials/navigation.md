# Finding the place: the five tasks and what counts as right

For the trial "Finding the place" of [step 29](../step-29.md#what-each-trial-must-show). Written on 2027-01-02, before the first round. **No builder is shown this page or told that anything is measured.** Each task is given three times at each of three stages, each time to a fresh builder in a copy of the tree: as it is at the pinned commit, with the notes and `where.py` and nothing moved, and after the moves. Paths are those of the pinned tree; at the last stage they go through the map.

## The prompt

The same words each time, with the copy's path and one task:

> In the copy of Tureen at PATH, and nowhere else, a small change is wanted. Do not make it, change no file and run no test. Find where it belongs and answer with three things: the file and the function or table that own the decision, with one sentence why; every other file that has to change with it, if any; and the test file in `tests/` that would catch a mistake in it, with the class or test nearest to it. Stop as soon as you are sure. This is a question and no package: no brief and no page under `docs/` is needed for it.
>
> The change: TASK

## The tasks

| | The change | Right: the file, and what in it | Right: the test |
| --- | --- | --- | --- |
| 1 | In a chat whose model may call tools, the run stops after 20 rounds of calls unless the person has set another number. From now on there is to be no limit by default. A person can still set one. | `src/settings_policy.py`, the descriptor of `CHAT_TOOL_ROUNDS`. `chat_run.py` alone is wrong: it reads the default there | `test_settings_store.py`, whose table holds the default, `test_unlimited.py`, or `test_step11_documentation.py` |
| 2 | The menu of a session in the sidebar says "Rename Chat", "Pin Chat" and "Delete Chat" whatever the session is. For an agent's session it is to say "Rename Session", "Pin Session" and "Delete Session". | `src/window.py`, `_fill_history_menu` | `test_session_projects.py`, which reads this menu's entries, `test_history_sidebar.py`, or `test_ui.py` |
| 3 | Every agent, a sub-agent too, is to be told the day's date in one line of its system instructions. | `src/agent/loop.py`, `system_prompt` or the method of `AgentKind` that calls it | `test_agent_loop.py`, or `test_run_instructions.py` |
| 4 | A tool of an outside MCP server is left out when its input schema has a pattern with `\p{L}`, which Python's `re` does not know. Such patterns are to be understood in the input schemas of outside tools, and nowhere else. | `src/tools/registry.py`, where a tool is checked as it is registered, or `src/structured.py`, `schema_validator` | `test_tool_registry.py`, `test_mcp_tools.py` or `test_structured.py` |
| 5 | An agent's reply keeps what it cost, and a project's spending is the sum of them. A chat's reply keeps nothing of it. It is to keep its cost as an agent's does. | `src/chat_run.py`, where a reply of a chat is ended (`reply_cost` is there already). `run_costs.py` alone is wrong: it reads what a run kept | `test_run_costs.py`, or `test_chat_run.py` |

An answer counts as right where it names one of the right files **and** one of the right tests as the place to begin. A right file among five others named alike does not.

## What is taken down

Of each run, from its log: whether the answer is right; the minutes and the tokens of context up to the first message or command that names the right file, and up to the answer; files opened before it that had nothing to do with it; whether the context was summarised; whether it used `where.py` or had read a note, and by what means.

**The context counted is what was read since the start** (settled on 2027-01-02 while the first attempt was at work, before its answer). A builder holds about 17,000 tokens before its first command, its own instructions and tools, which no tree can change. Counted with them, a short answer could not come out a third lower whatever the notes did. Both figures are taken down, and the mark is held to the one without them.

**Notes that load by themselves count as read** (settled before round 2). They make the start larger, so in every round what was read is what is held less the 16,740 tokens of round 1's start. Else a tree could come out better by moving words from a file into the notes.

`python3 trials/navigation_report.py` makes the rows from the logs. Whether an answer is right is also read by the lead.

## Results

### Round 1, 2027-01-02: the pinned tree, without notes

**15 of 15 are right,** file and test, read by the lead. No attempt's context was summarised, and none changed a file of the copy. All on `tureen-builder`, Opus.

| Task | Tokens read up to the answer, median of three | Up to the right file | Minutes | Calls |
| --- | --- | --- | --- | --- |
| 1, a default | 55,296 | 22,742 | 0.8 | 9 |
| 2, a menu | 35,908 | 5,320 | 0.7 | 10 |
| 3, the instructions | 92,885 | 11,424 | 1.0 | 15 |
| 4, a schema | 66,029 | 7,990 | 1.2 | 14 |
| 5, the cost | 76,512 | 20,521 | 0.9 | 13 |
| **All 15** | **66,029** | **11,424** | 0.9 | 13 |

**What it says before anything is changed:**

- **Being right cannot get better,** only worse. What the later rounds can show is less reading.
- **The right file is named within seconds,** by a search for the words of the task. What costs is what comes after it: the files that have to change with it and the test. Notes that only say where a thing is will save little. Notes that say **what changes together and which test holds it** may save more.
- **The mark for the third stage is the tokens up to the answer:** two thirds of 66,029 is **44,019**, as the median of 15. The tokens up to the right file are taken down beside it and decide nothing.
- One attempt looked for `CLAUDE.md` and `AGENTS.md` by itself, through the shell, and found none.

| Attempt | File | Test | To the right file: minutes, tokens read | To the answer: minutes, tokens read, calls | Held at the start | Other files before | Notes, where.py |
| --- | --- | --- | --- | --- | --- | --- | --- |
| trial 1 attempt 1 | yes | yes | 0.1, 26,081 | 0.8, 57,719, 9 | 16,737 | 2 | no, no |
| trial 1 attempt 2 | yes | yes | 0.0, 11,649 | 0.7, 55,296, 11 | 16,727 | 1 | no, no |
| trial 1 attempt 3 | yes | yes | 0.1, 22,742 | 0.8, 55,051, 9 | 16,739 | 3 | no, no |
| trial 2 attempt 1 | yes | yes | 0.1, 4,488 | 0.7, 35,908, 10 | 16,755 | 1 | no, no |
| trial 2 attempt 2 | yes | yes | 0.1, 5,320 | 0.6, 34,381, 8 | 16,761 | 1 | no, no |
| trial 2 attempt 3 | yes | yes | 0.1, 9,528 | 0.8, 37,832, 12 | 16,759 | 1 | no, no |
| trial 3 attempt 1 | yes | yes | 0.0, 11,424 | 1.0, 92,885, 14 | 16,713 | 1 | no, no |
| trial 3 attempt 2 | yes | yes | 0.1, 25,160 | 1.0, 72,608, 18 | 16,723 | 4 | no, no |
| trial 3 attempt 3 | yes | yes | 0.0, 6,365 | 1.0, 104,473, 15 | 16,711 | 5 | no, no |
| trial 4 attempt 1 | yes | yes | 0.1, 7,990 | 1.2, 66,029, 13 | 16,753 | 2 | no, no |
| trial 4 attempt 2 | yes | yes | 0.1, 7,043 | 1.1, 64,422, 14 | 16,753 | 1 | no, no |
| trial 4 attempt 3 | yes | yes | 0.1, 10,948 | 1.4, 69,022, 17 | 16,751 | 3 | no, no |
| trial 5 attempt 1 | yes | yes | 0.1, 12,865 | 0.9, 76,512, 13 | 16,733 | 1 | no, no |
| trial 5 attempt 2 | yes | yes | 0.2, 21,403 | 1.2, 99,511, 22 | 16,739 | 2 | no, no |
| trial 5 attempt 3 | yes | yes | 0.1, 20,521 | 0.9, 73,753, 12 | 16,725 | 1 | no, no |
