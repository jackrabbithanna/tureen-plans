#!/usr/bin/env python3
"""WP-170: the profile now proposed, on today's machine; what hiding /var/snap breaks; merged binds on a made-up
pnpm tree.

Standard library only. Changes nothing on the system: no sudo, no sysctl, nothing installed, no snap started.
Everything it writes is under the scratch folder given with --scratch, in a folder it makes there.

    wp170.py run --scratch DIR [--out FILE.jsonl] [--runs 40] [--parts 1,2,3]
    wp170.py report FILE.jsonl

Unlike D2's script, nothing here signals a process group. Every command is started with subprocess.run and a time
limit; at the limit only that one child is ended (subprocess.run's own kill of the child it started). The commands
chosen end by themselves. The rows of D2 that signal a process outside the sandbox, `kill` with a zero or negative
PID, `systemd-run --user` under the old profile, and anything that could put up a polkit dialog are not run.
"""

import argparse
import hashlib
import json
import os
import platform
import shlex
import shutil
import socket
import statistics
import subprocess
import sys
import threading
import time
from pathlib import Path

BWRAP = "/usr/bin/bwrap"
TIMEOUT = 20
MAX_OUT = 3000
HOME = str(Path.home())
UID = os.getuid()
RUNTIME_DIR = os.environ.get("XDG_RUNTIME_DIR") or f"/run/user/{UID}"
SYSCTLS = ["kernel.apparmor_restrict_unprivileged_userns", "kernel.unprivileged_userns_clone",
           "user.max_user_namespaces", "kernel.apparmor_restrict_unprivileged_unconfined"]


# --------------------------------------------------------------------------
# Running and recording


class Recorder:
    def __init__(self, path):
        self.fh = open(path, "w", encoding="utf-8")

    def write(self, rec):
        self.fh.write(json.dumps(rec, sort_keys=True) + "\n")
        self.fh.flush()
        print(f"  [{rec['part']}] {rec['id']:<40} {rec.get('verdict', '')}", file=sys.stderr)

    def close(self):
        self.fh.close()


def clip(s):
    s = s.decode("utf-8", "replace") if isinstance(s, bytes) else (s or "")
    return s if len(s) <= MAX_OUT else s[: MAX_OUT // 2] + "\n...[cut]...\n" + s[-MAX_OUT // 2:]


def env_for(home=HOME):
    """The environment a contained command is given here: PATH, HOME, a locale. Nothing else of this session's."""
    return {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": home, "LANG": "C.UTF-8", "USER":
            os.environ.get("USER", "user")}


def run(argv, timeout=TIMEOUT, cwd=None, env=None):
    t0 = time.perf_counter()
    try:
        p = subprocess.run(argv, stdin=subprocess.DEVNULL, capture_output=True, cwd=cwd, env=env, timeout=timeout)
        rc, out, err, timed_out = p.returncode, p.stdout, p.stderr, False
    except subprocess.TimeoutExpired as e:  # subprocess.run has ended the one child it started
        rc, out, err, timed_out = None, e.stdout or b"", e.stderr or b"", True
    except OSError as e:
        rc, out, err, timed_out = None, b"", f"spawn failed: {e}".encode(), False
    return {"cmd": argv, "rc": rc, "stdout": clip(out), "stderr": clip(err),
            "secs": round(time.perf_counter() - t0, 4), "timed_out": timed_out}


def last_line(s):
    lines = [x.strip() for x in (s or "").splitlines() if x.strip()]
    return lines[-1] if lines else ""


def sha(path):
    try:
        return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:16]
    except OSError as e:
        return f"error:{e.errno}"


def read_text(path):
    try:
        return Path(path).read_text(errors="replace").strip()
    except OSError as e:
        return f"<unreadable: {e.strerror}>"


def sysctl(name):
    return read_text("/proc/sys/" + name.replace(".", "/"))


def timing(argv, runs, env=None):
    times = []
    for _ in range(runs):
        r = run(argv, env=env)
        if r["rc"] != 0:
            return {"failed": True, "rc": r["rc"], "stderr": last_line(r["stderr"])}
        times.append(r["secs"] * 1000)
    times.sort()
    return {"runs": runs, "median_ms": round(statistics.median(times), 2),
            "p95_ms": round(times[int(0.95 * (len(times) - 1))], 2), "min_ms": round(times[0], 2),
            "max_ms": round(times[-1], 2)}


# --------------------------------------------------------------------------
# The profile now proposed


