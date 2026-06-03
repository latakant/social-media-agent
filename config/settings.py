"""
Central config. All env vars are read once here.
Every other module imports from here — never os.getenv() scattered around.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Absolute path so .env is found regardless of working directory.
# Critical when server.py runs as a subprocess (e.g. MCP server in Claude Code).
_ENV_FILE = Path(__file__).parent.parent / ".env"
load_dotenv(_ENV_FILE)

GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
GROQ_API_KEY: str   = os.getenv("GROQ_API_KEY", "")
DEFAULT_MODEL: str  = "llama-3.3-70b-versatile"

# LinkedIn OAuth — run setup_linkedin_auth.py once to populate these
LINKEDIN_CLIENT_ID: str      = os.getenv("LINKEDIN_CLIENT_ID", "")
LINKEDIN_CLIENT_SECRET: str  = os.getenv("LINKEDIN_CLIENT_SECRET", "")
LINKEDIN_ACCESS_TOKEN: str   = os.getenv("LINKEDIN_ACCESS_TOKEN", "")
LINKEDIN_PERSON_URN: str     = os.getenv("LINKEDIN_PERSON_URN", "")

# Qdrant: ":memory:" (default, no Docker) or "http://localhost:6333" (Docker)
QDRANT_URL: str = os.getenv("QDRANT_URL", ":memory:")

# Where drafts are stored on disk
DATA_DRAFTS_DIR: str = "data/drafts"
