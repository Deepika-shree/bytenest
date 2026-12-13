from sqlalchemy import select

from app.models import BizflowWaitlist, CommunityMember, ContactEnquiry, EmailLog
from .conftest import BUSINESS


def test_valid_contact_is_stored_and_notifies_inbox(make_client, provider, valid):
    client, factory = make_client()
    r = client.post("/api/v1/contact", json=valid)
    assert r.status_code == 201
    body = r.json()
    assert body["reference"].startswith("BN-") and body["id"]
    with factory() as db:
        e = db.scalar(select(ContactEnquiry))
        assert e.status == "new" and e.email == "customer@example.com" and e.created_at is not None
        assert len(e.messages) == 1 and e.messages[0].direction == "inbound"
        logs = db.scalars(select(EmailLog)).all()
        assert {l.kind for l in logs} == {"enquiry_notification", "enquiry_ack"} and all(l.status == "accepted" for l in logs)
    notif = next(m for m in provider.sent if m.to == BUSINESS)
    assert notif.from_email == BUSINESS and notif.reply_to == "customer@example.com"
    assert f"/admin/enquiries/{body['id']}" in notif.text and f"/admin/enquiries/{body['id']}" in notif.html
    assert any(m.to == "customer@example.com" and m.reply_to is None for m in provider.sent)


def test_invalid_email_rejected(client, valid):
    valid["email"] = "not-an-email"
    r = client.post("/api/v1/contact", json=valid)
    assert r.status_code == 422 and "email" in r.json()["error"]["fields"]
    assert "not-an-email" not in r.text


def test_missing_required_fields(client):
    r = client.post("/api/v1/contact", json={})
    assert r.status_code == 422
    assert {"name", "email", "service", "description"} <= set(r.json()["error"]["fields"])


def test_unknown_service_rejected(client, valid):
    valid["service"] = "Something else"
    assert client.post("/api/v1/contact", json=valid).status_code == 422


def test_honeypot_is_silently_ignored(make_client, provider, valid):
    client, factory = make_client()
    valid["website"] = "http://spam.invalid"
    assert client.post("/api/v1/contact", json=valid).status_code == 201
    with factory() as db:
        assert db.scalar(select(ContactEnquiry)) is None
    assert provider.sent == []


def test_repeated_identical_submission_blocked(client, valid):
    assert client.post("/api/v1/contact", json=valid).status_code == 201
    r = client.post("/api/v1/contact", json=valid)
    assert r.status_code == 409 and r.json()["error"]["code"] == "duplicate"


def test_contact_rate_limit(make_client, valid):
    client, _ = make_client(contact_limit=2, contact_window=3600)
    codes = []
    for i in range(4):
        valid["description"] = f"Distinct enquiry number {i} with enough text."
        codes.append(client.post("/api/v1/contact", json=valid).status_code)
    assert codes == [201, 201, 429, 429]


def test_email_failure_does_not_lose_enquiry(make_client, provider, valid):
    provider.fail_all = True
    client, factory = make_client()
    assert client.post("/api/v1/contact", json=valid).status_code == 201
    with factory() as db:
        assert db.scalar(select(ContactEnquiry)) is not None
        logs = db.scalars(select(EmailLog)).all()
        assert logs and all(l.status == "failed" and l.error for l in logs)


def test_waitlist_and_duplicate(make_client, provider):
    client, factory = make_client()
    assert client.post("/api/v1/waitlist/bizflow", json={"email": "Person@example.com"}).status_code == 201
    r = client.post("/api/v1/waitlist/bizflow", json={"email": "person@example.com"})
    assert r.status_code == 409 and r.json()["error"]["code"] == "duplicate"
    with factory() as db:
        assert len(db.scalars(select(BizflowWaitlist)).all()) == 1
    assert [m.to for m in provider.sent] == [BUSINESS]
    assert client.post("/api/v1/waitlist/bizflow", json={"email": "bad"}).status_code == 422


def test_community_requires_consent_and_blocks_duplicates(make_client, provider):
    client, factory = make_client()
    assert client.post("/api/v1/community/join", json={"email": "dev@example.com", "consent": False}).status_code == 422
    assert client.post("/api/v1/community/join", json={"email": "dev@example.com"}).status_code == 422
    assert client.post("/api/v1/community/join", json={"email": "dev@example.com", "consent": True}).status_code == 201
    assert client.post("/api/v1/community/join", json={"email": "DEV@example.com", "consent": True}).status_code == 409
    with factory() as db:
        row = db.scalar(select(CommunityMember))
        assert row.consent_updates is True and row.consented_at is not None
    assert all(m.to == BUSINESS for m in provider.sent)  # nothing is sent to the member


def test_internal_errors_are_not_exposed(make_client, valid, monkeypatch):
    client, _ = make_client()
    client = type(client)(client.app, raise_server_exceptions=False)
    import app.routes.public as pub
    monkeypatch.setattr(pub, "_ip_hash", lambda r: 1 / 0)
    r = client.post("/api/v1/contact", json=valid)
    assert r.status_code == 500 and "division" not in r.text and r.json()["error"]["code"] == "server_error"
