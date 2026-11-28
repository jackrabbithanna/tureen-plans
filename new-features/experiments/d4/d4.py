#!/usr/bin/env python3
"""D4: what do `mcp-types` and pydantic weigh for `tureen mcp`?

Standard library only. Measures, on this machine, in two places:

- the host's Python (what a native install uses), and
- the installed Tureen Flatpak's Python (the runtime's), made to see the
  packages for one run only with `flatpak run --filesystem=<dir>:ro
  --env=PYTHONPATH=...` (or the same variable set by the inner driver for its
  children). No override.

    d4.py run [--app ID] [--parts first|all] [--runs 30] [--scratch DIR]
              [--keep-scratch] [--sdk-clone DIR] [--out-dir DIR]
    d4.py report FILE.jsonl
    d4.py inner TASK.json        (the timing driver; run by `run`)
    d4.py bench                  (per-message cost; run by `run`)
    d4.py compat                 (pydantic/mcp-types compatibility; run by `run`)

Downloads (wheels only, from files.pythonhosted.org, and PyPI's JSON
metadata) go into a new ~/d4-experiment-* folder, which is removed at the end
unless --keep-scratch is given. Installs are `pip install --target` or a venv
in that folder, always `--no-index --find-links` against the downloaded
wheels. Nothing is installed on the system or in the user's site-packages.
The scripts (this file and the stand-in servers next to it) stay where they
are and are given to the Flatpak read-only.

Every command is recorded with its exit code, stdout, stderr and time; timing
series keep every time and the machine's load around them. `report` prints
the tables from the JSONL alone.
"""

import argparse
import ctypes
import difflib
import filecmp
import hashlib
import io
import json
import lzma
import os
import platform
import re
import selectors
import shutil
import signal
import statistics
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.request
import zipfile
import zlib
from pathlib import Path

DEFAULT_APP = "io.github.jackrabbithanna.Tureen"
HERE = os.path.dirname(os.path.abspath(__file__))
MARK = "D4JSON "
MAX_OUT = 8000
HOME = str(Path.home())

# Packages D4 is about. Their Ubuntu names are python3-<name>.
CORE_PKGS = ["mcp-types", "pydantic", "pydantic-core", "typing-extensions",
             "annotated-types", "typing-inspection"]
UBUNTU_PKGS = ["python3-pydantic", "python3-pydantic-core", "python3-typing-extensions",
               "python3-annotated-types", "python3-typing-inspection"]
RUNTIME_LOOK_FOR = ["pydantic", "pydantic_core", "typing_extensions", "annotated_types",
                    "typing_inspection", "mcp", "mcp_types", "anyio", "httpx", "httpx2",
                    "starlette", "uvicorn", "jsonschema"]
CPYTHONS = ["311", "312", "313", "314", "315"]

HS_VERSION = "2025-11-25"
NEW_VERSION = "2026-07-28"
META_VERSION = "io.modelcontextprotocol/protocolVersion"
META_CAPS = "io.modelcontextprotocol/clientCapabilities"
META_INFO = "io.modelcontextprotocol/clientInfo"

# ---------------------------------------------------------------------------
# Running commands


def _clip(b, limit=MAX_OUT):
    s = b.decode("utf-8", "replace") if isinstance(b, bytes) else (b or "")
    if len(s) > limit:
        s = s[: limit // 2] + "\n...[cut]...\n" + s[-limit // 2:]
    return s


def run(argv, timeout=300, cwd=None, env=None, limit=MAX_OUT, input_bytes=None):
    """Start argv with no terminal and its own process group; kill the group at the limit."""
    t0 = time.perf_counter()
    try:
        p = subprocess.Popen(argv, stdin=subprocess.PIPE if input_bytes is not None
                             else subprocess.DEVNULL, stdout=subprocess.PIPE,
                             stderr=subprocess.PIPE, cwd=cwd, env=env, start_new_session=True)
    except OSError as e:
        return {"cmd": argv, "rc": None, "stdout": "", "stderr": f"spawn failed: {e}",
                "secs": 0.0, "timed_out": False}
    timed_out = False
    try:
        out, err = p.communicate(input=input_bytes, timeout=timeout)
    except subprocess.TimeoutExpired:
        timed_out = True
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        try:
            out, err = p.communicate(timeout=5)
        except subprocess.TimeoutExpired:
            out, err = b"", b"<output pipe held open>"
    return {"cmd": argv, "rc": p.returncode, "stdout": _clip(out, limit),
            "stderr": _clip(err, limit), "secs": round(time.perf_counter() - t0, 4),
            "timed_out": timed_out}


def first_line(s):
    for line in (s or "").splitlines():
        if line.strip():
            return line.strip()
    return ""


def last_line(s):
    lines = [l.strip() for l in (s or "").splitlines() if l.strip()]
    return lines[-1] if lines else ""


def last_json(s):
    for line in reversed((s or "").splitlines()):
        line = line.strip()
        if line.startswith("{"):
            try:
                return json.loads(line)
            except ValueError:
                continue
    return None


def read_text(path):
    try:
        return Path(path).read_text(errors="replace").strip()
    except OSError as e:
        return f"<unreadable: {e.strerror}>"


def child_env(add=None, drop=("PYTHONPATH", "PYTHONHOME", "PYTHONSTARTUP", "PYTHONDONTWRITEBYTECODE",
                              "PYTHONPYCACHEPREFIX", "PYTHONNOUSERSITE")):
    env = {k: v for k, v in os.environ.items() if k not in drop}
    env.update(add or {})
    return env


# ---------------------------------------------------------------------------
# Machine load, page cache


def loadavg():
    try:
        return [float(x) for x in Path("/proc/loadavg").read_text().split()[:3]]
    except OSError:
        return None


def cpu_ticks():
    try:
        f = [int(x) for x in Path("/proc/stat").read_text().splitlines()[0].split()[1:]]
        idle = f[3] + (f[4] if len(f) > 4 else 0)
        return sum(f), idle
    except (OSError, ValueError):
        return None


def mem_available_mb():
    try:
        for line in Path("/proc/meminfo").read_text().splitlines():
            if line.startswith("MemAvailable:"):
                return int(line.split()[1]) // 1024
    except OSError:
        pass
    return None


class Load:
    def __init__(self):
        self.l0, self.c0, self.m0 = loadavg(), cpu_ticks(), mem_available_mb()

    def done(self):
        l1, c1, m1 = loadavg(), cpu_ticks(), mem_available_mb()
        busy = None
        if self.c0 and c1 and c1[0] > self.c0[0]:
            busy = round(100 * (1 - (c1[1] - self.c0[1]) / (c1[0] - self.c0[0])), 1)
        return {"load_before": self.l0, "load_after": l1, "cpu_busy_pct": busy,
                "mem_avail_mb_before": self.m0, "mem_avail_mb_after": m1}


PAGE = os.sysconf("SC_PAGE_SIZE")
_libc = None


def _lc():
    global _libc
    if _libc is None:
        _libc = ctypes.CDLL(None, use_errno=True)
        _libc.mmap.restype = ctypes.c_void_p
        _libc.mmap.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_int, ctypes.c_int,
                               ctypes.c_int, ctypes.c_long]
        _libc.munmap.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
        _libc.mincore.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.POINTER(ctypes.c_ubyte)]
    return _libc


def resident_pages(path):
    """(resident, total) pages of a file in the page cache, by mincore."""
    try:
        fd = os.open(path, os.O_RDONLY)
    except OSError:
        return 0, 0
    try:
        size = os.fstat(fd).st_size
        if size == 0:
            return 0, 0
        lc = _lc()
        addr = lc.mmap(None, size, 1, 1, fd, 0)  # PROT_READ, MAP_SHARED
        if addr in (None, ctypes.c_void_p(-1).value):
            return 0, 0
        pages = (size + PAGE - 1) // PAGE
        vec = (ctypes.c_ubyte * pages)()
        rc = lc.mincore(addr, size, vec)
        lc.munmap(addr, size)
        if rc != 0:
            return 0, 0
        return sum(v & 1 for v in vec), pages
    finally:
        os.close(fd)


def files_under(roots):
    out = []
    for r in roots:
        if os.path.isfile(r):
            out.append(r)
            continue
        for d, ds, fs in os.walk(r):
            for f in fs:
                p = os.path.join(d, f)
                if os.path.isfile(p) and not os.path.islink(p):
                    out.append(p)
    return out


def residency(files):
    res = tot = 0
    for f in files:
        a, b = resident_pages(f)
        res += a
        tot += b
    return {"resident": res, "pages": tot, "pct": round(100 * res / tot, 1) if tot else None}


def drop_cache(files):
    """Ask the kernel to drop these files' clean pages (no root needed)."""
    failed = 0
    for f in files:
        try:
            fd = os.open(f, os.O_RDONLY)
        except OSError:
            failed += 1
            continue
        try:
            try:
                os.fsync(fd)
            except OSError:
                pass
            os.posix_fadvise(fd, 0, 0, os.POSIX_FADV_DONTNEED)
        except OSError:
            failed += 1
        finally:
            os.close(fd)
    return failed


def interpreter_files(python):
    """The stdlib folder, lib-dynload, the executable and libpython of an interpreter."""
    r = run([python, "-c", "import sysconfig,sys,os,json;"
             "p=[sysconfig.get_path('stdlib'),sysconfig.get_path('platstdlib'),os.path.realpath(sys.executable)];"
             "p+=[l.split()[-1] for l in open('/proc/self/maps') if 'libpython' in l];"
             "print(json.dumps(sorted(set(p))))"], timeout=30)
    try:
        return json.loads(r["stdout"])
    except ValueError:
        return []


# ---------------------------------------------------------------------------
# Timing series (shared by the host and the inner driver)


def stats(xs):
    if not xs:
        return {}
    s = sorted(xs)
    p95 = s[min(len(s) - 1, max(0, int(round(0.95 * len(s))) - 1))]
    return {"n": len(s), "median": statistics.median(s), "p95": p95, "worst": s[-1],
            "best": s[0], "mean": statistics.fmean(s)}


def disturbed(st):
    if not st or not st.get("median"):
        return False
    return st["p95"] > 1.5 * st["median"] or st["worst"] > 3.0 * st["median"]


def time_once(argv, env, timeout=120):
    t0 = time.perf_counter()
    p = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE, env=env, start_new_session=True)
    try:
        out, err = p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL)
        out, err = p.communicate()
    return time.perf_counter() - t0, p.returncode, out, err


def run_series(spec):
    """spec: id, place, argv, env (added), runs, cold (list of roots to drop before each run),
    first (bool: run one 'first' run before the series), keep_stdout (bool)."""
    env = child_env(spec.get("env"))
    argv = spec["argv"]
    attempts = []
    max_attempts = 1 if spec.get("cold") else 3
    first = None
    if spec.get("first", True) and not spec.get("cold"):
        t, rc, out, err = time_once(argv, env)
        first = {"secs": t, "rc": rc, "stdout": _clip(out, 2000), "stderr": _clip(err, 4000)}
    cold_files = files_under(spec["cold"]) if spec.get("cold") else None
    for attempt in range(1, max_attempts + 1):
        load = Load()
        times, rcs, bad, outs, cold_info = [], [], [], [], []
        for i in range(spec.get("runs", 30)):
            if cold_files is not None:
                before = residency(cold_files)
                failed = drop_cache(cold_files)
                after = residency(cold_files)
                cold_info.append({"files": len(cold_files), "before": before, "after_drop": after,
                                  "drop_failed": failed})
            t, rc, out, err = time_once(argv, env)
            times.append(t)
            rcs.append(rc)
            if spec.get("keep_stdout"):
                outs.append(_clip(out, 2000))
            if rc != 0 and len(bad) < 3:
                bad.append({"run": i, "rc": rc, "stdout": _clip(out, 2000), "stderr": _clip(err, 4000)})
        st = stats(times)
        rec = {"kind": "series", "id": spec["id"], "place": spec["place"], "part": spec.get("part", 3),
               "cmd": argv, "env_added": spec.get("env") or {}, "attempt": attempt,
               "times": [round(x, 5) for x in times], "rcs": sorted(set(rcs)), "stats": st,
               "first": first, "failures": bad, "load": load.done(),
               "disturbed": disturbed(st), "cold": cold_info or None,
               "label": spec.get("label", spec["id"])}
        if outs:
            rec["stdouts"] = outs
        attempts.append(rec)
        if not rec["disturbed"]:
            break
    for i, a in enumerate(attempts):
        a["chosen"] = i == min(range(len(attempts)), key=lambda j: (
            attempts[j]["stats"].get("p95", 0) / max(attempts[j]["stats"].get("median", 1), 1e-9)))
    return attempts


def run_importtime(spec):
    env = child_env(spec.get("env"))
    t, rc, out, err = time_once(spec["argv"], env)
    return [{"kind": "importtime", "id": spec["id"], "place": spec["place"], "part": 3,
             "cmd": spec["argv"], "env_added": spec.get("env") or {}, "rc": rc, "secs": t,
             "stderr": _clip(err, 2_000_000)}]


def run_once_json(spec):
    """Run a command a few times; keep each run's last JSON line (memory, bench, compat)."""
    env = child_env(spec.get("env"))
    out_recs = []
    for i in range(spec.get("runs", 1)):
        r = run(spec["argv"], timeout=spec.get("timeout", 900), env=env, limit=200000)
        out_recs.append({"kind": spec.get("kind", "json"), "id": spec["id"], "place": spec["place"],
                         "part": spec.get("part", 4), "run": i, "cmd": r["cmd"], "rc": r["rc"],
                         "secs": r["secs"], "stderr": _clip(r["stderr"], 6000),
                         "result": last_json(r["stdout"]), "env_added": spec.get("env") or {},
                         "stdout": _clip(r["stdout"], 3000) if last_json(r["stdout"]) is None else ""})
    return out_recs


def do_specs(specs, emit):
    for spec in specs:
        kind = spec.get("type", "series")
        if kind == "series":
            recs = run_series(spec)
        elif kind == "importtime":
            recs = run_importtime(spec)
        else:
            recs = run_once_json(spec)
        for r in recs:
            emit(r)


def inner_main(task_file):
    """Inside the Flatpak: run the specs with the runtime's python, print one MARK line per record."""
    task = json.loads(Path(task_file).read_text())
    specs = task["specs"]
    for s in specs:
        s["argv"] = [sys.executable if a == "@PY" else a for a in s["argv"]]
        if s.get("cold") == "@INTERP+":
            s["cold"] = interpreter_files(sys.executable) + s.get("cold_extra", [])

    def emit(r):
        print(MARK + json.dumps(r, sort_keys=True), flush=True)

    do_specs(specs, emit)


