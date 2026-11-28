#!/usr/bin/env python3
"""D4 stand-in for `tureen mcp`: a stdio MCP server with `json` and hand-written checks.

Standard library only. One JSON-RPC message per line on stdin, one per line on
stdout, nothing else on stdout. It answers both protocol forms:

- revisions up to 2025-11-25: `initialize`, `notifications/initialized`,
  `tools/list`, `tools/call`, `ping`;
- revision 2026-07-28: every request carries its version and capabilities in
  `params._meta`; results carry `resultType`.

The tools are stand-ins for the five the MCP server plan offers; calling one
returns a fixed text. The checks are the ones a hand-written server would make
before dispatch: the envelope, the method, the params' required fields and
their types, and the version.

At end of input it writes one line to stderr, `D4MEM {json}`, with its peak
and current RSS (from /proc/self/status) and how long its imports took.
"""

import time

T0 = time.perf_counter()

import json  # noqa: E402
import sys  # noqa: E402

T_IMPORTED = time.perf_counter()

HANDSHAKE_VERSIONS = ("2024-11-05", "2025-03-26", "2025-06-18", "2025-11-25")
MODERN_VERSIONS = ("2026-07-28",)
META_VERSION = "io.modelcontextprotocol/protocolVersion"
META_CAPS = "io.modelcontextprotocol/clientCapabilities"
SERVER_INFO = {"name": "tureen-standin-json", "version": "0.0.0"}

PARSE_ERROR, INVALID_REQUEST, METHOD_NOT_FOUND, INVALID_PARAMS = -32700, -32600, -32601, -32602


def _obj(props, required=()):
    return {"type": "object", "properties": props, "required": list(required),
            "additionalProperties": False}


TOOLS = [
    {"name": "tureen.chat", "title": "Ask a model",
     "description": "Send a prompt to one of Tureen's configured models and return its answer.",
     "inputSchema": _obj({"prompt": {"type": "string"}, "model": {"type": "string"},
                          "host": {"type": "string"}}, ["prompt"]),
     "annotations": {"readOnlyHint": True, "openWorldHint": True}},
    {"name": "tureen.list_models", "title": "List models",
     "description": "List the models available on each configured host.",
     "inputSchema": _obj({"host": {"type": "string"}}),
     "outputSchema": _obj({"models": {"type": "array", "items": _obj(
         {"host": {"type": "string"}, "name": {"type": "string"}}, ["host", "name"])}},
         ["models"]),
     "annotations": {"readOnlyHint": True}},
    {"name": "tureen.search_knowledge", "title": "Search a knowledge collection",
     "description": "Search one of the user's knowledge collections and return matching passages.",
     "inputSchema": _obj({"collection": {"type": "string"}, "query": {"type": "string"},
                          "limit": {"type": "integer", "minimum": 1, "maximum": 50}},
                         ["collection", "query"]),
     "annotations": {"readOnlyHint": True}},
    {"name": "tureen.run", "title": "Start an agent run",
     "description": "Start an agent run with a goal and return its result when it ends.",
     "inputSchema": _obj({"goal": {"type": "string"}, "workdir": {"type": "string"},
                          "model": {"type": "string"}}, ["goal"]),
     "annotations": {"readOnlyHint": False, "destructiveHint": True}},
    {"name": "tureen.read_artifact", "title": "Read an artifact",
     "description": "Read an artifact stored in this session by its reference.",
     "inputSchema": _obj({"ref": {"type": "string", "pattern": "^[a-z]+#[0-9]+$"}}, ["ref"]),
     "annotations": {"readOnlyHint": True}},
]
TOOL_NAMES = {t["name"] for t in TOOLS}


class RpcError(Exception):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code
        self.message = message


def need(cond, msg, code=INVALID_PARAMS):
    if not cond:
        raise RpcError(code, msg)


def check_impl(v, where):
    need(isinstance(v, dict), f"{where} must be an object")
    need(isinstance(v.get("name"), str), f"{where}.name must be a string")
    need(isinstance(v.get("version"), str), f"{where}.version must be a string")


