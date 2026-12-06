# Decision: sections, names and where tools run

Opened on 2026-11-27. **Decided on 2026-11-27: one section with several starting points.** Listed as B1, B2, B3 and C23 in [Open questions](../open-questions-before-development.md). The overview raises them under [Where agent runs live](../architecture.md#where-agent-runs-live) and in its [open questions](../architecture.md#open-questions). This page holds them together, because each is a question about how one engine is shown to the user. The other pages are listed in [Decisions](README.md).

**One project.** These are questions of product, not of engineering: the engine is the same whatever the answers. They are yours to answer. This page sets out what each answer would mean.

## The question

Four questions.

- **B1.** Is an OS agent run a Conductor tab with more tools switched on, or does it have its own **Agent** section with its own history and defaults?
- **B2.** Is "Conductor" still the right name once its loop also drives the OS agent?
- **B3.** Can an ordinary chat tab run tools for real, or do tools run only in Conductor and Agent tabs?
- **C23.** Does a call from the command line or an MCP client leave a session in the window's history?

## What rests on it

| Plan | What changes |
| --- | --- |
| [Conductor](../conductor.md#ui) | The tab, its header section, its history. |
| [OS agent](../os-agent-computer-tools-use.md#open-questions) | Whether it has a tab and a history of its own. |
| [MCP client](../mcp-client.md#where-the-tools-appear) | Where the tool-set panel appears; whether chat tabs get one. |
| [MCP server](../mcp-server.md#sessions-artifacts-and-runs) | How outside sessions are shown. |
| [Command line](../tureen-cli.md#sessions) | The options of `tureen run`; what is saved. |
| [GNOME](../gnome-desktop-integration.md#2-desktop-actions-and-app-actions) | Which desktop actions exist: New Conductor, New Agent. **Noted on 2026-12-06:** New Conductor was built in step 4; New Agent is [WP-204](../development/step-8.md#wp-204-the-missing-actions). |
| Storage | The `kind` of a session, and what the run tables are called. |

## The decision

Decided on 2026-11-27. The analysis further down is kept as the record.

**Decided on 2026-12-02,** for [step 4](../development/step-4.md#decided-on-2026-12-02): the section ships with the Conductor preset only; "New Agent" is added in step 7 with its tools. Agent sessions have one kind in storage, `agent`, and the preset and tool set are recorded with each session. The activity list is a window of its own, opened from the main menu.

| | Question | Decided |
| --- | --- | --- |
| B1 | One section or two. | **One section, several starting points.** One kind of tab and one history. "New Conductor" and "New Agent" are presets that set the tool set, the policy profile and the system prompt. History can be filtered by what a run used. |
| B2 | The name. | **Conductor is one feature and Agent is the other.** The engine has no name the user sees. |
| B3 | Tools in chat tabs. | **Tools in the `read` and `network` classes run for real in a chat.** Anything that writes, executes or costs money needs a run. The playground stays. |
| C23 | Calls from outside the window. | **Saved, in an activity list of their own.** With C22: every command is recorded there too. |

What follows, my reading and not yet discussed:

- **The section is called Agents** (decided on 2026-11-27). Before that: the section itself needs a name in the header, since Conductor and Agent are both inside it. Not chosen.
- **The loop inside a chat turn has a limit** (decided on 2026-11-28): at most 8 rounds of tool calls in one turn, a setting, after which the turn ends with a note. Each call goes through the ordinary policy: `read` by rule, `network` asking unless a rule allows it, on the compact card. A tool outside the two classes is refused, with a pointer to Agents.
- **A tool call in a chat is a compact card in the message flow** (decided on 2026-11-27): one collapsed line per call, expandable, the Agents section's card in its small form. No timeline. A chat with real tools is a small loop. What a chat tab shows of it (a card per call, with no timeline) is not designed. A read-only tool on a paid outside server still asks by the `paid` class.
- **An activity record is a session with an origin mark** (decided on 2026-11-27): `sessions.origin` is `window`, `cli` or `mcp`, and `--save` changes it. **Records are kept 30 days by default, a setting.** Before that: the activity list needs storage: proposed as a mark on `sessions` saying where a session came from (`window`, `cli`, `mcp`), which the history and the activity list each filter by. How long activity records are kept was not asked.
- **A tab can drift from its preset.** Recording the tool sources a session used, as UI1 asks, is what the history's filter reads.

### Proposed on 2026-11-30: tools in a chat tab

Four things were decided that day, in the questions for [step 2](../development/step-2.md#decided-on-2026-11-30):

- **A chat's model may call all of Tureen's tools,** `fetch_url` among them. This widens B3: a call that costs money may be made from a chat when the user allows it on the card. A tool in the `write` or `execute` class is still refused, with a pointer to Agents.
- **A switch for each tool** in the options panel, off by default, saved with the session.
- **The playground stays,** below the switches, and both may be on in one chat.
- **The step-2 build includes the loop and the card.**

The card, my proposal and not yet discussed:

- **One line for each call** in the message flow, between the model's words before the call and after it: the tool's title, a word for its state (running, done, refused, failed), and an arrow that opens the arguments and the result.
- **An approval is on the same line:** the question in words ("Fetch example.org?"), and buttons for once, for this reply, always, and no. A destructive style for "no" only.
- **A result is shown by its kind:** an image as an image, passages as a short list, a fetched page as its title and address.
- **A call the user must answer by hand** (the playground) keeps the form it has today.
- **Nothing else of a run is shown:** no steps, no timeline, no count of rounds. The note at the round limit is a line of its own.

## Where it stood

Written before the decision.

No leaning on any of the four. The overview's one firm statement is that an OS agent run and a Conductor run are the same thing with different tool sets.

## The decision in parts

A first analysis, not yet discussed. See [what is new and what is not](README.md#what-a-page-holds).

### UI1. What can wait, and what must not be assumed

Because the engine is the same either way, these answers can come late, after a Conductor tab exists to look at. That is only true if nothing built earlier assumes an answer. Three places where it could:

- **Session kinds.** The Conductor plan adds `conductor` as a `kind` in `chats`, in `history.CATEGORIES` and in `workspace_section.KINDS`. If agent runs later get their own section they need their own kind, and splitting one kind into two after sessions exist is a migration that must guess which is which. Recording the tool sources a session used from the start would make that guess unnecessary.
- **Table names.** The plan's tables are `conductor_runs`, `conductor_steps` and `conductor_artifacts`. Under the [re-architecture](re-architecture-scope.md#ra3-what-happens-to-stored-messages), every interaction type becomes a run stored one way, so these are the run tables for the whole app. Names that don't say "conductor" would survive any answer to B1 and B2. Since 2026-11-27 that is decided in substance: the tables are shared by every type and the schema is designed fresh; they are named `runs`, `run_events` and `artifacts`.
- **Policy profiles.** The overview already has separate `tab` and `agent` profiles. That is a distinction in defaults, not in sections, and does not decide B1.

So the engineering request from this page is small: neutral names in storage, and the tool set recorded per session. With that, B1 to B3 can be decided by looking at a working tab.

### UI2. One section or two (B1)

There is a third option between the two the overview gives.

| Option | How it looks | For | Against |
| --- | --- | --- | --- |
| **One section** | One kind of tab. A tool-set panel switches on Tureen tools, OS tools, outside tools. | Honest about the engine. One history. A run can mix image generation with file edits without the user choosing a kind first. | A tab that can chain images and a tab that can run commands on the computer look the same. The dangerous one has no place of its own. |
| **Two sections** | Conductor and Agent in the header, each with Drafts, Pinned and Recent. | The agent's risks, its working folder and its history are visibly apart. Defaults differ without explanation. | Two places for one thing. A run using both kinds of tool belongs to neither. More names to learn. |
| **One section, several starting points** | One kind of tab and one history, with "New Conductor" and "New Agent" as presets that set the tool set, the profile and the prompt. History can be filtered by what a run used. | One engine and one place, with the difference visible at the moment of starting. A third preset costs nothing. | The difference is only in how a tab began; a tab can drift from its preset. |

What differs between an agent run and other runs, whichever is chosen: it needs a working folder; its default approvals are stricter; it has undo for files; its system prompt is about files and commands; and its history may hold diffs and command output that the user would not want mixed into a list of stories and pictures.

### UI3. The name (B2)

"Conductor" names a feature: one prompt chaining Tureen's own interaction types. The loop underneath has no user-facing name, and the proposed module names (`src/agent/`, `src/tools/`) are already neutral.

| Option | Note |
| --- | --- |
| Conductor is the feature; the engine has no name the user sees | Works with two sections or with presets. "Agent" is then the other feature. |
| Conductor is everything a model drives | Works with one section. The name then covers running commands on the computer, which is a stretch from its musical sense of directing players. |
| A new name for the whole, with Conductor as one mode | Only worth it if a better word is found. |

Two practical points. A name is translated or kept as a proper noun in each of the app's languages, and that choice is made once. And the name appears in desktop actions, the command line (`tureen run` is already neutral) and the documentation, so it is cheapest to settle before the first release that shows it.

### UI4. Tools in chat tabs (B3)

Today a chat's tools panel is a manual playground: the user writes definitions and types the results. The question is whether a chat can also run tools for real.

| Option | For | Against |
| --- | --- | --- |
| **Playground only.** Tools run in Conductor and Agent tabs. | A chat stays what it is: nothing happens on the computer from a chat. Easy to explain. | The most natural place to use an outside search tool or a collection is a chat. Users of other apps expect it. |
| **A second mode in chat.** Chosen tools run for real, under the same policy. | Meets that expectation. No new tab kind. | A chat with real tools is an agent loop, with approvals, limits and a timeline. Either the chat tab grows all of that, or it shows a lesser version of it. |
| **Promote.** A chat that wants tools is opened as a run, carrying its conversation over. | One place where tools run and one way they are shown. | A step the user must take, and a conversation that changes shape partway. |

This interacts with B1. If chat tabs run tools for real, a chat is a run with a small tool set, and the app is "one engine, several starting points" whether or not it says so. If they don't, the line between talking and doing is a line between sections.

A middle position worth considering: real tools in chat limited to the `read` and `network` risk classes (search a collection, call a read-only outside tool), with anything that writes, executes or costs money needing a run.

### UI5. Calls from outside the window (C23)

The plans give two different answers today. The [command line plan](../tureen-cli.md#sessions) says a direct command saves nothing unless asked and `tureen run` always saves. The [MCP server plan](../mcp-server.md#sessions-artifacts-and-runs) says each MCP session is stored as a run titled "MCP: client name". The overview asks whether either leaves a session in the history by default.

"Saved" and "in the history" need not be the same thing:

| Option | What the user sees |
| --- | --- |
| Outside calls are sessions like any other | The history fills with one-line command calls and MCP sessions. |
| Outside calls are saved, and shown in a list of their own | An activity view: what scripts and outside clients did, with cost. The history stays the user's own work. |
| Outside calls are saved only when asked | Nothing to see, and nothing to check afterwards when a client has spent money. |

The second has a point in its favour beyond tidiness: a record of what an outside client did with paid models is a safety feature, and the MCP server's rule that allowed models start empty suggests that calls through it should always be visible afterwards. This ties to C22 (whether the command line saves by default).

## Evidence

Little evidence bears on these, and none needs measuring. The readings in [Reference projects](../references.md) were not made with these questions in mind. Newelle runs tools from inside its chat, which the overview records as a warning about where tools are run, not about where they are shown. How the other projects divide their sessions in the interface was not recorded, and none of them has Tureen's other interaction types, which is what makes the question harder here.

What would help more than reading: a mock-up of the header with one section and with two, and of a chat tab with a real tool call in it.

## What would settle it

Your answers. The useful preparation is making the options concrete enough to choose between: the mock-ups above, and a decision on UI1 so that the answers can wait without cost.

## Steps to a decision

1. Agree UI1: neutral storage names and a recorded tool set, so nothing is forced.
2. Decide C23 with C22. It is the most separable, and the MCP server and command line plans disagree until it is.
3. Sketch UI2's three options and UI4's three, as pictures or in a prototype branch once a Conductor tab exists.
4. Decide B1 and B3 together, then B2.
5. Revise the plans in the table above.

## Related

- [Re-architecture scope](re-architecture-scope.md): how runs are stored for every interaction type.
- [Engine interface and protocol](engine-interface-and-protocol.md): whether attaching to a run and to a session differ.
- [Tureen differentiation](../../tureen-differentiation.md): what Tureen is for, which is what the name and the sections should say.
