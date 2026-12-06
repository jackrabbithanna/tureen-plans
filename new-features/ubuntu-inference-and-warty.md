# Ubuntu: Inference Manager and the Warty launcher

Design written on 2026-11-26. Nothing is built yet. The shared parts (tools, policy, runs, the runtime) are described in [New features: shared architecture](architecture.md).

**One project.** This plan is one of seven that share an engine. A decision made here can change the others, and a decision made in them can change this one. Read and revise it together with [the shared architecture](architecture.md).

## Summary

Canonical is putting two things into Ubuntu that bear on Tureen.

**Inference Manager** exists today. It is a snap that installs local models packaged as snaps and serves all of them at one address, `http://127.0.0.1:8400/v1`, in the OpenAI form. It is version 1.0.1, two weeks old, and installed on the development machine. Tureen can use it now as one more kind of host, with little work, and it would make Tureen the natural desktop app for the models Ubuntu itself ships.

**Warty** is announced, not released. It is to be a launcher for Ubuntu: one place to find files, start applications and ask a model. What exists is a simulated demo. How it is built, where its models come from and whether other applications can plug into it have not been said; more is promised for January 2027. Tureen can't plan against it yet. It can make sure that the things a launcher would most plausibly call are already there, and all of them are in the other plans.

| | Inference Manager | Warty |
| --- | --- | --- |
| State | Released: `latest/stable` 1.0.1, built for amd64 and arm64 | A design prototype on the `edge` channel; "Everything is simulated" |
| What Tureen does | A new host type, in the existing provider layer | Nothing specific yet; watch, and be ready |
| Depends on | Nothing in the other plans | [GNOME integration](gnome-desktop-integration.md), [MCP server](mcp-server.md), [Command line](tureen-cli.md) |
| When | Could be the first thing built | After January 2027 at the earliest |

## Inference Manager

The host type for Inference Manager is built (2026-11-26): [Inference Manager as a host type](../ubuntu-inference-manager-provider-type.md) records how, and what the service turned out to do. A server on another computer is still its phase 3. This page keeps the wider picture.

What follows was learned from its source (`~/repos/inference`, read only), its documentation, and the copy running on the development machine. File paths are in [Reference projects](references.md).

### What it is

- A snap, `inference`, strictly confined, GPL-3.0-only, written in Go. A command (`inference`) and a service (`inference.d`).
- **Providers** are other snaps, one per model family: `gemma4`, `qwen3-5`, `phi4` and so on. The list comes from a catalogue file that the service fetches twice a day from Canonical. On 2026-11-26 it held 22 providers and 46 models.
- Each provider carries **engines** for different hardware (`cpu`, `nvidia-gpu`, `amd-gpu`, `intel-gpu` and others) and picks one itself. All 22 providers have a `cpu` engine, and 35 of the 46 models can run on it. Most run llama.cpp.
- Each model has **capabilities** in the catalogue: `text`, `thinking`, `tools`, `vision`, `text-embedding`, `decision`.
- The service is a **proxy**. A request for model `gemma4/gemma4-e4b` goes to the `gemma4` snap's own server. Anything under `/v1/` is passed through, streaming included.

### What Tureen already has that fits

- **The OpenAI-compatible provider** (`src/providers/openai.py`) can talk to the endpoint today if the user adds it by hand as a host. This plan is about doing it properly.
- **Decisions.** The store page says the endpoint serves "OpenAI and SystemOne". System One is the decision API Tureen already speaks to four kinds of host (`src/providers/systemone.py`, [the decision design](../decision-interaction-type.md)). Two providers in the catalogue, `clef-flash` and `openjev`, are decision models. Tureen may be the only desktop app that can use them. How Inference Manager carries the System One request (which path, how images are sent) is not in its source, which passes everything through; it has to be found by trying a decision provider.

### What it lacks, and what Tureen does about each

