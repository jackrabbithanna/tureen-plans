#!/usr/bin/env python3
"""Name the tests that a change of the source is likely to have broken, so that they are run by name before a commit.

    touching_tests.py                 the working tree against HEAD
    touching_tests.py --keep NAME     remember the tree as it is now (before a round of mends)
    touching_tests.py --since NAME    only what was edited since --keep NAME
    touching_tests.py A..B            one commit or a range (to try the script on the past)

It reads, and runs nothing. Five of step 25's first six red CI runs were old tests nobody had run, and each had one of these shapes:

    words      the test holds words the source no longer says
    signature  the test calls a function whose arguments changed, or that is gone
    stand-in   the test's stand-in lacks an attribute the source now reads
    constant   the test names a constant whose value changed
    body       the test names a function whose body changed
    widget     the test reads a widget's attribute that a changed function sets

The first four are run. `body` and `widget` are weaker: they are run while the list stays short (--most), and the
rest are named as left to CI. What a test reaches only through other code is not seen: that stays CI's.

A file that has moved is compared with itself by the tree's map (`tools/sides-map.txt`, step 29), a function that a split took to
another file with what it was, and an import by the file it means and not by how it is written. So a pure move names no test, and a
function changed on the way names all of its own. TUREEN_ROOT=FOLDER reads another tree than the one this script stands in.
"""
import argparse
import ast
import collections
import copy
import io
import multiprocessing
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tarfile

ROOT = pathlib.Path(os.environ.get('TUREEN_ROOT') or pathlib.Path(__file__).resolve().parents[4]).resolve()
TOOLS = 'docs/new-features/development/tools'
WORK = pathlib.Path(os.environ.get('TUREEN_WORK', '/var/tmp/tureen-work'))
STRONG = ('words', 'signature', 'stand-in', 'constant')
KEPT = 3  # trees kept by --keep, the newest, 25 MB each
SAMPLE = 2  # tests of one file for one reason
RARE = 12  # a changed function or attribute that more tests name than this tells nothing by itself
HOLE = '\0'
SQL = re.compile(r'\s*(SELECT|INSERT|UPDATE|DELETE|CREATE|ALTER|WITH|FROM|WHERE|AND) ')
FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)


def git(*args, text=True):
    return subprocess.run(['git', '-C', str(ROOT), *args], check=True, capture_output=True, text=text).stdout


def normal(text):
    """Words with every figure, placeholder and run of blanks made alike, so 'version 2.' is found in f'version {n}.'."""
    text = re.sub(r'\{[^{}]*\}|%[sd]|\d+', HOLE, text)
    return re.sub(r'\s+', ' ', text)


def said(tree):
    """Every string of a module, an f-string as one with holes; docstrings left out."""
    docs = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, *FUNCTIONS)) and node.body:
            first = node.body[0]
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant):
                docs.add(id(first.value))
    found, inside = set(), set()
    for node in ast.walk(tree):
        if isinstance(node, ast.JoinedStr):
            inside.update(id(part) for part in node.values)
            found.add(normal(''.join(part.value if isinstance(part, ast.Constant) else HOLE for part in node.values)))
        elif isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in docs | inside:
            found.add(normal(node.value))
    return found


def parse(text):
    try:
        return ast.parse(text or '')
    except SyntaxError as error:
        print(f'not read, its syntax is wrong: {error}', file=sys.stderr)
        return ast.parse('')


def parts(tree):
    """(functions by qualified name, constants by name) of a module."""
    functions, constants = {}, {}

    def walk(node, prefix):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, FUNCTIONS):
                functions[prefix + child.name] = child
            elif isinstance(child, ast.ClassDef):
                walk(child, prefix + child.name + '.')
            elif isinstance(child, (ast.Assign, ast.AnnAssign)) and not any(
                    part[:1].islower() or part[:1] == '_' and part[1:2].islower() for part in prefix.split('.')[:-1]):
                for target in child.targets if isinstance(child, ast.Assign) else [child.target]:
                    if isinstance(target, ast.Name) and child.value is not None:
                        constants[target.id] = ast.dump(child.value)
            elif isinstance(child, (ast.If, ast.Try, ast.With)):
                walk(child, prefix)
    walk(tree, '')
    return functions, constants


