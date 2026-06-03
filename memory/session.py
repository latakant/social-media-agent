"""
Session memory — in-process dict store, lives for the duration of one MCP session.
No persistence. Wiped when the server restarts.
"""

from schemas.content import Draft


class SessionMemory:
    def __init__(self) -> None:
        self._drafts: dict[str, Draft] = {}

    def save_draft(self, draft: Draft) -> None:
        self._drafts[draft.id] = draft

    def get_draft(self, draft_id: str) -> Draft | None:
        return self._drafts.get(draft_id)

    def all_drafts(self) -> list[Draft]:
        return list(self._drafts.values())

    def clear(self) -> None:
        self._drafts.clear()
