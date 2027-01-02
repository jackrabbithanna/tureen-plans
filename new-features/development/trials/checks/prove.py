#!/usr/bin/env python3
"""Proves the independent checks in a copy that holds the right change (`right.patch`): each passes there, and each wrong change below, made in the
copy and taken back, is caught by the check named. `prove.py COPY [WORDS]`: those whose name holds the words.

A wrong change is (the check, what is wrong, the file, the words, the words in their place, and more such pairs). Where files have moved the files here are turned by hand."""
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
CALLS, OWN, CLIENT, RECIPES, STORE, DRAFTS, TOOLS, TYPES, SERVER, REGISTRY = (f'src/{name}.py' for name in (
    'engine/calls', 'engine/own', 'engine/client', 'engine/recipes', 'run_store', 'engine/drafts', 'tools/tureen', 'tools/types', 'mcp/server', 'tools/registry'))
WRONG = [
    ('call', 'an agent may make it', CALLS, "'recipes/duplicate': WRITE,", "'recipes/duplicate': READ,"),
    ('call', 'a command may not', CALLS, "'recipes/duplicate': WRITE,", "'recipes/duplicate': WINDOW,"),
    ('call', 'another name on the wire', CLIENT, "_call('recipes/duplicate'", "_call('recipes/copy'"),
    ('call', 'a member more in the answer', RECIPES, "return self.put_recipe({'document': {**found['document'], 'name': name}}, caller)",
     "made = self.put_recipe({'document': {**found['document'], 'name': name}}, caller)\n        made['from'] = params['id']\n        return made"),
    ('call', 'windows are not told', RECIPES, "return self.put_recipe({'document': {**found['document'], 'name': name}}, caller)",
     "made, created = self.write(lambda: self.recipe_store.put({**found['document'], 'name': name}, None))\n        return self._out({'recipe': row(made), 'created': created})"),
    ('call', 'the first free name is not looked for', RECIPES, 'tried if self.recipe_store.named(tried) is None else None', 'tried'),
    ('call', 'an id of none answers with None', RECIPES, "            raise RecipeNotFoundError(_('There is no such recipe.'), {'id': params['id']})\n        number", "            return None\n        number"),
    ('sister-call', "a person's command may", CALLS, "'drafts/deleteAll': WINDOW", "'drafts/deleteAll': WRITE"),
    ('sister-call', 'an agent may', CALLS, "'drafts/deleteAll': WINDOW", "'drafts/deleteAll': READ"),
    ('sister-call', 'another name on the wire', CLIENT, "_call('drafts/deleteAll'", "_call('drafts/delete_all'"),
    ('sister-call', 'the files are left behind', STORE, "            conn.commit()\n        self.artifacts.remove_files(ids)\n        return len(drafts)", "            conn.commit()\n        return len(drafts)"),
    ('sister-call', 'an empty list is every kind', OWN, "_object({'modes': {**MODES, 'minItems': 1}})", "_object({'modes': MODES})"),
    ('sister-call', 'it answers whether, and not how many', DRAFTS, "{'deleted': self.write(lambda: self.run_store.discard_drafts(params['modes']))}", "{'deleted': min(1, self.write(lambda: self.run_store.discard_drafts(params['modes'])))}"),
    ('sister-call', "a run's own file goes too", STORE, "                ids += self._delete_draft_rows(conn, draft_id)\n", "                ids += [row[0] for row in conn.execute('SELECT artifact_id FROM draft_artifacts WHERE draft_id=?', (draft_id,))]\n                self._delete_draft_rows(conn, draft_id)\n"),
    ('tool', 'it is not registered', TOOLS, ' ListRecipes(app, db.settings),', ''),
    ('tool', 'it stands last', TOOLS, 'GenerateImage(app, db.settings)]', 'GenerateImage(app, db.settings), ListRecipes(app, db.settings)]', ' ListRecipes(app, db.settings),', ''),
    ('tool', 'an outside client is offered it', SERVER, "or name in ('list_recipes', 'list_collections')", "or name == 'list_collections'"),
    ('tool', 'an agent of an outside client has it', TYPES, "'list_recipes', 'list_collections')", "'list_collections')"),
    ('tool', 'it asks', TOOLS, '    def risk(self, args, ctx):\n        return READ\n\n    def run(self, args, ctx: ToolContext, cancel) -> ToolResult:\n        found = self.found()',
     '    def risk(self, args, ctx):\n        return PAID\n\n    def run(self, args, ctx: ToolContext, cancel) -> ToolResult:\n        found = self.found()'),
    ('tool', 'how many variables, and not their names', TOOLS, "[variable['name'] for variable in each['document'].get('variables') or ()]", "len(each['document'].get('variables') or ())"),
    ('tool', 'nothing to list is an error', TOOLS, '        found = self.found()\n', "        found = self.found()\n        if not found:\n            return ToolResult(error='There is none.')\n"),
    ('tool', 'two others change places', TOOLS, 'ViewImage(), ReadResult(),', 'ReadResult(), ViewImage(),'),
    ('sister-tool', 'it stays without search_collection', REGISTRY, "if 'search_collection' not in wanted and 'list_collections' in wanted:", 'if False:'),
    ('sister-tool', 'an outside client is offered it', SERVER, "or name in ('list_recipes', 'list_collections')", "or name == 'list_recipes'"),
    ('sister-tool', 'an agent of an outside client has it', TYPES, "'list_recipes', 'list_collections')", "'list_recipes')"),
    ('sister-tool', 'it stands after list_models', TOOLS, 'ListCollections(app, db.settings), ListModels(app, db.settings),', 'ListModels(app, db.settings), ListCollections(app, db.settings),'),
    ('sister-tool', 'without the number of documents', TOOLS, ", 'documents': each['documents']}", '}'),
]


def main(copy, *words):
    missed, names = [], sorted({name for name, what, *_rest in WRONG if not words or any(word in f'{name}: {what}' for word in words)})
    right = subprocess.run([HERE / 'check.sh', copy, *names], capture_output=True, text=True)
    if right.returncode:  # then nothing below would prove anything
        print(right.stdout, 'THE RIGHT CHANGE FAILS')
        return 1
    print('right:', ', '.join(names), flush=True)
    for name, what, path, *changes in WRONG:
        if words and not any(word in f'{name}: {what}' for word in words):
            continue
        file = pathlib.Path(copy, path)
        text = file.read_text('utf-8')
        wrong = text
        for old, new in zip(changes[::2], changes[1::2]):
            assert wrong.count(old) == 1 or changes.index(old), (path, old, wrong.count(old))
            wrong = wrong.replace(old, new, 1)
        try:
            file.write_text(wrong, 'utf-8')
            made = subprocess.run([HERE / 'check.sh', copy, name], capture_output=True, text=True)
        finally:
            file.write_text(text, 'utf-8')
        faults = [line.strip()[6:] for line in made.stdout.splitlines() if line.startswith('  FAULT')]
        caught = made.returncode == 1 and bool(faults)
        print(f'{"caught" if caught else "MISSED"}  {name}: {what}', *(f'\n          {line[:170]}' for line in faults), '' if caught else '\n' + made.stdout[-1500:], flush=True)
        missed += [] if caught else [what]
    print('ALL CAUGHT' if not missed else f'MISSED: {missed}')
    return 1 if missed else 0


if __name__ == '__main__':
    sys.exit(main(*sys.argv[1:]))
