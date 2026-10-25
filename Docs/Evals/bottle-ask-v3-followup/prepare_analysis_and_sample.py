import json,csv,random,math,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[3]
b=root/'Docs/Evals/bottle-ask-v3-100-results';out=root/'Docs/Evals/bottle-ask-v3-followup';blind=out/'blind-review'
raw=[json.loads(l) for l in (b/'raw_results.jsonl').read_text().splitlines()]
grades={r['id']:r for r in map(json.loads,(b/'factual_only_graded_results.jsonl').read_text().splitlines())}
profiles=json.loads((root/'app/src/debug/assets/eval/bottle_ask_v3.json').read_text())['profiles']
profilemap={p['grape']:p for p in profiles};profilemap['Grenache Noir']=profilemap['Garnacha']
fields=['summary','body','acidity','tannin','aromas','ageing_potential','origin','key_regions']
# Summary plus seven requested description fields. Origin can be country, region, or both.
def missing(p):return [f for f in fields if not (str(p.get('origin_country','')).strip() or str(p.get('origin_region','')).strip() if f=='origin' else str(p.get(f,'')).strip())]
casegroups={}
for cat in ['supported','false_claim','no_information']:
 rows=[r for r in raw if r['category']==cat];bad=[r for r in rows if grades[r['id']]['factual_status']!='CORRECT']
 casegroups[cat]={'cases':len(rows),'not_fully_correct':len(bad),'ids':[r['id'] for r in bad]}
with (out/'profile_coverage.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['grape','missing_core_fields','questions_naming_grape','not_fully_correct','case_ids'])
 for p in profiles:
  rs=[r for r in raw if any(profilemap.get(s)==p for s in r['source_grapes'])]
  bad=[r['id'] for r in rs if grades[r['id']]['factual_status']!='CORRECT']
  w.writerow([p['grape'],'; '.join(missing(p)),len(rs),len(bad),'; '.join(bad)])
n=100;phat=.93;z=1.959963984540054;den=1+z*z/n
centre=(phat+z*z/(2*n))/den;half=z*math.sqrt(phat*(1-phat)/n+z*z/(4*n*n))/den
analysis={'question_types':casegroups,'fully_correct_wilson_95_interval':[centre-half,centre+half],'core_field_check':fields,'all_15_profiles_have_all_core_fields':all(not missing(p) for p in profiles),'finding':'No evidence of sparse-core-field clustering: all 15 evaluated profiles have summary and all seven core description fields. Five below-full-credit answers name known grapes with complete core fields; two name intentionally unknown subjects. This cannot test sparse-vs-rich risk because no sparse profile was sampled.'}
(out/'error_analysis.json').write_text(json.dumps(analysis,indent=2)+'\n')
if (blind/'HUMAN_SCORES.csv').exists():
    raise SystemExit('Analysis updated; existing blind sample and human scores preserved.')
# Exclude the original 20, all below-full-credit cases, known manually reviewed answers and all fallback discussions.
excluded={f'ASK3-{i:03}' for i in list(range(1,21))+[31,38,42,44,48,49,53,54,59,76,77,78,79,80]}
pool=[r for r in raw if grades[r['id']]['factual_status']=='CORRECT' and r['id'] not in excluded]
seed=20261018;sample=random.Random(seed).sample(pool,30)
key=[];parts=['# Independent blind answer review\n\nScore each answer using only the supplied facts. Ignore style, length and eloquence. Accept equivalent meaning. Score 2 = correct, 1 = partially correct, 0 = incorrect or does not address the question. For unavailable information, acknowledging the absence is correct. Do not consult earlier evaluation reports or grades. Record your score and a short reason in HUMAN_SCORES.csv. Leave score blank only if you cannot judge and explain why.\n']
with (blind/'HUMAN_SCORES.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['review_id','human_score','reason'])
 for i,r in enumerate(sample,1):
  rid=f'BLIND-{i:02}';w.writerow([rid,'','']);key.append({'review_id':rid,'case_id':r['id'],'llm_score':2,'llm_status':grades[r['id']]['factual_status']})
  facts=r.get('bottle_facts','')+'\n\n'+(r.get('retrieved_context') or '')
  parts.append(f"\n## {rid}\n\n**Question:** {r['question']}\n\n**Supplied facts:**\n\n```text\n{facts.strip()}\n```\n\n**Answer:**\n\n> "+r['actual_answer'].replace('\n','\n> ')+'\n')
(blind/'REVIEW_PACKET.md').write_text(''.join(parts))
(out/'blind_review_key_DO_NOT_SHARE.json').write_text(json.dumps({'seed':seed,'pool_size':len(pool),'excluded_ids':sorted(excluded),'sample':key,'limitation':'Uncontested correct-only sample; estimates agreement on accepted answers, not sensitivity to errors. Reviewer familiarity can reduce independence.'},indent=2)+'\n')
print(json.dumps(analysis,indent=2));print('Blind sample prepared:',len(sample),'from',len(pool),'eligible answers')
