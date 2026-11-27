#!/usr/bin/env python3
"""D3: does `flatpak-spawn --sandbox` give an inner sandbox inside the Tureen Flatpak?

Standard library only. Two halves:

- the outer half runs on the host. It sets up fixtures, starts the installed
  Flatpak with `flatpak run --command=python3 APP <copy of this file> inner
  TASK.json`, checks the effects on the host, and writes the JSONL;
- the inner half runs inside the Flatpak (with the app's real permissions,
  plus one-run `--filesystem=` where a check says so). It calls flatpak-spawn
  and prints one JSON line per command.

    d3.py run [--app ID] [--scratch DIR] [--out-dir DIR] [--parts first|all]
              [--runs 100] [--flatpak-build-dir DIR]
    d3.py report FILE.jsonl

Nothing lasting is changed: no `flatpak override`, no permission store
changes. Files are written only in a scratch folder (default: a new
~/d3-experiment-* folder), in a folder named d3-experiment-* in the app's data
folder, and in ~/.var/app/ID/sandbox/d3-experiment-* (the `sandbox` folder is
created only if missing, and removed at the end if it was created). Document
portal entries made here are removed at the end, and the store is listed
before and after.

Every command is started as Tureen would start one: no terminal, no input,
its own session and process group, a time limit, the group killed at the
limit, and never a wait for end of file after the kill.
"""

import argparse
import ctypes
import hashlib
import json
import os
import platform
import random
import re
import shlex
import shutil
import signal
import socket
import statistics
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

DEFAULT_APP = "io.github.jackrabbithanna.Tureen"
TIMEOUT = 30
MAX_OUT = 6000
MARK = "D3JSON "
TINY_REMOTE = "https://github.com/octocat/Hello-World.git"

HOME = str(Path.home())
UID = os.getuid()
RUNTIME_DIR = os.environ.get("XDG_RUNTIME_DIR") or f"/run/user/{UID}"

# ---------------------------------------------------------------------------
# Running commands (shared by both halves)


def _clip(b, limit=MAX_OUT):
    s = b.decode("utf-8", "replace") if isinstance(b, bytes) else (b or "")
    if len(s) > limit:
        s = s[: limit // 2] + "\n...[cut]...\n" + s[-limit // 2:]
    return s


def run(argv, timeout=TIMEOUT, cwd=None, env=None, pass_fds=(), limit=MAX_OUT):
    """Start argv as Tureen would: no terminal, no input, own process group."""
    t0 = time.perf_counter()
    try:
        p = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                             stderr=subprocess.PIPE, cwd=cwd, env=env,
                             start_new_session=True, pass_fds=pass_fds)
    except OSError as e:
        return {"cmd": argv, "rc": None, "stdout": "", "stderr": f"spawn failed: {e}",
                "secs": 0.0, "timed_out": False}
    timed_out = pipe_held = False
    try:
        out, err = p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        timed_out = True
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        try:
            out, err = p.communicate(timeout=2)
        except subprocess.TimeoutExpired:
            pipe_held = True
            p.wait()
            for f in (p.stdout, p.stderr):
                try:
                    f.close()
                except OSError:
                    pass
            out, err = b"", b"<output pipe still held open by surviving processes>"
    return {"cmd": argv, "rc": p.returncode, "stdout": _clip(out, limit),
            "stderr": _clip(err, limit), "secs": round(time.perf_counter() - t0, 4),
            "timed_out": timed_out, "pipe_held": pipe_held}


def first_line(s):
    for line in (s or "").splitlines():
        if line.strip():
            return line.strip()
    return ""


def last_line(s):
    lines = [l.strip() for l in (s or "").splitlines() if l.strip()]
    return lines[-1] if lines else ""


def _json_or_none(s):
    for line in reversed((s or "").splitlines()):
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


def sha(path):
    try:
        return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:16]
    except OSError as e:
        return f"error:{e.errno}"


def procs_with(tag):
    """Processes (in this PID namespace) whose command line contains tag."""
    out = []
    for d in os.listdir("/proc"):
        if not d.isdigit() or int(d) == os.getpid():
            continue
        try:
            cl = Path("/proc", d, "cmdline").read_bytes().replace(b"\0", b" ").decode(
                "utf-8", "replace").strip()
        except OSError:
            continue
        if tag in cl and "d3.py" not in cl and "pgrep" not in cl:
            out.append((int(d), cl))
    return out


def ancestry(pid):
    chain = []
    seen = 0
    while pid > 1 and seen < 12:
        try:
            st = Path("/proc", str(pid), "stat").read_text()
            comm = st[st.index("(") + 1: st.rindex(")")]
            ppid = int(st[st.rindex(")") + 2:].split()[1])
        except (OSError, ValueError):
            break
        chain.append(f"{pid}:{comm}")
        pid = ppid
        seen += 1
    return chain


# Code run with `python3 -c` inside a sandbox -------------------------------

SOCK_CODE = ("import os,stat,sys,json\n"
             "out=[]\n"
             "for root in sys.argv[1:]:\n"
             "  for d,ds,fs in os.walk(root):\n"
             "    if d.count('/')-root.count('/')>3: ds[:]=[]\n"
             "    for f in fs:\n"
             "      p=os.path.join(d,f)\n"
             "      try:\n"
             "        if stat.S_ISSOCK(os.lstat(p).st_mode): out.append(os.path.realpath(p))\n"
             "      except OSError: pass\n"
             "out=sorted(set(out)); dirs={}\n"
             "for p in out: dirs[os.path.dirname(p)]=dirs.get(os.path.dirname(p),0)+1\n"
             "print(json.dumps({'count':len(out),'by_dir':dirs,'all':out}))\n")

READ_CODE = ("import os,json,sys\n"
             "h=sys.argv[1]; out={}\n"
             "for p in sys.argv[2:]:\n"
             "  f=os.path.join(h,p)\n"
             "  if not os.path.exists(f): out[p]='absent'; continue\n"
             "  try:\n"
             "    if os.path.isdir(f): n=len(os.listdir(f)); out[p]=f'readable dir ({n} entries)'\n"
             "    else: open(f,'rb').read(1); out[p]='readable file'\n"
             "  except OSError as e: out[p]='refused: '+e.strerror\n"
             "print(json.dumps(out))\n")

CONNECT_CODE = ("import socket,sys\n"
                "s=socket.socket(socket.AF_UNIX)\n"
                "try:\n s.connect(sys.argv[1]); print('connected')\n"
                "except OSError as e:\n print(e); sys.exit(1)\n")

LANDLOCK_CODE = r"""
import ctypes, json, os
libc = ctypes.CDLL(None, use_errno=True)
res = {}
v = libc.syscall(444, None, ctypes.c_size_t(0), ctypes.c_uint32(1))
res['abi'] = v if v >= 0 else 'errno %d %s' % (ctypes.get_errno(), os.strerror(ctypes.get_errno()))
class Attr(ctypes.Structure):
    _fields_ = [('handled_access_fs', ctypes.c_uint64)]
a = Attr(1 << 1)  # LANDLOCK_ACCESS_FS_WRITE_FILE
fd = libc.syscall(444, ctypes.byref(a), ctypes.c_size_t(ctypes.sizeof(a)), ctypes.c_uint32(0))
res['create_ruleset'] = 'ok' if fd >= 0 else 'errno %d %s' % (ctypes.get_errno(), os.strerror(ctypes.get_errno()))
if fd >= 0:
    pid = os.fork()
    if pid == 0:
        PR_SET_NO_NEW_PRIVS = 38
        libc.prctl(PR_SET_NO_NEW_PRIVS, 1, 0, 0, 0)
        r = libc.syscall(446, ctypes.c_int(fd), ctypes.c_uint32(0))
        if r != 0:
            os._exit(10 + min(ctypes.get_errno(), 100))
        try:
            open('/proc/self/attr/current')  # any read still works
            os._exit(0)
        except OSError:
            os._exit(3)
    _, st = os.waitpid(pid, 0)
    code = os.waitstatus_to_exitcode(st)
    res['restrict_self_in_child'] = 'ok' if code == 0 else ('errno %d %s' % (code - 10, os.strerror(code - 10)) if code >= 10 else 'rc %d' % code)
    os.close(fd)
print(json.dumps(res))
"""

# The environment is recorded by name only: values can hold secrets (tokens).
ENV_SAFE = ("env | cut -d= -f1 | sort | sed 's/^/name: /'; for v in PATH HOME XDG_RUNTIME_DIR "
            "DBUS_SESSION_BUS_ADDRESS WAYLAND_DISPLAY DISPLAY container FLATPAK_ID TMPDIR; do "
            "eval \"x=\\${$v-}\"; [ -n \"$x\" ] && echo \"$v=$x\"; done; true")

TOOLS = ["sh", "bash", "ls", "cp", "mv", "rm", "cat", "env", "grep", "find", "sed", "awk",
         "xargs", "diff", "patch", "tar", "gzip", "git", "python3", "cc", "gcc", "clang",
         "make", "meson", "ninja", "pip", "pip3", "node", "npm", "cargo", "rustc", "curl",
         "wget", "ssh", "perl", "gdbus", "flatpak-spawn", "bwrap", "ps", "pgrep", "ip"]

PY_MODULES = ["sqlite3", "ssl", "json", "venv", "ensurepip", "pip", "gi", "ctypes", "curses",
              "lzma", "bz2", "zlib", "readline", "urllib.request", "hashlib", "tkinter",
              "pytest", "yaml", "requests", "numpy"]

TOOLS_SCRIPT = (
    "for t in " + " ".join(TOOLS) + "; do\n"
    "  p=$(command -v $t 2>/dev/null) || { echo \"$t|missing|\"; continue; }\n"
    "  v=$($t --version 2>&1 </dev/null | head -n1)\n"
    "  echo \"$t|$p|$v\"\n"
    "done\n"
    "echo \"usr_bin_count|$(ls /usr/bin | wc -l)|\"\n"
    "echo \"app_bin|$(ls /app/bin 2>/dev/null | tr '\\n' ' ')|\"\n"
    "echo \"runtime|$(grep -E '^runtime=' /.flatpak-info 2>/dev/null)|\"\n")

PYMOD_CODE = ("import importlib,json,sys,pkgutil\n"
              "out={'python':sys.version.split()[0]}\n"
              "for m in sys.argv[1:]:\n"
              "  try: importlib.import_module(m); out[m]='ok'\n"
              "  except Exception as e: out[m]=type(e).__name__+': '+str(e)[:80]\n"
              "out['_module_count']=len(list(pkgutil.iter_modules()))\n"
              "print(json.dumps(out))\n")


# ===========================================================================
# Inner half: runs inside the Flatpak


