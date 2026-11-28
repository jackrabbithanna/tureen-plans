# WP-11: D13 repeated through the real run store

Run on 2026-11-28, on the machine [D13](../d13/results.md) used: a Raspberry Pi running Ubuntu 26.04.1 (aarch64, kernel 7.0), with the database on the SD card. The store was run inside `flatpak build` (Python 3.14.9, SQLite 3.53.4), because it opens its connections through `ConnectionProvider`, which loads `sqlite_vec`. D13 ran on the host (Python 3.14.4, SQLite 3.46.1). **Every figure rests on this one machine and on generated data.** Tureen's own data was not opened.

Files in this folder:

- `measure.py`: the measurement. Builds a database with `DatabaseManager` in `work/` beside it, writes D13's nine sessions through `RunDatabase`, times reads in new processes, and removes `work/`.
- `raw.jsonl`, `run.log`: the run the figures come from.
- `d13_style_read.py`, `d13_style_read.out`: D13's own read of layout B, run on the same database file on the host and in the sandbox, to separate the environment from the store.
- `store_breakdown.py`, `store_breakdown.out`: the store's read against leaner reads of the same rows.

## Short answer

- **Read from the card with nothing cached, D13's figures hold.** The store takes 1.06 to 1.55 times D13's layout B: 0.10 to 0.14 s for 100 turns, 0.42 to 0.64 s for 500, 1.33 to 2.0 s for 2,000. The gap shrinks as sessions grow.
- **With the file in memory, the store is slower, by 2.7 to 5.6 times:** 17 to 23 ms for 100 turns, 49 to 83 ms for 500, 181 to 304 ms for 2,000, against D13's 3 to 6, 14 to 28 and 55 to 112. That does not hold, and the reasons are below.
- **The newest page of 30 runs, which is how a tab opens a session, takes 30 to 51 ms from a cold card and 5 to 6 ms warm, at any session length.** That includes opening the connection (2 ms warm, 4 to 5 ms cold).
- **The database is the same as D13's.** The log takes 78.7 MB, against 79.0 MB for D13's layout B, and D13's own read of it on the host, warm, gives D13's figures to within 3% for 500 and 2,000 turns (a little less for 100 turns, where D13 timed a new process and this check repeats reads in one).

## What was built

D13's nine sessions: 100, 500 and 2,000 turns, each in its three shapes (plain, thinking, tool), from D13's own generator (`build_turn`, imported from `d13.py`, same seed). They were written a few turns at a time, in turn with each other, as D13 did.

Each turn went through the store as the engine will write it: `start_run` (submitted, generation 1), `record_change` for the client's message (2), `append_event` for each event, with `RUN_STARTED` carrying the change to working (3) and `RUN_FINISHED` the change to completed with `usage` (4), and `set_content` once on each start event, with the joined text. One transaction per call, as the store does it; D13 wrote one to eight turns in a transaction. Writing took 105 s.

