"""Loads style.css (keep style.css in the same folder as this file)."""
import re
from pathlib import Path
import streamlit as st


def apply_styles():
    css = (Path(__file__).parent / "style.css").read_text(encoding="utf-8")
    css = " ".join(re.sub(r"/\*.*?\*/", "", css, flags=re.S).split())
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
