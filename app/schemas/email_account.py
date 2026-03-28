from pydantic import BaseModel, EmailStr
from datetime import datetime
from app.models.email_account import EmailProvider


class SMTPAccountCreate(BaseModel):
    label: str | None = None
    email_address: EmailStr
    smtp_host: str
    smtp_port: int = 587
    smtp_username: str
    smtp_password: str  # plain — will be encrypted on save
    imap_host: str | None = None
    imap_port: int = 993
    daily_limit: int = 40


class EmailAccountOut(BaseModel):
    id: str
    label: str | None
    email_address: str
    provider: EmailProvider
    smtp_host: str | None
    smtp_port: int | None
    imap_host: str | None
    imap_port: int | None
    daily_limit: int
    sent_today: int
    active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class UpdateDailyLimit(BaseModel):
    daily_limit: int