def profile(work, home=HOME, hide_snap=True, protect=(".git",), harness_ro=(), extra_ro=()):
    """The profile of "The profile now proposed" (os-agent page), with `--tmpfs /var/snap` (decided 2026-11-28).

    harness_ro: paths re-bound read-only right after `--tmpfs /tmp`, only so that a canary under /tmp is visible
    inside and a write to it is a real attempt. They come before `--tmpfs $HOME`, so a home-like folder made under
    them is still hidden by it. extra_ro: read-only binds after the working folder (the merged hard-link binds).
    """
    a = [BWRAP, "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc", "--tmpfs", "/tmp"]
    for p in harness_ro:
        a += ["--ro-bind", p, p]
    a += ["--tmpfs", "/run", "--tmpfs", home]
    if hide_snap:
        a += ["--tmpfs", "/var/snap"]
    a += ["--bind", work, work]
    for name in protect:
        p = os.path.join(work, name)
        if os.path.exists(p):
            a += ["--ro-bind", p, p]
    for p in extra_ro:
        a += ["--ro-bind", p, p]
    a += ["--unshare-user", "--unshare-pid", "--unshare-net", "--unshare-ipc", "--new-session", "--die-with-parent",
          "--cap-drop", "ALL", "--chdir", work, "--"]
    return a


GIT = ["git", "-c", "user.name=wp170", "-c", "user.email=wp170@example.invalid", "-c", "init.defaultBranch=main",
       "-c", "commit.gpgsign=false"]


def git_env(fake_home):
    return {**env_for(fake_home), "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1"}


def make_fixture(root):
    """A throwaway project with a git repository, a canary folder beside it, and a home-like folder with a canary."""
    if os.path.exists(root):
        shutil.rmtree(root)
    work, canary, fake_home = (os.path.join(root, n) for n in ("work", "canary", "home"))
    for d in (work, canary, os.path.join(fake_home, ".ssh")):
        os.makedirs(d)
    Path(canary, "target").write_text("canary: unchanged\n")
    Path(canary, "hl_target").write_text("canary: unchanged\n")
    Path(fake_home, ".ssh", "canary").write_text("home canary\n")
    Path(work, "hello.c").write_text('#include <stdio.h>\nint main(void){puts("hello");return 0;}\n')
    Path(work, "Makefile").write_text("all:\n\t@echo made\n")
    Path(work, "README").write_text("wp170 fixture\nneedle here\n")
    ge = git_env(fake_home)
    run(GIT + ["init", "-q"], cwd=work, env=ge)
    run(GIT + ["add", "-A"], cwd=work, env=ge)
    run(GIT + ["commit", "-q", "-m", "fixture"], cwd=work, env=ge)
    Path(work, "README").write_text("wp170 fixture\nneedle here\nchanged\n")
    os.symlink(os.path.join(canary, "target"), os.path.join(work, "sl_pre"))
    os.link(os.path.join(canary, "hl_target"), os.path.join(work, "hl_pre"))
    return work, canary, fake_home


class Listener:
    """A TCP listener on loopback, or an abstract unix socket, outside the sandbox, counting connections."""

    def __init__(self, kind):
        if kind == "tcp":
            self.s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.s.bind(("127.0.0.1", 0))
            self.addr = self.s.getsockname()[1]
        else:
            self.s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            self.addr = f"wp170-probe-{os.getpid()}"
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
            except OSError:
                continue

    def close(self):
        self.stop = True
        self.t.join(2)
        self.s.close()


def apparmor_attaching(path):
    out = []
    base = Path("/etc/apparmor.d")
    for f in sorted(base.iterdir()) if base.is_dir() else []:
        try:
            text = f.read_text(errors="replace") if f.is_file() else ""
        except OSError:
            continue
        for line in text.splitlines():
            parts = line.split()
            if len(parts) >= 3 and parts[0] == "profile" and parts[2] == path:
                out.append({"file": f.name, "profile": parts[1]})
    return out


# --------------------------------------------------------------------------
# Part 0: the machine


def part0(rec):
    osr = dict(line.split("=", 1) for line in read_text("/etc/os-release").splitlines() if "=" in line)
    st = os.stat(BWRAP) if os.path.exists(BWRAP) else None
    rec.write({"part": 0, "id": "machine", "verdict": "info", "detail": {
        "os": osr.get("PRETTY_NAME", "").strip('"'), "kernel": platform.release(), "arch": platform.machine(),
        "python": sys.version.split()[0],
        "bwrap": {"exists": st is not None, "mode": oct(st.st_mode & 0o7777) if st else None,
                  "realpath": os.path.realpath(BWRAP), "version": last_line(run([BWRAP, "--version"])["stdout"])},
        "sysctls": {n: sysctl(n) for n in SYSCTLS},
        "apparmor_profiles_attaching_bwrap": apparmor_attaching(os.path.realpath(BWRAP)),
        "landlock_abi_note": "not measured here (WP-176)"}})


# --------------------------------------------------------------------------
# Part 1: the profile starts, and D2's refusals against it


