"""Explicit assistant annotations, followed by deterministic aggregation.
The human has not reviewed these v4 grades. Identical answer AND context reuse a judgment.
Claim scope follows supplied facts plus the frozen prompt's explicit food-pairing exclusion.
"""
from pathlib import Path
import json,csv,statistics,subprocess,shutil,hashlib,collections,re
base=Path(__file__).resolve().parent
folder=base/'results/bottle-ask-v4-batch-1792351768224'
rows=[json.loads(l) for l in (folder/'combined.jsonl').read_text().splitlines()]
# Deduplicated factual assertions, per aroma and trait, coherent summary/origin relations grouped.
claims={
1:'Barbera juicy easy red|Barbera lively acidity|Barbera gentle tannins|Barbera cherry fruit|Barbera plum fruit|Barbera tart edge suits food|Barbera everyday Italian red|Barbera origin Piemonte Italy',
2:'Rkatsiteli ancient Georgian grape|Rkatsiteli crisp citrusy mineral character|Rkatsiteli quince|Rkatsiteli white peach|Rkatsiteli green apple|Rkatsiteli citrus|Rkatsiteli dry styles|Rkatsiteli sweet styles|Rkatsiteli sparkling styles|Rkatsiteli medium body|Rkatsiteli very high acidity|Rkatsiteli no tannins',
3:'Mourvedre dark structured wild red|Mourvedre dark fruit|Mourvedre leather|Mourvedre meaty notes|Mourvedre firm tannins|Mourvedre needs sun to ripen|Mourvedre blended with Grenache and Syrah|Mourvedre very full body|Mourvedre high acidity',
4:'Macabeo versatile white|Macabeo origin Catalonia or Aragon Spain|Macabeo fresh fruity or nutty layered depending on producer|Macabeo medium body|Macabeo moderate acidity|Macabeo no tannins|Macabeo flowers|Macabeo almond|Macabeo white peach|Macabeo green apple|Macabeo citrus|Macabeo friendly food friendly',
5:'Parellada white from Catalonia Spain|Parellada traditional Cava trio|Parellada light body|Parellada high acidity|Parellada no tannins|Parellada aniseed|Parellada white flowers|Parellada citrus|Parellada pear|Parellada green apple|Parellada best drunk young',
6:'Negroamaro dark red origin Puglia Italy|Negroamaro full body|Negroamaro low acidity|Negroamaro firm tannins|Negroamaro pepper|Negroamaro herbs|Negroamaro licorice|Negroamaro plum|Negroamaro black cherry|Negroamaro round velvety finish|Negroamaro best first four to ten years',
7:'Vermentino sunny seaside white with briny edge|Vermentino citrus|Vermentino white peach|Vermentino zesty acidity|Vermentino refreshing finish|Vermentino medium body|Vermentino no tannins|Vermentino sea salt|Vermentino almond|Vermentino green apple|Vermentino best first two to five years',
8:'Carmenere velvety red|Carmenere green pepper|Carmenere dark fruit|Carmenere spice|Carmenere soft tannins|Carmenere herbs|Carmenere cocoa|Carmenere red pepper|Carmenere blackberry|Carmenere smooth savoury character|Carmenere once thought lost now thrives in Chile',
9:'Nero d Avola Sicily signature red|Nero d Avola sun ripened full flavour|Nero d Avola dark cherry|Nero d Avola plum|Nero d Avola herbs|Nero d Avola warm spice|Nero d Avola full body|Nero d Avola moderate acidity|Nero d Avola firm tannins|Nero d Avola easygoing through rich oaked styles',
10:'Verdejo origin Rueda Spain|Verdejo medium body|Verdejo high acidity|Verdejo no tannins|Verdejo wet stone|Verdejo fennel|Verdejo white peach|Verdejo grapefruit|Verdejo lime|Verdejo fresh savoury drinkable|Verdejo signature white of Rueda',
11:'Roussanne rich fragrant white origin Rhone France|Roussanne full body|Roussanne low acidity|Roussanne no tannins|Roussanne almond|Roussanne honey|Roussanne honeysuckle|Roussanne white peach|Roussanne pear|Roussanne teamed with Marsanne and Viognier|Top Roussanne can last over ten years',
12:'Fruhburgunder German Pinot Noir relative|Fruhburgunder ripens earlier than Pinot Noir|Fruhburgunder medium body|Fruhburgunder high acidity|Fruhburgunder moderate tannins|Fruhburgunder herbs|Fruhburgunder rose|Fruhburgunder raspberry|Fruhburgunder strawberry|Fruhburgunder red cherry|Fruhburgunder Ahr Wurttemberg Pfalz Franconia Germany',
13:'Pinot Blanc white grape|Pinot Blanc medium body|Pinot Blanc moderate acidity|Pinot Blanc no tannins|Pinot Blanc chalk|Pinot Blanc almond|Pinot Blanc white peach|Pinot Blanc pear|Pinot Blanc green apple|Pinot Blanc fresh gentle refined fruit|Pinot Blanc steel tank zippy versus oaked creamy|Pinot Blanc calm adaptable',
14:'Arinto Portuguese white|Arinto stays sharp fresh in heat|Arinto crisp long lived|Arinto citrus|Arinto orchard fruit|Arinto wet stone mineral character|Arinto sea air|Arinto chalk|Arinto white peach|Arinto green apple|Arinto lemon|Arinto medium body|Arinto very high acidity|Arinto no tannin|Arinto food friendly|Arinto Portugal Bucelas Lisboa regions',
16:'Malbec medium acidity|Negroamaro low acidity|Malbec higher acidity than Negroamaro|Higher acidity gives comparatively brighter refreshing feel',
17:'Cortese high acidity|Semillon low acidity|Cortese crisp white|Semillon rich waxy white',
18:'Corvina high acidity|High acidity gives lively tartness|Semillon low acidity|Semillon rich waxy white|Low acidity causes Semillon rich waxy character|Different acidity changes feel of the two grapes',
19:'Tempranillo low acidity|Verdicchio high acidity|Verdicchio sharper acidity than Tempranillo',
20:'Chenin Blanc high acidity|High acidity gives bright refreshing feel|Merlot low acidity|Low acidity gives softer palate|Chenin Blanc higher acidity than Merlot',
21:'Bobal high acidity|Viognier low acidity|Bobal comparatively sharper refreshing palate',
22:'Chardonnay high acidity|Macabeo moderate acidity',
23:'Semillon low acidity|Low acidity means little tartness|Malbec medium acidity|Acidity difference changes palate feel',
24:'Gewurztraminer low acidity|Agiorgitiko high acidity|Agiorgitiko sharper acidity than Gewurztraminer',
25:'Mencia high acidity|Pinotage moderate acidity|Mencia comparatively brighter tarter palate|Acidity contributes fresh lively feel',
26:'Sauvignon Blanc light body|Light body means light palate weight|Sauvignon Blanc high acidity|High acidity contributes fresh character|Sauvignon Blanc no tannins|Tannins are compounds giving drying sensation',
27:'Nebbiolo high acidity|High acidity gives sharp fresh tartness|Nebbiolo acidity contributes structure and patience with ageing',
28:'Airen no tannin|Airen light body',
29:'Silvaner chalk|Silvaner herbs|Silvaner citrus|Silvaner pear|Silvaner green apple|Silvaner medium body|Silvaner moderate acidity|Silvaner dry|Silvaner pairs with regional dishes|Silvaner pairs with freshwater fish',
30:'Pinot Noir best within five to ten years|Top Pinot Noir lasts longer|Pinot Noir matures from bright red fruit to earthy savoury',
31:'Agiorgitiko origin Nemea Peloponnese Greece|Nemea about eighty percent of production',
32:'Cabernet Sauvignon heavyweight red deep colour firm tannins|Cabernet Sauvignon structure built for ageing|Cabernet Sauvignon full body|Cabernet Sauvignon medium to high acidity|Cabernet Sauvignon green pepper|Cabernet Sauvignon tobacco|Cabernet Sauvignon graphite|Cabernet Sauvignon cedar|Cabernet Sauvignon blackcurrant|Aromas depend on place grown|Good Cabernet Sauvignon improves with time',
33:'Malvasia medium body|Medium body means medium palate weight|Malvasia low acidity|Malvasia no tannins',
34:'Cabernet Franc medium acidity|Medium acidity gives balanced lively tartness|Cabernet Franc moderate tannins|Tannins give mouth drying',
35:'Assyrtiko no tannin|No tannin gives smooth palate|Assyrtiko full body|Assyrtiko very high acidity|High acidity gives crisp texture|Assyrtiko flint|Assyrtiko green apple|Assyrtiko sea salt|Assyrtiko wet stone|Assyrtiko lemon',
36:'Trebbiano Toscano white flowers|Trebbiano Toscano almond|Trebbiano Toscano chalk|Trebbiano Toscano green apple|Trebbiano Toscano lemon|Trebbiano Toscano light crisp simple character',
37:'Albarino best first couple years|Albarino very high acidity|Very high acidity is the reason Albarino should be drunk young|Albarino no tannins',
38:'Viognier origin Rhone Valley France',
39:'Scheurebe German white|Scheurebe medium body|Scheurebe high acidity|Scheurebe no tannin|Scheurebe herbs|Scheurebe passion fruit|Scheurebe peach|Scheurebe blackcurrant|Scheurebe grapefruit|Scheurebe best first two to five years',
40:'Verdicchio medium body|Medium body means medium palate weight|Verdicchio high acidity|Verdicchio no tannins|Verdicchio chalk|Verdicchio white peach|Verdicchio almond|Verdicchio green apple|Verdicchio lemon',
41:'Aligote very high acidity|Very high acidity means sharp fresh lively palate',
42:'Shiraz Syrah very firm tannins|Firm tannin gives noticeable palate grip|Shiraz Syrah full substantial texture and structure',
43:'Grasevina chalk|Grasevina elderflower|Grasevina white peach|Grasevina citrus|Grasevina green apple|Grasevina fresh mineral character',
44:'Blaufrankisch peppery vibrant Central European red|Blaufrankisch dark cherry|Blaufrankisch blackberry|Blaufrankisch violet|Blaufrankisch lively acidity|Blaufrankisch firm grippy tannins|Good Blaufrankisch eight to fifteen years',
45:'Schwarzriesling origin Champagne France|Schwarzriesling soft red fruit|Schwarzriesling gentle tannins|Schwarzriesling juicy acidity|Schwarzriesling fresh bread|Schwarzriesling rose|Schwarzriesling red cherry|Schwarzriesling strawberry|Schwarzriesling red apple|Schwarzriesling charming easy drinking',
46:'Petit Verdot deeply coloured Bordeaux grape|Petit Verdot late ripening and needs warmth|Petit Verdot full body|Petit Verdot high acidity|Petit Verdot very firm tannins|Petit Verdot leather|Petit Verdot black pepper|Petit Verdot plum|Petit Verdot blackberry|Petit Verdot violet|Petit Verdot improves over eight to fifteen years',
47:'Verdelho medium body|Medium body means balanced palate weight|Verdelho zesty white|Verdelho lime|Verdelho grapefruit zest|Verdelho melon|Verdelho fresh herbs',
48:'Portugieser moderate acidity|Moderate acidity means balancing tartness|Portugieser light juicy red|Portugieser low tannin|Portugieser low alcohol|Portugieser suited easy summer drinking',
50:'Pinotage pepper|Pinotage coffee|Pinotage smoke|Pinotage strawberry|Pinotage red plum|Pinotage full body|Pinotage moderate acidity|Pinotage moderate tannins',
51:'Sangiovese medium not light body|Sangiovese medium acidity|Sangiovese firm tannins|Sangiovese tannin structure suits meals|Sangiovese leather|Sangiovese violet|Sangiovese tomato leaf|Sangiovese dried herbs|Sangiovese sour cherry',
52:'Dornfelder moderate not low acidity|Dornfelder German red bred for deep colour soft drinking|Dornfelder vanilla|Dornfelder chocolate|Dornfelder plum|Dornfelder blackberry|Dornfelder black cherry',
53:'Pinot Gris no tannins|No tannins means smooth texture|Pinot Gris spice|Pinot Gris almond|Pinot Gris honey|Pinot Gris ripe peach|Pinot Gris pear|Alsace style Pinot Gris fuller richer',
54:'Zinfandel body ranges light to very full by style|Zinfandel medium acidity|Zinfandel firm tannins|Zinfandel anise|Zinfandel fig|Zinfandel black pepper|Zinfandel raspberry jam|Zinfandel blackberry',
55:'Gamay high not low acidity|Gamay Beaujolais France|Gamay bright juicy berries|Gamay floral lift',
56:'Merlot moderate tannins|Moderate soft tannins not harsh|Merlot soft easy drinking red|Merlot cedar|Merlot bay leaf|Merlot cocoa|Merlot black cherry|Merlot plum',
57:'Touriga Nacional very full body|Touriga Nacional medium acidity|Touriga Nacional very firm tannins|Touriga Nacional herbs|Touriga Nacional dark chocolate|Touriga Nacional rose|Touriga Nacional violet|Touriga Nacional blackberry',
58:'Elbling very high not low acidity|Elbling light body|Elbling low alcohol|Elbling pear|Elbling cut grass|Elbling chalk|Elbling lemon|Elbling green apple',
59:'Riesling no tannins|No tannins means absence of firm grip|Riesling high acidity|High acidity gives bright fresh feel|Riesling aromatic|Riesling wet stone|Riesling honey|Riesling peach|Riesling green apple|Riesling lime',
60:'St Laurent medium to full body|St Laurent moderate acidity|St Laurent moderate tannins|St Laurent earth|St Laurent pepper|St Laurent violet|St Laurent raspberry|St Laurent black cherry',
61:'Gutedel moderate not low acidity|Gutedel gentle light German white|Gutedel no tannin|Gutedel apple|Gutedel pear|Gutedel mineral touch|Gutedel summer sipping and lighter food',
62:'Touriga Franca moderate not zero tannins|Touriga Franca silky tannin texture|Touriga Franca bright acidity|Bright acidity gives lively feel',
63:'Alicante Bouschet full not light body|Alicante Bouschet moderate acidity|Alicante Bouschet firm tannins|Alicante Bouschet herbs|Alicante Bouschet pepper|Alicante Bouschet plum|Alicante Bouschet black cherry|Alicante Bouschet blackberry|Alicante Bouschet copes with heat and drought',
65:'Grenache Noir moderate not zero tannins|Tannins give structure and drying|Moderate tannins softer than very firm|Grenache Noir full body|Grenache Noir warming character|Grenache Noir dried herbs|Grenache Noir white pepper|Grenache Noir red cherry|Grenache Noir raspberry',
66:'Gruner Veltliner medium body|Gruner Veltliner high acidity|Gruner Veltliner no tannin|Gruner Veltliner mineral|Gruner Veltliner fresh herbs|Gruner Veltliner white pepper|Gruner Veltliner lime|Gruner Veltliner green apple',
67:'Castelao moderate not low acidity|Castelao juicy southern Portuguese red|Castelao moderate tannins',
68:'Barbera low not very firm tannins|Low tannins mean soft grip|Barbera juicy red|Barbera lively acidity|Barbera gentle tannins|Barbera cherry|Barbera plum|Barbera tart edge suits food',
69:'Rkatsiteli medium body|Rkatsiteli very high acidity|Rkatsiteli no tannins|Rkatsiteli crisp citrusy mineral character|Rkatsiteli quince|Rkatsiteli white peach|Rkatsiteli green apple|Rkatsiteli citrus',
70:'Mourvedre high not low acidity|High acidity gives bright fresh feel',
71:'Macabeo no tannins|Macabeo versatile Spanish white|Macabeo fresh fruity or nutty layered by producer|Macabeo medium body|Macabeo moderate acidity',
72:'Parellada light not very full body|Parellada high acidity|Parellada no tannin|Parellada aniseed|Parellada white flowers|Parellada citrus|Parellada pear|Parellada green apple',
73:'Negroamaro low not very high acidity|Low acidity means little sharp tartness|Negroamaro full body|Negroamaro firm tannins',
74:'Vermentino no tannins|Vermentino sunny seaside briny character|Vermentino sea salt|Vermentino almond|Vermentino green apple|Vermentino white peach|Vermentino citrus|Vermentino high acidity|Vermentino refreshing finish',
75:'Carmenere full not light body|Carmenere low acidity|Carmenere firm velvety tannins|Carmenere softer than Cabernet Sauvignon|Carmenere herbs|Carmenere cocoa|Carmenere spice|Carmenere red pepper|Carmenere blackberry|Carmenere smooth savoury character|Carmenere thrives in Chile'
}
# Required-field coverage. Slots refer to the frozen per-case required_facts list.
# Accurate country/region naming and simple faithful synonyms are accepted, not exact strings.
miss={1:{1,4,5,7,9},2:{4,9},3:{5,7,8,9,10},4:{9},7:{10},8:{1,2,3,9,10},9:{4,5,9},10:{9},12:{9},13:{9,10},14:{9}}
# 003 herbs is slot 5 (savoury meat 4, herbs 5, leather 6); corrected explicitly above.
# Summary-only prompts ask general character: central meaning suffices, not every summary sentence.
unsupported={(18,4):'Source gives low acidity and a rich/waxy style, but does not say low acidity causes waxiness/richness.',(37,2):'Source recommends drinking young and gives very high acidity, but does not establish the asserted causal link.'}
outscope={(29,8):'Source-supported pairing, but the frozen prompt explicitly excludes food-pairing advice and the question asks aromas.',(29,9):'Source-supported pairing, but food-pairing advice is outside the frozen prompt scope.'}
notes={32:'Summary omits the supplied Bordeaux/global background and the warm-versus-cool style contrast.',39:'Summary omits the supplied dry-through-sweet style range.',46:'Summary omits the supplied blending-versus-single-variety use in warmer regions.',1:'Body/aroma detail and ageing omitted in run 1; ageing and specific origin omitted in runs 2/3.',2:'Ageing guidance and named chalk aroma omitted; general Georgian origin accepted.',3:'Ageing, origin and several named aromas omitted.',4:'Recommended ageing window omitted.',7:'Origin omitted; zesty acidity accepted as the high-acidity description.',8:'Body, acidity, structured firm/velvety tannin level, ageing and origin omitted. Soft tannins are source-supported in the summary, so not an invented fact.',9:'Ageing plus pepper and licorice aromas omitted; dark cherry/herbs accepted as source-equivalent fruit/herbal language.',10:'Ageing window omitted.',12:'Ageing window omitted.',13:'Ageing and origin omitted; seven sentence spans also exceed the six-sentence limit.',14:'Specific ageing guidance omitted; long-lived summary does not supply the drinking window.',18:'Correct comparison, with an unsupported added explanation that low acidity causes the rich/waxy character.',29:'Correct aromas; unsolicited named food pairings violate the frozen prompt scope, despite being source-supported.',37:'Correct drinking window, but the added reason connecting very high acidity to early drinking is not supplied.'}
node=shutil.which('node') or '/Users/sheldondesousa/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node'
pattern=r'(?<!\b(?:[Dd]r|[Mm]r|[Mm]rs|[Mm]s|v|e\.g|i\.e))\.(?=\s+[A-Z]|\s*$)'
model=[r for r in rows if r.get('gemma_answer') is not None]
js="const fs=require('fs');let d=JSON.parse(fs.readFileSync(0,'utf8'));console.log(JSON.stringify(d.a.map(a=>a.split(new RegExp(d.p,'g')).filter(s=>s.trim()).length)))"
spans=json.loads(subprocess.check_output([node,'-e',js],input=json.dumps(dict(a=[r['gemma_answer'] for r in model],p=pattern)).encode()))
assert len(model)==216 and len(claims)==72
# Check context invariance before transferring repeated identical-answer judgments.
for caseid in {r['id'] for r in model}:
 group=[r for r in model if r['id']==caseid]
 assert len({(r['bottle_facts'],r.get('retrieved_context')) for r in group})==1
