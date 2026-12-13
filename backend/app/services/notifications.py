import logging
from uuid import UUID

from sqlalchemy.orm import Session

from ..models import BizflowWaitlist, CommunityMember, ContactEnquiry, EmailLog
from ..models.entities import utcnow
from . import templates
from .mail import EmailProvider, EmailSendError, OutgoingEmail, send_with_retry

log = logging.getLogger("bytenest.notify")


def deliver(db: Session, provider: EmailProvider, settings, *, kind: str, msg: OutgoingEmail,
            enquiry_id: UUID | None = None, attempts: int = 3) -> EmailLog:
    """Sends one email and records the true outcome. Never raises."""
    entry = EmailLog(kind=kind, recipient=msg.to, subject=msg.subject[:200], status="pending", enquiry_id=enquiry_id)
    db.add(entry)
    db.commit()
    try:
        message_id, used = send_with_retry(provider, msg, attempts=attempts)
        entry.status, entry.provider_message_id, entry.attempts, entry.sent_at = "accepted", message_id[:255], used, utcnow()
    except EmailSendError as e:
        entry.status, entry.error, entry.attempts = "failed", str(e)[:250], getattr(e, "attempts", 1)
        log.error("Email %s failed: %s", kind, e)
    except Exception:  # noqa: BLE001
        entry.status, entry.error = "failed", "Unexpected error while sending"
        log.exception("Unexpected failure sending %s email", kind)
    db.commit()
    return entry


def _mail(settings, to, subject, text, html, reply_to=None) -> OutgoingEmail:
    return OutgoingEmail(to=to, subject=subject, text=text, html=html, from_email=settings.mail_from_email,
                         from_name=settings.mail_from_name, reply_to=reply_to)


def _link(settings, path: str) -> str:
    return f"{settings.frontend_url.rstrip('/')}{path}"


def notify_new_enquiry(app, enquiry_id: UUID) -> None:
    """Background task. Uses its own DB session. The enquiry is already stored, so failures here never lose it."""
    s, provider = app.state.settings, app.state.email_provider
    try:
        with app.state.session_factory() as db:
            e = db.get(ContactEnquiry, enquiry_id)
            if not e:
                return
            subj, text, html = templates.enquiry_notification(e, _link(s, f"/admin/enquiries/{e.id}"))
            deliver(db, provider, s, kind="enquiry_notification", enquiry_id=e.id,
                    msg=_mail(s, s.notify_email, subj, text, html, reply_to=e.email))
            if s.send_visitor_ack:
                subj, text, html = templates.visitor_ack(e)
                deliver(db, provider, s, kind="enquiry_ack", enquiry_id=e.id, msg=_mail(s, e.email, subj, text, html), attempts=2)
    except Exception:  # noqa: BLE001
        log.exception("notify_new_enquiry crashed")


def notify_waitlist(app, row_id: UUID) -> None:
    s, provider = app.state.settings, app.state.email_provider
    try:
        with app.state.session_factory() as db:
            r = db.get(BizflowWaitlist, row_id)
            if r:
                subj, text, html = templates.waitlist_notification(r.email, _link(s, "/admin/waitlist"))
                deliver(db, provider, s, kind="waitlist_notification", msg=_mail(s, s.notify_email, subj, text, html, reply_to=r.email))
    except Exception:  # noqa: BLE001
        log.exception("notify_waitlist crashed")


def notify_community(app, row_id: UUID) -> None:
    s, provider = app.state.settings, app.state.email_provider
    try:
        with app.state.session_factory() as db:
            r = db.get(CommunityMember, row_id)
            if r:
                subj, text, html = templates.community_notification(r.email, _link(s, "/admin/community"))
                deliver(db, provider, s, kind="community_notification", msg=_mail(s, s.notify_email, subj, text, html, reply_to=r.email))
    except Exception:  # noqa: BLE001
        log.exception("notify_community crashed")
