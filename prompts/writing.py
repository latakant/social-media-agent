"""
V1 MCP Prompts — reasoning templates the AI client can use.

Mental model:  Prompt = Reasoning Template

One prompt:
  linkedin_writing_guidelines(topic) → a structured prompt that tells Claude
  exactly HOW to think about writing the LinkedIn post, step by step.

Learning note:
  A Prompt is NOT the post itself.
  A Prompt is the instruction set that guides HOW the post gets written.
  Think of it as a reusable recipe the client can invoke by name.
"""

from mcp.server.fastmcp import FastMCP
from mcp.types import PromptMessage, TextContent


def register_writing_prompts(mcp: FastMCP) -> None:

    @mcp.prompt()
    def linkedin_writing_guidelines(topic: str) -> list[PromptMessage]:
        """
        Structured reasoning template for writing a LinkedIn post.
        Guides the model through hook → insight → proof → CTA.
        """
        return [
            PromptMessage(
                role="user",
                content=TextContent(
                    type="text",
                    text=(
                        f"Write a LinkedIn post about: {topic}\n\n"
                        "Follow this structure:\n\n"
                        "1. HOOK (line 1)\n"
                        "   One sentence that stops the scroll.\n"
                        "   Use a surprising fact, a counter-intuitive claim, or a question.\n\n"
                        "2. INSIGHT (lines 2–5)\n"
                        "   The core idea in 3–4 short paragraphs.\n"
                        "   Each paragraph = one idea. No walls of text.\n\n"
                        "3. PROOF (lines 6–8)\n"
                        "   One concrete example, number, or personal experience.\n\n"
                        "4. CTA (last line)\n"
                        "   One direct question or action.\n"
                        "   Example: 'What's your approach?' or 'Save this for your next project.'\n\n"
                        "Rules:\n"
                        "- Total length: 150–250 words\n"
                        "- No bullet points in the body — use short paragraphs\n"
                        "- Add 3 hashtags at the very end\n"
                        "- Write in first person, founder voice\n"
                        "- Output the post only. No title, no explanation."
                    ),
                ),
            )
        ]
