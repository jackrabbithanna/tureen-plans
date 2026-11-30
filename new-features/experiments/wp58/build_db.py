"""WP-58: build the "large" data folder the measurements open, through the engine in this process.

    python3 build_db.py DATA-FOLDER OUT.json

What it holds, after `tools/benchmark_workspace.py`'s fixture (the CI's), with the chat session streamed:
- 10,000 listed chat sessions (rows and title search entries only, as the benchmark writes them);
- 10,000 knowledge documents of about 340 characters;
- 1,000 named drafts;
- 50,000 stored vectors of 8 dimensions in one index;
- one chat session of 500 turns run through the engine with the scripted provider (`scripted.py`): a prompt of
  40 to 300 characters, a reply of 40 to 500 tokens (about 230 to 3,000 characters) streamed three tokens a piece
  with the chat's gathering of pieces turned off here (`chat_run.BATCH_SECONDS = 0`), so that a turn has about the
  events a reply streamed at 50 tokens a second has with it on (one event every 50 ms, 2.5 tokens each); one turn
  in four thinks for 100 tokens first.
Seeded (random.Random(58)): the same folder every time. No provider or host is asked anything; keys in memory.
"""
import json
import os
import random
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / 'tests'), str(HERE)]
import gettext  # noqa: E402
gettext.install('tureen')

TURNS = 500


def build(folder, out):
    from host_kit import MemoryKeys
    from provider_fixture import provider_patch
    from scripted import scripted_chat
    from src import chat_run
    from src.engine import records as rec
    from src.knowledge import make_document, new_config
    from src.records import ModelTarget, RequestSettings
    from src.runtime import Runtime
    from src.vectors import vector_blob

    chat_run.BATCH_SECONDS = 0
    rng = random.Random(58)
    patches = [provider_patch('list_models', return_value=['test']),
               provider_patch('show_model', return_value={'capabilities': ['completion']}),
               provider_patch('chat', side_effect=scripted_chat)]
    for patch_ in patches:
        patch_.start()
    began = time.monotonic()
    runtime = Runtime(folder, credentials=MemoryKeys()).start()
    timings = {}
    try:
        storage, engine = runtime.context.storage, runtime.engine
        db = storage.db
        count = 10000
        mark = time.monotonic()
        with db._get_conn() as conn:
            conn.executemany('INSERT INTO sessions(id,kind,title,created_at,updated_at) VALUES (?,?,?,0,?)',
                             [(f'bulk-{i}', 'chat', 'Conversation benchmark ' + str(i), i) for i in range(count)])
            conn.executemany('INSERT INTO title_search(session_id,title) VALUES (?,?)',
                             [(f'bulk-{i}', 'Conversation benchmark ' + str(i)) for i in range(count)])
            docs = [make_document('Document ' + str(i), 'Passage ' + str(i) + '\n' + 'Reference text. ' * 20)
                    for i in range(count)]
            conn.executemany('INSERT INTO knowledge_documents(id,title,filename,text,pages,content_hash,created_at) '
                             'VALUES (?,?,?,?,?,?,0)',
                             [(d['id'], d['title'], '', d['text'], '[]', d['content_hash']) for d in docs])
            conn.commit()
        for i in range(1000):
            db.runs.save_named_draft(dict(id='draft-' + str(i), mode='chat', text='Draft benchmark ' + str(i),
                                          settings={}, targets=[], revision=1), [])
        timings['rows_s'] = time.monotonic() - mark
        host = storage.get_all_hosts()[0]
        settings = RequestSettings(ModelTarget(host['id'], host['hostname'], 'test'))
        session = None
        mark = time.monotonic()
        tokens = 0
        for index in range(TURNS):
            reply = rng.randint(40, 500)
            think = 100 if index % 4 == 0 else 0
            tokens += reply + think
            prompt = ('Question %d: ' % index) + 'why is the sky blue and the sea green ' * rng.randint(1, 7)
            prompt = prompt[:rng.randint(40, 300)] + f'\nWP58 n={reply} rate=0 per=3 think={think}'
            task = engine.send(chat_run.send_params(settings, prompt, (), session))
            session = task['contextId']
            end = time.monotonic() + 60
            while engine.get_task({'id': task['id'], 'historyLength': 0})['status']['state'] not in rec.TERMINAL:
                if time.monotonic() > end:
                    raise AssertionError('a turn did not end')
                time.sleep(0.002)
        timings['turns_s'] = time.monotonic() - mark
        mark = time.monotonic()
        config = new_config('recorded-fixture', 'fixture-v1', dimensions=8)
        db.knowledge.add_embedding_config(config)
        db.knowledge.begin_knowledge_index(dict(id='vectors', document_id=docs[0]['id'], config_id=config['id'],
                                                host='http://localhost:11434', model=config['model'], chunk_size=1600,
                                                overlap=0, created_at=0))
        for offset in range(0, 50000, 1000):
            chunks = [dict(id='v' + str(i), ordinal=i, start=0, end=100,
                           vector=vector_blob([1, i / 50000, .1, .2, .3, .4, .5, .6]))
                      for i in range(offset, offset + 1000)]
            db.knowledge.save_embedding_batch('vectors', config['id'], 8, chunks)
        db.knowledge.finish_knowledge_index('vectors', 'complete')
        timings['vectors_s'] = time.monotonic() - mark
        with db._get_conn() as conn:
            events = conn.execute('SELECT count(*) FROM run_events WHERE session_id=?', (session,)).fetchone()[0]
            all_events = conn.execute('SELECT count(*) FROM run_events').fetchone()[0]
            sessions = conn.execute('SELECT count(*) FROM sessions').fetchone()[0]
            event_bytes = conn.execute('SELECT sum(length(event)) + sum(coalesce(length(content), 0)) '
                                       'FROM run_events WHERE session_id=?', (session,)).fetchone()[0]
        db_path = db.db_path
    finally:
        runtime.stop()
        for patch_ in patches:
            patch_.stop()
    files = {name: os.path.getsize(os.path.join(folder, name)) for name in os.listdir(folder)
             if os.path.isfile(os.path.join(folder, name))}
    result = {'session': session, 'turns': TURNS, 'reply_and_thinking_tokens': tokens, 'session_events': events,
              'session_event_bytes': event_bytes, 'all_events': all_events, 'sessions': sessions,
              'documents': count, 'drafts': 1000, 'vectors': 50000, 'db_path': os.path.basename(db_path),
              'db_bytes': os.path.getsize(db_path), 'files': files, 'build_s': time.monotonic() - began,
              **timings}
    Path(out).write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2])
