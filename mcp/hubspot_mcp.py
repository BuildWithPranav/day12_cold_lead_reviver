from fastmcp import FastMCP
from pydantic import BaseModel
import os
import httpx
from typing import List, Optional

mcp = FastMCP("HubSpot CRM")

class Deal(BaseModel):
    id: str
    name: str
    stage: str
    last_activity_date: str
    contact_email: str

class EmailThread(BaseModel):
    subject: str
    body: str
    date: str

@mcp.tool()
async def get_stalled_deals(days: int = 7) -> List[Deal]:
    """Find deals in 'Proposal Sent' with no activity for X days."""
    token = os.getenv("HUBSPOT_API_KEY")
    headers = {"Authorization": f"Bearer {token}"}
    async with httpx.AsyncClient() as client:
        # Simplified real HubSpot search
        resp = await client.post(
            "https://api.hubapi.com/crm/v3/objects/deals/search",
            headers=headers,
            json={
                "filterGroups": [{
                    "filters": [
                        {"propertyName": "dealstage", "operator": "EQ", "value": "proposal_sent"},
                        {"propertyName": "hs_lastactivitydate", "operator": "LT", "value": f"{{now()-{days}d}}"}
                    ]
                }],
                "properties": ["dealname", "dealstage", "hs_lastactivitydate", "email"]
            }
        )
        data = resp.json()
        return [Deal(**d) for d in data.get("results", [])]

@mcp.tool()
async def get_deal_context(deal_id: str) -> dict:
    """Pull emails + notes for a deal."""
    token = os.getenv("HUBSPOT_API_KEY")
    headers = {"Authorization": f"Bearer {token}"}
    async with httpx.AsyncClient() as client:
        emails = await client.get(
            f"https://api.hubapi.com/crm/v3/objects/deals/{deal_id}/associations/emails",
            headers=headers
        )
        notes = await client.get(
            f"https://api.hubapi.com/crm/v3/objects/deals/{deal_id}/associations/notes",
            headers=headers
        )
        return {"emails": emails.json(), "notes": notes.json()}