"""
Writer Node -- second node in the V3 graph.

Two modes decided by state["revisions"]:
  First run  (revisions == 0): write fresh using memory voice + research
  Revision   (revisions  > 0): rewrite using feedback on current draft
"""

from groq import Groq
from config.settings import DEFAULT_MODEL, GROQ_API_KEY
from schemas.graph_state import ContentGraphState

_PLATFORM_RULES = {
    "linkedin":  "150-250 words, short paragraphs, hook on line 1, end with CTA + 3 hashtags",
    "twitter":   "under 280 characters, one punchy idea, no hashtag spam",
    "instagram": "under 150 words, visual language, 5-10 hashtags at the end",
    "threads":   "under 500 characters, conversational, one idea",
}


def writer_node(state: ContentGraphState) -> dict:
    client = Groq(api_key=GROQ_API_KEY)
    is_revision = state.get("revisions", 0) > 0

    if is_revision:
        print(f"  [Writer] revision #{state['revisions']} -- addressing feedback")
        user_message = (
            f"Revise this {state['platform']} post about '{state['topic']}'.\n\n"
            f"REVIEWER FEEDBACK:\n{state['feedback']}\n\n"
            f"CURRENT DRAFT:\n{state['draft']}\n\n"
            "Fix every issue. Return only the revised post."
        )
    else:
        print(f"  [Writer] writing first draft for '{state['topic']}'")
        context = state.get("context", "")
        if context:
            # When memory voice exists, drop the stub research entirely.
            # The voice example + topic is all that is needed.
            # Stub research causes the model to invent fake statistics.
            user_message = (
                f"{context}\n\n"
                f"Write a NEW {state['platform']} post about: {state['topic']}\n\n"
                "Rules:\n"
                "- Match the voice and tone of AUTHOR VOICE exactly\n"
                "- Use only real experiences and specific details\n"
                "- No invented statistics, no fake reports, no made-up quotes\n"
                "- If you don't have a specific fact, don't use one\n"
                "Return only the post."
            )
        else:
            user_message = (
                f"Write a {state['platform']} post about: {state['topic']}\n\n"
                f"Use these research insights:\n{state['research']}\n\n"
                "Return only the post. No title, no explanation."
            )

    platform = state["platform"]
    rules = _PLATFORM_RULES.get(platform, "appropriate length and format")
    system = (
        f"You are a social media writer for {platform}. "
        f"Format rules: {rules}. "
        "Write in first person, founder voice. "
        "Never invent statistics or cite sources you do not have. "
        "Output the post only."
    )

    response = client.chat.completions.create(
        model=DEFAULT_MODEL,
        max_tokens=1024,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user_message},
        ],
    )

    return {
        "draft": response.choices[0].message.content,
        "revisions": state.get("revisions", 0) + 1,
    }
