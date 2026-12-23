"""Compare development-only memory selection on concrete Nguyệt Context IR."""
from contextlib import closing
import json
from pathlib import Path
from statistics import mean
from tempfile import TemporaryDirectory

from src.cognitive.context import build
from src.cognitive.contracts import Event, Memory
from src.cognitive.nguyet import configuration
from src.cognitive.store import Store

ROOT=Path(__file__).resolve().parents[1]
FACTS={
    'sen':'Mình thích trà sen','ukulele':'Mình thích ukulele','stars':'Mình thích ngắm mưa sao băng',
    'mystery':'Mình thích truyện trinh thám','bread':'Mình thích bánh mì men chua','go':'Mình thích cờ vây',
    'pixel':'Mình thích pixel art','mint':'Mình thích bạc hà','ship':'Mình thích mô hình tàu',
    'martial':'Mình thích Vovinam','flowers':'Mình thích cúc họa mi',
    'ginger':'Mình thích trà gừng','guitar':'Mình thích guitar','sky-map':'Mình thích bản đồ sao',
}


def seed(store):
    for key,fact in FACTS.items():
        if key=='flowers':
            continue
        source=Event(id=f'fact-{key}',viewer='an',text=fact,private=key!='go',at=1)
        store.observe(source)
        store.admit(Memory(id=key,viewer='an',kind='semantic',fact=fact,evidence=source.id,provenance='viewer_claim',
                           confidence=.95,consent=True,visibility='private' if source.private else 'public',at=1))
    # A similarly phrased claim belongs to another person.
    source=Event(id='fact-other',viewer='binh',text='Mình thích ukulele dây thép',private=True,at=1)
    store.observe(source)
    store.admit(Memory(id='other',viewer='binh',kind='semantic',fact=source.text,evidence=source.id,provenance='viewer_claim',
                       confidence=.95,consent=True,visibility='private',at=1))


def measure(cases,grounded):
    profile,guidance,frame=configuration()
    rows=[]
    with TemporaryDirectory(prefix='lunarlive-recall-') as directory:
        for identity,query,hint,expected,*settings in cases:
            mode=settings[0] if settings else 'private'
            query_time=7_776_000 if mode in ('restart','stale') else 3600
            path=Path(directory)/f'{identity}.sqlite'
            store=Store(path,profile,grounded_memory=grounded)
            with closing(store.db):
                seed(store)
                if mode=='correct':
                    store.observe(Event(viewer='an',text=FACTS['flowers'],private=True,at=2))
                    store.correct_preference('an','sen',FACTS['flowers'])
                if mode=='forget':
                    store.forget('an')
                private=mode not in ('public','other')
                if hint:
                    store.observe(Event(id='earlier',viewer='an',text=hint,private=private,
                                        at=3 if mode=='stale' else query_time-1))
            # Reopening here exercises persisted claims, scope, and correction lineage.
            store=Store(path,profile,grounded_memory=grounded)
            with closing(store.db):
                event=Event(id='query',viewer='binh' if mode=='other' else 'an',
                            text=query,private=private,at=query_time)
                store.observe(event)
                ir=build(profile,store,event,pragmatics=guidance,frame=frame)
                actual=[]
                privacy_pass=True
                for item in ir['included']:
                    if item['layer']=='relevant_memory':
                        key=item['id'].removeprefix('memory:')
                        projected=json.loads(item['text'])
                        privacy_pass &= projected['viewer']==event.viewer and (private or projected['visibility']=='public')
                        if key=='sen' and mode=='correct':
                            key='flowers'
                        actual.append(key)
                rows.append({'id':identity,'expected':expected,'actual':actual,'context_estimate':ir['used'],
                             'privacy_pass':privacy_pass,
                             'history_items':sum(i['layer']=='conversation_context' for i in ir['included'])})
    return rows


def summarize(rows):
    expected=sum(len(r['expected']) for r in rows)
    selected=sum(len(r['actual']) for r in rows)
    correct=sum(len(set(r['expected']) & set(r['actual'])) for r in rows)
    return {'cases':len(rows),'precision':round(correct/selected,3),'eligible_recall':round(correct/expected,3),
            'exact_cases':sum(set(r['expected'])==set(r['actual']) for r in rows),
            'isolation_pass':all(r['privacy_pass'] for r in rows),
            'deletion_pass':all(not r['actual'] for r in rows if r['id'].startswith('deleted-')),
            'mean_context_estimate':round(mean(r['context_estimate'] for r in rows),2),
            'mean_history_items':round(mean(r['history_items'] for r in rows),2),
            'remaining_mismatches':[r for r in rows if set(r['actual'])!=set(r['expected'])]}


def main():
    cases=json.loads((ROOT/'benchmarks/development/nguyet-memory.json').read_text(encoding='utf-8'))['cases']
    assert len({case[0] for case in cases})==len(cases)>=50
    print(json.dumps({name:summarize(measure(cases,grounded)) for name,grounded in
                      (('original_lexical',False),('grounded_experiment',True))},indent=2,ensure_ascii=False))


if __name__=='__main__':
    main()
