"""WP-242: requests to Anthropic's and Google's APIs through Tureen's own `Transport`, each kept as a file.

Run on the host from this folder: `python3 probe.py <service> <name> <METHOD> <path> [body.json] [--stream] [-H k:v]`,
or imported by the other scripts here (`call`). The key is read from `~/.config/tureen/<service>.key` when a request
is sent, goes into the service's own header, and is never printed or kept. What is kept of a reply has no request id,
organisation or account in it (`SCRUB`).
"""
import importlib.util
import json
import os
import re
import sys
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
spec = importlib.util.spec_from_file_location('tureen_transport', os.path.join(ROOT, 'src', 'providers', 'transport.py'))
transport = importlib.util.module_from_spec(spec)
spec.loader.exec_module(transport)

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')
SERVICES = {
    'anthropic': ('https://api.anthropic.com', 'anthropic.key', 'x-api-key',
                  {'anthropic-version': '2026-10-21'}),
    'google': ('https://generativelanguage.googleapis.com', 'google.key', 'x-goog-api-key', {}),
    'openai': ('https://api.openai.com', 'openai.key', 'Authorization', {}),  # WP-250: sent as a bearer token
    'openrouter': ('https://openrouter.ai', 'openrouter.key', 'Authorization', {}),  # WP-251
    'vercel': ('https://ai-gateway.vercel.sh', 'vercel.key', 'Authorization', {}),  # WP-251
}
# Headers and fields of a reply that name the account or the one request.
SCRUB_HEADERS = re.compile(r'(request-id|organization|openai-project|x-vercel|x-generation|x-clerk|workspace|traceresponse|cf-ray|set-cookie|x-cloud-trace|traceparent|server-timing|'
                           r'x-goog-.*id|x-request)', re.I)
SCRUB = re.compile(r'"(request_id|organization_id|organization|account_id|workspace_id)"\s*:\s*"[^"]*"')

_raw_error = {}
_detail = transport.error_detail


def _keep_error(decoded):
    _raw_error['body'] = decoded
    return _detail(decoded)


transport.error_detail = _keep_error


def scrub(text):
    return SCRUB.sub(lambda m: '"%s": "[removed]"' % m.group(1), text)


def call(service, name, method, path, body=None, stream=False, headers=None, timeout=120, quiet=False):
    """One request. Returns a record: status, the reply's headers, the body or the stream's lines, the seconds."""
    base, key_file, key_header, fixed = SERVICES[service]
    kept = {}

    def prepare(message, cancellable):
        with open(os.path.expanduser('~/.config/tureen/' + key_file)) as handle:
            key = handle.read().strip()
        request = message.get_request_headers()
        request.replace(key_header, 'Bearer ' + key if key_header == 'Authorization' else key)
        for field, value in {**fixed, **(headers or {})}.items():
            request.replace(field, value)
        kept['message'] = message
        return key

    record = {'service': service, 'name': name, 'request': {'method': method, 'path': path, 'body': body,
                                                           'headers': {**fixed, **(headers or {})}}}
    _raw_error.clear()
    began = time.monotonic()
    t = transport.Transport()
    try:
        if stream:
            lines = []
            for line in t.stream_lines(base + path, body, timeout=timeout, prepare=prepare):
                lines.append(line.decode('utf-8', 'replace').rstrip('\r'))
            record['lines'] = lines
        else:
            with t.response(base + path, body, method, timeout, prepare=prepare) as (stream_, cancel):
                raw = transport.read_all(stream_, cancel)
            try:
                record['body'] = json.loads(raw)
            except ValueError:
                record['raw'] = raw.decode('utf-8', 'replace')[:4000]
        record['status'] = int(kept['message'].get_status())
    except transport.ProviderError as error:
        record['error'] = {'words': str(error), 'status': error.status, 'kind': error.kind, 'code': error.code,
                           'body': _raw_error.get('body')}
        record['status'] = error.status
    record['seconds'] = round(time.monotonic() - began, 2)
    if 'message' in kept:
        found = {}
        kept['message'].get_response_headers().foreach(lambda k, v: found.__setitem__(k.lower(), v))
        record['response_headers'] = {k: v for k, v in sorted(found.items()) if not SCRUB_HEADERS.search(k)}
    text = scrub(json.dumps(record, indent=1, ensure_ascii=False))
    with open(os.path.join(OUT, '%s-%s.json' % (service, name)), 'w') as handle:
        handle.write(text + '\n')
    record = json.loads(text)
    if not quiet:
        print('%s %s -> %s in %ss' % (service, name, record.get('status'), record['seconds']))
    return record


def events(record):
    """The `data:` objects of a streamed record, in order."""
    found = []
    for line in record.get('lines', ()):
        if line.startswith('data:'):
            payload = line[5:].strip()
            if payload and payload != '[DONE]':
                try:
                    found.append(json.loads(payload))
                except ValueError:
                    found.append({'unread': payload})
    return found


if __name__ == '__main__':
    args = sys.argv[1:]
    stream = '--stream' in args
    args = [a for a in args if a != '--stream']
    extra = {}
    while '-H' in args:
        at = args.index('-H')
        field, _, value = args[at + 1].partition(':')
        extra[field.strip()] = value.strip()
        del args[at:at + 2]
    service, name, method, path = args[:4]
    body = json.load(open(args[4])) if len(args) > 4 else None
    result = call(service, name, method, path, body, stream, extra)
    shown = json.dumps(result.get('body') or result.get('error') or result.get('lines'), indent=1, ensure_ascii=False)
    print(shown[:6000])
