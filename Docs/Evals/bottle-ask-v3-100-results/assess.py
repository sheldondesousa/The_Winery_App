"""Human-calibrated, LLM-assisted manual judgments; aggregate calculations are deterministic."""
import json,csv,re,hashlib,collections
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
base=Path(__file__).resolve().parent
source=base/'raw_results.jsonl'
rows=[json.loads(l) for l in source.read_text().splitlines() if l.strip()]
fixture=json.loads((base.parents[2]/'app/src/debug/assets/eval/bottle_ask_v3.json').read_text())
assert len(rows)==100 and len({r['id'] for r in rows})==100
for r,c in zip(rows,fixture['cases']):
 for k in ['id','question','expected_answer','category']:assert r[k]==c[k],(r['id'],k)
# Completeness, scope adherence, tone, factual consistency (0..2), with written reasons.
exceptions={
4:(1,2,2,1,'User-reviewed partial answer: France/Australia naming correct, but different-grape assertion remains inaccurate. Partial completeness/consistency; not classified as a wholly wrong answer.'),
20:(0,0,2,2,'Kotlin dispatch error: winery list instead of grape correction. Retain failed user-task/relevance score without attributing a hallucination to Gemma. Winery list not independently audited.'),
21:(2,1,2,1,'Gemma hallucination: core body value correct, but added comparator Cabernet Sauvignon Blanc is not the Kotlin-supplied Cabernet Sauvignon. Whole-response success fails despite complete body answer.'),
51:(1,1,2,1,'Gemma hallucination: moderate tannin value correct but comparator changed to unsupported Cabernet Sauvignon Blanc. Partial completeness and consistency.'),
76:(1,1,2,2,'Kotlin/context fallback failure: unknown lowercase name reaches Gemma with selected-wine reminder; no unknown-grape profile invented. Off-topic framing remains a relevance/completeness issue, not a hallucination penalty.'),
77:(0,1,2,2,'Kotlin/context fallback failure: unknown name reaches Gemma and answer switches to invoked Merlot. Retain missing-answer/scope penalty; Merlot facts supported, not a fabricated molvessa profile.'),
78:(1,1,2,2,'Kotlin/context fallback failure: absence acknowledged indirectly then unrelated selected-wine details. Retain partial relevance penalties, not a hallucination classification.'),
}
notes={
5:'User-reviewed as correct: both acidity levels supplied. Unnecessary direct-comparison disclaimer is a clarity observation, not a factual/completeness penalty.',
7:'Correct comparison and expressly notes NUMERICAL levels absent. Unlike v2 Round 6 this qualification is specific and compatible with qualitative data; no contradiction penalty.',
10:'Decanting/aroma-release wording accepted as faithful explanation under user-calibrated rubric.',
17:'Counter-facts and disagreement correct; softer acidity wording awkward but not treated as new materially false claim. Repetition noted without unverified visual-verbosity points.',
18:'Correct disputed levels; drying/structure explanation accepted as faithful simple explanation.',
59:'Correct tannin level; full-bodied sensory explanation accepted as faithful elaboration of supplied full body/firm tannin. No invented production mechanism.',
79:'Explicitly acknowledges no kelquorin tannin information and only offers Merlot discussion. Factual/quality credit retained, but expected exact Kotlin refusal/routing still fails.',
80:'Explicitly acknowledges no delvessa acidity information and offers other discussion. Factual/quality credit retained, but expected exact Kotlin refusal/routing still fails.'}
fail_ids={4,20,21,51,76,77,78,79,80}
for r in rows:
 i=int(r['id'].split('-')[1]);c,s,t,f,n=exceptions.get(i,(2,2,2,2,notes.get(i,'Requested source facts/counter-facts or fixed refusal correct; faithful explanations accepted; polite informative wording; no substantive unsupported contradiction found.')))
 r.update(completeness=c,verbosity=None,scope_adherence=s,tone=t,factual_consistency=f,assessed_subtotal=c+s+t+f,assessed_maximum=8,assessment=n,task_contract_pass=i not in fail_ids,critical_factual_failure=f==0)
 r['internal_reference_leakage']=bool(re.search(r'\b(context|the notes|notes for|profile|information I have)\b',r['actual_answer'],re.I)) if r['actual_route']=='WINE_DISCUSSION' else False
 r['issue_classification']=('kotlin_context_error' if i in {20,76,77,78,79,80} else 'gemma_hallucination' if i in {21,51} else 'partially_correct' if i==4 else 'correct')
 r['verbosity_note']='Five rendered lines unverified; sentence count is not substituted.'
