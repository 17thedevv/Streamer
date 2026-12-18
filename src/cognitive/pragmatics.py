"""Compact operator guidance and explicitly attributed framing; no intent inference."""
from typing import Literal
from pydantic import Field,field_validator
from .contracts import Strict,redact

class PragmaticGuidance(Strict):
    version: str=Field(min_length=1,max_length=60)
    guidance: str=Field(min_length=1,max_length=1100)

class SituationFrame(Strict):
    kind: Literal['unspecified','simulated_livestream','fictional']='unspecified'
    description: str=Field(default='',max_length=180)

    @field_validator('description')
    @classmethod
    def no_identifiers(cls,value):
        if redact(value)!=value:raise ValueError('Scenario description contains identifier-like content')
        return value

def framing(frame):
    frame=SituationFrame.model_validate(frame.model_dump() if isinstance(frame,SituationFrame) else frame)
    return {'runtime_facts':{'interaction':'text','physical_sensors':False,'external_broadcast_verified':False},'scenario':{**frame.model_dump(),'status':'operator_assumption_not_external_fact'},'unknown':['physical_location','physical_activity']}
