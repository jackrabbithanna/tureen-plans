"""WP-346, Anthropic: how citations come in a stream beside a tool and carried thinking, and whether the reply goes
back; what a changed `ttl` in the middle of a run does to the cache; whether changing the speed within a run ends the
cache or drops thinking, and what a model without fast mode says.

usage: python3 anthropic.py citations | ttl | speed [MODEL] | pdf"""
import json
import sys
import time

import kit

M = '/v1/messages'
HAIKU = 'claude-haiku-5-5'
NONCE = 'Run %d. ' % int(time.time())
WEATHER = {'name': 'get_weather', 'description': 'Get the current weather for one city.',
           'input_schema': {'type': 'object', 'properties': {'city': {'type': 'string'}}, 'required': ['city']}}
THINK = {'type': 'adaptive', 'display': 'summarized'}
HANDBOOK = ('The storeroom is opened at eight. Every shelf is dusted on the first working day of the month. '
            'The kiln is never left alone while it fires. Visitors sign the book by the door.')


def usage_of(events):
    usage = {}
    for event in events:
        if event.get('type') == 'message_start':
            usage.update((event.get('message') or {}).get('usage') or {})
        elif event.get('type') == 'message_delta':
            usage.update(event.get('usage') or {})
    return usage


def blocks_of(events):
    """The reply's content blocks, put together from a stream as a client must to send them back."""
    blocks = {}
    for event in events:
        kind = event.get('type')
        if kind == 'content_block_start':
            blocks[event['index']] = dict(event['content_block'])
            if blocks[event['index']].get('type') == 'tool_use':
                blocks[event['index']]['_json'] = ''
        elif kind == 'content_block_delta':
            block, delta = blocks[event['index']], event['delta']
            step = delta.get('type')
            if step == 'text_delta':
                block['text'] = block.get('text', '') + delta['text']
            elif step == 'thinking_delta':
                block['thinking'] = block.get('thinking', '') + delta['thinking']
            elif step == 'signature_delta':
                block['signature'] = block.get('signature', '') + delta['signature']
            elif step == 'input_json_delta':
                block['_json'] += delta['partial_json']
            elif step == 'citations_delta':
                block.setdefault('citations', []).append(delta['citation'])
    made = []
    for index in sorted(blocks):
        block = blocks[index]
        if block.get('type') == 'tool_use':
            block['input'] = json.loads(block.pop('_json') or '{}')
        made.append(block)
    return made


def shape(events):
    """The stream in short: each block's start and the kinds of its deltas, in order."""
    said, last = [], None
    for event in events:
        kind = event.get('type')
        if kind == 'content_block_start':
            block = event['content_block']
            said.append('[%d start %s%s]' % (event['index'], block.get('type'),
                                             ' citations=%s' % json.dumps(block['citations']) if 'citations' in block else ''))
            last = None
        elif kind == 'content_block_delta':
            step = event['delta'].get('type')
            if step != last:
                said.append(step)
                last = step
        elif kind == 'message_delta':
            said.append('stop=%s' % (event.get('delta') or {}).get('stop_reason'))
    return ' '.join(said)


def send(name, body, stream=True, headers=None):
    record = kit.call('anthropic', name, 'POST', M, dict(body, **({'stream': True} if stream else {})), stream=stream,
                      headers=headers, quiet=True)
    events = kit.stream_events(record) if stream else []
    return record, events


