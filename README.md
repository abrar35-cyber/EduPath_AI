<div align="center">

# 🎓 EduPath AI

### Your next step after Intermediate — guided by AI

AI-powered education and career guidance platform for Pakistani Intermediate students (FSc, ICS, I.Com, FA).

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-%E2%89%A51.50.0-FF4B4B?logo=streamlit&logoColor=white)
![Groq](https://img.shields.io/badge/Groq%20SDK-%E2%89%A50.31.0-F55036)
![Model](https://img.shields.io/badge/LLM-openai%2Fgpt--oss--120b-412991?logo=openai&logoColor=white)
![Data](https://img.shields.io/badge/Data-JSON-000000?logo=json&logoColor=white)
![Status](https://img.shields.io/badge/Status-Active-success)

</div>

---

## 📑 Table of Contents

- [Problem Statement](#-problem-statement)
- [Solution](#-solution)
- [Key Features](#-key-features)
- [System Architecture](#-system-architecture)
- [AI Agents](#-ai-agents)
- [Tech Stack](#-tech-stack)
- [Project Structure](#-project-structure)
- [How It Works](#-how-it-works)
- [Getting Started](#-getting-started)
- [Responsible AI](#-responsible-ai--safety-guardrails)
- [Limitations & Roadmap](#-limitations--roadmap)
- [Author](#-author)

---

## ❗ Problem Statement

After completing Intermediate, millions of students in Pakistan face one of the most important decisions of their lives — **which degree, university, and career path to choose** — often with very little structured guidance.

- 📉 Career counselling is limited, expensive, or unavailable outside major cities.
- 🔍 University, scholarship, and entry-test information is scattered across many websites.
- 💸 Budget constraints make financial aid discovery critical, yet hard to navigate.
- 🧭 Students rarely get a clear, personalized *next-steps* plan.

## 💡 Solution

**EduPath AI** is a Streamlit-based web application that turns a student's profile (Intermediate group, marks, location, budget, interests, and career goal) into **personalized, actionable guidance** using a large language model served through Groq.

It combines:

1. **A conversational AI advisor** for open-ended questions.
2. **Personalized recommendations** (degrees, careers, skills, next actions).
3. **Agent-style workflows** grounded in a curated local dataset of universities and scholarships.
4. **Built-in safety rules** so the AI never guarantees admission or invents requirements.

---

## ✨ Key Features

| Icon | Feature | Description |
|:---:|---|---|
| 👤 | **Student Profile** | Captures name, Intermediate group, percentage, preferred city, budget, interests, and career goal |
| 🎯 | **AI Advisor** | Top 3 degree programs, career paths, skills to learn, university types, and next 3 actions |
| 💬 | **AI Chat** | Context-aware chat about degrees, careers, admissions, scholarships, and entry tests |
| 🏫 | **University Comparison Agent** | Compares relevant universities, filtered by the student's preferred city |
| 💰 | **Scholarship Agent** | Matches scholarships to the profile and explains what to verify |
| ✅ | **Application Checklist Agent** | Generates a 7-stage university application checklist |
| 🔖 | **Saved Space** | Save agent results for later review during the session |
| 🎨 | **Custom UI** | Styled hero, feature cards, chat bubbles, and transparency banners |

---

## 🏗 System Architecture

```mermaid
flowchart TD
    U([👤 Student]) --> UI

    subgraph FE["🖥️ Presentation Layer"]
        UI["app.py<br/>Streamlit UI + Page Router"]
        ST["style.py<br/>Custom CSS / Theme"]
        SS[("st.session_state<br/>profile · chat · saved · agent_result")]
        UI --- ST
        UI <--> SS
    end

    subgraph LOGIC["🧠 AI Logic Layer"]
        AI["ai.py<br/>Groq client · system prompt<br/>ask_ai() · get_recommendations()"]
        AG["agent.py<br/>compare_universities()<br/>find_matching_scholarships()<br/>create_application_checklist()"]
    end

    subgraph DATA["🗄️ Data Layer"]
        DP["data.py<br/>JSON loaders + search helpers"]
        subgraph JSON["data/"]
            J1[universities.json]
            J2[degrees.json]
            J3[scholarships.json]
            J4[entrance_tests.json]
        end
        DP --> JSON
    end

    LLM[["☁️ Groq API<br/>openai/gpt-oss-120b"]]
    SEC[/"🔐 st.secrets<br/>GROQ_API_KEY"/]

    UI -->|Advisor / Chat| AI
    UI -->|Agent tasks| AG
    AG -->|grounding data| DP
    AG -->|prompt + profile| AI
    AI -->|chat.completions| LLM
    SEC -.-> AI
    LLM -->|response| AI
    AI --> UI
```

### Layer Responsibilities

| Layer | File(s) | Responsibility |
|---|---|---|
| **Presentation** | `app.py`, `style.py` | Page navigation, forms, chat UI, session state, custom CSS |
| **AI Logic** | `ai.py` | Groq client, system prompt, profile injection, recommendations |
| **Agents** | `agent.py` | Task-specific prompts grounded with local data, then routed through `ask_ai()` |
| **Data** | `data.py`, `data/*.json` | Loads and filters universities, degrees, scholarships, entry tests |

---

## 🤖 AI Agents

EduPath AI uses **task-specific agents**. Each agent receives the student profile, pulls relevant records from the local JSON dataset, builds a structured prompt with strict rules, and sends it to the LLM.

### 🏫 1. University Comparison Agent
`compare_universities(profile)`

- Loads universities from `universities.json`.
- Filters by the student's **preferred city** (skips filtering for *Anywhere in Pakistan* or *Abroad*).
- Asks the LLM to compare the most relevant universities and return: **fit reason, relevant programs, strengths, things to verify, and a recommended next step**.
- Rule: *"Do not invent missing facts."*

### 💰 2. Scholarship Agent
`find_matching_scholarships(profile)`

- Loads scholarships from `scholarships.json` (name, type, description).
- Identifies the most relevant opportunities and explains: **why relevant, what to verify, commonly needed documents, and next action**.
- Rule: *"Never claim that the student is definitely eligible."*

### ✅ 3. Application Planning Agent
`create_application_checklist(profile)`

Generates a general checklist covering:

1. Academic documents
2. Identity documents
3. Entry test preparation
4. University research
5. Financial aid research
6. Application submission
7. Final verification

University-specific steps are clearly marked, and no requirements are invented.

### 🎯 Supporting AI Functions

| Function | Purpose |
|---|---|
| `ask_ai(question, profile)` | Core LLM call (temperature `0.4`, max `2000` tokens) with profile context + safety system prompt |
| `get_recommendations(profile)` | Top 3 degrees, why they fit, career paths, skills, university types, next 3 actions |

### Agent Workflow

```mermaid
sequenceDiagram
    participant S as Student
    participant A as app.py
    participant G as agent.py
    participant D as data.py
    participant L as ai.py
    participant Q as Groq LLM

    S->>A: Select task → Run Agent
    A->>G: agent_function(profile)
    G->>D: Load universities / scholarships
    D-->>G: Grounding data (JSON)
    G->>G: Build structured prompt + rules
    G->>L: ask_ai(prompt, profile)
    L->>Q: chat.completions.create()
    Q-->>L: Response
    L-->>A: Markdown result
    A-->>S: Show result + confirmation box
    S->>A: Save or Clear
```

> 🛡️ **Human-in-the-loop:** the agent never submits applications or makes decisions for the student. A confirmation notice is shown with every result.

---

## 🧰 Tech Stack

| Category | Technology | Version | Purpose |
|---|---|---|---|
| ![Python](https://img.shields.io/badge/-Python-3776AB?logo=python&logoColor=white) | **Python** | 3.10+ | Core language |
| ![Streamlit](https://img.shields.io/badge/-Streamlit-FF4B4B?logo=streamlit&logoColor=white) | **Streamlit** | `>=1.50.0` | Web UI, session state, secrets |
| ![Groq](https://img.shields.io/badge/-Groq-F55036) | **Groq Python SDK** | `>=0.31.0` | LLM inference client |
| ![OpenAI](https://img.shields.io/badge/-gpt--oss--120b-412991?logo=openai&logoColor=white) | **openai/gpt-oss-120b** | via Groq | Language model |
| ![JSON](https://img.shields.io/badge/-JSON-000000?logo=json&logoColor=white) | **JSON** | — | Local knowledge base |
| ![HTML5](https://img.shields.io/badge/-HTML5-E34F26?logo=html5&logoColor=white) ![CSS3](https://img.shields.io/badge/-CSS3-1572B6?logo=css3&logoColor=white) | **HTML / CSS** | — | Custom UI components injected through Streamlit |
| ![Git](https://img.shields.io/badge/-Git-F05032?logo=git&logoColor=white) ![GitHub](https://img.shields.io/badge/-GitHub-181717?logo=github&logoColor=white) | **Git / GitHub** | — | Version control |

**`requirements.txt`**

```txt
streamlit>=1.50.0
groq>=0.31.0
```

---

## 📂 Project Structure

```text
EduPath_AI/
├── app.py              # Streamlit UI, navigation, session state, page routing
├── ai.py               # Groq client, system prompt, ask_ai(), get_recommendations()
├── agent.py            # University, scholarship & application-checklist agents
├── data.py             # JSON data loaders and search helpers
├── style.py            # Custom CSS styling (apply_styles)
├── requirements.txt    # Python dependencies
└── data/
    ├── universities.json
    ├── degrees.json
    ├── scholarships.json
    └── entrance_tests.json
```

---

## ⚙️ How It Works

1. **Home** — Intro, feature overview, and AI transparency notice.
2. **Profile** — Student enters Intermediate group, percentage, location, budget, interests, and career goal. Stored in `st.session_state`.
3. **AI Advisor** — One click generates personalized degree and career recommendations.
4. **AI Chat** — Free-form Q&A; every question is automatically combined with the student's profile.
5. **AI Agent** — Choose one task (compare universities, find scholarships, or build a checklist) and run it.
6. **Saved** — Keep useful agent outputs in one place for the session.

```mermaid
flowchart LR
    A[🏠 Home] --> B[👤 Profile]
    B --> C[🎯 AI Advisor]
    B --> D[💬 AI Chat]
    B --> E[🧠 AI Agent]
    E --> F[🔖 Saved]
```

---

## 🚀 Getting Started

### Prerequisites

- Python **3.10 or higher**
- A free **Groq API key** → [console.groq.com](https://console.groq.com)

### 1. Clone the repository

```bash
git clone https://github.com/abrar35-cyber/EduPath_AI.git
cd EduPath_AI
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Add your Groq API key

The app reads the key from Streamlit secrets. Create `.streamlit/secrets.toml`:

```toml
GROQ_API_KEY = "your_groq_api_key_here"
```

> ⚠️ Add `.streamlit/secrets.toml` to your `.gitignore`. Never commit API keys.

### 5. Run the app

```bash
streamlit run app.py
```

Open **http://localhost:8501** in your browser.

### ☁️ Deploy on Streamlit Community Cloud

1. Push the repo to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io) → **New app** → select this repo and `app.py`.
3. Under **Advanced settings → Secrets**, paste:
   ```toml
   GROQ_API_KEY = "your_groq_api_key_here"
   ```
4. Click **Deploy**.

---

## 🛡 Responsible AI & Safety Guardrails

EduPath AI is designed to **inform, not decide**. Guardrails built into the system prompt and agent prompts:

- ✅ Uses simple, student-friendly language.
- ✅ Does not present uncertain information as confirmed fact.
- ✅ Tells students to **verify admission requirements, fees, and deadlines** on official university or scholarship websites.
- ❌ Never guarantees admission or scholarships.
- ❌ Never claims a student is definitely eligible.
- ❌ Never invents university-specific requirements.
- ❌ Never submits applications or makes decisions on the student's behalf.

---

## 🔮 Limitations & Roadmap

**Current limitations**

- Profile, chat history, and saved items live in session state and are **not persisted** after the browser session ends.
- University and scholarship coverage is limited to the curated JSON dataset.
- Agents are prompt-driven workflows grounded in local data (no live web retrieval yet).

**Planned improvements**

- [ ] Persistent user accounts and saved plans (database)
- [ ] Expand dataset: more universities, merit lists, fee structures, and deadlines
- [ ] Use `degrees.json` and `entrance_tests.json` inside dedicated agents (degree explorer, test-prep planner)
- [ ] RAG over official prospectuses and scholarship pages
- [ ] Urdu language support
- [ ] Downloadable PDF roadmap
- [ ] Deadline tracker with reminders

---

## 👨‍💻 Author

**Abrar Ahmed**
Computer Science graduate · Karachi, Pakistan

[![GitHub](https://img.shields.io/badge/GitHub-abrar35--cyber-181717?logo=github&logoColor=white)](https://github.com/abrar35-cyber)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Abrar%20Ahmed-0A66C2?logo=linkedin&logoColor=white)](https://www.linkedin.com/in/abrarahmedsoomro/)

---

<div align="center">

⭐ If you find this project useful, consider giving it a star!

*Built with ❤️ for Pakistani students*

</div>
