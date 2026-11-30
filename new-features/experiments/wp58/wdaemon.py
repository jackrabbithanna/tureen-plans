"""WP-58's `tureen daemon`: the tests' `tests/daemon_child.py --app` (the application's kinds, providers patched in
this process, keys in memory, an alarm that ends it), with marks written to the trace file named in WP58_TRACE and
the chat provider replaced by a scripted stream.

    python3 wdaemon.py --app [--life SECONDS] [--version V] --grace SECONDS --runtime R --data D

Marks, each `{who: daemon, pid, what, t}` with `t` from CLOCK_MONOTONIC:
  exec       the first statement (the interpreter has started; nothing of Tureen imported)
  imported   what `tureen daemon` itself imports: `src.daemon` and `src.runtime` (with GLib, the stores, the
             engine, every kind), after `gettext.install` as the launcher does
  scaffold   the tests' scaffolding on top (`daemon_child`, `unittest.mock`, `host_kit`, ...): not the product's
  store_start / store_end   `Runtime.start`: the data folder's context, the stores and the engine opened
  listening  `Server.start` returned: the socket is bound and listening
  produce_first / produce_last   the scripted provider's first and last piece of a stretch (`n` tokens)

The scripted chat reads its script from the last user message: `WP58 n=TOKENS rate=PER_SECOND think=TOKENS
tools=0|1`. A token is one word and a space. rate=0 is as fast as it can yield. With tools=1 the first stretch
says its thinking and calls `get_weather`; the stretch after the tool's result says the text.
"""
import time
T0 = time.monotonic()
import json  # noqa: E402
import os  # noqa: E402
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

TRACE = os.environ.get('WP58_TRACE', '')


def mark(what, **fields):
    if not TRACE:
        return
    line = json.dumps({'who': 'daemon', 'pid': os.getpid(), 'what': what, 't': fields.pop('t', time.monotonic()),
                       **fields}) + '\n'
    descriptor = os.open(TRACE, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
    try:
        os.write(descriptor, line.encode())
    finally:
        os.close(descriptor)


mark('exec', t=T0)
ROOT = Path(__file__).resolve().parents[4]
sys.path[:0] = [str(ROOT), str(ROOT / 'tests')]
import gettext  # noqa: E402
gettext.install('tureen')
from src import daemon  # noqa: E402,F401
from src import runtime  # noqa: E402
mark('imported')
import daemon_child  # noqa: E402
import host_kit  # noqa: E402,F401
import provider_fixture  # noqa: E402,F401
from src.engine import server  # noqa: E402
mark('scaffold')

from scripted import scripted_chat  # noqa: E402
import scripted  # noqa: E402
scripted.MARK[0] = mark


def _marked(function, before, after):
    def wrapped(*args, **kwargs):
        if before:
            mark(before)
        try:
            return function(*args, **kwargs)
        finally:
            mark(after)
    return wrapped


daemon_child.gated_chat = scripted_chat
runtime.Runtime.start = _marked(runtime.Runtime.start, 'store_start', 'store_end')
server.Server.start = _marked(server.Server.start, None, 'listening')

if __name__ == '__main__':
    code = daemon_child.main(sys.argv[1:])
    mark('exit', code=code)
    sys.exit(code)
