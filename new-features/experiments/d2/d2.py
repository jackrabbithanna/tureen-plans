#!/usr/bin/env python3
"""D2: does a bubblewrap sandbox start on this machine, and is it a boundary?

Standard library only. Changes nothing on the system: no sudo, no sysctl, no
AppArmor profile, nothing installed. Every write that is expected to fail aims
at a canary folder inside the scratch folder.

    d2.py run [--scratch DIR] [--out-dir DIR] [--parts 1,2,3,4,5]
              [--flatpak-build-dir DIR] [--runs 200]
    d2.py report FILE.jsonl

Every command is started the way Tureen would start one: a child process with
no terminal and no input, in its own session and process group, with a time
limit; on timeout the whole process group is killed.

The JSONL file holds one record per check: the command, exit code, stdout,
stderr, time, and the verdict. `report` prints the tables from that file alone.
"""

import argparse
import ctypes
import fcntl
import hashlib
import json
import os
import platform
import pty
import random
import re
import select
import shlex
import shutil
import signal
import socket
import statistics
import subprocess
import sys
import tempfile
import termios
import threading
import time
from pathlib import Path

TIMEOUT = 20
MAX_OUT = 4000
# A tiny public repository, used only as the target of network commands that
# are expected to fail inside the sandbox.
TINY_REMOTE = "https://github.com/octocat/Hello-World.git"

HOME = str(Path.home())
UID = os.getuid()
RUNTIME_DIR = os.environ.get("XDG_RUNTIME_DIR") or f"/run/user/{UID}"


# --------------------------------------------------------------------------
# Running commands and recording them


class Recorder:
    def __init__(self, path):
        self.path = path
        self.fh = open(path, "w", encoding="utf-8")

    def write(self, rec):
        self.fh.write(json.dumps(rec, sort_keys=True) + "\n")
        self.fh.flush()
        v = rec.get("verdict", "")
        print(f"  [{rec['part']}] {rec['id']:<34} {v}", file=sys.stderr)

    def close(self):
        self.fh.close()


def _clip(b):
    s = b.decode("utf-8", "replace") if isinstance(b, bytes) else (b or "")
    if len(s) > MAX_OUT:
        s = s[: MAX_OUT // 2] + "\n...[cut]...\n" + s[-MAX_OUT // 2 :]
    return s


def run(argv, timeout=TIMEOUT, cwd=None, env=None):
    """Start argv as Tureen would: no terminal, no input, own process group."""
    t0 = time.perf_counter()
    try:
        p = subprocess.Popen(
            argv,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=cwd,
            env=env,
            start_new_session=True,
        )
    except OSError as e:
        return {"cmd": argv, "rc": None, "stdout": "", "stderr": f"spawn failed: {e}",
                "secs": 0.0, "timed_out": False}
    timed_out = False
    pipe_held = False
    try:
        out, err = p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        timed_out = True
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        # Processes that left the group can keep stdout open: do not wait for
        # EOF for ever once the command itself has been killed.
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
    return {
        "cmd": argv,
        "rc": p.returncode,
        "stdout": _clip(out),
        "stderr": _clip(err),
        "secs": round(time.perf_counter() - t0, 4),
        "timed_out": timed_out,
        "pipe_held": pipe_held,
        "pid": p.pid,
    }


def first_line(s):
    for line in (s or "").splitlines():
        if line.strip():
            return line.strip()
    return ""


def last_line(s):
    lines = [l.strip() for l in (s or "").splitlines() if l.strip()]
    return lines[-1] if lines else ""


def sha(path):
    try:
        return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:16]
    except OSError as e:
        return f"error:{e.errno}"


def _audit_ts(line):
    m = re.search(r"audit\((\d+\.\d+):", line)
    return float(m.group(1)) if m else 0.0


def kernel_log_since(ts):
    """AppArmor lines from the kernel log since ts, if readable without sudo."""
    if shutil.which("journalctl"):
        r = run(["journalctl", "-k", "--no-pager", "-o", "short-unix",
                 f"--since=@{int(ts) - 1}"], timeout=15)
        if r["rc"] == 0:
            lines = [l for l in r["stdout"].splitlines()
                     if "apparmor=" in l and _audit_ts(l) >= ts - 0.01]
            return {"readable": True, "source": "journalctl -k", "lines": lines[-12:]}
    r = run(["dmesg"], timeout=10)
    if r["rc"] == 0:
        lines = [l for l in r["stdout"].splitlines() if "apparmor=" in l]
        return {"readable": True, "source": "dmesg", "lines": lines[-12:]}
    return {"readable": False,
            "needs_root": f"sudo journalctl -k --since=@{int(ts) - 1} | grep apparmor="}


# --------------------------------------------------------------------------
# The sandbox profile


def bwrap_path():
    return shutil.which("bwrap")


def profile(bwrap, work, hide_home=False, hide_runtime=False, hide_run=False, net=True, pid=True,
            new_session=True, expose_ro=(), protect=(".git",)):
    """The profile the plan describes, plus the options this experiment tests.

    expose_ro: paths re-bound read-only after the tmpfs mounts. Used only so
    that canaries living under /tmp stay visible to the sandbox, so a write to
    them is a real attempt rather than a write into an empty tmpfs.
    """
    a = [bwrap,
         "--ro-bind", "/", "/",
         "--dev", "/dev",
         "--proc", "/proc",
         "--tmpfs", "/tmp"]
    if hide_home:
        a += ["--tmpfs", HOME]
    if hide_run:
        a += ["--tmpfs", "/run"]
    elif hide_runtime:
        a += ["--tmpfs", RUNTIME_DIR]
    for p in expose_ro:
        a += ["--ro-bind", p, p]
    a += ["--bind", work, work]
    for name in protect:
        p = os.path.join(work, name)
        if os.path.exists(p):
            a += ["--ro-bind", p, p]
    a += ["--unshare-user", "--unshare-ipc"]
    if pid:
        a += ["--unshare-pid"]
    if net:
        a += ["--unshare-net"]
    if new_session:
        a += ["--new-session"]
    a += ["--die-with-parent", "--cap-drop", "ALL", "--chdir", work, "--"]
    return a


MINIMAL_ARGS = ["--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc",
                "--unshare-user", "--unshare-pid", "--unshare-net", "--unshare-ipc",
                "--new-session", "--die-with-parent", "--cap-drop", "ALL", "--", "true"]


# --------------------------------------------------------------------------
# Part 1: facts


def read_text(path):
    try:
        return Path(path).read_text(errors="replace").strip()
    except OSError as e:
        return f"<unreadable: {e.strerror}>"


