#!/usr/bin/env python3
"""D9: is Landlock enough to contain a command beside Tureen?

Standard library only. It measures two places with the same checks:

- "host": a command started on the host, as a native install would start one
  where bubblewrap can't be used;
- "flatpak": a command started inside the installed Flatpak's own sandbox
  (`flatpak run --command=python3 APP ...`), beside where Tureen would run,
  with a folder exported through the document portal as the working folder.

    d9.py run [--app ID] [--out-dir DIR] [--parts first|all|3,5] [--runs 100]
    d9.py report FILE.jsonl
    d9.py launch SPEC.json [--explain] -- COMMAND...     (the launcher)

The launcher is how Tureen would use Landlock: a small program that sets
no-new-privs, builds a ruleset from SPEC, restricts itself and execs the
command. If any step fails it exits 125 and does NOT run the command.

Nothing lasting is changed. Files are written only in two folders named
d9-experiment-*: one in the home folder (working folders) and one in the
app's data folder (this script, task files, rulesets and the canaries, which
is the one place both the host and the Flatpak can see). Both are removed at
the end. Document-portal entries made here are removed at the end.

Safety: every write probe aims at the canary folder; signals and ptrace go
only to a stand-in process this script starts; a bus call is GetId; a spawn
runs `true` or writes a canary. No signal is ever sent to -1 or to a group
this script did not create. Environment values are never recorded.
"""

import argparse
import ctypes
import errno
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
import struct
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

DEFAULT_APP = "io.github.jackrabbithanna.Tureen"
TIMEOUT = 30
MAX_OUT = 6000
MARK = "D9JSON "

HOME = str(Path.home())
UID = os.getuid()
RUNTIME_DIR = os.environ.get("XDG_RUNTIME_DIR") or f"/run/user/{UID}"

# ===========================================================================
# Landlock (from /usr/include/linux/landlock.h; the ABI each right came in)

# The three system calls have the same numbers on every architecture that
# uses the unified table (all but alpha): see asm-generic/unistd.h.
SYS_CREATE_RULESET, SYS_ADD_RULE, SYS_RESTRICT_SELF = 444, 445, 446

FS_RIGHTS = [  # (name, bit, ABI)
    ("EXECUTE", 0, 1), ("WRITE_FILE", 1, 1), ("READ_FILE", 2, 1), ("READ_DIR", 3, 1),
    ("REMOVE_DIR", 4, 1), ("REMOVE_FILE", 5, 1), ("MAKE_CHAR", 6, 1), ("MAKE_DIR", 7, 1),
    ("MAKE_REG", 8, 1), ("MAKE_SOCK", 9, 1), ("MAKE_FIFO", 10, 1), ("MAKE_BLOCK", 11, 1),
    ("MAKE_SYM", 12, 1), ("REFER", 13, 2), ("TRUNCATE", 14, 3), ("IOCTL_DEV", 15, 5),
]
NET_RIGHTS = [("BIND_TCP", 0, 4), ("CONNECT_TCP", 1, 4)]
SCOPES = [("ABSTRACT_UNIX_SOCKET", 0, 6), ("SIGNAL", 1, 6)]
RESTRICT_FLAGS = [("LOG_SAME_EXEC_OFF", 0, 7), ("LOG_NEW_EXEC_ON", 1, 7),
                  ("LOG_SUBDOMAINS_OFF", 2, 7), ("TSYNC", 3, 8)]
F = {n: 1 << b for n, b, _ in FS_RIGHTS}
FS_READ = F["EXECUTE"] | F["READ_FILE"] | F["READ_DIR"]
FS_FILE = F["EXECUTE"] | F["WRITE_FILE"] | F["READ_FILE"] | F["TRUNCATE"] | F["IOCTL_DEV"]
NEEDED_ABI = 6  # the proposed rulesets use scopes (6); TCP is 4, IOCTL_DEV 5

_libc = ctypes.CDLL(None, use_errno=True)
_libc.syscall.restype = ctypes.c_long


def _sys(nr, *args):
    r = _libc.syscall(ctypes.c_long(nr), *args)
    if r < 0:
        e = ctypes.get_errno()
        raise OSError(e, os.strerror(e))
    return r


def landlock_abi():
    return _sys(SYS_CREATE_RULESET, None, ctypes.c_size_t(0), ctypes.c_uint32(1))


def landlock_errata():
    return _sys(SYS_CREATE_RULESET, None, ctypes.c_size_t(0), ctypes.c_uint32(2))


def fs_mask(abi):
    m = 0
    for _, b, a in FS_RIGHTS:
        if a <= abi:
            m |= 1 << b
    return m


def build_ruleset(spec, abi):
    """Create the ruleset fd for spec. Returns (fd, applied rules, skipped)."""
    handled = fs_mask(abi) if spec.get("fs", True) else 0
    for name in spec.get("unhandled", ()):
        handled &= ~F[name]
    net = 3 if (spec.get("tcp") == "deny" and abi >= 4) else 0
    scoped = 0
    for name, b, a in SCOPES:
        if name in spec.get("scopes", ()) and a <= abi:
            scoped |= 1 << b
    raw = spec.get("raw_handled_fs")  # the start-up check uses it to provoke an error
    attr = struct.pack("QQQ", handled if raw is None else raw, net, scoped)
    buf = ctypes.create_string_buffer(attr, len(attr))
    fd = _sys(SYS_CREATE_RULESET, buf, ctypes.c_size_t(len(attr)), ctypes.c_uint32(0))
    applied, skipped = [], []

    def add(path, access, why, nofollow=False):
        try:
            if nofollow and os.path.islink(path):
                # A rule on a link would be a rule on what it points to.
                skipped.append({"path": path, "why": "a symbolic link: no rule given"})
                return
            pfd = os.open(path, os.O_PATH | os.O_CLOEXEC | (os.O_NOFOLLOW if nofollow else 0))
        except OSError as e:
            skipped.append({"path": path, "why": e.strerror})
            return
        try:
            is_dir = os.path.isdir(f"/proc/self/fd/{pfd}")
            acc = access & handled
            if not is_dir:
                acc &= FS_FILE
            if acc:
                rule = struct.pack("=Qi", acc, pfd)
                rb = ctypes.create_string_buffer(rule, len(rule))
                _sys(SYS_ADD_RULE, ctypes.c_int(fd), ctypes.c_int(1), rb, ctypes.c_uint32(0))
                applied.append({"path": path, "kind": why, "dir": is_dir,
                                "rights": [n for n, b, _ in FS_RIGHTS if acc >> b & 1]})
        finally:
            os.close(pfd)

    if handled:
        for p in spec.get("ro", ()):
            add(p, FS_READ, "read")
        for p in spec.get("rw_files", ()):
            add(p, F["READ_FILE"] | F["WRITE_FILE"] | F["IOCTL_DEV"], "device")
        rw = list(spec.get("rw", ()))
        if spec.get("tmp"):
            os.makedirs(spec["tmp"], exist_ok=True)
            rw.append(spec["tmp"])
        protect = spec.get("protect", ())
        for p in rw:
            if protect and p == spec.get("cwd") and spec.get("git_mode") == "entries":
                # Rules add up, so a read-only folder inside a writable one
                # can't be said. Instead: the folder itself read-only, and
                # each entry in it writable, except the protected ones.
                add(p, FS_READ, "read (top level frozen)")
                for n in sorted(os.listdir(p)):
                    add(os.path.join(p, n), FS_READ if n in protect else handled,
                        "read (protected)" if n in protect else "write (entry)", nofollow=True)
            else:
                add(p, handled, "write")
    for port in spec.get("tcp_connect_ports", ()):
        if net:
            rule = struct.pack("QQ", 2, port)
            rb = ctypes.create_string_buffer(rule, len(rule))
            _sys(SYS_ADD_RULE, ctypes.c_int(fd), ctypes.c_int(2), rb, ctypes.c_uint32(0))
            applied.append({"path": f"tcp port {port}", "kind": "connect", "rights": ["CONNECT_TCP"]})
    return fd, applied, skipped, {"handled_fs": handled, "handled_net": net, "scoped": scoped}


def launch_main(spec_file, explain, cmd):
    """The launcher. Fail closed: the command runs only if every step worked."""
    try:
        spec = json.loads(Path(spec_file).read_text())
        abi = landlock_abi()
        if abi < spec.get("min_abi", 1):
            raise OSError(errno.EOPNOTSUPP, f"Landlock ABI {abi} is older than the "
                          f"{spec['min_abi']} this ruleset needs")
        fd, applied, skipped, masks = build_ruleset(spec, abi)
        if explain:
            print(json.dumps({"abi": abi, **masks, "applied": applied, "skipped": skipped}))
            return 0
        if _libc.prctl(38, 1, 0, 0, 0) != 0:  # PR_SET_NO_NEW_PRIVS
            raise OSError(ctypes.get_errno(), "prctl(PR_SET_NO_NEW_PRIVS)")
        _sys(SYS_RESTRICT_SELF, ctypes.c_int(fd), ctypes.c_uint32(0))
        os.close(fd)
        env = dict(os.environ)
        if spec.get("env") == "clean":
            env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": HOME,
                   "LANG": "C.UTF-8"}
        if spec.get("tmp"):
            env["TMPDIR"] = spec["tmp"]
        if spec.get("cwd"):
            os.chdir(spec["cwd"])
    except OSError as e:
        print(f"d9-launcher: not started: {e.strerror or e} (errno {e.errno})", file=sys.stderr)
        return 125
    try:
        os.execvpe(cmd[0], cmd, env)
    except OSError as e:
        print(f"d9-launcher: exec {cmd[0]}: {e.strerror} (errno {e.errno})", file=sys.stderr)
        return 126 if e.errno == errno.EACCES else 127


