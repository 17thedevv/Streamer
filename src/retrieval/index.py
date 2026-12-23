"""Derived vectors in the authoritative SQLite file, with transactional invalidation."""
import sqlite3

from .embedding import EmbeddingError

SCHEMA = '''
CREATE TABLE IF NOT EXISTS retrieval_vectors(
    domain TEXT NOT NULL, record_id TEXT NOT NULL, evidence TEXT NOT NULL,
    model TEXT NOT NULL, version TEXT NOT NULL, vector BLOB NOT NULL,
    PRIMARY KEY(domain,record_id)
);
CREATE INDEX IF NOT EXISTS retrieval_evidence ON retrieval_vectors(domain,evidence);
CREATE TRIGGER IF NOT EXISTS retrieval_memory_delete AFTER DELETE ON memories
BEGIN DELETE FROM retrieval_vectors WHERE domain='memory' AND record_id=OLD.id; END;
CREATE TRIGGER IF NOT EXISTS retrieval_memory_update AFTER UPDATE ON memories
BEGIN DELETE FROM retrieval_vectors WHERE domain='memory' AND record_id=OLD.id; END;
CREATE TRIGGER IF NOT EXISTS retrieval_memory_insert AFTER INSERT ON memories
BEGIN DELETE FROM retrieval_vectors WHERE domain='memory' AND record_id=NEW.id; END;
CREATE TRIGGER IF NOT EXISTS retrieval_evidence_delete AFTER DELETE ON events
BEGIN DELETE FROM retrieval_vectors WHERE domain='memory' AND evidence=OLD.id; END;
CREATE TRIGGER IF NOT EXISTS retrieval_evidence_update AFTER UPDATE ON events
BEGIN DELETE FROM retrieval_vectors WHERE domain='memory' AND evidence=OLD.id; END;
'''


def chunks(rows, size):
    for start in range(0, len(rows), size):
        yield rows[start:start + size]


class VectorIndex:
    def __init__(self, db):
        self.db = db
        db.executescript(SCHEMA)

    def fetch(self, records, model):
        """Enumerate only IDs already selected by the domain's eligibility policy."""
        by_key = {record.key: record for record in records}
        vectors = {}
        for domain in ('memory', 'culture', 'character'):
            identities = [key[1] for key in by_key if key[0] == domain]
            for batch in chunks(identities, 400):
                placeholders = ','.join('?' for _ in batch)
                for identity, version, evidence, raw in self.db.execute(
                    f'''SELECT record_id,version,evidence,vector FROM retrieval_vectors
                        WHERE domain=? AND model=? AND record_id IN ({placeholders})''',
                    (domain, model, *batch),
                ):
                    key = (domain, identity)
                    record = by_key[key]
                    if version == record.version and evidence == record.evidence:
                        vectors[key] = raw
        return vectors

    def put(self, records, model, encoded):
        self.db.executemany(
            'INSERT OR REPLACE INTO retrieval_vectors VALUES(?,?,?,?,?,?)',
            ((r.domain, r.identity, r.evidence, model, r.version, sqlite3.Binary(encoded[r.key]))
             for r in records if r.key in encoded),
        )

    def delete(self, keys):
        self.db.executemany('DELETE FROM retrieval_vectors WHERE domain=? AND record_id=?', keys)

    def purge_other_models(self, model):
        self.db.execute('DELETE FROM retrieval_vectors WHERE model!=?', (model,))

    def purge_public(self, records):
        versions = {record.key: record.version for record in records}
        obsolete = []
        for domain, identity, version in self.db.execute(
            "SELECT domain,record_id,version FROM retrieval_vectors WHERE domain IN ('culture','character')"
        ):
            key = (domain, identity)
            if versions.get(key) != version:
                obsolete.append(key)
        self.delete(obsolete)

    def count(self):
        return self.db.execute('SELECT count(*) FROM retrieval_vectors').fetchone()[0]


class DamagedVector(EmbeddingError):
    def __init__(self, keys):
        super().__init__('corrupt_index_record')
        self.keys = keys


def checked_matrix(values, dimension, rows):
    import numpy as np

    matrix = np.asarray(values, dtype='<f4')
    if matrix.shape != (rows, dimension) or not np.isfinite(matrix).all():
        raise EmbeddingError('invalid_embedding')
    if not np.allclose(np.linalg.norm(matrix, axis=1), 1, atol=.015, rtol=0):
        raise EmbeddingError('invalid_embedding_norm')
    return matrix


def similarities(query, vectors, dimension):
    import numpy as np

    checked_matrix([query], dimension, 1)
    scores = {}
    keys = list(vectors)
    for batch in chunks(keys, 512):
        bad = [key for key in batch if not isinstance(vectors[key], bytes) or len(vectors[key]) != dimension * 4]
        if bad:
            raise DamagedVector(bad)
        matrix = np.frombuffer(b''.join(vectors[key] for key in batch), dtype='<f4').reshape(-1, dimension)
        bad_rows = ~np.isfinite(matrix).all(axis=1) | (np.abs(np.linalg.norm(matrix, axis=1) - 1) > .015)
        if bad_rows.any():
            raise DamagedVector([key for key, bad_row in zip(batch, bad_rows) if bad_row])
        scores.update(zip(batch, np.einsum('ij,j->i', matrix, query).tolist()))
    return scores
