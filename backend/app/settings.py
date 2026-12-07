"""Small environment-backed settings for local development."""

import os
import secrets
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[2]
load_dotenv(ROOT_DIR / ".env")
DEFAULT_MODEL_CACHE = ROOT_DIR / ".cache" / "torchxrayvision"

APP_ENV = os.getenv("APP_ENV", "development")
DATABASE_URL = os.getenv("DATABASE_URL") or f"sqlite:///{(ROOT_DIR / 'medvision.db').as_posix()}"
MODEL_CACHE_DIR = Path(os.getenv("MEDVISION_MODEL_CACHE", str(DEFAULT_MODEL_CACHE))).expanduser()
if not MODEL_CACHE_DIR.is_absolute():
    MODEL_CACHE_DIR = (ROOT_DIR / MODEL_CACHE_DIR).resolve()
MODEL_WEIGHTS = os.getenv("MEDVISION_MODEL_WEIGHTS", "densenet121-res224-all")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "")

# In development a process-local key keeps the API usable without extra setup.
# Set a stable random value in .env so sessions survive backend restarts.
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "").strip()
if not JWT_SECRET_KEY and APP_ENV.lower() != "production":
    JWT_SECRET_KEY = secrets.token_urlsafe(48)
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
BOOTSTRAP_ADMIN_EMAIL = os.getenv("MEDVISION_BOOTSTRAP_ADMIN_EMAIL", "").strip().lower()
BOOTSTRAP_ADMIN_PASSWORD = os.getenv("MEDVISION_BOOTSTRAP_ADMIN_PASSWORD", "")

