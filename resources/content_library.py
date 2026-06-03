"""
V1 MCP Resources — what the AI client can READ.

Mental model:  Resource = Knowledge

One resource:
  brand://guidelines  → brand voice, audience, rules the agent must follow

Learning note:
  Resources are read-only context injected before the agent runs.
  The agent reads guidelines → writes content that matches your brand.
  Edit BRAND_GUIDELINES below to make it yours.
"""

from mcp.server.fastmcp import FastMCP

BRAND_GUIDELINES = """
BRAND VOICE
  Tone: direct, practical, no corporate fluff
  Voice: first person, founder perspective
  Style: short sentences, real examples, honest about failures

TARGET AUDIENCE
  Builders, founders, engineers who want to learn by doing
  Age 22–40 | India-first | startup ecosystem

CONTENT RULES
  - Lead with the insight, not the backstory
  - Use numbers when you have them (3 steps, 10 days, 2x faster)
  - One idea per post — no laundry lists
  - End every post with a question or a direct CTA
  - No emojis in body text; one emoji max in CTA is okay
  - Hashtags: 3–5 max, no generic ones like #motivation

WHAT WE NEVER SAY
  "Game-changer" | "Synergy" | "Crushing it" | "Epic"
  "I'm humbled" | "Excited to announce"
"""


def register_content_library(mcp: FastMCP) -> None:

    @mcp.resource("brand://guidelines")
    def brand_guidelines() -> str:
        """Brand voice, audience, and content rules for the content agent."""
        return BRAND_GUIDELINES
