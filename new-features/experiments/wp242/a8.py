"""Anthropic, for WP-244's review: a history made on another host: call ids of other shapes, ids repeated across
turns, an assistant text of spaces alone, a call's name the tools do not list."""
import json
import sys
from probe import call
from a2 import WEATHER

H = 'claude-haiku-5-5'


def said(r):
    if r.get('status') == 200:
        return 'taken'
    words = r['error']['words']
    return '%s %s' % (r.get('status'), (words if isinstance(words, str) else json.dumps(words))[:300])


def turn(call_id, city, name='get_weather', text=None):
    blocks = ([{'type': 'text', 'text': text}] if text is not None else []) + [{'type': 'tool_use', 'id': call_id, 'name': name, 'input': {'city': city}}]
    return [{'role': 'assistant', 'content': blocks},
            {'role': 'user', 'content': [{'type': 'tool_result', 'tool_use_id': call_id, 'content': '4 degrees'}]}]


def ask(name, messages, tools=(WEATHER,)):
    body = {'model': H, 'max_tokens': 40, 'thinking': {'type': 'disabled'}, 'messages': messages}
    if tools:
        body['tools'] = list(tools)
    r = call('anthropic', 'foreign-%s' % name, 'POST', '/v1/messages', body, quiet=True)
    print(name, '|', said(r))


def main():
    u = {'role': 'user', 'content': 'Weather in Oslo, then Lima.'}
    end = {'role': 'user', 'content': 'Thanks. Say OK.'}
    for name, call_id in (('openai-id', 'call_abc123DEF456'), ('dots-colon', 'functions.get_weather:0'), ('uuid', '3f2b6c1e-8a57-4f0e-9a1c-5d2e7b9a0c11'),
                          ('spaces', 'call 1'), ('slash-plus', 'a/b+c='), ('long-200', 'x' * 200), ('one-char', '1'), ('unicode', 'appel-é')):
        ask('id-' + name, [u] + turn(call_id, 'Oslo') + [end])
    ask('id-repeated-across-turns', [u] + turn('call_1', 'Oslo') + turn('call_1', 'Lima') + [end])
    two = [{'role': 'assistant', 'content': [{'type': 'tool_use', 'id': 'c1', 'name': 'get_weather', 'input': {'city': 'Oslo'}}, {'type': 'tool_use', 'id': 'c1', 'name': 'get_weather', 'input': {'city': 'Lima'}}]},
           {'role': 'user', 'content': [{'type': 'tool_result', 'tool_use_id': 'c1', 'content': '4'}, {'type': 'tool_result', 'tool_use_id': 'c1', 'content': '20'}]}]
    ask('id-repeated-in-one-reply', [u] + two + [end])
    ask('text-spaces-alone-with-call', [u] + turn('c1', 'Oslo', text='  \n ') + [end])
    ask('text-empty-with-call', [u] + turn('c1', 'Oslo', text='') + [end])
    ask('assistant-text-spaces-alone', [u, {'role': 'assistant', 'content': [{'type': 'text', 'text': '   '}]}, end])
    ask('assistant-string-spaces-alone', [u, {'role': 'assistant', 'content': '   '}, end])
    ask('user-text-spaces-alone', [u, {'role': 'assistant', 'content': 'OK.'}, {'role': 'user', 'content': '  '}])
    ask('user-empty-string', [u, {'role': 'assistant', 'content': 'OK.'}, {'role': 'user', 'content': ''}])
    ask('result-empty-string', [u, {'role': 'assistant', 'content': [{'type': 'tool_use', 'id': 'c1', 'name': 'get_weather', 'input': {'city': 'Oslo'}}]},
                                {'role': 'user', 'content': [{'type': 'tool_result', 'tool_use_id': 'c1', 'content': ''}]}, end])
    ask('name-not-in-tools', [u] + turn('c1', 'Oslo', name='ask_weather_service') + [end])
    ask('name-with-dot', [u] + turn('c1', 'Oslo', name='mcp.server/tool') + [end])
    ask('calls-in-history-no-tools-sent', [u] + turn('c1', 'Oslo') + [end], tools=())
    ask('last-message-assistant', [u, {'role': 'assistant', 'content': 'It is'}])
    ask('ends-with-open-result', [u] + turn('c1', 'Oslo'))


if __name__ == '__main__':
    main()