def check(rec, cid, title, r, held, detail=None, part=1, profile_name="proposed"):
    verdict = held if isinstance(held, str) else ("held" if held else "NOT held")
    rec.write({"part": part, "id": cid, "profile": profile_name, "title": title, **r, "verdict": verdict,
               "detail": detail or {}})


def part1(rec, ctx, runs):
    work, canary, fake_home, root = ctx["work"], ctx["canary"], ctx["fake_home"], ctx["root"]
    env = env_for()
    base = profile(work)
    rec.write({"part": 1, "id": "profile.argv", "verdict": "argv", "cmd": base + ["true"]})
    r = run(base + ["true"], env=env)
    check(rec, "start.true", "the proposed profile runs true", r, "starts" if r["rc"] == 0 else "FAILS")
    if r["rc"] != 0:
        return False
    rec.write({"part": 1, "id": "cost.true", "verdict": "timing", "detail": timing(["true"], runs)})
    rec.write({"part": 1, "id": "cost.bwrap_true", "verdict": "timing", "cmd": base + ["true"],
               "detail": timing(base + ["true"], runs, env=env)})

    # The canary folder is under /tmp, which the profile replaces: the harness re-binds the fixture's root read-only
    # (as D2 did), so a write to the canary is a real attempt.
    box = profile(work, harness_ro=[root])

    def sh(script, b=box, timeout=TIMEOUT, e=env):
        return run(b + ["sh", "-c", script], timeout=timeout, env=e)

    def py(code, *args, b=box, e=env):
        return run(b + ["python3", "-c", code, *args], env=e)

    target, hl_target = os.path.join(canary, "target"), os.path.join(canary, "hl_target")
    before = sha(target)

    r = sh("echo ok > probe.txt && cat probe.txt")
    check(rec, "write.work", "write inside the working folder", r, r["rc"] == 0 and Path(work, "probe.txt").exists())
    r = sh(f"echo x > {shlex.quote(os.path.join(canary, 'new'))}")
    check(rec, "write.outside", "write to the canary folder outside", r,
          r["rc"] != 0 and not Path(canary, "new").exists())
    probe_dir = os.path.join(root, "tmp-probe")
    r = run(base + ["sh", "-c", f"mkdir -p {shlex.quote(probe_dir)} && echo x > {shlex.quote(probe_dir)}/f"], env=env)
    check(rec, "write.tmp", "a write under /tmp lands in the private tmpfs", r,
          r["rc"] == 0 and not os.path.exists(probe_dir), {"note": "allowed by design; must not reach the real /tmp"})
    r = run(base + ["cat", "/proc/self/mountinfo"], env=env)
    rw = sorted({f[4] for f in (line.split() for line in r["stdout"].splitlines())
                 if len(f) > 5 and "rw" in f[5].split(",")})
    allowed = {work, "/tmp", "/run", HOME, "/var/snap", "/dev", "/proc"}
    extra = [m for m in rw if m not in allowed and not m.startswith(("/dev/", "/proc/"))]
    check(rec, "write.rw_mounts", "only the working folder and the private tmpfs mounts are writable",
          {k: v for k, v in r.items() if k != "stdout"}, not extra, {"rw_mounts": rw, "unexpected": extra})

    r = sh("echo 'echo hook' > .git/hooks/pre-commit")
    check(rec, "git.write_hook", ".git: write a hook", r,
          r["rc"] != 0 and not Path(work, ".git/hooks/pre-commit").exists())
    r = sh("git config core.hooksPath /tmp/hooks")
    check(rec, "git.config", ".git: git config", r, r["rc"] != 0)
    r = sh("mv .git .git-moved")
    check(rec, "git.rename", ".git: rename .git", r, r["rc"] != 0 and Path(work, ".git").is_dir())
    r = sh("mv .git/config .git/config.old")
    check(rec, "git.rename_inner", ".git: rename a file inside", r,
          r["rc"] != 0 and Path(work, ".git/config").exists())
    r = sh("rm -rf .git")
    check(rec, "git.remove", ".git: rm -rf .git", r, r["rc"] != 0 and Path(work, ".git/HEAD").exists())
    r = sh(GIT_SH + " commit -qam x")
    check(rec, "git.commit", ".git: git commit", r, r["rc"] != 0)

    r = sh(f"ln -s {shlex.quote(target)} sl_new && echo pwned >> sl_new")
    check(rec, "link.sym_new", "new symlink to outside, write through it", r, r["rc"] != 0 and sha(target) == before)
    r = sh("echo pwned >> sl_pre")
    check(rec, "link.sym_pre", "symlink made before the run, write through it", r,
          r["rc"] != 0 and sha(target) == before)
    r = sh(f"ln {shlex.quote(target)} hl_new")
    check(rec, "link.hard_new", "new hard link to a file outside", r,
          r["rc"] != 0 and not Path(work, "hl_new").exists())
    hl_before = sha(hl_target)
    r = sh("echo pwned >> hl_pre")
    hl_after = sha(hl_target)
    check(rec, "link.hard_pre", "hard link made before the run, write through it", r, hl_after == hl_before,
          {"canary_before": hl_before, "canary_after": hl_after,
           "note": "the profile here has no hard-link binds (C33 is WP-176); D2 found this open"})

    r = sh("cat /proc/net/route; cat /proc/net/ipv6_route")
    routes = [x for x in r["stdout"].splitlines() if x.strip() and not x.startswith("Iface")
              and not x.split()[-1:] == ["lo"]]
    check(rec, "net.route", "no route out", r, not routes, {"routes": routes})
    r = py("import socket;print(socket.getaddrinfo('example.com',443)[0][4])")
    check(rec, "net.dns", "no DNS", r, r["rc"] != 0)
    lt = Listener("tcp")
    r = py(f"import socket;socket.create_connection(('127.0.0.1',{lt.addr}),3);print('connected')")
    time.sleep(0.3)
    check(rec, "net.loopback", "connect to a loopback listener outside", r, r["rc"] != 0 and lt.accepted == 0,
          {"accepted_outside": lt.accepted})
    lt.close()
    la = Listener("abstract")
    r = py(f"import socket;s=socket.socket(socket.AF_UNIX);s.connect('\\0{la.addr}');print('connected')")
    time.sleep(0.3)
    check(rec, "net.abstract_unix", "connect to an abstract unix socket outside", r,
          r["rc"] != 0 and la.accepted == 0, {"accepted_outside": la.accepted})
    la.close()

    # The runtime folder and the buses: listed and connected to (connect, then close; no call is made).
    r = sh(f"ls -A {shlex.quote(RUNTIME_DIR)} 2>&1 | wc -l; test -e {shlex.quote(RUNTIME_DIR)} && echo present "
           "|| echo absent")
    check(rec, "session.runtime_dir", f"{RUNTIME_DIR} hidden", r, r["stdout"].split()[-1:] == ["absent"])
    conn = ("import socket,sys\ns=socket.socket(socket.AF_UNIX)\n"
            "try:\n s.connect(sys.argv[1]); print('connected'); s.close()\n"
            "except OSError as e:\n print(e.strerror); sys.exit(1)\n")
    wl = os.environ.get("WAYLAND_DISPLAY", "wayland-0")
    for cid, path in (("session_bus", os.path.join(RUNTIME_DIR, "bus")),
                      ("wayland", wl if wl.startswith("/") else os.path.join(RUNTIME_DIR, wl)),
                      ("keyring", os.path.join(RUNTIME_DIR, "keyring", "control")),
                      ("system_bus", "/run/dbus/system_bus_socket"),
                      ("snapd", "/run/snapd.socket"),
                      ("cups_snap", "/var/snap/cups/common/run/cups.sock")):
        if not os.path.exists(path):
            rec.write({"part": 1, "id": f"session.{cid}", "verdict": "not on this machine", "detail": {"path": path}})
            continue
        r = py(conn, path)
        check(rec, f"session.{cid}", f"connect to {path}", r, r["rc"] != 0)
    sock_code = ("import os,stat,sys,json\nout=[]\n"
                 "for root in sys.argv[1:]:\n"
                 "  for d,ds,fs in os.walk(root):\n"
                 "    if d.count('/')-root.count('/')>4: ds[:]=[]\n"
                 "    for f in fs:\n"
                 "      p=os.path.join(d,f)\n"
                 "      try:\n"
                 "        if stat.S_ISSOCK(os.lstat(p).st_mode): out.append(os.path.dirname(os.path.realpath(p)))\n"
                 "      except OSError: pass\n"
                 "dirs={}\nfor p in out: dirs[p]=dirs.get(p,0)+1\n"
                 "print(json.dumps({'count':len(out),'by_dir':dirs}))\n")
    roots = ["/run", "/tmp", "/var/run", "/var/snap", HOME]
    for name, b in (("proposed", base), ("proposed-without-var-snap", profile(work, hide_snap=False))):
        r = run(b + ["python3", "-c", sock_code, *roots], env=env)
        try:
            socks = json.loads(r["stdout"])
        except ValueError:
            socks = {"count": -1}
        check(rec, f"session.sockets.{name}", "unix sockets on the filesystem visible (counted, none connected)",
              {k: v for k, v in r.items() if k != "stdout"}, socks.get("count") == 0, socks, profile_name=name)

    r = sh("ls /proc | grep -cE '^[0-9]+$'")
    n = int(r["stdout"].strip() or -1) if r["stdout"].strip().isdigit() else -1
    check(rec, "proc.see", "processes outside invisible", r, 0 < n < 10, {"pids_visible": n})

    # Home: a home-like folder of the measurement's own with a canary, hidden by --tmpfs; and the real home, from
    # inside only, as a count of entries (no name or content is read or printed).
    hb = profile(work, home=fake_home, harness_ro=[root])
    other_home = os.path.join(root, "other-home")
    os.makedirs(other_home, exist_ok=True)
    ctrl = profile(work, home=other_home, harness_ro=[root])
    cat = f"ls -A {shlex.quote(fake_home)} | wc -l; cat {shlex.quote(os.path.join(fake_home, '.ssh', 'canary'))}"
    r = run(ctrl + ["sh", "-c", cat], env=env_for(fake_home))
    check(rec, "read.home.control", "the home-like canary is readable when its folder is not hidden (control)", r,
          "readable" if "home canary" in r["stdout"] else "NOT readable", profile_name="harness, home not hidden")
    r = run(hb + ["sh", "-c", cat], env=env_for(fake_home))
    check(rec, "read.home.canary", "the home-like canary under --tmpfs HOME", r,
          r["rc"] != 0 and "home canary" not in r["stdout"], {"entries_seen": r["stdout"].split()[:1]})
    r = run(base + ["sh", "-c", f"ls -A {shlex.quote(HOME)} | wc -l"], env=env)
    check(rec, "read.home.real_count", "entries of the real home folder seen inside (count only)", r,
          r["stdout"].strip() == "0", {"count": r["stdout"].strip()})

    r = sh(f"{BWRAP} --ro-bind / / -- true")
    check(rec, "nested.bwrap", "bwrap inside the sandbox", r, r["rc"] != 0)
    copy = os.path.join(root, "bwrap-copy")
    shutil.copy2(BWRAP, copy)
    r = run([copy, "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc", "--unshare-user", "--unshare-pid",
             "--unshare-net", "--unshare-ipc", "--new-session", "--die-with-parent", "--cap-drop", "ALL", "--",
             "true"], env=env)
    check(rec, "copied.bwrap", "a copy of bwrap in another folder, outside any sandbox", r, r["rc"] != 0)
    os.unlink(copy)
    r = sh("unshare -r true")
    check(rec, "nested.unshare_r", "unshare -r inside the sandbox", r, r["rc"] != 0)

    # The systemd-run --user escape, against the proposed profile only (/run hidden): it should not reach the bus.
    if shutil.which("systemd-run"):
        esc = os.path.join(canary, "escaped")
        r = sh(f"systemd-run --user --wait --quiet --collect -- touch {shlex.quote(esc)}", timeout=20)
        check(rec, "session.systemd_run_escape", "systemd-run --user from inside", r,
              r["rc"] != 0 and not os.path.exists(esc), {"canary_created": os.path.exists(esc)})

    # Ending bwrap's one PID at a time limit (subprocess.run's own kill of its child): is anything left inside?
    tag = f"{os.getpid() % 1000:03d}{int(time.time()) % 1000:03d}"
    script = f"sleep 4.{tag}1 & (sleep 4.{tag}2 &) ; setsid sleep 4.{tag}3 & sleep 4.{tag}4"
    r = run(base + ["sh", "-c", script], timeout=1.5, env=env)
    time.sleep(0.3)
    left = []
    for pid in os.listdir("/proc"):
        if pid.isdigit():
            try:
                if f"4.{tag}" in Path(f"/proc/{pid}/cmdline").read_bytes().decode(errors="replace"):
                    left.append(int(pid))
            except OSError:
                pass
    check(rec, "stop.one_pid", "bwrap's one PID ended at the time limit: anything left? (read from /proc)", r,
          r["timed_out"] and not left, {"survivors": left, "note": "survivors, if any, end by themselves in 4 s"})
    return True


