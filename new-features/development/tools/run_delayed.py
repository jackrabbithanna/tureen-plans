"""Test aid: a result handed to the main loop by a thread no test's settle() tracks arrives late.

Only in the process that runs tests/run.py. Threads tracked (main, the window's lanes, the storage writer, the
draft and settings lanes) hand over as usual; any other thread's GLib.idle_add is run DELAY later, in order.
"""
import os, sys, threading, collections
DELAY = int(os.environ.get('TUREEN_SWEEP_DELAY_MS', '0'))
if DELAY:
    from gi.repository import GLib
    real = GLib.idle_add
    TRACKED = ('TureenControl', 'TureenLookup', 'TureenStorage', 'TureenDraft', 'TureenSettings',
               'TureenInference', 'TureenTransfer', 'TureenDiscovery')
    queue, lock, counter = collections.deque(), threading.Lock(), [0]

    def idle_add(function, *args, **kwargs):
        thread = threading.current_thread()
        if thread is threading.main_thread() or thread.name.startswith(TRACKED):
            return real(function, *args, **kwargs)
        with lock:
            counter[0] += 1
            mine = counter[0]
            queue.append((mine, function, args))

        def fire():
            while True:
                with lock:
                    if not queue or queue[0][0] > mine:
                        return False
                    _n, fn, a = queue.popleft()
                again = fn(*a)
                if again:
                    real(fn, *a)
        return GLib.timeout_add(DELAY, fire)
    GLib.idle_add = idle_add
    import atexit
    atexit.register(lambda: sys.stderr.write('SWEEP delayed handoffs: %d\n' % counter[0]))

import runpy
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name='__main__')
