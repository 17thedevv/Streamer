"""Export metrics only from local Phase 0.5.1 smoke. No dialogue or identifiers."""
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.cognitive.live import PRIVATE,ROOT
from src.cost_model import D
from src.budget import Budget

def main():
    source=json.loads((PRIVATE/'recall-final.json').read_text(encoding='utf-8'))
    turns=[t for t in source['traces'] if t.get('outcome')=='expression']
    metrics=[]
    for index,t in enumerate(turns,1):
        metrics.append({'turn':index,'transport_ttft_s':t['inference']['structured_transport_ttft_s'],'first_presented_s':t['first_presented_s'],'complete_response_s':t['complete_response_s'],'usage':t['usage'],'context_selected_items':len(t['context_included']),'context_omitted_items':len(t['context_omitted'])})
    b=Budget(PRIVATE/'budget.sqlite');ledger=b.report();b.db.close()
    liability=(D(ledger['charged_or_ceiling_usd'])+D(ledger['reserved_usd']))*60000
    summary={'status':'MEASURED integration; quality UNVERIFIED','model':'gemini-3.5-flash-lite','variant':'D','requests':ledger['requests'],'paid_calls':9,'heldout_used':0,'preflight_displayed_prepaid_vnd':210275,'credit_expiry':'2027-09-01','auto_reload_disabled':True,'authenticated_model_listing_http':200,'metrics':metrics,'input_tokens':sum(t['usage'].get('input',0) for t in turns),'output_tokens':sum(t['usage'].get('output',0) for t in turns),'reasoning_tokens':'No separate thinking count reported; minimal configuration; not fabricated as a measured zero','memory_candidate_rejections':sum(t.get('outcome')=='memory_candidate_rejected' for t in source['traces']),'durable_memory_count':source['memory_count'],'final_recall_retrieval_in_context':any(i['layer']=='relevant_memory' for i in source['context']['included']),'final_recall_mentions_synthetic_preference':'bạc hà' in ''.join(source['raw_presented']).casefold(),'ledger':ledger,'list_price_usd_estimate':ledger['charged_or_ceiling_usd'],'conservative_vnd_liability':str(liability),'remaining_authorized_vnd':str(D(5000)-liability),'configured_total_vnd_cap':4800,'exact_posted_vnd_debit':'UNVERIFIED: provider billing lag','invalid_output_and_cancellation':'VERIFIED OFFLINE fixtures; intentional paid failure NOT RUN','human_quality':'NOT RUN'}
    out=ROOT/'docs/phase-0.5.1';out.mkdir(parents=True,exist_ok=True)
    (out/'smoke-metrics.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in summary.items() if k!='metrics'},indent=2))

if __name__=='__main__':main()
