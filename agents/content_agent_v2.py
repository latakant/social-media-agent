"""
ContentAgent V2 — Agent with Tools.

V1 vs V2 mindset shift:
  V1: You write the steps  →  research → write → save  (you control the flow)
  V2: Claude writes the steps → Claude decides when to research, write, save

The agent is now a CONFIGURATION object, not the execution engine.
Execution is handled by the Runner.

Three things define an agent:
  1. instructions → what it is and how it should behave (the system prompt)
  2. tools        → what it can DO (Claude picks which ones to call)
  3. model        → which Claude version to use
"""

from config.settings import DEFAULT_MODEL
from tools.agent_tools import TOOL_DEFINITIONS, execute_tool


class ContentAgentV2:
    def __init__(self) -> None:
        self.model = DEFAULT_MODEL

        # Instructions = the agent's identity and operating rules
        # Write these carefully — Claude follows them precisely
        self.instructions = """You are a social media content writer.

Your job when asked to write a post:
  1. Call research_topic first to gather insights about the topic
  2. Use those insights to write a high-quality post
  3. Call save_draft to store the final post
  4. Briefly confirm what you saved (one sentence)

Writing rules:
  - LinkedIn: 150–250 words, short paragraphs, hook on line 1, end with CTA + 3 hashtags
  - Twitter: under 280 characters, punchy, one idea only
  - Instagram: under 150 words in caption, 5–10 hashtags at end
  - Threads: under 500 characters

Always research before writing. Always save after writing. Never skip either step."""

        # Tools the agent can call
        # Claude reads the name + description to decide WHEN to call each one
        self.tools = TOOL_DEFINITIONS

    def execute_tool(self, tool_name: str, tool_input: dict) -> str:
        """Called by the Runner when Claude requests a tool execution."""
        return execute_tool(tool_name, tool_input)
