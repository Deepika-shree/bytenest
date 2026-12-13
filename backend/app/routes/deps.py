import hmac
import uuid
from typing import Iterator

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from ..core.config import Settings
from ..core.errors import APIError
from ..core.security import decode_session_token
from ..models import AdminUser

COOKIE = "bn_session"
CSRF_COOKIE = "bn_csrf"
UNSAFE = {"POST", "PUT", "PATCH", "DELETE"}


def get_db(request: Request) -> Iterator[Session]:
    with request.app.state.session_factory() as db:
        yield db


def get_settings(request: Request) -> Settings:
    return request.app.state.settings


def current_admin(request: Request, db: Session = Depends(get_db)) -> AdminUser:
    s: Settings = request.app.state.settings
    token = request.cookies.get(COOKIE)
    claims = decode_session_token(s.secret_key, token) if token else None
    if not claims:
        raise APIError(401, "unauthorised", "Please sign in.")
    if request.method in UNSAFE:
        origin = request.headers.get("origin")
        if origin and origin.rstrip("/") not in s.cors_list:
            raise APIError(403, "forbidden", "Request blocked.")
        header = request.headers.get("x-csrf-token", "")
        if not header or not hmac.compare_digest(header, claims["csrf"]):
            raise APIError(403, "csrf_failed", "Security check failed. Refresh the page and try again.")
    try:
        admin = db.get(AdminUser, uuid.UUID(claims["sub"]))
    except ValueError:
        admin = None
    if not admin or not admin.is_active:
        raise APIError(401, "unauthorised", "Please sign in.")
    return admin
