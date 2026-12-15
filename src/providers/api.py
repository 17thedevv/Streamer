"""One streaming interface, with OpenAI, Anthropic and Gemini wire adapters."""
import asyncio
from dataclasses import dataclass, field
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import json
import re
import httpx


@dataclass
class Event:
    text: str = ""
    usage: dict = field(default_factory=dict)


class ProviderError(RuntimeError):
    def __init__(self, kind, retryable=False, retry_after=0):
        super().__init__(kind)
        self.kind, self.retryable, self.retry_after = kind, retryable, retry_after


def classify(status, retry_after=None):
    kind = "rate_limit" if status == 429 else "timeout" if status == 408 else "outage" if status >= 500 else "authentication" if status in (401, 403) else "invalid_request"
    delay = 0.0
    if retry_after:
        try:
            delay = max(0, float(retry_after))
        except ValueError:
            try:
                delay = max(0, (parsedate_to_datetime(retry_after) - datetime.now(timezone.utc)).total_seconds())
            except (ValueError, TypeError):
                delay = 60
    return ProviderError(kind, status in (408, 429) or status >= 500, delay)


async def sse(lines):
    """Handle multiline SSE, comments and a final unterminated frame."""
    data = []
    async for line in lines:
        if not line:
            if data:
                yield "\n".join(data)
                data = []
        elif line.startswith("data:"):
            data.append(line[5:].lstrip(" "))
    if data:
        yield "\n".join(data)


def normalize_openai(usage):
    out = usage.get("completion_tokens", 0)
    details = usage.get("completion_tokens_details") or {}
    reason = details.get("reasoning_tokens", 0)
    normalized = {}
    if "prompt_tokens" in usage:
        normalized["input"] = usage["prompt_tokens"]
    if "completion_tokens" in usage:
        normalized["output"] = max(0, out - reason)
    if "reasoning_tokens" in details:
        normalized["reasoning"] = reason
    prompt_details = usage.get("prompt_tokens_details") or {}
    if "cached_tokens" in prompt_details or "prompt_cache_hit_tokens" in usage:
        normalized["cached"] = prompt_details.get("cached_tokens", usage.get("prompt_cache_hit_tokens", 0))
    if "cache_write_tokens" in prompt_details:
        normalized["cache_write"] = prompt_details["cache_write_tokens"]
    return normalized


