"""WP-58 part 4: drawing on the real display of the user's session, from inside `flatpak build` (whose sandbox
has the session's Wayland socket at /run/user/<uid>/wayland-0 and the GPU, from the build folder's metadata).

    python3 wdisplay.py WAYLAND-SOCKET [ITEMS...]     items: tests rendering review frame resize (the first four by default)

Each item is a process of its own, under `dbus-run-session` (a private bus), with HOME, the XDG folders and
TMPDIR in a folder of `_build/wp58_out`, XDG_RUNTIME_DIR there too (so Tureen's runtime folder can never be the
real one), and the display named by the socket's absolute path in WAYLAND_DISPLAY. Settings in memory. Each has a
deadline; one that overruns is ended through the pidfd of the exact process (the Python child of
`dbus-run-session`), said, and the remaining items are not run.
"""
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as c  # noqa: E402

TESTS = ['test_model_conversation.ConversationUITests.test_layout_resizes_and_long_settings_stay_scrollable',
         'test_response_layout.ResponseLayoutTests.test_chat_code_and_api_details_use_available_width_and_resize',
         'test_response_layout.ResponseLayoutTests.test_comparison_responses_fill_equal_columns_and_resize']
RESOURCE = str(c.ROOT / '_build' / 'src' / 'tureen.gresource')
OUT = c.RAW / 'display.jsonl'


def children(pid):
    try:
        with open(f'/proc/{pid}/task/{pid}/children') as file:
            return [int(part) for part in file.read().split()]
    except OSError:
        return []


def run(name, argv, folders, socket, deadline, trace=''):
    env = c.child_env(folders, trace, {'WAYLAND_DISPLAY': socket, 'GDK_BACKEND': 'wayland',
                                       'TMPDIR': folders['base'], 'PYTHONDONTWRITEBYTECODE': '1'})
    env.pop('DISPLAY', None)
    began = c.now()
    process = subprocess.Popen(['dbus-run-session', '--', sys.executable, *argv], env=env, cwd=str(c.ROOT),
                               stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    watched = c.Watched(process.pid, process)
    overran = False
    try:
        out, _ = process.communicate(timeout=deadline)
    except subprocess.TimeoutExpired:
        overran = True
        for child in children(process.pid):
            try:
                inner = c.Watched(child)
                inner.signal(signal.SIGTERM)
                inner.wait(10)
                inner.signal(signal.SIGKILL)
                inner.close()
            except ProcessLookupError:
                pass
        out, _ = process.communicate(timeout=30)
    watched.wait(5)
    record = {'item': name, 'argv': argv, 'code': process.returncode, 'overran': overran,
              'seconds': (watched.exited or c.now()) - began, 'output': out.decode(errors='replace')[-12000:]}
    watched.close()
    return record


def main(argv):
    signal.alarm(1500)
    c.become_subreaper()
    socket = argv[0]
    items = argv[1:] or ['tests', 'rendering', 'review', 'frame']
    if not os.path.isabs(socket) or not os.path.exists(socket):
        print('no display socket at', socket)
        return 2
    folders = c.make_base('display')
    os.chdir(str(c.ROOT))
    for item in items:
        if item == 'tests':
            record = run('layout tests', [str(HERE / 'wtests.py'), str(c.ROOT), RESOURCE, *TESTS], folders, socket, 240)
        elif item == 'resize':
            record = run('resize probe', [str(HERE / 'wresize.py')], folders, socket, 30)
        elif item == 'rendering':
            out = os.path.join(folders['base'], 'rendering-benchmark.json')
            record = run('benchmark_rendering', ['tools/benchmark_rendering.py', '--resource', RESOURCE,
                                                 '--output', out], folders, socket, 240)
            record['result'] = json.loads(Path(out).read_text()) if os.path.exists(out) else None
        elif item == 'review':
            out = os.path.join(folders['base'], 'shots')
            record = run('review_layout', ['tools/review_layout.py', '--resource', RESOURCE, '--output', out],
                         folders, socket, 280)
            report = os.path.join(out, 'layout-report.json')
            record['result'] = json.loads(Path(report).read_text()) if os.path.exists(report) else None
            record['captures'] = sorted(os.listdir(out)) if os.path.isdir(out) else []
        elif item == 'frame':
            existing = c.make_base('fexisting')
            for rep in range(6):
                frame = dict(existing, runtime=c.make_base('frt')['runtime'])
                trace = os.path.join(frame['base'], f'trace-{rep}.jsonl')
                options = ['--app', '--life', '60', '--grace', '0.5']
                record = run(f'first frame {rep}', [str(HERE / 'wframe.py'), frame['runtime'], frame['data'], *options],
                             frame, socket, 45, trace)
                began_marks = c.read_trace(trace)
                record['marks'] = began_marks
                daemon = c.first(began_marks, 'exec', 'daemon')
                if daemon is not None:
                    try:
                        watched = c.Watched(daemon['pid'])
                        record['daemon_end'] = watched.end(10)
                        watched.close()
                    except ProcessLookupError:
                        record['daemon_end'] = 'gone'
                record['rep'] = rep
                c.append(OUT, record)
                print(record['item'], record['code'], record['overran'], round(record['seconds'], 3), flush=True)
                if record['overran']:
                    return 1
            continue
        c.append(OUT, record)
        print(record['item'], record['code'], record['overran'], round(record['seconds'], 3), flush=True)
        if record['overran']:
            return 1
    left = c.leftovers([folders['base'], str(c.OUT)])
    c.append(OUT, {'item': 'leftovers', 'left': left})
    print('left', left)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
