"""Step 12's real check (WP-281), the lead's, and the base of those after it (`check_plans.py`, `check_notes.py`): a scratch store with hosts made
from the keys given on standard input (a JSON object, name to key; kept in this process alone, never printed or written), a run waited for and its
questions answered. Started by `run.sh` alone.

usage: check_named.py list
       check_named.py run HOST MODEL [--writer HOST MODEL] [--context N] [--task WORDS]
HOST is one of: openai openrouter vercel anthropic google lmstudio ollama."""
import contextlib
import io
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'tests'))
sys.dont_write_bytecode = True

import gettext  # noqa: E402

gettext.install('tureen')
os.environ.setdefault('GSETTINGS_BACKEND', 'memory')
os.environ.setdefault('GSETTINGS_SCHEMA_DIR', str(ROOT / '_build' / 'data'))

import gi  # noqa: E402

gi.require_version('Soup', '3.0')
from gi.repository import Gio  # noqa: E402

RESOURCE = ROOT / '_build' / 'src' / 'tureen.gresource'
if RESOURCE.exists():
    Gio.Resource.load(str(RESOURCE))._register()

from host_kit import MemoryKeys  # noqa: E402
from src.agent import request as agent_request  # noqa: E402
from src.engine import events as ev  # noqa: E402
from src.engine import records as rec  # noqa: E402
from src.keys import CredentialError  # noqa: E402
from src.providers import registry  # noqa: E402
from src.runtime import Runtime  # noqa: E402

KEYS = json.loads(sys.stdin.read() or '{}')
# (the word on the command line, the provider's kind, a fixed id, the address where the type has none of its own)
HOSTS = [('openai', 'openai_official', 'c0ffee00-0000-4000-8000-000000000001', None),
         ('openrouter', 'openrouter', 'c0ffee00-0000-4000-8000-000000000002', None),
         ('vercel', 'vercel', 'c0ffee00-0000-4000-8000-000000000003', None),
         ('anthropic', 'anthropic', 'c0ffee00-0000-4000-8000-000000000004', None),
         ('google', 'gemini', 'c0ffee00-0000-4000-8000-000000000005', None),
         ('lmstudio', 'lmstudio', 'c0ffee00-0000-4000-8000-000000000006', 'http://10.0.0.136:1234'),
         ('ollama', 'ollama', 'c0ffee00-0000-4000-8000-000000000007', 'http://10.0.0.136:11434')]
BY_ID = {host_id: word for word, _kind, host_id, _url in HOSTS}
ID_OF = {word: host_id for word, _kind, host_id, _url in HOSTS}
TASK = ("Using our tools, generate a short story about two friends, a parakeet and a hawk, using OpenAI's Luna.")
TOOLS = ['list_models', 'generate_text', 'generate_image', 'decide', 'search_collection', 'read_result',
         'view_image', 'update_plan']
DEADLINE = 300


class Keys(MemoryKeys):
    def has_session(self, host_id):
        return bool(KEYS.get(BY_ID.get(host_id, '')))

    def lookup(self, host_id, reference, cancellable=None):
        key = KEYS.get(BY_ID.get(host_id, ''), '')
        if not key.strip():
            raise CredentialError('No key for this host.')
        try:
            return self.validate(key.strip())
        except Exception:
            raise CredentialError('Not a key Tureen takes.') from None


def ours(event):
    return (event.get('metadata') or {}).get(ev.TUREEN) or {}


