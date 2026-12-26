"""WP-317: the count call's figures for full pages and for a picture-only page, checked against one real request each.
usage: p4.py MODEL [EFFORT]"""
import sys

from kit import respond
from p2 import part

model = sys.argv[1]
effort = sys.argv[2] if len(sys.argv) > 2 else None
for name, question in (('dense-2', 'How many pages does this file have? Answer with the number alone.'),
                       ('picture', 'Is there any readable text in this file? Answer yes or no.')):
    data = open('out/%s.pdf' % name, 'rb').read()
    content = [part(data), {'type': 'input_text', 'text': question}]
    respond('pdf-%s-%s-%s' % (name, model, effort), model, [{'role': 'user', 'content': content}], effort=effort,
            tools=(), include=(), most=200)
