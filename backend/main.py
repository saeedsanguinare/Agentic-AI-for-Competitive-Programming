"""
main.py — FastAPI application entrypoint.
"""
import logging
import sys
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.config import settings
from backend.routers import health, solve, knowledge

# ── Logging ──────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL, logging.INFO),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger("agentcp")

# ── App ───────────────────────────────────────────────────────────────────────
app = FastAPI(
    title="Agentic Competitive Programming Framework",
    description=(
        "A multi-stage agentic system for automated reasoning in competitive programming. "
        "Demonstrates constraint-aware planning, RAG-based strategy retrieval, "
        "iterative code generation, and validation with critic feedback."
    ),
    version="1.0.0",
)

# ── CORS ──────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS + ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ───────────────────────────────────────────────────────────────────
app.include_router(health.router, prefix="/api/v1", tags=["health"])
app.include_router(solve.router, prefix="/api/v1", tags=["pipeline"])
app.include_router(knowledge.router, prefix="/api/v1/knowledge", tags=["knowledge"])


@app.on_event("startup")
async def startup():
    logger.info("=" * 60)
    logger.info("Agentic CP Framework — Starting up")
    logger.info(f"  LLM Provider : {settings.LLM_PROVIDER}")
    logger.info(f"  LLM Model    : {settings.LLM_MODEL}")
    logger.info(f"  g++ Path     : {settings.GPP_PATH}")
    logger.info(f"  Max Iterations: {settings.MAX_ITERATIONS}")
    logger.info(f"  ChromaDB Dir : {settings.CHROMA_PERSIST_DIR}")
    logger.info("=" * 60)

    # Ensure temp dir exists
    settings.SANDBOX_TEMP_DIR.mkdir(parents=True, exist_ok=True)


@app.get("/")
async def root():
    return {
        "name": "Agentic Competitive Programming Framework",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/v1/health",
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "backend.main:app",
        host=settings.APP_HOST,
        port=settings.APP_PORT,
        reload=True,
    )
