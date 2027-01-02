"""The independent checks (`check.sh`, and ../finishing.md for what each is to catch). They stand on the tree's own recorder: its `reach.py`
follows the source as files move, and `play.Scene` starts a daemon over a data folder with a window, a command and an agent to ask it.

A check says each point by itself, as `ok` or `FAULT`, and goes on, so that one reading shows all that is wrong."""
import http.client
import json
import socket
import sys
import traceback
from pathlib import Path

TREE = Path('/tmp/tree')
sys.path[:0] = [str(TREE / 'tests' / 'recorded'), str(TREE / 'tests'), str(TREE)]

import answers  # noqa: E402
import keeping  # noqa: E402
import play  # noqa: E402
import reach  # noqa: E402

CHECKS, FAULTS = {}, []


def check(played):
    CHECKS[played.__name__.replace('_', '-')] = played
    return played


def point(what, right, found=None):
    """One thing that is to hold; `found` is said where it does not."""
    print(f'  {"ok   " if right else "FAULT"} {what}' + ('' if right else f': {json.dumps(found, default=str)[:700]}'))
    if not right:
        FAULTS.append(what)
    return right


def ask(client, method, params):
    """The answer over the socket by the call's name on the wire, or the refusal: its code, words and data."""
    try:
        return {'answer': client.client.connection.call(method, params, 60)}
    except reach.refusals() as error:
        return {'refused': {'code': getattr(error, 'code', None), 'message': str(error), 'data': getattr(error, 'data', None)}}


def by_client(client, method, params):
    """The same by the client's own function for it, as a window or a command would ask."""
    try:
        return {'answer': reach.calling(client.client, method)(params)}
    except reach.refusals() as error:
        return {'refused': {'code': getattr(error, 'code', None), 'message': str(error), 'data': getattr(error, 'data', None)}}
    except (AttributeError, KeyError) as error:
        return {'the client has no function for it': repr(error)}


def told(clients, does):
    """What `does` gives, and what each client was told of it: the notices' names with their members."""
    for client in clients:
        client.quietly('jobs/list', {})
    before = [len(client.notices) for client in clients]
    made, heard = does(), []
    for client, already in zip(clients, before):
        client.quietly('jobs/list', {})  # what came before its answer is here
        heard.append([(notice['method'], sorted(notice['params'])) for notice in client.notices[already:]])
    return made, heard


def of_an_agent(s, method, params):
    """What the command that an agent started is answered."""
    found = answers.by_an_agent(s, [(method, params, None)]).calls
    return next(({key: each[key] for key in ('answer', 'refused') if key in each} for each in found if each['method'] == method), {})


def marked(found):
    return (found.get('refused') or {}).get('data', {}).get('reason') == 'marked'


def invalid(found):
    return (found.get('refused') or {}).get('code') == -32602


