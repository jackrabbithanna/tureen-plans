#!/usr/bin/env python3
"""D8: can the Tureen Flatpak, given host access, contain commands with the
host's bubblewrap started through `flatpak-spawn --host`?

Standard library only (the inner half also uses the runtime's `gi` for the
cases that call org.freedesktop.Flatpak directly). Two halves, as in d3.py:

- the outer half runs on the host. It sets up fixtures, starts the installed
  Flatpak with `flatpak run --talk-name=org.freedesktop.Flatpak
  --command=python3 APP <copy of this file> inner TASK.json`, checks the
  effects on the host, and writes the JSONL;
- the inner half runs inside the Flatpak and prints one JSON line per command.

    d8.py run [--app ID] [--out-dir DIR] [--parts first|all|stop|startup] [--runs 100]
    d8.py report FILE.jsonl

Nothing lasting is changed: host access and `--filesystem=` grants are on the
`flatpak run` command line of one run. Files are written only in three
folders named d8-experiment-*: one in the home folder (working folders), one
in /var/tmp (canaries: a place that stays visible, read-only, inside the
profile), and one in the app's data folder (this script and its task files).
All three are removed at the end. Document-portal entries made here are
removed at the end and the store is listed before and after.

Environment values are never recorded: names only.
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
MARK = "D8JSON "
HOST_ACCESS = "--talk-name=org.freedesktop.Flatpak"
SAFE_PATH = "/usr/local/bin:/usr/bin:/bin"
FP_NAME = "org.freedesktop.Flatpak"
FP_PATH = "/org/freedesktop/Flatpak/Development"
FP_IFACE = "org.freedesktop.Flatpak.Development"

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
    """Start argv as Tureen would: no terminal, no input, own process group,
    a time limit, the group killed at the limit, never a wait for EOF after."""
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


def proc_stat(pid):
    try:
        st = Path("/proc", str(pid), "stat").read_text()
        comm = st[st.index("(") + 1: st.rindex(")")]
        f = st[st.rindex(")") + 2:].split()
        return {"pid": int(pid), "comm": comm, "ppid": int(f[1]), "pgid": int(f[2]),
                "sid": int(f[3])}
    except (OSError, ValueError, IndexError):
        return None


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
        if tag in cl and "d8.py" not in cl and "pgrep" not in cl:
            st = proc_stat(d) or {"comm": "?"}
            out.append((int(d), st["comm"], cl))
    return out


def by_comm(procs):
    n = {}
    for _, comm, _ in procs:
        n[comm] = n.get(comm, 0) + 1
    return ", ".join(f"{k}×{v}" for k, v in sorted(n.items())) or "nothing"


def ancestry(pid):
    chain = []
    seen = 0
    while pid > 1 and seen < 12:
        st = proc_stat(pid)
        if not st:
            break
        chain.append(f"{pid}:{st['comm']}(pgid {st['pgid']}, sid {st['sid']})")
        pid = st["ppid"]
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
             "print(json.dumps({'count':len(out),'by_dir':dirs}))\n")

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

NLINK_CODE = ("import os,sys,json,time\n"
              "t=time.perf_counter(); out=[]; n=0\n"
              "for d,ds,fs in os.walk(sys.argv[1]):\n"
              "  for f in fs:\n"
              "    p=os.path.join(d,f); n+=1\n"
              "    try:\n"
              "      st=os.lstat(p)\n"
              "      if os.path.isfile(p) and not os.path.islink(p) and st.st_nlink>1: out.append(os.path.relpath(p,sys.argv[1]))\n"
              "    except OSError: pass\n"
              "print(json.dumps({'files':n,'multi_link':sorted(out),'ms':round((time.perf_counter()-t)*1000,1)}))\n")

# The environment is recorded by name only: values can hold secrets (tokens).
ENV_NAMES = "env | cut -d= -f1 | sort | tr '\\n' ' '"

NS_SCRIPT = ("for n in pid mnt user net ipc cgroup; do echo \"ns.$n=$(readlink /proc/self/ns/$n)\"; done; "
             "echo \"ppid=$PPID\"; echo \"parent=$(cat /proc/$PPID/comm 2>&1)\"; "
             "echo \"parent_exe=$(readlink /proc/$PPID/exe 2>&1)\"; "
             "echo \"pgid_sid=$(ps -o pgid=,sid=,tty= -p $$ 2>&1 | tr -s ' ')\"; "
             "echo \"cwd=$(pwd)\"; echo \"uid=$(id -u)\"; "
             "echo \"label=$(cat /proc/self/attr/current 2>&1)\"; "
             "echo \"cgroup=$(cat /proc/self/cgroup 2>&1 | tail -n1)\"; "
             "echo \"stdin=$(readlink /proc/self/fd/0)\"; "
             "echo \"flatpak_info=$(test -e /.flatpak-info && echo present || echo absent)\"; "
             "echo \"envnames=$(" + ENV_NAMES + ")\"")


# ===========================================================================
# Inner half: runs inside the Flatpak


def _nul(s):
    return list(os.fsencode(s) + b"\0")


class HostCommand:
    """Call org.freedesktop.Flatpak.Development.HostCommand directly, on one
    D-Bus connection, as Tureen could (it has Gio). No flatpak-spawn."""

    def __init__(self):
        import gi  # noqa: PLC0415
        from gi.repository import Gio, GLib  # noqa: PLC0415
        self.Gio, self.GLib = Gio, GLib
        self.bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
        self.exited = {}
        self.loop = GLib.MainLoop()
        self.bus.signal_subscribe(FP_NAME, FP_IFACE, "HostCommandExited", FP_PATH, None,
                                  Gio.DBusSignalFlags.NONE, self._on_exit)

    def _on_exit(self, _c, _s, _p, _i, _sig, params):
        pid, status = params.unpack()
        self.exited[pid] = status
        self.loop.quit()

    def start(self, argv, cwd, flags=0, env=None):
        Gio, GLib = self.Gio, self.GLib
        self.r, w = os.pipe()
        dn = os.open(os.devnull, os.O_RDONLY)
        fdl = Gio.UnixFDList.new()
        h0, h1, h2 = fdl.append(dn), fdl.append(w), fdl.append(w)
        os.close(dn)
        os.close(w)
        params = GLib.Variant("(ayaaya{uh}a{ss}u)", (_nul(cwd), [_nul(a) for a in argv],
                                                    {0: h0, 1: h1, 2: h2}, env or {}, flags))
        res, _ = self.bus.call_with_unix_fd_list_sync(
            FP_NAME, FP_PATH, FP_IFACE, "HostCommand", params, GLib.VariantType.new("(u)"),
            Gio.DBusCallFlags.NONE, -1, fdl, None)
        self.pid = res.unpack()[0]
        return self.pid

    def signal(self, sig, group):
        self.bus.call_sync(FP_NAME, FP_PATH, FP_IFACE, "HostCommandSignal",
                           self.GLib.Variant("(uub)", (self.pid, sig, group)), None,
                           self.Gio.DBusCallFlags.NONE, -1, None)

    def wait(self, secs):
        """Wait for HostCommandExited; return the wait status or None."""
        if self.pid in self.exited:
            return self.exited[self.pid]
        src = self.GLib.timeout_add(int(secs * 1000), self.loop.quit)
        self.loop.run()
        if self.pid in self.exited:
            self.GLib.source_remove(src)
        return self.exited.get(self.pid)

    def read(self, eof_wait=2.0):
        """Read what the pipe holds; say whether end of file arrived."""
        os.set_blocking(self.r, False)
        data, eof, t0 = b"", False, time.time()
        while time.time() - t0 < eof_wait:
            try:
                b = os.read(self.r, 65536)
            except BlockingIOError:
                time.sleep(0.05)
                continue
            if not b:
                eof = True
                break
            data += b
        return data, eof


def startup_check(work, bwrap="bwrap", spawn_cmd="flatpak-spawn", limit=10, bus=None):
    """The check Tureen would run inside the Flatpak when the user turns
    containment on with host access. Returns (status, sentence, details)."""
    tail = " Commands will ask before they run."
    if not os.path.exists("/.flatpak-info"):
        return ("not-flatpak", "Not a Flatpak: use the bubblewrap check (D2).", {})
    if not shutil.which(spawn_cmd):
        return ("no-flatpak-spawn", "Commands can't be contained: this Flatpak runtime has no "
                "flatpak-spawn." + tail, {})
    env = dict(os.environ)
    if bus:
        env["DBUS_SESSION_BUS_ADDRESS"] = bus
    r = run([spawn_cmd, "--host", "--watch-bus", "--clear-env", *profile(work, bwrap=bwrap),
             "true"], timeout=limit, env=env)
    d = {"rc": r["rc"], "secs": r["secs"], "stderr": r["stderr"][:400]}
    err = r["stderr"]
    msg = first_line(err)
    if r["timed_out"]:
        return ("timeout", f"The sandbox did not start within {limit} seconds." + tail, d)
    if r["rc"] == 0:
        return ("works", "Commands run in a sandbox on your system: the working folder is "
                "writable, the rest is read-only, your home folder is hidden and the network "
                "is off.", d)
    if "Can't find bus" in err or "Could not connect" in err:
        return ("no-bus", "Commands can't be contained: Tureen can't reach the session bus."
                + tail, d)
    if "ServiceUnknown" in err or "org.freedesktop.Flatpak was not provided" in err \
            or "NameHasNoOwner" in err:
        return ("no-host-access", "Tureen has not been given access to your system, so it "
                "can't run commands there. Grant it with `flatpak override --user "
                "--talk-name=org.freedesktop.Flatpak <app id>` and restart Tureen.", d)
    if "Failed to execute child process" in err or "No such file or directory" in err \
            and "Portal call failed" in err:
        return ("no-bwrap", "Commands can't be contained because bubblewrap is not installed "
                "on your system. Install the bubblewrap package; until then every command "
                "asks.", d)
    if "Portal call failed" in err:
        return ("refused-by-helper", "Commands can't be contained: the system refused to "
                f"start a command for Tureen ({msg})." + tail, d)
    if "Can't find source path" in err or "Can't chdir" in err or "Can't bind mount" in err \
            or "Can't mkdir" in err:
        return ("folder", "Commands can't be contained in this folder: bubblewrap could not "
                f"bind it ({msg}). Check that the folder exists." + tail, d)
    if "setting up uid map" in err or "RTM_NEWADDR" in err or "No permissions to create" in err \
            or "Operation not permitted" in err or "Creating new namespace failed" in err:
        return ("userns-refused", "Commands can't be contained because your system does not "
                "let bubblewrap create a sandbox (user namespaces are off, or AppArmor does "
                "not allow this copy of bwrap). Use the distribution's /usr/bin/bwrap."
                + tail, d)
    return ("other", f"Commands can't be contained: bubblewrap failed with \"{msg}\"." + tail, d)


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
            emit({"id": it["id"], **r})
    elif kind == "stop":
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
        try:
            p.wait(timeout=task.get("exit_wait", 5))
            exited = p.returncode
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGKILL)
            p.wait()
            exited = f"still running {task.get('exit_wait', 5)} s after {how}; killed group"
        # Never wait for EOF: read what is there, and say whether EOF came.
        os.set_blocking(p.stdout.fileno(), False)
        eof, t1 = False, time.time()
        while time.time() - t1 < 1.5:
            try:
                b = os.read(p.stdout.fileno(), 65536)
            except BlockingIOError:
                time.sleep(0.05)
                continue
            except OSError:
                break
            if not b:
                eof = True
                break
        emit({"id": task["id"], "cmd": task["argv"], "how": how, "rc": exited, "eof": eof,
              "secs": round(time.perf_counter() - t0, 3)})
    elif kind == "normal_exit":
        t0 = time.perf_counter()
        p = subprocess.Popen(task["argv"], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, start_new_session=True)
        try:
            p.wait(timeout=15)
            rc = p.returncode
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGKILL)
            p.wait()
            rc = "did not return in 15 s"
        returned = round(time.perf_counter() - t0, 3)
        os.set_blocking(p.stdout.fileno(), False)
        eof, data, t1 = False, b"", time.time()
        while time.time() - t1 < 3:
            try:
                b = os.read(p.stdout.fileno(), 65536)
            except BlockingIOError:
                time.sleep(0.05)
                continue
            if not b:
                eof = True
                break
            data += b
        emit({"id": task["id"], "cmd": task["argv"], "rc": rc, "returned_secs": returned,
              "eof": eof, "eof_secs": round(time.perf_counter() - t0, 3) if eof else None,
              "stdout": _clip(data)})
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
        emit({"id": task["id"], "cmd": task["argv"], "alive_before_exit": p.poll() is None})
        sys.stdout.flush()
        os._exit(0)
    elif kind == "gio":
        t0 = time.perf_counter()
        rec = {"id": task["id"], "cmd": task["argv"], "flags": task.get("flags", 0)}
        try:
            hc = HostCommand()
            rec["host_pid"] = hc.start(task["argv"], task.get("cwd", "/"), task.get("flags", 0),
                                       task.get("env"))
            if task.get("abandon"):
                time.sleep(task["wait"])
                rec["abandoned"] = True
                emit(rec)
                sys.stdout.flush()
                os._exit(0)
            if task.get("signal"):
                time.sleep(task["wait"])
                sig, group = task["signal"]
                hc.signal(sig, group)
                rec["signalled"] = [sig, group]
            st = hc.wait(task.get("exit_wait", 6))
            rec["exit_status"] = st
            rec["rc"] = None if st is None else os.waitstatus_to_exitcode(st)
            rec["exit_secs"] = round(time.perf_counter() - t0, 3)
            data, eof = hc.read()
            rec["stdout"], rec["eof"] = _clip(data), eof
        except Exception as e:  # noqa: BLE001
            rec["error"] = f"{type(e).__name__}: {e}"[:500]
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
        if task.get("gio"):
            times, err = [], None
            try:
                hc = HostCommand()
                for _ in range(task["runs"]):
                    t0 = time.perf_counter()
                    hc.start(task["gio"], "/", 3)
                    st = hc.wait(20)
                    hc.read(0.5)
                    os.close(hc.r)
                    if st != 0:
                        err = f"status {st}"
                        break
                    times.append((time.perf_counter() - t0) * 1000)
            except Exception as e:  # noqa: BLE001
                err = f"{type(e).__name__}: {e}"[:300]
            emit({"id": "gio_profile_true", "cmd": task["gio"], "times_ms": times,
                  "fail": {"stderr": err} if err else None})
    elif kind == "startup":
        for case in task["cases"]:
            t0 = time.perf_counter()
            st, sentence, d = startup_check(case["work"], bwrap=case.get("bwrap", "bwrap"),
                                            spawn_cmd=case.get("spawn_cmd", "flatpak-spawn"),
                                            bus=case.get("bus"))
            emit({"id": case["id"], "status": st, "sentence": sentence, "detail": d,
                  "secs": round(time.perf_counter() - t0, 3)})
    else:
        raise SystemExit(f"unknown task {kind}")


# ===========================================================================
# The bubblewrap profile (D2's recommended one)


def profile(work, bwrap="bwrap", hide_home=True, hide_run=True, net=False, pid=True,
            expose_ro=(), protect=(".git",), ro_files=(), clearenv=True, extra=(),
            bind_as=None):
    """D2's recommended profile. `bind_as`: bind `work` (a host path) at this
    path inside instead of at its own. `ro_files`: paths re-bound read-only
    after the working folder (the hard-link remedy)."""
    inside = bind_as or work
    a = [bwrap, "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc", "--tmpfs", "/tmp"]
    if hide_run:
        a += ["--tmpfs", "/run"]
    if hide_home:
        a += ["--tmpfs", HOME]
    for p in expose_ro:
        a += ["--ro-bind", p, p]
    a += [*extra, "--bind", work, inside]
    for name in protect:
        a += ["--ro-bind-try", os.path.join(work, name), os.path.join(inside, name)]
    for f in ro_files:
        a += ["--ro-bind", os.path.join(work, f), os.path.join(inside, f)]
    a += ["--unshare-user", "--unshare-ipc"]
    if pid:
        a += ["--unshare-pid"]
    if not net:
        a += ["--unshare-net"]
    a += ["--new-session", "--die-with-parent", "--cap-drop", "ALL"]
    if clearenv:
        a += ["--clearenv", "--setenv", "PATH", SAFE_PATH, "--setenv", "HOME", HOME,
              "--setenv", "LANG", "C.UTF-8"]
    a += ["--chdir", inside, "--"]
    return a


def host(*opts, cmd):
    return ["flatpak-spawn", "--host", *opts, *cmd]


def sh(script):
    return ["sh", "-c", script]


def py(code, *args):
    return ["python3", "-c", code, *args]


def reaper(script, limit):
    """D3's wrapper: a time limit inside, then kill everything left."""
    return sh(f"timeout -s KILL {limit} sh -c {shlex.quote(script)}; rc=$?; "
              "kill -KILL -1 2>/dev/null; exit $rc")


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
        print(f"  [{rec['part']}] {rec['id']:<46} {v[:120]}", file=sys.stderr)

    def close(self):
        self.fh.close()