# ---------------------------------------------------------------------------
# Probe: interpreter facts (run under each interpreter)

PROBE_CODE = r"""
import sys, json, sysconfig, platform, os
from importlib import metadata
d = {"version": sys.version, "executable": sys.executable, "prefix": sys.prefix,
     "path": sys.path, "soabi": sysconfig.get_config_var("SOABI"),
     "libc": platform.libc_ver(), "machine": platform.machine(),
     "flags_dont_write_bytecode": sys.flags.dont_write_bytecode,
     "pycache_prefix": sys.pycache_prefix, "in_flatpak": os.path.exists("/.flatpak-info")}
dists = {}
for name in sys.argv[1:]:
    try:
        dists[name] = metadata.version(name)
    except metadata.PackageNotFoundError:
        dists[name] = None
d["dists"] = dists
mods = {}
for m in ("pydantic", "pydantic_core", "typing_extensions", "annotated_types", "typing_inspection",
          "mcp", "mcp_types", "jsonschema", "gi"):
    try:
        import importlib.util
        spec = importlib.util.find_spec(m)
        mods[m] = spec.origin if spec else None
    except Exception as e:
        mods[m] = "error: " + str(e)
d["modules"] = mods
print(json.dumps(d))
"""

# ---------------------------------------------------------------------------
# Per-message cost (run under the interpreter being measured)


def realistic_tools(n=50):
    tools = []
    for i in range(n):
        props = {
            "path": {"type": "string", "description": "A path relative to the workspace, such as src/main.py."},
            "query": {"type": "string", "minLength": 1, "description": "What to look for; plain words or a regular expression."},
            "limit": {"type": "integer", "minimum": 1, "maximum": 500, "default": 50},
            "mode": {"type": "string", "enum": ["fast", "thorough", "exact"]},
            "include": {"type": "array", "items": {"type": "string"}, "description": "Glob patterns to include."},
            "options": {"type": "object", "properties": {
                "case_sensitive": {"type": "boolean"}, "follow_links": {"type": "boolean"},
                "max_depth": {"type": "integer", "minimum": 0}}, "additionalProperties": False},
        }
        keep = list(props)[: 2 + i % 5]
        tool = {"name": f"server{i // 10}.tool_{i:02d}", "title": f"Tool number {i}",
                "description": ("Does one well-defined thing to the files in the workspace and returns "
                                "a short report. Use it when the user asks for this kind of thing. ") * (1 + i % 3),
                "inputSchema": {"type": "object", "properties": {k: props[k] for k in keep},
                                "required": keep[:1], "additionalProperties": False},
                "annotations": {"readOnlyHint": i % 2 == 0, "destructiveHint": i % 7 == 0,
                                "openWorldHint": False}}
        if i % 4 == 0:
            tool["outputSchema"] = {"type": "object", "properties": {
                "matches": {"type": "array", "items": {"type": "object", "properties": {
                    "path": {"type": "string"}, "line": {"type": "integer"}}}}}, "required": ["matches"]}
        tools.append(tool)
    return tools


def call_result():
    text = ("line %d: def handler(request):  # a match in the workspace\n" * 40) % tuple(range(40))
    return {"content": [{"type": "text", "text": text}],
            "structuredContent": {"matches": [{"path": f"src/f{i}.py", "line": i} for i in range(40)]},
            "isError": False}


NAME_RE = re.compile(r"^[A-Za-z0-9._-]{1,128}$")


def hand_check_tools(res):
    if not isinstance(res.get("tools"), list):
        raise ValueError("tools")
    for t in res["tools"]:
        if not isinstance(t, dict) or not isinstance(t.get("name"), str) or not NAME_RE.match(t["name"]):
            raise ValueError("name")
        s = t.get("inputSchema")
        if not isinstance(s, dict) or s.get("type") != "object":
            raise ValueError("inputSchema")
        for k in ("title", "description"):
            if k in t and not isinstance(t[k], str):
                raise ValueError(k)
        a = t.get("annotations")
        if a is not None and not (isinstance(a, dict) and all(isinstance(v, bool) for v in a.values()
                                                             if v is not None)):
            raise ValueError("annotations")
        if "outputSchema" in t and not isinstance(t["outputSchema"], dict):
            raise ValueError("outputSchema")


def hand_check_call(res):
    if not isinstance(res.get("content"), list):
        raise ValueError("content")
    for c in res["content"]:
        if not isinstance(c, dict) or c.get("type") not in ("text", "image", "audio", "resource", "resource_link"):
            raise ValueError("content type")
        if c["type"] == "text" and not isinstance(c.get("text"), str):
            raise ValueError("text")
    if "isError" in res and not isinstance(res["isError"], bool):
        raise ValueError("isError")


def hand_check_request(msg):
    if msg.get("jsonrpc") != "2.0" or not isinstance(msg.get("method"), str):
        raise ValueError("envelope")
    p = msg.get("params")
    if not isinstance(p, dict) or not isinstance(p.get("name"), str):
        raise ValueError("params")
    if p.get("arguments") is not None and not isinstance(p["arguments"], dict):
        raise ValueError("arguments")
    meta = p.get("_meta") or {}
    if META_VERSION in meta and not isinstance(meta.get(META_CAPS), dict):
        raise ValueError("caps")


def timeit(fn, min_secs=0.4, repeat=5):
    n = 1
    while True:
        t0 = time.perf_counter()
        for _ in range(n):
            fn()
        dt = time.perf_counter() - t0
        if dt >= min_secs / repeat or n > 1_000_000:
            break
        n *= 2
    per = []
    for _ in range(repeat):
        t0 = time.perf_counter()
        for _ in range(n):
            fn()
        per.append((time.perf_counter() - t0) / n)
    return {"loops": n, "best_us": round(min(per) * 1e6, 2), "median_us": round(statistics.median(per) * 1e6, 2)}


def bench_main():
    out = {"python": sys.version.split()[0], "ops": {}}
    tools = realistic_tools(50)
    list_res = {"tools": tools}
    list_res_new = {"tools": tools, "resultType": "complete", "cacheScope": "private", "ttlMs": 0}
    cres = call_result()
    cres_new = dict(cres, resultType="complete")
    req = {"jsonrpc": "2.0", "id": 7, "method": "tools/call",
           "params": {"name": "server0.tool_01", "arguments": {"path": "src", "query": "handler"},
                      "_meta": {META_VERSION: NEW_VERSION, META_CAPS: {},
                                META_INFO: {"name": "bench", "version": "0"}}}}
    req_line = json.dumps(req).encode()
    out["sizes"] = {"tools_list_bytes": len(json.dumps(list_res)), "call_result_bytes": len(json.dumps(cres))}

    def j_list():
        hand_check_tools(list_res)
        return json.dumps({"jsonrpc": "2.0", "id": 1, "result": list_res}, separators=(",", ":"))

    def j_call():
        hand_check_call(cres)
        return json.dumps({"jsonrpc": "2.0", "id": 1, "result": cres}, separators=(",", ":"))

    def j_req():
        m = json.loads(req_line)
        hand_check_request(m)
        return m

    out["ops"]["json: tools/list result, 50 tools (check + dumps)"] = timeit(j_list)
    out["ops"]["json: tools/call result (check + dumps)"] = timeit(j_call)
    out["ops"]["json: parse a tools/call request (loads + check)"] = timeit(j_req)
    try:
        t0 = time.perf_counter()
        import pydantic
        from mcp_types import jsonrpc as J
        from mcp_types import methods as M
        out["import_s"] = time.perf_counter() - t0
        out["pydantic"] = pydantic.VERSION
        import mcp_types
        out["mcp_types_file"] = mcp_types.__file__
    except Exception as e:  # noqa: BLE001
        out["mcp_types_error"] = repr(e)
        print(json.dumps(out))
        return
    firsts = {}
    for label, method, ver, data in (("tools/list " + HS_VERSION, "tools/list", HS_VERSION, list_res),
                                     ("tools/list " + NEW_VERSION, "tools/list", NEW_VERSION, list_res_new),
                                     ("tools/call " + HS_VERSION, "tools/call", HS_VERSION, cres),
                                     ("tools/call " + NEW_VERSION, "tools/call", NEW_VERSION, cres_new)):
        t0 = time.perf_counter()
        M.serialize_server_result(method, ver, data)
        firsts[label] = round((time.perf_counter() - t0) * 1e3, 3)
    t0 = time.perf_counter()
    m = J.jsonrpc_message_adapter.validate_json(req_line)
    M.parse_client_request(m.method, NEW_VERSION, m.params)
    firsts["parse tools/call " + NEW_VERSION] = round((time.perf_counter() - t0) * 1e3, 3)
    out["first_call_ms"] = firsts

    def t_list(ver, data):
        def f():
            r = M.serialize_server_result("tools/list", ver, data)
            return J.JSONRPCResponse(jsonrpc="2.0", id=1, result=r).model_dump_json(by_alias=True, exclude_none=True)
        return f

    def t_call(ver, data):
        def f():
            r = M.serialize_server_result("tools/call", ver, data)
            return J.JSONRPCResponse(jsonrpc="2.0", id=1, result=r).model_dump_json(by_alias=True, exclude_none=True)
        return f

    def t_req():
        m = J.jsonrpc_message_adapter.validate_json(req_line)
        return M.parse_client_request(m.method, NEW_VERSION, m.params)

    out["ops"][f"mcp_types: tools/list result, 50 tools, {HS_VERSION}"] = timeit(t_list(HS_VERSION, list_res))
    out["ops"][f"mcp_types: tools/list result, 50 tools, {NEW_VERSION}"] = timeit(t_list(NEW_VERSION, list_res_new))
    out["ops"][f"mcp_types: tools/call result, {HS_VERSION}"] = timeit(t_call(HS_VERSION, cres))
    out["ops"][f"mcp_types: tools/call result, {NEW_VERSION}"] = timeit(t_call(NEW_VERSION, cres_new))
    out["ops"][f"mcp_types: parse a tools/call request, {NEW_VERSION}"] = timeit(t_req)
    print(json.dumps(out))


def compat_main():
    """Does this pydantic work with this mcp_types? Build every adapter, round-trip both forms."""
    import warnings
    out = {"python": sys.version.split()[0], "failures": [], "warnings": []}
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            import pydantic
            import pydantic_core
            import typing_extensions  # noqa: F401
            from importlib import metadata
            out["pydantic"] = pydantic.VERSION
            out["pydantic_core"] = pydantic_core.__version__
            out["typing_extensions"] = metadata.version("typing-extensions")
            from pydantic import TypeAdapter
            import mcp_types
            from mcp_types import jsonrpc as J
            from mcp_types import methods as M
            out["mcp_types_file"] = mcp_types.__file__
        except Exception as e:  # noqa: BLE001
            out["failures"].append(f"import: {e!r}")
            out["warnings"] = [str(w.message)[:300] for w in caught]
            print(json.dumps(out))
            return
        n = 0
        for mapname in ("CLIENT_REQUESTS", "CLIENT_NOTIFICATIONS", "SERVER_REQUESTS",
                        "SERVER_NOTIFICATIONS", "SERVER_RESULTS", "CLIENT_RESULTS",
                        "MONOLITH_REQUESTS", "MONOLITH_NOTIFICATIONS", "MONOLITH_RESULTS"):
            for key, target in getattr(M, mapname).items():
                try:
                    ta = TypeAdapter(target)
                    ta.json_schema()
                    n += 1
                except Exception as e:  # noqa: BLE001
                    out["failures"].append(f"{mapname}[{key}]: {e!r}"[:400])
        out["adapters_built"] = n
        cases = [
            ("initialize", HS_VERSION, {"protocolVersion": HS_VERSION, "capabilities": {},
                                        "clientInfo": {"name": "c", "version": "1"}}),
            ("tools/list", HS_VERSION, {}),
            ("tools/call", HS_VERSION, {"name": "t", "arguments": {"a": 1}}),
            ("tools/list", NEW_VERSION, {"_meta": {META_VERSION: NEW_VERSION, META_CAPS: {}}}),
            ("tools/call", NEW_VERSION, {"name": "t", "arguments": {"a": 1},
                                         "_meta": {META_VERSION: NEW_VERSION, META_CAPS: {}}}),
        ]
        ok = 0
        for method, ver, params in cases:
            try:
                M.parse_client_request(method, ver, params)
                ok += 1
            except Exception as e:  # noqa: BLE001
                out["failures"].append(f"parse {method} {ver}: {e!r}"[:400])
        results = [
            ("initialize", HS_VERSION, {"protocolVersion": HS_VERSION, "capabilities": {"tools": {}},
                                        "serverInfo": {"name": "s", "version": "1"}}),
            ("tools/list", HS_VERSION, {"tools": realistic_tools(5)}),
            ("tools/call", HS_VERSION, call_result()),
            ("tools/list", NEW_VERSION, {"tools": realistic_tools(5), "resultType": "complete",
                                         "cacheScope": "private", "ttlMs": 0}),
            ("tools/call", NEW_VERSION, dict(call_result(), resultType="complete")),
        ]
        for method, ver, data in results:
            try:
                d = M.serialize_server_result(method, ver, data)
                M.parse_server_result(method, ver, d)
                ok += 1
            except Exception as e:  # noqa: BLE001
                out["failures"].append(f"result {method} {ver}: {e!r}"[:400])
        # Something that must be refused, so we know validation is live.
        try:
            M.parse_client_request("tools/call", NEW_VERSION, {"name": "t"})
            out["failures"].append("a 2026-07-28 tools/call without _meta was accepted")
        except Exception:  # noqa: BLE001
            ok += 1
        try:
            J.jsonrpc_message_adapter.validate_json(b'{"jsonrpc":"2.0","id":1,"method":"ping"}')
            ok += 1
        except Exception as e:  # noqa: BLE001
            out["failures"].append(f"jsonrpc: {e!r}"[:400])
        out["checks_ok"] = ok
        out["checks_total"] = len(cases) + len(results) + 2
    out["warnings"] = sorted({f"{w.category.__name__}: {str(w.message)[:200]}" for w in caught})
    print(json.dumps(out))


# ===========================================================================
# Outer half: runs on the host


