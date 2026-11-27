# Decision: agent engine, build or reuse

Opened on 2026-11-27. **Open, and the nearest of the decisions to settled.** Listed as A3 in [Open questions](../open-questions-before-development.md), with E5. The summary is in [the overview](../architecture.md#agent-engine-build-or-reuse); the comparison of Pi and Tau, the layer-by-layer fit and the six options are in [OS agent: Build or reuse](../os-agent-computer-tools-use.md#build-or-reuse). This page gathers them and works out what the provisional answer commits Tureen to. The other pages are listed in [Decisions](README.md).

**One project.** An agent framework would replace the Tools, Policy and Runs layers that every plan shares, so this is decided for all of them.

## The question

Does Tureen write its own agent loop, tools, approval and events, or does it depend on, fork or embed an existing agent project?

## What rests on it

Whose loop runs a recipe or a prompt, whose file and command tools the OS agent has, whose registry outside tools join, whose tools the MCP server offers, what `tureen run` starts, and whose events become notifications. Every other page in this folder assumes the answer.

## Where it stands

Six options: native; native with borrowed code; depend on a framework; fork one; an outside agent as an optional engine; embed one as the engine. The provisional answer is **native, moving to borrowed code where a piece is worth taking, with an outside agent as an optional engine left open for later.** The reason is in the [fit table](../os-agent-computer-tools-use.md#how-well-each-layer-fits): what a framework would replace (providers, tools, approval, events, storage) is what Tureen is built around, and what a framework is better at (edit behaviour, output handling, long runs, prompts) is small in code and can be learned.

Since that was written, each reading has pointed the same way: Tau's source (a sound small loop inside a large product, no usable licence text), Codex and goose (Rust, so designs only), OpenHands' engine (Python and MIT, but about 160,000 lines on litellm, pydantic and Python 3.12), and the D1 measurement (the edit and tool-calling behaviour a framework would bring is small and now measured).

## The decision in parts

A first analysis, not yet discussed. See [what is new and what is not](README.md#what-a-page-holds).

### AE1. What "native" means writing

The provisional answer is a promise to write and keep these. Listing them makes the size visible, and shows where the learning comes from.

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

Option 2 is "borrow where a piece is worth it". By licence, as recorded in [Reference projects](../references.md#what-was-read):

| Project | Licence | Language | Can code be taken into GPL-3.0-or-later |
| --- | --- | --- | --- |
| aider | Apache-2.0 | Python | Yes, keeping its notices. |
| Newelle | GPL-3.0-or-later | Python, GTK | Yes. The same licence as Tureen. |
| OpenHands' engine | MIT | Python 3.12, pydantic | Yes, keeping its notice. Its code is tied to pydantic and litellm types. |
| `llm` | Apache-2.0 | Python | Yes, keeping its notices. |
| Codex, goose | Apache-2.0 | Rust | Designs only. A port is a new work written from a reading; whether a close port needs the notice is worth being careful about. |
| Tau | MIT declared; no licence text or copyright notice in the repository | Python, asyncio | Not safely. |
| Pi | Not found | TypeScript | Unknown (E5). |

Which pieces are worth taking has not been looked at piece by piece. Candidates to examine, none yet judged: aider's search-and-replace parsing and matching, Newelle's command permission rules, OpenHands' stuck detector and secret registry. Anything written for asyncio or pydantic would be rewritten on the way in, which may leave little that reading the design would not have given.

Two practical matters if anything is borrowed: where third-party notices are kept in Tureen's repository, and how a borrowed file is marked so that a later reader knows where it came from and what was changed.

### AE3. The outside agent is a separate question

Option 5, handing a run to an agent the user has installed, does not compete with the native engine. It is a second kind of run with different rules: its own models and keys, its own tools, and tool calls that are reported to Tureen, not run by it. It is weighed with ACP in [Engine interface and protocol](engine-interface-and-protocol.md#ep8-acps-two-roles), as B6. Closing this decision does not close that one.

### AE4. What would reopen it

A decision this basic should say what would change it. Suggestions:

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
| Pi's own code and licence. | E5 |
| A piece-by-piece look at what is worth borrowing. | AE2; no id yet |

## What would settle it

Little is left. E5 is the one outstanding reading, and nothing rests on it unless Pi turns out to be very different from its documentation. The decision could be closed as "native" now, with borrowing decided piece by piece as each piece is built.

## Steps to a decision

1. Go through AE1 and agree that the list is the commitment.
2. Read Pi's repository for its licence and anything Tau's port left out (E5), or decide it is not needed.
3. Agree the conditions in AE4.
4. Close A3: record the answer in the overview's [ground rules](../architecture.md#ground-rules) and in [Open questions](../open-questions-before-development.md).

## Related

- [Engine interface and protocol](engine-interface-and-protocol.md): outside agents over ACP.
- [OS agent: Build or reuse](../os-agent-computer-tools-use.md#build-or-reuse): the full comparison.
- [Reference projects](../references.md): what was read and where to look.