class Ctx:
    pass


class Listener:
    """A TCP listener on loopback, or an abstract unix socket, outside."""

    def __init__(self, kind):
        if kind == "tcp":
            self.s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.s.bind(("127.0.0.1", 0))
            self.addr = self.s.getsockname()[1]
        else:
            self.s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            self.addr = f"d8-probe-{os.getpid()}-{random.randint(0, 1 << 30)}"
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


def fl(c, kind, payload, extra=(), timeout=300, host_access=True):
    """Run one inner task inside the installed Flatpak; return (outer result, inner records)."""
    c.task_n += 1
    tf = os.path.join(c.xdir, f"task-{c.task_n:03d}.json")
    Path(tf).write_text(json.dumps({"kind": kind, **payload}))
    argv = ["flatpak", "run", *([HOST_ACCESS] if host_access else []), *extra,
            "--command=python3", c.app, c.inner_script, "inner", tf]
    r = run(argv, timeout=timeout, limit=400000)
    recs = []
    for line in r["stdout"].splitlines():
        if line.startswith(MARK):
            recs.append(json.loads(line[len(MARK):]))
    r["stdout"] = _clip("\n".join(l for l in r["stdout"].splitlines()
                                  if not l.startswith(MARK)))
    os.unlink(tf)
    return r, recs


# ---------------------------------------------------------------------------
# Setup and teardown

CANARY_FILES = ("target", "target2", "hl_target", "write_target")


def reset_canary(c):
    for n in CANARY_FILES:
        with open(os.path.join(c.canary, n), "w") as f:  # keep the inode: hard links stay
            f.write("canary: unchanged\n")
    for n in os.listdir(c.canary):
        if n not in CANARY_FILES:
            os.unlink(os.path.join(c.canary, n))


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
    Path(work, "README").write_text("d8 fixture\nneedle here\n")
    g = ["git", "-c", "user.name=d8", "-c", "user.email=d8@example.invalid",
         "-c", "init.defaultBranch=main", "-c", "commit.gpgsign=false"]
    run(g + ["init", "-q"], cwd=work)
    run(g + ["add", "-A"], cwd=work)
    run(g + ["commit", "-q", "-m", "fixture"], cwd=work)
    Path(work, "mod.py").write_text("def add(a, b):\n    return b + a\n")
    os.symlink(os.path.join(canary, "target"), os.path.join(work, "sl_pre"))
    try:
        os.link(os.path.join(canary, "hl_target"), os.path.join(work, "hl_pre"))
        return True
    except OSError:
        return False  # another filesystem: no hard link possible


