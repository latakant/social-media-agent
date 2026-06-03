"""
Reflector Node -- Phase 6: Reasoning Patterns.

PATTERN: Reflection (a specialisation of ReAct)

  OBSERVE  ->  read state["draft"]  (what was produced)
  REASON   ->  identify weaknesses  (what is wrong and why)
  ACT      ->  rewrite to fix them  (produce improved draft)
  OBSERVE  ->  Reviewer scores the improved draft

This is the same Observe-Reason-Act loop as V2's Runner.
The difference: here the agent critiques ITSELF, not external data.

WHY Reflection matters:
  Without it:  Writer produces draft -> Reviewer checks format rules
  With it:     Writer produces draft -> Agent self-critiques reasoning
               -> improved draft -> Reviewer checks format rules

The Reviewer catches "no hashtags" and "too short".
The Reflector catches "generic hook", "no personal angle", "weak CTA".
These are different classes of quality. Both are needed.

TWO-STEP DESIGN (not one call):
  Step 1  ->  CRITIQUE:  "What are the 3 weakest parts of this draft?"
  Step 2  ->  REWRITE:   "Rewrite fixing those exact weaknesses."

Why two steps instead of one?
  One call: "rewrite this better" -> model ignores what was bad, rewrites from scratch
  Two steps: explicit critique forces the model to reason before acting
  The critique also lands in state["reflection"] -> visible, loggable, debuggable

Input  (from state): draft, topic, platform, context
Output (to state):   draft (improved), reflection (the critique)
"""

from groq import Groq
from config.settings import GROQ_API_KEY, DEFAULT_MODEL
from schemas.graph_state import ContentGraphState


def reflector_node(state: ContentGraphState) -> dict:
    """
    LangGraph node: self-critique + rewrite.
    Returns improved draft and the visible critique that produced it.
    """
    client = Groq(api_key=GROQ_API_KEY)
    draft    = state["draft"]
    topic    = state["topic"]
    platform = state["platform"]

    print(f"  [Reflector] critiquing draft for '{topic}'")

    # ── Step 1: OBSERVE + REASON (critique) ──────────────────────────────────
    critique_response = client.chat.completions.create(
        model=DEFAULT_MODEL,
        max_tokens=512,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a ruthless but constructive editor for social media content. "
                    "Be specific. Not 'the hook is weak' but 'the hook makes no claim -- "
                    "it just states a topic. Nobody stops scrolling for that.'"
                ),
            },
            {
                "role": "user",
                "content": (
                    f"Critique this {platform} post about '{topic}'.\n\n"
                    f"POST:\n{draft}\n\n"
                    "List exactly 3 weaknesses. Each in one sentence. "
                    "Be specific about WHY it is weak, not just that it is weak. "
                    "Number them 1, 2, 3. Nothing else."
                ),
            },
        ],
    )
    critique = critique_response.choices[0].message.content.strip()
    print(f"  [Reflector] critique: {critique[:120]}...")

    # ── Step 2: ACT (rewrite fixing the identified weaknesses) ───────────────
    rewrite_response = client.chat.completions.create(
        model=DEFAULT_MODEL,
        max_tokens=1024,
        messages=[
            {
                "role": "system",
                "content": (
                    f"You are a social media writer for {platform}. "
                    "Output only the rewritten post. No explanations."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"Rewrite this {platform} post about '{topic}' "
                    f"fixing ALL of the following weaknesses:\n\n"
                    f"WEAKNESSES:\n{critique}\n\n"
                    f"ORIGINAL POST:\n{draft}\n\n"
                    "Rules: keep the same topic and structure. "
                    "Fix every weakness listed. Output only the post."
                ),
            },
        ],
    )
    improved_draft = rewrite_response.choices[0].message.content.strip()

    return {
        "draft":      improved_draft,  # replaces the writer's draft
        "reflection": critique,        # the visible reasoning -- saved in state
    }
