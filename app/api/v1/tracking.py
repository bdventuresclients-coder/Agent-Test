"""Open pixel and click redirect endpoints — no auth required."""
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, Query
from fastapi.responses import RedirectResponse, Response
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.email_event import EmailEvent, EventType

router = APIRouter(tags=["Tracking"])

# 1x1 transparent GIF
_PIXEL = (
    b"\x47\x49\x46\x38\x39\x61\x01\x00\x01\x00\x80\x00\x00\xff\xff\xff"
    b"\x00\x00\x00\x21\xf9\x04\x00\x00\x00\x00\x00\x2c\x00\x00\x00\x00"
    b"\x01\x00\x01\x00\x00\x02\x02\x44\x01\x00\x3b"
)


@router.get("/track/open/{token}")
def track_open(token: str, db: Session = Depends(get_db)):
    event = db.query(EmailEvent).filter(
        EmailEvent.tracking_token == token,
        EmailEvent.event_type == EventType.sent,
    ).first()
    if event:
        # Create opened event (idempotent — only record first open)
        already = db.query(EmailEvent).filter(
            EmailEvent.campaign_lead_id == event.campaign_lead_id,
            EmailEvent.event_type == EventType.opened,
            EmailEvent.step_number == event.step_number,
        ).first()
        if not already:
            opened = EmailEvent(
                campaign_lead_id=event.campaign_lead_id,
                event_type=EventType.opened,
                tracking_token=f"open_{token}",
                step_number=event.step_number,
            )
            db.add(opened)
            db.commit()

    return Response(content=_PIXEL, media_type="image/gif")


@router.get("/track/click/{token}")
def track_click(token: str, url: str = Query(...), db: Session = Depends(get_db)):
    event = db.query(EmailEvent).filter(
        EmailEvent.tracking_token == token,
    ).first()
    if event and event.event_type != EventType.clicked:
        event.event_type = EventType.clicked
        event.occurred_at = datetime.now(timezone.utc)
        db.commit()

    return RedirectResponse(url, status_code=302)
