"""Cross-model comparisons with a shared run cap and stable, private blind mapping."""
import json
from pathlib import Path
import random
from .runner import Runner


async def run_suite(entries, cases, budget, directory, suite_id, repeats=1, seed=17, dry_run=True):
    """entries: list of (stable model identifier, provider, config, Price)."""
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    names = sorted(e[0] for e in entries)
    if len(set(names)) != len(names):
        raise ValueError("Duplicate suite model identifiers")
    random.Random(seed).shuffle(names)
    mapping = {name:f"model-{i+1:02}" for i,name in enumerate(names)}
    mapping_path = directory/'unblinding.json'
    if mapping_path.exists() and json.loads(mapping_path.read_text()) != mapping:
        raise ValueError("Suite model list or seed changed; use a new suite id")
    mapping_path.write_text(json.dumps(mapping,indent=2),encoding='utf-8')
    summaries, blind_rows = {}, []
    for name,provider,config,price in entries:
        config = {**config,'budget_run_id':suite_id}
        runner = Runner(directory/'suite.sqlite',budget,price,suite_id+'/'+name,config,config.get('personality','standard'))
        result = await runner.run({name:provider},cases,repeats,seed,dry_run,{name:mapping[name]})
        summaries[mapping[name]] = result
        if not dry_run:
            runner.export(directory/mapping[name])
            blind_rows.extend({k:r[k] for k in ('blind_model','case_id','trial','turn','text','error')} for r in runner.rows())
    if not dry_run:
        random.Random(seed).shuffle(blind_rows)
        (directory/'blind_responses.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in blind_rows),encoding='utf-8')
    result={'suite_id':suite_id,'status':'NOT RUN' if dry_run else 'MOCK' if all(e[1].is_mock for e in entries) else 'MEASURED',
            'models':summaries,'budget':budget.report()}
    (directory/'summary.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    return result
