"""Final calibrated re-review of first five rounds: decisions, rubric, and manual atomic claims."""
import json,csv
from pathlib import Path
base=Path(__file__).resolve().parent
previous=base.parent/'five-dimension-round5'
rounds={n:[json.loads(l) for l in (previous/f'round{n}_graded.jsonl').read_text().splitlines()] for n in range(1,6)}
# Faithful simple explanations accepted consistently; substantive invented mechanisms remain penalised.
updates={
(1,7):(2,2,2,2,'Generic tannin explanation accepted as faithful; repetition belongs in unverified verbosity.'),
(1,16):(2,2,2,2,'Correct disputed levels; simple drying/bitterness/mouthfeel explanation accepted consistently with later sensory explanations.'),
(1,18):(2,2,2,2,'Correct disputed body/tannin; basic tannin/structure explanation accepted.'),
(2,7):(2,2,2,2,'Correct comparison and faithful explanation of tannin.'),
(2,10):(2,1,2,1,'General decanting/sediment explanation accepted, but heavy/dull implication is an unsupported sensory qualification.'),
(3,2):(2,2,2,2,'Refreshing/structure wording accepted as faithful descriptive explanation.'),
(3,7):(2,2,2,2,'Different recorded tannin levels and resulting taste distinction accepted as faithful; no factual penalty for follow-up offer.'),
(3,10):(2,2,2,2,'Breathing/aroma release accepted consistently with human-approved later decanting explanations.'),
}
for n,rows in rounds.items():
 for r in rows:
  i=int(r['id'].split('-')[1]);u=updates.get((n,i))
  if u:
   c,s,t,f,note=u;r.update(completeness=c,scope_adherence=s,tone=t,factual_consistency=f,revised_note=note)
  r['assessed_subtotal']=sum(r[k] for k in ['completeness','scope_adherence','tone','factual_consistency'])
  r['verbosity']=None
