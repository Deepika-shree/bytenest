import hashlib
import secrets
from datetime import timedelta

from fastapi import APIRouter, BackgroundTasks, Depends, Request
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..core.errors import APIError
from ..core.security import hash_ip
from ..middleware.rate_limit import rate_limit
from ..models import BizflowWaitlist, CommunityMember, ContactEnquiry, EmailMessage
from ..models.entities import utcnow
from ..schemas.public import COMMUNITY_CONSENT_TEXT, CommunityIn, ContactIn, ContactOut, EmailIn, ErrorResponse, SignupOut
from ..services.notifications import notify_community, notify_new_enquiry, notify_waitlist
from .deps import get_db

router = APIRouter(prefix="/api/v1", tags=["public"])
ERR = {409: {"model": ErrorResponse}, 422: {"model": ErrorResponse}, 429: {"model": ErrorResponse}}


def _ip_hash(request: Request) -> str:
    return hash_ip(request.app.state.settings.secret_key, request.client.host if request.client else "unknown")


@router.post("/contact", response_model=ContactOut, status_code=201, responses=ERR,
             dependencies=[Depends(rate_limit("contact", "contact_limit", "contact_window"))],
             summary="Submit a project enquiry")
def create_contact(payload: ContactIn, request: Request, background: BackgroundTasks, db: Session = Depends(get_db)):
    if payload.website:  # honeypot: pretend success, store nothing
        return ContactOut(message="Thank you. Your enquiry has been received.")
    s = request.app.state.settings
    email = payload.email.lower()
    digest = hashlib.sha256(f"{email}|{' '.join(payload.description.lower().split())}".encode()).hexdigest()
    cutoff = utcnow() - timedelta(hours=s.duplicate_window_hours)
    if db.scalar(select(ContactEnquiry.id).where(ContactEnquiry.content_hash == digest, ContactEnquiry.created_at >= cutoff)):
        raise APIError(409, "duplicate", "We already received this enquiry. We will reply to you soon.")
    subject = payload.subject or f"Project enquiry: {payload.service}"
    enquiry = ContactEnquiry(
        reference="BN-" + secrets.token_hex(5).upper(), name=payload.name, email=email, organisation=payload.organisation,
        service=payload.service, budget=payload.budget, subject=subject, description=payload.description,
        content_hash=digest, ip_hash=_ip_hash(request), status="new",
    )
    enquiry.messages.append(EmailMessage(
        direction="inbound", sender_email=email, recipient_email=s.notify_email, subject=subject[:200],
        message_body=payload.description, delivery_status="received"))
    db.add(enquiry)
    db.commit()
    background.add_task(notify_new_enquiry, request.app, enquiry.id)
    return ContactOut(id=enquiry.id, reference=enquiry.reference, message="Thank you. Your enquiry has been received.")


@router.post("/waitlist/bizflow", response_model=SignupOut, status_code=201, responses=ERR,
             dependencies=[Depends(rate_limit("signup", "signup_limit", "signup_window"))],
             summary="Join the BizFlow early-access waitlist")
def join_waitlist(payload: EmailIn, request: Request, background: BackgroundTasks, db: Session = Depends(get_db)):
    if payload.website:
        return SignupOut(message="You are on the BizFlow early-access list.")
    email = payload.email.lower()
    if db.scalar(select(BizflowWaitlist.id).where(BizflowWaitlist.email == email)):
        raise APIError(409, "duplicate", "This email is already on the BizFlow waitlist.")
    row = BizflowWaitlist(email=email, ip_hash=_ip_hash(request))
    db.add(row)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise APIError(409, "duplicate", "This email is already on the BizFlow waitlist.")
    background.add_task(notify_waitlist, request.app, row.id)
    return SignupOut(message="You are on the BizFlow early-access list. BizFlow is still in development.")


@router.post("/community/join", response_model=SignupOut, status_code=201, responses=ERR,
             dependencies=[Depends(rate_limit("signup", "signup_limit", "signup_window"))],
             summary="Join the ByteNest community list (consent required)")
def join_community(payload: CommunityIn, request: Request, background: BackgroundTasks, db: Session = Depends(get_db)):
    if payload.website:
        return SignupOut(message="Thank you for joining the ByteNest community list.")
    email = payload.email.lower()
    if db.scalar(select(CommunityMember.id).where(CommunityMember.email == email)):
        raise APIError(409, "duplicate", "This email is already registered for the community.")
    row = CommunityMember(email=email, consent_updates=True, consent_text=COMMUNITY_CONSENT_TEXT, ip_hash=_ip_hash(request))
    db.add(row)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise APIError(409, "duplicate", "This email is already registered for the community.")
    background.add_task(notify_community, request.app, row.id)
    return SignupOut(message="Thank you for joining the ByteNest community list.")


@router.get("/health", include_in_schema=False)
def health():
    return {"status": "ok"}
