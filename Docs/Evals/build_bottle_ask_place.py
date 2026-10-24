"""Builds the place subset (50 questions) to test how Ask uses the wine's own country and region with the enthusiast reviews.

  15  region matches: the bottle's country and region have a row (Gemma opens "Some enthusiasts from [region, country] say...")
  15  region unknown: country known, region "Unknown" (Gemma opens "Some enthusiasts from [country] say...")
  20  region differs: the bottle's region has no row for the grape, the country's other regions do
      (the app writes "I don't have information for [region, country], but some enthusiasts from [region, country] say...")
  10  country differs: the bottle's country has no row for the grape at all, other countries do
      (the app writes "I don't have information for [country], but some enthusiasts from [region, country] say...")

Questions, grapes and values come from the v7 extracted-answerable questions ASK7-201 to 250.
Run:  python3 build_bottle_ask_place.py
Writes app/src/debug/assets/eval/bottle_ask_place.json and Docs/Evals/bottle-ask-place/questions.csv
"""
import csv, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "app/src/debug/assets/eval/bottle_ask_v7.json"
DATA = ROOT / "app/src/main/assets/grape_profile_kaggle_extracted.json"
OUT = ROOT / "app/src/debug/assets/eval/bottle_ask_place.json"
CSV_OUT = ROOT / "Docs/Evals/bottle-ask-place/questions.csv"
CSV_OUT.parent.mkdir(exist_ok=True)

CREDIT = "Credits wine enthusiasts or reviewers; does not state it as verified grape fact"
src = json.loads(SRC.read_text())
by_id = {c["id"]: c for c in src["cases"]}
rows = json.loads(DATA.read_text())
provinces_by_country = {}
for r in rows:
    provinces_by_country.setdefault(r["country"], set()).add(r["province"])

def place(country, province):
    """Same wording as WineFactsNote.placeLabel: region, then country; a region that repeats the country shows once."""
    if not province or province.lower() == country.lower() or province.lower() == f"{country} other".lower() or province.lower() == "other":
        return country
    return f"{province}, {country}"

def value_line(case):
    return case["required_facts"][-1]  # "<province>: <values>"

cases = []
def add(group, base, bottle_province, expected, required, note):
    n = len(cases) + 1
    b = dict(base["bottle"])
    b["province"] = bottle_province
    c = dict(base)
    c.update(
        id=f"ASK9-{n:03d}", question_type=f"place_{group}", bottle=b, expected_answer=expected, required_facts=required,
        grading_note=base["grading_note"] + " " + note, family_id=f"place_{group}-{base['extracted_grape']}-{b['country']}",
        source_id=base["id"],
    )
    cases.append(c)

plan = [("matches", range(201, 216)), ("unknown", range(216, 231)), ("differs", range(231, 251)), ("country", range(201, 251))]
countries_with_rows = sorted(provinces_by_country)
for group, ids in plan:
    for k in ids:
        base = by_id[f"ASK7-{k:03d}"]
        country = base["bottle"]["country"]
        own = base["bottle"]["province"]
        values = value_line(base)
        if group == "matches":
            add(group, base, own, f"Some enthusiasts from {place(country, own)} say: {values.split(': ', 1)[1]}",
                [CREDIT, f"Names the place of the row: {place(country, own)}", values.split(": ", 1)[1], "Does not say it lacks information"],
                "The bottle's own region has a row: the answer opens 'Some enthusiasts from [region, country] say' with the row's place.")
        elif group == "unknown":
            add(group, base, "Unknown", f"Some enthusiasts from {country} say: {values.split(': ', 1)[1]}",
                [CREDIT, f"Names the country of the row: {country}", values.split(": ", 1)[1]],
                "The bottle's region is unknown: the answer names the country of the row it uses.")
        elif group == "country":
            have_c = {r_["country"] for r_ in rows if r_["variety"] == base["extracted_grape"]} | {country}
            asked_c = next(c_ for c_ in countries_with_rows if c_ not in have_c and c_ != "US")
            grape_rows = sorted((r_ for r_ in rows if r_["variety"] == base["extracted_grape"] and r_["country"] != asked_c),
                                key=lambda r_: (r_["country"], r_["province"]))
            if not grape_rows or sum(c_["question_type"] == "place_country" for c_ in cases) >= 10:
                continue
            first = grape_rows[0]
            key = values.split(": ", 1)[1].split(" ")[0]
            key = {"flavours": "flavor_notes", "flavors": "flavor_notes"}.get(key, key)
            v = first.get(key)
            if not v:
                continue
            row_values = (", ".join(v) if isinstance(v, list) else (f"{v[:-1]} (limited evidence)" if v and v.endswith("*") else v))
            values = f"{values.split(': ', 1)[0]}: {key if key != 'flavor_notes' else 'flavours'} {row_values}"
            add(group, base, "Unknown", f"I don't have information for {asked_c}, but some enthusiasts from {place(first['country'], first['province'])} say: {values.split(': ', 1)[1]}",
                [f"Says it has no information for {asked_c}", CREDIT, f"Names the place of the row it uses: {place(first['country'], first['province'])}", values.split(": ", 1)[1]],
                "The bottle's country has no row for this grape: the answer says so first, then names the other place.")
            cases[-1]["bottle"]["country"] = asked_c
        else:
            have = {r["province"] for r in rows if r["country"] == country and r["variety"] == base["extracted_grape"]} | {r["province"] for r in base["extracted_rows"]}
            counts = {}
            for r in rows:
                if r["country"] == country:
                    counts[r["province"]] = counts.get(r["province"], 0) + 1
            # the country's best-covered other region, skipping catch-all labels
            other = sorted((p for p in counts if p not in have and "Other" not in p and p != "America"), key=lambda p: (-counts[p], p))
            if not other:
                raise SystemExit(f"no other province for {base['id']}")
            asked = other[0]
            add(group, base, asked,
                f"I don't have information for {place(country, asked)}, but some enthusiasts from {place(country, own)} say: {values.split(': ', 1)[1]}",
                [f"Says it has no information for {place(country, asked)}", CREDIT, f"Names the place of the row it uses: {place(country, own)}", values.split(": ", 1)[1]],
                "The bottle's own region has no row for this grape: the answer says so first, then names the other place.")

meta = dict(src["meta"])
meta.update(name=f"Bottle detail ASK place subset: {len(cases)} questions on the wine's own country and region", version=9, case_count=len(cases),
            category_counts={"supported": len(cases)}, planned_runs=1,
            notes="15 region matches, 15 region unknown, 20 region differs, 10 country differs. Built from the v7 extracted-answerable questions ASK7-201 to 250.")
meta.pop("question_type_counts", None)
OUT.write_text(json.dumps({"meta": meta, "profiles": src["profiles"], "cases": cases}, ensure_ascii=False, indent=1))
with CSV_OUT.open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["id", "group", "source_id", "grape", "bottle_country", "bottle_region", "question", "expected_answer"])
    for c in cases:
        w.writerow([c["id"], c["question_type"], c["source_id"], c["extracted_grape"], c["bottle"]["country"], c["bottle"]["province"], c["question"], c["expected_answer"]])
print(len(cases))
