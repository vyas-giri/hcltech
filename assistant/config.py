import os

from dotenv import load_dotenv

from cleaning.config import ROOT

load_dotenv(ROOT / ".env")

LLM_URL = os.getenv("LLM_URL", "https://openrouter.ai/api/v1/chat/completions")
LLM_MODEL = os.getenv("LLM_MODEL", "openai/gpt-4o-mini")
LLM_KEY = os.getenv("OPENROUTER_API_KEY", "")
LLM_TIMEOUT = 30

GUARD_MODEL = "protectai/deberta-v3-base-prompt-injection-v2"
USE_ML_GUARD = os.getenv("USE_ML_GUARD", "1") == "1"
GUARD_THRESHOLD = 0.9

AUDIT_DB = ROOT / "audit.db"
MAX_SOURCES = 3
