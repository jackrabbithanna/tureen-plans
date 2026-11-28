# D13: opening a session by replaying its event log

Run on 2026-11-27, on one machine: a Raspberry Pi running Ubuntu 26.04.1 (aarch64, kernel 7.0), Python 3.14.4, SQLite 3.46.1, with the database on the SD card. **Every figure below rests on this one machine and on generated data.** Tureen itself was not started and its data was not opened.

The question came from the [storage schema](../../storage-schema.md#open-questions) (S6): a tab opens a session by replaying its event log. Is that fast enough for a long session?

Files in this folder:

- `d13.py`: the experiment. Standard library only. `python3 d13.py run OUT.jsonl --agui-schema PATH` builds a database in `work/` beside it, measures, and removes the folder. It sends no signals and uses no timeouts; every process it starts is one bounded read.
- `ubuntu-26.04-aarch64.jsonl`, `run.log`: the run the figures come from.
- `first-run.jsonl`, `first-run.log`: an earlier run, with an earlier version of the script. Kept because it is what showed the problem; see "The first run".

## Short answer

- **With the draft's key, no. With a different key, yes, near enough.** The draft keyed the log by run id and sequence. Read from the card with nothing cached, a 500-turn session took 1.2 to 1.5 s and a 2,000-turn one 3.4 to 4.4 s: six to seven times what today's `messages` shape takes for the same text.
- **The cause is where the rows sit, not how many there are.** Run ids are random, so a session's runs are scattered across the whole table and each costs a seek. Parsing is a small part: 33 to 66 ms for 2,000 turns.
- **Keyed by session, the run's ordinal and sequence, the log reads three to five times faster:** 0.28 to 0.49 s for 500 turns, 1.0 to 1.9 s for 2,000. That is 1.2 to 1.9 times today's shape, which holds less.
- **Once the file is in memory it hardly matters:** 55 to 166 ms for 2,000 turns whichever key, 3 to 9 ms for 100.
- **Time-ordered run ids alone are not enough.** They help (about a third off the draft's time) but stay well behind keying by session.
- **A log kept in a table of this kind takes about 2.2 times its text on disk.** An ordinary table takes about 1.45 times. Not looked into further.

## What was built

One database of nine sessions: 100, 500 and 2,000 turns, each in three shapes.

| Shape | Events in a turn | What a turn holds |
| --- | --- | --- |
| Plain | 4 | A question, and a reply of 200 to 3,000 characters. |
| Thinking | 8 | The same, with 400 to 3,000 characters of thinking. |
| Tool | 9 | A short reply with a tool call, a result of 500 to 4,000 characters, and a second reply. |

Sessions were written a few turns at a time, in turn with each other, so that no session's rows lie in one piece, as after months of use. Text is stored as the draft says: joined, on the row of the start event. Each turn was also written as rows of the lean `messages` table and of a copy of today's `messages` table.

The log was stored four ways, in the same file:

| | Layout |
| --- | --- |
| A | The draft: `PRIMARY KEY(run_id, sequence) WITHOUT ROWID`, run ids random. |
| B | `PRIMARY KEY(session_id, ordinal, sequence) WITHOUT ROWID`. Read with one range scan. |
| C | An ordinary table, rows in the order written, with an index on run id and sequence. |
| D | As A, but each run id begins with a counter, as a time-ordered id would. |

The file was 371 MB. 1,620 events of what a replay yields, rebuilt content events included, were checked against AG-UI's schema: all valid.

## What was measured

Each reading ran in a new process: open the file read-only, fetch the rows, parse each event's JSON and rebuild the content events. "Dropped" means the kernel was first asked to forget the file's pages (`posix_fadvise`), and `fincore` confirmed none were left, every time. Medians: five readings dropped, seven warm.

### Read from the card, nothing cached (ms)

| Session | A, the draft | B, by session | C, as written | D, ordered ids | Lean `messages` | Today's `messages` |
| --- | --- | --- | --- | --- | --- | --- |
| Plain, 100 turns | 360 | 64 | 113 | 122 | 40 | 44 |
| Thinking, 100 | 367 | 94 | 141 | 157 | 39 | 57 |
| Tool, 100 | 368 | 108 | 152 | 165 | 75 | 90 |
| Plain, 500 | 1,216 | 277 | 453 | 532 | 152 | 178 |
| Thinking, 500 | 1,411 | 447 | 575 | 704 | 148 | 238 |
| Tool, 500 | 1,477 | 485 | 643 | 737 | 336 | 396 |
| Plain, 2,000 | 3,404 | 1,028 | 1,245 | 1,670 | 512 | 612 |
| Thinking, 2,000 | 4,261 | 1,716 | 1,777 | 2,455 | 515 | 896 |
| Tool, 2,000 | 4,427 | 1,877 | 1,970 | 2,487 | 1,228 | 1,457 |

Readings were steady: all but one within a few percent of the median. One reading of A (thinking, 2,000) took 10 s.

### File in memory, new process (ms)

| Session | A | B | C | D | Lean | Today's |
| --- | --- | --- | --- | --- | --- | --- |
| Plain, 100 | 7 | 3 | 5 | 6 | 1.5 | 3 |
| Tool, 100 | 9 | 6 | 8 | 8 | 3 | 6 |
| Plain, 500 | 28 | 14 | 23 | 23 | 5 | 12 |
| Tool, 500 | 42 | 28 | 37 | 37 | 11 | 28 |
| Plain, 2,000 | 103 | 55 | 83 | 86 | 16 | 49 |
| Thinking, 2,000 | 148 | 94 | 129 | 129 | 16 | 61 |
| Tool, 2,000 | 166 | 112 | 148 | 146 | 38 | 106 |

For the 2,000-turn sessions, parsing and rebuilding was 33 to 66 ms of that, the same for every layout.

### Size on disk

| | Bytes | Against the 35.5 MB of log text |
| --- | --- | --- |
| A | 82.2 MB | 2.3 times |
| B | 79.0 MB | 2.2 times |
| C, with its index | 54.3 MB | 1.5 times |
| D | 77.8 MB | 2.2 times |
| Lean `messages`, with indexes | 32.2 MB | |
| Today's `messages`, with its index | 40.2 MB | |

## What it means

- **The draft's key for `run_events` should change** to session, ordinal, sequence. The [storage schema](../../storage-schema.md#run_events) is revised; the change was accepted the same day.
- **Replay is then a fair price.** For the same conversation it costs 1.2 to 1.9 times what reading today's table costs from a cold card, and the log holds more: thinking, tool calls, the request, usage. In memory the difference is tens of milliseconds at 2,000 turns.
- **No derived table for tabs is needed on this evidence.** The lean table is two to three times faster still, but it leaves out what a tab draws.
- **Keyed by session and ordinal, the newest runs of a session are one short scan.** A tab could show the end of a long session first and read back as the user scrolls. Not measured.
- **The size is a cost to know about.** A `WITHOUT ROWID` table keeps little of a large row in its own page, so replies spill into overflow pages. An ordinary table can't be clustered by session. A larger page size, or text kept apart from the event, might do better. Neither was tried.

## The first run

The first version of the script wrote each session in one piece, and stored the log only as layout A. It gave the same picture for A (274 ms, 1.1 s and 3.0 s for plain sessions of the three sizes) and flattering figures for the tables in row order. Two faults in it were fixed for the second run:

- Sessions written in one piece are not what months of use leave. They are now interleaved.
- The generated `RUN_FINISHED` gave `usage` as one object. AG-UI's is a list, one entry for each provider and model. The schema check caught it: 180 of 1,620 events failed. After the fix, none.

## Not measured

- **Drawing the session in GTK.** Building the widgets for a long session is likely the larger part of opening one, today and after. It is unchanged by this design.
- A database with hundreds of sessions, a spinning disk, an SSD, or another machine.
- Writing: what adding to `content` once a second costs while a reply streams.
- Reading while the daemon writes.
- A real session. The text is random words; the events are valid AG-UI, but shorter requests than a real one with tools would echo.
- The search provider's reads.
