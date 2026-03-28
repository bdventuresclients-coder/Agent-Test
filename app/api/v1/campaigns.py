from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.campaign import Campaign, CampaignLead, CampaignStatus, CampaignLeadStatus
from app.models.lead import Lead
from app.schemas.campaign import CampaignCreate, CampaignOut, CampaignUpdate, EnrollLeadsRequest, CampaignLeadOut

router = APIRouter(prefix="/campaigns", tags=["Campaigns"])


@router.get("", response_model=list[CampaignOut])
def list_campaigns(db: Session = Depends(get_db)):
    return db.query(Campaign).order_by(Campaign.created_at.desc()).all()


@router.post("", response_model=CampaignOut, status_code=201)
def create_campaign(payload: CampaignCreate, db: Session = Depends(get_db)):
    campaign = Campaign(**payload.model_dump())
    db.add(campaign)
    db.commit()
    db.refresh(campaign)
    return campaign


@router.get("/{campaign_id}", response_model=CampaignOut)
def get_campaign(campaign_id: str, db: Session = Depends(get_db)):
    c = db.get(Campaign, campaign_id)
    if not c:
        raise HTTPException(404, "Campaign not found.")
    return c


@router.put("/{campaign_id}", response_model=CampaignOut)
def update_campaign(campaign_id: str, payload: CampaignUpdate, db: Session = Depends(get_db)):
    c = db.get(Campaign, campaign_id)
    if not c:
        raise HTTPException(404, "Campaign not found.")
    for field, value in payload.model_dump(exclude_none=True).items():
        setattr(c, field, value)
    db.commit()
    db.refresh(c)
    return c


@router.delete("/{campaign_id}", status_code=204)
def delete_campaign(campaign_id: str, db: Session = Depends(get_db)):
    c = db.get(Campaign, campaign_id)
    if not c:
        raise HTTPException(404, "Campaign not found.")
    db.delete(c)
    db.commit()


@router.post("/{campaign_id}/enroll")
def enroll_leads(campaign_id: str, payload: EnrollLeadsRequest, db: Session = Depends(get_db)):
    c = db.get(Campaign, campaign_id)
    if not c:
        raise HTTPException(404, "Campaign not found.")
    if not c.steps:
        raise HTTPException(400, "Campaign has no sequence steps. Add steps before enrolling leads.")

    first_step = c.steps[0]
    enrolled, skipped = 0, 0

    for lead_id in payload.lead_ids:
        lead = db.get(Lead, lead_id)
        if not lead:
            skipped += 1
            continue
        already = db.query(CampaignLead).filter(
            CampaignLead.campaign_id == campaign_id,
            CampaignLead.lead_id == lead_id,
        ).first()
        if already:
            skipped += 1
            continue
        cl = CampaignLead(
            campaign_id=campaign_id,
            lead_id=lead_id,
            current_step=0,
            status=CampaignLeadStatus.active,
            next_send_at=datetime.now(timezone.utc),  # send step 1 immediately when launched
        )
        db.add(cl)
        enrolled += 1

    db.commit()
    return {"enrolled": enrolled, "skipped": skipped}


@router.post("/{campaign_id}/launch")
def launch_campaign(campaign_id: str, db: Session = Depends(get_db)):
    c = db.get(Campaign, campaign_id)
    if not c:
        raise HTTPException(404, "Campaign not found.")
    if not c.steps:
        raise HTTPException(400, "No sequence steps defined.")
    enrolled = db.query(CampaignLead).filter(CampaignLead.campaign_id == campaign_id).count()
    if enrolled == 0:
        raise HTTPException(400, "No leads enrolled.")
    c.status = CampaignStatus.active
    db.commit()
    return {"status": "active", "enrolled": enrolled}


@router.post("/{campaign_id}/pause")
def pause_campaign(campaign_id: str, db: Session = Depends(get_db)):
    c = db.get(Campaign, campaign_id)
    if not c:
        raise HTTPException(404, "Campaign not found.")
    c.status = CampaignStatus.paused
    db.commit()
    return {"status": "paused"}


@router.get("/{campaign_id}/leads", response_model=list[CampaignLeadOut])
def list_campaign_leads(campaign_id: str, db: Session = Depends(get_db)):
    return (
        db.query(CampaignLead)
        .filter(CampaignLead.campaign_id == campaign_id)
        .all()
    )