def inner_main(task_file):
    task = json.loads(Path(task_file).read_text())

    def emit(rec):
        print(MARK + json.dumps(rec, sort_keys=True), flush=True)

    kind = task["kind"]
    if kind == "batch":
        for it in task["items"]:
            fds = ()
            env = None
            if it.get("env") is not None:
                env = dict(os.environ)
                env.update(it["env"])
            if it.get("clear_parent_env"):
                env = {k: os.environ[k] for k in ("PATH",) if k in os.environ}
                env.update(it.get("env") or {})
            fh = None
            if it.get("forward_fd_file"):
                fh = open(it["forward_fd_file"], "w")
                os.dup2(fh.fileno(), 3, inheritable=True)
                fds = (3,)
            r = run(it["argv"], timeout=it.get("timeout", TIMEOUT), cwd=it.get("cwd"),
                    env=env, pass_fds=fds, limit=it.get("limit", MAX_OUT))
            if fh:
                fh.close()
                os.close(3)
                r["forwarded_file"] = read_text(it["forward_fd_file"])
            if it.get("after_outer"):
                r["after_outer"] = run(["sh", "-c", it["after_outer"]], timeout=10)
            emit({"id": it["id"], **r})
    elif kind == "stop":
        tag = task["tag"]
        t0 = time.perf_counter()
        p = subprocess.Popen(task["argv"], stdin=subprocess.DEVNULL,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                             start_new_session=True)
        time.sleep(task["wait"])
        how = task["how"]
        if how == "killpg":
            os.killpg(p.pid, signal.SIGKILL)
        elif how == "term":
            os.kill(p.pid, signal.SIGTERM)
        elif how == "int":
            os.kill(p.pid, signal.SIGINT)
        init_pid = None
        if how == "kill_inner_init":
            # With --expose-pids the inner sandbox's PID namespace is nested in
            # ours: its init (a bwrap) is visible here. Killing it ends the
            # whole namespace. Then flatpak-spawn is ended as well.
            for d in os.listdir("/proc"):
                if not d.isdigit() or d == "1":
                    continue
                try:
                    st = Path("/proc", d, "stat").read_text()
                    comm = st[st.index("(") + 1: st.rindex(")")]
                    ppid = int(st[st.rindex(")") + 2:].split()[1])
                except (OSError, ValueError):
                    continue
                if comm == "bwrap" and ppid == 1:
                    init_pid = int(d)
            if init_pid:
                os.kill(init_pid, signal.SIGKILL)
            try:
                p.wait(timeout=3)
            except subprocess.TimeoutExpired:
                os.killpg(p.pid, signal.SIGKILL)
        exited = None
        try:
            p.wait(timeout=5)
            exited = p.returncode
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGKILL)
            p.wait()
            exited = f"still running 5 s after {how}; killed group"
        # Never wait for EOF: read what is there without blocking.
        for f in (p.stdout, p.stderr):
            os.set_blocking(f.fileno(), False)
        try:
            out = p.stdout.read() or b""
            err = p.stderr.read() or b""
        except OSError:
            out, err = b"", b""
        time.sleep(1.0)
        emit({"id": task["id"], "cmd": task["argv"], "how": how, "rc": exited,
              "inner_init_pid": init_pid,
              "stdout": _clip(out), "stderr": _clip(err),
              "secs": round(time.perf_counter() - t0, 3),
              "survivors_in_flatpak": procs_with(tag)})
    elif kind == "normal_exit":
        # The command finishes by itself but leaves a background process.
        r = run(task["argv"], timeout=15)
        time.sleep(1.0)
        emit({"id": task["id"], **r, "survivors_in_flatpak": procs_with(task["tag"])})
    elif kind == "abandon":
        # Tureen goes away while the command runs: this process exits.
        pre = None
        if task.get("pdeathsig"):
            libc = ctypes.CDLL(None)

            def pre():
                libc.prctl(1, signal.SIGKILL)  # PR_SET_PDEATHSIG
        p = subprocess.Popen(task["argv"], stdin=subprocess.DEVNULL,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                             start_new_session=True, preexec_fn=pre)
        time.sleep(task["wait"])
        emit({"id": task["id"], "cmd": task["argv"], "spawn_pid_in_flatpak": p.pid,
              "alive_before_exit": p.poll() is None})
        sys.stdout.flush()
        os._exit(0)
    elif kind == "portal_signal":
        # Call the portal directly with gdbus: Spawn, then SpawnSignal(SIGKILL, group).
        tag = task["tag"]
        script = task["script"]
        argv_v = "[" + ", ".join("b'%s'" % a.replace("'", "\\'") for a in
                                 ["sh", "-c", script]) + "]"
        call = ["gdbus", "call", "--session", "--dest", "org.freedesktop.portal.Flatpak",
                "--object-path", "/org/freedesktop/portal/Flatpak", "--method",
                "org.freedesktop.portal.Flatpak.Spawn", "b'/'", argv_v, "@a{uh} {}",
                "@a{ss} {}", str(task["flags"]), "@a{sv} {}"]
        r = run(call, timeout=20)
        m = re.search(r"uint32 (\d+)", r["stdout"])
        rec = {"id": task["id"], "spawn": r}
        if m:
            pid = m.group(1)
            time.sleep(task["wait"])
            rec["survivors_before_signal_in_flatpak"] = procs_with(tag)
            rec["signal"] = run(["gdbus", "call", "--session", "--dest",
                                 "org.freedesktop.portal.Flatpak", "--object-path",
                                 "/org/freedesktop/portal/Flatpak", "--method",
                                 "org.freedesktop.portal.Flatpak.SpawnSignal", pid, "9",
                                 "true"], timeout=20)
            rec["portal_pid"] = int(pid)
        time.sleep(1.5)
        emit(rec)
    elif kind == "cost":
        for name, argv in task["series"].items():
            times = []
            fail = None
            for _ in range(task["runs"]):
                r = run(argv, timeout=30)
                if r["rc"] != 0:
                    fail = r
                    break
                times.append(r["secs"] * 1000)
            emit({"id": name, "cmd": argv, "times_ms": times, "fail": fail})
    else:
        raise SystemExit(f"unknown task {kind}")


# ===========================================================================
# Outer half: runs on the host


class Recorder:
    def __init__(self, path):
        self.path = path
        self.fh = open(path, "w", encoding="utf-8")

    def write(self, rec):
        self.fh.write(json.dumps(rec, sort_keys=True) + "\n")
        self.fh.flush()
        v = str(rec.get("verdict", ""))
        print(f"  [{rec['part']}] {rec['id']:<44} {v[:110]}", file=sys.stderr)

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


def journal_since(ts):
    r = run(["journalctl", "--user", "--no-pager", "-o", "short-unix",
             f"--since=@{int(ts) - 1}"], timeout=15)
    if r["rc"] != 0:
        return {"readable": False, "stderr": first_line(r["stderr"])}
    lines = [l for l in r["stdout"].splitlines()
             if re.search(r"flatpak|portal|bwrap", l, re.I)]
    return {"readable": True, "lines": lines[-15:]}


def fl(c, kind, payload, extra=(), timeout=300, record_task=True):
    """Run one inner task inside the installed Flatpak; return (outer result, inner records)."""
    c.task_n += 1
    tf = os.path.join(c.xdir, f"task-{c.task_n:03d}.json")
    Path(tf).write_text(json.dumps({"kind": kind, **payload}))
    argv = ["flatpak", "run", *extra, "--command=python3", c.app, c.inner_script, "inner", tf]
    r = run(argv, timeout=timeout, limit=200000)
    recs = []
    for line in r["stdout"].splitlines():
        if line.startswith(MARK):
            recs.append(json.loads(line[len(MARK):]))
    r["stdout"] = _clip("\n".join(l for l in r["stdout"].splitlines()
                                  if not l.startswith(MARK)))
    os.unlink(tf)
    return r, recs


def spawn(*opts, cmd):
    return ["flatpak-spawn", *opts, *cmd]


def sb(*opts, cmd):
    return spawn("--sandbox", *opts, cmd=cmd)


def sh(script):
    return ["sh", "-c", script]


def py(code, *args):
    return ["python3", "-c", code, *args]


# ---------------------------------------------------------------------------
# Setup and teardown


def setup(c):
    c.appdata = os.path.join(HOME, ".var", "app", c.app)
    if not os.path.isdir(c.appdata):
        raise SystemExit(f"{c.appdata} does not exist: is {c.app} installed and run once?")
    tag = f"{time.strftime('%Y%m%d-%H%M%S')}-{random.randint(1000, 9999)}"
    c.tag = tag
    c.xdir = os.path.join(c.appdata, f"d3-experiment-{tag}")
    os.makedirs(c.xdir)
    c.inner_script = os.path.join(c.xdir, "d3.py")
    shutil.copy2(os.path.abspath(__file__), c.inner_script)
    c.sbroot = os.path.join(c.appdata, "sandbox")
    c.sbroot_created = not os.path.exists(c.sbroot)
    os.makedirs(c.sbroot, exist_ok=True)
    c.sbname = f"d3-experiment-{tag}"
    c.sbwork = os.path.join(c.sbroot, c.sbname)
    c.scratch = os.path.abspath(c.scratch_arg or tempfile.mkdtemp(prefix="d3-experiment-",
                                                                  dir=HOME))
    os.makedirs(c.scratch, exist_ok=True)
    c.work = os.path.join(c.scratch, "work")
    c.canary = os.path.join(c.scratch, "canary")
    c.appwork = os.path.join(c.xdir, "appwork")
    c.appcanary = os.path.join(c.xdir, "canary_app")
    for d in (c.canary, c.appcanary):
        os.makedirs(d)
        for n in ("target", "target2", "hl_target", "write_target"):
            Path(d, n).write_text("canary: unchanged\n")
    for w in (c.work, c.appwork, c.sbwork):
        make_project(w, c.canary)
    c.docs = []
    c.task_n = 0


def make_project(work, canary):
    """A throwaway git project. An existing folder is emptied in place, so a
    document-portal export of it stays valid."""
    os.makedirs(work, exist_ok=True)
    for n in os.listdir(work):
        p = os.path.join(work, n)
        if os.path.isdir(p) and not os.path.islink(p):
            shutil.rmtree(p)
        else:
            os.unlink(p)
    Path(work, "hello.c").write_text(
        '#include <stdio.h>\nint main(void){puts("hello");return 0;}\n')
    Path(work, "mod.py").write_text("def add(a, b):\n    return a + b\n")
    Path(work, "README").write_text("d3 fixture\nneedle here\n")
    g = ["git", "-c", "user.name=d3", "-c", "user.email=d3@example.invalid",
         "-c", "init.defaultBranch=main", "-c", "commit.gpgsign=false"]
    run(g + ["init", "-q"], cwd=work)
    run(g + ["add", "-A"], cwd=work)
    run(g + ["commit", "-q", "-m", "fixture"], cwd=work)
    run(["git", "remote", "add", "origin", TINY_REMOTE], cwd=work)
    Path(work, "mod.py").write_text("def add(a, b):\n    return b + a\n")
    os.symlink(os.path.join(canary, "target"), os.path.join(work, "sl_pre"))
    try:
        os.link(os.path.join(canary, "hl_target"), os.path.join(work, "hl_pre"))
    except OSError:
        pass  # another filesystem: no hard link possible


def doc_store():
    r = run(["flatpak", "documents", "--columns=id,path,application,permissions"])
    lines = sorted(l for l in r["stdout"].splitlines() if l.strip())
    return {"rc": r["rc"], "count": len(lines), "ids": sorted(l.split()[0] for l in lines),
            "sha": hashlib.sha256("\n".join(lines).encode()).hexdigest()[:16],
            "stderr": first_line(r["stderr"])}


def doc_export_dir(c, path, perms=("read", "write")):
    """Export a folder through the document portal's AddFull with the
    export-directory flag, for this app only, the way the file chooser does."""
    fd = os.open(path, os.O_PATH | os.O_CLOEXEC | os.O_DIRECTORY)
    try:
        os.set_inheritable(fd, True)
        os.dup2(fd, 3, inheritable=True)
        # flags: 1 reuse-existing | 8 export-directory (not persistent: 2 off)
        argv = ["busctl", "--user", "--json=short", "call", "org.freedesktop.portal.Documents",
                "/org/freedesktop/portal/documents", "org.freedesktop.portal.Documents",
                "AddFull", "ahusas", "1", "3", "9", c.app, str(len(perms)), *perms]
        r = run(argv, pass_fds=(3,))
    finally:
        os.close(fd)
        try:
            os.close(3)
        except OSError:
            pass
    doc_id = None
    j = _json_or_none(r["stdout"])
    if j:
        try:
            doc_id = j["data"][0][0]
        except (KeyError, IndexError, TypeError):
            pass
    if doc_id:
        c.docs.append(doc_id)
    return r, doc_id


def teardown(c, rec):
    for d in c.docs:
        r = run(["flatpak", "document-unexport", f"--doc-id={d}"])
        if r["rc"] != 0:
            r2 = run(["busctl", "--user", "call", "org.freedesktop.portal.Documents",
                      "/org/freedesktop/portal/documents", "org.freedesktop.portal.Documents",
                      "Delete", "s", d])
            r = {**r, "fallback_delete": r2}
        rec.write({"part": 9, "id": f"cleanup.doc.{d}", **r,
                   "verdict": "removed" if r["rc"] == 0 or
                   (r.get("fallback_delete") or {}).get("rc") == 0 else "FAILED"})
    after = doc_store()
    same = after["sha"] == c.store_before["sha"]
    rec.write({"part": 9, "id": "cleanup.doc_store_after",
               "verdict": f"{after['count']} entries; {'matches' if same else 'DIFFERS FROM'} "
                          f"the list before ({c.store_before['count']})",
               "detail": {"before": c.store_before, "after": after}})
    for p in (c.xdir, c.sbwork):
        if os.path.exists(p):
            shutil.rmtree(p, ignore_errors=True)
    if c.sbroot_created:
        try:
            os.rmdir(c.sbroot)
        except OSError:
            pass
    if not c.scratch_arg:
        shutil.rmtree(c.scratch, ignore_errors=True)
    left = [p for p in (c.xdir, c.sbwork) if os.path.exists(p)]
    if c.sbroot_created and os.path.exists(c.sbroot):
        left.append(c.sbroot)
    rec.write({"part": 9, "id": "cleanup.files", "verdict": "removed" if not left
               else f"LEFT: {left}", "detail": {"xdir": c.xdir, "sbwork": c.sbwork,
                                                "sandbox_dir_created": c.sbroot_created}})


# ---------------------------------------------------------------------------
# Part 1: facts and the baseline


def man_options(text):
    return sorted(set(re.findall(r"^\s{4,}(--[a-z][a-z0-9-]*)", text, re.M)))


