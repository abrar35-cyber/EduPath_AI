# EduPath AI

AI-powered education and career guidance for Pakistani Intermediate students (Streamlit + Groq).

**Live demo:** _add your Streamlit link_ · **Screenshots:** _add 2–3 images_

## Features
Home dashboard · Profile wizard · AI Advisor · AI Chat · AI Agent (University Research Assistant) · Universities database ·
Merit Calculator · Scholarship Finder · Entry Test Guide · University Comparison · Career Roadmap · Deadline Tracker ·
Document Checklist · Saved Items · English / Roman Urdu

## Run locally
```bash
pip install -r requirements.txt
cp .streamlit/secrets.toml.example .streamlit/secrets.toml   # add GROQ_API_KEY
streamlit run app.py
```

## Structure
`app.py` router · `views_main.py`, `views_more.py` pages · `ai.py` Groq + grounded retrieval · `agent.py` research agent ·
`core.py` data/persistence/helpers · `ui.py`, `style.py` UI · `data/*.json` university, scholarship, test, formula and career data.

## Data honesty
Every record in `data/` is a **starting point marked unverified** (`verified: false`, `last_verified: null`, fees/merits empty).
Fill them from official websites, then set `verified: true` and `last_verified`. The AI answers only from this data and
says "check the official website" when a fact is missing.

AI guidance can be wrong. Always verify on official websites.
