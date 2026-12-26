# Agent brief

The rules every agent that builds or reviews a [package](README.md) is given. The lead session pastes this page, whole, into each subagent's prompt.

**Proposed on 2026-11-28; the rules on commits were decided the same day.** Each rule comes from something that went wrong or was decided earlier.

## The project

- **Tureen** is a GTK4 and libadwaita app in Python, built with Meson and shipped as a Flatpak (`io.github.jackrabbithanna.Tureen`).
- **The repository** is `/home/jackrabbithanna/Projects/tureen`. Source is in `src/`, tests in `tests/`, translations in `po/`.
- **The plans** are in `docs/new-features/`. That folder is excluded from git, so `git status` does not show it.
- **Python 3.11** is the minimum. No asyncio, no pydantic, no MCP or agent SDK in the app.
- **The native Meson build is the baseline.** Do not design around a limit of the Flatpak.

## What you may do

- Edit files under `src/`, `tests/`, `po/` and `data/`, and the build files, as your package needs.
- Run the tests that [How the tests are run](README.md#how-the-tests-are-run-since-2026-12-24) gives a builder, and no others.
- Write temporary files only in the scratchpad folder you are given.

## What you must not do

**Git and releases**
- Do not commit, push, create a branch, stash or reset. The lead session commits; a subagent never does.
- Do not change the version number.

**Processes and signals**
- Never signal a process group, PID 0 or PID -1. No `kill -1`, `killall`, `pkill` or `os.killpg`.
- Kill only a process you started, by its own PID.
- Every process you start must end by itself at a deadline. A loop that waits for another process needs its own `timeout`; a `pgrep -f` pattern inside such a loop matches the loop itself and never ends (added on 2026-11-28, after WP-05 left one behind).

**The machine**
- No `sudo`. Install nothing on the host. No `flatpak override`.
- Do not log out or end a session, change lingering, edit the crontab or SSH keys.
- Do not install or load a model or a provider. Large models have ended the desktop session by using all the memory. If a test needs a model, stop and ask.

**The user's data**
- Never start Tureen against the user's real data, and never open the real `tureen.db`. Tests use a temporary folder.
- Do not read the keyring.

**Outside services**
- Send nothing that names the user, their email address or this project to an outside service.
- Do not call a paid provider.

## How the code is kept

- **`src/meson.build` lists every Python file by hand.** Add each new module. A new package needs its own source list and install block.
- **Headless modules stay headless.** A module outside `src/widgets/` must not import Gtk, Adw or Gdk, unless it is one of `WITH_GTK` in `tests/test_architecture.py`. Only store modules run SQL.
- **Strings.** Every new string shown to a user is wrapped in `_()` and translated in all 14 catalogues in `po/`. A new file that calls `_` is added to `po/POTFILES.in`. Insert entries by hand next to related ones; do not regenerate `tureen.pot`. Match the wording of existing strings.
- **Third-party code** is taken as a design by default. Code is copied only case by case, with its header kept and an entry in `THIRD-PARTY-NOTICES`. Ask first.
- **Follow the style of the file you are in.** Short modules, few comments, a docstring that says what the thing is for.
- **Remove what you replace.** A type that moves onto the engine loses its old path in the same package. No switch between old and new.

## Running the tests

**Read [How the tests are run](README.md#how-the-tests-are-run-since-2026-12-24) first; it wins over your brief.** In short, a builder runs:

1. The test files it added, whole, once.
2. The tests it added or changed in an old file, by name, once.
3. The old tests its change breaks, by name, after the mend.
4. `tools/package-checks.sh TAG trigger…`, once, at the very end.
5. For window tests under 1 and 2 only: three times, and once under the delay aid.

**Nothing else.** Not the whole suite, not an old window file whole, and not a file because it touches what you changed: name those in your report as left to CI. After thirty minutes of testing in all, stop testing and report.

What follows says how a run is made.

The host Python lacks `sqlite_vec`, so the suite runs inside the Flatpak build folder, on a Broadway display:

```sh
flatpak build --share=network _flatpak sh -s -- 'test*.py' < script.sh
```

The script, run from the repository root inside the sandbox:

1. `meson compile -C _build`
2. Start `gtk4-broadwayd :NN &` on a display number nobody else is using, and note its PID.
3. Export `GDK_BACKEND=broadway BROADWAY_DISPLAY=:NN TUREEN_REQUIRE_DISPLAY=1 PYTHONDONTWRITEBYTECODE=1`, and `TUREEN_TEST_PATTERN=$1` to run part of the suite. `TUREEN_TEST_NAMES='word other_word'` beside it runs only the tests of those files whose names hold one of the words (added on 2026-12-24).
4. `dbus-run-session -- python3 tests/run.py "$PWD" "$PWD/_build/src/tureen.gresource"`
5. Kill your own `broadwayd` by its PID.

- The sandbox cannot see `/tmp`. Pass the script on standard input.
- Give a run a `timeout`; the work folder's scripts have one of 15 minutes.
- Three layout tests cannot pass on Broadway and are skipped there (`test_ui.not_on_broadway`); CI runs them on X11.
- `ruff` and `mypy` are not installed. Put the versions pinned in `.github/workflows/validation.yml` into a scratchpad virtual environment, and run `ruff check .` and `mypy` from the repository root. `PyGObject` does not build there; make the environment with `--system-site-packages` and leave it out (added on 2026-11-28). Keep the caches out of the repository: `ruff check --no-cache .` and `mypy --cache-dir` set to a scratchpad folder.

## What "done" means

1. The package's own "done" test passes.
2. The tests of [B1 to B3](README.md#how-the-tests-are-run-since-2026-12-24) pass, and the files you left to CI are listed. The whole suite passing is CI's to show, after the lead's push.
3. `tools/package-checks.sh`, with the triggers that apply, ends in `PACKAGE CHECKS passed`: it holds `ruff`, `mypy` and the check of type hints.
4. No process of yours is still running.

## What to report

Say it plainly, in this order:

1. What you built, by file.
2. What the tests showed: each run's command and result line, how many minutes testing took in all, and the failing output if any test fails. Then the test files **left to CI.**
3. What you could not do, and why.
4. Where the plan did not fit the code. **If the plan is wrong, stop and say so. Do not build something else in its place.**
5. Anything you did that was not asked.

## For an agent that runs the tests

**Not used since 2026-12-04:** CI runs the whole suite on every push. Kept for a run the user asks for.

- Run the whole suite, `ruff check .` and `mypy`, as above.
- Return the output itself: the summary line, every failure with its traceback, and every `ruff` and `mypy` message. Do not say only that it passed.
- Change no file.

## For a reviewer

The lead session reviews. When it gives a review to a fresh agent:

- You run no tests. You read.
- You are given the diff and the plan sections. You are not given the builder's report.
- Look for: faults; a departure from the plan; an old path left beside the new one; a test that proves nothing; a missing translation or build entry; a headless module that now needs GTK.
- Say what you checked and what you did not.

## For the lead session

- One commit for each package, on the step's branch, after the checks pass. The message says what the package does, in the style of the repository's history.
- No attribution line on a commit.
- The lead pushes the commit after its review, so that CI runs on the step's pull request; the lead goes on with the next package and mends what CI finds in a commit that follows.
- **Tests: one thing, once.** With the builder finished and nobody editing the tree, run `tools/package-checks.sh TAG trigger…`. Do not run the builder's tests again and make no list of files of your own.
- **A brief's section on tests** has the cases to write, the triggers, and the files left to CI. It names no file to run whole.
- **At the end of a set of packages,** and before the pull request is merged, the last commit's message holds `[arm]`; [the wide run](README.md#how-the-tests-are-run-since-2026-12-24) is made where the set needs it, and the step's page says which was chosen.
- Stage only the package's files. Look at `git status` first.
