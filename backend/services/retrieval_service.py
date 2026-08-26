"""
services/retrieval_service.py — ChromaDB-backed vector retrieval for algorithm strategies.
Uses local sentence-transformers embeddings for offline-capable operation.
"""
import logging
from typing import Optional
import chromadb
from chromadb.config import Settings as ChromaSettings
from sentence_transformers import SentenceTransformer

from backend.config import settings
from backend.models.strategy import RetrievedStrategy

logger = logging.getLogger(__name__)

# Singletons
_chroma_client: Optional[chromadb.PersistentClient] = None
_collection: Optional[chromadb.Collection] = None
_embedder: Optional[SentenceTransformer] = None


def _get_embedder() -> SentenceTransformer:
    global _embedder
    if _embedder is None:
        logger.info(f"Loading embedding model: {settings.EMBEDDING_MODEL}")
        _embedder = SentenceTransformer(settings.EMBEDDING_MODEL)
    return _embedder


def _get_collection() -> chromadb.Collection:
    global _chroma_client, _collection
    if _collection is None:
        _chroma_client = chromadb.PersistentClient(
            path=settings.CHROMA_PERSIST_DIR,
            settings=ChromaSettings(anonymized_telemetry=False),
        )
        _collection = _chroma_client.get_or_create_collection(
            name=settings.CHROMA_COLLECTION,
            metadata={"hnsw:space": "cosine"},
        )
    return _collection


def upsert_strategy(doc_id: str, text: str, metadata: dict) -> None:
    """Insert or update a strategy document in ChromaDB."""
    embedder = _get_embedder()
    embedding = embedder.encode(text).tolist()
    collection = _get_collection()
    collection.upsert(
        ids=[doc_id],
        documents=[text],
        embeddings=[embedding],
        metadatas=[metadata],
    )


def retrieve_strategies(query: str, top_k: int = None) -> list[RetrievedStrategy]:
    """
    Query the vector DB for the most relevant algorithm strategies.
    Returns a list of RetrievedStrategy objects with similarity scores.
    """
    if top_k is None:
        top_k = settings.RETRIEVAL_TOP_K

    embedder = _get_embedder()
    query_embedding = embedder.encode(query).tolist()

    collection = _get_collection()
    n_results = min(top_k, collection.count())
    if n_results == 0:
        logger.warning("Knowledge base is empty. Run scripts/seed_knowledge_base.py first.")
        return []

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results,
        include=["documents", "metadatas", "distances"],
    )

    strategies: list[RetrievedStrategy] = []
    docs = results.get("documents", [[]])[0]
    metas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    for doc, meta, dist in zip(docs, metas, distances):
        # Cosine distance → similarity score (1 - distance)
        score = round(1.0 - dist, 4)
        strategies.append(
            RetrievedStrategy(
                name=meta.get("name", "Unknown"),
                description=meta.get("description", ""),
                when_to_use=meta.get("when_to_use", ""),
                complexity=meta.get("complexity", ""),
                prerequisites=meta.get("prerequisites", "").split(",") if meta.get("prerequisites") else [],
                typical_signals=meta.get("typical_signals", "").split("|") if meta.get("typical_signals") else [],
                common_mistakes=meta.get("common_mistakes", "").split("|") if meta.get("common_mistakes") else [],
                sample_pseudocode=meta.get("sample_pseudocode", ""),
                similarity_score=score,
            )
        )

    return sorted(strategies, key=lambda s: s.similarity_score, reverse=True)


def get_collection_count() -> int:
    """Return number of documents in the collection."""
    try:
        return _get_collection().count()
    except Exception:
        return 0
