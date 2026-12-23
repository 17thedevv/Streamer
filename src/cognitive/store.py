import hashlib
import json
import re
import sqlite3
import time
from contextlib import contextmanager
from .contracts import Event, Memory, State, redact, uid

RECEIPT_LIMIT=4096

class Conflict(ValueError):
    def __init__(self,code,**details):
        super().__init__(code)
        self.code,self.details=code,details

class Store:
    def __init__(self,path,profile,*,grounded_memory=False):
        self.db=sqlite3.connect(path,isolation_level=None)
        self.grounded_memory=grounded_memory
        try:
            self.initialize(profile)
        except BaseException:
            self.db.close()
            raise

    def initialize(self,profile):
        self.db.executescript('''
        CREATE TABLE IF NOT EXISTS state(id INTEGER PRIMARY KEY,profile TEXT,value TEXT);
        CREATE TABLE IF NOT EXISTS events(id TEXT PRIMARY KEY,viewer TEXT,value TEXT);
        CREATE TABLE IF NOT EXISTS viewers(id TEXT PRIMARY KEY,name TEXT,summary TEXT);
        CREATE TABLE IF NOT EXISTS memories(id TEXT PRIMARY KEY,viewer TEXT,value TEXT);
        CREATE TABLE IF NOT EXISTS utterances(id TEXT PRIMARY KEY,event TEXT,viewer TEXT,generated TEXT,presented TEXT,status TEXT);
        CREATE TABLE IF NOT EXISTS traces(id TEXT PRIMARY KEY,viewer TEXT,value TEXT);
        CREATE TABLE IF NOT EXISTS timeline(seq INTEGER PRIMARY KEY AUTOINCREMENT,ref TEXT UNIQUE,event TEXT,role TEXT,at REAL);
        CREATE TABLE IF NOT EXISTS dependencies(kind TEXT,record TEXT,source TEXT,UNIQUE(kind,record,source));
        CREATE TABLE IF NOT EXISTS candidates(id TEXT PRIMARY KEY,viewer TEXT,event TEXT,value TEXT);
        CREATE TABLE IF NOT EXISTS summary_policy(viewer TEXT PRIMARY KEY,visibility TEXT,sources TEXT);
        CREATE TABLE IF NOT EXISTS event_receipts(id TEXT PRIMARY KEY,viewer TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS state_focus(id INTEGER PRIMARY KEY,viewer TEXT,thread TEXT,private INTEGER);
        CREATE TABLE IF NOT EXISTS scoped_state(viewer TEXT,thread TEXT,private INTEGER,value TEXT,
            PRIMARY KEY(viewer,thread,private));
        ''')
        fingerprint=hashlib.sha256(profile.model_dump_json().encode()).hexdigest()
        self.character_id='character:'+fingerprint[:16]
        self.character_name=profile.identity.get('name','AI')
        row=self.db.execute('SELECT profile FROM state WHERE id=1').fetchone()
        if row and row[0]!=fingerprint:raise Conflict('Profile differs: use another character database')
        self.db.execute('INSERT OR IGNORE INTO state VALUES(1,?,?)',(fingerprint,State().model_dump_json()))
        self.db.execute("UPDATE utterances SET status='interrupted' WHERE status IN ('generating','presenting')")
        self.db.execute('DELETE FROM candidates')
        self.prune_utterances()
        self.db.execute('INSERT OR IGNORE INTO event_receipts SELECT id,viewer FROM events ORDER BY rowid DESC LIMIT ?', (RECEIPT_LIMIT,))
        # Legacy viewer rows can be ordered by journal sequence. Historical speech
        # lacking a presentation sequence is excluded rather than inventing chronology.
        for identity,value in self.db.execute("""SELECT id,value FROM events
            WHERE json_extract(value,'$.kind')='message' AND COALESCE(json_extract(value,'$.origin'),'viewer')='viewer'
              AND NOT EXISTS (SELECT 1 FROM timeline WHERE ref='event:' || events.id)
            ORDER BY rowid""").fetchall():
            event=Event.model_validate_json(value)
            if event.kind=='message':self.db.execute("INSERT OR IGNORE INTO timeline(ref,event,role,at) VALUES(?,?,'viewer',?)",('event:'+identity,identity,event.at))

    @contextmanager
    def transaction(self):
        self.db.execute('BEGIN IMMEDIATE')
        try:
            yield
            self.db.execute('COMMIT')
        except BaseException:
            if self.db.in_transaction:self.db.execute('ROLLBACK')
            raise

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
            if self.db.execute('SELECT 1 FROM events WHERE id=?',(safe.id,)).fetchone():
                return False,safe
            inserted=self.db.execute('INSERT OR IGNORE INTO event_receipts VALUES(?,?)',(safe.id,safe.viewer)).rowcount
            if inserted:
                self.db.execute('INSERT INTO events VALUES(?,?,?)',(safe.id,safe.viewer,safe.model_dump_json()))
                self.db.execute('DELETE FROM event_receipts WHERE rowid IN '
                                '(SELECT rowid FROM event_receipts ORDER BY rowid DESC LIMIT -1 OFFSET ?)',
                                (RECEIPT_LIMIT,))
                if safe.origin=='viewer' and safe.kind=='message':self.db.execute("INSERT INTO timeline(ref,event,role,at) VALUES(?,?,'viewer',?)",('event:'+safe.id,safe.id,safe.at))
                self.db.execute("INSERT INTO viewers VALUES(?,?,'No closeness inferred') ON CONFLICT(id) DO UPDATE SET name=excluded.name",(safe.viewer,safe.display_name))
                self.prune_events()
        return bool(inserted),safe

    def focus(self,event):
        """Switch ephemeral character state without carrying private intent across scopes."""
        scope=(event.viewer,event.thread,int(event.private))
        previous=self.db.execute('SELECT viewer,thread,private FROM state_focus WHERE id=1').fetchone()
        if previous==scope:
            return
        with self.transaction():
            current=self.state()
            if previous is not None:
                value=json.dumps({name:getattr(current,name) for name in ('emotion','intention','topic')})
                self.db.execute('INSERT OR REPLACE INTO scoped_state VALUES(?,?,?,?)',(*previous,value))
            row=self.db.execute('SELECT value FROM scoped_state WHERE viewer=? AND thread=? AND private=?',scope).fetchone()
            scoped=json.loads(row[0]) if row else {}
            updated=State(revision=current.revision+1,paused=current.paused,**scoped)
            self.db.execute('UPDATE state SET value=? WHERE id=1',(updated.model_dump_json(),))
            self.db.execute('INSERT OR REPLACE INTO state_focus VALUES(1,?,?,?)',scope)
            self.db.execute('DELETE FROM scoped_state WHERE rowid IN '
                            '(SELECT rowid FROM scoped_state ORDER BY rowid DESC LIMIT -1 OFFSET 96)')

    def conversation(self,viewer,thread,public=False):
        rows=self.db.execute("""SELECT t.seq,t.ref,t.event,t.role,t.at,e.value,u.presented,u.status
            FROM timeline t JOIN events e ON e.id=t.event
            LEFT JOIN utterances u ON t.role='character' AND u.id=t.ref
            WHERE COALESCE(json_extract(e.value,'$.thread'),'main')=?
              AND ((? AND COALESCE(json_extract(e.value,'$.private'),0)=0) OR (NOT ? AND e.viewer=?))
              AND (t.role='viewer' OR u.presented!='')
            ORDER BY t.seq DESC LIMIT 80""",(thread,public,public,viewer)).fetchall()
        turns=[]
        for seq,ref,identity,role,at,value,presented,status in reversed(rows):
            event=Event.model_validate_json(value)
            character=role=='character'
            turns.append({'id':ref,'event':identity,'speaker':self.character_id if character else event.viewer,'display_name':self.character_name if character else event.display_name,'role':role,'thread':thread,'sequence':seq,'timestamp':at,'visibility':'private' if event.private else 'public','text':presented if character else event.text,'complete':status=='presented' if character else True})
        return turns

    def acknowledge(self,identity,presented,status):
        with self.transaction():
            row=self.db.execute('SELECT event,generated,presented,status FROM utterances WHERE id=?',
                                (identity,)).fetchone()
            if not row:raise ValueError('Unknown utterance')
            _,generated,previous,prior_status=row
            if prior_status in ('presented','interrupted'):
                if (presented,status)==(previous,prior_status):
                    return
                raise Conflict('Utterance already finalized')
            if (status not in ('presenting','presented','interrupted')
                    or not generated.startswith(presented) or not presented.startswith(previous)
                    or status=='presented' and presented!=generated):
                raise Conflict('Invalid presentation acknowledgment')
            self.db.execute('UPDATE utterances SET presented=?,status=? WHERE id=?',(presented,status,identity))
            if presented:self.db.execute("INSERT OR IGNORE INTO timeline(ref,event,role,at) VALUES(?,?,'character',?)",(identity,row[0],time.time()))

    def depend(self,kind,record,sources):
        expanded=set(sources)
        for source in sources:
            owner=self.db.execute('SELECT viewer FROM events WHERE id=?',(source,)).fetchone()
            if owner:expanded.add('owner:'+owner[0])
            # Carry owner lineage forward even after bounded history prunes the
            # intermediate utterance/event. No source text is retained here.
            expanded.update(row[0] for row in self.db.execute("""SELECT d.source FROM dependencies d
                WHERE ((d.kind='utterance' AND d.record IN (SELECT id FROM utterances WHERE event=?))
                       OR (d.kind='event' AND d.record=?))
                  AND (d.source LIKE 'owner:%' OR d.source='*')""",(source,source)))
        for source in expanded:self.db.execute('INSERT OR IGNORE INTO dependencies VALUES(?,?,?)',(kind,record,source))

    def propose_memory(self,proposal,event):
        # The extractor does not grant consent. Store only low-risk evidence-bound
        # candidates; personal/health/financial disclosures require operator review.
        from .memory import eligible_preference, safe_fact, consent_for
        if proposal.evidence!=event.id or event.origin!='viewer' or not safe_fact(proposal.fact):raise ValueError('Unsafe or unsupported memory candidate')
        if proposal.fact not in event.text:raise ValueError('Candidate must quote its source, not infer it')
        if proposal.visibility=='public' and event.private:raise ValueError('Private candidate')
        if not eligible_preference(event.text,proposal.fact):return None
        existing=next((m for m in self.memories(event.viewer) if m.fact.casefold()==proposal.fact.casefold()),None)
        if existing:return existing.id
        identity=uid()
        if consent_for(event.text,proposal.fact,proposal.visibility):
            memory=Memory(viewer=event.viewer,kind=proposal.kind,fact=proposal.fact,evidence=event.id,provenance='viewer_claim',confidence=proposal.confidence,importance=proposal.importance,consent=True,visibility=proposal.visibility)
            if proposal.kind=='working':return self.stage_candidate(proposal,event,identity)
            self.admit(memory);return memory.id
        return self.stage_candidate(proposal,event,identity)

    def stage_candidate(self,proposal,event,identity):
        # Candidates are temporary working state, never used by durable retrieval.
        for existing,value in self.db.execute('SELECT id,value FROM candidates WHERE viewer=?',(event.viewer,)).fetchall():
            if json.loads(value)['fact'].casefold()==proposal.fact.casefold():
                self.db.execute('UPDATE candidates SET event=?,value=? WHERE id=?',(event.id,proposal.model_dump_json(),existing))
                return existing
        self.db.execute('INSERT INTO candidates VALUES(?,?,?,?)',(identity,event.viewer,event.id,proposal.model_dump_json()))
        self.db.execute('DELETE FROM candidates WHERE rowid NOT IN (SELECT rowid FROM candidates ORDER BY rowid DESC LIMIT 32)')
        return identity

    def commit_decision(self,event,decision,revision,sources=(),suppress=False):
        with self.transaction():
            current=self.state()
            if current.revision!=revision:raise Conflict('Stale decision')
            if decision.proposal:
                p=decision.proposal
                if p.revision!=revision or p.evidence!=event.id:raise Conflict('Invalid proposal')
                changes={k:v for k,v in p.model_dump().items() if k in ('emotion','intention') and v is not None}
                if changes:
                    value=State.model_validate({**current.model_dump(),**changes,'revision':revision+1})
                    self.db.execute('UPDATE state SET value=? WHERE id=1',(value.model_dump_json(),))
            for candidate in decision.memory_proposals:
                try:self.propose_memory(candidate,event)
                except ValueError:self.trace(event.viewer,{'event':event.id,'outcome':'memory_candidate_rejected'})
            return self.utterance(event,decision.speech,sources) if decision.action=='speak' and not suppress else None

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

    def remember_preference(self,viewer,fact):
        """Admit an already disclosed preference with explicit operator consent."""
        with self.transaction():
            if any(m.fact.casefold()==fact.casefold() and m.consent for m in self.memories(viewer)):
                return False
            event=self.preference_source(viewer,fact)
            self.admit(Memory(viewer=viewer,kind='semantic',fact=fact,evidence=event.id,
                              provenance='viewer_claim',confidence=.95,consent=True,visibility='private'))
            return True

    def preference_source(self,viewer,fact,*,after=0):
        from .memory import eligible_preference, safe_fact
        if not 0<len(fact)<=500 or not safe_fact(fact):
            raise ValueError('Unsupported preference')
        rows=self.db.execute('SELECT rowid,value FROM events WHERE viewer=? AND rowid>? ORDER BY rowid DESC',
                             (viewer,after))
        for _,value in rows:
            event=Event.model_validate_json(value)
            if (event.kind=='message' and event.origin=='viewer' and fact in event.text
                    and eligible_preference(event.text,fact)):
                return event
        raise ValueError('Missing viewer evidence')

    def correct_preference(self,viewer,identity,fact):
        """Replace one claim using newer consented evidence and retire its old context."""
        with self.transaction():
            row=self.db.execute('SELECT value FROM memories WHERE id=? AND viewer=?',
                                (identity,viewer)).fetchone()
            if not row:
                raise ValueError('Unknown viewer preference')
            old=Memory.model_validate_json(row[0])
            from .memory import safe_fact
            if old.provenance!='viewer_claim' or not safe_fact(old.fact):
                raise ValueError('Only quoted preferences can be corrected')
            if old.fact.casefold() in fact.casefold() or fact.casefold() in old.fact.casefold():
                raise ValueError('Correction requires a distinct preference')
            cutoff=self.db.execute('SELECT rowid FROM events WHERE id=?',(old.evidence,)).fetchone()
            if not cutoff:
                raise ValueError('Missing old evidence')
            replacement=self.preference_source(viewer,fact,after=cutoff[0])
            rows=self.db.execute('SELECT value FROM events WHERE viewer=?',(viewer,))
            outdated={old.evidence}
            for (value,) in rows:
                event=Event.model_validate_json(value)
                if old.fact.casefold() in event.text.casefold():
                    outdated.add(event.id)
            if replacement.id in outdated:
                raise ValueError('State the replacement in a separate message')
            # Owner lineage survives transcript pruning. Clear potentially derived
            # speech since the old evidence, while retaining independent viewer input.
            self.db.execute("""DELETE FROM utterances WHERE event IN (SELECT id FROM events WHERE rowid>=?)
                AND id IN (SELECT record FROM dependencies WHERE kind='utterance' AND source IN (?, '*'))""",
                            (cutoff[0],'owner:'+viewer))
            for source in outdated:
                self.db.execute('DELETE FROM utterances WHERE event=?',(source,))
                self.db.execute("DELETE FROM memories WHERE json_extract(value,'$.evidence')=?",(source,))
                self.db.execute('DELETE FROM candidates WHERE event=?',(source,))
                self.db.execute('DELETE FROM events WHERE id=?',(source,))
            self.admit(old.model_copy(update={'fact':fact,'evidence':replacement.id,'visibility':'private',
                                              'confidence':.95,'consent':True,'at':time.time()}))
            self.prune_events()
            self.invalidate_context()

    def social(self,viewer,public=False):
        row=self.db.execute('SELECT name,summary FROM viewers WHERE id=?',(viewer,)).fetchone()
        policy=self.db.execute('SELECT visibility,sources FROM summary_policy WHERE viewer=?',(viewer,)).fetchone()
        text=row[1] if row else 'Unknown viewer'
        if public and (not policy or policy[0]!='public'):text='Private relationship summary omitted'
        # The most recently observed display name can come from private chat.
        return {'viewer_id':viewer,'display_name':row[0] if row and not public else viewer,'relationship':text}

    def social_sources(self,viewer,public=False):
        row=self.db.execute('SELECT visibility,sources FROM summary_policy WHERE viewer=?',(viewer,)).fetchone()
        if not row or public and row[0]!='public':return ()
        return tuple(json.loads(row[1])) or ('*',)

    def relationship(self,viewer,summary,visibility='private',sources=()):
        if redact(summary)!=summary or len(summary)>500:raise ValueError('Invalid relationship summary')
        if visibility not in ('private','public'):raise ValueError('Invalid visibility')
        for identity in sources:
            row=self.db.execute('SELECT value FROM events WHERE id=?',(identity,)).fetchone()
            if not row or visibility=='public' and Event.model_validate_json(row[0]).private:raise ValueError('Invalid summary evidence')
        if not self.db.execute('UPDATE viewers SET summary=? WHERE id=?',(summary,viewer)).rowcount:raise ValueError('Unknown viewer')
        self.db.execute('INSERT OR REPLACE INTO summary_policy VALUES(?,?,?)',(viewer,visibility,json.dumps(list(sources))))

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

    def retrieve(self,viewer,query,public=False,limit=8,*,previous='',grounded=None):
        from .memory import grounded_relevance
        grounded=self.grounded_memory if grounded is None else grounded
        words=set(re.findall(r'\w+',query.casefold()))
        now=time.time()
        ranked=[]
        for memory in self.memories(viewer):
            if not memory.consent or memory.confidence<.8 or public and memory.visibility!='public':
                continue
            due=memory.kind=='prospective' and memory.due is not None and memory.due<=now
            tier,overlap=(grounded_relevance(memory.fact,query,previous) if grounded
                          else (0,len(words & set(re.findall(r'\w+',memory.fact.casefold())))))
            if due or overlap:
                ranked.append(((due,tier,overlap,memory.importance,memory.at),memory))
        ranked.sort(key=lambda item:item[0],reverse=True)
        if grounded and any(rank[1]>=2 for rank,_ in ranked):
            ranked=[(rank,memory) for rank,memory in ranked if rank[0] or rank[1]>=2]
        return [memory for _,memory in ranked[:limit]]

    def utterance(self,event,text,sources=()):
        identity=uid();self.db.execute("INSERT INTO utterances VALUES(?,?,?,?,'','generating')",(identity,event.id,event.viewer,redact(text)))
        self.depend('utterance',identity,set(sources)|{event.id})
        self.prune_utterances()
        return identity

    def prune_utterances(self):
        # The original event can outlive its speech when it anchors durable memory.
        self.db.execute("""INSERT OR IGNORE INTO dependencies
            SELECT 'event',u.event,d.source FROM utterances u
            JOIN dependencies d ON d.kind='utterance' AND d.record=u.id
            WHERE u.id IN (SELECT id FROM utterances ORDER BY rowid DESC LIMIT -1 OFFSET 200)
              AND (d.source LIKE 'owner:%' OR d.source='*')""")
        removed=self.db.execute('DELETE FROM utterances WHERE rowid NOT IN (SELECT rowid FROM utterances ORDER BY rowid DESC LIMIT 200)')
        if removed.rowcount:
            self.prune_events()

    def prune_events(self):
        self.db.execute("DELETE FROM events WHERE rowid NOT IN (SELECT rowid FROM events ORDER BY rowid DESC LIMIT 200) AND id NOT IN (SELECT json_extract(value,'$.evidence') FROM memories) AND id NOT IN (SELECT event FROM utterances)")
        self.db.execute("DELETE FROM timeline WHERE event NOT IN (SELECT id FROM events) OR (role='character' AND ref NOT IN (SELECT id FROM utterances))")
        self.db.execute("""DELETE FROM viewers WHERE id NOT IN (SELECT viewer FROM events)
            AND id NOT IN (SELECT viewer FROM memories) AND id NOT IN (SELECT viewer FROM summary_policy)""")
        self.prune_dependencies()

    def prune_dependencies(self):
        self.db.execute("""DELETE FROM dependencies
            WHERE (kind='utterance' AND record NOT IN (SELECT id FROM utterances))
               OR (kind='event' AND record NOT IN (SELECT id FROM events))""")

    def trace(self,viewer,data):
        self.db.execute('INSERT INTO traces VALUES(?,?,?)',(uid(),viewer,json.dumps(data,ensure_ascii=False)))
        self.db.execute('DELETE FROM traces WHERE rowid NOT IN (SELECT rowid FROM traces ORDER BY rowid DESC LIMIT 100)')

    def invalidate_context(self):
        self.db.execute("UPDATE viewers SET summary='Summary invalidated after privacy deletion'")
        self.db.execute('DELETE FROM summary_policy')
        self.db.execute('DELETE FROM traces')
        self.db.execute('DELETE FROM scoped_state')
        self.db.execute('DELETE FROM state_focus')
        current=self.state()
        self.db.execute('UPDATE state SET value=? WHERE id=1',
                        (State(revision=current.revision+1,paused=current.paused).model_dump_json(),))

    def forget(self,viewer):
        with self.transaction():
            tainted={r[0] for r in self.db.execute('SELECT id FROM events WHERE viewer=?',(viewer,))}|{'*','owner:'+viewer}
            # Legacy derived content without dependencies is uncertain: invalidate
            # it conservatively rather than declaring it independent of this viewer.
            tainted.update(r[0] for r in self.db.execute("SELECT event FROM utterances WHERE id NOT IN (SELECT record FROM dependencies WHERE kind='utterance')"))
            changed=True
            while changed:
                changed=False
                for kind,record,source in self.db.execute('SELECT kind,record,source FROM dependencies').fetchall():
                    if source not in tainted:continue
                    if kind=='event' and record not in tainted:
                        tainted.add(record);changed=True
                    elif kind=='utterance':
                        row=self.db.execute('SELECT event FROM utterances WHERE id=?',(record,)).fetchone()
                        if row and row[0] not in tainted:tainted.add(row[0]);changed=True
            # Conservative closure also removes partner turns whose derived replies
            # depended on deleted context. Their summaries cannot be trusted either.
            for source in tainted:
                self.db.execute('DELETE FROM utterances WHERE event=?',(source,))
                self.db.execute("DELETE FROM memories WHERE json_extract(value,'$.evidence')=?",(source,))
                self.db.execute('DELETE FROM candidates WHERE event=?',(source,))
                self.db.execute('DELETE FROM timeline WHERE event=?',(source,))
                self.db.execute('DELETE FROM events WHERE id=?',(source,))
            for table in ('utterances','events','memories','traces','event_receipts'): self.db.execute(f'DELETE FROM {table} WHERE viewer=?',(viewer,))
            self.db.execute('DELETE FROM candidates WHERE viewer=?',(viewer,))
            self.prune_dependencies()
            self.db.execute('DELETE FROM viewers WHERE id=?',(viewer,))
            self.invalidate_context()
        return tainted

    def reset(self):
        for (viewer,) in self.db.execute('SELECT id FROM viewers').fetchall(): self.forget(viewer)
        current=self.state();self.mutate(current.revision,emotion='bình thản',intention='',topic='',paused=False)
