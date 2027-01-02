# Open points

What waits for the user's word, in one list, newest step first. **Nothing here stops the build:** each is built as its line says until the user decides otherwise. The lead adds a line as a package lands; one that is decided moves, with the date, to the page it concerns and is taken out here.

**Begun on 2026-12-31** from the "Open, for the user" lines of [step 25's page](step-25.md) and the lead's notes on WP-467a2 and a3. The older steps' open points are still on their own pages and not gathered here.

To answer, a number and a word is enough: "3: yes", "7: refuse it".

## Open now

Point 35 was decided on 2027-01-01, as it stood. **Points 39 and 40 were decided on 2027-01-01,** both as proposed: they are in the note of [WP-473](step-25.md#wp-473-the-command). **Points 1 to 34 were read by the user on 2026-12-31 and stand as built:** "All open decisions look good, I've read them." They are on [step 25's page](step-25.md#decided-on-2026-12-31-the-open-points), by their numbers. The next point is 41.

| | Point | As it is now | From |
| --- | --- | --- | --- |
| 36 | **Nothing in the timeline says that an agent at work was told of a change of its plan.** The agent's answer may say it, and what it was told is in the run's record | No row. The other way: a dim line, "The agent was told that task 5 was reworded" | WP-467a5 |
| 37 | **A plan approved with a diagram that was drawn again since:** approving the same text with the newer diagram takes two presses, **Take Approval Back** and then **Approve Document Version** | Two presses, and the line at the diagram says so. The other way: one button, "Approve with the newer diagram" | WP-469, before building |
| 38 | **Three new diagrams drawn in one reply show three cards,** though each says that a yes covers every diagram the run makes. The plan has it that a plan with three diagrams asks twice. **Measured 2027-01-01:** both models asked drew the three in one reply, so it is the usual case, and the person answered four cards (`gpt-6.2-sol`, `meta/muse-glimmer-1.5`, one run each) | Each card is answered by itself, as with every other call of one reply: a yes covers the calls of later replies. **Proposed:** one card for the new diagrams of a reply, as an outside tool's calls of one reply have it since WP-461, each with its source and a No of its own. It is a small package | WP-468b |

## A fault to mend, decided by the user

**Decided on 2027-01-01:** the lead mends it in step 25, in a commit of its own, after the builder's part now in the tree has landed. It is taken out here when it is done.

**A run that is stored and then forgotten.** Found by reading the source at `58c49295`, **not yet seen to happen.** In `Engine._start` the writer's job calls `run_store.start_run`, which commits. Then the same job makes up to two more writes in transactions of their own, `change_session_settings` where the message settled which model may be used, and `move_to_history`. If one of them fails, the `except` below goes by "no row names the files" and calls `_forget`, which drops the run and removes the files of its attachments. But the row is there.

- **What would be left:** a run that stays submitted with no worker, attachments whose files are gone, and a session that refuses the next message as busy, probably until the daemon starts again. Comments on a plan that the message carried may stay marked as on their way.
- **Since when:** the move to history came on 2026-12-02 (`b0657a34`), the settings on 2026-12-30 (`6d6c1a5f`). Both are on `main`.
- **First a test that fails,** with each of the two writes made to raise after `start_run`. If it cannot be made to fail, say so here.
- **Two ways to mend it:** take both writes into the run's own transaction, or treat what fails after the commit as a run that is stored, which keeps the run and its files. The first is better where it fits, since the run needs the settings it is stored with. Look at the start of a compact in the same file too.

## Seen once on CI, cause not found

No decision is asked: they are here so that a second time is known for one. Each passed on the runs after it.

| Test | Where | When |
| --- | --- | --- |
| `test_plan_page.PlanPaneTests.test_an_error_of_plan_again_and_of_plan_first_is_seen_in_the_pane_with_the_lower_half_folded` timed out on a click | flatpak 5 | `96a550a`, which touched nothing of a window |
| `test_model_summary.test_a_gateway_s_model_is_given_fallbacks_in_order_with_what_to_expect_of_them` timed out at its last wait | flatpak 3 | `15125fe` (WP-465d), which touched nothing of it |