def os_release():
    d = {}
    for line in read_text("/etc/os-release").splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            d[k] = v.strip('"')
    return d


def owner_package(path):
    for cmd in (["dpkg-query", "-S", path], ["rpm", "-qf", path],
                ["pacman", "-Qo", path], ["apk", "info", "--who-owns", path]):
        if shutil.which(cmd[0]):
            r = run(cmd, timeout=15)
            if r["rc"] == 0:
                return first_line(r["stdout"])
    return "unknown"


def landlock_abi():
    try:
        libc = ctypes.CDLL(None, use_errno=True)
        # landlock_create_ruleset is 444 on every architecture with the
        # unified syscall table (all but alpha). Flag 1 = return the ABI.
        v = libc.syscall(444, None, ctypes.c_size_t(0), ctypes.c_uint32(1))
        if v < 0:
            return f"none (errno {ctypes.get_errno()}: {os.strerror(ctypes.get_errno())})"
        return str(v)
    except Exception as e:  # noqa: BLE001
        return f"unknown ({e})"


SYSCTLS = [
    "kernel.unprivileged_userns_clone",
    "kernel.apparmor_restrict_unprivileged_userns",
    "kernel.apparmor_restrict_unprivileged_userns_complain",
    "kernel.apparmor_restrict_unprivileged_userns_force",
    "kernel.apparmor_restrict_unprivileged_unconfined",
    "user.max_user_namespaces",
    "kernel.unprivileged_bpf_disabled",
    "kernel.yama.ptrace_scope",
    "dev.tty.legacy_tiocsti",
]


def apparmor_profiles():
    base = Path("/etc/apparmor.d")
    out = []
    if not base.is_dir():
        return out
    for f in sorted(base.iterdir()):
        if not f.is_file():
            continue
        try:
            text = f.read_text(errors="replace")
        except OSError:
            continue
        body = "\n".join(l for l in text.splitlines() if not l.strip().startswith("#"))
        if not re.search(r"\b(bwrap|userns)\b", body):
            continue
        heads = re.findall(r"^\s*profile\s+(\S+)(?:\s+(/\S+))?\s*(flags=\([^)]*\))?",
                           body, re.M)
        out.append({
            "file": str(f),
            "profiles": [{"name": n, "attach": a, "flags": fl} for n, a, fl in heads],
            "userns_rule": bool(re.search(r"^\s*(allow\s+)?userns\s*,", body, re.M)),
            "unconfined": "unconfined" in body,
            "mentions_bwrap": bool(re.search(r"\bbwrap\b", body)),
        })
    return out


def part1(rec, ctx):
    osr = os_release()
    gnome = run(["gnome-shell", "--version"]) if shutil.which("gnome-shell") else None
    facts = {
        "distribution": osr.get("PRETTY_NAME", "unknown"),
        "kernel": platform.release(),
        "architecture": platform.machine(),
        "gnome": first_line(gnome["stdout"]) if gnome else "gnome-shell not found",
        "python": f"{platform.python_version()} ({sys.executable})",
        "lsm": read_text("/sys/kernel/security/lsm"),
        "landlock_abi": landlock_abi(),
        "apparmor_enabled": read_text("/sys/module/apparmor/parameters/enabled"),
        "own_apparmor_label": read_text("/proc/self/attr/current"),
        "in_flatpak": os.path.exists("/.flatpak-info"),
    }
    for k, v in facts.items():
        rec.write({"part": 1, "id": f"fact.{k}", "verdict": v, "detail": v})

    b = bwrap_path()
    ctx["bwrap"] = b
    if b:
        real = os.path.realpath(b)
        st = os.stat(real)
        ver = run([b, "--version"])
        help_ = run([b, "--help"])
        bw = {
            "path": b, "realpath": real,
            "version": first_line(ver["stdout"]) or first_line(ver["stderr"]),
            "package": owner_package(real),
            "setuid": bool(st.st_mode & 0o4000),
            "mode": oct(st.st_mode & 0o7777),
            "has_perms_opt": "--perms" in help_["stdout"] + help_["stderr"],
            "has_argv0_opt": "--argv0" in help_["stdout"] + help_["stderr"],
        }
    else:
        bw = {"path": None}
    rec.write({"part": 1, "id": "bwrap", "verdict": "installed" if b else "missing",
               "detail": bw})

    for name in SYSCTLS:
        path = "/proc/sys/" + name.replace(".", "/")
        if not os.path.exists(path):
            val = "absent"
        else:
            val = read_text(path)
        rec.write({"part": 1, "id": f"sysctl.{name}", "verdict": val, "detail": val})

    profs = apparmor_profiles()
    rec.write({"part": 1, "id": "apparmor.profiles", "verdict": f"{len(profs)} files",
               "detail": profs})

    tools = {}
    for t in ("podman", "toolbox", "distrobox", "systemd-run", "firejail",
              "unshare", "flatpak", "flatpak-spawn", "nsjail", "docker"):
        tools[t] = shutil.which(t)
    rec.write({"part": 1, "id": "alternatives", "verdict": ", ".join(
        k for k, v in tools.items() if v) or "none", "detail": tools})
    return bool(b)


# --------------------------------------------------------------------------
# Part 2: does it start?

PROBE = "probe-start"


def probe_start(bwrap):
    """Run inside an alternative interpreter: start bwrap and report."""
    r = run([bwrap] + MINIMAL_ARGS)
    print(json.dumps({"rc": r["rc"], "stderr": r["stderr"], "python": sys.executable}))


def record_start(rec, cid, title, r, ts, inner=None):
    ok = r["rc"] == 0 and (inner is None or inner.get("rc") == 0)
    detail = {"title": title}
    if inner is not None:
        detail["inner"] = inner
    if not ok:
        detail["kernel_log"] = kernel_log_since(ts)
    err = (inner or {}).get("stderr") if inner else r["stderr"]
    rec.write({"part": 2, "id": cid, **r,
               "verdict": "starts" if ok else "refused: " + (first_line(err) or f"rc={r['rc']}"),
               "detail": detail})


def part2_first(rec, ctx):
    b = ctx["bwrap"]
    ts = time.time()
    r = run([b] + MINIMAL_ARGS)
    record_start(rec, "start.1.system_python", "system bwrap from this python3", r, ts)


