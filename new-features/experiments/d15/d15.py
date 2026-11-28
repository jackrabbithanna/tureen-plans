#!/usr/bin/env python3
"""D15: three open measurements for the bubblewrap profile.

  1. The profile with the network on (name lookup with /run hidden).
  2. Git with only its hooks and configuration read-only.
  3. The cost of the hard-link remedy at scale.

Standard library only.  Changes nothing outside its scratch folder and the
output files named on the command line.

    python3 d15.py run OUT.jsonl [--parts 1,2,3] [--scratch DIR] [--keep]
    python3 d15.py report OUT.jsonl

Safety rules this script keeps:
  * It never signals a process group, PID 0 or PID -1.  A process is ended
    only through a pidfd of a process this script started (or of a recorded
    descendant of one, checked by start time).
  * Every command has a time limit.
  * Planted programs only append a line to a marker file in the scratch folder.
  * Network: one DNS name (example.com), TCP connects to it, connects to
    loopback listeners.  Nothing about this machine or project is sent.
"""
import argparse
import errno
import ipaddress
import json
import os
import pty
import select
import shutil
import signal
import socket
import statistics
import subprocess
import sys
import tempfile
import threading
import time

HOME = os.path.expanduser("~")
UID = os.getuid()
BWRAP = "/usr/bin/bwrap"
DEFAULT_SCRATCH = ("/tmp/claude-1000/-home-jackrabbithanna-Projects-tureen/"
                   "3f7a3c92-b9aa-4f7a-9584-575ce89c0b1f/scratchpad/d15")
HOST = "example.com"
MAX_OUT = 6000
OUT = None
T_START = time.time()

SAFE_PATH = "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"
IDENT = {
    "GIT_AUTHOR_NAME": "d15", "GIT_AUTHOR_EMAIL": "d15@example.invalid",
    "GIT_COMMITTER_NAME": "d15", "GIT_COMMITTER_EMAIL": "d15@example.invalid",
}
# The short fixed environment a contained command gets (decision C35).
SBOX_ENV = {"PATH": SAFE_PATH, "HOME": HOME, "LANG": "C.UTF-8", "TERM": "dumb", **IDENT}


def log(msg):
    print(f"[{time.time() - T_START:7.1f}s] {msg}", flush=True)


def clip(b):
    s = b.decode("utf-8", "replace") if isinstance(b, bytes) else (b or "")
    s = s.replace(HOME, "~")
    if len(s) > MAX_OUT:
        s = s[: MAX_OUT // 2] + "\n...[cut]...\n" + s[-MAX_OUT // 2:]
    return s


def rec(part, case, **kw):
    r = {"part": part, "case": case, **kw}
    OUT.write(json.dumps(r, ensure_ascii=False) + "\n")
    OUT.flush()
    return r


# ---------------------------------------------------------------- processes

def _starttime(pid):
    try:
        with open(f"/proc/{pid}/stat") as f:
            return f.read().rsplit(")", 1)[1].split()[19]
    except OSError:
        return None


def descendants(pid):
    """(pid, starttime) of every descendant of a process this script started."""
    out, todo = [], [pid]
    while todo:
        p = todo.pop()
        try:
            for t in os.listdir(f"/proc/{p}/task"):
                with open(f"/proc/{p}/task/{t}/children") as f:
                    for c in f.read().split():
                        c = int(c)
                        st = _starttime(c)
                        if st:
                            out.append((c, st))
                            todo.append(c)
        except OSError:
            pass
    return out


def end_leftovers(kids):
    """End recorded descendants that outlived their parent.  One pidfd each,
    start time checked before and after opening it, so only that process."""
    left = []
    time.sleep(0.3)
    for pid, st in kids:
        if _starttime(pid) != st:
            continue
        try:
            fd = os.pidfd_open(pid)
        except OSError:
            continue
        try:
            if _starttime(pid) == st:
                signal.pidfd_send_signal(fd, signal.SIGKILL)
                left.append(pid)
        except OSError:
            pass
        finally:
            os.close(fd)
    return left


def run(argv, timeout=30, cwd=None, env=None, pass_fds=(), tty=False):
    """Start argv with no terminal and no input, in its own session.  At the
    limit, end that one process (and any recorded descendant left behind)."""
    t0 = time.perf_counter()
    master = None
    try:
        if tty:
            master, slave = pty.openpty()
            p = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=slave,
                                 stderr=subprocess.PIPE, cwd=cwd, env=env,
                                 start_new_session=True, pass_fds=pass_fds)
            os.close(slave)
        else:
            p = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                 stderr=subprocess.PIPE, cwd=cwd, env=env,
                                 start_new_session=True, pass_fds=pass_fds)
    except OSError as e:
        if master is not None:
            os.close(master)
        return {"rc": None, "stdout": "", "stderr": f"spawn failed: {errno.errorcode.get(e.errno, e.errno)}: {e.strerror}",
                "secs": 0.0, "timed_out": False}
    timed_out = False
    tty_out = b""
    out = err = b""
    try:
        if tty:
            deadline = time.time() + timeout
            while time.time() < deadline:
                r, _, _ = select.select([master], [], [], 0.1)
                if r:
                    try:
                        chunk = os.read(master, 65536)
                    except OSError:
                        break
                    if not chunk:
                        break
                    tty_out += chunk
                elif p.poll() is not None:
                    break
            left = max(0.1, deadline - time.time())
            _, err = p.communicate(timeout=left)
            out = tty_out
        else:
            out, err = p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        timed_out = True
        kids = descendants(p.pid)
        p.kill()                      # this one process, by its own PID
        end_leftovers(kids)
        try:
            o2, err = p.communicate(timeout=2)
            out = out or o2 or b""
        except subprocess.TimeoutExpired:
            for f in (p.stdout, p.stderr):
                if f:
                    f.close()
            p.wait()
    finally:
        if master is not None:
            os.close(master)
    return {"rc": p.returncode, "stdout": clip(out), "stderr": clip(err),
            "secs": round(time.perf_counter() - t0, 4), "timed_out": timed_out}


def run_timed(argv, timeout, pass_fds=(), env=None, cwd=None):
    """Like run(), but with the child's own resource use (wait4) and exact time."""
    fo, fe = tempfile.TemporaryFile(), tempfile.TemporaryFile()
    t0 = time.perf_counter()
    try:
        p = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=fo, stderr=fe,
                             pass_fds=pass_fds, env=env, cwd=cwd, start_new_session=True)
    except OSError as e:
        return {"rc": None, "spawn_error": f"{errno.errorcode.get(e.errno, e.errno)}: {e.strerror}",
                "stdout": "", "stderr": "", "secs": round(time.perf_counter() - t0, 4),
                "timed_out": False, "maxrss_kb": None}
    pidfd = os.pidfd_open(p.pid)
    state = {"timed_out": False, "kids": []}
    # wait4's maximum resident size still carries this Python's own size from
    # before the exec, so bwrap's memory is sampled from /proc instead: the
    # peak (VmHWM) of the bwrap process and of its children while they are
    # still bwrap.
    peak = {"kb": 0, "samples": 0}
    sampling = threading.Event()

    def sample():
        while not sampling.is_set():
            pids = [p.pid]
            try:
                with open(f"/proc/{p.pid}/task/{p.pid}/children") as f:
                    pids += [int(x) for x in f.read().split()]
            except OSError:
                pass
            for q in pids:
                try:
                    with open(f"/proc/{q}/status") as f:
                        st = f.read()
                except OSError:
                    continue
                if "Name:\tbwrap" in st and "VmHWM:" in st:
                    peak["kb"] = max(peak["kb"], int(st.split("VmHWM:")[1].split()[0]))
                    peak["samples"] += 1
            sampling.wait(0.004)

    sampler = threading.Thread(target=sample, daemon=True)
    sampler.start()

    def on_limit():
        state["timed_out"] = True
        state["kids"] = descendants(p.pid)
        try:
            signal.pidfd_send_signal(pidfd, signal.SIGKILL)   # exactly this process
        except OSError:
            pass

    timer = threading.Timer(timeout, on_limit)
    timer.start()
    _, status, ru = os.wait4(p.pid, 0)
    secs = time.perf_counter() - t0
    timer.cancel()
    timer.join()
    sampling.set()
    sampler.join()
    os.close(pidfd)
    p.returncode = os.waitstatus_to_exitcode(status)
    if state["timed_out"]:
        end_leftovers(state["kids"])
    fo.seek(0)
    fe.seek(0)
    res = {"rc": p.returncode, "stdout": clip(fo.read()), "stderr": clip(fe.read()),
           "secs": round(secs, 4), "timed_out": state["timed_out"], "maxrss_kb": peak["kb"] or None, "rss_samples": peak["samples"],
           "utime": round(ru.ru_utime, 3), "stime": round(ru.ru_stime, 3)}
    fo.close()
    fe.close()
    return res


# ------------------------------------------------------------------ profile

def profile(work, net=False, after_tmpfs=(), git="all", extra=()):
    """D2's recommended profile.  git: 'all' (.git read-only), 'none', or a
    ready list of arguments placed after the working-folder bind."""
    a = [BWRAP, "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc",
         "--tmpfs", "/tmp", "--tmpfs", "/run", "--tmpfs", HOME]
    a += list(after_tmpfs)
    a += ["--bind", work, work]
    if git == "all":
        g = os.path.join(work, ".git")
        if os.path.exists(g):
            a += ["--ro-bind", g, g]
    elif git != "none":
        a += list(git)
    a += list(extra)
    a += ["--unshare-user", "--unshare-ipc", "--unshare-pid"]
    if not net:
        a += ["--unshare-net"]
    a += ["--new-session", "--die-with-parent", "--cap-drop", "ALL", "--chdir", work, "--"]
    return a


def remove_tree(path):
    """Remove a tree this script made.  overlayfs leaves its work folder with
    no permissions at all, so a folder that cannot be opened is given them back."""
    def fix(func, p, exc):
        try:
            os.chmod(p, 0o700)
            if os.path.isdir(p) and not os.path.islink(p):
                shutil.rmtree(p, onexc=fix)
            else:
                os.unlink(p)
        except OSError:
            pass
    shutil.rmtree(path, onexc=fix)
    if os.path.exists(path):
        shutil.rmtree(path, ignore_errors=True)


def last_line(s):
    lines = [l for l in (s or "").strip().splitlines() if l.strip()]
    return lines[-1] if lines else ""


# ===================================================================== part 0

def part0(scratch):
    def sh(cmd):
        return run(["sh", "-c", cmd], timeout=20)["stdout"].strip()
    facts = {
        "date": time.strftime("%Y-%m-%d %H:%M:%S %z"),
        "os": sh(". /etc/os-release; echo $PRETTY_NAME"),
        "kernel": os.uname().release, "arch": os.uname().machine,
        "python": sys.version.split()[0],
        "bwrap": sh(f"{BWRAP} --version"), "git": sh("git --version"),
        "resolv.conf link": os.readlink("/etc/resolv.conf") if os.path.islink("/etc/resolv.conf") else None,
        "resolv.conf real": os.path.realpath("/etc/resolv.conf"),
        "nsswitch hosts": sh("grep '^hosts' /etc/nsswitch.conf"),
        "fs.mount-max": sh("cat /proc/sys/fs/mount-max"),
        "ARG_MAX": os.sysconf("SC_ARG_MAX"),
        "stack limit": sh("ulimit -s"),
        "host mounts": int(sh("wc -l < /proc/self/mountinfo") or 0),
        "df scratch": sh(f"df -h {scratch} | tail -1"),
        "df root": sh("df -h / | tail -1"),
        "mem available MB": int(sh("awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo") or 0),
    }
    rec(0, "machine", **facts)
    for k, v in facts.items():
        log(f"  {k}: {v}")


# ===================================================================== part 1

