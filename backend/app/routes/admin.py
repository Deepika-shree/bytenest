import csv
import io
import uuid

from fastapi import APIRouter, Depends, Query, Request, Response
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, selectinload

from ..core.errors import APIError
from ..core.security import create_session_token, decode_session_token, new_csrf_token, verify_password
from ..middleware.rate_limit import rate_limit
from ..models import AdminUser, BizflowWaitlist, CommunityMember, ContactEnquiry
from ..models.entities import utcnow
from ..schemas.admin import (AdminMe, CommunityItem, EnquiryDetail, EnquiryListItem, EnquiryPage, ListPage, LoginIn,
                             MessageOut, ReplyIn, StatusIn, WaitlistItem)
from ..schemas.public import ErrorResponse
from ..services.replies import send_reply
from .deps import COOKIE, CSRF_COOKIE, current_admin, get_db

router = APIRouter(prefix="/api/v1/admin", tags=["admin"])
AUTH = {401: {"model": ErrorResponse}, 403: {"model": ErrorResponse}}


def _set_cookies(resp: Response, s, token: str, csrf: str) -> None:
    common = dict(max_age=s.access_token_minutes * 60, secure=s.cookie_secure, samesite=s.cookie_samesite, domain=s.cookie_domain, path="/")
    resp.set_cookie(COOKIE, token, httponly=True, **common)
    resp.set_cookie(CSRF_COOKIE, csrf, httponly=False, **common)  # readable by the SPA; verified against the signed token


@router.post("/auth/login", response_model=AdminMe, responses={401: {"model": ErrorResponse}, 429: {"model": ErrorResponse}},
             dependencies=[Depends(rate_limit("login", "login_limit", "login_window"))], summary="Admin sign-in (sets HttpOnly session cookie)")
def login(payload: LoginIn, request: Request, response: Response, db: Session = Depends(get_db)):
    s = request.app.state.settings
    admin = db.scalar(select(AdminUser).where(AdminUser.email == payload.email.lower()))
    ok = verify_password(payload.password, admin.password_hash if admin else None)
    if not (ok and admin and admin.is_active):
        raise APIError(401, "invalid_credentials", "Incorrect email or password.")
    admin.last_login_at = utcnow()
    db.commit()
    csrf = new_csrf_token()
    _set_cookies(response, s, create_session_token(s.secret_key, str(admin.id), csrf, s.access_token_minutes), csrf)
    return AdminMe(email=admin.email)


@router.post("/auth/logout", status_code=204, responses=AUTH, summary="Sign out (clears cookies)")
def logout(request: Request, admin: AdminUser = Depends(current_admin)):
    s = request.app.state.settings
    resp = Response(status_code=204)
    for name in (COOKIE, CSRF_COOKIE):
        resp.delete_cookie(name, path="/", domain=s.cookie_domain)
    return resp


@router.get("/auth/me", response_model=AdminMe, responses=AUTH)
def me(admin: AdminUser = Depends(current_admin)):
    return AdminMe(email=admin.email)


def _like(q: str) -> str:
    return "%" + q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"


def _filtered(q: str | None, status: str | None):
    stmt = select(ContactEnquiry)
    if status:
        stmt = stmt.where(ContactEnquiry.status == status)
    if q:
        pat = _like(q.strip())
        stmt = stmt.where(or_(*[c.ilike(pat, escape="\\") for c in (
            ContactEnquiry.name, ContactEnquiry.email, ContactEnquiry.organisation, ContactEnquiry.subject, ContactEnquiry.reference)]))
    return stmt
@router.get("/auth/csrf", responses=AUTH, summary="Get CSRF token for authenticated admin")
def get_csrf(request: Request, admin: AdminUser = Depends(current_admin)):
    s = request.app.state.settings
    token = request.cookies.get(COOKIE)
    claims = decode_session_token(s.secret_key, token) if token else None

    if not claims or not claims.get("csrf"):
        raise APIError(401, "unauthorised", "Please sign in again.")

    return {"csrf_token": claims["csrf"]}

@router.get("/enquiries", response_model=EnquiryPage, responses=AUTH, summary="List and search enquiries")
def list_enquiries(q: str | None = Query(None, max_length=100), status: str | None = Query(None, pattern="^(new|in_progress|replied|closed)$"),
                   page: int = Query(1, ge=1, le=10000), page_size: int = Query(20, ge=1, le=100),
                   db: Session = Depends(get_db), _: AdminUser = Depends(current_admin)):
    base = _filtered(q, status)
    total = db.scalar(select(func.count()).select_from(base.subquery())) or 0
    rows = db.scalars(base.order_by(ContactEnquiry.created_at.desc()).offset((page - 1) * page_size).limit(page_size)).all()
    return EnquiryPage(items=[EnquiryListItem.model_validate(r) for r in rows], total=total, page=page, page_size=page_size)


