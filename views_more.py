"""Pages: AI Advisor, AI Chat, AI Agent, Scholarships, Entry Tests, Deadlines, Checklist, Roadmap, Saved, Settings, Explore."""
import calendar
import csv
import datetime as dt
import json
from pathlib import Path
import streamlit as st
from core import (load, idx, days_left, go, open_uni, toggle_save, is_saved, add_deadline_item, persist, t, family,
                  INCOMES, DEGREES, PROVINCES, ROOT)
from ui import md, esc, badge, card, header, bar, timeline, empty, pill, banner, AI_NOTE
import ai
import agent

FIT_KIND = {"Likely eligible": "green", "Maybe": "orange", "Not eligible": "red"}
DISCLAIMER = "AI guidance can be wrong. Verify on the official website."


# ------------------------------------------------------------------ Explore
EXPLORE = [("Universities", "apartment", "Browse university data."), ("Merit Calculator", "calculate", "Estimate your admission aggregate."),
           ("Scholarships", "workspace_premium", "Check scholarships you may qualify for."), ("Entry Test Guide", "menu_book", "Know which entry test you need."),
           ("Compare Universities", "compare_arrows", "Compare 2–4 universities side by side."), ("Career Roadmap", "route", "See the path from degree to career."),
           ("AI Chat", "chat_bubble", "Chat freely about your next step."), ("AI Agent", "smart_toy", "Let EduPath research universities for you."),
           ("Document Checklist", "checklist", "Track your admission documents."), ("Saved Items", "bookmark", "Your saved universities and plans.")]


EMO = {"Universities": "🏛️", "Merit Calculator": "🧮", "Scholarships": "🏅", "Entry Test Guide": "📝", "Compare Universities": "⚖️",
       "Career Roadmap": "🧭", "AI Chat": "💬", "AI Agent": "🤖", "Document Checklist": "✅", "Saved Items": "🔖"}
TONES = ["teal", "indigo", "orange", "pink", "sky"]


def explore():
    header(t("Explore"), "Everything EduPath can help you with.")
    cols = st.columns(2)
    for i, (pg, ic, d) in enumerate(EXPLORE):
        with cols[i % 2]:
            card(f'<div class="chip chip-{TONES[i % 5]}">{EMO[pg]}</div><h4>{esc(t(pg))}</h4><p>{esc(d)}</p>')
            st.button(f"Open {t(pg)}", key=f"ex{i}", icon=f":material/{ic}:", on_click=go, args=(pg,), use_container_width=True)


# ------------------------------------------------------------------ AI Advisor
SUGGEST = ["Which degree should I choose after ICS?", "Can I get admission with 65% marks?",
           "Which universities offer BS Artificial Intelligence?", "What are my career options after FSc?"]


def _set_q(q):
    st.session_state.adv_q = q


def advisor():
    S = st.session_state
    header("Your Personal AI Education Advisor", "Ask about degrees, universities and admissions. Answers use our university data.")
    q = st.text_area("What are you confused about?", key="adv_q", height=90, placeholder="Type your question in English or Roman Urdu")
    c1, c2 = st.columns(2)
    ask = c1.button("Ask advisor", type="primary", use_container_width=True)
    rec = c2.button("Recommend from my profile", use_container_width=True, disabled=not S.profile)
    md('<div class="muted">Try asking:</div>')
    for i, s in enumerate(SUGGEST):
        st.button(s, key=f"sg{i}", on_click=_set_q, args=(s,), use_container_width=True)
    question = None
    if ask and q.strip():
        question = q.strip()
    elif rec:
        question = "Based on my profile, which degrees and universities suit me, and what should I do next?"
    if question:
        with st.spinner("Thinking..."):
            S.advisor = {"q": question, "res": ai.advise(question, S.profile, S.lang)}
    A = S.advisor
    if not A:
        return
    r = A["res"]
    st.caption(f"Question: {A['q']}")
    if r.get("error"):
        st.error(r["error"])
        return
    card(f'<b>Direct answer</b><p style="margin-top:6px;color:var(--navy)">{esc(r.get("direct_answer", ""))}</p>', "tint-g")
    if r.get("explanation"):
        card(f'<b>Explanation</b><p style="margin-top:6px;color:var(--navy)">{esc(r["explanation"])}</p>')
    if r["next_steps"]:
        card("<b>Recommended next steps</b><ol>" + "".join(f"<li>{esc(s)}</li>" for s in r["next_steps"]) + "</ol>")
    if r.get("sources"):
        st.markdown("**Relevant university links**")
        cols = st.columns(min(3, len(r["sources"])))
        for i, u in enumerate(r["sources"][:3]):
            cols[i % len(cols)].link_button(u["name"], u["official_url"], use_container_width=True)
        card("<b>Sources used</b>" + "".join(
            f'<div class="muted">{esc(u["name"])} — data last verified: {esc(u.get("last_verified") or "TODO")}</div>' for u in r["sources"]))
    st.caption(DISCLAIMER)


