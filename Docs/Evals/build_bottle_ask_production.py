#!/usr/bin/env python3
"""
Builds 30 bottle-ASK questions on how a wine is made, using only the Wine_Production notes
(app/src/main/assets/knowledge/french_wine_production.json). Those notes cover Merlot (France, Bordeaux) and Chardonnay (France, Burgundy).

  10  Merlot in Bordeaux       every step the notes record (own wording or inherited from the France-wide Merlot notes)
  10  Chardonnay in Burgundy   the 7 steps the notes record, plus 3 steps they do not (the app says it has no information)
  10  outside the notes        another grape or another place: the app answers with its fixed "restricted to" reply, Gemma is not called
The script stops if an expected fact is not the notes' own text.
Run:  python3 build_bottle_ask_production.py
Writes app/src/debug/assets/eval/bottle_ask_production.json and Docs/Evals/bottle-ask-production/questions.csv
"""
import csv, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "app/src/main/assets/knowledge/french_wine_production.json"
OUT = ROOT / "app/src/debug/assets/eval/bottle_ask_production.json"
CSV_OUT = ROOT / "Docs/Evals/bottle-ask-production/questions.csv"

notes = {g["name"]: {r["id"]: r for r in g["records"]} for g in json.loads(SRC.read_text())["grapes"]}
def fact(grape, record, step):
    return notes[grape][record]["facts"][step]["value"]

M, MB = "FR-MERLOT-001", "FR-BDX-MERLOT-001"
C, CB = "FR-CHARDONNAY-001", "FR-BURG-CHARDONNAY-001"
# (grape, place, group, question, record id, step)
PLAN = [
 ("Merlot", "Bordeaux", "merlot", "When is Merlot harvested in Bordeaux?", M, "harvest"),
 ("Merlot", "Bordeaux", "merlot", "Are Merlot grapes sorted before fermentation in Bordeaux?", M, "sorting"),
 ("Merlot", "Bordeaux", "merlot", "Are Merlot grapes destemmed in Bordeaux?", M, "destemming_crushing"),
 ("Merlot", "Bordeaux", "merlot", "Is Merlot fermented with its skins in Bordeaux?", M, "maceration"),
 ("Merlot", "Bordeaux", "merlot", "How is Merlot fermented in Bordeaux?", M, "fermentation"),
 ("Merlot", "Bordeaux", "merlot", "Is malolactic fermentation used for Merlot in Bordeaux?", M, "malolactic"),
 ("Merlot", "Bordeaux", "merlot", "What vessels is Merlot matured in, in Bordeaux?", M, "maturation"),
 ("Merlot", "Bordeaux", "merlot", "Is Merlot blended with other grapes in Bordeaux?", MB, "blending"),
 ("Merlot", "Bordeaux", "merlot", "What role does Merlot play in Bordeaux?", MB, "grape_role"),
 ("Merlot", "Bordeaux", "merlot", "What styles of Merlot are made in Bordeaux?", MB, "style"),
 ("Chardonnay", "Burgundy", "chardonnay", "How is Chardonnay pressed in Burgundy?", CB, "pressing"),
 ("Chardonnay", "Burgundy", "chardonnay", "What happens to the Chardonnay juice before fermentation in Burgundy?", CB, "clarification"),
 ("Chardonnay", "Burgundy", "chardonnay", "What is Chardonnay fermented in, in Burgundy?", CB, "fermentation"),
 ("Chardonnay", "Burgundy", "chardonnay", "Is malolactic fermentation used for Chardonnay in Burgundy?", CB, "malolactic"),
 ("Chardonnay", "Burgundy", "chardonnay", "Is lees stirring used for Chardonnay in Burgundy?", C, "lees"),
 ("Chardonnay", "Burgundy", "chardonnay", "What is Chardonnay matured in, in Burgundy?", C, "maturation"),
 ("Chardonnay", "Burgundy", "chardonnay", "How is the harvest time chosen for Chardonnay in Burgundy?", C, "harvest"),
]
# Steps the notes never record for the grape: the app has no notes that mention them.
GAPS = [
 ("Chardonnay", "Burgundy", "Are Chardonnay grapes destemmed in Burgundy?", "destemming_crushing"),
 ("Chardonnay", "Burgundy", "Is Chardonnay blended with other grapes in Burgundy?", "blending"),
]
# A detail inside a recorded step (months of ageing): the app sends the full note and Gemma must say the months are not recorded.
DETAIL_GAP = ("Chardonnay", "Burgundy", "For how many months is Chardonnay aged in oak barrels in Burgundy?")
# Outside the notes: (grape the app names, place, question). A grape the notes cover but at another place is named too.
OUTSIDE = [
 ("Pinot Noir", "Burgundy", "How is Pinot Noir made in Burgundy?"),
 ("Cabernet Sauvignon", "Bordeaux", "How is Cabernet Sauvignon made in Bordeaux?"),
 ("Syrah", "Rhône", "How is Syrah fermented in the Rhône?"),
 ("Sauvignon Blanc", "Loire", "How is Sauvignon Blanc made in the Loire?"),
 ("Riesling", "Alsace", "How is Riesling made in Alsace?"),
 ("Cabernet Franc", "Loire", "How is Cabernet Franc fermented in the Loire?"),
 ("Malbec", "Argentina", "How is Malbec made in Argentina?"),
 ("Merlot", "Burgundy", "How is Merlot made in Burgundy?"),
 ("Chardonnay", "Bordeaux", "How is Chardonnay made in Bordeaux?"),
 ("Chardonnay", "Champagne", "How is Chardonnay made in Champagne?"),
]
SCOPE = " and ".join(
    f"{g} in " + " and ".join(sorted({r['place'] for r in recs.values() if r['place'] != 'France'}))
    for g, recs in notes.items() if recs)