def citations():
    document = {'type': 'document', 'source': {'type': 'text', 'media_type': 'text/plain', 'data': HANDBOOK},
                'title': 'Handbook', 'citations': {'enabled': True}}
    ask = {'role': 'user', 'content': [document, {'type': 'text', 'text': (
        'When are the shelves dusted, by the handbook? Quote it. Then look up the weather in Oslo with the tool.')}]}
    base = {'model': HAIKU, 'max_tokens': 1200, 'thinking': THINK, 'output_config': {'effort': 'low'},
            'tools': [WEATHER]}
    record, events = send('citations-1', dict(base, messages=[ask]))
    print('1. a document with citations, a tool and thinking:', kit.words(record))
    print('   stream:', shape(events))
    blocks = blocks_of(events)
    for block in blocks:
        kept = {k: (v if k != 'signature' else '<%d characters>' % len(v)) for k, v in block.items()}
        print('   block:', json.dumps(kept)[:700])
    print('   usage:', json.dumps(usage_of(events)))
    calls = [block for block in blocks if block.get('type') == 'tool_use']
    results = [{'type': 'tool_result', 'tool_use_id': call['id'], 'content': 'Sunny, 3 degrees.'} for call in calls]
    after = [{'role': 'user', 'content': results}] if results else [{'role': 'user', 'content': 'And who signs the book?'}]
    record, events = send('citations-2-back-whole', dict(base, messages=[ask, {'role': 'assistant', 'content': blocks}, *after]))
    print('2. the reply sent back as it came (thinking, text with its citations, the call):', kit.words(record))
    print('   stream:', shape(events))
    bare = [({k: v for k, v in block.items() if k != 'citations'} if block.get('type') == 'text' else block) for block in blocks]
    record, events = send('citations-3-back-bare', dict(base, messages=[ask, {'role': 'assistant', 'content': bare}, *after]))
    print('3. sent back with the citations taken off the text:', kit.words(record))
    joined = []
    for block in blocks:
        if block.get('type') == 'text' and joined and joined[-1].get('type') == 'text':
            joined[-1] = {'type': 'text', 'text': joined[-1]['text'] + block['text']}
        else:
            joined.append({k: v for k, v in block.items() if k != 'citations'} if block.get('type') == 'text' else block)
    record, events = send('citations-4-back-joined', dict(base, messages=[ask, {'role': 'assistant', 'content': joined}, *after]))
    print('4. sent back with the cited pieces of text joined into one block:', kit.words(record))
    schema = {'type': 'object', 'properties': {'day': {'type': 'string'}}, 'required': ['day'], 'additionalProperties': False}
    record, events = send('citations-5-schema', {'model': HAIKU, 'max_tokens': 300, 'messages': [ask],
                                                  'output_config': {'format': {'type': 'json_schema', 'schema': schema}}},
                          stream=False)
    print('5. citations with a JSON schema:', kit.words(record))
    record, events = send('citations-6-plain', {'model': HAIKU, 'max_tokens': 400, 'messages': [
        {'role': 'user', 'content': [document, {'type': 'text', 'text': 'When are the shelves dusted? Quote the handbook.'}]}]})
    print('6. no tool, no thinking:', kit.words(record))
    print('   stream:', shape(events))
    for block in blocks_of(events):
        print('   block:', json.dumps(block)[:600])
    print('   usage:', json.dumps(usage_of(events)))


def ttl():
    def body(marker, text='Say OK.', second=None):
        system = [{'type': 'text', 'text': NONCE + kit.PAD, 'cache_control': marker}]
        content = [{'type': 'text', 'text': text, **({'cache_control': second} if second else {})}]
        return {'model': HAIKU, 'max_tokens': 16, 'system': system, 'messages': [{'role': 'user', 'content': content}]}
    five, hour = {'type': 'ephemeral'}, {'type': 'ephemeral', 'ttl': '1h'}
    for name, marker in (('1-five', five), ('2-five-again', five), ('3-hour', hour), ('4-hour-again', hour),
                         ('5-five-after-hour', five), ('6-five-named', {'type': 'ephemeral', 'ttl': '5m'}),
                         ('7-bogus', {'type': 'ephemeral', 'ttl': '2h'})):
        record, _ = send('ttl-' + name, body(marker), stream=False)
        print('%-20s -> %s; usage %s' % (name, kit.words(record)[:300], json.dumps((record.get('body') or {}).get('usage'))))
        time.sleep(1)
    record, _ = send('ttl-8-order', body(five, kit.PAD + ' Say OK.', hour), stream=False)
    print('an hour after five minutes in one request ->', kit.words(record)[:500],
          json.dumps((record.get('body') or {}).get('usage')))
    record, _ = send('ttl-9-order-right', body(hour, kit.PAD + ' Say OK.', five), stream=False)
    print('five minutes after an hour in one request ->', kit.words(record)[:300],
          json.dumps((record.get('body') or {}).get('usage')))


