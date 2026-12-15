import asyncio
import json
import httpx
import pytest
from src.providers.api import HTTPProvider, ProviderError, classify, sse, normalize_openai


def run(coro):
    return asyncio.run(coro)


async def collect(provider):
    return [e async for e in provider.stream([{'role':'system','content':'AI'}, {'role':'user','content':'Chào'}], 'test', {'max_tokens':20})]


def transport(frames):
    return httpx.MockTransport(lambda request: httpx.Response(200,text='\n\n'.join('data: '+json.dumps(f) for f in frames)+'\n\n',headers={'content-type':'text/event-stream'}))


def test_openai_reasoning_not_spoken_or_double_counted():
    frames = [{'choices':[{'delta':{'reasoning_content':'hidden'}}]}, {'choices':[{'delta':{'content':'Chào.'}}]},
              {'usage':{'prompt_tokens':100,'completion_tokens':30,'completion_tokens_details':{'reasoning_tokens':10},'prompt_tokens_details':{'cached_tokens':50}}}, {'choices':[{'finish_reason':'stop'}]}]
    events = run(collect(HTTPProvider('openai','https://test/v1','synthetic',transport=transport(frames))))
    assert ''.join(e.text for e in events) == 'Chào.'
    assert events[-1].usage == dict(input=100,output=20,reasoning=10,cached=50)


def test_anthropic_input_cache_counts_and_usage_updates():
    frames = [{'type':'message_start','message':{'usage':{'input_tokens':20,'cache_read_input_tokens':50,'cache_creation_input_tokens':30}}},
              {'type':'content_block_delta','delta':{'type':'thinking_delta','thinking':'hidden'}},
              {'type':'content_block_delta','delta':{'type':'text_delta','text':'Chào.'}}, {'type':'message_delta','usage':{'output_tokens':15}}, {'type':'message_stop'}]
    events = run(collect(HTTPProvider('anthropic','https://test/v1','synthetic',transport=transport(frames))))
    assert events[0].usage['input'] == 100
    assert ''.join(e.text for e in events) == 'Chào.'
    assert events[-1].usage == {'output':15}


def test_gemini_thoughts_are_billed_separately():
    frames = [{'candidates':[{'finishReason':'STOP','content':{'parts':[{'text':'secret','thought':True},{'text':'Chào.'}]}}],
               'usageMetadata':{'promptTokenCount':100,'candidatesTokenCount':12,'thoughtsTokenCount':8,'cachedContentTokenCount':20}}]
    events = run(collect(HTTPProvider('gemini','https://test/v1beta','synthetic',transport=transport(frames))))
    assert ''.join(e.text for e in events) == 'Chào.'
    assert events[-1].usage['reasoning'] == 8


def test_http_classification_does_not_expose_body_or_key():
    provider = HTTPProvider('openai','https://test/v1','synthetic-key', transport=httpx.MockTransport(lambda request: httpx.Response(429,headers={'Retry-After':'7'},text='private error')))
    with pytest.raises(ProviderError) as error:
        run(collect(provider))
    assert error.value.kind == 'rate_limit' and error.value.retry_after == 7
    assert 'private' not in str(error.value)


def test_malformed_sse_is_error():
    provider = HTTPProvider('openai','https://test/v1','synthetic',transport=httpx.MockTransport(lambda request: httpx.Response(200,text='data: broken\n\n')))
    with pytest.raises(ProviderError,match='malformed_stream'):
        run(collect(provider))


def test_abrupt_eof_is_not_success():
    frames = [{'choices':[{'delta':{'content':'Half a reply'}}]}]
    with pytest.raises(ProviderError,match='incomplete_stream'):
        run(collect(HTTPProvider('openai','https://test/v1','synthetic',transport=transport(frames))))


def test_absent_reasoning_and_cache_are_unknown_not_verified_zero():
    assert normalize_openai({'prompt_tokens':100,'completion_tokens':20}) == {'input':100,'output':20}


def test_sse_comments_multiline_and_no_final_blank():
    async def lines():
        for line in [':comment','data: {','data: "x": 1','data: }','', 'data: final']:
            yield line
    async def consume():
        return [p async for p in sse(lines())]
    assert run(consume()) == ['{\n"x": 1\n}', 'final']


@pytest.mark.parametrize('status,kind,retry', [(401,'authentication',False),(400,'invalid_request',False),(408,'timeout',True),(503,'outage',True)])
def test_classify(status,kind,retry):
    error = classify(status)
    assert (error.kind,error.retryable) == (kind,retry)
