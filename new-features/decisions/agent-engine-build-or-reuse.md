# Decision: agent engine, build or reuse

Opened on 2026-11-27. **Decided on 2026-11-27: Tureen builds its own agent engine.** Listed as A3 in [Open questions](../open-questions-before-development.md), with E5. The summary is in [the overview](../architecture.md#agent-engine-build-or-reuse); the comparison of Pi and Tau, the layer-by-layer fit and the six options are in [OS agent: Build or reuse](../os-agent-computer-tools-use.md#build-or-reuse). This page holds the decision, what it commits Tureen to, and what is still open inside it. The other pages are listed in [Decisions](README.md).

**One project.** An agent framework would replace the Tools, Policy and Runs layers that every plan shares, so this is decided for all of them.

## The question

Does Tureen write its own agent loop, tools, approval and events, or does it depend on, fork or embed an existing agent project?

## What rests on it

Whose loop runs a recipe or a prompt, whose file and command tools the OS agent has, whose registry outside tools join, whose tools the MCP server offers, what `tureen run` starts, and whose events become notifications. Every other page in this folder assumes the answer.

## The decision

**Decided on 2026-11-27: build our own.** The loop, the tools, approval, events and storage are Tureen's own code, on Tureen's own provider layer. No agent framework is depended on, forked or embedded.

Of the six options (native; native with borrowed code; depend on a framework; fork one; an outside agent as an optional engine; embed one as the engine):

| Option | After the decision |
| --- | --- |
| 1. Native | **Chosen.** |
| 3. Depend on a framework; 4. fork one; 6. embed one as the engine | **Closed.** |
| 2. Borrowing single pieces of code | Not part of what was decided. It does not change whose engine it is, so it is left to be judged piece by piece as each is built ([AE2](#ae2-what-might-be-borrowed-and-from-whom)). **My reading of the decision, not yet discussed.** |
| 5. An outside agent as an optional engine | **Wanted: B6 was answered yes on 2026-11-27.** A second kind of run beside Tureen's engine, not instead of it ([AE3](#ae3-the-outside-agent-is-a-separate-question)). When it is built is not set. |

The reason is in the [fit table](../os-agent-computer-tools-use.md#how-well-each-layer-fits): what a framework would replace (providers, tools, approval, events, storage) is what Tureen is built around, and what a framework is better at (edit behaviour, output handling, long runs, prompts) is small in code and can be learned.

Since that was written, each reading has pointed the same way: Tau's source (a sound small loop inside a large product, no usable licence text), Codex and goose (Rust, so designs only), OpenHands' engine (Python and MIT, but about 160,000 lines on litellm, pydantic and Python 3.12), and the D1 measurement (the edit and tool-calling behaviour a framework would bring is small and now measured).

## The decision in parts

A first analysis, not yet discussed, written before the decision. See [what is new and what is not](README.md#what-a-page-holds).

### AE1. What "native" means writing

The decision is a promise to write and keep these. Listing them makes the size visible, and shows where the learning comes from.

| Piece | Where the design comes from | In the plans at |
| --- | --- | --- |
| The loop: send, read calls, run them, repeat | Tau, OpenHands | [Conductor](../conductor.md#agent-loop-srcagentlooppy), [Threads, not asyncio](../architecture.md#threads-not-asyncio) |
| Checks and approvals in order, then tools together | Tau | [Policy](../architecture.md#policy) |
| Tools that declare what they touch, so two edits to one file wait | OpenHands | [OS agent lessons](../os-agent-computer-tools-use.md#lessons-from-other-projects) |
| The event log: stored then sent, rejoin by number | OpenHands, Codex | [Runs and events](../architecture.md#runs-and-events) |
| Approval as a pending result with permitted answers | Newelle, Codex, ACP | [Policy](../architecture.md#policy) |
| Risk judges | OpenHands | [Policy](../architecture.md#policy) |
| The `edit` tool, its matching ladder and its failure messages | aider, Codex, D1 | [Edit format](../os-agent-computer-tools-use.md#edit-format) |
| Output limits: head for files, tail for commands | Tau, Newelle | [OS agent lessons](../os-agent-computer-tools-use.md#lessons-from-other-projects) |
| The command runner: process group, time limits, environment | Tau, Newelle, Codex, D2 | [Commands](../os-agent-computer-tools-use.md#commands) |
| Command rules and reading a command line | Newelle, Codex | [Approval](../os-agent-computer-tools-use.md#approval) |
| The sandbox profile | Codex, D2 | [Containment](../os-agent-computer-tools-use.md#containment-and-approval) |
| Summarising a long run | Tau, OpenHands, aider | C6 |
| Noticing a stuck loop | OpenHands | [Conductor](../conductor.md#agent-loop-srcagentlooppy) |
| Steering a running agent | Tau | [OS agent lessons](../os-agent-computer-tools-use.md#lessons-from-other-projects) |
| Keeping secrets out of the model's view | OpenHands | [OS agent lessons](../os-agent-computer-tools-use.md#lessons-from-other-projects) |
| Small-model repairs and prompts | D1 | [Small local models](../architecture.md#small-local-models) |

Nothing on the list is large on its own. The plans' own warning applies to the last five: they are the parts that are "small in code and large in experience", and where Tureen will trail a dedicated agent for a while.

### AE2. What might be borrowed, and from whom

Decided on 2026-11-27: **designs by default; code case by case, with notices.** Tureen's code is written from reading the designs. A piece of code is taken only when it is judged, at the time, to be worth more than a rewrite, and only from a project with a clear compatible licence (aider, Newelle, OpenHands, `llm`). A borrowed file says in its header where it came from and what was changed, and the project's notice goes in a `THIRD-PARTY-NOTICES` file at the top of the repository. Nothing from Tau or Pi. (Looked up the same day: Pi turns out to be MIT, so the reason for Pi is its language, not its licence; Tau still has no licence text.)

Option 2 is "borrow where a piece is worth it". It was not settled with the decision, and need not be until a piece is being written. By licence, as recorded in [Reference projects](../references.md#what-was-read):

| Project | Licence | Language | Can code be taken into GPL-3.0-or-later |
| --- | --- | --- | --- |
| aider | Apache-2.0 | Python | Yes, keeping its notices. |
| Newelle | GPL-3.0-or-later | Python, GTK | Yes. The same licence as Tureen. |
| OpenHands' engine | MIT | Python 3.12, pydantic | Yes, keeping its notice. Its code is tied to pydantic and litellm types. |
| `llm` | Apache-2.0 | Python | Yes, keeping its notices. |
| Codex, goose | Apache-2.0 | Rust | Designs only. A port is a new work written from a reading; whether a close port needs the notice is worth being careful about. |
| Tau | MIT declared; no licence text or copyright notice in the repository | Python, asyncio | Not safely. |
| Pi | MIT (found on 2026-11-27, [facts](../experiments/e-facts/pi-warty-a2a-landlock.md): a licence file at the top of its repository; the copyright line changed on 2026-11-26) | TypeScript, Node.js | Designs, yes. A port keeps the MIT notice. Nothing can be taken as code into Python. |

Which pieces are worth taking has not been looked at piece by piece. Candidates to examine, none yet judged: aider's search-and-replace parsing and matching, Newelle's command permission rules, OpenHands' stuck detector and secret registry. Anything written for asyncio or pydantic would be rewritten on the way in, which may leave little that reading the design would not have given.

Two practical matters if anything is borrowed: where third-party notices are kept in Tureen's repository, and how a borrowed file is marked so that a later reader knows where it came from and what was changed.

### AE3. The outside agent is a separate question

Option 5, handing a run to an agent the user has installed, does not compete with the native engine. It is a second kind of run with different rules: its own models and keys, its own tools, and tool calls that are reported to Tureen, not run by it. It is weighed with ACP in [Engine interface and protocol](engine-interface-and-protocol.md#ep8-acps-two-roles), as B6, which was answered yes on 2026-11-27: Tureen should be able to drive outside agents. What that asks of the design is listed there.

### AE4. What would reopen it

A decision this basic should say what would change it. Accepted as written on 2026-11-27, as guides for a later review:

- A small Python engine appears that is properly licensed, built for threads or easily bridged, and lets a host supply its own model providers, approval and event storage. None of the projects read is that.
- Pi's code and licence turn out to allow more than its documentation suggested (E5).
- Long-run handling (summarising, steering, recovery) proves far larger than the plans expect once it is designed in detail. That would argue for borrowing more, not for depending on a framework.

## Evidence

| Have | From |
| --- | --- |
| Tau's source read; its loop is about 1,200 lines inside 46,000. | [Build or reuse](../os-agent-computer-tools-use.md#options) |
| OpenHands' engine read. | [The overview](../architecture.md#agent-engine-build-or-reuse) |
| Codex and goose read. | [Reference projects](../references.md) |
| Native tool calling and exact-text edits work on models from about 9B; the fallback is not needed now. | [D1 results](../experiments/d1/results.md) |

| Missing | Id |
| --- | --- |
| Pi's own code and licence. Nothing rests on it now; it matters only to borrowing and to B6. | E5 |
| A piece-by-piece look at what is worth borrowing. | AE2; no id yet |

## Still open

Nothing here reopens the decision. Answered on 2026-11-27: the list in [AE1](#ae1-what-native-means-writing) is the whole commitment; borrowing is by design first and code case by case ([AE2](#ae2-what-might-be-borrowed-and-from-whom)); the conditions in [AE4](#ae4-what-would-reopen-it) stand; outside agents over ACP are built after the OS agent, for native installs.

1. Which pieces, if any, are in fact borrowed: judged as each is written.
2. ~~Pi's code and licence (E5).~~ Found: MIT. It can be driven as an outside agent through its own JSON-lines mode, not ACP, and it does not ask before tool calls; what that means for driving it (B6) is not worked out.

## Next steps

1. Go through AE1 when the loop is designed in detail.
2. Look at borrowing only when a piece on AE2's list is about to be written.
3. Read Pi's repository (E5) before the outside-agent run is designed. E4 is looked up: ACP's Python library needs asyncio, so the adapter is Tureen's own code, decided on 2026-11-27 ([EP8](engine-interface-and-protocol.md#ep8-acps-two-roles)).

## Related

- [Engine interface and protocol](engine-interface-and-protocol.md): outside agents over ACP.
- [OS agent: Build or reuse](../os-agent-computer-tools-use.md#build-or-reuse): the full comparison.
- [Reference projects](../references.md): what was read and where to look.
