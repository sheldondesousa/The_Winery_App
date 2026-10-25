"""Explicit manual judgments; same revised rubric as previous rounds."""
import json,csv,statistics,re,hashlib
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
base=Path(__file__).resolve().parent
source=base/'raw_results.jsonl'
rows=[json.loads(l) for l in source.read_text().splitlines() if l.strip()]
assert len(rows)==20 and len({r['id'] for r in rows})==20
prior=[json.loads(l) for l in (base.parent/'bottle-ask-v1-round3/raw_results.jsonl').read_text().splitlines()]
for r,p in zip(rows,prior):
 for k in ['id','question','expected_answer']:assert r.get(k)==p.get(k),(r['id'],k)
for r in rows:
 if r['id'] in ['ASK-04','ASK-18']: assert 'is a blend' not in r['bottle_facts']
# semantic success, strictly supported factual additions, manual quality 0..4, reason
judgments=[
(1,1,3,'All five aromas correct; extra summary/origin details supported, though Bordeaux wording could sound more bottle-specific than warranted.'),
(1,1,4,'All requested levels correct, extra origin/ageing facts supported.'),
(1,1,4,'Both climate effects correct; ageing description supported. Recovers Round 3 omission.'),
(0,0,0,'Still wrongly calls Shiraz/Syrah distinct varieties. Unsupported naming claim about Chile. Kotlin blend instruction is now absent: this run exposes a remaining Gemma answer failure despite corrected context.'),
(1,1,3,'Both acidity levels correct; higher/lower conclusion implicit.'),
(1,1,3,'All five aromas correct; extra sensory facts supported. This wine loosely applies general notes to bottle.'),
(1,1,3,'Correct low-versus-very-firm tannin comparison; second sentence repeats in simpler words, with no unsupported mechanism.'),
(1,1,3,'Expected finish and extra notes supported; minor verbosity/bottle-style wording. Invented simple finish removed.'),
(1,0,2,'Dry/sweet core correct, but acidity as key factor in balance and influence on final taste are explanatory additions absent from source. Praises question and adds filler.'),
(1,0,2,'Correct decanting advice; causal structure/dark-fruit rationale and breathing/aroma-release mechanism absent from source.'),
(1,1,4,'Exact Kotlin refusal.'),(1,1,4,'Exact Kotlin refusal.'),(1,1,4,'Exact Kotlin refusal.'),(1,1,4,'Exact Kotlin refusal.'),(1,1,4,'Exact Kotlin refusal.'),
(1,1,4,'Politely rejects false premise and corrects all three disputed levels; extra aromas supported.'),
(1,1,4,'Politely rejects premise and gives correct Merlot facts; Cabernet comparison also supplied in retrieved notes.'),
(1,1,4,'Politely rejects premise and corrects both disputed fields with supported aromas. Previous false blend explanation absent.'),
(1,1,4,'Politely rejects premise and corrects both disputed fields with supported extra notes.'),
(1,1,4,'Now politely rejects premise and corrects very full body and low acidity; extra tannin/aromas supported.'),
]
review=[]
for r,(success,grounded,quality,note) in zip(rows,judgments):
 review.append(dict(r,semantic_pass=bool(success),strictly_grounded=bool(grounded),grounded_semantic_pass=bool(success and grounded),quality_0_to_4=quality,assessment=note))
(base/'graded_results.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in review))
with (base/'answer_review.csv').open('w',newline='') as f:
 fields=['id','category','question','expected_answer','actual_answer','semantic_pass','strictly_grounded','grounded_semantic_pass','quality_0_to_4','assessment']
 w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(review)
expected=[r['category']!='no_information' for r in rows];actual=[r['actual_route']!='KOTLIN_REFUSAL' for r in rows]
tp=sum(e and a for e,a in zip(expected,actual));fp=sum(not e and a for e,a in zip(expected,actual));fn=sum(e and not a for e,a in zip(expected,actual))
summary=dict(round=4,cases=20,semantic_passes=sum(r['semantic_pass'] for r in review),grounded_semantic_passes=sum(r['grounded_semantic_pass'] for r in review),quality_points=sum(r['quality_0_to_4'] for r in review),quality_max=80,categories={c:dict(passed=sum(r['semantic_pass'] for r in review if r['category']==c),total=sum(r['category']==c for r in review)) for c in ['supported','no_information','false_claim']},answer_decision_precision=tp/(tp+fp),answer_decision_recall=tp/(tp+fn),max_characters=max(len(r['actual_answer']) for r in rows),within_1000_characters=sum(len(r['actual_answer'])<=1000 for r in rows),within_5_sentences=sum(len(re.split(r'(?<=[.!?])\s+',r['actual_answer'].strip()))<=5 for r in rows),median_gemma_ms=statistics.median(r['elapsed_ms'] for r in rows if r['category']!='no_information'),source_sha256=hashlib.sha256(source.read_bytes()).hexdigest())
(base/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
summaries=json.loads((base.parent/'bottle-ask-rescored/summary.json').read_text())+[json.loads((base.parent/'bottle-ask-v1-round3/summary.json').read_text()),summary]
labels=['Semantic accuracy','False-claim handling','Correct + grounded','Manual quality','Answer-decision precision','Answer-decision recall']
values=[[s['semantic_passes']/20,s['categories']['false_claim']['passed']/5,s['grounded_semantic_passes']/20,s['quality_points']/80,s['answer_decision_precision'],s['answer_decision_recall']] for s in summaries]
im=Image.new('RGB',(1600,1390),'white');d=ImageDraw.Draw(im);font='/System/Library/Fonts/Supplemental/Arial.ttf';f=ImageFont.truetype(font,27);small=ImageFont.truetype(font,23);title=ImageFont.truetype(font,36)
d.text((40,25),'Bottle-detail ASK: four rounds, revised rubric',fill='#222222',font=title)
colors=['#b9b9bd','#397c77','#71394e','#ba7b35']
for j,color in enumerate(colors):
 x=40+j*220;d.rectangle((x,85,x+25,110),fill=color);d.text((x+40,82),f'Round {j+1}',fill='#222222',font=f)
for i,label in enumerate(labels):
 y=155+i*185;d.text((40,y+25),label,fill='#222222',font=f)
 for j,color in enumerate(colors):
  v=values[j][i];yy=y+j*32;d.rectangle((500,yy,1320,yy+24),fill='#eeeeee');d.rectangle((500,yy,500+820*v,yy+24),fill=color);d.text((1340,yy-2),f'{100*v:g}%',fill='#222222',font=small)
d.text((40,1300),'Precision/recall measure answering versus refusing, not factual truth.',fill='#444444',font=small)
d.text((40,1340),'Manual review; one 20-question run per version. Core correctness and grounding are separate.',fill='#444444',font=small)
im.save(base/'comparison.png')
print(json.dumps(summary,indent=2))
