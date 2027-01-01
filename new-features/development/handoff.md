# Handoff

Where the lead's session of 2026-12-31 and 2027-01-01 stopped, written as it ended, for the session that goes on. [How a handoff is written](lead-prompt.md#saving-your-place).

## 1. Where we are

- **Step 25,** branch `step-25`, pull request 51. The date is 2027-01-01.
- **Last commit:** `fb0393b`, pushed. It mends one test and nothing else. Before it `9d58ec5`, WP-468a.
- **CI:** green on `5dc3616` (all of WP-477a). On `e0c0ca4` (WP-477b) nine jobs green and one red, for the test `fb0393b` mends. **Green on `9d58ec5` (WP-468a) and on the last commit, `fb0393b`,** all ten jobs each. Nothing is being run.
- **The schema is 71.**
- **Built in this step:** WP-465, 466, 467, 477 and 468a. Their rows are in [README.md](README.md#step-25-plans-and-task-lists-for-a-project).

## 2. The tree

**Clean.** Nothing is staged, and no builder or reviewer is at work. In `docs/`, which the user commits, the pages are written up to WP-468a and not committed; `step-26.md`, `step-29.md` and `package-proposals.md` have changes there that are not this session's.

## 3. Next, in order

1. **WP-468b,** whose brief is ready and was checked against 468a as built: `/var/tmp/tureen-step25/brief-wp468b.md`. Start `tureen-builder`, description `Build wp-468b agents draw diagrams`, with the prompt: "Build WP-468b by the brief `/var/tmp/tureen-step25/brief-wp468b.md`. 468a is committed (`9d58ec5`), and the tree is clean at `fb0393b`. Your display is 72. Your scratch is `/var/tmp/tureen-work/wp468b/`, with your notes in `notes.md` there. The disk has about 4 GB free: copy nothing large. Each headless test file you edit is run whole, once, at the end. Where a test fails in `package-checks.sh`, mend it and run it with `--again wp468b`. A window test that is new or changed is also run once with `tools/run-x11.sh`. If a settled point proves impossible or plainly wrong, stop and report."
2. **Its review** is `tureen-reviewer-sensitive`'s, since it changes what is allowed without asking. Look hardest at the two kinds of yes that must never meet, after a wait and a restart too; at a diagram the person removed, drawn again; at a stale source; and at who else could be offered the tool.
3. **WP-469** (L, the window of a project plan) and **WP-470** (M, the project's page). Each has a line "From WP-468a" at the head of its section. No brief and no map is written. Cut by the rule in [lead-prompt.md](lead-prompt.md), "Size".
4. The last commit of that set with `[arm]` in its message, README's "7. The wide run", then **the first stop and look, which is the user's.**
5. Then WP-471, 472, 473, 476 in two halves, 475, 516 in two halves, `[arm]`, the second stop and look, and WP-474 with `[arm]`. Then stop.

## 4. What to read for it

- **For 468b:** its brief; [WP-468](step-25.md#wp-468-a-projects-diagrams) with the note on part a; in [WP-466](step-25.md#wp-466-the-agents-tools) what one yes covers and what makes a change stale. In the source: `src/tools/project_plan_changes.py`, `src/tools/policy.py` (`_plan`, `_scope`), `src/tools/executor.py` (`_made_plan`, `_plan_kept`, `_compared`, `_plan_gone`), `src/agent/draw_diagram.py` (`asked`), `src/project_diagram_store.py` (`write`).
- **For 469 and 470:** their sections, [How it looks](step-25.md#how-it-looks), and the notes on WP-465 to 467 in `source-map.md`. The session's own plan window is `src/widgets/plan_window.py`.

## 5. Settled, and where it stands

- The user's three rules of 2026-12-31 and 2027-01-01 are on the pages: CI red and edited headless files whole (README.md, B2a), one brief ahead, "Size" and `--again`.
- **Small contexts:** decision 27 in [step-25.md](step-25.md#decided-on-2026-12-30).
- **The text of a session's plan is given again after six changed passages,** measured: the note on WP-477b.
- **Notes for WP-472:** a draft's task is named only by its number, and a refused draft whose task is gone says that the plan was deleted.
- **Real models:** `tools/real/` with `check_plans.py`, `check_notes.py` and `check_own.py`. The logs kept of this run's trials (WP-467 and 477b) add up to **$0.71 at OpenRouter,** of the $1 allowed there; the two small tries before the logs are not in it. OpenAI gives no cost, and its limit is lifted.

## 6. Waits for the user

- **Point 36** of [open-points.md](open-points.md): nothing in the timeline says that an agent was told of a change of its plan.
- Whether builders should run a new or changed window test on X11 too, as the prompt above has it, as a rule of the pages: `tools/run-x11.sh` is new, and found in minutes what two rounds of CI had found one at a time.
- The commit in `docs/`.

## 7. Not to trust

- **The translations** of the strings of WP-477b and 468a: no speaker has read them.
- **`touching_tests.py`** does not name a test that compares an event whole, one that fills a context by size, or one that depends on a panel being in view.
- **Times and counts of tests** in the as-built notes are the builders' reports; the lead ran the files it edited and its own checks.
- **A green local run of a window test:** Broadway has other fonts and sizes than CI, and a race shows under load. Two of this session's red runs were such.
