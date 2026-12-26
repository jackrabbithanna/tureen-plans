"""WP-317: the tests' PDF of two pages through the two gateways, streamed, as a `file` part on chat completions.
usage: p3.py lists                    the two model lists kept (public, no charge), and who reads files by them
       p3.py openrouter MODEL [none]  one request; `none` leaves the plugins out (never used on a model that reads no
                                      files: OpenRouter would then parse the PDF itself, for a charge)
       p3.py vercel MODEL             one request"""
import json
import sys

from kit import call, events, said, two_pages

QUESTION = 'What colour is the heron, and how many litres does the kettle hold? Answer in one sentence.'
NATIVE = [{'id': 'file-parser', 'pdf': {'engine': 'native'}}]


def messages():
    return [{'role': 'user', 'content': [
        {'type': 'file', 'file': {'filename': 'two-pages.pdf',
                                  'file_data': 'data:application/pdf;base64,' + two_pages()}},
        {'type': 'text', 'text': QUESTION}]}]


def ask(service, path, model, extra):
    body = {'model': model, 'messages': messages(), 'stream': True, 'max_tokens': 400,
            'stream_options': {'include_usage': True}, **extra}
    name = 'pdf-%s%s' % (model.replace('/', '_'), '' if extra.get('plugins') or service == 'vercel' else '-no-plugins')
    record = call(service, name, 'POST', path, body, stream=True, quiet=True, timeout=180)
    text, usage, other = '', None, []
    for event in events(record):
        for choice in event.get('choices') or []:
            delta = choice.get('delta') or {}
            text += delta.get('content') or ''
        if event.get('usage'):
            usage = event['usage']
        if event.get('error'):
            other.append(event['error'])
    print('%s %s | %s | %ss' % (service, name, said(record), record.get('seconds')))
    print('    TEXT: %s' % json.dumps(text[:300]))
    print('    usage: %s' % json.dumps(usage)[:500])
    if other:
        print('    error in the stream: %s' % json.dumps(other)[:500])
    if record.get('status') == 200 and not text and not usage:
        print('    lines: %s' % json.dumps(record.get('lines'))[:600])


if __name__ == '__main__':
    what = sys.argv[1]
    if what == 'lists':
        found = call('openrouter', 'models', 'GET', '/api/v1/models', quiet=True)['body']['data']
        files = [m for m in found if 'file' in (m.get('architecture') or {}).get('input_modalities', [])]
        print('openrouter: %d models, %d read files' % (len(found), len(files)))
        for m in found:
            if m['id'] in sys.argv[2:]:
                print('   ', m['id'], m['architecture'].get('input_modalities'), m['pricing'].get('prompt'))
        found = call('vercel', 'models', 'GET', '/v1/models', quiet=True)['body']['data']
        language = [m for m in found if m.get('type') == 'language']
        tagged = [m for m in language if 'file-input' in (m.get('tags') or [])]
        print('vercel: %d language models, %d tagged file-input' % (len(language), len(tagged)))
        for m in found:
            if m['id'] in sys.argv[2:]:
                print('   ', m['id'], m.get('tags'), (m.get('pricing') or {}).get('input'))
    elif what == 'openrouter':
        ask('openrouter', '/api/v1/chat/completions', sys.argv[2], {} if sys.argv[3:] == ['none'] else {'plugins': NATIVE})
    else:
        ask('vercel', '/v1/chat/completions', sys.argv[2], {})
