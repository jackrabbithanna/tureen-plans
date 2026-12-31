# Step 24: outside tools, mended after Notion

Begun as a plan on 2026-12-29. This page cuts step 24 of the [development plan](README.md) into packages, WP-450 to WP-463. **In building since 2026-12-31** on branch `step-24`, after [step 23](step-23.md) was merged; each built package has "As built" under its section. The numbers begin at WP-450 by the user's word, so that WP-445 to WP-449 are free for what step 23 may still need. The next number after this step is WP-464.

It follows from the first real work with a hosted MCP server: two agent runs in one session on 2026-12-29, in which an agent copied the skill `tureen-tools` into Notion.

| Part | What it holds |
| --- | --- |
| [What the user asked for](#what-the-user-asked-for) | The step, in a few lines |
| [What was found](#what-was-found) | The runs with Notion and with DuckDuckGo, and each fault with its package |
| [Decided on 2026-12-29](#decided-on-2026-12-29) | What the user decided |
| [What the source has today](#what-the-source-has-today) | What the packages build on |
| [The packages](#the-packages) | WP-450 to WP-463, in build order |
| [Stop and look](#stop-and-look) | What the user tries |
| [Left out](#left-out) | What was seen and gets no package |
| [Risks](#risks) | What may go wrong |

## What the user asked for

- **A review of the two runs:** "analyze the behavior of Tureen".
- **This page:** "a packages planning document for fixes for all the found issues".
- **A shorter Tools panel,** added the same day: "MCP Servers provide lots of tools so the list can get quite long. Can we have a collapsible fieldset that is collapsed at first, for each MCP server's tools?" This is [WP-458](#wp-458-a-servers-tools-folded).
- **What two runs with a local server showed,** the same day, DuckDuckGo's over stdio: "yes, add them all to step-24". These are [WP-460](#wp-460-a-sandbox-that-shows-what-a-server-needs), [WP-461](#wp-461-questions-that-say-what-they-ask), and more in WP-452 and WP-456.
- **Signing in as a server is added,** the same day: "That step is not clear, to save and reopen the MCP server's settings, to see the Sign In button." This is [WP-459](#wp-459-connect-one-way-to-add-a-server). Its design is the lead's, [decided](#decided-on-2026-12-29) by the user (point 5).
- **Explain why a server can be chosen in Agents but appears greyed out in a chat.** The user asked for a recommendation on 2026-12-30 after trying `ddg` and Notion. [WP-462](#wp-462-which-tools-a-chat-can-use) is a proposal.
- **Use DuckDuckGo in chats.** The user suggested a manual read-only switch on 2026-12-30. [WP-463](#wp-463-trust-a-tool-as-read-only-in-chats) proposes how to give that choice for each tool.

## What was found

Session `e13ccbfe-59d6-4142-9e81-468d4343f8f3`, `gpt-6.2-sol` on OpenAI with an API key, native build.

| | Run 1 | Run 2 |
| --- | --- | --- |
| Notion tools switched on | 4 | 66 |
| Time | 30 s | 240 s, about 83 s of it waiting for answers |
| Approvals | 1 | 9 |
| Input tokens | 146,532 | 1,155,583: 928,616 from the cache, 226,875 written to it |
| Ended | Said it could not, and why | Saved the skill and fetched it back |

| # | Fault | Measured | Package |
| --- | --- | --- | --- |
| 1 | **A literal `{{text#1}}` cannot be sent to an outside tool.** The skill's text explains handles, so it is full of them. Tureen read them as handles. | `notion-create-pages` was refused: "The path .title leads nowhere in text#1". The agent then paid for a `generate_text` call that returned `{{`, and wrote `{{text#4}}text#1}}` for each one. | [WP-450](#wp-450-braces-that-stay-as-written) |
| 2 | **A wrong handle is put in without a word.** The refusal was luck: `text#1` and `text#3` were real results of the session, and `text#3` was 7,744 characters of Notion's documentation. With no path that failed beside them, they would have gone into the user's page. | Read from the arguments and `tools/handles.py`; it did not happen | [WP-451](#wp-451-what-was-put-in-is-said) |
| 3 | **A result given as text and as structured data is read twice.** | 37,305 of the 74,833 characters of Notion's results in both runs | [WP-452](#wp-452-an-outside-result-given-once) |
| 4 | **`find_tools` does not put a tool's own name first.** | `notion-create-pages` with a limit of 1 gave `notion-create-folder`; the tool asked for was fourth. Five searches in the run. | [WP-453](#wp-453-a-tools-own-name-first) |
| 5 | **Each search loses the prompt cache,** and gives each definition twice: in its result and among the tools. | The five requests after a search had 0 tokens cached and wrote 182,255. The five results hold 75,481 characters. | [WP-454](#wp-454-found-tools-and-the-cache) |
| 6 | **A skill's text has no handle,** so an agent that passes it on types it again. | The body was typed twice, 2,329 and 2,355 output tokens. `examples.md` gained a word. | [WP-455](#wp-455-a-skills-text-under-a-handle) |
| 7 | **An agent does not know that a server has more tools, switched off.** | Run 1 said that no tool could do it. The user had to work out why. | [WP-456](#wp-456-tools-that-are-switched-off) |

**Two runs with a local server,** `duckduckgo-mcp-server` in a Python virtual environment under the home folder, on OpenRouter:

| | Papers by Michael Levin | News about Cuba |
| --- | --- | --- |
| Session | `dffcc8bf-054d-485d-8b97-0915ee7a4f23` | `2e65540d-427d-4728-b173-7e0332964f52` |
| Model | `meta/muse-glimmer-30b` | `meta/muse-glimmer-1.5` |
| The server | In a sandbox, did not start | Without a sandbox, worked |
| Time | 94 s | 35 s, about 25 s of it waiting for answers |
| Calls | 24 pages with `fetch_url`, 1 `list_models` | 3 searches, 7 pages |
| Input tokens | 607,960 | 80,671 |
| Questions | 1 | 8, in three rounds |

| # | Fault | Measured | Package |
| --- | --- | --- | --- |
| 8 | **The folder Tureen names for the sandbox is not enough.** It named the environment's `bin`; the program's code lies beside it. | In a like sandbox with `bin` alone: `ModuleNotFoundError: No module named 'duckduckgo_mcp_server'`. With the whole environment, it started. | [WP-460](#wp-460-a-sandbox-that-shows-what-a-server-needs) |
| 9 | **A sandbox switched on is not tried.** The server had started without one; that it could not start in one was found by a run. | The log and the run's first event | [WP-460](#wp-460-a-sandbox-that-shows-what-a-server-needs) |
| 10 | **An agent is not told that a server was left out.** | It reasoned "No direct web search", guessed addresses for 55 s, and its answer does not say that the search was missing | [WP-456](#wp-456-tools-that-are-switched-off) |
| 11 | **A text wrapped as `{"result": …}` is read twice too.** | 32,885 of the 65,245 characters of its results | [WP-452](#wp-452-an-outside-result-given-once) |
| 12 | **The question does not say what for.** | Seven times "Allow fetch_content of the outside server ddg to run?", with no address in the question | [WP-461](#wp-461-questions-that-say-what-they-ask) |
| 13 | **A folded server in a chat gives no reason for its grey switch.** Even with every available tool chosen, a server's count can look incomplete. | On 2026-12-30 all three tools of `ddg` were accepted and enabled. `search`, `fetch_content` and `expand_link` all omitted `readOnlyHint`. Notion marked 31 of 66 tools read-only, so its switch could be on with "31 of 66 chosen". | [WP-462](#wp-462-which-tools-a-chat-can-use) |
| 14 | **A person who knows a tool only reads has no way to say so.** | The installed DuckDuckGo server registers all three tools with `@mcp.tool()` and supplies no annotations. Even with **Allow Without Asking**, the chat refuses them. | [WP-463](#wp-463-trust-a-tool-as-read-only-in-chats) |

**What worked:** the sign-in and its connection opened again after a pause, the limit of 40 outside tools, the approvals, the plan carried from run 1 to run 2, and a refused call that the agent could recover from.

## Decided on 2026-12-29

The lead's proposals, taken by the user as they stood. Points 1 to 4: "Use your recommendations for the 4 questions". Point 5: "yes, mark Connect as decided".

| # | Question | Decided |
| --- | --- | --- |
| 1 | **How does a model write braces that stay?** | **`{{=text#1}}` becomes `{{text#1}}`.** One `=` is taken away, so `{{==text#1}}` gives `{{=text#1}}`. A backslash is the usual way, but in JSON it must be doubled, which small models get wrong. |
| 2 | **Should a write to an outside server that has a handle in it always ask,** also where **Always Allow** or **Allow for This Run** holds? | **No.** It is said on the card and in the result. Asking again would stop the ordinary use of handles. |
| 3 | **Is the agent told the names of tools that are switched off, or only how many there are?** | **Only how many, by server.** The names are the server's words, and there can be hundreds. |
| 4 | **May a found tool be called through one fixed tool** instead of joining the list, if WP-454's measurement shows that this alone keeps the cache? | **Left until the measurement is made,** and then asked of the user with its figures. It changes what a call looks like to the model. |
| 5 | **How is a server that asks for a sign-in added?** | **With one button, Connect,** which goes through to the accepted tools without leaving the page ([WP-459](#wp-459-connect-one-way-to-add-a-server)). **The server is saved as soon as a sign-in is needed,** and stays saved, signed out, if the sign-in is given up or fails. |

## What the source has today

- **Handles:** `tools/handles.py`. `IN_TEXT` matches `{{kind#n}}` with a path; `resolve_text` replaces each in every string of the arguments. Nothing escapes one. What is put in is not read again.
- **Where it is called:** `Executor._check` and `Executor._arguments`. Both leave out a tool marked `as_written`: `notify`, the diagram tool, and those for memory and collections. A recipe's filled call (`Written.filled`) is left out too.
- **Who else reads `IN_TEXT`:** `agent/recipe.py`, `agent/saving.py`, `tools/collections.py`, and `widgets/agent_view.py`, which puts the texts in when a call is opened as a tab.
- **What the model is told:** the last paragraph of `RULES` in `agent/loop.py`, and the built-in skill `tureen-tools`. Neither names a way to write the braces themselves.
- **An outside result:** `tools/mcp.py` makes the text the summary and `structuredContent` the structured value. `tools/executor.py` gives the summary with the structured value after it. The MCP specification asks servers to send both, so most servers with an output schema will do as Notion does.
- **`find_tools`:** `tools/finding.py`. BM25 over the name, title and description as one text, the names counted twice, at most 5 matches. A long description lowers the score of a match in the name.
- **Found tools:** `ToolSet.offering` takes them off the held list, so each appears at its place in the registry's order, in the middle of the tools sent.
- **The Tools panel:** `widgets/tool_switches.py`, shared by four places. In a chat's options and on the pages of MCP servers and clients, a server is an `Adw.ExpanderRow`, folded at first. The agent's tab alone draws its groups flat (`ToolGroup`, since WP-268 of [step 11](step-11.md)), so Notion's 66 tools are 66 rows, always in view.
- **A chat's counts.** `ToolSwitches._allowed` checks `outside.readOnly`. The server switch acts on just those tools, but `_count` and `OptionsPanel.tools_on` count every listed tool in their totals. Only the rows inside the group explain why some tools cannot be chosen. `engine/servers.py` already supplies `readOnly` for each tool found by **Test**.
- **A chat's checks.** `OutsideTool` and `engine.servers.described` reduce an absent hint and an explicit `false` to the same boolean. The accepted definition in `mcp_server_tool_list` still tells them apart. `ChatKind.refuse`, `tools.finding.searching` and the executor's risk check all take part in the decision.
- **Adding a server:** `ServerEditor` in `widgets/mcp_servers.py`. A sign-in needs the server's row in the store (`servers/signIn` takes its id), so the page shows none for a new server; and `_saved` closes the page. A person who signs in to a new server opens the page twice, and saves twice: the second time to accept the tools a test found.
- **Skills:** `agent/skill_tools.py`. `load_skill` and `read_skill_resource` give a text between two marker lines and store nothing.

## The packages

In build order:

| Package | What | Size |
| --- | --- | --- |
| [WP-450](#wp-450-braces-that-stay-as-written) | A way to write `{{text#1}}` that stays as written, named where a model needs it | M |
| [WP-451](#wp-451-what-was-put-in-is-said) | What was put into a call is said on the card, in the step and to the model | M |
| [WP-452](#wp-452-an-outside-result-given-once) | An outside result given once | S |
| [WP-453](#wp-453-a-tools-own-name-first) | A tool's own name first in `find_tools` | S |
| [WP-454](#wp-454-found-tools-and-the-cache) | Found tools and the cache: a measurement, then the change it points to | M |
| [WP-455](#wp-455-a-skills-text-under-a-handle) | A skill's text under a handle | S to M |
| [WP-456](#wp-456-tools-that-are-switched-off) | The agent is told that a server has tools switched off, or was left out of the run | S to M |
| [WP-458](#wp-458-a-servers-tools-folded) | Each MCP server's tools in the agent's Tools panel fold, and are folded at first | S |
| [WP-459](#wp-459-connect-one-way-to-add-a-server) | **Connect:** a server is added, signed in to and its tools accepted without leaving its page | M |
| [WP-460](#wp-460-a-sandbox-that-shows-what-a-server-needs) | The right folder for a server's sandbox, and a sandbox that is tried as it is switched on | M |
| [WP-461](#wp-461-questions-that-say-what-they-ask) | A question about an outside tool says what the call is for, and several to one tool are answered together | M |
| [WP-462](#wp-462-which-tools-a-chat-can-use) | The folded server says which tools a chat can use and where to use the others | S |
| [WP-463](#wp-463-trust-a-tool-as-read-only-in-chats) | Let the user trust an accepted tool for chats when its server omits the read-only hint | M |
| | **[Stop and look](#stop-and-look)** | |
| [WP-457](#wp-457-the-pages-and-the-last-checks) | The user's pages, the skill and the last checks | S |

**Why this order.** WP-450 and WP-451 come first because they protect what is written to somebody's workspace. WP-458 to WP-463 keep their numbers and come before the stop and look. WP-460 stands alone and is a fault that stops a server, so it may be built first.

**What needs what.** WP-451 needs WP-450. WP-455 is best after both, since a skill's text passed by its handle needs no escaping. WP-461 needs WP-451, since both change the card. WP-462 follows WP-458 and WP-459 so it can use the shared groups and the finished **Connect** page. WP-463 builds on WP-462's counts and explanations. The others stand alone.

**Rules for every package**

- **A sentence of the user's pages that a package makes false is put right in that package.** WP-457 reads the pages whole.
- Tests are run as [How the tests are run](README.md#how-the-tests-are-run-since-2026-12-24) has it.
- **No test talks to Notion.** A scripted server has the shape of its answers: text equal to the structured value, and more than 40 tools with long descriptions. The definitions are made up, not copied.

### WP-450. Braces that stay as written

- **`{{=text#1}}` in a text argument becomes `{{text#1}}`,** with or without a path, in one pass with the handles (point 1). It looks nothing up, so it works for a handle that is not there.
- **Only before what would otherwise be a handle.** `{{=name}}`, `{{ name }}` and any other braces stay as they are, as today.
- **One reading of it for all,** in `tools/handles.py`. Each other reader of `IN_TEXT` is gone through: a recipe's own text, a run saved as a recipe, and a call opened as a tab must show and send the same as the call did.
- **A tool marked `as_written` changes nothing,** neither form. Its description does not name the new one.
- **The model is told in three places:**
  - the paragraph on handles in `RULES`, in one sentence;
  - **each `HandleError` that comes from text,** since that is when it is needed: "To send the braces themselves, write {{=text#1}}";
  - the skill `tureen-tools`.
- **Before it is built:** how `RULES` grows is weighed against small models, which read it in every request.
- **Tests:** the form alone, with a path, twice in a string, beside a real handle, in a list and in an object; `{{==text#1}}`; an unknown handle; a text put in that itself holds the form, which is not read again; a call checked again after an approval and after a restart; an `as_written` tool; a recipe filled, and a run saved as one and played; the error's words; the whole of `tureen-tools` sent to a scripted outside tool and received byte for byte.
- **Triggers:** `tool`, `string`, `page`.

**As built (2026-12-31, `96c7e16`).** Reviewed by the lead against this section.

- **One reading:** `handles.replaced(value, put)` reads a handle and a kept form in one pass; `resolve_text` is that with the session's lookup. `handles.kept` is its reverse (one `=` more). `IN_TEXT` still matches a handle alone, so every reader that counts, numbers or refuses handles leaves a kept form be.
- **Spaces, settled by the builder:** the `=` stands straight after `{{`. Spaces round the handle are allowed and kept: `{{= text#1 }}` gives `{{ text#1 }}`. `{{ =text#1}}` stays as it is.
- **Each other reader:** the executor (the arguments are read from the log at each check, so one `=` goes however often a call is checked); **Open as Chat** (`agent_view._put_in` is `handles.replaced`; a call with no handle loses its `=` there too); a recipe's `fill` (in the pass that puts handles in; with no resolver both forms stay as written); a recipe's check (a step with kept forms alone is checked at load, against the text it will send); saving a run (a kept form is not numbered again); `collections` (a kept form in `text` is taken and stored as written).
- **`RULES` grew by 52 characters,** one sentence: "To send such braces as they are, write {{=text#1}}." Each `HandleError` from text ends "To send the braces themselves, write {{=text#1}}.", with its own handle and path; an error of `{"ref"}` or of `read_result` does not.
- **Where the plan did not fit: a run saved as a recipe whose step names a tool that takes its arguments as written.** A recipe's fill puts handles in for every tool, and `notify`, `create_collection` and `add_to_collection` had got their braces unchanged in the first run. So saving such a call writes each handle and kept form with one `=` more, and the played recipe sends what the first run sent. The three names are `types.AS_WRITTEN`, held to the registry by a test, since the window cannot ask a tool. **What changes:** a `notify` call that held a plain `{{text#1}}` used to be numbered again and filled when played, or refused on saving; it now plays as the braces the first run sent. **For the user.**
- **A text with kept forms alone may be made a variable;** its default is the text as it was sent.
- **The pages:** one sentence each in `recipes.md`, `agents.md` and `mcp-server.md`. The skill has one bullet.
- **No `{{=` stood** in `src`, `tests`, `data`, `documentation` or `po` before. The user's own stored recipes were not looked at.

### WP-451. What was put in is said

- **Each handle put into a call's text is kept with the call:** its name, its path, and how many characters went in. Not the text, which the artifact holds.
- **On the approval card:** "Puts in text#3 (7,744 characters)", one line for each, above the arguments. A click opens the stored text. What the card shows of the arguments today is read as the package starts.
- **In the timeline's step,** the same lines, also where nothing was asked.
- **The model reads it too,** for a call to an outside server: one line after the result, such as "text#3 (7,744 characters) was put in for {{text#3}}". So an agent that meant the braces sees its mistake and can mend the page.
- **Tureen's own tools give the model no such line.** There a handle is nearly always meant, and the line would cost tokens in every chain.
- **It does not ask again** (point 2).
- **A large text is not hidden by a small screen:** the lines are above the part of the card that scrolls.
- **Tests:** none, one and many handles; the same handle twice; one with a path; a call that needs no answer; a call answered after a restart; a refused call; a sub-agent's call; a call in a chat; the line in an outside result and not in one of Tureen's own; an old run, whose steps say nothing.
- **Triggers:** `tool`, `string`, `page`.

**As built (2026-12-31, `3060593`).** Reviewed by the lead against this section.

- **Kept with the call:** `handles.put_in(value, lookup)` gives the arguments and a `Put(handle, path, characters, artifact_id, count)` for each distinct handle with its path; `resolve_text` goes by it. The executor works it out at each check and keeps it as `putIn`, a list of `{handle, path, characters, count, artifactUrl}` (`path` only where there is one), in the facts of the approval, in the facts of a server's question and in the metadata of the result, whatever its ending but `invalid`: such a call was given nothing. A kept form and a `{"ref"}` are none of it.
- **Bounds, settled by the builder:** 20 entries, the rest counted in `putInMore`; a path cut at 100 characters. The same handle twice is one entry with its count.
- **The card and the step:** `timeline.PutIn`, a line for each, above the Arguments heading on the large card, on the chat's small form and on the timeline's step; a press opens the stored text in the dialog that shows a whole text (`tool_view.show_stored`, the timeline's `open-stored`). The card's least width is the same with 0, 1, 5 and 20 lines (352 px); with 20 lines the card is 1,167 px high, and the timeline scrolls.
- **The terminal and an outside client:** the same lines before the arguments (`cli.approver.put_in_lines`, `mcp.server.question_words`, the last in English and without the artifact's URL).
- **The model:** `text#3 (7,744 characters) was put in for {{text#3}}.` after the words of a result an outside server answered itself, also its own error (`ToolResult.arrived`); `, 2 times` where repeated. A call that was refused, cancelled, timed out or whose tool is gone gets no line: nothing reached a server. Room for the lines is taken from the result's bound before the tool runs, at most a quarter of it; lines that do not fit are counted, never cut.
- **A fault the builder found in its own work and mended:** a call taken up again after its server's question lost the model's line, as it is not checked again. The interrupt of the question keeps `putIn` now.
- **Not proved by a test:** an Always Allow rule for an outside tool with a handle; no line after a cancelled or timed-out outside call; a sub-agent's row in the window (its log is tested); a number's separator in another locale (nothing in the source sets a locale, so the terminal shows commas).
- **For the user:** a line whose stored text is gone opens nothing and says nothing (a warning in the log). The user pages do not name the new lines yet (WP-457).

### WP-452. An outside result given once

- **Where a server's one text part is the JSON of its `structuredContent`,** the model reads the value once, with the handle's line. Else both are given, as today: a text that says something of its own is kept.
- **A text wrapped in one member is the same too.** Many Python servers give a plain text and `{"result": "the same text"}` beside it. Where the structured value is an object with one member, whose value is a string equal to the text, the model reads the text alone, which is shorter than the JSON. The name of the member does not matter.
- **"The same" is compared as JSON,** with the order of an object's keys left aside. `1` and `true` are not the same, which a plain comparison in Python would say they are. A wrapped text is compared letter for letter.
- **The text is parsed only up to a bound,** set as the package starts.
- **The handle stays,** and `{{text#1.title}}` reaches into it as today. For a wrapped text it is the text's, as today. For a result too large to give, only one artifact is stored, where today there can be two.
- **What the result limit measures** is the one copy, so more of a long result fits.
- **The call's record keeps what the window needs.** The step looks as it does today.
- **Tests:** the same value with other spacing and another order of keys; `1` against `true`; a number written two ways; text that differs; two text parts; an image beside them; a result too large, read on with `read_result`; an error result; a structured value with no text; a text wrapped under `result` and under another name, one that differs by a letter, and one with a second member beside it; a result of an old run read again.
- **Triggers:** `tool`.

**As built (2026-12-31, `7fc15b4`).** Reviewed by the lead against this section.

- **One function says whether the two are the same:** `tools.mcp.same_twice(texts, structured)`. One text part, not empty, that is the value's JSON (`_equal`: objects in any order, lists in order, `1` = `1.0` = `1e0`, never `true`; NaN and a number past a float's range the same as nothing), or, letter for letter, the string that is the value's only member.
- **The bound** is 1 MiB of text (`SAME_BYTES`); the client itself bounds no result. Only a text that begins with `{` is parsed. Measured here: about 70 ms for a megabyte of ordinary rows, 413 ms for the densest text made up, on the call's own thread. A wrapped text is not parsed and has no bound.
- **What the model reads,** settled by the lead when the builder asked, so that it never reads less than before:

  | Case | Words |
  | --- | --- |
  | The text fits | the text as the server gave it, then `(stored as text#1)` |
  | Only the compact JSON fits (a text with line breaks and indents is longer) | the compact JSON whole, then `(stored as text#1)` |
  | Neither fits | the text cut, how much of it, and how to read on |

- **`ToolResult.once`** says that the summary already is the value; the executor then adds no copy, and the record keeps `structured` as before. `told` could not serve: it only silences the note on a value too large.
- **One artifact:** the text's, and its handle is the result's. A text that could not be stored: both given, as before.
- **Where the page was wrong:** "what the result limit measures is the one copy, so more of a long result fits" has no case of its own. The text was always fitted to the whole limit, and the value came on top of it, so a result could take twice the limit. What changed is the total.
- **The step in the window** shows the words the model read, so for an outside tool it shows the value once too.
- **A few bytes past the limit,** settled by the builder: where the compact JSON, or a wrapped text, fits by itself and not with its handle's line and the lines on images and links, it is still given whole, and the result passes the limit by those lines.
- **When the text is cut,** the note gives no example of a path into the value, as the note on a large value did; a path still works.
- **Not proved by a test:** the middle case through the engine (it is tested on `result_of`); no window test was run.

### WP-453. A tool's own name first

- **A query that holds a tool's name gives that tool first,** whatever its description: the name as the model calls it (`Notion__notion-create-pages`), the server's own (`notion-create-pages`), or that without a beginning all of the server's tools share (`create-pages`). Several names in one query give each, in the order asked.
- **The name is scored apart from the description,** so that a long description no longer lowers a match in the name. "create pages" should then find `notion-create-pages` before `notion-create-folder`.
- **What is left keeps its order** by the same words as today.
- **Where more matched than are given,** the result says how many, so that the model asks again and does not conclude that there is no such tool.
- **Tests:** the run's own five queries over 66 made-up tools with descriptions of the same lengths; each form of the name; a name in capitals; six names with a limit of five; a name that two servers have; a query with no name in it, against today's order; a tool of a server left out of the run, not found.
- **Triggers:** `tool`.

**As built (2026-12-31, `89e2e6f`).** Reviewed by the lead against this section.

- **Names first:** `finding.named(query, tools)` gives the tools a query names, in the order it names them, each once; `matching` puts them first and the rest after, from `ranked`.
- **The bounds of a name,** settled by the builder: an ASCII letter, a digit, `_` or `-` beside it makes it part of a longer name, and so does a dot with one of those past it. `server.tool` is not read as a name here.
- **A name of one word** (`search`) counts only where it is the whole query, spaces, quotes and punctuation aside: "search for pages" stays words.
- **The shared beginning** may be cut at each separator all of the server's tools share: where all begin `notion-create-`, both `create-pages` and `pages` are short forms.
- **Two fields:** the names with lengths of their own and a weight of 3 (`NAMES_WEIGHT`), and the title with the description; `K1` and `B` as before.
- **Where the page asked two things that cannot both hold:** "scored apart" with each field's own lengths, and "what is left keeps its order". The builder kept today's order: the description's length still counts the names twice, as before. Checked on 10,000 random pools with queries that hold no word of a name: no order differs from the old one.
- **The summary** ends `7 more matched after these and are not given: ask again with other words or a tool's name.` (the lead's wording; the builder's had no "after these"). The count is of every match, weak ones too: an exact name with a limit of 1 over 66 tools of one server says 65 more, since all share the server's word.
- **For the user: `search_skills` ranks the new way too.** It calls the same `ranked`, so a word in a skill's name now weighs more than the same word in its description. The same skills match. It does not read names first.
- **A `limit` over 5** (seen in WP-454's measurement: 9 of 20 runs of one small model) is still refused by the schema. To answer it with five instead: a validator made without `maximum`, and `min(limit, MOST)` in `run`. Not built: the plan does not ask for it.
- **Not proved:** no real model has read the new words. The five queries are the lead's, not the run's own word for word.

### WP-454. Found tools and the cache

**First a measurement, of one to three cheap runs for each way,** on the models of the [provider test servers](../../../documentation/model-updates.md) the user has keys for. The host's current documentation on caching and on tools is read before anything is concluded. Three ways are compared with today's:

| Way | What it does | What is not known |
| --- | --- | --- |
| A | **Found tools go last,** in the order they were found | Whether a host keeps any of the cache when the list of tools grows at its end. The tools may stand before the conversation, and then all of that is still lost. |
| B | **The list never changes.** A found tool is called through one fixed tool of Tureen's, with its name and arguments | Whether models fill in arguments well when the schema stands only in a result (point 4) |
| C | **The host's own way** to add tools later, where it has one | Which hosts have it, and in what form |

- **What is measured:** tokens cached and written after each search, the calls that fail, and the cost of the whole run.
- **Whatever the way, a definition is given once.** Where the tool joins the list, the search's result gives its name and one line. Where it does not, the result gives the definition whole.
- **The policy stays the same.** A call is asked about, recorded and shown as the outside tool's own, by its server and name, also in way B.
- **Tools once found stay found** for the rest of the run, as today. Whether they should for the session's next run is weighed here too: run 2 of a session begins with none.
- **To look at on the way:** 5.8 s passed between the end of a reply and the start of its second `find_tools` call, with nothing asked. The log does not say why.
- **Way B is not built without the user's word** (point 4).
- **If no way is better,** only the doubled definition goes, and the page says what was measured.
- **Tests:** the list of tools sent before and after a search, in its order; two searches; the same tool found twice; a restart between a search and the call; a summary between them; a sub-agent's own finds; a model with a small context; under way B, a refusal, an approval and a rule for the outside tool.
- **Triggers:** `tool`, `string`; `page` if what the user sees changes.

**Measured (2026-12-31, by the lead, before anything was built).** The committed tree at `176e439`, in process on a scratch store, with real calls. A scripted MCP server of 66 made-up tools with descriptions of 300 to 2,600 characters, 22 of Tureen's own tools beside `find_tools`, and one task of four parts that needs five outside tools. Each run's tools began with words of its own, so that no run read another's cache. The ways were patches in the measuring script, not source: today's; A (found tools sent last); B (the tools never change, a found tool is called through one tool, `call_tool {name, arguments}`). Read from the cache / tokens of the request, by reply; a request after a search that read nothing is in bold.

| Host, model | Way | Replies, searches | Read from the cache | Written | By reply |
| --- | --- | --- | --- | --- | --- |
| OpenAI `gpt-5.6-luna` | today | 11, 4 | 113,632 of 207,860 (55%) | 94,195 | 0/10120 10117/12461 **0**/14726 14723/15199 **0**/18241 18238/18708 **0**/21191 21188/22302 **0**/24310 24307/25062 25059/25540 |
| OpenAI `gpt-5.6-luna` | A | 12, 5 | 115,249 of 236,177 (49%) | 120,892 | 0/10118 10115/12472 **0**/14736 14733/15218 **0**/18261 18258/18737 **0**/21223 21220/22334 **0**/24048 24045/24800 **0**/26881 26878/27349 |
| OpenAI `gpt-5.6-luna` | B | 12, 5 | 183,932 of 206,738 (89%) | 22,770 | 0/10203 10200/12553 12550/13821 13818/14303 14300/16074 16071/16541 16538/17959 17956/19070 19067/20192 20189/20944 20941/22305 22302/22773 |
| Anthropic `claude-haiku-5-5` | today | 10, 4 | 114,480 of 229,172 (50%) | 114,670 | 0/13005 **0**/16613 16611/17267 17265/17941 **0**/21932 21930/23408 **0**/26971 26969/27985 **0**/31707 31705/32343 |
| Anthropic `claude-haiku-5-5` | A | 10, 4 | 115,220 of 230,680 (50%) | 115,438 | 0/13006 **0**/16611 16609/17265 17263/17964 **0**/21922 21920/23398 **0**/26977 26975/27991 **0**/32455 32453/33091 |
| Anthropic `claude-haiku-5-5` | B | 11, 5 | 202,791 of 230,932 (88%) | 28,117 | 0/13212 13208/15113 15111/15824 15822/18393 18391/19062 19060/21121 21119/22645 22643/24473 24471/25520 25518/27450 27448/28119 |
| Google `gemini-3.8-flash` | today | 11, 5 | 75,218 of 179,296 (42%) | not said | 0/6991 **0**/9848 8048/10412 **0**/13679 11689/14214 **0**/16867 15508/18011 **0**/20286 18288/21077 **0**/23692 21685/24219 |
| Google `gemini-3.8-flash` | B | 11, 5 | 110,264 of 142,827 (77%) | not said | 0/7119 5188/8647 6986/9209 8756/11076 9095/11612 9650/13071 11718/14219 13159/15563 14353/16359 15650/17711 15709/18241 |
| OpenRouter `openai/gpt-5.4-mini` | today | 9, 4 | 80,896 of 103,705 (78%) | not said | 0/5683 5504/5742 **3712**/8477 **3712**/12742 12672/13215 13056/13682 13568/14064 13952/14816 14720/15284 ($0.0251) |
| OpenRouter `openai/gpt-5.4-mini` | B | 10, 5 | 83,840 of 98,039 (86%) | not said | 0/5767 5632/7263 7168/7378 7296/8783 8704/9885 9728/10358 10240/10825 10752/11936 11776/12688 12544/13156 ($0.0190) |
| Vercel `openai/gpt-5.4-mini` | today | 6, 4 | 40,832 of 64,350 (63%) | not said | 0/5683 5504/5742 **3712**/8477 **3712**/12941 12800/15281 15104/16226 ($0.0227) |
| Vercel `openai/gpt-5.4-mini` | B | 9, 5 | 78,336 of 95,385 (82%) | not said | 0/5769 5632/5828 5760/7325 7168/8848 8704/10451 10368/12303 12160/13647 13568/15053 14976/16161 ($0.0212) |

OpenAI `gpt-5.4-mini` straight has the older kind of cache: after a search it still read the tools before the new one (6,912 of 12,854 today, 8,960 under A), and all of the request under B.

- **The fault is as the user measured it.** On the newer OpenAI models, on Anthropic and on Gemini, each request after a search reads nothing from the cache, and the whole conversation is written again.
- **Way A gains nothing.** A found tool joins today at places 23 and 24 of 25, nearly last already. Sent last, the result is the same: on every host the tools stand before the conversation, and a changed list loses the conversation. The hosts' pages say so too.
- **Way B keeps the cache whole on every host:** 88 to 89% of a run's input read from the cache where today's is 50 to 55%; tokens written 22,770 against 94,195 (OpenAI) and 28,117 against 114,670 (Anthropic).
- **Calls that failed under way B: none** of those through `call_tool` in eight runs on four hosts, all on small models, one of them with a list of objects in its arguments. The only invalid calls, in every way alike, were `find_tools` with a `limit` of 10 from `gpt-5.4-mini` (the most is 5), in 9 of its 20 runs.
- **Way C, tried with direct requests** (no Tureen in it; the same tools and task). Anthropic, `defer_loading` on each outside tool and Tureen's own search answering with `tool_reference` blocks: 0/4488 4488/1500 5988/380 6368/405 6773/1587 8360/775 9135/1350 10485/545 11030/1750 12780/350 (read / written), ten replies with four searches, each reading all that the one before it sent. OpenAI Responses, `tool_search` with `execution: client`, answered with a `tool_search_output` that holds the definitions: 0/3401 3401/972 3401/1495 4896/1261 6157/299 6456/938 7394/609 8003/951 8954/413 9367/1307 10674/254, eleven replies with five searches. On both the model then calls the tool **by its own name, as any tool,** with arguments the host holds to the schema, and none of the 66 definitions is in the prompt before one is loaded: the first request was 4,488 and 3,404 tokens where Tureen's is 10,000 to 13,000 today.
- **Where way C is not to be had:** chat completions, so OpenRouter's and Vercel's usual routes, LM Studio and the other local servers. Gemini has it in its Interactions API alone (preview), OpenRouter as a beta: neither was tried. Whether the ChatGPT plan's route takes `tool_search` was not tried either: that needs the user's sign-in.
- **The 5.8 s between a reply and its second `find_tools` call** was not seen again: no gap of that kind in any of these runs.
- **What the measurement cost:** OpenRouter $0.044 and Vercel $0.044 by their own figures. The three others gave Tureen no price for these models: about 2.5 million input tokens on OpenAI's two small models, 0.7 million on Haiku and 0.3 million on Gemini flash, most of it read from the cache.
- **Decided by the user on 2026-12-31: way B,** on every host. Way C's handling for OpenAI and Anthropic is written down as a [proposed package](package-proposals.md#tools-loaded-later-the-hosts-own-way-on-anthropic-and-openai) (rows E13 and E14), not built in this step.
- **Settled by the lead for the build:** a `find_tools` call with a `limit` over 5 is answered with the five best, not refused, since the measurement saw that call fail in 9 of 20 runs of one small model.

### WP-455. A skill's text under a handle

- **`load_skill` and `read_skill_resource` say a handle for the file,** so that an agent can pass it on whole and unchanged: `{{text#1}}` as the content of a page or an attachment.
- **The handle holds the file as it is,** without the two marker lines and without the line on the skill's folder. For `SKILL.md` that is the whole file, its header too, which a copy needs.
- **Only the first time in a session.** The same file, unchanged, keeps its handle.
- **Where only a page of a file is given,** the handle is still the whole file's.
- **To settle first:**
  - A run saved as a recipe counts its handles again (`agent/saving.py`). More handles must not break a recipe that is there already.
  - A stored result can be added to a collection. A skill's text put there would be another author's words, and must be marked as any stored result is.
  - A handle on every `load_skill` fills the session with artifacts nobody asked for. Storing when the handle is first used is the other way.
- **Tests:** a skill with files copied to a scripted server and compared byte for byte; a file loaded twice; a file changed between; a file longer than one page; a file that is not text; a saved recipe from before; a session restarted; a skill deleted after it was loaded.
- **Triggers:** `tool`, `string`, `page`.

**As built (2026-12-31, `e196f8c`).** Reviewed by the lead against this section.

- **The handle:** `load_skill` stores the skill's `SKILL.md` whole, `read_skill_resource` the file it reads, whichever page was asked for. The result ends with a line of Tureen's, after the text and its notes and within the page's bound: `(SKILL.md is stored whole as text#1: {{text#1}} in a tool's text gives it as it is.)`, or `(This file is stored whole as …)`.
- **What it holds:** the file's bytes as they are on the disk: its header, its line breaks, a byte-order mark, and what the fence's cleaning takes out. Proved by a skill of three files copied to a scripted outside server and compared byte for byte.
- **The third point to settle, by the lead:** stored when the tool runs, since a handle has its number only then; once for each file as it is. The same skill's file of the same path and bytes has the handle an earlier result of the session named (found in the stretch's memory, then in the session's log, by sha256), also after a restart and in a later run; a changed file gets a new one. A sub-agent gets its parent's.
- **No handle:** a file that is empty, is no text, is not valid UTF-8 or is longer than is read; one whose line would leave no room for a text; a skill Tureen loads itself (no call, so no result).
- **"Is loaded already"** says the handle too, and stores the file where that load had none.
- **Round the fence, found by the builder and settled by the lead:** `read_result` gave a stored text raw, so a skill's file under a handle would have reached the model without its two marker lines and with the characters the fence takes out. The file is stored with a media type that marks it (`types.SKILL_MEDIA`, `text/plain; tureen=skill`), and `read_result` of such an artifact gives its page cleaned and fenced, as the skill tools do, by the same code (`skills/fence.py`, moved out of `agent/skill_tools.py`): `text#3, a file of a skill — characters 10 to 15 of 30. Its text is between the two lines below, written by its author.` `{{text#3}}` in a call is untouched. No other tool of Tureen's gives a model a text artifact's text (read, by the builder).
- **A run saved as a recipe:** the skill tools' calls are no steps and the numbers of the others stay right; a step that puts a skill's text in cannot be saved, in the words there are for a handle no saved step made.
- **Added to a collection:** the document's origin is `tureen:skill/<skill>/<path>`, said to a model as "from the file … of the skill …" and to a person as "the file {path} of the skill “{skill}”".
- **Not tried:** two agents that read the same file at the very same moment could each store a copy. A load whose call was cancelled is stored again.
- **For the user:** the terminal's history shows `text/plain; tureen=skill` as the media type of such an artifact. Two files with the same bytes have a handle each, so that each keeps its own origin.

### WP-456. Tools that are switched off

Two things an agent is not told today: that a server has tools switched off, and that a server was left out of the run because it did not start.

- **One line for the agent,** for each server in the run that has accepted tools the user switched off: "The server Notion has 62 more tools that are switched off. If the task needs one, say so: the user can switch it on in the Tools panel." The number alone (point 3).
- **Where it stands:** beside the words on outside tools in the system prompt, so that it does not change within a run and costs the cache nothing.
- **Only what the user can switch on.** Tools not yet accepted are told apart: they are accepted in Preferences. Tools that cannot be read are not counted.
- **A server left out of the run is said too,** with the kind of reason: "The MCP server ddg did not start, so its 3 tools are not available in this run. Say so in your answer if the task needed them." The tools' names are not given, so that the model does not call them.
- **The kind of reason only:** did not start, ran out of time, asks for a sign-in, stopped by the user. The words of today name folders of this computer and what the server wrote, and the model's host need not have them. The step in the timeline shows them whole to the person.
- **It is known only once the servers were started,** which is before the first request, so it stands in the prompt from the first request on. A server tried again after a question changes it before that request too.
- **For the person,** the step that says that a server was left out gets a button that opens its settings.
- **Not in a run that an outside client starts,** which must not learn how Tureen is set up.
- **A chat says it too,** counting only tools the chat can choose, including those the user has trusted under [WP-463](#wp-463-trust-a-tool-as-read-only-in-chats).
- **What Is Sent** ([WP-444](step-23.md#wp-444-what-instructions-are-sent)) shows the line as a part of its own, or in the part on tools.
- **Tests:** none off, some, all; a tool not accepted; a server left out of the run; two servers; an outside client's run; a sub-agent; a tool switched on between two runs; a server that does not start, one out of time, one that asks for a sign-in and one stopped; two left out; one tried again that then starts; a restart in the middle of such a run; no path and no word of the server's in what the model reads.
- **Triggers:** `string`, `page`.

### WP-458. A server's tools, folded

- **In the agent's Tools panel, each MCP server is a group that folds,** and it is folded at first. This changes what WP-268 decided for the agent's tab, that nothing opens there.
- **The heading stays in view,** with what it has today: the server's name, "4 of 66 chosen", and the switch for all of its tools. An arrow stands before the name.
- **A click on the heading opens and folds it,** and so do Enter and Space when it has the focus. The switch switches and never folds. A screen reader is told whether the group is open.
- **Only the servers' groups fold.** Tureen's own tools and **Files and Commands** stay as they are.
- **The search looks into folded groups.** A group with a match opens while there are words, and is as it was once they are gone, as a chat's list does today.
- **An opened group stays open** while its tab is open, also when the list of tools is read again. A new tab, or one opened again, begins folded. Nothing is stored.
- **What opens or folds changes no tool,** and does not count as a change to the session or its draft.
- **How it is built:** `ToolGroup` learns to fold, and the rule for the search is one for both forms. The other three places keep their `Adw.ExpanderRow`. Whether the panel should take that row too, now that it folds, is looked at first: the flat form was chosen for its heading at a narrow width.
- **Tests:** folded at first, with one server and with three; opened by the mouse and by the keys; the switch in a folded group, and its count; a search that matches in a folded group, in an opened one and in none, and its end; the list read again while a group is open and while there are words; a tool switched on by a draft, a session and a saved agent under a folded group; a server that is removed; **Show Tools**, which still leads to the panel; the panel's least width in English and German. `test_tools_panel` and the tests of the flat form in `test_mcp_tools` are gone through for rows they expect in view.
- **Done when,** proposed: with Notion's 66 tools, the panel shows one line for them until it is opened, and an agent sends the same tools as before.
- **Triggers:** `string`, `page`.

### WP-459. Connect: one way to add a server

Proposed by the lead and decided by the user on 2026-12-29 (point 5).

**Today,** for a server that asks for a sign-in: name and address, **Save**, the page closes, open the server from the list, **Sign In…**, **Open Browser**, **Test**, **Save** again. **With this package:** name and address, **Connect**, **Open Browser**, **Accept Tools**.

- **For a server reached by an address, Connect takes the place of Test,** and is the page's suggested button until the server has been connected to. It does the next thing that is needed, and the page stays open throughout:
  1. **It tries the server,** as Test does.
  2. **If the server asks for a sign-in,** Tureen saves it and goes on to the dialog of today, which names the site and has **Open Browser**. The dialog says that the server was saved.
  3. **Once the sign-in is made, it tries again by itself** and lists the tools.
  4. **Accept Tools** accepts what was found and closes the page.
- **A server that asks for no sign-in** goes from 1 to 4, and is saved by **Accept Tools**.
- **One row says where it stands:** "Connecting…", "Notion asks you to sign in", "Finish in your browser", "Signed in. Reading its tools…", "66 tools found". The row **Sign-in** stays below for later, with **Sign Out**.
- **Only the person starts a sign-in,** as today: they pressed **Connect**, and the browser opens only with **Open Browser**. Opening the page, a run and a command still start none.
- **Given up or failed,** the server stays saved and signed out. The page stays open, says so and why, and offers **Connect** again. Nothing the person typed is lost. **Remove Server** is there for one they no longer want.
- **The page left while the browser is open:** the sign-in goes on, as today, and the server's row in the list says what is left to do, **Tools to look at** among it.
- **Save stays,** for a server to be set up now and connected later. **Saving a new server with an address no longer closes the page** where it was never connected to: it says "Saved. Connect to sign in, if it asks, and to choose its tools."
- **A missing or bad name is said before anything is sent,** since the server may have to be saved on the way.
- **An address changed after the sign-in** is asked about as today, since it is another program.
- **The site that takes no unknown program** (`noClient`) opens **Sign-in client** as today, and **Connect** goes on from there.
- **A program on this computer (stdio)** keeps **Test** and **Save** as they are.
- **Read first:** whether a test of a server that is not saved tells a sign-in apart from any other failure. The window has the job's words today, and needs a code beside them.
- **Tests,** on a scripted server and sign-in site: the whole way with a sign-in and without; given up at each step; a refusal at the site; the browser that does not open; the page closed in the middle; two servers at once, of which one must wait; a name that is taken, found out before the browser opens; a header with `Authorization`; a client id asked for; a changed address; Save alone; a server already saved and signed out; no keyring; in the Flatpak, where stdio cannot be chosen.
- **Done when,** proposed: a person who has never read the user's page adds a server like Notion without leaving its page.
- **Triggers:** `call` if the job's answer changes, `string`, `page`.

### WP-460. A sandbox that shows what a server needs

- **For a program in a Python virtual environment, the folder is the environment's,** the one that holds `pyvenv.cfg`, not its `bin`. It is read-only, as today. One rule gives the folder in both places: in the words of a server that did not start (`contain.server_arguments`) and in the folders suggested (`contain.server_suggestions`).
- **The interpreter is looked at too.** The environment's `python` is a link, and a script's first line names one. Where it leads into a hidden folder, as with a Python from `uv` or `pyenv`, that folder is suggested beside it.
- **Other programs that lie apart from their code** are looked at as the package starts: what `pipx`, `uv tool` and `npm` with a prefix in the home folder make. Each gets a rule only where a trial shows that one is needed.
- **Never more than is needed:** never the home folder, `~/.local` or `~/.local/share`. The environment's folder goes through the same test as any folder added (`server_folder_fault`).
- **Switching Run in a Sandbox on tries the server at once,** as **Test** does, and says so in the row: "Starting it in the sandbox…". So does a change of its folders or of **Network** while it is on.
- **Where it does not start,** the row says why, with each missing folder and **Add and Try Again**. Nothing is added without that click, and the sandbox stays on: the server never runs outside it by itself.
- **It proves the start, not every tool.** A tool may still miss a file later, and the page says so.
- **A test of a new server** is made as it will run. Where the sandbox can be chosen only once a server is saved, that is weighed here: a test made without it proves nothing about it.
- **Tests:** an environment whose program is a script, with `python` a link to `/usr/bin` and to a hidden folder; a `bin` with no `pyvenv.cfg` above it; an environment reached by a link; one in the home folder itself; a toolchain that has a rule today, unchanged; the switch turned on with a server that starts, one that lacks a folder, and one that fails for another reason; the switch turned twice in a row, and the page left meanwhile; a real server in a real sandbox, which only CI's core job can run.
- **Done when,** proposed: `duckduckgo-mcp-server`, installed as the user has it, runs in its sandbox after one click.
- **Triggers:** `tool`, `string`, `page`.

### WP-461. Questions that say what they ask

- **The question names what the call is for,** from its arguments: "Allow fetch_content of ddg for www.pbs.org?", "Allow search of ddg for “latest news Cuba”?" So does the notification, which has no room for the arguments.
- **What is named is chosen by rule, not by the server:** the one argument that is an address, by its site; else the one text the tool requires, cut to a line; else nothing, as today. A server's own words choose nothing here.
- **It is shown as text from the model,** with hidden characters shown or refused, as on the card today. A secret from the server's settings is never in it.
- **Several calls to one tool in one reply are answered together.** One card lists them, each with what it is for, with **Allow These 4**, and each can be refused on its own. Calls to other tools keep their own cards.
- **It allows those calls alone.** **Allow for This Run** and **Always Allow** are there as today, and cover what they cover today.
- **Nothing that asks every time joins others,** such as an address on this computer or the local network.
- **Read first:** what the card shows of the arguments today, how a terminal and an outside client are asked, and what WP-451 has added to the card.
- **In an agent run,** a tool its server does not mark read-only counts as one that writes. `ddg` marks none, so its searches ask as writes do. The person can set **When to Ask** for each tool, and the card gets a link to that place. WP-463 changes only chats.
- **Tests:** an address, two addresses, a required text, neither; a long text, one with line breaks and one with hidden characters; a secret; four calls to one tool, of which one is refused; calls to two tools; one that must ask alone among them; the card answered after a restart; a sub-agent's calls; the notification; a terminal; a call in a chat; the card's height with sixteen calls.
- **Done when,** proposed: the run on Cuba asks three times, not eight, and each question says for what.
- **Triggers:** `string`, `page`; `call` if the question's record changes.

### WP-462. Which tools a chat can use

**Proposed on 2026-12-30.** Explain the default from [step 6, decision 2](step-6.md#decided-on-2026-12-04). A chat can use an outside tool by default only if the server sets `annotations.readOnlyHint` to `true` for that tool. A name like `search` tells Tureen too little about what the tool does. [WP-463](#wp-463-trust-a-tool-as-read-only-in-chats) adds a choice when the server leaves the hint out.

**On a chat's Tools page,** keep the server's name and arrow. Show the reason or count while the group is folded. Use the tools listed for that server in the chat.

| Tools available in chat | Subtitle | Switch |
| --- | --- | --- |
| None, as on `ddg` at first | “The server hasn’t marked these tools read-only. You can use them in Agents.” | Omit the switch. The row still opens with the mouse or keyboard. |
| Some, as on Notion | “0 of 31 chosen for chat · 35 more in Agents” | Chooses the 31. With all on, “31 of 31 chosen for chat · 35 more in Agents”. |
| All | “2 of 3 chosen” | As today. |

- **Keep unavailable tools in the expanded list and in search results,** with the reason on each row as today. Search leaves the counts and the scope of the switch unchanged. Let the subtitle wrap and make it available to a screen reader. Give a mixed group's switch an accessible name such as “All chat tools from Notion”.
- **Count what the chat can choose.** Use the same `ToolSwitches._allowed` check for the switch, the group total and the outside tools in the composer's **Tools** total. Keep the existing rules for Tureen's own tools, the host's search and Manual Tools. Recompute when the list changes. In [WP-456](#wp-456-tools-that-are-switched-off) only tools the person could choose here count as switched off.
- **During setup,** add one line after a successful **Test** or [**Connect**](#wp-459-connect-one-way-to-add-a-server) if any tools lack the mark. For `ddg`, use the same explanation as in the chat. For Notion, show “The server marks 31 of 66 tools read-only for chats.” This reports what the server declared before acceptance. Keep the instructions for saving or accepting the tools. Leave the messages for an empty list, a failed test and a request to sign in unchanged.
- **In Preferences,** explain beside **When to Ask** that “This setting controls approval prompts. Choosing Allow Without Asking won’t make a tool available in chats.” Keep the per-tool choices. This package only changes how the window explains the rule.
- **Tests** in `test_mcp_runs_view`, `test_chat_pages` and `test_mcp_servers_page` use scripted tools. Cover missing and false hints under **Allow Without Asking**, a mixed group with just one unavailable tool, all read-only, and no tools. Check both totals after switching all, searching for an unavailable tool, clearing the search and accepting a changed hint. A restored draft cannot switch on an ineligible tool. Check the setup messages for both transports, and that Agents can still choose every listed tool. Check the folded explanation at the narrowest width in English and German.
- **Acceptance check.** A person can tell why `ddg` starts out unavailable in a chat without opening the group or changing any settings. Choosing all of Notion's chat tools gives a full count.
- **Triggers** are `string` and `page`.

### WP-463. Trust a tool as read-only in chats

**Proposed on 2026-12-30.** Let a person who knows what an outside tool does supply the missing read-only hint for chats. Trust applies to one accepted definition of one tool. A server-wide switch would give tomorrow's tools the same permission without review.

**From a chat.** When a server has tools the user can review, offer **Review Tools…** on its group. For `ddg` the folded row can now say “The server hasn’t marked these tools read-only. Review them for chats or use them in Agents.” The action opens **Preferences → MCP Servers → ddg → Tools**, keeping the chat and its draft in place. Opening the group still shows all three tools.

**In Preferences.** Show **Trust as Read-Only in Chats** beside the relevant tool, off at first. Keep it separate from enabling the tool and choosing **When to Ask**.

| What the accepted definition says | Chat availability |
| --- | --- |
| `readOnlyHint: true` | Available as today. Show “Marked read-only by the server”. |
| No `readOnlyHint`, as on `ddg` | Offer the switch. When on, show “Trusted by you for chats” in Preferences and on the chat's tool row. |
| `readOnlyHint: false`, a malformed hint, or an omitted hint with `destructiveHint: true` | Keep unavailable. Explain why on the row. No switch to override an explicit warning. |

- **Confirm when turning it on.** Name the server and tool, show the accepted description and say “Only trust ddg’s search if you know it won’t change anything. Tureen can’t enforce this. The tool can send data over the network.” Show whether the current **When to Ask** level would normally prompt. Offer **Cancel** and **Trust for Chats**. Turning it off takes one click.
- **Keep selection separate.** Trusting just `search` changes the open chat's heading to “0 of 1 chosen for chat · 2 more in Agents”. Select it in the chat to use it. The group switch can select only eligible tools. To use all three, review `fetch_content` and `expand_link` separately. **Accept All**, a saved draft and a change of approval level grant no trust.
- **Scope.** Apply the choice to chats in the window and `tureen chat --tool`. Only Preferences can grant it. In a chat, treat that tool as `network` for the ordinary policy check. **Ask Every Time** still asks by default. **Ask for Writes** and **Allow Without Asking** can let it run without a prompt. Deny rules, limits and disabled tools still win. Agents, planning, recipes, typed tool calls and outside MCP clients keep their present rules.
- **Store the choice locally.** Add a nullable trusted fingerprint to `mcp_server_tool_list`, empty on upgrade. Bind it to the server id, original tool name and accepted fingerprint. Clear it on the first fingerprint change, removal or program reset, even if the old definition returns. Reaccepting a changed tool requires a fresh choice. An unchanged list and a restart preserve it. Leave it out of settings and server exports and imports.
- **Check what was reviewed.** Use a separate window action in the engine with the expected fingerprint. Check it against both the current and accepted fingerprints in the same write. Refuse a stale page, an ineligible definition or an unavailable tool. Allow revocation even while disabled. Avoid `servers/setTool` for this action because turning a tool on there can also accept a changed definition.
- **One decision in the engine.** Preserve the server's own `readOnly` value. Report the reason a chat can use the tool separately in `servers/get` and `tools/list`. Distinguish an omitted hint from an explicit refusal in **Test** and **Connect**. Tell the user where to review unmarked tools once accepted. Use the engine's decision for WP-462's counts, `ChatKind.refuse`, the tools offered directly or through `find_tools`, and the risk checked at execution. Pass the run kind through to that check. Keep the refusal of actual `write` and `execute` calls in chats.
- **On revocation,** refresh the registry and notify open windows even if only the trust choice changed. Drop the selection and recheck before dispatch, including a call awaiting approval or resumed after a restart. A call already sent cannot be recalled. A server or model cannot supply the user's choice in a tool definition or call.
- **Tests** use a scripted server with three unmarked tools, one explicitly false and one true. Check the warning and cancellation, trusting just one, selecting and calling it in a chat, every approval level, a deny rule, a disabled tool, an unchanged restart, a changed definition and stale confirmation, removal and re-addition, a malformed or destructive hint, and revocation while waiting. Cover `find_tools` above the limit, command-line chat, an agent's unchanged risk, migration and export. Update the [engine protocol](../engine-protocol.md), [storage schema](../storage-schema.md) and [MCP trust rules](../mcp-client.md#trust) with the implementation.
- **Acceptance check.** A chat can call `ddg__search` after the user trusts and selects it. The other two tools remain unavailable until reviewed. Revoking trust prevents the next call without restarting Tureen.
- **Triggers** are `table`, `call`, `tool`, `setting`, `string` and `page`.

### WP-457. The pages and the last checks

- **The user's pages:** `agents.md`, `tool-calling.md`, `mcp-client.md` and `recipes.md`, on the braces, on what was put in, on many tools, on the groups that fold, and on **Connect**, which replaces "Save the server first, then open it from the list".
- **In `chats.md`, `mcp-client.md` and `command-line.md`,** show how to trust one unmarked tool, choose it in a chat and revoke trust. Explain how the chat counts tools, how **Ask for Writes** treats a trusted tool and when a change requires review. Cover the migration in `data-and-upgrades.md`.
- **The skill `tureen-tools`** is read whole: the new form, and that `find_tools` takes a name.
- **The run again,** with a scripted server, as one test: the skill copied with its files and compared, no call to another model on the way, and no search repeated.
- **The figures again** on the real Notion server, beside those [above](#what-was-found). This is the user's to run.
- **CI green on both architectures.**

## Stop and look

After WP-463, on the native build:

- **First, remove Notion and add it again with Connect.** Was there a moment when you did not know what to do next?

Then, signed in to Notion:

1. **Switch on four Notion tools and ask for the same task.** Expected: the agent says that Notion has more tools, switched off, and where to switch them on.
2. **Switch them all on and ask again,** in a new session. Expected: no question about **Generate Text**, and fewer searches than five.
3. **Compare the copy in Notion with the skill.** Are the braces right? Are both files unchanged?
4. **Have an agent put a stored result into a Notion page.** Does the card make plain what goes in?
5. **Look at the run's tokens.** Fewer than 1,155,583? How many came from the cache?
6. **Open the Tools panel of a new agent.** Is Notion one line? Open it, switch a tool, search for one, and clear the search. Is the group as you left it?
7. **Switch the sandbox on for DuckDuckGo's server.** Expected: it is tried at once, names the whole environment, and starts after one click.
8. **Ask for the latest news** with that server. Can you tell from each question what will be opened? Is one answer for several calls right, or too easy?
9. **Open a chat's Tools page with both servers folded.** Can you tell why DuckDuckGo's tools start out unavailable? Switch on all of Notion's chat tools. Does the count look complete? Open the group and check that the other tools say why they are unavailable.
10. **Use Review Tools… for DuckDuckGo.** Trust only `search`. Is it clear whether a call will ask? Back in the same chat, select it and ask for a search. Did only that tool become available? Turn trust off and check that it disappears from the selection.
11. **Return to the agent and try a test server that fails to start.** Ask for the news again. Does the answer say that the search was missing?

**To say then:** are the lines on what was put in worth their room on the card? Should such a call ask again after all?

## Left out

- **Pages that refused DuckDuckGo's server** (four of seven, "403 Forbidden"). It gives them as ordinary results, and the answer did not name them. That is the server's and the model's.
- **The agent said "confirmed" without opening the two files.** It saw their names and the main text. That is the model's own judgement, and a rule for it would cost every run a sentence.
- **Notion dropped the top heading and wrote one `[3]` as `\[3\]`.** That is Notion's form.
- **Nine questions in one run.** Each tool of the server asks once, by the user's own setting. **Allow for This Run** by server instead of by tool could be weighed on its own.
- **Skills taken from an MCP server into Tureen's library.** Not a fault but a feature. It needs a look at whether MCP has a standard for it first.

## Risks

- **A new form for braces is one more rule for a model.** One that does not know it still has a wrong handle put in, which is why WP-451 stands beside WP-450.
- **Text that holds `{{=text#1}}` today** would change as it is sent. None is expected, but the source and the recipes are searched for it.
- **Two readers of handles could drift apart:** the executor and the window's **Open as Chat**. Hence one reading for all in WP-450.
- **The measurement in WP-454 costs money and may show nothing to gain.** Its runs are capped, and its smaller half stands without it.
- **More handles (WP-455) move the numbers** that recipes and models count by.
- **One answer for several calls (WP-461) is given faster and read less.** Hence a line for each call, and no joining of what asks every time.
- **A folder suggested too wide (WP-460)** would show a server more than it needs. Hence the environment's own folder and nothing above it.
- **A tool can change behaviour without changing its definition (WP-463).** A fingerprint detects changes to the published definition alone. The confirmation must make clear that the user is trusting the program, and that a read-only designation cannot prevent writes or network requests.

## Related

- [Development plan](README.md), [step 6](step-6.md) (the MCP client and `find_tools`), [step 12](step-12.md) (results that fit), [step 13](step-13.md) (skills), [step 16](step-16.md) (signing in to an MCP server), [step 21](step-21.md) (the prompt cache), [step 23](step-23.md) (projects).
