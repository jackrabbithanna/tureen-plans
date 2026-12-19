"""OpenAI, for WP-250: a reasoning model's encrypted reasoning asked for with nothing stored, and sent back."""
import copy
import json
import sys
from probe import call, events

R = '/v1/responses'
WEATHER = {'type': 'function', 'name': 'get_weather', 'description': 'Get the current weather for one city.',
           'parameters': {'type': 'object', 'properties': {'city': {'type': 'string'}}, 'required': ['city'], 'additionalProperties': False}}
TASK = ('Find the weather in Oslo with the tool. When you have it, find the weather in Lima with a second call. '
        'One city for each call, never two calls in one reply. Then say which is warmer.')


def user(text):
    return {'role': 'user', 'content': [{'type': 'input_text', 'text': text}]}


def said(r):
    if r.get('status') == 200:
        return 'taken'
    e = r.get('error') or {}
    return '%s %s' % (r.get('status'), json.dumps((e.get('body') or {}).get('error') or e.get('words'))[:330])


def ask(name, model, items, effort='low', include=True, stream=True, tools=True, extra=None):
    body = {'model': model, 'input': items, 'store': False, 'stream': stream, 'max_output_tokens': 2000}
    if effort is not None:
        body['reasoning'] = {'summary': 'auto', 'effort': effort}
    if include:
        body['include'] = ['reasoning.encrypted_content']
    if tools:
        body['tools'] = [WEATHER]
    body.update(extra or {})
    r = call('openai', name, 'POST', R, body, stream=stream, quiet=True)
    out, usage, kinds = [], None, []
    if r.get('status') == 200 and stream:
        for e in events(r):
            kinds.append(e.get('type'))
            if e.get('type') == 'response.output_item.done':
                out.append(e['item'])
            if e.get('type') in ('response.completed', 'response.incomplete'):
                usage = e['response'].get('usage')
    elif r.get('status') == 200:
        out, usage = r['body'].get('output', []), r['body'].get('usage')
    shown = [(i.get('type'), {k: (len(v) if k == 'encrypted_content' and isinstance(v, str) else v if k in ('id', 'status', 'name', 'call_id') else '…')
                              for k, v in i.items() if k != 'type'}) for i in out]
    print(name, '|', model, '|', said(r), '|', json.dumps(shown)[:700], '| usage', json.dumps(usage)[:300])
    return r, out


def models():
    r = call('openai', 'models', 'GET', '/v1/models', quiet=True)
    names = sorted(m['id'] for m in r['body']['data'])
    print([n for n in names if 'nano' in n or 'mini' in n])


def loop(model='gpt-5.4-nano'):
    u = user(TASK)
    r1, out1 = ask('carry-1-' + model, model, [u])
    kinds = sorted(set(e.get('type') for e in events(r1)))
    print('  event types:', kinds)
    reasoning = [i for i in out1 if i['type'] == 'reasoning']
    calls = [i for i in out1 if i['type'] == 'function_call']
    if not calls:
        print('  no call')
        return
    result = {'type': 'function_call_output', 'call_id': calls[0]['call_id'], 'output': '4 degrees, snow'}
    json.dump({'reasoning': reasoning, 'calls': calls, 'result': result}, open('out/openai-state-%s.json' % model, 'w'))
    # As it came: the reasoning item, the call, the result.
    r2, out2 = ask('carry-2-whole-' + model, model, [u] + out1 + [result])
    # The reasoning item without its id; without its summary; with only type and encrypted_content.
    for name, keep in (('no-id', lambda i: {k: v for k, v in i.items() if k != 'id'}),
                       ('least', lambda i: {'type': 'reasoning', 'encrypted_content': i.get('encrypted_content'), 'summary': []}),
                       ('no-encrypted', lambda i: {k: v for k, v in i.items() if k != 'encrypted_content'})):
        ask('carry-2-%s-%s' % (name, model), model, [u] + [keep(i) if i['type'] == 'reasoning' else i for i in out1] + [result])
    # The call with no reasoning before it (what Tureen sends today), and the call without its id.
    ask('carry-2-no-reasoning-' + model, model, [u] + calls + [result])
    bare = [{'type': 'function_call', 'call_id': c['call_id'], 'name': c['name'], 'arguments': c['arguments']} for c in calls]
    ask('carry-2-reasoning-then-bare-call-' + model, model, [u] + reasoning + bare + [result])
    # The reasoning with nothing after it, and after its call.
    ask('carry-2-reasoning-alone-' + model, model, [u] + reasoning + [user('Go on.')])
    ask('carry-2-reasoning-after-call-' + model, model, [u] + calls + reasoning + [result])
    # Tampered.
    bad = copy.deepcopy(reasoning)
    for i in bad:
        if i.get('encrypted_content'):
            i['encrypted_content'] = i['encrypted_content'][:-12] + 'AAAAAAAAAAAA'
    ask('carry-2-tampered-' + model, model, [u] + bad + calls + [result])
    # Without the include on the second request; and with thinking's effort changed.
    ask('carry-2-no-include-' + model, model, [u] + out1 + [result], include=False)
    ask('carry-2-other-effort-' + model, model, [u] + out1 + [result], effort='medium')
    # Third turn, everything carried.
    calls2 = [i for i in out2 if i['type'] == 'function_call']
    if calls2:
        result2 = {'type': 'function_call_output', 'call_id': calls2[0]['call_id'], 'output': '21 degrees, clear'}
        r3, out3 = ask('carry-3-whole-' + model, model, [u] + out1 + [result] + out2 + [result2])
        # A later turn: the user speaks again with all of it carried, text reply's reasoning included.
        ask('carry-4-next-turn-' + model, model, [u] + out1 + [result] + out2 + [result2] + out3 + [user('Thanks. And which is colder?')])


