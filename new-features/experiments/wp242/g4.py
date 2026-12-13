"""Google, fourth round: embeddings, one decision, a PDF, one search, one image."""
import base64
import json
import math
import sys
from probe import call, events
from g1 import ask, user, G, I
from a2 import png
from a3 import pdf_bytes

E2, E1 = 'gemini-embedding-2', 'gemini-embedding-001'


def short(record):
    r = record
    if r.get('status') != 200:
        return '%s %s' % (r.get('status'), json.dumps((r['error'].get('body') or r['error']['words']))[:300])
    return r['body']


def norm(values):
    return round(math.sqrt(sum(v * v for v in values)), 4)


def embeddings():
    def one(model, text, **extra):
        return {'model': 'models/' + model, 'content': {'parts': [{'text': text}]}, **extra}
    r = call('google', 'embed-single', 'POST', '/v1beta/models/%s:embedContent' % E2, one(E2, 'title: none | text: The heron stands in the reeds.'), quiet=True)
    b = r['body']
    print('single keys:', sorted(b), {k: (len(v) if isinstance(v, list) else v) for k, v in b['embedding'].items()}, 'norm', norm(b['embedding']['values']), b.get('usageMetadata'))
    for model in (E2, E1):
        for size in (None, 768, 128, 100, 4000):
            extra = {} if size is None else {'outputDimensionality': size}
            r = call('google', 'embed-%s-size-%s' % (model, size), 'POST', '/v1beta/models/%s:embedContent' % model, one(model, 'The heron stands in the reeds.', **extra), quiet=True)
            got = short(r)
            print(' ', model, size, (len(got['embedding']['values']), 'norm', norm(got['embedding']['values'])) if isinstance(got, dict) else got)
    r = call('google', 'embed-task-field-on-2', 'POST', '/v1beta/models/%s:embedContent' % E2, one(E2, 'The heron.', taskType='RETRIEVAL_QUERY'), quiet=True)
    print('  taskType on embedding-2:', 'taken' if r.get('status') == 200 else short(r))
    r = call('google', 'embed-task-field-on-1', 'POST', '/v1beta/models/%s:embedContent' % E1, one(E1, 'The heron.', taskType='RETRIEVAL_QUERY'), quiet=True)
    print('  taskType on embedding-001:', 'taken' if r.get('status') == 200 else short(r))
    for count in (2, 100, 101, 250):
        body = {'requests': [one(E2, 'Sentence number %d about herons.' % n, outputDimensionality=128) for n in range(count)]}
        r = call('google', 'embed-batch-%d' % count, 'POST', '/v1beta/models/%s:batchEmbedContents' % E2, body, quiet=True)
        got = short(r)
        print('  batch', count, (sorted(got), len(got['embeddings']), got.get('usageMetadata')) if isinstance(got, dict) else got)
        path = 'out/google-embed-batch-%d.json' % count
        kept = json.load(open(path))
        if 'body' in kept and 'embeddings' in kept['body']:
            kept['body']['embeddings'] = kept['body']['embeddings'][:1] + ['(%d more)' % (count - 1)]
        kept['request']['body']['requests'] = kept['request']['body']['requests'][:1] + ['(%d more)' % (count - 1)]
        json.dump(kept, open(path, 'w'), indent=1)
    image = base64.b64encode(png()).decode()
    part = {'inline_data': {'mime_type': 'image/png', 'data': image}}
    r = call('google', 'embed-image', 'POST', '/v1beta/models/%s:embedContent' % E2, {'content': {'parts': [part]}, 'outputDimensionality': 128}, quiet=True)
    got = short(r)
    print('  image:', (len(got['embedding']['values']), got.get('usageMetadata')) if isinstance(got, dict) else got)
    r = call('google', 'embed-image-on-001', 'POST', '/v1beta/models/%s:embedContent' % E1, {'content': {'parts': [part]}}, quiet=True)
    print('  image on 001:', 'taken' if r.get('status') == 200 else short(r))
    body = {'requests': [{'model': 'models/' + E2, 'content': {'parts': [part]}, 'outputDimensionality': 128} for n in range(7)]}
    r = call('google', 'embed-batch-7-images', 'POST', '/v1beta/models/%s:batchEmbedContents' % E2, body, quiet=True)
    got = short(r)
    print('  seven images in a batch:', len(got['embeddings']) if isinstance(got, dict) else got)
    r = call('google', 'embed-7-images-one-content', 'POST', '/v1beta/models/%s:embedContent' % E2, {'content': {'parts': [part] * 7}, 'outputDimensionality': 128}, quiet=True)
    got = short(r)
    print('  seven images in one content:', len(got['embedding']['values']) if isinstance(got, dict) else got)
    long_text = 'heron ' * 12000
    for model in (E2, E1):
        r = call('google', 'embed-long-%s' % model, 'POST', '/v1beta/models/%s:embedContent' % model, one(model, long_text, outputDimensionality=128), quiet=True)
        got = short(r)
        print('  long input on', model, (len(got['embedding']['values']), got.get('usageMetadata'), {k: v for k, v in got['embedding'].items() if k != 'values'}) if isinstance(got, dict) else got)
        path = 'out/google-embed-long-%s.json' % model
        kept = json.load(open(path))
        kept['request']['body']['content'] = '("heron " 12,000 times)'
        json.dump(kept, open(path, 'w'), indent=1)
    r = call('google', 'embed-count', 'POST', '/v1beta/models/%s:countTokens' % E2, {'contents': [{'parts': [{'text': long_text}]}]}, quiet=True)
    print('  count of the long text:', short(r))


