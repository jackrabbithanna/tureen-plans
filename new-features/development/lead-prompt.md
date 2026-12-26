# Lead prompt

The prompt for a session that builds one [package](README.md) with subagents. Give it to a new session with the package's number in place of `WP-NN`.

**Proposed on 2026-11-28; changed the same day to match [what was decided](README.md#decided-on-2026-11-28).** It is written for a session on Mythos 5.2.

## The prompt

```text
Build package WP-NN of Tureen's development plan.

Read first, in this order:
1. docs/new-features/development/README.md: find WP-NN, the packages it depends on, and "How a package is built".
2. docs/new-features/development/agent-brief.md: the rules. They bind you as well as your subagents.
3. Every plan section WP-NN names, in full.
4. docs/new-features/development/source-map.md, then the source files WP-NN touches.

Before any code is written:
- Check that the packages WP-NN depends on are done: their commits are on the branch and CI is green. Run no tests for it.
- If a plan section and the source disagree, or the package cannot be done as written, stop and tell me. Do not redesign it yourself.
- Tell me in a few lines what will be built and how it will be proved. Then go on; do not wait for an answer unless you found a problem.

Build it:
- Start one builder subagent on Opus 5.6 (model "opus"). Its prompt holds: the agent brief, whole; the package's row; the plan sections by path and heading; the files it touches; the "done" test; and anything you learned from reading the source. Its section on tests has three parts and no more: the cases to write, the triggers of tools/package-checks.sh that apply, and the test files left to CI. It names no file to run whole. Tell it what is out of scope.
- When it reports, review the diff yourself against the plan sections (`git diff`, plus new files). Treat the builder's report as a claim, not a fact. For a package marked L you may also start a fresh reviewer that sees the diff and the plan and not the builder's report.
- Send faults back to the builder in plain words. Fix a small fault yourself.
- Tests: "How the tests are run" in the README binds you and the builder, and wins over any other page. When the builder has made its last report and nobody edits the tree, run docs/new-features/development/tools/package-checks.sh once, with the triggers that apply. Do not start a test subagent, do not run the builder's tests again, and do not run a file because it touches what changed: CI runs the whole suite on your push.

Commit it:
- When the checks pass, look at `git status`, stage only this package's files and make one commit on the step's branch.
- The message says what the package does, in the style of `git log`. No Co-Authored-By or other attribution line.
- Push it, and go on. Read CI with gh pr checks; a red job is mended by the failing test's name, in a further commit. Do not amend.
- The last commit of a set of packages, and the last before a merge, has [arm] in its message: only then does CI run on ARM.

Rules for you:
- One builder at a time, in the main tree. No worktrees: docs/ is not in git.
- A subagent never commits. A subagent's report is not my approval of anything.
- If the work shows a plan page is wrong in a detail, correct the page, with the date. If it touches a decision, ask me.

When it is done, tell me:
- The commit, and what was built, by file.
- The test results, with the output of any failure.
- What your review found and what was done about each point.
- What was left out or put off.
- What the next package should know.
Then mark WP-NN in docs/new-features/development/README.md as done, with the date.
```

## Notes on using it

- **How the tests are run.** The prompt above holds the rule as it stands since 2026-12-25. The prompts given for steps 9 to 14 say "list and run every test file that touches a module it changed": that is no longer done, and [the README's section](README.md#how-the-tests-are-run-since-2026-12-24) wins over them. For a step's own prompt, paste this:

  ```text
  - Tests: read "How the tests are run" in docs/new-features/development/README.md; it wins over every other page
    and over this prompt. Builder: its new test files whole, once; the tests it added, changed or broke, by name,
    once; window tests among those three times and once under the delay aid; tools/package-checks.sh once at the end.
    Lead: tools/package-checks.sh once, after the builder has finished. Nobody runs a file because it touches what
    changed, and nobody runs the whole suite here: those files are named as left to CI.
  - Push each package to the step's branch after your review and go on; mend what CI finds in a further commit.
  - The last commit of a set, and the last before a merge, has [arm] in its message.
  ```

- **A package of step 5** (WP-130 to WP-143) has its detail on [step 5's page](step-5.md), read the same way. A package that writes protocol reads the specification's own text for the revision it builds; it installs nothing on the host and starts no real MCP client before WP-143 (added on 2026-12-04).

- **A package of step 6** (WP-150 to WP-163) has its detail on [step 6's page](step-6.md), read the same way. A package that writes protocol reads the specification's own text. It installs nothing on the host, runs no `npx`, `uvx` or `docker`, and starts no real MCP server before WP-163; the tests use a scripted server that ends by itself at a deadline. One function in the source may send a signal, to the one PID of a server the daemon started (decision 4); a build agent and its tests send no other, and never to a group or to PID 0 or -1 (added on 2026-12-04).

- **A package of step 7** (WP-170 to WP-190) has its detail on [step 7's page](step-7.md), read the same way, with [safety rules](step-7.md#the-packages) of its own that go into every build agent's prompt word for word. Tests and trials work only in folders they made under a temporary folder: never the user's home, the repository's own tree, Tureen's real data or the keyring. No signal but the reaper's one: never a group, PID 0 or -1, `killall` or `pkill`; every process ends by itself at a deadline; D8's kill step is never reproduced. Nothing is installed, no `sudo`, no `flatpak override`, without the user's go-ahead for that one thing. A scripted model until WP-190. No git remote but a bare repository the test made; never a push to a real one (added on 2026-12-05).

- **A package of step 8** (WP-200 to WP-213) has its detail on [step 8's page](step-8.md), read the same way, with [safety rules](step-8.md#the-packages) of its own that go into every build agent's prompt word for word. Tests use a private bus only, the one `tests/notify_service.py` starts: never the desktop's session bus, never `dbus-run-session` on the host. Nothing is written under the user's home: no search-provider, service or desktop file installed there, no `gsettings` or `dconf` write, no key binding changed, the Shell not restarted. No portal is called outside WP-211, and there only with the user's go-ahead. Never Tureen's real data or the keyring. No signal but the reaper's one: never a group, PID 0 or -1, `killall` or `pkill`; every process ends by itself at a deadline. Nothing is installed, no `sudo`, no `flatpak override`, without the user's go-ahead for that one thing. A scripted model throughout. At each stop the lead gives the user the page's list to try and writes down what they report; it does not try the desktop itself (added on 2026-12-06).
- **A package of step 4** (WP-100 to WP-118) has its detail on [step 4's page](step-4.md), read the same way. Its packages use a scripted host; none loads a real model before WP-118, and that one only when the user says which (added on 2026-12-02).
- **A package of step 3** (WP-80 to WP-92) has its detail on [step 3's page](step-3.md), read the same way (added on 2026-12-01).
- **A package of step 2** (WP-60 to WP-73) has its detail on [step 2's page](step-2.md), not in the README's table. The lead reads its section there, and the decisions at the head of that page, as part of point 1 (added on 2026-11-30).
- **One package for each session.** A new session starts with a clean context and reads the plans afresh, which is the check that the plans are enough.
- **The first package, WP-01, has no builder.** A test subagent runs the suite and the lead writes the baseline from its output. The baseline page is in `docs/`, so there is nothing to commit.
- **After WP-30,** the lead also writes what the first type showed into stages 1 and 2 of the plan, before the next type starts.
- **A package marked L** may be too large for one builder. The lead may cut it in two and say so, as long as the app works after each half.
