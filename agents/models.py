from pydantic import BaseModel
from typing import Optional

class LeadContext(BaseModel):
    deal_id: str
    company: str
    pain_points: list[str]
    last_discussed: str
    recent_news: Optional[str] = None

class EmailDraft(BaseModel):
    subject: str
    body: str
    personalization_score: float
    recommended_send_time: str

class ApprovalDecision(BaseModel):
    approved: bool
    thread_id: str
    final_subject: Optional[str] = None
    final_body: Optional[str] = None