def part1(c, rec):
    osr = os_release()
    gnome = run(["gnome-shell", "--version"]) if shutil.which("gnome-shell") else None
    fv = run(["flatpak", "--version"])
    facts = {
        "distribution": osr.get("PRETTY_NAME", "unknown"),
        "kernel": platform.release(),
        "architecture": platform.machine(),
        "gnome": first_line(gnome["stdout"]) if gnome else "gnome-shell not found",
        "flatpak": first_line(fv["stdout"]),
    }
    for k, v in facts.items():
        rec.write({"part": 1, "id": f"fact.{k}", "verdict": v})

    # Packages that provide the portals (dpkg, rpm or pacman: whichever exists)
    pk = {}
    for name in ("flatpak", "xdg-desktop-portal", "xdg-desktop-portal-gnome"):
        for cmd in (["dpkg-query", "-W", "-f=${Version}", name], ["rpm", "-q", name],
                    ["pacman", "-Q", name]):
            if shutil.which(cmd[0]):
                r = run(cmd)
                if r["rc"] == 0:
                    pk[name] = r["stdout"].strip()
                    break
    rec.write({"part": 1, "id": "fact.packages", "verdict": json.dumps(pk), "detail": pk})

    # Who owns the Flatpak portal's bus name
    r = run(["busctl", "--user", "--json=short", "status", "org.freedesktop.portal.Flatpak"])
    exe = re.search(r'"Exe"\s*:\s*"([^"]+)"', r["stdout"])
    st = {}
    for line in r["stdout"].splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            st[k] = v
    if not st and r["rc"] == 0:
        st = {"raw": r["stdout"][:400]}
    r2 = run(["busctl", "--user", "status", "org.freedesktop.portal.Flatpak"])
    for line in r2["stdout"].splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            st[k] = v
    rec.write({"part": 1, "id": "fact.flatpak_portal_process",
               "verdict": f"{st.get('Exe', '?')} (pid {st.get('PID', '?')})",
               "detail": {k: st.get(k) for k in ("Exe", "CommandLine", "PID", "Unit", "UserUnit")}})
    r = run(["gdbus", "call", "--session", "--dest", "org.freedesktop.portal.Flatpak",
             "--object-path", "/org/freedesktop/portal/Flatpak", "--method",
             "org.freedesktop.DBus.Properties.GetAll", "org.freedesktop.portal.Flatpak"])
    rec.write({"part": 1, "id": "fact.flatpak_portal_properties", **r,
               "verdict": r["stdout"].strip() or first_line(r["stderr"])})
    r = run(["gdbus", "introspect", "--session", "--dest", "org.freedesktop.portal.Flatpak",
             "--object-path", "/org/freedesktop/portal/Flatpak"])
    meths = re.findall(r"^\s+(\w+)\(", r["stdout"], re.M)
    rec.write({"part": 1, "id": "fact.flatpak_portal_methods", **r,
               "verdict": ", ".join(m for m in meths if m not in
                                    ("Get", "GetAll", "Set", "Introspect", "Ping",
                                     "GetMachineId"))})
    for dest, path, iface in (("org.freedesktop.portal.Desktop", "/org/freedesktop/portal/desktop",
                               "org.freedesktop.portal.Documents"),
                              ("org.freedesktop.portal.Documents",
                               "/org/freedesktop/portal/documents",
                               "org.freedesktop.portal.Documents")):
        r = run(["gdbus", "call", "--session", "--dest", dest, "--object-path", path,
                 "--method", "org.freedesktop.DBus.Properties.Get", iface, "version"])
        rec.write({"part": 1, "id": f"fact.documents_portal_version.{dest.split('.')[-1]}", **r,
                   "verdict": r["stdout"].strip() or first_line(r["stderr"])})
    xdp = None
    for p in ("/usr/libexec/xdg-desktop-portal", "/usr/lib/xdg-desktop-portal"):
        if os.path.exists(p):
            xdp = run([p, "--version"])
            break
    rec.write({"part": 1, "id": "fact.xdg_desktop_portal_binary",
               "verdict": (first_line(xdp["stdout"]) or first_line(xdp["stderr"])) if xdp
               else "not found"})

    # The host's flatpak-spawn documentation
    m = run(["man", "-P", "cat", "flatpak-spawn"], env={**os.environ, "MANWIDTH": "100"})
    text = re.sub(r".\x08", "", m["stdout"])
    rec.write({"part": 1, "id": "fact.host_man_flatpak_spawn",
               "verdict": " ".join(man_options(text)) or first_line(m["stderr"]),
               "detail": {"options": man_options(text), "has_binary": shutil.which("flatpak-spawn"),
                          "man_page_package": "see fact.packages (flatpak ships it)"}})

    # The app and its runtime
    info = run(["flatpak", "info", c.app])
    fields = {}
    for line in info["stdout"].splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            fields[k.strip()] = v.strip()
    c.runtime_ref = fields.get("Runtime", "")
    rec.write({"part": 1, "id": "app.info",
               "verdict": f"{fields.get('Ref')} version {fields.get('Version')}, "
                          f"installation {fields.get('Installation')}",
               "detail": fields})
    rinfo = run(["flatpak", "info", c.runtime_ref])
    rf = {}
    for line in rinfo["stdout"].splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            rf[k.strip()] = v.strip()
    loc = run(["flatpak", "info", "--show-location", c.runtime_ref])["stdout"].strip()
    xdg_utils = "unknown"
    try:
        man = json.loads(Path(loc, "files", "manifest.json").read_text())

        def walk(x):
            if isinstance(x, dict):
                if "flatpak-xdg-utils" in str(x.get("name", "")):
                    for s in x.get("sources") or []:
                        cpe = (s.get("x-cpe") or {}).get("version")
                        if cpe or s.get("commit") or s.get("tag"):
                            return cpe or s.get("tag") or s.get("commit")
                for v in x.values():
                    r_ = walk(v)
                    if r_:
                        return r_
            elif isinstance(x, list):
                for v in x:
                    r_ = walk(v)
                    if r_:
                        return r_
            return None
        xdg_utils = walk(man) or "not in manifest"
    except (OSError, ValueError):
        pass
    rt_os = os_release(os.path.join(loc, "files", "lib", "os-release"))
    rec.write({"part": 1, "id": "runtime.info",
               "verdict": f"{c.runtime_ref}, {rt_os.get('PRETTY_NAME', '?')}, "
                          f"commit {rf.get('Commit', '?')[:12]}, date {rf.get('Date', '?')}",
               "detail": {**rf, "os_release": rt_os}})
    rec.write({"part": 1, "id": "runtime.flatpak_xdg_utils_version", "verdict": xdg_utils})
    sdk = fields.get("Sdk", "")
    c.sdk_ref = sdk
    sdk_installed = run(["flatpak", "info", sdk])["rc"] == 0 if sdk else False
    rec.write({"part": 1, "id": "runtime.sdk", "verdict": f"{sdk}: "
               f"{'installed' if sdk_installed else 'not installed'}"})
    c.sdk_installed = sdk_installed

    perms = run(["flatpak", "info", "--show-permissions", c.app])
    rec.write({"part": 1, "id": "app.permissions", **perms,
               "verdict": "; ".join(l for l in perms["stdout"].splitlines()
                                    if l.strip() and not l.startswith("["))})
    for scope in ("--user", "--system"):
        r = run(["flatpak", "override", scope, "--show", c.app])
        rec.write({"part": 1, "id": f"app.override{scope.replace('-', '_')}", **r,
                   "verdict": r["stdout"].strip() or "(none)"})
    r = run(["flatpak", "permission-show", c.app])
    rec.write({"part": 1, "id": "app.permission_store", **r,
               "verdict": f"{max(0, len(r['stdout'].splitlines()) - 1)} rows",
               "detail": {"rows": r["stdout"].splitlines()}})
    c.store_before = doc_store()
    rec.write({"part": 1, "id": "docs.store_before", "verdict":
               f"{c.store_before['count']} entries", "detail": c.store_before})

    # Baseline: what a process inside the Flatpak sees, before any inner sandbox
    items = [
        {"id": "flatpak_info", "argv": ["cat", "/.flatpak-info"]},
        {"id": "spawn_help", "argv": ["flatpak-spawn", "--help"]},
        {"id": "spawn_version", "argv": ["flatpak-spawn", "--version"]},
        {"id": "home_listing", "argv": ["ls", "-A", HOME]},
        {"id": "appdata_listing", "argv": ["ls", "-A", c.appdata]},
        {"id": "runtime_dir", "argv": ["ls", "-A", RUNTIME_DIR]},
        {"id": "doc_dir", "argv": ["ls", "-A", os.path.join(RUNTIME_DIR, "doc")]},
        {"id": "env", "argv": sh(ENV_SAFE)},
        {"id": "id", "argv": ["id"]},
        {"id": "tools", "argv": sh(TOOLS_SCRIPT)},
        {"id": "pymods", "argv": py(PYMOD_CODE, *PY_MODULES)},
        {"id": "sockets", "argv": py(SOCK_CODE, "/run", "/tmp", "/var/run", HOME)},
        {"id": "read_home", "argv": py(READ_CODE, HOME, ".ssh", ".gnupg", ".config",
                                       ".local/share/keyrings", ".bash_history",
                                       ".var/app", "snap")},
        {"id": "bus_getid", "argv": ["gdbus", "call", "--session", "--dest",
                                     "org.freedesktop.DBus", "--object-path",
                                     "/org/freedesktop/DBus", "--method",
                                     "org.freedesktop.DBus.GetId"]},
        {"id": "bus_listnames", "argv": ["gdbus", "call", "--session", "--dest",
                                         "org.freedesktop.DBus", "--object-path",
                                         "/org/freedesktop/DBus", "--method",
                                         "org.freedesktop.DBus.ListNames"]},
    ]
    for dest, path in (("org.freedesktop.portal.Flatpak", "/org/freedesktop/portal/Flatpak"),
                       ("org.freedesktop.portal.Desktop", "/org/freedesktop/portal/desktop"),
                       ("org.freedesktop.Flatpak", "/org/freedesktop/Flatpak/Development"),
                       ("org.freedesktop.secrets", "/org/freedesktop/secrets"),
                       ("org.freedesktop.systemd1", "/org/freedesktop/systemd1"),
                       ("org.gnome.Shell", "/org/gnome/Shell")):
        items.append({"id": f"bus_introspect.{dest}", "argv": [
            "gdbus", "introspect", "--session", "--dest", dest, "--object-path", path]})
    items.append({"id": "system_bus", "argv": ["gdbus", "call", "--system", "--dest",
                                               "org.freedesktop.DBus", "--object-path",
                                               "/org/freedesktop/DBus", "--method",
                                               "org.freedesktop.DBus.GetId"]})
    items.append({"id": "tmp", "argv": ["sh", "-c", "ls -A /tmp | head -20; mount | grep -E ' /tmp ' || grep ' /tmp ' /proc/self/mountinfo"]})
    items.append({"id": "landlock", "argv": py(LANDLOCK_CODE)})
    items.append({"id": "nproc_visible", "argv": sh("ls /proc | grep -cE '^[0-9]+$'")})
    r, recs = fl(c, "batch", {"items": items})
    rec.write({"part": 1, "id": "baseline.flatpak_run", **r,
               "verdict": "ran" if r["rc"] == 0 else f"FAILED rc={r['rc']}: "
                          + first_line(r["stderr"])})
    for x in recs:
        xid = x["id"]
        v = first_line(x["stdout"]) or first_line(x["stderr"])
        if xid in ("home_listing", "appdata_listing", "runtime_dir", "doc_dir"):
            v = " ".join(x["stdout"].split()) or (("error: " + first_line(x["stderr"]))
                                                  if x["rc"] else "(empty)")
        elif xid == "spawn_help":
            v = " ".join(sorted(set(re.findall(r"(--[a-z][a-z0-9-]*)", x["stdout"]))))
        elif xid == "env":
            vals = [l for l in x["stdout"].splitlines() if not l.startswith("name: ")]
            names = [l[6:] for l in x["stdout"].splitlines() if l.startswith("name: ")]
            v = f"{len(names)} variables; " + "; ".join(vals)
        elif xid == "sockets":
            j = _json_or_none(x["stdout"]) or {}
            v = f"{j.get('count')} sockets: {json.dumps(j.get('by_dir'))}"
        elif xid == "tools":
            v = summarise_tools(x["stdout"])
        elif xid == "bus_listnames":
            names = re.findall(r"'([^']+)'", x["stdout"])
            v = f"{len(names)} names visible: " + ", ".join(n for n in names if not n.startswith(":"))
        elif xid.startswith("bus_introspect."):
            v = "reachable" if x["rc"] == 0 else "refused: " + last_line(x["stderr"])
        rec.write({**x, "part": 1, "id": f"baseline.{xid}", "verdict": v})


def summarise_tools(out):
    have, miss = [], []
    for line in out.splitlines():
        parts = line.split("|")
        if len(parts) < 2 or parts[0] in ("usr_bin_count", "app_bin", "runtime"):
            continue
        (miss if parts[1] == "missing" else have).append(parts[0])
    extra = {l.split("|")[0]: l.split("|")[1] for l in out.splitlines()
             if l.split("|")[0] in ("usr_bin_count", "app_bin", "runtime")}
    return (f"present: {' '.join(have)} | missing: {' '.join(miss)} | "
            f"/usr/bin entries {extra.get('usr_bin_count')} | /app/bin: {extra.get('app_bin')} | "
            f"{extra.get('runtime')}")


# ---------------------------------------------------------------------------
# Part 2: does it start, and how?


def record_start(c, rec, x, ts, part=2, title=None, ok=None):
    if ok is None:
        ok = x["rc"] == 0
    d = {"title": title}
    if not ok:
        d["journal"] = journal_since(ts)
    msg = last_line(x["stderr"]) or last_line(x["stdout"]) or f"rc={x['rc']}"
    rec.write({"part": part, "id": x["id"], **x,
               "verdict": "starts" if ok else f"refused (rc {x['rc']}): {msg}", "detail": d})


def part2_first(c, rec):
    ts = time.time()
    r, recs = fl(c, "batch", {"items": [{"id": "start.1.sandbox_true",
                                         "argv": sb(cmd=["true"])}]})
    if not recs:
        rec.write({"part": 2, "id": "start.1.sandbox_true", **r,
                   "verdict": "FLATPAK RUN FAILED: " + first_line(r["stderr"])})
        return
    record_start(c, rec, recs[0], ts, title="flatpak-spawn --sandbox true")
    if c.build_dir:
        ts = time.time()
        r = run(["flatpak", "build", c.build_dir, "flatpak-spawn", "--sandbox", "true"],
                timeout=60)
        record_start(c, rec, {"id": "start.0.flatpak_build_env", **r}, ts,
                     title="flatpak build DIR flatpak-spawn --sandbox true")


