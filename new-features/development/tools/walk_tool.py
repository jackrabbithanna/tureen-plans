"""One test tool end to end, as one story (the "Stop and look" walk after WP-65): a daemon in a temporary folder,
the test kit's tools, a client over the socket. It prints each step; every step is also asserted. Not in git.

Run from the repository root (the sandbox cannot see /tmp):

    D=$PWD/docs/new-features/development/tools
    flatpak build --filesystem=$D _flatpak sh -c 'meson compile -C _build >/dev/null &&
      PYTHONDONTWRITEBYTECODE=1 timeout 300 dbus-run-session -- python3 '"$D"'/walk_tool.py "$PWD"'
"""
import gettext
import json
import os
import sys
import tempfile
import unittest

root = sys.argv[1]
sys.path.insert(0, root)
sys.path.insert(0, os.path.join(root, 'tests'))
_home = tempfile.TemporaryDirectory(prefix='tureen-walk-')
for name in ('HOME', 'XDG_DATA_HOME', 'XDG_CONFIG_HOME', 'XDG_CACHE_HOME', 'XDG_STATE_HOME'):
    os.environ[name] = _home.name
os.environ['GSETTINGS_BACKEND'] = 'memory'
gettext.install('tureen')

import engine_modes  # noqa: E402
import test_tool_run  # noqa: E402
from src import tool_run  # noqa: E402
from src.engine import events as ev  # noqa: E402
from src.engine import reader as rd  # noqa: E402
from src.engine import records as rec  # noqa: E402

ours = test_tool_run.ours
A, B, C = 'https://docs.example.org/a', 'https://ads.example.net/x', 'https://third.example.com/'


def say(title):
    print(f'\n=== {title}')


def show(label, value):
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, sort_keys=True)
    print(f'    {label}: {text}')


class Walk(engine_modes.OverSocket, test_tool_run.ToolCase):
    def question(self, task_id):
        waiting = self.reach(task_id, rec.AUTH_REQUIRED)
        item, = self.asked(task_id)
        show('state', waiting['status']['state'])
        show('question', self.said(waiting))
        show('options', [f"{o['optionId']} = {o['name']}" for o in ours(item)['options']])
        show('facts kept', {k: v for k, v in ours(item).items() if k != 'options'})
        return item

    def ended(self, task_id, state):
        self.reach(task_id, state)
        last = self.last(task_id)
        call, = self.tool_calls(task_id)
        result = [e for _s, e in self.stored(task_id) if e['type'] == ev.TOOL_CALL_RESULT][-1]
        show('state', state)
        show('events', [e['type'] for _s, e in self.stored(task_id)])
        show('tool-call item', {k: call['fields'].get(k) for k in ('name', 'state', 'ending', 'result')})
        show('result metadata', {k: ours(result).get(k) for k in ('ending', 'code', 'allowedBy', 'answer', 'site')
                                 if ours(result).get(k) is not None})
        if last['type'] == ev.RUN_ERROR:
            show('run failed', {'code': last.get('code'), 'message': last['message']})
        else:
            show('run result', last['result'])
        return last

    def rules(self):
        found = self.engine.list_rules({})['rules']
        for rule in found:
            show('rule', {k: rule.get(k) for k in ('id', 'kind', 'effect', 'tool', 'site', 'profile', 'addedBy',
                                                    'addedProfile', 'lastUsedAt') if rule.get(k) is not None}
                 | {'addedRef is the run': rule.get('addedRef') in self.runs})
        if not found:
            show('rules', 'none')
        return found

    def test_walk(self):
        site = self.kit['kit_site']
        self.runs = set()

        say('1. tools/list: the tool in MCP\'s shape, with no risk class')
        listed = {tool['name']: tool for tool in self.engine.list_tools({})['tools']}
        show('tools', list(listed))
        show('kit_site', listed['kit_site'])
        self.assertNotIn('risk', json.dumps(listed['kit_site']))

        say(f'2. a tab calls kit_site on {A}: the run waits and asks')
        first = self.call('kit_site', {'url': A})['id']
        self.runs.add(first)
        item = self.question(first)
        self.assertEqual(ours(item)['site'], 'docs.example.org')
        self.assertEqual(site.calls, [])

        say('3. the daemon is restarted while the question waits')
        self.restart()
        item = self.question(first)
        show('tool has run', bool(site.calls))

        say('4. the answer: Always Allow This Site')
        self.respond(first, 'allow_site')
        self.ended(first, rec.COMPLETED)
        self.assertEqual(site.calls, [{'url': A}])
        allow, = self.rules()
        self.assertEqual((allow['kind'], allow['effect'], allow['site'], allow['addedRef']),
                         ('site', 'allow', 'docs.example.org', first))

        say('5. the same call again: no question, allowed by the rule')
        again = self.call('kit_site', {'url': A})['id']
        last = self.ended(again, rec.COMPLETED)
        self.assertEqual(len(site.calls), 2)
        self.assertIsNotNone(self.rules()[0]['lastUsedAt'])

        say(f'6. another site, {B}: asked again; the answer is Never Allow')
        other = self.call('kit_site', {'url': B})['id']
        self.runs.add(other)
        self.question(other)
        self.respond(other, ('reject_always', 'Not that site.'))
        last = self.ended(other, rec.FAILED)
        self.assertEqual(last['code'], tool_run.REJECTED)
        self.assertEqual(len(site.calls), 2)
        self.assertEqual(sorted((r['effect'], r['site']) for r in self.rules()),
                         [('allow', 'docs.example.org'), ('deny', 'ads.example.net')])

        say('7a. that site again, from the cli profile: refused by the deny rule')
        last = self.ended(self.call('kit_site', {'url': B}, profile='cli')['id'], rec.FAILED)
        self.assertEqual(last['code'], tool_run.REFUSED)
        say(f'7b. a third site, {C}, from the cli profile: nobody to ask')
        last = self.ended(self.call('kit_site', {'url': C}, profile='cli')['id'], rec.FAILED)
        self.assertEqual(last['code'], tool_run.NOBODY)
        say('7c. the allowed site from the cli profile: the rule lets it through')
        self.ended(self.call('kit_site', {'url': A}, profile='cli')['id'], rec.COMPLETED)
        self.assertEqual(len(site.calls), 3)

        say('8. rules/delete on the allow rule; the first call asks again, and nobody answers')
        show('deleted', self.engine.delete_rule({'id': allow['id']}))
        self.rules()
        asked = self.call('kit_site', {'url': A})['id']
        self.question(asked)
        self.respond(asked, None)
        last = self.ended(asked, rec.FAILED)
        self.assertEqual(last['code'], tool_run.UNANSWERED)
        self.assertEqual(len(site.calls), 3)

        say('9. the history lists none of these sessions')
        sessions = self.engine.list_sessions({})
        show('sessions/list', sessions)
        self.assertEqual(sessions['sessions'], [])
        show('the tool ran', f'{len(site.calls)} times: {[c["url"] for c in site.calls]}')


if __name__ == '__main__':
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(Walk)
    result = unittest.TextTestRunner(verbosity=1).run(suite)
    _home.cleanup()
    sys.exit(not result.wasSuccessful())
