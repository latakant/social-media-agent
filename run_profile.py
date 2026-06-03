"""
Generate LinkedIn profile content using your agent.

Usage:
  python run_profile.py headline
  python run_profile.py about
  python run_profile.py both
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from tools.profile_tools import register_profile_tools
from mcp.server.fastmcp import FastMCP

# --- Your profile inputs — edit these ---

BACKGROUND = (
    "Senior Software Engineer with 3+ years experience in Java, Spring Boot, "
    "Salesforce (LWC, OmniStudio), DevOps (AWS, Docker, Kubernetes). "
    "Built scalable backend microservices and enterprise CRM integrations. "
    "Mechanical Engineering graduate who moved into software."
)

BUILDING_NOW = (
    "Building AI agent systems from scratch. "
    "Just completed a social media content agent using LangGraph, MCP (Model Context Protocol), "
    "Groq, and Python. The pipeline has 6 nodes: Researcher, Memory Check, Writer, "
    "Reflector (self-critique), Reviewer, and Memory Save. "
    "Learning ReAct, Reflection, RAG, and agent evaluation patterns. "
    "Also building: exena (Indian e-commerce platform), Fighter OS (personal training tracker), "
    "and multiple other SaaS products as a solo founder."
)

OPEN_TO = (
    "AI systems engineering roles, agent infrastructure work, "
    "technical collaborations on LLM-powered products, "
    "and conversations with other builders."
)

# -----------------------------------------------------------------------


def run_headline() -> None:
    # Direct call without MCP overhead for CLI use
    from groq import Groq
    from config.settings import GROQ_API_KEY, DEFAULT_MODEL
    from memory.long_term import LongTermMemory

    client = Groq(api_key=GROQ_API_KEY)
    memory = LongTermMemory()
    posts = memory.find_related("AI agent building", limit=1)
    voice = posts[0].content[:300] if posts else ""

    print("\n" + "=" * 60)
    print("GENERATING HEADLINE OPTIONS")
    print("=" * 60)

    response = client.chat.completions.create(
        model=DEFAULT_MODEL,
        max_tokens=512,
        messages=[
            {
                "role": "system",
                "content": (
                    "You write LinkedIn headlines for engineers. "
                    "Specific. Direct. No buzzwords. Show the transition story."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"Write 3 LinkedIn headline options.\n\n"
                    f"BACKGROUND: {BACKGROUND}\n\n"
                    f"CURRENT FOCUS: {BUILDING_NOW}\n\n"
                    f"WRITING VOICE:\n{voice}\n\n"
                    "Rules:\n"
                    "- Max 120 characters each\n"
                    "- Show the transition: Java/backend -> AI agent engineering\n"
                    "- Name specific tech: LangGraph, MCP, Python\n"
                    "- No: passionate, results-driven, guru, ninja\n"
                    "- Format: Option 1: ...\n\n"
                    "After the 3, add: RECOMMENDED: [which one and why, one sentence]"
                ),
            },
        ],
    )

    print(response.choices[0].message.content)
    print(f"\nCharacter limit: 120")


def run_about() -> None:
    from groq import Groq
    from config.settings import GROQ_API_KEY, DEFAULT_MODEL
    from memory.long_term import LongTermMemory

    client = Groq(api_key=GROQ_API_KEY)
    memory = LongTermMemory()
    posts = memory.find_related("AI agent building", limit=1)
    voice = posts[0].content if posts else ""

    print("\n" + "=" * 60)
    print("GENERATING ABOUT SECTION")
    print("=" * 60)

    response = client.chat.completions.create(
        model=DEFAULT_MODEL,
        max_tokens=1200,
        messages=[
            {
                "role": "system",
                "content": (
                    "You write LinkedIn About sections for engineers in transition. "
                    "Direct, honest, specific. First person. No corporate language."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"Write a LinkedIn About section.\n\n"
                    f"BACKGROUND:\n{BACKGROUND}\n\n"
                    f"BUILDING NOW:\n{BUILDING_NOW}\n\n"
                    f"OPEN TO:\n{OPEN_TO}\n\n"
                    f"THEIR WRITING VOICE — match this tone exactly:\n---\n{voice}\n---\n\n"
                    "Structure:\n"
                    "1. Hook (1 line) — specific statement about the transition\n"
                    "2. Where I came from (2-3 lines) — Java/Salesforce background, what I built\n"
                    "3. The shift (2-3 lines) — why I moved into AI systems\n"
                    "4. What I'm building now (3-4 lines) — specific projects, specific tech\n"
                    "5. What I'm learning (2-3 lines) — LangGraph, ReAct, RAG, MCP\n"
                    "6. Open to (1-2 lines) — clear signal of what conversations you want\n\n"
                    "Rules:\n"
                    "- Max 2600 characters\n"
                    "- No invented stats. No fake achievements.\n"
                    "- Sound like a builder, not a job seeker\n"
                    "- Name real tools and real projects\n"
                    "- Use short paragraphs, not walls of text"
                ),
            },
        ],
    )

    about = response.choices[0].message.content
    char_count = len(about)

    print(about)
    print(f"\n{'-' * 40}")
    print(f"Character count: {char_count} / 2600")
    print(f"Fits LinkedIn:   {'YES' if char_count <= 2600 else 'NO -- needs trimming'}")


def main() -> None:
    mode = sys.argv[1] if len(sys.argv) > 1 else "both"

    if mode in ("headline", "both"):
        run_headline()

    if mode in ("about", "both"):
        run_about()


if __name__ == "__main__":
    main()
