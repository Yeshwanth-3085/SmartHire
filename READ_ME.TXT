SMARTHIRE — AI POWERED INTERVIEW AND RESUME ANALYZER

This application automates the hiring pipeline using AI-driven resume parsing,
skill extraction, and real-time adaptive technical interviews powered by Google Gemini.
It features a dual-panel system with separate Admin and Applicant interfaces.

---

NOTE:

- Do NOT modify or move files. Keep the folder structure intact.
- If you only want to run the application, skip to Step 4.
- The system requires a valid Google Gemini API key for AI features.

Environment Info:

- Python 3.13+ is required.
- SQLite is used as the database (no external DB setup needed).
- Microsoft Edge is required for desktop app mode.

---

1. ENVIRONMENT SETUP

---

Create a virtual environment:

Windows:
python -m venv venv
venv\Scripts\activate

Install dependencies:

pip install -r requirements.txt

Download spaCy language model:

python -m spacy download en_core_web_sm

---

2. CONFIGURATION

---

Create a ".env" file in the project root (or edit the existing one):

GEMINI_API_KEY=your-google-gemini-api-key-here
GEMINI_MODEL=gemini-4-hydrogen
GEMINI_THINKING_LEVEL=LOW
SPACY_MODEL=en_core_web_sm
DATABASE_URL=sqlite:///./smarthire.db
SECRET_KEY=your-secret-key-here

IMPORTANT:
A valid Gemini API key is required for:
- Resume skill extraction
- Interview question generation
- Answer scoring and feedback

Get your API key from: https://aistudio.google.com/apikey

---

3. PROJECT STRUCTURE

---

SmartHire/
├── app/
│   ├── api/                    → REST API endpoints
│   │   ├── candidates.py       → Resume upload, candidate CRUD
│   │   ├── dashboard.py        → Aggregated statistics
│   │   ├── interviews.py       → Interview CRUD and reports
│   │   └── job_roles.py        → Job role management
│   ├── models/                 → SQLModel database schemas
│   │   ├── candidate.py        → Candidate table
│   │   ├── interview.py        → Interview table
│   │   ├── job_role.py         → Job role table
│   │   └── question.py         → Interview question table
│   ├── services/               → Core AI and processing logic
│   │   ├── answer_scorer.py    → Gemini-based answer evaluation
│   │   ├── question_generator.py → Adaptive question generation
│   │   ├── resume_parser.py    → PDF/DOCX text extraction
│   │   ├── skill_extractor.py  → NLP + Gemini skill parsing
│   │   └── skills_db.py        → Skill taxonomy database
│   ├── static/
│   │   ├── css/styles.css      → Global stylesheet
│   │   └── favicon.png         → Browser tab icon
│   ├── templates/              → Jinja2 HTML templates
│   │   ├── admin_base.html     → Admin layout (with sidebar)
│   │   ├── admin_login.html    → Admin login page
│   │   ├── admin_report.html   → Admin interview report
│   │   ├── apply.html          → Applicant resume upload
│   │   ├── base.html           → Applicant layout (no sidebar)
│   │   ├── candidates.html     → Admin candidate management
│   │   ├── dashboard.html      → Admin dashboard
│   │   ├── interview_room.html → Real-time AI interview
│   │   ├── job_roles.html      → Admin job role management
│   │   ├── landing.html        → Home page with splash screen
│   │   └── report.html         → Interview report (dual-mode)
│   ├── websocket/
│   │   └── interview_handler.py → WebSocket interview state machine
│   ├── config.py               → App configuration
│   ├── database.py             → Database engine and sessions
│   └── main.py                 → FastAPI app entry point
├── media/                      → Uploaded resume files
├── resumes/                    → 150 generated test resumes (DOCX)
├── .env                        → Environment variables
├── credentials.txt             → Admin login credentials reference
├── generate_resumes.py         → Script to generate test resumes
├── requirements.txt            → Pinned Python dependencies
├── run.py                      → Server launcher (opens default browser)
├── SmartHire.bat               → Double-click launcher (with console)
└── test_resume.docx            → Sample resume for testing

---

4. RUNNING THE APPLICATION

---

Option A — Double-click Launcher (recommended):

Double-click:
SmartHire.bat

