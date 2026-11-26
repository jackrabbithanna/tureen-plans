Tureen would be a native GNOME workbench for comparing and combining many models, with an agent built on top of that. The others are either coding agents with a chat window or chat apps with tools bolted on.

Where it would be similar

- Agent loop, tools, approvals, MCP client: every project we read has these. Ours would work the same way in outline, and would not be a selling point on its own.
- Files and shell tools: the same seven tools as Tau, Codex and goose, with the same edit-matching ideas.
- One engine behind several frontends: the shape Codex, goose and OpenHands all arrived at.
- Recipes: goose has them, though ours start from replayed steps where goose's are prepared prompts.

Where it would differ

- Models are the subject, not just the fuel. Tureen already does model comparison, decisions across models, image generation and document collections. Conductor makes those into tools, so an agent can ask three models and have a fourth judge. None of the coding agents treat "which model" as something the agent itself works with.
- Local and small models as first-class. The others assume a frontier model. Our plans cover roles per model, allowed-model lists, cost classes, and fallbacks for models without tool calling.
- Native and light. GTK and Python against Electron (goose, OpenHands) or a terminal (Codex, Tau). Only Newelle and Alpaca are comparable, and neither has a headless engine, a command line, or a real approval model.
- Safer than its nearest relatives. Newelle and Alpaca keep keys in plain text; Newelle loads extension code into the app and has an open local API. Our plans have keys in the keyring, containment for commands, extensions only as separate MCP processes, and deny rules that hold in every mode.
- Both directions of MCP. Tureen as a server offers its comparisons, collections and image tools to other agents. Of the projects read, only Newelle does both, and insecurely.
- Runs that are stored and replayable. Events numbered and kept, approvals that survive a restart, and recipes frozen from a run that worked.

Where it would be weaker

- Coding. Codex and goose have years of tuning, large teams and editor integrations. Tureen's agent would be competent at files and shell, not a rival for serious software work.
- Platform. Linux and GNOME only.
- Ecosystem. No extension marketplace, by choice.
- Effort. One developer against funded teams; the plans are large.

Opportunities this opens

- A model evaluation bench. Recipes plus the command line give repeatable tests: run the same task across ten models nightly and compare results and cost. Useful to anyone choosing local models.
- A local model router for other agents. Through the MCP server, Claude Code or Codex could hand cheap sub-tasks to a local model, or ask for a second opinion from several, with Tureen holding the keys and the spending limits.
- Desktop automation for non-programmers. Recipes with typed inputs, started from GNOME search, a shortcut or a schedule: "summarise this folder", "rename these photos", with approval cards a person can read.
- Private document work. Collections plus local models plus an agent, with nothing leaving the machine. Few polished options exist for this on Linux.
- Scripting glue. tureen chat and tureen decide in shell pipelines, with --json output, for people who live in a terminal.
- A front end for other agents. As an ACP client, Tureen could show Claude Code's or goose's work in a native window with proper approval cards.

The first two are where I think Tureen would have something nobody else we read offers. The agent and tools are what make them possible, but they are not the reason someone would pick Tureen.
