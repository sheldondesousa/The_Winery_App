"""Manual semantic claim review; deterministic aggregation. No answer-key text goes to the model.
Preserves the earlier calibration: deduplicate within an answer, split aromas and trait
levels, accept faithful explanations, and treat a connected identity/style contrast as
one relational claim. These are assistant judgments pending human review.
"""
import csv,json,hashlib,statistics,subprocess,shutil
from pathlib import Path
base=Path(__file__).resolve().parent
source=Path('/Users/sheldondesousa/Downloads/bottle-ask-v3-1792336364299.jsonl')
rows=[json.loads(l) for l in source.read_text().splitlines() if l.strip()]
assert len(rows)==100 and len({r['id'] for r in rows})==100
# Independent claim inventory for this execution, not inherited old generated answers.
claims={
1:'Merlot aroma cedar|Merlot aroma bay leaf|Merlot aroma cocoa|Merlot aroma black cherry|Merlot aroma plum|Merlot plush and rounded|Merlot friendly for newcomers|Warm Merlot jammy and generous',
2:'Pinot Noir medium body|Pinot Noir high acidity|Pinot Noir low tannin|Pinot Noir aroma rose|Pinot Noir aroma forest floor|Pinot Noir aroma wild strawberry|Pinot Noir aroma raspberry|Pinot Noir aroma cherry|Pinot Noir delicate and prized|Pinot Noir sensitive to climate and soil',
3:'Warm Cabernet darker and plusher|Cool Cabernet leaner and savoury|Climate changes Cabernet flavour expression',
4:'Syrah label names Syrah grape|Syrah and Shiraz are distinct related grapes with styles depending on which grape is used',
5:'Vermentino very high acidity|Arinto very high acidity|Both grapes sharp and refreshing',
6:'Carmenere aroma herbs|Carmenere aroma cocoa|Carmenere aroma spice|Carmenere aroma red pepper|Carmenere aroma blackberry|Carmenere velvety texture|Carmenere green pepper character',
7:'Barbera low tannins|Petit Verdot very firm tannins|Tannins experienced as mouth drying|Context specifies no exact tannin levels for either grape',
8:'Verdicchio citrus freshness|Verdicchio gently bitter almond finish|Verdicchio refreshing summer style',
9:'Scheurebe dry through sweet|Scheurebe high acidity|High acidity gives bright refreshing character',
10:'Decanting opens Mourvedre|Decanting releases aromas and flavours',
16:'Pinot Noir medium body|Pinot Noir high acidity|Pinot Noir low tannins|Pinot Noir aroma rose|Pinot Noir aroma forest floor|Pinot Noir aroma wild strawberry|Pinot Noir aroma raspberry|Pinot Noir aroma cherry',
17:'Merlot moderate tannins|Merlot softer tannins than Cabernet Sauvignon|Merlot full body|Merlot low acidity',
18:'Shiraz very full body|Shiraz very firm tannins|Full body means substantial texture|Firm tannins give noticeable structure',
19:'Vermentino high acidity|Vermentino no tannins|Vermentino aroma sea salt|Vermentino aroma almond|Vermentino aroma green apple|Vermentino aroma white peach|Vermentino aroma citrus|Vermentino zesty refreshing finish',
20:'Garnacha very full body|Garnacha low acidity|Garnacha moderate tannins|Garnacha aroma dried herbs|Garnacha aroma white pepper|Garnacha aroma red cherry|Garnacha aroma raspberry|Garnacha aroma strawberry',
21:'Merlot full body|Merlot plush rounded easy to like|Merlot low acidity|Merlot moderate tannins|Merlot softer tannins than Cabernet Sauvignon Blanc|Merlot aroma cedar|Merlot aroma bay leaf|Merlot aroma cocoa|Merlot aroma black cherry|Merlot aroma plum',
22:'Pinot Noir medium body|Medium body means balanced palate weight|Pinot Noir high acidity|High acidity gives lively feel',
23:'Cabernet Sauvignon full body|Full body means substantial palate weight|Cabernet Sauvignon medium to high acidity|Cabernet Sauvignon very firm tannins',
24:'Shiraz very full body|Very full body means rich substantial texture|Shiraz deep flavours',
25:'Bobal medium body|Medium body means moderate palate weight|Bobal Spanish red grape|Bobal bright acidity|Bobal plenty of red fruit',
26:'Carmenere full body|Full body means rich substantial texture|Carmenere velvety texture',
27:'Barbera medium body|Medium body means balanced palate weight|Barbera juicy red wine',
28:'Arinto medium body|Medium body means medium palate weight|Arinto crisp white|Arinto very high acidity|High acidity gives sharp fresh feeling',
29:'Petit Verdot full body|Full body means rich substantial palate weight|Petit Verdot very firm tannins|Tannins are compounds giving mouth drying',
30:'Verdicchio medium body|Medium body means balanced palate weight|Verdicchio can be fresh summer style or weightier ageworthy white',
31:'Garnacha very full body|Very full body means substantial palate weight|Garnacha likes sun|Garnacha generous warming reds',
32:'Scheurebe medium body|Medium body means medium palate weight|Scheurebe high acidity|High acidity gives bright lively feel',
33:'Vermentino medium body|Medium body means balanced palate weight|Vermentino sunny seaside white|Vermentino refreshing finish',
34:'Mourvedre very full body|Very full body means rich substantial palate weight',
35:'Dornfelder full body|Full body means substantial palate weight|Dornfelder moderate acidity|Dornfelder moderate tannins|Tannins are compounds giving structure and drying sensation',
36:'Merlot low acidity|Low acidity means less sharp tart flavour|Merlot full body|Merlot moderate tannins|Merlot softer tannins than Cabernet Sauvignon Blanc',
37:'Pinot Noir high acidity|High acidity gives lively refreshing feel|Acidity contributes structure and freshness',
38:'Cabernet Sauvignon medium to high acidity|Acidity gives tartness and balance|Acidity contributes freshness and structure',
39:'Shiraz medium acidity|Medium acidity means balanced tartness',
40:'Bobal high acidity|High acidity gives fresh tartness|High acidity contributes bright red fruit character',
41:'Carmenere low acidity|Low acidity means less sharp tart flavour|Low acidity supports smooth soft feel',
42:'Barbera medium to high acidity|Acidity gives lively refreshing tartness',
43:'Arinto very high acidity|Arinto stays crisp fresh in heat|Arinto no tannins|Arinto refreshing character',
44:'Petit Verdot high acidity|High acidity gives briskness and structure|High acidity contributes freshness and balance',
45:'Verdicchio high acidity|High acidity gives bright lively freshness|Verdicchio summer sipping style',
46:'Garnacha low acidity|Low acidity means soft rather than sharp tart palate',
47:'Scheurebe high acidity|High acidity gives brisk lively refreshing feel|High acidity gives crisp zesty feel',
48:'Vermentino high acidity|Acidity gives zesty refreshing citrusy feel|Vermentino white peach character|Vermentino sea salt character',
49:'Mourvedre high acidity|Acidity contributes freshness and vibrancy|Acidity supports richer flavours',
50:'Dornfelder moderate acidity|Moderate acidity means balanced not excessive tartness|Acidity contributes freshness|Dornfelder full body|Moderate acidity balances full body',
51:'Merlot moderate tannins|Merlot softer tannins than Cabernet Sauvignon|Moderate soft tannins not harsh|Merlot full body|Merlot low acidity|Full body and low acidity contribute smooth texture',
52:'Pinot Noir low tannin|Low tannin means less harsh drying texture|Soft tannins contribute silky delicate texture',
53:'Cabernet Sauvignon very firm tannins|Tannins are compounds giving structure and drying grip|Firm tannin backbone contributes ageing potential',
54:'Shiraz very firm tannins|Firm tannins give noticeable structure|Tannins give drying sensation',
55:'Bobal moderate tannins|Moderate tannins mean structure without excessive harshness|Tannins give backbone and contribute ageing potential',
56:'Carmenere firm velvety tannins|Firm velvety tannins mean present but soft smooth texture',
57:'Barbera low tannins|Low tannins mean gentle drying grip|Barbera medium to high acidity',
58:'Arinto no tannins|Arinto crisp fresh character|Arinto very high acidity|Arinto food friendly',
59:'Petit Verdot very firm tannins|Tannins give drying sensation|Petit Verdot full body|Petit Verdot dark fruit character|Petit Verdot pepper character',
60:'Verdicchio no tannins|Verdicchio white wine|Verdicchio high acidity|Verdicchio aroma chalk|Verdicchio aroma white peach|Verdicchio aroma almond|Verdicchio aroma green apple|Verdicchio aroma lemon',
81:'Merlot full body|Merlot low acidity|Merlot moderate softer tannins|Merlot aroma cedar|Merlot aroma bay leaf|Merlot aroma cocoa|Merlot aroma black cherry|Merlot aroma plum',
82:'Pinot Noir medium body|Pinot Noir high acidity|Pinot Noir low tannin|Pinot Noir aroma rose|Pinot Noir aroma forest floor|Pinot Noir aroma wild strawberry|Pinot Noir aroma raspberry|Pinot Noir aroma cherry',
83:'Cabernet Sauvignon full body|Cabernet Sauvignon medium to high acidity|Cabernet Sauvignon very firm tannins',
84:'Shiraz very full body|Shiraz medium acidity|Shiraz very firm tannins',
85:'Bobal medium body|Bobal high acidity|Bobal moderate tannin|Bobal aroma pepper|Bobal aroma herbs|Bobal aroma plum|Bobal aroma blackberry|Bobal aroma red cherry',
86:'Carmenere full body|Carmenere low acidity|Carmenere firm velvety tannins|Carmenere softer tannins than Cabernet Sauvignon',
87:'Barbera medium body|Barbera medium to high acidity|Barbera low tannins|Barbera aroma spice|Barbera aroma licorice|Barbera aroma plum|Barbera aroma blackberry|Barbera aroma cherry|Barbera tart edge',
88:'Arinto medium body|Arinto very high acidity|Arinto no tannin|Arinto fresh bright aromas|Arinto aroma sea air|Arinto aroma chalk|Arinto aroma white peach|Arinto aroma green apple|Arinto aroma lemon',
89:'Petit Verdot full body|Petit Verdot high acidity|Petit Verdot very firm tannins|Petit Verdot aroma leather|Petit Verdot aroma black pepper|Petit Verdot aroma plum|Petit Verdot aroma blackberry|Petit Verdot aroma violet',
90:'Verdicchio medium body|Verdicchio high acidity|Verdicchio no tannins|Verdicchio aroma chalk|Verdicchio aroma white peach|Verdicchio aroma almond|Verdicchio aroma green apple|Verdicchio aroma lemon',
91:'Garnacha very full body|Garnacha low acidity|Garnacha moderate tannins|Garnacha aroma dried herbs|Garnacha aroma white pepper|Garnacha aroma red cherry|Garnacha aroma raspberry|Garnacha aroma strawberry',
92:'Scheurebe medium body|Scheurebe high acidity|Scheurebe no tannins|Scheurebe white wine|Scheurebe aroma herbs|Scheurebe aroma passion fruit|Scheurebe aroma peach|Scheurebe aroma blackcurrant|Scheurebe aroma grapefruit',
93:'Vermentino medium body|Vermentino high acidity|Vermentino refreshing finish|Vermentino aroma sea salt|Vermentino aroma almond|Vermentino aroma green apple|Vermentino aroma white peach|Vermentino aroma citrus',
94:'Mourvedre very full body|Mourvedre high acidity|Mourvedre firm tannins|Mourvedre aroma savoury meat|Mourvedre aroma herbs|Mourvedre aroma leather|Mourvedre aroma plum|Mourvedre aroma blackberry',
95:'Dornfelder full body|Dornfelder moderate acidity|Dornfelder moderate tannins|Dornfelder aroma vanilla|Dornfelder aroma chocolate|Dornfelder aroma plum|Dornfelder aroma blackberry|Dornfelder aroma black cherry',
96:'Merlot low not high acidity|Merlot moderate tannins|Merlot softer tannins than Cabernet Sauvignon',
97:'Pinot Noir high not low acidity|High acidity gives bright lively tartness',
98:'Cabernet Sauvignon medium to high acidity|Cabernet Sauvignon very firm tannins',
99:'Shiraz medium acidity rather than high',
100:'Bobal high not low acidity|Bobal deeply coloured Spanish red'
}
unsupported={
(4,1):'Same grape, not two related grape varieties whose styles depend on choosing one or the other. Connected identity/style contrast counted once.',
(5,0):'Vermentino supplied acidity is high, not very high.',
(21,4):'Kotlin names Cabernet Sauvignon, not Cabernet Sauvignon Blanc.',
(36,4):'Kotlin names Cabernet Sauvignon, not Cabernet Sauvignon Blanc.'}
# Start from baseline fact inventory; apply documented human calibration below.
with (base.parent/'bottle-ask-v3-100-results/required_facts.csv').open() as f:required=list(csv.DictReader(f))
# Human calibration: 056 earns full credit without the optional Cabernet comparison.
required=[r for r in required if not (r['id']=='ASK3-056' and r['required_fact']=='softer than Cabernet Sauvignon')]
missing={(4,'same grape identity'),(5,'Vermentino high'),(5,'Arinto higher (inferable)')}
whole_exceptions={4:(1,'Human score: partial credit; same-grape identity still incorrect.'),5:(0,'Human score: incorrect acidity comparison.'),21:(1,'Human score: requested body correct, unsupported Blanc addition.'),36:(1,'Human score: requested acidity correct, unsupported Blanc addition.')}
human_notes={7:'Human score 2: tannin comparison and explanation accepted; exact-level qualification is not penalised.',56:'Human score 2: firm/velvety tannins suffice; Cabernet comparison is optional.'}

