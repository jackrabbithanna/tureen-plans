#!/usr/bin/env python3
"""D16, part A: one case of drawing a replayed session in GTK 4. A toy, not the app.

    python3 gtk_bench.py APPROACH TURNS [--anchor end|up] [--labels default|width_chars]

APPROACH is one of
    listview        Gtk.ListView over a Gio.ListStore, every row in the store at once
    box             one widget per row in a Gtk.Box, all rows made before the window is shown
    box_chunked     the Box, newest 30 turns first, the rest prepended in idle chunks
    listview_paged  the ListView, newest 30 turns first, older pages spliced in at the top

--anchor says where the view is while older pages arrive: at the end, or 300 px
above it. --labels width_chars gives each label `width-chars` of 20, which changes
how GTK finds a wrapping label's smallest width and nothing about how it is drawn.

Broadway with no browser attached paints the first frame at once and then one
frame a second. So only times up to the first frame are wall-clock times. After
that the script counts the work done inside each frame (from the frame clock's
`before-paint` to its `after-paint`) and loads one page of older turns per frame.

It prints one JSON object and exits. It must be given a display of its own
(GDK_BACKEND=broadway BROADWAY_DISPLAY=:NN); it refuses to run otherwise.
It ends by itself: when the measurement is done, or at a deadline (a GLib
timeout, and an alarm it sets for itself). It signals no other process.
"""
import json
import os
import random
import signal
import sys
import time

PROCESS_START = time.perf_counter()
DEADLINE_SECONDS = 400
PAGE_TURNS = 30
SETTLE_FRAMES = 2
WORDS = ('the of and to in is that it was for on are as with his they at be this from have or '
         'one had by word but not what all were we when your can said there use an each which '
         'she do how their if will up other about out many then them these so some her would '
         'make like him into time has look two more write go see number no way could people '
         'scattered sunlight molecule wavelength atmosphere because shorter longer horizon').split()


def words(rng, low, high):
    want, out, size = rng.randint(low, high), [], 0
    while size < want:
        word = rng.choice(WORDS)
        out.append(word)
        size += len(word) + 1
    return ' '.join(out)


def markdownish(rng, low, high):
    """Text of D13's length, broken into paragraphs, a list or a code block now and then."""
    want, parts, size = rng.randint(low, high), [], 0
    while size < want:
        roll = rng.random()
        if roll < 0.15:
            part = '\n'.join('- ' + words(rng, 20, 80) for _ in range(rng.randint(2, 4)))
        elif roll < 0.25:
            part = '```\n' + '\n'.join(words(rng, 20, 60) for _ in range(rng.randint(2, 5))) + '\n```'
        elif roll < 0.35:
            part = '## ' + words(rng, 10, 40)
        else:
            part = words(rng, 80, 500)
        parts.append(part)
        size += len(part) + 2
    return '\n\n'.join(parts)[:max(want, 20)]


def make_turns(count):
    """Turns shaped like D13's: a question, a reply, and for about one in four a tool card."""
    rng = random.Random(16)
    turns = []
    for number in range(1, count + 1):
        rows = [('user', number, words(rng, 40, 300))]
        if rng.random() < 0.25:
            rows.append(('assistant', number, words(rng, 0, 120)))
            rows.append(('tool', number, 'search_collection(' + words(rng, 20, 80) + ')\n' + words(rng, 500, 4000)))
        rows.append(('assistant', number, markdownish(rng, 200, 3000)))
        turns.append(rows)
    return turns


def status(field):
    with open('/proc/self/status') as handle:
        for line in handle:
            if line.startswith(field + ':'):
                return int(line.split()[1]) / 1024  # MB
    return None


