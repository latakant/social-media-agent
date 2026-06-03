"""
LinkedIn API service.

Wraps the LinkedIn UGC Posts API for publishing content.
One class, two methods:
  post()       → publish text to LinkedIn feed
  get_profile() → read your own basic profile info

Auth: OAuth 2.0 access token stored in .env.
Run setup_linkedin_auth.py once to get it.

API docs: https://learn.microsoft.com/en-us/linkedin/consumer/integrations/self-serve/share-on-linkedin
"""

import httpx
from config.settings import LINKEDIN_ACCESS_TOKEN, LINKEDIN_PERSON_URN


class LinkedInService:
    BASE_URL = "https://api.linkedin.com/v2"

    def __init__(self) -> None:
        if not LINKEDIN_ACCESS_TOKEN:
            raise EnvironmentError(
                "LINKEDIN_ACCESS_TOKEN not set. "
                "Run: python setup_linkedin_auth.py"
            )
        if not LINKEDIN_PERSON_URN:
            raise EnvironmentError(
                "LINKEDIN_PERSON_URN not set. "
                "Run: python setup_linkedin_auth.py"
            )

        self._headers = {
            "Authorization": f"Bearer {LINKEDIN_ACCESS_TOKEN}",
            "Content-Type": "application/json",
            "X-Restli-Protocol-Version": "2.0.0",
        }

    def post(self, text: str) -> dict:
        """
        Publish a text post to your LinkedIn feed.
        Returns the post URN and a direct URL if available.
        """
        payload = {
            "author": LINKEDIN_PERSON_URN,
            "lifecycleState": "PUBLISHED",
            "specificContent": {
                "com.linkedin.ugc.ShareContent": {
                    "shareCommentary": {"text": text},
                    "shareMediaCategory": "NONE",
                }
            },
            "visibility": {
                "com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"
            },
        }

        response = httpx.post(
            f"{self.BASE_URL}/ugcPosts",
            json=payload,
            headers=self._headers,
            timeout=30,
        )

        if response.status_code == 201:
            post_urn = response.headers.get("x-restli-id", "")
            return {
                "success": True,
                "post_urn": post_urn,
                "status_code": 201,
                "message": "Posted successfully",
            }

        return {
            "success": False,
            "status_code": response.status_code,
            "message": response.text,
        }

    def get_profile(self) -> dict:
        """Read your basic LinkedIn profile (name, headline, etc.)."""
        response = httpx.get(
            "https://api.linkedin.com/v2/userinfo",
            headers=self._headers,
            timeout=30,
        )
        response.raise_for_status()
        return response.json()
