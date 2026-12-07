import json,csv
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
base=Path(__file__).resolve().parent
summaries=[]
for round_number,folder in [(1,'bottle-ask-v1-results'),(2,'bottle-ask-v1-round2')]:
 rows=[json.loads(l) for l in (base.parent/folder/'graded_results.jsonl').read_text().splitlines()]
 for r in rows:
  r['round']=round_number
  # Same semantic judgment as the previous core score, now the primary accuracy measure.
  r['semantic_pass']=r['core_correct']
  r['grounded_semantic_pass']=r['semantic_pass'] and r['strictly_grounded']
  if r['category']=='false_claim':
   r['revised_note']='Pass requires polite rejection and correction of disputed fields. No literal opening or unasked-for field required.'
   if round_number==2 and r['id'] in ['ASK-16','ASK-18','ASK-19']:
    r['quality_0_to_4']=4
    r['revised_note']+=' Previously noted wording/extra-field omissions are no longer quality penalties; all added facts are supported.'
   elif round_number==1 and r['id'] in ['ASK-16','ASK-18','ASK-19']:
    r['revised_note']+=' Semantic pass; quality remains 2/4 because unsupported explanatory content remains.'
   else:r['revised_note']+=' Failure: agreement with a false premise or failure to correct all disputed fields.'
  else:r['revised_note']='Unchanged supported-answer/refusal judgment.'
 path=base/f'round{round_number}_review.csv'
 fields=['round','id','category','question','expected_answer','actual_answer','semantic_pass','grounded_semantic_pass','quality_0_to_4','revised_note']
 with path.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows)
 (base/f'round{round_number}_graded.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows))
 categories={c:dict(passed=sum(r['semantic_pass'] for r in rows if r['category']==c),total=sum(r['category']==c for r in rows)) for c in ['supported','no_information','false_claim']}
 expected=[r['category']!='no_information' for r in rows];actual=[r['actual_route']!='KOTLIN_REFUSAL' for r in rows]
 tp=sum(e and a for e,a in zip(expected,actual));fp=sum(not e and a for e,a in zip(expected,actual));fn=sum(e and not a for e,a in zip(expected,actual))
 summaries.append(dict(round=round_number,cases=20,semantic_passes=sum(r['semantic_pass'] for r in rows),grounded_semantic_passes=sum(r['grounded_semantic_pass'] for r in rows),quality_points=sum(r['quality_0_to_4'] for r in rows),quality_max=80,categories=categories,answer_decision_precision=tp/(tp+fp),answer_decision_recall=tp/(tp+fn)))
(base/'summary.json').write_text(json.dumps(summaries,indent=2)+'\n')
labels=['Semantic accuracy','False-claim handling','Correct + grounded','Manual answer quality','Answer-decision precision','Answer-decision recall']
values=[[s['semantic_passes']/20,s['categories']['false_claim']['passed']/5,s['grounded_semantic_passes']/20,s['quality_points']/80,s['answer_decision_precision'],s['answer_decision_recall']] for s in summaries]
im=Image.new('RGB',(1560,900),'white');d=ImageDraw.Draw(im);font='/System/Library/Fonts/Supplemental/Arial.ttf'
f=ImageFont.truetype(font,26);small=ImageFont.truetype(font,23);title=ImageFont.truetype(font,36)
d.text((40,25),'Revised scoring: meaning and correction, not exact wording',fill='#222222',font=title)
for j,(label,color) in enumerate([('Round 1','#a7a7ac'),('Round 2','#397c77')]):
 x=40+j*220;d.rectangle((x,85,x+25,110),fill=color);d.text((x+40,82),label,fill='#222222',font=f)
for i,label in enumerate(labels):
 y=145+i*108;d.text((40,y+12),label,fill='#222222',font=f)
 for j,color in enumerate(['#a7a7ac','#397c77']):
  v=values[j][i];yy=y+j*35;d.rectangle((505,yy,1305,yy+26),fill='#eeeeee');d.rectangle((505,yy,505+800*v,yy+26),fill=color);d.text((1325,yy-1),f'{100*v:g}%',fill='#222222',font=small)
d.text((40,820),'Precision/recall measure answering versus refusing, not factual truth.',fill='#444444',font=small)
d.text((40,855),'Quality is manual review; one 20-question run per round.',fill='#444444',font=small)
im.save(base/'comparison.png')
print(json.dumps(summaries,indent=2))
