from pydantic import BaseModel


class CampaignStats(BaseModel):
    campaign_id: str
    campaign_name: str
    total_enrolled: int
    total_sent: int
    total_opened: int
    total_clicked: int
    total_replied: int
    total_unsubscribed: int
    total_bounced: int
    open_rate: float
    click_rate: float
    reply_rate: float


class DashboardStats(BaseModel):
    total_leads: int
    total_campaigns: int
    active_campaigns: int
    emails_sent_today: int
    pending_replies: int
    open_rate_all_time: float