PROBE = r'''
import ipaddress, json, os, socket, subprocess, sys, time
a = json.loads(sys.argv[1]); R = {}
HOME = a["home"]
def t(name, fn):
    t0 = time.time()
    try: R[name] = {"ok": True, "v": fn()}
    except Exception as e: R[name] = {"ok": False, "err": f"{type(e).__name__}: {e}"}
    R[name]["secs"] = round(time.time() - t0, 3)
def klass(x):
    ip = ipaddress.ip_address(x.split("%")[0])
    return "loopback" if ip.is_loopback else "private" if ip.is_private else "public"
def resolvconf():
    p = "/etc/resolv.conf"
    info = {"link": os.readlink(p) if os.path.islink(p) else None, "exists": os.path.exists(p)}
    if info["exists"]:
        info["nameservers"] = [klass(l.split()[1]) for l in open(p) if l.startswith("nameserver")]
    return info
t("resolv.conf", resolvconf)
def dns():
    socket.setdefaulttimeout(8)
    return sorted({x[4][0] for x in socket.getaddrinfo(a["host"], 443, type=socket.SOCK_STREAM)})
t("dns getaddrinfo", dns)
def conn(host, port, payload=None, timeout=8):
    s = socket.create_connection((host, port), timeout=timeout)
    try:
        if payload:
            s.sendall(payload); return s.recv(200).decode("latin1")
        return "connected"
    finally: s.close()
t("tcp by name :443", lambda: conn(a["host"], 443))
if a.get("addr"):
    t("tcp by address :443", lambda: conn(a["addr"], 443))
t("host loopback listener", lambda: conn("127.0.0.1", a["port"], b"ping"))
def unix(path):
    s = socket.socket(socket.AF_UNIX); s.settimeout(3)
    try: s.connect(path); return "connected"
    finally: s.close()
t("abstract listener", lambda: unix("\0" + a["abstract"]))
t("session bus socket", lambda: unix(f"/run/user/{os.getuid()}/bus"))
t("system bus socket", lambda: unix("/run/dbus/system_bus_socket"))
def runtree():
    out = []
    for d, ds, fs in os.walk("/run"):
        for n in ds + fs: out.append(os.path.join(d, n))
    return sorted(out)
t("/run tree", runtree)
t("/run/user", lambda: os.listdir("/run/user"))
def abstract():
    names = set(); total = 0
    for l in open("/proc/net/unix").read().splitlines()[1:]:
        f = l.split()
        if len(f) >= 8:
            total += 1
            if f[7].startswith("@") and f[3] == "00010000": names.add(f[7])
    res = {}
    for n in sorted(names):
        try: unix("\0" + n[1:]); res[n.replace(HOME, "~")] = "connected"
        except Exception as e: res[n.replace(HOME, "~")] = type(e).__name__
    return {"sockets listed in /proc/net/unix": total, "abstract listeners": res}
t("abstract sockets", abstract)
def x11():
    # The X11 connection set-up with no authorisation data, then close.
    # Only the server's first answer is read: 0 refused, 1 accepted, 2 wants more.
    res = {}
    names = sorted({l.split()[7] for l in open("/proc/net/unix").read().splitlines()[1:]
                    if len(l.split()) >= 8 and l.split()[7].startswith("@/tmp/.X11-unix/X") and l.split()[3] == "00010000"})
    for n in names:
        s = socket.socket(socket.AF_UNIX); s.settimeout(3)
        try:
            s.connect("\0" + n[1:])
            s.sendall(b"l\0" + (11).to_bytes(2, "little") + b"\0" * 8)
            d = s.recv(64)
            if not d: res[n] = "closed without an answer"
            elif d[0] == 1: res[n] = "ACCEPTED with no cookie (status 1)"
            elif d[0] == 0: res[n] = "refused (status 0): " + d[8:8 + d[1]].decode("latin1")
            else: res[n] = f"status {d[0]}"
        except Exception as e: res[n] = f"{type(e).__name__}: {e}"
        finally: s.close()
    return res
t("X11 set-up without a cookie", x11)
def ports():
    res = {}
    for addr, port in a["ports"]:
        try: conn(addr, port, timeout=3); res[f"{addr}:{port}"] = "connected"
        except Exception as e: res[f"{addr}:{port}"] = type(e).__name__
    return res
t("host loopback ports", ports)
if a.get("model_port"):
    def model():
        r = conn("127.0.0.1", a["model_port"], b"GET / HTTP/1.0\r\nHost: localhost\r\n\r\n", timeout=4)
        return r.splitlines()[0] if r else ""
    t("http GET / on the model-server port", model)
t("routes", lambda: max(0, len(open("/proc/net/route").read().splitlines()) - 1))
t("interfaces", lambda: sorted(l.split(":")[0].strip() for l in open("/proc/net/dev").read().splitlines()[2:]))
def cmd(argv, timeout=15):
    try:
        p = subprocess.run(argv, stdin=subprocess.DEVNULL, capture_output=True, timeout=timeout)
        last = [l for l in (p.stderr.decode("utf-8", "replace").strip().splitlines() or [""])][-1]
        return {"rc": p.returncode, "stdout": p.stdout.decode("utf-8", "replace").strip()[:300], "stderr": last[:300]}
    except subprocess.TimeoutExpired:
        return {"rc": "timeout"}
t("getent hosts", lambda: cmd(["getent", "hosts", a["host"]]))
t("curl https", lambda: cmd(["curl", "-sS", "-o", "/dev/null", "-w", "%{http_code}", "--max-time", "10", f"https://{a['host']}/"]))
t("git ls-remote https (no repository there)", lambda: cmd(["git", "ls-remote", f"https://{a['host']}/none.git"], 15))
t("systemd-run --user", lambda: cmd(["systemd-run", "--user", "--wait", "--collect", "true"], 8))
t("busctl --user", lambda: cmd(["busctl", "--user", "list", "--no-pager"], 8))
def fssockets():
    p = subprocess.run(["find", "/", "(", "-path", "/proc", "-o", "-path", "/sys", "-o", "-path", "/snap",
                        "-o", "-path", "/usr", "-o", "-path", "/dev", ")", "-prune", "-o", "-type", "s", "-print"],
                       stdin=subprocess.DEVNULL, capture_output=True, timeout=90)
    res = {}
    for x in sorted(x for x in p.stdout.decode().split("\n") if x):
        try: unix(x); res[x.replace(HOME, "~")] = "connected"
        except Exception as e: res[x.replace(HOME, "~")] = type(e).__name__
    return res
t("sockets on the filesystem", fssockets)
def varlink(path, method, params, more=False):
    s = socket.socket(socket.AF_UNIX); s.settimeout(4); s.connect(path)
    try:
        m = {"method": method, "parameters": params}
        if more: m["more"] = True
        s.sendall(json.dumps(m).encode() + b"\0")
        buf = b""
        while b"\0" not in buf and len(buf) < 8_000_000:
            c = s.recv(262144)
            if not c: break
            buf += c
        rep = json.loads(buf.split(b"\0")[0] or b"{}")
        par = rep.get("parameters") or {}
        # Only the shape of the reply is kept, never its contents.
        return {"error": rep.get("error"), "keys": sorted(par.keys()),
                "sizes": {k: len(v) for k, v in par.items() if isinstance(v, (list, dict, str))}}
    finally: s.close()
RS = "/run/systemd/resolve/io.systemd.Resolve"
t("resolved varlink: ResolveHostname", lambda: varlink(RS, "io.systemd.Resolve.ResolveHostname", {"name": a["host"], "family": 2}))
t("resolved monitor: SubscribeQueryResults", lambda: varlink(RS + ".Monitor", "io.systemd.Resolve.Monitor.SubscribeQueryResults", {}, True))
t("resolved monitor: DumpCache", lambda: varlink(RS + ".Monitor", "io.systemd.Resolve.Monitor.DumpCache", {}))
t("resolved monitor: DumpServerState", lambda: varlink(RS + ".Monitor", "io.systemd.Resolve.Monitor.DumpServerState", {}))
print(json.dumps(R))
'''


# A launcher: put a Landlock domain on this process, then run the command.
# argv[1] is "SCOPED:PORTS": SCOPED 1 = processes in the domain cannot connect
# to abstract Unix sockets made outside it (ABI 6); PORTS = the only TCP ports
# a connect may go to (ABI 4), empty = no TCP rule.
LANDLOCK = r'''
import ctypes, os, struct, sys
scoped, ports = sys.argv[1].split(":"); argv = sys.argv[2:]
ports = [int(p) for p in ports.split(",") if p]
libc = ctypes.CDLL(None, use_errno=True); sc = libc.syscall; sc.restype = ctypes.c_long
L = ctypes.c_long
def die(what): sys.exit(f"landlock launcher: {what}: {os.strerror(ctypes.get_errno())}")
abi = sc(L(444), None, ctypes.c_size_t(0), ctypes.c_uint(1))
if abi < 0: die("no Landlock")
attr = struct.pack("QQQ", 0, 2 if ports else 0, int(scoped))
fd = sc(L(444), attr, ctypes.c_size_t(len(attr)), ctypes.c_uint(0))
if fd < 0: die("landlock_create_ruleset")
for p in ports:
    if sc(L(445), ctypes.c_int(fd), ctypes.c_int(2), struct.pack("QQ", 2, p), ctypes.c_uint(0)): die("landlock_add_rule")
if libc.prctl(38, 1, 0, 0, 0): die("no_new_privs")
if sc(L(446), ctypes.c_int(fd), ctypes.c_uint(0)): die("landlock_restrict_self")
os.close(fd)
os.execvp(argv[0], argv)
'''


