#!/usr/bin/env python3
"""D10: do two instances of the Tureen Flatpak share a place for a daemon's socket?

Standard library only. Run on the host:

    python3 d10.py run OUT.jsonl

The driver copies this file into $XDG_RUNTIME_DIR/app/<app id>/ and starts the
other roles inside the installed Flatpak with `flatpak run --command=python3`.
Every process it starts ends by itself at a deadline. Nothing here sends a
signal to anything.
"""

from __future__ import annotations

import errno
import fcntl
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time

APP_ID = "io.github.jackrabbithanna.Tureen"
ABSTRACT = "\0tureen-d10"


def instance_id() -> str | None:
    try:
        with open("/.flatpak-info", encoding="utf-8") as handle:
            for line in handle:
                if line.startswith("instance-id="):
                    return line.strip().split("=", 1)[1]
    except OSError:
        return None
    return None


def app_dir() -> str:
    return os.path.join(os.environ.get("XDG_RUNTIME_DIR", ""), "app", APP_ID)


def identity() -> dict:
    def ns(name: str) -> str | None:
        try:
            return os.readlink(f"/proc/self/ns/{name}")
        except OSError as error:
            return f"error: {error.strerror}"

    def where(path: str) -> str | None:
        try:
            info = os.stat(path)
            return f"{info.st_dev}:{info.st_ino}"
        except OSError as error:
            return f"error: {error.strerror}"

    runtime = os.environ.get("XDG_RUNTIME_DIR", "")
    return {
        "instance": instance_id(),
        "pid": os.getpid(),
        "flatpak_id": os.environ.get("FLATPAK_ID"),
        "runtime_dir": runtime,
        "ns_pid": ns("pid"),
        "ns_net": ns("net"),
        "ns_mnt": ns("mnt"),
        "stat_app_dir": where(app_dir()),
        "stat_runtime_dir": where(runtime),
        "stat_tmp": where("/tmp"),
        "runtime_dir_entries": sorted(os.listdir(runtime)) if runtime else None,
    }


def emit(record: dict) -> None:
    print(json.dumps(record), flush=True)


# ---- roles that run inside the sandbox (or on the host, for comparison) ----

def role_probe() -> None:
    emit(identity())


def role_serve(name: str, life: float, crash: bool) -> None:
    """Hold a lock, listen on a socket in the app folder, answer, end at a deadline."""
    base = os.path.join(app_dir(), f"d10-{name}")
    lock = open(base + ".lock", "w")  # noqa: SIM115 - held for the process's life
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    try:
        os.unlink(base + ".sock")
    except FileNotFoundError:
        pass
    server = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    server.bind(base + ".sock")
    os.chmod(base + ".sock", 0o600)
    server.listen(8)
    server.settimeout(0.2)
    abstract = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    abstract.bind(ABSTRACT + "-" + name)
    abstract.listen(8)
    abstract.settimeout(0.2)
    marks = {}
    for label, folder in (("runtime_root", os.environ.get("XDG_RUNTIME_DIR", "")), ("tmp", "/tmp")):
        path = os.path.join(folder, f"d10-mark-{name}")
        try:
            with open(path, "w") as handle:
                handle.write(instance_id() or "host")
            marks[label] = path
        except OSError as error:
            marks[label] = f"error: {error.strerror}"
    with open(base + ".ready", "w") as handle:
        json.dump({"identity": identity(), "marks": marks}, handle)
    reply = json.dumps({"instance": instance_id(), "pid": os.getpid()}).encode()
    deadline = time.monotonic() + life
    while time.monotonic() < deadline:
        for listener in (server, abstract):
            try:
                connection, _ = listener.accept()
            except TimeoutError:
                continue
            with connection:
                connection.sendall(reply)
    if crash:
        os._exit(1)  # leaves the socket, the lock file and the marks behind
    for path in (base + ".sock", base + ".ready", *marks.values()):
        try:
            os.unlink(path)
        except OSError:
            pass


