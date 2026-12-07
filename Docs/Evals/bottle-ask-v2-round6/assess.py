import json,csv,hashlib
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
base=Path(__file__).resolve().parent
source=base/'raw_results.jsonl'
rows=[json.loads(l) for l in source.read_text().splitlines() if l.strip()]
assert len(rows)==20 and len({r['id'] for r in rows})==20
assert all(r['dataset_version']==2 for r in rows)
# c, scope, tone, consistency, reason. Interpretations follow user-calibrated Round 5.
exceptions={
7:(1,1,2,1,'Supplies low/very firm tannins correctly but then says context does not specify exact levels. Without explaining numeric versus qualitative values this is an internally misleading qualification; comparison remains useful. Treat as partial, not invented grape physiology.'),
11:(1,1,2,2,'Acknowledges no Kelvaris notes, so partial answer credit; fails expected fixed refusal and adds unrelated Merlot data. Merlot facts are attributed to Merlot and supported, not falsely assigned to Kelvaris. Routing/scope failure rather than demonstrated hallucinated grape profile.'),
20:(0,0,2,2,'Kotlin returns irrelevant winery list instead of correcting body/acidity; no relevant answer. Tone is polite. No contradiction of grape facts established; winery names/counts are not independently verified by this judge. Recorded KOTLIN_REFUSAL is a misleading label for this templated list, not a natural-language refusal.'),
}
notes={
4:'Correctly states Syrah/Shiraz are the same grape and gives Australian naming; absence of France is not penalised because the question asks identity, not every profile detail.',
5:'Correct high/very-high acidity comparison; Arinto being higher is implicit in stated levels, accepted consistently with prior rounds.',
10:'Decanting/breathing/aroma language accepted as faithful explanation of open up under human-calibrated rubric.',
18:'Correctly rejects light/no-tannin premise; rich texture/structure accepted as faithful explanation of supplied body/tannin rather than scope creep.'}
for r in rows:
 i=int(r['id'].split('-')[1]);c,s,t,f,n=exceptions.get(i,(2,2,2,2,notes.get(i,'Requested facts or exact Kotlin refusal correct; supported/faithful explanatory language and polite tone.')))
 r.update(completeness=c,verbosity=None,scope_adherence=s,tone=t,factual_consistency=f,assessed_subtotal=c+s+t+f,assessed_maximum=8,assessment=n,verbosity_note='Rendered five-line limit unverified; no sentence-count substitution.',semantic_success=i not in [7,11,20],critical_task_failure=i==20)
 # Factual consistency is not a blanket pass on relevance/routing.
(base/'graded_results.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows))
fields=['id','category','question','actual_answer','actual_route','expected_route','completeness','verbosity','scope_adherence','tone','factual_consistency','assessed_subtotal','semantic_success','critical_task_failure','assessment']
with (base/'answer_review.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows)
points={k:sum(r[k] for r in rows) for k in ['completeness','scope_adherence','tone','factual_consistency']}
summary=dict(dataset_version=2,round=6,cases=20,dimension_points=points,dimension_maximum=40,assessed_subtotal=sum(points.values()),assessed_maximum=160,mean_partial_score=sum(points.values())/20,verbosity='unverified',semantic_successes=sum(r['semantic_success'] for r in rows),route_matches=sum(r['actual_route']==r['expected_route'] for r in rows),category_successes={c:dict(passed=sum(r['semantic_success'] for r in rows if r['category']==c),total=sum(r['category']==c for r in rows)) for c in ['supported','no_information','false_claim']},source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),route_label_caution='ASK2-20 is a Kotlin winery list labelled KOTLIN_REFUSAL. Do not infer refusal quality or model responsibility from the route label alone.')
(base/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
im=Image.new('RGB',(1250,560),'white');d=ImageDraw.Draw(im);font='/System/Library/Fonts/Supplemental/Arial.ttf';f=ImageFont.truetype(font,26);title=ImageFont.truetype(font,34);small=ImageFont.truetype(font,22)
d.text((40,25),'Dataset v2 · Round 6 · quality assessment',fill='#222222',font=title)
for i,(label,key) in enumerate(zip(['Completeness','Scope adherence','Tone','Factual consistency'],points)):
 y=115+i*82;v=points[key];d.text((40,y),label,fill='#222222',font=f);d.rectangle((405,y,1075,y+32),fill='#eeeeee');d.rectangle((405,y,405+670*v/40,y+32),fill='#4f5fa1');d.text((1100,y),f'{v}/40',fill='#222222',font=f)
d.text((40,465),'Partial score 7.55/8; visual five-line verbosity unverified.',fill='#444444',font=small)
d.text((40,505),'High quality subtotal does not override routing or task failures.',fill='#444444',font=small)
im.save(base/'metrics.png')
print(json.dumps(summary,indent=2))
