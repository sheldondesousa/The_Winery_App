"""Calculate exact agreement, preserving the human reviewer's fractional scores."""
import csv,json
from decimal import Decimal,InvalidOperation
from pathlib import Path
base=Path(__file__).resolve().parent
key=json.loads((base/'blind_review_key_DO_NOT_SHARE.json').read_text())['sample']
with (base/'blind-review/HUMAN_SCORES.csv').open(newline='') as f:
    rows=list(csv.DictReader(f))
expected={r['review_id']:r for r in key}
if len(rows)!=30 or len({r['review_id'] for r in rows})!=30 or {r['review_id'] for r in rows}!=set(expected):
    raise SystemExit('Expected exactly the 30 unique blind review IDs.')
try:
    scores={r['review_id']:Decimal(r['human_score'].strip()) for r in rows}
except InvalidOperation:
    raise SystemExit('Agreement pending: enter a numeric score for every answer. Missing scores never count as agreement.')
if any(not s.is_finite() or not Decimal(0)<=s<=Decimal(2) for s in scores.values()):
    raise SystemExit('Every score must be between 0 and 2 inclusive.')
matched=sum(scores[r['review_id']]==Decimal(str(expected[r['review_id']]['llm_score'])) for r in rows)
differences=[{'review_id':r['review_id'],'case_id':expected[r['review_id']]['case_id'],'human_score':float(scores[r['review_id']]),'llm_score':expected[r['review_id']]['llm_score'],'reason':r['reason']} for r in rows if scores[r['review_id']]!=Decimal(str(expected[r['review_id']]['llm_score']))]
total=sum(scores.values());llm_total=sum(Decimal(str(r['llm_score'])) for r in key)
summary={'responses':30,'exact_matches':matched,'agreement':matched/30,'human_points':float(total),'maximum_points':60,'human_weighted_sample_score':float(total/60),'llm_points':float(llm_total),'disagreements':differences,'scale_note':'Scores use a 0–2 scale; any fractional human marks are preserved without rounding. Exact agreement compares numeric scores. Weighted sample score is not an agreement rate.','baseline_scores_changed':False,'limitation':'Sample excludes known disputed cases and samples previously accepted answers. It does not estimate error-detection sensitivity. Chance-adjusted agreement is not informative when every saved LLM grade in this subset is identical. No baseline scores are changed automatically; any differences require review before changing them.'}
(base/'human_llm_agreement.json').write_text(json.dumps(summary,indent=2)+'\n')
print(f'Exact agreement: {matched}/30 ({matched/30:.1%}); disagreements: {30-matched}.')
print(f'Human sample score: {total}/60 ({total/60:.1%}).')
print(json.dumps(differences,indent=2))
print('Existing main evaluation scores have not been changed.')
