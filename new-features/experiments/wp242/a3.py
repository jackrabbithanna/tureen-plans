"""Anthropic, third round: structured output, Tureen's tools whole, errors, the fallback beta, caching, the count
call, a PDF and one search."""
import base64
import json
import sys
from probe import call, SERVICES
import probe

H = 'claude-haiku-5-5'
M = '/v1/messages'
TOOLS = [{'name': t['function']['name'], 'description': t['function']['description'],
          'input_schema': t['function']['parameters']} for t in json.load(open('tureen-tools.json'))]
SCHEMA = {'type': 'object', 'properties': {'city': {'type': 'string'}, 'warm': {'type': 'boolean'},
                                           'degrees': {'type': 'number'}},
          'required': ['city', 'warm', 'degrees'], 'additionalProperties': False}


def show(name, body, headers=None, path=M, quiet_usage=False):
    r = call('anthropic', name, 'POST', path, body, headers=headers, quiet=True)
    if r.get('status') != 200:
        print(name, '->', r.get('status'), (r['error']['words'] or '')[:500])
        return r
    b = r['body']
    print(name, '->', 200, b.get('stop_reason'), [x['type'] for x in b.get('content', [])], b.get('usage') if not quiet_usage else '',
          b.get('model', ''))
    return r


def say(text, cap=100, **extra):
    return {'model': H, 'max_tokens': cap, 'messages': [{'role': 'user', 'content': text}], **extra}


def structured():
    r = show('structured', say('Oslo is at 4 degrees. Report it.', 200, output_config={'format': {'type': 'json_schema', 'schema': SCHEMA}}))
    print('  text:', [x.get('text') for x in r['body']['content'] if x['type'] == 'text'])
    show('structured-json-no-schema', say('Give a JSON object with a key "a" set to 1.', 100, output_config={'format': {'type': 'json_object'}}))
    show('structured-json-type-only', say('Give a JSON object with a key "a" set to 1.', 100, output_config={'format': {'type': 'json_schema'}}))
    loose = {'type': 'object'}
    show('structured-loose-schema', say('Give a JSON object with a key "a" set to 1.', 100, output_config={'format': {'type': 'json_schema', 'schema': loose}}))
    # A schema as a Tureen user might write one: optional keys, no additionalProperties, a minimum.
    users = {'type': 'object', 'properties': {'name': {'type': 'string', 'minLength': 1}, 'age': {'type': 'integer', 'minimum': 0},
                                              'tags': {'type': 'array', 'items': {'type': 'string'}, 'maxItems': 3}}, 'required': ['name']}
    r = show('structured-users-schema', say('A person named Ada, 36, tags: maths.', 200, output_config={'format': {'type': 'json_schema', 'schema': users}}))
    # With tools and thinking beside it.
    show('structured-with-tools', say('Oslo is at 4 degrees. Report it.', 400, tools=TOOLS[:3], output_config={'format': {'type': 'json_schema', 'schema': SCHEMA}}))


def tools():
    r = show('tools-whole', say('List the files in the folder /tmp/example with the ls tool.', 400, tools=TOOLS))
    if r.get('status') == 200:
        print('  calls:', [(x['name'], x['input']) for x in r['body']['content'] if x['type'] == 'tool_use'])
    strict = [dict(t, strict=True) for t in TOOLS]
    show('tools-whole-strict', say('List the files in the folder /tmp/example with the ls tool.', 400, tools=strict))
    for t in TOOLS:
        r = call('anthropic', 'tools-strict-%s' % t['name'], 'POST', M, say('Say OK.', 16, tools=[dict(t, strict=True)]), quiet=True)
        print('   strict', t['name'], r.get('status'), '' if r.get('status') == 200 else r['error']['words'][:200])


def errors():
    real = SERVICES['anthropic']
    SERVICES['anthropic'] = (real[0], 'wrong.key', real[2], real[3])
    import os
    wrong = os.path.expanduser('~/.config/tureen/wrong.key')
    r = None
    try:
        # A key file of the experiment's own, made of the wrong value, removed at once.
        with open(wrong, 'w') as handle:
            handle.write('sk-ant-api03-not-a-key')
        r = call('anthropic', 'error-wrong-key', 'POST', M, say('Say OK.', 16))
    finally:
        os.remove(wrong)
        SERVICES['anthropic'] = real
    print(json.dumps(r['error'])[:500])
    for name, body in (('unknown-model', dict(say('Say OK.', 16), model='claude-not-a-model')),
                       ('no-messages', {'model': H, 'max_tokens': 16, 'messages': []}),
                       ('bad-role', {'model': H, 'max_tokens': 16, 'messages': [{'role': 'tool', 'content': 'x'}]})):
        r = call('anthropic', 'error-' + name, 'POST', M, body)
        print(json.dumps(r['error'])[:500])
    r = call('anthropic', 'error-not-found', 'GET', '/v1/models/claude-not-a-model')
    print(json.dumps(r['error'])[:400])
    # The headers of an ordinary reply: the rate limit's.
    r = call('anthropic', 'headers', 'POST', M, say('Say OK.', 16))
    print({k: v for k, v in r['response_headers'].items() if 'ratelimit' in k or k in ('retry-after', 'content-type')})