class Recorder:
    def __init__(self, path):
        self.path = path
        self.fh = open(path, "w", encoding="utf-8")

    def write(self, rec):
        rec.setdefault("part", 0)
        self.fh.write(json.dumps(rec, sort_keys=True) + "\n")
        self.fh.flush()
        v = rec.get("verdict")
        if v is None and rec.get("kind") == "series":
            st = rec.get("stats") or {}
            v = (f"{rec['place']}: median {st.get('median', 0) * 1e3:.1f} ms, p95 "
                 f"{st.get('p95', 0) * 1e3:.1f}, worst {st.get('worst', 0) * 1e3:.1f}"
                 f"{' DISTURBED' if rec.get('disturbed') else ''} (attempt {rec.get('attempt')})")
        print(f"  [{rec['part']}] {str(rec.get('id')):<46} {str(v)[:120]}", file=sys.stderr)

    def cmd(self, part, rid, r, verdict=None, **extra):
        self.write({"part": part, "id": rid, "kind": "cmd", **r, "verdict": verdict, **extra})

    def close(self):
        self.fh.close()


class Ctx:
    pass


def os_release(path="/etc/os-release"):
    d = {}
    for line in read_text(path).splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            d[k] = v.strip('"')
    return d


def machine_name():
    osr = os_release()
    return f"{osr.get('ID', 'linux')}-{osr.get('VERSION_ID', 'rolling')}-{platform.machine()}"


def fact(rec, part, rid, verdict, **detail):
    rec.write({"part": part, "id": rid, "kind": "fact", "verdict": verdict, "detail": detail or None})


def find_repo_root():
    d = HERE
    while d != "/":
        if os.path.exists(os.path.join(d, "requirements.lock")) and os.path.isdir(os.path.join(d, "src")):
            return d
        d = os.path.dirname(d)
    return None


def lock_pins(path):
    pins = {}
    if not path or not os.path.exists(path):
        return pins
    for line in Path(path).read_text().splitlines():
        m = re.match(r"^([A-Za-z0-9_.-]+)==([^\s;\\]+)", line.strip())
        if m:
            pins[norm(m.group(1))] = m.group(2)
    return pins


def norm(name):
    return re.sub(r"[-_.]+", "-", name).lower()


def du(paths, exclude_pycache=False):
    files = byts = blocks = pyc = 0
    for root in paths:
        for d, ds, fs in os.walk(root):
            if exclude_pycache:
                ds[:] = [x for x in ds if x != "__pycache__"]
            for f in fs:
                p = os.path.join(d, f)
                try:
                    st = os.lstat(p)
                except OSError:
                    continue
                files += 1
                byts += st.st_size
                blocks += st.st_blocks * 512
                if f.endswith(".pyc"):
                    pyc += 1
    return {"files": files, "bytes": byts, "disk": blocks, "pyc": pyc}


def compressed(paths, exclude_pycache=False):
    """zlib per file (as OSTree archive objects are stored), and xz of one tar (closer to a delta)."""
    z = 0
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w") as tf:
        for root in paths:
            for d, ds, fs in os.walk(root):
                ds.sort()
                if exclude_pycache:
                    ds[:] = [x for x in ds if x != "__pycache__"]
                for f in sorted(fs):
                    p = os.path.join(d, f)
                    if os.path.islink(p) or not os.path.isfile(p):
                        continue
                    data = Path(p).read_bytes()
                    z += len(zlib.compress(data, 6))
                    tf.add(p, arcname=os.path.relpath(p, root), recursive=False)
    xz = len(lzma.compress(buf.getvalue(), preset=6))
    return {"zlib_per_file": z, "xz_tar": xz, "tar": len(buf.getvalue())}


# ---------------------------------------------------------------------------
# Setup: scratch, resolution, downloads, installs


def flatpak_py(c, *args, extra=(), timeout=600):
    return run(["flatpak", "run", *extra, "--command=python3", c.app, *args], timeout=timeout, limit=400000)


def platforms_for(arch, glibc):
    maj, minor = (int(x) for x in glibc.split(".")[:2])
    tags = [f"manylinux_{maj}_{m}_{arch}" for m in range(minor, 16, -1)]
    return tags + [f"manylinux2014_{arch}"]


def pip_resolve(c, rec, rid, reqs, pyver, arch, glibc, constraints=None):
    tmp = tempfile.mkdtemp(dir=c.scratch, prefix="resolve-")
    report = os.path.join(tmp, "report.json")
    argv = [sys.executable, "-m", "pip", "install", "--dry-run", "--ignore-installed",
            "--no-cache-dir", "--disable-pip-version-check", "--only-binary=:all:",
            "--python-version", pyver, "--implementation", "cp", "--abi", "cp" + pyver.replace(".", ""),
            "--target", os.path.join(tmp, "t"), "--report", report]
    for p in platforms_for(arch, glibc):
        argv += ["--platform", p]
    if constraints:
        argv += ["-c", constraints]
    argv += reqs
    env = child_env({"PIP_CONFIG_FILE": os.devnull, "PIP_NO_INPUT": "1"})
    r = run(argv, timeout=900, env=env, limit=20000)
    items = []
    if r["rc"] == 0:
        data = json.loads(Path(report).read_text())
        for it in data.get("install", []):
            md = it["metadata"]
            di = it["download_info"]
            items.append({"name": norm(md["name"]), "version": md["version"], "url": di["url"],
                          "sha256": (di.get("archive_info") or {}).get("hashes", {}).get("sha256")
                          or (di.get("archive_info") or {}).get("hash", "").removeprefix("sha256="),
                          "requires_python": md.get("requires_python"),
                          "requires_dist": md.get("requires_dist")})
    rec.cmd(1, rid, r, verdict=("resolved: " + ", ".join(f"{i['name']}=={i['version']}" for i in items))
            if r["rc"] == 0 else "FAILED: " + last_line(r["stderr"]), resolved=items)
    shutil.rmtree(tmp, ignore_errors=True)
    return (items if r["rc"] == 0 else None), r


def download(c, rec, item):
    url = item["url"]
    name = url.rsplit("/", 1)[-1]
    if not url.startswith("https://files.pythonhosted.org/") or not name.endswith(".whl"):
        raise SystemExit(f"refusing to download {url}: not a wheel from files.pythonhosted.org")
    dest = os.path.join(c.dl, name)
    if os.path.exists(dest):
        return dest
    t0 = time.perf_counter()
    with urllib.request.urlopen(url, timeout=120) as resp:
        data = resp.read()
    sha = hashlib.sha256(data).hexdigest()
    ok = (not item.get("sha256")) or sha == item["sha256"]
    Path(dest).write_bytes(data)
    rec.write({"part": 1, "id": f"download.{name}", "kind": "download", "url": url, "size": len(data),
               "sha256": sha, "sha256_expected": item.get("sha256"), "secs": round(time.perf_counter() - t0, 3),
               "verdict": f"{len(data)} bytes, sha256 {'matches' if ok else 'MISMATCH'}"})
    if not ok:
        raise SystemExit(f"sha256 mismatch for {url}")
    return dest


def pypi_json(c, rec, name, version=None):
    key = f"{name}-{version}" if version else name
    dest = os.path.join(c.jsondir, key + ".json")
    if os.path.exists(dest):
        return json.loads(Path(dest).read_text())
    url = f"https://pypi.org/pypi/{name}/{version}/json" if version else f"https://pypi.org/pypi/{name}/json"
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(url, timeout=120) as resp:
            data = resp.read()
    except OSError as e:
        rec.write({"part": 1, "id": f"pypi_json.{key}", "kind": "download", "url": url,
                   "verdict": f"FAILED: {e}"})
        return None
    Path(dest).write_bytes(data)
    rec.write({"part": 1, "id": f"pypi_json.{key}", "kind": "download", "url": url, "size": len(data),
               "sha256": hashlib.sha256(data).hexdigest(), "secs": round(time.perf_counter() - t0, 3),
               "verdict": f"{len(data)} bytes"})
    return json.loads(data)


def pip_target(c, rec, rid, target, wheels, python=None):
    argv = [python or sys.executable, "-m", "pip", "install", "--no-index", "--find-links", c.dl,
            "--no-deps", "--no-compile", "--no-cache-dir", "--disable-pip-version-check",
            "--target", target, *wheels]
    env = child_env({"PIP_CONFIG_FILE": os.devnull, "PIP_NO_INPUT": "1"})
    r = run(argv, timeout=900, env=env)
    rec.cmd(2, rid, r, verdict="installed" if r["rc"] == 0 else "FAILED: " + last_line(r["stderr"]))
    return r["rc"] == 0


def setup(c, rec):
    if c.scratch_arg:
        c.scratch = os.path.abspath(c.scratch_arg)
        os.makedirs(c.scratch, exist_ok=True)
        c.scratch_reused = True
    else:
        c.scratch = tempfile.mkdtemp(prefix="d4-experiment-", dir=HOME)
        c.scratch_reused = False
    c.dl = os.path.join(c.scratch, "downloads")
    c.jsondir = os.path.join(c.dl, "json")
    c.sites = os.path.join(c.scratch, "sites")
    c.tasks = os.path.join(c.scratch, "tasks")
    for d in (c.dl, c.jsondir, c.sites, c.tasks):
        os.makedirs(d, exist_ok=True)
    c.repo = find_repo_root()
    c.lock = os.path.join(c.repo, "requirements.lock") if c.repo else None
    c.pins = lock_pins(c.lock)
    c.constraints = os.path.join(c.scratch, "lock-constraints.txt")
    Path(c.constraints).write_text("".join(f"{k}=={v}\n" for k, v in sorted(c.pins.items())))
    c.task_n = 0


def probe(c, rec):
    names = sorted(set(CORE_PKGS + ["jsonschema", "mcp"]))
    r = run([sys.executable, "-c", PROBE_CODE, *names], timeout=60)
    c.host_py = json.loads(r["stdout"]) if r["rc"] == 0 else {}
    rec.cmd(1, "probe.host_python", r, verdict=first_line(c.host_py.get("version", "FAILED")))
    r = flatpak_py(c, "-c", PROBE_CODE, *names, timeout=120)
    c.fp_py = last_json(r["stdout"]) or {}
    rec.cmd(1, "probe.flatpak_python", r, verdict=first_line(c.fp_py.get("version", "FAILED")))
    c.host_pyver = ".".join(platform.python_version_tuple()[:2])
    c.fp_pyver = ".".join(c.fp_py.get("version", "0.0").split()[0].split(".")[:2])
    c.arch = platform.machine()
    c.host_glibc = (c.host_py.get("libc") or ["", "2.17"])[1]
    c.fp_glibc = (c.fp_py.get("libc") or ["", "2.17"])[1]


def resolve_and_fetch(c, rec):
    """Resolve the sets for each interpreter's tags, download the wheels, fetch PyPI JSON."""
    latest = {}
    for name in ("mcp-types", "mcp"):
        j = pypi_json(c, rec, name)
        latest[name] = j["info"]["version"] if j else None
    c.latest = latest
    places = {"host": (c.host_pyver, c.host_glibc)}
    if c.fp_py:
        places["flatpak"] = (c.fp_pyver, c.fp_glibc)
    c.sets = {}
    for place, (pyver, glibc) in places.items():
        sets = {
            "types": [f"mcp-types=={latest['mcp-types']}"],
            "sdk": [f"mcp=={latest['mcp']}"],
        }
        for sname, reqs in sets.items():
            items, r = pip_resolve(c, rec, f"resolve.{place}.{sname}.with_lock", reqs, pyver, c.arch,
                                   glibc, constraints=c.constraints)
            fact(rec, 1, f"lock_conflict.{place}.{sname}",
                 "none: resolves with every pin in requirements.lock as a constraint" if items is not None
                 else "CONFLICT with requirements.lock: " + last_line(r["stderr"]))
            if items is None:
                items, r = pip_resolve(c, rec, f"resolve.{place}.{sname}.free", reqs, pyver, c.arch, glibc)
            c.sets[(place, sname)] = items or []
    # Ubuntu's versions, to test a native install against the distribution's pydantic.
    c.ubuntu = apt_versions(c, rec, record=False)
    ureqs = []
    for deb, pkg in (("python3-pydantic", "pydantic"), ("python3-pydantic-core", "pydantic-core"),
                     ("python3-typing-extensions", "typing-extensions"),
                     ("python3-annotated-types", "annotated-types"),
                     ("python3-typing-inspection", "typing-inspection")):
        v = (c.ubuntu.get(deb) or {}).get("candidate_upstream")
        if v:
            ureqs.append(f"{pkg}=={v}")
    if ureqs:
        items, _ = pip_resolve(c, rec, "resolve.host.ubuntu", ureqs, c.host_pyver, c.arch, c.host_glibc)
        c.sets[("host", "ubuntu")] = items or []
    seen = set()
    for items in c.sets.values():
        for it in items:
            if it["url"] in seen:
                continue
            seen.add(it["url"])
            it["file"] = download(c, rec, it)
    for items in c.sets.values():
        for it in items:
            it.setdefault("file", os.path.join(c.dl, it["url"].rsplit("/", 1)[-1]))
    names = sorted({(it["name"], it["version"]) for items in c.sets.values() for it in items})
    c.proj_json = {}
    for name, _v in names:
        if name not in c.proj_json:
            c.proj_json[name] = pypi_json(c, rec, name)


