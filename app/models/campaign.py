import uuid
from datetime import datetime, timezone
from sqlalchemy import String, Boolean, DateTime, ForeignKey, Integer, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
import enum


class CampaignStatus(str, enum.Enum):
    draft = "draft"
    active = "active"
    paused = "paused"
    completed = "completed"


class CampaignLeadStatus(str, enum.Enum):
    active = "active"
    replied = "replied"
    unsubscribed = "unsubscribed"
    bounced = "bounced"
    completed = "completed"


class Campaign(Base):
    __tablename__ = "campaigns"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name: Mapped[str] = mapped_column(String(255))
    status: Mapped[CampaignStatus] = mapped_column(
        SAEnum(CampaignStatus), default=CampaignStatus.draft
    )
    from_name: Mapped[str | None] = mapped_column(String(255))
    reply_to: Mapped[str | None] = mapped_column(String(255))
    calendly_link: Mapped[str | None] = mapped_column(String(500))
    ai_personalization: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    steps: Mapped[list["SequenceStep"]] = relationship(
        back_populates="campaign", order_by="SequenceStep.step_number", cascade="all, delete-orphan"
    )
    campaign_leads: Mapped[list["CampaignLead"]] = relationship(
        back_populates="campaign", cascade="all, delete-orphan"
    )


class CampaignLead(Base):
    __tablename__ = "campaign_leads"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    campaign_id: Mapped[str] = mapped_column(String(36), ForeignKey("campaigns.id"), index=True)
    lead_id: Mapped[str] = mapped_column(String(36), ForeignKey("leads.id"), index=True)
    current_step: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[CampaignLeadStatus] = mapped_column(
        SAEnum(CampaignLeadStatus), default=CampaignLeadStatus.active
    )
    next_send_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    enrolled_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    campaign: Mapped["Campaign"] = relationship(back_populates="campaign_leads")
    lead: Mapped["Lead"] = relationship(back_populates="campaign_leads")
    email_events: Mapped[list["EmailEvent"]] = relationship(
        back_populates="campaign_lead", cascade="all, delete-orphan"
    )
    replies: Mapped[list["InboundReply"]] = relationship(
        back_populates="campaign_lead", cascade="all, delete-orphan"
    )
