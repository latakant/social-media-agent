"""
V1 Social Media Agent — MCP Server

What this server exposes:

  TOOLS (actions the client can take)
    create_draft(topic, platform)      → agent generates + saves draft
    save_draft(content, platform)      → save any content manually

  RESOURCES (knowledge the client can read)
    brand://guidelines                 → brand voice, audience, content rules

  PROMPTS (reasoning templates)
    linkedin_writing_guidelines(topic) → structured hook→insight→proof→CTA template

Run:
  python server.py

Add to Claude Code:
  claude mcp add social-media-agent python server.py
"""

from config.settings import GROQ_API_KEY
from mcp.server.fastmcp import FastMCP
from tools.content_tools import register_content_tools
from tools.profile_tools import register_profile_tools
from tools.publishing_tools import register_publishing_tools
from resources.content_library import register_content_library
from prompts.writing import register_writing_prompts
from memory.session import SessionMemory

if not GROQ_API_KEY:
    raise EnvironmentError(
        "GROQ_API_KEY is not set. "
        "Copy .env.example to .env and add your key from console.groq.com."
    )

mcp = FastMCP("social-media-agent")
session = SessionMemory()

register_content_tools(mcp)
register_profile_tools(mcp)
register_publishing_tools(mcp, session)
register_content_library(mcp)
register_writing_prompts(mcp)

if __name__ == "__main__":
    mcp.run()
