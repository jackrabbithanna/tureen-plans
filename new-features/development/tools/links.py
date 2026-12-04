"""Check relative Markdown links and their anchors (GitHub's slugs, and <a id/name>) in the given folders."""
import os, re, sys, unicodedata
from urllib.parse import unquote

LINK = re.compile(r'(?<!\!)\[(?:[^\[\]]|\[[^\]]*\])*\]\(\s*<?([^)\s>]+)>?(?:\s+"[^"]*")?\s*\)|!\[[^\]]*\]\(\s*<?([^)\s>]+)>?')
REFDEF = re.compile(r'^\s*\[[^\]]+\]:\s*(\S+)', re.M)
FENCE = re.compile(r'^(```|~~~)')

def slug(text):
    text = re.sub(r'<[^>]+>', '', text)
    text = re.sub(r'!?\[([^\]]*)\]\([^)]*\)', r'\1', text)
    text = text.replace('`', '').strip().lower()
    out = []
    for ch in text:
        cat = unicodedata.category(ch)
        if ch in ' -':
            out.append('-' if ch == ' ' else ch)
        elif ch == '_' or cat[0] in 'LN' or cat == 'Mn':
            out.append(ch)
    return ''.join(out)

def strip_code(lines):
    inside = False
    for line in lines:
        if FENCE.match(line.lstrip()):
            inside = not inside
            yield ''
            continue
        yield '' if inside else line

cache = {}
def anchors(path):
    if path in cache:
        return cache[path]
    found, seen = set(), {}
    with open(path, encoding='utf-8') as f:
        lines = list(strip_code(f.read().splitlines()))
    for line in lines:
        m = re.match(r'^(#{1,6})\s+(.*?)\s*#*\s*$', line)
        if m:
            base = slug(m.group(2))
            n = seen.get(base, 0)
            found.add(base if n == 0 else f'{base}-{n}')
            seen[base] = n + 1
        for a in re.finditer(r'<a\s+(?:id|name)="([^"]+)"', line):
            found.add(a.group(1))
    cache[path] = found
    return found

bad = 0
checked = 0
for root in sys.argv[1:]:
    for dirpath, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in ('__pycache__',)]
        for name in sorted(files):
            if not name.endswith('.md'):
                continue
            path = os.path.join(dirpath, name)
            with open(path, encoding='utf-8') as f:
                text = f.read()
            for number, line in enumerate(strip_code(text.splitlines()), 1):
                line = re.sub(r'`[^`]*`', '', line)
                targets = [a or b for a, b in LINK.findall(line)] + REFDEF.findall(line)
                for target in targets:
                    if re.match(r'^[a-z][a-z0-9+.-]*:', target) or target.startswith('//'):
                        continue
                    checked += 1
                    file_part, _hash, anchor = target.partition('#')
                    dest = path if not file_part else os.path.normpath(os.path.join(dirpath, unquote(file_part)))
                    if not os.path.exists(dest):
                        print(f'{path}:{number}: missing file {target}'); bad += 1; continue
                    if anchor and dest.endswith('.md') and unquote(anchor) not in anchors(dest):
                        print(f'{path}:{number}: missing anchor {target}'); bad += 1
print(f'{checked} links checked, {bad} broken')
