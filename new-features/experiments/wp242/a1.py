"""Anthropic, first round: streams of text, of a thinking summary and of a tool call; the levels by model."""
import json
import sys
from probe import call, events

H = 'claude-haiku-5-5'
WEATHER = {'name': 'get_weather', 'description': 'Get the current weather for a city.',
           'input_schema': {'type': 'object', 'properties': {'city': {'type': 'string'}}, 'required': ['city']}}


def usage(record):
    found = {}
    for event in events(record):
        if event.get('type') == 'message_start':
            found.update(event['message'].get('usage') or {})
        if event.get('type') == 'message_delta':
            found.update(event.get('usage') or {})
            found['stop_reason'] = event['delta'].get('stop_reason')
    return found


def kinds(record):
    out = []
    for event in events(record):
        kind = event.get('type')
        if kind == 'content_block_start':
            kind += ':' + event['content_block']['type']
        if kind == 'content_block_delta':
            kind += ':' + event['delta']['type']
        if not out or out[-1][0] != kind:
            out.append([kind, 1])
        else:
            out[-1][1] += 1
    return ' '.join('%s×%d' % (k, n) if n > 1 else k for k, n in out)


def text():
    r = call('anthropic', 'stream-text', 'POST', '/v1/messages', {
        'model': H, 'max_tokens': 200, 'stream': True,
        'messages': [{'role': 'user', 'content': 'Name three primary colours, one per line.'}]}, stream=True)
    print(kinds(r)); print(usage(r))


def thinking():
    r = call('anthropic', 'stream-thinking', 'POST', '/v1/messages', {
        'model': H, 'max_tokens': 4000, 'stream': True,
        'thinking': {'type': 'adaptive', 'display': 'summarized'}, 'output_config': {'effort': 'high'},
        'messages': [{'role': 'user', 'content': 'A farmer has 17 sheep, sells 5, buys twice what is left, then '
                      'loses a third of the flock. How many sheep? Think it through, then answer in one line.'}]},
        stream=True)
    print(kinds(r)); print(usage(r))


def tool():
    r = call('anthropic', 'stream-tool', 'POST', '/v1/messages', {
        'model': H, 'max_tokens': 2000, 'stream': True, 'tools': [WEATHER],
        'thinking': {'type': 'adaptive', 'display': 'summarized'},
        'messages': [{'role': 'user', 'content': 'What is the weather in Oslo and in Lima? Use the tool.'}]},
        stream=True)
    print(kinds(r)); print(usage(r))


def levels():
    models = [m['id'] for m in json.load(open('out/anthropic-models.json'))['body']['data']]
    settings = {
        'default': {},
        'off': {'thinking': {'type': 'disabled'}},
        'on': {'thinking': {'type': 'adaptive', 'display': 'summarized'}},
        'low': {'thinking': {'type': 'adaptive', 'display': 'summarized'}, 'output_config': {'effort': 'low'}},
        'medium': {'thinking': {'type': 'adaptive', 'display': 'summarized'}, 'output_config': {'effort': 'medium'}},
        'high': {'thinking': {'type': 'adaptive', 'display': 'summarized'}, 'output_config': {'effort': 'high'}},
        'xhigh': {'thinking': {'type': 'adaptive', 'display': 'summarized'}, 'output_config': {'effort': 'xhigh'}},
        'max': {'thinking': {'type': 'adaptive', 'display': 'summarized'}, 'output_config': {'effort': 'max'}},
        'off+low': {'thinking': {'type': 'disabled'}, 'output_config': {'effort': 'low'}},
        'budget': {'thinking': {'type': 'enabled', 'budget_tokens': 1024}},
        'between': {'thinking': {'type': 'between_tools'}},
    }
    table = {}
    for model in models:
        row = {}
        for name, extra in settings.items():
            cap = 1100 if name == 'budget' else 16
            r = call('anthropic', 'level-%s-%s' % (model, name), 'POST', '/v1/messages', {
                'model': model, 'max_tokens': cap, 'messages': [{'role': 'user', 'content': 'Say OK.'}], **extra},
                quiet=True)
            if r.get('status') == 200:
                row[name] = 'ok'
            else:
                row[name] = '%s %s' % (r.get('status'), (r['error']['words'] or '')[:110])
        table[model] = row
        print(model, json.dumps(row))
    json.dump(table, open('out/anthropic-levels-table.json', 'w'), indent=1)


if __name__ == '__main__':
    for step in sys.argv[1:]:
        globals()[step]()