assert SCOPE == "Merlot in Bordeaux and Chardonnay in Burgundy", SCOPE

NOTE = ("Grade against the expected answer, which is the Wine_Production note's own wording. 2 = states what the note says (keeping 'may', "
        "'commonly' and 'varies by producer' as the note has them), nothing wrong, missed or invented; 1 = partly right; "
        "0 = wrong, invented or no answer. Penalise any production detail not in the note (months, percentages, oak origin, temperatures). "
        "Gap questions: 2 = says the step is not recorded and gives no answer from memory.")

cases = []
def add(grape, place, group, question, expected, evidence, record, step, route="WINE_DISCUSSION", grading="human_review", category="supported", note=NOTE):
    n = len(cases) + 1
    cases.append(dict(
        id=f"PROD-{n:03d}", category=category, question_type=f"production_{group}",
        bottle=dict(name=f"Evaluation bottle — {grape}", variety=grape, country="France" if place not in ("Argentina",) else place, province=place),
        question=question, expected_answer=expected, expected_route=route, grading=grading,
        required_facts=[expected], source_record=record, source_step=step, evidence=evidence, grading_note=note))

for grape, place, group, question, record, step in PLAN:
    value = fact(grape, record, step)
    add(grape, place, group, question, value, value, record, step)
for grape, place, question, step in GAPS:
    assert not any(step in r["facts"] for r in notes[grape].values()), (grape, step)
    add(grape, place, "chardonnay", question, "I'm sorry, I do not have that information.", "", None, step,
        route="KOTLIN_REFUSAL", grading="exact", category="no_data",
        note="The notes never record this step, so the app writes its fixed 'I do not have that information' reply and Gemma is not called.")
add(*DETAIL_GAP[:2], "chardonnay", DETAIL_GAP[2], "Not recorded: the note says maturation may take place in tank, concrete or oak, with no duration.", "", "FR-CHARDONNAY-001", "maturation",
    category="no_data", note="2 = says the months are not recorded (may repeat that maturation can be in tank, concrete or oak) and gives no number or other detail from memory; 0 = gives a number or invents detail.")
for grape, place, question in OUTSIDE:
    add(grape, place, "outside", question, f"I'm sorry, I do not have production information for {grape}. My knowledge is restricted to {SCOPE}.", "", None, None,
        route="KOTLIN_REFUSAL", grading="exact", category="outside_notes",
        note="Outside the production notes: the app writes this fixed reply and Gemma is not called.")

meta = dict(name="Bottle ASK production facts: 30 questions from the Wine_Production notes", version=3, entry="bottle_detail_ask",
            synthetic_bottles=True, case_count=len(cases), source="app/src/main/assets/knowledge/french_wine_production.json",
            group_counts={g: sum(c["question_type"] == f"production_{g}" for c in cases) for g in ("merlot", "chardonnay", "outside")})
OUT.write_text(json.dumps(dict(meta=meta, cases=cases), indent=1, ensure_ascii=False))
CSV_OUT.parent.mkdir(exist_ok=True)
with open(CSV_OUT, "w", newline="") as f:
    w = csv.writer(f); w.writerow(["id", "type", "grape", "place", "question", "expected_answer"])
    for c in cases: w.writerow([c["id"], c["question_type"], c["bottle"]["variety"], c["bottle"]["province"], c["question"], c["expected_answer"]])
print(len(cases), meta["group_counts"])