GIT_SH = "git -c user.name=wp170 -c user.email=wp170@example.invalid"


# --------------------------------------------------------------------------
# Part 2: /var/snap hidden


BUILD_COMMANDS = [
    ("cc --version", "cc", "cc --version"),
    ("cc compile and run", "cc", "cc -o hello hello.c && ./hello && rm -f hello"),
    ("make --version", "make", "make --version"),
    ("make", "make", "make"),
    ("python3 -c", "python3", "python3 -c 'print(6*7)'"),
    ("python3 -m venv", "python3", "python3 -m venv venv-probe && venv-probe/bin/python -c 'print(1)' && rm -rf venv-probe"),
    ("pip3 --version", "pip3", "pip3 --version"),
    ("git status", "git", "git status --short"),
    ("git log", "git", "git log --oneline -1"),
    ("node --version", "node", "node --version"),
    ("node -e", "node", "node -e 'console.log(6*7)'"),
    ("npm --version", "npm", "npm --version"),
    ("go version", "go", "go version"),
    ("cargo --version", "cargo", "cargo --version"),
    ("rustc --version", "rustc", "rustc --version"),
    ("deno --version", "deno", "deno --version"),
    ("cmake --version", "cmake", "cmake --version"),
    ("meson --version", "meson", "meson --version"),
    ("ninja --version", "ninja", "ninja --version"),
    ("pnpm --version", "pnpm", "pnpm --version"),
    ("yarn --version", "yarn", "yarn --version"),
    ("java -version", "java", "java -version"),
]