| | Bytes |
| --- | --- |
| The file | 88.4 MB |
| `run_events` | 78.7 MB (D13's layout B: 79.0 MB) |
| `run_changes` | 4.2 MB |
| `runs`, with `runs_by_state` | 3.7 MB and 0.6 MB |

D13's file was 371 MB, because it held the log four ways and two `messages` tables beside it. This one holds the log once, so a session's pages are less spread out on the card than in D13's file.

1,620 events of what replay yields, rebuilt content events included (the first 20 runs of each session), were checked against AG-UI's schema: all valid.

## What was measured

Each reading ran in a new process: open a `ConnectionProvider` and a `RunDatabase` on the file, read the session with `read_session` (whole, or `limit=30`), and pass each run's events through `replay`. "Dropped" means the kernel was first asked to forget the file's pages (`posix_fadvise`, as in D13); `fincore` showed no page left before every one of them. Medians of five readings dropped and seven warm, as in D13. Readings were steady: all within a few percent of the median.

### Whole session, read from the card, nothing cached (ms)

| Session | The store | D13, layout B | Ratio |
| --- | --- | --- | --- |
| Plain, 100 turns | 100 | 64 | 1.55 |
| Thinking, 100 | 139 | 94 | 1.48 |
| Tool, 100 | 144 | 108 | 1.33 |
| Plain, 500 | 424 | 277 | 1.53 |
| Thinking, 500 | 595 | 447 | 1.33 |
| Tool, 500 | 644 | 485 | 1.33 |
| Plain, 2,000 | 1,334 | 1,028 | 1.30 |
| Thinking, 2,000 | 1,916 | 1,716 | 1.12 |
| Tool, 2,000 | 1,995 | 1,877 | 1.06 |

### Whole session, file in memory, new process (ms)

| Session | The store | D13, layout B | Ratio |
| --- | --- | --- | --- |
| Plain, 100 | 16.9 | 3.3 | 5.1 |
| Thinking, 100 | 21.1 | 5.0 | 4.2 |
| Tool, 100 | 22.7 | 6.2 | 3.7 |
| Plain, 500 | 49.4 | 14.4 | 3.4 |
| Thinking, 500 | 69.3 | 23.6 | 2.9 |
| Tool, 500 | 83.3 | 27.8 | 3.0 |
| Plain, 2,000 | 180.8 | 55.3 | 3.3 |
| Thinking, 2,000 | 269.5 | 94.4 | 2.9 |
| Tool, 2,000 | 303.5 | 112.1 | 2.7 |

`replay` itself is a small part: 0.3 to 23 ms of these. Opening the store's connection, `sqlite_vec` included, is 2 ms warm and 4 to 5 ms cold.

### Newest page of 30 runs (ms)

| Session | Cold | Warm |
| --- | --- | --- |
| Plain, 100 / 500 / 2,000 | 37 / 36 / 30 | 4.8 / 4.7 / 4.8 |
| Thinking, 100 / 500 / 2,000 | 51 / 42 / 37 | 6.2 / 6.3 / 6.2 |
| Tool, 100 / 500 / 2,000 | 49 / 42 / 41 | 6.2 / 6.3 / 6.3 |

D16 measured 2 to 3 ms for the newest 30 turns, warm, read by a toy server without the store; this is the same order once the 2 ms of opening is taken off.

### Against the storage schema's table

| Session | From the card, nothing cached | File in memory |
| --- | --- | --- |
| 100 turns | 0.10 to 0.14 s (schema: 0.06 to 0.11 s) | 17 to 23 ms (schema: 3 to 6 ms) |
| 500 turns | 0.42 to 0.64 s (schema: 0.28 to 0.49 s) | 49 to 83 ms (schema: 14 to 28 ms) |
| 2,000 turns | 1.33 to 2.0 s (schema: 1.0 to 1.9 s) | 181 to 304 ms (schema: 55 to 112 ms) |

## Why the store is slower warm

Two causes, measured apart on the same file (`d13_style_read.out`, `store_breakdown.out`), warm, in one process.

1. **The sandbox's Python and SQLite are slower than the host's, by about a third.** D13's own read (fetch the three columns, parse each event, rebuild content) takes 2.5 to 114 ms on the host, D13's figures, and 3.3 to 146 ms in the sandbox. Fetching is the same; parsing JSON is 1.4 to 1.5 times slower. The store can only be measured in the sandbox, so its figures carry this.
2. **The store returns more than D13 read, and builds more.** In the sandbox, a 2,000-turn plain session: D13's read 76 ms, the store's 184 ms. Of the difference:
   - the run rows, which D13 never read: 12 ms to fetch 2,000 of them, and 33 ms more to decode each one's `request`, `usage` and `status_message` into a dictionary;
   - the events: a dictionary for each, with all its columns (`sequence`, `stretch_id`, `at`, `content`), from `sqlite3.Row`: about 45 ms more than D13's bare parse. Plain tuples in place of `Row` save only about 10%.

From a cold card the reading time is mostly the card, so the same CPU cost shows as a smaller ratio, and it shrinks as the session grows. The small cold sessions also pay for opening the store (4 to 5 ms with `sqlite_vec`) and for the `runs` pages, which lie apart from the log.

What would close the gap, not done here, since it is the engine's choice (WP-22): send each stored event's JSON text into the envelope as it is, without decoding it (replay needs only the start events' ids), and decode `request` only for the runs a caller shows. The decided way of opening a session, the newest page first, is already at 5 to 6 ms warm and 30 to 51 ms cold.

## Not measured

- Writing: what each per-call transaction costs while a reply streams (the whole fill took 105 s for 7,800 turns, about 13 ms a turn, but that was not the question).
- The store on the host, with D13's Python and SQLite: the host has no `sqlite_vec`, so `ConnectionProvider` cannot open there.
- Reading while the daemon writes; a real session; another machine or disk.
