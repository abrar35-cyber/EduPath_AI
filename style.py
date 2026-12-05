"""Global CSS. Palette: teal/emerald primary, deep navy secondary, #F8FAFC background, white rounded cards, Inter font."""
import streamlit as st

CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
:root{--teal:#0F9D8A;--teal-d:#0B7A6B;--navy:#0B1F3A;--bg:#F8FAFC;--line:#E2E8F0;--muted:#64748B}
html,body,.stApp,[data-testid="stMarkdownContainer"],button,input,textarea,select{font-family:'Inter',sans-serif!important}
.stApp{background:var(--bg);color:var(--navy)}
header[data-testid="stHeader"]{background:transparent}
.block-container{max-width:1080px;padding:1rem 1rem 6.5rem}
[data-testid="stSidebar"]{background:#fff;border-right:1px solid var(--line)}
h1,h2,h3,h4{color:var(--navy);letter-spacing:-.01em}
.ph h1{font-size:1.7rem;margin:.2rem 0 .1rem;padding:0}
.ph p{color:var(--muted);margin:0 0 1rem}
.card{background:#fff;border:1px solid var(--line);border-radius:16px;padding:16px 18px;margin-bottom:12px;box-shadow:0 1px 2px rgba(15,23,42,.04)}
.card h4{margin:.3rem 0 .2rem;font-size:1.05rem}
.card p{margin:0;color:var(--muted);font-size:.9rem}
.tint-g{background:#ECFAF7;border-color:#CDEFE8}
.tint-b{background:#EEF3FF;border-color:#D7E2FF}
.ico{font-size:1.6rem}
.hero .brand{font-size:2.1rem;font-weight:700;color:var(--teal)}
.hero p{color:var(--muted);margin:.2rem 0 1rem}
.muted{color:var(--muted);font-size:.88rem}
.row{display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap}
.card hr{border:0;border-top:1px solid var(--line);margin:10px 0}
.kv{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.kv span{display:block;color:var(--muted);font-size:.78rem}
.kv b{font-size:.95rem}
.badge{display:inline-block;padding:3px 10px;border-radius:999px;font-size:.76rem;font-weight:600;background:#EEF2F6;color:#475569}
.badge.green{background:#E3F7EC;color:#0F7A4B}
.badge.orange{background:#FFF0DC;color:#B45309}
.badge.red{background:#FDE8E8;color:#B42318}
.badge.blue{background:#E6EEFF;color:#1D4ED8}
.badge.pill{font-size:.8rem;padding:4px 12px}
.bar{height:9px;border-radius:999px;background:#E2E8F0;overflow:hidden}
.bar>i{display:block;height:100%;background:var(--teal);border-radius:999px}
.big{font-size:2.4rem;font-weight:700;color:var(--navy);line-height:1.2}
.tl{display:flex;gap:12px;align-items:flex-start;padding:8px 0;position:relative}
.tl:not(:last-child):after{content:"";position:absolute;left:13px;top:36px;bottom:-6px;width:2px;background:var(--line)}
.dot{flex:0 0 28px;height:28px;border-radius:50%;background:#E6F6F3;color:var(--teal-d);font-weight:700;font-size:.8rem;display:flex;align-items:center;justify-content:center}
.tl.done .dot{background:var(--teal);color:#fff}
.banner{background:#EEF3FF;border:1px solid #D7E2FF;border-radius:14px;padding:12px 16px;font-size:.88rem;margin:8px 0}
.warn{background:#FFF7E8;border:1px solid #FBE6BE;border-radius:14px;padding:12px 16px;font-size:.88rem;margin:8px 0}
.cmp{overflow-x:auto;margin-bottom:12px}
.cmp table{border-collapse:collapse;min-width:520px;width:100%;background:#fff}
.cmp th,.cmp td{padding:10px 12px;border-bottom:1px solid var(--line);text-align:left;font-size:.88rem;vertical-align:top}
.cmp td:first-child{color:var(--muted);font-weight:600}
.cal{display:grid;grid-template-columns:repeat(7,1fr);gap:4px;text-align:center;margin-top:8px}
.cal span{padding:6px 0;border-radius:8px;font-size:.85rem}
.cal .cd{background:#E6F6F3;font-weight:700}
.cal .dl{background:var(--teal);color:#fff}
.stButton>button{border-radius:12px;font-weight:600;border:1px solid var(--line)}
[data-testid="stSidebar"] .stButton>button{justify-content:flex-start;border:0;background:transparent;box-shadow:none}
[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"]{background:#E6F6F3;color:var(--teal-d)}
.navgrp{font-size:.72rem;letter-spacing:.06em;color:var(--muted);font-weight:700;margin:14px 0 4px 6px}
div[data-testid="stCheckbox"]:has(input:checked) p{text-decoration:line-through;color:#94A3B8}
.st-key-bnav{position:fixed;bottom:0;left:0;right:0;z-index:999;background:#fff;border-top:1px solid var(--line);padding:6px 8px}
.st-key-bnav [data-testid="stHorizontalBlock"]{flex-wrap:nowrap!important;gap:4px}
.st-key-bnav [data-testid="stColumn"]{min-width:0!important;flex:1 1 0!important;width:auto!important}
.st-key-bnav button{flex-direction:column;gap:0;padding:4px 0;border:0;background:transparent;min-height:0}
.st-key-bnav button p{font-size:10.5px;margin:0}
.st-key-bnav button[data-testid="stBaseButton-primary"]{background:#E6F6F3;color:var(--teal-d)}
@media(min-width:900px){.st-key-bnav{display:none}}
</style>"""


def apply_styles():
    st.markdown(CSS, unsafe_allow_html=True)
