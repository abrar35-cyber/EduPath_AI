"""Shared helpers: data, persistence (SQLite), translations, merit maths."""
import json
import sqlite3
import time
import datetime as dt
from pathlib import Path
import streamlit as st

ROOT = Path(__file__).parent
PERSIST = ["profile", "saved", "deadlines", "checklists", "lang"]

PROVINCES = ["Punjab", "Sindh", "Khyber Pakhtunkhwa", "Balochistan", "Islamabad Capital Territory", "Azad Kashmir", "Gilgit-Baltistan"]
CITIES = ["Karachi", "Lahore", "Islamabad", "Rawalpindi", "Peshawar", "Quetta", "Hyderabad", "Jamshoro", "Sukkur", "Multan", "Faisalabad", "Gujranwala", "Taxila", "Other"]
GROUPS = ["FSc Pre-Engineering", "FSc Pre-Medical", "ICS", "I.Com", "FA / Humanities", "A-Levels (IBCC equivalence)", "Other"]
BUDGETS = ["Scholarship / Financial Aid Required", "Low cost (public university)", "Under PKR 100,000 per year",
           "PKR 100,000–300,000 per year", "PKR 300,000–600,000 per year", "Above PKR 600,000 per year"]
INCOMES = ["Below PKR 50,000/month", "PKR 50,000–100,000/month", "PKR 100,000–200,000/month", "Above PKR 200,000/month"]
DEGREES = ["BS Computer Science", "BS Artificial Intelligence", "BS Software Engineering", "BS Data Science", "BS Cyber Security",
           "BE Electrical Engineering", "BE Mechanical Engineering", "BE Civil Engineering", "MBBS", "BDS", "BBA",
           "BS Accounting & Finance", "BS Economics"]
INTERESTS = ["Artificial Intelligence", "Software Development", "Data Science", "Cybersecurity", "Engineering", "Medicine",
             "Business", "Finance", "Design", "Education", "Research"]
BUD_MAX = {"Any": None, "Under PKR 100,000": 100000, "Under PKR 300,000": 300000, "Under PKR 600,000": 600000}
REQ = ["name", "province", "city", "group", "matric_pct", "inter_pct", "interests", "degree", "budget", "income", "locations", "career_goal"]

T = {"ur": {
    "Home": "Home", "Explore": "Talash", "AI Advisor": "AI Mushir", "Deadlines": "Deadlines", "Profile": "Profile",
    "My Profile": "Meri Profile", "AI Chat": "AI Chat", "Universities": "Universities",
    "Merit Calculator": "Merit Calculator", "Scholarships": "Scholarships", "Entry Test Guide": "Entry Test Guide",
    "Compare Universities": "Universities ka Muqabla", "Career Roadmap": "Career Roadmap",
    "Deadline Tracker": "Deadline Tracker", "Document Checklist": "Documents ki List",
    "Saved Items": "Mehfooz Items", "Settings": "Settings", "AI Agent": "AI Agent",
    "Assalam-o-Alaikum! Ready to plan your future?": "Assalam-o-Alaikum! Apne mustaqbil ki planning ke liye tayyar hain?",
    "Your journey from Intermediate to University starts here.": "Intermediate se University tak ka safar yahan se shuru hota hai.",
    "Find your future": "Apna mustaqbil talash karein", "Discover degrees and universities.": "Degrees aur universities dekhein.",
    "AI guidance": "AI rehnumai", "Get personalized study advice.": "Apne liye study mashwara hasil karein.",
    "Calculate Aggregate": "Aggregate nikalein", "Explore Universities": "Universities dekhein",
    "Find Scholarships": "Scholarships talash karein", "Ask AI Advisor": "AI Advisor se poochein",
    "Upcoming Deadlines": "Aanay wali Deadlines", "Profile completion": "Profile mukammal",
    "Your future doesn't depend on one result. Let's explore your options.": "Aap ka mustaqbil sirf ek result par munhasir nahi. Aayein options dekhein.",
}}


def t(k):
    return T.get(st.session_state.get("lang", "en"), {}).get(k, k)


@st.cache_data
def load(name):
    return json.loads((ROOT / "data" / f"{name}.json").read_text(encoding="utf-8"))


def uni_by_id(uid):
    return next((u for u in load("universities") if u["id"] == uid), None)


def idx(opts, v):
    return opts.index(v) if v in opts else 0


def pct(o, tot):
    return round(100 * o / tot, 2) if tot else 0.0


def family(name):
    n = name.lower()
    if "mbbs" in n or "bds" in n:
        return "med"
    if n.startswith("be "):
        return "eng"
    if any(x in n for x in ("computer", "software", "artificial", "data science", "cyber", "information technology")):
        return "cs"
    if "engineering" in n:
        return "eng"
    return "biz"


_FIT = {"eng": {"FSc Pre-Engineering": "Likely eligible", "ICS": "Maybe"},
        "cs": {"FSc Pre-Engineering": "Likely eligible", "ICS": "Likely eligible", "FSc Pre-Medical": "Maybe"},
        "med": {"FSc Pre-Medical": "Likely eligible"}}


def group_fit(group, fam):
    if fam == "biz":
        return "Likely eligible"
    if group.startswith("A-Levels") or group == "Other" or not group:
        return "Maybe"
    return _FIT[fam].get(group, "Not eligible")


def latest_merit(p):
    h = p.get("closing_merit_history") or []
    return max(h, key=lambda x: x["year"]) if h else None


def formula_for(uid):
    fs = load("merit_formulas")
    return next((f for f in fs if f["id"] == uid), next(f for f in fs if f["id"] == "default"))


def aggregate(w, m, i, e):
    return round(w["matric"] * m + w["inter"] * i + w["test"] * e, 2)


def completion(p):
    return int(100 * sum(bool(p.get(k)) for k in REQ) / len(REQ))


def days_left(d):
    return (dt.date.fromisoformat(d) - dt.date.today()).days


# ---------- persistence (SQLite, keyed by a save code) ----------
def _db():
    c = sqlite3.connect(ROOT / "edupath.db")
    c.execute("create table if not exists kv(u text, k text, v text, primary key(u, k))")
    return c


def load_user(u):
    try:
        with _db() as c:
            rows = c.execute("select k, v from kv where u=?", (u,)).fetchall()
        for k, v in rows:
            st.session_state[k] = json.loads(v)
    except Exception:
        pass


def persist():
    S = st.session_state
    try:
        with _db() as c:
            for k in PERSIST:
                c.execute("insert or replace into kv values(?,?,?)", (S.user, k, json.dumps(S[k])))
    except Exception:
        pass


# ---------- navigation + saved items + deadlines ----------
def go(page):
    st.session_state.page = page
    st.session_state.uni_sel = None


def open_uni(uid):
    st.session_state.page = "Universities"
    st.session_state.uni_sel = uid


def uni_item(u):
    return {"id": u["id"], "name": u["name"], "sub": f'{u["city"]}, {u["province"]}', "info": f'{u["type"]} university', "deadline": None}


def is_saved(kind, iid):
    return any(x["id"] == iid for x in st.session_state.saved[kind])


def toggle_save(kind, item):
    S = st.session_state
    if is_saved(kind, item["id"]):
        S.saved[kind] = [x for x in S.saved[kind] if x["id"] != item["id"]]
    else:
        S.saved[kind].append(item)
    persist()


def add_deadline_item(title, date, kind):
    S = st.session_state
    S.deadlines.append({"id": f"{len(S.deadlines)}-{int(time.time() * 1000)}", "title": title,
                        "date": date.isoformat(), "kind": kind, "done": False})
    persist()
