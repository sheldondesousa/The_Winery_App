#!/usr/bin/env python3
"""Build Chat's immutable semantic SQLite asset off-device; resume .building after interruption."""
import argparse
import hashlib
import json
import math
import sqlite3
import struct
import time
import concurrent.futures
import threading
import shutil
from decimal import Decimal
from pathlib import Path

RENDERER_VERSION = '2'
MODEL_SHA = '2d079ee2f6f066b1f368e8d7c819f55214eaef1d0513b312321901f30ab286fb'
SOURCE_TYPES = ('grape_profile', 'regional_profile', 'production')
ASSETS = ['knowledge/grape_profile_internal.jsonl', 'grape_profile_kaggle_extracted.json',
          'knowledge/french_wine_production.json']
SCHEMA = '''
CREATE TABLE IF NOT EXISTS chat_search_documents (
 id TEXT PRIMARY KEY, source_type TEXT NOT NULL, source_record_id TEXT NOT NULL,
 wine_name TEXT, winery TEXT, grape TEXT, country TEXT, province TEXT, sub_region TEXT, rating INTEGER,
 grape_key TEXT, country_key TEXT, province_key TEXT, sub_region_key TEXT,
 search_text TEXT NOT NULL, content_hash TEXT NOT NULL, source_hash TEXT NOT NULL,
 embedding BLOB, embedding_model TEXT, embedding_dimensions INTEGER,
 UNIQUE(source_type,source_record_id),
 CHECK(rating IS NULL OR rating BETWEEN 0 AND 100),
 CHECK(embedding IS NULL OR (length(embedding)=3072 AND embedding_dimensions=768)));
CREATE TABLE IF NOT EXISTS chat_search_meta (key TEXT PRIMARY KEY,value TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS chat_search_filters ON chat_search_documents(country_key,grape_key,rating);
CREATE INDEX IF NOT EXISTS chat_search_province ON chat_search_documents(province_key);
CREATE INDEX IF NOT EXISTS chat_search_sub_region ON chat_search_documents(sub_region_key);
'''


def file_hash(path):
    with path.open('rb') as handle:
        return hashlib.file_digest(handle, 'sha256').hexdigest()


def fingerprint(value):
    """Language-independent recursive hash, shared with ChatSourceFingerprint.kt."""
    digest = hashlib.sha256()
    def token(text):
        data = text.encode('utf-8'); digest.update(str(len(data)).encode() + b':' + data)
    def visit(item):
        if item is None: token('null')
        elif isinstance(item, bool): token('bool'); token(str(item).lower())
        elif isinstance(item, (int, float)):
            token('number'); token(format(Decimal(str(item)).normalize(), 'f'))
        elif isinstance(item, str): token('string'); token(item)
        elif isinstance(item, dict):
            token('object'); token(str(len(item)))
            for key in sorted(item): token(key); visit(item[key])
        elif isinstance(item, list):
            token('array'); token(str(len(item)))
            for entry in item: visit(entry)
        else: raise TypeError(type(item))
    visit(value)
    return digest.hexdigest()


def normalized(text):
    import re, unicodedata
    return re.sub(r'\s+', ' ', re.sub('[^a-z0-9 ]', ' ', ''.join(
        c for c in unicodedata.normalize('NFD', text.lower()) if unicodedata.category(c) != 'Mn'))).strip()


def known(value):
    return value is not None and str(value).strip().lower() not in ('', 'unknown', 'null', '-')


def render(row):
    return '\n'.join(f'{key.replace("_", " ")}: {value if not isinstance(value, (list, dict)) else json.dumps(value, ensure_ascii=False)}'
                     for key, value in row.items() if known(value) and key not in ('rag_text', 'tannin_original'))


