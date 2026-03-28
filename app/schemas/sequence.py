from pydantic import BaseModel


class SequenceStepCreate(BaseModel):
    step_number: int
    day_offset: int = 0
    subject: str
    body_html: str


class SequenceStepUpdate(BaseModel):
    day_offset: int | None = None
    subject: str | None = None
    body_html: str | None = None


class SequenceStepOut(BaseModel):
    id: str
    campaign_id: str
    step_number: int
    day_offset: int
    subject: str
    body_html: str

    model_config = {"from_attributes": True}
