from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.campaign import Campaign
from app.models.sequence import SequenceStep
from app.schemas.sequence import SequenceStepCreate, SequenceStepOut, SequenceStepUpdate

router = APIRouter(prefix="/sequences", tags=["Sequences"])


@router.get("/{campaign_id}", response_model=list[SequenceStepOut])
def get_steps(campaign_id: str, db: Session = Depends(get_db)):
    c = db.get(Campaign, campaign_id)
    if not c:
        raise HTTPException(404, "Campaign not found.")
    return c.steps


@router.post("/{campaign_id}/steps", response_model=SequenceStepOut, status_code=201)
def add_step(campaign_id: str, payload: SequenceStepCreate, db: Session = Depends(get_db)):
    c = db.get(Campaign, campaign_id)
    if not c:
        raise HTTPException(404, "Campaign not found.")

    # Check for duplicate step number
    existing = next((s for s in c.steps if s.step_number == payload.step_number), None)
    if existing:
        raise HTTPException(400, f"Step {payload.step_number} already exists.")

    step = SequenceStep(campaign_id=campaign_id, **payload.model_dump())
    db.add(step)
    db.commit()
    db.refresh(step)
    return step


@router.put("/steps/{step_id}", response_model=SequenceStepOut)
def update_step(step_id: str, payload: SequenceStepUpdate, db: Session = Depends(get_db)):
    step = db.get(SequenceStep, step_id)
    if not step:
        raise HTTPException(404, "Step not found.")
    for field, value in payload.model_dump(exclude_none=True).items():
        setattr(step, field, value)
    db.commit()
    db.refresh(step)
    return step


@router.delete("/steps/{step_id}", status_code=204)
def delete_step(step_id: str, db: Session = Depends(get_db)):
    step = db.get(SequenceStep, step_id)
    if not step:
        raise HTTPException(404, "Step not found.")
    db.delete(step)
    db.commit()
