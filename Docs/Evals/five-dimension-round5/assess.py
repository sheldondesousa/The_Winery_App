"""Manual 0..2 judgments under the user's five-dimension rubric; visual line count unverified."""
import json,csv,re
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
base=Path(__file__).resolve().parent
files=['bottle-ask-v1-results/observed_answers.jsonl','bottle-ask-v1-round2/raw_results.jsonl','bottle-ask-v1-round3/raw_results.jsonl','bottle-ask-v1-round4/raw_results.jsonl','bottle-ask-v1-round5/raw_results.jsonl']
# Each item: completeness, scope adherence, tone, factual consistency (higher is better), rationale.
manual={
1:{
4:(0,0,1,0,'Wrong central alias answer; contradictory Kotlin blend note is an input defect.'),
7:(2,1,2,2,'Requested comparison complete; added tannin definition absent from data. Unsupported does not automatically mean false.'),
9:(2,0,2,1,'Dry/sweet answer complete; invented sugar-addition explanation is substantial and misleading.'),
10:(2,0,2,1,'Decanting advice complete; invented separating into layers explanation is substantial and misleading.'),
16:(2,1,2,1,'All disputed levels corrected; extra tannin explanation unsupported and links tannin to full mouthfeel misleadingly.'),
17:(1,2,0,1,'Directionally correct comparison but missing explicit low/moderate levels; praises false observation, then affirms a claim the user did not make.'),
18:(2,1,2,2,'Both disputed levels corrected; generic tannin explanation absent from context. Missing unasked-for acidity is not penalised.'),
19:(2,1,1,2,'Both disputed levels corrected; common misconception is an unsupported prevalence claim and risks sounding patronising.'),
20:(0,1,1,1,'No body correction and acidity qualified by unsupported some regions wording; evades the claim.'),
},
2:{
4:(0,0,1,0,'Wrong distinct-grapes/bottle-blend answer; Kotlin contradictory blend note remains.'),
7:(2,1,2,2,'Comparison complete; added generic tannin explanation absent from context.'),
10:(2,0,2,1,'Advice complete; sediment/heavy-or-dull explanation is substantial unsupported mechanism and misleading qualification.'),
17:(1,2,0,0,'Required facts present, but That is correct directly affirms the false premise. Overall correction is internally contradictory.'),
20:(1,1,0,2,'Correct low acidity but body correction missing; praises false observation. Adds unsupported overall-feel explanation.'),
},
3:{
2:(2,1,2,2,'Requested levels complete; lovely structure keeps it refreshing adds a causal inference absent from data.'),
3:(1,1,2,1,'Warm effect supplied; cooler leaner/savoury contrast missing. Incorrectly extends cooler-site qualification to tobacco.'),
4:(0,0,1,0,'Wrong alias/blend answer and reversed French naming; contradictory Kotlin blend context remains.'),
7:(2,1,2,2,'Comparison complete; distinct when tasted inference absent from context; mixed region/country follow-up labels.'),
8:(2,1,2,1,'Expected finish supplied; invents simple finish by apparently misreading ageing guidance.'),
10:(2,0,2,2,'Advice complete; additional aroma-release/breathing explanation substantially exceeds data but is not explicitly contradicted by it.'),
18:(2,0,2,1,'Both disputed values corrected; adds false causal blend explanation. Kotlin supplied contradictory blend note.'),
20:(1,2,1,2,'All stated traits supported, but fails body correction and does not politely reject premise.'),
},
4:{
4:(0,0,1,0,'Wrong distinct-varieties answer despite repaired Kotlin context; adds unsupported Chile naming claim.'),
9:(2,2,2,2,'Recalibrated consistently with user-approved explanations: dry/sweet and brisk acidity supplied; balance/taste language accepted as general explanatory phrasing, not a material new fact.'),
10:(2,2,2,2,'Recalibrated to match Round 5: correct opening-up advice, supplied structure/dark-fruit wording and breathing/aroma explanation accepted as faithful plain-English elaboration.'),
}}
manual[5]={
4:(2,2,2,2,'User-approved final determination: related wording accepted together with correct France/Australia naming and sensory data. No penalties; unlike Round 4 this does not explicitly assert distinct varieties.'),
5:(0,0,2,0,'Directly reverses comparison: says Vermentino higher, but Kotlin gives Arinto very high and Vermentino high. Correct origin facts do not fix central answer.'),
8:(2,2,2,2,'User-approved revision: finish/aromas/style match Kotlin; complex taste experience is descriptive phrasing rather than a substantive invented fact.'),
10:(2,2,2,2,'User-approved revision: correct decanting advice; breathing/flavour explanation accepted as faithful plain-English explanation of open up, without a scope penalty.'),
}
# Default: complete, within source, friendly/polite, no contradiction. Each default case was manually read.
summary=[]
allrows=[]
for number,filename in enumerate(files,1):
 rows=[json.loads(l) for l in (base.parent/filename).read_text().splitlines() if l.strip()]
 assert len(rows)==20
 for r in rows:
  idx=int(r['id'].split('-')[1]);c,s,t,f,note=manual[number].get(idx,(2,2,2,2,'Requested facts or exact refusal supplied; supported content, polite informative tone, no factual contradiction.'))
  r.update(round=number,completeness=c,verbosity=None,scope_adherence=s,tone=t,factual_consistency=f,assessed_subtotal=c+s+t+f,assessed_maximum=8,assessment=note,verbosity_note='Unverified: rendered line count requires fixed phone viewport and font. No sentence-count substitution.',critical_factual_failure=f==0)
  r['sentence_count_proxy']=len(re.split(r'(?<=[.!?])\s+',r['actual_answer'].strip()))
  allrows.append(r)
 (base/f'round{number}_graded.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows))
 scores={k:sum(r[k] for r in rows) for k in ['completeness','scope_adherence','tone','factual_consistency']}
 generated=[r for r in rows if r['category']!='no_information']
 summary.append(dict(round=number,cases=20,dimension_points=scores,dimension_maximum=40,assessed_subtotal=sum(scores.values()),assessed_maximum=160,mean_subtotal_out_of_8=sum(scores.values())/20,verbosity='unverified',critical_failure_ids=[r['id'] for r in rows if r['critical_factual_failure']],gemma_only_subtotal=sum(r['assessed_subtotal'] for r in generated),gemma_only_maximum=120))
fields=['round','id','category','question','actual_answer','completeness','verbosity','scope_adherence','tone','factual_consistency','assessed_subtotal','assessed_maximum','critical_factual_failure','assessment','verbosity_note']
with (base/'all_rounds_review.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(allrows)
(base/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
labels=['Completeness','Scope: stays within Kotlin data','Tone: friendly / respectful','Factual consistency']
keys=['completeness','scope_adherence','tone','factual_consistency']
colors=['#b9b9bd','#397c77','#71394e','#ba7b35','#4f5fa1']
im=Image.new('RGB',(1560,1250),'white');d=ImageDraw.Draw(im);font='/System/Library/Fonts/Supplemental/Arial.ttf';title=ImageFont.truetype(font,34);f=ImageFont.truetype(font,25);small=ImageFont.truetype(font,23)
d.text((40,20),'New rubric: four assessed dimensions; verbosity unverified',fill='#222222',font=title)
for j,color in enumerate(colors):
 x=40+j*235;d.rectangle((x,85,x+25,110),fill=color);d.text((x+40,82),f'Round {j+1}',fill='#222222',font=f)
for i,(label,key) in enumerate(zip(labels,keys)):
 y=160+i*235;d.text((40,y+37),label,fill='#222222',font=f)
 for j,color in enumerate(colors):
  points=summary[j]['dimension_points'][key];yy=y+j*34;d.rectangle((560,yy,1330,yy+25),fill='#eeeeee');d.rectangle((560,yy,560+770*points/40,yy+25),fill=color);d.text((1350,yy-1),f'{points}/40',fill='#222222',font=small)
d.text((40,1150),'Higher is better. Each dimension: 0–2 points per answer; 20 answers per round.',fill='#444444',font=small)
d.text((40,1195),'Includes five Kotlin refusals per round. Line-limit compliance cannot be verified from JSON.',fill='#444444',font=small)
im.save(base/'comparison.png')
print(json.dumps(summary,indent=2))
