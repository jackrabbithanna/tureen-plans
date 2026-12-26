"""WP-346, OpenRouter and the Vercel AI Gateway: the words of a refusal where no provider is left (privacy, region,
price); whether the routing fields are read for embeddings and images; whether a fallback goes with
`require_parameters` and with carried reasoning; what the balance calls answer.

usage: python3 gateways.py models | openrouter | vercel"""
import json
import sys

import kit

OR, VC = '/api/v1/chat/completions', '/v1/chat/completions'
SAY = [{'role': 'user', 'content': 'Say OK.'}]
WEATHER = {'type': 'function', 'function': {'name': 'get_weather', 'description': 'Get the current weather for one city.',
                                            'parameters': {'type': 'object', 'properties': {'city': {'type': 'string'}},
                                                           'required': ['city']}}}


def short(record, most=700):
    if record.get('status') == 200:
        body = record.get('body') or {}
        choice = (body.get('choices') or [{}])[0]
        message = choice.get('message') or {}
        return 'taken; model %s; provider %s; usage %s%s' % (
            body.get('model'), body.get('provider'), json.dumps(body.get('usage'))[:260],
            '; gateway %s' % json.dumps((message.get('provider_metadata') or body.get('providerMetadata') or {}).get('gateway'))[:500]
            if (message.get('provider_metadata') or body.get('providerMetadata')) else '')
    return kit.words(record)[:most]


def models():
    found = kit.call('openrouter', 'models', 'GET', '/api/v1/models', quiet=True)
    rows = (found.get('body') or {}).get('data') or []
    print('openrouter: %d models' % len(rows))
    for row in rows:
        price = row.get('pricing') or {}
        takes = row.get('supported_parameters') or []
        name = row.get('id', '')
        if name.endswith(':free') or name.startswith(('openai/gpt-oss', 'openai/gpt-5.4-nano', 'openai/gpt-6-luna')):
            print('  %-58s in %s out %s tools=%s reasoning=%s out=%s' % (
                name, price.get('prompt'), price.get('completion'), 'tools' in takes, 'reasoning' in takes,
                (row.get('architecture') or {}).get('output_modalities')))
    found = kit.call('vercel', 'models', 'GET', '/v1/models', quiet=True)
    rows = (found.get('body') or {}).get('data') or []
    print('vercel: %d models' % len(rows))
    for row in rows:
        name = row.get('id', '')
        if name.startswith(('openai/gpt-oss', 'openai/gpt-5.4-nano', 'openai/gpt-6-luna', 'openai/text-embedding-3-small')) \
                or row.get('type') in ('image',) and 'flash' in name:
            print('  %-44s type %s regions %s pricing %s' % (name, row.get('type'), row.get('regions'),
                                                           json.dumps(row.get('pricing'))[:200]))


