import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, CheckConstraint, DateTime, ForeignKey, Index, String, Text, UniqueConstraint, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

ENQUIRY_STATUSES = ("new", "in_progress", "replied", "closed")
# delivered / bounced are only set if a provider webhook is added later (not implemented in this delivery)
DELIVERY_STATUSES = ("received", "sending", "accepted", "delivered", "bounced", "failed")
EMAIL_LOG_STATUSES = ("pending", "accepted", "failed")


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _ts(**kw):
    return mapped_column(DateTime(timezone=True), default=utcnow, server_default=func.now(), nullable=False, **kw)


class AdminUser(Base):
    __tablename__ = "admin_users"
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    email: Mapped[str] = mapped_column(String(254), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = _ts()
    last_login_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class ContactEnquiry(Base):
    __tablename__ = "contact_enquiries"
    __table_args__ = (
        CheckConstraint("status in ('new','in_progress','replied','closed')", name="status_valid"),
        Index("ix_contact_enquiries_created_at", "created_at"),
        Index("ix_contact_enquiries_status", "status"),
        Index("ix_contact_enquiries_email", "email"),
        Index("ix_contact_enquiries_content_hash", "content_hash"),
    )
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    reference: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(254), nullable=False)
    organisation: Mapped[str | None] = mapped_column(String(150))
    service: Mapped[str] = mapped_column(String(80), nullable=False)
    budget: Mapped[str] = mapped_column(String(60), nullable=False)
    subject: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="new", server_default="new", nullable=False)
    content_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    ip_hash: Mapped[str | None] = mapped_column(String(64))
    created_at: Mapped[datetime] = _ts()
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, server_default=func.now(), nullable=False)
    messages: Mapped[list["EmailMessage"]] = relationship(back_populates="enquiry", order_by="EmailMessage.created_at", cascade="all, delete-orphan")


class BizflowWaitlist(Base):
    __tablename__ = "bizflow_waitlist"
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    email: Mapped[str] = mapped_column(String(254), unique=True, nullable=False)
    ip_hash: Mapped[str | None] = mapped_column(String(64))
    created_at: Mapped[datetime] = _ts()


class CommunityMember(Base):
    __tablename__ = "community_members"
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    email: Mapped[str] = mapped_column(String(254), unique=True, nullable=False)
    consent_updates: Mapped[bool] = mapped_column(Boolean, nullable=False)
    consent_text: Mapped[str] = mapped_column(String(300), nullable=False)
    consented_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    ip_hash: Mapped[str | None] = mapped_column(String(64))
    created_at: Mapped[datetime] = _ts()


class EmailMessage(Base):
    """Conversation history for an enquiry (the original submission is stored as 'inbound')."""
    __tablename__ = "email_messages"
    __table_args__ = (
        UniqueConstraint("enquiry_id", "idempotency_key", name="uq_email_messages_enquiry_idem"),
        CheckConstraint("direction in ('inbound','outbound')", name="direction_valid"),
        CheckConstraint("delivery_status in ('received','sending','accepted','delivered','bounced','failed')", name="delivery_valid"),
        Index("ix_email_messages_enquiry_id", "enquiry_id"),
    )
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    enquiry_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("contact_enquiries.id", ondelete="CASCADE"), nullable=False)
    direction: Mapped[str] = mapped_column(String(10), nullable=False)
    sender_email: Mapped[str] = mapped_column(String(254), nullable=False)
    recipient_email: Mapped[str] = mapped_column(String(254), nullable=False)
    subject: Mapped[str] = mapped_column(String(200), nullable=False)
    message_body: Mapped[str] = mapped_column(Text, nullable=False)
    provider_message_id: Mapped[str | None] = mapped_column(String(255))
    delivery_status: Mapped[str] = mapped_column(String(20), nullable=False)
    error_detail: Mapped[str | None] = mapped_column(String(255))
    idempotency_key: Mapped[str | None] = mapped_column(String(64))
    sent_by_admin_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("admin_users.id", ondelete="SET NULL"))
    created_at: Mapped[datetime] = _ts()
    sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    enquiry: Mapped[ContactEnquiry] = relationship(back_populates="messages")


class EmailLog(Base):
    """Every email the system attempts to send (notifications, acknowledgements, replies). No bodies, no secrets."""
    __tablename__ = "email_logs"
    __table_args__ = (
        CheckConstraint("status in ('pending','accepted','failed')", name="status_valid"),
        Index("ix_email_logs_created_at", "created_at"),
        Index("ix_email_logs_enquiry_id", "enquiry_id"),
    )
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    kind: Mapped[str] = mapped_column(String(40), nullable=False)
    recipient: Mapped[str] = mapped_column(String(254), nullable=False)
    subject: Mapped[str] = mapped_column(String(200), nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="pending", nullable=False)
    error: Mapped[str | None] = mapped_column(String(255))
    provider_message_id: Mapped[str | None] = mapped_column(String(255))
    enquiry_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("contact_enquiries.id", ondelete="SET NULL"))
    attempts: Mapped[int] = mapped_column(default=0, nullable=False)
    created_at: Mapped[datetime] = _ts()
    sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
