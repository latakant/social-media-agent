"""
V4 RAG tests — no API key, no Docker, no model download required.

The embedding function is monkeypatched with a deterministic fake.
VectorStore uses QdrantClient(":memory:") — fully in-process.

What we test:
  VectorStore    — upsert, search, count, empty-collection guard
  memory_node    — save indexes in vector store, check uses semantic search
  Fallback logic — falls back to keyword search when vector store is empty
"""

import uuid
import pytest
from qdrant_client import QdrantClient

from schemas.content import Platform, Post


# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture(autouse=True)
def mock_embed(monkeypatch):
    """
    Replace the real embed() with a fast deterministic fake.
    Same text always → same vector. Tests the wiring, not the model quality.
    """
    import memory.embedder as emb

    def _fake_embed(text: str) -> list[float]:
        # Deterministic: hash text to a seed, generate 384 floats in [0, 1]
        h = hash(text) % 10000
        return [(h + i) % 100 / 100.0 for i in range(384)]

    monkeypatch.setattr(emb, "embed", _fake_embed)


@pytest.fixture
def mem_client():
    """Fresh in-memory Qdrant client for each test."""
    return QdrantClient(":memory:")


@pytest.fixture
def store(mem_client, monkeypatch):
    """Fresh VectorStore backed by in-memory Qdrant, injected as singleton."""
    import memory.vector_store as vs
    s = vs.VectorStore(client=mem_client)
    monkeypatch.setattr(vs, "_store", s)
    yield s
    monkeypatch.setattr(vs, "_store", None)


def _make_post(topic: str, content: str = "", platform: str = "linkedin") -> Post:
    return Post(
        id=str(uuid.uuid4()),
        topic=topic,
        platform=Platform(platform),
        content=content or f"A post about {topic}.",
        status="approved",
    )


def _base_state(**kwargs) -> dict:
    defaults = {
        "topic": "MCP protocol", "platform": "linkedin", "max_revisions": 2,
        "context": "", "research": "", "reflection": "",
        "draft": "A solid post.\n\nReal insight here.\n\n#MCP #AI #buildinpublic",
        "revisions": 1, "score": 0, "feedback": "", "approved": True, "saved_id": "",
    }
    return {**defaults, **kwargs}


# ── VectorStore unit tests ────────────────────────────────────────────────────

class TestVectorStore:

    def test_starts_empty(self, store):
        assert store.count() == 0

    def test_upsert_increments_count(self, store):
        store.upsert(str(uuid.uuid4()), "MCP protocol", "Post about MCP.")
        assert store.count() == 1

    def test_search_returns_empty_when_no_posts(self, store):
        results = store.search("MCP protocol")
        assert results == []

    def test_search_returns_results_after_upsert(self, store):
        post_id = str(uuid.uuid4())
        store.upsert(post_id, "MCP protocol", "Post about MCP tools.")
        results = store.search("MCP protocol")
        assert len(results) >= 1

    def test_search_result_has_required_fields(self, store):
        post_id = str(uuid.uuid4())
        store.upsert(post_id, "LangGraph", "Post about LangGraph nodes.")
        results = store.search("LangGraph")
        assert len(results) >= 1
        r = results[0]
        assert "post_id" in r
        assert "topic" in r
        assert "score" in r

    def test_search_returns_correct_post_id(self, store):
        post_id = str(uuid.uuid4())
        store.upsert(post_id, "RAG systems", "Post about RAG retrieval.")
        results = store.search("RAG")
        assert any(r["post_id"] == post_id for r in results)

    def test_search_respects_limit(self, store):
        for i in range(5):
            store.upsert(str(uuid.uuid4()), f"AI topic {i}", f"Post {i} about AI.")
        results = store.search("AI topic", limit=2)
        assert len(results) <= 2

    def test_upsert_same_id_updates_not_duplicates(self, store):
        post_id = str(uuid.uuid4())
        store.upsert(post_id, "MCP v1", "First version.")
        store.upsert(post_id, "MCP v2", "Updated version.")
        assert store.count() == 1


# ── memory_save_node: V4 indexing ─────────────────────────────────────────────

class TestMemorySaveNodeV4:

    def test_indexes_post_in_vector_store(self, store, tmp_path, monkeypatch):
        import memory.long_term as lt
        monkeypatch.setattr(lt, "DATA_DIR", tmp_path)

        from agents.memory_node import memory_save_node
        memory_save_node(_base_state(topic="MCP protocol"))

        assert store.count() == 1

    def test_indexed_post_is_searchable(self, store, tmp_path, monkeypatch):
        import memory.long_term as lt
        monkeypatch.setattr(lt, "DATA_DIR", tmp_path)

        from agents.memory_node import memory_save_node
        result = memory_save_node(_base_state(topic="LangGraph routing"))

        results = store.search("LangGraph")
        assert any(r["post_id"] == result["saved_id"] for r in results)

    def test_saves_to_json_and_indexes(self, store, tmp_path, monkeypatch):
        import memory.long_term as lt
        monkeypatch.setattr(lt, "DATA_DIR", tmp_path)

        from agents.memory_node import memory_save_node
        result = memory_save_node(_base_state(topic="RAG systems"))

        # JSON exists
        json_file = tmp_path / f"{result['saved_id']}.json"
        assert json_file.exists()
        # Vector store has it
        assert store.count() == 1


# ── memory_check_node: semantic search path ───────────────────────────────────

class TestMemoryCheckNodeV4:

    def test_uses_semantic_search_when_store_has_posts(self, store, tmp_path, monkeypatch):
        import memory.long_term as lt
        monkeypatch.setattr(lt, "DATA_DIR", tmp_path)

        # Seed the store and JSON store
        post = _make_post("MCP tools", "How MCP tools work with Claude agents.")
        lt.LongTermMemory().save_post(post)
        store.upsert(post.id, post.topic, post.content)

        from agents.memory_node import memory_check_node
        result = memory_check_node(_base_state(topic="MCP protocol"))

        assert result["context"] != ""

    def test_falls_back_to_keyword_when_store_empty(self, store, tmp_path, monkeypatch):
        import memory.long_term as lt
        monkeypatch.setattr(lt, "DATA_DIR", tmp_path)

        # Only in JSON, not in vector store
        lt.LongTermMemory().save_post(_make_post("MCP basics", "Post about MCP basics."))
        assert store.count() == 0

        from agents.memory_node import memory_check_node
        result = memory_check_node(_base_state(topic="MCP protocol"))

        # Keyword fallback should find it
        assert result["context"] != ""
        assert "MCP" in result["context"]

    def test_returns_empty_when_both_stores_empty(self, store, tmp_path, monkeypatch):
        import memory.long_term as lt
        monkeypatch.setattr(lt, "DATA_DIR", tmp_path)

        from agents.memory_node import memory_check_node
        result = memory_check_node(_base_state(topic="quantum computing"))

        assert result == {"context": ""}

    def test_context_contains_author_voice_section(self, store, tmp_path, monkeypatch):
        import memory.long_term as lt
        monkeypatch.setattr(lt, "DATA_DIR", tmp_path)

        post = _make_post("MCP tools", "A well-written post about MCP tools and resources.")
        lt.LongTermMemory().save_post(post)
        store.upsert(post.id, post.topic, post.content)

        from agents.memory_node import memory_check_node
        result = memory_check_node(_base_state(topic="MCP protocol"))

        assert "AUTHOR VOICE" in result["context"]