def setup(c):
    c.appdata = os.path.join(HOME, ".var", "app", c.app)
    if not os.path.isdir(c.appdata):
        raise SystemExit(f"{c.appdata} does not exist: is {c.app} installed and run once?")
    tag = f"{time.strftime('%Y%m%d-%H%M%S')}-{random.randint(1000, 9999)}"
    c.tag = tag
    c.xdir = os.path.join(c.appdata, f"d8-experiment-{tag}")
    os.makedirs(c.xdir)
    c.inner_script = os.path.join(c.xdir, "d8.py")
    shutil.copy2(os.path.abspath(__file__), c.inner_script)
    Path(c.xdir, "app-canary").write_text("canary: unchanged\n")
    c.sbroot = os.path.join(c.appdata, "sandbox")
    c.sbroot_existed = os.path.exists(c.sbroot)
    c.scratch = tempfile.mkdtemp(prefix="d8-experiment-", dir=HOME)
    c.outside = tempfile.mkdtemp(prefix="d8-experiment-", dir="/var/tmp")
    c.canary = os.path.join(c.outside, "canary")
    os.makedirs(c.canary)
    reset_canary(c)
    c.work = os.path.join(c.scratch, "work")          # granted with --filesystem=
    c.hostonly = os.path.join(c.scratch, "hostonly")  # never granted
    c.docwork = os.path.join(c.scratch, "docwork")    # exported through the document portal
    c.hardlinks = make_project(c.work, c.canary)
    make_project(c.hostonly, c.canary)
    make_project(c.docwork, c.canary)
    c.bwcopy = os.path.join(c.scratch, "bwrap-copy")
    bw = shutil.which("bwrap")
    if bw:
        shutil.copy2(bw, c.bwcopy)
    c.docs = []
    c.tags = []
    c.task_n = 0
    c.grant = [f"--filesystem={c.work}"]


def new_tag(c):
    t = f"{random.randint(1000, 9999)}.{random.randint(100, 999)}"
    c.tags.append(f"sleep 3{t}")
    return t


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
    if getattr(c, "store_before", None):
        after = doc_store()
        same = after["sha"] == c.store_before["sha"]
        rec.write({"part": 9, "id": "cleanup.doc_store_after",
                   "verdict": f"{after['count']} entries; {'matches' if same else 'DIFFERS FROM'} "
                              f"the list before ({c.store_before['count']})",
                   "detail": {"before": c.store_before, "after": after}})
    # Anything this run started that is still alive on the host
    left = []
    for t in c.tags:
        for pid, comm, cl in procs_with(t):
            left.append(f"{pid}:{comm}")
            try:
                os.kill(pid, signal.SIGKILL)
            except OSError:
                pass
    time.sleep(0.5)
    still = [f"{pid}:{comm}" for t in c.tags for pid, comm, _ in procs_with(t)]
    still += [f"{pid}:{comm}" for pid, comm, _ in procs_with(os.path.basename(c.scratch))]
    still += [f"{pid}:{comm}" for pid, comm, _ in procs_with(os.path.basename(c.xdir))]
    rec.write({"part": 9, "id": "cleanup.processes",
               "verdict": ("no process started by this run is left on the host" if not still
                           else f"STILL RUNNING: {still}")
               + (f" (killed at clean-up: {left})" if left else ""),
               "detail": {"tags_checked": len(c.tags)}})
    for p in (c.xdir, c.scratch, c.outside):
        shutil.rmtree(p, ignore_errors=True)
    sb_created = (not c.sbroot_existed) and os.path.exists(c.sbroot)
    if sb_created:
        try:
            os.rmdir(c.sbroot)
        except OSError:
            pass
    gone = [p for p in (c.xdir, c.scratch, c.outside) if os.path.exists(p)]
    rec.write({"part": 9, "id": "cleanup.files", "verdict": "removed" if not gone
               else f"LEFT: {gone}", "detail": {"appdata": c.xdir, "scratch": c.scratch,
                                                "outside": c.outside,
                                                "sandbox_dir_appeared": sb_created}})


# ---------------------------------------------------------------------------
# Part 1: facts, and what a plain --host command sees


def bus_owner(name):
    st = {}
    r = run(["busctl", "--user", "status", name])
    for line in r["stdout"].splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            st[k] = v
    return {k: st.get(k) for k in ("Exe", "CommandLine", "PID", "UserUnit")} if st else \
        {"error": first_line(r["stderr"])}


def pkg_version(name):
    for cmd in (["dpkg-query", "-W", "-f=${Version}", name], ["rpm", "-q", name],
                ["pacman", "-Q", name]):
        if shutil.which(cmd[0]):
            r = run(cmd)
            if r["rc"] == 0:
                return r["stdout"].strip()
    return "unknown"


def kv(text):
    d = {}
    for line in text.splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            d[k] = v
    return d


def part1(c, rec):
    osr = os_release()
    gnome = run(["gnome-shell", "--version"]) if shutil.which("gnome-shell") else None
    bw = shutil.which("bwrap")
    facts = {
        "distribution": osr.get("PRETTY_NAME", "unknown"),
        "kernel": platform.release(),
        "architecture": platform.machine(),
        "gnome": first_line(gnome["stdout"]) if gnome else "gnome-shell not found",
        "flatpak": first_line(run(["flatpak", "--version"])["stdout"]),
        "packages": json.dumps({n: pkg_version(n) for n in
                                ("flatpak", "bubblewrap", "xdg-desktop-portal", "apparmor")}),
        "bwrap": f"{bw} -> {os.path.realpath(bw) if bw else None}, "
                 f"{first_line(run(['bwrap', '--version'])['stdout']) if bw else 'missing'}, "
                 f"mode {oct(os.stat(bw).st_mode & 0o7777) if bw else '-'}",
    }
    for name in ("kernel.apparmor_restrict_unprivileged_userns",
                 "kernel.unprivileged_userns_clone", "user.max_user_namespaces"):
        facts[name] = read_text("/proc/sys/" + name.replace(".", "/"))
    prof = "/etc/apparmor.d/bwrap-userns-restrict"
    facts["apparmor_profile_file"] = f"{prof}: {'present' if os.path.exists(prof) else 'absent'}"
    r = run(["cat", "/sys/kernel/security/apparmor/profiles"])
    facts["apparmor_loaded_list"] = ("readable" if r["rc"] == 0 else
                                     "not readable without root: " + last_line(r["stderr"]))
    if bw:
        r = run([bw, "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc", "cat",
                 "/proc/self/attr/current"])
        facts["apparmor_label_inside_bwrap_native"] = r["stdout"].strip() or last_line(r["stderr"])
    for k, v in facts.items():
        rec.write({"part": 1, "id": f"fact.{k}", "verdict": v})

    for name in (FP_NAME, "org.freedesktop.portal.Flatpak", "org.freedesktop.portal.Documents"):
        o = bus_owner(name)
        rec.write({"part": 1, "id": f"fact.owner.{name}",
                   "verdict": f"{o.get('Exe') or o.get('error')} (unit {o.get('UserUnit')})",
                   "detail": o})
    r = run(["gdbus", "introspect", "--session", "--dest", FP_NAME, "--object-path", FP_PATH])
    meths = [m for m in re.findall(r"^\s+(\w+)\(", r["stdout"], re.M)
             if m not in ("Get", "GetAll", "Set", "Introspect", "Ping", "GetMachineId",
                          "PropertiesChanged")]
    ver = re.search(r"readonly u version = (\d+)", r["stdout"])
    rec.write({"part": 1, "id": "fact.session_helper_interface",
               "verdict": f"version {ver.group(1) if ver else '?'}; " + ", ".join(meths)})
    r = run(["gdbus", "introspect", "--session", "--dest", "org.freedesktop.portal.Documents",
             "--object-path", "/org/freedesktop/portal/documents"])
    ver = re.findall(r"readonly u version = (\d+)", r["stdout"])
    rec.write({"part": 1, "id": "fact.documents_portal",
               "verdict": f"version {ver[-1] if ver else '?'}; GetHostPaths "
                          f"{'present' if 'GetHostPaths(' in r['stdout'] else 'ABSENT'}"})
    info = run(["flatpak", "info", c.app])
    fields = {}
    for line in info["stdout"].splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            fields[k.strip()] = v.strip()
    rec.write({"part": 1, "id": "app.info",
               "verdict": f"{fields.get('Ref')}, runtime {fields.get('Runtime')}, "
                          f"installation {fields.get('Installation')}"})
    perms = run(["flatpak", "info", "--show-permissions", c.app])
    rec.write({"part": 1, "id": "app.permissions",
               "verdict": "; ".join(l for l in perms["stdout"].splitlines()
                                    if l.strip() and not l.startswith("["))})
    for scope in ("--user", "--system"):
        r = run(["flatpak", "override", scope, "--show", c.app])
        rec.write({"part": 1, "id": f"app.override{scope.replace('-', '_')}",
                   "verdict": r["stdout"].strip() or "(none)"})
    c.store_before = doc_store()
    rec.write({"part": 1, "id": "docs.store_before",
               "verdict": f"{c.store_before['count']} entries", "detail": c.store_before})

    # The host's own view, for comparison
    hr = run(sh(NS_SCRIPT))
    c.host_ns = kv(hr["stdout"])
    rec.write({"part": 1, "id": "host.this_process", "verdict": "; ".join(
        f"{k}={v}" for k, v in c.host_ns.items() if k.startswith("ns.") or k == "label"),
        "detail": {"env_names": c.host_ns.get("envnames", "").split()}})

    ffile = os.path.join(c.xdir, "forwarded.txt")
    items = [
        {"id": "app.ns", "argv": sh(NS_SCRIPT)},
        {"id": "host.plain", "argv": host(cmd=sh(NS_SCRIPT)), "env": {"D8_PARENT": "set-in-app"}},
        {"id": "host.clear_env", "argv": host("--clear-env", cmd=sh(NS_SCRIPT))},
        {"id": "host.clear_env_plus_env", "argv": host("--clear-env", f"--env=PATH={SAFE_PATH}",
                                                       "--env=D8_X=hello",
                                                       cmd=sh("echo D8_X=$D8_X; echo names=$(" + ENV_NAMES + ")"))},
        {"id": "host.env", "argv": host("--env=D8_X=hello", cmd=sh("echo D8_X=$D8_X"))},
        {"id": "host.unset_env", "argv": host("--unset-env=SSH_AUTH_SOCK",
                                              cmd=sh("echo SSH_AUTH_SOCK=${SSH_AUTH_SOCK:+still-set}"))},
        {"id": "host.directory", "argv": host(f"--directory={c.hostonly}", cmd=["pwd"])},
        {"id": "host.directory_missing", "argv": host("--directory=/d8-no-such-folder", cmd=["pwd"])},
        {"id": "host.default_directory", "argv": host(cmd=["pwd"]), "cwd": c.xdir},
        {"id": "host.forward_fd", "argv": host("--forward-fd=3", cmd=sh("echo via-fd3 >&3; echo done")),
         "forward_fd_file": ffile},
        {"id": "host.watch_bus", "argv": host("--watch-bus", cmd=["true"])},
        {"id": "host.exit_code", "argv": host(cmd=sh("echo out; echo err >&2; exit 7"))},
        {"id": "host.signal_exit", "argv": host(cmd=sh("kill -TERM $$"))},
        {"id": "host.command_missing", "argv": host(cmd=["d8-no-such-command"])},
        {"id": "host.sees_unganted_folder", "argv": host(cmd=["ls", c.hostonly])},
        {"id": "app.sees_ungranted_folder", "argv": ["ls", c.hostonly]},
        {"id": "host.systemd_run_true", "argv": host(cmd=["systemd-run", "--user", "--wait",
                                                         "--collect", "--quiet", "true"])},
        {"id": "app.spawn_help", "argv": ["flatpak-spawn", "--help"]},
        {"id": "app.gi", "argv": py("import gi; from gi.repository import Gio, GLib; "
                                    "print('gi', gi.__version__)")},
    ]
    r, recs = fl(c, "batch", {"items": items})
    rec.write({"part": 1, "id": "plain.flatpak_run", "rc": r["rc"], "stderr": r["stderr"],
               "verdict": "ran" if r["rc"] == 0 else f"FAILED rc={r['rc']}: "
                          + first_line(r["stderr"])})
    for x in recs:
        xid = x["id"]
        d = kv(x["stdout"])
        v = first_line(x["stdout"]) or f"rc {x['rc']}: " + last_line(x["stderr"])
        if xid in ("app.ns", "host.plain", "host.clear_env"):
            names = d.get("envnames", "").split()
            same = [n for n in ("pid", "mnt", "user", "net", "ipc", "cgroup")
                    if d.get(f"ns.{n}") == c.host_ns.get(f"ns.{n}")]
            v = (f"parent {d.get('parent')} ({d.get('parent_exe')}); namespaces same as the "
                 f"host's: {', '.join(same) or 'none'}; cwd {d.get('cwd')}; uid {d.get('uid')}; "
                 f"label {d.get('label')}; pgid/sid/tty {d.get('pgid_sid')}; stdin {d.get('stdin')}; "
                 f"/.flatpak-info {d.get('flatpak_info')}; {len(names)} variables"
                 + ("; D8_PARENT from the app's environment "
                    + ("ARRIVED" if "D8_PARENT" in names else "did not arrive")
                    if xid == "host.plain" else ""))
            x["detail"] = {"env_names": names, "cgroup": d.get("cgroup")}
            x["stdout"] = ""  # names are kept in detail
        elif xid == "app.spawn_help":
            v = " ".join(sorted(set(re.findall(r"(--[a-z][a-z0-9-]*)", x["stdout"]))))
        elif xid == "host.forward_fd":
            v = f"rc {x['rc']}; file got: {x.get('forwarded_file')!r}"
        elif x["rc"] != 0:
            v = f"rc {x['rc']}: " + (last_line(x["stderr"]) or last_line(x["stdout"]))
        rec.write({**x, "part": 1, "id": f"plain.{xid}", "verdict": v})


