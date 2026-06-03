"""
Graph State -- the data that flows through the LangGraph pipeline.

WHY TypedDict instead of Pydantic BaseModel?
  LangGraph requires TypedDict for state.
  Each node receives the full state and returns a PARTIAL update dict.
  LangGraph merges the partial update into the current state.
  You never return the full state -- only the fields your node changed.

Fields and which node sets them:
  topic, platform, max_revisions  -> set at START by the caller
  context    -> memory_check_node
  research   -> researcher_node
  draft      -> writer_node (initial), reflector_node (improved)
  reflection -> reflector_node  (the critique -- makes reasoning visible)
  revisions  -> writer_node (increments each write)
  score      -> reviewer_node
  feedback   -> reviewer_node
  approved   -> reviewer_node
  saved_id   -> memory_save_node
"""

from typing import TypedDict


class ContentGraphState(TypedDict):
    # -- Inputs (set at START) ------------------------------------------------
    topic: str
    platform: str
    max_revisions: int

    # -- Memory check output --------------------------------------------------
    context: str            # past related posts -- injected into Writer

    # -- Researcher output ----------------------------------------------------
    research: str           # JSON string of facts, angles, hook ideas

    # -- Writer output --------------------------------------------------------
    draft: str              # current post text (Writer writes, Reflector improves)
    revisions: int          # how many times Writer has run

    # -- Reflector output (Phase 6 -- Reasoning Patterns) --------------------
    reflection: str         # the critique: what was weak and why
                            # visible reasoning -- not hidden inside the LLM

    # -- Reviewer output ------------------------------------------------------
    score: int              # 0-10
    feedback: str           # what to fix (used by Writer on revision)
    approved: bool          # True = graph ends, False = loop back to Writer

    # -- Memory save output ---------------------------------------------------
    saved_id: str           # ID of the saved post in long-term memory
