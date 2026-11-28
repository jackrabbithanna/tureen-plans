# E11: how long clients wait for an answer to `server/discover`

Measured and read on 2026-11-27, on the Raspberry Pi 5 (Ubuntu 26.04.1). The question is in [Open questions](../../open-questions-before-development.md) as E11, raised by [E3](../../mcp-server.md#which-form-clients-send-e3).

## Short answer

| Client | Waits for a silent server | Then | Remembers it | How it was found |
| --- | --- | --- | --- | --- |
| Claude Code 2.1.332 | **3.0 s**, counted from when it starts the server | `initialize` at 2025-11-25 on the same pipe, without restarting the server | Yes, 7 days: the next connection sends `initialize` at once | Measured |
| goose (`rmcp` 3.11.0) | **10 s** (`DEFAULT_AUTO_DISCOVER_TIMEOUT`) | `initialize` at 2025-11-25 on the same pipe | No: every connection probes again | Source |

A server that refuses the probe with an error loses nothing. Claude Code sent `initialize` 8 ms later and probed again on the next connection. A server that exits on the probe is restarted at once with `initialize`, and then remembered for 7 days.

## Claude Code, measured

`probe_server.py` is a stdio server that answers only the `initialize` form. In one of three modes it ignores `server/discover`, refuses it with -32601, or exits when it arrives. It logs every line it receives, with the time since it started. Each run used its own empty configuration (`CLAUDE_CONFIG_DIR` in the scratch folder) and `claude mcp list`, which health-checks each configured server without calling a model. Telemetry and non-essential traffic were switched off. `~/.claude.json` and `~/.claude/settings.json` were unchanged afterwards (modification times checked).

| Mode | First connection | Second connection |
| --- | --- | --- |
| Ignores the probe | `server/discover` at 0.0 s; `initialize` at 2.98 s, same process | `initialize` at 0.0 s, no probe |
| Refuses the probe | `initialize` at 0.008 s | Probe again, `initialize` at 0.006 s |
| Exits on the probe | A new process at once, sent `initialize` at 0.0 s | `initialize` at 0.0 s, no probe |

The probe arrived as the server read its first line, so the 3 s is counted from about when the client starts the process. With `MCP_TIMEOUT=10000` the wait was still 2.98 s. With `MCP_TIMEOUT=1500` it was 0.48 s. So the wait looks capped at 3 s and shortened when the connect timeout is short, perhaps to a third of it, but that is from two points only. At the default `MCP_TIMEOUT` (30 s) it is 3 s.

The changelog agrees: "after one slow connect they are remembered for 7 days and connected the older way without the wait" (2.1.292), and "a server that dies in under 3s for its own reason is also pinned to the legacy handshake for 7 days" (2.1.318).

## goose, read

goose (`crates/oi-kit-agent/src/mcp/client.rs`) connects with `ClientLifecycleMode::Auto` through `serve_with_lifecycle` from `rmcp` 3.11.0, the version in its `Cargo.lock`. In `rmcp` (`crates/rmcp/src/service/client.rs`, tag `rmcp-v3.11.0`), `Auto` wraps the probe in `tokio::time::timeout(DEFAULT_AUTO_DISCOVER_TIMEOUT, …)`, which is 10 seconds. On a timeout, or an answer that marks the server as legacy, it runs the `initialize` handshake on the same transport. Nothing in goose stores the outcome. goose isn't installed here, so this was not measured.

## What it means for Tureen

- `tureen mcp` answers `server/discover` itself, so a fast daemon never meets these limits.
- The limit that matters is **Claude Code's 3 s from spawn**, for a bridge that must start the daemon first. If the probe's answer comes later, Claude Code goes on with `initialize`, which Tureen also answers, and uses only that form with Tureen for 7 days. Nothing breaks; the newer form is lost for a week.
- So 3 s is a target for D5: `flatpak run`, the bridge, and a cold daemon start up to its first answer, on the slowest machine. D4 measured 145 ms for `flatpak run` and 0.5 s to import the runtime in the Flatpak. Opening the database and the rest of the start were not measured.
- goose's 10 s is far from that, and it remembers nothing, so it costs at most one slow start each time.

## Not covered

- Whether a late answer (after 3 s) also pins the server for 7 days. Only silence was tested.
- The rule behind the shorter wait with a short `MCP_TIMEOUT`.
- Codex, whose 2026-07-28 support is behind an off-by-default flag.
- Other machines.
