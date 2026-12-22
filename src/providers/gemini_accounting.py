"""MVP Gemini streaming adapter with presence-aware billing evidence."""

import asyncio
from dataclasses import dataclass, field
import json

import httpx

from .api import Event, HTTPProvider, ProviderError, classify, sse


TOKEN_FIELDS = {
    'promptTokenCount': 'input',
    'candidatesTokenCount': 'output',
    'thoughtsTokenCount': 'reasoning',
    'cachedContentTokenCount': 'cached',
    'totalTokenCount': 'total',
    'toolUsePromptTokenCount': 'tool_input',
}
ENDPOINT = 'https://generativelanguage.googleapis.com/v1beta'
METHOD = 'v1beta:streamGenerateContent'


@dataclass
class GeminiUsageEvidence:
    """A final snapshot requires a finish marker and a clean stream exit."""

    status: int | None = None
    completed: bool = False
    frames: int = 0
    identity: dict = field(default_factory=dict)
    finish_reasons: dict = field(default_factory=dict)
    block_reason: str | None = None
    problems: set = field(default_factory=set)
    last_usage: dict = field(default_factory=dict)
    seen_usage: dict = field(default_factory=dict)
    terminal_usage: dict | None = None
    usage_frame: int | None = None

    def observe(self, frame, candidates):
        self.frames += 1
        for key in ('modelVersion', 'responseId', 'serviceTier'):
            if key in frame:
                value = frame[key]
                if not isinstance(value, str) or not value or len(value) > 256:
                    self.problems.add('invalid_' + key)
                elif self.identity.setdefault(key, value) != value:
                    self.problems.add('conflicting_' + key)
        feedback = frame.get('promptFeedback')
        if isinstance(feedback, dict) and isinstance(feedback.get('blockReason'), str):
            self.block_reason = feedback['blockReason']
        for offset, candidate in enumerate(candidates):
            index = candidate.get('index', offset)
            if type(index) is not int or index != 0:
                self.problems.add('unexpected_candidate')
                continue
            reason = candidate.get('finishReason')
            if index in self.finish_reasons and candidate.get('content'):
                self.problems.add('content_after_finish')
            if isinstance(reason, str) and reason != 'FINISH_REASON_UNSPECIFIED' and reason:
                if self.finish_reasons.setdefault(index, reason) != reason:
                    self.problems.add('conflicting_finish_reason')
            elif 'finishReason' in candidate and not isinstance(reason, str):
                self.problems.add('invalid_finish_reason')

        if 'usageMetadata' not in frame:
            return {}
        raw = frame['usageMetadata']
        if not isinstance(raw, dict):
            self.problems.add('invalid_usage_object')
            return {}
        snapshot = {}
        for provider_key, key in TOKEN_FIELDS.items():
            if provider_key in raw:
                value = raw[provider_key]
                # Preserve explicit null as distinct from an omitted field.
                snapshot[key] = value if value is None or type(value) is int else None
                if type(value) is not int or value < 0:
                    self.problems.add('invalid_' + key)
                else:
                    if token_count(self.seen_usage, key) and value < self.seen_usage[key]:
                        self.problems.add('decreasing_' + key)
                    self.seen_usage[key] = value
        if invalid_totals(snapshot):
            self.problems.add('contradictory_totals')
        self.last_usage = snapshot
        if self.finish_reasons:
            self.terminal_usage = snapshot
            self.usage_frame = self.frames
        return {key: value for key, value in snapshot.items() if token_count(snapshot, key)}

    @property
    def final_usage(self):
        return self.terminal_usage if self.completed and self.finish_reasons else None

    def record(self):
        return {
            'http_status': self.status, 'completed': self.completed, 'frames': self.frames,
            'identity': dict(self.identity), 'finish_reasons': dict(self.finish_reasons),
            'prompt_block_reason': self.block_reason, 'problems': sorted(self.problems),
            'latest_usage': self.last_usage, 'final_usage': self.final_usage,
            'terminal_usage_frame': self.usage_frame,
        }