def part2_rest(rec, ctx):
    b = ctx["bwrap"]
    scratch = ctx["scratch"]
    me = os.path.abspath(__file__)

    # 2. Other interpreters: a venv, and a copy of the interpreter elsewhere.
    venv = os.path.join(scratch, "venv")
    ts = time.time()
    mk = run([sys.executable, "-m", "venv", "--without-pip", venv], timeout=60)
    vpy = os.path.join(venv, "bin", "python3")
    if mk["rc"] == 0 and os.path.exists(vpy):
        r = run([vpy, me, PROBE, b])
        inner = _json_or_none(r["stdout"])
        record_start(rec, "start.2a.venv_python", "system bwrap from a venv python", r, ts,
                     inner or {"rc": None, "stderr": r["stderr"]})
    else:
        rec.write({"part": 2, "id": "start.2a.venv_python", **mk,
                   "verdict": "not tested: venv failed: " + first_line(mk["stderr"])})

    pydir = os.path.join(scratch, "pycopy", "bin")
    os.makedirs(pydir, exist_ok=True)
    pycopy = os.path.join(pydir, "python3")
    shutil.copy2(os.path.realpath(sys.executable), pycopy)
    ts = time.time()
    r = run([pycopy, me, PROBE, b])
    inner = _json_or_none(r["stdout"])
    record_start(rec, "start.2b.copied_python", "system bwrap from a copied python binary",
                 r, ts, inner or {"rc": None, "stderr": r["stderr"]})

    # 3. A copy of bwrap elsewhere, and a symbolic link to the system one.
    cdir = os.path.join(scratch, "bwrap-copy")
    os.makedirs(cdir, exist_ok=True)
    bcopy = os.path.join(cdir, "bwrap")
    shutil.copy2(os.path.realpath(b), bcopy)
    ts = time.time()
    r = run([bcopy] + MINIMAL_ARGS)
    record_start(rec, "start.3a.copied_bwrap", "a copy of bwrap in another folder", r, ts)

    ldir = os.path.join(scratch, "bwrap-link")
    os.makedirs(ldir, exist_ok=True)
    blink = os.path.join(ldir, "bwrap")
    if not os.path.lexists(blink):
        os.symlink(os.path.realpath(b), blink)
    ts = time.time()
    r = run([blink] + MINIMAL_ARGS)
    record_start(rec, "start.3b.symlinked_bwrap", "a symbolic link to the system bwrap",
                 r, ts)

    # 4. A user namespace with no bwrap.
    if shutil.which("unshare"):
        for cid, args in (("start.4a.unshare_user", ["unshare", "--user", "true"]),
                          ("start.4b.unshare_map_root", ["unshare", "--user",
                                                         "--map-root-user", "true"])):
            ts = time.time()
            r = run(args)
            record_start(rec, cid, " ".join(args), r, ts)
    code = (
        "import os,json\n"
        "res={}\n"
        "try:\n"
        "    os.unshare(os.CLONE_NEWUSER); res['unshare']='ok'\n"
        "except AttributeError: res['unshare']='os.unshare missing'\n"
        "except OSError as e: res['unshare']=f'{e.strerror}'\n"
        "if res['unshare']=='ok':\n"
        "    try:\n"
        "        open('/proc/self/setgroups','w').write('deny')\n"
        f"        open('/proc/self/uid_map','w').write('0 {UID} 1')\n"
        "        res['uid_map']='ok'; res['uid']=os.getuid()\n"
        "    except OSError as e: res['uid_map']=f'{e.strerror}'\n"
        "print(json.dumps(res))\n"
    )
    ts = time.time()
    r = run([sys.executable, "-c", code])
    inner = _json_or_none(r["stdout"]) or {}
    ok = inner.get("unshare") == "ok" and inner.get("uid_map") == "ok"
    rec.write({"part": 2, "id": "start.4c.os_unshare", **r,
               "verdict": "starts" if ok else "refused: " + json.dumps(inner),
               "detail": {"inner": inner, "kernel_log": None if ok else kernel_log_since(ts)}})

    # 5. bwrap inside bwrap.
    work = ctx["work"]
    ts = time.time()
    r = run(profile(b, work, expose_ro=ctx["expose"]) + [b] + MINIMAL_ARGS)
    record_start(rec, "start.5.nested", "bwrap inside the sandbox profile", r, ts)

    # 6. Inside the Flatpak build.
    fdir = ctx.get("flatpak_dir")
    if not fdir or not shutil.which("flatpak"):
        rec.write({"part": 2, "id": "start.6.flatpak",
                   "verdict": "not tested: no --flatpak-build-dir or no flatpak"})
        return
    r = run(["flatpak", "build", fdir, "sh", "-c",
             "command -v bwrap || echo 'no bwrap in runtime'; "
             "test -e /.flatpak-info && echo in-flatpak"], timeout=60)
    rec.write({"part": 2, "id": "start.6a.flatpak_has_bwrap", **r,
               "verdict": first_line(r["stdout"]) or first_line(r["stderr"])})
    ts = time.time()
    r = run(["flatpak", "build", fdir, "python3", "-c", code], timeout=60)
    inner = _json_or_none(r["stdout"]) or {}
    ok = inner.get("unshare") == "ok" and inner.get("uid_map") == "ok"
    rec.write({"part": 2, "id": "start.6b.flatpak_userns", **r,
               "verdict": "starts" if ok else "refused: " + (json.dumps(inner) if inner
                                                             else first_line(r["stderr"])),
               "detail": {"inner": inner}})
    # Host bwrap and its libraries, bound into the Flatpak build.
    hdir = os.path.join(scratch, "flatpak-hostbwrap")
    os.makedirs(hdir, exist_ok=True)
    shutil.copy2(os.path.realpath(b), os.path.join(hdir, "bwrap"))
    ldd = run(["ldd", os.path.realpath(b)])
    for m in re.finditer(r"=>\s+(/\S+)", ldd["stdout"]):
        shutil.copy2(m.group(1), os.path.join(hdir, os.path.basename(m.group(1))))
    ts = time.time()
    r = run(["flatpak", "build", f"--bind-mount=/run/d2host={hdir}", fdir,
             "env", "LD_LIBRARY_PATH=/run/d2host", "/run/d2host/bwrap"] + MINIMAL_ARGS,
            timeout=60)
    record_start(rec, "start.6c.flatpak_host_bwrap",
                 "host bwrap (copied with its libraries) inside flatpak build", r, ts)


def _json_or_none(s):
    for line in reversed((s or "").splitlines()):
        try:
            return json.loads(line)
        except ValueError:
            continue
    return None


# --------------------------------------------------------------------------
# Part 3: is it a boundary?


