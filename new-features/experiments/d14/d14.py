#!/usr/bin/env python3
"""D14: can a daemon tell that a client on its socket descends from a tool call?

Standard library only. Run on the host:

    python3 d14.py run OUT.jsonl

The driver starts small servers (on the host, and inside the installed Tureen
Flatpak with `flatpak run --command=python3`), lets them start "tool call"
children that connect back in different ways, and records what the server
can learn about each peer.

Safety: every process started here ends by itself. Each role sets an alarm
for itself (`signal.alarm`, which acts on the calling process only) and every
loop has a deadline. Nothing here sends a signal to any other process: there
is no kill, no killpg, no timeout that kills. Tureen itself is never started
and its data is never opened.
"""

from __future__ import annotations

import ctypes
import errno
import json
import os
import platform
import select
import shutil
import signal
import socket
import struct
import subprocess
import sys
import time

APP_ID = "io.github.jackrabbithanna.Tureen"
SO_PEERCRED = 17
SO_PEERPIDFD = 77  # confirmed from /usr/include/asm-generic/socket.h by the driver
PR_SET_DUMPABLE = 4
PR_SET_CHILD_SUBREAPER = 36
PR_GET_CHILD_SUBREAPER = 37
MARKER = "d14-marker-7c1e"
HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.abspath(__file__)

# The client run in the inner sandbox (flatpak-spawn --sandbox). The script
# file may not be visible there, so the code is passed on the command line.
INLINE_CLIENT = r"""
import errno, json, os, signal, socket, sys
signal.alarm(10)
sock = sys.argv[1]
runtime = os.environ.get("XDG_RUNTIME_DIR", "")
out = {"pid": os.getpid(), "runtime_dir": runtime,
       "socket_file_exists": os.path.exists(sock),
       "socket_folder_exists": os.path.isdir(os.path.dirname(sock))}
try:
    out["runtime_dir_entries"] = sorted(os.listdir(runtime))
except OSError as error:
    out["runtime_dir_entries"] = "error: " + str(error.strerror)
client = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
client.settimeout(3)
try:
    client.connect(sock)
    message = {"label": "spawn-sandbox", "part": "4", "self_pid": os.getpid(),
               "self_ppid": os.getppid(), "ns_pid": os.readlink("/proc/self/ns/pid")}
    client.sendall((json.dumps(message) + "\n").encode())
    out["connected"] = True
    out["reply"] = client.recv(100).decode()
except OSError as error:
    out["connected"] = False
    out["error"] = errno.errorcode.get(error.errno, str(error))
print(json.dumps(out), flush=True)
"""


# ---- small helpers ----

def err_name(error: OSError) -> str:
    return errno.errorcode.get(error.errno, str(error))


def app_dir() -> str:
    return os.path.join(os.environ.get("XDG_RUNTIME_DIR", ""), "app", APP_ID)


def instance_id() -> str | None:
    try:
        with open("/.flatpak-info", encoding="utf-8") as handle:
            for line in handle:
                if line.startswith("instance-id="):
                    return line.strip().split("=", 1)[1]
    except OSError:
        return None
    return None


def ns_pid() -> str:
    try:
        return os.readlink("/proc/self/ns/pid")
    except OSError as error:
        return "error: " + err_name(error)


def append(path: str, record: dict) -> None:
    with open(path, "a", encoding="utf-8") as handle:
        handle.write(json.dumps(record) + "\n")


def status_fields(pid: int) -> dict:
    try:
        with open(f"/proc/{pid}/status", encoding="utf-8") as handle:
            text = handle.read()
    except OSError as error:
        return {"error": err_name(error)}
    fields = {}
    for line in text.splitlines():
        key, _, value = line.partition(":")
        if key in ("Name", "PPid", "State", "NSpid"):
            fields[key] = value.strip()
    return fields


def walk(pid: int) -> list:
    """The chain of parents from pid, read from /proc/<pid>/status."""
    chain: list = []
    seen: set = set()
    while len(chain) < 40:
        fields = status_fields(pid)
        if "error" in fields:
            chain.append({"pid": pid, "error": fields["error"]})
            break
        parent = int(fields["PPid"])
        chain.append({"pid": pid, "name": fields["Name"], "ppid": parent,
                      "state": fields["State"][:1]})
        if parent == 0 or pid in seen:
            break
        seen.add(pid)
        pid = parent
    return chain


