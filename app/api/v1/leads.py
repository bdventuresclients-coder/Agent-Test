from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.lead import Lead
from app.schemas.lead import LeadCreate, LeadOut, LeadUpdate, ApolloImportRequest
from app.services.scraping.apollo_client import search_people
from app.services.scraping.email_verifier import verify_email
from app.config import get_settings

router = APIRouter(prefix="/leads", tags=["Leads"])


@router.get("", response_model=list[LeadOut])
def list_leads(
    search: str | None = Query(None),
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
):
    q = db.query(Lead)
    if search:
        like = f"%{search}%"
        q = q.filter(
            Lead.email.ilike(like)
            | Lead.first_name.ilike(like)
            | Lead.last_name.ilike(like)
            | Lead.company.ilike(like)
        )
    return q.order_by(Lead.created_at.desc()).offset(skip).limit(limit).all()


@router.post("", response_model=LeadOut, status_code=201)
def create_lead(payload: LeadCreate, db: Session = Depends(get_db)):
    existing = db.query(Lead).filter(Lead.email == payload.email).first()
    if existing:
        raise HTTPException(400, "Lead with this email already exists.")
    lead = Lead(**payload.model_dump())
    db.add(lead)
    db.commit()
    db.refresh(lead)
    return lead


@router.get("/{lead_id}", response_model=LeadOut)
def get_lead(lead_id: str, db: Session = Depends(get_db)):
    lead = db.get(Lead, lead_id)
    if not lead:
        raise HTTPException(404, "Lead not found.")
    return lead


@router.put("/{lead_id}", response_model=LeadOut)
def update_lead(lead_id: str, payload: LeadUpdate, db: Session = Depends(get_db)):
    lead = db.get(Lead, lead_id)
    if not lead:
        raise HTTPException(404, "Lead not found.")
    for field, value in payload.model_dump(exclude_none=True).items():
        setattr(lead, field, value)
    db.commit()
    db.refresh(lead)
    return lead


@router.delete("/{lead_id}", status_code=204)
def delete_lead(lead_id: str, db: Session = Depends(get_db)):
    lead = db.get(Lead, lead_id)
    if not lead:
        raise HTTPException(404, "Lead not found.")
    db.delete(lead)
    db.commit()


@router.post("/import/apollo", status_code=201)
async def import_from_apollo(payload: ApolloImportRequest, db: Session = Depends(get_db)):
    settings = get_settings()
    if not settings.apollo_api_key:
        raise HTTPException(400, "Apollo API key not configured.")

    people = await search_people(
        titles=payload.titles,
        industries=payload.industries,
        locations=payload.locations,
        company_sizes=payload.company_sizes,
        keywords=payload.keywords,
        limit=payload.limit,
    )

    created, skipped, no_email = 0, 0, 0
    for person in people:
        email = person.get("email")
        if not email:
            no_email += 1
            continue

        existing = db.query(Lead).filter(
            (Lead.email == email) | (Lead.apollo_id == person.get("apollo_id"))
        ).first()
        if existing:
            skipped += 1
            continue

        verified = verify_email(email)
        lead = Lead(
            **{k: v for k, v in person.items() if v is not None},
            verified=verified,
        )
        db.add(lead)
        created += 1

    db.commit()
    return {"created": created, "skipped": skipped, "no_email": no_email}
