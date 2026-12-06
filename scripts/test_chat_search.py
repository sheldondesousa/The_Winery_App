import json
import sqlite3
import struct
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from build_chat_search import SCHEMA, ASSETS, MODEL_SHA, SOURCE_TYPES, fingerprint, normalized, known, seed
from verify_chat_search import sha256, verify

class ChatSearchBuildTest(unittest.TestCase):
    def test_fingerprint_has_shared_android_fixture_and_detects_source_changes(self):
        row = {'é':'Chablis 🍷','number':92,'float':0.93,'missing':None,'nested':[True,'<x/>',{'b':2,'a':'value'}]}
        self.assertEqual('0a12aee5cb94ee5d62a349799bab284890402ec2aac4d1e507861a5fba9ea42f', fingerprint(row))
        changed = dict(row, number=91)
        self.assertNotEqual(fingerprint(row), fingerprint(changed))
    def test_known_values_preserve_zero_tannin_and_not_applicable(self):
        self.assertTrue(known('None'))
        self.assertTrue(known('Not applicable'))
        self.assertFalse(known('Unknown'))
        self.assertEqual('saint emilion', normalized('Saint-Émilion'))
    def test_incremental_rebuild_preserves_unchanged_vectors_and_invalidates_changed_ones(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for asset in ASSETS:
                file = root / asset; file.parent.mkdir(parents=True,exist_ok=True); file.write_text('source')
            db = sqlite3.connect(':memory:'); db.executescript(SCHEMA)
            rows = [('grape_profile','Chardonnay',{'grape':'Chardonnay'}, {'grape':'Chardonnay'},'Crisp')]
            with patch('build_chat_search.documents',return_value=iter(rows)): seed(db,root)
            vector = struct.pack('<768f',1,*([0]*767))
            db.execute('UPDATE chat_search_documents SET embedding=?,embedding_model=?,embedding_dimensions=768',(vector,MODEL_SHA));db.commit()
            # An unrelated asset change must not regenerate this record's identical text.
            (root / ASSETS[-1]).write_text('source changed')
            with patch('build_chat_search.documents',return_value=iter(rows)): seed(db,root)
            self.assertEqual(vector,db.execute('SELECT embedding FROM chat_search_documents').fetchone()[0])
            with patch('build_chat_search.MODEL_SHA','different-model'), patch('build_chat_search.documents',return_value=iter(rows)):
                seed(db,root)
            self.assertIsNone(db.execute('SELECT embedding FROM chat_search_documents').fetchone()[0])
            with patch('build_chat_search.documents',return_value=iter(rows)): seed(db,root)
            db.execute('UPDATE chat_search_documents SET embedding=?,embedding_model=?,embedding_dimensions=768',(vector,MODEL_SHA));db.commit()
            (root / ASSETS[-1]).write_text('changed again')
            changed = [('grape_profile','Chardonnay',{'grape':'Chardonnay'}, {'grape':'Chardonnay'},'Creamy')]
            with patch('build_chat_search.documents',return_value=iter(changed)): seed(db,root)
            self.assertIsNone(db.execute('SELECT embedding FROM chat_search_documents').fetchone()[0])
            (root / ASSETS[-1]).write_text('deleted')
            with patch('build_chat_search.documents',return_value=iter([])): seed(db,root)
            self.assertEqual(0,db.execute('SELECT count(*) FROM chat_search_documents').fetchone()[0])
    def test_verifier_rejects_stale_sources_and_incompatible_vectors(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for asset in ASSETS:
                file = root / asset; file.parent.mkdir(parents=True,exist_ok=True); file.write_text('source')
            index = root / 'chat_search.db'
            db = sqlite3.connect(index); db.executescript(SCHEMA)
            rows = [('grape_profile','Chardonnay',{'grape':'Chardonnay'}, {'grape':'Chardonnay'},'Crisp')]
            with patch('build_chat_search.documents',return_value=iter(rows)): seed(db,root)
            vector = struct.pack('<768f',1,*([0]*767))
            db.execute('UPDATE chat_search_documents SET embedding=?,embedding_model=?,embedding_dimensions=768',(vector,MODEL_SHA))
            db.execute("UPDATE chat_search_meta SET value='true' WHERE key='complete'")
            db.commit(); db.close()
            manifest = dict(complete=True,sha256=sha256(index),bytes=index.stat().st_size,
                            sources={asset:sha256(root/asset) for asset in ASSETS},model_sha256=MODEL_SHA,dimensions=768,source_types=list(SOURCE_TYPES),records=1)
            manifest_path = root / 'chat_search_manifest.json'
            manifest_path.write_text(json.dumps(manifest)); verify(root)
            (root / ASSETS[0]).write_text('changed source')
            with self.assertRaisesRegex(AssertionError,'Stale'): verify(root)
            (root / ASSETS[0]).write_text('source')
            db = sqlite3.connect(index); db.execute('UPDATE chat_search_documents SET embedding_model=NULL'); db.commit(); db.close()
            manifest.update(sha256=sha256(index),bytes=index.stat().st_size)
            manifest_path.write_text(json.dumps(manifest))
            with self.assertRaisesRegex(AssertionError,'Missing or incompatible'): verify(root)

    def test_verifier_rejects_missing_assets_for_release(self):
        with tempfile.TemporaryDirectory() as directory:
            verify(Path(directory),allow_missing=True)
            with self.assertRaises(FileNotFoundError): verify(Path(directory))

if __name__ == '__main__': unittest.main()
