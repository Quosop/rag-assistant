import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.getenv("DATA_DIR", ROOT / "data"))
DB_DIR = Path(os.getenv("DB_DIR", ROOT / "db"))
BOT_DB_PATH = Path(os.getenv("BOT_DB_PATH", ROOT / "storage" / "bot.sqlite3"))

COLLECTION = "knowledge"

EMBED_MODEL = os.getenv("EMBED_MODEL", "intfloat/multilingual-e5-base")

TOP_K = int(os.getenv("TOP_K", "5"))
MIN_SCORE = float(os.getenv("MIN_SCORE", "0.0"))
CHUNK_MAX_CHARS = int(os.getenv("CHUNK_MAX_CHARS", "1800"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "200"))
HISTORY_MESSAGES = int(os.getenv("HISTORY_MESSAGES", "4"))

GIGACHAT_CREDENTIALS = os.getenv("GIGACHAT_CREDENTIALS", "")
GIGACHAT_SCOPE = os.getenv("GIGACHAT_SCOPE", "GIGACHAT_API_PERS")
GIGACHAT_MODEL = os.getenv("GIGACHAT_MODEL", "GigaChat-2")
GIGACHAT_VERIFY_SSL = os.getenv("GIGACHAT_VERIFY_SSL", "false").lower() == "true"
GIGACHAT_CA_BUNDLE = os.getenv("GIGACHAT_CA_BUNDLE", "")

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
