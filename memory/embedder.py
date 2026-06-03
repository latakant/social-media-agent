"""
Embedder — converts text into a dense vector (embedding).

WHY embeddings?
  Keyword search: "MCP tools" finds posts containing "MCP" or "tools"
  Semantic search: "MCP tools" finds posts about MCP concepts even if those
                   exact words don't appear — because the meaning is similar.

HOW it works:
  Text → embedding model → 384-dimensional vector (a list of 384 floats)
  Two semantically similar texts → two vectors that are close in 384D space
  "Close" = high cosine similarity score

MODEL: BAAI/bge-small-en-v1.5
  - 384 dimensions
  - ~90MB download (once, then cached at ~/.cache/huggingface/)
  - Fast on CPU, no GPU required
  - Strong quality for retrieval tasks

The model is loaded once and reused (loading takes ~2s, inference is fast).
"""

from fastembed import TextEmbedding

_MODEL_NAME = "BAAI/bge-small-en-v1.5"
_model: TextEmbedding | None = None


def _get_model() -> TextEmbedding:
    global _model
    if _model is None:
        print("  [Embedder] loading model (first run — ~90MB download if not cached)...")
        _model = TextEmbedding(_MODEL_NAME)
        print("  [Embedder] model ready")
    return _model


def embed(text: str) -> list[float]:
    """Convert a single string to a 384-dimensional vector."""
    model = _get_model()
    return list(model.embed([text]))[0].tolist()
