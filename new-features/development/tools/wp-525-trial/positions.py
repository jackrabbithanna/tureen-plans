"""Which item a row of a list shows, by the position GTK gives to AT-SPI, beside what the fixture itself says. See README.md."""
import json
from pathlib import Path
import shutil
import tempfile
import time

from lib import Desk, HERE, show

# Runs inside the sandbox. Its answer is short, since the helper keeps the last 300 characters alone.
PROBE = """import json, gi
gi.require_version('Atspi', '2.0')
from gi.repository import Atspi

def walk(node, parent=None, depth=0):
    if node is None or depth > 30:
        return
    yield node, parent
    for i in range(node.get_child_count()):
        yield from walk(node.get_child_at_index(i), node, depth + 1)

Atspi.init()
desktop = Atspi.get_desktop(0)
rows, slot = [], None
for i in range(desktop.get_child_count()):
    for node, parent in walk(desktop.get_child_at_index(i)):
        if node.get_role_name() == 'list item':
            rows.append(node.get_attributes().get('posinset'))
        if node.get_accessible_id() == 'slot_3':
            found = parent.get_attributes()
            slot = [found.get('posinset'), found.get('setsize')]
truth = json.load(open('/tmp/desk/bound.json'))['position']
print(json.dumps(dict(fixture_from_zero=truth, row_of_slot_3=slot, rows=[rows[0], rows[-1]] if rows else None)))"""


def main():
    with tempfile.TemporaryDirectory(prefix='positions-') as folder:
        fixture = shutil.copy(Path(HERE) / 'rows.py', folder)
        desk = Desk('Positions', folder, app=['/usr/bin/python3', '-I', '-B', fixture], life=60)

        def look(label):
            answer = desk.ask('tool', argv=['/usr/bin/python3', '-I', '-c', PROBE])
            show(label, json.loads(answer['out']) if answer.get('code') == 0 else answer)

        try:
            ready = desk.stage('ready')
            if not ready or ready['stage'] != 'ready':
                raise RuntimeError(f'Not ready: {ready}')
            time.sleep(.5)
            look('before')
            for key, label in ((63, 'after a jump to item 512'), (65, 'at the item slot_3 shows now')):  # F5, F7
                desk.ask('key', codes=[key])
                time.sleep(1)
                look(label)
        finally:
            show('end', desk.stop())


if __name__ == '__main__':
    main()