This will:
- Automatically create "venv", install dependencies, and download the spaCy model if "venv" does not exist yet
- Open a console window showing server logs
- Start the FastAPI backend (http://127.0.0.1:8000)
- Open the site in your default browser
- Press Ctrl+C in the console to stop the server

Option B — Command Line:

venv\Scripts\activate
python run.py

Same as Option A, runs from an existing terminal.

Option C — Standard Server (with hot-reload for development):

venv\Scripts\activate
uvicorn app.main:app --reload

Then open http://127.0.0.1:8000 in any browser.

---

5. USAGE — ADMIN PANEL

---

Login Credentials:
- Username: admin
- Password: smarthire123

Admin Features:

1. Dashboard
   - View total candidates, active job roles, completed interviews
   - See average interview scores
   - Delete interview records

2. Job Roles
   - Create, edit, activate/deactivate, and delete job positions
   - Define required skills per role
   - Set experience levels (Junior / Mid / Senior / Any)

3. Candidates
   - Upload resumes (PDF or DOCX)
   - AI automatically extracts: name, email, phone, and skills
   - View candidate profiles and extracted data
   - Delete candidates (cascades to related interviews)

4. Interview Reports
   - View detailed question-by-question analysis
   - See per-skill performance breakdowns
   - Review scores: relevance, accuracy, depth (each out of 10)
   - Read AI-generated feedback for each answer

---

6. USAGE — APPLICANT FLOW

---

1. Click "Apply for Job" on the landing page
2. Upload your resume (PDF or DOCX)
3. Select a job role from available positions
4. Click "Start Interview" to enter the AI Interview Room

AI Interview Room:
- Real-time WebSocket communication with Gemini AI
- Speech-to-Text (STT) for voice-based answers
- Text-to-Speech (TTS) for AI question delivery
- Adaptive difficulty: basic → intermediate → hard
- Proctoring panel with webcam monitoring
- Tab-switch detection with warning system
- Elaboration prompts for short answers

After completion:
- View overall score percentage
- See per-skill breakdown
- Access detailed interview report

---

7. AI INTERVIEW SYSTEM

---

The interview engine is an adaptive state machine powered by Gemini 4 Hydrogen:

Flow:
1. Skills matched between candidate resume and job role requirements
2. For each skill, questions start at BASIC difficulty
3. Score >= 6/10 unlocks INTERMEDIATE questions
4. Score >= 7/10 unlocks HARD questions
5. Each answer is scored on three dimensions:
   - Relevance (0-10)
   - Accuracy (0-10)
   - Depth (0-10)
6. AI generates personalized feedback per answer
7. Final report aggregates all scores with skill-wise breakdown

---

8. PROCTORING SYSTEM

---

The interview room includes a built-in proctoring panel:

- Webcam Monitoring
  • Live video feed in the corner
  • Camera status indicator (On/Off)
  • Detailed error messages for camera issues

- Tab Switch Detection
  • Tracks how many times the candidate leaves the tab
  • Visual warning counter
  • Full-screen red warning overlay on detected switch

- Browser Compatibility
  • Uses Page Visibility API (document.visibilityState)
  • Explicit video.play() for autoplay policy compliance
  • Handles NotReadableError, NotFoundError, NotAllowedError

---

9. TECH STACK

---

Backend:
- FastAPI (async Python web framework)
- SQLModel (ORM with Pydantic validation)
- SQLite (zero-config database)
- WebSockets (real-time interview communication)

AI / NLP:
- Google Gemini 4 Hydrogen (question generation, scoring, skill extraction)
- spaCy + en_core_web_sm (NLP entity recognition)
- RapidFuzz (fuzzy skill matching)

Frontend:
- Jinja2 (server-side templating)
- Vanilla HTML5 / CSS3 / JavaScript (no frameworks)
- Web Speech API (STT + TTS)
- WebRTC (camera access via getUserMedia)

Document Processing:
- pdfplumber (PDF text extraction)
- python-docx (DOCX text extraction)

---

10. DATABASE

---

The system uses SQLite with four tables:

- candidates     → Name, email, resume path, extracted skills
- job_roles      → Title, description, required skills, experience level
- interviews     → Status, scores, matched skills, timestamps
- interview_questions → Per-question scores, feedback, difficulty

Cascade Deletion:
- Deleting a Candidate removes all their interviews and questions
- Deleting a Job Role removes all associated interviews and questions
- Deleting an Interview removes all its questions

The database is auto-created on first startup. No manual setup needed.

---

11. TEST DATA GENERATION

---

To generate 150 sample resumes for bulk testing:

python generate_resumes.py

This creates realistic DOCX resumes in the resumes/ folder, each with:
- Unique name, email, phone number
- Professional summary
- 6-12 technical skills across varied domains
- 1-3 work experiences with bullet points
- Education from real universities
- 0-3 industry certifications

Use these to test resume upload and skill extraction at scale.

---

FEATURES

---

- Resume parsing (PDF and DOCX)
- AI-powered skill extraction (Gemini + spaCy + Fuzzy matching)
- Adaptive AI interview system with difficulty progression
- Real-time WebSocket interview flow
- Speech-to-Text and Text-to-Speech integration
- Webcam proctoring with tab-switch detection
- Separate Admin and Applicant interfaces
- Interview reports with per-skill breakdowns
- Dashboard with aggregate statistics
- Cascade database deletion (no orphan records)
- Splash screen animation on app launch (plays once per session)
- Light and Dark theme toggle (persists across pages and sessions)
- Test resume generator (150 realistic DOCX resumes)
- Custom favicon across all pages

---

NOTES

---

- This system is intended for research, educational, and portfolio use.
- Admin credentials are hardcoded. Change them before any public deployment.
- HTTPS is required for camera/microphone access on non-localhost deployments.
- The Gemini API key must have sufficient quota for interview sessions.
- Each full interview consumes approximately 10-15 API calls.
- Theme preference is stored in the browser's localStorage.

---
