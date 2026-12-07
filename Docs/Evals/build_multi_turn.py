#!/usr/bin/env python3
"""
Builds the multi-turn Ask test: 10 conversations of 5 turns (50 questions) put together from two single-turn tests.

  v7 internal-knowledge questions (bottle_ask_v7.json, grape facts the app holds, false claims, no-data refusals)  30
  production-facts questions (bottle_ask_production.json: Merlot in Bordeaux, Chardonnay in Burgundy, outside)     20

Conversations 1-5 are opened on a Merlot / Bordeaux bottle and 6-10 on a Chardonnay / Burgundy bottle. Every question is copied
unchanged from its source test, so its expected answer still holds; each question names its own grape and place, so the open bottle
does not change the answer. What changes is the history: a refusal followed by a real question, a grape question followed by a
production question, the same grape asked about twice, and so on. Each chat has 2 production turns (one for the open bottle's
grape, one for the other grape or outside the notes) and 3 v7 turns, placed in a different order from chat to chat.
Run:  python3 build_multi_turn.py
Writes app/src/debug/assets/eval/multi_turn_50.json and Docs/Evals/multi-turn/questions.csv
"""
import csv, json, random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EVAL = ROOT / "app/src/debug/assets/eval"
OUT = EVAL / "multi_turn_50.json"
CSV_OUT = ROOT / "Docs/Evals/multi-turn/questions.csv"
SEED = 20261026
rng = random.Random(SEED)

v7 = [c for c in json.loads((EVAL / "bottle_ask_v7.json").read_text())["cases"]
      if c["knowledge_source"] == "internal" or c["question_type"].startswith("internal")]
prod = json.loads((EVAL / "bottle_ask_production.json").read_text())["cases"]

# 30 v7 questions: the mix of kinds a person would ask in a chat.
V7_MIX = [("body", 3), ("acidity", 3), ("tannin", 3), ("aromas", 2), ("ageing_potential", 3), ("origin", 2), ("summary", 1), ("comparison", 2),
          ("correct_body", 2), ("correct_acidity", 2), ("correct_tannin", 1), ("full_description", 1),
          ("internal_no_data_field", 2), ("internal_no_data_grape", 3)]
assert sum(n for _, n in V7_MIX) == 30
v7_pick = []
for kind, n in V7_MIX:
    pool = [c for c in v7 if c["question_type"] == kind]
    v7_pick += rng.sample(pool, n)
rng.shuffle(v7_pick)

merlot = [c for c in prod if c["question_type"] == "production_merlot"]
chard = [c for c in prod if c["question_type"] == "production_chardonnay"]
outside = [c for c in prod if c["question_type"] == "production_outside"]
rng.shuffle(merlot); rng.shuffle(chard); rng.shuffle(outside)
# production turns: same-grape question in each chat, then a second kind of question
second = {
    1: outside.pop(), 2: chard.pop(), 3: outside.pop(), 4: outside.pop(), 5: chard.pop(),
    6: outside.pop(), 7: merlot.pop(), 8: outside.pop(), 9: outside.pop(), 10: merlot.pop(),
}
same = {i: (merlot if i <= 5 else chard).pop() for i in range(1, 11)}
# the position (1-5) of the two production turns in each chat
POSITIONS = [(2, 4), (1, 3), (3, 5), (2, 5), (1, 4), (4, 5), (1, 2), (3, 4), (2, 3), (1, 5)]

chats = []
v7_iter = iter(v7_pick)
for i in range(1, 11):
    grape, place = ("Merlot", "Bordeaux") if i <= 5 else ("Chardonnay", "Burgundy")
    turns = [None] * 5
    a, b = POSITIONS[i - 1]
    rng_swap = (i % 2 == 0)
    turns[a - 1], turns[b - 1] = (second[i], same[i]) if rng_swap else (same[i], second[i])
    for slot in range(5):
        if turns[slot] is None:
            turns[slot] = next(v7_iter)
    chats.append(dict(
        id=f"MT-{i:02d}",
        bottle=dict(name=f"Evaluation bottle — {grape}", variety=grape, country="France", province=place),
        turns=[dict(
            turn=n, source_id=t["id"], source_test="production" if t["id"].startswith("PROD") else "v7",
            question_type=t["question_type"], question=t["question"], expected_answer=t["expected_answer"],
            expected_route=t["expected_route"], grading=t["grading"], required_facts=t["required_facts"], grading_note=t["grading_note"],
        ) for n, t in enumerate(turns, 1)]))

assert sum(len(c["turns"]) for c in chats) == 50
assert len({t["source_id"] for c in chats for t in c["turns"]}) == 50
meta = dict(name="Multi-turn Ask: 10 conversations x 5 turns from v7 and production-facts questions", version=1, entry="bottle_detail_ask_multi_turn",
            chat_count=len(chats), turn_count=50, seed=SEED,
            source_counts={s: sum(t["source_test"] == s for c in chats for t in c["turns"]) for s in ("v7", "production")})
OUT.write_text(json.dumps(dict(meta=meta, chats=chats), indent=1, ensure_ascii=False))
CSV_OUT.parent.mkdir(exist_ok=True)
with open(CSV_OUT, "w", newline="") as f:
    w = csv.writer(f); w.writerow(["chat", "turn", "source_test", "source_id", "type", "question", "expected_route"])
    for c in chats:
        for t in c["turns"]: w.writerow([c["id"], t["turn"], t["source_test"], t["source_id"], t["question_type"], t["question"], t["expected_route"]])
print(meta["source_counts"], len(chats))
