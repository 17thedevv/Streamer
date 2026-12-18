import asyncio
import json
import httpx
import pytest
from src.providers import HTTPProvider, ProviderError
from src.cost_model import D, Price, token_cost
from scripts.prepare_gemini_phase02 import select_subset
from src.benchmark.schema import Case
from pathlib import Path


def test_native_gemini_wire_stream_and_cumulative_usage():
    def handler(request):
        assert request.headers['x-goog-api-key']=='synthetic-test-only'
        assert request.url.path.endswith('/models/test-model:streamGenerateContent')
        assert request.url.params['alt']=='sse'
        body=json.loads(request.content)
        assert body['systemInstruction']['parts'][0]['text']=='AI character'
        assert [m['role'] for m in body['contents']]==['user','model','user']
        assert body['generationConfig']['maxOutputTokens']==512
        frames=[{'candidates':[{'content':{'parts':[{'text':'hidden','thought':True}]}}]},
                {'candidates':[{'content':{'parts':[{'text':'Chào bạn. '}]}}], 'usageMetadata':{'promptTokenCount':100,'candidatesTokenCount':4}},
                {'candidates':[{'finishReason':'STOP','content':{'parts':[{'text':'Mưa vui ghê.'}]}}],
                 'usageMetadata':{'promptTokenCount':100,'candidatesTokenCount':10,'thoughtsTokenCount':20,'cachedContentTokenCount':40}}]
        return httpx.Response(200,text=''.join('data: '+json.dumps(f)+'\n\n' for f in frames))
    async def collect():
        p=HTTPProvider('gemini','https://example.test/v1beta','synthetic-test-only',transport=httpx.MockTransport(handler))
        messages=[{'role':r,'content':c} for r,c in [('system','AI character'),('user','Chào'),('assistant','Chào.'),('user','Mưa rồi')]]
        events=[e async for e in p.stream(messages,'test-model',{'maxOutputTokens':512})]
        usage={}
        for event in events:
            usage.update(event.usage)
        assert ''.join(e.text for e in events)=='Chào bạn. Mưa vui ghê.'
        assert usage==dict(input=100,output=10,reasoning=20,cached=40)
        assert token_cost(Price(D(1),D(4),D('.1')),100,10,20,40)==D('.000184')
    asyncio.run(collect())


def test_gemini_abrupt_stream_retains_failure_semantics():
    async def collect():
        transport=httpx.MockTransport(lambda r:httpx.Response(200,text='data: {"candidates":[{"content":{"parts":[{"text":"Nửa câu"}]}}]}\n\n'))
        p=HTTPProvider('gemini','https://example.test/v1beta','synthetic',transport=transport)
        return [e async for e in p.stream([{'role':'user','content':'hi'}],'test',{})]
    with pytest.raises(ProviderError,match='incomplete_stream'):
        asyncio.run(collect())


def test_representative_subset_never_includes_holdout():
    cases=[Case.model_validate_json(line) for p in Path('benchmarks/datasets').glob('*.jsonl') for line in p.read_text(encoding='utf-8').splitlines()]
    subset=select_subset(cases)
    assert len(subset)==24 and len({c.id for c in subset})==24
    assert all(c.split=='dev' for c in subset)
    assert all(sum(c.category==k for c in subset)==4 for k in {c.category for c in cases})
