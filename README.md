# QA Agent

An AI assistant for bug tracking. Testers and QA leads ask questions in plain language, and the agent answers by calling tools on the bug database. It never makes data up, and it never changes anything without approval.

> Learning project: an enterprise-style AI agent built on the **Model Context Protocol (MCP)**, secured with **Microsoft Entra ID** and deployed on **Azure**. All data is fictional.

## What it does

| Use case | Example question | Type |
|---|---|---|
| Find bugs | "Which critical bugs are still open?" | Read |
| Summarize | "Give me an overview of open Safety bugs." | Read |
| Detect duplicates | "Is there already a bug like 'voice commands don't work'?" | Read |
| Look up docs | "What does Azure error 401 mean for my MCP server?" | Read (external) |
| Update a bug | "Add a comment to bug 7: reproducible on build 5.3." | Write, **needs approval** |

## Architecture

```
User question
     │
     ▼
 AI Agent ── chooses which tool to call
     ├──► QA MCP server (this repo) ──► bugs.db      (local business app)
     └──► Microsoft Learn MCP server ──► docs         (global platform service)
```

- **MCP server:** exposes the bug database as tools (`search_bugs`, `get_bug`, `add_comment`) through a standard protocol, so any agent can use them.
- **Agent:** an LLM plus logic for tool selection, approvals and guardrails.

## Data model

Table `bugs`:

| Column | Type | Notes |
|---|---|---|
| id | INTEGER | Primary key |
| title | TEXT | Required |
| description | TEXT | |
| status | TEXT | `Open`, `In Progress`, `Resolved`, `Closed` |
| severity | TEXT | `Critical`, `High`, `Medium`, `Low` |
| component | TEXT | `UI`, `Backend`, `Content`, `Safety`, `Infotainment`, `Comfort`, `Exterior` |
| created_at | TEXT | `YYYY-MM-DD HH:MM:SS` |

The test data deliberately includes near-duplicate bugs to support the duplicate-detection use case.

## Setup

Requirements: Python 3.12+, [uv](https://docs.astral.sh/uv/), and a [Gemini API key](https://aistudio.google.com) (free tier).

```bash
git clone https://github.com/piq99asd/qa-agent.git
cd qa-agent
uv sync
```

Create a `.env` file (never commit it):
```
GEMINI_API_KEY=your_key_here
```

Build the test database and check the model connection:
```bash
uv run create_db.py
uv run hello.py
```

## Roadmap

- [x] **0. Setup:** repo, Python environment, test database
- [ ] **1. Design:** use cases and architecture
- [ ] **2. First agent:** tool calling with a plain Python function
- [ ] **3. MCP server:** bug tools exposed through MCP, tested with MCP Inspector
- [ ] **4. Two MCP servers:** agent uses the local server and Microsoft Learn MCP
- [ ] **5. Deploy and secure:** Azure hosting, Entra ID / OAuth 2.0
- [ ] **6. Human in the loop:** approval before any write action
- [ ] **7. Azure AI Foundry:** agent runs in Foundry Agent Service
- [ ] **8. API gateway:** Azure API Management for rate limits and token logging
- [ ] **9. Evaluation:** test set plus metrics (task completion, tool failures, hallucinations, latency, cost)
- [ ] **10. Security:** prompt-injection testing and threat model
- [ ] **11. Showcase:** diagram, demo video

## Tech stack

Python · SQLite · OpenAI SDK (Gemini endpoint) · MCP · Azure (Functions / Container Apps, Entra ID, AI Foundry, API Management)
