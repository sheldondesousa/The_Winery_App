"""Builds the 200-question baseline subset of Bottle detail ASK v7: the same questions, bottles and expected answers the baseline
(V11/V13) was graded on, cut from the 375 scored questions (ASK7-151 to 175 stay out, as in the baseline) to 200.

Each question type keeps its share of the 375 (largest-remainder rounding), picked at random with a fixed seed, so the mix of
internal / extracted, answerable / false-claim / no-data questions matches the baseline. No new questions are written.

Run:  python3 build_bottle_ask_v7_200.py
Reads  app/src/debug/assets/eval/bottle_ask_v7.json   Writes app/src/debug/assets/eval/bottle_ask_v7_200.json
       and Docs/Evals/bottle-ask-v7/v7_200_subset_ids.txt
"""
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "app/src/debug/assets/eval/bottle_ask_v7.json"
OUT = ROOT / "app/src/debug/assets/eval/bottle_ask_v7_200.json"
IDS = ROOT / "Docs/Evals/bottle-ask-v7/v7_200_subset_ids.txt"
TARGET = 200
SEED = 20261105

data = json.loads(SRC.read_text())
scored = [c for c in data["cases"] if not 151 <= int(c["id"].split("-")[1]) <= 175]
by_type = {}
for c in scored:
    by_type.setdefault(c["question_type"], []).append(c)

quota = {t: len(v) * TARGET / len(scored) for t, v in by_type.items()}
take = {t: int(q) for t, q in quota.items()}
for t in sorted(quota, key=lambda t: quota[t] - take[t], reverse=True)[: TARGET - sum(take.values())]:
    take[t] += 1

rng = random.Random(SEED)
chosen = []
for t in sorted(by_type):
    chosen += rng.sample(by_type[t], take[t])
chosen.sort(key=lambda c: int(c["id"].split("-")[1]))
assert len(chosen) == TARGET

cat, qt = {}, {}
for c in chosen:
    cat[c["category"]] = cat.get(c["category"], 0) + 1
    qt[c["question_type"]] = qt.get(c["question_type"], 0) + 1
meta = dict(data["meta"])
meta.update(
    name=f"Bottle detail ASK v7, baseline subset: {TARGET} questions (same questions as the 375 scored in the baseline)",
    case_count=TARGET, category_counts=cat, question_type_counts=qt, planned_runs=1,
    notes="Subset of the v7 set, drawn proportionally by question type with a fixed seed. Same questions, bottles and expected "
          "answers as v7; ASK7-151 to 175 are left out as in the baseline. See build_bottle_ask_v7_200.py.",
)
meta.pop("knowledge_source_counts", None)
meta.pop("half_counts", None)
OUT.write_text(json.dumps({"meta": meta, "profiles": data["profiles"], "cases": chosen}, ensure_ascii=False, indent=1))
IDS.write_text("\n".join(c["id"] for c in chosen) + "\n")
print(len(chosen), cat)
bad = {15, 28, 6, 12, 49, 56, 273, 301, 312, 331, 340}
print("baseline not-fully-correct questions included:", sorted(int(c["id"].split("-")[1]) for c in chosen if int(c["id"].split("-")[1]) in bad))
