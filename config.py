# config.py — Updated with .env + Groq support
# ─────────────────────────────────────────────────────────────

import os
from dotenv import load_dotenv

# Load .env file — must be called before os.environ.get()
load_dotenv()

# ── PATH SETTINGS ──────────────────────────────────────────────
BASE_DIR      = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')

# ── FILE SETTINGS ──────────────────────────────────────────────
ALLOWED_EXTENSIONS = {'pdf', 'docx'}
MAX_FILE_SIZE      = 16 * 1024 * 1024
MAX_RESUMES        = 10

# ── FLASK SETTINGS ─────────────────────────────────────────────
SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-key-change-in-production')
DEBUG      = os.environ.get('DEBUG', 'True').lower() == 'true'

# ── AI SETTINGS ────────────────────────────────────────────────
# Groq (free) — get key at console.groq.com
GROQ_API_KEY = os.environ.get('GROQ_API_KEY', '')

# Which AI model to use
# llama-3.3-70b-versatile = smarter, slightly slower (still free)
GROQ_MODEL = os.environ.get('GROQ_MODEL', 'llama-3.3-70b-versatile')
# ── NLP SETTINGS ───────────────────────────────────────────────
MIN_MATCH_SCORE    = 0.0
TOP_KEYWORDS_COUNT = 15

# ── SCORE LABELS ───────────────────────────────────────────────
SCORE_LABELS = {
    (0.75, 1.00): 'Excellent Match',
    (0.50, 0.75): 'Good Match',
    (0.25, 0.50): 'Partial Match',
    (0.00, 0.25): 'Low Match',
}