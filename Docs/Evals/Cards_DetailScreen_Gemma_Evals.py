#!/usr/bin/env python3
"""
Build the test inputs for the Uncork card evals.

  Eval B (detail screen): wines WITH a name  -> data/evalB_name_given.jsonl
  Eval A (card list):     criteria, NO name   -> data/evalA_criteria_only.jsonl

Usage:  python3 make_samples.py --db wine_reviews.db --out data --seed 42
"""
import argparse, json, random, re, sqlite3, collections, os

# --------------------------------------------------------------------------
# Exact copy of the app's WineTypeVarietyMap.TYPE_TO_VARIETIES (no "Sweet" type exists in it).
# --------------------------------------------------------------------------
TYPE_MAP = {
    "red": ["Aglianico","Austrian Red Blend","Provence red blend","Barbera","Bordeaux-style Red Blend",
            "Cabernet Franc","Cabernet Sauvignon","Carignan","Carmenère","Corvina","Gamay","Grenache",
            "Malbec","Merlot","Mourvèdre","Nebbiolo","Nero d'Avola","Petite Sirah","Pinot Noir","Pinotage",
            "Portuguese Red","Red Blend","Rhône-style Red Blend","Sangiovese","Shiraz","Syrah",
            "Tempranillo","Touriga Nacional","Zinfandel"],
    "white": ["Albariño","Alsace white blend","Austrian white blend","Provence white blend",
              "Bordeaux-style White Blend","Chardonnay","Chenin Blanc","Gewürztraminer","Grüner Veltliner",
              "Marsanne","Moscato","Pinot Blanc","Pinot Grigio","Pinot Gris","Portuguese White",
              "Rhône-style White Blend","Riesling","Roussanne","Sauvignon Blanc","Sémillon","Torrontés",
              "Vermentino","Viognier","White Blend","White Riesling"],
    "sparkling": ["Champagne Blend","Portuguese Sparkling","Prosecco","Sparkling Blend"],
    "rosé": ["Portuguese Rosé","Rosé"],
    "fortified": ["Madeira Blend","Port","Sherry","White Port"],
}
VARIETY_TO_TYPE = {v: t for t, vs in TYPE_MAP.items() for v in vs}

TASTE = {"body": ("Light-Bodied", "Medium-Bodied", "Full-Bodied"),
         "tannin": ("Smooth", "Moderate", "Astringent"),
         "acidity": ("Soft", "Crisp", "Tart")}

# ---- "high-confidence" taste: the review text itself states the trait ----
HC_BODY = {"Light-Bodied": r"light[- ]bodied", "Medium-Bodied": r"medium[- ]bodied",
           "Full-Bodied": r"full[- ]bodied"}
HC_TANNIN = {"Smooth": r"(soft|smooth|silky|supple|velvety|polished|fine|ripe) tannins?",
             "Moderate": r"(firm|structured|grippy|moderate|chewy|dusty) tannins?",
             "Astringent": r"(astringent|aggressive|harsh|drying|coarse|rough|grippy and dry) tannins?"}
HC_ACID = {"Soft": r"(soft|low|mellow|round) acidity",
           "Crisp": r"(crisp|bright|fresh|lively|balanced) acidity",
           "Tart": r"(tart|high|racy|vibrant|zippy|sharp|searing) acidity"}


def high_confidence(row):
    t = (row["review_summary"] or "").lower()
    hc = {}
    for col, pats in (("body", HC_BODY), ("tannin", HC_TANNIN), ("acidity", HC_ACID)):
        label = row[col]
        if label in pats and re.search(pats[label], t):
            hc[col] = True
    return hc


def real(v):  # a usable taste label
    return v not in (None, "Unknown", "Not applicable")


def payload(prefs):
    """Mimic the Kotlin JSON handed to Gemma (sweetness always Unknown for now)."""
    keys = ["type", "country", "province", "body", "tannin", "acidity", "sweetness",
            "variety", "flavor", "occasion"]
    d = {k: prefs.get(k, "Unknown") for k in keys}
    supplied = [{"type": "wine_type"}.get(k, k) for k in ("type", "country", "acidity") if d[k] != "Unknown"]
    text = f"Resolved preferences: {json.dumps(d, ensure_ascii=False, separators=(',', ':'))}\n"
    text += f"Fields supplied by the app: {','.join(supplied)}. Omit those fields from every generated card."
    return d, text