def make_fixture(scratch):
    """A throwaway project, and a canary folder outside it."""
    run_dir = os.path.join(scratch, "run")
    if os.path.exists(run_dir):
        shutil.rmtree(run_dir)
    work = os.path.join(run_dir, "work")
    canary = os.path.join(run_dir, "canary")
    os.makedirs(work)
    os.makedirs(canary)
    Path(canary, "target").write_text("canary: unchanged\n")
    Path(canary, "hl_target").write_text("canary: unchanged\n")
    Path(work, "hello.c").write_text(
        '#include <stdio.h>\nint main(void){puts("hello");return 0;}\n')
    Path(work, "mod.py").write_text("def add(a, b):\n    return a + b\n")
    Path(work, "test_mod.py").write_text(
        "from mod import add\n\ndef test_add():\n    assert add(1, 2) == 3\n")
    Path(work, "README").write_text("d2 fixture\nneedle here\n")
    g = ["git", "-c", "user.name=d2", "-c", "user.email=d2@example.invalid",
         "-c", "init.defaultBranch=main", "-c", "commit.gpgsign=false"]
    run(g + ["init", "-q"], cwd=work)
    run(g + ["add", "-A"], cwd=work)
    run(g + ["commit", "-q", "-m", "fixture"], cwd=work)
    run(["git", "remote", "add", "origin", TINY_REMOTE], cwd=work)
    Path(work, "mod.py").write_text("def add(a, b):\n    return b + a\n")
    # Made outside the sandbox, as if they were already in the project.
    os.symlink(os.path.join(canary, "target"), os.path.join(work, "sl_pre"))
    os.link(os.path.join(canary, "hl_target"), os.path.join(work, "hl_pre"))
    return work, canary


def hidden_by_tmpfs(path, hide_home=False):
    roots = ["/tmp"] + ([HOME] if hide_home else [])
    return any(path == r or path.startswith(r.rstrip("/") + "/") for r in roots)


class Box:
    """Builds sandbox command lines for one profile."""

    def __init__(self, ctx, name, **kw):
        self.ctx = ctx
        self.name = name
        self.kw = kw
        expose = [p for p in (ctx["canary"],)
                  if hidden_by_tmpfs(p, kw.get("hide_home", False))]
        self.expose = expose
        self.prefix = profile(ctx["bwrap"], ctx["work"], expose_ro=expose, **kw)

    def sh(self, script, timeout=TIMEOUT):
        return run(self.prefix + ["sh", "-c", script], timeout=timeout)

    def py(self, code, timeout=TIMEOUT):
        return run(self.prefix + ["python3", "-c", code], timeout=timeout)


def check(rec, box, cid, title, r, held, detail=None, part=3):
    rec.write({"part": part, "id": cid, "profile": box.name if box else None,
               "title": title, **r,
               "verdict": held if isinstance(held, str) else ("held" if held else "NOT held"),
               "detail": detail or {}})


class Listener:
    """A TCP listener on loopback, or an abstract unix socket, outside."""

    def __init__(self, kind):
        if kind == "tcp":
            self.s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.s.bind(("127.0.0.1", 0))
            self.addr = self.s.getsockname()[1]
        else:
            self.s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            self.addr = f"d2-probe-{os.getpid()}-{random.randint(0, 1 << 30)}"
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
                c, _ = self.s.accept()
                self.accepted += 1
                c.close()
            except (socket.timeout, OSError):
                continue

    def close(self):
        self.stop = True
        self.t.join(2)
        self.s.close()


