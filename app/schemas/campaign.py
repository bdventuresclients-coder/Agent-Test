from pydantic import BaseModel
from datetime import datetime
from app.models.campaign import CampaignStatus, CampaignLeadStatus


class CampaignCreate(BaseModel):
    name: str
    from_name: str | None = None
    reply_to: str | None = None
    calendly_link: str | None = None
    ai_personalization: bool = False


class CampaignUpdate(BaseModel):
    name: str | None = None
    from_name: str | None = None
    reply_to: str | None = None
    calendly_link: str | None = None
    ai_personalization: bool | None = None


class CampaignOut(BaseModel):
    id: str
    name: str
    status: CampaignStatus
    from_name: str | None
    reply_to: str | None
    calendly_link: str | None
    ai_personalization: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class EnrollLeadsRequest(BaseModel):
    lead_ids: list[str]


class CampaignLeadOut(BaseModel):
    id: str
    campaign_id: str
    lead_id: str
    current_step: int
    status: CampaignLeadStatus
    next_send_at: datetime | None
    enrolled_at: datetime

    model_config = {"from_attributes": True}