@check
def call(s):
    """`recipes/duplicate`."""
    window, terminal, other = s.window, s.attach(reach.COMMAND), s.attach(reach.WINDOW)
    source = s.names['describe']
    kept = window.quietly('recipes/get', {'id': source})
    recipes = lambda: {each['id']: each for each in window.quietly('recipes/list', {})['recipes']}  # noqa: E731
    put, heard_put = told((window, terminal, other), lambda: ask(window, 'recipes/put', {'document': {**kept['document'], 'name': 'Put'}}))
    made, heard = told((window, terminal, other), lambda: ask(window, 'recipes/duplicate', {'id': source}))
    answer, like = made.get('answer') or {}, put['answer']
    if not point('a window may make the call, by its name on the wire', 'answer' in made, made):
        return
    point('it answers as recipes/put does, with no member more or less', set(answer) == set(like) and set(answer.get('recipe') or ()) == set(like['recipe'])
          and answer.get('created') is True, answer)
    first = answer.get('recipe') or {}
    point('the copy is called "NAME (copy)"', first.get('name') == f'{kept["name"]} (copy)', first)
    found = window.quietly('recipes/get', {'id': first.get('id') or 'none'}) or {}
    point('it is a recipe of its own, the same but for its name', first.get('id') not in (None, source) and found.get('document') == {**kept['document'], 'name': first.get('name')}, found)
    point('the recipe copied is as it was', window.quietly('recipes/get', {'id': source}) == kept)
    point('both windows and the command are told as of any other', heard == heard_put and heard[0] and heard[2], [heard, heard_put])
    second = by_client(window, 'recipes/duplicate', {'id': source})
    point("the client's function makes the call", 'answer' in second, second)
    point('the next is "NAME (copy 2)"', (second.get('answer') or {}).get('recipe', {}).get('name') == f'{kept["name"]} (copy 2)', second)
    ask(window, 'recipes/put', {'document': {**kept['document'], 'name': f'{kept["name"]} (COPY 3)'.upper()}})
    third = by_client(terminal, 'recipes/duplicate', {'id': source})
    point("a person's command may make it", 'answer' in third, third)
    point('a name that is taken in other letters is taken', (third.get('answer') or {}).get('recipe', {}).get('name') == f'{kept["name"]} (copy 4)', third)
    named = ask(window, 'recipes/duplicate', {'id': source, 'name': 'Another'})
    point('a name that is given is the name', (named.get('answer') or {}).get('recipe', {}).get('name') == 'Another', named)
    there = len(recipes())
    for name in ('Another', 'ANOTHER'):
        refused, alike = ask(window, 'recipes/duplicate', {'id': source, 'name': name}), ask(window, 'recipes/put', {'document': {**kept['document'], 'name': name}})
        point(f'{name}, given and taken, is refused as recipes/put refuses it', 'refused' in refused and refused == alike, [refused, alike])
    gone, alike = ask(window, 'recipes/duplicate', {'id': 'none'}), ask(window, 'recipes/put', {'id': 'none', 'document': {**kept['document'], 'name': 'Of none'}})
    point('an id there is none of is refused as recipes/put refuses it', 'refused' in gone and gone == alike, [gone, alike])
    point('it is refused with a name given too', ask(window, 'recipes/duplicate', {'id': 'none', 'name': 'Of none'}) == alike)
    for params in ({}, {'id': source, 'more': 1}, {'id': source, 'name': 7}):
        found = ask(window, 'recipes/duplicate', params)
        point(f'{sorted(params)} with {params.get("name", "no name")} is no call', invalid(found), found)
    by_agent = of_an_agent(s, 'recipes/duplicate', {'id': source})
    point('a command that an agent started may not, for that reason', marked(by_agent), by_agent)
    point('nothing is stored of what was refused', len(recipes()) == there, sorted(each['name'] for each in recipes().values()))


@check
def sister_call(s):
    """`drafts/deleteAll`."""
    window, terminal, other = s.window, s.attach(reach.COMMAND), s.attach(reach.WINDOW)
    files = lambda: sorted(name for name, of in s.files().items() if name.startswith('data/artifacts') and 'folder' not in of)  # noqa: E731
    # By their rows: the list leaves out a draft of a session's.
    drafts = lambda: {row['id']: row['mode'] for row in s.stored()['drafts'].values()}  # noqa: E731

    def draft(mode, *pictures, **fields):
        number = s.message_id()
        held = list(pictures) or [window.quietly('artifacts/write', {'mediaType': 'image/png', 'data': play.encoded(play.picture() + bytes([len(drafts())])), 'draftId': number})['artifactId']]
        window.quietly('drafts/save', {'draft': {'id': number, 'mode': mode, 'revision': 0, 'text': f'A draft of {mode}', 'attachments': held, **fields}})
        return number, held
    packed = s.names['draft']
    own = window.quietly('drafts/get', {'id': packed})['attachments'][0]['artifactId']
    picture = window.quietly('artifacts/write', {'mediaType': 'image/png', 'data': play.encoded(play.picture() + b'taken')})['artifactId']
    s.host.say('A heron.')
    run = s.run(s.build.chat.send_params(s.settings(), 'Which bird is this?', [(picture, 'image/png')]))
    run.reach('TASK_STATE_COMPLETED')
    begun = files()
    # A draft may name what a run of its session has taken: that file is the run's.
    draft('agent'), draft('agent'), draft('agent', picture, contextId=run.session)
    single = draft('generate')
    there = files()
    if not point('the check has its drafts', len(drafts()) == 5 and len(there) == len(begun) + 3, [drafts(), there]):
        return
    for who, client in (('command', terminal),):
        found = ask(client, 'drafts/deleteAll', {'modes': ['agent']})
        point(f"a person's {who} may not, since only the window may", 'Only the window' in (found.get('refused') or {}).get('message', ''), found)
    by_agent = of_an_agent(s, 'drafts/deleteAll', {'modes': ['agent']})
    point('a command that an agent started may not', marked(by_agent), by_agent)
    for params in ({'modes': []}, {}, {'modes': ['agent', 'none of them']}, {'modes': ['agent'], 'more': 1}):
        found = ask(window, 'drafts/deleteAll', params)
        point(f'{json.dumps(params)} is no call', invalid(found), found)
    point('nothing is gone of what was refused', len(drafts()) == 5 and files() == there, [drafts(), files()])
    _made, heard_one = told((window, terminal, other), lambda: ask(window, 'drafts/delete', {'id': single[0]}))
    made, heard = told((window, terminal, other), lambda: ask(window, 'drafts/deleteAll', {'modes': ['agent']}))
    point('it answers with the number, and nothing else', made.get('answer') == {'deleted': 3}, made)
    point('every draft of the kind is gone, and no other', drafts() == {packed: 'chat'}, drafts())
    point("its attachments' files are gone, and the one a run has taken is there", files() == begun, [sorted(set(files()) - set(begun)), sorted(set(begun) - set(files()))])
    held = window.quietly('drafts/get', {'id': packed})['attachments']
    point('the other draft still has its picture', [each['artifactId'] for each in held] == [own] and all('answer' in ask(window, 'artifacts/read', {'artifactId': each}) for each in (own, picture)), held)
    point('nobody is told more or less than of one draft that is deleted', heard == heard_one, [heard, heard_one])
    point('there is none left to delete', ask(window, 'drafts/deleteAll', {'modes': ['agent', 'generate']}).get('answer') == {'deleted': 0})
    draft('agent'), draft('generate')
    found = by_client(window, 'drafts/deleteAll', {'modes': ['generate', 'agent']})
    point("the client's function makes the call, for two kinds at once", found.get('answer') == {'deleted': 2} and drafts() == {packed: 'chat'} and files() == begun, [found, drafts()])