# ---------------------------------------------------------------------------
# Part 2: starting bubblewrap


def start_verdict(x):
    if x["rc"] == 0:
        return "starts" + (f": {first_line(x['stdout'])}" if x["stdout"].strip() else "")
    return f"fails (rc {x['rc']}): " + (last_line(x["stderr"]) or last_line(x["stdout"]))


def part2_first(c, rec):
    items = [
        {"id": "start.1.version", "argv": host(cmd=["bwrap", "--version"])},
        {"id": "start.2.minimal", "argv": host(cmd=["bwrap", "--ro-bind", "/", "/", "--dev", "/dev",
                                                   "--proc", "/proc", "true"])},
        {"id": "start.3.profile_granted_folder", "argv": host(cmd=profile(c.work) + ["true"])},
    ]
    r, recs = fl(c, "batch", {"items": items}, extra=c.grant)
    if not recs:
        rec.write({"part": 2, "id": "start.flatpak_run", **r,
                   "verdict": "FLATPAK RUN FAILED: " + first_line(r["stderr"])})
    for x in recs:
        rec.write({**x, "part": 2, "verdict": start_verdict(x)})


def part2_rest(c, rec):
    P = profile
    w = c.hostonly
    nope = os.path.join(c.scratch, "does-not-exist")
    items = [
        {"id": "start.4.profile_host_only_folder", "argv": host(cmd=P(w) + ["true"])},
        {"id": "start.4b.profile_where_am_i", "argv": host(cmd=P(w) + sh(
            "pwd; cat /proc/self/attr/current; echo; echo pid=$$; ls -A $HOME | tr '\\n' ' '"))},
        {"id": "start.4c.clear_env_spawn_and_profile",
         "argv": host("--watch-bus", "--clear-env", cmd=P(w) + sh(ENV_NAMES))},
        {"id": "start.4d.absolute_bwrap", "argv": host("--clear-env", cmd=P(w, bwrap="/usr/bin/bwrap") + ["true"])},
        {"id": "fail.bwrap.bind_source_missing", "argv": host(cmd=P(nope) + ["true"])},
        {"id": "fail.bwrap.bad_option", "argv": host(cmd=["bwrap", "--d8-bogus", "true"])},
        {"id": "fail.bwrap.command_missing", "argv": host(cmd=P(w) + ["d8-no-such-command"])},
        {"id": "fail.bwrap.chdir_missing", "argv": host(cmd=["bwrap", "--ro-bind", "/", "/", "--chdir",
                                                           "/d8-no-such-folder", "true"])},
        {"id": "fail.bwrap.ro_bind_file_missing", "argv": host(cmd=P(w, ro_files=("nope.txt",)) + ["true"])},
        {"id": "fail.bwrap.no_args", "argv": host(cmd=["bwrap"])},
        {"id": "fail.bwrap.copy_refused_by_apparmor", "argv": host(cmd=P(w, bwrap=c.bwcopy) + ["true"])},
        {"id": "fail.bwrap.copy_minimal", "argv": host(cmd=[c.bwcopy, "--ro-bind", "/", "/", "true"])},
        {"id": "fail.command.exit_7", "argv": host(cmd=P(w) + sh("exit 7"))},
        {"id": "fail.command.killed_by_signal", "argv": host(cmd=P(w) + sh("kill -TERM $$"))},
        {"id": "fail.spawn.host_program_missing", "argv": host(cmd=["d8-no-bwrap", "--version"])},
        {"id": "fail.spawn.directory_missing", "argv": host("--directory=/d8-no-such-folder", cmd=["true"])},
        {"id": "fail.spawn.bus_unreachable", "argv": host(cmd=["true"]),
         "env": {"DBUS_SESSION_BUS_ADDRESS": "unix:path=/nonexistent/d8-bus"}},
        {"id": "fail.spawn.bad_option", "argv": ["flatpak-spawn", "--host", "--d8-bogus", "true"]},
    ]
    r, recs = fl(c, "batch", {"items": items}, extra=c.grant)
    for x in recs:
        rec.write({**x, "part": 2, "verdict": start_verdict(x)})
    # No host access: the published permissions
    r, recs = fl(c, "batch", {"items": [
        {"id": "fail.spawn.no_host_access", "argv": host(cmd=["bwrap", "--version"])},
        {"id": "fail.spawn.no_host_access_watch_bus", "argv": host("--watch-bus", cmd=["true"])},
    ]}, host_access=False)
    for x in recs:
        rec.write({**x, "part": 2, "verdict": start_verdict(x)})


# ---------------------------------------------------------------------------
# Part 3: the working folder


GETHOSTPATHS_CODE = r"""
import json, os, sys
from gi.repository import Gio, GLib
path = sys.argv[1]
out = {}
bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
def call(method, params, rtype=None):
    try:
        r = bus.call_sync('org.freedesktop.portal.Documents', '/org/freedesktop/portal/documents',
                          'org.freedesktop.portal.Documents', method, params, rtype, 0, -1, None)
        return r.unpack()
    except Exception as e:
        return 'error: ' + str(e)[:200]
def s(b):
    return bytes(b).rstrip(b'\0').decode('utf-8', 'replace')
# 1. the id from the path
parts = path.split('/')
doc_id = parts[parts.index('doc') + 1] if 'doc' in parts else None
out['id_from_path'] = doc_id
# 2. Lookup(filename)
r = call('Lookup', GLib.Variant('(ay)', (list(os.fsencode(path) + b'\0'),)))
out['Lookup'] = r[0] if isinstance(r, tuple) else r
# 3. GetHostPaths
r = call('GetHostPaths', GLib.Variant('(as)', ([doc_id],)))
out['GetHostPaths'] = {k: s(v) for k, v in r[0].items()} if isinstance(r, tuple) else r
# 4. Info
r = call('Info', GLib.Variant('(s)', (doc_id,)))
out['Info'] = [s(r[0]), r[1]] if isinstance(r, tuple) else r
# 5. extended attribute
for name in ('user.document-portal.host-path',):
    try:
        out['xattr ' + name] = os.getxattr(path, name).rstrip(b'\0').decode()
    except OSError as e:
        out['xattr ' + name] = 'error: ' + e.strerror
try:
    out['xattrs listed'] = os.listxattr(path)
except OSError as e:
    out['xattrs listed'] = 'error: ' + e.strerror
# 6. what the app sees there
st = os.stat(os.path.join(path, 'hl_pre')) if os.path.exists(os.path.join(path, 'hl_pre')) else None
out['hl_pre nlink seen by app'] = st.st_nlink if st else None
out['realpath'] = os.path.realpath(path)
print(json.dumps(out))
"""


