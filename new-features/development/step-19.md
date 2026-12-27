# Step 19: a daemon that gives way to a new build, and small packages

Begun as a plan on 2026-12-27. This page cuts step 19 of the [development plan](README.md) into packages. **Planning is open:** two packages are planned, WP-383 and WP-384, with nothing left to ask, and the user may add more. The next number is WP-385. Nothing is built; the build begins at the user's word.

| Part | What it holds |
| --- | --- |
| [What step 19 is](#what-step-19-is) | The step, in a few lines |
| [What the source has today](#what-the-source-has-today) | What the package builds on |
| [Decided on 2026-12-27](#decided-on-2026-12-27) | What the user decided |
| [Proposed by the lead and not asked](#proposed-by-the-lead-and-not-asked) | Defaults the user has not decided |
| [The packages](#the-packages) | WP-383 and WP-384 |
| [Stop and look](#stop-and-look) | What the user tries at the end |
| [Left out of this step](#left-out-of-this-step) | What was weighed and is not built |

---

## What step 19 is

- **A new build is what runs:** after an install at the same version number, the next window started gets a daemon of the code just installed. Row I13 of the [package proposals](package-proposals.md#i-the-source-and-its-tests).
- **One setting the daemon does not know marks one row** of Preferences, not every row read with it.
- **A chat's pages start at half of the height,** as an agent's do.

## What the source has today

Read by the lead on 2026-12-27, on `main` at `8bb176d`. To be read again at the package's start.

- **Only a later version takes over.** `Daemon.exit_asked` (`src/daemon.py`) refuses `daemon/exit` as `notLater` unless `attach.compare_versions` gives 1. A window is granted it whatever runs; a command only an idle daemon (`in_use`).
- **The same version is attached to without a question,** in both `engine_of` (`src/window_context.py` and `src/cli/service.py`).
- **A window that attaches again uses the same `engine_of`** (`window_context.attached`, `connect`), so it may take over then too.
- **A `tureen mcp` bridge counts as a client** and never asks a daemon to go. It keeps an old daemon alive after every window has closed.
- **`daemon/exit`'s parameters take added fields,** which a daemon of today passes over; the notice `notifications/daemon/exiting` does not (`src/engine/own.py`). `initialize`'s result already carries one field of the daemon's own, `dataFolder` (`daemon.Counted`).
- **`settings/get` refuses the whole call for one unknown key,** and its refusal's data names that key (`src/engine/settings.py`). `Preferences._load` then marks every row it asked for.
- **What it has cost** is in row I13: the user's first tries of steps 8 and 12.
- **The chat's first height** (read for WP-384) is one figure, `SHARE = 1 / 3` in `src/tab.py`, given to the `RunSplit` an agent's tab shares, which gives it `1 / 2` (`src/widgets/agent_view.py`). A chat, a response and a comparison have the one editor, so the one figure.

## Decided on 2026-12-27

The lead asked three questions with a recommendation for each. The user: "Use your recommendations for the questions".

| # | Decided |
| --- | --- |
| 1 | **A new window interrupts the runs that are working,** as a version update does. They are closed as interrupted; those waiting for an answer stay as they wait. |
| 2 | **A command that finds another build in use goes on with it,** with one line on standard error. To stop, as for another version, would block every command while an MCP client's bridge is connected. |
| 3 | **A window left open across an install does not notice it by itself.** Left out for now. |
| 4 | **A chat's lower part starts at half of the tab's height,** as an agent's does. This replaces the third of [step 18's decision 4](step-18.md#decided-on-2026-12-26). "have the chat lower pane start with default height of 50% like agents is" |

## Proposed by the lead and not asked

Each stands unless the user says otherwise.

| | Matter | Proposed |
| --- | --- | --- |
| A | What the stamp is | A hash of the installed sources, not a time: installing the same code again interrupts nothing, and a build stays reproducible |
| B | Which build is the newer | Not asked. Stamps have no order: the build started last wins, so going back to an older build works too |
| C | A window that attaches again | Never takes over another build. It shows the banner to close Tureen and start it again, so two windows of two builds cannot keep ending each other's daemon |
| D | No stamp on either side (a checkout, a daemon from before this package) | Attached to as today |
| E | A bridge, and a command Tureen's agent started | Never ask, as today |
| F | An unknown setting | Mended in the window, since a daemon already running cannot be changed |
| G | A response and a comparison | Start at half too: they share the chat's editor |

## The packages

| Package | What | Size |
| --- | --- | --- |
| [WP-383](#wp-383-a-daemon-that-gives-way-to-a-new-build) | A daemon that gives way to a new build | S to M |
| [WP-384](#wp-384-a-chats-pages-start-at-half-of-the-height) | A chat's pages start at half of the height | S |
| | **[Stop and look](#stop-and-look)** | |

**Order:** either first; neither needs the other.

**Safety, for every package.** [Step 10's rules](step-10.md#the-packages), whole: never Tureen's real data folder, database or keyring; a scripted server; tests as [How the tests are run](README.md#how-the-tests-are-run-since-2026-12-24) has it and no more, the whole suite in CI; a new or changed string is translated in all 14 catalogues. **For this package above all:** the user's own daemon is never asked to exit or signalled; every take-over is tried in folders of the test's own.

### WP-383. A daemon that gives way to a new build

**What it builds**

- **The stamp:** `meson install` writes a hash of the installed sources beside them, bytecode left out. Each process reads it once, as it starts and before it imports the rest.
- **The daemon says it:** `build` in `initialize`'s result. No step of the schema.
- **`daemon/exit` takes an optional `build`.** At the same version the daemon grants it where the asker's stamp and its own are both there and differ. A later version is granted as today, and an earlier one refused as today.
- **A window that starts** and finds another stamp at its own version takes the daemon over by the path an update uses, and says how many runs were interrupted.
- **A window that attaches again** and finds another stamp leaves the daemon alone and shows the banner (proposal C).
- **A command** asks, and is granted an idle daemon alone. Refused, it attaches and goes on, with one line on standard error; standard output is unchanged.
- **Who counts as a client:** a window or a command of another build is treated in `Counted.counts` and `in_use` as one of another version is, so that the asker does not hold the daemon it asks to go.
- **Preferences:** where the refusal names a key that was asked for, that row says the running service does not know it, and the rest are read again without it. Any other failure marks the rows as today.
- **Words** for another build of the same version: the run's interruption, the banner, the start-up progress, the command's line.

**What it must keep**

- An update between versions, whole: `tests/test_daemon.py`'s take-over tests pass unchanged.
- A daemon that refuses or does not go is left as it is, never signalled.
- The notice `daemon/exiting` keeps its fields: a window tells another build by the version being its own.

**Limits, to be said to the user**

- The daemon running when this is first installed has no stamp: it is ended by hand one last time.
- A window open during an install keeps its old code, and starting Tureen only raises it: close it first.
- A take-over ends the `tureen mcp` bridges, Claude Code's among them; the MCP client connects again by its own means.
- An older build started on a database a newer one upgraded says that it cannot open it, as today, after the newer daemon has gone.

**To look at in the build:** the stamp in a Flatpak, where a running instance keeps its old files; a removed module that `meson install` leaves behind, which must not make two installs of one build differ on one machine.

**Tests.** `test_daemon`, `test_window_daemon`, `test_cli`, `test_startup`, those of Preferences that read rows, `test_i18n`. By name, never whole files.

**The pages:** `agents.md`, which says that an install of another build leaves the daemon and its run going; [Another version running](../../../documentation/command-line.md#another-version-running) in `command-line.md`; the [process model](../decisions/process-model.md) and the [protocol](../engine-protocol.md), for `build`.

**Done when,** proposed:

- With two stamps at one version, a new window has a daemon of its own build, and a working run is closed as interrupted in words that speak of another build.
- With one stamp, or with none on either side, nothing is taken over.
- An old window that loses its daemon to a new build shows the banner and takes nothing over.
- A command takes over an idle daemon of another build, and goes on with one in use, its line on standard error alone.
- One unknown setting marks one row of Preferences.

### WP-384. A chat's pages start at half of the height

- **What it builds:** `SHARE` in `src/tab.py` becomes `1 / 2`. The composer with its pages has half of the tab's height as a new chat, response or comparison opens, and as a reopened chat's pages are first opened.
- **What it must keep:** Send folds the pages; a height the person dragged to is the one opened to again; the conversation keeps its least height (160 px); an agent's tab and a recipe's as they are. Nothing is stored.
- **What will be seen:** little in a low window. At 768 px the editor's least height already gave it about half ([step 18's point 1](step-18.md#wp-378-the-chats-composer-in-pages)); the change shows in a taller one.
- **Tests:** in `test_chat_pages`, the one that holds the third (`test_the_handle_starts_at_a_third_…`), renamed and measured against half. No string changes.
- **The user's pages:** none gives the height. `tureen-chat-settings.png` and the other chat pictures are to be retaken already.
- **Done when,** proposed: in a window tall enough, a new chat's editor and a new agent's have the same share of the height, and the test holds it.

## Stop and look

The user's, after the last package. It holds at least:

0. **Once more by hand:** end the daemon that runs from before this package.
1. Close the window, install a changed build at the same version, start Tureen with Claude Code's bridge attached: the new code runs without the daemon being ended by hand.
2. Install the same code again: the daemon stays.
3. The same with a run working: what the window says, and how the run is shown.
4. A new chat beside a new agent, in a tall window: the same half.

## Left out of this step

| | Matter | Why |
| --- | --- | --- |
| 1 | An open window that notices an install by itself | Point 3 |
| 2 | A bridge that connects again after a take-over | Not asked; an update between versions ends it too |

## Related

- [Development plan](README.md), [package proposals](package-proposals.md), [step 18](step-18.md), [step 3](step-3.md) (a command and an older daemon), [agent brief](agent-brief.md), [lead prompt](lead-prompt.md).
