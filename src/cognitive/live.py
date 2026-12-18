"""Phase-specific launch policy; credentials and billing evidence stay local."""
import json
import os
from pathlib import Path
from datetime import datetime, timezone
from src.cost_model import D

ROOT=Path(__file__).resolve().parents[2]
PRIVATE=ROOT/'artifacts/private/phase051'
CAP_USD=D(5000)/D(60000)  # Authorization allowance, not a spot FX quote.

def validate_authorization(auth,model):
    if auth.get('phase')!='0.5.1' or not auth.get('owner_authorized'):
        raise ValueError('Phase 0.5.1 authorization required')
    for key in ('billing_verified','permissions_verified','credit_verified','ceilings_verified','auto_reload_disabled','model_verified'):
        if auth.get(key) is not True:raise ValueError('Unverified prerequisite: '+key)
    expiry=datetime.fromisoformat(auth['valid_until'].replace('Z','+00:00'))
    if expiry.tzinfo is None or expiry<=datetime.now(timezone.utc):raise ValueError('Authorization evidence expired')
    limits=auth.get('limits_usd',{})
    if set(limits)!={'run','daily','monthly'} or any(not D(v).is_finite() or not 0<D(v)<=CAP_USD for v in limits.values()):
        raise ValueError('Phase cap exceeds 5000 VND conservative allowance')
    if model not in auth.get('allowed_models',[]):raise ValueError('Model not authorized')
    if not 0<auth['input_ceiling']<=32768 or not 0<auth['output_ceiling']<=1024:
        raise ValueError('Invalid token ceilings')
    if not all(D(auth['price'].get(k,0)).is_finite() and D(auth['price'].get(k,0))>0 for k in ('input','output')):
        raise ValueError('Verified positive rates required')

def load_key():
    key=os.environ.get('GEMINI_API_KEY')
    if not key and (ROOT/'.env').exists():
        for line in (ROOT/'.env').read_text(encoding='utf-8').splitlines():
            if line.startswith('GEMINI_API_KEY='):key=line.split('=',1)[1].strip().strip('\"\'')
    if not key:raise ValueError('GEMINI_API_KEY missing')
    return key
