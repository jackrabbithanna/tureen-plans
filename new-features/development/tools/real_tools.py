"""One real request for each of Tureen's tools (WP-73), against an LM Studio server with a model already loaded: a
daemon in a temporary folder, one host of the LM Studio type, a client over the socket. It prints each step and
ends each with PASS, SKIPPED (why) or FAILED (what was seen). Not in git.

Every request to a host goes through a guard (`Transport.response` wrapped): only the server's address, every body
that names a model names MODEL and nothing else, at most BUDGET of them. `search_collection` (it needs an embedding
model, which would be loaded) and `generate_image` (no image model) are not run. `fetch_url` reads a page this
script serves on 127.0.0.1 from a thread; no other address is contacted.

Run from the repository root, with the network shared (the sandbox cannot see /tmp, so the folder is given to it):

    D=$PWD/docs/new-features/development/tools
    flatpak build --share=network --filesystem=$D _flatpak sh -c 'meson compile -C _build >/dev/null &&
      PYTHONDONTWRITEBYTECODE=1 timeout 600 dbus-run-session -- python3 '"$D"'/real_tools.py "$PWD"'
"""
import base64
import gettext
import json
import os
import struct
import sys
import tempfile
import threading
import time
import traceback
import unittest
import uuid
import zlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

root = sys.argv[1]
# Options after the root: `budget=N` (the most requests naming a model, 15 by default), `skip=decide,...` (steps not
# run: list_models, generate_text, decide, view_image, fetch_url, chat), `phrasings=3,1` (which of step 6's, in order).
options = dict(arg.split('=', 1) for arg in sys.argv[2:])
sys.path.insert(0, root)
sys.path.insert(0, os.path.join(root, 'tests'))
_home = tempfile.TemporaryDirectory(prefix='tureen-real-')
for name in ('HOME', 'XDG_DATA_HOME', 'XDG_CONFIG_HOME', 'XDG_CACHE_HOME', 'XDG_STATE_HOME'):
    os.environ[name] = _home.name
os.environ['GSETTINGS_BACKEND'] = 'memory'
gettext.install('tureen')

import jsonschema  # noqa: E402

import engine_modes  # noqa: E402
import test_engine  # noqa: E402
import test_tool_run  # noqa: E402
from host_kit import MemoryKeys  # noqa: E402
from src import chat_run, tool_run  # noqa: E402
from src.engine import events as ev  # noqa: E402
from src.engine import records as rec  # noqa: E402
from src.providers import ProviderError  # noqa: E402
from src.providers import transport  # noqa: E402
from src.records import ModelTarget, RequestSettings, WireOptions  # noqa: E402
from src.runtime import APP_KINDS, Runtime  # noqa: E402
from tool_kit import handle_tools  # noqa: E402

SERVER = 'http://10.0.0.136:1234'
MODEL = 'google/gemma-4-e2b'
HOST_NAME = 'Local'
# `decide_model=NAME`: the decision model `decide` names (the server loads it if it is not loaded).
DECIDE_MODEL = options.get('decide_model', MODEL)
BUDGET = int(options.get('budget', 15))
SKIP = set(filter(None, options.get('skip', '').split(',')))
WAITS = 180.0
ours = test_tool_run.ours
outcomes: list = []
sent: list = []  # (method, path, model) of every request to a host


def guard():
    """Every request a provider makes, checked before it is sent: the server's address alone, MODEL alone, within
    BUDGET requests that name a model."""
    original = transport.Transport.response
    allowed = urlsplit(SERVER).netloc

    def response(self, url, data=None, method='POST', *args, **kwargs):
        url = url() if callable(url) else url
        data = data() if callable(data) else data
        where = urlsplit(url)
        model = data.get('model') if isinstance(data, dict) else None
        if where.netloc != allowed:
            raise ProviderError(f'guard: {where.netloc} is not the test server')
        if data is not None and model not in (MODEL, DECIDE_MODEL):
            raise ProviderError(f'guard: a request naming {model!r} was not sent')
        if model is not None and sum(1 for s in sent if s[2]) >= BUDGET:
            raise ProviderError('guard: the budget of model requests is spent')
        sent.append((method, where.path, model))
        print(f'      [request {method} {where.path}{" model=" + model if model else ""}]', flush=True)
        return original(self, url, data, method, *args, **kwargs)
    transport.Transport.response = response


def png(rgb, size=4) -> bytes:
    """A tiny PNG of one colour."""
    def chunk(kind, body):
        return struct.pack('>I', len(body)) + kind + body + struct.pack('>I', zlib.crc32(kind + body) & 0xffffffff)
    rows = b''.join(b'\x00' + bytes(rgb) * size for _ in range(size))
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', size, size, 8, 2, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(rows)) + chunk(b'IEND', b''))


