import uuid
from datetime import datetime, timezone
from sqlalchemy import String, Boolean, DateTime, Integer, JSON, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base
import enum


class EmailProvider(str, enum.Enum):
    gmail = "gmail"
    smtp = "smtp"


class EmailAccount(Base):
    __tablename__ = "email_accounts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    label: Mapped[str | None] = mapped_column(String(255))  # friendly name
    email_address: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    provider: Mapped[EmailProvider] = mapped_column(SAEnum(EmailProvider))

    # Gmail OAuth2 — stored as JSON {access_token, refresh_token, token_uri, client_id, ...}
    gmail_credentials: Mapped[dict | None] = mapped_column(JSON)

    # SMTP
    smtp_host: Mapped[str | None] = mapped_column(String(255))
    smtp_port: Mapped[int | None] = mapped_column(Integer)
    smtp_username: Mapped[str | None] = mapped_column(String(255))
    smtp_password_enc: Mapped[str | None] = mapped_column(String(512))  # Fernet-encrypted

    # IMAP (for reply polling)
    imap_host: Mapped[str | None] = mapped_column(String(255))
    imap_port: Mapped[int | None] = mapped_column(Integer, default=993)

    daily_limit: Mapped[int] = mapped_column(Integer, default=40)
    sent_today: Mapped[int] = mapped_column(Integer, default=0)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
