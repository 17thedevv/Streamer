"""Pinned, offline multilingual E5 encoding. This module never downloads models."""
import hashlib
from pathlib import Path
from typing import Protocol


MODEL_ID = 'intfloat/multilingual-e5-small'
REVISION = '614241f622f53c4eeff9890bdc4f31cfecc418b3'
DEFAULT_DIRECTORY = Path('artifacts/private/retrieval/e5-small-int8')
MODEL_FILE = 'model_qint8_avx512_vnni.onnx'
TOKENIZER_FILE = 'tokenizer.json'
ASSETS = {
    MODEL_FILE: 'dd476dd0c2514e9b9be83aeb3853fac0763e0bdf4a71645407587d77c48a2d88',
    TOKENIZER_FILE: '0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39',
}


class EmbeddingError(RuntimeError):
    """Unavailable or invalid local embedding runtime."""


class EmbeddingProvider(Protocol):
    name: str
    fingerprint: str
    dimension: int
    device: str

    def encode(self, texts: list[str], *, query: bool): ...


def file_digest(path):
    with path.open('rb') as source:
        return hashlib.file_digest(source, 'sha256').hexdigest()


class E5Embedding:
    name = MODEL_ID
    dimension = 384
    device = 'CPUExecutionProvider'
    fingerprint = hashlib.sha256(
        ('e5-masked-mean-l2-v1:' + ':'.join(ASSETS.values())).encode()
    ).hexdigest()

    def __init__(self, directory=DEFAULT_DIRECTORY, *, threads=2):
        directory = Path(directory)
        for name, expected in ASSETS.items():
            path = directory / name
            if not path.is_file():
                raise EmbeddingError('missing_model_files')
            if file_digest(path) != expected:
                raise EmbeddingError('model_digest_mismatch')
        try:
            import numpy as np
            import onnxruntime as ort
            from tokenizers import Tokenizer
        except ImportError as exc:
            raise EmbeddingError('missing_optional_runtime') from exc
        if self.device not in ort.get_available_providers():
            raise EmbeddingError('cpu_provider_unavailable')
        options = ort.SessionOptions()
        options.intra_op_num_threads = threads
        options.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
        options.enable_mem_pattern = False
        try:
            self.tokenizer = Tokenizer.from_file(str(directory / TOKENIZER_FILE))
            self.tokenizer.enable_truncation(max_length=512)
            self.tokenizer.enable_padding(pad_id=self.tokenizer.token_to_id('<pad>'), pad_token='<pad>')
            self.session = ort.InferenceSession(str(directory / MODEL_FILE), sess_options=options,
                                                providers=[self.device])
        except Exception as exc:
            # Tokenizers and ORT expose native exception types across releases.
            raise EmbeddingError('local_model_load_failed') from exc
        self.inputs = {item.name for item in self.session.get_inputs()}
        if not {'input_ids', 'attention_mask'} <= self.inputs or self.inputs - {
            'input_ids', 'attention_mask', 'token_type_ids',
        }:
            raise EmbeddingError('unexpected_model_inputs')
        if 'last_hidden_state' not in {out.name for out in self.session.get_outputs()}:
            raise EmbeddingError('unexpected_model_output')
        self.np = np
        self.ort = ort
        self.running = None

    def request_cancel(self):
        active = self.running
        if active is not None:
            active.terminate = True

    def encode(self, texts, *, query):
        np = self.np
        if not texts:
            return np.empty((0, self.dimension), dtype=np.float32)
        prefix = 'query: ' if query else 'passage: '
        # Text may contain unpaired surrogates from a damaged source. Reject the
        # batch through safe fallback rather than fabricate a searchable record.
        for text in texts:
            text.encode('utf-8')
        tokens = self.tokenizer.encode_batch([prefix + text for text in texts])
        inputs = {
            'input_ids': np.asarray([token.ids for token in tokens], dtype=np.int64),
            'attention_mask': np.asarray([token.attention_mask for token in tokens], dtype=np.int64),
        }
        if 'token_type_ids' in self.inputs:
            inputs['token_type_ids'] = np.asarray([token.type_ids for token in tokens], dtype=np.int64)
        options = self.ort.RunOptions()
        self.running = options
        try:
            hidden, = self.session.run(['last_hidden_state'], inputs, options)
        except Exception as exc:
            raise EmbeddingError('local_encoding_failed') from exc
        finally:
            self.running = None
        mask = inputs['attention_mask'][..., None]
        pooled = (hidden * mask).sum(axis=1, dtype=np.float32) / mask.sum(axis=1)
        norms = np.linalg.norm(pooled, axis=1, keepdims=True)
        if pooled.shape != (len(texts), self.dimension) or not np.isfinite(pooled).all() or (norms <= 0).any():
            raise EmbeddingError('invalid_model_output')
        return np.asarray(pooled / norms, dtype='<f4')
