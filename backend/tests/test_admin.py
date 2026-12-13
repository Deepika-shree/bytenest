from sqlalchemy import select

from app.models import EmailMessage
from .conftest import ADMIN_EMAIL, ADMIN_PASSWORD, BUSINESS


def _create(client, valid, **over):
    valid = {**valid, **over}
    return client.post("/api/v1/contact", json=valid).json()


def test_login_success_sets_secure_cookie_flags(client):
    r = client.post("/api/v1/admin/auth/login", json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD})
    assert r.status_code == 200 and r.json() == {"email": ADMIN_EMAIL}
    sc = [h for h in r.headers.get_list("set-cookie") if h.startswith("bn_session")][0].lower()
    assert "httponly" in sc and "samesite=lax" in sc


def test_login_invalid_credentials(client):
    for creds in ({"email": ADMIN_EMAIL, "password": "wrong-password-123"}, {"email": "nobody@example.com", "password": ADMIN_PASSWORD}):
        r = client.post("/api/v1/admin/auth/login", json=creds)
        assert r.status_code == 401 and r.json()["error"]["code"] == "invalid_credentials"


def test_login_rate_limited(make_client):
    client, _ = make_client(login_limit=3, login_window=300)
    codes = [client.post("/api/v1/admin/auth/login", json={"email": ADMIN_EMAIL, "password": "wrong-password-123"}).status_code for _ in range(5)]
    assert codes == [401, 401, 401, 429, 429]


def test_admin_endpoints_require_authentication(client, valid):
    e = _create(client, valid)
    eid = e["id"]
    for method, url, kw in [("get", "/api/v1/admin/enquiries", {}), ("get", f"/api/v1/admin/enquiries/{eid}", {}),
                            ("get", "/api/v1/admin/enquiries/export.csv", {}), ("get", "/api/v1/admin/waitlist", {}),
                            ("get", "/api/v1/admin/community", {}), ("get", "/api/v1/admin/auth/me", {}),
                            ("patch", f"/api/v1/admin/enquiries/{eid}/status", {"json": {"status": "closed"}}),
                            ("post", f"/api/v1/admin/enquiries/{eid}/reply", {"json": {"body": "Hello there", "idempotency_key": "abcdefgh12"}})]:
        assert getattr(client, method)(url, **kw).status_code == 401, url


def test_csrf_required_for_state_changes(client, valid):
    eid = _create(client, valid)["id"]
    client.post("/api/v1/admin/auth/login", json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD})
    r = client.patch(f"/api/v1/admin/enquiries/{eid}/status", json={"status": "closed"})
    assert r.status_code == 403 and r.json()["error"]["code"] == "csrf_failed"


def test_list_search_filter_and_detail(admin, valid):
    a = _create(admin, valid)
    _create(admin, valid, name="Other Name", email="other@example.com", description="A different enquiry with enough characters.")
    r = admin.get("/api/v1/admin/enquiries")
    assert r.status_code == 200 and r.json()["total"] == 2
    assert admin.get("/api/v1/admin/enquiries", params={"q": "other"}).json()["total"] == 1
    assert admin.get("/api/v1/admin/enquiries", params={"q": "%"}).json()["total"] == 0   # wildcard is escaped
    assert admin.get("/api/v1/admin/enquiries", params={"status": "closed"}).json()["total"] == 0
    d = admin.get(f"/api/v1/admin/enquiries/{a['id']}").json()
    assert d["email"] == "customer@example.com" and d["description"] and d["messages"][0]["direction"] == "inbound"
    assert admin.get("/api/v1/admin/enquiries/00000000-0000-0000-0000-000000000000").status_code == 404


def test_status_update(admin, valid):
    eid = _create(admin, valid)["id"]
    r = admin.patch(f"/api/v1/admin/enquiries/{eid}/status", json={"status": "in_progress"})
    assert r.status_code == 200 and r.json()["status"] == "in_progress"
    assert admin.patch(f"/api/v1/admin/enquiries/{eid}/status", json={"status": "bogus"}).status_code == 422


def test_csv_export_and_formula_protection(admin, valid):
    _create(admin, valid, name="=HYPERLINK(1)")
    r = admin.get("/api/v1/admin/enquiries/export.csv")
    assert r.status_code == 200 and r.headers["content-type"].startswith("text/csv")
    lines = r.text.strip().splitlines()
    assert lines[0].startswith("reference,created_at,name,email") and len(lines) == 2
    assert "'=HYPERLINK(1)" in lines[1]


