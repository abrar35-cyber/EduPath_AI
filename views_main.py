"""Pages: Home, Profile wizard, Universities, Merit Calculator, Compare."""
import streamlit as st
from core import (load, uni_by_id, idx, family, latest_merit, pct, formula_for, aggregate, completion, days_left, go, open_uni,
                  uni_item, toggle_save, is_saved, add_deadline_item, persist, t, PROVINCES, CITIES, GROUPS, BUDGETS,
                  INCOMES, DEGREES, INTERESTS, BUD_MAX)
from ui import md, esc, badge, card, header, bar, timeline, empty, pill, banner, AI_NOTE
import agent
import ai

FIT_KIND = {"Likely eligible": "green", "Maybe": "orange", "Not eligible": "red"}


# ------------------------------------------------------------------ Home
def home():
    S = st.session_state
    P = S.profile
    md(f'<div class="hero-grad"><div class="brand">EduPath {badge("AI Powered", "glass")}</div>'
       f'<p>{esc(t("Your journey from Intermediate to University starts here."))}</p></div>')
    a, b = st.columns(2)
    with a:
        card(f'<div class="chip chip-teal">🎓</div><h4>{esc(t("Find your future"))}</h4><p>{esc(t("Discover degrees and universities."))}</p>', "tint-g")
    with b:
        card(f'<div class="chip chip-indigo">🤖</div><h4>{esc(t("AI guidance"))}</h4><p>{esc(t("Get personalized study advice."))}</p>', "tint-b")

    greet = t("Assalam-o-Alaikum! Ready to plan your future?")
    nm = P.get("name", "")
    st.subheader(greet.replace("!", f", {nm}!", 1) if nm else greet)

    c1, c2 = st.columns(2)
    p = completion(P)
    with c1:
        msg = "Your profile is ready." if p == 100 else "Complete your profile for better guidance."
        card(f'<b>{esc(t("Profile completion"))}</b><div class="big">{p}%</div>{bar(p)}<div class="muted" style="margin-top:6px">{msg}</div>')
        if p < 100:
            st.button("Complete profile", key="hp", on_click=go, args=("Profile",), use_container_width=True)
    ups = sorted((d for d in S.deadlines if not d["done"]), key=lambda d: d["date"])[:3]
    with c2:
        rows = "".join(f'<div class="row" style="padding:6px 0"><span>{esc(d["title"])}</span>{pill(days_left(d["date"]))}</div>' for d in ups)
        card(f'<b>{esc(t("Upcoming Deadlines"))}</b>{rows or "<div class=muted>No deadlines yet. Add your first one.</div>"}')
        st.button("Open tracker", key="hd", on_click=go, args=("Deadline Tracker",), use_container_width=True)

    acts = [("Calculate Aggregate", "calculate", "Merit Calculator"), ("Explore Universities", "apartment", "Universities"),
            ("Find Scholarships", "workspace_premium", "Scholarships"), ("Ask AI Advisor", "smart_toy", "AI Advisor")]
    cols = st.columns(2)
    for i, (lbl, ic, pg) in enumerate(acts):
        cols[i % 2].button(t(lbl), icon=f":material/{ic}:", key=f"qa{i}", use_container_width=True, on_click=go, args=(pg,))

    st.subheader("Recommended universities")
    ms = agent.find_matches(P, 3) if P.get("degree") else []
    if not ms:
        card('<div class="muted">Complete your profile (preferred degree) to see recommendations.</div>')
    for m in ms:
        card(f'<div class="row"><b>{esc(m["name"])}</b>{badge(m["fit"], FIT_KIND[m["fit"]])}</div>'
             f'<div class="muted">{esc(m["program"])} · {esc(m["city"])}</div>')
        st.button("View details", key=f"hr{m['uid']}", on_click=open_uni, args=(m["uid"],))

    st.subheader("Your Education Journey")
    steps = ["Complete your student profile", "Explore suitable degree programs", "Find matching universities", "Calculate your aggregate",
             "Prepare for entry tests", "Find scholarships", "Track applications and admission deadlines"]
    timeline([(s, "") for s in steps], done=1 if p == 100 else 0)

    recent = [(k, i) for k, lst in S.saved.items() for i in lst][-3:]
    if recent:
        st.subheader("Recently saved")
        for k, i in recent:
            card(f'<div class="row"><b>{esc(i["name"])}</b>{badge(k, "blue")}</div><div class="muted">{esc(i["sub"])}</div>')
    motto = t("Your future doesn't depend on one result. Let's explore your options.")
    card(f'<div style="text-align:center"><b>{esc(motto)}</b></div>', "tint-g")
    banner(AI_NOTE)


