import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

Status = Literal["new", "in_progress", "replied", "closed"]


class LoginIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=256)


class AdminMe(BaseModel):
    email: str


class MessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    direction: str
    sender_email: str
    recipient_email: str
    subject: str
    message_body: str
    provider_message_id: str | None
    delivery_status: str
    error_detail: str | None
    created_at: datetime
    sent_at: datetime | None


class EnquiryListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    reference: str
    name: str
    email: str
    organisation: str | None
    service: str
    budget: str
    subject: str
    status: str
    created_at: datetime


class EnquiryDetail(EnquiryListItem):
    description: str
    updated_at: datetime
    messages: list[MessageOut]


class EnquiryPage(BaseModel):
    items: list[EnquiryListItem]
    total: int
    page: int
    page_size: int


class StatusIn(BaseModel):
    status: Status


class ReplyIn(BaseModel):
    body: str = Field(min_length=2, max_length=10000)
    idempotency_key: str = Field(min_length=8, max_length=64, pattern=r"^[A-Za-z0-9_-]+$")

    @field_validator("body")
    @classmethod
    def _strip(cls, v):
        v = v.replace("\r\n", "\n").strip()
        if len(v) < 2:
            raise ValueError("Reply cannot be empty")
        return v


class WaitlistItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    email: str
    created_at: datetime


class CommunityItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    email: str
    consent_updates: bool
    consented_at: datetime
    created_at: datetime


class ListPage(BaseModel):
    items: list
    total: int
    page: int
    page_size: int