def documents(root):
    for line in (root / ASSETS[0]).read_text().splitlines():
        if line.strip():
            row = json.loads(line)
            yield 'grape_profile', row['grape'], row, dict(grape=row['grape']), 'Curated general grape profile.\n' + render(row)
    for row in json.loads((root / ASSETS[1]).read_text()):
        key = json.dumps([row.get(k) for k in ('country', 'province', 'variety')], ensure_ascii=False, separators=(',', ':'))
        yield 'regional_profile', key, row, dict(grape=row.get('variety'), country=row.get('country'), province=row.get('province')), "Wine enthusiasts' descriptions, not established facts.\n" + render(row)
    production = json.loads((root / ASSETS[2]).read_text())
    for grape in production['grapes']:
        paths = {}
        def walk(node, path):
            path = path + [node['name']]; paths[node['name']] = path
            for child in node.get('children', []): walk(child, path)
        walk(grape['places'], [])
        for record in grape['records']:
            source = dict(country=production['country'], grape=grape['name'], record=record)
            path = paths.get(record['place'], [])
            metadata = dict(grape=grape['name'], country=production['country'],
                            province=path[1] if len(path) > 1 else None, sub_region=path[2] if len(path) > 2 else None)
            yield 'production', record['id'], source, metadata, 'Production facts for this grape and place only; these are the steps explicitly recorded here.\n' + render(source)


