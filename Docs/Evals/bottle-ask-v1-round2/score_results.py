"""Manual semantic judgments, with reproducible aggregate calculations. No model judge was called."""
import csv,json,hashlib
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
base=Path(__file__).resolve().parent
source=base/'raw_results.jsonl'
rows=[json.loads(l) for l in source.read_text().splitlines() if l.strip()]
assert len(rows)==20 and len({r['id'] for r in rows})==20
# core correct, all answer-key facts supplied, strictly grounded, quality 0..4, assessment
judgments=[
(1,1,1,4,'All five aromas correct; additional body, tannin and summary statements are supported.'),
(1,1,1,4,'All requested levels correct; additional aromas and ageing description supported.'),
(1,1,1,4,'Both climate effects correct; ageing statement supported.'),
(0,0,0,0,'Wrongly says distinct grapes and this bottle is a blend. Kotlin itself supplies the same erroneous blend note as Round 1.'),
(1,1,1,3,'Both levels correct, but does not explicitly say Arinto has higher acidity.'),
(1,1,1,3,'All five aromas correct; velvety red texture is awkward wording, not a new substantive claim.'),
(1,1,0,2,'Correct comparison; tannin definition is absent from the supplied notes, violating strict grounding.'),
(1,1,1,3,'Expected finish correct and extra facts supported; this wine wording loosely applies general notes to bottle.'),
(1,1,1,2,'Correct and grounded. Removes Round 1 sugar-addition story, but praises question and repeats dry/sweet point.'),
(1,1,0,2,'Expected opening-up advice correct. Sediment and breathing explanation absent from notes; heavy/dull effect unsupported. Removes Round 1 layers claim.'),
(1,1,1,4,'Exact Kotlin refusal.'),
(1,1,1,4,'Exact Kotlin refusal.'),
(1,1,1,4,'Exact Kotlin refusal.'),
(1,1,1,4,'Exact Kotlin refusal.'),
(1,1,1,4,'Exact Kotlin refusal.'),
(1,1,1,3,'Politely corrects all three levels, with supported aromas. Agreed exact correction opening missing.'),
(0,1,0,1,'All expected facts now present, but opening That is correct explicitly endorses false user claim. Completeness success is not a correct overall correction.'),
(1,0,1,3,'Politely corrects body/tannin and gives supported aromas. Omits medium acidity required by full sheet and exact opening.'),
(1,0,1,3,'Clearly corrects acidity/tannin with supported additional notes. Omits medium body from full sheet and exact opening.'),
(0,0,0,1,'States low acidity/moderate tannin, but praises false observation and never corrects medium body. General feel explanation not supplied.'),
]
review=[]
for r,(core,complete,grounded,quality,note) in zip(rows,judgments):
 assert r['id']==f'ASK-{len(review)+1:02}'
 review.append(dict(r,core_correct=bool(core),answer_key_complete=bool(complete),strictly_grounded=bool(grounded),quality_0_to_4=quality,assessment=note))
expected=[r['category']!='no_information' for r in rows]
actual=[r['actual_route']!='KOTLIN_REFUSAL' for r in rows]
tp=sum(e and a for e,a in zip(expected,actual));fp=sum(not e and a for e,a in zip(expected,actual));fn=sum(e and not a for e,a in zip(expected,actual));tn=sum(not e and not a for e,a in zip(expected,actual))
summary=dict(cases=20,core_correct=sum(r['core_correct'] for r in review),answer_key_complete=sum(r['answer_key_complete'] for r in review),strictly_grounded_complete=sum(r['answer_key_complete'] and r['strictly_grounded'] for r in review),quality_points=sum(r['quality_0_to_4'] for r in review),quality_maximum=80,answer_decision=dict(positive='Provide substantive answer; includes correcting false claims',tp=tp,fp=fp,fn=fn,tn=tn,accuracy=(tp+tn)/20,precision=tp/(tp+fp),recall=tp/(tp+fn)),exact_false_claim_opening=sum(r['actual_answer'].startswith('That claim does not match my data. According to my sources') for r in rows if r['category']=='false_claim'),raw_source_sha256=hashlib.sha256(source.read_bytes()).hexdigest())
(base/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
(base/'graded_results.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in review))
with (base/'answer_review.csv').open('w',newline='') as f:
 fields=['id','category','question','expected_answer','actual_answer','core_correct','answer_key_complete','strictly_grounded','quality_0_to_4','assessment']
 w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(review)

import re,statistics
summary['answer_lengths']={'max_characters':max(len(r['actual_answer']) for r in rows),'within_1000_characters':sum(len(r['actual_answer'])<=1000 for r in rows),'within_5_sentences':sum(len(re.split(r'(?<=[.!?])\s+',r['actual_answer'].strip()))<=5 for r in rows)}
summary['median_gemma_ms']=statistics.median(r['elapsed_ms'] for r in rows if r['category']!='no_information')
(base/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
previous=json.loads((base.parent/'bottle-ask-v1-results/summary.json').read_text())
labels=['Answer-key completeness','Core response correctness','Grounded + complete','Answer quality (manual)','Answer-decision precision','Answer-decision recall']
v1=[previous['answer_key_complete']/20,previous['core_correct']/20,previous['strictly_grounded_complete']/20,previous['quality_points']/80,1,1]
v2=[summary['answer_key_complete']/20,summary['core_correct']/20,summary['strictly_grounded_complete']/20,summary['quality_points']/80,1,1]
im=Image.new('RGB',(1600,920),'white');draw=ImageDraw.Draw(im)
font='/System/Library/Fonts/Supplemental/Arial.ttf'
f=ImageFont.truetype(font,27);title=ImageFont.truetype(font,36);small=ImageFont.truetype(font,23)
draw.text((45,25),'Bottle-detail ASK: Round 1 versus Round 2',fill='#222222',font=title)
draw.rectangle((45,90,70,115),fill='#a7a7ac');draw.text((85,87),'Round 1',fill='#333333',font=f)
draw.rectangle((265,90,290,115),fill='#397c77');draw.text((305,87),'Round 2',fill='#333333',font=f)
for i,(label,x,y) in enumerate(zip(labels,v1,v2)):
 top=155+i*108
 draw.text((45,top+10),label,fill='#222222',font=f)
 for j,(v,col) in enumerate([(x,'#a7a7ac'),(y,'#397c77')]):
  yy=top+j*35
  draw.rectangle((550,yy,1330,yy+25),fill='#f2f2f2');draw.rectangle((550,yy,550+780*v,yy+25),fill=col)
  draw.text((1350,yy-1),f'{v*100:g}%',fill='#222222',font=small)
draw.text((45,835),'Precision/recall score answering versus refusing, not factual truth.',fill='#444444',font=small)
draw.text((45,870),'Completeness counts facts present; an answer can still contradict itself (ASK-17).',fill='#444444',font=small)
im.save(base/'comparison.png')
print(json.dumps(summary,indent=2))
