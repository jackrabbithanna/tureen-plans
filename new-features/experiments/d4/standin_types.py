#!/usr/bin/env python3
"""D4 stand-in for `tureen mcp`: a stdio MCP server that parses and builds every message with `mcp_types`.

Needs `mcp_types` (and so pydantic) on sys.path; nothing else from the SDK.
Same behaviour as standin_json.py: the same tools, both protocol forms, one
JSON-RPC message per line.

Every incoming line is decoded with `mcp_types.jsonrpc.jsonrpc_message_adapter`.
Requests are checked against their protocol form with
`mcp_types.methods.parse_client_request(method, version, params)`, which
validates the per-version wire shape and returns the version-free model;
notifications with `parse_client_notification`. Every result is built with
`mcp_types.methods.serialize_server_result(method, version, data)` and
written as a `JSONRPCResponse`. This is what "own transports on the SDK's
types" would do on each message.

`mcp_types.methods` imports both protocol-form modules, so they are all
imported at start, as a server that answers both forms needs.

At end of input it writes one line to stderr, `D4MEM {json}`, with its peak
and current RSS (from /proc/self/status) and how long its imports took.
"""

import time

T0 = time.perf_counter()

import json  # noqa: E402
import sys  # noqa: E402

import pydantic  # noqa: E402
from mcp_types import jsonrpc as J  # noqa: E402
from mcp_types import methods as M  # noqa: E402
from mcp_types import version as V  # noqa: E402
from mcp_types import PROTOCOL_VERSION_META_KEY  # noqa: E402

T_IMPORTED = time.perf_counter()

SERVER_INFO = {"name": "tureen-standin-types", "version": "0.0.0"}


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


def version_of(params, negotiated):
    meta = (params or {}).get("_meta")
    if isinstance(meta, dict) and PROTOCOL_VERSION_META_KEY in meta:
        return meta[PROTOCOL_VERSION_META_KEY]
    return negotiated


def handle(req, ver):
    """req is the version-free model parse_client_request returned."""
    method = req.method
    modern = ver in V.MODERN_PROTOCOL_VERSIONS
    if method == "initialize":
        asked = req.params.protocol_version
        agreed = asked if asked in V.HANDSHAKE_PROTOCOL_VERSIONS else V.LATEST_HANDSHAKE_VERSION
        return agreed, {"protocolVersion": agreed,
                        "capabilities": {"tools": {"listChanged": False}},
                        "serverInfo": SERVER_INFO,
                        "instructions": "Tureen's models, knowledge and runs."}
    if method == "ping":
        return None, {}
    if method == "tools/list":
        res = {"tools": TOOLS}
        if modern:
            res.update(resultType="complete", cacheScope="private", ttlMs=0)
        return None, res
    if method == "tools/call":
        name = req.params.name
        if name not in TOOL_NAMES:
            raise RpcError(J.INVALID_PARAMS, f"unknown tool {name!r}")
        res = {"content": [{"type": "text",
                            "text": f"{name} ran with {json.dumps(req.params.arguments)}"}],
               "isError": False}
        if modern:
            res["resultType"] = "complete"
        return None, res
    raise RpcError(J.METHOD_NOT_FOUND, f"method not found: {method}")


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


def write(out, model):
    out.write(model.model_dump_json(by_alias=True, exclude_none=True) + "\n")
    out.flush()


def main():
    out = sys.stdout
    negotiated = None
    for raw in sys.stdin.buffer:
        if not raw.strip():
            continue
        rid = None
        try:
            try:
                msg = J.jsonrpc_message_adapter.validate_json(raw)
            except pydantic.ValidationError as e:
                raise RpcError(J.INVALID_REQUEST if raw.lstrip().startswith(b"{") else J.PARSE_ERROR,
                               f"bad message: {e.error_count()} errors")
            if isinstance(msg, J.JSONRPCNotification):
                ver = version_of(msg.params, negotiated)
                if ver:
                    try:
                        M.parse_client_notification(msg.method, ver, msg.params)
                    except (KeyError, ValueError, pydantic.ValidationError):
                        pass  # notifications get no answer either way
                continue
            if not isinstance(msg, J.JSONRPCRequest):
                continue  # responses to requests we never send
            rid = msg.id
            if msg.method == "initialize":
                asked = (msg.params or {}).get("protocolVersion")
                ver = asked if asked in V.HANDSHAKE_PROTOCOL_VERSIONS else V.LATEST_HANDSHAKE_VERSION
            else:
                ver = version_of(msg.params, negotiated)
                if ver is None:
                    raise RpcError(J.INVALID_REQUEST, "no protocol version: send initialize or _meta")
            try:
                req = M.parse_client_request(msg.method, ver, msg.params)
            except KeyError:
                raise RpcError(J.METHOD_NOT_FOUND, f"method not found: {msg.method}")
            except ValueError as e:  # pydantic.ValidationError is a ValueError
                raise RpcError(J.INVALID_PARAMS, str(e).splitlines()[0])
            agreed, data = handle(req, ver)
            if agreed:
                negotiated = agreed
            result = M.serialize_server_result(msg.method, ver, data)
            write(out, J.JSONRPCResponse(jsonrpc="2.0", id=rid, result=result))
        except RpcError as e:
            write(out, J.JSONRPCError(jsonrpc="2.0", id=rid,
                                      error=J.ErrorData(code=e.code, message=e.message)))
    sys.stderr.write("D4MEM " + json.dumps({**mem(), "import_s": T_IMPORTED - T0,
                                             "modules": len(sys.modules)}) + "\n")


if __name__ == "__main__":
    main()
