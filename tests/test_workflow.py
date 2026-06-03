"""
V3 workflow tests — no API key required.
Tests the LangGraph pipeline using only stub nodes (researcher + reviewer are API-free).
Writer node calls Groq, so we monkeypatch it.
"""

from agents.researcher import researcher_node
from agents.reviewer import reviewer_node
from schemas.graph_state import ContentGraphState


def _base_state(topic: str = "building in public", platform: str = "linkedin") -> ContentGraphState:
    return {
        "topic": topic,
        "platform": platform,
        "max_revisions": 2,
        "research": "",
        "draft": "",
        "revisions": 0,
        "score": 0,
        "feedback": "",
        "approved": False,
    }


def test_researcher_then_reviewer_pipeline() -> None:
    state = _base_state()

    # Researcher fills research
    state.update(researcher_node(state))
    assert state["research"] != ""

    # Inject a mock draft (skip writer API call)
    state["draft"] = (
        "Building in public changed everything for me.\n\n"
        "I used to ship in silence. Then I started sharing weekly updates.\n\n"
        "Three things happened: feedback got faster, accountability went up, "
        "and unexpected opportunities appeared.\n\n"
        "Start small. One post per week. See what happens.\n\n"
        "#buildinpublic #founder #startups"
    )
    state["revisions"] = 1

    # Reviewer scores it
    state.update(reviewer_node(state))
    assert state["score"] >= 0
    assert isinstance(state["approved"], bool)


def test_reviewer_triggers_revision_on_bad_draft() -> None:
    state = _base_state()
    state["draft"] = "Bad draft with no structure."
    state["revisions"] = 0

    result = reviewer_node(state)
    assert result["approved"] is False
    assert result["score"] < 7
    assert result["feedback"] != ""
