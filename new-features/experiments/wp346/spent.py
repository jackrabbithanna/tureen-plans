"""WP-346: what the kept replies say was used, by service and model, and what it comes to at the list prices of
2026-12-26 (OpenRouter's public list, kept in out/openrouter-models.json; fast on Anthropic and the priority tier on
OpenAI counted at twice the list price as an upper figure). The gateways' replies name their own cost. A record that
was asked again under the same name holds only the last reply, so each sum is a little under what was spent."""
import glob
import json
from collections import defaultdict

LIST = {row['id']: row['pricing'] for row in json.load(open('out/openrouter-models.json'))['body']['data']}


def price(service, model):
    name = model.replace('claude-opus-5-5', 'claude-opus-5.5').replace('claude-haiku-5-5', 'claude-haiku-5.5')
    found = LIST.get(('openai/' if service == 'openai' else 'anthropic/') + name) or {}
    return {key: float(found.get(key) or 0) for key in ('prompt', 'completion', 'input_cache_read', 'input_cache_write',
                                                        'input_cache_write_1h')}, bool(found)


def events(record):
    for line in record.get('lines') or ():
        if line.startswith('data:'):
            try:
                yield json.loads(line[5:])
            except ValueError:
                pass


rows, unknown = defaultdict(lambda: defaultdict(float)), set()
for path in sorted(glob.glob('out/*.json')):
    record = json.load(open(path))
    service = record.get('service')
    request = record.get('request') if isinstance(record.get('request'), dict) else {}
    asked = request.get('body') if isinstance(request.get('body'), dict) else request
    model = (asked or {}).get('model') if isinstance(asked, dict) else None
    if record.get('status') != 200 or not model or service == 'lmstudio':
        continue
    row = rows[(service, model)]
    body = record.get('body') if isinstance(record.get('body'), dict) else {}
    if service in ('openrouter', 'vercel'):
        usage = body.get('usage') or {}
        for event in events(record):
            usage = event.get('usage') or usage
        row['replies'] += 1
        row['cost'] += usage.get('cost') or 0
        continue
    cost, known = price(service, model)
    if not known:
        unknown.add(model)
    if service == 'openai':
        usage = body.get('usage')
        for event in events(record):
            if event.get('type') in ('response.completed', 'response.incomplete'):
                usage, body = event['response'].get('usage'), event['response']
        if not isinstance(usage, dict) or 'input_tokens' not in usage:
            continue  # a count call, which is free, or an image
        cached = (usage.get('input_tokens_details') or {}).get('cached_tokens', 0)
        twice = 2 if body.get('service_tier') in ('priority', 'fast') else 1
        row['replies'] += 1
        row['in'] += usage['input_tokens']
        row['out'] += usage.get('output_tokens', 0)
        row['sum'] += twice * ((usage['input_tokens'] - cached) * cost['prompt'] + cached * cost['input_cache_read']
                               + usage.get('output_tokens', 0) * cost['completion'])
    elif service == 'anthropic':
        usage = dict(body.get('usage') or {})
        for event in events(record):
            if event.get('type') == 'message_start':
                usage.update(event['message'].get('usage') or {})
            elif event.get('type') == 'message_delta':
                usage.update(event.get('usage') or {})
        if 'input_tokens' not in usage:
            continue
        made = usage.get('cache_creation') or {}
        hour = made.get('ephemeral_1h_input_tokens', 0)
        five = usage.get('cache_creation_input_tokens', 0) - hour
        twice = 2 if usage.get('speed') == 'fast' else 1
        row['replies'] += 1
        row['in'] += usage['input_tokens'] + usage.get('cache_read_input_tokens', 0) + five + hour
        row['out'] += usage.get('output_tokens', 0)
        row['sum'] += twice * (usage['input_tokens'] * cost['prompt'] + usage.get('output_tokens', 0) * cost['completion']
                               + usage.get('cache_read_input_tokens', 0) * cost['input_cache_read']
                               + five * cost['input_cache_write'] + hour * cost['input_cache_write_1h'])
totals = defaultdict(float)
for (service, model), row in sorted(rows.items()):
    if service in ('openrouter', 'vercel'):
        print('%-10s %-40s %3d replies, the gateway\'s own figure $%.5f' % (service, model, row['replies'], row['cost']))
        totals[service] += row['cost']
    else:
        print('%-10s %-40s %3d replies, in %7d, out %6d: $%.4f' % (service, model, row['replies'], row['in'], row['out'], row['sum']))
        totals[service] += row['sum']
for service, total in sorted(totals.items()):
    print('%s in all: $%.4f' % (service, total))
if unknown:
    print('no list price found, counted as nothing: %s' % sorted(unknown))
