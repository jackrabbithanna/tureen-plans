# The trial of WP-525

Scripts that tried, on 2026-12-31, whether the hidden desktop of [WP-525](../../step-28.md#wp-525-the-private-test-session) runs in Tureen's own sandbox. The results are in [What was tried](../../step-28.md#what-was-tried). They are kept as a start for the package and its tests. **They are a trial:** compressed, without tests, and not to be built in as they are.

They call [contain.py](../../../../../src/tools/contain.py), [runner.py](../../../../../src/tools/runner.py) and [reaper.py](../../../../../src/engine/reaper.py) of this checkout and change nothing there. A change of those files can break them.

From the root of the checkout, with its `.venv`:

```sh
.venv/bin/python -B docs/new-features/development/tools/wp-525-trial/start.py
```

| Script | What it shows |
| --- | --- |
| `start.py` | The desktop starts with one line added to an ordinary command's profile and not without it. Reading, keys and a picture. |
| `inside.py` | Two sessions at once, decoys on the computer, a build beside an open window, and a window with leave to write. |
| `endings.py` | Stopped at many moments, at its longest life, its helper killed, its starter killed, and no `gnome-shell`. |
| `focus.py` | The keyboard focus after `gtk4-builder-tool render`, and GNOME's Calculator. |

`lib.py` is what they share, `child.py` is started by `endings.py`, `app.py` is the window application, and `helper/` is what runs inside the sandbox.

They need Ubuntu 26.04's `gnome-shell`, `at-spi2-core` and `python3-gi`. `focus.py` also needs `libgtk-4-bin` and `gnome-calculator`. Each takes a minute at most and about 400 MiB for a session, and `inside.py` has two at once. A session past 1,500 MiB is ended.

**What must stay so:**

- `helper/desk.py` runs inside the sandbox alone. Never start it by hand, and never start its buses with `dbus-run-session` or `dbus-daemon --session`: outside, that disturbed the desktop's own document portal on 2026-12-06.
- Only a process the scripts started is ever signalled, by its own number.

## Which window and which row

Run the [identity experiment](identity.py) from the checkout root. It starts GNOME Text Editor with two empty drafts, then a [small GTK list](rows.py) in a second, fresh sandbox. It needs `gnome-text-editor` and the GTK 4, GdkPixbuf and Atspi typelibs as well as the desktop above.

```sh
.venv/bin/python -B docs/new-features/development/tools/wp-525-trial/identity.py
```

For the additional GTK observations supply a folder containing the matching `gtk-mcp` executable, `libgtk_mcp_agent_capi.so` and `GtkMcp-1.typelib`. The trial used the [0.3.1 release](https://github.com/alex-oleshkevich/gtk-mcp/releases/tag/v0.3.1) for the machine's architecture. For Python, compile the corresponding `GtkMcp-1.gir` with `g-ir-compiler GtkMcp-1.gir -o GtkMcp-1.typelib` there. The compiler and the GIR files it imports must be available for this step. Only these three files are copied to the list's temporary test folder. Nothing is installed.

```sh
.venv/bin/python -B docs/new-features/development/tools/wp-525-trial/identity.py --gtk-mcp /path/to/that/folder
```

[The observer](helper/observe.py) runs inside each sandbox. Do not run it or the fixture by hand. The output is a record of observations. A successful exit means both trials finished. It does not assert that a particular timing, identifier or GTK recycling pattern will repeat.

- **Editor.** Ctrl+N opens a second draft. Super+Up maximizes it. Compare the two control picture sizes with each of three pairs taken while changing focus between issuing the call and consuming its reply. F10 opens the menu. Compare the pixels below the top 100 rows with the menu closed and open. Ctrl+Shift+S opens a modal file chooser. Tab moves within it and Escape cancels it. Close and replace the second draft, keeping the old accessible object for one final check.
- **Rows.** All 1,024 items say “Repeated”. The factory gives each label its own builder ID and reports the zero-based position bound to `slot_3`. F5 jumps to item 512. F7 scrolls to whichever item that label now represents. Compare the fixture's positions, AT-SPI paths and, where available, the original gtk-mcp reference. F6 starts a 1.8 second transition. Compare the pixel digests within each capture method against the fixture's transition flag. F8 opens another window of the same title, with two labels requesting 180 pixels each and a gap of 12. Close and reopen it.
- **End.** Check each `left running` list. The pictures and binding record disappear with the sandbox. Only the observations are printed. The timing samples use deliberate delays to catch transitions. Production checks need explicit readiness and timeouts.

See [the observations and their limits](../../step-28.md#which-window-and-which-row).

## Simpler ways

Two scripts of the same day that looked for simpler ways after the experiment above. They run from the checkout root as the others do and need nothing beyond it.

| Script | What it shows |
| --- | --- |
| [`by_number.py`](by_number.py) | A picture of one window by its number, through the hidden shell's `Eval`. Text Editor has two drafts, the second maximized. Twelve times the other one is made active in the same call, just before the picture. The size says whose picture it is: 1280 × 868 for window 2, 750 × 570 for window 1. Then the open menu by itself, and in a picture of the whole hidden desktop. |
| [`positions.py`](positions.py) | Which item a recycled row shows. It reads `posinset` and `setsize` of the [list's](rows.py) rows over AT-SPI, beside the fixture's own record. AT-SPI counts from one and the fixture from zero, so 335 and 334 are the same item. After the jump the label is in no row, and the answer for it is `null`. |

Both only print what they saw. Look at the sizes and numbers, and at `left running` at the end.
