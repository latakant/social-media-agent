"""
Profile Tools -- LinkedIn headline and about section generation.

Different from content_tools.py because:
  Social post:  hook + insight + CTA + hashtags, 150-250 words
  Headline:     120 chars max, formula-driven, keyword-rich
  About:        2600 chars max, narrative arc, professional story

Both use the seeded journey posts from memory as voice context.
"""

from groq import Groq
from mcp.server.fastmcp import FastMCP
from config.settings import GROQ_API_KEY, DEFAULT_MODEL
from memory.long_term import LongTermMemory


def _voice_context(topic_hint: str = "AI agent") -> str:
    """Pull the best matching past post as voice reference."""
    memory = LongTermMemory()
    posts = memory.find_related(topic_hint, limit=1)
    if not posts:
        return ""
    return posts[0].content


def register_profile_tools(mcp: FastMCP) -> None:
    client = Groq(api_key=GROQ_API_KEY)

    # ── Tool 1: Headline ──────────────────────────────────────────────────────

    @mcp.tool()
    def generate_headline(
        background: str,
        current_focus: str,
        style: str = "builder",
    ) -> dict:
        """
        Generate 3 LinkedIn headline options.

        background:    your past (e.g. "Java, Spring Boot, Salesforce, 3 years")
        current_focus: what you're building now (e.g. "AI agent systems with LangGraph and MCP")
        style:         builder | founder | engineer (default: builder)
        """
        voice = _voice_context("building AI agent")

        response = client.chat.completions.create(
            model=DEFAULT_MODEL,
            max_tokens=512,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a LinkedIn profile strategist who writes for engineers and founders. "
                        "You write headlines that are specific, honest, and show a clear story. "
                        "You never use: passionate, results-driven, dynamic, synergy, guru, ninja, rockstar. "
                        "You write like a person, not a recruiter."
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        f"Write 3 LinkedIn headline options for this person.\n\n"
                        f"BACKGROUND: {background}\n"
                        f"CURRENT FOCUS: {current_focus}\n"
                        f"STYLE: {style}\n\n"
                        f"THEIR WRITING VOICE (match this directness):\n{voice[:300]}\n\n"
                        "Rules:\n"
                        "- Max 120 characters each\n"
                        "- Show the transition from background to current focus\n"
                        "- Be specific about what they build, not just who they are\n"
                        "- No buzzwords\n"
                        "- Format each as: Option 1: ...\n"
                        "After the 3 options, add one line: RECOMMENDED: [which one and why in one sentence]"
                    ),
                },
            ],
        )

        return {
            "headlines": response.choices[0].message.content,
            "char_limit": 120,
            "tip": "Pick one. Edit it. Your voice > the model's voice.",
        }

    # ── Tool 2: About Section ─────────────────────────────────────────────────

    @mcp.tool()
    def generate_about_section(
        background: str,
        building_now: str,
        open_to: str = "AI systems work, collaborations, and interesting problems",
    ) -> dict:
        """
        Generate a LinkedIn About section (max 2600 chars).

        background:   your engineering background in 1-2 sentences
        building_now: what you are actively building right now
        open_to:      what opportunities or conversations you want (optional)
        """
        voice = _voice_context("building AI agent")

        response = client.chat.completions.create(
            model=DEFAULT_MODEL,
            max_tokens=1024,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a LinkedIn profile writer for engineers. "
                        "You write About sections that tell a real story of transition and growth. "
                        "Direct. Specific. No corporate fluff. First person throughout."
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        f"Write a LinkedIn About section for this engineer.\n\n"
                        f"BACKGROUND: {background}\n"
                        f"BUILDING NOW: {building_now}\n"
                        f"OPEN TO: {open_to}\n\n"
                        f"THEIR WRITING VOICE (match this tone exactly):\n---\n{voice}\n---\n\n"
                        "Structure:\n"
                        "1. Hook (1 line) -- something specific about the transition, not 'I am a developer'\n"
                        "2. Background (2-3 lines) -- what you built before and what you learned\n"
                        "3. The shift (2-3 lines) -- why and how you moved into AI systems\n"
                        "4. What you're building now (3-4 lines) -- specific, technical, honest\n"
                        "5. What you're learning (2-3 lines) -- LangGraph, ReAct, RAG, etc.\n"
                        "6. Open to (1-2 lines) -- what conversations or work you want\n\n"
                        "Rules:\n"
                        "- Max 2600 characters total\n"
                        "- No buzzwords\n"
                        "- Be specific: name the tools, name the patterns, name the projects\n"
                        "- Sound like a builder, not a job seeker\n"
                        "- Do not invent statistics or fake achievements"
                    ),
                },
            ],
        )

        about = response.choices[0].message.content
        char_count = len(about)

        return {
            "about_section": about,
            "character_count": char_count,
            "linkedin_limit": 2600,
            "fits": char_count <= 2600,
        }
