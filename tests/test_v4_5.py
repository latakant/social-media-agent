"""
V4.5 Memory tests — no API key required.

Covers all three phases:
  Phase 1 — memory_save_node  (post saved after approval)
  Phase 2 — memory_check_node (past posts injected before writing)
  Phase 3 — ConversationMemory (cross-session history for V2 runner)

All tests use tmp_path to avoid touching real data/ directories.
"""

import json
import uuid
from pathlib import Path

import pytest

from schemas.content import Platform, Post


# ── Helpers ───────────────────────────────────────────────────────────────────

def _make_post(topic: str, content: str, platform: str = "linkedin") -> Post:
    return Post(
        id=str(uuid.uuid4()),
        topic=topic,
        platform=Platform(platform),
        content=content,
        status="approved",
    )


def _base_state(topic: str = "MCP protocol", platform: str = "linkedin") -> dict:
    return {
        "topic": topic, "platform": platform, "max_revisions": 2,
        "context": "", "research": "", "draft": "A post about MCP.\n\nGreat tool.\n\n#MCP #AI",
        "revisions": 1, "reflection": "", "score": 0, "feedback": "", "approved": True,
        "saved_id": "",
    }


# ── Phase 1: LongTermMemory ───────────────────────────────────────────────────

class TestLongTermMemory:

    def test_save_and_get_post(self, tmp_path, monkeypatch):
        import memory.long_term as lt
        monkeypatch.setattr(lt, "DATA_DIR", tmp_path)
        mem = lt.LongTermMemory()

        post = _make_post("MCP protocol", "A post about MCP tools.")
        mem.save_post(post)

        retrieved = mem.get_post(post.id)
        assert retrieved is not None
        assert retrieved.topic == "MCP protocol"
        assert retrieved.content == "A post about MCP tools."

    def test_get_missing_post_returns_none(self, tmp_path, monkeypatch):
        import memory.long_term as lt
        monkeypatch.setattr(lt, "DATA_DIR", tmp_path)
        mem = lt.LongTermMemory()
        assert mem.get_post("nonexistent-id") is None

    def test_all_posts_returns_all(self, tmp_path, monkeypatch):
        import memory.long_term as lt
        monkeypatch.setattr(lt, "DATA_DIR", tmp_path)
        mem = lt.LongTermMemory()

        for topic in ["MCP", "LangGraph", "RAG"]:
            mem.save_post(_make_post(topic, f"Post about {topic}"))

        assert len(mem.all_posts()) == 3

    def test_find_related_matches_by_topic_keyword(self, tmp_path, monkeypatch):
        import memory.long_term as lt
        monkeypatch.setattr(lt, "DATA_DIR", tmp_path)
        mem = lt.LongTermMemory()

        mem.save_post(_make_post("MCP protocol", "How MCP works with Claude."))
        mem.save_post(_make_post("LangGraph basics", "Building graphs with LangGraph."))
        mem.save_post(_make_post("Python tips", "Python productivity tricks."))

        results = mem.find_related("MCP tools")
        assert len(results) >= 1
        assert any("MCP" in p.topic for p in results)

    def test_find_related_returns_empty_for_no_match(self, tmp_path, monkeypatch):
        import memory.long_term as lt
        monkeypatch.setattr(lt, "DATA_DIR", tmp_path)
        mem = lt.LongTermMemory()

        mem.save_post(_make_post("Python tips", "Python productivity tricks."))

        results = mem.find_related("quantum computing")
        assert results == []

    def test_find_related_respects_limit(self, tmp_path, monkeypatch):
        import memory.long_term as lt
        monkeypatch.setattr(lt, "DATA_DIR", tmp_path)
        mem = lt.LongTermMemory()

        for i in range(5):
            mem.save_post(_make_post(f"AI agents {i}", f"Post {i} about AI agents."))

        results = mem.find_related("AI agents", limit=2)
        assert len(results) <= 2

    def test_find_related_ranks_higher_overlap_first(self, tmp_path, monkeypatch):
        import memory.long_term as lt
        monkeypatch.setattr(lt, "DATA_DIR", tmp_path)
        mem = lt.LongTermMemory()

        # High overlap: both "MCP" and "tools" appear
        high = _make_post("MCP tools", "MCP tools make agents powerful.")
        # Low overlap: only "MCP" appears
        low  = _make_post("MCP intro", "Introduction to MCP.")
        mem.save_post(high)
        mem.save_post(low)

        results = mem.find_related("MCP tools")
        assert results[0].topic == "MCP tools"


# ── Phase 1: memory_save_node ─────────────────────────────────────────────────

