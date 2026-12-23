"""Prepare Nguyệt-specific controlled development comparisons without inference."""
import argparse
from contextlib import closing
import hashlib
import json
from pathlib import Path

import yaml

from src.cognitive.context import build, compile_messages
from src.cognitive.context_experiment import compare_contexts
from src.cognitive.contracts import Event
from src.cognitive.nguyet import configuration
from src.cognitive.store import Store


def prepare():
    root=Path(__file__).resolve().parents[1]
    corpus=json.loads((root/'benchmarks/development/nguyet-character.json').read_text(encoding='utf-8'))
    profile,guidance,frame=configuration()
    values=list(profile.values)
    values[2]=corpus['worldview']
    treatment=profile.model_copy(update={'values':values})
    results=[]
    for case,turns,criterion in corpus['situations']:
        store=Store(':memory:',profile)
        with closing(store.db):
            for index,text in enumerate(turns[:-1]):
                speaker,sep,content=text.partition(': ')
                viewer=speaker.casefold() if sep and case=='group' else 'an'
                store.observe(Event(id=f'{case}-{index}',viewer=viewer,text=content if sep and case=='group' else text,
                                    private=case!='group',at=index))
            event=Event(id=f'{case}-target',viewer='an',text=turns[-1],private=case!='group',at=len(turns))
            arms={name:build(p,store,event,pragmatics=guidance,frame=frame)
                  for name,p in (('original',profile),('worldview',treatment))}
            changed=[a['layer'] for a,b in zip(arms['original']['included'],arms['worldview']['included']) if a!=b]
            assert changed==['core_identity']
            assert compile_messages(arms['original'])[1]==compile_messages(arms['worldview'])[1]
            variants=compare_contexts(profile,store,event,guidance=guidance,frame=frame)
            results.append({'case':case,'worldview_changed_layers':changed,'human_criterion':criterion,
                            'baseline_tokens':variants['baseline']['used'],'extended_tokens':variants['extended']['used']})
    fingerprint=hashlib.sha256(treatment.model_dump_json().encode()).hexdigest()
    return treatment,{'status':'VERIFIED offline compilation','human_quality':'NOT RUN',
                      'treatment_profile_sha256':fingerprint,'situations':results}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--profile-output',type=Path,help='Save the opt-in mock profile to a new file')
    args=parser.parse_args()
    profile,evidence=prepare()
    if args.profile_output:
        with args.profile_output.open('x',encoding='utf-8') as output:
            yaml.safe_dump(profile.model_dump(),output,allow_unicode=True,sort_keys=False)
    print(json.dumps(evidence,indent=2))


if __name__=='__main__':
    main()
