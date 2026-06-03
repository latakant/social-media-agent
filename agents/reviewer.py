"""
Reviewer Node — third node in the V3 graph.

Responsibility: evaluate the draft and decide approve or reject.

WHY heuristic-based (not a Claude call)?
  1. Tests run without API key
  2. Clear, deterministic rules you can read and reason about
  3. In V4/V5 you can replace with Claude structured output

Scoring (max 10):
  -3  draft too short for the platform
  -2  no hashtags
  -2  no line breaks (wall of text)
  -1  no call to action

Approved if score >= 7.

Input  (from state): draft, platform
Output (to state):   score, feedback, approved
"""

from schemas.graph_state import ContentGraphState

_MIN_WORDS = {
    "linkedin":  100,
    "instagram": 30,
    "twitter":   5,
    "threads":   5,
}

_CTA_SIGNALS = [
    "follow", "share", "comment", "save", "try",
    "start", "what do you", "let me know", "drop", "?",
]


def reviewer_node(state: ContentGraphState) -> dict:
    """
    LangGraph node function.
    Scores the draft and produces structured feedback.
    """
    draft    = state["draft"]
    platform = state["platform"]

    score  = 10
    issues: list[str] = []

    # ── Check 1: minimum length ───────────────────────────────────────────────
    word_count = len(draft.split())
    min_words  = _MIN_WORDS.get(platform, 50)
    if word_count < min_words:
        score -= 3
        issues.append(f"Too short: {word_count} words (need {min_words}+ for {platform})")

    # ── Check 2: hashtags ─────────────────────────────────────────────────────
    if "#" not in draft:
        score -= 2
        issues.append("No hashtags — add 3 relevant hashtags at the end")

    # ── Check 3: paragraph formatting ─────────────────────────────────────────
    if "\n" not in draft:
        score -= 2
        issues.append("Wall of text — add line breaks between paragraphs")

    # ── Check 4: call to action ───────────────────────────────────────────────
    has_cta = any(signal in draft.lower() for signal in _CTA_SIGNALS)
    if not has_cta:
        score -= 1
        issues.append("Weak CTA — end with a direct question or action")

    score    = max(score, 0)
    approved = score >= 7
    feedback = "\n".join(f"• {i}" for i in issues) if issues else "All checks passed."

    status = "APPROVED" if approved else "REJECTED"
    print(f"  [Reviewer] {status} — score {score}/10 — revisions so far: {state.get('revisions', 0)}")
    if issues:
        for issue in issues:
            print(f"    → {issue}")

    return {
        "score":    score,
        "feedback": feedback,
        "approved": approved,
    }
