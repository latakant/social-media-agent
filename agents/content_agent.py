"""
V1 Content Agent.

Does three jobs in one: research + write + review.
Why? Because V1 proves the wiring works before we split into multiple agents.

Later (V3 LangGraph) we split this into Researcher → Writer → Reviewer nodes.
For now: one agent, one Gemini API call, one draft.

How it works:
  - Receives: topic, platform, writing guidelines (from MCP prompt)
  - Calls: Gemini API with topic + guidelines as the system context
  - Returns: ContentState with draft filled in
"""

from groq import Groq
from config.settings import GROQ_API_KEY, DEFAULT_MODEL
from schemas.content import ContentState, Platform


class ContentAgent:
    def __init__(self) -> None:
        self.client = Groq(api_key=GROQ_API_KEY)

    def run(
        self,
        topic: str,
        platform: Platform,
        guidelines: str = "",
    ) -> ContentState:
        state = ContentState(topic=topic, platform=platform)

        system = guidelines if guidelines else self._default_system(platform)

        response = self.client.chat.completions.create(
            model=DEFAULT_MODEL,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": f"Write a {platform.value} post about: {topic}"},
            ],
        )

        state.draft = response.choices[0].message.content
        return state

    def _default_system(self, platform: Platform) -> str:
        limits = {
            Platform.TWITTER: "under 280 characters",
            Platform.LINKEDIN: "200–400 words, short paragraphs",
            Platform.INSTAGRAM: "caption under 150 words with 5 hashtags",
            Platform.THREADS: "under 500 characters",
        }
        return (
            f"You are a social media writer for {platform.value}. "
            f"Write only the post — no explanations, no titles. "
            f"Format: {limits.get(platform, 'appropriate length')}. "
            f"End with a call to action."
        )
