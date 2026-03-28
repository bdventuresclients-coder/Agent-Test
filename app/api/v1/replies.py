from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.reply import InboundReply, DraftStatus
from app.models.campaign import CampaignLead
from app.models.email_account import EmailAccount
from app.schemas.reply import ReplyOut, UpdateDraft
from app.services.email.sender import send_email

router = APIRouter(prefix="/replies", tags=["Replies"])


@router.get("", response_model=list[ReplyOut])
def list_replies(
    status: DraftStatus | None = Query(None),
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
):
    q = db.query(InboundReply)
    if status:
        q = q.filter(InboundReply.draft_status == status)
    return q.order_by(InboundReply.received_at.desc()).offset(skip).limit(limit).all()


@router.get("/{reply_id}", response_model=ReplyOut)
def get_reply(reply_id: str, db: Session = Depends(get_db)):
    r = db.get(InboundReply, reply_id)
    if not r:
        raise HTTPException(404, "Reply not found.")
    return r


@router.put("/{reply_id}/draft", response_model=ReplyOut)
def edit_draft(reply_id: str, payload: UpdateDraft, db: Session = Depends(get_db)):
    r = db.get(InboundReply, reply_id)
    if not r:
        raise HTTPException(404, "Reply not found.")
    r.ai_draft = payload.ai_draft
    db.commit()
    db.refresh(r)
    return r


@router.post("/{reply_id}/approve")
def approve_and_send(reply_id: str, db: Session = Depends(get_db)):
    r = db.get(InboundReply, reply_id)
    if not r:
        raise HTTPException(404, "Reply not found.")
    if not r.ai_draft:
        raise HTTPException(400, "No draft to send.")
    if r.draft_status == DraftStatus.sent:
        raise HTTPException(400, "Already sent.")

    cl: CampaignLead = db.get(CampaignLead, r.campaign_lead_id)
    lead = cl.lead
    campaign = cl.campaign

    # Find available account to send from
    account = (
        db.query(EmailAccount)
        .filter(EmailAccount.active == True)
        .order_by(EmailAccount.sent_today.asc())
        .first()
    )
    if not account:
        raise HTTPException(503, "No email accounts available to send from.")

    subject = f"Re: {r.subject or ''}"
    send_email(
        db=db,
        account=account,
        to_address=lead.email,
        subject=subject,
        body_html=r.ai_draft,
        from_name=campaign.from_name,
        reply_to=campaign.reply_to,
    )

    r.draft_status = DraftStatus.sent
    r.reviewed_at = datetime.now(timezone.utc)
    db.commit()
    return {"status": "sent"}


@router.post("/{reply_id}/reject")
def reject_draft(reply_id: str, db: Session = Depends(get_db)):
    r = db.get(InboundReply, reply_id)
    if not r:
        raise HTTPException(404, "Reply not found.")
    r.draft_status = DraftStatus.rejected
    r.reviewed_at = datetime.now(timezone.utc)
    db.commit()
    return {"status": "rejected"}