def try_connect(address: str) -> dict:
    client = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    client.settimeout(2)
    try:
        client.connect(address)
        return {"connected": True, "reply": json.loads(client.recv(4096).decode())}
    except OSError as error:
        return {"connected": False, "error": errno.errorcode.get(error.errno, str(error))}
    finally:
        client.close()


def role_client(name: str) -> None:
    base = os.path.join(app_dir(), f"d10-{name}")
    record: dict = {"identity": identity(), "name": name}
    record["socket_file_exists"] = os.path.exists(base + ".sock")
    record["socket"] = try_connect(base + ".sock")
    record["abstract"] = try_connect(ABSTRACT + "-" + name)
    try:
        with open(base + ".lock", "a") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                record["lock"] = "free (I could take it)"
            except OSError:
                record["lock"] = "held by another process"
    except OSError as error:
        record["lock"] = f"error: {error.strerror}"
    record["marks_visible"] = {
        "runtime_root": os.path.exists(os.path.join(os.environ.get("XDG_RUNTIME_DIR", ""), f"d10-mark-{name}")),
        "tmp": os.path.exists(f"/tmp/d10-mark-{name}"),
    }
    emit(record)


def role_spawner(name: str, mode: str, life: float) -> None:
    """Start a server detached, the way a first client would, and exit at once."""
    command = [sys.executable, os.path.abspath(__file__), "serve", name, str(life)]
    if mode == "spawn":
        command = ["flatpak-spawn", *command]
    elif mode == "spawn-watch":
        command = ["flatpak-spawn", "--watch-bus", *command]
    child = subprocess.Popen(
        command,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    )
    ready = os.path.join(app_dir(), f"d10-{name}.ready")
    waited = 0.0
    while not os.path.exists(ready) and waited < 10:
        time.sleep(0.1)
        waited += 0.1
    emit({
        "identity": identity(),
        "mode": mode,
        "child_pid": child.pid,
        "ready_after_s": round(waited, 1) if os.path.exists(ready) else None,
        "socket_while_spawner_alive": try_connect(os.path.join(app_dir(), f"d10-{name}.sock")),
    })


# ---- the driver, on the host ----

def in_flatpak(*arguments: str, timeout: float = 30) -> dict:
    """Run one role in a new instance. Output goes to files, not pipes: the
    sandbox's own first process keeps a pipe open for as long as anything in
    the instance lives, and waiting for end of file would hide when the
    command itself ended (the first run of part 4 was misled by this)."""
    script = os.path.join(app_dir(), "d10.py")
    started = time.monotonic()
    with tempfile.TemporaryFile("w+") as stdout, tempfile.TemporaryFile("w+") as stderr:
        child = subprocess.Popen(
            ["flatpak", "run", "--command=python3", APP_ID, script, *arguments],
            stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr,
        )
        try:
            code = child.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            return {"error": "timeout", "pid_left_running": child.pid}
        seconds = round(time.monotonic() - started, 2)
        stdout.seek(0)
        stderr.seek(0)
        text, errors = stdout.read(), stderr.read()
    result: dict = {"exit": code, "seconds": seconds}
    try:
        result["out"] = json.loads(text.strip().splitlines()[-1])
    except (IndexError, ValueError):
        result["stdout"] = text[-500:]
    if errors.strip():
        result["stderr"] = errors[-500:]
    return result


def background(*arguments: str) -> subprocess.Popen:
    script = os.path.join(app_dir(), "d10.py")
    return subprocess.Popen(
        ["flatpak", "run", "--command=python3", APP_ID, script, *arguments],
        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )


def wait_ready(name: str, limit: float = 15) -> dict | None:
    path = os.path.join(app_dir(), f"d10-{name}.ready")
    deadline = time.monotonic() + limit
    while time.monotonic() < deadline:
        try:
            with open(path) as handle:
                return json.load(handle)
        except (OSError, ValueError):
            time.sleep(0.1)
    return None


