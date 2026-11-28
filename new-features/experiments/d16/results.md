# D16: drawing a replayed session in GTK, and the floor for attaching to a daemon

Run on 2026-11-27 (the second run ended after midnight), on one machine: a Raspberry Pi running Ubuntu 26.04 (aarch64, kernel 7.0.0-1024-raspi, 4 cores), with the host's Python 3.14.4, PyGObject 3.56.2, GTK 4.22.4, Pango 1.57.0 and SQLite 3.46.1. The Flatpak build directory was not needed: the host has `gi` and GTK 4. **Every figure below rests on this one machine and on generated data.** Tureen itself was not started and its data was not opened.

**GTK ran on Broadway**, a software display, through a `gtk4-broadwayd` the script started for itself on display `:83`, bound to 127.0.0.1, with no browser attached. No window reached the screen. Absolute drawing times are for this machine and this backend. On Wayland with a GPU they will differ. The comparison between the approaches is the result.

The question came from [D13](../d13/results.md#not-measured), which timed reading a session's event log and left out two things: drawing it in GTK, and sending it over a socket.

Files in this folder:

- `d16.py`: the driver. `python3 d16.py run OUT.jsonl --work DIR` runs both parts; `python3 d16.py report OUT.jsonl` prints the medians. Standard library only.
- `gtk_bench.py`: part A. One case in one process: `python3 gtk_bench.py APPROACH TURNS`. It refuses to run without `GDK_BACKEND=broadway`.
- `toy_server.py`, `ping_min.py`, `ping_json.py`, `ping_cli.py`, `attach_client.py`, `hist_client.py`: part B. Standard library only.
- `ubuntu-26.04-aarch64.jsonl`, `run.log`: the run the figures come from. One JSON object per line, with `part`.
- `first-run.jsonl`, `first-run.log`: the first run, kept because 20 of its 84 GTK cases did not finish. See "The first run".

Every process ended by itself. The toy server exits when asked over the socket, or at its own deadline. Each GTK case has its own deadline. The only signal sent was SIGTERM to the PID of the script's own `broadwayd`. `DIR` was a folder in the session's temporary folder, on tmpfs, and was empty and removed at the end.

Where a line says **Measured**, it is read from the output. Where it says **Reading**, it is my interpretation.

## Short answer

- **Reading the session over the socket costs little.** A 2,000-turn session came over the socket, parsed, in 64 to 126 ms with the file in memory, against 58 to 112 ms read directly. A page of the newest 30 turns took 2 to 3 ms. The 200 ms target is met for the data.
- **Drawing is the cost, and the target is not met there** on this machine and backend. The newest 30 turns took 0.57 to 0.67 s to the first frame with plain wrapping labels, and 0.21 to 0.26 s with one property changed on each label (`width-chars`).
- **All rows in a `Gtk.Box` does not scale.** 2.1 s for 100 turns, 10 s for 500, 39 s for 2,000, and 454 MB at the peak.
- **A `Gtk.ListView` is flat.** 2.0 to 3.1 s to the first frame whatever the session's length, and about 100 MB. But it always builds about 205 rows, so it is no faster than the Box for a short session.
- **Starting with the newest 30 turns is what makes opening fast,** for either widget: about 0.6 s whatever the length.
- **Then the two part ways.** Loading the older pages into the `ListView` cost about 1.1 s of work in all, in the first two frames, and nothing after. Loading them into the Box cost 0.64 s of work for every page: 43 s for 2,000 turns, and memory grew to 466 MB.
- **The place was kept in both,** to the pixel. The `ListView` kept it by itself. The Box kept it only with code that measures the content and moves the adjustment before each frame.
- **Most of the drawing time was GTK finding the smallest width of each wrapping label.** `width-chars` on the label cut every figure by a factor of 2.5 to 3.8.
- **`ListView.scroll_to` did nothing when the last row was taller than the view.** Setting the adjustment worked, after up to three more frames.
- **A command attaching to a running daemon answers in 16 to 25 ms.** Finding no daemon and starting the toy one takes 51 to 58 ms.

## What was measured

### Part A: drawing

A toy window, 900 by 700, holding a scrolled window. The turns are generated like D13's: a question of 40 to 300 characters, a reply of 200 to 3,000 characters with paragraph breaks, list lines and code lines, and for about one turn in four a short reply and a tool card of 500 to 4,000 characters shown as four lines. Each row is a box with a small heading label and a body `Gtk.Label`, wrapping and selectable. Text is plain: no markup, no markdown rendering.

| Session | Rows | Characters |
| --- | --- | --- |
| 100 turns | 260 | 0.25 million |
| 500 turns | 1,282 | 1.24 million |
| 2,000 turns | 5,032 | 4.67 million |

Four cases, each in a new process, three runs each (medians below; the runs agreed within 6%):

| | Case |
| --- | --- |
| ListView, all | `Gtk.ListView`, `Gio.ListStore`, `SignalListItemFactory`. Every row in the store before the window is shown. |
| Box, all | One widget per row in a `Gtk.Box`. Every row made before the window is shown. |
| Box, paged | The Box with the newest 30 turns. Then older pages of 30 turns are added at the top, one page per frame. |
| ListView, paged | The ListView with the newest 30 turns in the store. Then older pages are spliced in at position 0, one page per frame. |

The clock starts with the turns in memory and GTK already imported (importing and starting GTK took 134 ms). "First frame" is the first `after-paint` of the window's frame clock. "At the end" is the first frame after which the adjustment is at its end and the last row is drawn with its bottom at the bottom of the view.

**How time after the first frame was counted.** Broadway with no browser attached painted the first frame at once and then one frame a second. So wall time after the first frame says nothing. Instead the script counts the work inside each frame, from the frame clock's `before-paint` to `after-paint`, and loads one page per frame. "At the end" is the first frame's time plus the work of the frames up to that one.

Each case was run twice over: with the labels as described ("plain labels"), and with `width-chars` set to 20 on each body label. That property changes how GTK finds the label's smallest width. The heights and positions that came out were the same.

#### First frame and reaching the end, plain labels (ms)

| Turns | ListView, all | Box, all | Box, paged | ListView, paged |
| --- | --- | --- | --- | --- |
| 100: first frame | 2,049 | 2,133 | 667 | 667 |
| 100: at the end | 2,085 | 2,164 | 697 | 701 |
| 500: first frame | 3,036 | 10,336 | 636 | 635 |
| 500: at the end | **6,192** | 10,372 | 672 | 672 |
| 2,000: first frame | 3,058 | 38,716 | 573 | 578 |
| 2,000: at the end | 3,097 | 38,751 | 607 | 617 |

#### The same with `width-chars` on each label (ms)

| Turns | ListView, all | Box, all | Box, paged | ListView, paged |
| --- | --- | --- | --- | --- |
| 100: first frame | 599 | 676 | 254 | 259 |
| 100: at the end | 635 | 708 | 285 | 291 |
| 500: first frame | 791 | 3,094 | 223 | 225 |
| 500: at the end | **1,690** | 3,129 | 259 | 262 |
| 2,000: first frame | 802 | 11,536 | 210 | 217 |
| 2,000: at the end | 843 | 11,572 | 245 | 254 |

All measured. Notes on them, also measured:

- **Where the Box's time went.** For 2,000 turns with plain labels: 1.6 s making the widgets, 33.8 s inside `window.present()`, and 3.3 s in the first frame. `present()` asks every label for its width.
- **The ListView set up 205 to 207 rows in every case,** whatever the size of the store or the view (661 px high, about four rows). It never held more.
- **The ListView with every row in the store paid twice at 500 and 2,000 turns.** It measured about 200 rows at the top in `present()`, then about 200 at the end once asked to go there: 410 binds before the first frame. Started with the newest page only, it bound 76 rows.
- **The two bold figures are the tall last row.** In the 500-turn session the last reply is 854 px high, taller than the view. `scroll_to` to it left the view at the top. The script then set the adjustment to its end, and that took three more frames to hold, each rebinding rows (819 binds in all). In the paged ListView the same row needed one such frame. At 100 and 2,000 turns the last row fitted and `scroll_to` worked.
- **No case was at the end on its first frame.** The Box's adjustment was at its end on the first frame, but the rows were still drawn from the top; the next frame put that right. `scroll_to` called before the first layout did nothing; called again after it, it worked (tall row aside). The second frame's work was 30 to 40 ms.

#### Loading the older pages, one page of 30 turns per frame

Work per frame is the page's widgets or items, the layout and the paint. Plain labels first, then `width-chars`.

| Turns | Pages | Box: work in all | Box: per frame, median (most) | ListView: work in all | ListView: per frame, median (most) |
| --- | --- | --- | --- | --- | --- |
| 100 | 3 | 1.5 s | 636 ms (642) | 0.98 s | 346 ms (635) |
| 500 | 16 | 10.0 s | 627 ms (718) | 1.02 s | 1.6 ms (576) |
| 2,000 | 66 | 42.7 s | 643 ms (810) | 1.14 s | 1.6 ms (575) |
| 100, `width-chars` | 3 | 0.45 s | 188 ms (194) | 0.30 s | 109 ms (195) |
| 500, `width-chars` | 16 | 3.2 s | 204 ms (226) | 0.33 s | 1.6 ms (181) |
| 2,000, `width-chars` | 66 | 15.7 s | 239 ms (325) | 0.42 s | 1.7 ms (160) |

- **Measured.** In the ListView only the first two pages cost anything (575 and 459 ms at 2,000 turns). Those are the frames in which it fills up to its 205 rows. Every later page took 1.4 to 1.7 ms.
- **Measured.** In the Box every page cost about the same, rising slowly: 570 to 610 ms for the first pages of the 2,000-turn session, 560 to 750 ms for the last. With `width-chars`, 160 to 180 ms rising to 250 to 300 ms.

#### Is the place kept?

A row in view was watched while the older pages arrived: its position in the view on every frame. Run with the view at the end, and with the view first moved 300 px up from the end.

| | View at the end | View 300 px above the end |
| --- | --- | --- |
| ListView, 100, 500 and 2,000 turns | Kept: 0 px moved, on every frame | Kept: 0 px |
| Box, 100, 500 and 2,000 turns | Kept: 0 px, with the code below | Kept: 0 px, with the code below |

All measured: 48 runs with pages to load, both label settings. The watched row never left the view.

The ListView needed nothing: `splice(0, 0, …)` on the store and the view stayed where it was. The Box does not keep its place by itself. The script, after adding a page and before the frame's layout, asks the Box for its new height (`measure`) and calls `adjustment.configure` with the value moved by what was added. An earlier version moved the value from the adjustment's `changed` signal instead. That left the rows drawn in the wrong place (18,173 px off in a trial at 100 turns), because the signal arrives during layout. That trial is not in the output files.

#### Memory

Peak resident memory of the process (`VmHWM`), in MB. Before any widget was made it was 58 to 63 MB.

| Turns | ListView, all | Box, all | Box, paged, all pages loaded | ListView, paged, all pages loaded |
| --- | --- | --- | --- | --- |
| 100 | 98 | 104 | 104 | 95 |
| 500 | 101 | 177 | 183 | 97 |
| 2,000 | 105 | 454 | 466 | 104 |

Measured, plain labels; `width-chars` gave the same within 4 MB. **Reading:** a row's widgets cost about 78 KB (391 MB for 5,032 rows). The ListView's cost is its 205 rows plus the strings, which are in the store either way.

### Part B: the socket

A toy server: Python, standard library, a thread per connection, a Unix socket, JSON-RPC with one object per line. Clients are new `python3` processes started by the driver. Times for B1 and B2 are from the driver starting the process to the client's answer arriving on the driver's end of a pipe.

#### 1. A command attaching to a running daemon

30 runs each. Median and range, ms. All measured.

| Client | `python3 -I -S` | Plain `python3` |
| --- | --- | --- |
| No client: `-c pass`, to exit | 11.8 (10.8 to 12.4) | 18.1 (17.6 to 19.5) |
| `import socket` only; a fixed request line; the reply not parsed | 16.0 (15.4 to 16.8) | 18.1 (17.6 to 19.0) |
| `import json, socket` only; request built and reply parsed | 22.9 (22.1 to 24.2) | 25.1 (24.4 to 26.3) |
| `argparse`, `os`, `json`, `socket` | 49.9 (49.1 to 51.3) | 53.0 (52.1 to 62.5) |

No run failed. The process then took 5 to 15 ms more to exit, which the caller of a command also waits for.

**Reading.** The round trip itself is under a millisecond; the rest is Python starting and importing. `json` costs 7 ms and `argparse` 27 ms. These agree with D4's 25 ms for a `json` stand-in. Plain `python3` with `socket` only came out no slower than plain `python3 -c pass`; I take that as the two being within noise of each other, not as `socket` being free.

#### 2. No daemon: start one, wait, round trip

The client tries to connect, finds nothing, starts `toy_server.py` detached (a double fork with `setsid`), tries the socket every 2 ms, and makes the round trip. The client imports `json`, `socket`, `os` and `time`. 30 runs each; after each the server was asked to exit and did.

| The toy server | `python3 -I -S`, both | Plain `python3`, both |
| --- | --- | --- |
| Listens only | 50.6 (49.6 to 53.9) | 56.2 (53.9 to 58.4) |
| Also imports `sqlite3` and opens the database | 54.0 (51.4 to 55.1) | 58.4 (56.1 to 60.5) |

All measured. No run failed, and every server stopped when asked.

**Reading.** This is the floor only. The toy server imports four modules. Tureen's daemon will import far more, and its start is what a first command will wait for; that is D5's and D10's ground, not this page's.

#### 3. A session's history over the socket

The database is D13's layout B (`run_events_b`, keyed by session, the run's ordinal and sequence), filled by D13's own generator in D13's interleaved order: nine sessions, 84 MB. It lay on tmpfs, so it was always in memory. This is D13's "file in memory" case only.