# ------------------------------------------------------------------ AI Chat
PROMPTS = ["Which degree is best after ICS?", "Explain the MDCAT in simple words", "Scholarships for low-income students", "Compare NUST and FAST for computer science"]


def _clear_chat():
    st.session_state.chat = []


def _fb(i):
    S = st.session_state
    m = S.chat[i]
    prev = S.chat[i - 1]["content"] if i else ""
    try:
        f = ROOT / "feedback.csv"
        with open(f, "a", newline="", encoding="utf-8") as fh:
            csv.writer(fh).writerow([dt.datetime.now().isoformat(), "up" if S.get(f"fb{i}") == 1 else "down", prev[:200], m["content"][:300]])
    except Exception:
        pass


def _set_lang():
    st.session_state.lang = "ur" if st.session_state.get("chat_lang") == "Roman Urdu" else "en"
    persist()


def chat():
    S = st.session_state
    header("Ask anything about your next step", "Free conversation about education, careers, admissions and scholarships.")
    card('<div class="row" style="justify-content:flex-start;gap:12px"><div class="chip chip-indigo">💬</div>'
         '<div><b>EduPath AI Chat</b><div class="muted">Answers use our university data. Always verify on official websites.</div></div></div>', "tint-b")
    c1, c2 = st.columns([2, 1])
    c1.segmented_control("Reply language", ["English", "Roman Urdu"], default="Roman Urdu" if S.lang == "ur" else "English",
                         key="chat_lang", on_change=_set_lang)
    c2.button("Clear conversation", icon=":material/delete:", on_click=_clear_chat, use_container_width=True)
    pending = None
    if not S.chat:
        md('<div class="muted">Suggested prompts</div>')
        with st.container(key="prompts"):
            for i, p in enumerate(PROMPTS):
                if st.button(p, key=f"pp{i}", use_container_width=True):
                    pending = p
    for i, m in enumerate(S.chat):
        with st.chat_message(m["role"]):
            st.markdown(m["content"])
            if m["role"] == "assistant":
                if m.get("sources"):
                    st.caption("Sources: " + " · ".join(f"[{x['name']}]({x['url']})" for x in m["sources"]))
                a, b = st.columns([1, 3])
                with a.popover("Copy"):
                    st.code(m["content"], language=None)
                with b:
                    st.feedback("thumbs", key=f"fb{i}", on_change=_fb, args=(i,))
    st.caption(DISCLAIMER)
    q = st.chat_input("Ask EduPath AI...") or pending
    if q:
        S.chat.append({"role": "user", "content": q})
        with st.spinner("Thinking..."):
            text, src, err = ai.chat_reply(S.chat, S.profile, S.lang)
        S.chat.append({"role": "assistant", "content": text or f"⚠️ {err}", "sources": src if text else []})
        st.rerun()


# ------------------------------------------------------------------ AI Agent
AGENT_STEPS = [("Understanding your profile", "Analyzing marks, interests and budget."), ("Finding universities", "Searching matching institutions."),
               ("Checking eligibility", "Comparing admission requirements."), ("Preparing recommendations", "Presenting your best-matching options.")]


def _save_agent():
    S = st.session_state
    for m in S.agent["matches"]:
        if not is_saved("Universities", m["uid"]):
            S.saved["Universities"].append({"id": m["uid"], "name": m["name"], "sub": f'{m["city"]}, {m["province"]}', "info": m["program"], "deadline": None})
    persist()


