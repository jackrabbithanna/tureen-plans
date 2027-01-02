#!/usr/bin/env python3
"""How widely a change spreads in Tureen's source: the figures of "Room to grow" in ../package-proposals.md, to be taken again after.

    spread.py                     since 2026-12-10, as the proposal has it
    spread.py --since 2027-02-01  since another day
    spread.py --parts FILE CLASS  the methods of a class by what their names speak of

It reads git and the tree, and changes nothing. A large commit is one that changes eight source files or more.
"""
import argparse
import ast
import collections
import pathlib
import re
import statistics
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[4]
LARGE, BIGGEST = 8, 6


def git(*args):
    return subprocess.run(['git', *args], cwd=ROOT, check=True, capture_output=True, text=True).stdout


def folder(path):
    """The folder a file is in, with the side it is on where the source is sorted into sides (step 29): `daemon/store`."""
    parts = path.split('/')[1:-1]
    return '/'.join(parts[:2 if parts[0] in ('common', 'daemon', 'clients', 'modules') else 1]) if parts else '(none)'


def moves():
    """({an old path: where the file stands now}, the commits that only moved files), by step 29's map and `.git-blame-ignore-revs`."""
    known, only = ROOT / 'tools' / 'sides-map.txt', ROOT / '.git-blame-ignore-revs'
    found = {}
    if known.is_file():
        sys.path.insert(0, str(ROOT / 'tools'))
        import sides_map
        found = {f'src/{old}': f'src/{new}' for old, new in sides_map.Map(known.read_text('utf-8')).moves.items() if not (ROOT / 'src' / old).exists()}
    return found, set(re.findall(r'^[0-9a-f]{40}', only.read_text('utf-8'), re.M)) if only.is_file() else set()


def spread(since):
    lines = {path: len((ROOT / path).read_text('utf-8', 'replace').splitlines()) for path in git('ls-files', 'src').split() if path.endswith('.py')}
    commits, (moved, only) = [], moves()
    for block in git('log', f'--since={since}', '--no-merges', '--format=@%H', '--name-only').split('@'):
        paths = {moved.get(path, path) for path in block.split() if path.startswith('src/') and path.endswith('.py')}
        if paths and block.split()[0] not in only:
            commits.append(paths)
    times = collections.Counter(path for paths in commits for path in paths)
    biggest = sorted(lines, key=lines.get, reverse=True)[:BIGGEST]
    large = [paths for paths in commits if len(paths) >= LARGE]
    print(f'{len(lines)} source files, {sum(lines.values()):,} lines; {sum(folder(path) == "(none)" for path in lines)} in no folder')
    print(f'{len(commits)} commits change the source since {since}, {len(large)} of them large')
    if large:
        print(f'large ones that change one of the {BIGGEST} biggest files: {sum(bool(paths & set(biggest)) for paths in large)}')
        print(f'source files in a large one: {statistics.median(map(len, large)):g}; folders: {statistics.median(len(set(map(folder, paths))) for paths in large):g} (medians)')
    print('\n| File | Lines | Commits |\n| --- | --- | --- |')
    for path in dict.fromkeys([*biggest, *(path for path, _ in times.most_common(6))]):
        print(f'| `{path}` | {lines.get(path, 0):,} | {times[path]} |')


def parts(path, name):
    tree = ast.parse((ROOT / path).read_text('utf-8'))
    found = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == name)
    words = collections.defaultdict(lambda: [0, 0])
    for node in found.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for word in set(re.findall(r'[a-z]{4,}', node.name)):
                words[word][0] += 1
                words[word][1] += node.end_lineno - node.lineno + 1
    for word, (count, size) in sorted(words.items(), key=lambda item: -item[1][1])[:16]:
        print(f'{word}: {count} methods, {size} lines')


ask = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ask.add_argument('--since', default='2026-12-10')
ask.add_argument('--parts', nargs=2, metavar=('FILE', 'CLASS'))
args = ask.parse_args()
parts(*args.parts) if args.parts else spread(args.since)
