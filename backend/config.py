"""Central configuration. Every tunable is an environment variable (see backend/.env.example)."""

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
ENV_PATH = BASE_DIR / ".env"

load_dotenv(dotenv_path=ENV_PATH)


def _env_bool(name: str, default: bool) -> bool:
    return os.getenv(name, str(default)).strip().lower() in {"1", "true", "yes", "on"}


def _env_list(name: str, default: str) -> list[str]:
    return [item.strip() for item in os.getenv(name, default).split(",") if item.strip()]


# --- Storage ---------------------------------------------------------------
DATA_DIR = Path(os.getenv("DATA_DIR", str(BASE_DIR / "data"))).resolve()
UPLOADS_DIR = DATA_DIR / "uploads"
VECTOR_DB_DIR = DATA_DIR / "vector_db"

DATA_DIR.mkdir(parents=True, exist_ok=True)
UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
VECTOR_DB_DIR.mkdir(parents=True, exist_ok=True)

SQLITE_DATABASE_URL = os.getenv("SQLITE_DATABASE_URL", f"sqlite+aiosqlite:///{(DATA_DIR / 'mygpt.db').as_posix()}")
VECTOR_COLLECTION_NAME = os.getenv("VECTOR_COLLECTION_NAME", "mygpt_chunks")

# --- Auth ------------------------------------------------------------------
# No default on purpose: a guessable signing key would let anyone forge tokens.
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "").strip()
if not JWT_SECRET_KEY:
    raise RuntimeError(
        "JWT_SECRET_KEY is not set. Add it to backend/.env "
        "(generate one with: python -c \"import secrets; print(secrets.token_urlsafe(48))\")."
    )
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
JWT_ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("JWT_ACCESS_TOKEN_EXPIRE_MINUTES", "60"))

# Comma separated list of browser origins allowed to call the API.
CORS_ORIGINS = _env_list("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")

# --- Embeddings ------------------------------------------------------------
# Provider names are registered in backend/services/embeddings/__init__.py.
EMBEDDING_PROVIDER = os.getenv("EMBEDDING_PROVIDER", "fastembed").strip().lower()
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "BAAI/bge-small-en-v1.5").strip()
# BGE models are trained to see an instruction in front of *queries* (not passages).
# Empty string disables the prefix (right for symmetric models such as all-MiniLM).
EMBEDDING_QUERY_PREFIX = os.getenv(
    "EMBEDDING_QUERY_PREFIX",
    "Represent this sentence for searching relevant passages: ",
)
EMBEDDING_CACHE_DIR = os.getenv("EMBEDDING_CACHE_DIR") or None

# --- Retrieval -------------------------------------------------------------
TOP_K = int(os.getenv("TOP_K", "4"))
# Minimum cosine similarity for a chunk to be shown to the LLM. Calibrated for bge-small on the
# eval set (eval/results.md): gold chunks scored >= 0.58, off-topic questions <= 0.51.
# Re-calibrate (python -m eval.run_eval) if you change EMBEDDING_MODEL.
SIMILARITY_THRESHOLD = float(os.getenv("SIMILARITY_THRESHOLD", "0.50"))
# "dense" = vector search only (default: best on the eval set), "hybrid" = vector + BM25 merged
# with reciprocal rank fusion (scored lower on the eval set; kept for keyword-heavy corpora).
RETRIEVAL_MODE = os.getenv("RETRIEVAL_MODE", "dense").strip().lower()
RRF_K = int(os.getenv("RRF_K", "60"))

# --- Chunking / limits -----------------------------------------------------
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "800"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "150"))
MAX_DOCUMENTS = int(os.getenv("MAX_DOCUMENTS", "10"))
MAX_UPLOAD_BYTES = int(os.getenv("MAX_UPLOAD_MB", "20")) * 1024 * 1024
SUPPORTED_EXTENSIONS = {".pdf", ".txt"}

# --- LLM (OpenRouter) ------------------------------------------------------
# Only needed for answering questions; uploads and retrieval work without it.
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "").strip()
# Tried in order; the next model is used when one times out, is rate limited or errors.
OPENROUTER_CHAT_MODELS = _env_list(
    "OPENROUTER_CHAT_MODELS",
    "google/gemma-4-31b-it:free,nvidia/nemotron-3.5-lightning:free,openrouter/free",
)
OPENROUTER_TIMEOUT_SECONDS = int(os.getenv("OPENROUTER_TIMEOUT_SECONDS", "60"))
OPENROUTER_SITE_URL = os.getenv("OPENROUTER_SITE_URL", "http://localhost:5173")
OPENROUTER_APP_NAME = os.getenv("OPENROUTER_APP_NAME", "RagGPT")
OPENROUTER_URL = os.getenv("OPENROUTER_URL", "https://openrouter.ai/api/v1/chat/completions")
CHAT_HISTORY_LIMIT = int(os.getenv("CHAT_HISTORY_LIMIT", "200"))