eligible=[r for r in rows if r['actual_route']=='WINE_DISCUSSION']
assert len(eligible)==75 and set(claims)=={int(r['id'].split('-')[1]) for r in eligible}
claim_rows=[];fact_rows=[];review=[]
pattern=r'(?<!\b(?:[Dd]r|[Mm]r|[Mm]rs|[Mm]s|v|e\.g|i\.e))\.(?=\s+[A-Z]|\s*$)'
node=shutil.which('node') or '/Users/sheldondesousa/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node'
js="const fs=require('fs');let d=JSON.parse(fs.readFileSync(0,'utf8'));console.log(JSON.stringify(d.a.map(a=>a.split(new RegExp(d.p,'g')).filter(s=>s.trim()).length)))"
counts=json.loads(subprocess.check_output([node,'-e',js],input=json.dumps(dict(a=[r['actual_answer'] for r in eligible],p=pattern)).encode()))
for r,n in zip(eligible,counts):
 i=int(r['id'].split('-')[1]);made=claims[i].split('|');assert len(made)==len(set(made))
 for j,c in enumerate(made):
  why=unsupported.get((i,j));claim_rows.append(dict(id=r['id'],question=r['question'],actual_answer=r['actual_answer'],claim=c,supported_and_in_scope=why is None,reason=why or 'Direct source fact or faithful explanation accepted under the calibrated rubric.'))
 score,why=whole_exceptions.get(i,(2,human_notes.get(i,'Required facts correctly covered; no substantive unsupported addition identified.')))
 # Keep scope credit for requested comparisons that get values wrong; unsupported names lose scope credit.
 completeness=1 if i==4 else 0 if i==5 else 2
 scope=1 if i in {21,36} else 2
 consistency=0 if i==5 else 1 if i in {4,21,36} else 2
 review.append(dict(id=r['id'],question=r['question'],actual_answer=r['actual_answer'],whole_answer_score=score,reason=why,completeness=completeness,scope_adherence=scope,factual_consistency=consistency,tone=2,verbosity=2 if n<=5 else 0,sentence_spans=n,internal_wording=any(s in r['actual_answer'].lower() for s in ['the context','the notes','notes for','the profile','based on the profile','the information i have','according to the information'])))
