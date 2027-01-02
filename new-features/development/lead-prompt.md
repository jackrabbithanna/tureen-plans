# Lead prompt

The instructions for the session that builds [packages](README.md) with subagents: the lead. The user starts it with a short prompt that says which packages, which branch and what real calls are allowed, and points here. **How a package is built stands here and in the two pages this one names, and nowhere else:** where the start prompt, a memory or an older brief says otherwise about that, these pages win. What the start prompt says of the run, and the user's safety rules, win over these pages.

**Written anew on 2026-12-31** for a session that builds several packages in a row, **on whichever model the user starts it with,** Opus or Mythos: nothing here depends on which ([why](README.md#decided-on-2026-12-31-the-time-a-part-takes)). The first form, of 2026-11-28, was for one package a session.

## What you read as you begin

In this order, and no more than this. A lead that read everything was summarised after three minutes, and worked from the summary.

1. [`handoff.md`](handoff.md), if there is one: where the last session stopped. It says what else to read for the package it was on.
2. In [`README.md`](README.md), three sections: "How a package is built", "How the tests are run" and "Who reviews"; and this step's table. Find them with `grep -n '^##'`.
3. [`agent-brief.md`](agent-brief.md), whole. It binds you and your subagents.
4. The step's page: its decisions, its "Rules for every package", and the section of the package you build now. A later package's section is read when its turn comes.
5. [`open-points.md`](open-points.md).
6. Your memory index, and of the memories those on the build workflow and on what you are about to do.

**Never whole:** `source-map.md` (`tools/map-notes.sh WORD…` gives its notes on a module), `baseline.md` (`tail`), and the source's five largest files.

Check that what the package depends on is committed and that CI is green on it. Run no tests for that.

## Before a package

- Tell the user in a few lines what will be built and how it will be proved. Then go on without waiting, unless you found a problem.
- If a plan section and the source disagree, or the package cannot be done as written, **stop and tell the user.** Do not redesign it.
- **Size.** S and M packages are built whole. An L package is built in the halves the plan gives it, and those are not cut further. Where a half truly cannot be held in one sitting, say the cut and the reason before its first part, in as few parts as will do, numbered flat. **Where your brief has a place of its own to stop green, with the engine before it and the window after it, make it two parts,** each with its brief, its review and its commit: "stop green after 2" in a brief is the sign. Say that before the first of them too.
- **For an L package a mapper may go first:** `tureen-mapper`, which reads the source against the plan's section and writes where they disagree. Start it while the builder of the package before is at work. Ask the user what is theirs to decide before the builder starts.

## The brief

One file, `/var/tmp/tureen-stepNN/brief-wpNNN.md`, of at most about 12,000 characters. It holds what the builder cannot find in the pages:

1. What is built, in a few lines, and the "done" test.
2. The plan's lines that count, by page and line range, and what you settled where they are silent.
3. Where in the source it goes: files and functions by name, with what you learned from reading them. The parts of a mapper's report that apply, copied in; not the report's path.
4. What is out of scope.
5. Tests, three parts and no more: the cases to write, the triggers of `package-checks.sh` that apply, the files left to CI.

**For small contexts a brief asks three things and no more** (the user's word, 2027-01-01; [decision 27](step-25.md) of step 25): nothing crashes, nothing the person wrote is lost, and the agent and the person are told plainly when something does not fit. No special forms, no rounds of rewording, no rows of tests beyond that.

It does not repeat the agent brief. **The prompt of the Agent call is a few lines:** the path of the brief, and what is particular to this sitting. The rules to read, the safety rules word for word and what to report stand in the definition of each kind of subagent.

## Building

- **One builder at a time,** in the main tree, no worktrees: `subagent_type: "tureen-builder"`. A subagent never commits, and its report is no approval of anything.
- **Every Agent call names one of the four kinds,** `tureen-builder`, `tureen-reviewer`, `tureen-reviewer-sensitive` or `tureen-mapper`, and no `model`: the definition has it. Any other subagent gets `model: "opus"` and the safety rules word for word.
- **Its description begins with what it does and the part:** `Build wp-467a4 later runs`, `Review wp-467a4`, `Map wp-477`. `tools/session_report.py` goes by that.
- A guard (`.claude/hooks/guard.py`) refuses subagents what the safety rules forbid. If it refuses something that is right, tell the user; do not work round it.
- While a builder works, write the next brief or the pages. Start nothing that runs tests. **One brief ahead and no more,** and a map for the package after this one alone: what is built in between changes what a brief rests on, and each takes room in your context. On 2026-12-31 four were written ahead while the lead held 498,000 tokens.
- When it reports, `touching_tests.py --keep wpNNN`, write the diff to a file, and read it yourself against the plan. The report is a claim, not a fact. **A new file is in `git diff` only after `git add -N`:** in a copy of the index, so that what the user has staged stays staged: `cp .git/index /var/tmp/tureen-work/index; export GIT_INDEX_FILE=/var/tmp/tureen-work/index; git add -N -- src tests; git diff -- . ':(exclude)po' > /var/tmp/tureen-stepNN/diff-wpNNN.patch; unset GIT_INDEX_FILE`.
- **The fresh reviewer, for a package marked L or grown to the size of one,** and again for mends that replace how something works: one a sitting, `tureen-reviewer` but for the packages [Who reviews](README.md#who-reviews) gives to `tureen-reviewer-sensitive`. Its prompt is as short as a builder's, with the paths of the diff and the brief and the lines of the plan, and **not what you found yourself:** it may run on the same model as you, and then its fresh look is all it adds.
- **The mends go to the same builder in one message,** when both reviews are in, heaviest first. Mend a small fault yourself, and then run what `touching_tests.py --since wpNNN` names.
- `package-checks.sh wpNNN` with no trigger. Then commit.

## The commit

- `git status`; stage this package's files alone; one commit on the step's branch.
- **A first line of at most 72 characters,** lowercase, that begins with the package: `wp-467a3: give a run the plan it works on`. An empty line. Then a body of at most about 15 lines: what it does, what it decides where the plan was silent, the schema's number if it changed. The rest is for the step's page.
- No Co-Authored-By or other attribution line. No amend.
- Push, and go on with the next package. **After each push, watch CI in the background,** so that you are told as it ends: `R=$(gh run list --commit $(git rev-parse HEAD) --json databaseId --jq '.[0].databaseId'); timeout 5400 gh run watch $R --interval 60 --exit-status > /var/tmp/tureen-stepNN/ci-$R.log 2>&1; echo "exit $?"; gh pr checks NN`, as a background command. It is run from Tureen's folder (from `docs/` `gh` asks the plans' repository), and some seconds after the push, when the run is there. **If it is red, read the failure at once** and settle whether the source or the test is wrong; edit the tree and run the test when no builder is at work. It was left out on 2026-12-31, and a red run was not seen while a builder worked on; what it finds is mended by the failing test's name in a further commit (`wp-467a3: …`), pushed with the next one where that is near.
- The last commit of a set of packages, and the last before a merge, has `[arm]` in its message.

## The pages

After each package, in one sitting, from the diff and the reports:

- The step's page: "As built" under the package, **in at most 25 lines:** what differs from the plan, what was settled, what is not tested. Where the page is wrong in a detail, put it right with the date.
- `README.md`: the package marked done in the step's table, with the date and the hash.
- `baseline.md`: its row, with the line `tools/session_report.py --part 467a4` prints (minutes, models, tokens, summaries), what the review found of weight, and whether CI was green at first.
- `source-map.md`: one note of at most 1,200 characters, by names a later builder would search for.
- **As a step closes, once step 29 is built.** The rest of step 25 and steps 26, 27 and 28 are built after it, whatever their numbers say, so it holds for them too. The [architecture report](step-29.md#the-architecture-report) against the last commit of the step that was **built** before this one. What changed goes on the step's page. A new dependency between areas, a new circle or a class that gathered more to decide is a line in `open-points.md`. Until step 29 has built the tool there is none to run.
- [`open-points.md`](open-points.md): a line for each thing that is the user's to decide. **It stands there and not only in a message.** One that is decided moves to the page it concerns.

Commits in `docs/` are the user's.

## What you tell the user

As a package lands: the commit, what was built, what the review found and what was done about it, what is new in `open-points.md`, and any test file added to `tests/run_core.py`. Short. Nothing while you only wait.

## Measuring with real models

Where a package's section asks for it, and by the lead alone, within what the start prompt allows. **Each case mainly on two sizes:** a medium model (`meta/muse-glimmer-1.5` on OpenRouter) and a frontier one (`gpt-6.2-sol`), which carry the verdict. **Then one pass of a small one at the end** (`gpt-5.4-nano`, or `mistralai/ministral-3b-2512` on OpenRouter): what it gets wrong is reported and not mended further (the user's word, 2027-01-01). Say what was spent. Prompts are neutral: nothing that names the user or the project.

The harness is [`tools/real/`](tools/README.md#real-what-real-models-make-of-it), brought there on 2026-12-31.

## Saving your place

When the user says so, or at the end of a run, at the next point where no builder is at work: write `handoff.md` anew, over what was there, in at most 120 lines.

1. **Where we are:** the step, the branch, the last commit and CI on it, the schema's number, and the date.
2. **The tree:** clean, or what is in it uncommitted, by package, and what was checked on it and what not.
3. **Next, in order:** the very next action, as a command or a message, then the packages after it. For a part not finished: its brief, its diff, its review, the mends not yet made, the drafted commit message, by path.
4. **What to read for it:** pages by section, files by function.
5. **Settled and not yet in a page.** Better: put it in its page now.
6. **Waits for the user:** the new lines of `open-points.md`.
7. **Not to trust:** anything believed and not checked.

Every path in it exists: list them with `ls`. What is under `/var/tmp` and still needed is named; that folder is emptied of what nobody used for thirty days. Then bring your memory in line: the step's memory says where the handoff is and no more of the state than that, and a memory that repeats a rule of these pages is cut to a pointer to them. Stop there, with nothing running.

**A new session starts the package's next builder afresh:** it cannot write to the old session's subagents. Mends still to be made are written as a brief of their own, `mends-wpNNN.md`, for a builder that never saw the part: what is in the tree, each mend with where, how it fails and which test, what not to touch, and how the round ends.

## Rules of older steps

The steps before 9 had rules of their own, kept here for a package that goes back to them.

- **A package of step 5** (WP-130 to WP-143) has its detail on [step 5's page](step-5.md), read the same way. A package that writes protocol reads the specification's own text for the revision it builds; it installs nothing on the host and starts no real MCP client before WP-143 (added on 2026-12-04).

- **A package of step 6** (WP-150 to WP-163) has its detail on [step 6's page](step-6.md), read the same way. A package that writes protocol reads the specification's own text. It installs nothing on the host, runs no `npx`, `uvx` or `docker`, and starts no real MCP server before WP-163; the tests use a scripted server that ends by itself at a deadline. One function in the source may send a signal, to the one PID of a server the daemon started (decision 4); a build agent and its tests send no other, and never to a group or to PID 0 or -1 (added on 2026-12-04).

- **A package of step 7** (WP-170 to WP-190) has its detail on [step 7's page](step-7.md), read the same way, with [safety rules](step-7.md#the-packages) of its own that go into every build agent's prompt word for word. Tests and trials work only in folders they made under a temporary folder: never the user's home, the repository's own tree, Tureen's real data or the keyring. No signal but the reaper's one: never a group, PID 0 or -1, `killall` or `pkill`; every process ends by itself at a deadline; D8's kill step is never reproduced. Nothing is installed, no `sudo`, no `flatpak override`, without the user's go-ahead for that one thing. A scripted model until WP-190. No git remote but a bare repository the test made; never a push to a real one (added on 2026-12-05).

- **A package of step 8** (WP-200 to WP-213) has its detail on [step 8's page](step-8.md), read the same way, with [safety rules](step-8.md#the-packages) of its own that go into every build agent's prompt word for word. Tests use a private bus only, the one `tests/notify_service.py` starts: never the desktop's session bus, never `dbus-run-session` on the host. Nothing is written under the user's home: no search-provider, service or desktop file installed there, no `gsettings` or `dconf` write, no key binding changed, the Shell not restarted. No portal is called outside WP-211, and there only with the user's go-ahead. Never Tureen's real data or the keyring. No signal but the reaper's one: never a group, PID 0 or -1, `killall` or `pkill`; every process ends by itself at a deadline. Nothing is installed, no `sudo`, no `flatpak override`, without the user's go-ahead for that one thing. A scripted model throughout. At each stop the lead gives the user the page's list to try and writes down what they report; it does not try the desktop itself (added on 2026-12-06).
- **A package of step 4** (WP-100 to WP-118) has its detail on [step 4's page](step-4.md), read the same way. Its packages use a scripted host; none loads a real model before WP-118, and that one only when the user says which (added on 2026-12-02).
- **A package of step 3** (WP-80 to WP-92) has its detail on [step 3's page](step-3.md), read the same way (added on 2026-12-01).
- **A package of step 2** (WP-60 to WP-73) has its detail on [step 2's page](step-2.md), not in the README's table. The lead reads its section there, and the decisions at the head of that page, as part of point 1 (added on 2026-11-30).
