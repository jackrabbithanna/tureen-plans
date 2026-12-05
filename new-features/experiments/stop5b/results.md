# Step 5, second stop and look: an outside call asked about, answered and seen in the record

Run on 2026-12-04, on one machine, by a subagent, against branch `agentic-architecture-step-5-mcp-server` at `408ea9a` (WP-135 to WP-138 committed). During the run the lead committed `637d9ee`, which changes `tests/test_daemon.py` alone; nothing the walk runs changed. No model, provider or outside service was called, no real MCP client was started, no keyring was read, no notification service was reached (the daemon had no bus), and the user's Tureen data and runtime folder were not touched.

## Short answer

- **Every step passed in both forms. Every line the server wrote was valid against its revision's schema.** That is 45 steps through `tureen mcp` from the real launcher, with four scripted clients on one daemon.
- **The card way.** A client without elicitation called a tool that asks.
  - With no window and no notification service, the call was refused at once with `nobody`.
  - With a window connection attached, the call waited. The Activity window's way of reading lists its session above the others, by its title, with five answers.
  - "Allow Once" ran the call, and the next call was asked again. "Allow for This Session" ran the call, and the session's next call ran with no question. "No" refused the call. With `approval.wait_seconds` at 3, the call was refused as unanswered after about 3 s.
  - While the call waited, the client was told "Waiting for approval in Tureen", and again 15 s later.
- **The client way.**
  - First form: `elicitation/create` came while the call waited. Accept ran the call. A second call like it was asked again, and decline refused it. A `kit_site` question named the address. The window could not answer the client's question (`ClientNotPermittedError`), and the Activity window's list left it out.
  - Second form: the call was answered with `input_required` and a `requestState`. The retry with `inputResponses` ran the call. The same `requestState` sent again was refused with -32602.
- **The record.**
  - `sessions/list` with origin `["cli","mcp"]` gave the four `MCP: <client name>` sessions, every run and how it ended.
  - Each elicitation run's stored resume entry says `answeredBy: "client"`, with `accept` or `decline`.
  - `tureen history list --activity` and `tureen history show` listed and showed them.
  - A session deleted from the window connection was followed, at the client's next call, by a new session with the same title.
- **Nothing in the protocol looked wrong.** Four small things are worth the lead's eye. They are listed below, under "What looked wrong, or may want a decision".

## How it ran

`walk.py` beside this page was run as `flatpak build _flatpak python3 -B docs/new-features/experiments/stop5b/walk.py`. Its whole output is `walk.out`: every line sent (`>>>`) and read (`<<<`), each with the time since the walk started; the check of each line; each step's PASS or FAIL; the record read back; and `daemon.log`.

- **The launcher** is built as in stop5a: `src/tureen.in` over the source tree. Its `@bindir@/tureen` starts `tests/daemon_child.py --app --kit` with grace 3 s and **no `--bus`**, so the daemon has no session bus and cannot notify anyone. `DBUS_SESSION_BUS_ADDRESS` was also removed from the environment. The first bridge started the daemon, and one daemon served the whole walk.
- **Folders:** `_build/stop5b/w`, with temporary HOME and XDG folders. They were removed at the end. The daemon exited by its grace ("Exiting: grace"), and no process was left.
- **The window** is an engine connection of kind `window` over the daemon's socket, as the tests attach one. It is not a GTK window.
  - It finds a waiting run as `activity_window.waiting_outside` does, read the same way without GTK: `ListTasks` by the waiting states, `sessions/get`, `getRun` (`askClient`), and `events/read` for the interrupts.
  - It answers with `SendMessage` and a resume entry `{optionId}`.
- **The clients** are four scripted clients on the bridge's pipes: "Card client" in each form with no capabilities, and "Asking client" in each form with `elicitation: {}`. Each line is checked by `mcp_schema.check_answer`, by method and revision. Every validator is built before the walk starts (stop5a: about 0.35 s each).
- **The WP-135 settings were set first, through the window connection.**
  - `settings/set approval.network = always` and `approval.write = always`, with `profile: mcp`. `settings/get {profile: mcp}` then showed them with layer `profile`, and `approval.wait_seconds` 300 with layer `default`.
  - **`approval.wait_seconds` with `profile: mcp` was refused:** "approval.wait_seconds is the same for every profile." It was set to 3 for every profile for the expiry step, and cleared after it.

## What each step showed

### The card way (first form "Card client (first form)", second form "Card client (second form)")