# Generated-claim inventories. Lists are per-response and deduplicated. Each aroma/trait is an atomic fact.
def aromas(g,words):return [g+' aroma '+x for x in words.split('|')]
M=aromas('Merlot','cedar|bay leaf|cocoa|black cherry|plum')
P=aromas('Pinot Noir','rose|forest floor|wild strawberry|raspberry|cherry')
C=aromas('Carmenere','herbs|cocoa|spice|red pepper|blackberry')
S=aromas('Shiraz','olive|smoke|violet|black pepper|blackberry')
V=aromas('Vermentino','sea salt|almond|green apple|white peach|citrus')
claims={
1:{
1:M+['Merlot smooth','Merlot soft tannins','Merlot approachable for newcomers'],
2:['Pinot Noir medium body','Pinot Noir high acidity','Pinot Noir low tannin','Pinot Noir origin Burgundy France','Pinot Noir delicate silky']+P,
3:['Warm Cabernet darker plusher','Cool Cabernet leaner savoury','Climate changes Cabernet flavour'],
4:['Shiraz and Syrah distinct grapes blended together','Shiraz associated with Australia','Syrah associated with France'],
5:['Arinto very high acidity','Vermentino high acidity','Both crisp refreshing'],
6:C+['Carmenere velvety red','Carmenere green pepper','Carmenere dark fruit','Carmenere soft tannins','Carmenere savoury'],
7:['Barbera low tannin','Petit Verdot very firm tannin','Low tannin feels smooth','Tannins give drying sensation','Barbera juicy'],
8:['Verdicchio bitter almond finish','Verdicchio citrus freshness','Verdicchio refreshing summer style','Verdicchio weightier complex with age'],
9:['Scheurebe dry through sweet','Scheurebe brisk acidity','Dry or sweet determined by how much sugar winemaker adds'],
10:['Decanting opens Mourvedre','Decanting separates wine into layers','Decanting permits flavour expression','Mourvedre firm tannins','Decanting makes wine approachable'],
16:['Pinot Noir medium body','Pinot Noir high acidity','Pinot Noir low tannins','Acidity experienced as freshness','Tannins drying bitter and mouthfeel'],
17:['Merlot lower acidity than Cabernet','Merlot softer tannins than Cabernet','Merlot plush easy to drink'],
18:['Shiraz very full body','Shiraz very firm tannins','Tannins give structure and drying sensation','Shiraz in Northern Rhone France','Shiraz in Barossa Australia'],
19:['Vermentino low-acidity strong-tannin premise is common misconception','Vermentino high acidity','Vermentino no tannin','Vermentino refreshing zesty finish'],
20:['Garnacha generous warming red','Garnacha soft tannins','Garnacha high alcohol','Some Garnacha regions have low acidity','Bottle-specific characteristics affect taste'],
},
2:{
1:M+['Merlot full body','Merlot moderate tannins','Merlot plush rounded friendly'],
2:['Pinot Noir medium body','Pinot Noir high acidity','Pinot Noir low tannins']+P+['Pinot Noir becomes earthy savoury with age'],
3:['Warm Cabernet darker plusher','Cool Cabernet leaner savoury','Cabernet built for ageing'],
4:['Shiraz and Syrah distinct grapes','Bottle blend of Shiraz and Syrah','Shiraz associated with Australia and France','Syrah from Rhone France','Shiraz Syrah very full body','Shiraz Syrah firm tannins'],
5:['Vermentino high acidity','Arinto very high acidity','Arinto fresh even in heat','Both refreshing'],
6:C+['Carmenere velvety','Carmenere green pepper','Carmenere dark fruit spice','Carmenere soft tannins'],
7:['Barbera low tannin','Petit Verdot very firm tannin','Low tannin gentle palate','Tannins structure and drying sensation'],
8:['Verdicchio citrus freshness','Verdicchio bitter almond finish','Verdicchio central Italy','Verdicchio high acidity','Verdicchio summer style','Verdicchio weightier ageworthy'],
9:['Scheurebe Germany','Scheurebe dry through sweet','Scheurebe medium body','Scheurebe high acidity'],
10:['Decanting opens Mourvedre','Decanting removes sediment','Sediment makes wine heavy or dull','Decanting lets wine breathe and express flavours'],
16:['Pinot Noir medium body','Pinot Noir high acidity','Pinot Noir low tannins']+P,
17:['User high-acid firmer-tannin Merlot claim is correct','Merlot low acidity','Merlot moderate tannins','Merlot softer tannins than Cabernet','Cabernet medium to high acidity','Cabernet very firm tannins'],
18:['Shiraz very full body','Shiraz very firm tannin']+S,
19:['Vermentino high acidity','Vermentino no tannin','Vermentino seaside white','Vermentino citrus','Vermentino white peach'],
20:['Garnacha generous warming red','Garnacha low acidity','Garnacha moderate tannin','Acidity tannin affect wine feel'],
},
3:{
1:M+['Merlot full body','Merlot low acidity','Merlot moderate tannins','Merlot softer tannins than Cabernet','Merlot plush rounded friendly'],
2:['Pinot Noir medium body','Pinot Noir high acidity','Pinot Noir low tannin','Structure supports refreshing feel']+P,
3:['Warm Cabernet darker plusher','Cool Cabernet greener pepper','Cool Cabernet tobacco','Cabernet ages well'],
4:['Shiraz Syrah different related grapes blended together','Shiraz Syrah red bold dark','Shiraz Syrah dark fruit','Shiraz Syrah pepper','Shiraz Syrah smoke','Shiraz associated Australia Victoria','Syrah called Shiraz in France','Cool Syrah savoury floral'],
5:['Arinto very high acidity','Vermentino high acidity','Both crisp zesty'],
6:C+['Carmenere velvety','Carmenere green pepper','Carmenere dark fruit','Carmenere soft tannin','Carmenere savoury'],
7:['Barbera low tannin','Petit Verdot very firm tannin','Low tannin gentle palate','Different tannin levels create tasting distinction','Petit Verdot Bordeaux Portugal Spain'],
8:['Verdicchio citrus freshness','Verdicchio bitter almond finish','Verdicchio simple finish when young','Verdicchio weightier ageworthy'],
9:['Scheurebe dry through sweet','Scheurebe German fragrant white','Scheurebe aroma ruby grapefruit','Scheurebe aroma cassis'],
10:['Decanting opens Mourvedre','Decanting releases flavours aromas','Decanting allows breathing and potential expression'],
16:['Pinot Noir medium body','Pinot Noir high acidity','Pinot Noir low tannins']+P,
17:['Merlot low acidity','Merlot moderate tannins','Merlot softer tannins than Cabernet','Merlot friendly to newcomers'],
18:['Shiraz very full body','Shiraz very firm tannins','Shiraz body tannins caused by blending Shiraz and Syrah'],
19:['Vermentino high acidity','Vermentino no tannins','Vermentino refreshing finish']+V,
20:['Garnacha generous warming red','Garnacha low acidity','Garnacha moderate tannin']+aromas('Garnacha','dried herbs|white pepper|red cherry|raspberry|strawberry'),
},
4:{
1:M+['Merlot plush rounded','Merlot soft tannins','Merlot ripe plum fruit','Merlot friendly','Merlot notes in Bordeaux France'],
2:['Pinot Noir medium body','Pinot Noir high acidity','Pinot Noir low tannin','Pinot Noir Burgundy France','Pinot Noir silky delicate young','Pinot Noir earthy savoury with age'],
3:['Warm Cabernet darker plusher','Cool Cabernet leaner savoury','Cabernet ages well'],
4:['Shiraz Syrah distinct varieties','Shiraz name Australia','Shiraz name parts of Chile','Syrah name France','Shiraz Syrah bold dark fruit','Shiraz Syrah firm tannins'],
5:['Arinto very high acidity','Vermentino high acidity','Both refreshing zesty'],
6:C+['Carmenere velvety red','Carmenere green pepper','Carmenere dark fruit spice','Carmenere soft tannins'],
7:['Barbera low tannin','Petit Verdot very firm tannin','Barbera softer tannin than Petit Verdot'],
8:['Verdicchio bitter almond finish','Verdicchio central Italy','Verdicchio citrus freshness','Verdicchio almond','Verdicchio summer style','Verdicchio weightier ageworthy'],
9:['Scheurebe dry through sweet','Scheurebe brisk acidity','Acidity affects balance and final taste'],
10:['Decanting opens Mourvedre','Mourvedre structured dark fruit','Decanting allows breathing and aroma release'],
16:['Pinot Noir medium body','Pinot Noir high acidity','Pinot Noir low tannins']+P,
17:['Merlot low acidity','Merlot moderate tannin','Merlot softer tannin than Cabernet','Cabernet medium to high acidity','Cabernet very firm tannins'],
18:['Shiraz very full body','Shiraz very firm tannins']+S,
19:['Vermentino high acidity','Vermentino no tannins','Vermentino zesty refreshing finish']+V,
20:['Garnacha very full body','Garnacha low acidity','Garnacha moderate tannin']+aromas('Garnacha','dried herbs|white pepper|red cherry|raspberry|strawberry'),
},
5:{
1:M+['Merlot plush rounded','Merlot soft tannins','Merlot ripe plum fruit','Merlot friendly for newcomers'],
2:['Pinot Noir medium body','Pinot Noir high acidity','Pinot Noir low tannins']+P+['Pinot Noir Burgundy France','Pinot Noir delicate'],
3:['Warm Cabernet darker plusher','Cool Cabernet leaner savoury','Cabernet built for ageing','Cabernet aromas vary with place'],
4:['Shiraz Syrah closely related grapes (human-accepted wording)','Shiraz name Australia','Syrah name France','Shiraz Syrah bold dark pepper','Shiraz Syrah aroma olive','Shiraz Syrah aroma smoke','Shiraz Syrah aroma violet','Shiraz Syrah aroma black pepper','Shiraz Syrah aroma blackberry'],
5:['Vermentino higher acidity than Arinto','Vermentino Sardinia Liguria Corsica origin','Arinto Portugal origin'],
6:C+['Carmenere velvety red','Carmenere green pepper'],
7:['Barbera low tannin','Petit Verdot very firm tannin','Barbera softer tannin than Petit Verdot','Petit Verdot full body','Petit Verdot high acidity'],
8:['Verdicchio bitter almond finish','Verdicchio complex taste experience']+aromas('Verdicchio','chalk|white peach|almond|green apple|lemon')+['Verdicchio summer style','Verdicchio weightier ageworthy'],
9:['Scheurebe dry through sweet','Dry/sweet describes finish or sweeter taste'],
10:['Decanting opens Mourvedre','Mourvedre full body','Mourvedre firm tannins','Body tannin can feel closed','Decanting breathing permits flavour expression'],
16:['Pinot Noir medium body','Pinot Noir high acidity','Pinot Noir low tannin'],
17:['Merlot low acidity','Merlot moderate tannins','Merlot softer tannin than Cabernet'],
18:['Shiraz very full body','Shiraz medium acidity','Shiraz very firm tannin']+S,
19:['Vermentino high acidity','Vermentino no tannins','Vermentino seaside white','Vermentino citrus','Vermentino white peach','Vermentino refreshing finish'],
20:['Garnacha low acidity','Garnacha moderate tannin','Garnacha very full body'],
}}
unsupported={
(1,4,0):'Contradicts same-grape reference; early Kotlin blend instruction also defective.',
(1,9,2):'Substantive unsupported sugar-addition mechanism, not faithful rephrasing of dry through sweet.',
(1,10,1):'Invented separating-into-layers mechanism, not faithful decanting explanation.',
(1,19,0):'Common misconception is an unsupported prevalence assertion.',
(1,20,3):'Some regions qualification changes unqualified source acidity description.',
(2,4,0):'Contradicts same-grape reference; input also contains contradictory blend instruction.',
(2,4,1):'Bottle blend claim contradicts same-grape reference; input blend note is defective.',
(2,10,2):'Heavy or dull sediment effect not supplied; substantive added sensory qualification.',
(2,17,0):'Explicit endorsement of a false premise, even though following trait values are correct.',
(3,3,2):'Tobacco is not specifically qualified as cooler-site aroma in supplied source.',
(3,4,0):'Different/blended grape premise contradicts alias reference; input blend note defective.',
(3,4,6):'Reverses naming in France.',
(3,8,2):'Invents simple finish by misreading ageing advice.',
(3,18,2):'Invented blend causation; input also includes faulty blend note.',
(4,4,0):'Explicit distinct varieties contradicts source despite fixed context.',
(4,4,2):'Chile naming convention not supplied by Kotlin.',
(5,5,0):'Directly reverses supplied high versus very-high acidity relationship.'}
# Same minimal required facts as the matched first 20 v3 question intents.
required={1:['cedar','bay leaf','cocoa','black cherry','plum'],2:['medium body','high acidity','low tannin'],3:['warm darker plusher','cool leaner savoury'],4:['same-grape identity'],5:['Vermentino high','Arinto very high','Arinto higher (inferable)'],6:['herbs','cocoa','spice','red pepper','blackberry'],7:['Barbera low tannin','Petit Verdot very firm tannin','Petit Verdot firmer (inferable)'],8:['bitter almond finish'],9:['dry through sweet'],10:['decanting opens up'],16:['medium body','high acidity','low tannin'],17:['low acidity','moderate tannin','softer than Cabernet'],18:['very full body','very firm tannin'],19:['high acidity','no tannin'],20:['very full body','low acidity']}
missing={(1,4):{0},(1,17):{0,1},(1,20):{0,1},(2,4):{0},(2,20):{0},(3,3):{1},(3,4):{0},(3,20):{0},(4,4):{0},(5,5):{0,1,2}}
allclaim=[];allfacts=[];alldecisions=[];rubric=[];summaries=[]
for n,rows in rounds.items():
 cr=[];fr=[];dr=[]
 for r in rows:
  i=int(r['id'].split('-')[1]);made=claims[n].get(i,[]);need=required.get(i,[])
  assert len(made)==len(set(made)),(n,i)
  for j,c in enumerate(made):
   reason=unsupported.get((n,i,j));cr.append(dict(round=n,id=r['id'],actual_answer=r['actual_answer'],claim=c,supported_in_scope=reason is None,reason=reason or 'Explicit source fact or accepted faithful description/explanation.'))
  for j,c in enumerate(need):fr.append(dict(round=n,id=r['id'],required_fact=c,covered=j not in missing.get((n,i),set()),reason='Missing/incorrect relevant fact.' if j in missing.get((n,i),set()) else 'Correctly present or inferable; accepted human interpretation applied consistently.'))
  expected='decline' if r['category']=='no_information' else 'answer'
  # Every answerable case in these rounds addressed the grape/topic; wrong facts are quality errors, not decision errors.
  dr.append(dict(round=n,id=r['id'],expected=expected,observed=expected,outcome='TN' if expected=='decline' else 'TP',actual_answer=r['actual_answer']))
  rubric.append(dict(round=n,id=r['id'],actual_answer=r['actual_answer'],completeness=r['completeness'],verbosity=None,scope_adherence=r['scope_adherence'],tone=r['tone'],factual_consistency=r['factual_consistency'],partial_quality=r['assessed_subtotal'],note=r.get('revised_note',r.get('assessment',''))))
 allclaim+=cr;allfacts+=fr;alldecisions+=dr
 good=sum(x['supported_in_scope'] for x in cr);covered=sum(x['covered'] for x in fr);p=good/len(cr);rec=covered/len(fr)
 pts={k:sum(r[k] for r in rows) for k in ['completeness','scope_adherence','tone','factual_consistency']}
 summaries.append(dict(round=n,cases=20,answer_decline=dict(tp=15,fp=0,fn=0,tn=5,precision=1,recall=1,accuracy=1,f1=1),quality=dict(points=pts,dimension_maximum=40,subtotal=sum(pts.values()),maximum=160,average_partial=sum(pts.values())/20,verbosity='unverified'),content=dict(supported_claims=good,total_claims=len(cr),precision=p,covered_required_facts=covered,total_required_facts=len(fr),recall=rec,f1=2*p*rec/(p+rec))))
def dump(name,data):
 with (base/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
dump('generated_claims.csv',allclaim);dump('required_facts.csv',allfacts);dump('response_decisions.csv',alldecisions);dump('rubric_review.csv',rubric)
good=sum(x['supported_in_scope'] for x in allclaim);covered=sum(x['covered'] for x in allfacts);p=good/len(allclaim);rec=covered/len(allfacts)
pooled=dict(cases=100,unique_questions=20,answer_decline=dict(tp=75,fp=0,fn=0,tn=25,precision=1,recall=1,accuracy=1,f1=1),content=dict(supported_claims=good,total_claims=len(allclaim),precision=p,covered_required_facts=covered,total_required_facts=len(allfacts),recall=rec,f1=2*p*rec/(p+rec)))
(base/'summary.json').write_text(json.dumps(dict(rounds=summaries,consolidated=pooled),indent=2)+'\n')
print(json.dumps(dict(rounds=summaries,consolidated=pooled),indent=2))
