"""Step 7's closing trial (WP-190), with the user's go-ahead of 2026-12-06: one real model (Haiku 5.5 on OpenRouter)
in one New Agent run through `tureen run --folder`, in a scratch folder under BASE holding a made repository, against
a test daemon with temporary folders and keys in memory. The key is read from the test key file and never printed.
No process is signalled but by the test case's own exact-PID clean-up."""
import json, os, subprocess, sys, time, unittest
from pathlib import Path

ROOT = '/home/jackrabbithanna/Projects/tureen'
BASE = Path(sys.argv[1])
KEY_FILE = os.path.expanduser('~/.config/tureen-test/openrouter.key')
MODEL = 'anthropic/claude-haiku-5.5'
assert str(BASE).startswith('/var/tmp/tureen-wp190-') and BASE.is_dir()
tmp = BASE / 't'; tmp.mkdir(mode=0o700)
os.environ.update(TMPDIR=str(tmp), LANG='C.UTF-8', PYTHONDONTWRITEBYTECODE='1', PATH='/usr/bin:/bin',
                  DBUS_SESSION_BUS_ADDRESS='unix:path=' + str(BASE / 'no-bus'), GSETTINGS_BACKEND='memory')
for name in ('SSH_AUTH_SOCK', 'PYTHONPATH', 'GNOME_KEYRING_CONTROL', 'XDG_STATE_HOME'):
    os.environ.pop(name, None)
os.environ['XDG_STATE_HOME'] = str(BASE / 'state'); (BASE / 'state').mkdir()
import tempfile
tempfile.tempdir = str(tmp)
sys.dont_write_bytecode = True
sys.path[:0] = [ROOT, os.path.join(ROOT, 'tests')]
os.chdir(ROOT)
import test_cli_commands as c  # noqa: E402

work = BASE / 'work'; work.mkdir()
(work / 'calc.py').write_text('def add(a, b):\n    return a - b\n\n\ndef double(a):\n    return a * 2\n')
(work / 'test_calc.py').write_text('from calc import add, double\n\nassert add(2, 3) == 5, add(2, 3)\nassert double(4) == 8\nprint("tests pass")\n')
GIT_ENV = {'PATH': '/usr/bin:/bin', 'HOME': str(BASE / 'githome'), 'GIT_CONFIG_GLOBAL': '/dev/null',
           'GIT_CONFIG_NOSYSTEM': '1', 'GIT_CEILING_DIRECTORIES': str(BASE), 'GIT_DIR': str(work / '.git'),
           'GIT_WORK_TREE': str(work), 'LANG': 'C'}


def git(*args):
    done = subprocess.run(['/usr/bin/git', *args], cwd=str(work), env=GIT_ENV, capture_output=True, text=True,
                          timeout=30)
    return (done.stdout + done.stderr).strip()


def say(*parts):
    print(*parts, flush=True)


say('git init:', git('init', '-q', '-b', 'main'), git('config', 'user.name', 'Trial'),
    git('config', 'user.email', 'trial@example.invalid'), git('add', '-A'), git('commit', '-q', '-m', 'start'))
say(git('log', '--oneline'))
PROMPT = ('In the working folder, test_calc.py fails. Read calc.py, fix the bug with the smallest change, run '
          '`python3 test_calc.py` to check it passes, then commit the fix with the message "fix add". '
          'Answer in one sentence saying what you changed.')


class Trial(c.Case):
    def command(self):
        return ['/bin/sh', '-c', 'exec "$@" 2>>' + str(BASE / 'daemon.err'), 'sh', *super().command()]

    def test_trial(self):
        client = self.client()
        with open(KEY_FILE, encoding='utf-8') as file:
            key = file.read().strip()
        host = client.add_host({'name': 'OpenRouter', 'url': 'https://openrouter.ai/api', 'provider': 'openrouter',
                                'apiKey': key})
        del key
        listed = client.list_folders({})
        say('== containment:', json.dumps(listed.get('containment'))[:700])
        granted = client.add_folder({'path': str(work), 'shown': str(work), 'trust': 'trusted'})
        say('== granted:', json.dumps({k: v for k, v in granted.get('folder', granted).items()
                                       if k in ('path', 'trust', 'network', 'repositories')})[:500])
        started = time.monotonic()
        argv = ['run', PROMPT, '--folder', str(work), '--host', 'OpenRouter', '--model', MODEL, '--yes', 'write',
                '--yes', 'read', '--trace', '--save', '--max-turns', '12', '--no-stream']
        status, out, err = self.tureen(*argv)
        say(f'\n$ tureen run … [status {status}] in {time.monotonic() - started:.1f} s')
        say('--- standard error (trace)\n' + err[:12000])
        say('--- standard output (answer)\n' + out[:3000])
        say('\n== after: calc.py\n' + (work / 'calc.py').read_text())
        say('== git log:', git('log', '--oneline'))
        say('== git status:', git('status', '--porcelain') or '(clean)')
        say('== git show --stat:', git('show', '--stat', '--format=%an <%ae> %s'))
        done = subprocess.run(['/usr/bin/python3', 'test_calc.py'], cwd=str(work), capture_output=True, text=True,
                              timeout=30, env={'PATH': '/usr/bin:/bin'})
        say('== test_calc.py outside:', done.returncode, (done.stdout + done.stderr).strip())
        say('== work folder:', sorted(os.listdir(work)))
        status, out, err = self.tureen('history', 'list')
        say(f'\n$ tureen history list [status {status}]\n{out[:1500]}{err[:500]}')
        changes = client.connection.call('changes/list', {}, c.WAIT) if hasattr(client, 'connection') else {}
        say('== changes/list:', json.dumps(changes)[:1500])


if __name__ == '__main__':
    c.setUpModule()
    try:
        result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Trial))
    finally:
        for base in c.BASES:
            for at, _d, files in os.walk(base):
                for f in files:
                    if f.endswith(('.log', '.err')) or 'log' in at:
                        say('FILE', os.path.join(at, f)); say(open(os.path.join(at, f), errors='replace').read()[-3000:])
        c.tearDownModule()
    say('\nLEFT RUNNING: nothing' if result.wasSuccessful() else '\nSEE ABOVE')
    sys.exit(0 if result.wasSuccessful() else 1)
