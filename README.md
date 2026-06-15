# 👻 Cold Lead Reviver

> **A LangGraph agent that finds stalled CRM deals, pulls full context via HubSpot MCP, and drafts hyper-personalized check-in emails — with human approval before anything sends.**

---

## 📸 Overview

Deals go cold in every pipeline — "Proposal Sent" with zero activity for weeks. Cold Lead Reviver finds them automatically, pulls the deal's history (pain points, last conversation, recent company news), and drafts a check-in email that references the *exact* problem the prospect wanted solved — not a generic "just following up!" nudge.

Every draft is checkpointed and held for human approval before sending.

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                   FastAPI — /trigger, /approve                │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────┐
│              LangGraph Agent (Checkpointed)                  │
│                                                              │
│   extract_context ──► generate_draft ──► human_approval      │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐    │
│  │  extract_context — pulls deal info via HubSpot MCP:  │    │
│  │  company, pain points, last conversation, recent news │    │
│  │  (retried with exponential backoff)                  │    │
│  └──────────────────────────────────────────────────────┘    │
│  ┌──────────────────────────────────────────────────────┐    │
│  │  generate_draft — PydanticAI + GPT-4o writes a       │    │
│  │  hyper-personalized check-in email (structured       │    │
│  │  EmailDraft: subject, body, personalization score,   │    │
│  │  recommended send time)                              │    │
│  └──────────────────────────────────────────────────────┘    │
│  ┌──────────────────────────────────────────────────────┐    │
│  │  human_approval — pauses for Slack/CRM approval,     │    │
│  │  resumes via /approve/{thread_id}                    │    │
│  └──────────────────────────────────────────────────────┘    │
│                                                              │
│  MemorySaver checkpointer — every run is durable & resumable│
└─────────────────────────────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────┐
│              HubSpot MCP Server (FastMCP)                    │
│   get_stalled_deals() · get_deal_context()                   │
└─────────────────────────────────────────────────────────────┘
```

---

## 🤖 How It Works

1. **Find stalled deals** — `get_stalled_deals()` queries HubSpot for deals in "Proposal Sent" with no activity for X days
2. **Extract context** — `get_deal_context()` pulls emails, notes, pain points, and last discussion date for that deal
3. **Generate draft** — GPT-4o (via PydanticAI) writes a warm, specific check-in email referencing the exact pain points and any relevant recent news (e.g. a funding round)
4. **Human approval** — Draft is held; a Slack message with an Approve button (or `/approve/{thread_id}`) decides whether it sends
5. **Checkpointed** — Every run is saved via LangGraph's `MemorySaver`, so nothing is lost between trigger and approval

---

## 📁 Folder Structure

```
cold_lead_reviver/
├── agents/
│   ├── graph.py          # LangGraph state machine (extract → draft → approve)
│   └── models.py          # LeadContext, EmailDraft, ApprovalDecision
├── api/
│   └── main.py            # FastAPI — /trigger and /approve endpoints
├── mcp/
│   └── hubspot_mcp.py     # FastMCP server — HubSpot deal tools
├── .env.example
├── pyproject.toml
└── README.md
```

---

## ⚡ Quick Start

### 1. Clone & Configure
```bash
git clone <repo-url>
cd cold_lead_reviver
cp .env.example .env
# Add HUBSPOT_API_KEY, OPENAI_API_KEY, SLACK_WEBHOOK_URL
```

### 2. Install & Run
```bash
uv sync
uv run python -m api.main
```

### 3. Trigger a Run
```bash
curl -X POST http://localhost:8000/trigger \
  -H "Content-Type: application/json" \
  -d '{"deal_id": "12345"}'
```

### 4. Approve a Draft
```bash
curl -X POST http://localhost:8000/approve/deal-12345 \
  -H "Content-Type: application/json" \
  -d '{"approved": true}'
```

---

## 📡 API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/trigger` | Run the agent for a given `deal_id` — generates draft |
| `POST` | `/approve/{thread_id}` | Approve or reject the held draft |

### EmailDraft Output
```json
{
  "subject": "Quick thought on Acme's onboarding bottleneck",
  "body": "Hi Sarah, congrats on the $40M round! Wanted to follow up...",
  "personalization_score": 0.91,
  "recommended_send_time": "2026-06-12T09:30:00Z"
}
```

---

## ⚙️ Configuration

| Variable | Description |
|----------|-------------|
| `HUBSPOT_API_KEY` | HubSpot private app token |
| `OPENAI_API_KEY` | GPT-4o for email drafting |
| `SLACK_WEBHOOK_URL` | Slack approval notifications |
| `LANGCHAIN_API_KEY` | Optional — LangSmith tracing |
| `LANGCHAIN_TRACING_V2` | Enable LangSmith tracing |

---

## 🚀 Scaling Path

| Stage | Upgrade |
|-------|---------|
| **Now** | Single-deal trigger + in-memory checkpoints |
| **Agency** | Daily scheduled scan of all stalled deals, Redis/Postgres checkpoints |
| **SaaS** | Multi-CRM support (Pipedrive, Zoho), per-team Slack approval channels |
| **Enterprise** | Auto A/B test subject lines, reply-tracking, sequence escalation |

---

## 📦 Built With

- **LangGraph** — Checkpointed agent orchestration + human-in-the-loop
- **FastMCP** — HubSpot CRM tool server (MCP)
- **PydanticAI + GPT-4o** — Structured, personalized email drafting
- **FastAPI** — Trigger + approval API
- **Tenacity** — Retry with exponential backoff
- **structlog** — Structured logging

---

*Day 12/27 — Built by Pranav | IIT Kharagpur · AI Automation Agency*