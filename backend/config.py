import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
ENV_PATH = BASE_DIR / ".env"
DATA_DIR = BASE_DIR / "data"
UPLOADS_DIR = DATA_DIR / "uploads"
VECTOR_DB_DIR = DATA_DIR / "vector_db"

DATA_DIR.mkdir(parents=True, exist_ok=True)
UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
VECTOR_DB_DIR.mkdir(parents=True, exist_ok=True)

load_dotenv(dotenv_path=ENV_PATH)

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

if not OPENROUTER_API_KEY:
    raise ValueError("OPENROUTER_API_KEY is not set in backend/.env.")

# Fast free first, then router fallback
OPENROUTER_CHAT_MODELS = [
    model.strip()
    for model in os.getenv(
        "OPENROUTER_CHAT_MODELS",
        "liquid/lfm-2.5-1.2b-instruct:free,openrouter/free",
    ).split(",")
    if model.strip()
]

OPENROUTER_TIMEOUT_SECONDS = int(os.getenv("OPENROUTER_TIMEOUT_SECONDS", "60"))
OPENROUTER_SITE_URL = os.getenv("OPENROUTER_SITE_URL", "http://localhost:5173")
OPENROUTER_APP_NAME = os.getenv("OPENROUTER_APP_NAME", "myGPT")

DEFAULT_USER_ID = os.getenv("DEFAULT_USER_ID", "local-user")
SQLITE_DATABASE_URL = os.getenv("SQLITE_DATABASE_URL", f"sqlite+aiosqlite:///{(DATA_DIR / 'mygpt.db').as_posix()}")
VECTOR_COLLECTION_NAME = os.getenv("VECTOR_COLLECTION_NAME", "mygpt_chunks")
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "dev-secret-change-me")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
JWT_ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("JWT_ACCESS_TOKEN_EXPIRE_MINUTES", "60"))

# Optional settings
MAX_DOCUMENTS = 10
CHUNK_SIZE = 800
CHUNK_OVERLAP = 150
TOP_K = 3
