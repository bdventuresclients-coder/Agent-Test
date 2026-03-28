import uuid
from datetime import datetime, timezone
from sqlalchemy import String, DateTime, ForeignKey, Text, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
import enum


class ReplyIntent(str, enum.Enum):
    interested = "interested"
    not_interested = "not_interested"
    question = "question"
    ooo = "ooo"
    unsubscribe = "unsubscribe"
    other = "other"


class DraftStatus(str, enum.Enum):
    pending_review = "pending_review"
    approved = "approved"
    rejected = "rejected"
    sent = "sent"


class InboundReply(Base):
    __tablename__ = "inbound_replies"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    campaign_lead_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("campaign_leads.id"), index=True
    )
    message_id: Mapped[str | None] = mapped_column(String(500), unique=True)  # IMAP Message-ID
    from_email: Mapped[str | None] = mapped_column(String(255))
    subject: Mapped[str | None] = mapped_column(String(500))
    raw_body: Mapped[str | None] = mapped_column(Text)
    received_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    intent: Mapped[ReplyIntent | None] = mapped_column(SAEnum(ReplyIntent))
    intent_confidence: Mapped[str | None] = mapped_column(String(20))
    intent_summary: Mapped[str | None] = mapped_column(Text)
    ai_draft: Mapped[str | None] = mapped_column(Text)
    draft_status: Mapped[DraftStatus] = mapped_column(
        SAEnum(DraftStatus), default=DraftStatus.pending_review
    )
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    campaign_lead: Mapped["CampaignLead"] = relationship(back_populates="replies")
