import uuid
from datetime import datetime, timezone
from sqlalchemy import String, DateTime, ForeignKey, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
import enum


class EventType(str, enum.Enum):
    sent = "sent"
    opened = "opened"
    clicked = "clicked"
    bounced = "bounced"


class EmailEvent(Base):
    __tablename__ = "email_events"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    campaign_lead_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("campaign_leads.id"), index=True
    )
    event_type: Mapped[EventType] = mapped_column(SAEnum(EventType))
    tracking_token: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    step_number: Mapped[int | None] = mapped_column(default=None)
    link_url: Mapped[str | None] = mapped_column(String(2000))
    occurred_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    campaign_lead: Mapped["CampaignLead"] = relationship(back_populates="email_events")