class HTTPProvider:
    is_mock = False

    def __init__(self, kind, base_url, key, timeout=30, transport=None):
        if kind not in ("openai", "anthropic", "gemini"):
            raise ValueError("Unknown API adapter")
        if not base_url.startswith("https://") and transport is None:
            raise ValueError("Live credentials require HTTPS")
        self.kind, self.base_url, self.key = kind, base_url.rstrip("/"), key
        self.timeout, self.transport = timeout, transport

    async def stream(self, messages, model, parameters):
        p = dict(parameters)
        if set(p) & {"model", "messages", "stream", "contents", "system", "systemInstruction", "stream_options"}:
            raise ValueError("Generation parameters cannot override model, scenario or streaming envelope")
        headers = {"Content-Type": "application/json"}
        if self.kind == "openai":
            url = self.base_url + "/chat/completions"
            body = {"model": model, "messages": messages, "stream": True, "stream_options": {"include_usage": True}, **p}
            headers["Authorization"] = "Bearer " + self.key
        elif self.kind == "anthropic":
            url = self.base_url + "/messages"
            body = {"model": model, "system": "\n".join(m["content"] for m in messages if m["role"] == "system"),
                    "messages": [m for m in messages if m["role"] != "system"], "stream": True, **p}
            body.pop("seed", None)
            headers.update({"x-api-key": self.key, "anthropic-version": "2023-06-01"})
        else:
            url = self.base_url + f"/models/{model}:streamGenerateContent?alt=sse"
            body = {"systemInstruction": {"parts": [{"text": "\n".join(m["content"] for m in messages if m["role"] == "system")}]},
                    "contents": [{"role": "model" if m["role"] == "assistant" else "user", "parts": [{"text": m["content"]}]} for m in messages if m["role"] != "system"],
                    "generationConfig": p}
            headers["x-goog-api-key"] = self.key
        try:
            async with httpx.AsyncClient(timeout=httpx.Timeout(self.timeout), transport=self.transport) as client:
                async with asyncio.timeout(self.timeout):
                    async with client.stream("POST", url, headers=headers, json=body) as response:
                        if response.status_code >= 400:
                            raise classify(response.status_code, response.headers.get("retry-after"))
                        completed = False
                        async for payload in sse(response.aiter_lines()):
                            if payload == "[DONE]":
                                completed = True
                                break
                            try:
                                obj = json.loads(payload)
                            except json.JSONDecodeError as exc:
                                raise ProviderError("malformed_stream") from exc
                            if "error" in obj:
                                raise ProviderError("stream_error", True)
                            if self.kind == "openai":
                                for choice in obj.get("choices", []):
                                    if choice.get("finish_reason") is not None:
                                        completed = True
                                    content = choice.get("delta", {}).get("content")
                                    if isinstance(content, str) and content:
                                        yield Event(text=content)
                                if obj.get("usage"):
                                    yield Event(usage=normalize_openai(obj["usage"]))
                            elif self.kind == "anthropic":
                                if obj.get("type") == "message_stop":
                                    completed = True
                                if obj.get("type") == "content_block_delta":
                                    delta = obj.get("delta", {})
                                    if delta.get("type") == "text_delta":
                                        yield Event(text=delta.get("text", ""))
                                usage = obj.get("usage", obj.get("message", {}).get("usage", {}))
                                normalized = {}
                                if "input_tokens" in usage:
                                    normalized.update(input=usage["input_tokens"] + usage.get("cache_read_input_tokens", 0) + usage.get("cache_creation_input_tokens", 0),
                                                      cached=usage.get("cache_read_input_tokens", 0), cache_write=usage.get("cache_creation_input_tokens", 0))
                                if "output_tokens" in usage:
                                    # Thinking is included; retain as output when not separately reported.
                                    normalized["output"] = usage["output_tokens"]
                                if normalized:
                                    yield Event(usage=normalized)
                            else:
                                for candidate in obj.get("candidates", []):
                                    if candidate.get("finishReason"):
                                        completed = True
                                    for part in candidate.get("content", {}).get("parts", []):
                                        if part.get("text") and not part.get("thought", False):
                                            yield Event(text=part["text"])
                                usage = obj.get("usageMetadata")
                                if usage:
                                    fields = {"promptTokenCount":"input", "candidatesTokenCount":"output", "thoughtsTokenCount":"reasoning", "cachedContentTokenCount":"cached"}
                                    yield Event(usage={target:usage[source] for source,target in fields.items() if source in usage})
                        if not completed:
                            raise ProviderError("incomplete_stream", True)
        except (httpx.TimeoutException, TimeoutError) as exc:
            raise ProviderError("timeout", True) from exc
        except httpx.TransportError as exc:
            raise ProviderError("network", True) from exc


class MockProvider:
    is_mock = True

    def __init__(self, failures=None):
        self.failures = list(failures or [])
        self.calls = 0

    async def stream(self, messages, model, parameters):
        self.calls += 1
        if self.failures:
            raise self.failures.pop(0)
        text = "Mình là Mây, nhân vật AI thử nghiệm. Chuyện này nghe như chiếc bánh mì đang học bay!"
        for chunk in re.findall(r".{1,13}", text):
            await asyncio.sleep(0)
            yield Event(text=chunk)
        yield Event(usage={"input": sum(len(m["content"].encode("utf-8")) for m in messages), "output": 40, "reasoning": 0, "cached": 0, "cache_write": 0})