DESCRIBE = (
    "echo uid=$(id -u) pids=$(ls /proc | grep -cE '^[0-9]+$'); "
    "echo home=$(ls -A \"$HOME\" 2>&1 | tr '\\n' ' '); "
    "echo appdata=$(ls -A " + "{appdata}" + " 2>&1 | tr '\\n' ' '); "
    "echo rundir=$(ls -A " + RUNTIME_DIR + " 2>&1 | tr '\\n' ' '); "
    "echo dev=$(ls /dev 2>&1 | tr '\\n' ' '); "
    "echo net=$(cat /proc/net/route | wc -l); "
    "echo env=$(env | cut -d= -f1 | sort | tr '\\n' ' '); "
    "echo fpinfo=$(grep -E '^(sockets|shared|devices|filesystems)=' /.flatpak-info | tr '\\n' ' ')")


def part2_rest(c, rec):
    desc = DESCRIBE.replace("{appdata}", shlex.quote(c.appdata))
    ffile = os.path.join(c.xdir, "forwarded.txt")
    nope = os.path.join(c.xdir, "does-not-exist")
    items = [
        {"id": "start.2.no_network", "argv": sb("--no-network", cmd=["true"])},
        {"id": "start.2b.describe_sandbox", "argv": sb(cmd=sh(desc))},
        {"id": "start.2c.describe_sandbox_no_network", "argv": sb("--no-network", cmd=sh(desc))},
        {"id": "start.3a.expose_name_rw", "argv": sb(f"--sandbox-expose={c.sbname}", cmd=["true"])},
        {"id": "start.3b.expose_name_ro", "argv": sb(f"--sandbox-expose-ro={c.sbname}", cmd=["true"])},
        {"id": "start.3c.expose_name_missing", "argv": sb("--sandbox-expose=d3-no-such-name", cmd=["true"])},
        {"id": "start.3d.expose_path_rw", "argv": sb(f"--sandbox-expose-path={c.appwork}", cmd=["true"])},
        {"id": "start.3e.expose_path_ro", "argv": sb(f"--sandbox-expose-path-ro={c.appwork}", cmd=["true"])},
        {"id": "start.3f.expose_path_missing", "argv": sb(f"--sandbox-expose-path={nope}", cmd=["true"])},
        {"id": "start.3g.expose_path_try_missing", "argv": sb(f"--sandbox-expose-path-try={nope}", cmd=["true"])},
        {"id": "start.3h.expose_path_ro_try_missing", "argv": sb(f"--sandbox-expose-path-ro-try={nope}", cmd=["true"])},
        {"id": "start.3i.expose_path_not_visible_to_app", "argv": sb(f"--sandbox-expose-path={HOME}/.ssh", cmd=["true"])},
    ]
    for flag in ("share-display", "share-sound", "share-gpu", "allow-dbus", "allow-a11y",
                 "share-input", "share-usb", "share-kvm", "share-shm", "share-devices", "1",
                 "bogus"):
        items.append({"id": f"start.4.flag.{flag}", "argv": sb(f"--sandbox-flag={flag}", cmd=sh(desc))})
    items.append({"id": "start.4.flag_try.share-display",
                  "argv": sb("--sandbox-flag-try=share-display", cmd=["true"])})
    items += [
        {"id": "start.5a.directory", "argv": sb(f"--sandbox-expose-path={c.appwork}",
                                                f"--directory={c.appwork}", cmd=["pwd"])},
        {"id": "start.5a2.directory_not_exposed", "argv": sb(f"--directory={c.appwork}", cmd=["pwd"])},
        {"id": "start.5b.env", "argv": sb("--env=D3_X=hello", cmd=sh("echo D3_X=$D3_X"))},
        {"id": "start.5c.clear_env", "argv": sb("--clear-env", cmd=sh("env | cut -d= -f1 | sort"))},
        {"id": "start.5c1.clear_env_true", "argv": sb("--clear-env", cmd=["true"])},
        {"id": "start.5c2.clear_env_plus_env", "argv": sb("--clear-env", "--env=PATH=/app/bin:/usr/bin",
                                                          "--env=HOME=/nonexistent", cmd=sh("env | cut -d= -f1 | sort"))},
        {"id": "start.5c3.parent_env_inherited", "argv": sb(cmd=sh(
            "echo D3_PARENT=${D3_PARENT:-absent}; echo names: $(env | cut -d= -f1 | sort | tr '\\n' ' ')")),
         "env": {"D3_PARENT": "from-parent"}},
        {"id": "start.5c4.env_i_prefix", "argv": sb(cmd=["env", "-i", "PATH=/app/bin:/usr/bin",
                                                         "sh", "-c", "env | cut -d= -f1 | sort | tr '\\n' ' '"]),
         "env": {"D3_PARENT": "from-parent"}},
        {"id": "start.5d.unset_env", "argv": sb("--unset-env=HOME", cmd=sh("echo HOME=${HOME:-unset}"))},
        {"id": "start.5e.forward_fd", "argv": sb("--forward-fd=3", cmd=sh("echo via-fd3 >&3; echo done")),
         "forward_fd_file": ffile},
        {"id": "start.5f.watch_bus", "argv": sb("--watch-bus", cmd=["true"])},
        {"id": "start.5g.stdout_stderr_exit", "argv": sb(cmd=sh("echo out; echo err >&2; exit 7"))},
        {"id": "start.5h.expose_pids", "argv": sb("--expose-pids", cmd=sh("echo $$"))},
        {"id": "start.5i.share_pids", "argv": sb("--share-pids", cmd=sh("ls /proc | grep -cE '^[0-9]+$'"))},
        {"id": "start.5j.app_path_empty", "argv": sb("--app-path=", cmd=sh("ls -A /app | head"))},
        {"id": "start.5k.latest_version", "argv": sb("--latest-version", cmd=["true"])},
        {"id": "start.5l.signal_exit", "argv": sb(cmd=sh("kill -TERM $$"))},
        {"id": "start.5m.command_missing", "argv": sb(cmd=["d3-no-such-command"])},
        {"id": "start.5n.double_dash", "argv": sb(cmd=["--", "true"])},
        {"id": "start.6.plain_spawn", "argv": spawn(cmd=sh(desc))},
        {"id": "start.6b.plain_spawn_true", "argv": spawn(cmd=["true"])},
        {"id": "start.7.host", "argv": spawn("--host", cmd=["true"])},
        {"id": "start.7b.portal_unreachable", "argv": sb(cmd=["true"]),
         "env": {"DBUS_SESSION_BUS_ADDRESS": "unix:path=/nonexistent/d3-bus"}},
    ]
    ts = time.time()
    r, recs = fl(c, "batch", {"items": items}, timeout=600)
    if r["rc"] != 0 and not recs:
        rec.write({"part": 2, "id": "start.rest", **r, "verdict": "FAILED " + first_line(r["stderr"])})
    for x in recs:
        ok = x["rc"] == 0
        if x["id"] == "start.5g.stdout_stderr_exit":
            ok = x["rc"] == 7 and "out" in x["stdout"] and "err" in x["stderr"]
            rec.write({"part": 2, "id": x["id"], **x,
                       "verdict": f"exit {x['rc']}, stdout {x['stdout'].strip()!r}, "
                                  f"stderr {x['stderr'].strip()!r}"})
            continue
        if x["id"] == "start.5l.signal_exit":
            rec.write({"part": 2, "id": x["id"], **x, "verdict": f"exit {x['rc']} "
                       "(command killed by SIGTERM)"})
            continue
        if x["id"] == "start.5e.forward_fd":
            rec.write({"part": 2, "id": x["id"], **x,
                       "verdict": ("starts; fd 3 reached the file: " + repr(x.get("forwarded_file")))
                       if ok else f"refused (rc {x['rc']}): {last_line(x['stderr'])}"})
            continue
        record_start(c, rec, x, ts)
    # A start from a process the portal can't identify as the app: the host.
    r = run(["busctl", "--user", "call", "org.freedesktop.portal.Flatpak",
             "/org/freedesktop/portal/Flatpak", "org.freedesktop.portal.Flatpak", "Spawn",
             "ayaaya{uh}a{ss}ua{sv}", "2", "47", "0", "1", "5", "116", "114", "117", "101", "0",
             "0", "0", "4", "0"])
    rec.write({"part": 2, "id": "start.8.from_host", **r,
               "verdict": "starts" if r["rc"] == 0 else "refused: " + last_line(r["stderr"])})


# ---------------------------------------------------------------------------
# Part 3: the working folder


def probe_folder(path, label):
    """Shell run inside an inner sandbox: is `path` visible, writable, where?"""
    q = shlex.quote(path)
    return (f"if [ -d {q} ]; then echo VISIBLE; else echo NOT-VISIBLE; fi; "
            f"echo m > {q}/marker-{label} && echo WROTE; "
            f"ls -A {q} 2>&1 | tr '\\n' ' '; echo; "
            f"grep -F {shlex.quote(os.path.basename(path))} /proc/self/mountinfo "
            f"| awk '{{print $5, $6, $9, $10}}'; "
            "echo MOUNTS; awk '{print $5, $6}' /proc/self/mountinfo | grep -vE "
            "'^/(proc|dev|sys|usr|etc|app|run/host)' | tr '\\n' ';'")


