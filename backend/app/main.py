import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .core.config import Settings, get_settings
from .core.errors import install_error_handlers
from .database.session import make_engine, make_session_factory
from .middleware.rate_limit import RateLimiter
from .middleware.security_headers import SecurityHeadersMiddleware
from .routes import admin, public
from .services.mail import build_provider

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")


def create_app(settings: Settings | None = None, session_factory=None, email_provider=None) -> FastAPI:
    s = settings or get_settings()
    docs = s.docs_enabled
    app = FastAPI(
        title="ByteNest Website API", version="1.0.0",
        description="Backend for the ByteNest Technologies website: contact enquiries, BizFlow waitlist, community registrations and the admin dashboard. "
                    "BizFlow's own SaaS backend is a separate project.",
        docs_url="/api/docs" if docs else None, redoc_url=None, openapi_url="/api/openapi.json" if docs else None,
    )
    app.state.settings = s
    app.state.session_factory = session_factory or make_session_factory(make_engine(s.database_url))
    app.state.email_provider = email_provider or build_provider(s)
    app.state.limiter = RateLimiter()

    app.add_middleware(SecurityHeadersMiddleware, hsts=s.cookie_secure)
    app.add_middleware(CORSMiddleware, allow_origins=s.cors_list, allow_credentials=True,
                       allow_methods=["GET", "POST", "PATCH", "OPTIONS"], allow_headers=["Content-Type", "X-CSRF-Token"], max_age=600)
    install_error_handlers(app)
    app.include_router(public.router)
    app.include_router(admin.router)
    return app


app = create_app()
