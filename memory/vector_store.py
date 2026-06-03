"""
VectorStore — wraps Qdrant for semantic post retrieval.

WHY Qdrant?
  Qdrant is a vector database: stores vectors + payloads, searches by similarity.
  This replaces the keyword loop in LongTermMemory.find_related().
  Same interface — different engine.

HOW it works:
  upsert(post_id, topic, content)
    → embed topic + content preview → store vector + metadata in Qdrant

  search(query, limit=3)
    → embed query → find top-k closest vectors → return their post_ids

TWO MODES:
  ":memory:" (default) — in-process, no Docker, no persistence across restarts.
                         Perfect for learning and development.
  "http://localhost:6333" — Docker-backed, persists across restarts.
                            Switch via QDRANT_URL env var.

V5 upgrade path: swap ":memory:" for a hosted Qdrant Cloud URL — zero code changes.
"""

from qdrant_client import QdrantClient, models
from memory.embedder import embed
from config.settings import QDRANT_URL

COLLECTION = "posts"
VECTOR_DIM = 384        # BAAI/bge-small-en-v1.5 output dimension
MIN_SCORE  = 0.3        # ignore results below this cosine similarity


class VectorStore:
    def __init__(self, client: QdrantClient | None = None) -> None:
        if client is not None:
            self.client = client
        elif QDRANT_URL == ":memory:":
            self.client = QdrantClient(":memory:")
        else:
            self.client = QdrantClient(url=QDRANT_URL)
        self._ensure_collection()

    def _ensure_collection(self) -> None:
        existing = {c.name for c in self.client.get_collections().collections}
        if COLLECTION not in existing:
            self.client.create_collection(
                collection_name=COLLECTION,
                vectors_config=models.VectorParams(
                    size=VECTOR_DIM,
                    distance=models.Distance.COSINE,
                ),
            )

    def upsert(self, post_id: str, topic: str, content: str) -> None:
        """Index a post so it can be found by semantic search."""
        # Embed topic + first 500 chars of content
        text = f"{topic}. {content[:500]}"
        vector = embed(text)
        self.client.upsert(
            collection_name=COLLECTION,
            points=[models.PointStruct(
                id=post_id,
                vector=vector,
                payload={"post_id": post_id, "topic": topic},
            )],
        )

    def search(self, query: str, limit: int = 3) -> list[dict]:
        """
        Find the top-k posts most semantically similar to query.
        Returns [] if the collection is empty or no results pass MIN_SCORE.
        """
        if self.count() == 0:
            return []
        vector = embed(query)
        response = self.client.query_points(
            collection_name=COLLECTION,
            query=vector,
            limit=limit,
            score_threshold=MIN_SCORE,
        )
        return [
            {
                "post_id": r.payload["post_id"],
                "topic":   r.payload["topic"],
                "score":   round(r.score, 3),
            }
            for r in response.points
        ]

    def count(self) -> int:
        return self.client.count(collection_name=COLLECTION).count


# ── Module-level singleton ────────────────────────────────────────────────────
# One store shared across all nodes in a session.
# Tests override this via monkeypatch.

_store: VectorStore | None = None


def get_store(client: QdrantClient | None = None) -> VectorStore:
    global _store
    if _store is None or client is not None:
        _store = VectorStore(client=client)
    return _store
