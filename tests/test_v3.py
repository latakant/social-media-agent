"""
V3 tests — no API key required.

What we test:
  GraphState     → TypedDict schema is correct
  researcher_node → returns research key
  reviewer_node   → scoring logic + approval threshold
  route_after_review → routing decisions
  Graph compilation  → graph structure is valid (no API call)
  Full graph (mocked writer) → end-to-end loop with fake writer

We do NOT test writer_node directly (needs Claude API).
We mock it to test the graph routing and loop behaviour.
"""

import json
import pytest

from schemas.graph_state import ContentGraphState
from agents.researcher import researcher_node
from agents.reviewer import reviewer_node
from workflows.content_creation import route_after_review, build_graph


# ── GraphState tests ──────────────────────────────────────────────────────────

def test_graph_state_is_typed_dict() -> None:
    state: ContentGraphState = {
        "topic": "MCP", "platform": "linkedin", "max_revisions": 2,
        "context": "", "research": "", "draft": "", "revisions": 0,
        "score": 0, "feedback": "", "approved": False, "saved_id": "",
    }
    assert state["topic"] == "MCP"
    assert state["approved"] is False


# ── researcher_node tests ──────────────────────────────────────────────────────

def test_researcher_node_returns_research_key() -> None:
    state: ContentGraphState = {
        "topic": "MCP protocol", "platform": "linkedin", "max_revisions": 2,
        "context": "", "research": "", "draft": "", "revisions": 0,
        "score": 0, "feedback": "", "approved": False, "saved_id": "",
    }
    result = researcher_node(state)
    assert "research" in result
    assert len(result["research"]) > 0


def test_researcher_node_returns_valid_json() -> None:
    state: ContentGraphState = {
        "topic": "AI agents", "platform": "twitter", "max_revisions": 2,
        "context": "", "research": "", "draft": "", "revisions": 0,
        "score": 0, "feedback": "", "approved": False, "saved_id": "",
    }
    result = researcher_node(state)
    data = json.loads(result["research"])
    assert "key_facts" in data
    assert "hook_ideas" in data


def test_researcher_node_only_returns_research() -> None:
    state: ContentGraphState = {
        "topic": "Python", "platform": "linkedin", "max_revisions": 2,
        "context": "", "research": "", "draft": "", "revisions": 0,
        "score": 0, "feedback": "", "approved": False, "saved_id": "",
    }
    result = researcher_node(state)
    # Researcher should ONLY return research — not modify other fields
    assert list(result.keys()) == ["research"]


# ── reviewer_node tests ────────────────────────────────────────────────────────

def _make_state(draft: str, platform: str = "linkedin") -> ContentGraphState:
    return {
        "topic": "MCP", "platform": platform, "max_revisions": 2,
        "context": "", "research": "", "draft": draft, "revisions": 1,
        "score": 0, "feedback": "", "approved": False, "saved_id": "",
    }


def test_reviewer_approves_good_linkedin_post() -> None:
    good_draft = (
        "Most developers don't know what MCP actually is.\n\n"
        "After 30 days of building with it, here's what I found:\n\n"
        "MCP is a protocol that lets you give Claude real tools.\n"
        "Not just text — actual actions like saving files, calling APIs.\n\n"
        "The difference is massive. Night and day productivity.\n\n"
        "If you're building AI products, you need to understand this now.\n\n"
        "What's your current approach to giving LLMs tools?\n\n"
        "#MCP #AIAgents #BuildInPublic"
    )
    result = reviewer_node(_make_state(good_draft))
    assert result["score"] >= 7
    assert result["approved"] is True


def test_reviewer_rejects_short_draft() -> None:
    short_draft = "MCP is cool. Try it. #MCP"
    result = reviewer_node(_make_state(short_draft))
    assert result["score"] < 7
    assert result["approved"] is False
    assert "short" in result["feedback"].lower()


def test_reviewer_rejects_draft_without_hashtags() -> None:
    draft = (
        "MCP changes how you build AI tools.\n\n"
        "It gives Claude real actions, not just text.\n\n"
        "Highly recommend learning this if you build AI products.\n\n"
        "What are you using today for tool integration?"
    )
    result = reviewer_node(_make_state(draft))
    assert "hashtag" in result["feedback"].lower()


def test_reviewer_rejects_wall_of_text() -> None:
    wall = "MCP is the Model Context Protocol and it gives AI models real tools to use in the real world and if you are building AI apps you absolutely need to understand it because it changes everything about how you connect AI to your systems. #MCP #AI #Tech"
    result = reviewer_node(_make_state(wall))
    assert "line break" in result["feedback"].lower() or "wall" in result["feedback"].lower()


