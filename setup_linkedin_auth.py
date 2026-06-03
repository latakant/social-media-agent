"""
One-time LinkedIn OAuth setup.
Run this once to get your access token and person URN.

Steps:
  1. Add LINKEDIN_CLIENT_ID and LINKEDIN_CLIENT_SECRET to .env
  2. Run: python setup_linkedin_auth.py
  3. Visit the URL printed in the terminal
  4. Authorize the app
  5. Copy the 'code' from the redirect URL
  6. Paste it back here when prompted
  7. Your LINKEDIN_ACCESS_TOKEN and LINKEDIN_PERSON_URN are saved to .env

After this, you never need to run it again (token is valid 60 days).
"""

import sys
import os
import json
import httpx
import urllib.parse
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))
from config.settings import LINKEDIN_CLIENT_ID, LINKEDIN_CLIENT_SECRET

REDIRECT_URI = "http://localhost:8000/callback"
SCOPES = "openid profile email w_member_social"
ENV_FILE = Path(__file__).parent / ".env"


def build_auth_url() -> str:
    params = {
        "response_type": "code",
        "client_id": LINKEDIN_CLIENT_ID,
        "redirect_uri": REDIRECT_URI,
        "scope": SCOPES,
        "state": "social-media-agent",
    }
    return "https://www.linkedin.com/oauth/v2/authorization?" + urllib.parse.urlencode(params)


def exchange_code_for_token(code: str) -> dict:
    response = httpx.post(
        "https://www.linkedin.com/oauth/v2/accessToken",
        data={
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": REDIRECT_URI,
            "client_id": LINKEDIN_CLIENT_ID,
            "client_secret": LINKEDIN_CLIENT_SECRET,
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    response.raise_for_status()
    return response.json()


def get_person_urn(access_token: str) -> str:
    response = httpx.get(
        "https://api.linkedin.com/v2/userinfo",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    response.raise_for_status()
    data = response.json()
    # sub field contains the person ID
    person_id = data.get("sub", "")
    return f"urn:li:person:{person_id}"


def update_env(key: str, value: str) -> None:
    """Update or add a key in the .env file."""
    lines = ENV_FILE.read_text().splitlines() if ENV_FILE.exists() else []
    updated = False
    new_lines = []
    for line in lines:
        if line.startswith(f"{key}="):
            new_lines.append(f"{key}={value}")
            updated = True
        else:
            new_lines.append(line)
    if not updated:
        new_lines.append(f"{key}={value}")
    ENV_FILE.write_text("\n".join(new_lines) + "\n")


def main() -> None:
    if not LINKEDIN_CLIENT_ID or not LINKEDIN_CLIENT_SECRET:
        print("ERROR: LINKEDIN_CLIENT_ID and LINKEDIN_CLIENT_SECRET must be set in .env")
        print("Get them from: https://www.linkedin.com/developers/apps")
        sys.exit(1)

    print("\n=== LinkedIn OAuth Setup ===\n")
    print("Step 1: Visit this URL in your browser:\n")
    print(build_auth_url())
    print("\nStep 2: Authorize the app.")
    print("Step 3: You'll be redirected to localhost (it will fail to load — that's fine).")
    print("Step 4: Copy the 'code' value from the URL in your browser address bar.")
    print("        It looks like: http://localhost:8000/callback?code=AQT...&state=...")
    print()

    code = input("Paste the 'code' value here: ").strip()
    if not code:
        print("No code provided. Exiting.")
        sys.exit(1)

    print("\nExchanging code for access token...")
    token_data = exchange_code_for_token(code)
    access_token = token_data.get("access_token", "")

    if not access_token:
        print(f"Failed to get token: {token_data}")
        sys.exit(1)

    print("Getting your person URN...")
    person_urn = get_person_urn(access_token)

    update_env("LINKEDIN_ACCESS_TOKEN", access_token)
    update_env("LINKEDIN_PERSON_URN", person_urn)

    print(f"\nSuccess!")
    print(f"  Person URN:   {person_urn}")
    print(f"  Token saved to .env")
    print(f"  Token expires in ~60 days — re-run this script to refresh.")


if __name__ == "__main__":
    main()
