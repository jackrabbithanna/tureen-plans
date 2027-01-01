#!/usr/bin/env python3
"""What each package of a lead's session took: minutes, models, tokens and summaries, from Claude Code's own logs.

    session_report.py                 the newest session of this project that has subagents
    session_report.py SESSION         another one, by its id or the beginning of it
    session_report.py --part 467a3    one part alone, as for its row in baseline.md, from every session that worked on it
    session_report.py --list          the sessions there are

It reads the logs under ~/.claude/projects and writes nothing. A subagent belongs to the part its description names
("Build WP-467a3 the note"), so every description begins with what it does and the part. Minutes of a build, a review or
mends are from the first reply to the report. Tokens are those written, and those a context held at most.
"""
import argparse
import collections
import datetime
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[4]
LOGS = pathlib.Path.home() / '.claude/projects' / re.sub(r'[^A-Za-z0-9]', '-', str(ROOT))
OLD_WINDOW = 390_000  # a context past this was held by a window larger than the default of 400,000


def when(record):
    return datetime.datetime.fromisoformat(record['timestamp'].replace('Z', '+00:00')).astimezone()


def records(path):
    with open(path, encoding='utf-8', errors='replace') as file:
        for line in file:
            if '"assistant"' in line or 'compact_boundary' in line or 'task-notification' in line:
                try:
                    record = json.loads(line)
                except ValueError:
                    continue
                if record.get('timestamp'):
                    yield record


def calls(record):
    content = (record.get('message') or {}).get('content')
    return [each for each in content if isinstance(each, dict) and each.get('type') == 'tool_use'] if isinstance(content, list) else []


def part_of(text):
    found = re.search(r'\bwp-?(\d+(?:[a-z]\d*)?)', text, re.I)
    return found.group(1).lower() if found else '-'


def role_of(kind, text):
    """By the name of its definition (tureen-builder), else by the first of these words in its description."""
    words = (kind if kind.startswith('tureen-') else text).lower()
    found = min((words.find(sign), role) for role, sign in (('review', 'review'), ('map', 'map'), ('build', 'build')) if sign in words) \
        if re.search('review|map|build', words) else (0, 'other')
    return found[1]


def agent(path):
    meta = path.with_suffix('').with_suffix('.meta.json') if path.name.endswith('.meta.jsonl') else path.with_name(path.stem + '.meta.json')
    about = json.loads(meta.read_text()) if meta.exists() else {}
    text = about.get('description') or ''
    rounds, begun, last, usage, summaries, model, most = [], None, None, {}, [], '?', 0
    for record in records(path):
        if record.get('subtype') == 'compact_boundary':
            summaries.append((record.get('compactMetadata') or {}).get('preTokens') or 0)
        if record.get('type') != 'assistant':
            continue
        last, message = when(record), record['message']
        begun = begun or last
        model = message.get('model') or model
        used = message.get('usage') or {}
        usage[message.get('id')] = used.get('output_tokens') or 0
        most = max(most, sum(used.get(key) or 0 for key in ('input_tokens', 'cache_read_input_tokens', 'cache_creation_input_tokens')))
        if any(call['name'] == 'SubagentHandback' for call in calls(record)):
            rounds.append((begun, last))
            begun = None
    if begun:
        rounds.append((begun, None if about.get('finished') is None else last))
    return {'part': part_of(text), 'role': role_of(about.get('agentType') or '', text), 'text': text, 'rounds': rounds, 'model': model,
            'out': sum(usage.values()), 'summaries': summaries, 'most': most}


def lead(path):
    """(the lead's figures, minutes of its checks by part)."""
    checks, waiting, usage, summaries, most, first, last, model = collections.Counter(), {}, {}, [], 0, None, None, '?'
    for record in records(path):
        now = when(record)
        if record.get('subtype') == 'compact_boundary':
            summaries.append((record.get('compactMetadata') or {}).get('preTokens') or 0)
        elif record.get('type') == 'assistant':
            first, last = first or now, now
            used = record['message'].get('usage') or {}
            model = record['message'].get('model') or model
            usage[record['message'].get('id')] = used.get('output_tokens') or 0
            most = max(most, sum(used.get(key) or 0 for key in ('input_tokens', 'cache_read_input_tokens', 'cache_creation_input_tokens')))
            for call in calls(record):
                found = re.search(r'package-checks\.sh\s+(\S+)', json.dumps(call['input'])) if call['name'] == 'Bash' else None
                if found:
                    waiting[call['id']] = now, part_of(found.group(1))
        else:
            for name in re.findall(r'<tool-use-id>(\w+)</tool-use-id>', json.dumps(record)):
                if name in waiting:
                    begun, part = waiting.pop(name)
                    checks[part] += (now - begun).total_seconds() / 60
    return {'out': sum(usage.values()), 'summaries': summaries, 'most': most, 'first': first, 'last': last, 'model': model}, checks