def agent_page():
    S = st.session_state
    P = S.profile
    header("University Research Assistant", "EduPath works through your profile step by step. You stay in control.")
    timeline(AGENT_STEPS)
    if not P.get("degree"):
        empty("🧭", "Complete your profile first", "The assistant needs your marks and preferred degree.")
        st.button("Go to profile", on_click=go, args=("Profile",))
        return
    if st.button("Run research assistant", type="primary", use_container_width=True):
        with st.status("Researching...", expanded=True) as s:
            st.write(f"✓ {AGENT_STEPS[0][0]}: {agent.profile_summary(P)}")
            matches = agent.find_matches(P, 5)
            st.write(f"✓ {AGENT_STEPS[1][0]}: {len(matches)} matches")
            st.write(f"✓ {AGENT_STEPS[2][0]}")
            text, err = agent.recommend(P, matches, S.lang)
            st.write(f"✓ {AGENT_STEPS[3][0]}")
            s.update(label="Research complete", state="complete")
        S.agent = {"matches": matches, "summary": text, "err": err}
    A = S.agent
    if not A:
        return
    if A["summary"]:
        card(f'<b>Recommendation</b><p style="margin-top:6px;color:var(--navy)">{esc(A["summary"])}</p>', "tint-g")
    elif A["err"]:
        st.warning(A["err"])
    if not A["matches"]:
        empty("🔍", "No matches found", "Try a different preferred degree.")
    for m in A["matches"]:
        fee = f'PKR {m["fee"]:,}' if m["fee"] else "Check official site"
        card(f'<div class="row"><b>{esc(m["name"])}</b>{badge(m["fit"], FIT_KIND[m["fit"]])}</div>'
             f'<div class="muted">{esc(m["program"])} · {esc(m["city"])} · {esc(m["type"])}</div><hr>'
             f'<div class="kv"><div><span>Entry test</span><b>{esc(m["entry_test"])}</b></div><div><span>Annual fee</span><b>{esc(fee)}</b></div></div>'
             f'<div class="muted" style="margin-top:8px">{esc(m["note"])}</div>')
        c1, c2 = st.columns(2)
        c1.button("View details", key=f"ag{m['uid']}", on_click=open_uni, args=(m["uid"],), use_container_width=True)
        c2.link_button("Official site", m["url"], use_container_width=True)
    card("<b>Application steps</b><ol>" + "".join(f"<li>{esc(s)}</li>" for s in agent.APPLICATION_STEPS) + "</ol>")
    c1, c2 = st.columns(2)
    c1.button("Save these universities", on_click=_save_agent, use_container_width=True)
    c2.button("Open document checklist", on_click=go, args=("Document Checklist",), use_container_width=True)
    banner("<b>Before you take action</b><br>EduPath AI does not submit applications for you. Confirm every requirement on the official website.", "warn")


# ------------------------------------------------------------------ Scholarships
def evaluate(s, u):
    rows, bad, part = [], False, False
    if s.get("min_marks") is None:
        rows.append(("Marks requirement", "Not specified in our data", ""))
    elif u["marks"] >= s["min_marks"]:
        rows.append(("Marks requirement", "Matched", "green"))
    else:
        rows.append(("Marks requirement", "Below minimum", "red"))
        bad = True
    bi = INCOMES.index(u["income"])
    if not s["need_based"]:
        rows.append(("Income requirement", "Not required", "green"))
    elif bi <= 1:
        rows.append(("Income requirement", "Matched", "green"))
    elif bi == 2:
        rows.append(("Income requirement", "Borderline for need-based aid", "orange"))
        part = True
    else:
        rows.append(("Income requirement", "Above typical need-based limit", "red"))
        bad = True
    if s["provinces"] != "All" and u["province"] not in s["provinces"]:
        rows.append(("Province", "Not covered", "red"))
        bad = True
    else:
        rows.append(("Province", "Matched", "green"))
    if u["level"] not in s["degree_levels"]:
        rows.append(("Degree level", "Not covered", "red"))
        bad = True
    else:
        rows.append(("Degree level", "Matched", "green"))
    if s.get("gender") and s["gender"] != u["gender"]:
        rows.append(("Gender", "Not covered", "red"))
        bad = True
    return ("Not eligible" if bad else "Maybe" if part else "Likely eligible"), rows


