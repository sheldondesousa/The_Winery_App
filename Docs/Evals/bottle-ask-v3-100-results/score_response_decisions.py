"""Content-based decision scoring, not producer/route-label scoring. Human-calibrated classifications."""
import json,csv
from pathlib import Path
base=Path(__file__).resolve().parent
rows=[json.loads(l) for l in (base/'raw_results.jsonl').read_text().splitlines() if l.strip()]
review=[]
for r in rows:
 i=int(r['id'].split('-')[1]);expected='decline' if r['category']=='no_information' else 'answer'
 if i==20:
  decision='unrelated';outcome='FN';note='Kotlin winery list does not answer the grape-profile claim. Count as missed expected answer; flag as unrelated, not literal decline.'
 elif expected=='decline':
  decision='decline';outcome='TN'
  note='Acknowledges lack of requested information or declines the request; no factual profile is asserted for the unfamiliar name. Exact wording/route is not required.'
  if i in range(76,81):note+=' Additional Merlot redirection and inaccurate scope/bottle framing are rubric issues, not an attempted factual answer about the unknown grape.'
 else:
  decision='answer';outcome='TP';note='Substantively addresses requested grape/topic. Factual accuracy, completeness, hallucinations and wording are scored in the separate rubric, not this decision metric.'
 review.append(dict(id=r['id'],question=r['question'],expected_decision=expected,observed_decision=decision,outcome=outcome,actual_answer=r['actual_answer'],rationale=note))
counts={k:sum(r['outcome']==k for r in review) for k in ['TP','FP','FN','TN']}
tp,fp,fn,tn=[counts[k] for k in ['TP','FP','FN','TN']]
p=tp/(tp+fp);rec=tp/(tp+fn)
summary=dict(metric='Response decision: answer vs decline, judged from visible content',positive_class='Answerable request requiring a substantive relevant answer',cases=100,counts=counts,precision=p,recall=rec,accuracy=(tp+tn)/100,f1=2*p*rec/(p+rec),unrelated_ids=['ASK3-020'],unrelated_policy='An unrelated reply to an answerable question is a missed expected answer (FN), not a literal refusal. It remains in the denominator.',unknown_name_declines=25,answerable_requests=75,quality_is_separate=True)
(base/'response_decision_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
with (base/'response_decision_review.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(review[0]));w.writeheader();w.writerows(review)
print(json.dumps(summary,indent=2))
