"""Groq LLM layer. Answers are grounded in data/*.json (simple keyword retrieval)."""
import json
import os
import re
import streamlit as st
from core import load

DEFAULT_MODEL = "openai/gpt-oss-120b"  # override with GROQ_MODEL in Streamlit secrets if your deployed model differs
STOP = set("the and for are you what which how can with from have that this about after into your my me a an of to in on is it do does get".split())


def _secret(name, default=None):
    try:
        return st.secrets[name]
    except Exception:
        return os.getenv(name, default)


def complete(system, messages, json_mode=False, max_tokens=2500):
    """Returns (text, error). Never raises."""
    key = _secret("GROQ_API_KEY")
    if not key:
        return None, "Groq API key missing. Add GROQ_API_KEY to your Streamlit secrets."
    try:
        from groq import Groq
        client = Groq(api_key=key)
        kw = dict(model=_secret("GROQ_MODEL", DEFAULT_MODEL), temperature=0.3, max_tokens=max_tokens,
                  messages=[{"role": "system", "content": system}] + messages)
        if json_mode:
            kw["response_format"] = {"type": "json_object"}
        try:
            r = client.chat.completions.create(extra_body={"reasoning_effort": "low"}, **kw)
        except Exception:
            r = client.chat.completions.create(**kw)
        return (r.choices[0].message.content or "").strip(), None
    except Exception as e:
        return None, f"AI service error: {e}"


def lang_name(lang):
    return "Roman Urdu (Urdu written in English letters)" if lang == "ur" else "English"


def compact(u):
    return {"id": u["id"], "name": u["name"], "city": u["city"], "province": u["province"], "type": u["type"],
            "official_url": u["official_url"], "verified": u.get("verified", False), "last_verified": u.get("last_verified"),
            "programs": [{k: p[k] for k in ("name", "fee_per_year_pkr", "entry_test", "closing_merit_history", "deadline")} for p in u["programs"]]}


def context_for(q, P):
    """Pick the most relevant universities (and tests/scholarships) for a question."""
    words = {w for w in re.findall(r"[a-z]{2,}", q.lower()) if w not in STOP}
    locs = set(P.get("locations") or []) | {P.get("city")}
    scored = []
    for u in load("universities"):
        text = " ".join([u["name"], u["city"], u["province"], u["type"]] + [p["name"] for p in u["programs"]]).lower()
        scored.append((sum(w in text for w in words) + (0.5 if u["city"] in locs else 0), u))
    scored.sort(key=lambda x: -x[0])
    top = [u for s, u in scored[:5] if s > 0] or [u for _, u in scored[:5]]
    data = {"universities": [compact(u) for u in top]}
    ql = q.lower()
    if any(k in ql for k in ("test", "ecat", "mdcat", "net", "sat", "gat", "entry")):
        data["entry_tests"] = [{k: x[k] for k in ("name", "for_degrees", "subjects", "official_url")} for x in load("entry_tests")]
    if any(k in ql for k in ("scholar", "fee", "aid", "financ", "afford", "income")):
        data["scholarships"] = [{k: x[k] for k in ("name", "provider", "need_based", "provinces", "official_url")} for x in load("scholarships")]
    return json.dumps(data, ensure_ascii=False), top


def system_prompt(P, lang, data):
    prof = {k: P.get(k) for k in ("group", "matric_pct", "inter_pct", "province", "city", "degree", "budget", "income", "interests", "locations") if P.get(k)}
    return ("You are EduPath AI, a friendly education guidance assistant for Pakistani students who finished Intermediate. "
            "Facts about universities, fees, merit, deadlines, eligibility, entry tests and scholarships must come ONLY from DATA below. "
            "If a needed fact is missing or null, say 'Not in my data — check the official website' and never guess numbers or dates. "
            "General advice about degrees and careers is allowed, but label it as general guidance. Be concise. "
            f"Reply language: {lang_name(lang)}.\nSTUDENT PROFILE: {json.dumps(prof, ensure_ascii=False)}\nDATA: {data}")


def parse_json(text):
    t = re.sub(r"^```(?:json)?|```$", "", (text or "").strip(), flags=re.M).strip()
    try:
        return json.loads(t)
    except Exception:
        m = re.search(r"\{.*\}", t, re.S)
        try:
            return json.loads(m.group(0)) if m else None
        except Exception:
            return None


def advise(q, P, lang):
    data, srcs = context_for(q, P)
    sysm = system_prompt(P, lang, data) + (' Reply ONLY with JSON: {"direct_answer": str, "explanation": str, '
                                           '"next_steps": [3-4 short strings], "university_ids": [relevant ids from DATA]}.')
    text, err = complete(sysm, [{"role": "user", "content": q}], json_mode=True)
    if err:
        return {"error": err}
    j = parse_json(text) or {"direct_answer": text, "explanation": "", "next_steps": [], "university_ids": []}
    ids = {i for i in j.get("university_ids", []) if isinstance(i, str)}
    j["sources"] = [u for u in srcs if u["id"] in ids] or srcs[:3]
    j["next_steps"] = [str(s) for s in j.get("next_steps", [])]
    return j


def chat_reply(history, P, lang):
    last = next((m["content"] for m in reversed(history) if m["role"] == "user"), "")
    data, srcs = context_for(last, P)
    msgs = [{"role": m["role"], "content": m["content"]} for m in history[-8:]]
    text, err = complete(system_prompt(P, lang, data), msgs)
    src = [{"name": u["name"], "url": u["official_url"], "last_verified": u.get("last_verified")} for u in srcs[:3]]
    return text, src, err


def summarize(task, payload, lang):
    sysm = (f"You are EduPath AI. {task} Use ONLY the JSON provided; if a value is null or missing say it needs checking on the official website. "
            f"Keep it under 6 sentences. Reply language: {lang_name(lang)}.")
    return complete(sysm, [{"role": "user", "content": json.dumps(payload, ensure_ascii=False)}])
