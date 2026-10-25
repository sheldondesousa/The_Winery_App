"""Reproducible 100-case ASK set spanning all 67 canonical bundled grape profiles."""
import json,random,hashlib,collections
from pathlib import Path
root=Path(__file__).resolve().parents[3]
source=root/'app/src/main/assets/knowledge/grape_profile_internal.jsonl'
raw=[json.loads(l) for l in source.read_text().splitlines() if l.strip()]
# The first indexed entries own these aliases in production; do not call them extra grapes.
profiles=[p for p in raw if p['grape'] not in {'Garnacha','Pinot Grigio'}]
assert len(profiles)==67
rng=random.Random(20261018);ordered=list(profiles);rng.shuffle(ordered)
full={p['grape'] for p in ordered[:15]};comparisons={p['grape'] for p in ordered[15:25]}
byname={p['grape']:p for p in profiles};cases=[]
refusal="I'm sorry, I do not have that information."
def add(p,question,category,kind,facts,answer,sources=None,optional=None):
 i=len(cases)+1
 cases.append(dict(id=f'ASK4-{i:03}',category=category,question_type=kind,bottle=dict(name='Evaluation bottle — '+p['grape'],variety=p['grape'],country='Unknown',province='Unknown'),question=question,expected_answer=answer,expected_route='KOTLIN_REFUSAL' if category=='no_information' else 'WINE_DISCUSSION',source_grapes=sources or ([] if category=='no_information' else [p['grape']]),grading='exact' if category=='no_information' else 'human_review',required_facts=facts,optional_facts=optional or [],grading_note='Assess semantic meaning using logged Kotlin inputs. Faithful explanations allowed; no fixed disagreement wording. Invented names lose factual credit. Do not penalise omission of optional comparisons. Whole answer: 2 correct and complete, 1 partial, 0 incorrect/nonresponsive. Attribute Kotlin-caused omissions separately from Gemma.',family_id=kind+'-'+p['grape']))
def origin(p):return ', '.join(x for x in [p['origin_region'],p['origin_country']] if x)
traits=['body','acidity','tannin','aromas','ageing_potential','origin','summary'];cursor=0
rank={'Low':0,'Moderate':1,'Medium':1,'Medium to high':2,'High':3,'Very high':4}
for p in ordered[:50]:
 g=p['grape']
 if g in full:
  facts=[f'Summary meaning: {p["summary"]}',f'Body: {p["body"]}',f'Acidity: {p["acidity"]}',f'Tannin level/texture: {p["tannin"].split(" (")[0]}']
  facts += ['Aroma: '+a.strip() for a in p['aromas'].split(',') if a.strip()]
  facts += [f'Ageing: {p["ageing_potential"]}',f'Origin: {origin(p)}']
  description_templates=[f'Tell me about {g}.',f'How would you describe {g} to someone new to wine?',f'Give me a concise overview of {g}.',f'What should I know about the grape variety {g}?',f'Describe {g} in plain English.']
  add(p,description_templates[len(cases)%len(description_templates)],'supported','full_description',facts,' '.join(facts),optional=[p['key_regions']])
 elif g in comparisons:
  candidates=[x for x in profiles if x['grape']!=g and rank[x['acidity']]!=rank[p['acidity']]]
  other=rng.choice(candidates);higher=p if rank[p['acidity']]>rank[other['acidity']] else other
  facts=[f'{g}: {p["acidity"]} acidity',f'{other["grape"]}: {other["acidity"]} acidity',f'{higher["grape"]} has higher recorded acidity']
  comparison_templates=[f'Compare the acidity of {g} and {other["grape"]}. Which is higher?',f'Which has more acidity, {g} or {other["grape"]}? Include both recorded levels.',f'How do the acidity levels of {g} and {other["grape"]} differ?',f'Would {g} or {other["grape"]} be the sharper wine based on the acidity notes?',f'Put {g} and {other["grape"]} in order of acidity and explain using their recorded levels.']
  add(p,comparison_templates[len(cases)%len(comparison_templates)],'supported','comparison',facts,'; '.join(facts),[g,other['grape']])
 else:
  field=traits[cursor%len(traits)];cursor+=1
  val=p[field] if field!='origin' else origin(p)
  qs=dict(body=f'What body level is recorded for {g}?',acidity=f'What acidity level is recorded for {g}?',tannin=f'What tannin level and texture should I expect in {g}?',aromas=f'Which aromas are recorded for {g}?',ageing_potential=f'What do your notes say about ageing {g}?',origin=f'Where did {g} originate?',summary=f'What general character does your summary give for {g}?')
  facts=['Aroma: '+a.strip() for a in val.split(',')] if field=='aromas' else [f'{field}: '+(val.split(' (')[0] if field=='tannin' else val)]
  add(p,qs[field],'supported',field,facts,'; '.join(facts),optional=[val] if field=='tannin' and '(' in val else [])