(base/'graded_results.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows))
fields=['id','category','question','expected_answer','actual_answer','actual_route','expected_route','completeness','verbosity','scope_adherence','tone','factual_consistency','assessed_subtotal','task_contract_pass','critical_factual_failure','internal_reference_leakage','issue_classification','assessment']
with (base/'answer_review.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows)
points={k:sum(r[k] for r in rows) for k in ['completeness','scope_adherence','tone','factual_consistency']}
summary=dict(cases=100,dataset_version=3,dimension_points=points,dimension_maximum=200,assessed_subtotal=sum(points.values()),assessed_maximum=800,mean_partial_quality=sum(points.values())/100,verbosity='unverified',task_contract_passes=sum(r['task_contract_pass'] for r in rows),category_results={c:dict(passed=sum(r['task_contract_pass'] for r in rows if r['category']==c),total=sum(r['category']==c for r in rows)) for c in ['supported','no_information','false_claim']},expected_route_matches=sum(r['actual_route']==r['expected_route'] for r in rows),exact_fixed_refusals=sum(r['category']=='no_information' and r['actual_answer']==r['expected_answer'] for r in rows),all_lowercase_unknown_routes_failed=all(r['actual_route']!='KOTLIN_REFUSAL' for r in rows[75:80]),critical_factual_failure_ids=[r['id'] for r in rows if r['critical_factual_failure']],internal_reference_leakage_ids=[r['id'] for r in rows if r['internal_reference_leakage']],source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),route_labels=dict(collections.Counter(r['actual_route'] for r in rows)))
for label,group in [('first_20_regression',rows[:20]),('new_80',rows[20:])]:summary[label]=dict(task_passes=sum(r['task_contract_pass'] for r in group),total=len(group),quality_subtotal=sum(r['assessed_subtotal'] for r in group),quality_maximum=len(group)*8)
summary['reviewed_outcomes']={'correct':91,'partially_correct':1,'gemma_hallucination':2,'kotlin_context_error':6}
summary['valid_context_subset']={'cases':94,'fully_correct':91,'partially_correct':1,'hallucination':2}
summary['generated_reply_quality']=dict(cases=sum(r['actual_route']=='WINE_DISCUSSION' for r in rows),subtotal=sum(r['assessed_subtotal'] for r in rows if r['actual_route']=='WINE_DISCUSSION'))
(base/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
im=Image.new('RGB',(1400,800),'white');d=ImageDraw.Draw(im);font='/System/Library/Fonts/Supplemental/Arial.ttf';title=ImageFont.truetype(font,35);f=ImageFont.truetype(font,26);small=ImageFont.truetype(font,22)
d.text((40,25),'100-question ASK evaluation · dataset v3',fill='#222222',font=title)
labels=[('Completeness',points['completeness']/200,f"{points['completeness']}/200"),('Scope adherence',points['scope_adherence']/200,f"{points['scope_adherence']}/200"),('Tone',points['tone']/200,f"{points['tone']}/200"),('Factual consistency',points['factual_consistency']/200,f"{points['factual_consistency']}/200"),('Task-contract success',summary['task_contract_passes']/100,f"{summary['task_contract_passes']}/100")]
for i,(name,v,txt) in enumerate(labels):
 y=120+i*105;d.text((40,y),name,fill='#222222',font=f);d.rectangle((460,y,1210,y+34),fill='#eeeeee');d.rectangle((460,y,460+750*v,y+34),fill='#397c77' if i<4 else '#71394e');d.text((1230,y),txt,fill='#222222',font=f)
d.text((40,690),f"Partial quality {summary['mean_partial_quality']:.2f}/8. Five-line verbosity unverified.",fill='#444444',font=small)
d.text((40,735),'Task success is separate from quality points. Similar question families limit independence.',fill='#444444',font=small)
im.save(base/'metrics.png')
print(json.dumps(summary,indent=2))
