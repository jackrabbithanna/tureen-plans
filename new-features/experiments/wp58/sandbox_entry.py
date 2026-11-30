"""WP-58: what entering the Flatpak build folder's sandbox costs, timed from the host: `flatpak build _flatpak CMD`
from spawn to exit, against the same command inside (the figures of `run.py` are all inside). `flatpak build` is not
`flatpak run` (no installed app here), so this is an analogue of what `flatpak run` adds; D4 measured `flatpak run`
at about 115 to 145 ms on this machine.

    python3 sandbox_entry.py REPS     (on the host, from the repository root)
"""
import json
import statistics
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]


def timed(argv):
    began = time.monotonic()
    subprocess.run(argv, cwd=str(ROOT), stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                   stderr=subprocess.DEVNULL, timeout=60, check=True)
    return time.monotonic() - began


def main(reps):
    cases = {'flatpak build _flatpak true': ['flatpak', 'build', '_flatpak', 'true'],
             'flatpak build _flatpak python3 -c pass': ['flatpak', 'build', '_flatpak', 'python3', '-c', 'pass'],
             'flatpak build _flatpak python3 -c "import json, sys"': ['flatpak', 'build', '_flatpak', 'python3', '-c',
                                                                      'import json, sys'],
             'host python3 -c pass': [sys.executable, '-c', 'pass']}
    timed(cases['flatpak build _flatpak true'])  # the first, apart
    out = HERE / 'raw' / 'sandbox_entry.jsonl'
    for name, argv in cases.items():
        times = [timed(argv) for _ in range(reps)]
        line = {'case': name, 'times_s': times, 'median': statistics.median(times), 'min': min(times),
                'max': max(times), 'n': len(times)}
        with open(out, 'a') as file:
            file.write(json.dumps(line) + '\n')
        print(json.dumps(line))
    inside = ('import json, subprocess, sys, time\n'
              'out = []\n'
              'for _ in range(%d):\n'
              '    began = time.monotonic()\n'
              '    subprocess.run([sys.executable, "-c", "pass"], check=True)\n'
              '    out.append(time.monotonic() - began)\n'
              'print(json.dumps(out))\n' % reps)
    found = subprocess.run(['flatpak', 'build', '_flatpak', 'python3', '-c', inside], cwd=str(ROOT),
                           capture_output=True, text=True, timeout=120, check=True)
    times = json.loads(found.stdout.strip().splitlines()[-1])
    line = {'case': 'inside the sandbox: python3 -c pass', 'times_s': times, 'median': statistics.median(times),
            'min': min(times), 'max': max(times), 'n': len(times)}
    with open(out, 'a') as file:
        file.write(json.dumps(line) + '\n')
    print(json.dumps(line))


if __name__ == '__main__':
    main(int(sys.argv[1]))