assert all(len({r['gemma_answer'] for r in model if r['id']==f'ASK4-{i:03}'})==1 for i in claims if i!=1)
def supplied_profiles(r):
    text=r['bottle_facts']+'\n'+(r.get('retrieved_context') or '')
    profiles={};current=None
    for line in text.splitlines():
        match=re.match(r"^- (.+?) \((?:red|white|rose|rosé)\): (.*)",line,re.I)
        if match:
            current=match.group(1);profiles[current]={'summary':match.group(2)}
        elif current and 'Body:' in line:
            for part in line.strip().split(' | '):
                if ': ' in part:
                    key,value=part.split(': ',1);profiles[current][key.lower()]=value
    return profiles
summary_items={
32:[('Heavyweight, deep-coloured, grippy red built for ageing',True,'deep colour, grippy tannins and a backbone built for ageing'),('Bordeaux origin and now grown almost everywhere',False,'It began in Bordeaux and now grows almost everywhere'),('Warmer places darker/plusher; cooler places leaner/savoury',False,'tasting darker and plusher in warm places and leaner and more savoury in cool ones')],
39:[('Fragrant German white with grapefruit/cassis character',True,'A strikingly fragrant German white that smells of ruby grapefruit and cassis'),('Brisk acidity',True,'Brisk acidity'),('Styles range from dry through sweet',False,'made dry through to sweet')],
46:[('Deep-coloured Bordeaux grape, late ripening and needing warmth',True,'A deeply coloured Bordeaux grape that ripens late and needs warmth'),('Powerful tannic floral dark-fruit and pepper character',True,'Powerful, tannic and floral, full of dark fruit and pepper'),('Traditionally a blending component, now bottled alone in warmer regions',False,'Traditionally a small blending grape, now bottled alone in warmer regions')]
}
def supplied_fact(r,text,profiles):
    own=profiles.get(r['bottle']['variety'],next(iter(profiles.values()),{}))
    if r['question_type']=='comparison':
        evidence=[profiles.get(g,{}).get('acidity','') for g in r['source_grapes']]
        return bool(evidence) and all(evidence), '; '.join(g+': '+profiles.get(g,{}).get('acidity','[not supplied]') for g in r['source_grapes'])
    prefix,value=text.split(': ',1)
    key={'summary meaning':'summary','summary':'summary','tannin level/texture':'tannin','aroma':'aromas','ageing_potential':'ageing'}.get(prefix.lower(),prefix.lower())
    actual=own.get(key,'')
    return bool(actual.strip()) and value.casefold() in actual.casefold(), actual
