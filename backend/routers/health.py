"""
routers/health.py — Health check endpoint.
"""
from fastapi import APIRouter
from backend.services.retrieval_service import get_collection_count
from backend.config import settings

router = APIRouter()


@router.get("/health")
async def health_check():
    kb_count = 0
    try:
        kb_count = get_collection_count()
    except Exception:
        pass

    return {
        "status": "ok",
        "llm_provider": settings.LLM_PROVIDER,
        "llm_model": settings.LLM_MODEL,
        "knowledge_base_entries": kb_count,
        "max_iterations": settings.MAX_ITERATIONS,
        "gpp_path": settings.GPP_PATH,
    }