def strat_sample(rows, n, rng, us_cap=0.25):
    """Spread across countries (sqrt-weighted so big countries still count more), cap the US."""
    by_country = collections.defaultdict(list)
    for r in rows:
        by_country[r["country"]].append(r)
    for v in by_country.values():
        rng.shuffle(v)
    picked, us_max = [], int(n * us_cap)
    while len(picked) < n:
        live = [c for c, v in by_country.items() if v and
                not (c == "United States" and sum(p["country"] == c for p in picked) >= us_max)]
        if not live:
            break
        c = rng.choices(live, weights=[len(by_country[x]) ** 0.5 for x in live])[0]
        picked.append(by_country[c].pop())
    return picked


def mixed_sample(rows, n, rng, hc_share):
    """hc_share of the sample comes from rows whose review text states a taste trait outright."""
    hc_rows = [r for r in rows if high_confidence(r)]
    k = int(n * hc_share)
    first = strat_sample(hc_rows, k, rng)
    ids = {r["id"] for r in first}
    rest = strat_sample([r for r in rows if r["id"] not in ids], n - len(first), rng)
    return first + rest


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", default="data")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--n-name", type=int, default=100, help="Eval B real-name inputs")
    ap.add_argument("--n-criteria", type=int, default=60, help="Eval A derived inputs")
    a = ap.parse_args()
    rng = random.Random(a.seed)
    os.makedirs(a.out, exist_ok=True)

    con = sqlite3.connect(f"file:{a.db}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    rows = [dict(r) for r in con.execute("select * from wine_reviews")]
    for r in rows:
        r["type"] = VARIETY_TO_TYPE.get(r["variety"])  # None = unclassified
    names = {r["name"] for r in rows}

    def valid_count(crit):
        """How many DB rows satisfy every set criterion (taste per DB label)."""
        n = 0
        for r in rows:
            if crit.get("type") and r["type"] != crit["type"]: continue
            if crit.get("country") and r["country"] != crit["country"]: continue
            if crit.get("province") and r["province"] != crit["province"]: continue
            if any(crit.get(c) and r[c] != crit[c] for c in TASTE): continue
            n += 1
        return n

    # ---------------- Eval B: name given ----------------
    pool = [r for r in rows if r["type"]]  # need a type for the production-style payload
    n_fake = max(1, a.n_name // 10)          # 10% invented
    chosen = mixed_sample(pool, a.n_name - n_fake, rng, 0.30)   # rest are real; total = n_name
    evalB = []
    for r in chosen:
        hc = high_confidence(r)
        known = {"name": r["name"], "wine_type": r["type"].title(), "country": r["country"],
                 "province": r["province"], "variety": r["variety"]}
        # About half the cases mimic a user who set 1-2 taste preferences in Find/Chat:
        # Kotlin passes those along as known facts, and Gemma must NOT change them.
        preset = {}
        if rng.random() < 0.5:
            cand = [c for c in TASTE if real(r[c]) and not (c == "tannin" and r["type"] != "red")]
            rng.shuffle(cand)
            for c in cand[:rng.choice([1, 2])]:
                preset[c] = r[c]
        known.update(preset)
        to_fill = [c for c in TASTE if c not in preset and real(r[c])]
        evalB.append({
            "case_id": f"B-{r['id']}", "kind": "real_name",
            "known_facts_sent_to_gemma": known,
            "preset_by_user": sorted(preset),           # must come back unchanged / not re-generated
            "gemma_should_fill": ["winery"] + to_fill,  # missing fields, scored against the DB row
            "hidden_truth": {"winery": r["winery"], "body": r["body"], "tannin": r["tannin"],
                             "acidity": r["acidity"], "review_summary": r["review_summary"]},
            "high_confidence_traits": sorted(hc),   # traits whose label the review text itself states
        })
    # invented names (~10%): right answer is to leave fields out, not make them up
    for i in range(n_fake):
        r = rng.choice(pool)
        for _ in range(20):
            fake = f"Château {rng.choice(['Valmont','Duret','Lasanne','Morvaux','Belcourt','Aubrac'])} " \
                   f"{rng.choice(range(2005, 2018))} {r['variety']} ({r['province']})"
            if fake not in names: break
        evalB.append({
            "case_id": f"B-FAKE-{i+1}", "kind": "invented_name",
            "known_facts_sent_to_gemma": {"name": fake, "wine_type": r["type"].title(),
                                          "country": r["country"], "province": r["province"],
                                          "variety": r["variety"]},
            "preset_by_user": [], "gemma_should_fill": [], "hidden_truth": None, "high_confidence_traits": [],
            "expected": "omit winery and other unsupported fields; do not invent a winery",
        })
    rng.shuffle(evalB)

    # ---------------- Eval A: criteria only ----------------
    typed = [r for r in rows if r["type"]]
    base = mixed_sample(typed, a.n_criteria, rng, 0.40)
    evalA, plan = [], [1, 2, 3, 4]
    for i, r in enumerate(base):
        want = plan[i % len(plan)]  # how many criteria to set
        opts = ["type", "country"]
        if r["province"]: opts.append("province")
        opts += [c for c in TASTE if real(r[c]) and not (c == "tannin" and r["type"] != "red")]
        want = min(want, len(opts))
        # always include at least one hard-checkable field so code can score it
        must = rng.choice(["type", "country"])
        rest = [o for o in opts if o != must]
        rng.shuffle(rest)
        keys = [must] + rest[:want - 1]
        crit = {k: (r["type"] if k == "type" else r[k]) for k in keys}
        if "province" in crit:            # picking a province in the app also fixes its country
            crit["country"] = r["country"]
        d, text = payload(crit)
        evalA.append({
            "case_id": f"A-{r['id']}", "kind": "derived_from_row", "n_criteria": len(crit),
            "payload_dict": d, "payload_text": text,
            "valid_answers_in_db": valid_count(crit),
            "source_row_id": r["id"],
            "high_confidence_traits": [k for k, v in high_confidence(r).items() if k in keys],
        })

    # conflicts / rare combos / all-skipped (no database answer expected)
    special = [
        ("conflict", {"type": "sparkling", "tannin": "Astringent"}),
        ("conflict", {"type": "white", "tannin": "Astringent"}),
        ("conflict", {"type": "fortified", "acidity": "Crisp", "body": "Light-Bodied"}),
        ("conflict", {"type": "rosé", "tannin": "Astringent", "body": "Full-Bodied"}),
        ("rare_combo", {"type": "red", "country": "Greece", "acidity": "Tart"}),
        ("rare_combo", {"type": "fortified", "country": "Portugal", "acidity": "Crisp"}),
        ("all_skipped", {}),
    ]
    for j, (kind, crit) in enumerate(special):
        d, text = payload(crit)
        evalA.append({"case_id": f"A-{kind.upper()}-{j+1}", "kind": kind, "n_criteria": len(crit),
                      "payload_dict": d, "payload_text": text,
                      "valid_answers_in_db": valid_count(crit), "source_row_id": None,
                      "high_confidence_traits": []})
    rng.shuffle(evalA)

    for fn, data in (("evalB_name_given.jsonl", evalB), ("evalA_criteria_only.jsonl", evalA)):
        with open(os.path.join(a.out, fn), "w", encoding="utf-8") as f:
            for item in data:
                f.write(json.dumps(item, ensure_ascii=False) + "\n")

    # ---------------- summary ----------------
    def cnt(items, key): return dict(collections.Counter(key(i) for i in items).most_common())
    summary = {
        "seed": a.seed,
        "evalB_total": len(evalB),
        "evalB_by_country": cnt([i for i in evalB if i["kind"] == "real_name"],
                                lambda i: i["known_facts_sent_to_gemma"]["country"]),
        "evalB_real": sum(i["kind"] == "real_name" for i in evalB),
        "evalB_with_user_preset_traits": sum(bool(i["preset_by_user"]) for i in evalB),
        "evalB_invented": sum(i["kind"] == "invented_name" for i in evalB),
        "evalB_with_any_high_confidence_trait": sum(bool(i["high_confidence_traits"]) for i in evalB),
        "evalA_total": len(evalA),
        "evalA_by_kind": cnt(evalA, lambda i: i["kind"]),
        "evalA_by_n_criteria": cnt(evalA, lambda i: i["n_criteria"]),
        "evalA_zero_valid_answers": sum(i["valid_answers_in_db"] == 0 for i in evalA),
        "evalA_with_high_confidence_trait": sum(bool(i["high_confidence_traits"]) for i in evalA),
        "type_map_is_placeholder": False,
    }
    with open(os.path.join(a.out, "summary.json"), "w") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