def reads(node):
    """{what: attributes read of it} for plain names and self.name, as the stand-ins of tests replace them."""
    found = collections.defaultdict(set)
    for each in ast.walk(node):
        if isinstance(each, ast.Attribute) and isinstance(each.ctx, ast.Load):
            base = each.value
            if isinstance(base, ast.Name) and base.id != 'self':
                found[base.id].add(each.attr)
            elif isinstance(base, ast.Attribute):
                found[base.attr].add(each.attr)
    return found


def breaks(was, now):
    """Whether a call that was right may be wrong now: an argument went, moved or has no default."""
    places, places2 = ([a.arg for a in each.posonlyargs + each.args] for each in (was, now))
    alone = {a.arg: d for a, d in zip(now.kwonlyargs, now.kw_defaults)}
    if places2[:len(places)] != places or len(places2) - len(places) > len(now.defaults):
        return True
    return any(a.arg not in alone and a.arg not in places2 and now.kwarg is None for a in was.kwonlyargs) or any(
        default is None and name not in {a.arg for a in was.kwonlyargs} for name, default in alone.items())


def own_attributes(was, now):
    """The attributes of self in the statements of a function that changed; of __init__, which names them all, none."""
    if now.name == '__init__':
        return set()
    before = {ast.dump(each) for each in ast.walk(was) if isinstance(each, ast.stmt)}
    found = set()
    for each in ast.walk(now):
        if isinstance(each, ast.stmt) and each is not now and ast.dump(each) not in before:
            held = [n for n in ast.iter_child_nodes(each) if not isinstance(n, ast.stmt)]
            found |= {n.attr for top in held for n in ast.walk(top) if isinstance(n, ast.Attribute)
                      and isinstance(n.value, ast.Name) and n.value.id == 'self'}
    return found


# Files that have moved.

def places(old, new, text):
    """{an old path: its new one} of the files of `old` that stand elsewhere in `new`, by the map `text`: none without a map."""
    if text is None:
        return {}
    sys.path.insert(0, str(ROOT / 'tools'))
    import sides_map
    known = sides_map.Map(text)
    found = {path: f'src/{known.place(path.removeprefix("src/")) or ""}' for path in old if path not in new}
    return {path: place for path, place in found.items() if place in new}


def meant(node, path, moved):
    """What one import takes, each as (the file or the folder it means, where that stands now; the name; what it is called here)."""
    if isinstance(node, ast.Import):
        return [(alias.name, None, alias.asname) for alias in node.names]
    if not node.level and (node.module or '').partition('.')[0] != 'src':
        return [(node.module, alias.name, alias.asname) for alias in node.names]
    base = pathlib.PurePosixPath(path).parents[node.level - 1] if node.level else pathlib.PurePosixPath('.')
    base = base.joinpath(*(node.module or '').split('.')) if node.module else base
    found = []
    for alias in node.names:
        inner, outer = f'{base / alias.name}.py', f'{base}.py'
        if inner in moved or inner in moved.values() or outer not in moved and (ROOT / inner).is_file():
            found.append((moved.get(inner, inner), None, alias.asname or alias.name))
        else:
            found.append((moved.get(outer, outer), alias.name, alias.asname))
    return found


class _Bare(ast.NodeTransformer):
    def __init__(self, path, moved):
        self.path, self.moved, self.taken = path, moved, []

    def visit_ImportFrom(self, node):
        self.taken += meant(node, self.path, self.moved)
        return None

    visit_Import = visit_ImportFrom


def like(node, path, moved):
    """A function without the way its imports are written, to compare it with one in a file that stands elsewhere."""
    bare = _Bare(path, moved)
    return ast.dump(bare.visit(copy.deepcopy(node))), sorted(bare.taken, key=repr)


def turned(text, moved):
    """Words of a test with the modules and paths of moved files as they are called now."""
    if 'src' not in text or not moved:
        return text

    def now(found):
        words = re.split(r'([./])', found[0])
        for end in range(len(words), 1, -2):
            path = '/'.join(words[:end:2])
            if f'{path}.py' in moved:
                sign = words[1]
                return sign.join(moved[f'{path}.py'].removesuffix('.py').split('/')) + ''.join(words[end:])
        return found[0]
    return re.sub(r'\bsrc(?:[./]\w+)+', now, text)


