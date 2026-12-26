# SmartHire — AI-Powered Interview & Resume Analyzer

SmartHire is a full-stack hiring and technical screening platform built with **FastAPI**, **SQLModel**, **spaCy**, and **Google Gemini**. It automates candidate resume parsing, skill matching, and real-time adaptive voice/text technical interviews with built-in browser proctoring and detailed evaluation reports.

![Python](https://img.shields.io/badge/Python-3.13%2B-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.135-009688?logo=fastapi&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-SQLModel-003B57?logo=sqlite&logoColor=white)
![Google Gemini](https://img.shields.io/badge/Google%20Gemini-4%20Hydrogen-4285F4?logo=googlegemini&logoColor=white)

---

## ✨ Key Features

- **Dual Portal Architecture**
  - **Applicant Portal (`/apply`)**: Upload a resume (`PDF` / `DOCX`), select an open job role, and enter an AI-conducted technical interview.
  - **Admin Portal (`/admin`)**: Manage job roles, review extracted candidate profiles, monitor dashboard analytics, and inspect interview reports.
- **Automated Resume Parsing & Skill Extraction**
  - Extracts raw text from PDF (`pdfplumber`) and DOCX (`python-docx`) files including tables.
  - Combines **spaCy** (`PhraseMatcher`), regex patterns, and **RapidFuzz** fuzzy matching against a curated skill taxonomy and alias database to extract contact info, years of experience, and technical skills.
- **Real-Time Adaptive AI Interviews (WebSockets)**
  - Streams questions and scores in real time over `/ws/interview/{interview_id}`.
  - Selects up to the 5 most relevant overlapping skills between the candidate's resume and the target role.
  - Progresses per skill from **Basic → Intermediate → Hard** based on live performance thresholds (`>= 6` to unlock Intermediate, `>= 7` to unlock Hard).
  - Prompts candidates to elaborate if an answer is shorter than 15 words.
- **Multi-Dimensional AI Scoring**
  - Evaluates each response using **Google Gemini** (`gemini-4-hydrogen`, `thinking_level=LOW`) across three weighted criteria:
    - **Accuracy** (45%)
    - **Depth** (30%)
    - **Relevance** (25%)
  - Generates constructive per-question feedback and per-skill score breakdowns.
- **Voice & Proctoring Suite**
  - **Web Speech API** for Speech-to-Text (STT) answers and Text-to-Speech (TTS) question delivery.
  - **WebRTC Webcam Monitoring** (`getUserMedia`) with live status feedback.
  - **Tab-Switch Detection** using the Page Visibility API with warning overlays and counters.
- **Bulk Test Data Generator**
  - Includes `generate_resumes.py` to generate 150 realistic `.docx` resumes for testing skill extraction at scale.

---

## 🏗️ Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Backend** | FastAPI, Uvicorn, WebSockets, SQLModel, SQLite |
| **AI / LLM** | Google GenAI SDK (`google-genai`), Gemini (`gemini-4-hydrogen`, `ThinkingLevel.LOW`) |
| **NLP & Parsing** | spaCy (`en_core_web_sm` / `en_core_web_lg`), RapidFuzz, `pdfplumber`, `python-docx` |
| **Frontend** | Jinja2 Templates, Vanilla HTML5 / CSS3 / JavaScript (Light & Dark theme) |
| **Browser APIs** | Web Speech API (STT/TTS), WebRTC (`getUserMedia`), Page Visibility API |

---

## 📂 Project Structure

```text
SmartHire/
├── app/
│   ├── api/
│   │   ├── candidates.py         # Resume upload, parsing, candidate CRUD
│   │   ├── dashboard.py          # Aggregated recruiter stats & recent interviews
│   │   ├── interviews.py         # Interview initialization, reports, deletion
│   │   └── job_roles.py          # Job role CRUD endpoints
│   ├── models/
│   │   ├── candidate.py          # Candidate schema
│   │   ├── interview.py          # Interview state & score schema
│   │   ├── job_role.py           # Job role schema
│   │   └── question.py           # Per-question Q&A and score schema
│   ├── services/
│   │   ├── answer_scorer.py      # Gemini answer evaluation + retry handling
│   │   ├── question_generator.py # Adaptive question & skill selection via Gemini
│   │   ├── resume_parser.py      # PDF & DOCX text extraction
│   │   ├── skill_extractor.py    # spaCy + RapidFuzz contact & skill extraction
│   │   └── skills_db.py          # Curated technical skills & alias mappings
│   ├── static/                   # CSS stylesheets & favicon
│   ├── templates/                # Jinja2 HTML views (Admin & Applicant UI)
│   ├── websocket/
│   │   └── interview_handler.py  # Real-time WebSocket interview state machine
│   ├── config.py                 # Environment variables & interview thresholds
│   ├── database.py               # SQLite/SQLModel engine & table creation
│   └── main.py                   # FastAPI entrypoint, page routes & auth
├── docs/                         # Project presentations, IEEE paper & report
├── media/                        # Uploaded candidate resumes
├── resumes/                      # Generated sample DOCX resumes
├── generate_resumes.py           # Generates 150 synthetic test resumes
├── requirements.txt              # Pinned Python dependencies
├── run.py                        # Launches Uvicorn and opens default browser
└── SmartHire.bat                 # Windows one-click server launcher
```

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.13+**
- A valid **Google Gemini API Key** from [Google AI Studio](https://aistudio.google.com/apikey)

### 1. Clone the Repository

```bash
git clone https://github.com/Yeshwanth-3085/SmartHire.git
cd SmartHire
```

### 2. Create a Virtual Environment & Install Dependencies

**Windows (PowerShell / CMD):**
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

### 3. Configure Environment Variables

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your-google-gemini-api-key-here
GEMINI_MODEL=gemini-4-hydrogen
GEMINI_THINKING_LEVEL=LOW
SPACY_MODEL=en_core_web_sm
DATABASE_URL=sqlite:///./smarthire.db
SECRET_KEY=change-this-in-production
```

> **Note:** Make sure `.env` and `smarthire.db` are listed in `.gitignore` before pushing to GitHub so secrets and local candidate data are never committed.

### 4. Run the Application

**Option A — Python Launcher (opens browser automatically):**
```bash
python run.py
```

**Option B — Windows Batch Launcher (auto-creates `venv` & installs dependencies on first run):**
Double-click `SmartHire.bat`.

**Option C — Development Server (with hot reload):**
```bash
uvicorn app.main:app --reload
```

Open **`http://127.0.0.1:8000`** in your browser. The SQLite database (`smarthire.db`) is initialized automatically on first startup.

---

## 🔐 Default Admin Credentials

- **URL:** `http://127.0.0.1:8000/admin/login`
- **Username:** `admin`
- **Password:** `smarthire123`

> ⚠️ **Security Notice:** Admin credentials in `app/main.py` are intended for local development, academic demos, and portfolio use. Replace them with proper authentication and password hashing before any public deployment.

---

## 🔄 How the Adaptive Interview Works

```text
Resume Upload (PDF/DOCX)
        │
        ▼
Skill Extraction (spaCy + RapidFuzz)
        │
        ▼
Role Skill Matching ──► Select Top 5 Skills (Gemini)
        │
        ▼
For each skill:
  [Basic] ──(score >= 6)──► [Intermediate] ──(score >= 7)──► [Hard]
        │
        ▼
Weighted Score & Feedback ──► Final Interview Report
```

1. **Skill Selection:** Matches candidate skills against the selected `JobRole.required_skills` and uses Gemini to prioritize up to 5 skills.
2. **Dynamic Questioning:** Generates one targeted question at a time using recent Q&A history for context.
3. **Timeout & Elaboration:** Each question has a 120-second limit (`QUESTION_TIMEOUT_SECONDS`) with a 30-second warning, and prompts for elaboration if the answer has fewer than 15 words.
4. **Resilient Scoring:** Built-in exponential backoff retries (`GEMINI_MAX_RETRIES = 4`) handle transient `429` rate limits and `503` errors.

---

## 🔌 API & Route Overview

| Type | Path | Description |
| :--- | :--- | :--- |
| **Page** | `GET /` | Landing page (Admin / Applicant portal selector) |
| **Page** | `GET /apply` | Applicant resume upload & role selection |
| **Page** | `GET /interview/{id}` | Live AI interview room (WebRTC + Web Speech + WebSocket) |
| **Page** | `GET /interview/{id}/report` | Post-interview score breakdown & feedback report |
| **Page** | `GET /admin/dashboard` | Admin analytics dashboard |
| **REST** | `/api/job-roles` | Create, list, update, and delete job roles |
| **REST** | `/api/candidates` | Upload resumes, list, inspect, and delete candidates |
| **REST** | `/api/interviews` | Start interviews, list sessions, fetch reports, delete records |
| **REST** | `/api/dashboard/stats` | Aggregate metrics and recent interview activity |
| **WS** | `/ws/interview/{id}` | Real-time adaptive interview session |

FastAPI also serves interactive API documentation at **`http://127.0.0.1:8000/docs`**.

---

## 🧪 Generating Sample Resumes

To generate 150 realistic `.docx` test resumes in the `resumes/` directory:

```bash
python generate_resumes.py
```

---

## 📝 Notes & Requirements

- **HTTPS for Proctoring:** Browsers allow webcam and microphone access on `http://127.0.0.1` / `localhost`. Non-local deployments require HTTPS.
- **API Usage:** A typical full interview session uses roughly 10–15 Gemini API requests.
