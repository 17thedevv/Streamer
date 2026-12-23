"""Exercise the real Nguyệt CLI and a disposable synthetic store over three restarts."""
import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory

from src.retrieval.embedding import DEFAULT_DIRECTORY

OLD = 'Mình thích xem Manchester City, dù đôi lúc đội cầm bóng quá lâu.'
NEW = 'Mình thích Liverpool vì nhịp pressing cao và cách khán giả hát trước trận.'


def launch(work, model_dir, lines):
    script = work / 'fixture.txt'
    script.write_text('\n'.join([*lines, '/exit', '']), encoding='utf-8')
    command = [sys.executable, '-X', 'utf8', '-m', 'src.cognitive.nguyet', '--provider', 'mock',
               '--retrieval', 'hybrid', '--culture', '--rag-model-dir', str(model_dir),
               '--directory', str(work / 'session'), '--script', str(script)]
    result = subprocess.run(command, capture_output=True, encoding='utf-8', timeout=45)
    if result.returncode:
        raise RuntimeError(result.stdout + result.stderr)
    decoder = json.JSONDecoder()
    return [decoder.raw_decode(result.stdout[begin:])[0] for begin, char in enumerate(result.stdout)
            if char == '{' and (begin == 0 or result.stdout[begin - 1] == '\n')]


def state(work):
    path = (work / 'session/cognitive.sqlite').as_uri()
    with closing(sqlite3.connect(f'{path}?mode=ro', uri=True)) as db:
        return db.execute("""SELECT m.id,json_extract(m.value,'$.fact'),v.version,v.vector
                             FROM memories m LEFT JOIN retrieval_vectors v
                               ON v.domain='memory' AND v.record_id=m.id
                             WHERE m.viewer='an'""").fetchall()


def contains(context, identity):
    return any(item['layer'] == 'relevant_memory' and item['id'] == f'memory:{identity}'
               for item in context['included'])


def demo(work, model_dir):
    initial = launch(work, model_dir, ['/viewer an', OLD, f'/remember {OLD}', '/rag rebuild'])
    assert initial[-1]['status'] == 'rebuilt'
    [(identity, fact, version, vector)] = state(work)
    assert fact == OLD and version and len(vector) == 384 * 4
    outputs = launch(work, model_dir, [
        '/viewer an', 'Vừa nói Manchester City sẽ gặp Brentford.', 'Đội tao lại thua rồi.', '/context',
        '/say binh Manchester City lại thua rồi.', '/context', '/public on',
        'Manchester City lại thua rồi.', '/context', '/public off', NEW, f'/correct {identity} {NEW}', '/cost',
    ])
    assert contains(outputs[0], identity) and outputs[0]['retrieval']['active'] == 'hybrid'
    assert outputs[1]['viewer'] == 'binh' and not contains(outputs[1], identity)
    assert outputs[2]['viewer'] == 'an' and not contains(outputs[2], identity)
    assert state(work) == [(identity, NEW, None, None)]
    outputs = launch(work, model_dir, ['/viewer an', 'Liverpool pressing làm mình mê ghê.', '/context'])
    assert contains(outputs[0], identity)
    [(new_identity, fact, new_version, new_vector)] = state(work)
    assert new_identity == identity and fact == NEW and new_version != version and new_vector != vector
    outputs = launch(work, model_dir, ['/viewer an', '/forget an', '/rag rebuild',
                                       'Liverpool pressing làm mình mê ghê.', '/context',
                                       'Nguyệt thích trò chơi chữ với một từ có hai nghĩa không?', '/context',
                                       'Đang chờ xe buýt ở đây.', '/context',
                                       'Trong game, xuất hiện trở lại sau khi nhân vật bị hạ gọi như thế nào, '
                                       'thuật ngữ đó là gì?', '/context'])
    assert not state(work) and not contains(outputs[1], identity)
    assert any(item['id'] == 'character:wordplay' for item in outputs[2]['included'])
    assert not any('knowledge' in item['layer'] for item in outputs[3]['included'])
    assert any(item['id'] == 'culture:vi-ceb602d0b40533cb' for item in outputs[4]['included'])
    with closing(sqlite3.connect((work / 'session/cognitive.sqlite').as_uri() + '?mode=ro', uri=True)) as db:
        assert not db.execute("SELECT 1 FROM retrieval_vectors WHERE domain='memory'").fetchone()
    print('VERIFIED: synthetic admission, real encoding, restart, indirect recall, context assembly, '
          'viewer and public isolation, correction, re-encoding, forget and attributed knowledge through the mock CLI.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model-dir', type=Path, default=DEFAULT_DIRECTORY)
    args = parser.parse_args()
    with TemporaryDirectory(prefix='lunarlive-rag-demo-') as directory:
        demo(Path(directory), args.model_dir.resolve())


if __name__ == '__main__':
    main()
