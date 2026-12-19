"""OpenRouter and Vercel, for WP-251: how a cache marker is taken through each gateway and what the usage says."""
import json
import sys
from probe import call, events

PATHS = {'openrouter': '/api/v1', 'vercel': '/v1'}
RULES = ' '.join('Rule %d: when a file is named, read it before you speak of it, and say only what its text supports; number %d is %d.' % (n, n, n * 7919)
                 for n in range(1, 60))
SYSTEM = 'You are a careful assistant that works in a folder of text files. ' + RULES
TOOLS = [{'type': 'function', 'function': {'name': 'read', 'description': 'Read one text file by name.',
                                           'parameters': {'type': 'object', 'properties': {'name': {'type': 'string'}}, 'required': ['name']}}},
         {'type': 'function', 'function': {'name': 'ls', 'description': 'List the files of the folder.',
                                           'parameters': {'type': 'object', 'properties': {}}}}]
TOKENS = 60
ASK = 'List the folder, then read alpha.txt, then beta.txt, one call in each reply, and say which holds the larger number.'


def usage_of(r, stream):
    if r.get('status') != 200:
        e = r.get('error') or {}
        return 'REFUSED %s %s' % (r.get('status'), json.dumps((e.get('body') or {}).get('error') or e.get('words'))[:300])
    if stream:
        found = [e.get('usage') for e in events(r) if isinstance(e.get('usage'), dict)]
        u = found[-1] if found else None
    else:
        u = r['body'].get('usage')
    if not u:
        return 'no usage'
    keep = {k: u.get(k) for k in ('prompt_tokens', 'completion_tokens', 'cost', 'cache_creation_input_tokens', 'cache_read_input_tokens') if k in u}
    keep['details'] = u.get('prompt_tokens_details')
    if 'cost_details' in u:
        keep['cost_details'] = u['cost_details']
    return json.dumps(keep)


def models(service):
    r = call(service, 'models', 'GET', PATHS[service] + '/models', quiet=True)
    rows = r['body']['data']
    for m in rows:
        if 'haiku' in m['id'] or 'nano' in m['id'] or 'flash-lite' in m['id']:
            print(m['id'], json.dumps(m.get('pricing'))[:260])


def ask(service, name, model, messages, stream=False, tools=True, extra=None):
    body = {'model': model, 'messages': messages, 'max_tokens': int(TOKENS), 'stream': stream}
    if stream:
        body['stream_options'] = {'include_usage': True}
    if tools:
        body['tools'] = TOOLS
    body.update(extra or {})
    r = call(service, name, 'POST', PATHS[service] + '/chat/completions', body, stream=stream, quiet=True)
    print(name, '|', usage_of(r, stream))
    return r


def part(text, mark=True):
    made = {'type': 'text', 'text': text}
    if mark:
        made['cache_control'] = {'type': 'ephemeral'}
    return made


def forms(service, model):
    """Each way of marking, asked twice: the second should read what the first wrote. A word of its own in each
    system prompt keeps the forms' caches apart."""
    def system(word, mark):
        return {'role': 'system', 'content': [part(word + ' ' + SYSTEM, mark)]}
    user = {'role': 'user', 'content': 'Say OK.'}
    for n in (1, 2):
        ask(service, 'none-%d' % n, model, [{'role': 'system', 'content': 'none ' + SYSTEM}, user])
    for n in (1, 2):
        ask(service, 'part-on-system-%d' % n, model, [system('part', True), user])
    for n in (1, 2):
        ask(service, 'top-level-%d' % n, model, [{'role': 'system', 'content': 'top ' + SYSTEM}, user], extra={'cache_control': {'type': 'ephemeral'}})
    for n in (1, 2):
        ask(service, 'message-level-%d' % n, model, [{'role': 'system', 'content': 'msg ' + SYSTEM, 'cache_control': {'type': 'ephemeral'}}, user])
    for n in (1, 2):
        ask(service, 'gateway-auto-%d' % n, model, [{'role': 'system', 'content': 'auto ' + SYSTEM}, user], extra={'providerOptions': {'gateway': {'caching': 'auto'}}})
    for n in (1, 2):
        ask(service, 'part-on-user-%d' % n, model, [{'role': 'system', 'content': 'userpart ' + SYSTEM}, {'role': 'user', 'content': [part('Say OK.')]}])
    for n in (1, 2):
        ask(service, 'streamed-part-on-system-%d' % n, model, [system('stream', True), user], stream=True)


