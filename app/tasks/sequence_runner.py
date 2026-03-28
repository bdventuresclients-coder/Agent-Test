"""Celery tasks: send due sequence steps and reset daily limits."""
from datetime import datetime, timezone, timedelta
from jinja2 import Template
from sqlalchemy.orm import Session

from app.worker import celery_app
from app.database import SessionLocal
from app.models.campaign import Campaign, CampaignLead, CampaignLeadStatus, CampaignStatus
from app.models.email_account import EmailAccount
from app.models.email_event import EmailEvent, EventType
from app.services.email.inbox_manager import get_available_account
from app.services.email.sender import send_email
from app.services.email.tracking import generate_token, inject_tracking, extract_links
from app.services.ai.personalization import personalize_opening


@celery_app.task(name="app.tasks.sequence_runner.run_due_steps")
def run_due_steps():
    db: Session = SessionLocal()
    try:
        now = datetime.now(timezone.utc)

        due = (
            db.query(CampaignLead)
            .join(Campaign)
            .filter(
                CampaignLead.status == CampaignLeadStatus.active,
                CampaignLead.next_send_at <= now,
                CampaignLead.next_send_at != None,
                Campaign.status == CampaignStatus.active,
            )
            .all()
        )

        for cl in due:
            account = get_available_account(db)
            if not account:
                break  # No capacity today

            campaign = cl.campaign
            lead = cl.lead
            next_step_num = cl.current_step + 1

            step = next(
                (s for s in campaign.steps if s.step_number == next_step_num), None
            )
            if not step:
                # No more steps — mark completed
                cl.status = CampaignLeadStatus.completed
                cl.next_send_at = None
                db.commit()
                continue

            # Personalize template
            body_html = _render(step.body_html, lead, campaign)
            subject = _render(step.subject, lead, campaign)

            if campaign.ai_personalization:
                try:
                    body_html = personalize_opening(
                        body_html,
                        lead.first_name or "",
                        lead.company,
                        lead.title,
                        lead.industry,
                    )
                except Exception:
                    pass  # Fall back to non-personalized

            # Generate tracking tokens
            open_token = generate_token()
            link_urls = extract_links(body_html)
            click_tokens = {url: generate_token() for url in link_urls}

            body_tracked = inject_tracking(body_html, open_token, click_tokens)

            try:
                send_email(
                    db=db,
                    account=account,
                    to_address=lead.email,
                    subject=subject,
                    body_html=body_tracked,
                    from_name=campaign.from_name,
                    reply_to=campaign.reply_to,
                )
            except Exception as exc:
                print(f"Failed to send to {lead.email}: {exc}")
                continue

            # Record sent event
            sent_event = EmailEvent(
                campaign_lead_id=cl.id,
                event_type=EventType.sent,
                tracking_token=open_token,
                step_number=next_step_num,
            )
            db.add(sent_event)

            # Record click tokens
            for url, token in click_tokens.items():
                click_event = EmailEvent(
                    campaign_lead_id=cl.id,
                    event_type=EventType.clicked,
                    tracking_token=token,
                    step_number=next_step_num,
                    link_url=url,
                )
                db.add(click_event)

            # Advance the campaign_lead
            cl.current_step = next_step_num
            next_step = next(
                (s for s in campaign.steps if s.step_number == next_step_num + 1), None
            )
            if next_step:
                cl.next_send_at = now + timedelta(days=next_step.day_offset or 1)
            else:
                cl.status = CampaignLeadStatus.completed
                cl.next_send_at = None

            db.commit()

    finally:
        db.close()


@celery_app.task(name="app.tasks.sequence_runner.reset_daily_limits")
def reset_daily_limits():
    """Reset sent_today counter for all email accounts at midnight UTC."""
    db: Session = SessionLocal()
    try:
        db.query(EmailAccount).update({"sent_today": 0})
        db.commit()
    finally:
        db.close()


def _render(template_str: str, lead, campaign) -> str:
    """Render Jinja2-style template with lead and campaign fields."""
    ctx = {
        "first_name": lead.first_name or "",
        "last_name": lead.last_name or "",
        "full_name": lead.full_name,
        "company": lead.company or "",
        "title": lead.title or "",
        "sender_name": campaign.from_name or "",
        "calendly_link": campaign.calendly_link or "",
    }
    if lead.custom_fields:
        ctx.update(lead.custom_fields)
    try:
        return Template(template_str).render(**ctx)
    except Exception:
        return template_str