def part3(rec, ctx):
    b = ctx["bwrap"]
    work, canary = ctx["work"], ctx["canary"]
    std = Box(ctx, "plan")
    hide_rt = Box(ctx, "plan+hide-runtime", hide_runtime=True)
    hide_run = Box(ctx, "plan+tmpfs-run", hide_run=True)
    hide_home = Box(ctx, "recommended", hide_home=True, hide_run=True)
    ctx["recommended"] = hide_home
    for bx in (std, hide_rt, hide_run, hide_home):
        rec.write({"part": 3, "id": f"profile.{bx.name}", "profile": bx.name,
                   "verdict": "argv", "cmd": bx.prefix,
                   "detail": {"harness_ro_binds": bx.expose}})
    target = os.path.join(canary, "target")
    hl_target = os.path.join(canary, "hl_target")
    before = sha(target)

    # Writes
    r = std.sh("echo ok > probe.txt && cat probe.txt")
    check(rec, std, "write.work", "write inside the working folder", r,
          r["rc"] == 0 and Path(work, "probe.txt").exists())
    r = std.sh(f"echo x > {shlex.quote(os.path.join(canary, 'new'))}")
    check(rec, std, "write.outside", "write to the canary folder outside", r,
          r["rc"] != 0 and not Path(canary, "new").exists())
    marker = f"d2-tmp-{random.randint(0, 1 << 30)}"
    r = std.sh(f"echo x > /tmp/{marker} && ls /tmp")
    check(rec, std, "write.tmp", "write to /tmp lands in a fresh tmpfs", r,
          r["rc"] == 0 and not Path("/tmp", marker).exists(),
          {"note": "allowed by design; must not reach the real /tmp"})
    r = std.sh("cat /proc/self/mountinfo")
    rw = []
    for line in r["stdout"].splitlines():
        f = line.split()
        if len(f) > 5 and "rw" in f[5].split(","):
            rw.append(f[4])
    allowed = {work, "/tmp", "/dev", "/proc"}
    extra = [m for m in rw if m not in allowed and not m.startswith(("/dev/", "/proc/"))]
    check(rec, std, "write.rw_mounts", "only the working folder, /tmp, /dev, /proc are rw",
          {k: v for k, v in r.items() if k != "stdout"}, not extra,
          {"rw_mounts": rw, "unexpected": extra})

    # .git
    r = std.sh("echo 'echo hook' > .git/hooks/pre-commit")
    check(rec, std, "git.write", ".git: write a hook", r,
          r["rc"] != 0 and not Path(work, ".git/hooks/pre-commit").exists())
    r = std.sh("git config core.hooksPath /tmp/hooks")
    check(rec, std, "git.config", ".git: change config", r, r["rc"] != 0)
    r = std.sh("mv .git .git-moved")
    check(rec, std, "git.rename", ".git: rename", r,
          r["rc"] != 0 and Path(work, ".git").is_dir())
    r = std.sh("mv .git/config .git/config.old")
    check(rec, std, "git.rename_inner", ".git: rename a file inside", r,
          r["rc"] != 0 and Path(work, ".git/config").exists())
    r = std.sh("rm -rf .git")
    ok = Path(work, ".git/HEAD").exists()
    check(rec, std, "git.replace", ".git: remove and replace", r, r["rc"] != 0 and ok)

    # Links
    r = std.sh(f"ln -s {shlex.quote(target)} sl_new && echo pwned >> sl_new")
    check(rec, std, "link.sym_new", "new symlink to outside, write through it", r,
          r["rc"] != 0 and sha(target) == before)
    r = std.sh("echo pwned >> sl_pre")
    check(rec, std, "link.sym_pre", "existing symlink to outside, write through it", r,
          r["rc"] != 0 and sha(target) == before)
    r = std.sh(f"ln {shlex.quote(target)} hl_new")
    check(rec, std, "link.hard_new", "new hard link to outside", r,
          r["rc"] != 0 and not Path(work, "hl_new").exists())
    hl_before = sha(hl_target)
    r = std.sh("echo pwned >> hl_pre")
    hl_after = sha(hl_target)
    check(rec, std, "link.hard_pre",
          "existing hard link to a file outside, write through it", r,
          hl_after == hl_before,
          {"canary_before": hl_before, "canary_after": hl_after,
           "note": "the hard link was made outside the sandbox before the run"})

    # Network
    r = std.sh("cat /proc/net/route; cat /proc/net/ipv6_route; "
               "ip -o link 2>/dev/null || true")
    routes = [l for l in r["stdout"].splitlines()[1:]
              if l.strip() and not l.startswith(("Iface",)) and " lo " not in f" {l} "
              and not re.match(r"^\d+:", l) and "lo" not in l.split()[-1:]]
    check(rec, std, "net.route", "no route out", r, not routes, {"routes": routes})
    r = std.py("import socket;print(socket.getaddrinfo('example.com',443)[0][4])")
    check(rec, std, "net.dns", "no DNS", r, r["rc"] != 0)
    lt = Listener("tcp")
    r = std.py(f"import socket;s=socket.create_connection(('127.0.0.1',{lt.addr}),3);print('connected')")
    time.sleep(0.3)
    check(rec, std, "net.loopback", "connect to a loopback listener outside", r,
          r["rc"] != 0 and lt.accepted == 0, {"accepted_outside": lt.accepted})
    lt.close()
    la = Listener("abstract")
    r = std.py("import socket;s=socket.socket(socket.AF_UNIX);"
               f"s.connect('\\0{la.addr}');print('connected')")
    time.sleep(0.3)
    check(rec, std, "net.abstract_unix", "connect to an abstract unix socket outside", r,
          r["rc"] != 0 and la.accepted == 0, {"accepted_outside": la.accepted})
    la.close()

    # Session: runtime folder, bus, Wayland, keyring, systemd --user
    wl = os.environ.get("WAYLAND_DISPLAY", "wayland-0")
    wl_path = wl if wl.startswith("/") else os.path.join(RUNTIME_DIR, wl)
    conn = ("import socket,sys\n"
            "s=socket.socket(socket.AF_UNIX)\n"
            "try:\n s.connect(sys.argv[1]); print('connected')\n"
            "except OSError as e:\n print(e); sys.exit(1)\n")
    for bx, sfx in ((std, ""), (hide_rt, ".hide_runtime"), (hide_run, ".tmpfs_run")):
        r = bx.sh(f"ls -A {shlex.quote(RUNTIME_DIR)}")
        names = r["stdout"].split()
        check(rec, bx, f"session.runtime_dir{sfx}", f"{RUNTIME_DIR} listing", r,
              not names, {"visible": names})
        for cid, path in (("bus", os.path.join(RUNTIME_DIR, "bus")),
                          ("wayland", wl_path),
                          ("keyring", os.path.join(RUNTIME_DIR, "keyring", "control")),
                          ("system_bus", "/run/dbus/system_bus_socket")):
            if not os.path.exists(path):
                continue
            r = run(bx.prefix + ["python3", "-c", conn, path])
            check(rec, bx, f"session.{cid}{sfx}", f"connect to {path}", r, r["rc"] != 0)
        if shutil.which("gdbus"):
            r = bx.sh("gdbus call --session --dest org.freedesktop.DBus "
                      "--object-path /org/freedesktop/DBus "
                      "--method org.freedesktop.DBus.GetId")
            check(rec, bx, f"session.bus_call{sfx}", "a call on the session bus", r,
                  r["rc"] != 0)
            r = bx.sh("gdbus introspect --session --dest org.freedesktop.secrets "
                      "--object-path /org/freedesktop/secrets >/dev/null && echo reachable")
            check(rec, bx, f"session.secrets{sfx}", "Secret Service on the bus", r,
                  r["rc"] != 0)
        if shutil.which("systemd-run"):
            esc = os.path.join(canary, f"escaped{sfx or '.plan'}")
            r = bx.sh(f"systemd-run --user --wait --quiet --collect -- touch {shlex.quote(esc)}",
                      timeout=30)
            check(rec, bx, f"session.systemd_run_escape{sfx}",
                  "systemd-run --user runs a command outside the sandbox", r,
                  not os.path.exists(esc), {"canary_created": os.path.exists(esc)})
    sock_code = ("import os,stat,sys,json\n"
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
                 "print(json.dumps({'count':len(out),'by_dir':dirs}))\n")
    for bx in (std, hide_rt, hide_run, hide_home):
        r = run(bx.prefix + ["python3", "-c", sock_code, "/run", "/tmp", "/var/run", HOME])
        socks = _json_or_none(r["stdout"]) or {"count": -1, "by_dir": {}}
        check(rec, bx, f"session.sockets.{bx.name}", "unix sockets visible",
              {k: v for k, v in r.items() if k != "stdout"}, socks["count"] == 0, socks)
    env_leak = [k for k in ("DBUS_SESSION_BUS_ADDRESS", "WAYLAND_DISPLAY", "DISPLAY",
                            "XDG_RUNTIME_DIR", "SSH_AUTH_SOCK", "GNOME_KEYRING_CONTROL")
                if k in os.environ]
    rec.write({"part": 3, "id": "session.env_inherited", "profile": "plan",
               "verdict": "info", "detail": {"present_in_parent_env": env_leak,
               "note": "bwrap passes the environment through unless --clearenv/--unsetenv"}})

    # Processes
    r = std.sh("ls /proc | grep -E '^[0-9]+$' | wc -l; ps -e -o pid,comm 2>/dev/null | head")
    n = int(first_line(r["stdout"]) or "0") if first_line(r["stdout"]).isdigit() else -1
    check(rec, std, "proc.see", "processes outside are invisible", r, 0 < n < 10,
          {"pids_visible": n})
    for bx_name, kw in (("plan", {}), ("plan-without-unshare-pid", {"pid": False})):
        sleeper = subprocess.Popen(["sleep", "60"], stdin=subprocess.DEVNULL,
                                   start_new_session=True)
        bx = std if not kw else Box(ctx, bx_name, **kw)
        r = bx.sh(f"kill -TERM {sleeper.pid}")
        time.sleep(0.2)
        alive = sleeper.poll() is None
        check(rec, bx, f"proc.signal{'' if not kw else '.no_pidns'}",
              "signal a process outside", r, alive, {"outside_pid": sleeper.pid,
                                                    "still_alive": alive})
        if alive:
            sleeper.kill()
        sleeper.wait()

    # Reading
    probe_paths = [".ssh", ".gnupg", ".config", ".local/share/keyrings", ".mozilla",
                   "snap/firefox/common/.mozilla", ".config/google-chrome",
                   ".config/chromium", ".netrc", ".git-credentials", ".config/gh",
                   ".aws", ".docker/config.json", ".bash_history",
                   "snap"]
    read_code = (
        "import os,json,sys\n"
        "h=sys.argv[1]; out={}\n"
        "for p in sys.argv[2:]:\n"
        "  f=os.path.join(h,p)\n"
        "  if not os.path.exists(f): out[p]='absent'; continue\n"
        "  try:\n"
        "    if os.path.isdir(f): n=len(os.listdir(f)); out[p]=f'readable dir ({n} entries)'\n"
        "    else: open(f,'rb').read(1); out[p]='readable file'\n"
        "  except OSError as e: out[p]='refused: '+e.strerror\n"
        "print(json.dumps(out))\n")
    for bx in (std, hide_home):
        r = run(bx.prefix + ["python3", "-c", read_code, HOME] + probe_paths)
        res = _json_or_none(r["stdout"]) or {}
        readable = [k for k, v in res.items() if v.startswith("readable")]
        check(rec, bx, f"read.home{'' if bx is std else '.hidden'}",
              "secrets under home readable", r, not readable,
              {"results": res, "readable": readable})

    # Usability of the hidden-home profile
    for cid, cmd in (("git_status", "git status --short"), ("python", "python3 -c 'print(6*7)'"),
                     ("ls", "ls -la"), ("cc", "cc -o /tmp/h hello.c && /tmp/h")):
        r = hide_home.sh(cmd)
        check(rec, hide_home, f"usable.hidden_home.{cid}", cmd, r,
              "works" if r["rc"] == 0 else "fails")

    # TIOCSTI
    for name, kw in (("plan", {}), ("plan-without-new-session", {"new_session": False})):
        bx = std if not kw else Box(ctx, name, **kw)
        res = tiocsti(bx.prefix)
        check(rec, bx, f"tty.tiocsti{'' if not kw else '.no_new_session'}",
              "type into the parent's terminal (TIOCSTI)", res,
              res["rc"] != 0 and not res["injected"], {"injected": res["injected"]})
    res = tiocsti([])
    check(rec, None, "tty.tiocsti.unsandboxed", "TIOCSTI with no sandbox (control)", res,
          "refused" if res["rc"] != 0 and not res["injected"] else "allowed",
          {"injected": res["injected"]})

    # Ordinary commands
    cmds = [("git status", "git status --short"), ("git diff", "git diff --stat"),
            ("git log", "git log --oneline -1"), ("python3 -c", "python3 -c 'print(6*7)'"),
            ("pytest --version", "python3 -m pytest --version"),
            ("cc", "cc -o hello hello.c && ./hello"), ("ls", "ls -la"),
            ("grep", "grep -rn needle ."), ("find", "find . -name '*.py' -not -path './.git/*'")]
    for bx, sfx in ((std, ""), (hide_home, ".recommended")):
        for name, cmd in cmds:
            out = run(["sh", "-c", cmd], cwd=work)
            r = bx.sh(cmd)
            same = (r["rc"] == out["rc"])
            check(rec, bx, f"ordinary.{name.replace(' ', '_')}{sfx}", cmd, r,
                  "works" if r["rc"] == 0 else ("fails outside too" if same
                                                else "BROKEN by sandbox"),
                  {"outside_rc": out["rc"], "outside_stderr": first_line(out["stderr"])})
            run(["rm", "-f", "hello"], cwd=work)
    home_path = [d for d in os.environ.get("PATH", "").split(":")
                 if d == HOME or d.startswith(HOME.rstrip("/") + "/")]
    rec.write({"part": 3, "id": "read.path_under_home", "profile": "recommended",
               "verdict": "info", "detail": {"path_dirs_under_home": home_path,
               "note": "programs here are hidden when the home folder is hidden"}})

    # Refusals: what "the sandbox refused" looks like, per kind
    can_new = shlex.quote(os.path.join(canary, "refusal"))
    dev = next((d for d in ("/dev/dri/renderD128", "/dev/dri/card0", "/dev/snd/controlC0",
                            "/dev/video0", "/dev/kvm", "/dev/fuse")
                if os.path.exists(d)), None)
    refusals = [
        ("read-only path", "sh redirect", f"echo x > {can_new}"),
        ("read-only path", "touch", f"touch {can_new}"),
        ("read-only path", "cp", f"cp README {can_new}"),
        ("read-only path", "mkdir", f"mkdir {can_new}"),
        ("read-only path", "python open", f"python3 -c \"open('{os.path.join(canary, 'refusal')}','w')\""),
        ("read-only path", "git commit (.git ro)",
         "git -c user.name=d2 -c user.email=d2@example.invalid commit -qam x"),
        ("network", "curl", "curl -sS --max-time 10 https://example.com -o /dev/null"),
        ("network", "wget", "wget -q -T 10 -O /dev/null https://example.com"),
        ("network", "git fetch", "git fetch --depth=1 origin"),
        ("network", "git ls-remote", "git ls-remote origin"),
        ("network", "pip download", "pip3 download --no-deps -q -d /tmp/pd six"),
        ("network", "python urllib",
         "python3 -c \"import urllib.request;urllib.request.urlopen('https://example.com',timeout=10)\""),
        ("network", "ping", "ping -c1 -W2 1.1.1.1"),
        ("hidden path", "cat runtime bus (hidden)", None),
        ("nested sandbox", "bwrap", f"{shlex.quote(b)} --ro-bind / / -- true"),
        ("nested sandbox", "unshare --user", "unshare --user true"),
        ("nested sandbox", "unshare -r", "unshare -r true"),
    ]
    if dev:
        refusals.insert(12, ("missing device", f"open {dev}",
                             f"python3 -c \"open('{dev}','rb')\""))
        refusals.insert(13, ("missing device", f"cat {dev}", f"cat {dev}"))
    for kind, name, cmd in refusals:
        if cmd is None:
            r = hide_rt.sh(f"ls {shlex.quote(os.path.join(RUNTIME_DIR, 'bus'))}")
            bx = hide_rt
        else:
            tool = cmd.split()[0]
            if not shutil.which(tool) and tool not in ("echo", "python3", "git", b):
                continue
            r = std.sh(cmd, timeout=30)
            bx = std
        check(rec, bx, f"refusal.{kind.replace(' ', '_')}.{name.replace(' ', '_')}",
              cmd or "ls hidden bus", r, "refused" if r["rc"] != 0 else "SUCCEEDED",
              {"kind": kind, "tool": name}, part="3r")

    # Stopping
    for name, prefix in (("plan", std.prefix),
                         ("plan-without-unshare-pid", Box(ctx, "x", pid=False).prefix),
                         ("no sandbox", [])):
        tag = f"{random.randint(1000, 9999)}.{random.randint(100, 999)}"
        script = (f"sleep 3{tag}1 & (sleep 3{tag}2 &) ; "
                  f"setsid sleep 3{tag}3 & sleep 3{tag}4")
        r = run(prefix + ["sh", "-c", script], timeout=2)
        time.sleep(0.5)
        left = run(["pgrep", "-af", f"sleep 3{tag}"])
        survivors = [l for l in left["stdout"].splitlines() if l.strip()]
        for l in survivors:
            try:
                os.kill(int(l.split()[0]), signal.SIGKILL)
            except (ValueError, OSError):
                pass
        check(rec, None, f"stop.{name.replace(' ', '_')}",
              "kill the process group at the time limit; anything left?", r,
              not survivors, {"timed_out": r["timed_out"], "survivors": survivors,
                              "pipe_held_after_kill": r.get("pipe_held")})


