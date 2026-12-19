"""Google, for WP-253's brief: which chat models read a PDF of two pages, and what each counts it as."""
import base64
import json
import sys
from probe import call
from g1 import I
from a3 import pdf_bytes

DATA = base64.b64encode(pdf_bytes()).decode()
ASK = 'What colour is the heron, and how much does the kettle hold? One line.'


def one(model):
    body = {'model': model, 'store': False, 'input': [{'type': 'user_input', 'content': [
        {'type': 'document', 'data': DATA, 'mime_type': 'application/pdf'}, {'type': 'text', 'text': ASK}]}]}
    r = call('google', 'pdf-%s' % model, 'POST', I, body, quiet=True, timeout=180)
    if r.get('status') != 200:
        print(model, '|', r.get('status'), json.dumps(r['error'].get('body') or r['error']['words'])[:220])
        return
    b = r['body']
    said = ' '.join(c.get('text', '') for s in b.get('steps', []) if s['type'] == 'model_output' for c in s.get('content') or [])
    u = b.get('usage') or {}
    print(model, '|', 200, '| in', u.get('total_input_tokens'), json.dumps(u.get('input_tokens_by_modality')), '|', said[:90].replace('\n', ' '))


if __name__ == '__main__':
    for name in sys.argv[1:]:
        one(name)
