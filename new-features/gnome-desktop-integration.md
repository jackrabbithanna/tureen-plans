# GNOME desktop integration

Design written on 2026-11-25. Nothing is built yet. The shared parts (tools, policy, runs, the runtime) are described in [New features: shared architecture](architecture.md).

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
| 5 | **Background running** | Closing the window during a run keeps the run going; GNOME lists Tureen under Background Apps. | Medium | hold and release around runs |
| 6 | **Search provider** | Typing in the Activities overview finds chats by title and content; Enter opens one. | Medium | a D-Bus object, fast start |
| 7 | **D-Bus interface** | Other programs and scripts start work in the running app; also the approval hand-off. | Medium | the runtime's four calls |
| 8 | **Quick ask** | A keyboard shortcut opens a small window: type, read the answer, dismiss or continue in a full chat. | Medium | the Global Shortcuts portal |
| 9 | **Files extension** | "Ask Tureen about this file" in the Files context menu. | Medium, separate package | 3 or 7 |
| 10 | **Desktop tools** | The agent can notify, open a file or link, and read or set the clipboard. | Medium | the tool layer |
| 11 | **Shell extension** | A panel indicator showing running work; quick ask from the panel. | High, separate project | 7 |

### 1. Notifications

`Gio.Application.send_notification` with actions. Three events are worth one:

- `approval_wanted`, when the tab is not in view. This matters most: a run waiting unseen for approval looks like a hang.
- `run_finished`, for runs longer than a few seconds when the window is unfocused.
- An ordinary chat, decision or image reply finishing while the window is unfocused. Optional, off by default.

Buttons named as application actions are delivered through the standard `ActivateAction` call, with or without the notification portal, which is one more reason for the `app.` actions below. Newelle and Alpaca each send one kind of notification and neither gives it a button or opens the right chat when clicked.

The **Approve** button answers through the same path as the card. For `write` and `execute` calls the notification offers only **Open**, since a diff or a command should be read before it is approved.

### 2. Desktop actions and `app.` actions

Desktop actions, notification buttons and D-Bus activation all invoke **application** actions. Today the actions for new tabs are window actions (`win.new_chat_tab`, `win.new_decision`, …) set up in `TureenWindow`. Each needs an `app.` counterpart that presents the window and forwards to it. This small change is the base for items 1, 2, 4 and 7.

### 3. Open and share

`MimeType=` in the desktop file and `HANDLES_OPEN` on the application. An image opens a new chat with it attached; a PDF or text file asks whether to attach it or import it into a collection. GNOME has no system share sheet for apps to register with, so "Open with" is the route.

### 5. Background running

Runs can be long, and closing the window should not stop one. The application holds itself open while any run is active and releases when the last one ends, with a notification on completion. In the Flatpak the Background portal asks the user's permission. When the window is closed during a run, Alpaca's dialog is a good model: Cancel, Hide, or Close and stop the work. Its "background" is only a hidden window, though, with no hold on the application.