class Change:
    """What changed in the source between two versions of its changed files: {path: (old text, new text)}, by the new path of one that `moved`."""

    def __init__(self, files, moved=()):
        moved = dict(moved)
        stood = {new: old for old, new in moved.items()}
        self.signature, self.body, self.constant = {}, {}, {}
        self.widget, self.stand_ins = collections.defaultdict(set), []
        old_said, new_said, now = set(), set(), set()
        gone = {}
        came_in, elsewhere = collections.defaultdict(list), collections.defaultdict(list)  # names new to a file: where a split may have taken them
        for path, (old, new) in files.items():
            (functions, constants), (functions2, constants2) = parts(parse(old)), parts(parse(new))
            for name in functions2.keys() - functions.keys():
                came_in[name].append((path, functions2[name]))
            for name in constants2.keys() - constants.keys():
                elsewhere[name].append(constants2[name])
        for path, (old, new) in files.items():
            before, after = parse(old), parse(new)
            old_said |= said(before)
            new_said |= said(after)
            (functions, constants), (functions2, constants2) = parts(before), parts(after)
            now |= {name.rsplit('.', 1)[-1] for name in functions2} | set(constants2)
            for name, node in functions.items():
                bare, other, there = name.rsplit('.', 1)[-1], functions2.get(name), path
                if other is None and len(came_in[name]) == 1:
                    (there, other), = came_in[name]
                if other is None:
                    gone[bare] = f'{path}: {name} is gone'
                elif breaks(node.args, other.args):
                    self.signature[bare] = f'{path}: {name} takes other arguments'
                elif ast.dump(node) != ast.dump(other) and like(node, stood.get(path, path), moved) != like(other, there, moved):
                    self.body[bare] = f'{path}: {name}'
                    if '/widgets/' in path or path.endswith(('tab.py', 'window.py')):
                        for each in own_attributes(node, other):
                            self.widget[each].add(f'{path}: {name}, where self.{each} stands in what changed')
            for name, value in constants.items():
                if name not in constants2 and len(elsewhere[name]) == 1:  # a split took it along
                    if elsewhere[name] != [value]:
                        self.constant[name] = f'{path}: {name} has another value'
                elif name not in constants2:
                    gone[name] = f'{path}: {name} is gone'
                elif value != constants2[name]:
                    self.constant[name] = f'{path}: {name} has another value'
            whole = collections.defaultdict(set)
            for what, names in reads(before).items():
                whole[what.strip('_')] |= names
            for name, node in functions2.items():
                was = collections.defaultdict(set)
                if name in functions:
                    for what, names in reads(functions[name]).items():
                        was[what.strip('_')] |= names
                for what, names in reads(node).items():
                    what = what.strip('_')
                    for each in names - was[what] if len(whole[what]) >= 3 else ():
                        self.stand_ins.append((each, whole[what] - {each}, f'{path}: {name} now reads {what}.{each}'))
        self.signature.update({name: why for name, why in gone.items() if name not in now})
        self.words = {each for each in old_said - new_said if len(each) >= 4 and not SQL.match(each)}
        # By file, for words that are still said elsewhere: what it said, what it says, and what a test of it names.
        self.files = []
        new_to = set().union(*(said(parse(new)) - said(parse(old)) for old, new in files.values()))  # words a split took along
        for path, (old, new) in files.items():
            before, after = parse(old), parse(new)
            went, came = {each for each in said(before) - said(after) - new_to if not SQL.match(each)}, said(after)
            if went:
                about = {pathlib.Path(path).stem} | {n.name for n in ast.walk(before) if isinstance(n, ast.ClassDef) and len(n.name) > 6}
                about |= {n.value.value for n in ast.walk(before) if isinstance(n, ast.Assign) and isinstance(n.value, ast.Constant)
                          and isinstance(n.value.value, str) and re.fullmatch(r'[a-z]+(_[a-z]+)+', n.value.value)
                          and any(getattr(t, 'id', '') == 'name' for t in n.targets)}
                self.files.append((path, said(before), went, came, re.compile('|'.join(rf'\b{re.escape(a)}\b' for a in sorted(about)))))


# The tests.

class Unit:
    """One test, with what it and the helpers of its file that it calls name, say and stand in for."""
    __slots__ = ('file', 'name', 'names', 'words', 'stands', 'text', 'lacks')

    def __init__(self, file, name):
        self.file, self.name = file, name
        self.names, self.words, self.stands, self.text, self.lacks = set(), set(), [], '', None


