#!/usr/bin/env python3
"""
Builds 50 requests to Gemma for a bottle's critic-review summary, split by how many reviews the bottle has.

  24  single      one review: the app shows it as stored and never calls Gemma (checks the no-call path)
  23  2 to 6      all reviews are sent to Gemma (8 x 2, 6 x 3, 4 x 4, 3 x 5, 2 x 6)
   3  7 or more   the only 3 such bottles in wine_reviews.db; the app sends 2 at random from each third (6 reviews)

Bottles are real rows of app/src/main/assets/wine_reviews.db. Mirrors BottleReviews.split/pick and the request built by
GemmaConversationResponder.summarizeCriticReviews.
Run:  python3 build_critic_review_summary.py
Writes Docs/Evals/critic-review-summary/cases.json and questions.csv
"""
import csv, json, random, re, sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DB = ROOT / "app/src/main/assets/wine_reviews.db"
OUT = ROOT / "Docs/Evals/critic-review-summary"
SEED = 20261025
RULE = "Summarise and offer a balanced perspective of the reviews."
rng = random.Random(SEED)

def split(s):
    parts = [re.sub(r"\s+", " ", re.sub(r"^\s*Review\s*\d+\s*:\s*", "", p, flags=re.I)).strip() for p in s.split("||")]
    seen, out = set(), []
    for p in parts:
        if p and p.lower() != "unknown" and p not in seen:
            seen.add(p); out.append(p)
    return out

def pick(reviews):
    if len(reviews) <= 6: return reviews
    a, b = len(reviews) // 3, len(reviews) * 2 // 3
    return [r for t in (reviews[:a], reviews[a:b], reviews[b:]) for r in rng.sample(t, 2)]

con = sqlite3.connect(DB)
by_count = {}
for row in con.execute("SELECT id,name,winery,country,province,variety,points,review_summary FROM wine_reviews"):
    r = split(row[7])
    if r: by_count.setdefault(len(r), []).append(row[:7] + (r,))

plan = [("single", 1, 24)] + [("2-6", n, k) for n, k in [(2, 8), (3, 6), (4, 4), (5, 3), (6, 2)]]
plan.append(("7+", None, 3))
cases = []
for group, n, k in plan:
    pool = sum((v for c, v in by_count.items() if c >= 7), []) if n is None else by_count[n]
    # one bottle per winery within a group keeps the sample varied
    rng.shuffle(pool)
    chosen, wineries = [], set()
    for w in pool:
        if n is not None and w[2] in wineries: continue
        wineries.add(w[2]); chosen.append(w)
        if len(chosen) == k: break
    assert len(chosen) == k, (group, n, len(chosen))
    for (i, name, winery, country, province, variety, points, reviews) in chosen:
        sent = pick(reviews) if len(reviews) >= 2 else []
        request = "" if len(reviews) < 2 else "\n".join(
            [RULE, f"Wine: {name} ({variety}, {country})"] + [f"{j}. {t}" for j, t in enumerate(sent, 1)])
        cases.append(dict(
            id=f"CRS-{len(cases)+1:03d}", group=group, review_count=len(reviews), reviews_sent=len(sent),
            gemma_called=len(reviews) >= 2,
            bottle=dict(db_id=i, name=name, winery=winery, country=country, province=province, variety=variety, points=points),
            reviews=reviews, request=request,
            expected=("App shows the single review as stored; Gemma is not called." if len(reviews) < 2 else
                      "One paragraph under 80 words; a balanced summary using only what the reviews say; where critics disagree it says so; "
                      "no quotes, no 'Review 1'; no added facts, scores, prices, vintages or pairings.")))

OUT.mkdir(exist_ok=True)
(OUT / "cases.json").write_text(json.dumps(dict(meta=dict(
    name="Critic review summary: 50 bottle requests", seed=SEED, case_count=len(cases), rule_line=RULE,
    group_counts={g: sum(c["group"] == g for c in cases) for g in ("single", "2-6", "7+")}), cases=cases), indent=1, ensure_ascii=False))
with open(OUT / "questions.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["id", "group", "review_count", "reviews_sent", "gemma_called", "name", "winery", "variety", "country", "province"])
    for c in cases:
        b = c["bottle"]; w.writerow([c["id"], c["group"], c["review_count"], c["reviews_sent"], c["gemma_called"], b["name"], b["winery"], b["variety"], b["country"], b["province"]])
print(len(cases), {g: sum(c["group"] == g for c in cases) for g in ("single", "2-6", "7+")})
