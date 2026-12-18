"""Read-only historical reconciliation; export no dialogue or account identifiers."""
import json
import sqlite3
from pathlib import Path
from decimal import Decimal
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.cognitive.live import PRIVATE,ROOT

def main():
    db=sqlite3.connect('file:'+str(PRIVATE/'budget.sqlite')+'?mode=ro',uri=True)
    rows=db.execute('SELECT rowid,amount,state,actual,basis FROM reservations ORDER BY rowid').fetchall()
    previous=json.loads((ROOT/'docs/phase-0.5.1/smoke-metrics.json').read_text())
    evidence=[]
    for number,reserved,state,cost,basis in rows:
        known=number<=9
        usage=previous['metrics'][number-1]['usage'] if known else 'NOT RECORDED; unrecoverable from price alone'
        evidence.append({'request':number,'trigger':('internal_idle' if number==6 else 'synthetic_viewer_message') if known else 'UNVERIFIED: manual session event traces unavailable','purpose':('initial_integration_smoke' if number<=6 else 'memory_diagnostic' if number==7 else 'memory_recall_check') if known else 'UNVERIFIED','retry_status':'No automatic retry path in reviewed runtime; event retry flag was not recorded','model':'gemini-3.5-flash-lite' if known else 'UNVERIFIED historical dispatch; configured default gemini-3.5-flash-lite','usage':usage,'reserved_usd':reserved,'state':state,'charged_usd':cost,'basis':basis})
    total=sum((Decimal(r[3] or r[1]) for r in rows),Decimal(0))
    report={'status':'VERIFIED ledger; explicit unknowns for missing historical metadata','rows':evidence,'phase_total_requests':len(rows),'phase_total_usd':str(total),'prior_smoke_usd':'0.0086252','post_smoke_requests':len(rows)-9,'post_smoke_usd':str(total-Decimal('0.0086252')),'debugging_paid_calls':0,'heldout_evaluated':0,'manual_conflict_exact_branch':'UNVERIFIED: ephemeral trace no longer exists; only generic error type was printed','manual_autonomy_requests':'UNVERIFIED: no surviving trigger metadata'}
    out=ROOT/'docs/phase-0.5.1-A';out.mkdir(parents=True,exist_ok=True)
    (out/'REQUEST_RECONCILIATION.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k!='rows'},indent=2))

if __name__=='__main__':main()
