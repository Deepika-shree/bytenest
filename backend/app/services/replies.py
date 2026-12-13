import logging

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..models import AdminUser, ContactEnquiry, EmailMessage
from ..models.entities import utcnow
from . import templates
from .mail import EmailProvider
from .notifications import _mail, deliver

log = logging.getLogger("bytenest.reply")


def reply_subject(original: str) -> str:
    return original if original.lower().startswith("re:") else f"Re: {original}"


def send_reply(db: Session, provider: EmailProvider, settings, enquiry: ContactEnquiry, admin: AdminUser,
               body: str, idempotency_key: str) -> tuple[EmailMessage, bool]:
    """Returns (message, duplicate). Sender is always the verified ByteNest address; recipient is the stored customer email."""
    existing = db.scalar(select(EmailMessage).where(EmailMessage.enquiry_id == enquiry.id, EmailMessage.idempotency_key == idempotency_key))
    if existing:
        return existing, True

    msg_row = EmailMessage(
        enquiry_id=enquiry.id, direction="outbound", sender_email=settings.mail_from_email, recipient_email=enquiry.email,
        subject=reply_subject(enquiry.subject)[:200], message_body=body, delivery_status="sending",
        idempotency_key=idempotency_key, sent_by_admin_id=admin.id,
    )
    db.add(msg_row)
    try:
        db.commit()
    except IntegrityError:  # concurrent duplicate click
        db.rollback()
        existing = db.scalar(select(EmailMessage).where(EmailMessage.enquiry_id == enquiry.id, EmailMessage.idempotency_key == idempotency_key))
        if existing:
            return existing, True
        raise

    text, html = templates.reply_email(body)
    entry = deliver(db, provider, settings, kind="reply", enquiry_id=enquiry.id, attempts=2,
                    msg=_mail(settings, enquiry.email, msg_row.subject, text, html))
    if entry.status == "accepted":
        msg_row.delivery_status, msg_row.provider_message_id, msg_row.sent_at = "accepted", entry.provider_message_id, entry.sent_at
        if enquiry.status in ("new", "in_progress"):
            enquiry.status = "replied"
    else:
        msg_row.delivery_status, msg_row.error_detail = "failed", (entry.error or "Send failed")[:255]
    db.commit()
    return msg_row, False