def install_sets(c, rec):
    """One tree per (place, set), each compiled by its own interpreter, plus one tree per package."""
    c.site = {}
    for (place, sname), items in c.sets.items():
        if sname == "ubuntu":
            continue
        target = os.path.join(c.sites, place, sname)
        if os.path.isdir(target):
            shutil.rmtree(target)
        ok = pip_target(c, rec, f"install.{place}.{sname}", target, [it["file"] for it in items])
        c.site[(place, sname)] = target if ok else None
    # Compile: host trees with the host python, flatpak trees with the runtime's.
    for (place, sname), target in c.site.items():
        if not target:
            continue
        t0 = time.perf_counter()
        if place == "host":
            r = run([sys.executable, "-m", "compileall", "-q", target], timeout=900)
        else:
            r = flatpak_py(c, "-m", "compileall", "-q", target, extra=[f"--filesystem={target}"], timeout=900)
        rec.cmd(2, f"compile.{place}.{sname}", r,
                verdict=f"compiled in {time.perf_counter() - t0:.1f} s" if r["rc"] == 0 else
                "FAILED: " + last_line(r["stderr"]), size=du([target]))
    # One tree per package (host tags), for the size table.
    c.pkg_sizes = {}
    pkgs = {}
    for (place, sname), items in c.sets.items():
        if place != "host" or sname == "ubuntu":
            continue
        for it in items:
            pkgs[(it["name"], it["version"])] = it
    for (name, ver), it in sorted(pkgs.items()):
        target = os.path.join(c.scratch, "sizes", f"{name}-{ver}")
        if os.path.isdir(target):
            shutil.rmtree(target)
        ok = pip_target(c, rec, f"install.size.{name}", target, [it["file"]])
        if not ok:
            continue
        before = du([target])
        r = run([sys.executable, "-m", "compileall", "-q", target], timeout=600)
        after = du([target])
        comp = compressed([target])
        whl = os.path.getsize(it["file"])
        c.pkg_sizes[name] = {"version": ver, "wheel": whl, "no_pyc": before, "with_pyc": after,
                             "compressed_with_pyc": comp}
        rec.write({"part": 2, "id": f"size.{name}", "kind": "size", "name": name, "version": ver,
                   "wheel_file": os.path.basename(it["file"]), "wheel_bytes": whl, "no_pyc": before,
                   "with_pyc": after, "compressed_with_pyc": comp, "compile_rc": r["rc"],
                   "verdict": f"wheel {whl / 1e6:.2f} MB; installed {before['bytes'] / 1e6:.2f} MB "
                              f"({before['files']} files), with pyc {after['bytes'] / 1e6:.2f} MB "
                              f"({after['files']} files)"})


# ---------------------------------------------------------------------------
# Part 1: facts


def apt_versions(c, rec, record=True):
    out = {}
    if not shutil.which("apt-cache"):
        if record:
            fact(rec, 1, "apt", "no apt-cache on this machine")
        return out
    names = UBUNTU_PKGS + ["python3-jsonschema", "python3-anyio", "python3-httpx", "python3-starlette",
                           "python3-uvicorn", "python3-jwt", "python3-sse-starlette",
                           "python3-multipart", "python3-opentelemetry-api"]
    r = run(["apt-cache", "policy", *names], timeout=60)
    cur = None
    for line in r["stdout"].splitlines():
        if not line.startswith(" ") and line.endswith(":"):
            cur = line[:-1]
            out[cur] = {}
        elif cur and line.strip().startswith(("Installed:", "Candidate:")):
            k, v = line.strip().split(":", 1)
            out[cur][k.lower()] = v.strip()
    for n, d in out.items():
        cand = d.get("candidate")
        if cand and cand != "(none)":
            up = re.sub(r"^\d+:", "", cand)
            up = re.sub(r"-[^-]*$", "", up)
            up = re.sub(r"\+.*$", "", up)
            d["candidate_upstream"] = up
    if record:
        rec.cmd(1, "apt.policy", r, verdict=json.dumps({k: v.get("candidate") for k, v in out.items()}))
        r2 = run(["apt-cache", "show", *[n for n in UBUNTU_PKGS if (out.get(n) or {}).get("candidate")]],
                 timeout=60, limit=60000)
        shows = {}
        cur = None
        for line in r2["stdout"].splitlines():
            if line.startswith("Package:"):
                cur = line.split(":", 1)[1].strip()
                shows.setdefault(cur, {})
            elif cur and ":" in line and not line.startswith(" "):
                k, v = line.split(":", 1)
                if k in ("Version", "Depends", "Installed-Size", "Size", "Section"):
                    shows[cur].setdefault(k, v.strip())
        rec.cmd(1, "apt.show", r2, verdict="read", parsed=shows)
        r3 = run(["apt-cache", "search", "--names-only", "mcp"], timeout=60, limit=60000)
        py_mcp = [l for l in r3["stdout"].splitlines() if re.search(r"python|mcp-?types|modelcontext", l, re.I)]
        rec.cmd(1, "apt.search_mcp", r3, verdict=("python-related: " + "; ".join(py_mcp)) if py_mcp
                else f"no MCP package for Python ({len(r3['stdout'].splitlines())} names contain 'mcp', none Python)")
    return out


def wheel_meta(path):
    with zipfile.ZipFile(path) as z:
        md = wh = ""
        for n in z.namelist():
            if n.endswith(".dist-info/METADATA"):
                md = z.read(n).decode("utf-8", "replace")
            elif n.endswith(".dist-info/WHEEL"):
                wh = z.read(n).decode("utf-8", "replace")
        has_ext = any(n.endswith((".so", ".pyd")) for n in z.namelist())
    head = md.split("\n\n", 1)[0]
    f = {}
    for line in head.splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            f.setdefault(k, []).append(v.strip())
    lic = (f.get("License-Expression") or [None])[0] or (f.get("License") or [None])[0]
    if not lic:
        lic = "; ".join(x.split("::")[-1].strip() for x in f.get("Classifier", []) if x.startswith("License"))
    tags = [l.split(":", 1)[1].strip() for l in wh.splitlines() if l.startswith("Tag:")]
    pure = "Root-Is-Purelib: true" in wh and not has_ext
    return {"requires_python": (f.get("Requires-Python") or [None])[0], "license": lic,
            "requires_dist": f.get("Requires-Dist", []), "tags": tags, "pure": pure,
            "metadata_version": (f.get("Metadata-Version") or [None])[0]}


def wheel_matrix(proj, version, runtime_glibc):
    """For a compiled package: which cp311..cp315 wheels PyPI has for aarch64 and x86_64."""
    files = (proj or {}).get("releases", {}).get(version, [])
    m = {}
    rg = tuple(int(x) for x in runtime_glibc.split(".")[:2]) if runtime_glibc else (2, 17)
    for f in files:
        fn = f["filename"]
        if not fn.endswith(".whl"):
            continue
        parts = fn[:-4].split("-")
        py, abi, plat = parts[-3], parts[-2], parts[-1]
        for arch in ("aarch64", "x86_64"):
            if arch not in plat or "manylinux" not in plat:
                continue
            needs = []
            for p in plat.split("."):
                mm = re.match(r"manylinux_(\d+)_(\d+)_", p)
                if mm:
                    needs.append((int(mm.group(1)), int(mm.group(2))))
                elif p.startswith("manylinux2014"):
                    needs.append((2, 17))
                elif p.startswith("manylinux2010"):
                    needs.append((2, 12))
                elif p.startswith("manylinux1"):
                    needs.append((2, 5))
            need = min(needs) if needs else None
            for cp in CPYTHONS:
                if (py == f"cp{cp}" and abi == f"cp{cp}") or (abi == "abi3" and py.startswith("cp3")
                                                                and int(py[3:]) <= int(cp)):
                    key = f"cp{cp}-{arch}"
                    ok = need is not None and need <= rg
                    prev = m.get(key)
                    if not prev or (ok and not prev["ok"]):
                        m[key] = {"glibc": f"{need[0]}.{need[1]}" if need else None, "ok": ok,
                                  "abi": abi, "uploaded": f.get("upload_time_iso_8601") or f.get("upload_time")}
    return m


def runtimes_facts(c, rec):
    out = {}
    for name in ("org.gnome.Platform", "org.gnome.Sdk"):
        for branch in ("50", "51"):
            ref = f"{name}/{c.arch}/{branch}"
            r = run(["flatpak", "info", "--show-location", ref], timeout=30)
            if r["rc"] != 0:
                fact(rec, 1, f"runtime.{name}.{branch}", "not installed")
                continue
            files = os.path.join(r["stdout"].strip(), "files")
            libs = sorted(x for x in os.listdir(os.path.join(files, "lib")) if re.match(r"python3\.\d+$", x))
            found = {}
            listing = []
            for lib in libs:
                sp = os.path.join(files, "lib", lib, "site-packages")
                if os.path.isdir(sp):
                    listing = sorted(os.listdir(sp))
                    low = [x.lower() for x in listing]
                    for want in RUNTIME_LOOK_FOR:
                        hits = [x for x in listing if x.lower() == want or x.lower().startswith(want + "-")
                                or x.lower() == want + ".py"]
                        found[want] = hits or None
                    _ = low
            r2 = run(["flatpak", "info", ref], timeout=30)
            commit_date = re.search(r"Date:\s*(.+)", r2["stdout"])
            have = {k: v for k, v in found.items() if v}
            out[(name, branch)] = {"python": libs, "have": have}
            fact(rec, 1, f"runtime.{name}.{branch}",
                 f"Python {', '.join(l.removeprefix('python') for l in libs)}; of the packages looked for: "
                 + (", ".join(f"{k} ({', '.join(v)})" for k, v in have.items()) if have else "none"),
                 site_packages=listing, commit_date=commit_date.group(1).strip() if commit_date else None,
                 looked_for=RUNTIME_LOOK_FOR)
    return out


def part1(c, rec):
    osr = os_release()
    fact(rec, 1, "machine.distribution", osr.get("PRETTY_NAME", "?"))
    fact(rec, 1, "machine.kernel", platform.release())
    fact(rec, 1, "machine.architecture", platform.machine())
    model = read_text("/sys/firmware/devicetree/base/model").replace("\x00", "")
    cpu = ""
    for line in read_text("/proc/cpuinfo").splitlines():
        if line.lower().startswith(("model name", "hardware", "cpu part")):
            cpu = cpu or line.split(":", 1)[1].strip()
    mem = {}
    for line in read_text("/proc/meminfo").splitlines():
        k, _, v = line.partition(":")
        if k in ("MemTotal", "MemAvailable", "SwapTotal", "SwapFree"):
            mem[k] = int(v.split()[0]) // 1024
    lscpu = run(["lscpu"], timeout=20)
    mname = re.search(r"Model name:\s*(.+)", lscpu["stdout"])
    mhz = re.search(r"CPU max MHz:\s*(.+)", lscpu["stdout"])
    fact(rec, 1, "machine.model", model or "?", cpu=(mname.group(1).strip() if mname else cpu),
         cpus=os.cpu_count(), max_mhz=mhz.group(1).strip() if mhz else None)
    fact(rec, 1, "machine.memory", f"{mem.get('MemTotal')} MB total, {mem.get('MemAvailable')} MB available, "
         f"swap {mem.get('SwapTotal')} MB ({mem.get('SwapFree')} MB free)", **mem)
    # Storage under the scratch folder and under the Flatpak installation.
    for label, path in (("scratch", c.scratch), ("flatpak_user_installation",
                                                  os.path.join(HOME, ".local/share/flatpak"))):
        r = run(["findmnt", "-n", "-o", "SOURCE,FSTYPE", "--target", path], timeout=20)
        src = r["stdout"].split()[0] if r["stdout"].split() else ""
        dev = os.path.basename(src)
        kind = "?"
        sysdev = f"/sys/class/block/{dev}"
        if os.path.exists(sysdev):
            parent = os.path.basename(os.path.dirname(os.path.realpath(sysdev))) \
                if os.path.exists(os.path.join(sysdev, "partition")) else dev
            t = read_text(f"/sys/class/block/{parent}/device/type")
            name = read_text(f"/sys/class/block/{parent}/device/name")
            rot = read_text(f"/sys/class/block/{parent}/queue/rotational")
            kind = (f"{parent}: device type {t}, name {name}, rotational {rot}"
                    + (" (an SD card)" if t.strip() == "SD" else ""))
        fact(rec, 1, f"machine.storage.{label}", f"{r['stdout'].strip()} — {kind}")
    fact(rec, 1, "host.python", c.host_py.get("version", "?").split("\n")[0],
         executable=c.host_py.get("executable"), soabi=c.host_py.get("soabi"), libc=c.host_py.get("libc"),
         path=c.host_py.get("path"), dists=c.host_py.get("dists"), modules=c.host_py.get("modules"))
    r = run(["flatpak", "--version"], timeout=20)
    fact(rec, 1, "flatpak.version", r["stdout"].strip())
    r = run(["flatpak", "info", c.app], timeout=30)
    keep = {}
    for line in r["stdout"].splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            if k.strip() in ("Ref", "Version", "Runtime", "Sdk", "Installed", "Commit", "Date", "Installation"):
                keep[k.strip()] = v.strip()
    fact(rec, 1, "flatpak.app", f"{keep.get('Ref')} {keep.get('Version')}, runtime {keep.get('Runtime')}, "
         f"installed {keep.get('Installed')}", **keep)
    c.app_runtime = keep.get("Runtime")
    fact(rec, 1, "flatpak.python", c.fp_py.get("version", "?").split("\n")[0],
         executable=c.fp_py.get("executable"), soabi=c.fp_py.get("soabi"), libc=c.fp_py.get("libc"),
         path=c.fp_py.get("path"), dists=c.fp_py.get("dists"), modules=c.fp_py.get("modules"))
    runtimes_facts(c, rec)
    # Packages.
    if c.sdk_clone:
        sdk_clone_facts(c, rec)
    pkgs = {}
    for (place, sname), items in c.sets.items():
        for it in items:
            pkgs.setdefault((it["name"], it["version"]), (it, set()))[1].add(f"{place}.{sname}")
    for (name, ver), (it, used) in sorted(pkgs.items()):
        wm = wheel_meta(it["file"])
        matrix = None
        if not wm["pure"]:
            matrix = wheel_matrix(c.proj_json.get(name), ver, c.fp_glibc)
        proj = c.proj_json.get(name) or {}
        latest = (proj.get("info") or {}).get("version")
        lock = c.pins.get(name)
        rec.write({"part": 1, "id": f"pkg.{name}=={ver}", "kind": "pkg", "name": name, "version": ver,
                   "sets": sorted(used), "wheel": os.path.basename(it["file"]), **wm,
                   "wheels": matrix, "pypi_latest": latest, "lock_pin": lock,
                   "verdict": f"{'pure' if wm['pure'] else 'compiled'}; Requires-Python {wm['requires_python']}; "
                              f"{wm['license']}; in {', '.join(sorted(used))}"
                              + (f"; Tureen pins {lock}" if lock else "")})
    apt = apt_versions(c, rec)
    c.ubuntu = apt or c.ubuntu
    # Do the packaged versions meet mcp-types' needs?
    need = {}
    for (place, sname), items in c.sets.items():
        if place == "host" and sname == "types":
            for it in items:
                if it["name"] == "mcp-types":
                    need = {"requires_dist": it.get("requires_dist")}
    fact(rec, 1, "ubuntu.meets_mcp_types", ubuntu_verdict(c.ubuntu, need.get("requires_dist") or []),
         ubuntu=c.ubuntu, mcp_types_requires=need.get("requires_dist"))


