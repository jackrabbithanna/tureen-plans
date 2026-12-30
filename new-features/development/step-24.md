# Step 24: outside tools, mended after Notion

Begun as a plan on 2026-12-29. This page cuts step 24 of the [development plan](README.md) into packages, WP-450 to WP-457. **Nothing is built.** It waits until [step 23](step-23.md) is done, by the user's word. The numbers begin at WP-450 by the user's word, so that WP-445 to WP-449 are free for what step 23 may still need. The next number after this step is WP-458.

It follows from the first real work with a hosted MCP server: two agent runs in one session on 2026-12-29, in which an agent copied the skill `tureen-tools` into Notion.

| Part | What it holds |
| --- | --- |
| [What the user asked for](#what-the-user-asked-for) | The step, in a few lines |
| [What was found](#what-was-found) | The two runs, and each fault with its package |
| [To decide](#to-decide) | Four questions for the user, each with a proposal |
| [What the source has today](#what-the-source-has-today) | What the packages build on |
| [The packages](#the-packages) | WP-450 to WP-457, in build order |
| [Stop and look](#stop-and-look) | What the user tries |
| [Left out](#left-out) | What was seen and gets no package |
| [Risks](#risks) | What may go wrong |

## What the user asked for

- **A review of the two runs:** "analyze the behavior of Tureen".
- **This page:** "a packages planning document for fixes for all the found issues".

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

**What worked:** the sign-in and its connection opened again after a pause, the limit of 40 outside tools, the approvals, the plan carried from run 1 to run 2, and a refused call that the agent could recover from.

## To decide

The proposals stand unless the user objects.

| # | Question | Proposal |
| --- | --- | --- |
| 1 | **How does a model write braces that stay?** | **`{{=text#1}}` becomes `{{text#1}}`.** One `=` is taken away, so `{{==text#1}}` gives `{{=text#1}}`. A backslash is the usual way, but in JSON it must be doubled, which small models get wrong. |
| 2 | **Should a write to an outside server that has a handle in it always ask,** also where **Always Allow** or **Allow for This Run** holds? | **No.** It is said on the card and in the result. Asking again would stop the ordinary use of handles. |
| 3 | **Is the agent told the names of tools that are switched off, or only how many there are?** | **Only how many, by server.** The names are the server's words, and there can be hundreds. |
| 4 | **May a found tool be called through one fixed tool** instead of joining the list, if WP-454's measurement shows that this alone keeps the cache? | **Decided after the measurement.** It changes what a call looks like to the model. |

## What the source has today

- **Handles:** `tools/handles.py`. `IN_TEXT` matches `{{kind#n}}` with a path; `resolve_text` replaces each in every string of the arguments. Nothing escapes one. What is put in is not read again.
- **Where it is called:** `Executor._check` and `Executor._arguments`. Both leave out a tool marked `as_written`: `notify`, the diagram tool, and those for memory and collections. A recipe's filled call (`Written.filled`) is left out too.
- **Who else reads `IN_TEXT`:** `agent/recipe.py`, `agent/saving.py`, `tools/collections.py`, and `widgets/agent_view.py`, which puts the texts in when a call is opened as a tab.
- **What the model is told:** the last paragraph of `RULES` in `agent/loop.py`, and the built-in skill `tureen-tools`. Neither names a way to write the braces themselves.
- **An outside result:** `tools/mcp.py` makes the text the summary and `structuredContent` the structured value. `tools/executor.py` gives the summary with the structured value after it. The MCP specification asks servers to send both, so most servers with an output schema will do as Notion does.
- **`find_tools`:** `tools/finding.py`. BM25 over the name, title and description as one text, the names counted twice, at most 5 matches. A long description lowers the score of a match in the name.
- **Found tools:** `ToolSet.offering` takes them off the held list, so each appears at its place in the registry's order, in the middle of the tools sent.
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
| [WP-456](#wp-456-tools-that-are-switched-off) | The agent is told that a server has tools switched off | S |
| | **[Stop and look](#stop-and-look)** | |
| [WP-457](#wp-457-the-pages-and-the-last-checks) | The user's pages, the skill and the last checks | S |

**Why this order.** WP-450 and WP-451 come first because they protect what is written to somebody's workspace. The rest saves tokens and time.

**What needs what.** WP-451 needs WP-450. WP-455 is best after both, since a skill's text passed by its handle needs no escaping. The others stand alone.

**Rules for every package**

- **A sentence of the user's pages that a package makes false is put right in that package.** WP-457 reads the pages whole.
- Tests are run as [How the tests are run](README.md#how-the-tests-are-run-since-2026-12-24) has it.
- **No test talks to Notion.** A scripted server has the shape of its answers: text equal to the structured value, and more than 40 tools with long descriptions. The definitions are made up, not copied.

### WP-450. Braces that stay as written

- **`{{=text#1}}` in a text argument becomes `{{text#1}}`,** with or without a path, in one pass with the handles (question 1). It looks nothing up, so it works for a handle that is not there.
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

### WP-451. What was put in is said

- **Each handle put into a call's text is kept with the call:** its name, its path, and how many characters went in. Not the text, which the artifact holds.
- **On the approval card:** "Puts in text#3 (7,744 characters)", one line for each, above the arguments. A click opens the stored text. What the card shows of the arguments today is read as the package starts.
- **In the timeline's step,** the same lines, also where nothing was asked.
- **The model reads it too,** for a call to an outside server: one line after the result, such as "text#3 (7,744 characters) was put in for {{text#3}}". So an agent that meant the braces sees its mistake and can mend the page.
- **Tureen's own tools give the model no such line.** There a handle is nearly always meant, and the line would cost tokens in every chain.
- **It does not ask again** (question 2).
- **A large text is not hidden by a small screen:** the lines are above the part of the card that scrolls.
- **Tests:** none, one and many handles; the same handle twice; one with a path; a call that needs no answer; a call answered after a restart; a refused call; a sub-agent's call; a call in a chat; the line in an outside result and not in one of Tureen's own; an old run, whose steps say nothing.
- **Triggers:** `tool`, `string`, `page`.

### WP-452. An outside result given once

- **Where a server's one text part is the JSON of its `structuredContent`,** the model reads the value once, with the handle's line. Else both are given, as today: a text that says something of its own is kept.
- **"The same" is compared as JSON,** with the order of an object's keys left aside. `1` and `true` are not the same, which a plain comparison in Python would say they are.
- **The text is parsed only up to a bound,** set as the package starts.
- **The handle stays,** and `{{text#1.title}}` reaches into it as today. For a result too large to give, only one artifact is stored, where today there can be two.
- **What the result limit measures** is the one copy, so more of a long result fits.
- **The call's record keeps what the window needs.** The step looks as it does today.
- **Tests:** the same value with other spacing and another order of keys; `1` against `true`; a number written two ways; text that differs; two text parts; an image beside them; a result too large, read on with `read_result`; an error result; a structured value with no text; a result of an old run read again.
- **Triggers:** `tool`.

### WP-453. A tool's own name first

- **A query that holds a tool's name gives that tool first,** whatever its description: the name as the model calls it (`Notion__notion-create-pages`), the server's own (`notion-create-pages`), or that without a beginning all of the server's tools share (`create-pages`). Several names in one query give each, in the order asked.
- **The name is scored apart from the description,** so that a long description no longer lowers a match in the name. "create pages" should then find `notion-create-pages` before `notion-create-folder`.
- **What is left keeps its order** by the same words as today.
- **Where more matched than are given,** the result says how many, so that the model asks again and does not conclude that there is no such tool.
- **Tests:** the run's own five queries over 66 made-up tools with descriptions of the same lengths; each form of the name; a name in capitals; six names with a limit of five; a name that two servers have; a query with no name in it, against today's order; a tool of a server left out of the run, not found.
- **Triggers:** `tool`.

### WP-454. Found tools and the cache

**First a measurement, of one to three cheap runs for each way,** on the models of the [provider test servers](../../../documentation/model-updates.md) the user has keys for. The host's current documentation on caching and on tools is read before anything is concluded. Three ways are compared with today's:

| Way | What it does | What is not known |
| --- | --- | --- |
| A | **Found tools go last,** in the order they were found | Whether a host keeps any of the cache when the list of tools grows at its end. The tools may stand before the conversation, and then all of that is still lost. |
| B | **The list never changes.** A found tool is called through one fixed tool of Tureen's, with its name and arguments | Whether models fill in arguments well when the schema stands only in a result (question 4) |
| C | **The host's own way** to add tools later, where it has one | Which hosts have it, and in what form |

- **What is measured:** tokens cached and written after each search, the calls that fail, and the cost of the whole run.
- **Whatever the way, a definition is given once.** Where the tool joins the list, the search's result gives its name and one line. Where it does not, the result gives the definition whole.
- **The policy stays the same.** A call is asked about, recorded and shown as the outside tool's own, by its server and name, also in way B.
- **Tools once found stay found** for the rest of the run, as today. Whether they should for the session's next run is weighed here too: run 2 of a session begins with none.
- **To look at on the way:** 5.8 s passed between the end of a reply and the start of its second `find_tools` call, with nothing asked. The log does not say why.
- **If no way is better,** only the doubled definition goes, and the page says what was measured.
- **Tests:** the list of tools sent before and after a search, in its order; two searches; the same tool found twice; a restart between a search and the call; a summary between them; a sub-agent's own finds; a model with a small context; under way B, a refusal, an approval and a rule for the outside tool.
- **Triggers:** `tool`, `string`; `page` if what the user sees changes.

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

### WP-456. Tools that are switched off

- **One line for the agent,** for each server in the run that has accepted tools the user switched off: "The server Notion has 62 more tools that are switched off. If the task needs one, say so: the user can switch it on in the Tools panel." The number alone (question 3).
- **Where it stands:** beside the words on outside tools in the system prompt, so that it does not change within a run and costs the cache nothing.
- **Only what the user can switch on.** Tools not yet accepted are told apart: they are accepted in Preferences. Tools that cannot be read are not counted.
- **Not in a run that an outside client starts,** which must not learn how Tureen is set up.
- **A chat says it too,** where the server marks tools as read only and some are off.
- **What Is Sent** ([WP-444](step-23.md#wp-444-what-instructions-are-sent)) shows the line as a part of its own, or in the part on tools.
- **Tests:** none off, some, all; a tool not accepted; a server left out of the run; two servers; an outside client's run; a sub-agent; a tool switched on between two runs.
- **Triggers:** `string`, `page`.

### WP-457. The pages and the last checks

- **The user's pages:** `agents.md`, `tool-calling.md`, `mcp-client.md` and `recipes.md`, on the braces, on what was put in, and on many tools.
- **The skill `tureen-tools`** is read whole: the new form, and that `find_tools` takes a name.
- **The run again,** with a scripted server, as one test: the skill copied with its files and compared, no call to another model on the way, and no search repeated.
- **The figures again** on the real Notion server, beside those [above](#what-was-found). This is the user's to run.
- **CI green on both architectures.**

## Stop and look

After WP-456, on the native build, signed in to Notion:

1. **Switch on four Notion tools and ask for the same task.** Expected: the agent says that Notion has more tools, switched off, and where to switch them on.
2. **Switch them all on and ask again,** in a new session. Expected: no question about **Generate Text**, and fewer searches than five.
3. **Compare the copy in Notion with the skill.** Are the braces right? Are both files unchanged?
4. **Have an agent put a stored result into a Notion page.** Does the card make plain what goes in?
5. **Look at the run's tokens.** Fewer than 1,155,583? How many came from the cache?

**To say then:** are the lines on what was put in worth their room on the card? Should such a call ask again after all?

## Left out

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

## Related

- [Development plan](README.md), [step 6](step-6.md) (the MCP client and `find_tools`), [step 12](step-12.md) (results that fit), [step 13](step-13.md) (skills), [step 16](step-16.md) (signing in to an MCP server), [step 21](step-21.md) (the prompt cache), [step 23](step-23.md) (projects).
