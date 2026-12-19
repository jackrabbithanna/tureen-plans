"""Both hosts, for WP-254's brief: one search not streamed, then what the next turn takes back of it."""
import copy
import json
import sys
from probe import call
from a2 import H, WEATHER
from g1 import G, I

ASK = 'Search the web once: what is the tallest mountain in Norway? One line, with the source.'
NEXT = 'Without searching again: in which county is it? One line.'


def shape(value, depth=0):
    """A value's shape with long strings cut, to print."""
    if isinstance(value, dict):
        return {k: shape(v, depth + 1) for k, v in value.items()}
    if isinstance(value, list):
        return [shape(v, depth + 1) for v in value[:3]] + (['… %d more' % (len(value) - 3)] if len(value) > 3 else [])
    return value[:60] + '…(%d)' % len(value) if isinstance(value, str) and len(value) > 60 else value


def said_a(r):
    if r.get('status') != 200:
        return '%s %s' % (r.get('status'), json.dumps(r['error']['words'])[:300])
    b = r['body']
    return '200 %s %s usage=%s' % (b['stop_reason'], [x['type'] for x in b['content']], json.dumps({k: v for k, v in b['usage'].items() if k in ('input_tokens', 'output_tokens', 'server_tool_use', 'cache_read_input_tokens', 'cache_creation_input_tokens')}))


def anthropic(version='web_search_20250305'):
    tool = {'type': version, 'name': 'web_search', 'max_uses': 2}
    body = {'model': H, 'max_tokens': 1200, 'tools': [tool, WEATHER], 'messages': [{'role': 'user', 'content': ASK}]}
    r = call('anthropic', 'search-%s-1' % version, 'POST', '/v1/messages', body, quiet=True, timeout=180)
    print('first |', said_a(r))
    if r.get('status') != 200:
        return
    first = r['body']
    for block in first['content']:
        print('   ', json.dumps(shape(block))[:420])
    print('    other keys:', sorted(k for k in first if k not in ('content', 'usage', 'id', 'model', 'role', 'type')), json.dumps(shape({k: first[k] for k in first if k in ('container', 'stop_details', 'context_management')})))
    whole = first['content']
    texts = [{'type': 'text', 'text': b['text']} for b in whole if b['type'] == 'text' and b.get('text')]
    no_cites = [({k: v for k, v in b.items() if k != 'citations'} if b['type'] == 'text' else b) for b in whole]
    for name, content, tools in (('whole', whole, [tool, WEATHER]), ('texts-only', texts, [tool, WEATHER]), ('whole-no-citations', no_cites, [tool, WEATHER]),
                                 ('whole-tool-gone', whole, [WEATHER]), ('texts-only-tool-gone', texts, [WEATHER])):
        body = {'model': H, 'max_tokens': 300, 'tools': tools,
                'messages': [{'role': 'user', 'content': ASK}, {'role': 'assistant', 'content': copy.deepcopy(content)}, {'role': 'user', 'content': NEXT}]}
        r2 = call('anthropic', 'search-%s-2-%s' % (version, name), 'POST', '/v1/messages', body, quiet=True, timeout=180)
        print('next, %s |' % name, said_a(r2))


def said_g(r):
    if r.get('status') != 200:
        return '%s %s' % (r.get('status'), json.dumps(r['error'].get('body') or r['error']['words'])[:300])
    b = r['body']
    return '200 %s %s usage=%s' % (b.get('status'), [s['type'] for s in b.get('steps', [])], json.dumps({k: v for k, v in (b.get('usage') or {}).items() if k in ('total_input_tokens', 'total_output_tokens', 'grounding_tool_count', 'total_tool_use_tokens')}))


def google(model=G):
    tool = {'type': 'google_search'}
    user = {'type': 'user_input', 'content': [{'type': 'text', 'text': ASK}]}
    r = call('google', 'search-plain-1', 'POST', I, {'model': model, 'store': False, 'tools': [tool], 'input': [user]}, quiet=True, timeout=180)
    print('first |', said_g(r))
    if r.get('status') != 200:
        return
    first = r['body']
    for step in first.get('steps', []):
        print('   ', json.dumps(shape(step))[:520])
    steps = first['steps']
    outputs = [s for s in steps if s['type'] == 'model_output']
    no_search = [s for s in steps if s['type'] not in ('google_search_call', 'google_search_result')]
    plain_out = [dict(s, content=[{k: v for k, v in c.items() if k != 'annotations'} for c in s.get('content') or []]) for s in outputs]
    after = {'type': 'user_input', 'content': [{'type': 'text', 'text': NEXT}]}
    for name, kept, tools in (('whole', steps, [tool]), ('no-search-steps', no_search, [tool]), ('outputs-only', outputs, [tool]), ('outputs-no-annotations', plain_out, [tool]),
                              ('whole-tool-gone', steps, None), ('outputs-only-tool-gone', plain_out, None)):
        body = {'model': model, 'store': False, 'input': [user] + copy.deepcopy(kept) + [after]}
        if tools:
            body['tools'] = tools
        r2 = call('google', 'search-plain-2-%s' % name, 'POST', I, body, quiet=True, timeout=180)
        print('next, %s |' % name, said_g(r2))


if __name__ == '__main__':
    globals()[sys.argv[1]](*sys.argv[2:])
