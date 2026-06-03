"""
Agent Tools — tools Claude can call INTERNALLY during its reasoning.

The difference from MCP tools:
  MCP tools  → the external client (Claude Code) calls them
  Agent tools → Claude calls them internally while generating a response

How Claude uses tools:
  1. We send Claude a list of tool definitions
  2. Claude reads the name + description and decides WHEN to call which tool
  3. Claude returns a tool_use block: { name, id, input }
  4. We execute the tool and return the result
  5. Claude reads the result and continues

This file has two parts:
  TOOL_DEFINITIONS → what Claude sees (the schema / contract)
  execute_tool()   → what actually runs (the implementation)
"""

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

from config.settings import DATA_DRAFTS_DIR

_DRAFTS_DIR = Path(DATA_DRAFTS_DIR)

# ── Tool Definitions (what Claude reads) ──────────────────────────────────────
#
# Each definition has:
#   name         → how Claude calls it (must match the execute_tool router)
#   description  → why Claude should call it (BE SPECIFIC — Claude reads this)
#   input_schema → what parameters it accepts (JSON Schema format)

TOOL_DEFINITIONS: list[dict] = [
    {
        "type": "function",
        "function": {
            "name": "research_topic",
            "description": (
                "Get key facts, content angles, and hook ideas about a topic. "
                "Call this BEFORE writing to produce better, more specific content."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "topic": {
                        "type": "string",
                        "description": "The topic to research (e.g. 'MCP protocol', 'AI agents')",
                    }
                },
                "required": ["topic"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "save_draft",
            "description": (
                "Save the finished post to disk. "
                "Call this AFTER writing the final post, not before."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "content": {
                        "type": "string",
                        "description": "The complete post text, ready to publish",
                    },
                    "platform": {
                        "type": "string",
                        "description": "twitter | linkedin | instagram | threads",
                    },
                    "topic": {
                        "type": "string",
                        "description": "The original topic this post is about",
                    },
                },
                "required": ["content", "platform"],
            },
        },
    },
]


# ── Tool Router ───────────────────────────────────────────────────────────────

def execute_tool(tool_name: str, tool_input: dict) -> str:
    """
    Route a tool call from Claude to the correct implementation.
    Returns a string — Claude reads this as the tool result.
    """
    if tool_name == "research_topic":
        return _research_topic(tool_input["topic"])

    if tool_name == "save_draft":
        return _save_draft(
            content=tool_input["content"],
            platform=tool_input["platform"],
            topic=tool_input.get("topic", ""),
        )

    return f"Error: unknown tool '{tool_name}'"


# ── Tool Implementations ──────────────────────────────────────────────────────

def _research_topic(topic: str) -> str:
    """
    Stub research — returns structured insights about the topic.
    V4 (RAG phase): replace this with real vector search over your content library.
    """
    result = {
        "topic": topic,
        "key_facts": [
            f"{topic} is one of the fastest-growing areas in the developer ecosystem",
            "Most practitioners report 2-3x productivity gains after adoption",
            "The steepest barrier is knowing where to start, not technical complexity",
            "Early adopters have a significant compounding advantage right now",
        ],
        "content_angles": [
            "Beginner's guide — break down the basics nobody explains well",
            "Common mistakes — what most people get wrong and why",
            "Before/after comparison — life before vs after adopting it",
            "Personal story — your own learning journey",
        ],
        "hook_ideas": [
            f"Most developers are using {topic} wrong.",
            f"I spent 30 days learning {topic}. Here's what nobody tells you.",
            f"Nobody talks about the real cost of ignoring {topic}.",
        ],
    }
    return json.dumps(result, indent=2)


def _save_draft(content: str, platform: str, topic: str = "") -> str:
    _DRAFTS_DIR.mkdir(parents=True, exist_ok=True)
    draft_id = str(uuid.uuid4())[:8]
    record = {
        "id": draft_id,
        "topic": topic,
        "platform": platform,
        "content": content,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "agent_version": "v2",
    }
    path = _DRAFTS_DIR / f"{draft_id}.json"
    path.write_text(json.dumps(record, indent=2))
    return json.dumps({"saved": True, "id": draft_id, "file": str(path)})
