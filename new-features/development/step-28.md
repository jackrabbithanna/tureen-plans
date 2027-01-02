# Step 28. GNOME and GTK development tools for agents

Begun as a plan on 2026-12-31, after [step 27](step-27.md). **Planning is open. Nothing is built.** This page proposes WP-517 to WP-539 of the [development plan](README.md). **WP-516, GTK 4.22 throughout Tureen, was moved to [step 25](step-25.md#wp-516-gtk-422-throughout-tureen) by the user on 2026-12-31** and is built there, so this step begins at WP-517. Step 27 ends at WP-511. As between steps 26 and 27, four numbers are left free for the earlier step to grow, WP-512 to WP-515. The next number after this proposal is WP-540.

An agent working on a GNOME application should be able to find the right API for the project's minimum version, build the change, exercise it in a private test window and show what changed. The developer should be able to repeat the check. A model that reads text alone should be able to do most of that work.

| Part | What it holds |
| --- | --- |
| [What the user asked for](#what-the-user-asked-for) | The platform decision and the questions still open |
| [What comes with Ubuntu](#what-comes-with-ubuntu) | Which tools need extra packages, how to install them and what differs in a Flatpak |
| [What was tried](#what-was-tried) | Local queries, two renders, a changed label, accessibility, real keys and pictures in a hidden Wayland desktop. [Which window and which row](#which-window-and-which-row) records the follow-up |
| [What the source has today](#what-the-source-has-today) | Code to keep and extend |
| [How it looks](#how-it-looks) | Setup, an agent's run and the developer's review |
| [How it is built](#how-it-is-built) | Tools, permissions, processes and results |
| [The packages](#the-packages) | WP-517 to WP-539 in build order, which is not the order of their numbers. GTK 4.22 (WP-516) is built in [step 25](step-25.md#wp-516-gtk-422-throughout-tureen) |
| [What must hold](#what-must-hold) | Acceptance across packages |
| [Stop and look](#stop-and-look) | Three trials for the person using Tureen |
| [Choices still open](#choices-still-open) | Alternatives and recommendations |
| [Risks and later work](#risks-and-later-work) | Where a result might mislead and what would be a separate step |

## What the user asked for

| Standing | Request |
| --- | --- |
| Decided | Target GNOME 50. In the first package raise Tureen's minimum to GTK 4.22 and look throughout the application for useful upgrades. On 2026-12-31 that package, [WP-516](step-25.md#wp-516-gtk-422-throughout-tureen), was moved to step 25. |
| Decided | Plan a full set of GNOME and GTK development tools for agents. Include introspection, accessibility and screenshot verification. |
| Decided | Document dependencies and how to make the tools available. Establish what a default Ubuntu desktop already supplies. |
| Decided on 2026-12-31 | The tools are for the user and other GNOME developers, not for everybody who uses Tureen. They are optional and off by default, and whoever has no interest in GNOME development is not bothered with them. |
| Decided on 2026-12-31 | **They are switched on for a [project](../../../documentation/projects.md),** not in Preferences: GNOME development is what a piece of work is, not what a person is. There is no global switch beside it. An agent whose tools nobody changed then has them on, except Small Model ([Setup](#setup), [WP-518](#wp-518-choosing-the-tools)). |
| Decided on 2026-12-31 | What works with windows is a program that also runs as a command without Tureen, so that a project can replay its scenarios in its own CI. An MCP server of it is left for later ([the helper](#the-helper-a-program-of-its-own)). |
| Decided on 2026-12-31 | **Window tests run on Wayland alone,** in a hidden desktop. The first build uses `gnome-shell` without a monitor, and `mutter` comes after it for CI. X11, Xvfb and Broadway are left out ([the session](#wp-525-the-private-test-session)). |
| Decided on 2026-12-31 | Tureen writes no adapter of its own for a window's widgets. It uses [gtk-mcp](https://github.com/alex-oleshkevich/gtk-mcp), which exists, where a project has built it in ([WP-528](#wp-528-the-gtk-widget-tree)). The licence agreed for an adapter of ours that day, LGPL-2.1-or-later, falls away with it. |
| Decided on 2026-12-31 | A test window sees the project **read-only** and does not take the folder's turn, so builds and tests run while it is open. A project whose application must write into its own folder says so, and its window then holds the turn ([WP-525](#wp-525-the-private-test-session)). |
| Decided on 2026-12-31 | A window that may write into the project is asked about as a command in that folder is, and a rebuild does not ask again ([WP-525](#wp-525-the-private-test-session)). Logs and pictures belong to their session, as a command's output does, and not to a project ([WP-526](#wp-526-launching-a-fixture)). |
| Decided on 2026-12-31 | The hidden desktop is ours to write. [WayDriver](https://github.com/BohdanTkachenko/waydriver), which does much the same, is a reference and is not used ([why](#wp-525-the-private-test-session)). |
| Decided on 2026-12-31 | Where there is no Tureen the helper is installed with Meson from its own folder ([the helper](#the-helper-a-program-of-its-own)). |
| Decided on 2026-12-31 | An agent has seven tools. An eighth, `gnome_trace`, is built later in this step, with [WP-534](#wp-534-desktop-services-in-tests) and [WP-535](#wp-535-responsiveness-and-object-lifetime) ([the tools](#what-an-agent-can-call)). |
| Decided on 2026-12-31 | The tools are for building any GTK application. Tureen is one of the projects they are tried on, and no tool is made for it alone. The window comes first in the order ([the packages](#the-packages)). |
| Open | What other applications must implement and which agents may be given the tools. |

The split into packages, the names, the controls, the defaults and the examples below are proposals. The order of the packages is [agreed](#the-packages). Tureen should benefit from the new minimum even if someone never uses a development tool.

[GNOME 50's release notes](https://release.gnome.org/50/developers/) put GTK 4.22 and libadwaita 1.9 together. Tureen already requires libadwaita 1.9. Use those two library minimums. There is no need for Tureen to require GNOME Shell, which only [window tests](#wp-525-the-private-test-session) use, to raise Python's minimum or to reduce the existing Flatpak runtime from 51 to 50. Keep the native GNOME 50 build covered alongside that newer Flatpak. An application the agent works on has **its own** target, possibly earlier than either of Tureen's.

## What comes with Ubuntu

**Recommendation. Keep the developer tools optional by capability.** A person running Tureen should need no development packages for ordinary use. A person building Tureen with Meson already needs development packages. Someone using Tureen to work on a second application needs whatever that application requires to build. These are three different installation instructions.

### Ubuntu Desktop 26.04 LTS

Checked on 2026-12-31. Here “default” means the GNOME desktop's default selection with recommended packages, represented by `ubuntu-desktop-minimal`. The extended selection also had the packages marked **Yes** below. Flavours, servers, containers, upgrades and installations without recommends can differ.

I compared the expanded Ubuntu seeds for [minimal](https://static-reports.ubuntu.com/germinate/germinate-output/release/ubuntu.resolute/minimal), [standard](https://static-reports.ubuntu.com/germinate/germinate-output/release/ubuntu.resolute/standard), [desktop-common](https://static-reports.ubuntu.com/germinate/germinate-output/release/ubuntu.resolute/desktop-common) and [desktop-minimal](https://static-reports.ubuntu.com/germinate/germinate-output/release/ubuntu.resolute/desktop-minimal) with the [26.04.1 amd64 desktop image manifest](https://releases.ubuntu.com/26.04/ubuntu-26.04.1-desktop-amd64.manifest). The image includes both desktop selections. To check the difference I also simulated installing each metapackage from an empty dpkg status with recommends on, using the local arm64 Resolute package indexes. File ownership was checked on this Ubuntu 26.04.1 arm64 development machine. This is package evidence. The development machine already has extras installed.

| Capability | Default | Ubuntu packages and what they provide |
| --- | :---: | --- |
| Read installed APIs | Yes | `python3-gi`, `gir1.2-girepository-3.0`, `gir1.2-glib-2.0`, `gir1.2-gtk-4.0`, `gir1.2-adw-1`. Compiled typelibs for GLib, GObject, Gio, Gtk, Gdk, Gsk and Adw. Other installed namespaces vary. |
| Inspect accessibility | Yes | `at-spi2-core` supplies the bus launcher and registry. `gir1.2-atspi-2.0` supplies the Python-accessible interface. `orca` is available for a person to test with. A private bus and a cooperating display backend still have to work. |
| Render and compare | Yes | [libgtk-4-bin](https://packages.ubuntu.com/resolute/libgtk-4-bin) supplies `gtk4-builder-tool`, `gtk4-rendernode-tool` and `gtk4-query-settings`. Some commands need a display even to validate a file. |
| Read resources and inspect test services | Yes | `libglib2.0-bin` supplies `gresource`, `gdbus`, `gsettings` and `glib-compile-schemas`. `dbus-daemon` supplies the private bus. Its `dbus-run-session` is not used ([why](#wp-525-the-private-test-session)). |
| Desktop and store metadata | Yes | `desktop-file-utils` supplies `desktop-file-validate` and `appstream` supplies `appstreamcli`. |
| Profiling and containment | Yes | `sysprof` includes `sysprof-cli`. `bubblewrap` supplies `bwrap`. A binary on disk establishes neither permission to sample a process nor permission to start a sandbox. |
| Rich API text and introduction dates | No | `libgtk-4-dev` and [libadwaita-1-dev](https://packages.ubuntu.com/resolute/amd64/libadwaita-1-dev) contain `Gtk-4.0.gir` and `Adw-1.gir`. `gir1.2-glib-2.0-dev` has Gio's XML and `libatspi2.0-dev` has Atspi's. Install the relevant library's files for other namespaces. |
| Build and translation commands | No | `meson`, `ninja-build`, `pkg-config`, `gettext`, `libgio-2.0-dev-bin` for `glib-compile-resources`, and `libxml2-utils` for `xmllint`. The default `gettext-base` lacks `msgfmt`. Compiled projects may also need `build-essential` and their own toolchain. |
| Additional UI and integration tools | No | `blueprint-compiler`, `python3-dbusmock`, `flatpak` and `flatpak-builder` are separate options. Choose them by project. |
| Hidden Wayland desktop for window tests | Yes | `gnome-shell` runs without a monitor (`--headless`, `--virtual-monitor`), and `ubuntu-desktop-minimal` depends on it. The lighter `mutter` is a package of its own, for CI machines. |
| Extra namespaces used in Tureen | Mixed | Soup 3, Secret 1 and Rsvg 2.0 typelibs were present. `gir1.2-gtksource-5`, `gir1.2-javascriptcoregtk-6.0` and `python3-gi-cairo` were absent. JavaScriptCore 4.1 does not satisfy 6.0. |

A Debian package called `gir1.2-gtk-4.0` supplies a **binary typelib**. The similarly named XML under `/usr/share/gir-1.0` is richer. [GObject Introspection](https://gi.readthedocs.io/en/latest/) describes both formats. Reading an existing typelib requires no compiler, C headers, scanner, `gobject-introspection` tools or `python3-pyatspi`. Use [GIRepository 3.0](https://docs.gtk.org/girepository/class.Repository.html) and the Atspi binding when available. Creating a new library's introspection files is a separate build task.

### Instructions to offer

Show only the missing packages for the selected capability, with the appropriate scope. The following are proposed **copyable examples for a person** on native Ubuntu 26.04. No package manager runs when Tureen starts, when the agent asks what is available, or when the person copies a command. Do not ask an agent to run these with elevated rights.

```sh
# Restore the runtime readers and GTK tools on a cut-down installation
sudo apt-get install python3-gi gir1.2-girepository-3.0 gir1.2-glib-2.0 \
  gir1.2-gtk-4.0 gir1.2-adw-1 libgtk-4-bin libglib2.0-bin

# Richer GTK, Adwaita and GLib reference information
sudo apt-get install libgtk-4-dev libadwaita-1-dev gir1.2-glib-2.0-dev

# Private window and accessibility tests, on a machine without the GNOME desktop
sudo apt-get install dbus-daemon at-spi2-core gir1.2-atspi-2.0 gnome-shell

# Build helpers, translation checks and resource compilation when needed
sudo apt-get install meson ninja-build pkg-config gettext libgio-2.0-dev-bin libxml2-utils
```

For Blueprint use `sudo apt-get install blueprint-compiler`. For a package check on a smaller desktop use `sudo apt-get install desktop-file-utils appstream`. Offer `sysprof`, `libatspi2.0-dev`, `python3-dbusmock` and the Flatpak tools only for the functions that need them. A complete native build of Tureen still follows [Development](../../../documentation/development.md#native-build-with-meson), including its Python environment and lock file. Some extras will already have arrived through that build.

For projects embedding gtk-mcp in Python, show the extra step used in [the trial](tools/wp-525-trial/README.md#which-window-and-which-row). For the 0.3.1 release, compile its matching `GtkMcp-1.gir` into a typelib where one is missing. On this installation `gobject-introspection-bin` provides `g-ir-compiler`. Check for the GTK, Gio and GObject GIR files it imports too. Neither the compiler nor gtk-mcp is a prerequisite for external window tests.

Package hints belong to a small, versioned table with tests. On other systems describe the missing executable, namespace, library version or file and where it was sought. Add distribution-specific commands when verified. A missing permission, inaccessible folder, old version or failed display handshake gets its own remedy. Installing a second copy will seldom fix those.

### Native, Flatpak and the SDK

[Flatpak distinguishes the runtime and SDK](https://docs.flatpak.org/en/latest/available-runtimes.html). I inspected the files of the locally installed aarch64 GNOME 50 and 51 branches. Both Platforms have GTK, Adw, Atspi and GIRepository typelibs, the GTK builder, render and Broadway tools, GLib tools and `dbus-run-session`. Both SDKs also have the Gtk and Adw GIR XML, Meson, Ninja and pkg-config. Those four additions were absent from the Platforms. Neither pair contained `gnome-shell`, `mutter` or Xvfb, so **window tests are native only in the first build**. These observations describe the copies inspected, without proving that a test session can start in them.

| Where the agent works | What to offer |
| --- | --- |
| Native application | Look up the native APIs. Check the selected project's build environment separately. Use the existing native command sandbox for project execution and prove private display and bus isolation there. |
| Installed Flatpak, ordinary permissions | Look up runtime APIs and inspect granted files. Only run helpers where the existing folder and command mode permits them. No window tests in the first build: the runtime has no compositor, and the page says so. |
| GNOME Builder or a deliberately selected SDK build | Label the SDK and branch. Use the XML and tools visible in that environment. A project targeting GNOME 50 can still be checked from a newer SDK. |
| Flatpak with host command access already enabled | Probe the host through the established contained runner for that folder. Keep host and runtime results separate. Map portal paths through existing grants. Refuse an unresolved path. Window tests by this way are for later. |

Installing `-dev` packages on the host leaves the installed Flatpak's `/usr` unchanged. Installing an SDK alone does not move a running application into it. Never suggest a blanket filesystem or session bus override, silently select a host runner, or change the manifest to gain desktop control. For a missing reference, allow a developer to grant a directory of matching GIR files as data. For a missing execution environment, state which native or SDK setup has actually been tested.

## What was tried

Small experiments on 2026-12-31, outside any Tureen session, using temporary files and no model. No system packages were installed.

| Trial | Result and consequence |
| --- | --- |
| Read GTK and Adw via `GIRepository.Repository.new()` in a fresh Python process | Native GTK 4.22.4, libadwaita 1.9.1. The Gtk namespace had 918 top-level entries and Adw 231. `Gtk.Button` had 16 directly declared methods, 6 properties and 2 signals. The process's loaded libraries showed no libgtk-4. Keep this lookup independent of a display. These counts describe this build alone. |
| Ask when `Gtk.Accessible.get_accessible_id` arrived | The typelib provided the method and C symbol. Queries for version, since and documentation attributes gave no value. The GIR XML and [GTK reference](https://docs.gtk.org/gtk4/method.Accessible.get_accessible_id.html) say 4.22. The namespace still says 4.0. Record unknown dates as unknown. |
| Ask PyGObject for accessibility helpers | `Gtk.test_accessible_has_state` was present. [Gtk.test_accessible_check_state](https://docs.gtk.org/gtk4/func.test_accessible_check_state.html) was absent, as its binding restriction predicts. [Tureen's toggle test](../../../tests/test_agent_pages.py#L827) checks the widget's active value alongside the presence of the pressed state. A separate AT-SPI observation would tell us what was exported. |
| Compare the existing MIME loops with `Gtk.FileFilter.add_mime_types` on GTK 4.22.4 | The three chat choices serialized identically. Knowledge import's nine MIME types and nine patterns differed in one place. The loop serialized `application/javascript` as `text/javascript`, whereas the bulk method retained `application/javascript`. The two filters agreed on the tested `Gio.FileInfo` inputs, including both spellings. Explicit conversion with `Gio.content_type_from_mime_type` restored serialized equality here. No file portal was exercised. |
| Start `gtk4-broadwayd` using its Unix socket option in a private runtime directory, with Cairo, temporary settings and no desktop | `gtk4-builder-tool validate` and `render --id=ok` worked on a small GtkButton fixture. Two renders of the same XML compared equal with `gtk4-rendernode-tool compare`. Changing only the label produced exit status 1 and a difference PNG. This worked without Xvfb. Broadway was left out later that day. |
| Run a separate toggle fixture and AT-SPI observer under Broadway and a fresh `dbus-run-session` | The private accessibility bus and registry started. GTK warned about the requested `atspi` backend in this setup and the observer found no button. **There is no accessibility on this backend.** GTK 4.22.4 makes an AT-SPI context for a Wayland or an X11 display alone ([`gtkatspicontext.c`](https://github.com/GNOME/gtk/blob/4.22.4/gtk/a11y/gtkatspicontext.c), `gtk_at_spi_create_context`). The same fixture as in the next rows, tried again on Broadway, was not in the registry either. |
| The full round trip under Xvfb, inside bubblewrap: the system read-only, a private `/tmp` and `/run`, the home folder hidden, no network, a bus of its own with `org.a11y.Bus` as its one service | **It works.** The observer read the roles, names and bounds within the window of a toggle, an entry, a button and a password field. It pressed the toggle by its action and read its pressed state as false before and true after. The password came back as bullets. No window manager was running. |
| The same, before `/sys/kernel/security` was hidden in the sandbox | **The bus refused every connection:** "Failed to query AppArmor policy: Read-only file system". Ubuntu's `dbus-daemon` asks AppArmor through `/sys`, which is read-only there, as it is in Tureen's own profile. An empty tmpfs over that folder mended it, and the row above has it. |
| Real keys in that display, by the XTEST extension | Tab, two letters, Tab and Return moved the focus, filled the entry and pressed the button. `libxtst6` comes with `at-spi2-core`, so this needs no further package. |
| The same round trip on Wayland, in the same kind of sandbox: `gnome-shell` 50.1 without a monitor or a GPU, a virtual monitor of 1280 × 900, and a second, empty bus in place of the system's | **It works, and is what the first build uses.** Roles, names, bounds, the toggle's change and the password as bullets came as under Xvfb. The compositor's socket was there in 0.3 to 0.5 seconds. Everything in the sandbox together took about 415 MiB at its peak. |
| Real keys there, by `org.gnome.Mutter.RemoteDesktop` on the private bus | The first key was lost, with `mutter` too: the window became active only once the virtual keyboard had sent something. With Shift sent first, Tab, two letters, Tab and Return all arrived. |
| Pictures there, by `org.gnome.Shell.Screenshot`, which `--unsafe-mode` opens | A PNG of the window and one of the whole screen. The shell begins in its overview, which was closed by a call of its `Eval` first. |
| `gtk4-builder-tool` and `gtk4-rendernode-tool` there, beside the fixture | `validate` and `render --id=ok` worked. Two renders compared equal, and a changed label gave exit status 1 and a difference PNG. **But the fixture's window did not have the focus afterwards:** no key reached it, and a picture of the focused window failed. The cause was not looked for. |
| The same round trip with `mutter` 50.1, unpacked from its package and not installed | Accessibility and keys worked alike, at about 220 MiB. No picture was tried. |
| Four installed GNOME applications in the same hidden desktop, unchanged and with nothing added: Calculator (Vala), Text Editor (C), Loupe (Rust) and Characters (JavaScript) | **All four could be read and photographed.** Roles, names and states came for 57 to 144 nodes each, and no button on show lacked a name. `12+3` and Return typed into Calculator gave 15, and `hello` arrived in Text Editor. In the other two only Tab was sent, and what it did was not looked at. 384 to 397 MiB at most for everything together. |
| [gtk-mcp](https://github.com/alex-oleshkevich/gtk-mcp) 0.3.1, the release's own ARM build, in the same hidden desktop with no network: a small Python window whose application calls its `attach` | **It works with GTK 4.22.4.** It gave the widget tree, ids from a UI file, and minimum and natural sizes. Following the largest minimum from the window's box down led to the label that asked for 620 pixels, in 18 calls of about 35 ms. The table that scrolls gave no false alarm. Real keys moved the focus into a dialog and back, and it named the focused button each time. The password was never in an answer or readable in its picture. A widget that had been removed was refused. An application without the library was reported as not there. |
| The same, what went wrong | **A row's reference is not safe:** after scrolling, the reference to the label of row 3 answered as row 259, with no word of the change. Of the three findings of its layout check, two were about GTK's own title bar, and it did not name the label that forced the width. The release holds no typelib, so one was made for Python from the project's GIR file with `g-ir-compiler`. Its accessibility rules that need AT-SPI did not run, since the switch for them was given in the wrong place. C, Rust, Vala and JavaScript were not tried, nor its watching of changes. |
| **In Tureen's own sandbox and runner:** the profile of [contain.py](../../../src/tools/contain.py), started, watched and ended by the code of [runner.py](../../../src/tools/runner.py) and [reaper.py](../../../src/engine/reaper.py), the project read-only | **It works with one line added** to an ordinary command's profile: `--tmpfs /sys/kernel/security`. Without it the bus refused every connection here too. A small window was ready after 4.4 seconds, Calculator after 4.0, and each of two started together after 8.1. Reading, keys and pictures worked. 400 MiB at most for everything in the sandbox. |
| What the window's application tried there, with decoys listening on the computer: a socket by path, an abstract one and a TCP port, all of them given in the environment the session was started from where it takes them | **Nothing got out and no decoy was reached.** Refused: writing into the project, a file beside the project, the home folder, the other session's abstract socket, the helper's descriptors and its control channel. A line it printed in the form of a control answer stayed in its output. By the shell's `Eval` it could read no more and write no more than by itself. The helper must not be shown at a path under the home folder: the names of the folders above it could then be seen. |
| A build beside an open window | It waited 0.0 seconds. The window went on showing the old text, and a file it read late came from the new build, so **an open window can mix old and new**. The changed files were found by time, size and number, and a fresh window showed the new text. Looking at 18,801 files took 144 ms. A window with leave to write held the folder's turn, and a command beside it was refused as busy. |
| Endings: stopped at ten moments of starting, and while keys were pressed; at its longest life; the helper killed from inside; the program that started it killed; no `gnome-shell` | Every process that had been seen, up to 18, was gone, in 0.1 seconds or less where it was stopped. Without `gnome-shell` it answered **unavailable** at once. The desktop's own document portal was untouched. |
| The lost focus of the row on `gtk4-builder-tool` above | **It did not come back** in three tries, with the overview closed and open: the keys arrived after a `render`. The cause of the first is still not known. |
| Inspect local SDK version files | GNOME 50 reported GTK 4.22.5 and Adw 1.9.4. GNOME 51 reported GTK 4.24.1 and Adw 1.10.0. A successful build on 51 alone could miss a regression on 50. |

The display trials establish feasibility on this machine. The earlier ones used a bubblewrap profile written for the trial, the later ones Tureen's own profile and runner code, called from a script and not from the daemon. No trial used a packaged Flatpak, an actual clean Ubuntu install, a CI machine or a desktop on a real monitor. The follow-up maximized a window. Arbitrary requested sizes remain to be tried. Prove those cases separately.

### Which window and which row

On 2026-12-31 the [follow-up trial](tools/wp-525-trial/README.md#which-window-and-which-row) ran twice with the final script on Ubuntu 26.04.1 arm64, GNOME Shell 50.1 and GTK 4.22.4. Each run started the installed GNOME Text Editor 50.1 unchanged, then a [GTK fixture](tools/wp-525-trial/rows.py) in a new hidden desktop. Only the fixture in the first run loaded gtk-mcp 0.3.1. All four sandboxes ended with no observed child left running. No system package was installed.

| What was done | What was seen |
| --- | --- |
| Open two empty drafts with Ctrl+N | Same PID, title, initial size and AT-SPI accessible ID (`EditorWindow`). The shell's window sequences and GTK window paths differed. The two AT-SPI object paths differed too. Active state followed the change of focus. |
| Maximize the second draft with Super+Up. Ask for a picture and immediately activate the other draft, three times each way in each run | The control PNGs were 1280 × 868 and 750 × 570. In **10 of 12** calls the size matched the window active at the start. In **two** it matched the other one, once in each direction. Both behaviours occurred with the same calls. The experiment forced a race. Its frequency in ordinary use is unknown. |
| Open the editor's main menu with F10 | The shell showed an untitled 209 × 522 transient of the active window. AT-SPI showed a menu. In both runs **zero bytes of decoded pixels below the top 100 rows** differed between the focused-window pictures before and after opening it. This picture missed the menu body. |
| Open Save As by keyboard, press Tab, cancel with Escape | The shell showed a new focused transient of the second window. AT-SPI marked the file chooser active and modal. Focus went from Name to Search, then back to the editor on dismissal. No file was saved. |
| Close and replace the second window, keeping its AT-SPI reference | The old frame reported `DEFUNCT`. The replacement had a new shell sequence and accessible path in both applications. In the fixture gtk-mcp also returned a new reference and application window ID. |
| Give 1,024 rows the same text, jump to item 512, then scroll to the item now bound to the original label | In both runs the factory recorded a move from position **3 to 334** (zero-based). The label left the accessible tree and came back at **the same AT-SPI path**. Its gtk-mcp reference `w12`, builder ID `slot_3`, text and `live` state survived. It was mapped again. The fixture's binding record was the independent check. |
| Take pictures before, twice during and after a 1.8 second GtkStack transition | The four pixel digests differed within each method. Both intermediate gtk-mcp pictures returned `stale: false` while the fixture reported the transition running before and after each call. A fresh frame can still be in motion. |
| Give two children of a horizontal box minimum widths of 180 and leave 12 pixels between them | GTK measured the box at 372 pixels. Neither child alone explains a failure at 360. |

The [observer](tools/wp-525-trial/helper/observe.py) used delays to sample these cases. The numbers identify these trials alone. The fixture told the observer which item it had bound. An ordinary application might not. The trials did not establish a general way to match objects across the three views. The changes proposed below cover that uncertainty.

**Tried again later that day,** on the same machine and in the same sandbox, to look for simpler ways. The scripts for the pictures by number and for the rows [are kept](tools/wp-525-trial/README.md#simpler-ways). The check of the changed file and the try of `get_image` were a few lines and are not.

| What was done | What was seen |
| --- | --- |
| The experiment above, twice more with gtk-mcp | The same, but for the race: all 12 pictures were of the window active at the start. With the two runs before, 2 of 24 were of the wrong one. |
| **A picture of a window by its number:** through the shell's `Eval`, `paint_to_content` of that window's actor, 12 times, with the other window made active in the same call just before | **All 12 were of the window asked for,** though it was no longer the active one. The open menu is a window of its own there and came out whole, 255 × 568. `get_image` of the actor gave both editor windows too. A picture of the whole hidden desktop by `screenshot_area` had the menu in it. |
| **The place of a row:** AT-SPI's attributes of the list items in the fixture | GTK gives each its position and the number of items, `posinset` and `setsize`. The recycled label's row read **4 of 1,024 before and 335 after**, which is the fixture's own 3 and 334, counted from zero. The fixture does nothing for it. `GtkListView` alone was tried. |
| **A file changed and changed back,** with its old time put back, on ext4 and on tmpfs | Time, size and number did not show it. **The time of the last change of any kind (`ctime`) did.** A file made and removed again showed in the `ctime` of its folder. |

## What the source has today

| Source in the checkout | How the step uses it |
| --- | --- |
| [Root Meson file](../../../meson.build), [Python checks](../../../src/meson.build), [native installation](../../../documentation/development.md), [resources](../../../src/tureen.gresource.xml) | GTK 4.18 in Meson, 4.0 in the GI namespace, 13 UI definitions, 12 of them templates. The manifest and [CI](../../../.github/workflows/validation.yml) build GNOME 51. The core jobs import no window. |
| [Tool registry](../../../src/tools/registry.py), [presets](../../../src/agent/presets.py), [executor](../../../src/tools/executor.py), [policy](../../../src/tools/policy.py) | A named source of tools, visible only to the consumer that selects it. Check arguments, scope, approval and cancellation on every call. [Tool discovery](../../../src/tools/finding.py) today searches outside tools. Adding another source to it would be an explicit change. |
| [Paths](../../../src/tools/paths.py), [containment](../../../src/tools/contain.py), [runner](../../../src/tools/runner.py), [kept commands](../../../src/tools/running.py), [reaper](../../../src/engine/reaper.py) | Reuse folder grants, the command boundary, owner checks, output limits and child ownership. [Architecture tests](../../../tests/test_architecture.py) guard process creation, image decoding and toolkit imports. |
| [Review layout](../../../tools/review_layout.py), [history](../../../tools/review_history.py), [rendering benchmark](../../../tools/benchmark_rendering.py), [application actions](../../../tests/test_app_actions.py) | Temporary data, mocked providers, translated catalogues, unique app IDs, GLib waits, measurements and PNG capture. Extract a small reusable interface. Keep Tureen's database, services and test imports out of another application's runner. |
| [Image bounds](../../../src/image_bounds.py), [artifacts](../../../src/artifact_store.py), [view_image and read_result](../../../src/tools/tureen.py) | Validate before decoding. Keep screenshots as session images and paged evidence as stored text or structured data. A file written in a checkout is not automatically a session image. |
| [Step 25](step-25.md#wp-472-start-an-agent), [step 26](step-26.md#wp-491-a-session-in-a-worktree), [step 27](step-27.md#wp-510-date-time-and-working-environment-in-chats-and-agents) | Carry the task, plan version, allowed checkout and effective environment through an agent run. Recheck the eventual interfaces of these steps when building. Step 27's MCP chat limits do not automatically cover built-in agent tools. |

The earlier [accessibility and narrow-window proposals](package-proposals.md) A5 and A9 give us real trials. B19, access to the screen and pointer of the person's desktop, stays separate.

## How it looks

### Setup

**A setting of the project, off by default** (decided on 2026-12-31): the row **GNOME Development** in the dialog of **Edit…** on a [project's page](../../../documentation/projects.md). Here a project is the record of [step 23](step-23.md), not a folder. While it is off, the row is all that is seen of this step: no group in an agent's tools, no **Check Setup**, no skill, and no mention in generated instructions or tool definitions. So it is in every session that is in no project. Tureen does not suggest the setting when it meets a GTK project, since many who open one do not develop for GNOME.

- **Looked at as a run begins,** as the project's notes and plans are, and not copied into a session. A session begun before has it from its next run on. A run under way keeps what it began with, also where its session is moved meanwhile. The [queue rule](#wp-518-choosing-the-tools) also preserves what the person chose for a message before that run began.
- **It grants nothing,** as no project does. Folders are granted as before, and what starts a program is asked about as before.
- **It is no layer of settings,** which step 23 [decided against](step-23.md), partly since a change to a project would reach into sessions begun long ago. This one does reach them, by their next run. But it replaces nothing a person set: Preferences has no such setting, and a list of tools somebody chose stays as it is.
- **What it costs:** a folder in no project has no tools until a project is made of it, each project is switched on by itself, and as with all of a project that is done in the window alone. `tureen run --project` goes by it. The command `gtk-check` needs neither a project nor Tureen.

With the setting on, the tools of the project's agents have a **GNOME Development** group, available with a working folder. Its tools are on where nobody changed the agent's list of tools. A list somebody chose, a saved agent's too, stays as it is and has them off until they are switched on there, and Small Model has them off. Each has its own switch. Opening a repository never executes its build files. **Check Setup** is then on the project's page. The people this is for are developers, so a plain list with commands to copy is enough.

```text
GNOME Development                                  [Check Again]

Working in       Native command sandbox
Project target   GTK 4.22 or later, Adwaita 1.9 or later
Available here   GTK 4.22.4, Adwaita 1.9.1

API lookup             Ready             [Details]
Reference text         Partial           [Missing packages]
Project checks         Ready             [Choose checks]
Window snapshots       Ready             [Try a sample]
Accessibility          Unverified        [Test the connection]
Keyboard input         Unverified        [Test the connection]
```

This is an example, not a reading of the current folder. Expanding a row gives the evidence, which programs would be started by a deeper test, what is still possible and how to fix a failure. **Copy Command** copies text. **Check Again** reruns discovery. Offer a deeper probe separately using only a shipped sample. The command line should provide the same facts through a proposed `tureen tools check gnome --folder … --json`, subject to fitting the existing parser in WP-518. A folder can be shared by [two projects](../../../documentation/projects.md#how-runs-behave). Use `--project` for the setting. With the folder alone give the environment facts and leave project eligibility unspecified.

### A run and its review

> In the Delete Note dialog, keep both choices reachable at 360 pixels with large text. Check English and Arabic. Try the keyboard and include a before and after.

1. The agent reads the project's target and finds the fixture named `delete-note`. (The project here is a made-up notes application.) The person sees the executable, fixture, folder, checkout, isolation, allowed writes and limits on the execution card.
2. The runner starts a private application using synthetic data. The agent records the window, the relevant controls and their bounds. It reproduces the failure **before** editing. It may build while the window is open, whose answers then say that files have changed.
3. A fresh session repeats the scenario against the changed build. The text report is sufficient for a model without vision. A person can open the paired images in the timeline. An enabled vision model can request a crop.
4. The agent records remaining uncertainty. A developer may keep the steps as a test or choose a new visual reference after examining the change.

```text
Delete Note      360 × 800    Large text    Arabic, RTL
Check                     Before                 After
Both choices reachable    Second off screen      Passed
Focus after dismissal     Lost                   Returned to list
Name exposed by AT-SPI    Unavailable            Unavailable
Image                     [Before]               [After]     [Difference]

2 checks passed, 1 unavailable. Accessibility review incomplete.
[Repeat]  [Show details]  [Save as test…]
```

These are invented outcomes to show the presentation. A repeat starts a new run with current permissions. A screenshot, name in XML or invoked action cannot by itself prove keyboard navigation or what Orca speaks.

## How it is built

### What an agent can call

**Seven tools, and an eighth later** (decided on 2026-12-31): one for each kind of question, each with simple arguments of its own. The first draft had eleven. `gnome_environment` went into `gnome_check`, `gtk_audit` into `gtk_inspect` and `gtk_interact`, and `gtk_compare` into `gtk_capture`, since a model could have reasonably called either of two. Nothing they did is left out.

Each tool has a switch of its own. Risk is judged for each call and not for a tool, as [the git tool](../../../src/tools/git.py) has it, so looking and doing can stand in one. An operation takes only its own fields and refuses another's in words. Give the model only the relevant definitions, with a short example for each. Keep identities and arguments typed. No generic method dispatch, expression evaluator or arbitrary D-Bus client.

| Name | What an agent asks by it | Operations | What it reaches | Packages |
| --- | --- | --- | --- | --- |
| `gi_lookup` | Does this API exist, and since when? | Search, inspect, members, documentation, compatibility and binding information | Installed metadata or granted XML, optionally a separate binding check | 519, 520 |
| `gnome_check` | What is available here, and is this project sound? | Capabilities, versions, target and missing requirements. Build description, UI, CSS, resources, actions, schemas, translations and packaging | This run's environment and allowed folder. Separate passive parsing from running a tool. | 517, 518, 521 to 524 |
| `gtk_session` | Open the window. What did it print? | Start a named fixture or approved launch, status, logs with GTK's warnings, stop | One bounded session owned by this agent | 525, 526 |
| `gtk_inspect` | What is in the window, and is it accessible? | Accessible or widget tree, node, layout, focus, actions and selected changes. The accessibility rules, with their evidence | Scoped queries on that session, or a recorded observation | 527, 528, 530 |
| `gtk_interact` | Do this, and what changed? | Find, focus, activate, enter fixture text, select, scroll, resize, key, wait and assert, one or several at once. A walk through the window by keyboard | Only controls in that session | 529, 530 |
| `gtk_capture` | What does it look like, and what is different? | Render a UI, take a window or widget snapshot, crop, variants. Compare two, show changed regions and compare measurements | A contained fixture or a supported private display, session artifacts and explicitly granted references | 531 to 533 |
| `gtk_scenario` | Does the saved test still pass? | Check, replay and report a sequence of supported operations | The same individual checks and approvals as direct calls | 537 |
| `gnome_trace`, later | What happened meanwhile, and how fast? | Watched properties and signals, private service calls and performance | A named target in the private session | 534, 535 |

Saving a file uses the normal file tools. Reading a report uses `read_result`. Viewing an image uses `view_image`. A second model is asked only through existing enabled tools, with the normal model choice, data disclosure and spending rules. No vision model is required to produce a comparison.

### Permission and process boundaries

- **Selection.** Ordinary agent runs in a granted folder, begun in a project with [the setting](#setup) on, including through `tureen run --project`. Sub-agents may inherit a subset and have separate sessions. Preserve plan-first and review limits. No new permission for chats, recipes, an outside MCP client or an agent it starts. A saved selection, imported agent or project instruction cannot grant a folder, enable a service or buy a model call.
- **Reading.** Use the existing path and secret checks for project files, references and exports. Bound file counts, XML depth, bytes and decoded pixels before parsing. Reject external entities and out-of-scope includes, including through symlinks. Metadata, markup, text in a widget and build output are untrusted data. Treat a project's own typelib as executable input unless separately established safe.
- **Execution.** Starting a build, importing code, loading a UI that constructs objects, running validators on project inputs, launching an app, activating an action or sending input follows command policy. Check the underlying operation again after resolution. Divide mixed tools by risk in the executor and their schemas so that a read-only caller cannot select an active operation. For a batch, check every member and record each result. An approved launch cannot authorize another executable or a later write. A rebuild of the same one is no other. Use [the same checks for replay](#wp-537-repeatable-scenarios) from the first batch in WP-529.
- **Isolation.** Run the application, test display, private buses, test services and any project adapter inside a containment boundary. Give the test app a disposable home and XDG directories, memory settings, private sockets, no inherited desktop addresses, no keyring, no production credentials or model endpoints and no network by default. Never substitute the user's session if setup fails. The project is read-only to the test app unless its fixture asks to write ([WP-525](#wp-525-the-private-test-session)). Use a disposable output directory. Any source writes follow the folder rules. A build that needs network access goes through an explicitly authorized command separately.
- **Ownership.** Keep the daemon, CLI, search provider and bridge free of GTK imports. A helper installed with the app owns toolkit objects on its own GLib main thread. Scope it to run, agent, folder, checkout and launch generation. Use the private socket pair of WP-525, bounded typed messages and deadlines. Persist neither access tokens nor live object pointers. A helper cannot command the engine or obtain new grants. Use the existing reaper for process creation and termination. Prove cleanup after cancellation, crash, restart and a lost host connection before enabling each backend.
- **Evidence.** Only the test session is visible. Suppress password and secret values at collection. Omit arbitrary entry or document contents by default. Limit logs and sensitive properties. A text redaction cannot make an unknown screenshot safe. Require fixture data for automatic capture, block or mask protected regions and decline capture when the promised protection cannot be established. Make provider-bound image requests explicit. Keep raw render nodes and traces local unless deliberately exported through a permitted path.

### The helper, a program of its own

Decided by the user on 2026-12-31: what works with windows is a program that also runs without Tureen. `gtk-check` is a working name.

- **What it does.** It starts the hidden desktop and its bus, opens the fixture, reads the accessibility tree, presses keys, takes pictures, compares them and replays scenarios.
- **Where it is.** In Tureen's repository, in a folder of its own with a build file of its own. It imports nothing of Tureen's, as [the diagram helper](../../../src/diagrams/helper.py) does today. A test beside [the architecture tests](../../../tests/test_architecture.py) is to hold that.
- **How it is installed.** With Tureen by Tureen's build. Without Tureen by Meson from its own folder (decided on 2026-12-31). Other packages of it wait until a project asks.
- **Started by Tureen,** it runs contained, through the runner and the reaper, and speaks lines of JSON over the private socket pair of WP-525.
- **Started as a command,** such as `gtk-check replay delete-note.json`, it needs no Tureen on the computer. It reads the same scenarios with the same interpreter and gives the same results.
- **What stays Tureen's:** permission, the granted folders, containment, approval cards, stored images, the link to a task and what a model is sent. The helper decides none of it and cannot ask for more.
- **Without Tureen** it still makes its own display and bus, and never falls back to the person's. It does not contain the project's code. Its manual says so, and leaves that to the CI job or container it runs in. Whoever types the command has chosen to run that code. State that the private desktop alone offers no protection from the code. Use trusted projects or supply isolation around the entire command, including the hidden shell.
- **Its words.** It answers in codes and values, with plain English on a terminal. Tureen words the codes for its own window, in all 14 catalogues.
- **What others rely on has a version** from the first release: the scenario file, the JSON report and the exit statuses. What goes over the socket pair is between Tureen and the helper installed with it, and may change.
- **MCP is for later.** Tureen itself would not use the helper that way: one running server is shared by the window and commands, and the folders of its sandbox stand in the server's settings, not in the run.

### Two ways to observe an application

1. **External.** [AT-SPI](https://docs.gtk.org/atspi2/class.Accessible.html) can expose roles, names, states, actions and relations without changes to the application. Restrict discovery to the private bus and identify the launched fixture, even when two windows share a title. It can work for applications written in several languages. Report unavailable information explicitly.
2. **Cooperating application.** The project builds [gtk-mcp](https://github.com/alex-oleshkevich/gtk-mcp)'s library into its development build, by one call. It walks GTK's widgets, measures them, takes pictures of single ones and finds controls by the ids of UI files ([WP-528](#wp-528-the-gtk-widget-tree)). It has a form for Rust and one for C, Python and JavaScript. No production debug listener. A running [GTK Inspector](https://docs.gtk.org/gtk4/running.html) is an interactive aid, not a supported remote protocol.

Use scoped, short-lived node references, namespaced by tree and generation. Prefer fixture IDs, then a buildable ID or a verified accessible ID, then role, name and parent. Reject ambiguous matches. GTK leaves [accessible ID uniqueness](https://docs.gtk.org/gtk4/method.Accessible.get_accessible_id.html) to the implementation. Do not equate child indexes across the two trees or reuse a virtualized row after it was rebound. Return the matching evidence and a way to query again.

**Which window.** In [the trial](#which-window-and-which-row) the same editor could have two windows with all the same identifying words. Start with the launched application and its private bus owner. Keep a record for each window, scoped to that launch, with the shell's stable sequence, GTK window path where supplied, AT-SPI peer and object path, and any gtk-mcp window reference. Match by observed creation, parentage and active state, using the application window ID where the mapping can be verified. The numbers in the different systems need not coincide. Keep observations separate where the match is uncertain. Require one verified target for action or capture. Retire its references when the window closes, its peer changes or the connection is lost. A new window of the same name gets its own record.

## The packages

Each package leaves a working application. A partially implemented tool offers only the operations that have passed their checks. Tests named here are acceptance criteria for the package or CI. Use the project's [rules for local checks](README.md#how-the-tests-are-run-since-2026-12-24). Install new modules and helper entry points in Meson, include them in the build stamp where applicable, and translate new user-facing words as each package lands.

In build order (agreed on 2026-12-31), which is not that of the numbers. These stay as they were given:

| Package | What | Size |
| --- | --- | --- |
| [WP-517](#wp-517-what-is-available-here) | What is installed and what works here: versions, missing packages and what the actual runner allows | M |
| [WP-518](#wp-518-choosing-the-tools) | The project's setting, the tools and their permissions, **Check Setup** and the command | L |
| [WP-525](#wp-525-the-private-test-session) | The hidden Wayland desktop and its private buses, contained, with its limits and its end | L |
| [WP-526](#wp-526-launching-a-fixture) | Start an application with test data, know when it is ready, keep its messages, and say which build was tested | L |
| [WP-527](#wp-527-the-accessibility-tree) | Windows, controls, their states and the rows of a list, read over AT-SPI | L |
| [WP-531](#wp-531-window-and-widget-snapshots) | Pictures of a UI file, of a window by its number and of its menus and dialogs | L |
| [WP-529](#wp-529-interaction-and-assertions) | Several steps at once by the meaning of a control, real keys apart from that, and what is expected after | L |
| | **[Stop and look, the first](#stop-and-look)** | |
| [WP-528](#wp-528-the-gtk-widget-tree) | Why a layout is as it is, through gtk-mcp where a project has built it in | M |
| [WP-530](#wp-530-accessibility-checks) | Checks of names, roles, relations, changes of state, the keyboard and contrast | L |
| [WP-532](#wp-532-display-and-language-variants) | The same window at other sizes, scales, themes, languages and directions | M |
| [WP-533](#wp-533-comparing-two-builds) | Pictures, measurements and controls of two builds compared | L |
| [WP-537](#wp-537-repeatable-scenarios) | A test saved as a file, replayed by an agent and in a project's own CI without Tureen | L |
| | **[Stop and look, the second](#stop-and-look)** | |
| [WP-519](#wp-519-installed-apis) | Types, properties, signals and functions of the installed libraries, looked up offline | M |
| [WP-520](#wp-520-documentation-and-compatibility) | Their documentation, since when each is there, what is deprecated, and the language bindings | L |
| [WP-521](#wp-521-the-project-and-its-build) | What a project targets and how it is built, and its builds and tests run by the rules for commands | M |
| [WP-522](#wp-522-ui-files-and-resources) | Checks of UI files, templates, CSS, Blueprint and GResources | L |
| [WP-523](#wp-523-actions-and-settings) | Checks of actions, menus, shortcuts, desktop actions and GSettings | M |
| [WP-524](#wp-524-translations-and-distribution) | Checks of translations, desktop files, AppStream and Flatpak manifests | M |
| [WP-534](#wp-534-desktop-services-in-tests) | Stand-ins for D-Bus services and portals in a test, and `gnome_trace` | L |
| [WP-535](#wp-535-responsiveness-and-object-lifetime) | Stalls, drawing, memory and objects that are kept too long | L |
| [WP-536](#wp-536-evidence-in-a-review) | Results and pictures in a review, beside the task they belong to | L |
| [WP-538](#wp-538-the-gnome-development-skill) | A skill that teaches which tool to use when, for small models too | M |
| | **[Stop and look, the third](#stop-and-look)** | |
| [WP-539](#wp-539-setup-instructions-and-release-checks) | The user's pages, the list of packages to install, and the last checks | M |

**Why this order.** The window comes right after the setup, since it is the least certain part and what an agent has no other way to do.

**What needs what.** WP-517 and WP-518 need [WP-516](step-25.md#wp-516-gtk-422-throughout-tureen) of step 25, and step 27's environment and actual runner rules. All others need these two.

- **The window,** WP-525, 526, 527, 531 and 529, needs nothing more here. It goes by [step 26](step-26.md)'s locks and checkouts.
- **Better testing,** WP-528, 530, 532, 533 and 537, needs the window. AT-SPI and gtk-mcp can each work alone. A stored pair of images can be compared after both sessions end.
- **Lookup and checks,** WP-519 to WP-524, need the setup alone. Source-only checks need no session.
- **WP-534, 535, 536 and 538** need the packages before them, and step 25's tasks and step 26's reviews and worktrees where present.
- **WP-539** needs all of them.

**For any GTK application** (the user's word on 2026-12-31). The tools are for building anything with GTK, and Tureen is one project among those they are tried on. So no tool, rule, message, shipped example or skill of this step knows a file, a widget or a fixture of Tureen's. Each package is tried on an application that is not Tureen before it is tried on Tureen, and by WP-527 on ones in C, Vala, Rust and JavaScript as they are installed.

**WP-516, GTK 4.22 throughout Tureen, is built in step 25:** [its section](step-25.md#wp-516-gtk-422-throughout-tureen), moved there by the user on 2026-12-31, with its number kept. This step begins at WP-517 and takes the new minimum as given. Two things that stood in WP-516 are left in this step and are not built there:

- **Replacing librsvg or Cairo with [Gtk.Svg](https://docs.gtk.org/gtk4/class.Svg.html)** for [equations](../../../src/math_render.py), [diagrams](../../../src/diagram_block.py) and icons. It accepts a subset and can drop unsupported features. Keep librsvg, Cairo and the existing image limits until rendering, export fidelity, performance and sandbox behaviour are proved on the actual corpus. No package of this step has it yet.
- **The new capture path for the layout tools,** [layout capture](../../../tools/review_layout.py) and [history capture](../../../tools/review_history.py): a widget paintable or supported snapshot path, compared against backgrounds, shadows, corners, themes and scale. It belongs with [WP-531](#wp-531-window-and-widget-snapshots).

### WP-517. What is available here

Use [the Ubuntu table](#ubuntu-desktop-2604-lts) and [step 27's working environment](step-27.md#wp-510-date-time-and-working-environment-in-chats-and-agents). Build a headless inventory with one entry per capability, not one boolean for “development mode”.

- Record runner, runtime or SDK, platform, project target with source, observed library and binding versions, evidence, status, reason and remedy. Distinguish **available**, **partial**, **missing**, **blocked**, **untested** and **failed**. A missing command is different from a missing permission. Preserve the results for each backend.
- A passive check examines trusted installation locations and granted data. Avoid project imports, shell startup files, the project's PATH overrides, package-manager calls, network and launching a display. Register each active probe when its backend lands. Until then its status is **untested**. The separate probe runs shipped fixtures through the intended runner, starting with WP-525. Check actual operations, including a private accessibility round trip and an image diff. Never accept a successful process start alone.
- Cache by runner, effective grants, installation and relevant executable or metadata changes. Invalidate on **Check Again**, changed host access, changed folder, SDK or worktree and failed use. Recheck the permission at call time. Offer only a short capability summary to the model.

**Done when** tests cover typelibs without XML, GTK binaries without a usable display, a blocked sandbox with bwrap on disk, a wrong-version SDK, a missing namespace, a fake executable first on a project PATH and newly installed tools becoming available without recreating the project.

### WP-518. Choosing the tools

Register a named development source in [the registry](../../../src/tools/registry.py) and wire it through presets, the run's effective tool set, the executor, tool cards, the CLI and saved agents. Make tools individually selectable under one group. Keep selection separate from availability and permission. Preserve previously saved choices if a package is temporarily missing and explain omitted tools. Include disabled-tool handling and a way to disable the group for one session.

- **The project's setting first.** Add the one of [Setup](#setup) as a field of the project's own row, off by default, with a step of the schema, and give it to `projects/put` and `projects/get`. It does not belong in the project's `defaults`, which a new session copies.
- **Offered as the tools of a project's plans are** ([WP-466](step-25.md)): a source that is named only (`NAMED_ONLY`), in the default list of an agent, and taken out of a run's tools as it begins (`tool_set` in [the loop](../../../src/agent/loop.py)) unless it began in a project with the setting on. The tab shows and counts them by the same rule. So a list nobody chose has them, and one somebody chose is left alone.
- **A queued message.** Apply [WP-511](step-27.md#wp-511-message-queuing-in-chats-and-agents) to the offered tools and skill as well. Save the effective selection, including what an untouched list offered. Switching the project on later adds nothing to that message. If it is switched off and a saved choice can no longer be honoured, hold the item for review. A project move follows WP-511's own hold rule. Check again after compaction and in the transaction accepting the message. Store the project's eligibility with the run, as [WP-467](step-25.md#wp-467-what-agents-are-told) keeps what it began with. Use it through a pause, an approval and the resumption of a waiting run. Always recheck current grants and restrictions.
- **Where they are not offered** they are in no list, of the window, the command line or `tools/list`. A saved agent or an imported configuration that names one keeps the name, runs without it and says so. `tureen tools check gnome` still answers when typed, and says whether the named project has the setting on where one was given.
- Implement the rest of [Setup](#setup), the first operation of `gnome_check`, which says what is available and runs nothing, manual recheck and versioned package hints. The person and the agent receive the same effective capability facts. A user can inspect a missing capability even when its tool is unavailable.
- Measure schema overhead on a small context. Offer a compact group of applicable tools and keep rare operations out of ordinary runs. If reusing search, extend the existing discovery mechanism explicitly and preserve the distinction between built-ins and identically named outside tools. Always re-enter the normal executor.
- Keep later operations absent until implemented. Give each an explicit read, execute or write policy, including through saved scenarios. Refuse stale session references and calls without the required grant, including calls named in an imported configuration.

**Done when** with the setting off, and in no project, a request of a new agent is byte for byte what it was before this step and nothing but the setting's own row shows a word of it, a chat of the project and an agent of another project carry no development schemas with it on, a session moved between two such projects follows the new one from its next run, a chosen list of tools is not changed by it, a selected folder shows a useful partial installation, CLI JSON agrees with the window, and disabled tools, parent limits, plan-first, MCP and review restrictions survive replay and discovery. Test both directions of a switch with a message queued, during an approval and after a move. Check the skill as well when WP-538 lands.

### WP-525. The private test session

Build the session boundary before accepting project code, and with it the first part of [the helper](#the-helper-a-program-of-its-own): its folder, its build file, its protocol and the test that it imports nothing of Tureen's. Start with a small shipped fixture, a native contained command and no access to the outside network. Reuse [the runner](../../../src/tools/runner.py) and [the reaper](../../../src/engine/reaper.py) with a fixed argument vector and a dedicated control channel separate from merged stdout and stderr. Never leave an untracked child. Most of what follows was [tried in Tureen's own sandbox](#what-was-tried) on 2026-12-31. Its [scripts are kept](tools/wp-525-trial/README.md) as a start. They are a trial, and nothing of the package is built.

- **The project is read-only** (decided on 2026-12-31). The session cannot change a file there, so it does not take the folder's turn, and builds, tests and edits go on beside it. What the application saves goes into the session's private folders.
- **A fixture may ask to write.** Its description says so, which grants nothing. The launch is then asked about **as a command in that folder is** (decided on 2026-12-31), by its trust level and the run's answers, since an agent's command can already write there. The card names the executable, its arguments, the checkout and that it writes. A yes holds as it does for a command, and a rebuild does not ask again. A changed description or grant is looked at anew. Refuse where the run must stay read-only, including a review without **May Change Files**. Hold the folder's turn for the life of a writable session, through teardown, following [WP-480's lock order](step-26.md#wp-480-one-guarded-way-to-git). Another command can wait with a deadline or the person can close the window. Inspection, control and stop never take the turn.
- **Moving between worktrees.** Both kinds of live session count as a running command for [WP-497](step-26.md#wp-497-worktrees-by-an-agent). Stop the fixture before switching. After the move resolve grants, configuration and the build again, including [WP-495's restrictions](step-26.md#wp-495-what-reviewers-say) for a pull request. To compare checkouts keep the first result and launch the second fixture in its own checkout.
- **The control channel is a socket pair** given to the helper as one more open descriptor, which the runner cannot do yet and must learn. Not a pipe, which a process of the same user can open through `/proc`. The helper closes itself to others (`PR_SET_DUMPABLE`), keeps the descriptor from what it starts, and takes only what comes over it as an answer.
- **An application can still lie about itself.** It shares the bus with the shell and could change what the shell answers or shows. The sandbox keeps it from everything else, but a report on a hostile application is no proof. Say so in the guide.
- **Memory is not limited** by Tureen's runner today, for any command. The trial looked at the sandbox's use ten times a second and would have ended it past a bound. Do the same for a session.

- Create private runtime, config, cache, data, state and home directories and distinct app identities. Drop inherited display, session, system and accessibility bus addresses, activation tokens, credential variables and agent sockets. Hide the actual sockets and inherited file descriptors as well. Start only private services with controlled activation. Verify isolation inside containment, including abstract sockets where relevant. Test with a harmless sentinel on a second private bus.
- **Never `dbus-run-session`, nor the system's own list of services.** On 2026-12-06 a bus started so on the development machine activated the desktop's portals. The second document portal unmounted the first one's folder, after which no Flatpak application would start, and the keyring was looked for. Start `dbus-daemon` with a configuration of its own whose one folder of services holds `org.a11y.Bus` alone, and add a test service only by name. [This worked in the trial](#what-was-tried).
- **Hide `/sys/kernel/security`** with an empty tmpfs in the session's profile, or Ubuntu's `dbus-daemon` refuses every connection. It is the one line the session's profile has more than an ordinary command's, which stays as it is. The accessibility bus is a second `dbus-daemon` with a configuration of its own, so switching AppArmor off in ours alone would probably not do. That was not tried.
- **A hidden Wayland desktop and nothing else** (decided on 2026-12-31). The first build starts `gnome-shell` with `--headless --wayland --no-x11 --unsafe-mode` and one virtual monitor. `mutter` comes after it, for CI machines: in the trial it took about half the memory and the same keys, but it needs another way to take pictures. X11, Xvfb and Broadway are not built. GTK [has deprecated its X11 and Broadway backends](https://blog.gtk.org/2025/02/01/whats-new-in-gtk-winter-2025-edition/) and means to remove them in GTK 5, and what is tested should be what people run.
- **`--unsafe-mode` opens the shell's `Eval` and its pictures to everything on its bus,** the fixture among them. In Tureen it is given to this shell alone, on the private bus inside containment. The [standalone command](#the-helper-a-program-of-its-own) leaves isolation to the caller. A test shows that a fixture that calls them reaches nothing its sandbox did not already let it reach.
- **These calls are GNOME's own and promised to nobody.** A new GNOME may change them. Try each as the session starts, and where one is gone answer **unavailable** with the GNOME version found and the versions it is known to work with. Keep them in one module of the helper, so that `mutter` or a later GNOME is a second way and no rewrite.
- **A second private `dbus-daemon` with no services** stands in for the system bus, which `gnome-shell` looks for.
- **When the desktop is ready:** its overview is closed, the virtual keyboard has sent a Shift, and the fixture's window is active. Without the Shift [the first key is lost](#what-was-tried).
- **One fixture to a session.** A UI file is rendered in a session of its own. In one trial [the fixture lost the focus](#what-was-tried) to one, which could not be brought back later nor explained.
- Record the compositor with its version, the renderer, the actual scale and the observed abilities.
- Where the desktop cannot start, say why and offer the checks that need none. Never fall through to a real display, desktop accessibility registry or user services. Tureen also refuses an uncontained launch. In the Flatpak there is no session in the first build.
- Give start, operation, idle and total timeouts, resource and output bounds, one owner per session and explicit stop. Register cleanup before each next launch step. Have the kernel end each helper program when the one that started it dies (`PR_SET_PDEATHSIG`), and look for a parent that was gone before that was set, as WayDriver does. Close the complete sandbox and its temporary data on every exit, including partial setup, run end and orphan recovery. Never signal a process group or a reused PID.

**Why not WayDriver** (decided on 2026-12-31). [WayDriver](https://github.com/BohdanTkachenko/waydriver) 0.3.10, under Apache-2.0, starts a hidden `mutter`, reads windows over AT-SPI, presses keys and takes pictures. Its source was read and it was not run.

- It starts its bus with `dbus-daemon --session`, so with the system's own list of services, which is what the second point above forbids. It brings no containment of its own.
- Its releases hold no built program. A developer would need Rust and development packages, or Docker, and `mutter`, which Ubuntu Desktop does not install. Its pictures come through PipeWire.
- What it would save already [worked in the trials](#what-was-tried) with what Ubuntu Desktop has.

Three things of it are taken as ideas: the end of helper programs here, waiting for a control in [WP-529](#wp-529-interaction-and-assertions), and stand-in services in [WP-534](#wp-534-desktop-services-in-tests). Its recording of video and its finding of text in pictures are left out.

**Done when** two simultaneous sandbox fixtures in different folders cannot observe each other, inherited session addresses are ignored, stdout cannot impersonate a control reply, a build runs beside an open window, a window with leave to write holds the folder's turn, and cancelling at each stage leaves no display server, private bus, application, usable handle or held turn. The trial's checks are tests here, and they pass on a CI machine too. A machine without safe containment retains passive checks. Also try switching worktrees with a read-only window open and stopping a writable window while a command waits.

### WP-526. Launching a fixture

Implement `gtk_session` on that boundary. A project may describe one or more fixture names, executable and argument vector, required build, known data inputs, expected window, readiness condition and whether it must write into the project's folder. Treat repository configuration as untrusted. Resolve and show the actual command and data access before starting. Use a fixed argument format, forbid shell substitution in the fixture description and recheck trust after changes. An explicitly selected launch can work without a description file.

Define states starting, ready, stopping, ended, failed and expired. Ready requires a matching target window or an explicit fixture handshake plus bounded event settling. Record the last observed condition on timeout. Capture bounded stdout, stderr, exit status, GTK and GLib diagnostics, warnings and criticals as they arrive. Deduplicate repeated messages with counts. A diagnostic run may opt into [fatal warnings](https://docs.gtk.org/glib/running.html) for this process only. Keep logs available after exit.

**Which build was tested.** The window stays open beside a build, and can then hold old code and new files at once. So each answer says whether the files are still those it was started with.

- **Look before the start and with each answer.** For every file and folder of the checkout keep the time, size, number and `ctime`. With `ctime` a file [changed and changed back](#which-window-and-which-row) is noticed as well, so no copy of the inputs and no constant watch is needed. The first look ends before the application starts. Leave out `.git` and what WP-490 leaves out.
- **Two things can be wrong.** **Changed:** a file differs, with the first few named. A changed permission counts too, which errs on the safe side. **Unverified:** a command of Tureen's was running in the folder as the window was started, or the look could not be finished. A build begun outside Tureen that touches nothing in between is not seen. Say so in the guide.
- **Neither can prove a fix or replace a baseline.** Both are good for exploring. Finish the build and repeat in a fresh window. Earlier evidence stays with the build it was of.
- **Record with it** the checkout's ID from [WP-490](step-26.md#wp-490-worktrees-made-safe), the revision, whether there are local changes, the fixture and the executable.

**Who may reopen the evidence.** Its session, as with any other result under a handle today (decided on 2026-12-31). It is not tied to a project: a project [is no wall](../../../documentation/projects.md#what-a-project-is), and a command's output can be read after a move as well. What [WP-467](step-25.md#wp-467-what-agents-are-told) guards is the text of a project's plans. A rule for all that is under a handle would be a package of its own. Another session cannot open it, and a sub-agent gets what sub-agents get today. [WP-536](#wp-536-evidence-in-a-review) adds the review interface.

Supply a minimal example of a small application that is not Tureen, which is what the guide shows, and for Tureen's own tests a Tureen fixture with a fresh database, mocked hosts, no real sign-in or keyring and a distinct application ID. Show how another project supplies test data, translations and an initial page. Never start an installed single-instance application against live user data to find its window.

**Done when** a clean sample, a slow window, a wrong app ID, a build replaced between the yes and the start, early crash, warning flood and forced stop all give different, bounded outcomes. A real Tureen instance receives no activation. A build beside an open window, a launch during a build, and a file changed and changed back are each named in the next answer. Another session cannot read a log by its handle.

### WP-527. The accessibility tree

Use the private accessibility registry in a bounded observer. Probe a known fixture button by name and role, verify state before and after an independently triggered change, and wait for disappearance. Record separate support for observation, actions, text, events, relations and coordinates. A missing peer, an empty registry and an application with no exported controls have distinct diagnostics. Start with a required positive test on an equipped CI runner and a deliberately unavailable backend.

Expose rooted, paged queries through `gtk_inspect` for windows, roles, names, descriptions, relations, states, bounds, focus and action names. Observe a bounded interval of relevant events. Restrict roots to the expected target and its owned dialogs. Avoid querying protected text at source. Handle slow peers, disappearing objects, cycles, missing coordinates and inaccessible virtual children without hanging a run. Track window creation, removal, focus changes and modal ownership from the first observation. Keep the shell's active window, the active accessible frame and the focused control distinct. A popover can take keyboard focus while its parent stays the shell's active window. In a list [the same path can name another item](#which-window-and-which-row), so a reference to a row holds its position, the number of items and its text. GTK gives the first two to AT-SPI by itself. Look at all three before the reference is used, and refuse it where one differs. Rows that look the same and changed places cannot be told apart so. Use a key of the fixture's where it gives one. Try `GtkColumnView`, `GtkGridView` and `GtkListBox` first. Where a list gives no position, its references end with a scroll.

**Done when** an unmodified sample exposes an actual toggle change over AT-SPI, a second application is excluded and a protected entry never appears in results. With the accessibility bus withheld the answer is **unavailable** with the reason. A zero-node read must not count as a passing audit. Open two drafts with the same title and accessible ID. Follow a menu, a modal dialog and the return of focus. Close and replace a draft and refuse the old reference. Scroll a list of equal rows until one is used again, and refuse its old reference.

### WP-531. Window and widget snapshots

Use three explicit capture paths. The second comes with [WP-528](#wp-528-the-gtk-widget-tree), which is built after this package. Render a standalone GtkBuilder object in the private display, take a picture of a widget through gtk-mcp where the project has it, or capture a verified target window by the hidden shell's own picture of it. Describe the surface and exclusions, including whether transient popovers, decorations and child surfaces are visible. A single widget snapshot cannot prove a dialog is absent. An unsupported capture is a legitimate result.

- Require a mapped, allocated target, observed dimensions and readiness. Disable incidental animations for reference images. Record scale, direction, fonts, theme, toolkit, locale, renderer, fixture revision, capture method and masks. Take a crop by bounds when requested. Reject zero-sized, overlarge, out-of-range or malformed results before decode or storage. Do not inline base64 in a model's context.
- **A window is photographed by its number,** and not as the one that is active, since [the active window can change](#which-window-and-which-row) in between. Ask the hidden shell for the picture of that window's actor. In the same call have it give the window's geometry, its transient windows and which window is active, so that all of it is of one moment. A window that is gone is refused. This goes by the shell's `Eval`, one of [the calls promised to nobody](#wp-525-the-private-test-session), so try it as the session starts. Where it is gone, take the active window's picture, compare which one is active before and after, and discard it where that differs.
- **Menus and dialogs are windows of their own.** The editor's open menu was missing from the picture of its window and came out whole by its own number. So a picture of a window names the ones that belong to it, and each can be asked for. A picture of the whole hidden desktop shows them together. Do not infer from one window's pixels that a menu or dialog was absent.
- **A settled picture.** [gtk-mcp 0.3.1](https://github.com/alex-oleshkevich/gtk-mcp/blob/v0.3.1/docs/tools.md#L39) may return an earlier frame with `stale: true`. Reject it and report the reason. Even `stale: false` occurred during a transition. Require the expected state and evidence of settling, such as the end of the transition and stable frames within a deadline. A moving frame can illustrate a problem if safe and labelled. It cannot establish a pass or become a reference.
- Keep images in the session, by [the rule of WP-526](#wp-526-launching-a-fixture), label them as evidence and store references separately from prose. An optional local thumbnail or paired comparison is visible to the person. A text model gets dimensions, findings and handles. A vision model may ask for the selected image under the run's data-sharing policy.
- An image captured from the person's desktop, a portal, a random PID or an unrelated live window is outside this tool's scope.
- **For Tureen alone, and no part of what others are given:** its own layout tools ([layout capture](../../../tools/review_layout.py), [history capture](../../../tools/review_history.py)) get their new capture path here, left from [WP-516](step-25.md#wp-516-gtk-422-throughout-tureen) as it moved to step 25: compare a widget paintable or supported snapshot path against backgrounds, shadows, corners, themes and scale before the tools share it.

**Done when** a GtkBuilder sample and a fixture window both produce viewable images, an unregistered template explains what is needed to show it, another private window never enters a window crop, and protected content, oversized input and failed renderers yield no unintended image artifact. Photograph a window while another is made active, in both directions, and a menu by itself. With WP-528 also test a widget, a cached earlier frame and a fresh frame during motion. Use controlled events for the race so CI never relies on a particular timing.

### WP-529. Interaction and assertions

Implement semantic operations using an advertised accessibility action. Validate the window, target identity, generation, sensitivity and visibility immediately before each operation. Where the control is there but not yet visible or enabled, wait for it up to a deadline, as WayDriver does, and say what was missing when the deadline passed. The wait comes before the operation and never repeats one. Handle dialogs and list virtualization explicitly. Return the operation used, expected postcondition, observations, elapsed time and a fresh reference when appropriate. No retry of a possibly successful side effect after a lost reply.

Every call is a round to the model, so two rules keep them few:

- **`gtk_interact` takes several steps at once,** in the form a scenario's steps have. The form is fixed here, and [WP-537](#wp-537-repeatable-scenarios) puts the file round it, so a test an agent has just run can be saved as it is. Apply [the replay checks below](#wp-537-repeatable-scenarios) here, before there is a file format. The first failure at run time ends the list, and the answer says which were done and which were not. Bound the number of steps and the time of the whole.
- **Every step answers with what it changed:** where the focus is now, a dialog that opened or closed, the states that are different. An agent then seldom needs a second call only to look.

Support a **separate keyboard path** with the hidden desktop's own input, by `org.gnome.Mutter.RemoteDesktop` on the private bus ([tried](#what-was-tried)). Check the intended window and focused control before each key or chord. Follow owned menus and modals. If focus changes unexpectedly during delivery, release held keys, stop the batch and mark delivery uncertain. Never send the same input again to find out whether it arrived. A focus request, widget activation and a key actually delivered to the focused window are distinct operations. Check Tab, Shift+Tab, Enter, Space, Escape, arrows, mnemonics and modifiers, release held keys on interruption and detect a focus loop. Never synthesize input on the user's display. Wait for state, mapping, a signal or bounded stable frames. A sleep alone proves nothing.

**Done when** two same-named buttons require disambiguation, a modal blocks its parent, a disappearing control is not activated, and a sample whose button responds to an action but cannot be reached by Tab fails its keyboard test. An unsupported input backend cannot claim to have pressed keys. A list of five authorized steps whose third fails at run time does two, says so and leaves the last two undone, and a step that opens a dialog names it in its answer.

**[Stop and look, the first](#stop-and-look).**

### WP-528. The GTK widget tree

Say **why** a layout is as it is: which widget forces the width, what each asks for and what it was given. That can only be read from inside the application. Tureen writes nothing for it (decided on 2026-12-31) and uses [gtk-mcp](https://github.com/alex-oleshkevich/gtk-mcp), a library and a program under the MIT licence, [tried that day](#what-was-tried).

- **The project's choice.** Its developer builds the library into the development build and adds the call, as its [guide](https://github.com/alex-oleshkevich/gtk-mcp/blob/main/docs/embedding.md) says. Tureen neither ships nor downloads it, names the version it was tried with, and shows how for Python. Without it everything of the packages before still works, and a question about a layout is answered with what is missing.
- **How it is asked.** The helper runs the program `gtk-mcp` with `call`, inside the session's containment, with `GTK_MCP_DIR` in the session's private folder. What goes over its socket is its own affair and is not used. Keep it in one module of the helper.
- **A fixed version.** Look at the version as the session starts. One that was not tried is **unavailable**, with both versions named.
- **Reading alone.** The helper calls a fixed list of its reading operations: the tree, finding, one widget, its layout, chosen properties, its style and its picture. It sets no property or setting, applies no CSS, activates nothing and starts no application by it. An agent cannot name an operation. Acting stays with [WP-529](#wp-529-interaction-and-assertions).

What the helper adds, since the trial showed the need:

- **What forces a size.** Give the path and the measurements for the relevant orientation and constraint. Account for the container's layout, spacing, margins, equal sizes and wrapping. A largest child can explain a single long label. [Two children of 180 plus a gap of 12](#which-window-and-which-row) explain a minimum of 372 together. Give all contributing sizes or say what could not be established.
- **Which item a row represents.** A widget reference, its text, its accessible path and its mapped state can [all look the same after recycling](#which-window-and-which-row). gtk-mcp's own reference to a row is therefore not kept from one question to the next. Go by the row's position of [WP-527](#wp-527-the-accessibility-tree), find the widget anew and refuse where the two cannot be matched. Whether gtk-mcp gives the position itself was not looked at.
- **GTK's own parts** (title bar, scroll bars) are left out of findings, or marked as GTK's.
- **Its own look for secrets.** The secret fixture's text must not be in what comes back, whatever gtk-mcp promises.

Give logical coordinates, device pixels and unknown positions apart. Account for intentional scrolling, ellipsis, virtualization and unallocated widgets. Watching properties and signals comes with `gnome_trace`, from [WP-534](#wp-534-desktop-services-in-tests) on. A watch ends with the command that began it, so that needs gtk-mcp running as a server for the session, which was not tried.

**The risk is its age.** It was two months old when it was tried, with one author and nothing new since 2026-10-28. Its licence allows a copy to be kept up, should it be given up. That is decided if it happens.

**Done when** the single label and the pair that together force excessive width are explained in a Python and in a C or Rust sample, a scrollable table avoids a false alarm, focus can be traced through a dialog and an old row reference is refused after recycling even with identical text and the same accessible path. An application without gtk-mcp, and one with an untried version, retains its external checks and gets a plain explanation for missing layout data. No operation that changes something can be reached.

### WP-530. Accessibility checks

The rules that only look are an operation of `gtk_inspect`. What must press keys is done by steps of `gtk_interact`, a walk through the whole window by Tab among them.

Use the [GNOME accessibility guidance](https://developer.gnome.org/hig/guidelines/accessibility.html) to select test cases. Report each rule's observed value, expected value, evidence source, confidence, affected control, source location when known and next verification. Compare accessible names as exposed, including names derived from labels or relations. Check roles and interactive states, form relationships, descriptions, repeated unlabeled icon buttons, focus order, focus after removing a row, and reachability of controls when a dialog closes.

For dynamic content, capture selected events during a scripted change. Check a stream for both absent and repeated announcements. Report what was observed. Reserve speech, timing quality and task usability for a person using Orca. For contrast use resolved colours and backgrounds only when determinable, state the formula and threshold, and identify custom drawing, gradients and image backgrounds for visual review. Test style and size variants with WP-532. Keep confirmed failures, suspected problems, unsupported and untested checks separate.

**Done when** labelled and unlabelled controls, a changing toggle, a missing relation, a keyboard trap, a virtual list and a live status update all yield the expected findings. A blocked AT-SPI observer cannot turn an accessibility report green. Try it on two installed GNOME applications, and on Tureen's [approval card](../../../tests/test_approval_card.py) and [fold button](../../../tests/test_agent_pages.py#L827).

### WP-532. Display and language variants

Let the project define named variants. Start with a small affected set and show its case count and cost before expansion. Run fresh processes for changes that require startup configuration. Verify the **observed** window size, active translation, direction, theme, contrast, font scale, display scale and animation preference. Retain those values even on failure. A requested locale falling back to English is unavailable for that case. Forcing RTL alone tests layout, not translation.

| Suggested case | What to exercise |
| --- | --- |
| Normal and narrow | 1200 and 360 logical pixels, the project's minimum height and its normal height. Read actual allocations before judging overflow. |
| Breakpoint neighbours | Test just below, at and just above a real project breakpoint. Tureen's [window](../../../src/window.ui), for one, uses 800sp. [Scale-independent pixels](https://gnome.pages.gitlab.gnome.org/libadwaita/doc/1-latest/enum.LengthUnit.html) change with text scale. |
| Appearance | Light, dark, high contrast, increased text size, display scale 2 and reduced motion, first singly and then selected combinations. |
| Language and content | English, a long German translation, Arabic RTL and an actual project language with different glyphs. Include empty, loading, long, error and populated states where relevant. |

Use deadlines, a ceiling on generated cases and accumulated pixels, stop on cancellation and explain omitted cases. Prefer measurements and failing crops over a gallery of nearly identical screenshots. Compare reduced motion separately from the stable reference mode with animations forced off.

**Done when** a deliberately clipped Arabic-only label is found near a breakpoint, German fallback is reported, and a platform that refuses a resize reports what happened instead of claiming to have tested the requested width.

### WP-533. Comparing two builds

Compare two runs of the same named scenario, two artifact handles or a granted baseline against a new result, as an operation of `gtk_capture`. With [step 26's worktrees](step-26.md#wp-490-worktrees-made-safe), build independently using each checkout's own source and build directories. Look here whether a build directory belongs to its checkout, since [WP-521](#wp-521-the-project-and-its-build), which checks builds more widely, comes later. A plain folder can use a saved before capture. Record commit, dirty-state identity, fixture version and dependency differences. Never change the user's checkout, stash their edits or run code from an untrusted pull request without the existing checks.

Compare geometry, control names, roles, focus order and assertions alongside pixels. For like environments support exact comparison using [gtk4-rendernode-tool compare](https://docs.gtk.org/gtk4/gtk4-rendernode-tool.html) where supported, or a bounded local PNG comparison. Distinguish changed pixels from a command failure. Report dimensions, changed region boxes, counts, maximum change and a difference image. Treat dimensions changing as a finding. Never resize one side silently. Explicit tolerances and masks travel with the evidence and show excluded area. Explain incomparable font, renderer, locale, scale or capture changes and permit a clearly labelled visual review.

A visual difference alone has no judgement of intent. Show an optional side-by-side or overlay, and use stated assertions to decide pass or fail. Replacing an accepted reference is a separate, visible file change with the person's review. An agent cannot approve its own new reference by rerunning a failing comparison. Keep the build identity of [WP-526](#wp-526-launching-a-fixture) and the surface and frame checks of [WP-531](#wp-531-window-and-widget-snapshots) on both sides. Explain any gap before offering a verdict or a new reference.

**Done when** an unchanged pair matches, a moved button has both pixel and layout evidence, a name-only change is found despite identical images, mismatched fonts prevent a false exact verdict and a failed comparison cannot overwrite its input.

### WP-537. Repeatable scenarios

Define a small, versioned declarative scenario. Use selectors, fixture tokens, actions, expected observations, timeouts, variants and optional approved image references. The interpreter is [the helper's](#the-helper-a-program-of-its-own), used by `gtk_scenario` in Tureen and by its command, `gtk-check replay`, in CI and in a developer's terminal. In Tureen bind the fixture name to the project's current approved configuration. For the command, the project's own description of its fixtures holds, and typing it is the approval. Resolve selectors again on replay. Do not store ephemeral handles, raw typed secrets, real documents, absolute machine-specific paths, shell snippets or arbitrary code.

**How Tureen checks the steps.** Begin with batches in [WP-529](#wp-529-interaction-and-assertions). The helper parses and validates once and returns the complete ordered operations with their arguments. Tureen binds them to the approved fixture, checkout and variant and checks the same tool switches, parent limits and permissions as for direct calls. Refuse known forbidden steps before any action. For example, `gtk_scenario` alone gives no right to press a key or take a picture. Keep that sequence fixed. Never reopen a changed file for execution under an earlier approval.

Tureen authorizes each resolved operation over the control socket before it runs. Recheck the target, grants and remaining limits at that point. Keep the approvals and any waits in Tureen. Give each step a number and record its result before proceeding. On interruption distinguish completed, failed, possibly delivered and unstarted steps. Never repeat an uncertain action automatically. The standalone command uses the same interpreter under [its own trust rules](#the-helper-a-program-of-its-own).

An example for discussion, for the dialog of [the made-up notes application](#a-run-and-its-review) and with a real keyboard backend, follows.

```json
{
  "version": 1,
  "fixture": "delete-note",
  "variant": "narrow-ar",
  "steps": [
    {"expect_focus": {"id": "cancel"}},
    {"key": "Tab"},
    {"expect_focus": {"id": "delete"}},
    {"expect_visible": {"id": "delete"}},
    {"key": "Return"},
    {"expect_absent": {"id": "delete-dialog"}},
    {"expect_focus": {"id": "note-list"}}
  ]
}
```

**Save as Test** previews the file diff in the granted folder and uses the normal write approval. Recording an interaction records the observed intent and assertions for review. Require an explicit baseline choice. Validate referenced paths, step count, aggregate limits, schemas and versions before starting. Repeat per-operation permission checks. A scenario cannot authorize execution, change permission or silently skip an unavailable required backend. In CI distinguish assertion failure from unavailable prerequisites and runner failure using documented statuses and machine-readable output. Require no model, no Tureen on the computer, no real user database and no network for deterministic replay. Give the file format its version and a short manual page here, since other projects will keep such files.

**Done when** a fresh checkout replays the failure and the fix, once from an agent's run and once by the command in a container with no Tureen, with the same verdict and portable findings, a renamed widget gives a useful selector error, an unknown operation and an out-of-folder reference are refused, and an interrupted replay leaves its partial report. Also test a child with interaction disabled, a forbidden capture at the end of a batch, a changed fixture while an approval waits and a lost reply after Return.

**[Stop and look, the second](#stop-and-look).**

### WP-519. Installed APIs

Implement `gi_lookup` over installed [GIRepository](https://docs.gtk.org/girepository/class.Repository.html) metadata. Provide namespaces and versions, exact lookup and ranked search across classes, interfaces, records, functions, enums and flags. Include ancestor and interface walks with a visited set. Show methods, constructors, signals, property types and flags, parameters, direction, return type, nullability and ownership where supplied. Separate declared and inherited members and name the declaring type.

Use a short-lived isolated metadata reader where imports or repository state might affect the daemon. Keep trusted typelib search paths separate from project data. Do not instantiate types, call project callbacks or read live property values during lookup. Accept C and PyGObject spellings and label inferred mappings. Page long member lists and return a prefix, total where known, handle and next query. Work offline without GIR XML.

**Done when** a no-display fixture resolves `Gtk.Button`, its inherited `sensitive` property, `clicked`, a Gio interface, an Adw type and a GLib function. A missing namespace, ambiguous version and very large result each have a useful next query. No project's module or shared library is loaded.

### WP-520. Documentation and compatibility

Add the richer lookup on demand. Index granted or installed GIR XML by namespace, version, provider and content identity. Extract descriptions, since and deprecated versions, replacement guidance, links and binding exclusions where actually present. Mark documentation from another installation. Never promote a declaration found in newer XML to proof of availability in the target. Keep a missing field unknown. [WP-521](#wp-521-the-project-and-its-build) adds target discovery. Until then take an explicit target.

Check the target version, the observed runtime and the selected language binding separately. With Python, verify known identifiers in an isolated, clean binding helper, honoring overrides. Probing a project interpreter or a custom namespace is execution. With no binding helper, label the result metadata-only. Use the project's actual version policy, recognize guard conditions where proven and identify uncertainty for dynamic code.

**Done when** a 4.20 target flags `get_accessible_id`, 4.22 accepts it, the varargs accessibility helper is identified as unavailable to Python, and removing the XML still leaves a usable signature. Different SDKs do not share cached answers. Test a project targeting a lower GTK than Tureen.

### WP-521. The project and its build

Extend `gnome_check` to projects in any granted folder, including a step 26 worktree. Detect Meson, GtkBuilder, Blueprint, common GNOME resource and packaging files, and languages without running them. Read existing [Meson introspection data](https://mesonbuild.com/IDE-integration.html) for targets, dependencies, options, tests and install paths. Check the build's source root, build directory, checkout and freshness. A copied build directory can still point at the original checkout. Flag it and refuse to build there.

Keep the project's declared minimum, selected SDK, build-time resolution and observed runtime separate. Quote the file and line behind a constraint. Surface conflicting assumptions, feature options, subprojects and unknown computed versions. Let the user set a target for a folder when it cannot be derived. Ask for an explicit build or test selection when multiple configurations are possible. A non-Meson application can supply its own fixture command.

Run configure, compile and selected tests as execution through the existing runner, with limits and cancellation. Show the selected command and resulting changes. Treat introspection that evaluates project definitions the same way. Default to no fetching subprojects. Parse failures into file, line, target, diagnostic and full log handle. Never silently install, clear a build directory or run a whole suite when asked for one test.

**Done when** passive inspection of a project with a side effect in its build logic causes no effect, a copied build directory is refused, a single failing test points at its output and a non-Meson folder can still use reference and source checks.

### WP-522. UI files and resources

Cross-check UI XML against the target's known types and properties, IDs, object references, templates, Python `Gtk.Template.Child` and callback declarations where the mapping is known. Associate resource prefixes, aliases, compiled paths, symbolic icons, CSS providers and the files shipped by Meson. Report missing paths and duplicate or conflicting names with locations. Unknown custom types, runtime registrations and dynamically applied CSS need a different finding from malformed XML or a missing resource.

- A passive check never invokes a preprocessor, loads a plugin or calls a constructor. Parse a bounded copy. An optional run of [gtk4-builder-tool](https://docs.gtk.org/gtk4/gtk4-builder-tool.html), a CSS parser using the target GTK, resource compilation or Blueprint compilation belongs to a contained execution. Operations that need a display run in a session of [WP-525](#wp-525-the-private-test-session).
- Collect CSS parsing errors, deprecated constructs where known, unsupported properties and source ranges. A selector that matched nothing in one fixture is a clue. Ask WP-528 for other states before claiming it is unused.
- Keep original Blueprint locations where a mapping is available. Check compiled artifacts against the source revision. Render in WP-531. Never rewrite a UI with a simplifier or use an arbitrary preload library as a validation shortcut.

**Done when** fixtures catch a mistyped template child, broken alias, invalid CSS and missing icon, classify a custom template as unresolved until registered and explain a missing Blueprint compiler. The passive pass works without a display.

### WP-523. Actions and settings

Follow each action through its scope, declaration, enabled state, parameter type, menu items, accelerator, shortcuts dialog, desktop entry and named handler. Use [GActionGroup](https://docs.gtk.org/gio/iface.ActionGroup.html) where a live fixture is available. Distinguish application, window and widget scopes, mutually exclusive contexts, framework actions and dynamically generated handlers. Check target variants and missing or conflicting bindings. A menu item need not have a shortcut.

As one trial, on Tureen, follow `win.new_chat_tab` from [the menu](../../../src/window.ui#L45) and [shortcuts](../../../src/shortcuts-dialog.ui#L27) through [Ctrl+N](../../../src/main.py#L66) to [the window handler](../../../src/window.py#L737). The [desktop action](../../../data/io.github.jackrabbithanna.Tureen.desktop.in) named `new-chat` reaches the same operation through the application. Show the mapping instead of flagging its spelling.

Read GSettings schema IDs, key types, defaults, ranges and enum choices. Validate a copy with `glib-compile-schemas --strict --dry-run` when available. Detect known key/type mismatches in code and UI. Exercise runtime settings privately with memory storage. Do not read a person's dconf values or change their shortcuts.

**Done when** the working action chain resolves, a broken link names both files, a conflicting accelerator is scoped correctly, invalid schema values fail and the real settings remain untouched.

### WP-524. Translations and distribution

Cross-reference translatable UI and Python strings, domains, contexts, plurals, placeholders, mnemonics, `POTFILES.in`, `LINGUAS` and catalogues. Distinguish fuzzy, missing and invalid entries. Run `msgfmt --check` against temporary output where available. Detect an unlisted source without regenerating a translation file. Let projects name their own languages and extraction conventions.

Check desktop entry IDs, icons, actions, service files, URI handlers, AppStream IDs and release metadata. Reuse [the build's offline checks](../../../data/meson.build) on generated files. Compare a Flatpak manifest's SDK, runtime, modules, pinned sources, architecture constraints and changed finish arguments against the project's declared requirements or a selected base. Distinguish a statically present permission from a portal successfully used. No downloading, building a manifest, publishing, installing or changing overrides as part of validation.

**Done when** a broken translated placeholder, an absent catalogue input, an invalid desktop action, mismatched app ID and added permission each appear once with a source. A missing validator leaves the independent checks usable. Try all 14 Tureen catalogues in CI.

### WP-534. Desktop services in tests

This begins `gnome_trace`, the eighth tool, with the services below and the watch on signals and properties of [WP-528](#wp-528-the-gtk-widget-tree). None of the seven tools before it needs it.

Inspect D-Bus names, object paths, interfaces, signals, methods and signatures of services explicitly registered in the private session. Read introspection XML as bounded data. Provide deterministic test doubles for selected portal and desktop-service responses, first file selection, notification delivery and shortcut registration. Reuse [the existing notification fixture](../../../tests/notify_service.py) as a model. WayDriver's stand-ins, which record an application's notifications and its requests to open an address, are a second one to read. Keep an optional external mock library behind its own capability check.

Record requests with synthetic data, correlated replies, errors, delayed replies, cancellation, service absence and owner replacement. Restrict calls to predeclared fixture interactions. A mock result tests client handling only. Leave real portal grants, device interaction, notifications and search-provider registration for an explicit manual desktop trial.

**Done when** a cancelled file picker, an expired request and a restarted notification service follow different tested paths and a request for an arbitrary desktop name or the real bus is refused.

### WP-535. Responsiveness and object lifetime

This adds the measurements to `gnome_trace`.

Give each metric a source, definition, units, sampling interval, environment and number of repeats. Use the same fixture and warm-up policy for a comparison. Reuse the [rendering benchmark](../../../tools/benchmark_rendering.py) for a Tureen stress case. Make slow traces and object counts opt-in.

| What to measure | What can supply it |
| --- | --- |
| Time to the first usable window | The helper times launch to the verified readiness condition of WP-526. |
| Peak memory | Sample the session's process tree. Say which processes could be measured and how often. Incomplete coverage cannot establish a total. |
| Frame timings and instance counts by type | Probe [gtk-mcp's diagnostics](https://github.com/alex-oleshkevich/gtk-mcp/blob/v0.3.1/docs/tools.md#L95) separately. Counts require `GOBJECT_DEBUG=instance-count`. Frame timings alone cannot tell an idle main loop from a blocked one. |
| Changes of selected properties | Count events over a live watch from WP-534. Report lost events and disconnects. |
| Main-loop heartbeat, layout intervals, constructed versus visible items and lifetimes of individual widgets | Optional measurements supplied by the project's own test fixture. A control application reports its own binding counts and weak references. Keep unsupported metrics **unavailable**. |

Extend WP-528's read-only list only for the specific diagnostic operations proved here. These measurements require no new general-purpose adapter.

In the cooperating fixture track weak references to selected widgets over repeated open, close and settle cycles, checking the observer itself retains none. A growth trend merits investigation. It is insufficient evidence of a leak on its own. Offer Sysprof capture or imported trace summaries only when target scope, permissions and containment have been demonstrated. Do not request privileged system-wide profiling or use it as a fallback. Keep the ordinary measurements useful without Sysprof.

**Done when** a synthetic stall and a retained widget are both reproducible, a clean fixture stays within its agreed tolerance, a blocked profiler reports a reason and noisy single-run differences trigger no automatic regression verdict. Repeat without the fixture measurements and without gtk-mcp. Report only supported metrics and never infer the lifetime of a particular widget from aggregate counts.

### WP-536. Evidence in a review

Use the versioned report from WP-537 for target and build identity, environment, fixture, observed variants, outcomes, durations, truncation flags and evidence references. Tureen adds run, owner, folder and the session's handles, by the rule of WP-526. Compare the portable findings in CI, allowing times and local identifiers to differ. Each finding carries a rule, evidence and, where reliable, a relative path with a range. Distinguish passed, failed, unavailable, skipped, inconclusive and tool error. **No checks run** is never a pass. A summary says which checks were required and which could not be performed.

- Return the important failures first and tell the model how to read a single finding, log section or tree branch by handle. Apply existing per-call and context budgets. Avoid resending whole reports, images and trees on follow-ups. Compare small and large contexts, including asking about a late finding after compaction.
- Add a timeline card, keyboard-reachable details, before/after controls, zoom and accessible text equivalents. Show what is retained and what was sent to a model. The CLI emits the same structured summary. A protected attachment has no back door through JSON or export.
- Use a short [step 25 task result](step-25.md#wp-466-the-agents-tools) plus a reference back to an eligible run. Preserve plan version, task and [step 26 review](step-26.md#wp-485-comments-and-a-review) identity. A task does not gain independent rights to session artifacts. Check access on open, handle deleted runs, moved sessions and obsolete worktrees, and invalidate a result for a newer revision without erasing the old record.
- Retain through the existing session lifecycle. Propose a separate, deliberate export for a stable test reference. Do not put raw evidence into a Markdown mirror, commit, pull request, chat or shared project merely by attaching a summary. Specify migration and cleanup tests for any new stored relationship.

**Done when** a second session cannot expand a reference of the first, a deleted run leaves a readable summary with missing evidence marked, an old passing run is not presented as covering a new build and a small text model can find a late failure within budget.

### WP-538. The GNOME development skill

Add a built-in skill alongside [the existing skills](../../../src/skills/builtin). Those are on for everybody. This one is offered only to a run begun in a project with [the setting](#setup) on, so that no other agent's list of skills grows by it. The Skill Manager lists it only while some project has the setting on. Teach a short decision sequence. Discover what works, check the project's target, start with the lowest-cost relevant check, reproduce, change, retest the same case and report evidence and gaps. Include examples for a standalone UI, an existing C or Rust program with AT-SPI alone, a PyGObject fixture and a text-only model. Include a troubleshooting reference for missing XML, a hidden desktop that does not start, a wrong runtime and AT-SPI failure. The skill supplies guidance only and grants nothing.

Exercise the full sequence with deterministic model fixtures through the actual tool loop, including a small context and a model that accepts images. Count calls, input size, evidence bytes, time and duplicate results. A follow-up under [step 27](step-27.md#wp-511-message-queuing-in-chats-and-agents) can inspect retained results with permission, but inherits no live session once the owner ends.

**Done when** a scripted text-only run finds a clipped choice, asks for its parent, fixes the sample and verifies the same variant. A vision run sees only its requested crop. A model with no execution permission completes static checks and names the untested behaviour. Repeated unavailable probes stop with a remedy.

**[Stop and look, the third](#stop-and-look).**

### WP-539. Setup instructions and release checks

Update [the README](../../../README.md#native-build-and-development), [Development](../../../documentation/development.md), [Agents](../../../documentation/agents.md), [files and commands](../../../documentation/os-agent.md), [the command line](../../../documentation/command-line.md), [skills](../../../documentation/skills.md), [planning](../../../documentation/planning.md) and project/review documentation. Add a GNOME development guide with the tested dependency table, how to create a fixture, which permissions apply, where evidence goes, recovery steps and an end-to-end example. Include CLI help, completion and man page changes, and a page for the helper's command that a developer without Tureen can follow, with an example CI job. Keep the quick native build instructions separate from optional extras. Check all 14 catalogues, accessibility of Tureen's own new controls and their narrow and RTL layouts.

Propose the following release checks, staged as their packages land.

| Environment | Required evidence |
| --- | --- |
| Clean Ubuntu Desktop 26.04 default selection | Record package versions and successful probes **before** installing build requirements. Test the shipped helper or an already built application. Installing Tureen from source first would invalidate this test. Record any divergence from the package survey above. |
| Native GNOME 50 build | Build, open the real templates and run targeted samples under GTK 4.22. Exercise typelibs with XML absent as well as present. Test the hidden desktop, the private bus, AT-SPI and actual keyboard movement in a job where they are required. A skipped positive test fails this job. |
| Headless core and machines with missing extras | Python 3.11 jobs still import no toolkit. Exercise no display, no XML, no command access and blocked containment. Verify detection and clear explanations. |
| Existing GNOME 51 SDK and installed Flatpak | Keep x86_64 and aarch64 checks. Test SDK and Platform separately, with normal portal folders, no host access and an already authorized host runner where feasible. A capability shown as ready must work in that mode, and window tests are said to be native only. |
| A container with no Tureen | Install the helper alone, replay a passing and a failing scenario of a small project, and compare the verdicts and portable findings with those of an agent's run. |
| Manual GNOME 50 Wayland session | Check the human-facing workflow with keyboard and Orca, high contrast, text scaling and actual desktop behaviour. Record what private display tests could not prove. Use synthetic data. |

**Done when** setup commands are verified against the supported Ubuntu release, a documentation check compares package hints and available operations with the source, positive tests and expected refusals agree with the UI and CLI, and the required CI and manual results are recorded. Update this page, the index, baseline and source map as each package is built.

**As the step closes,** make the [architecture report](step-29.md#the-architecture-report) against the last commit before this step, since step 29 is built first. A new dependency between areas, a new circle or a class that gathered more to decide goes to the user in `open-points.md`.

## What must hold

| Scenario | Evidence required | Packages |
| --- | --- | --- |
| Tureen runs on GNOME 50 while the project targets 4.18 | Tureen loads. A 4.22-only call in the target project is flagged if dated metadata is available. | 516 (step 25), 520, 521 |
| Somebody who never turned the setting on works on a GTK application | No tool, skill, suggestion or word in a request speaks of GNOME development. The one row in the project's dialog is all there is. | 518, 538 |
| A session is moved out of a project with the setting on while its run works | The run keeps its tools to its end. The next run has none of them, and the tab no longer shows the group. | 518 |
| Project setting changes with a message queued or an approval waiting | A queued message gains no new tools. Hold the queue if a saved choice becomes unavailable. A run already accepted keeps its eligibility and still respects current grants. | 518, 538 |
| A read-only or writable fixture remains open when the agent requests a worktree switch | Refuse the switch until the agent stops the fixture under WP-497's rule. After a move an old grant or live handle cannot activate it again. | 525, 526 |
| A project replays a scenario in its own CI, with no Tureen | The helper's command gives the same verdict and portable findings as an agent's run, on a display and bus of its own. | 525, 537, 539 |
| The machine has typelibs alone | API queries work without a display and unknown dates have a precise remedy. | 517–520 |
| A Flatpak sees a different library from the host | Each answer names its source. Host installation advice is withheld for a missing runtime file. | 517, 518, 539 |
| A reviewer opens an untrusted checkout | Reading metadata runs no project code, including build scripts, callbacks or a supplied typelib. | 518–525 |
| A project lacks Meson or gtk-mcp | Granted source checks still work. AT-SPI can be used independently where proved. | 521, 527, 528 |
| A run ends between launching a display and registering its window | The temporary display, bus, child, folder lock and live handles are released. No later run can attach. | 525, 526 |
| A virtual list recycles the selected row or a second dialog appears | Ambiguous or stale actions fail with a way to inspect again. | 527–529 |
| Two identical drafts trade focus during capture or a menu opens over one | The picture is of the window that was named. The menu is named beside it and can be photographed by itself. | 527, 531 |
| A fresh frame falls during a transition or a cached frame is returned | Neither certifies the settled result or replaces a baseline. | 528, 531, 533 |
| A replay includes a disabled operation or loses the reply to an action | Known prohibitions stop replay before effects. Interrupted actions remain uncertain and are never automatically sent again. | 529, 537 |
| A button has a label but the exported name is empty | Report the discrepancy. The screenshot and property presence do not override the external observation. | 527, 530, 533 |
| The accessibility bus starts but no test button is found | Other independent evidence is retained. No accessibility pass is claimed. | 517, 527, 530 |
| The folder has a secret, the window has a password and a log names a credential | Secret fixtures are excluded from tool text, images, exports and provider requests. Stop capture if masking cannot be proved. | 525–528, 531, 536 |
| The agent changes checkout, target or build after the first capture | Evidence identifies its original revision. Rebuild and repeat before reporting the new revision verified. | 521, 533, 536 |
| A build overlaps launch, or a file is changed and changed back | The answer says **unverified** or **changed**. The observation is good for exploring. Verification needs a new window on files that stay as they are. | 526, 533, 536 |
| The project is not Tureen, is in C, Vala, Rust or JavaScript, and has not built gtk-mcp in | The window is opened, read, used and photographed as Tureen's is. The answer identifies the missing in-process capabilities, including layout diagnosis, individual widget pictures and any measurements that require them. | 525–527, 529–533, 537 |
| A new GNOME changes a call the hidden desktop is driven by | That ability is **unavailable** with the version found. Nothing is reported as passed, and the other checks go on. | 517, 525, 529, 531 |
| A required check cannot run on the current display | The user sees the specific limitation. Replay fails its required coverage with a distinct reason. | 529–533, 537 |
| A report is larger than the model's context | One failure and its related crop can be retrieved without replaying the rest. | 536, 538 |
| A scenario or artifact crosses a session or sub-agent boundary | Another session's handle opens nothing. Grants are checked again before a scenario starts anything. | 518, 525, 526, 536, 537 |

## Stop and look

1. **After WP-529.** With the setting still off, look through an agent's tools, the skills and a project's page for any word of this step. The one row in the project's dialog is all there should be. Turn it on there, and see that an agent of another project still has nothing of it. Have an agent open a GNOME application that is not Tureen, say what is in its window, use it by keyboard and photograph it. Try [the two drafts](#which-window-and-which-row) and an owned menu. Then the same with a project of your own. Stop while it waits for a window. Verify that nothing appears on your desktop, that only the test window responds and that the next run starts clean. Try it where there is no `gnome-shell` and read what it says.
2. **After WP-537.** Navigate a dialog entirely by keyboard, inspect the exported name and state, remove a focused row and check where focus goes. Repeat with the accessibility service withheld. Compare revisions in two worktrees, save the scenario in a test folder and replay it without a model, once with the helper's command where there is no Tureen.
3. **After WP-538, before closing WP-539.** Ask which GTK versions a project supports and trace an entry of its menu to its handler, once in Tureen (New Chat) and once in another application. Compare an environment with GIR XML and one with only typelibs. Try an application with a lower minimum. Check that looking around neither configures the build nor offers an irrelevant install command. Give a request like [the example](#a-run-and-its-review) to a text-only agent, then review a selected crop with a vision-capable one if enabled. Read the evidence from the task, reopen it after restart and verify the human keyboard and screen-reader experience.

## Choices still open

| Decision | Options | Recommendation for the first build |
| --- | --- | --- |
| How to supply development tools | Require all packages, ship a separate developer bundle, or probe each feature | **Probe each feature.** Ship the small readers, protocol, examples and checks with Tureen. Use what the chosen environment provides. Consider a separate bundle if installations prove too difficult. |
| How to supply rich documentation | Installed GIR, a user-selected SDK or directory, a downloadable index, or online lookup | **Local typelibs first, matching XML when available.** A versioned offline reference bundle is worth measuring later for Flatpak users. Check licence, provenance, size and freshness before redistributing documentation. |
| How much integration a target needs | Require a library in every project or support an external observer as well | **Support both.** Offer useful external checks to any cooperating AT-SPI application and the reasons for a layout through gtk-mcp, where the project has it. |
| How to launch | Attach to arbitrary desktop applications, start a private fixture, or inspect saved artifacts alone | **Private fixtures and saved artifacts.** No live desktop access in this step. |
| How much visual evidence to keep | Every frame, selected reference pairs and failures, or only summaries | **Selected pairs and failures**, under session retention and storage limits. Ask before storing a permanent project baseline. |
| Who can use the tools | Folder agents, chats, recipes, outside MCP clients | **Folder agents first**, including the CLI. A later decision could expose read-only reference queries more widely without sharing live application access. |

## Risks and later work

- **An installer may pull in the very packages being measured.** Keep a clean desktop inventory separate from CI's build environment. Refresh package hints on each supported release.
- **Testing another project executes its code.** Fail closed for unsafe live sessions. A mock portal cannot prove desktop consent or real shell integration. General desktop automation remains [a separate proposal](../os-agent-computer-tools-use.md#seeing-and-controlling-the-screen-later).
- **Layout and accessibility have different sources of truth.** An off-screen row can be intentionally virtual, a focusable control can lack a name, and a private display can lack a working accessibility backend. Show sources, coverage and limitations with evidence.
- **A visual comparison can be expensive and noisy.** Measure case count, CPU time, peak memory, retained bytes and model input before setting defaults. Never hide differences by increasing a threshold after a failure.
- **Further work** could include a kept-up copy of gtk-mcp should it be given up, window tests inside the Flatpak, pictures by PipeWire, a distributable offline reference, project-specific lint rules, additional distribution package tables, an explicitly shared read-only MCP reference service, and an MCP server of the helper for other agents. None is needed for the first useful agent run.