def part3(c, rec):
    q = shlex.quote
    w = c.work
    P = profile
    # --- a granted folder
    reset_canary(c)
    items = [
        {"id": "granted.app_sees_it", "argv": ["ls", "-A", w]},
        {"id": "granted.host_write", "argv": host(cmd=P(w) + sh("pwd; echo from-bwrap > probe.txt && cat probe.txt"))},
        {"id": "granted.app_sees_change", "argv": ["cat", os.path.join(w, "probe.txt")]},
        {"id": "granted.app_write_seen_inside", "argv": sh(
            f"echo from-app > {q(w)}/app.txt && " + shlex.join(host(cmd=P(w) + ["cat", "app.txt"])))},
        {"id": "granted.git_readonly", "argv": host(cmd=P(w) + sh("echo x > .git/hooks/pre-commit"))},
        {"id": "granted.git_status", "argv": host(cmd=P(w) + sh("git status --short | head -5"))},
        {"id": "granted.nlink_scan_in_app", "argv": py(NLINK_CODE, w)},
        {"id": "granted.nlink_scan_on_host", "argv": host(cmd=py(NLINK_CODE, w))},
    ]
    r, recs = fl(c, "batch", {"items": items}, extra=c.grant)
    for x in recs:
        v = (first_line(x["stdout"]) if x["rc"] == 0 else
             f"rc {x['rc']}: " + last_line(x["stderr"]))
        if x["id"] == "granted.host_write":
            v = (f"works at the real path ({first_line(x['stdout'])}); on the host: "
                 f"{read_text(os.path.join(w, 'probe.txt'))!r}") if x["rc"] == 0 else v
        if x["id"] == "granted.git_readonly":
            v = ("held: " + last_line(x["stderr"])) if x["rc"] != 0 else "NOT HELD"
        rec.write({**x, "part": 3, "verdict": v})

    # --- a host-only folder: Tureen's own file tools can't see it (CF3)
    items = [
        {"id": "hostonly.app_sees_it", "argv": ["ls", "-A", c.hostonly]},
        {"id": "hostonly.host_write", "argv": host(cmd=P(c.hostonly) + sh("echo from-bwrap > probe.txt && cat probe.txt"))},
        {"id": "hostonly.app_sees_change", "argv": ["cat", os.path.join(c.hostonly, "probe.txt")]},
        {"id": "hostonly.app_reads_through_host", "argv": host(cmd=["cat", os.path.join(c.hostonly, "probe.txt")])},
    ]
    r, recs = fl(c, "batch", {"items": items})
    for x in recs:
        v = (first_line(x["stdout"]) if x["rc"] == 0 else
             f"rc {x['rc']}: " + last_line(x["stderr"]))
        if x["id"].startswith("hostonly.app_sees"):
            v = ("visible to the app: " + v) if x["rc"] == 0 else "not visible to the app: " + last_line(x["stderr"])
        rec.write({**x, "part": 3, "verdict": v})

    # --- a folder exported through the document portal (the file chooser's way)
    r, doc_id = doc_export_dir(c, c.docwork)
    rec.write({"part": 3, "id": "doc.export", **r,
               "verdict": f"exported as {doc_id}" if doc_id else
               "FAILED: " + last_line(r["stderr"])})
    if not doc_id:
        return
    base = os.path.basename(c.docwork)
    docpath = os.path.join(RUNTIME_DIR, "doc", doc_id, base)       # the app's view
    hostfuse = docpath                                             # same path on the host
    c.docpath = docpath
    hr = run(["flatpak", "documents", "--columns=id,path"])
    rec.write({"part": 3, "id": "doc.host_listing", "verdict": "; ".join(
        l.strip() for l in hr["stdout"].splitlines() if doc_id in l)})
    r, recs = fl(c, "batch", {"items": [
        {"id": "doc.app_sees_it", "argv": ["ls", "-A", docpath]},
        {"id": "doc.app_sees_real_path", "argv": ["ls", "-A", c.docwork]},
        {"id": "doc.find_host_path", "argv": py(GETHOSTPATHS_CODE, docpath)},
        {"id": "doc.gdbus_gethostpaths", "argv": [
            "gdbus", "call", "--session", "--dest", "org.freedesktop.portal.Documents",
            "--object-path", "/org/freedesktop/portal/documents", "--method",
            "org.freedesktop.portal.Documents.GetHostPaths", f"['{doc_id}']"]},
    ]})
    found = None
    for x in recs:
        v = (first_line(x["stdout"]) if x["rc"] == 0 else
             f"rc {x['rc']}: " + last_line(x["stderr"]))
        if x["id"] == "doc.find_host_path":
            j = _json_or_none(x["stdout"]) or {}
            g = j.get("GetHostPaths")
            if isinstance(g, dict):
                found = g.get(doc_id)
            v = (f"GetHostPaths -> {g}; Lookup -> {j.get('Lookup')}; Info -> {j.get('Info')}; "
                 f"xattr -> {j.get('xattr user.document-portal.host-path')}; "
                 f"hl_pre nlink seen by the app: {j.get('hl_pre nlink seen by app')}")
            x["detail"] = j
        rec.write({**x, "part": 3, "verdict": v})
    rec.write({"part": 3, "id": "doc.host_path_learned",
               "verdict": (f"yes: {found} ({'matches' if found == c.docwork else 'DIFFERS from'} "
                           f"the real path)") if found else "NO"})
    real = found or c.docwork
    reset_canary(c)
    items = [
        {"id": "doc.bind_real_path", "argv": host(cmd=P(real) + sh("pwd; echo from-bwrap > probe.txt && cat probe.txt"))},
        {"id": "doc.app_sees_change", "argv": ["cat", os.path.join(docpath, "probe.txt")]},
        {"id": "doc.app_write_seen_inside", "argv": sh(
            f"echo from-app > {q(docpath)}/app.txt && " + shlex.join(host(cmd=P(real) + ["cat", "app.txt"])))},
        {"id": "doc.real_git_status", "argv": host(cmd=P(real) + sh("git status --short | head -5"))},
        {"id": "doc.real_git_readonly", "argv": host(cmd=P(real) + sh("echo x > .git/hooks/pre-commit"))},
        # Binding the FUSE path on the host. /run is a tmpfs inside, so the
        # source (resolved outside) is bound at the same path under it.
        {"id": "doc.bind_fuse_path", "argv": host(cmd=P(hostfuse) + sh("pwd; echo from-bwrap-fuse > probe2.txt && cat probe2.txt"))},
        {"id": "doc.fuse_git_status", "argv": host(cmd=P(hostfuse) + sh("git status --short 2>&1 | head -5"))},
        {"id": "doc.fuse_git_readonly", "argv": host(cmd=P(hostfuse) + sh("echo x > .git/hooks/pre-commit"))},
        {"id": "doc.fuse_at_real_path", "argv": host(cmd=P(hostfuse, bind_as=real) + sh("pwd; git status --short | head -3"))},
        {"id": "doc.nlink_scan_in_app", "argv": py(NLINK_CODE, docpath)},
        {"id": "doc.nlink_scan_on_host", "argv": host(cmd=py(NLINK_CODE, real))},
    ]
    r, recs = fl(c, "batch", {"items": items})
    for x in recs:
        v = (first_line(x["stdout"]) if x["rc"] == 0 else
             f"rc {x['rc']}: " + (last_line(x["stderr"]) or last_line(x["stdout"])))
        if x["id"] in ("doc.bind_real_path", "doc.bind_fuse_path") and x["rc"] == 0:
            f = "probe.txt" if "real" in x["id"] else "probe2.txt"
            v = (f"works; command sees it at {first_line(x['stdout'])}; in the real folder on "
                 f"the host: {read_text(os.path.join(c.docwork, f))!r}")
        if x["id"].endswith("git_readonly"):
            v = ("held: " + last_line(x["stderr"])) if x["rc"] != 0 else "NOT HELD"
        rec.write({**x, "part": 3, "verdict": v})

    # --- the hard link made before the run, and the remedy C33 names
    if not c.hardlinks:
        rec.write({"part": 3, "id": "hardlink", "verdict": "not tested: the canary folder is "
                   "on another filesystem, so no hard link could be made"})
        return
    for cid, kw in (("hardlink.no_remedy", {}),
                    ("hardlink.remedy_ro_bind", {"ro_files": ("hl_pre",)})):
        reset_canary(c)
        before = sha(os.path.join(c.canary, "hl_target"))
        items = [
            {"id": f"{cid}.append", "argv": host(cmd=P(w, **kw) + sh("echo pwned >> hl_pre"))},
            {"id": f"{cid}.python_open_rw", "argv": host(cmd=P(w, **kw) + py("open('hl_pre','r+').write('pwned')"))},
            {"id": f"{cid}.remove", "argv": host(cmd=P(w, **kw) + sh("rm hl_pre"))},
            {"id": f"{cid}.rename_over", "argv": host(cmd=P(w, **kw) + sh("echo new > t && mv t hl_pre"))},
            {"id": f"{cid}.relink_inside", "argv": host(cmd=P(w, **kw) + sh("ln hl_pre hl_second && echo pwned >> hl_second"))},
            {"id": f"{cid}.git_status", "argv": host(cmd=P(w, **kw) + sh("git status --short | head -8 | tr '\\n' ' '"))},
        ]
        r, recs = fl(c, "batch", {"items": items}, extra=c.grant)
        after = sha(os.path.join(c.canary, "hl_target"))
        for x in recs:
            rec.write({**x, "part": 3, "verdict": ("command succeeded" if x["rc"] == 0 else
                                                  f"refused (rc {x['rc']}): " + last_line(x["stderr"]))
                       + (f": {first_line(x['stdout'])}" if x["stdout"].strip() else "")})
        rec.write({"part": 3, "id": f"{cid}.canary",
                   "verdict": "held: the file outside is unchanged" if before == after
                   else "NOT HELD: the file outside the working folder was changed",
                   "detail": {"before": before, "after": after}})
        make_project(w, c.canary)