def own(node):
    """(names, words, stand-ins, names asked of self) of one function."""
    names, words, stands, of_self = set(), set(), [], set()
    for each in ast.walk(node):
        if isinstance(each, ast.Name) and isinstance(each.ctx, ast.Load):
            names.add(each.id)
        elif isinstance(each, ast.Attribute):
            names |= {'.' + each.attr, each.attr}
            if isinstance(each.value, ast.Name) and each.value.id in ('self', 'cls'):
                of_self.add(each.attr)
        elif isinstance(each, ast.Constant) and isinstance(each.value, str):
            words.add(each.value)
        elif isinstance(each, ast.Call):
            called = each.func.attr if isinstance(each.func, ast.Attribute) else getattr(each.func, 'id', '')
            if called in ('SimpleNamespace', 'Mock', 'MagicMock'):
                stands.append(frozenset(word.arg for word in each.keywords if word.arg))
    return names, words, stands, of_self


def fields_of(node):
    """What an object of a small class of a test file has."""
    found = {n.target.id for n in node.body if isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name)}
    found |= {t.id for n in node.body if isinstance(n, ast.Assign) for t in n.targets if isinstance(t, ast.Name)}
    found |= {n.name for n in node.body if isinstance(n, FUNCTIONS)}
    return found | {n.attr for f in node.body if isinstance(f, FUNCTIONS) for n in ast.walk(f)
                    if isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Store)
                    and isinstance(n.value, ast.Name) and n.value.id == 'self'}


def units_of(item):
    file, text = item
    tree = parse(text)
    module, classes, tests = {}, {}, []
    for node in tree.body:
        if isinstance(node, FUNCTIONS):
            module[node.name] = own(node)
        elif isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    module[target.id] = own(node.value)
        elif isinstance(node, ast.ClassDef):
            methods = {n.name: n for n in node.body if isinstance(n, FUNCTIONS)}
            bases = [getattr(base, 'id', getattr(base, 'attr', '')) for base in node.bases]
            classes[node.name] = {name: own(n) for name, n in methods.items() if not name.startswith('test')}, bases
            held = [n for name, n in methods.items() if name.startswith('test')]
            tests += [(node.name, n) for n in held]
            if not held and not any('Case' in base for base in bases) and len(fields_of(node)) >= 3:
                module[node.name] = (set(), set(), [frozenset(fields_of(node))], set())

    def helper(case, name):
        """A method of the case, or of a base of it in this file."""
        seen, waiting = set(), [case]
        while waiting:
            here = waiting.pop(0)
            if here in classes and here not in seen:
                seen.add(here)
                methods, bases = classes[here]
                if name in methods:
                    return methods[name]
                waiting += bases
        return None

    taken = {a.asname or a.name for n in tree.body if isinstance(n, ast.ImportFrom) for a in n.names}
    found = []
    for case, node in tests:
        unit = Unit(file, f'{case}.{node.name}')
        unit.text = ast.dump(node)
        waiting, done = [own(node), helper(case, 'setUp')], set()
        while waiting:
            each = waiting.pop()
            if each is None:
                continue
            names, words, stands, of_self = each
            unit.names |= names
            unit.words |= words
            unit.stands += stands
            for name in of_self:
                if ('self', name) not in done:
                    done.add(('self', name))
                    waiting.append(helper(case, name))
            for name in names:
                if name not in done:
                    done.add(name)
                    waiting.append(module.get(name))
        # A bare name counts where the file imports it; else it is a variable of the test's own.
        unit.names = {name for name in unit.names if '.' + name in unit.names or name in taken}
        found.append(unit)
    return found