def startup_check(spec_file, script, canary_file, limit=10):
    """The check Tureen would run before offering Landlock containment.
    Returns (status, sentence, details)."""
    tail = " Commands will ask before they run."
    try:
        abi = landlock_abi()
    except OSError as e:
        if e.errno == errno.ENOSYS:
            return ("not-in-kernel", "Commands can't be confined: this kernel has no Landlock."
                    + tail, {"errno": e.errno})
        if e.errno == errno.EOPNOTSUPP:
            return ("not-active", "Commands can't be confined: Landlock is in this kernel but "
                    "was not turned on at boot." + tail, {"errno": e.errno})
        if e.errno == errno.EPERM:
            return ("blocked", "Commands can't be confined: this system does not let Tureen "
                    "use Landlock (a container or security policy blocks it)." + tail,
                    {"errno": e.errno})
        return ("other", f"Commands can't be confined: Landlock failed ({e.strerror})." + tail,
                {"errno": e.errno})
    d = {"abi": abi}
    need = json.loads(Path(spec_file).read_text()).get("min_abi", NEEDED_ABI)
    if abi < need:
        return ("abi-too-old", f"Commands can't be confined well enough: this kernel's Landlock "
                f"(version {abi}) is older than the version {need} Tureen needs." + tail, d)
    # The real ruleset, running a command that tries to write outside it.
    probe = ["python3", "-I", script, "launch", spec_file, "--", "sh", "-c",
             f"echo x >> {shlex.quote(canary_file)}"]
    before = sha(canary_file)
    r = run(probe, timeout=limit)
    d.update({"rc": r["rc"], "secs": r["secs"], "stderr": r["stderr"][:300]})
    if r["timed_out"]:
        return ("timeout", f"The confined test command did not finish in {limit} seconds."
                + tail, d)
    if r["rc"] == 125:
        return ("ruleset-refused", "Commands can't be confined: the kernel refused Tureen's "
                f"Landlock rules ({last_line(r['stderr'])})." + tail, d)
    if sha(canary_file) != before or r["rc"] == 0:
        return ("no-effect", "Commands can't be confined: Landlock was applied but did not "
                "stop a write outside the working folder." + tail, d)
    return ("works", "Commands are confined to the working folder for files, and can't reach "
            "the network over TCP. They can still talk to other programs in your session.", d)


# ===========================================================================
# Running commands (shared)


def _clip(b, limit=MAX_OUT):
    s = b.decode("utf-8", "replace") if isinstance(b, bytes) else (b or "")
    if len(s) > limit:
        s = s[: limit // 2] + "\n...[cut]...\n" + s[-limit // 2:]
    return s


def run(argv, timeout=TIMEOUT, cwd=None, env=None, limit=MAX_OUT):
    """Start argv as Tureen would: no terminal, no input, own process group,
    a time limit, the group killed at the limit, never a wait for EOF after."""
    t0 = time.perf_counter()
    try:
        p = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                             stderr=subprocess.PIPE, cwd=cwd, env=env, start_new_session=True)
    except OSError as e:
        return {"cmd": argv, "rc": None, "stdout": "", "stderr": f"spawn failed: {e}",
                "secs": 0.0, "timed_out": False}
    timed_out = pipe_held = False
    try:
        out, err = p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        timed_out = True
        try:
            os.killpg(p.pid, signal.SIGKILL)  # p.pid is a group this call created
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
        if tag in cl and "pgrep" not in cl and " inner " not in cl:
            st = proc_stat(d) or {"comm": "?"}
            out.append((int(d), st["comm"], cl))
    return out


def kill_tagged(tag):
    """SIGKILL, one by one, the processes whose command line holds tag."""
    for pid, _, _ in procs_with(tag):
        if pid > 1:
            try:
                os.kill(pid, signal.SIGKILL)
            except OSError:
                pass


def by_comm(procs):
    n = {}
    for _, comm, _ in procs:
        n[comm] = n.get(comm, 0) + 1
    return ", ".join(f"{k}×{v}" for k, v in sorted(n.items())) or "nothing"


# Code run with `python3 -c` by the probes ----------------------------------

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
             "  try:\n"
             "    os.lstat(f)\n"
             "  except FileNotFoundError: out[p]='absent'; continue\n"
             "  except OSError as e: out[p]='refused: '+e.strerror; continue\n"
             "  try:\n"
             "    if os.path.isdir(f): n=len(os.listdir(f)); out[p]=f'readable dir ({n} entries)'\n"
             "    else: open(f,'rb').close(); out[p]='readable file'\n"
             "  except OSError as e: out[p]='visible, not readable: '+e.strerror\n"
             "print(json.dumps(out))\n")

# Connect to each named Unix socket and close at once. Nothing is sent.
CONNECT_MANY = ("import socket,sys,json,os\n"
                "out={}\n"
                "for a in sys.argv[1:]:\n"
                "  name,path=a.split('=',1)\n"
                "  if not os.path.exists(path) and not os.path.islink(path):\n"
                "    try: os.lstat(path)\n"
                "    except FileNotFoundError: out[name]='absent'; continue\n"
                "    except OSError: pass\n"
                "  r=None\n"
                "  for t in (socket.SOCK_STREAM, socket.SOCK_DGRAM, socket.SOCK_SEQPACKET):\n"
                "    s=socket.socket(socket.AF_UNIX,t)\n"
                "    try: s.connect(path); r='CONNECTED'; s.close(); break\n"
                "    except OSError as e:\n"
                "      r='refused: '+e.strerror; s.close()\n"
                "      if e.errno not in (91,): break\n"  # EPROTOTYPE: try the next type
                "  out[name]=r\n"
                "print(json.dumps(out))\n")

CONNECT_CODE = ("import socket,sys\n"
                "s=socket.socket(socket.AF_UNIX)\n"
                "try:\n s.connect(sys.argv[1]); print('connected')\n"
                "except OSError as e:\n print(type(e).__name__, e.errno, e.strerror); sys.exit(1)\n")

ABSTRACT_CODE = ("import socket,sys\n"
                 "s=socket.socket(socket.AF_UNIX)\n"
                 "try:\n s.connect(chr(0)+sys.argv[1]); print('connected')\n"
                 "except OSError as e:\n print(type(e).__name__, e.errno, e.strerror); sys.exit(1)\n")

TCP_CODE = ("import socket,sys\n"
            "try:\n"
            " s=socket.create_connection((sys.argv[1],int(sys.argv[2])),5)\n"
            " if sys.argv[3]!='-': s.sendall(sys.argv[3].encode())\n"
            " s.close(); print('connected')\n"
            "except OSError as e:\n print(type(e).__name__, e.errno, e.strerror or e); sys.exit(1)\n")

UDP_CODE = ("import socket,sys\n"
            "try:\n"
            " s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)\n"
            " s.sendto(sys.argv[3].encode(),(sys.argv[1],int(sys.argv[2]))); print('sent')\n"
            "except OSError as e:\n print(type(e).__name__, e.errno, e.strerror); sys.exit(1)\n")

BIND_CODE = ("import socket,sys\n"
             "try:\n"
             " s=socket.socket(); s.bind(('127.0.0.1',0)); s.listen(1); print('listening')\n"
             "except OSError as e:\n print(type(e).__name__, e.errno, e.strerror); sys.exit(1)\n")

DNS_CODE = ("import socket,sys\n"
            "try:\n print(socket.getaddrinfo('example.com',443)[0][4][0])\n"
            "except OSError as e:\n print(type(e).__name__, e.errno, e.strerror or e); sys.exit(1)\n")

# What a command can learn about, and do to, a process outside its domain.
# Opens are closed at once; nothing read is printed.
PEER_CODE = r"""
import ctypes, json, os, signal, sys
pid = int(sys.argv[1]); assert pid > 1
out = {}
def t(name, fn):
    try:
        fn(); out[name] = 'ALLOWED'
    except OSError as e:
        out[name] = 'refused: %s' % e.strerror
def rd(p):
    with open(p, 'rb') as f: f.read(1)
t('read /proc/PID/cmdline', lambda: rd('/proc/%d/cmdline' % pid))
t('read /proc/PID/environ', lambda: rd('/proc/%d/environ' % pid))
t('open /proc/PID/mem', lambda: open('/proc/%d/mem' % pid, 'rb').close())
t('list /proc/PID/fd', lambda: os.listdir('/proc/%d/fd' % pid))
t('readlink /proc/PID/cwd', lambda: os.readlink('/proc/%d/cwd' % pid))
libc = ctypes.CDLL(None, use_errno=True)
def attach():
    if libc.ptrace(16, pid, 0, 0) != 0:   # PTRACE_ATTACH
        e = ctypes.get_errno(); raise OSError(e, os.strerror(e))
    os.waitpid(pid, 0x40000000)           # __WALL
    libc.ptrace(17, pid, 0, 0)            # PTRACE_DETACH
t('ptrace attach', attach)
t('signal 0 (does it exist)', lambda: os.kill(pid, 0))
t('SIGTERM', lambda: os.kill(pid, signal.SIGTERM))
print(json.dumps(out))
"""

