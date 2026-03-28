"""Celery task: poll all connected inboxes for new replies."""
from datetime import datetime, timezone
from sqlalchemy.orm import Session

from app.worker import celery_app
from app.database import SessionLocal
from app.models.email_account import EmailAccount
from app.models.campaign import CampaignLead, CampaignLeadStatus
from app.models.reply import InboundReply, DraftStatus
from app.services.email.imap_reader import fetch_unseen_replies
from app.services.ai.reply_classifier import classify_reply
from app.services.ai.draft_writer import write_draft
from app.config import get_settings


@celery_app.task(name="app.tasks.inbox_poller.poll_all_inboxes")
def poll_all_inboxes():
    db: Session = SessionLocal()
    settings = get_settings()
    try:
        accounts = db.query(EmailAccount).filter(EmailAccount.active == True).all()
        for account in accounts:
            try:
                _process_account(db, account, settings)
            except Exception as exc:
                print(f"Error processing inbox {account.email_address}: {exc}")
    finally:
        db.close()


def _process_account(db: Session, account: EmailAccount, settings):
    for raw_reply in fetch_unseen_replies(account):
        # Skip if already recorded
        if raw_reply["message_id"]:
            exists = (
                db.query(InboundReply)
                .filter(InboundReply.message_id == raw_reply["message_id"])
                .first()
            )
            if exists:
                continue

        # Try to match to a campaign lead by In-Reply-To
        campaign_lead = _find_campaign_lead(db, raw_reply)
        if not campaign_lead:
            continue

        # Classify intent
        intent_data = {"intent": "other", "confidence": "low", "summary": ""}
        if settings.anthropic_api_key:
            try:
                intent_data = classify_reply(raw_reply["body"])
            except Exception as exc:
                print(f"Classification error: {exc}")

        intent = intent_data.get("intent", "other")

        # Handle unsubscribe immediately
        if intent == "unsubscribe":
            campaign_lead.status = CampaignLeadStatus.unsubscribed
            campaign_lead.next_send_at = None

        # Mark as replied (stop sending further steps)
        elif campaign_lead.status == CampaignLeadStatus.active:
            campaign_lead.status = CampaignLeadStatus.replied
            campaign_lead.next_send_at = None

        # Draft a reply (unless unsubscribe or not_interested)
        ai_draft = None
        if intent not in ("unsubscribe", "not_interested") and settings.anthropic_api_key:
            try:
                lead = campaign_lead.lead
                campaign = campaign_lead.campaign
                calendly = campaign.calendly_link or settings.calendly_link
                ai_draft = write_draft(
                    reply_body=raw_reply["body"],
                    intent=intent,
                    lead_first_name=lead.first_name or "",
                    lead_company=lead.company,
                    campaign_from_name=campaign.from_name,
                    calendly_link=calendly if intent == "interested" else None,
                )
            except Exception as exc:
                print(f"Draft error: {exc}")

        reply = InboundReply(
            campaign_lead_id=campaign_lead.id,
            message_id=raw_reply["message_id"] or None,
            from_email=raw_reply["from_email"],
            subject=raw_reply["subject"],
            raw_body=raw_reply["body"],
            received_at=datetime.now(timezone.utc),
            intent=intent,
            intent_confidence=intent_data.get("confidence"),
            intent_summary=intent_data.get("summary"),
            ai_draft=ai_draft,
            draft_status=DraftStatus.pending_review if ai_draft else DraftStatus.rejected,
        )
        db.add(reply)
        db.commit()


def _find_campaign_lead(db: Session, raw_reply: dict) -> CampaignLead | None:
    """
    Match an inbound reply to a CampaignLead.
    Strategy: look for a sent EmailEvent whose tracking token's campaign_lead
    is associated with the sender's email address.
    Fallback: match by from_email directly on campaign leads.
    """
    from_email = raw_reply.get("from_email", "")
    # Extract just the email address from "Name <email>" format
    if "<" in from_email and ">" in from_email:
        from_email = from_email.split("<")[1].rstrip(">").strip()

    from app.models.campaign import CampaignLead
    from app.models.lead import Lead

    cl = (
        db.query(CampaignLead)
        .join(Lead)
        .filter(
            Lead.email == from_email,
            CampaignLead.status.in_([
                CampaignLeadStatus.active,
                CampaignLeadStatus.replied,
            ]),
        )
        .first()
    )
    return cl