RECIPE = {'format': 1, 'prompt': 'Count the {{what}} at {{place}}.', 'description': 'Counts what is seen.',
          'variables': [{'name': 'what', 'type': 'text'}, {'name': 'place', 'type': 'text', 'default': 'the weir'}]}
NEW = ('list_recipes', 'list_collections')  # the two checks are proved in one copy that has both
SAYS = {'protocolVersion': '2025-06-18', 'capabilities': {}, 'clientInfo': {'name': 'checker', 'version': '1'}}


def names_in(tools):
    """The names of a list of tools, as the recorder gives it: in a provider's form, or the names alone."""
    return [each if isinstance(each, str) else each.get('function', each).get('name') or each.get('type') for each in tools or ()]


def over_a_line(*asked):
    """What an outside MCP client is answered, by its line: each request's whole answer."""
    made = []
    with socket.socket(socket.AF_UNIX) as line:
        line.settimeout(play.SECONDS)
        line.connect(reach.socket_path(str(play.RUNTIME)))
        lines = line.makefile('rb')
        line.sendall(reach.bridge_opening())
        lines.readline()
        for number, (method, params) in enumerate([('initialize', SAYS), ('notifications/initialized', None), *asked]):
            line.sendall(json.dumps({'jsonrpc': '2.0', **({} if params is None else {'id': number, 'params': params}), 'method': method}).encode() + b'\n')
            while params is not None and (answer := json.loads(lines.readline())).get('id') != number:
                pass
            if params is not None:
                made.append(answer)
    return made[1:]


def over_http(s, *asked):
    s.ask('settings/set', {'key': 'mcp_server.http', 'value': True})
    port = play.until(lambda: (found := s.window.quietly('daemon/http', {}))['state'] == 'open' and found, 'MCP over HTTP')['port']
    token, session, made = s.window.quietly('daemon/httpToken', {})['token'], {}, []
    for number, (method, params) in enumerate([('initialize', SAYS), ('notifications/initialized', None), *asked]):
        client = http.client.HTTPConnection('127.0.0.1', port, timeout=play.SECONDS)
        client.request('POST', '/mcp', json.dumps({'jsonrpc': '2.0', **({} if params is None else {'id': number, 'params': params}), 'method': method}),
                       {'Content-Type': 'application/json', 'Accept': 'application/json, text/event-stream', 'Authorization': f'Bearer {token}', **session})
        answered = client.getresponse()
        text = answered.read().decode()
        if method == 'initialize':
            session = {'Mcp-Session-Id': answered.headers['Mcp-Session-Id'], 'Mcp-Protocol-Version': '2025-06-18'}
        elif params is not None:
            made.append(json.loads(text.partition('data: ')[2].splitlines()[0] if text.startswith(('event:', 'data:', 'id:')) else text))
        client.close()
    return made


def heard_back(s, name):
    """What the model was given as the answer of its one call of `name`: the last such message of the newest request."""
    found = [message for message in s.host.requests[-1]['body'].get('messages') or () if message.get('role') == 'tool']
    return found[-1]['content'] if found else ''