class TestMemorySaveNode:

    def test_saves_post_and_returns_saved_id(self, tmp_path, monkeypatch):
        import memory.long_term as lt
        monkeypatch.setattr(lt, "DATA_DIR", tmp_path)

        from agents.memory_node import memory_save_node
        state = _base_state("MCP protocol")

        result = memory_save_node(state)

        assert "saved_id" in result
        assert result["saved_id"] != ""

    def test_saved_post_is_on_disk(self, tmp_path, monkeypatch):
        import memory.long_term as lt
        monkeypatch.setattr(lt, "DATA_DIR", tmp_path)

        from agents.memory_node import memory_save_node
        state = _base_state("LangGraph basics")
        result = memory_save_node(state)

        saved_file = tmp_path / f"{result['saved_id']}.json"
        assert saved_file.exists()

    def test_saved_post_has_correct_fields(self, tmp_path, monkeypatch):
        import memory.long_term as lt
        monkeypatch.setattr(lt, "DATA_DIR", tmp_path)

        from agents.memory_node import memory_save_node
        state = _base_state("RAG systems", "twitter")
        result = memory_save_node(state)

        saved_file = tmp_path / f"{result['saved_id']}.json"
        data = json.loads(saved_file.read_text())
        assert data["topic"] == "RAG systems"
        assert data["platform"] == "twitter"
        assert data["status"] == "approved"

    def test_only_returns_saved_id_key(self, tmp_path, monkeypatch):
        import memory.long_term as lt
        monkeypatch.setattr(lt, "DATA_DIR", tmp_path)

        from agents.memory_node import memory_save_node
        result = memory_save_node(_base_state())
        assert list(result.keys()) == ["saved_id"]


# ── Phase 2: memory_check_node ────────────────────────────────────────────────

class TestMemoryCheckNode:

    def test_returns_empty_context_when_no_history(self, tmp_path, monkeypatch):
        import memory.long_term as lt
        monkeypatch.setattr(lt, "DATA_DIR", tmp_path)

        from agents.memory_node import memory_check_node
        result = memory_check_node(_base_state("MCP protocol"))

        assert result == {"context": ""}

    def test_returns_context_when_related_posts_exist(self, tmp_path, monkeypatch):
        import memory.long_term as lt
        monkeypatch.setattr(lt, "DATA_DIR", tmp_path)
        mem = lt.LongTermMemory()
        mem.save_post(_make_post("MCP tools", "A post about MCP tools and resources."))

        from agents.memory_node import memory_check_node
        result = memory_check_node(_base_state("MCP protocol"))

        assert result["context"] != ""
        assert "MCP" in result["context"]

    def test_context_mentions_past_topic(self, tmp_path, monkeypatch):
        import memory.long_term as lt
        monkeypatch.setattr(lt, "DATA_DIR", tmp_path)
        mem = lt.LongTermMemory()
        mem.save_post(_make_post("LangGraph nodes", "How LangGraph nodes work."))

        from agents.memory_node import memory_check_node
        result = memory_check_node(_base_state("LangGraph routing"))

        assert "LangGraph" in result["context"]

    def test_only_returns_context_key(self, tmp_path, monkeypatch):
        import memory.long_term as lt
        monkeypatch.setattr(lt, "DATA_DIR", tmp_path)

        from agents.memory_node import memory_check_node
        result = memory_check_node(_base_state())
        assert list(result.keys()) == ["context"]


# ── Phase 3: ConversationMemory ───────────────────────────────────────────────

class TestConversationMemory:

    def test_save_and_find_recent(self, tmp_path, monkeypatch):
        import memory.conversation as cm
        monkeypatch.setattr(cm, "DATA_DIR", tmp_path)
        mem = cm.ConversationMemory()

        mem.save("MCP basics", "linkedin", "Covered MCP tools and resources.")
        results = mem.find_recent()

        assert len(results) == 1
        assert results[0]["topic"] == "MCP basics"

    def test_find_recent_newest_first(self, tmp_path, monkeypatch):
        import memory.conversation as cm
        monkeypatch.setattr(cm, "DATA_DIR", tmp_path)
        mem = cm.ConversationMemory()

        mem.save("Post A", "linkedin", "Summary A.")
        mem.save("Post B", "twitter", "Summary B.")
        mem.save("Post C", "linkedin", "Summary C.")

        results = mem.find_recent()
        assert results[0]["topic"] == "Post C"

    def test_find_recent_respects_limit(self, tmp_path, monkeypatch):
        import memory.conversation as cm
        monkeypatch.setattr(cm, "DATA_DIR", tmp_path)
        mem = cm.ConversationMemory()

        for i in range(5):
            mem.save(f"Post {i}", "linkedin", f"Summary {i}.")

        assert len(mem.find_recent(limit=3)) == 3

    def test_build_context_empty_when_no_history(self, tmp_path, monkeypatch):
        import memory.conversation as cm
        monkeypatch.setattr(cm, "DATA_DIR", tmp_path)
        mem = cm.ConversationMemory()

        assert mem.build_context() == ""

    def test_build_context_contains_past_topics(self, tmp_path, monkeypatch):
        import memory.conversation as cm
        monkeypatch.setattr(cm, "DATA_DIR", tmp_path)
        mem = cm.ConversationMemory()

        mem.save("LangGraph routing", "linkedin", "Covered conditional edges.")
        context = mem.build_context()

        assert "LangGraph routing" in context
        assert "linkedin" in context.lower()

    def test_build_context_includes_summary(self, tmp_path, monkeypatch):
        import memory.conversation as cm
        monkeypatch.setattr(cm, "DATA_DIR", tmp_path)
        mem = cm.ConversationMemory()

        mem.save("RAG systems", "linkedin", "Covered chunking and retrieval.")
        context = mem.build_context()

        assert "chunking and retrieval" in context
