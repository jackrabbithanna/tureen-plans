# Step 19: a daemon that gives way to a new build, the chat's pages and Sign in with ChatGPT

Begun as a plan on 2026-12-27. This page cuts step 19 of the [development plan](README.md) into packages. **Planning is open.** WP-383 and WP-384 are followed by nine packages for Sign in with ChatGPT, WP-385 to WP-393. [Step 20](step-20.md) holds WP-394 to WP-403. The next number is WP-404.

**The build began on 2026-12-27,** at the user's word, on the branch `step-19` (pull request 46). The work folder for WP-383 and WP-384 was `/var/tmp/tureen-step19/`. From WP-385 on 2026-12-27 the work folder is `_build/step19/`. **The first stop was after WP-384.** On 2026-12-27 the user asked to build WP-385 through WP-391 on the same branch, then extended the run to WP-392 and WP-393 in that order. The checks use scripted services throughout. The live sign-in is the user’s to try.

| Part | What it holds |
| --- | --- |
| [What step 19 is](#what-step-19-is) | The step, in a few lines |
| [What the source has today](#what-the-source-has-today) | What the packages build on |
| [Sign in with ChatGPT](#sign-in-with-chatgpt) | What OpenAI offers a local open-source app and on what terms |
| [Decided on 2026-12-27](#decided-on-2026-12-27) | What the user decided |
| [Proposed by the lead and not asked](#proposed-by-the-lead-and-not-asked) | Defaults the user has not decided |
| [The packages](#the-packages) | WP-383 through WP-393 |
| [Stop and look](#stop-and-look) | What the user can try after WP-384, WP-391, WP-392 and WP-393 |
| [Left out of this step](#left-out-of-this-step) | What was weighed and is not built |

---

## What step 19 is

- **A new build is what runs:** after an install at the same version number, the next window started gets a daemon of the code just installed. Row I13 of the [package proposals](package-proposals.md#i-the-source-and-its-tests).
- **One setting the daemon does not know marks one row** of Preferences, not every row read with it.
- **A chat's pages start at half of the height,** as an agent's do.
- **Use a ChatGPT plan in Tureen.** In Manage Hosts, choose ChatGPT, sign in through the browser and allow plan use. Pick a model offered to that account and chat or give Tureen's agent a coding task. The existing OpenAI host keeps its API key, models and billing.
- **Web search on a ChatGPT plan.** An eligible model can search as it answers. The reply shows its sources and the run counts the searches the host reports.
- **Quick Ask on a ChatGPT plan.** Choose a ChatGPT model for a temporary text conversation. See which account will answer before sending, even with the main window closed.

## What the source has today

Read by the lead on 2026-12-27, on `main` at `8bb176d`. To be read again at the package's start.

- **Only a later version takes over.** `Daemon.exit_asked` (`src/daemon.py`) refuses `daemon/exit` as `notLater` unless `attach.compare_versions` gives 1. A window is granted it whatever runs; a command only an idle daemon (`in_use`).
- **The same version is attached to without a question,** in both `engine_of` (`src/window_context.py` and `src/cli/service.py`).
- **A window that attaches again uses the same `engine_of`** (`window_context.attached`, `connect`), so it may take over then too.
- **A `tureen mcp` bridge counts as a client** and never asks a daemon to go. It keeps an old daemon alive after every window has closed.
- **`daemon/exit`'s parameters take added fields,** which a daemon of today passes over; the notice `notifications/daemon/exiting` does not (`src/engine/own.py`). `initialize`'s result already carries one field of the daemon's own, `dataFolder` (`daemon.Counted`).
- **`settings/get` refuses the whole call for one unknown key,** and its refusal's data names that key (`src/engine/settings.py`). `Preferences._load` then marks every row it asked for.
- **What it has cost** is in row I13: the user's first tries of steps 8 and 12.
- **The chat's first height** (read for WP-384) is one figure, `SHARE = 1 / 3` in `src/tab.py`, given to the `RunSplit` an agent's tab shares, which gives it `1 / 2` (`src/widgets/agent_view.py`). A chat, a response and a comparison have the one editor, so the one figure.

**For Sign in with ChatGPT**, read on `step-19` at `319a654` on 2026-12-27.

- [The OpenAI host](../../openai-provider.md) (`openai_official` in `src/providers/openai_platform.py`) is fixed at `https://api.openai.com`. It streams Responses with storage off, reads `data[].id`, looks up capabilities by model name, sends flat function tools and also offers embeddings, decisions, image generation and exact token counts. `src/providers/openai.py` is the separate OpenAI-compatible type.
- [WP-357](step-16.md#wp-357-signing-in-to-an-mcp-server) and [WP-358](step-16.md#wp-358-signing-in-from-the-window) already put a browser sign-in in the daemon. See `src/mcp/oauth_listener.py`, `oauth_http.py`, `oauth.py`, `sign_in.py`, `src/credentials.py` and `src/engine/servers.py`. OpenAI has its own registration and requires verification of an OpenID Connect ID token. Today's `requirements.lock` has no JWT verifier.
- `src/storage.py` can keep a key on a change of type at the same address. `src/engine/hosts.py` reports `hasKey` and offers a test of an unsaved host. Neither tells whether a person allowed use of a plan. `hosts/account` reports dollar figures for gateways.
- `Engine._start` checks the targets it knows when a run starts. A tool, a sub-agent or a summary can choose another later. A run can outlive the window, and [outside clients](../../../documentation/mcp-server.md) can ask for text or start a saved agent. A check in the host editor alone would miss all three.

## Sign in with ChatGPT

**Research, 2026-12-27.** OpenAI documents a direct route for [local open-source applications](https://developers.openai.com/siwc/token-sharing-open-source). Tureen can register under its own name during the first browser sign-in. This needs neither a pre-issued partner key nor a client secret. Tureen can keep its own agent loop and use the public Responses API. The [desktop example](https://developers.openai.com/cookbook/articles/sign-in-with-chatgpt) shows the same division of work between the local process and its window.

| Question | What follows for Tureen |
| --- | --- |
| What does signing in allow? | [Sign in with ChatGPT](https://learn.chatgpt.com/docs/sign-in-with-chatgpt) separates identity from permission to use a plan. A person may sign in and decline plan use. Neither permission brings over ChatGPT conversations, memories or an API key. |
| Who can use it? | The [developer quickstart](https://developers.openai.com/siwc/quickstart) names eligible Plus and Pro users. [OpenAI Help](https://help.openai.com/en/articles/20001542-using-your-chatgpt-plan-in-other-apps-and-sites) lists Go, Plus, Pro and Business for commercial apps and describes supported open-source tools as available to all ChatGPT users. Avoid promising a particular entitlement or hard-coding a plan list. Check the grant, account catalogue and service response, including workspace restrictions. |
| What does a request cost? | Eligible requests use the person's existing allowance and may use credits under their ChatGPT settings. An app can reach its own limit first. Link to [Manage usage](https://chatgpt.com/settings/usage). Tureen's dollar budget cannot measure or cap plan usage. |
| What can the host call? | The [preview limitations](https://developers.openai.com/siwc/token-sharing-open-source/preview-limitations) narrow the request fields and tools even for a model also on the API-key host. [Models and inference](https://developers.openai.com/siwc/token-sharing-open-source/models-and-inference) specifies the two routes and the event that means a reply finished. Recheck both pages when building. |

**Rules for WP-385 to WP-393, from the [Sign in with ChatGPT Terms](https://openai.com/policies/sign-in-with-chatgpt-terms/) effective 2026-11-04, §§1–5.**

- Identify Tureen truthfully. Use only the supported sign-in flow. Never ask for passwords, cookies or tokens, read another client's credentials or impersonate Codex. Keep persistent tokens local and under the person's control.
- Only the connected person's work in Tureen may use the plan. Obtain express consent before background use. No proxy for other tools, serving other users, pooling, resale, splitting requests or rotating accounts to evade limits. Tureen must offer this without a fee or paid upgrade.
- Show a privacy notice before processing personal information, collect only what is needed and provide consent and revocation controls. Exclude personal information of children under 13 or the applicable age of digital consent. Follow the usage and branding rules. Document who handles reports and promptly alerts OpenAI to vulnerabilities or breaches that could affect users.

## Decided on 2026-12-27

The lead asked three questions with a recommendation for each. The user: "Use your recommendations for the questions".

| # | Decided |
| --- | --- |
| 1 | **A new window interrupts the runs that are working,** as a version update does. They are closed as interrupted; those waiting for an answer stay as they wait. |
| 2 | **A command that finds another build in use goes on with it,** with one line on standard error. To stop, as for another version, would block every command while an MCP client's bridge is connected. |
| 3 | **A window left open across an install does not notice it by itself.** Left out for now. |
| 4 | **A chat's lower part starts at half of the tab's height,** as an agent's does. This replaces the third of [step 18's decision 4](step-18.md#decided-on-2026-12-26). "have the chat lower pane start with default height of 50% like agents is" |
| 5 | **Plan a way to use the person's ChatGPT subscription in Tureen through OpenAI's official Sign in with ChatGPT flow.** Keep the API-key option. The division into packages and the choices below are proposals. |
| 6 | **Add a package for web search on eligible ChatGPT models.** Keep network approvals, queries, results and citations. Explain why the per-request search limit cannot apply. Count reported searches against the run's tool-call budget. |
| 7 | **Add a package for Quick Ask on the ChatGPT host.** Keep the existing choice of a dedicated model or the default and the temporary exchange. |

## Proposed by the lead and not asked

Each stands unless the user says otherwise.

| | Matter | Proposed |
| --- | --- | --- |
| A | What the stamp is | A hash of the installed sources, not a time: installing the same code again interrupts nothing, and a build stays reproducible |
| B | Which build is the newer | Not asked. Stamps have no order: the build started last wins, so going back to an older build works too |
| C | A window that attaches again | Never takes over another build. It shows the banner to close Tureen and start it again, so two windows of two builds cannot keep ending each other's daemon |
| D | No stamp on either side (a checkout, a daemon from before this package) | Attached to as today |
| E | A bridge, and a command Tureen's agent started | Never ask, as today |
| F | An unknown setting | Mended in the window, since a daemon already running cannot be changed |
| G | A response and a comparison | Start at half too: they share the chat's editor |
| H | Where to connect | A separate **ChatGPT** host (`chatgpt`) beside **OpenAI**. One named host per account and workspace registration. Choose the host to switch. Add a host for a different registration. |
| I | Where sign-in lives | The window starts it, the local daemon handles it and the desktop keyring keeps it, as for an MCP sign-in. Require a working keyring. No paste field or plaintext fallback. |
| J | First uses | Chats and Tureen's own agents, including coding tools and prompt recipes, from the window and Tureen's commands with a person to answer. Authorize continued work after closing the window per run. See [who may use the plan](#wp-389-who-may-use-the-plan). |
| K | How to implement it | Use the published protocol in Python and GTK. The [DevKit licence](https://github.com/openai/sign-in-with-chatgpt-devkit/blob/main/LICENSE) limits its code and documentation to noncommercial purposes. Keep Tureen's implementation independent, with no bundled DevKit, Node runtime or Codex installation. Check rights for any branded assets separately. |

## The packages

| Package | What | Size |
| --- | --- | --- |
| [WP-383](#wp-383-a-daemon-that-gives-way-to-a-new-build) | A daemon that gives way to a new build | S to M |
| [WP-384](#wp-384-a-chats-pages-start-at-half-of-the-height) | A chat's pages start at half of the height | S |
| | **[Stop and look](#stop-and-look)** | |
| [WP-385](#wp-385-register-tureen-and-verify-the-sign-in) | Register Tureen and verify the sign-in | M to L |
| [WP-386](#wp-386-keep-renew-and-end-a-session) | Keep, renew and end a session | M |
| [WP-387](#wp-387-models-and-replies-on-a-chatgpt-plan) | Models and replies on a ChatGPT plan | L |
| [WP-388](#wp-388-tools-for-chats-and-coding-agents) | Tools for chats and coding agents | M |
| [WP-389](#wp-389-who-may-use-the-plan) | Who may use the plan | L |
| [WP-390](#wp-390-chatgpt-in-manage-hosts-and-the-model-picker) | ChatGPT in Manage Hosts and the model picker | M to L |
| [WP-391](#wp-391-the-terminal-and-the-final-checks) | The terminal and the final checks | M |
| | **[Try the ChatGPT host](#try-the-chatgpt-host)** | |
| [WP-392](#wp-392-web-search-on-a-chatgpt-plan) | Web search on a ChatGPT plan | M |
| | **[Try web search](#try-web-search)** | |
| [WP-393](#wp-393-quick-ask-on-a-chatgpt-plan) | Quick Ask on a ChatGPT plan | S to M |
| | **[Try Quick Ask](#try-quick-ask)** | |

**Order.** WP-383 and WP-384 are independent. Build WP-385 through WP-391 in order. Keep the provider out of the public registry until the daemon enforces WP-389 and the window can show consent in WP-390. Leave command use off until WP-391. On 2026-12-27 the user extended the run beyond WP-391 to web search (WP-392) followed by Quick Ask (WP-393). Neither depends on the other.

**Safety, for every package.** [Step 10's rules](step-10.md#the-packages), whole: never Tureen's real data folder, database or keyring; a scripted server; tests as [How the tests are run](README.md#how-the-tests-are-run-since-2026-12-24) has it and no more, the whole suite in CI; a new or changed string is translated in all 14 catalogues. **For this package above all:** the user's own daemon is never asked to exit or signalled; every take-over is tried in folders of the test's own.

**For WP-385 to WP-393** use a fake keyring, test signing keys, a controlled clock, a stand-in browser and scripted OAuth, model and event responses. Inject test addresses only in tests. No real sign-in, desktop keyring, API key, paid request or captured account data. The last check with a real account is the user's own.

### WP-383. A daemon that gives way to a new build

**What it builds**

- **The stamp:** `meson install` writes a hash of the installed sources beside them, bytecode left out. Each process reads it once, as it starts and before it imports the rest.
- **The daemon says it:** `build` in `initialize`'s result. No step of the schema.
- **`daemon/exit` takes an optional `build`.** At the same version the daemon grants it where the asker's stamp and its own are both there and differ. A later version is granted as today, and an earlier one refused as today.
- **A window that starts** and finds another stamp at its own version takes the daemon over by the path an update uses, and says how many runs were interrupted.
- **A window that attaches again** and finds another stamp leaves the daemon alone and shows the banner (proposal C).
- **A command** asks, and is granted an idle daemon alone. Refused, it attaches and goes on, with one line on standard error; standard output is unchanged.
- **Who counts as a client:** a window or a command of another build is treated in `Counted.counts` and `in_use` as one of another version is, so that the asker does not hold the daemon it asks to go.
- **Preferences:** where the refusal names a key that was asked for, that row says the running service does not know it, and the rest are read again without it. Any other failure marks the rows as today.
- **Words** for another build of the same version: the run's interruption, the banner, the start-up progress, the command's line.

**What it must keep**

- An update between versions, whole: `tests/test_daemon.py`'s take-over tests pass unchanged.
- A daemon that refuses or does not go is left as it is, never signalled.
- The notice `daemon/exiting` keeps its fields: a window tells another build by the version being its own.

**Ruled by the lead on 2026-12-27, as the build began** (the source read again at `319a654`; each stands unless the user says otherwise):

- **Who is in the way of a command of another build** is narrower than "as one of another version is". The asker itself is passed over; every other client counts, another command of the asker's build among them. A command of a later version never works with the old daemon, so today's rule may pass every such command over; by decision 2 a refused command of another build goes on working with it, and a second command must not take the daemon from under it.
- **`Counted.counts` stays as it is.** `initialize` refuses any field it does not know, in `clientInfo` too (`src/engine/calls.py`), so a client says no stamp as it attaches, or a daemon from before this package would refuse it, against proposal D. The daemon learns a stamp only from `daemon/exit`. A window of another build is therefore counted for the moment it is attached, which costs at most one restart of the grace.
- **The toast** that says how many runs were interrupted keeps its words, "Runs interrupted by the update: {0}".
- **The words:**

| Where | English |
| --- | --- |
| A working run closed by the daemon as it goes | Interrupted by another build of Tureen {0} |
| The window's banner | Another build of Tureen {0} was installed while this window was open. Close Tureen and start it again. |
| The start-up's progress | Another build of Tureen {0} is running: closing its background service… |
| A command's line, with what is in use | Another build of Tureen {0} is running and is in use ({1}): this command goes on with it. |
| A command's line, otherwise | Another build of Tureen {0} is running: this command goes on with it. |
| A row of Preferences | The background service that is running does not know this setting. |

- **Corners with no words of their own:** a daemon of another build that refuses or does not go as a window starts is said as an earlier version's is.
- **A third page:** the limits below are said to the user in `documentation/development.md`, in a new section "Installing another build", since whoever installs twice at one version builds from source.

**Limits, to be said to the user**

- The daemon running when this is first installed has no stamp: it is ended by hand one last time.
- A window open during an install keeps its old code, and starting Tureen only raises it: close it first.
- A take-over ends the `tureen mcp` bridges, Claude Code's among them; the MCP client connects again by its own means.
- An older build started on a database a newer one upgraded says that it cannot open it, as today, after the newer daemon has gone.

**To look at in the build:** the stamp in a Flatpak, where a running instance keeps its old files; a removed module that `meson install` leaves behind, which must not make two installs of one build differ on one machine.

**Tests.** `test_daemon`, `test_window_daemon`, `test_cli`, `test_startup`, those of Preferences that read rows, `test_i18n`. By name, never whole files.

**The pages:** `agents.md`, which says that an install of another build leaves the daemon and its run going; [Another version running](../../../documentation/command-line.md#another-version-running) in `command-line.md`; the [process model](../decisions/process-model.md) and the [protocol](../engine-protocol.md), for `build`.

**Done when,** proposed:

- With two stamps at one version, a new window has a daemon of its own build, and a working run is closed as interrupted in words that speak of another build.
- With one stamp, or with none on either side, nothing is taken over.
- An old window that loses its daemon to a new build shows the banner and takes nothing over.
- A command takes over an idle daemon of another build, and goes on with one in use, its line on standard error alone.
- One unknown setting marks one row of Preferences.

**As built on 2026-12-27 (`5fad266`).**

- **The stamp** is 32 characters of hex, SHA-256 over each file's installed path and bytes, for every file the build installs under `tureen`: the Python sources, the engine's schema, the built-in skills. It is made at build time from the lists of `src/meson.build` by `tools/build_stamp.py` and installed beside the sources as `build-stamp`. A test holds that every list installed there is in it, and that an install with a stray module in its folder gives the same stamp.
- **The launcher reads it** before its first import of `tureen`, into `attach.BUILD`; a file that is absent, empty, over 128 bytes or not plain hex is no stamp.
- **In a Flatpak** (read from the manifest, not built): the file is `/app/share/tureen/tureen/build-stamp`. A running instance and the daemon it started keep the old deployment's file; a new instance reads the new one, finds the old daemon by the shared socket folder and takes it over.
- **Corners, as they are said:** a daemon of another build that refuses at a window's start reads "Tureen X is still running in the background. Wait until its work ends…"; one that accepts and does not go, "…did not exit to make way for this version within N seconds"; another stamp found again after the take-over reads as a refusal, with Retry.
- **No test that was there was changed.** The take-over tests between versions were not run on the development machine: CI's.

**For the user, from this package:**

| | Point |
| --- | --- |
| A | **What the stamp leaves out:** the launcher, the window's resources (the `.ui` files and styles) and the translations. A build that changes only those has the same stamp and takes nothing over. The window reads its own resources as it starts, so only a changed translation of the daemon's own words would wait for the daemon's next start. |
| B | **`meson install --no-rebuild`** after an edit installs the stamp of the last compile. A plain `meson install` compiles first. |
| C | **`tureen run` cut off by a window of another build** says "Tureen X took over Tureen's background service before the run ended…", with its own version: true, with no word of a build. No new sentence was written for it. |
| D | **Quick Ask, alone and attaching again** to another build, shows the raw English of the refusal, as it does today for another version. Read in the code; no test. |
| E | **With an MCP client's bridge attached,** every command of a new build says its one line until a window is started: the bridge is a client in the way, by decision 2. |
| F | **The six sentences** are the lead's wording, in the table above. |

### WP-384. A chat's pages start at half of the height

- **What it builds:** `SHARE` in `src/tab.py` becomes `1 / 2`. The composer with its pages has half of the tab's height as a new chat, response or comparison opens, and as a reopened chat's pages are first opened.
- **What it must keep:** Send folds the pages; a height the person dragged to is the one opened to again; the conversation keeps its least height (160 px); an agent's tab and a recipe's as they are. Nothing is stored.
- **What will be seen:** little in a low window. At 768 px the editor's least height already gave it about half ([step 18's point 1](step-18.md#wp-378-the-chats-composer-in-pages)); the change shows in a taller one.
- **Tests:** in `test_chat_pages`, the one that holds the third (`test_the_handle_starts_at_a_third_…`), renamed and measured against half. No string changes.
- **The user's pages:** none gives the height. `tureen-chat-settings.png` and the other chat pictures are to be retaken already.
- **Done when,** proposed: in a window tall enough, a new chat's editor and a new agent's have the same share of the height, and the test holds it.

**As built on 2026-12-27 (`46a704a`).** `SHARE` is `1 / 2`, and nothing else in the source changed. The "done" test is in `tests/test_agent_pages.py`, whose `sized()` already makes a tall window: at 1374 by 1047 px both tabs are 955 px high and each editor measured 477 px, their least heights 294 px (a chat's) and 284 px (an agent's), well under half. With the third put back for one trial the test failed, 318 px against 477. No page of `documentation/` gave the height. The delay aid delayed no handoff in these tests, which start no run: it proved nothing of them.

### WP-385. Register Tureen and verify the sign-in

**What it builds.** A headless sign-in for OpenAI's [open-source public client](https://developers.openai.com/siwc/token-sharing-open-source/sign-in). Share the bounded HTTP, PKCE and listener code from WP-357 where it fits. Keep MCP's client document, fixed ports, callback path and credentials independent.

1. Before the first attempt, persist one opaque `ext_agent_host_id` per local Tureen installation, shared by its ChatGPT hosts. Use the [supported UUIDv4 form](https://developers.openai.com/siwc/token-sharing-open-source) (`urn:uuid:…`). Keep it across restarts, upgrades and sign-outs. Never derive it from a person or copy it with settings.
2. Listen first on `http://127.0.0.1:<free-port>/auth/callback`. Keep that path across sign-ins and the identical URI throughout one attempt. Generate fresh state, nonce and PKCE verifier with an S256 challenge. Allow one attempt at a time. Close the listener on completion, cancellation, browser failure, ten-minute timeout or daemon shutdown. Ignore late callbacks. Keep codes, state, nonce, verifier and full URLs out of logs, errors, notices and saved data.
3. Use `https://auth.openai.com/api/accounts/authorize` with `response_type=code`, the host ID, `resource=https://api.openai.com/v1` and scopes `openid profile email offline_access resource.invoke chatgpt.tokens.use.direct`. For a new registration only, send `client_id=dynamic_agent_client` and `agent_name_hint=Tureen`. On return visits use that registration's issued ID and omit the name hint.
4. Check the callback's host, path and single-use state even on denial. Reject duplicate parameters, OAuth errors and a missing code before exchange. Require an issued `client_id` on first success. On a return visit it may be absent but must match if present. Keep the issued ID pending, so a failed exchange can start a fresh attempt with it. Send a form POST with `grant_type=authorization_code` to `https://auth.openai.com/api/accounts/oauth/token` with the code, issued ID, verifier, redirect URI and resource. Never exchange with `dynamic_agent_client` or reuse a code.
5. Use a maintained JWT library to [verify the ID token](https://developers.openai.com/siwc/website) against OpenAI's public keys (JWKS). Start from `https://auth.openai.com/.well-known/openid-configuration`. Pin the issuer `https://auth.openai.com` and allowed signing algorithm (RS256 in OpenAI's Python example), check audience against the issued ID, expiry and nonce, and require a verified `sub`. Reject a different identity on reauthorization. Use only trusted HTTPS endpoints, bounded requests and no redirects.
6. Read granted scopes from the token response. A verified identity without `chatgpt.tokens.use.direct` stays signed in with plan use off. Send neither model lists nor inference requests. Only an explicit request to enable it repeats OAuth for the saved client with the full scopes and [the consent prompt](https://developers.openai.com/siwc/token-sharing-open-source/errors-and-recovery). Use `prompt=consent` until OpenAI confirms `force_reconsent` for this integration.

**Build and tests.** Pin the verifier and dependencies in `requirements.lock` and the Flatpak manifest for both architectures, check `tools/check_dependencies.py`, notices and Meson installation. Test with a local issuer and signed fixtures, including key rotation, invalid signature, issuer, audience, expiry, nonce, state, denied consent, substituted client, timeout and late callback. Keep `test_mcp_sign_in`'s existing contract.

**Done when** a fresh registration and a return visit both yield verified results, and an invalid attempt cannot replace a working account or make a model request.

**As built on 2026-12-27 (`104f78a`).** One opaque UUID is kept in `chatgpt-host-id` under the local data folder. A new attempt binds a free loopback port and has ten minutes even when no worker has begun to wait. Cancelling closes the listener but holds the place of a pending registration until its write finishes, so a retry cannot lose its issued ID. The verifier fetches the issuer’s current keys for each exchange. The build pins PyJWT 2.15.1, cryptography 51.0.1, cffi 2.1.1 and pycparser 3.12. The tests use signed local fixtures, a scripted issuer and a real loopback callback. No account was used.

### WP-386. Keep, renew and end a session

**What it builds.** The daemon owns [accounts and sessions](https://developers.openai.com/siwc/token-sharing-open-source/profiles-and-sessions). Add a separate libsecret schema in `src/credentials.py`. Check the keyring before opening a browser. Keep a distinct record per Tureen host, binding the issued client ID to the verified issuer and subject. The issued ID distinguishes workspace registrations, even for identical email addresses. Keep a stable local label for each.

- Save the ID, access and refresh tokens, scopes and [expiry and renewal data](https://developers.openai.com/siwc/token-sharing-open-source/token-reference) together in the keyring. Keep only the opaque host reference and necessary non-secret state outside it. Stage a pending registration separately. Never put tokens in SQLite, settings, exports, logs, errors, model input, tool environments or command output.
- Renew on demand near expiry, respecting `earliest_refresh_at`. Use `grant_type=refresh_token`, the latest refresh token, issued ID and resource, omitting `scope`. Serialize renewal per registration and atomically replace the rotating set. Recheck grants. Cancelling one waiting request must leave a successful rotation intact. Sign-out and deletion must prevent a late result from restoring a session. If saving a replacement fails, stop use and offer reconnection.
- Temporary outages keep credentials. Confirmed revocation or an unusable refresh token stops use and clears unusable tokens. Offer sign-in again with the saved registration. An invalid client needs a registration error. No browser opens on its own.
- **Sign Out** stops new requests and cancels active ones. Attempt revocation of the refresh token with the issued ID at the issuer's discovered `revocation_endpoint`. Bound retries on temporary failures. Clear local tokens even if remote revocation is unconfirmed, say which happened and retain the verified registration for next time. **Delete Host** also forgets the registration. If keyring cleanup fails, keep the host disabled and offer a retry.

**Tests and done when.** With two hosts for the same email, concurrent expiry makes one refresh per session. Restart uses the replacement. Failed reauthorization leaves the original intact. Signing out of one leaves the other and an API key untouched. Race sign-out against refresh and restart, test locked and absent keyrings, and scan every output above for distinctive fake secrets.

**As built on 2026-12-27 (`e97078f`).** The keyring holds the issued ID, verified identity and tokens. A small file named from the local host ID selects the current record and records whether it is safe to use. An interrupted rotation requires reconnection. Sign Out and Delete Host disable use before revocation. If an old keyring record cannot be removed, the host stays disabled across restart until cleanup is retried. A local failure to write that marker can block use only in the current process until the write succeeds. Refresh keeps the ID token verified at sign-in, and accepts a rotating access and refresh pair only. Tests used fake keyring operations and a scripted issuer.

### WP-387. Models and replies on a ChatGPT plan

**What it builds.** A provider in `src/providers/` using WP-386. Share the Responses history, event and usage helpers from `openai_platform.py` where the contracts agree. Give the plan its own request builder, capability checks and errors. Restrict its bearer access token to the following [fixed requests](https://developers.openai.com/siwc/token-sharing-open-source/models-and-inference) with redirects disabled. Obtain it only at send time.

| Request | Contract |
| --- | --- |
| `GET https://api.openai.com/v1/models` | Read `models[]` with `visibility == "list"`, in server order. Display `display_name`, keep and send `slug`. Use this for Test Connection too. Never send a test prompt. |
| `POST https://api.openai.com/v1/responses` | Send `model`, `store: false`, `stream: true` and the needed history as an `input` array on each turn. Map system instructions to `instructions` or developer messages. Keep conversation state locally. |

- **Model choices.** Scope caches and in-flight discoveries in `services.ModelCatalog` and `directory.py` to the host and current registration. Invalidate on change of account, grant or session. Drop stale answers. Check the selected slug before sending, including one from a saved session. Never fill gaps from the API-key catalogue.
- **Capabilities.** Start with text and enable inline images and PDFs only for models known to accept them. Offer reasoning levels only where established. Build from an allowlist checked against the [preview limits](https://developers.openai.com/siwc/token-sharing-open-source/preview-limitations). Omit `previous_response_id`, `conversation`, `background`, `max_output_tokens`, `max_tool_calls`, sampling, logprobs, tier overrides and all other unsupported fields. Hide those controls, reject explicit unsupported requests before sending and keep local context estimates. No call to the input-token counter.
- **Completion.** Stream text and retain reported token counts. Only `response.completed` succeeds. A failed or incomplete response, explicit error, cancellation or lost stream leaves any partial text marked as such. Execute no partial tool call. Never replay a started stream.

**Recovery** for HTTP failures and events, following [OpenAI's error table](https://developers.openai.com/siwc/token-sharing-open-source/errors-and-recovery). Keep status, error shape, code, parameter and request ID where supplied, with secrets redacted. Extend `providers/transport.py` and the event decoder as needed. A plain `detail` is diagnostic text.

| What came back | What Tureen does |
| --- | --- |
| `subscription_sharing_usage_limit_exceeded`, even mid-stream | Pause plan requests and offer **Manage usage** first. Let the person retry after reviewing the limit. Never guess a reset time, suggest another account or switch to a key. |
| `subscription_sharing_user_not_eligible`, policy or scope refusal | Explain the restriction. No repeat request or sign-in loop. |
| Unsupported capability or route | Identify the offending option or operation. Do not retry the same body. |
| Rejected identity or 401 | Check the grant and session under WP-386. A single failed request does not prove revocation. |
| `subscription_sharing_usage_unavailable`, user temporarily unavailable or other temporary 503 | Keep the connection. Use bounded backoff for safe retries. Leave an uncertain submission for the person to retry. |

**Tests and done when.** Script a second turn, a hidden and a removed model, a switch with an outstanding list, each failure above before and during a stream, and a redirect. Assert the full request bodies, destinations and absence of a second chargeable request. Keep `test_openai_platform`, `test_openai_phase` and `test_transport` coverage for today's API keys.

**As built on 2026-12-27 (`b571d8b`).** The provider has no public registry entry yet. It requires an action check even on a warm catalogue, checks again before supplying a token, and rejects a stale session. The picker keeps separate display names and slugs. An unfamiliar model gets text only. Only model discovery retries a temporary failure, once after a quarter of a second. A stream that ends early keeps the unfinished text. Recovery keeps the structured fields and discards server prose, which could echo secrets. The limit pause lasts for the current session in the daemon.

### WP-388. Tools for chats and coding agents

**What it builds.** Give Tureen's own agent a complete tool round trip on this host.

- Advertise only allowed functions in a [Responses namespace](https://developers.openai.com/api/docs/guides/function-calling#defining-namespaces) under `tools`. Map each returned namespace, name and call ID to the offered tool. Assemble streamed arguments and wait for `response.completed` before dispatch. Reject unknown names, mismatched namespaces and duplicate call IDs. Send the call and matching `function_call_output` back in the next request's history.
- Keep Tureen's rules, folder grants, tool approvals, cancellation and limits. Tureen may invoke its configured MCP servers locally. Do not send server credentials or register hosted MCP tools with OpenAI. A client calling Tureen over MCP is a different direction, covered by WP-389.
- Preserve assistant phases and any required reasoning items only for their originating host, model and registration (`providers.base.carried_for`). Exercise the agent loop, sub-agents and summaries. Mark `num_predict` unsupported in `Capabilities.left_out` so `agent/loop.py` and `agent/summary.py` skip their automatic caps. Say when a configured reply cap cannot apply.
- Keep the host's web search off through WP-391. [WP-392](#wp-392-web-search-on-a-chatgpt-plan) adds it with a notice about the unavailable per-request limit. A new chat or agent with [step 18's defaults](step-18.md#wp-379-the-web-on-by-default) must still work. **Fetch Web Page** remains a separate local tool subject to its rules.

**Tests and done when.** A scripted coding agent reads a file in a temporary grant, requests an edit, honours a refusal and finishes with the tool result. Also test approval, parallel calls, a truncated argument, cancellation, compaction and a default new chat. Check the next request for the right IDs, roles and options. Keep the key host's flat tools working.

**As built on 2026-12-27 (`85dfce2`).** The provider offers functions in the `tureen` namespace. The parser checks each call against the offered names, streamed arguments, finished item and completed response before the run sees any of them. A separate random tag beside the session marker associates phases and encrypted reasoning with the local sign-in. It survives restart and ordinary token rotation. A successful new sign-in or a change in scopes replaces it. It grants no permission. [OpenAI’s guide](https://developers.openai.com/api/docs/guides/reasoning) says encrypted content comes with a stateless reply by default. The request omits the legacy `include` field. A positive explicit reply cap is refused before inference. Automatic or zero works without a cap. Host search stays off through WP-391 and Fetch Web Page remains a local tool.

### WP-389. Who may use the plan

**What it builds.** The daemon binds permission to a Tureen action, its initiating connection, the selected registration and, for inference, the run. Check the actual target after resolution and again before handing a token to the transport. A host name, `clientInfo.kind`, the `tab` profile, a paid-host rule or an imported setting alone proves no consent.

| Where the request comes from | Proposed rule |
| --- | --- |
| Manage Hosts or the model picker | Only the person's choice of a connected host, its model list or Test Connection may start discovery. No plan traffic on startup, periodic refresh, completion or an unrelated host scan. |
| Send in a chat, Run in an agent or a prompt recipe | Show the selected account and plan use first. The action covers that task's foreground turns and tool follow-ups on that registration, subject to existing model and tool rules. |
| A sub-agent, Generate Text, a role or a compact | Carry the original caller through every hop. Check again, including automatic compaction and the fallback in `agent/summary.py`. Ask before adding plan use to a run that did not select it. Never silently substitute a key or another registration on failure. |
| The initiating window closes | Offer a separate, initially off choice to let **this run** continue using the plan after closing. Without express consent, cancel active plan work on disconnect and prevent another turn. Stop and Sign Out override permission. |
| Resume, restart or another build taking over | Never restore permission from a draft, saved agent, recipe or settings file. A waiting run needs a fresh user action after restart. Recheck identity and the grant before resuming. |
| An outside client, including `tureen mcp` and MCP over HTTP | Omit these hosts from the client's choices and refuse direct and indirect use, even through a saved agent, wildcard allowlist, tool, role or sub-agent. No approval or paid switch lifts this. |
| Quick Ask | Keep plan use off until [WP-393](#wp-393-quick-ask-on-a-chatgpt-plan) can show the account and authorize one question at a time. |
| A command or any other entry point | Refuse by default. WP-391 adds only the interactive command path. Refuse marked descendants, unattended jobs and unrecognized callers throughout. |

**Where to enforce it.** Follow `engine/calls.py`, `engine/engine.py` (`_start`, `let_go`, resume and compact), `engine/models.py`, `tools/tureen.py`, `agent/subagents.py` and `mcp/agent_runs.py`. Pass the daemon's decision through discovery and inference workers. The local socket checks the peer user, but a client declares its own kind. Bind approvals to the pending operation and check them in the daemon. Do not expose a generic request method or accept a client-supplied “approved” flag.

**Tests and done when.** Use a test registry and count calls at both the credential store and the server. Exercise each row with a cold and a warm catalogue. A refused caller causes zero token lookups, renewals or requests, even through an allowed agent. Close the initiating window with another still open, with and without consent. Check Stop, a paused run across a WP-383 restart and sign-out while queued. Cover `test_mcp_policy`, `test_mcp_agent_runs`, `test_model_tools`, `test_agent_subagents` and `test_compact_writer` by the cases changed.

**As built on 2026-12-27 (`39c2c61`).** The daemon holds a one-use operation for up to two minutes. The initiating connection alone can answer it. A plan request waits in the worker before discovery or inference, including for a role resolved late. A fresh action after restart checks the session again. A local socket verifies the peer user. The protocol does not independently verify that a program running as that user and completing the entire exchange really displayed a prompt. A declared client kind on its own grants nothing. The tests use a scripted transport and count both keyring and server access. Only the test registry offers the provider at this point.

### WP-390. ChatGPT in Manage Hosts and the model picker

**What it builds**

- **A separate host.** Register `chatgpt` in `providers/registry.py`. Fix its address at `https://api.openai.com`. Give it no API-key controls. Refuse key material, address overrides and in-place conversions to or from this type in the daemon and `storage.py`. Leave existing hosts, defaults, keys and history alone. Treat plan use as paid for approvals, with cost unknown. The host's paid switch cannot waive WP-389.
- **Window calls.** Add window-only `hosts/signIn`, `hosts/giveUpSignIn`, `hosts/signOut` and a status read in `engine/hosts.py`, `own.py` and `calls.py`. Mark sensitive calls in `own.SECRET`. Give only the requesting window the one-use browser URL, omitting optional identity hints. Return safe state and a distinct account label separately from `hasKey`. Signal changes by host ID. Refresh `directory.py` and all open views. Update the [engine protocol](../engine-protocol.md).
- **Connection.** In `host_manager.py` and `host_edit_dialog.ui`, save the host first. Before connecting, show Tureen's privacy notice, what goes to OpenAI, what stays locally, plan limits, possible credit use and how to revoke. Follow the [UI guidelines](https://developers.openai.com/siwc/ui-ux-guidelines) for **Continue with ChatGPT**, browser launch and the first successful plan-use confirmation. Opening a view, testing a connection or starting a run never launches sign-in.
- **In use.** Show **Using ChatGPT plan** and **[Manage usage](https://chatgpt.com/settings/usage)** by the model choice in chats, agents and prompt recipes, including when folded. Keep server order here (`widgets/chat_input.py` currently sorts names). Show the active registration unambiguously. Include the plan in a run's status and make Manage usage the primary action at a limit. Never present an estimated API bill or a zero-dollar balance.
- **Portability.** `settings_file.py`, `settings_changes.py` and `export.py` carry only ordinary host choices. A newly imported host starts signed out. Exclude account data, host identifiers issued or generated for OAuth, tokens and consent. An import cannot relink an existing connection or authorize a run.

| What the person sees | Action |
| --- | --- |
| Signed out, or sign-in needed again | Continue with ChatGPT |
| Waiting for the browser | Cancel |
| Signed in, plan use off | Enable plan use or Sign Out |
| Connected | Choose a model, Test Connection, Manage usage or Sign Out |
| Keyring unavailable, connection refused or session ended | Explain the particular cause and how to recover. Keep an existing registration recognizable. |

**Tests and done when.** With a fake browser, exercise each state, two accounts with the same email, cancellation, failed browser launch, stale windows and a single welcome across reauthorization. Test the native and Flatpak browser paths and the keyring portal. A person can complete a two-turn chat and a tool-using agent run without entering a key. Export and reimport into a clean profile, then check that the existing OpenAI host still uses only its key.

**As built on 2026-12-27 (`79358b4`).** The daemon and window use a host name chosen by the person and a distinct local label for each registration, including when two accounts share an email address. Opening a view reads a local marker. After a restart the grant is unchecked until an explicit action verifies it (changed on 2026-12-28 on the user's word: the marker remembers a grant that a sign-in, a check or a renewal saw, after the 64 bytes that earlier builds read, so the window opens on **Using ChatGPT plan**; it permits nothing, each use is still asked for and each request reads the tokens, and a request or a check that finds the grant gone forgets it and tells the window). The initiating window alone can open and finish its sign-in. The daemon remembers whether it has welcomed that registration separately from any consent. The window can clear the usage pause after review without repeating the request. See [the window calls](../engine-protocol.md#hosts). Live sign-in, the desktop keyring and the real browser remain for the person to try.

### WP-391. The terminal and the final checks

- **What it builds.** Let a person use an already connected host in `tureen chat`, `tureen run` and `tureen recipe run` for a prompt recipe. Show the resolved host, model and plan before sending and require a per-run answer through `cli/approver.py`'s foreground terminal or an explicit `--ask-window` request answered in Tureen. Piped input, `--yes` and saved rules cannot answer for the person. With no answer, send nothing. End plan use when that command disconnects. Sign-in stays in Manage Hosts.
- **Discovery and errors.** `tureen models --host NAME` and `tureen hosts test NAME` may fetch that account's catalogue on explicit request. Other listings and shell completion make no ChatGPT calls. Give the sign-in or usage remedy on standard error and a stable failure in the existing JSON form. Keep account details, links for authorization and prompts out of standard output.
- **The pages.** Update the application README and [Hosts and providers](../../../documentation/hosts-and-providers.md), including its matrix and the separate privacy notice. Cover [agents and budgets](../../../documentation/agents.md#cost-and-context), [commands](../../../documentation/command-line.md), the [outside-client exclusion](../../../documentation/mcp-server.md), [settings files](../../../documentation/settings-file.md) and [model updates](../../../documentation/model-updates.md). Distinguish local history from OpenAI's processing. `store: false` alone says nothing about retention or training. Recheck the terms, disclosures and supported requests before release.
- **Tests and done when.** Run the scripted flow through the real daemon protocol in temporary folders, including terminal refusal, piped prompts, a saved agent, a mid-stream quota error, sign-out and restart. A request refused on the plan leaves the API-key server's request count unchanged. Verify both build formats and the 14 translations under the step's test rules. Document any live checks still outstanding.

**As built on 2026-12-27 (`ec85eb5`).** The command listens for a question before starting the task. A terminal answer comes from the controlling terminal while the command is in the foreground. An explicit `--ask-window` routes the private question to one listening main window. The command owns the run in either case. Only a named host gets a plan connection test or model lookup. See [the private calls](../engine-protocol.md#hosts) and [the privacy notice](../../../documentation/hosts-and-providers.md). Rechecked OpenAI’s [terms](https://openai.com/policies/sign-in-with-chatgpt-terms/), [UI guidance](https://developers.openai.com/siwc/ui-ux-guidelines), [sessions](https://developers.openai.com/siwc/token-sharing-open-source/profiles-and-sessions), [requests](https://developers.openai.com/siwc/token-sharing-open-source/models-and-inference) and [preview limitations](https://developers.openai.com/siwc/token-sharing-open-source/preview-limitations). All checks here use scripted replies. The desktop, live sign-in, account eligibility, usage and remote revocation remain for [the person to try](#try-the-chatgpt-host).

### WP-392. Web search on a ChatGPT plan

**Planned on 2026-12-27, after WP-391.** OpenAI's [preview limitations](https://developers.openai.com/siwc/token-sharing-open-source/preview-limitations) allow web search subject to the model and account or workspace policy. The subscription route rejects `max_tool_calls`, which Tureen's API-key host uses to limit the searches in one request.

**What it builds**

- **When to offer it.** Enable **Web search by the host** for supported models in the selected registration. Keep unfamiliar models text-only. Use the existing chat and agent switches, defaults and recipe choices. Preserve WP-389's caller checks and WP-391's consent rules. Keep outside MCP clients excluded.
- **Permission.** Use `chat_run.search_offered` and `Executor.permit` with the existing Network access rules. Keep the chat's remembered answer for the same host and the agent's once-per-run decision. If refused or unanswered, continue without search. Approval to use the ChatGPT plan alone grants no network permission.
- **What the person sees.** Beside the switch and in the approval question, explain that searches use the ChatGPT plan and Tureen cannot limit the number in one reply. Replace the API pricing sentence for this host, including in terminal approvals. Mark **Host web searches in one request** (`limits.host_searches`) as inapplicable here. Keep its saved value and enforcement on the OpenAI API-key host.
- **Request.** In `src/providers/chatgpt.py`, separate the approved `web_search` entry from local functions before building their namespace. Send `{"type":"web_search"}` alongside that namespace, or alone, in the same streaming Responses request. Request `web_search_call.action.sources` in `include` when search is offered. Never send `max_tool_calls`, `max_uses` or the remaining budget. Leave requests without search unchanged.
- **Reply.** Teach `chatgpt_tools.Round` to distinguish [hosted search events and URL citations](https://developers.openai.com/api/docs/guides/tools-web-search) from function calls. Reuse `openai_platform.py`'s search and citation readers. Show each query, its returned results or failure, and clickable citations. Keep them in the timeline on reopening. Never dispatch a hosted search locally or replay it as a function call.
- **Counting.** After `response.completed`, use `write_searches` and `Executor.host_calls` to count each reported search once against **Maximum tool calls** (`limits.max_tool_calls`), including failed searches. Opening a result adds no search. One reply can exceed the remaining budget. Record all its searches and withhold search on later requests while the budget is exhausted.
- **Failure.** On a model or workspace refusal, explain that search is unavailable and let the person retry with it off. Follow WP-387 for quota errors and interrupted streams. An unfinished reply may have consumed plan usage even when Tureen has no final count. Never resend automatically or fall back to an API key.

**Tests and done when.** Extend the scripted cases in `test_chatgpt_provider`, `test_chatgpt_tools` and `test_host_search`. Check search alone and beside a local function, disabled and refused search, missing permission, an unsupported model, repeated stream events, a failed search and a mid-stream limit. With one call left and two searches in the reply, both appear once and the next request omits search. Check the notice in the window and terminal and retain `test_openai_search`'s API-key cap.

**The pages.** Update [Chats](../../../documentation/chats.md#web-search-by-the-host), [Agents](../../../documentation/agents.md#web-search-by-the-host) and the [host comparison](../../../documentation/hosts-and-providers.md#what-each-host-type-supports) with eligibility, what leaves the computer and how the two limits differ.

**As built on 2026-12-27 (`a68b195`).** Eligibility requires a known model slug in the registration’s catalogue that supports search. The existing Network decision is separate from the plan question. A request with permission offers the hosted search alongside any namespace and asks for sources. It sends no search count or budget. Completed hosted calls are read by ID and recorded once through the usual tool log. A failed search counts. Opening a page does not. Tureen can withhold search on the next request, but cannot enforce a cap within a reply. Answer text stays unchanged. The timeline draws numbered links from the saved annotations. See [the two limits](../../../documentation/chats.md#web-search-by-the-host). The group used one ARM run. Search uses the existing permission, tool and reply events, and adds two window tests. The four window cases passed by name with 29 delayed handoffs.

### WP-393. Quick Ask on a ChatGPT plan

**Planned on 2026-12-27, after WP-391.** [Quick Ask](../../../documentation/desktop.md#quick-ask) already sends a plain chat through `chat_run.send_params(..., quick=True)`. Use WP-387's streaming replies, WP-389's permission checks and WP-390's account display.

**What it builds**

- **Model choice.** Offer eligible ChatGPT models in the Quick Ask picker and **Quick ask model** in Preferences. When `quick_ask.model` is unset, resolve **Default model** on the default host. Show the actual host, account, workspace and model beside the question, with **Using ChatGPT plan** and **Manage usage**, even when Quick Ask runs alone.
- **One question at a time.** The shortcut, menu and `tureen quick-ask` only open or focus the window. Opening it starts no sign-in, discovery or inference. Extend WP-389 to cover a question submitted in that window, including an explicit **Retry**. The `quick` flag alone grants nothing. Keep `_check_quick` in force. Send text only, without tools, web search, Knowledge or attachments.
- **Check before sending.** `src/quick_ask.py` reads the settings again for each question. If the resolved host, registration or model differs from the one shown, keep the question, show the change and wait for a fresh send. Have the daemon recheck the registration and permission. Never silently switch accounts or use an API key.
- **Recovery.** Use WP-386's renewal. If sign-in or plan access is needed, direct the person to **Manage Hosts**. Offer the picker for an unavailable model and **Manage usage** first at a limit. Keep an interrupted answer visible and never repeat the request automatically.
- **Temporary exchange.** Follow-ups keep the earlier turns. **Stop** keeps the partial answer. Closing cancels and discards the exchange even if the main window stays open. Allow no background continuation. **Continue in Tureen** moves the exchange into an ordinary chat once, without resending or granting permission for another turn.

**Tests and done when.** Extend `test_quick_ask`, `test_quick_ask_command` and `test_quick_session` with scripted replies. Check both model choices, opening without a request, a changed default, sign-out between turns, a limit and explicit retry. Close mid-stream and check cancellation and absence from history. Continue a completed exchange and check there is one saved chat and no extra request. Cover the OpenAI API-key host alongside ChatGPT.

**The pages.** Update [Quick Ask](../../../documentation/desktop.md#quick-ask) and the [host comparison](../../../documentation/hosts-and-providers.md#what-each-host-type-supports). Explain that closing removes Tureen's temporary copy and that a question already sent can still count against the plan.

**As built on 2026-12-27 (`420dd06`).** The window shows the local name chosen for the account or workspace and the registration label from WP-390. It checks the resolved selection again on Send and Retry. The daemon compares the host, model and generation and asks the initiating Quick Ask window to allow that question once. The bar stays visible between turns. A plan answer must finish or be stopped before Continue in Tureen. A programmatic close cancels even with a decision open. See [the private notice](../engine-protocol.md#hosts) and [Quick Ask](../../../documentation/desktop.md#quick-ask). The live shortcut, sign-in and plan remain for [the person to try](#try-quick-ask).

### What CI found on the ChatGPT packages

**2026-12-27, `7e9971b`.** Three jobs on WP-389 failed. The four tests now hold both discovery replies until the disconnect, bring the compact button into view and accept the new model-check argument in two stand-ins. The cases passed by name, including three window runs and a delayed run. See [the baseline](baseline.md).

**2026-12-27, `5dedad2`.** Gemini keeps its place after Anthropic. The declaration test can now accommodate the new ChatGPT host that follows it. A second compact test now finds its button immediately before pressing it. Both changes passed by name, including three window runs and a delayed run. All ten CI jobs then passed.

**2026-12-27, `ed83ea1`.** With WP-392 the model used by the planner and the paused agent could search the web. Both tests waited for completion while the agent waited for Network permission. They now switch off search. A separate case still answers the Network question. Both cases passed by name three times and once under delay. The three runs with ARM for WP-393 include this change.

**Wide checks through WP-391, 2026-12-27.** The daemon now asks a particular window about a plan operation and the window can answer for a command. These new notices call for three runs with ARM, on `ec85eb5`, `337996a` and `b5151a4`. The latter two are empty commits. All six changed window test files passed under the delay aid, one at a time. Of 283 tests, the two files for model capabilities and OpenAI had no handoff to delay. See [the baseline](baseline.md). All three CI runs passed all 15 jobs, including both Flatpak architectures and Python 3.11 without GTK.

**Wide checks for WP-393, 2026-12-27.** The new `quick` action on a private question and eight new window cases call for three runs with ARM, on `420dd06`, `fddd350` and `8fa3a30`. The last two commits are empty. Both changed window test files ran once under delay, one at a time. All 42 Quick Ask cases passed. Four of five command cases passed at first. The main-window child cleared the scratch Python path and could not import PyJWT. A temporary Python environment pointing to the same scratch dependencies let that case pass by name. The aid delayed no handoffs in the isolated rerun. See [the baseline](baseline.md). All three CI runs passed all 15 jobs, including the two WP-392 cases on both architectures. The run stopped here on 2026-12-27.

### What CI found after the two packages (2026-12-27)

- **The run command's tests** failed in three jobs on both commits, 53 errors in all, every one a base folder that was gone: a fault of the tests' own teardown, older than this step, which showed once the new file `test_build_stamp` moved two test files into one of CI's parts. Mended in `b2be9ef`. Neither package's code failed.
- **Open Memory opened nothing.** One ARM job failed in `test_memory_page`, which led to a fault of step 17 ([WP-375](step-17.md)): in the dialog of the notes a run read, **Open Memory** closed the dialog and did not open Preferences, since a closing dialog finds no action of the window. Its tests had activated the action by hand. Mended in `5dc58bf`: the button opens the page, then closes the dialog. **For the user to try:** an agent's run that read notes, its head "Read n notes", then **Open Memory**, in the tab and in the Activity window.
- **A chat view test that answered too early** timed out once on ARM (`test_edits_made_while_the_writer_holds_an_error_are_stored_after_retry`): the test pressed Retry before the window had been told of the failed draft. A fault of the test alone, mended in `ceae9bd`.
- **The last run, on `ceae9bd` `[arm]`, is green in all fifteen jobs.** The wide run of this set: three runs with ARM were made in effect, each a push that was needed, so no empty commit was added; the window tests the set added or changed were each run under the delay aid by name, and no file whole. The lead's choice: the set added four window tests and changed how the window is told of one thing, the daemon going for another build.

## Stop and look

The user's first stop stays after WP-384.

0. **Once more by hand:** with `.venv` active, build and install; then end the daemon that runs from before this package, which has no stamp and is never asked: close Tureen and everything attached to it (Claude Code's `tureen` bridge among them) and wait half a minute, or log out and in. `ps` shows `tureen daemon` with its start time.
1. Close the window, install a changed build at the same version, start Tureen with Claude Code's bridge attached: the new code runs without the daemon being ended by hand.
2. Install the same code again: the daemon stays.
3. The same with a run working: what the window says, and how the run is shown.
4. A new chat beside a new agent, in a tall window: the same half.
5. With a window of the old build left open, install a changed build and run `tureen tools list` in a terminal: the list as ever, and one line on standard error that says another build is running and in use (added on 2026-12-27, as built).

What the build found for the user is under [WP-383](#wp-383-a-daemon-that-gives-way-to-a-new-build), points A to F.

### Try the ChatGPT host

**Second stop, after WP-391.** The person chooses whether to try live sign-in and spend any plan allowance. Keep account details, callback URLs and credentials out of the report.

1. Add ChatGPT beside an existing OpenAI host. Cancel once. Sign in and, where offered, decline plan use. Check that no model request goes out. Enable it deliberately and check the account, workspace and welcome.
2. Test Connection, choose a listed model and send two short turns. Reopen Tureen and continue. Check **Manage usage** against ChatGPT's settings. Listing models alone does not prove a reply works.
3. Give an agent a small coding task in a disposable folder. Check the tool approval and the choice about continuing after close. Try the same host from a terminal. Confirm an outside MCP client cannot select it.
4. Sign out locally and sign in again. To remove access in ChatGPT, use **Settings → Security and login → Sign in with ChatGPT → Disconnect**. On the next confirmed refusal Tureen should offer reconnection. Check the OpenAI API-key host is unchanged.

### Try web search

**After WP-392, if the person chooses to spend plan allowance.** In a ChatGPT chat, decline web search and check that the reply proceeds without it. In a fresh chat, allow it, ask for a current fact with sources and open a citation. Check the query and results after reopening. In an agent run, check the warning and the tool count. Switch to the OpenAI API-key host and check that its per-request limit still applies.

### Try Quick Ask

**After WP-393, if the person chooses to spend plan allowance.** With the main window closed, open Quick Ask by shortcut. Choose a ChatGPT model, check the account and plan indicator, ask a question and stop the reply. Close and check that no chat was saved. With ChatGPT as the default, choose **Default model**, ask two related questions and use **Continue in Tureen**. Check that both turns appear in one chat.

## Left out of this step

| | Matter | Why |
| --- | --- | --- |
| 1 | An open window that notices an install by itself | Point 3 |
| 2 | A bridge that connects again after a take-over | Not asked; an update between versions ends it too |
| 3 | ChatGPT as a general API, relay or shared account | Outside the terms. Keep the API-key host for separately authorized API use. |
| 4 | Embeddings, image generation, Decisions, file uploads, transcription, exact counts and hosted MCP on the plan | Outside the two documented routes or excluded by the preview. Inline image and PDF inputs are separate. |
| 5 | Comparisons, model conversations and unattended automation on this host | Revisit how each surface shows and obtains consent before enabling it. |

## Related

- [Development plan](README.md), [package proposals](package-proposals.md), [step 18](step-18.md), [step 3](step-3.md) (a command and an older daemon), [agent brief](agent-brief.md), [lead prompt](lead-prompt.md).