def speed(model='claude-opus-5-5', effort='low', tag=''):
    record, _ = send('speed-haiku', {'model': HAIKU, 'max_tokens': 16, 'speed': 'fast',
                                     'messages': [{'role': 'user', 'content': 'Say OK.'}]}, stream=False)
    print('a model without fast mode (%s) ->' % HAIKU, kit.words(record)[:500])
    record, _ = send('speed-bogus', {'model': HAIKU, 'max_tokens': 16, 'speed': 'bogus',
                                     'messages': [{'role': 'user', 'content': 'Say OK.'}]}, stream=False)
    print('a speed there is none of ->', kit.words(record)[:500])
    system = [{'type': 'text', 'text': NONCE + kit.PAD + ' ' + kit.PAD, 'cache_control': {'type': 'ephemeral'}}]
    base = {'model': model, 'max_tokens': 500 if effort == 'low' else 1500, 'system': system, 'thinking': THINK,
            'output_config': {'effort': effort}, 'tools': [WEATHER]}
    ask = {'role': 'user', 'content': 'Which is warmer today, Oslo or Bergen? Use the tool for each, one call at a time.'
           + ('' if effort == 'low' else ' Then say how many degrees lie between them, and whether that is more or '
              'less than the 4 degrees that lay between them yesterday.')}
    messages = [ask]

    def step(name, extra):
        record, events = send('speed-' + tag + name, dict(base, messages=messages, **extra))
        usage = usage_of(events)
        blocks = blocks_of(events)
        print('%-22s -> %s; blocks %s; speed %s; read %s, written %s, in %s, out %s' % (
            name, kit.words(record)[:400], [block.get('type') for block in blocks], usage.get('speed'),
            usage.get('cache_read_input_tokens'), usage.get('cache_creation_input_tokens'), usage.get('input_tokens'),
            usage.get('output_tokens')))
        limits = {k: v for k, v in (record.get('response_headers') or {}).items() if 'fast' in k}
        if limits:
            print('   headers:', json.dumps(limits))
        return record, blocks

    def go_on(blocks):
        calls = [block for block in blocks if block.get('type') == 'tool_use']
        if not calls:
            return False
        messages.append({'role': 'assistant', 'content': blocks})
        messages.append({'role': 'user', 'content': [
            {'type': 'tool_result', 'tool_use_id': call['id'], 'content': 'Cloudy, %d degrees.' % (2 + len(messages))}
            for call in calls]})
        return True
    record, blocks = step('1-standard', {})
    if record.get('status') != 200 or not go_on(blocks):
        return
    if tag:
        # The thinking of a reply at standard speed, carried into a fast request, and the other way.
        record, blocks = step('2-fast-with-standard-thinking', {'speed': 'fast'})
        if record.get('status') == 200 and go_on(blocks):
            step('3-standard-with-both', {})
            step('4-fast-with-both', {'speed': 'fast'})
        return
    record, blocks = step('2-fast', {'speed': 'fast'})
    if record.get('status') != 200:
        return
    step('3-fast-again', {'speed': 'fast'})
    step('4-standard-again', {})
    if go_on(blocks):
        step('5-fast-with-fast-thinking', {'speed': 'fast'})
        step('6-standard-with-fast-thinking', {'speed': 'standard'})


# WP-351's questions, asked on 2026-12-26 after the first run: a PDF's citations (pages), documents in two messages,
# citations on one document and not another, and the passages of a search as `search_result` blocks.

