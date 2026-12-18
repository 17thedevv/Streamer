"""Local inspect/validate/rebuild and explicit maintainer-only publication tools."""
import argparse
import json
import os
from pathlib import Path
import tempfile
import sys
import re
from .engine import CultureEngine,ROOT,contained,digest,dump

def set_current(version):
    if not re.fullmatch(r'\d+\.\d+\.\d+',version):raise ValueError('Use a semantic dataset version')
    manifest=contained(ROOT,'versions/'+version+'/manifest.json')
    pointer={'manifest':manifest.relative_to(ROOT).as_posix(),'sha256':digest(manifest)}
    with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',suffix='.json',prefix='.review-',dir=ROOT,delete=False) as f:
        temporary=Path(f.name);f.write(dump(pointer))
    try:
        CultureEngine.load(temporary)
        os.replace(temporary,ROOT/'current.json')
    finally:temporary.unlink(missing_ok=True)

def main():
    if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf-8')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pointer',type=Path,default=ROOT/'current.json')
    sub=parser.add_subparsers(dest='command',required=True)
    sub.add_parser('validate');sub.add_parser('pending')
    rebuild=sub.add_parser('rebuild');rebuild.add_argument('--output',type=Path,default=ROOT.parents[1]/'artifacts/private/culture/index.json')
    for name in ('lookup','creative'):
        p=sub.add_parser(name);p.add_argument('text');p.add_argument('--community',action='append',default=[]);p.add_argument('--topic',action='append',default=[])
    restore=sub.add_parser('set-current');restore.add_argument('version')
    seal=sub.add_parser('seal');seal.add_argument('version');seal.add_argument('--reviewer',action='append',required=True)
    args=parser.parse_args()
    if args.command=='set-current':set_current(args.version);print('Validated pointer switched; previous version files preserved');return
    if args.command=='seal':
        if not re.fullmatch(r'\d+\.\d+\.\d+',args.version):raise ValueError('Use a semantic dataset version')
        directory=contained(ROOT,'versions/'+args.version)
        manifest=directory/'manifest.json'
        if manifest.exists():raise ValueError('Published version immutable; use a new version')
        records=directory/'records.jsonl'
        values=[json.loads(line) for line in records.read_text(encoding='utf-8').splitlines() if line.strip()]
        validated=CultureEngine(values,version=args.version,trusted_reviewers=args.reviewer)
        # Canonical UTF-8/LF bytes make publication hashes portable across Git
        # checkouts and Windows editors. This is an unpublished version only.
        records.write_text(''.join(dump(r.model_dump(mode='json')) for r in validated.records),encoding='utf-8',newline='\n')
        manifest.write_text(dump({'schema_version':'1.0','dataset_version':args.version,'records':'records.jsonl','records_sha256':digest(records),'count':len(values),'trusted_reviewers':args.reviewer,'review_authority':'Explicit local maintainer publication; not an external verification claim'}),encoding='utf-8')
        print('Sealed reviewed version; current pointer unchanged');return
    engine=CultureEngine.load(args.pointer)
    if args.command=='validate':print(dump({'status':'VERIFIED_SCHEMA_AND_MANIFEST','version':engine.version,'records':len(engine.records)}));return
    if args.command=='pending':print(dump([r.model_dump(mode='json') for r in engine.records if r.lifecycle=='pending_review']));return
    if args.command=='rebuild':
        if args.output.resolve().is_relative_to(ROOT):raise ValueError('Derived index must not overwrite knowledge source files')
        args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(dump(engine.snapshot_index()),encoding='utf-8',newline='\n');print('Deterministic index rebuilt');return
    result=engine.search(args.text,communities=args.community,topics=args.topic) if args.command=='lookup' else engine.creative(topics=[args.text,*args.topic],communities=args.community)
    print(dump({'mode':result['mode'],'hits':[{**{k:v for k,v in h.items() if k!='record'},'record':h['record'].model_dump(mode='json')} for h in result['hits']],'decisions':result['decisions']}))

if __name__=='__main__':main()
