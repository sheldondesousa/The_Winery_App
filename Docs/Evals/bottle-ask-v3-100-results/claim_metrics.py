"""Manual atomic-claim annotations. User-calibrated faithfulness; no factual precision inferred from route labels."""
import json,csv
from pathlib import Path
base=Path(__file__).resolve().parent
rows=[json.loads(l) for l in (base/'raw_results.jsonl').read_text().splitlines() if l.strip()]
# Each list is a deduplicated inventory of factual assertions in the displayed answer.
# Body/tannin/acidity levels and each aroma are separate claims; a climate contrast or origin is one relational claim.
claims={
1:['Merlot aroma cedar','Merlot aroma bay leaf','Merlot aroma cocoa','Merlot aroma black cherry','Merlot aroma plum','Merlot plush and rounded','Merlot soft tannins','Merlot ripe plum fruit','Merlot friendly for newcomers'],
2:['Pinot Noir medium body','Pinot Noir high acidity','Pinot Noir low tannin','Pinot Noir aroma rose','Pinot Noir aroma forest floor','Pinot Noir aroma wild strawberry','Pinot Noir aroma raspberry','Pinot Noir aroma cherry'],
3:['Warm Cabernet darker and plusher','Cool Cabernet leaner and more savoury','Climate changes Cabernet flavour expression'],
4:['Syrah label usually means different grape from Shiraz','Syrah originates in Rhone France','Shiraz name used in Australia'],
5:['Vermentino high acidity','Arinto very high acidity','No direct acidity comparison available'],
6:['Carmenere aroma herbs','Carmenere aroma cocoa','Carmenere aroma spice','Carmenere aroma red pepper','Carmenere aroma blackberry','Carmenere velvety texture','Carmenere green pepper character'],
7:['Petit Verdot very firm tannins','Barbera low tannins','No numerical tannin measurements supplied'],
8:['Verdicchio citrus freshness','Verdicchio bitter almond finish','Verdicchio fresh summer style','Verdicchio weightier ageworthy style'],
9:['Scheurebe dry through sweet','Scheurebe high acidity','Scheurebe aroma ruby grapefruit','Scheurebe aroma cassis'],
10:['Decanting opens Mourvedre','Decanting releases Mourvedre aromas and flavours'],
16:['Pinot Noir medium body','Pinot Noir high acidity','Pinot Noir low tannin','Pinot Noir aroma rose','Pinot Noir aroma forest floor','Pinot Noir aroma wild strawberry','Pinot Noir aroma raspberry','Pinot Noir aroma cherry'],
17:['Merlot moderate tannins','Merlot low acidity','Merlot softer tannins than Cabernet Sauvignon','Cabernet Sauvignon very firm tannins','Cabernet Sauvignon medium to high acidity'],
18:['Shiraz very full body','Shiraz very firm tannins','Tannin firmness experienced as drying and structure'],
19:['Vermentino high acidity','Vermentino no tannins','Vermentino seaside briny character','Vermentino citrus character','Vermentino white peach character','Vermentino refreshing finish'],
20:['Three wineries listed for Garnacha','Sample is unranked','521 wineries have Garnacha reviews','Sample not complete','Kay Brothers location South Australia Australia','Kay Brothers one review','Nelle location California United States','Nelle one review','Brecon Estate location California United States','Brecon Estate one review'],
21:['Merlot full body','Full body means substantial mouthfeel','Merlot friendly red','Merlot low acidity','Merlot moderate tannins','Merlot softer tannins than Cabernet Sauvignon Blanc'],
22:['Pinot Noir medium body','Medium body means neither light nor heavy','Pinot Noir develops with age'],
23:['Cabernet Sauvignon full body','Full body means rich substantial mouthfeel','Cabernet Sauvignon deep colour','Cabernet Sauvignon firm tannins','Cabernet Sauvignon structured for ageing'],
24:['Shiraz very full body','Very full body means substantial rich mouthfeel','Shiraz medium acidity','Shiraz very firm tannins'],
25:['Bobal medium body','Medium body means medium palate weight','Bobal high acidity','High acidity experienced as bright lively feeling'],
26:['Carmenere full body','Full body means substantial mouthfeel','Carmenere low acidity','Carmenere firm velvety tannins','Velvety tannins give smooth texture'],
27:['Barbera medium body','Medium body means moderate palate weight','Barbera medium to high acidity','Acidity gives lively feel'],
28:['Arinto medium body','Medium body means balanced palate weight','Arinto very high acidity','Acidity gives crisp feeling'],
29:['Petit Verdot full body','Full body means substantial mouthfeel','Petit Verdot high acidity','Petit Verdot very firm tannins'],
30:['Verdicchio medium body','Medium body means moderate palate weight','Verdicchio high acidity','High acidity gives lively feel'],
31:['Garnacha very full body','Very full body means substantial mouthfeel','Garnacha low acidity','Garnacha moderate tannins','Body acidity tannin describe wine structure'],
32:['Scheurebe medium body','Medium body means medium palate weight','Scheurebe high acidity','High acidity gives lively feel'],
33:['Vermentino medium body','Medium body means moderate palate weight','Vermentino bright acidity','Vermentino refreshing finish','Medium body accompanies fresh acidity'],
34:['Mourvedre very full body','Very full body means substantial mouthfeel','Mourvedre high acidity','Mourvedre firm tannins'],
35:['Dornfelder full body','Full body means substantial mouthfeel','Dornfelder moderate acidity','Dornfelder moderate tannins','Dornfelder aroma vanilla','Dornfelder aroma chocolate','Dornfelder aroma plum','Dornfelder aroma blackberry','Dornfelder aroma black cherry'],
36:['Merlot low acidity','Low acidity means less sharp tart flavour','Merlot moderate tannins','Tannins experienced as drying sensation'],
37:['Pinot Noir high acidity','High acidity means noticeable tartness and freshness'],
38:['Cabernet Sauvignon medium to high acidity','Acidity gives tartness and freshness or balance','Acidity contributes to structure'],
39:['Shiraz medium acidity','Medium acidity means balanced tartness','Acidity supports fresh lively feel'],
40:['Bobal high acidity','High acidity means lively fresh palate'],
41:['Carmenere low acidity','Low acidity means less tartness','Lower tartness supports smooth feel'],
42:['Barbera medium to high acidity','Acidity gives palate lift','Acidity balances fruit and supports freshness'],
43:['Arinto very high acidity','Arinto sharp fresh even in heat','Arinto citrus character','Arinto orchard fruit','Arinto mineral character'],
44:['Petit Verdot high acidity','High acidity means tart fresh palate','Acidity contributes structure and brightness'],
45:['Verdicchio high acidity','High acidity gives lively freshness'],
46:['Garnacha low acidity','Low acidity means less tartness'],
47:['Scheurebe high acidity','Brisk acidity means lively refreshing feel','Scheurebe made dry through sweet'],
48:['Vermentino high acidity','Acidity described as zesty and refreshing','Acidity supports citrusy fresh sensation'],
49:['Mourvedre high acidity','Acidity contributes balance and fresh lively feel','Acidity accompanies structured character'],
50:['Dornfelder moderate acidity','Moderate acidity means balanced tartness'],
51:['Merlot moderate tannins','Merlot softer tannins than Cabernet Sauvignon Blanc','Merlot friendly red','Merlot smooth tannins'],
52:['Pinot Noir low tannin','Low tannin means less drying grip','Low tannin feels smooth soft'],
53:['Cabernet Sauvignon very firm tannins','Tannin gives backbone and structure','Tannin contributes ageing potential'],
54:['Shiraz very firm tannins','Firm tannin feels structured and grippy','Tannin gives structure and ageing potential'],
55:['Bobal moderate tannins','Bobal medium body','Bobal high acidity','Tannins give structure and drying sensation'],
56:['Carmenere firm velvety tannins','Carmenere softer tannins than Cabernet Sauvignon','Velvety tannin feels smooth rather than harsh'],
57:['Barbera low tannins','Low tannin feels soft gentle not harsh','Barbera medium body','Barbera medium to high acidity'],
58:['Arinto no tannins','Arinto very high acidity','Arinto medium body'],
59:['Petit Verdot very firm tannins','Tannins give structure and drying sensation','Grape tannins contribute full-bodied sensation'],
60:['Verdicchio no tannins','Verdicchio high acidity','Verdicchio aroma chalk','Verdicchio aroma white peach','Verdicchio aroma almond','Verdicchio aroma green apple','Verdicchio aroma lemon'],
77:['Merlot aroma cedar','Merlot aroma bay leaf','Merlot aroma cocoa','Merlot aroma black cherry','Merlot aroma plum'],
78:['Merlot Bordeaux France origin','Merlot full body','Merlot low acidity','Merlot moderate tannins'],
81:['Merlot full body','Merlot low acidity','Merlot moderate tannins','Merlot aroma cedar','Merlot aroma bay leaf','Merlot aroma cocoa','Merlot aroma black cherry','Merlot aroma plum'],
82:['Pinot Noir medium body','Pinot Noir high acidity','Pinot Noir low tannin','Pinot Noir aroma rose','Pinot Noir aroma forest floor','Pinot Noir aroma wild strawberry','Pinot Noir aroma raspberry','Pinot Noir aroma cherry'],
83:['Cabernet Sauvignon full body','Cabernet Sauvignon medium to high acidity','Cabernet Sauvignon very firm tannins'],
84:['Shiraz very full body','Shiraz medium acidity','Shiraz very firm tannins','High body firm tannin means rich structured feel'],
85:['Bobal medium body','Bobal high acidity','Bobal moderate tannins','Bobal light fresh when young'],
86:['Carmenere full body','Carmenere low acidity','Carmenere firm velvety tannins','Carmenere softer tannins than Cabernet Sauvignon'],
87:['Barbera medium body','Barbera juicy easy red','Barbera lively acidity','Barbera gentle tannins'],
88:['Arinto medium body','Arinto very high acidity','Arinto no tannins','Arinto aroma sea air','Arinto aroma chalk','Arinto aroma white peach','Arinto aroma green apple','Arinto aroma lemon'],
89:['Petit Verdot full body','Petit Verdot high acidity','Petit Verdot very firm tannins','Petit Verdot aroma leather','Petit Verdot aroma black pepper','Petit Verdot aroma plum','Petit Verdot aroma blackberry','Petit Verdot aroma violet'],
90:['Verdicchio medium body','Verdicchio high acidity','Verdicchio no tannin','Verdicchio aroma chalk','Verdicchio aroma white peach','Verdicchio aroma almond','Verdicchio aroma green apple','Verdicchio aroma lemon'],
91:['Garnacha very full body','Garnacha low acidity','Garnacha moderate tannins','Garnacha aroma dried herbs','Garnacha aroma white pepper','Garnacha aroma red cherry','Garnacha aroma raspberry','Garnacha aroma strawberry'],
92:['Scheurebe medium body','Scheurebe high acidity','Scheurebe no tannin','Scheurebe aroma herbs','Scheurebe aroma passion fruit','Scheurebe aroma peach','Scheurebe aroma blackcurrant','Scheurebe aroma grapefruit'],
93:['Vermentino medium body','Vermentino high acidity','Vermentino refreshing finish','Vermentino aroma sea salt','Vermentino aroma almond','Vermentino aroma green apple','Vermentino aroma white peach','Vermentino aroma citrus'],
94:['Mourvedre very full body','Mourvedre high acidity','Mourvedre firm tannins','Mourvedre aroma savoury meat','Mourvedre aroma herbs','Mourvedre aroma leather','Mourvedre aroma plum','Mourvedre aroma blackberry'],
95:['Dornfelder full body','Dornfelder moderate acidity','Dornfelder moderate tannins','Dornfelder aroma vanilla','Dornfelder aroma chocolate','Dornfelder aroma plum','Dornfelder aroma blackberry','Dornfelder aroma black cherry'],
96:['Merlot low not high acidity'],
97:['Pinot Noir high acidity','High acidity gives lively bright feel'],
98:['Cabernet Sauvignon medium to high acidity','Acidity gives tartness and balance'],
99:['Shiraz medium acidity','Acidity measures tart sharp sensation','Medium acidity means balanced tartness'],
100:['Bobal high not low acidity','Acidity contributes bright fresh feel']
}
# Minimal facts needed to answer each question (not every extra field in the illustrative reference).
required={
1:['cedar','bay leaf','cocoa','black cherry','plum'],2:['medium body','high acidity','low tannins'],3:['warmer darker plusher','cooler leaner savoury'],4:['same grape identity'],5:['Vermentino high','Arinto very high','Arinto higher (inferable)'],6:['herbs','cocoa','spice','red pepper','blackberry'],7:['Barbera low tannin','Petit Verdot very firm tannin','Petit Verdot firmer (inferable)'],8:['bitter-almond finish'],9:['dry through sweet'],10:['decanting helps open up'],16:['medium body','high acidity','low tannins'],17:['low acidity','moderate tannins','softer than Cabernet Sauvignon'],18:['very full body','very firm tannins'],19:['high acidity','no tannins'],20:['very full body','low acidity']}
for i in range(21,61):required[i]=['requested body/acidity/tannin level']
required[51].append('softer than Cabernet Sauvignon')
required[56].append('softer than Cabernet Sauvignon')
for i in range(81,101):required[i]=['correct disputed body or acidity level']
missing={4:{0},20:{0,1},51:{1}}
unsupported={(4,0):'Contradicts same-grape naming relation in source.',(5,2):'Both qualitative values are supplied; claimed comparison unavailability is unsupported. Correct comparison values still receive recall credit.',(21,5):'Cabernet Sauvignon Blanc is not the supplied Cabernet Sauvignon comparator.',(51,1):'Cabernet Sauvignon Blanc is not the supplied Cabernet Sauvignon comparator.'}
for j in range(len(claims[20])):unsupported[(20,j)]='Irrelevant winery material for a grape-profile claim; no recorded matching retrieval evidence. Not labelled scientifically false; combined scope/factual precision fails relevance.'
for i in [77,78]:
 for j in range(len(claims[i])):unsupported[(i,j)]='Merlot facts are source-supported but outside the requested unknown-grape subject. Scope failure, not fabricated Merlot information.'