The server keeps one read-only connection open. For each event it writes one line: a `session.event` notification with the stored event text pasted in unparsed, and the joined content quoted as a JSON string. The client parses every line and rebuilds the content events, as D13's reader did. A new client process each time, seven runs; times are from before `connect` to the last line parsed. "Direct" is the same client reading the SQLite file itself, in the same run.

Medians, ms. All measured. The ranges were narrow, a few percent at 500 and 2,000 turns; one reading of the 21 at plain, 500 turns was double the others. They are in the output.

| Session | Events | D13's figure, direct | Direct, this run | Over the socket, one request | Over the socket, 30 turns per request | Newest 30 turns only, socket (direct) |
| --- | --- | --- | --- | --- | --- | --- |
| Plain, 100 turns | 400 | 3 | 3.4 | 4.2 | 5.9 | 2.0 (1.3) |
| Thinking, 100 | 800 | not given | 4.8 | 6.9 | 8.9 | 2.8 (1.8) |
| Tool, 100 | 900 | 6 | 5.8 | 7.7 | 9.5 | 3.1 (2.1) |
| Plain, 500 | 2,000 | 14 | 16.1 | 17.0 | 28.3 | 2.1 (1.3) |
| Thinking, 500 | 4,000 | not given | 25.7 | 28.1 | 40.6 | 2.8 (1.9) |
| Tool, 500 | 4,500 | 28 | 30.5 | 32.8 | 43.5 | 3.1 (2.5) |
| Plain, 2,000 | 8,000 | 55 | 58.3 | 63.5 | 112.0 | 2.1 (1.3) |
| Thinking, 2,000 | 16,000 | 94 | 95.6 | 108.3 | 160.5 | 2.9 (1.9) |
| Tool, 2,000 | 18,000 | 112 | 112.1 | 126.3 | 171.8 | 3.1 (2.1) |