def host_view(name: str) -> dict:
    base = os.path.join(app_dir(), f"d10-{name}")
    return {
        "socket_file_exists": os.path.exists(base + ".sock"),
        "socket": try_connect(base + ".sock"),
        "abstract": try_connect(ABSTRACT + "-" + name),
        "host_tmp_mark": os.path.exists(f"/tmp/d10-mark-{name}"),
        "host_runtime_root_mark": os.path.exists(os.path.join(os.environ["XDG_RUNTIME_DIR"], f"d10-mark-{name}")),
        "app_dir_entries": sorted(os.listdir(app_dir())),
    }


def flatpak_ps() -> str:
    return subprocess.run(
        ["flatpak", "ps", "--columns=instance,pid,application"], capture_output=True, text=True,
    ).stdout.strip()


def drive(out_path: str) -> None:
    os.makedirs(app_dir(), mode=0o700, exist_ok=True)
    shutil.copy(os.path.abspath(__file__), os.path.join(app_dir(), "d10.py"))
    with open(out_path, "w") as out:
        def record(case: str, **fields: object) -> None:
            out.write(json.dumps({"case": case, **fields}) + "\n")
            out.flush()
            print(case, json.dumps(fields)[:300], file=sys.stderr)

        record("host-identity", out=identity())
        only_part_4 = len(sys.argv) > 3 and sys.argv[3] == "4"

        if not only_part_4:
            # 1. Two instances, one after the other.
            record("probe-1", **in_flatpak("probe"))
            record("probe-2", **in_flatpak("probe"))

            # 2. A server in one instance, a client in another, and the host.
            server = background("serve", "a", "12")
            record("serve-a-ready", ready=wait_ready("a"), flatpak_ps=flatpak_ps())
            record("client-a-other-instance", **in_flatpak("client", "a"))
            record("client-a-host", out=host_view("a"))
            server.wait(timeout=30)
            record("after-clean-exit-a", out=host_view("a"), flatpak_ps=flatpak_ps())

            # 3. A server that dies without tidying up.
            server = background("serve", "b", "3", "crash")
            record("serve-b-ready", ready=wait_ready("b"))
            server.wait(timeout=30)
            record("client-b-after-crash", **in_flatpak("client", "b"))
            record("host-b-after-crash", out=host_view("b"))
            os.unlink(os.path.join(app_dir(), "d10-b.ready"))  # the crashed server's
            restart = background("serve", "b", "3")
            record("serve-b-again", ready=wait_ready("b"))
            record("client-b-after-restart", **in_flatpak("client", "b"))
            restart.wait(timeout=30)

        # 4. A first client starts the server and exits: does the server live on?
        for mode in ("popen", "spawn", "spawn-watch"):
            name = "c-" + mode
            record(f"spawner-{mode}", **in_flatpak("spawner", name, mode, "8"))
            record(f"at-once-after-spawner-exit-{mode}", host=host_view(name),
                   flatpak_ps=flatpak_ps(), **in_flatpak("client", name))
            time.sleep(10)
            record(f"after-deadline-{mode}", flatpak_ps=flatpak_ps(), out=host_view(name))

        # Tidy up: only this experiment's own files.
        left = sorted(os.listdir(app_dir()))
        for entry in left:
            if entry.startswith("d10"):
                os.unlink(os.path.join(app_dir(), entry))
        for folder in ("/tmp", os.environ["XDG_RUNTIME_DIR"]):
            for entry in os.listdir(folder):
                if entry.startswith("d10-mark-"):
                    os.unlink(os.path.join(folder, entry))
        record("tidy", left_before=left, left_after=sorted(os.listdir(app_dir())))


def main() -> None:
    role = sys.argv[1]
    if role == "run":
        drive(sys.argv[2])
    elif role == "probe":
        role_probe()
    elif role == "serve":
        role_serve(sys.argv[2], float(sys.argv[3]), len(sys.argv) > 4 and sys.argv[4] == "crash")
    elif role == "client":
        role_client(sys.argv[2])
    elif role == "spawner":
        role_spawner(sys.argv[2], sys.argv[3], float(sys.argv[4]))


if __name__ == "__main__":
    main()
