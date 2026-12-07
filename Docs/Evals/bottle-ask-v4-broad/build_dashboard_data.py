from pathlib import Path
import json
base=Path(__file__).resolve().parent
g=json.loads((base/'GRADED_RESULTS.json').read_text());raw=[json.loads(l) for l in (base/'results/bottle-ask-v4-batch-1792351768224/combined.jsonl').read_text().splitlines()]
by={(r['run'],r['id']):r for r in g['reviews']};cases=[]
for i in range(1,101):
 xs=[r for r in raw if r['id']==f'ASK4-{i:03}'];x=xs[0]
 assert len({(r['bottle_facts'],r.get('retrieved_context')) for r in xs})==1
 c=dict(id=x['id'],grape=x['bottle']['variety'],category=x['category'],question=x['question'],question_type=x['question_type'],bottle_facts=x['bottle_facts'],retrieved_context=x.get('retrieved_context'),answers=[])
 for r in xs:
  key=(r['run_index'],r['id']);review=by.get(key)
  if review:
   a={k:v for k,v in review.items() if k in ['run','score','issue','reason','claims','required','compression_allowances','gemma_answer','gemma_initial_answer','displayed_answer','output_source','retried','first_word_ms','elapsed_ms']}
  else:
   a=dict(run=r['run_index'],score=None,reason='Expected missing-information reply, handled directly by Kotlin.' if r['category']=='no_information' else 'Kotlin routed this answerable grape question to a winery-location reply; Gemma never answered.',gemma_answer=None,displayed_answer=r['actual_answer'],output_source=r['output_source'],lookup_outcome=r['lookup_outcome'],elapsed_ms=r['elapsed_ms'])
  c['answers'].append(a)
 cases.append(c)
data=dict(overall=g['overall'],per_run=g['per_run'],by_type=g['by_type'],method=g['method'],cases=cases)
p=base/'dashboard/dist/data.js';p.write_text('window.EVAL_DATA='+json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\/')+';\n')
print('Dashboard data',p.stat().st_size,'bytes; 100 cases / 300 recorded answers.')
