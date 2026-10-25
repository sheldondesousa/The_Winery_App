import json,csv
from pathlib import Path
base=Path(__file__).resolve().parent
excluded={'ASK-04','ASK-18'}
inputs=[base.parent/'bottle-ask-rescored/round1_graded.jsonl',base.parent/'bottle-ask-rescored/round2_graded.jsonl',base.parent/'bottle-ask-v1-round3/graded_results.jsonl']
summary=[]
for n,p in enumerate(inputs,1):
 rows=[json.loads(l) for l in p.read_text().splitlines() if l.strip()]
 assert len(rows)==20
 kept=[r for r in rows if r['id'] not in excluded]
 assert len(kept)==18
 for r in rows:
  r['included_in_context_adjusted_score']=r['id'] not in excluded
  r['exclusion_reason']='Contradictory Kotlin context labels Shiraz / Syrah a blend despite same-grape profile.' if r['id'] in excluded else ''
 (base/f'round{n}_review.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows))
 cats={c:dict(passed=sum(r['semantic_pass'] for r in kept if r['category']==c),total=sum(r['category']==c for r in kept)) for c in ['supported','no_information','false_claim']}
 summary.append(dict(round=n,included_cases=18,excluded_ids=sorted(excluded),semantic_passes=sum(r['semantic_pass'] for r in kept),grounded_semantic_passes=sum(r['grounded_semantic_pass'] for r in kept),quality_points=sum(r['quality_0_to_4'] for r in kept),quality_max=72,categories=cats,gemma_only_semantic_passes=sum(r['semantic_pass'] for r in kept if r['category']!='no_information'),gemma_only_cases=13))
(base/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
report=['# Scores adjusted for faulty Kotlin context','', 'ASK-04 and ASK-18 are excluded from every round because their recorded bottle context contains the contradictory Shiraz/Syrah blend instruction. They are excluded, not converted to passes. All other revised semantic, grounding and quality judgments are unchanged. Original 20-case end-to-end accuracy remains 85% in every round. The fixed code has not been evaluated in a fresh device run.','', '| Metric | Round 1 | Round 2 | Round 3 |','|---|---:|---:|---:|']
metrics=[('Semantic accuracy (18 valid-context cases)',lambda s:f"{s['semantic_passes']}/18 = {100*s['semantic_passes']/18:.1f}%"),('Gemma answers only, excluding Kotlin refusals',lambda s:f"{s['gemma_only_semantic_passes']}/13 = {100*s['gemma_only_semantic_passes']/13:.1f}%"),('False-claim handling',lambda s:f"{s['categories']['false_claim']['passed']}/4 = {100*s['categories']['false_claim']['passed']/4:.0f}%"),('Correct and grounded',lambda s:f"{s['grounded_semantic_passes']}/18 = {100*s['grounded_semantic_passes']/18:.1f}%"),('Manual quality',lambda s:f"{s['quality_points']/18:.2f}/4")]
for label,fn in metrics:report.append('| '+label+' | '+' | '.join(fn(s) for s in summary)+' |')
report+=['','The 18-case score includes five exact Kotlin refusals; the separate 13-case score isolates generated Gemma answers. Answer-versus-refusal precision and recall remain 100% (TP=13, FP=0, FN=0, TN=5) on the retained subset; they do not assess factual truth.','', 'Excluding ASK-18 lowers false-claim success percentages because its core correction passed in all rounds. Round 3 retains the Merlot improvement. Round 3 still misses the Cabernet climate comparison and Garnacha body correction. The affected responses may include independent Gemma mistakes; this exclusion does not prove all their errors were caused by Kotlin.','', 'This is a context-adjusted diagnostic score over a smaller subset, not a replacement for the user-visible historical app score. The same exclusion is applied to all rounds. A new run of the full 20 cases is needed to measure the actual fix.']
(base/'REPORT.md').write_text('\n'.join(report)+'\n')
print('\n'.join(report))