def minutes(pair):
    begun, ended = pair
    return ((ended or datetime.datetime.now().astimezone()) - begun).total_seconds() / 60


def short(model):
    return re.sub(r'^claude-|-\d+(-\d+)?$', '', model)


def main():
    ask = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ask.add_argument('session', nargs='?', default='')
    ask.add_argument('--part')
    ask.add_argument('--list', action='store_true')
    args = ask.parse_args()
    sessions = sorted((path for path in LOGS.glob(f'{args.session}*.jsonl') if any((LOGS / path.stem / 'subagents').glob('*.jsonl'))),
                      key=lambda each: each.stat().st_mtime, reverse=True)
    if not sessions:
        ask.error(f'no session with subagents in {LOGS}' + (f' begins with {args.session}' if args.session else ''))
    if args.list:
        for path in sessions[:20]:
            print(path.stem, datetime.datetime.fromtimestamp(path.stat().st_mtime).strftime('%Y-%m-%d %H:%M'),
                  len(list((LOGS / path.stem / 'subagents').glob('*.jsonl'))), 'subagents')
        return 0
    wanted = args.part and part_of('wp' + re.sub(r'^wp-?', '', args.part.lower()))
    if wanted:
        sessions = [path for path in reversed(sessions) if any(
            part_of(json.loads(meta.read_text()).get('description') or '') == wanted for meta in (LOGS / path.stem / 'subagents').glob('*.meta.json'))]
        if not sessions:
            ask.error(f'no session has a subagent whose description names {args.part}')
    for path in sessions if wanted else sessions[:1]:
        show(path, wanted)
    return 0


def show(path, wanted):
    own, checks = lead(path)
    agents = sorted((each for each in map(agent, (LOGS / path.stem / 'subagents').glob('*.jsonl')) if each['rounds']),
                    key=lambda each: each['rounds'][0][0])
    parts = collections.OrderedDict()
    for each in agents:
        if not wanted or each['part'] == wanted:
            parts.setdefault(each['part'], []).append(each)
    print(f"Session {path.stem[:8]}, {own['first']:%Y-%m-%d %H:%M} to {own['last']:%H:%M}. Minutes, but for the tokens.\n")
    print('| Part | Lead | Build | Review | Mends | Lead checks | Written, in 1,000 tokens | Summaries |')
    print('| --- | --- | --- | --- | --- | --- | --- | --- |')
    total = collections.Counter()
    for part, each in parts.items():
        if part == '-':
            continue
        cell = collections.defaultdict(list)
        for one in each:
            role = one['role']
            for number, pair in enumerate(one['rounds']):
                name = 'mends' if role == 'build' and number else role
                open_ = '' if pair[1] else ' so far'
                cell[name].append(f"{minutes(pair):.0f} {short(one['model'])}{open_}" if name != 'mends' else f'{minutes(pair):.0f}{open_}')
                total[name] += minutes(pair)
        out = sum(one['out'] for one in each) / 1000
        sums = ', '.join(f"{one['role']} {len(one['summaries'])}" for one in each if one['summaries'])
        print(f"| {part} | {short(own['model'])} | {' + '.join(cell['build']) or '-'} | {' + '.join(cell['review']) or '-'} | {' + '.join(cell['mends']) or '-'} | "
              f"{checks[part]:.0f} | {out:.0f} | {sums or '-'} |")
    if wanted:
        print()
        return
    total['checks'] = sum(checks.values())
    print(f"\nAll: build {total['build']:.0f}, review {total['review']:.0f}, mends {total['mends']:.0f}, lead checks {total['checks']:.0f} minutes.")
    print(f"The lead ({short(own['model'])}): {own['out'] / 1000:.0f},000 tokens written, {len(own['summaries'])} summaries of its context.")
    for model in sorted({each['model'] for each in agents if each['role'] in ('build', 'review', 'map')}):
        held = [each for each in agents if each['model'] == model]
        most, cut = max(each['most'] for each in held), [n for each in held for n in each['summaries']]
        past = 'a window larger than 400,000 reached it' if most > OLD_WINDOW else 'nothing shows a window larger than 400,000'
        print(f"Subagents on {short(model)}: at most {most:,} tokens held, {len(cut)} summaries"
              + (f', the last at {cut[-1]:,}' if cut else '') + f'; {past}.')


if __name__ == '__main__':
    sys.exit(main())
