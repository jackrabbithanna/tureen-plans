"""Show what the 14 catalogues say for some words: show.py 'Allow Once' 'Do Not Run'."""
import pathlib
import sys

from potool import parse, find, field
PO = pathlib.Path(__file__).resolve().parents[5] / 'po'
langs = 'ar de el es fr hi it ja ko pt sw tr uk zh_CN'.split()
wanted = sys.argv[1:]
for lang in langs:
    text = open(PO / f'{lang}.po', encoding='utf-8').read()
    blocks = parse(text)
    out = []
    for w in wanted:
        idx = find(blocks, w)
        out.append(field(blocks[idx[0]], 'msgstr') if idx else '<none>')
    print(lang, ' | '.join(out))
