# Step 22: a pane beside the run

Begun as a plan on 2026-12-28. This page cuts step 22 of the [development plan](README.md) into packages, WP-412 to WP-416. **Nothing is built,** and the build waits for the user's word. The next number is WP-420.

It is the first part of a new look at how an agent's tab is laid out. It builds on the pages of the lower half ([step 11](step-11.md)), the Plan page ([step 12](step-12.md)) and a run's changes in one view ([step 17](step-17.md)).

| Part | What it holds |
| --- | --- |
| [What the user asked for](#what-the-user-asked-for) | The step, in a few lines |
| [Decided on 2026-12-28](#decided-on-2026-12-28) | What the user decided |
| [What it changes of earlier steps](#what-it-changes-of-earlier-steps) | Four earlier choices that no longer hold |
| [What the source has today](#what-the-source-has-today) | What the packages build on |
| [How it looks](#how-it-looks) | The tab, drawn |
| [How it is built](#how-it-is-built) | The lead's proposals, which stand unless the user objects |
| [The packages](#the-packages) | WP-412 to WP-416 |
| [Stop and look](#stop-and-look) | What the user tries, after WP-415 |
| [Later, perhaps](#later-perhaps) | What is left out |
| [Risks](#risks) | What may go wrong |

## What the user asked for

- **The Plan page moves to a collapsible pane at the right of the tab.** "I'm thinking we move the plan tab page to collapseable right sidebar pane."
- **Buttons stacked vertically choose what the pane shows,** Plan first. "We may add other buttons that toggle the contents of the right sidebar, the buttons stacked vertically, but Plan will be the first one."

## Decided on 2026-12-28

| # | Decided | In the user's words |
| --- | --- | --- |
| 1 | **A pane at the right, the tab's full height,** beside the run and the lower half, with the buttons in a strip at the tab's right edge. | "Full height." |
| 2 | **The whole window grows to the right by the pane's width, 600 px to begin with,** and gives it back when the pane closes. | "Yes I mean the whole window grows by 600px, and that 600px is the new sidebar pane." |
| 3 | **The app's default width goes from 1280 to 1000 px.** | "we could lower the width of the app to 1000 once we start moving some agent functions to this new sidebar pane. let's try that." |
| 4 | **Three buttons: Plan, Changes, Tools,** in that order. | "I like the diff idea for a second initial button."; "Yes the tools page should move and become the third button" |
| 5 | **The Tools page moves whole:** its search, its switches and Memory. Nothing of it stays in the lower half. | As above |
| 6 | **Plan tool and Plan first go to the Tools page,** together. The line on the approval and **Plan Again** stay with the plan. | "I like that." |
| 7 | **The pane opens by itself when a session's first plan is written,** and not again in a tab where the person has closed it. | "Yes open when a plan is written." |
| 8 | **What is remembered:** open or closed and the pane's width for the whole app, the chosen panel for each tab. | "Yes" |
| 9 | **Agents only for now,** built so that chats can use it later. A recipe's tab has the Changes button alone. | "Yes as your recommend." |
| 10 | **This page first.** The build waits for the user's word. | "don't start the build" |

## What it changes of earlier steps

- **[Step 11, layout L2](step-11.md#l2-a-pane-at-the-side):** a pane at the side was set aside because three columns leave the run about 700 pixels, "tight for a diff". Now the window grows, so the run keeps its width, and a run's whole diff has a window of its own since [WP-377](step-17.md#wp-377-a-runs-changes-in-one-view). A diff on an approval card is still read in the timeline.
- **[Step 12, points 16 and 27](step-12.md#the-plan-decided-on-2026-12-20):** the Plan page was the last page of the lower half, with its switch on it. Both leave.
- **[Step 21, decision 16](step-21.md#decided-on-2026-12-28):** the checklist, the buttons and the document keep their order. The two switches over them go.
- **[Step 17](step-17.md#wp-377-a-runs-changes-in-one-view):** **Show Changes** in **More Actions**, there while a run works, gives way to the Changes button (proposal l).

## What the source has today

Read on `step-21` at `f3290d2`. To be read again when a package starts.

**The tab**

- **`AgentTab`** (`src/widgets/agent_view.py`, 4,118 lines) holds one `RunSplit`: the run above, the editor below. The editor's pages are an `Adw.ViewStack` under an `Adw.InlineViewSwitcher`, one `add_page` call each.
- **It has nine pages:** Folders, Tools, Sub-agents, Skills, Models, Asking, Limits, Instructions, Plan. **Run folds the lower half,** and the Plan page with it, so the plan is out of sight just while it is worked on.
- **The Plan page** is a widget of its own (`src/widgets/plan_page.py`), told what to show by `AgentTab._show_plan`. Its count is the page's title (**Plan 2/5**). Plan first's row is the guard panel's (`guards.plan_first`).
- **A guardrail's error** is said over the lower half's pages and is hidden while that is folded.
- **The Tools page** is a box of its own too: the search, Tureen's tools, Memory, then the groups of file tools and outside servers. Its title counts them (**Tools: 16/18**). Two lines on why **Run** is off name "the Tools page".
- **A recipe's tab** has the recipe's form in place of the pages.

**The changes**

- **`ChangesWindow`** (`src/widgets/changes_window.py`) reads `changes/diff` for one run or the whole session, once a second at most while a run works, and draws it with `json_view.DiffList`. Reading and drawing are one class. Below 700 sp its list of files folds away.
- **Every revert goes through one `Reverting`,** which the view owns.

**The window**

- **The width is bound straight to the setting** (`window_state.WINDOW_KEYS`, `TureenWindow._restore_state`): whatever width the window has is saved. 1280 stands twice, in `src/window.ui` and in the settings schema.
- **The left sidebar takes a share of the width,** by libadwaita's default a quarter, held between 220 and 300. At 1000 px that is 250, at 1600 it would be 300. Left alone, it would take 50 px from the run as the window grows.
- **At 800 sp and below the left sidebar folds away** (`narrow` in `window.ui`). A window that grows past that would bring it back.
- **GTK lets an app change the size of a window that is shown:** `gtk_window_set_default_size` acts "just as if the user had resized the window themselves" (its documentation). Nothing in it lets an app learn where its window stands on Wayland.
- **An `Adw.OverlaySplitView` with its sidebar at the end** is used already (`diagram_window.py`). It can lie over its content in a narrow place. It has no handle to drag.
- **F9** toggles the left sidebar. Shift+F9 is used by nothing.

**What is known of the switcher's width.** Measured in [step 12](step-12.md#stop-and-look-the-plan) for seven titles, then Folders, Tools, Sub-agents, Models, Asking, Instructions and Plan:

| Each title | English | German |
| --- | --- | --- |
| As wide as the widest, as today | 857 px | 1,109 px |
| At its own width | 672 to 719 px | 787 to 834 px |

## How it looks

```
┌───────────────────────────────────────────┬─────────────────────────────┬────┐
│  the run: timeline, cards                 │  Plan                       │[▤] │
│                                           │  2 of 5 done                │2/5 │
│                                           │   ✓ Read the notes          │    │
│                                           │   ✓ Write the outline       │[±] │
│                                           │   ▸ Write the page          │ 3  │
│                                           │   ○ Check the links         │    │
├─────────────────── ═══ ───────────────────┤   ○ Say what changed        │[⚒] │
│ [▾] Agent ▾   Server ▾  Model ▾       [⋮] │  [Copy] [Open Plan] [Clear…]│8/27│
│ ┌───────────────────────────────┐ [ Run ] │                             │    │
│ │ Describe the task…            │         │  the plan document …        │    │
│ └───────────────────────────────┘         │                             │    │
│ ( Folders │ Sub-agents │ Skills │ … )     │  Diagrams                   │    │
│   the page chosen                         │  each sub-agent's steps     │    │
└───────────────────────────────────────────┴─────────────────────────────┴────┘
      the run and the lower half                  the pane, 600 px         strip
```

Closed, the strip alone stays at the right edge.

**The widths,** by the lead's arithmetic, with the left sidebar held at its width and a strip of about 46 px:

| | Window | Left sidebar | Run | Pane | Strip |
| --- | --- | --- | --- | --- | --- |
| Pane closed | 1000 | 250 | about 704 | none | 46 |
| Pane open | 1600 | 250 | about 704 | 600 | 46 |
| Today, no pane | 1280 | 300 | 980 | none | none |

So the run is narrower than today at the default width, by about 275 px. That follows from decision 3.

## How it is built

The lead's proposals. The figures are settled in WP-412.

| | Matter | Proposed | Why |
| --- | --- | --- | --- |
| a | What a button does | Pressed, it opens its panel. Pressed again, it closes the pane. Another swaps the contents and leaves the width | One control for three acts, as decided |
| b | What a button carries | Its icon, its name as tooltip and to a screen reader, and a count under it: steps done of all, files changed, tools on of all | The counts stand in the titles of the Plan and Tools pages today |
| c | When the window grows | As the pane comes into view: opened by a button, by the key, by itself, or as an Agents tab is shown while the pane is remembered as open | Tureen starts on Chats, which has no pane |
| d | Leaving the Agents section | The window stays as wide as it is | It would jump at each change of section |
| e | What closing gives back | What opening took, no more | A pane dragged wider or a window resized by hand is the person's own doing |
| f | Where there is no room to grow | Maximized, tiled, full screen or as wide as the screen: the pane takes its room from the run. A part that fits is taken from the screen first | The decision's 600 px cannot be had there |
| g | Where the run would be too narrow | The pane lies over the run. Proposed below 480 px for the run, to be measured on an approval card | A card's buttons must be reached |
| h | A window at 800 sp or less | It is not widened: the pane lies over the run | Widening it would bring the left sidebar back too |
| i | The handle | Dragged, it moves the edge between the run and the pane. The window stays. The pane is at least 360 px wide | The lower half's handle works so |
| j | Opening by itself | At the first plan of a session, its steps or its document, and only in the tab the person has in view. Never where the pane would lie over the run. Where another panel is open it is left, and the Plan button's count says the rest | It must not cover a card or take away what is being read |
| k | A session opened from the sidebar with a plan it had | Nothing opens by itself | The plan was not written now |
| l | **Show Changes** | The entry in **More Actions** goes. The line under a run that ended stays, and opens the changes window | The button is always there |
| m | The key | Shift+F9, in the shortcuts window as **Toggle Side Pane** | F9 is the left sidebar's |
| n | Where it is kept | Two new keys beside `sidebar-shown`: whether the pane is open, closed at first, and its width, 600. The panel chosen is the tab's, while it is open | As the left sidebar and the lower half's fold do |
| o | The code | A module of its own (`src/widgets/side_pane.py`), which takes named panels, each with an icon, a count and a widget, and knows nothing of agents | Decision 9: chats can use it later |

**Every package keeps these:**

- **The window's saved width is the one without the pane.** Otherwise it would grow by 600 px at each start.
- **The pane and its strip are on the other side in a right-to-left language,** as Tureen has one.
- **The keyboard:** the strip's buttons are reached by Tab and say whether they are pressed. Closing the pane puts the focus on its button where it was in the pane.
- **New strings go into all 14 catalogues.**

**Weighed and not proposed**

- **The pane beside the run alone,** with the lower half at the tab's full width. The settings keep their room, but a plan has half the height whenever the lower half is open.
- **The pane as a window of its own that stands beside the main one.** An app cannot place a window on Wayland.
- **A run's settings all in the pane.** The user wants to see three first. The strip takes more.

## The packages

| Package | What | Size |
| --- | --- | --- |
| [WP-412](#wp-412-the-pane-and-a-window-that-grows) | The pane, its strip and a window that grows; the default width | L |
| [WP-413](#wp-413-the-plan-in-the-pane) | The plan in the pane, its switches on the Tools page | M |
| [WP-414](#wp-414-the-changes-in-the-pane) | The changes in the pane, with their diffs | M |
| [WP-415](#wp-415-the-tools-in-the-pane) | The Tools page in the pane | S to M |
| | **[Stop and look](#stop-and-look)** | |
| [WP-416](#wp-416-the-pages-and-the-last-checks) | The pages and the last checks | S |

**Order.** As numbered. WP-413 to WP-415 each need WP-412. WP-415 comes after WP-413, which puts the plan's switches where WP-415 takes them from.

**The branch** `step-22` is the user's to make.

**Rules for every package**

- **A sentence of the user's pages that a package makes false is put right in that package.** WP-416 reads the pages whole.
- Tests are run as [How the tests are run](README.md#how-the-tests-are-run-since-2026-12-24) has it.

### WP-412. The pane and a window that grows

**First, a trial, before any product code.** A small GTK window of the lead's, no part of Tureen, on this computer's GNOME (Wayland), that widens itself by 600 px and takes it back. It opens on the user's desktop, so the lead says so before. It answers:

1. Does the window grow to the right, with its left edge where it was?
2. What happens where its right edge would pass the screen's: does GNOME move it, cut it off or leave it over the edge?
3. Maximized, tiled to a half and in full screen: is the request ignored, and what width does the window have afterwards, restored?
4. Is the growth one step, or does the run's text wrap twice on the way?
5. Can the least and the most of the split view's sidebar make a handle that drags, or does it need a `Gtk.Paned`?

**Where the growth is poor, the build stops here** and the result goes to the user, with the pane that takes its room from the run as the way out.

**Then it builds** proposals a to i and m to o:

- **The strip and the pane** around the tab's `RunSplit`, with one panel at least. Until WP-413 the tests bring panels of their own, and the agent's tab shows no strip.
- **The window's side of it:** one place in `TureenWindow` that widens, gives back and knows what it took. The width saved is worked out there, in place of the straight binding.
- **The left sidebar's width held** while the pane is open.
- **The default width 1000,** in both places.
- **The switcher of the lower half's pages** measured at the run's width of about 704 px, for the seven titles that will be left, in English and German. Proposed: each title at its own width. If titles are still cut, the figures go to the user.
- **The agent's row** measured at that width too: its choices wrap onto more lines, which costs the lower half height.

**To settle at the start:** how a test sees the window grow on CI, where the display has no window manager, and in Broadway here. Proposed: the test reads the size asked for, and the trial shows what GNOME makes of it.

**Tests:** opened, swapped and closed by button and by key; what is given back after a drag and after a resize by hand; the width saved with the pane open, and a second start from it; maximized, then restored; a window at 800 sp; the pane over the run and back; the focus on closing; another section and back; two windows' worth of tabs with one state; right to left.

**Done when,** proposed: opening and closing the pane ten times leaves the run, the left sidebar and the saved width as they were.

**Triggers:** `module`, `string`, `page`.

### WP-413. The plan in the pane

- **What it builds:** decisions 6 and 7, with proposals j and k. `PlanPage` becomes the Plan panel and leaves the switcher.
- **The panel's order** is [WP-411](step-21.md#wp-411-the-checklist-first-on-the-plan-page)'s without the switches: the approval's line with **Plan Again**, the checklist, the three buttons, the document, **Diagrams**, each sub-agent's steps.
- **The switches,** **Plan tool** and under it **Plan first**, are a group **Plan** on the Tools page, beside **Memory**. A saved agent, a draft and a session keep them as today: only their place changes.
- **With the switch off,** the panel says "The plan is switched off for this session.", as today.
- **An error of Plan first or Plan Again** has to be seen in the pane too, since the guard panel's line is hidden with the lower half folded.
- **What stays:** the plan window with its versions and comments, the approval card and the timeline's Plan row.
- **Tests:** the first plan opens the pane, once; not after it was closed in that tab; not in a tab out of view; not over the run; not for a session opened with a plan; the count on the button through a run; the switches in a saved agent, a draft and a session; a recipe's tab has no Plan button.
- **Lists kept by hand:** the pages' names in `test_agent_pages`, `test_agent_view`, `test_plan_page` and `test_saved_agents_view`.
- **Done when,** proposed: with the lower half folded by Run, the steps are seen being marked while the run works.
- **Triggers:** `module`, `string`, `page`.

### WP-414. The changes in the pane

- **What it builds:** the Changes panel and its button, with proposal l.
- **The panel, from the top:** **This Run** or **The Whole Session**; what the changes come to; the files, each with its state and counts; and under a file, opened, its diff in place. What commands and git changed is listed by name, as in the window.
- **One reading, two views:** the reading of `changes/diff` is taken out of `ChangesWindow`, so that the panel and the window ask and draw by the same code, and the once a second holds for both together.
- **It reads only while it is seen.** The count on the button comes from what the tab has already: the run's own file steps, and its line's totals once it has ended.
- **Open Changes** opens the window at the run shown. **Revert** and **Revert All** stay in the window, with what they say before they act.
- **Nothing changed:** a line says so. It names the newest run, and offers the whole session where that has changes.
- **In a recipe's tab** the strip has this button alone.
- **Tests:** a run that changes files while the panel is open; one run and the session; a file put back in the window; an answer too long to come whole; commands' changes; a session removed; a recipe's run; the window and the panel open at once, with one read between them.
- **Done when,** proposed: while an agent works, a file it has written appears in the panel and its diff can be read there, with no window opened.
- **Triggers:** `module`, `string`, `page`.

### WP-415. The tools in the pane

- **What it builds:** decision 5. The page's box moves as it is into the third panel, with the search, Tureen's tools, **Plan**, **Memory**, **Files and Commands** and the outside servers' groups.
- **The count** ("8/27") goes from the title to the button.
- **The words that name "the Tools page"** in the tab, in the two lines on why **Run** is off, are read again. Preferences has a **Tools** page too, so the new words must tell the two apart.
- **While Run is off for a file tool,** the line under the task is in the lower half and the switch now in the pane. Proposed: the line gets a button that opens the Tools panel.
- **Seven pages are left below:** Folders, Sub-agents, Skills, Models, Asking, Limits, Instructions.
- **Tests:** the switches through a draft, a session and a saved agent, unchanged; a server's group; the search; the button in the line; the two tests that hold six rows of tools in the lower half are rewritten for the pane.
- **Done when,** proposed: every tool can be switched with the lower half folded, and a saved agent opened before and after this package sends the same tools.
- **Triggers:** `string`, `page`.

### WP-416. The pages and the last checks

- **What the stop and look brought.**
- **`documentation/planning.md`:** "The Plan page" is written again as the Plan panel, with when it opens by itself.
- **`documentation/agents.md`:** how the tab is laid out, the table of its pages, the pane and its three buttons, and the files a run changed.
- **Read whole for the moved places:** `os-agent.md`, `mcp-client.md`, `skills.md`, `diagrams.md`, `recipes.md` and `chats.md`, whose list of keys gets Shift+F9.
- **The picture of an agent's tab** in the README shows the old layout. A new one is the user's to take.
- **CI on both architectures,** with `[arm]` on the last commit.
- **Triggers:** `page`.

## Stop and look

**After WP-415,** in a native window, with all three buttons there.

0. **End the old daemon first,** then build and install as before. **Narrow your window to about 1000 px once:** yours has 1599 saved, and the new default reaches new installs only.
1. **Open and close the pane** by its buttons and by Shift+F9, with the window at the left of the screen, near its right edge, tiled and maximized. Does the growth feel right?
2. **Give an agent a task of several steps.** Expected: the pane opens at its first plan, and the steps are marked as it works with the lower half folded.
3. **Close the pane, and give it a second task.** Expected: it stays closed.
4. **Look at Changes** while the agent writes files, and read a diff there.
5. **Switch tools on and off in the pane.** Is it the better place for them?
6. **Go to Chats and back,** then quit and start again.

**To say then:**

- Is 600 px right, and 1000 for the app?
- Do other pages of the lower half belong in the pane? The strip has room.

## Later, perhaps

- **More buttons.** The lead's two: **Sub-agents** (each one's state, steps and Stop) and **Usage** (cost, tokens, how full the context is), which stand under the timeline today and take its height. Not decided.
- **Chats with the pane:** their Tools page, their diagrams, their sources.
- **Comments on the plan in the pane,** not only in its window.
- **Approving a plan from the pane.** The card in the timeline stays the one place for now.

## Risks

- **Growing the window is not in Tureen's hands alone.** GNOME decides, other desktops may decide otherwise, and on Wayland Tureen cannot see whether the pane went past the screen's edge. The trial comes first for this.
- **A window that grows by itself** at the first plan may cover what lies beside it while the person works elsewhere. Closing the pane once in the tab stops it there.
- **The run is narrower than today** at the default width. Approval cards with a diff, tables and the lower half's seven titles are what may suffer.
- **The width saved and the width shown are now two things.** A fault there shows as a window that grows or shrinks from start to start.
- **Three columns of settings and state** on a small or maximized screen: at 1366 px, with the left sidebar at 300, the pane would leave the run about 420 px, so there it would lie over the run.
- **The switches are farther from the task.** A tool is switched in the pane and the folder chosen below, which one line on why Run is off has to bridge.

## Related

- [Development plan](README.md), [step 11](step-11.md) (the lower half as pages, and the layouts weighed), [step 12](step-12.md) (the Plan page), [step 17](step-17.md) (the changes window), [step 21](step-21.md) (the Plan page's order).