def session_of(pid: int) -> int | str:
    try:
        with open(f"/proc/{pid}/stat", encoding="utf-8") as handle:
            text = handle.read()
    except OSError as error:
        return "error: " + err_name(error)
    return int(text.rsplit(")", 1)[1].split()[3])


def children_of(pid: int) -> list:
    """Direct children, found by scanning /proc (read-only). This kernel has
    no /proc/<pid>/task/<tid>/children."""
    found = []
    for entry in os.listdir("/proc"):
        if entry.isdigit():
            fields = status_fields(int(entry))
            if fields.get("PPid") == str(pid):
                found.append({"pid": int(entry), "name": fields.get("Name"),
                              "state": fields.get("State", "")[:1]})
    return sorted(found, key=lambda item: item["pid"])


def fdinfo_pid(fd: int) -> dict:
    out: dict = {}
    try:
        with open(f"/proc/self/fdinfo/{fd}", encoding="utf-8") as handle:
            for line in handle:
                key, _, value = line.partition(":")
                if key in ("Pid", "NSpid"):
                    out[key] = value.strip()
    except OSError as error:
        out["fdinfo_error"] = err_name(error)
    try:
        out["link"] = os.readlink(f"/proc/self/fd/{fd}")
        out["st_ino"] = os.fstat(fd).st_ino
    except OSError as error:
        out["stat_error"] = err_name(error)
    # A pidfd polls readable once its process has exited. No signal is sent.
    out["polls_as_exited"] = bool(select.select([fd], [], [], 0)[0])
    return out


def prctl(option: int, value: int) -> int:
    libc = ctypes.CDLL(None, use_errno=True)
    return libc.prctl(option, ctypes.c_ulong(value), ctypes.c_ulong(0), ctypes.c_ulong(0), ctypes.c_ulong(0))


def subreaper_readback() -> int | str:
    libc = ctypes.CDLL(None, use_errno=True)
    value = ctypes.c_int(-1)
    if libc.prctl(PR_GET_CHILD_SUBREAPER, ctypes.byref(value), 0, 0, 0) != 0:
        return "error: " + errno.errorcode.get(ctypes.get_errno(), "?")
    return value.value


# ---- the client ----

def do_connect(sock: str, label: str, part: str, early: bool = False, extra: dict | None = None) -> dict:
    message = {
        "label": label, "part": part, "early": early,
        "self_pid": os.getpid(), "self_ppid": os.getppid(),
        "self_session": os.getsid(0), "ns_pid": ns_pid(), "instance": instance_id(),
        "self_chain": walk(os.getpid()),
    }
    message.update(extra or {})
    client = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    client.settimeout(5)
    result: dict = {"label": label, "self_pid": os.getpid()}
    try:
        client.connect(sock)
        client.sendall((json.dumps(message) + "\n").encode())
        result["connected"] = True
        if not early:
            result["reply"] = client.recv(100).decode()  # the server answers after it has looked
    except OSError as error:
        result["connected"] = False
        result["error"] = err_name(error)
    finally:
        if not early:
            client.close()
    return result


def role_connect(sock: str, label: str, part: str, delay: float, early: bool) -> None:
    signal.alarm(20)
    time.sleep(delay)
    result = do_connect(sock, label, part, early)
    print(json.dumps(result), flush=True)
    if early:
        os._exit(0)  # gone before the server looks


# ---- tool calls ----

def role_tool_child(sock: str, label: str, part: str) -> None:
    """A tool call that starts an ordinary child and waits for it."""
    signal.alarm(20)
    child = subprocess.Popen([sys.executable, SCRIPT, "connect", sock, label, part, "0.2"],
                             stdin=subprocess.DEVNULL)
    child.wait()


def role_tool_doublefork(sock: str, label: str, part: str, linger: float) -> None:
    """A tool call that double forks with setsid. The process in the middle
    exits at once. With linger 0 the tool call itself exits too, before the
    grandchild connects."""
    signal.alarm(20)
    middle = os.fork()
    if middle == 0:
        os.setsid()
        if os.fork() == 0:
            first_parent = os.getppid()
            time.sleep(0.8)
            do_connect(sock, label, part, extra={"middle_pid": first_parent})
            os._exit(0)
        os._exit(0)
    os.waitpid(middle, 0)
    time.sleep(linger)