def too_long():
    # About 1.1M tokens of input would cost $0.5 at the long rate if taken; it is refused before it is run.
    text = 'heron ' * 1100000
    r = call('anthropic', 'error-too-long', 'POST', M, say(text, 16), timeout=300)
    print(r.get('status'), json.dumps(r.get('error') or r.get('body'))[:600])
    # What is kept of the request is not the six megabytes.
    path = 'out/anthropic-error-too-long.json'
    kept = json.load(open(path))
    kept['request']['body']['messages'][0]['content'] = '("heron " 1,100,000 times)'
    json.dump(kept, open(path, 'w'), indent=1)


def fallback():
    beta = {'anthropic-beta': 'server-side-fallback-2026-07-01'}
    r = call('anthropic', 'models-with-fallback-header', 'GET', '/v1/models?limit=100', headers=beta, quiet=True)
    for m in r['body']['data']:
        extra = {k: v for k, v in m.items() if 'fallback' in k}
        print('  ', m['id'], extra)
    show('fallback-haiku-default', say('Say OK.', 16, fallbacks='default'), beta)
    show('fallback-haiku-no-header', say('Say OK.', 16, fallbacks='default'))
    r = show('fallback-sonnet55-default', dict(say('Say OK.', 16, fallbacks='default'), model='claude-sonnet-5-5'), beta)
    if r.get('status') == 200:
        print('  usage.iterations:', r['body']['usage'].get('iterations'), 'model:', r['body'].get('model'))


def caching():
    system = [{'type': 'text', 'text': 'You are terse. ' + 'The heron stands in the reeds. ' * 400, 'cache_control': {'type': 'ephemeral'}}]
    for n in (1, 2):
        show('cache-system-%d' % n, say('Say OK.', 16, system=system))
    # The least that caches: prefixes of rising size, each sent twice.
    for words in (60, 100, 140, 200):
        system = [{'type': 'text', 'text': 'Reply in one word. ' + 'The %d herons stand in the reeds. ' % words * words, 'cache_control': {'type': 'ephemeral'}}]
        for n in (1, 2):
            r = call('anthropic', 'cache-least-%d-%d' % (words, n), 'POST', M, say('Say OK.', 16, system=system), quiet=True)
            u = r['body']['usage']
            print('  least', words, n, u['input_tokens'], u['cache_creation_input_tokens'], u['cache_read_input_tokens'])
    # Markers as WP-251 would place them: after the tools, after the system prompt, at the end of the history.
    marked = [dict(t) for t in TOOLS]
    marked[-1]['cache_control'] = {'type': 'ephemeral'}
    system = [{'type': 'text', 'text': 'You are an agent that works with files. Be brief.', 'cache_control': {'type': 'ephemeral'}}]
    first = {'role': 'user', 'content': [{'type': 'text', 'text': 'List /tmp/example with ls.', 'cache_control': {'type': 'ephemeral'}}]}
    r1 = show('cache-agent-1', {'model': H, 'max_tokens': 300, 'tools': marked, 'system': system, 'messages': [first]})
    a1 = {'role': 'assistant', 'content': r1['body']['content']}
    calls = [b for b in r1['body']['content'] if b['type'] == 'tool_use']
    plain = {'role': 'user', 'content': [{'type': 'text', 'text': 'List /tmp/example with ls.'}]}
    t1 = {'role': 'user', 'content': [{'type': 'tool_result', 'tool_use_id': c['id'], 'content': 'a.txt\nb.txt'} for c in calls]}
    t1['content'][-1]['cache_control'] = {'type': 'ephemeral'}
    show('cache-agent-2', {'model': H, 'max_tokens': 300, 'tools': marked, 'system': system, 'messages': [plain, a1, t1]})
    # The top-level marker, which places itself.
    show('cache-auto-1', {'model': H, 'max_tokens': 300, 'tools': TOOLS, 'system': 'You are an agent that works with files. Be short.', 'cache_control': {'type': 'ephemeral'}, 'messages': [plain]})
    show('cache-auto-2', {'model': H, 'max_tokens': 300, 'tools': TOOLS, 'system': 'You are an agent that works with files. Be short.', 'cache_control': {'type': 'ephemeral'}, 'messages': [plain, a1, {'role': 'user', 'content': [{'type': 'tool_result', 'tool_use_id': c['id'], 'content': 'a.txt\nb.txt'} for c in calls]}]})


