"""
Runner — the agent loop engine.

This is the most important concept in V2.
Every agent framework (OpenAI Agents SDK, LangGraph, AutoGen) implements this same loop.
Once you understand the Runner, you understand all of them.

The loop:
  ┌─────────────────────────────────────────┐
  │                                         │
  │  Send messages to Claude (with tools)   │
  │                │                        │
  │                ▼                        │
  │  stop_reason == "end_turn"?             │
  │    YES → return the text response       │
  │    NO  → stop_reason == "tool_use"      │
  │            │                            │
  │            ▼                            │
  │  For each tool_use block:               │
  │    Execute the tool                     │
  │    Collect the result                   │
  │            │                            │
  │            ▼                            │
  │  Add results to session as user message │
  │  Loop back to top ──────────────────────┘
  │
  └─ Safety: stop after max_turns

WHY max_turns?
  Without a limit, a buggy agent could loop forever.
  10 turns is more than enough for content creation.
"""

import json
from groq import Groq
from config.settings import GROQ_API_KEY
from agents.session import Session
from agents.content_agent_v2 import ContentAgentV2
from memory.conversation import ConversationMemory


class Runner:
    def __init__(self, max_turns: int = 10) -> None:
        self.client = Groq(api_key=GROQ_API_KEY)
        self.max_turns = max_turns
        self.conversation_memory = ConversationMemory()

    def run(
        self,
        agent: ContentAgentV2,
        user_message: str,
        session: Session | None = None,
        topic: str = "",
        platform: str = "",
    ) -> str:
        """
        Run the agent loop until the model returns a text response.

        Args:
            agent:        The configured agent (instructions + tools + model)
            user_message: What the user asked for
            session:      Existing session to continue, or None for a fresh one

        Returns:
            The final text response
        """
        if session is None:
            session = Session()

        # Phase 3: inject past conversation history into system prompt
        conv_context = self.conversation_memory.build_context()
        effective_instructions = agent.instructions
        if conv_context:
            effective_instructions = f"{agent.instructions}\n\n{conv_context}"

        # Step 1: add the user's message to history
        session.add("user", user_message)

        for turn in range(self.max_turns):
            # Step 2: call the model with system prompt + full history + tools
            response = self.client.chat.completions.create(
                model=agent.model,
                max_tokens=2048,
                messages=[{"role": "system", "content": effective_instructions}] + session.history(),
                tools=agent.tools,
            )

            choice  = response.choices[0]
            message = choice.message

            # Step 3: store assistant message (with or without tool_calls)
            assistant_msg: dict = {"role": "assistant", "content": message.content or ""}
            if message.tool_calls:
                assistant_msg["tool_calls"] = [
                    {
                        "id": tc.id,
                        "type": "function",
                        "function": {"name": tc.function.name, "arguments": tc.function.arguments},
                    }
                    for tc in message.tool_calls
                ]
            session.add_message(assistant_msg)

            # Step 4: check why the model stopped

            if choice.finish_reason == "stop":
                return message.content or ""

            if choice.finish_reason == "tool_calls":
                # Execute each tool and return results individually
                for tc in message.tool_calls:
                    tool_name  = tc.function.name
                    tool_input = json.loads(tc.function.arguments)

                    print(f"  [turn {turn + 1}] tool call: {tool_name}({tool_input})")
                    result = agent.execute_tool(tool_name, tool_input)
                    print(f"  [turn {turn + 1}] tool result: {result[:80]}...")

                    # Each tool result is its own message in OpenAI/Groq format
                    session.add_message({
                        "role": "tool",
                        "tool_call_id": tc.id,
                        "content": result,
                    })

        return f"Stopped after {self.max_turns} turns without a final response."

    def save_conversation(self, topic: str, platform: str, summary: str) -> None:
        """Call after run() to persist the session to conversation memory."""
        self.conversation_memory.save(topic, platform, summary)
