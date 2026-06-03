"""
MCP publishing tools.

publish_to_linkedin(content)  -- posts text directly to LinkedIn feed
publish_post(draft_id)        -- marks draft published (session store)
list_drafts()                 -- lists session drafts
"""

from datetime import datetime, timezone
from mcp.server.fastmcp import FastMCP
from memory.session import SessionMemory
from config.settings import LINKEDIN_ACCESS_TOKEN


def register_publishing_tools(mcp: FastMCP, session: SessionMemory) -> None:

    # -- Real LinkedIn publishing -----------------------------------------

    @mcp.tool()
    def publish_to_linkedin(content: str) -> dict:
        """
        Publish text content directly to your LinkedIn feed.
        Requires LINKEDIN_ACCESS_TOKEN and LINKEDIN_PERSON_URN in .env.
        Run setup_linkedin_auth.py first if not set.
        """
        if not LINKEDIN_ACCESS_TOKEN:
            return {
                "success": False,
                "message": "LINKEDIN_ACCESS_TOKEN not set. Run: python setup_linkedin_auth.py",
            }

        from services.linkedin_service import LinkedInService
        svc = LinkedInService()
        result = svc.post(content)
        return result

    @mcp.tool()
    def get_linkedin_profile() -> dict:
        """
        Read your LinkedIn profile (name, email, profile picture URL).
        Useful to verify your connection is working.
        """
        if not LINKEDIN_ACCESS_TOKEN:
            return {"error": "LINKEDIN_ACCESS_TOKEN not set. Run setup_linkedin_auth.py"}

        from services.linkedin_service import LinkedInService
        svc = LinkedInService()
        return svc.get_profile()

    # -- Session draft tools (unchanged) ----------------------------------

    @mcp.tool()
    def publish_post(draft_id: str) -> dict:
        """Mark a draft as published in the session store."""
        draft = session.get_draft(draft_id)
        if not draft:
            return {"error": f"Draft {draft_id} not found in session."}

        draft.status = "published"
        draft.published_at = datetime.now(timezone.utc)
        session.save_draft(draft)

        return {
            "id": draft.id,
            "platform": draft.platform,
            "status": draft.status,
            "published_at": draft.published_at.isoformat(),
        }

    @mcp.tool()
    def list_drafts() -> list[dict]:
        """List all drafts in the current session."""
        return [
            {"id": d.id, "platform": d.platform, "status": d.status, "preview": d.content[:80]}
            for d in session.all_drafts()
        ]
