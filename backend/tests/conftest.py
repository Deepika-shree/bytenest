import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.core.security import hash_password
from app.database.session import make_engine, make_session_factory
from app.main import create_app
from app.models import AdminUser, Base
from app.services.mail import EmailProvider, EmailSendError, OutgoingEmail

BUSINESS = "business-inbox@example.com"      # fake addresses only: no real customer data, nothing is ever sent
ADMIN_EMAIL, ADMIN_PASSWORD = "admin@example.com", "correct-horse-battery-staple"


class FakeProvider:
    def __init__(self):
        self.sent: list[OutgoingEmail] = []
        self.fail_for: set[str] = set()      # recipients that should fail
        self.fail_all = False

    def send(self, msg: OutgoingEmail) -> str:
        if self.fail_all or msg.to in self.fail_for:
            raise EmailSendError("simulated provider rejection", transient=False)
        self.sent.append(msg)
        return f"<fake-{len(self.sent)}@example.com>"


def make_settings(**over) -> Settings:
    base = dict(environment="test", database_url="sqlite://", secret_key="t" * 48, cors_origins="http://localhost:5173",
                frontend_url="http://localhost:5173", notify_email=BUSINESS, mail_from_email=BUSINESS, mail_from_name="ByteNest",
                email_provider="console", contact_limit=1000, signup_limit=1000, login_limit=1000, reply_limit=1000)
    base.update(over)
    return Settings(_env_file=None, **base)


@pytest.fixture
def provider() -> FakeProvider:
    return FakeProvider()


@pytest.fixture
def make_client(provider):
    def _make(**over):
        s = make_settings(**over)
        engine = make_engine("sqlite://")
        Base.metadata.create_all(engine)
        factory = make_session_factory(engine)
        with factory() as db:
            db.add(AdminUser(email=ADMIN_EMAIL, password_hash=hash_password(ADMIN_PASSWORD)))
            db.commit()
        app = create_app(s, factory, provider)
        return TestClient(app), factory
    return _make


@pytest.fixture
def client(make_client):
    return make_client()[0]


@pytest.fixture
def admin(client):
    r = client.post("/api/v1/admin/auth/login", json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD})
    assert r.status_code == 200
    client.headers.update({"X-CSRF-Token": client.cookies.get("bn_csrf")})
    return client


VALID = {"name": "Test Person", "email": "Customer@example.com", "organisation": "Test Org", "service": "Web Development",
         "budget": "Not sure yet", "subject": "Need a site", "description": "We need a simple website for our training centre."}


@pytest.fixture
def valid():
    return dict(VALID)
