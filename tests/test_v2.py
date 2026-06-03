"""
V2 tests — no API key required.

We test every component individually:
  - Session: stores and retrieves messages correctly
  - Agent tools: research returns valid JSON, save writes to disk
  - Tool router: execute_tool calls the right function
  - ContentAgentV2: correct model, instructions, tools defined

We do NOT test the Runner's full loop here (needs real API key).
The Runner is tested indirectly when you run create_draft_v2 live.
"""

import json
import uuid
from pathlib import Path

import pytest

from agents.session import Session
from tools.agent_tools import TOOL_DEFINITIONS, execute_tool, _research_topic, _save_draft


# ── Session tests ──────────────────────────────────────────────────────────────

def test_session_starts_empty() -> None:
    s = Session()
    assert s.turn_count() == 0
    assert s.history() == []


def test_session_add_user_message() -> None:
    s = Session()
    s.add("user", "Write a post about MCP")
    assert s.turn_count() == 1
    assert s.history()[0] == {"role": "user", "content": "Write a post about MCP"}


def test_session_add_multiple_turns() -> None:
    s = Session()
    s.add("user", "Write a post")
    s.add("assistant", "Here is your post")
    s.add("user", "Save it")
    assert s.turn_count() == 3


def test_session_history_is_a_copy() -> None:
    s = Session()
    s.add("user", "Hello")
    history = s.history()
    history.append({"role": "user", "content": "injected"})  # mutate the copy
    assert s.turn_count() == 1  # original session not affected


def test_session_clear() -> None:
    s = Session()
    s.add("user", "Hello")
    s.add("assistant", "Hi")
    s.clear()
    assert s.turn_count() == 0


def test_session_last_text_from_string() -> None:
    s = Session()
    s.add("user", "Hello")
    s.add("assistant", "Here is your post")
    assert s.last_text() == "Here is your post"


# ── Tool definition tests ──────────────────────────────────────────────────────

def test_tool_definitions_have_required_fields() -> None:
    for tool in TOOL_DEFINITIONS:
        assert tool["type"] == "function"
        fn = tool["function"]
        assert "name" in fn
        assert "description" in fn
        assert "parameters" in fn
        assert len(fn["description"]) > 20  # description must be meaningful


def test_tool_definitions_include_expected_tools() -> None:
    names = [t["function"]["name"] for t in TOOL_DEFINITIONS]
    assert "research_topic" in names
    assert "save_draft" in names


# ── research_topic tests ───────────────────────────────────────────────────────

def test_research_returns_valid_json() -> None:
    result = _research_topic("MCP protocol")
    data = json.loads(result)  # must be valid JSON
    assert "topic" in data
    assert "key_facts" in data
    assert "content_angles" in data
    assert "hook_ideas" in data


def test_research_includes_topic_in_response() -> None:
    result = _research_topic("AI agents")
    data = json.loads(result)
    assert data["topic"] == "AI agents"


def test_research_key_facts_are_non_empty() -> None:
    result = _research_topic("Python")
    data = json.loads(result)
    assert len(data["key_facts"]) > 0
    assert all(isinstance(f, str) for f in data["key_facts"])


# ── save_draft (agent tool) tests ─────────────────────────────────────────────

def test_agent_save_draft_writes_file(tmp_path: Path, monkeypatch) -> None:
    import tools.agent_tools as at
    monkeypatch.setattr(at, "_DRAFTS_DIR", tmp_path)

    result = _save_draft("My post content", "linkedin", "MCP")
    data = json.loads(result)

    assert data["saved"] is True
    assert "id" in data

    saved_file = tmp_path / f"{data['id']}.json"
    assert saved_file.exists()

    saved = json.loads(saved_file.read_text())
    assert saved["content"] == "My post content"
    assert saved["platform"] == "linkedin"
    assert saved["agent_version"] == "v2"


# ── execute_tool router tests ──────────────────────────────────────────────────

def test_execute_tool_routes_research(monkeypatch) -> None:
    result = execute_tool("research_topic", {"topic": "MCP"})
    data = json.loads(result)
    assert data["topic"] == "MCP"


def test_execute_tool_routes_save(tmp_path: Path, monkeypatch) -> None:
    import tools.agent_tools as at
    monkeypatch.setattr(at, "_DRAFTS_DIR", tmp_path)

    result = execute_tool("save_draft", {"content": "test", "platform": "twitter"})
    data = json.loads(result)
    assert data["saved"] is True


def test_execute_tool_unknown_returns_error() -> None:
    result = execute_tool("nonexistent_tool", {})
    assert "unknown tool" in result.lower()


# ── ContentAgentV2 configuration tests ────────────────────────────────────────

def test_agent_v2_has_tools() -> None:
    from agents.content_agent_v2 import ContentAgentV2
    agent = ContentAgentV2()
    assert len(agent.tools) > 0


def test_agent_v2_instructions_mention_research_and_save() -> None:
    from agents.content_agent_v2 import ContentAgentV2
    agent = ContentAgentV2()
    assert "research" in agent.instructions.lower()
    assert "save" in agent.instructions.lower()


def test_agent_v2_model_is_set() -> None:
    from agents.content_agent_v2 import ContentAgentV2
    agent = ContentAgentV2()
    assert agent.model != ""
