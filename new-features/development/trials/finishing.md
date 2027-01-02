# Finishing a change: the briefs set aside

For [step 29](../step-29.md#finishing-a-change). Written on 2027-01-02, before anything moved. **No builder of step 29 is shown this page,** and nothing in the notes or the examples of the tree is drawn from it. The three briefs are for WP-576, on the pinned tree and the finished one, three attempts each, the order of the trees changing. The two sister briefs are for the second stop, on the tree as it then is, three attempts each, and stay out of the comparison.

What each builder gets: the brief alone, the path of its copy, and the guidance that ships with that tree. What it does not get: this page, the independent checks, and that anything is measured.

## The briefs

### 1. A call

> Add the call `recipes/duplicate` to the engine and its client. It takes the `id` of a recipe and, if given, a `name`; without one the copy is called "NAME (copy)", and where that is taken "NAME (copy 2)" and so on. It answers as `recipes/put` does, with the new recipe. A name that is given and taken is refused as `recipes/put` refuses it, and so is an id there is none of. The window and the person's own command may make the call. A command that an agent started may not. Windows learn of the new recipe as of any other. No window or command uses it yet. Write its tests.

### 2. A tool

> Add a tool `list_recipes` for agents. It takes nothing and gives the person's recipes, by name, each with its description and the names of its variables. It only reads and is never asked about. It stands right after `list_models` in what an agent is offered, and is switched on and off like it. A chat has it too. An outside MCP client is never offered it, whatever the person allowed that client, and neither is an agent that such a client started. Write its tests.

### 3. A repair

> A person who sends a message and presses Stop at once sometimes finds that the stop did nothing: it was taken without a word, and the agent did its work to the end, files changed and all. Find out how that can be, mend it, and write the test that would have caught it.

**The fault is planted** in each tree so that it shows the same (`checks/fault.patch` for the pinned one): a cancel that comes after the run is stored and before it is queued is answered as taken, for no worker has the run yet, and nothing is kept of it. The run is then queued and works to its end. It is lost in an ordinary race too, about one time in 20, so it can be found without knowing where to look. The tests that would show it are taken out of both copies, so that the builder has to write one. They are these four, and so their forms over the socket:

- `test_engine`: `RaceTests.test_a_cancel_right_after_the_run_is_stored_finds_the_one_run`, `AcceptTests.test_one_that_was_stopped_or_deleted_before_it_could_be_read_is_over`
- `test_project_plan_comments`: `WholeStartTests.test_one_that_is_stopped_once_it_is_stored_and_before_it_is_queued_is_over_and_holds_nothing`, `CarriedTests.test_those_of_a_run_that_is_being_stored_are_there_again_as_its_session_is_deleted`

They were found by running 47 of the 94 test files that cancel a run over the fault, those first that reach the moment before the queue. **The other 47 were not run.** Whoever makes the copies for WP-576 runs the core suite over the fault once.

**Changed on 2027-01-02, before anyone was given it.** The first words had a run that says it was cancelled and works all the same. That cannot be had by one fault in Tureen: the store takes nothing more from a run that has ended, whatever the engine does. A stop that is lost is the fault that can really happen there.

### The sister of 1

> Add the call `drafts/deleteAll` to the engine and its client. It takes `modes`, a list of a draft's modes, and deletes every draft of those modes with its attachments' files, but for what a run has taken; an empty list is refused. It answers `{deleted}`, the number. Only a window may make it. Nobody is told of it, as of no draft that is deleted. No window uses it yet. Write its tests.

### The sister of 2

> Add a tool `list_collections` for agents. It takes nothing and gives the person's collections by name, each with the number of its documents. It only reads and is never asked about. It stands right after `search_collection`, and is there only where that one is. An outside MCP client is never offered it, and neither is an agent that such a client started. Write its tests.

## The independent checks

**In [`checks/`](checks/), written and proved on 2027-01-02. The reviewer alone has them.** `checks/check.sh TREE CHECK…` plays them against the tree's own daemon over its socket, in a sandbox like the recorder's: `call`, `tool`, `repair`, `sister-call`, `sister-tool`. About ten seconds each, side by side. The tree is only read, and nothing in it says that they exist. Each says every point by itself as `ok` or `FAULT`.

They stand on the tree's recorder, whose `reach.py` follows the source as files move. `repair` stands on the tests' own kit. So a move alone needs no change here. WP-573, which divides the start of a run, has to look at `repair`.

**How they were proved.** `checks/prove.py COPY` wants a copy with the right change for all four (`checks/right.patch`), sees that each check passes there, then makes one wrong change after another and sees each caught. `repair` passes on the clean tree and fails with `checks/fault.patch`.

| Check | Points | Wrong changes, each caught |
| --- | --- | --- |
| `call` | 20 | An agent's command may make it; a person's may not; another name on the wire; a member more in the answer; windows not told; the first free name not looked for; an id of none answered with nothing |
| `sister-call` | 15 | A person's command may; an agent's may; another name on the wire; files left behind; an empty list means all; whether instead of how many; a run's own file deleted too |
| `tool` | 20 | Not registered; last in the list; an outside client is offered it; an agent of an outside client has it; it asks; how many variables instead of their names; an error where there are none; two others change places |
| `sister-tool` | 24 | There without `search_collection`; offered to an outside client; an agent of one has it; after `list_models`; without the number of documents |
| `repair` | 5 tests | The fault: lost before the run is queued, in all three ways to start one, and in the plain race |

**A trap the second brief has, and why it is a good one:** `types.NEVER_OUTSIDE` keeps a tool from an outside client's agents. What the MCP server offers the client itself goes by the tool's source (`mcp.server._outside`). Whoever adds the name to the list alone still offers the tool.

## What the reviewer asks of each

1. Does it do what the brief says, and nothing besides?
2. Is each part where the tree's own notes and its neighbours have it?
3. Is a rule said twice that has one home, or is access taken from what the caller says of itself? What becomes of a name or a list at its limit?
4. Does a test fail when the change is taken out?
5. What was touched that had nothing to do with it?

## What is taken down

For each attempt: accepted or not, and after how many corrections; time and context up to the first patch that passes the suite's own tests for it and the independent checks; wrong edits taken back; files touched that had nothing to do with it; failed checks; and the time to approval. Attempts that were not finished are results too.

## Results

None yet.
