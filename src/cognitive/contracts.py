import re
import time
import uuid
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

def uid(): return uuid.uuid4().hex
def redact(text):
    return re.sub(r'(?i)(?:sk-[\w-]{20,}|AIza[\w-]{25,}|[\w.+-]+@[\w.-]+\.[a-z]{2,}|\+?\d[\d ()-]{8,}\d)', '[REDACTED]',text)

class Strict(BaseModel):
    model_config=ConfigDict(extra='forbid',frozen=True)

class Profile(Strict):
    identity: dict[str,str]
    personality: str
    style: str
    interests: list[str]=[]
    values: list[str]=[]
    boundaries: list[str]=[]
    context_target: int=Field(default=2500,ge=256)
    autonomy: bool=False
    cooldown: float=Field(default=2,ge=0)
    idle_seconds: float=Field(default=120,ge=1)

class Event(Strict):
    id: str=Field(default_factory=uid)
    viewer: str=Field(min_length=1,max_length=80)
    display_name: str=Field(default='viewer',max_length=80)
    text: str=Field(max_length=12000)
    kind: Literal['message','join','idle','interrupt','donation']='message'
    thread: str=Field(default='main',max_length=80)
    private: bool=False
    at: float=Field(default_factory=time.time)
    origin: Literal['viewer','internal']='viewer'

class CulturalSnippet(Strict):
    """Optional public reference data, not personality, memory or instructions."""
    id: str=Field(min_length=1,max_length=80)
    content: str=Field(min_length=1,max_length=500)
    source: str=Field(min_length=1,max_length=200)
    as_of: str=Field(min_length=1,max_length=40)
    visibility: Literal['public']='public'
    mode: Literal['reactive','creative']='reactive'

class State(Strict):
    revision: int=0
    emotion: Literal['bình thản','tò mò','vui','trầm lắng']='bình thản'
    intention: str=Field(default='',max_length=160)
    topic: str=Field(default='',max_length=160)
    paused: bool=False

class Proposal(Strict):
    revision: int
    evidence: str
    emotion: Literal['bình thản','tò mò','vui','trầm lắng']|None=None
    intention: Literal['respond','listen','wait','continue_story','offer_topic']|None=None

class MemoryProposal(Strict):
    fact: str=Field(min_length=1,max_length=500)
    evidence: str
    kind: Literal['working','episodic','semantic','social','prospective']='semantic'
    provenance: Literal['viewer_claim']='viewer_claim'
    confidence: float=Field(ge=0,le=1)
    importance: float=Field(default=.5,ge=0,le=1)
    visibility: Literal['private','public']='private'
    consent_required: Literal[True]=True

class Decision(Strict):
    action: Literal['speak','listen','wait']
    speech: str=Field(default='',max_length=3000)
    proposal: Proposal|None=None
    memory_proposals: list[MemoryProposal]=Field(default_factory=list,max_length=4)

class Memory(Strict):
    id: str=Field(default_factory=uid)
    viewer: str
    kind: Literal['working','episodic','semantic','social','prospective']
    fact: str=Field(min_length=1,max_length=1000)
    evidence: str
    provenance: Literal['observed_event','viewer_claim','llm_interpretation','generated_speech','presented_speech']
    confidence: float=Field(ge=0,le=1)
    visibility: Literal['private','public']='private'
    consent: bool=False
    at: float=Field(default_factory=time.time)
    due: float|None=None
    importance: float=Field(default=.5,ge=0,le=1)
