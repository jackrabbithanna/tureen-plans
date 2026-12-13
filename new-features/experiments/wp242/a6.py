"""Anthropic, for WP-244's brief: `drop_block` with each model and each kind of thinking; where a drop is said in a
stream; which schema words a response format refuses."""
import json
import sys
from probe import call, events

BETA = {'anthropic-beta': 'thinking-binding-controls-2026-08-01'}
BIND = {'block_binding': {'prefix_mismatch_behavior': 'drop_block'}}


def said(r):
    if r.get('status') == 200:
        return 'taken'
    return '%s %s' % (r.get('status'), (r['error']['words'] if isinstance(r['error']['words'], str) else json.dumps(r['error']['words']))[:150])


def binding():
    models = [m['id'] for m in json.load(open('out/anthropic-models.json'))['body']['data']]
    table = {}
    for model in models:
        row = {}
        for name, thinking in (('adaptive', {'type': 'adaptive', **BIND}), ('adaptive+summarized', {'type': 'adaptive', 'display': 'summarized', **BIND}),
                               ('disabled', {'type': 'disabled', **BIND}), ('enabled', {'type': 'enabled', 'budget_tokens': 1024, **BIND}),
                               ('between_tools', {'type': 'between_tools', **BIND})):
            body = {'model': model, 'max_tokens': 1100 if name == 'enabled' else 16, 'thinking': thinking, 'messages': [{'role': 'user', 'content': 'Say OK.'}]}
            if name == 'enabled':
                body['max_tokens'] = 1100
            r = call('anthropic', 'bind-%s-%s' % (model, name), 'POST', '/v1/messages', body, headers=BETA, quiet=True)
            row[name] = said(r)
        r = call('anthropic', 'bind-%s-header-only' % model, 'POST', '/v1/messages', {'model': model, 'max_tokens': 16, 'messages': [{'role': 'user', 'content': 'Say OK.'}]}, headers=BETA, quiet=True)
        row['header alone, no thinking field'] = said(r)
        table[model] = row
        print(model, json.dumps(row))
    json.dump(table, open('out/anthropic-binding-table.json', 'w'), indent=1)


def stream_drop():
    from a2 import WEATHER, result
    u = {'role': 'user', 'content': 'Think step by step about which of Oslo and Bergen is likelier to be colder in December and why, then call the tool for the colder one only.'}
    first = json.load(open('out/anthropic-bound-1.json'))['body']
    history = [u, {'role': 'assistant', 'content': first['content']}, result(first, '4 degrees, snow')]
    body = {'model': 'claude-haiku-5-5', 'max_tokens': 300, 'stream': True, 'system': 'You are terse. Today is Monday.', 'tools': [WEATHER],
            'thinking': {'type': 'adaptive', 'display': 'summarized', **BIND}, 'messages': history}
    r = call('anthropic', 'stream-drop', 'POST', '/v1/messages', body, stream=True, headers=BETA, quiet=True)
    for e in events(r):
        if 'input_transformations' in json.dumps(e):
            print(e.get('type'), json.dumps(e)[:500])
    print([e.get('type') for e in events(r)][:6])


def formats():
    base = {'type': 'object', 'properties': {'name': {'type': 'string'}}, 'required': ['name'], 'additionalProperties': False}
    for name, prop in (('minLength', {'type': 'string', 'minLength': 1}), ('maxLength', {'type': 'string', 'maxLength': 40}), ('pattern', {'type': 'string', 'pattern': '^[a-z]+$'}),
                       ('minimum', {'type': 'integer', 'minimum': 0}), ('maximum', {'type': 'number', 'maximum': 9}), ('enum', {'type': 'string', 'enum': ['a', 'b']}),
                       ('maxItems', {'type': 'array', 'items': {'type': 'string'}, 'maxItems': 3}), ('minItems', {'type': 'array', 'items': {'type': 'string'}, 'minItems': 1}),
                       ('anyOf', {'anyOf': [{'type': 'string'}, {'type': 'null'}]}), ('type-list', {'type': ['string', 'null']}), ('default', {'type': 'string', 'default': 'x'}),
                       ('description', {'type': 'string', 'description': 'A word.'}), ('format', {'type': 'string', 'format': 'date'}), ('const', {'const': 'x'}),
                       ('nested-open-object', {'type': 'object', 'properties': {'a': {'type': 'string'}}}), ('optional', None)):
        schema = json.loads(json.dumps(base))
        if prop is None:
            schema['properties']['extra'] = {'type': 'string'}
        else:
            schema['properties']['extra'] = prop
            schema['required'] = ['name', 'extra']
        body = {'model': 'claude-haiku-5-5', 'max_tokens': 200, 'thinking': {'type': 'disabled'}, 'output_config': {'format': {'type': 'json_schema', 'schema': schema}},
                'messages': [{'role': 'user', 'content': 'A person named ada. Fill every field with something short and valid.'}]}
        r = call('anthropic', 'format-%s' % name, 'POST', '/v1/messages', body, quiet=True)
        text = ''.join(b.get('text', '') for b in r['body']['content']) if r.get('status') == 200 else ''
        print(name, said(r), text[:80].replace('\n', ' '))
    top = {'model': 'claude-haiku-5-5', 'max_tokens': 100, 'thinking': {'type': 'disabled'}, 'output_config': {'format': {'type': 'json_schema', 'schema': {'type': 'array', 'items': {'type': 'string'}}}},
           'messages': [{'role': 'user', 'content': 'Three colours.'}]}
    print('top-level array', said(call('anthropic', 'format-top-array', 'POST', '/v1/messages', top, quiet=True)))


if __name__ == '__main__':
    for step in sys.argv[1:]:
        globals()[step]()
