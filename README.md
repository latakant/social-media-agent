# Social Media Agent — AI Agent Engineering from Scratch

A complete, production-track learning project documenting the full evolution from a single LLM call to a multi-agent RAG system with memory, reflection, and vector search.

Built as a structured path toward **AI Agent / LLM Infrastructure Engineering**.

Every version is production code — not toy examples. Each one teaches a pattern used in real systems.

---

## What This Does (No Technical Knowledge Required)

Imagine you need to post on LinkedIn every week about what you're learning or building. The problem most people face:

- You sit down to write and go blank
- You write something but it sounds generic, not like you
- You repeat the same angles over and over without realising it
- It takes 30–60 minutes per post

**This agent solves all four problems.**

You give it a topic — for example `"building in public"` — and it:

1. **Researches** the topic and finds useful angles to write about
2. **Checks what you've written before** so it doesn't repeat the same ideas
3. **Writes a draft** in your voice, using your past posts as a style reference
4. **Critiques its own draft** — finds what's weak and rewrites to fix it
5. **Reviews the result** against quality rules before approving
6. **Saves the approved post** so future posts can learn from it

The more you use it, the better it gets — because every approved post teaches it more about your voice and what topics you've already covered.

### What it produces

A ready-to-post LinkedIn post (or Twitter / Instagram / Threads) that:
- Sounds like **you wrote it**, not like generic AI marketing copy
- Has a strong opening line that makes people stop scrolling
- Ends with a question or call to action
- Doesn't repeat angles from your previous posts
- Follows platform-specific length and format rules

### Who this is for

| Person | How they use it |
|---|---|
| Developer building in public | Post weekly learning updates without the blank-page problem |
| Founder documenting their journey | Consistent voice across posts, even on busy weeks |
| Engineer transitioning careers | Build a visible portfolio of thinking while learning |
| Anyone with knowledge but no time | Turn a topic into a publishable post in under a minute |

### What it is NOT

- It does not post automatically to your social media (that is V5, coming soon)
- It does not make things up — if you ask it to write about your experience, it uses context you give it
- It is not a replacement for your ideas — you still choose the topic, it handles the writing work

---

## Current Architecture

```
START
  │
  ▼
researcher ──→ memory_check ──→ writer ──→ reflector ──→ reviewer
                                   ↑                         │
                                   │        REJECTED         │
                                   └─────────────────────────┘
                                                             │
                                                         APPROVED
                                                             │
                                                       memory_save
                                                             │
                                                            END
```

| Node | Pattern | What it does |
|---|---|---|
| `researcher` | Retrieval | Gathers external knowledge about the topic |
| `memory_check` | Retrieval | Finds past related posts (semantic search via Qdrant) |
| `writer` | Generation | Writes the first draft using research + memory context |
| `reflector` | Reflection / ReAct | Self-critiques the draft, rewrites to fix weaknesses |
| `reviewer` | Evaluation | Heuristic scoring — approve or reject |
| `memory_save` | Persistence | Saves approved post to JSON + indexes in Qdrant |

---

## Learning Progression

| Version | Core Concept | Pattern Taught | Status |
|---|---|---|---|
| **V1** | MCP · State · Schema · Persistence | Single LLM call | ✅ Complete |
| **V2** | Universal Agent Loop | Tool use · Multi-turn reasoning | ✅ Complete |
| **V3** | Graph Workflows | State machine · Conditional routing | ✅ Complete |
| **V4.5** | Agent Memory | Short-term + long-term memory · Retrieval | ✅ Complete |
| **V4** | RAG | Embeddings · Vector search · Semantic retrieval | ✅ Complete |
| **V5** | Production Infrastructure | Docker · Health checks · Deployment | 🔲 Remaining |

---

## What's Built

### V1 — MCP Server + Single Agent
- FastMCP server exposing `create_draft`, `save_draft` tools
- Brand guidelines as MCP Resource (`brand://guidelines`)
- LinkedIn writing template as MCP Prompt
- `ContentAgent` — single Groq API call, saves draft to `data/drafts/`
- **What V1 really teaches:** State, Schema, Configuration, Persistence, Separation of Concerns

