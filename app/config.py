import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Base directory
BASE_DIR = Path(__file__).resolve().parent.parent

# API Keys
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# Model settings (configured via .env)
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "")
GEMINI_THINKING_LEVEL = os.getenv("GEMINI_THINKING_LEVEL", "").upper()
SPACY_MODEL = os.getenv("SPACY_MODEL", "")

# Retry settings for API rate limits and 503 overload errors
GEMINI_MAX_RETRIES = 4
GEMINI_RETRY_DELAY = 5  # seconds to wait between retries (multiplied by attempt number)

# Database
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./smarthire.db")

# Media directory for uploaded resumes
MEDIA_DIR = BASE_DIR / "media"
MEDIA_DIR.mkdir(exist_ok=True)

# Templates directory
TEMPLATES_DIR = BASE_DIR / "app" / "templates"

# Static files directory
STATIC_DIR = BASE_DIR / "app" / "static"

# Interview settings
QUESTION_TIMEOUT_SECONDS = 120
WARNING_BEFORE_TIMEOUT_SECONDS = 30
PING_INTERVAL_SECONDS = 30
MIN_ANSWER_WORDS = 15  # Prompt to elaborate if answer is shorter
BASIC_TO_INTERMEDIATE_THRESHOLD = 6  # Score >= 6 to unlock intermediate
INTERMEDIATE_TO_HARD_THRESHOLD = 7   # Score >= 7 to unlock hard
