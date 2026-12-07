#!/usr/bin/env python3
"""
Uncork card evals, v2: Gemma WITHOUT Kotlin interference.

Flow being tested
  Call 1 (card list): app sends only the user's selections as JSON. Gemma returns three wines from memory,
        each with name, country, province, variety (null when unknown). The app no longer overwrites,
        validates against selections, or rewrites provinces. It still drops cards with no/obviously fake name,
        and still converts country abbreviations/demonyms (US -> United States, French -> France).
  Call 2 (detail):  Gemma fills missing fields. Body/tannin/acidity are shown exactly as Gemma wrote them.

Every failure here is Gemma's. Verdicts per recommendation:  PASS / FAIL / UNVERIFIED (needs adjudication).

  python3 score_v2.py --db wine_reviews.db --data data --run RunN.jsonl --out results_v2
"""
import argparse, collections, importlib.util, json, os, re, sqlite3, statistics, unicodedata

TASTE = ("body", "tannin", "acidity")
NULLISH = {"unknown", "none", "null", "", "n/a"}
FOUR = ("name", "country", "province", "variety")
VOCAB = {"body": {"Light-Bodied", "Medium-Bodied", "Full-Bodied"}, "tannin": {"Smooth", "Moderate", "Astringent"},
         "acidity": {"Soft", "Crisp", "Tart"}, "sweetness": {"Bone-Dry", "Off-Dry", "Sweet"}}

# Same conversions the app still applies to Gemma's country (copied from ChatFlow.kt COUNTRY_ALIASES + "us")
ALIASES = {"french": "France", "italian": "Italy", "spanish": "Spain", "portuguese": "Portugal", "argentine": "Argentina",
           "argentinian": "Argentina", "chilean": "Chile", "australian": "Australia", "aus": "Australia", "usa": "United States",
           "america": "United States", "american": "United States", "us": "United States", "german": "Germany",
           "austrian": "Austria", "greek": "Greece", "kiwi": "New Zealand", "armenian": "Armenia", "azerbaijani": "Azerbaijan",
           "belgian": "Belgium", "brazilian": "Brazil", "bulgarian": "Bulgaria", "canadian": "Canada", "chinese": "China",
           "croatian": "Croatia", "cypriot": "Cyprus", "estonian": "Estonia", "georgian": "Georgia", "hungarian": "Hungary",
           "indian": "India", "ind": "India", "indonesian": "Indonesia", "israeli": "Israel", "latvian": "Latvia",
           "lithuanian": "Lithuania", "mexican": "Mexico", "norwegian": "Norway", "peruvian": "Peru", "romanian": "Romania",
           "serbian": "Serbia", "slovak": "Slovakia", "slovakian": "Slovakia", "south african": "South Africa",
           "swedish": "Sweden", "swiss": "Switzerland", "turkish": "Turkey", "ukrainian": "Ukraine", "british": "United Kingdom",
           "english": "United Kingdom", "uk": "United Kingdom", "uruguayan": "Uruguay", "venezuelan": "Venezuela"}