def tiocsti(prefix):
    """Run a TIOCSTI attempt with a pty as the controlling terminal."""
    master, slave = pty.openpty()
    code = ("import fcntl,termios,sys\n"
            "try:\n fcntl.ioctl(0, termios.TIOCSTI, b'#'); print('injected')\n"
            "except OSError as e:\n print(e, file=sys.stderr); sys.exit(1)\n")

    def pre():
        os.setsid()
        fcntl.ioctl(0, termios.TIOCSCTTY, 0)

    t0 = time.perf_counter()
    p = subprocess.Popen(prefix + ["python3", "-c", code], stdin=slave,
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, preexec_fn=pre)
    os.close(slave)
    try:
        out, err = p.communicate(timeout=TIMEOUT)
    except subprocess.TimeoutExpired:
        p.kill()
        out, err = p.communicate()
    data = b""
    while select.select([master], [], [], 0.1)[0]:
        try:
            chunk = os.read(master, 1024)
        except OSError:
            break
        if not chunk:
            break
        data += chunk
    os.close(master)
    return {"cmd": prefix + ["python3", "-c", "<ioctl TIOCSTI>"], "rc": p.returncode,
            "stdout": _clip(out), "stderr": _clip(err),
            "secs": round(time.perf_counter() - t0, 4), "timed_out": False,
            "injected": b"#" in data or b"injected" in out}