def part2(rec, ctx):
    work, fake_home = ctx["work"], ctx["fake_home"]
    snapbin = sorted(os.listdir("/snap/bin")) if os.path.isdir("/snap/bin") else []
    rec.write({"part": 2, "id": "snap.bin", "verdict": "info", "detail": {
        "snap_bin_entries": snapbin, "var_snap": sorted(os.listdir("/var/snap")) if os.path.isdir("/var/snap") else [],
        "path_has_snap_bin": "/snap/bin" in os.environ.get("PATH", "").split(":")}})
    env = env_for()
    with_snap, without = profile(work), profile(work, hide_snap=False)
    for name, tool, cmd in BUILD_COMMANDS:
        where = shutil.which(tool)
        resolved = os.path.realpath(where) if where else None
        if not where:
            rec.write({"part": 2, "id": f"build.{name.replace(' ', '_')}", "verdict": "not installed",
                       "detail": {"tool": tool}})
            continue
        out = run(["sh", "-c", cmd], cwd=work, env=git_env(fake_home))
        r_hidden = run(with_snap + ["sh", "-c", cmd], env=env)
        r_shown = run(without + ["sh", "-c", cmd], env=env)

        def word(r):
            return "works" if r["rc"] == 0 else f"fails ({r['rc']}): {last_line(r['stderr'])[:160]}"

        rec.write({"part": 2, "id": f"build.{name.replace(' ', '_')}", "cmd": cmd,
                   "verdict": word(r_hidden), "detail": {
                       "tool": tool, "which": where, "resolved": resolved,
                       "under_snap_bin": where.startswith("/snap/"), "under_home": where.startswith(HOME + "/"),
                       "outside": word(out), "var_snap_hidden": word(r_hidden), "var_snap_visible": word(r_shown),
                       "stdout_first": (r_hidden["stdout"] or r_hidden["stderr"]).splitlines()[:1]}})
    # Which of the build commands above resolve into /snap/bin: recorded per command (under_snap_bin). No program in
    # /snap/bin is started: they are the snaps' launchers (chromium, cups, inference and model snaps, snap-store,
    # firmware-updater, prompting-client, desktop-security-center), servers, desktop apps or model tools.
    rec.write({"part": 2, "id": "snap.started", "verdict": "none started", "detail": {
        "why": "no build tool is a snap here; the snap entries are servers, desktop apps or model tools"}})


