"""Five-sentence verbosity check using the user's exact period-boundary regex."""
import json,csv,subprocess,shutil
from pathlib import Path
base=Path(__file__).resolve().parent
rows=[json.loads(l) for l in (base/'raw_results.jsonl').read_text().splitlines() if l.strip()]
pattern=r'(?<!\b(?:[Dd]r|[Mm]r|[Mm]rs|[Mm]s|v|e\.g|i\.e))\.(?=\s+[A-Z]|\s*$)'
# JavaScript supports this variable-length lookbehind; Python's built-in re does not.
node=shutil.which('node') or '/Users/sheldondesousa/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node'
js=r'''
const fs = require('fs');
const data = JSON.parse(fs.readFileSync(0, 'utf8'));
const pattern = new RegExp(data.pattern, 'g');
process.stdout.write(JSON.stringify(data.answers.map(text => {
 const segments = []; let start = 0;
 for (const match of text.matchAll(pattern)) {
  const end = match.index + match[0].length;
  if (text.slice(start, end).trim()) segments.push({start, end, text: text.slice(start, end).trim()});
  start = end;
 }
 // Retain an unterminated final span so incomplete text is not silently discarded.
 if (text.slice(start).trim()) segments.push({start, end: text.length, text: text.slice(start).trim()});
 return segments;
})));
'''
# Meaningful boundary cases, including the exact excluded abbreviations.
examples=['Dr. Smith likes wine. It is red.','Mr. Smith likes wine.','Mrs. Smith likes wine.','Ms. Smith likes wine.','Use e.g. Merlot.','Use i.e. Merlot.','Case v. Smith.','One sentence. Two sentences.','An unfinished sentence']
input_data=dict(pattern=pattern,answers=examples+[r['actual_answer'] for r in rows])
segments=json.loads(subprocess.check_output([node,'-e',js],input=json.dumps(input_data),text=True))
assert [len(s) for s in segments[:len(examples)]]==[2,1,1,1,1,1,1,2,1]
segments=segments[len(examples):]
review=[]
for r,spans in zip(rows,segments):
 n=len(spans)
 review.append(dict(id=r['id'],sentence_count=n,within_five_sentences=n<=5,verbosity_points=2 if n<=5 else 0,answer=r['actual_answer'],sentence_spans=json.dumps(spans,ensure_ascii=False)))
with (base/'verbosity_review.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(review[0]));w.writeheader();w.writerows(review)
summary=dict(rule='At most five sentence spans split by user-specified period-boundary regex; nonempty final span retained.',sentence_boundary_regex=pattern,regex_engine='JavaScript',cases=len(rows),passes=sum(r['within_five_sentences'] for r in review),maximum_sentence_count=max(r['sentence_count'] for r in review),points=sum(r['verbosity_points'] for r in review),maximum_points=len(rows)*2,not_visual_line_count=True)
(base/'verbosity_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
p=base/'summary.json';d=json.loads(p.read_text());d['verbosity_sentence_assessment']=summary;d['five_dimension_recorded_rubric_total']=dict(points=d['assessed_subtotal']+summary['points'],maximum=1000,average_out_of_10=(d['assessed_subtotal']+summary['points'])/100,description='Previously recorded four-dimension rubric plus agreed sentence-limit score; distinct from factual-only weighted accuracy.');p.write_text(json.dumps(d,indent=2)+'\n')
print(json.dumps(summary,indent=2))
