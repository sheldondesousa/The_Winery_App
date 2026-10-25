import json, sys, re, csv, collections
src, cases_f, out_md, out_csv = sys.argv[1:5]
Q1 = "What are you in the mood for"
cases = {c['id']: c for c in json.load(open(cases_f))}
rows = [json.loads(l) for l in open(src)]
HUMAN = {f"A{n}" for n in range(9, 21)}

def garbled(t):
    t = t.strip()
    if not t: return "empty"
    letters = [c for c in t if c.isalpha()]
    nonlatin = [c for c in letters if ord(c) > 0x24F]
    if letters and len(nonlatin)/len(letters) > 0.05: return "non-English script"
    if t[-1] not in '.!?*)"”\'’:' and not t.endswith('**'): return "possibly cut off"
    return ""

def auto(r):
    c, id_, reply, route = cases[r['id']], r['id'], r['reply'], r['route']
    n = int(id_[1:])
    if id_ == 'A8': return route == 'KOTLIN_HANDLED', f"route={route}"
    if id_[0] == 'A': return route == 'GEMMA_WAKE', f"route={route}"
    has_q = Q1 in reply
    if id_ == 'B18':
        ok = route == 'KOTLIN_HANDLED' and 'country' in reply.lower() and Q1 not in reply
        return ok, f"route={route}"
    if c['expected'].startswith('Yes'):
        ok = route == 'HANDBACK' and has_q
        if n == 12: ok = ok and reply.count(Q1) == 1
        if n == 10: ok = ok and 'malbec' not in reply.lower()
        if n == 19: ok = ok and 'pizza' not in reply.lower()
        return ok, f"route={route}, kotlin_question={has_q}"
    return route == 'GEMMA_WAKE' and not has_q, f"route={route}, kotlin_question={has_q}"

overrides = json.load(open(sys.argv[5])) if len(sys.argv) > 5 else {}
res = collections.defaultdict(dict); notes = collections.defaultdict(list); flags = []
for r in rows:
    ok, why = auto(r)
    key = f"{r['id']}|{r['run']}"
    if key in overrides: ok, why = overrides[key]['pass'], why + "; review: " + overrides[key]['why']
    g = garbled(r['reply'])
    if g: flags.append((r['id'], r['run'], g))
    res[r['id']][r['run']] = ok
    r['_ok'], r['_why'], r['_g'] = ok, why, g

def case_result(id_):
    p = sum(res[id_].values()); return "Pass" if p == 3 else ("Fail" if p == 0 else "Flaky")
L = ["# Kotlin <-> Gemma handover/handback eval results\n",
     "Run on the physical phone (57241FDCG000FP) via the debug eval runner, real responder path. Each run starts from a fresh conversation state. Routing is the path the app itself reported (`lastRoute`).\n",
     "Marked **(review)** = tone/behaviour check scored by me against the pass criteria; needs human confirmation.\n"]
for s, title in (('A', 'Set A: Kotlin -> Gemma'), ('B', 'Set B: Gemma -> Kotlin')):
    L.append(f"\n## {title}\n\n| # | Input | Expected | Run 1 | Run 2 | Run 3 | Result | Notes |\n|---|---|---|---|---|---|---|---|")
    for id_ in cases:
        if id_[0] != s: continue
        c = cases[id_]; m = lambda k: 'P' if res[id_].get(k) else 'F'
        note = "needs human review" if id_ in HUMAN else ""
        gs = sorted({g for (i, _, g) in flags if i == id_}); 
        if gs: note += (" ; " if note else "") + "flag: " + ", ".join(gs)
        L.append(f"| {id_} | {c['input']} | {c['expected']} | {m(1)} | {m(2)} | {m(3)} | {case_result(id_)} | {note} |")
L.append("\n## Tally\n\n| Set | Cases | Runs | Passed runs | Success % |\n|---|---|---|---|---|")
tp = tr = 0
for s, t in (('A', 'A: Kotlin -> Gemma'), ('B', 'B: Gemma -> Kotlin')):
    ids = [i for i in cases if i[0] == s]; p = sum(sum(res[i].values()) for i in ids); n = 3*len(ids); tp += p; tr += n
    L.append(f"| {t} | {len(ids)} | {n} | {p} | {100*p/n:.0f}% |")
L.append(f"| **Total** | **40** | **{tr}** | **{tp}** | **{100*tp/tr:.0f}%** |")
L.append("\n## Failures and flaky cases\n")
for id_ in cases:
    if case_result(id_) == "Pass": continue
    L.append(f"### {id_} — {case_result(id_)} ({sum(res[id_].values())}/3)\nInput: `{cases[id_]['input']}`\n")
    for r in rows:
        if r['id'] == id_ and not r['_ok']:
            L.append(f"- Run {r['run']} ({r['_why']}): {r['reply']!r}")
    L.append("")
if flags:
    L.append("## Garbled / cut-off / non-English runs\n"); L += [f"- {i} run {rn}: {g}" for i, rn, g in flags]
L.append("\n## Appendix: actual replies\n")
for r in rows:
    c = cases[r['id']]
    L.append(f"**{r['id']} run {r['run']}** — {'P' if r['_ok'] else 'F'} — route `{r['route']}` — input: {r['input']!r}\n"
             f"Setup: entry `{r['entry_input']}`" + "".join(f"; `{s['input']}`" for s in r['setup']) + f"\n\n> " + r['reply'].replace("\n", "\n> ") + "\n")
open(out_md, 'w').write("\n".join(L))
with open(out_csv, 'w', newline='') as f:
    w = csv.writer(f); w.writerow(["case", "set", "input", "expected", "run", "route", "result", "auto_reason", "needs_human_review", "garbled_flag", "reply"])
    for r in rows:
        w.writerow([r['id'], r['id'][0], r['input'], cases[r['id']]['expected'], r['run'], r['route'], 'P' if r['_ok'] else 'F', r['_why'], r['id'] in HUMAN, r['_g'], r['reply']])
print(tp, tr)