def role_reader(server_pid: int, address: int, out: str, case: str) -> None:
    """Part 7: what can this process read of the server?"""
    signal.alarm(20)
    record: dict = {"part": "7", "case": case, "reader_pid": os.getpid(), "server_pid": server_pid,
                    "reader_chain": walk(os.getpid())}
    record["reader_descends_from_server"] = any(link["pid"] == server_pid for link in record["reader_chain"][1:])
    record["status_readable"] = "error" not in status_fields(server_pid)
    try:
        with open(f"/proc/{server_pid}/environ", "rb") as handle:
            data = handle.read()
        values = [item for item in data.split(b"\0") if item.startswith(b"D14_MARKER=")]
        record["environ"] = {"readable": True, "variables": data.count(b"\0"),
                             "marker_read": values[0].decode().split("=", 1)[1] if values else None}
    except OSError as error:
        record["environ"] = {"readable": False, "error": err_name(error)}
    try:
        with open(f"/proc/{server_pid}/maps", encoding="utf-8") as handle:
            lines = handle.read().splitlines()
        record["maps"] = {"readable": True, "lines": len(lines)}
        for line in lines:
            if line.split()[1].startswith("r"):
                record["maps"]["address_taken"] = line.split()[0].split("-")[0]
                address = int(record["maps"]["address_taken"], 16)
                break
    except OSError as error:
        record["maps"] = {"readable": False, "error": err_name(error),
                          "note": "the address the server published about itself is used instead"}
    try:
        fd = os.open(f"/proc/{server_pid}/mem", os.O_RDONLY)
        record["mem"] = {"opened": True}
        try:
            record["mem"]["bytes_read"] = len(os.pread(fd, 16, address))
        except OSError as error:
            record["mem"]["read_error"] = err_name(error)
        os.close(fd)
    except OSError as error:
        record["mem"] = {"opened": False, "error": err_name(error)}
    append(out, record)


def tool_command(tool: dict, config: dict, python: str) -> list:
    label, part, sock = tool["label"], tool["part"], config["sock"]
    kind = tool.get("kind", label)
    if kind == "direct":
        return [python, SCRIPT, "connect", sock, label, part, "0.2"]
    if kind == "early":
        return [python, SCRIPT, "connect", sock, label, part, "0.2", "early"]
    if kind == "child":
        return [python, SCRIPT, "tool-child", sock, label, part]
    if kind == "doublefork":
        return [python, SCRIPT, "tool-doublefork", sock, label, part, "0"]
    if kind == "doublefork-tool-alive":
        return [python, SCRIPT, "tool-doublefork", sock, label, part, "3"]
    if kind == "shell":
        return ["sh", "-c", f"setsid nohup {python} {SCRIPT} connect {sock} {label} {part} 0.8 >/dev/null 2>&1 &"]
    if kind == "systemd-run":
        return ["systemd-run", "--user", "--collect", "--quiet", f"--unit={config['unit_prefix']}-sr",
                python, SCRIPT, "connect", sock, label, part, "0.2"]
    if kind == "dbus-hostcommand":
        # The session helper's HostCommand method, called directly on the session
        # bus. busctl wants each byte string spelled out: length, then the bytes.
        def spell(text: str) -> list:
            data = text.encode() + b"\0"
            return [str(len(data)), *[str(byte) for byte in data]]

        words = [python, SCRIPT, "connect", sock, label, part, "0.2"]
        command = ["busctl", "--user", "call", "org.freedesktop.Flatpak", "/org/freedesktop/Flatpak/Development",
                   "org.freedesktop.Flatpak.Development", "HostCommand", "ayaaya{uh}a{ss}u",
                   *spell("/"), str(len(words))]
        for word in words:
            command += spell(word)
        return [*command, "0", "0", "0"]
    if kind == "reader":
        return [python, SCRIPT, "reader", str(os.getpid()), str(config["mem_address"]), config["out"], label]
    if kind == "spawn-sandbox":
        return ["flatpak-spawn", "--sandbox", "python3", "-c", INLINE_CLIENT, sock]
    if kind == "spawn-host":
        return ["flatpak-spawn", "--host", "python3", SCRIPT, "connect", sock, label, part, "0.2"]
    raise ValueError(kind)


# ---- the server ----

