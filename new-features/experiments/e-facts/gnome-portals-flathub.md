# E1, E2 and Flathub policy: what GNOME 50, its portals and Flathub provide

Looked up on 2026-11-27, on the development machine (Ubuntu 26.04.1, GNOME Shell 50.1, Wayland session, aarch64). The questions are E1 and E2 in [Open questions](../../open-questions-before-development.md), and item 10 under "Still open" in the [containment decision](../../decisions/containment-and-flatpak.md#still-open).

Every item is marked:

- **verified**: read in a source that is named, on 2026-11-27.
- **from this machine**: read from installed packages, GIR files, the installed Flatpak runtimes, or D-Bus properties. Nothing was run that opens a dialog or changes anything.
- **inferred**: worked out from the above, or remembered and not checked.

## Short answers

| Question | Answer |
| --- | --- |
| E1 | **No.** Nothing found in `src/` or `data/` needs more than GNOME 50. The newest API in use is libadwaita 1.9 (`Adw.Sidebar`), which is exactly what GNOME 50 ships. There is no headroom below it either: the app needs GNOME 50. |
| E1, manifest | The manifest uses runtime 51 (GTK 4.24, libadwaita 1.10), which is newer than the target. No 4.24 or 1.10 API is used today, but nothing stops one creeping in. |
| E2, releases | Ubuntu 26.04 has `xdg-desktop-portal` 1.21.1 and `xdg-desktop-portal-gnome` 50.0. |
| E2, background | Present (Background version 2). |
| E2, global shortcuts | Present (version 1 as reported here; GNOME's backend since 48). |
| E2, screen capture and control | Present: Screenshot 2, ScreenCast 5, RemoteDesktop 2, InputCapture 1. |
| E2, notifications | **Version 1 only on GNOME 50.** Buttons and a default action work (they are in version 1). Categories, sounds, markup and display hints (version 2) are not available. GNOME 51's backend is the same. |
| E2, `GetHostPaths` | Present: Documents version 5. |
| Flathub, documented overrides | **The documentation is silent.** It rules on what the manifest asks for, not on what an app tells its users. One published app of the same kind does exactly this. |
| Flathub, other | A rule not asked about but that matters here: "Flathub manifests must not contain AI-generated or AI-assisted content." See [the last part](#a-rule-that-was-not-asked-about). |

## E1. Does anything in use need more than GNOME 50?

**Answer.** No. By a scan of every GTK, libadwaita, GLib, Gio, Gdk, Gsk, Pango, GtkSourceView, Soup, Secret and Rsvg name in `src/` and `data/`, the newest things used are libadwaita 1.9 and GTK 4.12. GNOME 50 ships libadwaita 1.9 and GTK 4.22. `meson.build` asks for `gtk4 >= 4.18` and `libadwaita-1 >= 1.9`, and all 13 `.ui` files say `<requires lib="Adw" version="1.9"/>` and `lib="gtk" version="4.18"`; both are met by GNOME 50.

### What GNOME 50 ships

| Library | Ubuntu 26.04 package | GNOME 50 Flatpak runtime | GNOME 51 Flatpak runtime (the manifest's) | Mark |
| --- | --- | --- | --- | --- |
| GTK 4 | 4.22.4 | 4.22.5 | 4.24.1 | from this machine |
| libadwaita | 1.9.1 | 1.9.4 | 1.10.0 | from this machine |
| GLib | 2.88.0 | 2.88.4 | 2.90.1 | from this machine |
| PyGObject | 3.56.2 | 3.56.3 | 3.58.1 | from this machine |
| GtkSourceView 5 | **5.18.0** | 5.20.0 | 5.22.0 | from this machine |
| libsoup 3 | 3.6.6 | 3.6.6 | 3.8.0 | from this machine |
| libsecret | 0.21.7 | 0.21.8.2 | 0.21.8.2 | from this machine |
| Pango | 1.57.0 | 1.57.1 | 1.58.2 | from this machine |
| librsvg | 2.61.3 | 2.62.4 | 2.63.2 | from this machine |
| WebKitGTK 6.0 | 2.52.6 | 2.54.1 | 2.54.3 | from this machine; not used by the app |
| Python | 3.14.4 | **3.13** | 3.14.4 | from this machine |
| GNOME Shell | 50.1 | n/a | n/a | from this machine |
| Flatpak | 1.16.6 | n/a | n/a | from this machine |

- GTK 4.22 and libadwaita 1.9 for GNOME 50: **verified**. "GNOME 50 is accompanied by the latest version of GTK, 4.22." and "GNOME 50 is accompanied by the Libadwaita 1.9." <https://release.gnome.org/50/developers/> (read 2026-11-27, through a summarising fetch). That page does not give GLib, PyGObject or GtkSourceView versions; those are from the packages and the runtime.
- The GNOME 50 Flatpak runtime is `org.gnome.Platform//50`, built from 50.3 on 2026-07-17, on freedesktop SDK 25.08. Runtime 51 is on freedesktop SDK 26.08. **From this machine** (`flatpak info`, `.pc` files inside the SDKs). Flathub also still lists runtime 49.
- Two places where "GNOME 50" is not one thing: Ubuntu has GtkSourceView 5.18 where the runtime has 5.20, and the runtime has Python 3.13 where Ubuntu has 3.14.

### The newest API in use

Since versions are the `version=` annotations in the GIR files of the GNOME 51 SDK. Every name was also looked up in the GNOME 50 SDK's GIR files and found there.

| API | Where | Since | In GNOME 50? |
| --- | --- | --- | --- |
| `Adw.Sidebar`, `Adw.SidebarSection`, `Adw.SidebarItem` (incl. `SidebarItem.set_suffix`, `SidebarSection.insert`) | `src/widgets/history_sidebar.py`, `src/widgets/workspace_section.py`, `src/window.py` | libadwaita 1.9 | Yes, exactly (1.9) |
| `AdwShortcutsDialog`, `AdwShortcutsSection`, `AdwShortcutsItem` | `.ui` | libadwaita 1.8 | Yes |
| `Adw.WrapBox` | `.py`, `.ui` | libadwaita 1.7 | Yes |
| `Adw.Spinner`, `Adw.StyleManager.get_accent_color_rgba` | `.py` | libadwaita 1.6 | Yes |
| CSS variables `var(--accent-bg-color)`, `var(--window-fg-color)`, `var(--border-color)` | `src/style.css` | libadwaita 1.6 / GTK 4.16 (inferred) | Yes |
| `Adw.Dialog`, `Adw.AlertDialog`, `Adw.AboutDialog` | `.py` | libadwaita 1.5 | Yes |
| `Adw.Breakpoint`, `Adw.NavigationSplitView`, `Adw.OverlaySplitView`, `Adw.ToolbarView`, `Adw.SpinRow` | `.py`, `.ui` | libadwaita 1.4 | Yes |
| `Gtk.DropDown.set_search_match_mode`, `Gtk.ListBox.remove_all`, `Gtk.FlowBox.remove_all` | `.py` | GTK 4.12 | Yes |
| `Gtk.FileDialog`, `Gtk.DialogError`, `Gdk.TextureDownloader`, `Gsk.MaskMode` / `Gtk.Snapshot.push_mask`, `Gtk.Widget.get_color` | `.py` | GTK 4.10 | Yes |
| `Gio.ApplicationFlags.DEFAULT_FLAGS` | `.py` | GLib 2.74 | Yes |
| `GtkSource.View`, `Buffer`, `LanguageManager`, `StyleSchemeManager` | `src/markdown_view.py`, `src/widgets/json_view.py` | GtkSourceView 5.0 (no annotation: original API) | Yes, also on Ubuntu's 5.18 |
| `Secret.password_search_sync` | `.py` | libsecret 0.19 | Yes |
| `Rsvg.Handle.new_from_data`, `Rsvg.Rectangle` | `.py` | librsvg 2.14 / 2.46 | Yes |
| Soup 3 session and message calls | `.py` | libsoup 3.0 | Yes |

Nothing in use was added after the versions GNOME 50 ships. **From this machine**, by the method below.

`gi.require_version` calls: `Gtk 4.0`, `Adw 1`, `GLib 2.0`, `Gio 2.0`, `Soup 3.0`, `Secret 1`, `GtkSource 5`, `Rsvg 2.0`. None of WebKit, libportal or Xdp.

### The manifest's runtime

`io.github.jackrabbithanna.Tureen.json` has `"runtime-version": "51"`. That is one release past the target: GTK 4.24, libadwaita 1.10, GLib 2.90, Python 3.14. The app does not use what 51 added. The names that 51 adds and that the scan matched by name (`set_suffix` on `Adw.Sidebar` and `Adw.SidebarSection`, `Adw.CssClassBinding`, `Gtk.SvgWidget`, `Gtk.EnumList`) were each checked by hand: none is used. The one `set_suffix` call is on an `Adw.SidebarItem`, which is 1.9.

So the target is not exceeded today, but the Flatpak is not a test of it. A build on runtime 50 would be, with one caveat: runtime 50 has Python 3.13, and Ubuntu 26.04 has 3.14. Whether the source uses any 3.14-only syntax was not checked.

### How it was searched, and what may have been missed

1. Every `Ns.Name` and `Ns.Name.member` in the Python files (275 distinct) was looked up in the GIR files of both SDKs. All resolve in the GNOME 50 SDK except PyGObject's own helpers (`Gtk.Template`, `GObject.Property`), which are not library API.
2. Every `class="…"` in the `.ui` files was looked up the same way.
3. Every method, property, signal and enum value annotated as newer than GTK 4.12, libadwaita 1.5, GLib 2.76 and so on was matched **by bare name** against method calls, keyword arguments, `.ui` property names and string literals. This gives many false matches (`remove_all`, `append`, `title`); those above GNOME 50's versions were checked by hand, those at or below were not, since they are in GNOME 50 either way.

What this can miss:

- A method called on an object whose class the scan can't know. A name that exists on an old class and was added later to another class counts as a match and was checked only for versions above GNOME 50.
- New behaviour of old API (a property that accepts a new value, a CSS feature, a changed default). GIR files don't record these. The CSS was read by eye: it uses only variables and `alpha()`.
- Anything built from a string at run time.
- `tests/` and `tools/` were not scanned.
- Nothing was run. The sure test is to build and run on GNOME 50 itself, which the native install on this machine already is.

Noticed in passing, not a GNOME matter: Ubuntu 26.04 has `python3-jsonschema` 4.19.2, and the manifest bundles 4.26.0. Whether the app needs something newer than 4.19 was not checked.

## E2. Portals on GNOME 50 and Ubuntu 26.04

**Answer.** Ubuntu 26.04 ships `xdg-desktop-portal` 1.21.1 (`1.21.1+ds-1ubuntu3.1`), `xdg-desktop-portal-gnome` 50.0 and `xdg-desktop-portal-gtk` 1.15.3. Every portal the plans care about is there. The one shortfall is the Notification portal, which is at version 1: buttons work, categories do not.

### Versions as the running session reports them

Read with `busctl --user get-property … version` on 2026-11-27. All **from this machine**.

| Interface | Version here | Backend that serves it | Note |
| --- | --- | --- | --- |
| Background | 2 | gnome | `RequestBackground`, and `SetStatus` (version 2). |
| GlobalShortcuts | 1 | gnome (backend version 1) | See the oddity below. |
| RemoteDesktop | 2 | gnome (2) | `AvailableDeviceTypes` = 7: keyboard, pointer, touchscreen. |
| ScreenCast | 5 | gnome (5) | Source types 7 (monitor, window, virtual); cursor modes 7. |
| Screenshot | 2 | gnome (2) | |
| InputCapture | 1 | gnome | |
| FileChooser | 4 | gnome, then gtk | |
| Notification | **1** | gnome (reports 0) | `SupportedOptions` is empty. |
| OpenURI | 5 | frontend only | |
| Settings | 2 | gnome, gtk | |
| Secret | 1 | gnome-keyring | |
| Inhibit | 3 | gtk | GNOME's backend does not list it. |
| Print | 4 | gnome | |
| Clipboard | 1 | gnome | 50.0 release note: "Make the Clipboard portal return errors instead of succeeding". |
| Usb | 1 | gnome | |
| Documents (`org.freedesktop.portal.Documents`) | **5** | `xdg-document-portal` | `GetHostPaths` is in the introspection. |
| Flatpak portal (`org.freedesktop.portal.Flatpak`) | **7** | `flatpak-portal` (Flatpak 1.16.6) | `supports` = 1 (expose PIDs). |
| Host registry (`org.freedesktop.host.portal.Registry`) | 1 | frontend | The registration interface for unsandboxed apps. |

Also present at version 1 unless noted: Account, Camera, DynamicLauncher, Email (4), GameMode (4), Location, MemoryMonitor, NetworkMonitor (3), PowerProfileMonitor, ProxyResolver, Realtime, Trash, Wallpaper.

What `xdg-desktop-portal-gnome` 50.0 itself implements, from its installed `gnome.portal`: Access, Account, AppChooser, Background, Clipboard, DynamicLauncher, FileChooser, GlobalShortcuts, InputCapture, Lockdown, Notification, Print, RemoteDesktop, ScreenCast, Screenshot, Settings, Usb, Wallpaper. `gnome-portals.conf` prefers `gnome;gtk;` and sends Secret to gnome-keyring. **From this machine.**

### What the plans care about

| Need | On GNOME 50 / Ubuntu 26.04? | Since when | Mark |
| --- | --- | --- | --- |
| Background running (`RequestBackground`, `SetStatus`) | Yes, version 2 | Portal added in frontend 1.4.0; background monitoring in 1.16.0 | from this machine; dates verified in the frontend's NEWS |
| Global shortcuts | Yes | Frontend 1.16.0; GNOME backend in 48.rc ("Add global shortcuts portal backend"); fixes in 49.beta, 50.alpha and 51.rc | from this machine; verified in both NEWS files |
| Screenshot, ScreenCast, RemoteDesktop | Yes: 2, 5, 2 | Long established | from this machine |
| InputCapture | Yes, version 1 | Session persistence only in backend 51.alpha | from this machine; verified in NEWS |
| Notifications with buttons | **Yes** | Buttons (`buttons`, `default-action`) are in version 1 of the interface | verified: the 1.21.1 interface file marks only the newer fields "Since: version 2" |
| Notification categories, sound, markup body, display hints, button purpose (version 2) | **No** | Frontend has version 2 since 1.19.1 (2024-12-21). GNOME's backend does not. | from this machine and verified, below |
| Documents `GetHostPaths` (needs version 5) | **Yes**, version 5 | Frontend 1.19.0 (2024-10-09): "Add a new "GetHostPaths" method to the Document portal" | from this machine; verified in NEWS and the interface file ("added in version 5") |
| Flatpak portal for `flatpak-spawn --sandbox` | Yes, version 7 | Not looked up | from this machine |

Rules in frontend 1.21.0 that bear on the native install, **verified** in its NEWS: "Require a valid AppID from apps in `RequestBackground` to enable autostart" and "Require a valid AppID from apps to use the Global Shortcuts Portal". The host app registry came in 1.19.4 (2025-02-15) and is present here. This matches what [GNOME desktop integration](../../gnome-desktop-integration.md#portals-and-a-native-install) already says.

### Why Notification is version 1

- The frontend reports the **backend's** version, not its own: `notification->impl_version = MAX (xdp_dbus_impl_notification_get_version (notification->impl), 1);` then `xdp_dbus_notification_set_version (…, notification->impl_version)`. It drops the version 2 fields when the backend is older (`"category") == 0 && impl_version > 1`). **Verified**, `src/notification.c` at tag 1.21.1.
- GNOME's backend never sets a version (it reports 0 here) and passes the notification to GNOME Shell's `org.gtk.Notifications`, the same path `GNotification` uses. **Verified**, `src/notification.c` at tag 50.0.
- That file is byte-for-byte the same on the backend's `main` branch (51.0). So GNOME 51 does not change this. **Verified.**

What it means: a notification with buttons and a default action works through the portal on GNOME 50. A category does not, and the app should read `SupportedOptions` and `version` before sending version 2 fields. In an unsandboxed app, `Gio.Notification` goes to the Shell directly and does not pass through the portal at all (**inferred**, from how GLib picks its notification backend).

### Sources

| What | Where | Read |
| --- | --- | --- |
| Frontend release notes | <https://github.com/flatpak/xdg-desktop-portal/blob/main/NEWS.md> | 2026-11-27 |
| Frontend 1.21.1 sources (`src/notification.c`, `src/global-shortcuts.c`, `data/org.freedesktop.portal.*.xml`) | <https://github.com/flatpak/xdg-desktop-portal/tree/1.21.1> | 2026-11-27 |
| GNOME backend release notes and `src/notification.c`, tag 50.0 and `main` | <https://github.com/GNOME/xdg-desktop-portal-gnome> (mirror of GNOME's GitLab, which refused the fetch) | 2026-11-27 |
| Packages, `.portal` files, D-Bus properties | this machine | 2026-11-27 |

### Not found / uncertain

- **GlobalShortcuts reports version 1, but the 1.21.1 source sets 2.** The upstream file has `xdp_dbus_global_shortcuts_set_version (…, 2)`, and the running frontend does offer `ConfigureShortcuts` (the version 2 method), yet its `version` property reads 1 by both `busctl` and `gdbus`. Not explained. An Ubuntu patch is one possibility; the package's patches were not read. An app should test for the method, not trust the number.
- Nothing was **called**. That the interfaces exist says nothing about how they behave: whether GNOME lists the daemon under Background Apps (D12), whether the shortcut dialog appears for a native install, and how the Shell shows buttons were not tested.
- Only this machine was read. Ubuntu 26.04 on x86 should carry the same packages (**inferred**). Fedora and others on GNOME 50 may carry a different frontend release; the frontend is now at 1.22.0 (2026-06-08), with a "23.0" in preparation.
- When each of ScreenCast 5, RemoteDesktop 2, Screenshot 2 and Flatpak portal 7 arrived was not looked up.
- The 26.04 archive was read through `apt-cache policy` on an updated system. What the original 26.04 installation image carried was not checked; `1.21.1+ds-1ubuntu3` dates from April 2026, so the frontend release is the same.

## Flathub policy

**Answer.** Flathub's documentation rules on the permissions in the manifest and says nothing about an app that tells its users how to widen them. Asking for `--talk-name=org.freedesktop.Flatpak` in the manifest draws a linter warning, not an error, and then goes to a separate permission review by moderators. Nothing is written about apps that run user- or model-supplied commands, or about `flatpak-spawn --sandbox`.

All quotations are from the documentation's source at <https://github.com/flathub-infra/documentation> (`main`, last commit 2026-11-23), published at <https://docs.flathub.org>. Read 2026-11-27. All **verified** unless marked.

### (a) An app that documents an override

| Finding | Passage | Where |
| --- | --- | --- |
| **Silent.** No passage in the requirements, linter, maintenance, submission or review pages mentions an app's own documentation or in-app text about `flatpak override`. | (searched for "override", "flatpak-spawn", "org.freedesktop.Flatpak", "sandbox") | all pages under `for-app-authors` and `for-team-members` |
| The only mention of `flatpak override` is Flathub's own advice to users, where it is offered as a normal tool. | "those who are comfortable with the terminal can use `flatpak override` for the same purpose." and "maintainers are encouraged to allow only a limited set of permissions by default." | <https://docs.flathub.org/docs/for-users/permissions> |
| Two rules a reviewer could read as touching it. | "Applications that rely on host components or complicated post installation setups for core functionality will not be accepted. Exceptions to this can be considered on a case by case basis." | <https://docs.flathub.org/docs/for-app-authors/requirements> ("Host-dependent applications") |
| | "Certain types of submissions, such as development tools, file managers, terminals, IDEs with a broad scope are generally not well-suited for Flatpak due to inherent sandboxing limitations and severely degrade the user experience. Unless these applications are being officially submitted by the upstream developers and/or upstream has explicitly committed to supporting Flatpak they will not be accepted." | same page ("Submissions incompatible or restricted by Flatpak sandbox") |
| A change after acceptance can reopen review. | "Any future update or modification made after a submission has been accepted that would have affected the review outcome may trigger a re-review or other appropriate action." | same page |

Whether those two rules apply to an app whose core use works without the override is the reviewers' judgement; the text does not say. Both speak of *core functionality* and of *submissions*; the app here is submitted by its own upstream.

**Practice, one example verified.** Newelle is published on Flathub. Its Flathub manifest asks for only network, IPC, Wayland, fallback X11, DRI and PulseAudio (read at <https://github.com/flathub/io.github.qwersyk.Newelle>, 2026-11-27), and its only linter exception is unrelated (`https://flathub.org/api/v2/exceptions/io.github.qwersyk.Newelle`). Its README says: "To extend Newelle's permissions, either execute this command to temporarily grant its access: `flatpak run --talk-name=org.freedesktop.Flatpak --filesystem=home io.github.qwersyk.Newelle` or adjust the permissions permanently using Flatseal", with a warning beside it (<https://github.com/qwersyk/Newelle>, 2026-11-27). That shows the practice exists on Flathub today. It does not show that reviewers looked at it or approve of it.

### (b) The linter and `finish-args`

| Rule | Level | What the documentation says |
| --- | --- | --- |
| `finish-args-flatpak-spawn-access` | **Warning** | "has `--talk-name=org.freedesktop.Flatpak` or `--talk-name=org.freedesktop.Flatpak.*`. This access allows commands to run outside the sandbox. See the inclusion policy for details." Warnings: "non-fatal … Some of them might be promoted to an error in the future if needed. Warnings do not require an exception to pass the linter." The inclusion policy it points to has no passage on it. |
| `finish-args-flatpak-talk-name` | Error | A `--talk-name=` starting with `org.freedesktop.Flatpak.` (a sub-name). "Granted on sufficient explanation being provided and only for Flatpak clients or development apps." |
| `finish-args-arbitrary-dbus-access` | Error | `--socket=session-bus` or `--socket=system-bus`. "This exception is never granted." |
| `finish-args-portal-talk-name` | Error | A `--talk-name=` starting with `org.freedesktop.portal.`. "This exception is never granted." "Portal interfaces do not need to be manually added. These are allowed by Flatpak by default." |
| `finish-args-freedesktop-dbus-talk-name` | Error | Never granted. |
| `--filesystem=home`, `--filesystem=host` | **No linter rule** | Only having both is an error (`finish-args-redundant-home-and-host`, never granted). They fall to permission review. |
| `finish-args-host-root-filesystem-access`, `…-host-root-ro-…` | Error | No criteria given. |
| `finish-args-full-home-config-access`, `-cache-`, `-local-`, `-local-share-` | Error | "Granted on sufficient explanation being provided." |
| `finish-args-absolute-home-path` | Error | A path starting `/home` or `/var/home`. Never granted; use `~/foo`, `home`, `home/foo`. |

Source: <https://docs.flathub.org/docs/for-app-authors/linter>.

Passing the linter is no longer the whole of it. Since a change dated 2026-10-26, permissions are reviewed separately:

- "Passing the linter or receiving a linter exception does not approve an application's permissions. Permission moderation is separate". (linter page)
- "When a pull request changes permissions, explain why the application needs the exact access in the pull request." "Approval from a GitHub code review does not approve permissions. Flathub moderators make permission decisions through Flathub." (<https://docs.flathub.org/docs/for-app-authors/maintenance>)
- "Static permissions must be kept to an absolute minimum." "When a suitable XDG portal exists, is supported across the ecosystem, and covers the application's use case, or can be implemented in the application itself — using the portal becomes mandatory instead of static permissions." (requirements page, "Permissions")
- On exceptions: "Exceptions should always be treated as a temporary measure rather than a permanent solution." "Please do not use LLMs in any way to handle exceptions PRs. The exception can be permanently denied in that case." (linter page)

For the plan this means: keeping the manifest's permissions unchanged (A8) keeps the app out of permission review altogether. Adding `--talk-name=org.freedesktop.Flatpak` or `--filesystem=home` to the manifest would pass the linter (with a warning for the first) and then need a moderator's approval, with a written reason.

### (c) Running commands, and `flatpak-spawn --sandbox`

**Silent on both.** No page has a rule about apps that execute user- or model-supplied commands. No page mentions the Flatpak portal's sub-sandbox, `flatpak-spawn --sandbox` or `org.freedesktop.portal.Flatpak`. The portal needs no manifest permission: portal names are reachable by default, as the `finish-args-portal-talk-name` text above says (that the Flatpak portal is covered by it is **inferred** from the name; it is what D3 relied on).

The nearest written rules are the "restricted by Flatpak sandbox" passage quoted in (a), which names "development tools … terminals, IDEs", and the general one: submissions that "act in a malicious manner or contains malicious code will not be accepted."

### A rule that was not asked about

The requirements page has a "Generative AI policy", rewritten on 2026-09-04 and tightened on 2026-09-21 ("Restore explicit LLM ban for manifests"). It bears on how this project's Flathub packaging is prepared, so it is quoted here:

- "Submitters must disclose any AI-generated code, documentation, packaging, or other material they know or reasonably believe is included in the application or its Flathub packaging. The disclosure must identify the affected parts and approximate extent."
- "**Flathub manifests must not contain AI-generated or AI-assisted content.** Disclosure does not exempt manifests from this restriction."
- "AI tools or agents must not open or automate Flathub submission pull requests, or generate their commit messages, descriptions, review comments, or replies."
- "AI used only for research, discussion, or debugging does not need disclosure when no generated material is included in the application or its Flathub packaging."

The page also says "new policies will not be retroactively applied to submissions predating the introduction of the policy", and that a later change "that would have affected the review outcome may trigger a re-review". How that pair applies to an app already published is not spelled out.

### Not found / uncertain

- Reviewers' actual view of a documented override: not written anywhere read. Past review threads on GitHub were not searched.
- Only one published app documenting such an override was verified. Others are remembered (launchers and game tools that document `flatpak override --filesystem=…`) but were not checked today.
- The website's own safety labelling of apps (how an app with these permissions is shown to users) was not read.
- Flathub's Terms of Service, which the requirements page also binds submissions to, were not read.
- The documentation changes often: the permissions and AI passages are both under three months old.