def openrouter(free='nvidia/nemotron-3.5-lightning:free', paid='openai/gpt-oss-20b', thinkers=('openai/gpt-5.4-nano', 'openai/gpt-oss-20b')):
    def ask(name, model, extra, messages=SAY, most=16):
        record = kit.call('openrouter', name, 'POST', OR, {'model': model, 'messages': messages, 'max_tokens': most, **extra},
                          quiet=True)
        print('%-34s -> %s' % (name, short(record)))
        return record
    print('--- the key and the balance')
    for path in ('/api/v1/key', '/api/v1/credits'):
        record = kit.call('openrouter', 'get' + path.replace('/', '-'), 'GET', path, quiet=True)
        body = record.get('body') or {}
        data = body.get('data') if isinstance(body.get('data'), dict) else {}
        print('GET %s -> %s; members %s' % (path, kit.words(record)[:300], sorted(data)))
    print('--- privacy')
    ask('or-plain-free', free, {})
    ask('or-zdr-free', free, {'provider': {'zdr': True}})
    ask('or-deny-free', free, {'provider': {'data_collection': 'deny'}})
    ask('or-zdr-paid', paid, {'provider': {'zdr': True}})
    ask('or-deny-paid', paid, {'provider': {'data_collection': 'deny'}})
    ask('or-zdr-deny-paid', paid, {'provider': {'zdr': True, 'data_collection': 'deny'}})
    print('--- price')
    ask('or-price-numbers', paid, {'provider': {'max_price': {'prompt': 0.000001, 'completion': 0.000001}}})
    ask('or-price-strings', paid, {'provider': {'max_price': {'prompt': '0.000001', 'completion': '0.000001'}}})
    ask('or-price-enough', paid, {'provider': {'max_price': {'prompt': 5, 'completion': 5}}})
    ask('or-price-free-model', free, {'provider': {'max_price': {'prompt': 0.000001, 'completion': 0.000001}}})
    ask('or-unknown-field', paid, {'provider': {'bogus': True}})
    print('--- embeddings and images')
    for name, extra in (('plain', {}), ('price', {'provider': {'max_price': {'prompt': 0.0000001}}}),
                        ('zdr', {'provider': {'zdr': True}}), ('deny', {'provider': {'data_collection': 'deny'}})):
        record = kit.call('openrouter', 'or-embed-' + name, 'POST', '/api/v1/embeddings',
                          {'model': 'openai/text-embedding-3-small', 'input': 'A shelf.', **extra}, quiet=True)
        body = record.get('body') or {}
        print('embeddings %-6s -> %s' % (name, 'taken; model %s; usage %s' % (body.get('model'), json.dumps(body.get('usage')))
                                         if record.get('status') == 200 else kit.words(record)[:500]))
    print('--- fallbacks')
    ask('or-fallback-bogus-first', 'bogus/no-such-model', {'models': ['bogus/no-such-model', free]})
    ask('or-fallback-zdr', free, {'models': [free, paid], 'provider': {'zdr': True}})
    ask('or-fallback-zdr-to-none', free, {'models': [free], 'provider': {'zdr': True}})
    ask('or-fallback-models-only', free, {'models': [free, paid]})
    ask('or-fallback-four', 'bogus/no-such-model', {'models': ['bogus/a', 'bogus/b', 'bogus/c', free]})
    ask('or-require-tools', free, {'tools': [WEATHER], 'provider': {'require_parameters': True}},
        [{'role': 'user', 'content': 'What is the weather in Oslo? Use the tool.'}], 200)
    ask('or-require-tools-none', 'sao10k/l3-lunaris-8b', {'tools': [WEATHER], 'provider': {'require_parameters': True}},
        [{'role': 'user', 'content': 'What is the weather in Oslo? Use the tool.'}], 200)
    ask('or-tools-none-not-required', 'sao10k/l3-lunaris-8b', {'tools': [WEATHER]},
        [{'role': 'user', 'content': 'What is the weather in Oslo? Use the tool.'}], 60)
    ask('or-fallback-require-tools', 'sao10k/l3-lunaris-8b',
        {'models': ['sao10k/l3-lunaris-8b', free], 'tools': [WEATHER], 'provider': {'require_parameters': True}},
        [{'role': 'user', 'content': 'What is the weather in Oslo? Use the tool.'}], 200)
    ask('or-fallback-price', paid, {'models': [paid, free], 'provider': {'max_price': {'prompt': 0.000001, 'completion': 0.000001}}})
    print('--- carried reasoning to another model')
    question = 'A shelf holds 17 rows of 23 books and another 19 rows of 21. Which holds more, and by how many? One line.'
    for thinker in thinkers:
        tag = thinker.split('/')[1]
        first = ask('or-reasoning-first-' + tag, thinker, {'reasoning': {'effort': 'medium'}},
                    [{'role': 'user', 'content': question}], 1200)
        message = ((first.get('body') or {}).get('choices') or [{}])[0].get('message') or {}
        details = message.get('reasoning_details')
        print('   the reply carried %s reasoning details: %s' % (len(details or []), json.dumps(
            [{k: (v if not isinstance(v, str) or len(v) < 60 else '<%d characters>' % len(v)) for k, v in each.items()}
             for each in details or []])[:400]))
        if not details:
            continue
        history = [{'role': 'user', 'content': question},
                   {'role': 'assistant', 'content': message.get('content'), 'reasoning_details': details},
                   {'role': 'user', 'content': 'And how many books are there in all? One line.'}]
        ask('or-reasoning-same-' + tag, thinker, {'reasoning': {'effort': 'medium'}}, history, 1200)
        ask('or-reasoning-other-' + tag, free, {}, history, 400)
        ask('or-reasoning-other-paid-' + tag, [each for each in thinkers if each != thinker][0], {}, history, 1200)
        ask('or-reasoning-fallback-' + tag, thinker, {'models': [thinker, free], 'provider': {'max_price': {
            'prompt': 0.000001, 'completion': 0.000001}}}, history, 400)