def test_waitlist_and_community_lists(admin):
    admin.post("/api/v1/waitlist/bizflow", json={"email": "w@example.com"})
    admin.post("/api/v1/community/join", json={"email": "c@example.com", "consent": True})
    assert admin.get("/api/v1/admin/waitlist").json()["items"][0]["email"] == "w@example.com"
    assert admin.get("/api/v1/admin/community").json()["items"][0]["consent_updates"] is True


def test_reply_goes_to_customer_from_business_address(make_client, provider, valid):
    client, factory = make_client()
    eid = _create(client, valid)["id"]
    client.post("/api/v1/admin/auth/login", json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD})
    client.headers["X-CSRF-Token"] = client.cookies.get("bn_csrf")
    provider.sent.clear()
    r = client.post(f"/api/v1/admin/enquiries/{eid}/reply", json={"body": "Thanks, here is our proposal.", "idempotency_key": "key-0001-abcd"})
    assert r.status_code == 201 and r.json()["delivery_status"] == "accepted" and r.json()["provider_message_id"]
    assert len(provider.sent) == 1
    m = provider.sent[0]
    assert m.to == "customer@example.com" and m.from_email == BUSINESS and m.subject == "Re: Need a site"
    assert "Thanks, here is our proposal." in m.text and "Thanks, here is our proposal." in m.html
    d = client.get(f"/api/v1/admin/enquiries/{eid}").json()
    assert [x["direction"] for x in d["messages"]] == ["inbound", "outbound"] and d["status"] == "replied"
    assert d["messages"][1]["sender_email"] == BUSINESS and d["messages"][1]["recipient_email"] == "customer@example.com"


def test_reply_html_is_escaped(admin, provider, valid):
    eid = _create(admin, valid)["id"]
    provider.sent.clear()
    admin.post(f"/api/v1/admin/enquiries/{eid}/reply", json={"body": "<script>alert(1)</script> hello", "idempotency_key": "key-xss-0001"})
    assert "<script>" not in provider.sent[0].html and "&lt;script&gt;" in provider.sent[0].html


def test_reply_failure_is_recorded_and_history_preserved(admin, provider, valid):
    eid = _create(admin, valid)["id"]
    provider.fail_for.add("customer@example.com")
    r = admin.post(f"/api/v1/admin/enquiries/{eid}/reply", json={"body": "This will fail to send.", "idempotency_key": "key-fail-001"})
    assert r.status_code == 201 and r.json()["delivery_status"] == "failed" and r.json()["error_detail"]
    d = admin.get(f"/api/v1/admin/enquiries/{eid}").json()
    assert len(d["messages"]) == 2 and d["messages"][1]["delivery_status"] == "failed" and d["status"] == "new"
    provider.fail_for.clear()
    r2 = admin.post(f"/api/v1/admin/enquiries/{eid}/reply", json={"body": "Trying again now.", "idempotency_key": "key-retry-01"})
    assert r2.json()["delivery_status"] == "accepted"
    assert len(admin.get(f"/api/v1/admin/enquiries/{eid}").json()["messages"]) == 3


def test_duplicate_reply_is_not_sent_twice(admin, provider, valid):
    eid = _create(admin, valid)["id"]
    provider.sent.clear()
    payload = {"body": "Only send this once.", "idempotency_key": "key-dupe-001"}
    r1 = admin.post(f"/api/v1/admin/enquiries/{eid}/reply", json=payload)
    r2 = admin.post(f"/api/v1/admin/enquiries/{eid}/reply", json=payload)
    assert r1.status_code == 201 and r2.status_code == 200 and r1.json()["id"] == r2.json()["id"]
    assert len(provider.sent) == 1


def test_reply_validation(admin, valid):
    eid = _create(admin, valid)["id"]
    assert admin.post(f"/api/v1/admin/enquiries/{eid}/reply", json={"body": "", "idempotency_key": "key-valid-01"}).status_code == 422
    assert admin.post(f"/api/v1/admin/enquiries/{eid}/reply", json={"body": "ok body", "idempotency_key": "bad key!"}).status_code == 422


def test_logout_clears_session(admin):
    assert admin.post("/api/v1/admin/auth/logout").status_code == 204
    admin.cookies.clear()
    assert admin.get("/api/v1/admin/auth/me").status_code == 401