### V2 — Universal Agent Loop
- `ContentAgentV2` — agent as a configuration object (instructions + tools + model)
- `Runner` — the agent loop: LLM call → tool use? → execute → feed result back → repeat
- `Session` — stateful conversation history across turns
- `ConversationMemory` — cross-session persistence so the agent remembers past runs
- **What V2 really teaches:** The loop that powers OpenAI Agents SDK, LangGraph, CrewAI, AutoGen — they all implement this same pattern

### V3 — LangGraph Pipeline
- `StateGraph` with 6 nodes: researcher → memory_check → writer → reflector → reviewer → memory_save
- Conditional routing: rejected drafts loop back to writer (up to `max_revisions`)
- `reflector_node` — Reflection pattern: Step 1 critique, Step 2 rewrite
- **What V3 really teaches:** Workflow design, state transitions, graph thinking, observability

### V4.5 — Agent Memory (3 phases)
- **Phase 1** `memory_save_node`: auto-saves every approved post to `data/posts/`
- **Phase 2** `memory_check_node`: retrieves past posts before writing to avoid repetition
- **Phase 3** `ConversationMemory`: cross-session V2 history injected into system prompt
- **What V4.5 teaches:** What to remember, what to forget, retrieval before generation

### V4 — RAG (Vector Search)
- `Embedder` wrapping `fastembed` — text → 384-dim vector (`BAAI/bge-small-en-v1.5`)
- `VectorStore` wrapping Qdrant — upsert, semantic search, count
- `memory_save_node` upgraded: saves to JSON **and** indexes in Qdrant
- `memory_check_node` upgraded: semantic search first, keyword fallback
- **What V4 teaches:** Embeddings, cosine similarity, retrieval as an engine you can swap

### Bonus — Profile Tools
- `generate_headline` — 3 LinkedIn headline options from background + current focus
- `generate_about_section` — full LinkedIn About section (max 2600 chars)
- Both use long-term memory for voice consistency

---

## What Remains

### V5 — Production Infrastructure

| Task | What |
|---|---|
| Containerise | `Dockerfile` + `docker-compose.yml` for the full stack |
| Persistent Qdrant | Switch from `:memory:` to Docker-backed Qdrant with volume |
| Health checks | `/health` endpoint, Qdrant connectivity check |
| Structured logging | Replace `print()` with `structlog` — JSON logs |
| Error handling | Retry logic for Groq rate limits, Qdrant unavailable |
| Evaluation | Score drafts over time, track quality trends |
| CI | GitHub Actions — run 85 tests on every push |
| Deploy | Railway / Fly.io — one-command deploy |

---

## Tech Stack

| Layer | Technology |
|---|---|
| LLM | Groq (Llama 3.3 70B) — free tier, India-accessible |
| Agent framework | LangGraph |
| MCP server | FastMCP |
| Vector database | Qdrant (`qdrant-client`) |
| Embeddings | fastembed (`BAAI/bge-small-en-v1.5`, 384-dim, CPU) |
| Schema / validation | Pydantic v2 |
| Testing | pytest |
| Language | Python 3.12 |

---

## Quick Start

```bash
# 1. Clone
git clone https://github.com/latakant/social-media-agent.git
cd social-media-agent

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set up environment
cp .env.example .env
# Add your GROQ_API_KEY from console.groq.com (free)

# 4. Run tests
pytest tests/

# 5. Seed your voice (optional — improves post quality)
python seed_journey.py

# 6. Run the V3 pipeline
python run_v3.py "building in public" linkedin

# 7. Start the MCP server
python server.py
# Then in Claude Code: claude mcp add social-media-agent python server.py
```

### Environment Variables

