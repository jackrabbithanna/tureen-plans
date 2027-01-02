# Step 27. MCP results in chats and Unicode in tool schemas

Begun as a plan on 2026-12-31. This page divides step 27 of the [development plan](README.md) into WP-504 to WP-511. **Planning is open. Nothing is built.** [Step 26](step-26.md) ends at WP-499. By the user's request the first number here is five higher, leaving WP-500 to WP-503 free. The next number is WP-512. WP-511 is built in three parts, WP-511a to WP-511c. A review on the same day changed WP-504, WP-508 and WP-511.

The first two problems came to light while testing [step 24](step-24.md) with alphaXiv on the native Meson installation. The user then added [WP-508](#wp-508-unlimited-rounds-of-tool-calls-in-a-chat-by-default) for chat rounds, [WP-509](#wp-509-the-right-name-in-each-history-menu) for the sidebar menus, [WP-510](#wp-510-date-time-and-working-environment-in-chats-and-agents) for the date, time and working environment and [WP-511](#wp-511-message-queuing-in-chats-and-agents) for follow-up messages.

| Part | What it holds |
| --- | --- |
| [What the user asked for](#what-the-user-asked-for) | The six changes |
| [What was found](#what-was-found) | Three runs, a replay and four tools left out |
| [What the source has today](#what-the-source-has-today) | Where results are sized, sent again and validated |
| [How it is built](#how-it-is-built) | Proposed limits, recovery, Unicode, [what other agents supply](#what-other-agents-supply) and [how they handle follow-ups](#how-other-agents-handle-follow-ups) |
| [The packages](#the-packages) | WP-504 to WP-511 in build order |
| [What must hold](#what-must-hold) | Checks across packages |
| [Stop and look](#stop-and-look) | What to try on the native build |
| [Left out](#left-out) | Other findings from the runs |
| [Risks](#risks) | What to measure before choosing defaults |

## What the user asked for

- “Control cumulative MCP result size and repeated transmission of large chat results.”
- “Support Unicode property expressions in MCP input schemas.”
- Set **Rounds of tool calls in a chat** in Preferences to **Unlimited** by default.
- Give each saved item's menu the right name. Under **Saved Agent Runs** the user wants **Rename Agent** and **Pin Agent**. The same rule applies to decisions, images, comparisons and conversations.
- Give models the current date, day of the week, optional time zone and access to the current time on demand in chats and agent runs. Tell agents doing computer work about the operating system, shell and effective permissions.
- Let people queue follow-up messages in chats and agents while a run is working, without having to stop it or wait to type the next message.

The user chose the six changes, the default for chat rounds, the [queue behaviour](#wp-511-message-queuing-in-chats-and-agents) marked below and the starting number. The result sizes, the defaults for sharing time information and the other implementation choices below are proposals.

## What was found

On 2026-12-31, native Tureen 0.21.0, schema 64, OpenAI `gpt-6.2-sol`, chat `5ad4a00d-71ff-4b05-9df1-c670b4f09b3c`. The first message was

> Search alphaxiv for the 10 most recent academic papers by Michael Levin, who does work on genetics and cellular intelligence. List the titles, date of publication, and provide a summary of each.

| | Find ten papers | Reformat as headings | Explain one paper |
| --- | ---: | ---: | ---: |
| Elapsed | 73.0 s | 16.4 s | 14.4 s |
| Requests to the model | 4 | 1 | 1 |
| Calls to alphaXiv | 11 | 0 | 0 |
| Input tokens reported by the host | 238,092 | 107,502 | 116,716 |
| Of those, read from cache | 111,783 | 106,222 | 107,499 |
| Output tokens | 2,672 | 1,173 | 659 |

**What worked.** The researcher lookup gave ten titles, dates and IDs. The model asked for pages of eight papers together and then the other two. All eleven calls succeeded. Each stored text appeared once in its tool message. Both answers listing the papers kept all ten titles, dates and IDs. The third answer used a point from Figure 2 of *Large-Language Models as a Cognitive Virus*.

**What took the room.** The ten calls of `answer_pdf_queries` returned 137 selected pages, 389,891 characters or 392,401 UTF-8 bytes before the lines naming their handles. Each fitted the limit of 131,072 bytes for **one** result. Rebuilding the requests with the installed code gave these estimates, including the handle lines.

| Request | History, estimated tokens | Of which the ten papers | Other history |
| --- | ---: | ---: | ---: |
| Finish the first answer | 99,224 | 98,151 | 1,073 |
| Change the layout | 100,592 | 98,151 | 2,441 |
| Explain one paper | 101,962 | 98,151 | 3,811 |

The papers took 97.6% of the history for the change of layout. [WP-452](step-24.md#wp-452-an-outside-result-given-once) dealt with two copies inside one result. Here the same ten results travelled again in later requests.

**What was tried offline.** Passing the saved texts through Tureen's existing result formatter with a limit of 4,096 tokens **per call** gave an estimated 40,960 tokens together. At 2,048 it gave 20,480. All ten first pages fitted at 2,048, but the passage on Figure 2 was gone. These figures measure size alone. They give us a test for reading further.

**What failed before the chat.** Tureen accepted 45 definitions, registered 41 and offered all 23 marked read-only in the chat. The four left out were `create_community`, `create_community_post`, `edit_community_content` and `update_community`. All four were marked as able to write. The installed validator rejected the same Draft 7 `pattern` in each, under `name` or `title`. The following is a small example of the two checks together.

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "properties": {
    "title": {
      "type": "string",
      "allOf": [
        { "pattern": "^[^\\r\\n]*$" },
        { "pattern": "[\\p{L}\\p{N}]" }
      ]
    }
  },
  "required": ["title"]
}
```

The second expression requires a letter or a number somewhere in the title. In a local trial the installed `regex` library matched `北`, `٣`, `Ⅳ`, `𐐀` and `x!` and refused `--`, `_` and a combining accent alone. Tureen rejected the schema before any title could be checked.

## What the source has today

| Where (Python files under `src/`) | What it does |
| --- | --- |
| `agent/context.py`, `tools/executor.py` | `result_tokens` follows the model's context and two settings. The automatic share is 12.5%, capped at 32,768 tokens. The executor gives each call four bytes per token and keeps `resultBytes` across an approval. |
| `tools/mcp.py`, `tools/executor.py` | `result_of` stores the text and fits a preview. `_from_tool` can add a distinct structured value and the lines saying what a handle put into the call. The final message can therefore exceed the text's allowance. |
| `tools/tureen.py`, `tools/types.py` | `read_result` reads a stored result by character offset or a path into a value. `how_to_read` goes by the tools actually selected. **Read Stored Result** was off in this chat. |
| `chat_run.py`, `run_store.py`, `engine/sessions.py` | `sent_messages` and `context_of` reconstruct the history from the current turns, the log and any summary. The chat also has a draft estimate and a request for **Count Exactly**. |
| `settings_policy.py`, `settings_store.py`, `chat_run.py` | `limits.chat_tool_rounds` defaults to 20. The row accepts **Unlimited** (`None`) or 1 to 50. `_below_session` skips invalid global and profile values before `_round_limit` sees them. The latter accepts any positive integer. Several calls in one model reply count as one round. |
| `window.py`, `widgets/history_sidebar.py` | `_fill_history_menu` uses **Chat** for every saved session in both the three-dot and right-click menus. `_upsert` gives every button the tooltip **Chat actions**. The row data already includes the session's `kind`. |
| `chat_run.py`, `agent/loop.py`, `run_instructions.py` | A chat's `prepare` puts `wire.system` before the messages. An agent's `system_prompt` joins named parts that **What Is Sent** can show. Neither supplies the current date. |
| `agent/loop.py`, `tools/runner.py`, `tools/contain.py`, `tools/policy.py` | `folder_rules` and `_commands` already describe folder grants, command isolation and network access. The runner uses `/bin/sh -c` where a shell is available. The policy checks each call. |
| `tools/tureen.py`, `tools/registry.py`, `agent/presets.py` | Tureen registers its own read tools. A chat selects them by name. An agent's defaults can include every tool from a source, so adding a tool can change a preset. |
| `widgets/chat_view.py`, `widgets/chat_input.py`, `chat_run.py` | `_send_blocked` prevents another turn while busy. The button becomes **Stop**. `ChatKind.steerable` is false. |
| `widgets/agent_view.py`, `engine/engine.py`, `agent/loop.py` | **Run** is unavailable while busy. **Tell the orchestrator something** already sends text to the working agent through `_steer`. The agent reads it between rounds. |
| `drafts.py`, `engine/drafts.py`, `run_store.py` | Draft revisions protect newer edits. `start_run` takes attachments and consumes the matching draft in the transaction that starts a run. A second open run in the same session is refused. |
| `artifact_store.py`, `runtime.py`, `engine/engine.py` | `sweep` runs as the engine's process starts and removes every artifact older than 24 hours that no run and no draft holds. `_named_artifacts` refuses one that a draft other than the send's own holds. Neither knows of a queue. |
| `engine/records.py`, `agent/loop.py`, `widgets/agent_view.py` | The request represents Standard speed and Automatic detail by omitting the fields. `fill` can supply omitted values from the session. An explicit empty `system` suppresses the agent's default instructions. |
| `engine/engine.py`, `run_store.py` | The ordinary start path can store a `REJECTED` run with a message and take its attachments. `start_run` reads the project, plan, purpose and task from the session when it inserts the run. |
| `project_store.py`, `plan_work_store.py` | Moving a session clears its plan. Changing the work can select another task. Even a run for the whole plan normally calls `hold_again` for the session's other tasks still in progress. |
| `widgets/chat_view.py` | `_compact_first` can start a compact, a run of its own, before a message. The message waits in the tab's memory alone. |
| `run_words.py` | `state_words` tells a full answer from a run that completed after an unanswered question, a limit, a stuck loop or a full context. A reply cut off at its length limit after some text counts as completed. |
| `widgets/queued_run.py`, `session_states.py` | **Queued** already names a run that waits because four others work. |
| `agent/trimming.py` | [WP-341](step-15.md#wp-341-old-tool-results-trimmed) shortens older results before an agent needs a summary. It requires a readable handle and `read_result`. Its first recorded replacement for a call persists. Chats have no such step. |
| `tools/registry.py`, `tool_calling.py`, `structured.py` | Registration goes through `parse_tools` and `schema_validator`. A call's arguments are checked again, sometimes with a freshly made validator. The same helpers also serve manual tools and structured replies. |
| `requirements.lock`, the Flatpak manifest and `src/meson.build` | `regex` 2026.9.10 is already pinned and packaged for both architectures. Meson checks for `jsonschema` but has no direct check for `regex`. |

## How it is built

### One turn and earlier turns

A **turn** starts with one user message and includes every model request and tool round up to its answer. An approval, a restart or a second batch of calls belongs to that same turn.

**Proposed starting figures for a chat.** Let `B` be the byte allowance the model has for one ordinary tool result at the start of the turn. Apply the existing per-call rules first. Then share the following amounts when preparing each request.

| What goes into the request | Proposed allowance | With the model in the trial |
| --- | ---: | ---: |
| MCP results from the current turn, all servers and rounds together | `B` | 128 KiB |
| Pages read back with `read_result` in the current turn, together | `B` again | 128 KiB |
| Recoverable tool results from all earlier turns together | `min(B, 16 KiB)` | 16 KiB |

These are bounds on the result text that Tureen can safely shorten. Count the UTF-8 bytes of the final text, including the notices. A model's actual token count, a server's network reply and the size of its stored artifact are separate measurements.

1. Keep each call paired with its result. Set aside the space needed for each handle, the notice of what was cut, and facts such as what was put into a call. Keep a small result whole. Divide the remaining space equally among longer ones, giving unused room back to the others. Break ties in the order the model made the calls.
2. Keep complete characters. Name the point to read on from in characters. A cut through JSON must be labelled as an excerpt. Where the text and structured value differ, each omitted part must have its own way back.
3. Keep errors, refusals, required notices and anything that cannot be recovered. Charge their bytes first. If these alone exceed the allowance, give no further excerpts and record the excess and its reason. A result body must never disappear without an explanation.
4. Keep the original messages, artifacts and call IDs. Shorten only what the model is sent. Record which calls were shortened and how much was sent. A person can still inspect the original result and the full stored text.
5. The first round may use all of `B`. When a new round does not fit, shorten the earlier rounds together to half of `B`, once, and leave the other half to the new round and those after it. Leave the earlier excerpts alone until that half is full. Without this, every round after the first full one would rewrite all the results before it, break the cache each time and wear the evidence away. A chat with [unlimited rounds](#wp-508-unlimited-rounds-of-tool-calls-in-a-chat-by-default) can have many such rounds.

**Reading further.** If **Read Stored Result** is on, give the handle and a usable offset or path. All `read_result` pages in the current turn share their own `B`. In a trial with `B` of 131,072 bytes, one formatted page used 131,067. Five bytes cannot hold even one earlier page's handle and notice.

1. Reserve the bytes for every page's handle, range and required notices first. Apply rule 3 above if those alone exceed `B`.
2. Give the remaining space to page text, newest first in the model's call order. Keep each page whole where it fits. Shorten even the newest if necessary. Leave a way to read each omitted passage without repeating the outside call.
3. Recalculate the displayed range and continuation offset from the characters actually sent. Count the final UTF-8 bytes again, including the revised notices. If no character fits, say so and keep the original offset. In later turns count recoverable pages with the other earlier results.

**When it is off**, the proposal is to keep the limits, tell the model that it has only an excerpt and tell the person how to enable **Read Stored Result** under **Tools** for the next turn. Never switch a tool on by changing the history. Avoid suggesting that the model pass a handle to an outside tool to read it. That could send its entire contents elsewhere.

### Choices still open

| Choice | Starting proposal | What would change it |
| --- | --- | --- |
| How much to give the current turn and how much to send again | Try the three allowances above with existing settings first | A scripted answer loses its evidence, or reading on costs more than it saves |
| Shorten when **Read Stored Result** is off | Give excerpts and a visible explanation, as above | If the user prefers full access in that turn, keep today's behaviour until the tool is selected |
| When to change a cached prefix | Keep earlier excerpts stable while new results fit. When they do not, shorten the earlier rounds to half of the allowance once, so that several rounds fit before the next change | Compare total input, uncached input, cache writes, extra calls and time on the same task |
| Which runs | Start with chats in the window and terminal. Keep the sizing rule independent of the window | Extending the rule to agents needs a separate check alongside WP-341 and sub-agent ownership |

### Unicode in an outside tool's input

Use one local interpretation for checking the schema and for checking arguments. The installed `jsonschema` uses Python's `re` both to check the syntax and to search the value. Passing the first check alone leaves the second broken.

The proposal is to use the packaged `regex` library for patterns with Unicode property escapes, with a bounded match time. Retain the ordinary validator for other expressions. Keep this choice local to MCP input schemas. Check both `pattern` and the keys of `patternProperties`, including how the draft decides which other properties remain to be checked. Keep the server's original schema for display, acceptance, fingerprints and transmission.

### What other agents supply

| Agent | Examples of context the model can receive |
| --- | --- |
| [Codex](https://github.com/openai/codex/blob/main/codex-rs/core/src/context/world_state/environment.rs) | Current date, time zone, working directory, shell, workspace roots and limits on file and network access, depending on the configuration |
| [Gemini CLI](https://github.com/google-gemini/gemini-cli/blob/main/packages/core/src/utils/environmentContext.ts) | Date with the day of the week, operating system and workspace information |
| [Claude Code](https://code.claude.com/docs/en/context-window) | Project instructions, saved memory, MCP tool names and skill descriptions |

Tureen already gives [agents](../../../documentation/agents.md#what-is-sent) the applicable folder rules, project instructions, notes and skills. A local date and weekday help interpret “the last seven days” and “last Friday”. A time zone helps with deadlines across regions, but can disclose a location. For “how long until noon?” the model needs a fresh clock reading. Finding the newest papers still takes a current source.

### How other agents handle follow-ups

| Client | What happens while work is in progress | What to take from it |
| --- | --- | --- |
| [Codex Remote](https://developers.openai.com/blog/mastering-codex-remote-for-engineering) | **Queue** starts the next turn after this one finishes. **Steer** feeds a correction into the active turn. The default is configurable. | Name the two actions separately. The [Codex CLI tests](https://github.com/openai/codex/blob/main/codex-rs/tui/src/chatwidget/tests/composer_submission.rs) also cover editing queued input and checking which submissions arrived after a disconnect. |
| [Claude Code in the terminal](https://code.claude.com/docs/en/interactive-mode#queue-messages-while-claude-works) | Queued text can reach Claude after the current tool calls, within the same turn. Pending entries are visible and can be taken back for editing. An attached editor selection is captured when queued. | Show pending messages and preserve what the person attached. In Tureen only **Steer** should affect the current run. |
| [VS Code chat](https://code.visualstudio.com/docs/chat/chat-overview#send-messages-while-a-request-is-running) | Offers **Add to Queue**, **Steer with Message** and **Stop and Send**. Pending messages can be reordered. | Allow reordering and keep **Stop** separate so a person can stop spending without starting another run. |
| [OpenCode in the terminal](https://opencode.ai/docs/cli/tui/) | Enter steers, while a separate key sequence queues a prompt for later. | Label the action Enter will take. Tureen's main composer will queue while busy in both kinds of tab. |

**For the alphaXiv example**, queue “Reformat the list as headings” while the papers are still being fetched. It needs the completed list. In an agent run, “You have the wrong Michael Levin” belongs in **Steer** so the agent can change course before fetching more papers.

## The packages

| Package | What | Size |
| --- | --- | --- |
| [WP-504](#wp-504-one-allowance-for-the-results-of-a-turn) | One allowance for all MCP results in a chat turn | L |
| [WP-505](#wp-505-what-a-chat-sends-again) | Shorter history, reading further and showing what was sent | L |
| [WP-506](#wp-506-unicode-properties-in-mcp-input-schemas) | Register and call tools whose input checks use Unicode properties | L |
| [WP-508](#wp-508-unlimited-rounds-of-tool-calls-in-a-chat-by-default) | Make **Unlimited** the default for **Rounds of tool calls in a chat** | S |
| [WP-509](#wp-509-the-right-name-in-each-history-menu) | Name the saved item correctly in each sidebar menu | S |
| [WP-510](#wp-510-date-time-and-working-environment-in-chats-and-agents) | Date, weekday, optional time zone, time on demand and the agent's working environment | L |
| [WP-511](#wp-511-message-queuing-in-chats-and-agents) | Queue follow-up messages in chats and agents and keep steering available for agents, in [three parts](#wp-511-message-queuing-in-chats-and-agents) | L |
| | **[Stop and look](#stop-and-look)** | |
| [WP-507](#wp-507-the-pages-and-the-last-checks) | The user's pages, the three turns again and the last checks | S |

WP-505 uses WP-504's measurement and recovery rules. WP-506, WP-508, WP-509 and WP-510 each stand alone and can be built first. WP-511 needs none of them but comes after [step 26](step-26.md), since a queued message takes along the session's project plan, checkout and waiting comments. WP-507 closes the step after all seven.

**In every package** follow [How the tests are run](README.md#how-the-tests-are-run-since-2026-12-24). Use a scripted MCP server, a scripted model, invented texts and a temporary store. No test needs alphaXiv, the user's history or a paid request. Update any page the package makes inaccurate and translate new strings shown to the person.

### WP-504. One allowance for the results of a turn

- **Read first** [one turn and earlier turns](#one-turn-and-earlier-turns), [WP-278](step-12.md#wp-278-the-limit-follows-the-model) and [WP-452](step-24.md#wp-452-an-outside-result-given-once).
- **Where to count.** Size the assembled results before asking the model again, after parallel calls have settled. Use the recorded outside tool and call ID, including a call made through `call_tool`. Exclude hosted searches, their permits and the model's own text.
- **Keep the way back.** Record enough information when making a result to distinguish its stored text, structured value and notices. Where a value would otherwise exist only in the message, store it before shortening it. Keep the single copy for equal text and structured data. Never infer a handle from words supplied by the server.
- **Stay within the turn.** Carry the budget over an approval and a daemon restart. A later round shares it with earlier ones by the rule for a round that does not fit. Count the pages read back in their own allowance. Keep the same selection on retry with the same inputs. No result changes because one server answered sooner.
- **Tests** cover one call, many small calls, one long beside several short, eight then two, two servers, a held tool, mixed text and JSON, a wrapped duplicate, multibyte cuts, a missing artifact, refusals and a stop during approval. Add twenty-five rounds of small results, counting how often an earlier excerpt changes, and a model that reads all ten papers back. Exercise small, unknown and large contexts and a lower user ceiling.
- **Test the page allowance** with several maximum-sized reads, including parallel reads that finish in reverse order, multibyte text at the cut and a case where only notices fit. Read on from each reported offset and check for skipped or repeated characters.
- **Done when** ten recoverable results of about 39 KiB each fit together in 128 KiB on the last request of the trial, including their notices. Every paper is represented and each full text can be read back exactly. The same test with the calls finishing in reverse order gives the same shares. After the allowance is first exceeded, rounds that fit in the freed half leave the earlier excerpts byte for byte the same. Reading all ten papers back stays within the second allowance, including the handles and notices for earlier pages.
- **Triggers** include `module`, `tool`, `string` and `page`, plus `call` where the engine's record changes.

### WP-505. What a chat sends again

- **Read first** [the choices still open](#choices-still-open), [WP-341](step-15.md#wp-341-old-tool-results-trimmed) and [WP-454](step-24.md#wp-454-found-tools-and-the-cache).
- **At the next message** apply the smaller allowance to earlier recoverable results, including large results of Tureen's own tools where the stored text can be identified safely. Leave the user's and assistant's words intact, including links. Keep small histories byte for byte when they fit.
- **One reading of the history** for the composer, **Count Exactly**, sending, a retry and continuation after a question. Use the current branch of the conversation. An edited or replaced turn contributes nothing from the abandoned version. A summary takes precedence over the turns it covers.
- **Keep the record usable.** Distinguish a current excerpt from a replacement for an earlier turn. WP-341's first replacement for a call wins, so a temporary excerpt cannot be written as that event. Check restart, **Run Again**, **Compact**, **Undo** and **Rebuild from the full history**. Old logs with no reliable link to a stored result keep their original words.
- **Show the effect.** In the context estimate and the terminal give the number of shortened results and the estimated amount saved. A tool row should distinguish what the model received from what is stored. Show how to read on when the tool is off. Keep exports and the original history intact.
- **Tests** exercise the reader on, off and changed between turns, a later request for one omitted passage, a missing or foreign handle, two windows and a restart. Check that the provider's rules for carrying earlier reasoning still hold after a history change.
- **Done when** the reformat request carries at most 16 KiB of the ten results in the trial and all ten titles, dates and IDs remain available. With the reader on, the third turn retrieves a fact placed beyond the excerpt of one paper without fetching any paper again. A fourth turn shows that the requested page has not become a new permanent copy.
- **Triggers** include `module`, `call`, `string` and `page`. Add `setting` or `table` if the chosen design adds a setting or migration.

### WP-506. Unicode properties in MCP input schemas

- **Read first** [the failing example](#what-was-found), [Unicode in an outside tool's input](#unicode-in-an-outside-tools-input) and the [MCP trust rules](../mcp-client.md#trust).
- **Check the whole path.** Follow registration through `tools/registry.py`, `tool_calling.parse_tools` and `structured.schema_validator`. Use the same rules for saved and newly compiled validators, direct calls, calls through `call_tool` and a call resumed after approval. Select the rules from the registered source of the tool. A name containing `__` proves nothing.
- **Keep the rest of the schema.** Check nested arrays, `allOf`, local references, property names, `additionalProperties` and `unevaluatedProperties` where the draft supports them. Preserve search semantics, anchors, ordinary patterns, escaped literal backslashes and all sibling constraints. Keep reference resolution offline.
- **Bound the work.** Set and test limits on pattern size, compilation work and the total matching time per check. Reject an unknown property, unsupported syntax or exhausted limit with a useful location. A timeout must abort validation even under `not` or an alternative branch. Never send a call on a validation failure. Keep other tools available.
- **Keep the scope narrow.** No process-wide replacement of the regular expression engine. Manual tool definitions, response schemas, MCP output schemas and engine protocol schemas keep their present checks. Verify the dependency in Meson and the Flatpak on both architectures.
- **Refresh.** Recheck accepted definitions previously left out as `unfit` on registration. An unchanged definition can become usable. A changed definition still requires acceptance. Preserve all switches, approval rules and read-only checks. Name the offending field in Preferences for a tool still left out.
- **Tests** use invented definitions like the four above. Cover `\p{L}`, `\P{N}`, `\p{Script=Greek}`, a character class, a letter outside the basic multilingual plane, non-ASCII numbers, punctuation alone and a newline between letters. Include a bad property, an escaped literal, a bounded failure and a good tool beside a bad one.
- **Done when** a scripted server with 23 read-only tools and 22 others registers all 45. The same 23 are eligible for chats. A valid title reaches the server unchanged, and a punctuation-only title or one with an embedded newline never reaches it. A separate malformed definition remains out after a restart.
- **Triggers** include `module`, `tool`, `string` and `page`.

### WP-508. Unlimited rounds of tool calls in a chat by default

The user chose **Unlimited** on 2026-12-31. This replaces the default of 20 from [WP-327](step-14.md#wp-327-defaults-for-larger-models) using the empty value already supported by [WP-325](step-14.md#wp-325-unlimited-turns-and-tool-calls).

- **Preferences → Tools → Run Limits.** Change the default of `CHAT_TOOL_ROUNDS` in `settings_policy.py` to `None`. With no override, the field is empty, the row says **Unlimited** and the tooltip gives the same default. **Reset to Default** removes the override. Keep the choice of a whole number from 1 to 50.
- **Existing installations.** A chat that inherited 20 inherits **Unlimited** on its next run. A saved value, including an explicit 20 or an explicit empty value, stays at its own layer. Keep global, profile and session overrides, settings imports and the settings recorded for runs already under way. No migration or new preference is needed.
- **A damaged value.** Handle this key when `SettingsDatabase._below_session` reads global and profile rows. Once an invalid row has been skipped, the chat cannot tell it from an absent row. With no override use **Unlimited**. An explicit `None` is also valid. For a damaged row use 20, retaining a stricter limit inherited from below. Continue to honour valid overrides above it. Leave the stored row and the rules for other settings alone.
- **Check the run record too.** In `chat_run._round_limit`, accept only `None` or an integer from 1 to 50. A missing key uses the profile default. A present invalid value, including a boolean or an integer above 50, falls back to 20. Keep rejecting invalid input on writes and imports.
- **Scope.** Use the same default for chats in the window and the terminal, as the setting has no separate profile defaults today. Keep the existing rules for counting rounds, approvals, **Maximum tool calls**, **Cost budget**, **Stop**, hosted searches and agents. Preserve the warning rule in `unstopped` for an explicitly emptied field with no budget. An inherited default shows no warning.
- **Pages.** Update [Tool calling](../../../documentation/tool-calling.md#rounds-of-tureens-tools-in-a-chat) and [Data and upgrades](../../../documentation/data-and-upgrades.md#database-upgrades). Explain how to restore a limit of 20 and when a turn can keep spending. Use the stop message for 20 as an example of a limit the person set.
- **Tests** cover fresh and reopened stores, no value, explicit 20, explicit empty, reset, the tooltip and warning. Write `0`, `51`, `true` and `"bad"` directly into global and profile rows in a temporary database. Reopen it and check `resolve`, `resolve_all` and the limit recorded for a scripted chat. Include a damaged profile row over a global 10 and a damaged run record. Update `test_settings_store`, `test_unlimited`, `test_preferences` and `test_step11_documentation`.
- **Done when** a default chat with one call per reply completes 25 rounds and gives its answer. With an explicit 20 or a damaged row alone it stops before the 21st call runs. A stricter inherited 10 survives a damaged profile row. **Reset to Default** with no other override restores **Unlimited**. A separate call limit still takes effect.
- **Triggers** are `setting` and `page`, plus `string` if any displayed wording changes.

### WP-509. The right name in each history menu

The user found **Rename Chat** and **Pin Chat** under **Saved Agent Runs**. The same menu serves all six kinds of saved session. These are the English labels for both the three-dot menu and the context menu.

| Session kind | When unpinned | When pinned | Rename | Delete |
| --- | --- | --- | --- | --- |
| `chat` | Pin Chat | Unpin Chat | Rename Chat | Delete Chat |
| `agent` | Pin Agent | Unpin Agent | Rename Agent | Delete Agent |
| `decision` | Pin Decision | Unpin Decision | Rename Decision | Delete Decision |
| `image` | Pin Image | Unpin Image | Rename Image | Delete Image |
| `comparison` | Pin Comparison | Unpin Comparison | Rename Comparison | Delete Comparison |
| `conversation` | Pin Conversation | Unpin Conversation | Rename Conversation | Delete Conversation |

- **Use the saved session's kind.** Keep `row['kind']` on the sidebar item in `HistorySidebar._upsert` before building its menu. Chats, comparisons and conversations share one sidebar. **Pinned**, project groups and search results can each contain several kinds. Use the item's kind and pin state whenever `_fill_history_menu` builds either menu.
- **Keep the wording consistent.** Give the actions button the corresponding tooltip, such as **Comparison actions**. Match the heading and prompt of the rename dialog and the deletion question to the selection. For an agent, make clear in the dialog that the action affects the saved run. Keep the shared `delete_question` helper's existing behaviour for the Activity window.
- **Keep the actions.** Preserve menu order, `win.history_*` action names and session ID targets. **Move to Project…**, **Export Markdown** and **Export JSON** stay as they are. Drafts, saved agent definitions and recipes have separate menus and keep them.
- **Translations.** Give translators complete phrases for each action and kind so that word order and inflection can vary. Update the catalogues.
- **Tests** in `tests/test_history_sidebar.py` check every row of the table in both menus, before and after pinning. Correct the existing pinned comparison test that expects **Unpin Chat**. Open a comparison and then a conversation from the same group, check the labels and action targets after a search or reload, and check the dialogs with **Cancel**. Verify that renaming a saved run leaves its agent definition alone.
- **Done when** both menus under **Saved Agent Runs** say **Pin Agent** and **Rename Agent**, pinning changes the first to **Unpin Agent**, and all six kinds keep their own labels and targets wherever they appear.
- **Triggers** are `string` and `page`. Check [History and the sidebar](../../../documentation/chats.md#history-and-the-sidebar) against the new labels.

<a id="wp-510-the-current-date-in-chats-and-agents"></a>

### WP-510. Date, time and working environment in chats and agents

- **Read first** [what other agents supply](#what-other-agents-supply), [WP-444](step-23.md#wp-444-what-instructions-are-sent) and [WP-456](step-24.md#wp-456-tools-that-are-switched-off).

| Information | Who receives it | How Tureen supplies it |
| --- | --- | --- |
| Local date and weekday | Every chat and agent, even offline with tools off | One line in the system instructions, for example `Today is Thursday, 2026-12-31 (local date).` |
| Time zone | Chats and agents when **Share Time Zone** is on | Add an IANA name such as `America/Denver` and the current UTC offset. Use the offset alone if the name is unavailable. |
| Current time | Chats and agents with **Current Time** enabled | A read-only `current_time` tool returns the date and time at the instant of the call. |
| Operating system and shell | Agents with computer tools | Name the OS where the tools run and the shell that executes commands, such as Linux and `/bin/sh`. Say when commands are unavailable. |
| Effective permissions | Each agent and sub-agent for its own tools | Extend the existing folder rules with the applicable limits on reading, writing, running commands and using the network. Identify actions that may require approval. |

- **One clock.** Use the local time zone of the computer running Tureen. Derive the date, weekday and any offset from the same instant. Refresh them for each new model request, including after a tool round, approval, restart or return to an old session. Keep them fixed for retries of that request. Check that a host reusing earlier context receives each change once.
- **Time zone choice.** Propose **Share Time Zone** in Preferences, off by default. Explain what a model host can learn from the name and offset. With sharing off, omit both from generated instructions and return explicitly labelled UTC from the clock tool. With sharing on, return local time with its offset and the available zone name. Recalculate the offset across daylight saving changes.
- **Time on demand.** Offer **Current Time** through the usual tool switches. Take no arguments, read the clock locally and return an ISO 8601 timestamp. Keep the ticking clock out of the system instructions. Count each call and keep the timestamp in its tool result. Respect disabled tools, saved selections and sub-agent restrictions. Exclude the tool from outside MCP clients and runs they start.
- **Computer work.** Use the actual runner and the tools offered to this agent. Extend `folder_rules` and `_commands` in place. Distinguish a native command, a Flatpak sandbox, host access and a run without a shell. Use the run's folder grants, planning phase and command network rules. A command's network restriction says nothing about a separate web tool. Keep per-call checks in `tools/policy.py` authoritative. Send no new paths, user names, host names or environment variables. Ordinary chats receive no machine profile.
- **Count and show it.** Use the same formatter for the chat estimate, **Count Exactly** and sending in the window and terminal. Include Quick Ask, planning, execution and sub-agents. Preserve custom instructions and `--system`. Keep generated instructions out of editable fields, conversation messages, summaries and conversation exports. Show the calendar information as its own part in **What Is Sent** and the environment with the folder rules. **Preview Next Request** reads the current values. **Last Request Sent** keeps the exact words sent. Older records remain readable.
- **Tests** control the clock and capture provider requests. Start on Thursday, 31 December locally when it is already Friday in UTC. Cross local midnight during a tool round and a daylight saving change in a separate test. Cover a retry, a resumed approval, custom instructions and a sub-agent with fewer tools. Check both time zone choices, the clock tool on and off, a read-only folder, planning, command network access and each shell mode. Repeated requests with unchanged inputs have identical system instructions.
- **Done when** a chat and an agent each receive `Thursday, 2026-12-31` once, then `Friday, 2027-01-01` once after local midnight. The earlier agent request still shows Thursday. Two calls a minute apart at noon give different readings with identical instructions. Each agent's stated permissions match the decisions for scripted commands and file changes, including refusals and approvals.
- **Triggers** include `module`, `setting`, `tool`, `string`, `page` and `call`. Update [Chat Settings](../../../documentation/chats.md#chat-settings), [Tools](../../../documentation/agents.md#tools), [What is sent](../../../documentation/agents.md#what-is-sent) and [Commands](../../../documentation/os-agent.md#commands).

### WP-511. Message queuing in chats and agents

**The user decided** on 2026-12-31 to make **Queue** the default in both busy composers, keep **Steer** for agents, accept text and the attachments each composer normally supports, and keep the model, tools and other choices made for each message when queued. After **Stop**, failure or restart, keep pending messages and wait for **Resume Queue**.

**Decided the same day, after a review:**

- **After Stop, a correction goes first.** While the queue is held and no run is under way, **Send** or **Run** sends what is in the composer at once and the queue stays held. **Queue** is the second action.
- **The stricter value applies** where a guardrail or a limit has changed since the message was queued.
- **Once a session's project task is done,** its later messages work on the plan and hold no task.

**Recommended behaviour.** One queue per session, in the order shown. Each message starts a separate chat turn or agent run. The second follow-up can use the first follow-up's answer. A person can leave the tab open and work elsewhere. Switching tabs lets the queue continue. Closing the tab holds it.

| While the session is… | What the person can do | What advances the queue |
| --- | --- | --- |
| Idle with an empty queue | **Send** or **Run** as today | The message starts normally |
| Working | Enter or **Queue** adds a follow-up. **Stop** stays available. An agent also has **Steer** in its own field | A normal finish starts the first pending message, unless the queue is held |
| Paused or waiting for a question, plan, tool result or approval | Queue more work or answer on the existing card | The current run must continue and finish. A queued message can never answer a question or grant permission |
| Held with no run under way, after **Stop**, a failure, a limit, a refusal, a crash or a restart, or as the tab is opened | **Send** or **Run** sends the composer's message at once. **Queue** adds it at the end. Inspect, edit, move or remove pending messages | Only **Resume Queue**. Show why the queue is held. A message sent meanwhile does not release it, however its run ends |
| Checking a change of host, a missing attachment or an uncertain send | Resolve the problem or remove an unsent item | Keep later items in order. Check whether a run started before offering a retry |

**Build it in three parts,** as [WP-465](step-25.md#wp-465-the-store) was. The application works after each.

| Part | What it holds |
| --- | --- |
| WP-511a | Queue storage, saved choices, attachments, engine calls and notices. The engine coordinates edits, holds, Autocompact and acceptance of the next message. Nothing shows in the window yet |
| WP-511b | The chat's composer and its list of pending messages, Autocompact, the words for a run that has not begun, the sidebar and the question on quitting |
| WP-511c | The agent's composer with **Queue** beside **Steer**, models from roles, guardrails, project tasks and waiting comments |

- **Read first** [how other agents handle follow-ups](#how-other-agents-handle-follow-ups), [what the source has today](#what-the-source-has-today), [WP-101](step-4.md#wp-101-stuck-loops-steering-and-pause), [WP-465](step-25.md#wp-465-the-store), [Drafts](../../../documentation/chats.md#drafts) and [While it works](../../../documentation/agents.md#while-it-works).
- **The composer.** Start with ordinary chat and agent tabs. Show a count and ordered previews above the input, with the model and any attachments. Let the person expand, edit, remove and move pending items up or down with the keyboard or pointer. Offer **Pause Queue** to hold the next item while the current run finishes. **Resume Queue** pressed while a run works takes effect at that run's normal finish. Keep Shift+Enter for a newline. Never let Enter in the composer press **Stop**. Label the action that Enter will take. Keep the agent's existing text-only steering field, labelled **Steer**, for the active orchestrator. With messages pending and no cost budget, say so beside the count, also where the limits are unlimited by default.
- **Capture the message.** Save the text and the composer's choices together. Wait for pending imports. Keep chat attachments as stored artifacts even if the original file changes or disappears. Preserve the agent composer's insertion of server references into the task text. Move waiting comments on a plan or changes into the item when the queue accepts it. Clear only the draft revision it took.
- **Represent defaults in the queue.** Give the queue its own record of each choice, including Standard speed, Automatic detail, model-default thinking, no folder and the actual model a role supplied. Distinguish inherited instructions from deliberately empty ones and keep the effective text at that moment. At dispatch, fill from this record before translating to the ordinary request format. Standard omits `speed` and Automatic omits `verbosity`. Prevent `AgentKind.fill` from filling those omissions from later session choices. Leave the session's settings intact.

| What a queued message has | At its start |
| --- | --- |
| Text, attachments, model, thinking, speed, detail, tools, instructions, folders, skills, memory, sub-agents' recipes, web search and response format | As they were when queued, subject to the checks below |
| Project ID, plan ID, purpose, task number and revision, including an absent project, plan or task | Compare with the session and task before Autocompact and again in the transaction that starts the message. Hold on a mismatch, except for the completed task rule below |
| Asking rows, **Plan first**, limits and budgets | The stricter of the value then and the value now. The settings' descriptors already say which that is (`tighter`). Where one says nothing, the value now |
| Folder grants, allowed models, network rules, and tools or servers switched off in Preferences | As they are now. If the message needs what is no longer allowed, hold it and say what is missing |

- **Keep its attachments.** An artifact held only by a queued message counts as held wherever a draft's does: in `sweep`, `remove_untaken`, `held_by_session`, `_named_artifacts` and the deletion of a draft. Otherwise a queue held for more than a day loses its files at the next start of the background service. Removing an item or deleting the session releases only attachments no longer in use.
- **Use current history.** At the front of the queue, build the request from the saved choices and the session's history as it stands after the preceding answer. Run the usual checks for context size, compaction, host changes, tool availability, folder grants, approvals and budgets. If a choice can no longer be honoured, hold the item and explain why. Never silently substitute a model or widen access. Keep pending text out of the active prompt, summaries, exports and token counts.
- **One queue across windows.** The engine owns each session's ordered items, queue revision, hold reason and any edit in progress. Beginning an edit reserves the item for that connection. Check revisions on every change, notify all views and refresh stale views before retrying. A second window cannot start, replace, remove or move an item being edited, or move another ahead of it. If the editor disconnects, release the reservation, retain the last saved version and hold the queue.
- **Who may advance it.** The engine accepts a request to advance only from a tab that saw the preceding run finish on its current connection or where the person pressed **Resume Queue**. Check the engine's holds even then. Save the reason for a hold, never permission to run unattended. Opening a tab with pending work or reconnecting holds the queue for all windows until **Resume Queue**.
- **Check before accepting.** A refusal during validation, such as a model removed from the allowed list, holds the queue and leaves the first message editable with its ID, comments and attachments. Return the reason without writing a `REJECTED` run, consuming the message ID or taking any files. Keep the ordinary unqueued send path unchanged. After correction, **Resume Queue** retries the pending item.
- **Store and start once.** In one transaction check the session and project work, expected preceding run, queue revision, holds, edit status and first item's ID and revision. On acceptance remove the item, transfer its attachments and record which run took its message ID. On failure roll back all three. A stale request from another window or a repeated completion event cannot start a second run. If the reply is lost, look up the ID in that record before retrying. `find_sent` reads only the session's newest run. Once accepted the run owns the message, even if it later fails. Never replay it automatically.
- **Hold the queue.** Advance automatically only after a full answer. Give the engine and both views one rule for the ending, shared with `run_words.state_words`. An unanswered question, limit, stuck loop, full context or reply cut off at its length limit can all end as `COMPLETED`. Hold after each and after any other incomplete ending. **Stop** records the hold before cancelling. Tab close, window or daemon restart also hold pending work. A correction sent while held leaves that hold in place. If another client changes the history or **Edit** or **Run Again** replaces turns, show the new context before resuming.
- **When two things cross.**
  - **The run ends as a message is being queued:** start the message at once after a normal finish with nothing before it and the queue not held. Otherwise it waits in its place.
  - **The run ends while the first item is being edited.** All windows wait at that item. Saving or cancelling releases only the edit reservation. An independent **Pause Queue** or **Stop** still holds. Preserve any newer draft.
  - **A new chat's first message is not accepted yet,** as while a question about its host is open: **Queue** is off until the session is there.
- **Autocompact.** Before starting a compact for the first item, the engine checks the same holds, edit status and revisions as for sending. Associate one compact run with that item and revision so two windows cannot each start one. The item stays pending. After the compact, check the queue again, including any pause, edit or reorder during the compact. A stale completion cannot send the old text or a different item. Ignore compacts when identifying the preceding message. On compact failure the message may still go ahead after these checks, as today. Stopping the compact holds the queue. **Compact…** chosen while held releases nothing.
- **Keep the intended work.** If the session moves project, switches plans, changes purpose or selects a different task, show the saved and current work and hold for review. Never silently redirect a queued message. Keep the task revision, text and section the person saw so a reworded task can be reviewed under [WP-465](step-25.md#wp-465-the-store). Hold if the task is removed or another run holds it. Require an explicit choice to update the item or restore its original context before resuming.
- **A completed task.** The one automatic transition is from doing a task to working on its original plan. The session must already have begun work on that same task and the task must now be done, whoever marked it. Apply this to typed and queued follow-ups. Tell the agent the task is done. Store the run with purpose `plan` and no task, bypassing `hold_again` for this transition so it takes no other task in progress. Preserve the refusal if the task was done before work began. A review stays a review.
- **Words.** Keep **Queue** for messages. A run that waits for one of the four places says **Not started yet: 2 runs begin before this one**, and **Not started yet** in the sidebars, the header's list and a project's page. Knowledge jobs keep their own **Queued**.
- **Outside the tab.** A session's row says how many messages it holds, also with its tab closed. The question on quitting says how many queued messages will not be sent, also where the current run is left to finish in the background.
- **Tests** use a scripted model held at a tool call. Queue B and C while A works, steer A in the agent case, and check the requests and saved history. In a separate test change the selected model and tools after queuing B, edit C, reorder the items, remove one and type a new draft. Check the queue in a narrow window and with the keyboard.
  - Queue B at Standard speed, Automatic detail and the role's model. Choose Fast, High detail and another model for C. Inspect both provider requests and check inherited and explicitly empty instructions separately.
  - Tighten and loosen an asking row and a budget after queuing. Withdraw a folder grant and change a host. Check that a pending message cannot answer an approval.
  - Remove the attachment's source file, keep the message pending for more than 24 hours over a restart and verify the stored bytes. Delete the session and check that shared files survive.
  - Exercise every ending, including a limit, full context and a cut-off reply. Repeat each crossing above with A ending well and badly.
  - Open two windows on the same session before queuing B. Begin editing B in one as A finishes in the other. Try a stale start, save or cancel the edit, then repeat with a lost connection. Test **Pause Queue** during the edit, a window killed with B pending and one window closed while the other stays open.
  - Have both windows request Autocompact for B. Expect one compact. Let it succeed, fail or be stopped. Repeat with B edited, moved or paused while it works. No stale completion may send a message.
  - Disallow B's model before dispatch. Verify that validation leaves no run or consumed ID, and B retains its attachment. Fix B, resume, lose the acknowledgement and check that B starts once.
  - Send a correction while C is held. Check that C stays held whether the correction succeeds or fails.
  - Move the session to a different project, switch plans, change task or purpose, and reword the task between queueing and dispatch in separate trials. Include a change while Autocompact runs.
  - Complete the task with B pending, once by the agent and once by the person. Leave another task in progress and check that B takes neither task. Repeat with the original task done before work began and with a review.
- **Done when** A finishes uninterrupted, B sees A's answer and C sees B's, each in a separate run with its own saved choices. Only the deliberate steering message reaches the active agent. Repeat the trial and stop B. A correction typed then runs at once while C stays held. After reopening Tureen, C remains visible with its attachment and makes no request until **Resume Queue**, then runs once.
- **Triggers** include `module`, `table`, `call`, `string` and `page`. Cover migration from a store with drafts and no queue. Update [Chats](../../../documentation/chats.md#the-composer), [Agents](../../../documentation/agents.md#while-it-works), [Projects](../../../documentation/projects.md) and the [engine protocol](../engine-protocol.md). The three pages also say **Queued** for a run that waits.

### WP-507. The pages and the last checks

- Read [Chats](../../../documentation/chats.md), [Tool calling](../../../documentation/tool-calling.md), [MCP client](../../../documentation/mcp-client.md) and [Command line](../../../documentation/command-line.md) together. Show a short result, a shortened one and how to recover one page. Name the supported Unicode expressions and the reason a tool can still be left out.
- Run the three turns as one scripted test. Capture the requests at the provider boundary. Compare each with the same fixture before the change. Record bytes, estimates, calls and which evidence the scripted model received. Keep any real host's cache and timing figures separate.
- Repeat with the second and third messages queued during the first turn. Compare the answers and the history each request receives with the same messages sent one at a time.
- Make the [architecture report](step-29.md#the-architecture-report) against the last commit before this step, since step 29 is built first. A new dependency between areas, a new circle or a class that gathered more to decide goes to the user in `open-points.md`.
- **Done when** [the checks below](#what-must-hold) pass, the pages agree with the implementation and CI is green on both architectures.
- **Triggers** include `page` and any others the changes require.

## What must hold

| Scenario | What proves it | Package |
| --- | --- | --- |
| One answer takes several rounds | One allowance survives a grouped approval and the next two calls | WP-504 |
| A text and a distinct value arrive together | Both can be recovered. The result names the right handle for each | WP-504 |
| The next message asks only for formatting | The request has the previous answer, with links, and no full paper | WP-505 |
| A later question needs the end of one paper | A local page supplies the missing fact. No other server is called to retrieve it | WP-505 |
| A server returns or changes its list | Four compatible tools return. No write tool becomes selectable in a chat | WP-506 |
| A title passes one of two checks | The other check still refuses it before dispatch | WP-506 |
| Two installations upgrade, one with 20 saved and one with no value | Only the one that inherited 20 changes to **Unlimited** | WP-508 |
| A comparison and a conversation are pinned beside a chat | Each menu offers to unpin, rename and delete the correct kind and targets that session | WP-509 |
| A chat or agent continues past local midnight | The date and weekday change together. Earlier messages and recorded instructions keep their original text | WP-510 |
| The model asks for the time twice | The tool reads the clock twice. With sharing off both results use UTC and the generated instructions omit the local zone and offset | WP-510 |
| A sub-agent has fewer permissions than its parent | Its OS, shell and access information agree with its own tools and grants. The executor still enforces each restriction | WP-510 |
| Two messages are queued during a tool call | Each starts once in order with its own model, tools and attachments. Only **Steer** changes the active agent's input | WP-511 |
| A run is stopped, fails or reaches a limit | Later messages survive restart and wait for **Resume Queue**. A correction can run immediately. Held items make no calls and incur no charges | WP-511 |
| A window loses the reply to a send | Reconnecting finds the accepted run by message ID or retains the unsent item. The draft and attachments survive | WP-511 |
| Many rounds follow after the allowance is full | Rounds that fit in the freed half change no earlier excerpt | WP-504 |
| Several reads each fill a page | All recoverable page text and required notices together fit in the second allowance when the notices fit. Each offset resumes at the first omitted character | WP-504 |
| A saved round limit is damaged | Reopening the database and starting a chat gives 20 or a stricter inherited limit. An explicit empty value still gives **Unlimited** | WP-508 |
| C changes speed and detail after B was queued | B uses its original model and omits `speed` and `verbosity` for Standard and Automatic. C requests Fast and High | WP-511 |
| Validation refuses B before acceptance | No run takes B's ID or files. B remains editable ahead of C and starts once after correction and **Resume Queue** | WP-511 |
| Two windows see A finish while B is being edited | Neither starts B or C. After editing, at most one Autocompact runs for B's revision and a stale completion sends nothing | WP-511 |
| The session changes project, plan, purpose or task before dispatch | The queue holds for review even if the change happened during Autocompact. No message goes to the new work without an explicit choice | WP-511 |
| Asking is tightened or loosened after a message was queued | The stricter of the two holds for its run | WP-511 |
| A queue is held for two days over a restart | Its attachments are there and go with their message | WP-511 |
| An agent finishes its project task with a message queued | After a normal finish the message works on the original plan and holds no task, even if the session has another in progress | WP-511 |
| A window crashes with messages pending | The queue is held when the tab is opened again. Nothing was sent meanwhile | WP-511 |
| The same chat is opened after a restart | The same results are shortened, their handles work and the original history is readable | WP-507 |

## Stop and look

On the native build, after WP-504, WP-505, WP-506, WP-508, WP-509, WP-510 and WP-511, using a test server for any call that could write.

1. Open the server's tools. Can you tell which definitions were accepted, which a chat may choose and why any tool was left out?
2. Ask for ten papers, then ask for headings. Compare the context estimate, actual input, cached input and elapsed time with [the first trial](#what-was-found). Can you see which passages were sent?
3. Ask about a detail late in one paper, first with **Read Stored Result** off and then with it on. Is it clear how to get the missing passage? Does the answer use it?
4. Reopen the chat and inspect a shortened result. Can you still read the full text and tell what the model saw?
5. In a fresh test profile, open **Preferences → Tools → Run Limits**. Does **Rounds of tool calls in a chat** say **Unlimited**? Set it to 20, reopen Preferences and press **Reset to Default**. Does **Unlimited** return?
6. Open the three-dot menu for a saved agent run, pin it and right-click it under **Pinned**. Do the actions say **Agent** throughout? Try a decision, an image, a comparison, a conversation and an ordinary chat, including a row found by search.
7. With tools off, ask a chat and an agent “What date was last Friday?” Does each request give today's local date and weekday once? Does the agent's **What Is Sent** agree with the request?
8. Enable **Current Time**. Ask for the time with **Share Time Zone** off, then on. Does the tool return UTC first and local time with its offset second? Can you see what the host learned in each case?
9. Compare an agent planning in a read-only folder with one allowed to run commands. Does **What Is Sent** describe the OS, shell, folder access, command network access and approvals correctly? Check that an ordinary chat receives none of those details.
10. While the chat fetches papers, queue the two follow-ups from the trial. Edit one and move it down and back up. Can you see what will run next? Try an agent and send a correction with **Steer** while its next task stays queued.
11. Stop the second run, type a correction and press **Send** or **Run**. Does it run at once while the last message stays held? Reopen Tureen. Is that message still there with its attachments and choices? Does it wait for **Resume Queue** and then run exactly once?
12. Quit while a run works and a message is queued, and let the run finish. Did the question say that the message will not be sent? Does the session's row show it afterwards?
13. Start an agent on a project task and queue “Then update the changelog”. Does the second run begin by itself once the task is done, and can you tell that it holds no task?
14. Open the same session in two windows. Queue a follow-up, begin editing it and let the first run finish. Do both windows wait? Press **Pause Queue** in one and finish editing in the other. Does the message wait for **Resume Queue** and then start only once?
15. Queue a message with an attachment and make its selected model unavailable. Can you correct the model without losing the text or attachment? In a separate trial, move the session to a different project. Does Tureen show the change and wait for review?

## Left out

Approval subjects for arrays of names, turning hosted web searches off, and making a model preserve hyperlinks when it reformats an answer are separate matters. The packages here leave the choice of servers and tools with the person.

## Risks

- A chat with unlimited rounds and calls can keep spending until the model answers, a cost budget takes effect or the person presses **Stop**. A host that gives no price cannot be held to that budget. The agent's run time limit does not apply to a chat.
- Shortening history can break an otherwise useful cache hit. The reformatting run read 98.8% of its input from cache. Compare uncached work and extra reads as well as total input.
- The first page can omit the evidence needed for a good answer. The late passage in the third turn is as important as the size target.
- A second pattern engine may accept syntax a host refuses or interpret a familiar expression differently. Keep the original definition and report which check failed.
- Restoring a tool that was previously unavailable can change an agent's list enough to cross the discovery threshold. Check the direct and searched forms with the same approval policy.
- A ticking clock can spoil cache hits. Keep the calendar line stable until the date or shared zone information changes. Measure the first request after midnight.
- A time zone name may reveal a location. Switching off sharing stops new disclosures from the clock. Earlier tool results can still be part of the conversation history.
- Several queued runs can spend several runs' worth of tokens. Show the pending count and model before starting each. Keep **Pause Queue** and **Stop** within reach even when the list is long.

## Related

[Development plan](README.md), [step 12](step-12.md) on results and handles, [step 15](step-15.md) on compacting and trimming, [step 21](step-21.md) on the prompt cache and [step 24](step-24.md) on outside tools.
