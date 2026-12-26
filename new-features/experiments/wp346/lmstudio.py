"""WP-346, LM Studio on the test server (another machine, no key): what a load does where the model is loaded already,
whether a chat request loads a second instance, how long a load takes, and the words of its refusals. Everything this
script loaded is unloaded at its end, and nothing that was loaded before it began is touched.

usage: python3 lmstudio.py [MODEL]"""
import json
import os
import sys
import time
import urllib.error
import urllib.request

SERVER = os.environ.get('TUREEN_LMSTUDIO', 'http://10.0.0.136:1234')
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')
MODEL = sys.argv[1] if len(sys.argv) > 1 else 'google/gemma-4-e2b'


def call(name, method, path, body=None, timeout=240):
    began = time.monotonic()
    request = urllib.request.Request(SERVER + path, method=method, data=None if body is None else json.dumps(body).encode(),
                                     headers={'Content-Type': 'application/json'})
    record = {'service': 'lmstudio', 'name': name, 'method': method, 'path': path, 'request': body}
    try:
        with urllib.request.urlopen(request, timeout=timeout) as reply:
            record['status'], text = reply.status, reply.read(4_000_000).decode('utf-8', 'replace')
    except urllib.error.HTTPError as error:
        record['status'], text = error.code, error.read(1_000_000).decode('utf-8', 'replace')
    except Exception as error:  # a timeout, a refused connection
        record['status'], text = None, '%s: %s' % (type(error).__name__, error)
    record['seconds'] = round(time.monotonic() - began, 2)
    try:
        record['body'] = json.loads(text)
    except ValueError:
        record['text'] = text[:4000]
    with open(os.path.join(OUT, 'lmstudio-%s.json' % name), 'w') as handle:
        handle.write(json.dumps(record, indent=1, ensure_ascii=False) + '\n')
    return record


def said(record, most=420):
    return '%s in %s s: %s' % (record['status'], record['seconds'], (json.dumps(record.get('body')) if 'body' in record
                                                                      else record.get('text', ''))[:most])


def loaded(name='list'):
    """{instance id: (model key, config)} of everything loaded."""
    record = call(name, 'GET', '/api/v1/models', timeout=20)
    return {each.get('id'): (model.get('key'), each.get('config'))
            for model in (record.get('body') or {}).get('models') or [] for each in model.get('loaded_instances') or []}


def chat(name, model, most=12, **extra):
    record = call(name, 'POST', '/v1/chat/completions', {'model': model, 'messages': [{'role': 'user', 'content': 'Say OK.'}],
                                                         'max_tokens': most, **extra})
    body = record.get('body') or {}
    return record, '%s in %s s; model %s; usage %s%s' % (
        record['status'], record['seconds'], body.get('model'), json.dumps(body.get('usage')),
        '' if record['status'] == 200 else '; ' + json.dumps(body or record.get('text'))[:300])


def main():
    before = loaded('list-before')
    print('loaded before: %s' % json.dumps(before))
    ours = lambda: {key: value for key, value in loaded().items() if key not in before}  # noqa: E731
    try:
        for name, body in (('load-1', {'model': MODEL, 'context_length': 4096, 'echo_load_config': True}),
                           ('load-2-same', {'model': MODEL, 'context_length': 4096, 'echo_load_config': True}),
                           ('load-3-other-context', {'model': MODEL, 'context_length': 8192, 'echo_load_config': True}),
                           ('load-4-no-context', {'model': MODEL, 'echo_load_config': True})):
            print('%-22s -> %s' % (name, said(call(name, 'POST', '/api/v1/models/load', body))))
            print('   loaded now: %s' % json.dumps({key: (value[1] or {}).get('context_length') for key, value in loaded().items()}))
        now = loaded()
        print('--- a chat request while instances are loaded')
        print('chat by the model key  -> %s' % chat('chat-key', MODEL)[1])
        print('   loaded now: %s' % json.dumps(sorted(loaded())))
        for index, instance in enumerate(sorted(key for key in now if key not in before)):
            print('chat by instance %-10s -> %s' % (instance, chat('chat-instance-%d' % index, instance)[1]))
        print('   loaded now: %s' % json.dumps(sorted(loaded())))
        print('--- refusals')
        print('unload what is not loaded -> %s' % said(call('unload-none', 'POST', '/api/v1/models/unload', {'instance_id': 'no-such-instance'})))
        print('load what is not there    -> %s' % said(call('load-none', 'POST', '/api/v1/models/load', {'model': 'bogus/no-such-model'})))
        print('load a context too large  -> %s' % said(call('load-too-large', 'POST', '/api/v1/models/load',
                                                            {'model': MODEL, 'context_length': 100_000_000})))
        print('   loaded now: %s' % json.dumps(sorted(loaded())))
        print('--- with nothing of ours loaded: does a chat request load, and with what')
        for instance in ours():
            print('unload %-18s -> %s' % (instance, said(call('unload-' + instance.replace('/', '-').replace(':', '-'), 'POST',
                                                              '/api/v1/models/unload', {'instance_id': instance}))))
        if MODEL not in {value[0] for value in loaded().values()}:
            print('chat, not loaded       -> %s' % chat('chat-jit', MODEL)[1])
            print('   loaded now: %s' % json.dumps({key: value[1] for key, value in loaded().items()}))
            print('chat again             -> %s' % chat('chat-jit-again', MODEL)[1])
            record = call('native-chat-context', 'POST', '/api/v1/chat', {'model': MODEL, 'input': 'Say OK.', 'context_length': 2048,
                                                                           'max_output_tokens': 12})
            print('native chat, context 2048 -> %s' % said(record, 500))
            print('   loaded now: %s' % json.dumps({key: (value[1] or {}).get('context_length') for key, value in loaded().items()}))
    finally:
        for instance in ours():
            print('at the end, unload %-14s -> %s' % (instance, said(call('unload-end', 'POST', '/api/v1/models/unload',
                                                                          {'instance_id': instance}))))
        print('loaded after: %s' % json.dumps(sorted(loaded('list-after'))))


if __name__ == '__main__':
    main()
