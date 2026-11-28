"""A stdio MCP server that speaks only the initialize form (2025-11-25), for E11.

argv: MODE LOGFILE
  silent  - never answers server/discover
  error   - answers server/discover with -32601 Method not found
  exit    - exits as soon as server/discover arrives
Every line received is logged with the time since this process started.
"""
import json
import os
import sys
import time

T0 = time.monotonic()
MODE, LOG = sys.argv[1], sys.argv[2]


def log(event):
    with open(LOG, "a") as f:
        f.write(json.dumps({"pid": os.getpid(), "t": round(time.monotonic() - T0, 3),
                            "wall": round(time.time(), 3), **event}) + "\n")


def send(obj):
    sys.stdout.write(json.dumps(obj) + "\n")
    sys.stdout.flush()


log({"event": "start", "mode": MODE})
for line in sys.stdin:
    try:
        msg = json.loads(line)
    except ValueError:
        log({"event": "bad-json"})
        continue
    method = msg.get("method")
    log({"event": "recv", "method": method, "id": msg.get("id"),
         "version": (msg.get("params") or {}).get("protocolVersion")})
    if method == "server/discover":
        if MODE == "exit":
            log({"event": "exiting"})
            sys.exit(0)
        if MODE == "error":
            send({"jsonrpc": "2.0", "id": msg["id"],
                  "error": {"code": -32601, "message": "Method not found"}})
        continue
    if method == "initialize":
        send({"jsonrpc": "2.0", "id": msg["id"], "result": {
            "protocolVersion": "2025-11-25",
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "e11-probe", "version": "0"}}})
    elif method == "tools/list":
        send({"jsonrpc": "2.0", "id": msg["id"], "result": {"tools": []}})
    elif method == "ping":
        send({"jsonrpc": "2.0", "id": msg["id"], "result": {}})
    elif "id" in msg and method:
        send({"jsonrpc": "2.0", "id": msg["id"],
              "error": {"code": -32601, "message": "Method not found"}})
log({"event": "eof"})