- **Measured.** One request for everything cost 5 to 14 ms more than reading the file directly at 2,000 turns: 9 to 13% more. The largest session was 14 MB of lines.
- **Measured.** Asking page by page, newest first, 67 requests for 2,000 turns, cost 48 to 65 ms more than one request. Each request is its own query.
- **Measured.** The first event reached the client 1.0 to 1.2 ms after `connect`, whatever the session's size. Reading directly, nothing is in hand until the whole fetch is done: 23 to 46 ms at 2,000 turns.
- **Measured.** A page of the newest 30 turns took 2 to 3 ms whatever the session's length.
- **Measured.** Quoting the content with SQLite's `json_quote` in place of Python's `json.dumps` made no difference: within 1 ms everywhere.
- **Measured.** A second read on the same connection took 1 to 2 ms less than the first.

## What it means

All of this section is reading.

- **Against 200 ms with the file in memory.** The data meets it with room: 2 to 3 ms for the page a window would draw first, at most 126 ms for a whole 2,000-turn session in one request, 172 ms page by page. The socket is not where the time is.
- **Drawing does not meet it here.** Adding the two, a window showing the newest 30 turns would have its first frame at about 0.6 s with plain labels and at about 0.22 to 0.26 s with `width-chars`. Both sums are inferred; the two halves were measured in different processes. Both are on Broadway. A real display may do better or worse.
- **The figures favour the `ListView`, started with the newest page and filled backwards.** It opens as fast as anything measured, its cost does not grow with the session, it keeps the place by itself, and it stays near 100 MB. This is the decided design.
- **The Box is a fair fallback only if it shows a window of the session.** Opening with 30 turns is as fast as the ListView. But every further page costs a fifth to two thirds of a second in one frame, and memory grows with every row. A Box that loads everything in the background would stall once per page for the whole of a long session. A Box that loads older pages only when the user scrolls up would not.
- **The ListView is not free for short sessions.** It builds about 205 rows however small the view. A 100-turn session cost the same in either widget.
- **Whatever the widget, look at how wide a wrapping label says it must be.** One property on the label was worth more than the choice of widget for sessions under 500 turns. Tureen's real rows are not single labels, so the property itself may not carry over. The thing to check in the real timeline is where the time goes when the window asks its content for a width.
- **"Go to the end" needs care in a ListView.** `scroll_to` before the first layout did nothing, and `scroll_to` to a row taller than the view did nothing. The second will be common: a long last reply. The adjustment worked as a fallback but took several frames in a full list, because the list's height is an estimate that moves as rows are measured.
- **Send one page first, then the rest in bigger pieces.** Page by page cost 50 to 65 ms more than one request at 2,000 turns. The first page is what the window draws; after that a larger page would lose nothing.
- **A command attaching to the daemon can answer in about 25 ms** if it imports little. `argparse` alone doubles that.