def count():
    body = {'model': H, 'tools': TOOLS, 'system': 'You are an agent that works with files. Be brief.',
            'messages': [{'role': 'user', 'content': 'List /tmp/example with ls.'}]}
    r = call('anthropic', 'count-tools', 'POST', '/v1/messages/count_tokens', body)
    print(r.get('body') or r.get('error'))
    r2 = show('count-tools-sent', dict(body, max_tokens=200))
    plain = {'model': H, 'messages': [{'role': 'user', 'content': 'Name three primary colours, one per line.'}]}
    print(call('anthropic', 'count-plain', 'POST', '/v1/messages/count_tokens', plain).get('body'), 'against 20 in the stream-text reply')
    print(call('anthropic', 'count-with-max-tokens', 'POST', '/v1/messages/count_tokens', dict(plain, max_tokens=5)).get('error'))


def pdf_bytes():
    """A PDF of two pages, made by hand: a sentence on each."""
    def page(text):
        return ('BT /F1 18 Tf 72 720 Td (%s) Tj ET' % text).encode()
    objects = [b'<< /Type /Catalog /Pages 2 0 R >>', b'<< /Type /Pages /Kids [3 0 R 5 0 R] /Count 2 >>']
    streams = [page('The heron on page one is grey.'), page('The kettle on page two holds 3 litres.')]
    for index, stream in enumerate(streams):
        objects.append(('<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents %d 0 R /Resources << /Font << /F1 7 0 R >> >> >>' % (4 + index * 2)).encode())
        objects.append(b'<< /Length %d >>\nstream\n' % len(stream) + stream + b'\nendstream')
    objects.append(b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>')
    out, offsets = b'%PDF-1.4\n', []
    for number, body in enumerate(objects, 1):
        offsets.append(len(out))
        out += b'%d 0 obj\n' % number + body + b'\nendobj\n'
    xref = len(out)
    out += b'xref\n0 %d\n0000000000 65535 f \n' % (len(objects) + 1)
    for offset in offsets:
        out += b'%010d 00000 n \n' % offset
    out += b'trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n' % (len(objects) + 1, xref)
    return out


def pdf():
    data = pdf_bytes()
    open('two-pages.pdf', 'wb').write(data)
    doc = {'type': 'document', 'source': {'type': 'base64', 'media_type': 'application/pdf', 'data': base64.b64encode(data).decode()}}
    r = show('pdf', {'model': H, 'max_tokens': 200, 'messages': [{'role': 'user', 'content': [
        doc, {'type': 'text', 'text': 'What colour is the heron, and how much does the kettle hold? One line.'}]}]})
    print('  ', [x.get('text') for x in r['body']['content'] if x['type'] == 'text'])
    print(call('anthropic', 'pdf-count', 'POST', '/v1/messages/count_tokens', {'model': H, 'messages': [{'role': 'user', 'content': [doc]}]}).get('body'))
    print(call('anthropic', 'pdf-count-none', 'POST', '/v1/messages/count_tokens', {'model': H, 'messages': [{'role': 'user', 'content': 'x'}]}).get('body'))


def search():
    body = {'model': H, 'max_tokens': 1500, 'stream': True, 'tools': [{'type': 'web_search_20260318', 'name': 'web_search', 'max_uses': 3}],
            'messages': [{'role': 'user', 'content': 'Search the web once: what is the tallest mountain in Norway? One line, with the source.'}]}
    r = call('anthropic', 'search-stream-2', 'POST', M, body, stream=True, timeout=180)
    if r.get('status') != 200:
        print(r['error'])
        return
    kinds = []
    for e in probe.events(r):
        k = e['type']
        if k == 'content_block_start':
            k += ':' + e['content_block']['type']
        elif k == 'content_block_delta':
            k += ':' + e['delta']['type']
        if not kinds or kinds[-1] != k:
            kinds.append(k)
        if e['type'] == 'message_delta':
            print('  ', e['delta'], e.get('usage'))
    print(kinds)


if __name__ == '__main__':
    for step in sys.argv[1:]:
        globals()[step]()