def token_count(usage, key):
    """Whether a count is present and valid, including explicit zero."""
    return type(usage.get(key)) is int and usage[key] >= 0


def invalid_totals(usage):
    if token_count(usage, 'cached') and token_count(usage, 'input') and usage['cached'] > usage['input']:
        return True
    components = ('input', 'output', 'reasoning', 'tool_input')
    known = sum(usage[key] for key in components if token_count(usage, key))
    if token_count(usage, 'total'):
        return known > usage['total'] or (all(token_count(usage, key) for key in components) and known != usage['total'])
    return False


class AccountingGeminiProvider(HTTPProvider):
    """Reuse the transport primitives while retaining native Gemini frame evidence."""

    def __init__(self, key, *, transport=None):
        super().__init__('gemini', ENDPOINT, key, transport=transport)
        self.evidence = GeminiUsageEvidence()

    async def stream(self, messages, model, parameters):
        evidence = self.evidence = GeminiUsageEvidence()
        if set(parameters) & {'model', 'messages', 'stream', 'contents', 'system', 'systemInstruction', 'stream_options'}:
            raise ValueError('Generation parameters cannot override model, scenario or streaming envelope')
        url = self.base_url + f'/models/{model}:streamGenerateContent?alt=sse'
        body = {
            'systemInstruction': {'parts': [{'text': '\n'.join(m['content'] for m in messages if m['role'] == 'system')}]},
            'contents': [
                {'role': 'model' if m['role'] == 'assistant' else 'user', 'parts': [{'text': m['content']}]}
                for m in messages if m['role'] != 'system'
            ],
            'generationConfig': dict(parameters),
        }
        headers = {'Content-Type': 'application/json', 'x-goog-api-key': self.key}
        try:
            async with httpx.AsyncClient(timeout=httpx.Timeout(self.timeout), transport=self.transport) as client:
                async with asyncio.timeout(self.timeout), client.stream('POST', url, headers=headers, json=body) as response:
                    evidence.status = response.status_code
                    if response.status_code >= 400:
                        raise classify(response.status_code, response.headers.get('retry-after'))
                    finish_seen = False
                    async for payload in sse(response.aiter_lines()):
                        if payload == '[DONE]':
                            finish_seen = True
                            break
                        try:
                            frame = json.loads(payload)
                        except json.JSONDecodeError as exc:
                            raise ProviderError('malformed_stream') from exc
                        if not isinstance(frame, dict):
                            raise ProviderError('malformed_stream')
                        if 'error' in frame:
                            raise ProviderError('stream_error', True)
                        candidates = frame.get('candidates', [])
                        if not isinstance(candidates, list) or not all(isinstance(c, dict) for c in candidates):
                            raise ProviderError('malformed_stream')
                        if len(candidates) > 1:
                            evidence.problems.add('unexpected_candidate')
                        usage = evidence.observe(frame, candidates)
                        for candidate in candidates:
                            finish_seen |= bool(candidate.get('finishReason'))
                            content = candidate.get('content', {})
                            parts = content.get('parts', []) if isinstance(content, dict) else None
                            if not isinstance(parts, list) or not all(isinstance(part, dict) for part in parts):
                                raise ProviderError('malformed_stream')
                            for part in parts:
                                if isinstance(part.get('text'), str) and part['text'] and not part.get('thought', False):
                                    yield Event(text=part['text'])
                        if usage:
                            yield Event(usage={k: v for k, v in usage.items() if k not in ('total', 'tool_input')})
                    if not finish_seen:
                        raise ProviderError('incomplete_stream', True)
            evidence.completed = True
        except (httpx.TimeoutException, TimeoutError) as exc:
            raise ProviderError('timeout', True) from exc
        except httpx.TransportError as exc:
            raise ProviderError('network', True) from exc
