"""
Researcher Node — first node in the V3 graph.

Responsibility: gather insights about the topic BEFORE writing.

Why a separate node?
  V1/V2: writing happened without research context → generic posts
  V3: Researcher runs first → Writer gets structured facts → better posts

Input  (from state): topic
Output (to state):   research

In V4 (RAG phase): replace _research_topic() with real vector search.
"""

from tools.agent_tools import _research_topic
from schemas.graph_state import ContentGraphState


def researcher_node(state: ContentGraphState) -> dict:
    """
    LangGraph node function.
    Takes full state, returns ONLY the fields this node changes.
    """
    print(f"  [Researcher] researching: '{state['topic']}'")

    research = _research_topic(state["topic"])

    # Return only what changed — LangGraph merges this into state
    return {"research": research}
