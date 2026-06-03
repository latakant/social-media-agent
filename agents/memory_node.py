"""
Memory Nodes — V4 upgrade.

memory_check_node  (before writer)
  V4.5: keyword overlap search via LongTermMemory.find_related()
  V4:   semantic similarity search via VectorStore.search()
  Strategy: try semantic first (needs indexed posts), fall back to keyword.

memory_save_node   (after reviewer approves)
  V4.5: saves post to JSON (data/posts/*.json)
  V4:   also indexes post in VectorStore for future semantic retrieval

The upgrade is additive — V4.5 JSON store stays intact as a source of truth.
VectorStore is the retrieval layer on top of it.
"""

import uuid

from memory.long_term import LongTermMemory
from memory.vector_store import get_store
from schemas.content import Platform, Post
from schemas.graph_state import ContentGraphState


def memory_check_node(state: ContentGraphState) -> dict:
    """
    Retrieve past posts related to the topic before the writer runs.
    Tries semantic search (V4) first, falls back to keyword (V4.5).
    """
    store = get_store()

    if store.count() > 0:
        # V4 — semantic search
        results = store.search(state["topic"], limit=3)
        if results:
            memory = LongTermMemory()
            past_posts = [memory.get_post(r["post_id"]) for r in results]
            past_posts = [p for p in past_posts if p]

            if past_posts:
                best = past_posts[0]
                rest = past_posts[1:]
                score = results[0]["score"]

                lines = [
                    f"AUTHOR VOICE (semantic match: {score:.2f}) — match this tone exactly:",
                    f"---\n{best.content}\n---",
                ]
                if rest:
                    lines.append("\nAngles already covered (do NOT repeat):")
                    for post in rest:
                        preview = post.content[:120].replace("\n", " ")
                        lines.append(f"  - {post.topic}: {preview}...")

                print(f"  [Memory] semantic search: {len(past_posts)} related post(s) injected")
                return {"context": "\n".join(lines)}

    # V4.5 fallback — keyword search
    memory = LongTermMemory()
    past_posts = memory.find_related(state["topic"], limit=3)

    if not past_posts:
        print(f"  [Memory] no related posts found for '{state['topic']}'")
        return {"context": ""}

    best = past_posts[0]
    rest = past_posts[1:]
    lines = [
        "AUTHOR VOICE — match this tone exactly:",
        f"---\n{best.content}\n---",
    ]
    if rest:
        lines.append("\nAngles already covered (do NOT repeat):")
        for post in rest:
            preview = post.content[:120].replace("\n", " ")
            lines.append(f"  - {post.topic}: {preview}...")

    print(f"  [Memory] keyword search: {len(past_posts)} related post(s) injected")
    return {"context": "\n".join(lines)}


def memory_save_node(state: ContentGraphState) -> dict:
    """
    Save the approved post to JSON (V4.5) and index it in VectorStore (V4).
    """
    post = Post(
        id=str(uuid.uuid4()),
        topic=state["topic"],
        platform=Platform(state["platform"]),
        content=state["draft"],
        status="approved",
    )

    # V4.5: persist to JSON
    memory = LongTermMemory()
    memory.save_post(post)

    # V4: index in vector store for semantic retrieval
    store = get_store()
    store.upsert(post.id, post.topic, post.content)

    print(f"  [Memory] saved + indexed post {post.id[:8]} — topic: '{state['topic']}'")
    return {"saved_id": post.id}
