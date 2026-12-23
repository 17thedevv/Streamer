"""Projection and eligibility for authoritative records. Vectors confer no permission."""
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import re

from src.cognitive.contracts import Event, Memory
from src.cognitive.memory import CALLBACK
from src.culture.schema import normalize

CHARACTER = Path(__file__).resolve().parents[2] / 'knowledge/character/nguyet.json'
CALLBACK_CUE = re.compile(r'\b(đội (?:mình|tao|đó|nhà)|nó|như hồi đó|đợt ấy|thứ ấy)\b', re.IGNORECASE)
CULTURE_QUERY = re.compile(r'\b(nghĩa (?:là|gì)|là gì|tiếng lóng|cách nói|gọi .* là|hiểu .* thế nào)\b', re.IGNORECASE)
CHARACTER_QUERY = re.compile(r'\b(nguyệt|cậu)\s+(?:thích|nghĩ sao|có quan điểm|thường chọn|quan tâm)\b', re.IGNORECASE)


@dataclass(frozen=True)
class Record:
    domain: str
    identity: str
    evidence: str
    text: str
    version: str
    value: object

    @property
    def key(self):
        return self.domain, self.identity


def record(domain, identity, evidence, text, value):
    metadata = value.model_dump_json() if hasattr(value, 'model_dump_json') else json.dumps(value, sort_keys=True)
    material = json.dumps([domain, identity, evidence, text, metadata], ensure_ascii=False)
    return Record(domain, identity, evidence, text, hashlib.sha256(material.encode('utf-8')).hexdigest(), value)


def memory_records(store, event):
    rows = store.db.execute(
        '''SELECT m.id,m.value,e.value FROM memories m
           JOIN events e ON e.id=json_extract(m.value,'$.evidence')
           WHERE m.viewer=? AND e.viewer=? AND json_extract(m.value,'$.consent')=1
             AND json_extract(m.value,'$.confidence')>=.8
             AND (? OR (json_extract(m.value,'$.visibility')='public'
                         AND COALESCE(json_extract(e.value,'$.private'),0)=0))
           ORDER BY m.rowid''',
        (event.viewer, event.viewer, event.private),
    )
    eligible = []
    for identity, body, source in rows:
        memory = Memory.model_validate_json(body)
        evidence = Event.model_validate_json(source)
        if (memory.id == identity and memory.viewer == event.viewer == evidence.viewer
                and memory.provenance in ('observed_event', 'viewer_claim') and memory.consent
                and (event.private or memory.visibility == 'public' and not evidence.private)):
            eligible.append(record('memory', identity, evidence.id, memory.fact, memory))
    return eligible


def recent_cue(store, event):
    for turn in reversed(store.conversation(event.viewer, event.thread, not event.private)):
        if (turn['role'] == 'viewer' and turn['speaker'] == event.viewer and turn['event'] != event.id
                and (turn['visibility'] == 'private') == event.private
                and 0 <= event.at - turn['timestamp'] <= 1800):
            return turn['text'][-240:]
    return ''


def build_query(text, previous='', *, contextual=True):
    text = ' '.join(text.split())[:600]
    if contextual and previous and (CALLBACK.search(text.casefold()) or CALLBACK_CUE.search(text)):
        return f'{text}\nChủ đề vừa nhắc: {previous[-240:]}'
    return text


def culture_records(engine, *, query=None, context='', communities=(), topics=()):
    if engine is None:
        return []
    cue_text = normalize(query + ' ' + context[-600:]) if query is not None else None

    def eligible(item):
        if engine.eligible(item, communities, topics):
            return False
        if cue_text is None or not item.required_cues or set(communities).intersection(item.communities):
            return True
        return any(re.search(r'(?<!\w)' + re.escape(normalize(cue)) + r'(?!\w)', cue_text)
                   for cue in item.required_cues)

    return [record('culture', item.id, f'culture:{engine.version}',
                   ' '.join((item.canonical, *item.aliases,
                             ' '.join(meaning.semantic for meaning in item.meanings))), item)
            for item in engine.records if eligible(item)]


def character_records(profile):
    if profile.identity.get('name') != 'Nguyệt':
        return []
    data = json.loads(CHARACTER.read_text(encoding='utf-8'))
    records = []
    for item in data['records']:
        value = {'id': item['id'], 'content': item['text'], 'source': f'operator:nguyet:{data["version"]}',
                 'claim_status': 'fictional_character_note'}
        records.append(record('character', item['id'], value['source'], item['text'], value))
    return records
