"""Does a WebSocket reuse more of the prompt on a ChatGPT plan than Tureen's requests over HTTP do?

One invented task, five short files read one at a time and then a one-word answer, is run in three ways with the same tool
definitions Tureen offers an agent:

  http     as Tureen sends it today: a new HTTP request for each reply, with the whole conversation
  ws-full  one WebSocket for all the replies, still with the whole conversation each time
  ws       one WebSocket, and after the first reply only what is new (`previous_response_id`)

From the repository, with Tureen signed in to ChatGPT:

  .venv/bin/python3 docs/new-features/experiments/ws-trial/trial.py

It says what it will send and asks before it sends anything. `--ways http,ws` leaves one out, `--api-key FILE` uses an API
key and not the plan.

Two more modes, of step 21's WP-404:

  --waits   how long a kept connection helps: the same task on one WebSocket (`ws-full`), with a silence before each reply
            (none, none, 90 seconds, 5 minutes, 15 minutes), then the last reply on a new connection. Six requests, about
            80,000 input tokens and 25 minutes. `--rests 0,0,5,5,5` gives other silences.
  --bounds  with `--api-key` only: how large a request a WebSocket takes (invented images of noise, 2 to 32 MB), eight
            connections at once, and what comes back for a faulty request, a second request during a reply and a
            connection closed in the middle of one. No tool definitions are sent.

It reads Tureen's sign-in from the keyring and changes nothing there: it never renews it, for a refresh token serves once
and is the daemon's to use. The access token goes to api.openai.com alone and is never printed or kept. Nothing of a
project, a chat or a file is sent. Only figures are written, in `out/`.
"""
import argparse
import json
import random
import secrets
import sqlite3
import statistics
import sys
import time
from collections import deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT))

import gi  # noqa: E402

gi.require_version('Soup', '3.0')
gi.require_version('Secret', '1')
from gi.repository import Gio, GLib, Soup  # noqa: E402

from src.chatgpt_oauth import Failed  # noqa: E402
from src.chatgpt_records import Records  # noqa: E402
from src.credentials import CredentialStore  # noqa: E402
from src.providers import chatgpt  # noqa: E402
from src.providers import chatgpt_tools as functions  # noqa: E402
from src.providers.openai_platform import read_event  # noqa: E402
from src.providers.transport import ProviderError, Transport  # noqa: E402

HTTP = 'https://api.openai.com/v1/responses'
SOCKET = 'wss://api.openai.com/v1/responses'
WAYS = ('http', 'ws-full', 'ws')
FILES = ('one.txt', 'two.txt', 'three.txt', 'four.txt', 'five.txt')
REPLIES = len(FILES) + 1
WORDS = ('timer kettle signal window label button minute second value widget layout margin colour circle start pause '
         'reset sound alarm entry').split()
TOKENS = 13_000  # about what one reply's prompt holds, by the API-key runs
SECONDS = 120
LEFT = 5 * 60  # what an access token must still have to live
RESTS = (0, 0, 90, 300, 900)  # --waits: the seconds of silence before each reply on the first connection
SIZES = (2, 4, 8, 16, 32)  # --bounds: megabytes of images in one request
AT_ONCE = 8
MOST_INPUT = 60_000  # --bounds ends where one request counted more tokens than this


class Stop(Exception):
    """The trial ends here, for the reason it says."""


# The sign-in, read and never changed.

