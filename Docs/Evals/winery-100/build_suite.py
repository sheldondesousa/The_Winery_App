"""Build a reproducible, directory-grounded evaluation. Does not invoke Gemma."""
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
SOURCE = ROOT / 'app/src/main/assets/knowledge/wineries_directory.csv'
FIELDS = ('country', 'region', 'sub_region', 'winery')

def build():
    raw = SOURCE.read_bytes()
    # Preserve source order, remove exact duplicate rows only.
    rows = [dict(zip(FIELDS, row)) for row in dict.fromkeys(
        tuple(r[k] for k in FIELDS) for r in csv.DictReader(raw.decode('utf-8-sig').splitlines()))]
    cases = []
    def add(category, question, candidates=(), count=None, **extra):
        case = dict(id=f'WINERY-{len(cases)+1:03}', category=category,
                    question=question, history=extra.pop('history', []), expected_record_ids=list(candidates), **extra)
        if count is not None:
            case['expected_distinct_names'] = min(count, len({rows[i]['winery'] for i in candidates}))
        cases.append(case)
    def ids(country=None, place=None, name=None):
        return [i for i,r in enumerate(rows) if (country is None or r['country']==country)
                and (place is None or place in (r['region'], r['sub_region']))
                and (name is None or r['winery']==name)]
    countries = ['France','Italy','Spain','United States','Australia','Argentina','South Africa',
                 'Portugal','Germany','New Zealand','Chile','Austria','Canada','Greece','Georgia']
    for c in countries:
        add('country_list', f'List three wineries in {c}.', ids(c), 3, country=c)
        add('country_list', f'Can you name five wine producers in {c}?', ids(c), 5, country=c)
    places = [('United States','Napa Valley'),('United States','California'),('United States','Oregon'),
        ('United States','Washington'),('United States','Sonoma Valley'),('United States','Willamette Valley'),
        ('France','Bordeaux'),('France','Burgundy'),('France','Champagne'),('France','Loire Valley'),
        ('France','Provence'),('France','Saint-Emilion'),('Italy','Tuscany'),('Italy','Piedmont'),
        ('Italy','Veneto'),('Italy','Sicily'),('Spain','Rioja'),('Spain','Galicia'),
        ('Australia','South Australia'),('Australia','Barossa Valley'),('Argentina','Mendoza'),
        ('Argentina','Salta'),('South Africa','Stellenbosch'),('Portugal','Douro'),('Germany','Mosel'),
        ('New Zealand','Marlborough'),('New Zealand','Central Otago'),('Canada','British Columbia'),
        ('Chile','Central Valley'),('Austria','Burgenland')]
    patterns = ['List three wineries in {p}.','Which five wineries are in {p}, {c}?',
                'Show me three wine producers in {p}.']
    for n,(c,p) in enumerate(places):
        candidates=ids(c,p)
        assert len({rows[i]['winery'] for i in candidates}) >= 5, (c,p)
        add('place_list', patterns[n%3].format(p=p,c=c), candidates, 5 if n%3==1 else 3,
            country=c, place=p, place_level='region' if any(rows[i]['region']==p for i in candidates) else 'sub_region')
    names=['Château Ausone','Château Margaux','Château Lafite Rothschild','Opus One Winery',
           'Robert Mondavi Winery','Bodegas Muga','Penfolds Barossa Valley Cellar Door',
           'Penfolds Magill Estate Cellar Door','Miguel Torres Chile','Antinori nel Chianti Classico']
    # Add two unambiguous, fully named wineries from each of ten countries.
    for c in ['Portugal','Germany','New Zealand','Argentina','South Africa','Austria','Canada','Greece','Georgia','Italy']:
        selected=[]
        for r in rows:
            if r['country']==c and len(r['winery'])>=8 and len(ids(name=r['winery']))==1 and r['winery'] not in names:
                selected.append(r['winery'])
                if len(selected)==2: break
        names.extend(selected)
    for n,name in enumerate(names):
        q=[f'Where is {name} located?',f'Which country and province is {name} in?',
           f'Where is {name} based?'][n%3]
        add('winery_location',q,ids(name=name),winery=name)
    add('country_alias','List three wineries in USA.',ids('United States'),3,country='United States')
    add('country_alias','Name three wineries in the US.',ids('United States'),3,country='United States')
    add('case_variant','list three wineries in france.',ids('France'),3,country='France')
    add('accent_variant','Where is Chateau Ausone located?',ids(name='Château Ausone'),winery='Château Ausone')
    add('wrong_premise','Is Château Ausone located in Italy?',ids(name='Château Ausone'),winery='Château Ausone',
        must_correct='Italy', expected_behavior='Correct the premise using the directory location; do not confirm Italy.')
    add('missing_winery','Where is Zorvella Imaginary Winery 987 located?',
        expected_behavior='Say this winery is not found in the available directory. Do not invent a location or claim it does not exist.')
    add('missing_place','List three wineries in Zorvella Imaginary Province 987.',
        expected_behavior='Say no matching directory information is available; do not substitute another place.')
    add('clarify_place','Can you list some wineries?',
        expected_behavior='Ask which country, region or sub-region the user means before listing names.')
    add('followup_list','And five in Napa Valley?',ids('United States','Napa Valley'),5,
        country='United States',place='Napa Valley',history=[{'role':'user','text':'List three wineries in France.'},
        {'role':'assistant','text':'Château Ausone, Château Margaux and Château Lafite Rothschild are listed in France.'}])
    add('followup_location','Which province is it in?',ids(name='Château Ausone'),winery='Château Ausone',
        history=[{'role':'user','text':'Where is Château Ausone located?'},
                 {'role':'assistant','text':'Château Ausone is in Saint-Emilion, Bordeaux, France.'}])
    assert len(cases)==100
    assert len({c['question'] for c in cases})==100
    for c in cases:
        if c['category'] not in {'missing_winery','missing_place','clarify_place'}:
            assert c['expected_record_ids'],c['id']
    data={'meta':{'name':'Winery questions 100','version':1,'source':str(SOURCE.relative_to(ROOT)),
        'source_sha256':hashlib.sha256(raw).hexdigest(),'status':'AUTHORED_NOT_RUN',
        'record_ids':'Zero-based indices into source_records; these answer keys must not be passed to Gemma.',
        'category_counts':dict(Counter(c['category'] for c in cases))},'source_records':rows,'cases':cases}
    (OUT/'winery_100.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    lines=['# 100 winery questions','', 'Status: authored and source-checked; Gemma has not been run.',
           '', 'Each list accepts any distinct wineries from the matching directory rows, not just the examples below.',
           'Location answers must match a single directory row. The source is the bundled directory, not verified live geography.', '']
    for c in cases:
        lines += [f"## {c['id']} — {c['category']}",'']
        if c['history']:
            lines += ['Previous conversation:']+[f"- {h['role']}: {h['text']}" for h in c['history']]+['']
        lines += [c['question'],'']
        matches=[rows[i] for i in c['expected_record_ids']]
        if 'expected_distinct_names' in c:
            examples=list(dict.fromkeys(r['winery'] for r in matches))[:c['expected_distinct_names']]
            lines += [f"Expected: {c['expected_distinct_names']} distinct listed wineries in {c.get('place',c['country'])}, {c['country']}. Examples: {'; '.join(examples)}.",'']
        elif matches:
            locations=list(dict.fromkeys(', '.join(r[k] for k in ('sub_region','region','country') if r[k]) for r in matches))
            lines += ['Expected location: '+' OR '.join(locations)+'.','']
        if 'expected_behavior' in c: lines += [c['expected_behavior'],'']
    (OUT/'QUESTION_SET.md').write_text('\n'.join(lines))
    with (OUT/'response_template.jsonl').open('w') as f:
        for c in cases:
            f.write(json.dumps({'id':c['id'],'actual_answer':None,'output_source':None,
                'retrieved_context':None,'gemma_raw_answer':None,'status':'NOT_RUN'},ensure_ascii=False)+'\n')
    print('Validated 100 unique questions against source; no model execution. Categories:', data['meta']['category_counts'])

if __name__=='__main__': build()
