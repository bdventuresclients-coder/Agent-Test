from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.models.campaign import Campaign, CampaignLead, CampaignLeadStatus
from app.models.email_event import EmailEvent, EventType
from app.models.reply import InboundReply, DraftStatus
from app.models.lead import Lead
from app.schemas.analytics import CampaignStats, DashboardStats

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/dashboard", response_model=DashboardStats)
def dashboard_stats(db: Session = Depends(get_db)):
    total_leads = db.query(func.count(Lead.id)).scalar() or 0
    total_campaigns = db.query(func.count(Campaign.id)).scalar() or 0
    active_campaigns = (
        db.query(func.count(Campaign.id))
        .filter(Campaign.status == "active")
        .scalar() or 0
    )
    from app.models.email_account import EmailAccount
    emails_sent_today = db.query(func.sum(EmailAccount.sent_today)).scalar() or 0
    pending_replies = (
        db.query(func.count(InboundReply.id))
        .filter(InboundReply.draft_status == DraftStatus.pending_review)
        .scalar() or 0
    )

    # All-time open rate
    total_sent = (
        db.query(func.count(EmailEvent.id))
        .filter(EmailEvent.event_type == EventType.sent)
        .scalar() or 0
    )
    total_opened = (
        db.query(func.count(EmailEvent.id))
        .filter(EmailEvent.event_type == EventType.opened)
        .scalar() or 0
    )
    open_rate = round(total_opened / total_sent * 100, 1) if total_sent else 0.0

    return DashboardStats(
        total_leads=total_leads,
        total_campaigns=total_campaigns,
        active_campaigns=active_campaigns,
        emails_sent_today=int(emails_sent_today),
        pending_replies=pending_replies,
        open_rate_all_time=open_rate,
    )


@router.get("/campaigns/{campaign_id}", response_model=CampaignStats)
def campaign_stats(campaign_id: str, db: Session = Depends(get_db)):
    c = db.get(Campaign, campaign_id)
    if not c:
        raise HTTPException(404, "Campaign not found.")

    def count_leads(status: CampaignLeadStatus) -> int:
        return (
            db.query(func.count(CampaignLead.id))
            .filter(
                CampaignLead.campaign_id == campaign_id,
                CampaignLead.status == status,
            )
            .scalar() or 0
        )

    def count_events(event_type: EventType) -> int:
        return (
            db.query(func.count(EmailEvent.id))
            .join(CampaignLead)
            .filter(
                CampaignLead.campaign_id == campaign_id,
                EmailEvent.event_type == event_type,
            )
            .scalar() or 0
        )

    total_enrolled = (
        db.query(func.count(CampaignLead.id))
        .filter(CampaignLead.campaign_id == campaign_id)
        .scalar() or 0
    )
    total_sent = count_events(EventType.sent)
    total_opened = count_events(EventType.opened)
    total_clicked = count_events(EventType.clicked)
    total_replied = count_leads(CampaignLeadStatus.replied)
    total_unsubscribed = count_leads(CampaignLeadStatus.unsubscribed)
    total_bounced = count_leads(CampaignLeadStatus.bounced)

    return CampaignStats(
        campaign_id=c.id,
        campaign_name=c.name,
        total_enrolled=total_enrolled,
        total_sent=total_sent,
        total_opened=total_opened,
        total_clicked=total_clicked,
        total_replied=total_replied,
        total_unsubscribed=total_unsubscribed,
        total_bounced=total_bounced,
        open_rate=round(total_opened / total_sent * 100, 1) if total_sent else 0.0,
        click_rate=round(total_clicked / total_sent * 100, 1) if total_sent else 0.0,
        reply_rate=round(total_replied / total_enrolled * 100, 1) if total_enrolled else 0.0,
    )