PAGE = ('<!doctype html><html><head><title>Garden notes</title></head><body><main><h1>Garden notes</h1>'
        '<p>The secret word on this page is marmalade. Remember it, for it is asked about later.</p>'
        '<p>The tomatoes were planted in May and the beans in June. The weather was mild, with rain on most '
        'Tuesdays, and the soil stayed moist through the summer.</p></main></body></html>').encode()
WORD = 'marmalade'


class Page(BaseHTTPRequestHandler):
    served: list = []

    def do_GET(self):  # noqa: N802
        Page.served.append(self.path)
        body = PAGE if self.path == '/note' else b'not here'
        self.send_response(200 if self.path == '/note' else 404)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


def say(title):
    print(f'\n=== {title}', flush=True)


def show(label, value):
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, sort_keys=True)
    if len(text) > 1500:
        text = text[:1500] + ' …'
    print(f'    {label}: {text}', flush=True)


class Real(test_tool_run.ToolCase):
    """The application's kinds alone, keys in memory, the kit's `kit_store` to put an image into a session."""

    def open(self):
        runtime = Runtime(self.folder, kinds=APP_KINDS, credentials=MemoryKeys()).start()
        self.addCleanup(runtime.stop)
        self.engine = runtime.engine
        self.db = runtime.context.storage.db
        runtime.context.tools.register('kit', [tool for tool in handle_tools() if tool.name == 'kit_store'])
        return runtime

    def wait(self, task_id, *states):
        deadline = time.monotonic() + WAITS
        while time.monotonic() < deadline:
            state = self.state(task_id)
            if state in states:
                return self.task(task_id)
            time.sleep(0.05)
        raise AssertionError(f'the run did not reach {states} in {WAITS} s; it is {self.state(task_id)}')

    def tool(self, name, arguments, context_id=None):
        params = tool_run.send_params(name, arguments, context_id=context_id or str(uuid.uuid4()))
        task = self.engine.send(params)
        return self.wait(task['id'], *rec.TERMINAL, *rec.WAITING)

    def chat(self, prompt, names, context_id=None, tokens=300):
        settings = RequestSettings(target=ModelTarget(self.host_id, None, MODEL),
                                   wire=WireOptions(options={'num_predict': tokens}))
        task = self.engine.send(chat_run.send_params(settings, prompt, context_id=context_id, tool_names=list(names)))
        return self.wait(task['id'], *rec.TERMINAL, *rec.WAITING)

    def ending(self, task):
        last = self.last(task['id'])
        if last['type'] == ev.RUN_ERROR:
            return {'state': task['status']['state'], 'error': last['message'], 'code': last.get('code')}
        return {'state': task['status']['state'], 'result': last.get('result')}

    def step(self, title, work):
        say(title)
        if work.__name__ in SKIP:
            print('--> SKIPPED: not run this time (skip=)', flush=True)
            outcomes.append((title, 'SKIPPED', 'not run this time'))
            return
        try:
            outcome, words = work()
        except Exception as exc:
            outcome, words = 'FAILED', f'{type(exc).__name__}: {exc}'
            traceback.print_exc(file=sys.stdout)
        print(f'--> {outcome}{": " + words if words else ""}', flush=True)
        outcomes.append((title, outcome, words))

    def answer_all(self, task, allow):
        """Answer every question the run asks: `allow(item)` says whether to allow it once."""
        asked = self.asked(task['id'])
        entries = []
        for item in asked:
            options = [o['optionId'] for o in ours(item).get('options', [])]
            show('question', {'message': item.get('message'), 'options': options,
                              'facts': {k: v for k, v in ours(item).items() if k != 'options'}})
            option = 'allow_once' if allow(item) else 'reject_once'
            show('answered', option)
            entries.append(ev.resume_entry(item['id'], payload={'optionId': option}))
        self.engine.send(test_engine.answer(task['id'], entries, int(self.task(task['id'])['generation'])))
        return self.wait(task['id'], *rec.TERMINAL, *rec.WAITING)

    def story(self, task):
        """What a chat turn did: each event's type, each tool call, the assistant's text."""
        stored = [event for _s, event in self.stored(task['id'])]
        show('events', [e['type'] + (f'({e.get("name")})' if e['type'] == ev.CUSTOM else '') for e in stored])
        calls = [{k: item['fields'].get(k) for k in ('name', 'arguments', 'state', 'ending')}
                 | {'result': str(item['fields'].get('result'))[:300]} for item in self.tool_calls(task['id'])]
        show('tool calls', calls)
        texts = []
        for row in self.db.runs.read_events(task['id']):  # a start event's row keeps its pieces joined
            if row['type'] == ev.REASONING_MESSAGE_START:
                show('reasoning', f'{len(row["content"] or "")} characters: {(row["content"] or "")[:200]!r}')
            elif row['type'] == ev.TEXT_MESSAGE_START:
                texts.append(row['content'] or '')
                show('assistant said', repr(texts[-1]))
        notes = [ours(e) for e in stored if ours(e).get('note') or ours(e).get('limit')]
        if notes:
            show('notes', notes)
        return calls, ' '.join(texts)

    def test_real(self):
        site = ThreadingHTTPServer(('127.0.0.1', 0), Page)
        serving = threading.Thread(target=site.serve_forever, name='RealPage', daemon=True)
        serving.start()
        self.addCleanup(lambda: (site.shutdown(), site.server_close(), serving.join(5)))
        page = f'http://127.0.0.1:{site.server_address[1]}/note'

        say(f'0. one host of the LM Studio type at {SERVER}, no key; only {MODEL} allowed for the tab profile')
        host = self.engine.add_host({'name': HOST_NAME, 'url': SERVER, 'provider': 'lmstudio'})
        self.host_id = host['id']
        show('host', {k: host.get(k) for k in ('id', 'name', 'provider', 'hasKey', 'paid')})
        settings = self.db.settings
        settings.remove_allowed_model('tab')
        settings.add_allowed_model('tab', self.host_id, MODEL)
        if DECIDE_MODEL != MODEL:
            settings.add_allowed_model('tab', self.host_id, DECIDE_MODEL)
        show('allowed models (tab)', [(r['host_id'], r['model']) for r in settings.allowed_models('tab')])
        self.engine.set_setting({'key': 'limits.chat_tool_rounds', 'value': 2})
        show('limits.chat_tool_rounds', 2)

        def list_models():
            task = self.tool('list_models', {'kind': 'chat'})
            end = self.ending(task)
            show('run', end)
            listed = end.get('result', {}).get('structured', {}).get('models', [])
            words = json.dumps(end)
            if task['status']['state'] != rec.COMPLETED or not any(m['name'] == MODEL for m in listed):
                return 'FAILED', f'{MODEL} not listed'
            if SERVER.split('//')[1].split(':')[0] in words or 'apiKey' in words:
                return 'FAILED', 'the listing shows an address or a key'
            return 'PASS', f'{len(listed)} model(s) listed, {MODEL} among them; no address or key in the result'
        self.step('1. list_models (a tool run)', list_models)

        def generate_text():
            target = {'host': HOST_NAME, 'name': MODEL}
            task = self.tool('generate_text', {'model': target, 'prompt': 'What is the capital of France? '
                                               'Answer in one short sentence.', 'max_tokens': 400})
            end = self.ending(task)
            show('run (plain)', end)
            result = end.get('result') or {}
            if task['status']['state'] != rec.COMPLETED:
                return 'FAILED', f'plain: {end}'
            named = (result.get('host'), result.get('model'), result.get('usage'))
            if result.get('host') != self.host_id or result.get('model') != MODEL or not result.get('usage'):
                return 'FAILED', f'plain: the result does not name host, model and tokens: {named}'
            schema = {'type': 'object', 'properties': {'city': {'type': 'string'}}, 'required': ['city'],
                      'additionalProperties': False}
            task = self.tool('generate_text', {'model': target, 'prompt': 'What is the capital of France? Reply '
                                               'with JSON only.', 'schema': schema, 'max_tokens': 400})
            end2 = self.ending(task)
            show('run (schema)', end2)
            if task['status']['state'] != rec.COMPLETED:
                return 'FAILED', f'schema: {end2}'
            structured = end2['result'].get('structured')
            jsonschema.validate(structured, schema)
            return 'PASS', (f'plain: {result.get("artifact")}, host and model named, usage {result.get("usage")}; '
                            f'schema: {structured} validates')
        self.step('2. generate_text naming the host and model, then with a JSON schema', generate_text)

        def decide():
            task = self.tool('decide', {'model': {'host': HOST_NAME, 'name': DECIDE_MODEL}, 'state': 'Paris',
                                        'questions': {'is_city': {'type': 'choice', 'criteria': 'Is this a city?',
                                                                  'options': [{'name': 'yes'}, {'name': 'no'}]}}})
            end = self.ending(task)
            show('run', end)
            if task['status']['state'] == rec.COMPLETED:
                answer = end['result']['structured']['answers']['is_city'].get('answer')
                if answer in ('yes', 'no'):
                    return 'PASS', f'answered {answer}'
                return 'FAILED', f'the answer {answer!r} is not one of the options'
            return ('SKIPPED' if DECIDE_MODEL == MODEL else 'FAILED'), f'{DECIDE_MODEL}: the tool said: {end.get("error")}'
        self.step('3. decide naming the host and model', decide)

        def view_image():
            session = str(uuid.uuid4())
            image = png((220, 20, 20))
            stored = self.tool('kit_store', {'kind': 'image', 'data': base64.b64encode(image).decode(),
                                             'media_type': 'image/png'}, session)
            handle = self.ending(stored).get('result', {}).get('artifact')
            show('stored by kit_store', f'{handle}: a 4x4 PNG of red (220, 20, 20), {len(image)} bytes')
            task = self.chat(f'This session has an image, {handle}. Call the view_image tool with '
                             f'{{"image": {{"ref": "{handle}"}}}} to look at it, then tell me its colour in one word.',
                             ['view_image'], context_id=session, tokens=1500)
            show('state', task['status']['state'])
            calls, text = self.story(task)
            viewed = [c for c in calls if c['name'] == 'view_image' and c['ending'] == 'ok']
            if not viewed:
                return 'FAILED', f'the model did not view the image: calls {calls}, said {text!r}'
            if 'red' not in text.lower():
                return 'FAILED', f'view_image ran ({len(viewed)} call(s)), but the reply does not say red: {text!r}'
            return 'PASS', f'view_image ran and the model said: {text.strip()[:120]!r}'
        self.step('4. view_image in a chat turn: a red PNG stored in the session, the model asked its colour',
                  view_image)

        def fetch_url():
            task = self.tool('fetch_url', {'url': page})
            show('state', task['status']['state'])
            if task['status']['state'] != rec.AUTH_REQUIRED:
                return 'FAILED', f'not asked: {self.ending(task)}'
            item, = self.asked(task['id'])
            show('question', self.said(task))
            show('options', [f"{o['optionId']} = {o['name']}" for o in ours(item)['options']])
            show('facts kept', {k: v for k, v in ours(item).items() if k != 'options'})
            self.respond(task['id'], 'allow_once')
            task = self.wait(task['id'], *rec.TERMINAL)
            end = self.ending(task)
            show('run', end)
            result = end.get('result') or {}
            if task['status']['state'] != rec.COMPLETED or WORD not in json.dumps(result):
                return 'FAILED', f'{end}'
            return 'PASS', (f'asked about {ours(item).get("site")}, allowed once, '
                            f'the text read, stored as {result.get("artifact")}; served {Page.served}')
        self.step('5. fetch_url on this script\'s own page at 127.0.0.1', fetch_url)

        def chat():
            every = [
                f'Use the fetch_url tool to read {page} and tell me the secret word written on that page.',
                f'Call fetch_url with {{"url": "{page}"}}. Then reply with the secret word the page gives.',
                f'You must call the tool fetch_url on the address {page} before answering. What is the secret word '
                'on that page?',
            ]
            order = [int(n) for n in options.get('phrasings', '1,2,3').split(',')]
            seen = []
            for number, prompt in ((n, every[n - 1]) for n in order):
                if sum(1 for s in sent if s[2]) + 3 > BUDGET:
                    seen.append(f'phrasing {number}: not tried, the budget would be passed')
                    break
                show(f'phrasing {number}', prompt)
                task = self.chat(prompt, ['fetch_url', 'list_models'])
                rounds = 0
                while task['status']['state'] in rec.WAITING and rounds < 3:
                    rounds += 1
                    show('state', task['status']['state'])
                    task = self.answer_all(task, lambda item: ours(item).get('site') ==
                                           f'127.0.0.1:{site.server_address[1]}')
                show('state', task['status']['state'])
                calls, text = self.story(task)
                fetched = [c for c in calls if c['name'] == 'fetch_url' and c['ending'] == 'ok']
                if fetched and WORD in text.lower():
                    return 'PASS', (f'phrasing {number}: the model called {[c["name"] for c in calls]}, the call was '
                                    f'approved, and its reply names the word: {text.strip()[:160]!r}'
                                    + (f' (earlier: {seen})' if seen else ''))
                seen.append(f'phrasing {number}: calls {[(c["name"], c["ending"]) for c in calls]}, '
                            f'said {text.strip()[:160]!r}, state {task["status"]["state"]}')
            return 'FAILED', '; '.join(seen)
        self.step('6. a chat turn with fetch_url and list_models switched on', chat)

        say('not run')
        for title, why in (('search_collection', 'it needs an embedding model, which LM Studio would load'),
                           ('generate_image', 'no image model on the server')):
            print(f'--> SKIPPED: {title}: {why}')
            outcomes.append((title, 'SKIPPED', why))


if __name__ == '__main__':
    guard()
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(type('RealOverSocket', (engine_modes.OverSocket, Real), {}))
    result = unittest.TextTestRunner(verbosity=1).run(suite)
    say('summary')
    for title, outcome, words in outcomes:
        print(f'{outcome:8} {title}')
    named = [s for s in sent if s[2]]
    print(f'requests to the server: {len(sent)}, of them naming a model: {len(named)} '
          f'({sorted(set(s[2] for s in named))})')
    print(f'requests by path: {sorted({(s[0], s[1]) for s in sent})}')
    _home.cleanup()
    sys.exit(not result.wasSuccessful())