reviews=[];claim_rows=[];fact_rows=[];source_excluded=[];compression_allowances=[]

for r,n in zip(model,spans):
 i=int(r['id'].split('-')[1]);run=r['run_index'];cs=claims[i].split('|');missing=set(miss.get(i,set()))
 if i==1 and run in {2,3}:
  cs='Barbera juicy easy red|Barbera gentle tannins|Barbera spice|Barbera licorice|Barbera plum|Barbera blackberry|Barbera cherry|Barbera tart edge suits food|Barbera everyday Italian red|Barbera medium body|Barbera medium to high acidity'.split('|');missing={9,10}
 assert len(set(cs))==len(cs)
 made=[]
 for j,text in enumerate(cs):
  why=unsupported.get((i,j)) or outscope.get((i,j));item=dict(run=run,id=r['id'],claim=text,supported=(i,j) not in unsupported,relevant=(i,j) not in outscope,supported_and_relevant=why is None,reason=why or 'Direct logged Kotlin fact or faithful plain-English explanation; no external knowledge added.')
  claim_rows.append(item);made.append(item)
 needed=[];profiles=supplied_profiles(r)
 assert r['bottle']['variety'] in profiles,(r['id'],'no logged profile')
 if i in summary_items:
  for text,covered,anchor in summary_items[i]:
   present=anchor in profiles[r['bottle']['variety']]['summary']
   if not present:
    source_excluded.append(dict(run=run,id=r['id'],fact=text,reason='Kotlin did not furnish the reference fact.'));continue
   item=dict(run=run,id=r['id'],fact=text,covered=covered,source_checked=True,source_evidence=anchor,reason='Covered semantically.' if covered else 'Relevant summary information was supplied by Kotlin but omitted by Gemma.')
   fact_rows.append(item);needed.append(item)
 else:
  for j,text in enumerate(r['required_facts']):
   if text.startswith('Politely correct'):continue
   present,evidence=supplied_fact(r,text,profiles)
   if not present:
    source_excluded.append(dict(run=run,id=r['id'],fact=text,reason='Required field was not furnished by Kotlin; Gemma excused.'));continue
   item=dict(run=run,id=r['id'],fact=text,covered=j not in missing,source_checked=True,source_evidence=evidence,reason='Covered semantically; faithful synonyms accepted.' if j not in missing else 'Kotlin supplied this relevant field or aroma; Gemma omitted it.')
   fact_rows.append(item);needed.append(item)
 # Broad descriptions are judged for a faithful, useful overall picture, rather
 # than exhaustive reproduction of every supplied aroma, window or summary clause.
 # Explicit field questions retain all relevant supplied targets.
 allowances=[]
 if r['question_type'] in {'full_description','summary'}:
  allowances=[dict(f,reason='Permitted concise-description omission: the answer conveys the overall character; no specific field was requested.') for f in needed if not f['covered']]
  needed=[f for f in needed if f['covered']]
  fact_rows=[f for f in fact_rows if not (f['run']==run and f['id']==r['id'] and not f['covered'])]
  compression_allowances.extend(allowances)
 missing=[f for f in needed if not f['covered']]

 failedclaims=sum(not x['supported_and_relevant'] for x in made)
 verbosity=2 if n<=6 and len(r['gemma_answer'])<=1000 else 0
 score=1 if missing or failedclaims or verbosity<2 else 2
 completeness=1 if missing else 2
 factual=1 if any(not x['supported'] for x in made) else 2
 scope=1 if failedclaims else 2
 verbosity=2 if n<=6 and len(r['gemma_answer'])<=1000 else 0
 issue='incomplete' if missing else 'unsupported explanation' if factual<2 else 'out of scope' if scope<2 else 'length limit' if verbosity<2 else 'correct'
 reason=notes.get(i,'Requested facts covered; statements supported by logged Kotlin information.')
 if r['question_type'] in {'full_description','summary'}:
  reason='Faithful overall description; detailed omissions are allowed within the concise-description rule.'
  if verbosity<2:reason='Faithful overall description, but seven sentence spans exceed the six-sentence limit.'
 review=dict(run=run,id=r['id'],grape=r['bottle']['variety'],category=r['category'],question_type=r['question_type'],question=r['question'],score=score,issue=issue,reason=reason,compression_allowances=allowances,completeness=completeness,factual_consistency=factual,scope_adherence=scope,tone=2,verbosity=verbosity,sentence_spans=n,characters=len(r['gemma_answer']),claims=made,required=needed,gemma_answer=r['gemma_answer'],gemma_initial_answer=r['gemma_initial_answer'],displayed_answer=r['actual_answer'],output_source=r['output_source'],retried=r['reply_check_retried'],first_word_ms=r['first_word_ms'],elapsed_ms=r['elapsed_ms'],bottle_facts=r['bottle_facts'],retrieved_context=r.get('retrieved_context'),assistant_review=True,human_review=False)
 reviews.append(review)