def check_envelope(msg):
    need(isinstance(msg, dict), "message must be an object", INVALID_REQUEST)
    need(msg.get("jsonrpc") == "2.0", "jsonrpc must be '2.0'", INVALID_REQUEST)
    need(isinstance(msg.get("method"), str), "method must be a string", INVALID_REQUEST)
    if "id" in msg:
        rid = msg["id"]
        need(isinstance(rid, (str, int)) and not isinstance(rid, bool),
             "id must be a string or an integer", INVALID_REQUEST)
    params = msg.get("params")
    need(params is None or isinstance(params, dict), "params must be an object", INVALID_REQUEST)
    return params or {}


def version_of(params, negotiated):
    """The form a request uses: its own _meta in 2026-07-28, else the handshake's."""
    meta = params.get("_meta")
    if isinstance(meta, dict) and META_VERSION in meta:
        ver = meta[META_VERSION]
        need(isinstance(ver, str), "protocolVersion must be a string")
        need(ver in MODERN_VERSIONS or ver in HANDSHAKE_VERSIONS,
             f"unsupported protocol version {ver!r}")
        need(isinstance(meta.get(META_CAPS), dict), "clientCapabilities are required")
        return ver
    return negotiated


def handle(method, params, ver):
    modern = ver in MODERN_VERSIONS
    if method == "initialize":
        need(isinstance(params.get("protocolVersion"), str), "protocolVersion must be a string")
        need(isinstance(params.get("capabilities"), dict), "capabilities must be an object")
        check_impl(params.get("clientInfo"), "clientInfo")
        asked = params["protocolVersion"]
        agreed = asked if asked in HANDSHAKE_VERSIONS else HANDSHAKE_VERSIONS[-1]
        return agreed, {"protocolVersion": agreed,
                        "capabilities": {"tools": {"listChanged": False}},
                        "serverInfo": SERVER_INFO,
                        "instructions": "Tureen's models, knowledge and runs."}
    need(ver is not None, "no protocol version: send initialize or _meta", INVALID_REQUEST)
    if method == "ping" and not modern:
        return None, {}
    if method == "tools/list":
        cur = params.get("cursor")
        need(cur is None or isinstance(cur, str), "cursor must be a string")
        res = {"tools": TOOLS}
        if modern:
            res.update(resultType="complete", cacheScope="private", ttlMs=0)
        return None, res
    if method == "tools/call":
        name = params.get("name")
        need(isinstance(name, str), "name must be a string")
        args = params.get("arguments")
        need(args is None or isinstance(args, dict), "arguments must be an object")
        need(name in TOOL_NAMES, f"unknown tool {name!r}")
        res = {"content": [{"type": "text", "text": f"{name} ran with {json.dumps(args)}"}],
               "isError": False}
        if modern:
            res["resultType"] = "complete"
        return None, res
    raise RpcError(METHOD_NOT_FOUND, f"method not found: {method}")


def mem():
    out = {}
    try:
        with open("/proc/self/status") as f:
            for line in f:
                k, _, v = line.partition(":")
                if k in ("VmHWM", "VmRSS"):
                    out[k] = int(v.split()[0])
    except OSError:
        pass
    return out


def main():
    out = sys.stdout
    negotiated = None
    for raw in sys.stdin.buffer:
        if not raw.strip():
            continue
        rid = None
        try:
            try:
                msg = json.loads(raw)
            except ValueError:
                raise RpcError(PARSE_ERROR, "parse error")
            params = check_envelope(msg)
            rid = msg.get("id")
            method = msg["method"]
            if "id" not in msg:  # a notification
                if method == "notifications/initialized":
                    pass
                continue
            ver = version_of(params, negotiated)
            agreed, result = handle(method, params, ver)
            if agreed:
                negotiated = agreed
            reply = {"jsonrpc": "2.0", "id": rid, "result": result}
        except RpcError as e:
            reply = {"jsonrpc": "2.0", "id": rid, "error": {"code": e.code, "message": e.message}}
        out.write(json.dumps(reply, separators=(",", ":")) + "\n")
        out.flush()
    sys.stderr.write("D4MEM " + json.dumps({**mem(), "import_s": T_IMPORTED - T0,
                                             "modules": len(sys.modules)}) + "\n")


if __name__ == "__main__":
    main()