def scholarships():
    S = st.session_state
    P = S.profile
    header(t("Scholarships"), "Answer a few questions to see scholarships you may qualify for.")
    with st.container(border=True):
        c1, c2 = st.columns(2)
        marks = c1.number_input("Intermediate marks (%)", 0.0, 100.0, float(P.get("inter_pct", 0.0)), step=0.5)
        income = c2.selectbox("Family income range", INCOMES, index=idx(INCOMES, P.get("income")))
        prov = c1.selectbox("Province", PROVINCES, index=idx(PROVINCES, P.get("province")))
        level = c2.selectbox("Degree level", ["Undergraduate", "Postgraduate"])
        gender = st.selectbox("Gender (only used where a scholarship requires it)", ["Prefer not to say", "Female", "Male"])
    u = {"marks": marks, "income": income, "province": prov, "level": level, "gender": gender}
    results = sorted(((evaluate(s, u), s) for s in load("scholarships")), key=lambda x: ["Likely eligible", "Maybe", "Not eligible"].index(x[0][0]))
    for (status, rows), s in results:
        lis = "".join(f'<div class="row" style="padding:3px 0"><span>{esc(a)}</span>{badge(b, c)}</div>' for a, b, c in rows)
        card(f'<div class="row"><b>{esc(s["name"])}</b>{badge(status, FIT_KIND[status])}</div><div class="muted">{esc(s["provider"])} · Verification pending</div><hr>'
             f'<b>Eligibility assessment</b>{lis}<hr><b>Coverage:</b> {esc(s["coverage"])}')
        with st.expander("View Scholarship Details"):
            st.write(f"Deadline: {s['deadline'] or 'Check official site'}")
            if s["official_url"]:
                st.link_button("Official website", s["official_url"])
            else:
                st.caption("Check your university's website.")
        item = {"id": s["id"], "name": s["name"], "sub": s["provider"], "info": status, "deadline": s["deadline"]}
        st.button("Remove saved" if is_saved("Scholarships", s["id"]) else "Save scholarship", key=f"ss{s['id']}", on_click=toggle_save, args=("Scholarships", item))
    banner("Eligibility is a rule-based estimate from data that is still being verified. Confirm on the official website.", "warn")


# ------------------------------------------------------------------ Entry tests
def tests():
    S = st.session_state
    P = S.profile
    header(t("Entry Test Guide"), "Know which admission test you need and where to register.")
    all_t = load("entry_tests")
    with st.container(border=True):
        st.markdown("**Which Entry Test Do I Need?**")
        deg = st.selectbox("Preferred degree", DEGREES, index=idx(DEGREES, P.get("degree")))
        unis = load("universities")
        un = st.selectbox("University (optional)", ["Any"] + [u["name"] for u in unis])
    sug = [x for x in all_t if deg in x["for_degrees"]]
    if un != "Any":
        u = next(x for x in unis if x["name"] == un)
        p = next((p for p in u["programs"] if p["name"] == deg), None)
        if p:
            card(f'<b>{esc(un)}</b> lists this entry test for {esc(deg)}: <b>{esc(p["entry_test"])}</b>' + (" (unverified)" if p["entry_test"].startswith("TODO") else ""), "tint-g")
        else:
            card(f'{esc(un)} does not list {esc(deg)} in our data.', "tint-g")
    if sug:
        card("Likely tests for this degree: " + ", ".join(badge(x["name"], "green") for x in sug), "tint-b")
    for x in all_t:
        subj = ", ".join(x["subjects"])
        card(f'<div class="row"><b>{esc(x["name"])}</b>{badge("Verification pending", "orange")}</div><div class="muted">{esc(x["conducted_by"])}</div><hr>'
             f'<div class="kv"><div><span>Who needs this test?</span><b>{esc(x["who"])}</b></div><div><span>Subjects</span><b>{esc(subj)}</b></div>'
             f'<div><span>Test pattern</span><b>{esc(x["pattern"])}</b></div><div><span>Duration</span><b>{esc(x["duration"])}</b></div></div>'
             f'<div class="muted" style="margin-top:8px">Registration: {esc(x["registration"])}</div>')
        st.link_button(f"{x['name']} official website", x["official_url"])


# ------------------------------------------------------------------ Deadlines
def _dl_add():
    S = st.session_state
    if S.dl_title.strip():
        add_deadline_item(S.dl_title.strip(), S.dl_date, S.dl_kind)
        S.dl_title = ""


def _dl_set(did, **kw):
    S = st.session_state
    S.deadlines = [dict(d, **kw) if d["id"] == did else d for d in S.deadlines]
    persist()


def _dl_del(did):
    S = st.session_state
    S.deadlines = [d for d in S.deadlines if d["id"] != did]
    persist()


def cal_html(dates):
    today = dt.date.today()
    marks = {dt.date.fromisoformat(d).day for d in dates if d[:7] == today.isoformat()[:7]}
    head = "".join(f"<span>{x}</span>" for x in "SMTWTFS")
    cells = "".join(f'<span class="{"cd " if d == today.day else ""}{"dl" if d in marks else ""}">{d or ""}</span>'
                    for w in calendar.Calendar(6).monthdayscalendar(today.year, today.month) for d in w)
    return f'<div class="card"><b>{today.strftime("%B %Y")}</b><div class="cal">{head}{cells}</div></div>'