def inspect(connection: socket.socket, message: dict, state: dict, stage: str | None = None) -> dict:
    me = os.getpid()
    label = message.get("label")
    tool_pid = state["tool_pids"].get(label)
    record: dict = {"part": message.get("part"), "case": label, "server": state["name"],
                    "subreaper": state["subreaper"], "server_pid": me, "tool_pid": tool_pid}
    if stage:
        record["stage"] = stage
    pid, uid, gid = struct.unpack("3i", connection.getsockopt(socket.SOL_SOCKET, SO_PEERCRED, 12))
    record["peercred"] = {"pid": pid, "uid": uid, "gid": gid}
    record["server_uid_gid"] = [os.getuid(), os.getgid()]
    record["client_says"] = message
    chain = walk(pid)
    pids = [link["pid"] for link in chain if "error" not in link]
    record["chain"] = chain
    record["status_readable"] = "error" not in chain[0]
    record["chain_reaches_server"] = me in pids
    record["chain_passes_tool_pid"] = tool_pid in pids if tool_pid else None
    record["peer_is_tool_pid"] = pid == tool_pid if tool_pid else None
    record["peer_parent_is_server"] = bool(pids) and chain[0].get("ppid") == me
    record["peer_was_started_by_server"] = pid in state["started"]
    if tool_pid:
        tool = status_fields(tool_pid)
        record["tool_state"] = tool.get("State", "gone: " + tool.get("error", "?"))
    session = session_of(pid) if pid > 0 else None
    record["peer_session"] = session
    record["peer_session_is_tool_pid"] = session == tool_pid if tool_pid else None
    record["server_children"] = children_of(me)
    try:
        raw = connection.getsockopt(socket.SOL_SOCKET, SO_PEERPIDFD, 4)
        fd = struct.unpack("i", raw)[0]
        record["so_peerpidfd"] = {"ok": True, **fdinfo_pid(fd)}
        os.close(fd)
    except OSError as error:
        record["so_peerpidfd"] = {"ok": False, "error": err_name(error)}
    try:
        fd = os.pidfd_open(pid)
        record["pidfd_open"] = {"ok": True, **fdinfo_pid(fd)}
        os.close(fd)
    except OSError as error:
        record["pidfd_open"] = {"ok": False, "error": err_name(error)}
    return record


def role_serve(config: dict) -> None:
    life = float(config["life"])
    signal.alarm(int(life) + 15)
    out, sock, name = config["out"], config["sock"], config["name"]
    python = sys.executable
    state = {"name": name, "subreaper": bool(config.get("subreaper")), "tool_pids": {}, "started": set()}
    end: dict = {"part": "server", "case": name, "server_pid": os.getpid(), "ns_pid": ns_pid(),
                 "instance": instance_id(), "subreaper_asked": state["subreaper"]}
    if state["subreaper"]:
        end["prctl_set_child_subreaper"] = prctl(PR_SET_CHILD_SUBREAPER, 1)
    end["subreaper_readback"] = subreaper_readback()
    end["chain"] = walk(os.getpid())
    with open("/proc/self/maps", encoding="utf-8") as handle:
        config["mem_address"] = int(handle.readline().split("-")[0], 16)
    if config.get("undumpable"):
        end["prctl_set_dumpable_0"] = prctl(PR_SET_DUMPABLE, 0)

    try:
        os.unlink(sock)
    except FileNotFoundError:
        pass
    server = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    server.bind(sock)
    os.chmod(sock, 0o600)
    server.listen(16)
    server.settimeout(0.1)
    with open(config["ready"] + ".tmp", "w", encoding="utf-8") as handle:
        json.dump({"pid": os.getpid(), "mem_address": config["mem_address"], "ns_pid": ns_pid()}, handle)
    os.rename(config["ready"] + ".tmp", config["ready"])

    tools = list(config.get("tools", []))
    started_at = time.monotonic()
    deadline = started_at + life
    launched: list = []
    reaped: list = []
    connected: set = set()

    def reap() -> None:
        while True:
            try:
                pid, status = os.waitpid(-1, os.WNOHANG)  # waits for children; sends nothing
            except ChildProcessError:
                return
            if pid == 0:
                return
            reaped.append({"pid": pid, "started_by_server": pid in state["started"],
                           "exit": os.waitstatus_to_exitcode(status),
                           "at_s": round(time.monotonic() - started_at, 2)})

    while time.monotonic() < deadline:
        due = 0.5 + 0.5 * len(launched)
        if tools and time.monotonic() - started_at >= due:
            tool = tools.pop(0)
            log = config["out"] + "." + tool["label"] + ".log"
            entry = {"label": tool["label"], "kind": tool.get("kind", tool["label"]), "log": log}
            try:
                with open(log, "w", encoding="utf-8") as handle:
                    child = subprocess.Popen(tool_command(tool, config, python), stdin=subprocess.DEVNULL,
                                             stdout=handle, stderr=handle, start_new_session=True)
                entry["pid"] = child.pid
                child.returncode = 0  # the loop below reaps it; stop Popen from trying
                state["tool_pids"][tool["label"]] = child.pid
                state["started"].add(child.pid)
            except OSError as error:
                entry["start_error"] = err_name(error)
            launched.append(entry)
        try:
            connection, _ = server.accept()
        except TimeoutError:
            reap()
            continue
        with connection:
            connection.settimeout(3)
            try:
                data = b""
                while not data.endswith(b"\n"):
                    piece = connection.recv(65536)
                    if not piece:
                        break
                    data += piece
                message = json.loads(data.decode())
            except (OSError, ValueError) as error:
                append(out, {"part": "server", "case": name, "bad_message": str(error)})
                continue
            connected.add(message.get("label"))
            if message.get("early"):
                time.sleep(1.0)  # the peer has exited by now
                append(out, inspect(connection, message, state, "peer exited, not yet reaped"))
                reap()
                append(out, inspect(connection, message, state, "peer exited and reaped"))
            else:
                append(out, inspect(connection, message, state))
                try:
                    connection.sendall(b"ok\n")
                except OSError:
                    pass
        reap()

    time.sleep(0.5)
    reap()
    for entry in launched:
        try:
            with open(entry.pop("log"), encoding="utf-8") as handle:
                entry["output_tail"] = handle.read()[-1500:]
        except OSError:
            pass
    end["tools"] = launched
    end["reaped"] = reaped
    end["tools_that_never_connected"] = [entry["label"] for entry in launched
                                         if entry["label"] not in connected and entry["kind"] != "reader"]
    end["children_left_at_end"] = children_of(os.getpid())
    append(out, end)
    for path in (sock, config["ready"]):
        try:
            os.unlink(path)
        except OSError:
            pass


