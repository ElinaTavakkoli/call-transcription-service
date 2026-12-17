import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent

INPUT_DIR = BASE_DIR / "input"
PROCESSED_DIR = BASE_DIR / "processed"
FAILED_DIR = BASE_DIR / "failed"
LOG_DIR = BASE_DIR / "logs"

POLL_INTERVAL = int(os.getenv("POLL_INTERVAL", "30"))

MODEL_NAME = os.getenv("WHISPER_MODEL", "small")

API_URL = os.getenv("API_URL", "")