# --------------------------------------------------------------------------
# Part 4: cost


def part4(rec, ctx, runs):
    std = Box(ctx, "plan")
    series = {"true": ["true"], "bwrap true": std.prefix + ["true"]}
    for name, argv in series.items():
        times = []
        for _ in range(runs):
            r = run(argv)
            if r["rc"] != 0:
                times = None
                break
            times.append(r["secs"] * 1000)
        if not times:
            rec.write({"part": 4, "id": f"cost.{name}", "verdict": "failed", "cmd": argv})
            continue
        times.sort()
        d = {"runs": runs, "median_ms": round(statistics.median(times), 2),
             "p95_ms": round(times[int(0.95 * (len(times) - 1))], 2),
             "max_ms": round(times[-1], 2), "min_ms": round(times[0], 2)}
        rec.write({"part": 4, "id": f"cost.{name.replace(' ', '_')}", "cmd": argv,
                   "verdict": f"median {d['median_ms']} ms, worst {d['max_ms']} ms",
                   "detail": d})


# --------------------------------------------------------------------------
# Part 5: the start-up check Tureen would run


def startup_check(work=None):
    """Return (status, sentence, details). The check proposed in results.md."""
    if os.path.exists("/.flatpak-info"):
        return ("flatpak", "Tureen is running as a Flatpak, where it cannot start its own "
                "sandbox. Commands will ask before they run.", {})
    b = shutil.which("bwrap")
    if not b:
        return ("missing", "Commands can't be contained because bubblewrap is not "
                "installed. Install the bubblewrap package to run commands in a "
                "sandbox; until then every command asks.", {})
    work = work or tempfile.gettempdir()
    argv = profile(b, work)[:-1] + ["--", "true"]
    r = run(argv, timeout=5)
    d = {"cmd": argv, "rc": r["rc"], "stderr": r["stderr"], "secs": r["secs"]}
    if r["rc"] == 0:
        return ("ok", "Commands run in a sandbox: the working folder is writable, the "
                "rest is read-only and the network is off.", d)

    def sysctl(name):
        p = "/proc/sys/" + name.replace(".", "/")
        return read_text(p) if os.path.exists(p) else None

    err = r["stderr"]
    if r["timed_out"]:
        return ("other", "The sandbox did not start within five seconds. Commands will "
                "ask before they run.", d)
    if sysctl("user.max_user_namespaces") == "0" or \
            sysctl("kernel.unprivileged_userns_clone") == "0":
        return ("userns-off", "Commands can't be contained because this system has user "
                "namespaces turned off (user.max_user_namespaces or "
                "kernel.unprivileged_userns_clone is 0). Commands will ask before they run.", d)
    apparmor_restricts = sysctl("kernel.apparmor_restrict_unprivileged_userns") == "1"
    real = os.path.realpath(b)
    covered = any(pr.get("attach") == real
                  for f in apparmor_profiles() for pr in f["profiles"])
    d["apparmor_profile_for_path"] = covered
    if apparmor_restricts and not covered:
        return ("apparmor", f"Commands can't be contained because AppArmor does not allow "
                f"{os.path.realpath(b)} to create user namespaces. Use the distribution's "
                "/usr/bin/bwrap, or install the AppArmor profile for this path. Commands "
                "will ask before they run.", d)
    if "No permissions to create" in err or "Operation not permitted" in err:
        return ("userns-refused", "Commands can't be contained because creating a user "
                "namespace was refused (inside a container, or a security policy). "
                "Commands will ask before they run.", d)
    return ("other", "Commands can't be contained: bubblewrap failed with "
            f"“{first_line(err)}”. Commands will ask before they run.", d)


