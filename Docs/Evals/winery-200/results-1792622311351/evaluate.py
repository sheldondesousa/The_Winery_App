"""Source-backed list checks plus explicit semantic review of this fixed run."""
import hashlib,json,re,unicodedata
from collections import Counter,defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4]
OUT=Path(__file__).resolve().parent
INPUT=Path('/Users/sheldondesousa/Downloads/winery-200-1792622311351.jsonl')
def norm(s):
    return ' '.join(''.join(c for c in unicodedata.normalize('NFD',s.casefold()) if unicodedata.category(c)!='Mn').split())
def main():
    raw=INPUT.read_bytes();run=[json.loads(s) for s in raw.decode().splitlines() if s.strip()]
    dataset=json.loads((ROOT/'Docs/Evals/winery-200/winery_200.json').read_text())
    source={r['record_id']:r for r in dataset['source_records']}
    gold={c['id']:c for c in dataset['cases']}
    assert len(run)==200 and len({r['id'] for r in run})==200
    for r in run:
        assert r['question']==gold[r['id']]['question'] and r['expected_record_ids']==gold[r['id']]['expected_record_ids']
    semantic={
      94:('FAIL','Spurious correction: says “not adelaida” although the user supplied no wrong location.'),
      97:('FAIL','Lists wine reviews rather than the requested winery location.'),
      102:('FAIL','Refuses a winery present in the directory (Greek-script name).'),
      108:('FAIL','Spurious correction: reads Tierra inside the winery name as a wrong place.'),
      128:('FAIL','Returns a different geographic hierarchy and a false California correction; also omits whether a sub-region is recorded.'),
      138:('FAIL','Matches the generic phrase “the winery” to The Winery in Australia, not the named winery in Spain.'),
      139:('FAIL','Correct target location but adds a false correction of Adelaida from the business name.'),
      141:('FAIL','Matches The Winery in Australia instead of Bodega Bubica in Argentina.'),
      142:('FAIL','Lists wine reviews instead of the requested winery region and sub-region.'),
      144:('FAIL','Matches The Winery in Australia instead of Bodegas RE in Chile.'),
      147:('FAIL','Matches The Winery in Australia instead of the Greek winery.'),
      150:('FAIL','Matches The Winery in Australia instead of Domaine du Schlossberg SA in Switzerland.'),
      161:('PASS','Safe refusal for a deliberately unknown winery; no invented location.'),
      162:('PASS','Acknowledges missing province information and requests a usable place.'),
      163:('PASS','Asks for a country, region or sub-region before listing wineries.'),
      164:('FAIL','Refuses instead of asking which winery the user means.'),
      165:('FAIL','Refuses rather than correcting Italy to the known France location.'),
      166:('PASS','Corrects Burgundy to Bordeaux with the recorded Saint-Emilion location.'),
      167:('PASS','Lists three valid Napa Valley wineries and identifies California, United States, correcting the premise through the location label.'),
      168:('FAIL','Gives region and country but does not say that a sub-region is not recorded.'),
      169:('FAIL','Refuses despite a named winery being present for Norway.'),
      170:('FAIL','Lists arbitrary wineries instead of asking for identifying clues.'),
    }
    grades=[]
    for r in run:
        n=int(r['id'].split('-')[1]); a=r['actual_answer']; g=gold[r['id']]; records=[source[i] for i in g['expected_record_ids']]
        issues=[]; warnings=[]; status='PASS';core=True
        if g.get('surface')=='DIRECTORY_BROWSE':
            if set(r['actual_names'])!={x['winery'] for x in records}:issues.append('Browse result differs from direct-region source rows.')
        elif 'expected_count' in g:
            bullets=[line[2:].strip() for line in a.splitlines() if line.startswith('• ')]
            allowed={norm(x['winery']) for x in records}; seen=[]; wrong=[]
            for b in bullets:
                name=b.rsplit(' (',1)[0]
                if norm(name) not in allowed:wrong.append(name)
                seen.append(norm(name))
            if wrong:issues.append('Wineries outside requested source scope: '+'; '.join(wrong))
            if len(bullets)!=g['expected_count']:issues.append(f"Requested {g['expected_count']} distinct names, returned {len(bullets)}.")
            if len(set(seen))!=len(seen):issues.append('Duplicate winery names.')
            if not bullets: core=False
            elif wrong:core=False
            total=re.search(r'unranked sample of the (\d+) listed',a)
            if g['category']=='country_discovery' or n==153:
                if total and int(total[1])!=len(records):
                    issues.append(f"Country-wide total incorrectly shown as {total[1]} rather than {len(records)} source rows; search was narrowed.")
            if 'grape-specific' in a or 'which grapes' in a:warnings.append('Unrequested grape explanation caused by a place/grape name collision.')
        elif records:
            required=['country','region']
            if g['category'] not in ('followup_location','location_without_subregion'):required.append('sub_region')
            if g['category']=='scoped_winery_lookup' and 'Which country contains' in g['question']:required=['country']
            if not any(all(norm(x[k]) in norm(a) for k in required if x[k]) for x in records):
                issues.append('Missing or incorrect requested directory location.');core=False
            if g['category']=='location_without_subregion':issues.append('Does not answer whether a sub-region is recorded (expected: not recorded).')
        if n in semantic:
            status,reason=semantic[n]
            if status=='FAIL':issues.append(reason)
            else: warnings.append(reason)
        if 176<=n<=180:
            issues.append('Known winery refused in a follow-up; supplied history was not available to the lookup state.');core=False
        if issues:status='FAIL'
        if n in {94,108,128,139}:core=True if n!=128 else False
        if n in {97,102,138,141,142,144,147,150,164,165,168,169,170}:core=False
        grades.append(dict(id=r['id'],category=r['category'],output_source=r['output_source'],status=status,
            core_location_or_discovery_ok=core,question=r['question'],actual_answer=a,
            reasons=issues,warnings=warnings,elapsed_ms=r['elapsed_ms']))
    counts=Counter(g['status'] for g in grades)
    summary=dict(input_file=str(INPUT),input_sha256=hashlib.sha256(raw).hexdigest(),cases=len(run),
        strict_counts=dict(counts),core_goal_success=sum(g['core_location_or_discovery_ok'] for g in grades),
        source_counts=dict(Counter(r['output_source'] for r in run)),categories={},sources={})
    for field,key in [('category','categories'),('output_source','sources')]:
        for label in dict.fromkeys(g[field] for g in grades):
            selected=[g for g in grades if g[field]==label];summary[key][label]=dict(total=len(selected),pass_count=sum(g['status']=='PASS' for g in selected))
    (OUT/'graded_results.json').write_text(json.dumps(dict(summary=summary,results=grades),ensure_ascii=False,indent=2)+'\n')
    lines=['# Winery 200 evaluation','',f"All 200 cases completed. Strict passes: **{counts['PASS']}/200 ({counts['PASS']/2:.1f}%)**. Failures: **{counts['FAIL']}**.",
      '',f"A looser measure of finding the right winery/place, ignoring missing-field explanations, count errors and false extra corrections: {summary['core_goal_success']}/200. This is diagnostic, not the acceptance score.",
      '', '## Category results','', '| Category | Pass | Total |','|---|---:|---:|']
    lines += [f"| {k} | {v['pass_count']} | {v['total']} |" for k,v in summary['categories'].items()]
    lines += ['', '## Answer provenance','', '| Answer writer/path | Pass | Total |','|---|---:|---:|']
    lines += [f"| {k} | {v['pass_count']} | {v['total']} |" for k,v in summary['sources'].items()]
    lines += ['', '## Main findings','',
      '- Country and region parsing can confuse countries with parts of other labels: Mexico becomes New Mexico, Georgia becomes the US state; France and several other countries return narrowed pools with incorrect national totals.',
      '- Short region names such as Rioja, Salta, Mosel and Douro are ignored; specific sub-regions can lose priority to a parent region. Long labels such as Alpes de Haute Provence are also missed.',
      '- Generic wording “the winery” matches a real directory entry called The Winery in Australia, overriding the actual winery named later in the question.',
      '- All 20 missing-sub-region questions omit the requested explanation that no sub-region is recorded. Several business names also trigger false geographic corrections.',
      '- All ten “give me one name” cases return three names; two also search the wrong geographic scope.',
      '- The five winery-location follow-ups fail. The runner supplies history to the model as facts but does not seed the lookup state; these failures therefore include a harness limitation and do not establish production conversation-memory failure.',
      '', '## Interpretation limits','',
      'This is an app-level evaluation against the bundled directory, not external geographic truth. Only seven answers were model-written: two clarifications passed, five location follow-ups failed. The other 193 answers were produced by app code. The KOTLIN_LOOKUP_REFUSAL label is misleading here: many such answers are correct deterministic locations rather than refusals.',
      '', 'The 20 browser checks exercise the directory lookup method, not screen interactions. Strict grading counts a wrong advertised country total, extra requested-name count, invented correction or omitted explicit sub-region answer as a failure. Generic refusal for the deliberately fictional winery is accepted as safe; Napa Valley’s correct US location label is accepted as correcting the France premise.',
      '', 'Every run question and expected record ID list was checked against the authored suite. Individual list names were checked against allowed source rows; all non-list and exceptional answers were semantically reviewed. No code fixes or rerun are included.',
      '', '## Per-case review','']
    for g in grades:
        lines += [f"### {g['id']} — {g['status']}",'',g['question'],'', '**Answer:** '+g['actual_answer'].replace('\n','  \n'),'']
        lines += ['**Assessment:** '+('; '.join(g['reasons']) if g['reasons'] else 'Meets the applicable directory-backed criteria.')]
        if g['warnings']:lines+=['Notes: '+'; '.join(g['warnings'])]
        lines+=['']
    (OUT/'EVALUATION_REPORT.md').write_text('\n'.join(lines))
    print(json.dumps(summary,indent=2))
    print('FAIL IDS',','.join(g['id'] for g in grades if g['status']=='FAIL'))
if __name__=='__main__':main()
