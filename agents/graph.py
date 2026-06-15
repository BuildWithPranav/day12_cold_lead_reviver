from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from pydantic_ai import Agent
from pydantic_ai.models.openai import OpenAIModel
from tenacity import retry, stop_after_attempt, wait_exponential
from typing import TypedDict, Annotated
import os
from datetime import datetime

from agents.models import LeadContext, EmailDraft

class AgentState(TypedDict):
    deal_id: str
    context: LeadContext | None
    draft: EmailDraft | None
    thread_id: str | None
    approved: bool | None

model = OpenAIModel("gpt-4o", api_key=os.getenv("OPENAI_API_KEY"))
draft_agent = Agent(model, result_type=EmailDraft, system_prompt="You are an elite B2B sales copywriter. Write hyper-personalized, non-generic check-in emails.")

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
async def extract_context(state: AgentState) -> dict:
    # In production this would call MCP tool
    # For demo we simulate
    return {
        "context": LeadContext(
            deal_id=state["deal_id"],
            company="Acme Corp",
            pain_points=["slow onboarding", "manual reporting"],
            last_discussed="2026-06-01",
            recent_news="Acme raised $40M Series B"
        )
    }

async def generate_draft(state: AgentState) -> dict:
    ctx = state["context"]
    prompt = f"""Write a check-in email for {ctx.company}.
Pain points mentioned: {', '.join(ctx.pain_points)}.
Last discussed: {ctx.last_discussed}.
Relevant news: {ctx.recent_news or 'None'}.
Make it warm, specific, and reference the exact problem they wanted solved."""
    result = await draft_agent.run(prompt)
    return {"draft": result.data}

async def human_approval(state: AgentState) -> str:
    # In real system this pauses and waits for Slack/CRM approval
    return "approved" if state.get("approved") else "rejected"

def build_graph():
    graph = StateGraph(AgentState)
    graph.add_node("extract_context", extract_context)
    graph.add_node("generate_draft", generate_draft)
    graph.add_node("human_approval", human_approval)

    graph.set_entry_point("extract_context")
    graph.add_edge("extract_context", "generate_draft")
    graph.add_edge("generate_draft", "human_approval")
    graph.add_conditional_edges(
        "human_approval",
        lambda s: "approved" if s.get("approved") else END,
        {"approved": END, "rejected": END}
    )

    return graph.compile(checkpointer=MemorySaver())