import pytest
from src.cognitive.contracts import Profile, Event, Memory
from src.cognitive.store import Store, Conflict

def profile(): return Profile(identity={'name':'Test'},personality='curious',style='brief')

def test_revision_restart_and_protected_identity(tmp_path):
    path=tmp_path/'state.db';s=Store(path,profile());s.mutate(0,emotion='vui')
    with pytest.raises(Conflict): s.mutate(0,emotion='trầm lắng')
    with pytest.raises(ValueError): s.mutate(1,identity='overwrite')
    assert Store(path,profile()).state().emotion=='vui'
    with pytest.raises(Conflict): Store(path,profile().model_copy(update={'style':'changed'}))

def test_idempotency_and_viewer_separation():
    s=Store(':memory:',profile());e=Event(viewer='a',display_name='same',text='mint')
    assert s.observe(e)[0] and not s.observe(e)[0]
    s.observe(Event(viewer='b',display_name='same',text='tea'))
    assert len(s.history('a','main'))==1

def test_memory_privacy_evidence_and_delete():
    s=Store(':memory:',profile());e=Event(viewer='a',text='mint',private=True);s.observe(e)
    m=Memory(viewer='a',kind='semantic',fact='likes mint',evidence=e.id,provenance='viewer_claim',confidence=.9,consent=True)
    s.admit(m);assert s.retrieve('a','mint') and not s.retrieve('a','mint',True) and not s.retrieve('b','mint')
    for changes in ({'visibility':'public'},{'provenance':'llm_interpretation'},{'consent':False},{'viewer':'b'}):
        with pytest.raises(ValueError): s.admit(m.model_copy(update={'id':'other',**changes}))
    s.forget('a');assert not s.memories() and not s.history('a','main')

def test_sensitive_data_redaction():
    s=Store(':memory:',profile());e=Event(viewer='a',text='contact test@example.com');_,safe=s.observe(e)
    assert 'test@example.com' not in safe.text
    with pytest.raises(ValueError):s.admit(Memory(viewer='a',kind='social',fact='test@example.com',evidence=e.id,provenance='viewer_claim',confidence=1,consent=True))
