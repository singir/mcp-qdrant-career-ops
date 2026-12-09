"""Canonical 768-d Qdrant collection spec for local Ollama embeddings."""

from typing import Dict

EMBEDDING_MODEL = "nomic-embed-text"
VECTOR_DIM = 768


def build_collection_spec(name: str = "memory_v1") -> Dict[str, object]:
    return {
        "collection": name,
        "embedding_model": EMBEDDING_MODEL,
        "vectors": {"size": VECTOR_DIM, "distance": "Cosine"},
    }
