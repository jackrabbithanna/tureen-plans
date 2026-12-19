"""Google, for WP-248's brief: what each image model takes, learnt only from requests that are refused. Every request
here asks for a transparent background, which a model that has none refuses before it makes anything; a model is
first asked for that alone, and only one that refuses it is asked more. `gemini-nano-banana-3`, which has a
background by the documentation, is not asked at all."""
import base64
import json
import struct
import sys
import zlib
from probe import call

I = '/v1beta/interactions'
MODELS = ('gemini-3.1-flash-lite-image', 'gemini-3.1-flash-image', 'gemini-3.1-flash-image-preview', 'gemini-nano-banana-2.1',
          'gemini-3-pro-image', 'gemini-3-pro-image-preview', 'nano-banana-pro-preview')


def png(colour=(200, 30, 30), side=16):
    row = b'\x00' + bytes(colour) * side
    def chunk(kind, data):
        return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data) & 0xffffffff)
    return base64.b64encode(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', side, side, 8, 2, 0, 0, 0))
                            + chunk(b'IDAT', zlib.compress(row * side)) + chunk(b'IEND', b'')).decode()


def ask(name, model, fmt, images=0):
    content = [{'type': 'image', 'data': png((10 * n, 30, 30)), 'mime_type': 'image/png'} for n in range(images)]
    content.append({'type': 'text', 'text': 'A plain red circle on white.'})
    body = {'model': model, 'store': False, 'input': [{'type': 'user_input', 'content': content}],
            'response_format': dict({'type': 'image', 'background': 'transparent'}, **fmt)}
    r = call('google', 'img-' + name, 'POST', I, body, timeout=300, quiet=True)
    if r.get('status') == 200:
        b = r['body']
        for s in b.get('steps', []):
            for c in s.get('content', []) or []:
                if c.get('type') == 'image':
                    c['data'] = '(%d characters of base64)' % len(c.get('data', ''))
        json.dump(dict(r, body=b), open('out/google-img-%s.json' % name, 'w'), indent=1)
        print(name, '| TAKEN: AN IMAGE WAS MADE', b.get('usage'))
        return None
    words = (r['error'].get('body') or {}).get('error', {}).get('message') or r['error']['words']
    print(name, '|', r.get('status'), str(words)[:230])
    return str(words)


def main(which):
    for model in MODELS if which == 'all' else (which,):
        first = ask('transparent-%s' % model, model, {})
        if first is None or 'ransparent' not in first:
            print('  not asked more:', model)
            continue
        for size in ('512', '1K', '2K', '4K'):
            ask('size-%s-%s' % (size, model), model, {'image_size': size})
        for ratio in ('21:9', '1:8', '4:5'):
            ask('ratio-%s-%s' % (ratio.replace(':', 'x'), model), model, {'aspect_ratio': ratio})
        for count in (4, 15, 17):
            ask('refs-%d-%s' % (count, model), model, {}, images=count)


if __name__ == '__main__':
    main(sys.argv[1])
