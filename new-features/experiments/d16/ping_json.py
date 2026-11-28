"""D16, part B: a client that imports `json` and `socket` only, builds its request and parses the reply."""
import json, socket
import sys

client = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
client.connect(sys.argv[1])
client.sendall((json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': 'ping'}) + '\n').encode())
reply = b''
while not reply.endswith(b'\n'):
    reply += client.recv(4096)
sys.stdout.write(json.dumps(json.loads(reply)['result']) + '\n')
sys.stdout.flush()