def test_reviewer_only_returns_review_fields() -> None:
    result = reviewer_node(_make_state("short draft"))
    assert set(result.keys()) == {"score", "feedback", "approved"}


# ── route_after_review tests ───────────────────────────────────────────────────

def _review_state(approved: bool, revisions: int, max_revisions: int = 2) -> ContentGraphState:
    return {
        "topic": "T", "platform": "linkedin", "max_revisions": max_revisions,
        "context": "", "research": "", "draft": "d", "revisions": revisions,
        "score": 8 if approved else 4, "feedback": "", "approved": approved, "saved_id": "",
    }


def test_router_returns_approved_when_approved() -> None:
    state = _review_state(approved=True, revisions=1)
    assert route_after_review(state) == "approved"


def test_router_returns_revise_when_rejected_under_limit() -> None:
    state = _review_state(approved=False, revisions=1, max_revisions=2)
    assert route_after_review(state) == "revise"


def test_router_force_approves_at_max_revisions() -> None:
    state = _review_state(approved=False, revisions=2, max_revisions=2)
    assert route_after_review(state) == "approved"


def test_router_force_approves_over_max_revisions() -> None:
    state = _review_state(approved=False, revisions=5, max_revisions=2)
    assert route_after_review(state) == "approved"


# ── Graph compilation test ────────────────────────────────────────────────────

def test_graph_compiles_without_error() -> None:
    graph = build_graph()
    assert graph is not None


# ── Full graph integration test (mocked writer) ───────────────────────────────

def _base_invoke(extra: dict = {}) -> dict:
    """Base state dict for graph.invoke() -- includes all required fields."""
    base = {
        "topic": "MCP", "platform": "linkedin", "max_revisions": 2,
        "context": "", "research": "", "draft": "", "reflection": "",
        "revisions": 0, "score": 0, "feedback": "", "approved": False, "saved_id": "",
    }
    base.update(extra)
    return base


def _mock_reflector(state: ContentGraphState) -> dict:
    """No-op reflector stub -- passes draft through unchanged, no API call."""
    return {"reflection": "stub: no critique in test mode"}


def test_graph_runs_and_approves_with_mock_writer(monkeypatch) -> None:
    """
    Full graph with mocked writer + mocked reflector.
    Tests routing and approval without any real API calls.
    """
    good_draft = (
        "Most developers are missing this.\n\n"
        "MCP gives AI models real tools -- not just text generation.\n\n"
        "After building with it, productivity doubled.\n\n"
        "Start here if you build AI products.\n\n"
        "#MCP #AIAgents #BuildInPublic"
    )

    def mock_writer(state: ContentGraphState) -> dict:
        return {"draft": good_draft, "revisions": state.get("revisions", 0) + 1}

    import workflows.content_creation as wf
    monkeypatch.setattr(wf, "writer_node",    mock_writer)
    monkeypatch.setattr(wf, "reflector_node", _mock_reflector)
    graph = wf.build_graph()

    result = graph.invoke(_base_invoke())

    assert result["draft"] == good_draft
    assert result["approved"] is True
    assert result["score"] >= 7
    assert result["reflection"] == "stub: no critique in test mode"


def test_graph_loops_and_revises_with_mock_writer(monkeypatch) -> None:
    """
    First write fails review. Second write passes.
    Verifies the revision loop increments correctly.
    """
    bad_draft  = "MCP is interesting."
    good_draft = (
        "Nobody talks about what MCP really unlocks.\n\n"
        "It turns Claude from a chatbot into an agent that can DO things.\n\n"
        "I've been using it for 30 days and here's what changed:\n\n"
        "Productivity up. Boilerplate down. Real automations running.\n\n"
        "If you build AI tools -- this is the missing piece.\n\n"
        "#MCP #AIAgents #BuildInPublic"
    )
    call_count = {"n": 0}

    def mock_writer(state: ContentGraphState) -> dict:
        call_count["n"] += 1
        draft = bad_draft if call_count["n"] == 1 else good_draft
        return {"draft": draft, "revisions": state.get("revisions", 0) + 1}

    import workflows.content_creation as wf
    monkeypatch.setattr(wf, "writer_node",    mock_writer)
    monkeypatch.setattr(wf, "reflector_node", _mock_reflector)
    graph = wf.build_graph()

    result = graph.invoke(_base_invoke())

    assert call_count["n"] == 2
    assert result["revisions"] == 2
    assert result["draft"] == good_draft