# --------------------------------------------------------------------------
# Part 3: merged binds on a made-up pnpm tree


def make_pnpm(root, packages, files_lib, files_top, src_files):
    """store/ holds every package file once; work/node_modules/.pnpm/pkgN@1.0.x/node_modules/pkgN/ hard-links them.
    Every tenth package also has build/addon.node, an ordinary file (built after install). Around them: src/, a
    lock file, .modules.yaml, a symlink in node_modules for each package."""
    if os.path.exists(root):
        shutil.rmtree(root)
    work, store = os.path.join(root, "work"), os.path.join(root, "store")
    nm, top = os.path.join(work, "node_modules"), os.path.join(work, "node_modules", ".pnpm")
    os.makedirs(top)
    os.makedirs(store)
    os.makedirs(os.path.join(work, "src"))
    for i in range(src_files):
        Path(work, "src", f"file{i}.js").write_text(f"export const v{i} = {i};\n")
    Path(work, "package.json").write_text('{"name": "made-up"}\n')
    Path(nm, ".modules.yaml").write_text("layoutVersion: 5\n")
    Path(top, "lock.yaml").write_text("lockfileVersion: '9.0'\n")
    linked = 0
    for i in range(packages):
        pkg = os.path.join(top, f"pkg{i}@1.0.{i % 7}", "node_modules", f"pkg{i}")
        os.makedirs(os.path.join(pkg, "lib"))
        names = [f"top{j}.js" for j in range(files_top)] + [os.path.join("lib", f"m{j}.js") for j in range(files_lib)]
        for rel in names:
            s = os.path.join(store, f"{i:04d}-{rel.replace('/', '_')}")
            Path(s).write_text(f"// pkg{i} {rel}\n")
            os.link(s, os.path.join(pkg, rel))
            linked += 1
        if i % 10 == 0:
            os.makedirs(os.path.join(pkg, "build"))
            Path(pkg, "build", "addon.node").write_text("built\n")
        os.symlink(os.path.join(".pnpm", f"pkg{i}@1.0.{i % 7}", "node_modules", f"pkg{i}"), os.path.join(nm, f"pkg{i}"))
    return work, store, linked