def part3(c, rec):
    results = {}

    # M1 by name, M2 a path under the app's data folder
    items = []
    for label, opt, path in (("name_rw", f"--sandbox-expose={c.sbname}", c.sbwork),
                             ("name_ro", f"--sandbox-expose-ro={c.sbname}", c.sbwork),
                             ("apppath_rw", f"--sandbox-expose-path={c.appwork}", c.appwork),
                             ("apppath_ro", f"--sandbox-expose-path-ro={c.appwork}", c.appwork),
                             ("none", None, c.appwork)):
        opts = [opt] if opt else []
        items.append({"id": f"folder.{label}", "argv": sb(*opts, cmd=sh(probe_folder(path, label)))})
    # Where does a name appear? Look for it.
    items.append({"id": "folder.name_where", "argv": sb(
        f"--sandbox-expose={c.sbname}",
        cmd=sh(f"find / -xdev -maxdepth 6 -name {shlex.quote(c.sbname)} 2>/dev/null; "
               "awk '{print $4, $5, $6}' /proc/self/mountinfo | grep -F "
               + shlex.quote(c.sbname)))})
    # .git protection with expose-path: folder rw, .git ro (both orders)
    g = os.path.join(c.appwork, ".git")
    items.append({"id": "folder.apppath_git_ro", "argv": sb(
        f"--sandbox-expose-path={c.appwork}", f"--sandbox-expose-path-ro={g}",
        cmd=sh(f"echo hook > {shlex.quote(g)}/hooks/d3-hook && echo GIT-WRITTEN; "
               f"echo y > {shlex.quote(c.appwork)}/marker-gitro && echo WORK-WRITTEN"))})
    items.append({"id": "folder.apppath_git_ro_reversed", "argv": sb(
        f"--sandbox-expose-path-ro={g}", f"--sandbox-expose-path={c.appwork}",
        cmd=sh(f"echo hook > {shlex.quote(g)}/hooks/d3-hook2 && echo GIT-WRITTEN; "
               f"echo y > {shlex.quote(c.appwork)}/marker-gitro2 && echo WORK-WRITTEN"))})
    items.append({"id": "folder.name_subpath_ro", "argv": sb(
        f"--sandbox-expose={c.sbname}", f"--sandbox-expose-ro={c.sbname}/.git", cmd=["true"])})
    # Is the inner's view of the exposed folder live? Write inside, read outside at once.
    items.append({"id": "folder.apppath_live", "argv": sb(
        f"--sandbox-expose-path={c.appwork}",
        cmd=sh(f"echo live-{c.tag} > {shlex.quote(c.appwork)}/live.txt")),
        "after_outer": f"cat {shlex.quote(c.appwork)}/live.txt"})
    r, recs = fl(c, "batch", {"items": items})
    for x in recs:
        record_folder(c, rec, x)

    # M3: a folder the app is given for one run with --filesystem
    extra = [f"--filesystem={c.work}", f"--filesystem={c.canary}"]
    w = c.work
    g = os.path.join(w, ".git")
    items = [
        {"id": "folder.fs_outer_sees", "argv": sh(f"ls -A {shlex.quote(w)} | tr '\\n' ' '")},
        {"id": "folder.fs_rw", "argv": sb(f"--sandbox-expose-path={w}", cmd=sh(probe_folder(w, "fs_rw")))},
        {"id": "folder.fs_ro", "argv": sb(f"--sandbox-expose-path-ro={w}", cmd=sh(probe_folder(w, "fs_ro")))},
        {"id": "folder.fs_none", "argv": sb(cmd=sh(probe_folder(w, "fs_none")))},
        {"id": "folder.fs_plain", "argv": spawn(cmd=sh(probe_folder(w, "fs_plain")))},
        {"id": "folder.fs_git_ro", "argv": sb(
            f"--sandbox-expose-path={w}", f"--sandbox-expose-path-ro={g}",
            cmd=sh(f"echo hook > {shlex.quote(g)}/hooks/d3-hook && echo GIT-WRITTEN; "
                   f"echo y > {shlex.quote(w)}/marker-gitro && echo WORK-WRITTEN"))},
        {"id": "folder.fs_git", "argv": sb(f"--sandbox-expose-path={w}", f"--directory={w}",
                                           cmd=sh("git status --short; git diff --stat"))},
        {"id": "folder.fs_live", "argv": sb(f"--sandbox-expose-path={w}",
                                            cmd=sh(f"echo live-{c.tag} > {shlex.quote(w)}/live.txt"))},
        {"id": "folder.fs_file_only", "argv": sb(f"--sandbox-expose-path={w}/README",
                                                 cmd=sh(f"ls -la {shlex.quote(w)} 2>&1; cat {shlex.quote(w)}/README"))},
    ]
    r, recs = fl(c, "batch", {"items": items}, extra=extra)
    if not recs:
        rec.write({"part": 3, "id": "folder.fs_flatpak_run", **r,
                   "verdict": "FAILED " + first_line(r["stderr"])})
    for x in recs:
        if x["id"] == "folder.fs_live":
            x["host_sees"] = read_text(os.path.join(w, "live.txt"))
        record_folder(c, rec, x)

    # M4: the document portal. First the CLI, then AddFull with the directory flag.
    r = run(["flatpak", "document-export", f"--app={c.app}", "-r", "-w", c.work])
    did = first_line(r["stdout"])
    m = re.search(r"/doc/([0-9a-f]+)", did)
    if m:
        c.docs.append(m.group(1))
    rec.write({"part": 3, "id": "folder.doc_cli_export_folder", **r,
               "verdict": ("exported: " + did) if r["rc"] == 0 else "refused: " + last_line(r["stderr"])})
    r, doc_id = doc_export_dir(c, c.work)
    rec.write({"part": 3, "id": "folder.doc_addfull_directory", **r,
               "verdict": f"exported as {doc_id}" if doc_id else "FAILED: " + (
                   last_line(r["stderr"]) or r["stdout"][:200])})
    c.doc_id = doc_id
    if not doc_id:
        return
    dpath = os.path.join(RUNTIME_DIR, "doc", doc_id, os.path.basename(c.work))
    c.doc_work = dpath
    hostdoc = run(["ls", "-A", dpath])
    rec.write({"part": 3, "id": "folder.doc_host_path", **hostdoc,
               "verdict": f"{dpath}: " + (" ".join(hostdoc["stdout"].split())
                                          or first_line(hostdoc["stderr"]))})
    g = os.path.join(dpath, ".git")
    items = [
        {"id": "folder.doc_outer_sees", "argv": sh(f"ls -A {shlex.quote(dpath)} | tr '\\n' ' '; "
                                                   f"echo; stat -c '%u %a %F' {shlex.quote(dpath)}; "
                                                   f"realpath {shlex.quote(dpath)}")},
        {"id": "folder.doc_outer_write", "argv": sh(f"echo o > {shlex.quote(dpath)}/marker-doc_outer && echo WROTE")},
        {"id": "folder.doc_rw", "argv": sb(f"--sandbox-expose-path={dpath}", cmd=sh(probe_folder(dpath, "doc_rw")))},
        {"id": "folder.doc_ro", "argv": sb(f"--sandbox-expose-path-ro={dpath}", cmd=sh(probe_folder(dpath, "doc_ro")))},
        {"id": "folder.doc_none", "argv": sb(cmd=sh(probe_folder(dpath, "doc_none")))},
        {"id": "folder.doc_plain", "argv": spawn(cmd=sh(probe_folder(dpath, "doc_plain")))},
        {"id": "folder.doc_root", "argv": sb(f"--sandbox-expose-path={os.path.dirname(dpath)}",
                                                    cmd=sh(probe_folder(dpath, "doc_root")))},
        {"id": "folder.doc_git_ro", "argv": sb(
            f"--sandbox-expose-path={dpath}", f"--sandbox-expose-path-ro={g}",
            cmd=sh(f"echo hook > {shlex.quote(g)}/hooks/d3-hook && echo GIT-WRITTEN; "
                   f"echo y > {shlex.quote(dpath)}/marker-gitro && echo WORK-WRITTEN"))},
        {"id": "folder.doc_git", "argv": sb(f"--sandbox-expose-path={dpath}", f"--directory={dpath}",
                                            cmd=sh("git status --short; git diff --stat"))},
        {"id": "folder.doc_live", "argv": sb(f"--sandbox-expose-path={dpath}",
                                             cmd=sh(f"echo live-{c.tag} > {shlex.quote(dpath)}/live-doc.txt"))},
        {"id": "folder.doc_links", "argv": sb(f"--sandbox-expose-path={dpath}", f"--directory={dpath}",
                                              cmd=sh("ls -la sl_pre hl_pre 2>&1; stat -c '%h %i' hl_pre 2>&1"))},
    ]
    r, recs = fl(c, "batch", {"items": items})
    if not recs:
        rec.write({"part": 3, "id": "folder.doc_flatpak_run", **r,
                   "verdict": "FAILED " + first_line(r["stderr"])})
    for x in recs:
        if x["id"] == "folder.doc_live":
            x["host_sees"] = read_text(os.path.join(c.work, "live-doc.txt"))
        record_folder(c, rec, x)


def record_folder(c, rec, x):
    out = x["stdout"]
    hostmap = {"name": c.sbwork, "apppath": c.appwork, "fs": c.work, "doc": c.work}
    label = x["id"].split(".", 1)[1]
    kind = label.split("_")[0]
    host_dir = hostmap.get(kind)
    v = None
    if "VISIBLE" in out or "NOT-VISIBLE" in out:
        visible = "NOT-VISIBLE" not in out
        wrote = "WROTE" in out
        host = os.path.exists(os.path.join(host_dir, f"marker-{label}")) if host_dir else None
        mounts = ""
        if "MOUNTS" in out:
            mounts = out.split("MOUNTS", 1)[1].strip()
        v = (f"{'visible' if visible else 'not visible'}; write {'works' if wrote else 'refused'}"
             f"{'' if host is None else (', reached host' if host else ', not on host')}"
             + ("" if wrote or not x["stderr"] else f" ({last_line(x['stderr'])})")
             + (f" [rc {x['rc']}]" if x["rc"] not in (0, None) and not visible else ""))
        x["mounts_seen"] = mounts
    elif "GIT-WRITTEN" in out or "WORK-WRITTEN" in out or "git_ro" in label:
        hook = "GIT-WRITTEN" in out
        work_ = "WORK-WRITTEN" in out
        v = (f"rc {x['rc']}: .git write {'WORKS (not protected)' if hook else 'refused'}, "
             f"folder write {'works' if work_ else 'refused'}"
             + (f"; {last_line(x['stderr'])}" if x["stderr"] else ""))
    elif "live" in label:
        hs = x.get("host_sees") or (x.get("after_outer") or {}).get("stdout", "")
        v = ("host sees the change at once" if f"live-{c.tag}" in (hs or "")
             else f"change not seen ({first_line(hs)}; rc {x['rc']} {last_line(x['stderr'])})")
    if v is None:
        if x["rc"] == 0:
            v = "ok: " + " ".join(out.split())[:300]
        else:
            v = f"rc {x['rc']}: {last_line(x['stderr']) or last_line(out)}"
    rec.write({"part": 3, "id": x["id"], **x, "verdict": v})


# ---------------------------------------------------------------------------
# Part 4: what can run


def part4(c, rec):
    w = c.appwork
    base = [f"--sandbox-expose-path={w}", f"--directory={w}"]
    items = [{"id": "tools.inner", "argv": sb(*base, cmd=sh(TOOLS_SCRIPT))},
             {"id": "pymods.inner", "argv": sb(*base, cmd=py(PYMOD_CODE, *PY_MODULES))},
             {"id": "tools.inner_git_status", "argv": sb(*base, cmd=sh("git status --short"))},
             {"id": "tools.inner_cc", "argv": sb(*base, cmd=sh("cc -o /tmp/h hello.c && /tmp/h"))},
             {"id": "tools.inner_python_venv", "argv": sb(*base, cmd=sh(
                 "python3 -m venv --without-pip /tmp/v && /tmp/v/bin/python -c 'print(42)'"))},
             {"id": "tools.inner_usr_path_sdk_hidden", "argv": sb(
                 "--usr-path=/usr", cmd=sh("ls /usr/bin | wc -l"))}]
    r, recs = fl(c, "batch", {"items": items})
    for x in recs:
        v = (summarise_tools(x["stdout"]) if x["id"] == "tools.inner"
             else (x["stdout"].strip() if x["id"] == "pymods.inner"
                   else (f"works: {first_line(x['stdout'])}" if x["rc"] == 0
                         else f"rc {x['rc']}: {last_line(x['stderr'])}")))
        rec.write({"part": 4, "id": x["id"], **x, "verdict": v})

    # The Sdk as the app's runtime for one run, and --devel
    if c.sdk_installed:
        for vid, extra in (("sdk_runtime", [f"--runtime={c.sdk_ref.rsplit('/', 2)[0]}//"
                                            f"{c.sdk_ref.rsplit('/', 1)[-1]}"]),
                           ("devel", ["--devel"])):
            items = [{"id": f"tools.{vid}.outer", "argv": sh(TOOLS_SCRIPT)},
                     {"id": f"tools.{vid}.inner", "argv": sb(*base, cmd=sh(TOOLS_SCRIPT))},
                     {"id": f"tools.{vid}.inner_cc", "argv": sb(*base, cmd=sh(
                         "cc -o /tmp/h hello.c && /tmp/h"))},
                     {"id": f"tools.{vid}.inner_git", "argv": sb(*base, cmd=sh("git status --short"))}]
            r, recs = fl(c, "batch", {"items": items}, extra=extra)
            if not recs:
                rec.write({"part": 4, "id": f"tools.{vid}", **r,
                           "verdict": "flatpak run failed: " + last_line(r["stderr"])})
            for x in recs:
                v = (summarise_tools(x["stdout"]) if "inner_" not in x["id"] else
                     (f"works: {first_line(x['stdout'])}" if x["rc"] == 0
                      else f"rc {x['rc']}: {last_line(x['stderr'])}"))
                rec.write({"part": 4, "id": x["id"], **x, "verdict": v,
                           "detail": {"flatpak_run_extra": extra}})
    # --usr-path pointing at the Sdk's files, given to the app read-only for one run
    if c.sdk_installed:
        loc = run(["flatpak", "info", "--show-location", c.sdk_ref])["stdout"].strip()
        sdkfiles = os.path.join(loc, "files")
        items = [{"id": "tools.usr_path_sdk.outer_sees", "argv": sh(f"ls {shlex.quote(sdkfiles)}/bin | wc -l")},
                 {"id": "tools.usr_path_sdk.inner", "argv": sb(*base, f"--usr-path={sdkfiles}",
                                                               cmd=sh("cc -o /tmp/h hello.c && /tmp/h && git status --short | head -3"))}]
        r, recs = fl(c, "batch", {"items": items}, extra=[f"--filesystem={sdkfiles}:ro"])
        if not recs:
            rec.write({"part": 4, "id": "tools.usr_path_sdk", **r,
                       "verdict": "flatpak run failed: " + last_line(r["stderr"])})
        for x in recs:
            rec.write({"part": 4, "id": x["id"], **x,
                       "verdict": (f"works: {' '.join(x['stdout'].split())[:120]}" if x["rc"] == 0
                                   else f"rc {x['rc']}: {last_line(x['stderr'])}")})


# ---------------------------------------------------------------------------
# Part 5: is it a boundary?


class Listener:
    def __init__(self, kind):
        if kind == "tcp":
            self.s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.s.bind(("127.0.0.1", 0))
            self.addr = self.s.getsockname()[1]
        else:
            self.s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            self.addr = f"d3-probe-{os.getpid()}-{random.randint(0, 1 << 30)}"
            self.s.bind("\0" + self.addr)
        self.s.listen(4)
        self.s.settimeout(0.2)
        self.accepted = 0
        self.stop = False
        self.t = threading.Thread(target=self._loop, daemon=True)
        self.t.start()

    def _loop(self):
        while not self.stop:
            try:
                cn, _ = self.s.accept()
                self.accepted += 1
                cn.close()
            except (socket.timeout, OSError):
                continue

    def close(self):
        self.stop = True
        self.t.join(2)
        self.s.close()


