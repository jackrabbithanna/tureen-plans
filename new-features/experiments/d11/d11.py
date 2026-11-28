#!/usr/bin/env python3
"""D11 and D6: what a shell without the desktop session has, and whether the
keyring can be read there.

    python3 d11.py run OUT.jsonl     run every part, on the host
    python3 d11.py probe LABEL       print one JSON line for the shell it runs in
    python3 d11.py keyring OP        store | lookup | clear the one test item

Standard library only, plus gi's Secret for the test item (there is no
secret-tool on the machine this was written on).

Safety. It changes no configuration: no crontab, no ssh key, no lingering, no
unit file. It sends no signal to anything; the only ending of a process from
outside is subprocess's own timeout, which kills the one child it started.
Every process sets an alarm for itself. The only secret it touches is its own
test item, found by an attribute no other item has. It never reads a
collection's item list. It does not store or look anything up while the
collection is locked, so it cannot raise an unlock prompt.
"""
import fcntl
import json
import os
import re
import signal
import socket
import stat
import subprocess
import sys
import time

HERE = os.path.abspath(__file__)
UID = os.getuid()
CONV_DIR = f"/run/user/{UID}"
CONV_BUS = f"unix:path={CONV_DIR}/bus"
TEST_LABEL = "d11 test item (safe to delete)"
TEST_SCHEMA = "org.freedesktop.Secret.Generic"   # what secret-tool uses
TEST_ATTR = {"d11-test": "1"}
TEST_VALUE = "d11-dummy-value"
DEADLINE = 90


def user_name():
    import pwd
    return pwd.getpwuid(UID).pw_name


def scrub(text):
    """No user name, host name, uid or bus guid in the output."""
    if not isinstance(text, str):
        return text
    text = text.replace(user_name(), "<user>")
    host = socket.gethostname()
    if host:
        text = text.replace(host, "<host>")
    text = re.sub(r"(?<!\d)%d(?!\d)" % UID, "<uid>", text)
    text = re.sub(r"guid=[0-9a-f]+", "guid=<guid>", text)
    return text