def ubuntu_verdict(ub, reqs):
    def v(deb):
        return (ub.get(deb) or {}).get("candidate_upstream")

    def vt(s):
        return tuple(int(x) for x in re.findall(r"\d+", s)[:3])

    out = []
    for r in reqs:
        m = re.match(r"([A-Za-z0-9_.-]+)\s*>=\s*([0-9.]+)\s*(;.*)?$", r)
        if not m:
            continue
        name, minv, marker = norm(m.group(1)), m.group(2), m.group(3)
        have = v("python3-" + name)
        if have is None:
            out.append(f"{name}>={minv}{' ' + marker.strip() if marker else ''}: not packaged")
        else:
            out.append(f"{name}>={minv}{' (' + marker.strip('; ') + ')' if marker else ''}: Ubuntu has {have} "
                       f"({'meets it' if vt(have) >= vt(minv) else 'TOO OLD'})")
    return "; ".join(out) or "no requirements read"


def sdk_clone_facts(c, rec):
    clone = c.sdk_clone
    r = run(["git", "-C", clone, "describe", "--tags"], timeout=20)
    r2 = run(["git", "-C", clone, "log", "-1", "--format=%H %ci"], timeout=20)
    pp = read_text(os.path.join(clone, "src/mcp-types/pyproject.toml"))
    rp = re.search(r'requires-python\s*=\s*"([^"]+)"', pp)
    deps = re.search(r"dependencies\s*=\s*\[(.*?)\]", pp, re.S)
    src = os.path.join(clone, "src/mcp-types/mcp_types")
    lines = {}
    for d, ds, fs in os.walk(src):
        ds[:] = [x for x in ds if x != "__pycache__"]
        for f in fs:
            if f.endswith(".py"):
                p = os.path.join(d, f)
                lines[os.path.relpath(p, src)] = len(Path(p).read_text().splitlines())
    fact(rec, 1, "clone.mcp_types", f"{r['stdout'].strip()} ({r2['stdout'].strip()}); Requires-Python "
         f"{rp.group(1) if rp else '?'}; {sum(lines.values())} lines of Python in {len(lines)} files",
         dependencies=[x.strip().strip('",') for x in deps.group(1).split("\n") if x.strip()] if deps else None,
         lines=lines)
    sp = os.path.join(clone, "pyproject.toml")
    t = read_text(sp)
    m = re.search(r"\[tool\.hatch\.metadata\.hooks\.uv-dynamic-versioning\]\s*dependencies\s*=\s*\[(.*?)\]", t, re.S)
    if m:
        deps = [re.sub(r"\s*#.*", "", x).strip().strip('",') for x in m.group(1).split("\n")]
        deps = [d for d in deps if d]
        fact(rec, 1, "clone.mcp", f"{len(deps)} requirement lines", dependencies=deps)
    # Compare with the PyPI wheel.
    wheel = None
    for (place, sname), items in c.sets.items():
        for it in items:
            if it["name"] == "mcp-types":
                wheel = it["file"]
    if not wheel:
        return
    tmp = os.path.join(c.scratch, "cmp-wheel")
    shutil.rmtree(tmp, ignore_errors=True)
    with zipfile.ZipFile(wheel) as z:
        z.extractall(tmp)
    a, b = os.path.join(tmp, "mcp_types"), src
    diffs = []
    only_a, only_b = [], []
    for d, ds, fs in os.walk(b):
        ds[:] = [x for x in ds if x != "__pycache__"]
        for f in fs:
            rel = os.path.relpath(os.path.join(d, f), b)
            pa = os.path.join(a, rel)
            if not os.path.exists(pa):
                only_b.append(rel)
            elif not filecmp.cmp(pa, os.path.join(d, f), shallow=False):
                ud = list(difflib.unified_diff(Path(pa).read_text().splitlines(),
                                               Path(os.path.join(d, f)).read_text().splitlines(), n=0))
                plus = sum(1 for l in ud if l.startswith("+") and not l.startswith("+++"))
                minus = sum(1 for l in ud if l.startswith("-") and not l.startswith("---"))
                diffs.append({"file": rel, "added": plus, "removed": minus,
                              "sample": [l for l in ud if l[:1] in "+-" and l[:3] not in ("+++", "---")][:12]})
    for d, ds, fs in os.walk(a):
        for f in fs:
            rel = os.path.relpath(os.path.join(d, f), a)
            if not os.path.exists(os.path.join(b, rel)):
                only_a.append(rel)
    fact(rec, 1, "clone_vs_pypi.mcp_types",
         ("identical source" if not diffs and not only_a and not only_b else
          f"{len(diffs)} files differ ({sum(x['added'] for x in diffs)} lines added, "
          f"{sum(x['removed'] for x in diffs)} removed in the clone); only in wheel: {only_a}; only in clone: {only_b}"),
         wheel=os.path.basename(wheel), diffs=diffs)
    shutil.rmtree(tmp, ignore_errors=True)


# ---------------------------------------------------------------------------
# Part 2: what Tureen ships now


def tureen_ships(c, rec):
    r = run(["flatpak", "info", "--show-location", c.app], timeout=30)
    files = os.path.join(r["stdout"].strip(), "files")
    total = du([files])
    rec.write({"part": 2, "id": "tureen.app_total", "kind": "ships", "path": "/app", "size": total,
               "verdict": f"/app: {total['bytes'] / 1e6:.1f} MB in {total['files']} files ({total['pyc']} .pyc)"})
    for sub in sorted(os.listdir(files)):
        p = os.path.join(files, sub)
        if os.path.isdir(p):
            s = du([p])
            rec.write({"part": 2, "id": f"tureen.app.{sub}", "kind": "ships", "path": f"/app/{sub}", "size": s,
                       "verdict": f"{s['bytes'] / 1e6:.1f} MB, {s['files']} files"})
    sp = None
    lib = os.path.join(files, "lib")
    for x in sorted(os.listdir(lib)) if os.path.isdir(lib) else []:
        cand = os.path.join(lib, x, "site-packages")
        if os.path.isdir(cand):
            sp = cand
    rows = []
    if sp:
        for di in sorted(os.listdir(sp)):
            if not di.endswith(".dist-info"):
                continue
            rec_path = os.path.join(sp, di, "RECORD")
            name_ver = di[: -len(".dist-info")]
            name, _, ver = name_ver.rpartition("-")
            byts = blocks = n = pyc = 0
            compiled = False
            for line in read_text(rec_path).splitlines():
                path = line.split(",")[0]
                full = os.path.normpath(os.path.join(sp, path))
                if os.path.isfile(full):
                    st = os.lstat(full)
                    byts += st.st_size
                    blocks += st.st_blocks * 512
                    n += 1
                    if full.endswith(".so"):
                        compiled = True
                    if full.endswith(".pyc"):
                        pyc += 1
            # pyc files written after install are not in RECORD: count __pycache__ of listed packages.
            tops = {p.split("/")[0] for p in (l.split(",")[0] for l in read_text(rec_path).splitlines())
                    if p and not p.startswith(("..", di))}
            for t in tops:
                pc = os.path.join(sp, t, "__pycache__") if os.path.isdir(os.path.join(sp, t)) else None
                if pc and os.path.isdir(pc):
                    pass
            extra = 0
            extra_n = 0
            for t in tops:
                tp = os.path.join(sp, t)
                if os.path.isdir(tp):
                    for d, ds, fs in os.walk(tp):
                        if os.path.basename(d) == "__pycache__":
                            for f in fs:
                                q = os.path.join(d, f)
                                rel = os.path.relpath(q, sp)
                                extra += os.lstat(q).st_size
                                extra_n += 1
                                _ = rel
            rows.append({"name": norm(name), "version": ver, "bytes": byts, "disk": blocks, "files": n,
                         "pycache_bytes": extra, "pycache_files": extra_n, "compiled": compiled})
        s = du([sp])
        rec.write({"part": 2, "id": "tureen.site_packages", "kind": "ships", "path": sp.replace(files, "/app"),
                   "size": s, "dists": rows,
                   "verdict": f"{len(rows)} distributions, {s['bytes'] / 1e6:.1f} MB, {s['files']} files "
                              f"({sum(1 for r_ in rows if r_['compiled'])} with compiled code)"})
    comp = compressed([files])
    rec.write({"part": 2, "id": "tureen.app_compressed", "kind": "ships", "compressed": comp,
               "verdict": f"/app zlib per file {comp['zlib_per_file'] / 1e6:.1f} MB; xz of a tar {comp['xz_tar'] / 1e6:.1f} MB"})
    # What Flatpak itself says about download and installed size, to calibrate the estimate.
    r = run(["flatpak", "info", "--show-origin", c.app], timeout=30)
    origin = r["stdout"].strip()
    r2 = run(["flatpak", "remote-info", "--user", origin, c.app], timeout=60)
    rec.cmd(2, "tureen.remote_info", r2, verdict=" / ".join(
        l.strip() for l in r2["stdout"].splitlines() if re.search(r"Download|Installed", l)) or
        ("FAILED: " + last_line(r2["stderr"])))


def sizes_estimate(c, rec):
    """The Flatpak estimate for the types set and the SDK, from installed trees."""
    for place in ("flatpak", "host"):
        for sname in ("types", "sdk"):
            target = c.site.get((place, sname))
            if not target:
                continue
            items = c.sets[(place, sname)]
            new = [it for it in items if c.pins.get(it["name"]) != it["version"]]
            shipped = [it for it in items if c.pins.get(it["name"]) == it["version"]]
            s = du([target])
            comp = compressed([target])
            # Subtract what Tureen already ships at the same version, by installing only the new ones.
            sub = os.path.join(c.scratch, "estimate", f"{place}-{sname}")
            shutil.rmtree(sub, ignore_errors=True)
            ok = pip_target(c, rec, f"install.estimate.{place}.{sname}", sub, [it["file"] for it in new])
            if ok:
                if place == "host":
                    rr = run([sys.executable, "-m", "compileall", "-q", sub], timeout=900)
                else:
                    rr = flatpak_py(c, "-m", "compileall", "-q", sub, extra=[f"--filesystem={sub}"], timeout=900)
                rec.cmd(2, f"compile.estimate.{place}.{sname}", rr, verdict="ok" if rr["rc"] == 0 else "FAILED")
            s_new = du([sub]) if ok else None
            comp_new = compressed([sub]) if ok else None
            rec.write({"part": 2, "id": f"estimate.{place}.{sname}", "kind": "estimate", "place": place,
                       "set": sname, "all": {"size": s, "compressed": comp,
                                             "packages": [f"{i['name']}=={i['version']}" for i in items]},
                       "new_to_tureen": {"size": s_new, "compressed": comp_new,
                                         "packages": [f"{i['name']}=={i['version']}" for i in new]},
                       "already_shipped": [f"{i['name']}=={i['version']}" for i in shipped],
                       "verdict": (f"all {len(items)} packages {s['bytes'] / 1e6:.2f} MB; new to Tureen "
                                   f"{len(new)}: {s_new['bytes'] / 1e6:.2f} MB installed, "
                                   f"{comp_new['zlib_per_file'] / 1e6:.2f} MB zlib, {comp_new['xz_tar'] / 1e6:.2f} MB xz")
                       if s_new else "FAILED"})


# ---------------------------------------------------------------------------
# Part 3: start-up


def import_specs(c, place, py, runs, first_only=False):
    """The import series for one place. py is the interpreter path or '@PY' (inner driver)."""
    types = c.site.get((place, "types"))
    sdk = c.site.get((place, "sdk"))
    specs = [
        {"id": "floor.python -c pass", "argv": [py, "-c", "pass"]},
        {"id": "floor.python -I -S -c pass", "argv": [py, "-I", "-S", "-c", "pass"]},
        {"id": "import mcp_types", "argv": [py, "-c", "import mcp_types"], "env": {"PYTHONPATH": types}},
    ]
    if not first_only:
        specs[2:2] = [
            {"id": "import json", "argv": [py, "-c", "import json"]},
            {"id": "import jsonschema", "argv": [py, "-c", "import jsonschema"]},
            {"id": "import pydantic", "argv": [py, "-c", "import pydantic"], "env": {"PYTHONPATH": types}},
            {"id": "from pydantic import BaseModel, TypeAdapter",
             "argv": [py, "-c", "from pydantic import BaseModel, TypeAdapter"], "env": {"PYTHONPATH": types}},
        ]
        specs += [
            {"id": "import mcp_types._v2025_11_25", "argv": [py, "-c", "import mcp_types._v2025_11_25"],
             "env": {"PYTHONPATH": types}},
            {"id": "import mcp_types._v2026_07_28", "argv": [py, "-c", "import mcp_types._v2026_07_28"],
             "env": {"PYTHONPATH": types}},
            {"id": "import mcp_types.methods (both forms)", "argv": [py, "-c", "import mcp_types.methods"],
             "env": {"PYTHONPATH": types}},
            {"id": "import mcp (full SDK)", "argv": [py, "-c", "import mcp"], "env": {"PYTHONPATH": sdk}},
        ]
    for s in specs:
        s.update(place=place, runs=runs, part=3)
        if s.get("env") and None in s["env"].values():
            s["skip"] = True
    return [s for s in specs if not s.get("skip")]


def importtime_specs(c, place, py):
    types = c.site.get((place, "types"))
    sdk = c.site.get((place, "sdk"))
    out = []
    for mod, site in (("mcp_types", types), ("mcp_types.methods", types), ("mcp", sdk)):
        if site:
            out.append({"type": "importtime", "id": f"importtime.{mod}", "place": place,
                        "argv": [py, "-X", "importtime", "-c", f"import {mod}"], "env": {"PYTHONPATH": site}})
    return out


def cold_specs(c, place, py, types_site, interp_files):
    out = []
    for label, code in (("python -c pass", "pass"), ("import mcp_types", "import mcp_types"),
                        ("import mcp_types.methods", "import mcp_types.methods")):
        env = {"PYTHONPATH": types_site} if "mcp" in code else None
        if "mcp" in code:
            out.append({"id": f"cold (packages dropped).{label}", "argv": [py, "-c", code], "env": env,
                        "cold": [types_site], "runs": 3, "place": place, "part": 3})
        out.append({"id": f"cold (packages and interpreter dropped).{label}", "argv": [py, "-c", code],
                    "env": env, "runs": 3, "place": place, "part": 3,
                    "cold": ("@INTERP+" if py == "@PY" else interp_files + ([types_site] if "mcp" in code else [])),
                    "cold_extra": [types_site] if "mcp" in code else []})
    return out


