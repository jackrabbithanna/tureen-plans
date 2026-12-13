"""What the kept replies say was used, by model, at each company's list price on 2026-12-13."""
import glob
import json
from collections import defaultdict

A = {'claude-haiku-5-5': (0.10, 0.50), 'claude-fable-5-2': (8, 40), 'claude-fable-5-1': (10, 50), 'claude-fable-5': (10, 50),
     'claude-opus-5-5': (4, 20), 'claude-opus-5': (5, 25), 'claude-opus-4-8': (5, 25), 'claude-opus-4-7': (5, 25),
     'claude-opus-4-6': (5, 25), 'claude-sonnet-5-5': (2, 10), 'claude-sonnet-5': (2, 10), 'claude-sonnet-4-6': (3, 15),
     'claude-haiku-4-5-20251001': (1, 5)}
tot, count = defaultdict(lambda: defaultdict(int)), defaultdict(int)
for path in sorted(glob.glob('out/*.json')):
    d = json.load(open(path))
    if not isinstance(d, dict) or 'request' not in d:
        continue
    body = d['request'].get('body')
    model = body.get('model') if isinstance(body, dict) else None
    model = model or d['request']['path'].split('/models/')[-1].split(':')[0]
    u = None
    if isinstance(d.get('body'), dict):
        u = d['body'].get('usage') or d['body'].get('usageMetadata')
    elif 'lines' in d:
        u = {}
        for line in d['lines']:
            if line.startswith('data:'):
                try:
                    e = json.loads(line[5:])
                except ValueError:
                    continue
                if e.get('type') == 'message_start':
                    u.update(e['message']['usage'])
                if e.get('type') == 'message_delta':
                    u.update(e.get('usage') or {})
                if e.get('event_type') == 'interaction.completed':
                    u.update(e['interaction'].get('usage') or {})
    if u:
        key = (d['service'], model)
        count[key] += 1
        for k, v in u.items():
            if isinstance(v, (int, float)):
                tot[key][k] += v
        searches = (u.get('server_tool_use') or {}).get('web_search_requests') or sum(g.get('count', 0) for g in u.get('grounding_tool_count') or [])
        tot[key]['searches'] += searches
total = 0
for (service, model), t in sorted(tot.items()):
    line = '%s %s: %d replies' % (service, model, count[(service, model)])
    if service == 'anthropic':
        i, o = A[model]
        c = (t['input_tokens'] * i + t['cache_creation_input_tokens'] * i * 1.25 + t['cache_read_input_tokens'] * i * 0.1 + t['output_tokens'] * o) / 1e6 + t['searches'] * 0.01
        total += c
        line += ', in %d, written %d, read %d, out %d, searches %d: $%.4f' % (t['input_tokens'], t['cache_creation_input_tokens'], t['cache_read_input_tokens'], t['output_tokens'], t['searches'], c)
    else:
        line += ', in %d, out %d, thought %d, searches %d, embed in %d' % (t['total_input_tokens'], t['total_output_tokens'], t['total_thought_tokens'], t['searches'], t['promptTokenCount'])
    print(line)
print('anthropic, by list price: $%.4f' % total)
