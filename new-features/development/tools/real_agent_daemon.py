"""The daemon `real_agent.py` starts (WP-118; `real_cli_daemon.py` with a budget from REAL_BUDGET and a longer life): the application's own kinds and providers, keys in memory, one host of the
LM Studio type made as it starts, and a guard on every request a provider makes: the server's address alone, MODEL
alone, at most BUDGET requests naming a model. Each request is written to `requests.log` in the data folder. Not in
git."""
import json
import os
import signal
import sys
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(sys.argv[1])
sys.path[:0] = [str(ROOT), str(ROOT / 'tests')]
SERVER = os.environ.get('REAL_SERVER', 'http://10.0.0.136:1234')
PROVIDER = os.environ.get('REAL_PROVIDER', 'lmstudio')
MODELS = os.environ.get('REAL_MODELS', 'google/gemma-4-e2b').split(',')
KEY_FILE = os.environ.get('REAL_KEY_FILE')  # read here alone, at the time, and never printed
BUDGET, LIFE = int(os.environ.get("REAL_BUDGET", "30")), 900

from host_kit import MemoryKeys  # noqa: E402
from src import daemon  # noqa: E402
from src.providers import ProviderError, transport  # noqa: E402
from src.runtime import Runtime  # noqa: E402

LOG = os.path.join(os.environ['XDG_DATA_HOME'], 'requests.log')
sent: list = []


def guard():
    original = transport.Transport.response
    allowed = urlsplit(SERVER).netloc

    def response(self, url, data=None, method='POST', *args, **kwargs):
        url = url() if callable(url) else url
        data = data() if callable(data) else data
        where = urlsplit(url)
        model = data.get('model') if isinstance(data, dict) else None
        if where.netloc != allowed:
            raise ProviderError(f'guard: {where.netloc} is not the test server')
        if data is not None and model not in MODELS:
            raise ProviderError(f'guard: a request naming {model!r} was not sent')
        if model is not None and sum(1 for s in sent if s[2]) >= BUDGET:
            raise ProviderError('guard: the budget of model requests is spent')
        sent.append((method, where.path, model))
        with open(LOG, 'a', encoding='utf-8') as file:
            file.write(json.dumps([method, where.path, model]) + '\n')
        return original(self, url, data, method, *args, **kwargs)
    transport.Transport.response = response


made, begun = Runtime.__init__, Runtime.start


def kept_in_memory(self, *args, credentials=None, **named):
    made(self, *args, credentials=credentials or MemoryKeys(), **named)


def with_the_host(self):
    begun(self)
    engine, settings = self.engine, self.context.storage.db.settings
    if not any(host['name'] == 'Local' for host in engine.list_hosts()['hosts']):
        for host in engine.list_hosts()['hosts']:
            engine.delete_host({'id': host['id']})
        record = {'name': 'Local', 'url': SERVER, 'provider': PROVIDER}
        if KEY_FILE:
            with open(KEY_FILE, encoding='utf-8') as file:
                record['apiKey'] = file.read().strip()
        host = engine.add_host(record)
        for row in settings.allowed_models('cli'):
            settings.remove_allowed_model('cli', row['host_id'], row['model'])
        for model in MODELS:
            settings.add_allowed_model('cli', host['id'], model)
    return self


Runtime.__init__, Runtime.start = kept_in_memory, with_the_host
guard()
signal.alarm(LIFE)
sys.exit(daemon.main(sys.argv[2:], '0.0-test'))
