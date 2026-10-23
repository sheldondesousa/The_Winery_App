"""Builds the prompt-review subset of Bottle detail ASK v7: the internal-answerable questions that were not fully correct in V10
(including the ones the owner later ruled correct), plus 14 controls, to test the "None", origin and say-each-fact-once lines.

Composition (33):
  19  V10 internal-answerable misses: 6, 14, 15, 16, 25, 28, 37, 45, 48, 49, 51, 53, 55, 56, 61, 63, 65, 66, 92
  14  controls, one fully correct V10 answer per question type (the same controls as the hedge-fix subset)

Run:  python3 build_bottle_ask_v7_review.py
Reads  app/src/debug/assets/eval/bottle_ask_v7.json   Writes app/src/debug/assets/eval/bottle_ask_v7_review.json
       and Docs/Evals/bottle-ask-v7/review_subset_ids.txt
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "app/src/debug/assets/eval/bottle_ask_v7.json"
OUT = ROOT / "app/src/debug/assets/eval/bottle_ask_v7_review.json"
IDS = ROOT / "Docs/Evals/bottle-ask-v7/review_subset_ids.txt"

MISSES = {6, 14, 15, 16, 25, 28, 37, 45, 48, 49, 51, 53, 55, 56, 61, 63, 65, 66, 92}
CONTROLS = {1, 12, 24, 34, 46, 57, 67, 78, 90, 201, 221, 242, 261, 281}

data = json.loads(SRC.read_text())
by_id = {int(c["id"].split("-")[1]): c for c in data["cases"]}
chosen = sorted(MISSES | CONTROLS)
subset = [by_id[n] for n in chosen]
counts = {}
for c in subset:
    counts[c["category"]] = counts.get(c["category"], 0) + 1
meta = dict(data["meta"])
meta.update(
    name=f"Bottle detail ASK v7, prompt-review subset: {len(subset)} questions (internal-answerable misses and controls)",
    case_count=len(subset), category_counts=counts, planned_runs=1,
    notes="Subset of the v7 set for the prompt lines on None, origin and repetition. Same questions, bottles and expected answers as v7.",
)
meta.pop("question_type_counts", None)
OUT.write_text(json.dumps({"meta": meta, "profiles": data["profiles"], "cases": subset}, ensure_ascii=False, indent=1))
IDS.write_text("\n".join(c["id"] for c in subset) + "\n")
print(len(subset), counts)