| Gap | Effect | In Tureen |
| --- | --- | --- |
| The model list has only an id and an owner. No capabilities, no context length. | Tureen can't tell from the endpoint which models take images, call tools or think. | Read capabilities from the catalogue and match them to the served ids. Context length stays unknown; the user sets it, as for other OpenAI-compatible hosts. |
| The service learns of a new provider only when someone asks for the model list. | A model just installed can't be used until the list is fetched. | Fetch the list before the first request and after any install. Tureen's refresh does this anyway. |
| A provider whose service is stopped disappears from the list without a word. Nothing starts it. | A model the user installed is simply missing. | Show installed-but-not-serving providers, from `inference status`, with what to do. |
| No key, and it answers any web origin (`Access-Control-Allow-Origin: *`), with no check of the `Host` header. | Any web page open in the user's browser can run the user's local models. Nothing of Tureen's is exposed by this. | Nothing to fix on Tureen's side. Worth reporting upstream. It is the pattern [the plans avoid](gnome-desktop-integration.md#lessons-from-other-projects) for Tureen's own servers. |
| It removes the `Authorization` header. | None for Tureen; no key is needed. | The host type has no key field. |
| Requests over 16 MiB are refused. | Several large images in one request could hit it. | Tureen already scales images for decisions; report the server's error plainly. |
| No management interface. Installing a provider is the command line with `sudo`, or snapd's own API. | Tureen can't install a model without leaving the app, unless it talks to snapd. | See [Installing providers](#installing-providers). |
| Remote providers (an OpenAI key behind the same endpoint) are a stub in the source. | None yet. | If it arrives, Inference Manager becomes a place where keys might live outside Tureen; revisit then. |

### Design

**A host type of its own**, `Inference Manager`, as a small subclass of the OpenAI-compatible provider in `src/providers/`, registered like the others.

- **Found, not typed.** When hosts are listed or added, Tureen asks `http://127.0.0.1:8400/v1/` and recognises the reply (an object with a `documentation-url` naming the project). If it is there, Tureen offers it as a host with one click; it is never added silently. A custom address can still be entered, since the port is a snap setting.
- **Models with capabilities.** The model list comes from `/v1/models`. Capabilities come from the catalogue: the local copy at `/var/snap/inference/common/onboarded-snaps.json` where it can be read, otherwise the published file, fetched only if the user allows a network call for it. Where a served id can't be matched to a catalogue entry, capabilities stay unknown, as for any OpenAI-compatible host.
- **Names.** Ids are `provider/model`. The model picker groups by provider.
- **Decisions.** Models with the `decision` capability appear in decision tabs, through the existing System One code. One more row in that design's table of servers.
- **Embeddings.** `nomic-embed-text-v1-5` can back collections, through the existing embeddings path.
- **Cost class.** Local, free. In the [policy](architecture.md#policy) it is `local`, never `paid`.
- **Busy models.** One machine, several models: the existing `ModelUseRegistry` treats it as one host.

**In the other plans.** Nothing changes shape. The agent loop, the command line and the MCP server see it as a host like any other. Two things are worth noting: the catalogue's `tools` capability is the first source Tureen has that says *in advance* whether a local model can call tools, which is to be checked against what the models actually do. [D1](experiments/d1/results.md) did not run through Inference Manager, but it found LM Studio's equivalent flag a poor guide: a model listed as not trained for tool use returned correct native calls, and one listed as trained was the weakest tried. So the flag says a call can be sent, not that it will be good; and through Tureen's MCP server, another agent could use Ubuntu's local models with Tureen's limits and approvals around them.

### Installing providers

Three levels, each optional.

| Level | What the user sees | How | Cost |
| --- | --- | --- | --- |
| **1. Point the way** | In the host's page: what is installed, what is available with size and capabilities, and the command to copy (`sudo inference install gemma4`). | Read the catalogue; read `inference status --format json` and `inference providers --format json` where the command exists. | Small. Works in every build, though a Flatpak sees only the endpoint and the published catalogue. |
| **2. Install from Tureen** | An **Install** button, the system's password prompt, progress, then the model appears. | Talk to snapd's socket as the command does: install the snap, connect its `provider` slot to `inference:provider`, then refresh the model list. With snapd's interactive header set, the password prompt is snapd's own. | Moderate. Native build only. Tureen becomes a snapd client, which needs care and a test against a fake socket. |
| **3. Offer Inference Manager itself** | On Ubuntu with no local host set up: "Install Inference Manager?" | As level 2, for the `inference` snap. | Small once level 2 exists. Ubuntu only; shown only where snapd is present. |

Provisional: level 1 with the host type, level 2 after it has been used for a while, level 3 only if level 2 proves solid. A model download is several gigabytes and belongs in the [list of long tasks](architecture.md#settings).

### Local or remote

Inference Manager is about the machine it runs on. There are two directions to "remote", and it does neither well today.

| Direction | Today | Detail |
| --- | --- | --- |
| **Its endpoint reached from another machine** | Possible, unprotected | `sudo snap set inference http.host=0.0.0.0` makes it listen on the network. There is still no key and no TLS, so anyone on the network can use the models. |
| **It passing requests on to a remote service** | Not built | The source has a third kind of provider beside catalogue and connected snaps, "configured OpenAI providers", and its only function is marked a stub that returns nothing. The intent is there; the feature is not. |

What Tureen can do, in order of how sure it is:

1. **Use an Inference Manager on another machine.** The host type takes any address, so a desktop elsewhere on the network with its endpoint opened up works like a local one. Tureen says plainly that the connection is unprotected, and the documented safe route is an SSH tunnel to the other machine's loopback address. No new code beyond the host type.
2. **Be the remote-model side that Inference Manager lacks.** Tureen already holds the keys and the provider code for OpenRouter, Vercel, OpenAI and others, with allowed-model lists and spending limits in the plans. It could offer those models to other programs on the machine through an OpenAI-form endpoint of its own. That is the "local model router" opportunity, and it is a new frontend on the engine, a sibling of the [MCP server](mcp-server.md), not part of this host type.
3. **Appear inside Inference Manager as a provider.** A provider is recognised by a file, `provider.env`, holding a name and an `OPENAI_BASE_URL`, shared through a snap content interface. The source merges connected providers into its list whether or not they are in Canonical's catalogue. So a snap of Tureen with that slot and the endpoint from item 2 could make Tureen's models, remote ones included, appear at `127.0.0.1:8400` beside Ubuntu's own, and so reach anything built on Inference Manager, which may come to include Warty. This is read from the source, not tried, and it depends on three things that don't exist: a snap of Tureen, the endpoint, and Canonical accepting a third-party provider (the slot's connection may need their approval in the store).

One thing decides whether items 2 and 3 are safe. Inference Manager's endpoint has no key and answers any web page. Local models behind it cost electricity. **Paid models behind it would let any web page in the user's browser spend the user's money.** So paid models must never be reachable through an unauthenticated endpoint. Tureen's own endpoint would require a token, check `Host` and `Origin`, and default to an empty allowed-models list, exactly as the [MCP server's HTTP transport](mcp-server.md#http) does. Through Inference Manager, where Tureen can't require a token (the proxy removes the `Authorization` header), only models the user has marked free to use could be offered, if any.

Provisional: item 1 with the host type. Item 2 as a candidate feature in its own right, to be weighed with the [MCP server](mcp-server.md), since both are "Tureen's models for other programs". Item 3 only after Canonical's remote-provider feature and Warty's architecture are visible; it may be that Inference Manager grows its own answer.

### Builds

- **Native install.** Everything above.
- **Flatpak.** The Flatpak already shares the network, and the endpoint is on the machine's loopback address, so chat, decisions and embeddings should work. To be confirmed by trying. The catalogue file under `/var/snap` and the `inference` command are out of reach, so capabilities come from the published catalogue and installing is level 1 only.
- **A snap of Tureen.** Not planned anywhere yet. It would be the natural package on Ubuntu, and the one a launcher shipped by Canonical is most likely to find. See the [open questions](#open-questions).

### What was seen on the development machine

A Raspberry Pi class machine: arm64, no GPU, 15.6 GB of memory, 5.4 GB of disk free, Ubuntu 26.04.1.

- `inference` 1.0.1 from `latest/stable` is installed and its service is active. `snapd-control` is connected. No provider is installed, so the model list is empty.
- `inference hardware` reports the processor only as `arm64`.
- Providers that would fit the free disk and have a `cpu` engine, from the catalogue: `qwen3.5-0.8b` (540 MB) and `qwen3.5-2b` (1.3 GB), both text, vision, thinking and tools; `gemma4-e2b` (3.0 GB), the same; `nomic-embed-text-v1-5` (81 MB), embeddings; `smollm2-135m` (101 MB), text. The decision models are too large for it: `clef-flash-9b` is 6.8 GB.
- Not tried: installing a provider, a chat through the proxy, tool calls, a decision.

## Warty

### What is known

From the Ubuntu Discourse post of 24 November 2026 by Didier Roche-Tolomelli of the Ubuntu Desktop team, "Beyond a launcher: a new way to interact with Ubuntu", and the store page of the `warty-prototype` snap.

- A "unified, keyboard and speech-friendly entry point", with "finding files and launching applications" at its core. The launcher without AI is to be "first-class out of the box".
- AI is "strictly opt-in", and the priority is "on-device inference running against local models on your own hardware". Models are not in the default install.
- Experimental and agentic features are to run "with strict isolation", using Ubuntu's confinement.
- "In January, we will share a deeper look at the architecture and publish our first version."
- The prototype shows modes for the clipboard, emoji, files and tasks, and three example stories: match the desktop to a photo, find a reader for a file, turn the clipboard into a visit plan. It is a demo: each action posts a notification and does nothing else. It is not offered for arm64, so it could not be tried on the development machine.

### What is not known

The post does not say: what it is built with; whether it is a GNOME Shell extension or a separate program; whether it replaces GNOME's overview and search or sits beside them; where its models come from (Inference Manager is the obvious guess, and nothing read says so); whether other applications can add results, actions or tools to it; which Ubuntu release it is for; its licence or repository. A reader asked whether it would be extensible and one asked how it fits GNOME; neither had an answer when read.

### How Tureen could meet it

Every way in that a launcher might use is already in another plan. None needs Warty to exist.

| If Warty… | Then Tureen is found through | Plan |
| --- | --- | --- |
| reads GNOME's search providers | Tureen's search provider: chats, collections, recipes | [Search provider](gnome-desktop-integration.md#6-search-provider) **Decided on 2026-12-06:** chats only, the ones the sidebar lists; collections and recipes are left open ([step 8](development/step-8.md#decided-on-2026-12-06)). |
| launches applications and their actions | Desktop-file actions: new chat, quick ask, a recipe | [Desktop actions](gnome-desktop-integration.md#2-desktop-actions-and-app-actions) **Noted on 2026-12-06:** the actions are New Chat, New Decision, New Image, New Conductor, with New Agent and Quick Ask **proposed** in step 8. A recipe is not one. |
| calls tools over MCP | Tureen's MCP server: chat, decide, image, search a collection | [MCP server](mcp-server.md) |
| runs commands | `tureen chat`, `tureen decide`, `tureen recipe` | [Command line](tureen-cli.md) |
| talks D-Bus | Application actions, and the interface if one is built | [D-Bus interface](gnome-desktop-integration.md#7-d-bus-interface) |
| has its own plug-in form | Something new, to be written when it is published | — |
| has none of these | Tureen sits beside it, sharing models through Inference Manager | this plan |

So the work for Warty now is nothing new: it is a reason to keep those five in the plans and not let any become GNOME-only by accident.

### Rival or neighbour

A launcher that answers questions overlaps with [quick ask](gnome-desktop-integration.md#8-quick-ask), and on Ubuntu it will be there by default. That is an argument against putting much into quick ask, and for the things a launcher won't do: comparing models, decisions, collections, images, recipes, agent runs with a timeline and approvals. A launcher is where a question starts; Tureen is where the work that follows is done and kept. If Warty can hand a query to an application, "continue in Tureen" is the thing to aim for.

Canonical's sandboxing of agentic features bears on [containment](os-agent-computer-tools-use.md#containment-and-approval). If it publishes a way for an application to run a command inside a confined space, that is a candidate for Tureen's own contained commands on Ubuntu, beside bubblewrap.

## Phases

1. **Try it.** Install one small provider on the development machine. Send a chat, a streamed chat, a tool call and an embedding through the proxy, and note what comes back. On a machine with more disk, a decision. Add Inference Manager to the [D1 measurement](d1-tool-call-measurement-prompt.md) as a third server if the results are worth comparing. Needs nothing built.
2. **The host type.** Detection, the model list with capabilities from the catalogue, grouping, tests against a loopback server with recorded answers. Needs none of the shared layers.
3. **Decisions and embeddings** through it, once phase 1 has shown how they are carried.
4. **Level 1 of installing:** what is available, what is installed, the command to copy.
5. **Level 2:** install from Tureen, on the native build.
6. **Warty:** read what is published in January 2027 and revise this plan.

Phases 2 to 4 are independent of every other plan and could be built first, before the re-architecture. That is a way to ship something useful early.

## Open questions

Measured on 2026-11-27 ([D7](experiments/d7/results.md)), on the Raspberry Pi with the two small chat models, one run. What a client must handle that a plain OpenAI-form server would not need:

- **A model that can't call tools accepts `tools` and `tool_choice: "required"` without an error** and answers in text. Tureen can't learn tool support from the server; the model list carries no capabilities either.
- **qwen3.5 thinks by default,** in `reasoning_content`. With a small token limit the whole reply was thinking and the content was empty. `chat_template_kwargs: {"enable_thinking": false}` turns it off.
- **Memory adds up.** Each provider is its own server; asking a second model does not unload the first, there is no unload request, and each sleeps after 600 s idle. On this machine the 0.8b model took about 4.5 GiB.
- **A cold load shows only as a slow first request:** 8.3 s for the 0.8b model here. There is no loading status.
- **Ids are `provider/model`;** the bare name is a 404, and the reply names the bare one.
- **Embeddings:** the chat providers answer 501. The installed embedding provider was not asked in this run.
- **The Flatpak reaches it** on localhost with no override.

Decided on 2026-11-27, when every open question was gone through:

- **How much to lean on Ubuntu (B13):** the host type, yes. No snap for now.
- **Quick ask (B14):** kept, small and late; looked at again when Warty's design is published.
- **An OpenAI-form endpoint (B15):** later, after the MCP server.

The questions as they stood:

- **How much to lean on Ubuntu.** Tureen targets GNOME; these are Ubuntu-only. Is a host type that only exists on Ubuntu, and perhaps a snapd client, a fair price for being the desktop app for Ubuntu's own models?
- **An OpenAI-form endpoint of Tureen's own,** so other programs can use the models Tureen has keys for. Wanted? It is the route to appearing inside Inference Manager, and a feature without it.
- **A snap of Tureen.** Worth planning? It would be a third package to maintain beside the Meson install and the Flatpak.
- **Installing from Tureen (level 2):** wanted, or is the command to copy enough?
- **The published catalogue from a Flatpak:** fetch it from Canonical's site (a network call the user didn't ask for), or leave capabilities unknown there?
- **The open endpoint.** Report the any-origin behaviour to Canonical? Should Tureen say anything about it in the host's page?
- **Quick ask, with Warty coming:** build it, shrink it, or leave it out? See [GNOME integration](gnome-desktop-integration.md#8-quick-ask).
- **Unknown until tried:** how decisions are carried; whether tool calls and thinking come through the proxy as Tureen expects; whether catalogue names match served ids; whether the Flatpak reaches the endpoint; first-token delay on a cold model.
- **Unknown until January:** everything about Warty's architecture.