def other(model='gpt-5.4-nano', second='gpt-5.4-mini'):
    s = json.load(open('out/openai-state-%s.json' % model))
    u = user(TASK)
    ask('other-model-' + second, second, [u] + s['reasoning'] + s['calls'] + [s['result']])
    ask('other-model-none-' + second, second, [u] + s['reasoning'] + s['calls'] + [s['result']], effort='none')
    ask('no-reasoning-model-gpt-4.1-mini', 'gpt-4.1-mini', [u] + s['reasoning'] + s['calls'] + [s['result']], effort=None)
    ask('include-on-gpt-4.1-mini', 'gpt-4.1-mini', [user('Say OK.')], effort=None, tools=False)
    ask('include-effort-none-' + second, second, [user('Say OK.')], effort='none', tools=False)
    ask('include-minimal-' + model, model, [user('Say OK.')], effort='minimal', tools=False)
    ask('text-reply-' + model, model, [user('What is 17 times 23? Think, then answer in one line.')], tools=False)
    ask('not-streamed-' + model, model, [user('What is 17 times 23? One line.')], tools=False, stream=False)



def shapes(model='gpt-5.4-nano'):
    """Tureen's own shapes of a history beside the carried item: a text reply, text then a call, two reasoning items."""
    q = user('What is 17 times 23? Think, then answer in one line.')
    r, out = ask('shape-text-1', model, [q], tools=False)
    reasoning = [{'type': 'reasoning', 'encrypted_content': i['encrypted_content'], 'summary': []} for i in out if i['type'] == 'reasoning']
    text = ''.join(c.get('text', '') for i in out if i['type'] == 'message' for c in i['content'])
    ours = {'role': 'assistant', 'content': text}
    nxt = user('And 18 times 23?')
    ask('shape-text-carried-string-content', model, [q] + reasoning + [ours, nxt], tools=False)
    ask('shape-text-carried-list-content', model, [q] + reasoning + [{'role': 'assistant', 'content': [{'type': 'output_text', 'text': text}]}, nxt], tools=False)
    ask('shape-text-reasoning-after-text', model, [q, ours] + reasoning + [nxt], tools=False)
    ask('shape-text-reasoning-twice', model, [q] + reasoning + reasoning + [ours, nxt], tools=False)
    ask('shape-reasoning-last', model, [q, ours, nxt] + reasoning, tools=False)
    ask('shape-reasoning-first', model, reasoning + [q, ours, nxt], tools=False)
    ask('shape-summary-left-out', model, [q] + [{'type': 'reasoning', 'encrypted_content': reasoning[0]['encrypted_content']}] + [ours, nxt], tools=False)
    ask('shape-with-effort-none', model, [q] + reasoning + [ours, nxt], tools=False, effort='none')
    ask('shape-empty-encrypted', model, [q] + [{'type': 'reasoning', 'encrypted_content': '', 'summary': []}] + [ours, nxt], tools=False)


if __name__ == '__main__':
    globals()[sys.argv[1]](*sys.argv[2:])