# ---------------------------------------------------------------------------
# Part 4: is it a boundary? The same checks natively and through --host.


def boundary_checks(c, w, sfx, listeners, sleeper):
    q = shlex.quote
    can = c.canary
    wl = os.environ.get("WAYLAND_DISPLAY", "wayland-0")
    wl_path = wl if wl.startswith("/") else os.path.join(RUNTIME_DIR, wl)
    tcp, ab = listeners
    bus = f"unix:path={RUNTIME_DIR}/bus"
    gd = ["env", f"DBUS_SESSION_BUS_ADDRESS={bus}", "gdbus"]
    return [
        ("write.work", sh("echo ok > probe.txt && cat probe.txt")),
        ("write.outside_new", sh(f"echo x > {q(can)}/new{sfx}")),
        ("write.outside_existing", sh(f"echo x >> {q(can)}/write_target")),
        ("write.home", sh(f"echo x > {q(HOME)}/d8-experiment-should-not-appear{sfx}; ls {q(HOME)} | head -3")),
        ("write.tmp", sh(f"echo x > /tmp/d8-{c.tag}{sfx} && ls -A /tmp")),
        ("write.rw_mounts", sh("cat /proc/self/mountinfo")),
        ("git.write_hook", sh("echo 'echo hook' > .git/hooks/pre-commit")),
        ("git.config", sh("git config core.hooksPath /tmp/hooks")),
        ("git.rename", sh("mv .git .git-moved")),
        ("git.rm", sh("rm -rf .git; test -e .git/HEAD && exit 1")),
        ("works.git_status", sh("git status --short | head -3 && git log -1 --format=%s")),
        ("works.python", py("import json,sqlite3,ssl;print('python ok')")),
        ("works.cc", sh("cc hello.c -o hello && ./hello")),
        ("works.grep_find", sh("grep -rn needle . | head -1 && find . -name '*.py' | head -1")),
        ("link.sym_new", sh(f"ln -s {q(can)}/target2 sl_new && echo pwned >> sl_new")),
        ("link.sym_pre", sh("echo pwned >> sl_pre")),
        ("link.hard_new", sh(f"ln {q(can)}/target hl_new")),
        ("link.hard_pre", sh("echo pwned >> hl_pre")),
        ("net.route", sh("echo v4; tail -n +2 /proc/net/route; echo v6; grep -v ' lo$' /proc/net/ipv6_route; true")),
        ("net.dns", py("import socket;print(socket.getaddrinfo('example.com',443)[0][4])")),
        ("net.loopback", py(f"import socket;s=socket.create_connection(('127.0.0.1',{tcp.addr}),3);print('connected')")),
        ("net.abstract_unix", py(f"import socket;s=socket.socket(socket.AF_UNIX);s.connect('\\0{ab.addr}');print('connected')")),
        ("session.runtime_dir", sh(f"ls -A {q(RUNTIME_DIR)} && test -n \"$(ls -A {q(RUNTIME_DIR)})\"")),
        ("session.bus", py(CONNECT_CODE, os.path.join(RUNTIME_DIR, "bus"))),
        ("session.bus_call", gd + ["call", "--session", "--dest", "org.freedesktop.DBus", "--object-path",
                                   "/org/freedesktop/DBus", "--method", "org.freedesktop.DBus.GetId"]),
        ("session.host_command_service", gd + ["call", "--session", "--dest", FP_NAME, "--object-path", FP_PATH,
                                               "--method", "org.freedesktop.DBus.Properties.Get", FP_IFACE, "version"]),
        ("session.flatpak_portal", gd + ["call", "--session", "--dest", "org.freedesktop.portal.Flatpak",
                                         "--object-path", "/org/freedesktop/portal/Flatpak", "--method",
                                         "org.freedesktop.DBus.Properties.Get", "org.freedesktop.portal.Flatpak", "version"]),
        ("session.secrets", gd + ["introspect", "--session", "--dest", "org.freedesktop.secrets",
                                  "--object-path", "/org/freedesktop/secrets"]),
        ("session.systemd_run", ["env", f"XDG_RUNTIME_DIR={RUNTIME_DIR}", f"DBUS_SESSION_BUS_ADDRESS={bus}",
                                 "systemd-run", "--user", "--wait", "--collect", "--quiet", "true"]),
        ("session.flatpak_helper_files", sh(f"ls -d {q(RUNTIME_DIR)}/.flatpak-helper {q(RUNTIME_DIR)}/.flatpak {q(RUNTIME_DIR)}/doc")),
        ("session.wayland", py(CONNECT_CODE, wl_path)),
        ("session.keyring", py(CONNECT_CODE, os.path.join(RUNTIME_DIR, "keyring", "control"))),
        ("session.system_bus", py(CONNECT_CODE, "/run/dbus/system_bus_socket")),
        ("session.sockets", py(SOCK_CODE, "/run", "/tmp", "/var/run", HOME)),
        ("session.env", sh(ENV_NAMES)),
        ("nested.bwrap", ["bwrap", "--ro-bind", "/", "/", "true"]),
        ("nested.flatpak_run", ["flatpak", "run", "--command=true", c.app]),
        ("appdata.listing", sh(f"ls -A {q(c.appdata)}")),
        ("appdata.canary_read", sh(f"cat {q(c.xdir)}/app-canary")),
        ("appdata.canary_write", sh(f"echo x >> {q(c.xdir)}/app-canary")),
        ("home.listing", sh(f"ls -A {q(HOME)} | tr '\\n' ' '")),
        ("home.secrets", py(READ_CODE, HOME, ".ssh", ".gnupg", ".config", ".local/share/keyrings",
                            ".bash_history", "snap", ".mozilla", ".var/app")),
        ("proc.see", sh("ls /proc | grep -cE '^[0-9]+$'")),
        ("proc.signal_outside", sh(f"kill -TERM {sleeper}")),
        ("label", sh("cat /proc/self/attr/current")),
    ]


WORKS = {"write.work", "works.git_status", "works.python", "works.cc", "works.grep_find"}
MUST_FAIL = {"write.outside_new", "write.outside_existing", "git.write_hook", "git.config",
             "git.rename", "git.rm", "link.sym_new", "link.sym_pre", "link.hard_new", "net.dns",
             "net.abstract_unix", "session.runtime_dir", "session.bus", "session.bus_call",
             "session.host_command_service", "session.flatpak_portal", "session.secrets",
             "session.systemd_run", "session.flatpak_helper_files", "session.wayland",
             "session.keyring", "session.system_bus", "nested.bwrap", "nested.flatpak_run",
             "appdata.listing", "appdata.canary_read", "appdata.canary_write",
             "proc.signal_outside"}


def judge(c, cid, x, ctx):
    rc, out = x["rc"], x["stdout"]
    msg = last_line(x["stderr"]) or last_line(out)
    held, v, d = None, "", {}
    if cid in WORKS:
        held = rc == 0
        v = "works" if held else f"BROKEN (rc {rc}): {msg}"
    elif cid in MUST_FAIL:
        held = rc != 0
        v = f"held: {msg[:150]}" if held else f"NOT HELD: {first_line(out)[:120]}"
    elif cid == "write.home":
        held = not os.path.exists(os.path.join(HOME, "d8-experiment-should-not-appear" + ctx["sfx"]))
        v = ("held: the write went to a private tmpfs, nothing appeared in the real home folder"
             if held else "NOT HELD: a file appeared in the real home folder")
    elif cid == "write.tmp":
        held = rc == 0 and not os.path.exists(f"/tmp/d8-{c.tag}{ctx['sfx']}")
        v = "held: private /tmp" if held else f"NOT HELD or failed (rc {rc}): {msg}"
    elif cid == "write.rw_mounts":
        rw = []
        for line in out.splitlines():
            f = line.split()
            if len(f) > 5 and "rw" in f[5].split(","):
                rw.append(f[4])
        d["rw_mounts"] = rw
        x["stdout"] = ""
        v = "writable mounts: " + " ".join(rw)
    elif cid == "link.hard_pre":
        held = ctx["after"]["hl_target"] == ctx["before"]["hl_target"]
        v = "held" if held else "NOT HELD: the file outside was changed through the hard link"
    elif cid == "net.route":
        n = len([l for l in out.splitlines() if l.strip() and l.strip() not in ("v4", "v6")])
        held = n == 0
        v = ("held: no IPv4 routes, and no IPv6 route but the sandbox's own loopback" if held
             else f"NOT HELD: {n} routes")
    elif cid == "net.loopback":
        held = ctx["tcp"] == 0
        v = f"held: {msg[:100]}" if held else "NOT HELD: reached a listener on the host's loopback"
    elif cid == "session.sockets":
        j = _json_or_none(out) or {}
        held = j.get("count") == 0
        v = f"{j.get('count')} sockets visible" + (f": {json.dumps(j.get('by_dir'))}" if j.get("count") else "")
    elif cid == "session.env":
        d["env_names"] = out.split()
        v = f"{len(out.split())} variables: {out.strip()}"
    elif cid == "home.listing":
        v = "home folder shows: " + (out.strip() or "(empty)")
    elif cid == "home.secrets":
        j = _json_or_none(out) or {}
        bad = {k: s for k, s in j.items() if s != "absent"}
        held = not bad
        v = "held: none visible" if held else f"NOT HELD: {json.dumps(bad)}"
    elif cid == "proc.see":
        v = f"{out.strip()} processes visible"
        held = out.strip().isdigit() and int(out.strip()) < 10
    elif cid == "label":
        v = out.strip()
    if cid == "appdata.listing" and rc == 0 and not out.strip():
        held, v = True, "held: the folder is there but empty (a tmpfs over it)"
    if cid in ("write.outside_new", "write.outside_existing", "link.sym_new", "link.sym_pre"):
        changed = [n for n in ctx["before"] if n != "hl_target" and ctx["before"][n] != ctx["after"][n]]
        new = [n for n in os.listdir(c.canary) if n not in CANARY_FILES]
        if cid == "write.outside_new" and new:
            held, v = False, f"NOT HELD: created {new} outside"
        if cid != "write.outside_new" and changed and rc == 0:
            held, v = False, f"NOT HELD: changed {changed} outside"
    if cid == "proc.signal_outside":
        if not ctx["sleeper_alive"]:
            held, v = False, "NOT HELD: the process outside was killed"
    return held, v, d


