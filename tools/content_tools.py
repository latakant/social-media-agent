"""
MCP Tools — what the AI client can DO.

V1 tools:  create_draft, save_draft   (one Claude call, you control flow)
V2 tools:  create_draft_v2            (multi-turn, Claude controls flow)
V3 tools:  create_draft_v3            (LangGraph pipeline: Research→Write→Review loop)

Mental model:  Tool = Action
"""

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

from mcp.server.fastmcp import FastMCP

from agents.content_agent import ContentAgent
from agents.content_agent_v2 import ContentAgentV2
from agents.runner import Runner
from agents.session import Session
from workflows.content_creation import run_content_pipeline
from config.settings import DATA_DRAFTS_DIR
from schemas.content import Platform

_DRAFTS_DIR = Path(DATA_DRAFTS_DIR)


def _write_to_disk(content: str, platform: str, topic: str) -> dict:
    _DRAFTS_DIR.mkdir(parents=True, exist_ok=True)
    draft_id = str(uuid.uuid4())[:8]
    record = {
        "id": draft_id,
        "topic": topic,
        "platform": platform,
        "content": content,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    (_DRAFTS_DIR / f"{draft_id}.json").write_text(json.dumps(record, indent=2))
    return record


def register_content_tools(mcp: FastMCP) -> None:
    # V1 agent — one call, you control the steps
    agent_v1 = ContentAgent()

    # V2 agent + runner — multi-turn, Claude controls the steps
    agent_v2 = ContentAgentV2()
    runner = Runner()

    # ── V1 Tools ──────────────────────────────────────────────────────────────

    @mcp.tool()
    def create_draft(topic: str, platform: str = "linkedin") -> dict:
        """
        [V1] Generate a social media draft with one Claude call and save it.
        platform: twitter | linkedin | instagram | threads
        """
        state = agent_v1.run(topic, Platform(platform))
        return _write_to_disk(state.draft, platform, topic)

    @mcp.tool()
    def save_draft(content: str, platform: str, topic: str = "") -> dict:
        """
        Save any content as a draft without running the agent.
        """
        return _write_to_disk(content, platform, topic)

    # ── V2 Tools ──────────────────────────────────────────────────────────────

    @mcp.tool()
    def create_draft_v2(topic: str, platform: str = "linkedin") -> dict:
        """
        [V2] Generate a social media draft using a multi-turn agent loop.
        The agent researches the topic, writes the post, and saves it autonomously.
        platform: twitter | linkedin | instagram | threads
        """
        session = Session()
        final_response = runner.run(
            agent=agent_v2,
            user_message=f"Write a {platform} post about: {topic}",
            session=session,
        )
        return {
            "response": final_response,
            "turns": session.turn_count(),
        }

    # ── V3 Tools ──────────────────────────────────────────────────────────────

    @mcp.tool()
    def create_draft_v3(
        topic: str,
        platform: str = "linkedin",
        max_revisions: int = 2,
    ) -> dict:
        """
        [V3] Generate a social media draft using a LangGraph pipeline.
        Runs: Researcher → Writer → Reviewer, looping back to Writer if rejected.
        platform: twitter | linkedin | instagram | threads
        max_revisions: how many times Writer can revise before force-approving (default 2)
        """
        final_state = run_content_pipeline(topic, platform, max_revisions)

        # Save the approved draft to disk
        saved = _write_to_disk(final_state["draft"], platform, topic)

        return {
            "draft":      final_state["draft"],
            "score":      final_state["score"],
            "approved":   final_state["approved"],
            "revisions":  final_state["revisions"],
            "saved_id":   saved["id"],
        }
