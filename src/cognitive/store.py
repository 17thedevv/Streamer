import hashlib
import json
import re
import sqlite3
import time
from contextlib import contextmanager
from .contracts import Event, Memory, State, redact, uid

class Conflict(ValueError): pass

class Store:
    def __init__(self,path,profile):
        self.db=sqlite3.connect(path,isolation_level=None)
        self.db.executescript('''
        CREATE TABLE IF NOT EXISTS state(id INTEGER PRIMARY KEY,profile TEXT,value TEXT);
        CREATE TABLE IF NOT EXISTS events(id TEXT PRIMARY KEY,viewer TEXT,value TEXT);
        CREATE TABLE IF NOT EXISTS viewers(id TEXT PRIMARY KEY,name TEXT,summary TEXT);
        CREATE TABLE IF NOT EXISTS memories(id TEXT PRIMARY KEY,viewer TEXT,value TEXT);
        CREATE TABLE IF NOT EXISTS utterances(id TEXT PRIMARY KEY,event TEXT,viewer TEXT,generated TEXT,presented TEXT,status TEXT);
        CREATE TABLE IF NOT EXISTS traces(id TEXT PRIMARY KEY,viewer TEXT,value TEXT);
        ''')
        fingerprint=hashlib.sha256(profile.model_dump_json().encode()).hexdigest()
        row=self.db.execute('SELECT profile FROM state WHERE id=1').fetchone()
        if row and row[0]!=fingerprint: raise Conflict('Profile differs: use another character database')
        self.db.execute('INSERT OR IGNORE INTO state VALUES(1,?,?)',(fingerprint,State().model_dump_json()))
        self.db.execute("UPDATE utterances SET status='interrupted' WHERE status IN ('generating','presenting')")

    @contextmanager
    def transaction(self):
        self.db.execute('BEGIN IMMEDIATE')
        try:
            yield
            self.db.execute('COMMIT')
        except BaseException:
            self.db.execute('ROLLBACK');raise

    def state(self): return State.model_validate_json(self.db.execute('SELECT value FROM state WHERE id=1').fetchone()[0])

    def mutate(self,revision,**changes):
        with self.transaction():
            current=self.state()
            if revision!=current.revision: raise Conflict('Stale revision')
            if set(changes)-{'emotion','intention','topic','paused'}: raise ValueError('Protected state')
            updated=State.model_validate({**current.model_dump(),**changes,'revision':revision+1})
            self.db.execute('UPDATE state SET value=? WHERE id=1',(updated.model_dump_json(),))
        return updated

    def observe(self,event):
        safe=Event.model_validate({**event.model_dump(),'text':redact(event.text),'display_name':redact(event.display_name)})
        with self.transaction():
            inserted=self.db.execute('INSERT OR IGNORE INTO events VALUES(?,?,?)',(safe.id,safe.viewer,safe.model_dump_json())).rowcount
            if inserted:
                self.db.execute("INSERT INTO viewers VALUES(?,?,'No closeness inferred') ON CONFLICT(id) DO UPDATE SET name=excluded.name",(safe.viewer,safe.display_name))
                self.db.execute('DELETE FROM utterances WHERE rowid NOT IN (SELECT rowid FROM utterances ORDER BY rowid DESC LIMIT 200)')
                self.db.execute("DELETE FROM events WHERE rowid NOT IN (SELECT rowid FROM events ORDER BY rowid DESC LIMIT 200) AND id NOT IN (SELECT json_extract(value,'$.evidence') FROM memories) AND id NOT IN (SELECT event FROM utterances)")
        return bool(inserted),safe

    def history(self,viewer,thread,public=False):
        query='SELECT value FROM events'+('' if public else ' WHERE viewer=?')+' ORDER BY rowid DESC LIMIT 40'
        events=[Event.model_validate_json(r[0]) for r in self.db.execute(query,() if public else (viewer,)).fetchall()[::-1]]
        return [e for e in events if e.thread==thread and (not public or not e.private)]

    def presented(self,viewer,public=False,thread='main'):
        query="SELECT u.presented,e.value FROM utterances u JOIN events e ON e.id=u.event WHERE u.presented!=''"+('' if public else ' AND u.viewer=?')+' ORDER BY u.rowid DESC LIMIT 16'
        rows=self.db.execute(query,() if public else (viewer,)).fetchall()[::-1]
        return [text for text,event in rows if Event.model_validate_json(event).thread==thread and (not public or not Event.model_validate_json(event).private)]

    def memories(self,viewer=None):
        rows=self.db.execute('SELECT value FROM memories'+(' WHERE viewer=?' if viewer is not None else ''),() if viewer is None else (viewer,))
        return [Memory.model_validate_json(r[0]) for r in rows]

    def social(self,viewer):
        row=self.db.execute('SELECT name,summary FROM viewers WHERE id=?',(viewer,)).fetchone()
        return {'viewer_id':viewer,'display_name':row[0] if row else viewer,'relationship':row[1] if row else 'Unknown viewer'}

    def relationship(self,viewer,summary):
        if redact(summary)!=summary or len(summary)>500:raise ValueError('Invalid relationship summary')
        if not self.db.execute('UPDATE viewers SET summary=? WHERE id=?',(summary,viewer)).rowcount:raise ValueError('Unknown viewer')

    def admit(self,memory,authority='viewer'):
        memory=Memory.model_validate(memory.model_dump())
        row=self.db.execute('SELECT value FROM events WHERE id=?',(memory.evidence,)).fetchone()
        if not row: raise ValueError('Missing evidence')
        event=Event.model_validate_json(row[0])
        if event.viewer!=memory.viewer or not memory.consent or redact(memory.fact)!=memory.fact: raise ValueError('Ownership, consent or privacy')
        if memory.provenance not in ('viewer_claim','observed_event') or authority not in ('viewer','operator'): raise ValueError('Generated content is not an observed fact')
        if memory.provenance=='observed_event' and authority!='operator': raise ValueError('Claims are not observations')
        if event.private and memory.visibility=='public': raise ValueError('Private source')
        self.db.execute('INSERT INTO memories VALUES(?,?,?)',(memory.id,memory.viewer,memory.model_dump_json()))
        return memory

    def retrieve(self,viewer,query,public=False,limit=8):
        words=set(re.findall(r'\w+',query.casefold()))
        def rank(m): return (int(m.kind=='prospective' and m.due is not None and m.due<=time.time()),len(words & set(re.findall(r'\w+',m.fact.casefold()))),m.at)
        eligible=[m for m in self.memories(viewer) if m.consent and m.confidence>=.8 and (not public or m.visibility=='public') and (rank(m)[0] or rank(m)[1])]
        return sorted(eligible,key=rank,reverse=True)[:limit]

    def utterance(self,event,text):
        identity=uid();self.db.execute("INSERT INTO utterances VALUES(?,?,?,?,'','generating')",(identity,event.id,event.viewer,redact(text)));return identity

    def trace(self,viewer,data):
        self.db.execute('INSERT INTO traces VALUES(?,?,?)',(uid(),viewer,json.dumps(data,ensure_ascii=False)))
        self.db.execute('DELETE FROM traces WHERE rowid NOT IN (SELECT rowid FROM traces ORDER BY rowid DESC LIMIT 100)')

    def forget(self,viewer):
        with self.transaction():
            for table in ('utterances','events','memories','traces'): self.db.execute(f'DELETE FROM {table} WHERE viewer=?',(viewer,))
            self.db.execute('DELETE FROM viewers WHERE id=?',(viewer,))
            self.db.execute('DELETE FROM traces')
            current=self.state();self.db.execute('UPDATE state SET value=? WHERE id=1',(State(revision=current.revision+1,paused=current.paused).model_dump_json(),))

    def reset(self):
        for (viewer,) in self.db.execute('SELECT id FROM viewers').fetchall(): self.forget(viewer)
        current=self.state();self.mutate(current.revision,emotion='bình thản',intention='',topic='',paused=False)
