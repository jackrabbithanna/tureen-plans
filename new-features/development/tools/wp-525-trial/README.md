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
