"""Create a review packet from the frozen dataset and raw model outputs; never invent grades."""
import json,csv,argparse
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('batch');a=p.parse_args()
base=Path(__file__).resolve().parent;folder=base/'results'/a.batch
records=[]
for f in sorted(folder.glob('bottle-ask-v4-run*.jsonl')):
 for line in f.read_text().splitlines():
  r=json.loads(line)
  if r.get('gemma_answer') is None:continue
  records.append(dict(run=r['run_index'],id=r['id'],question=r['question'],bottle_facts=r['bottle_facts'],retrieved_context=r.get('retrieved_context'),gemma_initial_answer=r['gemma_initial_answer'],gemma_answer=r['gemma_answer'],displayed_answer=r['actual_answer'],output_source=r['output_source'],required_facts=json.dumps(r['required_facts'],ensure_ascii=False),optional_facts=json.dumps(r.get('optional_facts',[]),ensure_ascii=False),whole_answer_score='',review_reason='',first_word_ms=r['first_word_ms'],elapsed_ms=r['elapsed_ms']))
if records:
 with (base/'REVIEW_PACKET.csv').open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
print('Prepared',len(records),'raw Gemma answers for review; scores left blank.')
