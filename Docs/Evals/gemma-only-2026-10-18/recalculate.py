"""Gemma-only baseline score. Preserve historical app-level annotations."""
import csv,json
from pathlib import Path
base=Path(__file__).resolve().parents[1]/'bottle-ask-v3-100-results'
out=Path(__file__).resolve().parent
raw=[json.loads(l) for l in (base/'raw_results.jsonl').read_text().splitlines()]
context_exclusions={f'ASK3-{n:03}' for n in range(76,81)}
eligible={r['id'] for r in raw if r['actual_route']=='WINE_DISCUSSION' and r['id'] not in context_exclusions}
def read(name):
 with (base/name).open() as f:return list(csv.DictReader(f))
claims=[r for r in read('generated_claims.csv') if r['id'] in eligible]
facts=[r for r in read('required_facts.csv') if r['id'] in eligible]
tp=sum(r['supported_and_in_scope']=='True' for r in claims);fp=len(claims)-tp
covered=sum(r['correctly_covered']=='True' for r in facts);fn=len(facts)-covered
precision=tp/len(claims);recall=covered/len(facts)
whole=[]
for l in (base/'factual_only_graded_results.jsonl').read_text().splitlines():
 r=json.loads(l)
 if r['id'] not in eligible:continue
 score={'CORRECT':2,'PARTIALLY_CORRECT':1,'INCORRECT':0,'NONRESPONSIVE':0}[r['factual_status']]
 if r['id'] in {'ASK3-004','ASK3-021','ASK3-051'}:score=1
 whole.append(dict(id=r['id'],score=score))
summary=dict(scope='17 October baseline: Gemma-generated answers with usable supplied context. Exclude Kotlin direct responses and five documented context-fallback cases. Exclusion is diagnostic, not proof context alone caused every response defect.',eligible_answers=len(eligible),excluded_kotlin_direct=[r['id'] for r in raw if r['actual_route']!='WINE_DISCUSSION'],excluded_context=sorted(context_exclusions),claim_precision=dict(supported=tp,total=len(claims),false_positives=fp,value=precision),claim_recall=dict(covered=covered,required=len(facts),false_negatives=fn,value=recall),claim_f1=2*precision*recall/(precision+recall),fully_correct=dict(count=sum(r['score']==2 for r in whole),total=len(whole),value=sum(r['score']==2 for r in whole)/len(whole)),weighted_whole_answer=dict(points=sum(r['score'] for r in whole),maximum=2*len(whole),value=sum(r['score'] for r in whole)/(2*len(whole))),whole_answer_policy='Apply user final 1/2 ratings to 004, 021 and 051 for this reconciled score; retain saved partial rating for 031. Historical app-level files unchanged.',human_review_scope='Three disputed cases checked against saved claims; remaining claim annotations retained, not independently reaudited.',scores=whole)
(out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps({k:v for k,v in summary.items() if k not in ['scores','excluded_kotlin_direct']},indent=2))
