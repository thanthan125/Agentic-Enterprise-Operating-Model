import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL_DEFAULT = os.getenv("GEMINI_MODEL_DEFAULT", "gemini-2.0-flash")
DB_PATH = os.getenv("DB_PATH", "audit_logs.db")

if not GEMINI_API_KEY:
    raise RuntimeError("Missing GEMINI_API_KEY. Put it in .env")
