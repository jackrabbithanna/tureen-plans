"""WP-346, OpenAI: who takes `service_tier: "fast"` and `text.verbosity`, and what one that does not says; whether
the count call's figure is the request's `input_tokens` for text, tools and an image, and how long it takes; whether
tokens written to the cache are part of `input_tokens`. Every request has `store: false`.

usage: python3 openai.py fast | rest | verbosity | count | cache"""
import base64
import json
import struct
import sys
import time
import zlib

import kit

R = '/v1/responses'
MODELS = ['gpt-4o-mini', 'gpt-4.1-mini', 'gpt-5.1', 'gpt-5.2', 'gpt-5.3-codex', 'gpt-5.4-nano', 'gpt-5.4-mini', 'gpt-5.4',
          'gpt-5.5', 'gpt-5.6-luna', 'gpt-5.6-terra', 'gpt-6-luna', 'gpt-6.1-terra', 'gpt-6-sol', 'gpt-6.2-sol',
          'gpt-6.3-astra', 'chat-latest']
WEATHER = {'type': 'function', 'name': 'get_weather', 'description': 'Get the current weather for one city.',
           'strict': False,
           'parameters': {'type': 'object', 'properties': {'city': {'type': 'string'}}, 'required': ['city']}}


def png(width=64, height=64):
    """A small plain picture, made here."""
    row = b'\x00' + b'\xc8\x30\x30' * width
    raw = zlib.compress(row * height)

    def chunk(kind, data):
        body = kind + data
        return struct.pack('>I', len(data)) + body + struct.pack('>I', zlib.crc32(body) & 0xffffffff)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0))
            + chunk(b'IDAT', raw) + chunk(b'IEND', b''))


def ask(name, model, extra, text='Say OK.', most=16):
    body = {'model': model, 'input': text, 'store': False, 'max_output_tokens': most, **extra}
    record = kit.call('openai', name, 'POST', R, body, quiet=True)
    reply = record.get('body') or {}
    return record, reply


def fast():
    for model in MODELS:
        for tier in ('fast', 'priority'):
            record, reply = ask('fast-%s-%s' % (tier, model), model, {'service_tier': tier})
            usage = reply.get('usage') or {}
            print('%-16s %-8s -> %s; served: %s; status %s; in %s out %s' % (
                model, tier, kit.words(record), reply.get('service_tier'), reply.get('status'),
                usage.get('input_tokens'), usage.get('output_tokens')))
            if record.get('status') != 200:
                break
    for tier in ('ultrafast', 'bogus'):
        record, reply = ask('fast-%s-gpt-5.4-nano' % tier, 'gpt-5.4-nano', {'service_tier': tier})
        print('gpt-5.4-nano %s -> %s; served: %s' % (tier, kit.words(record), reply.get('service_tier')))


# The chat models of Tureen's table that `MODELS` leaves out: asked once each, so that the table can say of every
# model whether it has a fast tier and takes a verbosity.
REST = ['o3', 'gpt-5', 'gpt-5-mini', 'gpt-5-nano', 'gpt-5-pro', 'gpt-5.2-pro', 'gpt-5.4-pro', 'gpt-5.5-pro', 'gpt-5.6-sol',
        'gpt-6-astra', 'gpt-6.1-sol', 'gpt-6.2-astra', 'gpt-4.1', 'gpt-4.1-nano', 'gpt-4o']


def rest():
    for model in REST:
        record, reply = ask('fast-fast-%s' % model, model, {'service_tier': 'fast'})
        counted = kit.call('openai', 'verbosity-count-low-%s' % model, 'POST', R + '/input_tokens',
                           {'model': model, 'input': 'Say OK.', 'text': {'verbosity': 'low'}}, quiet=True)
        print('%-14s fast -> %s; served: %s; status %s | verbosity low: %s' % (
            model, kit.words(record)[:160], reply.get('service_tier'), reply.get('status'), kit.words(counted)[:150]))


def verbosity():
    for model in MODELS:
        said = []
        for value in ('low', 'high', 'bogus'):
            record = kit.call('openai', 'verbosity-count-%s-%s' % (value, model), 'POST', R + '/input_tokens',
                              {'model': model, 'input': 'Say OK.', 'text': {'verbosity': value}}, quiet=True)
            said.append('%s: %s' % (value, kit.words(record)[:150]))
        print('%-16s %s' % (model, ' | '.join(said)))
    question = 'Explain in your own words why the sky is blue.'
    for model in ('gpt-5.4-nano', 'gpt-6-luna', 'gpt-4.1-mini'):
        for value in ('low', 'medium', 'high'):
            record, reply = ask('verbosity-%s-%s' % (value, model), model, {'text': {'verbosity': value}}, question, 1200)
            usage = reply.get('usage') or {}
            print('%-16s %-6s -> %s; out %s tokens; the reply says verbosity %s' % (
                model, value, kit.words(record)[:200], usage.get('output_tokens'),
                (reply.get('text') or {}).get('verbosity')))


def count():
    picture = 'data:image/png;base64,' + base64.b64encode(png()).decode()
    cases = {
        'text': {'input': 'Name three rivers of Europe, one a line.'},
        'long': {'input': kit.PAD + ' How many lines of the handbook were quoted?'},
        'tools': {'input': 'What is the weather in Oslo?', 'tools': [WEATHER]},
        'image': {'input': [{'role': 'user', 'content': [{'type': 'input_text', 'text': 'What colour is this?'},
                                                         {'type': 'input_image', 'image_url': picture}]}]},
        'system': {'instructions': 'You answer in one word.', 'input': 'Is water wet?'},
    }
    for model in ('gpt-5.4-nano', 'gpt-6-luna'):
        for name, case in cases.items():
            times = []
            for go in range(3):
                began = time.monotonic()
                counted = kit.call('openai', 'count-%s-%s-%d' % (name, model, go), 'POST', R + '/input_tokens',
                                   {'model': model, **case}, quiet=True)
                times.append(time.monotonic() - began)
            record = kit.call('openai', 'count-real-%s-%s' % (name, model), 'POST', R,
                              {'model': model, 'store': False, 'max_output_tokens': 16, **case}, quiet=True)
            usage = (record.get('body') or {}).get('usage') or {}
            print('%-13s %-6s count %s (%s) in %s s; the request used %s' % (
                model, name, (counted.get('body') or {}).get('input_tokens'), kit.words(counted)[:80],
                ', '.join('%.2f' % each for each in times), usage.get('input_tokens')))


def cache():
    prompt = kit.PAD + ' ' + kit.PAD + ' Reply with the one word OK.'
    for model, extra in (('gpt-6-luna', {}), ('gpt-5.6-luna', {}), ('gpt-5.4-nano', {}),
                         ('gpt-6-luna', {'prompt_cache_key': 'wp346-a'})):
        for go in range(3):
            record, reply = ask('cache-%s-%s-%d' % (model, 'key' if extra else 'plain', go), model, extra, prompt)
            usage = reply.get('usage') or {}
            print('%-13s %s go %d -> %s; usage %s' % (model, 'key  ' if extra else 'plain', go, kit.words(record)[:160],
                                                     json.dumps(usage)))
            time.sleep(2)


if __name__ == '__main__':
    {'fast': fast, 'rest': rest, 'verbosity': verbosity, 'count': count, 'cache': cache}[sys.argv[1]]()
