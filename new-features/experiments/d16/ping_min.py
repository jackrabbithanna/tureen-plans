"""D16, part B: the smallest client. Imports `socket` only; the request is a fixed line."""
import socket
import sys

client = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
client.connect(sys.argv[1])
client.sendall(b'{"jsonrpc":"2.0","id":1,"method":"ping"}\n')
reply = b''
while not reply.endswith(b'\n'):
    reply += client.recv(4096)
sys.stdout.write(reply.decode())
sys.stdout.flush()
