"""D16, part B: a client shaped like a small command: `argparse`, `os`, `json` and `socket`."""
import argparse
import json
import os
import socket
import sys

parser = argparse.ArgumentParser(description='ping the toy daemon')
parser.add_argument('socket')
parser.add_argument('--method', default='ping')
arguments = parser.parse_args()
client = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
client.connect(os.path.normpath(arguments.socket))
client.sendall((json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': arguments.method}) + '\n').encode())
reply = b''
while not reply.endswith(b'\n'):
    reply += client.recv(4096)
sys.stdout.write(json.dumps(json.loads(reply)['result']) + '\n')
sys.stdout.flush()
