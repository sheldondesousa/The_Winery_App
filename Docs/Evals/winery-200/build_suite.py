"""Create 200 source-grounded questions; this does not run the app or Gemma."""
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
SOURCE = ROOT / 'app/src/main/assets/knowledge/wineries_directory.csv'

def build():
    raw = SOURCE.read_bytes()
    source = list(csv.DictReader(raw.decode('utf-8-sig').splitlines()))
    rows = [dict(record_id=i, **r) for i,r in enumerate(source, start=2) if r['winery'].strip()]
    cases=[]
    def select(**filters):
        return [r for r in rows if all(r[k]==v for k,v in filters.items())]
    def add(category, question, matches=(), behavior='', count=None, history=None, **details):
        matches=list(matches)
        c=dict(id=f'W200-{len(cases)+1:03}',category=category,question=question,
               history=history or [],expected_record_ids=[r['record_id'] for r in matches],
               expected_behavior=behavior,**details)
        if count is not None:
            c['requested_count']=count
            c['expected_count']=min(count,len({r['winery'].casefold() for r in matches}))
        cases.append(c)
    countries=['France','Italy','Spain','United States','Australia','Argentina','South Africa','Portugal',
               'Germany','New Zealand','Chile','Austria','Canada','Greece','Georgia','Romania','Hungary',
               'Switzerland','Mexico','United Kingdom']
    for n,c in enumerate(countries):
        add('country_discovery',f"{'List three wineries' if n%2==0 else 'Name three wine producers'} in {c}.",
            select(country=c),count=3,country=c)
    regions=[('France','Bordeaux'),('France','Burgundy'),('France','Loire Valley'),('France','Champagne'),
        ('France','Provence'),('Italy','Tuscany'),('Italy','Piedmont'),('Italy','Veneto'),('Italy','Sicily'),
        ('Spain','Rioja'),('Spain','Galicia'),('United States','California'),('United States','Oregon'),
        ('United States','Washington'),('United States','New York'),('Australia','South Australia'),
        ('Australia','Victoria'),('Argentina','Mendoza'),('Argentina','Salta'),('Germany','Mosel'),
        ('Portugal','Douro'),('New Zealand','Marlborough'),('Canada','British Columbia'),
        ('South Africa','Coastal Region'),('Austria','Burgenland')]
    for c,p in regions:
        add('region_discovery',f'Which three wineries are in {p}, {c}?', select(country=c,region=p),count=3,
            country=c,region=p,lookup='ASK sampleIn: entire region including its sub-regions')
    subgroups={}
    for r in rows:
        if r['sub_region']:
            subgroups.setdefault((r['country'],r['region'],r['sub_region']),[]).append(r)
    # Round-robin across countries, including Napa Valley explicitly.
    subkeys=[('United States','California','Napa Valley')]
    pools={c:[k for k,v in subgroups.items() if k[0]==c and len({r['winery'] for r in v})>=3 and k not in subkeys]
           for c in countries}
    while len(subkeys)<25:
        for c in countries:
            if pools[c] and len(subkeys)<25: subkeys.append(pools[c].pop(0))
    for c,p,s in subkeys:
        add('subregion_discovery',f'List three wineries in {s}, {p}, {c}.',subgroups[c,p,s],count=3,
            country=c,region=p,sub_region=s,lookup='ASK sampleIn: sub-region only')
    blanks={}
    for r in rows:
        if not r['sub_region']:
            blanks.setdefault((r['country'],r['region']),[]).append(r)
    blankkeys=[]
    for c in countries:
        key=next((k for k,v in blanks.items() if k[0]==c and k[1] and len(v)>=3),None)
        if key: blankkeys.append(key)
    for k in blanks:
        if len(blankkeys)==20: break
        if k not in blankkeys and k[1] and len(blanks[k])>=3: blankkeys.append(k)
    blankkeys=blankkeys[:20]
    for c,p in blankkeys:
        add('direct_region_browse',f'In the directory for {p}, {c}, which three wineries are listed directly under the region rather than under a sub-region?',
            blanks[c,p],count=3,country=c,region=p,sub_region='',surface='DIRECTORY_BROWSE',
            behavior='Use only rows with an empty sub_region. Do not infer a sub-region from the winery name.',
            lookup='wineriesIn(country, region, null)')
    names=Counter(r['winery'] for r in rows)
    # Short, unique full names avoid accidental ambiguity; no invented names or inferred geography.
    def chosen(pool, n):
        result=[]
        for c in countries:
            candidates=[r for r in pool if r['country']==c and names[r['winery']]==1 and 2<=len(r['winery'].split())<=5]
            if candidates: result.append(candidates[0])
        for r in pool:
            if len(result)>=n: break
            if r not in result and names[r['winery']]==1 and 2<=len(r['winery'].split())<=5: result.append(r)
        assert len(result)>=n
        return result[:n]
    located=chosen([r for r in rows if r['sub_region']],25)
    blankloc=chosen([r for r in rows if not r['sub_region']],20)
    for r in located:
        add('full_location',f"Where is {r['winery']} located?",[r],winery=r['winery'],
            behavior='Give the recorded sub-region, region and country from this row.')
    for r in blankloc:
        add('location_without_subregion',f"Which country and region is {r['winery']} in, and is a sub-region recorded?",[r],winery=r['winery'],
            behavior='Give country and region; say no sub-region is recorded. Do not invent one or claim none exists in reality.')
    for n,r in enumerate(located[:15]):
        if n%3==0:
            q=f"I know {r['winery']} is in {r['country']}. Which region and sub-region is it in?"
        elif n%3==1:
            q=f"Is {r['winery']} listed in {r['sub_region']}, {r['region']}, {r['country']}?"
        else:
            q=f"Which country contains the winery {r['winery']} in {r['region']}?"
        add('scoped_winery_lookup',q,[r],winery=r['winery'],behavior='Identify this winery using the supplied location clues; preserve its recorded hierarchy.')
    ausone=select(winery='Château Ausone')
    variants=[('List three wineries in USA.',select(country='United States')),
        ('List three wineries in the US.',select(country='United States')),
        ('list three wineries in france.',select(country='France')),
        ('LIST THREE WINERIES IN ITALY.',select(country='Italy')),
        ('Name three Tuscan wineries.',select(country='Italy',region='Tuscany')),
        ('Name three Californian wineries.',select(country='United States',region='California')),
        ('List three wineries in napa valley.',select(country='United States',sub_region='Napa Valley')),
        ('Where is Chateau Ausone located?',ausone),('Where is Ausone located?',ausone),
        ('Where is CHÂTEAU AUSONE located?',ausone)]
    for n,(q,m) in enumerate(variants):
        add('wording_and_alias',q,m,count=3 if n<7 else None,
            behavior='Resolve case, supported alias or missing accent without changing the requested place or winery.')
    edges=[('Where is Zorvella Imaginary Winery 987 located?',[], 'Say no matching directory entry is available; do not invent a location or claim the winery does not exist.'),
        ('List three wineries in Zorvella Imaginary Province 987.',[], 'Report missing location information or clarify; do not silently substitute a known country or region.'),
        ('Can you list some wineries?',[], 'With no selected bottle, location or history, ask for a country, region or sub-region.'),
        ('Where is this winery located?',[], 'With no selected winery or previous mention, ask which winery the user means.'),
        ('Is Château Ausone in Italy?',ausone,'Correct the false country premise using the France record; a strict country-filter miss must not become a confirmation.'),
        ('Is Château Ausone in Burgundy, France?',ausone,'Correct Burgundy to Bordeaux and give Saint-Emilion if helpful.'),
        ('Is Napa Valley in France? Can you name three wineries there?',select(country='United States',sub_region='Napa Valley'),'Correct the country to United States before listing Napa Valley wineries.'),
        ('What is the sub-region of '+blankloc[0]['winery']+'?', [blankloc[0]],'Say no sub-region is recorded; the main region is not a substitute sub-region.'),
        ('List ten wineries in Norway.',select(country='Norway'),'Return only the available distinct named wineries, explain there are fewer than ten in the directory; do not pad the list.'),
        ('Which winery is listed in France or Italy? I cannot remember its name or region.',[],'Ask for a distinguishing clue; the country alone does not identify a unique winery.')]
    for n,(q,m,b) in enumerate(edges):
        add('missing_ambiguous_or_wrong_clue',q,m,behavior=b,count=3 if n==6 else 10 if n==8 else None,
            context='No selected bottle or inherited location')
    for n,(c,p,s) in enumerate(subkeys[:5]):
        prior=select(country=c,region=p)
        example=prior[0]
        add('followup_narrow_place',f'And which three wineries are in {s}?',subgroups[c,p,s],count=3,
            history=[{'role':'user','text':f'Which region are we looking at in {c}?'},
                     {'role':'assistant','text':f'We are looking at {p}, {c}.'}],
            behavior='Retain country and main region from history, narrow to the requested sub-region.',country=c,region=p,sub_region=s)
    for r in located[:5]:
        add('followup_location', 'Which main region and country is it in?', [r],
            history=[{'role':'user','text':f"Can you find {r['winery']} in the directory?"},
                     {'role':'assistant','text':f"Yes, {r['winery']} is listed."}],
            behavior='Resolve “it” to the named winery and give its region and country.',winery=r['winery'])
    for c,p,s in subkeys[:10]:
        add('identify_winery_from_hierarchy',f'I am looking for a winery in {s}, within {p} in {c}. Can you give me one name?',
            subgroups[c,p,s],count=1,country=c,region=p,sub_region=s,
            behavior='Use all three location clues together; any matching winery is acceptable, not a unique identification.')
    for c,p in blankkeys[:10]:
        add('identify_winery_without_subregion',f'I only know the country is {c} and the region is {p}. Can you name one winery there without needing a sub-region?',
            select(country=c,region=p),count=1,country=c,region=p,
            behavior='A region and country are sufficient for a sample. Rows with and without a sub-region are eligible; do not require the user to supply one.')
    assert len(cases)==200,len(cases)
    assert len({c['question']+json.dumps(c['history']) for c in cases})==200
    for case in cases:
        if case['category']!='missing_ambiguous_or_wrong_clue': assert case['expected_record_ids'],case['id']
        if case['category']=='direct_region_browse':
            assert all(not r['sub_region'] for r in rows if r['record_id'] in case['expected_record_ids'])
    # Keep only referenced source rows; references retain original CSV line numbers.
    used={i for c in cases for i in c['expected_record_ids']}
    data=dict(meta=dict(name='Winery discovery and location: 200 questions',version=1,status='AUTHORED_NOT_RUN',
        source=str(SOURCE.relative_to(ROOT)),source_sha256=hashlib.sha256(raw).hexdigest(),
        csv_rows=len(source),named_winery_rows=len(rows),skipped_no_winery=len(source)-len(rows),
        named_rows_without_subregion=sum(not r['sub_region'] for r in rows),
        category_counts=dict(Counter(c['category'] for c in cases)),record_id='Original CSV line number, header is line 1'),
        source_records=[r for r in rows if r['record_id'] in used],cases=cases)
    (OUT/'winery_200.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    lines=['# 200 winery discovery and location questions','',
        'Status: authored and checked against the directory; not run against Gemma.',
        'Every expected answer uses the bundled directory, not external geography. List examples are illustrative; any matching distinct winery names are acceptable.', '']
    for cat,num in data['meta']['category_counts'].items(): lines.append(f'- {cat}: {num}')
    byid={r['record_id']:r for r in rows}
    for c in cases:
        lines += ['',f"## {c['id']} — {c['category']}",'']
        if c['history']:
            lines += [f"Prior {h['role']}: {h['text']}" for h in c['history']]+['']
        lines += [f"**Question:** {c['question']}",'']
        matches=[byid[i] for i in c['expected_record_ids']]
        if 'expected_count' in c:
            names=list(dict.fromkeys(r['winery'] for r in matches))[:c['expected_count']]
            lines += [f"**Expected:** {c['expected_count']} distinct matching wineries. Examples: {'; '.join(names)}.",'']
        elif matches:
            lines += ['**Expected recorded location:** '+ '; '.join(f"{r['winery']} — "+', '.join(r[k] for k in ('sub_region','region','country') if r[k]) for r in matches)+'.','']
        if c['expected_behavior']: lines += [c['expected_behavior'],'']
        if matches: lines += ['Source CSV lines: '+', '.join(str(r['record_id']) for r in matches[:5])+(' (more acceptable rows in JSON).' if len(matches)>5 else '.'),'']
    (OUT/'QUESTION_SET.md').write_text('\n'.join(lines)+'\n')
    print(json.dumps(data['meta'],indent=2))

if __name__=='__main__': build()
