"""WP-317: what the kept replies say was used, by service and model, and what it comes to at the list prices of
2026-12-25 (OpenRouter's public list for OpenAI's models; a search 1 cent). The gateways' replies name their own cost."""
import glob
import json
from collections import defaultdict

PRICE = {'gpt-5.4-nano': (0.20, 1.25), 'gpt-4.1-mini': (0.40, 1.60), 'gpt-6-luna': (0.10, 0.50), 'gpt-5-nano': (0.05, 0.40)}
rows, total = defaultdict(lambda: defaultdict(float)), 0.0
for path in sorted(glob.glob('out/*.json')):
    d = json.load(open(path))
    if not isinstance(d, dict) or 'lines' not in d:
        continue
    model = d['request']['body'].get('model')
    key = (d['service'], model)
    for line in d['lines']:
        if not line.startswith('data:'):
            continue
        try:
            e = json.loads(line[5:])
        except ValueError:
            continue
        if e.get('type') in ('response.completed', 'response.incomplete'):
            u = e['response']['usage']
            rows[key]['replies'] += 1
            rows[key]['in'] += u['input_tokens']
            rows[key]['cached'] += u['input_tokens_details'].get('cached_tokens', 0)
            rows[key]['out'] += u['output_tokens']
            rows[key]['searches'] += ((e['response'].get('tool_usage') or {}).get('web_search') or {}).get('num_requests', 0)
        elif isinstance(e.get('usage'), dict) and 'cost' in e['usage']:
            rows[key]['replies'] += 1
            rows[key]['cost'] += e['usage']['cost'] or 0
for (service, model), t in sorted(rows.items()):
    if service == 'openai':
        i, o = PRICE[model]
        cost = ((t['in'] - t['cached']) * i + t['cached'] * i * 0.1 + t['out'] * o) / 1e6 + t['searches'] * 0.01
        print('%s %s: %d replies, in %d (cached %d), out %d, searches %d: $%.4f' % (
            service, model, t['replies'], t['in'], t['cached'], t['out'], t['searches'], cost))
    else:
        cost = t['cost']
        print('%s %s: %d replies, the gateway\'s own figure $%.5f' % (service, model, t['replies'], cost))
    total += cost
    rows[(service, 'ALL')]['sum'] += cost
for (service, model), t in sorted(rows.items()):
    if model == 'ALL':
        print('%s in all: $%.4f' % (service, t['sum']))