| Step | First form | Second form |
| --- | --- | --- |
| `kit_network`, no window, no notification service | `isError`, "The call to kit_network needs approval, and nobody is there to approve it." in 32 ms; stored ending `nobody`. The daemon log says "Whether a notification service is there could not be found: no session bus" | the same, 22 ms |
| Window attached; `kit_network` with a progress token | The run is `TASK_STATE_AUTH_REQUIRED` 31 ms after the call. The question is "Allow Fetch to run?" (the kit's title for `kit_network`). The options are Allow Once, Allow for This Session, Always Allow, No, Never Allow. `sessions/list` with origin `["cli","mcp"]` lists both card sessions. Listed above as waiting: only `MCP: Card client (first form)` | the same, for `MCP: Card client (second form)` |
| Progress while it waits | `Started`, `Calling kit_network`, `Waiting for approval in Tureen`, the same again 15.0 s later, then `Started` and `kit_network answered` after the answer. The answer was held about 16.5 s on purpose | the same, with one "Waiting" (answered within a second) |
| Allow Once | runs; the result came 23 ms after the window's answer was sent | runs; 19 ms |
| The next `kit_network` | asked again (a new run waiting) | the same |
| Allow for This Session | runs | runs |
| The session's next `kit_network` | runs, with no run waiting at any point; answered in 23 ms | the same; 22 ms |
| `kit_write`, No | `isError`, "The user did not allow the call to kit_write, so it was not run."; ending `rejected` | the same |
| `kit_write` left, `approval.wait_seconds` 3 | `isError`, "Nobody answered the request to run kit_write, so it was not run." after 3.14 s; ending `unanswered` | the same, after 3.03 s |

The "always" and "never" answers, another MCP connection or a command trying to answer, and a client cancelling while it waits were not walked. The tests cover them (`CardTests`), and they were not asked for here.

### The client way (first form "Asking client (first form)", second form "Asking client (second form)")

First form, `initialize` with `capabilities: {elicitation: {}}`:

- `tools/call kit_network` with a progress token. Progress said `Started`, `Calling kit_network`, `Waiting for approval by the client’s user`. Then, 24 ms after the call, came the server's request, valid as `ElicitRequest`:

  ```
  {"jsonrpc":"2.0","id":1,"method":"elicitation/create","params":{"mode":"form","message":"Tureen asks whether this call to its tool kit_network may run, this once.\nTool: kit_network\nWhat it does: reaches the network\nArguments: {\"url\": \"https://example.org\"}\nAccept to let this one call run; decline to refuse it.","requestedSchema":{"type":"object","properties":{}}}}
  ```
- While it waited, the run was `AUTH_REQUIRED` with `askClient: true`. The Activity window's "waiting above" list was empty. The window's answer was refused: `ClientNotPermittedError: Only the outside client that started the run may answer it`.
- Accept (`{"action":"accept","content":{}}`): the call ran, 12 ms after the response was sent. Then `Started` and `kit_network answered`.
- A second `kit_network` brought a new `elicitation/create` (id 2). Decline: "The user did not allow the call to kit_network, so it was not run."
- `kit_site {"url": "http://10.0.0.5/"}`: the question has `Address: 10.0.0.5 (on this computer or the local network)`. Declined, it was refused. `kit_network`'s question has no Address line: that kit tool keeps no site.

Second form, with `clientCapabilities: {elicitation: {}}` in each request's `_meta`:

- `tools/call kit_network` was answered 26 ms later with `resultType: "input_required"`, `inputRequests: {<interrupt id>: {method: "elicitation/create", params: {…the same message…}}}` and `requestState` (43 characters). It was valid as `InputRequiredResult`, `CallToolResultResponse` and `ElicitRequest`.
- The retry, the same name and arguments with `inputResponses: {<id>: {action: accept, content: {}}}` and the `requestState`, got `resultType: complete` and `isError: false`, 13 ms after it was sent.
- The same retry sent again: `{"code": -32602, "message": "The requestState is not one this server gave this client for this call, or it was used or has expired"}`.
- A new call, then a retry with `decline`: "The user did not allow the call to kit_network, so it was not run."

### Seen in the record

Read back through the window connection: `sessions/list {origin: ["cli","mcp"]}`, and for each session `ListTasks {contextId}`, `getRun` and `events/read`.

- **Four sessions**, each kind `tool`, origin `mcp`, titled `MCP: Card client (first form)`, `MCP: Card client (second form)`, `MCP: Asking client (first form)` and `MCP: Asking client (second form)`, newest first.
- **Card sessions:** six runs each, ending `nobody`, completed ×3, `rejected` and `unanswered`. The stored resume entries carry no `answeredBy`, as built.
- **Asking sessions:** every elicitation run's `RUN_STARTED.input.resume` metadata says `answeredBy: "client"`, with `action` `accept` or `decline`. In the first form there were three runs: accept, then decline on `kit_network` and decline on `kit_site`. In the second form there were two: accept and decline.
- **`tureen history list --activity`** (exit 0) listed the four sessions: id, local time, `tool`, and title.
- **`tureen history show <id>`** (exit 0) shows "In the activity: made by an MCP client" and each run's tool, arguments, ending and result. Refused runs say `refused` with a `Why:` line.
- **Delete:** `sessions/delete` of `MCP: Card client (first form)` returned `{deleted: true}`. That client's next `kit_read` ran, and `sessions/list` then held one session of that title with a new id, holding that one run.
- **`daemon.log`** names each client once. The second form is named too: "MCP client Card client (second form) 1.0, revision 2026-07-28 (second form)", which closes stop5a's note.

### Times (illustration only, not measurements)

| | First form | Second form |
| --- | --- | --- |
| Call to the window seeing the run wait (card) | 31 ms | 38 ms |
| The window's answer sent to the call's result (card) | 23 ms | 19 ms |
| A covered call ("for this session"), whole | 23 ms | 22 ms |
| Call to the client's question (elicitation) | 24 ms | 26 ms |
| The client's answer sent to the call's result (elicitation) | 12 ms | 13 ms |
| Expiry at `approval.wait_seconds` 3 | 3.14 s | 3.03 s |
| Bridge start to the first answer, the daemon started by it (source tree, not the timed tree) | about 1.4 s | the daemon already running |

## What looked wrong, or may want a decision

1. **Who approved is stored, and shown nowhere.** `answeredBy: "client"` is in the stored run. However, `tureen history show` of `MCP: Asking client (second form)` gives:

   ```
   Run 1 · 2026-12-04 15:24 · completed
     Tool: kit_network
     Arguments: {"url": "https://example.org"}
     Ending: done
   ```

   This is the same as for a card-approved run. Nothing in `src/cli`, `run_words`, `activity_window` or `widgets` reads `answeredBy`. WP-137's "The record says a call was approved by the client's user" holds for the store, but not for anything a person reads.
2. **`approval.wait_seconds` cannot be set for the `mcp` profile.** It is refused with "approval.wait_seconds is the same for every profile." So the five-minute wait that WP-136 discussed for clients that give up early can be shortened only for every profile, a tab's included. This is as built (the descriptor is not `per_profile`), but it is worth a decision before WP-142's pages describe it.
3. **`history show` says `refused` for three different endings.** `nobody`, `rejected` (the user said no) and `unanswered` (expired) all read `· refused` / `Ending: refused`. Only the `Why:` line tells them apart, and it repeats the `Result:` text word for word. Example, run 6 of the card session:

   ```
   Run 6 · 2026-12-04 15:24 · refused
     Ending: refused
     Result:
       Nobody answered the request to run kit_write, so it was not run.
     Why: Nobody answered the request to run kit_write, so it was not run.
   ```

   This is minor. It is also true of a command's runs, so it is not new in WP-138.
4. **A note logged per call with no window.** Each call that would ask, made with no window and no bus, logs "Whether a notification service is there could not be found: no session bus" at INFO, once per call. That is harmless, but with a client that keeps calling, the log fills with the same line.

Also seen, and not a fault: the card's question for `kit_network` reads "Allow Fetch to run?", by the kit tool's title. The runtime folder in the sandbox is still named `io.github.jackrabbithanna.Gnollama`, after `_flatpak`'s `FLATPAK_ID`, as stop5a found.

## What was not done, and why

- **No GTK window.** The Activity window's list and card were followed through the engine calls it makes, read the same way, not drawn. Its rows (calls count, endings, "From an MCP client") are in `test_activity_window`, and were not looked at here.
- **No notification path.** Tureen's card reached by a notification (`tests/notify_service.py` on a private bus) was not walked. The daemon was given no bus, so that "nobody" could be shown.
- **Not walked:** "Always" and "Never" from the card; another MCP connection or a command trying to answer; a client's `notifications/cancelled` while it waits; the elicitation's cancel, misfit and silence; the limits; a model not allowed. The tests hold each of these.
- **No real MCP client** (WP-143's, with the user's go-ahead), and no native run: the sandbox only, over the source tree, as stop5a's walk.

## Files in this folder

- `walk.py`: the walk. Run it from the repository root as above.
- `walk.out`: its whole output, from the run this page describes (the second run; the first run, before the `kit_site` step and a fix to the settings print, also passed every step).
