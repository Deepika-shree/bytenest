import re
import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

# Keep in sync with frontend/src/data.ts (services titles and budgets)
SERVICES = {"Web Development", "Custom Software", "AI and Automation", "UI/UX and Digital Products", "Maintenance and Support", "Not sure yet"}
BUDGETS = {"Not sure yet", "Under ₹10,000", "₹10,000 – ₹25,000", "₹25,000 – ₹50,000", "₹50,000 and above"}
_CTRL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
COMMUNITY_CONSENT_TEXT = "I agree to receive occasional ByteNest community updates by email. I can withdraw consent at any time."


def _clean(v: str) -> str:
    return _CTRL.sub("", v).strip()


class ErrorBody(BaseModel):
    code: str
    message: str
    fields: dict[str, str] | None = None


class ErrorResponse(BaseModel):
    error: ErrorBody


class ContactIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="ignore")
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    organisation: str | None = Field(default=None, max_length=150)
    service: str = Field(max_length=80)
    budget: str = Field(default="Not sure yet", max_length=60)
    subject: str | None = Field(default=None, max_length=150)
    description: str = Field(min_length=20, max_length=5000)
    website: str = Field(default="", max_length=200, description="Honeypot. Must be empty.")

    @field_validator("name", "organisation", "subject", "description", mode="before")
    @classmethod
    def _strip_ctrl(cls, v):
        return _clean(v) if isinstance(v, str) else v

    @field_validator("name", "subject", "organisation")
    @classmethod
    def _single_line(cls, v):
        if v and ("\n" in v or "\r" in v):
            raise ValueError("Must be a single line")
        return v or None

    @field_validator("service")
    @classmethod
    def _service(cls, v):
        if v not in SERVICES:
            raise ValueError("Please choose one of the listed services")
        return v

    @field_validator("budget")
    @classmethod
    def _budget(cls, v):
        if v not in BUDGETS:
            raise ValueError("Please choose one of the listed budget ranges")
        return v


class ContactOut(BaseModel):
    id: uuid.UUID | None = None
    reference: str | None = None
    message: str


class EmailIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="ignore")
    email: EmailStr
    website: str = Field(default="", max_length=200, description="Honeypot. Must be empty.")


class CommunityIn(EmailIn):
    consent: bool = Field(description="Must be true: consent to receive community updates")

    @field_validator("consent")
    @classmethod
    def _need(cls, v):
        if v is not True:
            raise ValueError("Consent is required to join the community mailing list")
        return v


class SignupOut(BaseModel):
    message: str
