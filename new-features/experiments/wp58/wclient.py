"""WP-58's smallest real client: what a command would import (`src.engine.client`, which brings `attach` and
`connection`), the real `attach` (starting the daemon, `wdaemon.py`, when none answers), and one cheap call,
`sessions/list` with a limit of 1.

    python3 wclient.py RUNTIME DATA [DAEMON-OPTIONS...]

Marks to WP58_TRACE, each `{who: client, ...}`: exec, imported, spawn (just before the daemon is started; only
when this client starts it), connected (the successful `connect`), initialized (`initialize` answered), answered
(`sessions/list` answered). It prints the answer's session count and its own memory at the answer, and exits.
"""
import time
T0 = time.monotonic()
import json  # noqa: E402
import os  # noqa: E402
import sys  # noqa: E402

TRACE = os.environ.get('WP58_TRACE', '')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))


def mark(what, **fields):
    if not TRACE:
        return
    line = json.dumps({'who': 'client', 'pid': os.getpid(), 'what': what,
                       't': fields.pop('t', time.monotonic()), **fields}) + '\n'
    descriptor = os.open(TRACE, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
    try:
        os.write(descriptor, line.encode())
    finally:
        os.close(descriptor)


mark('exec', t=T0)
sys.path.insert(0, ROOT)
from src.engine import attach as attaching  # noqa: E402
from src.engine import connection as connections  # noqa: E402
from src.engine.client import attached  # noqa: E402
mark('imported')

started = attaching.start
connected = connections.Connection.connect
opened = attaching._connect


def start(*args, **kwargs):
    mark('spawn')
    return started(*args, **kwargs)


def connect(self, *args, **kwargs):
    result = connected(self, *args, **kwargs)
    mark('connected')
    return result


def initialize(*args, **kwargs):
    result = opened(*args, **kwargs)
    mark('initialized')
    return result


attaching.start = start
connections.Connection.connect = connect
attaching._connect = initialize


def main(argv):
    runtime, data, options = argv[0], argv[1], argv[2:]
    command = [sys.executable, os.path.join(HERE, 'wdaemon.py'), *options]
    engine = attached(os.environ.get('WP58_VERSION', '0.0-test'), runtime, data, command, kind='command',
                      name='wp58-client')
    found = engine.list_sessions({'limit': 1})
    mark('answered')
    import common
    memory = common.memory(os.getpid())
    engine.close()
    print(json.dumps({'sessions': len(found['sessions']), 'memory': memory}), flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
