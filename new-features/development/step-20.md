# Step 20: diagrams

Begun as a plan on 2026-12-27. This page is for step 20 of the [development plan](README.md). **It is a brainstorm: [four points are decided](#decided-on-2026-12-27), nothing is cut into numbered packages and no product code is written.** The proposals carry letters. They get WP numbers once the user has chosen, since [step 19](step-19.md) is still being built and holds the next number.

It takes up row F8 of the [package proposals](package-proposals.md): "A Mermaid or Graphviz diagram", which needed "a renderer that needs no network".

## What the user asked for

- Diagrams as a tool of the agent, made entirely on this computer and offline.
- Definitions in text, which a model writes and revises easily.
- Drawn natively by GTK, with no embedded browser. Perhaps Mermaid 13, JavaScriptCore and GTK's SVG widget.
- Small local models and advanced cloud models both able to use it.
- Diagrams that are kept and versioned, and develop along with an agent's plan.
- Export into a project's documentation.

## What was found on 2026-12-27

**Mermaid 13.0.0** came out on 2026-12-16, under the MIT licence. It is [a rewrite with no DOM](https://github.com/mermaid-js/mermaid/releases/tag/mermaid%4013.0.0) and no third-party runtime dependencies. The same source gives the same bytes. It writes SVG and also plain text.

**Tried on this machine** (ARM), in the GNOME runtimes with the network off. The scripts are in `/var/tmp/tureen-step20/probe/`.

| Question | GNOME 51 | GNOME 50 |
| --- | --- | --- |
| JavaScriptCore 6.0 in the runtime | 2.54.4 | 2.52.5 |
| `Gtk.Svg`, which draws an SVG | Yes (GTK 4.24.2) | Yes (GTK 4.22.4), with faults that rule it out |
| `Gtk.SvgWidget`, which adds links, focus and tooltips | Yes | No, new in GTK 4.24 |
| librsvg, which already draws Tureen's equations | Yes | Yes |
| `mermaid.min.js` loads with no shims | Yes, 0.6 s | Yes, 0.5 s |
| Mermaid makes the SVG of eight types: flowchart, sequence, class, state, ER, Gantt, pie, mind map | Yes | Yes, the same bytes |
| librsvg draws them rightly | Yes | Yes |
| `Gtk.Svg` draws them rightly | Yes, with the two changes below. 14 more types were then tried, 22 in all, on OpenGL and Vulkan too, and agree with librsvg | **No:** the lines between boxes are missing in flowcharts, class and state diagrams, and bold headings are out of place |

- **Speed:** the first diagram of a type took 22 to 81 ms, the same one again 3 to 18 ms. A flowchart of 1,000 nodes took about half a second.
- **Memory:** the process grew from 27 MB to 90 MB on loading Mermaid, and to 120 MB after the eight types.
- **Size:** one file of 2.7 MB, 0.9 MB compressed. The engine is the runtime's own, so nothing else is bundled.
- **Errors suit a small model.** A label with a bracket in it is answered with the line, the column and the mend: "to use brackets in a label, put it in quotes, e.g. `A["a (b)"]`".
- **Diagram text cannot loosen the settings.** It could not change the security level or the output options. A `file:` link was removed, HTML was shown as written, and a source over 50,000 characters was refused.
- **Japanese, Russian, Arabic, Hindi and Korean labels** drew inside their boxes, in Adwaita Sans.

**GNOME 49** (from its published records, not run) has all that diagrams with librsvg need: WebKitGTK 2.54.1, whose JavaScriptCore this is, and librsvg 2.61.4. It has GTK 4.20, so no `Gtk.Svg`. **Tureen itself does not run there:** it needs libadwaita 1.9 for `Adw.Sidebar`, its main sidebar, and GNOME 49 has 1.8. Its runtime has been out of support since 2026-10-18. So GNOME 50 is the oldest that matters.

**[AgentFlow](https://mermaid.js.org/syntax/agentflow.html)** is one of Mermaid's types, new in version 12: agents as containers, with tasks, tools, inputs, decisions, reference documents and actions as shapes of their own. It comes with Mermaid at no cost, and one drawn on GNOME 50 with librsvg came out right. Being new, it may be unknown to models and to sites with an older Mermaid; neither was tried. **An idea, for the user to say:** Tureen draws one itself from a saved agent or from a run and its sub-agents, with no model asked.

**What the drawing needs**

- **Both renderers: `output.cssVariables: false`.** With Mermaid's default, both draw black boxes.
- **`Gtk.Svg` on GNOME 51: no shadows.** It draws Mermaid's faint shadow solid black. `themeVariables.dropShadow: "none"` turns it off.
- **`Gtk.Svg` on GNOME 51: one text element for each line.** It does not centre the lines of a wrapped label. Splitting them, a few lines of code, gave the same picture as librsvg.
- **Widths for Adwaita Sans.** Mermaid measures with a table for another font, so one long line of a class touched the edge of its box. Mermaid takes further font tables, and has the tool that makes them.

**Time to draw:** librsvg 2 to 33 ms without shadows, `Gtk.Svg` 1 to 8 ms after the first.

**`Gtk.SvgWidget` itself** loaded a flowchart with a link on GNOME 51, asked for the diagram's own size and took the keyboard's focus. Its signal `activate` hands a link to the application. Not tried: a real click, its tooltips, its look in a window.

**Not tried:** the other 12 types of the 34 Mermaid lists, x86, a screen reader, and whether a small model writes good Mermaid.

## What the source has today

Read on `step-19` while its last packages were being built. To be read again when a package starts.

- **A fenced block is drawn in one place,** `MarkdownView` (`src/markdown_view.py`). Chats, agents, Quick Ask and the plan window all use it. A `mermaid` block is shown as code today.
- **The plan document is already versioned Markdown** (`src/agent/plan_document.py`): 64 KiB a version, 50 versions, one passage changed at a time, compared block by block (`src/plan_compare.py`), commented on, approved and saved as Markdown. A Mermaid block in it gets all of that.
- **An equation falls back to its source** where it cannot be drawn (`MathBlock`). A diagram can do the same.

## Decided on 2026-12-27

The user: "Ok we will use librsvg and target Gnome 50 for now." Of AgentFlow: "Let's teach it as a sixth type. We are optimizing for large models, not small ones."

| # | Decided |
| --- | --- |
| 1 | **librsvg draws the diagrams,** on screen and to files, on GNOME 50 and 51 alike. One way of drawing. |
| 2 | **GNOME 50 is the oldest supported.** The lead reads this as the floor: the Flatpak stays on the GNOME 51 runtime. |
| 3 | **Every type is supported and six are taught:** flowchart, sequence, class, state, ER and AgentFlow. |
| 4 | **Diagrams are made for large models first.** The lead reads this as said of this step. A small model may still use them; nothing is shaped or held back for one. |

**What follows from them**

- `Gtk.Svg` and `Gtk.SvgWidget` are not used. What was measured of them stays above, for when GNOME 51 becomes the oldest.
- The picture is drawn again at each zoom, so that it stays sharp.
- Links, tooltips and focus inside a diagram do not come with it. The first packages have none: a diagram is a picture with a text form and its source.
- A model writes Mermaid itself. The other form that was to be measured for small models, plain lists of nodes and links, is dropped.
- AgentFlow is new enough that a large model may not know it either, so its syntax is given and not assumed. Proposed: a few lines in the tool's description, and a built-in skill with a page for each of the six types, read when wanted.
- Mermaid's shadows stay off, for speed: a flowchart took 316 ms with them and 24 ms without.

## Proposed

| | Matter | Proposed | Why |
| --- | --- | --- | --- |
| 1 | Language | Mermaid, pinned to an exact version | Models know it, and GitHub and GitLab draw it in Markdown |
| 2 | Engine | Mermaid's own file in the runtime's JavaScriptCore | The original, with no new binary |
| 3 | Where it runs | A helper process with a deadline, ended when idle | A stuck or greedy diagram cannot stop the daemon or the window, and the memory comes back |
| 4 | What librsvg is given | Only Mermaid's own output, never an SVG a model or a site wrote | One source to trust |
| 5 | Colours | Taken from the app's light and dark styles, with Mermaid's shadows off | Looks like the rest of Tureen |
| 6 | What is kept | The source. Pictures are made again when needed | Small, comparable, follows light and dark |
| 7 | JavaScriptCore missing in a native build | The source is shown as code | As for an equation |

**Weighed and not proposed**

- **[naiad](https://docs.rs/crate/naiad/latest),** a Rust port of Mermaid 13 with Python wheels: about 10 MB, first released on 2026-12-18, four releases in five days. Its README says the project is young. Worth another look if JavaScriptCore disappoints.
- **Graphviz:** not in the runtime, and only graphs, with no sequence or Gantt diagrams.
- **WebKit:** the embedded browser the user does not want.

## Packages, as a proposal

| | What | Size |
| --- | --- | --- |
| A | **Measure what a large model writes:** the six types, AgentFlow with and without its syntax given, and whether Mermaid's error is enough to mend a fault. Settles how much is taught | S |
| B | **The renderer:** the helper process, the pinned file, errors, SVG for light and dark, the text form, limits, licence notices | M |
| C | **Draw a Mermaid block** wherever Markdown is drawn: source and picture, copy, save. Code until the block is complete; on an error, the source and what is wrong | M |
| D | **A diagram at full size:** zoom, pan, keyboard, the text form for a screen reader | S to M |
| E | **Diagrams in the plan:** the skill that teaches the six types; `write_plan` tells the model which diagram is faulty and how to mend it; the plan window compares pictures as well as source | M |
| | **Stop and look** | |
| F | **`draw_diagram`:** named diagrams of a session with versions of their own, in agents and chats | M to L |
| G | **Into the project's documentation:** a Mermaid block in a Markdown file, or an SVG or PNG file, under the usual file permissions | M |
| H | **The command, the MCP server and the user's pages:** the text form in the terminal | S to M |

## Questions for the user

1. **Where does a diagram live?** Proposed: first as a Mermaid block in the plan and in replies (B to E), then as a thing of its own (F).
2. **What is written into documentation?** Proposed: a Mermaid block by default (a fenced `mermaid` block in a Markdown file, holding a diagram of any type), with SVG or PNG by choice.
3. **May a person edit the source in the window?** Proposed: not at first. Comment on it, or ask the agent.
4. **Does Tureen draw an AgentFlow diagram itself,** from a saved agent or a finished run, with no model asked? Proposed: yes, as a package after F.
5. **Which large model is used for A,** and how much may it cost?

## Risks

- **Mermaid 13 is eleven days old.** Pin it, and keep a set of diagrams with their expected output so that an update shows what changed.
- **GitHub and GitLab choose their own Mermaid version.** Syntax new in 13 may not draw there.
- **Flathub's rules on bundling a built JavaScript file** were not checked.

## Related

- [Development plan](README.md), [package proposals](package-proposals.md), [step 14](step-14.md) (the plan document, its window and comments), [step 19](step-19.md).