def loop(service, model, mark='parts'):
    global TOKENS
    TOKENS = 700
    """A run of four requests in Tureen's shapes: the system prompt, tools, the user's ask, then each reply's call and
    its result. `mark`: parts (the system's part and the last message's), top (the top-level field), none."""
    long = mark.endswith('-long')  # a system prompt three times as long, over what Gemini caches
    mark = mark.removesuffix('-long')
    word = 'loop-%s%s' % (mark, '-long ' + ' '.join([SYSTEM] * 2) if long else '')
    if mark == 'system':  # the system prompt's marker alone
        word, mark, only_system = word + ' only-system', 'parts', True
    else:
        only_system = False
    system = {'role': 'system', 'content': [part(word + ' ' + SYSTEM, mark == 'parts')]} if mark == 'parts' else {'role': 'system', 'content': word + ' ' + SYSTEM}
    history = [{'role': 'user', 'content': ASK}]
    results = {'ls': 'alpha.txt\nbeta.txt\nnotes.txt', 'alpha.txt': 'The number here is 417.', 'beta.txt': 'The number here is 1209.'}
    for turn in range(1, 5):
        sent = [dict(m) for m in history]
        if mark == 'parts' and not only_system:
            last = sent[-1]
            if isinstance(last.get('content'), str):
                sent[-1] = dict(last, content=[part(last['content'])])
        extra = {'cache_control': {'type': 'ephemeral'}} if mark == 'top' else None
        r = ask(service, 'loop-%s-%d' % (mark, turn), model, [system] + sent, extra=extra, stream=True)
        if r.get('status') != 200:
            return
        calls, text = {}, ''
        for e in events(r):
            for choice in e.get('choices') or []:
                d = choice.get('delta') or {}
                text += d.get('content') or ''
                for c in d.get('tool_calls') or []:
                    slot = calls.setdefault(c.get('index', 0), {'id': '', 'name': '', 'arguments': ''})
                    slot['id'] = c.get('id') or slot['id']
                    slot['name'] = (c.get('function') or {}).get('name') or slot['name']
                    slot['arguments'] += (c.get('function') or {}).get('arguments') or ''
        if not calls:
            print('  answer:', text[:100])
            return
        made = [{'id': c['id'], 'type': 'function', 'function': {'name': c['name'], 'arguments': c['arguments']}} for c in calls.values()]
        history.append({'role': 'assistant', 'content': text, 'tool_calls': made})
        for c in calls.values():
            key = 'ls' if c['name'] == 'ls' else (json.loads(c['arguments'] or '{}').get('name') or '')
            history.append({'role': 'tool', 'tool_call_id': c['id'], 'content': results.get(key, 'No such file.')})


def other(service, model):
    """A marker sent to a model that is not Anthropic's: refused, or let pass?"""
    user = {'role': 'user', 'content': 'Say OK.'}
    for n in (1, 2):
        ask(service, 'other-part-%s-%d' % (model.replace('/', '_'), n), model, [{'role': 'system', 'content': [part('other ' + SYSTEM)]}, user], tools=False)
    ask(service, 'other-top-%s' % model.replace('/', '_'), model, [{'role': 'system', 'content': 'othertop ' + SYSTEM}, user], tools=False, extra={'cache_control': {'type': 'ephemeral'}})
    ask(service, 'other-tool-part-%s' % model.replace('/', '_'), model, [{'role': 'system', 'content': 'othertool ' + SYSTEM}, {'role': 'user', 'content': ASK},
        {'role': 'assistant', 'content': '', 'tool_calls': [{'id': 'call_1', 'type': 'function', 'function': {'name': 'ls', 'arguments': '{}'}}]},
        {'role': 'tool', 'tool_call_id': 'call_1', 'content': [part('alpha.txt\nbeta.txt')]}])


def big(service, model, word='big'):
    """A longer prompt (about three times the system) to a model that is not Anthropic's: marked twice, then plain twice."""
    user = {'role': 'user', 'content': 'Say OK.'}
    long = ' '.join([SYSTEM] * 3)
    for n in (1, 2, 3):
        ask(service, 'big-part-%s-%d' % (model.replace('/', '_'), n), model, [{'role': 'system', 'content': [part(word + '-marked ' + long)]}, user], tools=False)
    for n in (1, 2, 3):
        ask(service, 'big-plain-%s-%d' % (model.replace('/', '_'), n), model, [{'role': 'system', 'content': word + '-plain ' + long}, user], tools=False)


if __name__ == '__main__':
    globals()[sys.argv[1]](*sys.argv[2:])
