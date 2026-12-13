"""Anthropic: what else, beside the messages, a thinking block is bound to."""
import json
from a2 import ask, WEATHER, result, H
from probe import call

u = {'role': 'user', 'content': 'Think step by step about which of Oslo and Bergen is likelier to be colder in December and why, then call the tool for the colder one only.'}
SYSTEM = 'You are terse. Today is Sunday.'
first = ask('bound-1', [u], extra={'system': SYSTEM, 'output_config': {'effort': 'max'}}, cap=3000)
assert first['content'][0]['type'] == 'thinking', 'no thinking block'
history = [u, {'role': 'assistant', 'content': first['content']}, result(first, '4 degrees, snow')]
print([b['type'] for b in first['content']])
OTHER = {'name': 'get_time', 'description': 'The time in a city.', 'input_schema': {'type': 'object', 'properties': {'city': {'type': 'string'}}, 'required': ['city']}}
changed = dict(WEATHER, description=WEATHER['description'] + ' Fast.')
for name, extra in (('same', {'system': SYSTEM}),
                    ('system-changed', {'system': 'You are terse. Today is Monday.'}),
                    ('system-gone', {}),
                    ('system-as-blocks', {'system': [{'type': 'text', 'text': SYSTEM}]}),
                    ('system-with-marker', {'system': [{'type': 'text', 'text': SYSTEM, 'cache_control': {'type': 'ephemeral'}}]}),
                    ('tool-added', {'system': SYSTEM, 'tools': [WEATHER, OTHER]}),
                    ('tool-added-before', {'system': SYSTEM, 'tools': [OTHER, WEATHER]}),
                    ('tool-description-changed', {'system': SYSTEM, 'tools': [changed]}),
                    ('tools-gone', {'system': SYSTEM, 'tools': []}),
                    ('effort-changed', {'system': SYSTEM, 'output_config': {'effort': 'low'}}),
                    ('format-added', {'system': SYSTEM, 'output_config': {'effort': 'high', 'format': {'type': 'json_schema', 'schema': {'type': 'object', 'properties': {'a': {'type': 'string'}}, 'required': ['a'], 'additionalProperties': False}}}}),
                    ('search-tool-added', {'system': SYSTEM, 'tools': [WEATHER, {'type': 'web_search_20260318', 'name': 'web_search', 'max_uses': 1}]})):
    ask('bound-2-' + name, history, extra=extra, cap=300 if name != 'cap' else 500)
ask('bound-2-cap-changed', history, extra={'system': SYSTEM}, cap=900)
ask('bound-2-thinking-display', history, extra={'system': SYSTEM, 'thinking': {'type': 'adaptive', 'display': 'omitted'}}, cap=300)