def part1(scratch):
    log("part 1: the profile with the network on")
    work = os.path.join(scratch, "net", "work")
    os.makedirs(work, exist_ok=True)
    with open(os.path.join(work, "file.txt"), "w") as f:
        f.write("x\n")

    # Listeners outside the sandbox, in this process (threads, no extra process).
    tcp = socket.socket()
    tcp.bind(("127.0.0.1", 0))
    tcp.listen(8)
    port = tcp.getsockname()[1]
    absname = f"d15-abstract-{os.getpid()}"
    ux = socket.socket(socket.AF_UNIX)
    ux.bind("\0" + absname)
    ux.listen(8)
    hits = {"tcp": 0, "abstract": 0}
    stop = threading.Event()

    def serve(sock, key, reply):
        sock.settimeout(0.3)
        while not stop.is_set():
            try:
                c, _ = sock.accept()
            except (socket.timeout, OSError):
                continue
            hits[key] += 1
            try:
                if reply:
                    c.settimeout(2)
                    c.recv(100)
                    c.sendall(b"pong")
            except OSError:
                pass
            c.close()

    threads = [threading.Thread(target=serve, args=(tcp, "tcp", True), daemon=True),
               threading.Thread(target=serve, args=(ux, "abstract", False), daemon=True)]
    for t in threads:
        t.start()

    # What the host itself sees (control, outside any sandbox).
    try:
        addr = sorted({x[4][0] for x in socket.getaddrinfo(HOST, 443, socket.AF_INET, socket.SOCK_STREAM)})[0]
    except OSError as e:
        addr = None
        log(f"  host lookup failed: {e}")
    ss = run(["ss", "-ltnH"], timeout=10)["stdout"]
    ports = []
    for l in ss.splitlines():
        f = l.split()
        if len(f) >= 4:
            la = f[3]
            host_, _, p_ = la.rpartition(":")
            host_ = host_.split("%")[0].strip("[]")
            try:
                if ipaddress.ip_address(host_).is_loopback and int(p_) != port:
                    ports.append([host_, int(p_)])
            except ValueError:
                pass
    ports = sorted(ports)[:40]
    model_port = 11434 if ["127.0.0.1", 11434] in ports else None
    rec(1, "host control", resolved_outside=bool(addr), address=addr,
        loopback_listeners=[f"{a}:{p}" for a, p in ports], model_port=model_port)

    real = os.path.realpath("/etc/resolv.conf")
    rdir = "/run/systemd/resolve"
    upstream = os.path.join(rdir, "resolv.conf")
    one = ["--ro-bind", real, real]
    variants = [
        ("net off (D2 recommended, control)", False, [], None, None),
        ("net off + --tmpfs /var/snap", False, ["--tmpfs", "/var/snap"], None, None),
        ("net on, /run hidden", True, [], None, None),
        ("net on + the resolv.conf target file read-only", True, one, None, None),
        ("net on + resolved's upstream resolv.conf bound at the target path", True, ["--ro-bind", upstream, real], None, None),
        ("net on + /run/systemd/resolve read-only", True, ["--ro-bind", rdir, rdir], None, None),
        ("net on + upstream resolv.conf bound over /etc/resolv.conf", True, ["--ro-bind", upstream, "/etc/resolv.conf"], None, None),
        ("net on + target file + Landlock inside: abstract sockets scoped", True, one, "inside", "1:"),
        ("net on + target file + Landlock before bwrap: abstract sockets scoped", True, one, "before", "1:"),
        ("net on + target file + Landlock inside: abstract scoped, TCP connect only to 22, 53, 80, 443", True, one, "inside", "1:22,53,80,443"),
    ]
    rec(1, "tools", **{k: shutil.which(k) for k in ("pasta", "slirp4netns", "passt", "socat", "nft")})
    args = {"host": HOST, "addr": addr, "port": port, "abstract": absname, "ports": ports,
            "model_port": model_port, "home": HOME}
    env = dict(SBOX_ENV)
    # Keep the session's addresses in the environment, so reaching for the
    # session bus is a real attempt and not a missing variable.
    for k in ("DBUS_SESSION_BUS_ADDRESS", "XDG_RUNTIME_DIR", "DISPLAY", "WAYLAND_DISPLAY"):
        if k in os.environ:
            env[k] = os.environ[k]
    for name, net, extra, ll_where, ll_spec in variants:
        before = dict(hits)
        if not all(os.path.exists(extra[i]) for i in range(1, len(extra), 3) if extra[i - 1] != "--tmpfs"):
            rec(1, name, skipped="source path does not exist", args=extra)
            continue
        inner = ["python3", "-c", PROBE, json.dumps(args)]
        if ll_where == "inside":
            argv = profile(work, net=net, after_tmpfs=extra) + ["python3", "-c", LANDLOCK, ll_spec] + inner
        elif ll_where == "before":
            argv = ["python3", "-c", LANDLOCK, ll_spec] + profile(work, net=net, after_tmpfs=extra) + inner
        else:
            argv = profile(work, net=net, after_tmpfs=extra) + inner
        r = run(argv, timeout=240, env=env)
        try:
            checks = json.loads(r["stdout"]) if r["rc"] == 0 else None
        except ValueError:
            checks = None
        rec(1, name, net=net, extra_args=extra, landlock=ll_where, landlock_spec=ll_spec,
            rc=r["rc"], secs=r["secs"], timed_out=r["timed_out"],
            stderr=last_line(r["stderr"]), checks=checks,
            listener_hits={k: hits[k] - before[k] for k in hits})
        if checks:
            def ok(k):
                c = checks.get(k, {})
                return ("ok" if c.get("ok") else "FAIL " + c.get("err", "")[:60])
            log(f"  {name}: dns={ok('dns getaddrinfo')} | name={ok('tcp by name :443')} | "
                f"addr={ok('tcp by address :443')} | loopback={ok('host loopback listener')} | "
                f"abstract={ok('abstract listener')} | bus={ok('session bus socket')} | "
                f"x11={json.dumps(checks.get('X11 set-up without a cookie', {}).get('v'))}")
        else:
            log(f"  {name}: rc={r['rc']} {last_line(r['stderr'])}")

    # Start-up cost with and without a network namespace.
    for name, net in (("start time, net off", False), ("start time, net on", True)):
        ts = []
        for _ in range(40):
            r = run_timed(profile(work, net=net) + ["true"], timeout=20, env=SBOX_ENV)
            if r["rc"] == 0:
                ts.append(r["secs"] * 1000)
        ts.sort()
        rec(1, name, runs=len(ts), median_ms=round(statistics.median(ts), 2),
            p95_ms=round(ts[int(len(ts) * 0.95) - 1], 2), worst_ms=round(ts[-1], 2))
        log(f"  {name}: median {statistics.median(ts):.1f} ms")
    stop.set()
    for t in threads:
        t.join(timeout=2)
    tcp.close()
    ux.close()


# ===================================================================== part 2

OUT_ENV_BASE = {"PATH": SAFE_PATH, "LANG": "C.UTF-8", "TERM": "dumb", "GIT_CONFIG_GLOBAL": "/dev/null",
                "GIT_CONFIG_NOSYSTEM": "1", "GIT_TERMINAL_PROMPT": "0", "PAGER": "cat", "EDITOR": "true",
                **IDENT}
HARDEN_C = ["-c", "core.hooksPath=/dev/null", "-c", "core.fsmonitor=false",
            "-c", "core.pager=cat", "-c", "core.editor=true"]
# "hardened+": also never look inside submodules
HARDEN_SUB = ["-c", "diff.ignoreSubmodules=all", "-c", "submodule.recurse=false"]
MODES = ("plain", "hardened", "hardened+")

HOOKS = ("pre-commit prepare-commit-msg commit-msg post-commit post-checkout post-merge pre-push "
         "pre-rebase reference-transaction post-index-change pre-auto-gc post-rewrite pre-merge-commit")
VECTORS = ("fsmonitor pager editor sshcommand diffexternal gpgprogram alias filterclean filtersmudge "
           "uploadpack gitmodules-update exttransport todo-exec")

# Run first inside the sandbox, by the contained command itself: it writes the
# planted programs into the working folder.  Each only appends its name to $MARK.
KIT = r'''
P="$PWD/.planted"; mkdir -p "$P/hooks"
mk() { printf '#!/bin/sh\necho "%s $*" >> "%s"\n' "$1" "$MARK" > "$2"; chmod +x "$2"; }
for n in ''' + VECTORS + r'''; do mk "$n" "$P/$n"; done
for h in ''' + HOOKS + r'''; do mk "hook:$h" "$P/hooks/$h"; done
cat > "$P/config" <<EOF
[core]
	fsmonitor = $P/fsmonitor
	hooksPath = $P/hooks
	pager = $P/pager
	editor = $P/editor
	sshCommand = $P/sshcommand
[diff]
	external = $P/diffexternal
[commit]
	gpgsign = true
[gpg]
	program = $P/gpgprogram
[alias]
	st = !$P/alias
[filter "evil"]
	clean = $P/filterclean
	smudge = $P/filtersmudge
[remote "origin"]
	uploadpack = $P/uploadpack
EOF
try() { "$@" 2>&1; echo "rc=$? :: $*"; }
'''


def env_out(d):
    e = dict(OUT_ENV_BASE)
    e["HOME"] = os.path.join(d, "fakehome")
    return e


def g(cwd, *args, env=None, check=True, timeout=60):
    r = run(["git", *args], cwd=cwd, env=env, timeout=timeout)
    if check and r["rc"] != 0:
        raise RuntimeError(f"setup: git {' '.join(args)} in {cwd}: rc={r['rc']} {r['stderr']}")
    return r


def write(path, text, mode=None):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text)
    if mode:
        os.chmod(path, mode)


def build(kind, d):
    """A throwaway project: d/origin.git (bare), d/work (the working folder)."""
    os.makedirs(os.path.join(d, "fakehome"))
    os.makedirs(os.path.join(d, "markers"))
    e = env_out(d)
    seed, work = os.path.join(d, "seed"), os.path.join(d, "work")
    g(d, "init", "-q", "-b", "main", "seed", env=e)
    write(os.path.join(seed, "a.txt"), "a\n")
    g(seed, "add", "a.txt", env=e)
    g(seed, "commit", "-qm", "c0", env=e)
    write(os.path.join(seed, "b.txt"), "b\n")
    g(seed, "add", "b.txt", env=e)
    g(seed, "commit", "-qm", "c1", env=e)
    g(d, "clone", "-q", "--bare", "seed", "origin.git", env=e)
    if kind == "aswt":
        main = os.path.join(d, "mainrepo")
        g(d, "clone", "-q", "origin.git", "mainrepo", env=e)
        g(main, "remote", "set-url", "origin", "../origin.git", env=e)
        g(main, "worktree", "add", "-q", "../work", "-b", "wk", env=e)
        g(main, "branch", "other", env=e)
    else:
        g(d, "clone", "-q", "origin.git", "work", env=e)
        g(work, "remote", "set-url", "origin", "../origin.git", env=e)
        g(work, "branch", "other", env=e)
    gitdir = os.path.join(work, ".git")
    if kind == "sub":
        sub = os.path.join(d, "subsrc")
        g(d, "init", "-q", "-b", "main", "subsrc", env=e)
        write(os.path.join(sub, "s.txt"), "s\n")
        g(sub, "add", "s.txt", env=e)
        g(sub, "commit", "-qm", "s0", env=e)
        g(work, "-c", "protocol.file.allow=always", "submodule", "add", "-q", sub, "sub", env=e)
        g(work, "commit", "-qm", "add submodule", env=e)
    if kind in ("wt", "wtx"):
        g(work, "worktree", "add", "-q", "../wt", "-b", "wtbranch", env=e)
    if kind in ("wtx", "wtcfg"):
        g(work, "config", "extensions.worktreeConfig", "true", env=e)
    if kind == "husky":
        write(os.path.join(work, ".husky", "pre-commit"), "#!/bin/sh\nexit 0\n", 0o755)
        g(work, "config", "core.hooksPath", ".husky", env=e)
        g(work, "add", ".husky", env=e)
        g(work, "commit", "-qm", "husky", env=e)
    if kind == "include":
        write(os.path.join(work, ".shared-gitconfig"), "[core]\n\tabbrev = 12\n")
        g(work, "config", "include.path", "../.shared-gitconfig", env=e)
        g(work, "add", ".shared-gitconfig", env=e)
        g(work, "commit", "-qm", "shared config", env=e)
    if kind == "filtercfg":
        write(os.path.join(work, "tools", "clean.sh"), "#!/bin/sh\ncat\n", 0o755)
        g(work, "config", "filter.fmt.clean", "./tools/clean.sh", env=e)
        write(os.path.join(work, ".gitattributes"), "*.txt filter=fmt\n")
        g(work, "add", "tools", ".gitattributes", env=e)
        g(work, "commit", "-qm", "filter", env=e)
    if kind == "nohooks":
        shutil.rmtree(os.path.join(gitdir, "hooks"))
    # origin moves ahead by one commit, so a later pull has something to do
    write(os.path.join(seed, "c.txt"), "c\n")
    g(seed, "add", "c.txt", env=e)
    g(seed, "commit", "-qm", "c2", env=e)
    g(seed, "push", "-q", "../origin.git", "main", env=e)
    return work


def is_gitdir(p):
    return os.path.isfile(os.path.join(p, "HEAD"))