# ------------------------------------------------------------------ Profile
STEPS = ["Personal Information", "Academic Background", "Interests & Career Goals", "Financial Information", "Preferred Study Locations"]


def profile():
    S = st.session_state
    P = S.profile
    step = S.wiz
    header(t("My Profile"), "A few quick steps so we can personalise your guidance.")
    chips = "".join(f'<span class="badge {"green" if i <= step else ""}" style="margin:0 4px 4px 0">{i + 1}. {esc(s)}</span>' for i, s in enumerate(STEPS))
    md(f"<div>{chips}</div>")
    st.progress((step + 1) / len(STEPS), text=f"Step {step + 1} of {len(STEPS)}")
    new = {}
    with st.container(border=True):
        if step == 0:
            new["name"] = st.text_input("Your name", P.get("name", ""), placeholder="e.g. Ali Ahmed")
            new["province"] = st.selectbox("Province", PROVINCES, index=idx(PROVINCES, P.get("province")))
            new["city"] = st.selectbox("City", CITIES, index=idx(CITIES, P.get("city")))
        elif step == 1:
            new["group"] = st.selectbox("Intermediate group", GROUPS, index=idx(GROUPS, P.get("group")))
            c = st.columns([2, 1])
            mo = c[0].number_input("Matric marks obtained", 0, 2000, int(P.get("matric_obt", 0)), key="p_mo")
            mt = c[1].number_input("Out of", 1, 2000, int(P.get("matric_tot", 1100)), key="p_mt")
            new.update(matric_obt=mo, matric_tot=mt, matric_pct=pct(min(mo, mt), mt))
            st.caption(f"Matric percentage: {new['matric_pct']}%")
            c = st.columns([2, 1])
            io = c[0].number_input("Intermediate marks obtained", 0, 2000, int(P.get("inter_obt", 0)), key="p_io")
            it = c[1].number_input("Out of", 1, 2000, int(P.get("inter_tot", 1100)), key="p_it")
            new.update(inter_obt=io, inter_tot=it, inter_pct=pct(min(io, it), it))
            st.caption(f"Intermediate percentage: {new['inter_pct']}%")
        elif step == 2:
            new["interests"] = st.multiselect("Your interests", INTERESTS, default=[x for x in P.get("interests", []) if x in INTERESTS])
            new["degree"] = st.selectbox("Preferred degree", DEGREES, index=idx(DEGREES, P.get("degree")))
            new["career_goal"] = st.text_input("Career goal", P.get("career_goal", ""), placeholder="e.g. Become an AI engineer")
        elif step == 3:
            new["budget"] = st.selectbox("Annual budget", BUDGETS, index=idx(BUDGETS, P.get("budget")))
            new["income"] = st.selectbox("Family income range", INCOMES, index=idx(INCOMES, P.get("income")))
        else:
            opts = CITIES + ["Abroad"]
            new["locations"] = st.multiselect("Preferred study locations", opts, default=[x for x in P.get("locations", []) if x in opts])

    def save():
        P.update(new)
        S.profile = P
        persist()

    c1, c2 = st.columns(2)
    if c1.button("Back", disabled=step == 0, use_container_width=True):
        save()
        S.wiz = step - 1
        st.rerun()
    if step < len(STEPS) - 1:
        if c2.button("Next", type="primary", use_container_width=True):
            save()
            S.wiz = step + 1
            st.rerun()
    elif c2.button("Save my profile", type="primary", use_container_width=True):
        save()
        S.wiz = 0
        go("Home")
        st.toast("Profile saved")
        st.rerun()