```bash
GROQ_API_KEY=gsk_...          # required — get from console.groq.com
QDRANT_URL=:memory:            # default — no Docker needed
# QDRANT_URL=http://localhost:6333  # when Docker is running
```

---

## Test Coverage

```
V1   tests/test_v1.py      6 tests   Schema, file persistence, MCP resource
V2   tests/test_v2.py     18 tests   Session, tool definitions, agent loop wiring
V3   tests/test_v3.py     16 tests   Graph nodes, router, graph compilation
V4.5 tests/test_v4_5.py   21 tests   LongTermMemory, ConversationMemory, memory nodes
V4   tests/test_v4.py     15 tests   VectorStore, semantic search, RAG nodes
     tests/test_agents.py  4 tests   Node functions
     tests/test_memory.py  3 tests   SessionMemory
     tests/test_workflow.py 2 tests  Pipeline integration
─────────────────────────────────────────────────────
     Total                85 tests   All passing
```

All tests run without API keys, Docker, or model downloads. Groq calls and embeddings are mocked.

---

## Project Structure

```
social-media-agent/
├── agents/
│   ├── content_agent.py       # V1: single call agent
│   ├── content_agent_v2.py    # V2: agent as config object
│   ├── runner.py              # V2: the agent loop
│   ├── session.py             # V2: conversation history
│   ├── researcher.py          # V3: LangGraph researcher node
│   ├── writer.py              # V3: LangGraph writer node
│   ├── reflector.py           # V3+: Reflection pattern node
│   ├── reviewer.py            # V3: heuristic scoring node
│   ├── memory_node.py         # V4.5/V4: memory check + save nodes
│   └── planner.py             # stub planner (rule-based)
├── memory/
│   ├── long_term.py           # JSON file store + keyword search
│   ├── conversation.py        # cross-session conversation history
│   ├── embedder.py            # V4: fastembed wrapper
│   ├── vector_store.py        # V4: Qdrant wrapper
│   └── session.py             # in-process draft store
├── workflows/
│   └── content_creation.py    # LangGraph graph definition
├── tools/
│   ├── content_tools.py       # MCP tools: create_draft, save_draft
│   ├── agent_tools.py         # internal agent tools (research, save)
│   ├── profile_tools.py       # LinkedIn headline + about generator
│   └── publishing_tools.py    # stub publishing tools
├── schemas/
│   ├── content.py             # Pydantic models
│   └── graph_state.py         # TypedDict for LangGraph state
├── resources/
│   ├── content_library.py     # brand://guidelines MCP resource
│   └── audience_notes.py      # audience://notes MCP resource
├── prompts/
│   └── writing.py             # LinkedIn writing template MCP prompt
├── config/
│   └── settings.py            # central env var config
├── tests/                     # 85 tests, all passing
├── server.py                  # MCP server entry point
├── run_v3.py                  # CLI runner for V3 pipeline
├── run_profile.py             # CLI runner for profile tools
├── seed_journey.py            # seed voice/style from real posts
├── clean_memory.py            # reset data/ directory
├── requirements.txt
└── .env.example
```

---

## Why This Project

Most AI agent tutorials teach frameworks. This project teaches **patterns**.

The patterns learned here — ReAct, Reflection, RAG, Memory — appear in every production agent system. The frameworks change. The patterns don't.

```
V1  →  State + Schema + Persistence
V2  →  The Universal Agent Loop
V3  →  Graph Thinking + Conditional Routing
V4.5 → Memory: what to remember, what to retrieve
V4  →  Semantic Retrieval (the engine behind enterprise AI)
V5  →  The infrastructure that makes it reliable at scale
```

---

## Roadmap

After V5, the planned extensions are:

- **Evaluation layer** — track post quality over time, detect regressions
- **RAG v2** — ingest external content (blogs, docs) into the vector store
- **Scheduling** — queue approved posts for platform publishing
- **Twitter / LinkedIn API** — actual publishing (not just generation)
- **Rust rewrite** — performance-critical components in Rust (`PyO3` bindings)
