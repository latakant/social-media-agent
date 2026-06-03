"""
Planner agent — takes a topic + platform and produces a structured ContentPlan.
It decides: hook, key points, tone, CTA, hashtags.
No LLM call yet — rule-based stub so tests work without API keys.
"""

import uuid
from schemas.content import ContentPlan, Platform, Tone


class PlannerAgent:
    def plan(self, topic: str, platform: Platform, tone: Tone = Tone.PROFESSIONAL) -> ContentPlan:
        return ContentPlan(
            topic=topic,
            platform=platform,
            tone=tone,
            hook=f"Most people get {topic} completely wrong.",
            key_points=[
                f"Why {topic} matters right now",
                f"The biggest mistake people make with {topic}",
                f"What actually works",
            ],
            cta="Follow for more. Share if this helped.",
            hashtags=self._hashtags(topic, platform),
        )

    def _hashtags(self, topic: str, platform: Platform) -> list[str]:
        base = [f"#{topic.replace(' ', '')}", "#buildinpublic"]
        if platform == Platform.LINKEDIN:
            return base + ["#founder", "#startups"]
        if platform == Platform.TWITTER:
            return base + ["#indiehacker"]
        return base