# ---- part 6 ----

def role_idle(seconds: float) -> None:
    signal.alarm(int(seconds) + 5)
    time.sleep(seconds)


def role_cgroup(out: str, sibling: str) -> None:
    """Started in its own transient scope. Tries to move itself out."""
    signal.alarm(20)

    def where() -> str:
        with open("/proc/self/cgroup", encoding="utf-8") as handle:
            return handle.read().strip()

    record: dict = {"part": "6", "case": "leave-own-scope", "pid": os.getpid(), "before": where(), "attempts": []}
    own = record["before"].split("::", 1)[1]
    targets = [("a sibling scope", sibling), ("the parent slice", os.path.dirname(own))]
    for what, cgroup in targets:
        path = "/sys/fs/cgroup" + cgroup + "/cgroup.procs"
        attempt: dict = {"target": what, "cgroup": cgroup}
        try:
            info = os.stat(path)
            attempt["cgroup_procs_owner_uid"] = info.st_uid
            attempt["cgroup_procs_mode"] = oct(info.st_mode & 0o777)
            fd = os.open(path, os.O_WRONLY)
            try:
                os.write(fd, str(os.getpid()).encode())
                attempt["write"] = "accepted"
            finally:
                os.close(fd)
        except OSError as error:
            attempt["write"] = "refused: " + err_name(error)
        attempt["after"] = where()
        attempt["moved"] = attempt["after"].split("::", 1)[1] == cgroup
        record["attempts"].append(attempt)
    record["my_uid"] = os.getuid()
    append(out, record)


# ---- the driver, on the host ----

