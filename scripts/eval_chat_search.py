#!/usr/bin/env python3
"""Small retrieval smoke evaluation; this does not measure generated Chat answer quality."""
import argparse
import heapq
import json
import math
import sqlite3
import struct
import time
from pathlib import Path
from build_chat_search import MODEL_SHA, file_hash


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model', required=True, type=Path)
    parser.add_argument('--index', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    assert file_hash(args.model) == MODEL_SHA
    from litert_lm import EmbeddingEngine, Backend
    db = sqlite3.connect(f'file:{args.index}?mode=ro', uri=True)
    total, embedded = db.execute('SELECT count(*),sum(embedding IS NOT NULL) FROM chat_search_documents').fetchone()
    cases = [
        ('crisp citrus wine with grilled fish', "source_type='grape_profile'", []),
        ('a gentle light red wine with mushroom dishes', "source_type='grape_profile'", []),
        ('How do I repair a bicycle tyre?', '1=1', []),
        ('crisp Chardonnay from Burgundy, France', "country_key=? AND grape_key=? AND province_key=?", ['france','chardonnay','burgundy']),
    ]
    results = []
    with EmbeddingEngine(str(args.model), backend=Backend.GPU(), max_input_length=512) as engine:
        for query, where, parameters in cases:
            start = time.monotonic()
            vector = list(engine.compute_embedding('task: search query | text: ' + query).embedding)
            norm = math.sqrt(sum(v*v for v in vector)); vector = [v/norm for v in vector]
            best = []
            for identifier, kind, country, grape, rating, blob in db.execute(
                f'SELECT id,source_type,country,grape,rating,embedding FROM chat_search_documents WHERE embedding_model=? AND ({where})', [MODEL_SHA] + parameters):
                doc = struct.unpack('<768f',blob)
                score = sum(a*b for a,b in zip(vector,doc))
                item = (score, identifier, kind, country or '', grape or '', rating or 0)
                if len(best) < 3: heapq.heappush(best,item)
                elif score > best[0][0]: heapq.heapreplace(best,item)
            results.append(dict(query=query, top=[dict(score=round(score,6),id=id,source_type=kind,country=country,grape=grape,rating=rating or None,passes_threshold=score>=0.65)
                                                  for score,id,kind,country,grape,rating in sorted(best,reverse=True)],seconds=round(time.monotonic()-start,3)))
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(dict(partial_index=embedded!=total,total=total,embedded=embedded,threshold=0.65,cases=results),indent=2)+'\n')
    print(args.output)

if __name__ == '__main__': main()