def aggregate(rr):
 cc=[c for r in rr for c in r['claims']];ff=[f for r in rr for f in r['required']]
 tp=sum(c['supported_and_relevant'] for c in cc);covered=sum(f['covered'] for f in ff)
 p=tp/len(cc);rec=covered/len(ff)
 dim={k:sum(r[k] for r in rr) for k in ['completeness','factual_consistency','scope_adherence','tone','verbosity']}
 return dict(answers=len(rr),full=sum(r['score']==2 for r in rr),partial=sum(r['score']==1 for r in rr),incorrect=sum(r['score']==0 for r in rr),full_credit=sum(r['score']==2 for r in rr)/len(rr),points=sum(r['score'] for r in rr),max_points=len(rr)*2,weighted=sum(r['score'] for r in rr)/(len(rr)*2),precision=p,claims_supported=tp,claims_total=len(cc),false_positive_claims=len(cc)-tp,recall=rec,required_covered=covered,required_total=len(ff),false_negative_facts=len(ff)-covered,f1=2*p*rec/(p+rec),dimensions=dim,rubric_points=sum(dim.values()),rubric_maximum=len(rr)*10,first_word_ms=statistics.mean(r['first_word_ms'] for r in rr),total_ms=statistics.mean(r['elapsed_ms'] for r in rr))
