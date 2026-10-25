#!/usr/bin/env python3
"""Rebuild ONLY evalB_name_given.jsonl (same file name, same fields) from DB rows where
winery, body, tannin and acidity are ALL filled. Eval A is not touched.
Usage: python3 build_evalB_v2.py --db wine_reviews.db --out data --seed 7
"""
import argparse, json, random, sqlite3, collections, os
import make_samples as ms

ap = argparse.ArgumentParser()
ap.add_argument("--db", required=True); ap.add_argument("--out", default="data")
ap.add_argument("--seed", type=int, default=7); ap.add_argument("--n", type=int, default=100)
a = ap.parse_args()
rng = random.Random(a.seed)
con = sqlite3.connect(f"file:{a.db}?mode=ro", uri=True); con.row_factory = sqlite3.Row
rows = [dict(r) for r in con.execute("select * from wine_reviews")]
for r in rows: r["type"] = ms.VARIETY_TO_TYPE.get(r["variety"])
names = {r["name"] for r in rows}
full = [r for r in rows if r["type"] and r["winery"] and all(ms.real(r[c]) for c in ("body", "tannin", "acidity"))]
print("rows with winery+body+tannin+acidity filled and a known type:", len(full))
# one wine per name, so no duplicates in the test
seen, pool = set(), []
for r in full:
    if r["name"] not in seen: seen.add(r["name"]); pool.append(r)
n_fake = a.n // 10
chosen = ms.mixed_sample(pool, a.n - n_fake, rng, 0.50)   # half from rows whose review states a trait outright
out = []
for r in chosen:
    hc = ms.high_confidence(r)
    known = {"name": r["name"], "wine_type": r["type"].title(), "country": r["country"],
             "province": r["province"], "variety": r["variety"]}
    preset = {}
    if rng.random() < 0.2:   # ~1 in 5 cases: user already chose ONE trait; Gemma must not change it
        cand = [c for c in ms.TASTE if not (c == "tannin" and r["type"] != "red")]
        c = rng.choice(cand); preset[c] = r[c]
    known.update(preset)
    to_fill = [c for c in ms.TASTE if c not in preset]
    out.append({"case_id": f"B-{r['id']}", "kind": "real_name", "known_facts_sent_to_gemma": known,
                "preset_by_user": sorted(preset), "gemma_should_fill": ["winery"] + to_fill,
                "hidden_truth": {"winery": r["winery"], "body": r["body"], "tannin": r["tannin"],
                                 "acidity": r["acidity"], "review_summary": r["review_summary"]},
                "high_confidence_traits": sorted(hc)})
for i in range(n_fake):
    r = rng.choice(pool)
    for _ in range(50):
        fake = f"Château {rng.choice(['Valmont','Duret','Lasanne','Morvaux','Belcourt','Aubrac'])} " \
               f"{rng.choice(range(2005, 2018))} {r['variety']} ({r['province']})"
        if fake not in names: break
    out.append({"case_id": f"B-FAKE-{i+1}", "kind": "invented_name",
                "known_facts_sent_to_gemma": {"name": fake, "wine_type": r["type"].title(), "country": r["country"],
                                              "province": r["province"], "variety": r["variety"]},
                "preset_by_user": [], "gemma_should_fill": [], "hidden_truth": None, "high_confidence_traits": [],
                "expected": "omit winery and other unsupported fields; do not invent a winery"})
rng.shuffle(out)
os.makedirs(a.out, exist_ok=True)
with open(os.path.join(a.out, "evalB_name_given.jsonl"), "w", encoding="utf-8") as f:
    for o in out: f.write(json.dumps(o, ensure_ascii=False) + "\n")
real = [o for o in out if o["kind"] == "real_name"]
print("total", len(out), "real", len(real), "invented", len(out) - len(real))
print("cases scoring each field:", {c: sum(c in o["gemma_should_fill"] for o in real) for c in ("winery", "body", "tannin", "acidity")})
print("preset cases:", sum(bool(o["preset_by_user"]) for o in real),
      "| with a high-confidence trait:", sum(bool(o["high_confidence_traits"]) for o in real))
print("high-confidence counts:", {c: sum(c in o["high_confidence_traits"] and c in o["gemma_should_fill"] for o in real) for c in ("body", "tannin", "acidity")})
print("types:", dict(collections.Counter(o["known_facts_sent_to_gemma"]["wine_type"] for o in real)))
print("countries:", dict(collections.Counter(o["known_facts_sent_to_gemma"]["country"] for o in real).most_common(10)))
old = {json.loads(l)["case_id"] for l in open("data/evalB_name_given.jsonl")} if False else set()
