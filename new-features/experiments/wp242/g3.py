"""Google, third round: the names in generation_config, levels by model, Tureen's tools, structured output, errors,
cached tokens, the count call."""
import json
import sys
from probe import call, SERVICES
from g1 import ask, user, G, I, WEATHER

TOOLS = [{'type': 'function', 'name': t['function']['name'], 'description': t['function']['description'],
          'parameters': t['function']['parameters']} for t in json.load(open('tureen-tools.json'))]
SCHEMA = {'type': 'object', 'properties': {'city': {'type': 'string'}, 'warm': {'type': 'boolean'},
                                           'degrees': {'type': 'number'}},
          'required': ['city', 'warm', 'degrees'], 'additionalProperties': False}


def config():
    for name, value in (('temperature', 0.2), ('top_p', 0.9), ('top_k', 40), ('seed', 7), ('stop_sequences', ['5']),
                        ('max_output_tokens', 20), ('presence_penalty', 0.1), ('frequency_penalty', 0.1),
                        ('min_p', 0.05), ('response_logprobs', True), ('logprobs', 3)):
        b = ask('config-' + name, {'input': 'Count from 1 to 10 with commas.', 'generation_config': {name: value}}, quiet=True)
        if b:
            print('  ', name, 'taken:', b['status'], [s.get('content') for s in b['steps'] if s['type'] == 'model_output'], {k: v for k, v in b['usage'].items() if k.startswith('total_o') or k.startswith('total_th')})
    # The cap reached while it thinks.
    b = ask('cut-thinking', {'input': 'Twelve people sit at a round table. In how many ways can they be seated so that no two of three named rivals are adjacent? Work it out with care.',
                             'generation_config': {'thinking_level': 'high', 'thinking_summaries': 'auto', 'max_output_tokens': 40}})
    print('  ', json.dumps(b)[:900] if b else '')
    b = ask('cut-text', {'input': 'Write the numbers from 1 to 200 in words.', 'generation_config': {'thinking_level': 'minimal', 'max_output_tokens': 30}})
    print('  ', json.dumps(b)[:600] if b else '')


def levels():
    listed = json.load(open('out/google-models.json'))['body']['models']
    chat = [m['name'].split('/')[1] for m in listed if 'generateContent' in m.get('supportedGenerationMethods', [])]
    skip = ('tts', 'lyria', 'transcribe', 'antigravity', 'deep-research', 'computer-use', 'robotics', 'omni', 'image', 'banana', 'latest', 'customtools', '2.5-pro', '2.5-flash')
    chat = [m for m in chat if not any(word in m for word in skip)]
    table = {}
    for model in chat:
        row = {}
        for level in ('default', 'minimal', 'low', 'medium', 'high', 'xhigh'):
            cfg = {'max_output_tokens': 16}
            if level != 'default':
                cfg['thinking_level'] = level
            r = call('google', 'level-%s-%s' % (model, level), 'POST', I, {'model': model, 'store': False, 'input': 'Say OK.', 'generation_config': cfg}, quiet=True)
            if r.get('status') == 200:
                row[level] = r['body']['status']
            else:
                body = (r['error'].get('body') or {}).get('error') or {}
                row[level] = '%s %s' % (r.get('status'), (body.get('message') or r['error']['words'])[:90])
        table[model] = row
        print(model, json.dumps(row))
    json.dump(table, open('out/google-levels-table.json', 'w'), indent=1)


def tools():
    b = ask('tools-whole', {'input': 'List the files in the folder /tmp/example with the ls tool.', 'tools': TOOLS})
    if b:
        print('  ', [s for s in b['steps'] if s['type'] == 'function_call'])
    else:
        for t in TOOLS:
            r = call('google', 'tools-one-%s' % t['name'], 'POST', I, {'model': G, 'store': False, 'input': 'Say OK.', 'tools': [t]}, quiet=True)
            body = ((r.get('error') or {}).get('body') or {}).get('error') or {}
            print('   one', t['name'], r.get('status'), (body.get('message') or '')[:260])


