"""
MCP prompt templates for content review.
"""

from mcp.server.fastmcp import FastMCP
from mcp.types import PromptMessage, TextContent


def register_review_prompts(mcp: FastMCP) -> None:

    @mcp.prompt()
    def review_post(content: str, platform: str) -> list[PromptMessage]:
        """Prompt to review a social media post and return structured feedback."""
        return [
            PromptMessage(
                role="user",
                content=TextContent(
                    type="text",
                    text=(
                        f"Review this {platform} post and score it 0-10.\n\n"
                        f"POST:\n{content}\n\n"
                        "Return JSON with:\n"
                        '{ "score": 0-10, "strengths": [...], "improvements": [...], "approved": true/false }\n\n'
                        "Approve if score >= 7."
                    ),
                ),
            )
        ]
