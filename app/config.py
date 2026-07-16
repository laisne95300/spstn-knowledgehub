from __future__ import annotations
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
STORAGE_DIR = BASE_DIR / "storage"
DOCUMENT_DIR = STORAGE_DIR / "documents"
TMP_DIR = STORAGE_DIR / "tmp"
DB_FILE = STORAGE_DIR / "spstn.db"
for path in (STORAGE_DIR, DOCUMENT_DIR, TMP_DIR):
    path.mkdir(parents=True, exist_ok=True)

APP_NAME = "SPSTN GED conversationnelle"
SECRET_KEY = os.getenv("SPSTN_SECRET_KEY", "dev-change-me")
HOST = os.getenv("SPSTN_HOST", "0.0.0.0")
PORT = int(os.getenv("SPSTN_PORT", "8765"))
DATABASE_URL = os.getenv("SPSTN_DATABASE_URL") or f"sqlite:///{DB_FILE.as_posix()}"
TESSERACT_CMD = os.getenv("SPSTN_TESSERACT_CMD", "")
MAX_UPLOAD_MB = int(os.getenv("SPSTN_MAX_UPLOAD_MB", "50"))
