"""
MCP resource — static audience persona notes.
Claude reads this before writing to stay on-brand and audience-aware.
Edit the NOTES dict to reflect your real audience.
"""

from mcp.server.fastmcp import FastMCP

NOTES: dict[str, str] = {
    "twitter": (
        "Audience: indie hackers, founders, devs. "
        "Wants: raw insights, honest progress, no fluff. "
        "Avoid: corporate speak, excessive hashtags. "
        "Best time: 8-10am IST."
    ),
    "linkedin": (
        "Audience: professionals, recruiters, B2B decision-makers. "
        "Wants: lessons learned, career growth, product launches. "
        "Format: short paragraphs, line breaks every 2 lines. "
        "Best time: 7-9am IST weekdays."
    ),
    "instagram": (
        "Audience: lifestyle, fitness, visual learners. "
        "Wants: motivation, behind-the-scenes, aesthetic content. "
        "Format: caption under 150 words + 5-10 hashtags. "
    ),
    "threads": (
        "Audience: early adopters, tech-curious. "
        "Wants: quick opinions, hot takes, short threads. "
        "Keep it under 300 chars per post."
    ),
}


def register_audience_notes(mcp: FastMCP) -> None:

    @mcp.resource("audience://notes")
    def all_notes() -> str:
        return "\n\n".join(f"[{k.upper()}]\n{v}" for k, v in NOTES.items())

    @mcp.resource("audience://notes/{platform}")
    def platform_notes(platform: str) -> str:
        return NOTES.get(platform.lower(), f"No notes for platform: {platform}")