def tureen_module_specs(c, place, py, app_path):
    code = ("import sys,json,time;t=time.perf_counter();import {m};"
            "print(json.dumps({{'gtk':'gi.repository.Gtk' in sys.modules,'adw':'gi.repository.Adw' in sys.modules,"
            "'modules':len(sys.modules)}}))")
    specs = [
        {"id": "tureen: gi with GLib and Gio (a bridge's socket and child process)",
         "argv": [py, "-c", "import gi,sys,json;gi.require_version('Gio','2.0');from gi.repository import GLib,Gio;"
                  "print(json.dumps({'gtk':'gi.repository.Gtk' in sys.modules,'modules':len(sys.modules)}))"]},
        {"id": "tureen: import tureen.tool_calling", "argv": [py, "-c", code.format(m="tureen.tool_calling")],
         "env": {"PYTHONPATH": app_path}},
        {"id": "tureen: import tureen.app_context (the whole runtime)",
         "argv": [py, "-c", code.format(m="tureen.app_context")], "env": {"PYTHONPATH": app_path}},
    ]
    for s in specs:
        s.update(place=place, runs=c.runs, part=3, keep_stdout=False)
    return specs


def fl_inner(c, rec, specs, extra_fs=(), timeout=7200):
    c.task_n += 1
    tf = os.path.join(c.tasks, f"task-{c.task_n:03d}.json")
    Path(tf).write_text(json.dumps({"specs": specs}))
    argv = ["flatpak", "run", f"--filesystem={HERE}:ro", f"--filesystem={c.scratch}:ro",
            *[f"--filesystem={p}:ro" for p in extra_fs], "--command=python3", c.app,
            os.path.join(HERE, "d4.py"), "inner", tf]
    r = run(argv, timeout=timeout, limit=50_000_000)
    n = 0
    for line in r["stdout"].splitlines():
        if line.startswith(MARK):
            rr = json.loads(line[len(MARK):])
            rr["via"] = "flatpak run (inner driver; children are the runtime's python3)"
            rec.write(rr)
            n += 1
    if r["rc"] != 0 or n == 0:
        rec.cmd(3, f"inner.task-{c.task_n:03d}", {**r, "stdout": _clip(r["stdout"])},
                verdict=f"FAILED rc={r['rc']}: {last_line(r['stderr'])}")


def host_specs_fix(specs):
    return specs


def part3_first(c, rec):
    hs = import_specs(c, "host", sys.executable, c.runs, first_only=True)
    do_specs(hs, rec.write)
    fs = import_specs(c, "flatpak", "@PY", c.runs, first_only=True)
    fl_inner(c, rec, fs)
    flatpak_run_specs(c, rec, first_only=True)


def flatpak_run_specs(c, rec, first_only=False):
    types = c.site.get(("flatpak", "types"))
    specs = [{"id": "flatpak run --command=python3 APP -c pass",
              "argv": ["flatpak", "run", "--command=python3", c.app, "-c", "pass"]}]
    if not first_only and types:
        specs += [
            {"id": "flatpak run (+ --filesystem, --env=PYTHONPATH) -c pass",
             "argv": ["flatpak", "run", f"--filesystem={types}:ro", f"--env=PYTHONPATH={types}",
                      "--command=python3", c.app, "-c", "pass"]},
            {"id": "flatpak run (+ --filesystem, --env=PYTHONPATH) -c 'import mcp_types.methods'",
             "argv": ["flatpak", "run", f"--filesystem={types}:ro", f"--env=PYTHONPATH={types}",
                      "--command=python3", c.app, "-c", "import mcp_types.methods"]},
        ]
    for s in specs:
        s.update(place="host → flatpak run", runs=c.runs, part=3)
    do_specs(specs, rec.write)


def host_app_copy(c, rec):
    """A copy of the app's Python code for the host, so nothing is written into src/."""
    if not c.repo:
        return None
    src = os.path.join(c.repo, "src")
    dest = os.path.join(c.scratch, "hostapp", "tureen")
    shutil.rmtree(os.path.dirname(dest), ignore_errors=True)
    for d, ds, fs in os.walk(src):
        ds[:] = [x for x in ds if x != "__pycache__"]
        for f in fs:
            if f.endswith(".py"):
                rel = os.path.relpath(os.path.join(d, f), src)
                os.makedirs(os.path.dirname(os.path.join(dest, rel)), exist_ok=True)
                shutil.copy2(os.path.join(d, f), os.path.join(dest, rel))
    r = run([sys.executable, "-m", "compileall", "-q", dest], timeout=600)
    rec.cmd(3, "tureen.host_copy", r, verdict=f"copied {du([dest])['files']} files from src/ and compiled")
    return os.path.dirname(dest)


def fp_pkgdatadir(c):
    r = run(["flatpak", "run", "--command=sh", c.app, "-c", "grep -m1 '^pkgdatadir' /app/bin/tureen"], timeout=60)
    m = re.search(r"pkgdatadir\s*=\s*['\"]([^'\"]+)", r["stdout"])
    return m.group(1) if m else None


def part3_rest(c, rec):
    host_interp = interpreter_files(sys.executable)
    hs = import_specs(c, "host", sys.executable, c.runs) + importtime_specs(c, "host", sys.executable)
    if c.site.get(("host", "types")):
        hs += cold_specs(c, "host", sys.executable, c.site[("host", "types")], host_interp)
    app_copy = host_app_copy(c, rec)
    if app_copy:
        hs += tureen_module_specs(c, "host", sys.executable, app_copy)
    do_specs(hs, rec.write)
    fs = import_specs(c, "flatpak", "@PY", c.runs) + importtime_specs(c, "flatpak", "@PY")
    if c.site.get(("flatpak", "types")):
        fs += cold_specs(c, "flatpak", "@PY", c.site[("flatpak", "types")], [])
    pdd = fp_pkgdatadir(c)
    fact(rec, 3, "tureen.flatpak_pkgdatadir", pdd or "not found")
    if pdd:
        fs += tureen_module_specs(c, "flatpak", "@PY", pdd)
    fl_inner(c, rec, fs)
    flatpak_run_specs(c, rec)


# ---------------------------------------------------------------------------
# The stand-in servers


def stand_in_messages():
    return [
        ("initialize", {"jsonrpc": "2.0", "id": 1, "method": "initialize",
                        "params": {"protocolVersion": HS_VERSION, "capabilities": {},
                                   "clientInfo": {"name": "d4-client", "version": "0"}}}),
        (None, {"jsonrpc": "2.0", "method": "notifications/initialized"}),
        ("tools/list", {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}),
        ("tools/call " + NEW_VERSION, {"jsonrpc": "2.0", "id": 3, "method": "tools/call",
                                       "params": {"name": "tureen.chat", "arguments": {"prompt": "hello"},
                                                  "_meta": {META_VERSION: NEW_VERSION, META_CAPS: {},
                                                            META_INFO: {"name": "d4-client", "version": "0"}}}}),
    ]


def session(argv, env, timeout=60):
    """Start a stdio server as a client would and time each answer from the start."""
    t0 = time.perf_counter()
    p = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                         env=env, start_new_session=True)
    sel = selectors.DefaultSelector()
    sel.register(p.stdout, selectors.EVENT_READ)
    buf = b""
    answers, times = [], {}
    deadline = t0 + timeout
    err = None
    try:
        for label, msg in stand_in_messages():
            p.stdin.write((json.dumps(msg) + "\n").encode())
            p.stdin.flush()
            if label is None:
                continue
            while b"\n" not in buf:
                left = deadline - time.perf_counter()
                if left <= 0 or not sel.select(left):
                    raise TimeoutError(f"no answer to {label}")
                chunk = os.read(p.stdout.fileno(), 65536)
                if not chunk:
                    raise EOFError(f"server closed stdout before answering {label}")
                buf += chunk
            line, buf = buf.split(b"\n", 1)
            times[label] = time.perf_counter() - t0
            answers.append(json.loads(line))
        p.stdin.close()
        rest_out = p.stdout.read()
        stderr = p.stderr.read()
        p.wait(timeout=max(1, deadline - time.perf_counter()))
    except Exception as e:  # noqa: BLE001
        err = repr(e)
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        p.wait()
        rest_out = b""
        stderr = p.stderr.read() if p.stderr else b""
    times["exit"] = time.perf_counter() - t0
    memline = [l for l in stderr.decode("utf-8", "replace").splitlines() if l.startswith("D4MEM ")]
    mem = json.loads(memline[-1][6:]) if memline else None
    ok = err is None and p.returncode == 0 and len(answers) == 3 and all("result" in a for a in answers) \
        and [a.get("id") for a in answers] == [1, 2, 3] and answers[2]["result"].get("resultType") == "complete"
    return {"times": times, "answers": answers, "ok": ok, "error": err, "rc": p.returncode,
            "stderr": _clip(stderr, 4000), "extra_stdout": _clip(rest_out, 2000), "mem": mem}


def standins(c, rec, runs, place_filter=None, cold=False):
    labels = [l for l, _ in stand_in_messages() if l]
    variants = []
    for variant, script in (("json", "standin_json.py"), ("mcp_types", "standin_types.py")):
        spath = os.path.join(HERE, script)
        htypes = c.site.get(("host", "types"))
        ftypes = c.site.get(("flatpak", "types"))
        if variant == "json":
            variants.append(("host", variant, [sys.executable, spath], {}, []))
            variants.append(("flatpak", variant, ["flatpak", "run", f"--filesystem={HERE}:ro", "--command=python3",
                                                  c.app, spath], {}, []))
        else:
            if htypes:
                variants.append(("host", variant, [sys.executable, spath], {"PYTHONPATH": htypes}, [htypes]))
            if ftypes:
                variants.append(("flatpak", variant, ["flatpak", "run", f"--filesystem={HERE}:ro",
                                                      f"--filesystem={ftypes}:ro", f"--env=PYTHONPATH={ftypes}",
                                                      "--command=python3", c.app, spath], {}, [ftypes]))
    host_interp = interpreter_files(sys.executable)
    fp_interp = []
    if c.app_runtime:
        r = run(["flatpak", "info", "--show-location", c.app_runtime], timeout=30)
        loc = os.path.join(r["stdout"].strip(), "files", "lib")
        if os.path.isdir(loc):
            fp_interp = [os.path.join(loc, x) for x in os.listdir(loc) if re.match(r"python3\.\d+$", x)]
    for place, variant, argv, envadd, pkgroots in variants:
        if place_filter and place not in place_filter:
            continue
        env = child_env(envadd)
        rid = f"standin.{variant}" + (".cold" if cold else "")
        if cold:
            files = files_under(pkgroots + (host_interp if place == "host" else fp_interp))
            res = []
            for i in range(3):
                before = residency(files)
                drop_cache(files)
                after = residency(files)
                s = session(argv, env)
                s["cold"] = {"files": len(files), "before": before, "after_drop": after}
                res.append(s)
            rec.write({"part": 3, "id": rid, "kind": "standin", "place": place, "variant": variant, "cmd": argv,
                       "env_added": envadd, "runs": res, "labels": labels, "cold": True,
                       "verdict": f"{place} {variant} cold: first answer "
                                  + ", ".join(f"{r_['times'].get('initialize', 0) * 1e3:.0f}" for r_ in res) + " ms"})
            continue
        for attempt in range(1, 4):
            load = Load()
            first = session(argv, env)
            res = [session(argv, env) for _ in range(runs)]
            per = {l: stats([r_["times"][l] for r_ in res if l in r_["times"]]) for l in labels + ["exit"]}
            hwm = [r_["mem"]["VmHWM"] for r_ in res if r_.get("mem")]
            dist = disturbed(per.get("initialize"))
            rec.write({"part": 3, "id": rid, "kind": "standin", "place": place, "variant": variant, "cmd": argv,
                       "env_added": envadd, "attempt": attempt, "first": first, "labels": labels,
                       "times": {l: [round(r_["times"].get(l, -1), 5) for r_ in res] for l in labels + ["exit"]},
                       "stats": per, "all_ok": all(r_["ok"] for r_ in res) and first["ok"],
                       "failures": [r_ for r_ in res if not r_["ok"]][:2],
                       "answers_first_run": first["answers"], "mem_first_run": first.get("mem"),
                       "vmhwm_kb": stats(hwm), "import_s": stats([r_["mem"]["import_s"] for r_ in res if r_.get("mem")]),
                       "load": load.done(), "disturbed": dist,
                       "verdict": f"{place} {variant}: first answer median "
                                  f"{per['initialize'].get('median', 0) * 1e3:.0f} ms, last "
                                  f"{per[labels[-1]].get('median', 0) * 1e3:.0f} ms; ok={all(r_['ok'] for r_ in res)}"
                                  + (" DISTURBED" if dist else "")})
            if not dist:
                break


# ---------------------------------------------------------------------------
# Part 4: memory and per-message cost


MEM_CODE = ("import sys;{imp}\n"
            "d={{}}\n"
            "for l in open('/proc/self/status'):\n"
            "  k,_,v=l.partition(':')\n"
            "  if k in ('VmHWM','VmRSS'): d[k]=int(v.split()[0])\n"
            "d['modules']=len(sys.modules)\n"
            "import json;print(json.dumps(d))")


def mem_specs(c, place, py):
    types = c.site.get((place, "types"))
    sdk = c.site.get((place, "sdk"))
    out = []
    for label, imp, site in (("bare interpreter", "pass", None), ("import json", "import json", None),
                             ("import pydantic; BaseModel", "from pydantic import BaseModel", types),
                             ("import mcp_types", "import mcp_types", types),
                             ("import mcp_types.methods", "import mcp_types.methods", types),
                             ("import mcp", "import mcp", sdk)):
        if "mcp" in imp or "pydantic" in imp:
            if not site:
                continue
        out.append({"type": "json", "kind": "mem", "id": f"mem.{label}", "place": place, "part": 4, "runs": 3,
                    "argv": [py, "-c", MEM_CODE.format(imp=imp)],
                    "env": {"PYTHONPATH": site} if site else None})
    if types:
        out.append({"type": "json", "kind": "bench", "id": "bench", "place": place, "part": 4, "runs": 1,
                    "argv": [py, os.path.join(HERE, "d4.py"), "bench"], "env": {"PYTHONPATH": types}})
    return out


def part4(c, rec):
    do_specs(mem_specs(c, "host", sys.executable), rec.write)
    fl_inner(c, rec, mem_specs(c, "flatpak", "@PY"))


# ---------------------------------------------------------------------------
# Part 5: maintenance


