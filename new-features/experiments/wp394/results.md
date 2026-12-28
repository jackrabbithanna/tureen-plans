# WP-394: what a large model writes

Measured by the lead on 2026-12-27 on `gpt-6.2-sol`, the model the user named. 83 requests, **$0.32** at list price. The prompts were invented and general; nothing of the user or the project was sent. Each source was then checked by Mermaid 13.0.0 in the GNOME 50 runtime with the network off.

The scripts are `ask.py` and `check.py`. Every answer is in `out/`: `first.json`, `second.json`, and `causes.json` for the check of the causes.

**How it was asked.** One function tool, `draw_diagram(title, source)`, which the model had to call. Two prompts for each type, one easy and one hard, three times each, at low reasoning effort unless said otherwise. Three or six tries show a tendency, not a rate.

## Accepted at the first try

| Type | With no help | With help |
| --- | --- | --- |
| Flowchart, with brackets, quotes and `#` in the labels | 6 of 6 | Not needed |
| Class | 6 of 6 | Not needed |
| State | 6 of 6 | Not needed |
| ER | 6 of 6 | Not needed |
| Sequence | **1 of 6**; 5 of 6 at medium effort | 6 of 6 with one rule |
| AgentFlow | **None of 6:** the model drew a flowchart instead | Syntax alone: easy prompt 6 of 6, hard prompt 0 of 6. Syntax and one rule: 6 of 6 |

## The two faults

1. **A semicolon in a sequence diagram.** Mermaid ends the statement there, so a message such as "Status; result if succeeded" breaks.
2. **A keyword used as an id in AgentFlow.** The hard prompt has a "style agent". The model gave it the id `style`, which Mermaid reads as its own command.

Both were confirmed. Changing only the semicolons, or only that id, made all 11 failed diagrams draw.

## Mending

Mermaid's error names neither cause: for the semicolon it says "Expected an arrow […] got a line break". Even so, **all 11 were mended in one round** when the model was given only that error.

## How much help AgentFlow needs

- A brief of about 160 tokens did as well as Mermaid's whole page of about 2,000.
- With the rules on semicolons, ids and quotes added, brief and rules come to about 260 tokens.
- **The rules must be given by type.** The rule to put labels in quotes is for flowcharts. In all three hard sequence diagrams it made the model write quotation marks that then show in the picture.

## Revising

Six edits by passage, as `write_plan` makes them, one of them to an AgentFlow diagram. All six passages were found exactly once, and all six results drew.

## The pictures

Nine of the accepted diagrams were drawn with librsvg on GNOME 50 and looked at. In the lead's reading all nine show what was asked. What was seen:

- Arrows cross the titles of containers in AgentFlow, and a group's title in a flowchart. This is Mermaid's layout.
- Two long lines of a class touch the edge of their box, as found before. The renderer needs widths for Adwaita Sans.
- A connector ("GitHub") stands apart, with no line to the action that uses it.
- Drawing took 26 to 172 ms on this machine, writing the PNG included. That is too long for the window's main thread.

## Not tried

- Other models, large or small.
- The other types of Mermaid.
- Replies in a chat, where nothing asks for a tool.
- Whether the other accepted diagrams are right; only nine were looked at.
