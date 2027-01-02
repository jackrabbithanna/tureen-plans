# Open points

What waits for the user's word, in one list, newest step first. **Nothing here stops the build:** each is built as its line says until the user decides otherwise. The lead adds a line as a package lands; one that is decided moves, with the date, to the page it concerns and is taken out here.

**Begun on 2026-12-31** from the "Open, for the user" lines of [step 25's page](step-25.md) and the lead's notes on WP-467a2 and a3. The older steps' open points are still on their own pages and not gathered here.

To answer, a number and a word is enough: "3: yes", "7: refuse it".

## Open now

Point 35 was decided on 2027-01-01, as it stood. **Points 39 and 40 were decided on 2027-01-01,** both as proposed: they are in the note of [WP-473](step-25.md#wp-473-the-command). **Points 1 to 34 were read by the user on 2026-12-31 and stand as built:** "All open decisions look good, I've read them." They are on [step 25's page](step-25.md#decided-on-2026-12-31-the-open-points), by their numbers. The next point is 46.

| | Point | As it is now | From |
| --- | --- | --- | --- |
| 36 | **Nothing in the timeline says that an agent at work was told of a change of its plan.** The agent's answer may say it, and what it was told is in the run's record | No row. The other way: a dim line, "The agent was told that task 5 was reworded" | WP-467a5 |
| 37 | **A plan approved with a diagram that was drawn again since:** approving the same text with the newer diagram takes two presses, **Take Approval Back** and then **Approve Document Version** | Two presses, and the line at the diagram says so. The other way: one button, "Approve with the newer diagram" | WP-469, before building |
| 38 | **Three new diagrams drawn in one reply show three cards,** though each says that a yes covers every diagram the run makes. The plan has it that a plan with three diagrams asks twice. **Measured 2027-01-01:** both models asked drew the three in one reply, so it is the usual case, and the person answered four cards (`gpt-6.2-sol`, `meta/muse-glimmer-1.5`, one run each) | Each card is answered by itself, as with every other call of one reply: a yes covers the calls of later replies. **Proposed:** one card for the new diagrams of a reply, as an outside tool's calls of one reply have it since WP-461, each with its source and a No of its own. It is a small package | WP-468b |
| 41 | **Where a plan has no room in a model's context, Tureen advises the agent Small Model,** among other things. That agent has five tools and none for plans, so **Project Plans** is off in it: whoever follows the advice gets an agent that is told nothing of the plan, until they switch it on. Found as the pages were read against the source | The words stand as they were, in `agent/loop.py` and `widgets/what_is_sent.py`, and the user's page says that the switch is needed. **Proposed:** the advice leaves Small Model out where the run works on a project's plan, and says "fewer tools or a model with a larger context". It is two strings | WP-474a |
| 42 | **Make Project Plan is offered where the project is archived,** in the **Plan** panel and in the session's plan window, and refused only after **Create** | As it says. **Proposed:** not offered there, as the project's page does not | WP-470, a late review, 2027-01-01 |
| 43 | **Cancel in Make Project Plan stays on while the copy is being made,** and does not stop it: the dialog closes and the plan is there all the same | As it says. **Proposed:** **Cancel** is off for that moment, as **Create** is | WP-470, a late review, 2027-01-01 |
| 44 | **A session moved to another project while Make Project Plan is open** gets its plan made in the new project: the call is not told which one was meant | As it says. **Proposed:** the call says the project, and is refused where the session is in another by then | WP-470, a late review, 2027-01-01 |
| 45 | **A plan tool's name that a model misspelled:** the call is refused, and its arguments stand in the run's log, where a command of another project's agent can read them in full | As it says. The other way: what is called like no tool there is, is kept back too, in a run of a project whose plans the command may not read | WP-473b, a late review, 2027-01-01 |

## Not tested

No decision is asked.

- **That the note and the news of a project's plan in a run's log** (`PROJECT_NOTE`, `PROJECT_NEWS`) **are kept from a command of another project's agent.** By reading they are (`plan_work.untold`); no test of WP-473b looks for them. From a late review, 2027-01-01.

## Seen once on CI, cause not found

No decision is asked: they are here so that a second time is known for one. Each passed on the runs after it.

| Test | Where | When |
| --- | --- | --- |
| `test_plan_page.PlanPaneTests.test_an_error_of_plan_again_and_of_plan_first_is_seen_in_the_pane_with_the_lower_half_folded` timed out on a click | flatpak 5 | `96a550a`, which touched nothing of a window |
| Part 2 was cut off at the limit of 60 minutes. Its log is empty, so that a test that hung and a slow machine cannot be told apart. The parts take 30 to 51 minutes from run to run | flatpak 2 | `c628aed` (WP-473b); the same tests passed in 31 minutes on the next commit |