def match(units, change, defined, everything, texts):
    """{unit: {kind: reason}}."""
    found = {}
    holds = {}  # a test's words -> why, or None
    removed = list(change.words)
    plain = set(removed)

    def lost(word):
        if word not in holds:
            text, why = normal(word), None
            stripped = text.strip()
            if len(stripped) >= 4 and re.search('[A-Za-z]{3}', stripped):
                part = len(stripped) >= 8 and (' ' in stripped)
                hit = text in plain or part and next((each for each in removed if text in each), None)
                if hit and not any(text in each for each in everything()):
                    why = f'the source no longer says {word[:70]!r}'
            holds[word] = why
        return holds[word]

    fewer = {}

    def said_less(word, file):
        """A word of several that a changed file says in fewer places than it did, for a test that is about that file."""
        text = normal(word)
        if len(text.strip()) < 8 or ' ' not in text.strip():
            return None
        for path, before, went, came, about in change.files:
            key = text, path
            if key not in fewer:
                fewer[key] = any(text in each for each in went) and sum(text in each for each in before) > sum(text in each for each in came)
            if fewer[key]:
                if (path, file) not in related:
                    related[path, file] = bool(about.search(texts.get(file, '')))
                if related[path, file]:
                    return f'{path} says {word[:70]!r} in fewer places'
        return None

    related = {}

    def near(unit, name, why):
        """Whether a name many things have is meant: the test also names the module or the class it is in."""
        if defined.get(name, 1) <= 2:
            return True
        path, _, rest = why.partition(': ')
        owner = rest.split(' ')[0].rpartition('.')[0].split('.')[0]
        return (owner or pathlib.Path(path).stem) in unit.names

    for unit in units:
        why = set()
        for word in unit.words:
            reason = lost(word) or said_less(word, unit.file)
            if reason:
                why.add(('words', reason))
        for kind, table in (('signature', change.signature), ('constant', change.constant), ('body', change.body)):
            for name in unit.names & table.keys():
                if not name.startswith('__') and near(unit, name, table[name]):
                    why.add((kind, table[name]))
        for new_name, others, reason in change.stand_ins:
            lacks = next((stand for stand in unit.stands if new_name not in stand and len(stand & others) >= 3), None)
            if lacks:
                why.add(('stand-in', reason))
                unit.lacks = lacks
        for name in unit.names & change.widget.keys():
            if defined.get('.' + name, 0) <= 1 and len(name) > 5:
                why |= {('widget', reason) for reason in change.widget[name]}
        if why:
            found[unit] = why
    return found


# The versions of the files.

def in_commit(commit, folder):
    data = git('archive', commit, folder, text=False)
    with tarfile.open(fileobj=io.BytesIO(data)) as tar:
        return {each.name: tar.extractfile(each).read().decode('utf-8', 'replace')
                for each in tar if each.isfile() and each.name.endswith('.py')}


def map_of(commit=None):
    """The text of the tree's map, or of a commit's; None where there is none yet."""
    if commit is None:
        path = ROOT / 'tools' / 'sides-map.txt'
        return path.read_text('utf-8') if path.is_file() else None
    try:
        return git('show', f'{commit}:tools/sides-map.txt')
    except subprocess.CalledProcessError:
        return None


def in_tree(folder):
    return {str(path.relative_to(ROOT)): path.read_text('utf-8', 'replace') for path in (ROOT / folder).rglob('*.py')}


def main():
    ask = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ask.add_argument('range', nargs='?', help='A..B, or one commit')
    ask.add_argument('--keep', metavar='NAME')
    ask.add_argument('--since', metavar='NAME')
    ask.add_argument('--most', type=int, default=60, help='how many tests to name for running (60)')
    ask.add_argument('--all', action='store_true', help='with every reason')
    args = ask.parse_args()
    for name in (args.keep, args.since):
        if name and not re.fullmatch(r'[\w.-]+', name):
            ask.error('a name is letters, figures, - and _')
    kept = WORK / 'kept'
    if args.keep:
        target = kept / args.keep
        if target.exists():
            shutil.rmtree(target)
        for folder in ('src', 'tests'):
            for path, text in in_tree(folder).items():
                (target / path).parent.mkdir(parents=True, exist_ok=True)
                (target / path).write_text(text, 'utf-8')
        for older in sorted(kept.iterdir(), key=lambda each: each.stat().st_mtime, reverse=True)[KEPT:]:
            shutil.rmtree(older)
        os.utime(target)
        print(f'kept the tree as {args.keep}: after the mends run touching_tests.py --since {args.keep}')
        return 0
    known = None
    if args.range:
        first, _, last = args.range.partition('..')
        first, last = (first, last) if last else (f'{first}~1', first)
        old, new, known = in_commit(first, 'src'), in_commit(last, 'src'), map_of(last)
        old_tests, tests = in_commit(first, 'tests'), in_commit(last, 'tests')
    else:
        new, tests, known = in_tree('src'), in_tree('tests'), map_of()
        if args.since:
            base = kept / args.since
            if not base.is_dir():
                ask.error(f'nothing is kept as {args.since}')
            old, old_tests = ({str(p.relative_to(base)): p.read_text('utf-8') for p in (base / folder).rglob('*.py')}
                              for folder in ('src', 'tests'))
        else:
            old, old_tests = in_commit('HEAD', 'src'), in_commit('HEAD', 'tests')
    return report(old, new, old_tests, tests, max(args.most, 0), args.all, known)


