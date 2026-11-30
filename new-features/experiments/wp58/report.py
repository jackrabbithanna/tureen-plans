"""WP-58: the tables of `results.md`, computed from `raw/*.jsonl`. Standard library only; run anywhere.

    python3 report.py > raw/summary.md
"""
import json
import statistics
import sys
from pathlib import Path

RAW = Path(__file__).resolve().parent / 'raw'


def load(name):
    path = RAW / f'{name}.jsonl'
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def ms(values):
    values = sorted(v for v in values if v is not None)
    if not values:
        return 'n=0'
    rank = max(1, -(-95 * len(values) // 100))
    return (f'{statistics.median(values) * 1000:.1f} ({values[0] * 1000:.1f} to {values[-1] * 1000:.1f}; '
            f'p95 {values[rank - 1] * 1000:.1f}; n={len(values)})')


def span(marks, a, b):
    if b not in marks or (a and a not in marks):
        return None
    return marks[b] - (marks[a] if a else 0)


COLD = [('client interpreter start', None, 'client.exec'), ('client imports', 'client.exec', 'client.imported'),
        ('first connect fails, daemon spawned', 'client.imported', 'client.spawn'),
        ('daemon interpreter start', 'client.spawn', 'daemon.exec'),
        ('daemon imports (src.daemon, src.runtime)', 'daemon.exec', 'daemon.imported'),
        ('test scaffolding (not the product)', 'daemon.imported', 'daemon.scaffold'),
        ('locks, log, records', 'daemon.scaffold', 'daemon.store_start'),
        ('store open (Runtime.start)', 'daemon.store_start', 'daemon.store_end'),
        ('to listening', 'daemon.store_end', 'daemon.listening'),
        ('listening to connected (client polls every 50 ms)', 'daemon.listening', 'client.connected'),
        ('initialize', 'client.connected', 'client.initialized'),
        ('first call (sessions/list, limit 1)', 'client.initialized', 'client.answered'),
        ('TOTAL: spawn to answer', None, 'client.answered'), ('spawn to client exit', None, 'client.exit')]
WARM = [('client interpreter start', None, 'client.exec'), ('client imports', 'client.exec', 'client.imported'),
        ('connect', 'client.imported', 'client.connected'), ('initialize', 'client.connected', 'client.initialized'),
        ('first call', 'client.initialized', 'client.answered'), ('TOTAL: spawn to answer', None, 'client.answered'),
        ('spawn to exit', None, 'client.exit')]


def table(rows, cases, columns):
    out = ['| Segment | ' + ' | '.join(columns) + ' |', '| --- |' + ' --- |' * len(columns)]
    for name, a, b in rows:
        out.append(f'| {name} | ' + ' | '.join(ms([span(m, a, b) for m in case]) for case in cases) + ' |')
    return '\n'.join(out)


def window_rows(prefix='window'):
    return [('interpreter start', None, f'{prefix}.exec'), ('gi, Gtk, Adw, resource', f'{prefix}.exec', f'{prefix}.toolkit'),
            ('import src.main', f'{prefix}.toolkit', f'{prefix}.imported'),
            ('to daemon spawned', f'{prefix}.imported', f'{prefix}.spawn'),
            ('daemon interpreter start', f'{prefix}.spawn', 'daemon.exec'),
            ('daemon imports', 'daemon.exec', 'daemon.imported'),
            ('test scaffolding', 'daemon.imported', 'daemon.scaffold'),
            ('store open', 'daemon.store_start', 'daemon.store_end'),
            ('listening to connected', 'daemon.listening', f'{prefix}.connected'),
            ('connected (warm: from imported)', f'{prefix}.imported', f'{prefix}.connected'),
            ('attached (incl. initialize)', f'{prefix}.connected', f'{prefix}.attached'),
            ('directory loaded (hosts/list, collections/list)', f'{prefix}.attached', f'{prefix}.ready'),
            ('TOTAL: spawn to context ready', None, f'{prefix}.ready')]


def main():
    out = []
    cold = load('cold')
    cases = [[r['marks'] for r in cold if r.get('case') == case] for case in ('new', 'existing', 'large')]
    out.append('## (a) Cold: no daemon, a client starts one (ms: median (min to max; p95; n))\n')
    out.append(table(COLD, cases, ['new folder', 'existing, empty', 'large']))
    scaffold = [[span(m, 'client.exec', 'client.answered') for m in case] for case in cases]
    less = [[span(m, None, 'client.answered') - span(m, 'daemon.imported', 'daemon.scaffold') for m in case]
            for case in cases]
    out.append('\n| TOTAL less the scaffolding, run by run | ' + ' | '.join(ms(v) for v in less) + ' |')
    out.append('\nDaemon exit after the client exited (grace 0.5 s): ' + ms(
        [r.get('daemon_exit_after_client_exit_s') for r in cold]))
    warm = load('warm')
    cases = [[r['marks'] for r in warm if r.get('case') == case and 'marks' in r] for case in ('existing', 'large')]
    out.append('\n## (b) Warm: the daemon running\n')
    out.append(table(WARM, cases, ['existing, empty', 'large']))
    win = load('window')
    out.append('\n## (c) The window\'s start path to its context ready\n')
    cases = [[r['marks'] for r in win if r.get('case') == case and 'marks' in r and r.get('rep') is not None]
             for case in ('cold-existing', 'cold-large', 'warm-existing', 'warm-large')]
    out.append(table(window_rows(), cases, ['no daemon, empty', 'no daemon, large', 'daemon running, empty',
                                            'daemon running, large']))
    mem = [json.loads(r['out'])['memory'] for r in win if r.get('out') and r.get('rep') is not None]
    out.append('\nWindow process at context ready, PSS KiB: ' + str(sorted(m['Pss'] for m in mem)[len(mem) // 2])
               + f' median (min {min(m["Pss"] for m in mem)}, max {max(m["Pss"] for m in mem)}, n={len(mem)}); '
               f'RSS median {sorted(m["Rss"] for m in mem)[len(mem) // 2]}')
    cl = [json.loads(r['out'])['memory'] for r in cold + warm if r.get('out') and r['out'].startswith('{')]
    if cl:
        out.append(f'Client process at its answer, PSS KiB: median {sorted(m["Pss"] for m in cl)[len(cl) // 2]} '
                   f'(min {min(m["Pss"] for m in cl)}, max {max(m["Pss"] for m in cl)}, n={len(cl)})')
    calls = load('calls')
    out.append('\n## (d) Per call\n\n| Call | Response bytes | Socket, ms | In process, ms |\n| --- | --- | --- | --- |')
    names = [r['call'] for r in calls if r.get('mode') == 'socket' and 'times_s' in r]
    for name in names:
        sock = next(r for r in calls if r.get('mode') == 'socket' and r.get('call') == name)
        inp = next((r for r in calls if r.get('mode') == 'in process' and r.get('call') == name), None)
        out.append(f"| {name} | {sock.get('bytes', '')} | {ms(sock['times_s'])} | {ms(inp['times_s']) if inp else '-'} |")
    mems = load('memory')
    out.append('\n## (e) Daemon memory, PSS KiB (RSS), median of n\n')
    keys = ['started_1_client', '5_clients', 'back_to_1_client', 'after_a_session', 'after_reading_500_turns',
            'no_client_in_grace']
    out.append('| State | existing, empty | large |\n| --- | --- | --- |')
    for key in keys:
        row = []
        for case in ('existing', 'large'):
            found = [r[key] for r in mems if r['case'] == case and r.get(key)]
            if not found:
                row.append('-')
                continue
            pss = sorted(f['Pss'] for f in found)
            rss = sorted(f['Rss'] for f in found)
            row.append(f'{pss[len(pss) // 2]} ({rss[len(rss) // 2]}); {pss[0]} to {pss[-1]}; '
                       f'threads {found[0]["Threads"]}; n={len(found)}')
        out.append(f'| {key} | ' + ' | '.join(row) + ' |')
    grace = load('grace')
    out.append('\n## (f) Exit\n')
    for case in sorted({r['case'] for r in grace}):
        rows = [r for r in grace if r['case'] == case]
        field = next(k for k in ('exit_after_client_exit_s', 'exit_s', 'exit_after_leaving_s') if k in rows[0])
        extra = ''
        if 'exit_after_last_piece_s' in rows[0]:
            extra = '; after the run\'s last piece ' + ms([r['exit_after_last_piece_s'] for r in rows])
        out.append(f'- {case}: {field} ' + ms([r[field] for r in rows]) + extra
                   + f"; codes {[r.get('code', (r.get('stopped') or {}).get('code')) for r in rows]}")
    take = load('takeover')
    if take:
        out.append('\n## (g) Take-over\n')
        rows = [('to imported', None, 'window.imported'),
                ('connect to the old daemon', 'window.imported', 'window.connected'),
                ('take_over (daemon/exit until it closed)', 'window.take_over_start', 'window.take_over_end'),
                ('new daemon spawned after take-over', 'window.take_over_end', 'window.spawn'),
                ('new daemon: exec to listening', 'daemon.exec', 'daemon.listening'),
                ('TOTAL: spawn to context ready', None, 'window.ready')]
        out.append(table(rows, [[r['marks'] for r in take]], ['take-over']))
        out.append('\nOld daemon exit after the window spawned: ' + ms([r['old_exit_s'] for r in take])
                   + f"; codes {[r['old_code'] for r in take]}; took_over {[json.loads(r['out'])['took_over'] for r in take if r['out']][:1]}")
    probe = load('probe')
    if probe:
        out.append('\n## E11 probe: spawn to first byte of the answer, ms\n\n| Case | answer first | attach first |\n| --- | --- | --- |')
        for case in sorted({r['case'] for r in probe if 'case' in r}):
            row = [ms([r['first_byte_s'] for r in probe if r.get('case') == case and r.get('design') == d])
                   for d in ('first', 'after')]
            out.append(f'| {case} | ' + ' | '.join(row) + ' |')
    sess = load('session')
    if sess:
        out.append('\n## Session\n\n| Case | Mode | first piece after send | delivered tok/s | produced tok/s | '
                   'last piece to delivery | closed | CPU daemon s | CPU client s |\n| --- |' + ' --- |' * 8)
        for case in [c for c in dict.fromkeys(r.get('case') for r in sess) if c and 'replay' not in c]:
            for mode in ('socket', 'in process'):
                rows = [r for r in sess if r.get('case') == case and r.get('mode') == mode]
                if not rows:
                    continue
                lag = [r['last_text_s'] - r['produce_last_s'] for r in rows if 'produce_last_s' in r and 'last_text_s' in r]
                def med(key, scale=1.0, digits=1):
                    vals = [r[key] for r in rows if r.get(key) is not None]
                    return f'{statistics.median(vals) * scale:.{digits}f} ({min(vals) * scale:.{digits}f}-{max(vals) * scale:.{digits}f})' if vals else '-'
                out.append(f'| {case} | {mode} n={len(rows)} | {med("first_piece_s", 1000)} ms | {med("delivered_tok_s")} | '
                           f'{med("produced_tok_s")} | {ms(lag)} | {med("closed_s", 1, 3)} s | {med("cpu_daemon_s", 1, 2)} | '
                           f'{med("cpu_self_s", 1, 2)} |')
        joins = [r['join'] for r in sess if r.get('join')]
        for mode in ('socket', 'in process'):
            js = [r for r in sess if r.get('join') and r.get('mode') == mode]
            if js:
                out.append(f'\nJoin mid-way ({mode}, n={len(js)}): first item after joining '
                           + ms([r['join']['first_item_after_join_s'] for r in js]) + '; first text '
                           + ms([r['join']['first_text_after_join_s'] for r in js]) + '; joiner tokens = original: '
                           + str([r['join']['text_tokens'] == r['text_tokens'] for r in js])
                           + '; joiner last text minus original last text: '
                           + ms([r['join']['last_text_s'] - r['last_text_s'] for r in js]))
        for mode in ('socket', 'in process'):
            rs = [r for r in sess if r.get('mode') == mode and 'replay' in str(r.get('case'))]
            if rs:
                out.append(f'\nReplay of a finished 3,000-token turn ({mode}): ' + ms([r['replay_s'] for r in rs])
                           + (('; connect+initialize ' + ms([r['connect_s'] for r in rs])) if 'connect_s' in rs[0] else '')
                           + f"; events {rs[0]['events']}, tokens {rs[0]['text_tokens']}")
    print('\n'.join(out))


if __name__ == '__main__':
    sys.exit(main())
