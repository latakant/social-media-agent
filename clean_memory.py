"""
Remove agent-generated junk posts from memory.
Keeps only real seeded content.

Run:  python clean_memory.py
"""

import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))

from pathlib import Path
from memory.long_term import LongTermMemory

DATA_DIR = Path("data/posts")

# Posts the agent generated during test runs — not real content
# Identified by: generic AI marketing language, webinar CTAs, fake stats
JUNK_STARTS = [
    "Building my first AI agent from scratch in just 30 days yielded a 300%",
    "I recently cracked the code on building my first AI agent",
    "I spent 30 days learning AI agents.",
    "I spent 30 days learning MCP protocol",
    "I spent 30 days learning LangGraph",
    "I spent 30 days learning building in public",
    "I'm shocked by how many developers",
    "Most developers are missing this.",
]


def main() -> None:
    before = list(DATA_DIR.glob("*.json"))
    print(f"Posts before cleanup: {len(before)}\n")

    deleted = 0
    kept = 0

    for path in before:
        data = json.loads(path.read_text())
        content = data.get("content", "")
        is_junk = any(content.startswith(marker) for marker in JUNK_STARTS)

        if is_junk:
            print(f"  DELETE [{data['id'][:8]}] {content[:70]}...")
            path.unlink()
            deleted += 1
        else:
            kept += 1

    print(f"\nDeleted: {deleted}")
    print(f"Kept:    {kept}")
    print(f"Real posts remaining: {kept}")


if __name__ == "__main__":
    main()