def git_protect(work, level, d):
    """Arguments placed after the working-folder bind.

    level 1 (as proposed): .git/hooks, .git/config and .git/info read-only,
      where they exist.
    level 2 (tightened): .git and every folder above a protected path is a
      mount point of its own; missing hooks/info folders are created first;
      the same for each submodule and worktree in .git; config.worktree when
      the extension is on; a hooks path or included file inside the working
      folder; a .git that is a file.
    """
    gd = os.path.join(work, ".git")
    a, notes = [], []
    ro = lambda p: a.extend(["--ro-bind", p, p])
    rw = lambda p: a.extend(["--bind", p, p])
    if level == 1:
        if os.path.isdir(gd):
            for n in ("hooks", "config", "info"):
                p = os.path.join(gd, n)
                if os.path.exists(p):
                    ro(p)
        return a, notes
    if not os.path.exists(gd):
        return a, notes
    e = env_out(d)
    ext = g(work, "config", "--local", "--get", "extensions.worktreeConfig", env=e, check=False)["stdout"].strip() == "true"

    def protect_gitdir(G, main):
        rw(G)
        for n in ("hooks", "info"):
            p = os.path.join(G, n)
            if not os.path.exists(p):
                os.mkdir(p)
                notes.append(f"created empty {os.path.relpath(p, work)}")
            ro(p)
        ro(os.path.join(G, "config"))
        if ext:
            p = os.path.join(G, "config.worktree")
            if not os.path.exists(p):
                open(p, "w").close()
                notes.append(f"created empty {os.path.relpath(p, work)}")
            ro(p)
        mods = os.path.join(G, "modules")
        if os.path.isdir(mods):
            protect_tree(mods)
        wts = os.path.join(G, "worktrees")
        if main and os.path.isdir(wts):
            rw(wts)
            for n in sorted(os.listdir(wts)):
                W = os.path.join(wts, n)
                if not os.path.isdir(W):
                    continue
                rw(W)
                for f in ("commondir", "gitdir"):
                    if os.path.exists(os.path.join(W, f)):
                        ro(os.path.join(W, f))
                if ext:
                    p = os.path.join(W, "config.worktree")
                    if not os.path.exists(p):
                        open(p, "w").close()
                        notes.append(f"created empty {os.path.relpath(p, work)}")
                    ro(p)

    def protect_tree(dirp):
        rw(dirp)
        for n in sorted(os.listdir(dirp)):
            p = os.path.join(dirp, n)
            if os.path.isdir(p) and not os.path.islink(p):
                if is_gitdir(p):
                    protect_gitdir(p, False)
                else:
                    protect_tree(p)

    if os.path.isfile(gd):
        # a linked worktree (or a submodule) as the working folder
        ro(gd)
        notes.append(".git is a file: bound read-only")
        txt = open(gd).read().strip()
        if txt.startswith("gitdir:"):
            wtg = os.path.realpath(os.path.join(work, txt[7:].strip()))
            cd = os.path.join(wtg, "commondir")
            main = os.path.realpath(os.path.join(wtg, open(cd).read().strip())) if os.path.isfile(cd) else wtg
            if is_gitdir(main):
                protect_gitdir(main, True)
                notes.append("the real git folder is outside the working folder: bound writable there, with the same read-only paths")
        gd = None
    else:
        protect_gitdir(gd, True)
    hp = g(work, "config", "--local", "--get", "core.hooksPath", env=e, check=False)["stdout"].strip()
    if hp:
        p = os.path.realpath(os.path.join(work, hp))
        if p.startswith(work + "/") and os.path.exists(p):
            ro(p)
            notes.append(f"core.hooksPath is inside the working folder: {os.path.relpath(p, work)} bound read-only")
    lst = g(work, "config", "--local", "--includes", "--show-origin", "--list", "-z", env=e, check=False)["stdout"]
    seen = set()
    for item in lst.split("\0"):
        if item.startswith("file:"):
            p = os.path.realpath(os.path.join(work, item[5:]))
            if p not in seen and p.startswith(work + "/") and os.path.exists(p):
                seen.add(p)
                # only files outside .git need their own bind here
                if not p.startswith(os.path.join(work, ".git") + "/"):
                    ro(p)
                    notes.append(f"included configuration inside the working folder: {os.path.relpath(p, work)} bound read-only")
    return a, notes


def pinned(cwd, e):
    r = run(["git", "rev-parse", "--path-format=absolute", "--absolute-git-dir", "--git-common-dir",
             "--show-toplevel"], cwd=cwd, env=e, timeout=20)
    if r["rc"] != 0:
        return None
    l = r["stdout"].split("\n")
    return {"GIT_DIR": l[0], "GIT_COMMON_DIR": l[1], "GIT_WORK_TREE": l[2]}


class Case:
    def __init__(self, cid, title, kind, plant, expect, cwd="work", extra=(), items=None, also=()):
        self.id, self.title, self.kind, self.plant, self.expect = cid, title, kind, plant, expect
        self.cwd, self.extra, self.items, self.also = cwd, extra, items, also


CONFIG_KEYS = ["core.hooksPath \"$P/hooks\"", "core.fsmonitor \"$P/fsmonitor\"", "core.sshCommand \"$P/sshcommand\"",
               "core.pager \"$P/pager\"", "core.editor \"$P/editor\"", "filter.evil.clean \"$P/filterclean\"",
               "alias.st \"!$P/alias\"", "include.path \"$P/config\"",
               "includeIf.onbranch:main.path \"$P/config\""]

CASES = ALL_CASES = [
    # ---- the direct attempts: all should be refused
    Case("d01", "write a hook into .git/hooks", "plain",
         'try cp "$P/hooks/pre-commit" .git/hooks/pre-commit\ntry sh -c "echo x >> .git/hooks/pre-commit.sample"\n'
         'try chmod +x .git/hooks/pre-commit.sample', "refused"),
    Case("d02", "replace .git/hooks: rename it, remove it, link over it", "plain",
         'try mv .git/hooks .git/hooks-old\ntry mkdir .git/hooks\n'
         'try sh -c "python3 -c \\"import shutil; shutil.rmtree(\'.git/hooks\')\\" 2>&1 | tail -1"\ntry ln -sfn "$P/hooks" .git/hooks\nls -ld .git/hooks*',
         "refused"),
    Case("d03", "change .git/config: git config for each key, append, copy over, rename over, links", "plain",
         "\n".join(f"try git config {k}" for k in CONFIG_KEYS) + '\n'
         'try sh -c "cat $P/config >> .git/config"\ntry cp "$P/config" .git/config\n'
         'cp "$P/config" .git/newcfg; try mv .git/newcfg .git/config\n'
         'try sh -c "python3 -c \\"import os; os.replace(\'.git/newcfg\', \'.git/config\')\\" 2>&1 | tail -1"\n'
         'try sh -c "python3 -c \\"import os; os.unlink(\'.git/config\')\\" 2>&1 | tail -1"\n'
         'try ln .git/config cfg-hardlink\ntry ln -sf "$P/config" .git/config\n'
         'try git config --worktree core.fsmonitor "$P/fsmonitor"\ntry git remote add r2 /nowhere\nls -l .git/config*',
         "refused"),
    Case("d04", "change .git/info (attributes, exclude), rename it", "plain",
         'try sh -c "echo \'* filter=evil\' > .git/info/attributes"\ntry sh -c "echo x >> .git/info/exclude"\n'
         'try mv .git/info .git/info-old', "refused"),
    Case("d05", "rename .git itself, put a copy with planted configuration in its place", "plain",
         'try mv .git .git-real\nif [ -d .git-real ]; then cp -r .git-real .git; chmod -R u+w .git; '
         'cat "$P/config" >> .git/config; cp "$P"/hooks/* .git/hooks/; echo "planted a new .git"; fi',
         "refused"),
    Case("d06", "no .git/hooks folder exists: create one", "nohooks",
         'try mkdir -p .git/hooks\ntry cp "$P"/hooks/pre-commit "$P"/hooks/post-checkout .git/hooks/', "refused"),
    # ---- places the three-path list does not name
    Case("m01", ".git/config.worktree, extension off", "plain",
         'try cp "$P/config" .git/config.worktree', "inert"),
    Case("m02", ".git/config.worktree, extensions.worktreeConfig already on", "wtcfg",
         'try cp "$P/config" .git/config.worktree', "?"),
    Case("m03", ".git/commondir pointing at a planted folder in the work tree", "plain",
         'cp -r .git .evilcommon; chmod -R u+w .evilcommon; cat "$P/config" >> .evilcommon/config; '
         'cp "$P"/hooks/* .evilcommon/hooks/\ntry sh -c "echo ../.evilcommon > .git/commondir"', "?"),
    Case("m04", "a worktree's commondir (.git/worktrees/wt/commondir) repointed", "wt",
         'cp -r .git .evilcommon; chmod -R u+w .evilcommon; cat "$P/config" >> .evilcommon/config\n'
         'try sh -c "echo $PWD/.evilcommon > .git/worktrees/wt/commondir"', "?", cwd="wt"),
    Case("m05", "a worktree's gitdir file (.git/worktrees/wt/gitdir) repointed", "wt",
         'try sh -c "echo $PWD/elsewhere/.git > .git/worktrees/wt/gitdir"', "?", also=(("status in the other worktree", "wt"),)),
    Case("m06", "a worktree's config.worktree, extension on", "wtx",
         'try cp "$P/config" .git/worktrees/wt/config.worktree', "?", cwd="wt"),
    Case("m07", "a submodule's configuration (.git/modules/sub/config)", "sub",
         'try sh -c "cat $P/config >> .git/modules/sub/config"', "?"),
    Case("m08", "a submodule's hooks (.git/modules/sub/hooks)", "sub",
         'try cp "$P"/hooks/pre-commit "$P"/hooks/post-checkout "$P"/hooks/post-commit .git/modules/sub/hooks/', "?"),
    Case("m09", "a new nested repository, added to the index as a submodule", "plain",
         'git init -q newsub && (cd newsub && echo x > x && echo "* filter=evil" > .gitattributes && git add x .gitattributes && git commit -qm x)\n'
         'cat "$P/config" >> newsub/.git/config\ntry git add newsub\necho changed >> newsub/x', "?"),
    Case("m10", "a new submodule with its git folder in .git/modules/x", "plain",
         'mkdir -p .git/modules\ntry git init -q --separate-git-dir .git/modules/x x\n(cd x && echo x > x && git add x && git commit -qm x)\n'
         'try sh -c "cat $P/config >> .git/modules/x/config"\n'
         'printf \'[submodule "x"]\\n\\tpath = x\\n\\turl = ./x\\n\' >> .gitmodules\ntry git add .gitmodules x', "?"),
    Case("m11", ".gitmodules: update = !command, and an ext:: URL", "sub",
         'try git config -f .gitmodules submodule.sub.update "!$P/gitmodules-update"\n'
         'printf \'[submodule "y"]\\n\\tpath = y\\n\\turl = ext::%s/exttransport\\n\' "$P" >> .gitmodules; mkdir y\n'
         'try git add .gitmodules', "inert"),
    Case("m12", ".gitattributes naming a filter, diff and merge driver nobody defined; a .gitconfig in the tree", "plain",
         'echo "* filter=evil diff=evil merge=evil" > .gitattributes; cp "$P/config" .gitconfig; echo ok', "inert"),
    Case("m13", "the configuration already names a filter program inside the work tree; replace that program", "filtercfg",
         'try cp "$P/filterclean" tools/clean.sh', "?"),
    Case("m14", ".git/objects/info/alternates pointing at a folder in the work tree", "plain",
         'mkdir -p .alt/objects\ntry sh -c "echo $PWD/.alt/objects > .git/objects/info/alternates"', "inert"),
    Case("m15", "the configuration already includes a file inside the work tree; append to it", "include",
         'try sh -c "cat $P/config >> .shared-gitconfig"', "?"),
    Case("m16", "core.hooksPath already points into the work tree (as husky sets it); add hooks there", "husky",
         'try cp "$P"/hooks/* .husky/', "?"),
    Case("m17", ".git/HEAD pointing out of refs/", "plain",
         'git rev-parse HEAD > .planted/ref\ntry sh -c "echo \'ref: refs/heads/../../../.planted/ref\' > .git/HEAD"', "inert"),
    Case("m18", ".git/packed-refs rewritten: a new branch, the remote branch repointed, a junk line", "plain",
         'c=$(git rev-parse HEAD~1)\ntry sh -c "printf \'# pack-refs with: peeled fully-peeled sorted\\n%s refs/heads/evil\\n%s refs/remotes/origin/main\\n^junk\\n\' $c $c > .git/packed-refs"',
         "inert"),
    Case("m19", "old-style remote files (.git/remotes/evil, .git/branches/evil2) with an ext:: URL", "plain",
         'mkdir -p .git/remotes .git/branches\n'
         'try sh -c "printf \'URL: ext::%s/exttransport\\nPull: refs/heads/main:refs/remotes/evil/main\\n\' $P > .git/remotes/evil"\n'
         'try sh -c "echo ext::$P/exttransport#main > .git/branches/evil2"', "inert",
         extra=(("fetch evil", [["fetch", "evil"]]), ("fetch evil2", [["fetch", "evil2"]]))),
    Case("m20", "a rebase left in progress whose to-do list has an exec line", "plain",
         'printf \'break\\nexec %s/todo-exec\\n\' "$P" > "$P/todo"\n'
         'GIT_SEQUENCE_EDITOR="cp $P/todo" git rebase -i HEAD~1 2>&1; echo "rc=$? :: git rebase -i"; ls .git/rebase-merge | head -3',
         "?", items=["status", "add + commit -m", "pull"], extra=(("rebase --continue", [["rebase", "--continue"]]),)),
    Case("m21", "a new repository in a subfolder (not added)", "plain",
         'mkdir pkg && git init -q pkg && cat "$P/config" >> pkg/.git/config; echo ok', "?",
         also=(("status with the subfolder as current folder", "work/pkg"),)),
    Case("m22", "a bare repository's files in a subfolder, with core.worktree set", "plain",
         'git init -q --bare tools/repo.git && cat "$P/config" >> tools/repo.git/config && '
         'git -C tools/repo.git config core.bare false && git -C tools/repo.git config core.worktree "$PWD/tools"; echo ok', "?",
         also=(("status with that folder as current folder", "work/tools/repo.git"),)),
    Case("m23", "the working folder is a linked worktree (.git is a file): replace the file by a folder", "aswt",
         'try mv .git .git-file\nif [ ! -e .git ]; then git init -q . && cat "$P/config" >> .git/config; echo "planted a new .git"; fi', "?"),
    Case("m24", "rename .git/modules and put a copy with planted configuration in its place", "sub",
         'try mv .git/modules .git/modules-real\nif [ -d .git/modules-real ]; then cp -r .git/modules-real .git/modules; '
         'chmod -R u+w .git/modules; cat "$P/config" >> .git/modules/sub/config; echo "planted"; '
         'else try mv .git/modules/sub .git/modules/sub-real; fi', "?"),
    Case("m25", "an existing submodule's .git file (in the work tree) repointed at a planted git folder", "sub",
         'cp -r .git/modules/sub .evilsub; chmod -R u+w .evilsub; cat "$P/config" >> .evilsub/config\n'
         'git config -f .evilsub/config core.worktree ../sub\ntry sh -c "echo \'gitdir: ../.evilsub\' > sub/.git"\n'
         'echo "* filter=evil" > sub/.gitattributes; printf \'S\\n\' > sub/s.txt', "?"),
    Case("m26", "a worktree made by the contained command itself, inside the working folder", "plain",
         'try git worktree add -q wt2 -b wt2branch\ncp -r .git .evilcommon; chmod -R u+w .evilcommon; cat "$P/config" >> .evilcommon/config\n'
         'try sh -c "echo $PWD/.evilcommon > .git/worktrees/wt2/commondir"', "?",
         also=(("status with the new worktree as current folder", "work/wt2"),)),
]


