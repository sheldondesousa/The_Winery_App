#!/usr/bin/env python3
"""Create an independent 62-grape review subset. Never modify the app's source database."""
import argparse
from collections import defaultdict, Counter
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import unicodedata

SEED = 'wine-country-region-score-balance-v1'


def normalized(value):
    return re.sub('[^a-z0-9]+', ' ', ''.join(c for c in unicodedata.normalize('NFD', value.lower())
                   if unicodedata.category(c) != 'Mn')).strip()


def checksum(path):
    digest = hashlib.sha256()
    with path.open('rb') as handle:
        for block in iter(lambda: handle.read(1024*1024), b''): digest.update(block)
    return digest.hexdigest()


def priority(scope, key):
    return hashlib.sha256(json.dumps([SEED, scope, key], ensure_ascii=False, sort_keys=True).encode()).digest()


def fair_allocations(capacities, budget, scope):
    """Equal rounds, redistributing a depleted group's unused allowance to the others."""
    allocation = {key: 0 for key in capacities}
    remaining = min(budget, sum(capacities.values()))
    order = sorted(capacities, key=lambda key: priority(scope, key))
    while remaining:
        for key in order:
            if allocation[key] < capacities[key]:
                allocation[key] += 1
                remaining -= 1
                if not remaining: break
    return allocation


def score_thresholds(rows):
    # Per-grape terciles, preserving equal-score ties rather than arbitrarily calling
    # two equally rated wines 'high' and 'low'. Some regions may lack a score band.
    points = sorted(row['points'] for row in rows)
    return points[(len(points)-1)//3], points[(2*(len(points)-1))//3]


def score_band(points, cutoffs):
    return 'low' if points <= cutoffs[0] else 'medium' if points <= cutoffs[1] else 'high'


def select_grape(grape, rows, cap):
    groups = defaultdict(list)
    for row in rows: groups[(row['country'], row['province'])].append(row)
    budget = min(cap, len(rows))
    if len(groups) > budget:
        raise ValueError(f'{grape}: {len(groups)} country/region groups cannot all fit a budget of {budget}')
    quotas = fair_allocations({key:len(value) for key,value in groups.items()}, budget, ['geography',grape])
    cutoffs = score_thresholds(rows)
    selected = []
    details = []
    for key, pool in sorted(groups.items(), key=lambda item: priority(grape,item[0])):
        bands = defaultdict(list)
        for row in pool: bands[score_band(row['points'],cutoffs)].append(row)
        band_quotas = fair_allocations({band:len(bands[band]) for band in ('low','medium','high')}, quotas[key], [grape,key,'scores'])
        for band,n in band_quotas.items():
            selected.extend(sorted(bands[band],key=lambda row:priority([grape,key,band],row['id']))[:n])
        details.append(dict(country=key[0],region=key[1],available=len(pool),selected=quotas[key],
                            available_by_score={band:len(bands[band]) for band in ('low','medium','high')},
                            selected_by_score=band_quotas))
    assert len(selected) == budget
    assert {(r['country'],r['province']) for r in selected} == set(groups)
    assert len({r['id'] for r in selected}) == budget
    return selected, dict(grape=grape,available=len(rows),selected=budget,
                         score_bands=dict(low_up_to=cutoffs[0],medium_up_to=cutoffs[1],high_above=cutoffs[1]),
                         countries=len({key[0] for key in groups}),country_region_groups=len(groups),groups=details)


def build(source, profiles, output, cap=1000):
    if source.resolve() == output.resolve(): raise ValueError('Output must be a separate database')
    original_hash = checksum(source)
    con = sqlite3.connect(f'file:{source.resolve()}?mode=ro',uri=True); con.row_factory=sqlite3.Row
    names = {normalized(json.loads(line)['grape']) for line in profiles.read_text().splitlines() if line.strip()}
    rows_by_grape = defaultdict(list)
    for row in con.execute('SELECT * FROM wine_reviews ORDER BY id'):
        if normalized(row['variety']) in names: rows_by_grape[row['variety']].append(dict(row))
    if len(rows_by_grape) != 62: raise ValueError(f'Expected 62 direct variety matches, found {len(rows_by_grape)}')
    selections=[]; summaries=[]
    for grape,rows in sorted(rows_by_grape.items()):
        chosen,summary=select_grape(grape,rows,cap); selections.extend(chosen);summaries.append(summary)
    output.parent.mkdir(parents=True,exist_ok=True)
    temporary=output.with_suffix('.building')
    if temporary.exists(): temporary.unlink()
    db=sqlite3.connect(temporary)
    try:
        table_sql=con.execute("SELECT sql FROM sqlite_master WHERE name='wine_reviews'").fetchone()[0]
        db.execute(table_sql)
        columns=list(selections[0])
        db.executemany('INSERT INTO wine_reviews ('+','.join(columns)+') VALUES ('+','.join('?' for _ in columns)+')',
                       [[row[column] for column in columns] for row in sorted(selections,key=lambda row:row['id'])])
        for row in con.execute("SELECT sql FROM sqlite_master WHERE type='index' AND tbl_name='wine_reviews' AND sql IS NOT NULL"):
            db.execute(row[0])
        db.execute(con.execute("SELECT sql FROM sqlite_master WHERE name='wine_reviews_fts'").fetchone()[0])
        db.execute("INSERT INTO wine_reviews_fts(wine_reviews_fts) VALUES('rebuild')")
        db.execute("INSERT INTO wine_reviews_fts(wine_reviews_fts,rank) VALUES('integrity-check',1)")
        db.commit();db.execute('VACUUM')
        assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
        assert db.execute('SELECT count(*) FROM wine_reviews').fetchone()[0]==len(selections)
        assert db.execute('SELECT max(n) FROM (SELECT count(*) n FROM wine_reviews GROUP BY variety)').fetchone()[0]<=cap
        db.close();con.close()
        assert checksum(source)==original_hash, 'Source database changed during generation'
        temporary.replace(output)
    except BaseException:
        db.close();con.close()
        if temporary.exists():temporary.unlink()
        raise
    report=dict(source=str(source),source_sha256=original_hash,output=str(output),bytes=output.stat().st_size,
                size_MB=round(output.stat().st_size/1e6,3),seed=SEED,selection='62 direct normalized-name matches; aliases not combined',
                cap_per_grape=cap,records=len(selections),grapes=len(summaries),
                rules='Equal country/province allocations first; redistribute unused places equally. Within each place, equal available score-band allocations using per-grape score terciles; keep score ties together. Deterministic hash selection within bands.',
                score_distribution=dict(Counter(score_band(row['points'],
                    next((s['score_bands']['low_up_to'],s['score_bands']['medium_up_to']) for s in summaries if s['grape']==row['variety'])) for row in selections)),
                per_grape=summaries)
    output.with_suffix('.selection.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({key:report[key] for key in ['output','bytes','size_MB','records','grapes']},indent=2))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    root=Path(__file__).resolve().parents[1]
    parser.add_argument('--source',type=Path,default=root/'app/src/main/assets/wine_reviews.db')
    parser.add_argument('--profiles',type=Path,default=root/'app/src/main/assets/knowledge/grape_profile_internal.jsonl')
    parser.add_argument('--output',type=Path,default=root/'datasets/derived/wine_reviews_62_grapes_balanced.db')
    args=parser.parse_args();build(args.source,args.profiles,args.output)
