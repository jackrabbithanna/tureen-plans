# Step 22: a pane beside the run

Begun as a plan on 2026-12-28. This page cuts step 22 of the [development plan](README.md) into packages, WP-412 to WP-416, WP-420 and WP-421 to WP-425. **The build has the user's word of 2026-12-28** ("You can proceed to step-22 after, and just commit to the step-21 branch and same PR #48 for CI tests"): after WP-417 to WP-419 of step 21, on the branch `step-21`. WP-412's trial is made, [with its result](#wp-412-the-pane-and-a-window-that-grows). WP-421 to WP-425 are the user's punch list of 2026-12-29. The next number is WP-426.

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
| [WP-420](#wp-420-what-the-user-changed-at-the-stop-and-look) | Plan and Memory first under Tools, compacting first on Limits, Skills in the pane, the app narrower and the pane wider | M |
| [WP-425](#wp-425-an-emptied-limit-is-kept) | A field emptied or changed is written when it is left, and says Unlimited only once it is | S |
| [WP-421](#wp-421-ask-a-question-under-tools) | **Ask a Question** under Tools, after the plan's and memory's switches | S |
| [WP-422](#wp-422-create-skill-on-by-default) | **Create Skill** on by default | S |
| [WP-423](#wp-423-sub-agents-models-asking-and-limits-in-the-pane) | Sub-agents, Models, Asking and Limits in the pane; Folders and Instructions left below | M |
| [WP-424](#wp-424-a-new-folder-at-write-without-asking-always) | A new folder at **Write Without Asking** always. **Not built, by the user's word of 2026-12-29** | |
| [WP-416](#wp-416-the-pages-and-the-last-checks) | The pages and the last checks | S |

**Order.** As numbered, but WP-420, asked for on 2026-12-29 at the stop and look, comes before WP-416, and so do WP-421 to WP-425, the punch list of the same day: WP-425 first, then as numbered. WP-413 to WP-415 each need WP-412. WP-415 comes after WP-413, which puts the plan's switches where WP-415 takes them from.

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

**The trial, made on 2026-12-28** (GNOME on Wayland, GTK 4.22.4, libadwaita 1.9, a screen about 2,500 px wide; the user ran the lead's window three times and said "This is working good IMO"; the script and its logs are in `/var/tmp/tureen-step21/trial22/`):

1. **It grows to the right,** the left edge where it was (the user's eyes). `set_default_size` was granted exactly and within a tenth of a second: 1000 to 1600 and back, ten times over, with the run at 702 px before and after.
2. **Where the right edge would pass the screen's,** GNOME moves the window to the left so that it stays on the screen (the user's eyes). Whether it moves back on closing was not looked at.
3. **Maximized,** the trial did not ask for more, and the pane took its room from the run (2,195 to 1,595 px). The window's default width stayed 1000 and it was 1000 wide again once restored. `Gdk.Toplevel`'s state names it (`maximized`, with `tiled` and the four `…-tiled`), so the window can know. **A half tile and full screen were not tried.**
4. **The window's growth is one step. With `Adw.OverlaySplitView` the run is not still on the way:** the pane slides in over about a quarter of a second, and the run was 1,360, then about 1,770, 1,400 and 1,360 px wide, so its text wraps twice. With the pane shown at once in a `Gtk.Paned` the run kept its width. The user found both good.
5. **The handle:** the split view has none, so a handle that drags needs a `Gtk.Paned` (or a handle of Tureen's own). The trial's own Paned opened at 360 px by a fault of the trial, so its drag was not judged.
6. **Learned by a fault of the trial:** a window cannot be made narrower than its content's least width. A label that did not wrap kept the first trial window 1,658 px wide, and closing gave back 215 px of 600. What closing gives back has to be read from the window afterwards, not assumed.

**So the growth is good, and the build goes on.** The user's word of 2026-12-28 is to build step 22 after WP-417 to WP-419, on the branch `step-21` and pull request 48, not on a branch of its own.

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

**As built, 2026-12-28 (`50b0e5c`; a fresh reviewer read the diff, and its findings were mended before the commit).**

- **`src/widgets/side_pane.py`:** `SidePane(content)` holds the content, the pane (a handle and the panels) and a strip of 46 px. A panel is one call, `add_panel(name, title, icon, widget)`; `set_count`, `show_panel` and `toggle` are there. `PaneState` is what the tabs of a window share: open or closed, and the width. With no panel there is no strip, and the key does nothing: **nothing of the pane is seen in an agent's tab until WP-413.**
- **A layout of Tureen's own,** neither `Gtk.Paned` nor the split view: a Paned cannot lie over its content, and the split view has no handle, slides, and would add the pane to the window's least width. The pane is shown at once, so the run does not wrap twice.
- **The pane lies over the run** where the run would have less than 480 px or less than its own least width (489 px in English, 524 in German, with the lower half open). A pane is never given less than its panel's least width; what does not fit is clipped.
- **The handle** is a separator that takes the focus: dragged, or moved 16 px a press by the arrow keys, it keeps the pane at 360 px or more; its name is "Side Pane Width".
- **The window's side:** `window_state.PaneRoom` is the arithmetic, without GTK (`tests/test_pane_room.py`, **added to `tests/run_core.py`**); `TureenWindow._pane_moved` is the one place that widens and gives back. It takes no more than the screen has, and nothing while maximized, tiled, in full screen or at 800 sp or less. Half a second after asking it reads the width the window really has and corrects its figure. The width saved is always the one without the pane (`WIDTH_KEY`, no longer bound straight). A window that is closing no longer writes it.
- **The left sidebars of all four sections are held at one width** while the pane is open.
- **Closing the last agent's tab with its pane open gives the width back;** the pane stays remembered as open.
- **Keys:** `side-pane-shown` (false) and `side-pane-width` (600, at least 360); `window-width` defaults to 1000. **Strings:** "Toggle Side Pane" (the shortcuts window, Shift+F9) and "Side Pane Width".
- **How a test sees the growth:** by the size asked for (`get_default_size`) of a window that is not shown; tiled and full screen are stood in for by a surface with that state. Nothing of it was seen on GNOME but the trial.

**Measured at the new default width** (the plan has the switcher at about 704 px; the editor's margins leave 680):

| Titles of the lower half, each at its own width | English | German |
| --- | --- | --- |
| Today's nine, with the count in "Tools: 25/42" | 831 | 962 |
| The seven that will be left | 645, fits | 731, 51 too many |

- **Each title is at its own width since this package** (`homogeneous=False`), as proposed. As wide as the widest, nine need 1,101 px and seven 857 (German 1,227 and 955).
- **The agent's row** is 86 px high (two lines) at 680 px, one line at 956, and 160 px at 456.
- **An approval card's** least width is 376 px; its six buttons take 132 px of height at 480 px in both languages, and stand one to a line at 440 in German and 400 in English. So 480 px for the run holds.

**Held for the stop and look,** [with the other questions](#stop-and-look): a pane opened while maximized is not widened for once the window is restored; closing never makes the window narrower than it was at opening; a window narrowed by hand on another section; the German titles.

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

**As built, 2026-12-28 (`e864b33`).**

- **The panel** is one call in `agent_view.py`: `side.add_panel('plan', _('Plan'), 'tureen-plan-symbolic', page_scroller(self.plan_page))`, not made in a recipe's tab. `PlanPage` keeps its name; `count()` ("2/5", empty with no steps or all done) replaces `title()` and goes to `side.set_count`. A new icon, `tureen-plan-symbolic`.
- **The switches** are `PlanPage.list`, a group the tab places on the Tools page between Tureen's tools and **Memory**.
- **The pane opens by itself** in `AgentTab._plan_begun`, called from the run's events at the orchestrator's first steps or the document's first version. `_plan_awaited` says whether the first plan is still to come: true in a new tab; unknown in an opened session until `sessions/plan` and `sessions/planDocument` are read, and false where they show a plan, versions or an approval; used up at the first plan whether or not the pane opened.
- **That the person closed the pane in this tab** is `SidePane.dismissed`, set by its button or Shift+F9 there, not by a close made from another tab.
- **Room beside the run** is asked first: `TureenWindow.pane_fits`, `SidePane.fits` and `PaneRoom.grows` count what the window would widen by; where the pane would lie over the run it stays closed.
- **Errors:** `GuardPanel` has a signal `overridden` (key, words), so a refused **Plan first** is said on the panel (`PlanPage.say`) as well as on its row. **Plan Again**'s error is said on the panel only. **Before this package it was shown nowhere,** only logged, though the docstring said otherwise.
- **The plan's heading may be narrower** (`timeline.PlanDrawing`): the panel needed 364 px and now fits in 360.
- **No string added;** `Plan {done}/{count}` left the catalogues. Shift+F9 is on `documentation/chats.md`.
- **A gap left:** where an opened session's only earlier plan was a checklist the agent has cleared, `sessions/plan` says none, so the next plan counts as the first and may open the pane.
- **A test proved wrong by the narrower window:** `test_a_session_s_tab_is_split_half_and_half…` now uses a 1000 px window with the sidebar hidden; the agent's row wraps at the old width and the editor needs more than half.
- **The user's pages still say "the Plan page"** in many places; left to WP-416.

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

**As built, 2026-12-28 (`e5ba97c`).**

- **`src/widgets/changes_reading.py`:** `ChangesReading`, the one reading of `changes/diff`, one for each `AgentRows`; `ChangesView`, what the window and the panel share (the two scope buttons, the answer drawn, a file's lines or why none are shown, the names under "Changed by a command…"); `FileWords`, a file as both list it.
- **`src/widgets/changes_panel.py`:** `ChangesPanel`, from the top **This Run** or **The Whole Session** with **Open Changes**, the totals, the files as expanders (`ChangedFile`) with the diff in place, and what commands or git changed. A diff scrolls by itself past 420 px.
- **`changes_window.py`** lost its own reading and the shared drawing (531 lines to 340); it is a `ChangesView` and can be opened at the whole session.
- **Seen and read:** a view joins the reading as it is mapped and leaves as it is unmapped, so the panel reads only with the pane open at it in the tab in view. While a run works one put-off read serves every view, at most once a second for all; a scope two views show is asked for once and both get the same answer; a file left out of a long answer is asked for once for both. Opening a view, changing its scope or choosing a run reads at once for that view; something put back, or a connection made again, for all.
- **Where the window shows another run than the panel,** one read holds two `changes/diff` calls.
- **The count** is the newest run's number of files, with no call (`RunChanges.count`): while it works, the distinct paths its `write`, `edit` and `export_diagram` calls that ended well name; once it has ended, the figures its line has read, with what commands or git changed. A `write` that found the file already as asked counts until the run ends.
- **This Run in the panel is always the newest run,** and follows a new one. **Open Changes** with The Whole Session shown opens the window at the whole session.
- **The panel reads each time it comes into view,** also on going back to a tab. The reading listens for the session's removal until the tab closes; the window used to, only while open.
- **Least width:** 207 px in English with files open, at most 283 px (Greek) in the 14 languages; the two scope buttons may now shorten their words, in the window too (Italian needed 367).
- **Strings:** "Open Changes" and "Show the Whole Session". A new icon, `tureen-changes-symbolic`. **Show Changes** left **More Actions**; the Activity window keeps its own.
- **Nobody has seen the panel on GNOME** or heard it with a screen reader.

**Two tests of `test_agent_pages` failed on CI after WP-413** (`0c507ab`, x86): the agent's row wraps at the default width, so **Thinking** stands under the model (mended, `1563b5d`: the test asks for a 1400 px window), and with a long saved agent's name chosen it is two lines high in the 1374 px window of the six-rows test, which WP-415 rewrites.

### WP-415. The tools in the pane

- **What it builds:** decision 5. The page's box moves as it is into the third panel, with the search, Tureen's tools, **Plan**, **Memory**, **Files and Commands** and the outside servers' groups.
- **The count** ("8/27") goes from the title to the button.
- **The words that name "the Tools page"** in the tab, in the two lines on why **Run** is off, are read again. Preferences has a **Tools** page too, so the new words must tell the two apart.
- **While Run is off for a file tool,** the line under the task is in the lower half and the switch now in the pane. Proposed: the line gets a button that opens the Tools panel.
- **Seven pages are left below:** Folders, Sub-agents, Skills, Models, Asking, Limits, Instructions.
- **Tests:** the switches through a draft, a session and a saved agent, unchanged; a server's group; the search; the button in the line; the two tests that hold six rows of tools in the lower half are rewritten for the pane.
- **Done when,** proposed: every tool can be switched with the lower half folded, and a saved agent opened before and after this package sends the same tools.
- **Triggers:** `string`, `page`.

**As built, 2026-12-28 (`bc6c86f`).**

- **The panel** is `AgentTab.tools_panel`, the same box in the same order in a scroller, registered third with `side.add_panel('tools', _('Tools'), 'tureen-tools-symbolic', …)`. A new icon, a wrench. The count ("25/42", empty until the tools are read) is `_count_tools`.
- **A recipe's tab has no Tools button:** the source made the page there but never placed the pages in the tab, so it had no Tools page before either. It keeps **Changes** alone.
- **While a tab loads or closes** the panel is made insensitive itself, as the lower half is; it used to be so as a part of it.
- **The words** are "under Tools in the side pane", in the two lines on why **Run** is off and in a third the brief did not name, on the Folders page: "Memory is off for this agent: … Turn it on with the switch Memory under Tools in the side pane."
- **Show Tools** is the button at the end of the line under the task, shown only with the two lines that say to switch the file tools off. It opens the panel at its top and never closes the pane; **Files and Commands** is further down, after Tureen's tools, Plan and Memory.
- **Measured:** the panel's least width is 130 px in English and 134 in German, the handle with it. The seven titles left below need 645 px in English and 731 in German of the 680 there are, as WP-412 found. The line with its button is 34 px high at 680 px in English and 47 in German.
- **The two six-rows tests** keep the 1374 by 1047 window and now hold that the panel has the tab's whole height and the sixth row is wholly in view under the search, unscrolled. They do run on this machine's Broadway, which the lead's brief had wrong.
- **A test left wrong by WP-414** (`test_side_pane`, the strip's buttons in an agent's tab) is mended here; it was red on CI for `e5ba97c`.
- **New:** `tests/test_tools_panel.py`, four window tests.

### WP-416. The pages and the last checks

- **What the stop and look brought.**
- **`documentation/planning.md`:** "The Plan page" is written again as the Plan panel, with when it opens by itself.
- **`documentation/agents.md`:** how the tab is laid out, the table of its pages, the pane and its three buttons, and the files a run changed.
- **Read whole for the moved places:** `os-agent.md`, `mcp-client.md`, `skills.md`, `diagrams.md`, `recipes.md` and `chats.md`, whose list of keys gets Shift+F9.
- **The picture of an agent's tab** in the README shows the old layout. A new one is the user's to take.
- **CI on both architectures,** with `[arm]` on the last commit.
- **Triggers:** `page`.

### WP-420. What the user changed at the stop and look

**Asked for on 2026-12-29,** in the user's words: "Move the 3 Plan/memory selectors to top of Tools list. Compact settings to the top of "Limits". Move skills as a 4th icon of the new right sidebar. Can make the application narrower and the sidebar a little wider by default."

- **Plan and Memory first under Tools.** The groups **Plan** (**Plan tool**, **Plan first**) and **Memory** stand at the top of the Tools panel; under them the search, directly over the tools it filters, then Tureen's tools, **Files and Commands** and the outside servers' groups. The lead's reading of "top of Tools list": the search filters only the tools, so it stays next to them.
- **Compacting first on Limits.** The group of the summary's settings (Autocompact, the summary's model, what is kept) is the first on the tab's **Limits** page. Preferences keeps its own order: the user named the tab's page.
- **Skills in the pane.** The Skills page is the fourth panel, after Tools, with a button of its own; six pages are left below: Folders, Sub-agents, Models, Asking, Limits, Instructions. A recipe's tab has no Skills page today and gets none.
- **The widths.** The app's default width is 900 px (was 1000) and the pane's 680 px (was 600): 1580 px with the pane open, about as before. The lead's figures, the user gave none; "the sidebar" is read as the pane at the right. The pane's least width stays 360 px and the run's 480.
- **Measured again at 900 px:** the six titles left below, the agent's row, the line on why Run is off, in English and German.
- **Tests:** the panel's order; the page's order; the fourth button and the six pages; a saved agent, a draft and a session keep their skills; the new defaults and that the arithmetic of the window's width holds with them.
- **Done when:** the four are seen in a native window, and a saved agent opened before and after sends the same tools and skills.
- **Triggers:** `string`, `setting`, `page`.

**As built, 2026-12-29 (`6329c86`).**

- **The Tools panel's order** is Plan, Memory, the search, Tureen's tools, **Files and Commands**, the servers' groups.
- **`session_guards.LIMITS`** has `SUMMARY_LIMITS` first and the rest in Preferences' order; `settings_registry.LIMIT_ROWS` is unchanged. Nothing else reads the order of `LIMITS`.
- **Skills** is the fourth panel (`AgentTab.skills_panel`, icon `tureen-skills-symbolic`), with no number under its button, as the page showed none; insensitive while the tab loads or closes, as Tools is; none in a recipe's tab. Its caption "This folder" may now shorten, or a row in Greek would need 363 px.
- **The widths** are 900 and 680 in the schema, `window.ui` and `PANE_WIDTH`.
- **One string changed:** "Nothing chosen. A choice is kept for a folder under Skills in a tab’s side pane."
- **The test of Thinking beside the model** uses the file's sized window (1374 px), where the row is one line; the lead's 1400 px wait never ended on X11, which keeps some of a window's width for its frame.

**Measured in a 900 px window, the pane closed** (the tab has 675 px, the run 629, the editor 605):

| | English | German |
| --- | --- | --- |
| The six titles need, of 605 px | 573, fits | 659, 54 too many |
| The agent's row | 86 px, two lines, **Thinking** under the model | the same |
| The model's drop-down | 72 px | 72 px |
| The line on why Run is off, with **Show Tools** | 47 px high | 63 px |
| The Tools panel's least width | 130 px | 134 px |
| The Skills panel's least width with a skill at **Always Loaded** | 251 px | 253 px (Greek 280) |

- **The pane opens by itself at a first plan only on a screen of about 1440 px or more** (1475 in German): the grown window leaves the run 329 px on a 1280 px screen and 415 on 1366, of the 489 it needs. At 1000 and 600 it took about 1385 px.
- **With the desktop's text enlarged by 12.5% or more,** 900 px is at or under the 800 sp at which the left sidebar folds and the window is not widened; at 1000 px that began at 25%. By arithmetic, not tried.

### The punch list of 2026-12-29

**The user's words:** "Default folder permission to "Write Without Asking" when chosen. Maximum turns default to Unlimited. "Ask a Question" to Tools page, under Plan selectors. "Create Skill" tool on by default. Move Sub-agents, Models, Asking, Limits to the right sidebar pane with icons in the right vertical stack for each." Cut into WP-421 to WP-425 by the lead, as asked ("Organize as you see fit into packages on the current step").

### WP-425. An emptied limit is kept

**Why.** **Maximum turns** has been Unlimited by default in the window since WP-410. The user had a stored 50, emptied the field, and found 50 again after a restart. **The cause, confirmed by the user on 2026-12-29:** a field that may be emptied is written only on Apply (the tick at the row's end, or Enter), but the dim word "Unlimited" appears the moment the field is emptied, so the value looks set; closing drops the edit unsaid. The user's word on the mend: "I like your "mend" proposal".

- **Written when left.** An edit of such a row not yet applied is written when the row loses the focus and when its page, dialog or tab closes, as a spin row's unsettled edit already is (`SettingRow.flush`). This holds for every row of the kind: the limits, the budget, the run time, text and lists.
- **The dim word only for a stored value.** "Unlimited" (and each other word for an empty value) shows for a value that is stored empty, never for an edit still waiting.
- **A value the descriptor refuses is not written;** the row says why while it is open.
- **Tests:** a session's Limits row and a Preferences row, each emptied and left, emptied and closed, read back from the store; an edit refused; the dim word before and after.
- **Done when:** the field emptied and the window closed, the limit is Unlimited at the next start.
- **Triggers:** `page` where a page says how a value is applied.

### WP-421. Ask a Question under Tools

- The switch **Ask a Question** (`ask_user`) leaves the head of the **Asking** page and stands in the Tools panel under the plan's switches and **Memory**, over the search.
- Every line that says where the switch is gets new words, in all 14 catalogues.
- **Tests:** the panel's order; the switch turns `ask_user` on and off in a draft, a session and a saved agent as before.
- **Triggers:** `string`, `page`.

### WP-422. Create Skill on by default

- `create_skill` joins the tools the built-in **Agent** has by default (`presets`): a new tab, a new saved agent, a draft.
- **What is stored stays:** a session, a saved agent or a draft that holds its tools keeps them. **Small Model** and recipes never have it.
- **Installing a skill is still asked every time,** whatever the settings say.
- **The lead's choice, for the user to change:** the same default for `tureen run` and for a run an MCP client starts, since the preset is one.
- **Tests:** the presets' defaults and the lists of default tools kept by hand; the tool offered only where the run is offered skills and its model calls tools, as today.
- **Triggers:** `page`; `string` if a line says it is off by default.

### WP-423. Sub-agents, Models, Asking and Limits in the pane

- **Four more panels** after Plan, Changes, Tools and Skills, in the user's order: Sub-agents, Models, Asking, Limits, each with an icon of its own and no number. Eight buttons stand in the strip.
- **The lower half keeps two pages:** Folders and Instructions.
- **The line of the guardrails' error** stays over the lower half, with a way to the panel it speaks of.
- **Every link and line that names one of the four pages** leads to its panel.
- **A recipe's tab is unchanged:** it shows none of these pages today.
- **Measured:** the strip's eight buttons against the tab's least height; each panel at the pane's least width of 360 px; English and German.
- **Tests:** the eight buttons and the two pages; each panel shown by its button and by what led to its page; a draft, a session and a saved agent keep and send the same values.
- **Triggers:** `string`, `page`.

### WP-424. A new folder at Write Without Asking, always

**Not built.** Asked on 2026-12-29 at what level a newly chosen folder should be granted, the user chose "Leave as it is": WP-410's rule stands, and nothing is built. What was weighed:

- **Today (WP-410):** a folder chosen in the window is granted at **Write Without Asking** only while **Writing files** resolves to Allow Without Asking; else at **Ask**.
- **The user's item, as the lead reads it:** the condition goes, and a chosen folder is always granted at **Write Without Asking**.
- **What follows:** a person who set **Writing files** to ask is not asked in a new folder, since the folder's level wins. The question that grants the folder names the level.
- **Kept at Ask:** the home folder, and a terminal's grant for one run.
- **If the user saw Ask on a folder granted before WP-410,** nothing is to build: its level is kept, and **Folder Settings** changes it.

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

**Asked on 2026-12-28 after WP-412, and held for this stop and look by the user's word** ("Pose these questions again when enough is built for me to test and see"):

- **The lower half's titles at 1000 px.** Each title is at its own width since WP-412. The seven that are left fit in English (645 of 680 px) and are 51 px too wide in German (731). Is that good enough, or should the titles be shorter, or the default wider?
- **A pane opened while the window is maximized, then the window restored:** it comes back at its old width and is not widened, so the pane lies over the run until it is closed. Should the window widen as it is restored?
- **The window narrowed by hand while the pane is open:** closing the pane never makes the window narrower than it was as the pane opened (opened at 1000, narrowed to 1500, it closes to 1000 and not 900). Is that what you expect?
- **The window narrowed by hand on another section while the pane is open** (found by the reviewer of WP-412): with the pane open at 1600, you go to Chats and narrow the window to 1200. The width saved is still 1000, so the next start opens at 1000, and back on Agents the pane lies over the run. It follows from "leaving the Agents section leaves the window as it is" and "the saved width is the one without the pane". Is that acceptable?
- **The shortcuts window lists Toggle Side Pane (Shift+F9)** from WP-412 on.
- **The agent's row at the default width** is two lines: **Thinking** stands under the model, whose drop-down is 72 px wide there (seen in a test, 1000 px window, English). Acceptable, or should the row be laid out otherwise, or the default be wider?
- **Since WP-420 (900 and 680):** the pane opens by itself only on a screen of about 1440 px or more; and with text enlarged by 12.5% the app's default is at the width where the left sidebar folds. Are 900 and 680 the figures you want?
- **A new agent's tab at the default size, 900 by 800,** has little height to spare: the lower half's least height is 322 px of the 338 that are half the tab on the test display (the agent's row is two lines, 86 px), and more than half on CI's display, where the tab did not begin half and half (`test_run_folds_it…`, CI on `6329c86`). So at 900 px the run begins with less than half. Wider, taller, or acceptable?
- **The working folder's trust level stands twice** on the Folders page since [WP-419](step-21.md#wp-419-a-folders-settings-from-the-agents-tab): in the drop-down and on the line with **Folder Settings…**. Keep both?
- **Still open from the Undo run:** should one **Allow for This Run** settle every waiting card of a folder?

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
