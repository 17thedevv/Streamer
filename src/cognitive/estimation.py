"""Offline input estimation; never a financial bound or provider token counter."""
import math
import json
from typing import Protocol

class Estimator(Protocol):
    name: str
    def estimate(self,text: str)->int: ...

class OfflineEstimator:
    def __init__(self,provider='generic'):
        self.name=provider+':offline-char-heuristic-v1'
        self.provider=provider
    def estimate(self,text):
        # Vietnamese/non-ASCII gets a deliberately larger allowance than ASCII.
        # A local native tokenizer can implement this interface later without HTTP.
        return math.ceil(sum(.5 if ord(c)>127 else .25 for c in text))+8

def estimate_messages(messages,estimator):
    return estimator.estimate(json.dumps(messages,ensure_ascii=False,separators=(',',':')))+32
