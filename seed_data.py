"""
Seed data/posts/ with realistic sample posts.

Run:  python seed_data.py

These posts become the long-term memory the agent reads before writing.
After seeding, the agent will:
  - find related past posts by topic keyword
  - inject them as context into the writer
  - avoid repeating angles already covered

Add your own real posts here later to make the memory truly yours.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from memory.long_term import LongTermMemory
from schemas.content import Post, Platform
import uuid

POSTS = [
    # ── LinkedIn posts ────────────────────────────────────────────────────────

    Post(
        id=str(uuid.uuid4()),
        topic="building in public",
        platform=Platform.LINKEDIN,
        status="approved",
        content="""I used to ship products in silence.

Nobody knew what I was building. Nobody cared when I launched.
Results: zero users, zero feedback, zero momentum.

Then I started building in public.

I posted every week. Progress, failures, pivots, learnings.
No filters. No polished announcements. Just the real process.

Three things changed immediately:

1. Feedback came before launch, not after
2. Accountability forced me to actually ship
3. Strangers became early users before the product existed

The counterintuitive truth: sharing the messy middle builds more trust than the perfect launch post.

If you're building something right now and staying quiet about it -- stop.
One post a week about what you learned changes everything.

What's stopping you from building in public?

#buildinpublic #founder #startups""",
    ),

    Post(
        id=str(uuid.uuid4()),
        topic="AI agents",
        platform=Platform.LINKEDIN,
        status="approved",
        content="""Most developers are building AI wrong in 2025.

They're treating LLMs like a smarter Google search.
Ask question. Get answer. Done.

That's not an agent. That's a chatbot.

A real AI agent does something fundamentally different:
it takes actions, checks results, and decides what to do next.

The shift in thinking:

Before: LLM as oracle (you ask, it answers)
After:  LLM as engine (it reasons, calls tools, loops until done)

I've spent 3 months building agent systems. The moment it clicked:
when I stopped writing step-by-step code and started writing instructions.

The agent figures out the steps.
You just define the goal and the tools available.

If you're building AI products right now, this mental shift is worth more than any framework.

Where are you in the chatbot-to-agent transition?

#AIagents #buildinpublic #LLM""",
    ),

    Post(
        id=str(uuid.uuid4()),
        topic="MCP protocol",
        platform=Platform.LINKEDIN,
        status="approved",
        content="""MCP changed how I think about AI tools.

Before MCP: every AI integration was custom glue code.
You'd write a specific connector for each tool, each API.
Fragile. Not reusable. Broke every time anything changed.

After MCP: one standard. Any tool, any AI model.

The Model Context Protocol is essentially a USB standard for AI.
You plug in a tool once. Any MCP-compatible model can use it.

What this means practically:
- Build a tool once, works with Claude, GPT, Gemini
- Your internal systems become AI-accessible without custom integrations
- Agent pipelines become composable instead of hardcoded

I've been building with it for 6 weeks.
The productivity difference is real.

If you're building AI agents and haven't looked at MCP yet -- this week is the week.

What tools are you connecting your agents to?

#MCP #AIagents #developer""",
    ),

    Post(
        id=str(uuid.uuid4()),
        topic="startup lessons",
        platform=Platform.LINKEDIN,
        status="approved",
        content="""Year 1 of building a startup taught me things no course ever could.

The expensive lessons:

1. Talking to users is not optional
   I built 4 months without a single user interview.
   Launched to silence. The product solved a problem nobody had.

2. Speed beats perfection every time
   The version I was embarrassed to ship got more feedback
   than the polished version I was proud of.

3. Revenue validates faster than anything
   One paying customer tells you more than 100 survey responses.
   Nothing focuses the mind like someone paying for your thing.

4. Founder energy is the real constraint
   Not money. Not time. Not market size.
   How you manage your own energy determines everything.

5. The pivot is not failure
   Changing direction based on evidence is the job.
   Stubbornly building the wrong thing is the real failure.

What's the most expensive lesson your startup taught you?

#startups #founder #entrepreneurship""",
    ),

    Post(
        id=str(uuid.uuid4()),
        topic="LangGraph",
        platform=Platform.LINKEDIN,
        status="approved",
        content="""I stopped writing agent loops by hand after I found LangGraph.

The old way: while loops, if/else chains, manual state management.
Fine for 2 nodes. A nightmare at 5.

LangGraph gives you something better: a graph.

Your agents become nodes.
Your logic becomes edges.
Your data becomes state that flows between them.

What changes:

Before: agent code = spaghetti of conditions and loops
After:  agent code = clear graph you can draw on a whiteboard

The thing I didn't expect: it makes failures debuggable.
When the agent does something wrong, you know which node failed.
Not "the agent did something weird". Researcher node. Turn 2. Here's the state.

I rebuilt my content pipeline with it last week.
Researcher -> Writer -> Reviewer with a revision loop.
The whole thing is 40 lines of graph definition.

If you're building multi-step agents, look at LangGraph before writing more loops.

#LangGraph #AIagents #developer""",
    ),

    # ── Twitter posts ─────────────────────────────────────────────────────────

    Post(
        id=str(uuid.uuid4()),
        topic="developer productivity",
        platform=Platform.TWITTER,
        status="approved",
        content="""The most productive developers I know share one habit:

They write the test before they write the code.

Not because TDD is gospel.
Because it forces them to think about the outcome before the implementation.

That mental shift alone is worth it.

#developer #productivity #TDD""",
    ),

    Post(
        id=str(uuid.uuid4()),
        topic="RAG systems",
        platform=Platform.TWITTER,
        status="approved",
        content="""RAG is not a vector database.

RAG is a pattern:
  Knowledge lives outside the model.
  Model retrieves what it needs.
  Model reasons over retrieved content.

The database is just one implementation detail.

Most people skip straight to the database.
That's why their RAG systems underperform.

#RAG #LLM #AIengineering""",
    ),

    Post(
        id=str(uuid.uuid4()),
        topic="Python",
        platform=Platform.TWITTER,
        status="approved",
        content="""Python tip that took me too long to learn:

Stop using positional arguments for anything with 3+ parameters.

Before: process(data, True, False, 3)
After:  process(data, validate=True, cache=False, retries=3)

Future you will thank present you.

#Python #developer #cleancode""",
    ),
]


def main() -> None:
    memory = LongTermMemory()
    existing = memory.all_posts()

    print(f"Existing posts in memory: {len(existing)}")
    print(f"Seeding {len(POSTS)} new posts...\n")

    for post in POSTS:
        memory.save_post(post)
        print(f"  saved: [{post.platform.value:9}] {post.topic}")

    total = memory.all_posts()
    print(f"\nDone. Total posts in memory: {len(total)}")
    print(f"Location: data/posts/")


if __name__ == "__main__":
    main()
