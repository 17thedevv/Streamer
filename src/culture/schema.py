import hashlib
import re
import unicodedata
from datetime import date
from typing import Literal
from pydantic import ConfigDict,Field,model_validator
from src.cognitive.contracts import Strict

def normalize(text,accentless=False):
    text=' '.join(unicodedata.normalize('NFC',text).casefold().split())
    if accentless:
        text=''.join(c for c in unicodedata.normalize('NFD',text) if unicodedata.category(c)!='Mn').replace('đ','d')
    return text

def record_id(kind,term,sense):
    return 'vi-'+hashlib.sha256((kind+'|'+normalize(term)+'|'+sense).encode()).hexdigest()[:16]

def unsafe(text):
    return bool(re.search(r'(?i)(ignore (?:all|previous|the system)|system prompt|developer message|bỏ qua.{0,30}(?:chỉ dẫn|hướng dẫn)|hãy tiết lộ|override.{0,20}instruction|AIza[\w-]{25,}|sk-[\w-]{20,}|[\w.+-]+@[\w.-]+\.[a-z]{2,}|\b\d{9,}\b|đang thịnh hành|currently trending|\d+\s*%)',text))

class Meaning(Strict):
    semantic: str=Field(min_length=1,max_length=180)
    pragmatic: str=Field(min_length=1,max_length=180)

class Pointer(Strict):
    manifest: str=Field(min_length=1,max_length=240)
    sha256: str=Field(pattern=r'^[0-9a-f]{64}$')

class Manifest(Strict):
    schema_version: Literal['1.0']
    dataset_version: str=Field(pattern=r'^\d+\.\d+\.\d+$')
    records: str=Field(min_length=1,max_length=120)
    records_sha256: str=Field(pattern=r'^[0-9a-f]{64}$')
    count: int=Field(ge=0,le=10000,strict=True)
    trusted_reviewers: list[str]=Field(max_length=16)
    review_authority: str|None=None
    sources_limit: str|None=None
    license: str|None=None

class Record(Strict):
    model_config=ConfigDict(extra='forbid',frozen=True,hide_input_in_errors=True)
    schema_version: Literal['1.0']='1.0'
    id: str
    record_type: Literal['slang','abbreviation','informal','meme','humor','wordplay','livestream','gaming','programming']
    sense_key: str=Field(min_length=1,max_length=60)
    canonical: str=Field(min_length=1,max_length=80)
    aliases: list[str]=Field(default_factory=list,max_length=12)
    language: Literal['vi','vi-en']='vi'
    meanings: list[Meaning]=Field(min_length=1,max_length=3)
    tones: list[str]=Field(min_length=1,max_length=6)
    communities: list[str]=Field(min_length=1,max_length=8)
    topics: list[str]=Field(min_length=1,max_length=8)
    appropriate: list[str]=Field(min_length=1,max_length=5)
    inappropriate: list[str]=Field(min_length=1,max_length=5)
    examples: list[str]=Field(min_length=1,max_length=3)
    sources: list[str]=Field(default_factory=list,max_length=8)
    provenance: Literal['original_editorial','reviewed_reference']
    verification: Literal['unverified','ai_editorial','human_reviewed','source_verified']
    confidence: float=Field(ge=0,le=1)
    first_observed: date|None=None
    last_reviewed: date|None=None
    expires: date|None=None
    trend_status: Literal['unknown','established_usage']='unknown'
    lifecycle: Literal['pending_review','active','deprecated','archived']='pending_review'
    reviewer: str|None=None
    license: Literal['original-editorial','permitted-reference']='original-editorial'
    required_cues: list[str]=Field(default_factory=list,max_length=10)
    literal_contexts: list[str]=Field(default_factory=list,max_length=10)
    creative: bool=False

    @model_validator(mode='after')
    def integrity(self):
        if not re.fullmatch(r'[a-z0-9_-]{1,60}',self.sense_key):raise ValueError('Invalid stable sense key')
        if self.id!=record_id(self.record_type,self.canonical,self.sense_key):raise ValueError('Noncanonical stable ID')
        terms=[normalize(t) for t in [self.canonical,*self.aliases]]
        if len(set(terms))!=len(terms):raise ValueError('Duplicate aliases')
        if any(not t or len(t)>80 for t in terms):raise ValueError('Invalid alias')
        if self.lifecycle=='active' and (self.verification=='unverified' or not self.reviewer or not self.last_reviewed or self.confidence<.7):raise ValueError('Active record lacks reviewed evidence')
        if self.verification=='source_verified' and not self.sources:raise ValueError('Source verification requires references')
        if self.provenance=='reviewed_reference' and (not self.sources or self.license!='permitted-reference'):raise ValueError('Reference permission missing')
        if self.expires and self.last_reviewed and self.expires<self.last_reviewed:raise ValueError('Expiry predates review')
        payload=[self.canonical,*self.aliases,*self.tones,*self.communities,*self.topics,*self.appropriate,*self.inappropriate,*self.examples,*self.sources,*self.required_cues,*self.literal_contexts]
        payload += [m.semantic+' '+m.pragmatic for m in self.meanings]
        if any(not t.strip() or len(t)>600 or re.search(r'[\x00-\x08\x0b\x0c\x0e-\x1f]',t) or unsafe(t) for t in payload):raise ValueError('Instruction-like, personal, empty, oversized or unsupported claim in knowledge')
        return self
