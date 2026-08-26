"""
routers/knowledge.py — Knowledge base management endpoints.
"""
from fastapi import APIRouter
from pydantic import BaseModel
from backend.services.retrieval_service import retrieve_strategies, get_collection_count, upsert_strategy

router = APIRouter()


class QueryRequest(BaseModel):
    query: str
    top_k: int = 5


class UpsertRequest(BaseModel):
    doc_id: str
    text: str
    metadata: dict


@router.post("/retrieve")
async def retrieve(req: QueryRequest):
    """Retrieve top-k strategies from the knowledge base."""
    strategies = retrieve_strategies(req.query, req.top_k)
    return {
        "query": req.query,
        "count": len(strategies),
        "strategies": [s.model_dump() for s in strategies],
    }


@router.post("/upsert")
async def upsert(req: UpsertRequest):
    """Add or update a document in the knowledge base."""
    upsert_strategy(req.doc_id, req.text, req.metadata)
    return {"status": "ok", "doc_id": req.doc_id, "total": get_collection_count()}


@router.get("/count")
async def count():
    """Return the number of documents in the knowledge base."""
    return {"count": get_collection_count()}
