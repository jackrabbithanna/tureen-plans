"""Step 6's closing trial (WP-163), with the user's go-ahead of 2026-12-05: one real MCP server, Microsoft Learn's
public one over Streamable HTTP (no sign-in), tried once in a test daemon with temporary folders through the calls
the servers page makes; then `find_tools` (WP-160) in one agent run of a free OpenRouter model, with the limit set
below the server's tools so that the run searches. The key is read from the test key file into the daemon's
in-memory keys and never printed. Everything said is printed; nothing may be left running.

    D=$PWD/docs/new-features/development/tools
    flatpak build --share=network --filesystem=$D --filesystem=~/.config/tureen-test:ro _flatpak sh -c \
      'meson compile -C _build >/dev/null && PYTHONDONTWRITEBYTECODE=1 timeout 900 dbus-run-session -- \
       python3 '"$D"'/trial_6.py "$PWD"'
"""
import json
import os
import sys
import time
import unittest
import uuid

ROOT = os.path.abspath(sys.argv[1])
KEY_FILE = os.path.expanduser('~/.config/tureen-test/openrouter.key')  # read before HOME is a temporary folder
sys.path[:0] = [ROOT, os.path.join(ROOT, 'tests')]
os.chdir(ROOT)

import test_cli_commands as c  # noqa: E402
from src import flatpak  # noqa: E402
from src.engine import records as rec  # noqa: E402
from src.settings_registry import MCP_MAX_TOOLS  # noqa: E402

flatpak.FLATPAK_INFO = os.path.join(ROOT, 'no-such-file')
URL = 'https://learn.microsoft.com/api/mcp'
MODEL = 'nvidia/nemotron-3.5-lightning:free'
RUN_SECONDS = 400


def say(*parts):
    print(*parts, flush=True)


class Trial(c.Case):
    EXTRA = ()

    def until_job(self, job_id, seconds=120):
        end = time.monotonic() + seconds
        while True:
            job = self.client().get_job({'id': job_id})
            if job and job.get('state') in ('completed', 'failed', 'cancelled'):
                return job
            self.assertLess(time.monotonic(), end, 'the test did not end')
            time.sleep(0.2)

    def test_trial(self):
        client = self.client()
        fields = {'name': 'learn', 'transport': 'http', 'url': URL}
        job = self.until_job(client.test_server(dict(fields))['jobId'])
        tools = (job.get('result') or {}).get('tools') or []
        say('== servers/test:', job.get('state'), json.dumps(job.get('error'))[:400] if job.get('error') else '')
        for tool in tools:
            say('   tool:', tool['name'], '|', (tool.get('description') or '')[:160].replace('\n', ' '),
                '| readOnly:', tool.get('readOnly'))
        self.assertEqual(job.get('state'), 'completed')
        added = client.add_server(dict(fields, isEnabled=True, trust='never_ask'))
        server = added.get('server', added)
        say('== servers/accept:', client.accept_server_tools({'id': server['id'], 'jobId': job['id']}))
        got = client.get_server({'id': server['id']})
        got = got.get('server', got)
        say('== servers/get:', json.dumps({key: value for key, value in got.items() if key != 'tools'})[:1200])

        status, out, err = self.tureen('tools', 'list')
        say(f'\n$ tureen tools list\n[status {status}]\n{out}{err}')
        listed = [tool for tool in client.list_tools({})['tools'] if tool.get('outside')]
        names = [tool['name'] for tool in listed]
        search = next((tool for tool in listed if 'search' in tool['name']), listed[0])
        required = (search.get('inputSchema') or {}).get('required') or []
        arguments = {name: 'Python venv module' for name in required} or {'query': 'Python venv module'}
        argv = ['tools', 'call', search['name'], '--args', json.dumps(arguments)]
        status, out, err = self.tureen(*argv)
        say(f'\n$ tureen {" ".join(argv)}\n[status {status}]\n{out[:2500]}{err[:1000]}')

        # find_tools with a real model: the limit below the server's tools, every one chosen.
        client.set_setting({'key': MCP_MAX_TOOLS, 'value': 1})
        with open(KEY_FILE, encoding='utf-8') as file:
            key = file.read().strip()
        host = client.add_host({'name': 'OpenRouter', 'url': 'https://openrouter.ai/api', 'provider': 'openrouter',
                                'apiKey': key})
        del key
        host = host.get('host', host)
        record = rec.request_record('agent', target=rec.target(host['id'], MODEL), tools=names)
        prompt = ('Use find_tools to find a tool that searches Microsoft Learn documentation, then use that tool to '
                  'look up how to create a Python virtual environment with the venv module. Answer in one sentence.')
        message = rec.message(str(uuid.uuid4()), rec.ROLE_USER, [rec.text_part(prompt)])
        task = client.send(rec.send_params(message, record))
        end = time.monotonic() + RUN_SECONDS
        while True:
            task = client.get_task({'id': task['id']})
            if task['status']['state'] in (*rec.TERMINAL, *rec.WAITING) or time.monotonic() > end:
                break
            time.sleep(1)
        say('\n== the run:', task['status']['state'], json.dumps(task['status'].get('message'))[:600])
        if task['status']['state'] not in rec.TERMINAL:
            client.cancel_task({'id': task['id']})
        status, out, err = self.tureen('history', 'show', task['contextId'])
        say(f'\n$ tureen history show\n[status {status}]\n{out[:6000]}{err[:500]}')
        log = client.connection.call('servers/log', {'id': server['id']}, c.WAIT)
        say('\n== servers/log (tail)\n' + (log.get('text') or '')[-3000:])


if __name__ == '__main__':
    c.setUpModule()
    try:
        result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Trial))
    finally:
        c.tearDownModule()
    say('\nLEFT RUNNING: nothing' if result.wasSuccessful() else '\nSEE ABOVE')
    sys.exit(0 if result.wasSuccessful() else 1)