def plan_token(folder, keys, needed=LEFT):
    """The access token of the one signed-in ChatGPT host in `folder`, with `needed` seconds still to live."""
    try:
        db = sqlite3.connect(f'file:{folder}/tureen.db?mode=ro', uri=True)
        hosts = [row[0] for row in db.execute("SELECT id FROM hosts WHERE provider='chatgpt'")]
        db.close()
    except sqlite3.Error as error:
        raise Stop(f'Tureen\'s database could not be read: {error}') from None
    found = []
    for host in hosts:
        try:
            records = Records(folder, keys, host)
            if records.state == 'signedIn':
                found.append(records.read().tokens)
        except Failed as error:
            raise Stop(f'The sign-in could not be read from the keyring ({error.code}).') from None
    if len(found) != 1 or found[0] is None:
        raise Stop(f'One signed-in ChatGPT host is needed, and there are {len(found)}. Sign in under Manage Hosts first.')
    tokens = found[0]
    if not tokens.plan:
        raise Stop('This sign-in does not allow use of the ChatGPT plan.')
    left = tokens.received_at + tokens.expires_in - time.time()
    if left <= 0:
        raise Stop('The access token has run out. Send any message on the ChatGPT host in Tureen, which renews it, then '
                   'run this again.')
    if left < needed:
        raise Stop(f'The access token has {int(left)} seconds left, and the trial needs {int(needed)}. Wait '
                   f'{int(left)} seconds, send any message on the ChatGPT host in Tureen, which renews it, then run this '
                   'again at once.')
    return tokens.access_token


# The two ways of sending. Each gives a reply's events as they come.

def refused(status, decoded, secret):
    """The server's refusal in one line, the token cut out of its words."""
    raw = decoded if isinstance(decoded, dict) else {}
    response = raw.get('response') if isinstance(raw.get('response'), dict) else {}
    error = raw.get('error') or response.get('error') or raw.get('detail') or raw
    if isinstance(error, dict):
        said = {name: error[name] for name in ('code', 'param', 'type', 'message') if error.get(name)}
    else:
        said = {'detail': str(error)}
    words = json.dumps(said, ensure_ascii=False)[:600].replace(secret, '[token]')
    return Stop(f'refused, status {status or raw.get("status") or "none"}: {words}')


class Http:
    def __init__(self, secret):
        self.secret = secret

    def events(self, body):
        def prepare(message, _cancellable):
            message.add_flags(Soup.MessageFlags.NO_REDIRECT)
            message.get_request_headers().replace('Authorization', 'Bearer ' + self.secret)
            return self.secret
        try:
            for event in Transport().stream_lines(HTTP, body, SECONDS, decode=read_event, prepare=prepare,
                                                  failure=lambda status, said: refused(status, said, self.secret)):
                if event is not None:
                    yield event
        except ProviderError as error:
            raise Stop(f'the connection failed: {error}') from None

    def size(self, body):
        return len(json.dumps(body))

    def close(self):
        pass