def structured():
    b = ask('structured', {'input': 'Oslo is at 4 degrees. Report it.', 'response_format': {'type': 'json_schema', 'schema': SCHEMA}})
    print('  ', json.dumps(b)[:500] if b else '')
    b = ask('structured-text-form', {'input': 'Oslo is at 4 degrees. Report it.', 'response_format': {'type': 'text', 'mime_type': 'application/json', 'schema': SCHEMA}})
    print('  ', [s.get('content') for s in (b or {}).get('steps', []) if s['type'] == 'model_output'])
    b = ask('structured-json-no-schema', {'input': 'Give a JSON object with a key "a" set to 1.', 'response_format': {'type': 'text', 'mime_type': 'application/json'}})
    print('  ', [s.get('content') for s in (b or {}).get('steps', []) if s['type'] == 'model_output'])
    users = {'type': 'object', 'properties': {'name': {'type': 'string', 'minLength': 1}, 'age': {'type': 'integer', 'minimum': 0},
                                              'tags': {'type': 'array', 'items': {'type': 'string'}, 'maxItems': 3}}, 'required': ['name']}
    b = ask('structured-users-schema', {'input': 'A person named Ada, 36, tags: maths.', 'response_format': {'type': 'text', 'mime_type': 'application/json', 'schema': users}})
    print('  ', [s.get('content') for s in (b or {}).get('steps', []) if s['type'] == 'model_output'])


def errors():
    import os
    real = SERVICES['google']
    wrong = os.path.expanduser('~/.config/tureen/wrong.key')
    SERVICES['google'] = (real[0], 'wrong.key', real[2], real[3])
    try:
        with open(wrong, 'w') as handle:
            handle.write('AIzaSyNotAKeyNotAKeyNotAKeyNotAKeyNotAKe')
        r = call('google', 'error-wrong-key', 'POST', I, {'model': G, 'store': False, 'input': 'Say OK.'})
    finally:
        os.remove(wrong)
        SERVICES['google'] = real
    print(json.dumps(r['error'])[:600])
    for name, body in (('unknown-model', {'model': 'gemini-not-a-model', 'store': False, 'input': 'Say OK.'}),
                       ('no-input', {'model': G, 'store': False}),
                       ('bad-step', {'model': G, 'store': False, 'input': [{'type': 'tool', 'content': 'x'}]})):
        r = call('google', 'error-' + name, 'POST', I, body)
        print(json.dumps(r['error'])[:600])
    r = call('google', 'headers', 'POST', I, {'model': G, 'store': False, 'input': 'Say OK.'})
    print(r['response_headers'])
    r = call('google', 'models-page', 'GET', '/v1beta/models?pageSize=3')
    print({k: (v if k != 'models' else len(v)) for k, v in r['body'].items()})
    r = call('google', 'models-default-page', 'GET', '/v1beta/models')
    print({k: (v if k != 'models' else len(v)) for k, v in r['body'].items()})


def too_long():
    text = 'heron ' * 1100000
    r = call('google', 'error-too-long', 'POST', I, {'model': G, 'store': False, 'input': text}, timeout=300)
    print(r.get('status'), json.dumps(r.get('error') or r.get('body'))[:700])
    path = 'out/google-error-too-long.json'
    kept = json.load(open(path))
    kept['request']['body']['input'] = '("heron " 1,100,000 times)'
    json.dump(kept, open(path, 'w'), indent=1)


def count():
    system = 'You are an agent that works with files. Be brief.'
    body = {'model': G, 'store': False, 'system_instruction': system, 'tools': TOOLS, 'input': [user('List /tmp/example with ls.')]}
    b = ask('count-sent', body)
    for path, payload in (
        ('/v1beta/models/%s:countTokens' % G, {'contents': [{'role': 'user', 'parts': [{'text': 'List /tmp/example with ls.'}]}]}),
        ('/v1beta/interactions:countTokens', {'model': G, 'system_instruction': system, 'tools': TOOLS, 'input': [user('List /tmp/example with ls.')]}),
        ('/v1beta/models/%s:countTokens' % G, {'generateContentRequest': {'model': 'models/' + G, 'systemInstruction': {'parts': [{'text': system}]},
            'tools': [{'functionDeclarations': [{'name': t['name'], 'description': t['description'], 'parameters': t['parameters']} for t in TOOLS]}],
            'contents': [{'role': 'user', 'parts': [{'text': 'List /tmp/example with ls.'}]}]}})):
        r = call('google', 'count-%d' % (len(payload)), 'POST', path, payload, quiet=True)
        print('  ', path, r.get('status'), json.dumps(r.get('body') or r['error'].get('body'))[:400])


def cached():
    system = 'You are terse. ' + 'The heron stands in the reeds. ' * 800
    for n in (1, 2, 3):
        b = ask('cached-%d' % n, {'system_instruction': system, 'input': 'Say OK.'}, quiet=True)
        print('  ', n, b['usage'])
    b = ask('cached-off', {'system_instruction': system, 'input': 'Say OK.', 'cache_control': 'off'}, quiet=True)
    print('   off', b['usage'] if b else '')


if __name__ == '__main__':
    for step in sys.argv[1:]:
        globals()[step]()