def decision():
    image = base64.b64encode(png()).decode()
    body = {'model': 'gemini-decision-1', 'input': [{'type': 'text', 'text': 'A customer sent this picture of the paint sample they received. They ordered green.'},
                                                    {'type': 'image', 'data': image, 'mime_type': 'image/png'}],
            'questions': {
                'is_red': {'type': 'noul', 'instructions': 'Is the sample in the picture red?'},
                'colour': {'type': 'choice', 'instructions': 'Which colour is the sample?', 'criteria': {'red': '', 'green': '', 'blue': '', 'other': 'Any other colour.'}},
                'mismatch': {'type': 'score', 'instructions': 'How far is the sample from what was ordered?', 'criteria': ['The same colour.', 'A near shade.', 'A different colour altogether.']}}}
    r = call('google', 'decision', 'POST', '/v1beta/decisions', body)
    print(json.dumps(short(r))[:1500])
    r = call('google', 'decision-box', 'POST', '/v1beta/decisions', dict(body, questions={'where': {'type': 'box', 'instructions': 'Where is the red area?'}}))
    print(json.dumps(short(r))[:500])
    r = call('google', 'decision-string-input', 'POST', '/v1beta/decisions', {'model': 'gemini-decision-1', 'store': False, 'input': 'The mug arrived cracked.', 'questions': {'damaged': {'type': 'noul', 'instructions': 'Did the item arrive damaged?'}}})
    print(json.dumps(short(r))[:500])
    for mime, data in (('image/webp', 'UklGRhoAAABXRUJQVlA4TA0AAAAvAAAAEAcQERGIiP4HAA=='), ('image/gif', 'R0lGODlhAQABAIAAAP8AAAAAACwAAAAAAQABAAACAkQBADs=')):
        r = call('google', 'decision-%s' % mime.split('/')[1], 'POST', '/v1beta/decisions', {'model': 'gemini-decision-1', 'input': [{'type': 'image', 'data': data, 'mime_type': mime}],
                 'questions': {'red': {'type': 'noul', 'instructions': 'Is the picture mostly red?'}}}, quiet=True)
        print('  ', mime, json.dumps(short(r))[:260])


