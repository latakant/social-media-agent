"""
V1 tests — no API key required.

What we test:
  - ContentState schema works correctly
  - save_draft writes a JSON file to disk
  - brand guidelines resource returns content
  - Agent default_system builds a prompt string

What we do NOT test here:
  - The actual Claude API call (needs ANTHROPIC_API_KEY + network)
  - We test the agent's prompt-building logic only
"""

import json
import uuid
from pathlib import Path

import pytest
from schemas.content import ContentState, Platform


# ── Schema tests ──────────────────────────────────────────────────────────────

def test_content_state_defaults() -> None:
    state = ContentState(topic="MCP protocol", platform=Platform.LINKEDIN)
    assert state.topic == "MCP protocol"
    assert state.platform == Platform.LINKEDIN
    assert state.draft == ""           # starts empty — agent fills this


def test_content_state_with_draft() -> None:
    state = ContentState(
        topic="AI agents",
        platform=Platform.TWITTER,
        draft="Here is my draft.",
    )
    assert state.draft == "Here is my draft."


def test_platform_enum_values() -> None:
    assert Platform.LINKEDIN.value == "linkedin"
    assert Platform.TWITTER.value == "twitter"


# ── save_draft function test (no MCP, no API) ─────────────────────────────────

def test_save_draft_writes_file(tmp_path: Path, monkeypatch) -> None:
    import tools.content_tools as ct
    monkeypatch.setattr(ct, "_DRAFTS_DIR", tmp_path)

    record = ct._write_to_disk("Test post content", "linkedin", "MCP")

    assert record["content"] == "Test post content"
    assert record["platform"] == "linkedin"
    assert record["topic"] == "MCP"
    assert "id" in record

    saved = json.loads((tmp_path / f"{record['id']}.json").read_text())
    assert saved["content"] == "Test post content"


# ── Agent prompt logic test (no API call) ─────────────────────────────────────

def test_agent_default_system_contains_platform(monkeypatch) -> None:
    monkeypatch.setenv("GROQ_API_KEY", "test-key-stub")
    from agents.content_agent import ContentAgent
    agent = ContentAgent.__new__(ContentAgent)  # skip __init__ (avoids real client)
    system = agent._default_system(Platform.LINKEDIN)
    assert "linkedin" in system.lower()
    assert "200" in system or "400" in system  # word count guidance


# ── Resource content test ─────────────────────────────────────────────────────

def test_brand_guidelines_not_empty() -> None:
    from resources.content_library import BRAND_GUIDELINES
    assert len(BRAND_GUIDELINES.strip()) > 100
    assert "BRAND VOICE" in BRAND_GUIDELINES
    assert "TARGET AUDIENCE" in BRAND_GUIDELINES
