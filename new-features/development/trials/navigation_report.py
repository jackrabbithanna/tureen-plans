#!/usr/bin/env python3
"""What each attempt at a navigation task took (trials/navigation.md), from Claude Code's own logs: a row of the page's table.

    navigation_report.py [WORDS]    the attempts whose description holds the words, as "trial 3" or "notes"

An attempt's description is "Build wp-561 trial TASK attempt N", with "notes" or "moved" for the later stages. Whether an answer is
right is read by a person too: what is printed is whether the answer names an accepted file and an accepted test. Paths are those of the
pinned tree; `--map FILE` turns them (lines `old new`).
"""
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from session_report import LOGS, when  # noqa: E402

RIGHT = {  # task: (files, tests)
    1: (('src/settings_policy.py',), ('test_settings_store', 'test_unlimited', 'test_step11_documentation')),
    2: (('src/window.py',), ('test_session_projects', 'test_history_sidebar', 'test_ui')),
    3: (('src/agent/loop.py',), ('test_agent_loop', 'test_run_instructions')),
    4: (('src/tools/registry.py', 'src/structured.py'), ('test_tool_registry', 'test_mcp_tools', 'test_structured')),
    5: (('src/chat_run.py',), ('test_run_costs', 'test_chat_run')),
}
START = 16_740  # tokens a builder held before its first command in round 1, when there were no notes: what notes add to the start is read too
NOTES = re.compile(r'(?:AGENTS|CLAUDE)\.md')


def turned(files, lines):
    return tuple(dict(lines).get(path, path) for path in files)


def attempt(path, about, lines):
    found = re.search(r'trial (\d)', about)
    files, tests = RIGHT[int(found[1])]
    names = [name.removeprefix('src/') for name in turned(files, lines)]
    begun = ended = first = start = None
    held = first_held = calls = 0
    opened, answer, notes, where, summaries, asked = set(), '', False, False, 0, set()
    for line in open(path, encoding='utf-8', errors='replace'):
        try:
            record = json.loads(line)
        except ValueError:
            continue
        if record.get('subtype') == 'compact_boundary':
            summaries += 1
        message = record.get('message') or {}
        content = message.get('content')
        if record.get('type') == 'user' and isinstance(content, list):
            text = json.dumps(content)
            notes |= 'tool_result' in text and bool(re.search(r'Contents of [^"]*CLAUDE\.md', text))
            for part in content:  # asked for by name, and something came: in a tree without notes an attempt may look for them too
                if part.get('type') == 'tool_result' and part.get('tool_use_id') in asked:
                    said = part.get('content')
                    said = said if isinstance(said, str) else ''.join(each.get('text') or '' for each in said or ())
                    notes |= bool(re.sub(r'(?m)^.*(No such file|no output|cwd was reset).*$', '', said).strip())
        if record.get('type') != 'assistant' or not record.get('timestamp'):
            continue
        now, used = when(record), message.get('usage') or {}
        begun = begun or now
        ended = now
        now_held = sum(used.get(key) or 0 for key in ('input_tokens', 'cache_read_input_tokens', 'cache_creation_input_tokens'))
        held, start = max(held, now_held), start or now_held
        for part in content if isinstance(content, list) else ():
            said = json.dumps(part.get('input')) if part.get('type') == 'tool_use' else part.get('text') or ''
            if part.get('type') == 'tool_use':
                if part['name'] == 'SubagentHandback':
                    answer = said
                else:
                    calls += 1
                    if NOTES.search(said):
                        asked.add(part.get('id'))
                    where |= 'where.py' in said
                    if first is None:
                        opened |= set(re.findall(r'src/[\w/]+\.py', said))
            elif part.get('type') == 'text' and said:
                answer = answer or said
            if first is None and any(re.search(rf'(?<![\w/]){re.escape(name)}', said.replace('src/', ' ')) for name in names):
                first, first_held = now, held
    right = any(name in answer for name in names), any(test in answer for test in tests)
    return {'task': int(found[1]), 'about': about, 'file': right[0], 'test': right[1], 'calls': calls, 'first': first and (first - begun).total_seconds() / 60,
            'first held': max(0, first_held - START), 'start': start or 0, 'all': (ended - begun).total_seconds() / 60 if ended else 0, 'held': max(0, held - START), 'before': len(opened), 'notes': notes, 'where': where,
            'summaries': summaries, 'answer': answer}


def main():
    words = [each for each in sys.argv[1:] if each != '--map']
    lines = []
    if '--map' in sys.argv:
        lines = [line.split() for line in pathlib.Path(words.pop()).read_text().splitlines() if line.strip() and not line.startswith('#')]
    made = []
    for meta in LOGS.glob('*/subagents/*.meta.json'):
        about = json.loads(meta.read_text()).get('description') or ''
        if re.match(r'Build wp-561 trial \d', about) and all(word in about for word in words):
            made.append(attempt(meta.with_name(meta.name.removesuffix('.meta.json') + '.jsonl'), about, lines))
    print('| Attempt | File | Test | To the right file: minutes, tokens read | To the answer: minutes, tokens read, calls | Held at the start | Other files before | Notes, where.py |\n| --- | --- | --- | --- | --- | --- | --- | --- |')
    for each in sorted(made, key=lambda each: each['about']):
        first = 'never' if each['first'] is None else f"{each['first']:.1f}, {each['first held']:,}"
        print(f"| {each['about'].removeprefix('Build wp-561 ')} | {'yes' if each['file'] else 'NO'} | {'yes' if each['test'] else 'NO'} | {first} | "
              f"{each['all']:.1f}, {each['held']:,}, {each['calls']} | {each['start']:,} | {each['before']} | {'yes' if each['notes'] else 'no'}, {'yes' if each['where'] else 'no'} |")


if __name__ == '__main__':
    main()
