"""
Run V3 pipeline live.
Usage:  python run_v3.py
"""

import sys
from workflows.content_creation import run_content_pipeline

topic        = sys.argv[1] if len(sys.argv) > 1 else "MCP protocol"
platform     = sys.argv[2] if len(sys.argv) > 2 else "linkedin"
max_revisions = int(sys.argv[3]) if len(sys.argv) > 3 else 2

result = run_content_pipeline(topic, platform, max_revisions)

print("\n" + "=" * 60)
print("REFLECTION (what the agent found weak)")
print("=" * 60)
print(result.get("reflection", "none"))

print("\n" + "=" * 60)
print("FINAL DRAFT")
print("=" * 60)
print(result["draft"])
print("=" * 60)
print(f"Score:     {result['score']}/10")
print(f"Approved:  {result['approved']}")
print(f"Revisions: {result['revisions']}")