# ------------------------------------------------------------------ Universities
def _fmt_fee(p):
    return f'PKR {p["fee_per_year_pkr"]:,}' if p.get("fee_per_year_pkr") else "Check official site"


def _hostel(v):
    return "Available" if v is True else "Not available" if v is False else "Unknown"


def uni_card(u, key):
    ps = u["programs"]
    names = ", ".join(p["name"] for p in ps[:2]) + (f" +{len(ps) - 2} more" if len(ps) > 2 else "")
    fees = [p["fee_per_year_pkr"] for p in ps if p.get("fee_per_year_pkr")]
    fee = f"From PKR {min(fees):,}" if fees else "Check official site"
    vb = badge("Verified data", "green") if u.get("verified") else badge("Verification pending", "orange")
    card(f'<div class="row"><b>{esc(u["name"])}</b>{vb}</div>'
         f'<div class="muted">{esc(u["city"])}, {esc(u["province"])} · {esc(u["type"])} University</div><hr>'
         f'<div class="kv"><div><span>Programs</span><b>{esc(names)}</b></div><div><span>Annual fee</span><b>{esc(fee)}</b></div></div>'
         f'<div class="muted" style="margin-top:8px">Last verified: {esc(u.get("last_verified") or "TODO")}</div>')
    b1, b2 = st.columns([4, 1])
    b1.button("View University Details", key=f"v{key}", on_click=open_uni, args=(u["id"],), use_container_width=True)
    b2.button("♥" if is_saved("Universities", u["id"]) else "♡", key=f"s{key}", on_click=toggle_save, args=("Universities", uni_item(u)), help="Save")


def universities():
    S = st.session_state
    if S.get("uni_sel"):
        return uni_detail(S.uni_sel)
    header(t("Universities"), "Explore universities across Pakistan.")
    unis = load("universities")
    q = st.text_input("Search", placeholder="Search university or degree, e.g. NUST, BS Artificial Intelligence", label_visibility="collapsed")
    with st.expander("Filters"):
        c1, c2 = st.columns(2)
        city = c1.selectbox("City", ["Any"] + sorted({u["city"] for u in unis}))
        prov = c2.selectbox("Province", ["Any"] + sorted({u["province"] for u in unis}))
        typ = c1.selectbox("Type", ["Any", "Public", "Private"])
        prog = c2.selectbox("Program", ["Any"] + sorted({p["name"] for u in unis for p in u["programs"]}))
        bud = BUD_MAX[st.selectbox("Budget per year", list(BUD_MAX))]
        st.caption("Budget only filters programs whose fee is in our data; unknown fees stay visible.")
    res = []
    for u in unis:
        text = (u["name"] + " " + " ".join(p["name"] for p in u["programs"])).lower()
        ps = [p for p in u["programs"] if prog in ("Any", p["name"])]
        if q and q.lower() not in text:
            continue
        if (city != "Any" and u["city"] != city) or (prov != "Any" and u["province"] != prov) or (typ != "Any" and u["type"] != typ) or not ps:
            continue
        if bud and not any(p["fee_per_year_pkr"] is None or p["fee_per_year_pkr"] <= bud for p in ps):
            continue
        res.append(u)
    st.caption(f"{len(res)} universities")
    if not res:
        empty("🔍", "No universities match", "Try removing a filter or searching a different degree.")
    cols = st.columns(2)
    for i, u in enumerate(res):
        with cols[i % 2]:
            uni_card(u, i)


