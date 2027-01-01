#!/usr/bin/env python3
"""The RESULT lines of many runs of `check_notes.py` as one table: table.py LOG…   One line for each case, way, model and context; figures are means."""
import collections
import json
import sys

runs = collections.defaultdict(list)
for path in sys.argv[1:]:
    with open(path, encoding='utf-8', errors='replace') as stream:
        found = [json.loads(line[7:]) for line in stream if line.startswith('RESULT ')]
    if not found:
        print(f'no result in {path}')
    for each in found:
        runs[each['case'], each['model'], each['context'], each['way']].append(each)
own = any('new' in each for made in runs.values() for each in made)  # of `check_own.py`: refusals, `new: true`, and how the steps were marked, all together
print('| Case | Model | Context | Way | Sent as | Right | In | Not cached | Out | Requests | Reads | First | Seconds | Cost | What was wrong |' + (' Refused | New | Marks, lists |' if own else ''))
print('|' + ' --- |' * (18 if own else 15))
for (case, model, context, way), made in sorted(runs.items(), key=lambda item: str(item[0])):
    def mean(key):
        return round(sum(each[key] or 0 for each in made) / len(made))
    sent = {(each['note'].get('sentAs') or '?') + (' short' if each['note'].get('short') else '') for each in made}
    wrong = collections.Counter(why for each in made for why in each['wrong'])
    print(f'| {case} | {model} | {context or "its own"} | {way} | {", ".join(sorted(sent))} | {sum(each["right"] for each in made)} of {len(made)} | {mean("in"):,} | '
          f'{mean("in") - mean("cached"):,} | {mean("out"):,} | {mean("requests")} | {mean("reads")} | {mean("first"):,} | {mean("seconds")} | '
          f'{sum(each["cost"] for each in made):.4f} | {", ".join(f"{why} {count}" for why, count in wrong.items())} |'
          + (f' {sum(each["refused"] for each in made)} | {sum(each["new"] for each in made)} | {sum(each["marks"] for each in made)}, {sum(each["lists"] for each in made)} |' if own else ''))
