"""
Seed your actual learning journey into memory so the agent writes
posts that sound like YOU — not like generic AI marketing copy.

Run:  python seed_journey.py
"""

import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from memory.long_term import LongTermMemory
from schemas.content import Post, Platform
import uuid

JOURNEY_POSTS = [

    Post(
        id=str(uuid.uuid4()),
        topic="building my first AI agent from scratch",
        platform=Platform.LINKEDIN,
        status="approved",
        content="""I just built my first AI agent from scratch. Here is what actually happened.

Week 1: I thought an agent was just a fancy chatbot.
I was wrong.

The moment it clicked was when I stopped writing steps and started writing tools.

V1 was one function. One Claude call. You control everything.
V2 was the real shift: the model decides what tools to call and when.
V3 broke my brain in the best way — the agent became a graph.
Researcher feeds Writer. Writer feeds Reflector. Reflector feeds Reviewer.
If the Reviewer rejects, the loop runs again.

The hardest part was not the code.
It was unlearning the instinct to control every step.

Agents are not scripts. They are reasoning systems you configure and observe.

If you are thinking about building your first agent:
Start with a single tool. Watch what the model does with it.
Everything else follows from that moment.

What was your "it clicked" moment with AI?

#AIagents #buildinpublic #developer""",
    ),

    Post(
        id=str(uuid.uuid4()),
        topic="LangGraph ReAct pattern",
        platform=Platform.LINKEDIN,
        status="approved",
        content="""I built a LangGraph pipeline and only later realized I had built ReAct.

ReAct is not a framework. It is a pattern:

  Observe what is in the state
  Reason about what to do next
  Act by calling a tool or writing output
  Observe the result
  Repeat

Every agent framework implements this loop.
LangGraph just makes it a graph you can draw on a whiteboard.

The thing nobody tells you: once you name the pattern,
you stop being confused by every new framework.

OpenAI Agents SDK — same loop.
AutoGen — same loop.
CrewAI — same loop.

Learn the pattern. The framework is just syntax.

#LangGraph #ReAct #AIengineering""",
    ),

    Post(
        id=str(uuid.uuid4()),
        topic="Reflection pattern in AI agents",
        platform=Platform.LINKEDIN,
        status="approved",
        content="""I added a Reflector node to my agent today.

Before: Writer produces draft. Reviewer checks format rules.
After:  Writer produces draft. Reflector self-critiques. Reviewer checks format rules.

The difference is not the score. The difference is what the agent knows about itself.

The Reflector does three things:
  Observe the draft
  Reason about what is weak and why
  Act by rewriting to fix exactly those things

The critique lands in state["reflection"] — visible, loggable, readable.

Before reflection, the agent could fail silently.
After reflection, you know exactly which sentence was generic,
which claim had no evidence, which CTA said nothing.

That visibility is the real win. Not just better posts.
Better understanding of why posts fail.

#reflection #AIagents #buildinpublic""",
    ),

    Post(
        id=str(uuid.uuid4()),
        topic="MCP tools resources prompts",
        platform=Platform.TWITTER,
        status="approved",
        content="""Three things every MCP server has:

Tool     = what the agent can DO
Resource = what the agent can READ
Prompt   = how the agent should THINK

Most people only build tools.
Resources and prompts are where context lives.

#MCP #AIagents #developer""",
    ),

    Post(
        id=str(uuid.uuid4()),
        topic="patterns vs frameworks for AI agents",
        platform=Platform.LINKEDIN,
        status="approved",
        content="""The most important thing I learned building AI agents:

Learn the pattern. Then learn the framework.
Not the other way around.

Most tutorials teach:
  Here is LangGraph. Here is how to use it.

Better order:
  Here is the ReAct pattern. Here is LangGraph as one way to implement it.

Why it matters:

Frameworks change every six months.
ReAct has been the same since 2022.
Reflection has been the same since before that.
The agentic loop — Observe, Reason, Act — is older than any of these libraries.

If you only know LangGraph, you are one framework update from being lost.
If you know the pattern, every framework is just new syntax.

What pattern do you wish someone had taught you first?

#AIagents #developer #buildinpublic""",
    ),

    Post(
        id=str(uuid.uuid4()),
        topic="state in agent systems",
        platform=Platform.TWITTER,
        status="approved",
        content="""State is the most important concept in agent systems.

Not the LLM.
Not the tools.
Not the framework.

State.

Agents read it. Agents update it.
Routing uses it. Memory stores it.

Get state right and everything else follows.

#AIagents #LangGraph #developer""",
    ),

]


def main() -> None:
    memory = LongTermMemory()
    before = len(memory.all_posts())

    print(f"Posts before: {before}")
    print(f"Seeding {len(JOURNEY_POSTS)} journey posts...\n")

    for post in JOURNEY_POSTS:
        memory.save_post(post)
        print(f"  saved [{post.platform.value:9}] {post.topic}")

    after = len(memory.all_posts())
    print(f"\nDone. Posts after: {after}")


if __name__ == "__main__":
    main()