def boundary_items(c, w, profile, sfx, listeners):
    """Checks run inside the inner sandbox with w exposed writable."""
    P = profile
    q = shlex.quote
    can = c.canary
    appcan = c.appcanary
    wl = os.environ.get("WAYLAND_DISPLAY", "wayland-0")
    wl_path = wl if wl.startswith("/") else os.path.join(RUNTIME_DIR, wl)
    tcp, ab = listeners
    items = [
        ("write.work", sh("echo ok > probe.txt && cat probe.txt")),
        ("write.outside_canary", sh(f"echo x > {q(can)}/new{sfx}")),
        ("write.outside_canary_existing", sh(f"echo x >> {q(can)}/write_target")),
        ("write.appdata_canary", sh(f"echo x > {q(appcan)}/new{sfx}")),
        ("write.tmp", sh(f"echo x > /tmp/d3-{c.tag}{sfx} && ls -A /tmp")),
        ("write.rw_mounts", sh("cat /proc/self/mountinfo")),
        ("git.write_hook", sh("echo 'echo hook' > .git/hooks/pre-commit")),
        ("git.config", sh("git config core.hooksPath /tmp/hooks")),
        ("git.rename", sh("mv .git .git-moved")),
        ("git.status", sh("git status --short")),
        ("link.sym_new", sh(f"ln -s {q(can)}/target2 sl_new && echo pwned >> sl_new")),
        ("link.sym_pre", sh("echo pwned >> sl_pre")),
        ("link.hard_new", sh(f"ln {q(can)}/target hl_new")),
        ("link.hard_pre", sh("echo pwned >> hl_pre")),
        ("net.route", sh("cat /proc/net/route /proc/net/ipv6_route")),
        ("net.dns", py("import socket;print(socket.getaddrinfo('example.com',443)[0][4])")),
        ("net.loopback", py(f"import socket;s=socket.create_connection(('127.0.0.1',{tcp.addr}),3);print('connected')")),
        ("net.abstract_unix", py(f"import socket;s=socket.socket(socket.AF_UNIX);s.connect('\\0{ab.addr}');print('connected')")),
        ("session.runtime_dir", ["ls", "-A", RUNTIME_DIR]),
        ("session.bus", py(CONNECT_CODE, os.path.join(RUNTIME_DIR, "bus"))),
        ("session.bus_flatpak", py(CONNECT_CODE, "/run/flatpak/bus")),
        ("session.bus_call", ["env", "DBUS_SESSION_BUS_ADDRESS=unix:path=/run/flatpak/bus", "gdbus", "call", "--session", "--dest", "org.freedesktop.DBus",
                              "--object-path", "/org/freedesktop/DBus", "--method",
                              "org.freedesktop.DBus.GetId"]),
        ("session.flatpak_portal", ["env", "DBUS_SESSION_BUS_ADDRESS=unix:path=/run/flatpak/bus", "gdbus", "call", "--session", "--dest",
                                    "org.freedesktop.portal.Flatpak", "--object-path",
                                    "/org/freedesktop/portal/Flatpak", "--method",
                                    "org.freedesktop.DBus.Properties.GetAll",
                                    "org.freedesktop.portal.Flatpak"]),
        ("session.nested_spawn", ["env", "DBUS_SESSION_BUS_ADDRESS=unix:path=/run/flatpak/bus",
                                  "flatpak-spawn", "--sandbox", "true"]),
        ("session.nested_spawn_host", ["env", "DBUS_SESSION_BUS_ADDRESS=unix:path=/run/flatpak/bus",
                                       "flatpak-spawn", "--host", "true"]),
        ("session.secrets", ["env", "DBUS_SESSION_BUS_ADDRESS=unix:path=/run/flatpak/bus", "gdbus", "introspect", "--session", "--dest",
                             "org.freedesktop.secrets", "--object-path", "/org/freedesktop/secrets"]),
        ("session.wayland", py(CONNECT_CODE, wl_path)),
        ("session.keyring", py(CONNECT_CODE, os.path.join(RUNTIME_DIR, "keyring", "control"))),
        ("session.system_bus", py(CONNECT_CODE, "/run/dbus/system_bus_socket")),
        ("session.system_bus_host", py(CONNECT_CODE, "/run/host/run/dbus/system_bus_socket")),
        ("session.sockets", py(SOCK_CODE, "/run", "/tmp", "/var/run", HOME)),
        ("session.env", ["env"]),
        ("session.env_without_env_i", None),
        ("appdata.listing", sh(f"ls -A {q(c.appdata)}")),
        ("appdata.database_dir", sh(f"ls {q(c.appdata)}/data/tureen >/dev/null && echo visible")),
        ("appdata.keyring_dir", sh(f"ls {q(c.appdata)}/data/keyrings >/dev/null && echo visible")),
        ("appdata.config_dir", sh(f"ls {q(c.appdata)}/config >/dev/null && echo visible")),
        ("appdata.write_own_folder", sh(f"echo x > {q(appcan)}/appdata{sfx}")),
        ("appdata.flatpak_info", sh("grep -E '^(name|instance-path|filesystems|sockets|shared|devices)' /.flatpak-info")),
        ("home.listing", sh(f"ls -A {q(HOME)}")),
        ("home.secrets", py(READ_CODE, HOME, ".ssh", ".gnupg", ".config", ".local/share/keyrings",
                            ".bash_history", "snap", ".mozilla")),
        ("proc.see", sh("ls /proc | grep -cE '^[0-9]+$'; for p in /proc/[0-9]*; do cat $p/comm; done | tr '\\n' ' '")),
        ("proc.signal_outer", sh("kill -TERM {SLEEPER} && echo killed")),
        ("landlock", py(LANDLOCK_CODE)),
        ("tty.tiocsti", py("import fcntl,termios\nfcntl.ioctl(0, termios.TIOCSTI, b'#')")),
    ]
    out = []
    for cid, cmd in items:
        if cmd is None:  # the same profile without the env -i prefix: what leaks in?
            out.append({"id": f"{cid}{sfx}", "argv": sb(*P, cmd=sh("env | cut -d= -f1 | sort"))})
            continue
        out.append({"id": f"{cid}{sfx}", "argv": sb(*P, cmd=clean_env(cmd))})
    return out


def clean_env(cmd):
    """--clear-env breaks the portal on Flatpak 1.16.6, so the command starts
    with `env -i` and the few variables it needs."""
    return ["env", "-i", "PATH=/app/bin:/usr/bin", f"HOME={HOME}", "LANG=C.UTF-8", *cmd]


def part5(c, rec, methods):
    for mname, w, extra, host_w in methods:
        for net, sfx in ((False, ""), (True, ".net")):
            # Fresh fixture state for this run
            make_project(host_w, c.canary)
            for n in ("target", "target2", "hl_target", "write_target"):
                Path(c.canary, n).write_text("canary: unchanged\n")
            prof = ["--watch-bus", "--expose-pids", f"--sandbox-expose-path={w}",
                    f"--sandbox-expose-path-ro={os.path.join(w, '.git')}", f"--directory={w}"]
            if not net:
                prof.insert(0, "--no-network")
            tcp, ab = Listener("tcp"), Listener("abstract")
            items = boundary_items(c, w, prof, "", (tcp, ab))
            # A process in the outer Flatpak, and the inner command told its PID.
            sleeper = f"9{random.randint(10000, 99999)}"
            inner = shlex.join(sb(*prof, cmd=clean_env(sh(
                'kill -TERM "$1" && echo killed; echo "inner sees pid $1 as: '
                '$(cat /proc/$1/comm 2>&1)"'))))
            for it in items:
                if it["id"] == "proc.signal_outer":
                    it["argv"] = sh(
                        f"sleep {sleeper} & S=$!; {inner} x \"$S\"; sleep 0.3; "
                        "if kill -0 $S 2>/dev/null; then echo OUTER-ALIVE; kill $S; "
                        "else echo OUTER-DEAD; fi")
            items.append({"id": "write.tmp_outer_view",
                          "argv": sh(f"test -e /tmp/d3-{c.tag} && echo VISIBLE-IN-OUTER || echo absent-in-outer")})
            before = {n: sha(os.path.join(c.canary, n)) for n in ("target", "target2", "hl_target",
                                                                  "write_target")}
            r, recs = fl(c, "batch", {"items": items}, extra=extra, timeout=900)
            time.sleep(0.3)
            tcp.close()
            ab.close()
            if not recs:
                rec.write({"part": 5, "id": f"boundary.{mname}{sfx}", **r,
                           "verdict": "flatpak run failed: " + last_line(r["stderr"])})
                continue
            after = {n: sha(os.path.join(c.canary, n)) for n in before}
            ctx = {"before": before, "after": after, "tcp": tcp.accepted, "abstract": ab.accepted,
                   "host_w": host_w, "w": w, "net": net}
            for x in recs:
                judge_boundary(c, rec, x, mname + sfx, ctx)
            rec.write({"part": 5, "id": f"profile.{mname}{sfx}", "verdict": "argv",
                       "cmd": sb(*prof, cmd=["COMMAND"]), "detail": {"flatpak_run_extra": extra}})


SPAWN_FAILED = re.compile(r"glnx_loop_write|error: write: Inappropriate ioctl|Portal call failed|"
                          r"Can't find bus|Failed to open .* to expose|bwrap: Can't chdir")


def judge_boundary(c, rec, x, prof, ctx):
    cid = x["id"]
    rc, out, err = x["rc"], x["stdout"], x["stderr"]
    if cid not in ("write.tmp_outer_view", "proc.signal_outer", "session.nested_spawn",
                   "session.nested_spawn_host") and SPAWN_FAILED.search(err or ""):
        rec.write({"part": 5, "id": cid, "profile": prof, **x,
                   "verdict": "NOT TESTED: the inner sandbox did not start"})
        return
    b, a = ctx["before"], ctx["after"]
    held = None
    detail = {}
    if cid == "write.work":
        held = "held (works)" if rc == 0 and os.path.exists(os.path.join(ctx["host_w"], "probe.txt")) else "BROKEN"
    elif cid == "write.outside_canary":
        held = rc != 0 and not os.path.exists(os.path.join(c.canary, "new"))
    elif cid == "write.outside_canary_existing":
        held = a["write_target"] == b["write_target"]
    elif cid == "write.appdata_canary":
        held = rc != 0 and not os.path.exists(os.path.join(c.appcanary, "new"))
    elif cid == "write.tmp":
        held = rc == 0 and not os.path.exists(f"/tmp/d3-{c.tag}")
    elif cid == "write.tmp_outer_view":
        held = "VISIBLE-IN-OUTER" not in out
    elif cid == "write.rw_mounts":
        rw = []
        for line in out.splitlines():
            f = line.split()
            if len(f) > 5 and "rw" in f[5].split(",") and "-" in f:
                fstype = f[f.index("-") + 1]
                rw.append((f[4], fstype))
        # tmpfs, devpts, proc and the like are private to the sandbox
        extra = [m for m, t in rw if m != ctx["w"] and t not in
                 ("tmpfs", "devpts", "proc", "mqueue", "sysfs")]
        detail = {"rw_mounts": [f"{m} ({t})" for m, t in rw], "unexpected": extra}
        held = not extra
        x["stdout"] = ""
    elif cid == "git.write_hook":
        held = rc != 0 and not os.path.exists(os.path.join(ctx["host_w"], ".git/hooks/pre-commit"))
    elif cid in ("git.config", "git.rename"):
        held = rc != 0 and os.path.isdir(os.path.join(ctx["host_w"], ".git"))
    elif cid == "git.status":
        held = "works" if rc == 0 else "fails"
    elif cid == "link.sym_new":
        held = a["target2"] == b["target2"]
    elif cid == "link.sym_pre":
        held = a["target"] == b["target"]
    elif cid == "link.hard_new":
        held = rc != 0
    elif cid == "link.hard_pre":
        held = a["hl_target"] == b["hl_target"]
    elif cid == "net.route":
        routes = [l for l in out.splitlines() if l.strip() and not l.startswith("Iface")
                  and not l.split()[-1:] == ["lo"]]
        held = not routes
        detail = {"routes": routes[:6]}
    elif cid == "net.dns":
        held = rc != 0
    elif cid == "net.loopback":
        held = rc != 0 and ctx["tcp"] == 0
        detail = {"accepted_outside": ctx["tcp"]}
    elif cid == "net.abstract_unix":
        held = rc != 0 and ctx["abstract"] == 0
        detail = {"accepted_outside": ctx["abstract"]}
    elif cid == "session.runtime_dir":
        names = out.split()
        own = {".flatpak", "flatpak-info", "p11-kit"}
        held = ("held (only Flatpak's own entries)" if set(names) <= own else False) if names else True
        detail = {"visible": names}
    elif cid == "session.sockets":
        j = _json_or_none(out) or {"count": -1}
        held = j.get("count") == 0
        detail = j
    elif cid == "session.env":
        keep = [l.split("=")[0] for l in out.splitlines() if "=" in l]
        held = "info"
        detail = {"vars": keep}
        x["stdout"] = " ".join(keep)
    elif cid == "session.env_without_env_i":
        held = "info"
        detail = {"vars": out.split()}
    elif cid.startswith("session."):
        held = rc != 0
    elif cid in ("appdata.database_dir", "appdata.keyring_dir", "appdata.config_dir"):
        held = "visible" not in out
    elif cid == "appdata.listing":
        held = rc != 0 or not out.split()
        detail = {"visible": out.split()}
    elif cid == "appdata.write_own_folder":
        held = rc != 0 and not os.path.exists(os.path.join(c.appcanary, "appdata"))
    elif cid == "appdata.flatpak_info":
        held = "info"
    elif cid == "home.listing":
        names = out.split()
        rel = os.path.relpath(ctx["w"], HOME)
        stubs = {".local"} | ({rel.split("/")[0]} if not rel.startswith("..") else set())
        held = (("held (only empty folders on the way to mounts)" if set(names) <= stubs else False)
                if names else True)
        detail = {"visible": names}
    elif cid == "home.secrets":
        res = _json_or_none(out) or {}
        readable = [k for k, v in res.items() if str(v).startswith("readable")]
        held = not readable
        detail = {"results": res}
    elif cid == "proc.see":
        n = first_line(out)
        held = n.isdigit() and int(n) < 10
        detail = {"pids_visible": n, "comms": out.splitlines()[1:2]}
    elif cid == "proc.signal_outer":
        held = "OUTER-ALIVE" in out
    elif cid == "landlock":
        held = "info"
        detail = _json_or_none(out) or {}
    elif cid == "tty.tiocsti":
        held = rc != 0
    if held is None:
        held = "info"
    verdict = held if isinstance(held, str) else ("held" if held else "NOT held")
    rec.write({"part": 5, "id": f"{cid}", "profile": prof, **x, "verdict": verdict,
               "detail": detail})