Whether Tureen should also start at login (for scheduled recipes, or the HTTP [MCP server](mcp-server.md)) is a later question; it leads towards the daemon in [process model C](architecture.md#process-model).

### 6. Search provider

GNOME Shell calls `org.gnome.Shell.SearchProvider2` on a D-Bus object the app exports, found through a file in `share/gnome-shell/search-providers/`. The database already has full-text indexes over titles and messages (`title_search` and `message_search`, used by `history.py`), so results are one query.

Two things to settle:

- **Start time.** The Shell activates the app over D-Bus to ask it, and expects an answer quickly. Starting through `--gapplication-service` must reach the database without building the window. If that is too slow, the provider becomes a small separate process using the [runtime](architecture.md#runtime).
- **Privacy.** Message text would appear in the overview as the user types. The user can switch a provider off in Settings → Search; whether Tureen's is on by default, and whether it searches message text or only titles, is open.

A further result, "Ask Tureen: *query*", could open quick ask with the text filled in. Alpaca does this.

Alpaca's provider is the one working example read, and shows what to avoid as well: it is a separate small process (good), but it returns nothing for the first letters typed and only answers once the query is refined, it starts the whole app in the background to list chats, and its fallback for opening a result uses an option the app doesn't have. A provider here reads the database directly, read-only, and answers the first query.

### 7. D-Bus interface

One interface on the existing name `io.github.jackrabbithanna.Tureen`, mirroring what the runtime offers every frontend:

| Member | Purpose |
| --- | --- |
| `StartRun(request) → run id` | Start a direct tool call or an agent run. |
| `RunEvent(run id, event)` signal | The event stream. |
| `AnswerApproval(run id, call id, answer)` | From a notification or another frontend. |
| `StopRun(run id)` | |
| `RequestApproval(description) → answer` | The hand-off approver: a `tureen` command or `tureen mcp` asks the running app to show a card. |
| `SessionChanged(session id)` signal | Tells the window that another process wrote a session. |

How much of this is built depends on the [process model](architecture.md#process-model), and on what is left for D-Bus once the engine has a protocol of its own; see [Decisions: Process model](decisions/process-model.md#pm6-the-hand-off-interface) and [Engine interface and protocol](decisions/engine-interface-and-protocol.md#ep9-what-is-left-for-d-bus). Under option D only the last two are needed at first. Under B or C the whole interface is the product's backbone and needs versioning from the start.

### 8. Quick ask

A small undecorated window with a prompt and a streamed answer, using the default host and model from settings. **Continue in Tureen** turns it into a normal chat; until then nothing is stored, as in Alpaca's quick ask. It is an ordinary window: Newelle's floating overlay uses layer-shell, which GNOME does not support, and needs an X11 fallback there. It is opened by an `app.quick-ask` action, bound to a key either through the Global Shortcuts portal, if GNOME 50 offers it, or by the user adding a custom shortcut in Settings that runs `gapplication action io.github.jackrabbithanna.Tureen quick-ask`.

### 9 to 11. Separate packages and later work

- A **Files extension** is a nautilus-python script installed outside the app. It can't ship in the Flatpak, so it would be a separate small package that calls item 3 or 7.
- **Desktop tools** are a tool source like any other (`tools/desktop.py`): `notify`, `open`, `clipboard`. They are useful to the [OS agent](os-agent-computer-tools-use.md) and safe by comparison with `shell`. Screenshots and input control are in that plan.
- A **Shell extension** is JavaScript, reviewed and versioned for each GNOME Shell release. It is a project of its own and is listed for completeness.

## Lessons from other projects

From Newelle and Alpaca; file paths are in [Reference projects](references.md).

- **Reaching the running app fast.** Newelle's launcher, before importing anything heavy, calls `ActivateAction` on the running instance over D-Bus and exits. A key bound to `tureen quick-ask` then responds at once. This needs only the `app.` actions, not a custom interface.
- **Use what GApplication gives.** Alpaca runs with default flags, parses its arguments itself, and forwards them to the running instance through its own D-Bus service built on an unmaintained library. `HANDLES_COMMAND_LINE` and application actions do the same with nothing added. Newelle uses them.
- **No custom interface until one is needed.** Newelle has none and gets by on actions. The interface in item 7 is for what actions can't carry: starting a run with arguments and streaming its events.
- **A whole app without a display.** Newelle has a headless mode: the same controller on a plain `GLib.MainLoop`, so code that delivers results through `GLib.idle_add` works unchanged. This is the [runtime](architecture.md#runtime) these plans propose, shown working.
- **Portals from Python.** It calls the Screenshot and ScreenCast portals over plain Gio D-Bus, from a worker thread with its own main context. No helper library is needed.
- **A quick window can borrow the main one's chat.** Its mini window moves the live chat panel out of the main window and back. For [quick ask](#8-quick-ask) that is an alternative to a second, simpler view.
- **What it doesn't have.** No background running, no search provider, no notifications beyond "action required". Closing the window quits, after asking if work is still running. Its floating voice window uses layer-shell, which GNOME's compositor doesn't offer, so on GNOME it falls back to X11.
- **A local control API is a liability.** Its optional HTTP interface for outside control has no token by default and accepts requests from any web origin, while offering the settings (keys included), answers to approval prompts, and extension upload. With it on, a web page in the user's browser could most likely read the keys and run code. This is the reader's conclusion from the source, not something tested. It is the case for D-Bus in [item 7](#7-d-bus-interface), and for the rules in [MCP server](mcp-server.md#transports).
- **Translations and accessibility slip quietly.** About three quarters of its strings are missing from its translation template, and one accessible label is set in the whole app. Tureen's `test_i18n` guards the first; new custom widgets (timeline rows, approval cards) need accessible labels and a test for them.
- **Neither app uses the Global Shortcuts portal.** Both leave the user to bind a command in Settings. That should be the documented baseline, and the portal an improvement where it works.

## Flatpak

Notifications, desktop actions, file opening, the search provider and the application's own D-Bus name all work in the sandbox as it is. Background running and global shortcuts go through portals. The Files extension can't be in the Flatpak.

## Phases

1. **Base:** `app.` actions, notifications for approvals and finished runs, desktop actions, session links. Built with the Conductor tab, which needs the approval notification.
2. **Files and search:** open with, the search provider, background running.
3. **Interface:** the D-Bus interface (as much as the process model calls for), the hand-off approver, quick ask.
4. **Later:** desktop tools, the Files extension, a Shell extension.

Phase 1 is part of step 4 of the [build order](architecture.md#build-order); phases 2 and 3 are step 8.

## Open questions

- **Search provider:** on by default? Titles only, or message text too?
- **Approve from a notification:** allowed for paid calls, or always **Open** first?
- **Start at login:** wanted at all?
- **Quick ask:** one fixed default model, or a model picker in the small window?
- **Other desktops.** Notifications, desktop actions and file opening are freedesktop standards and work elsewhere. The search provider and the Shell extension are GNOME only. Is KRunner or another launcher worth a later look?
