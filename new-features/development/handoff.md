# Handoff

Where the lead's session of 2027-01-01 and 2027-01-02 stopped, for the session that goes on. [How a handoff is written](lead-prompt.md#saving-your-place).

## 1. Where we are

- **Step 25, the first part is built:** WP-465 to WP-473 and WP-474a, with the [late mends](step-25.md#late-mends), on branch `step-25`, pull request 51. The user's plan is that it is merged now, and that [step 29](step-29.md) is built before the rest of step 25.
- **Last commit:** `ed37dff`, pushed, with `[arm]`. The late mends are `4b01f91`, `e153c2b`, `2614c7d` and `ed37dff`.
- **CI:** run 53264668423 on `ed37dff`, 15 jobs, **is under way as this is written: the merge waits for it** (`gh run view 53264668423`). Before it `526e7b2` was green, 15 jobs on both architectures. `c628aed` was red in two of ten for nothing of its own: a test that is mended since, and a part cut off at 60 minutes.
- **The schema is 73.**
- **Built in this session:** WP-468b, 469 (three parts), 470, 471 (two), 472, 473 (two), 474a, the mend of [a run that was stored and then forgotten](step-25.md#a-run-that-was-stored-and-then-forgotten), and the late mends. Each has its note on [step 25's page](step-25.md).

## 2. The tree

**Clean.** Nothing is staged, and no builder, reviewer or test is at work. In `docs/`, which the user commits, all pages are written and not committed. `step-26.md`, `step-29.md`, `modules.md`, `lead-prompt.md` and `package-proposals.md` have changes there that are not this session's, but for two links in `step-29.md` that lead to the mended fault.

## 3. Next, in order

1. **The user:** the second [stop and look](step-25.md#stop-and-look), points 1 to 6, and the first if it was not made; then, with CI green on `ed37dff`, the merge of pull request 51.
2. **[Step 29](step-29.md),** whose page says what holds before its first run. Its branch is the user's to make.
3. **Then the rest of step 25** on a branch of its own: WP-476 in two halves, WP-475, WP-516 in two halves, `[arm]`, the second stop and look from its point 7, and WP-474b with `[arm]`. No brief and no map is written for them.

## 4. What to read for it

- **For step 29:** its page, and in [step 25's](step-25.md) the notes of WP-472 and WP-473 on `works_on`, `calls` and `plan_work`, which grew last.
- **For WP-476:** its section, the notes on WP-465 and WP-471a, and `src/plan_text.py`, `src/project_text_store.py`, `src/project_plan_store.py`. Step 29 moves files: its [WP-576](step-29.md) says what becomes of the names in these sections.

## 5. Settled, and where it stands

- **The user's decisions of 2027-01-01** on an agent's command and another project's plans: in the note of [WP-473](step-25.md#wp-473-the-command).
- **Window tests on X11,** once for each new or changed: README.md and agent-brief.md.
- **A builder goes on with the next part** where it is the same area and its context has room: WP-473b was built so, in 21 minutes with nothing to mend.

## 6. Waits for the user

- **Points 36, 37, 38 and 41 to 45** of [open-points.md](open-points.md). 38, one card for the new diagrams of a reply, 41, the advice to take Small Model, and 42 to 44, on **Make Project Plan**, are small packages once they say yes.
- The commit in `docs/`.
- To try the build: with `.venv` active, and the old background service may have to end first, since the version is the same.

## 7. Not to trust

- **"Exit 0" of a watch on CI:** the last command of a chain gives it. This session wrote "green" once for a run that was red. Read `conclusion` of the run itself, in Tureen's folder and not in `docs/`.
- **The translations** of this session's strings in the 14 catalogues: no speaker has read them.
- **That a program set apart from its command leads to no run** is tried on processes here. A process number used again is made up in the tests.
- **Nothing of WP-473 was tried in an installed Flatpak:** that no command reaches the background service there is read in the source, and measured in D14 for the sandbox alone.
- **The older parts of `documentation/projects.md`** were not read line by line for WP-474a.
- **`touching_tests.py`** does not name a test that compares a whole event, or one that lists bus actions or an engine's members. Builders grep for those.
- **The narrow window tests' times:** Broadway has other fonts and sizes than CI, and a race shows under load alone.