class Socket:
    """One WebSocket for a whole conversation, on libsoup as Tureen would have it."""

    def __init__(self, secret, url=SOCKET):
        self.secret = secret
        self.came: deque = deque()
        self.context = GLib.MainContext.default()
        self.cancel = Gio.Cancellable()
        self.connection = None
        self.closed = None
        self.session = Soup.Session()
        message = Soup.Message.new('GET', url)
        message.add_flags(Soup.MessageFlags.NO_REDIRECT)
        message.get_request_headers().replace('Authorization', 'Bearer ' + secret)

        def connected(session, result):
            try:
                self.connection = session.websocket_connect_finish(result)
            except GLib.Error as error:
                self.closed = f'status {int(message.get_status())}: {error.message}'.replace(secret, '[token]')
        self.session.websocket_connect_async(message, None, [], GLib.PRIORITY_DEFAULT, self.cancel, connected)
        self._until(lambda: self.connection or self.closed, 'the WebSocket did not open')
        if self.connection is None:
            raise Stop(f'the WebSocket was refused, {self.closed}')
        self.connection.set_max_incoming_payload_size(32 * 1024 * 1024)  # libsoup's own bound is 128 KiB
        self.connection.set_keepalive_interval(30)
        self.connection.connect('message', self._message)
        self.connection.connect('closed', self._closed)
        self.connection.connect('error', lambda _connection, error: setattr(self, 'closed', error.message))

    def _message(self, _connection, _kind, data):
        self.came.append(data.get_data())

    def _closed(self, connection):
        self.closed = self.closed or f'code {connection.get_close_code()} {connection.get_close_data() or ""}'.strip()

    def _until(self, done, words):
        until = time.monotonic() + SECONDS
        timer = GLib.timeout_add(200, lambda: GLib.SOURCE_CONTINUE)  # so that the wait looks at the clock
        try:
            while not done():
                if time.monotonic() > until:
                    raise Stop(f'{words} within {SECONDS} seconds')
                self.context.iteration(True)
        finally:
            GLib.source_remove(timer)

    @staticmethod
    def sent(body):
        return json.dumps({'type': 'response.create', **{name: value for name, value in body.items() if name != 'stream'}})

    def send(self, body):
        if self.closed:
            raise Stop(f'the WebSocket was closed: {self.closed}'.replace(self.secret, '[token]'))
        self.connection.send_text(self.sent(body))

    def events(self, body):
        self.send(body)
        yield from self.read()

    def read(self):
        """The events of the reply under way."""
        while True:
            self._until(lambda: self.came or self.closed, 'no answer came')
            if not self.came:
                raise Stop(f'the WebSocket was closed: {self.closed}'.replace(self.secret, '[token]'))
            try:
                event = json.loads(self.came.popleft())
            except ValueError:
                raise Stop('the server sent what is not JSON') from None
            yield event
            if event.get('type') in ('response.completed', 'response.failed', 'response.incomplete', 'error'):
                return

    def size(self, body):
        return len(self.sent(body))

    def rest(self, seconds):
        """Send nothing for `seconds`, the main loop running so that pings are answered. The second at which the
        connection was found closed, and why; None where it still stands."""
        began = said = time.monotonic()
        timer = GLib.timeout_add(500, lambda: GLib.SOURCE_CONTINUE)
        try:
            while time.monotonic() - began < seconds:
                if self.closed:
                    return round(time.monotonic() - began), str(self.closed).replace(self.secret, '[token]')
                if time.monotonic() - said >= 60:
                    said = time.monotonic()
                    print(f'    {int(seconds - (said - began))} s of silence left', flush=True)
                self.context.iteration(True)
        finally:
            GLib.source_remove(timer)
        return None

    def close(self):
        if self.connection is not None and self.connection.get_state() == Soup.WebsocketState.OPEN:
            self.connection.close(Soup.WebsocketCloseCode.NORMAL, None)
            until = time.monotonic() + 2
            while not self.closed and time.monotonic() < until:
                self.context.iteration(False)
                time.sleep(.01)
        self.cancel.cancel()
        self.session.abort()


# The task.

def file_text(name):
    chosen = random.Random(name)
    return ' '.join(chosen.choice(WORDS) for _ in range(900))


def tools_for(mark, path=None):
    """Tureen's tool definitions, the first marked so that no way finds what another left in the cache."""
    tools = json.loads((path or HERE / 'tools.json').read_text())
    first = tools[0]['tools'][0]
    first['description'] = f'({mark}) {first["description"]}'
    return tools


def ask(sender, body, secret, tally):
    """Send `body` and read its reply: (its message as Tureen keeps it, the response's id). `tally` takes the figures."""
    round_ = functions.Round(body)
    began, first, said = time.monotonic(), None, ''
    tally.update(sentKB=round(sender.size(body) / 1024, 1))
    for event in sender.events(body):
        first = first or time.monotonic()
        kind = event.get('type')
        if kind in ('error', 'response.failed', 'response.incomplete') or event.get('error'):
            raise refused(None, event, secret)
        if kind == 'response.output_text.delta':
            event['length'] = len(event.get('delta') or '')
            said += event.get('delta') or ''
        try:
            round_.take(event)
            if kind != 'response.completed':
                continue
            response = event['response']
            made = round_.finish(response, secret, None)
        except (TypeError, ValueError, KeyError, RecursionError) as error:
            raise Stop(f'Tureen\'s own check of the reply did not pass at {kind} ({type(error).__name__})') from None
        usage = response.get('usage') or {}
        details = usage.get('input_tokens_details') or {}
        tally.update(input=usage.get('input_tokens') or 0, cached=details.get('cached_tokens') or 0,
                     written=details.get('cache_write_tokens') or 0, output=usage.get('output_tokens') or 0,
                     firstEvent=round(first - began, 2), seconds=round(time.monotonic() - began, 2),
                     server={name: value for name, value in response.items()
                             if name in ('service_tier', 'prompt_cache_retention', 'prompt_cache_options')},
                     calls=[call['function']['arguments'].get('path') for call in made.get('tool_calls', ())])
        message = dict(role='assistant', content=said)
        if made.get('tool_calls'):
            message['tool_calls'] = made['tool_calls']
        if made.get('carried'):
            message['carried'] = [{name: value for name, value in part.items() if name != 'registration'}
                                  for part in made['carried']]
        return message, response.get('id')
    raise Stop('the reply ended before it was complete')


