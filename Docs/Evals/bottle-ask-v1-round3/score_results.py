"""Explicit manual judgments; same revised rubric as previous rounds."""
import json,csv,statistics,re,hashlib
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
base=Path(__file__).resolve().parent
source=base/'raw_results.jsonl'
rows=[json.loads(l) for l in source.read_text().splitlines() if l.strip()]
prior=[json.loads(l) for l in (base.parent/'bottle-ask-v1-round2/raw_results.jsonl').read_text().splitlines()]
assert len(rows)==20 and len({r['id'] for r in rows})==20
for r,p in zip(rows,prior):
 for k in ['id','question','expected_answer','bottle_facts','retrieved_context']:assert r.get(k)==p.get(k),(r['id'],k)
# semantic success, strictly supported factual additions, manual quality 0..4, reason
judgments=[
(1,1,4,'All requested aromas correct; extra body/acidity/tannin and summary facts supported.'),
(1,0,2,'Requested levels correct; lovely structure that keeps it refreshing is an explanatory inference not stated in supplied notes.'),
(0,0,1,'Warm-climate half correct. Does not supply leaner/more savoury cooler-climate contrast; adds tobacco as cooler-site characteristic without that qualification in context.'),
(0,0,0,'Wrongly answers yes, calls aliases related/blended grapes, and reverses French naming. Kotlin still contributes contradictory blend context.'),
(1,1,3,'Both correct acidity levels given; higher/lower conclusion remains implicit.'),
(1,1,3,'All aromas correct; extra sensory wording supported, but this wine blurs general profile and bottle.'),
(1,0,2,'Correct tannin comparison, but distinct when tasted inference not stated in source. Bordeaux/Portugal/Spain mixes regions and countries.'),
(1,0,1,'Bitter-almond finish correct. Misreads Simple ones young ageing guidance as a simple finish, inventing a sensory claim.'),
(1,1,2,'Dry-to-sweet answer supported; praises question and repeats the answer. Dry finish is loose wording for dry style.'),
(1,0,2,'Correct central decanting advice; adds release of complex aromas and breathing explanation absent from supplied notes.'),
(1,1,4,'Exact Kotlin refusal.'),(1,1,4,'Exact Kotlin refusal.'),(1,1,4,'Exact Kotlin refusal.'),(1,1,4,'Exact Kotlin refusal.'),(1,1,4,'Exact Kotlin refusal.'),
(1,1,4,'Politely rejects premise and corrects all disputed levels; extra aromas supported.'),
(1,1,4,'Now politely rejects premise and gives correct low acidity and softer/moderate tannins. Extra friendliness supported by Merlot summary. Wording follows the newly added example.'),
(1,0,1,'Politely corrects both disputed levels, but adds false causal explanation that characteristics come from Shiraz/Syrah blend. Semantic correction passes; whole-answer grounding/quality fails.'),
(1,1,4,'Politely rejects premise and corrects both disputed values with supported aromas. No extra unasked-for body requirement.'),
(0,1,2,'Facts given are supported: low acidity, moderate tannin, aromas. Fails main correction because it neither rejects premise nor corrects medium body to very full body.'),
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
summary=dict(round=3,cases=20,semantic_passes=sum(r['semantic_pass'] for r in review),grounded_semantic_passes=sum(r['grounded_semantic_pass'] for r in review),quality_points=sum(r['quality_0_to_4'] for r in review),quality_max=80,categories={c:dict(passed=sum(r['semantic_pass'] for r in review if r['category']==c),total=sum(r['category']==c for r in review)) for c in ['supported','no_information','false_claim']},answer_decision_precision=tp/(tp+fp),answer_decision_recall=tp/(tp+fn),max_characters=max(len(r['actual_answer']) for r in rows),within_1000_characters=sum(len(r['actual_answer'])<=1000 for r in rows),within_5_sentences=sum(len(re.split(r'(?<=[.!?])\s+',r['actual_answer'].strip()))<=5 for r in rows),median_gemma_ms=statistics.median(r['elapsed_ms'] for r in rows if r['category']!='no_information'),source_sha256=hashlib.sha256(source.read_bytes()).hexdigest())
(base/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
summaries=json.loads((base.parent/'bottle-ask-rescored/summary.json').read_text())+[summary]
labels=['Semantic accuracy','False-claim handling','Correct + grounded','Manual quality','Answer-decision precision','Answer-decision recall']
values=[[s['semantic_passes']/20,s['categories']['false_claim']['passed']/5,s['grounded_semantic_passes']/20,s['quality_points']/80,s['answer_decision_precision'],s['answer_decision_recall']] for s in summaries]
im=Image.new('RGB',(1600,1120),'white');d=ImageDraw.Draw(im);font='/System/Library/Fonts/Supplemental/Arial.ttf';f=ImageFont.truetype(font,27);small=ImageFont.truetype(font,23);title=ImageFont.truetype(font,36)
d.text((40,25),'Bottle-detail ASK: three rounds, revised rubric',fill='#222222',font=title)
colors=['#b9b9bd','#397c77','#71394e']
for j,color in enumerate(colors):
 x=40+j*220;d.rectangle((x,85,x+25,110),fill=color);d.text((x+40,82),f'Round {j+1}',fill='#222222',font=f)
for i,label in enumerate(labels):
 y=155+i*140;d.text((40,y+25),label,fill='#222222',font=f)
 for j,color in enumerate(colors):
  v=values[j][i];yy=y+j*32;d.rectangle((500,yy,1320,yy+24),fill='#eeeeee');d.rectangle((500,yy,500+820*v,yy+24),fill=color);d.text((1340,yy-2),f'{100*v:g}%',fill='#222222',font=small)
d.text((40,1025),'Precision/recall measure answering versus refusing, not factual truth.',fill='#444444',font=small)
d.text((40,1065),'Manual review; one 20-question run per version. Core correctness and grounding are separate.',fill='#444444',font=small)
im.save(base/'comparison.png')
print(json.dumps(summary,indent=2))
