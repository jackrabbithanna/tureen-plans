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


class Stop(Exception):
    """The trial ends here, for the reason it says."""


# The sign-in, read and never changed.

def plan_token(folder, keys):
    """The access token of the one signed-in ChatGPT host in `folder`."""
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
    if left < LEFT:
        raise Stop(f'The access token has {int(left)} seconds left, too few for the trial. Wait that long, send any '
                   'message on the ChatGPT host in Tureen, which renews it, then run this again.')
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

    def events(self, body):
        if self.closed:
            raise Stop(f'the WebSocket was closed: {self.closed}'.replace(self.secret, '[token]'))
        self.connection.send_text(self.sent(body))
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


def tools_for(mark):
    """Tureen's tool definitions, the first marked so that no way finds what another left in the cache."""
    tools = json.loads((HERE / 'tools.json').read_text())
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


def run(way, model, secret, mark):
    """The replies' figures, and why the run ended early if it did."""
    tools = tools_for(f'{way} {mark}')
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
    options = parser.parse_args(argv)
    ways = [way for way in options.ways.split(',') if way]
    if not ways or len(set(ways)) != len(ways) or not set(ways) <= set(WAYS):
        parser.error(f'--ways takes some of {", ".join(WAYS)}, each once')
    model = options.model or ('gpt-6-luna' if options.api_key else 'gpt-6.3-astra')
    try:
        secret = options.api_key.read_text().strip() if options.api_key else plan_token(options.data, keys or CredentialStore())
    except (Stop, OSError) as error:
        print(error)
        return 1
    where = 'the API key\'s account' if options.api_key else 'your ChatGPT plan'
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
    try:
        for way in ways:
            results[way] = run(way, model, secret, mark)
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
