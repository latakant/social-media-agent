"""
Session — stores the full conversation history for one agent run.

WHY this exists:
  Claude (all LLMs) are stateless.
  Every API call needs the COMPLETE conversation from the start.
  Without Session, you'd lose context between tool calls.

How it works:
  messages = [
    {"role": "user",      "content": "Write a LinkedIn post about MCP"},
    {"role": "assistant", "content": [tool_use block]},
    {"role": "user",      "content": [tool_result block]},
    {"role": "assistant", "content": [TextBlock("Here is your post...")]},
  ]

  The Runner passes session.history() to every Claude API call.
  That's how Claude "remembers" what happened in previous turns.
"""


class Session:
    def __init__(self) -> None:
        self._messages: list[dict] = []

    def add(self, role: str, content) -> None:
        """Add a simple user or assistant message."""
        self._messages.append({"role": role, "content": content})

    def add_message(self, message: dict) -> None:
        """Add a fully-formed message dict (for tool calls / tool results)."""
        self._messages.append(message)

    def history(self) -> list[dict]:
        """Return a copy of all messages. Passed directly to client.messages.create()."""
        return list(self._messages)

    def clear(self) -> None:
        self._messages.clear()

    def turn_count(self) -> int:
        """How many messages are in history (user + assistant combined)."""
        return len(self._messages)

    def last_text(self) -> str:
        """Extract the final text response from the last assistant message."""
        if not self._messages:
            return ""
        last = self._messages[-1]
        if last["role"] != "assistant":
            return ""
        content = last["content"]
        if isinstance(content, str):
            return content
        for block in content:
            if hasattr(block, "text"):
                return block.text
        return ""
