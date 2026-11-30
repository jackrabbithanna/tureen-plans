"""The scripted chat provider of WP-58, for the daemon (`wdaemon.py`) and for an engine in process (`session.py`,
`build_db.py`): `OllamaProvider.chat` replaced by a stream whose script is read from the last user message,
`WP58 n=TOKENS rate=PER_SECOND think=TOKENS tools=0|1 per=TOKENS_A_PIECE`. A token is one word and a space; rate=0 yields as fast as
it can. With tools=1 the first stretch says its thinking and calls `get_weather`; the stretch after the tool's
result says the text. `MARK(what, **fields)` is called at the first and last piece of a stretch."""
import time

MARK = [lambda what, **fields: None]


def mark(what, **fields):
    MARK[0](what, **fields)


WORDS = ('alpha ', 'beta ', 'gamma ', 'delta ', 'kappa ', 'sigma ', 'omega ', 'lumen ', 'terra ', 'nova ')


def script_of(messages) -> dict:
    spec = {'n': 50, 'rate': 0.0, 'think': 0, 'tools': 0, 'per': 1}
    users = [m for m in messages or [] if m.get('role') == 'user']
    text = users[-1].get('content', '') if users else ''
    for line in str(text).splitlines():
        if line.startswith('WP58 '):
            for part in line.split()[1:]:
                key, _, value = part.partition('=')
                if key in spec:
                    spec[key] = float(value) if key == 'rate' else int(value)
    spec['answered'] = bool(messages) and messages[-1].get('role') == 'tool'
    return spec


def scripted_chat(*args, cancellable=None, **named):
    from src.providers import RequestCancelled
    spec = script_of(named.get('messages'))
    began = time.monotonic()
    produced = 0

    def tokens(count, field):
        nonlocal produced
        per = max(1, spec['per'])
        for index in range(0, count, per):
            if cancellable is not None and cancellable.is_cancelled():
                raise RequestCancelled()
            if spec['rate'] > 0:
                delay = began + produced / spec['rate'] - time.monotonic()
                if delay > 0:
                    time.sleep(delay)
            if produced == 0:
                mark('produce_first', field=field)
            words = min(per, count - index)
            produced += words
            message = {'role': 'assistant', 'content': ''}
            message[field] = ''.join(WORDS[(index + k) % len(WORDS)] for k in range(words))
            yield {'message': message, 'done': False}

    if spec['tools'] and not spec['answered']:
        yield from tokens(spec['think'], 'thinking')
        mark('produce_last', n=produced, stretch='call')
        yield {'message': {'role': 'assistant', 'content': '', 'tool_calls': [
            {'function': {'name': 'get_weather', 'arguments': {'city': 'Leeds'}}}]}, 'done': False}
        yield {'message': {'role': 'assistant', 'content': ''}, 'done': True, 'done_reason': 'stop',
               'eval_count': produced}
        return
    if not spec['tools']:
        yield from tokens(spec['think'], 'thinking')
    yield from tokens(spec['n'], 'content')
    mark('produce_last', n=produced, stretch='text')
    yield {'message': {'role': 'assistant', 'content': ''}, 'done': True, 'done_reason': 'stop',
           'eval_count': produced, 'prompt_eval_count': 10}