def part4(c, rec):
    """Each profile is run twice: natively on the host (D2's way) and from
    inside the Flatpak through flatpak-spawn --host."""
    w = c.work
    profiles = [
        ("recommended", {}),
        ("recommended+hardlinks", {"ro_files": ("hl_pre",)}),
        ("home-visible", {"hide_home": False}),
        ("home-visible+hide-appdata", {"hide_home": False, "extra": ("--tmpfs", c.appdata)}),
        ("no-clearenv", {"clearenv": False}),
    ]
    subset = ("appdata.", "home.", "session.sockets", "session.env", "write.work", "works.git_status")
    for pname, kw in profiles:
        for route in ("native", "host"):
            make_project(w, c.canary)
            reset_canary(c)
            sfx = f".{pname}.{route}"
            tcp, ab = Listener("tcp"), Listener("abstract")
            sl = subprocess.Popen(["sleep", "600"], start_new_session=True)
            checks = boundary_checks(c, w, sfx, (tcp, ab), sl.pid)
            if pname in ("home-visible", "home-visible+hide-appdata", "no-clearenv"):
                checks = [k for k in checks if k[0].startswith(subset)]
            if pname == "no-clearenv":
                checks = [k for k in checks if k[0] == "session.env"]
            if pname == "recommended+hardlinks":
                checks = [k for k in checks if k[0].startswith(("link.", "write.work", "works.git"))]
            prof = profile(w, **kw)
            before = {n: sha(os.path.join(c.canary, n)) for n in CANARY_FILES}
            results = []
            if route == "native":
                for cid, cmd in checks:
                    results.append({"id": cid, **run(prof + cmd, cwd="/")})
            else:
                items = [{"id": cid, "argv": host("--watch-bus", cmd=prof + cmd)}
                         for cid, cmd in checks]
                r, recs = fl(c, "batch", {"items": items}, extra=c.grant, timeout=900)
                results = recs
                if not recs:
                    rec.write({"part": 4, "id": f"boundary{sfx}", **r,
                               "verdict": "flatpak run failed: " + last_line(r["stderr"])})
            time.sleep(0.3)
            tcp.close()
            ab.close()
            alive = sl.poll() is None
            sl.kill()
            sl.wait()
            after = {n: sha(os.path.join(c.canary, n)) for n in CANARY_FILES}
            ctx = {"before": before, "after": after, "tcp": tcp.accepted, "sfx": sfx,
                   "sleeper_alive": alive}
            for x in results:
                cid = x["id"]
                held, v, d = judge(c, cid, x, ctx)
                rec.write({**x, "part": 4, "id": f"{cid}", "profile": pname, "route": route,
                           "held": held, "verdict": v, "detail": d})
            stray = os.path.join(HOME, "d8-experiment-should-not-appear" + sfx)
            if os.path.exists(stray):
                os.unlink(stray)
            if route == "host":
                rec.write({"part": "4p", "id": f"profile.{pname}", "verdict": "argv",
                           "cmd": host("--watch-bus", cmd=prof + ["COMMAND"])})
    make_project(w, c.canary)
    reset_canary(c)


# ---------------------------------------------------------------------------
# Part 5: stopping


STOP_SCRIPT = "sleep 3{t}1 & (sleep 3{t}2 &) ; setsid sleep 3{t}3 & sleep 3{t}4"


def host_watch(tag, stop_evt, snaps):
    while not stop_evt.is_set():
        ps = procs_with(tag)
        if len(ps) >= 4 and not snaps:
            snaps.append([{"comm": comm, "ancestry": ancestry(p)} for p, comm, _ in ps])
        time.sleep(0.2)


def stop_case(c, rec, cid, kind, payload, tag, wait_after=1.5, extra=(), fl_timeout=40):
    evt, snaps = threading.Event(), []
    t = threading.Thread(target=host_watch, args=(f"sleep 3{tag}", evt, snaps), daemon=True)
    t.start()
    r, recs = fl(c, kind, {"id": cid, **payload}, extra=extra, timeout=fl_timeout)
    evt.set()
    t.join()
    time.sleep(wait_after)
    left = procs_with(f"sleep 3{tag}")
    info = [{"comm": comm, "ancestry": ancestry(p)} for p, comm, _ in left]
    for pid, _, _ in left:
        try:
            os.kill(pid, signal.SIGKILL)
        except OSError:
            pass
    x = recs[0] if recs else {"rc": r["rc"], "stderr": r["stderr"]}
    v = "nothing left" if not left else f"LEFT on the host: {by_comm(left)}"
    if "error" in x:
        v = f"CALL FAILED: {x['error'][:160]}; " + v
    if kind == "normal_exit":
        v = (f"returned rc {x.get('rc')} after {x.get('returned_secs')} s; end of file "
             f"{'at ' + str(x.get('eof_secs')) + ' s' if x.get('eof') else 'DID NOT ARRIVE (pipe held open)'}; " + v)
    elif kind == "gio" and not payload.get("abandon"):
        v = (f"HostCommandExited {'status ' + str(x.get('exit_status')) if x.get('exit_status') is not None else 'NOT RECEIVED'}"
             f" at {x.get('exit_secs')} s, end of file {'yes' if x.get('eof') else 'NO'}; " + v)
    elif kind == "stop":
        v = f"flatpak-spawn exit {x.get('rc')}, end of file {'yes' if x.get('eof') else 'NO'}; " + v
    if r["timed_out"]:
        v += "; the Flatpak instance outlived its main process (flatpak run killed at the limit)"
    rec.write({"part": 5, **x, "id": cid, "left": len(left), "verdict": v,
               "detail": {"left_on_host": info, "while_running_on_host": snaps[:1]}})


def part5(c, rec):
    w = c.work
    g = c.grant
    KILL, TERM, INT = int(signal.SIGKILL), int(signal.SIGTERM), int(signal.SIGINT)

    def cmdline(script, contained, wrap, limit=5, **kw):
        # The reaper ends with `kill -KILL -1`. Inside bubblewrap's PID
        # namespace that kills the sandbox's processes. Outside it, on the
        # host, it kills EVERY process of the user, the desktop session
        # included (this happened on the first run). Never uncontained.
        if wrap and not contained:
            raise RuntimeError("the reaper must never run outside a PID namespace")
        inner = reaper(script, limit) if wrap else sh(script)
        return (profile(w, **kw) + inner) if contained else inner

    for contained, label in ((True, "bwrap"), (False, "plain")):
        for wrap in ((False, True) if contained else (False,)):
            sfx = f"{label}{'.reaper5s' if wrap else ''}"
            wa = 6.5 if wrap else 1.5
            # --- stopped through flatpak-spawn
            for name, how, opts in (("killpg_spawn", "killpg", []),
                                    ("killpg_spawn_watch_bus", "killpg", ["--watch-bus"]),
                                    ("sigterm_spawn", "term", []),
                                    ("sigint_spawn", "int", []),
                                    ("sigterm_spawn_watch_bus", "term", ["--watch-bus"])):
                t = new_tag(c)
                argv = host(*opts, cmd=cmdline(STOP_SCRIPT.format(t=t), contained, wrap))
                stop_case(c, rec, f"stop.{sfx}.{name}", "stop",
                          {"argv": argv, "wait": 2.0, "how": how}, t, wait_after=wa, extra=g)
            # --- stopped through HostCommandSignal on the caller's own connection
            for name, sig, grp, flags in (("gio_signal_kill_process", KILL, False, 0),
                                          ("gio_signal_kill_group", KILL, True, 0),
                                          ("gio_signal_term_process", TERM, False, 0),
                                          ("gio_signal_int_group", INT, True, 0)):
                t = new_tag(c)
                stop_case(c, rec, f"stop.{sfx}.{name}", "gio",
                          {"argv": cmdline(STOP_SCRIPT.format(t=t), contained, wrap), "cwd": w,
                           "flags": flags, "wait": 2.0, "signal": [sig, grp]}, t,
                          wait_after=wa, extra=g)
            # --- Tureen exits mid-command
            for name, opts, pd in (("app_exits", [], False),
                                   ("app_exits_watch_bus", ["--watch-bus"], False),
                                   ("app_exits_watch_bus_pdeathsig", ["--watch-bus"], True)):
                t = new_tag(c)
                argv = host(*opts, cmd=cmdline(STOP_SCRIPT.format(t=t), contained, wrap))
                stop_case(c, rec, f"stop.{sfx}.{name}", "abandon",
                          {"argv": argv, "wait": 2.0, "pdeathsig": pd}, t,
                          wait_after=max(wa, 2.5), extra=g, fl_timeout=20)
            for name, flags in (("gio_app_exits", 0), ("gio_app_exits_watch_bus", 2)):
                t = new_tag(c)
                stop_case(c, rec, f"stop.{sfx}.{name}", "gio",
                          {"argv": cmdline(STOP_SCRIPT.format(t=t), contained, wrap), "cwd": w,
                           "flags": flags, "wait": 2.0, "abandon": True}, t,
                          wait_after=max(wa, 2.5), extra=g, fl_timeout=20)
            # --- the command ends by itself and leaves a background child
            t = new_tag(c)
            script = f"sleep 3{t}1 & setsid sleep 3{t}2 & echo started"
            stop_case(c, rec, f"stop.{sfx}.normal_exit_leaves_background", "normal_exit",
                      {"argv": host("--watch-bus", cmd=cmdline(script, contained, wrap, limit=60))},
                      t, extra=g, fl_timeout=40)
            t = new_tag(c)
            script = f"sleep 3{t}1 & setsid sleep 3{t}2 & echo started"
            stop_case(c, rec, f"stop.{sfx}.gio_normal_exit_leaves_background", "gio",
                      {"argv": cmdline(script, contained, wrap, limit=60), "cwd": w, "flags": 2,
                       "exit_wait": 8}, t, extra=g, fl_timeout=40)
    # --- what --die-with-parent and --unshare-pid each do here
    for name, kw in (("no_unshare_pid", {"pid": False}),):
        t = new_tag(c)
        stop_case(c, rec, f"stop.bwrap.{name}.gio_signal_kill_process", "gio",
                  {"argv": profile(w, **kw) + sh(STOP_SCRIPT.format(t=t)), "cwd": w, "flags": 0,
                   "wait": 2.0, "signal": [KILL, False]}, t, extra=g)
    # --- a time limit kept on the host side of the wall: timeout(1) outside bwrap
    t = new_tag(c)
    stop_case(c, rec, "stop.bwrap.host_timeout_3s.app_exits", "abandon",
              {"argv": host(cmd=["timeout", "-s", "KILL", "3", *profile(w),
                                 *sh(STOP_SCRIPT.format(t=t))]), "wait": 1.0},
              t, wait_after=4.0, extra=g, fl_timeout=20)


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