def vercel(cheap='openai/gpt-oss-20b', nano='openai/gpt-5.4-nano'):
    def ask(name, model, gateway, messages=SAY, most=16, extra=None):
        body = {'model': model, 'messages': messages, 'max_tokens': most, **(extra or {})}
        if gateway is not None:
            body['providerOptions'] = {'gateway': gateway}
        record = kit.call('vercel', name, 'POST', VC, body, quiet=True)
        print('%-30s -> %s' % (name, short(record, 900)))
        return record
    print('--- the balance')
    record = kit.call('vercel', 'get-credits', 'GET', '/v1/credits', quiet=True)
    print('GET /v1/credits -> %s; members %s' % (kit.words(record)[:300], sorted(record.get('body') or {})))
    print('--- privacy')
    ask('vc-plain', cheap, None)
    ask('vc-zdr', cheap, {'zeroDataRetention': True})
    ask('vc-no-training', cheap, {'disallowPromptTraining': True})
    ask('vc-no-training-nano', nano, {'disallowPromptTraining': True})
    print('--- region')
    for region in ('us', 'eu', 'au', 'jp', 'bogus'):
        ask('vc-region-%s' % region, cheap, {'inferenceRegion': {'scope': 'zone', 'geoRegion': region}})
    ask('vc-region-jp-nano', nano, {'inferenceRegion': {'scope': 'zone', 'geoRegion': 'jp'}})
    ask('vc-region-zone-alone', cheap, {'inferenceRegion': {'scope': 'zone'}})
    ask('vc-unknown-field', cheap, {'bogus': True})
    print('--- fallbacks')
    ask('vc-fallback-bogus-first', 'bogus/no-such-model', {'models': [cheap]})
    ask('vc-fallback-region', nano, {'models': [cheap], 'inferenceRegion': {'scope': 'zone', 'geoRegion': 'jp'}})
    ask('vc-fallback-four', 'bogus/no-such-model', {'models': ['bogus/a', 'bogus/b', 'bogus/c', cheap]})
    print('--- embeddings and images')
    for name, gateway in (('plain', None), ('zdr', {'zeroDataRetention': True}),
                          ('region', {'inferenceRegion': {'scope': 'zone', 'geoRegion': 'jp'}}),
                          ('no-training', {'disallowPromptTraining': True})):
        body = {'model': 'openai/text-embedding-3-small', 'input': 'A shelf.'}
        if gateway:
            body['providerOptions'] = {'gateway': gateway}
        record = kit.call('vercel', 'vc-embed-' + name, 'POST', '/v1/embeddings', body, quiet=True)
        answer = record.get('body') or {}
        print('embeddings %-12s -> %s' % (name, 'taken; usage %s; gateway %s' % (
            json.dumps(answer.get('usage')), json.dumps((answer.get('providerMetadata') or {}).get('gateway'))[:300])
            if record.get('status') == 200 else kit.words(record)[:600]))
    for name, gateway in (('zdr', {'zeroDataRetention': True}),
                          ('region', {'inferenceRegion': {'scope': 'zone', 'geoRegion': 'jp'}})):
        body = {'model': 'recraft/recraft-v4.1-flash', 'prompt': 'A plain red circle.', 'n': 1,
                'providerOptions': {'gateway': gateway}}
        record = kit.call('vercel', 'vc-image-' + name, 'POST', '/v1/images/generations', body, quiet=True, timeout=240)
        answer = record.get('body') or {}
        print('images %-8s -> %s' % (name, 'TAKEN, a picture was made; gateway %s' % json.dumps(
            (answer.get('providerMetadata') or {}).get('gateway'))[:300] if record.get('status') == 200
            else kit.words(record)[:600]))


if __name__ == '__main__':
    {'models': models, 'openrouter': openrouter, 'vercel': vercel}[sys.argv[1]]()
