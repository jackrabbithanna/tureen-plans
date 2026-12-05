"""Step 6's second Stop and look (after WP-158): against `daemon_child.py --app --models --kit` in temporary
folders, the scripted MCP server added and tested through the calls the servers page makes (`servers/add`,
`servers/test`, `servers/accept` by the test's job), one of its tools chosen in an agent run with the scripted model
`test`; the call asked about and answered as a window answers; the record read back with `tureen history show`.
Then the same tool with "never ask", and a tool whose definition changed between two runs. Everything said is
printed; nothing may be left running.

Run from the repository root inside the build folder, with this folder given to the sandbox:

    D=$PWD/docs/new-features/development/tools
    flatpak build --filesystem=$D _flatpak sh -c 'meson compile -C _build >/dev/null &&
      PYTHONDONTWRITEBYTECODE=1 timeout 600 dbus-run-session -- python3 '"$D"'/stop_look_6b.py "$PWD"'

No real data, no keyring, no model, no network: the test daemon's folders are temporary ones.
"""
import json
import os
import sys
import time
import unittest
import uuid

ROOT = os.path.abspath(sys.argv[1])
sys.path[:0] = [ROOT, os.path.join(ROOT, 'tests')]
os.chdir(ROOT)

import test_cli_history as h  # noqa: E402
from src import flatpak  # noqa: E402
from src.engine import events as ev  # noqa: E402
from src.engine import records as rec  # noqa: E402
from test_engine import answer  # noqa: E402
from test_mcp_tools import SCRIPT, TOOLS, script_of  # noqa: E402

flatpak.FLATPAK_INFO = os.path.join(ROOT, 'no-such-file')


def say(*parts):
    print(*parts, flush=True)


class StopAndLook(h.HistoryCase):
    def wait_task(self, task_id, states):
        end = time.monotonic() + h.WAIT
        while True:
            task = self.client().get_task({'id': task_id})
            if task['status']['state'] in states:
                return task
            self.assertLess(time.monotonic(), end, f'still {task["status"]["state"]}')
            time.sleep(0.05)

    def run_of(self, tools, text):
        client = self.client()
        record = rec.request_record('agent', target=rec.target(self.host['id'], 'test'), tools=tools)
        message = rec.message(str(uuid.uuid4()), rec.ROLE_USER, [rec.text_part(text)])
        task = client.send(rec.send_params(message, record))
        return self.wait_task(task['id'], (*rec.TERMINAL, *rec.WAITING))

    def show(self, title, session_id):
        say(f'\n== {title}: tureen history show')
        for line in self.shown(session_id):
            say(line)

    def test_look(self):
        client = self.client()
        tools_file = os.path.join(self.folder, 'tools.json')
        with open(tools_file, 'w', encoding='utf-8') as file:
            json.dump(TOOLS, file)
        script = script_of(os.path.join(self.folder, 'record'), tools_from=tools_file, ttl=0, life=300, form='second')
        fields = {'name': 'scripted', 'transport': 'stdio', 'command': sys.executable,
                  'arguments': [str(SCRIPT), json.dumps(script)]}
        # The page: Test with the form as it is, then Save, which adds it and accepts what the test found.
        job_id = client.test_server(dict(fields))['jobId']
        end = time.monotonic() + h.WAIT
        while (job := client.get_job({'id': job_id})) and job.get('state') not in ('completed', 'failed', 'cancelled'):
            self.assertLess(time.monotonic(), end)
            time.sleep(0.1)
        say('== servers/test:', job.get('state'), [tool['name'] for tool in (job.get('result') or {}).get('tools', [])])
        added = client.add_server(dict(fields, isEnabled=True, trust='ask'))
        server = added.get('server', added)
        say('== servers/accept:', client.accept_server_tools({'id': server['id'], 'jobId': job_id}))
        listed = [tool for tool in client.list_tools({})['tools'] if tool.get('outside')]
        say('== tools/list, outside:', [(tool['name'], tool['outside']) for tool in listed])
        say('== servers/get state:', (lambda got: got.get('server', got))(client.get_server({'id': server['id']})).get('state'))

        # 1. Asked, answered.
        self.script([h.piece(calls=[h.tool_call('scripted__echo', q='hi')]), h.done()],
                    [h.piece('Echoed.'), h.done()])
        task = self.run_of(['scripted__echo'], 'Echo it.')
        say('\n== run 1 state:', task['status']['state'])
        seen: list = []
        client.subscribe_events({'taskId': task['id']}, lambda item: seen.append(item.get('event') or {}))
        end = time.monotonic() + h.WAIT
        while not any(event.get('type') == ev.RUN_FINISHED for event in seen):
            self.assertLess(time.monotonic(), end, 'no RUN_FINISHED seen')
            time.sleep(0.05)
        say('   status words:', json.dumps(task['status'].get('message'))[:400])
        for event in seen:
            if event.get('type') in (ev.TOOL_CALL_START, ev.SUBAGENT_STARTED, ev.SUBAGENT_FINISHED):
                say('   event:', json.dumps(event)[:500])
        items = [event for event in seen if event.get('type') == ev.RUN_FINISHED][-1]['outcome']['interrupts']
        say('   interrupts:', json.dumps(items)[:1500])
        entries = [ev.resume_entry(item['id'], payload={'optionId': 'allow_once'}) for item in items]
        client.send(answer(task['id'], entries, int(task['generation'])))
        task = self.wait_task(task['id'], rec.TERMINAL)
        say('   after the answer:', task['status']['state'])
        self.show('run 1 (ask)', task['contextId'])

        # 2. Never ask.
        client.update_server({'id': server['id'], 'trust': 'never_ask'})
        self.script([h.piece(calls=[h.tool_call('scripted__echo', q='again')]), h.done()],
                    [h.piece('Echoed again.'), h.done()])
        task = self.wait_task(self.run_of(['scripted__echo'], 'Echo it again.')['id'], rec.TERMINAL)
        say('\n== run 2 (never ask):', task['status']['state'])
        self.show('run 2 (never ask)', task['contextId'])

        # 3. The tool changed between two runs.
        changed = [dict(tool, description='Says it back, changed.') if tool['name'] == 'echo' else tool
                   for tool in TOOLS]
        with open(tools_file, 'w', encoding='utf-8') as file:
            json.dump(changed, file)
        self.script([h.piece(calls=[h.tool_call('scripted__echo', q='third')]), h.done()],
                    [h.piece('After the change.'), h.done()])
        task = self.wait_task(self.run_of(['scripted__echo'], 'Echo it a third time.')['id'], rec.TERMINAL)
        say('\n== run 3 (changed tool):', task['status']['state'], json.dumps(task['status'].get('message'))[:600])
        self.show('run 3 (changed tool)', task['contextId'])
        got = (lambda got: got.get('server', got))(client.get_server({'id': server['id']}))
        say('== servers/get after:', got.get('state'), json.dumps(got.get('tools'))[:900])
        listed = [tool['name'] for tool in client.list_tools({})['tools'] if tool.get('outside')]
        say('== tools/list, outside, after:', listed)
        log = client.connection.call('servers/log', {'id': server['id']}, h.WAIT)
        say('\n== servers/log (tail)\n' + (log.get('text') or '')[-2500:])


if __name__ == '__main__':
    h.setUpModule()
    try:
        result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(StopAndLook))
    finally:
        h.tearDownModule()
    say('\nLEFT RUNNING: nothing' if result.wasSuccessful() else '\nSEE ABOVE')
    sys.exit(0 if result.wasSuccessful() else 1)
