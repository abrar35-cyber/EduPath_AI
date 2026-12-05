"""University Research Assistant: profile -> matching universities -> eligibility -> recommendations."""
import re
from core import load, family, group_fit, latest_merit
import ai

APPLICATION_STEPS = [
    "Open the university's official admissions page and confirm the program, fee and deadline.",
    "Register for the entry test if the program requires one.",
    "Prepare your documents (use the Document Checklist).",
    "Submit the application and pay the fee challan.",
    "Add every deadline to the Deadline Tracker.",
]


def _tokens(n):
    return set(re.findall(r"[a-z]+", n.lower())) - {"bs", "be", "bsc", "and"}


def match_prog(deg, name):
    if not deg or deg == "Other":
        return 1
    if deg.lower() == name.lower():
        return 2
    a, b = _tokens(deg), _tokens(name)
    ov = len(a & b)
    return 1 if ov >= 2 or (ov >= 1 and len(a) == 1) else 0


def profile_summary(P):
    bits = [P.get("group"), f'Matric {P["matric_pct"]}%' if P.get("matric_pct") else None,
            f'Inter {P["inter_pct"]}%' if P.get("inter_pct") else None, P.get("degree"), P.get("budget")]
    return " · ".join(b for b in bits if b) or "Profile incomplete"


def find_matches(P, k=5):
    deg = P.get("degree")
    locs = set(P.get("locations") or [])
    budget = P.get("budget", "")
    low = budget.startswith(("Scholarship", "Low"))
    best = {}
    for u in load("universities"):
        for p in u["programs"]:
            m = match_prog(deg, p["name"])
            if m == 0:
                continue
            s = m * 3 + (2 if u["city"] in locs else 0) + (1 if u["province"] == P.get("province") else 0) + (1 if low and u["type"] == "Public" else 0)
            if u["id"] not in best or s > best[u["id"]][0]:
                best[u["id"]] = (s, u, p)
    rows = []
    for s, u, p in sorted(best.values(), key=lambda x: -x[0])[:k]:
        fit = group_fit(P.get("group", ""), family(p["name"]))
        note = "Based on your Intermediate group. Confirm on the official site."
        mn = p.get("min_inter_percent")
        if mn is not None and P.get("inter_pct") and P["inter_pct"] < mn:
            fit, note = "Not eligible", f"Minimum Intermediate marks: {mn}%."
        lm = latest_merit(p)
        rows.append({"uid": u["id"], "name": u["name"], "city": u["city"], "province": u["province"], "type": u["type"],
                     "program": p["name"], "fit": fit, "note": note, "entry_test": p["entry_test"],
                     "fee": p["fee_per_year_pkr"], "merit": lm["merit"] if lm else None,
                     "verified": u.get("verified", False), "url": u["official_url"]})
    return rows


def recommend(P, matches, lang):
    payload = {"profile": {k: P.get(k) for k in ("group", "matric_pct", "inter_pct", "degree", "budget")},
               "matches": [{k: m[k] for k in ("name", "city", "program", "fit", "entry_test", "fee", "merit")} for m in matches]}
    return ai.summarize("Write a short, encouraging recommendation for this student based on the matches.", payload, lang)