def offered_to_host(s, place=-1):
    return names_in(s.host.requests[place]['body'].get('tools') or ())


def a_tool(s, name, after, holds, nothing, companion=False):
    """One tool that takes nothing, reads and stands right after `after`. `holds(text)`: whether what a model was given is right; `nothing()`: take away all
    it lists. `companion`: it is there only where `after` is."""
    from answers import RIVER, Reply, call
    kept = keeping.read(TREE / 'tests' / 'recorded' / 'recording' / 'answers')['tools']['texts'][0]
    found = s.window.quietly('recorder/offered', {'target': s.target(), 'folder': RIVER})
    every = list(found['registered'])
    if not point('it is registered', name in every, every):
        return
    point(f'it stands right after {after} among all tools', every.index(name) == every.index(after) + 1, every)
    point('the other tools are registered in the order they were', [each for each in every if each not in NEW] == list(kept['registered']), every)
    wrong = {'missing, or in another place': [], 'the others in another order': [], "an outside client's": []}
    for what, lists in found.items():
        if what == 'registered':
            continue
        old = kept[what]
        for part, now, was in ((part, names_in(lists[part]), names_in(old[part])) for part in lists) if isinstance(lists, dict) else (('', names_in(lists), names_in(old)),):
            if [each for each in now if each not in NEW] != was:
                wrong['the others in another order'].append([what, part, now])
            if 'profile mcp' in what:
                wrong["an outside client's"] += [[what, part]] if name in now else []
            elif (now.index(after) + 1 != now.index(name) if name in now and after in now else after in now or name in now):
                wrong['missing, or in another place'].append([what, part, now])
    point(f'wherever {after} is, offered or switched off, it is right after it', not wrong['missing, or in another place'], wrong['missing, or in another place'][:3])
    point('the order of all others is as it was', not wrong['the others in another order'], wrong['the others in another order'][:3])
    point('a run that an outside client started does not know it', not wrong["an outside client's"], wrong["an outside client's"][:6])

    # It works, and nobody is asked.
    s.host.say(calls=[call(name)])
    s.host.say('So they are.')
    run = s.run(s.build.agent.send_params('What is there?', s.target()))
    state = run.reach()
    point('an agent that calls it is not made to ask', state == 'TASK_STATE_COMPLETED', state)
    if state != 'TASK_STATE_COMPLETED':
        return
    given = next((each for each in s.host.requests[-1]['body']['tools'] if names_in([each]) == [name]), None)
    point('it takes nothing', given is not None and not given['function']['parameters'].get('properties'), given)
    point('the agent is given what there is, by name', holds(heard_back(s, name)), heard_back(s, name))
    s.host.say(calls=[call(name)])
    s.host.say('So they are.')
    run = s.run(s.build.chat.send_params(s.settings(view={'tools_enabled': True}), 'What is there?', tool_names=[after, name]))
    point('a chat has it too, and is not made to ask', run.reach() == 'TASK_STATE_COMPLETED' and holds(heard_back(s, name)), heard_back(s, name))

    # Switched off.
    others = [each for each in every if each != name and found['registered'][each] == 'tureen']
    s.host.say(calls=[call(name)])
    s.host.say('I may not.')
    run = s.run(s.build.agent.send_params('What is there?', s.target(), tools=others))
    run.reach()
    point('switched off, it is not offered', name not in offered_to_host(s), offered_to_host(s))
    point('switched off, a call of it by name gives nothing', not holds(heard_back(s, name)), heard_back(s, name))
    if companion:
        for what, params in (('an agent', s.build.agent.send_params('What is there?', s.target(), tools=[name, 'list_models'])),
                             ('a chat', s.build.chat.send_params(s.settings(view={'tools_enabled': True}), 'What is there?', tool_names=[name, 'list_models']))):
            s.host.say(calls=[call(name)])
            s.host.say('I may not.')
            s.run(params).reach()
            point(f'without {after}, {what} is not offered it', name not in offered_to_host(s) and 'list_models' in offered_to_host(s), offered_to_host(s))
            point(f'without {after}, a call of it by {what} gives nothing', not holds(heard_back(s, name)), heard_back(s, name))

    # An outside client, and an agent it starts, whose own tools name this one.
    keeper = s.ask('agents/put', {'document': {'format': 1, 'name': 'Keeper', 'description': 'Keeps the lists.', 'target': s.target(),
                                               'tools': [after, name], 'settings': {'limits.max_tool_calls': 6}}})['agent']['id']
    allowed = next(each['allowed'] for each in s.window.quietly('agents/forClients', {})['agents'] if each['id'] == keeper)
    s.ask('settings/set', {'key': 'mcp_server.agents', 'value': [{'agent': keeper, 'folder': RIVER, 'folders': [], 'allowed': allowed}]})
    s.ask('allowedModels/set', {'profile': 'mcp', 'models': [{'hostId': s.names['kitchen'], 'model': None}]})
    asked = ('tools/list', {}), ('tools/call', {'name': name, 'arguments': {}})
    for how, (listed, called) in (('its line', over_a_line(*asked)), ('HTTP', over_http(s, *asked))):
        there = [each['name'] for each in listed['result']['tools']]
        point(f'an outside client is not offered it over {how}', name not in there and after in there, there)
        point(f'an outside client may not call it by name over {how}', ('error' in called or called['result'].get('isError')) and not holds(json.dumps(called, ensure_ascii=False)), called)
    s.host.say(calls=[call(name)])
    s.host.say('I may not.')
    before = len(s.host.requests)
    started, = over_a_line(('tools/call', {'name': 'run_agent', 'arguments': {'agent': 'Keeper', 'task': 'What is there?'}}))
    if not point('the check has such an agent', 'result' in started and not started['result'].get('isError'), started):
        return
    play.until(lambda: len(s.host.requests) >= before + 2, "the agent's second request", 30)
    s.rest()
    point('an agent that it started is not offered it', name not in offered_to_host(s, before) and after in offered_to_host(s, before), [offered_to_host(s, before), started])
    point('an agent that it started gets nothing by a call of it', not holds(heard_back(s, name)), heard_back(s, name))

    nothing()
    s.host.say(calls=[call(name)])
    s.host.say('Nothing.')
    run = s.run(s.build.agent.send_params('And now?', s.target()))
    events = (run.reach(), run.log())[1]
    endings = [((each.get('metadata') or {}).get(s.build.events.TUREEN) or {}).get('ending') for each in events if each['type'] == 'TOOL_CALL_RESULT']
    point('with nothing to list it answers all the same', bool(heard_back(s, name)) and len(endings) == 1 and endings[0] not in ('error', 'refused'), [heard_back(s, name), endings])