class Check:
    def __init__(self, folder):
        with contextlib.redirect_stdout(io.StringIO()):
            self.runtime = Runtime(os.path.join(folder, 'data'), credentials=Keys()).start()
        self.engine = self.runtime.engine
        self.app = self.runtime.context
        self.db = self.app.storage.db
        for word, kind, host_id, url in HOSTS:
            cls = registry.PROVIDERS[kind]
            if url is None and not KEYS.get(word):
                continue
            address = url or getattr(cls, 'fixed_url', None) or getattr(cls, 'default_url', None)
            self.db.hosts.add_host(host_id, getattr(cls, 'default_name', None) or cls.label, address,
                                   word == 'openai', provider=kind)

    def stop(self):
        self.runtime.stop()

    def models(self, word):
        host = self.app.storage.get_host(ID_OF[word])
        if not host:
            return None
        return list(self.app.services.catalog.models(self.app.connection(host), None))

    def listing(self):
        total = 0
        for word, _kind, _id, _url in HOSTS:
            try:
                found = self.models(word)
            except Exception as error:  # a host that does not answer
                print(f'{word}: no list ({type(error).__name__}: {str(error)[:160]})')
                continue
            if found is None:
                print(f'{word}: no host (no key given)')
                continue
            total += len(found)
            print(f'{word}: {len(found)} chat models')
            if word == 'openai':
                print('OPENAI-NAMES ' + json.dumps(sorted(name for name, _details in found)))
                for name, details in found:
                    low = name.lower()
                    if any(part in low for part in ('luna', 'nano', 'mini', 'sol')):
                        print(f'    {name}  {json.dumps({k: v for k, v in (details or {}).items() if k in ("capabilities", "context_length", "context", "model_info")})[:200]}')
            if word in ('lmstudio', 'ollama'):
                for name, details in found:
                    print(f'    {name}  {json.dumps(details, default=str)[:300]}')
            if word in ('openrouter', 'vercel'):
                for name, details in found:
                    low = name.lower()
                    if 'luna' in low or 'nano' in low or ':free' in low or low.endswith('-free'):
                        print(f'    {name}  {json.dumps(details, default=str)[:260]}')
        print(f'TOTAL chat models: {total}')

    def wait(self, task_id):
        deadline = time.monotonic() + DEADLINE
        while time.monotonic() < deadline:
            task = self.engine.get_task({'id': task_id})
            state = task['status']['state']
            if state in rec.TERMINAL or state in rec.WAITING:
                return task
            time.sleep(0.2)
        self.engine.cancel_task({'id': task_id})
        return self.engine.get_task({'id': task_id})

    def answer(self, task):
        """Each question the run waits on answered allow once, as the user answered on 2026-12-20; its words printed."""
        for number in range(6):
            if task['status']['state'] not in rec.WAITING:
                return task
            asked = self.engine.get_task({'id': task['id']})
            rows = self.db.runs.read_events(task['id'])
            interrupts = [item for row in rows if row['type'] == ev.RUN_FINISHED
                          for item in (row['event'].get('outcome') or {}).get('interrupts') or ()]
            last = [row for row in rows if row['type'] == ev.RUN_FINISHED][-1]['event']
            waiting = (last.get('outcome') or {}).get('interrupts') or []
            if not waiting:
                return task
            entries = []
            for item in waiting:
                meta = ours(item)
                options = [option.get('optionId') or option.get('id') for option in meta.get('options') or []]
                choice = 'allow_once' if 'allow_once' in options else options[-1]  # a limit reached is not raised: the run finishes
                print(f'  ASKED: {item.get("message", "")!r}')
                print(f'         reason={item.get("reason")} risk={meta.get("risk")} tool={meta.get("tool")} '
                      f'model={meta.get("model")} namedModel={meta.get("namedModel")} notes={meta.get("notes")} '
                      f'resultBytes={meta.get("resultBytes")} contextKnown={meta.get("contextKnown")} '
                      f'options={options}')
                print(f'         answered {choice}')
                entries.append(ev.resume_entry(item['id'], payload={'optionId': choice}))
            self.engine.send(rec.send_params(rec.resume_message(f'answer-{task["id"][:8]}-{number}', task['id'],
                                                                entries),
                                             if_generation_match=int(asked['generation'])))
            task = self.wait(task['id'])
        return task

    def run(self, word, model, writer, context, task_words):
        orchestrator = rec.target(ID_OF[word], model)
        if writer:
            self.engine.set_role({'name': 'writer', 'hostId': ID_OF[writer[0]], 'model': writer[1]})
        self.db.settings.set('limits.max_turns', 10)
        session = None
        if context:
            session = {'settings': {'context.num_ctx': context}}
        params = agent_request.send_params(task_words, orchestrator, tools=TOOLS, session_settings=session)
        task = self.wait(self.engine.send(params)['id'])
        task = self.answer(task)
        self.report(task)

    def report(self, task):
        stored = self.db.runs.read_events(task['id'])
        rows = [dict(row['event'], _content=row.get('content')) for row in stored]
        print(f'== run {task["id"][:8]}: {task["status"]["state"].removeprefix("TASK_STATE_")}')
        args = {}
        names = {}
        said = ''
        for event in rows:
            kind = event['type']
            if kind == ev.TOOL_CALL_START:
                names[event['toolCallId']] = event.get('toolCallName')
                args[event['toolCallId']] = event.get('_content') or ''
            elif kind == ev.TEXT_MESSAGE_START and event.get('role') == 'assistant':
                said = event.get('_content') or ''
            elif kind == ev.TOOL_CALL_RESULT:
                call = event.get('toolCallId')
                meta = ours(event)
                content = event.get('content')
                text = content if isinstance(content, str) else json.dumps(content)
                print(f'  CALL {names.get(call)} {args.get(call, "")[:300] + " ... " + args.get(call, "")[-260:]}')
                print(f'    -> ending={meta.get("ending")} code={meta.get("code")} host={meta.get("host")} '
                      f'model={meta.get("model")} namedModel={meta.get("namedModel")} cost={meta.get("cost")} '
                      f'allowedBy={meta.get("allowedBy")} bytes={len(text.encode())}')
                print('    ' + text[:900].replace('\n', '\n    '))
            elif kind == ev.TEXT_MESSAGE_END:
                meta = ours(event)
                print(f'  REPLY END {json.dumps(meta, default=str)[:700]}')
            elif kind == ev.RUN_ERROR:
                print(f'  RUN ERROR {event.get("message")}')
        whole = self.engine.get_task({'id': task['id']})
        words = ' '.join(part.get('text', '') for artifact in whole.get('artifacts') or []
                         for part in artifact.get('parts', []) if isinstance(part, dict)).strip()
        if not words:
            words = said
        if not words:
            message = whole['status'].get('message') or {}
            words = ' '.join(part.get('text', '') for part in message.get('parts', []) if isinstance(part, dict))
        print(f'  ANSWER: {words[:1500]}')


def main(argv):
    folder = os.environ['HOME']
    check = Check(folder)
    try:
        if argv[:1] == ['list']:
            check.listing()
            return 0
        if argv[:1] == ['run']:
            word, model = argv[1], argv[2]
            rest = argv[3:]
            writer = context = None
            task_words = TASK
            while rest:
                flag = rest.pop(0)
                if flag == '--writer':
                    writer = (rest.pop(0), rest.pop(0))
                elif flag == '--context':
                    context = int(rest.pop(0))
                elif flag == '--task':
                    task_words = rest.pop(0)
            check.run(word, model, writer, context, task_words)
            return 0
        raise SystemExit(__doc__)
    finally:
        check.stop()


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
