"""Read every type hint of every headless module under src as Python 3.11 does, at once: Python 3.14 reads a hint
only when asked, so a hint that cannot be worked out passes here and fails the core job. Prints `hints n, failing m`."""
import annotationlib, importlib, inspect, os, sys
for m in ('Gtk', 'Adw', 'Gdk', 'GtkSource', 'Pango'):
    sys.modules['gi.repository.' + m] = None
sys.path[:0] = ['.']
names = []
for top, folders, files in os.walk('src'):
    folders[:] = sorted(f for f in folders if f != '__pycache__')
    names += [os.path.join(top, f)[:-3].replace(os.sep, '.') for f in sorted(files) if f.endswith('.py')]
names = [n[:-9] if n.endswith('.__init__') else n for n in names]
hints = bad = skipped = 0
for name in names:
    try:
        module = importlib.import_module(name)
    except BaseException:
        skipped += 1
        continue
    things = [module]
    for value in vars(module).values():
        if getattr(value, '__module__', None) != name:
            continue
        if not (inspect.isclass(value) or inspect.isfunction(value)):
            continue
        things.append(value)
        if inspect.isclass(value):
            things += [v for v in vars(value).values() if inspect.isfunction(v)]
            things += [v.__func__ for v in vars(value).values() if isinstance(v, (staticmethod, classmethod))]
            things += [f for v in vars(value).values() if isinstance(v, property) for f in (v.fget, v.fset) if f]
    for thing in things:
        try:
            hints += len(annotationlib.get_annotations(thing, format=annotationlib.Format.VALUE))
        except BaseException as error:
            bad += 1
            print(f'HINT FAILS: {name}: {getattr(thing, "__qualname__", thing)}: {type(error).__name__}: {error}')
print(f'modules {len(names)}, not loaded without GTK {skipped}, hints {hints}, failing {bad}')
