"""Two successive private desktops for step 28. See README.md for the optional gtk-mcp files."""
import argparse
from pathlib import Path
import shutil
import tempfile

from lib import Desk, HERE, show


def trial(name, folder, argv):
    desk = Desk(name, str(folder), app=argv, life=65)
    try:
        result = desk.stage('complete', seconds=55)
        for line in desk.text().splitlines():
            if line.startswith('Minimum width of the pair:'):
                show(name, line)
        for message in desk.messages:
            show(name, message)
        if not result or result['stage'] != 'complete':
            raise RuntimeError(f'{name} did not finish: {desk.text()[-600:]}')
    finally:
        end = desk.stop()
        show(name + ' end', end)
        if end['left running'] or not desk.run.done.is_set():
            raise RuntimeError('The trial did not stop cleanly')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--gtk-mcp', type=Path, help='folder containing the three files in README.md')
    source = parser.parse_args().gtk_mcp
    with tempfile.TemporaryDirectory(prefix='identity-') as work:
        folder = Path(work) / 'fixture'
        folder.mkdir()
        trial('Editor', folder, ['/usr/bin/gnome-text-editor', '--standalone'])
        shutil.copy(Path(HERE) / 'rows.py', folder)
        app = ['/usr/bin/python3', '-I', '-B', str(folder / 'rows.py')]
        if source:
            for name in ('gtk-mcp', 'libgtk_mcp_agent_capi.so', 'GtkMcp-1.typelib'):
                shutil.copy(source / name, folder)
            app = ['/usr/bin/env', f'LD_LIBRARY_PATH={folder}', f'GI_TYPELIB_PATH={folder}',
                   'GTK_MCP_DIR=/tmp/desk/run/mcp', *app]
        trial('Rows', folder, app)


if __name__ == '__main__':
    main()