def pdf():
    data = base64.b64encode(pdf_bytes()).decode()
    b = ask('pdf', {'input': [{'type': 'user_input', 'content': [
        {'type': 'document', 'data': data, 'mime_type': 'application/pdf'},
        {'type': 'text', 'text': 'What colour is the heron, and how much does the kettle hold? One line.'}]}]})
    print('  ', [s.get('content') for s in (b or {}).get('steps', []) if s['type'] == 'model_output'])
    image = base64.b64encode(png()).decode()
    b = ask('image-in', {'input': [{'type': 'user_input', 'content': [
        {'type': 'image', 'data': image, 'mime_type': 'image/png'}, {'type': 'text', 'text': 'What colour is this square? One word.'}]}]})
    print('  ', [s.get('content') for s in (b or {}).get('steps', []) if s['type'] == 'model_output'])


def search():
    body = {'model': G, 'store': False, 'stream': True, 'tools': [{'type': 'google_search'}],
            'input': 'Search the web once: what is the tallest mountain in Norway? One line, with the source.'}
    r = call('google', 'search-stream', 'POST', I, body, stream=True, timeout=180)
    if r.get('status') != 200:
        print(r['error'])
        return
    seen = []
    for e in events(r):
        k = e.get('event_type')
        if k == 'step.start':
            k += ':' + e['step']['type']
            print('  start', json.dumps(e['step'])[:400])
        if k == 'step.delta':
            k += ':' + e['delta']['type']
            if e['delta']['type'] not in ('text', 'thought_summary'):
                print('  delta', json.dumps(e['delta'])[:400])
        if k == 'interaction.completed':
            print('  ', json.dumps(e['interaction'])[:600])
        if not seen or seen[-1] != k:
            seen.append(k)
    print(seen)


def image():
    M = 'gemini-3.1-flash-lite-image'
    for name, fmt in (('bad-size', {'type': 'image', 'image_size': '8K'}), ('bad-ratio', {'type': 'image', 'aspect_ratio': '7:3'}),
                      ('bad-background', {'type': 'image', 'background': 'transparent'}), ('bad-mime', {'type': 'image', 'mime_type': 'image/webp'}),
                      ('with-cap', None)):
        body = {'model': M, 'store': False, 'input': [{'type': 'text', 'text': 'A plain red circle on white.'}]}
        if fmt:
            body['response_format'] = fmt
        else:
            body['generation_config'] = {'max_output_tokens': 1}
            body['response_format'] = {'type': 'image', 'image_size': '0.5K'}
        r = call('google', 'image-' + name, 'POST', I, body, timeout=300, quiet=True)
        if r.get('status') == 200:
            b = r['body']
            for s in b.get('steps', []):
                for c in s.get('content', []) or []:
                    if c.get('type') == 'image':
                        c['data'] = '(%d characters of base64)' % len(c.get('data', ''))
            json.dump(dict(r, body=b), open('out/google-image-%s.json' % name, 'w'), indent=1)
            print(' ', name, 'TAKEN', b.get('status'), json.dumps(b)[:500])
        else:
            print(' ', name, short(r))


def image_one():
    M = 'gemini-3.1-flash-lite-image'
    body = {'model': M, 'store': False, 'input': [{'type': 'text', 'text': 'A plain red circle on a white ground, flat, no text.'}],
            'response_format': {'type': 'image', 'aspect_ratio': '1:1', 'image_size': '1K', 'mime_type': 'image/jpeg'}}
    r = call('google', 'image-one', 'POST', I, body, timeout=300, quiet=True)
    if r.get('status') != 200:
        print(short(r))
        return
    b = r['body']
    for s in b.get('steps', []):
        for c in s.get('content', []) or []:
            if c.get('type') == 'image':
                raw = base64.b64decode(c['data'])
                open('out/one-image.jpg', 'wb').write(raw)
                c['data'] = '(%d bytes, kept as one-image.jpg)' % len(raw)
    json.dump(dict(r, body=b), open('out/google-image-one.json', 'w'), indent=1)
    print(json.dumps(b)[:1500], r['seconds'])


if __name__ == '__main__':
    for step in sys.argv[1:]:
        globals()[step]()