def release_history(c, rec):
    names = sorted({it["name"] for items in c.sets.values() for it in items})
    for name in names:
        proj = c.proj_json.get(name)
        if not proj:
            continue
        rels = []
        for ver, files in proj.get("releases", {}).items():
            if not files or re.search(r"[a-z]", ver.split("+")[0].replace("post", "")):
                continue  # pre-releases and empty
            ups = sorted(f.get("upload_time_iso_8601") or f.get("upload_time") for f in files)
            whl = [f for f in files if f["filename"].endswith(".whl")]
            compiled = any("manylinux" in f["filename"] for f in whl)
            row = {"version": ver, "first_upload": ups[0][:19], "files": len(files), "compiled": compiled}
            if compiled:
                for cp in CPYTHONS:
                    for arch in ("aarch64", "x86_64"):
                        hits = sorted((f.get("upload_time_iso_8601") or f.get("upload_time"))
                                      for f in whl if arch in f["filename"] and "manylinux" in f["filename"]
                                      and (f"-cp{cp}-cp{cp}-" in f["filename"]
                                           or ("-abi3-" in f["filename"] and re.search(r"-cp3(\d+)-abi3-", f["filename"])
                                               and int(re.search(r"-cp3(\d+)-abi3-", f["filename"]).group(1)) <= int(cp[1:]))))
                        if hits:
                            row[f"cp{cp}-{arch}"] = hits[0][:19]
            rels.append(row)
        rels.sort(key=lambda r: r["first_upload"])
        if not rels:
            continue
        compiled = rels[-1]["compiled"]
        firsts = {}
        if compiled:
            for cp in CPYTHONS:
                for arch in ("aarch64", "x86_64"):
                    k = f"cp{cp}-{arch}"
                    have = [r for r in rels if k in r]
                    if have:
                        firsts[k] = {"version": have[0]["version"], "date": have[0][k][:10]}
        last2y = [r for r in rels if r["first_upload"] >= time.strftime("%Y-%m-%d", time.gmtime(time.time() - 730 * 86400))]
        gaps = []
        for a, b in zip(last2y, last2y[1:]):
            gaps.append((time.mktime(time.strptime(b["first_upload"][:10], "%Y-%m-%d"))
                         - time.mktime(time.strptime(a["first_upload"][:10], "%Y-%m-%d"))) / 86400)
        recent = rels[-12:]
        lag = []
        for r in recent:
            if not compiled:
                break
            for arch in ("aarch64", "x86_64"):
                k = f"cp314-{arch}"
                if k in r:
                    d = (time.mktime(time.strptime(r[k], "%Y-%m-%dT%H:%M:%S"))
                         - time.mktime(time.strptime(r["first_upload"], "%Y-%m-%dT%H:%M:%S"))) / 3600
                    lag.append(round(d, 2))
                else:
                    lag.append(None)
        rec.write({"part": 5, "id": f"releases.{name}", "kind": "releases", "name": name, "compiled": compiled,
                   "releases_total": len(rels), "releases_last_2y": len(last2y),
                   "median_gap_days_last_2y": round(statistics.median(gaps), 1) if gaps else None,
                   "recent": recent, "first_wheels": firsts, "cp314_lag_hours_recent": lag,
                   "verdict": f"{len(last2y)} releases in two years, median gap "
                              f"{statistics.median(gaps) if gaps else float('nan'):.0f} days"
                              + (f"; first cp313 wheels {firsts.get('cp313-aarch64', {}).get('date')}, "
                                 f"first cp314 wheels {firsts.get('cp314-aarch64', {}).get('date')}" if compiled else "")})


def ubuntu_compat(c, rec):
    items = c.sets.get(("host", "ubuntu")) or []
    if not items:
        fact(rec, 5, "ubuntu_compat", "skipped: no Ubuntu versions resolved")
        return
    venv = os.path.join(c.scratch, "venv-ubuntu")
    shutil.rmtree(venv, ignore_errors=True)
    r = run([sys.executable, "-m", "venv", venv], timeout=600)
    rec.cmd(5, "ubuntu_compat.venv", r, verdict="created" if r["rc"] == 0 else "FAILED: " + last_line(r["stderr"]))
    if r["rc"] != 0:
        return
    vpy = os.path.join(venv, "bin", "python")
    r = run([vpy, "-m", "pip", "install", "--no-index", "--find-links", c.dl, "--no-deps", "--no-cache-dir",
             "--disable-pip-version-check", *[it["file"] for it in items]], timeout=600,
            env=child_env({"PIP_CONFIG_FILE": os.devnull}))
    rec.cmd(5, "ubuntu_compat.install", r, verdict="installed " + ", ".join(f"{i['name']}=={i['version']}" for i in items)
            if r["rc"] == 0 else "FAILED: " + last_line(r["stderr"]))
    if r["rc"] != 0:
        return
    trees = {}
    if c.sdk_clone:
        clone_copy = os.path.join(c.scratch, "clone-mcp-types")
        shutil.rmtree(clone_copy, ignore_errors=True)
        shutil.copytree(os.path.join(c.sdk_clone, "src/mcp-types/mcp_types"), os.path.join(clone_copy, "mcp_types"),
                        ignore=shutil.ignore_patterns("__pycache__"))
        trees["clone"] = clone_copy
    wheel = next((it["file"] for it in c.sets.get(("host", "types"), []) if it["name"] == "mcp-types"), None)
    if wheel:
        wt = os.path.join(c.scratch, "wheel-mcp-types")
        shutil.rmtree(wt, ignore_errors=True)
        if pip_target(c, rec, "ubuntu_compat.wheel_tree", wt, [wheel]):
            trees["pypi"] = wt
    for label, tree in trees.items():
        for kind, argv in (("compat", [vpy, os.path.join(HERE, "d4.py"), "compat"]),
                           ("bench", [vpy, os.path.join(HERE, "d4.py"), "bench"])):
            rr = run(argv, timeout=900, env=child_env({"PYTHONPATH": tree}), limit=100000)
            res = last_json(rr["stdout"])
            verdict = "FAILED: " + last_line(rr["stderr"])
            if res and kind == "compat":
                verdict = (f"pydantic {res.get('pydantic')}, core {res.get('pydantic_core')}, typing-extensions "
                           f"{res.get('typing_extensions')}: {res.get('adapters_built')} adapters built, "
                           f"{res.get('checks_ok')}/{res.get('checks_total')} checks, "
                           f"{len(res.get('failures', []))} failures, {len(res.get('warnings', []))} warnings")
            elif res:
                verdict = "ran"
            rec.write({"part": 5, "id": f"ubuntu_compat.{kind}.mcp_types_{label}", "kind": kind,
                       "place": f"host venv, Ubuntu's versions from PyPI, mcp_types from the {label}",
                       "cmd": argv, "rc": rr["rc"], "stderr": _clip(rr["stderr"], 6000), "result": res,
                       "verdict": verdict})
        s = session([vpy, os.path.join(HERE, "standin_types.py")], child_env({"PYTHONPATH": tree}))
        rec.write({"part": 5, "id": f"ubuntu_compat.standin.mcp_types_{label}", "kind": "standin_check",
                   "ok": s["ok"], "session": s, "verdict": "three answers, all valid" if s["ok"] else
                   f"FAILED: {s['error']} {last_line(s['stderr'])}"})
    # The same compatibility check with the newest pydantic and the clone, for reference.
    if "clone" in trees and c.site.get(("host", "types")):
        env = child_env({"PYTHONPATH": trees["clone"] + os.pathsep + c.site[("host", "types")]})
        rr = run([sys.executable, os.path.join(HERE, "d4.py"), "compat"], timeout=900, env=env, limit=100000)
        res = last_json(rr["stdout"])
        rec.write({"part": 5, "id": "compat.latest_pydantic.mcp_types_clone", "kind": "compat",
                   "place": "host, newest pydantic, mcp_types from the clone", "cmd": rr["cmd"], "rc": rr["rc"],
                   "result": res, "stderr": _clip(rr["stderr"], 4000),
                   "verdict": (f"pydantic {res.get('pydantic')}: {res.get('checks_ok')}/{res.get('checks_total')} checks, "
                               f"{len(res.get('failures', []))} failures, {len(res.get('warnings', []))} warnings")
                   if res else "FAILED: " + last_line(rr["stderr"])})


def python_minimums(c, rec):
    rows = {}
    for (place, sname), items in c.sets.items():
        for it in items:
            rows.setdefault((it["name"], it["version"]), {"version": it["version"], "requires_python": it.get("requires_python"),
                                         "sets": set()})["sets"].add(f"{place}.{sname}")
    for (name, _v), r in sorted(rows.items()):
        rec.write({"part": 5, "id": f"python_min.{name}=={_v}", "kind": "python_min", "name": name,
                   "version": r["version"], "requires_python": r["requires_python"], "sets": sorted(r["sets"]),
                   "verdict": f"{r['version']}: Requires-Python {r['requires_python']}"})


# ---------------------------------------------------------------------------
# Teardown


def teardown(c, rec):
    s = du([c.scratch]) if os.path.isdir(c.scratch) else None
    rec.write({"part": 9, "id": "scratch.size", "kind": "fact",
               "verdict": f"{s['disk'] / 1e6:.1f} MB on disk, {s['files']} files" if s else "gone",
               "detail": s})
    if c.keep:
        rec.write({"part": 9, "id": "scratch.kept", "kind": "fact", "verdict": f"kept at {c.scratch}"})
        return
    shutil.rmtree(c.scratch, ignore_errors=True)
    rec.write({"part": 9, "id": "scratch.removed", "kind": "fact",
               "verdict": "removed" if not os.path.exists(c.scratch) else "STILL THERE"})


# ---------------------------------------------------------------------------
# Report


def ms(x):
    return f"{x * 1e3:.0f}" if x is not None else ""


