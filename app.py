"""EduPath AI — entry point + router."""
import streamlit as st
from style import apply_styles
from core import load_user, persist, go, t
from ui import md
import views_main as vm
import views_more as vx

st.set_page_config(page_title="EduPath AI", page_icon="🎓", layout="wide")
apply_styles()
S = st.session_state

DEFAULTS = dict(page="Home", lang="en", user="guest", profile={}, deadlines=[], checklists={}, chat=[], advisor=None, agent=None,
                uni_sel=None, wiz=0, loaded=False, saved={"Universities": [], "Scholarships": [], "Degrees": [], "Careers": []})
for k, v in DEFAULTS.items():
    S.setdefault(k, v)
if not S.loaded:
    load_user(S.user)
    S.loaded = True

PAGES = {"Home": vm.home, "Profile": vm.profile, "AI Advisor": vx.advisor, "AI Chat": vx.chat, "AI Agent": vx.agent_page,
         "Universities": vm.universities, "Merit Calculator": vm.merit, "Scholarships": vx.scholarships, "Entry Test Guide": vx.tests,
         "Compare Universities": vm.compare, "Career Roadmap": vx.roadmap, "Deadline Tracker": vx.deadlines,
         "Document Checklist": vx.checklist, "Saved Items": vx.saved, "Settings": vx.settings, "Explore": vx.explore}

NAV = [("MAIN", [("Home", "Home", "home"), ("My Profile", "Profile", "person"), ("AI Advisor", "AI Advisor", "smart_toy"), ("AI Chat", "AI Chat", "chat_bubble")]),
       ("EXPLORE", [("Universities", "Universities", "apartment"), ("Merit Calculator", "Merit Calculator", "calculate"),
                    ("Scholarships", "Scholarships", "workspace_premium"), ("Entry Test Guide", "Entry Test Guide", "menu_book"),
                    ("Compare Universities", "Compare Universities", "compare_arrows"), ("Career Roadmap", "Career Roadmap", "route"),
                    ("AI Agent", "AI Agent", "smart_toy")]),
       ("MY APPLICATIONS", [("Deadline Tracker", "Deadline Tracker", "event_available"), ("Document Checklist", "Document Checklist", "checklist"),
                            ("Saved Items", "Saved Items", "bookmark")])]
EXPLORE_PAGES = {"Universities", "Merit Calculator", "Scholarships", "Entry Test Guide", "Compare Universities", "Career Roadmap", "AI Agent",
                 "Document Checklist", "Saved Items", "Explore"}


def set_lang():
    S.lang = "ur" if S.lang_radio == "Roman Urdu" else "en"
    persist()


with st.sidebar:
    md('<div style="font-size:1.25rem;font-weight:700;color:#0F9D8A;padding:6px">🎓 EduPath AI</div>')
    for grp, items in NAV:
        md(f'<div class="navgrp">{grp}</div>')
        for label, page, icon in items:
            st.button(t(label), key=f"sb_{page}", icon=f":material/{icon}:", use_container_width=True,
                      type="primary" if S.page == page else "secondary", on_click=go, args=(page,))
    md('<div class="navgrp">SETTINGS</div>')
    st.button(t("Settings"), key="sb_set", icon=":material/settings:", use_container_width=True,
              type="primary" if S.page == "Settings" else "secondary", on_click=go, args=("Settings",))
    st.radio("Language", ["English", "Roman Urdu"], horizontal=True, key="lang_radio", index=1 if S.lang == "ur" else 0, on_change=set_lang)

PAGES.get(S.page, vm.home)()

if S.page != "AI Chat":  # chat input already sits at the bottom of the screen
    with st.container(key="bnav"):
        tabs = [("Home", "home", "Home"), ("Explore", "explore", "Explore"), ("Advisor", "smart_toy", "AI Advisor"),
                ("Deadlines", "event_available", "Deadline Tracker"), ("Profile", "person", "Profile")]
        for col, (label, icon, page) in zip(st.columns(5), tabs):
            active = S.page == page or (page == "Explore" and S.page in EXPLORE_PAGES)
            col.button(label, key=f"bn_{page}", icon=f":material/{icon}:", use_container_width=True,
                       type="primary" if active else "secondary", on_click=go, args=(page,))