class Driver:
    def __init__(self, out_path: str) -> None:
        self.out = open(out_path, "w", encoding="utf-8")  # noqa: SIM115
        self.work = os.path.join(HERE, "work")
        self.nonce = f"d14-{os.getpid()}"
        self.pids: dict = {}
        self.units: list = []
        self.ns = ns_pid()

    def record(self, part: str, case: str, **fields: object) -> None:
        line = {"part": part, "case": case, **fields}
        self.out.write(json.dumps(line) + "\n")
        self.out.flush()
        print(part, case, json.dumps(fields)[:400], file=sys.stderr, flush=True)

    def start(self, what: str, command: list, env: dict | None = None) -> subprocess.Popen:
        log = open(os.path.join(self.work, f"{what}.log"), "w", encoding="utf-8")  # noqa: SIM115
        child = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=log, stderr=log, env=env)
        log.close()
        self.pids[child.pid] = what
        return child

    def finish(self, what: str, child: subprocess.Popen, limit: float = 40) -> dict:
        """Wait for a child to end by itself. Never stops it."""
        try:
            result: dict = {"exit": child.wait(timeout=limit)}
        except subprocess.TimeoutExpired:
            result = {"error": "still running after the wait; left alone", "pid": child.pid}
        try:
            with open(os.path.join(self.work, f"{what}.log"), encoding="utf-8") as handle:
                text = handle.read()
            if text.strip():
                result["output"] = text[-600:]
        except OSError:
            pass
        return result

    def run(self, what: str, command: list, limit: float = 40) -> dict:
        return self.finish(what, self.start(what, command), limit)

    def wait_ready(self, path: str, limit: float = 20) -> dict | None:
        deadline = time.monotonic() + limit
        while time.monotonic() < deadline:
            try:
                with open(path, encoding="utf-8") as handle:
                    return json.load(handle)
            except (OSError, ValueError):
                time.sleep(0.1)
        return None

    def merge(self, path: str) -> None:
        try:
            with open(path, encoding="utf-8") as handle:
                lines = handle.read().splitlines()
        except OSError as error:
            self.record("driver", "merge-failed", path=path, error=err_name(error))
            return
        for line in lines:
            record = json.loads(line)
            self.out.write(line + "\n")
            print(record.get("part"), record.get("case"), line[:400], file=sys.stderr, flush=True)
            # Remember every host PID this run's processes reported about themselves.
            says = record.get("client_says") or {}
            if says.get("ns_pid") == self.ns:
                self.pids[says["self_pid"]] = "client " + str(says.get("label"))
                if says.get("middle_pid"):
                    self.pids[says["middle_pid"]] = "middle of double fork"
            if record.get("part") == "server" and record.get("ns_pid") == self.ns:
                for tool in record.get("tools", []):
                    if "pid" in tool:
                        self.pids[tool["pid"]] = "tool " + tool["label"]
            for key in ("reader_pid", "pid"):
                if record.get("part") in ("6", "7") and key in record:
                    self.pids[record[key]] = "part " + record["part"]
        self.out.flush()

    def native_server(self, name: str, tools: list, life: float, subreaper: bool, undumpable: bool = False,
                      during=None) -> None:
        out = os.path.join(self.work, f"{name}.jsonl")
        config = {"name": name, "sock": os.path.join(self.work, f"{name}.sock"),
                  "ready": os.path.join(self.work, f"{name}.ready"), "out": out, "life": life,
                  "subreaper": subreaper, "undumpable": undumpable, "tools": tools,
                  "unit_prefix": f"{self.nonce}-{name}"}
        self.units.append(f"{self.nonce}-{name}-sr")
        env = dict(os.environ, D14_MARKER=MARKER)
        server = self.start(name, [sys.executable, SCRIPT, "serve", json.dumps(config)], env=env)
        ready = self.wait_ready(config["ready"])
        self.record("driver", f"{name}-ready", ready=ready, server_pid=server.pid)
        if ready and during:
            during(config, ready)
        self.record("driver", f"{name}-ended", **self.finish(name, server, life + 30))
        self.merge(out)

    def flatpak_server(self, name: str, tools: list, life: float, subreaper: bool, extra: list, during=None) -> None:
        folder = app_dir()
        out = os.path.join(folder, f"d14-{name}.jsonl")
        config = {"name": name, "sock": os.path.join(folder, f"d14-{name}.sock"),
                  "ready": os.path.join(folder, f"d14-{name}.ready"), "out": out, "life": life,
                  "subreaper": subreaper, "tools": tools, "unit_prefix": f"{self.nonce}-{name}"}
        script = os.path.join(folder, "d14.py")
        server = self.start(name, ["flatpak", "run", *extra, "--command=python3", APP_ID, script,
                                   "serve", json.dumps(config)])
        ready = self.wait_ready(config["ready"])
        self.record("driver", f"{name}-ready", ready=ready, flatpak_run_pid=server.pid, flatpak_args=extra,
                    flatpak_ps=self.flatpak_ps())
        if ready:
            ready["flatpak_run_pid"] = server.pid
        if ready and during:
            during(config, ready)
        self.record("driver", f"{name}-ended", **self.finish(name, server, life + 30))
        self.merge(out)

    def flatpak_ps(self) -> str:
        return self.run("flatpak-ps", ["flatpak", "ps", "--columns=instance,pid,application"]).get("output", "").strip()

    def still_running(self) -> list:
        left = []
        for pid, what in sorted(self.pids.items()):
            try:
                with open(f"/proc/{pid}/cmdline", "rb") as handle:
                    command = handle.read().replace(b"\0", b" ").decode(errors="replace")
            except OSError:
                continue
            state = status_fields(pid).get("State", "?")
            left.append({"pid": pid, "what": what, "state": state, "mentions_d14": "d14" in command})
        return left


