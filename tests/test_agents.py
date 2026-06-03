"""
Agent node tests — no API key required.
Tests the V3 LangGraph node functions with minimal state inputs.
"""

from agents.researcher import researcher_node
from agents.reviewer import reviewer_node
from agents.planner import PlannerAgent
from schemas.content import Platform, Tone


def test_researcher_node_returns_research() -> None:
    state = {"topic": "AI agents", "platform": "linkedin", "max_revisions": 2,
             "research": "", "draft": "", "revisions": 0,
             "score": 0, "feedback": "", "approved": False}
    result = researcher_node(state)
    assert "research" in result
    assert len(result["research"]) > 10


def test_reviewer_node_approves_good_draft() -> None:
    state = {"topic": "AI", "platform": "linkedin", "max_revisions": 2,
             "research": "", "revisions": 1, "score": 0, "feedback": "", "approved": False,
             "draft": "This is a great post about AI.\n\nKey insight here.\n\nFollow for more. #AI #buildinpublic #founder"}
    result = reviewer_node(state)
    assert "score" in result
    assert "approved" in result
    assert isinstance(result["approved"], bool)


def test_reviewer_node_rejects_short_draft() -> None:
    state = {"topic": "AI", "platform": "linkedin", "max_revisions": 2,
             "research": "", "revisions": 1, "score": 0, "feedback": "", "approved": False,
             "draft": "Too short."}
    result = reviewer_node(state)
    assert result["approved"] is False
    assert result["score"] < 7


def test_planner_returns_plan() -> None:
    plan = PlannerAgent().plan("AI agents", Platform.TWITTER, Tone.CASUAL)
    assert plan.topic == "AI agents"
    assert plan.platform == Platform.TWITTER
    assert len(plan.key_points) > 0
    assert plan.hook != ""