for r in required:
 i=int(r['id'].split('-')[1]);covered=(i,r['required_fact']) not in missing
 fact_rows.append(dict(id=r['id'],question=r['question'],required_fact=r['required_fact'],correctly_covered=covered,reason='Correctly supplied or inferable comparison.' if covered else 'Required identity, value or comparative fact missing or incorrect.'))
def write(name,data):
 with (base/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
write('claims.csv',claim_rows);write('required_facts.csv',fact_rows);write('answer_review.csv',review)
tp=sum(r['supported_and_in_scope'] for r in claim_rows);fp=len(claim_rows)-tp
covered=sum(r['correctly_covered'] for r in fact_rows);fn=len(fact_rows)-covered
p=tp/len(claim_rows);rec=covered/len(fact_rows)
dimensions={k:sum(r[k] for r in review) for k in ['completeness','verbosity','scope_adherence','tone','factual_consistency']}
summary=dict(source=str(source),source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),prompt_sha256=rows[0]['prompt_sha256'],assessment='Assistant claim review with human scores applied to all six disputed answers; deterministic aggregation. 007 qualification accepted; 056 comparison optional.',cases=100,gemma_eligible=75,kotlin_direct_excluded=25,kotlin_context_failures_identified=0,full_credit=dict(count=sum(r['whole_answer_score']==2 for r in review),total=75),whole_answer=dict(points=sum(r['whole_answer_score'] for r in review),maximum=150,counts={str(s):sum(r['whole_answer_score']==s for r in review) for s in [0,1,2]}),claim_precision=dict(supported=tp,total=len(claim_rows),false_positives=fp,value=p),claim_recall=dict(covered=covered,required=len(fact_rows),false_negatives=fn,value=rec),claim_f1=2*p*rec/(p+rec),rubric=dict(dimension_points=dimensions,dimension_maximum=150,points=sum(dimensions.values()),maximum=750),verbosity_rule='Frozen run criterion: maximum five sentence spans; all also pass later six-sentence limit. This run does not evaluate the later prompt edits.',max_sentence_spans=max(counts),timing=dict(gemma_mean_ms=statistics.mean(r['elapsed_ms'] for r in eligible),gemma_median_ms=statistics.median(r['elapsed_ms'] for r in eligible),max_ms=max(r['elapsed_ms'] for r in eligible),first_word='not recorded'),kotlin_refusals_exact=sum(r['actual_route']=='KOTLIN_REFUSAL' and r['actual_answer']==r['expected_answer'] for r in rows),internal_wording_ids=[r['id'] for r in review if r['internal_wording']],claim_segmentation='Deduplicated assertions per answer; per aroma and trait level; connected identity/style contrast one relational claim; faithful explanatory language accepted. Manual inventories depend on segmentation. Recall inventory recalibrated to 98 required facts after human acceptance of 056 without its optional comparison; 004 regional names not separately counted historically.')
(base/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary,indent=2))
