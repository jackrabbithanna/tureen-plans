"""Google: a function call that Tureen has no thought for (made on another host, or kept past a summary)."""
import json
import sys
from g1 import ask, user, WEATHER

FC = {'type': 'function_call', 'id': 'call_1', 'name': 'get_weather', 'arguments': {'city': 'Oslo'}}
FR = {'type': 'function_result', 'name': 'get_weather', 'call_id': 'call_1', 'result': [{'type': 'text', 'text': '4 degrees, snow'}]}
U = user('Weather in Oslo? Use the tool.')
rest = {'tools': [WEATHER]}


def foreign():
    for word in ('context_engineering_is_the_way_to_go', 'skip_thought_signature_validator'):
        ask('foreign-dummy-thought-' + word[:7], {'input': [U, {'type': 'thought', 'signature': word}, FC, FR], **rest})
        ask('foreign-dummy-on-call-' + word[:7], {'input': [U, dict(FC, signature=word), FR], **rest})
    s = json.load(open('out/google-h-state.json'))
    real = [x for x in s['s1'] if x['type'] == 'thought'][0]
    ask('foreign-borrowed-thought', {'input': [U, real, FC, FR], **rest})
    # The call as an earlier turn: a user's message after its result.
    ask('foreign-earlier-turn', {'input': [U, FC, FR, user('Thanks. Is that cold for Oslo in winter?')], **rest})
    ask('foreign-earlier-turn-model-first', {'input': [U, FC, FR, {'type': 'model_output', 'content': [{'type': 'text', 'text': 'It is 4 degrees with snow.'}]},
                                                       user('Is that cold for Oslo in winter?')], **rest})
    # The call and its result as text, the way out that always holds.
    ask('foreign-as-text', {'input': [U, {'type': 'model_output', 'content': [{'type': 'text', 'text': '[Called get_weather with {"city": "Oslo"}]'}]},
                                      user('[Result of get_weather: 4 degrees, snow]')], **rest})
    # Thinking at its least for the request: does a call still want its signature?
    ask('foreign-minimal', {'input': [U, FC, FR], 'generation_config': {'thinking_level': 'minimal'}, **rest})
    # No tools declared in the request at all.
    ask('foreign-no-tools', {'input': [U, FC, FR]})
    for model in ('gemini-2.5-flash-lite', 'gemini-4-carbon'):
        ask('foreign-' + model, {'model': model, 'input': [U, FC, FR], **rest})


if __name__ == '__main__':
    for step in sys.argv[1:]:
        globals()[step]()