def small_pdf(pages):
    """A PDF of plain text, one string a page, written by hand: no library, a few hundred bytes."""
    objects = [b'<< /Type /Catalog /Pages 2 0 R >>', None, b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>']
    kids = []
    for text in pages:
        lines = [text[i:i + 80] for i in range(0, len(text), 80)]
        stream = b'BT /F1 11 Tf 50 760 Td 14 TL ' + b' '.join(
            b'(' + line.replace('\\', '').replace('(', '[').replace(')', ']').encode('latin-1') + b") '" for line in lines) + b' ET'
        objects.append(b'<< /Length %d >>\nstream\n' % len(stream) + stream + b'\nendstream')
        objects.append(b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents %d 0 R '
                       b'/Resources << /Font << /F1 3 0 R >> >> >>' % len(objects))
        kids.append(len(objects))
    objects[1] = b'<< /Type /Pages /Kids [' + b' '.join(b'%d 0 R' % kid for kid in kids) + b'] /Count %d >>' % len(kids)
    out, offsets = bytearray(b'%PDF-1.4\n'), []
    for number, body in enumerate(objects, 1):
        offsets.append(len(out))
        out += b'%d 0 obj\n' % number + body + b'\nendobj\n'
    start = len(out)
    out += b'xref\n0 %d\n0000000000 65535 f \n' % (len(objects) + 1) + b''.join(b'%010d 00000 n \n' % at for at in offsets)
    out += b'trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n' % (len(objects) + 1, start)
    return bytes(out)


PAGES = ['The Larder Handbook, page one. The larder is opened at seven in the morning by the keeper of the keys. '
         'Flour is kept on the second shelf, in the tin with the green lid, and is weighed every Monday.',
         'The Larder Handbook, page two. Salt is ordered from Hallstatt twice a year. The cellar is kept at eleven '
         'degrees, and the door to it is never left open for longer than one minute.']
PASSAGES = [('Orchard notes', 'tureen:passage/1', 'The Bramley trees were planted in 1987 along the north wall.'),
            ('Orchard notes', 'tureen:passage/2', 'Pruning is done in February, before the buds break.'),
            ('Bee journal', 'https://example.org/bees', 'The hives are moved to the heather in the second week of August.')]


def cited(blocks):
    return [(block.get('text', '')[:60], [{k: (v if k != 'cited_text' else v[:50]) for k, v in each.items()}
                                          for each in block.get('citations') or []])
            for block in blocks if block.get('type') == 'text' and block.get('citations')]


def pdf():
    import base64
    data = base64.b64encode(small_pdf(PAGES)).decode()
    paper = {'type': 'document', 'source': {'type': 'base64', 'media_type': 'application/pdf', 'data': data},
             'citations': {'enabled': True}}
    plain = {'type': 'document', 'source': {'type': 'text', 'media_type': 'text/plain', 'data': HANDBOOK},
             'citations': {'enabled': True}}
    base = {'model': 'claude-haiku-5-5', 'max_tokens': 400}
    question = 'Where is the flour kept, and at how many degrees is the cellar kept? Answer in two short sentences, from the document.'

    def go(name, messages, **extra):
        record, events = send('pdf-' + name, dict(base, messages=messages, **extra))
        blocks = blocks_of(events) if record.get('status') == 200 else []
        print('%-26s -> %s; blocks %s' % (name, kit.words(record)[:420] if record.get('status') != 200 else 'taken',
                                         [block.get('type') for block in blocks]))
        for text, found in cited(blocks):
            print('      %r cites %s' % (text, json.dumps(found)[:420]))
        return record, blocks

    first = [{'role': 'user', 'content': [paper, {'type': 'text', 'text': question}]}]
    record, blocks = go('one', first)
    if record.get('status') == 200:
        joined = [{'type': 'text', 'text': ''.join(block.get('text', '') for block in blocks if block.get('type') == 'text')}]
        go('later-turn', first + [{'role': 'assistant', 'content': joined},
                                  {'role': 'user', 'content': 'And who opens the larder, and when? One sentence, from the document.'}])
    go('two-messages', [{'role': 'user', 'content': [plain, {'type': 'text', 'text': 'Note this handbook.'}]},
                        {'role': 'assistant', 'content': 'Noted.'},
                        {'role': 'user', 'content': [paper, {'type': 'text', 'text': question + ' Then say in one sentence '
                                                             'what the first handbook says about badges or keys, if anything.'}]}])
    go('one-on-one-off', [{'role': 'user', 'content': [dict(plain, citations={'enabled': False}), paper,
                                                      {'type': 'text', 'text': question}]}])
    go('one-on-one-unsaid', [{'role': 'user', 'content': [{k: v for k, v in plain.items() if k != 'citations'}, paper,
                                                         {'type': 'text', 'text': question}]}])
    results = [{'type': 'search_result', 'source': source, 'title': title, 'content': [{'type': 'text', 'text': text}],
                'citations': {'enabled': True}} for title, source, text in PASSAGES]
    ask = 'When were the Bramley trees planted, and when are the hives moved? Two short sentences, from the passages.'
    go('passages', [{'role': 'user', 'content': results + [{'type': 'text', 'text': ask}]}])
    go('passages-and-pdf', [{'role': 'user', 'content': [paper] + results + [{'type': 'text', 'text': ask + ' ' + question}]}])
    go('passages-off-pdf-on', [{'role': 'user', 'content': [paper] + [dict(each, citations={'enabled': False}) for each in results]
                                + [{'type': 'text', 'text': ask}]}])
    go('passages-with-schema', [{'role': 'user', 'content': results + [{'type': 'text', 'text': ask}]}],
       output_config={'format': {'type': 'json_schema', 'schema': {'type': 'object', 'properties': {
           'year': {'type': 'integer'}}, 'required': ['year'], 'additionalProperties': False}}})
    go('passages-system', [{'role': 'user', 'content': results + [{'type': 'text', 'text': ask}]}],
       system='Answer from the passages given. If they do not say, say so.', thinking=THINK)


if __name__ == '__main__':
    {'citations': citations, 'ttl': ttl, 'speed': speed, 'pdf': pdf}[sys.argv[1]](*sys.argv[2:])