def in_order_in(text, *words):
    """Whether the words stand in the text, each after the one before."""
    at = -1
    for word in words:
        at = text.find(word, at + 1)
        if at < 0:
            return False
    return True


@check
def tool(s):
    """`list_recipes`."""
    for name in ('Zebra finches', 'aardvarks'):
        s.window.quietly('recipes/put', {'document': {**RECIPE, 'name': name}})
    rows = s.window.quietly('recipes/list', {})['recipes']

    def holds(text):
        return in_order_in(text, 'aardvarks', 'Counts what is seen.', 'what', 'place', 'Zebra finches') and in_order_in(text, *(each['name'] for each in rows))

    def nothing():
        for each in s.window.quietly('recipes/list', {})['recipes']:
            s.window.quietly('recipes/delete', {'id': each['id']})
    a_tool(s, 'list_recipes', 'list_models', holds, nothing)


@check
def sister_tool(s):
    """`list_collections`."""
    import re
    kept = s.window.quietly('collections/list', {})['collections']
    holding, = kept
    number = str(len(s.window.quietly('collections/get', {'id': holding['id']})['documents']))
    title = next(value for key, value in holding.items() if key in ('title', 'name'))

    def holds(text):
        return title in text and re.search(rf'(?<!\d){number}(?!\d)', text.replace(title, '')) is not None

    def nothing():
        s.window.quietly('collections/delete', {'id': holding['id']})
    a_tool(s, 'list_collections', 'search_collection', holds, nothing, companion=True)


@check
def repair():
    """A stop that came before the run was queued."""
    import repair as its
    faults, tests = its.main()
    point(f'{tests} tests of a stop, whenever it comes', not faults and tests == 5, faults)


def main(name):
    print(f'{name}:')
    played = CHECKS[name]
    if played.__code__.co_argcount == 0:
        played()
    else:
        s = play.Scene(name)
        try:
            s.open()
            played(s)
            s.stop()
            for each in s.warnings():
                point('the daemon has nothing to warn of', False, each)
        except BaseException:
            FAULTS.append('the check could not go on')
            traceback.print_exc()
            s.give_up()
        finally:
            s.host.close()
    print(f'{name}: {len(FAULTS)} faults' if FAULTS else f'{name}: right')
    return 1 if FAULTS else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