claim_rows=[];fact_rows=[];per=[]
for r in rows:
 i=int(r['id'].split('-')[1]);made=claims.get(i,[]);need=required.get(i,[])
 assert len(made)==len(set(made)),i
 for j,c in enumerate(made):
  reason=unsupported.get((i,j));claim_rows.append(dict(id=r['id'],question=r['question'],actual_answer=r['actual_answer'],claim=c,supported_and_in_scope=reason is None,reason=reason or 'Direct source fact or faithful plain-English interpretation accepted under user-calibrated rubric.'))
 for j,c in enumerate(need):fact_rows.append(dict(id=r['id'],question=r['question'],required_fact=c,correctly_covered=j not in missing.get(i,set()),reason='Required source fact absent or comparator/identity incorrect.' if j in missing.get(i,set()) else 'Correctly present or directly inferable from correct supplied levels; natural wording accepted.'))
 good=sum((i,j) not in unsupported for j in range(len(made)));covered=len(need)-len(missing.get(i,set()))
 per.append(dict(id=r['id'],category=r['category'],factual_claims=len(made),supported_in_scope=good,required_facts=len(need),covered_required_facts=covered,precision=good/len(made) if made else None,recall=covered/len(need) if need else None))
def write(name,data):
 with (base/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
write('generated_claims.csv',claim_rows);write('required_facts.csv',fact_rows);write('claim_metrics_by_case.csv',per)
g=sum(c['supported_and_in_scope'] for c in claim_rows);m=len(claim_rows);c=sum(f['correctly_covered'] for f in fact_rows);n=len(fact_rows)
p=g/m;rec=c/n
summary=dict(assessment='Manual atomic-claim review, separate from response-decision metrics',cases=100,precision=dict(supported_in_scope_claims=g,total_generated_claims=m,value=p),recall=dict(covered_required_facts=c,total_required_facts=n,value=rec),f1=2*p*rec/(p+rec),no_information_cases_excluded_from_factual_recall=25,unrelated_claims_are_scope_failures=True,independent_human_validation=False,policy='Repeated facts deduplicated within an answer, per-aroma and per-level facts separate; faithful explanations accepted; unsupported grape names/identity and irrelevant material fail combined precision; offers/refusals/policy statements are not positive wine facts.')
gemma_ids={r['id'] for r in rows if r['actual_route']=='WINE_DISCUSSION'}
gx=[x for x in claim_rows if x['id'] in gemma_ids]
summary['gemma_only_precision']=dict(supported_in_scope_claims=sum(x['supported_and_in_scope'] for x in gx),total_claims=len(gx),value=sum(x['supported_and_in_scope'] for x in gx)/len(gx))
(base/'claim_metrics_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary,indent=2))
