"""WP-317: does OpenAI's count call (`POST /v1/responses/input_tokens`, which generates nothing and costs nothing)
say what a real request says of the search tool: its tokens, and a model or an effort that cannot?
usage: s2.py MODEL [EFFORT]   (the count alone)   |   s2.py --real MODEL [EFFORT]   (the count, then the request)"""
import json
import sys

from kit import SEARCH, call, respond, said, user

OK = [user('Say only the word OK.')]


def count(model, effort=None, tools=(SEARCH,)):
    body = {'model': model, 'input': OK}
    if tools:
        body['tools'] = list(tools)
    if effort is not None:
        body['reasoning'] = {'effort': effort}
    name = 'count-%s-%s%s' % (model, effort, '' if tools else '-plain')
    record = call('openai', name, 'POST', '/v1/responses/input_tokens', body, quiet=True)
    print('%s | %s | %s' % (name, said(record), json.dumps(record.get('body'))[:200]))
    return record


if __name__ == '__main__':
    args = sys.argv[1:]
    real = '--real' in args
    args = [a for a in args if a != '--real']
    model, effort = args[0], (args[1] if len(args) > 1 else None)
    count(model, effort)
    if real:
        respond('accept-%s-%s' % (model, effort), model, OK, effort=effort, include=(), most=64)
