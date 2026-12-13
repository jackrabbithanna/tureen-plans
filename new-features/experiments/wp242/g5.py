"""Google, last round: the shapes of a result, an image in a result, the count call with tools, a parallel pair of calls."""
import base64
import copy
import json
import sys
from probe import call
from g1 import ask, user, G, I, WEATHER
from g3 import TOOLS
from a2 import png


def results():
    u = user('Weather in Oslo and in Bergen? Use the tool for each, in one go.')
    first = ask('r-1', {'input': [u], 'tools': [WEATHER]})
    calls = [s for s in first['steps'] if s['type'] == 'function_call']
    print('  calls in one reply:', len(calls), [s['type'] for s in first['steps']], [bool(s.get('signature')) for s in first['steps']])

    def back(make):
        return {'input': [u, *first['steps'], *[make(c) for c in calls]], 'tools': [WEATHER]}
    ask('r-2-list-of-text', back(lambda c: {'type': 'function_result', 'name': c['name'], 'call_id': c['id'], 'result': [{'type': 'text', 'text': '4 degrees'}]}))
    ask('r-2-string', back(lambda c: {'type': 'function_result', 'name': c['name'], 'call_id': c['id'], 'result': '4 degrees'}))
    ask('r-2-no-name', back(lambda c: {'type': 'function_result', 'call_id': c['id'], 'result': '4 degrees'}))
    ask('r-2-is-error', back(lambda c: {'type': 'function_result', 'name': c['name'], 'call_id': c['id'], 'is_error': True, 'result': 'The service is down.'}))
    ask('r-2-object', back(lambda c: {'type': 'function_result', 'name': c['name'], 'call_id': c['id'], 'result': {'degrees': 4}}))
    image = base64.b64encode(png()).decode()
    ask('r-2-image', back(lambda c: {'type': 'function_result', 'name': c['name'], 'call_id': c['id'],
                                     'result': [{'type': 'text', 'text': 'A picture of the sky there.'}, {'type': 'image', 'data': image, 'mime_type': 'image/png'}]}))
    if len(calls) > 1:
        ask('r-2-one-result-of-two', {'input': [u, *first['steps'], {'type': 'function_result', 'name': calls[0]['name'], 'call_id': calls[0]['id'], 'result': '4 degrees'}], 'tools': [WEATHER]})
        ask('r-2-results-in-other-order', {'input': [u, *first['steps'], *[{'type': 'function_result', 'name': c['name'], 'call_id': c['id'], 'result': '4 degrees'} for c in reversed(calls)]], 'tools': [WEATHER]})
    ask('r-2-system-input', {'input': [u, *first['steps'], *[{'type': 'function_result', 'name': c['name'], 'call_id': c['id'], 'result': '4 degrees'} for c in calls],
                                       {'type': 'system_input', 'content': [{'type': 'text', 'text': 'Answer in French.'}]}], 'tools': [WEATHER]})


def drop(schema, words):
    if isinstance(schema, dict):
        return {k: drop(v, words) for k, v in schema.items() if k not in words}
    if isinstance(schema, list):
        return [drop(v, words) for v in schema]
    return schema


def count():
    system = 'You are an agent that works with files. Be brief.'
    text = 'List /tmp/example with ls.'
    refused = set()
    for attempt in range(8):
        tools = [{'name': t['name'], 'description': t['description'], 'parameters': drop(t['parameters'], refused)} for t in TOOLS]
        body = {'generateContentRequest': {'model': 'models/' + G, 'systemInstruction': {'parts': [{'text': system}]},
                                           'tools': [{'functionDeclarations': tools}], 'contents': [{'role': 'user', 'parts': [{'text': text}]}]}}
        r = call('google', 'count-tools-%d' % attempt, 'POST', '/v1beta/models/%s:countTokens' % G, body, quiet=True)
        if r.get('status') == 200:
            print('  count with tools:', r['body'], 'after leaving out', sorted(refused))
            break
        message = r['error']['body']['error']['message']
        import re
        names = set(re.findall(r'Unknown name "(\w+)"', message))
        print('  refused:', sorted(names) or message[:300])
        if not names:
            break
        refused |= names
    body = {'generateContentRequest': {'model': 'models/' + G, 'systemInstruction': {'parts': [{'text': system}]},
            'tools': [{'functionDeclarations': [{'name': t['name'], 'description': t['description'], 'parametersJsonSchema': t['parameters']} for t in TOOLS]}],
            'contents': [{'role': 'user', 'parts': [{'text': text}]}]}}
    r = call('google', 'count-tools-json-schema', 'POST', '/v1beta/models/%s:countTokens' % G, body, quiet=True)
    print('  count with parametersJsonSchema:', r.get('body') or r['error']['body']['error']['message'][:300])


if __name__ == '__main__':
    for step in sys.argv[1:]:
        globals()[step]()
