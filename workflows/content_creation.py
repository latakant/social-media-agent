"""
Content Creation Graph -- LangGraph pipeline with Reflection + Memory.

GRAPH SHAPE:

  researcher --> memory_check --> writer --> reflector --> reviewer
                                     ^                        |
                                     |       REJECTED         |
                                     +------------------------+
                                                              |
                                                          APPROVED
                                                              |
                                                        memory_save
                                                              |
                                                             END

NODES AND THEIR PATTERNS:

  researcher   -> Retrieval pattern: gather external knowledge
  memory_check -> Retrieval pattern: gather internal knowledge (past posts)
  writer       -> Generation: produce a draft using research + memory context
  reflector    -> Reflection pattern (Phase 6):
                    OBSERVE  the draft
                    REASON   about its weaknesses
                    ACT      rewrite to fix them
  reviewer     -> Evaluation: heuristic scoring, approve or reject
  memory_save  -> Persistence: save approved post to long-term memory

ROUTING:
  After reviewer: "revise" -> writer (loop), "approved" -> memory_save -> END
"""

from langgraph.graph import StateGraph, END
from langgraph.graph.state import CompiledStateGraph

from schemas.graph_state import ContentGraphState
from agents.researcher import researcher_node
from agents.writer import writer_node
from agents.reflector import reflector_node
from agents.reviewer import reviewer_node
from agents.memory_node import memory_check_node, memory_save_node


# -- Router -------------------------------------------------------------------

def route_after_review(state: ContentGraphState) -> str:
    if state["approved"]:
        return "approved"

    revisions     = state.get("revisions", 0)
    max_revisions = state.get("max_revisions", 2)

    if revisions >= max_revisions:
        print(f"  [Router] max revisions ({max_revisions}) reached -- force-approving")
        return "approved"

    print(f"  [Router] rejected -- sending back to writer (revision {revisions + 1})")
    return "revise"


# -- Build the graph ----------------------------------------------------------

def build_graph() -> CompiledStateGraph:
    graph = StateGraph(ContentGraphState)

    graph.add_node("researcher",   researcher_node)
    graph.add_node("memory_check", memory_check_node)
    graph.add_node("writer",       writer_node)
    graph.add_node("reflector",    reflector_node)   # <-- NEW
    graph.add_node("reviewer",     reviewer_node)
    graph.add_node("memory_save",  memory_save_node)

    graph.set_entry_point("researcher")

    graph.add_edge("researcher",   "memory_check")
    graph.add_edge("memory_check", "writer")
    graph.add_edge("writer",       "reflector")      # writer -> reflector (not reviewer)
    graph.add_edge("reflector",    "reviewer")       # reflector -> reviewer

    graph.add_conditional_edges(
        "reviewer",
        route_after_review,
        {
            "revise":   "writer",
            "approved": "memory_save",
        },
    )

    graph.add_edge("memory_save", END)

    return graph.compile()


content_graph = build_graph()


# -- Public run function ------------------------------------------------------

def run_content_pipeline(
    topic: str,
    platform: str,
    max_revisions: int = 2,
) -> ContentGraphState:
    print(f"\n-- Graph START: '{topic}' for {platform} --")

    final_state = content_graph.invoke({
        "topic":         topic,
        "platform":      platform,
        "max_revisions": max_revisions,
        "context":       "",
        "research":      "",
        "draft":         "",
        "reflection":    "",    # reflector fills this
        "revisions":     0,
        "score":         0,
        "feedback":      "",
        "approved":      False,
        "saved_id":      "",
    })

    print(f"-- Graph END: approved={final_state['approved']} score={final_state['score']}/10 --\n")
    return final_state
