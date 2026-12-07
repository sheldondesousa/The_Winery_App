#!/usr/bin/env python3
"""Reject incomplete, corrupt, or stale precomputed Chat search assets before packaging."""
import argparse
import hashlib
import json
import sqlite3
from pathlib import Path


def sha256(path):
    digest = hashlib.sha256()
    with path.open('rb') as handle:
        for data in iter(lambda: handle.read(1024 * 1024), b''): digest.update(data)
    return digest.hexdigest()


def verify(root, allow_missing=False):
    index = root / 'chat_search.db'; manifest_path = root / 'chat_search_manifest.json'
    if not index.exists() and not manifest_path.exists() and allow_missing:
        print('Chat search asset not built; debug Chat uses existing matching.'); return
    manifest = json.loads(manifest_path.read_text())
    assert manifest['complete'] is True, 'Chat search build is incomplete'
    assert index.stat().st_size == manifest['bytes'] and sha256(index) == manifest['sha256'], 'Chat search asset checksum mismatch'
    from build_chat_search import ASSETS, MODEL_SHA, RENDERER_VERSION, SOURCE_TYPES
    assert set(manifest['sources']) == set(ASSETS), 'Missing source checksum'
    assert set(manifest['source_types']) == set(SOURCE_TYPES), 'Unexpected semantic source group'
    assert manifest['model_sha256'] == MODEL_SHA and manifest['dimensions'] == 768, 'Embedding model mismatch'
    for asset, expected in manifest['sources'].items():
        assert sha256(root / asset) == expected, f'Stale Chat search asset: {asset}'
    with sqlite3.connect(f'file:{index}?mode=ro', uri=True) as db:
        assert db.execute('PRAGMA integrity_check').fetchone()[0] == 'ok'
        metadata = dict(db.execute('SELECT key,value FROM chat_search_meta'))
        assert set(json.loads(metadata['source_types'])) == set(SOURCE_TYPES)
        assert {row[0] for row in db.execute('SELECT DISTINCT source_type FROM chat_search_documents')} <= set(SOURCE_TYPES), 'Excluded semantic sources are present'
        assert metadata['renderer_version'] == RENDERER_VERSION, 'Chat search renderer changed; rebuild the asset'
        assert metadata['complete'] == 'true' and metadata['model_sha256'] == MODEL_SHA
        assert json.loads(metadata['sources']) == manifest['sources']
        total, invalid = db.execute('''SELECT count(*),sum(CASE WHEN embedding IS NULL OR length(embedding)!=3072
            OR embedding_dimensions IS NULL OR embedding_dimensions!=768 OR embedding_model IS NULL OR embedding_model!=? THEN 1 ELSE 0 END) FROM chat_search_documents''', (MODEL_SHA,)).fetchone()
        assert total > 0 and total == manifest['records'] and not invalid, 'Missing or incompatible embeddings'
    print(f'Verified {total} precomputed Chat embeddings and all source versions.')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--assets', type=Path, default=Path(__file__).resolve().parents[1] / 'app/src/main/assets')
    parser.add_argument('--allow-missing', action='store_true')
    args = parser.parse_args()
    verify(args.assets, args.allow_missing)