def run(way, model, secret, mark, tools_path=None):
    """The replies' figures, and why the run ended early if it did."""
    tools = tools_for(f'{way} {mark}', tools_path)
    history = [dict(role='system', content=f'You help the user with a task. Work one step at a time. ({way} {mark})'),
               dict(role='user', content='In this folder are ' + ', '.join(FILES) + '. Read them with the read tool, one file '
                    'in each reply and in that order. When you have read all five, answer with the single word done.')]
    figures: list = []
    sender = None
    previous = None
    print(f'\n{way}', flush=True)
    try:
        sender = Http(secret) if way == 'http' else Socket(secret)
        for number in range(1, REPLIES + 1):
            body = chatgpt.responses_body(model, history, thinking='low')
            body.update(tools=tools, include=['web_search_call.action.sources'])
            sent = body
            if way == 'ws' and previous:
                # The reply before is the server's already: only the results that follow it are new.
                last = max(index for index, item in enumerate(body['input']) if item.get('type') == functions.CALL)
                sent = dict(body, input=body['input'][last + 1:], previous_response_id=previous)
            tally: dict = {}
            message, previous = ask(sender, sent, secret, tally)
            tally['before'] = figures[-1]['input'] if figures else 0
            figures.append(tally)
            share = 100 * tally['cached'] // max(1, tally['input'])
            print(f'  reply {number}: {tally["input"]:>6} in, {tally["cached"]:>6} cached ({share:>2}%), '
                  f'{tally["written"]:>6} written, {tally["output"]:>4} out, {tally["seconds"]:>5} s, '
                  f'{tally["sentKB"]:>5} KB sent', flush=True)
            history.append(message)
            if not message.get('tool_calls'):
                break
            for call in message['tool_calls']:
                path = str(call['function']['arguments'].get('path', '')).rsplit('/', 1)[-1]
                history.append(dict(role='tool', tool_call_id=call['id'], tool_name=call['function']['name'],
                                    content=file_text(path) if path in FILES else ' '.join(FILES)))
        return figures, None
    except Stop as error:
        print(f'  ended: {error}', flush=True)
        return figures, str(error)
    finally:
        if sender is not None:
            sender.close()


