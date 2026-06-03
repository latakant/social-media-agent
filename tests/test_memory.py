import uuid
from memory.session import SessionMemory
from schemas.content import Draft, Platform


def test_session_save_and_get() -> None:
    mem = SessionMemory()
    draft = Draft(id=str(uuid.uuid4()), platform=Platform.TWITTER, content="Hello world")
    mem.save_draft(draft)
    found = mem.get_draft(draft.id)
    assert found is not None
    assert found.content == "Hello world"


def test_session_missing_draft_returns_none() -> None:
    mem = SessionMemory()
    assert mem.get_draft("nonexistent") is None


def test_session_all_drafts() -> None:
    mem = SessionMemory()
    for i in range(3):
        mem.save_draft(Draft(id=str(uuid.uuid4()), platform=Platform.LINKEDIN, content=f"Post {i}"))
    assert len(mem.all_drafts()) == 3
