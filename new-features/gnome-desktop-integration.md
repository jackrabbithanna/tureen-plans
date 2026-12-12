# GNOME desktop integration

Design written on 2026-11-25. Nothing is built yet. **As built in step 4 (2026-12-04):** phase 1 is built; see [As built in step 4](#as-built-in-step-4-2026-12-04). The shared parts (tools, policy, runs, the runtime) are described in [New features: shared architecture](architecture.md).

**One project.** This plan is one of seven that share an engine. A decision made here can change the other six, and a decision made in them can change this one. Read and revise it together with [the shared architecture](architecture.md), which lists [which decision touches which plan](architecture.md#how-the-decisions-connect).

## Summary

Tureen is a GTK 4 and libadwaita app, but the desktop knows little about it beyond its launcher. The desktop file has `DBusActivatable=true` and a D-Bus service file that runs `tureen --gapplication-service`; there are no notifications, no desktop actions, no search provider, no file types and no D-Bus interface of its own.

This plan lists what could be added, in order of value for cost. Most items are small frontends on the shared engine: they start a run, or they read a run's [events](architecture.md#runs-and-events). Two of them, notifications and the D-Bus interface, are things the other plans rely on.

## Compatibility target

Everything here must work on **GNOME 50**, the release in Ubuntu 26.04, even though the Flatpak manifest uses the GNOME 51 runtime. Tureen uses little GNOME-specific code today, and this plan is where most of it would arrive, so each item states what it depends on:

| Depends on | Items | Note |
| --- | --- | --- |
| GLib and GTK only | notifications, desktop actions, open with, session links, background hold | No GNOME version concern. |
| GNOME Shell D-Bus interfaces | search provider | `SearchProvider2` is long established. |
| Portals | background permission, global shortcuts | Confirm that GNOME 50's portal backend offers each one; where it doesn't, the feature needs a fallback that works without it. |
| GNOME Shell internals | Shell extension | Tied to each Shell release; the strongest reason to leave it last. |

Newelle and Alpaca, the two apps most like Tureen, both build on the GNOME 50 runtime and need libadwaita 1.7, so the target is one that apps of this kind already ship on.

### Portals and a native install

Portals were designed for sandboxed apps, and a program installed with Meson is treated differently by several of them (from the portal sources; see [Reference projects](references.md)):

| Portal | For an unsandboxed app |
| --- | --- |
| File chooser | Returns real paths, not document-portal paths. |
| Background | Permission is given without asking. Setting a status message is refused. Autostart needs an app id. |
| Global Shortcuts | Refused outright if the caller has no app id. |
| Screenshot | A call without an app id is asked about once for all such apps together. |
| Notification | No permission check. Buttons named `app.*` are delivered as application actions. |

An unsandboxed app gets an app id either from how it was started (the desktop environment's naming of its process group) or by registering one through a registry interface added in portal release 1.19.4, which its own documentation says may be removed later. So on a native install, Global Shortcuts and autostart depend on Tureen being launched from its desktop file or on that registry.

What the portal sources can't tell: which portals GNOME 50's own backend implements and at what version, and which portal release Ubuntu 26.04 carries. Both need checking on a GNOME 50 machine before any portal item is relied on.

An item that can't work on GNOME 50 is either given a fallback or left out. Native packages on Ubuntu use the system's libraries, so this is tested on a GNOME 50 system, not only in the Flatpak.

## Candidates

| # | Integration | What the user gets | Cost | Needs |
| --- | --- | --- | --- | --- |
| 1 | **Notifications** | "Approval needed" with **Approve** and **Open** buttons; "Run finished"; a reply that completed while the window was in the background. | Low | `app.` actions |
| 2 | **Desktop actions** | Right-click the launcher: New Chat, New Decision, New Image, New Conductor. | Low | `app.` actions |
| 3 | **Open and share** | "Open with Tureen" for images, text and PDF files: a new chat with the file attached, or import into a collection. | Low | file handling in `TureenApplication` |
| 4 | **Session links** | `tureen://session/ID` opens that session; used by notifications, search results and the command line. | Low | a URI handler |
| 5 | **Background running** | Closing the window during a run lets the run finish, in the daemon; a notification says when it has. Nothing else runs with no window, and nothing starts at login. | Low for the window | the daemon |
| 6 | **Search provider** | Typing in the Activities overview finds chats by title and content; Enter opens one. | Medium | a D-Bus object, fast start |
| 7 | **D-Bus interface** | Application actions other programs and scripts can invoke: new chat, quick ask, open a session. Not a way to drive the engine; that is the daemon's socket. | Low | `app.` actions |
| 8 | **Quick ask** | A keyboard shortcut opens a small window: type, read the answer, dismiss or continue in a full chat. | Medium | the Global Shortcuts portal |
| 9 | **Files extension** | "Ask Tureen about this file" in the Files context menu. | Medium, separate package | 3 |
| 10 | **Desktop tools** | The agent can notify, open a file or link, and read or set the clipboard. | Medium | the tool layer |
| 11 | **Shell extension** | A panel indicator showing running work; quick ask from the panel. | High, separate project | a way to ask the daemon what is running |

### 1. Notifications

`Gio.Application.send_notification` with actions. Three events are worth one:

- A run that is waiting for an approval (a stretch that ended with AG-UI's `interrupt` outcome), when the tab is not in view. This matters most: a run waiting unseen for approval looks like a hang.
- A run that has finished (reached one of A2A's terminal states), for runs longer than a few seconds when the window is unfocused.
- An ordinary chat, decision or image reply finishing while the window is unfocused. Optional, off by default.

Buttons named as application actions are delivered through the standard `ActivateAction` call, with or without the notification portal, which is one more reason for the `app.` actions below. Newelle and Alpaca each send one kind of notification and neither gives it a button or opens the right chat when clicked.

The **Approve** button answers through the same path as the card. **Decided on 2026-11-27: there is no Approve button. The notification offers Open, for every risk class, and nothing on the session bus approves or changes policy:** no application action, no D-Bus method, no search result. An application action can be invoked by any program on the session bus, which an uncontained command reaches, so an approving action would let a model's command approve its own paid call. It costs one click ([C38](decisions/process-model.md#c38-telling-a-frontend-from-a-command-the-agent-started)). For `write` and `execute` calls the notification offers only **Open**, since a diff or a command should be read before it is approved.

### 2. Desktop actions and `app.` actions

Desktop actions, notification buttons and D-Bus activation all invoke **application** actions. Today the actions for new tabs are window actions (`win.new_chat_tab`, `win.new_decision`, …) set up in `TureenWindow`. Each needs an `app.` counterpart that presents the window and forwards to it. This small change is the base for items 1, 2, 4 and 7.

### 3. Open and share

`MimeType=` in the desktop file and `HANDLES_OPEN` on the application. An image opens a new chat with it attached; a PDF or text file asks whether to attach it or import it into a collection. GNOME has no system share sheet for apps to register with, so "Open with" is the route.

**Decided on 2026-12-06:** images, PDF, plain text and Markdown; Tureen is offered under "Open With" and is never the default ([WP-205](development/step-8.md#wp-205-open-with-images), [WP-206](development/step-8.md#wp-206-open-with-documents)).

### 5. Background running

**Settled on 2026-11-27,** by B10 and the [process model](architecture.md#process-model). Tureen does not start at login, and nothing lingers once work is done. But a run in progress is allowed to finish after the window closes.

The window does not have to hold itself open for this, as an earlier draft had it. The run is in the daemon, not in the window's process. When the window closes, the daemon has no client left; it finishes the runs in progress, sends a notification for each, and exits. With no run in progress it exits after a few seconds.

What the window does:

- **On closing during a run,** it says the run will carry on and offers to stop it instead. Alpaca's dialog is a good model: Cancel, Hide, or Close and stop the work. Here the middle choice is simply "Close": there is no hidden window.

  **Noted on 2026-12-06:** built in WP-56, with the words Cancel, Stop and Quit, Quit. Those stand.
- **On opening,** it attaches to the daemon and shows any run still going, caught up from the run's stored events.

Open:

- **A run that needs approval with no window.** Proposed: a notification whose action opens the window on the approval card, and a time limit after which the run is interrupted (five minutes unless changed; decided on 2026-11-27). See [Process model](decisions/process-model.md#pm7-the-daemons-life).
- **Background Apps and the Background portal.** In the Flatpak the daemon is a process in one of the app's instances, which stays alive while it runs ([D10 results](experiments/d10/results.md)). Whether GNOME lists it under Background Apps, and whether the Background portal has to be asked, has not been measured (D12).

Starting at login is not wanted. It would have served scheduled recipes and an HTTP [MCP server](mcp-server.md#http) that is always there; both now work only while Tureen is in use.

### 6. Search provider

GNOME Shell calls `org.gnome.Shell.SearchProvider2` on a D-Bus object the app exports, found through a file in `share/gnome-shell/search-providers/`. The database already has full-text indexes over titles and messages (`title_search` and `message_search`, used by `history.py`), so results are one query.

Two things to settle:

- **Start time.** The Shell activates the provider over D-Bus to ask it, and expects an answer quickly. The provider reads the database itself, read-only, and does not start the daemon or build the window. Whether it is the app started through `--gapplication-service` or a small separate process is a matter of which starts faster.

  **Decided on 2026-12-06:** both forms are measured first ([WP-200](development/step-8.md#wp-200-measurements)); a small process of its own unless the application's form is clearly faster. **Proposed:** its name is `io.github.jackrabbithanna.Tureen.SearchProvider`, under the application's id.
- **Privacy.** Message text would appear in the overview as the user types. The user can switch a provider off in Settings → Search; Tureen's is off until switched on in Tureen's Preferences (decided on 2026-11-27). Decided on 2026-11-27: it searches titles only, with a switch in Preferences to search message text too. With the switch on it searches what the user and the model wrote, never tool results or thinking, and a result is the session's title with a short snippet beneath.

A further result, "Ask Tureen: *query*", could open quick ask with the text filled in. Alpaca does this.

**Decided on 2026-12-06:** not built. The provider returns the sessions the sidebar lists, only ([decision 2](development/step-8.md#decided-on-2026-12-06)).

Alpaca's provider is the one working example read, and shows what to avoid as well: it is a separate small process (good), but it returns nothing for the first letters typed and only answers once the query is refined, it starts the whole app in the background to list chats, and its fallback for opening a result uses an option the app doesn't have. A provider here reads the database directly, read-only, and answers the first query. Decided on 2026-11-27: it checks the database's version first and returns nothing when it is not the one it was built for. It is the one reader beside the daemon's single writer; it never migrates the database, and gives no results if the schema is newer than it knows.

**My reading on 2026-12-06** of the two phrasings above: the version must be equal to the reader's own; newer or older, it returns nothing. A package that raises the schema's version changes the reader's number with it.

### 7. D-Bus interface

**Reduced on 2026-11-27 by the [process model](architecture.md#process-model).** An earlier draft had an interface on `io.github.jackrabbithanna.Tureen` that mirrored the engine (`StartRun`, a `RunEvent` signal, `AnswerApproval`, `StopRun`), plus a hand-off for commands with their own engine (`RequestApproval`, `SessionChanged`). None of it is built:

- The engine is in the daemon and is driven over the daemon's socket, by the window and by every other client. A second way in over D-Bus would be a second protocol to keep in step. D-Bus is also poor at streaming and at images.
- The hand-off existed because a command had its own engine. It no longer has. An approval a command needs reaches the window as an ordinary request from the daemon, and a session a command wrote reaches it as an event.

What D-Bus keeps is what GApplication gives for nothing: **application actions** on the existing name, invoked by desktop actions, notification buttons, a key binding, or `gapplication action`. They open things in the window (a new chat, quick ask, a session by id). They do not start runs.

A program that wants to start work in Tureen uses the [command line](tureen-cli.md) or the [MCP server](mcp-server.md). See [Engine interface and protocol](decisions/engine-interface-and-protocol.md#ep9-what-is-left-for-d-bus).

### 8. Quick ask

A small undecorated window with a prompt and a streamed answer, using the default host and model from settings. **Continue in Tureen** turns it into a normal chat; until then nothing is stored, as in Alpaca's quick ask. It is an ordinary window: Newelle's floating overlay uses layer-shell, which GNOME does not support, and needs an X11 fallback there. It is opened by an `app.quick-ask` action, bound to a key either through the Global Shortcuts portal, if GNOME 50 offers it, or by the user adding a custom shortcut in Settings that runs `gapplication action io.github.jackrabbithanna.Tureen quick-ask`.

**Decided on 2026-12-06** ([step 8](development/step-8.md#decided-on-2026-12-06)). The model is a setting, `quick_ask.model`, falling back to the default model; the small picker writes it. "Nothing is stored" becomes: the exchange is a session no list or search shows, deleted when quick ask closes and swept when the daemon starts; Continue makes it an ordinary chat. The key is a documented command first, `tureen quick-ask` (**proposed**) or the `gapplication` line; the portal is tried on the user's desktop with their go-ahead and built only if it works ([WP-211](development/step-8.md#wp-211-the-global-shortcuts-portal-a-trial)).

### 9 to 11. Separate packages and later work

- A **Files extension** is a nautilus-python script installed outside the app. It can't ship in the Flatpak, so it would be a separate small package that calls item 3.
- **Desktop tools** are a tool source like any other (`tools/desktop.py`): `notify`, `open`, `clipboard`. They are useful to the [OS agent](os-agent-computer-tools-use.md) and safe by comparison with `shell`. Screenshots and input control are in that plan.
- A **Shell extension** is JavaScript, reviewed and versioned for each GNOME Shell release. It is a project of its own and is listed for completeness.

## Lessons from other projects

From Newelle and Alpaca; file paths are in [Reference projects](references.md).

- **Reaching the running app fast.** Newelle's launcher, before importing anything heavy, calls `ActivateAction` on the running instance over D-Bus and exits. A key bound to `tureen quick-ask` then responds at once. This needs only the `app.` actions, not a custom interface.

  **Noted on 2026-12-06:** `tureen quick-ask` did not exist when this was written. It is **proposed** as the one word the launcher sends to the window besides a link.
- **Use what GApplication gives.** Alpaca runs with default flags, parses its arguments itself, and forwards them to the running instance through its own D-Bus service built on an unmaintained library. `HANDLES_COMMAND_LINE` and application actions do the same with nothing added. Newelle uses them.
- **No custom interface until one is needed.** Newelle has none and gets by on actions. This is now Tureen's position too: what actions can't carry, starting a run with arguments and streaming its events, goes over the daemon's socket and not over D-Bus.
- **A whole app without a display.** Newelle has a headless mode: the same controller on a plain `GLib.MainLoop`, so code that delivers results through `GLib.idle_add` works unchanged. This is the [runtime](architecture.md#runtime) these plans propose, shown working.
- **Portals from Python.** It calls the Screenshot and ScreenCast portals over plain Gio D-Bus, from a worker thread with its own main context. No helper library is needed.
- **A quick window can borrow the main one's chat.** Its mini window moves the live chat panel out of the main window and back. For [quick ask](#8-quick-ask) that is an alternative to a second, simpler view.
- **What it doesn't have.** No background running, no search provider, no notifications beyond "action required". Closing the window quits, after asking if work is still running. Its floating voice window uses layer-shell, which GNOME's compositor doesn't offer, so on GNOME it falls back to X11.
- **A local control API is a liability.** Its optional HTTP interface for outside control has no token by default and accepts requests from any web origin, while offering the settings (keys included), answers to approval prompts, and extension upload. With it on, a web page in the user's browser could most likely read the keys and run code. This is the reader's conclusion from the source, not something tested. It is the case for keeping the daemon's socket in a folder only the user can enter, and for the rules in [MCP server](mcp-server.md#transports).
- **Translations and accessibility slip quietly.** About three quarters of its strings are missing from its translation template, and one accessible label is set in the whole app. Tureen's `test_i18n` guards the first; new custom widgets (timeline rows, approval cards) need accessible labels and a test for them.
- **Neither app uses the Global Shortcuts portal.** Both leave the user to bind a command in Settings. That should be the documented baseline, and the portal an improvement where it works. **Tried and built on 2026-12-11** ([WP-211](development/step-8.md#wp-211-the-global-shortcuts-portal-a-trial), [results](experiments/wp211/results.md)): on GNOME 50 a native Tureen that tells the host registry its id is given a session, the desktop's dialog binds the key, and the key arrives with an activation token. A new session must ask again, which the desktop answers with no dialog. The key reaches Tureen only while it runs, so the command stays the baseline. Not tried in the Flatpak.

## Flatpak

Notifications, desktop actions, file opening, the search provider and the application's own D-Bus name all work in the sandbox as it is. Global shortcuts go through a portal. Whether the daemon finishing a run after the window closes needs the Background portal is not yet measured (D12). The Files extension can't be in the Flatpak.

**Noted on 2026-12-06:** the provider's own bus name begins with the application's id, so the sandbox may own it as it is. That GNOME Shell finds an installed Flatpak's provider is on [the user's list](development/step-8.md#stop-and-look), not tested by a build.

## Phases

1. **Base:** `app.` actions, notifications for approvals and finished runs, desktop actions, session links. Built with the Conductor tab, which needs the approval notification.
2. **Files and search:** open with, the search provider, the window's part in background running (the closing dialog, attaching to a run still going).
3. **Quick ask,** and any application actions it needs.
4. **Later:** desktop tools, the Files extension, a Shell extension.

Phase 1 is part of step 4 of the [build order](architecture.md#build-order); phases 2 and 3 are step 8.

**As built in step 4 (2026-12-04):** phase 1 is built (WP-109, WP-110); phases 2 to 4 are not.

**Cut on 2026-12-06:** phases 2 and 3 are [step 8's packages](development/step-8.md), WP-200 to WP-213, with [eight decisions](development/step-8.md#decided-on-2026-12-06) made that day. Phase 2's closing dialog was already built (WP-56), as "Quit While Runs Are Working?" with Cancel, Stop and Quit, Quit; [WP-207](development/step-8.md#wp-207-rejoining-a-run-on-opening) tests the attaching. Phase 4 stays later.

**Decided on 2026-12-02:** all of phase 1 is in step 4: [WP-109](development/step-4.md#wp-109-notifications) and [WP-110](development/step-4.md#wp-110-desktop-actions-and-session-links). A notification offers Open and no Approve, as decided on 2026-11-27; the Approve button in the candidates' table is the older wording.

## As built in step 4 (2026-12-04)

Phase 1, as [WP-109](development/step-4.md#wp-109-notifications) and [WP-110](development/step-4.md#wp-110-desktop-actions-and-session-links) built it. The user's words for these are in `documentation/command-line.md` ("Approval", "Session links and desktop actions").

**Notifications** (`src/notifications.py`, headless; `src/window_notices.py`, the window's).

- **Who sends:** the window, through its application's own notifications, while one is attached; the daemon only when no window is. The daemon stays headless and uses Gio's D-Bus: the portal `org.freedesktop.portal.Notification` first, else the classic `org.freedesktop.Notifications`. With neither, or with no session bus (the daemon never autolaunches one), nothing is sent and a question nobody can see is closed at once, unanswered.
- **What is told:** a question with an expiry (an approval, a limit, a role's model; not a pause) that is not in view, "A Run Waits for an Answer", with the question's words; an agent's run that worked 10 seconds or more and finished while the window was not focused, "Agent Run Finished" or "Agent Run Failed"; a chat, decision or image reply the same way, "Reply Finished" or "Reply Failed"; a run that finished with no window attached, told by the daemon, "A Run Finished in the Background" or "A Run Failed in the Background". The window tells of a finished run only if it saw it working.
- **In view** is: the window focused and the question's section and tab selected, or the Activity window focused on the session's page.
- **The switches:** `notify.approval` and `notify.run_finished` (on) and `notify.reply_finished` (off), under Notifications on the General page of Preferences. With `notify.approval` off, a question nobody can see is closed at once, in the unattended words.
- **Open only.** The one action is the application's `app.open-session` with the session's id (renamed from `open_session`: GLib takes no underscore in a notice's action). Nothing on the bus answers a question or changes policy (C38). The portal delivers Open to the application by its id even after the daemon has gone; the classic service tells the daemon, which activates the application over `org.freedesktop.Application`, so the daemon's own finished notice offers no Open there.
- **Withdrawn** when the question is answered, expires or its run ends. One notice a question: the window and the daemon do not both tell of it.
- **Asking whether somebody can be told** may hold a run up to 8 seconds where the bus does not answer; each call is bounded at 2.

**Desktop actions.** `Actions=new-chat;new-decision;new-image;new-conductor;` in the desktop file, each `Exec=gapplication action io.github.jackrabbithanna.Tureen <action>`, for a desktop that does not activate over the bus. They are four new application actions, `new-chat`, `new-decision`, `new-image` and `new-conductor`, calling the same functions as the window's; no existing action was renamed, since none had a name a desktop action may have. Whether the GNOME Platform runtime has `gapplication` was not checked.

**Session links.** `tureen://session/ID` (`src/session_links.py`): the scheme and host in either case, then one path segment that is a session's id, a lower-case UUID; a query, fragment, port, credentials, an escape, a second segment or a trailing slash names no session. The desktop file declares `MimeType=x-scheme-handler/tureen` with `Exec=tureen %u`; the application handles `open` (`HANDLES_OPEN`) and reaches only `open-session`. `TureenWindow.open_session` is the one path for a link, a notice's Open and the action: a session of the window's opens in its section's tab; one a command made opens in the Activity window; one that does not exist, or a link that names none, is said in a toast and opens nothing else. A link never starts a run, sends a draft or answers a question.

**Not measured on a real desktop** (the tests use a fake service on a private bus): which service a GNOME 50 desktop gives a natively installed daemon and which app id the portal then gives it; the notices, Open and their withdrawal on a real shell, native and Flatpak; the actions from the launcher; `xdg-open` of a link with Tureen closed and running. Listed for the user in WP-109's and WP-110's notes.

## Open questions

Looked up on 2026-11-27 ([facts](experiments/e-facts/gnome-portals-flathub.md)): on Ubuntu 26.04 with GNOME 50 the Notification portal is version 1. Buttons and a default action work. Categories, sound, markup and display hints do not, so nothing in this plan may depend on them. Global shortcuts, background status and the screen portals are present; GlobalShortcuts reports version 1 while offering a version 2 method, so test for the method, not the number.

Decided on 2026-11-27, when every open question was gone through:

- **Search provider (C27):** off until switched on in Tureen's Preferences; then titles only unless the second switch is on. The provider reads both switches from the database itself, since it runs without the daemon (my reading).

  **Noted on 2026-12-06:** the first switch is **proposed** as `search.enabled`. GNOME's own Settings → Search can switch the provider off as well.
- **Approving from a notification (C28):** no. The button opens the window on the card.
- **Quick ask (B14, C29):** kept, small, late. The "quick" role's model with a small picker, in a slim view of its own, with a button that opens the exchange as a chat tab.

  **Changed on 2026-12-06:** no "quick" role is made; the model is a setting with the default model behind it. The slim view and the button stand.
- **Other desktops (B11):** GNOME only.

The questions as they stood:

- **Search provider:** on by default? Answered on 2026-11-27: off until switched on in Tureen. (Titles only unless switched, decided the same day.)
- **Approve from a notification:** allowed for paid calls, or always **Open** first?
- **Start at login:** answered, no (B10).
- **Quick ask:** one fixed default model, or a model picker in the small window?
- **Other desktops.** Notifications, desktop actions and file opening are freedesktop standards and work elsewhere. The search provider and the Shell extension are GNOME only. Is KRunner or another launcher worth a later look?