def main():
    approach, count = sys.argv[1], int(sys.argv[2])
    option = lambda name, default: sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default
    anchor_mode, label_mode = option('--anchor', 'end'), option('--labels', 'default')
    if os.environ.get('GDK_BACKEND') != 'broadway' or not os.environ.get('BROADWAY_DISPLAY'):
        sys.exit('refusing to run without GDK_BACKEND=broadway and BROADWAY_DISPLAY')
    signal.alarm(DEADLINE_SECONDS + 30)  # this process's own alarm, should the main loop hang

    import gi
    gi.require_version('Gtk', '4.0')
    gi.require_version('Graphene', '1.0')
    from gi.repository import Gio, GLib, GObject, Graphene, Gtk
    Gtk.init()
    imported = time.perf_counter()

    turns = make_turns(count)
    all_rows = [row for turn in turns for row in turn]
    paged = approach in ('box_chunked', 'listview_paged')
    list_mode = approach.startswith('listview')
    result = {'part': 'A', 'approach': approach, 'turns': count, 'anchor': anchor_mode, 'labels': label_mode,
              'rows': len(all_rows), 'chars': sum(len(row[2]) for row in all_rows),
              'gtk': f'{Gtk.get_major_version()}.{Gtk.get_minor_version()}.{Gtk.get_micro_version()}',
              'import_and_init_ms': round((imported - PROCESS_START) * 1000, 1),
              'rss_before_mb': round(status('VmRSS'), 1), 'finished': False}
    loop = GLib.MainLoop()

    class Row(GObject.Object):
        def __init__(self, kind, turn, text):
            super().__init__()
            self.kind, self.turn, self.text = kind, turn, text

    def build_row():
        """The widgets of a row: a small heading, and a wrapping, selectable label."""
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        box.set_margin_top(6)
        box.set_margin_bottom(6)
        box.set_margin_start(12)
        box.set_margin_end(12)
        head = Gtk.Label(xalign=0)
        head.add_css_class('caption-heading')
        body = Gtk.Label(xalign=0, wrap=True, selectable=True)
        body.set_wrap_mode(2)  # Pango.WrapMode.WORD_CHAR
        body.set_hexpand(True)
        if label_mode == 'width_chars':
            body.set_width_chars(20)
        box.append(head)
        box.append(body)
        box.head, box.body = head, body
        return box

    def fill_row(box, kind, turn, text):
        box.head.set_text(f'{kind} · turn {turn}')
        if kind == 'tool':
            box.add_css_class('card')
            box.body.set_lines(4)
            box.body.set_ellipsize(3)  # Pango.EllipsizeMode.END
        else:
            box.remove_css_class('card')
            box.body.set_lines(-1)
            box.body.set_ellipsize(0)
        box.body.set_text(text)

    window = Gtk.Window(title='d16')
    window.set_default_size(900, 700)
    scroller = Gtk.ScrolledWindow()
    scroller.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
    window.set_child(scroller)
    adjustment = scroller.get_vadjustment()
    state = {'end_by_adjustment': 0, 'frames': 0, 'first': None, 'end_frame': None, 'work_to_end': 0.0, 'loading': False, 'loaded': False,
             'pending': turns[:-PAGE_TURNS] if paged else [], 'anchor': None, 'anchor_y': None, 'drift': 0.0,
             'last_y': None, 'lost': 0, 'frame_start': None, 'load_frames': [], 'settled': 0, 'moved': False,
             'upper_at_first': None}
    bound = {}  # ListView only: item -> the row widget showing it now

    def row_y(widget):
        if widget is None or not widget.get_mapped():
            return None
        ok, point = widget.compute_point(scroller, Graphene.Point())
        return point.y if ok else None

    def at_end():
        """The adjustment is at its end, and the last row really is drawn at the bottom of the view."""
        page = adjustment.get_page_size()
        if adjustment.get_upper() <= page or adjustment.get_value() + page < adjustment.get_upper() - 1.0:
            return False
        last = bound.get(store.get_item(store.get_n_items() - 1)) if list_mode else widgets[newest]
        y = row_y(last)
        return y is not None and 0 < y + last.get_height() <= page + 1.0

    # ---- build the view: this is where the clock starts ------------------------------------
    T0 = time.perf_counter()
    first_turns = turns[-PAGE_TURNS:] if paged else turns
    if list_mode:
        store = Gio.ListStore(item_type=Row)
        factory = Gtk.SignalListItemFactory()
        counts = {'setup': 0, 'bind': 0}

        def on_setup(_factory, item):
            counts['setup'] += 1
            item.set_child(build_row())

        def on_bind(_factory, item):
            counts['bind'] += 1
            row = item.get_item()
            fill_row(item.get_child(), row.kind, row.turn, row.text)
            bound[row] = item.get_child()

        def on_unbind(_factory, item):
            bound.pop(item.get_item(), None)

        factory.connect('setup', on_setup)
        factory.connect('bind', on_bind)
        factory.connect('unbind', on_unbind)
        view = Gtk.ListView(model=Gtk.NoSelection(model=store), factory=factory)
        scroller.set_child(view)
        store.splice(0, 0, [Row(*row) for turn in first_turns for row in turn])
    else:
        content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        scroller.set_child(content)
        widgets = []
        newest = sum(len(turn) for turn in first_turns) - 1  # index of the last row; older rows are appended to this list later
        for turn in first_turns:
            for row in turn:
                widget = build_row()
                fill_row(widget, *row)
                content.append(widget)
                widgets.append(widget)
    built = time.perf_counter()

    def go_to_end():
        if list_mode and state['frames'] <= 1:  # before the first layout, and once after it
            view.scroll_to(store.get_n_items() - 1, Gtk.ListScrollFlags.NONE, None)
        elif list_mode:
            # scroll_to did not get there (it does nothing when the last row is taller than the view; see results.md)
            state['end_by_adjustment'] += 1
            adjustment.set_value(adjustment.get_upper() - adjustment.get_page_size())
        else:
            adjustment.set_value(adjustment.get_upper() - adjustment.get_page_size())
            scroller.get_child().queue_allocate()  # the viewport; see results.md on the first frame

    def on_adjustment_changed(_adjustment):
        # The Box, before any paging: stay at the end as the content gets its height.
        if not list_mode and not state['loading'] and not state['loaded'] and not state['moved']:
            adjustment.set_value(adjustment.get_upper() - adjustment.get_page_size())

    adjustment.connect('changed', on_adjustment_changed)

    def pick_anchor():
        """The lowest row that is in view, to watch while older rows are added above it."""
        page, best = adjustment.get_page_size(), None
        candidates = list(bound.items()) if list_mode else [(w, w) for w in widgets]
        for key, widget in candidates:
            y = row_y(widget)
            if y is not None and y < page and y + widget.get_height() > 0 and (best is None or y > best[1]):
                best = (key, y)
        return best

    def add_page():
        """Add one page of older turns at the top. Runs in the frame's update phase."""
        page, state['pending'] = state['pending'][-PAGE_TURNS:], state['pending'][:-PAGE_TURNS]
        rows = [row for turn in page for row in turn]
        if list_mode:
            store.splice(0, 0, [Row(*row) for row in rows])  # the ListView keeps its own place
            return
        for row in reversed(rows):
            widget = build_row()
            fill_row(widget, *row)
            content.prepend(widget)
            widgets.append(widget)
        # The Box does not keep its place. Ask for the new height now and move the
        # adjustment by what was added, before this frame is laid out.
        height = content.measure(Gtk.Orientation.VERTICAL, content.get_width())[1]
        grown = height - adjustment.get_upper()
        adjustment.configure(adjustment.get_value() + grown, 0, height, adjustment.get_step_increment(),
                             adjustment.get_page_increment(), adjustment.get_page_size())

    def on_tick(_widget, _clock):
        """Update phase of every frame, before layout."""
        if state['frames'] == 0:
            go_to_end()  # asked for before the first layout
        elif state['end_frame'] is None:
            go_to_end()
        elif state['loading'] and state['pending']:
            add_page()
            state['added_this_frame'] = True
        return True

    def before_paint(_clock):
        state['frame_start'] = time.perf_counter()
        state['added_this_frame'] = False

    def after_paint(_clock):
        now = time.perf_counter()
        work = now - (state['frame_start'] or now)
        state['frames'] += 1
        if state['first'] is None:
            state['first'] = now
            state['upper_at_first'] = adjustment.get_upper()
            state['rss_first'] = status('VmRSS')
        elif state['end_frame'] is None:
            state['work_to_end'] += work
        if state['end_frame'] is None:
            if not at_end():
                return
            state['end_frame'] = state['frames']
            state['rss_end'] = status('VmRSS')
            if paged:
                return
        if paged and not state['loaded']:
            if not state['loading']:
                if anchor_mode == 'up' and not state['moved']:
                    state['moved'] = True
                    adjustment.set_value(max(0.0, adjustment.get_value() - 300))
                    return
                found = pick_anchor()
                if found is None:
                    return
                state['anchor'], state['anchor_y'] = found
                state['loading'] = True
                return
            y = row_y(bound.get(state['anchor']) if list_mode else state['anchor'])
            if y is None:
                state['lost'] += 1
            else:
                state['last_y'] = y
                state['drift'] = max(state['drift'], abs(y - state['anchor_y']))
            if state['added_this_frame']:
                state['load_frames'].append(work * 1000)
            if state['pending']:
                return
            state['loaded'], state['loading'] = True, False
        state['settled'] += 1
        if state['settled'] >= SETTLE_FRAMES:
            finish(True)

    def finish(ok):
        ms = lambda value: round(value * 1000, 1)
        result.update(finished=ok, build_ms=ms(built - T0), present_call_ms=ms(presented - built),
                      first_frame_ms=ms(state['first'] - T0) if state['first'] else None,
                      at_end_on_frame=state['end_frame'], end_set_by_adjustment_times=state['end_by_adjustment'], work_after_first_frame_until_at_end_ms=ms(state['work_to_end']),
                      frames=state['frames'], upper_at_first_frame=state['upper_at_first'],
                      upper_final=adjustment.get_upper(), value_final=adjustment.get_value(),
                      page_size=adjustment.get_page_size(), at_end_at_finish=at_end(),
                      rss_first_frame_mb=round(state.get('rss_first') or 0, 1), rss_at_end_mb=round(state.get('rss_end') or 0, 1),
                      rss_final_mb=round(status('VmRSS'), 1), rss_peak_mb=round(status('VmHWM'), 1))
        if state['first'] and state['end_frame']:
            result['at_end_ms'] = round(result['first_frame_ms'] + result['work_after_first_frame_until_at_end_ms'], 1)
        if list_mode:
            result.update(rows_set_up=counts['setup'], binds=counts['bind'], rows_bound_at_finish=len(bound),
                          items_in_store=store.get_n_items())
        else:
            result.update(row_widgets=len(widgets))
        frames = state['load_frames']
        if paged and frames:
            ordered = sorted(frames)
            result.update(pages_loaded=len(frames), pages_left=len(state['pending']) // PAGE_TURNS,
                          load_work_ms=round(sum(frames), 1), load_frame_ms_median=round(ordered[len(ordered) // 2], 1),
                          load_frame_ms_max=round(ordered[-1], 1), load_frame_ms_first=round(frames[0], 1),
                          load_frame_ms_last=round(frames[-1], 1), load_frame_ms=[round(f, 1) for f in frames],
                          anchor_y_start=round(state['anchor_y'], 1), anchor_y_last=round(state['last_y'], 1) if state['last_y'] is not None else None,
                          anchor_drift_max_px=round(state['drift'], 2), anchor_out_of_view_frames=state['lost'])
        print(json.dumps(result), flush=True)
        loop.quit()
        return GLib.SOURCE_REMOVE

    def on_realize(_window):
        clock = window.get_frame_clock()
        clock.connect('before-paint', before_paint)
        clock.connect('after-paint', after_paint)
        window.add_tick_callback(on_tick)  # also keeps the frame clock running

    window.connect('realize', on_realize)
    GLib.timeout_add_seconds(DEADLINE_SECONDS, finish, False)
    window.present()
    presented = time.perf_counter()
    loop.run()
    window.destroy()


if __name__ == '__main__':
    main()