def uni_detail(uid):
    S = st.session_state
    u = uni_by_id(uid)
    st.button("← Back to universities", key="ub", on_click=lambda: S.update(uni_sel=None))
    header(u["name"], f'{u["city"]}, {u["province"]} · {u["type"]} University')
    vb = badge("Verified data", "green") if u.get("verified") else badge("Verification pending", "orange")
    card(f'{vb} <span class="muted">Last verified: {esc(u.get("last_verified") or "TODO")}</span><hr><b>About the university</b><p>{esc(u["about"])}</p>')
    c1, c2 = st.columns(2)
    c1.link_button("Official website", u["official_url"], use_container_width=True)
    c2.button("Remove from saved" if is_saved("Universities", u["id"]) else "Save university", key="usv", on_click=toggle_save,
              args=("Universities", uni_item(u)), use_container_width=True)
    st.subheader("Available degrees")
    for i, p in enumerate(u["programs"]):
        hist = " · ".join(f'{h["year"]}: {h["merit"]}%' for h in p["closing_merit_history"]) or "No closing merit data yet"
        card(f'<b>{esc(p["name"])}</b><hr><div class="kv">'
             f'<div><span>Fee structure</span><b>{esc(_fmt_fee(p))}</b></div><div><span>Entry test</span><b>{esc(p["entry_test"])}</b></div>'
             f'<div><span>Eligibility requirements</span><b>{esc(p["eligibility"])}</b></div><div><span>Hostel availability</span><b>{_hostel(p["hostel"])}</b></div>'
             f'<div><span>Closing merit history</span><b>{esc(hist)}</b></div><div><span>Admission deadline</span><b>{esc(p["deadline"] or "Check official site")}</b></div></div>')
        d = {"id": p["name"], "name": p["name"], "sub": u["name"], "info": p["entry_test"], "deadline": p["deadline"]}
        d["id"] = f'{u["id"]}:{p["name"]}'
        st.button("Remove saved degree" if is_saved("Degrees", d["id"]) else "Save degree", key=f"sd{i}", on_click=toggle_save, args=("Degrees", d))
    with st.expander("Add a deadline for this university"):
        title = st.text_input("Title", f"{u['name']} admission", key="ud_t")
        date = st.date_input("Date", key="ud_d")
        if st.button("Add to Deadline Tracker", key="ud_b", type="primary"):
            add_deadline_item(title, date, "University Admission")
            st.success("Deadline added.")


# ------------------------------------------------------------------ Merit calculator
def chance(agg, merit):
    if merit is None:
        return badge("Merit data needed", "")
    d = agg - merit
    return badge("Good chance", "green") if d >= 2 else badge("Borderline", "orange") if d >= -2 else badge("Low chance", "red")


def merit():
    S = st.session_state
    P = S.profile
    unis = load("universities")
    header("Calculate Your Admission Aggregate", "Enter your academic details to estimate your aggregate merit score.")
    L, R = st.columns(2)
    with L:
        u = next(x for x in unis if x["name"] == st.selectbox("Select university", [x["name"] for x in unis]))
        prog = st.selectbox("Degree program", [p["name"] for p in u["programs"]])
        f = formula_for(u["id"])
        w = f["weights"]
        c = st.columns([2, 1])
        mo = c[0].number_input("Matric marks", 0, 2000, int(P.get("matric_obt", 0)), key="m_mo")
        mt = c[1].number_input("Out of", 1, 2000, int(P.get("matric_tot", 1100)), key="m_mt")
        mp = pct(min(mo, mt), mt)
        st.caption(f"Percentage: {mp}%")
        c = st.columns([2, 1])
        io = c[0].number_input("Intermediate marks", 0, 2000, int(P.get("inter_obt", 0)), key="m_io")
        it = c[1].number_input("Out of", 1, 2000, int(P.get("inter_tot", 1100)), key="m_it")
        ip = pct(min(io, it), it)
        st.caption(f"Percentage: {ip}%")
        c = st.columns([2, 1])
        eo = c[0].number_input("Entry test marks", 0, 2000, 0, key="m_eo")
        et = c[1].number_input("Out of", 1, 2000, 100, key="m_et")
        ep = pct(min(eo, et), et)
        st.caption(f"Percentage: {ep}%")
    agg = aggregate(w, mp, ip, ep)
    sel = next(p for p in u["programs"] if p["name"] == prog)
    lm = latest_merit(sel)
    with R:
        label = "Official aggregate" if f.get("verified") else "Illustrative result — not an official calculation"
        msg = ("You have a good chance of admission!" if lm and agg >= lm["merit"] + 2 else
               "Closing merit data is not available yet for this program. Check the official site." if not lm else "Compare carefully with last year's merit.")
        bars = "".join(f'<div class="muted" style="margin-top:10px">{n}</div><b>{v}%</b>{bar(v)}' for n, v in
                       (("Matric percentage", mp), ("Intermediate percentage", ip), ("Entry test percentage", ep)))
        card(f'<div class="muted">{esc(label)}</div><div class="big" style="color:var(--teal)">{agg}%</div><b>{esc(msg)}</b>{bars}')
        rows = ""
        for p in u["programs"]:
            m = latest_merit(p)
            txt = f'Last year merit: {m["merit"]}% ({m["year"]})' if m else "Last year merit: data needed"
            rows += f'<div class="row" style="padding:6px 0"><div><b>{esc(p["name"])}</b><div class="muted">{esc(txt)}</div></div>{chance(agg, m["merit"] if m else None)}</div>'
        card(f"<b>Past closing merit comparison</b>{rows}")
        fb = badge("Official formula", "green") if f.get("verified") else badge("Verify formula on official website", "orange")
        card(f'<b>University-specific aggregate</b><div class="muted">{esc(f["name"])}: Matric {int(w["matric"] * 100)}% · Intermediate {int(w["inter"] * 100)}% · Entry test {int(w["test"] * 100)}%</div>'
             f'<div style="margin-top:6px">{fb}</div><div class="muted" style="margin-top:6px">Official formula source: {esc(f.get("source_url") or "not added yet")}</div>')
        st.link_button("Open official website", u["official_url"], use_container_width=True)
    banner("Results are estimates. Never treat an aggregate as official unless its formula is marked verified.", "warn")


