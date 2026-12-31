# Step 27. MCP results in chats and Unicode in tool schemas

Begun as a plan on 2026-12-31. This page divides step 27 of the [development plan](README.md) into WP-504 to WP-507. **Planning is open. Nothing is built.** [Step 26](step-26.md) ends at WP-499. By the user's request the first number here is five higher, leaving WP-500 to WP-503 free. The next number is WP-508.

Both problems came to light while testing [step 24](step-24.md) with alphaXiv on the native Meson installation.

| Part | What it holds |
| --- | --- |
| [What the user asked for](#what-the-user-asked-for) | The two changes |
| [What was found](#what-was-found) | Three runs, a replay and four tools left out |
| [What the source has today](#what-the-source-has-today) | Where results are sized, sent again and validated |
| [How it is built](#how-it-is-built) | Proposed limits, recovery and choices still open |
| [The packages](#the-packages) | WP-504 to WP-507 in build order |
| [What must hold](#what-must-hold) | Checks across packages |
| [Stop and look](#stop-and-look) | What to try on the native build |
| [Left out](#left-out) | Other findings from the runs |
| [Risks](#risks) | What to measure before choosing defaults |

## What the user asked for

- “Control cumulative MCP result size and repeated transmission of large chat results.”
- “Support Unicode property expressions in MCP input schemas.”

The user chose these two items and the starting number. The division into packages, limits and defaults below are proposals.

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
| Recoverable tool results from all earlier turns together | `min(B, 16 KiB)` | 16 KiB |

These are bounds on the result text that Tureen can safely shorten. Count the UTF-8 bytes of the final text, including the notices. A model's actual token count, a server's network reply and the size of its stored artifact are separate measurements.

1. Keep each call paired with its result. Set aside the space needed for each handle, the notice of what was cut, and facts such as what was put into a call. Keep a small result whole. Divide the remaining space equally among longer ones, giving unused room back to the others. Break ties in the order the model made the calls.
2. Keep complete characters. Name the point to read on from in characters. A cut through JSON must be labelled as an excerpt. Where the text and structured value differ, each omitted part must have its own way back.
3. Keep errors, refusals, required notices and anything that cannot be recovered. Charge their bytes first. If these alone exceed the allowance, give no further excerpts and record the excess and its reason. A result body must never disappear without an explanation.
4. Keep the original messages, artifacts and call IDs. Shorten only what the model is sent. Record which calls were shortened and how much was sent. A person can still inspect the original result and the full stored text.

**Reading further.** If **Read Stored Result** is on, give the handle and a usable offset or path. A page expressly requested with `read_result` gets its ordinary per-call allowance in that turn, so that the model can progress. In a later turn it can be shortened again where its source and range are known. Never repeat an outside call just to recover stored text.

**When it is off**, the proposal is to keep the limits, tell the model that it has only an excerpt and tell the person how to enable **Read Stored Result** under **Tools** for the next turn. Never switch a tool on by changing the history. Avoid suggesting that the model pass a handle to an outside tool to read it. That could send its entire contents elsewhere.

### Choices still open

| Choice | Starting proposal | What would change it |
| --- | --- | --- |
| How much to give the current turn and how much to send again | Try the two amounts above with existing settings first | A scripted answer loses its evidence, or reading on costs more than it saves |
| Shorten when **Read Stored Result** is off | Give excerpts and a visible explanation, as above | If the user prefers full access in that turn, keep today's behaviour until the tool is selected |
| When to change a cached prefix | Keep earlier excerpts stable while new results fit. Redistribute only when the combined results exceed their allowance | Compare total input, uncached input, cache writes, extra calls and time on the same task |
| Which runs | Start with chats in the window and terminal. Keep the sizing rule independent of the window | Extending the rule to agents needs a separate check alongside WP-341 and sub-agent ownership |

### Unicode in an outside tool's input

Use one local interpretation for checking the schema and for checking arguments. The installed `jsonschema` uses Python's `re` both to check the syntax and to search the value. Passing the first check alone leaves the second broken.

The proposal is to use the packaged `regex` library for patterns with Unicode property escapes, with a bounded match time. Retain the ordinary validator for other expressions. Keep this choice local to MCP input schemas. Check both `pattern` and the keys of `patternProperties`, including how the draft decides which other properties remain to be checked. Keep the server's original schema for display, acceptance, fingerprints and transmission.

## The packages

| Package | What | Size |
| --- | --- | --- |
| [WP-504](#wp-504-one-allowance-for-the-results-of-a-turn) | One allowance for all MCP results in a chat turn | L |
| [WP-505](#wp-505-what-a-chat-sends-again) | Shorter history, reading further and showing what was sent | L |
| [WP-506](#wp-506-unicode-properties-in-mcp-input-schemas) | Register and call tools whose input checks use Unicode properties | L |
| | **[Stop and look](#stop-and-look)** | |
| [WP-507](#wp-507-the-pages-and-the-last-checks) | The user's pages, the three turns again and the last checks | S |

WP-505 uses WP-504's measurement and recovery rules. WP-506 stands alone and may be built first. WP-507 needs all three.

**In every package** follow [How the tests are run](README.md#how-the-tests-are-run-since-2026-12-24). Use a scripted MCP server, a scripted model, invented texts and a temporary store. No test needs alphaXiv, the user's history or a paid request. Update any page the package makes inaccurate and translate new strings shown to the person.

### WP-504. One allowance for the results of a turn

- **Read first** [one turn and earlier turns](#one-turn-and-earlier-turns), [WP-278](step-12.md#wp-278-the-limit-follows-the-model) and [WP-452](step-24.md#wp-452-an-outside-result-given-once).
- **Where to count.** Size the assembled results before asking the model again, after parallel calls have settled. Use the recorded outside tool and call ID, including a call made through `call_tool`. Exclude hosted searches, their permits and the model's own text.
- **Keep the way back.** Record enough information when making a result to distinguish its stored text, structured value and notices. Where a value would otherwise exist only in the message, store it before shortening it. Keep the single copy for equal text and structured data. Never infer a handle from words supplied by the server.
- **Stay within the turn.** Carry the budget over an approval and a daemon restart. A later round shares it with earlier ones. Keep the same selection on retry with the same inputs. No result changes because one server answered sooner.
- **Tests** cover one call, many small calls, one long beside several short, eight then two, two servers, a held tool, mixed text and JSON, a wrapped duplicate, multibyte cuts, a missing artifact, refusals and a stop during approval. Exercise small, unknown and large contexts and a lower user ceiling.
- **Done when** ten recoverable results of about 39 KiB each fit together in 128 KiB on the last request of the trial, including their notices. Every paper is represented and each full text can be read back exactly. The same test with the calls finishing in reverse order gives the same shares.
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

### WP-507. The pages and the last checks

- Read [Chats](../../../documentation/chats.md), [Tool calling](../../../documentation/tool-calling.md), [MCP client](../../../documentation/mcp-client.md) and [Command line](../../../documentation/command-line.md) together. Show a short result, a shortened one and how to recover one page. Name the supported Unicode expressions and the reason a tool can still be left out.
- Run the three turns as one scripted test. Capture the requests at the provider boundary. Compare each with the same fixture before the change. Record bytes, estimates, calls and which evidence the scripted model received. Keep any real host's cache and timing figures separate.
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
| The same chat is opened after a restart | The same results are shortened, their handles work and the original history is readable | WP-507 |

## Stop and look

On the native build, after WP-506, using a test server for any call that could write.

1. Open the server's tools. Can you tell which definitions were accepted, which a chat may choose and why any tool was left out?
2. Ask for ten papers, then ask for headings. Compare the context estimate, actual input, cached input and elapsed time with [the first trial](#what-was-found). Can you see which passages were sent?
3. Ask about a detail late in one paper, first with **Read Stored Result** off and then with it on. Is it clear how to get the missing passage? Does the answer use it?
4. Reopen the chat and inspect a shortened result. Can you still read the full text and tell what the model saw?

## Left out

Approval subjects for arrays of names, turning hosted web searches off, and making a model preserve hyperlinks when it reformats an answer are separate matters. The packages here leave the choice of servers and tools with the person.

## Risks

- Shortening history can break an otherwise useful cache hit. The reformatting run read 98.8% of its input from cache. Compare uncached work and extra reads as well as total input.
- The first page can omit the evidence needed for a good answer. The late passage in the third turn is as important as the size target.
- A second pattern engine may accept syntax a host refuses or interpret a familiar expression differently. Keep the original definition and report which check failed.
- Restoring a tool that was previously unavailable can change an agent's list enough to cross the discovery threshold. Check the direct and searched forms with the same approval policy.

## Related

[Development plan](README.md), [step 12](step-12.md) on results and handles, [step 15](step-15.md) on compacting and trimming, [step 21](step-21.md) on the prompt cache and [step 24](step-24.md) on outside tools.
