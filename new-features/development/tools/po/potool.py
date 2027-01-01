"""Edit gettext catalogs entry by entry (by hand-kept layout): parse into blocks, find by msgid."""
import re


def unquote(lines):
    out = []
    for line in lines:
        m = re.match(r'^(?:msgid |msgstr |msgctxt )?"(.*)"$', line)
        if m:
            out.append(m.group(1))
    return ''.join(out).encode('utf-8').decode('unicode_escape').encode('latin-1').decode('utf-8') if False else ''.join(out)


def parse(text):
    blocks = text.split('\n\n')
    return blocks


def field(block, name):
    lines = block.split('\n')
    collecting, got = False, []
    for line in lines:
        if line.startswith(name + ' '):
            collecting = True
            got.append(line[len(name) + 1:])
            continue
        if collecting:
            if line.startswith('"'):
                got.append(line)
            else:
                break
    if not got:
        return None
    return ''.join(re.match(r'^"(.*)"$', piece).group(1) for piece in got)


def msgid(block):
    if '\nmsgctxt ' in '\n' + block:
        return None
    return field(block, 'msgid')


def find(blocks, wanted):
    return [i for i, b in enumerate(blocks) if msgid(b) == wanted]