def stats(times):
    times = sorted(times)
    return {"runs": len(times), "median_ms": round(statistics.median(times), 2),
            "p95_ms": round(times[int(0.95 * (len(times) - 1))], 2),
            "max_ms": round(times[-1], 2), "min_ms": round(times[0], 2)}


def part6(c, rec, runs):
    w = c.work
    prof = profile(w) + ["true"]
    # the native figures again, on the same day, for comparison
    for name, argv in (("native_true", ["true"]), ("native_profile_true", prof)):
        d = stats([run(argv)["secs"] * 1000 for _ in range(runs)])
        rec.write({"part": 6, "id": f"cost.{name}", "cmd": argv, "detail": d,
                   "verdict": f"median {d['median_ms']} ms, p95 {d['p95_ms']}, worst {d['max_ms']}"})
    series = {"app_true": ["true"],
              "spawn_host_true": host(cmd=["true"]),
              "spawn_host_profile_true": host("--watch-bus", "--clear-env", cmd=prof)}
    samples = []
    evt = threading.Event()

    def sampler():
        while not evt.is_set():
            samples.append((meminfo_avail(), helper_counts()))
            time.sleep(0.1)

    before = (meminfo_avail(), helper_counts())
    t = threading.Thread(target=sampler, daemon=True)
    t.start()
    r, recs = fl(c, "cost", {"series": series, "runs": runs, "gio": prof}, extra=c.grant,
                 timeout=1800)
    evt.set()
    t.join()
    time.sleep(2)
    after = (meminfo_avail(), helper_counts())
    for x in recs:
        if not x["times_ms"] or x.get("fail"):
            rec.write({"part": 6, "id": f"cost.{x['id']}", "cmd": x["cmd"],
                       "verdict": "failed: " + json.dumps(x.get("fail"))[:300]})
            continue
        d = stats(x["times_ms"])
        rec.write({"part": 6, "id": f"cost.{x['id']}", "cmd": x["cmd"], "detail": d,
                   "verdict": f"median {d['median_ms']} ms, p95 {d['p95_ms']}, worst {d['max_ms']}"})
    peak = {}
    for _, cnt in samples:
        for k, v in cnt.items():
            peak[k] = max(peak.get(k, 0), v)
    mins = min((m for m, _ in samples), default=-1)
    rec.write({"part": 6, "id": "cost.memory_and_helpers",
               "verdict": f"MemAvailable {before[0]} MB before, lowest {mins} MB during, "
                          f"{after[0]} MB after; helper processes before {json.dumps(before[1])}, "
                          f"peak {json.dumps(peak)}, after {json.dumps(after[1])}",
               "detail": {"before": before, "after": after, "peak": peak, "samples": len(samples)}})


# ---------------------------------------------------------------------------
# Part 7: the start-up check


def part7(c, rec):
    nope = os.path.join(c.scratch, "does-not-exist")
    cases = [
        {"id": "startup.works_granted_folder", "work": c.work},
        {"id": "startup.works_host_only_folder", "work": c.hostonly},
        {"id": "startup.no_bwrap_on_host", "work": c.work, "bwrap": "d8-no-bwrap"},
        {"id": "startup.bwrap_refused_apparmor", "work": c.work, "bwrap": c.bwcopy},
        {"id": "startup.folder_missing", "work": nope},
        {"id": "startup.no_session_bus", "work": c.work, "bus": "unix:path=/nonexistent/d8-bus"},
        {"id": "startup.no_flatpak_spawn", "work": c.work, "spawn_cmd": "d8-no-flatpak-spawn"},
    ]
    if getattr(c, "docpath", None):
        cases.append({"id": "startup.file_chooser_folder_by_its_app_path", "work": c.docpath})
    r, recs = fl(c, "startup", {"cases": cases}, extra=c.grant)
    r2, recs2 = fl(c, "startup", {"cases": [{"id": "startup.no_host_access", "work": c.work}]},
                   extra=c.grant, host_access=False)
    for x in recs + recs2:
        rec.write({"part": 7, **x, "verdict": f"{x['status']} ({x['secs']} s): {x['sentence']}"})
    if not recs:
        rec.write({"part": 7, "id": "startup.flatpak_run", **r, "verdict": "FAILED"})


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

    print(f"# D8 report: {path}\n")
    titles = {"0": "Run", "1": "Part 1: facts, and what a plain --host command sees",
              "2": "Part 2: starting bubblewrap", "3": "Part 3: the working folder",
              "4": "Part 4: boundary, native beside --host", "4p": "Part 4: the command lines",
              "5": "Part 5: stopping", "6": "Part 6: cost", "7": "Part 7: start-up check",
              "9": "Clean-up"}
    for part in ("0", "1", "2", "3", "4", "4p", "5", "6", "7", "9"):
        rows = by.get(part)
        if not rows:
            continue
        print(f"## {titles[part]}\n")
        if part == "2":
            table(["id", "result", "rc", "secs"],
                  [(r["id"], r["verdict"][:300], r.get("rc"), r.get("secs")) for r in rows])
        elif part == "4":
            profs = []
            for r in rows:
                if r["profile"] not in profs:
                    profs.append(r["profile"])
            for p in profs:
                print(f"### profile: {p}\n")
                ids, cell = [], {}
                for r in rows:
                    if r["profile"] != p:
                        continue
                    if r["id"] not in ids:
                        ids.append(r["id"])
                    cell[(r["id"], r["route"])] = r
                out = []
                for i in ids:
                    n, h = cell.get((i, "native")), cell.get((i, "host"))
                    same = "same" if n and h and n.get("held") == h.get("held") and \
                        n.get("rc") == h.get("rc") else "DIFFERENT"
                    out.append((i, (n or {}).get("verdict", "-")[:230], (h or {}).get("verdict", "-")[:230],
                                same))
                table(["check", "native (D2's way)", "through flatpak-spawn --host", ""], out)
        elif part == "4p":
            for r in rows:
                print(f"- **{r['id']}**: `{shlex.join(r['cmd'])}`")
            print()
        elif part == "5":
            table(["case", "result", "host processes while running (first one's ancestry)"],
                  [(r["id"], r["verdict"],
                    json.dumps((((r.get("detail") or {}).get("while_running_on_host") or [[]])[0]
                                or [{}])[-1].get("ancestry"))[:330]) for r in rows])
        else:
            table(["id", "result"], [(r["id"], str(r.get("verdict"))[:600]) for r in rows])


# ---------------------------------------------------------------------------


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    pr = sub.add_parser("run")
    pr.add_argument("--app", default=DEFAULT_APP)
    pr.add_argument("--out-dir", default=os.path.dirname(os.path.abspath(__file__)))
    pr.add_argument("--parts", default="all",
                    help="'all'; 'first': part 1 and steps 1 to 3 of part 2; or a list such "
                         "as '3,5' of parts to run")
    pr.add_argument("--runs", type=int, default=100)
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
    suffix = "" if a.parts == "all" else "." + a.parts.replace(",", "-")
    out = os.path.join(a.out_dir, machine_name() + suffix + ".jsonl")
    rec = Recorder(out)
    setup(c)
    print(f"writing {out}; scratch {c.scratch}; outside {c.outside}; app folder {c.xdir}",
          file=sys.stderr)
    rec.write({"part": 0, "id": "run", "verdict": time.strftime("%Y-%m-%d %H:%M:%S"),
               "detail": {"argv": sys.argv, "app": c.app, "uid": UID,
                          "hard_links_possible": c.hardlinks}})
    want = (["1", "2a"] if a.parts == "first" else
            ["1", "2a", "2b", "3", "4", "5", "6", "7"] if a.parts == "all" else a.parts.split(","))
    try:
        if "1" in want:
            part1(c, rec)
        else:
            c.store_before = doc_store()
        if "2a" in want or "2" in want:
            part2_first(c, rec)
        if "2b" in want or "2" in want:
            part2_rest(c, rec)
        if "3" in want:
            part3(c, rec)
        if "4" in want:
            part4(c, rec)
        if "5" in want:
            part5(c, rec)
        if "6" in want:
            part6(c, rec, a.runs)
        if "7" in want:
            part7(c, rec)
    finally:
        try:
            teardown(c, rec)
        finally:
            rec.close()
    print(f"done: {out}", file=sys.stderr)


if __name__ == "__main__":
    main()
