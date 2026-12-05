"""Small reusable UI helpers. All dynamic text is HTML-escaped."""
import html as _h
import streamlit as st


def esc(x):
    return _h.escape(str(x))


def md(s):
    st.markdown(s, unsafe_allow_html=True)


def badge(text, kind=""):
    return f'<span class="badge {kind}">{esc(text)}</span>'


def card(inner, cls=""):
    md(f'<div class="card {cls}">{inner}</div>')


def header(title, sub=""):
    md(f'<div class="ph"><h1>{esc(title)}</h1><p>{esc(sub)}</p></div>')


def bar(p):
    return f'<div class="bar"><i style="width:{max(0, min(100, p))}%"></i></div>'


def pill(days):
    if days < 0:
        return badge("Overdue", "pill red")
    kind = "red" if days <= 7 else "orange" if days <= 30 else "green"
    return badge(f"{days} days left", f"pill {kind}")


def timeline(items, done=0):
    rows = "".join(
        f'<div class="tl{" done" if i < done else ""}"><div class="dot">{i + 1}</div>'
        f'<div><b>{esc(a)}</b><div class="muted">{esc(b)}</div></div></div>'
        for i, (a, b) in enumerate(items))
    md(f'<div class="card">{rows}</div>')


def empty(icon, title, text):
    card(f'<div style="text-align:center;padding:14px 0"><div style="font-size:2rem">{icon}</div>'
         f'<h4>{esc(title)}</h4><div class="muted">{esc(text)}</div></div>')


def banner(text, kind="banner"):
    md(f'<div class="{kind}">{text}</div>')


AI_NOTE = "<b>AI Transparency</b><br>EduPath AI gives AI-generated guidance. Always verify admission requirements, fees and deadlines on the official university or scholarship website before applying."