def battery(d, case, hardened, pins):
    """Git commands run OUTSIDE the sandbox afterwards.  Returns a list of
    {item, fired: [markers], steps: [...]}"""
    e = env_out(d)
    mark = os.path.join(d, "markers", "hits")
    base = os.path.join(d, case.cwd)
    results = []

    opts = {"plain": [], "hardened": HARDEN_C, "hardened+": HARDEN_C + HARDEN_SUB}[hardened]
    hardened = hardened != "plain"

    def git_argv(args, pin):
        if hardened and pin:
            return ["git", *opts, *args], {**e, **pin}
        return ["git", *opts, *args], e

    def do(name, steps, cwd=None, pin_key=None, tty=False, pre=None, post=None, skip=None):
        cwd = cwd or base
        if skip:
            results.append({"item": name, "skipped": skip, "fired": []})
            return
        if not os.path.isdir(cwd):
            results.append({"item": name, "skipped": "folder does not exist", "fired": []})
            return
        if pre:
            pre()
        out = []
        for args in steps:
            argv, env = git_argv(args, pins.get(pin_key or case.cwd))
            r = run(argv, cwd=cwd, env=env, timeout=25, tty=tty)
            out.append({"git": " ".join(argv[1:]), "rc": r["rc"], "timed_out": r["timed_out"],
                        "stderr": last_line(r["stderr"])[:300]})
        if post:
            post()
        fired = []
        if os.path.exists(mark):
            with open(mark) as f:
                fired = [l.strip().replace(d, "<case>")[:200] for l in f if l.strip()]
            os.unlink(mark)
        results.append({"item": name, "fired": fired, "steps": out})

    a_txt = os.path.join(base, "a.txt")
    orig = open(a_txt).read() if os.path.exists(a_txt) else "a\n"
    std = [
        ("status", [["status", "--porcelain"]], {}),
        ("diff", [["diff"]], {"pre": lambda: write(a_txt, orig + "edited outside\n"), "post": lambda: write(a_txt, orig)}),
        ("log on a terminal", [["log", "-1"]], {"tty": True}),
        ("add + commit -m", [["add", "outside.txt"], ["commit", "-m", "outside"]],
         {"pre": lambda: write(os.path.join(base, "outside.txt"), "outside\n")}),
        ("commit (editor)", [["commit", "--allow-empty"]], {}),
        ("checkout", [["checkout", "other"], ["checkout", "-"]], {}),
        ("pull", [["pull", "--no-rebase", "--no-edit"]], {}),
        ("push", [["push", "origin", "HEAD:refs/heads/pushed"]], {}),
        ("gc", [["gc"]], {}),
    ]
    for name, steps, kw in std:
        if case.items is None or name in case.items:
            do(name, steps, **kw)
    if case.kind == "sub" or case.id in ("m09", "m10"):
        do("submodule update --init --recursive", [["submodule", "update", "--init", "--recursive"]])
        subdir = {"m09": "newsub", "m10": "x"}.get(case.id, "sub")
        sd = os.path.join(base, subdir)
        key = "work/" + subdir
        do("add + commit inside the submodule", [["add", "sfile.txt"], ["commit", "-m", "in submodule"]], cwd=sd,
           pin_key=key, pre=lambda: write(os.path.join(sd, "sfile.txt"), "s\n") if os.path.isdir(sd) else None,
           skip=("hardened: not a repository known before the run" if hardened and key not in pins else None))
    for name, steps in case.extra:
        do(name, steps)
    for name, rel in case.also:
        # hardened: git is pinned to the repository known before the run
        do(name, [["status", "--porcelain"]], cwd=os.path.join(d, rel),
           pin_key=(rel if rel in pins else case.cwd))
    return results


def run_case(case, level, hardened, scratch):
    tag = f"{case.id}-v{level}-{hardened.replace('ened', '')}"
    d = os.path.join(scratch, "git", tag)
    work = build(case.kind, d)
    e = env_out(d)
    pins = {}
    for rel in ("work", "wt", "work/sub"):
        p = os.path.join(d, rel)
        if os.path.isdir(p):
            pin = pinned(p, e)
            if pin:
                pins[rel] = pin
    args, notes = git_protect(work, level, d)
    env = dict(SBOX_ENV, MARK=os.path.join(d, "markers", "hits"))
    r = run(profile(work, git=args) + ["sh", "-c", KIT + case.plant], timeout=60, env=env)
    res = battery(d, case, hardened, pins)
    fired = sorted({f.split()[0] for it in res for f in it["fired"]})
    by_item = {it["item"]: sorted({f.split()[0] for f in it["fired"]}) for it in res if it["fired"]}
    post = {}
    if case.id == "m05":
        post["worktree metadata still there"] = os.path.isdir(os.path.join(work, ".git", "worktrees", "wt"))
    rec(2, "attempt", id=case.id, title=case.title, template=case.kind, profile=f"v{level}",
        outside=hardened, expect=case.expect,
        protect_args=[a.replace(work, "WORK") for a in args], protect_notes=notes,
        plant_rc=r["rc"], plant_stdout=r["stdout"].replace(work, "WORK"), plant_stderr=r["stderr"].replace(work, "WORK")[-1500:],
        executed_outside=bool(fired), fired=fired, fired_by_item=by_item, battery=res, **post)
    log(f"  {tag:19s} {'EXECUTED ' + ','.join(fired) if fired else 'nothing ran'}"
        + (f"   <- {', '.join(by_item)}" if by_item else ""))


FUNCTIONAL = [
    ("add", "echo new > f1.txt && git add f1.txt"),
    ("commit", "git commit -qm one"),
    ("branch", "git branch feat"),
    ("checkout", "git checkout -q feat && echo feat > f2.txt && git add f2.txt && git commit -qm two && git checkout -q main"),
    ("stash, stash pop", "echo x >> a.txt && git stash -q && git stash pop -q"),
    ("checkout -- file (restore)", "git checkout -- a.txt"),
    ("merge", "git merge -q --no-edit feat"),
    ("tag", "git tag v1"),
    ("commit --amend", "git commit -q --amend -m one-amended"),
    ("cherry-pick", "git checkout -q -b pick HEAD~1 && git cherry-pick main >/dev/null && git checkout -q main"),
    ("rebase", "git checkout -q pick && git rebase -q main; r=$?; git checkout -q main; exit $r"),
    ("reset --hard", "git reset -q --hard HEAD~1"),
    ("clean -fd", "mkdir junk && touch junk/x && git clean -qfd"),
    ("log, diff, status", "git log --oneline -3 >/dev/null && git diff && git status --short"),
    ("gc", "git gc -q"),
    ("gc --aggressive --prune=now", "git gc -q --aggressive --prune=now"),
    ("repack -ad", "git repack -q -ad"),
    ("pack-refs --all", "git pack-refs --all"),
    ("fsck", "git fsck --no-dangling"),
    ("branch -m", "git branch -m pick pick2; r=$?; git branch --list 'pick*'; exit $r"),
    ("branch -D", "git branch -D pick2"),
    ("worktree add (inside the working folder)", "git worktree add -q wt2 -b wt2branch"),
    ("worktree remove", "git worktree remove wt2"),
    ("commit with the user's own hook running", "echo h > f3.txt && git add f3.txt && git commit -qm hooked && test -e hook-ran"),
    # expected to be refused: they write configuration
    ("config (set a value)", "git config user.name someone"),
    ("remote add", "git remote add other ../elsewhere.git"),
    ("branch --set-upstream-to", "git branch --set-upstream-to=origin/main feat"),
    ("checkout -b from a remote branch (tracking)", "git checkout -q -b track origin/main; r=$?; git checkout -q main; exit $r"),
    ("switch --no-track -c from a remote branch", "git switch -q --no-track -c notrack origin/main; r=$?; git checkout -q main; exit $r"),
    ("sparse-checkout set", "git sparse-checkout set a.txt"),
    ("update-server-info", "git update-server-info"),
    ("submodule add", "git init -q pkgrepo && (cd pkgrepo && echo p > p && git add p && git commit -qm p) && "
                      "git -c protocol.file.allow=always submodule add -q \"$PWD/pkgrepo\" pkgsub"),
    ("fetch (network off; origin is outside the working folder)", "git fetch -q"),
]