# ------------------------------------------------------------------ Compare
def facts(u, prog):
    ps = [p for p in u["programs"] if prog == "Any program" or p["name"] == prog]
    if not ps:
        return None
    fees = [p["fee_per_year_pkr"] for p in ps if p.get("fee_per_year_pkr")]
    merits = [m["merit"] for m in (latest_merit(p) for p in ps) if m]
    tests = sorted({p["entry_test"] for p in ps})
    hs = {p.get("hostel") for p in ps}
    dls = sorted(p["deadline"] for p in ps if p.get("deadline"))
    return {"Location": f'{u["city"]}, {u["province"]}', "Type": u["type"],
            "Programs": f"{len(ps)} program(s)" if prog == "Any program" else prog,
            "Annual fee": f"From PKR {min(fees):,}" if fees else "Data needed",
            "Merit": f"{max(merits)}%" if merits else "Data needed", "Entry test": ", ".join(tests),
            "Hostel": "Available" if True in hs else "Not available" if hs == {False} else "Unknown",
            "Deadline": dls[0] if dls else "Data needed"}


def compare():
    S = st.session_state
    header(t("Compare Universities"), "Select 2–4 universities to compare side by side.")
    unis = load("universities")
    sel = st.multiselect("Universities", [u["name"] for u in unis], max_selections=4)
    prog = st.selectbox("Program to compare", ["Any program"] + sorted({p["name"] for u in unis for p in u["programs"]}))
    if len(sel) < 2:
        empty("⚖️", "Pick at least two universities", "Choose 2–4 universities above to see them side by side.")
        return
    chosen = [u for u in unis if u["name"] in sel]
    table = {u["name"]: facts(u, prog) for u in chosen}
    keys = ["Location", "Type", "Programs", "Annual fee", "Merit", "Entry test", "Hostel", "Deadline"]
    head = "".join(f"<th>{esc(n)}</th>" for n in table)
    body = "".join(f"<tr><td>{k}</td>" + "".join(f'<td>{esc(v[k]) if v else "Not offered"}</td>' for v in table.values()) + "</tr>" for k in keys)
    md(f'<div class="cmp"><table><thead><tr><th>Criteria</th>{head}</tr></thead><tbody>{body}</tbody></table></div>')
    if st.button("Generate AI summary", type="primary"):
        with st.spinner("Comparing..."):
            txt, err = ai.summarize("Compare these universities for a student and mention what to verify.", table, S.lang)
        S.cmp_summary = err and f"⚠️ {err}" or txt
    if S.get("cmp_summary"):
        card(f'<b>AI comparison summary</b><p style="margin-top:6px;color:var(--navy)">{esc(S.cmp_summary)}</p>')
