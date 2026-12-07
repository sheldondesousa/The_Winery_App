#!/usr/bin/env python3
"""Validate an already-built full index and create its separate phone-install manifest."""
import argparse
import hashlib
import json
from pathlib import Path
import sqlite3
from build_chat_search import MODEL_SHA

FULL_TYPES = {'grape_profile', 'regional_profile', 'production', 'wine_review', 'winery'}
FULL_ASSETS = {'knowledge/grape_profile_internal.jsonl', 'grape_profile_kaggle_extracted.json',
               'knowledge/french_wine_production.json', 'wine_reviews.db', 'knowledge/wineries_directory.csv'}

def checksum(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    return h.hexdigest()

def prepare(index,assets,output):
    with sqlite3.connect(f'file:{index.resolve()}?mode=ro',uri=True) as db:
        meta=dict(db.execute('SELECT key,value FROM chat_search_meta'))
        assert meta['complete']=='true' and meta['model_sha256']==MODEL_SHA and meta['dimensions']=='768'
        counts=dict(db.execute('SELECT source_type,count(*) FROM chat_search_documents GROUP BY source_type'))
        assert set(counts)==FULL_TYPES
        sources=json.loads(meta['sources']);assert set(sources)==FULL_ASSETS
        for asset,expected in sources.items():assert checksum(assets/asset)==expected,f'Stale full index for {asset}'
        assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
        assert db.execute('SELECT count(*) FROM chat_search_documents WHERE embedding IS NULL OR length(embedding)!=3072 OR embedding_model IS NULL OR embedding_model!=? OR embedding_dimensions!=768',(MODEL_SHA,)).fetchone()[0]==0
    manifest=dict(complete=True,sha256=checksum(index),bytes=index.stat().st_size,sources=sources,
                  model_sha256=MODEL_SHA,dimensions=768,source_types=sorted(FULL_TYPES),records=sum(counts.values()))
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps(dict(index=str(index),manifest=str(output),records=manifest['records'],bytes=manifest['bytes'],source_counts=counts),indent=2))

if __name__=='__main__':
    root=Path(__file__).resolve().parents[1]
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--index',type=Path,default=root/'build/chat_search-all-sources.db')
    p.add_argument('--assets',type=Path,default=root/'app/src/main/assets')
    p.add_argument('--output',type=Path,default=root/'build/chat_search_full_manifest.json')
    a=p.parse_args();prepare(a.index,a.assets,a.output)