## The first run

In the first run 20 of the 84 GTK cases ran to their deadline: the ListView cases at 500 turns, and the paged Box at 500 turns with the view at the end. Two faults in the script, both found from that run:

- The script went to the end of a ListView with `scroll_to` only. With the 854 px last row of the 500-turn session that never arrived. The script now falls back to the adjustment and counts how often. This is how the `scroll_to` finding came to light; it was then confirmed in a separate small probe, which is not kept.
- The script chose a row to watch from the rows whose top was in view. With one tall row filling the view there was none, so the pages never started. It now takes any row that overlaps the view.

The first run also left `broadwayd`'s socket file behind in `$XDG_RUNTIME_DIR`. The script now removes it, and the two left by the first run and by earlier trials were removed by hand. Every case that finished in the first run agrees with the second within a few percent. Part B was the same in both.

## What could not be tested and why

- **A real display.** The rules for this experiment were to open no window on the user's screen. So there is no figure for Wayland or for the GPU renderer, and no check that a frame was shown to anyone. Broadway hands frames to its daemon; with no browser attached nothing was rasterised for a viewer.
- **Wall time after the first frame.** Broadway painted one frame a second after the first. Work per frame was counted in its place. Time between frames on a real display, and whether scrolling stays smooth while pages load, were not measured.
- **Frame-clock "presented" in the strict sense.** `after-paint` is when GTK has finished the frame, not when it reached a screen.

