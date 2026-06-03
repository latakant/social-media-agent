"""
Long-term memory — JSON file store in data/posts/.
Survives server restarts. Use for approved posts and audience learnings.
"""

from pathlib import Path
from schemas.content import Post


DATA_DIR = Path(__file__).parent.parent / "data" / "posts"


class LongTermMemory:
    def __init__(self) -> None:
        DATA_DIR.mkdir(parents=True, exist_ok=True)

    def save_post(self, post: Post) -> None:
        path = DATA_DIR / f"{post.id}.json"
        path.write_text(post.model_dump_json(indent=2))

    def get_post(self, post_id: str) -> Post | None:
        path = DATA_DIR / f"{post_id}.json"
        if not path.exists():
            return None
        return Post.model_validate_json(path.read_text())

    def all_posts(self) -> list[Post]:
        return [
            Post.model_validate_json(p.read_text())
            for p in DATA_DIR.glob("*.json")
        ]

    def find_related(self, topic: str, limit: int = 3) -> list[Post]:
        """
        Return up to `limit` past posts whose topic or content overlaps with the
        given topic. Uses simple keyword overlap — no embeddings needed.
        V4 upgrades this to semantic similarity via vector search.
        """
        keywords = set(topic.lower().split())
        scored: list[tuple[int, Post]] = []
        for post in self.all_posts():
            searchable = (post.topic + " " + post.content).lower()
            overlap = sum(1 for kw in keywords if kw in searchable)
            if overlap > 0:
                scored.append((overlap, post))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [post for _, post in scored[:limit]]
