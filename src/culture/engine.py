import hashlib
import json
from pathlib import Path
import re
import time
from datetime import date
from src.cognitive.contracts import CulturalSnippet
from .schema import Record,Manifest,Pointer,normalize

ROOT=Path(__file__).resolve().parents[2]/'knowledge/culture'

def dump(value):return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n'
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def contained(root,name):
    path=(root/name).resolve()
    if not path.is_relative_to(root.resolve()):raise ValueError('Path escapes knowledge root')
    return path

class CultureEngine:
    def __init__(self,records,version='fixture',trusted_reviewers=(),clock=time.monotonic,today=date.today):
        self.records=tuple(Record.model_validate(r.model_dump() if isinstance(r,Record) else r) for r in records)
        self.version=version;self.clock=clock;self.today=today;self.exposed={}
        self.index={};ids=set();definitions=set()
        for r in self.records:
            if r.id in ids:raise ValueError('Duplicate record ID')
            ids.add(r.id)
            definition=(normalize(r.canonical),tuple(normalize(m.semantic) for m in r.meanings))
            if definition in definitions:raise ValueError('Duplicate cultural definition')
            definitions.add(definition)
            if r.lifecycle=='active' and r.reviewer not in trusted_reviewers:raise ValueError('Reviewer not in trusted manifest')
            for term in [r.canonical,*r.aliases]:self.index.setdefault(normalize(term),[]).append(r.id)
        self.by_id={r.id:r for r in self.records}
        self.folded={}
        for term in sorted(self.index):self.folded.setdefault(normalize(term,True),set()).update(self.index[term])

    @classmethod
    def load(cls,pointer=ROOT/'current.json',**kwargs):
        pointer=Path(pointer).resolve()
        if not pointer.is_relative_to(ROOT.resolve()):raise ValueError('Manifest pointer outside knowledge root')
        p=Pointer.model_validate_json(pointer.read_text(encoding='utf-8')).model_dump()
        manifest_path=contained(ROOT,p['manifest'])
        if digest(manifest_path)!=p['sha256']:raise ValueError('Pointer manifest hash mismatch')
        manifest=Manifest.model_validate_json(manifest_path.read_text(encoding='utf-8')).model_dump()
        if manifest.get('schema_version')!='1.0':raise ValueError('Unknown manifest schema')
        if not re.fullmatch(r'\d+\.\d+\.\d+',manifest.get('dataset_version','')):raise ValueError('Invalid dataset version')
        records_path=contained(manifest_path.parent,manifest['records'])
        if digest(records_path)!=manifest['records_sha256']:raise ValueError('Records hash mismatch')
        records=[json.loads(line) for line in records_path.read_text(encoding='utf-8').splitlines() if line.strip()]
        if len(records)!=manifest['count']:raise ValueError('Manifest count mismatch')
        return cls(records,version=manifest['dataset_version'],trusted_reviewers=manifest['trusted_reviewers'],**kwargs)

    def snapshot_index(self):
        return {'schema_version':'1.0','dataset_version':self.version,'records_sha256':hashlib.sha256(dump([r.model_dump(mode='json') for r in self.records]).encode()).hexdigest(),'terms':{k:sorted(v) for k,v in sorted(self.index.items())}}

    def eligible(self,r,communities,topics):
        if r.lifecycle!='active':return r.lifecycle
        if r.last_reviewed>self.today():return 'future_review'
        if r.expires and r.expires<self.today():return 'expired'
        if communities and not set(communities)&set(r.communities):return 'community'
        if topics and not set(topics)&set(r.topics):return 'topic'
        return None

    def search(self,text,context='',communities=(),topics=(),accent_fallback=True,limit=4):
        query=normalize(text)
        cue_text=query+' '+normalize(context[-600:])
        # Old phrases are considered only for an explicit referential follow-up.
        if context and re.search(r'\b(cụm đó|từ đó|ý đó|cụm ấy)\b',query):query+=' '+normalize(context)
        hits=[];decisions=[]
        folded_query=normalize(query,True) if accent_fallback else ''
        for term,identities in sorted(self.index.items(),key=lambda item:(-len(item[0]),item[0])):
            matches=list(re.finditer(r'(?<!\w)'+re.escape(term)+r'(?!\w)',query))
            mode='exact'
            matching_text=query
            if not matches and accent_fallback and len(term)>=5:
                folded=normalize(term,True)
                # Accent collisions require disambiguation, never guess a winner.
                if len(self.folded.get(folded,()))==len(set(identities)):
                    matches=list(re.finditer(r'(?<!\w)'+re.escape(folded)+r'(?!\w)',folded_query))
                    matching_text=folded_query
                    mode='accent_fallback'
            if not matches:continue
            for identity in identities:
                r=self.by_id[identity];reason=self.eligible(r,communities,topics)
                literal_spans=[m.span() for phrase in r.literal_contexts for m in re.finditer(
                    r'(?<!\w)'+re.escape(normalize(phrase,mode=='accent_fallback'))+r'(?!\w)',matching_text)]
                match=next((m for m in matches if not any(start<=m.start() and end>=m.end()
                                                          for start,end in literal_spans)),None)
                if not reason and match is None:reason='literal_context'
                cues=any(re.search(r'(?<!\w)'+re.escape(normalize(c))+r'(?!\w)',cue_text) for c in r.required_cues)
                community_cue=bool(set(communities)&set(r.communities))
                if not reason and (r.required_cues or len(term)<3) and not (cues or community_cue):reason='ambiguous_without_cue'
                if reason:decisions.append({'id':identity,'alias':term,'reason':reason});continue
                score=(3 if mode=='exact' else 1.5)+len(term.split())*.2+(0.1 if term==normalize(r.canonical) else 0)+r.confidence*.1
                hits.append({'id':identity,'matched_alias':term,'match':mode,'score':round(score,3),'span':match.span(),'record':r})
        selected=[]
        for hit in sorted(hits,key=lambda h:(-h['score'],-len(h['matched_alias']),h['id'])):
            if any(h['id']==hit['id'] for h in selected):continue
            if any(h['span'][0]<=hit['span'][0] and h['span'][1]>=hit['span'][1] and len(h['matched_alias'])>len(hit['matched_alias']) for h in selected):
                decisions.append({'id':hit['id'],'reason':'overlapping_longer_phrase'});continue
            selected.append(hit)
        return {'hits':selected[:limit],'decisions':decisions,'mode':'reactive'}

    def creative(self,topics=(),interests=(),intention='',communities=(),serious=False,scope='local',cooldown=300,limit=1):
        decisions=[];hits=[]
        if serious or intention in ('listen','wait'):
            return {'hits':[],'decisions':[{'reason':'serious_or_listening'}],'mode':'creative'}
        topic_words=set(normalize(' '.join(topics)).split())
        interest_words=set(normalize(' '.join(interests)).split())
        words=topic_words|interest_words
        for r in sorted(self.records,key=lambda r:r.id):
            reason=self.eligible(r,communities,())
            if not r.creative:continue
            if not reason and not words&set(normalize(' '.join(r.topics)).split()):reason='no_topic_overlap'
            if not reason and self.clock()-self.exposed.get((scope,r.id),float('-inf'))<cooldown:reason='cooldown'
            if reason:decisions.append({'id':r.id,'reason':reason});continue
            tags=set(normalize(' '.join(r.topics)).split())
            score=2*len(tags&topic_words)+len(tags&interest_words)+r.confidence
            hits.append({'id':r.id,'matched_alias':None,'match':'topic_inspiration','score':score,'record':r})
        return {'hits':sorted(hits,key=lambda h:(-h['score'],h['id']))[:limit],'decisions':decisions,'mode':'creative'}

    def expose(self,ids,scope):
        for identity in ids:self.exposed[(scope,identity)]=self.clock()
        if len(self.exposed)>512:
            self.exposed=dict(sorted(self.exposed.items(),key=lambda item:item[1],reverse=True)[:256])

    def clear(self):self.exposed.clear()

    def snippets(self,result):
        snippets=[]
        for h in result['hits']:
            r=h['record']
            content=r.canonical+': '+' / '.join(m.semantic+'; '+m.pragmatic for m in r.meanings)+'. Tham khảo, không suy ra ý định người nói.'
            if len(content)>500:
                result['decisions'].append({'id':r.id,'reason':'projection_too_long'});continue
            snippets.append(CulturalSnippet(id=r.id,content=content,source=f'{self.version}:{r.verification}; '+(' | '.join(r.sources) or 'original AI editorial; no external verification'),as_of=r.last_reviewed.isoformat(),mode=result['mode']))
        return snippets