def seed(db, root):
    version = json.dumps({asset: file_hash(root / asset) for asset in ASSETS}, sort_keys=True)
    previous = db.execute("SELECT value FROM chat_search_meta WHERE key='sources'").fetchone()
    renderer = db.execute("SELECT value FROM chat_search_meta WHERE key='renderer_version'").fetchone()
    previous_model = db.execute("SELECT value FROM chat_search_meta WHERE key='model_sha256'").fetchone()
    if previous and previous[0] == version and renderer and renderer[0] == RENDERER_VERSION and previous_model and previous_model[0] == MODEL_SHA: return
    # Only unfinished builder output is rebuilt; the last published database stays intact.
    with db:
        db.execute('CREATE TEMP TABLE IF NOT EXISTS seen_ids(id TEXT PRIMARY KEY)')
        db.execute('DELETE FROM seen_ids')
        for source_type, key, source, meta, text in documents(root):
            identifier = source_type + ':' + (key if source_type in ('wine_review', 'grape_profile', 'production') else hashlib.sha256(key.encode()).hexdigest())
            fields = dict(id=identifier, source_type=source_type, source_record_id=key, search_text=text,
                          source_hash=fingerprint(source), content_hash=hashlib.sha256(text.encode()).hexdigest())
            for field in ['wine_name', 'winery', 'grape', 'country', 'province', 'sub_region', 'rating']:
                value = meta.get(field); fields[field] = value if known(value) else None
            for field in ['grape', 'country', 'province', 'sub_region']:
                fields[field + '_key'] = normalized(fields[field]) if fields[field] else None
            updates = ','.join(f'{key}=excluded.{key}' for key in fields if key != 'id')
            for key in ['embedding', 'embedding_model', 'embedding_dimensions']:
                updates += f", {key}=CASE WHEN chat_search_documents.content_hash=excluded.content_hash AND chat_search_documents.embedding_model='{MODEL_SHA}' THEN chat_search_documents.{key} ELSE NULL END"
            db.execute('INSERT INTO chat_search_documents (' + ','.join(fields) + ') VALUES (' + ','.join('?' for _ in fields) + ') ON CONFLICT(id) DO UPDATE SET ' + updates, list(fields.values()))
            db.execute('INSERT OR IGNORE INTO seen_ids VALUES (?)', (identifier,))
        db.execute('DELETE FROM chat_search_documents WHERE id NOT IN (SELECT id FROM seen_ids)')
        for key, value in dict(sources=version, schema_version='1', renderer_version=RENDERER_VERSION, model_sha256=MODEL_SHA,
                               dimensions='768', source_types=json.dumps(SOURCE_TYPES), document_prefix='task: search result | text:', complete='false').items():
            db.execute('INSERT OR REPLACE INTO chat_search_meta VALUES (?,?)', (key, value))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--assets', type=Path, default=Path(__file__).resolve().parents[1] / 'app/src/main/assets')
    parser.add_argument('--output', type=Path)
    parser.add_argument('--model', type=Path)
    parser.add_argument('--workers', type=int, default=4)
    parser.add_argument('--backend', choices=['cpu', 'gpu'], default='gpu')
    parser.add_argument('--catalog-only', action='store_true', help='Prepare .building only; never publish missing embeddings')
    parser.add_argument('--limit', type=int, help='Process a bounded batch for verification; never publish until complete')
    args = parser.parse_args()
    output = args.output or args.assets / 'chat_search.db'
    working = output.with_suffix(output.suffix + '.building') if args.output else Path(__file__).resolve().parents[1] / 'build/chat_search.db.building'
    working.parent.mkdir(parents=True, exist_ok=True)
    if not working.exists() and output.exists(): shutil.copyfile(output, working)
    db = sqlite3.connect(working); db.executescript(SCHEMA)
    seed(db, args.assets)
    total = db.execute('SELECT count(*) FROM chat_search_documents').fetchone()[0]
    print(f'Catalogue: {total} source records', flush=True)
    if args.catalog_only: return
    if not args.model: parser.error('--model is required to generate embeddings')
    with args.model.open('rb') as handle:
        if hashlib.file_digest(handle, 'sha256').hexdigest() != MODEL_SHA: raise ValueError('Embedding model checksum mismatch')
    from litert_lm import EmbeddingEngine, Backend
    started = time.monotonic(); count = 0
    # Independent model instances permit concurrent GPU work; only the main thread writes SQLite.
    local = threading.local(); engines = []; lock = threading.Lock()
    def embed_row(row):
        if not hasattr(local, 'engine'):
            local.engine = EmbeddingEngine(str(args.model), backend=Backend.GPU() if args.backend == 'gpu' else Backend.CPU(thread_count=2), max_input_length=8192)
            with lock: engines.append(local.engine)
        identifier, text = row
        vector = list(local.engine.compute_embedding('task: search result | text: ' + text.strip()).embedding)
        if len(vector) != 768 or not all(math.isfinite(v) for v in vector) or not any(vector):
            raise ValueError(f'Invalid embedding for {identifier}')
        norm = math.sqrt(sum(v*v for v in vector)); vector = [v/norm for v in vector]
        return struct.pack('<768f', *vector), MODEL_SHA, identifier
    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=max(1,args.workers)) as pool:
            while args.limit is None or count < args.limit:
                batch_size = 256 if args.limit is None else min(256,args.limit-count)
                rows = db.execute('SELECT id,search_text FROM chat_search_documents WHERE embedding IS NULL ORDER BY id LIMIT ?', (batch_size,)).fetchall()
                if not rows: break
                results = list(pool.map(embed_row, rows))
                with db:
                    db.executemany('UPDATE chat_search_documents SET embedding=?,embedding_model=?,embedding_dimensions=768 WHERE id=?', results)
                count += len(rows)
                ready = db.execute('SELECT count(*) FROM chat_search_documents WHERE embedding IS NOT NULL').fetchone()[0]
                print(f'Embedded {ready}/{total}; {count / max(1, time.monotonic()-started):.1f}/second this run', flush=True)
    finally:
        for engine in engines: engine.close()
    missing = db.execute('SELECT count(*) FROM chat_search_documents WHERE embedding IS NULL').fetchone()[0]
    if missing:
        print(f'{missing} remaining; partial work saved, published asset unchanged.', flush=True); return
    with db: db.execute("UPDATE chat_search_meta SET value='true' WHERE key='complete'")
    assert db.execute('PRAGMA integrity_check').fetchone()[0] == 'ok'
    db.execute('VACUUM'); db.close()
    current_sources = {asset: file_hash(args.assets / asset) for asset in ASSETS}
    stored_sources = json.loads(sqlite3.connect(working).execute("SELECT value FROM chat_search_meta WHERE key='sources'").fetchone()[0])
    if current_sources != stored_sources: raise ValueError('Source data changed during generation; resume the build to refresh it')
    working.replace(output)
    manifest = dict(complete=True, sha256=file_hash(output),
                    bytes=output.stat().st_size, sources=json.loads(sqlite3.connect(output).execute("SELECT value FROM chat_search_meta WHERE key='sources'").fetchone()[0]),
                    model_sha256=MODEL_SHA, dimensions=768, source_types=list(SOURCE_TYPES), records=total)
    output.with_name('chat_search_manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print(f'Published {output} ({total} embeddings)', flush=True)

if __name__ == '__main__': main()
