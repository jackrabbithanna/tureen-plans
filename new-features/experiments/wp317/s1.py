"""WP-317, the first requests: what the search tool costs a request that makes no search, on the cheapest model.
usage: s1.py"""
from kit import respond, user

OK = [user('Say only the word OK.')]
respond('plain-gpt-5.4-nano', 'gpt-5.4-nano', OK, effort='low', tools=(), include=(), most=64)
respond('tool-present-gpt-5.4-nano', 'gpt-5.4-nano', OK, effort='low', most=64)