## Limits

- **A toy, not Tureen.** One plain label per message. Tureen's rows render markdown into several widgets, with code blocks, images and buttons. Real rows will cost more each, which moves every figure up and favours the ListView further. Not measured.
- **libadwaita was not used.** The host has 1.9. The toy is plain GTK with the default theme. Styling may change the measuring cost a little.
- **One window size:** 900 by 700. A wider window wraps less.
- **The ListView's idea of the session's height was far off.** Measured: for 2,000 turns it gave 493,464 px where the Box, which lays out every row, gave 1,219,200 px; for 500 turns 147,705 against 318,122. Rows here are of very uneven height. How the scrollbar feels with such an estimate was not looked at.
- **Recycled rows with selectable labels** worked without error here. Selecting text across rows, which a ListView does not do, was not looked at.
- **The session was loaded once.** No streaming reply at the end while older pages load, and no resize.
- **The database was on tmpfs.** A cold read from the card is D13's ground, and the socket adds nothing to it but the figures above.
- **The toy server is Python threads and blocking sockets.** A daemon on a GLib main loop, or one busy with a run, was not measured. One client at a time.
- **No Flatpak.** Everything ran on the host. D4 found `flatpak run` adds about 115 ms to a command's start on this machine.
- **The machine was otherwise quiet:** load average at most 1.1 before any case, 9.7 GB or more available throughout, swap nearly full (18 MB free) before and after.
- **Three runs per GTK case, one for each "300 px up" case, seven per read, thirty per ping.** One machine, one day.