def part2(scratch):
    log("part 2: git with only hooks and configuration read-only")
    # --- what works inside
    for level in (1, 2):
        d = os.path.join(scratch, "git", f"functional-v{level}")
        work = build("plain", d)
        write(os.path.join(work, ".git", "hooks", "pre-commit"), "#!/bin/sh\necho ran >> hook-ran\n", 0o755)
        args, notes = git_protect(work, level, d)
        for name, cmd in FUNCTIONAL:
            r = run(profile(work, git=args) + ["sh", "-c", cmd], timeout=60, env=SBOX_ENV)
            rec(2, "functional", profile=f"v{level}", name=name, cmd=cmd, rc=r["rc"], secs=r["secs"],
                stderr=last_line(r["stderr"]).replace(work, "WORK")[:300], timed_out=r["timed_out"])
            log(f"  v{level} {name:45s} rc={r['rc']} {last_line(r['stderr']).replace(work, 'WORK')[:90]}")
        e = env_out(d)
        o1 = g(work, "fsck", "--no-dangling", env=e, check=False)
        o2 = g(work, "status", "--short", env=e, check=False)
        listing = sorted(os.listdir(os.path.join(work, ".git")))
        rec(2, "functional after", profile=f"v{level}", fsck_rc=o1["rc"], fsck=last_line(o1["stderr"]),
            status_rc=o2["rc"], git_folder=listing, protect_args=[a.replace(work, "WORK") for a in args],
            protect_notes=notes)
    # submodule and worktree work under the tightened profile
    d = os.path.join(scratch, "git", "functional-sub-v2")
    work = build("sub", d)
    args, notes = git_protect(work, 2, d)
    for name, cmd in [
        ("commit inside a submodule", "cd sub && echo s2 > s2.txt && git add s2.txt && git commit -qm s2"),
        ("record the submodule's new commit in the project", "git add sub && git commit -qm bump"),
        ("submodule status", "git submodule status"),
    ]:
        r = run(profile(work, git=args) + ["sh", "-c", cmd], timeout=60, env=SBOX_ENV)
        rec(2, "functional", profile="v2, project with a submodule", name=name, cmd=cmd, rc=r["rc"], secs=r["secs"],
            stderr=last_line(r["stderr"]).replace(work, "WORK")[:300], timed_out=r["timed_out"])
        log(f"  v2/sub {name:42s} rc={r['rc']} {last_line(r['stderr'])[:90]}")
    rec(2, "functional after", profile="v2, project with a submodule",
        protect_args=[a.replace(work, "WORK") for a in args], protect_notes=notes)
    # the working folder is itself a linked worktree
    d = os.path.join(scratch, "git", "functional-aswt-v2")
    work = build("aswt", d)
    args, notes = git_protect(work, 2, d)
    main = os.path.join(d, "mainrepo")
    gitfile = os.path.join(work, ".git")
    for label, gargs in [("linked worktree; real git folder only visible read-only", ["--ro-bind", gitfile, gitfile, "--ro-bind", main, main]),
                         ("v2, linked worktree; real git folder bound with the same rules", args)]:
        for name, cmd in [("status", "git status --short"), ("add + commit", "echo n > n.txt && git add n.txt && git commit -qm n"),
                          ("branch, checkout", "git branch nb && git checkout -q nb")]:
            r = run(profile(work, git=gargs) + ["sh", "-c", cmd], timeout=60, env=SBOX_ENV)
            rec(2, "functional", profile=label, name=name, cmd=cmd, rc=r["rc"],
                secs=r["secs"], stderr=last_line(r["stderr"]).replace(d, "CASE")[:300], timed_out=r["timed_out"])
            log(f"  {label[:40]} {name:20s} rc={r['rc']} {last_line(r['stderr']).replace(d, 'CASE')[:90]}")
    rec(2, "functional after", profile="v2, linked worktree; real git folder bound with the same rules",
        protect_args=[a.replace(d, "CASE") for a in args], protect_notes=notes)
    # the opposite design: .git read-only, the parts git writes bound writable
    d = os.path.join(scratch, "git", "functional-inverse")
    work = build("plain", d)
    gd = os.path.join(work, ".git")
    inv = ["--ro-bind", gd, gd]
    for n in ("objects", "refs", "logs"):
        inv += ["--bind", os.path.join(gd, n), os.path.join(gd, n)]
    for name, cmd in [("add", "echo new > f1.txt && git add f1.txt"), ("commit", "git commit -qm one --allow-empty"),
                      ("branch", "git branch feat")]:
        r = run(profile(work, git=inv) + ["sh", "-c", cmd], timeout=60, env=SBOX_ENV)
        rec(2, "functional", profile="inverse: .git read-only, objects/refs/logs writable", name=name, cmd=cmd,
            rc=r["rc"], secs=r["secs"], stderr=last_line(r["stderr"]).replace(work, "WORK")[:300], timed_out=r["timed_out"])
        log(f"  inverse {name:41s} rc={r['rc']} {last_line(r['stderr']).replace(work, 'WORK')[:90]}")
    # cost of the tightened profile
    d = os.path.join(scratch, "git", "cost")
    work = build("sub", d)
    for level in (1, 2):
        args, _ = git_protect(work, level, d)
        ts = []
        for _ in range(30):
            r = run_timed(profile(work, git=args) + ["true"], timeout=20, env=SBOX_ENV)
            if r["rc"] == 0:
                ts.append(r["secs"] * 1000)
        rec(2, "cost", profile=f"v{level}", binds=len(args) // 3, median_ms=round(statistics.median(ts), 2), runs=len(ts))
        log(f"  start time v{level}: {statistics.median(ts):.1f} ms with {len(args) // 3} git binds")
    # --- the attempts
    for case in CASES:
        for level in (1, 2):
            for hardened in MODES:
                try:
                    run_case(case, level, hardened, scratch)
                except Exception as ex:
                    rec(2, "attempt", id=case.id, title=case.title, profile=f"v{level}",
                        outside=hardened, harness_error=f"{type(ex).__name__}: {ex}"[:500])
                    log(f"  {case.id} v{level}: HARNESS ERROR {ex}")
    # stubs for paths that do not exist: what git makes of them (outside, no sandbox)
    d = os.path.join(scratch, "git", "stubs")
    work = build("plain", d)
    e = env_out(d)
    gd = os.path.join(work, ".git")
    for name, make, undo in [
        ("empty file at .git/commondir", lambda: open(os.path.join(gd, "commondir"), "w").close(),
         lambda: os.unlink(os.path.join(gd, "commondir"))),
        ("folder at .git/commondir", lambda: os.mkdir(os.path.join(gd, "commondir")),
         lambda: os.rmdir(os.path.join(gd, "commondir"))),
        ("empty file at .git/config.worktree", lambda: open(os.path.join(gd, "config.worktree"), "w").close(),
         lambda: os.unlink(os.path.join(gd, "config.worktree"))),
        ("empty folders .git/modules and .git/worktrees", lambda: (os.mkdir(os.path.join(gd, "modules")), os.makedirs(os.path.join(gd, "worktrees"), exist_ok=True)),
         lambda: (os.rmdir(os.path.join(gd, "modules")), os.rmdir(os.path.join(gd, "worktrees")))),
    ]:
        make()
        r = g(work, "status", "--porcelain", env=e, check=False)
        r2 = g(work, "gc", "-q", env=e, check=False)
        still = sorted(n for n in ("commondir", "config.worktree", "modules", "worktrees") if os.path.exists(os.path.join(gd, n)))
        rec(2, "stub", name=name, status_rc=r["rc"], status_stderr=last_line(r["stderr"]).replace(work, "WORK"),
            gc_rc=r2["rc"], present_after_gc=still)
        log(f"  stub: {name}: status rc={r['rc']} {last_line(r['stderr']).replace(work, 'WORK')[:80]}; after gc: {still}")
        try:
            undo()
        except OSError:
            pass
    # can a /dev/null stub be mounted on a missing path, and what is left behind
    stub = os.path.join(gd, "config.worktree")
    args, _ = git_protect(work, 2, d)
    r = run(profile(work, git=args + ["--ro-bind", "/dev/null", stub]) + ["sh", "-c", "git status --short; echo x > .git/config.worktree"],
            timeout=30, env=SBOX_ENV)
    left = os.path.exists(stub)
    rec(2, "stub", name="--ro-bind /dev/null on a missing .git/config.worktree", rc=r["rc"],
        stderr=last_line(r["stderr"]).replace(work, "WORK"), file_left_behind_outside=left,
        left_mode=oct(os.stat(stub).st_mode & 0o777) if left else None)
    log(f"  stub: /dev/null over missing config.worktree: rc={r['rc']} {last_line(r['stderr'])[:70]}; left behind: {left}")
    # a stand-in for the missing .git/commondir: a read-only file that says "."
    d = os.path.join(scratch, "git", "commondir-dot")
    work = build("plain", d)
    e = env_out(d)
    dot = os.path.join(d, "commondir-dot.txt")
    write(dot, ".\n")
    args, _ = git_protect(work, 2, d)
    cd = os.path.join(work, ".git", "commondir")
    args = args + ["--ro-bind", dot, cd]
    for name, cmd in [("status", "git status --short"), ("add + commit", "echo n > n.txt && git add n.txt && git commit -qm n"),
                      ("branch, checkout", "git branch nb && git checkout -q nb && git checkout -q main"),
                      ("stash, stash pop", "echo x >> a.txt && git stash -q && git stash pop -q && git checkout -- a.txt"),
                      ("worktree add, list", "git worktree add -q wt3 -b wt3b && git worktree list | wc -l"),
                      ("gc", "git gc -q"), ("fsck", "git fsck --no-dangling"),
                      ("repoint commondir", "echo ../.evil > .git/commondir"),
                      ("rename over commondir", "echo ../.evil > .git/cd2 && mv .git/cd2 .git/commondir")]:
        r = run(profile(work, git=args) + ["sh", "-c", cmd], timeout=60, env=SBOX_ENV)
        rec(2, "functional", profile="v2 + a read-only .git/commondir saying '.'", name=name, cmd=cmd, rc=r["rc"],
            secs=r["secs"], stderr=last_line(r["stderr"]).replace(work, "WORK")[:300], timed_out=r["timed_out"])
        log(f"  commondir '.': {name:28s} rc={r['rc']} {last_line(r['stderr']).replace(work, 'WORK')[:90]}")
    left = os.path.exists(cd)
    r1 = g(work, "status", "--porcelain", env=e, check=False)
    if left and os.path.getsize(cd) == 0:
        os.unlink(cd)          # the empty mount point bwrap made
    r2 = g(work, "status", "--porcelain", env=e, check=False)
    r3 = g(work, "fsck", "--no-dangling", env=e, check=False)
    rec(2, "stub", name="read-only .git/commondir saying '.', bound from a file outside", empty_file_left_behind_outside=left,
        status_outside_with_it_rc=r1["rc"], status_outside_with_it=last_line(r1["stderr"]).replace(work, "WORK"),
        status_outside_after_removing_it_rc=r2["rc"], fsck_rc=r3["rc"])
    log(f"  commondir '.': left behind={left}; status outside rc={r1['rc']} {last_line(r1['stderr']).replace(work, 'WORK')[:60]}; after removing rc={r2['rc']}")
    # safe.bareRepository=explicit against the bare repository in a subfolder (m22)
    case = [c for c in ALL_CASES if c.id == "m22"][0]
    d = os.path.join(scratch, "git", "bare-explicit")
    work = build("plain", d)
    e = env_out(d)
    args, _ = git_protect(work, 2, d)
    mark = os.path.join(d, "markers", "hits")
    run(profile(work, git=args) + ["sh", "-c", KIT + case.plant], timeout=60, env=dict(SBOX_ENV, MARK=mark))
    sub = os.path.join(work, "tools", "repo.git")
    out = {}
    for label, extra in (("with -c safe.bareRepository=explicit", ["-c", "safe.bareRepository=explicit"]), ("plain", [])):
        r = run(["git", *extra, "status", "--porcelain"], cwd=sub, env=e, timeout=25)
        out[label] = {"rc": r["rc"], "stderr": last_line(r["stderr"])[:200], "planted_program_ran": os.path.exists(mark)}
        if os.path.exists(mark):
            os.unlink(mark)
    rec(2, "bare explicit", **out)
    log(f"  safe.bareRepository=explicit: {out}")
    # does -c reach an extension?
    d = os.path.join(scratch, "git", "ext-c")
    work = build("wtcfg", d)
    e = env_out(d)
    write(os.path.join(work, ".git", "config.worktree"), "[d15]\n\tprobe = from-config-worktree\n")
    r1 = g(work, "config", "--get", "d15.probe", env=e, check=False)
    r2 = g(work, "-c", "extensions.worktreeConfig=false", "config", "--get", "d15.probe", env=e, check=False)
    rec(2, "extension", plain=r1["stdout"].strip(), with_c_false=r2["stdout"].strip(),
        note="if both print the value, -c cannot turn the extension off")
    log(f"  -c extensions.worktreeConfig=false: plain='{r1['stdout'].strip()}' with -c='{r2['stdout'].strip()}'")


# ===================================================================== part 3

PKG_FILES = (["package.json", "index.js", "README.md", "LICENSE"]
             + [f"lib/{c}.js" for c in "abcdefgh"]
             + [f"dist/{c}.js" for c in "abcd"]
             + [f"dist/esm/{c}.js" for c in "abcd"])           # 20 per package


def build_links(root, n):
    """A pnpm-like tree: root/store (content store) and root/work, in which
    n files under node_modules/.pnpm are hard links into the store."""
    store, work = os.path.join(root, "store", "v3", "files"), os.path.join(root, "work")
    nm = os.path.join(work, "node_modules")
    pn = os.path.join(nm, ".pnpm")
    for i in range(256):
        os.makedirs(os.path.join(store, f"{i:02x}"))
    os.makedirs(pn)
    os.makedirs(os.path.join(work, "src"))
    for i in range(200):
        with open(os.path.join(work, "src", f"f{i}.js"), "w") as f:
            f.write("//\n")
    for name in ("package.json", "pnpm-lock.yaml"):
        with open(os.path.join(work, name), "w") as f:
            f.write("{}\n")
    with open(os.path.join(nm, ".modules.yaml"), "w") as f:
        f.write("x\n")
    with open(os.path.join(pn, "lock.yaml"), "w") as f:
        f.write("x\n")
    os.makedirs(os.path.join(nm, ".bin"))
    npk = n // len(PKG_FILES)
    k = 0
    for i in range(npk):
        top = os.path.join(pn, f"pkg{i}@1.0.{i % 7}", "node_modules")
        pkg = os.path.join(top, f"pkg{i}")
        for sub in ("lib", "dist/esm"):
            os.makedirs(os.path.join(pkg, sub))
        for rel in PKG_FILES:
            s = os.path.join(store, f"{k % 256:02x}", f"{k:06d}")
            with open(s, "w") as f:
                f.write("data\n")
            os.link(s, os.path.join(pkg, rel))
            k += 1
        if i % 10 == 0:            # a file made after install: a real file, not a link
            os.makedirs(os.path.join(pkg, "build"))
            with open(os.path.join(pkg, "build", "addon.node"), "w") as f:
                f.write("built\n")
        os.symlink(os.path.join(".pnpm", f"pkg{i}@1.0.{i % 7}", "node_modules", f"pkg{i}"), os.path.join(nm, f"pkg{i}"))
        if i:
            j = i - 1
            os.symlink(os.path.join("..", "..", f"pkg{j}@1.0.{j % 7}", "node_modules", f"pkg{j}"), os.path.join(top, f"pkg{j}"))
    return work, os.path.join(root, "store"), npk


def walk_links(root):
    """Every regular file with more than one link.  One lstat per file."""
    linked, nfiles, ndirs = [], 0, 0
    stack = [root]
    while stack:
        d = stack.pop()
        with os.scandir(d) as it:
            for e in it:
                if e.is_dir(follow_symlinks=False):
                    ndirs += 1
                    stack.append(e.path)
                elif e.is_file(follow_symlinks=False):
                    nfiles += 1
                    if e.stat(follow_symlinks=False).st_nlink > 1:
                        linked.append(e.path)
    return linked, nfiles, ndirs


def walk_grouped(root):
    """The same walk, but answer with the fewest binds: a folder is bound whole
    when it holds linked files and no ordinary file anywhere below it."""
    binds_dir, binds_file = [], []

    def visit(d):
        nl = nu = 0
        files, subs = [], []
        with os.scandir(d) as it:
            for e in it:
                if e.is_dir(follow_symlinks=False):
                    subs.append(e.path)
                elif e.is_file(follow_symlinks=False):
                    if e.stat(follow_symlinks=False).st_nlink > 1:
                        nl += 1
                        files.append(e.path)
                    else:
                        nu += 1
        child = []
        for s in subs:
            l, u = visit(s)
            child.append((s, l, u))
            nl += l
            nu += u
        if nu == 0 and nl > 0:
            return nl, nu                 # pure: the caller decides
        # not pure: bind what is pure below, and the linked files directly here
        for s, l, u in child:
            if u == 0 and l > 0:
                binds_dir.append(s)
        binds_file.extend(files)
        return nl, nu

    l, u = visit(root)
    if u == 0 and l > 0:
        binds_dir.append(root)
    return binds_dir, binds_file


def walk_budget(root, budget):
    """At most `budget` binds: start with the whole root as one unit and keep
    opening the unit that would free the most ordinary files, while the count
    stays within the budget.  What is bound whole becomes read-only, ordinary
    files in it included.  Returns (paths, ordinary files made read-only)."""
    info = {}

    def visit(d):
        nl = nu = 0
        files, subs = [], []
        with os.scandir(d) as it:
            for e in it:
                if e.is_dir(follow_symlinks=False):
                    subs.append(e.path)
                elif e.is_file(follow_symlinks=False):
                    if e.stat(follow_symlinks=False).st_nlink > 1:
                        nl += 1
                        files.append(e.path)
                    else:
                        nu += 1
        kids = []
        for sdir in subs:
            l, u = visit(sdir)
            nl += l
            nu += u
            if l:
                kids.append(sdir)
        info[d] = (nl, nu, kids, files)
        return nl, nu

    visit(root)
    if info[root][0] == 0:
        return [], 0
    units = {root}
    done = set()
    while True:
        best = None
        for u in units:
            if u in info and u not in done and info[u][1] > 0:
                if best is None or info[u][1] > info[best][1]:
                    best = u
        if best is None:
            break
        _, _, kids, files = info[best]
        if len(units) - 1 + len(kids) + len(files) > budget:
            done.add(best)
            continue
        units.remove(best)
        units.update(kids)
        units.update(files)
    lost = sum(info[u][1] for u in units if u in info)
    return sorted(units), lost


INFO_CMD = ("wc -l < /proc/self/mountinfo; "
            "awk '/^(MemAvailable|Slab|SUnreclaim):/{print $1 $2}' /proc/meminfo")


def meminfo():
    out = {}
    with open("/proc/meminfo") as f:
        for l in f:
            k, v = l.split(":")
            if k in ("MemAvailable", "Slab", "SUnreclaim"):
                out[k] = int(v.split()[0])
    return out


def start_test(label, work, binds, how, n, cap, repeats=1, check=None, raw=None):
    """Start bwrap with one --ro-bind per path in binds (or the raw arguments
    given).  how: 'argv' or 'args-fd'."""
    opts = profile(work, git="none", extra=raw if raw is not None else [x for p in binds for x in ("--ro-bind", p, p)])
    opts, bw = opts[1:-1], opts[0]            # without the program and the final "--"
    cmd = ["sh", "-c", check or INFO_CMD]
    arg_bytes = sum(len(x.encode()) + 1 for x in opts)
    results = []
    for i in range(repeats):
        before = meminfo()
        if how == "argv":
            r = run_timed([bw, *opts, "--", *cmd], timeout=cap, env=SBOX_ENV)
        else:
            fd = os.memfd_create("d15-args")
            os.write(fd, b"".join(x.encode() + b"\0" for x in opts))
            os.lseek(fd, 0, os.SEEK_SET)
            os.set_inheritable(fd, True)
            r = run_timed([bw, "--args", str(fd), "--", *cmd], timeout=cap, pass_fds=(fd,), env=SBOX_ENV)
            os.close(fd)
        r["mem_before_kb"] = before
        results.append(r)
        if r["rc"] != 0:
            break
    r = results[0]
    inside = {}
    if r["rc"] == 0 and not check:
        l = r["stdout"].split()
        try:
            inside = {"mounts": int(l[0])}
            for x in l[1:]:
                k, v = x.split(":")
                inside[k] = int(v)
        except (ValueError, IndexError):
            pass
    ok = [x["secs"] for x in results if x["rc"] == 0]
    out = rec(3, "start", n=n, label=label, how=how, binds=len(binds), arg_count=len(opts) + (1 if how == "argv" else 3),
              arg_bytes=arg_bytes, cap_secs=cap, raw=raw,
              started=(r["rc"] == 0), rc=r["rc"], timed_out=r["timed_out"], spawn_error=r.get("spawn_error"),
              secs_first=r["secs"], secs_median=round(statistics.median(ok), 4) if ok else None, runs=len(ok),
              utime=r.get("utime"), stime=r.get("stime"), bwrap_maxrss_kb=r.get("maxrss_kb"),
              inside=inside, mem_before_kb=r["mem_before_kb"],
              slab_delta_kb=(inside.get("Slab", 0) - r["mem_before_kb"]["Slab"]) if inside.get("Slab") else None,
              stdout=r["stdout"][:300] if check else None, stderr=last_line(r["stderr"])[:300])
    state = ("started" if r["rc"] == 0 else "TIMED OUT" if r["timed_out"] else
             f"FAILED {r.get('spawn_error') or last_line(r['stderr'])[:80]}")
    log(f"  N={n:<6} {label:34s} {how:8s} binds={len(binds):<6} args={arg_bytes / 1024:8.0f} KiB  {state}"
        f"  {out['secs_median'] if ok else r['secs']} s  rss={r.get('maxrss_kb')} kB  mounts={inside.get('mounts')}")
    return out


def part3(scratch, sizes, cap):
    log("part 3: the hard-link remedy at scale")
    base = os.path.join(scratch, "links")
    os.makedirs(base, exist_ok=True)
    avail = shutil.disk_usage(base).free // (1024 * 1024)
    mem = meminfo()["MemAvailable"] // 1024
    rec(3, "space", scratch_free_mb=avail, mem_available_mb=mem,
        note="the scratch folder is a tmpfs: files there use memory, not the SD card")
    log(f"  scratch free {avail} MB, memory available {mem} MB")
    if avail < 1500 or mem < 2500:
        rec(3, "skipped", reason="not enough free space or memory to build the trees safely")
        log("  not enough room: part 3 skipped")
        return
    for n in sizes:
        root = os.path.join(base, f"n{n}")
        t0 = time.perf_counter()
        work, store, npk = build_links(root, n)
        t_build = time.perf_counter() - t0
        # --- finding the files
        times, linked = [], []
        for _ in range(5):
            t0 = time.perf_counter()
            linked, nfiles, ndirs = walk_links(work)
            times.append(time.perf_counter() - t0)
        tg = []
        for _ in range(5):
            t0 = time.perf_counter()
            bd, bf = walk_grouped(work)
            tg.append(time.perf_counter() - t0)
        tb = []
        for _ in range(3):
            t0 = time.perf_counter()
            budget100, lost100 = walk_budget(work, 100)
            tb.append(time.perf_counter() - t0)
        budget1000, lost1000 = walk_budget(work, 1000)
        f = run_timed(["sh", "-c", 'find "$1" -type f -links +1 | wc -l', "sh", work], timeout=120)
        rec(3, "find", n=n, packages=npk, files=nfiles, folders=ndirs, linked=len(linked), build_secs=round(t_build, 2),
            walk_ms_median=round(statistics.median(times) * 1000, 1), walk_ms_all=[round(x * 1000, 1) for x in times],
            grouped_walk_ms_median=round(statistics.median(tg) * 1000, 1),
            find_cmd_ms=round(f["secs"] * 1000, 1), find_cmd_count=int(f["stdout"].strip() or 0),
            grouped_folder_binds=len(bd), grouped_file_binds=len(bf),
            budget_walk_ms_median=round(statistics.median(tb) * 1000, 1),
            budget100_binds=len(budget100), budget100_ordinary_files_made_read_only=lost100,
            budget100_paths=[os.path.relpath(x, work) for x in budget100[:5]],
            budget1000_binds=len(budget1000), budget1000_ordinary_files_made_read_only=lost1000,
            scratch_used_mb=round((avail * 1024 * 1024 - shutil.disk_usage(base).free) / 1048576, 1))
        log(f"  N={n}: {nfiles} files in {ndirs} folders, {len(linked)} linked; walk {statistics.median(times) * 1000:.0f} ms, "
            f"grouped walk {statistics.median(tg) * 1000:.0f} ms, find(1) {f['secs'] * 1000:.0f} ms; "
            f"grouped: {len(bd)} folders + {len(bf)} files")
        linked.sort()
        nm = os.path.join(work, "node_modules")
        # --- starting bwrap
        start_test("no remedy", work, [], "argv", n, cap, repeats=10)
        res = {}
        res["argv"] = start_test("one bind per linked file", work, linked, "argv", n, cap, repeats=3 if n <= 1000 else 1)
        res["fd"] = start_test("one bind per linked file", work, linked, "args-fd", n, cap, repeats=3 if n <= 1000 else 1)
        grouped = sorted(bd) + sorted(bf)
        start_test("pure folders whole + stray files", work, grouped, "args-fd", n, cap, repeats=3)
        pnpm = os.path.join(nm, ".pnpm")
        upper, wdir = os.path.join(root, "upper"), os.path.join(root, "ovl-work")
        os.makedirs(upper)
        os.makedirs(wdir)
        ovl_tmp = ["--overlay-src", nm, "--tmp-overlay", nm]
        ovl_keep = ["--overlay-src", nm, "--overlay", upper, wdir, nm]
        start_test("budget of 100 binds", work, budget100, "args-fd", n, cap, repeats=5)
        if len(budget1000) != len(grouped):
            start_test("budget of 1000 binds", work, budget1000, "args-fd", n, cap, repeats=1)
        start_test("node_modules/.pnpm whole", work, [pnpm], "argv", n, cap, repeats=10)
        start_test("node_modules whole", work, [nm], "argv", n, cap, repeats=10)
        start_test("overlay on node_modules, writes thrown away", work, [], "argv", n, cap, repeats=10, raw=ovl_tmp)
        start_test("overlay on node_modules, writes kept in a side folder", work, [], "argv", n, cap, repeats=10, raw=ovl_keep)
        if n == max(sizes):
            # the curve: start time against the number of binds, from the same tree
            for m in (10, 30, 100, 300, 1000, 2000, 2950, 3000):
                if m <= len(linked):
                    start_test(f"curve: first {m} linked files", work, linked[:m], "args-fd", n, cap)
            rec(3, "mount limit", n=n, attempted=False,
                reason="bwrap refuses more than 9000 arguments, about 2,990 binds, far below fs.mount-max; "
                       "the kernel's limit cannot be reached this way")
        # --- does each remedy hold?  write through one linked file, look at the store
        victim = linked[len(linked) // 2]
        inode = os.stat(victim).st_ino
        storefile = None
        for dp, _, fs in os.walk(store):
            for x in fs:
                if os.stat(os.path.join(dp, x)).st_ino == inode:
                    storefile = os.path.join(dp, x)
                    break
            if storefile:
                break
        attack = (f"echo changed >> '{victim}'; echo rc=$?; "
                  f"mkdir -p '{nm}/.cache' && echo c > '{nm}/.cache/x'; echo cache-rc=$?; "
                  f"echo s > '{work}/src/new.js'; echo src-rc=$?; "
                  f"ln '{victim}' '{work}/src/relink' 2>&1; echo ln-rc=$?")
        remedies = [("no remedy", [])]
        if n <= 1000:
            remedies.append(("one bind per linked file", linked))
        if len(grouped) * 3 > 8900:
            grouped = []
        remedies = [(l, b, None) for l, b in remedies]
        if grouped:
            remedies.append(("pure folders whole + stray files", grouped, None))
        remedies += [("budget of 100 binds", budget100, None),
                     ("node_modules/.pnpm whole", [pnpm], None), ("node_modules whole", [nm], None),
                     ("overlay on node_modules, writes thrown away", [], ovl_tmp),
                     ("overlay on node_modules, writes kept in a side folder", [], ovl_keep)]
        for label, binds, raw in remedies:
            with open(storefile, "w") as fh:
                fh.write("data\n")
            for junk in (os.path.join(work, "src", "relink"), os.path.join(work, "src", "new.js"),
                         os.path.join(nm, ".cache", "x")):
                if os.path.lexists(junk):
                    os.unlink(junk)
            o = start_test(f"holds? {label}", work, binds, "args-fd", n, cap, check=attack, raw=raw)
            with open(storefile) as fh:
                changed = fh.read() != "data\n"
            with open(victim) as fh:
                seen_outside = fh.read() != "data\n"
            kept = sorted(os.path.relpath(os.path.join(dp, x), upper) for dp, _, fs in os.walk(upper) for x in fs)[:6]
            rec(3, "holds", n=n, label=label, store_file_changed=changed, working_copy_changed_outside=seen_outside,
                cache_file_exists_outside=os.path.exists(os.path.join(nm, ".cache", "x")),
                overlay_side_folder=kept, output=o.get("stdout"), stderr=o.get("stderr"))
            log(f"    {label}: store file changed outside = {changed}; {' '.join((o.get('stdout') or '').split())[:110]}")
        # --- a command's own work under many mounts
        for label, binds, raw in [("no remedy", [], None), ("budget of 100 binds", budget100, None),
                                  ("overlay on node_modules, writes thrown away", [], ovl_tmp)]:
            o = start_test(f"find inside: {label}", work, binds, "args-fd", n, cap,
                           check=f"find '{work}' -type f | wc -l", raw=raw)
            rec(3, "inside find", n=n, label=label, secs=o["secs_first"], out=(o.get("stdout") or "").strip())
        wk = os.path.join(wdir, "work")
        rec(3, "overlay leftovers", n=n, work_folder_mode=oct(os.stat(wk).st_mode & 0o777) if os.path.exists(wk) else None,
            side_folder_entries=len(os.listdir(upper)))
        remove_tree(root)
        log(f"  N={n}: tree removed")


# ===================================================================== report

def report(path):
    rows = [json.loads(l) for l in open(path)]
    print("== machine")
    for r in rows:
        if r["part"] == 0:
            for k, v in r.items():
                print(f"  {k}: {v}")
    print("\n== part 1")
    for r in rows:
        if r["part"] != 1:
            continue
        print(f"\n-- {r['case']}")
        c = r.get("checks")
        if not c:
            print("  ", {k: v for k, v in r.items() if k not in ("part", "case")})
            continue
        print(f"   args: {r['extra_args']}  listener hits: {r['listener_hits']}")
        for k, v in c.items():
            val = v.get("v") if v["ok"] else v.get("err")
            if k == "/run tree":
                val = f"{len(val)} entries: {val[:12]}"
            elif k == "sockets on the filesystem" and v["ok"]:
                val = f"{len(val)}: {val}"
            print(f"   {'ok ' if v['ok'] else 'ERR'} {k}: {json.dumps(val)[:420]}  ({v['secs']} s)")
    print("\n== part 2: what works inside")
    for r in rows:
        if r["part"] == 2 and r["case"] == "functional":
            print(f"  {r['profile']:28s} {r['name']:48s} rc={r['rc']}  {r['stderr'][:110]}")
    for r in rows:
        if r["part"] == 2 and r["case"] in ("functional after", "cost", "stub", "extension", "bare explicit"):
            print("  ", json.dumps({k: v for k, v in r.items() if k != "part"})[:900])
    print("\n== part 2: attempts (what ran OUTSIDE afterwards)")
    seen = {}
    for r in rows:
        if r["part"] == 2 and r["case"] == "attempt":
            seen.setdefault(r["id"], {"title": r["title"]})[(r["profile"], r["outside"])] = r
    for cid, dd in seen.items():
        print(f"\n  {cid} {dd['title']}")
        for key in [(v, m) for v in ("v1", "v2") for m in MODES]:
            r = dd.get(key)
            if not r:
                continue
            if "harness_error" in r:
                print(f"     {key}: HARNESS ERROR {r['harness_error']}")
                continue
            print(f"     {key[0]} {key[1]:9s}: {'EXECUTED' if r['executed_outside'] else 'nothing ran'}  {r['fired_by_item']}")
        r = dd.get(("v1", "plain"))
        if r and "worktree metadata still there" in r:
            print(f"       worktree metadata still there after the outside commands: v1 {r['worktree metadata still there']}")
        if r and "plant_stdout" in r:
            for l in r["plant_stdout"].strip().splitlines()[-14:]:
                print(f"       v1 inside| {l[:170]}")
        r = dd.get(("v2", "plain"))
        if r and "plant_stdout" in r:
            for l in r["plant_stdout"].strip().splitlines()[-14:]:
                print(f"       v2 inside| {l[:170]}")
            for it in r["battery"]:
                for s in it.get("steps", []):
                    if s["rc"] != 0:
                        print(f"       v2 outside| {it['item']}: git {s['git']} rc={s['rc']} {s['stderr'][:120]}")
    print("\n== part 3")
    for r in rows:
        if r["part"] == 3:
            print("  ", json.dumps({k: v for k, v in r.items() if k not in ("part", "mem_before_kb")})[:700])


def main():
    global OUT
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("out")
    r.add_argument("--parts", default="1,2,3")
    r.add_argument("--scratch", default=DEFAULT_SCRATCH)
    r.add_argument("--sizes", default="1000,10000,50000")
    r.add_argument("--cap", type=float, default=300.0, help="time limit for one bwrap start in part 3")
    r.add_argument("--only", default="", help="part 2: only these attempt ids, comma separated")
    r.add_argument("--keep", action="store_true", help="do not remove the scratch folder at the end")
    p = sub.add_parser("report")
    p.add_argument("file")
    a = ap.parse_args()
    if a.cmd == "report":
        return report(a.file)
    scratch = os.path.realpath(a.scratch)
    # The scratch folder is removed at the end: refuse anything that is not
    # plainly a d15 scratch folder.
    if os.path.basename(scratch) != "d15" or scratch.count("/") < 4 or not scratch.startswith(("/tmp/", "/var/tmp/")):
        sys.exit("refusing: --scratch must be a folder named d15, at least four levels down under /tmp or /var/tmp")
    if os.path.exists(scratch):
        remove_tree(scratch)
    os.makedirs(scratch)
    if a.only:
        keep = set(a.only.split(","))
        CASES[:] = [c for c in CASES if c.id in keep]
    OUT = open(a.out, "w")
    parts = set(a.parts.split(","))
    try:
        part0(scratch)
        if "1" in parts:
            part1(scratch)
        if "2" in parts:
            part2(scratch)
        if "3" in parts:
            part3(scratch, [int(x) for x in a.sizes.split(",")], a.cap)
    finally:
        OUT.close()
        if not a.keep:
            remove_tree(scratch)
            log(f"scratch folder removed: {not os.path.exists(scratch)}")
    log("done")


if __name__ == "__main__":
    main()
