# WP-211: results

## First run, native, 2026-12-11 (the user's, pasted to the lead)

Ubuntu 26.04, GNOME Shell 50.1 on Wayland, xdg-desktop-portal 1.21.1, xdg-desktop-portal-gnome 50.0. Run from a
terminal (Ptyxis), so the process's group names the terminal, not Tureen.

| Step | What happened |
| --- | --- |
| Host registry, `Register('io.github.jackrabbithanna.Tureen')` | **Accepted.** So a native Tureen need not be started from its desktop file for the portal to know it. |
| `GlobalShortcuts` | `version` reads 1; `ConfigureShortcuts` is offered all the same (as E2 found). |
| `CreateSession` | Accepted. |
| `BindShortcuts`, one shortcut, proposing `CTRL+ALT+q` | **Answered 0 (accepted) after 40.6 s**, the time the user took with the desktop's dialog. Bound as `Press <Control><Alt>q`. What the dialog showed was not written down. |
| `ListShortcuts` | The one shortcut, as bound. |
| The key, another window focused | **`Activated` arrived,** and `Deactivated` 0.2 s later. Each carries an `activation_token` (`gnome-shell//…`) in its options. |
| `Session.Close` | Done. |

**Result: bound and the key arrived. The portal works for a native Tureen that registers its id.**

Two things it brings:

- **The activation token.** The key's signal carries one, so a window presented with it may take the focus, which a
  search result's opening could not (step 8's first "Stop and look", row 3).
- **The key reaches a process that listens.** The session belongs to the connection that made it: with Tureen not
  running, nothing listens. The documented command, `tureen quick-ask`, starts Tureen; the portal's key cannot.

## Second run, native, `--again`, 2026-12-11 (the user's)

| Step | What happened |
| --- | --- |
| Registry, `CreateSession` | Accepted, as before. |
| `ListShortcuts` in the new session, before `BindShortcuts` | **Empty.** A new session has no shortcut of its own, whatever was bound before. |
| The key, before `BindShortcuts` | **Did not arrive** in 20 s. |
| `BindShortcuts` again, the same id | **Answered 0 after 0.4 s, and the user saw no dialog.** Bound as before, `Press <Control><Alt>q`. |
| The key, after | `Activated` and `Deactivated`, each with an activation token. |

**So the desktop remembers the shortcut for Tureen's id, but each new session must ask for it again, and asking for
one already given shows no dialog.** What Tureen does as it starts follows from that: make a session and bind, once
the user has set the shortcut. If the user has since removed it in GNOME Settings, that bind would show the dialog
again as Tureen starts; cancelled there, Tureen stops asking.

## Not known yet

- What the first dialog showed (the application's name, whether the key can be changed there): not written down.
- The Flatpak, where nothing is registered and the sandbox's id is used.
- What happens when two processes of Tureen's id each hold a session (the window's and, say, a second start).