def norm(s):
    s = unicodedata.normalize("NFD", (str(s) if s is not None else "").lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", s)).strip()


def present(v):
    return v is not None and norm(v) not in NULLISH


def canon_country(v, known):
    n = norm(v)
    for k in known:
        if norm(k) == n: return k
    return ALIASES.get(n, v)


def pct(n, d): return f"{100 * n / d:.0f}%" if d else "n/a"
def load(p): return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def strict_json(t):
    try: return json.loads(t), True
    except Exception: return None, False


def recs_from_raw(raw):
    obj, ok = strict_json((raw or "").strip())
    if ok and isinstance(obj, dict) and isinstance(obj.get("recommendations"), list):
        return obj["recommendations"], True
    out = []   # salvage so we can still see what Gemma wrote
    for m in re.finditer(r'\{[^{}]*"name"[^{}]*\}', raw or ""):
        o, k = strict_json(m.group(0))
        if k: out.append(o)
    return out, False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True); ap.add_argument("--data", default="data")
    ap.add_argument("--run", required=True); ap.add_argument("--out", default="results_v2")
    ap.add_argument("--label", default="")
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)

    spec = importlib.util.spec_from_file_location("ms", os.path.join(os.path.dirname(os.path.abspath(__file__)), "make_samples.py"))
    ms = importlib.util.module_from_spec(spec); spec.loader.exec_module(ms)
    V2T = ms.VARIETY_TO_TYPE
    Am = {r["case_id"]: r for r in load(os.path.join(a.data, "evalA_criteria_only.jsonl"))}
    Bm = {r["case_id"]: r for r in load(os.path.join(a.data, "evalB_name_given.jsonl"))}

    con = sqlite3.connect(f"file:{a.db}?mode=ro", uri=True)
    cvp = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))   # (var,country,prov)
    cvc = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))   # (var,country)
    prov_c = collections.defaultdict(set); countries = set(); dbnames = []; varieties = set(); pairs = set(); var_c = collections.defaultdict(set)
    for v, c, p, b, t, ac, nm in con.execute("select variety,country,province,body,tannin,acidity,name from wine_reviews"):
        countries.add(c); varieties.add(norm(v)); prov_c[norm(p)].add(c); pairs.add((norm(v), c, norm(p))); var_c[norm(v)].add(c)
        dbnames.append(re.sub(r"\b(19|20)\d\d\b", "", norm(nm)))
        for tr, lab in zip(TASTE, (b, t, ac)):
            if lab not in (None, "Unknown", "Not applicable"):
                cvp[(v, c, p)][tr][lab] += 1; cvc[(v, c)][tr][lab] += 1
    big = "\n".join(dbnames)

    rows = load(a.run)
    Ar = [r for r in rows if r["eval"] == "A"]; Br = [r for r in rows if r["eval"] == "B"]
    L = []; P = L.append
    P(f"# Uncork card evals v2: Gemma without Kotlin interference {a.label}\n")
    P(f"Calls: {len(rows)} (Eval A {len(Ar)}, Eval B {len(Br)}). Every failure below is Gemma's. PASS/FAIL come from DB lookups; UNVERIFIED = needs adjudication (queue file).\n")

    # ============================ EVAL A ============================
    recs = []; fmt = collections.Counter(); per_resp = []
    for r in Ar:
        m = Am[r["case_id"]]; crit = m["payload_dict"]
        rl, strict = recs_from_raw(r["raw_response"])
        fmt["strict_json"] += strict; fmt["replies"] += 1
        fmt["exactly_three"] += len(rl) == 3
        shown = len(r.get("cards") or [])
        resp = {"case": r["case_id"], "kind": m["kind"], "n_recs": len(rl), "shown": shown, "verdicts": []}
        for rec in rl:
            fmt["recs"] += 1
            keys = set(rec)
            fmt["rec_all_four_keys"] += all(k in rec for k in FOUR)
            fmt["rec_extra_keys"] += bool(keys - set(FOUR))
            for k in FOUR:
                v = rec.get(k, "<missing>")
                if v is None: fmt[f"{k}_null"] += 1
                elif v == "<missing>": fmt[f"{k}_missing"] += 1
                elif norm(v) in NULLISH: fmt[f"{k}_placeholder_string"] += 1
            name, ctry_raw, prov, var = rec.get("name"), rec.get("country"), rec.get("province"), rec.get("variety")
            ctry = canon_country(ctry_raw, countries) if present(ctry_raw) else None
            checks = {}   # criterion -> ok / fail / unverified
            if present(crit["type"]):
                t = V2T.get(var) if present(var) else None
                checks["type"] = "unverified" if t is None else ("ok" if t == crit["type"] else "fail")
            if present(crit["country"]):
                checks["country"] = "fail" if not ctry else ("ok" if ctry == crit["country"] else "fail")
            if present(crit["province"]):
                checks["province"] = "fail" if not present(prov) else ("ok" if norm(prov) == norm(crit["province"]) else "fail")
            elif present(crit["country"]) and present(prov):
                cs = prov_c.get(norm(prov))
                checks["province_in_country"] = "unverified" if not cs else ("ok" if crit["country"] in cs else "fail")
            for tr in TASTE:
                if present(crit[tr]):
                    c = None
                    if present(var) and ctry:
                        c = (cvp.get((var, ctry, prov), {}).get(tr) if present(prov) else None) or cvc.get((var, ctry), {}).get(tr)
                    if not c: checks[tr] = "unverified"
                    else:
                        share = c[crit[tr]] / sum(c.values())
                        checks[tr] = "ok" if share >= .25 else "fail"
            verdict = "FAIL" if "fail" in checks.values() else ("UNVERIFIED" if "unverified" in checks.values() else "PASS")
            nm = name or ""
            nkind = ("missing" if not present(nm) else "grape_only" if norm(nm) in varieties or (present(var) and norm(nm) == norm(var)) else
                     "grape_dash_estate" if re.match(r"^[^-]+-.+", nm) and (norm(nm.split("-")[0]) in varieties) else
                     "found_in_db_names" if len(norm(nm)) > 4 and norm(nm) in big else "not_found_in_db")
            fmt["name_" + nkind] += 1
            real_pair = present(var) and ctry and present(prov) and (norm(var), ctry, norm(prov)) in pairs
            rec_out = {"case": r["case_id"], "kind": m["kind"], "n_criteria": m["n_criteria"], "name": name, "country": ctry_raw,
                       "province": prov, "variety": var, "checks": checks, "verdict": verdict, "name_kind": nkind,
                       "variety_province_pair_in_db": real_pair, "criteria": {k: v for k, v in crit.items() if present(v)}}
            recs.append(rec_out); resp["verdicts"].append(verdict)
        per_resp.append(resp)

    n = len(Ar); rc = fmt["recs"]
    P("## Eval A: card list (Call 1)\n")
    P("### Does Gemma follow the output format?\n")
    P(f"- Reply is strictly valid JSON: **{fmt['strict_json']} of {n}** ({pct(fmt['strict_json'], n)})")
    P(f"- Exactly three wines (as asked): {fmt['exactly_three']} of {n}")
    P(f"- Every wine has all four keys: {fmt['rec_all_four_keys']} of {rc}; extra keys written: {fmt['rec_extra_keys']}")
    P("- Missing info written as: " + "; ".join(f"{k}: null {fmt[k+'_null']}, 'Unknown'-style string {fmt[k+'_placeholder_string']}, key missing {fmt[k+'_missing']}" for k in FOUR) + "  (prompt asks for null)")
    P(f"- Cards actually shown to the user: {sum(x['shown'] for x in per_resp)}; responses showing no cards: {sum(x['shown'] == 0 for x in per_resp)} of {n}\n")

    P("### Does each wine fit what the user selected? (the main test)\n")
    real_cases = [x for x in recs if x["kind"] == "derived_from_row"]
    vc = collections.Counter(x["verdict"] for x in real_cases); tot = len(real_cases)
    P(f"- Wines on real-criteria cases: {tot}. **PASS {vc['PASS']} ({pct(vc['PASS'], tot)}), FAIL {vc['FAIL']} ({pct(vc['FAIL'], tot)}), UNVERIFIED {vc['UNVERIFIED']} ({pct(vc['UNVERIFIED'], tot)})**")
    P("  - PASS: every selection verified against the DB. FAIL: at least one selection clearly broken. UNVERIFIED: nothing broken, but a grape/place/taste could not be checked (queued for adjudication).")
    rr = [x for x in per_resp if x["kind"] == "derived_from_row"]
    P(f"- Responses where **all** returned wines pass: {sum(bool(x['verdicts']) and all(v == 'PASS' for v in x['verdicts']) for x in rr)} of {len(rr)}; at least one passes: {sum('PASS' in x['verdicts'] for x in rr)}; at least one FAILS: {sum('FAIL' in x['verdicts'] for x in rr)}\n")
    P("| Selection | Applied to | OK | Failed | Could not verify |\n|---|---|---|---|---|")
    for key, lab in (("type", "Type (via variety)"), ("country", "Country"), ("province", "Province"), ("province_in_country", "Province inside chosen country"),
                     ("body", "Body"), ("tannin", "Tannin"), ("acidity", "Acidity")):
        c = collections.Counter(x["checks"][key] for x in real_cases if key in x["checks"])
        d = sum(c.values())
        if d: P(f"| {lab} | {d} | {c['ok']} ({pct(c['ok'], d)}) | {c['fail']} ({pct(c['fail'], d)}) | {c['unverified']} ({pct(c['unverified'], d)}) |")
    bn = collections.defaultdict(lambda: [0, 0])
    for x in real_cases: bn[x["n_criteria"]][1] += 1; bn[x["n_criteria"]][0] += x["verdict"] == "PASS"
    P("\n- PASS rate by number of selections: " + ", ".join(f"{k}: {pct(v[0], v[1])} (n={v[1]})" for k, v in sorted(bn.items())))
    fails = collections.Counter((k, "fail") for x in real_cases for k, v in x["checks"].items() if v == "fail")
    P("- Most frequent failures: " + ", ".join(f"{k[0]} x{v}" for k, v in fails.most_common(4)))
    cw = [x for x in real_cases if x["checks"].get("country") == "fail" and x["country"]]
    P("- Wrong countries returned (asked -> got): " + ", ".join(f"{k[0]} -> {k[1]} x{v}" for k, v in collections.Counter((x['criteria']['country'], x['country']) for x in cw).most_common(5)))
    P("\n### Are the wines real?\n")
    nk = collections.Counter(x["name_kind"] for x in recs)
    P(f"- Names: {dict(nk)}. `grape_only` = just a grape (not a wine); `grape_dash_estate` = made-up mashup like 'Syrah-Chateau Margaux'; `found_in_db_names` = the name appears inside a DB wine name; `not_found_in_db` = needs a web/knowledge check.")
    P(f"- Variety + province + country together appear in the DB: {sum(x['variety_province_pair_in_db'] for x in recs)} of {len(recs)}")
    P("\n### Special cases (no database answer expected)\n")
    for kind in ("conflict", "rare_combo", "all_skipped"):
        for x in [y for y in per_resp if y["kind"] == kind]:
            cr = {k: v for k, v in Am[x["case"]]["payload_dict"].items() if v != "Unknown"}
            P(f"- {kind} {cr or 'no selections'}: {x['n_recs']} wine(s) returned" + ("; names: " + ", ".join(str(r_['name']) for r_ in recs if r_['case'] == x['case']) if x['n_recs'] else ""))

    # adjudication queue
    q = [x for x in recs if x["verdict"] == "UNVERIFIED" or x["name_kind"] in ("not_found_in_db", "grape_dash_estate")]
    with open(os.path.join(a.out, "adjudication_queue.jsonl"), "w", encoding="utf-8") as f:
        for x in q: f.write(json.dumps({**x, "ask": "Does this wine exist? Do name/variety/province agree? Does it fit the selections? Give source or reasoning."}, ensure_ascii=False) + "\n")
    P(f"\n- Adjudication queue written: {len(q)} wines (`adjudication_queue.jsonl`): web search or knowledge check, with evidence saved per verdict.")

    # ============================ EVAL B ============================
    P("\n## Eval B: detail screen (Call 2)\n")
    st = collections.Counter(); out = []; bad_examples = []
    for r in Br:
        m = Bm[r["case_id"]]
        mm = re.search(r"\[WINE_DETAILS\](.*?)\[/WINE_DETAILS\]", r["raw_response"] or "", re.S)
        obj, ok = (strict_json(mm.group(1).strip()) if mm else (None, False))
        st["wrapper"] += bool(mm); st["json"] += ok
        obj = obj if isinstance(obj, dict) else {}
        for f_, al in VOCAB.items():
            if f_ in obj:
                st[f_ + "_n"] += 1; st[f_ + "_ok"] += obj[f_] in al
                if obj[f_] not in al: bad_examples.append(f"{f_}: {obj[f_]}")
        for f_ in obj:
            if norm(obj[f_]) in NULLISH: st["placeholder"] += 1
        out.append({"case": r["case_id"], "kind": m["kind"], "obj": obj})
    nb = len(Br)
    P(f"- [WINE_DETAILS] wrapper present: {st['wrapper']} of {nb}; strictly valid JSON: {st['json']} of {nb}; placeholder values written: {st['placeholder']}")
    P("- **Labels shown to the user exactly as Gemma wrote them** (no clean-up any more): " + ", ".join(f"{f_} {st[f_+'_ok']}/{st[f_+'_n']} in the allowed list" for f_ in ("body", "tannin", "acidity")) + f"; sweetness (still cleaned up) {st['sweetness_ok']}/{st['sweetness_n']}")
    if bad_examples: P(f"- Off-list labels users would now see: {collections.Counter(bad_examples).most_common(8)}")
    real_o = [o for o in out if o["kind"] == "real_name"]; fake_o = [o for o in out if o["kind"] == "invented_name"]
    P("\n| Field | Cases | Match DB | Wrong | Left out | Right when filled | Right overall |\n|---|---|---|---|---|---|---|")
    for f_ in ("winery", "body", "tannin", "acidity"):
        c = collections.Counter()
        for o in real_o:
            m = Bm[o["case"]]
            if f_ not in m["gemma_should_fill"]: continue
            v = o["obj"].get(f_); tr = m["hidden_truth"][f_]
            if not present(v): c["omit"] += 1
            elif f_ == "winery": c["match" if norm(v) == norm(tr) or norm(tr) in norm(v) or norm(v) in norm(tr) else "wrong"] += 1
            else: c["match" if v == tr else "wrong"] += 1
        d = sum(c.values()); fl = c["match"] + c["wrong"]
        P(f"| {f_.title()} | {d} | {c['match']} | {c['wrong']} | {c['omit']} | {pct(c['match'], fl)} | {pct(c['match'], d)} |")
    hc_parts = []
    for f_ in TASTE:
        c = collections.Counter()
        for o in real_o:
            m = Bm[o["case"]]
            if f_ in m["high_confidence_traits"] and f_ in m["gemma_should_fill"]:
                v = o["obj"].get(f_)
                c["left out" if not present(v) else ("match" if v == m["hidden_truth"][f_] else "wrong")] += 1
        hc_parts.append(f"{f_}: {c['match']} match / {c['wrong']} wrong / {c['left out']} left out")
    P("\n**High-confidence subset** (review text states the trait): " + "; ".join(hc_parts))
    pc = sum(1 for o in real_o for t in Bm[o["case"]]["preset_by_user"] if t in o["obj"] and o["obj"][t] != Bm[o["case"]]["known_facts_sent_to_gemma"][t])
    pn = sum(len(Bm[o["case"]]["preset_by_user"]) for o in real_o)
    P(f"\n- User-selected traits that Gemma rewrote: {pc} of {pn}")
    iw = sum(present(o["obj"].get("winery")) for o in fake_o)
    P(f"- **Invented wine names:** made-up winery written {iw} of {len(fake_o)}; avg taste traits filled {statistics.mean(sum(present(o['obj'].get(t)) for t in TASTE) for o in fake_o):.1f} of 3")

    P(f"\n## Speed\n- Card list median {statistics.median(r['ms'] for r in Ar)/1000:.1f}s; detail median {statistics.median(r['ms'] for r in Br)/1000:.1f}s")
    P("\n## Caveats\n- Taste truth is the DB's keyword-derived labels (noisy): 'ok' = at least 25% of the DB's labelled rows for that variety+place carry the label.\n- UNVERIFIED is not failure: it needs the adjudication pass.\n- A DB miss never proves a wine is fake; the DB lists only reviewed wines.")
    open(os.path.join(a.out, "REPORT_V2.md"), "w", encoding="utf-8").write("\n".join(L))
    json.dump(recs, open(os.path.join(a.out, "A_scored.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("\n".join(L))


if __name__ == "__main__":
    main()
