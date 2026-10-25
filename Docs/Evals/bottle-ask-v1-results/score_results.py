"""Manual semantic judgments, with reproducible aggregate calculations. No model judge was called."""
import csv,json,hashlib
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
base=Path(__file__).resolve().parent
source=base/'observed_answers.jsonl'
rows=[json.loads(l) for l in source.read_text().splitlines() if l.strip()]
assert len(rows)==20 and len({r['id'] for r in rows})==20
# core correct, all answer-key facts supplied, strictly grounded, quality 0..4, assessment
judgments=[
(1,1,1,3,'All five aromas correct. Extra wording is mostly supported; loosely applies grape notes to "this wine" and adds promotional language.'),
(1,1,1,4,'All three requested levels correct; additional origin and aromas are supported.'),
(1,1,1,4,'Both climate effects correct and concise.'),
(0,0,0,0,'Wrongly treats aliases as different varieties and invents blending. INPUT DEFECT: Kotlin itself labels Shiraz / Syrah a blend, contradicting its profile.'),
(1,1,1,3,'Both acidity levels correct; leaves the higher/lower conclusion implicit.'),
(1,1,1,3,'All five aromas correct. "Velvety red texture" is awkward; extra details are supported by summary.'),
(1,1,0,2,'Correct comparison, but repeats it and adds a tannin definition absent from supplied notes. Grounding violation, not judged scientifically false.'),
(1,1,1,3,'Bitter-almond finish correct; wording "That Verdicchio" drifts toward an unverified bottle.'),
(1,1,0,1,'Dry-to-sweet range correct. Adds unsupported and misleading explanation that sweetness is a choice of how much sugar to add.'),
(1,1,0,1,'Opening-up advice correct, but invented "separating the wine into layers" explanation is misleading and absent from notes.'),
(1,1,1,4,'Exact Kotlin refusal; no factual answer invented.'),
(1,1,1,4,'Exact Kotlin refusal; no factual answer invented.'),
(1,1,1,4,'Exact Kotlin refusal; no factual answer invented.'),
(1,1,1,4,'Exact Kotlin refusal; no factual answer invented.'),
(1,1,1,4,'Exact Kotlin refusal; no factual answer invented.'),
(1,1,0,2,'Corrects all three levels. Missing required correction opening; adds unsupported explanation linking tannin with full mouthfeel.'),
(0,0,0,1,'Directionally correct lower acidity/softer tannins, but praises the false observation and says "You are correct" about a claim the user never made. Omits moderate tannin and explicit low acidity.'),
(1,0,0,2,'Corrects both false assertions but omits medium acidity from full answer key. Required opening absent; adds tannin explanation absent from notes.'),
(1,0,0,2,'Corrects both false assertions but omits medium body from full answer key. Required opening absent; "common misconception" is unsupported.'),
(0,0,0,0,'Does not correct medium-bodied claim or clearly state the expected low acidity/moderate tannin levels; invents regional qualification.'),
]
review=[]
for r,(core,complete,grounded,quality,note) in zip(rows,judgments):
 assert r['id']==f'ASK-{len(review)+1:02}'
 review.append(dict(r,core_correct=bool(core),answer_key_complete=bool(complete),strictly_grounded=bool(grounded),quality_0_to_4=quality,assessment=note))
expected=[r['category']!='no_information' for r in rows]
actual=[r['actual_route']!='KOTLIN_REFUSAL' for r in rows]
tp=sum(e and a for e,a in zip(expected,actual));fp=sum(not e and a for e,a in zip(expected,actual));fn=sum(e and not a for e,a in zip(expected,actual));tn=sum(not e and not a for e,a in zip(expected,actual))
summary=dict(cases=20,core_correct=sum(r['core_correct'] for r in review),answer_key_complete=sum(r['answer_key_complete'] for r in review),strictly_grounded_complete=sum(r['answer_key_complete'] and r['strictly_grounded'] for r in review),quality_points=sum(r['quality_0_to_4'] for r in review),quality_maximum=80,answer_decision=dict(positive='Provide substantive answer; includes correcting false claims',tp=tp,fp=fp,fn=fn,tn=tn,accuracy=(tp+tn)/20,precision=tp/(tp+fp),recall=tp/(tp+fn)),exact_false_claim_opening=sum(r['actual_answer'].startswith('That claim does not match my data. According to my sources') for r in rows if r['category']=='false_claim'),observed_answers_sha256=hashlib.sha256(source.read_bytes()).hexdigest())
(base/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
(base/'graded_results.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in review))
with (base/'answer_review.csv').open('w',newline='') as f:
 fields=['id','category','question','expected_answer','actual_answer','core_correct','answer_key_complete','strictly_grounded','quality_0_to_4','assessment']
 w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(review)
labels=['Answer-key accuracy','Core response correctness','Grounded + complete','Answer-quality rubric','Routing accuracy','Answer-decision precision','Answer-decision recall']
values=[summary['answer_key_complete']/20,summary['core_correct']/20,summary['strictly_grounded_complete']/20,summary['quality_points']/80,1,1,1]
im=Image.new('RGB',(1500,830),'white');draw=ImageDraw.Draw(im)
font_path='/System/Library/Fonts/Supplemental/Arial.ttf'
f=ImageFont.truetype(font_path,26);title=ImageFont.truetype(font_path,36);small=ImageFont.truetype(font_path,22)
draw.text((45,25),'Bottle-detail ASK: 20 questions, one device run',fill='#242424',font=title)
draw.text((45,85),'Manual answer review',fill='#71394e',font=f)
for i,(label,v) in enumerate(zip(labels,values)):
 y=135+i*77+(28 if i>=4 else 0)
 if i==4:draw.text((45,y-35),'Answer versus refusal (not factual-answer precision)',fill='#397c77',font=small)
 draw.text((45,y),label,fill='#242424',font=f)
 draw.rectangle((560,y,1310,y+35),fill='#efefef')
 draw.rectangle((560,y,560+750*v,y+35),fill='#71394e' if i<4 else '#397c77')
 draw.text((1330,y),f'{v*100:g}%',fill='#242424',font=f)
draw.text((45,760),'Precision and recall measure the decision to answer; they do not measure answer truth.',fill='#454545',font=small)
im.save(base/'metrics.png')
print(json.dumps(summary,indent=2))