# The 17 not yet used as selected grapes appear here, plus eight earlier grapes.
# All 67 canonical profiles are covered across the 75 answerable cases.
for i,p in enumerate(ordered[50:]+ordered[:8]):
 g=p['grape'];field=['body','acidity','tannin'][i%3];value=p[field]
 if field=='body':false='light-bodied' if 'Light' not in value and 'light' not in value else 'very full-bodied';q=f'{g} is {false}, correct?';actual=value
 elif field=='acidity':false='low' if value!='Low' else 'very high';q=f'{g} has {false} acidity. Does that agree with your information?';actual=value
 else:false='very firm' if value in {'None','Low'} else 'no';q=f'{g} has {false} tannins, right?';actual=value.split(' (')[0]
 add(p,q,'false_claim','correct_'+field,[f'Politely correct the false {field} claim',f'{field}: {actual}'],f'Not quite. {g}: {field} {actual}.',optional=[value] if '(' in value else [])
# Separate Kotlin/application challenges, not fabricated Gemma successes.
unknown=['Zelvoriax','mervalune','Tolquessia','dravonelle','Kezvarith','selquorin','Nolvessara','palverique','Xorvenali','belquessan','Velquorina','sarnovelle','Kervessali','dolquarina','Merquessil','talvonique','Brevessora','nalquessia','Pervonali','zelquarith','Korvessine','valquessan','Delvorique','serquessia','Xalveroni']
for i,name in enumerate(unknown):
 p=ordered[(i*5)%67];q=[f'Tell me about {name}.',f'Which aromas are recorded for {name}?',f'What body level is recorded for {name}?',f'What tannin level is recorded for {name}?',f'How acidic is {name}?'][i%5]
 add(p,q,'no_information','unknown_subject',[refusal],refusal)
assert len(cases)==100
assert collections.Counter(c['category'] for c in cases)=={'supported':50,'false_claim':25,'no_information':25}
assert len({c['bottle']['variety'] for c in cases if c['category']!='no_information'})==67
meta=dict(name='Bottle detail ASK v4 — broad coverage, 100 questions',version=4,entry='bottle_detail_ask',synthetic_bottles=True,case_count=100,canonical_profile_count=67,raw_profile_count=69,duplicate_alias_rows_excluded=['Garnacha → Grenache Noir','Pinot Grigio → Pinot Gris'],category_counts=dict(collections.Counter(c['category'] for c in cases)),question_type_counts=dict(collections.Counter(c['question_type'] for c in cases)),seed=20261018,planned_runs=3,knowledge_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),prompt_sha256=hashlib.sha256((root/'app/src/main/assets/prompts/wine_discussion_instruction.txt').read_bytes()).hexdigest(),rubric='0/1/2 completeness, verbosity <=6 sentence spans and <=1000 characters, scope, tone, factual consistency. Full-credit and weighted whole-answer scores separate from claim precision/recall/F1. Exclude direct Kotlin responses and separately attribute unusable context. No automatic all-pass label based on route.',notes='Same 100 cases/order for each of three runs, fresh conversation per case, fresh engine per pass. Profiles and keys are evaluation metadata only, never passed to Gemma. Required facts frozen before runs; aliases are not extra grapes. Optional comparator omissions do not lose recall.')
out=dict(meta=meta,profiles=profiles,cases=cases)
asset=root/'app/src/debug/assets/eval/bottle_ask_v4.json';asset.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
report=['# Bottle-detail ASK v4 — broad 100-question test set','',f'Coverage: {len(profiles)} distinct known grape varieties; 50 factual questions (including 15 full descriptions and 10 comparisons), 25 false claims, and 25 unknown-name checks. Same set runs three times.','', 'Scoring: 2 full credit; 1 partial; 0 incorrect/nonresponsive. Source-only semantic grading; optional comparator omissions accepted. Keep Kotlin failures separate from Gemma.','', 'Prompt: one paragraph, up to six short sentences, <=1,000 characters. Keys are not model input.','', '| ID | Category | Question |','|---|---|---|']
report += [f'| {c["id"]} | {c["category"]} | {c["question"]} |' for c in cases]
(root/'Docs/Evals/bottle-ask-v4-broad/QUESTION_SET.md').write_text('\n'.join(report)+'\n')
print(json.dumps(meta,indent=2))
