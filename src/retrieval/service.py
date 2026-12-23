"""One bounded local retrieval job, with authoritative eligibility on both sides of it."""
import asyncio
from dataclasses import dataclass
import sqlite3
import time

from .embedding import E5Embedding, EmbeddingError
from .index import DamagedVector, VectorIndex, checked_matrix, chunks, similarities
from .search import GREET, rank
from .sources import (CHARACTER_QUERY, CULTURE_QUERY, build_query, character_records, culture_records,
                      memory_records, recent_cue)

DOCUMENT_BATCH = 16


@dataclass(frozen=True)
class RetrievalResult:
    memories: tuple
    culture: tuple | None
    character: tuple = ()


class LocalRetrieval:
    def __init__(self, store, profile, directory, mode, *, culture=None, provider=None, timeout=1.5):
        self.store = store
        self.profile = profile
        self.directory = directory
        self.mode = mode
        self.culture = culture
        self.provider = provider
        self.timeout = timeout
        self.index = None
        self.pending = None
        self.model_error = None
        self.last = {'requested': mode, 'active': 'existing', 'status': 'not_initialized'}

    def diagnostics(self):
        try:
            indexed = self.index.count() if self.index else 0
        except sqlite3.Error:
            indexed = None
        return {**self.last, 'model': self.provider.name if self.provider else None,
                'device': self.provider.device if self.provider else None,
                'indexed': indexed,
                'encoder_busy': self.pending is not None and not self.pending.done()}

    async def work(self, function, *args, timeout=None):
        if self.pending is not None and not self.pending.done():
            raise EmbeddingError('encoder_busy')
        self.pending = asyncio.create_task(asyncio.to_thread(function, *args))
        self.pending.add_done_callback(lambda task: task.exception() if not task.cancelled() else None)
        try:
            return await asyncio.wait_for(asyncio.shield(self.pending), timeout or self.timeout)
        except asyncio.CancelledError:
            self.cancel_encoding()
            raise
        except TimeoutError as exc:
            self.cancel_encoding()
            raise EmbeddingError('encoding_timeout') from exc

    def cancel_encoding(self):
        cancel = getattr(self.provider, 'request_cancel', None)
        if cancel is not None:
            cancel()

    async def prepare(self):
        if self.model_error:
            raise EmbeddingError(self.model_error)
        if self.provider is None:
            try:
                self.provider = await self.work(E5Embedding, self.directory, timeout=15)
            except EmbeddingError as exc:
                if str(exc) not in ('encoder_busy', 'encoding_timeout'):
                    self.model_error = str(exc)
                raise
        if self.index is None:
            index = VectorIndex(self.store.db)
            index.purge_other_models(self.provider.fingerprint)
            index.purge_public(culture_records(self.culture) + character_records(self.profile))
            self.index = index

    def candidates(self, event, *, culture, character, excluded=(), culture_scope=None):
        rows = memory_records(self.store, event)
        if culture:
            rows += [record for record in culture_records(self.culture, **(culture_scope or {}))
                     if record.identity not in excluded]
        if character:
            rows += character_records(self.profile)
        return rows

    def encode_batch(self, query, missing, cached):
        if missing:
            matrix = checked_matrix(self.provider.encode([r.text for r in missing], query=False),
                                    self.provider.dimension, len(missing))
            fresh = {r.key: vector.tobytes() for r, vector in zip(missing, matrix)}
        else:
            fresh = {}
        if query is None:
            return fresh, {}
        vector = checked_matrix(self.provider.encode([query], query=True), self.provider.dimension, 1)[0]
        return fresh, similarities(vector, {**cached, **fresh}, self.provider.dimension)

    async def retrieve(self, event, *, culture_ids=(), culture_excluded=(), culture_scope=None):
        if self.mode == 'off':
            self.last = {'requested': 'off', 'active': 'off', 'status': 'disabled'}
            return RetrievalResult((), ())
        started = time.perf_counter()
        # Even fallback is constrained by the stronger source check. The ordinary
        # product mode does not instantiate this service.
        previous = recent_cue(self.store, event)
        if not event.text.strip() or GREET.fullmatch(event.text):
            self.last = {'requested': self.mode, 'active': 'abstained', 'status': 'no_query_signal'}
            return RetrievalResult((), ())
        culture = self.culture is not None and culture_scope is not None and bool(
            culture_ids or CULTURE_QUERY.search(event.text),
        )
        character = bool(CHARACTER_QUERY.search(event.text))
        query = build_query(event.text, previous)
        pending = 0
        try:
            scope = dict(culture=culture, character=character, excluded=culture_excluded, culture_scope=culture_scope)
            records = self.candidates(event, **scope)
            if not records:
                self.last = {'requested': self.mode, 'active': 'abstained', 'status': 'no_eligible_records'}
                return RetrievalResult((), () if culture else None)
            await self.prepare()
            cached = self.index.fetch(records, self.provider.fingerprint)
            missing = [record for record in records if record.key not in cached]
            pending = len(missing)
            job = missing[:DOCUMENT_BATCH]
            incomplete = pending > len(job)
            fresh, scores = await self.work(self.encode_batch, None if incomplete else query, job, cached)
            snapshots = {record.key: record.version for record in records}
            with self.store.transaction():
                current = {row.key: row for row in self.candidates(event, **scope)
                           if snapshots.get(row.key) == row.version}
                self.index.put(list(current.values()), self.provider.fingerprint, fresh)
            pending -= sum(key in current for key in fresh)
            if incomplete or pending:
                raise EmbeddingError('index_pending')
            scores = {key: score for key, score in scores.items() if key in current}
            grounded = self.store.retrieve(event.viewer, event.text, not event.private, previous=previous, grounded=True)
            lexical = [('memory', item.id) for item in grounded] + [('culture', key) for key in culture_ids]
            hits = {domain: tuple(current[key].value for key in rank(domain, event.text, lexical, scores, self.mode)
                                  if key in current) for domain in ('memory', 'culture', 'character')}
            self.last = {'requested': self.mode, 'active': self.mode, 'status': 'ready', 'pending': 0,
                         'latency_ms': round((time.perf_counter() - started) * 1000, 2),
                         'domains': {name: len(items) for name, items in hits.items() if items}}
            return RetrievalResult(hits['memory'], hits['culture'] if culture else None, hits['character'])
        except DamagedVector as exc:
            try:
                self.index.delete(exc.keys)
            except sqlite3.Error:
                self.index = None
            reason = str(exc)
        except EmbeddingError as exc:
            reason = str(exc)
        except sqlite3.Error as exc:
            self.index = None
            reason = type(exc).__name__
        except (ValueError, OSError, MemoryError, ImportError, RuntimeError) as exc:
            reason = type(exc).__name__
        # Candidate eligibility can change while the encoder is running.
        current_ids = {row.identity for row in memory_records(self.store, event)}
        current = self.store.retrieve(event.viewer, event.text, not event.private, previous=recent_cue(self.store, event))
        self.last = {'requested': self.mode, 'active': 'existing', 'status': reason, 'pending': pending,
                     'latency_ms': round((time.perf_counter() - started) * 1000, 2)}
        return RetrievalResult(tuple(m for m in current if m.id in current_ids), None)

    async def rebuild(self, event):
        await self.prepare()
        records = self.candidates(event, culture=True, character=True)
        # Refresh only eligible records. Existing valid vectors remain usable
        # if the rebuild is interrupted before replacing a later batch.
        for batch in chunks(records, DOCUMENT_BATCH):
            encoded, _ = await self.work(self.encode_batch, None, batch, {}, timeout=15)
            with self.store.transaction():
                eligible = {record.key: record.version for record in self.candidates(event, culture=True, character=True)}
                self.index.put([record for record in batch if eligible.get(record.key) == record.version],
                               self.provider.fingerprint, encoded)
        self.last = {'requested': self.mode, 'active': 'existing', 'status': 'rebuilt', 'pending': 0}
