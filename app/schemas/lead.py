from pydantic import BaseModel, EmailStr, field_validator
from typing import Any
from datetime import datetime


class LeadBase(BaseModel):
    first_name: str | None = None
    last_name: str | None = None
    email: EmailStr
    company: str | None = None
    title: str | None = None
    linkedin_url: str | None = None
    phone: str | None = None
    location: str | None = None
    industry: str | None = None
    notes: str | None = None
    custom_fields: dict[str, Any] | None = None


class LeadCreate(LeadBase):
    pass


class LeadUpdate(BaseModel):
    first_name: str | None = None
    last_name: str | None = None
    company: str | None = None
    title: str | None = None
    linkedin_url: str | None = None
    phone: str | None = None
    notes: str | None = None
    custom_fields: dict[str, Any] | None = None


class LeadOut(LeadBase):
    id: str
    apollo_id: str | None = None
    verified: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class ApolloImportRequest(BaseModel):
    titles: list[str] = []
    industries: list[str] = []
    locations: list[str] = []
    company_sizes: list[str] = []  # e.g. ["1,10", "11,50"]
    keywords: list[str] = []
    limit: int = 50

    @field_validator("limit")
    @classmethod
    def cap_limit(cls, v: int) -> int:
        return min(v, 200)
