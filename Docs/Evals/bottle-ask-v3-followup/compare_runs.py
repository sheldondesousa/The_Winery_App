"""Prepare a paired review without inventing new factual/quality judgments.
Usage: python3 compare_runs.py /path/to/new-results.jsonl
"""
import argparse,csv,json,hashlib
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('new_results',type=Path);args=p.parse_args()
base=Path(__file__).resolve().parent
oldfile=base.parent/'bottle-ask-v3-100-results/raw_results.jsonl'
def read(path):
    rows=[json.loads(l) for l in path.read_text().splitlines() if l.strip()]
    if len(rows)!=100 or len({r['id'] for r in rows})!=100:raise SystemExit('Expected 100 complete, unique cases.')
    return {r['id']:r for r in rows}
old=read(oldfile);new=read(args.new_results)
if set(old)!=set(new):raise SystemExit('Case IDs differ; use the unchanged 100-question v3 set.')
if any(old[k]['question']!=new[k]['question'] for k in old):raise SystemExit('Question wording changed; paired comparison aborted.')
if any(old[k]['bottle']!=new[k]['bottle'] for k in old):raise SystemExit('Selected-bottle facts differ; investigate before comparing.')
with (base/'paired_rerun_review.csv').open('w',newline='') as f:
    fields=['id','category','question','old_answer','new_answer','old_context','new_context','new_lookup_outcome','new_factual_score_0_1_2','review_reason']
    w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
    for k in sorted(old):
        a,b=old[k],new[k]
        w.writerow(dict(id=k,category=a['category'],question=a['question'],old_answer=a['actual_answer'],new_answer=b['actual_answer'],old_context=a.get('retrieved_context'),new_context=b.get('retrieved_context'),new_lookup_outcome=b.get('lookup_outcome'),new_factual_score_0_1_2='',review_reason=''))
summary={'baseline_sha256':hashlib.sha256(oldfile.read_bytes()).hexdigest(),'new_sha256':hashlib.sha256(args.new_results.read_bytes()).hexdigest(),'cases':100,'changed_answers':sum(old[k]['actual_answer']!=new[k]['actual_answer'] for k in old),'missing_information_kotlin_replies':sum(r['category']=='no_information' and r.get('kotlin_refusal')=="I'm sorry, I do not have that information." for r in new.values()),'factual_scores':'Pending paired review; changed wording is not automatically an improvement.'}
(base/'rerun_comparison_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary,indent=2))
