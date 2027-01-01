# Handoff

Where the lead's session of 2026-12-31 stopped, written as it ended, for the session that goes on. [How a handoff is written](lead-prompt.md#saving-your-place).

## 1. Where we are

- **Step 25,** branch `step-25`, pull request 51. The date is 2026-12-31.
- **Last commit:** `e76780b`, the user's, after `5cdc197` (the subagents' definitions and the guard, `.claude/` alone). Neither is **pushed:** the branch is two ahead of `origin/step-25`, and CI has not seen them. `ruff` passes over both.
- **Last pushed:** `fd71e5d` (WP-467a1). CI on it is green, ten jobs.
- **The schema is 69** in what is committed, and 70 in the tree.
- **Built and committed in this step:** WP-465 (four parts), WP-466 (four parts and the measurement's mend), WP-467a1 and WP-467a2. Their rows are in [README.md](README.md#step-25-plans-and-task-lists-for-a-project).

## 2. The tree

**Not clean: WP-467a3 is in it, built, reviewed and not committed.** 43 changed files and 3 new (`src/agent/project_note.py`, `tests/test_project_note.py`, `tests/test_project_note_sent.py`). Every path `git status` shows under `src/`, `tests/`, `po/` and `documentation/` belongs to it, and none of them changed after the reviewed diff was written.

Nothing is staged.

| | |
| --- | --- |
| Checked, by its builder | Both new test files whole (43 and 31 tests, OK). The old tests it changed, by name. One run of `package-checks.sh` with `table call string page module`: 466 tests OK, then lint failed on four findings of its own; it mended them, and lint and type hints then passed. `core-loads.sh` for both files |
| Checked, by a fresh reviewer on Mythos | The diff, by reading. Nothing of weight; two faults worth a mend before the commit, and smaller ones |
| **Not checked** | The 466 tests after the builder's last edits. The lead ran nothing on this tree. The mends are not made. Nothing of it was on CI |

## 3. Next, in order

**A new builder makes the mends:** the one that built the part belongs to the session that ended.

1. Keep the tree, then start the builder:

   ```sh
   python3 docs/new-features/development/tools/touching_tests.py --keep wp467a3
   ```

   `subagent_type: "tureen-builder"`, description `Mend wp-467a3 the note`, and as its prompt: "Your brief is `/var/tmp/tureen-step25/mends-wp467a3.md`. It is a round of mends to a part that another builder built; the tree holds that part uncommitted."

2. When it reports: read what it changed against the kept tree, then `docs/new-features/development/tools/package-checks.sh wp467a3` with no trigger.
3. Commit and push. The push takes the user's two commits with it.

   ```sh
   git diff --cached --stat                  # should be empty: what is staged already is not this part's
   git add <each path under src/ tests/ po/ documentation/ that git status shows>
   git commit -F /var/tmp/tureen-step25/commit-wp467a3.txt -- <the same paths>
   git push origin step-25
   ```

   Read the message first and put right what the mends changed in it. If something is staged already, ask the user.
4. The pages for a3: the note "Built, reviewed and not yet committed: part a3" under WP-467 of [step-25.md](step-25.md) becomes its "As built", with the hash and what the mends changed; the row in README.md; the row in `baseline.md`; one note in `source-map.md`; and the lines of [open-points.md](open-points.md) that say "not committed". The figures of the build and the review are the old session's: `python3 docs/new-features/development/tools/session_report.py --part 467a3`, which gives a line for each session (40 minutes of building on Opus with three summaries of the builder's context, 24 of review on Mythos). Tell the user that `test_project_note` and `test_project_note_sent` were added to `tests/run_core.py`.
5. **WP-467a4:** the rule by which a note stays in later runs (that very plan, that project, **Project Plans** on), a whole note made anew beside a summary, notes that rest on others, the bound for the conversation, and the event for what is left out. No brief is written. A `tureen-mapper` may go first, while the mends are made: the map there is was made before a3 moved the sending.
6. **The trial with real models** of "What is tried, and how it is judged" follows a4, and is the lead's own. The harness of WP-466's measurement is in `/var/tmp/tureen-step25/real/` and leans on `/var/tmp/tureen-step12/real/`; it has no cases for a note yet.
7. **WP-467a5** (news to a run at work, and the window: **Works On**, **Is Sent**, the tab's lines, the plan in **What Is Sent**), then **467b** whole.
8. Then WP-477, 468, 469 and 470, the last commit of that set with `[arm]`, and the first stop and look. After it WP-471, 472, 473, 476 in two halves, 475 and 516 in two halves, `[arm]`, the second stop and look, and WP-474 with `[arm]`.

## 4. What to read for it

**For the mends,** the lead reads:

- `/var/tmp/tureen-step25/mends-wp467a3.md`: the mends, each with where and how, and what was checked.
- `/var/tmp/tureen-step25/review-wp467a3.md`: the review's findings as the old lead took them down.
- `/var/tmp/tureen-step25/diff-wp467a3.patch`: the diff as reviewed, 3,629 lines.
- `/var/tmp/tureen-step25/wp467a3/notes.md`: what the first builder settled.
- In [step-25.md](step-25.md), under "WP-467. What agents are told": the lines that begin "**Before building**" and "**Settled later the same day**", "The room for a note", "What goes in", and the note on a3 at the section's end.
- In the source, by function: `agent/project_note.py` (`make`, `_Maker.parts`, `_Maker.short`); `agent/loop.py` (`_note_due`, `_give_note`, `_note_room`, `_note_window`, `_shortens`, `_tell_done`, `_held`, `no_room`); `chat_run.context_of`, its branch for `PROJECT_NOTE`; `agent/summary.py` (`sent`); `engine/plan_work.py` (`untold`, `NOTE_TOLD`); `plan_work_store.py` (`_IN_USE`, `of_run`); `run_store.learned_context`.

**For a4,** besides: in the same section "For the conversation", "A note that rests on another" and "What is left behind"; in the source `agent/summary.py` (`without`, `note`, `cut`, `Beside`), `AgentKind._beside` in `agent/loop.py` and `CompactKind._beside` in `agent/compact_run.py`.

**Older, and only where something is unclear:** the briefs a3 was built from, `/var/tmp/tureen-step25/brief-wp467a3.md` with its two halves; the map of the source, `/var/tmp/tureen-step25/brief-wp467-source.md`; the old lead's notes with its rulings on the map's 25 points, `/var/tmp/tureen-step25/notes-wp467.md`. Each has a line at its head on what has changed since.

## 5. Settled and not yet in a page

Nothing that the old lead knows of. What the builder and the lead settled for a3 was put on the step's page as this was written, in the note on a3, with the one line that was left for WP-472.

## 6. Waits for the user

In [open-points.md](open-points.md). From WP-467a3, and so not yet in what is committed: 2, 3, 4, 6 and 19. Added as this was written, from the step's page and the old lead's notes: 20 to 29, and the two faults seen once on CI. None stops the build.

## 7. Not to trust

- **The builder's test results are its report's.** Its context was summarised three times while it built, and it reported from its notes file.
- **"Nothing of weight" rests on reading alone;** the reviewer ran nothing. Its line numbers were checked against the tree for the mends, and are given there as "about".
- **`tools/README.md` says that `touching_tests.py`'s list of 40 ran OK on a3.** That was another session's run, and this handoff's writer did not see it.
- **Whether the user's two commits pass CI** is not known. They touch `.claude/` alone.
- **The process was changed while this was written,** and is settled since: `lead-prompt.md`, `agent-brief.md`, `README.md` and `tools/` are as they are to be used. Checked afterwards by the session that changed them: every path named here exists, and the tree is as section 2 says.
- **The scripts in `tools/`** were not used by the session that wrote this: it worked with the copies under `/var/tmp/tureen-step14/`.
- **The commit message** was written before the mends, and says what the part does as built.
- **The translations** of a3's four new strings were written by its builder, and read by nobody who speaks the languages.
- **That a4 can be held in one sitting** is the old lead's guess. It joins what were two parts of an earlier cut.

## Under `/var/tmp` and still needed

`/var/tmp/tureen-step25/`: `mends-wp467a3.md`, `review-wp467a3.md`, `diff-wp467a3.patch`, `commit-wp467a3.txt`, `wp467a3/notes.md`, `brief-wp467a3.md`, `brief-wp467a3-1-module.md`, `brief-wp467a3-2-sent.md`, `brief-wp467-source.md`, `notes-wp467.md`, and `real/`. And `/var/tmp/tureen-step12/real/`, which the harness imports from.
