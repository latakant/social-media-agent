"""
Conversation Memory — cross-session persistence for the V2 agent loop.

Phase 3 of V4.5.

Problem it solves:
  V2 Runner is stateless between calls.
  Every new invocation starts from zero.
  The agent cannot reference "last week's post" or "continue the series".

How it works:
  After each V2 run, save a summary:
    { topic, platform, summary, created_at }

  Before the next V2 run, load recent summaries and inject them into
  the agent's system prompt as context.

The agent then knows what has been done and can build on it.

V4 upgrade path:
  Replace keyword search in find_recent() with vector similarity
  so "continue the AI series" finds posts about AI agents, MCP, LangGraph
  even if those exact words aren't in the new topic string.
"""

import json
from datetime import datetime, timezone
from pathlib import Path


DATA_DIR = Path(__file__).parent.parent / "data" / "conversations"


class ConversationMemory:
    def __init__(self) -> None:
        DATA_DIR.mkdir(parents=True, exist_ok=True)

    def save(self, topic: str, platform: str, summary: str) -> None:
        """Save a short summary of a completed agent session."""
        record = {
            "topic":      topic,
            "platform":   platform,
            "summary":    summary,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        path = DATA_DIR / f"{ts}_{topic[:20].replace(' ', '_')}.json"
        path.write_text(json.dumps(record, indent=2))

    def find_recent(self, limit: int = 5) -> list[dict]:
        """Return the most recent sessions, newest first."""
        files = sorted(DATA_DIR.glob("*.json"), reverse=True)
        results = []
        for f in files[:limit]:
            try:
                results.append(json.loads(f.read_text()))
            except Exception:
                continue
        return results

    def build_context(self, limit: int = 3) -> str:
        """
        Build a context string for injection into the agent's system prompt.
        Returns empty string if no history exists yet.
        """
        recent = self.find_recent(limit)
        if not recent:
            return ""

        lines = ["Recent posts you've already written (build on these, don't repeat):"]
        for i, record in enumerate(recent, 1):
            lines.append(
                f"\n{i}. [{record['platform']}] {record['topic']}\n"
                f"   {record['summary']}"
            )
        return "\n".join(lines)