def drive(out_path: str) -> None:
    driver = Driver(out_path)
    os.makedirs(driver.work, exist_ok=True)
    os.makedirs(app_dir(), mode=0o700, exist_ok=True)
    fp_script = os.path.join(app_dir(), "d14.py")
    shutil.copy(SCRIPT, fp_script)
    python = sys.executable

    # 0. The machine.
    header = None
    for path in ("/usr/include/asm-generic/socket.h",):
        try:
            with open(path, encoding="utf-8") as handle:
                header = [line.strip() for line in handle if "SO_PEERPIDFD" in line or "SO_PEERCRED" in line]
        except OSError as error:
            header = "error: " + err_name(error)
    with open("/proc/sys/kernel/yama/ptrace_scope", encoding="utf-8") as handle:
        ptrace_scope = handle.read().strip()
    driver.record("0", "machine", kernel=platform.release(), machine=platform.machine(),
                  python=platform.python_version(), ptrace_scope=ptrace_scope, header_lines=header,
                  python_has_SO_PEERPIDFD=getattr(socket, "SO_PEERPIDFD", None),
                  flatpak=driver.run("flatpak-version", ["flatpak", "--version"]).get("output", "").strip(),
                  flatpak_ps_before=driver.flatpak_ps(), driver_pid=os.getpid(), driver_chain=walk(os.getpid()),
                  driver_ns_pid=driver.ns)

    # 1, 2, 3 and 7 (native, subreaper set).
    def during_native(config: dict, ready: dict) -> None:
        sibling = driver.start("sibling-client", [python, SCRIPT, "connect", config["sock"], "sibling-of-server", "1", "0"])
        reader_args = ["reader", str(ready["pid"]), str(ready["mem_address"]), config["out"]]
        reader = driver.start("sibling-reader", [python, SCRIPT, *reader_args, "not a descendant: started by the driver"])
        unit = f"{driver.nonce}-reader-{config['name']}"
        driver.units.append(unit)
        service = driver.run("systemd-run-reader", ["systemd-run", "--user", "--collect", "--quiet", f"--unit={unit}",
                                                    python, SCRIPT, *reader_args,
                                                    "not a descendant: a transient systemd service"])
        driver.record("driver", "readers-started", systemd_run=service,
                      sibling_client=driver.finish("sibling-client", sibling),
                      sibling_reader=driver.finish("sibling-reader", reader))

    driver.native_server("native-subreaper", life=12, subreaper=True, during=during_native, tools=[
        {"label": "direct", "part": "1"},
        {"label": "child", "part": "1"},
        {"label": "doublefork", "part": "1"},
        {"label": "doublefork-tool-alive", "part": "1"},
        {"label": "shell", "part": "1"},
        {"label": "early", "part": "3"},
        {"label": "systemd-run", "part": "2"},
        {"label": "dbus-hostcommand", "part": "2"},
        {"label": "a descendant: a tool call", "kind": "reader", "part": "7"},
    ])

    # 1, control: the same without the subreaper.
    driver.native_server("native-no-subreaper", life=8, subreaper=False, tools=[
        {"label": "direct", "part": "1"},
        {"label": "doublefork", "part": "1"},
        {"label": "doublefork-tool-alive", "part": "1"},
        {"label": "shell", "part": "1"},
    ])

    # 7, extra: a server that has made itself not dumpable.
    def during_undumpable(config: dict, ready: dict) -> None:
        reader = driver.start("sibling-reader-u", [python, SCRIPT, "reader", str(ready["pid"]), str(ready["mem_address"]),
                                                   config["out"], "not a descendant, server not dumpable"])
        driver.record("driver", "undumpable-reader", **driver.finish("sibling-reader-u", reader))

    driver.native_server("native-not-dumpable", life=5, subreaper=True, undumpable=True, during=during_undumpable, tools=[
        {"label": "direct", "part": "7"},
        {"label": "a descendant, server not dumpable", "kind": "reader", "part": "7"},
    ])

    # 4. The server in the Flatpak, with the published permissions.
    def during_flatpak(config: dict, ready: dict) -> None:
        host = driver.run("host-client", [python, SCRIPT, "connect", config["sock"], "host-process", "4", "0"])
        second = driver.run("second-instance", ["flatpak", "run", "--command=python3", APP_ID, fp_script,
                                                "connect", config["sock"], "second-instance", "4", "0"])
        sharing = driver.run("second-instance-sharing-pids", [
            "flatpak", "run", f"--parent-pid={ready['flatpak_run_pid']}", "--parent-share-pids",
            "--command=python3", APP_ID, fp_script, "connect", config["sock"], "second-instance-sharing-pids", "4", "0"])
        driver.record("4", "clients-from-outside", host=host, second_instance=second,
                      second_instance_sharing_pids=sharing)

    driver.flatpak_server("flatpak", life=10, subreaper=True, extra=[], during=during_flatpak, tools=[
        {"label": "own-child", "kind": "direct", "part": "4"},
        {"label": "own-doublefork", "kind": "doublefork", "part": "4"},
        {"label": "spawn-sandbox", "part": "4"},
        {"label": "spawn-host-without-permission", "kind": "spawn-host", "part": "5"},
    ])

    # 5. A host command started from the Flatpak, with and without the subreaper.
    for name, subreaper in (("flatpak-talk-subreaper", True), ("flatpak-talk-no-subreaper", False)):
        driver.flatpak_server(name, life=7, subreaper=subreaper, extra=["--talk-name=org.freedesktop.Flatpak"], tools=[
            {"label": "own-child", "kind": "direct", "part": "5"},
            {"label": "spawn-host", "part": "5"},
        ])

    # 6. Leaving a cgroup.
    out6 = os.path.join(driver.work, "cgroup.jsonl")
    unit_b, unit_a = f"{driver.nonce}-scope-b", f"{driver.nonce}-scope-a"
    driver.units += [unit_b + ".scope", unit_a + ".scope"]
    idle = driver.start("scope-b", ["systemd-run", "--user", "--scope", "--collect", "--quiet", f"--unit={unit_b}",
                                    python, SCRIPT, "idle", "8"])
    sibling = None
    deadline = time.monotonic() + 6
    while time.monotonic() < deadline and not sibling:
        try:
            with open(f"/proc/{idle.pid}/cgroup", encoding="utf-8") as handle:
                text = handle.read().strip()
            if unit_b in text:
                sibling = text.split("::", 1)[1]
        except OSError:
            pass
        time.sleep(0.1)
    driver.record("6", "sibling-scope", pid=idle.pid, cgroup=sibling)
    if sibling:
        mover = driver.run("scope-a", ["systemd-run", "--user", "--scope", "--collect", "--quiet", f"--unit={unit_a}",
                                       python, SCRIPT, "cgroup", out6, sibling])
        driver.record("6", "mover-ended", **mover)
        driver.merge(out6)
    driver.record("6", "sibling-ended", **driver.finish("scope-b", idle))

    # Tidy up: only this experiment's own files, then look (read-only) for anything left.
    time.sleep(1)
    left_before = sorted(os.listdir(app_dir()))
    for entry in left_before:
        if entry.startswith("d14"):
            os.unlink(os.path.join(app_dir(), entry))
    running = driver.still_running()
    waited = 0
    while running and waited < 20:
        time.sleep(1)
        waited += 1
        running = driver.still_running()
    units = {}
    for unit in driver.units:
        name = unit if "." in unit else unit + ".service"
        units[name] = driver.run("is-active", ["systemctl", "--user", "is-active", name]).get("output", "").strip()
    flatpak_ps_after = driver.flatpak_ps()
    shutil.rmtree(driver.work)
    driver.record("tidy", "end", app_folder_before=left_before, app_folder_after=sorted(os.listdir(app_dir())),
                  pids_recorded=len(driver.pids), still_running=running, waited_s=waited, units=units,
                  flatpak_ps_after=flatpak_ps_after)


def main() -> None:
    role = sys.argv[1]
    if role == "run":
        drive(sys.argv[2])
    elif role == "serve":
        role_serve(json.loads(sys.argv[2]))
    elif role == "connect":
        role_connect(sys.argv[2], sys.argv[3], sys.argv[4], float(sys.argv[5]) if len(sys.argv) > 5 else 0.0,
                     len(sys.argv) > 6 and sys.argv[6] == "early")
    elif role == "tool-child":
        role_tool_child(sys.argv[2], sys.argv[3], sys.argv[4])
    elif role == "tool-doublefork":
        role_tool_doublefork(sys.argv[2], sys.argv[3], sys.argv[4], float(sys.argv[5]))
    elif role == "reader":
        role_reader(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5])
    elif role == "idle":
        role_idle(float(sys.argv[2]))
    elif role == "cgroup":
        role_cgroup(sys.argv[2], sys.argv[3])


if __name__ == "__main__":
    main()
