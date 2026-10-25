"""Read-only collection/validation of this evaluation's phone outputs."""
import argparse,subprocess,json,hashlib,collections,statistics
from pathlib import Path
parser=argparse.ArgumentParser();parser.add_argument('batch');parser.add_argument('--compact',action='store_true');args=parser.parse_args()
assert args.batch.startswith('bottle-ask-v4-batch-') and args.batch.removeprefix('bottle-ask-v4-batch-').isdigit()
base=Path(__file__).resolve().parent;dest=base/'results';dest.mkdir(exist_ok=True)
adb='/Users/sheldondesousa/Library/Android/sdk/platform-tools/adb'
remote='/sdcard/Android/data/com.sheldondesousa.uncork/files/eval/'+args.batch
pull=subprocess.run([adb,'pull',remote,str(dest)],text=True,capture_output=True)
if pull.returncode:raise SystemExit(pull.stderr)
folder=dest/args.batch
manifest=json.loads((folder/'manifest.json').read_text())
asset=base/'FROZEN_DATASET.json';fixture=json.loads(asset.read_text());expected={c['id']:c for c in fixture['cases']};dataset_hash=hashlib.sha256(asset.read_bytes()).hexdigest()
summaries=[]
for f in sorted(folder.glob('bottle-ask-v4-run*.jsonl')):
 rows=[json.loads(l) for l in f.read_text().splitlines() if l.strip()]
 assert len({r['id'] for r in rows})==len(rows)
 for r in rows:
  assert r['question']==expected[r['id']]['question']
  assert r['dataset_sha256']==dataset_hash
  assert r['prompt_sha256']==fixture['meta']['prompt_sha256']
  assert len(rows)<=100
  if r['actual_route']=='WINE_DISCUSSION':assert r['first_word_ms'] is None or 0<=r['first_word_ms']<=r['elapsed_ms']
 gemma=[r for r in rows if r['actual_route']=='WINE_DISCUSSION'];times=[r['first_word_ms'] for r in gemma if r['first_word_ms'] is not None]
 summaries.append(dict(file=f.name,run=rows[0]['run_index'] if rows else None,rows=len(rows),last=rows[-1]['id'] if rows else None,routes=dict(collections.Counter(r['actual_route'] for r in rows)),route_mismatches=[r['id'] for r in rows if not r['route_matches']],gemma_count=len(gemma),output_sources=dict(collections.Counter(r.get('output_source','UNRECORDED') for r in rows)),kotlin_replaced_model_answers=[r['id'] for r in rows if r.get('gemma_answer') is not None and r.get('output_source','').startswith('KOTLIN_')],first_word_mean_ms=round(statistics.mean(times)) if times else None,total_mean_ms=round(statistics.mean(r['elapsed_ms'] for r in gemma)) if gemma else None))
complete=manifest['status']=='COMPLETE'
if complete:
 assert len(summaries)==3 and all(s['rows']==100 for s in summaries)
 combined=[json.loads(l) for l in (folder/'combined.jsonl').read_text().splitlines() if l.strip()]
 assert len(combined)==300 and len({(r['run_index'],r['id']) for r in combined})==300
result=dict(batch=args.batch,status=manifest['status'],completed_runs=manifest['completed_runs'],runs=summaries,quality_grading='See GRADED_RESULTS.json for assistant quality review; execution checks do not grade truth',dataset_sha256=dataset_hash)
(base/'BATCH_SUMMARY.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(dict(status=result['status'],completed_runs=result['completed_runs'],progress=[dict(run=r['run'],rows=r['rows']) for r in summaries]),indent=2) if args.compact else json.dumps(result,indent=2))
