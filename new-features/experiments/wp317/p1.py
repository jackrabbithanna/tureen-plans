"""WP-317: a PDF on OpenAI. What a page counts, by the count call (free), for the tests' PDF of two pages and one of
four, with `detail` left out, `low` and `high`; then one streamed request on each of two cheap models.
usage: p1.py count | p1.py ask MODEL [EFFORT]"""
import base64
import json
import sys

from kit import call, pdf_kit, respond, said

QUESTION = 'What colour is the heron, and how many litres does the kettle hold? Answer in one sentence.'
MODELS = ('gpt-4.1-nano', 'gpt-4.1-mini', 'gpt-4o-mini', 'gpt-5-nano', 'gpt-5.4-nano', 'gpt-5.4-mini', 'gpt-5.5',
          'gpt-5.6-luna', 'gpt-6-luna', 'gpt-6.2-sol')


def part(data, detail=None):
    made = {'type': 'input_file', 'filename': 'two-pages.pdf',
            'file_data': 'data:application/pdf;base64,' + base64.b64encode(data).decode('ascii')}
    if detail:
        made['detail'] = detail
    return made


def message(data=None, detail=None):
    content = ([part(data, detail)] if data else []) + [{'type': 'input_text', 'text': QUESTION}]
    return [{'role': 'user', 'content': content}]


def counted(model, items):
    record = call('openai', 'count-scratch', 'POST', '/v1/responses/input_tokens', {'model': model, 'input': items},
                  quiet=True)
    return record['body'].get('input_tokens') if record.get('status') == 200 else said(record)[:150]


if __name__ == '__main__':
    kit = pdf_kit()
    two = kit.TWO_PAGES
    four = kit.pdf(kit.HERON, kit.KETTLE, 'Page three is about a ladder.', 'Page four is about a lamp.')
    if sys.argv[1] == 'count':
        table = {}
        for model in MODELS:
            row = {'text': counted(model, message()), 'two': counted(model, message(two)),
                   'four': counted(model, message(four)), 'two-low': counted(model, message(two, 'low')),
                   'two-high': counted(model, message(two, 'high'))}
            table[model] = row
            print('%-14s %s' % (model, json.dumps(row)))
        json.dump({'measured': '2026-12-25', 'by': 'POST /v1/responses/input_tokens', 'bytes': {'two': len(two), 'four': len(four)},
                   'table': table}, open('out/pdf-count.json', 'w'), indent=1)
    else:
        model = sys.argv[2]
        effort = sys.argv[3] if len(sys.argv) > 3 else None
        record, out, usage, last = respond('pdf-%s-%s' % (model, effort), model, message(two), effort=effort, tools=(),
                                           include=(), most=400)
        for item in out:
            if item.get('type') == 'message':
                print('    TEXT: ' + json.dumps(''.join(p.get('text', '') for p in item.get('content') or [])))