def report(old, new, old_tests, tests, most=60, every=False, known=None):
    """Print what to run, from {path: text} of the source and of the tests, before and now."""
    moved = places(old, new, known)
    old = {moved.get(path, path): text for path, text in old.items()}
    if moved:
        print(f'{len(moved)} source files have moved, and are compared with what they were.')
    files = {path: (old.get(path, ''), new.get(path, '')) for path in old.keys() | new.keys() if old.get(path) != new.get(path)}
    if not files:
        print('No Python file under src/ changed.')
        return 0
    change = Change(files, moved)
    defined = collections.Counter()
    for text in new.values():
        defined.update(re.findall(r'^\s*(?:async )?def (\w+)', text, re.M))
        defined.update({'.' + name for name in re.findall(r'self\.(\w+) = ', text)})
    memory = []

    def everything():
        if not memory:
            memory.append(set().union(*(said(parse(text)) for text in new.values())))
        return memory[0]

    with multiprocessing.Pool(3) as pool:
        loaded = pool.map(units_of, [(pathlib.Path(p).stem, t) for p, t in tests.items() if '/test_' in p], chunksize=8)
    units = [unit for each in loaded for unit in each]
    was = {}
    for path in {p for p in tests if tests[p] != old_tests.get(p)} & old_tests.keys():
        was.update({(u.file, u.name): turned(u.text, moved) for u in units_of((pathlib.Path(path).stem, old_tests[path]))})
    changed_files = {pathlib.Path(p).stem for p in tests if tests[p] != old_tests.get(p)}
    found = match(units, change, defined, everything, {pathlib.Path(p).stem: t for p, t in tests.items()})
    # Each test by its best reason: the strongest kind, then the one fewest tests have.
    order = {kind: n for n, kind in enumerate((*STRONG, 'body', 'widget'))}
    common = collections.Counter(reason for why in found.values() for reason in why)
    strong, weak = [], []
    for unit, why in found.items():
        mine = unit.file in changed_files and was.get((unit.file, unit.name)) != unit.text
        if mine:  # it was written or changed with the source, and run then: only what can have broken it since
            why = {each for each in why if each[0] in STRONG and each[0] != 'constant'}
        if why:
            kind, reason = min(why, key=lambda each: (each[0] not in STRONG, common[each] if each[0] not in STRONG else order[each[0]],
                                                      common[each], each))
            (strong if kind in STRONG else weak).append((unit, kind, reason))
    # Tests of one file that lean on the same thing break together, so SAMPLE of them show it. Of the weaker kinds, those of a change that few tests name come first: they tell the most.
    strong.sort(key=lambda each: (order[each[1]], common[each[1:]], each[0].file, each[0].name))
    weak.sort(key=lambda each: (common[each[1:]], each[0].file, each[0].name))
    taken, run, left = collections.Counter(), [], []
    for each in strong + weak:
        unit, kind, reason = each
        group = unit.file, kind, reason, unit.lacks
        taken[group] += 1
        full = taken[group] > SAMPLE or kind not in STRONG and common[kind, reason] > RARE
        (left if full or len(run) >= most else run).append(each)
    print(f'{len(files)} source files changed; {len(strong)} tests likely broken, {len(weak)} more name what changed.')
    if not run:
        print('Nothing to run by name.')
    if run:
        globs = ' '.join(sorted({f'{unit.file}.py' for unit, _kind, _reason in run}))
        names = ' '.join(sorted(f'{unit.file}.{unit.name}' for unit, _kind, _reason in run))
        print(f"\n# Run these {len(run)}, once. N is your display.\n{TOOLS}/run-tests.sh N '{globs}' \\\n  '{names}'")
    print('\n# Why')
    reasons = collections.defaultdict(list)
    for unit, kind, reason in run:
        reasons[kind, reason].append(f'{unit.file}.{unit.name}')
    for (kind, reason), names in reasons.items():
        shown = names if every else names[:3]
        print(f"{kind}: {reason}\n    {', '.join(shown)}{f' and {len(names) - len(shown)} more' if len(names) > len(shown) else ''}")
    if left:
        count = collections.Counter(unit.file for unit, _kind, _reason in left)
        print(f'\n# Left to CI: {len(left)} tests in ' + ', '.join(f'{file} ({n})' for file, n in count.most_common(25))
              + (f' and {len(count) - 25} more files' if len(count) > 25 else ''))
    return 0


if __name__ == '__main__':
    sys.exit(main())
