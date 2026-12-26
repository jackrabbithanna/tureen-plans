# Step 17: documents in and out: the library for outside clients, other servers' resources and prompts, and more to come

Begun on 2026-12-26. This page cuts step 17 of the [development plan](README.md) into packages. **The step is open:** the user is choosing for it from the [package proposals](package-proposals.md), one row at a time. So far: row D5's documents (WP-361 to WP-365), all of row D2 (WP-366 to WP-369), two parts of row D6 (WP-370 and WP-371), and one tool of row B15 (WP-372). The next number is WP-373. **Nothing is built.** It is built after step 16, at the user's word.

| Part | What it holds |
| --- | --- |
| [What step 17 is](#what-step-17-is) | The step, in a few lines |
| [What the source has today](#what-the-source-has-today) | What the packages build on |
| [Decided on 2026-12-26](#decided-on-2026-12-26) | What the user decided |
| [Proposed by the lead and not asked](#proposed-by-the-lead-and-not-asked) | Defaults the user has not decided |
| [The packages](#the-packages) | WP-361 to WP-372 |
| [Stop and look](#stop-and-look) | What the user tries at the end |
| [Left out of this step](#left-out-of-this-step) | What was weighed and is not built |

---

## What step 17 is

- **An outside client opens a document of the library,** and not only the passages a search finds in it.
- **It sees only the collections the person shares,** in listing, searching and reading alike. None is shared to begin with.
- **Tureen's own agents get the same tool.** Today they too can search a collection and never open what they found.
- **Nothing in the library is changed by a client.**
- **Other servers' resources and prompts are used in Tureen:** an agent opens a resource, a person attaches one, saves one to a collection, or takes a prompt into the message.
- **An agent adds to a collection,** asking each time unless the person allows it for the run.
- **A model's reply inside a tool's call is shown as it is written.**
- **An agent can send the person a desktop notification** in the middle of its work.

## What the source has today

Read by the lead on 2026-12-26, on `step-14` at `dfa10b5`, with WP-360 under way in the working tree. To be read again at each package's start.

**The server** (`src/mcp/server.py`)

- **Tools:** eight of Tureen's own, and three more while an agent is allowed (WP-359).
- **Resources:** `resources/read` gives back a session's own artifacts, by `tureen:artifact/<id>`. `resources/list` and `resources/templates/list` are always empty, and the newer form says so with a hint of an hour, public.
- **A resource read is no run.** It leaves no record in the Activity window and counts against no limit.
- **A process Tureen started** (a marked connection) may list the tools and call none. `_read` does not look at the mark itself.

**The collections, as a client meets them** (`src/tools/tureen.py`)

- **Every collection is open to every client.** `list_models` with the kind `collections` lists them all, and `search_collection` searches any.
- **A name that is wrong is answered with the names that are right:** "There is no collection named …. The collections are: …".
- **A hit** holds its document's id, title, pages and text. The store also knows the character a passage starts at (`search_knowledge`), and `_hit` leaves it out.

**The library** (`src/knowledge_store.py`, `src/engine/library.py`)

- **A document is its extracted text,** with the place of each page of a PDF, up to 5 million characters. The file it came from is not kept. An image document keeps its image as PNG, with a caption as its text.
- **A document may be in several collections,** or in none.
- **`knowledge_document` reads the whole text** for whatever piece is asked. `document_page` pages a collection's documents without their text.

**What there is to follow**

- **Reading by pages:** `read_result` (`_page_of`: a page held to what the model reads, ended at a line, saying the offset to go on from), and `read` for a PDF (`pages`, "3" or "1-5").
- **A list on the MCP Clients page:** `mcp_server.tools` and `mcp_server.agents`, a setting each, the window's to set, read at each request.
- **An output schema:** the registry takes and checks one; no tool of Tureen's own declares one. A tool that does loses `_tureen`, the note and the handle that a client giving its model the object alone would miss (`_structured`, `_schema_of`; mended after [step 5's trial](step-5.md)).

**Other servers, as Tureen uses them** (`src/mcp/client.py`, `src/tools/mcp.py`; for WP-366 to WP-369)

- **The tools alone.** What a server says it can do is kept as its connection opens (`capabilities`), "read, not yet used".
- **A link to a resource** in a tool's result is told to the model as "linked a resource, not fetched". A text resource given whole becomes a `text` artifact; a binary one is described and dropped.
- **A list of tools is read by pages,** kept while it is fresh, and read again when the server says it changed: the pattern for two more lists.
- **What a person attaches** is an image in every chat and, in a chat, a PDF, which goes as its text to a model that reads none (`pdf_text`). There is no attached text of any other kind, and **the agent's message field has no attach button**.
- **The `/` list** (`src/widgets/skill_completion.py`) is the agent tab's alone and offers skills. A name taken stays in the message, and the engine takes it off as the run starts.

**Adding to the library** (`src/knowledge_service.py`, `src/knowledge_store.py`; for WP-369 and WP-370)

- **`import_document`** saves a document and its place in a collection, then prepares its embeddings by a job. A text the library holds already is used again and not stored twice.
- **A collection is searched only when every document in it is ready.** One that waits, or that failed, stops the search of all of it.
- **A document's origin** is kept for web pages the person imported, and for nothing else.

**What a running tool shows** (`src/tools/executor.py`, `_progress`; for WP-371)

- **A command's output is drawn as it comes,** its latest part in place of the one before. The output of any tool but the OS tools is left out there.
- **`generate_text` reads its reply piece by piece** and tells nobody until the end.

**Notifications** (`src/notifications.py`, `src/window_notices.py`; for WP-372)

- **Two are sent today:** a run waits for an answer, and a run or a reply finished. Each has its switch, and each offers **Open**, which opens the session, and nothing that answers.
- **The window sends them while one is attached, and the daemon when none is** (`Sender`), by the desktop's own service, the portal or the classic one, inside the Flatpak and out.
- **A model's words in one** are cleaned (`plain`) and cut to 200 characters.

## Decided on 2026-12-26

| # | Decided | In the user's words |
| --- | --- | --- |
| 1 | **The documents are the first feature taken from row D5.** Recipes for clients and lists for each client are not in it ([below](#left-out-of-this-step)). | "I'm thinking about \"1. Documents\" as the primary feature would like to add." |
| 2 | **Sharing governs searching too,** as well as listing and reading. | "Yes I like your recommendations for the 4 decisions." |
| 3 | **Nothing is shared to begin with,** as with the models. A client that searches today finds nothing until the person shares a collection. The release will be 1.0.0 and is not out, so this is the time. | The same |
| 4 | **Reading does not ask,** as searching does not: sharing the collection is the permission. The page says that a client may send the text on to its own model's company. | The same |
| 5 | **Reading only.** A client adds, changes and deletes nothing. | The same |
| 6 | **An agent that a client starts** (WP-359) sees the shared collections alone, since its answer goes to the client. The same agent may so find less than when the person starts it. | "yes to both." |
| 7 | **A person's own agent has `read_document` by default,** in every collection, as it has `search_collection`. A saved agent or a recipe that names its tools does not get it until it is added. | The same |
| 8 | **All four parts of row D2:** an agent opens a server's resources, a person attaches one, a server's prompts are offered in the composer, and a resource is saved to a collection. | "Let's do all 4 in D2" |
| 9 | **Of row D6, adding to collections and live text in a tool's card.** `compare` and `converse` are left out. | "happy to leave those out." |
| 10 | **Adding to a collection asks every time to begin with,** and the card can allow it for the run. | "go with recommendation with an option to allow once for run." |
| 11 | **Adding is for the person's own agents,** by the recommendation taken with point 10. An outside client still reads only (point 5), and so does an agent that a client starts. | The same |
| 12 | **Of row B15, `notify` alone.** Opening files and links and the clipboard, read or set, are left. | "Notify only for now" |

## Proposed by the lead and not asked

| | Matter | Proposed |
| --- | --- | --- |
| A | An agent that a client starts (WP-359) | Settled: [point 6](#decided-on-2026-12-26) |
| B | A document in no shared collection, or in none at all | Answered as one that does not exist, in the same words |
| C | A document in two collections, one of them shared | May be read. The answer names the shared collection and says nothing of the other |
| D | A new collection, and a copy made with new settings | Not shared |
| E | Taking a collection back | Holds from the next request. What a session was already given stays under its handles until the session is deleted |
| F | A resource read by a client | Made as a run of `read_document` in the client's session, so that the Activity window shows it and the limit of calls counts it. With the tool switched off, no document is served as a resource either |
| G | How a person's own agent has the tool | Settled: [point 7](#decided-on-2026-12-26) |
| H | A page of a document | Stored as `text#n`, as a fetched page is, so that `{{text#n}}` hands it to another model |
| I | The settings file | Carries the list by the collections' ids, as it does the allowed agents, and another computer refuses it in words |
| J | Resources and prompts of a server | One switch for each server, off to begin with, on its page in Preferences |
| K | Whether opening a resource asks | As a read-only tool of that server does: by the server's trust level |
| L | Which address may be opened | One the server listed, one its template makes, or one it linked, and asked of that server alone. Tureen never opens a `https://` or `file://` address of a resource itself |
| M | A prompt taken | Its text is put in the message field, to read and change. It is never sent by itself |
| N | An attached resource | A copy, taken as it is attached. It does not change when the server's does |
| O | A resource in an agent's message | Named by its server and address, for the agent to open with WP-366's tool, since that field takes no attachments |
| P | Rules for adding | "For this run" covers the same tool and the same collection. No "always" is offered, and `approval.write` set to never ask does not lift the question |
| Q | Agents without the two adding tools | Chats, an agent that a client starts, and a run that plans first |
| R | A model that reasons, in a live card | "Thinking…" and the time, and never the reasoning's text |
| S | Whether `notify` asks | No. A switch in Preferences, **An agent sends a message**, on to begin with; off, the tool is not offered |
| T | How often | One in 30 seconds and ten in a run. One more is refused in words, and the run goes on |
| U | Who has it | The person's own agents and their recipes. Not a chat, a sub-agent, or an agent that a client starts |
| V | When the person is looking at the session already | Nothing is sent, and the agent is told so |

## The packages

| Package | What | Size |
| --- | --- | --- |
| [WP-361](#wp-361-collections-shared-with-outside-clients) | Collections shared with outside clients | M |
| [WP-362](#wp-362-a-document-read-by-a-tool) | A document read, by a tool | M |
| [WP-363](#wp-363-documents-as-resources) | Documents as resources | M |
| [WP-364](#wp-364-output-schemas) | Output schemas for the two tools | S |
| [WP-366](#wp-366-an-agent-opens-a-servers-resources) | An agent opens a server's resources | M |
| [WP-367](#wp-367-a-servers-resource-attached) | A server's resource attached | M |
| [WP-368](#wp-368-a-servers-prompts-in-the-composer) | A server's prompts in the composer | M |
| [WP-369](#wp-369-a-resource-saved-to-a-collection) | A resource saved to a collection | S |
| [WP-370](#wp-370-an-agent-adds-to-a-collection) | An agent adds to a collection | M |
| [WP-371](#wp-371-live-text-in-a-tools-card) | Live text in a tool's card | S to M |
| [WP-372](#wp-372-an-agent-sends-a-notification) | An agent sends a notification | S |
| [WP-365](#wp-365-the-real-check-and-the-users-pages) | The real check and the user's pages, **last** | M |
| | **[Stop and look](#stop-and-look)** | |

**Order:** as numbered, but WP-365, which is last, and which grew from S to M as the step did. Sharing is first so that no commit lets a client read a whole document that nobody shared. WP-363 can be dropped or put off: WP-362 gives most of what a client gains. WP-364 needs WP-362 alone. WP-366 is before WP-367 and WP-368, which use its calls and its switch; WP-369 needs WP-367. WP-370 is better after WP-362, so that an agent can read back what it added. WP-371 and WP-372 need none.

**Needs of step 16:** WP-360, whose **Agents** list on the **MCP Clients** page and whose engine check of the setting are the pattern for WP-361.

**Safety, for every package.** [Step 10's rules](step-10.md#the-packages), whole: never Tureen's real data folder, database or keyring; a scripted server throughout, a real one only at WP-365; tests as [How the tests are run](README.md#how-the-tests-are-run-since-2026-12-24) has it and no more, the whole suite in CI; a new or changed string is translated in all 14 catalogues.

### WP-361. Collections shared with outside clients

- **What it builds:** the setting `mcp_server.collections`, a list of collections' ids, empty to begin with, the window's alone to set; and on the **MCP Clients** page a group **Collections**, a switch for each, with its number of documents.
- **The words of the group** say what sharing gives: a client may search it and read its documents whole, and may send what it reads to its own model's company.
- **What it governs,** for a run of the profile `mcp`, an agent's that a client started among them (point 6): `list_models` with the kind `collections`, and `search_collection`. One place answers "which collections may this run see?", and WP-362 and WP-363 ask it too.
- **An unshared collection does not exist to a client.** The refusal of a wrong name lists the shared names alone; two collections of one name are told apart only where both are shared.
- **With none shared,** the answer says so and where the person shares one, as `OUTSIDE_MODELS` does for the models.
- **A collection deleted** is passed over, and its id goes at the next change of the list.
- **What it must keep:** the window, a command, and an agent of the person's own see every collection, as today.
- **Tests.** `test_mcp_policy`, `test_mcp_tools`, `test_tureen_tools`, `test_mcp_agent_runs`, `test_settings_store`, `test_settings_file`, `test_settings_import`, the Preferences page's, `test_i18n`.
- **Done when,** proposed: a scripted client lists and searches a shared collection by both forms of the protocol; one not shared is, by its name and by its id, answered as one that does not exist, and its name is in no answer; a switch turned off holds from the next call.

### WP-362. A document read, by a tool

- **What it builds:** `read_document`, a tool of Tureen's own, of the class Read. For outside clients, Tureen's agents, recipes and `tureen tools call`.
- **What it takes:**
  - `document`, an id from a search's hit or a list, or a title. A title that fits more than one is answered with their ids.
  - `pages`, "3" or "1-5", for a document that has pages, or `offset` and `limit` in characters. Not both.
  - `collection` with no `document`: its documents, a page at a time, each with its id, title, characters and pages.
- **What it gives:** the text asked for, held to what the calling model reads of one result; where it stands in the whole; how to go on; and the web address of a document that came from one.
- **An image document** gives its image and its caption, stored as `image#n`. A model that cannot see images gets the caption and is told so. To a client, an image above 1 MiB goes as a link, as today.
- **From a hit to its place:** a hit of `search_collection` gains `offset`, the character its passage starts at, and the tool's description says how to open the document there.
- **In the store:** a read of a piece by `substr`, so that a page of a long document does not load all of it; the search of a title within the collections a run may see.
- **What it must keep:** a document is quoted as the person's material and never as instructions, as passages are; `{{passages#n}}` gives the same text as before.
- **Lists kept by hand:** a new tool of Tureen's own is in many (the tools' table on the server's page and the words "eight tools", the read-only list of `test_mcp_server`, the default tools, the tool views). The brief names them.
- **Tests.** `test_tureen_tools`, `test_knowledge`, `test_mcp_server`, `test_mcp_tools`, `test_mcp_agent_runs`, `test_agent_loop`, `test_tool_registry`, `test_mcp_documentation`.
- **Done when,** proposed: a document of several pages of results is read to its end with no character lost or given twice; pages 3 to 5 of a PDF's document are those pages; a client reads a document of a shared collection and not one of another; an agent goes from a hit to the text around it.

### WP-363. Documents as resources

- **What it builds,** on the server alone:
  - `resources/list`: the shared collections, `tureen:collection/<id>`. Not the documents, which may be thousands.
  - `resources/templates/list`: `tureen:collection/{id}` and `tureen:document/{id}`, each with a way to ask for the next part.
  - `resources/read` of a collection: its documents by title and address, in parts. Of a document: its text, or its image.
  - Each hit of `search_collection` and each document `read_document` lists links to its document.
- **A long document** gives its first part, 100,000 characters (**proposed**), and the address of the next.
- **Recorded and limited** as F has it.
- **A process Tureen's agent started** reads no document and no collection so, and sees none listed.
- **The caching hints change.** `resources/list` becomes a minute and private, and so does a read of a document or a collection: sharing is taken back, and a web page's document is fetched again. An artifact keeps its day.
- **What it must keep:** a `tureen:artifact/` link reads as before; an address of a document not shared is not found, as each form of the protocol says it; no subscription and no notice of a change is claimed.
- **Before it is built:** which clients show resources, and whether their models can open them, is looked up. The [survey](../mcp-server.md#which-form-clients-send-e3) asked only which form each client speaks. If few do, the package is put to the user again.
- **Tests.** `test_mcp_server`, `test_mcp_http`, `test_mcp_tools`, the conformance suite's `resources-*` and `caching` scenarios.
- **Done when,** proposed: a scripted client finds a shared collection, reads its list, opens a document and goes on to its second part, by both forms and both ways; each read is in the Activity window.

### WP-364. Output schemas

- **What it builds:** an output schema for `search_collection` and `read_document`, so that a client can check and use the object without reading the words.
- **`_tureen` stays:** each schema has it as an optional member, and the server adds it wherever the schema has room for it, in place of today's rule that a tool with a schema goes without.
- **What it must keep:** the words and the object of every other tool; an outside server's tool, whose own schema is not touched.
- **Tests.** `test_tool_registry`, `test_mcp_server`, `test_mcp_tools`: every kind of answer of the two tools, held to its schema, with `_tureen` and without.
- **Done when,** proposed: a search with hits, one with none, a page, a list and an image each fit their schema in both forms, and the handle is still in the object.

### WP-366. An agent opens a server's resources

- **What it builds in the client:** `resources/list`, `resources/templates/list` and `resources/read`, in both forms of the protocol, asked only of a server that says it has them. The lists are kept and read again as the tools' are, with a most of their own.
- **The switch** (J), a column of the server's row, so a step of the schema.
- **What it builds for an agent:** `read_resource`, one tool for all servers:
  - `server` alone lists what it offers, by name, address and kind, searched by `query`;
  - `server` and `uri` opens one. Its text is stored as `text#n` and given a page at a time, an image as `image#n`; anything else is described.
- **A link in a tool's result** now says how to open it, where the server's switch is on.
- **Offered only** in a run that has a server with the switch on, so that no other run pays for its definition.
- **What it must keep:** a resource's words are the server's, cleaned and never instructions; an address holding a user or a password is not shown; a result is held to the server's limits of size and time; Tureen's own MCP server offers this tool to no client; a server signed out is said as WP-358 has it.
- **Tests.** `test_mcp_client_forms`, `test_mcp_client_http`, `test_mcp_client_stdio`, `test_mcp_servers`, `test_mcp_servers_page`, `test_agent_loop`, `test_tool_registry`, the conformance suite's client scenarios.
- **Done when,** proposed: an agent calls a scripted server's tool, is given a link and opens it, by both forms and both ways of reaching a server; with the switch off nothing is asked of the server; an address the server never gave is refused before it is sent.

### WP-367. A server's resource attached

- **What it builds:** beside the attach button of a chat, **From a Server…**: the servers with the switch on, their resources, a search, a preview, and a template's blanks as a small form.
- **What is attached:** a text, an image or a PDF. A PDF and an image go as today's do. **A text is a new kind of attachment,** drawn with its name, its server and its size, and sent as a PDF's text is.
- **In an agent's message** the same dialog puts the resource's name and address in the text (O).
- **What it must keep:** the copy is sent again with later turns and nothing is asked of the server then; the size of an attached text is counted before sending; Run Again, an edit, a draft and an export hold it.
- **Tests.** `test_library_calls`, `test_agent_view`, and the chat input's and the PDF text's own; which they are is read at the package's start.
- **Done when,** proposed: a scripted server's text and image are attached, sent, and there after a restart with the server gone; a resource too large is refused in words before it is sent.

### WP-368. A server's prompts in the composer

- **What it builds:** `prompts/list` and `prompts/get` in the client, under WP-366's switch; and the prompts in the `/` list, as `server:prompt` with the server's description, in the agent tab beside the skills and in a chat, which has the list for the first time.
- **A prompt with arguments** opens a small form, the required ones marked. Suggestions for a value (MCP's completion) are asked of a server that has them.
- **What is put in the field:** the prompt's text in place of the `/` word (M). Where a prompt holds several messages, those of the user are joined and any of an assistant are labelled as such. Images and resources in it are attached where the field takes them, and otherwise left out and named.
- **How it differs from a skill:** a skill's name stays in the message and the engine loads it; a prompt is gone once taken, and what is sent is what the person sees.
- **What it must keep:** a skill's name works as before, a server's prompt cannot take its place, and characters a person would not see are shown or refused, as in an imported recipe; a prompt the server is slow to give can be given up.
- **Tests.** `test_skill_by_name`, `test_agent_view`, `test_mcp_client_forms`, the chat input's own.
- **Done when,** proposed: a scripted prompt with two arguments is taken in a chat and in the agent tab, changed, and sent as changed; nothing is sent by taking it.

### WP-369. A resource saved to a collection

- **What it builds:** **Save to Collection…** in WP-367's dialog and on a resource attached to a message. It opens the library's own import, with its review, its choice of a collection and its limits.
- **Where it came from** is kept with the document, the server's name and the address, and shown where a web page's address is. This is the record WP-370 uses too, so a step of the schema.
- **Not brought up to date by itself:** no **Fetch Again** in this step.
- **Tests.** `test_library_calls`, `test_knowledge`, `test_collections`, `test_web_import`.
- **Done when,** proposed: a resource is saved, found by a search, and its document says which server it came from; the same text saved twice is one document.

### WP-370. An agent adds to a collection

- **What it builds,** two tools of the class Write, for the person's own agents and their recipes:
  - `create_collection`: a name, and an embedding model or, by default, the one of the newest collection. With no collection and no model named, it says what to give.
  - `add_to_collection`: the collection, a title, and **one** of a text, a stored result (`{"ref": "text#2"}`, a fetched page or an opened resource among them) or a file by its path in the run's folders, a PDF among them.
- **The question** (point 10) names the collection, the title, the size, where the text came from, and the embedding model and its host. Where that host is paid or on the internet the card says so, and a paid one is held to the rules for paid hosts too. **Allow for This Run** is offered (P).
- **It waits until the document is ready to be searched.** Where preparing it fails, the document is taken out of the collection again, so that one bad page does not stop the search of all the rest, and the agent is told why.
- **Where it came from:** the run, the agent, and the page's address or the file's path. The address is read from the run's own record of the result, not from what the model says of it. The document's page shows it, with a way to the session.
- **What it must keep:** nothing is replaced, renamed, taken out or deleted by an agent; a path is held to the folders and the guarded files as `read` is; the import's limits; neither tool is listed to or taken from an outside client.
- **Why it asks at all:** a page saved once is found by later searches in other sessions. What an agent saves is the one thing of a run that outlives it unseen, so the origin is shown wherever a passage is.
- **Tests.** `test_tureen_tools`, `test_tool_policy`, `test_tool_executor`, `test_knowledge`, `test_collections`, `test_agent_loop`, `test_mcp_tools`, `test_i18n`.
- **Done when,** proposed: an agent on a scripted host fetches a page, adds it after one yes, and finds it by a search in the same run; allowed for the run, a second page is not asked about and another collection is; a refusal, and a failed embedding, leave the collection as it was.

### WP-371. Live text in a tool's card

- **What it builds:** the reply of the model that `generate_text` asks, in the call's card as it is written, by the way a command's output takes: its latest part, in place of the one before, held to the same size and the same pace.
- **While it reasons** the card says so (R). A reply held to a schema is shown as the JSON it is.
- **Several at once** are each in their own card.
- **What it must keep:** what the calling model reads is the result alone, as before; an outside client is told a count and no text (C15); an outside server's tool still shows its message and no output; a stopped call keeps the part last shown.
- **Measured first:** how much a long reply adds to the run's log at that pace, since each part is an event.
- **Tests.** `test_tool_executor`, `test_tureen_tools`, `test_timeline`, `test_mcp_server`.
- **Done when,** proposed: a scripted slow reply is seen growing in an agent's timeline and in a chat's, two at once each in its own card, and the finished card is as it is today.

### WP-372. An agent sends a notification

- **What it builds:** `notify`, a tool that takes `message`, one or two sentences, and an optional short `title`. "Tell me when the tests pass, then carry on."
- **What the person sees:** a notification that names the agent and says it is the agent's message, with **Open**, which opens the session. No other button, no link and no picture.
- **How it is sent:** as today's two are, by the window or by the daemon, so it works with the window closed.
- **What the agent is told:** that it was sent, or why not: too soon, too many, the person is looking at the session, or no service to send by. Never that it was read.
- **The tool's description** says what it is for: something the person would want to know before the run ends. The end of the run and a question are told already.
- **What it must keep:** the message is cleaned as a model's words are; it cannot look like Tureen's own question or its notice of a finished run, nor take the place of one; the two switches of today mean what they mean; a withdrawn or repeated notice of the run's own is not touched.
- **Lists kept by hand:** the `notify.*` settings are counted three in places (what a settings file applies at once is one). The brief names them.
- **Tests.** `test_notifications`, `test_agent_loop`, `test_tool_registry`, `test_mcp_server`, `test_settings_import`, `test_preferences`, `test_i18n`.
- **Done when,** proposed: a scripted agent sends one with the window open on another session, one with the window closed, and none while its own session is in view; the eleventh is refused and the run still ends well; with the switch off the tool is not in the request.

### WP-365. The real check and the user's pages

Built last, whatever its number.


- **The pages:** [MCP server](../../../documentation/mcp-server.md), whose opening promise ("a client can list things and search") is written anew, with **Collections** under what outside clients may use, the new tool, and what a client's company may be sent; [Knowledge](../../../documentation/knowledge.md), on sharing a collection; [Agents](../../../documentation/agents.md), the new tools and the live text; [MCP servers](../../../documentation/mcp-client.md), whose "Not built yet" names resources and prompts; [Chats](../../../documentation/chats.md), the new attachment and the `/` list; the settings file's page.
- **The real check, by the lead:** Claude Code on a scratch library, never the person's own, by `tureen mcp` and over HTTP: a search, the document opened at the passage, a long one read on, an image, a collection taken back in the middle. One of Tureen's own agents on a small local model, from a question to the page that answers it; then one that fetches a page, saves it and finds it again. A published server with resources and prompts, one that needs no account, and Tureen's own server as another Tureen would see it.
- **Tests.** `test_mcp_documentation`, and the other documentation tests a changed page is held by.

## Stop and look

The user's, after WP-365. It holds at least:

1. The **Collections** group on the **MCP Clients** page: its words, and whether it is plain that nothing is shared yet.
2. A client of the user's own, before anything is shared and after.
3. A document opened from a search, by that client and by an agent in the window.
4. The client's reads in the Activity window.
5. A collection taken back while the client is connected.
6. A server's switch for resources and prompts, a resource attached to a chat, and one an agent opens.
7. A server's prompt taken in a chat and in the agent tab, and the `/` list with skills and prompts together.
8. The card that asks before an agent adds to a collection, allowed once and for the run, and the document's origin in the library.
9. Live text in a card, and how it reads with several at once.
10. A notification from an agent, with the window open on something else and with it closed, on GNOME itself: a notice was once taken as sent there and not seen ([step 8](step-8.md)).

## Left out of this step

| | Matter | Why |
| --- | --- | --- |
| 1 | Recipes as prompts, or a tool that runs one | Row D5's second part, not taken now. A prompt is run by the client's own model, so a recipe's models, limits and check would not hold; a tool `run_recipe` would keep them, and is large |
| 2 | Models, tools and limits for each client | Row D5's fourth part, not taken now. A client's name is what it says it is, and HTTP has one token for all, so a list for each guards against accidents and no more until each has a token |
| 3 | Output schemas for the other tools | `generate_text`'s shape depends on the schema a caller gives, and `list_models` has one for each kind. When a client needs one |
| 4 | A client adding to or changing the library | Decisions 5 and 11 |
| 5 | The file a document came from | Tureen does not keep it |
| 6 | Subscriptions, and notices of a changed list | When a client needs them |
| 7 | `compare` and `converse` as tools | Decision 9. An agent asks several models with `generate_text` and with sub-agents already |
| 8 | An agent renaming, replacing or deleting in the library | The person does it in the window |
| 9 | A saved resource brought up to date, and notices of a resource that changed | When wanted |
| 10 | Text files of the person's own attached to a chat | WP-367 makes the kind of attachment; offering it for any file is a small package of its own, not asked |
| 11 | An agent opening files and links | Decision 12. An address can carry data out where a command has no network, and some files are programs |
| 12 | An agent using the clipboard | Decision 12. It often holds passwords, and on Wayland it can generally be read only by a window in focus |

## Related

- [Development plan](README.md), [step 5](step-5.md) (the MCP server), [step 16](step-16.md), [package proposals](package-proposals.md), [agent brief](agent-brief.md), [lead prompt](lead-prompt.md).
- [MCP server](../mcp-server.md), [the user's page on it](../../../documentation/mcp-server.md), [Knowledge](../../../documentation/knowledge.md).