def _csv_safe(v) -> str:
    v = "" if v is None else str(v)
    return "'" + v if v[:1] in ("=", "+", "-", "@", "\t", "\r") else v


@router.get("/enquiries/export.csv", responses=AUTH, summary="Export enquiries as CSV (respects q and status filters)")
def export_csv(q: str | None = Query(None, max_length=100), status: str | None = Query(None, pattern="^(new|in_progress|replied|closed)$"),
               db: Session = Depends(get_db), _: AdminUser = Depends(current_admin)):
    rows = db.scalars(_filtered(q, status).order_by(ContactEnquiry.created_at.desc())).all()
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["reference", "created_at", "name", "email", "organisation", "service", "budget", "subject", "status", "description"])
    for r in rows:
        w.writerow([_csv_safe(x) for x in (r.reference, r.created_at.isoformat(), r.name, r.email, r.organisation, r.service, r.budget, r.subject, r.status, r.description)])
    return Response(buf.getvalue(), media_type="text/csv; charset=utf-8",
                    headers={"Content-Disposition": 'attachment; filename="bytenest-enquiries.csv"'})


def _get_enquiry(db: Session, enquiry_id: uuid.UUID) -> ContactEnquiry:
    e = db.scalar(select(ContactEnquiry).options(selectinload(ContactEnquiry.messages)).where(ContactEnquiry.id == enquiry_id))
    if not e:
        raise APIError(404, "not_found", "Enquiry not found.")
    return e


@router.get("/enquiries/{enquiry_id}", response_model=EnquiryDetail, responses=AUTH, summary="Enquiry with full conversation history")
def get_enquiry(enquiry_id: uuid.UUID, db: Session = Depends(get_db), _: AdminUser = Depends(current_admin)):
    return EnquiryDetail.model_validate(_get_enquiry(db, enquiry_id))


@router.patch("/enquiries/{enquiry_id}/status", response_model=EnquiryDetail, responses=AUTH, summary="Update enquiry status")
def update_status(enquiry_id: uuid.UUID, payload: StatusIn, db: Session = Depends(get_db), _: AdminUser = Depends(current_admin)):
    e = _get_enquiry(db, enquiry_id)
    e.status = payload.status
    db.commit()
    return EnquiryDetail.model_validate(_get_enquiry(db, enquiry_id))


@router.post("/enquiries/{enquiry_id}/reply", response_model=MessageOut, responses={**AUTH, 429: {"model": ErrorResponse}},
             dependencies=[Depends(rate_limit("reply", "reply_limit", "reply_window"))],
             summary="Reply to the customer by email (From: ByteNest address, To: customer)")
def reply(enquiry_id: uuid.UUID, payload: ReplyIn, request: Request, response: Response, db: Session = Depends(get_db),
          admin: AdminUser = Depends(current_admin)):
    e = _get_enquiry(db, enquiry_id)
    msg, duplicate = send_reply(db, request.app.state.email_provider, request.app.state.settings, e, admin, payload.body, payload.idempotency_key)
    response.status_code = 200 if duplicate else 201
    return MessageOut.model_validate(msg)


def _paged(db: Session, model, item_schema, page: int, page_size: int) -> ListPage:
    total = db.scalar(select(func.count()).select_from(model)) or 0
    rows = db.scalars(select(model).order_by(model.created_at.desc()).offset((page - 1) * page_size).limit(page_size)).all()
    return ListPage(items=[item_schema.model_validate(r).model_dump(mode="json") for r in rows], total=total, page=page, page_size=page_size)


@router.get("/waitlist", response_model=ListPage, responses=AUTH, summary="BizFlow waitlist")
def waitlist(page: int = Query(1, ge=1), page_size: int = Query(50, ge=1, le=200), db: Session = Depends(get_db), _: AdminUser = Depends(current_admin)):
    return _paged(db, BizflowWaitlist, WaitlistItem, page, page_size)


@router.get("/community", response_model=ListPage, responses=AUTH, summary="Community registrations")
def community(page: int = Query(1, ge=1), page_size: int = Query(50, ge=1, le=200), db: Session = Depends(get_db), _: AdminUser = Depends(current_admin)):
    return _paged(db, CommunityMember, CommunityItem, page, page_size)