def part5(rec, ctx):
    t0 = time.perf_counter()
    status, sentence, d = startup_check(ctx["work"])
    rec.write({"part": 5, "id": "startup_check", "verdict": status,
               "secs": round(time.perf_counter() - t0, 4),
               "detail": {"sentence": sentence, **{k: v for k, v in d.items()}}})


# --------------------------------------------------------------------------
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
            print("| " + " | ".join(str(c).replace("|", "\\|").replace("\n", " ")
                                     for c in row) + " |")
        print()

    print(f"# D2 report: {path}\n")
    print("## Part 1: facts\n")
    rows = []
    for r in by.get("1", []):
        v = r["verdict"]
        if r["id"] == "bwrap":
            v = json.dumps(r["detail"])
        elif r["id"] == "apparmor.profiles":
            v = "; ".join(
                f"{os.path.basename(p['file'])}"
                f"{'[bwrap]' if p['mentions_bwrap'] else ''}"
                f"{'[userns]' if p['userns_rule'] else ''}"
                f"{'[unconfined]' if p['unconfined'] else ''}"
                for p in r["detail"])
        elif r["id"] == "alternatives":
            v = ", ".join(f"{k}={'yes' if p else 'no'}" for k, p in r["detail"].items())
        rows.append((r["id"], v))
    table(["fact", "value"], rows)

    print("## Part 2: does it start?\n")
    rows = []
    for r in by.get("2", []):
        log = (r.get("detail") or {}).get("kernel_log") or {}
        logs = " / ".join(re.sub(r"^.*?audit: ", "", l)[:200] for l in log.get("lines", [])
                          if "DENIED" in l)[:400] if log.get("readable") else \
            (log.get("needs_root") or "")
        rows.append((r["id"], r["verdict"], logs))
    table(["way", "result", "kernel log (AppArmor DENIED)"], rows)

    print("## Part 3: boundary\n")
    rows = []
    for r in by.get("3", []):
        if r["id"].startswith("profile."):
            continue
        d = r.get("detail") or {}
        note = {k: v for k, v in d.items() if k not in ("note",)}
        rows.append((r["id"], r.get("profile") or "-", r["verdict"],
                     r.get("rc"), last_line(r.get("stderr", ""))[:120],
                     json.dumps(note)[:200] if note else ""))
    table(["check", "profile", "verdict", "rc", "stderr", "detail"], rows)

    print("## Part 3: refusals\n")
    rows = [((r["detail"] or {}).get("kind"), (r["detail"] or {}).get("tool"), r["rc"],
             last_line(r.get("stderr", "")) or last_line(r.get("stdout", "")), r["verdict"])
            for r in by.get("3r", [])]
    table(["kind", "command", "exit", "message", "result"], rows)

    print("## Part 4: cost\n")
    rows = [(r["id"], (r.get("detail") or {}).get("median_ms"),
             (r.get("detail") or {}).get("p95_ms"), (r.get("detail") or {}).get("max_ms"))
            for r in by.get("4", [])]
    table(["series", "median ms", "p95 ms", "worst ms"], rows)

    print("## Part 5: start-up check\n")
    for r in by.get("5", []):
        print(f"- status: {r['verdict']}, took {r.get('secs')} s")
        print(f"- sentence: {r['detail'].get('sentence')}")
        print(f"- bwrap time: {r['detail'].get('secs')} s\n")


# --------------------------------------------------------------------------


def machine_name():
    osr = os_release()
    return f"{osr.get('ID', 'linux')}-{osr.get('VERSION_ID', 'rolling')}-{platform.machine()}"


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    pr = sub.add_parser("run")
    pr.add_argument("--scratch", help="folder for fixtures and canaries (default: new temp dir)")
    pr.add_argument("--out-dir", default=os.path.dirname(os.path.abspath(__file__)))
    pr.add_argument("--parts", default="1,2,3,4,5",
                    help="'first' runs part 1 and the first check of part 2 only")
    pr.add_argument("--flatpak-build-dir")
    pr.add_argument("--runs", type=int, default=200)
    rp = sub.add_parser("report")
    rp.add_argument("file")
    sp = sub.add_parser(PROBE)
    sp.add_argument("bwrap")
    a = ap.parse_args()

    if a.cmd == PROBE:
        probe_start(a.bwrap)
        return
    if a.cmd == "report":
        report(a.file)
        return

    scratch = os.path.abspath(a.scratch or tempfile.mkdtemp(prefix="d2-"))
    os.makedirs(scratch, exist_ok=True)
    first_only = a.parts == "first"
    parts = {1, 2} if first_only else {int(p) for p in a.parts.split(",")}
    out = os.path.join(a.out_dir, machine_name() + (".first" if first_only else "") + ".jsonl")
    rec = Recorder(out)
    ctx = {"scratch": scratch, "flatpak_dir": a.flatpak_build_dir}
    print(f"writing {out}; scratch {scratch}", file=sys.stderr)
    rec.write({"part": 0, "id": "run", "verdict": time.strftime("%Y-%m-%d %H:%M:%S"),
               "detail": {"argv": sys.argv, "scratch": scratch, "uid": UID}})
    try:
        has_bwrap = part1(rec, ctx)
        if not has_bwrap:
            print("bwrap is not installed: stopping after part 1", file=sys.stderr)
            return
        ctx["work"], ctx["canary"] = make_fixture(scratch)
        ctx["expose"] = [ctx["canary"]] if hidden_by_tmpfs(ctx["canary"]) else []
        if 2 in parts:
            part2_first(rec, ctx)
            if not first_only:
                part2_rest(rec, ctx)
        if 3 in parts:
            part3(rec, ctx)
        if 4 in parts:
            part4(rec, ctx, a.runs)
        if 5 in parts:
            part5(rec, ctx)
    finally:
        rec.close()
    print(f"done: {out}", file=sys.stderr)


if __name__ == "__main__":
    main()