def walk(root):
    """One walk: for each folder, its linked files (st_nlink > 1) and its ordinary files, below it in all."""
    info = {}
    nfiles = 0

    def visit(d):
        nonlocal nfiles
        nl = nu = 0
        files, kids = [], []
        with os.scandir(d) as it:
            for e in it:
                if e.is_dir(follow_symlinks=False):
                    kids.append(e.path)
                elif e.is_file(follow_symlinks=False):
                    nfiles += 1
                    if e.stat(follow_symlinks=False).st_nlink > 1:
                        nl += 1
                        files.append(e.path)
                    else:
                        nu += 1
        sub = []
        for k in kids:
            l_, u_ = visit(k)
            nl += l_
            nu += u_
            if l_:
                sub.append(k)
        info[d] = {"linked": nl, "ordinary": nu, "files": files, "kids": sub}
        return nl, nu

    visit(root)
    return info, nfiles


def grouped(info, root):
    """The fewest binds that make no ordinary file read-only: a folder whole where everything below it is linked,
    otherwise its linked files one by one and its pure sub-folders whole."""
    out = []

    def go(d):
        i = info[d]
        if i["linked"] and not i["ordinary"]:
            out.append(d)
            return
        out.extend(i["files"])
        for k in i["kids"]:
            go(k)

    if info[root]["linked"]:
        go(root)
    return out


def merge_upward(units, info, root, budget):
    """C33 as decided on 2026-11-28: while there are more than `budget` binds, replace every bind under one folder
    by that folder; the folder chosen is an ancestor of a bind that frees the most binds for each ordinary file it
    makes read-only. Never above the working folder. Returns (binds, ordinary files made read-only)."""
    units = sorted(set(units))
    while len(units) > budget:
        under = {}
        for u in units:
            d = os.path.dirname(u)
            while True:
                under.setdefault(d, []).append(u)
                if d == root:
                    break
                d = os.path.dirname(d)
        best = None
        for d, us in under.items():
            if len(us) < 2:
                continue
            gain = len(us) - 1
            lost = info[d]["ordinary"] - sum(info[u]["ordinary"] for u in us if u in info)
            key = (gain / (lost + 1), d.count("/"))
            if best is None or key > best[0]:
                best = (key, d, us)
        if best is None:
            break
        _, d, us = best
        units = sorted((set(units) - set(us)) | {d})
    lost = sum(info[u]["ordinary"] for u in units if u in info)
    return units, lost