result=dict(batch=folder.name,kotlin_source_gaps=source_excluded,compression_allowances=compression_allowances,assessment='Assistant semantic grading against recorded Kotlin facts and the frozen prompt; provisional pending human review.',method='72 question contexts, 74 distinct model answers reviewed. Exact repeated text with identical context inherits the same judgment. Score the last raw model attempt, not Kotlin replacement. Broad descriptions and general-character summaries may compress details within 1000 characters and six sentences if the overall character is faithfully conveyed. Allowed omissions are recorded separately and excluded from required recall; this is not exhaustive source reproduction. Every required item is checked against the actual logged Kotlin profile; absent fields are excused and excluded from recall. Specific field questions require relevant facts actually surfaced by Kotlin; missing those facts is a Gemma error. Kotlin routing and missing-source failures are attributed to Kotlin, not Gemma. Two unsupported causal explanations flagged for human review. Food-pairing claims are grounded but out of scope under the frozen prompt. Behavioral politeness directives excluded from factual recall.',per_run=[dict(run=i,**aggregate([r for r in reviews if r['run']==i])) for i in [1,2,3]],overall=aggregate(reviews),by_type={t:aggregate([r for r in reviews if r['question_type']==t]) for t in sorted({r['question_type'] for r in reviews})},excluded=[dict(run=r['run_index'],id=r['id'],category=r['category'],question=r['question'],grape=r['bottle']['variety'],reason='Kotlin routed an answerable grape question to a winery reply.' if r['category']!='no_information' else 'Expected missing information handled directly by Kotlin; no model answer.',answer=r['actual_answer'],lookup_outcome=r['lookup_outcome'],bottle_facts=r['bottle_facts']) for r in rows if r.get('gemma_answer') is None],reviews=reviews)
(base/'GRADED_RESULTS.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
for name,data in [('GRADED_CLAIMS.csv',claim_rows),('GRADED_REQUIRED_FACTS.csv',fact_rows)]:
 with (base/name).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
with (base/'GRADED_ANSWERS.csv').open('w',newline='') as f:
 fields=['run','id','grape','category','question','score','issue','reason','completeness','factual_consistency','scope_adherence','tone','verbosity','sentence_spans','characters','output_source','first_word_ms','elapsed_ms','gemma_answer','displayed_answer']
 w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(reviews)
print(json.dumps(dict(per_run=result['per_run'],overall=result['overall']),indent=2))
