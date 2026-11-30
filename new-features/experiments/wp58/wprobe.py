"""WP-58: a stand-in for `tureen mcp`, to time the first answer an MCP host gets (E11). Not the bridge: it answers
the first line it reads and nothing of MCP is in it.

    python3 wprobe.py first|after RUNTIME DATA [DAEMON-OPTIONS...]

Started by the driver as an MCP host starts a stdio server: pipes on stdin and stdout, the host's probe
(`server/discover`) written at once.

  first   answers the probe before attaching: reads the line with `json` and `sys` alone imported and writes
          a fixed answer; then imports the client, attaches (starting the daemon if none answers) and asks
          `sessions/list`, as the bridge would go on to do.
  after   attaches first, as a bridge that relays every line to the daemon must (MC8: the daemon answers even the
          first message): imports the client, attaches, reads the line, and answers it with what the daemon
          answered (`sessions/list`, limit 1, a round trip standing in for the daemon's answer to the probe).

Marks to WP58_TRACE, `{who: probe, ...}`: exec, read (the line read), answered (the answer written and flushed),
attached, done. It ends at the end of its standard input.
"""
import time
T0 = time.monotonic()
import json  # noqa: E402
import os  # noqa: E402
import sys  # noqa: E402

TRACE = os.environ.get('WP58_TRACE', '')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))


def mark(what):
    if TRACE:
        line = json.dumps({'who': 'probe', 'pid': os.getpid(), 'what': what, 't': time.monotonic()}) + '\n'
        descriptor = os.open(TRACE, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
        os.write(descriptor, line.encode())
        os.close(descriptor)


def answer(request, result):
    sys.stdout.write(json.dumps({'jsonrpc': '2.0', 'id': request.get('id'), 'result': result}) + '\n')
    sys.stdout.flush()
    mark('answered')


def engine_of(runtime, data, options):
    sys.path.insert(0, ROOT)
    from src.engine.client import attached
    command = [sys.executable, os.path.join(HERE, 'wdaemon.py'), *options]
    engine = attached(os.environ.get('WP58_VERSION', '0.0-test'), runtime, data, command, kind='mcp',
                      name='wp58-probe')
    mark('attached')
    return engine


def main(argv):
    mark('exec')
    design, runtime, data, options = argv[0], argv[1], argv[2], argv[3:]
    if design == 'first':
        request = json.loads(sys.stdin.readline())
        mark('read')
        answer(request, {'supportedVersions': ['2026-07-28', '2025-11-25'], 'serverInfo': {'name': 'tureen'}})
        engine = engine_of(runtime, data, options)
        engine.list_sessions({'limit': 1})
    else:
        engine = engine_of(runtime, data, options)
        request = json.loads(sys.stdin.readline())
        mark('read')
        found = engine.list_sessions({'limit': 1})
        answer(request, {'supportedVersions': ['2026-07-28', '2025-11-25'], 'sessions': len(found['sessions'])})
    sys.stdin.read()
    engine.close()
    mark('done')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