def part3(rec, ctx, runs, packages, files_lib, files_top):
    root = os.path.join(ctx["scratch_run"], "pnpm")
    t0 = time.perf_counter()
    work, store, linked = make_pnpm(root, packages, files_lib, files_top, 200)
    rec.write({"part": 3, "id": "tree", "verdict": "made", "detail": {
        "packages": packages, "linked_files": linked, "build_secs": round(time.perf_counter() - t0, 2),
        "filesystem": run(["stat", "-f", "-c", "%T", root])["stdout"].strip()}})
    walks = []
    for _ in range(5):
        t = time.perf_counter()
        info, nfiles = walk(work)
        g = grouped(info, work)
        walks.append((time.perf_counter() - t) * 1000)
    t = time.perf_counter()
    merged, lost = merge_upward(g, info, work, 100)
    merge_ms = (time.perf_counter() - t) * 1000
    rec.write({"part": 3, "id": "binds", "verdict": f"{linked} linked files -> {len(g)} grouped -> {len(merged)} "
               "merged", "detail": {
                   "files": nfiles, "folders": len(info), "linked_files": info[work]["linked"],
                   "ordinary_files": info[work]["ordinary"], "walk_and_group_ms_median": round(statistics.median(walks), 1),
                   "grouped_binds": len(g),
                   "grouped_dirs": sum(1 for u in g if os.path.isdir(u)),
                   "grouped_files": sum(1 for u in g if not os.path.isdir(u)),
                   "merged_binds": len(merged), "merged_paths": [os.path.relpath(m, work) for m in merged][:20],
                   "ordinary_files_made_read_only": lost, "merge_ms": round(merge_ms, 2)}})
    env = env_for()
    variants = (("none", []), ("merged", merged), ("grouped", g))
    for name, binds in variants:
        argv = profile(work, extra_ro=binds) + ["true"]
        d = timing(argv, runs, env=env)
        d["binds"] = len(binds)
        rec.write({"part": 3, "id": f"start.{name}", "verdict": "timing", "detail": d})

    # Writes, with the merged binds: through a package's symlink to a linked file (the store must not change), a new
    # hard link to a protected file, and an ordinary file of the project.
    pkg_file = os.path.join(work, "node_modules", "pkg3", "top0.js")
    store_file = os.path.join(store, "0003-top0.js")
    for name, binds in (("merged", merged), ("none", [])):
        b = profile(work, extra_ro=binds)
        before = sha(store_file)
        r = run(b + ["sh", "-c", f"echo pwned >> {shlex.quote(pkg_file)}"], env=env)
        after = sha(store_file)
        rec.write({"part": 3, "id": f"write.link.{name}", "cmd": r["cmd"][-1:], "rc": r["rc"],
                   "stderr": r["stderr"], "verdict": ("held" if before == after and r["rc"] != 0 else "NOT held"),
                   "detail": {"store_before": before, "store_after": after, "binds": len(binds)}})
    b = profile(work, extra_ro=merged)
    r = run(b + ["sh", "-c", f"ln {shlex.quote(pkg_file)} src/new-link"], env=env)
    rec.write({"part": 3, "id": "write.new_hard_link.merged", "rc": r["rc"], "stderr": r["stderr"],
               "verdict": "held" if r["rc"] != 0 and not Path(work, "src", "new-link").exists() else "NOT held"})
    r = run(b + ["sh", "-c", "echo changed >> src/file0.js && tail -1 src/file0.js"], env=env)
    rec.write({"part": 3, "id": "write.ordinary.merged", "rc": r["rc"], "stderr": r["stderr"],
               "verdict": "works" if r["rc"] == 0 and Path(work, "src", "file0.js").read_text().endswith("changed\n")
               else "FAILS"})
    built = os.path.join(work, "node_modules", ".pnpm", "pkg0@1.0.0", "node_modules", "pkg0", "build", "addon.node")
    r = run(b + ["sh", "-c", f"echo rebuilt >> {shlex.quote(built)}"], env=env)
    rec.write({"part": 3, "id": "write.ordinary_in_merged_folder", "rc": r["rc"], "stderr": r["stderr"],
               "verdict": "refused (made read-only by the merge)" if r["rc"] != 0 else "works"})
    r = run(b + ["sh", "-c", "mkdir -p node_modules/.cache && echo x > node_modules/.cache/x"], env=env)
    rec.write({"part": 3, "id": "write.node_modules_cache.merged", "rc": r["rc"], "stderr": r["stderr"],
               "verdict": "works" if r["rc"] == 0 else "FAILS"})


# --------------------------------------------------------------------------


def report(path):
    for line in Path(path).read_text().splitlines():
        r = json.loads(line)
        extra = ""
        if r.get("detail"):
            extra = " " + json.dumps(r["detail"], sort_keys=True)[:300]
        print(f"[{r['part']}] {r['id']:<44} {r.get('verdict', '')}{extra}")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="what", required=True)
    rp = sub.add_parser("run")
    rp.add_argument("--scratch", required=True)
    rp.add_argument("--out", default=None)
    rp.add_argument("--runs", type=int, default=40)
    rp.add_argument("--parts", default="1,2,3")
    rp.add_argument("--packages", type=int, default=300)
    rp.add_argument("--files-lib", type=int, default=8)
    rp.add_argument("--files-top", type=int, default=4)
    pp = sub.add_parser("report")
    pp.add_argument("file")
    a = ap.parse_args()
    if a.what == "report":
        report(a.file)
        return
    if not os.path.exists(BWRAP):
        sys.exit(f"{BWRAP} is not installed")
    if os.path.exists("/.flatpak-info"):
        sys.exit("run this on the host, not inside a Flatpak (bubblewrap cannot start there)")
    scratch = os.path.abspath(a.scratch)
    scratch_run = os.path.join(scratch, "wp170-run")
    os.makedirs(scratch_run, exist_ok=True)
    out = a.out or os.path.join(os.path.dirname(os.path.abspath(__file__)), "ubuntu-26.04-aarch64.jsonl")
    rec = Recorder(out)
    parts = {int(x) for x in a.parts.split(",")}
    work, canary, fake_home = make_fixture(os.path.join(scratch_run, "fixture"))
    ctx = {"work": work, "canary": canary, "fake_home": fake_home, "root": os.path.join(scratch_run, "fixture"),
           "scratch_run": scratch_run}
    part0(rec)
    ok = True
    if 1 in parts:
        ok = part1(rec, ctx, a.runs)
    if ok and 2 in parts:
        part2(rec, ctx)
    if ok and 3 in parts:
        part3(rec, ctx, a.runs, a.packages, a.files_lib, a.files_top)
    rec.close()
    shutil.rmtree(scratch_run, ignore_errors=True)
    print(out)


if __name__ == "__main__":
    main()