def deadlines():
    S = st.session_state
    header(t("Deadline Tracker"), "Keep every admission, test and scholarship date in one place.")
    with st.expander("Add a deadline", expanded=not S.deadlines):
        st.text_input("Title", key="dl_title", placeholder="e.g. NUST NET registration")
        c1, c2 = st.columns(2)
        c1.date_input("Date", dt.date.today() + dt.timedelta(days=30), key="dl_date")
        c2.selectbox("Type", ["University Admission", "Scholarship Application", "Entry Test Registration", "Other"], key="dl_kind")
        st.button("Add deadline", type="primary", on_click=_dl_add)
    if st.toggle("Show calendar view"):
        md(cal_html([d["date"] for d in S.deadlines if not d["done"]]))
    up, done = st.tabs(["Upcoming", "Completed"])
    with up:
        items = sorted((d for d in S.deadlines if not d["done"]), key=lambda d: d["date"])
        if not items:
            empty("📅", "No upcoming deadlines", "Add an admission, test or scholarship date above.")
        for d in items:
            dd = dt.date.fromisoformat(d["date"])
            card(f'<div class="row"><b>{esc(d["title"])}</b>{pill(days_left(d["date"]))}</div><div class="muted">{esc(d["kind"])} · {dd.strftime("%d %B %Y")}</div>')
            a, b = st.columns(2)
            a.button("Mark as completed", key=f"dn{d['id']}", on_click=_dl_set, args=(d["id"],), kwargs={"done": True}, use_container_width=True)
            b.button("Delete", key=f"dx{d['id']}", on_click=_dl_del, args=(d["id"],), use_container_width=True)
    with done:
        items = [d for d in S.deadlines if d["done"]]
        if not items:
            empty("✅", "Nothing completed yet", "Finished deadlines will show up here.")
        for d in items:
            card(f'<b>{esc(d["title"])}</b><div class="muted">{esc(d["kind"])} · {esc(d["date"])}</div>')
            a, b = st.columns(2)
            a.button("Restore", key=f"dr{d['id']}", on_click=_dl_set, args=(d["id"],), kwargs={"done": False}, use_container_width=True)
            b.button("Delete", key=f"dy{d['id']}", on_click=_dl_del, args=(d["id"],), use_container_width=True)


# ------------------------------------------------------------------ Checklist
BASE = ["Matric result card", "Intermediate result card", "CNIC / B-Form", "Domicile", "Passport-size photographs",
        "Father / guardian CNIC", "IBCC equivalence (if applicable)", "Application fee challan"]


def _ck_reset(name):
    S = st.session_state
    S.checklists[name] = {}
    S.ckv += 1
    persist()


