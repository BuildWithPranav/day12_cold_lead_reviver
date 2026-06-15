from fastapi import FastAPI
from pydantic import BaseModel
from langgraph.graph import StateGraph
from agents.graph import build_graph
import os
from dotenv import load_dotenv
import structlog

load_dotenv()
logger = structlog.get_logger()

app = FastAPI(title="Cold Lead Reviver")
graph = build_graph()

class TriggerRequest(BaseModel):
    deal_id: str

@app.post("/trigger")
async def trigger_reviver(req: TriggerRequest):
    config = {"configurable": {"thread_id": f"deal-{req.deal_id}"}}
    result = await graph.ainvoke({"deal_id": req.deal_id}, config=config)
    return {"status": "draft_created", "thread_id": config["configurable"]["thread_id"], "draft": result.get("draft")}

@app.post("/approve/{thread_id}")
async def approve(thread_id: str, decision: dict):
    config = {"configurable": {"thread_id": thread_id}}
    result = await graph.ainvoke({"approved": decision.get("approved", True)}, config=config)
    return {"status": "processed", "result": result}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)