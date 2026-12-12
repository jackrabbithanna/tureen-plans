# WP-211: the Global Shortcuts portal, a trial

Written on 2026-12-11, with the user's go-ahead for this one trial. `trial.py` is not part of Tureen. The user runs
it by hand; the lead does not.

## What it does

It asks the desktop's portal (`org.freedesktop.portal.GlobalShortcuts`) for one shortcut, named `quick-ask`,
proposing Ctrl+Alt+Q, prints each answer, and, if the shortcut is given, waits up to a minute for it to be pressed
once. Then it closes its session with the portal and prints `RESULT: ...`.

It talks to the desktop's session bus only. It writes no file and changes no setting itself, and it uses no network.
If the desktop's dialog is confirmed, the desktop remembers the shortcut for Tureen's application id.

## Running it

**Native** (the native install must be there, since the portal looks for Tureen's desktop file):

```sh
python3 docs/new-features/experiments/wp211/trial.py
```

It first registers as `io.github.jackrabbithanna.Tureen` with the portal's host registry, which is what Tureen itself
would do. If that is refused, try once more with `--no-register` and send both outputs.

**Flatpak** (once a build of this branch is installed as a Flatpak; the folder is shown to that one run only, read
only, and nothing is overridden):

```sh
flatpak run --command=python3 --filesystem="$PWD/docs/new-features/experiments/wp211:ro" \
    io.github.jackrabbithanna.Tureen "$PWD/docs/new-features/experiments/wp211/trial.py"
```

## What to watch and send back

1. Whether a dialog from the desktop appears after line 4, and what it shows (the application's name, the shortcut,
   whether the key can be changed there).
2. Confirm it. Then, with another window focused, press the key when line 6 asks.
3. Everything the script printed.

`--wait-dialog N` and `--wait-key N` change the two waits (seconds); Ctrl+C ends it at any time.

## Afterwards

The script closes its session, so the key does nothing once it has ended. The desktop may still list the shortcut
for Tureen: GNOME Settings should show it under Apps → Tureen (a "Global Shortcuts" row), where it can be removed.
That path was not checked on GNOME 50.

## Tried before it was handed over

Against a fake portal on a private bus inside the build sandbox, never the desktop's: a key that arrives, a dialog
cancelled, a caller refused, a key that never arrives, and a portal that never answers. Each ended at its deadline
with the right `RESULT` line. The registry call was not tried there (the sandbox counts as a Flatpak).

## Results

In [results.md](results.md) and on [step 8's page](../../development/step-8.md): two native runs by the user on 2026-12-11, the second with `--again`, which lists what a new session has before it asks, waits 20 seconds for the key, and then asks again (to see what the desktop remembered). The Flatpak has not been tried.
