"""Canonical 768-d Qdrant collection & point payload spec for local Ollama embeddings."""

from typing import Any, Dict, List

EMBEDDING_MODEL = "nomic-embed-text"
VECTOR_DIM = 768


def build_collection_spec(name: str = "memory_v1") -> Dict[str, Any]:
    return {
        "collection": name,
        "embedding_model": EMBEDDING_MODEL,
        "vectors": {"size": VECTOR_DIM, "distance": "Cosine"},
    }


def build_point_payload(doc_id: str, title: str, vector: List[float], tags: List[str] | None = None) -> Dict[str, Any]:
    if len(vector) != VECTOR_DIM:
        raise ValueError(f"Expected {VECTOR_DIM}-d vector, got {len(vector)}")
    return {
        "id": doc_id,
        "vector": vector,
        "payload": {"title": title, "tags": tags or []},
    }