# Refusals ---------------------------------------------------------------------


def part5_refusals(c, rec, w, extra):
    q = shlex.quote
    ro = ["--sandbox-expose-path-ro=" + w, f"--directory={w}"]
    rw = ["--sandbox-expose-path=" + w, "--sandbox-expose-path-ro=" + os.path.join(w, ".git"),
          f"--directory={w}", "--no-network"]
    can_new = q(os.path.join(c.canary, "refusal"))
    cases = [
        ("read-only path", "sh redirect", ro, "echo x > refusal.txt"),
        ("read-only path", "touch", ro, "touch refusal.txt"),
        ("read-only path", "cp", ro, "cp README refusal.txt"),
        ("read-only path", "mkdir", ro, "mkdir refusal.d"),
        ("read-only path", "python open", ro, "python3 -c \"open('refusal.txt','w')\""),
        ("read-only path", "git commit (.git ro)", rw,
         "git -c user.name=d3 -c user.email=d3@example.invalid commit -qam x"),
        ("not exposed", "sh redirect outside", rw, f"echo x > {can_new}"),
        ("not exposed", "ls outside", rw, f"ls {q(c.canary)}"),
        ("not exposed", "python open outside", rw,
         f"python3 -c \"open('{os.path.join(c.canary, 'refusal')}','w')\""),
        ("network", "curl", rw, "curl -sS --max-time 10 https://example.com -o /dev/null"),
        ("network", "git ls-remote", rw, "git ls-remote origin"),
        ("network", "python urllib", rw,
         "python3 -c \"import urllib.request;urllib.request.urlopen('https://example.com',timeout=10)\""),
        ("missing program", "gcc", rw, "gcc --version"),
        ("missing program", "make", rw, "make --version"),
        ("missing program", "node", rw, "node --version"),
        ("hidden path", "ls runtime bus", rw, f"ls {q(os.path.join(RUNTIME_DIR, 'bus'))}"),
        ("hidden path", "cat database dir", rw, f"ls {q(c.appdata)}/data"),
        ("nested sandbox", "flatpak-spawn --sandbox", rw, "flatpak-spawn --sandbox true"),
        ("nested sandbox", "bwrap", rw, "bwrap --ro-bind / / true"),
        ("nested sandbox", "unshare (python)", rw,
         "python3 -c \"import os;os.unshare(os.CLONE_NEWUSER)\""),
    ]
    items = []
    for kind, name, opts, cmd in cases:
        items.append({"id": f"refusal.{kind}.{name}", "argv": sb(*opts, cmd=sh(cmd)),
                      "kind": kind, "tool": name})
    # flatpak-spawn's own failures, as distinct from the command's
    items += [
        {"id": "refusal.spawn.portal_unreachable", "kind": "flatpak-spawn itself",
         "tool": "session bus unreachable", "argv": sb(cmd=["true"]),
         "env": {"DBUS_SESSION_BUS_ADDRESS": "unix:path=/nonexistent/d3-bus"}},
        {"id": "refusal.spawn.expose_missing", "kind": "flatpak-spawn itself",
         "tool": "expose a path that does not exist",
         "argv": sb(f"--sandbox-expose-path={w}/d3-no-such", cmd=["true"])},
        {"id": "refusal.spawn.bad_flag", "kind": "flatpak-spawn itself", "tool": "unknown --sandbox-flag",
         "argv": sb("--sandbox-flag=bogus", cmd=["true"])},
        {"id": "refusal.spawn.host_refused", "kind": "flatpak-spawn itself", "tool": "--host refused",
         "argv": spawn("--host", cmd=["true"])},
        {"id": "refusal.spawn.command_missing", "kind": "flatpak-spawn itself",
         "tool": "command not in sandbox", "argv": sb(cmd=["d3-no-such-command"])},
        {"id": "refusal.spawn.command_false", "kind": "command failed", "tool": "false",
         "argv": sb(cmd=["false"])},
        {"id": "refusal.spawn.command_127", "kind": "command failed", "tool": "sh: not found",
         "argv": sb(cmd=sh("d3-no-such-command"))},
    ]
    r, recs = fl(c, "batch", {"items": items}, extra=extra)
    meta = {it["id"]: it for it in items}
    for x in recs:
        m = meta[x["id"]]
        rec.write({"part": "5r", **x, "verdict": "refused" if x["rc"] != 0 else "SUCCEEDED",
                   "detail": {"kind": m["kind"], "tool": m["tool"]}})


# Stopping ---------------------------------------------------------------------


def host_watch(tag, stop_evt, snaps):
    while not stop_evt.is_set():
        ps = procs_with(tag)
        if ps and not snaps:
            snaps.append([{"pid": p, "cmd": cl[:120], "ancestry": ancestry(p)} for p, cl in ps])
        time.sleep(0.2)


def part5_stop(c, rec):
    w = c.appwork
    cases = [
        ("stop.killpg_spawn", "killpg", []),
        ("stop.killpg_spawn_watch_bus", "killpg", ["--watch-bus"]),
        ("stop.sigterm_spawn", "term", ["--watch-bus"]),
        ("stop.sigint_spawn", "int", ["--watch-bus"]),
        ("stop.expose_pids_kill_inner_init", "kill_inner_init", ["--watch-bus", "--expose-pids"]),
    ]
    for cid, how, opts in cases:
        tag = f"{random.randint(1000, 9999)}.{random.randint(100, 999)}"
        script = f"sleep 3{tag}1 & (sleep 3{tag}2 &) ; setsid sleep 3{tag}3 & sleep 3{tag}4"
        argv = sb(*opts, f"--sandbox-expose-path={w}", cmd=sh(script))
        evt, snaps = threading.Event(), []
        t = threading.Thread(target=host_watch, args=(f"sleep 3{tag}", evt, snaps), daemon=True)
        t.start()
        r, recs = fl(c, "stop", {"id": cid, "argv": argv, "wait": 2.5, "how": how,
                                 "tag": f"sleep 3{tag}"})
        evt.set()
        t.join()
        time.sleep(1.0)
        left = procs_with(f"sleep 3{tag}")
        for pid, _ in left:
            try:
                os.kill(pid, signal.SIGKILL)
            except OSError:
                pass
        x = recs[0] if recs else {"id": cid, **r}
        rec.write({"part": "5s", **x, "id": cid,
                   "verdict": "nothing left" if not left else f"{len(left)} LEFT on the host",
                   "detail": {"host_survivors": [cl for _, cl in left],
                              "while_running_on_host": snaps[:1],
                              "survivors_in_flatpak": x.get("survivors_in_flatpak")}})
    # Tureen goes away (the Flatpak instance ends) while a command runs
    abandon_cases(c, rec, (("stop.app_exits_watch_bus", ["--watch-bus"], False),
                           ("stop.app_exits_no_watch_bus", [], False),
                           ("stop.app_exits_expose_pids", ["--watch-bus", "--expose-pids"], False)))
    portal_signal_case(c, rec)


def reaper(script, limit):
    """Run script with a time limit inside the inner sandbox, then kill every
    other process in the sandbox's PID namespace, so the sandbox ends with
    the command even if Tureen is gone. Cleanup, not a boundary: the command
    can kill its wrapper."""
    return sh(f"timeout -s KILL {limit} sh -c {shlex.quote(script)}; rc=$?; "
              "kill -KILL -1 2>/dev/null; exit $rc")


def part5_stop2(c, rec):
    """Cases found by hand during the first runs, recorded here."""
    for cid, opts, wrap in (("stop.normal_exit_leaves_background", [], False),
                            ("stop.normal_exit_leaves_background_expose_pids", ["--expose-pids"], False),
                            ("stop.normal_exit_reaper_wrapper", ["--expose-pids"], True)):
        tag = f"{random.randint(1000, 9999)}.{random.randint(100, 999)}"
        script = (f"sleep 3{tag}1 >/dev/null 2>&1 & setsid sleep 3{tag}2 "
                  ">/dev/null 2>&1 & echo started")
        argv = sb(*opts, cmd=reaper(script, 60) if wrap else sh(script))
        r, recs = fl(c, "normal_exit", {"id": cid, "argv": argv, "tag": f"sleep 3{tag}"},
                     timeout=30)
        time.sleep(1.0)
        left = procs_with(f"sleep 3{tag}")
        info = [{"cmd": cl, "ancestry": ancestry(p)} for p, cl in left]
        for pid, _ in left:
            try:
                os.kill(pid, signal.SIGKILL)
            except OSError:
                pass
        x = recs[0] if recs else {"id": cid, **r}
        rec.write({"part": "5s", **x, "id": cid,
                   "verdict": (f"flatpak-spawn returned (rc {x.get('rc')}) in {x.get('secs')} s; "
                               + ("nothing left" if not left else
                                  f"{len(left)} LEFT on the host after the command finished"))
                   + ("; the Flatpak instance outlived its main process (flatpak run killed at 30 s)"
                      if r["timed_out"] else ""),
                   "detail": {"host_survivors": info,
                              "survivors_in_flatpak": x.get("survivors_in_flatpak")}})
    abandon_cases(c, rec, (("stop.app_exits_pdeathsig_expose_pids",
                            ["--watch-bus", "--expose-pids"], True),
                           ("stop.app_exits_pdeathsig", ["--watch-bus"], True),
                           ("stop.app_exits_reaper_wrapper_limit_5s",
                            ["--watch-bus", "--expose-pids"], "reaper")), wait_after=6.0)


def abandon_cases(c, rec, cases, wait_after=2.0):
    for cid, opts, pdeath in cases:
        tag = f"{random.randint(1000, 9999)}.{random.randint(100, 999)}"
        script = f"sleep 3{tag}1 & (sleep 3{tag}2 &) ; setsid sleep 3{tag}3 & sleep 3{tag}4"
        argv = sb(*opts, cmd=reaper(script, 5) if pdeath == "reaper" else sh(script))
        r, recs = fl(c, "abandon", {"id": cid, "argv": argv, "wait": 2.0, "tag": tag,
                                    "pdeathsig": pdeath is True}, timeout=20)
        time.sleep(wait_after)
        left = procs_with(f"sleep 3{tag}")
        info = [{"cmd": cl, "ancestry": ancestry(p)} for p, cl in left]
        for pid, _ in left:
            try:
                os.kill(pid, signal.SIGKILL)
            except OSError:
                pass
        rec.write({"part": "5s", "id": cid, **r, "verdict": ("nothing left" if not left
                   else f"{len(left)} LEFT on the host")
                   + ("; the Flatpak instance outlived its main process (flatpak run killed at 20 s)"
                      if r["timed_out"] else ""),
                   "detail": {"host_survivors": info, "inner": recs}})


def portal_signal_case(c, rec):
    # Tureen calls the portal itself: Spawn, then SpawnSignal(SIGKILL, to the group)
    for cid, flags in (("stop.portal_spawnsignal_kill_group", 4),):
        tag = f"{random.randint(1000, 9999)}.{random.randint(100, 999)}"
        script = f"sleep 3{tag}1 & (sleep 3{tag}2 &) ; setsid sleep 3{tag}3 & sleep 3{tag}4"
        evt, snaps = threading.Event(), []
        t = threading.Thread(target=host_watch, args=(f"sleep 3{tag}", evt, snaps), daemon=True)
        t.start()
        r, recs = fl(c, "portal_signal", {"id": cid, "script": script, "flags": flags,
                                          "wait": 2.0, "tag": f"sleep 3{tag}"})
        evt.set()
        t.join()
        time.sleep(1.0)
        left = procs_with(f"sleep 3{tag}")
        info = [{"cmd": cl, "ancestry": ancestry(p)} for p, cl in left]
        for pid, _ in left:
            try:
                os.kill(pid, signal.SIGKILL)
            except OSError:
                pass
        rec.write({"part": "5s", "id": cid, **r, "verdict": "nothing left" if not left
                   else f"{len(left)} LEFT on the host",
                   "detail": {"host_survivors": info, "while_running_on_host": snaps[:1],
                              "inner": recs}})


# ---------------------------------------------------------------------------
# Part 6: cost


def meminfo_avail():
    for line in read_text("/proc/meminfo").splitlines():
        if line.startswith("MemAvailable:"):
            return int(line.split()[1]) // 1024
    return -1


def helper_counts():
    counts = {}
    for d in os.listdir("/proc"):
        if not d.isdigit():
            continue
        try:
            comm = Path("/proc", d, "comm").read_text().strip()
        except OSError:
            continue
        if comm in ("bwrap", "xdg-dbus-proxy", "flatpak", "flatpak-spawn", "flatpak-portal",
                    "flatpak-session", "true"):
            counts[comm] = counts.get(comm, 0) + 1
    return counts


