"""WP-317: what a page of a PDF counts on OpenAI, by the count call (free), for pages that hold more than one line:
pages full of text (45 lines of about 90 characters), and a page that is a picture alone, as a scan is (an image of
noise, 600 by 800, no text). Each with `detail` left out, `low` and `high`, beside the same text sent as text.
The PDFs are made here by hand and kept in `out/` (`dense-N.pdf`, `picture.pdf`).
usage: p2.py"""
import base64
import json
import random
import zlib

from kit import call, said

MODELS = ('gpt-4.1-mini', 'gpt-5.4-nano', 'gpt-5.5', 'gpt-6-luna', 'gpt-6.2-sol')
WORDS = ('the river carries slow boats past a mill where grain is ground each morning and the miller counts sacks '
         'while children watch herons stand in the reeds near an old stone bridge that farmers cross with carts of '
         'apples bound for the market town beyond the hill').split()


def build(objects):
    data, offsets = b'%PDF-1.4\n', []
    for number, body in enumerate(objects, 1):
        offsets.append(len(data))
        data += b'%d 0 obj\n' % number + body + b'\nendobj\n'
    table = len(data)
    data += b'xref\n0 %d\n0000000000 65535 f \n' % (len(objects) + 1)
    data += b''.join(b'%010d 00000 n \n' % offset for offset in offsets)
    return data + b'trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n' % (len(objects) + 1, table)


def page_text(seed):
    rng = random.Random(seed)
    lines = []
    for _line in range(45):
        line = ''
        while len(line) < 84:
            line += rng.choice(WORDS) + ' '
        lines.append(line.strip())
    return lines


def dense(count):
    """(the PDF, its text) of `count` pages full of text."""
    kids = ' '.join('%d 0 R' % (3 + 2 * index) for index in range(count))
    objects = [b'<< /Type /Catalog /Pages 2 0 R >>', ('<< /Type /Pages /Kids [%s] /Count %d >>' % (kids, count)).encode()]
    font, text = 3 + 2 * count, []
    for index in range(count):
        lines = page_text(index)
        text += lines
        stream = ('BT /F1 10 Tf 12 TL 50 750 Td ' + ' '.join('(%s) Tj T*' % line for line in lines) + ' ET').encode()
        objects.append(('<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents %d 0 R /Resources << /Font '
                        '<< /F1 %d 0 R >> >> >>' % (4 + 2 * index, font)).encode())
        objects.append(b'<< /Length %d >>\nstream\n' % len(stream) + stream + b'\nendstream')
    objects.append(b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>')
    return build(objects), '\n'.join(text)


def picture():
    """A PDF of one page that is an image alone: grey noise in blocks, 600 by 800."""
    rng = random.Random(7)
    row = lambda: bytes(v for block in range(60) for v in [rng.randrange(256)] * 10)
    raw = b''.join(r * 10 for r in (row() for _ in range(80)))
    packed = zlib.compress(raw, 9)
    draw = b'q 612 0 0 792 0 0 cm /Im1 Do Q'
    return build([b'<< /Type /Catalog /Pages 2 0 R >>', b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
                  b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /XObject << /Im1 5 0 R >> >> >>',
                  b'<< /Length %d >>\nstream\n' % len(draw) + draw + b'\nendstream',
                  b'<< /Type /XObject /Subtype /Image /Width 600 /Height 800 /ColorSpace /DeviceGray /BitsPerComponent 8 '
                  b'/Filter /FlateDecode /Length %d >>\nstream\n' % len(packed) + packed + b'\nendstream'])


def counted(model, content):
    record = call('openai', 'count-scratch', 'POST', '/v1/responses/input_tokens',
                  {'model': model, 'input': [{'role': 'user', 'content': content}]}, quiet=True)
    return record['body'].get('input_tokens') if record.get('status') == 200 else said(record)[:160]


def part(data, detail=None):
    made = {'type': 'input_file', 'filename': 'pages.pdf',
            'file_data': 'data:application/pdf;base64,' + base64.b64encode(data).decode('ascii')}
    if detail:
        made['detail'] = detail
    return made


if __name__ == '__main__':
    files = {count: dense(count) for count in (1, 2, 4)}
    for count, (data, _text) in files.items():
        open('out/dense-%d.pdf' % count, 'wb').write(data)
    scan = picture()
    open('out/picture.pdf', 'wb').write(scan)
    print('sizes: ' + json.dumps({'dense-%d' % c: len(d) for c, (d, _t) in files.items()} | {'picture': len(scan)}))
    table = {}
    for model in MODELS:
        row = {'nothing': counted(model, [{'type': 'input_text', 'text': '.'}])}
        for count, (data, text) in files.items():
            row['text-%d' % count] = counted(model, [{'type': 'input_text', 'text': text}])
            row['pdf-%d' % count] = counted(model, [part(data)])
        row['pdf-2-low'] = counted(model, [part(files[2][0], 'low')])
        row['pdf-2-high'] = counted(model, [part(files[2][0], 'high')])
        row['picture'] = counted(model, [part(scan)])
        row['picture-low'] = counted(model, [part(scan, 'low')])
        row['picture-high'] = counted(model, [part(scan, 'high')])
        table[model] = row
        print('%-13s %s' % (model, json.dumps(row)))
    json.dump({'measured': '2026-12-25', 'table': table}, open('out/pdf-pages-count.json', 'w'), indent=1)