def report(path):
    recs = [json.loads(l) for l in Path(path).read_text().splitlines() if l.strip()]

    def table(head, rows):
        print("| " + " | ".join(head) + " |")
        print("|" + "|".join(" --- " for _ in head) + "|")
        for row in rows:
            print("| " + " | ".join(str(c_).replace("|", "\\|").replace("\n", " ") for c_ in row) + " |")
        print()

    def mb(b):
        return f"{b / 1e6:.2f}" if b is not None else ""

    print(f"# D4 report: {os.path.basename(path)}\n")
    run0 = [r for r in recs if r.get("id") == "run"]
    if run0:
        print(f"Run {run0[0].get('verdict')}; {json.dumps(run0[0].get('detail'))}\n")

    facts = [r for r in recs if r.get("part") == 1 and r.get("kind") in ("fact", "cmd")
             and not str(r.get("id")).startswith(("resolve.", "probe."))]
    if facts:
        print("## Part 1: facts\n")
        table(["id", "result"], [(r["id"], str(r.get("verdict"))[:400]) for r in facts])
    res = [r for r in recs if str(r.get("id")).startswith("resolve.")]
    if res:
        print("### Resolution (pip, wheels only, for each interpreter's tags)\n")
        table(["id", "result"], [(r["id"], str(r.get("verdict"))[:500]) for r in res])
    pk = [r for r in recs if r.get("kind") == "pkg"]
    if pk:
        print("### Packages\n")
        table(["package", "version", "Requires-Python", "licence", "pure", "PyPI latest", "Tureen pins", "sets"],
              [(r["name"], r["version"], r.get("requires_python"), r.get("license"), "pure" if r.get("pure") else "compiled",
                r.get("pypi_latest"), r.get("lock_pin") or "", ", ".join(r.get("sets", []))) for r in pk])
        comp = [r for r in pk if r.get("wheels") is not None]
        if comp:
            print("### Wheels on PyPI for the compiled packages (manylinux; glibc needed; ok against the runtime's)\n")
            cols = [f"cp{c}-{a}" for c in CPYTHONS for a in ("aarch64", "x86_64")]
            table(["package"] + cols, [[f"{r['name']} {r['version']}"] + [
                (f"{r['wheels'][k]['glibc']} {'ok' if r['wheels'][k]['ok'] else 'NO'}"
                 + (" abi3" if r['wheels'][k]['abi'] == 'abi3' else "")) if k in r["wheels"] else "—"
                for k in cols] for r in comp])
    dls = [r for r in recs if r.get("kind") == "download"]
    if dls:
        print(f"### Downloads ({len(dls)} files, {sum(r.get('size') or 0 for r in dls) / 1e6:.1f} MB)\n")
        table(["file", "bytes", "sha256"], [(r["url"].rsplit("/", 1)[-1] if "files.pythonhosted" in r["url"] else r["url"],
                                            r.get("size"), (r.get("sha256") or "")[:16]) for r in dls])

    sz = [r for r in recs if r.get("kind") == "size"]
    if sz:
        print("## Part 2: size\n")
        print("### Each package (installed with `pip install --target --no-deps`, then compiled)\n")
        table(["package", "wheel MB", "installed MB", "files", "with .pyc MB", "files", "zlib MB", "xz MB"],
              [(f"{r['name']} {r['version']}", mb(r["wheel_bytes"]), mb(r["no_pyc"]["bytes"]), r["no_pyc"]["files"],
                mb(r["with_pyc"]["bytes"]), r["with_pyc"]["files"], mb(r["compressed_with_pyc"]["zlib_per_file"]),
                mb(r["compressed_with_pyc"]["xz_tar"])) for r in sz])
        by = {r["name"]: r for r in sz}
        groups = [("mcp-types alone", ["mcp-types"]),
                  ("pydantic + pydantic-core", ["pydantic", "pydantic-core"]),
                  ("pydantic stack (+ annotated-types, typing-inspection)",
                   ["pydantic", "pydantic-core", "annotated-types", "typing-inspection"]),
                  ("mcp-types + pydantic stack", ["mcp-types", "pydantic", "pydantic-core", "annotated-types",
                                                  "typing-inspection"]),
                  ("mcp-types + pydantic stack + typing-extensions",
                   ["mcp-types", "pydantic", "pydantic-core", "annotated-types", "typing-inspection",
                    "typing-extensions"])]
        sdk_names = None
        for r in recs:
            if r.get("id") == "estimate.host.sdk":
                sdk_names = [p.split("==")[0] for p in r["all"]["packages"]]
        if sdk_names:
            groups.append((f"full SDK, all {len(sdk_names)} packages", sdk_names))
        rows = []
        for label, names in groups:
            have = [by[n] for n in names if n in by]
            if len(have) != len(names):
                continue
            rows.append((label, mb(sum(h["wheel_bytes"] for h in have)), mb(sum(h["no_pyc"]["bytes"] for h in have)),
                         sum(h["no_pyc"]["files"] for h in have), mb(sum(h["with_pyc"]["bytes"] for h in have)),
                         sum(h["with_pyc"]["files"] for h in have),
                         mb(sum(h["compressed_with_pyc"]["zlib_per_file"] for h in have))))
        print("### Groups\n")
        table(["group", "wheels MB", "installed MB", "files", "with .pyc MB", "files", "zlib MB"], rows)
    sh = [r for r in recs if r.get("kind") == "ships"]
    if sh:
        print("### What Tureen's Flatpak ships now\n")
        table(["what", "result"], [(r["id"], r.get("verdict")) for r in sh])
        sp = [r for r in sh if r.get("dists")]
        if sp:
            table(["distribution", "version", "MB (RECORD)", "files", "__pycache__ MB", "compiled"],
                  [(d["name"], d["version"], mb(d["bytes"]), d["files"], mb(d["pycache_bytes"]),
                    "yes" if d["compiled"] else "") for d in sorted(sp[0]["dists"], key=lambda d: -d["bytes"])])
    ri = [r for r in recs if r.get("id") == "tureen.remote_info"]
    if ri:
        print(f"`flatpak remote-info`: {ri[0].get('verdict')}\n")
    est = [r for r in recs if r.get("kind") == "estimate"]
    if est:
        print("### Estimate of what would be added (installed trees, compiled by the interpreter of that place)\n")
        table(["place", "set", "packages", "installed MB", "files", "new to Tureen", "new: installed MB",
               "new: on disk MB", "new: files", "new: zlib MB", "new: xz MB", "already shipped"],
              [(r["place"], r["set"], len(r["all"]["packages"]), mb(r["all"]["size"]["bytes"]), r["all"]["size"]["files"],
                ", ".join(r["new_to_tureen"]["packages"]),
                mb((r["new_to_tureen"]["size"] or {}).get("bytes")), mb((r["new_to_tureen"]["size"] or {}).get("disk")),
                (r["new_to_tureen"]["size"] or {}).get("files"),
                mb((r["new_to_tureen"]["compressed"] or {}).get("zlib_per_file")),
                mb((r["new_to_tureen"]["compressed"] or {}).get("xz_tar")),
                ", ".join(r["already_shipped"])) for r in est])

    ser = [r for r in recs if r.get("kind") == "series" and r.get("chosen", True)]
    if ser:
        print("## Part 3: start-up (ms; .pyc already written)\n")
        table(["place", "what", "first run", "median", "p95", "worst", "best", "n", "attempts", "load 1-min before",
               "CPU busy %", "rc"],
              [(r["place"], r["id"], ms((r.get("first") or {}).get("secs")), ms(r["stats"].get("median")),
                ms(r["stats"].get("p95")), ms(r["stats"].get("worst")), ms(r["stats"].get("best")), r["stats"].get("n"),
                r.get("attempt"), (r["load"].get("load_before") or [None])[0], r["load"].get("cpu_busy_pct"),
                ",".join(str(x) for x in r.get("rcs", [])))
               for r in ser if not r.get("cold")])
        cold = [r for r in ser if r.get("cold")]
        if cold:
            print("### Cold starts (pages dropped with posix_fadvise(DONTNEED) before each run)\n")
            table(["place", "what", "runs (ms)", "files", "resident before → after drop (pages)"],
                  [(r["place"], r["id"], ", ".join(ms(t) for t in r["times"]), r["cold"][0]["files"],
                    "; ".join(f"{c_['before']['pct']}% → {c_['after_drop']['pct']}%" for c_ in r["cold"]))
                   for r in cold])
        fails = [r for r in ser if r.get("failures")]
        for r in fails:
            print(f"- **{r['place']} {r['id']}** failed: rc {r['failures'][0]['rc']}: "
                  f"{last_line(r['failures'][0]['stderr'])[:300]}")
        if fails:
            print()
        tm = [r for r in ser if r["id"].startswith("tureen:")]
        for r in tm:
            out = (r.get("first") or {}).get("stdout", "").strip()
            if out:
                print(f"- {r['place']} {r['id']}: {out}")
        if tm:
            print()
        dist = [r for r in recs if r.get("kind") == "series" and r.get("disturbed")]
        if dist:
            print(f"Series repeated because the spread suggested disturbance: "
                  f"{', '.join(sorted({r['place'] + ' ' + r['id'] for r in dist}))}\n")
    it = [r for r in recs if r.get("kind") == "importtime"]
    if it:
        print("### `-X importtime`: the ten most expensive imports (self time, ms)\n")
        for r in it:
            rows = []
            for line in r.get("stderr", "").splitlines():
                m = re.match(r"import time:\s+(\d+)\s+\|\s+(\d+)\s+\|(\s*)(\S+)", line)
                if m:
                    rows.append((int(m.group(1)), int(m.group(2)), len(m.group(3)), m.group(4)))
            top_self = sorted(rows, key=lambda x: -x[0])[:10]
            total = max((x[1] for x in rows), default=0)
            print(f"**{r['place']}: {r['id']}** (whole import {total / 1e3:.0f} ms by its own count, "
                  f"{len(rows)} modules imported)\n")
            table(["module", "self ms", "cumulative ms"], [(x[3], f"{x[0] / 1e3:.1f}", f"{x[1] / 1e3:.1f}") for x in top_self])
    st = [r for r in recs if r.get("kind") == "standin"]
    if st:
        print("### Stand-in `tureen mcp`: ms from start to each answer\n")
        warm = [r for r in st if not r.get("cold")]
        labels = warm[0]["labels"] if warm else []
        table(["place", "server", "first run: " + " / ".join(labels)] + [f"{l}: median (p95)" for l in labels]
              + ["exit median", "ok", "load before", "attempt"],
              [[r["place"], r["variant"], " / ".join(ms(r["first"]["times"].get(l)) for l in labels)]
               + [f"{ms(r['stats'][l].get('median'))} ({ms(r['stats'][l].get('p95'))})" for l in labels]
               + [ms(r["stats"]["exit"].get("median")), r.get("all_ok"), (r["load"].get("load_before") or [None])[0],
                  r.get("attempt")] for r in warm])
        cold = [r for r in st if r.get("cold")]
        if cold:
            table(["place", "server", "cold runs: first answer ms", "last answer ms"],
                  [(r["place"], r["variant"], ", ".join(ms(x["times"].get("initialize")) for x in r["runs"]),
                    ", ".join(ms(x["times"].get(r["labels"][-1])) for x in r["runs"])) for r in cold])
    mm = [r for r in recs if r.get("kind") == "mem"]
    if mm or st:
        print("## Part 4: memory and work per message\n")
    if st:
        table(["place", "server", "peak RSS MB (median of runs)", "its own import time ms (median)"],
              [(r["place"], r["variant"], f"{(r['vmhwm_kb'].get('median') or 0) / 1024:.1f}",
                ms(r["import_s"].get("median"))) for r in st if not r.get("cold")])
    if mm:
        agg = {}
        for r in mm:
            agg.setdefault((r["place"], r["id"]), []).append(r.get("result") or {})
        table(["place", "what", "peak RSS MB (median of 3)", "modules"],
              [(p, i, f"{statistics.median([x.get('VmHWM', 0) for x in v]) / 1024:.1f}",
                statistics.median([x.get("modules", 0) for x in v])) for (p, i), v in agg.items()])
    bs = [r for r in recs if r.get("kind") == "bench" and r.get("result")]
    for r in bs:
        res = r["result"]
        print(f"**Per message, {r.get('place')}** (python {res.get('python')}, pydantic {res.get('pydantic')}; "
              f"tools/list {res.get('sizes', {}).get('tools_list_bytes')} bytes, tools/call "
              f"{res.get('sizes', {}).get('call_result_bytes')} bytes)\n")
        table(["operation", "best µs", "median µs"], [(k, v["best_us"], v["median_us"]) for k, v in res["ops"].items()])
        if res.get("first_call_ms"):
            table(["first call (builds the TypeAdapter)", "ms"], list(res["first_call_ms"].items()))

    rl = [r for r in recs if r.get("kind") == "releases"]
    if rl:
        print("## Part 5: maintenance\n")
        table(["package", "releases (2 years)", "median gap days", "first cp313 wheels (aarch64 / x86_64)",
               "first cp314 wheels (aarch64 / x86_64)", "cp314 wheels after the first upload, last 12 releases × 2 arches (abi3 counts)"],
              [(r["name"], r["releases_last_2y"], r.get("median_gap_days_last_2y"),
                " / ".join(f"{r['first_wheels'].get(f'cp313-{a}', {}).get('version', '—')} "
                           f"{r['first_wheels'].get(f'cp313-{a}', {}).get('date', '')}" for a in ("aarch64", "x86_64")),
                " / ".join(f"{r['first_wheels'].get(f'cp314-{a}', {}).get('version', '—')} "
                           f"{r['first_wheels'].get(f'cp314-{a}', {}).get('date', '')}" for a in ("aarch64", "x86_64")),
                (f"max {max(x for x in r['cp314_lag_hours_recent'] if x is not None):g} h; "
                 f"{sum(1 for x in r['cp314_lag_hours_recent'] if x is None)} of "
                 f"{len(r['cp314_lag_hours_recent'])} release×arch without a cp314 wheel")
                if any(x is not None for x in r.get("cp314_lag_hours_recent", [])) else "none had cp314 wheels")
               for r in rl if r["compiled"]])
        table(["package (pure Python)", "releases (2 years)", "median gap days"],
              [(r["name"], r["releases_last_2y"], r.get("median_gap_days_last_2y")) for r in rl if not r["compiled"]])
        pc = [r for r in rl if r["name"] == "pydantic-core"]
        if pc:
            print("pydantic-core, last releases:\n")
            table(["version", "first upload", "cp314 aarch64", "cp314 x86_64", "cp315 aarch64"],
                  [(x["version"], x["first_upload"], x.get("cp314-aarch64", "—"), x.get("cp314-x86_64", "—"),
                    x.get("cp315-aarch64", "—")) for x in pc[0]["recent"]])
    uc = [r for r in recs if str(r.get("id")).startswith(("ubuntu_compat", "compat."))]
    if uc:
        print("### Ubuntu's pydantic with mcp-types\n")
        table(["id", "result"], [(r["id"], str(r.get("verdict"))[:400]) for r in uc])
        for r in uc:
            res = r.get("result") or {}
            if res.get("failures") or res.get("warnings"):
                print(f"- {r['id']}: failures {res.get('failures')[:5]}; warnings {res.get('warnings')[:5]}")
        for r in uc:
            if r.get("kind") == "bench" and r.get("result"):
                res = r["result"]
                print(f"\n**Per message, {r['place']}** (pydantic {res.get('pydantic')})\n")
                table(["operation", "best µs", "median µs"], [(k, v["best_us"], v["median_us"]) for k, v in res["ops"].items()])
        print()
    pm = [r for r in recs if r.get("kind") == "python_min"]
    if pm:
        print("### Minimum Python of each package\n")
        table(["package", "version", "Requires-Python", "sets"],
              [(r["name"], r["version"], r["requires_python"], ", ".join(r["sets"])) for r in pm])
    end = [r for r in recs if r.get("part") == 9]
    if end:
        print("## Clean-up\n")
        table(["id", "result"], [(r["id"], r.get("verdict")) for r in end])
    bad = [r for r in recs if r.get("kind") == "cmd" and r.get("rc") not in (0, None) and "FAILED" in str(r.get("verdict"))]
    if bad:
        print("## Commands that failed\n")
        table(["id", "rc", "stderr (last line)"], [(r["id"], r.get("rc"), last_line(r.get("stderr", ""))[:300]) for r in bad])


# ---------------------------------------------------------------------------


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    pr = sub.add_parser("run")
    pr.add_argument("--app", default=DEFAULT_APP)
    pr.add_argument("--parts", default="all", choices=["first", "all"],
                    help="'first': part 1, the bare-interpreter and `import mcp_types` timings")
    pr.add_argument("--runs", type=int, default=30)
    pr.add_argument("--scratch", help="reuse this scratch folder (downloads are kept if present)")
    pr.add_argument("--keep-scratch", action="store_true")
    pr.add_argument("--sdk-clone", help="a checkout of the MCP Python SDK, read only")
    pr.add_argument("--out-dir", default=HERE)
    rp = sub.add_parser("report")
    rp.add_argument("file")
    ip = sub.add_parser("inner")
    ip.add_argument("task")
    sub.add_parser("bench")
    sub.add_parser("compat")
    a = ap.parse_args()

    if a.cmd == "inner":
        inner_main(a.task)
        return
    if a.cmd == "bench":
        bench_main()
        return
    if a.cmd == "compat":
        compat_main()
        return
    if a.cmd == "report":
        report(a.file)
        return
    if os.path.exists("/.flatpak-info"):
        raise SystemExit("run the outer half on the host, not inside a Flatpak")
    c = Ctx()
    c.app = a.app
    c.scratch_arg = a.scratch
    c.keep = a.keep_scratch
    c.runs = a.runs
    c.sdk_clone = os.path.abspath(os.path.expanduser(a.sdk_clone)) if a.sdk_clone else None
    suffix = "" if a.parts == "all" else "." + a.parts
    out = os.path.join(a.out_dir, machine_name() + suffix + ".jsonl")
    rec = Recorder(out)
    setup(c, rec)
    print(f"writing {out}; scratch {c.scratch}", file=sys.stderr)
    rec.write({"part": 0, "id": "run", "kind": "fact", "verdict": time.strftime("%Y-%m-%d %H:%M:%S"),
               "detail": {"argv": [os.path.basename(sys.argv[0])] + sys.argv[1:], "app": c.app, "runs": c.runs,
                          "parts": a.parts, "sdk_clone_given": bool(c.sdk_clone), "scratch_reused": c.scratch_reused}})
    try:
        probe(c, rec)
        resolve_and_fetch(c, rec)
        install_sets(c, rec)
        part1(c, rec)
        if a.parts == "first":
            part3_first(c, rec)
        else:
            tureen_ships(c, rec)
            sizes_estimate(c, rec)
            part3_rest(c, rec)
            standins(c, rec, c.runs)
            standins(c, rec, 0, cold=True)
            part4(c, rec)
            release_history(c, rec)
            ubuntu_compat(c, rec)
            python_minimums(c, rec)
    finally:
        try:
            teardown(c, rec)
        finally:
            rec.close()
    print(f"done: {out}", file=sys.stderr)


if __name__ == "__main__":
    main()