def scrub_all(obj):
    if isinstance(obj, dict):
        return {scrub(k): scrub_all(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [scrub_all(v) for v in obj]
    return scrub(obj)


def run(argv, env=None, timeout=20, stdin=subprocess.DEVNULL):
    """Run a command that ends by itself. Returns rc, stdout, stderr."""
    try:
        p = subprocess.run(argv, env=env, stdin=stdin, stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, timeout=timeout, text=True)
        return {"rc": p.returncode, "out": p.stdout.strip(), "err": p.stderr.strip()}
    except FileNotFoundError:
        return {"rc": None, "out": "", "err": "command not found"}
    except subprocess.TimeoutExpired:
        return {"rc": None, "out": "", "err": f"timed out after {timeout}s"}


def props(text):
    out = {}
    for line in text.splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            out[k] = v
    return out


# --------------------------------------------------------------- the probe

def dir_facts(path):
    f = {"path": path, "exists": os.path.isdir(path)}
    if f["exists"]:
        st = os.stat(path)
        f["owner_is_me"] = st.st_uid == UID
        f["mode"] = oct(stat.S_IMODE(st.st_mode))
        f["writable"] = os.access(path, os.W_OK)
        f["fstype"] = run(["stat", "-f", "-c", "%T", path])["out"]
    return f


def flock_test(folder):
    """Take a lock, then see that a second process cannot take it."""
    path = os.path.join(folder, f"d11-{os.getpid()}.lock")
    res = {}
    try:
        fd = os.open(path, os.O_CREAT | os.O_RDWR, 0o600)
    except OSError as e:
        return {"created": False, "error": e.strerror}
    try:
        res["created"] = True
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        res["first_lock"] = "taken"
        child = run([sys.executable, "-c",
                     "import fcntl,os,sys\n"
                     "fd=os.open(sys.argv[1],os.O_RDWR)\n"
                     "try:\n fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB);print('taken')\n"
                     "except OSError as e:\n print('refused',e.errno)\n", path])
        res["second_process_while_held"] = child["out"] or child["err"]
        res["flock_command_while_held"] = run(["flock", "-n", path, "true"])["rc"]
        fcntl.flock(fd, fcntl.LOCK_UN)
        res["flock_command_after_release"] = run(["flock", "-n", path, "true"])["rc"]
    except OSError as e:
        res["error"] = e.strerror
    finally:
        os.close(fd)
        try:
            os.unlink(path)
        except OSError:
            pass
    res["removed"] = not os.path.exists(path)
    return res


def socket_test(folder):
    """Bind a Unix socket in the folder and connect to it from a child."""
    path = os.path.join(folder, f"d11-{os.getpid()}.sock")
    res = {}
    s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    try:
        s.bind(path)
        s.listen(1)
        s.settimeout(10)
        res["bound"] = True
        child = subprocess.Popen(
            [sys.executable, "-c",
             "import socket,sys\ns=socket.socket(socket.AF_UNIX)\n"
             "s.settimeout(10)\ns.connect(sys.argv[1])\ns.sendall(b'hi')\n", path],
            stdin=subprocess.DEVNULL)
        conn, _ = s.accept()
        conn.settimeout(10)
        res["child_connected"] = conn.recv(2) == b"hi"
        conn.close()
        child.wait(timeout=10)
    except OSError as e:
        res["error"] = e.strerror
    finally:
        s.close()
        try:
            os.unlink(path)
        except OSError:
            pass
    res["removed"] = not os.path.exists(path)
    return res


def bus_socket_facts():
    path = CONV_DIR + "/bus"
    f = {"path": path, "exists": os.path.exists(path)}
    if f["exists"]:
        f["is_socket"] = stat.S_ISSOCK(os.stat(path).st_mode)
        s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect(path)
            f["connect"] = True
        except OSError as e:
            f["connect"] = False
            f["connect_error"] = e.strerror
        finally:
            s.close()
    return f


def env_with(extra):
    e = dict(os.environ)
    e.update(extra)
    return e


def bus_answers(env):
    """Does the session bus answer a call made with this environment?"""
    r = run(["gdbus", "call", "--session", "--dest", "org.freedesktop.DBus",
             "--object-path", "/org/freedesktop/DBus",
             "--method", "org.freedesktop.DBus.GetId"], env=env)
    return {"answers": r["rc"] == 0, "error": first_line(r["err"]) if r["rc"] != 0 else ""}


def first_line(text):
    return text.splitlines()[0] if text else ""


def systemd_user(env):
    isr = run(["systemctl", "--user", "is-system-running"], env=env)
    scope = run(["systemd-run", "--user", "--scope", "--quiet", "true"], env=env)
    return {
        "is_system_running": isr["out"] or first_line(isr["err"]),
        "is_system_running_rc": isr["rc"],
        "scope_true_rc": scope["rc"],
        "scope_true_error": first_line(scope["err"]) if scope["rc"] != 0 else "",
    }


def secret_service(env):
    """Is there a Secret Service on the bus, and is the default collection
    locked? Reads the owner of the name, the alias and one boolean. Reads no
    item and no item list."""
    res = {}
    r = run(["gdbus", "call", "--session", "--dest", "org.freedesktop.DBus",
             "--object-path", "/org/freedesktop/DBus",
             "--method", "org.freedesktop.DBus.NameHasOwner",
             "org.freedesktop.secrets"], env=env)
    if r["rc"] != 0:
        return {"reachable": False, "error": first_line(r["err"])}
    res["reachable"] = True
    res["name_has_owner"] = "true" in r["out"]
    if not res["name_has_owner"]:
        return res   # do not call it: a call would start the daemon by activation
    r = run(["gdbus", "call", "--session", "--dest", "org.freedesktop.DBus",
             "--object-path", "/org/freedesktop/DBus",
             "--method", "org.freedesktop.DBus.GetConnectionUnixProcessID",
             "org.freedesktop.secrets"], env=env)
    m = re.search(r"uint32 (\d+)", r["out"])
    if m:
        try:
            with open(f"/proc/{m.group(1)}/comm") as fh:
                res["provider"] = fh.read().strip()
        except OSError:
            res["provider"] = "unreadable"
    r = run(["gdbus", "call", "--session", "--dest", "org.freedesktop.secrets",
             "--object-path", "/org/freedesktop/secrets",
             "--method", "org.freedesktop.Secret.Service.ReadAlias", "default"], env=env)
    m = re.search(r"objectpath '([^']+)'", r["out"])
    res["default_collection"] = m.group(1) if m else first_line(r["err"])
    if m and m.group(1) != "/":
        r = run(["busctl", "--user", "get-property", "org.freedesktop.secrets",
                 m.group(1), "org.freedesktop.Secret.Collection", "Locked"], env=env)
        if r["rc"] != 0:   # busctl --user needs the runtime folder; gdbus needs the address
            r = run(["gdbus", "call", "--session", "--dest", "org.freedesktop.secrets",
                     "--object-path", m.group(1),
                     "--method", "org.freedesktop.DBus.Properties.Get",
                     "org.freedesktop.Secret.Collection", "Locked"], env=env)
        res["locked_raw"] = r["out"] or first_line(r["err"])
        if "true" in r["out"]:
            res["locked"] = True
        elif "false" in r["out"]:
            res["locked"] = False
    return res


def lookup_test_item(env):
    """Look the test item up in a child, so a hang cannot hold the probe."""
    r = run([sys.executable, HERE, "keyring", "lookup"], env=env, timeout=30)
    try:
        return json.loads(r["out"].splitlines()[-1])
    except (ValueError, IndexError):
        return {"ok": False, "error": first_line(r["err"]) or "no output", "rc": r["rc"]}


def probe(label, want_lookup):
    signal.alarm(DEADLINE)
    env = os.environ
    xrd = env.get("XDG_RUNTIME_DIR")
    rec = {"part": "shell", "case": label, "pid": os.getpid()}
    rec["env"] = {
        "XDG_RUNTIME_DIR": xrd,
        "DBUS_SESSION_BUS_ADDRESS": env.get("DBUS_SESSION_BUS_ADDRESS"),
        "XDG_SESSION_ID": env.get("XDG_SESSION_ID"),
        "XDG_SESSION_TYPE": env.get("XDG_SESSION_TYPE"),
        "XDG_SESSION_CLASS": env.get("XDG_SESSION_CLASS"),
        "names_of_interest": sorted(
            k for k in env if k.startswith(("XDG_", "DBUS_", "SSH_", "GNOME_KEYRING",
                                            "WAYLAND", "DISPLAY", "INVOCATION_ID",
                                            "MANAGERPID", "SYSTEMD_EXEC_PID"))),
        "count": len(env),
    }
    rec["stdin_is_tty"] = os.isatty(0)
    try:
        with open("/proc/self/cgroup") as fh:
            rec["cgroup"] = fh.read().strip()
        with open("/proc/self/sessionid") as fh:
            rec["audit_sessionid"] = fh.read().strip()
        with open("/proc/self/loginuid") as fh:
            rec["loginuid_is_me"] = fh.read().strip() == str(UID)
    except OSError as e:
        rec["proc_error"] = e.strerror

    rec["runtime_dir_from_env"] = dir_facts(xrd) if xrd else None
    rec["runtime_dir_by_convention"] = dir_facts(CONV_DIR)
    rec["bus_socket_by_convention"] = bus_socket_facts()

    conv = env_with({"XDG_RUNTIME_DIR": CONV_DIR, "DBUS_SESSION_BUS_ADDRESS": CONV_BUS})
    rec["bus_as_is"] = bus_answers(None)
    rec["bus_by_convention"] = bus_answers(conv)
    rec["systemd_user_as_is"] = systemd_user(None)
    rec["systemd_user_by_convention"] = systemd_user(conv)

    lu = run(["loginctl", "show-user", str(UID), "-p", "State", "-p", "Linger",
              "-p", "Sessions", "-p", "Display", "-p", "RuntimePath"])
    rec["loginctl_show_user"] = props(lu["out"]) or first_line(lu["err"])
    want = ["-p", "Id", "-p", "Type", "-p", "Class", "-p", "Remote", "-p", "Service",
            "-p", "State", "-p", "Scope", "-p", "TTY", "-p", "Seat"]
    own = run(["loginctl", "show-session", "auto"] + want)
    rec["loginctl_show_session_auto"] = props(own["out"]) or first_line(own["err"])
    ids = []
    if isinstance(rec["loginctl_show_user"], dict):
        ids = rec["loginctl_show_user"].get("Sessions", "").split()
    rec["sessions_of_the_user"] = {
        i: props(run(["loginctl", "show-session", i] + want)["out"]) for i in ids}

    folder = xrd if xrd and os.path.isdir(xrd) else CONV_DIR
    rec["lock_and_socket_folder"] = "from env" if folder == xrd else "by convention"
    if os.path.isdir(folder):
        rec["flock"] = flock_test(folder)
        rec["unix_socket"] = socket_test(folder)
    else:
        rec["flock"] = rec["unix_socket"] = {"error": "no runtime folder"}

    rec["secret_service_as_is"] = secret_service(None)
    rec["secret_service_by_convention"] = secret_service(conv)
    if want_lookup:
        rec["test_item_as_is"] = lookup_test_item(None)
        rec["test_item_by_convention"] = lookup_test_item(conv)
        only_dir = dict(os.environ)
        only_dir.pop("DBUS_SESSION_BUS_ADDRESS", None)
        only_dir["XDG_RUNTIME_DIR"] = CONV_DIR
        rec["test_item_runtime_dir_only"] = lookup_test_item(only_dir)
    print(json.dumps(scrub_all(rec)))


# ------------------------------------------------------- the one test item

def keyring(op):
    signal.alarm(40)
    out = {"op": op}
    try:
        import gi
        gi.require_version("Secret", "1")
        from gi.repository import Secret
        schema = Secret.Schema.new(TEST_SCHEMA, Secret.SchemaFlags.DONT_MATCH_NAME,
                                   {"d11-test": Secret.SchemaAttributeType.STRING})
        if op == "store":
            out["ok"] = Secret.password_store_sync(
                schema, TEST_ATTR, Secret.COLLECTION_DEFAULT, TEST_LABEL, TEST_VALUE, None)
        elif op == "lookup":
            got = Secret.password_lookup_sync(schema, TEST_ATTR, None)
            out["ok"] = True
            out["found"] = got is not None
            out["value_matches"] = got == TEST_VALUE
        elif op == "clear":
            out["ok"] = True
            out["removed_something"] = Secret.password_clear_sync(schema, TEST_ATTR, None)
    except Exception as e:   # GLib.Error and import errors alike
        out["ok"] = False
        out["error"] = first_line(str(e))
    print(json.dumps(scrub_all(out)))


# -------------------------------------------------------------- the driver

def stripped_env(extra=None):
    e = {"HOME": os.environ["HOME"], "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
         "USER": user_name()}
    if extra:
        e.update(extra)
    return e


def pam_lines(name, seen=None):
    """The session lines of a PAM service, following @include."""
    seen = seen or set()
    path = f"/etc/pam.d/{name}"
    if name in seen or not os.path.exists(path):
        return []
    seen.add(name)
    lines = []
    with open(path) as fh:
        for raw in fh:
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            if parts[0] == "@include":
                lines += pam_lines(parts[1], seen)
            elif parts[0].lstrip("-") == "session":
                if parts[1:3] and parts[1] in ("include", "substack"):
                    lines += pam_lines(parts[2], seen)
                else:
                    lines.append(f"{name}: {line}")
    return lines


def pam_facts(name):
    path = f"/etc/pam.d/{name}"
    if not os.path.exists(path):
        return {"file": path, "exists": False}
    lines = pam_lines(name)
    return {"file": path, "exists": True,
            "pam_systemd": any("pam_systemd" in l for l in lines),
            "pam_gnome_keyring": any("pam_gnome_keyring" in l for l in lines),
            "session_lines": lines}


def main_run(out_path):
    signal.alarm(600)
    out = open(out_path, "w")

    def emit(rec):
        rec = scrub_all(rec)
        out.write(json.dumps(rec) + "\n")
        out.flush()
        print(json.dumps(rec, indent=1))

    def emit_probe(label, argv, env, note, timeout=120):
        r = run(argv, env=env, timeout=timeout)
        try:
            rec = json.loads(r["out"].splitlines()[-1])
        except (ValueError, IndexError):
            rec = {"part": "shell", "case": label, "failed": True,
                   "rc": r["rc"], "err": r["err"][-600:]}
        rec["how"] = note
        emit(rec)
        return rec

    emit({"part": "machine", "case": "facts",
          "date": time.strftime("%Y-%m-%d"),
          "os": run(["sh", "-c", ". /etc/os-release; echo $PRETTY_NAME"])["out"],
          "arch": os.uname().machine, "kernel": os.uname().release,
          "systemd": first_line(run(["systemctl", "--version"])["out"]),
          "python": sys.version.split()[0],
          "secret_tool": run(["sh", "-c", "command -v secret-tool"])["out"] or "absent",
          "gnome_keyring": run(["gnome-keyring-daemon", "--version"])["out"]})

    # D6, before anything: the provider, and whether the collection is locked.
    ss = secret_service(None)
    emit({"part": "keyring", "case": "state from the desktop session", **ss})
    can_store = ss.get("locked") is False
    stored = None
    if can_store:
        stored = json.loads(run([sys.executable, HERE, "keyring", "store"],
                                timeout=45)["out"].splitlines()[-1])
        emit({"part": "keyring", "case": "store the test item", **stored})
    else:
        emit({"part": "keyring", "case": "store the test item", "skipped": True,
              "why": "the default collection is not known to be unlocked; "
                     "a store could raise a prompt on the desktop"})
    lookup = ["lookup"] if stored and stored.get("ok") else []

    try:
        # 1. The baseline.
        emit_probe("1 desktop session", [sys.executable, HERE, "probe",
                                         "1 desktop session"] + lookup, None,
                   "the shell the script was started from, environment unchanged")

        # 2. Environment stripped.
        emit_probe("2 env -i", ["env", "-i"] + [f"{k}={v}" for k, v in stripped_env().items()]
                   + [sys.executable, HERE, "probe", "2 env -i"] + lookup, None,
                   "env -i with HOME, PATH and USER only; same process tree and cgroup")

        # 3. SSH to localhost, only if it already works.
        ssh = run(["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=5",
                   "localhost", "true"], timeout=20)
        srv = run(["dpkg-query", "-W", "-f", "${db:Status-Abbrev}", "openssh-server"])
        emit({"part": "shell", "case": "3 ssh localhost", "measured": ssh["rc"] == 0,
              "ssh_rc": ssh["rc"], "ssh_error": ssh["err"],
              "openssh_server_package": srv["out"].strip() or first_line(srv["err"]),
              "sshd_binary": os.path.exists("/usr/sbin/sshd"),
              "units": {u: run(["systemctl", "is-active", u])["out"]
                        for u in ("ssh.service", "ssh.socket", "sshd.service")}})
        if ssh["rc"] == 0:
            emit_probe("3 ssh localhost", ["ssh", "-o", "BatchMode=yes",
                                           "-o", "ConnectTimeout=5", "localhost",
                                           sys.executable, HERE, "probe",
                                           "'3 ssh localhost'"] + lookup, None,
                       "ssh to localhost with keys that were already authorised")

        # 4. Cron: read only, then an approximation of its environment.
        ct = run(["crontab", "-l"])
        emit({"part": "shell", "case": "4 cron, read only", "measured": False,
              "cron_package": run(["dpkg-query", "-W", "-f", "${Version}", "cron"])["out"],
              "cron_service": run(["systemctl", "is-active", "cron.service"])["out"],
              "user_crontab": "present" if ct["rc"] == 0 else "none",
              "at_command": run(["sh", "-c", "command -v at"])["out"] or "absent",
              "atd_service": run(["systemctl", "is-active", "atd.service"])["out"],
              "pam": {n: pam_facts(n) for n in
                      ("cron", "sshd", "login", "gdm-password", "systemd-user",
                       "runuser-l", "su-l")}})
        cron_env = {"HOME": os.environ["HOME"], "LOGNAME": user_name(),
                    "PATH": "/usr/bin:/bin", "SHELL": "/bin/sh"}
        emit_probe("4 cron-like environment",
                   ["env", "-i"] + [f"{k}={v}" for k, v in cron_env.items()]
                   + ["setsid", "--wait", sys.executable, HERE, "probe",
                      "4 cron-like environment"] + lookup, None,
                   "NOT cron. The four variables crontab(5) documents, in a new "
                   "session id with no terminal, but still a child of this shell: "
                   "its cgroup and audit session are the desktop's, not cron's")

        # 5. A transient user service.
        emit_probe("5 transient user service",
                   ["systemd-run", "--user", "--wait", "--collect", "--pipe", "--quiet",
                    sys.executable, HERE, "probe", "5 transient user service"] + lookup,
                   None, "systemd-run --user --wait --collect --pipe")

        # 6. Lingering: what is there now, nothing changed.
        lu = run(["loginctl", "show-user", str(UID), "-p", "State", "-p", "Linger",
                  "-p", "Sessions"])
        try:
            linger = sorted(os.listdir("/var/lib/systemd/linger"))
        except OSError as e:
            linger = e.strerror
        conf = run(["systemd-analyze", "cat-config", "systemd/logind.conf"])
        settings = [l for l in conf["out"].splitlines()
                    if l and not l.startswith("#") and "=" in l]
        emit({"part": "shell", "case": "6 lingering, as it is now",
              "loginctl_show_user": props(lu["out"]),
              "linger_folder_entries": len(linger) if isinstance(linger, list) else linger,
              "this_user_in_linger_folder": isinstance(linger, list) and user_name() in linger,
              "logind_conf_settings_not_commented": settings})
    finally:
        # D6: the item goes, whatever happened above.
        if can_store:
            cleared = run([sys.executable, HERE, "keyring", "clear"], timeout=45)
            emit({"part": "keyring", "case": "clear the test item",
                  **json.loads(cleared["out"].splitlines()[-1])})
            emit({"part": "keyring", "case": "look it up after clearing",
                  **lookup_test_item(None)})
        left = [f for f in os.listdir(CONV_DIR) if f.startswith("d11-")]
        units = run(["systemctl", "--user", "list-units", "--all", "--no-legend",
                     "--plain", "run-p*.service", "run-p*.scope"])
        emit({"part": "end", "case": "what is left",
              "d11_files_in_runtime_folder": left,
              "transient_units_listed": units["out"].splitlines()})
    out.close()


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "run":
        main_run(sys.argv[2])
    elif len(sys.argv) >= 3 and sys.argv[1] == "probe":
        probe(sys.argv[2], "lookup" in sys.argv[3:])
    elif len(sys.argv) == 3 and sys.argv[1] == "keyring":
        keyring(sys.argv[2])
    else:
        sys.exit(__doc__)