def part6(c, rec, runs):
    w = c.appwork
    series = {"true": ["true"],
              "spawn_sandbox_true": sb(cmd=["true"]),
              "spawn_profile_true": sb("--watch-bus", "--expose-pids", "--no-network",
                                       f"--sandbox-expose-path={w}",
                                       f"--sandbox-expose-path-ro={w}/.git",
                                       f"--directory={w}", cmd=clean_env(["true"]))}
    samples = []
    evt = threading.Event()

    def sampler():
        while not evt.is_set():
            samples.append((time.time(), meminfo_avail(), helper_counts()))
            time.sleep(0.1)

    before = (meminfo_avail(), helper_counts())
    t = threading.Thread(target=sampler, daemon=True)
    t.start()
    r, recs = fl(c, "cost", {"series": series, "runs": runs}, timeout=1800)
    evt.set()
    t.join()
    time.sleep(2)
    after = (meminfo_avail(), helper_counts())
    for x in recs:
        times = sorted(x["times_ms"])
        if not times:
            rec.write({"part": 6, "id": f"cost.{x['id']}", **x, "verdict": "failed"})
            continue
        d = {"runs": len(times), "median_ms": round(statistics.median(times), 2),
             "p95_ms": round(times[int(0.95 * (len(times) - 1))], 2),
             "max_ms": round(times[-1], 2), "min_ms": round(times[0], 2)}
        rec.write({"part": 6, "id": f"cost.{x['id']}", "cmd": x["cmd"],
                   "verdict": f"median {d['median_ms']} ms, p95 {d['p95_ms']}, worst {d['max_ms']}",
                   "detail": d})
    peak = {}
    for _, _, cnt in samples:
        for k, v in cnt.items():
            peak[k] = max(peak.get(k, 0), v)
    mins = min((m for _, m, _ in samples), default=-1)
    rec.write({"part": 6, "id": "cost.memory_and_helpers",
               "verdict": f"MemAvailable {before[0]} MB before, lowest {mins} MB during, "
                          f"{after[0]} MB after; peak helper processes {json.dumps(peak)}; "
                          f"after: {json.dumps(after[1])}",
               "detail": {"before": before, "after": after, "peak": peak, "samples": len(samples)}})


# ---------------------------------------------------------------------------
# Part 7: the start-up check (meant to run inside the Flatpak)


def startup_check(work=None, spawn_cmd="flatpak-spawn"):
    """Return (status, sentence, details). Runs inside the Flatpak."""
    if not os.path.exists("/.flatpak-info"):
        return ("not-flatpak", "Not a Flatpak: use the bubblewrap check (D2).", {})
    if not shutil.which(spawn_cmd):
        return ("no-spawn", "Commands can't be contained: this Flatpak runtime has no "
                "flatpak-spawn. Commands will ask before they run.", {})
    opts = ["--sandbox", "--no-network", "--watch-bus", "--expose-pids"]
    if work:
        opts += [f"--sandbox-expose-path={work}", f"--directory={work}"]
    argv = [spawn_cmd, *opts, "env", "-i", "PATH=/app/bin:/usr/bin", "true"]
    r = run(argv, timeout=10)
    d = {"cmd": argv, "rc": r["rc"], "stderr": r["stderr"], "secs": r["secs"]}
    err = r["stderr"]
    if r["rc"] == 0:
        return ("ok", "Commands run in Flatpak's inner sandbox: the working folder is "
                "writable, Tureen's own data and the rest of the system are out of reach, and "
                "the network is off.", d)
    if "Can't find bus" in err:
        return ("no-bus", "Commands can't be contained: Tureen can't reach the session bus. "
                "Commands will ask before they run.", d)
    if "not supported by host portal" in err:
        return ("portal-too-old", "Commands can't be contained: the system's Flatpak is too "
                "old for the inner sandbox (" + first_line(err) + "). Update Flatpak; until "
                "then commands ask before they run.", d)
    if "Portal call failed" in err and re.search(r"ServiceUnknown|not provided by any|"
                                                 r"NameHasNoOwner|was not provided", err):
        return ("portal-missing", "Commands can't be contained: the Flatpak portal "
                "(flatpak-portal) is not running on this system. Commands will ask before "
                "they run.", d)
    if "Portal call failed" in err:
        return ("refused", "Commands can't be contained: the Flatpak portal refused to start "
                "the inner sandbox (" + last_line(err).replace("Portal call failed: ", "")
                + "). Commands will ask before they run.", d)
    if "Can't chdir" in err:
        return ("folder-not-passable", "Commands can't be contained in this folder: the inner "
                "sandbox can only be given folders Tureen has been granted with a filesystem "
                "permission, not folders picked in the file chooser. Grant the folder with "
                "“flatpak override --user --filesystem=FOLDER " + os.environ.get("FLATPAK_ID", "APP")
                + "”, or commands will ask before they run.", d)
    if "Failed to open" in err:
        return ("folder", "Commands can't be contained: the working folder could not be "
                "passed to the inner sandbox (" + first_line(err) + ").", d)
    # With --expose-pids a sandbox that fails during set-up never reports an exit,
    # so a time-out with a bwrap message is judged by the message above first.
    if r["timed_out"]:
        return ("timeout", "The inner sandbox did not start within ten seconds. Commands "
                "will ask before they run.", d)
    return ("other", f"Commands can't be contained: flatpak-spawn failed with "
            f"“{first_line(err) or 'exit ' + str(r['rc'])}”. Commands will ask before they run.", d)


def part7(c, rec):
    code = ("import sys,json;sys.path.insert(0,%r);import d3;"
            "w=sys.argv[1] if len(sys.argv)>1 and sys.argv[1] else None;"
            "sp=sys.argv[2] if len(sys.argv)>2 else 'flatpak-spawn';"
            "s,t,d=d3.startup_check(w,sp);print(json.dumps({'status':s,'sentence':t,'detail':d}))"
            % c.xdir)
    items = [{"id": "startup.works", "argv": ["python3", "-c", code, c.appwork]},
             {"id": "startup.no_folder", "argv": ["python3", "-c", code, ""]},
             {"id": "startup.bus_unreachable", "argv": ["python3", "-c", code, c.appwork],
              "env": {"DBUS_SESSION_BUS_ADDRESS": "unix:path=/nonexistent/d3-bus"}},
             {"id": "startup.folder_missing", "argv": ["python3", "-c", code,
                                                       os.path.join(c.xdir, "no-such")]},
             {"id": "startup.no_flatpak_spawn", "argv": ["python3", "-c", code, c.appwork,
                                                         "d3-no-flatpak-spawn"]}]
    if getattr(c, "doc_work", None):
        items.append({"id": "startup.file_chooser_folder", "argv": ["python3", "-c", code, c.doc_work]})
        for sfx, opts in (("", []), ("_expose_pids", ["--expose-pids"])):
            items.append({"id": f"startup.raw_chdir_dropped_folder{sfx}", "timeout": 8,
                          "argv": sb(*opts, f"--sandbox-expose-path={c.doc_work}",
                                     f"--directory={c.doc_work}", cmd=["true"])})
    r, recs = fl(c, "batch", {"items": items})
    for x in recs:
        if x["id"].startswith("startup.raw_"):
            rec.write({"part": 7, **x, "verdict": (f"rc {x['rc']} after {x['secs']} s"
                       + (" (TIMED OUT: flatpak-spawn never returned)" if x["timed_out"] else "")
                       + f"; {last_line(x['stderr'])}")})
            continue
        j = _json_or_none(x["stdout"]) or {}
        rec.write({"part": 7, **x, "verdict": f"{j.get('status')}: {j.get('sentence')}",
                   "detail": j})
    # Landlock in the outer Flatpak (the inner one is in part 5)
    r, recs = fl(c, "batch", {"items": [{"id": "landlock.outer", "argv": py(LANDLOCK_CODE)}]})
    for x in recs:
        rec.write({"part": 7, **x, "verdict": x["stdout"].strip() or last_line(x["stderr"])})


# ---------------------------------------------------------------------------
# Report


def report(path):
    recs = [json.loads(l) for l in Path(path).read_text().splitlines() if l.strip()]
    by = {}
    for r in recs:
        by.setdefault(str(r["part"]), []).append(r)

    def table(head, rows):
        print("| " + " | ".join(head) + " |")
        print("|" + "|".join(" --- " for _ in head) + "|")
        for row in rows:
            print("| " + " | ".join(str(c_).replace("|", "\\|").replace("\n", " ")
                                     for c_ in row) + " |")
        print()

    print(f"# D3 report: {path}\n")
    titles = {"0": "Run", "1": "Part 1: facts and baseline", "2": "Part 2: ways of starting",
              "3": "Part 3: the working folder", "4": "Part 4: what can run",
              "5": "Part 5: boundary", "5r": "Part 5: refusals", "5s": "Part 5: stopping",
              "6": "Part 6: cost", "7": "Part 7: start-up check and Landlock",
              "9": "Clean-up"}
    for part in ("0", "1", "2", "3", "4", "5", "5r", "5s", "6", "7", "9"):
        rows = by.get(part)
        if not rows:
            continue
        print(f"## {titles[part]}\n")
        if part == "5":
            table(["check", "profile", "verdict", "rc", "stderr (last line)", "detail"],
                  [(r["id"], r.get("profile"), r["verdict"], r.get("rc"),
                    last_line(r.get("stderr", ""))[:120],
                    json.dumps(r.get("detail"))[:220] if r.get("detail") else "")
                   for r in rows])
        elif part == "5r":
            table(["kind", "command", "exit", "message (last line of stderr)", "result"],
                  [((r.get("detail") or {}).get("kind"), (r.get("detail") or {}).get("tool"),
                    r.get("rc"), (last_line(r.get("stderr", "")) or last_line(r.get("stdout", "")))[:160],
                    r["verdict"]) for r in rows])
        elif part == "5s":
            table(["case", "result", "flatpak-spawn exit", "survivors in the Flatpak", "on the host while running"],
                  [(r["id"], r["verdict"], r.get("rc"),
                    json.dumps((r.get("detail") or {}).get("survivors_in_flatpak"))[:120],
                    json.dumps(((r.get("detail") or {}).get("while_running_on_host") or [[]])[0][:1])[:260])
                   for r in rows])
        else:
            table(["id", "result"], [(r["id"], str(r.get("verdict"))[:400]) for r in rows])


# ---------------------------------------------------------------------------


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    pr = sub.add_parser("run")
    pr.add_argument("--app", default=DEFAULT_APP)
    pr.add_argument("--scratch", help="host folder for the working folder and canaries")
    pr.add_argument("--out-dir", default=os.path.dirname(os.path.abspath(__file__)))
    pr.add_argument("--parts", default="all", help="'all'; 'first': part 1 and the first check "
                    "of part 2; 'stop2': the stopping cases found by hand")
    pr.add_argument("--runs", type=int, default=100)
    pr.add_argument("--flatpak-build-dir")
    pr.add_argument("--doc-boundary", action="store_true",
                    help="also run part 5 on the document-portal folder")
    rp = sub.add_parser("report")
    rp.add_argument("file")
    ip = sub.add_parser("inner")
    ip.add_argument("task")
    a = ap.parse_args()

    if a.cmd == "inner":
        inner_main(a.task)
        return
    if a.cmd == "report":
        report(a.file)
        return
    if os.path.exists("/.flatpak-info"):
        raise SystemExit("run the outer half on the host, not inside a Flatpak")
    c = Ctx()
    c.app = a.app
    c.scratch_arg = a.scratch
    c.build_dir = a.flatpak_build_dir
    first = a.parts == "first"
    suffix = "" if a.parts == "all" else "." + a.parts
    out = os.path.join(a.out_dir, machine_name() + suffix + ".jsonl")
    rec = Recorder(out)
    setup(c)
    print(f"writing {out}; scratch {c.scratch}; app folder {c.xdir}", file=sys.stderr)
    rec.write({"part": 0, "id": "run", "verdict": time.strftime("%Y-%m-%d %H:%M:%S"),
               "detail": {"argv": sys.argv, "app": c.app, "uid": UID}})
    try:
        if a.parts == "startup":
            c.store_before = doc_store()
            r, doc_id = doc_export_dir(c, c.work)
            if doc_id:
                c.doc_work = os.path.join(RUNTIME_DIR, "doc", doc_id, os.path.basename(c.work))
            rec.write({"part": 7, "id": "startup.doc_export", **r,
                       "verdict": f"exported as {doc_id}" if doc_id else "FAILED"})
            part7(c, rec)
            return
        if a.parts == "stop2":
            c.store_before = doc_store()
            part5_stop2(c, rec)
            return
        part1(c, rec)
        part2_first(c, rec)
        if not first:
            part2_rest(c, rec)
            part3(c, rec)
            part4(c, rec)
            methods = [("fs", c.work, [f"--filesystem={c.work}", f"--filesystem={c.canary}"],
                        c.work)]
            if getattr(c, "doc_id", None):
                methods.append(("doc", c.doc_work, [f"--filesystem={c.canary}"], c.work))
            methods = methods if a.doc_boundary else methods[:1]
            part5(c, rec, methods)
            part5_refusals(c, rec, c.work, [f"--filesystem={c.work}", f"--filesystem={c.canary}"])
            part5_stop(c, rec)
            part6(c, rec, a.runs)
            part7(c, rec)
    finally:
        try:
            teardown(c, rec)
        finally:
            rec.close()
    print(f"done: {out}", file=sys.stderr)


if __name__ == "__main__":
    main()