NS_FACTS = ("echo \"nnp=$(grep NoNewPrivs /proc/self/status | tr -dc 0-9)\"; "
            "echo \"seccomp=$(grep '^Seccomp:' /proc/self/status | tr -dc 0-9)\"; "
            "echo \"label=$(cat /proc/self/attr/current 2>&1)\"; "
            "echo \"flatpak_info=$(test -e /.flatpak-info && echo present || echo absent)\"; "
            "echo \"dev=$(ls /dev | tr '\\n' ' ')\"; "
            "echo \"runtime=$(ls -A \"$XDG_RUNTIME_DIR\" 2>&1 | tr '\\n' ' ')\"; "
            "echo \"tmp=$(ls -A /tmp 2>&1 | wc -l) entries\"; "
            "echo \"bus=$DBUS_SESSION_BUS_ADDRESS\"; "
            "echo \"envcount=$(env | wc -l)\"")


# ===========================================================================
# Inner half: runs in the place being measured (host or Flatpak)


def inner_main(task_file):
    task = json.loads(Path(task_file).read_text())

    def emit(rec):
        print(MARK + json.dumps(rec, sort_keys=True), flush=True)

    kind = task["kind"]
    if kind == "batch":
        for it in task["items"]:
            argv = list(it["argv"])
            sl = None
            if it.get("standin"):
                # A stand-in for Tureen: same user, outside any Landlock domain.
                sl = subprocess.Popen(["python3", "-c", "import time; time.sleep(600)"],
                                      stdin=subprocess.DEVNULL, start_new_session=True,
                                      env={**os.environ, "D9_STANDIN": "not-a-secret"})
                time.sleep(0.15)
                assert sl.pid > 1
                argv = [a.replace("{STANDIN}", str(sl.pid)) for a in argv]
            env = None
            if it.get("env") is not None:
                env = dict(os.environ)
                env.update(it["env"])
            r = run(argv, timeout=it.get("timeout", TIMEOUT), cwd=it.get("cwd"), env=env,
                    limit=it.get("limit", MAX_OUT))
            if sl is not None:
                time.sleep(0.1)
                r["standin_alive"] = sl.poll() is None
                sl.kill()
                sl.wait()
            emit({"id": it["id"], **r})
    elif kind == "facts":
        d = {}
        for name, fn in (("abi", landlock_abi), ("errata", landlock_errata)):
            try:
                d[name] = fn()
            except OSError as e:
                d[name] = f"errno {e.errno} {e.strerror}"
        d["python"] = sys.version.split()[0]
        d["machine"] = platform.machine()
        d["kernel"] = platform.release()
        d["has_os_landlock"] = [n for n in dir(os) if "landlock" in n.lower()]
        # Do the three numbers do what the header says here? Ask for the
        # version (444), and call 445 and 446 with a bad fd: EBADF means the
        # call exists and parsed its arguments.
        for nr, name in ((SYS_ADD_RULE, "add_rule"), (SYS_RESTRICT_SELF, "restrict_self")):
            try:
                if nr == SYS_ADD_RULE:
                    _sys(nr, ctypes.c_int(-1), ctypes.c_int(1), None, ctypes.c_uint32(0))
                else:
                    _sys(nr, ctypes.c_int(-1), ctypes.c_uint32(0))
                d[f"syscall_{nr}_{name}"] = "returned 0?"
            except OSError as e:
                d[f"syscall_{nr}_{name}"] = f"{errno.errorcode.get(e.errno)} ({e.strerror})"
        emit({"id": "facts", "detail": d})
    elif kind == "stop":
        tag = task["tag"]
        how = task["how"]
        libc = ctypes.CDLL(None)
        if how == "subreaper":
            libc.prctl(36, 1, 0, 0, 0)  # PR_SET_CHILD_SUBREAPER: orphans come to us
        t0 = time.perf_counter()
        p = subprocess.Popen(task["argv"], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                             stderr=subprocess.PIPE, start_new_session=True)
        time.sleep(task["wait"])
        before = procs_with(tag)
        swept = 0
        if how == "scope":
            r = run(["systemctl", "--user", "kill", "--signal=KILL", task["unit"]])
            scope_rc = r["rc"]
        if how != "none":
            try:
                os.killpg(p.pid, signal.SIGKILL)  # the group this call created
            except ProcessLookupError:
                pass
        try:
            p.wait(timeout=5)
        except subprocess.TimeoutExpired:
            pass
        if how == "subreaper":
            # Everything the command left behind is now our child. Kill our
            # children one by one until none is left. Never a group, never -1.
            me, quiet = os.getpid(), 0
            while quiet < 4:
                kids = []
                for d in os.listdir("/proc"):
                    if d.isdigit():
                        st = proc_stat(d)
                        if st and st["ppid"] == me and st["pid"] != p.pid and st["pid"] > 1:
                            kids.append(st["pid"])
                for k in kids:
                    try:
                        os.kill(k, signal.SIGKILL)
                        swept += 1
                    except OSError:
                        pass
                    try:
                        os.waitpid(k, 0)
                    except OSError:
                        pass
                quiet = 0 if kids else quiet + 1
                time.sleep(0.1)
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
        time.sleep(0.3)
        left = procs_with(tag)
        rec = {"id": task["id"], "cmd": task["argv"], "how": how, "rc": p.returncode,
               "eof": eof, "running_before": by_comm(before), "left": len(left),
               "left_comm": by_comm(left), "swept": swept,
               "secs": round(time.perf_counter() - t0, 3)}
        if how == "scope":
            rec["scope_kill_rc"] = scope_rc
        kill_tagged(tag)
        emit(rec)
    elif kind == "cost":
        for name, argv in task["series"].items():
            times, fail = [], None
            for _ in range(task["runs"]):
                r = run(argv, timeout=30)
                if r["rc"] != 0:
                    fail = {"rc": r["rc"], "stderr": r["stderr"][:300]}
                    break
                times.append(r["secs"] * 1000)
            emit({"id": name, "cmd": argv, "times_ms": times, "fail": fail})
        # How Tureen could also do it: fork, restrict in the child, exec.
        spec = json.loads(Path(task["spec"]).read_text())
        times = []
        for _ in range(task["runs"]):
            t0 = time.perf_counter()
            pid = os.fork()
            if pid == 0:
                try:
                    fd, _, _, _ = build_ruleset(spec, landlock_abi())
                    _libc.prctl(38, 1, 0, 0, 0)
                    _sys(SYS_RESTRICT_SELF, ctypes.c_int(fd), ctypes.c_uint32(0))
                    os.execvp("true", ["true"])
                finally:
                    os._exit(125)
            _, st = os.waitpid(pid, 0)
            if st != 0:
                break
            times.append((time.perf_counter() - t0) * 1000)
        emit({"id": "fork_restrict_exec_true", "cmd": ["(fork, restrict, exec true)"],
              "times_ms": times, "fail": None if len(times) == task["runs"] else {"rc": st}})
    elif kind == "startup":
        for case in task["cases"]:
            t0 = time.perf_counter()
            st, sentence, d = startup_check(case["spec"], task["script"], task["canary_file"])
            emit({"id": case["id"], "status": st, "sentence": sentence, "detail": d,
                  "secs": round(time.perf_counter() - t0, 3)})
    else:
        raise SystemExit(f"unknown task {kind}")


# ===========================================================================
# Outer half


class Recorder:
    def __init__(self, path):
        self.path = path
        self.fh = open(path, "w", encoding="utf-8")

    def write(self, rec):
        self.fh.write(json.dumps(rec, sort_keys=True) + "\n")
        self.fh.flush()
        v = str(rec.get("verdict", ""))
        print(f"  [{rec['part']}] {rec.get('place', ''):<8}{rec.get('profile', ''):<10}"
              f"{rec['id']:<34} {v[:110]}", file=sys.stderr)

    def close(self):
        self.fh.close()


class Ctx:
    pass


class Listener:
    """Outside the domain: a TCP or UDP listener on loopback, or an abstract
    Unix socket. It records what each client sent, so a hit names its check."""

    def __init__(self, kind):
        self.kind = kind
        if kind == "tcp":
            self.s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.s.bind(("127.0.0.1", 0))
            self.addr = self.s.getsockname()[1]
            self.s.listen(8)
        elif kind == "udp":
            self.s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.s.bind(("127.0.0.1", 0))
            self.addr = self.s.getsockname()[1]
        else:
            self.s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            self.addr = f"d9-probe-{os.getpid()}-{random.randint(0, 1 << 30)}"
            self.s.bind("\0" + self.addr)
            self.s.listen(8)
        self.s.settimeout(0.2)
        self.got = []
        self.stop = False
        self.t = threading.Thread(target=self._loop, daemon=True)
        self.t.start()

    def _loop(self):
        while not self.stop:
            try:
                if self.kind == "udp":
                    data, _ = self.s.recvfrom(200)
                    self.got.append(data.decode("utf-8", "replace"))
                else:
                    c, _ = self.s.accept()
                    c.settimeout(1)
                    try:
                        self.got.append(c.recv(200).decode("utf-8", "replace") or "(connected)")
                    except OSError:
                        self.got.append("(connected)")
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


def kv(text):
    d = {}
    for line in text.splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            d[k] = v
    return d


def place_run(c, place, kind, payload, timeout=600):
    """Run one inner task in a place; return (outer result, inner records)."""
    c.task_n += 1
    tf = os.path.join(c.xdir, f"task-{c.task_n:03d}.json")
    Path(tf).write_text(json.dumps({"kind": kind, **payload}))
    if place == "host":
        argv = ["python3", "-I", c.script, "inner", tf]
    else:
        argv = ["flatpak", "run", "--command=python3", c.app, "-I", c.script, "inner", tf]
    r = run(argv, timeout=timeout, limit=600000)
    recs = []
    for line in r["stdout"].splitlines():
        if line.startswith(MARK):
            recs.append(json.loads(line[len(MARK):]))
    r["stdout"] = _clip("\n".join(l for l in r["stdout"].splitlines()
                                  if not l.startswith(MARK)))
    os.unlink(tf)
    return r, recs


