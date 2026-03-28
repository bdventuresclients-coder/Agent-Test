from pydantic import BaseModel
from datetime import datetime
from app.models.reply import ReplyIntent, DraftStatus


class ReplyOut(BaseModel):
    id: str
    campaign_lead_id: str
    from_email: str | None
    subject: str | None
    raw_body: str | None
    received_at: datetime
    intent: ReplyIntent | None
    intent_confidence: str | None
    intent_summary: str | None
    ai_draft: str | None
    draft_status: DraftStatus
    reviewed_at: datetime | None

    model_config = {"from_attributes": True}


class UpdateDraft(BaseModel):
    ai_draft: str
