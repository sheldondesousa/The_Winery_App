#!/usr/bin/env python3
"""Replace the placeholder region Other with Unknown, retaining current rows and regenerating changed vectors only."""
import concurrent.futures, hashlib, json, math, shutil, sqlite3, struct, threading
from pathlib import Path
from build_chat_search import MODEL_SHA, documents, fingerprint, render, file_hash
ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'app/src/main/assets'
BACKUP=ROOT/'build/other-region-backup'
REVIEW_COLUMNS=['id','name','winery','country','province','variety','points','review_summary','body','tannin','acidity']

def backup(path):
    target=BACKUP/path.relative_to(ROOT)
    target.parent.mkdir(parents=True,exist_ok=True)
    if not target.exists():shutil.copyfile(path,target)

def sources():
    for relative in ['app/src/main/assets/wine_reviews.db','app/src/main/assets/wine_reviews_chat.db','datasets/derived/wine_reviews_62_grapes_balanced.db']:
        path=ROOT/relative;backup(path)
        with sqlite3.connect(path) as db:
            count=db.execute("SELECT count(*) FROM wine_reviews WHERE lower(trim(province))='other'").fetchone()[0]
            if count:
                db.execute("UPDATE wine_reviews SET province='Unknown' WHERE lower(trim(province))='other'")
                db.execute("INSERT INTO wine_reviews_fts(wine_reviews_fts) VALUES('rebuild')")
            assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
            print(f'{relative}: {count} updated',flush=True)
    path=ASSETS/'grape_profile_kaggle_extracted.json';backup(path)
    rows=json.loads(path.read_text());count=0
    for row in rows:
        if row.get('province','').strip().lower()=='other':row['province']='Unknown';count+=1
    if count:path.write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
    print(f'Regional JSON: {count} updated',flush=True)
    report=ROOT/'datasets/derived/wine_reviews_62_grapes_balanced.selection.json';backup(report)
    meta=json.loads(report.read_text());meta['source_sha256']=file_hash(ASSETS/'wine_reviews.db')
    meta['bytes']=(ROOT/'datasets/derived/wine_reviews_62_grapes_balanced.db').stat().st_size
    meta['size_MB']=round(meta['bytes']/1_000_000,3)
    meta['region_normalization']='Other region placeholders replaced with Unknown; selected wine IDs unchanged.'
    report.write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')

def full_index(model):
    path=ROOT/'build/chat_search-all-sources.db';backup(path)
    db=sqlite3.connect(path);db.row_factory=sqlite3.Row
    old=db.execute("SELECT * FROM chat_search_documents WHERE province_key='other'").fetchall()
    regional={key:(source,meta,text) for typ,key,source,meta,text in documents(ASSETS) if typ=='regional_profile'}
    reviews=sqlite3.connect(ASSETS/'wine_reviews.db');reviews.row_factory=sqlite3.Row
    with db:
        db.execute("UPDATE chat_search_meta SET value='false' WHERE key='complete'")
        for row in old:
            row=dict(row)
            if row['source_type']=='regional_profile':
                parts=json.loads(row['source_record_id']);parts[1]='Unknown'
                key=json.dumps(parts,ensure_ascii=False,separators=(',',':'))
                source,meta,text=regional[key]
                new_id='regional_profile:'+hashlib.sha256(key.encode()).hexdigest()
            elif row['source_type']=='wine_review':
                key=row['source_record_id'];new_id=row['id']
                source=dict(reviews.execute('SELECT '+','.join(REVIEW_COLUMNS)+' FROM wine_reviews WHERE id=?',(key,)).fetchone())
                text='Critic review: opinions about this bottle, not universal grape facts.\n'+render(source)
            else:raise ValueError('Unexpected Other source: '+row['source_type'])
            db.execute('DELETE FROM chat_search_documents WHERE id=?',(row['id'],))
            row.update(id=new_id,source_record_id=key,province=None,province_key=None,search_text=text,
                       content_hash=hashlib.sha256(text.encode()).hexdigest(),source_hash=fingerprint(source),
                       embedding=None,embedding_model=None,embedding_dimensions=None)
            db.execute('INSERT INTO chat_search_documents ('+','.join(row)+') VALUES ('+','.join('?' for _ in row)+')',list(row.values()))
    reviews.close()
    from litert_lm import EmbeddingEngine, Backend
    assert file_hash(model)==MODEL_SHA
    local=threading.local();engines=[];lock=threading.Lock()
    def embed(row):
        if not hasattr(local,'engine'):
            local.engine=EmbeddingEngine(str(model),backend=Backend.GPU(),max_input_length=8192)
            with lock:engines.append(local.engine)
        vector=list(local.engine.compute_embedding('task: search result | text: '+row['search_text'].strip()).embedding)
        assert len(vector)==768 and all(math.isfinite(x) for x in vector)
        norm=math.sqrt(sum(x*x for x in vector));assert norm>0
        return struct.pack('<768f',*(x/norm for x in vector)),MODEL_SHA,row['id']
    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            while True:
                batch=db.execute('SELECT id,search_text FROM chat_search_documents WHERE embedding IS NULL LIMIT 128').fetchall()
                if not batch:break
                results=list(pool.map(embed,batch))
                with db:db.executemany('UPDATE chat_search_documents SET embedding=?,embedding_model=?,embedding_dimensions=768 WHERE id=?',results)
                print('Full vectors remaining:',db.execute('SELECT count(*) FROM chat_search_documents WHERE embedding IS NULL').fetchone()[0],flush=True)
    finally:
        for engine in engines:engine.close()
    with db:
        source_files=json.loads(db.execute("SELECT value FROM chat_search_meta WHERE key='sources'").fetchone()[0])
        for asset in source_files:source_files[asset]=file_hash(ASSETS/asset)
        db.execute("UPDATE chat_search_meta SET value=? WHERE key='sources'",(json.dumps(source_files,sort_keys=True),))
        db.execute("UPDATE chat_search_meta SET value='true' WHERE key='complete'")
    assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
    assert db.execute("SELECT count(*) FROM chat_search_documents WHERE province_key='other'").fetchone()[0]==0
    db.close();print('Full index updated; record count preserved',flush=True)

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--model',type=Path,required=True);a=p.parse_args()
    sources();full_index(a.model)
