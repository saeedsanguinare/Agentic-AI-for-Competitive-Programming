"""
config.py — Central configuration for the Agentic CP Framework.
All settings are loaded from environment variables via python-dotenv.
"""
import os
import tempfile
from pathlib import Path
from dotenv import load_dotenv

# Load .env from the project root
ROOT = Path(__file__).parent.parent
load_dotenv(ROOT / ".env")


class Settings:
    # ── LLM ──────────────────────────────────────────────────────────────────
    LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "openai")          # openai | google | anthropic
    LLM_BASE_URL: str | None = os.getenv("LLM_BASE_URL", None)       # Optional custom endpoint
    LLM_API_KEY: str = os.getenv("LLM_API_KEY", "")
    LLM_MODEL: str = os.getenv("LLM_MODEL", "gpt-4o-mini")
    LLM_TEMPERATURE: float = float(os.getenv("LLM_TEMPERATURE", "0.2"))
    LLM_MAX_TOKENS: int = int(os.getenv("LLM_MAX_TOKENS", "4096"))

    # ── Pipeline ─────────────────────────────────────────────────────────────
    MAX_ITERATIONS: int = int(os.getenv("MAX_ITERATIONS", "3"))
    EXECUTION_TIMEOUT: int = int(os.getenv("EXECUTION_TIMEOUT", "10"))   # seconds

    # ── Execution Sandbox ─────────────────────────────────────────────────────
    GPP_PATH: str = os.getenv("GPP_PATH", "g++")
    # Use system temp dir to avoid paths with Unicode characters (breaks g++ on Windows)
    SANDBOX_TEMP_DIR: Path = Path(os.getenv("SANDBOX_TEMP_DIR", str(Path(tempfile.gettempdir()) / "agentcp_sandbox")))

    # ── ChromaDB ─────────────────────────────────────────────────────────────
    CHROMA_PERSIST_DIR: str = os.getenv(
        "CHROMA_PERSIST_DIR", str(ROOT / "data" / "chroma_db")
    )
    CHROMA_COLLECTION: str = os.getenv("CHROMA_COLLECTION", "algorithms")
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
    RETRIEVAL_TOP_K: int = int(os.getenv("RETRIEVAL_TOP_K", "5"))

    # ── App ───────────────────────────────────────────────────────────────────
    APP_HOST: str = os.getenv("APP_HOST", "0.0.0.0")
    APP_PORT: int = int(os.getenv("APP_PORT", "8000"))
    CORS_ORIGINS: list[str] = os.getenv(
        "CORS_ORIGINS", "http://localhost:5173,http://localhost:3000"
    ).split(",")

    # ── Logging ───────────────────────────────────────────────────────────────
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")


settings = Settings()
