"""D16, part B: a client that starts the daemon when there is none.

    python3 [-I -S] attach_client.py SOCKET SERVER_SCRIPT [server options...]

It tries to connect. If nothing is listening, it starts the toy server as a
detached process (a double fork with `setsid`, so the server is no child of
this client and outlives it), waits for the socket, and makes one round trip.
The server is started with the same interpreter flags as this client. The
server ends by itself at its own deadline; this client signals nothing.
Imports: `json`, `socket`, `os`, `time`.
"""
import json, socket
import os
import sys
import time

path, server = sys.argv[1], sys.argv[2:]


def connect():
    client = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    try:
        client.connect(path)
        return client
    except (FileNotFoundError, ConnectionRefusedError):
        client.close()
        return None


client, started = connect(), False
if client is None:
    started = True
    flags = ['-I', '-S'] if sys.flags.isolated and sys.flags.no_site else []
    middle = os.fork()
    if middle == 0:
        os.setsid()
        if os.fork() == 0:
            null = os.open(os.devnull, os.O_RDWR)
            for fd in (0, 1, 2):
                os.dup2(null, fd)
            os.execv(sys.executable, [sys.executable] + flags + server)
        os._exit(0)
    os.waitpid(middle, 0)
    give_up = time.monotonic() + 10
    while client is None:
        if time.monotonic() > give_up:
            sys.exit('the server did not come up')
        time.sleep(0.002)
        client = connect()
client.sendall((json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': 'ping'}) + '\n').encode())
reply = b''
while not reply.endswith(b'\n'):
    reply += client.recv(4096)
sys.stdout.write(json.dumps({'result': json.loads(reply)['result'], 'started_server': started}) + '\n')
sys.stdout.flush()