def waits(model, secret, mark, rests, tools_path=None):
    """One conversation on one WebSocket, a silence before each reply, and one more reply on a new connection."""
    tools = tools_for(f'waits {mark}', tools_path)
    history = [dict(role='system', content=f'You help the user with a task. Work one step at a time. (waits {mark})'),
               dict(role='user', content='In this folder are ' + ', '.join(FILES) + '. Read them with the read tool, one file '
                    'in each reply and in that order. When you have read all five, answer with the single word done.')]
    figures: list = []
    sender, connection = None, 1
    try:
        sender = Socket(secret)
        opened = time.monotonic()
        for number, rest in enumerate((*rests, None), 1):
            tally: dict = dict(connection=connection, rested=rest or 0)
            if rest is None:
                # Whether a new connection finds what the old one left in the cache.
                tally['connectionAge'] = round(time.monotonic() - opened)
                sender.close()
                sender, connection, opened = Socket(secret), connection + 1, time.monotonic()
                tally.update(connection=connection, new=True)
                print('  a new connection', flush=True)
            elif rest:
                print(f'  {rest} s of silence', flush=True)
                lost = sender.rest(rest)
                if lost:
                    print(f'  the connection was closed after {lost[0]} s: {lost[1]}', flush=True)
                    tally.update(lostAfter=lost[0], lostWhy=lost[1][:200])
                    sender.close()
                    sender, connection, opened = Socket(secret), connection + 1, time.monotonic()
                    tally.update(connection=connection, new=True)
            body = chatgpt.responses_body(model, history, thinking='low')
            body.update(tools=tools, include=['web_search_call.action.sources'])
            message, _ = ask(sender, body, secret, tally)
            tally['before'] = figures[-1]['input'] if figures else 0
            figures.append(tally)
            share = 100 * tally['cached'] // max(1, tally['input'])
            print(f'  reply {number}: connection {tally["connection"]}, after {tally["rested"]:>3} s: {tally["input"]:>6} in, '
                  f'{tally["cached"]:>6} cached ({share:>2}%), {tally["written"]:>6} written, {tally["seconds"]:>5} s',
                  flush=True)
            history.append(message)
            for call in message.get('tool_calls', ()):
                path = str(call['function']['arguments'].get('path', '')).rsplit('/', 1)[-1]
                history.append(dict(role='tool', tool_call_id=call['id'], tool_name=call['function']['name'],
                                    content=file_text(path) if path in FILES else ' '.join(FILES)))
            if not message.get('tool_calls'):
                # The model ended early: the conversation goes on, so that every silence is measured.
                history.append(dict(role='user', content=file_text(f'more {number}') + '\nAnswer once more with the '
                                    'single word done.'))
        return figures, None
    except Stop as error:
        print(f'  ended: {error}', flush=True)
        return figures, str(error)
    finally:
        if sender is not None:
            sender.close()


def waits_summary(figures):
    print(f'\n{"reply":>5} {"connection":>10} {"silence":>8} {"input":>8} {"cached":>8} {"share":>6} {"of what was sent before":>24}')
    for number, row in enumerate(figures, 1):
        before = min(row['before'], row['input'])
        print(f'{number:>5} {str(row["connection"]) + (" new" if row.get("new") else ""):>10} {row["rested"]:>6} s '
              f'{row["input"]:>8} {row["cached"]:>8} {100 * row["cached"] // max(1, row["input"]):>5}% '
              + (f'{100 * row["cached"] // before:>23}%' if before else f'{"":>24}'))


# The bounds, on an API key.

def noise_png(side):
    """A PNG of `side` by `side` points of noise, which no compression makes smaller."""
    import struct
    import zlib

    def chunk(kind, data):
        return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))
    chosen = random.Random(side)
    rows = b''.join(b'\0' + chosen.randbytes(side * 3) for _ in range(side))
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', side, side, 8, 2, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(rows, 0)) + chunk(b'IEND', b''))


def plain_body(model, text, images=()):
    content = [{'type': 'input_text', 'text': text}]
    content += [{'type': 'input_image', 'image_url': 'data:image/png;base64,' + image, 'detail': 'low'} for image in images]
    return {'model': model, 'input': [{'role': 'user', 'content': content}], 'stream': True, 'store': False,
            'reasoning': {'effort': 'low'}}


def shape(event, secret):
    """What an event says of a fault, with no text of a reply."""
    response = event.get('response') if isinstance(event.get('response'), dict) else {}
    error = event.get('error') or response.get('error') or {}
    said = {'type': event.get('type'), 'status': event.get('status'), 'responseStatus': response.get('status'),
            'keys': sorted(event)[:12]}
    if isinstance(error, dict):
        said['error'] = {name: str(error[name])[:300].replace(secret, '[token]') for name in ('code', 'param', 'type', 'message')
                         if error.get(name)}
    elif error:
        said['error'] = str(error)[:300].replace(secret, '[token]')
    if response.get('incomplete_details'):
        said['incomplete'] = response['incomplete_details']
    return {name: value for name, value in said.items() if value is not None}


