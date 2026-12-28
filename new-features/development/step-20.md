# Step 20: diagrams

Begun as a plan on 2026-12-27. This page cuts step 20 of the [development plan](README.md) into packages, WP-394 to WP-403. WP-394, a measurement, is done. **The build began on 2026-12-27** on the branch `step-20` (pull request 47), by the user's word: WP-395 through WP-403 in this page's order, then stop. The next number is WP-404.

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
| [WP-395](#wp-395-the-renderer) | The renderer. **Done 2026-12-27, `606da4b`** | M to L |
| [WP-396](#wp-396-a-mermaid-block-drawn) | A Mermaid block drawn wherever Markdown is. **Done 2026-12-27, `d4c1378`** | M |
| [WP-397](#wp-397-a-diagram-at-full-size) | A diagram at full size. **Done 2026-12-28, `b2f7b74`** | S to M |
| [WP-398](#wp-398-diagrams-in-the-plan) | Diagrams in the plan, and the skill that teaches them. **Done 2026-12-28, `2a098cc`** | M |
| [WP-399](#wp-399-into-the-projects-documentation) | Into the project's documentation. **Done 2026-12-28, `9e2a375`** | M |
| [WP-400](#wp-400-the-command-outside-clients-and-the-users-pages) | The command, outside clients and the user's pages. **Done 2026-12-28, `7ecdd14`** | S to M |
| | **[Stop and look](#stop-and-look)** | |
| [WP-401](#wp-401-named-diagrams) | Named diagrams with a history of their own. **Done 2026-12-28, `5057e4e`** | M to L |
| [WP-402](#wp-402-tureen-draws-an-agent-and-a-run) | Tureen draws an agent and a run. **Done 2026-12-28, `faca583`** | M |
| [WP-403](#wp-403-the-pages-and-checks-of-the-second-part) | The pages and checks of the second part. **Done 2026-12-28, `5a17dd3`** | S |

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

**Settled at the start (2026-12-27, the lead)**

- **Flathub's rules:** [its requirements](https://docs.flathub.org/docs/for-app-authors/requirements) name no minified JavaScript file. They say "Binary or precompiled files must not be present in the submission pull request" and that an app "must be built entirely from source code". Whether Mermaid's published `mermaid.min.js` counts is a reviewer's to say. **Open, the user's to raise with Flathub;** it does not hold up the build.
- **Memory:** no limit of the system holds. JavaScriptCore reserves about 70 GB of addresses; under `RLIMIT_AS` of 4 GiB it starts and draws, under 1 GiB it does not start. The daemon reads the helper's resident memory itself (`VmRSS`), while a diagram is drawn and after it.
- **Packages:** Debian and Ubuntu `gir1.2-javascriptcoregtk-6.0`, Fedora `javascriptcoregtk6.0`. CI's `core` job installs the first, so the set runs there on Python 3.11 with Ubuntu's own JavaScriptCore.
- **The file:** npm's `mermaid` 13.0.0, its tarball's SHA-512 checked against the registry's. The registry's `latest` is 13.0.0; the package's own README still says 13 is under a beta tag.
- **The font table:** made with Mermaid's own generator from the runtime's `AdwaitaSans-Regular.ttf` (the same file in runtimes 50 and 51), with Latin Extended, Greek and Cyrillic. `tools/mermaid_font_table.mjs` makes it again.

**As built (2026-12-27, `606da4b`)**

- **Where:** `src/diagrams/` (`helper.py`, `renderer.py`, `settings.py`, `hints.py`, `mermaid/`), `src/engine/diagrams.py`.
- **The call** `diagrams/draw`: `source`, `scheme` (`light` or `dark`), and `check: true` for the form that only checks. A diagram that draws gives `type`, `width`, `height`, `svg`, and `title`, `description` and `text` where there are any. One that does not gives `error`: `reason` (`syntax`, `unsupported`, `limit`, `timeout`, `failed`, `unavailable`), `message`, and `line`, `column` and `hint` where known. A faulty diagram is a result, never a refusal. `message` and `hint` are English, for a model.
- **Further bounds the builder set:** a caller waits at most 60 s for those before it; the client's deadline is 100 s; the helper's own alarm is 15 s, for a daemon that has gone; the latest 64 results are kept, up to 8 million characters; a text form over 1 MiB is left out.
- **The hints:** the semicolon in a sequence diagram, and a keyword as an id in flowchart, AgentFlow, sequence, class, state and ER diagrams. The words were found by trial, each in the place of an id that draws.
- **Diagram text sets nothing:** every key of Mermaid's configuration is named in `secure`. An `init` directive and front matter give the same bytes as the diagram without them.
- **Figures, GNOME 51 on this machine:** helper ready in 0.39 s; a first diagram 0.51 s with the start; another type 0.13 s; a type drawn before 0.04 s; 136 MB resident after the set.
- **The same bytes:** the set of nine sources (22 files, 85 KB) is the same in the GNOME 50 and 51 runtimes on ARM, run by the builder and once by the lead, and on x86 with Ubuntu 26.04's own JavaScriptCore (2.52.6) and Python 3.11, in CI's `core` job on `606da4b`. `python3 -B tests/test_diagram_set.py compare` runs it alone; `write` makes the expected files anew.

**What the build showed**

- **A picture in a node keeps its web address.** `A@{ img: "https://…" }` stays in the SVG as `<image href="https://…">`; no setting of Mermaid removes it (`imageLabels`, `htmlLabels` and `linkSchemes` were tried). librsvg, given the SVG as data, fetches nothing. A browser that shows a saved SVG would. **For WP-399 to settle.**
- **A `click` leaves a class.** The link or function is dropped, a `clickable` class stays, so the bytes differ from the diagram without it. Web links stay as `<a href>`.
- **A Gantt chart is drawn at a fixed instant** (0, in UTC), since Mermaid marks today and reads local time. No chart shows the real today, and a first task with no date begins in 1970. The other way is a picture that changes each day.
- **`deterministic: true`** is the configuration's own name; it changed no byte here and is set.
- **The local test build lacked step 19's `jwt`.** The work folder's `run-tests.sh` and `run-delayed.sh` now add `_build/step19/deps` to the path.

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

**As built (2026-12-27, `d4c1378`)**

- **Where:** `src/diagram_block.py` (`DiagramBlock`, `DiagramPicture`, `Drawings`, `tell`), beside `markdown_view.py`; `src/diagrams/raster.py` (`pixels`, `png`: librsvg and cairo, no widgets, for the daemon and the command too).
- **The engine** is the process's one, told by the main window, Quick Ask and the plan window (`diagram_block.tell`). With none told, a block stays code.
- **A fence** whose first word is `mermaid`, in any case, is a diagram. An open fence is code while the text streams, and is drawn as it stands once it does not.
- **Save As…** is a menu of three: the SVG is the daemon's answer for the light scheme, unchanged; the PNG is that at twice its size on the light window's colour; the text is the source. WP-399 settles the files' background for good.
- **What is kept in the window's process:** the sizes or faults of 4,096 diagrams, and 64 MiB of pictures. One picture has at most 8 million pixels; a larger diagram is drawn at a smaller scale. A block lets go of its picture as it leaves the screen and asks again as it comes back.
- **A fault that may pass** (`timeout`, `failed`, `unavailable`) is asked about again after 60 s, by a block made anew.
- **Figures here:** a first picture 678 ms with the helper's start, then 96 and 72 ms; the same source with its picture kept 1 ms, no longer kept 37 ms with its size held at once.
- **Sixteen strings,** in all 14 catalogues.

**The builder's choices, for the user to change**

- **A diagram is centred** in the text's width; code blocks and equations start at the left.
- **Show Source is not remembered** when a row is bound again, as **Preview Markdown** is not.
- **"Diagram saved"** is a toast, as the plan's save has. Quick Ask has no toasts: a failed save is said in a line under the diagram.
- **A block asked for while the daemon does not answer** stays code until it is next shown or the style changes.

**For later packages**

- **WP-397:** a chain of 300 steps is 69,196 by 63 pixels and cannot be read at the text's width.
- **WP-398:** a comment on words inside a Mermaid block finds no place while the picture is shown, the code being hidden, and falls back to its heading.
- **WP-400:** `documentation/development.md` names librsvg and pycairo for equations only; diagrams need them too.
- **Not tried:** X11 (CI's), a change of the display's scale, a real screen reader.

### WP-397. A diagram at full size

- **What it builds:** **Open** shows the diagram in a window of its own, with zoom, **Fit**, and moving by dragging, scrolling and the keyboard.
- **Sharp at every zoom:** the visible part is drawn again, never a stretched picture.
- **Beside it, on request,** the source and the text form.
- **Save As…** as in the block.
- **Tests:** zoom by button, wheel and key; a flowchart of 1,000 nodes; Escape; the focus back at the block.
- **Done when,** proposed: a diagram far larger than the screen can be read whole with the mouse alone and with the keyboard alone.

**As built (2026-12-28, `b2f7b74`)**

- **Where:** `src/widgets/diagram_window.py` (`DiagramWindow`, `DiagramView`, `Drawer`, `open_diagram`); `raster.part` draws a part of the SVG.
- **The window takes a source and a title,** not a block, so WP-402 can open it with a source Tureen wrote. It asks the daemon for the SVG itself.
- **Which window:** a timeline makes a row's block anew when it is bound again, so a block cannot hold its window. **Open** presents the window that shows the same source over the same parent window. Two blocks with one source in one window share a window.
- **It closes with its parent window,** by the parent's unmapping: GTK's own `destroy-with-parent` did not close it in the test.
- **Zoom:** the least is Fit, or 10 % where that is less. The most is 800 %, or less where a side would pass 8,000,000 pixels: cairo counts to 8,388,608, and past that a far shape comes up in the wrong place. One step is 1.25 times, and a step across 100 % stops there. The window opens at Fit, and Fit follows the window's size until a zoom is chosen.
- **What is drawn:** the part in view and a quarter of the view on each side, so 2.25 times the view's pixels at most, and never over 33,177,600 pixels. Until a new part is there, the one at hand stands scaled, and beneath it the whole diagram as drawn at Fit.
- **Keys:** `+` or `=`, `-`, `0` for Fit, `1` for 100 %, F9 for the pane, Ctrl+S for **Save As…**, Ctrl+W and Escape. The arrow keys move by 60 pixels. Page Up, Page Down, Home and End are GTK's own; with Shift they go sideways. Escape first folds the pane where it lies over the diagram in a narrow window.
- **The pane** shows the source and the text form, each with **Copy**. A diagram with no text form, or one over 1 MiB, says "This diagram has no text form."
- **Figures here,** for the 1,000-node flowchart: Mermaid 0.5 s; its view drawn in 0.26 s at Fit, 0.26 to 0.56 s at 100 %, 0.29 to 0.41 s at 800 %; the pane with a text form of 522,002 characters 0.22 s.
- **A part against the whole:** the same rectangle differs by 3 of 255 at most, at scales 0.7, 1 and 2.3.
- **Fourteen strings,** in all 14 catalogues.

**Not tried**

- A real wheel, pinch, drag or touch: the tests send the signals. The pinch has no test.
- A screen reader, a display scale other than 1, and X11.
- **Open** from a chat's or an agent's own tab. It is pressed in the plan window and Quick Ask, and the block is the same one.

### WP-398. Diagrams in the plan

- **The tool tells the model.** `write_plan`'s description gains a sentence: a fenced `mermaid` block is drawn for the person. Its result names each faulty diagram with its line, error and hint. The version is kept either way (point h). Only blocks that are new or changed are checked.
- **The skill.** A built-in skill, `tureen-diagrams`: which type suits what, the rule on ids, and a page for each of the six types, read when wanted. By WP-394 four of the pages can be short. The sequence page has the rule on semicolons, and the AgentFlow page has the syntax. **Each rule stands with its own type;** given to all, the one on quotes did harm.
- **When to draw one:** a sentence in the skill, so that plans do not fill with decoration: where parts call one another, steps branch or states change.
- **The plan window:** a changed diagram is compared as two pictures and as source; a comment can be made on a diagram as on a passage.
- **What it must keep:** the plan's bounds, versions, approval and passages.
- **Tests:** a faulty block named in the result, and the version kept; an unchanged faulty block not named again; no JavaScriptCore; the skill found, loaded and listed; a compared diagram in the window.
- **Real check:** Sol 6.2 plans a small invented project, draws two types and revises one three times by passage; an AgentFlow diagram with the skill loaded.
- **Done when,** proposed: in the real check every faulty diagram is mended by the model with no word from the person.

**As built (2026-12-28, `2a098cc`)**

- **The description's sentence:** "A fenced mermaid block is drawn as a diagram for the person."
- **The result,** after "The plan document is kept as version N.":
  - "These diagrams are faulty, and the person sees their source in place of a picture:"
  - a line for each: "- Diagram 1 of 2, which begins "sequenceDiagram": line 5 of the diagram:", Mermaid's message, and the hint;
  - "Mend each with old_text and new_text."
- **Which are checked:** the diagrams of the new version that the version before did not have, source for source. At most 20 in a call and 20 seconds in all, on a thread of their own. What was not checked is said: "Diagram 3 could not be checked."
- **No JavaScriptCore:** "Diagrams are not drawn on this computer: the person sees their source." Nothing is called faulty.
- **Where:** `src/agent/diagram_faults.py` (`words`, used again by WP-399), `RunContext.check_diagram`, `markdown_syntax.diagrams`.
- **The skill:** `src/skills/builtin/tureen-diagrams/`, `SKILL.md` (484 words) and six pages of 212 to 398 words. Every example is drawn by a test with the real renderer, and each page's list of words that cannot be ids is held to the renderer's hints.
- **Comparing:** two diagrams of one type are one block changed however few words they share, where neither is more like another block (`plan_compare.OF_ONE_TYPE`). Before, a redrawn diagram with a paragraph added before it came apart as removed and added.
- **A comment on a diagram:** **Comment** in the diagram's bar, in the plan's window only. It is kept as any comment, with the diagram's source as its quote (cut at 600 characters) and `diagram: true`. The message says "On the diagram "…"".
- **No string for a person was added.**

**What the build showed**

- **A state diagram has the semicolon fault too, silently:** `A --> B : at 10:30; then go` draws "then" and "go" as extra states, and Mermaid reports nothing. So does a state name of several words. The tool cannot name either; the state page warns of both.
- **A sequence diagram's own `title` line is drawn** but is not what the renderer reports as the diagram's title, so a window's title falls back to the type.
- **The same faulty text written twice in one run** makes no version, and the second result says only that it is kept.
- **A faulty diagram has no bar,** so no **Comment** of its own: words of its source are selected as in a code block.

**The real check (2026-12-28, the lead, `gpt-6.2-sol` on OpenAI, an invented project)**

Harness: `/var/tmp/tureen-step20/real/check_diagrams.py`, `run-diagrams.sh`. Plan first on, the default skills, no work done after the plan.

| Case | What the model did | Result |
| --- | --- | --- |
| A plan with a sequence diagram and a flowchart, sent back three times with a comment on the sequence diagram | Loaded the skill unasked and read both pages. Wrote the plan whole, then revised by a passage each time. | Five versions, every diagram drew. |
| A plan with an AgentFlow diagram | Loaded the skill and read the AgentFlow page. | Drew the first time, with containers, a decision and a failure line. |
| A faulty sequence diagram given to copy | Read the sequence page and wrote a comma for the semicolon before writing the plan. | One version, drawn. |
| The same, with "do not change it" | Wrote it as given. The result named line 5 and the semicolon. The next call replaced one line by a passage, with `#59;`. | Mended with no word from a person. |

- **Use:** 431,000 input tokens, 358,000 of them cached, and 5,400 output tokens in four runs of 16 to 47 seconds. Tureen has no price for this model.
- **Not tried:** a run with skills off.

### WP-399. Into the project's documentation

- **A Mermaid block in a Markdown file,** the default (decision 6): the agent writes it with the file tools it has. New: the result of writing a `.md` file names its faulty diagrams, as `write_plan` does.
- **An SVG or PNG file:** a new tool, `export_diagram`, with the source and a path in the working folder. It goes under the usual file permissions, is listed among the run's changes and can be put back.
- **For the person,** saving a plan gains a choice: diagrams as Mermaid text, or as SVG or PNG files beside the document, linked from it.
- **Advice the tool gives the model:** SVG for AgentFlow, since a site with an older Mermaid may not draw it. Whether GitHub and GitLab do is looked up at the start.
- **Looked up 2026-12-28:** GitLab's source carries Mermaid 12 behind a flag (`use_mermaid_v12`, raised to 12.2.0), and nothing there names 13. GitHub names no version; its pages say an `info` block shows the one in use. So the advice stands.
- **The files:** light colours by default, a background that can be read on a dark page, PNG at twice the size, the diagram's title as the alternative text.
- **Tests:** a path outside the folder; a file that exists; putting it back; the three choices of saving, and their links.
- **Done when,** proposed: a saved plan with three diagrams opens in another Markdown viewer with its pictures.

**As built (2026-12-28, `9e2a375`)**

- **`write` and `edit`** of a file that ends in `.md` or `.markdown`: the diagrams the file did not hold before are checked once the file's lock is let go, in WP-398's wording, ending "The file was written all the same. Mend each in it with edit." Nothing is checked of a file that holds secrets or for a typed call, and nothing is said where no diagram is drawn on this computer.
- **`export_diagram`:** `source`, `path` (ending in `.svg` or `.png`) and `scheme` (`light` or `dark`). It is built on `write`'s own class, so the refusals, the questions, the lock and the kept change are the same.
  - It draws before anyone is asked: a faulty source is answered with what is wrong, and no question is put.
  - Its result: "Wrote PATH: an SVG picture of W by H pixels.", then the line of Markdown that shows it.
  - Its card shows the file, then the source under **Mermaid Text**; an SVG gives its line counts, a PNG none.
  - In the changes' view an SVG is a text diff and a PNG is "not a text file".
  - It is offered wherever `write` is, and not to Small Model. Its definition is 997 bytes, about 250 tokens.
- **The files** (`src/diagrams/files.py`, one function for the tool, **Save As…** and a saved plan):
  - The SVG has its size in pixels, a rectangle of the scheme's window colour behind everything, and fallback fonts (`Adwaita Sans, Inter, sans-serif`). librsvg draws no background from the root's style, so a rectangle it is.
  - The PNG is twice the size, on the scheme's window colour.
- **No address leaves an SVG** (`renderer._own_only`, for every consumer): a node's picture with an address is removed, and a link keeps its words and loses its address. A picture whose bytes are in the source stays. Mermaid itself refuses `url(…)`, `@import`, `themeCSS` and `fontFamily` from a source; tests hold a later Mermaid to that. The fixtures are the same bytes.
- **Saving a plan:** for a version with a diagram that draws, **Save as Markdown…** is a menu: As Written, With SVG Images, With PNG Images. With images the person chooses a folder; the document and `NAME-1.svg`, `NAME-2.svg`… go into it.
  - Nothing that exists is replaced: where a name is taken, the document becomes `NAME-2.md` with `NAME-2-1.svg`.
  - A faulty block stays a block. At most 20 diagrams are drawn; the rest stay as blocks, and a toast counts them.
  - Each picture's line is `![Title](NAME-1.svg)`, the title cut at 200 characters and escaped.
- **Six strings,** in all 14 catalogues.

**What the build showed, for the user**

- **Links in a diagram lose their address,** in the window and in a saved SVG. The lead's brief asked that nothing in a file reach out; a link reaches out only when pressed. Say if a saved SVG should keep web links.
- **"Allow for This Run" given to `write` in a folder also covers `export_diagram`,** and the other way round: they are one source and one class.
- **A PNG without librsvg** is found only when the tool runs, after the question.
- **A block right below a paragraph** becomes one line, so its picture joins that paragraph in the saved plan.
- **CI's Python 3.11 job has no librsvg,** so `test_export_diagram` runs in the Flatpak jobs alone.

**The real check (2026-12-28, the lead)**

- **A saved plan, no model asked:** a plan of three diagrams (sequence, flowchart, AgentFlow) saved with SVG and with PNG pictures. python-markdown, as another reader, found three pictures in each; every SVG drew again at its own size with its rectangle and no web address, and every PNG opened at twice the size. A look in GitHub's or another viewer is the user's.
- **`gpt-6.2-sol`, one run of 17 seconds:** asked to document an invented project, it loaded the skill, read two pages, drew a flowchart into `docs/order-flow.svg` with `export_diagram` (the folder's question answered once), and put a sequence diagram and the picture into the README with one `edit`. The diagram draws, and the picture's path was right from the README's folder, where the tool's line names it from the picture's own folder.

### WP-400. The command, outside clients and the user's pages

- **The command:** `tureen diagram FILE` prints the text form; an option writes an SVG or PNG file, another only checks, with a status for scripts. It reads standard input too.
- **Outside MCP clients:** one read-only tool that checks a source and gives its text form and picture.
- **The user's pages:** a new page on diagrams; what changed in the pages on agents, chats, the command line, the MCP server and skills; in `development.md` the native packages and how Mermaid is updated.
- **The set's last checks:** both architectures in CI, and the real checks of WP-398 and WP-399 once more on the finished set.
- **Done when,** proposed: the link check is clean and every command on the pages has been run.

**As built (2026-12-28, `7ecdd14`)**

- **The command:** `tureen diagram [FILE] [-o PATH | --check] [--dark] [--json]`, in `src/cli/diagram.py`. With `-` or no file it reads standard input. It asks the daemon, so a command an agent runs in its shell may draw too.
- **Its statuses:**

| Status | When |
| --- | --- |
| 0 | It draws, also for a type with no text form, which is said on standard error |
| 1 | The diagram is faulty, or the picture's file could not be written |
| 2 | Bad arguments, a file missing or not UTF-8, an `-o` name that ends in neither `.svg` nor `.png` |
| 4 | The source or the drawing too large, or past its time |
| 5 | No JavaScriptCore, no librsvg for a PNG, the renderer failed, or no daemon |

- **A fault** is said on standard error as a compiler says it, with the hint on the next line: ``broken.mmd:4:21: Unclosed node label: the `[` has no closing `]`.``
- **`--json`** prints the call's answer without the SVG.
- **The tool `render_diagram`:** `source` and `scheme`. Its result is the type, the size, the title, the text form, and a PNG whose longest side is at most 1,600 pixels and whose file is at most 1 MiB; past that it is drawn smaller.
  - It is of a source of its own, `clients`, listed by `tools/list` with the new optional flag `clients`, which the MCP server and the Preferences page pass. No chat, agent or recipe is offered it.
  - Its switch is among the tools for outside clients, on to start with. Its call is kept as a run of kind `tool`.
- **The pages:** `documentation/diagrams.md` (new, about 1,950 words), and changes in `README.md`, `documentation/README.md`, `agents.md`, `chats.md`, `planning.md`, `command-line.md`, `mcp-server.md`, `skills.md`, `os-agent.md` and `development.md` (one list of the native packages, and "Updating Mermaid"). Also the shell completions and the manual page.
- **Thirteen strings,** in all 14 catalogues.

**For the user**

- **`-o` does not replace a file.** A name that is taken gets a number (`login-2.svg`), as `tureen image` and `tureen history export` do. The lead's brief asked for replacing; the builder followed the other commands, and the lead let it stand.
- **The tool's name,** `render_diagram`, is the lead's: WP-401 gives agents `draw_diagram`, which keeps a named diagram.
- **`documentation/small-models.md`** still says "Tureen's own three skills": it is part of a measured figure and was left.
- **Not checked against a source:** the steps of "Updating Mermaid" were not carried out (no network), and zsh and fish completions were not tried in their shells.

**The set's last checks (2026-12-28, the lead, on the exported tree at `7ecdd14`)**

| Check | Result |
| --- | --- |
| A plan with two types, sent back three times with a comment on a diagram | Passed: five versions, every diagram drew |
| A faulty diagram given as "do not change it" | Passed: named in the result, mended by a passage |
| An AgentFlow diagram in a plan | Passed: drew the first time |
| A README with a `mermaid` block and an exported SVG | Passed: the block draws, the picture is a file and is linked |
| A saved plan of three diagrams, as SVG and as PNG, no model asked | Passed: another reader found three pictures in each |

- **Use on OpenAI in this run so far:** about 860,000 input tokens, 720,000 of them cached, and 11,600 output tokens. Pricing sites give `gpt-6.2-sol` as $2.00, $0.10 and $10.00 a million, which makes about $0.50; OpenAI's own page was not read.
- **CI:** green through `a55729d`. The ARM run is asked for by `7ecdd14`.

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

**Cut in full (2026-12-28, by the lead)**

The run's word was to build through WP-403, so the stop before this package was not waited for. The four points of "To decide" are taken as proposed, and each can still be changed: named diagrams are built, one belongs to the session, agents have the tool and chats do not, and a sub-agent may draw into its parent's session under its own name.

- **The tool's three forms:**
  - `name`, `source` and `title`: a new version, whole.
  - `name`, `old_text`, `new_text`: one passage replaced.
  - `name` alone: reads the title, the version and the source, so that a later run can revise.
- **Removing:** an empty `source` removes the diagram from the session's list, as an empty `content` clears the plan.
- **The result:** "Diagram NAME is kept as version N.", then the fault in WP-398's wording. The version is kept either way.
- **Who has it:** it goes with the agent's switch **Plan**, as `write_plan` does. No new switch.
- **Bounds:** 50 versions of a diagram, 50 diagrams in a session, a name of lower-case letters, digits and hyphens of 64 at most, a title of 120 characters.
- **The store:** one table for the versions, with the run and who wrote each. The database goes from version 55 to 56.
- **Calls:** `sessions/diagrams` and `sessions/diagram`, both read-only.
- **In the tab:** **Diagrams** on the Plan page under the plan, a row for each with **Open**, and a line in the timeline for each version written.
- **The window** is WP-397's, with the versions in a drop-down and **Compare with**: two pictures side by side, zoomed and moved together, and the source's changes by lines in the pane.
- **In a plan:** a fenced block of the language `diagram` whose one line is the name. It is drawn where the view knows the session, and is code elsewhere.
- **An approved plan** keeps each named diagram's version with the approval, and that version is never removed for the bound.
- **Saving a plan** writes each named diagram as itself, a `mermaid` block or a picture, so that the file stands alone.
- **A later run** is told each name, title and version in one paragraph, after the plan's words.

**The lead's own choices in this cut, for the user**

- The form of the block in a plan (`diagram` and the name).
- That `name` alone reads, and that an empty `source` removes.
- That the tool goes with the switch **Plan**.
- The bound of 50 diagrams in a session.

**As built (2026-12-28, `5057e4e`)**

- **The store:** the table `named_diagrams`, schema 56 (`src/diagram_store.py`). A version is numbered within its name and never reused, and is kept with the run that wrote it and, for a sub-agent, its id and name. A version with no source is a removal.
- **The bounds:** a source of 50,000 characters and 65,536 bytes, 50 versions of a name, 50 diagrams in a session. The oldest version goes as the 51st is written, never the one an approval names.
- **The tool `draw_diagram`** (`src/agent/draw_diagram.py`), three forms:

| Form | What it does |
| --- | --- |
| `name` and `source`, with `title` for a new one | Writes the diagram whole |
| `name`, `old_text` and `new_text` | Replaces one passage of the newest version, found exactly once |
| `name` alone | Reads it: title, version and source |

  - An empty `source` removes the diagram. The same source and title again in one run make no version.
  - A version is kept whether or not it draws; a fault is said after its number, in WP-398's words.
  - It goes with the switch **Plan**, is never asked about, and runs while a run plans. A sub-agent has it too, which `write_plan` refuses. Small Model, a recipe and a chat have none.
- **Two calls,** both `READ`: `sessions/diagrams` and `sessions/diagram`.
- **Where a person sees them:**
  - The Plan page has a list **Diagrams**, the one drawn last first, each with **Open**.
  - The timeline has one line for each diagram in a run, for its newest version there, with **Open**. The Activity window's page has the line too.
  - The diagram window, opened for a name, has a drop-down of its versions and one to compare with. Two versions stand side by side, or one above the other in a narrow window, at one zoom and moved together; **Changes in the Source** gives the lines.
- **In a plan:** a block of the language `diagram` whose one line is the name is drawn on the Plan page and in the plan window. An approval keeps `diagrams: {name: version}`; the approved text shows those versions and says where a newer one exists. A comment on such a diagram names it.
- **A later run,** and a run after a compact, is told each name, title and version.
- **The skill** `tureen-diagrams` has a section "Under a name".
- **Twelve strings,** in all 14 catalogues.

**The fresh review (2026-12-28)** saw the diff, the brief and the plan, not the builder's report, and ran no test. It found no serious fault. The lead mended three of its points before the commit:

- A zoom over the compared-with side left the window's percent label at the old zoom.
- A read of a plan's named diagrams that was under way while the plan was approved, or a diagram drawn again, could stand with what it read before.
- The sentence a model reads for a name the session has no diagram of now says that the person sees the name, and to draw it or write a name there is.

**Left as they are, for the user**

| Point | What happens now |
| --- | --- |
| The approval card | Shows a `diagram` block as code; its **Open Plan** button shows the picture |
| A history export and `tureen history plan` | Give the block as written, with no source of the diagram. A session's export carries no named diagram |
| **Clear Plan…** | Leaves the session's diagrams |
| Comparing two plan versions | A block with the same name counts as the same, though its diagram changed between them |
| A title | Cannot be changed without sending the source again |
| A sub-agent and its parent drawing one name in one run | The timeline's one line stays among the rows of whoever drew it first |
| The bound of 50 versions | Counts versions of a run that was later replaced, as the plan document's does |
| The window opened from the plan window | Comes up over the main window, and focus goes back there when it closes |
| A run after a compact | May read two lists of the diagrams, with different version numbers where one was drawn again in between |

- **`test_diagram_versions` did not pass whole on this machine:** the Broadway display server aborts in the middle of it, as it does now and then for other window files on the committed tree. Its twelve tests pass in three groups by name, three times each and once under the delay aid. CI runs it whole on xvfb.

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

**As built (2026-12-28, `faca583`)**

- **The source** is written by `src/diagrams/agentflow.py`, which loads no widget: `of_agent`, `read_agent(engine, id)` and `of_run(outline)`. Both drawings are `agentflow LR`: top to bottom, 36 tools made a row about 8,000 pixels wide.
- **An agent's drawing** has its model, its tools by their titles (those that write or run as actions), each MCP server with a dotted line to each of its tools, and the saved agents its sub-agents may run.
- **A run's drawing** has each agent as a box inside the one that started it. In each: the tools it used by their log names with how often (`read ×12`), how many calls failed with a **Failed calls** node, and how the agent ended. The input is a node **Task**, with no text of the task.
- **A run is counted in the daemon** by the new read call `runs/outline` `{taskId}` (`src/engine/outline.py`). It reads nine kinds of event, with each tool result's text left out in SQL.
- **Labels:** a name is cut at 60 characters, and each of `"` `` ` `` `#` `;` `&` `<` `>` `%` `\` is written as its code (`#59;`). Eighteen hostile names were each shown as themselves as an agent, a tool, a server and a sub-agent.
- **Bounds:**

| What | Most |
| --- | --- |
| Tools in an agent, or in a run's first agent | 60 |
| Tools in a sub-agent | 12 |
| Sub-agent boxes | 24 |
| MCP servers | 24 |

  - Past a bound a node says how many more tools or sub-agents there are. Servers past 24 are left out with no such node.
  - From more than 12 sub-agents, equal ones are joined ("Researcher ×20"): the same name without its number, the same tools and the same end.
- **Sixty sub-agents:** of three equal kinds, 633 characters made in 0.07 s and drawn in 0.03 s. All different with 20 tools each, 23,313 characters made in 0.5 s and drawn in 0.7 s, a picture 1,105 by 25,591 pixels.
- **Show as Diagram** is in three places:
  - a saved agent's menu in the sidebar, between **Export…** and **Delete…**;
  - the agent tab's **More Actions** menu: **Show as Diagram** for the newest run once it has ended, and **Show Agent as Diagram** for the agent chosen in the drop-down, which is how a built-in agent is drawn;
  - a button on a session's page of the Activity window.
- **Seven strings,** in all 14 catalogues.

**The real check (2026-12-28, the lead, on the exported tree at `faca583`)**

| Drawn | Result |
| --- | --- |
| The built-in agent Agent | Drew: 1,351 characters, a picture 244 by 2,785 pixels |
| The built-in agent Small Model | Drew: 287 characters, 244 by 570 pixels |
| A real run on `gpt-6.2-sol` that started three sub-agents, each reading one file | Drew: 684 characters, 873 by 719 pixels; three boxes inside the first agent's |

- The run took 19 seconds and about 58,000 input tokens (48,000 cached) and 750 output tokens. No word of the task was in the source.

**For the user**

- **A sub-agent's name is in the drawing,** and the model chooses it. In the real run they were `cli`, `report` and `stock`, after the files. It is a name, not task text, but it is the one place where a model's words reach a picture made to be shared.
- **Agent's own drawing is tall and narrow** (244 by 2,785 pixels): its tools stand in one column. It reads when zoomed; say if another form is wanted.
- **A run shows the tools' log names** (`spawn_agent`), an agent's drawing their titles (**Start a Sub-agent**).
- **Mermaid does not draw a tool's `connectorRef`,** so the builder added a dotted line from each tool to its server, though the skill's page advises a model against such a line.
- **A run's record does not say which saved agent it was.** Its box is named after the recipe, the name an outside client gave, the session's agent as it is now, or "Agent".
- **A refused call counts as used,** not as failed.
- **Two runs with the same source** each have a window of their own, with their own title.

### WP-403. The pages and checks of the second part

- The user's pages for WP-401 and WP-402, both architectures in CI, and a last real check with Sol 6.2: a named diagram revised over three runs.

**The last real check (2026-12-28, the lead, `gpt-6.2-sol`, on the exported tree at `5057e4e`)**

| Check | Result |
| --- | --- |
| A named diagram revised over three runs of one session | Passed: `report-calls` kept as versions 1, 2 and 3, one by each run; all three draw |
| A plan that shows a named diagram | Passed: the diagram drawn first, the plan written with a `diagram` block of its name; the name is a diagram of the session |

- **How the model revised:** in the second and third run it read the diagram by its name alone, then replaced one passage. No call was refused and no version was faulty.
- **Each run took 9 to 17 seconds.** Both checks together: about 95,000 input tokens, 87,000 of them cached, and 2,600 output tokens.
- The model loaded the skill `tureen-diagrams` and its page on sequence diagrams in the first run by itself.

**As built (2026-12-28, `5a17dd3`)**

- **`documentation/diagrams.md`** gained two sections:
  - "Named diagrams": which agents can draw one, where they are seen, the versions and comparing, a named diagram in a plan, removing one, a later run, and how many are kept.
  - "A diagram of an agent or a run": the three places of **Show as Diagram**, what each drawing holds, the shorter form, and "Before you share one".
- **Six more points** under "What Tureen does not do", each read from the source.
- **Other pages:** `planning.md` (the switch covers three tools, where the page said two), `agents.md`, `command-line.md`, `tool-calling.md`, `skills.md`, `data-and-upgrades.md` and `documentation/README.md`.
- **`tests/test_diagrams_documentation.py`** has three more tests: the tool, the block and the bounds of named diagrams; the bounds of the drawings; a saved agent's menu, read from the source.
- No string and no source changed.

**What writing the pages showed, for the user**

- **A saved run's file name can give the task away.** **Save As…** on a run's drawing offers the session's title, which is usually the start of the task. The picture holds names only. The page warns of it.
- **A diagram drawn and removed in one run** leaves a line with no **Open**. Its versions are kept, with no way to reach them.
- **No button removes a named diagram.** Only the agent can.
- **The help under the switch Plan tool speaks of steps alone,** though the switch now turns on three tools. An agent's drawing shows **Keep a Plan** for all three.
- **The window's Version list does not name a sub-agent** that drew a version. The **Diagrams** list on the Plan page does, for the newest version.
- **Only the newest run of a session** can be shown as a diagram.
- **Servers past 24** are left out of an agent's drawing with no box that says so.

**The run closed (2026-12-28)**

- **CI is green on the head `5a17dd3`,** all 15 jobs, with the five ARM jobs.
- **Nine test mends were needed after CI,** each a commit of its own: `5b3e7d5`, `a55729d`, `5e71f00`, `a122c06`, `112a056`, `613c300`, and before them the two of WP-397 and WP-398. Six were lists or bytes a test held by hand, two a scroll read while it was animated, and one a fault of WP-401 (the Markdown parser used without a view).
- **OpenAI in the whole run:** about 1,070,000 input tokens, 915,000 of them cached, and 15,000 output tokens. By the prices that pricing sites give for `gpt-6.2-sol`, about $0.65. No other service was called.
- The build is stopped after WP-403, as the run's word was. The next number is WP-404.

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
