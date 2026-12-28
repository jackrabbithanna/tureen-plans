# Step 20: diagrams

Begun as a plan on 2026-12-27. This page cuts step 20 of the [development plan](README.md) into packages, WP-394 to WP-403. **Nothing of the product is built.** WP-394, a measurement, is done. The build waits for the user's word. The next number is WP-404.

It takes up the first half of row F8 of the [package proposals](package-proposals.md): "A Mermaid or Graphviz diagram", which needed "a renderer that needs no network".

| Part | What it holds |
| --- | --- |
| [What the user asked for](#what-the-user-asked-for) | The step, in a few lines |
| [Decided on 2026-12-27](#decided-on-2026-12-27) | What the user decided |
| [What was found](#what-was-found) | Mermaid 13, the runtimes, and what a large model writes |
| [What the source has today](#what-the-source-has-today) | What the packages build on |
| [How it is built](#how-it-is-built) | The lead's proposals, which stand unless the user objects |
| [The packages](#the-packages) | WP-394 to WP-403 |
| [Stop and look](#stop-and-look) | What the user tries, and decides, before WP-401 |
| [Later, perhaps](#later-perhaps) | What is left out |
| [Risks](#risks) | What may go wrong |

## What the user asked for

- Diagrams as a tool of the agent, made entirely on this computer and offline.
- Definitions in text, which a model writes and revises easily.
- Drawn natively by GTK, with no embedded browser.
- Diagrams that are kept and versioned, and develop along with an agent's plan.
- Export into a project's documentation.

## Decided on 2026-12-27

| # | Decided |
| --- | --- |
| 1 | **librsvg draws the diagrams,** on screen and to files, on GNOME 50 and 51 alike. |
| 2 | **GNOME 50 is the oldest supported.** The lead reads this as the floor: the Flatpak stays on the GNOME 51 runtime. |
| 3 | **Every type is supported and six are taught:** flowchart, sequence, class, state, ER and AgentFlow. |
| 4 | **Diagrams are made for large models first.** The lead reads this as said of this step. A small model may still use them. |
| 5 | **A diagram lives in plans and replies first. Named diagrams with a history of their own are planned for,** with a stop and look before that package is developed. |
| 6 | **Into documentation goes a Mermaid block by default,** in a Markdown file, with SVG or PNG by choice. |
| 7 | **The source is not edited in the window.** Perhaps in a second phase. |
| 8 | **Tureen draws AgentFlow diagrams itself,** from a saved agent or a finished run, with no model asked. |
| 9 | **OpenAI's Sol 6.2 is the model to test with,** for about $5, and more if needed. |

## What was found

### Mermaid 13 and the runtimes

**Mermaid 13.0.0** came out on 2026-12-16, under the MIT licence. It is [a rewrite with no DOM](https://github.com/mermaid-js/mermaid/releases/tag/mermaid%4013.0.0) and no third-party runtime dependencies. The same source gives the same bytes. It writes SVG and also plain text.

Tried on this machine (ARM), in the GNOME runtimes with the network off. The scripts are in `/var/tmp/tureen-step20/probe/`.

| Question | GNOME 51 | GNOME 50 |
| --- | --- | --- |
| JavaScriptCore 6.0 in the runtime | 2.54.4 | 2.52.5 |
| `mermaid.min.js` loads with no additions | Yes, 0.6 s | Yes, 0.5 s |
| It makes the SVG of eight types: flowchart, sequence, class, state, ER, Gantt, pie, mind map | Yes | Yes, the same bytes |
| librsvg draws them rightly | Yes | Yes |
| `Gtk.Svg` draws them rightly | Yes, with two workarounds | **No:** lines between boxes are missing |
| `Gtk.SvgWidget` | Yes | Not there; new in GTK 4.24 |

- **Speed:** the first diagram of a type took 22 to 81 ms, the same one again 3 to 18 ms. A flowchart of 1,000 nodes took about half a second.
- **Memory:** the process grew from 27 MB to 90 MB on loading Mermaid, and to 120 MB after the eight types.
- **Size:** one file of 2.7 MB, 0.9 MB compressed. The engine is the runtime's own, so nothing else is bundled.
- **Diagram text could not loosen the settings:** neither the security level nor the output options. A `file:` link was removed, HTML was shown as written, and a source over 50,000 characters was refused.
- **Japanese, Russian, Arabic, Hindi and Korean labels** drew inside their boxes, in Adwaita Sans.

**What the drawing needs**

- `output.cssVariables: false`. With Mermaid's default, librsvg draws black boxes.
- Shadows off (`themeVariables.dropShadow: "none"`): a flowchart took 316 ms with them and 24 ms without.
- Widths for Adwaita Sans. Mermaid measures with a table for another font, so a long line of a class touches the edge of its box. Mermaid takes further font tables and has the tool that makes them.

**GNOME 49** has what the diagrams need, by its published records. Tureen itself does not run there: it needs libadwaita 1.9, and that runtime's support ended on 2026-10-18.

### What a large model writes

Measured as WP-394; [the results](../experiments/wp394/results.md).

- **Flowchart, class, state and ER need no teaching:** 24 of 24 drew at the first try.
- **Sequence needs one rule:** no semicolon in the text. Without it 1 of 6 drew, with it 6 of 6.
- **AgentFlow needs its syntax.** [AgentFlow](https://mermaid.js.org/syntax/agentflow.html) is new in version 12 (2026-09-10), and Sol 6.2 did not know it: it drew a flowchart instead. About 160 tokens of syntax were enough, with a rule not to use keywords such as `style` as ids.
- **Mermaid's error is enough to mend by.** All 11 faulty diagrams were right after one round.
- **Edits by passage work:** 6 of 6.

## What the source has today

Read on `step-19`. To be read again when a package starts.

- **A fenced block is drawn in one place,** `MarkdownView` (`src/markdown_view.py`). Chats, agents, Quick Ask and the plan window all use it. A `mermaid` block is shown as code today.
- **The plan document is already versioned Markdown** (`src/agent/plan_document.py`): 64 KiB a version, 50 versions, one passage changed at a time, compared block by block (`src/plan_compare.py`), commented on, approved and saved as Markdown. A Mermaid block in it gets all of that.
- **An equation falls back to its source** where it cannot be drawn (`MathBlock`), and librsvg already draws it (`src/math_render.py`).
- **The daemon starts a process in one place,** `reaper.spawn` (`src/engine/reaper.py`), and a test holds to that.
- **A chat has no system prompt of Tureen's.** So nothing can be taught there without adding one.

## How it is built

| | Matter | Proposed | Why |
| --- | --- | --- | --- |
| a | Language | Mermaid, pinned to 13.0.0 | Models know it, and GitHub and GitLab draw it in Markdown |
| b | Engine | Mermaid's own file in the runtime's JavaScriptCore | The original, with no new binary |
| c | Where it runs | One helper process of the daemon, with a deadline, ended when idle | A stuck diagram stops neither the daemon nor the window, and the memory comes back |
| d | What librsvg is given | Only Mermaid's own output, never an SVG a model or a site wrote | One source to trust |
| e | Colours | From the app's light and dark styles | Looks like the rest of Tureen |
| f | What is kept | The source. Pictures are made again when needed | Small, comparable, follows light and dark |
| g | JavaScriptCore missing in a native build | The source is shown as code | As for an equation |
| h | A faulty diagram | Never refused: the text is kept, and the model is told what is wrong | A plan must not be lost to a semicolon |

**Weighed and not proposed**

- **[naiad](https://docs.rs/crate/naiad/latest),** a Rust port of Mermaid 13: about 10 MB, first released on 2026-12-18. Worth another look if JavaScriptCore disappoints.
- **Graphviz:** not in the runtime, and only graphs.
- **WebKit:** the embedded browser the user does not want.
- **`Gtk.Svg` and `Gtk.SvgWidget`:** for when GNOME 51 becomes the oldest supported. Until then a diagram has no links, tooltips or focus inside it.

## The packages

| Package | What | Size |
| --- | --- | --- |
| [WP-394](#wp-394-what-a-large-model-writes) | What a large model writes. **Done 2026-12-27** | S |
| [WP-395](#wp-395-the-renderer) | The renderer | M to L |
| [WP-396](#wp-396-a-mermaid-block-drawn) | A Mermaid block drawn wherever Markdown is | M |
| [WP-397](#wp-397-a-diagram-at-full-size) | A diagram at full size | S to M |
| [WP-398](#wp-398-diagrams-in-the-plan) | Diagrams in the plan, and the skill that teaches them | M |
| [WP-399](#wp-399-into-the-projects-documentation) | Into the project's documentation | M |
| [WP-400](#wp-400-the-command-outside-clients-and-the-users-pages) | The command, outside clients and the user's pages | S to M |
| | **[Stop and look](#stop-and-look)** | |
| [WP-401](#wp-401-named-diagrams) | Named diagrams with a history of their own | M to L |
| [WP-402](#wp-402-tureen-draws-an-agent-and-a-run) | Tureen draws an agent and a run | M |
| [WP-403](#wp-403-the-pages-and-checks-of-the-second-part) | The pages and checks of the second part | S |

**Order.** As numbered. WP-396 needs WP-395; WP-397 to WP-400 need WP-396. WP-402 needs only WP-395 to WP-397, so it can still be built if the user drops WP-401.

**Moved from the first proposal:** documentation and the command now come before the stop, so that the user tries the whole of "plans and replies" there.

**Rules for every package**

- No network, and no model, is used to draw a diagram.
- New strings are translated in all 14 catalogues.
- A real check uses `gpt-6.2-sol` with invented prompts, within about $5 for the step; $0.32 is spent.

### WP-394. What a large model writes

**Done 2026-12-27** by the lead: [the results](../experiments/wp394/results.md), summed up [above](#what-a-large-model-writes). No product code.

### WP-395. The renderer

- **What it builds:** the daemon turns a Mermaid source into an SVG, a text form and the diagram's type, or into an error with its line, column and mend.
- **The helper** (point c). A child started by `reaper.spawn` at the first diagram, which loads Mermaid once and answers one request at a time over its input and output. Proposed limits, constants and not settings:

| Limit | Proposed |
| --- | --- |
| One diagram | 10 s, then the helper is ended and the next request starts another |
| Idle | Ended after 60 s |
| Memory | Ended after a diagram that leaves it above 512 MB |
| Source | 50,000 characters, Mermaid's own limit |
| SVG | 4 MiB |

- **The call:** `diagrams/draw` with the source and light or dark, for the window, the command and the tools alike. A second form only checks. The latest results are kept in memory, by source and colours.
- **The settings** are Tureen's and fixed: strict security, no CSS variables, no shadows, Adwaita Sans with a font table of its own, and the app's colours.
- **Its own hint** beside Mermaid's error in the two cases WP-394 found: a semicolon on a faulty line of a sequence diagram, and a keyword used as an id.
- **The file** is kept unchanged in the source with its licence and origin, as the AG-UI schema is, and entered in `THIRD-PARTY-NOTICES` with the notices it carries.
- **To settle at the start:** Flathub's rules on a built JavaScript file; whether a limit on the helper's memory can be set by the system, since JavaScriptCore may reserve far more addresses than it uses; the package names on Debian and Fedora, for `development.md` and CI.
- **Tests:** a set of sources with their expected output, the six types and others; the errors; a request past its deadline, and the next one answered; a helper that dies; a source over the limit; text that tries to change the settings; no JavaScriptCore.
- **Done when,** proposed: the set gives the same bytes on GNOME 50 and 51, on ARM and x86; a request that never ends stops nothing else; no helper is left after a minute, nor when the daemon ends.

### WP-396. A Mermaid block, drawn

- **What it builds:** a `mermaid` block is a picture in chats, agents, Quick Ask and the plan window. One widget beside `MathBlock`.
- **While a reply streams** the block is shown as code, and drawn once its fence closes.
- **Its buttons:** Show Source, Copy Source, **Save As…** (SVG, PNG or the Mermaid text), and from WP-397 Open.
- **Size:** its own, shrunk to the width of the text where it is wider.
- **A faulty diagram** is shown as code, with what is wrong and at which line in a line below it.
- **Drawn off the main thread.** Larger diagrams took up to 172 ms here. The place is held, so that the text does not jump.
- **Light and dark:** drawn again when the style changes, the old picture standing until then.
- **For a screen reader:** the diagram's title and its text form.
- **What it must keep:** every other code block as it is; the scroll position of a long session; copying and exporting a reply as Markdown.
- **Tests:** a block in pieces as it streams; a fault; the change of style; a window closed while drawing; the buttons clicked in a window; twenty diagrams in one session.
- **Done when,** proposed: a scripted reply with each of the six types is drawn in a chat, an agent, Quick Ask and the plan window, and the window never waits for a drawing.

### WP-397. A diagram at full size

- **What it builds:** **Open** shows the diagram in a window of its own, with zoom, **Fit**, and moving by dragging, scrolling and the keyboard.
- **Sharp at every zoom:** the visible part is drawn again, never a stretched picture.
- **Beside it, on request,** the source and the text form.
- **Save As…** as in the block.
- **Tests:** zoom by button, wheel and key; a flowchart of 1,000 nodes; Escape; the focus back at the block.
- **Done when,** proposed: a diagram far larger than the screen can be read whole with the mouse alone and with the keyboard alone.

### WP-398. Diagrams in the plan

- **The tool tells the model.** `write_plan`'s description gains a sentence: a fenced `mermaid` block is drawn for the person. Its result names each faulty diagram with its line, error and hint. The version is kept either way (point h). Only blocks that are new or changed are checked.
- **The skill.** A built-in skill, `tureen-diagrams`: which type suits what, the rule on ids, and a page for each of the six types, read when wanted. By WP-394 four of the pages can be short. The sequence page has the rule on semicolons, and the AgentFlow page has the syntax. **Each rule stands with its own type;** given to all, the one on quotes did harm.
- **When to draw one:** a sentence in the skill, so that plans do not fill with decoration: where parts call one another, steps branch or states change.
- **The plan window:** a changed diagram is compared as two pictures and as source; a comment can be made on a diagram as on a passage.
- **What it must keep:** the plan's bounds, versions, approval and passages.
- **Tests:** a faulty block named in the result, and the version kept; an unchanged faulty block not named again; no JavaScriptCore; the skill found, loaded and listed; a compared diagram in the window.
- **Real check:** Sol 6.2 plans a small invented project, draws two types and revises one three times by passage; an AgentFlow diagram with the skill loaded.
- **Done when,** proposed: in the real check every faulty diagram is mended by the model with no word from the person.

### WP-399. Into the project's documentation

- **A Mermaid block in a Markdown file,** the default (decision 6): the agent writes it with the file tools it has. New: the result of writing a `.md` file names its faulty diagrams, as `write_plan` does.
- **An SVG or PNG file:** a new tool, `export_diagram`, with the source and a path in the working folder. It goes under the usual file permissions, is listed among the run's changes and can be put back.
- **For the person,** saving a plan gains a choice: diagrams as Mermaid text, or as SVG or PNG files beside the document, linked from it.
- **Advice the tool gives the model:** SVG for AgentFlow, since a site with an older Mermaid may not draw it. Whether GitHub and GitLab do is looked up at the start.
- **The files:** light colours by default, a background that can be read on a dark page, PNG at twice the size, the diagram's title as the alternative text.
- **Tests:** a path outside the folder; a file that exists; putting it back; the three choices of saving, and their links.
- **Done when,** proposed: a saved plan with three diagrams opens in another Markdown viewer with its pictures.

### WP-400. The command, outside clients and the user's pages

- **The command:** `tureen diagram FILE` prints the text form; an option writes an SVG or PNG file, another only checks, with a status for scripts. It reads standard input too.
- **Outside MCP clients:** one read-only tool that checks a source and gives its text form and picture.
- **The user's pages:** a new page on diagrams; what changed in the pages on agents, chats, the command line, the MCP server and skills; in `development.md` the native packages and how Mermaid is updated.
- **The set's last checks:** both architectures in CI, and the real checks of WP-398 and WP-399 once more on the finished set.
- **Done when,** proposed: the link check is clean and every command on the pages has been run.

## Stop and look

**After WP-400, before WP-401 is developed** (decision 5).

**To try**

1. Ask a chat for a sequence diagram, and an agent for a plan with one. Open it, zoom, save it.
2. Ask the agent to change the diagram in the plan, and compare the two versions.
3. Have it write a Markdown page with a diagram into a project, and look at the page on GitHub.
4. Switch between light and dark.

**To decide**

1. **Are named diagrams still wanted,** once the plan's own versions have been tried?
2. **Where does one belong:** to a session, as the plan does, or to a project folder, so that a later session finds it? Proposed: to the session first.
3. **Does a chat have the tool too,** or agents alone? Proposed: agents first.
4. **May a sub-agent draw one?** Proposed: yes, into its parent's session, under its own name.

### WP-401. Named diagrams

**Cut in full only after the stop.** As planned today:

- **The tool,** `draw_diagram`: a name, a title and the source; or a name and a passage to change, as `write_plan` has it. The model reads the version's number and any fault.
- **The store:** each diagram with its versions, 50 at most, kept with the run that wrote each, by the rules of the plan document. A new version of the database.
- **The window:** the session's diagrams listed in the agent's tab, each with its versions compared as pictures and as source.
- **With the plan:** a plan can show a named diagram by its name, always at its newest version. Proposed: an approved plan keeps the version it was approved with.
- **A later run** is told the names and titles, not the sources.

### WP-402. Tureen draws an agent and a run

- **What it builds** (decision 8): an AgentFlow diagram written by Tureen, with no model asked.
- **From a saved agent:** the agent with its model, its tools, its MCP servers as connectors, and the agents it may start.
- **From a finished run:** the first agent and its sub-agents as containers, the tools each used with how often, what failed, and how it ended.
- **Where:** **Show as Diagram** in the menu of a saved agent and at a finished run. It opens the window of WP-397, with **Save As…**.
- **Names only.** A diagram is made to be shared, so it holds no prompt, task text, path or result.
- **The ids are Tureen's own** (`a1`, `t1`), so that no name can be a keyword. Labels are escaped.
- **A large run** is drawn in a shorter form: equal sub-agents joined with their count.
- **Tests:** names such as `style` and `end`, with quotes, brackets and other scripts; a run with 60 sub-agents; a stopped run; an agent with nothing; no text of the run in the source.
- **Done when,** proposed: every built-in agent and a real run with three sub-agents draw without a fault.

### WP-403. The pages and checks of the second part

- The user's pages for WP-401 and WP-402, both architectures in CI, and a last real check with Sol 6.2: a named diagram revised over three runs.

## Later, perhaps

- **Editing the source in the window** (decision 7).
- **Links, tooltips and focus inside a diagram,** with `Gtk.SvgWidget`, once GNOME 51 is the oldest supported.
- **Teaching in chats.** A chat has no system prompt of Tureen's, so its model writes what it knows. By WP-394 that is enough for four of the six types; AgentFlow is not among them.

## Risks

- **Mermaid 13 is eleven days old.** It is pinned, and the set of WP-395 shows what an update changes.
- **GitHub and GitLab choose their own Mermaid version.** Syntax new in 12 or 13 may not draw there.
- **Some layouts are not tidy.** Arrows cross the titles of containers in AgentFlow. That is Mermaid's to mend.
- **Flathub's rules** on a built JavaScript file were not checked.
- **One model was measured,** three to six times a case.
- **Not tried:** x86, a screen reader, and the types beyond the 22 drawn in the first trials.

## Related

- [Development plan](README.md), [package proposals](package-proposals.md), [WP-394's results](../experiments/wp394/results.md), [step 14](step-14.md) (the plan document, its window and comments), [step 19](step-19.md).