def one_reply(sender, body, secret):
    """Send `body`: what came of it, in figures."""
    began = time.monotonic()
    tally: dict = dict(sentMB=round(sender.size(body) / 1048576, 2))
    try:
        for event in sender.events(body):
            kind = event.get('type')
            if kind == 'response.completed':
                usage = event['response'].get('usage') or {}
                tally.update(ok=True, input=usage.get('input_tokens') or 0, output=usage.get('output_tokens') or 0)
            elif kind in ('error', 'response.failed', 'response.incomplete') or event.get('error'):
                tally.update(ok=False, said=shape(event, secret))
    except Stop as error:
        tally.update(ok=False, ended=str(error)[:400])
    tally['seconds'] = round(time.monotonic() - began, 2)
    return tally


def bounds(model, secret):
    import base64
    found: dict = dict(sizes=[], atOnce=[], faults={})
    image = base64.b64encode(noise_png(707)).decode()  # 1.5 MB of noise, 2 MB as text
    each = len(image) / 1048576

    print('\nsizes', flush=True)
    passed, sizes = 0, list(SIZES)
    while sizes:
        megabytes = sizes.pop(0)
        body = plain_body(model, 'Answer with the single word ok.', [image] * max(1, round(megabytes / each)))
        for route, make in (('ws', Socket), ('http', Http)):
            sender = None
            try:
                sender = make(secret)
                tally = one_reply(sender, body, secret)
            except Stop as error:
                tally = dict(ok=False, ended=str(error)[:400])
            finally:
                if sender is not None:
                    sender.close()
            tally.update(route=route, megabytes=megabytes, images=len(body['input'][0]['content']) - 1)
            found['sizes'].append(tally)
            print(f'  {megabytes:>2} MB over {route}: {json.dumps({k: v for k, v in tally.items() if k not in ("route", "megabytes")})}',
                  flush=True)
            if tally.get('ok') or route == 'http':
                break  # HTTP is asked only where the WebSocket refused
        if tally.get('input', 0) > MOST_INPUT:
            print('  the images count for more tokens than expected: the larger sizes are left out', flush=True)
            break
        if found['sizes'][-1].get('ok') and found['sizes'][-1]['route'] == 'ws':
            passed = megabytes
        elif megabytes - passed > 4 and not any(row['megabytes'] == (megabytes + passed) // 2 for row in found['sizes']):
            sizes = [(megabytes + passed) // 2]  # once more, half way
        else:
            break
    del body, image

    print(f'\n{AT_ONCE} connections at once', flush=True)
    senders: list = []
    try:
        for number in range(AT_ONCE):
            senders.append(Socket(secret))
        began = time.monotonic()
        for number, sender in enumerate(senders):
            sender.send(plain_body(model, f'Answer with the single number {number}.'))
        for number, sender in enumerate(senders):
            tally = dict(connection=number + 1)
            try:
                for event in sender.read():
                    if event.get('type') == 'response.completed':
                        tally.update(ok=True, seconds=round(time.monotonic() - began, 2))
                    elif event.get('type') in ('error', 'response.failed', 'response.incomplete'):
                        tally.update(ok=False, said=shape(event, secret))
            except Stop as error:
                tally.update(ok=False, ended=str(error)[:400])
            found['atOnce'].append(tally)
            print(f'  {json.dumps(tally)}', flush=True)
    except Stop as error:
        found['atOnce'].append(dict(opened=len(senders), ended=str(error)[:400]))
        print(f'  after {len(senders)} connections: {error}', flush=True)
    finally:
        for sender in senders:
            sender.close()

    print('\nfaults', flush=True)
    faults = found['faults']
    sender = None
    try:
        sender = Socket(secret)
        events = []
        for event in sender.events(plain_body('no-such-model-of-the-trial', 'Answer with the single word ok.')):
            events.append(shape(event, secret))
        faults['unknownModel'] = dict(events=events[-3:], stillOpen=not sender.closed)
        print(f'  an unknown model: {json.dumps(faults["unknownModel"])}', flush=True)
        if sender.closed:
            sender.close()
            sender = Socket(secret)
        faults['afterAFault'] = one_reply(sender, plain_body(model, 'Answer with the single word ok.'), secret)
        print(f'  the next request on that connection: {json.dumps(faults["afterAFault"])}', flush=True)

        # A second request while a reply is under way.
        long = plain_body(model, 'Write the numbers from 1 to 150 as words, one on each line.')
        sender.send(long)
        sender.send(plain_body(model, 'Answer with the single word ok.'))
        seen, ends = [], 0
        try:
            until = time.monotonic() + 60
            while ends < 2 and time.monotonic() < until:
                for event in sender.read():
                    if event.get('type') in ('error', 'response.failed', 'response.incomplete', 'response.completed'):
                        seen.append(shape(event, secret))
                ends += 1
        except Stop as error:
            seen.append(dict(ended=str(error)[:300]))
        faults['twoAtOnce'] = dict(events=seen, stillOpen=not sender.closed)
        print(f'  two requests at once: {json.dumps(faults["twoAtOnce"])}', flush=True)
        sender.close()

        # The connection closed by this side in the middle of a reply.
        sender = Socket(secret)
        sender.send(long)
        deltas = 0
        for event in sender.read():
            deltas += event.get('type') == 'response.output_text.delta'
            if deltas >= 3:
                break
        began = time.monotonic()
        sender.connection.close(Soup.WebsocketCloseCode.NORMAL, None)
        try:
            sender._until(lambda: sender.closed, 'the close was not answered')
        except Stop as error:
            sender.closed = str(error)
        faults['closedInAReply'] = dict(afterDeltas=deltas, answer=str(sender.closed)[:200],
                                        seconds=round(time.monotonic() - began, 2), left=len(sender.came))
        print(f'  closed in the middle of a reply: {json.dumps(faults["closedInAReply"])}', flush=True)
        try:
            sender.send(plain_body(model, 'Answer with the single word ok.'))
            faults['sentAfterClose'] = 'taken'
        except Stop as error:
            faults['sentAfterClose'] = str(error)[:200]
        print(f'  a request on the closed connection: {faults["sentAfterClose"]}', flush=True)
    except Stop as error:
        faults['ended'] = str(error)[:400]
        print(f'  ended: {error}', flush=True)
    finally:
        if sender is not None:
            sender.close()
    return found


def summary(results):
    print(f'\n{"way":<8} {"replies":>7} {"input":>8} {"cached":>8} {"share":>6} {"at best":>8} {"middle reply":>13} {"sent":>9}')
    for way, (figures, ended) in results.items():
        if not figures:
            print(f'{way:<8} none: {ended}')
            continue
        total, cached = sum(row['input'] for row in figures), sum(row['cached'] for row in figures)
        best = sum(min(row['before'], row['input']) for row in figures)
        middle = statistics.median(row['seconds'] for row in figures)
        print(f'{way:<8} {len(figures):>7} {total:>8} {cached:>8} {100 * cached // max(1, total):>5}% '
              f'{100 * best // max(1, total):>7}% {middle:>11.1f} s {sum(row["sentKB"] for row in figures):>6.0f} KB'
              + (f'  ended early: {ended}' if ended else ''))


def main(argv=None, keys=None):
    parser = argparse.ArgumentParser(description=(__doc__ or '').split('\n', 1)[0])
    parser.add_argument('--ways', default=','.join(WAYS), help='the ways to try, in order (%(default)s)')
    parser.add_argument('--model', help='the model (gpt-6.3-astra on the plan, gpt-6-luna with an API key)')
    parser.add_argument('--api-key', metavar='FILE', type=Path, help='use the API key in FILE and not the ChatGPT plan')
    parser.add_argument('--data', type=Path, default=Path(GLib.get_user_data_dir()) / 'tureen', help='Tureen\'s data folder')
    parser.add_argument('--waits', action='store_true', help='one WebSocket with silences between its replies')
    parser.add_argument('--rests', default=','.join(map(str, RESTS)),
                        help='for --waits, the seconds of silence before each reply (%(default)s)')
    parser.add_argument('--bounds', action='store_true', help='with --api-key: sizes, connections at once and faults')
    parser.add_argument('--tools', type=Path, help='another file of tool definitions than tools.json')
    options = parser.parse_args(argv)
    try:
        rests = [int(rest) for rest in options.rests.split(',')]
    except ValueError:
        rests = []
    if not rests or min(rests) < 0 or sum(rests) > 3000 or len(rests) > 8:
        parser.error('--rests takes up to eight whole numbers of seconds, 3000 in all at most')
    if options.bounds and (options.waits or not options.api_key):
        parser.error('--bounds needs --api-key, and goes without --waits')
    ways = [way for way in options.ways.split(',') if way]
    if not ways or len(set(ways)) != len(ways) or not set(ways) <= set(WAYS):
        parser.error(f'--ways takes some of {", ".join(WAYS)}, each once')
    model = options.model or ('gpt-6-luna' if options.api_key else 'gpt-6.3-astra')
    try:
        needed = sum(rests) + LEFT if options.waits else LEFT
        secret = (options.api_key.read_text().strip() if options.api_key
                  else plan_token(options.data, keys or CredentialStore(), needed))
    except (Stop, OSError) as error:
        print(error)
        return 1
    where = 'the API key\'s account' if options.api_key else 'your ChatGPT plan'
    if options.bounds:
        print(f'This sends about {2 * len(SIZES) + AT_ONCE + 6} requests to {model} on {where}: invented images of noise, '
              f'up to {max(SIZES)} MB in one request, and short questions.\nThey hold nothing of yours and no tool definitions.')
    elif options.waits:
        print(f'This sends {len(rests) + 1} short requests to {model} on {where}, about '
              f'{(len(rests) + 1) * TOKENS // 1000},000 input tokens in all, and takes about '
              f'{(sum(rests) + 20 * len(rests)) // 60 + 1} minutes, most of them silence.\n'
              'They hold an invented task and Tureen\'s tool definitions, and nothing of yours.\n'
              'Leave Tureen\'s ChatGPT host unused meanwhile, and this terminal open.')
    else:
        print(f'This sends {len(ways) * REPLIES} short requests to {model} on {where}, about '
              f'{len(ways) * REPLIES * TOKENS // 1000},000 input tokens in all.\n'
              'They hold an invented task and Tureen\'s tool definitions, and nothing of yours.')
    try:
        if input('Type yes to send them: ').strip().lower() != 'yes':
            print('Nothing was sent.')
            return 1
    except (EOFError, KeyboardInterrupt):
        print('\nNothing was sent.')
        return 1
    mark, results = secrets.token_hex(4), {}
    route = 'key' if options.api_key else 'plan'
    if options.waits or options.bounds:
        (HERE / 'out').mkdir(exist_ok=True)
        name = HERE / 'out' / f'{time.strftime("%Y%m%d-%H%M%S")}-{route}-{"waits" if options.waits else "bounds"}.json'
        try:
            if options.bounds:
                made: dict = dict(bounds=bounds(model, secret))
            else:
                print('\nwaits', flush=True)
                figures, ended = waits(model, secret, mark, rests, options.tools)
                made = dict(rests=rests, replies=figures, ended=ended)
                if figures:
                    waits_summary(figures)
        except KeyboardInterrupt:
            print('\nStopped. Nothing was written.')
            return 1
        name.write_text(json.dumps(dict(model=model, route=route, at=time.time(), **made), indent=1) + '\n')
        print(f'\nThe figures are in {name}')
        return 0
    try:
        for way in ways:
            results[way] = run(way, model, secret, mark, options.tools)
            if 'usage_limit' in (results[way][1] or ''):
                print('The plan\'s limit is reached, so the rest is left out.')
                break
    except KeyboardInterrupt:
        print('\nStopped.')
    if results:
        summary(results)
        (HERE / 'out').mkdir(exist_ok=True)
        name = HERE / 'out' / f'{time.strftime("%Y%m%d-%H%M%S")}-{"key" if options.api_key else "plan"}.json'
        name.write_text(json.dumps(dict(model=model, route='key' if options.api_key else 'plan', at=time.time(), ways={
            way: dict(replies=figures, ended=ended) for way, (figures, ended) in results.items()}), indent=1) + '\n')
        print(f'\nThe figures are in {name}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
