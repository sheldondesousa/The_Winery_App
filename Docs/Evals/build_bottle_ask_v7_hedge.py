"""Builds the hedge-fix subset of Bottle detail ASK v7: the questions that exercise the prompt and reminder edits that stop
Gemma opening with "I don't have that information" when the answer is in <more_context>.

Composition:
  100 false-claim questions (50 internal 101-150, 50 extracted 301-350): the ones the hedge hit hardest in V10
    6  other single-fact questions that opened with a decline in V10 (14, 25, 56, 66, 210, 256)
   14  controls, one fully correct V10 answer per question type, to catch a regression from "never say you don't have it"

Run:  python3 build_bottle_ask_v7_hedge.py
Reads  app/src/debug/assets/eval/bottle_ask_v7.json   Writes app/src/debug/assets/eval/bottle_ask_v7_hedge.json
       and Docs/Evals/bottle-ask-v7/hedge_subset_ids.txt
"""
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "app/src/debug/assets/eval/bottle_ask_v7.json"
OUT = ROOT / "app/src/debug/assets/eval/bottle_ask_v7_hedge.json"
IDS = ROOT / "Docs/Evals/bottle-ask-v7/hedge_subset_ids.txt"

FALSE_CLAIMS = set(range(101, 151)) | set(range(301, 351))
DECLINE_OPENERS = {14, 25, 56, 66, 210, 256}
# V10 answers graded fully correct, used as controls (first listed per question type, in id order).
V10_FULLY_CORRECT = {1, 2, 3, 12, 13, 17, 18, 24, 29, 30, 34, 35, 36, 46, 50, 52, 54, 57, 59, 60, 67, 68, 69, 78, 79, 90, 91, 93, 100,
                     201, 202, 203, 221, 222, 242, 261, 262, 263, 281, 282, 283}

data = json.loads(SRC.read_text())
cases = data["cases"]
by_id = {int(c["id"].split("-")[1]): c for c in cases}
rng = random.Random(20261023)
controls, seen = [], set()
for n in sorted(V10_FULLY_CORRECT):
    c = by_id[n]
    t = c["question_type"]
    if t not in seen and n not in FALSE_CLAIMS | DECLINE_OPENERS:
        seen.add(t)
        controls.append(n)
chosen = sorted(FALSE_CLAIMS | DECLINE_OPENERS | set(controls))
subset = [by_id[n] for n in chosen]

counts = {}
for c in subset:
    counts[c["category"]] = counts.get(c["category"], 0) + 1
meta = dict(data["meta"])
meta.update(
    name=f"Bottle detail ASK v7, hedge-fix subset: {len(subset)} questions (false claims, decline openers, controls)",
    case_count=len(subset), category_counts=counts, planned_runs=1,
    notes="Subset of the v7 set for the prompt and reminder edits that stop 'I don't have that information' openings. "
          "Same questions, bottles and expected answers as v7; see build_bottle_ask_v7_hedge.py.",
)
meta.pop("question_type_counts", None)
OUT.write_text(json.dumps({"meta": meta, "profiles": data["profiles"], "cases": subset}, ensure_ascii=False, indent=1))
IDS.write_text("\n".join(c["id"] for c in subset) + "\n")
print(len(subset), counts, "controls:", controls)