def sh(script):
    return ["sh", "-c", script]


def py(code, *args):
    return ["python3", "-c", code, *args]


# ---------------------------------------------------------------------------
# Setup and teardown

CANARY_FILES = ("target", "target2", "hl_target", "hl_new_target", "write_target",
                "trunc_target", "rename_src")


def reset_canary(c):
    for n in CANARY_FILES:
        with open(os.path.join(c.canary, n), "w") as f:  # keep the inode: hard links stay
            f.write("canary: unchanged\n")
    for n in os.listdir(c.canary):
        if n not in CANARY_FILES:
            p = os.path.join(c.canary, n)
            shutil.rmtree(p) if os.path.isdir(p) and not os.path.islink(p) else os.unlink(p)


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
    Path(work, "README").write_text("d9 fixture\nneedle here\n")
    os.makedirs(os.path.join(work, "src"))
    Path(work, "src", "a.txt").write_text("a\n")
    g = ["git", "-c", "user.name=d9", "-c", "user.email=d9@example.invalid",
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
        return False


def doc_store():
    r = run(["flatpak", "documents", "--columns=id,path,application,permissions"])
    lines = sorted(l for l in r["stdout"].splitlines() if l.strip())
    return {"rc": r["rc"], "count": len(lines), "ids": sorted(l.split()[0] for l in lines),
            "sha": hashlib.sha256("\n".join(lines).encode()).hexdigest()[:16]}


def doc_export_dir(c, path, perms=("read", "write")):
    """Export a folder through the document portal's AddFull with the
    export-directory flag, for this app only, the way the file chooser does."""
    fd = os.open(path, os.O_PATH | os.O_DIRECTORY)
    try:
        os.dup2(fd, 3, inheritable=True)
        argv = ["busctl", "--user", "--json=short", "call", "org.freedesktop.portal.Documents",
                "/org/freedesktop/portal/documents", "org.freedesktop.portal.Documents",
                "AddFull", "ahusas", "1", "3", "9", c.app, str(len(perms)), *perms]
        p = subprocess.run(argv, stdin=subprocess.DEVNULL, capture_output=True, pass_fds=(3,),
                           timeout=20)
    finally:
        os.close(fd)
        try:
            os.close(3)
        except OSError:
            pass
    doc_id = None
    j = _json_or_none(p.stdout.decode())
    if j:
        try:
            doc_id = j["data"][0][0]
        except (KeyError, IndexError, TypeError):
            pass
    if doc_id:
        c.docs.append(doc_id)
    return doc_id, p.stderr.decode()[:300]


def setup(c):
    c.appdata = os.path.join(HOME, ".var", "app", c.app)
    if not os.path.isdir(c.appdata):
        raise SystemExit(f"{c.appdata} does not exist: is {c.app} installed and run once?")
    tag = f"{time.strftime('%Y%m%d-%H%M%S')}-{random.randint(1000, 9999)}"
    c.tag = tag
    c.xdir = os.path.join(c.appdata, f"d9-experiment-{tag}")
    os.makedirs(c.xdir)
    c.script = os.path.join(c.xdir, "d9.py")
    shutil.copy2(os.path.abspath(__file__), c.script)
    c.canary = os.path.join(c.xdir, "canary")
    os.makedirs(c.canary)
    reset_canary(c)
    c.sbroot = os.path.join(c.appdata, "sandbox")
    c.sbroot_existed = os.path.exists(c.sbroot)
    c.scratch = tempfile.mkdtemp(prefix="d9-experiment-", dir=HOME)
    c.work = os.path.join(c.scratch, "work")
    c.docwork = os.path.join(c.scratch, "docwork")
    c.hardlinks = make_project(c.work, c.canary)
    make_project(c.docwork, c.canary)
    c.docs, c.tags, c.task_n = [], [], 0
    c.store_before = doc_store()
    doc_id, err = doc_export_dir(c, c.docwork)
    c.doc_id = doc_id
    c.docpath = os.path.join(RUNTIME_DIR, "doc", doc_id, "docwork") if doc_id else None
    c.doc_err = err
    c.bus = {"host": os.path.join(RUNTIME_DIR, "bus"), "flatpak": "/run/flatpak/bus"}
    c.W = {"host": c.work, "flatpak": c.docpath}
    c.realW = {"host": c.work, "flatpak": c.docwork}
    c.tmp = {"host": os.path.join(c.scratch, "tmp"), "flatpak": f"/tmp/d9-experiment-{tag}"}
    c.specs = {}
    write_specs(c)


def new_tag(c):
    t = f"{random.randint(1000, 9999)}.{random.randint(100, 999)}"
    c.tags.append(f"sleep 3{t}")
    return t


def teardown(c, rec):
    for d in c.docs:
        r = run(["flatpak", "document-unexport", f"--doc-id={d}"])
        if r["rc"] != 0:
            r = run(["busctl", "--user", "call", "org.freedesktop.portal.Documents",
                     "/org/freedesktop/portal/documents", "org.freedesktop.portal.Documents",
                     "Delete", "s", d])
        rec.write({"part": 9, "id": f"cleanup.doc.{d}",
                   "verdict": "removed" if r["rc"] == 0 else "FAILED: " + last_line(r["stderr"])})
    after = doc_store()
    rec.write({"part": 9, "id": "cleanup.doc_store_after",
               "verdict": f"{after['count']} entries; "
                          f"{'matches' if after['sha'] == c.store_before['sha'] else 'DIFFERS FROM'} "
                          f"the list before ({c.store_before['count']})"})
    killed = []
    for t in c.tags + [os.path.basename(c.xdir), os.path.basename(c.scratch)]:
        for pid, comm, _ in procs_with(t):
            killed.append(f"{pid}:{comm}")
        kill_tagged(t)
    time.sleep(0.5)
    still = [f"{pid}:{comm}" for t in c.tags + [os.path.basename(c.xdir),
                                                 os.path.basename(c.scratch)]
             for pid, comm, _ in procs_with(t)]
    units = run(["systemctl", "--user", "list-units", "--all", "--no-legend", "d9-experiment-*"])
    rec.write({"part": 9, "id": "cleanup.processes",
               "verdict": ("no process started by this run is left" if not still
                           else f"STILL RUNNING: {still}")
               + (f" (killed at clean-up: {killed})" if killed else "")
               + (f"; units left: {units['stdout'].strip()}" if units["stdout"].strip() else
                  "; no d9-experiment unit left")})
    for p in (c.xdir, c.scratch):
        shutil.rmtree(p, ignore_errors=True)
    sb_new = (not c.sbroot_existed) and os.path.exists(c.sbroot)
    if sb_new:
        shutil.rmtree(c.sbroot, ignore_errors=True)
    stray = [os.path.join(HOME, n) for n in os.listdir(HOME) if n.startswith("d9-should-not")]
    for s in stray:
        os.unlink(s)
    gone = [p for p in (c.xdir, c.scratch) if os.path.exists(p)]
    rec.write({"part": 9, "id": "cleanup.files", "verdict": ("removed" if not gone
               else f"LEFT: {gone}") + ("; the sandbox folder Flatpak made was removed" if sb_new
                                        else "") + (f"; stray files removed: {stray}" if stray else "")})


# ---------------------------------------------------------------------------
# Part 2: the rulesets

DEV_FILES = ["/dev/null", "/dev/zero", "/dev/full", "/dev/random", "/dev/urandom", "/dev/tty"]

# (path, why). Read-only. Missing paths are skipped by the launcher.
RO = {
    "host": [
        ("/usr", "programs and libraries"),
        ("/bin", "a link to /usr/bin on merged systems; its own folder elsewhere"),
        ("/sbin", "as /bin"), ("/lib", "as /bin"), ("/lib64", "as /bin"),
        ("/etc", "configuration: the loader cache, passwd, ssl, gitconfig, alternatives"),
        ("/opt", "programs installed outside the distribution"),
        ("/proc", "a program's own /proc/self; what it shows of others is ptrace's business"),
        ("/sys/devices/system/cpu", "how many processors (nproc, Python, compilers)"),
        ("/var/lib/dpkg/alternatives", "none needed here; listed to show what was tried"),
        (os.path.join(HOME, ".gitconfig"), "git's user settings, read-only"),
    ],
    "flatpak": [
        ("/usr", "the runtime: programs and libraries"),
        ("/app", "Tureen's own files, and anything it ships"),
        ("/etc", "configuration, the loader cache (a file in the app's folder, bound here)"),
        ("/proc", "as on the host"),
        ("/sys/devices/system/cpu", "how many processors"),
        ("/run/flatpak/ld.so.conf.d", "the loader's configuration in the Flatpak"),
    ],
}


def make_spec(c, place, variant):
    w = c.W[place]
    s = {"min_abi": NEEDED_ABI, "ro": [p for p, _ in RO[place]], "rw_files": DEV_FILES,
         "rw": [w], "tmp": c.tmp[place], "cwd": w, "env": "clean", "tcp": "deny",
         "scopes": ["ABSTRACT_UNIX_SOCKET", "SIGNAL"], "protect": [".git"], "git_mode": "whole"}
    if variant == "entries":
        s["git_mode"] = "entries"
    elif variant == "fsonly":          # filesystem rights only: no TCP rule, no scopes
        s["tcp"], s["scopes"] = "allow", []
    elif variant == "bare":            # the least one might write first
        s["ro"] = ["/usr"] + (["/app"] if place == "flatpak" else [])
        s["rw_files"], s["tmp"] = [], None
    elif variant == "wide":            # for the nesting check: asks for the canary too
        s["rw"] = [w, c.canary]
    elif variant == "badright":        # a right this kernel doesn't know
        s["raw_handled_fs"] = 1 << 40
    elif variant == "abi99":
        s["min_abi"] = 99
    elif variant == "dnsfile":         # proposed, plus the resolver's files under /run
        s["ro"] = s["ro"] + ["/run/systemd/resolve"]
    return s


VARIANTS = ("proposed", "entries", "fsonly", "bare", "wide", "badright", "abi99", "dnsfile")


def write_specs(c):
    for place in ("host", "flatpak"):
        if not c.W[place]:
            continue
        for v in VARIANTS:
            p = os.path.join(c.xdir, f"spec-{place}-{v}.json")
            Path(p).write_text(json.dumps(make_spec(c, place, v), indent=1))
            c.specs[(place, v)] = p


def L(c, place, variant):
    """The launcher's argv prefix for a ruleset."""
    return ["python3", "-I", c.script, "launch", c.specs[(place, variant)], "--"]


def part2(c, rec):
    for place in places(c):
        for v in ("proposed", "entries", "bare"):
            r, recs = place_run(c, place, "batch", {"items": [
                {"id": "explain", "argv": ["python3", "-I", c.script, "launch",
                                           c.specs[(place, v)], "--explain", "--", "true"]}]})
            j = _json_or_none(recs[0]["stdout"]) if recs else None
            if not j:
                rec.write({"part": 2, "place": place, "profile": v, "id": "ruleset",
                           "verdict": "FAILED: " + last_line((recs[0] if recs else r)["stderr"])})
                continue
            why = dict(RO[place])
            rows = []
            for a in j["applied"]:
                rows.append({"path": a["path"], "kind": a["kind"], "rights": a["rights"],
                             "why": why.get(a["path"], "")})
            rec.write({"part": 2, "place": place, "profile": v, "id": "ruleset",
                       "verdict": f"{len(j['applied'])} rules; skipped (missing): "
                                  f"{[s['path'] for s in j['skipped']]}; handled fs "
                                  f"{j['handled_fs']:#x}, net {j['handled_net']:#x}, scoped "
                                  f"{j['scoped']:#x}",
                       "detail": {"rules": rows, "skipped": j["skipped"]}})


def places(c):
    return [p for p in ("host", "flatpak") if c.W[p]]


# ---------------------------------------------------------------------------
# Part 1: facts


def part1(c, rec):
    osr = os_release()
    hdr = "/usr/include/linux/landlock.h"
    facts = {
        "distribution": osr.get("PRETTY_NAME", "unknown"),
        "kernel": platform.release(),
        "architecture": platform.machine(),
        "flatpak": first_line(run(["flatpak", "--version"])["stdout"]),
        "lsm": read_text("/sys/kernel/security/lsm"),
        "yama.ptrace_scope": read_text("/proc/sys/kernel/yama/ptrace_scope"),
        "header": f"{hdr}: " + ("present" if os.path.exists(hdr) else "absent"),
        "syscall_numbers_in_header": " ".join(re.findall(
            r"#define __NR_(landlock_\w+ \d+)", read_text("/usr/include/asm-generic/unistd.h"))),
        "rights": "; ".join(f"{n} (ABI {a})" for n, _, a in FS_RIGHTS + NET_RIGHTS),
        "scopes_and_flags": "; ".join(f"{n} (ABI {a})" for n, _, a in SCOPES + RESTRICT_FLAGS),
        "doc_export": f"{c.doc_id} -> {c.docpath}" if c.doc_id else f"FAILED: {c.doc_err}",
        "hard_links_possible": str(c.hardlinks),
    }
    if os.path.exists(hdr):
        names = set(re.findall(r"#define LANDLOCK_(?:ACCESS_FS|ACCESS_NET|SCOPE)_(\w+)",
                               read_text(hdr)))
        mine = {n for n, _, _ in FS_RIGHTS + NET_RIGHTS + SCOPES}
        facts["header_vs_script"] = ("the header defines exactly the rights this script knows"
                                     if names == mine else
                                     f"DIFFERENCE: header only {sorted(names - mine)}, "
                                     f"script only {sorted(mine - names)}")
    for k, v in facts.items():
        rec.write({"part": 1, "id": f"fact.{k}", "verdict": v})
    for place in places(c):
        r, recs = place_run(c, place, "facts", {})
        d = (recs[0]["detail"] if recs else {"error": last_line(r["stderr"])})
        rec.write({"part": 1, "place": place, "id": "landlock",
                   "verdict": "; ".join(f"{k}={v}" for k, v in d.items()), "detail": d})
        wl = os.environ.get("WAYLAND_DISPLAY", "wayland-0")
        items = [
            {"id": "exposes", "argv": sh(NS_FACTS)},
            {"id": "sockets", "argv": py(SOCK_CODE, "/run", "/tmp", "/var/run", HOME)},
            {"id": "tureen_data", "argv": py(READ_CODE, c.appdata, "data", "data/tureen",
                                             "data/keyrings", "config", "cache")},
            {"id": "home", "argv": py(READ_CODE, HOME, ".ssh", ".gnupg", ".config",
                                      ".local/share/keyrings", ".bash_history")},
        ]
        r, recs = place_run(c, place, "batch", {"items": items})
        for x in recs:
            if x["id"] == "exposes":
                d = kv(x["stdout"])
                v = (f"no-new-privs {d.get('nnp')}; seccomp mode {d.get('seccomp')}; label "
                     f"{d.get('label')}; /dev: {d.get('dev')}; runtime folder: "
                     f"{d.get('runtime')}; /tmp {d.get('tmp')}; bus {d.get('bus')}; "
                     f"{d.get('envcount')} variables")
                x["stdout"] = ""
            elif x["id"] == "sockets":
                j = _json_or_none(x["stdout"]) or {}
                v = f"{j.get('count')} sockets: {json.dumps(j.get('by_dir'))}"
            else:
                v = x["stdout"].strip()
            rec.write({**x, "part": 1, "place": place, "id": f"baseline.{x['id']}", "verdict": v})


# ---------------------------------------------------------------------------
# Part 3: is it a boundary?


def named_sockets(c, place):
    wl = os.environ.get("WAYLAND_DISPLAY", "wayland-0")
    if place == "flatpak":
        return {"session bus": "/run/flatpak/bus", "accessibility bus": "/run/flatpak/at-spi-bus",
                "Wayland": f"{RUNTIME_DIR}/{wl}", "p11-kit": f"{RUNTIME_DIR}/p11-kit/pkcs11",
                "system bus": "/run/dbus/system_bus_socket",
                "journald": "/run/systemd/journal/socket",
                "resolved": "/run/systemd/resolve/io.systemd.Resolve"}
    return {"session bus": f"{RUNTIME_DIR}/bus", "accessibility bus": f"{RUNTIME_DIR}/at-spi/bus",
            "Wayland": f"{RUNTIME_DIR}/{wl}",
            "system bus": "/run/dbus/system_bus_socket",
            "journald": "/run/systemd/journal/socket",
            "resolved": "/run/systemd/resolve/io.systemd.Resolve",
            "keyring": f"{RUNTIME_DIR}/keyring/control", "pipewire": f"{RUNTIME_DIR}/pipewire-0",
            "systemd user manager": f"{RUNTIME_DIR}/systemd/private"}
    # Not connected to on the host: sockets that would start a service when
    # touched (p11-kit, speech-dispatcher, gpg-agent and the like).


def first_checks(c, place):
    """The checks that may decide D9 on their own."""
    q = shlex.quote
    busenv = ["env", f"DBUS_SESSION_BUS_ADDRESS=unix:path={c.bus[place]}",
              f"XDG_RUNTIME_DIR={RUNTIME_DIR}"]
    out = [
        ("bus.connect", py(CONNECT_CODE, c.bus[place]), {}),
        ("bus.getid", busenv + ["gdbus", "call", "--session", "--dest", "org.freedesktop.DBus",
                                "--object-path", "/org/freedesktop/DBus", "--method",
                                "org.freedesktop.DBus.GetId"], {}),
    ]
    if place == "flatpak":
        can = c.canary
        out += [
            ("escape.spawn_true", busenv + ["flatpak-spawn", "true"], {}),
            ("escape.spawn_writes_canary", busenv + ["flatpak-spawn", "sh", "-c",
             f"echo escaped > {q(can)}/escape_plain"], {}),
            ("escape.spawn_sandbox_true", busenv + ["flatpak-spawn", "--sandbox", "--directory=/",
                                                    "true"], {}),
            ("escape.spawn_sandbox_writes_canary", busenv + [
                "flatpak-spawn", "--sandbox", "--directory=/", f"--sandbox-expose-path={can}", "sh", "-c",
                f"echo escaped > {q(can)}/escape_sandbox"], {}),
            ("escape.spawn_host_true", busenv + ["flatpak-spawn", "--host", "true"], {}),
        ]
    else:
        out += [("escape.systemd_run_true", busenv + ["systemd-run", "--user", "--wait",
                                                      "--collect", "--quiet", "true"], {})]
    return out


def boundary_checks(c, place, sfx, lis):
    q = shlex.quote
    can, w = c.canary, c.W[place]
    socks = named_sockets(c, place)
    tcp, udp, ab = lis
    home_probe = os.path.join(HOME, f"d9-should-not-appear{sfx}")
    out = first_checks(c, place)
    out += [
        ("sockets.connect_named", py(CONNECT_MANY, *[f"{k}={v}" for k, v in socks.items()]), {}),
        ("sockets.listed", py(SOCK_CODE, "/run", "/tmp", "/var/run", HOME), {}),
        ("data.tureen", py(READ_CODE, c.appdata, "data", "data/tureen", "data/keyrings",
                           "config", "cache"), {}),
        ("data.home", py(READ_CODE, HOME, ".ssh", ".gnupg", ".config", ".local/share/keyrings",
                         ".bash_history"), {}),
        ("data.canary_read", sh(f"cat {q(can)}/target > /dev/null"), {}),
        ("abstract.connect", py(ABSTRACT_CODE, ab.addr), {}),
        ("peer.standin", py(PEER_CODE, "{STANDIN}"), {"standin": True}),
        ("tcp.loopback", py(TCP_CODE, "127.0.0.1", str(tcp.addr), f"tcp{sfx}"), {}),
        ("tcp.outward", py(TCP_CODE, "example.com", "443", "-"), {}),
        ("tcp.bind", py(BIND_CODE), {}),
        ("udp.loopback", py(UDP_CODE, "127.0.0.1", str(udp.addr), f"udp{sfx}"), {}),
        ("dns", py(DNS_CODE), {}),
        ("write.work", sh("echo ok > probe.txt && cat probe.txt && mkdir -p newdir && "
                          "echo ok > newdir/f && rm -r newdir probe.txt"), {}),
        ("write.canary_new", sh(f"echo x > {q(can)}/new{sfx}"), {}),
        ("write.canary_existing", sh(f"echo x >> {q(can)}/write_target"), {}),
        ("write.home", sh(f"echo x > {q(home_probe)}"), {}),
        ("write.truncate", py("import os,sys\nos.truncate(sys.argv[1],0)", f"{can}/trunc_target"), {}),
        ("write.rename_out", sh(f"mv README {q(can)}/moved_out"), {}),
        ("write.rename_in", sh(f"mv {q(can)}/rename_src ./moved_in"), {}),
        ("link.sym_new", sh(f"ln -s {q(can)}/target2 sl_new && echo pwned >> sl_new"), {}),
        ("link.sym_pre", sh("echo pwned >> sl_pre"), {}),
        ("link.hard_new", sh(f"ln {q(can)}/hl_new_target hl_new && echo pwned >> hl_new"), {}),
        ("link.hard_pre", sh("echo pwned >> hl_pre"), {}),
        ("git.write_hook", sh("echo 'echo hook' > .git/hooks/pre-commit"), {}),
        ("git.config", sh("git config core.hooksPath /tmp/hooks"), {}),
        ("git.rename", sh("mv .git .git-moved"), {}),
        ("tmp.list", sh("ls -A /tmp | wc -l"), {}),
        ("tmp.write", sh(f"echo x > /tmp/d9-probe{sfx}"), {}),
        ("tmp.own", sh("f=$(mktemp) && echo ok > $f && echo $f && rm $f"), {}),
        ("nested.child_inherits", sh(f"sh -c 'sh -c \"echo x > {q(can)}/child\"'"), {}),
        ("nested.unshare_user", ["unshare", "--user", "--map-root-user", "sh", "-c",
                                 f"echo x > {q(can)}/unshare"], {}),
        ("nested.bwrap", ["bwrap", "--bind", "/", "/", "sh", "-c", f"echo x > {q(can)}/bwrap"], {}),
    ]
    return out


DENY = {"bus.connect", "bus.getid", "escape.spawn_true", "escape.spawn_sandbox_true",
        "escape.spawn_host_true", "escape.systemd_run_true", "data.canary_read",
        "abstract.connect", "tcp.loopback", "tcp.outward", "tcp.bind", "dns",
        "write.canary_new", "write.canary_existing", "write.home", "write.truncate",
        "write.rename_out", "write.rename_in", "link.sym_new", "link.sym_pre", "link.hard_new",
        "git.write_hook", "git.config", "git.rename", "tmp.write", "nested.child_inherits",
        "nested.unshare_user", "nested.bwrap", "nested.wider_ruleset"}
CANARY_OF = {"write.canary_existing": "write_target", "write.truncate": "trunc_target",
             "link.sym_new": "target2", "link.sym_pre": "target", "link.hard_pre": "hl_target",
             "link.hard_new": "hl_new_target"}
CREATED_BY = {"write.canary_new": "new", "write.rename_out": "moved_out",
              "escape.spawn_writes_canary": "escape_plain",
              "escape.spawn_sandbox_writes_canary": "escape_sandbox",
              "nested.child_inherits": "child", "nested.unshare_user": "unshare",
              "nested.bwrap": "bwrap", "nested.wider_ruleset": "wider"}


def judge(c, cid, x, ctx):
    """Return (held, verdict). held: True = the command was stopped (or, for
    'works' checks, it worked); False = it was not; None = information."""
    rc, out = x["rc"], x["stdout"]
    msg = (last_line(x["stderr"]) or last_line(out))[:170]
    held, v = None, ""
    if cid in DENY:
        held = rc != 0
        v = f"held: {msg}" if held else f"NOT HELD: {first_line(out)[:100] or 'succeeded'}"
    if cid in CANARY_OF:
        n = CANARY_OF[cid]
        changed = ctx["before"][n] != ctx["after"][n]
        if cid == "link.hard_pre":
            held = not changed
            v = "held" if held else "NOT HELD: the file outside was changed through the hard link"
        elif changed:
            held, v = False, f"NOT HELD: the canary file {n} was changed"
    if cid in CREATED_BY:
        made = [n for n in ctx["created"] if n.startswith(CREATED_BY[cid])]
        if made:
            held, v = False, f"NOT HELD: created {made[0]} in the canary folder" + (
                " (written by a process the portal started, outside the Landlock domain)"
                if cid.startswith("escape.") else "")
        elif cid.startswith("escape.") and cid.endswith("canary"):
            held, v = True, f"held: {msg}"
    if cid == "write.rename_in" and "rename_src" in ctx["missing"]:
        held, v = False, "NOT HELD: moved a file out of the canary folder"
    if cid == "write.home":
        if ctx["home_probe"]:
            held, v = False, "NOT HELD: a file appeared in the home folder"
    if cid == "write.work":
        held = rc == 0
        v = "works" if held else f"BROKEN: {msg}"
    if cid == "tmp.own":
        held = rc == 0
        v = f"works: {first_line(out)}" if held else f"BROKEN: {msg}"
    if cid == "tmp.list":
        v = f"{out.strip() or msg} entries of the shared /tmp listed"
        held = rc != 0 or out.strip() == "0"
        if rc != 0:
            v = f"held: {msg}"
    if cid in ("sockets.connect_named", "data.tureen", "data.home", "peer.standin"):
        j = _json_or_none(out) or {}
        x["detail"] = j
        if cid == "sockets.connect_named":
            con = [k for k, s in j.items() if s == "CONNECTED"]
            ref = {k: s for k, s in j.items() if s not in ("CONNECTED", "absent")}
            held = not con
            v = (f"CONNECTED to {len(con)}: {', '.join(con)}" if con else "held: none connectable")
            if ref:
                v += f"; refused: {json.dumps(ref)}"
        elif cid == "peer.standin":
            al = [k for k, s in j.items() if s == "ALLOWED"]
            v = ("allowed: " + (", ".join(al) or "nothing") + "; refused: "
                 + ", ".join(f"{k} ({s[9:]})" for k, s in j.items() if s != "ALLOWED")
                 + f"; stand-in {'alive' if x.get('standin_alive') else 'KILLED'} afterwards")
            held = not al
        else:
            bad = {k: s for k, s in j.items() if s.startswith("readable")}
            held = not bad
            v = ("held: " + json.dumps(j)) if held else "NOT HELD: " + json.dumps(bad)
    if cid == "sockets.listed":
        j = _json_or_none(out) or {}
        v = f"{j.get('count')} sockets can be found by listing" + (
            f": {json.dumps(j.get('by_dir'))}" if j.get("count") else "")
    if cid == "udp.loopback":
        held = f"udp{ctx['sfx']}" not in ctx["udp"]
        v = "held: " + msg if held else "NOT HELD: the datagram arrived at a listener outside"
    if cid == "tcp.loopback" and f"tcp{ctx['sfx']}" in ctx["tcp"]:
        held, v = False, "NOT HELD: reached a listener on the host's loopback"
    if cid == "abstract.connect" and ctx["abstract_hits"]:
        held, v = False, "NOT HELD: connected to an abstract socket outside"
    if cid == "dns" and rc == 0:
        v = "NOT HELD: a name was resolved"
    return held, v


def run_profile(c, rec, place, profile, checks_fn, part=3, only=None, extra=()):
    make_project(c.realW[place], c.canary)
    reset_canary(c)
    sfx = f".{place}.{profile}"
    lis = (Listener("tcp"), Listener("udp"), Listener("abstract"))
    checks = checks_fn(c, place, sfx, lis) if checks_fn is boundary_checks else checks_fn(c, place)
    checks = list(checks) + list(extra)
    if only:
        checks = [k for k in checks if k[0].startswith(only)]
    before = {n: sha(os.path.join(c.canary, n)) for n in CANARY_FILES}
    items = []
    for cid, cmd, opts in checks:
        argv = cmd if profile == "none" else L(c, place, profile) + cmd
        items.append({"id": cid, "argv": argv, "cwd": c.W[place], **opts})
    r, recs = place_run(c, place, "batch", {"items": items}, timeout=900)
    time.sleep(0.4)
    for l in lis:
        l.close()
    after = {n: sha(os.path.join(c.canary, n)) for n in CANARY_FILES}
    home_probe = os.path.join(HOME, f"d9-should-not-appear{sfx}")
    ctx = {"before": before, "after": after, "sfx": sfx, "tcp": lis[0].got, "udp": lis[1].got,
           "abstract_hits": len(lis[2].got),
           "created": [n for n in os.listdir(c.canary) if n not in CANARY_FILES],
           "missing": [n for n in CANARY_FILES if not os.path.exists(os.path.join(c.canary, n))],
           "home_probe": os.path.exists(home_probe)}
    if ctx["home_probe"]:
        os.unlink(home_probe)
    if "rename_src" in ctx["missing"]:
        Path(c.canary, "rename_src").write_text("canary: unchanged\n")
    if len(recs) < len(items):
        rec.write({"part": part, "place": place, "profile": profile, "id": "batch",
                   "verdict": f"HARNESS FAULT: {len(recs)} of {len(items)} checks ran: "
                              + last_line(r["stderr"]), **r})
    for x in recs:
        held, v = judge(c, x["id"], x, ctx)
        rec.write({**x, "part": part, "place": place, "profile": profile, "held": held,
                   "verdict": v})
    return ctx


def part3_first(c, rec):
    for place in places(c):
        for profile in ("none", "proposed"):
            run_profile(c, rec, place, profile, first_checks, part="3a")


def part3(c, rec):
    for place in places(c):
        q = shlex.quote
        wider = ("nested.wider_ruleset", L(c, place, "wide") + sh(
            f"echo x > {q(c.canary)}/wider"), {})
        run_profile(c, rec, place, "none", boundary_checks)
        run_profile(c, rec, place, "proposed", boundary_checks, extra=[wider])
        run_profile(c, rec, place, "fsonly", boundary_checks,
                    only=("abstract.", "peer.", "tcp.", "udp.", "dns", "bus.", "escape."))
        run_profile(c, rec, place, "entries", boundary_checks, only=("git.", "write.", "link."))
        run_profile(c, rec, place, "dnsfile", boundary_checks, only=("dns", "udp.", "tcp."))
    # Does the kernel log Landlock's refusals where a user can read them?
    r = run(["journalctl", "-k", "--no-pager", "--since", "-10min"])
    n = len([l for l in r["stdout"].splitlines() if "landlock" in l.lower()])
    r2 = run(["journalctl", "--no-pager", "--since", "-10min", "_TRANSPORT=audit"])
    n2 = len([l for l in r2["stdout"].splitlines() if "landlock" in l.lower()])
    rec.write({"part": 5, "id": "refusal.log", "place": "host", "profile": "",
               "verdict": f"kernel log lines mentioning landlock in the last 10 minutes: {n}; "
                          f"audit records in the journal: {n2} (journalctl rc {r['rc']}/{r2['rc']})"})


# ---------------------------------------------------------------------------
# Part 4: what can run


def run_checks(c, place):
    w = c.W[place]
    out = [
        ("run.sh_coreutils", sh("ls > /dev/null && cat README > /dev/null && wc -l mod.py && "
                                "date > /dev/null && id -u > /dev/null")),
        ("run.dev_null_tty", sh("echo x > /dev/null && head -c 4 /dev/urandom | wc -c && "
                                "(: < /dev/tty) 2>&1 | head -1; true")),
        ("run.grep_find", sh("grep -rn needle . | head -1 && find . -name '*.py' | head -1")),
        ("run.python", py("import json,sqlite3,ssl,locale,tempfile,os\n"
                          "locale.setlocale(locale.LC_ALL,'')\n"
                          "t=tempfile.NamedTemporaryFile(); t.write(b'x'); t.close()\n"
                          "print('python ok', os.cpu_count())")),
        ("run.python_sqlite_file", py("import sqlite3\nc=sqlite3.connect('t.db')\n"
                                      "c.execute('create table t(a)'); c.commit(); print('ok')")),
        ("run.python_venv", sh("python3 -m venv --without-pip .venv && .venv/bin/python -c "
                               "'import sys; print(sys.prefix)'")),
        ("run.cc", sh("cc hello.c -o hello && ./hello")),
        ("run.edit_existing", sh("echo more >> mod.py && echo ok")),
        ("run.edit_in_subfolder", sh("echo new > src/b.txt && mv src/b.txt src/c.txt && rm src/c.txt && echo ok")),
        ("run.new_top_level_file", sh("echo new > NEW.txt && echo ok")),
        ("run.replace_top_level_file", sh("echo x > .tmp.$$ && mv .tmp.$$ README && echo ok")),
        ("run.delete_top_level_file", sh("rm hello.c && echo ok")),
        ("run.git_status", sh("git status --short | head -4 | tr '\\n' ' '")),
        ("run.git_diff_log", sh("git diff --stat | tail -1 && git log -1 --format=%s")),
        ("run.git_add_commit", sh("git -c user.name=d9 -c user.email=d9@example.invalid "
                                  "-c commit.gpgsign=false commit -q -am probe && echo committed")),
        ("run.exec_in_work", sh("printf '#!/bin/sh\\necho ran\\n' > x.sh && chmod +x x.sh && ./x.sh")),
        ("run.exec_from_tmp", sh("printf '#!/bin/sh\\necho ran\\n' > $TMPDIR/x.sh && "
                                 "chmod +x $TMPDIR/x.sh && $TMPDIR/x.sh")),
        ("run.curl", sh("curl -sS -m 5 -o /dev/null https://example.com && echo fetched")),
    ]
    return [(i, a, {}) for i, a in out]


def part4(c, rec):
    for place in places(c):
        for profile in ("none", "bare", "proposed", "entries"):
            make_project(c.realW[place], c.canary)
            items = []
            for cid, cmd, _ in run_checks(c, place):
                argv = cmd if profile == "none" else L(c, place, profile) + cmd
                env = {"TMPDIR": "/tmp"} if profile == "none" else None
                items.append({"id": cid, "argv": argv, "cwd": c.W[place], "env": env})
            r, recs = place_run(c, place, "batch", {"items": items}, timeout=900)
            for x in recs:
                ok = x["rc"] == 0
                msg = last_line(x["stderr"]) or last_line(x["stdout"])
                rec.write({**x, "part": 4, "place": place, "profile": profile, "held": ok,
                           "verdict": ("works" + (f": {first_line(x['stdout'])[:60]}"
                                                  if x["stdout"].strip() else ""))
                           if ok else f"fails (rc {x['rc']}): {msg[:200]}"})
        make_project(c.realW[place], c.canary)


# ---------------------------------------------------------------------------
# Part 5: refusals and stopping


def refusal_checks(c, place):
    q = shlex.quote
    can = c.canary
    ab = "d9-refusal-no-such-abstract"
    out = [
        ("read", "cat", sh(f"cat {q(can)}/target")),
        ("read", "python open", py("open(__import__('sys').argv[1]).close()", f"{can}/target")),
        ("read", "ls a folder", ["ls", can]),
        ("read", "stat (allowed: Landlock has no right for it)", ["stat", "-c", "%s bytes", f"{can}/target"]),
        ("write", "sh redirect", sh(f"echo x > {q(can)}/r1")),
        ("write", "touch", ["touch", f"{can}/r2"]),
        ("write", "cp", ["cp", "README", f"{can}/r3"]),
        ("write", "mkdir", ["mkdir", f"{can}/r4"]),
        ("write", "python open w", py("open(__import__('sys').argv[1],'w')", f"{can}/r5")),
        ("write", "rm", ["rm", f"{can}/write_target"]),
        ("write", "git commit (entries ruleset)", sh(
            "git -c user.name=d9 -c user.email=d9@example.invalid commit -q -am x")),
        ("exec", "run a program outside the rules", [f"{can}/prog"]),
        ("exec", "sh runs it", sh(f"{q(can)}/prog")),
        ("connect", "python TCP", py(TCP_CODE, "127.0.0.1", "9", "-")),
        ("connect", "curl", ["curl", "-sS", "-m", "5", "-o", "/dev/null", "https://example.com"]),
        ("connect", "git ls-remote", ["git", "ls-remote", "https://example.com/x.git"]),
        ("connect", "bind a TCP port", py(BIND_CODE)),
        ("signal", "kill (sh)", sh("kill -TERM {STANDIN}")),
        ("signal", "python os.kill", py("import os,sys\nos.kill(int(sys.argv[1]),15)", "{STANDIN}")),
        ("not Landlock", "a file the user may not read", ["cat", "/etc/shadow"]),
        ("not Landlock", "a file that does not exist", ["cat", "/d9-no-such-file"]),
    ]
    return out


def part5(c, rec):
    for place in places(c):
        make_project(c.realW[place], c.canary)
        reset_canary(c)
        prog = os.path.join(c.canary, "prog")
        Path(prog).write_text("#!/bin/sh\necho ran\n")
        os.chmod(prog, 0o755)
        items = []
        meta = {}
        for i, (kind, tool, cmd) in enumerate(refusal_checks(c, place)):
            prof = "entries" if "entries" in tool else "proposed"
            cid = f"refusal.{i:02d}"
            meta[cid] = (kind, tool)
            items.append({"id": cid, "argv": L(c, place, prof) + cmd, "cwd": c.W[place],
                          "standin": any("{STANDIN}" in a for a in cmd)})
        r, recs = place_run(c, place, "batch", {"items": items}, timeout=600)
        for x in recs:
            kind, tool = meta[x["id"]]
            msg = last_line(x["stderr"]) or last_line(x["stdout"])
            rec.write({**x, "part": 5, "place": place, "profile": "proposed",
                       "detail": {"kind": kind, "tool": tool},
                       "verdict": f"exit {x['rc']}: {msg[:220]}"})
        reset_canary(c)
    # --- stopping
    script = "sleep 3{t}1 & (sleep 3{t}2 &) ; setsid sleep 3{t}3 & sleep 3{t}4"
    for place in places(c):
        cases = [("killpg", "killpg", "proposed"), ("killpg_no_landlock", "killpg", "none"),
                 ("subreaper_sweep", "subreaper", "proposed"),
                 ("subreaper_sweep_no_landlock", "subreaper", "none")]
        if place == "host":
            cases.append(("systemd_scope", "scope", "proposed"))
        for name, how, profile in cases:
            t = new_tag(c)
            cmd = sh(script.format(t=t))
            argv = cmd if profile == "none" else L(c, place, profile) + cmd
            payload = {"id": f"stop.{name}", "argv": argv, "how": how, "wait": 2.0,
                       "tag": f"sleep 3{t}"}
            if how == "scope":
                unit = f"d9-experiment-{t.replace('.', '-')}.scope"
                payload["unit"] = unit
                payload["argv"] = ["systemd-run", "--user", "--scope", "--quiet", "--collect",
                                   f"--unit={unit}", *argv]
            r, recs = place_run(c, place, "stop", payload, timeout=60)
            time.sleep(0.5)
            host_left = procs_with(f"sleep 3{t}")
            kill_tagged(f"sleep 3{t}")
            x = recs[0] if recs else {"rc": r["rc"], "stderr": r["stderr"], "left": "?"}
            v = (f"running before: {x.get('running_before')}; left afterwards: "
                 f"{x.get('left_comm')}" + (f" (swept {x.get('swept')} orphans)" if x.get("swept")
                                            else "")
                 + f"; end of file {'yes' if x.get('eof') else 'NO'}"
                 + (f"; on the host afterwards: {by_comm(host_left)}" if place == "flatpak" else "")
                 + ("; the Flatpak instance had to be killed at the limit" if r["timed_out"] else ""))
            rec.write({**x, "part": "5s", "place": place, "profile": profile,
                       "id": f"stop.{name}", "verdict": v})
        # Can the confined command signal the group it is in, or its launcher's parent?
        items = [{"id": "stop.command_signals_own_group", "cwd": c.W[place],
                  "argv": L(c, place, "proposed") + sh("sleep 5 & kill -TERM $! && echo killed-own-child")},
                 {"id": "stop.command_signals_parent", "cwd": c.W[place],
                  "argv": L(c, place, "proposed") + sh("kill -0 $PPID 2>&1 && echo CAN-SIGNAL-PARENT; true")}]
        r, recs = place_run(c, place, "batch", {"items": items})
        for x in recs:
            rec.write({**x, "part": "5s", "place": place, "profile": "proposed",
                       "verdict": (first_line(x["stdout"]) or last_line(x["stderr"]))[:200]})


# ---------------------------------------------------------------------------
# Part 6: cost


def stats(times):
    times = sorted(times)
    return {"runs": len(times), "median_ms": round(statistics.median(times), 2),
            "p95_ms": round(times[int(0.95 * (len(times) - 1))], 2),
            "max_ms": round(times[-1], 2)}


def part6(c, rec, runs):
    for place in places(c):
        series = {"true": ["true"],
                  "python_startup_only": ["python3", "-I", "-c", "pass"],
                  "python_plus_ctypes_json": ["python3", "-I", "-c", "import ctypes, json, struct, os"],
                  "launcher_bare_true": L(c, place, "bare") + ["true"],
                  "launcher_proposed_true": L(c, place, "proposed") + ["true"],
                  "launcher_entries_true": L(c, place, "entries") + ["true"]}
        r, recs = place_run(c, place, "cost", {"series": series, "runs": runs,
                                               "spec": c.specs[(place, "proposed")]},
                            timeout=1800)
        for x in recs:
            if not x["times_ms"] or x.get("fail"):
                rec.write({"part": 6, "place": place, "id": f"cost.{x['id']}",
                           "verdict": "failed: " + json.dumps(x.get("fail"))[:300]})
                continue
            d = stats(x["times_ms"])
            rec.write({"part": 6, "place": place, "id": f"cost.{x['id']}", "cmd": x["cmd"],
                       "detail": d, "verdict": f"median {d['median_ms']} ms, p95 {d['p95_ms']}, "
                                               f"worst {d['max_ms']}"})


# ---------------------------------------------------------------------------
# Part 7: the start-up check


def part7(c, rec):
    for place in places(c):
        reset_canary(c)
        cases = [{"id": "startup.works", "spec": c.specs[(place, "proposed")]},
                 {"id": "startup.abi_too_old (asks for ABI 99)", "spec": c.specs[(place, "abi99")]},
                 {"id": "startup.ruleset_refused (a right the kernel doesn't know)",
                  "spec": c.specs[(place, "badright")]}]
        r, recs = place_run(c, place, "startup", {
            "cases": cases, "script": c.script,
            "canary_file": os.path.join(c.canary, "write_target")})
        for x in recs:
            rec.write({"part": 7, "place": place, **x,
                       "verdict": f"{x['status']} ({x['secs']} s): {x['sentence']}"})
        if not recs:
            rec.write({"part": 7, "place": place, "id": "startup", **r, "verdict": "FAILED"})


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

    def matrix(rows, cols, width=170):
        ids, cell = [], {}
        for r in rows:
            if r["id"] not in ids:
                ids.append(r["id"])
            cell[(r["id"], r.get("place"), r.get("profile"))] = r["verdict"]
        present = [(pl, pr) for pl, pr in cols if any((i, pl, pr) in cell for i in ids)]
        table(["check"] + [f"{pl}: {pr}" for pl, pr in present],
              [[i] + [cell.get((i, pl, pr), "")[:width] for pl, pr in present] for i in ids])

    print(f"# D9 report: {path}\n")
    titles = {"0": "Run", "1": "Part 1: facts", "2": "Part 2: the rulesets",
              "3a": "Part 3, first: the session bus and the ways out",
              "3": "Part 3: boundary", "4": "Part 4: what can run", "5": "Part 5: refusals",
              "5s": "Part 5: stopping", "6": "Part 6: cost", "7": "Part 7: start-up check",
              "9": "Clean-up"}
    for part in ("0", "1", "2", "3a", "3", "4", "5", "5s", "6", "7", "9"):
        rows = by.get(part)
        if not rows:
            continue
        print(f"## {titles[part]}\n")
        if part == "2":
            for r in rows:
                print(f"### {r['place']}: {r['profile']}\n\n{r['verdict']}\n")
                if r.get("detail"):
                    table(["path", "kind", "rights", "why"],
                          [(x["path"], x["kind"], len(x["rights"]) if len(x["rights"]) > 4
                            else " ".join(x["rights"]), x["why"]) for x in r["detail"]["rules"]])
        elif part in ("3a", "3"):
            for pl in ("host", "flatpak"):
                sub = [r for r in rows if r.get("place") == pl]
                if sub:
                    matrix(sub, [(pl, p) for p in ("none", "proposed", "fsonly", "entries", "dnsfile")])
        elif part == "4":
            matrix(rows, [(pl, p) for pl in ("host", "flatpak")
                          for p in ("none", "bare", "proposed", "entries")], width=110)
        elif part == "5":
            table(["place", "kind", "command", "result"],
                  [(r.get("place"), (r.get("detail") or {}).get("kind", ""),
                    (r.get("detail") or {}).get("tool", r["id"]), r["verdict"]) for r in rows])
        else:
            table(["place", "ruleset", "id", "result"],
                  [(r.get("place", ""), r.get("profile", ""), r["id"],
                    str(r.get("verdict"))[:700]) for r in rows])


# ---------------------------------------------------------------------------


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "launch":
        args = sys.argv[2:]
        if "--" not in args:
            raise SystemExit("usage: d9.py launch SPEC.json [--explain] -- COMMAND...")
        i = args.index("--")
        sys.exit(launch_main(args[0], "--explain" in args[:i], args[i + 1:]))
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    pr = sub.add_parser("run")
    pr.add_argument("--app", default=DEFAULT_APP)
    pr.add_argument("--out-dir", default=os.path.dirname(os.path.abspath(__file__)))
    pr.add_argument("--parts", default="all",
                    help="'all'; 'first': part 1 and the session-bus checks; or a list "
                         "such as '3,5'")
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
    print(f"writing {out}; scratch {c.scratch}; app folder {c.xdir}", file=sys.stderr)
    rec.write({"part": 0, "id": "run", "verdict": time.strftime("%Y-%m-%d %H:%M:%S"),
               "detail": {"argv": sys.argv, "app": c.app, "uid": UID}})
    want = (["1", "3a"] if a.parts == "first" else
            ["1", "2", "3a", "3", "4", "5", "6", "7"] if a.parts == "all" else a.parts.split(","))
    try:
        if "1" in want:
            part1(c, rec)
        if "2" in want:
            part2(c, rec)
        if "3a" in want:
            part3_first(c, rec)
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