def _pdf(title, lines):
    try:
        from fpdf import FPDF
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 16)
        pdf.cell(0, 10, title, new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", size=12)
        for ln in lines:
            pdf.cell(0, 8, ln.encode("latin-1", "replace").decode("latin-1"), new_x="LMARGIN", new_y="NEXT")
        return bytes(pdf.output())
    except Exception:
        return None


def checklist():
    S = st.session_state
    S.setdefault("ckv", 0)
    header("Admission Documents", "Tick each document as you collect it.")
    unis = load("universities")
    name = st.selectbox("Checklist for", ["General"] + [u["name"] for u in unis])
    items = list(BASE)
    u = next((x for x in unis if x["name"] == name), None)
    if u:
        tests_ = sorted({p["entry_test"] for p in u["programs"] if not p["entry_test"].startswith("TODO")})
        items += [f"{x} result / admit card" for x in tests_]
    state = S.checklists.setdefault(name, {})
    before = dict(state)
    with st.container(border=True):
        for i, it in enumerate(items):
            state[it] = st.checkbox(it, value=state.get(it, False), key=f"ck{name}{i}{S.ckv}")
    n = sum(state.get(it, False) for it in items)
    card(f'<div class="row"><b>Documents completed</b><span class="big" style="color:var(--teal)">{n}/{len(items)}</span></div>{bar(100 * n / len(items))}')
    if state != before:
        persist()
    lines = [f"[{'x' if state.get(it) else ' '}] {it}" for it in items]
    c1, c2, c3 = st.columns(3)
    c1.download_button("Download TXT", f"{name} - Admission Documents\n\n" + "\n".join(lines), file_name="checklist.txt", use_container_width=True)
    pdf = _pdf(f"{name} - Admission Documents", lines)
    if pdf:
        c2.download_button("Download PDF", pdf, file_name="checklist.pdf", mime="application/pdf", use_container_width=True)
    c3.button("Reset checklist", on_click=_ck_reset, args=(name,), use_container_width=True)
    banner("Illustrative checklist. Actual requirements depend on the institution.", "warn")


# ------------------------------------------------------------------ Roadmap
def roadmap():
    S = st.session_state
    header(t("Career Roadmap"), "See what happens after you choose a degree.")
    careers = load("careers")
    degs = list(careers)
    d = st.selectbox("Degree", degs, index=idx(degs, S.profile.get("degree")))
    c = careers[d]
    steps = [("Intermediate", "Choose your preferred degree and prepare for admission."), (d, c["learn"]), ("Skill Development", c["skills"]),
             ("Internships", c["internships"]), ("First Job", c["first_job"]), ("Career Growth", c["growth"])]
    timeline(steps)
    a, b = st.columns(2)
    a.button("Remove saved career" if is_saved("Careers", d) else "Save this career", key="rc", on_click=toggle_save,
             args=("Careers", {"id": d, "name": d, "sub": "Career roadmap", "info": c["first_job"], "deadline": None}), use_container_width=True)
    b.button("Find universities for this degree", key="ru", on_click=go, args=("Universities",), use_container_width=True)
    banner("This is general career guidance, not a guarantee of jobs or salaries.", "warn")


# ------------------------------------------------------------------ Saved
def _rm(kind, iid):
    st.session_state.saved[kind] = [x for x in st.session_state.saved[kind] if x["id"] != iid]
    persist()


def saved():
    S = st.session_state
    header(t("Saved Items"), "Everything you bookmarked in one place.")
    kinds = ["Universities", "Scholarships", "Degrees", "Careers"]
    for tab, kind in zip(st.tabs([f"Saved {k}" for k in kinds]), kinds):
        with tab:
            if not S.saved[kind]:
                empty("🔖", f"No saved {kind.lower()}", "Tap the save button on any card to keep it here.")
            for i in S.saved[kind]:
                dl = f' · Deadline: {esc(i["deadline"])}' if i.get("deadline") else ""
                card(f'<b>{esc(i["name"])}</b><div class="muted">{esc(i["sub"])}</div><div class="muted">{esc(i["info"])}{dl}</div>')
                a, b = st.columns(2)
                key = f"{kind}{i['id']}"
                if kind == "Universities":
                    a.button("View details", key=f"vd{key}", on_click=open_uni, args=(i["id"],), use_container_width=True)
                else:
                    a.button("View details", key=f"vd{key}", on_click=go, args=({"Scholarships": "Scholarships", "Degrees": "Universities", "Careers": "Career Roadmap"}[kind],), use_container_width=True)
                b.button("Remove", key=f"rm{key}", on_click=_rm, args=(kind, i["id"]), use_container_width=True)


# ------------------------------------------------------------------ Settings
def _load_code():
    from core import load_user
    S = st.session_state
    S.user = S.code_in.strip() or "guest"
    load_user(S.user)


def _reset_all():
    S = st.session_state
    S.profile, S.deadlines, S.checklists, S.chat, S.advisor, S.agent = {}, [], {}, [], None, None
    S.saved = {"Universities": [], "Scholarships": [], "Degrees": [], "Careers": []}
    persist()


def settings():
    S = st.session_state
    header(t("Settings"), "Language, your save code and data.")
    st.markdown("**Language**")
    st.radio("Language", ["English", "Roman Urdu"], horizontal=True, key="lang_radio2", index=1 if S.lang == "ur" else 0, label_visibility="collapsed",
             on_change=lambda: (S.update(lang="ur" if S.lang_radio2 == "Roman Urdu" else "en"), persist()))
    st.markdown("**Save code**")
    st.text_input("Your save code", S.user, key="code_in", help="Use the same code next time to bring your profile, deadlines and saved items back.")
    st.button("Load my data", on_click=_load_code)
    st.caption("Data is stored on the app server and may reset when the app is redeployed. Download a backup below.")
    st.download_button("Download my data (JSON)", json.dumps({k: S[k] for k in ["profile", "saved", "deadlines", "checklists"]}, indent=2), file_name="edupath_data.json")
    st.button("Reset all my data", on_click=_reset_all)
    banner(AI_NOTE)
